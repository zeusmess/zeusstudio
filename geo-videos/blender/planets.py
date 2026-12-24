"""الأرض 3D ep. 7: all the planets fit between the Earth and the Moon (when the Moon is farthest, apogee 405,500 km,
centre to centre). Stacked vertically for the vertical frame. 1 unit = 1000 km. Diameters: NASA fact sheets."""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *

APO = 405.5
E = earth(); E.rotation_euler = (0, 0, math.radians(-120))
moon = uv_sphere('moon', 1.7374, planet_mat('moonm', (.35, .35, .36), (.75, .74, .72), 4.0), loc=(0, 0, APO))
P = [('mercury', 2.4395, ((.35, .33, .32), (.7, .66, .6)), False, 10.6), ('venus', 6.0518, ((.75, .55, .3), (.95, .85, .6)), False, 11.6),
     ('mars', 3.3895, ((.45, .12, .05), (.85, .4, .2)), False, 12.6), ('jupiter', 69.911, ((.6, .32, .15), (.98, .9, .75)), True, 14.2),
     ('saturn', 58.232, ((.7, .6, .4), (.95, .88, .65)), True, 15.8), ('uranus', 25.362, ((.45, .75, .8), (.7, .92, .95)), False, 17.2),
     ('neptune', 24.622, ((.12, .25, .7), (.3, .5, .95)), False, 18.4)]
z = R; objs = {}
for name, r, cols, bands, t in P:
    o = uv_sphere(name, r, planet_mat(name + 'm', cols[0], cols[1], 3.0 if not bands else 14.0, bands), loc=(0, 0, z + r), seg=96, rings=48)
    pop_in(o, t, t + .7); objs[name] = (o, z + r, r); z += 2 * r
ring = None
bpy.ops.mesh.primitive_circle_add(vertices=128, radius=58.232 * 2.27, fill_type='NGON'); ring = bpy.context.object
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.inset(thickness=58.232 * .95); bpy.ops.mesh.delete(type='FACE'); bpy.ops.object.mode_set(mode='OBJECT')
ring.data.materials.append(planet_mat('ringm', (.7, .62, .45), (.9, .85, .7), 30.0, True)); ring.location = (0, 0, objs['saturn'][1]); ring.rotation_euler = (math.radians(70), 0, math.radians(10))
pop_in(ring, 16.0, 16.8)
TOP = z            # top of Neptune
space_world()
sun_from((-.6, -1, .35), 3.4, (1, .96, .9)); sun_from((.8, .3, -.2), .25, (.5, .65, 1))
TL = [
    [0.0, (0, -28, 3), (0, 0, 1.0), 34], [3.6, (0, -40, 6), (0, 0, 4)],
    [7.6, (0, -430, 205), (0, 0, 205)], [10.2, (0, -60, 22), (0, 0, 18)], [13.0, (0, -260, 110), (0, 0, 100)],
    [17.0, (0, -330, 230), (0, 0, 215)], [19.6, (0, -440, 206), (0, 0, 205)], [24.0, (0, -440, 206), (0, 0, 205)],
    [27.0, (0, -70, 392), (0, 0, 393)], [31.0, (0, -75, 393), (0, 0, 393)], [34.0, (0, -450, 206), (0, 0, 205)], [41.0, (0, -470, 206), (0, 0, 205)],
]
camera(TL, lens=34, clip=(.05, 3000)); settings(exposure=-.05)
def anchors():
    o = {'earthC': Vector((0, 0, 0)), 'earthT': Vector((0, 0, R)), 'moonC': Vector((0, 0, APO)), 'moonB': Vector((0, 0, APO - 1.7374)),
         'gapLo': Vector((0, 0, TOP)), 'gapMid': Vector((0, 0, (TOP + APO - 1.7374) / 2))}
    for k, (ob, c, r) in objs.items(): o[k + 'C'] = Vector((0, 0, c)); o[k + 'R'] = Vector((r, 0, c))
    return o
run(41, anchors)
