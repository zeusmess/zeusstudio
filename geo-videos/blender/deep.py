"""3D scene for "الأرض 3D" ep. 1: Everest dropped into the Challenger Deep, then Mauna Kea.
A cut-away slice of the Pacific (vertical scale: 1 Blender unit = 1 km, true to scale;
horizontal distances are compressed). Renders a JPEG frame sequence + proj.json
(screen positions of key 3D points per frame, for the 2D overlay in scenes/deep3d.js).

usage: .blender-venv/bin/python blender/deep.py -- OUTDIR [--res 1080] [--samples 24] [--frames a-b] [--step 1]
"""
import bpy, bmesh, math, sys, json, os
from mathutils import Vector, noise
from bpy_extras.object_utils import world_to_camera_view

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = os.path.abspath(argv[0] if argv else 'out/3d/deep-1')
def opt(k, d):
    return argv[argv.index('--' + k) + 1] if '--' + k in argv else d
RES_W = int(opt('res', 1080)); RES_H = RES_W * 16 // 9
SAMPLES = int(opt('samples', 24))
FPS = 24
EVEREST, DEEP, MK_UP, MK_DOWN = 8.849, 10.935, 4.205, 6.0
TRENCH_X, LAND_X, EV_X, MK_X = 8.0, 17.0, 21.5, -10.0
FLOOR = -6.0
os.makedirs(OUT, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps = FPS

def smooth(e0, e1, x):
    t = max(0.0, min(1.0, (x - e0) / (e1 - e0))); return t * t * (3 - 2 * t)

# ---------------- seabed profile along x (km) ----------------
def bed(x):
    h = FLOOR
    # trench: flat-ish floor 5..11, walls to 2 and 14
    d = abs(x - TRENCH_X)
    if d < 6: h = min(h, FLOOR - (DEEP + FLOOR) * (1 - smooth(3.0, 6.0, d)))
    # continental slope to land at LAND_X
    if x > 14: h = max(h, FLOOR + (0 - FLOOR) * smooth(14.0, LAND_X, x))
    return h

X0, X1, Y0, Y1, ZB = -19.0, 27.0, -3.0, 3.0, -13.5

def mat(name, build):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); build(nt, out); return m

def link(nt, a, b): nt.links.new(a, b)

def ramp(nt, stops, src):
    r = nt.nodes.new('ShaderNodeValToRGB'); cr = r.color_ramp
    cr.elements[0].position, cr.elements[0].color = stops[0]
    cr.elements[1].position, cr.elements[1].color = stops[-1]
    for p, c in stops[1:-1]:
        e = cr.elements.new(p); e.color = c
    link(nt, src, r.inputs[0]); return r

def zsrc(nt, lo, hi, coords='Object'):
    tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    link(nt, tc.outputs[coords], sep.inputs[0])
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value = lo; mr.inputs[2].default_value = hi
    link(nt, sep.outputs['Z'], mr.inputs[0]); return mr.outputs[0], sep

C = lambda r, g, b, a=1: (r, g, b, a)

# rock cross-section: layered strata, lighter sediment at the top
def rock_build(nt, out):
    z, sep = zsrc(nt, ZB, 4.5)
    n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1.6; n.inputs['Detail'].default_value = 6
    tc = nt.nodes.new('ShaderNodeTexCoord'); link(nt, tc.outputs['Object'], n.inputs['Vector'])
    add = nt.nodes.new('ShaderNodeMath'); add.operation = 'ADD'
    mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = .05
    link(nt, n.outputs['Fac'], mul.inputs[0]); link(nt, z, add.inputs[0]); link(nt, mul.outputs[0], add.inputs[1])
    r = ramp(nt, [(0, C(.035, .02, .03)), (.2, C(.09, .04, .04)), (.34, C(.2, .07, .04)), (.44, C(.33, .13, .05)),
                  (.52, C(.46, .22, .08)), (.58, C(.6, .33, .12)), (.63, C(.42, .2, .08)), (.68, C(.72, .45, .2)),
                  (.73, C(.55, .3, .12)), (1, C(.8, .55, .28))], add.outputs[0])
    r.color_ramp.interpolation = 'CONSTANT'
    n2 = nt.nodes.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 14; n2.inputs['Detail'].default_value = 4
    link(nt, tc.outputs['Object'], n2.inputs['Vector'])
    mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'; mix.inputs['Factor'].default_value = .45
    link(nt, r.outputs[0], mix.inputs[6]); link(nt, n2.outputs['Color'], mix.inputs[7])
    b = nt.nodes.new('ShaderNodeBsdfPrincipled'); b.inputs['Roughness'].default_value = .8
    link(nt, mix.outputs[2], b.inputs['Base Color'])
    bump = nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = .45
    link(nt, n2.outputs['Fac'], bump.inputs['Height']); link(nt, bump.outputs[0], b.inputs['Normal'])
    link(nt, b.outputs[0], out.inputs[0])
M_ROCK = mat('rock', rock_build)

def bedtop_build(nt, out):
    z, sep = zsrc(nt, -11, 4.5)
    n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 6; n.inputs['Detail'].default_value = 8
    r = ramp(nt, [(0, C(.05, .06, .08)), (.45, C(.22, .2, .17)), (.68, C(.36, .3, .2)), (.7, C(.12, .32, .08)), (1, C(.2, .45, .1))], z)
    mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'; mix.inputs['Factor'].default_value = .35
    link(nt, r.outputs[0], mix.inputs[6]); link(nt, n.outputs['Color'], mix.inputs[7])
    b = nt.nodes.new('ShaderNodeBsdfPrincipled'); b.inputs['Roughness'].default_value = .9
    link(nt, mix.outputs[2], b.inputs['Base Color'])
    bump = nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = .6
    link(nt, n.outputs['Fac'], bump.inputs['Height']); link(nt, bump.outputs[0], b.inputs['Normal'])
    link(nt, b.outputs[0], out.inputs[0])
M_BEDTOP = mat('bedtop', bedtop_build)

# water: depth-graded tint, partly see-through so the seabed and mountains read through it
def water_build(nt, out):
    z, sep = zsrc(nt, -5.6, 5.6, 'Object')
    # (object origin is at -5.6, so remap)
    r = ramp(nt, [(0, C(.02, .01, .12)), (.3, C(.02, .06, .3)), (.7, C(.0, .28, .65)), (.93, C(.0, .6, .9)), (1, C(.35, .95, 1))], z)
    a = ramp(nt, [(0, C(.62, .62, .62)), (.5, C(.56, .56, .56)), (1, C(.5, .5, .5))], z)
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = .8
    link(nt, r.outputs[0], em.inputs['Color'])
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    mix = nt.nodes.new('ShaderNodeMixShader')
    link(nt, a.outputs[0], mix.inputs[0]); link(nt, tr.outputs[0], mix.inputs[1]); link(nt, em.outputs[0], mix.inputs[2])
    link(nt, mix.outputs[0], out.inputs[0])
M_WATER = mat('water', water_build); M_WATER.blend_method = 'BLEND'

def surface_build(nt, out):
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value = C(.25, .85, 1); em.inputs['Strength'].default_value = .9
    tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mix = nt.nodes.new('ShaderNodeMixShader'); mix.inputs[0].default_value = .45
    link(nt, tr.outputs[0], mix.inputs[1]); link(nt, em.outputs[0], mix.inputs[2]); link(nt, mix.outputs[0], out.inputs[0])
M_SURF = mat('surface', surface_build)

def everest_build(nt, out, h=EVEREST, snow_at=.3, base_col=(.1, .09, .1)):
    z, sep = zsrc(nt, 0, h)
    geo = nt.nodes.new('ShaderNodeNewGeometry'); sn = nt.nodes.new('ShaderNodeSeparateXYZ'); link(nt, geo.outputs['Normal'], sn.inputs[0])
    n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 7; n.inputs['Detail'].default_value = 10
    s1 = nt.nodes.new('ShaderNodeMath'); s1.operation = 'MULTIPLY_ADD'; s1.inputs[1].default_value = .18
    link(nt, n.outputs['Fac'], s1.inputs[0]); link(nt, z, s1.inputs[2])
    hs = ramp(nt, [(0, C(0, 0, 0)), (snow_at, C(0, 0, 0)), (snow_at + .12, C(1, 1, 1)), (1, C(1, 1, 1))], s1.outputs[0])
    sl = ramp(nt, [(0, C(0, 0, 0)), (.25, C(0, 0, 0)), (.42, C(1, 1, 1)), (1, C(1, 1, 1))], sn.outputs['Z'])
    m = nt.nodes.new('ShaderNodeMath'); m.operation = 'MULTIPLY'
    link(nt, hs.outputs[0], m.inputs[0]); link(nt, sl.outputs[0], m.inputs[1])
    rk = ramp(nt, [(0, C(*base_col)), (.5, C(base_col[0] * 1.6, base_col[1] * 1.5, base_col[2] * 1.4)), (1, C(base_col[0] * .6, base_col[1] * .6, base_col[2] * .6))], n.outputs['Fac'])
    mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'
    link(nt, m.outputs[0], mix.inputs['Factor']); link(nt, rk.outputs[0], mix.inputs[6]); mix.inputs[7].default_value = C(.95, .97, 1.0)
    b = nt.nodes.new('ShaderNodeBsdfPrincipled')
    rough = nt.nodes.new('ShaderNodeMapRange'); rough.inputs[3].default_value = .9; rough.inputs[4].default_value = .45
    link(nt, m.outputs[0], rough.inputs[0]); link(nt, rough.outputs[0], b.inputs['Roughness'])
    link(nt, mix.outputs[2], b.inputs['Base Color'])
    bump = nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = .5
    link(nt, n.outputs['Fac'], bump.inputs['Height']); link(nt, bump.outputs[0], b.inputs['Normal'])
    link(nt, b.outputs[0], out.inputs[0])
M_EVEREST = mat('everest', everest_build)


def obj(name, me, m):
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    if isinstance(m, list):
        for mm in m: o.data.materials.append(mm)
    else: o.data.materials.append(m)
    return o

# ---------------- seabed + volcano blocks (cut-away solids following a profile) ----------------
def mk_profile(x):
    r = abs(x - MK_X) / 7.2
    return FLOOR + (MK_UP - FLOOR) * (1 - r ** 1.7) ** 1.15 if r < 1 else None

def profile_solid(name, prof, xa, xb, mats, NX=460, NY=28, jitter=.18, zb=ZB):
    bm = bmesh.new()
    xs = [xa + (xb - xa) * i / NX for i in range(NX + 1)]
    ys = [Y0 + (Y1 - Y0) * j / NY for j in range(NY + 1)]
    edge = lambda y: abs(y - Y0) < 1e-6 or abs(y - Y1) < 1e-6
    top = [[bm.verts.new((x, y, prof(x) + (0 if edge(y) else jitter * noise.noise(Vector((x * .9, y * .9, 0)))))) for y in ys] for x in xs]
    for i in range(NX):
        for j in range(NY):
            bm.faces.new((top[i][j], top[i + 1][j], top[i + 1][j + 1], top[i][j + 1])).material_index = 1
    for jj, yv in ((0, Y0), (NY, Y1)):
        bot = [bm.verts.new((x, yv, zb)) for x in xs]
        for i in range(NX):
            q = (top[i][jj], bot[i], bot[i + 1], top[i + 1][jj]) if jj == 0 else (top[i][jj], top[i + 1][jj], bot[i + 1], bot[i])
            bm.faces.new(q).material_index = 0
    for ii in (0, NX):
        bot = [bm.verts.new((xs[ii], y, zb)) for y in ys]
        for j in range(NY):
            bm.faces.new((top[ii][j], top[ii][j + 1], bot[j + 1], bot[j])).material_index = 0
    me = bpy.data.meshes.new(name); bm.normal_update(); bm.to_mesh(me); bm.free()
    o = obj(name, me, mats)
    for p in o.data.polygons: p.use_smooth = True
    return o

def lava_build(nt, out):
    z, sep = zsrc(nt, FLOOR, MK_UP)
    tc = nt.nodes.new('ShaderNodeTexCoord')
    n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1.4; n.inputs['Detail'].default_value = 8
    link(nt, tc.outputs['Object'], n.inputs['Vector'])
    add = nt.nodes.new('ShaderNodeMath'); add.operation = 'MULTIPLY_ADD'; add.inputs[1].default_value = .08
    link(nt, n.outputs['Fac'], add.inputs[0]); link(nt, z, add.inputs[2])
    r = ramp(nt, [(0, C(.05, .05, .07)), (.14, C(.1, .1, .13)), (.28, C(.06, .06, .08)), (.42, C(.16, .15, .18)),
                  (.56, C(.08, .08, .1)), (.7, C(.2, .17, .18)), (.82, C(.1, .09, .11)), (1, C(.24, .2, .2))], add.outputs[0])
    r.color_ramp.interpolation = 'CONSTANT'
    n2 = nt.nodes.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 16; link(nt, tc.outputs['Object'], n2.inputs['Vector'])
    b = nt.nodes.new('ShaderNodeBsdfPrincipled'); b.inputs['Roughness'].default_value = .75
    link(nt, r.outputs[0], b.inputs['Base Color'])
    bump = nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = .5
    link(nt, n2.outputs['Fac'], bump.inputs['Height']); link(nt, bump.outputs[0], b.inputs['Normal'])
    link(nt, b.outputs[0], out.inputs[0])
M_LAVA = mat('lava', lava_build)

def mktop_build(nt, out):
    z, sep = zsrc(nt, -1, MK_UP)
    r = ramp(nt, [(0, C(.03, .03, .04)), (.2, C(.06, .05, .05)), (.24, C(.12, .3, .07)), (.7, C(.2, .16, .1)), (.9, C(.35, .22, .15)), (1, C(.8, .8, .82))], z)
    b = nt.nodes.new('ShaderNodeBsdfPrincipled'); b.inputs['Roughness'].default_value = .85
    link(nt, r.outputs[0], b.inputs['Base Color']); link(nt, b.outputs[0], out.inputs[0])
M_MKTOP = mat('mktop', mktop_build)

profile_solid('bed', bed, X0, X1, [M_ROCK, M_BEDTOP])
mkx0, mkx1 = MK_X - 7.15, MK_X + 7.15
M_MAGMA = mat('magma', lambda nt, out: (lambda em: (setattr(em.inputs['Color'], 'default_value', C(1, .16, .02)), setattr(em.inputs['Strength'], 'default_value', 1.5), link(nt, em.outputs[0], out.inputs[0])))(nt.nodes.new('ShaderNodeEmission')))
def magma():
    bm = bmesh.new(); pts = []
    for k in range(41):
        z = FLOOR + .3 + (MK_UP - .9 - FLOOR - .3) * k / 40
        x = MK_X + .1 * math.sin(k * .45) + .1 * noise.noise(Vector((k * .3, 0, 0)))
        w = .09 + .08 * (1 - k / 40) + .025 * math.sin(k * 1.3)
        pts.append((bm.verts.new((x - w, Y0 - .012, z)), bm.verts.new((x + w, Y0 - .012, z))))
    for k in range(40): bm.faces.new((pts[k][0], pts[k][1], pts[k + 1][1], pts[k + 1][0]))
    # chamber at the base
    c = bm.verts.new((MK_X, Y0 - .012, FLOOR + .5)); ring = []
    for k in range(32):
        a = k / 32 * math.tau; ring.append(bm.verts.new((MK_X + 1.3 * math.cos(a), Y0 - .012, FLOOR + .5 + .45 * math.sin(a))))
    for k in range(32): bm.faces.new((c, ring[k], ring[(k + 1) % 32]))
    me = bpy.data.meshes.new('magma'); bm.to_mesh(me); bm.free(); obj('magma', me, M_MAGMA)
magma()
profile_solid('maunakea', lambda x: mk_profile(x) if mk_profile(x) is not None else FLOOR, mkx0, mkx1, [M_LAVA, M_MKTOP], NX=300, jitter=.12, zb=FLOOR - .05)

# water: a front pane on the cut face (the seabed shows through it) + the surface
bpy.ops.mesh.primitive_plane_add(size=1, rotation=(math.radians(90), 0, 0))
w = bpy.context.object; w.name = 'water'
w.scale = (LAND_X - .2 - X0, 11.2, 1); w.location = ((LAND_X - .2 + X0) / 2, Y0 + .02, -5.6)
bpy.ops.object.transform_apply(scale=True, rotation=True); w.data.materials.append(M_WATER)
bpy.ops.mesh.primitive_plane_add(size=1)
s = bpy.context.object; s.name = 'surface'; s.scale = (LAND_X - .2 - X0, Y1 - Y0 - .04, 1); s.location = ((LAND_X - .2 + X0) / 2, 0, .002)
s.data.materials.append(M_SURF)
M_LINE = mat('waterline', lambda nt, out: (lambda em: (setattr(em.inputs['Color'], 'default_value', C(.6, 1, 1)), setattr(em.inputs['Strength'], 'default_value', 6), link(nt, em.outputs[0], out.inputs[0])))(nt.nodes.new('ShaderNodeEmission')))
bpy.ops.mesh.primitive_cube_add()
ln = bpy.context.object; ln.name = 'waterline'; ln.scale = ((LAND_X - .2 - X0) / 2, .012, .028); ln.location = ((LAND_X - .2 + X0) / 2, Y0 + .005, -.02)
ln.data.materials.append(M_LINE)

# ---------------- mountains ----------------
def mountain(name, R, H, seed, m, ridges=5, sharp=1.25, pyr=.55, peak2=None):
    bm = bmesh.new(); N = 190; grid = {}
    dirs = [(math.cos(a), math.sin(a)) for a in (math.radians(-90 + seed * 20), math.radians(30 + seed * 20), math.radians(150 + seed * 20))]
    for i in range(N + 1):
        for j in range(N + 1):
            x = -R + 2 * R * i / N; y = -R + 2 * R * j / N; r = math.hypot(x, y) / R
            if r > 1.04: continue
            dp = max(x * dx + y * dy for dx, dy in dirs) / R * 1.25
            d = pyr * max(dp, r * .8) + (1 - pyr) * r
            base = max(0.0, 1 - min(d, 1)) ** sharp
            if peak2:
                px, py, pr, ph = peak2
                d2 = math.hypot(x - px, y - py) / pr
                base = max(base, ph * max(0.0, 1 - d2) ** (sharp + .3))
            rid = noise.ridged_multi_fractal(Vector((x * .9 + seed, y * .9, seed)), 1.0, 2.1, 5, 1.0, 2.2)
            det = noise.fractal(Vector((x * 2.4 + seed, y * 2.4, 1)), .9, 2.0, 5)
            fall = min(1.0, (1 - min(r, 1)) * 3)
            z = H * base * (1 + .26 * (rid - 1.2) * fall) + .25 * det * base * H / 8.8
            grid[i, j] = bm.verts.new((x, y, max(0.0, z) if r < 1 else -.25))
    for i in range(N):
        for j in range(N):
            q = [grid.get(k) for k in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]
            if all(q): bm.faces.new(q)
    zmax = max(v.co.z for v in bm.verts)
    for v in bm.verts: v.co.z *= H / zmax
    me = bpy.data.meshes.new(name); bm.normal_update(); bm.to_mesh(me); bm.free()
    o = obj(name, me, m)
    for p in o.data.polygons: p.use_smooth = True
    return o
ev = mountain('everest', 2.8, EVEREST, 3.1, M_EVEREST, sharp=1.45, pyr=.45, peak2=(.95, .55, 1.55, .8))
ev.location = (EV_X, 0, 0)
# Mauna Kea's summit above the water, drawn as a 3D cap on top of the cut-away profile


# ---------------- world + light ----------------
world = bpy.data.worlds.new('w'); sc.world = world; world.use_nodes = True
nt = world.node_tree; nt.nodes.clear()
wo = nt.nodes.new('ShaderNodeOutputWorld'); tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ')
link(nt, tc.outputs['Generated'], sp.inputs[0])
mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value = -.15; mr.inputs[2].default_value = .9
link(nt, sp.outputs['Z'], mr.inputs[0])
r = ramp(nt, [(0, C(.004, .006, .02)), (.35, C(.02, .035, .1)), (.55, C(.04, .07, .19)), (1, C(.006, .01, .035))], mr.outputs[0])
bg = nt.nodes.new('ShaderNodeBackground'); bg.inputs['Strength'].default_value = 1.0
link(nt, r.outputs[0], bg.inputs['Color']); link(nt, bg.outputs[0], wo.inputs[0])
bpy.ops.object.light_add(type='SUN', rotation=(math.radians(50), math.radians(12), math.radians(-35)))
sun = bpy.context.object; sun.data.energy = 4.8; sun.data.angle = math.radians(2.5); sun.data.color = (1, .96, .9)
bpy.ops.object.light_add(type='SUN', rotation=(math.radians(-60), 0, math.radians(20)))
fill = bpy.context.object; fill.data.energy = 2.2; fill.data.color = (.45, .65, 1)
bpy.ops.object.light_add(type='SUN', rotation=(math.radians(80), 0, math.radians(-5)))
fr = bpy.context.object; fr.data.energy = .8; fr.data.color = (.85, .9, 1)

# ---------------- animation ----------------
def key(o, f, loc=None, rot=None, interp='BEZIER'):
    if loc is not None: o.location = loc; o.keyframe_insert('location', frame=f)
    if rot is not None: o.rotation_euler = rot; o.keyframe_insert('rotation_euler', frame=f)
F = lambda s: round(s * FPS) + 1
TB = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'deep_timeline.json')))
# Everest: sits on land, lifts, arcs over the trench, sinks to the bottom
T = TB['drop']
key(ev, F(0), (EV_X, 0, 0), (0, 0, 0))
key(ev, F(T[0]), (EV_X, 0, 0), (0, 0, 0))
key(ev, F(T[0] + .9), (EV_X - 1.2, 0, 2.2), (0, math.radians(-4), 0))
key(ev, F(T[0] + 2.0), (TRENCH_X + 1.2, 0, 1.4), (0, math.radians(5), 0))
key(ev, F(T[0] + 2.6), (TRENCH_X, 0, -1.5), (0, math.radians(-2), 0))
key(ev, F(T[1]), (TRENCH_X, 0, -DEEP), (0, 0, 0))
for fc in ev.animation_data.action.fcurves:
    for k in fc.keyframe_points: k.interpolation = 'BEZIER'; k.easing = 'AUTO'
# the sinking part slows down in the water
for fc in ev.animation_data.action.fcurves:
    if fc.data_path == 'location' and fc.array_index == 2:
        k = fc.keyframe_points[-1]; k.interpolation = 'BEZIER'; k.handle_left_type = 'AUTO_CLAMPED'

cam_data = bpy.data.cameras.new('cam'); cam_data.lens = TB.get('lens', 32); cam_data.clip_end = 400
cam = bpy.data.objects.new('cam', cam_data); sc.collection.objects.link(cam); sc.camera = cam
tgt = bpy.data.objects.new('tgt', None); sc.collection.objects.link(tgt)
tt = cam.constraints.new('TRACK_TO'); tt.target = tgt; tt.track_axis = 'TRACK_NEGATIVE_Z'; tt.up_axis = 'UP_Y'
for s, cl, tl in TB['cam']:
    key(cam, F(s), cl); key(tgt, F(s), tl)
for o in (cam, tgt):
    for fc in o.animation_data.action.fcurves:
        for k in fc.keyframe_points: k.interpolation = 'BEZIER'; k.handle_left_type = k.handle_right_type = 'AUTO_CLAMPED'

sc.frame_start = 1; sc.frame_end = F(TB['duration'])

# ---------------- render settings ----------------
r = sc.render; r.engine = 'CYCLES'; r.resolution_x = RES_W; r.resolution_y = RES_H; r.resolution_percentage = 100
r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 93; r.use_persistent_data = True
cy = sc.cycles; cy.device = 'CPU'; cy.samples = SAMPLES; cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'
cy.max_bounces = 3; cy.diffuse_bounces = 1; cy.glossy_bounces = 1; cy.transmission_bounces = 2; cy.transparent_max_bounces = 8
cy.use_fast_gi = True
cy.use_adaptive_sampling = True; cy.adaptive_threshold = .03
sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'Medium High Contrast'; sc.view_settings.exposure = .15

# ---------------- projected anchor points (for the 2D overlay) ----------------
def anchors():
    evb = ev.matrix_world.translation
    pts = {
        'evPeak': evb + Vector((0, 0, EVEREST)), 'evBase': evb.copy(),
        'deep': Vector((TRENCH_X, Y0, -DEEP)), 'deepSurf': Vector((TRENCH_X, Y0, 0)),
        'trenchTop': Vector((TRENCH_X - 2.4, Y0, FLOOR)),
        'mkPeak': Vector((MK_X, Y0, MK_UP)), 'mkSea': Vector((MK_X, Y0, 0)), 'mkBase': Vector((MK_X, Y0, FLOOR)),
        'mkBaseL': Vector((MK_X - 7.2, Y0, FLOOR)), 'mkBaseR': Vector((MK_X + 7.2, Y0, FLOOR)),
    }
    out = {}
    for k, p in pts.items():
        v = world_to_camera_view(sc, cam, p)
        out[k] = [round(v.x * 1080, 1), round((1 - v.y) * 1920, 1), round(v.z, 2)]
    return out

fr = opt('frames', f'{sc.frame_start}-{sc.frame_end}')
a, b = (int(v) for v in fr.split('-'))
step = int(opt('step', 1))
proj_file = os.path.join(OUT, 'proj.json')
proj = {'fps': FPS, 'frames': {}}
for f in range(sc.frame_start, sc.frame_end + 1):
    sc.frame_set(f); proj['frames'][f] = anchors()
json.dump(proj, open(proj_file, 'w'))
if '--proj-only' in argv: sys.exit(0)
import time
for f in range(a, b + 1, step):
    path = os.path.join(OUT, f'{f:05d}.jpg')
    if os.path.exists(path) and '--force' not in argv: continue
    t0 = time.time(); sc.frame_set(f); r.filepath = path; bpy.ops.render.render(write_still=True)
    print(f'FRAME {f} {time.time() - t0:.1f}s', flush=True)
