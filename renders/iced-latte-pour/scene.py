import bpy, math, random, sys
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
RES_X = int(argv[0]) if len(argv) > 0 else 1080
RES_Y = int(argv[1]) if len(argv) > 1 else 1920
SAMPLES = int(argv[2]) if len(argv) > 2 else 32

random.seed(7)
bpy.ops.wm.read_factory_settings(use_empty=True)
scn = bpy.context.scene
FPS, F_END = 30, 210
scn.render.fps = FPS
scn.frame_start, scn.frame_end = 1, F_END

# ---------------------------------------------------------------- helpers
INTERP = {"CONSTANT": 0, "LINEAR": 1, "BEZIER": 2}
def fc_set(owner, path, idx, frames, vals, interp="LINEAR"):
    if owner.animation_data is None:
        owner.animation_data_create()
    ad = owner.animation_data
    if ad.action is None:
        ad.action = bpy.data.actions.new(owner.name + "Act")
    fc = ad.action.fcurves.find(path, index=idx) or ad.action.fcurves.new(path, index=idx)
    kp = fc.keyframe_points
    kp.add(len(frames))
    kp.foreach_set("co", [c for pr in zip(frames, vals) for c in pr])
    kp.foreach_set("interpolation", [INTERP[interp]] * len(frames))
    fc.update()

def mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    return m, m.node_tree.nodes, m.node_tree.links

def bsdf(m):
    return m.node_tree.nodes["Principled BSDF"]

def link_obj(o):
    scn.collection.objects.link(o)
    return o

def mesh_obj(name, verts, faces):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    return link_obj(bpy.data.objects.new(name, me))

def lathe(name, profile, seg=96, cap_bottom=False, cap_top=False):
    """profile: list of (r, z) from bottom to top."""
    verts, faces = [], []
    n = len(profile)
    for i in range(seg):
        a = 2 * math.pi * i / seg
        for r, z in profile:
            verts.append((r * math.cos(a), r * math.sin(a), z))
    for i in range(seg):
        j = (i + 1) % seg
        for k in range(n - 1):
            faces.append((i * n + k, j * n + k, j * n + k + 1, i * n + k + 1))
    if cap_bottom:
        faces.append(tuple(i * n for i in reversed(range(seg))))
    if cap_top:
        faces.append(tuple(i * n + n - 1 for i in range(seg)))
    o = mesh_obj(name, verts, faces)
    for p in o.data.polygons:
        p.use_smooth = True
    return o

def shadow_clear(m):
    nt = m.node_tree; out = nt.nodes["Material Output"]
    src = out.inputs["Surface"].links[0].from_socket
    lp = nt.nodes.new("ShaderNodeLightPath"); tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mx = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lp.outputs["Is Shadow Ray"], mx.inputs[0])
    nt.links.new(src, mx.inputs[1]); nt.links.new(tr.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs["Surface"])

def smoothstep_nodes(nt, a, b, x):
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.interpolation_type = "SMOOTHSTEP"
    nt.links.new(x, mr.inputs["Value"])
    if isinstance(a, float): mr.inputs["From Min"].default_value = a
    else: nt.links.new(a, mr.inputs["From Min"])
    if isinstance(b, float): mr.inputs["From Max"].default_value = b
    else: nt.links.new(b, mr.inputs["From Max"])
    return mr.outputs["Result"]

# ---------------------------------------------------------------- cup geometry
H = 1.70          # cup height
RB, RT = 0.42, 0.58   # outer radius bottom / top
WALL = 0.012
BASE_T = 0.05

def cup_r(z):
    return RB + (RT - RB) * z / H

outer = [(0.0, 0.0), (RB - 0.02, 0.0), (RB, 0.02)]
for k in range(1, 21):
    z = H * k / 20
    outer.append((cup_r(z), z))
outer += [(RT + 0.018, H + 0.006), (RT + 0.022, H + 0.02), (RT + 0.012, H + 0.032), (RT - WALL, H + 0.02)]
inner = []
for k in range(20, 0, -1):
    z = H * k / 20
    inner.append((cup_r(z) - WALL, max(z, BASE_T)))
inner += [(RB - WALL - 0.02, BASE_T), (0.0, BASE_T)]
cup = lathe("Cup", outer + inner, seg=128)

m_cup, n, l = mat("CupPlastic")
b = bsdf(m_cup)
b.inputs["Base Color"].default_value = (1, 1, 1, 1)
b.inputs["Roughness"].default_value = 0.03
b.inputs["IOR"].default_value = 1.45
b.inputs["Transmission Weight"].default_value = 1.0

# printed generic green "coffee house" badge (front of cup, procedural)
tc = n.new("ShaderNodeTexCoord")
sep = n.new("ShaderNodeSeparateXYZ")
l.new(tc.outputs["Object"], sep.inputs[0])
# distance in (x, z) plane from badge centre, only on front (y<0)
cz = n.new("ShaderNodeMath"); cz.operation = "SUBTRACT"; cz.inputs[1].default_value = 0.92
l.new(sep.outputs["Z"], cz.inputs[0])
cx = n.new("ShaderNodeCombineXYZ")
l.new(sep.outputs["X"], cx.inputs["X"]); l.new(cz.outputs[0], cx.inputs["Y"])
ln = n.new("ShaderNodeVectorMath"); ln.operation = "LENGTH"
l.new(cx.outputs[0], ln.inputs[0])
d = ln.outputs["Value"]
front = n.new("ShaderNodeMath"); front.operation = "LESS_THAN"; front.inputs[1].default_value = 0.0
l.new(sep.outputs["Y"], front.inputs[0])

def ring(r0, r1):
    a = n.new("ShaderNodeMath"); a.operation = "GREATER_THAN"; a.inputs[1].default_value = r0
    l.new(d, a.inputs[0])
    c = n.new("ShaderNodeMath"); c.operation = "LESS_THAN"; c.inputs[1].default_value = r1
    l.new(d, c.inputs[0])
    m_ = n.new("ShaderNodeMath"); m_.operation = "MULTIPLY"
    l.new(a.outputs[0], m_.inputs[0]); l.new(c.outputs[0], m_.inputs[1])
    return m_.outputs[0]

green_disk = ring(-1.0, 0.22)
white_ring = ring(0.16, 0.178)
white_dot = ring(-1.0, 0.06)
white = n.new("ShaderNodeMath"); white.operation = "MAXIMUM"
l.new(white_ring, white.inputs[0]); l.new(white_dot, white.inputs[1])
badge = n.new("ShaderNodeMath"); badge.operation = "MULTIPLY"
l.new(green_disk, badge.inputs[0]); l.new(front.outputs[0], badge.inputs[1])
white_m = n.new("ShaderNodeMath"); white_m.operation = "MULTIPLY"
l.new(white.outputs[0], white_m.inputs[0]); l.new(badge.outputs[0], white_m.inputs[1])

ink = n.new("ShaderNodeBsdfPrincipled")
ink.inputs["Roughness"].default_value = 0.35
col_mix = n.new("ShaderNodeMix"); col_mix.data_type = "RGBA"
col_mix.inputs["A"].default_value = (0.0, 0.24, 0.16, 1)   # brand-ish green
col_mix.inputs["B"].default_value = (0.95, 0.95, 0.93, 1)
l.new(white_m.outputs[0], col_mix.inputs["Factor"])
l.new(col_mix.outputs["Result"], ink.inputs["Base Color"])
mix_sh = n.new("ShaderNodeMixShader")
l.new(badge.outputs[0], mix_sh.inputs[0])
l.new(b.outputs[0], mix_sh.inputs[1]); l.new(ink.outputs[0], mix_sh.inputs[2])
l.new(mix_sh.outputs[0], n["Material Output"].inputs["Surface"])
cup.data.materials.append(m_cup)
shadow_clear(m_cup)

# ---------------------------------------------------------------- liquid (shape-key driven fill)
LR = WALL - 0.005
z0 = BASE_T + 0.002
liq_profile_basis = [(0.0, z0), (cup_r(z0) - LR, z0), (cup_r(z0) - LR, z0 + 0.001), (0.0, z0 + 0.001)]
liquid = lathe("Liquid", liq_profile_basis, seg=128)
for e in liquid.data.edges:
    a, b_ = e.vertices
    if a % 4 == b_ % 4 and a % 4 in (1, 2):
        e.use_edge_sharp = True
Hmax = H - 0.02
liquid.shape_key_add(name="Basis")
sk = liquid.shape_key_add(name="Full")
seg_n = 4
for i, v in enumerate(sk.data):
    k = i % seg_n
    if k >= 2:  # top ring + top centre
        co = v.co.copy()
        rr = math.hypot(co.x, co.y)
        new_r = (cup_r(Hmax) - LR) if rr > 1e-6 else 0.0
        if rr > 1e-6:
            v.co.x = co.x / rr * new_r
            v.co.y = co.y / rr * new_r
        v.co.z = Hmax + (0.001 if k == 3 else 0.0)
# fix normals smoothing on top: use flat top by auto smooth off
for p in liquid.data.polygons:
    p.use_smooth = True

def level_to_key(zlevel):
    return (zlevel - z0) / (Hmax - z0)

# timeline
F_MILK0, F_MILK1 = 20, 95      # milk stream on
F_ESP0, F_ESP1 = 112, 150      # espresso stream on
F_STRAW = 168
MILK_LEVEL = 1.12
ESP_LEVEL = 1.42

def ease(t):
    t = min(max(t, 0.0), 1.0)
    return t * t * (3 - 2 * t)

def level_at(f):
    if f <= F_MILK0 + 4: return z0
    if f <= F_MILK1 + 4:
        t = (f - F_MILK0 - 4) / (F_MILK1 - F_MILK0)
        return z0 + (MILK_LEVEL - z0) * (1 - (1 - min(t, 1)) ** 1.6)
    if f <= F_ESP0 + 4: return MILK_LEVEL
    t = (f - F_ESP0 - 4) / (F_ESP1 - F_ESP0)
    return MILK_LEVEL + (ESP_LEVEL - MILK_LEVEL) * ease(t)

FR = list(range(1, F_END + 1))
fc_set(liquid.data.shape_keys, 'key_blocks["Full"].value', 0, FR, [level_to_key(level_at(f)) for f in FR])

# liquid material: milk -> espresso marbling, driven by "boundary" value
m_liq, n, l = mat("LatteLiquid")
b = bsdf(m_liq)
b.inputs["Roughness"].default_value = 0.12
b.inputs["Subsurface Weight"].default_value = 0.15
b.inputs["Subsurface Radius"].default_value = (0.25, 0.18, 0.12)
b.inputs["Subsurface Scale"].default_value = 0.015
geo = n.new("ShaderNodeNewGeometry")
sepz = n.new("ShaderNodeSeparateXYZ")
l.new(geo.outputs["Position"], sepz.inputs[0])
noise = n.new("ShaderNodeTexNoise")
noise.inputs["Scale"].default_value = 3.5
noise.inputs["Detail"].default_value = 6.0
noise.inputs["Distortion"].default_value = 1.2
noise_w = n.new("ShaderNodeValue"); noise_w.label = "flow"
noise.noise_dimensions = "4D"
l.new(noise_w.outputs[0], noise.inputs["W"])
l.new(geo.outputs["Position"], noise.inputs["Vector"])
amp = n.new("ShaderNodeValue"); amp.label = "swirl_amp"
nsc = n.new("ShaderNodeMath"); nsc.operation = "MULTIPLY_ADD"
l.new(noise.outputs["Fac"], nsc.inputs[0]); l.new(amp.outputs[0], nsc.inputs[1])
l.new(sepz.outputs["Z"], nsc.inputs[2])
bound = n.new("ShaderNodeValue"); bound.label = "boundary"
width = n.new("ShaderNodeValue"); width.label = "width"
hi = n.new("ShaderNodeMath"); hi.operation = "ADD"
l.new(bound.outputs[0], hi.inputs[0]); l.new(width.outputs[0], hi.inputs[1])
mixfac = smoothstep_nodes(m_liq.node_tree, bound.outputs[0], hi.outputs[0], nsc.outputs[0])
cmix = n.new("ShaderNodeMix"); cmix.data_type = "RGBA"
cmix.inputs["A"].default_value = (0.86, 0.80, 0.70, 1)   # milk (slightly creamy)
cmix.inputs["B"].default_value = (0.10, 0.035, 0.012, 1)  # espresso
l.new(mixfac, cmix.inputs["Factor"])
l.new(cmix.outputs["Result"], b.inputs["Base Color"])
liquid.data.materials.append(m_liq)

def kf(node, val, f):
    node.outputs[0].default_value = val
    node.outputs[0].keyframe_insert("default_value", frame=f)

kf(bound, 9.0, 1); kf(bound, 9.0, F_ESP0 + 3)
kf(bound, MILK_LEVEL + 0.02, F_ESP0 + 4); kf(bound, MILK_LEVEL - 0.30, F_END)
kf(width, 0.05, F_ESP0 + 4); kf(width, 0.35, F_END)
kf(amp, 0.05, F_ESP0 + 4); kf(amp, 0.45, F_END)
kf(noise_w, 0.0, 1); kf(noise_w, 2.5, F_END)
for fc in m_liq.node_tree.animation_data.action.fcurves:
    for kp in fc.keyframe_points:
        kp.interpolation = "LINEAR"
# the boundary jump must be instant
for fc in m_liq.node_tree.animation_data.action.fcurves:
    pass

# ---------------------------------------------------------------- ice cubes
m_ice, n, l = mat("Ice")
b = bsdf(m_ice)
b.inputs["Transmission Weight"].default_value = 1.0
b.inputs["IOR"].default_value = 1.31
b.inputs["Roughness"].default_value = 0.08
bump = n.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.25
nz = n.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 18
l.new(nz.outputs["Fac"], bump.inputs["Height"]); l.new(bump.outputs[0], b.inputs["Normal"])
shadow_clear(m_ice)

ice_objs = []
placed = []
for i in range(11):
    for _try in range(200):
        z = random.uniform(0.25, 1.25)
        rmax = cup_r(z) - 0.2
        a = random.uniform(0, 2 * math.pi)
        rr = random.uniform(0, rmax)
        p = Vector((rr * math.cos(a), rr * math.sin(a), z))
        if all((p - q).length > 0.27 for q in placed):
            placed.append(p); break
    bpy.ops.mesh.primitive_cube_add(size=0.22, location=placed[-1])
    c = bpy.context.active_object
    c.name = f"Ice{i}"
    c.rotation_euler = (random.uniform(0, 3), random.uniform(0, 3), random.uniform(0, 3))
    c.scale = (random.uniform(0.85, 1.1), random.uniform(0.85, 1.1), random.uniform(0.8, 1.0))
    bev = c.modifiers.new("bev", "BEVEL"); bev.width = 0.03; bev.segments = 4
    c.data.materials.append(m_ice)
    bpy.ops.object.shade_smooth()
    ice_objs.append(c)

# ice cubes get nudged up a little as liquid rises around them (buoyancy feel)
for c in ice_objs:
    base = c.location.z
    fr = list(range(1, F_END + 1, 3)); vals = []
    for f in fr:
        lv = level_at(f)
        lift = max(0.0, min(0.06, (lv - base) * 0.08))
        vals.append(base + lift + 0.004 * math.sin(f * 0.15 + base * 9) * (lv > base))
    fc_set(c, "location", 2, fr, vals)

# ---------------------------------------------------------------- pour streams
def make_stream(name, radius, color, rough, sss):
    s = lathe(name, [(radius, -k / 60.0) for k in range(61)][::-1] + [], seg=32)
    s.data.polygons.foreach_set("use_smooth", [True] * len(s.data.polygons))
    sub = s.modifiers.new("sub", "SUBSURF"); sub.levels = 0; sub.render_levels = 1
    tex = bpy.data.textures.new(name + "Noise", "CLOUDS"); tex.noise_scale = 0.35
    disp = s.modifiers.new("wobble", "DISPLACE"); disp.texture = tex; disp.strength = radius * 0.5
    disp.texture_coords = "GLOBAL"
    m, nn, ll = mat(name + "Mat")
    bb = bsdf(m)
    bb.inputs["Base Color"].default_value = color
    bb.inputs["Roughness"].default_value = rough
    bb.inputs["Subsurface Weight"].default_value = sss
    bb.inputs["Subsurface Scale"].default_value = 0.05
    s.data.materials.append(m)
    return s, disp

TOP_Z = 6.0
milk_s, milk_disp = make_stream("MilkStream", 0.055, (0.9, 0.86, 0.78, 1), 0.1, 0.6)
esp_s, esp_disp = make_stream("EspressoStream", 0.03, (0.09, 0.03, 0.01, 1), 0.08, 0.2)
milk_s.location = (0.10, -0.02, TOP_Z)
esp_s.location = (-0.12, 0.06, TOP_Z)
milk_empty = bpy.data.objects.new("MilkNoise", None); link_obj(milk_empty)

def animate_stream_simple(s, f0, f1, speed=0.55):
    x, y = s.location.x, s.location.y
    tops, lens, hid = [], [], []
    for f in range(1, F_END + 1):
        surf = level_at(f) - 0.03
        if f < f0:
            top, bot = TOP_Z, TOP_Z
        elif f < f1:
            top, bot = TOP_Z, max(TOP_Z - (f - f0) * speed, surf)
        else:
            top = max(TOP_Z - (f - f1) * speed, surf)
            bot = surf
        length = top - bot
        tops.append(top); lens.append(max(length, 0.0001)); hid.append(float(length < 0.01))
    FRs = list(range(1, F_END + 1))
    fc_set(s, "location", 2, FRs, tops)
    fc_set(s, "scale", 2, FRs, lens)
    fc_set(s, "hide_render", 0, FRs, hid, "CONSTANT")

animate_stream_simple(milk_s, F_MILK0, F_MILK1)
animate_stream_simple(esp_s, F_ESP0, F_ESP1, speed=0.6)

# animate noise offsets so streams ripple
for tex_name in ("MilkStreamNoise", "EspressoStreamNoise"):
    pass
for s, disp in ((milk_s, milk_disp), (esp_s, esp_disp)):
    e = bpy.data.objects.new(s.name + "Tex", None); link_obj(e)
    disp.texture_coords = "OBJECT"; disp.texture_coords_object = e
    e.location = (0, 0, 0); e.keyframe_insert("location", frame=1)
    e.location = (0, 0, 9.0); e.keyframe_insert("location", frame=F_END)
    for fc in e.animation_data.action.fcurves:
        for kp in fc.keyframe_points: kp.interpolation = "LINEAR"

# ---------------------------------------------------------------- splash droplets
def droplets(prefix, src_obj, f0, f1, color, count, size):
    m, nn, ll = mat(prefix + "DropMat")
    bb = bsdf(m); bb.inputs["Base Color"].default_value = color
    bb.inputs["Roughness"].default_value = 0.1
    x0, y0 = src_obj.location.x, src_obj.location.y
    for i in range(count):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=size * random.uniform(0.5, 1.0))
        d = bpy.context.active_object; d.name = f"{prefix}Drop{i}"
        bpy.ops.object.shade_smooth()
        d.data.materials.append(m)
        t_birth = random.randint(f0 + 6, f1 - 4)
        life = random.randint(7, 12)
        ang = random.uniform(0, 2 * math.pi)
        vh = random.uniform(0.012, 0.03)
        vz = random.uniform(0.03, 0.06)
        px, py, pz, ph = [], [], [], []
        for f in range(1, F_END + 1):
            if t_birth <= f <= t_birth + life:
                t = f - t_birth
                surf = level_at(t_birth)
                z = surf + vz * t - 0.006 * t * t
                d.location = (x0 + math.cos(ang) * vh * t, y0 + math.sin(ang) * vh * t, z)
                hidden = z < level_at(f) - 0.01
            else:
                d.location = (x0, y0, -5)
                hidden = True
            px.append(d.location.x); py.append(d.location.y); pz.append(d.location.z); ph.append(float(hidden))
        FRd = list(range(1, F_END + 1))
        for ax, arr in enumerate((px, py, pz)):
            fc_set(d, "location", ax, FRd, arr)
        fc_set(d, "hide_render", 0, FRd, ph, "CONSTANT")

droplets("Milk", milk_s, F_MILK0, F_MILK1, (0.9, 0.86, 0.78, 1), 26, 0.022)
droplets("Esp", esp_s, F_ESP0, F_ESP1, (0.09, 0.03, 0.01, 1), 14, 0.016)

# ---------------------------------------------------------------- straw (drops in at the end)
straw = lathe("Straw", [(0.032, 0.0), (0.032, 2.4), (0.026, 2.4), (0.026, 0.0)], seg=32)
m_st, n, l = mat("StrawGreen")
b = bsdf(m_st); b.inputs["Base Color"].default_value = (0.0, 0.10, 0.05, 1)
b.inputs["Roughness"].default_value = 0.25
straw.data.materials.append(m_st)
straw.rotation_euler = (math.radians(-8), math.radians(10), 0)
straw.location = (0.18, 0.12, 5.5)
straw.keyframe_insert("location", frame=F_STRAW)
straw.location = (0.18, 0.12, 0.35)
straw.keyframe_insert("location", frame=F_STRAW + 12)
straw.location = (0.18, 0.12, 0.40)
straw.keyframe_insert("location", frame=F_STRAW + 16)

# ---------------------------------------------------------------- set: table + backdrop
# curved backdrop
bd_verts, bd_faces = [], []
W = 30
prof = [(-12.0, 0.0)]
for k in range(13):
    a = math.pi / 2 * k / 12
    prof.append((4 + 2.5 * math.sin(a), 2.5 - 2.5 * math.cos(a)))
prof.append((6.5, 14.0))
for xi, xx in enumerate((-W, W)):
    for (yy, zz) in prof:
        bd_verts.append((xx, yy, zz))
np_ = len(prof)
for k in range(np_ - 1):
    bd_faces.append((k, k + 1, np_ + k + 1, np_ + k))
backdrop = mesh_obj("Backdrop", bd_verts, bd_faces)
for p in backdrop.data.polygons: p.use_smooth = True
m_bd, n, l = mat("BackdropMat")
b = bsdf(m_bd); b.inputs["Roughness"].default_value = 0.55; b.inputs["Specular IOR Level"].default_value = 0.06
grad_tc = n.new("ShaderNodeTexCoord"); gsep = n.new("ShaderNodeSeparateXYZ")
l.new(grad_tc.outputs["Object"], gsep.inputs[0])
gr = n.new("ShaderNodeMapRange"); gr.inputs["From Min"].default_value = 0; gr.inputs["From Max"].default_value = 8
l.new(gsep.outputs["Z"], gr.inputs["Value"])
gcr = n.new("ShaderNodeValToRGB")
gcr.color_ramp.elements[0].color = (0.012, 0.022, 0.016, 1)
gcr.color_ramp.elements[1].color = (0.004, 0.012, 0.009, 1)
l.new(gr.outputs[0], gcr.inputs[0]); l.new(gcr.outputs[0], b.inputs["Base Color"])
backdrop.data.materials.append(m_bd)

# ---------------------------------------------------------------- lights
def area(name, loc, rot, size, power, color):
    ld = bpy.data.lights.new(name, "AREA"); ld.size = size; ld.energy = power; ld.color = color
    ld.shape = "RECTANGLE"; ld.size_y = size * 1.6
    o = bpy.data.objects.new(name, ld); o.location = loc; o.rotation_euler = rot
    link_obj(o)
    return o

def aim(o, target=(0, 0, 0.9)):
    d = Vector(target) - o.location
    o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()

k = area("Key", (-3.2, -2.6, 3.2), (0, 0, 0), 2.2, 900, (1.0, 0.93, 0.85)); aim(k)
r1 = area("RimR", (2.6, 1.6, 2.2), (0, 0, 0), 0.8, 500, (1.0, 0.85, 0.65)); aim(r1)
r2 = area("RimL", (-2.4, 1.8, 1.6), (0, 0, 0), 0.6, 300, (0.75, 0.95, 0.85)); aim(r2)
bk = area("Back", (0, 3.5, 1.0), (0, 0, 0), 2.0, 400, (1.0, 0.9, 0.75)); aim(bk, (0, 0, 1.2))
top = area("Top", (0, -0.6, 5.0), (0, 0, 0), 1.2, 250, (1, 1, 1)); aim(top, (0, 0, 1.0))

world = bpy.data.worlds.new("World"); scn.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (0.01, 0.014, 0.012, 1)
world.node_tree.nodes["Background"].inputs[1].default_value = 1.0

# ---------------------------------------------------------------- camera
cam_d = bpy.data.cameras.new("Cam"); cam_d.lens = 50
cam_d.dof.use_dof = True; cam_d.dof.aperture_fstop = 4.0
cam = bpy.data.objects.new("Cam", cam_d); link_obj(cam); scn.camera = cam
target = bpy.data.objects.new("CamTarget", None); link_obj(target)
cam_d.dof.focus_object = target
tc_ = cam.constraints.new("TRACK_TO"); tc_.target = target
tc_.track_axis = "TRACK_NEGATIVE_Z"; tc_.up_axis = "UP_Y"

def cam_key(f, ang_deg, dist, h, tz):
    a = math.radians(ang_deg)
    cam.location = (dist * math.sin(a), -dist * math.cos(a), h)
    cam.keyframe_insert("location", frame=f)
    target.location = (0, 0, tz)
    target.keyframe_insert("location", frame=f)

cam_key(1, -24, 5.6, 2.2, 1.35)
cam_key(F_MILK1, -8, 5.0, 2.0, 1.25)
cam_key(F_ESP1, 8, 4.7, 2.1, 1.3)
cam_key(F_END, 20, 5.3, 1.9, 1.2)

# ---------------------------------------------------------------- render settings
r = scn.render
r.engine = "CYCLES"
scn.cycles.device = "CPU"
scn.cycles.samples = SAMPLES
scn.cycles.use_denoising = True
scn.cycles.denoiser = "OPENIMAGEDENOISE"
scn.cycles.max_bounces = 10
scn.cycles.transmission_bounces = 10
scn.cycles.transparent_max_bounces = 10
scn.cycles.caustics_reflective = False
scn.cycles.caustics_refractive = False
scn.cycles.blur_glossy = 1.0
scn.cycles.use_adaptive_sampling = True
r.resolution_x, r.resolution_y = RES_X, RES_Y
r.resolution_percentage = 100
r.use_motion_blur = True
r.motion_blur_shutter = 0.4
scn.view_settings.view_transform = "AgX"
scn.view_settings.look = "AgX - Medium High Contrast"
r.image_settings.file_format = "PNG"
r.filepath = "//frames/f_"

bpy.ops.wm.save_as_mainfile(filepath=bpy.path.abspath("//latte.blend") if bpy.data.filepath else
                            __import__("os").path.join(__import__("os").path.dirname(__file__), "latte.blend"))
print("SCENE OK")
