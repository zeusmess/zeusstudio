"""Shared pieces for "الأرض 3D" episodes 7+ (on top of lib.py): true-texture Earth with animated caps,
planet / sun materials, tangent markers on the globe, keyed shader controls. 1 unit = 1000 km unless noted."""
import os, math
from lib import *

R = 6.371
def d(lat, lon):
    la, lo = math.radians(lat), math.radians(lon)
    return Vector((math.cos(la) * math.cos(lo), math.cos(la) * math.sin(lo), math.sin(la)))
def east(lon):
    lo = math.radians(lon); return Vector((-math.sin(lo), math.cos(lo), 0))
def north(lat, lon):
    la, lo = math.radians(lat), math.radians(lon)
    return Vector((-math.sin(la) * math.cos(lo), -math.sin(la) * math.sin(lo), math.cos(la)))

# ---- shader controls keyed over time ----
CTL = {}
def value(nt, name, v=0.0):
    n = nt.nodes.new('ShaderNodeValue'); n.outputs[0].default_value = v; CTL.setdefault(name, []).append(n); return n
def key_ctl(name, pts):
    for n in CTL[name]:
        for t, v in pts: n.outputs[0].default_value = v; n.outputs[0].keyframe_insert('default_value', frame=F(t))

def M(nt, op, a, b=None, clamp=False):
    m = node(nt, 'ShaderNodeMath'); m.operation = op; m.use_clamp = clamp
    for i, x in enumerate((a, b)):
        if x is None: continue
        if isinstance(x, (int, float)): m.inputs[i].default_value = x
        else: link(nt, x, m.inputs[i])
    return m.outputs[0]

def rim_add(nt, shader_out, color=(.35, .62, 1), power=3):
    lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = .5
    rim = node(nt, 'ShaderNodeEmission', Color=C(*color)); link(nt, M(nt, 'POWER', lw.outputs['Facing'], power), rim.inputs['Strength'])
    add = nt.nodes.new('ShaderNodeAddShader'); link(nt, shader_out, add.inputs[0]); link(nt, rim.outputs[0], add.inputs[1])
    return add.outputs[0]

def earth_mat(caps=(), name='earth'):
    """caps: [(name, direction Vector, rgb, glow)] -> spherical caps painted over the texture; their size is the control
    `<name>` = cos(angular radius) (1 = invisible) and `<name>A` = opacity."""
    def b(nt, out):
        tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); link(nt, tc.outputs['Object'], sep.inputs[0])
        lon = M(nt, 'ARCTAN2', sep.outputs['Y'], sep.outputs['X'])
        u = node(nt, 'ShaderNodeMath'); u.operation = 'MULTIPLY_ADD'; link(nt, lon, u.inputs[0]); u.inputs[1].default_value = 1 / (2 * math.pi); u.inputs[2].default_value = .5
        nrm = node(nt, 'ShaderNodeVectorMath'); nrm.operation = 'NORMALIZE'; link(nt, tc.outputs['Object'], nrm.inputs[0])
        sz = nt.nodes.new('ShaderNodeSeparateXYZ'); link(nt, nrm.outputs[0], sz.inputs[0])
        v = node(nt, 'ShaderNodeMath'); v.operation = 'MULTIPLY_ADD'; link(nt, M(nt, 'ARCSINE', sz.outputs['Z']), v.inputs[0]); v.inputs[1].default_value = 1 / math.pi; v.inputs[2].default_value = .5
        cv = nt.nodes.new('ShaderNodeCombineXYZ'); link(nt, u.outputs[0], cv.inputs[0]); link(nt, v.outputs[0], cv.inputs[1])
        img = nt.nodes.new('ShaderNodeTexImage'); img.image = bpy.data.images.load(os.path.join(HERE, 'tex', 'earth.jpg')); img.extension = 'EXTEND'
        link(nt, cv.outputs[0], img.inputs[0])
        col = img.outputs[0]; emit = None
        for cname, cdir, rgb, glow in caps:
            dot = node(nt, 'ShaderNodeVectorMath'); dot.operation = 'DOT_PRODUCT'; link(nt, nrm.outputs[0], dot.inputs[0]); dot.inputs[1].default_value = tuple(cdir.normalized())
            thr = value(nt, cname, 1.0); op = value(nt, cname + 'A', 1.0)
            mr = node(nt, 'ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHSTEP'; link(nt, dot.outputs['Value'], mr.inputs['Value'])
            link(nt, thr.outputs[0], mr.inputs['From Min']); link(nt, M(nt, 'ADD', thr.outputs[0], .004), mr.inputs['From Max'])
            fac = M(nt, 'MULTIPLY', mr.outputs[0], op.outputs[0])
            mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; link(nt, fac, mx.inputs['Factor'])
            link(nt, col, mx.inputs[6]); mx.inputs[7].default_value = C(*rgb); col = mx.outputs[2]
            # glowing edge
            edge = M(nt, 'MULTIPLY', M(nt, 'SUBTRACT', 1.0, M(nt, 'ABSOLUTE', M(nt, 'MULTIPLY', M(nt, 'SUBTRACT', dot.outputs['Value'], M(nt, 'ADD', thr.outputs[0], .002)), 400.0)), clamp=True), op.outputs[0])
            e = M(nt, 'MULTIPLY', edge, glow)
            emit = e if emit is None else M(nt, 'ADD', emit, e)
        p = node(nt, 'ShaderNodeBsdfPrincipled', Roughness=.62, **{'Specular IOR Level': .2}); link(nt, col, p.inputs['Base Color'])
        if emit is not None:
            p.inputs['Emission Color'].default_value = C(1, .85, .4); link(nt, emit, p.inputs['Emission Strength'])
        link(nt, rim_add(nt, p.outputs[0]), out.inputs[0])
    return mat(name, b)

def planet_mat(name, c1, c2, scale=3.0, bands=False, rough=.7, glow=(.6, .7, 1)):
    def b(nt, out):
        tc = nt.nodes.new('ShaderNodeTexCoord')
        if bands:
            mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (.3, .3, scale); link(nt, tc.outputs['Object'], mp.inputs[0])
            tx = node(nt, 'ShaderNodeTexWave', Scale=1.0, Distortion=6.0, Detail=4.0); tx.wave_type = 'BANDS'; tx.bands_direction = 'Z'
            link(nt, mp.outputs[0], tx.inputs['Vector']); fac = tx.outputs['Fac']
        else:
            tx = node(nt, 'ShaderNodeTexNoise', Scale=scale, Detail=8.0, Roughness=.65); link(nt, tc.outputs['Object'], tx.inputs['Vector']); fac = tx.outputs['Fac']
        r = ramp(nt, [(0.25, C(*c1)), (0.75, C(*c2))], fac)
        p = node(nt, 'ShaderNodeBsdfPrincipled', Roughness=rough); link(nt, r.outputs[0], p.inputs['Base Color'])
        link(nt, rim_add(nt, p.outputs[0], glow, 4), out.inputs[0])
    return mat(name, b)

def sun_mat(strength=6.0):
    def b(nt, out):
        tc = nt.nodes.new('ShaderNodeTexCoord')
        nz = node(nt, 'ShaderNodeTexNoise', Scale=.012, Detail=10.0, Roughness=.7); link(nt, tc.outputs['Object'], nz.inputs['Vector'])
        r = ramp(nt, [(0.3, C(1, .35, .02)), (.55, C(1, .7, .15)), (.8, C(1, .95, .6))], nz.outputs['Fac'])
        e = node(nt, 'ShaderNodeEmission', Strength=strength); link(nt, r.outputs[0], e.inputs['Color']); link(nt, e.outputs[0], out.inputs[0])
    return mat('sun', b)

def glow_shell(name, color, strength=1.5, power=4):
    def b(nt, out):
        lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = .5
        em = node(nt, 'ShaderNodeEmission', Color=C(*color), Strength=strength); tr = nt.nodes.new('ShaderNodeBsdfTransparent')
        mx = nt.nodes.new('ShaderNodeMixShader'); link(nt, M(nt, 'POWER', lw.outputs['Facing'], power), mx.inputs[0])
        link(nt, tr.outputs[0], mx.inputs[1]); link(nt, em.outputs[0], mx.inputs[2]); link(nt, mx.outputs[0], out.inputs[0])
    m = mat(name, b); return m

def earth(caps=(), seg=192, rings=96):
    return uv_sphere('earth', R, earth_mat(caps), seg=seg, rings=rings)

def tangent_plane(name, lat, lon, w, h, m, lift=.0015, r=R):
    """A flat w x h rectangle lying on the globe at (lat, lon)."""
    bpy.ops.mesh.primitive_plane_add(size=1); o = bpy.context.object; o.name = name; o.data.materials.append(m)
    n = d(lat, lon); o.location = n * (r + lift)
    o.rotation_euler = n.to_track_quat('Z', 'Y').to_euler(); o.scale = (w, h, 1); return o

def pop_in(o, t0, t1, s=None):
    """scale 0 -> s (default: the object's current scale) with an overshoot between t0 and t1 (hidden before t0)."""
    sv = tuple(o.scale) if s is None else (s if isinstance(s, tuple) else (s, s, s))
    key(o, F(0), scale=(0, 0, 0)); key(o, F(t0), scale=(0, 0, 0)); key(o, F(t1), scale=sv)
    for fc in o.animation_data.action.fcurves:
        for kp in fc.keyframe_points:
            kp.interpolation = 'BACK' if abs(kp.co[0] - F(t0)) < .5 else 'CONSTANT' if kp.co[0] < F(t0) - .5 else 'BEZIER'
            kp.easing = 'EASE_OUT'

def emissive(name, rgb, strength=6):
    return mat(name, emission(C(*rgb), strength))
