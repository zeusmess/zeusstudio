"""الأرض 3D ep. 13: light (299,792 km/s) laps the equator (40,075 km) about 7.5 times in one second (shown 8× slower).
1 unit = 1000 km."""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
E = earth(); E.rotation_euler = (0, 0, math.radians(-110))
cu = bpy.data.curves.new('lightc', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = .07; cu.bevel_resolution = 4
sp = cu.splines.new('POLY'); N = 40; sp.points.add(N - 1)
for i in range(N):                                   # a 60-degree arc of light just above the equator
    a = math.radians(60) * i / (N - 1); sp.points[i].co = (R * 1.07 * math.cos(a), R * 1.07 * math.sin(a), 0, 1)
arc = bpy.data.objects.new('light', cu); sc.collection.objects.link(arc); arc.data.materials.append(emissive('lightm', (.4, .95, 1), 14))
pop_in(arc, 11.6, 12.0, 1.0)
T0, T1, LAPS = 12.0, 20.0, 7.5
for f in range(1, F(41) + 1):
    t = (f - 1) / FPS; u = min(max((t - T0) / (T1 - T0), 0), 1) if t < 22 else 1
    arc.rotation_euler = (math.radians(14), 0, math.radians(360 * LAPS * u + (t - 22) * 30 * (t > 22))); arc.keyframe_insert('rotation_euler', frame=f)
for fc in arc.animation_data.action.fcurves:
    for k in fc.keyframe_points: k.interpolation = 'LINEAR'
space_world()
sun_from(d(25, 10) + Vector((0, 0, .3)), 3.6, (1, .96, .9)); sun_from(d(-20, -60), .3, (.5, .65, 1))
def cam(lat, lon, dist, tz=0): return [tuple(d(lat, lon) * dist), (0, 0, tz)]
TL = [[0.0] + cam(20, 20, 26) + [34], [4.8] + cam(16, 30, 21), [9.8] + cam(26, 18, 22), [14.8] + cam(22, 28, 23),
      [21.8] + cam(14, 40, 21), [27.8] + cam(10, 10, 24), [41.0] + cam(16, 20, 26)]
camera(TL, lens=34, clip=(.002, 500)); settings(exposure=-.05)
def anchors():
    v = sc.camera.matrix_world.translation; lo = math.degrees(math.atan2(v.y, v.x))
    return {'eqF': d(0, lo) * R * 1.03, 'top': Vector((0, 0, R)), 'center': Vector((0, 0, 0)), 'side': d(0, lo + 70) * R * 1.03}
run(41, anchors)
