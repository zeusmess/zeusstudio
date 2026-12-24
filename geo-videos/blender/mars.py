"""الأرض 3D ep. 14: Mars next to the Earth (NASA: diameter 6,779 km, gravity 38%, Olympus Mons ~21.9 km, day 24 h 37 min).
Part 1: both planets at true scale (1 unit = 1000 km). Part 2: Olympus Mons vs Everest at true scale (1 unit = 1 km),
built far away from the planets so one camera can cut between them."""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
E = earth(); E.location = (-7.6, 0, 0); E.rotation_euler = (0, 0, math.radians(-120))
RM = 3.3895
MARS = planet_mat('marsm', (.42, .13, .06), (.86, .45, .24), 2.2)
mars = uv_sphere('mars', RM, MARS, loc=(5.4, 0, 0), seg=128, rings=64)
for o, w in ((E, 6), (mars, 9)):
    key(o, F(0), rot=(0, 0, o.rotation_euler.z)); key(o, F(41), rot=(0, 0, o.rotation_euler.z + math.radians(w * 41)))
    for fc in o.animation_data.action.fcurves:
        for k in fc.keyframe_points: k.interpolation = 'LINEAR'
# Olympus Mons diorama (1 unit = 1 km), at x = 5000
OX = Vector((5000, 0, -2000))
bpy.ops.mesh.primitive_plane_add(size=2000, location=OX); gnd = bpy.context.object; gnd.data.materials.append(planet_mat('marsg', (.24, .07, .03), (.5, .2, .09), .05))
bpy.ops.mesh.primitive_cone_add(vertices=128, radius1=300, radius2=40, depth=21.9, location=OX + Vector((0, 120, 10.95))); om = bpy.context.object; om.data.materials.append(MARS)
bpy.ops.mesh.primitive_cone_add(vertices=8, radius1=12, depth=8.849, location=OX + Vector((40, -200, 4.42))); ev = bpy.context.object
ev.data.materials.append(planet_mat('everest', (.35, .32, .3), (.95, .95, 1), .3))
space_world()
sun_from((-.5, -1, .35), 3.6, (1, .95, .88)); sun_from((.8, .3, -.2), .3, (.5, .65, 1))
TL = [[0.0, (-1, -34, 3), (-1, 0, 0), 34], [4.4, (2, -26, 2), (1.5, 0, 0)], [8.8, (5.4, -13, 1.5), (5.4, 0, 0)],
      [15.6, tuple(OX + Vector((80, -330, 22))), tuple(OX + Vector((20, 60, 8)))], [22.6, tuple(OX + Vector((60, -260, 14))), tuple(OX + Vector((30, -120, 6)))],
      [28.6, (5.4, -12, 1.2), (5.4, 0, 0)], [33.6, (-1, -32, 2), (-1, 0, 0)], [41.0, (-1, -35, 2.5), (-1, 0, 0)]]
camera(TL, lens=34, clip=(.01, 20000)); settings(exposure=-.05)
# hard cuts instead of flying across 5,000 km
cam = sc.camera
for fc in cam.animation_data.action.fcurves:
    for k in fc.keyframe_points:
        if abs(k.co[0] - F(15.6)) < .5 or abs(k.co[0] - F(28.6)) < .5: pass
for o in (cam, bpy.data.objects['tgt']):
    for fc in o.animation_data.action.fcurves:
        for k in fc.keyframe_points:
            if abs(k.co[0] - F(8.8)) < .5 or abs(k.co[0] - F(22.6)) < .5: k.interpolation = 'CONSTANT'
def anchors():
    return {'earthC': Vector((-7.6, 0, 0)), 'earthT': Vector((-7.6, 0, R)), 'marsC': Vector((5.4, 0, 0)), 'marsT': Vector((5.4, 0, RM)),
            'marsR': Vector((5.4 + RM, 0, 0)), 'omT': OX + Vector((0, 120, 21.9)), 'evT': OX + Vector((40, -200, 8.849))}
run(41, anchors)
