"""Brand identity for «حارة ٨ بِت»: palettes, fonts and drawing helpers.

Every episode, character and title card draws from this file, so the whole
page shares one visual language taken from the logo:
arch shapes, rounded corners, crescent/sun, lantern, warm door light, Kahraman.
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
FONTS = ROOT / "assets/fonts"
S = 4  # supersampling factor

# ---- palettes -------------------------------------------------------------
NIGHT = {
    "sky": (20, 16, 40), "sky2": (32, 27, 62), "wall": (44, 37, 82),
    "brick": (176, 84, 52), "brick_d": (120, 52, 36), "door": (52, 30, 28),
    "light": (255, 214, 102), "light2": (255, 240, 190), "amber": (255, 170, 0),
    "accent": (235, 40, 60), "moon": (245, 240, 220), "star": (170, 160, 220),
    "shadow": (12, 10, 26, 110), "text": (255, 214, 102),
}
DAY = {
    "sky": (248, 222, 176), "sky2": (244, 196, 140), "wall": (236, 186, 132),
    "brick": (200, 102, 62), "brick_d": (150, 70, 46), "door": (96, 56, 44),
    "light": (255, 246, 214), "light2": (255, 255, 240), "amber": (255, 170, 0),
    "accent": (235, 40, 60), "moon": (255, 200, 60), "star": (255, 236, 190),
    "shadow": (120, 70, 90, 70), "text": (60, 30, 40),
}
SHARED = {"cat": (10, 8, 18), "cat_eye": (255, 170, 0), "accent": (235, 40, 60)}


def font(name="Lalezar", size=64):
    f = {"Lalezar": "Lalezar.ttf", "Cairo": "Cairo-Black.ttf"}[name]
    return ImageFont.truetype(str(FONTS / f), size)


class Canvas:
    """Supersampled RGBA canvas with a local coordinate transform."""

    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.img = Image.new("RGBA", (w * S, h * S), tuple(bg[:3]) + (255,))
        self.d = ImageDraw.Draw(self.img, "RGBA")
        self.ox, self.oy, self.k = 0, 0, 1.0
        self.flip = 1

    def at(self, ox, oy, k=1.0, flip=1):
        self.ox, self.oy, self.k, self.flip = ox, oy, k, flip
        return self

    def P(self, x, y):
        return ((self.ox + self.flip * x * self.k) * S, (self.oy + y * self.k) * S)

    def box(self, x0, y0, x1, y1):
        a, b = self.P(x0, y0)
        c, e = self.P(x1, y1)
        return [min(a, c), min(b, e), max(a, c), max(b, e)]

    def W(self, w):
        return max(1, int(w * self.k * S))

    # primitives in local coords
    def ellipse(self, x0, y0, x1, y1, fill):
        self.d.ellipse(self.box(x0, y0, x1, y1), fill=fill)

    def circle(self, x, y, r, fill):
        self.ellipse(x - r, y - r, x + r, y + r, fill)

    def rect(self, x0, y0, x1, y1, fill, r=0):
        if r:
            self.d.rounded_rectangle(self.box(x0, y0, x1, y1), radius=self.W(r), fill=fill)
        else:
            self.d.rectangle(self.box(x0, y0, x1, y1), fill=fill)

    def poly(self, pts, fill):
        self.d.polygon([self.P(x, y) for x, y in pts], fill=fill)

    def line(self, pts, fill, w):
        self.d.line([self.P(x, y) for x, y in pts], fill=fill, width=self.W(w), joint="curve")

    def arc(self, x0, y0, x1, y1, a0, a1, fill, w):
        if self.flip < 0:
            a0, a1 = 180 - a1, 180 - a0
        self.d.arc(self.box(x0, y0, x1, y1), a0, a1, fill=fill, width=self.W(w))

    def text(self, x, y, s, fnt_name="Lalezar", size=64, fill=(255, 255, 255), shadow=None, anchor="mm"):
        f = font(fnt_name, int(size * S))
        px, py = x * S, y * S
        if shadow:
            self.d.text((px + 5 * S, py + 5 * S), s, font=f, fill=shadow, anchor=anchor,
                        direction="rtl", language="ar")
        self.d.text((px, py), s, font=f, fill=fill, anchor=anchor, direction="rtl", language="ar")

    # brand motifs ---------------------------------------------------------
    def arch(self, cx, base, half_w, fill, top=None):
        """The logo's arch: a rectangle capped by a half circle."""
        top = base - 2.2 * half_w if top is None else top
        c = top + half_w
        self.d.ellipse([(cx - half_w) * S, (c - half_w) * S, (cx + half_w) * S, (c + half_w) * S], fill=fill)
        self.d.rectangle([(cx - half_w) * S, c * S, (cx + half_w) * S, base * S], fill=fill)

    def save(self, path):
        out = self.img.resize((self.w, self.h), Image.LANCZOS).convert("RGB")
        out.save(path)
        return path
