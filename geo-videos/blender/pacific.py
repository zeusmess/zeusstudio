"""الأرض 3D ep. 16: the Pacific Ocean (≈165.25 million km², NOAA/Britannica) vs all land (≈148.9 million km²), as two
equal-area caps centred in the Pacific. 1 unit = 1000 km."""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
CEN = (-5, -160)
cosA = lambda area_m: 1 - area_m / 255.0
E = earth(caps=[('pac', d(*CEN), (.1, .55, 1), 4.0), ('land', d(*CEN), (1, .62, .1), 3.0)])
key_ctl('pac', [(0, 1), (10.4, 1), (12.4, cosA(165.25)), (41, cosA(165.25))]); key_ctl('pacA', [(0, .45), (41, .45)])
key_ctl('land', [(0, 1), (16.4, 1), (22.6, cosA(148.9)), (41, cosA(148.9))]); key_ctl('landA', [(0, .8), (41, .8)])
space_world()
sun_from(d(15, -150) + Vector((0, 0, .3)), 3.6, (1, .96, .9)); sun_from(d(-20, 40), .3, (.5, .65, 1))
def cam(lat, lon, dist): return [tuple(d(lat, lon) * dist), (0, 0, 0)]
TL = [[0.0] + cam(15, 20, 26) + [34], [4.4] + cam(5, -160, 24), [10.0] + cam(0, -160, 25), [16.0] + cam(10, -158, 26),
      [22.4] + cam(5, -160, 27), [29.0] + cam(25, -150, 29), [41.0] + cam(18, -160, 30)]
camera(TL, lens=34, clip=(.002, 500)); settings(exposure=-.05)
def anchors():
    return {'pac': d(*CEN) * R, 'pacN': d(CEN[0] + 55, CEN[1]) * R, 'landC': d(CEN[0] - 10, CEN[1] + 10) * R}
run(41, anchors)
