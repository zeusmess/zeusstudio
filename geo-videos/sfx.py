"""Generic synthesized sound design driven by a cue list (used by the scenes in scenes/).
usage: python3 sfx.py cues.json out.wav [music 1|0]
cues.json: {duration, offset, cues: [{t, k, ...params}], drops: [[t0, t1], ...]}
Everything is generated here (no samples), so there are no copyright issues."""
import json, sys, wave
import numpy as np

cues = json.load(open(sys.argv[1]))
OUT, MUSIC = sys.argv[2], (sys.argv[3] if len(sys.argv) > 3 else '1') == '1'
DUR = cues['duration']; OFF = cues.get('offset', 0)
SR = 48000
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



# -------------------- cues --------------------
MAKERS = {
    'whoosh': lambda c: whoosh(c.get('d', .4), c.get('f0', 600), c.get('f1', 4000), c.get('curve', 1.0)),
    'pop': lambda c: pop(c.get('f', 700), c.get('d', .14)),
    'tick': lambda c: tick(c.get('f', 3200), c.get('d', .03)),
    'ding': lambda c: ding(c.get('f', 1318.5), c.get('d', 1.6)),
    'boom': lambda c: boom(c.get('d', 2.5), c.get('f0', 110), c.get('f1', 32)),
    'hit': lambda c: hit(c.get('d', 1.2)),
    'riser': lambda c: riser(c.get('d', 1.0), c.get('f0', 200), c.get('f1', 1800)),
    'splash': lambda c: splash(c.get('d', 1.8)),
}
DEFAULT_GAIN = {'whoosh': .35, 'pop': .35, 'tick': .2, 'ding': .4, 'boom': .6, 'hit': .6, 'riser': .5, 'splash': .8}
for c in cues['cues']:
    place(MAKERS[c['k']](c), c['t'], c.get('g', DEFAULT_GAIN[c['k']]), c.get('pan', 0.0))

# -------------------- music --------------------
if MUSIC:
    bpm = 100; beat = 60 / bpm; bar = beat * 4
    prog = [[220, 261.63, 329.63, 55], [174.61, 220, 261.63, 43.65], [196, 261.63, 329.63, 65.41], [196, 246.94, 293.66, 49.0]]
    pad = np.zeros(N)
    for k in range(int(DUR / (bar * 2)) + 2):
        chord = prog[k % 4]; st = k * bar * 2; d = bar * 2 + .6
        t = tt(d); s = np.zeros(len(t))
        for f in chord:
            for m in range(1, 7):
                for det in (-.12, .12):
                    s += np.sin(2 * np.pi * (f * m + det * m) * t + rs.uniform(0, 6.28)) / m ** 1.6
        s *= env_ad(len(t), .6, .6)
        i = int(st * SR); pad[i:i + len(s)] += s[:max(0, N - i)]
    pad = fft_filter(pad, hi=1600) / np.abs(pad).max()
    tm = np.arange(N) / SR + OFF
    padv = np.interp(tm, [0, 2, DUR - .4, DUR], [.25, .4, .4, .25])
    L += pad * padv * .5; R += np.roll(pad, 300) * padv * .5
    kick = boom(.35, 150, 45) * .9
    hat = fft_filter(rs.standard_normal(int(.05 * SR)), lo=7000) * np.exp(-tt(.05) * 90)
    b = 2.4
    while b < DUR - .3:
        if not any(a <= b < z for a, z in cues.get('drops', [])):
            place(kick, b, .22)
            if b > 3.0: place(hat, b + beat / 2, .07, .3)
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
