"""Character rigs for «حارة ٨ بِت», flat 2D.

Every head is drawn around (0, 0) = centre of the face, every body around the
same point, so the animation engine can move, scale and flip them freely.
Shared expression system: neutral | smile | sad | shock | angry | cry,
plus blink (0..1), mouth (0..1, lip-sync) and look (-1..1).
"""
import math
import random

EXPRS = ["neutral", "smile", "sad", "shock", "angry", "cry"]
EXPR_AR = {"neutral": "عادي", "smile": "بيضحك", "sad": "زعلان",
           "shock": "مصدوم", "angry": "متعصب", "cry": "بيعيط"}

MOUTH_IN = (70, 26, 30)
TEETH = (250, 246, 240)
EYE_W = (250, 244, 236)
TEAR = (150, 210, 255)
GOLD = (255, 196, 40)


def _curls(c, cx, cy, rx, ry, n, rmin, rmax, seed, fill, hi=None):
    rnd = random.Random(seed)
    for _ in range(n):
        a = rnd.uniform(0, 2 * math.pi)
        rr = math.sqrt(rnd.uniform(0, 1))
        x, y = cx + math.cos(a) * rx * rr, cy + math.sin(a) * ry * rr
        r = rnd.uniform(rmin, rmax)
        c.circle(x, y, r, fill)
        if hi and rnd.random() < 0.55:
            c.arc(x - r * 0.7, y - r * 0.7, x + r * 0.7, y + r * 0.7, 200, 320, hi, 3)


def _oval_pts(rx, ry, cy, a0, a1, n=24, cx=0):
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


# ---- shared face features ---------------------------------------------------

def brows(c, expr, color, y=-46, thick=12, span=(12, 60), lift_extra=0):
    tilt = {"neutral": 0, "smile": -2, "sad": 10, "shock": -6, "angry": -12, "cry": 12}[expr]
    lift = {"shock": -10, "sad": -2, "cry": -2}.get(expr, 0) + lift_extra
    i0, o0 = span
    for s in (-1, 1):
        inner, outer, mid = s * i0, s * o0, s * (i0 + o0) / 2
        b = y + lift
        c.poly([(inner, b + 2 - tilt), (mid, b - 3 - tilt * 0.4), (outer, b + 1),
                (outer + s * 3, b + thick * 0.5), (mid, b + thick * 0.75 - tilt * 0.4),
                (inner, b + thick + 1 - tilt)], color)


def eyes(c, expr, blink=0.0, look=0.0, size=1.0, iris=(78, 44, 26), lash=(26, 20, 24), dx=34, y=-12):
    open_ = max(0.0, 1.0 - blink) * (0.75 if expr == "smile" else 1.0)
    for s in (-1, 1):
        ex = s * dx
        w, h = 18 * size, 12 * size * open_
        if h < 2:
            c.line([(ex - w, y), (ex + w, y)], lash, 3)
            continue
        c.ellipse(ex - w, y - h, ex + w, y + h, EYE_W)
        ir = min(9.5 * size, h)
        c.circle(ex + look * 5, y, ir, iris)
        c.circle(ex + look * 5, y, ir * 0.45, (30, 18, 14))
        c.circle(ex + look * 5 + 3 * size, y - 3 * size, 2.6 * size, (255, 255, 255))
        c.line([(ex - w - 1, y - h * 0.5), (ex, y - h - 1), (ex + w + 1, y - h * 0.5)], lash, 4)
        if expr in ("sad", "cry"):
            c.line([(ex - 12, y + h + 4), (ex + 12, y + h + 4)], (170, 120, 100, 160), 2)
    if expr == "cry":
        for s in (-1, 1):
            c.ellipse(s * (dx + 6) - 5, y + 14, s * (dx + 6) + 5, y + 34, TEAR)


def mouth_shape(c, expr, mouth=0.0, y=62, lip=(196, 128, 112), line=(120, 60, 56), w=17, gold_tooth=False):
    if expr == "shock" or mouth > 0.55:
        o = 12 + 10 * max(mouth, 0.6 if expr == "shock" else 0)
        c.ellipse(-12, y - 4, 12, y + o, MOUTH_IN)
    elif expr == "smile":
        c.poly([(-w - 5, y), (w + 5, y), (w - 3, y + 14), (-w + 3, y + 14)], MOUTH_IN)
        c.rect(-w - 1, y, w + 1, y + 5, TEETH)
        if gold_tooth:
            c.rect(4, y, 11, y + 6, GOLD)
    elif expr in ("sad", "cry"):
        c.arc(-w - 1, y + 2, w + 1, y + 26, 200, 340, line, 5)
    elif expr == "angry":
        c.rect(-w - 1, y - 2, w + 1, y + 6, MOUTH_IN, r=3)
    else:
        if mouth > 0.1:
            c.ellipse(-16, y - 3, 16, y + 4 + 14 * mouth, MOUTH_IN)
        else:
            c.ellipse(-w + 3, y - 1, w - 3, y + 10, lip)
            c.line([(-w, y), (0, y + 2), (w, y)], line, 4)


def nose(c, sh, hi, size=1.0):
    c.poly([(2, -14), (6, -14), (10 * size, 30 * size), (4, 32 * size)], sh + (170,))
    c.ellipse(-13 * size, 28 * size, 14 * size, 42 * size, sh + (200,))
    c.ellipse(-8 * size, 26 * size, 8 * size, 36 * size, hi)


def rx_glasses(c, frame=(24, 20, 26), y=-13, dx=34, lens=None, round_=False):
    for s in (-1, 1):
        ex = s * dx
        if round_:
            c.circle(ex, y, 26, frame)
            c.circle(ex, y, 21, lens or (0, 0, 0))
            c.arc(ex - 14, y - 14, ex + 6, y + 6, 200, 260, (255, 255, 255, 90), 3)
        else:
            c.rect(ex - 28, y - 19, ex + 28, y + 19, lens, r=13, outline=frame, width=4.5)
            c.line([(ex + 12, y - 13), (ex + 20, y - 5)], (255, 255, 255, 120), 3)
        c.line([(s * (dx + (26 if round_ else 28)), y - 9), (s * 76, y - 5)], frame, 4)
    c.arc(-8, y - 11, 8, y + 5, 200, 340, frame, 4)


# ============================================================================
# 1) YOUSSEF (the hero, from the reference photo)
# ============================================================================
Y = dict(skin=(214, 160, 122), sh=(184, 128, 94), hi=(230, 182, 146),
         hair=(22, 18, 26), hair_hi=(48, 40, 54), brow=(14, 10, 14), beard=(40, 30, 34))


def youssef_head(c, expr="neutral", blink=0.0, mouth=0.0, look=0.0):
    k = Y
    c.rect(-32, 70, 32, 150, k["sh"])                               # neck
    # full curly afro behind (also covers the sides)
    c.ellipse(-122, -205, 122, 30, k["hair"])
    for i in range(30):
        a = math.pi * (0.55 + 1.9 * i / 29)
        x, y = math.cos(a) * 118, -88 + math.sin(a) * 112
        if y > 30:
            continue
        r = 17 + (i * 7 % 5) * 1.8
        c.circle(x, y, r, k["hair"])
        c.arc(x - r * 0.6, y - r * 0.6, x + r * 0.6, y + r * 0.6, 200, 330, k["hair_hi"], 3)
    _curls(c, -100, -10, 22, 40, 10, 12, 18, 3, k["hair"], k["hair_hi"])
    _curls(c, 100, -10, 22, 40, 10, 12, 18, 5, k["hair"], k["hair_hi"])
    for s in (-1, 1):                                               # ears
        c.ellipse(s * 70 - 15, -8, s * 70 + 15, 40, k["sh"])
        c.ellipse(s * 70 - 8, 0, s * 70 + 8, 32, k["skin"])
    c.ellipse(-70, -108, 70, 118, k["skin"])                        # simple oval face
    # simple short beard: soft band along the jaw + chin, light moustache
    outer = _oval_pts(70, 113, 5, 8, 172)
    inner = _oval_pts(58, 98, 5, 172, 8)
    c.poly(outer + inner, k["beard"] + (75,))
    c.poly(_oval_pts(22, 20, 96, 0, 180) + [(-22, 96)], k["beard"] + (70,))
    c.poly([(-24, 54), (-8, 48), (0, 50), (8, 48), (24, 54), (20, 57), (0, 54), (-20, 57)], k["beard"] + (170,))
    # temple curls + fringe
    for s in (-1, 1):
        for (x, y, r) in ((68, -64, 16), (76, -38, 14), (78, -14, 12)):
            c.circle(s * x, y, r, k["hair"])
            c.arc(s * x - r * 0.6, y - r * 0.6, s * x + r * 0.6, y + r * 0.6, 200, 330, k["hair_hi"], 3)
    _curls(c, 0, -118, 100, 66, 80, 14, 22, 7, k["hair"], k["hair_hi"])
    _curls(c, 0, -86, 80, 16, 26, 13, 19, 11, k["hair"], k["hair_hi"])
    for i in range(22):
        a = math.pi * (0.92 + 1.16 * i / 21)
        x, y = math.cos(a) * 104, -112 + math.sin(a) * 84
        r = 16 + (i * 7 % 5) * 1.6
        c.circle(x, y, r, k["hair"])
        c.arc(x - r * 0.6, y - r * 0.6, x + r * 0.6, y + r * 0.6, 200, 330, k["hair_hi"], 3)
    for i, x in enumerate((-56, -36, -16, 6, 26, 46, 62)):
        y = -72 + (6 if i % 2 else 0)
        c.circle(x, y, 12, k["hair"])
        c.arc(x - 8, y - 8, x + 8, y + 8, 20, 160, k["hair_hi"], 3)
    brows(c, expr, k["brow"])
    eyes(c, expr, blink, look)
    nose(c, k["sh"], k["hi"])
    mouth_shape(c, expr, mouth)
    rx_glasses(c)


def youssef_body(c, pose="stand", t=0.0):
    tee, tee_sh, jeans, shoe = (30, 28, 36), (18, 16, 24), (46, 58, 90), (240, 236, 228)
    sway = math.sin(t * 2 * math.pi) * (10 if pose == "walk" else 0)
    for s in (-1, 1):
        c.rect(s * 30 - 22 + sway * s, 330, s * 30 + 22 + sway * s, 560, jeans, r=14)
        c.rect(s * 30 - 30 + sway * s * 1.2, 548, s * 30 + 34 + sway * s * 1.2, 580, shoe, r=12)
    c.poly([(-100, 175), (-64, 148), (64, 148), (100, 175), (82, 350), (-82, 350)], tee)
    c.rect(-104, 160, 104, 230, tee, r=40)
    c.ellipse(-38, 132, 38, 168, Y["sh"])
    c.arc(-42, 128, 42, 176, 0, 180, tee_sh, 6)
    c.rect(-84, 332, 84, 350, tee_sh, r=8)
    for s in (-1, 1):
        c.rect(s * 108 - 24, 170, s * 108 + 24, 260, tee, r=22)
        c.rect(s * 108 - 18, 250, s * 108 + 18, 370, Y["skin"], r=18)
        c.circle(s * 108, 376, 20, Y["skin"])
    youssef_head(c)


def youssef_shirt_body(c, pose="stand", t=0.0):
    """Ep 04: his only white interview shirt (ironed by Shehata), dark trousers."""
    shirt, shirt_sh, pants, shoe = (246, 246, 242), (214, 216, 220), (40, 42, 56), (40, 30, 28)
    sway = math.sin(t * 2 * math.pi) * (10 if pose == "walk" else 0)
    for s in (-1, 1):
        c.rect(s * 30 - 22 + sway * s, 330, s * 30 + 22 + sway * s, 560, pants, r=14)
        c.rect(s * 30 - 30 + sway * s * 1.2, 548, s * 30 + 34 + sway * s * 1.2, 580, shoe, r=12)
    c.poly([(-100, 175), (-64, 148), (64, 148), (100, 175), (82, 350), (-82, 350)], shirt)
    c.rect(-104, 160, 104, 230, shirt, r=40)
    c.ellipse(-38, 132, 38, 168, Y["sh"])
    c.poly([(-40, 140), (0, 178), (-30, 196), (-52, 156)], shirt_sh)          # collar
    c.poly([(40, 140), (0, 178), (30, 196), (52, 156)], shirt_sh)
    c.line([(0, 180), (0, 340)], shirt_sh, 3)
    for i in range(4):
        c.circle(0, 200 + i * 38, 4, (180, 180, 190))
    c.rect(-84, 332, 84, 350, (30, 30, 40), r=8)                              # belt
    for s in (-1, 1):
        c.rect(s * 108 - 24, 170, s * 108 + 24, 340, shirt, r=22)
        c.rect(s * 108 - 22, 330, s * 108 + 22, 352, shirt_sh, r=6)            # cuffs
        c.circle(s * 108, 370, 20, Y["skin"])
    youssef_head(c)


# ============================================================================
# 2) AM DAHSHAN (café owner, blind, sixties)
# ============================================================================
D = dict(skin=(176, 118, 84), sh=(148, 94, 64), hi=(196, 140, 104),
         hair=(214, 210, 204), cap=(244, 236, 220), cap_sh=(212, 200, 180),
         gal=(122, 78, 52), gal_sh=(96, 58, 38), glasses=(20, 16, 22))


def dahshan_head(c, expr="neutral", blink=0.0, mouth=0.0, look=0.0, glasses=True):
    k = D
    c.rect(-34, 70, 34, 150, k["sh"])
    for s in (-1, 1):
        c.ellipse(s * 74 - 17, -14, s * 74 + 17, 44, k["sh"])
        c.ellipse(s * 74 - 9, -6, s * 74 + 9, 36, k["skin"])
        c.ellipse(s * 72 - 14, -60, s * 72 + 10, 0, k["hair"])        # grey sides
    c.ellipse(-74, -104, 74, 120, k["skin"])
    c.ellipse(-66, 0, 66, 124, k["skin"])
    # wrinkles: forehead + smile lines
    for i in range(3):
        c.arc(-40, -80 + i * 11, 40, -40 + i * 11, 210, 330, k["sh"], 3)
    for s in (-1, 1):
        c.line([(s * 22, 30), (s * 34, 60), (s * 30, 84)], k["sh"], 3)
    # white stubble + thick white moustache
    c.poly(_oval_pts(66, 120, 4, 15, 165) + _oval_pts(48, 92, 4, 165, 15), (230, 226, 220, 90))
    nose(c, k["sh"], k["hi"], 1.1)
    mouth_shape(c, expr, mouth, y=66, lip=(160, 100, 84), line=(110, 60, 50))
    c.poly([(-34, 58), (-12, 46), (0, 50), (12, 46), (34, 58), (30, 66), (0, 58), (-30, 66)], k["hair"])
    brows(c, expr, k["hair"], y=-48, thick=10)
    # blind: round dark glasses, the eyes never show
    if glasses:
        rx_glasses(c, frame=(60, 44, 36), lens=k["glasses"], round_=True)
    else:                                   # glasses off: closed, peaceful eyes
        for sd in (-1, 1):
            c.arc(sd * 34 - 18, -22, sd * 34 + 18, -2, 20, 160, (90, 56, 40), 4)
    # taqiya (skull cap)
    c.poly(_oval_pts(76, 70, -70, 180, 360) + [(76, -70), (-76, -70)], k["cap"])
    c.rect(-78, -78, 78, -64, k["cap_sh"], r=6)
    for i in range(-3, 4):
        c.circle(i * 20, -104, 3, k["cap_sh"])


def dahshan_body(c, pose="stand", t=0.0):
    k = D
    c.rect(-50, 560, -6, 586, (90, 60, 40), r=10)                     # sandals
    c.rect(6, 560, 50, 586, (90, 60, 40), r=10)
    c.poly([(-92, 170), (92, 170), (120, 568), (-120, 568)], k["gal"])  # galabeya
    c.rect(-100, 156, 100, 240, k["gal"], r=40)
    c.poly([(-10, 150), (10, 150), (4, 260), (-4, 260)], k["gal_sh"])   # placket
    c.ellipse(-36, 134, 36, 166, k["sh"])
    for s in (-1, 1):
        c.poly([(s * 96, 172), (s * 132, 200), (s * 140, 380), (s * 100, 380)], k["gal"])
        c.circle(s * 122, 392, 20, k["skin"])
    # cane (wood) in the right hand
    c.rect(124, 300, 136, 586, (150, 100, 60), r=6)
    c.arc(100, 280, 140, 320, 180, 360, (150, 100, 60), 12)
    dahshan_head(c)


# ============================================================================
# 3) NAWARA (10-year-old girl at the traffic light)
# ============================================================================
N = dict(skin=(196, 136, 96), sh=(168, 110, 74), hi=(214, 160, 120),
         hair=(40, 26, 22), hair_hi=(70, 50, 44), ribbon=(255, 170, 0),
         dress=(60, 96, 150), dress_sh=(44, 72, 118), shirt=(244, 240, 230))


def nawara_head(c, expr="neutral", blink=0.0, mouth=0.0, look=0.0):
    k = N
    c.rect(-26, 70, 26, 140, k["sh"])
    # two puffy braids with ribbons
    for s in (-1, 1):
        c.ellipse(s * 92 - 30, -30, s * 92 + 30, 60, k["hair"])
        c.ellipse(s * 96 - 20, 50, s * 96 + 20, 110, k["hair"])
        c.poly([(s * 76, -10), (s * 112, -26), (s * 108, 14)], k["ribbon"])
        c.poly([(s * 76, -10), (s * 112, 10), (s * 96, 22)], k["ribbon"])
        c.circle(s * 78, -8, 9, k["ribbon"])
    c.ellipse(-90, -130, 90, 20, k["hair"])
    for s in (-1, 1):
        c.ellipse(s * 72 - 13, -4, s * 72 + 13, 34, k["sh"])
    c.ellipse(-74, -100, 74, 104, k["skin"])                          # round face
    c.poly([(-80, -60), (-60, -112), (0, -126), (60, -112), (80, -60), (50, -70), (20, -56),
            (0, -70), (-24, -54), (-52, -68)], k["hair"])               # bangs
    c.arc(-40, -118, 30, -70, 200, 300, k["hair_hi"], 4)
    for s in (-1, 1):                                                  # cheeks + freckles
        c.ellipse(s * 48 - 14, 12, s * 48 + 14, 30, (230, 120, 100, 70))
        for j in range(3):
            c.circle(s * (40 + j * 7), 8 + (j % 2) * 5, 1.8, k["sh"])
    brows(c, expr, k["hair"], y=-46, thick=7, span=(14, 52))
    eyes(c, expr, blink, look, size=1.25, dx=32, y=-10, iris=(60, 34, 20))
    c.ellipse(-8, 24, 8, 36, k["sh"])
    mouth_shape(c, expr, mouth, y=56, lip=(200, 110, 100), line=(130, 60, 56), w=13)


def nawara_body(c, pose="stand", t=0.0):
    k = N
    for s in (-1, 1):
        c.rect(s * 22 - 14, 300, s * 22 + 14, 430, k["skin"], r=12)
        c.rect(s * 22 - 20, 420, s * 22 + 24, 446, (40, 36, 44), r=10)
    c.poly([(-62, 150), (62, 150), (88, 320), (-88, 320)], k["dress"])   # school pinafore
    c.rect(-50, 136, 50, 180, k["shirt"], r=16)
    c.rect(-46, 160, 46, 200, k["dress"])
    c.rect(-88, 306, 88, 320, k["dress_sh"], r=6)
    for s in (-1, 1):
        c.rect(s * 72 - 16, 150, s * 72 + 16, 270, k["shirt"], r=16)
        c.circle(s * 72, 278, 16, k["skin"])
    # backpack straps + tissue box in hand
    c.rect(-48, 140, -36, 230, (150, 70, 50), r=4)
    c.rect(36, 140, 48, 230, (150, 70, 50), r=4)
    c.rect(-112, 262, -40, 304, (240, 236, 228), r=6)
    c.rect(-100, 256, -54, 266, (250, 250, 255), r=4)
    c.line([(-104, 284), (-48, 284)], (120, 170, 220), 4)
    nawara_head(c)


# ============================================================================
# 4) BARAI (the landlord)
# ============================================================================
B = dict(skin=(200, 142, 104), sh=(170, 112, 78), hi=(222, 170, 132),
         hair=(60, 56, 60), stache=(20, 16, 18), suit=(110, 62, 150), suit_sh=(80, 42, 112),
         suit_hi=(150, 100, 190), shirt=(250, 236, 200), tie=(255, 196, 40))


def barai_head(c, expr="neutral", blink=0.0, mouth=0.0, look=0.0):
    k = B
    c.rect(-44, 70, 44, 150, k["sh"])
    for s in (-1, 1):
        c.ellipse(s * 86 - 17, -10, s * 86 + 17, 44, k["sh"])
        c.ellipse(s * 86 - 9, -2, s * 86 + 9, 36, k["skin"])
    for s in (-1, 1):                                                  # grey sides
        c.ellipse(s * 80 - 18, -62, s * 80 + 18, 6, (120, 116, 120))
    c.ellipse(-86, -110, 86, 112, k["skin"])                          # round wide face
    c.ellipse(-60, 70, 60, 132, k["skin"])                            # double chin
    c.arc(-46, 88, 46, 128, 20, 160, k["sh"], 4)
    for i in range(3):                                                 # comb-over strands
        c.arc(-66, -110 + i * 9, 58, -30 + i * 9, 205, 330, k["hair"], 4)
    c.ellipse(-34, -100, 2, -80, (255, 255, 255, 70))                 # shiny bald head
    brows(c, expr, k["stache"], y=-46, thick=11, span=(14, 62))
    eyes(c, expr, blink, look, size=0.85, dx=36, iris=(50, 30, 20))
    for s in (-1, 1):
        c.arc(s * 36 - 16, -2, s * 36 + 16, 14, 20, 160, k["sh"], 3)   # eye bags
    nose(c, k["sh"], k["hi"], 1.2)
    mouth_shape(c, expr, mouth, y=74, lip=(170, 100, 90), line=(110, 50, 46), w=20, gold_tooth=True)
    # thick dyed moustache, turned up at the ends
    c.poly([(-46, 64), (-30, 52), (-8, 54), (0, 58), (8, 54), (30, 52), (46, 64), (52, 56),
            (40, 70), (0, 66), (-40, 70), (-52, 56)], k["stache"])


def barai_body(c, pose="stand", t=0.0):
    k = B
    for s in (-1, 1):
        c.rect(s * 34 - 28, 360, s * 34 + 28, 560, k["suit"], r=14)
        c.rect(s * 34 - 34, 548, s * 34 + 36, 580, (30, 24, 28), r=12)
        c.rect(s * 34 - 30, 552, s * 34 - 4, 560, (255, 255, 255, 120), r=4)
    c.ellipse(-130, 150, 130, 420, k["suit"])                          # big belly, suit too large
    c.poly([(-40, 150), (40, 150), (16, 300), (-16, 300)], k["shirt"])
    c.poly([(-8, 160), (8, 160), (14, 290), (0, 306), (-14, 290)], k["tie"])
    c.poly([(-40, 150), (-6, 300), (-60, 220)], k["suit_hi"])           # shiny lapels
    c.poly([(40, 150), (6, 300), (60, 220)], k["suit_hi"])
    c.arc(-120, 170, 60, 400, 200, 260, (255, 255, 255, 60), 6)
    for s in (-1, 1):
        c.poly([(s * 110, 190), (s * 150, 230), (s * 160, 420), (s * 116, 420)], k["suit"])
        c.circle(s * 138, 432, 22, k["skin"])
    # gold prayer beads hanging from the left hand
    for i in range(9):
        c.circle(-138 + math.sin(i * 0.7) * 10, 456 + i * 10, 5, B["tie"])
    barai_head(c)


# ============================================================================
# 5) WANAS (the pharmacist of «بكرة أحسن», writes unsigned letters at night)
# ============================================================================
WN = dict(skin=(208, 150, 112), sh=(178, 120, 86), hi=(226, 176, 140),
          hijab=(38, 150, 140), hijab_d=(26, 112, 106), hijab_hi=(90, 190, 176),
          coat=(246, 246, 242), coat_sh=(214, 216, 214), dress=(30, 92, 96), pin=(255, 170, 0))


def wanas_head(c, expr="neutral", blink=0.0, mouth=0.0, look=0.0):
    k = WN
    # hijab: back drape down to the shoulders
    c.ellipse(-104, -156, 104, 100, k["hijab"])
    c.poly([(-104, 10), (104, 10), (128, 170), (-128, 170)], k["hijab"])
    c.poly([(-70, 80), (70, 80), (96, 170), (-96, 170)], k["hijab_d"])     # wrap under the chin
    c.ellipse(-64, -96, 64, 110, k["skin"])                                # oval face
    # hijab band framing the face + soft folds
    c.arc(-74, -108, 74, 122, 180, 360, k["hijab_d"], 10)
    c.arc(-96, -146, 96, 60, 200, 340, k["hijab_hi"], 4)
    c.arc(-80, 70, 80, 150, 20, 160, k["hijab_hi"], 3)
    c.circle(-62, 74, 8, k["pin"]); c.circle(-62, 74, 3.5, (255, 240, 190))   # brooch pin
    brows(c, expr, (40, 26, 24), y=-44, thick=6, span=(12, 52))
    eyes(c, expr, blink, look, size=1.08, dx=30, y=-10, iris=(92, 52, 28))
    if blink < 0.5:                                                        # kohl wings
        for sd in (-1, 1):
            c.line([(sd * 48, -12), (sd * 58, -20)], (26, 20, 24), 3)
            c.line([(sd * 14, -2), (sd * 46, -2)], (60, 40, 40, 120), 2)
    nose(c, k["sh"], k["hi"], 0.85)
    mouth_shape(c, expr, mouth, y=58, lip=(206, 104, 112), line=(140, 60, 66), w=14)
    c.circle(30, 40, 3, (90, 50, 40))                                      # beauty mark


def wanas_body(c, pose="stand", t=0.0):
    k = WN
    c.rect(-46, 556, -6, 580, (60, 40, 50), r=10)
    c.rect(6, 556, 46, 580, (60, 40, 50), r=10)
    c.poly([(-70, 300), (70, 300), (96, 562), (-96, 562)], k["dress"])     # long dress
    c.poly([(-94, 176), (94, 176), (112, 470), (-112, 470)], k["coat"])     # pharmacist coat
    c.rect(-100, 156, 100, 250, k["coat"], r=40)
    c.poly([(-30, 160), (0, 250), (30, 160), (10, 340), (-10, 340)], k["dress"])
    c.poly([(-30, 160), (-6, 250), (-52, 210)], k["coat_sh"])
    c.poly([(30, 160), (6, 250), (52, 210)], k["coat_sh"])
    c.line([(0, 250), (0, 470)], k["coat_sh"], 3)
    c.rect(36, 300, 84, 350, k["coat_sh"], r=6)                             # pocket + pens
    c.rect(46, 280, 52, 312, (40, 90, 200), r=2); c.rect(60, 284, 66, 312, (38, 150, 140), r=2)
    for s in (-1, 1):
        c.poly([(s * 94, 180), (s * 128, 210), (s * 132, 400), (s * 96, 400)], k["coat"])
        c.circle(s * 114, 410, 18, k["skin"])
    # an unsigned envelope in her left hand
    c.rect(-176, 380, -100, 432, (246, 230, 200), r=4)
    c.poly([(-176, 380), (-100, 380), (-138, 408)], (226, 206, 172))
    c.circle(-138, 408, 6, k["pin"])
    wanas_head(c)


# ============================================================================
# 6) KAHRAMAN (the cat), clearer: rim light, slit pupils, whiskers
# ============================================================================
def kahraman(c, blink=0.0, rim=(92, 80, 150)):
    """(0,0) = bottom centre. Rim colour keeps her visible on dark scenes."""
    cat, eye, pupil = (14, 12, 22), (255, 176, 20), (20, 10, 8)

    def silhouette(col, g):
        c.ellipse(-56 - g, -110 - g, 56 + g, 0 + g, col)
        c.ellipse(-42 - g, -170 - g, 42 + g, -88 + g, col)
        c.poly([(-40 - g, -140), (-36 - g, -196 - g), (-6, -160)], col)
        c.poly([(40 + g, -140), (36 + g, -196 - g), (6, -160)], col)
        c.arc(14 - g, -80 - g, 108 + g, 0 + g, 300, 90, col, 15 + 2 * g)
        c.ellipse(-46 - g, -16 - g, -12 + g, 4 + g, col)
        c.ellipse(12 - g, -16 - g, 46 + g, 4 + g, col)
    silhouette(rim, 4)
    silhouette(cat, 0)
    c.poly([(-32, -146), (-30, -182), (-14, -158)], (90, 50, 70))
    c.poly([(32, -146), (30, -182), (14, -158)], (90, 50, 70))
    h = 10 * (1 - blink)
    for s in (-1, 1):
        if h > 1.5:
            c.ellipse(s * 17 - 10, -132 - h, s * 17 + 10, -132 + h, eye)
            c.ellipse(s * 17 - 2.5, -132 - h * 0.85, s * 17 + 2.5, -132 + h * 0.85, pupil)
            c.circle(s * 17 + 4, -137, 2.2, (255, 255, 255))
        else:
            c.line([(s * 17 - 9, -132), (s * 17 + 9, -132)], eye, 3)
    c.poly([(-6, -118), (6, -118), (0, -110)], (220, 130, 150))
    for s in (-1, 1):
        for j in (-1, 0, 1):
            c.line([(s * 14, -112 + j * 4), (s * 52, -118 + j * 9)], (200, 196, 220, 170), 2)


# ============================================================================
# HASSAN (Youssef's late father, flashbacks only)
# ============================================================================
_HASSAN = dict(hair=(118, 112, 120), hair_hi=(160, 154, 162), brow=(70, 64, 70), beard=(110, 104, 110),
               skin=(206, 152, 116), sh=(176, 120, 88))


class _as_hassan:
    def __enter__(self):
        self.old = dict(Y)
        Y.update(_HASSAN)

    def __exit__(self, *a):
        Y.clear(); Y.update(self.old)


def hassan_head(c, expr="neutral", blink=0.0, mouth=0.0, look=0.0):
    with _as_hassan():
        youssef_head(c, expr, blink, mouth, look)
        for i in range(2):
            c.arc(-36, -70 + i * 10, 36, -40 + i * 10, 210, 330, Y["sh"], 3)
        c.poly([(-30, 54), (-10, 44), (0, 47), (10, 44), (30, 54), (26, 62), (0, 55), (-26, 62)], (100, 94, 100))


def hassan_body(c, pose="stand", t=0.0):
    with _as_hassan():
        youssef_body(c, pose, t)
        hassan_head(c)


# ============================================================================
# MAMOUN (Barai's son, back from 7 years in the Gulf)
# ============================================================================
M = dict(skin=(198, 142, 106), sh=(170, 114, 82), hi=(220, 168, 132), hair=(28, 22, 24), hair_hi=(56, 46, 50),
         beard=(34, 26, 28), jacket=(104, 112, 64), jacket_sh=(80, 88, 48), tee=(238, 236, 228), jeans=(52, 62, 86))


def mamoun_head(c, expr="neutral", blink=0.0, mouth=0.0, look=0.0):
    k = M
    c.rect(-34, 70, 34, 150, k["sh"])
    for s in (-1, 1):
        c.ellipse(s * 72 - 15, -8, s * 72 + 15, 40, k["sh"])
        c.ellipse(s * 72 - 8, 0, s * 72 + 8, 32, k["skin"])
    c.ellipse(-72, -106, 72, 116, k["skin"])
    # short neat hair, faded on the sides (Gulf barber style)
    c.ellipse(-76, -132, 76, -46, k["hair"])
    c.poly([(-76, -80), (-70, -40), (-60, -64), (60, -64), (70, -40), (76, -80)], k["hair"])
    for s in (-1, 1):
        c.poly([(s * 74, -60), (s * 64, -60), (s * 66, -10), (s * 74, -4)], (90, 72, 66))
    c.arc(-50, -128, 40, -70, 200, 320, k["hair_hi"], 5)
    # full short beard (darker, tidy)
    outer = _oval_pts(72, 112, 4, 6, 174)
    inner = _oval_pts(50, 86, 4, 174, 6)
    c.poly(outer + inner, k["beard"] + (200,))
    c.poly(_oval_pts(30, 30, 90, 0, 180) + [(-30, 90)], k["beard"] + (210,))
    c.poly([(-26, 54), (-8, 46), (0, 49), (8, 46), (26, 54), (22, 60), (0, 54), (-22, 60)], k["beard"])
    brows(c, expr, (24, 18, 20), y=-44, thick=11, span=(13, 60))          # thick brows like his father
    eyes(c, expr, blink, look, size=0.95)
    for s in (-1, 1):                                                       # tired eyes (long trip)
        c.arc(s * 34 - 16, -2, s * 34 + 16, 12, 20, 160, k["sh"], 3)
    nose(c, k["sh"], k["hi"], 1.15)                                         # Barai's nose
    mouth_shape(c, expr, mouth, y=64, lip=(184, 112, 98), line=(110, 54, 50))


def mamoun_body(c, pose="stand", t=0.0):
    k = M
    sway = math.sin(t * 2 * math.pi) * (12 if pose == "walk" else 0)
    for s in (-1, 1):
        c.rect(s * 30 - 22 + sway * s, 330, s * 30 + 22 + sway * s, 560, k["jeans"], r=14)
        c.rect(s * 30 - 30 + sway * s * 1.2, 548, s * 30 + 34 + sway * s * 1.2, 580, (60, 50, 44), r=12)
    c.poly([(-104, 176), (-66, 146), (66, 146), (104, 176), (96, 370), (-96, 370)], k["jacket"])   # travel jacket
    c.poly([(-36, 150), (36, 150), (24, 360), (-24, 360)], k["tee"])
    c.poly([(-40, 148), (-14, 230), (-58, 200)], k["jacket_sh"]); c.poly([(40, 148), (14, 230), (58, 200)], k["jacket_sh"])
    c.ellipse(-36, 132, 36, 166, k["sh"])
    c.rect(-70, 150, -56, 300, (50, 44, 40), r=5)                           # backpack strap
    c.rect(40, 300, 84, 330, k["jacket_sh"], r=6)                           # boarding pass in the pocket
    c.rect(48, 280, 78, 304, (250, 250, 245), r=3)
    for s in (-1, 1):
        c.rect(s * 110 - 24, 172, s * 110 + 24, 360, k["jacket"], r=22)
        c.circle(s * 110, 372, 20, k["skin"])
    mamoun_head(c)


def suitcase(c, phase=0.0):
    c.rect(-70, -260, 70, 0, (60, 70, 96), r=16)
    for x in (-36, 0, 36):
        c.line([(x, -250), (x, -10)], (48, 56, 80), 4)
    c.rect(-10, -330, 10, -260, (120, 120, 130), r=4); c.rect(-34, -340, 34, -322, (120, 120, 130), r=6)
    c.rect(-60, -200, 60, -170, (255, 196, 40), r=4)                         # airline tag
    c.circle(-50, 6, 10, (30, 28, 36)); c.circle(50, 6, 10, (30, 28, 36))


# ============================================================================
# 8) SHEHATA (the ironer of «مكوجي الكرامة», ep 04)
# ============================================================================
SH = dict(skin=(170, 112, 80), sh=(140, 88, 60), hi=(192, 136, 100), hair=(226, 222, 214),
          vest=(236, 232, 220), vest_sh=(206, 200, 186), pants=(70, 74, 92), towel=(90, 150, 170))


def shehata_head(c, expr="neutral", blink=0.0, mouth=0.0, look=0.0):
    k = SH
    c.rect(-30, 70, 30, 150, k["sh"])
    for s in (-1, 1):
        c.ellipse(s * 70 - 16, -10, s * 70 + 16, 42, k["sh"])
        c.ellipse(s * 70 - 8, -2, s * 70 + 8, 34, k["skin"])
    c.ellipse(-68, -112, 68, 116, k["skin"])                 # long thin face, bald crown
    c.arc(-40, -110, 30, -60, 200, 300, k["hi"], 6)          # shine on the bald head
    for s in (-1, 1):                                        # white hair on the sides only
        _curls(c, s * 64, -30, 14, 34, 10, 6, 11, 31 + s, k["hair"])
    for i in range(2):                                       # forehead lines
        c.arc(-36, -84 + i * 12, 36, -48 + i * 12, 210, 330, k["sh"], 3)
    for s in (-1, 1):                                        # deep smile lines
        c.line([(s * 26, 34), (s * 40, 62), (s * 34, 88)], k["sh"], 3)
    nose(c, k["sh"], k["hi"], 1.2)
    mouth_shape(c, expr, mouth, y=68, lip=(150, 92, 78), line=(100, 56, 46))
    c.poly([(-38, 56), (-14, 44), (0, 50), (14, 44), (38, 56), (34, 64), (0, 56), (-34, 64)], k["hair"])
    brows(c, expr, k["hair"], y=-46, thick=9)
    eyes(c, expr, blink, look, size=0.85, iris=(60, 40, 30))
    for s in (-1, 1):                                        # half-moon reading glasses
        c.arc(s * 32 - 22, -4, s * 32 + 22, 26, 0, 180, (170, 136, 60), 4)
        c.line([(s * 10, 11), (s * 54, 11)], (170, 136, 60), 3)
    c.arc(-10, 2, 10, 18, 200, 340, (170, 136, 60), 3)


def shehata_body(c, pose="stand", t=0.0):
    k = SH
    sway = math.sin(t * 2 * math.pi) * (10 if pose == "walk" else 0)
    for s in (-1, 1):
        c.rect(s * 28 - 20 + sway * s, 330, s * 28 + 20 + sway * s, 560, k["pants"], r=12)
        c.rect(s * 28 - 26 + sway * s, 552, s * 28 + 30 + sway * s, 578, (70, 50, 40), r=10)
    for s in (-1, 1):
        c.rect(s * 104 - 18, 180, s * 104 + 18, 350, k["skin"], r=18)     # thin bare arms
        c.circle(s * 104, 362, 19, k["skin"])
    c.poly([(-84, 176), (84, 176), (90, 370), (-90, 370)], k["vest"])      # sleeveless undershirt
    for s in (-1, 1):
        c.rect(s * 62 - 12, 146, s * 62 + 12, 190, k["vest"], r=4)
    c.ellipse(-34, 132, 34, 172, k["sh"])
    c.poly([(-90, 172), (-44, 160), (-36, 270), (-80, 290)], k["towel"])  # towel on the shoulder
    c.rect(-88, 340, 88, 360, (50, 50, 60), r=6)
    shehata_head(c)


# registry used by the sheets and the animation engine
CAST = {
    "youssef": dict(name="يوسف", head=youssef_head, body=youssef_body, scale=1.0),
    "dahshan": dict(name="عم دهشان", head=dahshan_head, body=dahshan_body, scale=1.0),
    "nawara": dict(name="نوّارة", head=nawara_head, body=nawara_body, scale=0.8),
    "barai": dict(name="برعي", head=barai_head, body=barai_body, scale=1.0),
    "wanas": dict(name="وَنَس", head=wanas_head, body=wanas_body, scale=0.95),
    "mamoun": dict(name="مأمون", head=mamoun_head, body=mamoun_body, scale=1.0),
    "shehata": dict(name="عم شحاتة", head=shehata_head, body=shehata_body, scale=0.95),
}
