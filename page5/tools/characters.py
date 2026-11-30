"""Character rigs, flat 2D. Each draw_* takes a Canvas already positioned with
.at(x, y, scale) where (0, 0) is the centre of the face.

Youssef is drawn from the reference photo: voluminous tight black curls,
full rounded afro (no fade), thick straight brows, brown eyes, warm tan skin,
clean-shaven, prescription glasses, slim jaw, black crew-neck tee.
"""
import math
import random

SKIN = (214, 160, 122)
SKIN_SH = (184, 128, 94)
SKIN_HI = (230, 182, 146)
HAIR = (22, 18, 26)
HAIR_HI = (48, 40, 54)
FADE = (120, 96, 86)
BROW = (26, 20, 24)
EYE_W = (250, 244, 236)
IRIS = (78, 44, 26)
BEARD = (34, 26, 30)
LIP = (176, 104, 92)
TEE = (30, 28, 36)
TEE_SH = (18, 16, 24)
JEANS = (46, 58, 90)
SHOE = (240, 236, 228)
TEAR = (150, 210, 255)


def _curls(c, cx, cy, rx, ry, n, rmin, rmax, seed, fill, hi=None):
    rnd = random.Random(seed)
    for i in range(n):
        a = rnd.uniform(0, 2 * math.pi)
        rr = math.sqrt(rnd.uniform(0, 1))
        x, y = cx + math.cos(a) * rx * rr, cy + math.sin(a) * ry * rr
        r = rnd.uniform(rmin, rmax)
        c.circle(x, y, r, fill)
        if hi and rnd.random() < 0.55:
            c.arc(x - r * 0.7, y - r * 0.7, x + r * 0.7, y + r * 0.7, 200, 320, hi, 3)


def youssef_head(c, expr="neutral", blink=0.0, mouth=0.0, look=0.0, glasses=True):
    """expr: neutral | smile | sad | shock | angry | cry.
    blink 0..1 closes the eyes; mouth 0..1 opens the mouth (lip-sync); look -1..1 moves the irises."""
    # neck
    c.rect(-34, 70, 34, 150, SKIN_SH)
    # full curly afro: big round mass that also covers the sides (no fade)
    c.ellipse(-122, -205, 122, 30, HAIR)
    for i in range(30):
        a = math.pi * (0.55 + 1.9 * i / 29)
        x, y = math.cos(a) * 118, -88 + math.sin(a) * 112
        if y > 30:
            continue
        r = 17 + (i * 7 % 5) * 1.8
        c.circle(x, y, r, HAIR)
        c.arc(x - r * 0.6, y - r * 0.6, x + r * 0.6, y + r * 0.6, 200, 330, HAIR_HI, 3)
    _curls(c, -100, -10, 22, 40, 10, 12, 18, 3, HAIR, HAIR_HI)
    _curls(c, 100, -10, 22, 40, 10, 12, 18, 5, HAIR, HAIR_HI)
    # ears
    for s in (-1, 1):
        c.ellipse(s * 72 - 16, -10, s * 72 + 16, 42, SKIN_SH)
        c.ellipse(s * 72 - 9, -2, s * 72 + 9, 34, SKIN)
    # face: slim and long, smooth jaw
    c.ellipse(-72, -105, 72, 104, SKIN)
    c.ellipse(-63, -10, 63, 122, SKIN)
    # soft cheekbone shading (gives a sharper, more handsome face)
    for sd in (-1, 1):
        c.poly([(sd * 70, 0), (sd * 52, 30), (sd * 40, 72), (sd * 60, 60), (sd * 72, 20)], (184, 128, 94, 70))
    # curls falling over the temples (hair reaches the sides)
    for s in (-1, 1):
        for (x, y, r) in ((70, -62, 16), (78, -36, 14), (80, -12, 12)):
            c.circle(s * x, y, r, HAIR)
            c.arc(s * x - r * 0.6, y - r * 0.6, s * x + r * 0.6, y + r * 0.6, 200, 330, HAIR_HI, 3)
    # hair top: cloud of tight curls + heavy fringe falling to the brows
    _curls(c, 0, -118, 100, 66, 80, 14, 22, 7, HAIR, HAIR_HI)
    _curls(c, 0, -86, 80, 16, 26, 13, 19, 11, HAIR, HAIR_HI)
    # bumpy curly silhouette around the outline
    for i in range(22):
        a = math.pi * (0.92 + 1.16 * i / 21)
        x, y = math.cos(a) * 104, -112 + math.sin(a) * 84
        r = 16 + (i * 7 % 5) * 1.6
        c.circle(x, y, r, HAIR)
        c.arc(x - r * 0.6, y - r * 0.6, x + r * 0.6, y + r * 0.6, 200, 330, HAIR_HI, 3)
    for i, x in enumerate((-56, -36, -16, 6, 26, 46, 62)):
        y = -72 + (6 if i % 2 else 0)
        c.circle(x, y, 12, HAIR)
        c.arc(x - 8, y - 8, x + 8, y + 8, 20, 160, HAIR_HI, 3)
    # eyebrows: thick and straight, expression tilts them
    tilt = {"neutral": 0, "smile": -2, "sad": 10, "shock": -6, "angry": -12, "cry": 12}[expr]
    lift = {"shock": -10, "sad": -2, "cry": -2}.get(expr, 0)
    for s in (-1, 1):
        inner, outer = s * 12, s * 60
        mid = s * 38
        b = -2 + lift
        c.poly([(inner, -44 + b - tilt), (mid, -49 + b - tilt * 0.4), (outer, -45 + b),
                (outer + s * 3, -39 + b), (mid, -37 + b - tilt * 0.4), (inner, -31 + b - tilt)], (14, 10, 14))

    # eyes
    open_ = max(0.0, 1.0 - blink)
    if expr == "smile":
        open_ *= 0.75
    for s in (-1, 1):
        ex = s * 34
        h = 12 * open_
        if h < 2:
            c.line([(ex - 16, -12), (ex + 16, -12)], BROW, 3)
            continue
        c.ellipse(ex - 18, -12 - h, ex + 18, -12 + h, EYE_W)
        ir = min(9.5, h)
        c.circle(ex + look * 5, -12, ir, IRIS)
        c.circle(ex + look * 5 + 3, -15, 2.4, (255, 255, 255))
        c.line([(ex - 19, -12 - h * 0.5), (ex, -12 - h - 1), (ex + 19, -12 - h * 0.5)], BROW, 4)
        if expr in ("sad", "cry"):
            c.line([(ex - 12, -12 + h + 4), (ex + 12, -12 + h + 4)], (170, 120, 100), 2)

    # nose: straight bridge, defined tip
    c.poly([(2, -14), (6, -14), (10, 30), (4, 32)], (184, 128, 94, 170))
    c.ellipse(-13, 28, 14, 42, (184, 128, 94, 200))
    c.ellipse(-8, 26, 8, 36, SKIN_HI)

    # mouth
    my = 62
    if expr == "shock" or mouth > 0.55:
        o = 12 + 10 * max(mouth, 0.6 if expr == "shock" else 0)
        c.ellipse(-12, my - 4, 12, my + o, (70, 26, 30))
    elif expr == "smile":
        c.poly([(-22, my), (22, my), (14, my + 14), (-14, my + 14)], (70, 26, 30))
        c.rect(-18, my, 18, my + 5, (250, 246, 240))
    elif expr in ("sad", "cry"):
        c.arc(-18, my + 2, 18, my + 26, 200, 340, LIP, 5)
    elif expr == "angry":
        c.rect(-18, my - 2, 18, my + 6, (70, 26, 30), r=3)
    else:
        if mouth > 0.1:
            c.ellipse(-16, my - 3, 16, my + 4 + 14 * mouth, (70, 26, 30))
        else:
            c.ellipse(-14, my - 1, 14, my + 10, (196, 128, 112))
            c.line([(-17, my), (0, my + 2), (17, my)], (120, 60, 56), 4)

    if glasses:
        frame = (24, 20, 26)
        for sd in (-1, 1):
            ex = sd * 34
            c.rect(ex - 28, -32, ex + 28, 6, None, r=13, outline=frame, width=4.5)
            c.line([(ex + 12, -26), (ex + 20, -18)], (255, 255, 255, 120), 3)
            c.line([(sd * 62, -22), (sd * 74, -18)], frame, 4)
        c.arc(-8, -24, 8, -8, 200, 340, frame, 4)

    if expr == "cry":
        for s in (-1, 1):
            c.ellipse(s * 40 - 5, 2, s * 40 + 5, 22, TEAR)


def youssef_body(c, pose="stand", t=0.0):
    """Full figure. Call with c.at(x, y_of_face_centre, k). t drives walk/idle."""
    sway = math.sin(t * 2 * math.pi) * (10 if pose == "walk" else 1.5)
    # legs
    for s in (-1, 1):
        off = sway * s if pose == "walk" else 0
        c.rect(s * 30 - 22 + off, 330, s * 30 + 22 + off, 560, JEANS, r=14)
        c.rect(s * 30 - 30 + off * 1.2, 548, s * 30 + 34 + off * 1.2, 580, SHOE, r=12)
    # torso: black crew-neck tee
    c.poly([(-100, 175), (-64, 148), (64, 148), (100, 175), (82, 350), (-82, 350)], TEE)
    c.rect(-104, 160, 104, 230, TEE, r=40)
    c.ellipse(-40, 132, 40, 168, SKIN_SH)
    c.arc(-44, 128, 44, 176, 0, 180, TEE_SH, 6)
    c.rect(-92, 330, 92, 350, TEE_SH, r=8)
    # arms
    for s in (-1, 1):
        sw = -sway * s if pose == "walk" else 0
        c.rect(s * 108 - 24, 170, s * 108 + 24, 260, TEE, r=22)
        c.rect(s * 108 - 18 + sw * 0.3, 250, s * 108 + 18 + sw * 0.6, 370, SKIN, r=18)
        c.circle(s * 108 + sw * 0.6, 376, 20, SKIN)
    youssef_head(c, "neutral")


def kahraman(c, blink=0.0):
    """The cat, the same silhouette as the logo. (0,0) = bottom centre."""
    cat, eye = (10, 8, 18), (255, 170, 0)
    c.ellipse(-48, -100, 48, 0, cat)
    c.ellipse(-36, -148, 36, -80, cat)
    c.poly([(-34, -126), (-30, -168), (-8, -144)], cat)
    c.poly([(34, -126), (30, -168), (8, -144)], cat)
    h = 7 * (1 - blink)
    for s in (-1, 1):
        if h > 1.5:
            c.ellipse(s * 15 - 7, -116 - h, s * 15 + 7, -116 + h, eye)
        else:
            c.line([(s * 15 - 7, -116), (s * 15 + 7, -116)], eye, 2)
    c.arc(10, -70, 90, -4, 300, 90, cat, 13)
