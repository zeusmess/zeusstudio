"""الأرض 3D ep. 3: all of Earth's water gathered into spheres (USGS Water Science School figures),
resting on a true-scale Earth (1 unit = 1000 km): all water 1,385 km across, liquid fresh water 272.8 km,
lakes + rivers 56.2 km."""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *

R = 6.371
def d(lat, lon):
    la, lo = math.radians(lat), math.radians(lon)
    return Vector((math.cos(la) * math.cos(lo), math.cos(la) * math.sin(lo), math.sin(la)))
def east(lon):
    lo = math.radians(lon); return Vector((-math.sin(lo), math.cos(lo), 0))

def earth_build(nt, out):
    tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); link(nt, tc.outputs['Object'], sep.inputs[0])
    lon = node(nt, 'ShaderNodeMath'); lon.operation = 'ARCTAN2'; link(nt, sep.outputs['Y'], lon.inputs[0]); link(nt, sep.outputs['X'], lon.inputs[1])
    u = node(nt, 'ShaderNodeMath'); u.operation = 'MULTIPLY_ADD'; link(nt, lon.outputs[0], u.inputs[0]); u.inputs[1].default_value = 1 / (2 * math.pi); u.inputs[2].default_value = .5
    ln = node(nt, 'ShaderNodeVectorMath'); ln.operation = 'LENGTH'; link(nt, tc.outputs['Object'], ln.inputs[0])
    sz = node(nt, 'ShaderNodeMath'); sz.operation = 'DIVIDE'; link(nt, sep.outputs['Z'], sz.inputs[0]); link(nt, ln.outputs['Value'], sz.inputs[1])
    la = node(nt, 'ShaderNodeMath'); la.operation = 'ARCSINE'; link(nt, sz.outputs[0], la.inputs[0])
    v = node(nt, 'ShaderNodeMath'); v.operation = 'MULTIPLY_ADD'; link(nt, la.outputs[0], v.inputs[0]); v.inputs[1].default_value = 1 / math.pi; v.inputs[2].default_value = .5
    cv = nt.nodes.new('ShaderNodeCombineXYZ'); link(nt, u.outputs[0], cv.inputs[0]); link(nt, v.outputs[0], cv.inputs[1])
    img = nt.nodes.new('ShaderNodeTexImage'); img.image = bpy.data.images.load(os.path.join(HERE, 'tex', 'earth.jpg')); img.extension = 'EXTEND'
    link(nt, cv.outputs[0], img.inputs[0])
    p = node(nt, 'ShaderNodeBsdfPrincipled', Roughness=.62, **{'Specular IOR Level': .2}); link(nt, img.outputs[0], p.inputs['Base Color'])
    lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = .5
    pw = node(nt, 'ShaderNodeMath'); pw.operation = 'POWER'; link(nt, lw.outputs['Facing'], pw.inputs[0]); pw.inputs[1].default_value = 3
    rim = node(nt, 'ShaderNodeEmission', Color=C(.35, .62, 1)); link(nt, pw.outputs[0], rim.inputs['Strength'])
    add = nt.nodes.new('ShaderNodeAddShader'); link(nt, p.outputs[0], add.inputs[0]); link(nt, rim.outputs[0], add.inputs[1])
    link(nt, add.outputs[0], out.inputs[0])
M_EARTH = mat('earth', earth_build)
earth = uv_sphere('earth', R, M_EARTH, seg=160, rings=80)

def water_build(color, glow):
    def b(nt, out):
        p = node(nt, 'ShaderNodeBsdfPrincipled', **{'Base Color': color, 'Roughness': .03, 'IOR': 1.33, 'Transmission Weight': .3, 'Coat Weight': 1.0, 'Coat Roughness': .02, 'Specular IOR Level': .8})
        lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = .4
        em = node(nt, 'ShaderNodeEmission', Color=C(.55, .85, 1)); 
        m = node(nt, 'ShaderNodeMath'); m.operation = 'MULTIPLY'; link(nt, lw.outputs['Facing'], m.inputs[0]); m.inputs[1].default_value = glow
        link(nt, m.outputs[0], em.inputs['Strength'])
        add = nt.nodes.new('ShaderNodeAddShader'); link(nt, p.outputs[0], add.inputs[0]); link(nt, em.outputs[0], add.inputs[1])
        link(nt, add.outputs[0], out.inputs[0])
    return b

SPH = {  # name: (radius, lat, lon, colour)
    'all':   (1.385 / 2, 27.0, 30.5, C(.01, .16, .75)),
    'fresh': (.2728 / 2, 23.5, 45.5, C(.03, .45, .95)),
    'lakes': (.0562 / 2, 22.2, 41.6, C(.05, .8, .75)),
}
objs = {}
for k, (r, la, lo, col) in SPH.items():
    m = mat('w_' + k, water_build(col, .9))
    bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=48, radius=r, location=(0, 0, r))
    o = bpy.context.object; bpy.ops.object.shade_smooth(); o.data.materials.append(m)
    bpy.ops.object.origin_set(type='ORIGIN_CURSOR')        # origin at the contact point (world 0)
    n = d(la, lo); o.location = n * R; o.rotation_euler = n.to_track_quat('Z', 'Y').to_euler()
    objs[k] = (o, r, la, lo)

def grow(k, t0, t1):
    o = objs[k][0]
    key(o, F(0), scale=(0, 0, 0)); key(o, F(t0), scale=(0.001, 0.001, 0.001)); key(o, F(t1), scale=(1, 1, 1))
    for fc in o.animation_data.action.fcurves:
        for kp in fc.keyframe_points: kp.interpolation = 'BACK' if kp.co[0] >= F(t1) - 1 else 'BEZIER'
        fc.keyframe_points[-2].interpolation = 'BACK'; fc.keyframe_points[-2].easing = 'EASE_OUT'
grow('all', 6.6, 7.8); grow('fresh', 16.4, 17.4); grow('lakes', 21.6, 22.4)

space_world()
sun_from(d(30, 60) * 1 + Vector((0, 0, .4)), 3.6, (1, .96, .9))
sun_from(d(-20, -60), .3, (.5, .65, 1))

def cam_at(lat, lon, dist, up=0.0, tlat=None, tlon=None, tr=0.0, tz=0.0):
    c = d(lat, lon) * dist + Vector((0, 0, up))
    t = d(tlat if tlat is not None else lat, tlon if tlon is not None else lon) * tr + Vector((0, 0, tz))
    return [tuple(c), tuple(t)]
cA = objs['all']; cF = objs['fresh']; cL = objs['lakes']
cen = lambda k: d(objs[k][2], objs[k][3]) * (R + objs[k][1])
mid = (cen('all') + cen('fresh')) / 2
fl = (cen('fresh') + cen('lakes')) / 2
TL = [
    [0.0] + cam_at(18, -28, 26, tz=-1.3) + [34],
    [5.6] + cam_at(22, 18, 25, tz=-1.2),
    [8.6] + cam_at(30, 27, 15.5, tr=R * .92, tz=-.6),
    [12.6] + cam_at(30, 30, 14.6, tr=R * .95, tz=-.4),
    [16.0] + [tuple(mid + d(40, 37) * 5.0 + Vector((0, 0, .2))), tuple(mid + Vector((0, 0, -.9)))],
    [20.4] + [tuple(mid + d(38, 40) * 4.4 + Vector((0, 0, .2))), tuple(mid + Vector((0, 0, -.8)))],
    [23.4] + [tuple(fl + d(36, 44) * 1.55 + Vector((0, 0, .1))), tuple(fl + Vector((0, 0, -.28)))],
    [27.8] + [tuple(fl + d(36, 46) * 1.45 + Vector((0, 0, .1))), tuple(fl + Vector((0, 0, -.26)))],
    [31.6] + cam_at(28, 32, 17, tr=R * .9, tz=-.8),
    [41.0] + cam_at(26, 28, 24, tz=-1.4),
]
camera(TL, lens=34, clip=(.002, 500))
settings(exposure=-.05)

def anchors():
    o = {}
    for k, (ob, r, la, lo) in objs.items():
        c = cen(k); e = east(lo); n = d(la, lo)
        o[k + 'C'] = c; o[k + 'L'] = c - e * r; o[k + 'R'] = c + e * r; o[k + 'T'] = c + n * r
    o['egypt'] = d(27, 30.5) * R
    return o
run(41, anchors)
