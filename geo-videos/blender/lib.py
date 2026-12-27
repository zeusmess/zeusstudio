"""Shared helpers for the "الأرض 3D" Blender scenes.

Each episode script builds its scene, then calls run(anchors) which:
  - keys the camera from a timeline [[t, cam_xyz, target_xyz], ...] (optional per-key lens),
  - sets Cycles CPU render settings,
  - writes proj.json (screen positions of named 3D points per frame, 1080x1920 px),
  - renders the JPEG frame sequence (skips frames already on disk unless --force).

CLI (after --): OUTDIR [--res 720] [--samples 10] [--frames a-b] [--step N] [--force] [--proj-only]
"""
import bpy, math, sys, json, os, time
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = os.path.abspath(argv[0] if argv else 'out/3d/test')
def opt(k, d): return argv[argv.index('--' + k) + 1] if '--' + k in argv else d
RES_W = int(opt('res', 720)); RES_H = RES_W * 16 // 9
SAMPLES = int(opt('samples', 10))
FPS = 24
HERE = os.path.dirname(os.path.abspath(__file__))
os.makedirs(OUT, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps = FPS
F = lambda s: round(s * FPS) + 1
C = lambda r, g, b, a=1: (r, g, b, a)

def smooth(e0, e1, x):
    t = max(0.0, min(1.0, (x - e0) / (e1 - e0))); return t * t * (3 - 2 * t)

def mat(name, build):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); build(nt, out); return m

def link(nt, a, b): nt.links.new(a, b)

def node(nt, kind, **inputs):
    n = nt.nodes.new(kind)
    for k, v in inputs.items(): n.inputs[k].default_value = v
    return n

def ramp(nt, stops, src, interp='LINEAR'):
    r = nt.nodes.new('ShaderNodeValToRGB'); cr = r.color_ramp; cr.interpolation = interp
    cr.elements[0].position, cr.elements[0].color = stops[0]
    cr.elements[1].position, cr.elements[1].color = stops[-1]
    for p, c in stops[1:-1]:
        e = cr.elements.new(p); e.color = c
    link(nt, src, r.inputs[0]); return r

def principled(color, rough=.6, metal=0., emit=None, estr=0.):
    def b(nt, out):
        p = node(nt, 'ShaderNodeBsdfPrincipled', **{'Base Color': color, 'Roughness': rough, 'Metallic': metal})
        if emit: p.inputs['Emission Color'].default_value = emit; p.inputs['Emission Strength'].default_value = estr
        link(nt, p.outputs[0], out.inputs[0])
    return b

def emission(color, strength):
    def b(nt, out):
        e = node(nt, 'ShaderNodeEmission', Color=color, Strength=strength); link(nt, e.outputs[0], out.inputs[0])
    return b

def obj(name, me, m=None):
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    if m: o.data.materials.append(m)
    return o

def uv_sphere(name, r, m=None, loc=(0, 0, 0), seg=96, rings=48, smooth_shade=True):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=rings, radius=r, location=loc)
    o = bpy.context.object; o.name = name
    if smooth_shade: bpy.ops.object.shade_smooth()
    if m: o.data.materials.append(m)
    return o

def cube(name, size, loc, m=None, scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_cube_add(size=size, location=loc); o = bpy.context.object; o.name = name; o.scale = scale
    if m: o.data.materials.append(m)
    return o

def key(o, f, loc=None, rot=None, scale=None):
    if loc is not None: o.location = loc; o.keyframe_insert('location', frame=f)
    if rot is not None: o.rotation_euler = rot; o.keyframe_insert('rotation_euler', frame=f)
    if scale is not None: o.scale = scale; o.keyframe_insert('scale', frame=f)

def ease_all(o, kind='AUTO_CLAMPED'):
    if not o.animation_data: return
    for fc in o.animation_data.action.fcurves:
        for k in fc.keyframe_points: k.interpolation = 'BEZIER'; k.handle_left_type = k.handle_right_type = kind

def space_world(top=(.012, .02, .05), bottom=(.002, .004, .012), stars=True):
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputWorld')
    tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); link(nt, tc.outputs['Generated'], sep.inputs[0])
    g = ramp(nt, [(0, C(*bottom)), (1, C(*top))], sep.outputs['Z'])
    bg = node(nt, 'ShaderNodeBackground', Strength=1.0); link(nt, g.outputs[0], bg.inputs[0])
    if stars:
        vo = nt.nodes.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 420
        link(nt, tc.outputs['Generated'], vo.inputs['Vector'])
        st = ramp(nt, [(0, C(1, 1, 1)), (.035, C(0, 0, 0)), (1, C(0, 0, 0))], vo.outputs['Distance'])
        sb = node(nt, 'ShaderNodeBackground', Strength=2.5); link(nt, st.outputs[0], sb.inputs[0])
        add = nt.nodes.new('ShaderNodeAddShader'); link(nt, bg.outputs[0], add.inputs[0]); link(nt, sb.outputs[0], add.inputs[1])
        link(nt, add.outputs[0], out.inputs[0])
    else: link(nt, bg.outputs[0], out.inputs[0])

def sun(rot_deg, energy, color=(1, 1, 1), angle=2.0):
    bpy.ops.object.light_add(type='SUN', rotation=tuple(math.radians(a) for a in rot_deg))
    l = bpy.context.object; l.data.energy = energy; l.data.color = color; l.data.angle = math.radians(angle); return l

def camera(timeline, lens=32, clip=(0.01, 2000)):
    """timeline: [[t, cam_xyz, target_xyz, (lens)], ...]"""
    cd = bpy.data.cameras.new('cam'); cd.lens = lens; cd.clip_start, cd.clip_end = clip
    cam = bpy.data.objects.new('cam', cd); sc.collection.objects.link(cam); sc.camera = cam
    tgt = bpy.data.objects.new('tgt', None); sc.collection.objects.link(tgt)
    tt = cam.constraints.new('TRACK_TO'); tt.target = tgt; tt.track_axis = 'TRACK_NEGATIVE_Z'; tt.up_axis = 'UP_Y'
    for k in timeline:
        s, cl, tl = k[0], k[1], k[2]
        key(cam, F(s), cl); key(tgt, F(s), tl)
        if len(k) > 3: cd.lens = k[3]; cd.keyframe_insert('lens', frame=F(s))
    for o in (cam, tgt): ease_all(o)
    if cd.animation_data:
        for fc in cd.animation_data.action.fcurves:
            for k in fc.keyframe_points: k.interpolation = 'BEZIER'; k.handle_left_type = k.handle_right_type = 'AUTO_CLAMPED'
    return cam

def settings(exposure=0.0, look='Medium High Contrast', bounces=3, transparent=8):
    r = sc.render; r.engine = 'CYCLES'; r.resolution_x = RES_W; r.resolution_y = RES_H; r.resolution_percentage = 100
    r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 93; r.use_persistent_data = True
    cy = sc.cycles; cy.device = 'CPU'; cy.samples = SAMPLES; cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'
    cy.max_bounces = bounces; cy.diffuse_bounces = 1; cy.glossy_bounces = 1; cy.transmission_bounces = 2; cy.transparent_max_bounces = transparent
    cy.use_fast_gi = True; cy.use_adaptive_sampling = True; cy.adaptive_threshold = float(opt('noise', .04))
    sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = look; sc.view_settings.exposure = exposure

def run(duration, anchors):
    """anchors(): dict name -> world Vector, evaluated per frame."""
    sc.frame_start = 1; sc.frame_end = F(duration)
    cam = sc.camera
    proj = {'fps': FPS, 'frames': {}}
    for f in range(sc.frame_start, sc.frame_end + 1):
        sc.frame_set(f); o = {}
        for k, p in anchors().items():
            v = world_to_camera_view(sc, cam, p)
            o[k] = [round(v.x * 1080, 1), round((1 - v.y) * 1920, 1), round(v.z, 3)]
        proj['frames'][f] = o
    json.dump(proj, open(os.path.join(OUT, 'proj.json'), 'w'))
    if '--proj-only' in argv: return
    fr = opt('frames', f'{sc.frame_start}-{sc.frame_end}'); a, b = (int(v) for v in fr.split('-'))
    step = int(opt('step', 1))
    for f in range(a, b + 1, step):
        path = os.path.join(OUT, f'{f:05d}.jpg')
        if os.path.exists(path) and '--force' not in argv: continue
        t0 = time.time(); sc.frame_set(f); sc.render.filepath = path; bpy.ops.render.render(write_still=True)
        print(f'FRAME {f} {time.time() - t0:.1f}s', flush=True)

def sun_from(direction, energy, color=(1, 1, 1), angle=2.0):
    """A sun light shining FROM `direction` (a vector pointing from the scene towards the light)."""
    d = Vector(direction).normalized()
    bpy.ops.object.light_add(type='SUN'); l = bpy.context.object
    l.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    l.data.energy = energy; l.data.color = color; l.data.angle = math.radians(angle); return l
