"""Trailer «حارة ٨ بِت» — long cut (45 s): neon rooftops -> the street alive
(tuk-tuks, donkey + robabekia cart, ful cart, pigeons, street football)
-> characters in lit windows -> teaser questions -> blackout where only the
creator's eye stays on and winks -> logo.
Run: python3 page5/tools/trailer3.py  -> page5/out/trailer_long_45s.mp4
"""
import math
import subprocess
import wave
import numpy as np
from functools import lru_cache
from PIL import Image
from style import NIGHT, ROOT
from characters import kahraman
from trailer import layer, text_layer, paste, ease, door_wipe, ALLEY
import trailer2 as t2
from street import tuktuk, robabekia_cart, ful_cart, pigeon, ball
import music

W, H, FPS, DUR = 1080, 1920, 30, 45.0
OUT = ROOT / "out"
T_PAN, T_STREET, T_WIN = 4.0, 8.0, 20.0
T_Q = T_WIN + 6 * t2.WD
T_OFF, T_LOGO = T_Q + 5.4, T_Q + 7.9
GROUND = 1885
SD = T_WIN - T_STREET                   # street sequence length

# street choreography (seconds inside the street sequence)
TT1 = (0.8, 3.6)       # tuk-tuk 1, right -> left
TT2 = (7.6, 10.2)      # tuk-tuk 2, left -> right
CART = (3.2, 11.6)     # donkey + robabekia cart, right -> left
BALL = (3.0, 4.6)
PIGEONS = (0.2, 6.5)
HORNS = (TT1[0] + 0.9, TT1[0] + 1.15, TT2[0] + 0.8, TT2[0] + 1.0)


@lru_cache(None)
def tt_img(q, flip=1, color=0):
    body = [(40, 70, 150), (38, 150, 140)][color]
    return layer(720, 340, lambda c: (c.at(400 if flip > 0 else 320, 320, 1.0, flip), tuktuk(c, q * math.pi / 4, body=body)))


@lru_cache(None)
def cart_img(q, call):
    def draw(c):
        c.at(470, 380, 1.0)
        robabekia_cart(c, q * math.pi / 6, call)
        c.at(720, 380 - 255, 0.34)          # Kahraman riding on the old TV (hidden!)
        kahraman(c)
    return layer(980, 400, draw)


@lru_cache(None)
def ful_img(q):
    return layer(420, 480, lambda c: (c.at(210, 470, 1.0), ful_cart(c, q * 0.18)))


@lru_cache(None)
def birds_img(q):
    return layer(420, 220, lambda c: [pigeon(c, 60 + i * 60, 60 + (i % 3) * 40, q * 0.9 + i, 1.6) for i in range(6)])


@lru_cache(None)
def ball_img(q):
    return layer(80, 80, lambda c: ball(c, 40, 40, 30, q * 0.5))


@lru_cache(None)
def bubble():
    def draw(c):
        c.rect(10, 10, 470, 130, (255, 255, 255), r=40)
        c.poly([(330, 120), (380, 120), (400, 170)], (255, 255, 255))
        c.text(240, 70, "روبابيكيا… بيكيا!", size=54, fill=(120, 40, 40))
    return layer(480, 180, draw)


@lru_cache(None)
def alley_hi():
    """The night alley re-rendered at 2x (2160x3840) straight from the vector code."""
    import style
    import make_world
    grab = {}
    orig = style.Canvas.save

    def keep(self, path):
        grab["img"] = self.img.resize((self.w * 2, self.h * 2), Image.LANCZOS).convert("RGBA")
        return path
    style.Canvas.save = keep
    try:
        make_world.alley("night")
    finally:
        style.Canvas.save = orig
    return grab["img"]


def lerp_x(t, span, x0, x1):
    p = (t - span[0]) / (span[1] - span[0])
    return x0 + (x1 - x0) * p, 0 <= p <= 1


@lru_cache(None)
def caption_panel():
    return layer(W, 220, lambda c: c.rect(80, 30, W - 80, 190, (20, 16, 40, 215), r=50))


def street_frame(t):
    big = alley_hi()
    drift = (big.width - W) * (0.15 + 0.7 * t / SD)
    fr = big.crop((int(drift), big.height - H, int(drift) + W, big.height))
    # pigeons crossing the sky
    if PIGEONS[0] <= t <= PIGEONS[1]:
        x, _ = lerp_x(t, PIGEONS, -400, 1300)
        paste(fr, birds_img(int(t * 12) % 8), x, 560 - math.sin(t * 1.3) * 60, scale=1.3)
    # ful cart parked on the right
    paste(fr, ful_img(int(t * 10) % 10), 1700 - drift, GROUND - 300, 1.0, scale=1.25)
    # street football rolling across
    x, on = lerp_x(t, BALL, -60, 1160)
    if on:
        paste(fr, ball_img(int(t * 30) % 13), x, GROUND - 45 - abs(math.sin(t * 9)) * 60, scale=1.5)
    # the donkey cart, slow, the man calls «روبابيكيا»
    x, on = lerp_x(t, CART, 1700, -800)
    if on:
        calling = 4.6 < t < 9.6
        img = cart_img(int(t * 8) % 12, calling)
        paste(fr, img, x, GROUND - img.height * 1.4 / 2 + 28, scale=1.4)
        if calling:
            paste(fr, bubble(), x - 60, GROUND - 720, ease((t - 4.6) / 0.3), scale=1.1 + 0.08 * math.sin(t * 6) ** 2)
    # tuk-tuks
    x, on = lerp_x(t, TT1, 1600, -600)
    if on:
        paste(fr, tt_img(int(t * 24) % 8, 1, 0), x, GROUND - 215, scale=1.45)
    x, on = lerp_x(t, TT2, -600, 1600)
    if on:
        paste(fr, tt_img(int(t * 24) % 8, -1, 1), x, GROUND - 215, scale=1.45)
    # captions
    a = ease((t - 0.3) / 0.5) * (1 - ease((t - 3.0) / 0.4))
    b = ease((t - 6.2) / 0.5) * (1 - ease((t - 10.4) / 0.4))
    paste(fr, caption_panel(), W / 2, 260, max(a, b))
    paste(fr, text_layer("وتحت… الحارة صاحية", 84), W / 2, 260, a)
    paste(fr, text_layer("حارة مصرية… أصلية", 84), W / 2, 260, b)
    return fr


def frame_at(t):
    if t < T_PAN:
        fr = t2.rooftop_frame(t, 0)
        a = ease((t - 0.3) / 0.6) * (1 - ease((t - 3.4) / 0.4))
        paste(fr, text_layer("كل ليلة…", 90), W / 2, 330, a)
    elif t < T_STREET:
        p = ease((t - T_PAN) / (T_STREET - T_PAN))
        fr = t2.rooftop_frame(t, (t2.RW - W) * p)
        a = ease((t - T_PAN - 0.4) / 0.5) * (1 - ease((t - T_STREET + 0.6) / 0.4))
        paste(fr, text_layer("الحارة بتنوّر…", 90), W / 2, 330, a)
    elif t < T_WIN:
        fr = street_frame(t - T_STREET)
    elif t < T_Q:
        fr = t2.windows_frame(t - T_WIN)
    elif t < T_OFF:
        fr = t2.question_frame(t - T_Q)
    elif t < T_LOGO:
        tt = t - T_OFF
        if tt < 0.5:
            fr = t2.rooftop_frame(t, t2.RW - W)
        else:
            fr = t2.rooftop_frame(t, t2.RW - W, lights=0, only_eye=True,
                                  eye_wink=(1.3 < tt < 1.55) or (tt > 2.2))
            fr.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(140 * ease((tt - 0.5) / 0.3)))))
            if tt > 2.2:
                fr.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * ease((tt - 2.2) / 0.3)))))
    else:
        fr = t2.logo_frame(t - T_LOGO)
    for c in (T_STREET, T_WIN, T_Q, T_LOGO):
        if c - 0.35 <= t < c + 0.35:
            door_wipe(fr, (t - (c - 0.35)) / 0.7)
    return fr


# ---- sound design ------------------------------------------------------------
def sfx(wav_path):
    with wave.open(str(wav_path)) as w:
        sr, n = w.getframerate(), w.getnframes()
        d = np.frombuffer(w.readframes(n), np.int16).reshape(-1, 2).astype(np.float64) / 32767
    t = np.arange(n) / sr
    rng = np.random.default_rng(1)
    L, R = d[:, 0], d[:, 1]

    def put(sig, at, pan=0.0, g=1.0):
        i = int(at * sr); j = min(n, i + len(sig))
        if i >= n:
            return
        L[i:j] += sig[: j - i] * g * (1 - pan) / 2 * 2
        R[i:j] += sig[: j - i] * g * (1 + pan) / 2 * 2

    # neon buzz on the rooftops and at the blackout
    buzz = (np.sign(np.sin(2 * np.pi * 100 * t)) * 0.5 + rng.normal(0, 0.3, n)) * 0.02
    buzz *= ((t > 0.6) & (t < T_STREET)) | ((t > T_OFF) & (t < T_OFF + 0.5))
    L += buzz; R += buzz
    # tuk-tuk engines (two-stroke putter), panned with the motion
    for span, direction in ((TT1, -1), (TT2, 1)):
        a0, a1 = T_STREET + span[0], T_STREET + span[1]
        k = np.arange(int((a1 - a0 + 0.6) * sr)) / sr
        eng = np.sign(np.sin(2 * np.pi * 38 * k + 3 * np.sin(2 * np.pi * 4 * k))) * 0.5 + rng.normal(0, 0.25, len(k))
        eng = music.lp(eng, 1400) * np.sin(np.pi * np.clip(k / (a1 - a0 + 0.6), 0, 1)) ** 1.5 * 0.35
        put(eng, a0 - 0.3, pan=0)
    # horns «تيت تيت»
    for h in HORNS:
        k = np.arange(int(0.16 * sr)) / sr
        horn = (np.sign(np.sin(2 * np.pi * 740 * k)) + np.sign(np.sin(2 * np.pi * 932 * k))) * 0.25
        put(music.lp(horn, 3000) * np.minimum(1, (0.16 - k) * 40), T_STREET + h, g=0.6)
    # donkey hooves + cart creak
    for i in range(int((CART[1] - CART[0]) / 0.36)):
        put(music.tak(seed=500 + i)[: int(0.06 * sr)] * 0.5, T_STREET + CART[0] + i * 0.36, g=0.35)
    # pigeon wings
    for i in range(10):
        put(music.hp(rng.normal(0, 1, int(0.05 * sr)), 1500) * 0.3, T_STREET + PIGEONS[0] + i * 0.08)
    # ball bounces
    for i in range(6):
        put(music.doum()[: int(0.15 * sr)] * 0.4, T_STREET + BALL[0] + i * 0.3)
    # blackout clunk + eye wink tick
    k = np.arange(int(0.5 * sr)) / sr
    put(np.sin(2 * np.pi * (70 + 80 * np.exp(-k * 30)) * k) * np.exp(-k * 12) * 0.8, T_OFF + 0.5)
    put(music.blip()[: int(0.12 * sr)] * 0.6, T_OFF + 1.3)
    d = np.stack([L, R], axis=1)
    d /= max(1.0, np.max(np.abs(d)) / 0.89)
    music.write(wav_path, d)


def render(preview=None):
    if preview:
        for tt in preview:
            frame_at(tt).convert("RGB").save(OUT / f"p3_{tt:05.2f}.png")
        return
    wav = OUT / "trailer3_music.wav"
    music.score(DUR, cuts=(T_STREET, T_WIN, T_Q, T_LOGO), logo_at=T_LOGO + 0.15, out_path=wav,
                blips=tuple(T_WIN + i * t2.WD + 0.15 for i in range(6)),
                sections={"intro_end": T_PAN, "groove_end": T_Q, "teaser_start": T_Q})
    sfx(wav)
    out = OUT / "trailer_long_45s.mp4"
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-", "-i", str(wav), "-c:v", "libx264", "-preset", "medium", "-crf", "18",
           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-af", "loudnorm=I=-14:TP=-1.5",
           "-shortest", "-movflags", "+faststart", str(out)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in range(int(DUR * FPS)):
        proc.stdin.write(frame_at(f / FPS).convert("RGB").tobytes())
    proc.stdin.close(); proc.wait()
    wav.unlink(missing_ok=True)
    return out


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "preview":
        render([T_STREET + x for x in (1.0, 2.2, 3.9, 6.0, 8.5, 10.6)])
    else:
        print(render())
