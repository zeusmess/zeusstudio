"""Shared episode engine (ep03+): voice-driven lips, karaoke captions, character busts, mixing.

An episode module sets  epkit.VO_DIR, epkit.LINES, epkit.SPEAKER  and then uses the helpers.
If a VO file is missing, its length is estimated from the text and the mouth moves on a
synthetic envelope, so the whole episode can be previewed before the voices exist.
"""
import math
import subprocess
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw
from style import font as _font
from characters import (youssef_body, youssef_head, dahshan_body, dahshan_head, barai_body, barai_head,
                        mamoun_body, mamoun_head, nawara_body, nawara_head, wanas_body, wanas_head,
                        shehata_body, shehata_head, youssef_shirt_body)
from trailer import layer, paste, ease
import music

W, H, FPS = 1080, 1920, 30
VO_DIR = None
LINES = []
SPEAKER = {}
TEXTS = {}          # file id -> text, for length estimates when the wav is missing
CREAM = (255, 240, 190)


def has_vo(fid):
    return (VO_DIR / f"{fid}.wav").exists()


@lru_cache(None)
def vo_len(fid):
    f = VO_DIR / f"{fid}.wav"
    if not f.exists():
        txt = TEXTS.get(fid, "")
        return round(0.4 + 0.075 * len(txt.replace(" ", "")) + 0.35 * txt.count("…"), 2)
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)],
                         capture_output=True, text=True).stdout.strip()
    return float(out)


@lru_cache(None)
def vo_env(fid):
    f = VO_DIR / f"{fid}.wav"
    if not f.exists():
        n = int(vo_len(fid) * 100)
        k = np.arange(n) / 100
        return np.clip(0.55 + 0.45 * np.sin(k * 2 * math.pi * 3.1) * np.sin(k * 2 * math.pi * 0.7 + 1), 0, 1)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-f", "f32le", "-ac", "1", "-ar", "16000", "-"],
                         capture_output=True).stdout
    x = np.frombuffer(raw, np.float32)
    n = len(x) // 160
    env = np.sqrt((x[: n * 160].reshape(n, 160) ** 2).mean(axis=1))
    env = np.convolve(env, np.ones(3) / 3, mode="same")
    return env / (np.percentile(env, 95) + 1e-9)


def speaking(who, t):
    for a, b, s, text, f, fs in LINES:
        if s == who and a - 0.05 <= t <= b + 0.1:
            env = vo_env(f)
            i = int((t - fs) * 100)
            return float(min(1.0, env[i] * 1.15)) if 0 <= i < len(env) else 0.0
    return 0.0


def q(x, n=4):
    return round(max(0.0, min(1.0, x)) * (n - 1)) / (n - 1)


@lru_cache(None)
def word_times(i):
    a, b, who, text, f, fs = LINES[i]
    words = text.replace("\n", " ").split()
    env = vo_env(f)
    w = np.array([len(x) for x in words], float)
    cw = np.concatenate([[0], np.cumsum(w)]) / w.sum()
    i0, i1 = max(0, int((a - fs) * 100)), min(len(env), int((b - fs) * 100) + 1)
    cv = np.cumsum((env[i0:i1] > 0.18).astype(float)); cv /= max(cv[-1], 1)
    return [fs + (i0 + int(np.searchsorted(cv, c + 1e-6))) / 100 for c in cw[:-1]]


@lru_cache(None)
def caption_img(i, lit, cur):
    a, b, who, text, f, fs = LINES[i]
    name, col = SPEAKER[who]
    lines = [ln.split() for ln in text.split("\n")]
    h = 90 + 74 * len(lines)
    size = 42
    fnt = _font("Cairo", size)
    space = fnt.getlength(" ") + 6

    def draw(c):
        c.rect(40, 10, W - 40, h - 10, (12, 9, 22, 215), r=40)
        c.text(W / 2, 54, name, fnt_name="Cairo", size=30, fill=col)
        k = 0
        for li, ws in enumerate(lines):
            widths = [fnt.getlength(x, direction="rtl", language="ar") for x in ws]
            x = W / 2 + (sum(widths) + space * (len(ws) - 1)) / 2
            for wd_, wd in zip(ws, widths):
                colr = col if k == cur else ((255, 255, 255) if k < lit else (120, 114, 150))
                c.text(x, 110 + li * 72, wd_, fnt_name="Cairo", size=size, fill=colr, anchor="rm")
                x -= wd + space
                k += 1
    return layer(W, h, draw)


def captions(fr, t, y=1640):
    for i, (a, b, who, text, f, fs) in enumerate(LINES):
        if a - 0.15 <= t <= b + 0.25:
            al = ease((t - a + 0.15) / 0.2) * (1 - ease((t - b - 0.05) / 0.2))
            lit = sum(1 for x in word_times(i) if x <= t)
            img = caption_img(i, lit, lit - 1 if t <= b + 0.05 else -1)
            paste(fr, img, W / 2, y + img.height / 2 - 60, al)


# ---- characters -------------------------------------------------------------------------------
RIGS = {"y": (youssef_body, youssef_head, 1.0), "d": (dahshan_body, dahshan_head, 1.0),
        "b": (barai_body, barai_head, 1.0), "m": (mamoun_body, mamoun_head, 1.0),
        "n": (nawara_body, nawara_head, 0.8), "w": (wanas_body, wanas_head, 0.95),
        "s": (shehata_body, shehata_head, 0.95), "Y": (youssef_shirt_body, youssef_head, 1.0)}
PHASE = {"Y": 0, "y": 0, "d": 13, "b": 7, "m": 21, "n": 3, "w": 17, "s": 29}


@lru_cache(None)
def bust(who, expr="neutral", mouth=0.0, blink=0.0, look=0.0):
    body, head, sc = RIGS[who]
    k = 1.5 * sc

    def draw(c):
        c.at(400, 340, k); body(c)
        c.at(400, 340, k); head(c, expr, blink, mouth, look)
    return layer(800, 1300, draw)


def put(fr, who, x, face_y, expr="neutral", t=0.0, scale=1.0, alpha=1.0, look=0.0, mouth=None, rig=None):
    m = q(speaking(who, t)) if mouth is None else mouth
    blink = 1.0 if (t * 10 + PHASE[who]) % 37 < 1.2 else 0.0
    img = bust(rig or who, expr, m, blink, look)
    dy = math.sin(t * 1.7 + PHASE[who] * 0.3) * 4
    dx = 0.0
    if expr == "cry":
        dy += math.sin(t * 38) * 3; dx = math.sin(t * 29) * 2
    if scale != 1.0:
        img = img.resize((int(img.width * scale), int(img.height * scale)), Image.BILINEAR)
    if alpha < 1:
        a = img.getchannel("A").point(lambda v: int(v * alpha)); img = img.copy(); img.putalpha(a)
    fr.alpha_composite(img, (int(x - 400 * scale + dx), int(face_y - 340 * scale + dy)))


def tears(fr, t, fx, fy, k=1.5):
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    for i, sx in enumerate((-1, 1)):
        p = ((t + i * 0.55) % 1.3) / 1.3
        x = fx + sx * 40 * k; y = fy + p * 70 * k
        d.ellipse([x - 6, y - 9, x + 6, y + 9], fill=(150, 210, 255, int(230 * (1 - p))))
    fr.alpha_composite(ov)


@lru_cache(None)
def full_body(who, expr="neutral", scale=1.0, pose="stand", ph=0):
    body, head, sc = RIGS[who]
    k = scale * sc
    w, h = int(420 * scale) + 40, int(860 * scale) + 40

    def draw(c):
        c.at(w / 2, 240 * scale, k); body(c, pose, ph / 8)
        c.at(w / 2, 240 * scale, k); head(c, expr)
    return layer(w, h, draw)


def tint(fr, col, a):
    fr.alpha_composite(Image.new("RGBA", (W, H), col + (int(255 * a),)))


def zoom(fr, z, cx=W / 2, cy=H / 2):
    z = max(1.0, z)
    cw, ch = W / z, H / z
    cx = min(max(cx, cw / 2), W - cw / 2); cy = min(max(cy, ch / 2), H - ch / 2)
    return fr.crop((int(cx - cw / 2), int(cy - ch / 2), int(cx + cw / 2), int(cy + ch / 2))).resize((W, H))


def rain(fr, t, n=140, seed=3, col=(170, 190, 230, 120)):
    rng = np.random.default_rng(seed)
    xs, ys, sp = rng.uniform(0, W + 300, n), rng.uniform(0, H, n), rng.uniform(1800, 2600, n)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    for x, y, s in zip(xs, ys, sp):
        yy = (y + t * s) % (H + 100) - 50
        xx = x - (yy * 0.18)
        d.line([(xx, yy), (xx - 9, yy + 46)], fill=col, width=3)
    fr.alpha_composite(ov)


# ---- sound helpers ----------------------------------------------------------------------------
def mix_voices(mix, n, rng, room=0.2, outdoor=()):
    SR = music.SR
    from scipy.signal import fftconvolve
    vo = np.zeros(n)
    for a, b, who, text, f, fs in LINES:
        if not has_vo(f):
            continue
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(VO_DIR / f"{f}.wav"), "-f", "f32le", "-ac", "1",
                              "-ar", str(SR), "-"], capture_output=True).stdout
        music.add(vo, np.frombuffer(raw, np.float32).astype(np.float64), fs, 1.0)
    k = np.arange(int(0.45 * SR)) / SR
    ir = rng.normal(0, 1, len(k)) * np.exp(-k * 13); ir = music.lp(ir, 3500); ir /= np.sqrt((ir ** 2).sum())
    vo = vo + fftconvolve(vo, ir)[: n] * room
    duck = np.convolve(np.abs(vo) > 0.02, np.ones(int(0.3 * SR)) / (0.3 * SR), mode="same")
    mix = mix * (1 - 0.6 * np.clip(duck * 3, 0, 1)) + vo * 1.4
    fade = int(SR * 0.4); mix[-fade:] *= np.linspace(1, 0, fade)
    mix /= np.max(np.abs(mix)) + 1e-9
    return mix * 0.89


def sad_pad(tr, notes, a, b, g, cutoff=900):
    SR = music.SR
    k = np.arange(int((b - a) * SR)) / SR
    env = np.minimum(1, k / 1.5) * np.minimum(1, (b - a - k) / 1.5)
    sig = sum(music.lp(np.sign(np.sin(2 * np.pi * music.hz(nm) * k * (1 + d))) * 0.3, cutoff)
              for nm in notes for d in (-0.004, 0.004))
    music.add(tr, sig * env * g, a)


def piano(note, dur=2.2):
    """Soft felt-piano-ish tone (sine partials + fast attack, long decay)."""
    SR = music.SR
    k = np.arange(int(dur * SR)) / SR
    f = music.hz(note)
    sig = (np.sin(2 * np.pi * f * k) + 0.35 * np.sin(2 * np.pi * 2 * f * k) * np.exp(-k * 3)
           + 0.12 * np.sin(2 * np.pi * 3 * f * k) * np.exp(-k * 5))
    return music.lp(sig * np.minimum(1, k / 0.006) * np.exp(-k * 1.6), 2600)


def play_seq(tr, seq, start, beat, g=0.3, voice=piano):
    """seq: list of (note or None, beats)."""
    t = start
    for nm, bt in seq:
        if nm:
            for x in (nm if isinstance(nm, tuple) else (nm,)):
                music.add(tr, voice(x), t, g)
        t += bt * beat
    return t
