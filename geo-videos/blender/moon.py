"""الأرض 3D ep. 15: the Moon (diameter 3,474 km, NASA) dropped onto Africa (~7,400 km wide): it fits twice across.
Moon surface 37.9 million km² vs Africa 30.4 million km². 1 unit = 1000 km."""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
E = earth()
RMN = 1.7374; AT = (6, 18)
moon = uv_sphere('moon', RMN, planet_mat('moonm', (.3, .3, .31), (.78, .77, .75), 3.5), loc=d(*AT) * (R + 14), seg=128, rings=64)
key(moon, F(0), loc=d(*AT) * (R + 14)); key(moon, F(4.6), loc=d(*AT) * (R + 14)); key(moon, F(8.4), loc=d(*AT) * (R + RMN + .01))
for fc in moon.animation_data.action.fcurves:
    for k in fc.keyframe_points: k.interpolation = 'BOUNCE' if abs(k.co[0] - F(4.6)) < .5 else 'BEZIER'; k.easing = 'EASE_OUT'
space_world()
sun_from(d(25, 0) + Vector((0, 0, .3)), 3.6, (1, .96, .9)); sun_from(d(-20, -60), .3, (.5, .65, 1))
def cam(lat, lon, dist): return [tuple(d(lat, lon) * dist), tuple(d(*AT) * R * .6)]
TL = [[0.0] + cam(14, 18, 27) + [34], [4.4] + cam(10, 18, 23), [9.6] + cam(4, 18, 19), [16.6] + cam(6, 16, 19.5),
      [23.6] + cam(12, 24, 24), [29.6] + cam(14, 18, 25), [41.0] + cam(14, 18, 27)]
camera(TL, lens=34, clip=(.002, 500)); settings(exposure=-.05)
def anchors():
    c = d(*AT) * (R + RMN); e = east(AT[1])
    return {'moonC': c, 'moonL': c - e * RMN, 'moonR': c + e * RMN, 'moonT': c + d(*AT) * RMN, 'afW': d(10, -16) * R, 'afE': d(10, 50) * R}
run(41, anchors)
