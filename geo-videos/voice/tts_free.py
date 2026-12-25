"""Free Egyptian Arabic voiceover with edge-tts (no key, no credits). Unofficial client of Microsoft Edge's read-aloud service.
Setup: python3 -m venv .tts && .tts/bin/pip install edge-tts   (behind a TLS proxy, add its CA to `python -m certifi`)
usage: .tts/bin/python voice/tts_free.py <slug> [voice=ar-EG-ShakirNeural|ar-EG-SalmaNeural] [rate=+8%]"""
import asyncio, json, os, sys
import edge_tts
HERE = os.path.dirname(os.path.abspath(__file__))
slug = sys.argv[1]
voice = sys.argv[2] if len(sys.argv) > 2 else 'ar-EG-ShakirNeural'
rate = sys.argv[3] if len(sys.argv) > 3 else '+8%'
story = json.load(open(os.path.join(HERE, 'scripts', f'{slug}.json')))['story']
out = os.path.join(HERE, 'lines', slug); os.makedirs(out, exist_ok=True)

async def line(i, text):
    f = os.path.join(out, f'{i:02d}.mp3')
    for k in range(5):   # the service sometimes drops a request: try again
        try:
            await edge_tts.Communicate(text, voice, rate=rate).save(f); print(f); return
        except Exception as e:
            err = e; await asyncio.sleep(2 + 3 * k)
    raise SystemExit(f'line {i} failed: {err}')

async def main():
    for i, (_, t) in enumerate(story): await line(i, t)
asyncio.run(main())
