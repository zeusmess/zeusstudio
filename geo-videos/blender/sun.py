"""الأرض 3D ep. 10: the Sun next to the Earth (NASA: diameter 1,392,700 km ≈ 109 Earths; ~1.3 million Earths by volume).
Sun placed right above the Earth (not at its real distance) so both are at the same depth. 1 unit = 1000 km."""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
E = earth(); E.rotation_euler = (0, 0, math.radians(-120))
RS = 696.35; SZ = R + 40 + RS
S = uv_sphere('sun', RS, sun_mat(5.0), loc=(0, 0, SZ), seg=128, rings=64)
halo = uv_sphere('halo', RS * 1.06, glow_shell('halom', (1, .6, .15), 2.5, 2.5), loc=(0, 0, SZ))
row = []
M_E = earth_mat(name='mini')
for i in range(109):
    x = -RS + R + i * 2 * R * (2 * RS - 2 * R) / (2 * R * 108)
    o = uv_sphere(f'e{i}', R, M_E, loc=(x, -(RS + 12), SZ), seg=32, rings=16)
    pop_in(o, 15.0 + i * .045, 15.4 + i * .045); row.append(o)
space_world()
sun_from((0, -.25, 1), 3.2, (1, .93, .82)); sun_from((.3, -1, -.2), .5, (.6, .7, 1))
TL = [[0.0, (0, -30, 2.5), (0, 0, 1.2), 34], [3.6, (0, -40, 6), (0, 0, 5)], [8.6, (0, -1650, 560), (0, 0, 480)],
      [14.6, (0, -1500, 740), (0, 0, 720)], [21.6, (0, -1450, 735), (0, 0, 720)], [28.6, (0, -1700, 560), (0, 0, 470)], [41.0, (0, -1760, 560), (0, 0, 470)]]
camera(TL, lens=34, clip=(.05, 10000)); settings(exposure=-.1)
def anchors():
    return {'earthC': Vector((0, 0, 0)), 'earthT': Vector((0, 0, R)), 'sunC': Vector((0, -RS, SZ)), 'sunT': Vector((0, 0, SZ + RS)),
            'sunB': Vector((0, -RS * .3, SZ - RS)), 'rowL': Vector((-RS, -(RS + 12), SZ)), 'rowR': Vector((RS, -(RS + 12), SZ))}
run(41, anchors)
