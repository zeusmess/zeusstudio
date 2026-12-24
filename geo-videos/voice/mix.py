"""Builds the narrated version of an episode: voiceover lines + soft music bed (ducked under the voice)
+ the episode's sound effects, loudness-normalized and muxed onto the rendered video.

usage: python3 voice/mix.py <slug> [--video out/<slug>_no_music.mp4] [--out out/<slug>_vo.mp4]
Needs: voice/script.json (start times + text per line, in the same order as voice/lines/NN.mp3)."""
import json, subprocess, sys, os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
SR = 48000
slug = sys.argv[1]
arg = lambda k, d: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
video = arg('--video', os.path.join(ROOT, 'out', f'{slug}_no_music.mp4'))
out = arg('--out', os.path.join(ROOT, 'out', f'{slug}_vo.mp4'))

# per-line edits: cut a span (seconds in the original take) out of a line
CUTS = {('top10-1', 0): [(1.85, 4.15)]}   # drop "كلهم بنفس المقياس" so the hook ends before #10 appears
MAX_TEMPO, MAX_TEMPO_LAST = 1.15, 1.2
# episodes whose lines keep their natural inner pauses (only the ends are trimmed)
NATURAL = {'arab-1'}

def decode(path, ch=1):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-f', 'f32le', '-ac', str(ch), '-ar', str(SR), '-'],
                         capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.float32).copy()
    return a.reshape(-1, ch) if ch > 1 else a

def tempo(a, f):
    if f <= 1.001: return a
    p = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-i', '-', '-af', f'atempo={f:.4f}',
                        '-f', 'f32le', '-'], input=a.astype(np.float32).tobytes(), capture_output=True, check=True).stdout
    return np.frombuffer(p, np.float32).copy()

def tighten(a, thr_db=-40, keep=0.2, min_gap=0.28):
    """trim silence at both ends and shorten long inner pauses to `keep` seconds."""
    hop = int(0.01 * SR); n = len(a) // hop
    rms = np.sqrt(np.mean(a[:n * hop].reshape(n, hop) ** 2, 1) + 1e-12)
    loud = 20 * np.log10(rms) > thr_db
    if not loud.any(): return a
    i0, i1 = np.argmax(loud), n - np.argmax(loud[::-1])
    segs, k = [], i0
    while k < i1:
        if not loud[k]:
            j = k
            while j < i1 and not loud[j]: j += 1
            if (j - k) * 0.01 > min_gap:
                segs.append((k, 'gap', j)); k = j; continue
            k = j
        else: k += 1
    pieces, cur = [], i0
    for s, _, e in segs:
        pieces.append(a[cur * hop:s * hop]); pieces.append(np.zeros(int(keep * SR), np.float32)); cur = e
    pieces.append(a[cur * hop:min(len(a), i1 * hop + int(.05 * SR))])
    return np.concatenate(pieces)

script = json.load(open(os.path.join(HERE, 'script.json')))
first = 0
for e, L in script.items():
    if e == slug: break
    if "@" not in e: first += len(L)
lines = script.get(slug, [])
# per-episode voice (parallel-friendly): voice/scripts/<slug>.json + voice/lines/<slug>/NN.mp3
SCR = os.path.join(HERE, 'scripts', f'{slug}.json')
if os.path.exists(SCR):
    _s = json.load(open(SCR)); lines = _s.get('video') or _s['story']
LINE = (lambda j: os.path.join(HERE, 'lines', slug, f'{j:02d}.mp3')) if os.path.isdir(os.path.join(HERE, 'lines', slug)) \
    else (lambda j: os.path.join(HERE, 'lines', f'{first + j:02d}.mp3'))

dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', video],
                           capture_output=True, text=True, check=True).stdout)
N = int(dur * SR)
vo = np.zeros(N, np.float32)
cursor, log = 0.0, []
for j, (t, text) in enumerate(lines):
    a = decode(LINE(j))
    for c0, c1 in CUTS.get((slug, j), []):
        a = np.concatenate([a[:int(c0 * SR)], a[int(c1 * SR):]])
    a = tighten(a, min_gap=99) if slug in NATURAL else tighten(a)
    start = max(t, cursor + 0.12)
    last = j == len(lines) - 1
    limit = (dur - 0.25) if last else lines[j + 1][0] - 0.1
    room = max(limit - start, 0.3)
    f = min(max(len(a) / SR / room, 1.0), MAX_TEMPO_LAST if last else MAX_TEMPO)
    a = tempo(a, f)
    i = int(start * SR); a = a[:max(0, N - i)]
    fade = min(len(a), int(.012 * SR)); a[-fade:] *= np.linspace(1, 0, fade); a[:fade] *= np.linspace(0, 1, fade)
    vo[i:i + len(a)] += a
    cursor = start + len(a) / SR
    log.append(f'{j}: {start:5.2f}-{cursor:5.2f} (planned {t:5.2f}, tempo {f:.2f}) {text}')
print('\n'.join(log))

# voice: gentle compression + level
pk = np.max(np.abs(vo)) + 1e-9; vo = vo / pk * 0.9

# music bed, ducked under the voice
bed_path = os.path.join(ROOT, 'out', f'{slug}_bed.wav')
subprocess.run([sys.executable, os.path.join(HERE, 'music.py'), f'{dur:.3f}', bed_path, str(abs(hash(slug)) % 97 + 1)],
               check=True, capture_output=True)
bed = decode(bed_path, 2)[:N]
if len(bed) < N: bed = np.pad(bed, ((0, N - len(bed)), (0, 0)))
hop = int(.01 * SR); n = N // hop
env = np.sqrt(np.mean(vo[:n * hop].reshape(n, hop) ** 2, 1))
env = np.minimum(env / (np.percentile(env[env > 1e-4], 60) + 1e-9) if (env > 1e-4).any() else env * 0, 1)
sm = np.zeros(n); g = 0.0
for k in range(n):                       # attack 40 ms, release 450 ms
    c = 1 - np.exp(-1 / (4 if env[k] > g else 45)); g += (env[k] - g) * c; sm[k] = g
duck = 1 - 0.55 * sm
duck = np.repeat(duck, hop); duck = np.pad(duck, (0, N - len(duck)), 'edge')
bed *= (0.30 * duck)[:, None]

# sound effects from the rendered (music-free) track
sfx = decode(video, 2)[:N]
if len(sfx) < N: sfx = np.pad(sfx, ((0, N - len(sfx)), (0, 0)))
sfx *= 0.55

mix = bed + sfx + vo[:, None] * np.array([1.0, 1.0])
mix /= max(1.0, np.max(np.abs(mix)) / 0.97)
wav = os.path.join(ROOT, 'out', f'{slug}_vo_mix.f32')
mix.astype(np.float32).tofile(wav)
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-i', wav, '-i', video,
                '-map', '1:v', '-map', '0:a', '-c:v', 'copy', '-af', 'loudnorm=I=-14:TP=-1.0:LRA=11', '-ar', str(SR),
                '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', out], check=True)
os.remove(wav); os.remove(bed_path)
print(out)
