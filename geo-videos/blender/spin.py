"""الأرض 3D ep. 6: what if the Earth suddenly stopped spinning?
Earth spins (1,670 km/h at the equator, ~1,450 km/h in Cairo), stops; the air keeps going (cloud shell),
the oceans drift to the poles and the equator dries into one land belt (stylised, after Esri's model),
then the terminator shows a day that would last a year. 1 unit = 1000 km."""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *

R = 6.371
def d(lat, lon):
    la, lo = math.radians(lat), math.radians(lon)
    return Vector((math.cos(la) * math.cos(lo), math.cos(la) * math.sin(lo), math.sin(la)))

# ---- animated controls (Value nodes keyed per frame) ----
ctl = {}
def value(nt, name, v=0.0):
    n = nt.nodes.new('ShaderNodeValue'); n.outputs[0].default_value = v; ctl.setdefault(name, []).append(n); return n
def key_ctl(name, pts):
    for n in ctl[name]:
        for t, v in pts: n.outputs[0].default_value = v; n.outputs[0].keyframe_insert('default_value', frame=F(t))

def math_n(nt, op, a, b=None, clamp=False):
    m = node(nt, 'ShaderNodeMath'); m.operation = op; m.use_clamp = clamp
    for i, x in enumerate((a, b)):
        if x is None: continue
        if isinstance(x, (int, float)): m.inputs[i].default_value = x
        else: link(nt, x, m.inputs[i])
    return m.outputs[0]

def earth_build(nt, out):
    tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); link(nt, tc.outputs['Object'], sep.inputs[0])
    lon = math_n(nt, 'ARCTAN2', sep.outputs['Y'], sep.outputs['X'])
    u = node(nt, 'ShaderNodeMath'); u.operation = 'MULTIPLY_ADD'; link(nt, lon, u.inputs[0]); u.inputs[1].default_value = 1 / (2 * math.pi); u.inputs[2].default_value = .5
    ln = node(nt, 'ShaderNodeVectorMath'); ln.operation = 'LENGTH'; link(nt, tc.outputs['Object'], ln.inputs[0])
    sz = math_n(nt, 'DIVIDE', sep.outputs['Z'], ln.outputs['Value'])
    la = math_n(nt, 'ARCSINE', sz)
    v = node(nt, 'ShaderNodeMath'); v.operation = 'MULTIPLY_ADD'; link(nt, la, v.inputs[0]); v.inputs[1].default_value = 1 / math.pi; v.inputs[2].default_value = .5
    cv = nt.nodes.new('ShaderNodeCombineXYZ'); link(nt, u.outputs[0], cv.inputs[0]); link(nt, v.outputs[0], cv.inputs[1])
    img = nt.nodes.new('ShaderNodeTexImage'); img.image = bpy.data.images.load(os.path.join(HERE, 'tex', 'earth.jpg')); img.extension = 'EXTEND'
    link(nt, cv.outputs[0], img.inputs[0])
    # ocean mask from the texture (blue clearly above red)
    rgb = nt.nodes.new('ShaderNodeSeparateColor'); link(nt, img.outputs[0], rgb.inputs[0])
    ocean = math_n(nt, 'MULTIPLY', math_n(nt, 'SUBTRACT', rgb.outputs['Blue'], rgb.outputs['Red']), 6.0, clamp=True)
    az = math_n(nt, 'ABSOLUTE', sz)
    band = value(nt, 'band', 0.0)      # |sin lat| below which the sea has drained
    cap = value(nt, 'cap', 1.0)        # |sin lat| above which the land is flooded
    dry = math_n(nt, 'SUBTRACT', 1.0, math_n(nt, 'SMOOTHSTEP', az, None)) if False else None
    sm1 = node(nt, 'ShaderNodeMapRange'); sm1.interpolation_type = 'SMOOTHSTEP'; link(nt, az, sm1.inputs['Value'])
    link(nt, band.outputs[0], sm1.inputs['From Min']); b2 = math_n(nt, 'ADD', band.outputs[0], .06); link(nt, b2, sm1.inputs['From Max'])
    sm1.inputs['To Min'].default_value = 1; sm1.inputs['To Max'].default_value = 0
    drymask = math_n(nt, 'MULTIPLY', sm1.outputs[0], ocean)
    sm2 = node(nt, 'ShaderNodeMapRange'); sm2.interpolation_type = 'SMOOTHSTEP'; link(nt, az, sm2.inputs['Value'])
    c2 = math_n(nt, 'SUBTRACT', cap.outputs[0], .05); link(nt, c2, sm2.inputs['From Min']); link(nt, cap.outputs[0], sm2.inputs['From Max'])
    sand = nt.nodes.new('ShaderNodeMix'); sand.data_type = 'RGBA'; link(nt, drymask, sand.inputs['Factor'])
    link(nt, img.outputs[0], sand.inputs[6]); sand.inputs[7].default_value = C(.62, .47, .30)
    sea = nt.nodes.new('ShaderNodeMix'); sea.data_type = 'RGBA'; link(nt, sm2.outputs[0], sea.inputs['Factor'])
    link(nt, sand.outputs[2], sea.inputs[6]); sea.inputs[7].default_value = C(.02, .10, .38)
    p = node(nt, 'ShaderNodeBsdfPrincipled', Roughness=.62, **{'Specular IOR Level': .2}); link(nt, sea.outputs[2], p.inputs['Base Color'])
    lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = .5
    pw = math_n(nt, 'POWER', lw.outputs['Facing'], 3)
    rim = node(nt, 'ShaderNodeEmission', Color=C(.35, .62, 1)); link(nt, pw, rim.inputs['Strength'])
    add = nt.nodes.new('ShaderNodeAddShader'); link(nt, p.outputs[0], add.inputs[0]); link(nt, rim.outputs[0], add.inputs[1])
    link(nt, add.outputs[0], out.inputs[0])
earth = uv_sphere('earth', R, mat('earth', earth_build), seg=160, rings=80)

def cloud_build(nt, out):
    tc = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 1, 2.2); link(nt, tc.outputs['Object'], mp.inputs[0])
    nz = node(nt, 'ShaderNodeTexNoise', Scale=.55, Detail=6.0, Roughness=.6); link(nt, mp.outputs[0], nz.inputs['Vector'])
    r = ramp(nt, [(0.0, C(0, 0, 0)), (.56, C(0, 0, 0)), (.72, C(1, 1, 1)), (1, C(1, 1, 1))], nz.outputs['Fac'])
    st = value(nt, 'cloudA', .55)
    a = math_n(nt, 'MULTIPLY', r.outputs[0], st.outputs[0])
    p = node(nt, 'ShaderNodeBsdfPrincipled', **{'Base Color': C(1, 1, 1), 'Roughness': .9})
    tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader')
    link(nt, a, mx.inputs[0]); link(nt, tr.outputs[0], mx.inputs[1]); link(nt, p.outputs[0], mx.inputs[2]); link(nt, mx.outputs[0], out.inputs[0])
M_CL = mat('clouds', cloud_build); M_CL.blend_method = 'BLEND' if hasattr(M_CL, 'blend_method') else None
clouds = uv_sphere('clouds', R * 1.012, M_CL, seg=128, rings=64)

# ---- spin: earth 15 deg/s (story), stops at 9.8 s, resumes slowly at 31.5 s; the air keeps going ----
RATE = 15.0
T_STOP, T_GO = 9.8, 31.5
th0 = -101.0
def th(t):  # earth rotation (deg)
    if t <= T_STOP: return th0 + RATE * t
    if t <= T_GO: return th0 + RATE * T_STOP
    u = t - T_GO; return th0 + RATE * T_STOP + 0.5 * 6.0 * min(u, 2.5) ** 2 + 15.0 * max(0, u - 2.5)
def thc(t):  # clouds: keep moving after the stop (faster: storm), easing back by 24 s
    if t <= T_STOP: return th(t)
    base = th0 + RATE * T_STOP
    u = t - T_STOP
    return base + 40.0 * u - 0.5 * (40.0 - 8.0) / 14.0 * min(u, 14.0) ** 2 + (0 if u < 14 else 0)
for f in range(1, F(41) + 1):
    t = (f - 1) / FPS
    earth.rotation_euler = (0, 0, math.radians(th(t))); earth.keyframe_insert('rotation_euler', frame=f)
    clouds.rotation_euler = (0, 0, math.radians(thc(t))); clouds.keyframe_insert('rotation_euler', frame=f)
for o in (earth, clouds):
    for fc in o.animation_data.action.fcurves:
        for k in fc.keyframe_points: k.interpolation = 'LINEAR'

key_ctl('band', [(0, 0), (17.6, 0), (23.6, .42), (31.2, .42), (34.5, 0)])
key_ctl('cap', [(0, 1.0), (17.6, 1.0), (23.6, .64), (31.2, .64), (34.5, 1.0)])
key_ctl('cloudA', [(0, .55), (9.6, .55), (10.4, .9), (17.0, .8), (23, .45), (41, .5)])
for n in ctl['band'] + ctl['cap'] + ctl['cloudA']:
    pass

space_world()
SUN_DIR = d(8, 5)
sun_from(SUN_DIR, 4.0, (1, .96, .9))
sun_from(d(-10, 180), .06, (.5, .65, 1))

def cam(lat, lon, dist, tz=-0.5, lens=None):
    k = [tuple(d(lat, lon) * dist), (0, 0, tz)]
    return k + ([lens] if lens else [])
TL = [
    [0.0] + cam(16, 38, 30, -.8, 34),
    [3.6] + cam(22, 40, 27, -.6),
    [7.6] + cam(26, 42, 21, 1.2),
    [9.8] + cam(24, 42, 22, .6),
    [12.0] + cam(14, 30, 25, -.4),
    [16.8] + cam(12, 26, 26, -.6),
    [19.5] + cam(38, 16, 27, -.2),
    [24.4] + cam(42, 20, 26, 0),
    [26.6] + cam(16, 72, 27, -.6),
    [30.8] + cam(14, 92, 28, -.6),
    [33.0] + cam(20, 46, 29, -.7),
    [41.0] + cam(18, 40, 31, -.9),
]
camera(TL, lens=34, clip=(.01, 500))
settings(exposure=-.05)

CAIRO = d(30.04, 31.24) * R
def anchors():
    mw = earth.matrix_world
    cam_o = sc.camera.matrix_world.translation
    vd = cam_o.normalized()
    eq = Vector((vd.x, vd.y, 0)).normalized() * R        # equator point facing the camera
    return {'cairo': mw @ CAIRO, 'eq': eq, 'np': Vector((0, 0, R)), 'sp': Vector((0, 0, -R)),
            'midN': d(55, math.degrees(math.atan2(vd.y, vd.x))) * R, 'center': Vector((0, 0, 0)),
            'term': d(0, 95) * R}
run(41, anchors)
