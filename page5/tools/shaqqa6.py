"""New cast and places for «شقة ٦»: Qadariya, Maati, Ghareeb, the burnt flat, bakery, barber shop, stairwell.
Drawn with the same rigs, palette and light as the existing cast."""
import math, random
from functools import lru_cache
from PIL import Image, ImageFilter
from characters import (_curls, brows, eyes, nose, mouth_shape)
from trailer import layer
import epkit as K
from craft2 import lit_sprite
W, H = 1080, 1920
Q = dict(skin=(196, 138, 100), sh=(164, 108, 76), hi=(218, 166, 128), scarf=(240, 158, 124), scarf_d=(212, 124, 94), scarf_h=(252, 196, 168), dress=(122, 74, 62), apron=(250, 226, 208), ap_sh=(228, 196, 176))
M = dict(skin=(204, 148, 110), sh=(172, 116, 82), hi=(226, 176, 138), hair=(24, 22, 34), jacket=(36, 52, 104), jk_d=(24, 36, 78), jk_h=(76, 98, 160), pants=(58, 54, 66))
G = dict(skin=(190, 134, 98), sh=(158, 104, 74), hi=(212, 160, 122), hair=(34, 26, 28), hood=(238, 128, 38), hd=(202, 98, 24), hh=(255, 172, 92), jeans=(52, 58, 74))

def qadariya_head(c, expr='neutral', blink=0., mouth=0., look=0.):
    k = Q
    c.ellipse(-104, -150, 104, 96, k['scarf']); c.poly([(-100, 10), (100, 10), (112, 160), (-112, 160)], k['scarf'])
    c.ellipse(-76, -92, 76, 116, k['skin'])
    c.poly([(-78, -62), (-60, -112), (0, -128), (60, -112), (78, -62), (40, -84), (-40, -84)], k['scarf_d'])
    c.arc(-94, -140, 94, 60, 205, 335, k['scarf_h'], 5)
    c.poly([(60, 96), (120, 120), (104, 176), (52, 150)], k['scarf_d'])                      # knot at the side
    for s in (-1, 1): c.ellipse(s*50-16, 16, s*50+16, 40, (232, 120, 96, 90)); c.arc(s*36-18, 30, s*36+18, 74, 20 if s < 0 else 100, 80 if s < 0 else 160, k['sh'], 3)
    c.poly([(22, -78), (50, -70), (44, -60), (24, -68)], (255, 255, 255, 130))               # flour on the forehead
    brows(c, expr, (66, 44, 40), y=-46, thick=9, span=(13, 56)); eyes(c, expr, blink, look, size=1., dx=33, y=-10, iris=(84, 50, 28))
    nose(c, k['sh'], k['hi'], 1.1); mouth_shape(c, expr, mouth, y=64, lip=(196, 100, 92), line=(126, 58, 54), w=18)

def qadariya_body(c, pose='stand', t=0.):
    k = Q
    for s in (-1, 1): c.rect(s*30-24, 546, s*30+26, 580, (74, 50, 44), r=12)
    c.poly([(-112, 176), (112, 176), (134, 556), (-134, 556)], k['dress']); c.rect(-112, 152, 112, 260, k['dress'], r=44)
    for s in (-1, 1):
        c.poly([(s*96, 180), (s*140, 214), (s*140, 290), (s*100, 290)], k['dress']); c.rect(s*122-20, 280, s*122+20, 392, k['skin'], r=18); c.circle(s*122, 402, 22, k['skin'])
        c.rect(s*122-24, 276, s*122+24, 294, (96, 56, 48), r=8)
    c.poly([(-60, 178), (60, 178), (74, 270), (104, 300), (110, 520), (-110, 520), (-104, 300), (-74, 270)], k['apron'])
    c.rect(-104, 292, 104, 308, k['ap_sh'], r=5); c.rect(-44, 340, 44, 420, k['ap_sh'], r=10)
    r = random.Random(4)
    for _ in range(16): c.circle(r.uniform(-90, 90), r.uniform(200, 500), r.uniform(3, 8), (255, 255, 255, 170))
    qadariya_head(c)

def maati_head(c, expr='neutral', blink=0., mouth=0., look=0.):
    k = M
    c.rect(-32, 70, 32, 150, k['sh'])
    for s in (-1, 1): c.ellipse(s*72-15, -8, s*72+15, 42, k['sh']); c.ellipse(s*72-8, 0, s*72+8, 34, k['skin'])
    c.ellipse(-80, -138, 80, 20, k['hair']); c.ellipse(-70, -106, 70, 118, k['skin'])
    c.poly([(-76, -40), (-74, -100), (-30, -140), (40, -138), (78, -96), (76, -40), (62, -82), (10, -96), (-56, -78)], k['hair'])   # slicked, side parted
    for i in range(4): c.arc(-60+i*8, -134+i*7, 80, -40+i*9, 205, 320, (78, 76, 104), 3)
    for s in (-1, 1): c.rect(s*68-6, -50, s*68+6, 10, k['hair'], r=5)
    brows(c, expr, k['hair'], y=-48, thick=9); eyes(c, expr, blink, look, size=.98, iris=(70, 42, 24)); nose(c, k['sh'], k['hi'], 1.1)
    mouth_shape(c, expr, mouth, y=72, lip=(180, 108, 96), line=(110, 54, 50))
    for s in (-1, 1):                                                                         # long waxed curls
        c.poly([(0, 50), (s*22, 46), (s*52, 56), (s*66, 52), (s*56, 68), (s*26, 66), (0, 62)], k['hair'])
        c.arc(s*56-13, 36, s*56+13, 62, -80 if s > 0 else 80, 100 if s > 0 else 260, k['hair'], 6)

def maati_body(c, pose='stand', t=0.):
    k = M
    for s in (-1, 1): c.rect(s*32-24, 360, s*32+24, 560, k['pants'], r=12); c.rect(s*32-30, 550, s*32+34, 580, (34, 28, 34), r=12)
    c.poly([(-108, 178), (-66, 146), (66, 146), (108, 178), (108, 440), (-108, 440)], k['jacket'])
    c.poly([(-34, 148), (34, 148), (0, 214)], (244, 240, 232)); c.poly([(-36, 148), (0, 214), (-26, 236), (-58, 170)], k['jk_h']); c.poly([(36, 148), (0, 214), (26, 236), (58, 170)], k['jk_h'])
    c.ellipse(-30, 128, 30, 160, k['sh'])
    for y in (260, 316, 372): c.circle(34, y, 7, (230, 206, 150))
    c.line([(12, 214), (12, 436)], k['jk_d'], 4); c.rect(-84, 244, -28, 304, k['jk_d'], r=6)
    c.rect(-76, 214, -66, 256, (250, 210, 120), r=2)
    for i in range(6): c.rect(-76+i*7, 226, -72+i*7, 252, (250, 210, 120))
    for s in (-1, 1): c.rect(s*120-24, 176, s*120+24, 376, k['jacket'], r=22); c.rect(s*120-25, 360, s*120+25, 382, k['jk_h'], r=6); c.circle(s*120, 396, 20, k['skin'])
    c.line([(-132, 408), (-160, 476)], (214, 220, 230), 8); c.line([(-124, 408), (-126, 482)], (214, 220, 230), 8); c.circle(-138, 398, 9, (90, 96, 120)); c.circle(-120, 396, 9, (90, 96, 120))
    maati_head(c)

def ghareeb_head(c, expr='neutral', blink=0., mouth=0., look=0.):
    k = G
    c.rect(-30, 70, 30, 150, k['sh'])
    for s in (-1, 1): c.ellipse(s*68-14, -8, s*68+14, 38, k['sh'])
    c.ellipse(-78, -134, 78, 10, k['hair']); c.ellipse(-67, -104, 67, 116, k['skin'])
    c.poly([(-72, -30), (-74, -96), (0, -132), (74, -96), (72, -30), (58, -70), (30, -58), (6, -80), (-20, -56), (-50, -74)], k['hair'])
    brows(c, expr, k['hair'], y=-44, thick=9); eyes(c, expr, blink, look, size=1.05, iris=(64, 60, 44)); nose(c, k['sh'], k['hi'], .95)
    mouth_shape(c, expr, mouth, y=62, lip=(184, 112, 98), line=(110, 54, 50), w=15)

def _hoodie(c, back=False):
    k = G
    for s in (-1, 1):
        c.rect(s*30-22, 360, s*30+22, 556, k['jeans'], r=12); c.rect(s*30-30, 540, s*30+34, 580, (246, 246, 246), r=12); c.rect(s*30-30, 566, s*30+34, 580, (140, 146, 160), r=5)
    c.poly([(-108, 180), (-64, 144), (64, 144), (108, 180), (104, 400), (-104, 400)], k['hood']); c.rect(-106, 384, 106, 408, k['hd'], r=8)
    for s in (-1, 1): c.rect(s*114-25, 178, s*114+25, 372, k['hood'], r=24); c.rect(s*114-24, 354, s*114+24, 374, k['hd'], r=6); c.circle(s*114, 386, 19, k['skin'])

def ghareeb_body(c, pose='stand', t=0.):
    k = G; c.ellipse(-92, 96, 92, 200, k['hd']); _hoodie(c); c.ellipse(-60, 120, 60, 186, k['hd'])
    c.rect(-60, 300, 60, 372, k['hd'], r=18)
    for s in (-1, 1): c.line([(s*20, 176), (s*22, 246)], (250, 240, 226), 5)
    c.arc(-66, 96, 66, 206, 10, 170, (40, 40, 52), 10)
    for s in (-1, 1): c.rect(s*62-15, 112, s*62+15, 170, (40, 40, 52), r=12); c.rect(s*62-7, 120, s*62+7, 162, (90, 220, 210), r=6)
    ghareeb_head(c)

def ghareeb_back(c):
    k = G; _hoodie(c); c.rect(-30, 80, 30, 150, k['sh']); c.ellipse(-80, -134, 80, 104, k['hair'])
    for s in (-1, 1): c.ellipse(s*74-12, -8, s*74+12, 36, k['sh'])
    c.ellipse(-86, 84, 86, 214, k['hd']); c.arc(-86, 84, 86, 214, 190, 350, k['hh'], 5); c.arc(-74, 60, 74, 180, 10, 170, (40, 40, 52), 12)

K.RIGS.update(q=(qadariya_body, qadariya_head, .97), a=(maati_body, maati_head, 1.), g=(ghareeb_body, ghareeb_head, .97))

@lru_cache(None)
def person(who, expr='neutral', look=0., mouth=0.):
    im = layer(800, 1300, lambda c: (c.at(400, 340, 1.45), ghareeb_back(c))) if who == 'gb' else K.bust(who, expr, mouth, 0., look)
    out = Image.new('RGBA', im.size); lit_sprite(out, im); return out

def bricks(c, base, tile, y1=1400):
    c.rect(0, 0, W, H, base)
    for y in range(0, y1, 46):
        for x in range(-(50 if (y//46) % 2 else 0), W, 100): c.rect(x+3, y+3, x+97, y+43, tile, r=5)

def glow(x, y, r, col, a):
    im = Image.new('RGBA', (W, H)); from PIL import ImageDraw
    ImageDraw.Draw(im).ellipse([x-r, y-r, x+r, y+r], fill=col+(a,)); return im.filter(ImageFilter.GaussianBlur(r*.42))

@lru_cache(None)
def flat6(light=False):
    def d(c):
        c.rect(0, 0, W, H, (58, 52, 68)); r = random.Random(6)
        for _ in range(26): x, y = r.uniform(0, W), r.uniform(-60, 620); c.ellipse(x-r.uniform(80, 220), y-60, x+r.uniform(80, 220), y+r.uniform(60, 200), (20, 17, 28, 90))
        for x, y in ((90, 700), (930, 560), (700, 880)): c.poly([(x, y), (x+90, y+20), (x+70, y+110), (x+14, y+90)], (120, 84, 70)); c.line([(x+10, y+44), (x+80, y+52)], (86, 58, 50), 4)
        c.arch(560, 900, 170, (30, 24, 36), top=300); c.arch(560, 880, 150, (255, 214, 102) if light else (34, 40, 86), top=320)
        c.rect(552, 320, 568, 880, (30, 24, 36)); c.rect(410, 600, 710, 614, (30, 24, 36))
        c.circle(890, 330, 92, (72, 54, 48)); c.circle(890, 330, 76, (226, 214, 190)); c.line([(890, 330), (884, 274)], (30, 24, 30), 8); c.line([(890, 330), (916, 302)], (30, 24, 30), 9); c.circle(890, 330, 8, (30, 24, 30))
        c.rect(0, 1230, W, H, (78, 62, 62))
        for i in range(6): c.line([(0, 1260+i*120), (W, 1260+i*120)], (58, 46, 50), 5)
        c.rect(60, 1010, 330, 1240, (70, 48, 44), r=8); c.rect(90, 880, 300, 1010, (110, 78, 60), r=16); c.circle(150, 945, 38, (40, 30, 34)); c.rect(205, 915, 282, 930, (220, 190, 130), r=4); c.circle(224, 965, 12, (220, 190, 130)); c.circle(262, 965, 12, (220, 190, 130))
        c.arch(880, 1180, 120, (92, 68, 54), top=700); c.arch(880, 1160, 100, (118, 130, 156), top=722)
        for p in ([(880, 860), (820, 740)], [(880, 860), (960, 800)], [(880, 860), (840, 1120)], [(880, 860), (950, 1060)]): c.line(p, (226, 234, 246), 4)
        c.poly([(560, 1330), (760, 1290), (772, 1330), (572, 1372)], (92, 62, 50)); c.rect(590, 1360, 610, 1470, (72, 48, 42)); c.line([(740, 1320), (800, 1440)], (72, 48, 42), 20)
        for _ in range(70): c.circle(r.uniform(0, W), r.uniform(200, 1800), r.uniform(1.5, 4.5), (230, 220, 210, 90))
    im = layer(W, H, d); im.alpha_composite(glow(560, 640, 420, (255, 200, 110) if light else (120, 140, 230), 70)); return im

@lru_cache(None)
def bakery():
    def d(c):
        bricks(c, (92, 58, 46), (116, 74, 56)); c.arch(540, 1010, 330, (70, 42, 36), top=330); c.arch(540, 1000, 280, (34, 18, 20), top=390)
        for i, (w, col) in enumerate(((230, (214, 88, 34)), (170, (246, 146, 48)), (100, (255, 214, 102)))): c.ellipse(540-w, 860+i*34, 540+w, 1040, col)
        c.rect(180, 990, 900, 1030, (150, 100, 70), r=8)
        for s, x in ((-1, 90), (1, 990)):
            for y in (560, 740): c.rect(x-90, y, x+90, y+14, (74, 46, 38)); [c.ellipse(x-80+j*56, y-34, x-28+j*56, y+4, (232, 176, 102)) for j in range(3)]
        c.rect(0, 1240, W, H, (112, 72, 50)); c.rect(0, 1210, W, 1262, (164, 112, 74), r=8)
        for i in range(9): c.line([(i*135, 1270), (i*135, H)], (92, 58, 42), 5)
    im = layer(W, H, d); im.alpha_composite(glow(540, 900, 480, (255, 160, 60), 96)); return im

@lru_cache(None)
def barber():
    def d(c):
        bricks(c, (30, 38, 74), (38, 48, 90)); c.circle(540, 620, 300, (120, 82, 54)); c.circle(540, 620, 268, (150, 178, 206))
        c.poly([(400, 470), (470, 430), (420, 800), (350, 800)], (190, 212, 232)); c.poly([(500, 420), (524, 414), (474, 830), (450, 826)], (190, 212, 232))
        c.rect(60, 960, 1020, 1000, (120, 82, 54), r=8)
        for x, h, col in ((150, 90, (240, 190, 80)), (220, 120, (90, 190, 180)), (290, 80, (236, 230, 216)), (830, 110, (180, 130, 210)), (900, 84, (240, 190, 80))): c.rect(x-24, 960-h, x+24, 960, col, r=8); c.rect(x-10, 940-h, x+10, 964-h, (60, 50, 60), r=4)
        c.rect(0, 1300, W, H, (70, 52, 56))
        for i in range(-1, 9):
            for j in range(5):
                if (i+j) % 2: c.rect(i*135, 1320+j*120, i*135+135, 1440+j*120, (88, 68, 70))
        c.line([(540, 0), (540, 160)], (60, 50, 80), 5); c.rect(500, 150, 580, 270, (255, 170, 0), r=14); c.rect(518, 168, 562, 252, (255, 240, 190), r=8)
    im = layer(W, H, d); im.alpha_composite(glow(540, 300, 460, (255, 200, 110), 80)); return im

def chair():
    return layer(700, 1100, lambda c: (c.rect(150, 0, 550, 120, (130, 76, 50), r=40), c.rect(110, 90, 590, 560, (150, 90, 58), r=60), c.rect(150, 130, 550, 520, (172, 108, 70), r=44), c.rect(60, 470, 160, 560, (110, 66, 46), r=26), c.rect(540, 470, 640, 560, (110, 66, 46), r=26), c.rect(90, 560, 610, 690, (130, 76, 50), r=40), c.rect(310, 690, 390, 960, (150, 156, 170)), c.ellipse(170, 930, 530, 1020, (110, 114, 130))))

@lru_cache(None)
def stairs(lit=False):
    def d(c):
        bricks(c, (44, 34, 50), (54, 42, 60)); c.arch(540, 1330, 330, (96, 56, 42), top=330); c.arch(540, 1330, 292, (70, 42, 36), top=372); c.arch(540, 1330, 262, (104, 66, 48), top=404)
        c.line([(540, 410), (540, 1330)], (70, 42, 36), 8)
        for x in (330, 435, 645, 750): c.line([(x, 640), (x, 1300)], (84, 52, 40), 5)
        for y in (760, 1120): c.rect(278, y, 802, y+26, (60, 44, 48), r=4)
        c.circle(700, 960, 22, (222, 178, 92))
        c.rect(278, 1318, 802, 1334, (255, 214, 102) if lit else (24, 18, 28))
        c.rect(0, 1334, W, H, (62, 48, 60))
        for i in range(4): c.rect(0, 1420+i*130, W, 1440+i*130, (80, 62, 74)); c.rect(0, 1440+i*130, W, 1450+i*130, (44, 34, 46))
        c.rect(60, 500, 130, 640, (255, 170, 0), r=12); c.rect(76, 518, 114, 622, (255, 240, 190), r=8)
    im = layer(W, H, d); im.alpha_composite(glow(95, 570, 330, (255, 190, 100), 84))
    if lit: im.alpha_composite(glow(540, 1360, 300, (255, 206, 100), 96))
    return im
