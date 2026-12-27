"""الأرض 3D ep. 4: the Great Pyramid next to Cairo Tower, the Iconic Tower and Burj Khalifa, true to scale
(1 unit = 100 m). Stylised models, real heights: 146.6 / 187 / 393.8 / 828 m."""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *

PYR_H, PYR_B = 1.466, 2.303
X_PYR, X_CT, X_IC, X_BK, X_STACK = 0.0, 3.6, 6.4, 11.4, 8.75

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

def concrete_build(nt, out):
    tc = nt.nodes.new('ShaderNodeTexCoord')
    br = nt.nodes.new('ShaderNodeTexBrick'); br.inputs['Scale'].default_value = 22; br.inputs['Mortar Size'].default_value = .04
    br.inputs['Color1'].default_value = C(.12, .14, .17); br.inputs['Color2'].default_value = C(.16, .18, .2); br.inputs['Mortar'].default_value = C(.82, .8, .74)
    link(nt, tc.outputs['Object'], br.inputs['Vector'])
    p = node(nt, 'ShaderNodeBsdfPrincipled', Roughness=.6); link(nt, br.outputs['Color'], p.inputs['Base Color'])
    link(nt, p.outputs[0], out.inputs[0])
M_LATTICE = mat('lattice', concrete_build)
M_WHITE = mat('white', principled(C(.86, .84, .8), .45))
M_RED = mat('red', principled(C(.9, .05, .05), .4, emit=C(1, .1, .05), estr=6))

def glass_build(tint, bands):
    def b(nt, out):
        w, tc = zband(nt, bands)
        r = ramp(nt, [(0, C(*tint)), (.85, C(*tint)), (.9, C(.75, .78, .8)), (1, C(.75, .78, .8))], w.outputs['Fac'], 'CONSTANT')
        rough = ramp(nt, [(0, C(.06, .06, .06)), (.85, C(.06, .06, .06)), (.9, C(.4, .4, .4))], w.outputs['Fac'], 'CONSTANT')
        p = node(nt, 'ShaderNodeBsdfPrincipled', Metallic=.85); link(nt, r.outputs[0], p.inputs['Base Color']); link(nt, rough.outputs[0], p.inputs['Roughness'])
        link(nt, p.outputs[0], out.inputs[0])
    return b
M_GLASS_IC = mat('glass_ic', glass_build((.18, .3, .42), 60))
M_GLASS_BK = mat('glass_bk', glass_build((.42, .5, .58), 130))
M_GHOST = mat('ghost', emission(C(1, .8, .3), 7))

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

def tapered_prism(name, w0, w1, z0, z1, m, n=4, rot=math.pi / 4):
    verts = []
    for w, z in ((w0, z0), (w1, z1)):
        for i in range(n):
            a = rot + 2 * math.pi * i / n; verts.append((w / 2 * math.cos(a) * math.sqrt(2), w / 2 * math.sin(a) * math.sqrt(2), z))
    faces = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))]
    return mesh_from(name, verts, faces, m)

def join(objs, name):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]; bpy.ops.object.join(); o = bpy.context.object; o.name = name
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); return o

# ---- ground ----
bpy.ops.mesh.primitive_plane_add(size=3000, location=(0, 0, 0)); g = bpy.context.object; g.data.materials.append(M_SAND)

# ---- Great Pyramid (original 146.6 m) ----
pyr = pyramid('pyramid', X_PYR, M_STONE); pyr.location = (X_PYR, 0, 0); pyr.rotation_euler = (0, 0, math.radians(8))

# ---- Cairo Tower (187 m): lattice shaft, flared pod, white cap, mast ----
ct_shaft = lathe('ct_shaft', [(.105, 0), (.085, .4), (.075, .9), (.085, 1.38), (.13, 1.47)], M_LATTICE)
ct_pod = lathe('ct_pod', [(.13, 1.47), (.15, 1.5), (.15, 1.6), (.12, 1.63), (.06, 1.66), (.0, 1.67)], M_WHITE)
ct_mast = lathe('ct_mast', [(.012, 1.66), (.006, 1.87), (0, 1.871)], M_WHITE, n=12)
ct = join([ct_shaft, ct_pod, ct_mast], 'cairo_tower'); ct.location = (X_CT, 0, 0)

# ---- Iconic Tower (393.8 m): obelisk-like, tapering, pointed ----
ic_body = tapered_prism('ic_body', .62, .3, 0, 3.55, M_GLASS_IC, n=8, rot=math.pi / 8)
ic_tip = mesh_from('ic_tip', [(.15 * math.sqrt(2) * math.cos(math.pi / 8 + 2 * math.pi * i / 8), .15 * math.sqrt(2) * math.sin(math.pi / 8 + 2 * math.pi * i / 8), 3.55) for i in range(8)] + [(0, 0, 3.938)],
                   [(i, (i + 1) % 8, 8) for i in range(8)], M_WHITE)
ic = join([ic_body, ic_tip], 'iconic'); ic.location = (X_IC, 0, 0)

# ---- Burj Khalifa (828 m): Y plan, spiralling setbacks, spire ----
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
bk = join(parts + [core], 'burj'); bk.location = (X_BK, 0, 0)

# ---- ghost pyramids stacked (5.65 x the pyramid) ----
ghosts = []
for i in range(6):
    o = pyramid(f'ghost{i}', X_STACK, M_GHOST); o.location = (X_STACK, 0, i * PYR_H)
    wf = o.modifiers.new('wf', 'WIREFRAME'); wf.thickness = .035
    if i == 5:   # only the part below 828 m
        bpy.ops.mesh.primitive_cube_add(size=1, location=(X_STACK, 0, 8.28 - 1)); cutter = bpy.context.object; cutter.scale = (3, 3, 2)
        bo = o.modifiers.new('clip', 'BOOLEAN'); bo.operation = 'INTERSECT'; bo.object = cutter; bo.solver = 'EXACT'; cutter.hide_render = True; cutter.hide_viewport = True
    ghosts.append(o)

# ---- rise-up animations (scale z from the ground) ----
def rise(o, t0, t1, from_zero=True):
    key(o, F(0), scale=(1, 1, 0.001)); key(o, F(t0), scale=(1, 1, 0.001)); key(o, F(t1), scale=(1, 1, 1))
    for fc in o.animation_data.action.fcurves:
        for k in fc.keyframe_points: k.interpolation = 'BEZIER'; k.handle_left_type = k.handle_right_type = 'AUTO_CLAMPED'
rise(ct, 9.0, 10.4); rise(ic, 14.2, 15.8); rise(bk, 20.0, 22.6)
for i, o in enumerate(ghosts):
    t = 27.6 + i * .42
    o.hide_render = True; o.keyframe_insert('hide_render', frame=1); o.hide_render = False; o.keyframe_insert('hide_render', frame=F(t))

# ---- sky + sun (late afternoon) ----
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear()
wo = nt.nodes.new('ShaderNodeOutputWorld'); tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); link(nt, tc.outputs['Generated'], sp.inputs[0])
gr = ramp(nt, [(0, C(1, .72, .48)), (.06, C(.98, .78, .6)), (.22, C(.45, .62, .9)), (1, C(.08, .2, .55))], sp.outputs['Z'])
bg = node(nt, 'ShaderNodeBackground', Strength=.9); link(nt, gr.outputs[0], bg.inputs[0]); link(nt, bg.outputs[0], wo.inputs[0])
s = sun_from((-.62, -.72, .3), 2.6, (1, .84, .62), angle=1.2)
TL = [
    [0.0, (-2.6, -4.6, .25), (-.1, 0, .85), 28],
    [3.4, (-2.2, -4.2, .35), (0, 0, .8)],
    [8.6, (.6, -6.4, .9), (1.6, 0, .95)],
    [13.6, (2.6, -8.2, 1.4), (3.5, 0, 1.4)],
    [19.4, (5.4, -12.5, .9), (7.4, 0, 3.0), 24],
    [26.6, (5.7, -16.6, .6), (5.7, 0, 5.0), 20],
    [33.0, (5.8, -17.0, .65), (5.75, 0, 5.05)],
    [41.0, (5.9, -17.6, .7), (5.75, 0, 5.1)],
]
camera(TL, lens=28, clip=(.05, 2000))
settings(exposure=0.0)

def anchors():
    return {
        'pyrTop': Vector((X_PYR, 0, PYR_H)), 'pyrBase': Vector((X_PYR + 1.25, -1.25, 0)), 'pyrBaseC': Vector((X_PYR, 0, 0)),
        'ctTop': Vector((X_CT, 0, 1.87 * ct.scale.z)), 'ctBase': Vector((X_CT, 0, 0)),
        'icTop': Vector((X_IC, 0, 3.938 * ic.scale.z)), 'icBase': Vector((X_IC, 0, 0)),
        'bkTop': Vector((X_BK, 0, 8.28 * bk.scale.z)), 'bkBase': Vector((X_BK, 0, 0)),
        'stackTop': Vector((X_STACK, 0, 8.28)), 'stackMid': Vector((X_STACK, 0, 4.2)),
    }
run(41, anchors)
