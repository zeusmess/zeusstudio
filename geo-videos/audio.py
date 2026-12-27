"""Synthesized sound design for the dig-through-the-Earth video.
usage: python3 audio.py cues.json out.wav [music 1|0]
Everything is generated here (no samples), so there are no copyright issues."""
import json, sys, wave
import numpy as np

SR = 48000
cues = json.load(open(sys.argv[1]))
OUT, MUSIC = sys.argv[2], (sys.argv[3] if len(sys.argv) > 3 else '1') == '1'
T = cues['tl']; DUR = cues['duration']; OFF = cues.get('offset', 0)
N = int(DUR * SR) + SR
L = np.zeros(N); R = np.zeros(N)
rs = np.random.default_rng(42)


def place(sig, t, gain=1.0, pan=0.0):
    i = int((t - OFF) * SR)
    if i >= N or i + len(sig) <= 0: return
    a, b = max(0, i), min(N, i + len(sig))
    s = sig[a - i:b - i] * gain
    L[a:b] += s * np.sqrt(0.5 * (1 - pan)); R[a:b] += s * np.sqrt(0.5 * (1 + pan))


def tt(d): return np.arange(int(d * SR)) / SR


def fft_filter(x, lo=None, hi=None, order=4):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR) + 1e-9
    g = np.ones_like(f)
    if hi: g /= 1 + (f / hi) ** order
    if lo: g /= 1 + (lo / f) ** order
    return np.fft.irfft(X * g, len(x))


def env_ad(n, a, d):
    e = np.ones(n); na = max(1, int(a * SR)); nd = max(1, int(d * SR))
    e[:na] = np.linspace(0, 1, na)
    if nd < n: e[-nd:] *= np.linspace(1, 0, nd)
    return e


def whoosh(d, f0, f1, curve=1.0):
    """noise swept between f0 and f1 by crossfading band-passed layers"""
    n = int(d * SR); noise = rs.standard_normal(n)
    bands = np.geomspace(min(f0, f1) / 1.5, max(f0, f1) * 1.5, 10)
    p = np.linspace(0, 1, n) ** curve
    fc = np.exp(np.log(f0) + (np.log(f1) - np.log(f0)) * p)
    out = np.zeros(n)
    for b in bands:
        layer = fft_filter(noise, lo=b / 1.4, hi=b * 1.4)
        w = np.exp(-(np.log(fc / b) ** 2) / 0.25)
        out += layer * w
    e = np.sin(np.pi * np.linspace(0, 1, n)) ** 1.5
    return out / (np.abs(out).max() + 1e-9) * e


def ding(f, d=1.6):
    t = tt(d)
    s = sum(a * np.sin(2 * np.pi * f * m * t) * np.exp(-t * k) for m, a, k in [(1, 1, 3), (2.76, .45, 6), (5.4, .25, 10), (8.9, .12, 16)])
    return s * env_ad(len(t), .002, .05)


def pop(f=700, d=.14):
    t = tt(d); fr = f * (1 + .6 * np.exp(-t * 40))
    s = np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 28)
    return s + rs.standard_normal(len(t)) * np.exp(-t * 300) * .25


def tick(f=3200, d=.03):
    t = tt(d); return np.sin(2 * np.pi * f * t) * np.exp(-t * 220)


def boom(d=2.5, f0=110, f1=32):
    t = tt(d); fr = f1 + (f0 - f1) * np.exp(-t * 5)
    s = np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 1.6)
    nz = fft_filter(rs.standard_normal(len(t)), hi=900) * np.exp(-t * 7) * .6
    return np.tanh((s + nz) * 1.6)


def riser(d, f0=200, f1=1800):
    t = tt(d); p = t / d
    s = np.sin(2 * np.pi * np.cumsum(f0 * (f1 / f0) ** p) / SR) * .35
    w = whoosh(d, f0 * 2, f1 * 3, 2.0) * .8
    s[:len(w)] += w[:len(s)]
    return s * p ** 2


def hit(d=1.2):
    s = boom(d, 160, 45) * .8; w = whoosh(.35, 6000, 800) * .5
    s[:len(w)] += w
    return s


def splash(d=1.8):
    t = tt(d); n = len(t)
    s = fft_filter(rs.standard_normal(n), lo=300, hi=6000) * np.exp(-t * 3.5) * .8
    for _ in range(26):  # bubbles
        st = rs.uniform(.05, 1.3); bd = rs.uniform(.04, .12); f = rs.uniform(500, 1600)
        bt = tt(bd); b = np.sin(2 * np.pi * np.cumsum(f * (1 + 1.5 * bt / bd)) / SR) * np.exp(-bt * 30) * rs.uniform(.1, .3)
        i = int(st * SR); s[i:i + len(b)] += b[:max(0, n - i)]
    b = boom(1.0, 90, 40) * .6
    s[:len(b)] += b
    return s


# -------------------- SFX --------------------
tl = T
# hook
place(boom(1.8, 90, 35), 0.0, .55)
for tline in (.15, .55, 1.0): place(whoosh(.35, 1200, 5000), tline - .05, .22, -.3)
place(hit(), 1.55, .8); place(whoosh(.4, 900, 4000), 1.72, .3, .4)
# zoom to city
place(whoosh(3.2, 150, 2600, 1.6), tl['hookEnd'], .55)
place(pop(600), 3.45, .35)
place(ding(1318.5), tl['pinDrop'] + .32, .45, .2); place(ding(1975.5, 1.0), tl['pinDrop'] + .32, .15, .2)
for k in range(12): place(tick(2600), 4.7 + k * .06, .12)
# dive
place(pop(500), tl['zoomEnd'] + .05, .4)
place(riser(tl['diveEnd'] - tl['zoomEnd'], 120, 900), tl['zoomEnd'], .6)
place(boom(2.2, 130, 34), tl['diveEnd'], .95)
# drill rumble through descent / ascent
d0, d1 = tl['descStart'], tl['ascEnd']
n = int((d1 - d0) * SR); t = np.arange(n) / SR + d0
brown = np.cumsum(rs.standard_normal(n)); brown -= fft_filter(brown, hi=8); brown = fft_filter(brown, hi=220)
brown /= np.abs(brown).max()
inten = np.interp(t, [d0, tl['coreArrive'] - .2, tl['coreArrive'], tl['coreLeave'], tl['coreLeave'] + .3, d1 - .3, d1], [.35, .9, 1, .55, .9, 1, 0])
grind = np.sin(2 * np.pi * np.cumsum(np.interp(t, [d0, tl['coreArrive'], d1], [48, 75, 110])) / SR)
drill = (brown * .8 + grind * .35 + fft_filter(rs.standard_normal(n), lo=1500, hi=5000) * .04 * (1 + np.sin(2 * np.pi * 18 * t))) * inten
place(drill, d0, .55)
place(pop(520), d0 + .35, .3)
for i, tb in enumerate([tl['crustEnd'], tl['mantleEnd'], tl['outerEnd']]):
    place(whoosh(.5, 800, 4000), tb - .1, .3, (-1) ** i * .4); place(pop(420 + 120 * i), tb, .35)
place(riser(1.2, 150, 2400), tl['coreArrive'] - 1.2, .55)
place(boom(3.0, 140, 30), tl['coreArrive'], 1.0); place(hit(1.5), tl['coreArrive'], .5)
cl = tl['coreLeave']
place(whoosh(2.0, 200, 5000, 1.4), cl, .6); place(riser(tl['ascEnd'] - cl, 250, 3000), cl, .5)
# exit
place(splash(), tl['ascEnd'], .95)
place(pop(650), tl['ascEnd'] + .35, .35); place(tick(), tl['ascEnd'] + .8, .3); place(pop(560), tl['ascEnd'] + 1.3, .3)
ns = tl['nearStart']
place(pop(700), ns + .1, .35)
zipn = int(1.1 * SR); zt = np.arange(zipn) / SR
place(np.sin(2 * np.pi * np.cumsum(500 + 900 * zt / 1.1) / SR) * (np.sin(2 * np.pi * 30 * zt) > 0) * .3 * env_ad(zipn, .05, .1), ns + .4, .35)
place(ding(1568, 1.4), ns + 1.5, .4, -.2); place(pop(600), ns + 1.7, .3)
fs = tl['factsStart']
place(whoosh(1.4, 3000, 300), fs, .45); place(pop(500), fs + .5, .3)
for i in range(4):
    c0 = fs + .9 + i * tl['factDur']
    place(whoosh(.45, 600, 5000), c0 - .08, .4, .5); place(pop(760 + i * 60), c0 + .25, .3)
for k in range(16): place(tick(2200 if k % 2 else 1800, .04), fs + 1.1 + k * .08, .18)
for k in range(10): place(tick(3000), fs + .9 + 2 * tl['factDur'] + .2 + k * .07, .12)
for k in range(10): place(tick(2600), fs + .9 + 3 * tl['factDur'] + .2 + k * .07, .12)
cs = tl['ctaStart']
place(hit(1.4), cs, .7)
for k, tt_ in enumerate((.1, .45, .9)): place(pop(600 + k * 150), cs + tt_, .35)
for i in range(6): place(pop(900 + i * 70, .1), cs + .9 + i * .32, .25, (-1) ** i * .5)

# -------------------- music --------------------
if MUSIC:
    bpm = 100; beat = 60 / bpm; bar = beat * 4
    notes = {'A': 110.0, 'C': 130.81, 'D': 146.83, 'E': 164.81, 'F': 87.31, 'G': 98.0, 'B': 123.47}
    prog = [('A', [220, 261.63, 329.63]), ('F', [174.61, 220, 261.63]), ('C', [196, 261.63, 329.63]), ('G', [196, 246.94, 293.66])]
    pad = np.zeros(N)
    nb = int(DUR / (bar * 2)) + 2
    for k in range(nb):
        root, chord = prog[k % 4]; st = k * bar * 2; d = bar * 2 + .6
        t = tt(d); s = np.zeros(len(t))
        for f in chord + [notes[root] / 2 if root in notes else 55]:
            for m in range(1, 7):
                for det in (-.12, .12):
                    s += np.sin(2 * np.pi * (f * m + det * m) * t + rs.uniform(0, 6.28)) / m ** 1.6
        s *= env_ad(len(t), .6, .6)
        i = int(st * SR); pad[i:i + len(s)] += s[:max(0, N - i)]
    pad = fft_filter(pad, hi=1600) / np.abs(pad).max()
    tm = np.arange(N) / SR + OFF
    padv = np.interp(tm, [0, 2, tl['coreArrive'] - .5, tl['coreArrive'], tl['coreLeave'], tl['ctaStart'], DUR - .4, DUR], [.25, .35, .4, .15, .45, .5, .4, .25])
    L += pad * padv * .5; R += np.roll(pad, 300) * padv * .5
    # beat
    kick = boom(.35, 150, 45) * .9
    hat = fft_filter(rs.standard_normal(int(.05 * SR)), lo=7000) * np.exp(-tt(.05) * 90)
    b = 3.0
    while b < DUR - .3:
        quiet = (tl['coreArrive'] - .9 < b < tl['coreArrive'] + .1) or (tl['ascEnd'] - .1 < b < tl['ascEnd'] + .5)
        if not quiet:
            place(kick, b, .22)
            if b > tl['descStart']: place(hat, b + beat / 2, .07, .3)
        b += beat

# -------------------- master --------------------
mix = np.stack([L, R])[:, :int(DUR * SR)]
fade = int(.25 * SR); mix[:, -fade:] *= np.linspace(1, 0, fade)
mix = np.tanh(mix * 1.4)
mix *= 0.92 / np.abs(mix).max()
pcm = (mix.T * 32767).astype(np.int16)
with wave.open(OUT, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print('audio ->', OUT)
