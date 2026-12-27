"""Fits a 3D episode's story to its voiceover: for each line, the beat's story time stays as written in
voice/script.json under "<slug>@story", and the line's video start is pushed later when the line before it
needs more room. Writes ep.timemap ([[video, story], ...]) and the video-time starts used by voice/mix.py.
usage: python3 voice/fit_timemap.py <slug> [--tempo 1.08] [--gap .3]"""
import json, os, sys, subprocess
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
slug = sys.argv[1]
arg = lambda k, d: float(sys.argv[sys.argv.index(k) + 1]) if k in sys.argv else d
TEMPO, GAP = arg('--tempo', 1.08), arg('--gap', .3)
sys.argv = [sys.argv[0], slug]
exec(open(os.path.join(HERE, 'mix.py')).read().split('script = json.load')[0].split('slug = sys.argv[1]')[0])
src = open(os.path.join(HERE, 'mix.py')).read()
exec(src[src.index('MAX_TEMPO'):src.index('script = json.load')])
script = json.load(open(os.path.join(HERE, 'script.json')))
key = f'{slug}@story'
story = script.get(key) or script.get(slug) or []
script[key] = story
first = 0
for e, L in script.items():
    if e == slug: break
    if '@' not in e: first += len(L)
SCR = os.path.join(HERE, 'scripts', f'{slug}.json')
PER = os.path.exists(SCR)
if PER: story = json.load(open(SCR))['story']
LINE = (lambda j: os.path.join(HERE, 'lines', slug, f'{j:02d}.mp3')) if os.path.isdir(os.path.join(HERE, 'lines', slug)) \
    else (lambda j: os.path.join(HERE, 'lines', f'{first + j:02d}.mp3'))
epf = os.path.join(ROOT, 'episodes', f'{slug}.json'); ep = json.load(open(epf))
D = ep['duration']
lens = [len((lambda a: tighten(a, min_gap=99) if slug in NATURAL else tighten(a))(decode(LINE(j)))) / SR / TEMPO for j in range(len(story))]
V = [story[0][0]]
for j in range(1, len(story)):
    V.append(max(V[-1] + (story[j][0] - story[j - 1][0]), V[-1] + lens[j - 1] + GAP))
tm = [[0, 0]] + [[round(v, 3), s] for v, (s, _) in zip(V, story)]
end_v = V[-1] + max(D - story[-1][0], lens[-1] + 1.2)
tm.append([round(end_v, 3), D])
ep['timemap'] = tm; json.dump(ep, open(epf, 'w'), ensure_ascii=False, indent=2)
if PER:
    json.dump({'story': story, 'video': [[round(v, 2), t] for v, (_, t) in zip(V, story)]}, open(SCR, 'w'), ensure_ascii=False, indent=1)
else:
    script[slug] = [[round(v, 2), t] for v, (_, t) in zip(V, story)]
    json.dump(script, open(os.path.join(HERE, 'script.json'), 'w'), ensure_ascii=False, indent=1)
for (v, s), l in zip(tm[1:-1], lens):
    print(f'story {s:5.1f} -> video {v:5.1f}  line {l:4.1f}s')
print(f'video length {end_v:.1f}s (story {D}s)')
