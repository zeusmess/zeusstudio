"""Three Instagram stories per episode (1080x1920):
  a_teaser   : a couple of hours before the reel, "الليلة ..."
  b_out      : just after the reel goes live, "نزلت دلوقتي"
  c_question : next day, the red-detail and Kahraman questions
Run: python3 page5/tools/make_stories.py
"""
from PIL import Image, ImageFilter, ImageEnhance
from style import Canvas, NIGHT, ROOT, S, font
from characters import kahraman

OUT = ROOT / "out/stories"
OUT.mkdir(parents=True, exist_ok=True)
W, H = 1080, 1920
SHADOW = NIGHT["brick_d"]

EPISODES = [
    ("01", "الكوباية التالتة", "الليلة ٩ بالليل",
     ["كوباية شاي بتبرد كل ليلة...", "قدام كرسي فاضي. مستنية مين؟"]),
    ("02", "نعي برعي", "الليلة ٩ بالليل",
     ["برعي علّق نعي لنفسه...", "وهو لسه عايش!"]),
    ("03", "دفتر نوّارة", "النهاردة ٢ الضهر",
     ["كل يوم بتشتري منها مناديل...", "عمرك سألتها اسمها إيه؟"]),
    ("04", "مكوجي الكرامة", "الليلة ٩ بالليل",
     ["٩ مرات نأسف لإبلاغكم...", "والمرة العاشرة؟"]),
]


def backdrop(n, dim=0.35, blur=18):
    """The episode cover, blurred and darkened, as a story background."""
    img = Image.open(ROOT / f"out/ep{n}_cover.png").convert("RGB")
    img = img.filter(ImageFilter.GaussianBlur(blur))
    img = ImageEnhance.Brightness(img).enhance(dim)
    c = Canvas(W, H, NIGHT["sky"])
    c.img.paste(img.resize((W * S, H * S), Image.LANCZOS).convert("RGBA"), (0, 0))
    return c


def paste_cover(c, n, cx, cy, w):
    img = Image.open(ROOT / f"out/ep{n}_cover.png").convert("RGBA")
    h = int(w * img.height / img.width)
    img = img.resize((w * S, h * S), Image.LANCZOS)
    c.rect(cx - w / 2 - 10, cy - h / 2 - 10, cx + w / 2 + 10, cy + h / 2 + 10, NIGHT["text"], r=30)
    mask = Image.new("L", img.size, 0)
    from PIL import ImageDraw
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, img.width, img.height], radius=24 * S, fill=255)
    c.img.paste(img, (int((cx - w / 2) * S), int((cy - h / 2) * S)), mask)
    return h


def handle(c, y):
    c.d.text((W / 2 * S, y * S), "@7ara8bit", font=font("Cairo", 34 * S), fill=NIGHT["star"],
             anchor="mm", direction="ltr")


def teaser(n, title, when, hook):
    c = backdrop(n)
    c.text(W / 2, 330, f"الحكاية {n_ar(n)}", size=64, fill=NIGHT["light2"])
    c.text(W / 2, 450, title, size=120, fill=NIGHT["text"], shadow=SHADOW)
    c.rect(90, 760, W - 90, 1060, NIGHT["sky2"] + (230,), r=40)
    c.text(W / 2, 850, hook[0], size=60, fill=NIGHT["light2"])
    c.text(W / 2, 960, hook[1], size=60, fill=NIGHT["light2"])
    c.rect(250, 1240, W - 250, 1400, NIGHT["text"], r=80)
    c.text(W / 2, 1320, when, size=76, fill=NIGHT["sky"])
    c.at(W / 2, 1720, 1.3); kahraman(c)
    c.at(0, 0, 1)
    handle(c, 1800)
    return c.save(OUT / f"ep{n}_a_teaser.png")


def out_now(n, title):
    c = backdrop(n, dim=0.25)
    c.text(W / 2, 200, "نزلت دلوقتي", size=110, fill=NIGHT["text"], shadow=SHADOW)
    paste_cover(c, n, W / 2, 960, 620)
    c.text(W / 2, 1600, f"الحكاية {n_ar(n)}: {title}", size=62, fill=NIGHT["light2"])
    c.text(W / 2, 1700, "شوفها على البروفايل ... واستنى للآخر", fnt_name="Cairo", size=40,
           fill=NIGHT["light2"])
    handle(c, 1800)
    return c.save(OUT / f"ep{n}_b_out.png")


def question(n, title):
    c = backdrop(n, dim=0.22, blur=26)
    c.text(W / 2, 260, f"اتفرجت على {title}؟", size=80, fill=NIGHT["light2"])
    # question 1: the red detail (a small red square is the page's own symbol for it)
    c.rect(90, 420, W - 90, 860, NIGHT["sky2"] + (235,), r=44)
    c.rect(W / 2 - 34, 470, W / 2 + 34, 538, NIGHT["accent"], r=10)
    c.text(W / 2, 640, "لقيت التفصيلة الحمرا؟", size=82, fill=NIGHT["text"])
    c.text(W / 2, 770, "ردّ على الستوري بإجابتك", fnt_name="Cairo", size=40, fill=NIGHT["light2"])
    # question 2: Kahraman
    c.rect(90, 960, W - 90, 1500, NIGHT["sky2"] + (235,), r=44)
    c.at(W / 2, 1240, 1.25); kahraman(c)
    c.at(0, 0, 1)
    c.text(W / 2, 1330, "وكهرمان كانت فين؟", size=82, fill=NIGHT["text"])
    c.text(W / 2, 1430, "أول ٣ يلاقوها هنكتب أساميهم في الستوري", fnt_name="Cairo", size=36,
           fill=NIGHT["light2"])
    c.text(W / 2, 1640, "الحكاية الجاية بعد يومين", size=58, fill=NIGHT["star"])
    handle(c, 1800)
    return c.save(OUT / f"ep{n}_c_question.png")


def n_ar(n):
    return n.translate(str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩"))


if __name__ == "__main__":
    for n, title, when, hook in EPISODES:
        print(teaser(n, title, when, hook))
        print(out_now(n, title))
        print(question(n, title))
