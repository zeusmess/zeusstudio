"""الأرض 3D ep. 9: where does space begin? Burj Khalifa 828 m, Everest 8,849 m, airliners ~11 km, ozone layer ~15–35 km,
Kármán line 100 km (FAI), ISS ~400 km (NASA). 1 unit = 1 km; the Earth (r 6371) sits under Cairo."""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
RK = 6371.0
G = uv_sphere('ground', RK, earth_mat(name='ground'), loc=(0, 0, -RK), seg=256, rings=128)
G.rotation_mode = 'QUATERNION'; G.rotation_quaternion = d(30.04, 31.24).rotation_difference(Vector((0, 0, 1)))
burj = cube('burj', 1, (0, 0, .414), emissive('burjm', (.85, .9, 1), 1.2), scale=(.06, .06, .828))
bpy.ops.mesh.primitive_cone_add(vertices=6, radius1=9, depth=8.849, location=(6, 3, 8.849 / 2)); ev = bpy.context.object
ev.data.materials.append(planet_mat('rock', (.35, .3, .28), (.95, .95, 1), 1.2))
plane = cube('plane', 1, (-2, 0, 11), emissive('planem', (1, 1, 1), 3), scale=(.07, .45, .07))
M_OZ = emissive('ozone', (.3, 1, .55), 5)
for zz in (15, 35):                                   # ozone layer: two glowing rings at 15 and 35 km
    bpy.ops.mesh.primitive_torus_add(major_radius=45, minor_radius=.45, location=(0, 0, zz)); o = bpy.context.object; o.data.materials.append(M_OZ)
    pop_in(o, 17.8, 18.6)
bpy.ops.mesh.primitive_torus_add(major_radius=60, minor_radius=.8, location=(0, 0, 100)); kar = bpy.context.object
kar.data.materials.append(emissive('karm', (1, .75, .2), 8))
iss = cube('iss', 1, (0, 0, 400), emissive('issm', (1, 1, 1), 6), scale=(2, 6, .3))
pop_in(kar, 24.2, 25.2); pop_in(iss, 30.0, 30.8, 1.0)
# sky: blue near the ground -> black space, keyed with the camera's height
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear()
out = nt.nodes.new('ShaderNodeOutputWorld'); sk = value(nt, 'sky', 0.0)
mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; link(nt, sk.outputs[0], mx.inputs['Factor'])
mx.inputs[6].default_value = C(.35, .6, 1); mx.inputs[7].default_value = C(.004, .006, .015)
bg = node(nt, 'ShaderNodeBackground', Strength=1.0); link(nt, mx.outputs[2], bg.inputs[0]); link(nt, bg.outputs[0], out.inputs[0])
key_ctl('sky', [(0, 0), (12, .1), (19, .45), (25, .85), (30, 1), (41, 1)])
sun_from((-.4, -1, .6), 3.6, (1, .96, .9))
TL = [[0.0, (1.3, -2.4, .35), (0, 0, .5), 34], [4.2, (1.0, -2.0, .55), (0, 0, .45)], [8.6, (8, -24, 5), (5, 0, 5)],
      [13.2, (4, -40, 9), (2, 0, 8)], [17.6, (0, -110, 24), (0, 0, 22)], [23.6, (0, -230, 95), (0, 0, 85)],
      [29.6, (0, -620, 300), (0, 0, 240)], [35.6, (0, -760, 330), (0, 0, 230)], [41.0, (0, -800, 340), (0, 0, 230)]]
camera(TL, lens=34, clip=(.01, 30000)); settings(exposure=-.05)
def anchors():
    return {'burjT': Vector((0, 0, .828)), 'evT': Vector((6, 3, 8.849)), 'plane': Vector((-2, 0, 11)), 'oz15': Vector((-90, 0, 15)),
            'oz35': Vector((-90, 0, 35)), 'ozC': Vector((0, -90, 25)), 'kar': Vector((60, 0, 100)), 'karC': Vector((0, 0, 100)), 'iss': Vector((0, 0, 400)),
            'ground': Vector((0, 0, 0))}
run(41, anchors)
