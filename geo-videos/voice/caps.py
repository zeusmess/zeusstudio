"""Caption timings for an episode's voiceover, the way voice/mix.py will place the lines:
writes episodes/<slug>.caps.json = [[videoStart, videoEnd, text], ...]. usage: python3 voice/caps.py <slug>"""
import json, os, sys, subprocess
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
slug = sys.argv[1]
src = open(os.path.join(HERE, 'mix.py')).read()
SR = 48000
exec(src[src.index('MAX_TEMPO'):src.index('script = json.load')])
script = json.load(open(os.path.join(HERE, 'script.json')))
first = 0
for e, L in script.items():
    if e == slug: break
    if '@' not in e: first += len(L)
lines = script[slug]; out = []; cursor = 0
for j, (t, text) in enumerate(lines):
    a = decode(os.path.join(HERE, 'lines', f'{first + j:02d}.mp3'))
    a = tighten(a, min_gap=99) if slug in NATURAL else tighten(a)
    start = max(t, cursor + .12); limit = lines[j + 1][0] - .1 if j + 1 < len(lines) else start + 99
    d = len(a) / SR; d = d / min(max(d / max(limit - start, .3), 1), MAX_TEMPO)
    out.append([round(start, 3), round(start + d, 3), text]); cursor = start + d
json.dump(out, open(os.path.join(ROOT, 'episodes', f'{slug}.caps.json'), 'w'), ensure_ascii=False, indent=0)
print(len(out), 'captions; last ends', out[-1][1])
