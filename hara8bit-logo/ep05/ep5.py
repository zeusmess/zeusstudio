"""Episode 05 — «٧ دقايق».

Every clock in Youssef's home runs 7 minutes fast; his mother always says «سيبهم… هما كده مظبوطين».
After the forty days he sets them right for the first time, and on his first day at the new job
(Mamoun's company, ep 04) he is late — exactly 7 minutes. That night, behind the kitchen clock,
a red envelope (the red detail = the twist) in her handwriting: he is like his father, always
7 minutes late, so she moved the clocks so he would never be late for anything, or for anyone.
«كانت بتكسبلي ٧ دقايق من عمري… كل يوم.» Next morning he moves them forward again.

The mother is never drawn: only her voice, her shadow in the kitchen door, her hand and her shawl.

Run: python3 page5/tools/ep5.py [preview]  -> page5/out/ep05_sab3_da2ayeq.mp4 (+ cover)
"""
import math
import subprocess
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from style import NIGHT, ROOT
from characters import kahraman
from trailer import layer, text_layer, paste, ease, ease_back, door_wipe
import music
import epkit as K
from epkit import put, tint, tears, zoom, W, H, FPS, CREAM
from ep1 import arm, Y_SKIN

OUT = ROOT / "out"
K.VO_DIR = ROOT / "assets/vo/ep05"
RED = NIGHT["accent"]
M_SKIN, SHAWL, Y_SLEEVE = (206, 150, 112), (128, 124, 84), (60, 70, 96)
INK = (40, 44, 90)
AR = str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩")

TXT = {
    "01": "قوم يا يوسف… الساعة سبعة،\nهتتأخر!",
    "02": "يا ماما… كل الساعات اللي في البيت متقدمة.\nأنا هظبطهم.",
    "03": "سيبهم يا حبيبي…\nهما كده مظبوطين.",
    "04": "اتأخرت سبع دقايق يا يوسف…\nفي أول يوم؟",
    "05": "أول مرة في حياتي…\nأتأخر.",
    "06": "يا يوسف… إنت زي أبوك،\nدايماً متأخر سبع دقايق.\nفقدّمت الساعات… عشان عمرك ما تتأخر\nعلى حاجة… ولا على حد.",
    "07": "كانت بتكسبلي سبع دقايق من عمري…\nكل يوم.",
    "08": "مش هتأخر تاني…\nيا ماما.",
}
WHO = {"01": "u", "02": "y", "03": "u", "04": "m", "05": "y", "06": "u", "07": "y", "08": "y"}
K.TEXTS.update({k: v.replace("\n", " ") for k, v in TXT.items()})
D = {k: K.vo_len(k) for k in TXT}

T = {}
T["L01"] = 0.8;                 T["E01"] = T["L01"] + D["01"]
T["years"] = max(3.6, T["E01"] + 0.8)
T["room"] = T["years"] + 3.4
T["L02"] = T["room"] + 0.9;     T["E02"] = T["L02"] + D["02"]
T["L03"] = T["E02"] + 0.5;      T["E03"] = T["L03"] + D["03"]
T["loss"] = T["E03"] + 1.0
T["fix"] = T["loss"] + 2.4
T["office"] = T["fix"] + 3.6
T["L04"] = T["office"] + 1.2;   T["E04"] = T["L04"] + D["04"]
T["L05"] = T["E04"] + 0.6;      T["E05"] = T["L05"] + D["05"]
T["night"] = T["E05"] + 0.9
T["letter"] = T["night"] + 2.6
T["L06"] = T["letter"] + 0.8;   T["E06"] = T["L06"] + D["06"]
T["cry"] = T["E06"] + 0.5
T["L07"] = T["cry"] + 0.6;      T["E07"] = T["L07"] + D["07"]
T["fwd"] = T["E07"] + 1.2
T["L08"] = T["fwd"] + 2.4;      T["E08"] = T["L08"] + D["08"]
T["end"] = T["E08"] + 1.2
T["tease"] = T["end"] + 3.6
DUR = round(T["tease"] + 2.6, 2)

K.LINES = [(T[f"L{k}"], T[f"E{k}"], WHO[k], TXT[k], k, T[f"L{k}"]) for k in TXT]
K.SPEAKER = {"y": ("يوسف", (255, 214, 102)), "u": ("ماما", (214, 206, 150)), "m": ("مأمون", (200, 222, 150))}


# ---- clocks -------------------------------------------------------------------------------------
@lru_cache(None)
def clock_face(r, frame=(120, 86, 40), face=(252, 248, 236)):
    s = int(r * 2 + 20)

    def draw(c):
        c.circle(s / 2, s / 2, r + 8, frame); c.circle(s / 2, s / 2, r - 6, face)
        for i in range(12):
            a = math.radians(i * 30)
            rr = 7 if i % 3 else 11
            c.circle(s / 2 + math.sin(a) * r * 0.78, s / 2 - math.cos(a) * r * 0.78, rr * r / 230, (60, 50, 60))
    return layer(s, s, draw)


def clock(fr, x, y, r, minutes, frame=(120, 86, 40), sec=None):
    """minutes = minutes after midnight (float)."""
    paste(fr, clock_face(r, frame), x, y)
    d = ImageDraw.Draw(fr)
    am = math.radians((minutes % 60) * 6)
    ah = math.radians(((minutes / 60) % 12) * 30)
    d.line([(x, y), (x + math.sin(ah) * r * 0.5, y - math.cos(ah) * r * 0.5)], fill=(40, 30, 40), width=max(4, int(r / 14)))
    d.line([(x, y), (x + math.sin(am) * r * 0.74, y - math.cos(am) * r * 0.74)], fill=(40, 30, 40), width=max(3, int(r / 22)))
    if sec is not None:
        a = math.radians(sec * 6)
        d.line([(x, y), (x + math.sin(a) * r * 0.8, y - math.cos(a) * r * 0.8)], fill=(200, 160, 60), width=max(2, int(r / 60)))
    d.ellipse([x - r / 18, y - r / 18, x + r / 18, y + r / 18], fill=(40, 30, 40))


@lru_cache(None)
def phone(hhmm, label=""):
    def draw(c):
        c.rect(0, 0, 300, 520, (24, 24, 30), r=40)
        c.rect(16, 30, 284, 490, (30, 44, 80), r=24)
        c.d.text((150 * 4, 200 * 4), hhmm, font=__import__("style").font("Cairo", 84 * 4), fill=(255, 255, 255), anchor="mm", direction="ltr")
        if label:
            c.text(150, 300, label, fnt_name="Cairo", size=26, fill=(200, 210, 240))
    return layer(300, 520, draw)


# ---- sets -----------------------------------------------------------------------------------------
CLOCKS = [(250, 470, 95), (560, 420, 130), (850, 520, 80)]          # living-room wall


@lru_cache(None)
def flat_bg(night=False, mourning=False):
    wall = (196, 170, 140) if not night else (70, 58, 70)
    def draw(c):
        c.rect(0, 0, W, H, wall)
        c.rect(0, 1180, W, H, (120, 86, 64) if not night else (60, 44, 40))
        # kitchen doorway on the right (arch, the brand shape)
        c.arch(930, 1180, 150, (255, 226, 160) if not night else (40, 32, 44), top=700)
        # framed photo: a soft silhouette with a headscarf
        c.rect(70, 760, 330, 1080, (120, 86, 40), r=10); c.rect(88, 778, 312, 1062, (226, 214, 190), r=4)
        c.circle(200, 900, 58, SHAWL); c.rect(130, 940, 270, 1062, SHAWL, r=40); c.circle(200, 912, 40, M_SKIN)
        if mourning:
            c.poly([(70, 830), (140, 760), (176, 760), (70, 866)], (20, 18, 24))
        # sofa
        c.rect(60, 1220, 700, 1420, (110, 90, 120) if not night else (60, 50, 70), r=40)
        c.rect(60, 1120, 700, 1260, (126, 104, 136) if not night else (70, 58, 80), r=40)
    return layer(W, H, draw)


def mom_shadow(fr, a=1.0):
    """Her shadow on the kitchen floor/wall: a headscarf silhouette, never her face."""
    sh = layer(260, 520, lambda c: (c.circle(130, 120, 80, (90, 60, 40)), c.poly([(40, 170), (220, 170), (250, 520), (10, 520)], (90, 60, 40))))
    paste(fr, sh, 930, 960, 0.45 * a)


@lru_cache(None)
def shawl_chair():
    def draw(c):
        c.rect(40, 0, 320, 380, (120, 86, 64), r=30)
        c.rect(20, 360, 340, 440, (140, 100, 74), r=20)
        c.rect(30, 440, 70, 640, (100, 72, 54)); c.rect(290, 440, 330, 640, (100, 72, 54))
        c.poly([(60, 60), (300, 60), (320, 330), (40, 330)], SHAWL)               # her shawl left on it
        for x in range(60, 320, 24):
            c.line([(x, 330), (x - 4, 370)], (100, 96, 64), 4)
    return layer(360, 660, draw)


# ---- scenes ---------------------------------------------------------------------------------------
def s_cold(t):
    fr = Image.new("RGBA", (W, H), (30, 24, 34, 255))
    clock(fr, 540, 760, 330, 7 * 60 + 7, sec=(t * 1) % 60)
    paste(fr, phone("07:00", "الموبايل"), 880, 1130, ease((t - 1.6) / 0.4), scale=0.55)
    paste(fr, text_layer("+٧", 90, "Cairo", NIGHT["text"], False, w=300, h=160), 800, 420, ease((t - 2.0) / 0.3))
    paste(fr, text_layer("كل الساعات في بيتنا…", 60, "Cairo", CREAM, False), W / 2, 260, ease((t - 2.2) / 0.3))
    paste(fr, text_layer("متقدمة ٧ دقايق", 110, h=220), W / 2, 1400, ease((t - 2.5) / 0.3))
    return zoom(fr, 1.0 + 0.04 * t / 3.6, 540, 900)


def s_years(t, at):
    fr = Image.new("RGBA", (W, H), (20, 16, 34, 255))
    yr = 2006 + min(20, int(t / 3.0 * 20))
    clock(fr, 540, 640, 220, 7 * 60 + 7)
    paste(fr, text_layer(str(yr).translate(AR), 140, h=260), W / 2, 1060)
    lab = ["المدرسة", "الجامعة", "الشغل"][min(2, int(t / 1.1))]
    paste(fr, text_layer(lab + "… دايماً أول واحد", 52, "Cairo", CREAM, False), W / 2, 1240)
    paste(fr, text_layer("٢٠ سنة… عمره ما اتأخر", 46, "Cairo", NIGHT["star"], False), W / 2, 1360, ease((t - 0.4) / 0.4))
    return fr


def s_room(t, at):
    fr = flat_bg().copy()
    for (x, y, r) in CLOCKS:
        clock(fr, x, y, r, 7 * 60 + 47, sec=at % 60)
    if at > T["L03"] - 0.3:
        mom_shadow(fr, ease((at - T["L03"] + 0.3) / 0.3))
    put(fr, "y", 480, 1000, "angry" if at < T["L03"] else "neutral", at, look=0.5)
    paste(fr, layer(240, 240, lambda c: (c.at(120, 230, 0.8), kahraman(c))), 620, 1150)   # on the sofa
    paste(fr, text_layer("البيت • الصبح", 38, "Cairo", (60, 40, 40), False), W / 2, 200, ease(t / 0.4) * (1 - ease((t - 2.2) / 0.4)))
    return fr


def s_loss(t, at):
    fr = flat_bg(True, True).copy()
    for (x, y, r) in CLOCKS:
        clock(fr, x, y, r, 21 * 60 + 7, frame=(80, 60, 40))
    paste(fr, shawl_chair(), 760, 1200)
    tint(fr, (10, 8, 20), 0.25)
    paste(fr, text_layer("بعد الأربعين…", 96, color=CREAM), W / 2, 260, ease(t / 0.5))
    return fr


def s_fix(t, at):
    fr = flat_bg(True, True).copy()
    p = [ease((t - 0.3 - i * 0.9) / 0.7) for i in range(3)]
    for i, (x, y, r) in enumerate(CLOCKS):
        clock(fr, x, y, r, 21 * 60 + 7 - 7 * p[i], frame=(80, 60, 40))
    i = min(2, int(max(0, t - 0.3) / 0.9))
    x, y, r = CLOCKS[i]
    arm(fr, (x + 200, y + 520), (x + r * 0.3, y - r * 0.4), Y_SLEEVE, Y_SKIN, 36)
    paste(fr, shawl_chair(), 760, 1200)
    put(fr, "y", 560, 1260, "sad", at, scale=0.9, look=-0.3)
    tint(fr, (10, 8, 20), 0.2)
    paste(fr, text_layer("أول مرة… الساعات مظبوطة", 60, "Cairo", CREAM, False), W / 2, 200, ease((t - 2.8) / 0.4))
    return fr


@lru_cache(None)
def office_bg():
    def draw(c):
        c.rect(0, 0, W, H, (214, 220, 226))
        c.rect(120, 560, 960, 980, (150, 190, 220)); c.line([(540, 560), (540, 980)], (214, 220, 226), 10)
        c.rect(0, 1300, W, H, (120, 110, 100))
        c.rect(80, 1240, 1000, 1310, (90, 64, 46), r=10)
        c.rect(110, 70, 970, 140, (60, 80, 110), r=12)
        c.text(540, 105, "شركة المستقبل للمقاولات", fnt_name="Cairo", size=34, fill=(255, 255, 255))
    return layer(W, H, draw)


def s_office(t, at):
    fr = office_bg().copy()
    clock(fr, 540, 330, 120, 9 * 60 + 7, frame=(60, 60, 70), sec=at % 60)
    put(fr, "m", 330, 880, "neutral" if at < T["L05"] else "sad", at, scale=0.85, look=0.6)
    run = ease(t / 0.7)
    put(fr, "Y", 1300 - 450 * run, 980, "shock" if at < T["L05"] else "sad", at, scale=0.85, look=-0.7)
    paste(fr, text_layer("أول يوم شغل", 54, "Cairo", (40, 44, 60), False), W / 2, 505, ease(t / 0.3) * (1 - ease((t - 1.6) / 0.4)))
    return fr


@lru_cache(None)
def kitchen_bg():
    def draw(c):
        c.rect(0, 0, W, H, (60, 66, 70))
        for y in range(700, 1300, 80):
            for x in range(0, W, 80):
                c.rect(x + 3, y + 3, x + 77, y + 77, (80, 90, 92), r=6)
        c.rect(0, 1240, W, H, (90, 70, 60))
        c.rect(0, 1180, W, 1260, (150, 140, 130), r=8)
        c.rect(640, 940, 820, 1180, (200, 196, 186), r=10)                           # kettle corner
    return layer(W, H, draw)


@lru_cache(None)
def envelope(k=1.0):
    def draw(c):
        c.rect(0, 0, 300 * k, 200 * k, RED, r=10 * k)
        c.poly([(0, 0), (150 * k, 110 * k), (300 * k, 0)], (200, 30, 50))
        c.text(150 * k, 150 * k, "يوسف", fnt_name="Cairo", size=int(36 * k), fill=(255, 240, 220))
    return layer(int(300 * k), int(200 * k), draw)


def s_night(t, at):
    fr = kitchen_bg().copy()
    lift = ease((t - 0.4) / 0.8)
    cy = 480 + 360 * lift
    if lift > 0.3:                                                                     # taped behind it all along
        paste(fr, envelope(0.8), 540, 480 + 10 * math.sin(at * 3), ease((lift - 0.3) / 0.4))
    clock(fr, 540, cy, 160, 23 * 60 + 40, frame=(100, 80, 60))
    put(fr, "y", 860, 1200, "shock" if lift > 0.6 else "sad", at, scale=0.8, look=-0.6)
    tint(fr, (10, 8, 30), 0.25)
    paste(fr, text_layer("بالليل… بيغيّر حجر ساعة المطبخ", 44, "Cairo", CREAM, False), W / 2, 200, ease(t / 0.4) * (1 - ease((t - 2.0) / 0.4)))
    return fr


@lru_cache(None)
def letter_paper():
    lines = ["يا يوسف…", "إنت زي أبوك،", "دايماً متأخر ٧ دقايق.", "فقدّمت الساعات…", "عشان عمرك ما تتأخر", "على حاجة… ولا على حد.", "", "ماما"]
    def draw(c):
        c.rect(0, 0, 760, 980, (250, 244, 226), r=12)
        for i in range(12):
            c.line([(50, 140 + i * 70), (710, 140 + i * 70)], (210, 200, 180), 2)
        for i, ln in enumerate(lines):
            if ln:
                c.text(380, 110 + i * 100, ln, fnt_name="Cairo", size=46 if ln != "ماما" else 54, fill=INK)
    return layer(760, 980, draw)


def flashback(at, p):
    """Sepia memory: her hand pushing the minute hand forward, :00 -> :07."""
    fb = Image.new("RGBA", (520, 520), (110, 90, 60, 255))
    clock(fb, 260, 280, 200, 7 * 60 + 7 * ease(p))
    arm(fb, (520, 520), (260 + 150 * math.sin(math.radians(42 * ease(p))), 280 - 150 * math.cos(math.radians(42 * ease(p)))),
        SHAWL, M_SKIN, 40)
    sep = fb.convert("L").convert("RGBA")
    sep = Image.blend(sep, Image.new("RGBA", sep.size, (200, 160, 110, 255)), 0.35)
    m = Image.new("L", sep.size, 0); ImageDraw.Draw(m).ellipse([10, 10, 510, 510], fill=255)
    sep.putalpha(m.filter(ImageFilter.GaussianBlur(14)))
    return sep


def s_letter(t, at):
    fr = Image.new("RGBA", (W, H), (36, 30, 40, 255))
    paste(fr, letter_paper(), 540, 930, ease(t / 0.4), scale=0.84 + 0.04 * ease(t / 2))
    paste(fr, envelope(0.6), 200, 300, 1.0)
    if at > T["L06"] + 1.0:
        p = (at - T["L06"] - 1.0) / 3.0
        paste(fr, flashback(at, min(1, p)), 800, 290, ease(p * 3) * (1 - ease((at - T["E06"] + 0.2) / 0.5)))
    return zoom(fr, 1.0 + 0.06 * ease(t / 6), 540, 900)


def s_cry(t, at):
    fr = flat_bg(True, True).copy()
    for (x, y, r) in CLOCKS:
        clock(fr, x, y, r, 23 * 60 + 50, frame=(80, 60, 40))
    paste(fr, shawl_chair(), 760, 1200)
    put(fr, "y", 480, 1000, "cry", at, look=0.2)
    tears(fr, at, 480, 1000, 1.5)
    paste(fr, letter_paper(), 470, 1420, 1.0, scale=0.3)
    jump = ease((t - 1.2) / 0.6)
    paste(fr, layer(240, 240, lambda c: (c.at(120, 230, 0.8), kahraman(c))), 900 - 230 * jump, 1300 - 120 * math.sin(math.pi * jump))
    tint(fr, (10, 8, 30), 0.15)
    return zoom(fr, 1.0 + 0.1 * ease(t / 3), 480, 1000)


def s_fwd(t, at):
    fr = flat_bg(False, True).copy()
    p = [ease((t - 0.2 - i * 0.6) / 0.5) for i in range(3)]
    for i, (x, y, r) in enumerate(CLOCKS):
        clock(fr, x, y, r, 7 * 60 + 7 * p[i], sec=at % 60)
    i = min(2, int(max(0, t - 0.2) / 0.6))
    x, y, r = CLOCKS[i]
    if t < 2.0:
        arm(fr, (x + 200, y + 520), (x + r * 0.3, y - r * 0.4), Y_SLEEVE, Y_SKIN, 36)
    put(fr, "Y", 540, 1060, "smile" if at > T["L08"] else "sad", at, scale=0.95)
    paste(fr, layer(240, 240, lambda c: (c.at(120, 230, 0.8), kahraman(c))), 760, 1240)
    paste(fr, text_layer("تاني يوم الصبح", 44, "Cairo", (60, 40, 40), False), W / 2, 200, ease(t / 0.4) * (1 - ease((t - 1.8) / 0.4)))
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
    clock(fr, 540, 520, 120, 7 * 60 + 7)
    paste(fr, text_layer("فيه ناس بتعيش", 96, color=NIGHT["text"]), W / 2, 760, ease(t / 0.4))
    paste(fr, text_layer("قدّامك بـ ٧ دقايق…", 96, color=NIGHT["text"]), W / 2, 890, ease((t - 0.4) / 0.4))
    paste(fr, text_layer("عشان إنت ماتتأخرش.", 56, "Cairo", CREAM, False), W / 2, 1060, ease((t - 1.1) / 0.4))
    paste(fr, text_layer("مين كان بيقدّملك الساعة؟ منشنه في الكومنتس", 38, "Cairo", NIGHT["star"], False), W / 2, 1180, ease((t - 1.8) / 0.4))
    paste(fr, text_layer("حكاية رقم ٠٥", 40, "Cairo", CREAM, False), W / 2, 1300, ease((t - 2.2) / 0.4))
    return fr


def s_tease(t, at):
    fr = Image.new("RGBA", (W, H), (20, 16, 34, 255))
    # two cupped hands raised in prayer (Dahshan, next episode)
    put(fr, "d", W / 2, 760, "neutral", at, mouth=0.0, alpha=ease(t / 0.5))
    paste(fr, layer(W, 260, lambda c: c.rect(80, 30, W - 80, 230, (12, 9, 22, 220), r=50)), W / 2, 1440, ease((t - 0.2) / 0.3))
    paste(fr, text_layer("الحكاية الجاية…", 50, "Cairo", CREAM, False), W / 2, 1390, ease((t - 0.2) / 0.3))
    paste(fr, text_layer("الدعوة", 120, h=220), W / 2, 1490, ease((t - 0.8) / 0.3), scale=0.9 + 0.1 * ease_back((t - 0.8) / 0.4))
    return fr


ROUTE = [("years", s_years), ("room", s_room), ("loss", s_loss), ("fix", s_fix), ("office", s_office),
         ("night", s_night), ("letter", s_letter), ("cry", s_cry), ("fwd", s_fwd), ("end", s_end), ("tease", s_tease)]
CUTS = ("room", "loss", "office", "night", "letter", "fwd", "end", "tease")


@lru_cache(None)
def handle_img():
    from style import font as _f
    def draw(c):
        c.d.text((200 * 4, 30 * 4), "@hara.8bit", font=_f("Cairo", 30 * 4), fill=(255, 255, 255), anchor="mm", direction="ltr")
    return layer(400, 60, draw)


def frame_at(t):
    if t < T["years"]:
        fr = s_cold(t)
    else:
        name, fn = None, None
        for nm, f in ROUTE:
            if t >= T[nm]:
                name, fn = nm, f
        fr = fn(t - T[name], t)
    K.captions(fr, t, y=1540)
    if T["room"] <= t < T["end"]:
        paste(fr, handle_img(), 140, 70, 0.45)
    for nm in CUTS:
        c = T[nm]
        if c - 0.3 <= t < c + 0.3:
            door_wipe(fr, (t - (c - 0.3)) / 0.6)
    if T["years"] - 0.2 <= t < T["years"] + 0.15:
        a = 1 - abs(t - T["years"]) / 0.2
        fr.alpha_composite(Image.new("RGBA", (W, H), (255, 245, 225, int(255 * max(0, a)))))
    return fr


def soundtrack(path):
    SR = music.SR
    n = int(DUR * SR)
    tr = np.zeros(n); lead = np.zeros(n)
    rng = np.random.default_rng(5)

    def tick(at, g=0.25):
        k = np.arange(int(0.03 * SR)) / SR
        music.add(tr, music.hp(rng.normal(0, 1, len(k)), 2500) * np.exp(-k * 160) * g, at)

    # the clock ticks through the whole home, stops in the mourning silence, comes back at the end
    for s in np.arange(0.2, T["loss"], 1.0):
        tick(s, 0.18)
    for s in np.arange(T["fix"] + 0.3, T["fix"] + 3.0, 0.15):                         # hands turned back
        tick(s, 0.12)
    for s in np.arange(T["fwd"] + 0.2, T["fwd"] + 2.0, 0.12):                         # turned forward again
        tick(s, 0.12)
    for s in np.arange(T["fwd"] + 2.0, T["tease"], 1.0):
        tick(s, 0.16)
    K.sad_pad(tr, ["D2", "A2"], 0, T["years"], 0.08)
    K.play_seq(lead, [("A4", 1), ("D5", 3)], T["L01"] + 0.2, 0.5, 0.2, voice=lambda x: music.musicbox(x, 0.6))
    K.play_seq(lead, [("D5", 1), ("E5", 1), ("F#5", 1), ("A5", 1), ("F#5", 1), ("E5", 1), ("D5", 2)] * 2,
               T["years"] + 0.1, 0.2, 0.2, voice=lambda x: music.musicbox(x, 0.5))
    music.groove(tr, T["room"], T["loss"] - 0.2, full=False)
    music.play_hook(lead, T["room"] + 0.2, lambda nm, d: music.musicbox(nm, d), 0.18, bars=[0, 1, 2, 3])
    K.sad_pad(tr, ["D2", "A2", "F3"], T["loss"], T["office"], 0.1)
    K.play_seq(lead, [("D4", 2), ("C4", 2), ("A3", 4)], T["loss"] + 0.4, 0.5, 0.28)
    # office: AC hum, a soft "oh no" piano
    music.add(tr, music.lp(rng.normal(0, 1, int((T["night"] - T["office"]) * SR)), 200) * 0.05, T["office"])
    K.play_seq(lead, [("F4", 1), ("E4", 1), ("D4", 3)], T["L05"] + 0.2, 0.4, 0.25)
    # night: fridge hum, then the theme while she "reads" her letter
    music.add(tr, music.lp(rng.normal(0, 1, int((T["letter"] - T["night"]) * SR)), 150) * 0.06, T["night"])
    theme = [(("D3", "A3"), 0), ("D5", 1), ("E5", 1), ("F5", 2), ("G5", 1), ("F5", 1), ("E5", 2),
             (("Bb2", "F3"), 0), ("D5", 1), ("C5", 1), ("Bb4", 2), ("A4", 4),
             (("G2", "D3"), 0), ("G4", 1), ("A4", 1), ("Bb4", 2), ("A4", 1), ("G4", 1), ("E4", 2),
             (("A2", "E3"), 0), ("D4", 6)]
    K.play_seq(lead, theme, T["letter"] + 0.4, (T["fwd"] - T["letter"] - 0.6) / 31.0, 0.3)
    K.sad_pad(tr, ["D3", "F3", "A3"], T["letter"], T["fwd"], 0.1, 1100)
    # morning: warm resolve to major
    K.sad_pad(tr, ["D3", "F#3", "A3", "D4"], T["fwd"], T["tease"], 0.11, 1500)
    music.play_hook(lead, T["fwd"] + 0.3, music.lead, 0.22, bars=[0, 1, 2, 3], stretch=0.9)
    K.sad_pad(tr, ["D2", "A2"], T["tease"], DUR, 0.08)
    mix = music.hp(tr + music.echo(lead, delay=0.42, fb=0.32, mix=0.38), 38)
    music.write(path, K.mix_voices(mix, n, rng))


def cover():
    """No spoilers: the three clocks, the photo, Youssef looking up at them."""
    fr = s_room(3.0, T["L03"] + 1.0)
    grad = Image.new("L", (1, H)); grad.putdata([int(235 * max(0, 1 - (y - 160) / 300)) if y > 160 else 235 for y in range(H)])
    dark = Image.new("RGBA", (W, H), (10, 8, 24, 255)); dark.putalpha(grad.resize((W, H)))
    fr.alpha_composite(dark)
    paste(fr, text_layer("٧ دقايق", 160, h=320), W / 2, 200)
    tile = Image.open("/home/user/zeusstudio/hara8bit-logo/C-kahraman-8x8.png").convert("RGBA").resize((150, 150), Image.NEAREST)
    paste(fr, tile, 900, 1430)
    paste(fr, text_layer("حكاية رقم ٠٥", 48, "Cairo", CREAM, False, w=360, h=100), 900, 1570)
    out = OUT / "ep05_cover.png"
    fr.convert("RGB").save(out)
    return out


def render(preview=None):
    if preview:
        for tt in preview:
            frame_at(tt).convert("RGB").save(OUT / f"e5_{tt:05.2f}.png")
        return
    wav = OUT / "ep05_audio.wav"
    soundtrack(wav)
    out = OUT / "ep05_sab3_da2ayeq.mp4"
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-", "-i", str(wav), "-c:v", "libx264", "-preset", "medium", "-crf", "18",
           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-af", "loudnorm=I=-14:TP=-1.5",
           "-shortest", "-movflags", "+faststart", str(out)]
    if not all(K.has_vo(k) for k in TXT):
        out = out.with_name(out.stem + "_animatic.mp4"); cmd[-1] = str(out)
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in range(int(DUR * FPS)):
        proc.stdin.write(frame_at(f / FPS).convert("RGB").tobytes())
    proc.stdin.close(); proc.wait()
    wav.unlink(missing_ok=True)
    return out


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "preview":
        render([2.9, T["years"] + 1.5, T["L02"] + 1, T["L03"] + 1, T["loss"] + 1.5, T["fix"] + 2.0, T["fix"] + 3.3,
                T["L04"] + 1, T["L05"] + 0.5, T["night"] + 1.6, T["L06"] + 2, T["L06"] + 4, T["L07"] + 1,
                T["fwd"] + 0.8, T["L08"] + 0.5, T["end"] + 2.5, T["tease"] + 1.5])
        print("DUR", DUR)
    else:
        print(cover())
        print(render())
