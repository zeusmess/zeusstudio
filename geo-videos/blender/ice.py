"""الأرض 3D ep. 5: if all of Antarctica's ice melted (Bedmap2: ~58 m of sea-level rise).
Part A (x around 0): a cut-away slab of the Antarctic ice sheet, 1 unit = 1 km vertically (horizontal compressed).
Part B (x around 500): a coastal town, 1 unit = 10 m, the sea rising 58 m against a 20-storey tower."""
import os, sys, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
from mathutils import noise

T_CUT = 17.0
# ---------------- Part A: ice sheet slab ----------------
XA0, XA1, Y0, Y1 = -12.0, 12.0, -3.0, 3.0
XS = .6
def bedz(x): return _bedz(x / XS)
def icez(x): return _icez(x / XS)
def _bedz(x):   # bedrock: mostly near sea level, part of the west below it, mountains in the east
    return .25 * math.sin(x * .45) + .3 * math.sin(x * .17 + 1) - .5 * smooth(-4, -12, x) + .9 * math.exp(-((x - 9) / 2.2) ** 2) - 1.8 * math.exp(-((x - 2) / 1.1) ** 2) - .05
def _icez(x):   # ice surface: a dome up to ~4.2 km, ice shelves at the edges
    u = abs(x) / 17.5
    return max(_bedz(x) + .05, 3.2 * max(0, 1 - u ** 1.6) ** .9 + .1) if abs(x) < 17.5 else .08

def solid(name, top, bot, m_top, m_side, NX=320, NY=12):
    """block between bot(x) and top(x), extruded along y; front (y=Y0) face is the cut."""
    verts, faces, mats = [], [], []
    xs = [XA0 + (XA1 - XA0) * i / NX for i in range(NX + 1)]
    ys = [Y0 + (Y1 - Y0) * j / NY for j in range(NY + 1)]
    def vid(i, j, k): return (j * (NX + 1) + i) * 2 + k
    for j, y in enumerate(ys):
        for i, x in enumerate(xs):
            wob = .06 * noise.noise(Vector((x * .6, y * .6, 3)))
            verts.append((x, y, top(x) + wob)); verts.append((x, y, bot(x)))
    for j in range(NY):
        for i in range(NX):
            faces.append((vid(i, j, 0), vid(i + 1, j, 0), vid(i + 1, j + 1, 0), vid(i, j + 1, 0))); mats.append(1)
            faces.append((vid(i, j + 1, 1), vid(i + 1, j + 1, 1), vid(i + 1, j, 1), vid(i, j, 1))); mats.append(0)
    for i in range(NX):   # front and back faces
        faces.append((vid(i, 0, 1), vid(i + 1, 0, 1), vid(i + 1, 0, 0), vid(i, 0, 0))); mats.append(0)
        faces.append((vid(i, NY, 0), vid(i + 1, NY, 0), vid(i + 1, NY, 1), vid(i, NY, 1))); mats.append(0)
    for i in (0, NX):
        for j in range(NY):
            faces.append((vid(i, j, 1), vid(i, j + 1, 1), vid(i, j + 1, 0), vid(i, j, 0))); mats.append(0)
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    o = obj(name, me, m_side); o.data.materials.append(m_top)
    for p, mi in zip(o.data.polygons, mats): p.material_index = mi
    return o

def ice_cut_build(nt, out):
    tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); link(nt, tc.outputs['Object'], sep.inputs[0])
    w = nt.nodes.new('ShaderNodeTexWave'); w.wave_type = 'BANDS'; w.bands_direction = 'Z'; w.inputs['Scale'].default_value = 1.2
    w.inputs['Distortion'].default_value = 3; w.inputs['Detail'].default_value = 4; link(nt, tc.outputs['Object'], w.inputs['Vector'])
    mr = node(nt, 'ShaderNodeMapRange'); mr.inputs[1].default_value = 0; mr.inputs[2].default_value = 4.3; link(nt, sep.outputs['Z'], mr.inputs[0])
    r = ramp(nt, [(0, C(.05, .25, .6)), (.4, C(.25, .6, .9)), (1, C(.85, .95, 1))], mr.outputs[0])
    lay = node(nt, 'ShaderNodeMixRGB', Fac=.18); lay.blend_type = 'OVERLAY'; link(nt, r.outputs[0], lay.inputs[1]); link(nt, w.outputs['Color'], lay.inputs[2])
    p = node(nt, 'ShaderNodeBsdfPrincipled', Roughness=.35, **{'Subsurface Weight': .0}); link(nt, lay.outputs[0], p.inputs['Base Color'])
    link(nt, lay.outputs[0], p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = .25
    link(nt, p.outputs[0], out.inputs[0])
M_ICECUT = mat('icecut', ice_cut_build)
def snow_build(nt, out):
    tc = nt.nodes.new('ShaderNodeTexCoord'); n = node(nt, 'ShaderNodeTexNoise', Scale=3, Detail=8); link(nt, tc.outputs['Object'], n.inputs['Vector'])
    r = ramp(nt, [(.3, C(.82, .9, 1)), (.7, C(.97, .98, 1))], n.outputs['Fac'])
    p = node(nt, 'ShaderNodeBsdfPrincipled', Roughness=.5); link(nt, r.outputs[0], p.inputs['Base Color'])
    b = nt.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value = .3; link(nt, n.outputs['Fac'], b.inputs['Height']); link(nt, b.outputs[0], p.inputs['Normal'])
    link(nt, p.outputs[0], out.inputs[0])
M_SNOW = mat('snow', snow_build)
def rock_build(nt, out):
    tc = nt.nodes.new('ShaderNodeTexCoord'); n = node(nt, 'ShaderNodeTexNoise', Scale=2.5, Detail=10); link(nt, tc.outputs['Object'], n.inputs['Vector'])
    w = nt.nodes.new('ShaderNodeTexWave'); w.wave_type = 'BANDS'; w.bands_direction = 'Z'; w.inputs['Scale'].default_value = 3; w.inputs['Distortion'].default_value = 6
    link(nt, tc.outputs['Object'], w.inputs['Vector'])
    m = node(nt, 'ShaderNodeMath'); m.operation = 'MULTIPLY'; link(nt, n.outputs['Fac'], m.inputs[0]); link(nt, w.outputs['Fac'], m.inputs[1])
    r = ramp(nt, [(0, C(.06, .06, .08)), (.5, C(.2, .19, .2)), (1, C(.36, .33, .32))], m.outputs[0])
    p = node(nt, 'ShaderNodeBsdfPrincipled', Roughness=.9); link(nt, r.outputs[0], p.inputs['Base Color']); link(nt, p.outputs[0], out.inputs[0])
M_ROCK = mat('rock', rock_build)
def sea_build(nt, out):
    p = node(nt, 'ShaderNodeBsdfPrincipled', **{'Base Color': C(.01, .08, .2), 'Roughness': .1, 'Alpha': 1.0, 'Coat Weight': .5})
    link(nt, p.outputs[0], out.inputs[0])
M_SEA = mat('sea', sea_build); M_SEA.blend_method = 'BLEND'

bed = solid('bed', bedz, lambda x: -3.0, M_ROCK, M_ROCK)
ice = solid('ice', icez, lambda x: bedz(x) - .02, M_SNOW, M_ICECUT)
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, -1.5)); ocean = bpy.context.object; ocean.scale = (60, Y1 - Y0 - .02, 3); ocean.location.y = 0; ocean.data.materials.append(M_SEA)
# melting: ice sinks into the bed (scale z about z=0 would distort the bed contact, so translate down + squash)
key(ice, F(0), loc=(0, 0, 0), scale=(1, 1, 1)); key(ice, F(13.4), loc=(0, 0, 0), scale=(1, 1, 1)); key(ice, F(16.6), loc=(0, 0, -.2), scale=(1, 1, .02))
ease_all(ice)

# ---------------- Part B: coastal town (1 unit = 10 m) ----------------
BX = 500.0
LEVEL = 5.8   # 58 m
def landz(x): return .25 + max(0, x) * .045 + .25 * math.sin(x * .3)  # gently rising coast (2.5 m .. ~30 m)
def concrete(col):
    def b(nt, out):
        tc = nt.nodes.new('ShaderNodeTexCoord')
        br = nt.nodes.new('ShaderNodeTexBrick'); br.inputs['Scale'].default_value = 3.3; br.inputs['Mortar Size'].default_value = .18
        br.inputs['Color1'].default_value = C(.08, .12, .18); br.inputs['Color2'].default_value = C(.12, .16, .22); br.inputs['Mortar'].default_value = C(*col)
        br.offset = 0; br.squash = 1.0
        link(nt, tc.outputs['Object'], br.inputs['Vector'])
        p = node(nt, 'ShaderNodeBsdfPrincipled', Roughness=.6); link(nt, br.outputs['Color'], p.inputs['Base Color']); link(nt, p.outputs[0], out.inputs[0])
    return b
M_B = [mat(f'bld{i}', concrete(c)) for i, c in enumerate([(.9, .86, .78), (.85, .78, .66), (.92, .92, .9), (.8, .7, .6)])]
M_TOWER = mat('tower', concrete((.98, .97, .95)))
M_LAND = mat('land', principled(C(.66, .56, .42), .95))
M_ROAD = mat('road', principled(C(.18, .18, .2), .8))
def sea2_build(nt, out):
    tc = nt.nodes.new('ShaderNodeTexCoord'); n = node(nt, 'ShaderNodeTexNoise', Scale=1.4, Detail=6)
    link(nt, tc.outputs['Object'], n.inputs['Vector'])
    p = node(nt, 'ShaderNodeBsdfPrincipled', **{'Base Color': C(.01, .14, .24), 'Roughness': .06, 'Alpha': .86, 'Coat Weight': .6})
    b = nt.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value = .08; link(nt, n.outputs['Fac'], b.inputs['Height']); link(nt, b.outputs[0], p.inputs['Normal'])
    link(nt, p.outputs[0], out.inputs[0])
M_SEA2 = mat('sea2', sea2_build); M_SEA2.blend_method = 'BLEND'

NXL = 160
lv = []; lf = []
for j in range(2):
    for i in range(NXL + 1):
        x = -10 + 70 * i / NXL; lv.append((BX + x, -30 + 60 * j, landz(x) if x > 0 else min(landz(0), .25 + x * .3)))
for i in range(NXL): lf.append((i, i + 1, NXL + 2 + i, NXL + 1 + i))
me = bpy.data.meshes.new('land'); me.from_pydata(lv, [], lf); me.update(); land = obj('land', me, M_LAND)
sol = land.modifiers.new('s', 'SOLIDIFY'); sol.thickness = 6
# simple grid of buildings
random.seed(7)
blds = []
for gx in range(14):
    for gy in range(-6, 6):
        x = 2.5 + gx * 3.6 + random.uniform(-.4, .4); y = gy * 3.8 + random.uniform(-.4, .4)
        if abs(y - 0) < 2.6 and gx < 3: continue
        floors = random.choice([3, 4, 5, 5, 6, 8, 10, 12]) if gx > 1 else random.choice([3, 4, 5])
        h = floors * .3; w = random.uniform(1.8, 2.6); d = random.uniform(1.8, 2.6); z = landz(x)
        bpy.ops.mesh.primitive_cube_add(size=1, location=(BX + x, y, z + h / 2 - .1)); c = bpy.context.object; c.scale = (w, d, h + .2)
        c.data.materials.append(M_B[(gx + gy) % 4]); blds.append(c)
# the reference tower: 20 floors (60 m) near the shore
TX = 1.6; tz = landz(TX)
bpy.ops.mesh.primitive_cube_add(size=1, location=(BX + TX, 0, tz + 3.0 - .05)); tower = bpy.context.object; tower.scale = (2.4, 2.4, 6.1); tower.data.materials.append(M_TOWER)
bpy.ops.mesh.primitive_plane_add(size=1, location=(BX + 10, 0, 0)); sea = bpy.context.object; sea.scale = (240, 240, 1); sea.data.materials.append(M_SEA2)
key(sea, F(0), loc=(BX + 10, 0, 0)); key(sea, F(20.6), loc=(BX + 10, 0, 0)); key(sea, F(26.4), loc=(BX + 10, 0, LEVEL)); ease_all(sea)

# ---------------- world & lights ----------------
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear()
wo = nt.nodes.new('ShaderNodeOutputWorld'); tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); link(nt, tc.outputs['Generated'], sp.inputs[0])
gr = ramp(nt, [(0, C(.5, .62, .78)), (.1, C(.3, .45, .7)), (1, C(.03, .07, .2))], sp.outputs['Z'])
bg = node(nt, 'ShaderNodeBackground', Strength=.8); link(nt, gr.outputs[0], bg.inputs[0]); link(nt, bg.outputs[0], wo.inputs[0])
sun_from((-.5, -.75, .45), 2.6, (1, .95, .88), angle=1.5)

V = Vector
TL = [
    [0.0, (-15, -25, 15), (0, 0, .6), 30],
    [3.4, (-9, -21, 9), (0, 0, 1.0)],
    [7.6, (-7.5, -14.0, 3.0), (-5.0, 0, 1.4)],
    [11.0, (1.5, -14.0, 3.4), (.6, 0, 1.8)],
    [13.2, (2.0, -19, 7.5), (0, 0, 1.0)],
    [16.96, (2.0, -22, 10), (0, 0, .4)],
    [17.0, (BX - 16, -26, 14), (BX + 9, 0, 1.5), 30],
    [20.6, (BX - 13, -22, 9), (BX + 7, 0, 2.2)],
    [26.6, (BX - 9, -17, 7.0), (BX + 4, 0, 3.6)],
    [30.4, (BX - 6, -14, 6.4), (BX + 3, 0, 4.0)],
    [36.0, (BX - 14, -28, 15), (BX + 12, 0, 3.4)],
    [41.0, (BX - 16, -31, 17), (BX + 12, 0, 3.4)],
]
cam = camera(TL, lens=30, clip=(.05, 3000))
# hard cut between the two parts
for fc in cam.animation_data.action.fcurves:
    for k in fc.keyframe_points:
        if abs(k.co[0] - F(16.96)) < .5: k.interpolation = 'CONSTANT'
tgt = bpy.data.objects['tgt']
for fc in tgt.animation_data.action.fcurves:
    for k in fc.keyframe_points:
        if abs(k.co[0] - F(16.96)) < .5: k.interpolation = 'CONSTANT'
settings(exposure=0.0)

def anchors():
    xm = 1.0
    return {
        'avgTop': V((-5.0, Y0, icez(-5.0))), 'avgBot': V((-5.0, Y0, bedz(-5.0))),
        'maxTop': V((xm, Y0, icez(xm))), 'maxBot': V((xm, Y0, bedz(xm))),
        'iceTop': V((0, 0, icez(0) * ice.scale.z + ice.location.z)),
        'sea0': V((BX + TX - 1.2, -1.2, 0)), 'seaNow': V((BX + TX - 1.2, -1.2, sea.location.z)),
        'towerTop': V((BX + TX, -1.2, tz + 6.0)), 'towerBase': V((BX + TX - 1.2, -1.2, tz)),
        'town': V((BX + 25, 0, 3)),
    }
run(41, anchors)
