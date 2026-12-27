"""الأرض 3D ep. 2: dig to the centre of the Earth. True-scale cut-away Earth (1 unit = 1000 km)
with an octant removed; layer colours are driven by radius in one shader. Then the Kola Superdeep
Borehole (12.262 km) shown at the real crust scale."""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *

R = 6.371; CRUST = R - .035; CMB = R - 2.890; ICB = R - 5.150; KOLA = 12.262 / 1000
ANG = math.radians(32)                      # radial line (on the y=0 cut face) where we "drill"
dirv = Vector((math.sin(ANG), 0, math.cos(ANG)))
LAB = math.radians(48)                      # radial line used for layer labels
dl = Vector((math.sin(LAB), 0, math.cos(LAB)))

def earth_build(nt, out):
    tc = nt.nodes.new('ShaderNodeTexCoord')
    ln = node(nt, 'ShaderNodeVectorMath'); ln.operation = 'LENGTH'; link(nt, tc.outputs['Object'], ln.inputs[0])
    rr = ln.outputs['Value']
    img = nt.nodes.new('ShaderNodeTexImage'); img.image = bpy.data.images.load(os.path.join(HERE, 'tex', 'earth.jpg'))
    link(nt, tc.outputs['UV'], img.inputs[0])
    # interior colour by radius (constant bands with soft inner gradients)
    noi = node(nt, 'ShaderNodeTexNoise', Scale=1.6, Detail=6.0, Roughness=.6); link(nt, tc.outputs['Object'], noi.inputs['Vector'])
    mix_r = node(nt, 'ShaderNodeMath'); mix_r.operation = 'MULTIPLY_ADD'
    link(nt, noi.outputs['Fac'], mix_r.inputs[0]); mix_r.inputs[1].default_value = .36; mix_r.inputs[2].default_value = -.18
    r2 = node(nt, 'ShaderNodeMath'); r2.operation = 'ADD'; link(nt, rr, r2.inputs[0]); link(nt, mix_r.outputs[0], r2.inputs[1])
    nr = node(nt, 'ShaderNodeMath'); nr.operation = 'DIVIDE'; link(nt, r2.outputs[0], nr.inputs[0]); nr.inputs[1].default_value = R
    stops = [
        (0.0, C(1, .93, .6)), (ICB / R - .01, C(1, .78, .22)),              # inner core: white-hot
        (ICB / R, C(1, .42, .02)), (CMB / R - .02, C(.85, .18, .01)),       # outer core: molten orange
        (CMB / R, C(.32, .035, .02)), ((CMB / R + 1) / 2, C(.5, .09, .03)), (CRUST / R - .004, C(.72, .26, .06)),  # mantle
        (CRUST / R, C(.36, .26, .2)), (1.0, C(.24, .18, .14)),              # crust
    ]
    rc = ramp(nt, stops, nr.outputs[0])
    # emission strength by radius: cores glow, mantle faint
    es = ramp(nt, [(0, C(2.6, 2.6, 2.6)), (ICB / R, C(1.6, 1.6, 1.6)), (CMB / R - .01, C(.9, .9, .9)), (CMB / R, C(.25, .25, .25)),
                   (CRUST / R - .01, C(.4, .4, .4)), (CRUST / R, C(0, 0, 0)), (1, C(0, 0, 0))], nr.outputs[0])
    inner = node(nt, 'ShaderNodeBsdfPrincipled', Roughness=.75)
    link(nt, rc.outputs[0], inner.inputs['Base Color']); link(nt, rc.outputs[0], inner.inputs['Emission Color'])
    link(nt, es.outputs[0], inner.inputs['Emission Strength'])
    surf0 = node(nt, 'ShaderNodeBsdfPrincipled', Roughness=.6, **{'Specular IOR Level': .2})
    link(nt, img.outputs[0], surf0.inputs['Base Color'])
    lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = .5
    pw = node(nt, 'ShaderNodeMath'); pw.operation = 'POWER'; link(nt, lw.outputs['Facing'], pw.inputs[0]); pw.inputs[1].default_value = 3
    rim = node(nt, 'ShaderNodeEmission', Color=C(.35, .62, 1)); link(nt, pw.outputs[0], rim.inputs['Strength'])
    surf = nt.nodes.new('ShaderNodeAddShader'); link(nt, surf0.outputs[0], surf.inputs[0]); link(nt, rim.outputs[0], surf.inputs[1])
    # surface = points at (almost) full radius
    sel = node(nt, 'ShaderNodeMath'); sel.operation = 'GREATER_THAN'; link(nt, rr, sel.inputs[0]); sel.inputs[1].default_value = R - .004
    mx = nt.nodes.new('ShaderNodeMixShader'); link(nt, sel.outputs[0], mx.inputs[0]); link(nt, inner.outputs[0], mx.inputs[1]); link(nt, surf.outputs[0], mx.inputs[2])
    link(nt, mx.outputs[0], out.inputs[0])
M_EARTH = mat('earth', earth_build)

def atmo_build(nt, out):
    lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = .5
    pw = node(nt, 'ShaderNodeMath'); pw.operation = 'POWER'; link(nt, lw.outputs['Facing'], pw.inputs[0]); pw.inputs[1].default_value = 5
    em = node(nt, 'ShaderNodeEmission', Color=C(.3, .6, 1), Strength=1.6)
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    mx = nt.nodes.new('ShaderNodeMixShader'); link(nt, pw.outputs[0], mx.inputs[0]); link(nt, tr.outputs[0], mx.inputs[1]); link(nt, em.outputs[0], mx.inputs[2])
    link(nt, mx.outputs[0], out.inputs[0])
M_ATMO = mat('atmo', atmo_build); M_ATMO.blend_method = 'BLEND'

def cut(o):
    c = cube('cutter', 1, (4.5, -4.5, 4.5), scale=(9, 9, 9))
    m = o.modifiers.new('cut', 'BOOLEAN'); m.operation = 'DIFFERENCE'; m.object = c; m.solver = 'EXACT'
    bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier='cut')
    bpy.data.objects.remove(c)

earth = uv_sphere('earth', R, M_EARTH, seg=192, rings=96); cut(earth)

# Kola borehole marker (drawn much thicker than the real 23 cm hole, on the cut face)
M_HOLE = mat('hole', emission(C(1, .12, .2), 9))
bpy.ops.mesh.primitive_cylinder_add(radius=.00045, depth=KOLA, vertices=12)
hole = bpy.context.object; hole.data.materials.append(M_HOLE)
hole.location = dirv * (R - KOLA / 2) + Vector((0, -.0006, 0)); hole.rotation_euler = (0, ANG, 0); hole.parent = earth
hole.hide_render = True
hole.keyframe_insert('hide_render', frame=1)
hole.hide_render = False; hole.keyframe_insert('hide_render', frame=F(27.2))

space_world()
sun_from((.75, -.55, .55), 3.6, (1, .96, .9))
sun_from((-.6, -.4, -.2), .35, (.5, .65, 1))

# Earth spins in to show the cut-away
key(earth, F(0), rot=(0, 0, math.radians(-200)))
key(earth, F(3.6), rot=(0, 0, math.radians(-150)))
key(earth, F(7.4), rot=(0, 0, 0))
ease_all(earth)

D = 1.0
V = Vector((.62, -.66, .43)).normalized()
P = dirv * R
TL = [
    [0,    tuple(V * 27 + Vector((0, 0, -1.2))), (0, 0, -1.6), 34],
    [3.6,  tuple(V * 25 + Vector((0, 0, -1.0))), (0, 0, -1.4)],
    [7.6,  tuple(V * 23), (.4, 0, -.6)],
    [10.6, tuple(dl * 5.3 + Vector((1.2, -7.5, .4))), tuple(dl * 5.3 + Vector((0, 0, -.6)))],
    [14.4, tuple(dl * 2.6 + Vector((1.4, -8.6, .3))), tuple(dl * 2.6 + Vector((0, 0, -.8)))],
    [18.6, tuple(Vector((2.2, -8.4, 2.6))), (0.4, 0, .3)],
    [23.0, tuple(V * 21), (.6, 0, -.4)],
    [26.4, tuple(P + Vector((.45, -1.6, .35))), tuple(P + Vector((0, 0, -.25)))],
    [29.2, tuple(P + Vector((.018, -.085, .008))), tuple(P + Vector((0, 0, -.011)))],
    [32.6, tuple(P + Vector((.02, -.095, .01))), tuple(P + Vector((0, 0, -.012)))],
    [35.8, tuple(V * 24 + Vector((0, 0, -1.0))), (0, 0, -1.5)],
    [42.0, tuple(V * 25.5 + Vector((0, 0, -1.1))), (0, 0, -1.5)],
]
cam = camera(TL, lens=34, clip=(.002, 500))
settings(exposure=-.1)

def anchors():
    mw = earth.matrix_world
    return {
        'surf': mw @ (dl * R), 'crustB': mw @ (dl * CRUST), 'cmb': mw @ (dl * CMB), 'icb': mw @ (dl * ICB), 'center': mw @ Vector((0, 0, 0)),
        'mantleMid': mw @ (dl * (CMB + CRUST) / 2), 'outerMid': mw @ (dl * (CMB + ICB) / 2), 'innerMid': mw @ (dl * ICB * .45),
        'kolaTop': mw @ (dirv * R), 'kolaBot': mw @ (dirv * (R - KOLA)), 'kolaCrust': mw @ (dirv * CRUST),
        'top': mw @ Vector((0, 0, R)),
    }
run(42, anchors)
