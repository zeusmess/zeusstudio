"""Episode 02 — «نعي برعي».

Barai pins his own obituary. The alley laughs, a thousand people type «البقاء لله»,
nobody comes… except Youssef at 3 a.m. with a teapot and a third glass. At dawn his
son Mamoun runs in from the airport. Twist: Barai is alive; the red «rent ledger»
was counting days, not money.

Brand rules: red only on the ledger (the twist object), Kahraman sits next to the
saddest person, the creator's eye on the roof, door-light transitions, karaoke
captions on the real voices, sonic logo.

Run: python3 page5/tools/ep2.py [preview]  -> page5/out/ep02_nai_barai.mp4 (+ cover)
"""
import math
import random
import subprocess
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from style import NIGHT, ROOT, font as _font
from characters import (youssef_body, youssef_head, dahshan_body, dahshan_head, barai_body, barai_head,
                        mamoun_body, mamoun_head, nawara_body, nawara_head, wanas_head, kahraman, suitcase)
from trailer import layer, text_layer, paste, ease, ease_back, door_wipe, LOGO_IMG
import trailer2 as t2
import trailer3 as t3
import music
from ep1 import glass, arm, teapot, cat_small, steam, obituary, GAL, D_SKIN, TEE, Y_SKIN

W, H, FPS = 1080, 1920, 30
OUT = ROOT / "out"
VO_DIR = ROOT / "assets/vo/ep02"
CREAM = (255, 240, 190)
RED = NIGHT["accent"]
B_SUIT, B_SKIN, M_JACKET, M_SKIN = (110, 62, 150), (200, 142, 104), (104, 112, 64), (198, 142, 106)


def vo_len(fid):
    f = VO_DIR / f"{fid}.wav"
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)],
                         capture_output=True, text=True).stdout.strip()
    return float(out)


D = {f"{i:02d}": vo_len(f"{i:02d}") for i in range(1, 16)}

# ---- timeline (built from the real voice lengths) ---------------------------------------
T = {}
T["L01"] = 0.35
T["hook"] = 3.3
T["phone"] = T["hook"] + 1.2
T["L02"] = T["phone"] + 0.6;   T["E02"] = T["L02"] + D["02"]
T["L03"] = T["E02"] + 0.2;     T["E03"] = T["L03"] + D["03"]
T["L04"] = T["E03"] + 0.15;    T["E04"] = T["L04"] + D["04"]
T["gate"] = T["E04"] + 0.4
T["slap"] = T["gate"] + 0.55
T["L05"] = T["gate"] + 0.95;   T["E05"] = T["L05"] + D["05"]
T["feed"] = T["E05"] + 0.4
T["night"] = T["feed"] + 3.0
T["L06"] = T["night"] + 2.3;   T["E06"] = T["L06"] + D["06"]
T["wanas"] = T["E06"] + 0.5
T["three"] = T["wanas"] + 1.5
T["pour"] = T["three"] + 0.6
T["L07"] = T["three"] + 2.1;   T["E07"] = T["L07"] + D["07"]
T["L08"] = T["E07"] + 0.35;    T["E08"] = T["L08"] + D["08"]
T["dawn"] = T["E08"] + 0.8
T["enter"] = T["dawn"] + 0.8
T["L09"] = T["dawn"] + 2.0;    T["E09"] = T["L09"] + D["09"]
T["arch"] = T["E09"] + 0.15
T["L10"] = T["E09"] + 0.55;    T["E10"] = T["L10"] + D["10"]
T["two"] = T["E10"] + 0.35
T["L11"] = T["two"] + 0.25;    T["E11"] = T["L11"] + D["11"]
T["L12"] = T["E11"] + 0.4;     T["E12"] = T["L12"] + D["12"]
T["ledger"] = T["E12"] + 0.3
T["L13"] = T["ledger"] + 0.8;  T["E13"] = T["L13"] + D["13"]
T["hug"] = T["E13"] + 0.4
T["L14"] = T["hug"] + 0.35;    T["E14"] = T["L14"] + D["14"]
T["glass"] = T["E14"] + 0.5
T["L15"] = T["glass"] + 2.0;   T["E15"] = T["L15"] + D["15"]
T["end"] = T["E15"] + 0.8
T["tease"] = T["end"] + 2.8
T["logo"] = T["tease"] + 2.6
DUR = round(T["logo"] + 2.4, 2)

LINES = [  # (start, end, speaker, text, vo file, file start)
    (T["L01"], T["L01"] + D["01"], "m", "بابا!… يا بابا!", "01"),
    (T["L02"], T["E02"], "b", "يا يوسف… علّمني أنزّل حاجة على الفيسبوك.", "02"),
    (T["L03"], T["E03"], "y", "نعي؟! يا عم برعي\nانت لسه عايش!", "03"),
    (T["L04"], T["E04"], "b", "اللي عايز يعزّي… يعزّي.", "04"),
    (T["L05"], T["E05"], "n", "هو حد بيعمل نعي لنفسه\nوهو عايش؟!", "05"),
    (T["L06"], T["E06"], "b", "شايفة يا كهرمان؟ ألف واحد كتب البقاء لله…\nومحدش جه.", "06"),
    (T["L07"], T["E07"], "b", "دي لمين؟", "07"),
    (T["L08"], T["E08"], "y", "اللي هييجي… هييجي.", "08"),
    (T["L09"], T["E09"], "m", "ملحقتكش… ملحقتكش يا بابا.", "09"),
    (T["L10"], T["E10"], "b", "لحقتني يا مأمون.", "10"),
    (T["L11"], T["E11"], "m", "إنت… إنت عايش؟!", "11"),
    (T["L12"], T["E12"], "b", "سبع سنين بقولك تعالى… وتقولي السنة الجاية.\nقلت أجرب الحاجة الوحيدة اللي بترجّع\nالولاد من الغربة… العزا.", "12"),
    (T["L13"], T["E13"], "b", "الناس فاكرة إني بعدّ فلوس…\nأنا كنت بعدّ الأيام.", "13"),
    (T["L14"], T["E14"], "m", "سامحني يا بابا…", "14"),
    (T["L15"], T["E15"], "d", "كبرت… يا ابن حسن.", "15"),
]
LINES = [l + (l[0],) for l in LINES]
SPEAKER = {"y": ("يوسف", (255, 214, 102)), "d": ("عم دهشان", (255, 240, 190)), "b": ("برعي", (214, 180, 255)),
           "m": ("مأمون", (200, 222, 150)), "n": ("نوّارة", (255, 190, 90))}

SCENES = ["L01", "hook", "phone", "gate", "feed", "night", "wanas", "three", "dawn", "two", "ledger", "hug",
          "glass", "end", "tease", "logo"]


# ---- voice-driven mouths + karaoke ------------------------------------------------------------
@lru_cache(None)
def vo_env(fid):
    f = VO_DIR / f"{fid}.wav"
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


def captions(fr, t):
    for i, (a, b, who, text, f, fs) in enumerate(LINES):
        if a - 0.15 <= t <= b + 0.25:
            al = ease((t - a + 0.15) / 0.2) * (1 - ease((t - b - 0.05) / 0.2))
            lit = sum(1 for x in word_times(i) if x <= t)
            img = caption_img(i, lit, lit - 1 if t <= b + 0.05 else -1)
            paste(fr, img, W / 2, 1640 + img.height / 2 - 60, al)


# ---- characters ---------------------------------------------------------------------------------
RIGS = {"y": (youssef_body, youssef_head, 1.0), "d": (dahshan_body, dahshan_head, 1.0), "b": (barai_body, barai_head, 1.0),
        "m": (mamoun_body, mamoun_head, 1.0), "n": (nawara_body, nawara_head, 0.8)}


@lru_cache(None)
def bust(who, expr="neutral", mouth=0.0, blink=0.0):
    body, head, sc = RIGS[who]
    k = 1.5 * sc

    def draw(c):
        c.at(400, 340, k); body(c)
        c.at(400, 340, k); head(c, expr, blink, mouth)
    return layer(800, 1300, draw)


def put(fr, who, x, face_y, expr="neutral", t=0.0, scale=1.0, alpha=1.0):
    m = q(speaking(who, t))
    blink = 1.0 if (t * 10 + {"y": 0, "d": 13, "b": 7, "m": 21, "n": 3}[who]) % 37 < 1.2 else 0.0
    img = bust(who, expr, m, blink)
    dy = math.sin(t * 1.7 + {"y": 0, "d": 2.1, "b": 1.1, "m": 3.3, "n": 4.0}[who]) * 4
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


# ---- sets -----------------------------------------------------------------------------------------
@lru_cache(None)
def khayamiya():
    """Egyptian funeral-tent fabric (no red: red belongs to the twist)."""
    def draw(c):
        c.rect(0, 0, W, 220, (24, 60, 110))
        cols = [(255, 196, 40), (38, 150, 140), (240, 236, 220), (60, 110, 190)]
        for i in range(12):
            x = i * 90 + 45
            c.poly([(x, 30), (x + 40, 110), (x, 190), (x - 40, 110)], cols[i % 4])
            c.circle(x, 110, 16, cols[(i + 2) % 4])
        for i in range(24):
            c.poly([(i * 45, 220), (i * 45 + 45, 220), (i * 45 + 22, 260)], (24, 60, 110))
    return layer(W, 270, draw)


@lru_cache(None)
def cafe_room(funeral=False):
    def draw(c):
        c.rect(0, 0, W, H, (34, 24, 30))
        for y in range(0, 1400, 46):
            off = 0 if (y // 46) % 2 else 50
            for x in range(-off, W, 100):
                c.rect(x + 3, y + 3, x + 97, y + 43, (46, 32, 38), r=5)
        c.arch(540, 1300, 330, (24, 18, 26), top=380)
        c.arch(540, 1300, 300, (16, 13, 32), top=410)
        for y in (520, 640):
            c.rect(20, y, 200, y + 10, (80, 46, 34))
            for j in range(4):
                c.rect(30 + j * 42, y - 40, 60 + j * 42, y, [(230, 200, 120), (200, 120, 70), (170, 200, 150)][j % 3], r=6)
        c.rect(880, 500, 1060, 700, (60, 40, 36), r=10)
        c.circle(970, 600, 70, (240, 230, 210))
        c.line([(540, 0), (540, 250)], (60, 50, 80), 4)
        c.circle(540, 330, 520, (255, 190, 100, 26))
        c.rect(505, 250, 575, 360, (255, 170, 0), r=12); c.rect(522, 266, 558, 344, (255, 240, 190), r=8)
        if funeral:                                # rows of empty funeral chairs
            for row, (y, s, n) in enumerate(((1040, 0.8, 6), (1150, 0.95, 5))):
                for i in range(n):
                    x = 120 + i * (840 / (n - 1))
                    c.rect(x - 40 * s, y - 170 * s, x + 40 * s, y, (150, 100, 60), r=8)
                    c.rect(x - 30 * s, y - 150 * s, x + 30 * s, y - 70 * s, (120, 80, 50), r=6)
    img = layer(W, H, draw)
    if funeral:
        img.alpha_composite(khayamiya(), (0, 0))
    return img


@lru_cache(None)
def table_front(y=1400):
    def draw(c):
        c.rect(-20, y, W + 20, y + 52, (150, 100, 60), r=14)
        c.rect(0, y + 52, W, H, (96, 62, 40))
        for x in range(0, W, 120):
            c.line([(x, y + 52), (x, H)], (80, 50, 32), 4)
    return layer(W, H, draw)


def clock_hands(fr, hours):
    d = ImageDraw.Draw(fr)
    cx, cy = 970, 600
    a_h = math.radians(hours * 30 - 90); a_m = math.radians((hours % 1) * 360 - 90)
    d.line([(cx, cy), (cx + math.cos(a_h) * 38, cy + math.sin(a_h) * 38)], fill=(40, 30, 30), width=7)
    d.line([(cx, cy), (cx + math.cos(a_m) * 56, cy + math.sin(a_m) * 56)], fill=(40, 30, 30), width=4)


def tint(fr, col, a):
    fr.alpha_composite(Image.new("RGBA", (W, H), col + (int(255 * a),)))


@lru_cache(None)
def phone():
    def draw(c):
        c.rect(0, 0, 90, 170, (20, 18, 26), r=14); c.rect(6, 12, 84, 158, (120, 170, 230), r=8)
        c.rect(14, 30, 76, 80, (250, 248, 240), r=4); c.text(45, 55, "نعي", size=18, fill=(20, 16, 20))
    return layer(90, 170, draw)


@lru_cache(None)
def ledger_closed():
    def draw(c):
        c.rect(0, 0, 200, 140, RED, r=10); c.rect(0, 0, 22, 140, (170, 20, 40), r=8)
        c.rect(40, 50, 170, 90, (250, 230, 200), r=6)
        c.text(105, 70, "دفتر الإيجار", fnt_name="Cairo", size=18, fill=(150, 30, 40))
    return layer(200, 140, draw)


# ---- scenes -----------------------------------------------------------------------------------------
def s_cold(t):
    big = t3.alley_hi()
    fr = big.crop((580, 1900, 580 + W, 1900 + H))
    tint(fr, (90, 120, 200), 0.28)                                 # dawn blue
    paste(fr, obituary(), 560, 1300)
    x = 1250 - 900 * ease(t / 2.6)
    paste(fr, full_body("m", "cry", 1.25, "walk", int(t * 10) % 8), x, 1880 - 520)
    paste(fr, layer(200, 380, lambda c: (c.at(100, 360, 1.0), suitcase(c))), x + 170, 1700)
    tint(fr, (10, 8, 24), 0.1)
    return fr


def s_hook(t):
    fr = Image.new("RGBA", (W, H), (8, 6, 14, 255))
    paste(fr, text_layer("قبلها بليلة…", 96, color=CREAM, shadow=False), W / 2, 900, ease(t / 0.35))
    return fr


def s_phone(t, at):
    fr = cafe_room().copy()
    put(fr, "b", 280, 900, "smile" if at > T["L04"] else "neutral", at)
    yex = "smile" if T["L03"] <= at <= T["E03"] + 0.3 else "neutral"
    put(fr, "y", 820, 960, yex, at)
    fr.alpha_composite(table_front())
    for x in (300, 820):
        paste(fr, layer(140, 180, lambda c: glass(c, 70, 170, 1.0, 1.25)), x, 1320)
    # Barai hands his phone to Youssef
    p = ease((at - T["L02"] - 0.4) / 0.6)
    px, py = 470 + 150 * p, 1180 - 40 * p
    paste(fr, phone(), px, py)
    arm(fr, (440, 1210), (px - 30, py + 40), B_SUIT, B_SKIN, 38)
    if p > 0.9:
        arm(fr, (690, 1240), (px + 30, py + 50), TEE, Y_SKIN, 32)
    paste(fr, cat_small(sleeping=True), 980, 1320, 0.9)
    paste(fr, text_layer("قهوة «اللي هييجي» • بالليل", 38, "Cairo", NIGHT["star"], False), W / 2, 260, ease(t / 0.4) * (1 - ease((t - 2) / 0.4)))
    return fr


@lru_cache(None)
def gate_bg():
    big = t3.alley_hi()
    fr = big.crop((580, 1900, 580 + W, 1900 + H))
    return fr


def s_gate(t, at):
    fr = gate_bg().copy()
    sp = full_body("b", "smile", 1.35)
    paste(fr, sp, 250, 1880 - sp.height / 2 + 30)
    if at >= T["slap"]:
        k = 1.0 + 0.35 * (1 - ease((at - T["slap"]) / 0.18))
        paste(fr, obituary(), 560, 1300, 1.0, scale=k)
    else:
        arm(fr, (330, 1160), (470, 1250), B_SUIT, B_SKIN, 36)
        paste(fr, obituary(), 470, 1290, scale=0.8)
    nx = 1150 - 280 * ease(t / 0.8)
    paste(fr, full_body("n", "shock" if at > T["L05"] - 0.2 else "neutral", 1.35), nx, 1880 - 400)
    return fr


COMMENTS = [("أم سيد", "البقاء لله"), ("محمود الحلاق", "ربنا يرحمه ويغفر له"), ("هبة", "إنا لله وإنا إليه راجعون"),
            ("عادل", "البقاء لله يا جماعة"), ("سامية", "ربنا يصبر أهله"), ("كابتن رضا", "الله يرحمه"),
            ("نادية", "كان راجل… البقاء لله"), ("شريف", "ربنا يرحمه"), ("أبو عمر", "البقاء والدوام لله")]


@lru_cache(None)
def comment_card(i):
    name, txt = COMMENTS[i % len(COMMENTS)]
    def draw(c):
        c.rect(0, 0, 820, 120, (240, 242, 246), r=30)
        c.circle(760, 60, 38, [(90, 140, 200), (38, 150, 140), (255, 196, 40), (160, 110, 190)][i % 4])
        c.text(690, 40, name, fnt_name="Cairo", size=26, fill=(40, 40, 60), anchor="rm")
        c.text(690, 82, txt, fnt_name="Cairo", size=30, fill=(20, 20, 30), anchor="rm")
    return layer(820, 120, draw)


@lru_cache(None)
def feed_bg():
    def draw(c):
        c.rect(0, 0, W, H, (14, 11, 28))
        c.rect(80, 120, 1000, 1880, (250, 250, 252), r=70)          # a generic phone screen
        c.rect(80, 120, 1000, 260, (245, 246, 250), r=70)
        c.circle(900, 190, 40, (110, 62, 150)); c.text(840, 175, "الحاج برعي", fnt_name="Cairo", size=34, fill=(20, 20, 30), anchor="rm")
        c.text(840, 215, "منذ ساعة", fnt_name="Cairo", size=22, fill=(120, 120, 140), anchor="rm")
        c.rect(140, 290, 940, 760, (20, 16, 20), r=10); c.rect(156, 306, 924, 744, (250, 248, 240), r=6)
        c.text(540, 420, "نعي", size=110, fill=(20, 16, 20))
        c.text(540, 560, "انتقل إلى رحمة الله تعالى", fnt_name="Cairo", size=36, fill=(40, 36, 40))
        c.text(540, 630, "الحاج برعي صاحب عمارة البركة", fnt_name="Cairo", size=40, fill=(20, 16, 20))
        c.text(540, 690, "والعزا الليلة في قهوة اللي هييجي", fnt_name="Cairo", size=30, fill=(80, 76, 80))
    return layer(W, H, draw)


def s_feed(t, at):
    fr = feed_bg().copy()
    n = int(200 + 1100 * ease(t / 2.6))
    paste(fr, text_layer(f"{n:,} تعليق".replace(",", "٬"), 36, "Cairo", (60, 60, 80), False, w=500, h=80), 360, 800)
    for k in range(9):
        y = 1820 - (t * 620 - k * 150)
        if 860 < y < 1880:
            paste(fr, comment_card(k), 540, y)
    for j in range(5):                                              # little hearts floating up
        p = ((t * 0.9 + j * 0.23) % 1.0)
        hx, hy = 880 - j * 40, 790 - p * 260
        ImageDraw.Draw(fr).ellipse([hx - 14, hy - 14, hx + 14, hy + 14], fill=(160, 110, 190, int(220 * (1 - p))))
    return fr


def s_night(t, at, youssef=False):
    fr = cafe_room(True).copy()
    hours = 22 + min(5.0, t / 2.3 * 5) if not youssef else 3.0
    clock_hands(fr, hours % 12)
    put(fr, "b", 330, 930, "sad" if at > T["L06"] - 0.5 else "neutral", at)
    if youssef:
        slide = ease((at - T["three"]) / 0.8)
        put(fr, "y", 1250 - 450 * slide, 960, "neutral", at)
    fr.alpha_composite(table_front(1420))
    paste(fr, ledger_closed(), 330, 1395)
    if not youssef:                                                 # Barai writes in the red ledger
        wx = 360 + math.sin(at * 7) * 14
        arm(fr, (460, 1240), (wx + 10, 1370), B_SUIT, B_SKIN, 38)
        ImageDraw.Draw(fr).line([(wx, 1380), (wx - 10, 1410)], fill=(30, 30, 40), width=6)
    paste(fr, cat_small(blink=1.0 if int(at * 3) % 9 == 0 else 0.0), 530, 1360)     # Kahraman, next to the sad one
    if youssef:
        lv = [1, 1, 1]
        gx = (330, 610, 800)
        pp = (at - T["pour"]) / 1.4
        for i, x in enumerate(gx):
            lv[i] = 0 if pp < i / 3 else (1 if pp > (i + 1) / 3 else q((pp - i / 3) * 3, 6))
            paste(fr, layer(140, 180, lambda c, l=lv[i]: glass(c, 70, 170, l, 1.25)), x, 1335)
        if 0 <= pp <= 1:
            tx = 330 + 470 * pp
            paste(fr, teapot(), tx + 60, 1150)
            ImageDraw.Draw(fr).line([(tx - 40, 1180), (tx - 10, 1320)], fill=(180, 70, 30, 230), width=9)
            arm(fr, (700, 1230), (tx + 150, 1130), TEE, Y_SKIN, 32)
        steam(fr, at, [x for x, l in zip(gx, lv) if l > 0.6])
    else:
        labels = [("١٠ بالليل", 0.0), ("١٢ بالليل", 0.9), ("٣ الفجر", 1.8)]
        for txt, a0 in labels:
            al = ease((t - a0) / 0.2) * (1 - ease((t - a0 - 0.8) / 0.15)) if a0 < 1.8 else ease((t - a0) / 0.2) * (1 - ease((t - 2.4) / 0.3))
            paste(fr, text_layer(txt, 70, color=NIGHT["text"], h=150), W / 2, 330, al)
    tint(fr, (10, 8, 30), 0.18)
    return fr


@lru_cache(None)
def pharmacy_bg(on=True):
    def draw(c):
        c.rect(0, 0, W, H, (24, 20, 44))
        for y in range(0, H, 46):
            off = 0 if (y // 46) % 2 else 50
            for x in range(-off, W, 100):
                c.rect(x + 3, y + 3, x + 97, y + 43, (32, 26, 54), r=5)
        c.rect(140, 300, 940, 420, (24, 60, 50), r=16)
        c.text(540, 360, "صيدلية بكرة أحسن", size=64, fill=(120, 240, 200))
        c.arch(540, 1500, 300, (150, 96, 70), top=640)
        c.arch(540, 1500, 270, (255, 230, 170) if on else (18, 16, 34), top=670)
    return layer(W, H, draw)


@lru_cache(None)
def wanas_bust(look=0.0):
    return layer(500, 700, lambda c: (c.at(250, 300, 1.6), wanas_head(c, "sad", 0, 0, look)))


def s_wanas(t, at):
    on = t < 0.9
    fr = pharmacy_bg(on).copy()
    if on:
        paste(fr, wanas_bust(-1.0), 540, 1180)
    tint(fr, (10, 8, 24), 0.1)
    return fr


def s_dawn(t, at):
    fr = cafe_room(True).copy()
    clock_hands(fr, 5.1)
    tint(fr, (80, 110, 190), 0.22)
    # taxi headlights sweep through the arch
    if t < 1.3:
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        sx = 200 + 700 * (t / 1.3)
        for dx in (-60, 60):
            d.polygon([(sx + dx, 900), (sx + dx - 300, 1500), (sx + dx + 300, 1500)], fill=(255, 240, 180, 70))
        fr.alpha_composite(ov.filter(ImageFilter.GaussianBlur(20)))
    if at >= T["arch"]:                                              # Barai in the doorway, backlit (behind Mamoun)
        a = ease((at - T["arch"]) / 0.5)
        sp = full_body("b", "neutral", 0.75)
        paste(fr, sp, 740, 1300 - sp.height / 2 + 20, a)
    # Mamoun comes in through the arch and falls to his knees among the empty chairs
    if at >= T["enter"]:
        p = ease((at - T["enter"]) / 1.1)
        sc = 0.55 + 0.45 * p
        fx = 560 - 120 * p
        fy = 820 + 480 * p
        put(fr, "m", fx, fy, "cry", at, scale=sc)
        if p >= 1:
            tears(fr, at, fx, fy - 15)
    return fr


def s_two(t, at):
    fr = cafe_room(True).copy()
    tint(fr, (80, 110, 190), 0.16)
    bex = "cry" if at > T["L12"] + 2.5 else "sad"
    put(fr, "b", 330, 920, bex, at)
    put(fr, "m", 760, 940, "shock" if at < T["E11"] + 0.3 else "cry", at)
    if bex == "cry":
        tears(fr, at, 330, 905)
    z = 1 + 0.06 * ease(t / 6)
    cw, ch = W / z, H / z
    return fr.crop((int((W - cw) / 2), int((H - ch) / 2 - 60), int((W + cw) / 2), int((H + ch) / 2 - 60))).resize((W, H))


@lru_cache(None)
def ledger_open(k):
    """Close-up of the red ledger: tally marks, then the last line."""
    def draw(c):
        c.rect(0, 0, W, H, (96, 62, 40))
        for x in range(0, W, 120):
            c.line([(x, 0), (x, H)], (80, 50, 32), 4)
        c.rect(80, 420, 1000, 1500, RED, r=24)
        c.rect(110, 450, 530, 1470, (250, 240, 220), r=8); c.rect(550, 450, 970, 1470, (250, 240, 220), r=8)
        rnd = random.Random(7)
        for row in range(14):
            for g in range(4):
                x0, y0 = 140 + g * 95, 500 + row * 66
                for s in range(4):
                    c.line([(x0 + s * 14, y0), (x0 + s * 14 + rnd.uniform(-3, 3), y0 + 40)], (40, 40, 70), 4)
                c.line([(x0 - 6, y0 + 34), (x0 + 52, y0 + 6)], (40, 40, 70), 4)
        for i, d in enumerate(("اليوم ٢٥٥١", "اليوم ٢٥٥٢", "اليوم ٢٥٥٣", "اليوم ٢٥٥٤")):
            c.text(760, 540 + i * 80, d, fnt_name="Cairo", size=40, fill=(40, 40, 70))
        if k > 0:
            c.text(760, 940, "اليوم ٢٥٥٥", fnt_name="Cairo", size=64, fill=(30, 30, 60))
            c.text(760, 1040, "من غير مأمون", fnt_name="Cairo", size=64, fill=(150, 30, 40))
            c.line([(600, 1110), (920, 1110)], (150, 30, 40), 5)
    return layer(W, H, draw)


def s_ledger(t, at):
    fr = ledger_open(1 if at >= T["L13"] + 0.6 else 0).copy()
    if t < 0.6:                                                      # the cover swings open
        w = int(920 * (1 - ease(t / 0.6)))
        if w > 4:
            cov = Image.new("RGBA", (w, 1080), RED + (255,))
            fr.alpha_composite(cov, (80 + 920 - w, 420))
    z = 1 + 0.15 * ease(t / 4)
    cw, ch = W / z, H / z
    cx, cy = 600 + 160 * ease((at - T["L13"]) / 2), 960
    fr = fr.crop((int(cx - cw / 2), int(cy - ch / 2), int(cx + cw / 2), int(cy + ch / 2))).resize((W, H))
    return fr


def s_hug(t, at):
    fr = cafe_room(True).copy()
    tint(fr, (90, 120, 200), 0.12)
    p = ease(t / 0.9)
    put(fr, "b", 330 + 110 * p, 920, "cry", at)
    put(fr, "m", 760 - 130 * p, 950, "cry", at)
    arm(fr, (600, 1220), (520, 1150), B_SUIT, B_SKIN, 40) if p > 0.8 else None
    tears(fr, at, 630, 935)
    return fr


def s_glass(t, at):
    fr = cafe_room(True).copy()
    tint(fr, (120, 140, 200), 0.10)
    if at >= T["L15"] - 0.5:                                         # Dahshan in the doorway, smiling (behind them)
        sp = full_body("d", "smile", 0.72)
        paste(fr, sp, 520, 1300 - sp.height / 2 + 20, ease((at - T["L15"] + 0.5) / 0.4))
    put(fr, "b", 250, 930, "smile", at)
    put(fr, "m", 760, 960, "sad", at)
    yx = 1000 + 460 * ease((t - 1.3) / 0.8)
    put(fr, "y", yx, 980, "smile", at)
    fr.alpha_composite(table_front(1420))
    gx = 960 - 200 * ease((t - 0.2) / 1.0)                          # the third glass slides to Mamoun
    paste(fr, layer(140, 180, lambda c: glass(c, 70, 170, 1.0, 1.25)), gx, 1335)
    steam(fr, at, [gx])
    if t < 1.3:
        arm(fr, (900, 1250), (gx + 30, 1300), TEE, Y_SKIN, 32)
    return fr


@lru_cache(None)
def end_bg():
    def draw(c):
        c.rect(0, 0, W, H, NIGHT["sky"])
        c.arch(540, 1500, 430, NIGHT["sky2"], top=420)
        c.circle(900, 190, 60, NIGHT["moon"]); c.circle(926, 172, 56, NIGHT["sky"])
    return layer(W, H, draw)


def s_end(t, at):
    fr = end_bg().copy()
    paste(fr, text_layer("ماتستناش العزا", 90, color=NIGHT["text"]), W / 2, 780, ease(t / 0.4))
    paste(fr, text_layer("عشان ترجع.", 90, color=NIGHT["text"]), W / 2, 900, ease((t - 0.4) / 0.4))
    paste(fr, text_layer("مين وحشك ومكلمتوش من زمان؟", 44, "Cairo", CREAM, False), W / 2, 1110, ease((t - 1.0) / 0.4))
    paste(fr, text_layer("كلّمه دلوقتي.", 56, "Cairo", NIGHT["text"], False), W / 2, 1200, ease((t - 1.4) / 0.4))
    paste(fr, layer(240, 240, lambda c: (c.at(120, 230, 1.0), kahraman(c))), 760, 460, ease((t - 0.3) / 0.4))
    return fr


@lru_cache(None)
def light_pole():
    def draw(c):
        c.rect(70, 0, 90, 1100, (70, 70, 80))
        c.rect(30, 40, 130, 320, (30, 30, 36), r=20)
        for i, col in enumerate(((60, 50, 50), (255, 170, 0), (60, 80, 60))):
            c.circle(80, 90 + i * 90, 34, col)
    return layer(160, 1100, draw)


def s_tease(t, at):
    big = t3.alley_hi()
    fr = big.crop((0, 1900, W, 1900 + H))
    tint(fr, (40, 30, 60), 0.35)
    paste(fr, light_pole(), 880, 1300)
    sp = full_body("n", "sad", 1.4)
    paste(fr, sp, 520, 1880 - sp.height / 2 + 20)
    nb = layer(220, 170, lambda c: (c.rect(0, 0, 220, 170, (60, 96, 150), r=10), c.rect(10, 10, 210, 160, (250, 248, 240), r=6),
                                    [c.line([(30, 40 + i * 24), (190, 40 + i * 24)], (150, 150, 170), 3) for i in range(5)]))
    paste(fr, nb, 430, 1330)
    paste(fr, layer(W, 260, lambda c: c.rect(80, 30, W - 80, 230, (12, 9, 22, 220), r=50)), W / 2, 330, ease((t - 0.2) / 0.3))
    paste(fr, text_layer("الحكاية الجاية…", 50, "Cairo", CREAM, False), W / 2, 280, ease((t - 0.2) / 0.3))
    paste(fr, text_layer("دفتر نوّارة", 110, h=220), W / 2, 380, ease((t - 0.8) / 0.3), scale=0.9 + 0.1 * ease_back((t - 0.8) / 0.4))
    return fr


def s_logo(t, at):
    fr = Image.new("RGBA", (W, H), NIGHT["sky"] + (255,))
    paste(fr, LOGO_IMG, W / 2, 880, ease(t / 0.3), scale=0.6 + 0.4 * ease_back(t / 0.7))
    paste(fr, text_layer("@hara.8bit", 60, "Cairo", NIGHT["text"], False), W / 2, 1500, ease((t - 0.6) / 0.4))
    paste(fr, text_layer("تابعنا عشان الحكاية الجاية", 40, "Cairo", NIGHT["star"], False), W / 2, 1590, ease((t - 0.9) / 0.4))
    return fr


ROUTE = [("hook", s_hook), ("phone", s_phone), ("gate", s_gate), ("feed", s_feed), ("night", s_night),
         ("wanas", s_wanas), ("three", None), ("dawn", s_dawn), ("two", s_two), ("ledger", s_ledger), ("hug", s_hug),
         ("glass", s_glass), ("end", s_end), ("tease", s_tease), ("logo", s_logo)]


def frame_at(t):
    if t < T["hook"]:
        fr = s_cold(t)
    else:
        name, fn = None, None
        for nm, f in ROUTE:
            if t >= T[nm]:
                name, fn = nm, f
        if name == "hook":
            fr = s_hook(t - T["hook"])
        elif name == "three":
            fr = s_night(t - T["three"], t, youssef=True)
        else:
            fr = fn(t - T[name], t)
    captions(fr, t)
    if T["phone"] <= t < T["end"] or t < T["hook"]:
        paste(fr, text_layer("@hara.8bit", 30, "Cairo", (255, 255, 255), False, w=400, h=60), 140, 70, 0.45)
    if T["hook"] - 0.2 <= t < T["hook"] + 0.15:
        a = 1 - abs(t - T["hook"]) / 0.2
        fr.alpha_composite(Image.new("RGBA", (W, H), (255, 245, 225, int(255 * max(0, a)))))
    for nm in ("phone", "gate", "feed", "night", "wanas", "three", "dawn", "ledger", "end", "tease", "logo"):
        c = T[nm]
        if c - 0.3 <= t < c + 0.3:
            door_wipe(fr, (t - (c - 0.3)) / 0.6)
    if T["two"] - 0.2 <= t < T["two"] + 0.2:                      # a soft white bloom when Barai speaks
        a = 1 - abs(t - T["two"]) / 0.2
        fr.alpha_composite(Image.new("RGBA", (W, H), (255, 245, 225, int(140 * a))))
    return fr


# ---- sound ---------------------------------------------------------------------------------------
def soundtrack(path):
    SR = music.SR
    n = int(DUR * SR)
    tr = np.zeros(n); lead = np.zeros(n)
    rng = np.random.default_rng(5)

    def pad(notes, a, b, g):
        k = np.arange(int((b - a) * SR)) / SR
        env = np.minimum(1, k / 1.2) * np.minimum(1, (b - a - k) / 1.2)
        sig = sum(music.lp(np.sign(np.sin(2 * np.pi * music.hz(nm) * k * (1 + d))) * 0.3, 900)
                  for nm in notes for d in (-0.003, 0.003))
        music.add(tr, sig * env * g, a)

    def burst(dur, lo, hi, decay):
        k = np.arange(int(dur * SR)) / SR
        return music.lp(music.hp(rng.normal(0, 1, len(k)), lo), hi) * np.exp(-k * decay)

    def ping(at, g=0.25):
        k = np.arange(int(0.25 * SR)) / SR
        music.add(tr, (np.sin(2 * np.pi * 1320 * k) + 0.5 * np.sin(2 * np.pi * 1980 * k)) * np.exp(-k * 18), at, g)

    def clink(at, g=0.3):
        k = np.arange(int(0.5 * SR)) / SR
        music.add(tr, sum(np.sin(2 * np.pi * f * k) for f in (2400, 3900, 5600)) * np.exp(-k * 9) / 3, at, g)

    # cold open: running steps, rolling suitcase, dawn drone
    pad(["D2", "A2"], 0, T["hook"], 0.1)
    for i in range(6):
        music.add(tr, burst(0.1, 200, 2000, 40) * 0.6, 0.2 + i * 0.42)
    music.add(tr, music.lp(rng.normal(0, 1, int(2.8 * SR)), 300) * 0.12, 0.2)
    # comedy: the 8-bit groove + hook (phone, gate, feed)
    music.groove(tr, T["phone"], T["night"] - 0.3, full=True)
    music.play_hook(lead, T["phone"] + 0.1, music.lead, 0.3, bars=[0, 1, 2, 3])
    for i in range(6):                                       # typing on the phone
        music.add(tr, burst(0.03, 3000, 8000, 120) * 0.3, T["L02"] + 1.0 + i * 0.13)
    music.add(tr, burst(0.12, 300, 5000, 40) * 0.9, T["slap"])
    for i in range(14):                                      # notifications pile up
        ping(T["feed"] + 0.2 + i * 0.19 + rng.uniform(-0.04, 0.04), 0.18)
    # night: clock ticks, the sad music box
    for i in range(int((T["three"] - T["night"]) / 0.5)):
        music.add(tr, burst(0.02, 2000, 6000, 200) * 0.35, T["night"] + i * 0.5)
    pad(["G2", "D3", "Bb3"], T["night"], T["dawn"], 0.11)
    music.play_hook(lead, T["night"] + 0.2, music.musicbox, 0.38, bars=[2, 3], stretch=1.3)
    music.add(tr, burst(0.04, 1500, 6000, 150) * 0.5, T["wanas"] + 0.9)    # light switch
    # 3 a.m.: Youssef pours, the hook comes back (ep 1 callback)
    music.add(tr, music.lp(rng.normal(0, 1, int(1.4 * SR)), 1800) * 0.13, T["pour"])
    for i in range(3):
        clink(T["pour"] + 0.45 + i * 0.47, 0.25)
    music.play_hook(lead, T["three"] + 0.3, music.musicbox, 0.42, bars=[0, 1], stretch=1.2)
    # dawn: taxi, door, suitcase, knees
    k = np.arange(int(1.6 * SR)) / SR
    music.add(tr, music.lp(np.sign(np.sin(2 * np.pi * 34 * k)) * 0.4 + rng.normal(0, 0.2, len(k)), 500)
              * np.sin(np.pi * k / 1.6) * 0.5, T["dawn"])
    music.add(tr, burst(0.2, 80, 900, 20) * 0.8, T["dawn"] + 1.2)
    music.add(tr, music.doum()[: int(0.2 * SR)] * 0.5, T["enter"] + 1.1)
    for i in range(10):                                      # heartbeat under «ملحقتكش»
        music.add(tr, music.doum()[: int(0.25 * SR)] * 0.3, T["L09"] - 0.6 + i * 0.75)
    # twist: silence, then strings swell under Barai's confession
    pad(["D3", "F#3", "A3"], T["L12"] - 0.2, T["hug"] + 1.0, 0.13)
    pad(["D2", "A2", "D3", "F#4"], T["L12"] + 3.0, T["end"] + 0.5, 0.1)
    music.add(tr, burst(0.3, 1000, 6000, 15) * 0.4, T["ledger"] + 0.1)       # page turns
    music.play_hook(lead, T["ledger"] + 0.3, music.musicbox, 0.4, bars=[0, 1, 2, 3], stretch=1.1)
    music.play_hook(lead, T["hug"] + 0.2, music.lead, 0.28, bars=[0, 1, 2, 3], stretch=0.8)
    music.add(tr, burst(0.5, 400, 2000, 6) * 0.15, T["glass"] + 0.2)        # glass slides on wood
    music.add(tr, music.sonic_logo(), T["logo"] + 0.1, 0.9)
    music.add(lead, music.lead("D5", 0.15), T["tease"] + 0.9, 0.3)
    music.add(lead, music.lead("F#5", 0.4), T["tease"] + 1.05, 0.3)
    mix = music.hp(tr + music.echo(lead, delay=0.42, fb=0.3, mix=0.35), 38)

    vo = np.zeros(n)
    for a, b, who, text, f, fs in LINES:
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(VO_DIR / f"{f}.wav"), "-f", "f32le", "-ac", "1",
                              "-ar", str(SR), "-"], capture_output=True).stdout
        music.add(vo, np.frombuffer(raw, np.float32).astype(np.float64), fs, 1.0)
    from scipy.signal import fftconvolve
    k = np.arange(int(0.45 * SR)) / SR
    ir = rng.normal(0, 1, len(k)) * np.exp(-k * 13); ir = music.lp(ir, 3500); ir /= np.sqrt((ir ** 2).sum())
    vo = vo + fftconvolve(vo, ir)[: n] * 0.2
    duck = np.convolve(np.abs(vo) > 0.02, np.ones(int(0.3 * SR)) / (0.3 * SR), mode="same")
    mix = mix * (1 - 0.6 * np.clip(duck * 3, 0, 1)) + vo * 1.4
    fade = int(SR * 0.4); mix[-fade:] *= np.linspace(1, 0, fade)
    mix /= np.max(np.abs(mix)) + 1e-9; mix *= 0.89
    music.write(path, mix)


def cover():
    """No spoilers: Barai alone among the empty funeral chairs, Kahraman beside him."""
    fr = s_night(3.0, T["L06"] - 0.4)
    grad = Image.new("L", (1, H)); grad.putdata([int(235 * max(0, 1 - (y - 230) / 520)) if y > 230 else 235 for y in range(H)])
    dark = Image.new("RGBA", (W, H), (10, 8, 24, 255)); dark.putalpha(grad.resize((W, H)))
    fr.alpha_composite(dark)
    paste(fr, text_layer("نعي برعي", 150, h=300), W / 2, 380)
    lg = LOGO_IMG.copy(); m = Image.new("L", lg.size, 0)
    ImageDraw.Draw(m).ellipse([50, 50, lg.width - 50, lg.height - 50], fill=255); lg.putalpha(m)
    size, tw, gap = 190, 360, 30
    lg = lg.resize((size, size), Image.LANCZOS)
    glow = Image.new("RGBA", (size + 80, size + 80), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([20, 20, size + 60, size + 60], fill=(255, 214, 102, 90))
    glow = glow.filter(ImageFilter.GaussianBlur(16))
    total = size + gap + tw
    x_logo, x_text, y = W / 2 + total / 2 - size / 2, W / 2 - total / 2 + tw / 2, 600
    paste(fr, glow, x_logo, y); paste(fr, lg, x_logo, y)
    paste(fr, text_layer("حكاية رقم ٠٢", 58, "Cairo", CREAM, False, w=420, h=120), x_text, y)
    out = OUT / "ep02_cover.png"
    fr.convert("RGB").save(out)
    return out


def render(preview=None):
    if preview:
        for tt in preview:
            frame_at(tt).convert("RGB").save(OUT / f"e2_{tt:05.2f}.png")
        return
    wav = OUT / "ep02_audio.wav"
    soundtrack(wav)
    out = OUT / "ep02_nai_barai.mp4"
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
        render([1.5, T["hook"] + 0.6, T["L03"] + 1, T["L05"] + 0.5, T["feed"] + 1.5, T["night"] + 1.0, T["L06"] + 1,
                T["wanas"] + 0.5, T["pour"] + 0.7, T["L08"] + 0.5, T["L09"] + 1, T["L10"] + 0.3, T["L12"] + 2,
                T["L13"] + 1.5, T["L14"] + 0.8, T["L15"] + 0.6, T["end"] + 2, T["tease"] + 1.5])
    else:
        print(cover())
        print(render())
