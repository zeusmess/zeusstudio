"""Street life of «حارة ٨ بِت»: tuk-tuk, donkey + robabekia cart, ful cart,
pigeons, a street football. Flat 2D, same brand rules (rounded, no outlines).
Every draw_* takes a Canvas positioned with .at(x, ground_y, k): (0,0) is the
point on the ground under the middle of the object, facing LEFT.
"""
import math

WOOD, WOOD_D = (150, 100, 60), (110, 70, 44)
TYRE, HUB = (24, 20, 28), (180, 176, 190)


def wheel(c, x, y, r, phase, spokes=6, rim=TYRE, hub=HUB):
    c.circle(x, y, r, rim)
    c.circle(x, y, r * 0.72, (60, 54, 70))
    for i in range(spokes):
        a = phase + i * 2 * math.pi / spokes
        c.line([(x, y), (x + math.cos(a) * r * 0.7, y + math.sin(a) * r * 0.7)], hub, max(2, r * 0.08))
    c.circle(x, y, r * 0.18, hub)


def tuktuk(c, phase=0.0, body=(40, 70, 150), trim=(255, 196, 40), light_on=True):
    """Egyptian tuk-tuk, side view facing left: low body, open sides, curved canvas roof."""
    c.ellipse(-180, -10, 170, 12, (0, 0, 0, 90))
    roof = (24, 22, 30)
    # roof: curved canvas from the windshield to the back
    c.rect(-150, -262, 160, -226, roof, r=18)
    c.poly([(-150, -262), (-188, -230), (-196, -170), (-176, -170), (-162, -226)], roof)
    c.rect(-150, -232, 160, -222, trim, r=4)
    cols = [(235, 60, 60), (255, 196, 40), (60, 170, 90)]
    for i in range(14):                                  # fringe tassels
        x = -146 + i * 22
        c.poly([(x, -222), (x + 16, -222), (x + 8, -200)], cols[i % 3])
    # pillars (open sides)
    for x in (-150, 20, 150):
        c.rect(x - 6, -222, x + 6, -110, roof, r=3)
    # passenger bench + back panel
    c.rect(30, -170, 146, -110, (150, 40, 50), r=12)
    c.rect(30, -200, 50, -110, (120, 30, 40), r=6)
    # driver: head, cap, arm on handlebar
    c.circle(-100, -168, 20, (176, 118, 84))
    c.rect(-122, -192, -78, -180, (20, 18, 26), r=4)
    c.rect(-118, -150, -70, -100, (60, 90, 120), r=14)
    c.line([(-110, -134), (-160, -128)], (60, 90, 120), 12)
    c.line([(-166, -140), (-150, -120)], (60, 56, 70), 5)
    # windshield (front, slanted) + body
    c.poly([(-176, -170), (-196, -170), (-210, -110), (-188, -110)], (120, 170, 210, 160))
    c.poly([(-210, -110), (-200, -60), (-150, -40), (170, -40), (170, -112), (-188, -112)], body)
    c.rect(-150, -112, 170, -100, trim, r=4)
    c.rect(40, -96, 160, -64, (255, 240, 190), r=10)
    c.text_local(100, -80, "يا رب سترك", "Cairo", 18, (120, 40, 40))
    # headlight + beam
    c.circle(-204, -86, 12, (255, 246, 200) if light_on else (160, 150, 120))
    if light_on:
        c.poly([(-206, -94), (-480, -140), (-480, -20), (-206, -78)], (255, 240, 180, 55))
    wheel(c, -160, -28, 28, phase)
    wheel(c, 120, -28, 30, phase)
    c.circle(170, -70, 8, (235, 60, 60))


def donkey(c, x, phase):
    """Donkey walking left, standing at local x; (x, 0) under its belly."""
    fur, dark, belly = (128, 114, 110), (92, 80, 78), (190, 180, 176)
    swing = math.sin(phase) * 16
    for dx, s in ((-70, 1), (-46, -1), (40, -1), (62, 1)):                 # legs
        c.rect(x + dx - 9 + s * swing * 0.4, -110, x + dx + 9 + s * swing, -8, dark if s < 0 else fur, r=6)
        c.rect(x + dx - 11 + s * swing, -14, x + dx + 11 + s * swing, 0, (40, 32, 34), r=4)
    c.ellipse(x - 100, -190, x + 100, -90, fur)                             # body
    c.ellipse(x - 70, -130, x + 60, -94, belly)
    c.poly([(x - 80, -170), (x - 120, -230), (x - 150, -220), (x - 110, -150)], fur)   # neck
    c.ellipse(x - 200, -250, x - 120, -196, fur)                            # head
    c.ellipse(x - 214, -230, x - 170, -196, belly)                          # muzzle
    c.poly([(x - 140, -244), (x - 150, -320), (x - 128, -250)], fur)        # long ears
    c.poly([(x - 124, -244), (x - 118, -318), (x - 110, -248)], dark)
    c.circle(x - 160, -232, 5, (20, 16, 18))
    c.poly([(x - 124, -228), (x - 96, -206), (x - 104, -150)], dark)        # mane
    c.line([(x + 96, -170), (x + 120, -120 + math.sin(phase * 2) * 6)], dark, 6)       # tail
    c.circle(x + 120, -116 + math.sin(phase * 2) * 6, 8, (40, 32, 34))
    c.rect(x - 120, -214, x - 96, -196, (176, 84, 52), r=4)                 # red-brown bridle
    c.circle(x - 150, -205, 5, (255, 196, 40))                               # brass bell


def robabekia_cart(c, phase=0.0, call=False):
    # shadow
    c.ellipse(-330, -12, 360, 14, (0, 0, 0, 90))
    donkey(c, -230, phase)
    # shafts + harness
    c.line([(-140, -150), (40, -110)], WOOD_D, 10)
    c.line([(-150, -130), (40, -96)], WOOD_D, 8)
    # flatbed
    c.rect(20, -130, 360, -96, WOOD, r=8)
    for i in range(6):
        c.line([(40 + i * 56, -130), (40 + i * 56, -96)], WOOD_D, 3)
    # the junk pile: old TV, fan, chair, tyre, mirror, bundle
    c.rect(200, -250, 300, -132, (90, 80, 90), r=12); c.rect(214, -236, 286, -150, (120, 170, 180), r=8)
    c.line([(232, -250), (214, -290)], (60, 56, 70), 4); c.line([(268, -250), (290, -292)], (60, 56, 70), 4)
    c.circle(330, -196, 34, (30, 26, 34)); c.circle(330, -196, 16, (90, 80, 100))            # tyre
    c.rect(140, -220, 196, -132, (176, 84, 52), r=6)                                         # chair
    c.rect(140, -290, 150, -220, (176, 84, 52), r=3)
    c.circle(110, -170, 32, (200, 200, 210)); c.line([(110, -170), (110, -132)], (120, 120, 130), 5)  # fan
    for i in range(3):
        a = phase * 3 + i * 2.1
        c.line([(110, -170), (110 + math.cos(a) * 26, -170 + math.sin(a) * 26)], (150, 150, 170), 6)
    c.rect(60, -150, 120, -132, (38, 150, 140), r=6)                                          # bundle
    # wheel (big, wooden spokes)
    wheel(c, 200, -60, 62, phase * 0.7, spokes=8, rim=WOOD_D, hub=WOOD)
    # the robabekia man sitting at the front
    c.rect(0, -230, 60, -132, (90, 110, 140), r=20)                                           # galabeya
    c.circle(28, -258, 26, (176, 118, 84))                                                    # head
    c.ellipse(-2, -294, 58, -262, (240, 236, 226))                                            # turban
    c.line([(6, -250), (14, -240)], (60, 40, 30), 3)
    if call:                                                                                  # hand to mouth, calling
        c.rect(-8, -262, 14, -200, (90, 110, 140), r=10); c.circle(2, -258, 10, (176, 118, 84))
        c.ellipse(-4, -254, 10, -244, (70, 26, 30))
    else:
        c.rect(-20, -200, 10, -150, (90, 110, 140), r=10)
        c.line([(-10, -160), (-120, -150)], (60, 40, 30), 3)                                  # reins


def ful_cart(c, steam_t=0.0):
    c.ellipse(-170, -10, 170, 14, (0, 0, 0, 90))
    c.line([(0, -400), (0, -230)], (80, 70, 90), 6)                                           # umbrella pole
    cols = [(235, 60, 60), (255, 196, 40), (38, 150, 140), (255, 246, 214)]
    for i in range(4):
        a0, a1 = 180 + i * 45, 180 + (i + 1) * 45
        pts = [(0, -400)] + [(math.cos(math.radians(a)) * 190, -400 - math.sin(math.radians(a)) * -60 - 0)
                             for a in (a0, (a0 + a1) / 2, a1)]
        c.poly([(0, -440), (-190 + i * 95, -380), (-95 + i * 95, -380)], cols[i])
    c.rect(-150, -230, 150, -90, (40, 92, 70), r=14)                                          # cart body
    c.rect(-140, -220, 140, -190, (255, 240, 190), r=8)
    c.text_local(0, -205, "فول الحارة", "Lalezar", 26, (120, 40, 40))
    c.rect(-60, -290, 40, -230, (200, 120, 60), r=18)                                         # the copper pot (قدرة)
    c.ellipse(-66, -300, 46, -280, (230, 150, 80))
    c.circle(-10, -306, 8, (230, 150, 80))
    c.rect(70, -260, 130, -230, (240, 240, 240), r=6)                                         # bread
    for i in range(3):                                                                         # steam
        yy = -320 - ((steam_t * 50 + i * 30) % 90)
        c.line([(-30 + i * 22 + math.sin(steam_t * 3 + i) * 8, yy), (-24 + i * 22, yy - 26)], (255, 255, 255, 110), 5)
    wheel(c, -100, -50, 40, 0, spokes=6)
    wheel(c, 100, -50, 40, 1, spokes=6)


def pigeon(c, x, y, flap, k=1.0):
    up = math.sin(flap) * 18 * k
    col = (200, 196, 214)
    c.ellipse(x - 16 * k, y - 8 * k, x + 18 * k, y + 8 * k, col)
    c.circle(x - 20 * k, y - 6 * k, 7 * k, col)
    c.poly([(x - 2, y), (x - 26 * k, y - 10 * k - up), (x + 8 * k, y - 2)], (170, 166, 190))
    c.poly([(x + 2, y), (x + 26 * k, y - 10 * k - up), (x + 12 * k, y)], (170, 166, 190))


def ball(c, x, y, r, spin):
    c.circle(x, y, r, (250, 250, 250))
    for i in range(5):
        a = spin + i * 2 * math.pi / 5
        c.circle(x + math.cos(a) * r * 0.55, y + math.sin(a) * r * 0.55, r * 0.22, (30, 30, 40))
