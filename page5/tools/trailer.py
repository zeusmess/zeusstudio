"""30-second trailer for «حارة ٨ بِت»: the place, the cast, episode 1, the logo.
Run: python3 page5/tools/trailer.py   ->  page5/out/trailer_30s.mp4
"""
import math
import subprocess
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFilter
from style import Canvas, NIGHT, ROOT, S
from characters import CAST, kahraman
import music

W, H, FPS, DUR = 1080, 1920, 30, 30.0
OUT = ROOT / "out"
OUT.mkdir(exist_ok=True)
WORLD = ROOT / "assets/world"
LOGO = ROOT / "assets/logo/logo_v2_full.png"
LIGHT = NIGHT["light"]

# ---- timeline (seconds) ----------------------------------------------------
T_MAP, T_ALLEY, T_CAST, T_CAT, T_EP, T_LOGO = 0.0, 3.0, 8.5, 21.5, 23.5, 27.0
CD = 2.6  # seconds per character
CAST_ORDER = [
    ("youssef", "smile", "شايف اللي محدش واخد باله منه"),
    ("wanas", "smile", "روشتة للعيا… وجواب للقلب"),
    ("dahshan", "smile", "كفيف… بس هو اللي شايف"),
    ("nawara", "smile", "١٠ سنين… ودفترها فيه أسرار الحارة"),
    ("barai", "angry", "الإيجار مش بيستنى… وهو كمان"),
]
CUTS = [T_ALLEY] + [T_CAST + i * CD for i in range(5)] + [T_CAT, T_EP]


def ease(p):
    p = max(0.0, min(1.0, p))
    return 1 - (1 - p) ** 3


def ease_back(p):
    p = max(0.0, min(1.0, p))
    c1 = 1.70158
    return 1 + (c1 + 1) * (p - 1) ** 3 + c1 * (p - 1) ** 2


def layer(w, h, draw):
    """Draw with the brand Canvas onto a transparent layer."""
    c = Canvas(w, h, (0, 0, 0))
    c.img = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
    c.d = ImageDraw.Draw(c.img, "RGBA")
    draw(c)
    return c.img.resize((w, h), Image.LANCZOS)


@lru_cache(None)
def text_layer(txt, size, font="Lalezar", color=LIGHT, shadow=True, w=W, h=200):
    return layer(w, h, lambda c: c.text(w / 2, h / 2, txt, fnt_name=font, size=size, fill=color,
                                        shadow=NIGHT["accent"] if shadow else None))


def paste(frame, img, x, y, alpha=1.0, scale=1.0):
    if alpha <= 0:
        return
    if scale != 1.0:
        img = img.resize((max(1, int(img.width * scale)), max(1, int(img.height * scale))), Image.BILINEAR)
    if alpha < 1:
        a = img.getchannel("A").point(lambda v: int(v * alpha))
        img = img.copy(); img.putalpha(a)
    frame.alpha_composite(img, (int(x - img.width / 2), int(y - img.height / 2)))


@lru_cache(None)
def sprite(key, expr="neutral", blink=0.0):
    ch = CAST[key]
    k = 1.55 * ch["scale"]
    oy = 350
    w, h = 760, int(oy + 600 * k)

    def draw(c):
        c.at(w / 2, oy, k)
        ch["body"](c)
        c.at(w / 2, oy, k)
        ch["head"](c, expr, blink=blink)
    img = layer(w, h, draw)
    img.info["feet"] = oy + {"nawara": 446, "dahshan": 586, "wanas": 580}.get(key, 580) * k
    return img


@lru_cache(None)
def cat_sprite(blink=0.0, scale=2.2):
    return layer(560, 560, lambda c: (c.at(280, 520, scale), kahraman(c, blink=blink)))


# ---- static plates ---------------------------------------------------------
MAP = Image.open(WORLD / "gps_map.png").convert("RGBA")
ALLEY = Image.open(WORLD / "alley_night.png").convert("RGBA").resize((int(W * 1.22), int(H * 1.22)), Image.LANCZOS)
LOGO_IMG = Image.open(LOGO).convert("RGBA")


@lru_cache(None)
def stage_bg():
    def draw(c):
        c.rect(0, 0, W, H, NIGHT["sky"])
        c.arch(W / 2, H, 470, NIGHT["sky2"], top=330)
        c.circle(900, 190, 60, NIGHT["moon"]); c.circle(926, 172, 56, NIGHT["sky"])
        for i, (x, y) in enumerate(((120, 160), (260, 300), (760, 120), (980, 420), (90, 520), (640, 250))):
            c.circle(x, y, 3 + i % 2, NIGHT["star"])
        c.rect(0, 1560, W, H, (24, 20, 48))
    return layer(W, H, draw)


@lru_cache(None)
def teaser_bg():
    def draw(c):
        c.rect(0, 0, W, H, (14, 11, 28))
        c.circle(540, 900, 520, (255, 214, 102, 22))
        c.circle(540, 900, 300, (255, 214, 102, 30))
        # lantern above the table
        c.line([(540, 0), (540, 520)], (60, 50, 80), 4)
        c.rect(505, 520, 575, 620, (255, 170, 0), r=12); c.rect(522, 536, 558, 604, (255, 240, 190), r=8)
        # table
        c.rect(260, 1180, 820, 1210, (150, 100, 60), r=8)
        c.rect(520, 1210, 560, 1500, (120, 80, 50))
        c.rect(420, 1490, 660, 1510, (120, 80, 50), r=6)
        # three tea glasses
        for x in (380, 540, 700):
            c.rect(x - 34, 1080, x + 34, 1180, (245, 245, 250, 230), r=10)
            c.rect(x - 28, 1100, x + 28, 1176, (190, 90, 40), r=8)
        # the empty chair with the red cushion (first red of the series)
        c.rect(780, 1220, 960, 1250, (130, 84, 52), r=6)
        c.rect(930, 960, 960, 1250, (130, 84, 52), r=6)
        c.rect(790, 1196, 950, 1226, NIGHT["accent"], r=12)
        c.rect(790, 1250, 806, 1520, (110, 70, 44)); c.rect(934, 1250, 950, 1520, (110, 70, 44))
    return layer(W, H, draw)


def door_wipe(frame, p):
    """Brand transition: an arch of warm light grows from the centre."""
    if p <= 0 or p >= 1:
        return
    grow = ease(min(1, p * 1.6))
    fade = 1 - ease(max(0, (p - 0.55) / 0.45))
    hw = 40 + grow * 900
    top = H / 2 - hw * 1.3
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    col = LIGHT + (int(255 * fade),)
    d.pieslice([W / 2 - hw, top, W / 2 + hw, top + 2 * hw], 180, 360, fill=col)
    d.rectangle([W / 2 - hw, top + hw, W / 2 + hw, H], fill=col)
    frame.alpha_composite(ov)


def shot_map(t):
    p = ease(t / 3.0)
    z = 1 + 1.1 * p
    cx, cy = 540 + (870 - 540) * p, 960 + (720 - 960) * p
    cw, ch = W / z, H / z
    x0 = min(max(0, cx - cw / 2), W - cw); y0 = min(max(0, cy - ch / 2), H - ch)
    fr = MAP.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((W, H), Image.BILINEAR)
    fr.alpha_composite(Image.new("RGBA", (W, H), (20, 16, 40, int(90 * p))))
    a = ease((t - 0.3) / 0.6)
    panel = layer(W, 300, lambda c: c.rect(60, 40, W - 60, 260, (20, 16, 40, 225), r=40))
    paste(fr, panel, W / 2, 1650, a)
    paste(fr, text_layer("في مكان… مش موجود على أي خريطة", 50, "Cairo", (255, 240, 190), False), W / 2, 1650, a)
    return fr


def shot_alley(t):
    d = 5.5
    p = ease(t / d)
    y = (ALLEY.height - H) * p
    x = (ALLEY.width - W) / 2
    fr = ALLEY.crop((int(x), int(y), int(x) + W, int(y) + H))
    a = ease((t - 0.8) / 0.6) * (1 - ease((t - 3.4) / 0.4))
    paste(fr, text_layer("فيه حارة…", 90), W / 2, 420, a)
    b = ease((t - 3.6) / 0.5)
    if b > 0:
        fr.alpha_composite(Image.new("RGBA", (W, H), (20, 16, 40, int(120 * b))))
        paste(fr, text_layer("حارة ٨ بِت", 170, h=300), W / 2, 820, b, scale=0.9 + 0.1 * ease_back((t - 3.6) / 0.6))
        paste(fr, text_layer("حكاياتها أكبر منها", 56, "Cairo", (255, 240, 190), False), W / 2, 1010, ease((t - 4.2) / 0.5))
    return fr


def shot_cast(t, i):
    key, expr2, tag = CAST_ORDER[i]
    fr = stage_bg().copy()
    slide = ease_back(t / 0.55)
    side = 1 if i % 2 == 0 else -1
    x = W / 2 + side * (1 - slide) * 900
    blink = 1.0 if (1.25 < t < 1.36) else 0.0
    expr = expr2 if t > 1.6 else "neutral"
    sp = sprite(key, expr, blink)
    bob = math.sin(t * 2.4) * 6
    feet = sp.info["feet"]
    paste(fr, sp, x, 1590 - feet + sp.height / 2 + bob)
    paste(fr, text_layer(f"{'١٢٣٤٥'[i]} من ٥", 40, "Cairo", NIGHT["star"], False), W / 2, 250, ease((t - 0.2) / 0.4))
    paste(fr, text_layer(CAST[key]["name"], 130, h=260), W / 2, 1670, ease((t - 0.35) / 0.4),
          scale=0.85 + 0.15 * ease_back((t - 0.35) / 0.5))
    paste(fr, text_layer(tag, 46, "Cairo", (255, 240, 190), False), W / 2, 1810, ease((t - 0.7) / 0.4))
    return fr


def shot_cat(t):
    fr = stage_bg().copy()
    blink = 1.0 if (1.2 < t < 1.32) else 0.0
    s = ease_back(t / 0.6)
    paste(fr, cat_sprite(blink), W / 2, 980, 1.0, scale=max(0.05, s))
    paste(fr, text_layer("وكهرمان…", 120, h=240), W / 2, 1500, ease((t - 0.3) / 0.4))
    paste(fr, text_layer("دايماً قاعدة جنب اللي زعلان", 48, "Cairo", (255, 240, 190), False), W / 2, 1660, ease((t - 0.8) / 0.4))
    paste(fr, text_layer("دوّر عليها في كل حلقة", 40, "Cairo", NIGHT["star"], False), W / 2, 1760, ease((t - 1.3) / 0.4))
    return fr


def shot_teaser(t):
    fr = teaser_bg().copy()
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for j, x in enumerate((380, 540, 700)):           # steam rising (the third glass cools first)
        if j == 2 and t > 2.0:
            continue
        for k in range(3):
            y = 1060 - ((t * 60 + k * 40) % 120)
            d.line([(x - 8 + math.sin(t * 3 + k) * 10, y), (x + math.sin(t * 3 + k + 1) * 10, y - 30)],
                   fill=(255, 255, 255, 90), width=5)
    fr.alpha_composite(ov)
    paste(fr, text_layer("الحلقة ١", 64, "Cairo", NIGHT["star"], False), W / 2, 260, ease(t / 0.4))
    paste(fr, text_layer("الكوباية التالتة", 130, h=260), W / 2, 400, ease((t - 0.3) / 0.5),
          scale=0.9 + 0.1 * ease_back((t - 0.3) / 0.6))
    paste(fr, text_layer("كل ليلة… شاي لحد مش موجود", 46, "Cairo", (255, 240, 190), False), W / 2, 1700, ease((t - 1.0) / 0.5))
    return fr


def shot_logo(t):
    fr = Image.new("RGBA", (W, H), NIGHT["sky"] + (255,))
    s = 0.6 + 0.4 * ease_back(t / 0.8)
    paste(fr, LOGO_IMG, W / 2, 860, ease(t / 0.4), scale=s)
    paste(fr, text_layer("حكاية جديدة كل يومين", 56, "Cairo", (255, 240, 190), False), W / 2, 1520, ease((t - 0.8) / 0.4))
    paste(fr, text_layer("تابعنا… الحلقة الأولى قريب", 44, "Cairo", NIGHT["star"], False), W / 2, 1620, ease((t - 1.2) / 0.4))
    return fr


def frame_at(t):
    if t < T_ALLEY:
        fr = shot_map(t)
    elif t < T_CAST:
        fr = shot_alley(t - T_ALLEY)
    elif t < T_CAT:
        i = min(4, int((t - T_CAST) // CD))
        fr = shot_cast(t - T_CAST - i * CD, i)
    elif t < T_EP:
        fr = shot_cat(t - T_CAT)
    elif t < T_LOGO:
        fr = shot_teaser(t - T_EP)
    else:
        fr = shot_logo(t - T_LOGO)
    for c in CUTS + [T_LOGO]:
        if c - 0.35 <= t < c + 0.35:
            door_wipe(fr, (t - (c - 0.35)) / 0.7)
    return fr


def render(preview_times=None):
    if preview_times:
        for tt in preview_times:
            frame_at(tt).convert("RGB").save(OUT / f"preview_{tt:05.2f}.png")
        return
    wav = music.score(DUR, cuts=tuple(CUTS), logo_at=T_LOGO + 0.15, out_path=OUT / "trailer_music.wav",
                      blips=tuple(T_CAST + i * CD + 0.1 for i in range(5)),
                      sections={"intro_end": T_ALLEY, "groove_end": T_CAT, "teaser_start": T_EP})
    out = OUT / "trailer_30s.mp4"
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-", "-i", str(wav), "-c:v", "libx264", "-preset", "medium", "-crf", "18",
           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-af", "loudnorm=I=-14:TP=-1.5",
           "-shortest", "-movflags", "+faststart", str(out)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in range(int(DUR * FPS)):
        proc.stdin.write(frame_at(f / FPS).convert("RGB").tobytes())
    proc.stdin.close()
    proc.wait()
    return out


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "preview":
        render([1.5, 4.0, 8.0, 10.5, 16.5, 22.3, 25.5, 28.5])
    else:
        print(render())
