"""Episode 03 — «دفتر نوّارة».

Nawara sells tissues at the traffic light. Youssef buys without looking up from his phone.
Next day she's gone; her red notebook lies on the curb. It isn't accounts: it logs how sad
every customer looked, and who got a free extra pack. Last page: «نوّارة… محدش سألها».
Wanas: she hasn't come for her grandma's pills in two days. Youssef finds her feverish on a
roof room: «إنتي كويسة؟» / «أول مرة حد يسألني». Surprise: Barai at the door with a heater
«بالصدفة». Youssef writes the last line: «نوّارة… سألنا عليكي».

Red = the notebook only (the traffic light stays amber). Kahraman sits by the saddest person.
The creator's eye is a neon sign on the building across the street.

Run: python3 page5/tools/ep3.py [preview]  -> page5/out/ep03_daftar_nawara.mp4 (+ cover)
"""
import math
import subprocess
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from style import NIGHT, ROOT
from characters import kahraman
from trailer import layer, text_layer, paste, ease, ease_back, door_wipe, LOGO_IMG
import trailer2 as t2
import music
import epkit as K
from epkit import put, full_body, tint, tears, zoom, rain, W, H, FPS, CREAM
from ep1 import arm, cat_small, TEE, Y_SKIN

OUT = ROOT / "out"
K.VO_DIR = ROOT / "assets/vo/ep03"
RED = NIGHT["accent"]
B_SUIT, B_SKIN = (110, 62, 150), (200, 142, 104)
N_DRESS, N_SKIN = (60, 96, 150), (196, 136, 96)

TXT = {
    "01": "نوّارة… محدش سألها.",
    "02": "مناديل يا أستاذ… مناديل يا أبلة.",
    "03": "المناديل بخمسة… والنصيحة ببلاش…\nبس محدش بياخدها.",
    "04": "خليهم… خليهم.",
    "05": "الست اللي في العربية الفضة… كانت بتعيط.\nاديتها كيس زيادة.",
    "06": "الأستاذ يوسف… اشترى من غير ما يبص لي.\nأكيد زعلان. اديته كيس زيادة.",
    "07": "عم برعي… عمره ما اشترى.\nبس بيبص عليّا من الشباك… لحد ما أروّح.",
    "08": "نوّارة… محدش سألها.",
    "09": "بتعدّي عليّا كل يوم تاخد برشام لستّها…\nالنهاردة ماعدّتش… ولا امبارح.",
    "10": "إنتي كويسة يا نوّارة؟",
    "11": "أول مرة… حد يسألني.",
    "12": "ما تبصّوليش كده… أنا كنت معدّي بس.\nومعايا دفاية… بالصدفة.",
    "13": "نوّارة… سألنا عليكي.",
}
WHO = {"01": "y", "02": "n", "03": "n", "04": "y", "05": "n", "06": "n", "07": "n", "08": "n",
       "09": "w", "10": "y", "11": "n", "12": "b", "13": "y"}
K.TEXTS.update({k: v.replace("\n", " ") for k, v in TXT.items()})
D = {k: K.vo_len(k) for k in TXT}

# ---- timeline -------------------------------------------------------------------------------------
T = {}
T["L01"] = 0.5;                 T["E01"] = T["L01"] + D["01"]
T["hook"] = max(3.4, T["E01"] + 0.8)
T["light"] = T["hook"] + 1.3
T["L02"] = T["light"] + 0.9;    T["E02"] = T["L02"] + D["02"]
T["L03"] = T["E02"] + 0.4;      T["E03"] = T["L03"] + D["03"]
T["buy"] = T["E03"] + 0.5
T["L04"] = T["buy"] + 1.0;      T["E04"] = T["L04"] + D["04"]
T["slip"] = T["E04"] + 0.3
T["gone"] = T["slip"] + 1.9
T["read"] = T["gone"] + 3.2
T["L05"] = T["read"] + 0.9;     T["E05"] = T["L05"] + D["05"]
T["p2"] = T["E05"] + 0.35
T["L06"] = T["p2"] + 0.45;      T["E06"] = T["L06"] + D["06"]
T["p3"] = T["E06"] + 0.35
T["L07"] = T["p3"] + 0.45;      T["E07"] = T["L07"] + D["07"]
T["p4"] = T["E07"] + 0.45
T["L08"] = T["p4"] + 1.1;       T["E08"] = T["L08"] + D["08"]
T["wanas"] = T["E08"] + 0.9
T["L09"] = T["wanas"] + 0.6;    T["E09"] = T["L09"] + D["09"]
T["roof"] = T["E09"] + 0.5
T["L10"] = T["roof"] + 2.0;     T["E10"] = T["L10"] + D["10"]
T["L11"] = T["E10"] + 0.9;      T["E11"] = T["L11"] + D["11"]
T["barai"] = T["E11"] + 1.0
T["L12"] = T["barai"] + 1.0;    T["E12"] = T["L12"] + D["12"]
T["write"] = T["E12"] + 0.6
T["L13"] = T["write"] + 1.1;    T["E13"] = T["L13"] + D["13"]
T["end"] = T["E13"] + 1.2
T["tease"] = T["end"] + 3.4
T["logo"] = T["tease"] + 2.6
DUR = round(T["logo"] + 2.4, 2)

K.LINES = [(T[f"L{k}"], T[f"E{k}"], WHO[k], TXT[k], k, T[f"L{k}"]) for k in TXT]
K.SPEAKER = {"y": ("يوسف", (255, 214, 102)), "n": ("نوّارة", (255, 190, 90)), "w": ("وَنَس", (120, 240, 200)),
             "b": ("برعي", (214, 180, 255))}


# ---- props & sets ----------------------------------------------------------------------------------
def notebook(c, x, y, k=1.0, open_=False):
    if not open_:
        c.rect(x - 90 * k, y - 120 * k, x + 90 * k, y + 120 * k, RED, r=10 * k)
        c.rect(x - 90 * k, y - 120 * k, x - 66 * k, y + 120 * k, (170, 20, 40), r=8 * k)
        c.rect(x - 40 * k, y - 60 * k, x + 70 * k, y - 20 * k, (250, 230, 200), r=5 * k)
        c.text(x + 15 * k, y - 40 * k, "نوّارة", fnt_name="Cairo", size=int(22 * k), fill=(150, 30, 40))
        c.circle(x + 50 * k, y + 70 * k, 14 * k, (255, 170, 0))           # an amber ribbon sticker


@lru_cache(None)
def notebook_img(k=1.0):
    return layer(int(200 * k) + 20, int(260 * k) + 20, lambda c: notebook(c, 100 * k + 10, 130 * k + 10, k))


def tissue(c, x, y, k=1.0):
    c.rect(x - 34 * k, y - 22 * k, x + 34 * k, y + 22 * k, (236, 240, 250), r=8 * k)
    c.rect(x - 34 * k, y - 6 * k, x + 34 * k, y + 6 * k, (120, 190, 230), r=3 * k)


@lru_cache(None)
def tissue_img(k=1.0):
    return layer(int(80 * k), int(56 * k), lambda c: tissue(c, 40 * k, 28 * k, k))


@lru_cache(None)
def traffic_light():
    def draw(c):
        c.rect(70, 0, 92, 1300, (70, 70, 84))
        c.rect(26, 40, 136, 340, (28, 28, 36), r=22)
        for i in range(3):
            c.circle(81, 95 + i * 95, 36, (50, 46, 52))
        c.circle(81, 190, 36, (255, 170, 0))                                 # amber, always
        c.circle(81, 190, 70, (255, 170, 0, 40))
    return layer(170, 1300, draw)


@lru_cache(None)
def street_bg(night=False):
    sky = (26, 22, 52) if night else (150, 200, 230)
    bld = [(60, 52, 90), (74, 60, 96), (52, 46, 84)] if night else [(214, 170, 120), (230, 196, 150), (196, 150, 110)]
    def draw(c):
        c.rect(0, 0, W, H, sky)
        if night:
            c.circle(880, 220, 60, NIGHT["moon"]); c.circle(906, 202, 56, sky)
        xs = [(-20, 380, 260), (360, 760, 380), (740, 1100, 300)]
        for i, (a, b, top) in enumerate(xs):
            c.rect(a, top, b, 1240, bld[i])
            for yy in range(top + 60, 1180, 130):
                for xx in range(a + 40, b - 60, 110):
                    lit = night and (xx * 7 + yy) % 5 < 2
                    c.arch(xx + 30, yy + 80, 30, (255, 214, 120) if lit else ((34, 30, 60) if night else (120, 90, 70)), top=yy)
        c.rect(360, 300, 760, 360, (30, 40, 60) if night else (60, 70, 90))
        c.text(560, 330, "عمارة البركة", fnt_name="Cairo", size=30, fill=(255, 214, 102))
        c.rect(0, 1240, W, 1330, (150, 146, 140) if not night else (70, 66, 80))      # sidewalk
        c.rect(0, 1320, W, 1340, (110, 106, 100) if not night else (50, 48, 60))       # curb
        c.rect(0, 1340, W, H, (60, 60, 68) if not night else (30, 30, 40))             # road
        for i in range(8):                                                             # zebra
            c.rect(60 + i * 130, 1420, 140 + i * 130, 1520, (230, 230, 230) if not night else (110, 110, 120))
        c.rect(0, 1700, W, 1712, (240, 200, 60) if not night else (120, 100, 40))
    img = layer(W, H, draw)
    eye = t2.creator_eye(wink=False)
    eye = eye.resize((int(eye.width * 0.38), int(eye.height * 0.38)))
    img.alpha_composite(eye, (840, 460))                                               # the hidden neon eye
    return img


def car(c, x, y, k=1.0, body=(190, 196, 206), window=(120, 150, 180)):
    c.rect(x - 230 * k, y - 70 * k, x + 230 * k, y + 30 * k, body, r=30 * k)
    c.poly([(x - 140 * k, y - 70 * k), (x - 90 * k, y - 150 * k), (x + 100 * k, y - 150 * k), (x + 160 * k, y - 70 * k)], body)
    c.poly([(x - 120 * k, y - 76 * k), (x - 80 * k, y - 138 * k), (x + 6 * k, y - 138 * k), (x + 6 * k, y - 76 * k)], window)
    c.poly([(x + 18 * k, y - 76 * k), (x + 18 * k, y - 138 * k), (x + 94 * k, y - 138 * k), (x + 142 * k, y - 76 * k)], window)
    for s in (-1, 1):
        c.circle(x + s * 140 * k, y + 30 * k, 46 * k, (30, 30, 34)); c.circle(x + s * 140 * k, y + 30 * k, 20 * k, (160, 160, 170))
    c.rect(x + 210 * k, y - 50 * k, x + 232 * k, y - 26 * k, (255, 230, 150), r=6 * k)


@lru_cache(None)
def car_img(kind=0):
    cols = [((190, 196, 206), (120, 150, 180)), ((60, 90, 150), (130, 160, 190)), ((240, 236, 220), (110, 140, 170))]
    b, w = cols[kind % 3]
    return layer(520, 260, lambda c: car(c, 260, 170, 1.0, b, w))


def s_cold(t):
    fr = street_bg(True).copy()
    paste(fr, traffic_light(), 920, 1000)
    put(fr, "y", 520, 980, "sad", t, look=0.2)
    paste(fr, notebook_img(1.1), 520, 1400)
    arm(fr, (390, 1260), (460, 1390), TEE, Y_SKIN, 32)
    arm(fr, (650, 1260), (580, 1390), TEE, Y_SKIN, 32)
    rain(fr, t, 170)
    tint(fr, (20, 24, 60), 0.18)
    return zoom(fr, 1.0 + 0.05 * ease(t / 3.5), W / 2, 1100)


def s_hook(t, at):
    fr = Image.new("RGBA", (W, H), (8, 6, 14, 255))
    paste(fr, text_layer("قبلها بيومين…", 96, color=CREAM, shadow=False), W / 2, 900, ease(t / 0.35))
    return fr


def s_light(t, at):
    fr = street_bg(False).copy()
    paste(fr, traffic_light(), 950, 1000)
    for i, (sp, off, y) in enumerate(((260, 0, 1560), (190, 1.4, 1640))):            # cars waiting / creeping
        x = (off * 400 + 1400 - (t * sp)) % 1900 - 300
        paste(fr, car_img(i + 1), x, y)
    nx = 640 + 260 * math.sin(t * 0.6)
    ph = int(t * 8) % 8
    sp = full_body("n", "smile" if at > T["L03"] - 0.2 else "neutral", 1.25, "stand", ph)
    paste(fr, sp, nx, 1690 - sp.height / 2 + 60)
    paste(fr, tissue_img(1.4), nx + 110, 1490)
    paste(fr, car_img(0), 300, 1700)                                                  # the silver car (foreground)
    paste(fr, text_layer("إشارة شارع البركة • الضهر", 38, "Cairo", (40, 30, 30), False), W / 2, 200,
          ease(t / 0.4) * (1 - ease((t - 2.2) / 0.4)))
    return fr


def s_buy(t, at):
    fr = street_bg(False).copy()
    paste(fr, traffic_light(), 950, 1000)
    put(fr, "y", 360, 930, "sad", at, look=-0.6)
    # phone in hand, eyes on it
    ph = layer(90, 170, lambda c: (c.rect(0, 0, 90, 170, (20, 18, 26), r=14), c.rect(6, 12, 84, 158, (120, 170, 230), r=8)))
    paste(fr, ph, 300, 1250)
    arm(fr, (270, 1220), (300, 1270), TEE, Y_SKIN, 32)
    put(fr, "n", 780, 1060, "neutral" if at < T["slip"] else "sad", at, scale=0.95, look=1.0)
    p = ease((at - T["L04"] + 0.2) / 0.5)
    tx = 680 - 220 * p
    paste(fr, tissue_img(1.3), tx, 1320)
    arm(fr, (700, 1320), (tx + 30, 1330), N_DRESS, N_SKIN, 26)
    arm(fr, (450, 1240), (tx - 30, 1330), TEE, Y_SKIN, 30)
    if at >= T["slip"]:                                                               # close-up: the extra pack
        q = (at - T["slip"]) / 1.6
        ov = Image.new("RGBA", (W, H), (14, 11, 28, int(235 * ease(q / 0.15)))); fr.alpha_composite(ov)
        bag = layer(520, 420, lambda c: (c.rect(20, 80, 500, 410, (80, 60, 46), r=30), c.rect(20, 80, 500, 150, (96, 72, 56), r=30)))
        paste(fr, bag, 540, 1100, ease(q / 0.15))
        y0 = 700 + 380 * ease((q - 0.2) / 0.5)
        paste(fr, tissue_img(2.2), 540, y0, ease(q / 0.2))
        arm(fr, (900, 650), (600, y0 - 20), N_DRESS, N_SKIN, 34)
        paste(fr, text_layer("كيس زيادة… من غير ما يشوف", 50, "Cairo", CREAM, False), W / 2, 1500, ease((q - 0.5) / 0.2))
    return fr


def s_gone(t, at, clean=False):
    fr = street_bg(False).copy()
    paste(fr, traffic_light(), 950, 1000)
    x = (1600 - t * 300) % 1900 - 300
    paste(fr, car_img(2), x, 1600)
    paste(fr, notebook_img(0.9), 600, 1290)                                          # on the curb, alone
    paste(fr, layer(240, 240, lambda c: (c.at(120, 230, 0.9), kahraman(c, blink=1.0 if int(at * 3) % 7 == 0 else 0.0))), 760, 1210)
    if not clean:
        paste(fr, text_layer("تاني يوم…", 90, color=CREAM, shadow=False), W / 2, 330, ease(t / 0.3) * (1 - ease((t - 2.4) / 0.3)))
    if t > 2.3:                                                                       # Youssef's hand reaches for it
        p = ease((t - 2.3) / 0.8)
        arm(fr, (300, 1000), (520 + 60 * p, 1240 + 30 * p), TEE, Y_SKIN, 34)
    return zoom(fr, 1.0 + 0.25 * ease((t - 2.5) / 0.7), 600, 1250)


# ---- the notebook pages --------------------------------------------------------------------------
PAGES = [
    ("٣ مارس", "الست اللي في العربية الفضة", "كانت بتعيط", "+ كيس زيادة", "car"),
    ("٤ مارس", "الأستاذ يوسف", "اشترى من غير ما يبص لي", "+ كيس زيادة", "phone"),
    ("٤ مارس", "عم برعي", "بيبص عليّا من الشباك", "لحد ما أروّح", "window"),
    ("", "نوّارة", "محدش سألها", "", "tear"),
]


def doodle(c, kind, x, y):
    ink = (60, 70, 120)
    if kind == "car":
        c.rect(x - 90, y - 20, x + 90, y + 30, None, r=14, outline=ink, width=4)
        c.line([(x - 50, y - 20), (x - 30, y - 60), (x + 40, y - 60), (x + 60, y - 20)], ink, 4)
        c.circle(x - 50, y + 34, 16, ink); c.circle(x + 50, y + 34, 16, ink)
        c.ellipse(x - 6, y - 50, x + 6, y - 30, (120, 180, 240))
    elif kind == "phone":
        c.rect(x - 30, y - 60, x + 30, y + 60, None, r=10, outline=ink, width=4)
        c.circle(x - 80, y - 40, 34, None) if False else c.arc(x - 120, y - 80, x - 40, y, 0, 360, ink, 4)
        c.arc(x - 104, y - 50, x - 56, y - 20, 200, 340, ink, 3)                    # sad face
    elif kind == "window":
        c.arch(x, y + 60, 60, None, top=y - 60) if False else c.rect(x - 60, y - 60, x + 60, y + 60, None, outline=ink, width=4)
        c.line([(x, y - 60), (x, y + 60)], ink, 3)
        for s in (-1, 1):
            c.circle(x + s * 25, y - 10, 9, ink)
        c.text(x + 120, y, "♡", fnt_name="Cairo", size=50, fill=(200, 80, 120))
    elif kind == "tear":
        c.ellipse(x - 26, y - 20, x + 26, y + 40, (150, 200, 240, 160))


@lru_cache(None)
def page_img(i, k):
    """k = how many lines are written (0..3)."""
    date, a, b, c_, kind = PAGES[i]
    def draw(c):
        c.rect(0, 0, W, H, (70, 50, 40))
        c.rect(60, 260, 1020, 1560, RED, r=26)
        c.rect(90, 290, 990, 1530, (252, 246, 228), r=10)
        for y in range(380, 1500, 70):
            c.line([(120, y), (960, y)], (190, 200, 230), 2)
        c.line([(880, 300), (880, 1520)], (230, 150, 150), 3)
        if date:
            c.text(820, 350, date, fnt_name="Cairo", size=34, fill=(90, 90, 120), anchor="rm")
        big = i == 3
        rows = [(a, 54 if not big else 110, 560 if not big else 760), (b, 50 if not big else 96, 680 if not big else 920),
                (c_, 46, 800)]
        for j, (txt, sz, y) in enumerate(rows):
            if j < k and txt:
                col = (40, 44, 90) if not (j == 2 and "+" in txt) else (40, 130, 90)
                c.text(540, y, txt, fnt_name="Cairo", size=sz, fill=col)
        if k >= 2:
            doodle(c, kind, 540, 1100 if not big else 1080)
    return layer(W, H, draw)


def s_read(t, at):
    marks = [T["read"], T["p2"], T["p3"], T["p4"]]
    i = max(j for j, m in enumerate(marks) if at >= m)
    starts = [T["L05"], T["L06"], T["L07"], T["L08"]]
    ends = [T["E05"], T["E06"], T["E07"], T["E08"]]
    s0, e0 = starts[i], ends[i]
    k = 0 if at < s0 - 0.2 else (3 if at > e0 - 0.3 else 1 + int(2 * (at - s0) / max(0.1, e0 - s0)))
    fr = page_img(i, k).copy()
    tp = at - marks[i]
    if tp < 0.35:                                                                     # page turn
        w = int(900 * (1 - ease(tp / 0.35)))
        if w > 4:
            fr.alpha_composite(Image.new("RGBA", (w, 1240), (240, 232, 210, 255)), (90, 290))
    if i == 3:
        z = 1 + 0.18 * ease((at - T["L08"] + 0.4) / 2.5)
        fr = zoom(fr, z, 540, 860)
        if at > T["L08"]:
            tint(fr, (10, 8, 24), 0.12 * ease((at - T["L08"]) / 1.0))
    return fr


@lru_cache(None)
def pharmacy_bg():
    def draw(c):
        c.rect(0, 0, W, H, (230, 236, 232))
        c.rect(0, 0, W, 200, (24, 60, 50))
        c.text(540, 100, "صيدلية بكرة أحسن", size=64, fill=(120, 240, 200))
        for row in range(4):
            c.rect(60, 300 + row * 200, 1020, 316 + row * 200, (180, 170, 160))
            for j in range(9):
                cols = [(240, 200, 120), (140, 200, 230), (250, 250, 250), (200, 150, 200)]
                c.rect(80 + j * 104, 220 + row * 200, 160 + j * 104, 300 + row * 200, cols[(j + row) % 4], r=8)
        c.rect(0, 1200, W, H, (170, 150, 130))
        c.rect(0, 1200, W, 1240, (200, 180, 160))
    return layer(W, H, draw)


def s_wanas(t, at):
    fr = pharmacy_bg().copy()
    put(fr, "w", 540, 920, "sad", at, look=0.4)
    put(fr, "y", 900, 1080, "shock", at, scale=0.85, look=-1.0)
    pills = layer(220, 120, lambda c: (c.rect(0, 0, 220, 120, (240, 240, 245), r=14), [c.circle(40 + j * 46, 60, 16, (255, 170, 0)) for j in range(4)]))
    paste(fr, pills, 420, 1310)
    paste(fr, text_layer("جدّتها كانت سخنة… وهي كمان؟", 40, "Cairo", (40, 60, 60), False), W / 2, 280, ease((t - 0.3) / 0.3) * (1 - ease((t - 3) / 0.3)))
    return fr


@lru_cache(None)
def roof_bg():
    def draw(c):
        c.rect(0, 0, W, H, (20, 18, 44))
        c.circle(200, 240, 60, NIGHT["moon"]); c.circle(226, 222, 56, (20, 18, 44))
        for i in range(30):
            c.circle((i * 173) % W, (i * 97) % 700 + 40, 3, (255, 240, 200))
        c.rect(700, 360, 960, 640, (60, 64, 90), r=30)                                # water tank
        c.ellipse(700, 330, 960, 400, (80, 84, 110))
        c.circle(160, 620, 70, (150, 150, 170)); c.circle(160, 620, 50, (110, 110, 130))   # satellite dish
        c.rect(0, 760, W, H, (52, 40, 50))                                             # the roof room
        c.rect(0, 760, W, 800, (70, 54, 64))
        c.rect(380, 900, 700, 1180, (40, 46, 80), r=14)                                # small window, night
        c.line([(540, 900), (540, 1180)], (80, 70, 90), 6)
        c.rect(0, 1360, W, H, (90, 66, 56))                                            # floor
        c.rect(60, 1400, 1020, 1560, (150, 110, 90), r=30)                             # thin mattress
    return layer(W, H, draw)


@lru_cache(None)
def blanket():
    return layer(760, 360, lambda c: (c.rect(0, 40, 760, 360, (90, 120, 160), r=60),
                                       [c.rect(60 + j * 140, 40, 120 + j * 140, 360, (110, 140, 180)) for j in range(5)]))


def s_roof(t, at):
    fr = roof_bg().copy()
    # Nawara lying back against the wall, feverish, under the blanket
    put(fr, "n", 470, 1150, "cry" if at > T["L11"] else "sad", at, scale=1.0, look=0.8)
    paste(fr, blanket(), 470, 1500)
    paste(fr, layer(240, 240, lambda c: (c.at(120, 230, 0.8), kahraman(c))), 220, 1440)   # Kahraman next to her
    if at > T["L11"]:
        tears(fr, at, 470, 1130, 1.2)
    # Youssef kneels in from the right
    p = ease(t / 1.4)
    put(fr, "y", 1340 - 450 * p, 1060, "sad" if at < T["L11"] else "cry", at, look=-0.8)
    if t > 1.4:
        arm(fr, (790, 1330), (530, 1050), TEE, Y_SKIN, 30)                              # hand on her forehead
    heat = 0.12 + 0.06 * math.sin(at * 3)
    tint(fr, (255, 120, 60), heat * 0.4)
    return fr


@lru_cache(None)
def heater():
    def draw(c):
        c.rect(0, 0, 160, 220, (200, 200, 200), r=16)
        for j in range(3):
            c.rect(20, 30 + j * 60, 140, 70 + j * 60, (255, 140, 40), r=8)
        c.rect(40, 220, 120, 236, (90, 90, 90), r=4)
    return layer(160, 240, draw)


def s_barai(t, at):
    """Reverse shot: the roof door bangs open, Barai stands in the light; Youssef turns, in front."""
    fr = roof_bg().copy()
    fr.alpha_composite(layer(W, H, lambda c: c.arch(540, 1380, 230, (255, 214, 140), top=640)))
    sp = full_body("b", "angry" if at < T["L12"] + 1.6 else "sad", 0.95)
    bx = 540
    paste(fr, sp, bx, 1380 - sp.height / 2 + 40, ease(t / 0.25))
    paste(fr, heater(), bx - 150, 1270)
    bag = layer(120, 160, lambda c: (c.rect(0, 30, 120, 160, (245, 245, 240, 230), r=14),
                                      c.rect(30, 0, 90, 40, None, r=10, outline=(245, 245, 240), width=6)))
    paste(fr, bag, bx + 150, 1250)
    paste(fr, layer(240, 240, lambda c: (c.at(120, 230, 0.8), kahraman(c))), 760, 1470)
    put(fr, "y", 180, 1330, "shock", at, scale=0.85, look=1.0)
    put(fr, "n", 930, 1400, "shock", at, scale=0.75, look=-1.0)
    return zoom(fr, 1.0 + 0.10 * ease((t - 0.6) / 1.5), 540, 1150)


@lru_cache(None)
def last_page(k):
    def draw(c):
        c.rect(0, 0, W, H, (70, 50, 40))
        c.rect(60, 260, 1020, 1560, RED, r=26)
        c.rect(90, 290, 990, 1530, (252, 246, 228), r=10)
        for y in range(380, 1500, 70):
            c.line([(120, y), (960, y)], (190, 200, 230), 2)
        c.text(540, 620, "نوّارة", fnt_name="Cairo", size=96, fill=(40, 44, 90))
        c.text(540, 780, "محدش سألها", fnt_name="Cairo", size=80, fill=(40, 44, 90))
        c.ellipse(500, 860, 560, 940, (150, 200, 240, 150))
        if k:
            c.line([(330, 780), (750, 780)], (40, 130, 90), 8)                         # crossed out
            c.text(540, 1060, "سألنا عليكي", fnt_name="Cairo", size=88, fill=(40, 130, 90))
            c.text(540, 1200, "يوسف + عم برعي + كهرمان", fnt_name="Cairo", size=40, fill=(90, 90, 120))
    return layer(W, H, draw)


def s_write(t, at):
    k = 1 if at > T["L13"] + 0.4 else 0
    fr = last_page(k).copy()
    if not k:
        pen_x = 700 - 300 * ease((t - 0.2) / 0.8)
        ImageDraw.Draw(fr).line([(pen_x, 1000), (pen_x + 60, 940)], fill=(30, 30, 40), width=10)
        arm(fr, (1000, 1300), (pen_x + 70, 1000), TEE, Y_SKIN, 40)
    paste(fr, layer(240, 240, lambda c: (c.at(120, 230, 0.9), kahraman(c))), 880, 1500, ease((t - 1) / 0.4))
    return zoom(fr, 1.0 + 0.06 * ease(t / 4), 540, 900)


@lru_cache(None)
def end_bg():
    def draw(c):
        c.rect(0, 0, W, H, NIGHT["sky"])
        c.arch(540, 1500, 430, NIGHT["sky2"], top=420)
        c.circle(900, 190, 60, NIGHT["moon"]); c.circle(926, 172, 56, NIGHT["sky"])
    return layer(W, H, draw)


def s_end(t, at):
    fr = end_bg().copy()
    paste(fr, text_layer("اسأل على اللي", 90, color=NIGHT["text"]), W / 2, 740, ease(t / 0.4))
    paste(fr, text_layer("بيبيعلك مناديل في الإشارة…", 70, color=NIGHT["text"]), W / 2, 860, ease((t - 0.4) / 0.4))
    paste(fr, text_layer("يمكن محدش سأله النهاردة.", 54, "Cairo", CREAM, False), W / 2, 1060, ease((t - 1.1) / 0.4))
    paste(fr, text_layer("آخر مرة حد سألك «إنت كويس؟» كانت إمتى؟", 38, "Cairo", NIGHT["star"], False), W / 2, 1180, ease((t - 1.8) / 0.4))
    paste(fr, notebook_img(0.8), 760, 470, ease((t - 0.3) / 0.4))
    return fr


@lru_cache(None)
def shop_bg():
    def draw(c):
        c.rect(0, 0, W, H, (40, 30, 34))
        c.rect(120, 220, 960, 360, (40, 70, 110), r=16)
        c.text(540, 290, "مكوجي الكرامة", size=74, fill=(255, 214, 102))
        c.arch(540, 1500, 380, (255, 214, 140), top=520)
        for i in range(6):
            c.rect(220 + i * 110, 560, 290 + i * 110, 900, [(240, 240, 250), (150, 190, 230), (230, 220, 200)][i % 3], r=10)
        c.rect(160, 1150, 920, 1210, (150, 100, 60), r=10)
    return layer(W, H, draw)


def s_tease(t, at):
    fr = shop_bg().copy()
    sp = full_body("s", "neutral", 1.1)
    paste(fr, sp, 540, 1500 - sp.height / 2 + 60)
    for j in range(4):                                                                 # iron steam
        p = (at * 0.8 + j * 0.25) % 1
        ImageDraw.Draw(fr).ellipse([600 + j * 20 - 30 * p, 1120 - p * 200, 650 + j * 20 + 30 * p, 1160 - p * 200], fill=(255, 255, 255, int(120 * (1 - p))))
    paste(fr, layer(W, 260, lambda c: c.rect(80, 30, W - 80, 230, (12, 9, 22, 220), r=50)), W / 2, 1640, ease((t - 0.2) / 0.3))
    paste(fr, text_layer("الحكاية الجاية…", 50, "Cairo", CREAM, False), W / 2, 1590, ease((t - 0.2) / 0.3))
    paste(fr, text_layer("مكوجي الكرامة", 110, h=220), W / 2, 1690, ease((t - 0.8) / 0.3), scale=0.9 + 0.1 * ease_back((t - 0.8) / 0.4))
    return fr


def s_logo(t, at):
    fr = Image.new("RGBA", (W, H), NIGHT["sky"] + (255,))
    paste(fr, LOGO_IMG, W / 2, 880, ease(t / 0.3), scale=0.6 + 0.4 * ease_back(t / 0.7))
    paste(fr, text_layer("@hara.8bit", 60, "Cairo", NIGHT["text"], False), W / 2, 1500, ease((t - 0.6) / 0.4))
    paste(fr, text_layer("تابعنا عشان الحكاية الجاية", 40, "Cairo", NIGHT["star"], False), W / 2, 1590, ease((t - 0.9) / 0.4))
    return fr


ROUTE = [("hook", s_hook), ("light", s_light), ("buy", s_buy), ("gone", s_gone), ("read", s_read),
         ("wanas", s_wanas), ("roof", s_roof), ("barai", s_barai), ("write", s_write), ("end", s_end),
         ("tease", s_tease), ("logo", s_logo)]
CUTS = ("light", "buy", "gone", "read", "wanas", "roof", "write", "end", "tease", "logo")


def frame_at(t):
    if t < T["hook"]:
        fr = s_cold(t)
    else:
        name, fn = None, None
        for nm, f in ROUTE:
            if t >= T[nm]:
                name, fn = nm, f
        fr = fn(t - T[name], t)
    K.captions(fr, t)
    if T["light"] <= t < T["end"] or t < T["hook"]:
        paste(fr, text_layer("@hara.8bit", 30, "Cairo", (255, 255, 255), False, w=400, h=60), 140, 70, 0.45)
    if T["hook"] - 0.2 <= t < T["hook"] + 0.15:
        a = 1 - abs(t - T["hook"]) / 0.2
        fr.alpha_composite(Image.new("RGBA", (W, H), (255, 245, 225, int(255 * max(0, a)))))
    for nm in CUTS:
        c = T[nm]
        if c - 0.3 <= t < c + 0.3:
            door_wipe(fr, (t - (c - 0.3)) / 0.6)
    if T["barai"] - 0.15 <= t < T["barai"] + 0.15:                                    # door bang flash
        fr.alpha_composite(Image.new("RGBA", (W, H), (255, 240, 200, int(160 * (1 - abs(t - T["barai"]) / 0.15)))))
    return fr


# ---- sound: a sad, original piano/oud-ish theme built on the hara hook --------------------------
def soundtrack(path):
    SR = music.SR
    n = int(DUR * SR)
    tr = np.zeros(n); lead = np.zeros(n)
    rng = np.random.default_rng(9)

    def burst(dur, lo, hi, decay):
        k = np.arange(int(dur * SR)) / SR
        return music.lp(music.hp(rng.normal(0, 1, len(k)), lo), hi) * np.exp(-k * decay)

    # rain bed in the cold open and the roof
    music.add(tr, music.lp(rng.normal(0, 1, int(T["hook"] * SR)), 2500) * 0.07, 0)
    K.sad_pad(tr, ["D2", "A2"], 0, T["hook"], 0.1)
    K.play_seq(lead, [("D5", 1), ("C5", 1), ("Bb4", 2)], 0.6, 0.55, 0.22)
    # day traffic: honks, engines, the 8-bit groove (light, lifted)
    music.groove(tr, T["light"], T["gone"] - 0.3, full=False)
    music.play_hook(lead, T["light"] + 0.2, music.lead, 0.22, bars=[0, 1, 2, 3])
    for at in (T["light"] + 0.5, T["light"] + 2.6, T["buy"] + 0.4):
        k = np.arange(int(0.35 * SR)) / SR
        music.add(tr, music.lp(np.sign(np.sin(2 * np.pi * 410 * k)) + np.sign(np.sin(2 * np.pi * 520 * k)), 2200) * 0.05, at)
    music.add(tr, music.lp(rng.normal(0, 1, int((T["gone"] - T["light"]) * SR)), 300) * 0.06, T["light"])
    # the slip: music box sting
    K.play_seq(lead, [("A5", 0.5), ("F#5", 0.5), ("D5", 1.5)], T["slip"] + 0.25, 0.3, 0.25, voice=music.musicbox and (lambda x: music.musicbox(x, 0.6)))
    # gone: silence + wind, a lone piano
    music.add(tr, music.lp(rng.normal(0, 1, int(3.2 * SR)), 600) * 0.05, T["gone"])
    K.play_seq(lead, [("D4", 2), ("A3", 2), ("Bb3", 2), ("A3", 2)], T["gone"] + 0.4, 0.42, 0.3)
    # the notebook: sad piano theme (Hijaz colour), strings rise towards «محدش سألها»
    theme = [(("D3", "A3"), 0), ("D5", 1), ("Eb5", 1), ("F#5", 2), ("G5", 1), ("F#5", 1), ("Eb5", 2),
             (("G2", "D3"), 0), ("D5", 1), ("C5", 1), ("Bb4", 2), ("A4", 4),
             (("Eb3", "Bb3"), 0), ("G4", 1), ("A4", 1), ("Bb4", 2), ("A4", 1), ("G4", 1), ("F#4", 2),
             (("D3", "A3"), 0), ("D4", 6)]
    end_theme = K.play_seq(lead, theme, T["read"] + 0.4, (T["p4"] - T["read"]) / 31.0, 0.32)
    for m in (T["p2"], T["p3"], T["p4"]):
        music.add(tr, burst(0.3, 1000, 6000, 15) * 0.35, m)                       # page turns
    K.sad_pad(tr, ["D3", "F#3", "A3"], T["read"], T["wanas"], 0.08)
    K.sad_pad(tr, ["G2", "D3", "Bb3"], T["p4"] - 0.3, T["wanas"] + 0.3, 0.12, 1200)
    music.add(lead, K.piano("D5", 4.0), T["L08"] + D["08"] + 0.1, 0.35)
    # pharmacy: door bell; heartbeat as he runs
    k = np.arange(int(0.8 * SR)) / SR
    music.add(tr, (np.sin(2 * np.pi * 1568 * k) + np.sin(2 * np.pi * 2093 * k)) * np.exp(-k * 5) * 0.08, T["wanas"] + 0.1)
    for i in range(8):
        music.add(tr, music.doum()[: int(0.25 * SR)] * 0.3, T["E09"] - 0.2 + i * 0.55)
    # roof: fever, strings, the hook as a slow lullaby on the music box
    K.sad_pad(tr, ["D3", "A3", "D4"], T["roof"], T["barai"], 0.11, 1100)
    music.play_hook(lead, T["roof"] + 0.4, lambda nm, d: music.musicbox(nm, d), 0.36, bars=[0, 1, 2, 3], stretch=1.5)
    # Barai: the door bangs, tension breaks into a little comic plucked line
    music.add(tr, burst(0.25, 60, 900, 18) * 0.9, T["barai"])
    K.play_seq(lead, [("A4", 0.5), (None, 0.5), ("A4", 0.5), ("Bb4", 0.5), ("A4", 1)], T["L12"] + 0.1, 0.32, 0.2,
               voice=lambda x: music.lead(x, 0.25))
    # ending: warm major lift (Hijaz resolves to D major)
    K.sad_pad(tr, ["D3", "F#3", "A3", "D4"], T["write"], T["tease"], 0.12, 1500)
    K.play_seq(lead, [("F#5", 1), ("E5", 1), ("D5", 2), ("A4", 2), ("D5", 4)], T["write"] + 0.5, 0.45, 0.32)
    music.add(tr, burst(0.7, 2000, 7000, 5) * 0.08, T["L13"] + 0.1)              # pen on paper
    music.add(tr, music.sonic_logo(), T["logo"] + 0.1, 0.9)
    music.add(lead, music.lead("D5", 0.15), T["tease"] + 0.9, 0.3)
    music.add(lead, music.lead("F#5", 0.4), T["tease"] + 1.05, 0.3)
    mix = music.hp(tr + music.echo(lead, delay=0.42, fb=0.32, mix=0.38), 38)
    music.write(path, K.mix_voices(mix, n, rng))


def cover():
    """No spoilers: the red notebook alone on the curb, Kahraman beside it."""
    fr = s_gone(1.0, T["gone"] + 1.0, clean=True)
    grad = Image.new("L", (1, H)); grad.putdata([int(235 * max(0, 1 - (y - 230) / 520)) if y > 230 else 235 for y in range(H)])
    dark = Image.new("RGBA", (W, H), (10, 8, 24, 255)); dark.putalpha(grad.resize((W, H)))
    fr.alpha_composite(dark)
    paste(fr, text_layer("دفتر نوّارة", 150, h=300), W / 2, 380)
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
    paste(fr, text_layer("حكاية رقم ٠٣", 58, "Cairo", CREAM, False, w=420, h=120), x_text, y)
    out = OUT / "ep03_cover.png"
    fr.convert("RGB").save(out)
    return out


def render(preview=None):
    if preview:
        for tt in preview:
            frame_at(tt).convert("RGB").save(OUT / f"e3_{tt:05.2f}.png")
        return
    wav = OUT / "ep03_audio.wav"
    soundtrack(wav)
    out = OUT / "ep03_daftar_nawara.mp4"
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-", "-i", str(wav), "-c:v", "libx264", "-preset", "medium", "-crf", "18",
           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-af", "loudnorm=I=-14:TP=-1.5",
           "-shortest", "-movflags", "+faststart", str(out)]
    if not all(K.has_vo(k) for k in TXT):                      # voices missing -> animatic (music + captions)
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
        render([1.5, T["light"] + 1.5, T["L03"] + 0.5, T["L04"] + 0.4, T["slip"] + 1.0, T["gone"] + 1.0, T["gone"] + 2.8,
                T["L05"] + 1.5, T["L06"] + 1.5, T["L07"] + 2, T["L08"] + 1.0, T["L09"] + 1, T["L10"] + 0.5,
                T["L11"] + 0.8, T["L12"] + 1.0, T["L13"] + 1.0, T["end"] + 2.5, T["tease"] + 1.5])
    else:
        print(cover())
        print(render())
