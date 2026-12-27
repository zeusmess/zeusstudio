"""الأرض 3D ep. 12: the Sahara (≈9.2 million km², Britannica) as an equal-area cap; China (9.6 million km²) on top of it;
then 9 Egypt-sized squares (1,000 × 1,000 km ≈ Egypt 1.0 million km²). The caps are equal-area circles, not outlines."""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
CEN = (23, 12)
cosA = lambda area_m: 1 - area_m / 255.0     # cap of area (million km²) on the 6,371 km sphere
E = earth(caps=[('sah', d(*CEN), (1, .62, .1), 3.0), ('chn', d(*CEN), (.15, .8, 1), 4.0)])
key_ctl('sah', [(0, 1), (4.6, 1), (6.2, cosA(9.2)), (41, cosA(9.2))]); key_ctl('sahA', [(0, .85), (16.6, .85), (17.2, .25), (23, .25), (24, .85)])
key_ctl('chn', [(0, 1), (11.0, 1), (12.4, cosA(9.6)), (41, cosA(9.6))]); key_ctl('chnA', [(0, 0), (11.0, .55), (16.4, .55), (17.0, 0)])
sq = []
M_SQ = emissive('sq', (1, .45, .08), 3.0)
for i in range(3):
    for j in range(3):
        lat = CEN[0] + (1 - i) * 9.2; lon = CEN[1] + (j - 1) * 9.2 / math.cos(math.radians(lat))
        o = tangent_plane(f'eg{i}{j}', lat, lon, .9, .9, M_SQ, lift=.004); pop_in(o, 17.6 + (i * 3 + j) * .4, 18.0 + (i * 3 + j) * .4); sq.append(o)
for o in sq:
    o.keyframe_insert('scale', frame=F(23.4)); s0 = o.scale.copy(); o.scale = (0, 0, 0); o.keyframe_insert('scale', frame=F(24.2)); o.scale = s0
space_world()
sun_from(d(25, 5) + Vector((0, 0, .3)), 3.6, (1, .96, .9)); sun_from(d(-20, -60), .3, (.5, .65, 1)); sun_from(d(-55, 30), 1.6, (.9, .95, 1))
def cam(lat, lon, dist): return [tuple(d(lat, lon) * dist), (0, 0, 0)]
TL = [[0.0] + cam(20, 20, 26) + [34], [4.4] + cam(24, 14, 19), [10.8] + cam(26, 14, 18.5), [16.8] + cam(25, 13, 18), [22.6] + cam(24, 13, 18.5),
      [23.8] + cam(-62, 20, 21), [30.6] + cam(-70, 30, 22), [33.6] + cam(18, 16, 21), [41.0] + cam(18, 16, 24)]
camera(TL, lens=34, clip=(.002, 500)); settings(exposure=-.05)
def anchors():
    return {'sahara': d(*CEN) * R, 'sahN': d(CEN[0] + 15, CEN[1]) * R, 'sahS': d(CEN[0] - 15, CEN[1]) * R, 'ant': d(-82, 20) * R, 'egypt': d(26.8, 30.6) * R}
run(41, anchors)
