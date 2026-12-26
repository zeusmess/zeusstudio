/** The wedding invitation (/wedding) keeps its answers in this same database. */
import { readFileSync } from 'node:fs'
import { resolve } from 'node:path'
import { assertFails, assertSucceeds, initializeTestEnvironment } from '@firebase/rules-unit-testing'
import { afterAll, beforeAll, beforeEach, describe, it } from 'vitest'

const at = { '.sv': 'timestamp' }
const [host, port] = (process.env.FIREBASE_DATABASE_EMULATOR_HOST ?? '127.0.0.1:9100').split(':')
const ID = 'a'.repeat(32)
let env
const guest = () => env.unauthenticatedContext().database()
const as = (uid) => env.authenticatedContext(uid).database()
const rsvp = (x = {}) => ({ name: 'منى', coming: 'yes', guests: 3, at, ...x })
const wish = (x = {}) => ({ name: 'منى', text: 'ألف مبروك', at, ...x })

beforeAll(async () => {
  env = await initializeTestEnvironment({
    projectId: 'demo-wedding',
    database: { host, port: Number(port), rules: readFileSync(resolve(import.meta.dirname, '../../database.rules.json'), 'utf8') },
  })
})
beforeEach(async () => {
  await env.clearDatabase()
  await env.withSecurityRulesDisabled((c) => c.database().ref().set({ career: { admins: { owner: true } }, wedding: { admins: { bride: true } } }))
})
afterAll(() => env.cleanup())

describe('wedding', () => {
  it('lets a guest with no account answer, and change the answer', async () => {
    await assertSucceeds(guest().ref(`wedding/rsvps/${ID}`).set(rsvp()))
    await assertSucceeds(guest().ref(`wedding/rsvps/${ID}`).set(rsvp({ coming: 'no', guests: 0 })))
    await assertSucceeds(guest().ref(`wedding/wishes/${ID}`).set(wish()))
  })
  it('refuses malformed answers', async () => {
    for (const bad of [{ guests: 11 }, { guests: 0 }, { guests: 1.5 }, { coming: 'no' }, { coming: 'maybe' }, { name: 'x' }, { name: 'x'.repeat(81) }, { at: 5 }, { extra: 1 }])
      await assertFails(guest().ref(`wedding/rsvps/${ID}`).set(rsvp(bad)))
    await assertFails(guest().ref(`wedding/wishes/${ID}`).set(wish({ text: 'x'.repeat(601) })))
    await assertFails(guest().ref('wedding/rsvps/short').set(rsvp()))
  })
  it('hides answers from guests and strangers, and nobody makes themselves an admin', async () => {
    for (const db of [guest(), as('stranger')]) {
      for (const p of ['wedding', 'wedding/rsvps', 'wedding/wishes', `wedding/rsvps/${ID}`]) await assertFails(db.ref(p).get())
      await assertFails(db.ref('wedding/admins/stranger').set(true))
    }
    await assertFails(guest().ref(`wedding/rsvps/${ID}`).remove())
  })
  it('lets the owner and the couple read and delete; the couple get no power in the game', async () => {
    for (const uid of ['owner', 'bride']) {
      await assertSucceeds(as(uid).ref('wedding/rsvps').get())
      await assertSucceeds(as(uid).ref('wedding/wishes').get())
      await assertSucceeds(as(uid).ref(`wedding/wishes/${ID}`).remove())
    }
    await assertFails(as('bride').ref('career/config/maintenance').set(true))
  })
})
