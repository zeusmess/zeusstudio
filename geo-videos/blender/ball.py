"""الأرض 3D ep. 8: every human gathered into one ball (1 unit = 100 m, true-scale landmarks).
8.2 billion people (UN WPP 2024) x ~62 kg / ~985 kg per m3 = ~0.52 km3 -> a ball ~990 m across (just under 1 km).
Dropped in the ocean (361 million km2) it lifts the sea ~0.0014 mm. Humans = ~0.01% of living carbon (Bar-On 2018).
Everything we have built = ~1.1 trillion tonnes (Elhacham 2020), more than all living biomass; at ~2 t/m3 that is a ball
~10.2 km across, taller than Everest (8,849 m). The little figures are enlarged so they can be seen."""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
import numpy as np

PYR_H, PYR_B = 1.466, 2.303
RB = 4.95                       # human ball radius (990 m across)
RG = 51.0                       # built-mass ball radius (10.2 km across)
SEA0, SEA1 = 20.0, 27.0         # ocean chapter
CB = Vector((0, 0, RB))         # ball centre when resting on the ground
def zband(nt, scale, src='Object'):
    tc = nt.nodes.new('ShaderNodeTexCoord')
    w = nt.nodes.new('ShaderNodeTexWave'); w.wave_type = 'BANDS'; w.bands_direction = 'Z'; w.inputs['Scale'].default_value = scale
    w.inputs['Distortion'].default_value = 0; link(nt, tc.outputs[src], w.inputs['Vector']); return w, tc

def stone_build(nt, out):
    w, tc = zband(nt, 22)
    n = node(nt, 'ShaderNodeTexNoise', Scale=9.0, Detail=8.0); link(nt, tc.outputs['Object'], n.inputs['Vector'])
    m = node(nt, 'ShaderNodeMath'); m.operation = 'MULTIPLY'; link(nt, w.outputs['Fac'], m.inputs[0]); link(nt, n.outputs['Fac'], m.inputs[1])
    r = ramp(nt, [(0, C(.55, .4, .24)), (.35, C(.78, .62, .4)), (1, C(.93, .8, .58))], m.outputs[0])
    p = node(nt, 'ShaderNodeBsdfPrincipled', Roughness=.9); link(nt, r.outputs[0], p.inputs['Base Color'])
    b = nt.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value = .35; link(nt, w.outputs['Fac'], b.inputs['Height']); link(nt, b.outputs[0], p.inputs['Normal'])
    link(nt, p.outputs[0], out.inputs[0])
M_STONE = mat('stone', stone_build)

def sand_build(nt, out):
    tc = nt.nodes.new('ShaderNodeTexCoord')
    n = node(nt, 'ShaderNodeTexNoise', Scale=.35, Detail=6.0); link(nt, tc.outputs['Object'], n.inputs['Vector'])
    n2 = node(nt, 'ShaderNodeTexNoise', Scale=6.0, Detail=4.0); link(nt, tc.outputs['Object'], n2.inputs['Vector'])
    r = ramp(nt, [(.3, C(.6, .38, .18)), (.7, C(.86, .6, .34))], n.outputs['Fac'])
    p = node(nt, 'ShaderNodeBsdfPrincipled', Roughness=1.0, **{'Specular IOR Level': .05}); link(nt, r.outputs[0], p.inputs['Base Color'])
    b = nt.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value = .25; link(nt, n2.outputs['Fac'], b.inputs['Height']); link(nt, b.outputs[0], p.inputs['Normal'])
    link(nt, p.outputs[0], out.inputs[0])
M_SAND = mat('sand', sand_build)

M_WHITE = mat('white', principled(C(.86, .84, .8), .45))
def glass_build(tint, bands):
    def b(nt, out):
        w, tc = zband(nt, bands)
        r = ramp(nt, [(0, C(*tint)), (.85, C(*tint)), (.9, C(.75, .78, .8)), (1, C(.75, .78, .8))], w.outputs['Fac'], 'CONSTANT')
        rough = ramp(nt, [(0, C(.06, .06, .06)), (.85, C(.06, .06, .06)), (.9, C(.4, .4, .4))], w.outputs['Fac'], 'CONSTANT')
        p = node(nt, 'ShaderNodeBsdfPrincipled', Metallic=.85); link(nt, r.outputs[0], p.inputs['Base Color']); link(nt, rough.outputs[0], p.inputs['Roughness'])
        link(nt, p.outputs[0], out.inputs[0])
    return b
M_GLASS_BK = mat('glass_bk', glass_build((.42, .5, .58), 130))
def mesh_from(name, verts, faces, m):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    return obj(name, me, m)

def pyramid(name, x, m, base=PYR_B, h=PYR_H, z0=0.0):
    b = base / 2
    return mesh_from(name, [(-b, -b, 0), (b, -b, 0), (b, b, 0), (-b, b, 0), (0, 0, h)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (3, 2, 1, 0)], m)

def lathe(name, prof, m, n=48):
    """prof: [(r, z)] bottom to top -> surface of revolution"""
    verts, faces = [], []
    for r, z in prof:
        for i in range(n):
            a = 2 * math.pi * i / n; verts.append((r * math.cos(a), r * math.sin(a), z))
    for j in range(len(prof) - 1):
        for i in range(n):
            a0, a1 = j * n + i, j * n + (i + 1) % n; faces.append((a0, a1, a1 + n, a0 + n))
    o = mesh_from(name, verts, faces, m)
    for p in o.data.polygons: p.use_smooth = True
    return o

def join(objs, name):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]; bpy.ops.object.join(); o = bpy.context.object; o.name = name
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); return o


rng = np.random.default_rng(7)

# ---- ground, pyramid, Burj ----
bpy.ops.mesh.primitive_plane_add(size=6000, location=(0, 0, 0)); ground = bpy.context.object; ground.data.materials.append(M_SAND)
pyr = pyramid('pyramid', 0, M_STONE); pyr.location = (-6.9, -1.2, 0); pyr.rotation_euler = (0, 0, math.radians(8))
parts = []
tiers = 27; top_body = 5.85
for i in range(tiers):
    z0 = top_body * i / tiers; z1 = top_body * (i + 1) / tiers
    for k in range(3):
        cut = (i + k * 3) // 9            # each wing steps back at a different height (spiral)
        L = max(.06, .78 - .12 * (i // 3) - .05 * cut - .03 * k * (i > 6))
        if L <= .07 and i > 20: continue
        a = math.radians(90 + 120 * k)
        bpy.ops.mesh.primitive_cube_add(size=1, location=(math.cos(a) * L / 2, math.sin(a) * L / 2, (z0 + z1) / 2))
        c = bpy.context.object; c.scale = (L, .22, z1 - z0); c.rotation_euler = (0, 0, a); parts.append(c)
core = lathe('bk_core', [(.16, 0), (.13, top_body), (.09, 6.6), (.05, 7.3), (.02, 8.0), (.004, 8.28), (0, 8.281)], M_GLASS_BK, n=24)
for p in parts: p.data.materials.append(M_GLASS_BK)
bk = join(parts + [core], 'burj'); bk.location = (7.6, 0, 0)


def rise(o, t0, t1):
    key(o, F(0), scale=(1, 1, .001)); key(o, F(t0), scale=(1, 1, .001)); key(o, F(t1), scale=(1, 1, 1)); ease_all(o)
rise(pyr, 12.6, 13.8); rise(bk, 14.6, 16.4)

# ---- a little clay person (origin at the centre, standing along +Z) ----
def person_mesh():
    ps = []
    bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=.062, location=(0, 0, .155)); ps.append((bpy.context.object, 1))
    ps.append((lathe('body', [(0, -.2), (.05, -.2), (.055, -.05), (.088, .05), (.075, .09), (0, .1)], None, n=10), 0))
    for s in (-1, 1):
        bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=.022, depth=.17, location=(s * .105, 0, .015), rotation=(0, s * .22, 0)); ps.append((bpy.context.object, 0))
    def rnd_mat(name, cols):
        def b(nt, out):
            oi = nt.nodes.new('ShaderNodeObjectInfo')
            r = ramp(nt, [(i / len(cols), C(*c)) for i, c in enumerate(cols)], oi.outputs['Random'], 'CONSTANT')
            p = node(nt, 'ShaderNodeBsdfPrincipled', Roughness=.55); link(nt, r.outputs[0], p.inputs['Base Color']); link(nt, p.outputs[0], out.inputs[0])
        return mat(name, b)
    cloth = rnd_mat('cloth', [(.95, .45, .03), (.02, .32, .62), (.8, .06, .08), (.02, .45, .3), (.9, .82, .68), (.95, .68, .05), (.25, .08, .45), (.03, .5, .6)])
    skin = rnd_mat('skin', [(.78, .5, .33), (.35, .17, .08), (.6, .34, .19), (.85, .62, .46), (.2, .09, .045), (.5, .27, .14)])
    for o, k in ps:
        o.data.materials.clear(); o.data.materials.append(cloth); o.data.materials.append(skin)
        for p in o.data.polygons: p.material_index = k; p.use_smooth = True
    j = join([o for o, _ in ps], 'person'); j.location = (0, 0, -500); return j
person = person_mesh(); 

def instancer(name, n, src):
    """points object whose vertices carry `rot` (euler) and `scl`; src is instanced on them"""
    me = bpy.data.meshes.new(name); me.vertices.add(n)
    me.attributes.new('rot', 'FLOAT_VECTOR', 'POINT'); me.attributes.new('scl', 'FLOAT_VECTOR', 'POINT')
    o = obj(name, me); ng = bpy.data.node_groups.new(name, 'GeometryNodeTree')
    ng.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry'); ng.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    gi, go = ng.nodes.new('NodeGroupInput'), ng.nodes.new('NodeGroupOutput'); m2p = ng.nodes.new('GeometryNodeMeshToPoints')
    iop = ng.nodes.new('GeometryNodeInstanceOnPoints'); inf = ng.nodes.new('GeometryNodeObjectInfo'); inf.inputs['Object'].default_value = src; inf.inputs['As Instance'].default_value = True
    L = ng.links.new
    L(gi.outputs[0], m2p.inputs['Mesh']); L(m2p.outputs[0], iop.inputs['Points']); L(inf.outputs['Geometry'], iop.inputs['Instance'])
    for attr, sock in (('rot', 'Rotation'), ('scl', 'Scale')):
        na = ng.nodes.new('GeometryNodeInputNamedAttribute'); na.data_type = 'FLOAT_VECTOR'; na.inputs['Name'].default_value = attr; L(na.outputs['Attribute'], iop.inputs[sock])
    L(iop.outputs[0], go.inputs[0]); o.modifiers.new('gn', 'NODES').node_group = ng; return o
def write(o, co, rot=None, scl=None):
    me = o.data; me.vertices.foreach_set('co', co.astype(np.float32).ravel())
    if rot is not None: me.attributes['rot'].data.foreach_set('vector', rot.astype(np.float32).ravel())
    if scl is not None: me.attributes['scl'].data.foreach_set('vector', scl.astype(np.float32).ravel())
    me.update()

def fib(n):
    i = np.arange(n) + .5; ph = np.arccos(1 - 2 * i / n); th = np.pi * (1 + 5 ** .5) * i
    return np.stack([np.cos(th) * np.sin(ph), np.sin(th) * np.sin(ph), np.cos(ph)], 1)
def eulers(dirs, spin):
    out = np.zeros((len(dirs), 3))
    for k, v in enumerate(dirs):
        q = Vector(v).to_track_quat('Z', 'Y') @ __import__('mathutils').Quaternion((0, 0, 1), spin[k]); out[k] = q.to_euler()
    return out

# ---- the crowd ----
N = 5600
DIR = fib(N) + rng.normal(0, .006, (N, 3)); DIR /= np.linalg.norm(DIR, axis=1)[:, None]
ROT = eulers(DIR, rng.uniform(0, 6.28, N)); SCL = np.repeat(rng.uniform(.85, 1.15, N)[:, None], 3, 1)
delay = rng.uniform(0, 1.9, N) * (.35 + .65 * (DIR[:, 2] + 1) / 2) ; dist = rng.uniform(7, 26, N); swirl = rng.uniform(1.2, 2.6, N); tum = rng.normal(0, 5, (N, 3))
crowd = instancer('crowd', N, person)
core = uv_sphere('core', RB * .965, mat('corem', principled(C(.12, .05, .03), .9)), seg=64, rings=32)

# ---- built-mass ball: a planet of buildings ----
def bld_build(nt, out):
    tc = nt.nodes.new('ShaderNodeTexCoord'); oi = nt.nodes.new('ShaderNodeObjectInfo')
    br = nt.nodes.new('ShaderNodeTexBrick'); br.inputs['Scale'].default_value = 9; br.inputs['Mortar Size'].default_value = .035; br.offset = 0
    br.inputs['Color1'].default_value = C(1, .62, .22); br.inputs['Color2'].default_value = C(0, 0, 0); br.inputs['Mortar'].default_value = C(0, 0, 0); br.inputs['Bias'].default_value = .55
    sp = nt.nodes.new('ShaderNodeSeparateXYZ'); link(nt, tc.outputs['Object'], sp.inputs[0]); cb = nt.nodes.new('ShaderNodeCombineXYZ')
    ad = nt.nodes.new('ShaderNodeMath'); link(nt, sp.outputs['X'], ad.inputs[0]); link(nt, sp.outputs['Y'], ad.inputs[1]); link(nt, ad.outputs[0], cb.inputs[0]); link(nt, sp.outputs['Z'], cb.inputs[1]); link(nt, cb.outputs[0], br.inputs['Vector'])
    r = ramp(nt, [(0, C(.1, .13, .18)), (.5, C(.26, .27, .3)), (1, C(.17, .14, .13))], oi.outputs['Random'])
    p = node(nt, 'ShaderNodeBsdfPrincipled', Roughness=.7, **{'Emission Strength': .8}); link(nt, r.outputs[0], p.inputs['Base Color']); link(nt, br.outputs['Color'], p.inputs['Emission Color']); link(nt, p.outputs[0], out.inputs[0])
M_BLD = mat('bld', bld_build)
bld = cube('bldg', 1, (0, 0, -520), M_BLD); NB = 5200
bd = fib(NB); bh = rng.gamma(2.0, 1.1, NB) + 1.2; bw = rng.uniform(1.1, 2.0, (NB, 2))
giant = instancer('giant', NB, bld); write(giant, bd * (RG - 2.2 + bh[:, None] / 2), eulers(bd, rng.uniform(0, 1.57, NB)), np.concatenate([bw, bh[:, None]], 1))
gcore = uv_sphere('gcore', RG - 2.0, mat('gcorem', principled(C(.1, .1, .11), .9)), seg=96, rings=48)
GX, GY = 0, 150
for o in (giant, gcore): o.location = (GX, GY, RG); o.parent = None
def ev_build(nt, out):
    g = nt.nodes.new('ShaderNodeNewGeometry'); s = nt.nodes.new('ShaderNodeSeparateXYZ'); link(nt, g.outputs['Position'], s.inputs[0]); tc = nt.nodes.new('ShaderNodeTexCoord')
    n = node(nt, 'ShaderNodeTexNoise', Scale=.12, Detail=9.0); link(nt, tc.outputs['Object'], n.inputs['Vector'])
    a = nt.nodes.new('ShaderNodeMath'); a.operation = 'MULTIPLY_ADD'; link(nt, n.outputs['Fac'], a.inputs[0]); a.inputs[1].default_value = 55; link(nt, s.outputs['Z'], a.inputs[2])
    m = nt.nodes.new('ShaderNodeMath'); m.operation = 'DIVIDE'; link(nt, a.outputs[0], m.inputs[0]); m.inputs[1].default_value = 130
    r = ramp(nt, [(.5, C(.22, .17, .15)), (.6, C(.9, .92, .98))], m.outputs[0]); p = node(nt, 'ShaderNodeBsdfPrincipled', Roughness=.85); link(nt, r.outputs[0], p.inputs['Base Color']); link(nt, p.outputs[0], out.inputs[0])
def mountain(h=88.49, r=105, n=72, m=34):
    ph = rng.uniform(0, 6.28, 8); vs, fs = [], []
    for j in range(m + 1):
        u = j / m
        for i in range(n):
            a = 2 * math.pi * i / n; ridge = sum(math.sin(a * k + ph[k] + u * 3) / k for k in (3, 5, 7)) * .5 + .12 * rng.normal()
            z = h * (1 - u) ** 1.35 * (1 + .16 * ridge * min(1, u * 5)) ; rr = r * u * (1 + .06 * ridge); vs.append((rr * math.cos(a), rr * math.sin(a), max(z, -1) if u < 1 else -1))
    for j in range(m):
        for i in range(n): fs.append((j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n))
    return mesh_from('everest', vs, fs, mat('ev', ev_build))
ev = mountain(); ev.location = (118, 190, 0)
T_G = 33.4
for o in (giant, gcore, ev):
    x, y, z = o.location; t1 = T_G + (1.9 if o is not ev else 2.6)      # grow from the ground up
    for t, k in ((0, .001), (T_G, .001), (t1, 1)): key(o, F(t), loc=(x, y, z * k), scale=(k, k, k))
    ease_all(o)

# ---- ocean ----
def sea_build(nt, out):
    g = nt.nodes.new('ShaderNodeNewGeometry'); ln = nt.nodes.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'; link(nt, g.outputs['Position'], ln.inputs[0])
    tv = nt.nodes.new('ShaderNodeValue'); av = nt.nodes.new('ShaderNodeValue'); SEA['t'] = tv; SEA['a'] = av
    def M(op, a, b):
        m = nt.nodes.new('ShaderNodeMath'); m.operation = op
        for i, x in enumerate((a, b)):
            if isinstance(x, (int, float)): m.inputs[i].default_value = x
            elif x is not None: link(nt, x, m.inputs[i])
        return m.outputs[0]
    ring = M('SINE', M('SUBTRACT', M('MULTIPLY', ln.outputs['Value'], 1.5), M('MULTIPLY', tv.outputs[0], 7.0)), None)
    fall = M('DIVIDE', av.outputs[0], M('ADD', M('MULTIPLY', ln.outputs['Value'], .12), 1.0))
    w = nt.nodes.new('ShaderNodeTexNoise'); w.noise_dimensions = '4D'; w.inputs['Scale'].default_value = .5; w.inputs['Detail'].default_value = 7; link(nt, g.outputs['Position'], w.inputs['Vector']); link(nt, M('MULTIPLY', tv.outputs[0], .5), w.inputs['W'])
    hh = M('ADD', M('MULTIPLY', ring, fall), M('MULTIPLY', w.outputs['Fac'], 1.3))
    b = nt.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value = .55; b.inputs['Distance'].default_value = .5; link(nt, hh, b.inputs['Height'])
    p = node(nt, 'ShaderNodeBsdfPrincipled', Roughness=.12, **{'Base Color': C(.005, .09, .16), 'Specular IOR Level': .6}); link(nt, b.outputs[0], p.inputs['Normal']); link(nt, p.outputs[0], out.inputs[0])
SEA = {}
bpy.ops.mesh.primitive_plane_add(size=6000, location=(0, 0, 0)); sea = bpy.context.object; sea.data.materials.append(mat('sea', sea_build))
HIT = SEA0 + 1.15
SEA['t'].outputs[0].default_value = 0; SEA['t'].outputs[0].keyframe_insert('default_value', frame=F(SEA0)); SEA['t'].outputs[0].default_value = 8; SEA['t'].outputs[0].keyframe_insert('default_value', frame=F(SEA0 + 8))
for t, v in ((SEA0, 0), (HIT, 0), (HIT + .3, 1.6), (SEA1, .25)): SEA['a'].outputs[0].default_value = v; SEA['a'].outputs[0].keyframe_insert('default_value', frame=F(t))
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1, location=(0, 0, -540)); drop = bpy.context.object; drop.data.materials.append(mat('foam', principled(C(.85, .95, 1), .25)))
ND = 1500; splash = instancer('splash', ND, drop)
sa = rng.uniform(0, 6.28, ND); sv = rng.uniform(1.5, 6.5, ND); sz = rng.uniform(4, 15, ND) * (1.15 - sv / 9); sr = rng.uniform(.03, .15, ND)
def hide(o, spans):
    """visible only during spans [(t0, t1)]"""
    o.hide_render = True; o.keyframe_insert('hide_render', frame=0)
    for a, b in spans:
        o.hide_render = False; o.keyframe_insert('hide_render', frame=F(a)); o.hide_render = True; o.keyframe_insert('hide_render', frame=F(b))
    for fc in o.animation_data.action.fcurves:
        if fc.data_path == 'hide_render':
            for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
hide(sea, [(SEA0, SEA1)]); hide(splash, [(HIT, HIT + 3.2)])
for o, t0 in ((ground, 0), (pyr, 12.6), (bk, 14.6)): hide(o, [(t0, SEA0), (SEA1, 60)])
hide(giant, [(T_G, 60)]); hide(gcore, [(T_G, 60)]); hide(ev, [(T_G, 60)])

# ---- ball motion + crowd, driven per frame ----
def ball_centre(t):
    if SEA0 - 1e-4 <= t < SEA1 - 1e-4:
        u = t - SEA0
        if t < HIT: return Vector((0, 0, 20 - (20 - RB) * (u / 1.15) ** 2))
        v = t - HIT; return Vector((0, 0, -1.0 + (RB + 1.0) * math.exp(-2.2 * v) * math.cos(5.2 * v) + .12 * math.sin(2 * v)))
    return CB.copy()
def ball_spin(t): return .16 * t
def tick(scene, *a):
    t = (scene.frame_current - 1) / FPS; c = ball_centre(t); sp = ball_spin(t); cs, sn = math.cos(sp), math.sin(sp)
    u = np.clip((t + .75 - delay) / 1.75, 0, 1) if t < 6 else np.ones(N); e = 1 - (1 - u) ** 3
    out = (1 - e); a = swirl * out + sp; ca, sa_ = np.cos(a), np.sin(a); r = RB + dist * out
    co = np.stack([(DIR[:, 0] * ca - DIR[:, 1] * sa_) * r, (DIR[:, 0] * sa_ + DIR[:, 1] * ca) * r, DIR[:, 2] * RB + out * dist * (.35 + .65 * np.abs(DIR[:, 2]))], 1)
    hop = np.maximum(0, np.sin(t * 7 + delay * 40)) * .05 if t >= 2.8 else 0
    co *= (1 + np.broadcast_to(hop, (N,)) / RB)[:, None]
    co += np.array(c)
    # spinning about Z only changes the euler Z of an XYZ euler
    rot = ROT + tum * out[:, None]; rot = rot.copy(); rot[:, 2] += sp
    write(crowd, co, rot, SCL)
    core.location = c; k = min(1, max(.001, (t + .1) / 1.5)); core.scale = (k, k, k)
    if HIT <= t < HIT + 3.3:
        v = t - HIT; z = sz * v - 4.6 * v * v * 1.6; s = np.where(z > -.1, sr, 0) * 1.0
        write(splash, np.stack([np.cos(sa) * (3.6 + sv * v), np.sin(sa) * (3.6 + sv * v), z], 1), np.zeros((ND, 3)), np.repeat(s[:, None], 3, 1))
bpy.app.handlers.frame_change_pre.append(tick)

# ---- sky + sun (golden hour, same as episode 4) ----
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear()
wo = nt.nodes.new('ShaderNodeOutputWorld'); tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); link(nt, tc.outputs['Generated'], sp.inputs[0])
gr = ramp(nt, [(0, C(1, .72, .48)), (.06, C(.98, .78, .6)), (.22, C(.45, .62, .9)), (1, C(.08, .2, .55))], sp.outputs['Z'])
bg = node(nt, 'ShaderNodeBackground', Strength=.9); link(nt, gr.outputs[0], bg.inputs[0]); link(nt, bg.outputs[0], wo.inputs[0])
sun_from((-.62, -.72, .42), 2.8, (1, .86, .66), angle=1.2)

E1 = 1 / FPS
TL = [
    [0.0, (-3, -21, 3.2), (0, 0, 5.6), 28], [3.4, (0, -19, 4.2), (0, 0, 5.4), 28],
    [5.4, (1.2, -7.1, 7.0), (.3, -4.4, 6.2), 30], [8.2, (-1.4, -7.0, 7.4), (-.4, -4.4, 6.5), 30],
    [10.0, (0, -20, 4.0), (0, 0, 5.2), 28], [12.4, (0, -21, 3.6), (0, 0, 5.2), 28],
    [15.4, (.4, -30, 2.4), (.4, 0, 5.4), 28], [SEA0 - E1, (.7, -31, 2.2), (.4, 0, 5.4), 28],
    [SEA0, (-3, -27, 5.5), (0, 0, 5.4), 28], [SEA1 - E1, (3, -23, 4.4), (0, 0, 3.4), 28],
    [SEA1, (-1, -31, 3.0), (.4, 0, 5.4), 28], [T_G - .3, (1.5, -34, 2.6), (.6, 0, 5.6), 28],
    [T_G + 2.6, (4, -205, 16), (14, 60, 54), 28], [38.6, (8, -215, 17), (16, 60, 54), 28], [46.0, (14, -232, 20), (18, 60, 54), 28],
]
camera(TL, lens=28, clip=(.05, 5000))
settings(exposure=0.0)

def anchors():
    t = (sc.frame_current - 1) / FPS; c = ball_centre(t); cm = sc.camera.matrix_world.to_3x3() @ Vector((1, 0, 0))
    return {'ballC': c, 'ballT': c + Vector((0, 0, RB)), 'ballB': c - Vector((0, 0, RB)), 'ballL': c - cm * RB, 'ballR': c + cm * RB,
            'pyrTop': Vector((-6.9, -1.2, PYR_H)), 'bkTop': Vector((7.6, 0, 8.28 * bk.scale.z)), 'giantT': Vector((GX, GY, 2 * RG)), 'giantC': Vector((GX, GY - RG, RG)),
            'evT': Vector((118, 190, 88.5)), 'water': Vector((3.5, -7, 0))}
run(46, anchors)
