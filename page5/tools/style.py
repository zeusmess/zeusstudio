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

    # primitives in local coords ---------------------------------------
    # PIL replaces pixels instead of blending when a colour has alpha, so
    # translucent shapes are drawn on a small layer and composited.
    def _draw(self, pts_box, fn, fill, pad=0):
        if fill is None or len(fill) == 3 or fill[3] == 255:
            fn(self.d, 0, 0)
            return
        x0, y0, x1, y1 = pts_box
        x0, y0 = int(x0 - pad - 2), int(y0 - pad - 2)
        x1, y1 = int(x1 + pad + 2), int(y1 + pad + 2)
        layer = Image.new("RGBA", (max(1, x1 - x0), max(1, y1 - y0)), (0, 0, 0, 0))
        fn(ImageDraw.Draw(layer), x0, y0)
        self.img.alpha_composite(layer, (max(0, x0), max(0, y0)), (max(0, -x0), max(0, -y0)))

    @staticmethod
    def _bbox(pts):
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        return min(xs), min(ys), max(xs), max(ys)

    def ellipse(self, x0, y0, x1, y1, fill):
        b = self.box(x0, y0, x1, y1)
        self._draw(b, lambda d, ox, oy: d.ellipse([b[0] - ox, b[1] - oy, b[2] - ox, b[3] - oy], fill=fill), fill)

    def circle(self, x, y, r, fill):
        self.ellipse(x - r, y - r, x + r, y + r, fill)

    def rect(self, x0, y0, x1, y1, fill, r=0, outline=None, width=0):
        b = self.box(x0, y0, x1, y1)
        rr, ww = (self.W(r) if r else 0), (self.W(width) if width else 0)
        def fn(d, ox, oy):
            bb = [b[0] - ox, b[1] - oy, b[2] - ox, b[3] - oy]
            d.rounded_rectangle(bb, radius=rr, fill=fill, outline=outline, width=ww)
        self._draw(b, fn, fill)
        if outline is not None and fill is not None and len(fill) == 4 and fill[3] < 255:
            self.d.rounded_rectangle(b, radius=rr, outline=outline, width=ww)

    def poly(self, pts, fill):
        q = [self.P(x, y) for x, y in pts]
        self._draw(self._bbox(q), lambda d, ox, oy: d.polygon([(a - ox, b - oy) for a, b in q], fill=fill), fill)

    def line(self, pts, fill, w):
        q = [self.P(x, y) for x, y in pts]
        ww = self.W(w)
        self._draw(self._bbox(q), lambda d, ox, oy: d.line([(a - ox, b - oy) for a, b in q], fill=fill,
                                                         width=ww, joint="curve"), fill, pad=ww)

    def arc(self, x0, y0, x1, y1, a0, a1, fill, w):
        if self.flip < 0:
            a0, a1 = 180 - a1, 180 - a0
        b = self.box(x0, y0, x1, y1)
        ww = self.W(w)
        self._draw(b, lambda d, ox, oy: d.arc([b[0] - ox, b[1] - oy, b[2] - ox, b[3] - oy], a0, a1,
                                              fill=fill, width=ww), fill)

    def text(self, x, y, s, fnt_name="Lalezar", size=64, fill=(255, 255, 255), shadow=None, anchor="mm"):
        s = s.replace("«", "").replace("»", "")  # guillemets break RTL shaping in PIL
        if fnt_name == "Lalezar":
            s = s.replace("…", "...")           # Lalezar has no ellipsis glyph
        f = font(fnt_name, int(size * S))
        px, py = x * S, y * S
        if shadow:
            self.d.text((px + 5 * S, py + 5 * S), s, font=f, fill=shadow, anchor=anchor,
                        direction="rtl", language="ar")
        self.d.text((px, py), s, font=f, fill=fill, anchor=anchor, direction="rtl", language="ar")

    # brand motifs ---------------------------------------------------------
    def text_local(self, x, y, s, fnt_name="Lalezar", size=40, fill=(255, 255, 255)):
        px, py = self.P(x, y)
        self.text(px / S, py / S, s, fnt_name=fnt_name, size=size * self.k, fill=fill)

    def arch(self, cx, base, half_w, fill, top=None):
        """The logo's arch: a rectangle capped by a half circle."""
        top = base - 2.2 * half_w if top is None else top
        c = top + half_w
        self.d.pieslice([(cx - half_w) * S, (c - half_w) * S, (cx + half_w) * S, (c + half_w) * S], 180, 360, fill=fill)
        self.d.rectangle([(cx - half_w) * S, c * S, (cx + half_w) * S, base * S], fill=fill)

    def save(self, path):
        out = self.img.resize((self.w, self.h), Image.LANCZOS).convert("RGB")
        out.save(path)
        return path
