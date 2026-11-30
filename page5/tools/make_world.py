"""The world of «حارة ٨ بِت»: the alley by day and by night, the shop signs,
and a satirical GPS map of a place that does not exist.
Run: python3 page5/tools/make_world.py
"""
import math
import random
from style import Canvas, NIGHT, DAY, ROOT
from characters import kahraman

OUT = ROOT / "assets/world"
OUT.mkdir(parents=True, exist_ok=True)

# shops of the alley: (name, owner/what, tagline)
SHOPS = [
    ("قهوة «اللي هييجي»", "قهوة عم دهشان", "الشاي جاهز… للي جاي"),
    ("عمارة «البركة»", "ملك برعي", "للإيجار… بس مش ليك"),
    ("صالون «شعرة معاوية»", "حلاق", "بنقصّ… وبنصالح"),
    ("صيانة «القلب المكسور»", "موبايلات", "بنصلّح الشاشة… مش اللي جواك"),
    ("بقالة «الحمد لله على كده»", "بقالة", "الشُّكُك ممنوع… إلا لنوّارة"),
    ("فرن «العيش والملح»", "فرن بلدي", "الرغيف بفلوس… والعِشرة ببلاش"),
    ("مكوجي «الكرامة»", "مكوجي", "بنكوي الهدوم… مش الناس"),
    ("صيدلية «بكرة أحسن»", "صيدلية", "مسكّن لكل حاجة… إلا الحنين"),
]

SKIN_BUILD = {
    "night": dict(far=(44, 37, 82), far2=(36, 30, 70), b1=(92, 60, 70), b2=(120, 64, 52), b3=(70, 62, 110),
                  trim=(150, 96, 70), win_off=(28, 22, 52), win_on=(255, 214, 102), win_on2=(255, 186, 80),
                  ground=(36, 30, 60), tile=(46, 40, 76), curb=(70, 60, 100), sign=(30, 24, 50),
                  sign_txt=(255, 214, 102), awning=(176, 84, 52), awning2=(230, 200, 150)),
    "day": dict(far=(236, 186, 140), far2=(226, 170, 124), b1=(232, 168, 128), b2=(206, 112, 72), b3=(196, 170, 200),
                trim=(250, 226, 190), win_off=(120, 150, 190), win_on=(170, 200, 230), win_on2=(150, 184, 220),
                ground=(214, 170, 130), tile=(200, 156, 118), curb=(170, 120, 96), sign=(250, 240, 220),
                sign_txt=(110, 50, 40), awning=(200, 102, 62), awning2=(255, 246, 214)),
}


def sky(c, mode):
    pal = NIGHT if mode == "night" else DAY
    bands = ([(20, 16, 40), (26, 21, 52), (34, 28, 66), (44, 36, 82)] if mode == "night"
             else [(250, 232, 196), (248, 222, 176), (246, 208, 156), (244, 196, 140)])
    for i, col in enumerate(bands):
        c.rect(0, i * 220, 1080, 1920, col)
    if mode == "night":
        rnd = random.Random(4)
        for _ in range(40):
            x, y = rnd.uniform(0, 1080), rnd.uniform(0, 700)
            c.circle(x, y, rnd.uniform(1.5, 3.5), pal["star"])
        c.circle(900, 210, 70, pal["moon"])                 # crescent: top-right, always
        c.circle(930, 190, 66, bands[0])
    else:
        c.circle(900, 210, 92, (255, 220, 120, 90))
        c.circle(900, 210, 70, pal["moon"])                 # sun: same corner
        for x, y, w in ((150, 180, 160), (420, 300, 120)):
            c.rect(x, y, x + w, y + 36, (255, 250, 240, 200), r=18)
            c.rect(x + 30, y - 22, x + w - 40, y + 20, (255, 250, 240, 200), r=20)


def skyline(c, k):
    rnd = random.Random(9)
    x = 0
    while x < 1080:
        w, h = rnd.randint(90, 170), rnd.randint(160, 360)
        c.rect(x, 900 - h, x + w, 1000, k["far2"])
        if rnd.random() < 0.5:                              # satellite dish
            c.ellipse(x + 20, 900 - h - 26, x + 50, 900 - h - 4, k["far"])
        if rnd.random() < 0.4:                              # water tank
            c.rect(x + w - 50, 900 - h - 30, x + w - 18, 900 - h, k["far"], r=6)
        x += w + rnd.randint(0, 10)
    # minaret + dome (Egyptian skyline)
    c.rect(170, 420, 214, 900, k["far"])
    c.rect(160, 520, 224, 540, k["far"], r=6)
    c.rect(162, 650, 222, 668, k["far"], r=6)
    c.poly([(170, 420), (214, 420), (192, 350)], k["far"])
    c.circle(192, 344, 7, k["far"])
    c.ellipse(240, 700, 420, 860, k["far"])
    c.rect(240, 780, 420, 900, k["far"])
    c.rect(326, 664, 334, 704, k["far"])


def arch_window(c, x, y, w, h, k, lit, mashrabiya=False, mode="night"):
    c.arch(x + w / 2, y + h, w / 2 + 7, k["trim"], top=y - 7)
    c.arch(x + w / 2, y + h, w / 2, k["win_on"] if lit else k["win_off"], top=y)
    if mashrabiya:                                          # wooden lattice
        wood = (110, 64, 40) if mode == "night" else (140, 84, 52)
        c.arch(x + w / 2, y + h, w / 2, wood, top=y)
        for i in range(1, 5):
            c.line([(x + 4, y + h * i / 5), (x + w - 4, y + h * i / 5)], k["win_on"] if lit else k["win_off"], 3)
            c.line([(x + w * i / 5, y + w / 2), (x + w * i / 5, y + h)], k["win_on"] if lit else k["win_off"], 3)
    elif lit:
        c.rect(x + w / 2 - 2, y + w / 2, x + w / 2 + 2, y + h, k["win_on2"])
    c.rect(x - 10, y + h, x + w + 10, y + h + 10, k["trim"], r=4)


def building(c, x0, x1, top, base, col, k, mode, seed, floors=4, roof=True):
    c.rect(x0, top, x1, base, col)
    c.rect(x0 - 8, top - 16, x1 + 8, top, k["trim"], r=6)
    rnd = random.Random(seed)
    fh = (base - 400 - top) / floors
    cols = max(2, int((x1 - x0) // 120))
    for f in range(floors):
        y = top + 40 + f * fh
        for i in range(cols):
            wx = x0 + (x1 - x0) * (i + 0.5) / cols - 30
            lit = mode == "night" and rnd.random() < 0.55
            arch_window(c, wx, y, 60, fh * 0.55, k, lit, mashrabiya=(rnd.random() < 0.2), mode=mode)
        if rnd.random() < 0.5:                              # balcony + laundry
            bx = x0 + 20
            c.rect(bx, y + fh * 0.62, bx + (x1 - x0) * 0.5, y + fh * 0.68, k["trim"], r=3)
            for j in range(5):
                c.line([(bx + 8 + j * 22, y + fh * 0.62), (bx + 8 + j * 22, y + fh * 0.75)], k["trim"], 3)
            c.line([(bx, y + fh * 0.6 - 30), (bx + (x1 - x0) * 0.5, y + fh * 0.6 - 24)], (200, 200, 210, 160), 2)
            for j, cc in enumerate([(240, 240, 240), (90, 140, 200), (255, 196, 40), (160, 110, 190)]):
                if rnd.random() < 0.8:
                    px = bx + 14 + j * 40
                    c.rect(px, y + fh * 0.6 - 28, px + 26, y + fh * 0.6 + 6, cc, r=4)
        if rnd.random() < 0.35:                             # AC unit
            ax = x1 - 70
            c.rect(ax, y + fh * 0.6, ax + 54, y + fh * 0.6 + 36, (210, 210, 214) if mode == "day" else (90, 86, 110), r=4)
    if roof:
        c.rect(x0 + 20, top - 70, x0 + 70, top - 16, k["trim"], r=6)       # water tank
        c.ellipse(x1 - 90, top - 70, x1 - 40, top - 30, k["trim"])          # dish
        c.line([(x1 - 65, top - 50), (x1 - 60, top - 16)], k["trim"], 4)


def sign(c, cx, cy, w, h, text, k, size=40):
    c.rect(cx - w / 2 - 6, cy - h / 2 - 6, cx + w / 2 + 6, cy + h / 2 + 6, k["trim"], r=14)
    c.rect(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, k["sign"], r=10)
    c.text(cx, cy, text, size=size, fill=k["sign_txt"])


def awning(c, x0, x1, y, k):
    n = int((x1 - x0) // 40)
    for i in range(n):
        col = k["awning"] if i % 2 == 0 else k["awning2"]
        c.poly([(x0 + i * 40, y), (x0 + (i + 1) * 40, y), (x0 + (i + 1) * 40 + 6, y + 60),
                (x0 + i * 40 + 6, y + 60)], col)
        c.circle(x0 + i * 40 + 26, y + 60, 20, col)


def lantern(c, x, y, mode, glow=True):
    c.line([(x, y - 60), (x, y - 20)], (60, 50, 80), 3)
    c.poly([(x - 22, y - 20), (x + 22, y - 20), (x + 12, y - 36), (x - 12, y - 36)], (120, 52, 36))
    c.rect(x - 22, y - 20, x + 22, y + 40, (255, 170, 0), r=8)
    c.rect(x - 12, y - 10, x + 12, y + 30, (255, 240, 190), r=6)
    c.poly([(x - 22, y + 40), (x + 22, y + 40), (x, y + 60)], (120, 52, 36))
    if mode == "night" and glow:
        c.circle(x, y + 10, 120, (255, 214, 102, 40))
        c.circle(x, y + 10, 70, (255, 214, 102, 50))


def string_lights(c, mode):
    for (x0, y0, x1, y1) in ((0, 620, 1080, 700), (0, 900, 1080, 860)):
        pts = [(x0 + (x1 - x0) * t / 20, y0 + (y1 - y0) * t / 20 + math.sin(math.pi * t / 20) * 70) for t in range(21)]
        c.line(pts, (60, 50, 80) if mode == "night" else (120, 80, 60), 3)
        for i, (x, y) in enumerate(pts[1:-1]):
            if mode == "night":
                c.circle(x, y + 10, 14, (255, 214, 102, 60))
                c.circle(x, y + 10, 7, (255, 220, 120) if i % 3 else (255, 170, 0))
            else:
                col = [(200, 102, 62), (255, 196, 40), (90, 140, 200), (160, 110, 190)][i % 4]
                c.poly([(x - 14, y + 2), (x + 14, y + 2), (x, y + 34)], col)    # bunting flags


def cafe(c, k, mode):
    # tables and three chairs in front of the café (one chair stays empty)
    for x in (110, 300):
        c.rect(x - 50, 1700, x + 50, 1712, (150, 100, 60), r=4)
        c.rect(x - 6, 1712, x + 6, 1800, (120, 80, 50))
        c.rect(x - 34, 1796, x + 34, 1806, (120, 80, 50), r=3)
        for j, tx in enumerate((x - 22, x + 4)):
            c.rect(tx, 1676, tx + 18, 1700, (250, 250, 250), r=4)                # tea glasses
            c.rect(tx + 2, 1682, tx + 16, 1698, (190, 90, 40), r=3)
            if mode == "night":
                c.line([(tx + 9, 1670), (tx + 4, 1648), (tx + 12, 1630)], (255, 255, 255, 90), 3)
    for x in (40, 190, 380):
        c.rect(x - 26, 1736, x + 26, 1748, (130, 84, 52), r=4)
        c.rect(x - 26, 1672, x - 16, 1748, (130, 84, 52), r=3)
        c.rect(x - 24, 1748, x - 18, 1830, (110, 70, 44))
        c.rect(x + 18, 1748, x + 24, 1830, (110, 70, 44))


def alley(mode):
    k = SKIN_BUILD[mode]
    pal = NIGHT if mode == "night" else DAY
    c = Canvas(1080, 1920, pal["sky"])
    sky(c, mode)
    skyline(c, k)
    string_lights(c, mode)
    # three front buildings
    building(c, -10, 380, 780, 1700, k["b1"], k, mode, 1)
    building(c, 380, 720, 600, 1700, k["b2"], k, mode, 2, floors=5)
    building(c, 720, 1090, 840, 1700, k["b3"], k, mode, 3)
    # Barai's building name plate under the roof
    sign(c, 550, 650, 250, 56, "عمارة البركة", k, size=36)
    sign(c, 560, 1330, 270, 54, "للإيجار… بس مش ليك", k, size=28)
    # centre: the brand arch gate into the alley
    gate_cx, base = 560, 1700
    c.arch(gate_cx, base, 130, pal["brick"], top=1380)
    c.arch(gate_cx, base, 98, (20, 16, 40) if mode == "night" else (120, 70, 60), top=1412)
    c.rect(gate_cx - 60, 1520, gate_cx + 60, base, pal["door"])
    c.poly([(gate_cx - 6, 1520), (gate_cx + 60, 1520), (gate_cx + 60, base), (gate_cx - 6, base)], pal["light"])
    c.circle(gate_cx - 40, 1610, 8, pal["accent"])                       # the red knob
    c.poly([(gate_cx - 6, base), (gate_cx + 60, base), (gate_cx + 150, 1920), (gate_cx - 60, 1920)],
           (255, 214, 102, 70) if mode == "night" else (255, 246, 214, 90))
    # left: the café
    c.rect(20, 1440, 360, 1700, (30, 24, 50) if mode == "night" else (110, 70, 54))
    c.rect(36, 1460, 344, 1700, (120, 70, 52) if mode == "night" else (170, 118, 90))
    for y in (1500, 1560):                                               # shelves of tea jars
        c.rect(50, y, 330, y + 8, (80, 46, 34))
        for j in range(7):
            c.rect(60 + j * 38, y - 34, 86 + j * 38, y, [(230, 200, 120), (200, 120, 70), (170, 200, 150)][j % 3], r=6)
    c.rect(50, 1610, 330, 1700, (90, 54, 40), r=6)                       # counter
    c.rect(220, 1586, 250, 1610, (200, 200, 210), r=4)                   # samovar/kettle
    if mode == "night":
        c.circle(190, 1470, 60, (255, 214, 102, 45))
    awning(c, 0, 380, 1380, k)
    sign(c, 180, 1340, 300, 66, "قهوة اللي هييجي", k, size=40)
    lantern(c, 372, 1250, mode)
    # right: barber + phone repair (two-line signs)
    for (x0, x1, kind, name) in ((740, 905, "صالون", "شعرة معاوية"), (915, 1075, "صيانة", "القلب المكسور")):
        c.rect(x0, 1460, x1, 1700, (30, 24, 50) if mode == "night" else (110, 70, 54))
        c.rect(x0 + 12, 1476, x1 - 12, 1700, (60, 70, 110) if mode == "night" else (170, 200, 230))
        cx = (x0 + x1) / 2
        c.rect(x0 + 2, 1384, x1 - 2, 1452, k["trim"], r=12)
        c.rect(x0 + 8, 1390, x1 - 8, 1446, k["sign"], r=8)
        c.text(cx, 1404, kind, fnt_name="Cairo", size=18, fill=k["sign_txt"])
        c.text(cx, 1428, name, size=24, fill=k["sign_txt"])
    # barber: mirror + chair; repair: phones on a shelf
    c.rect(790, 1500, 870, 1580, (200, 220, 240) if mode == "day" else (120, 140, 190), r=30)
    c.rect(800, 1610, 860, 1640, (176, 84, 52), r=8); c.rect(796, 1580, 812, 1640, (176, 84, 52), r=4)
    c.rect(826, 1640, 834, 1700, (60, 50, 60))
    c.rect(940, 1560, 1060, 1568, (80, 46, 34))
    for j in range(4):
        c.rect(948 + j * 28, 1510, 970 + j * 28, 1560, (30, 28, 36), r=4)
        c.rect(951 + j * 28, 1514, 967 + j * 28, 1552, (90, 140, 200) if j % 2 else (255, 214, 102), r=2)
    c.line([(952, 1528), (966, 1540)], (255, 255, 255), 2)                # cracked screen
    lantern(c, 730, 1270, mode)
    # street
    c.rect(0, 1700, 1080, 1920, k["ground"])
    for i in range(12):
        for j in range(3):
            x = i * 96 + (48 if j % 2 else 0)
            c.rect(x + 4, 1740 + j * 60, x + 88, 1790 + j * 60, k["tile"], r=8)
    c.rect(0, 1700, 1080, 1716, k["curb"])
    cafe(c, k, mode)
    # Kahraman on the barber's awning-sign
    c.at(1000, 1384, 0.4)
    kahraman(c, rim=(92, 80, 150) if mode == "night" else (255, 246, 214))
    c.at(0, 0, 1)
    return c.save(OUT / f"alley_{mode}.png")


def signs_board():
    k = SKIN_BUILD["night"]
    c = Canvas(1080, 1920, NIGHT["sky"])
    c.text(540, 110, "محلات الحارة", size=86, fill=NIGHT["text"], shadow=NIGHT["accent"])
    for i, (name, what, tag) in enumerate(SHOPS):
        col, row = i % 2, i // 2
        cx, cy = 280 + col * 520, 360 + row * 400
        c.arch(cx, cy + 160, 230, NIGHT["sky2"], top=cy - 180)
        c.rect(cx - 210, cy - 60, cx + 210, cy + 30, NIGHT["brick"], r=16)
        c.rect(cx - 200, cy - 50, cx + 200, cy + 20, k["sign"], r=12)
        c.text(cx, cy - 16, name, size=34, fill=NIGHT["text"])
        c.text(cx, cy - 110, what, fnt_name="Cairo", size=26, fill=NIGHT["star"])
        c.text(cx, cy + 80, tag, fnt_name="Cairo", size=26, fill=NIGHT["light2"])
    return c.save(OUT / "shop_signs.png")


def gps_map():
    W, H = 1080, 1920
    land, land2 = (246, 230, 200), (238, 216, 180)
    road, road_edge = (255, 252, 244), (226, 196, 160)
    water, park = (186, 176, 226), (206, 214, 160)
    ink, ink2, blue = (60, 36, 46), (130, 100, 110), (90, 120, 230)
    c = Canvas(W, H, land)
    for i in range(8):
        for j in range(9):
            x, y = i * 140 + 10, j * 170 + 220
            c.rect(x, y, x + 120, y + 150, land2, r=16)
    # canal of memories
    c.poly([(0, 1120), (1080, 700), (1080, 840), (0, 1260)], water)
    c.text(260, 1110, "ترعة الذكريات", fnt_name="Cairo", size=30, fill=(90, 80, 150))
    # park
    c.rect(680, 260, 1040, 500, park, r=40)
    c.text(860, 360, "جنينة", fnt_name="Cairo", size=24, fill=(80, 100, 50))
    c.text(860, 400, "هنقعد شوية", size=34, fill=(80, 100, 50))

    def road_h(y, w=44):
        c.rect(0, y - w / 2 - 4, W, y + w / 2 + 4, road_edge)
        c.rect(0, y - w / 2, W, y + w / 2, road)

    def road_v(x, w=40):
        c.rect(x - w / 2 - 4, 200, x + w / 2 + 4, 1560, road_edge)
        c.rect(x - w / 2, 200, x + w / 2, 1560, road)
    for x in (140, 560, 980):
        road_v(x)
    road_h(580)
    road_h(1380, 56)
    c.text(330, 580, "شارع الحنين", fnt_name="Cairo", size=28, fill=ink2)
    c.text(380, 1380, "طريق هكلمك لما أوصل", fnt_name="Cairo", size=24, fill=ink2)
    # the unfinished bridge over the canal
    c.rect(556, 830, 624, 1130, road_edge)
    c.rect(562, 900, 618, 1130, road)
    for i in range(4):
        c.rect(562, 900 - i * 14, 618, 906 - i * 14, (255, 170, 0) if i % 2 else ink)
    c.text(330, 900, "كوبري التأجيل", fnt_name="Cairo", size=30, fill=ink)
    c.text(330, 940, "(تحت الإنشاء من ١٩٩٨)", fnt_name="Cairo", size=24, fill=ink2)
    # roundabout
    c.circle(140, 1380, 90, road_edge); c.circle(140, 1380, 80, road); c.circle(140, 1380, 46, park)
    c.text(150, 1500, "ميدان قوم يا عم", fnt_name="Cairo", size=26, fill=ink2)
    for (x, y, label) in ((360, 760, "مول (مقفول للصيانة)"), (820, 1240, "كافيه: واي فاي ببلاش (كدب)"),
                          (800, 1500, "مترو: هنروح فين؟")):
        c.circle(x - 170, y, 11, (90, 140, 200))
        c.text(x, y, label, fnt_name="Cairo", size=24, fill=ink2)
    # route: dashed, looping for no reason, then off the end of the bridge
    route = [(980, 1540), (980, 1380), (560, 1380), (560, 1300), (420, 1300), (420, 1200), (300, 1200),
             (300, 1300), (560, 1300), (560, 1130), (590, 1100), (590, 850), (700, 860), (860, 850)]
    for (a, b) in zip(route, route[1:]):
        n = max(1, int(math.dist(a, b) // 28))
        for t in range(0, n, 2):
            p = (a[0] + (b[0] - a[0]) * t / n, a[1] + (b[1] - a[1]) * t / n)
            q = (a[0] + (b[0] - a[0]) * min(n, t + 1) / n, a[1] + (b[1] - a[1]) * min(n, t + 1) / n)
            c.line([p, q], blue, 12)
    c.circle(980, 1540, 24, (255, 255, 255)); c.circle(980, 1540, 15, blue)
    c.text(860, 1550, "انت هنا (تقريباً)", fnt_name="Cairo", size=24, fill=ink)
    # destination pin: in the middle of the canal, on no road at all
    px, py = 870, 850
    c.circle(px, py + 6, 30, (60, 36, 46, 60))
    c.arch(px, py - 40, 50, NIGHT["brick"], top=py - 190)
    c.poly([(px - 50, py - 50), (px + 50, py - 50), (px, py + 4)], NIGHT["brick"])
    c.arch(px, py - 70, 30, NIGHT["sky"], top=py - 160)
    c.at(px, py - 76, 0.3); kahraman(c)
    c.at(0, 0, 1)
    c.rect(px - 190, py - 290, px + 170, py - 210, (20, 16, 40), r=20)
    c.text(px - 10, py - 250, "حارة ٨ بِت", size=44, fill=NIGHT["text"])
    c.text(px - 20, py + 50, "(في نص الترعة… عادي)", fnt_name="Cairo", size=22, fill=(90, 80, 150))
    # navigation banner
    c.rect(30, 30, 1050, 190, (40, 92, 70), r=30)
    c.poly([(80, 150), (80, 96), (56, 96), (100, 46), (144, 96), (120, 96), (120, 150)], (255, 255, 255))
    c.text(590, 82, "بعد ٢٠٠ متر… اسأل أي حد", fnt_name="Cairo", size=40, fill=(255, 255, 255))
    c.text(590, 142, "هيقولك: قريبة خالص، على طول وبعدين شمال", fnt_name="Cairo", size=28, fill=(210, 240, 220))
    # bottom place card
    c.rect(0, 1580, 1080, 1920, (255, 255, 255))
    c.rect(470, 1596, 610, 1606, (220, 210, 200), r=5)
    lines = [("حارة ٨ بِت", "Lalezar", 58, ink),
             ("٥ نجوم (التقييم من سكانها بس)", "Cairo", 28, ink2),
             ("هتوصل: لما تبطّل تدوّر", "Cairo", 34, (40, 92, 70)),
             ("المسافة: صفر من قلبك… وكتير أوي من جوجل", "Cairo", 28, ink2),
             ("الإحداثيات: ٣٠ شمال قلبك • ٣١ شرق الحنين", "Cairo", 24, ink2),
             ("الخريطة دي مش متأكدة من نفسها", "Cairo", 24, (200, 60, 60))]
    for i, (t, f, sz, col) in enumerate(lines):
        c.text(540, 1650 + i * 50, t, fnt_name=f, size=sz, fill=col)
    return c.save(OUT / "gps_map.png")


if __name__ == "__main__":
    print(alley("night"))
    print(alley("day"))
    print(signs_board())
    print(gps_map())
