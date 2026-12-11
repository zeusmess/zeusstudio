"""Episode 04 — «مكوجي الكرامة».

Shehata, the old ironer, irons Youssef's only white shirt for free before every job interview
and slips a note in the pocket: «النهاردة هتاخدها». Nine rejections. Youssef quits.
Twist (red = the seal on the frame): behind the hanging shirts, «بكالوريوس هندسة ١٩٨٣».
«اترفضت ٩ مرات زيك… وما رحتش العاشرة. ومن ساعتها بكوي قمصان اللي رايحين العاشرة.»
Surprise: at the 10th interview the man in the chair is Mamoun (ep 02). End: Shehata slips the
same note into another young man's shirt. «مبروك يا باشمهندس.»

Run: python3 page5/tools/ep4.py [preview]  -> page5/out/ep04_makwagi_elkarama.mp4 (+ cover)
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
from epkit import put, full_body, tint, tears, zoom, W, H, FPS, CREAM
from ep1 import arm, Y_SKIN

OUT = ROOT / "out"
K.VO_DIR = ROOT / "assets/vo/ep04"
RED = NIGHT["accent"]
SHIRT, S_SKIN, TEE = (246, 246, 242), (170, 112, 80), (30, 28, 36)

TXT = {
    "01": "النهاردة… هتاخدها.",
    "02": "يا عم شحاتة… ده القميص الوحيد اللي عندي.\nبكام الكوي؟",
    "03": "اللي رايح يدوّر على رزقه…\nما بيدفعش.",
    "04": "خلاص يا عم شحاتة… مش رايح تاني.\nأتعب ليه؟",
    "05": "إنت… مهندس؟",
    "06": "اترفضت تسع مرات زيك… وما رحتش العاشرة.\nومن ساعتها… بكوي قمصان اللي رايحين العاشرة.",
    "07": "إنت… يوسف؟\nاللي قعد مع أبويا ليلة العزا؟",
    "08": "اقعد…\nالكرسي ده محجوزلك من زمان.",
    "09": "اتقبلت يا عم شحاتة… اتقبلت!",
    "10": "مبروك… يا باشمهندس.",
}
WHO = {"01": "s", "02": "y", "03": "s", "04": "y", "05": "y", "06": "s", "07": "m", "08": "m", "09": "y", "10": "s"}
K.TEXTS.update({k: v.replace("\n", " ") for k, v in TXT.items()})
D = {k: K.vo_len(k) for k in TXT}

T = {}
T["L01"] = 0.8;                 T["E01"] = T["L01"] + D["01"]
T["hook"] = max(3.4, T["E01"] + 0.9)
T["shop"] = T["hook"] + 1.3
T["L02"] = T["shop"] + 1.0;     T["E02"] = T["L02"] + D["02"]
T["L03"] = T["E02"] + 0.5;      T["E03"] = T["L03"] + D["03"]
T["note"] = T["E03"] + 0.5
T["montage"] = T["note"] + 2.2
T["quit"] = T["montage"] + 5.2
T["L04"] = T["quit"] + 0.8;     T["E04"] = T["L04"] + D["04"]
T["frame"] = T["E04"] + 1.2
T["L05"] = T["frame"] + 2.2;    T["E05"] = T["L05"] + D["05"]
T["L06"] = T["E05"] + 0.7;      T["E06"] = T["L06"] + D["06"]
T["office"] = T["E06"] + 1.0
T["turn"] = T["office"] + 1.6
T["L07"] = T["turn"] + 0.9;     T["E07"] = T["L07"] + D["07"]
T["L08"] = T["E07"] + 0.7;      T["E08"] = T["L08"] + D["08"]
T["back"] = T["E08"] + 0.9
T["L09"] = T["back"] + 0.9;     T["E09"] = T["L09"] + D["09"]
T["L10"] = T["E09"] + 1.6;      T["E10"] = T["L10"] + D["10"]
T["end"] = T["E10"] + 1.4
T["tease"] = T["end"] + 3.4
T["logo"] = T["tease"] + 2.6
DUR = round(T["logo"] + 2.4, 2)

K.LINES = [(T[f"L{k}"], T[f"E{k}"], WHO[k], TXT[k], k, T[f"L{k}"]) for k in TXT]
K.SPEAKER = {"y": ("يوسف", (255, 214, 102)), "s": ("عم شحاتة", (150, 210, 230)), "m": ("مأمون", (200, 222, 150))}


# ---- sets & props -----------------------------------------------------------------------------------
@lru_cache(None)
def shop_bg(night=False):
    def draw(c):
        c.rect(0, 0, W, H, (44, 32, 36) if not night else (26, 20, 30))
        for y in range(0, 1300, 46):
            off = 0 if (y // 46) % 2 else 50
            for x in range(-off, W, 100):
                c.rect(x + 3, y + 3, x + 97, y + 43, (56, 40, 44) if not night else (34, 26, 38), r=5)
        c.rect(120, 200, 960, 330, (40, 70, 110), r=16)
        c.text(540, 265, "مكوجي الكرامة", size=74, fill=(255, 214, 102))
        c.line([(100, 470), (980, 470)], (120, 110, 100), 8)                            # hanging rail
        cols = [(246, 246, 242), (150, 190, 230), (230, 220, 200), (200, 220, 200), (246, 246, 242), (190, 170, 220), (240, 220, 180)]
        for i, col in enumerate(cols):
            x = 170 + i * 122
            c.arc(x - 16, 452, x + 16, 484, 180, 360, (140, 140, 150), 4)
            c.poly([(x - 56, 500), (x, 480), (x + 56, 500), (x + 50, 860), (x - 50, 860)], col)
            c.poly([(x - 16, 482), (x, 520), (x + 16, 482)], (220, 220, 220))
        c.rect(0, 1240, W, H, (90, 62, 44))
        c.rect(80, 1200, 1000, 1260, (200, 196, 186), r=26)                             # ironing board
        c.rect(150, 1260, 190, 1700, (110, 100, 96)); c.rect(890, 1260, 930, 1700, (110, 100, 96))
    img = layer(W, H, draw)
    eye = t2.creator_eye(wink=False)
    eye = eye.resize((int(eye.width * 0.28), int(eye.height * 0.28)))
    img.alpha_composite(eye, (60, 1000))                                                # a small neon eye sticker
    return img


@lru_cache(None)
def foot_iron():
    """«مكوة رِجل»: a heavy iron with a long pole he steers with his hand and presses with his foot."""
    def draw(c):
        c.poly([(20, 200), (240, 200), (260, 150), (60, 120)], (60, 60, 70))
        c.rect(40, 110, 230, 130, (90, 90, 100), r=6)
        c.rect(130, 0, 150, 120, (150, 100, 60), r=6)
    return layer(280, 220, draw)


@lru_cache(None)
def degree_frame():
    def draw(c):
        c.rect(0, 0, 640, 480, (120, 86, 40), r=10)
        c.rect(24, 24, 616, 456, (250, 244, 226), r=4)
        c.text(320, 90, "جامعة القاهرة • كلية الهندسة", fnt_name="Cairo", size=30, fill=(60, 60, 90))
        c.text(320, 170, "بكالوريوس الهندسة", fnt_name="Cairo", size=50, fill=(30, 30, 60))
        c.text(320, 240, "شحاتة عبد السميع", fnt_name="Cairo", size=40, fill=(30, 30, 60))
        c.text(320, 300, "دفعة ١٩٨٣ • تقدير جيد جداً", fnt_name="Cairo", size=30, fill=(60, 60, 90))
        c.circle(520, 380, 50, RED); c.circle(520, 380, 34, (200, 30, 50))           # the red seal (twist)
        c.poly([(500, 420), (490, 470), (512, 456), (520, 476), (528, 428)], RED)
        c.line([(120, 400), (300, 400)], (60, 60, 90), 3)
    return layer(640, 480, draw)


@lru_cache(None)
def note_img(k=1.0):
    def draw(c):
        c.rect(0, 0, 360 * k, 160 * k, (252, 246, 220), r=8)
        c.text(180 * k, 80 * k, "النهاردة هتاخدها", fnt_name="Cairo", size=int(40 * k), fill=(40, 44, 90))
    return layer(int(360 * k), int(160 * k), draw)


@lru_cache(None)
def shirt_img(col=SHIRT, k=1.0):
    def draw(c):
        c.poly([(40 * k, 30 * k), (130 * k, 0), (230 * k, 0), (320 * k, 30 * k), (300 * k, 360 * k), (60 * k, 360 * k)], col)
        c.poly([(130 * k, 0), (180 * k, 50 * k), (230 * k, 0)], (220, 220, 220))
        c.line([(180 * k, 50 * k), (180 * k, 360 * k)], (210, 210, 214), 3)
        c.rect(220 * k, 120 * k, 280 * k, 170 * k, None, outline=(210, 210, 214), width=3)   # the pocket
    return layer(int(360 * k), int(370 * k), draw)


def steam(fr, at, x, y):
    d = ImageDraw.Draw(fr)
    for j in range(4):
        p = (at * 0.8 + j * 0.25) % 1
        d.ellipse([x + j * 18 - 24 * p, y - p * 130, x + 40 + j * 18 + 24 * p, y + 34 - p * 130],
                  fill=(255, 255, 255, int(100 * (1 - p))))


@lru_cache(None)
def company_bg():
    def draw(c):
        c.rect(0, 0, W, H, (180, 210, 230))
        c.rect(100, 120, 980, 1500, (60, 80, 110))
        for y in range(160, 1100, 120):
            for x in range(140, 960, 140):
                c.rect(x, y, x + 110, y + 90, (140, 180, 210))
        c.rect(110, 360, 970, 440, (30, 40, 60))
        c.text(540, 400, "شركة المستقبل للمقاولات", fnt_name="Cairo", size=40, fill=(255, 255, 255))
        c.rect(300, 1100, 780, 1500, (170, 210, 230)); c.line([(540, 1100), (540, 1500)], (60, 80, 110), 8)
        c.rect(0, 1500, W, H, (190, 186, 180))
    return layer(W, H, draw)


def s_cold(t):
    fr = company_bg().copy()
    sp = full_body("Y", "sad", 1.3)
    paste(fr, sp, 540, 1860 - sp.height / 2 + 40)
    paste(fr, text_layer("المحاولة العاشرة", 80, color=CREAM), W / 2, 600, ease((t - 0.2) / 0.4))
    paste(fr, note_img(0.8), 830, 1300, ease((t - 0.6) / 0.4))
    return zoom(fr, 1.0 + 0.05 * ease(t / 3.4), 540, 1000)


def s_hook(t, at):
    fr = Image.new("RGBA", (W, H), (8, 6, 14, 255))
    paste(fr, text_layer("قبلها بـ ٩ مرات…", 96, color=CREAM, shadow=False), W / 2, 900, ease(t / 0.35))
    return fr


def ironing(fr, at, x=380, shirt_col=SHIRT):
    paste(fr, shirt_img(shirt_col, 0.8), x + 170, 1200)
    ix = x + 150 + 60 * math.sin(at * 2.4)
    paste(fr, foot_iron(), ix, 1170)
    steam(fr, at, ix - 10, 1110)
    arm(fr, (x - 120, 1110), (ix + 10, 1080), S_SKIN, S_SKIN, 30)


def s_shop(t, at):
    fr = shop_bg().copy()
    put(fr, "s", 250, 880, "smile" if at > T["L03"] else "neutral", at, look=0.6)
    put(fr, "y", 860, 930, "sad", at, look=-0.6)
    ironing(fr, at)
    paste(fr, layer(240, 240, lambda c: (c.at(120, 230, 0.8), kahraman(c))), 120, 1180)   # by the old man
    paste(fr, text_layer("مكوجي الكرامة • الصبح", 38, "Cairo", CREAM, False), W / 2, 380, ease(t / 0.4) * (1 - ease((t - 2.2) / 0.4)))
    return fr


def s_note(t, at):
    fr = Image.new("RGBA", (W, H), (240, 236, 226, 255))
    paste(fr, shirt_img(SHIRT, 3.0), 540, 960)
    y = 300 + 470 * ease((t - 0.2) / 0.7)
    paste(fr, note_img(1.2), 700, y)
    arm(fr, (1100, 200), (760, y - 40), S_SKIN, S_SKIN, 46)
    if t > 1.0:
        paste(fr, text_layer("كل مرة… نفس الورقة", 56, "Cairo", (40, 44, 90), False), W / 2, 1600, ease((t - 1.0) / 0.3))
    return fr


REJ = ["نأسف لإبلاغكم…", "شكراً لاهتمامك، لكن…", "تم شغل الوظيفة", "نبحث عن خبرة أكبر", "سنحتفظ بسيرتك الذاتية",
       "نأسف لإبلاغكم…", "لم يتم اختيارك", "الوظيفة مُلغاة", "نأسف لإبلاغكم…"]
AR = "١٢٣٤٥٦٧٨٩"


@lru_cache(None)
def mail_card(i):
    def draw(c):
        c.rect(0, 0, 820, 170, (250, 250, 252), r=26)
        c.circle(750, 85, 46, (200, 206, 214))
        c.text(680, 52, "الموارد البشرية", fnt_name="Cairo", size=28, fill=(90, 90, 110), anchor="rm")
        c.text(680, 112, REJ[i], fnt_name="Cairo", size=36, fill=(20, 20, 30), anchor="rm")
        c.text(70, 85, AR[i], fnt_name="Cairo", size=56, fill=(120, 120, 140))
    return layer(820, 170, draw)


def s_montage(t, at):
    fr = Image.new("RGBA", (W, H), (20, 16, 34, 255))
    k = min(8, int(t / 0.52))
    put(fr, "Y", 540, 1280, ["neutral", "neutral", "sad", "sad", "sad", "sad", "cry", "cry", "cry"][k], at, scale=0.9)
    for i in range(k + 1):
        p = ease((t - i * 0.52) / 0.2)
        y = 220 + (k - i) * 70
        paste(fr, mail_card(i), 540, y + (1 - p) * -200, p * (0.55 if i < k else 1.0))
    for i in range(k + 1):                                                            # the notes pile up
        paste(fr, note_img(0.5), 160 + (i % 3) * 30, 1700 - i * 22, 0.9)
    return fr


def s_quit(t, at):
    fr = shop_bg(True).copy()
    put(fr, "s", 330, 880, "sad" if at > T["L04"] + 0.8 else "neutral", at, look=0.6)
    put(fr, "y", 840, 930, "cry", at, look=-0.6)
    paste(fr, shirt_img(SHIRT, 0.9), 700, 1180)                                       # the shirt left on the board
    paste(fr, note_img(0.6), 700, 1100)
    paste(fr, layer(240, 240, lambda c: (c.at(120, 230, 0.8), kahraman(c))), 120, 1180)
    return fr


def s_frame(t, at):
    fr = shop_bg(True).copy()
    # the shirts slide aside on the rail, revealing the frame
    p = ease((t - 0.3) / 1.4)
    cover = layer(W, 420, lambda c: [c.poly([(x - 56, 20), (x, 0), (x + 56, 20), (x + 50, 380), (x - 50, 380)], (246, 246, 242))
                                     for x in (420, 540, 660)])
    fr.alpha_composite(degree_frame(), (220, 490))
    paste(fr, cover, W / 2 + 600 * p, 690)
    put(fr, "s", 230, 1090, "sad" if at < T["L06"] + 3 else "cry", at, scale=0.9, look=0.7)
    put(fr, "y", 900, 1140, "shock", at, scale=0.85, look=-1.0)
    if at > T["L06"] + 3:
        tears(fr, at, 230, 1080, 1.35)
    return zoom(fr, 1.0 + 0.18 * ease((t - 1.6) / 1.6) - 0.12 * ease((at - T["L06"]) / 1.2), 540, 900)


@lru_cache(None)
def office_bg():
    def draw(c):
        c.rect(0, 0, W, H, (214, 220, 226))
        c.rect(120, 160, 960, 760, (150, 190, 220)); c.line([(540, 160), (540, 760)], (214, 220, 226), 10)
        c.rect(0, 1300, W, H, (120, 110, 100))
        c.rect(80, 1240, 1000, 1310, (90, 64, 46), r=10)                                # desk
        c.rect(380, 1150, 700, 1240, (60, 60, 70), r=8)                                 # laptop back
    return layer(W, H, draw)


@lru_cache(None)
def chair_back():
    return layer(420, 520, lambda c: (c.rect(20, 0, 400, 420, (40, 40, 48), r=60), c.rect(190, 420, 230, 520, (60, 60, 66))))


def s_office(t, at):
    fr = office_bg().copy()
    turn = ease((at - T["turn"]) / 0.5)
    if turn < 1:
        paste(fr, chair_back(), 540, 900, 1 - turn, scale=1.0 - 0.3 * turn)
    if turn > 0:
        put(fr, "m", 540, 700, "smile" if at > T["L08"] else "shock", at, scale=0.9, alpha=turn)
    put(fr, "Y", 860, 1260, "shock" if turn > 0 else "sad", at, scale=0.8, look=-0.8)
    if turn == 0:
        paste(fr, text_layer("المقابلة العاشرة", 60, "Cairo", (40, 44, 60), False), W / 2, 300, ease(t / 0.3))
    return fr


def s_back(t, at):
    fr = shop_bg().copy()
    put(fr, "s", 250, 880, "smile" if at > T["L09"] else "neutral", at, look=0.6)
    run = ease(t / 0.6)
    put(fr, "Y", 1300 - 450 * run, 930, "smile", at, look=-0.6)
    ironing(fr, at, 380, (150, 190, 230))                                             # someone else's blue shirt
    if at > T["L10"] - 0.6:                                                           # the note goes into the new pocket
        p = ease((at - T["L10"] + 0.6) / 0.6)
        paste(fr, note_img(0.5), 600, 1060 + 90 * p)
    paste(fr, layer(240, 240, lambda c: (c.at(120, 230, 0.8), kahraman(c))), 120, 1180)
    paste(fr, text_layer("قميص تاني… وواحد تاني رايح العاشرة", 40, "Cairo", CREAM, False), W / 2, 400,
          ease((at - T["L10"] - 0.5) / 0.4))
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
    paste(fr, text_layer("ماتبطّلش", 100, color=NIGHT["text"]), W / 2, 740, ease(t / 0.4))
    paste(fr, text_layer("قبل العاشرة…", 100, color=NIGHT["text"]), W / 2, 870, ease((t - 0.4) / 0.4))
    paste(fr, text_layer("يمكن هي اللي فيها نصيبك.", 54, "Cairo", CREAM, False), W / 2, 1060, ease((t - 1.1) / 0.4))
    paste(fr, text_layer("إنت وقفت عند كام؟ قولنا في الكومنتس", 38, "Cairo", NIGHT["star"], False), W / 2, 1180, ease((t - 1.8) / 0.4))
    paste(fr, note_img(0.7), 760, 470, ease((t - 0.3) / 0.4))
    return fr


@lru_cache(None)
def clock_wall():
    def draw(c):
        c.rect(0, 0, W, H, (40, 30, 40))
        c.circle(540, 820, 300, (240, 232, 210)); c.circle(540, 820, 270, (252, 248, 236))
        for i in range(12):
            a = math.radians(i * 30)
            c.circle(540 + math.sin(a) * 230, 820 - math.cos(a) * 230, 10, (60, 50, 60))
    return layer(W, H, draw)


def s_tease(t, at):
    fr = clock_wall().copy()
    d = ImageDraw.Draw(fr)
    am = math.radians((7 + at * 2) * 6)
    d.line([(540, 820), (540 + math.sin(am) * 220, 820 - math.cos(am) * 220)], fill=(40, 30, 40), width=10)
    d.line([(540, 820), (540 + math.sin(math.radians(250)) * 150, 820 - math.cos(math.radians(250)) * 150)], fill=(40, 30, 40), width=16)
    paste(fr, text_layer("+٧", 90, "Cairo", (255, 214, 102), False, w=300, h=160), 800, 520, ease((t - 0.5) / 0.3))
    paste(fr, layer(W, 260, lambda c: c.rect(80, 30, W - 80, 230, (12, 9, 22, 220), r=50)), W / 2, 1440, ease((t - 0.2) / 0.3))
    paste(fr, text_layer("الحكاية الجاية…", 50, "Cairo", CREAM, False), W / 2, 1390, ease((t - 0.2) / 0.3))
    paste(fr, text_layer("٧ دقايق", 120, h=220), W / 2, 1490, ease((t - 0.8) / 0.3), scale=0.9 + 0.1 * ease_back((t - 0.8) / 0.4))
    return fr


def s_logo(t, at):
    fr = Image.new("RGBA", (W, H), NIGHT["sky"] + (255,))
    paste(fr, LOGO_IMG, W / 2, 880, ease(t / 0.3), scale=0.6 + 0.4 * ease_back(t / 0.7))
    paste(fr, text_layer("@hara.8bit", 60, "Cairo", NIGHT["text"], False), W / 2, 1500, ease((t - 0.6) / 0.4))
    paste(fr, text_layer("تابعنا عشان الحكاية الجاية", 40, "Cairo", NIGHT["star"], False), W / 2, 1590, ease((t - 0.9) / 0.4))
    return fr


ROUTE = [("hook", s_hook), ("shop", s_shop), ("note", s_note), ("montage", s_montage), ("quit", s_quit),
         ("frame", s_frame), ("office", s_office), ("back", s_back), ("end", s_end), ("tease", s_tease), ("logo", s_logo)]
CUTS = ("shop", "note", "montage", "quit", "frame", "office", "back", "end", "tease", "logo")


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
    if T["shop"] <= t < T["end"] or t < T["hook"]:
        paste(fr, text_layer("@hara.8bit", 30, "Cairo", (255, 255, 255), False, w=400, h=60), 140, 70, 0.45)
    if T["hook"] - 0.2 <= t < T["hook"] + 0.15:
        a = 1 - abs(t - T["hook"]) / 0.2
        fr.alpha_composite(Image.new("RGBA", (W, H), (255, 245, 225, int(255 * max(0, a)))))
    for nm in CUTS:
        c = T[nm]
        if c - 0.3 <= t < c + 0.3:
            door_wipe(fr, (t - (c - 0.3)) / 0.6)
    if T["turn"] - 0.1 <= t < T["turn"] + 0.2:                                       # chair-turn bloom
        fr.alpha_composite(Image.new("RGBA", (W, H), (255, 245, 225, int(120 * (1 - abs(t - T["turn"]) / 0.2)))))
    return fr


def soundtrack(path):
    SR = music.SR
    n = int(DUR * SR)
    tr = np.zeros(n); lead = np.zeros(n)
    rng = np.random.default_rng(11)

    def burst(dur, lo, hi, decay):
        k = np.arange(int(dur * SR)) / SR
        return music.lp(music.hp(rng.normal(0, 1, len(k)), lo), hi) * np.exp(-k * decay)

    def hiss(at, dur=0.6, g=0.12):
        music.add(tr, burst(dur, 2500, 9000, 4) * g, at)

    K.sad_pad(tr, ["D2", "A2"], 0, T["hook"], 0.1)
    K.play_seq(lead, [("A4", 1), ("D5", 3)], T["L01"] + 0.2, 0.5, 0.25)
    # morning shop: warm oud-ish groove, iron steam
    music.groove(tr, T["shop"], T["note"] - 0.2, full=False)
    music.play_hook(lead, T["shop"] + 0.2, music.lead, 0.2, bars=[0, 1, 2, 3])
    for i in range(int((T["note"] - T["shop"]) / 1.3)):
        hiss(T["shop"] + 0.6 + i * 1.3)
    K.play_seq(lead, [("D5", 0.5), ("F#5", 0.5), ("A5", 2)], T["note"] + 0.6, 0.3, 0.25, voice=lambda x: music.musicbox(x, 0.6))
    # montage: each rejection lands on a low piano note, descending
    seq = ["D4", "C4", "Bb3", "A3", "G3", "F#3", "Eb3", "D3", "D2"]
    for i, nm in enumerate(seq):
        music.add(lead, K.piano(nm, 1.4), T["montage"] + i * 0.52, 0.34)
        music.add(tr, burst(0.05, 2000, 6000, 80) * 0.3, T["montage"] + i * 0.52)       # notification tick
    K.sad_pad(tr, ["D2", "A2", "Eb3"], T["montage"], T["quit"] + 0.3, 0.09)
    # quit: rain on the shop window, slow piano
    music.add(tr, music.lp(rng.normal(0, 1, int((T["frame"] - T["quit"]) * SR)), 2400) * 0.05, T["quit"])
    K.play_seq(lead, [("D4", 2), ("Eb4", 2), ("D4", 4)], T["quit"] + 0.3, 0.45, 0.28)
    # twist: shirts slide on the rail, then the sad theme in full
    music.add(tr, burst(1.2, 800, 5000, 2) * 0.12, T["frame"] + 0.3)
    theme = [(("D3", "A3"), 0), ("D5", 1), ("Eb5", 1), ("F#5", 2), ("G5", 1), ("F#5", 1), ("Eb5", 2),
             (("G2", "D3"), 0), ("D5", 1), ("C5", 1), ("Bb4", 2), ("A4", 4),
             (("Eb3", "Bb3"), 0), ("G4", 1), ("A4", 1), ("Bb4", 2), ("A4", 1), ("G4", 1), ("F#4", 2),
             (("D3", "A3"), 0), ("D4", 6)]
    K.play_seq(lead, theme, T["frame"] + 1.6, (T["office"] - T["frame"] - 1.6) / 31.0, 0.3)
    K.sad_pad(tr, ["D3", "F#3", "A3"], T["frame"] + 1.5, T["office"] + 0.3, 0.1, 1100)
    # office: AC hum, chair squeak, a held breath
    music.add(tr, music.lp(rng.normal(0, 1, int((T["back"] - T["office"]) * SR)), 200) * 0.05, T["office"])
    k = np.arange(int(0.45 * SR)) / SR
    music.add(tr, np.sin(2 * np.pi * (900 + 500 * k) * k) * np.exp(-k * 6) * 0.06, T["turn"])
    music.play_hook(lead, T["L08"] + 0.2, lambda nm, d: music.musicbox(nm, d), 0.34, bars=[0, 1], stretch=1.3)
    # back at the shop: the hook in full, warm, Hijaz resolving to major
    K.sad_pad(tr, ["D3", "F#3", "A3", "D4"], T["back"], T["tease"], 0.11, 1500)
    music.play_hook(lead, T["back"] + 0.3, music.lead, 0.26, bars=[0, 1, 2, 3], stretch=0.9)
    K.play_seq(lead, [("F#5", 1), ("E5", 1), ("D5", 2), ("A4", 2), ("D5", 4)], T["L10"] + 0.3, 0.42, 0.3)
    hiss(T["back"] + 0.4); hiss(T["L10"] + 1.0)
    music.add(tr, music.sonic_logo(), T["logo"] + 0.1, 0.9)
    for i in range(7):                                                                 # clock ticks into ep 5
        music.add(tr, burst(0.02, 2000, 6000, 200) * 0.4, T["tease"] + 0.2 + i * 0.33)
    mix = music.hp(tr + music.echo(lead, delay=0.42, fb=0.32, mix=0.38), 38)
    music.write(path, K.mix_voices(mix, n, rng))


def cover():
    """No spoilers: the old ironer and the white shirt, steam rising."""
    fr = s_shop(3.0, T["shop"] + 0.5)
    grad = Image.new("L", (1, H)); grad.putdata([int(235 * max(0, 1 - (y - 230) / 520)) if y > 230 else 235 for y in range(H)])
    dark = Image.new("RGBA", (W, H), (10, 8, 24, 255)); dark.putalpha(grad.resize((W, H)))
    fr.alpha_composite(dark)
    paste(fr, text_layer("مكوجي الكرامة", 140, h=300), W / 2, 380)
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
    paste(fr, text_layer("حكاية رقم ٠٤", 58, "Cairo", CREAM, False, w=420, h=120), x_text, y)
    out = OUT / "ep04_cover.png"
    fr.convert("RGB").save(out)
    return out


def render(preview=None):
    if preview:
        for tt in preview:
            frame_at(tt).convert("RGB").save(OUT / f"e4_{tt:05.2f}.png")
        return
    wav = OUT / "ep04_audio.wav"
    soundtrack(wav)
    out = OUT / "ep04_makwagi_elkarama.mp4"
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
        render([1.8, T["L02"] + 1, T["L03"] + 1, T["note"] + 1.4, T["montage"] + 2, T["montage"] + 4.8, T["L04"] + 1,
                T["frame"] + 1.8, T["L05"] + 0.3, T["L06"] + 3.5, T["office"] + 0.6, T["L07"] + 0.8, T["L08"] + 1,
                T["L09"] + 0.6, T["L10"] + 1.0, T["end"] + 2.5, T["tease"] + 1.5])
    else:
        print(cover())
        print(render())
