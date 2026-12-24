"""الأرض 3D ep. 8: 8.2 billion people (UN WPP 2024), 1 m² each = 8,200 km² = a square 90.5 km wide, next to Cairo.
Lebanon's area (10,452 km²) shown as an equal-area square for comparison. 1 unit = 1000 km."""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
E = earth(seg=256, rings=128)
SQ = .0905; LEB = math.sqrt(10.452e-3)
CAI = (30.04, 31.24); LB = (33.9, 35.9)
sq = tangent_plane('people', *CAI, SQ, SQ, emissive('amber', (1, .7, .15), 4))
lb = tangent_plane('lebanon', *LB, LEB, LEB, emissive('cyanm', (.2, .85, 1), 3))
pop_in(sq, 9.8, 11.0); pop_in(lb, 17.2, 18.2)
space_world()
sun_from(d(30, 15) + Vector((0, 0, .3)), 3.6, (1, .96, .9)); sun_from(d(-20, -60), .3, (.5, .65, 1))
def cam(lat, lon, dist, tlat=None, tlon=None, tr=0.0):
    return [tuple(d(lat, lon) * dist), tuple(d(tlat if tlat is not None else lat, tlon if tlon is not None else lon) * tr)]
TL = [[0.0] + cam(18, 30, 26) + [34], [4.6] + cam(24, 32, 18), [9.2] + cam(29, 31.5, R + 1.1, 30.0, 31.3, R),
      [16.4] + cam(30, 32.5, R + 1.25, 31.4, 33.0, R), [22.4] + cam(27, 30.5, R + 3.4, 26.8, 30.6, R),
      [29.4] + cam(22, 26, 18), [41.0] + cam(20, 25, 24)]
camera(TL, lens=34, clip=(.002, 500)); settings(exposure=-.05)
def anchors():
    return {'sq': d(*CAI) * R, 'sqE': (d(*CAI) * R) + east(CAI[1]) * SQ / 2, 'leb': d(*LB) * R, 'egypt': d(26.8, 30.6) * R, 'center': Vector((0, 0, 0))}
run(41, anchors)
