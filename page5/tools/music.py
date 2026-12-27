"""«حارة ٨ بِت» theme: chiptune (8-bit pulse waves) x Egyptian maqam Hijaz.

The identity in sound:
  * the HOOK: a 4-bar Hijaz melody on a pulse-wave lead, the tune of the page
  * the SONIC LOGO: the first 4 notes of the hook as a fast arpeggio + bell,
    played on every logo / end card so the ear learns it
  * maqsum darbuka groove (doum-tak) rebuilt from clean synthetic hits
  * 8-bit "blip" on every character entrance
All sounds are synthesised here: no samples, no copyright.
"""
import numpy as np
import wave
from scipy.signal import butter, lfilter

SR = 44100
BPM = 108
BEAT = 60 / BPM
E8 = BEAT / 2                     # eighth note

# note names -> Hz (D Hijaz: D Eb F# G A Bb C)
_N = {"C": -9, "C#": -8, "D": -7, "Eb": -6, "E": -5, "F": -4, "F#": -3, "G": -2, "Ab": -1,
      "A": 0, "Bb": 1, "B": 2}


def hz(name):
    n, o = name[:-1], int(name[-1])
    return 440.0 * 2 ** ((_N[n] + 12 * (o - 4)) / 12)


# ---- the hook (eighth-note slots, '.' = hold/rest) --------------------------
HOOK = [
    ["D4", "Eb4", "F#4", ".", "G4", ".", "F#4", "Eb4"],
    ["D4", ".", ".", ".", "A4", ".", ".", "."],
    ["D5", "C5", "Bb4", ".", "A4", ".", "G4", "F#4"],
    ["G4", ".", "F#4", "Eb4", "D4", ".", ".", "."],
]
BASS_ROOTS = ["D2", "D2", "Bb1", "G1"]          # one per hook bar
CHORDS = [["D4", "F#4", "A4"], ["D4", "F#4", "A4"], ["Bb3", "D4", "F#4"], ["G3", "Bb3", "D4"]]
LOGO_NOTES = ["D4", "Eb4", "F#4", "A4", "D5"]   # sonic logo


# ---- oscillators ----------------------------------------------------------
def _t(dur):
    return np.arange(int(SR * dur)) / SR


def adsr(n, a=0.005, d=0.08, s=0.6, r=0.06):
    a, d, r = max(1, int(a * SR)), max(1, int(d * SR)), max(1, int(r * SR))
    env = np.full(n, float(s))
    seg = np.concatenate([np.linspace(0, 1, a), np.linspace(1, s, d)])[:n]
    env[:len(seg)] = seg
    if n > r:
        env[-r:] *= np.linspace(1, 0, r)
    return env


def pulse(f, dur, duty=0.25, vib=0.0):
    t = _t(dur)
    ph = np.cumsum(f * (1 + vib * np.sin(2 * np.pi * 5.5 * t) * np.minimum(1, t * 3)) / SR)
    return np.where((ph % 1) < duty, 1.0, -1.0)


def tri(f, dur):
    t = _t(dur)
    return 2 * np.abs(2 * ((f * t) % 1) - 1) - 1


def lp(x, cut):
    b, a = butter(2, min(cut / (SR / 2), 0.99))
    return lfilter(b, a, x)


def hp(x, cut):
    b, a = butter(2, cut / (SR / 2), "high")
    return lfilter(b, a, x)


def echo(x, delay=0.28, fb=0.32, mix=0.35):
    d = int(delay * SR)
    y = x.copy()
    for k in range(1, 5):
        if d * k < len(x):
            y[d * k:] += x[:-d * k] * (fb ** k) * mix / fb
    return y


# ---- instruments -------------------------------------------------------------
def lead(name, dur):
    f = hz(name)
    s = pulse(f, dur, 0.25, vib=0.006) * 0.7 + pulse(f * 1.003, dur, 0.5) * 0.3
    return lp(s, 5200) * adsr(len(s), 0.004, 0.12, 0.55, 0.05)


def musicbox(name, dur):
    f = hz(name) * 2
    t = _t(dur)
    s = np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * f * 3 * t) * np.exp(-t * 8)
    return s * np.exp(-t * 3.5) * adsr(len(t), 0.002, 0.01, 1, 0.02)


def bass(name, dur):
    s = tri(hz(name), dur) * 0.9 + pulse(hz(name), dur, 0.5) * 0.15
    return lp(s, 900) * adsr(len(s), 0.003, 0.1, 0.7, 0.03)


def arp_note(name, dur):
    return lp(pulse(hz(name) * 2, dur, 0.125), 4000) * np.exp(-_t(dur) * 18)


def doum():
    t = _t(0.4)
    f = 60 + 90 * np.exp(-t * 28)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7)


def tak(seed=1):
    t = _t(0.1)
    n = hp(np.random.default_rng(seed).uniform(-1, 1, len(t)), 2500)
    return (n * 0.8 + np.sin(2 * np.pi * 1200 * t) * 0.5) * np.exp(-t * 60)


def ka(seed=2):                                   # soft rim "ka" between beats
    t = _t(0.06)
    return hp(np.random.default_rng(seed).uniform(-1, 1, len(t)), 5000) * np.exp(-t * 90) * 0.5


def blip():
    """8-bit entrance blip: fast up-arpeggio on the Hijaz notes."""
    out = []
    for nm in ["D5", "F#5", "A5", "D6"]:
        out.append(pulse(hz(nm), 0.045, 0.25) * adsr(int(0.045 * SR), 0.001, 0.01, 0.8, 0.005))
    return np.concatenate(out) * 0.5


def whoosh(dur=0.6, seed=3):
    n = np.random.default_rng(seed).normal(0, 1, int(SR * dur))
    sweep = np.concatenate([lp(n[: len(n) // 2], 1500), hp(n[len(n) // 2:], 1500)])
    return sweep * np.sin(np.pi * np.linspace(0, 1, len(n))) ** 2 * 0.35


def sonic_logo():
    """The signature: D Eb F# A D (fast) -> held D chord + bell + soft boom."""
    total = 2.8
    out = np.zeros(int(SR * total))
    step = 0.085
    for i, nm in enumerate(LOGO_NOTES):
        s = lead(nm, 0.16 if i < 4 else 1.6)
        if i == 4:
            s = s * np.exp(-_t(1.6) * 1.6)
        add(out, s, i * step, 0.8)
    t = _t(2.2)
    chord = sum(tri(hz(n), 2.2) for n in ["D3", "A3", "D4", "F#4"]) * np.exp(-t * 1.4) * 0.25
    bell = sum(np.sin(2 * np.pi * hz("D6") * m * t) / (j + 1) for j, m in enumerate([1, 2.76, 5.4])) * np.exp(-t * 2.2)
    boom = np.sin(2 * np.pi * (40 + 50 * np.exp(-t * 8)) * t) * np.exp(-t * 3)
    add(out, chord, 4 * step, 1.0)
    add(out, bell, 4 * step, 0.35)
    add(out, boom, 4 * step, 0.7)
    return echo(out, 0.21, 0.3, 0.3)


def add(track, sig, at, gain=1.0):
    i = int(at * SR)
    if i >= len(track):
        return
    j = min(len(track), i + len(sig))
    track[i:j] += sig[: j - i] * gain


# ---- arrangement helpers ---------------------------------------------------------
def play_hook(tr, start, inst, gain, bars=range(4), stretch=1.0):
    for b in bars:
        row = HOOK[b % 4]
        for k, nm in enumerate(row):
            if nm == ".":
                continue
            length = 1
            while k + length < 8 and row[k + length] == ".":
                length += 1
            at = start + (b - bars[0] if hasattr(bars, "__getitem__") else 0) * 8 * E8 * stretch + k * E8 * stretch
            add(tr, inst(nm, length * E8 * stretch * 0.95), at, gain)


def groove(tr, start, end, full=True):
    """Maqsum: D T . T D . T .  (+ bass + arp)."""
    bar_len = 8 * E8
    b = 0
    t = start
    while t < end - 0.05:
        root = BASS_ROOTS[b % 4]
        for k, hit in enumerate("DT.TD.T."):
            at = t + k * E8
            if at >= end:
                break
            if hit == "D":
                add(tr, doum(), at, 0.8)
            elif hit == "T":
                add(tr, tak(seed=b * 8 + k), at, 0.35)
            else:
                add(tr, ka(seed=b * 8 + k), at, 0.3)
            if k in (0, 3, 4, 6):
                add(tr, bass(root, E8 * 0.9), at, 0.45)
        if full:
            ch = CHORDS[b % 4]
            for k in range(16):
                at = t + k * E8 / 2
                if at < end:
                    add(tr, arp_note(ch[k % 3], E8 / 2), at, 0.07)
        t += bar_len
        b += 1


def score(total=30.0, cuts=(), logo_at=27.0, out_path="music.wav", blips=(), sections=None):
    """sections: dict with 'intro_end', 'groove_end' (cat/breakdown), 'teaser_start'."""
    sec = sections or {}
    intro_end = sec.get("intro_end", 3.0)
    groove_end = sec.get("groove_end", 21.5)
    teaser_start = sec.get("teaser_start", 23.5)
    tr = np.zeros(int(SR * total))
    lead_tr = np.zeros_like(tr)

    # 1) intro over the map: the hook on a music box, slow, with a low pad
    t = _t(intro_end + 0.5)
    add(tr, (np.sin(2 * np.pi * hz("D2") * t) + 0.5 * np.sin(2 * np.pi * hz("A2") * t)) * np.minimum(1, t) * 0.12, 0)
    play_hook(lead_tr, 0.15, musicbox, 0.55, bars=[0, 1], stretch=intro_end / (16 * E8) * 0.98)

    # 2) the groove + hook on the 8-bit lead (alley tour + cast)
    groove(tr, intro_end, groove_end)
    bar_len = 8 * E8
    t0 = intro_end
    rep = 0
    while t0 + 4 * bar_len <= groove_end + bar_len:
        play_hook(lead_tr, t0, lead, 0.5 if rep % 2 == 0 else 0.42, bars=[0, 1, 2, 3])
        t0 += 4 * bar_len
        rep += 1

    # 3) breakdown for Kahraman: drums out, hook bar 1-2 on the music box
    play_hook(lead_tr, groove_end + 0.1, musicbox, 0.5, bars=[0, 1], stretch=0.9)

    # 4) episode teaser: slow, sad answer phrase on the music box + pad
    t = _t(logo_at - teaser_start)
    pad = sum(np.sin(2 * np.pi * hz(n) * t) for n in ["G2", "D3", "Bb3"]) * 0.07 * np.minimum(1, t * 2)
    add(tr, pad, teaser_start)
    play_hook(lead_tr, teaser_start + 0.2, musicbox, 0.5, bars=[2, 3], stretch=1.45)

    # 5) sonic logo
    add(tr, sonic_logo(), logo_at, 1.0)

    for c in cuts:
        add(tr, whoosh(seed=int(c * 7)), max(0, c - 0.35), 0.6)
    for b in blips:
        add(tr, blip(), b, 0.5)

    mix = hp(tr + echo(lead_tr, delay=E8 * 1.5, fb=0.3, mix=0.3), 38)   # no useless sub rumble on phones
    fade = int(SR * 0.6)
    mix[-fade:] *= np.linspace(1, 0, fade)
    mix = np.tanh(mix / (np.max(np.abs(mix)) + 1e-9) * 1.6) * 0.9   # gentle glue
    left = mix + 0.1 * np.roll(lead_tr, 300) / (np.max(np.abs(lead_tr)) + 1e-9)
    right = mix - 0.1 * np.roll(lead_tr, 300) / (np.max(np.abs(lead_tr)) + 1e-9)
    stereo = np.stack([left, right], axis=1)
    stereo /= np.max(np.abs(stereo)) + 1e-9
    stereo *= 0.89
    write(out_path, stereo)
    return out_path


def write(path, stereo):
    if stereo.ndim == 1:
        stereo = np.stack([stereo, stereo], axis=1)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(stereo, -1, 1) * 32767).astype(np.int16).tobytes())


if __name__ == "__main__":
    from pathlib import Path
    out = Path(__file__).resolve().parents[1] / "assets/audio"
    out.mkdir(parents=True, exist_ok=True)
    logo = sonic_logo(); logo = logo / np.max(np.abs(logo)) * 0.89
    write(out / "sonic_logo.wav", logo)
    # a 20-second loopable theme for episodes
    score(20.0, cuts=(), logo_at=17.5, out_path=out / "theme_20s.wav",
          sections={"intro_end": 2.0, "groove_end": 15.0, "teaser_start": 15.5})
    print("ok")
