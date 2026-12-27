"""Generates the pixel-art logo for the page «حارة ٨ بِت».

Everything is drawn on a small grid and scaled up with nearest-neighbour,
so every edge is a real pixel. Run:  python3 page5/tools/make_logo.py
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
FONT = ROOT / "assets/fonts/Lalezar.ttf"
OUT = ROOT / "assets/logo"
OUT.mkdir(parents=True, exist_ok=True)

PAL = {
    ".": None,             # transparent
    "N": (20, 16, 40),     # night
    "n": (34, 28, 66),     # night light
    "B": (74, 38, 34),     # brick dark
    "b": (176, 84, 52),    # brick
    "o": (232, 140, 70),   # brick light / torch
    "W": (255, 214, 102),  # warm window light
    "w": (255, 240, 180),  # window glow core
    "K": (12, 10, 20),     # cat black
    "A": (255, 170, 0),    # amber eyes (Kahraman)
    "R": (235, 40, 60),    # the red pixel
    "M": (245, 240, 220),  # moon
    "S": (150, 140, 200),  # stars
    "D": (52, 30, 28),     # door wood
}

# 32 x 32 emblem: the alley gate, a lit window, the moon,
# Kahraman the cat on top of the arch, and one red pixel.
EMBLEM = [
    "................................",
    "...S..........................S.",
    "...........................MM...",
    "..........................MMM...",
    ".......S...........K..K...MM....",
    "...................KKKK.........",
    "...................KAKA.........",
    "...................KKKK.....S...",
    "..................KKKKK.........",
    "..........bbbbbbbbbKKKKbbb......",
    "........bboooooooooKKKKoobb.....",
    ".......booBBBBBBBBBBBBBBBoob....",
    "......boBBnnnnnnnnnnnnnnBBob....",
    ".....boBnnnnnnnnnnnnnnnnnnBob...",
    ".....bBnnnnnnnnnnnnnnnnnnnnBb...",
    ".....bBnnnnBBBBBBnnnnnnnnnnBb...",
    ".....bBnnnnBWWWWBnnnnnnnnnnBb...",
    ".....bBnnnnBWwwWBnnnnnnnnnnBb...",
    ".....bBnnnnBWwwWBnnnnnnnnnnBb...",
    ".....bBnnnnBBBBBBnnnDDDDDnnBb...",
    ".....bBnnnnnnnnnnnnnDDDDDnnBb...",
    ".....bBnnnnnnnnnnnnnDDDDDnnBb...",
    ".....bBnnnnnnnnnnnnnDDDRDnnBb...",
    ".....bBnnnnnnnnnnnnnDDDDDnnBb...",
    ".....bBnnnnnnnnnnnnnDDDDDnnBb...",
    "...bbbBBBBBBBBBBBBBBBBBBBBBBbbb.",
    "...boooooooooooooooooooooooooob.",
    "...bbbbbbbbbbbbbbbbbbbbbbbbbbbb.",
    "................................",
    "................................",
    "................................",
    "................................",
]


def draw_grid(rows, scale):
    h, w = len(rows), len(rows[0])
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    for y, row in enumerate(rows):
        assert len(row) == w, (y, len(row))
        for x, ch in enumerate(row):
            c = PAL[ch]
            if c:
                img.putpixel((x, y), c + (255,))
    return img.resize((w * scale, h * scale), Image.NEAREST)


def pixel_text(text, px_height, scale, color, shadow=None):
    """Render Arabic at a tiny size, then blow it up: a true pixel wordmark."""
    font = ImageFont.truetype(str(FONT), px_height)
    l, t, r, b = font.getbbox(text, direction="rtl", language="ar")
    w, h = r - l + 4, b - t + 4
    small = Image.new("L", (w, h), 0)
    ImageDraw.Draw(small).text((2 - l, 2 - t), text, font=font, fill=255,
                               direction="rtl", language="ar")
    small = small.point(lambda v: 255 if v > 110 else 0)  # hard 1-bit edges
    big = small.resize((w * scale, h * scale), Image.NEAREST)
    layer = Image.new("RGBA", big.size, color + (255,))
    out = Image.new("RGBA", (big.width + scale, big.height + scale), (0, 0, 0, 0))
    if shadow:
        sh = Image.new("RGBA", big.size, shadow + (255,))
        out.paste(sh, (scale, scale), big)
    out.paste(layer, (0, 0), big)
    return out


def build(size=1080, with_text=True, name="logo"):
    bg = Image.new("RGBA", (size, size), PAL["N"] + (255,))
    # pixel vignette ring
    d = ImageDraw.Draw(bg)
    cell = size // 54
    for i in range(54):
        for j in range(54):
            cx, cy = i - 26.5, j - 26.5
            r2 = cx * cx + cy * cy
            if r2 < 26 ** 2 and (i + j) % 2 == 0 and r2 > 23 ** 2:
                d.rectangle([i * cell, j * cell, i * cell + cell - 1, j * cell + cell - 1],
                            fill=PAL["n"])
    emblem_scale = 15 if with_text else 26
    em = draw_grid(EMBLEM, emblem_scale)
    ex = (size - em.width) // 2
    ey = 110 if with_text else (size - em.height) // 2 + emblem_scale * 2
    bg.alpha_composite(em, (ex, ey))
    if with_text:
        word = pixel_text("حارة ٨ بِت", 34, 7, PAL["W"], shadow=PAL["R"])
        bg.alpha_composite(word, ((size - word.width) // 2, ey + em.height - 40))
    bg.convert("RGB").save(OUT / f"{name}.png")
    return OUT / f"{name}.png"


if __name__ == "__main__":
    print(build(with_text=True, name="logo_full"))
    print(build(with_text=False, name="logo_profile_icon"))
