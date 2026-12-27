"""Soft background bed for narrated episodes: warm pad + gentle plucked arpeggio + sub, no drums.
Synthesized with numpy only (no samples, no copyright).  usage: python3 music.py <seconds> <out.wav> [seed]"""
import sys, wave
import numpy as np

SR = 48000
dur = float(sys.argv[1]); out = sys.argv[2]; seed = int(sys.argv[3]) if len(sys.argv) > 3 else 1
rng = np.random.default_rng(seed)
n = int(dur * SR); t = np.arange(n) / SR
L = np.zeros(n); R = np.zeros(n)

def hz(m): return 440 * 2 ** ((m - 69) / 12)
BEAT = 60 / 84                       # 84 bpm, one chord per 4 beats
BAR = 4 * BEAT
# A minor, F, C, G  (midi roots) with voicings
CHORDS = [[57, 60, 64, 69], [53, 57, 60, 65], [48, 55, 60, 64], [55, 59, 62, 67]]
BASS = [45, 41, 48, 43]

def env(x, a, r, length):
    e = np.ones_like(x)
    e = np.minimum(e, x / a) if a > 0 else e
    return np.clip(np.minimum(e, (length - x) / r), 0, 1)

nbars = int(np.ceil(dur / BAR)) + 1
for b in range(nbars):
    t0 = b * BAR; i0 = int(t0 * SR)
    if i0 >= n: break
    ch = CHORDS[b % 4]
    # pad: detuned saws softened by summing few harmonics, slow attack, overlap into next bar
    seglen = BAR + 1.2; m = min(n - i0, int(seglen * SR)); x = np.arange(m) / SR
    pe = env(x, 1.0, 1.2, seglen) * 0.055
    for k, note in enumerate(ch):
        f = hz(note)
        for det, pan in ((-0.12, 0.3), (0.12, 0.7)):
            ff = f * 2 ** (det / 12 / 4)
            s = sum(np.sin(2 * np.pi * ff * h * x + rng.random() * 6.28) / h ** 1.6 for h in range(1, 6))
            L[i0:i0 + m] += s * pe * (1 - pan); R[i0:i0 + m] += s * pe * pan
    # sub bass
    fb = hz(BASS[b % 4]); m2 = min(n - i0, int(BAR * SR)); x2 = np.arange(m2) / SR
    sb = np.sin(2 * np.pi * fb * x2) * env(x2, 0.3, 0.6, BAR) * 0.08
    L[i0:i0 + m2] += sb; R[i0:i0 + m2] += sb
    # pluck arpeggio, 8th notes
    arp = ch + [ch[2] + 12, ch[1] + 12]
    for s8 in range(8):
        ts = t0 + s8 * BEAT / 2; j0 = int(ts * SR)
        if j0 >= n: break
        note = arp[[0, 2, 1, 3, 4, 2, 5, 3][s8]] + 12
        f = hz(note); pl = 1.6; m3 = min(n - j0, int(pl * SR)); x3 = np.arange(m3) / SR
        tone = (np.sin(2 * np.pi * f * x3) + .3 * np.sin(4 * np.pi * f * x3) * np.exp(-x3 * 9)) * np.exp(-x3 * 3.2) * np.minimum(1, x3 / .004)
        g = 0.032 * (1.0 if s8 % 2 == 0 else 0.7)
        pan = 0.35 + 0.3 * ((s8 * 3) % 5) / 4
        L[j0:j0 + m3] += tone * g * (1 - pan); R[j0:j0 + m3] += tone * g * pan

# airy noise bed (low-passed via FFT)
nz = rng.standard_normal(n)
F = np.fft.rfft(nz); fr = np.fft.rfftfreq(n, 1 / SR)
F *= np.where((fr > 300) & (fr < 4000), 1, 0) * np.exp(-fr / 2500)
air = np.fft.irfft(F, n); air *= 0.006 / (np.std(air) + 1e-9)
L += air; R += air * 0.9

# simple stereo delay for space
d = int(BEAT * 0.75 * SR)
L[d:] += R[:-d] * 0.22; R[d:] += L[:-d] * 0.22

# fades
fi = np.minimum(1, t / 1.5); fo = np.clip((dur - t) / 2.5, 0, 1)
L *= fi * fo; R *= fi * fo
peak = max(np.abs(L).max(), np.abs(R).max()); L /= peak / 0.5; R /= peak / 0.5
st = np.stack([L, R], 1)
with wave.open(out, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((st * 32767).astype('<i2').tobytes())
print(out)
