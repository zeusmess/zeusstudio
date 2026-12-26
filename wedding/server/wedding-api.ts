// The invitation's server: guests write, only the couple's private link reads.
import type { D1Database } from "@cloudflare/workers-types";

// SHA-256 of the key in the couple's private link. The key itself is kept nowhere here.
const COUPLE_KEY_HASH = "7f223d2479616ba2ea0132db66863a86a7ebe40b8d7684b8d43823db3004f744";
const MAX_ROWS = 5000;

const reply = (status: number, body: unknown = { ok: status < 400 }) =>
  Response.json(body, {
    status,
    headers: { "cache-control": "no-store", "x-content-type-options": "nosniff" },
  });

async function isCouple(request: Request): Promise<boolean> {
  const key = request.headers.get("x-couple-key") ?? "";
  if (!/^[0-9a-f]{32}$/.test(key)) return false;
  const digest = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(key));
  const hex = Array.from(new Uint8Array(digest), (b) => b.toString(16).padStart(2, "0")).join("");
  let diff = 0;
  for (let i = 0; i < hex.length; i++) diff |= hex.charCodeAt(i) ^ COUPLE_KEY_HASH.charCodeAt(i);
  return diff === 0;
}

const text = (v: unknown, min: number, max: number): string | null => {
  if (typeof v !== "string") return null;
  const s = v.trim();
  return s.length >= min && s.length <= max ? s : null;
};

/** What a lantern may show: the first name alone, letters only. */
export function firstName(full: string): string {
  const words = full
    .replace(/[^\p{L}\p{M}\s./]/gu, " ")
    .split(/[\s/]+/)
    .filter((w) => w && !w.endsWith(".") && w.length > 1);
  while (words.length > 1 && /^(دكتور|دكتوره|دكتورة|مهندس|مهندسة|استاذ|أستاذ|أستاذة|الحاج|الحاجة|حاج|مدام|مستر|مس|dr|mr|mrs|eng)$/i.test(words[0])) words.shift();
  const first = words[0] ?? "";
  const name = /^(عبد|أبو|ابو|أم|ام)$/.test(first) && words[1] ? `${first} ${words[1]}` : first;
  return name.length <= 16 ? name : "";
}

/** Answers /api/*; null for any other address. */
export async function weddingApi(request: Request, db: D1Database | undefined): Promise<Response | null> {
  const { pathname } = new URL(request.url);
  if (!pathname.startsWith("/api/")) return null;
  if (!db) return reply(503);

  if (pathname === "/api/replies" && request.method === "GET") {
    if (!(await isCouple(request))) return reply(403);
    const [rsvps, wishes] = await db.batch([
      db.prepare("SELECT id, name, coming, guests, at FROM rsvps ORDER BY at DESC"),
      db.prepare("SELECT id, name, text, at FROM wishes ORDER BY at DESC"),
    ]);
    return reply(200, { rsvps: rsvps.results, wishes: wishes.results });
  }

  // Everyone may see the lanterns: first names of the guests who chose to float one, nothing else.
  if (pathname === "/api/lanterns" && request.method === "GET") {
    const rows = await db
      .prepare("SELECT name FROM rsvps WHERE coming = 1 AND lantern = 1 ORDER BY at DESC LIMIT 300")
      .all<{ name: string }>();
    return reply(200, { names: rows.results.map((r) => firstName(r.name)).filter(Boolean) });
  }

  const m = /^\/api\/(rsvps|wishes)\/([0-9a-f]{32})$/.exec(pathname);
  if (!m) return reply(404);
  const table = m[1] === "rsvps" ? "rsvps" : "wishes";
  const id = m[2];

  if (request.method === "DELETE") {
    if (!(await isCouple(request))) return reply(403);
    await db.prepare(`DELETE FROM ${table} WHERE id = ?`).bind(id).run();
    return reply(200);
  }
  if (request.method !== "PUT") return reply(405);

  const raw = await request.text();
  if (raw.length > 4000) return reply(413);
  let body: Record<string, unknown>;
  try {
    body = JSON.parse(raw);
  } catch {
    return reply(400);
  }
  const name = text(body?.name, 2, 80);
  if (!name) return reply(400);
  const count = await db.prepare(`SELECT COUNT(*) AS n FROM ${table}`).first<{ n: number }>();
  if ((count?.n ?? 0) >= MAX_ROWS) return reply(429);

  // The id is random and stays on the guest's phone, so sending again replaces the same answer.
  if (table === "rsvps") {
    const coming = body.coming === "yes" ? 1 : body.coming === "no" ? 0 : null;
    const guests = body.guests;
    if (coming === null || typeof guests !== "number" || !Number.isInteger(guests)) return reply(400);
    if (coming ? guests < 1 || guests > 10 : guests !== 0) return reply(400);
    await db
      .prepare(
        "INSERT INTO rsvps (id, name, coming, guests, lantern, at) VALUES (?, ?, ?, ?, ?, ?) ON CONFLICT(id) DO UPDATE SET name = excluded.name, coming = excluded.coming, guests = excluded.guests, lantern = excluded.lantern, at = excluded.at",
      )
      .bind(id, name, coming, guests, coming && body.lantern === true ? 1 : 0, Date.now())
      .run();
  } else {
    const words = text(body.text, 2, 600);
    if (!words) return reply(400);
    await db
      .prepare(
        "INSERT INTO wishes (id, name, text, at) VALUES (?, ?, ?, ?) ON CONFLICT(id) DO UPDATE SET name = excluded.name, text = excluded.text",
      )
      .bind(id, name, words, Date.now())
      .run();
  }
  return reply(200);
}
