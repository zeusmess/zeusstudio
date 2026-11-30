"""Original trailer score for «حارة ٨ بِت» (no samples, no copyright):
plucked oud-like melody in maqam Hijaz on D, a drone, darbuka (doum/tak),
whooshes on the transitions and a final hit on the logo.
"""
import numpy as np
import wave

SR = 44100


def pluck(freq, dur, bright=0.5, seed=0):
    """Karplus-Strong plucked string (oud-ish)."""
    n = int(SR * dur)
    period = max(2, int(SR / freq))
    rng = np.random.default_rng(seed)
    buf = rng.uniform(-1, 1, period)
    out = np.zeros(n)
    decay = 0.996
    for i in range(n):
        out[i] = buf[i % period]
        nxt = buf[(i + 1) % period]
        buf[i % period] = decay * ((1 - bright) * 0.5 * (buf[i % period] + nxt) + bright * buf[i % period] * 0.5 + bright * 0.5 * nxt)
    env = np.minimum(1, np.linspace(0, 40, n)) * np.exp(-np.linspace(0, 3.2, n))
    return out * env


def doum(dur=0.35):
    t = np.arange(int(SR * dur)) / SR
    f = 110 * np.exp(-t * 9) + 55
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 10)


def tak(dur=0.12, seed=1):
    t = np.arange(int(SR * dur)) / SR
    noise = np.random.default_rng(seed).uniform(-1, 1, len(t))
    noise = np.diff(noise, prepend=0)  # crude high-pass
    return (noise * 0.6 + np.sin(2 * np.pi * 900 * t) * 0.4) * np.exp(-t * 45)


def whoosh(dur=0.7, seed=3):
    n = int(SR * dur)
    noise = np.random.default_rng(seed).normal(0, 1, n)
    out = np.zeros(n)
    a = 0.0
    for i in range(n):           # sweeping one-pole low-pass
        cut = 0.02 + 0.5 * (i / n)
        a += cut * (noise[i] - a)
        out[i] = a
    env = np.sin(np.pi * np.linspace(0, 1, n)) ** 2
    return out * env * 0.6


def drone(dur, f=73.42):
    t = np.arange(int(SR * dur)) / SR
    s = (np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * f * 1.5 * t) + 0.25 * np.sin(2 * np.pi * f * 2 * t))
    return s * 0.18 * (1 + 0.15 * np.sin(2 * np.pi * 0.25 * t))


def hit(dur=2.5):
    t = np.arange(int(SR * dur)) / SR
    boom = np.sin(2 * np.pi * (45 + 60 * np.exp(-t * 6)) * t) * np.exp(-t * 2.2)
    shimmer = sum(np.sin(2 * np.pi * f * t) for f in (587.3, 880, 1174.7)) * np.exp(-t * 1.5) * 0.12
    return boom + shimmer


def add(track, sig, at, gain=1.0):
    i = int(at * SR)
    j = min(len(track), i + len(sig))
    track[i:j] += sig[: j - i] * gain


# maqam Hijaz on D: D Eb F# G A Bb C D
HIJAZ = [293.66, 311.13, 369.99, 392.0, 440.0, 466.16, 523.25, 587.33]


def score(total=30.0, cuts=(3.0, 9.0, 12.0, 15.0, 18.0, 21.0, 23.5), logo_at=27.0, out_path="music.wav"):
    tr = np.zeros(int(SR * total))
    add(tr, drone(total), 0, 0.9)
    beat = 60 / 96
    # darbuka from the first cut until the episode teaser
    t = cuts[0]
    pattern = [("D", 0), ("T", 1), ("T", 1.5), ("D", 2), ("T", 3), ("T", 3.5)]   # maqsum-ish
    while t < cuts[-1] - 0.2:
        for kind, off in pattern:
            at = t + off * beat
            if at < cuts[-1] - 0.2:
                add(tr, doum() if kind == "D" else tak(seed=int(at * 10)), at, 0.55 if kind == "D" else 0.28)
        t += 4 * beat
    # melody phrases (scale degrees), plucked
    phrase = [0, 1, 2, 3, 4, 3, 2, 1, 2, 1, 0, -1]
    t, k = cuts[0], 0
    while t < cuts[-1]:
        deg = phrase[k % len(phrase)]
        f = HIJAZ[deg] if deg >= 0 else HIJAZ[6] / 2
        add(tr, pluck(f, 0.9, bright=0.35, seed=k), t, 0.35)
        t += beat * (1 if k % 4 != 3 else 2)
        k += 1
    # intro: lone plucks over the map
    for i, deg in enumerate([4, 3, 2, 1]):
        add(tr, pluck(HIJAZ[deg] / 2, 1.4, 0.3, seed=50 + i), 0.3 + i * 0.65, 0.4)
    # teaser: slow sad notes
    for i, deg in enumerate([4, 5, 4, 2, 1]):
        add(tr, pluck(HIJAZ[deg] / 2, 1.6, 0.25, seed=80 + i), cuts[-1] + i * 0.7, 0.45)
    for c in cuts:
        add(tr, whoosh(seed=int(c * 7)), max(0, c - 0.45), 0.5)
    add(tr, hit(), logo_at, 0.9)
    # fade out
    fade = int(SR * 1.2)
    tr[-fade:] *= np.linspace(1, 0, fade)
    tr /= np.max(np.abs(tr)) + 1e-9
    tr *= 0.85
    stereo = np.stack([tr, np.roll(tr, 220)], axis=1)
    with wave.open(str(out_path), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((stereo * 32767).astype(np.int16).tobytes())
    return out_path
