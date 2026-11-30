"""Episode 01 — «الكوباية التالتة» (60 s, 1080x1920).

Built from the brand kit: night palette, arches, lantern light, Kahraman hidden
in every scene, the creator's eye on a rooftop, red used ONLY for the empty
chair's cushion (the twist object), door-light transitions, sonic logo at the end.
Runs with on-screen Egyptian subtitles and animated mouths; drop the voice files
in page5/assets/vo/ep01/ (01.mp3 … 09.mp3) and they are mixed in on their lines.

Run: python3 page5/tools/ep1.py            -> page5/out/ep01_alkobaya_eltalta.mp4
     python3 page5/tools/ep1.py preview    -> preview frames
"""
import math
import random
import subprocess
import wave
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps
from style import NIGHT, ROOT
from characters import (youssef_head, youssef_body, dahshan_head, dahshan_body, hassan_head, hassan_body,
                        kahraman)
from trailer import layer, text_layer, paste, ease, ease_back, door_wipe, LOGO_IMG
import trailer2 as t2
import trailer3 as t3
import music

W, H, FPS = 1080, 1920, 30
OUT = ROOT / "out"
VO_DIR = ROOT / "assets/vo/ep01"
CREAM = (255, 240, 190)
GX = (300, 610, 880)            # the three glasses on the table


def vo_len(fid, default):
    for ext in (".wav", ".mp3", ".m4a"):
        f = VO_DIR / f"{fid}{ext}"
        if f.exists():
            out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)],
                                 capture_output=True, text=True).stdout.strip()
            return float(out)
    return default


# ---- story timeline: built from the real voice lengths, so nothing is cut ------------
D = {k: vo_len(k, v) for k, v in {"01": 3.0, "02": 1.6, "03": 2.2, "04": 2.2, "05": 2.6, "06a": 1.5,
                                    "06b": 3.0, "07": 5.3, "08": 2.1, "09": 4.2}.items()}
T = {}
T["alley"], T["cafe"] = 4.0, 8.5
T["L01"] = T["cafe"] + 2.7;            T["E01"] = T["L01"] + D["01"]
T["L02"] = T["E01"] + 0.35;            T["E02"] = T["L02"] + D["02"]
T["mont"] = T["E02"] + 0.6
T["rain"] = T["mont"] + 6.0;           T["thunder"] = T["rain"] + 0.9
T["table2"] = T["rain"] + 3.5
T["L03"] = T["table2"] + 2.1;          T["E03"] = T["L03"] + D["03"]
T["L04"] = T["E03"] + 1.0;             T["E04"] = T["L04"] + D["04"]          # a heavy silence first
T["twist"] = T["L04"] - 0.2
T["L05"] = T["E04"] + 0.35;            T["E05"] = T["L05"] + D["05"]
T["L06a"] = T["E05"] + 0.6;            T["E06a"] = T["L06a"] + D["06a"]
T["flash"] = T["E06a"] + 0.35
T["L06b"] = T["flash"] + 0.4;          T["E06b"] = T["L06b"] + D["06b"]
T["L07"] = T["E06b"] + 0.45;           T["E07"] = T["L07"] + D["07"]
T["L07b"] = T["L07"] + 0.68 * D["07"]
T["back"] = T["E07"] + 0.45
T["cat"] = T["back"] + 0.3
T["L08"] = T["back"] + 0.35;           T["E08"] = T["L08"] + D["08"]
T["L09"] = T["E08"] + 0.5;             T["E09"] = T["L09"] + D["09"]
T["pour2"] = T["L09"] - 0.2
T["smile"] = T["E09"] - 0.9
T["end"] = T["E09"] + 0.9
DUR = round(T["end"] + 5.6, 2)
S_HOOK, S_ALLEY, S_CAFE, S_MONT, S_RAIN, S_TABLE2, S_TWIST, S_FLASH, S_BACK, S_END = (
    0.0, T["alley"], T["cafe"], T["mont"], T["rain"], T["table2"], T["twist"], T["flash"], T["back"], T["end"])

# (start, end, speaker, text, vo_file)
LINES = [
    (T["L01"], T["E01"], "y", "يا عم دهشان، الكوباية دي بقالها سنين بتبرد…\nمستني مين؟", "01"),
    (T["L02"], T["E02"], "d", "اللي هييجي… هييجي.", "02"),
    (T["L03"], T["E03"], "y", "خلاص… أهو جه. ارتحت؟", "03"),
    (T["L04"], T["E04"], "d", "اتأخرت ليه… يا حسن؟", "04"),
    (T["L05"], T["E05"], "y", "أنا يوسف يا عم دهشان…\nأبويا مات من تلات سنين.", "05"),
    (T["L06a"], T["E06a"], "d", "عارف إنه انت يا ابني.", "06a"),
    (T["L06b"], T["E06b"], "d", "أبوك قبل ما يمشي…\nقعد على الكرسي ده وقالّي:", "06b"),
    (T["L07"], T["L07b"], "h", "يا دهشان… يوم ما يوسف يقعد مكاني\nمن غير ما يستأذن…\nيبقى الدنيا كسرته.", "07"),
    (T["L07b"], T["E07"], "h", "ساعتها اعمله الشاي… وناديه باسمي.", "07"),
    (T["L08"], T["E08"], "d", "عشان يفتكر إن ليه ضهر.", "08"),
    (T["L09"], T["E09"], "d", "اشرب… ده شاي أبوك.\nبقاله تلات سنين مستنيك.", "09"),
]
SPEAKER = {"y": ("يوسف", (255, 214, 102)), "d": ("عم دهشان", (255, 240, 190)), "h": ("حسن", (240, 200, 150))}


def speaking(who, t):
    for a, b, s, *_ in LINES:
        if s == who and a <= t <= b:
            return 0.5 + 0.5 * math.sin((t - a) * 15) * math.sin((t - a) * 5.3 + 1)
    return 0.0


def q(x, n=3):
    return round(max(0.0, min(1.0, x)) * (n - 1)) / (n - 1)


# ---- cached art ------------------------------------------------------------------
@lru_cache(None)
def bust(who, expr="neutral", mouth=0.0, blink=0.0, variant=""):
    """Upper body + head, origin = face centre at (400, 340), scale 1.5."""
    k = 1.5

    def draw(c):
        c.at(400, 340, k)
        if who == "y":
            youssef_body(c); c.at(400, 340, k); youssef_head(c, expr, blink, mouth)
        elif who == "d":
            dahshan_body(c); c.at(400, 340, k)
            dahshan_head(c, expr, blink, mouth, glasses=(variant != "noglasses"))
        elif who == "h":
            hassan_body(c); c.at(400, 340, k); hassan_head(c, expr, blink, mouth)
    return layer(800, 1200, draw)


def put_bust(fr, who, x, face_y, expr="neutral", t=0.0, variant=""):
    m = q(speaking(who, t))
    blink = 1.0 if (t * 10) % 37 < 1.2 else 0.0
    img = bust(who, expr, m, blink, variant)
    fr.alpha_composite(img, (int(x - 400), int(face_y - 340)))


def glass(c, x, y, level=1.0, s=1.0):
    c.poly([(x - 26 * s, y - 92 * s), (x + 26 * s, y - 92 * s), (x + 20 * s, y), (x - 20 * s, y)], (235, 240, 250, 150))
    if level > 0:
        top = y - 82 * s * level
        c.poly([(x - 24 * s + 4 * s * (1 - level), top), (x + 24 * s - 4 * s * (1 - level), top),
                (x + 19 * s, y - 4 * s), (x - 19 * s, y - 4 * s)], (180, 70, 30, 235))
    c.line([(x - 22 * s, y - 86 * s), (x - 18 * s, y - 10 * s)], (255, 255, 255, 140), 3 * s)
    c.rect(x - 22 * s, y - 2 * s, x + 22 * s, y + 4 * s, (210, 210, 220, 200), r=2)


@lru_cache(None)
def cafe_bg(rain=False):
    """Back wall of «قهوة اللي هييجي» with the lantern, shelves and the empty chair."""
    def draw(c):
        c.rect(0, 0, W, H, (34, 24, 30))
        for y in range(0, 1300, 46):                    # brick wall
            off = 0 if (y // 46) % 2 else 50
            for x in range(-off, W, 100):
                c.rect(x + 3, y + 3, x + 97, y + 43, (46, 32, 38), r=5)
        c.arch(540, 1280, 330, (24, 18, 26), top=380)   # big arched opening to the street (brand arch)
        c.arch(540, 1280, 300, (18, 14, 34), top=410)
        rnd = random.Random(3)
        for i in range(40):                             # street lights seen through the arch
            c.circle(300 + rnd.uniform(0, 480), 600 + rnd.uniform(0, 600), rnd.uniform(2, 6),
                     (255, 214, 102, rnd.randint(60, 160)))
        for y in (520, 640):                            # shelves of tea jars
            c.rect(20, y, 200, y + 10, (80, 46, 34))
            for j in range(4):
                c.rect(30 + j * 42, y - 40, 60 + j * 42, y, [(230, 200, 120), (200, 120, 70), (170, 200, 150)][j % 3], r=6)
        c.rect(880, 500, 1060, 700, (60, 40, 36), r=10)   # old clock
        c.circle(970, 600, 70, (240, 230, 210)); c.line([(970, 600), (970, 550)], (40, 30, 30), 5)
        c.line([(970, 600), (1005, 615)], (40, 30, 30), 5)
        # lantern + warm pool of light
        c.line([(540, 0), (540, 250)], (60, 50, 80), 4)
        c.circle(540, 330, 520, (255, 190, 100, 28)); c.circle(540, 330, 300, (255, 200, 110, 34))
        c.rect(505, 250, 575, 360, (255, 170, 0), r=12); c.rect(522, 266, 558, 344, (255, 240, 190), r=8)
        c.poly([(505, 250), (575, 250), (540, 220)], (120, 52, 36)); c.poly([(505, 360), (575, 360), (540, 390)], (120, 52, 36))
        # the empty chair (back), red cushion tied on it: the only red in the episode
        c.rect(520, 860, 540, 1400, (130, 84, 52), r=6); c.rect(680, 860, 700, 1400, (130, 84, 52), r=6)
        c.rect(514, 850, 706, 886, (150, 100, 60), r=12)
        for yy in (960, 1060):
            c.rect(530, yy, 690, yy + 16, (130, 84, 52), r=4)
        c.rect(546, 1190, 674, 1372, NIGHT["accent"], r=30)
        c.line([(558, 1240), (662, 1240)], (200, 30, 50), 5)
        # Youssef's little stool
        c.rect(800, 1290, 990, 1324, (120, 80, 50), r=8)
    return layer(W, H, draw)


@lru_cache(None)
def table_front():
    def draw(c):
        c.rect(-20, 1380, W + 20, 1432, (150, 100, 60), r=14)
        c.rect(0, 1432, W, H, (96, 62, 40))
        for x in range(0, W, 120):
            c.line([(x, 1432), (x, H)], (80, 50, 32), 4)
        c.rect(0, 1432, W, 1448, (120, 80, 50))
    return layer(W, H, draw)


@lru_cache(None)
def glasses_layer(levels, steam_on=(1, 1, 1)):
    def draw(c):
        for (x, lv) in zip(GX, levels):
            glass(c, x, 1384, lv, 1.25)
    return layer(W, H, draw)


def steam(fr, t, xs):
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for x in xs:
        for k in range(3):
            y = 1240 - ((t * 70 + k * 45) % 150)
            a = int(110 * (1 - ((t * 70 + k * 45) % 150) / 150))
            d.line([(x - 10 + math.sin(t * 3 + k) * 10, y), (x + math.sin(t * 3 + k + 1) * 12, y - 36)],
                   fill=(255, 255, 255, a), width=6)
    fr.alpha_composite(ov)


@lru_cache(None)
def teapot():
    def draw(c):
        c.ellipse(40, 40, 200, 170, (190, 190, 200)); c.rect(90, 20, 150, 50, (170, 170, 180), r=10)
        c.poly([(40, 110), (0, 60), (10, 50), (60, 90)], (190, 190, 200))
        c.arc(170, 60, 250, 150, 270, 90, (150, 150, 160), 14)
    return layer(260, 200, draw)


@lru_cache(None)
def cat_small(blink=0.0, sleeping=False):
    def draw(c):
        c.at(110, 200, 0.85)
        if sleeping:                                # curled up, eyes shut
            kahraman(c, blink=1.0)
        else:
            kahraman(c, blink=blink)
    return layer(220, 220, draw)


# ---- rain ----------------------------------------------------------------------------
_RAIN = [(random.Random(i).uniform(-200, W + 200), random.Random(i + 999).uniform(0, H), random.Random(i + 7).uniform(0.7, 1.3))
         for i in range(260)]


def rain(fr, t, strength=1.0):
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for x0, y0, sp in _RAIN:
        y = (y0 + t * 2300 * sp) % (H + 200) - 100
        x = x0 - (y - y0) * 0.18
        d.line([(x, y), (x - 9, y + 46 * sp)], fill=(200, 210, 255, int(120 * strength)), width=2)
    fr.alpha_composite(ov)


def flash(fr, t, at):
    if at <= t < at + 0.5:
        a = (1 - (t - at) / 0.5) * (0.8 if (t - at) < 0.08 or 0.16 < (t - at) < 0.22 else 0.4)
        fr.alpha_composite(Image.new("RGBA", (W, H), (220, 225, 255, int(255 * a))))


def sepia(fr, t):
    g = ImageOps.grayscale(fr.convert("RGB"))
    col = ImageOps.colorize(g, (40, 24, 16), (255, 226, 170)).convert("RGBA")
    rnd = np.random.default_rng(int(t * 30))
    noise = Image.fromarray((rnd.normal(0, 14, (H // 4, W // 4)) + 128).clip(0, 255).astype(np.uint8)).resize((W, H))
    col = Image.blend(col, Image.merge("RGBA", (noise, noise, noise, Image.new("L", (W, H), 255))), 0.06)
    vig = Image.new("L", (W, H), 0)
    ImageDraw.Draw(vig).ellipse([-200, -100, W + 200, H + 100], fill=255)
    vig = vig.filter(ImageFilter.GaussianBlur(160))
    dark = Image.new("RGBA", (W, H), (20, 12, 8, 255))
    dark.paste(col, (0, 0), vig)
    return dark


# ---- captions --------------------------------------------------------------------------
@lru_cache(None)
def caption_img(text, who):
    name, col = SPEAKER[who]
    lines = text.split("\n")
    h = 90 + 78 * len(lines)

    def draw(c):
        c.rect(40, 10, W - 40, h - 10, (12, 9, 22, 215), r=40)
        c.text(W / 2, 54, name, fnt_name="Cairo", size=30, fill=col)
        for i, ln in enumerate(lines):
            c.text(W / 2, 112 + i * 76, ln, fnt_name="Cairo", size=44, fill=(255, 255, 255))
    return layer(W, h, draw)


def captions(fr, t):
    for a, b, who, text, _ in LINES:
        if a - 0.15 <= t <= b + 0.2:
            al = ease((t - a + 0.15) / 0.2) * (1 - ease((t - b) / 0.2))
            img = caption_img(text, who)
            paste(fr, img, W / 2, 1640 + img.height / 2 - 60, al)


# ---- scenes ------------------------------------------------------------------------------
def s_hook(t):
    fr = Image.new("RGBA", (W, H), (8, 6, 14, 255))
    paste(fr, text_layer("عم دهشان كفيف…", 92, color=CREAM, shadow=False), W / 2, 820, ease((t - 0.3) / 0.6))
    paste(fr, text_layer("وبرضه كل ليلة بيعمل شاي", 64, "Cairo", CREAM, False), W / 2, 1000, ease((t - 1.6) / 0.5))
    paste(fr, text_layer("لحد مش موجود.", 92, color=NIGHT["text"]), W / 2, 1120, ease((t - 2.4) / 0.5))
    return fr


@lru_cache(None)
def alley_full():
    return t3.alley_hi().resize((W * 2, H * 2))


def s_alley(t):
    big = t3.alley_hi()                         # 2160 x 3840
    p = ease(t / 5.0)
    z = 1.0 + 0.9 * p                           # push in toward the café
    cw, ch = big.width / 2 / z * 1.0, big.height / 2 / z
    cx = big.width / 2 + (380 - big.width / 2) * p
    cy = big.height / 2 + (3000 - big.height / 2) * p
    x0 = min(max(0, cx - cw), big.width - 2 * cw); y0 = min(max(0, cy - ch), big.height - 2 * ch)
    fr = big.crop((int(x0), int(y0), int(x0 + 2 * cw), int(y0 + 2 * ch))).resize((W, H), Image.BICUBIC)
    # the creator's eye, small neon on Barai's roof (hidden signature), only in the wide shot
    if p < 0.5:
        ex, ey = (1100 - x0) * W / (2 * cw), (1250 - y0) * H / (2 * ch)
        paste(fr, t2.creator_eye(int(t * 10) % 30 < 2), ex, ey, t2.flicker(t, 3, 0.2) * (1 - p * 2), scale=0.4 / z)
    paste(fr, text_layer("قهوة «اللي هييجي»", 70, color=NIGHT["text"]), W / 2, 300, ease((t - 2.4) / 0.5))
    paste(fr, text_layer("حكاية رقم ٠١", 44, "Cairo", NIGHT["star"], False), W / 2, 390, ease((t - 2.8) / 0.5))
    return fr


def table_scene(t, abs_t, who_in_chair=None, youssef_expr="neutral", dahshan_expr="neutral",
                levels=(1, 1, 1), steam_xs=GX, dahshan_variant="", show_stool_youssef=True,
                pour=None, cat="sleep", lift=None):
    fr = cafe_bg().copy()
    put_bust(fr, "d", 250, 900, dahshan_expr, abs_t, dahshan_variant)
    if who_in_chair == "y":
        put_bust(fr, "y", 610, 930, youssef_expr, abs_t)
    elif who_in_chair == "h":
        put_bust(fr, "h", 610, 930, youssef_expr, abs_t)
    if show_stool_youssef and who_in_chair != "y":
        put_bust(fr, "y", 900, 990, youssef_expr, abs_t)
    fr.alpha_composite(table_front())
    lv = list(levels)
    if lift is not None:                        # the third glass lifted to the mouth
        gx, gy, lvl = lift
        lv[1] = -1
    fr.alpha_composite(glasses_layer(tuple(max(0, v) if v >= 0 else 0 for v in lv)) if lift is None else
                       glasses_layer((lv[0], 0.0001, lv[2])))
    if lift is not None:
        g = layer(180, 220, lambda c: glass(c, 90, 200, lvl, 1.25))
        fr.alpha_composite(g, (int(gx - 90), int(gy - 200)))
    steam(fr, abs_t, steam_xs)
    if pour is not None:                        # teapot moving over the glasses with a stream
        px = pour
        paste(fr, teapot(), px + 60, 1130)
        ImageDraw.Draw(fr).line([(px - 40, 1160), (px - 10, 1290)], fill=(180, 70, 30, 230), width=9)
    if cat == "sleep":                          # Kahraman asleep on the shelf corner (hidden)
        paste(fr, cat_small(sleeping=True), 980, 1300, 0.95)
    elif cat == "lap":
        paste(fr, cat_small(blink=0.0), 610, 1330)
    return fr


def s_cafe(t, abs_t):
    pour = None
    levels = [1, 1, 1]
    if t < 3.0:                                 # 9.0 – 12.0: Dahshan pours three glasses
        p = t / 3.0
        pour = 260 + 680 * p
        for i, x in enumerate(GX):
            levels[i] = q(min(1, max(0, (pour - x + 60) / 120)), 6)
    expr_d = "smile" if T["L02"] <= abs_t <= T["E02"] + 0.3 else "neutral"
    return table_scene(t, abs_t, None, "neutral", expr_d, tuple(levels),
                       steam_xs=tuple(x for x, l in zip(GX, levels) if l > 0.5), pour=pour)


NIGHTS = [("ليلة ٤١", "winter"), ("ليلة ٢٠٣", "ramadan"), ("ليلة ٧٩٩", "summer"), ("ليلة ١٠٩٥", "winter2")]


@lru_cache(None)
def montage_bg(kind):
    def draw(c):
        base = {"winter": (24, 28, 52), "ramadan": (40, 22, 46), "summer": (30, 24, 56), "winter2": (18, 20, 40)}[kind]
        c.rect(0, 0, W, H, base)
        c.arch(540, 1500, 380, (14, 12, 28), top=300)
        if kind == "ramadan":
            for i, col in enumerate([(255, 170, 0), (38, 150, 140), (176, 84, 52), (255, 214, 102)]):
                x = 220 + i * 210
                c.line([(x, 0), (x, 260 + (i % 2) * 60)], (90, 80, 110), 3)
                c.rect(x - 26, 260 + (i % 2) * 60, x + 26, 340 + (i % 2) * 60, col, r=10)
        if kind == "summer":
            c.circle(540, 620, 130, (250, 244, 220))
        # the empty chair close-up with its red cushion
        c.rect(360, 700, 388, 1560, (130, 84, 52), r=8); c.rect(692, 700, 720, 1560, (130, 84, 52), r=8)
        c.rect(350, 690, 730, 740, (150, 100, 60), r=14)
        c.rect(390, 900, 690, 1180, NIGHT["accent"], r=40)
        c.rect(-20, 1500, W + 20, 1560, (150, 100, 60), r=16)
        c.rect(0, 1560, W, H, (96, 62, 40))
        glass(c, 540, 1505, 1.0, 2.6)
    return layer(W, H, draw)


def s_montage(t, abs_t):
    i = min(3, int(t / 1.5))
    lt = t - i * 1.5
    label, kind = NIGHTS[i]
    fr = montage_bg(kind).copy()
    if kind in ("winter", "winter2"):
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        for j in range(60):
            x = (j * 97 + abs_t * 40) % W; y = (j * 173 + abs_t * 120) % H
            d.ellipse([x, y, x + 6, y + 6], fill=(230, 235, 255, 140))
        fr.alpha_composite(ov)
    # steam fades: hot at the start of each night, cold after
    hot = max(0.0, 1 - lt / 0.9)
    if hot > 0:
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        for k in range(4):
            y = 1240 - ((abs_t * 80 + k * 50) % 220)
            d.line([(520 + k * 14 + math.sin(abs_t * 3 + k) * 14, y), (530 + k * 14, y - 60)], fill=(255, 255, 255, int(150 * hot)), width=9)
        fr.alpha_composite(ov)
    paste(fr, text_layer(label, 96, color=NIGHT["text"]), W / 2, 260, ease(lt / 0.25))
    if i == 3:
        paste(fr, text_layer("٣ سنين… والكوباية بتبرد", 50, "Cairo", CREAM, False), W / 2, 380, ease((lt - 0.3) / 0.3))
    if i == 1:
        paste(fr, cat_small(sleeping=True), 860, 1450, 0.9)        # Kahraman sleeping under the lanterns
    return fr


@lru_cache(None)
def paper():
    def draw(c):
        c.rect(10, 10, 170, 220, (246, 244, 236), r=6)
        c.text(90, 50, "إنهاء خدمة", fnt_name="Cairo", size=22, fill=(150, 30, 40))
        for i in range(6):
            c.line([(30, 90 + i * 20), (150, 90 + i * 20)], (180, 180, 190), 3)
    return layer(180, 230, draw)


@lru_cache(None)
def youssef_walk(q_):
    return layer(560, 1250, lambda c: (c.at(280, 300, 1.5), youssef_body(c, "walk", q_ / 8),
                                       c.at(280, 300, 1.5), youssef_head(c, "sad")))


def s_rain(t, abs_t):
    big = t3.alley_hi()
    fr = big.crop((300, big.height - H, 300 + W, big.height))
    fr.alpha_composite(Image.new("RGBA", (W, H), (10, 12, 40, 120)))          # wet, cold night
    x = 1300 - 760 * ease(t / 3.3)
    img = youssef_walk(int(abs_t * 8) % 8)
    paste(fr, img, x, 1880 - 1250 / 2 + 340)
    paste(fr, paper(), x - 170, 1330 + math.sin(abs_t * 7) * 6)
    rain(fr, abs_t)
    # reflections of the lanterns on the wet street
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    for rx in (180, 640, 980):
        d.ellipse([rx - 60, 1800, rx + 60, 1840], fill=(255, 214, 102, 40))
    fr.alpha_composite(ov)
    flash(fr, abs_t, T["thunder"])
    paste(fr, text_layer("ليلة ١٠٩٦", 80, color=NIGHT["text"]), W / 2, 260, ease(t / 0.4) * (1 - ease((t - 2.6) / 0.4)))
    return fr


def s_table2(t, abs_t):
    # Youssef sits on the EMPTY chair and drinks the third glass in one go
    lift = None
    if 1.0 <= t <= 2.0:
        p = ease((t - 1.0) / 0.5) if t < 1.5 else 1 - ease((t - 1.5) / 0.5)
        lvl = 1.0 if t < 1.5 else 0.0
        lift = (GX[1], 1384 - 330 * p, lvl)
    levels = (1, 1 if t < 1.5 else 0, 1)
    expr = "angry" if abs_t < T["L04"] - 0.2 else ("shock" if abs_t < T["L05"] else "sad")
    fr = table_scene(t, abs_t, "y", expr, "neutral", levels, steam_xs=(GX[0], GX[2]), show_stool_youssef=False,
                     lift=lift)
    rain(fr, abs_t, 0.35)
    return fr


def s_twist(t, abs_t):
    variant = "noglasses" if abs_t >= T["L06a"] else ""
    expr_y = "shock" if abs_t < T["L05"] else "sad"
    fr = table_scene(t, abs_t, "y", expr_y, "neutral", (1, 0, 1), steam_xs=(GX[0], GX[2]), show_stool_youssef=False,
                     dahshan_variant=variant)
    if abs_t < T["L05"]:                     # slow push on Youssef's face after «يا حسن»
        z = 1 + 0.35 * ease((abs_t - T["L04"]) / 2.0)
        cw, ch = W / z, H / z
        fr = fr.crop((int(610 - cw / 2), int(930 - ch / 2 + 260 / z), int(610 + cw / 2), int(930 + ch / 2 + 260 / z))).resize((W, H))
    rain(fr, abs_t, 0.25)
    return fr


def s_flash(t, abs_t):
    fr = table_scene(t, abs_t, "h", "smile" if abs_t > T["L07b"] else "neutral", "neutral", (1, 1, 1),
                     show_stool_youssef=False, cat="none")
    fr = sepia(fr, abs_t)
    paste(fr, text_layer("من ٣ سنين", 56, "Cairo", (255, 226, 170), False), W / 2, 240, ease(t / 0.4))
    return fr


def s_back(t, abs_t):
    expr = "cry" if abs_t < T["smile"] else "smile"
    pour = None
    levels = [1, 0, 1]
    if T["pour2"] <= abs_t <= T["pour2"] + 1.6:   # Dahshan pours a NEW glass for him
        p = (abs_t - T["pour2"]) / 1.6
        pour = 500 + 160 * p
        levels[1] = q(p, 6)
    elif abs_t > T["pour2"] + 1.6:
        levels[1] = 1
    cat = "lap" if abs_t >= T["cat"] else "none"
    fr = table_scene(t, abs_t, "y", expr, "smile" if abs_t > T["L09"] else "neutral", tuple(levels),
                     steam_xs=GX if abs_t > T["pour2"] + 1.6 else (GX[0], GX[2]),
                     show_stool_youssef=False, dahshan_variant="noglasses", pour=pour, cat=cat)
    return fr


@lru_cache(None)
def end_bg():
    def draw(c):
        c.rect(0, 0, W, H, NIGHT["sky"])
        c.arch(540, 1500, 430, NIGHT["sky2"], top=420)
        c.circle(900, 190, 60, NIGHT["moon"]); c.circle(926, 172, 56, NIGHT["sky"])
    return layer(W, H, draw)


def s_end(t, abs_t):
    fr = end_bg().copy()
    paste(fr, text_layer("فيه ناس بتحجزلك مكان…", 70, color=NIGHT["text"]), W / 2, 800, ease(t / 0.5))
    paste(fr, text_layer("من قبل ما تعرف إنك هتحتاجه.", 70, color=NIGHT["text"]), W / 2, 920, ease((t - 0.7) / 0.5))
    paste(fr, text_layer("مين حاجزلك كرسي؟ منشنه في الكومنتات", 42, "Cairo", CREAM, False), W / 2, 1150, ease((t - 1.6) / 0.5))
    paste(fr, layer(240, 240, lambda c: (c.at(120, 230, 1.0), kahraman(c, blink=1.0 if 3.4 < t < 3.5 else 0))),
          760, 440 + 20, ease((t - 0.4) / 0.4))
    s = 0.3 + 0.06 * ease_back((t - 2.4) / 0.6)
    paste(fr, LOGO_IMG, W / 2, 1480, ease((t - 2.4) / 0.4), scale=s)
    paste(fr, text_layer("حكاية رقم ٠١ • حارة ٨ بِت", 40, "Cairo", NIGHT["star"], False), W / 2, 1720, ease((t - 2.6) / 0.4))
    return fr


def frame_at(t):
    if t < S_ALLEY:
        fr = s_hook(t)
    elif t < S_CAFE:
        fr = s_alley(t - S_ALLEY)
    elif t < S_MONT:
        fr = s_cafe(t - S_CAFE, t)
    elif t < S_RAIN:
        fr = s_montage(t - S_MONT, t)
    elif t < S_TABLE2:
        fr = s_rain(t - S_RAIN, t)
    elif t < S_TWIST:
        fr = s_table2(t - S_TABLE2, t)
    elif t < S_FLASH:
        fr = s_twist(t - S_TWIST, t)
    elif t < S_BACK:
        fr = s_flash(t - S_FLASH, t)
    elif t < S_END:
        fr = s_back(t - S_BACK, t)
    else:
        fr = s_end(t - S_END, t)
    captions(fr, t)
    if S_ALLEY <= t < S_END:
        paste(fr, text_layer("@hara.8bit", 30, "Cairo", (255, 255, 255), False, w=400, h=60), 140, 70, 0.45)
    for c in (S_ALLEY, S_CAFE, S_MONT, S_RAIN, S_TABLE2, S_END):
        if c - 0.3 <= t < c + 0.3:
            door_wipe(fr, (t - (c - 0.3)) / 0.6)
    # flashback in/out: a soft white bloom
    for c in (S_FLASH, S_BACK):
        if c - 0.25 <= t < c + 0.25:
            a = 1 - abs(t - c) / 0.25
            fr.alpha_composite(Image.new("RGBA", (W, H), (255, 240, 210, int(220 * a))))
    return fr


# ---- sound ----------------------------------------------------------------------------------
def soundtrack(path):
    SR = music.SR
    n = int(DUR * SR)
    tr = np.zeros(n); lead = np.zeros(n)
    t = np.arange(n) / SR

    def pad(notes, a, b, g):
        k = np.arange(int((b - a) * SR)) / SR
        env = np.minimum(1, k / 1.5) * np.minimum(1, (b - a - k) / 1.5)
        sig = sum(music.lp(np.sign(np.sin(2 * np.pi * music.hz(nm) * k * (1 + d))) * 0.3, 900)
                  for nm in notes for d in (-0.003, 0.003))
        music.add(tr, sig * env * g, a)

    def clink(at, g=0.5):
        k = np.arange(int(0.6 * SR)) / SR
        sig = sum(np.sin(2 * np.pi * f * k) for f in (2400, 3900, 5600)) * np.exp(-k * 9) / 3
        music.add(tr, sig, at, g)

    # hook: spoon clinks
    for at in (0.2, 0.55, 0.9, 2.3):
        clink(at, 0.45)
    # alley + café: hook on the music box, warm pad
    pad(["D3", "A3", "D4"], 4.0, T["mont"], 0.12)
    music.play_hook(lead, 4.3, music.musicbox, 0.45, bars=[0, 1, 2, 3], stretch=1.45)
    # pouring tea (filtered noise) over the three glasses
    pour = music.lp(np.random.default_rng(2).normal(0, 1, int(3.0 * SR)), 1800) * 0.15
    music.add(tr, pour * np.sin(np.pi * np.linspace(0, 1, len(pour))), T["cafe"])
    for at in (T["cafe"] + 0.9, T["cafe"] + 1.9, T["cafe"] + 2.8):
        clink(at, 0.3)
    # montage: soft groove (heartbeat doum) + music box answer phrase
    for i in range(8):
        music.add(tr, music.doum(), T["mont"] + i * 0.75, 0.35)
    music.play_hook(lead, T["mont"] + 0.1, music.musicbox, 0.4, bars=[2, 3], stretch=1.4)
    # rain: noise bed + thunder; music almost gone
    rain_n = music.lp(np.random.default_rng(5).normal(0, 1, n), 4000) * 0.06
    rain_mask = ((t >= T["rain"]) & (t < T["flash"])) * np.clip(np.minimum((t - T["rain"]) / 0.5, 1) * np.where(t > T["table2"], 0.5, 1.0), 0, 1)
    tr += rain_n * rain_mask
    k = np.arange(int(3 * SR)) / SR
    thunder = music.lp(np.random.default_rng(9).normal(0, 1, len(k)), 160) * np.exp(-k * 1.2) * 1.4
    music.add(tr, thunder, T["thunder"] + 0.05)
    pad(["D2", "A2"], T["rain"], T["L04"] - 0.3, 0.1)
    # «يا حسن…» silence, then the twist: rising strings
    pad(["G2", "D3", "Bb3"], T["L06a"] - 0.3, T["L07"] + 1.0, 0.14)
    pad(["D3", "F#3", "A3", "D4"], T["L07"], T["back"] + 1.5, 0.12)
    music.play_hook(lead, T["L06b"], music.musicbox, 0.32, bars=[0, 1, 2, 3], stretch=1.15)
    # back to now: full hook, warm, then a new glass is poured (clink)
    pad(["D3", "A3", "D4", "F#4"], T["back"], T["end"] + 1.0, 0.15)
    music.play_hook(lead, T["back"] + 0.3, music.lead, 0.28, bars=[0, 1, 2, 3], stretch=0.75)
    music.add(tr, pour[: int(1.6 * SR)] * 0.8, T["pour2"])
    clink(T["pour2"] + 1.7, 0.4)
    # Kahraman lands on his lap: a tiny blip
    music.add(tr, music.blip(), T["cat"], 0.25)
    # end: sonic logo
    music.add(tr, music.sonic_logo(), T["end"] + 2.5, 0.9)
    mix = music.hp(tr + music.echo(lead, delay=0.42, fb=0.3, mix=0.35), 38)
    # voice-over files, if present
    vo = np.zeros(n)
    starts = {}
    for a, b, who, text, f in LINES:
        starts.setdefault(f, a)
    for f, a in starts.items():
        for ext in (".mp3", ".wav", ".m4a", ".ogg"):
            src = VO_DIR / f"{f}{ext}"
            if src.exists():
                raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(src), "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                                     capture_output=True).stdout
                sig = np.frombuffer(raw, np.float32).astype(np.float64)
                music.add(vo, sig, a, 1.0)
                break
    if np.any(vo):
        duck = np.convolve(np.abs(vo) > 0.02, np.ones(int(0.3 * SR)) / (0.3 * SR), mode="same")
        mix = mix * (1 - 0.55 * np.clip(duck * 3, 0, 1)) + vo * 1.4
    fade = int(SR * 0.4)
    mix[-fade:] *= np.linspace(1, 0, fade)
    mix /= np.max(np.abs(mix)) + 1e-9
    mix *= 0.89
    music.write(path, mix)
    return path


def render(preview=None):
    if preview:
        for tt in preview:
            frame_at(tt).convert("RGB").save(OUT / f"e1_{tt:05.2f}.png")
        return
    wav = OUT / "ep01_audio.wav"
    soundtrack(wav)
    out = OUT / "ep01_alkobaya_eltalta.mp4"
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
        render([T["L01"] + 1, T["L03"] + 0.5, T["L04"] + 1, T["L06a"] + 0.5, T["L07"] + 2, T["L09"] + 1, T["end"] + 3])
    else:
        print(render())
