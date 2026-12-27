"""Trailer #2 «حارة ٨ بِت» — "the alley lights up at night".
Rooftops with wires and flickering neon signs (one of them is the creator's
eye, which winks: a hidden signature), characters revealed in lit windows,
three teaser questions, a blackout where only the eye stays on, then the logo.
Run: python3 page5/tools/trailer2.py  -> page5/out/trailer2_30s.mp4
"""
import math
import random
import subprocess
import wave
import numpy as np
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFilter
from style import Canvas, NIGHT, ROOT, S
from characters import CAST, kahraman
from trailer import layer, text_layer, paste, ease, ease_back, door_wipe, LOGO_IMG
import music

W, H, FPS, DUR = 1080, 1920, 30, 30.0
OUT = ROOT / "out"

# timeline
T_ROOF, T_PAN, T_WIN, T_Q, T_OFF, T_LOGO = 0.0, 4.0, 8.0, 19.6, 25.0, 27.5
WD = 2.2
WIN_ORDER = ["youssef", "wanas", "dahshan", "nawara", "barai"]
QUESTIONS = ["مين بيكتب الجوابات من غير إمضا؟", "إيه اللي في جواب أبو يوسف؟", "والكرسي الفاضي… مستني مين؟"]

NEON = {"pink": (255, 70, 150), "amber": (255, 170, 0), "cyan": (60, 220, 255),
        "yellow": (255, 214, 102), "green": (80, 240, 170), "red": (235, 40, 60)}


# ---- neon helpers --------------------------------------------------------------
def neonize(shape_rgba, color, glow=14):
    """shape_rgba: white strokes on transparent. Returns glowing neon RGBA."""
    a = shape_rgba.getchannel("A")
    col = Image.new("RGBA", shape_rgba.size, color + (0,))
    col.putalpha(a)
    g1 = col.filter(ImageFilter.GaussianBlur(glow))
    g2 = col.filter(ImageFilter.GaussianBlur(glow / 3))
    core = Image.new("RGBA", shape_rgba.size, tuple(min(255, c + 150) for c in color) + (0,))
    core.putalpha(a)
    out = Image.new("RGBA", shape_rgba.size, (0, 0, 0, 0))
    for im in (g1, g1, g2, core):
        out.alpha_composite(im)
    return out


def flicker(t, seed, on_at=0.0, stable=0.6):
    """0..1 brightness: off before on_at, a nervous flicker, then mostly on with rare drops."""
    if t < on_at:
        return 0.0
    dt = t - on_at
    rnd = random.Random(int(t * 30) * 7919 + seed)
    if dt < stable:
        return 1.0 if rnd.random() < 0.55 else 0.12
    return 0.25 if rnd.random() < 0.025 else 1.0


def eye_outline(cx, cy, k, squash=1.0):
    """Centre line of the creator's eye band: a rounded diamond
    (45-degree sides into a circular top/bottom), as in the source logo."""
    r, c0 = 241.5, 21.5          # arc radius and its centre offset (logo units)
    pts = [(-320, 0)]
    for i in range(31):          # top arc, left -> right
        a = math.radians(-45 + 90 * i / 30)
        pts.append((r * math.sin(a), c0 - r * math.cos(a)))
    pts.append((320, 0))
    for i in range(31):          # bottom arc, right -> left
        a = math.radians(45 - 90 * i / 30)
        pts.append((r * math.sin(a), -c0 + r * math.cos(a)))
    pts.append((-320, 0))
    return [(cx + x * k, cy + y * k * squash) for x, y in pts]


def eye_logo(c, cx, cy, k, col, wink=False):
    if wink:
        c.line(eye_outline(cx, cy, k, squash=0.12), col, 30 * k)
        return
    c.line(eye_outline(cx, cy, k), col, 30 * k)
    c.arc(cx - 88 * k, cy - 88 * k, cx + 88 * k, cy + 88 * k, 0, 360, col, 30 * k)


@lru_cache(None)
def neon_text(txt, size, color, w=900, h=220, font="Lalezar"):
    shape = layer(w, h, lambda c: c.text(w / 2, h / 2, txt, fnt_name=font, size=size, fill=(255, 255, 255)))
    return neonize(shape, color)


@lru_cache(None)
def neon_shape(kind, color, wink=False):
    w, h = 360, 300

    def draw(c):
        white = (255, 255, 255)
        if kind == "moon":
            c.arc(80, 50, 280, 250, 60, 300, white, 14)
            c.arc(130, 40, 300, 210, 90, 250, white, 10)
        elif kind == "cup":
            c.line([(110, 120), (130, 250), (230, 250), (250, 120), (110, 120)], white, 12)
            c.arc(240, 140, 300, 210, 270, 90, white, 10)
            for x in (150, 180, 210):
                c.line([(x, 100), (x - 10, 70), (x, 40)], white, 8)
        elif kind == "cat":
            pts = [(120, 260), (110, 180), (130, 130), (125, 70), (155, 105), (205, 105), (235, 70), (230, 130),
                   (250, 180), (240, 260), (120, 260)]
            c.line(pts, white, 11)
            c.arc(230, 190, 320, 270, 270, 90, white, 10)
            c.circle(160, 140, 8, white); c.circle(200, 140, 8, white)
        elif kind == "eye":
            eye_logo(c, 180, 150, 0.42, white, wink)
    img = layer(w, h, draw)
    # punch the pupil ring for the eye (alpha cut)
    return neonize(img, color)


@lru_cache(None)
def creator_eye(wink=False):
    return neon_shape("eye", NEON["cyan"], wink)


# ---- rooftop panorama -------------------------------------------------------------
RW = 2160
SIGNS = [  # (kind, x, y, color, on_at, seed)
    ("moon", 300, 820, "yellow", 0.6, 1),
    ("title", 1080, 760, "amber", 1.3, 2),
    ("cup", 560, 1000, "pink", 2.0, 3),
    ("cat", 1720, 900, "green", 2.6, 4),
    ("eye", 1420, 640, "cyan", 3.1, 5),
    ("arrow", 1950, 760, "pink", 3.5, 6),
]


@lru_cache(None)
def rooftop_bg():
    def draw(c):
        bands = [(14, 11, 30), (20, 16, 40), (28, 22, 54), (36, 29, 68)]
        for i, col in enumerate(bands):
            c.rect(0, i * 260, RW, H, col)
        rnd = random.Random(11)
        for _ in range(90):
            c.circle(rnd.uniform(0, RW), rnd.uniform(0, 900), rnd.uniform(1.2, 3.2), NIGHT["star"])
        c.circle(1880, 220, 70, NIGHT["moon"]); c.circle(1910, 200, 66, bands[0])
        # far skyline
        x = 0
        while x < RW:
            w, h = rnd.randint(100, 200), rnd.randint(250, 520)
            c.rect(x, 1250 - h, x + w, 1400, (30, 25, 58))
            x += w + rnd.randint(0, 20)
        c.rect(700, 560, 744, 1250, (30, 25, 58)); c.poly([(700, 560), (744, 560), (722, 480)], (30, 25, 58))
        # near rooftops
        roofs = [(0, 1180, 520), (520, 1260, 900), (900, 1120, 1300), (1300, 1220, 1700), (1700, 1160, RW)]
        for x0, top, x1 in roofs:
            c.rect(x0, top, x1, H, (52, 40, 70))
            c.rect(x0 - 6, top - 26, x1 + 6, top, (82, 60, 80), r=6)           # parapet
            for xx in range(int(x0) + 30, int(x1) - 30, 70):                    # parapet holes
                c.rect(xx, top - 18, xx + 30, top - 6, (40, 30, 56), r=4)
            c.rect(x0 + 40, top - 110, x0 + 120, top - 26, (70, 56, 84), r=8)   # water tank
            c.ellipse(x1 - 140, top - 120, x1 - 80, top - 70, (96, 80, 110))     # dish
            c.line([(x1 - 110, top - 95), (x1 - 104, top - 26)], (96, 80, 110), 5)
        # pigeon coop (غية حمام) on the middle roof
        c.rect(980, 900, 1220, 1120, (90, 64, 60))
        for i in range(6):
            c.line([(980 + i * 48, 900), (980 + i * 48, 1120)], (60, 44, 46), 5)
        for i in range(5):
            c.line([(980, 900 + i * 55), (1220, 900 + i * 55)], (60, 44, 46), 4)
        c.poly([(960, 900), (1240, 900), (1100, 830)], (110, 74, 62))
        # sign poles
        for k, x, y, *_ in SIGNS:
            c.rect(x - 6, y + 120, x + 6, 1300, (70, 60, 90))
            c.rect(x - 150, y + 116, x + 150, y + 128, (70, 60, 90), r=4)
        # laundry line
        pts = [(1300 + i * 20, 1150 + math.sin(math.pi * i / 20) * 40) for i in range(21)]
        c.line(pts, (180, 170, 200), 3)
        for i, col in enumerate([(240, 240, 240), (90, 140, 200), (255, 196, 40), (38, 150, 140)]):
            x, y = pts[3 + i * 4]
            c.rect(x - 18, y, x + 18, y + 50, col, r=5)
    return layer(RW, H, draw)


@lru_cache(None)
def wires():
    """«الكهارب»: sagging cables between the sign poles, with small bulbs."""
    def draw(c):
        xs = [(s[1], s[2] + 130) for s in SIGNS] + [(RW, 900)]
        xs = sorted(xs)
        for (x0, y0), (x1, y1) in zip(xs, xs[1:]):
            pts = [(x0 + (x1 - x0) * i / 24, y0 + (y1 - y0) * i / 24 + math.sin(math.pi * i / 24) * 90) for i in range(25)]
            c.line(pts, (20, 16, 30), 4)
    return layer(RW, H, draw)


def bulbs(fr, ox, t):
    xs = sorted([(s[1], s[2] + 130) for s in SIGNS] + [(RW, 900)])
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for j, ((x0, y0), (x1, y1)) in enumerate(zip(xs, xs[1:])):
        for i in range(2, 23, 3):
            x = x0 + (x1 - x0) * i / 24 - ox
            y = y0 + (y1 - y0) * i / 24 + math.sin(math.pi * i / 24) * 90 + 10
            if -20 < x < W + 20:
                on = flicker(t, j * 31 + i, 0.2 + 0.05 * (i + j * 7), 0.3)
                col = [(255, 214, 102), (255, 120, 170), (120, 220, 255)][(i + j) % 3]
                d.ellipse([x - 16, y - 16, x + 16, y + 16], fill=col + (int(50 * on),))
                d.ellipse([x - 7, y - 7, x + 7, y + 7], fill=col + (int(255 * max(on, 0.2)),))
    fr.alpha_composite(ov)


def sign_img(kind, color, t):
    if kind == "title":
        return neon_text("حارة ٨ بِت", 150, NEON[color], w=760, h=280)
    if kind == "arrow":
        return neon_text("انزل الحارة", 70, NEON[color], w=420, h=160)
    if kind == "eye":
        wink = (int(t * 10) % 40) in (0, 1, 2)          # winks every 4 s
        return creator_eye(wink)
    return neon_shape(kind, NEON[color])


def rooftop_frame(t, ox, lights=1.0, only_eye=False, eye_wink=None):
    fr = rooftop_bg().crop((int(ox), 0, int(ox) + W, H))
    fr.alpha_composite(wires().crop((int(ox), 0, int(ox) + W, H)))
    if not only_eye and lights > 0:
        bulbs(fr, ox, t)
    for kind, x, y, color, on_at, seed in SIGNS:
        if only_eye and kind != "eye":
            continue
        b = flicker(t, seed, on_at) * (1 if kind == "eye" and only_eye else lights)
        if b <= 0:
            continue
        img = sign_img(kind, color, t) if eye_wink is None or kind != "eye" else creator_eye(eye_wink)
        paste(fr, img, x - ox, y, b)
    return fr


# ---- windows facade --------------------------------------------------------------
WIN_POS = {"youssef": (300, 470), "wanas": (780, 470), "dahshan": (300, 1030),
           "nawara": (780, 1030), "barai": (300, 1590), "kahraman": (780, 1590)}
WW, WH_ = 360, 420


@lru_cache(None)
def facade():
    def draw(c):
        c.rect(0, 0, W, H, (66, 48, 70))
        rnd = random.Random(5)
        for y in range(0, H, 40):                       # brick rows
            off = 0 if (y // 40) % 2 else 40
            for x in range(-off, W, 80):
                c.rect(x + 3, y + 3, x + 77, y + 37, (74, 54, 78) if rnd.random() < 0.7 else (80, 58, 82), r=4)
        for x, y in WIN_POS.values():
            c.arch(x, y + WH_ / 2 + 14, WW / 2 + 14, (150, 96, 70), top=y - WH_ / 2 - 14)
            c.rect(x - WW / 2 - 30, y + WH_ / 2 + 10, x + WW / 2 + 30, y + WH_ / 2 + 34, (150, 96, 70), r=6)
    return layer(W, H, draw)


def window_mask(x, y):
    m = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(m)
    hw = WW / 2
    top = y - WH_ / 2
    d.pieslice([x - hw, top, x + hw, top + 2 * hw], 180, 360, fill=255)
    d.rectangle([x - hw, top + hw, x + hw, y + WH_ / 2], fill=255)
    return m


@lru_cache(None)
def window_content(key):
    x, y = WIN_POS[key]
    room = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(room)
    d.rectangle([x - WW, y - WH_, x + WW, y + WH_], fill=(255, 196, 110, 255))
    d.ellipse([x - 160, y - 300, x + 160, y + 20], fill=(255, 230, 170, 255))   # lamp glow
    if key == "kahraman":
        spr = layer(500, 500, lambda c: (c.at(250, 470, 1.9), kahraman(c)))
        room.alpha_composite(spr, (int(x - 250), int(y + WH_ / 2 - 470)))
    else:
        ch = CAST[key]
        k = 1.12 * ch["scale"]
        spr = layer(560, 700, lambda c: (c.at(280, 260, k), ch["body"](c), c.at(280, 260, k), ch["head"](c, "smile")))
        room.alpha_composite(spr, (int(x - 280), int(y - 260 - 40 + (1 - ch["scale"]) * 120)))
    # curtains
    d2 = ImageDraw.Draw(room)
    for s in (-1, 1):
        d2.polygon([(x + s * WW / 2, y - WH_ / 2), (x + s * (WW / 2 - 70), y - WH_ / 2),
                    (x + s * (WW / 2 - 30), y + WH_ / 2), (x + s * WW / 2, y + WH_ / 2)], fill=(38, 150, 140, 255))
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    out.paste(room, (0, 0), window_mask(x, y))
    return out


@lru_cache(None)
def dark_windows():
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for key, (x, y) in WIN_POS.items():
        out.paste(Image.new("RGBA", (W, H), (22, 18, 40, 255)), (0, 0), window_mask(x, y))
    return out


def windows_frame(t):
    fr = facade().copy()
    fr.alpha_composite(dark_windows())
    keys = WIN_ORDER + ["kahraman"]
    cur = min(5, int(t // WD))
    for i, key in enumerate(keys[: cur + 1]):
        b = flicker(t, 40 + i, i * WD + 0.15, 0.35)
        if b > 0:
            paste(fr, window_content(key), W / 2, H / 2, b)
            x, y = WIN_POS[key]
            name = "كهرمان" if key == "kahraman" else CAST[key]["name"]
            paste(fr, neon_text(name, 54, NEON["yellow"], w=420, h=110), x, y + WH_ / 2 + 52, b)
    # camera: zoom on the current window, pull back for Kahraman
    if t < 5 * WD:
        x, y = WIN_POS[keys[cur]]
        p = ease((t - cur * WD) / 0.5)
        z = 1.0 + 0.75 * p
        cx, cy = W / 2 + (x - W / 2) * p, H / 2 + (y + 30 - H / 2) * p
    else:
        p = ease((t - 5 * WD) / 0.8)
        z = 1.75 - 0.75 * p
        x, y = WIN_POS["kahraman"]
        cx, cy = x + (W / 2 - x) * p, y + (H / 2 - y) * p
    cw, ch = W / z, H / z
    x0 = min(max(0, cx - cw / 2), W - cw); y0 = min(max(0, cy - ch / 2), H - ch)
    return fr.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((W, H), Image.BICUBIC)


@lru_cache(None)
def brick_wall():
    def draw(c):
        c.rect(0, 0, W, H, (24, 18, 32))
        for y in range(0, H, 46):
            off = 0 if (y // 46) % 2 else 50
            for x in range(-off, W, 100):
                c.rect(x + 3, y + 3, x + 97, y + 43, (34, 26, 44), r=5)
    return layer(W, H, draw)


def question_frame(t):
    fr = brick_wall().copy()
    i = min(2, int(t // 1.8))
    q = QUESTIONS[i]
    b = flicker(t, 90 + i, i * 1.8, 0.4)
    col = [NEON["cyan"], NEON["pink"], NEON["red"]][i]
    paste(fr, neon_text(q, 66, col, w=1040, h=200, font="Cairo"), W / 2, H / 2 - 40, b)
    paste(fr, text_layer("حارة ٨ بِت • الحلقة ١ قريب", 40, "Cairo", NIGHT["star"], False), W / 2, 1700, 0.8)
    return fr


def logo_frame(t):
    fr = Image.new("RGBA", (W, H), NIGHT["sky"] + (255,))
    s = 0.6 + 0.4 * ease_back(t / 0.7)
    paste(fr, LOGO_IMG, W / 2, 860, ease(t / 0.35), scale=s)
    paste(fr, text_layer("@hara.8bit", 60, "Cairo", NIGHT["text"], False), W / 2, 1500, ease((t - 0.7) / 0.4))
    paste(fr, text_layer("إنستجرام • تيك توك • فيسبوك • واتساب", 36, "Cairo", NIGHT["star"], False), W / 2, 1590, ease((t - 1.0) / 0.4))
    return fr


def frame_at(t):
    if t < T_PAN:
        fr = rooftop_frame(t, 0)
        a = ease((t - 0.3) / 0.6) * (1 - ease((t - 3.4) / 0.4))
        paste(fr, text_layer("كل ليلة…", 90), W / 2, 330, a)
    elif t < T_WIN:
        p = ease((t - T_PAN) / (T_WIN - T_PAN))
        fr = rooftop_frame(t, (RW - W) * p)
        a = ease((t - T_PAN - 0.4) / 0.5)
        paste(fr, text_layer("الحارة بتنوّر…", 90), W / 2, 330, a * (1 - ease((t - T_WIN + 0.6) / 0.4)))
    elif t < T_Q:
        fr = windows_frame(t - T_WIN)
    elif t < T_OFF:
        fr = question_frame(t - T_Q)
    elif t < T_LOGO:
        tt = t - T_OFF
        if tt < 0.5:
            fr = rooftop_frame(t, RW - W)                      # everything on…
        else:
            fr = rooftop_frame(t, RW - W, lights=0, only_eye=True,
                               eye_wink=(1.3 < tt < 1.55) or (tt > 2.2))   # …blackout; the eye winks, then sleeps
            fr.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(140 * ease((tt - 0.5) / 0.3)))))
            if tt > 2.2:
                fr.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * ease((tt - 2.2) / 0.3)))))
    else:
        fr = logo_frame(t - T_LOGO)
    for c in (T_WIN, T_Q, T_LOGO):
        if c - 0.35 <= t < c + 0.35:
            door_wipe(fr, (t - (c - 0.35)) / 0.7)
    return fr


def sfx_overlay(wav_path):
    with wave.open(str(wav_path)) as w:
        sr, n = w.getframerate(), w.getnframes()
        data = np.frombuffer(w.readframes(n), np.int16).reshape(-1, 2).astype(np.float64) / 32767
    t = np.arange(n) / sr
    # neon buzz on the rooftops (on while signs are lit)
    buzz = (np.sign(np.sin(2 * np.pi * 100 * t)) * 0.5 + np.random.default_rng(0).normal(0, 0.3, n)) * 0.025
    mask = ((t > 0.6) & (t < T_WIN)) | ((t > T_OFF) & (t < T_OFF + 0.5))
    buzz *= mask
    # power-off clunk at the blackout
    i = int((T_OFF + 0.5) * sr)
    k = np.arange(int(0.5 * sr)) / sr
    clunk = (np.sin(2 * np.pi * (70 + 80 * np.exp(-k * 30)) * k) * np.exp(-k * 12) * 0.8)
    data[:, 0] += buzz; data[:, 1] += buzz
    data[i:i + len(k), 0] += clunk; data[i:i + len(k), 1] += clunk
    # a little "tick" for each eye wink
    for at in (T_OFF + 1.3,):
        j = int(at * sr)
        tick = music.blip()[: int(0.12 * sr)] * 0.6
        data[j:j + len(tick), 0] += tick; data[j:j + len(tick), 1] += tick
    data /= max(1.0, np.max(np.abs(data)) / 0.89)
    music.write(wav_path, data)


def render(preview=None):
    if preview:
        for tt in preview:
            frame_at(tt).convert("RGB").save(OUT / f"p2_{tt:05.2f}.png")
        return
    wav = OUT / "trailer2_music.wav"
    music.score(DUR, cuts=(T_WIN, T_Q, T_LOGO), logo_at=T_LOGO + 0.15, out_path=wav,
                blips=tuple(T_WIN + i * WD + 0.15 for i in range(6)),
                sections={"intro_end": T_PAN, "groove_end": T_Q, "teaser_start": T_Q})
    sfx_overlay(wav)
    out = OUT / "trailer2_30s.mp4"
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
        render([2.0, 3.6, 6.5, 9.0, 13.5, 19.0, 21.0, 25.3, 26.4, 28.6])
    else:
        print(render())
