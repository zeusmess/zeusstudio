"""Logo v2 for «حارة ٨ بِت»: flat motion-graphic style (no pixels).

Drawn at 4x and downscaled for smooth edges.
Run:  python3 page5/tools/make_logo_v2.py
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
FONT = ROOT / "assets/fonts/Lalezar.ttf"
OUT = ROOT / "assets/logo"
OUT.mkdir(parents=True, exist_ok=True)

NIGHT = (20, 16, 40)
BADGE = (32, 27, 62)
BRICK = (176, 84, 52)
BRICK_D = (120, 52, 36)
DOOR = (52, 30, 28)
GLOW = (255, 214, 102)
GLOW_L = (255, 240, 190)
AMBER = (255, 170, 0)
RED = (235, 40, 60)
MOON = (245, 240, 220)
CAT = (10, 8, 18)

S = 4  # supersampling


def emblem(d, cx, top, k):
    """Draw the gate + cat + lantern + moon. k = scale factor (1 = full logo)."""
    def P(x, y):  # local coords (design space ~ 0..1080) -> canvas
        return ((cx + x * k) * S, (top + y * k) * S)

    def box(x0, y0, x1, y1):
        a, b = P(x0, y0); c, e = P(x1, y1)
        return [a, b, c, e]

    # moon (crescent)
    d.ellipse(box(-260, -20, -160, 80), fill=MOON)
    d.ellipse(box(-232, -40, -132, 60), fill=BADGE)
    # stars
    for (x, y, r) in [(-120, 20, 6), (250, 60, 7), (230, 150, 5), (-260, 200, 4)]:
        d.ellipse(box(x - r, y - r, x + r, y + r), fill=(170, 160, 220))

    # gate: outer arch
    W, R, base = 210, 210, 470          # half width, arch radius, bottom y
    arch_c = 250                         # arch circle centre y
    d.ellipse(box(-R, arch_c - R, R, arch_c + R), fill=BRICK)
    d.rectangle(box(-W, arch_c, W, base), fill=BRICK)
    # keystone + brick lines
    d.polygon([P(-22, arch_c - R - 6), P(22, arch_c - R - 6), P(14, arch_c - R + 34), P(-14, arch_c - R + 34)], fill=BRICK_D)
    for yy in range(arch_c + 40, base, 55):
        d.line([P(-W, yy), P(-W + 40, yy)], fill=BRICK_D, width=5 * S)
        d.line([P(W - 40, yy), P(W, yy)], fill=BRICK_D, width=5 * S)
    # inner opening
    r2, w2 = 160, 160
    d.ellipse(box(-r2, arch_c - r2 + 10, r2, arch_c + r2 + 10), fill=NIGHT)
    d.rectangle(box(-w2, arch_c + 10, w2, base), fill=NIGHT)
    # door, half open, light pouring out
    d.rectangle(box(-90, 250, 90, base), fill=DOOR)
    d.polygon([P(-10, 250), P(90, 250), P(90, base), P(-10, base)], fill=GLOW)
    d.polygon([P(-10, 250), P(20, 262), P(20, base - 8), P(-10, base)], fill=GLOW_L)
    # the red detail: door knob
    d.ellipse(box(-62, 360, -42, 380), fill=RED)
    # light spill on the ground
    d.polygon([P(-10, base), P(90, base), P(170, base + 40), P(-40, base + 40)], fill=(255, 214, 102, 90))
    # step
    d.rounded_rectangle(box(-W - 40, base, W + 40, base + 40), radius=10 * S, fill=BRICK_D)

    # lantern (fanous) hanging inside the arch
    d.line([P(-110, arch_c - 120), P(-110, 175)], fill=(90, 80, 130), width=4 * S)
    d.polygon([P(-128, 175), P(-92, 175), P(-100, 160), P(-120, 160)], fill=BRICK_D)
    d.rounded_rectangle(box(-128, 175, -92, 225), radius=6 * S, fill=AMBER)
    d.rounded_rectangle(box(-120, 183, -100, 217), radius=4 * S, fill=GLOW_L)
    d.polygon([P(-128, 225), P(-92, 225), P(-110, 242)], fill=BRICK_D)

    # Kahraman the cat sitting on top of the arch
    cxx = 85
    cy = arch_c - int((R * R - cxx * cxx) ** 0.5) + 12  # sits on the curve
    d.ellipse(box(cxx - 48, cy - 92, cxx + 48, cy + 8), fill=CAT)                 # body
    d.ellipse(box(cxx - 36, cy - 140, cxx + 36, cy - 72), fill=CAT)               # head
    d.polygon([P(cxx - 34, cy - 118), P(cxx - 30, cy - 160), P(cxx - 8, cy - 136)], fill=CAT)
    d.polygon([P(cxx + 34, cy - 118), P(cxx + 30, cy - 160), P(cxx + 8, cy - 136)], fill=CAT)
    d.ellipse(box(cxx - 22, cy - 116, cxx - 8, cy - 102), fill=AMBER)            # eyes
    d.ellipse(box(cxx + 8, cy - 116, cxx + 22, cy - 102), fill=AMBER)
    d.arc(box(cxx + 10, cy - 60, cxx + 90, cy + 6), start=300, end=90, fill=CAT, width=13 * S)  # tail


def build(with_text, name):
    size = 1080
    img = Image.new("RGBA", (size * S, size * S), NIGHT + (255,))
    d = ImageDraw.Draw(img, "RGBA")
    # badge
    m = 50
    d.ellipse([m * S, m * S, (size - m) * S, (size - m) * S], fill=BADGE)
    d.ellipse([m * S, m * S, (size - m) * S, (size - m) * S], outline=GLOW, width=10 * S)
    d.ellipse([(m + 22) * S, (m + 22) * S, (size - m - 22) * S, (size - m - 22) * S],
              outline=(255, 214, 102, 70), width=3 * S)

    if with_text:
        emblem(d, 540, 165, 0.82)
        font = ImageFont.truetype(str(FONT), 190 * S)
        txt = "حارة ٨ بِت"
        l, t, r, b = d.textbbox((0, 0), txt, font=font, direction="rtl", language="ar")
        x = (size * S - (r - l)) / 2 - l
        y = 690 * S - t
        d.text((x + 8 * S, y + 8 * S), txt, font=font, fill=RED, direction="rtl", language="ar")
        d.text((x, y), txt, font=font, fill=GLOW, direction="rtl", language="ar")
    else:
        emblem(d, 540, 250, 1.05)

    img = img.resize((size, size), Image.LANCZOS)
    path = OUT / f"{name}.png"
    img.convert("RGB").save(path)
    return path


if __name__ == "__main__":
    print(build(True, "logo_v2_full"))
    print(build(False, "logo_v2_profile_icon"))
