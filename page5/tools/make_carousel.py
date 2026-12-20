"""Instagram carousel «اتعرّف على أهل الحارة» (1080x1350, one PNG per slide).
Run: python3 page5/tools/make_carousel.py
Red stays out on purpose: on this page red belongs to the twist object only.
"""
from PIL import Image
from style import Canvas, NIGHT, ROOT
from characters import CAST, kahraman

OUT = ROOT / "out/carousel_cast"
OUT.mkdir(parents=True, exist_ok=True)
W, H = 1080, 1350
SHADOW = NIGHT["brick_d"]
FEET = {"nawara": 423}  # local y of the feet in each drawing (564 unless listed)
from style import font, S

# key, signature colour, role line, their own line (split in two), teaser
PEOPLE = [
    ("youssef", (255, 214, 102), "البطل • بيشوف اللي محدش واخد باله منه",
     ["هي الدنيا كده...", "ولا إحنا اللي مش واخدين بالنا؟"], "شايل جواب من أبوه ماتفتحش من سنين"),
    ("dahshan", (196, 140, 92), "صاحب قهوة اللي هييجي • كفيف وشايف كل حاجة",
     ["العين بتشوف الوش...", "والودن بتشوف القلب."], "ماكانش كفيف طول عمره"),
    ("nawara", (255, 176, 20), "بنت الإشارة • ١٠ سنين • أذكى واحدة في الحارة",
     ["المناديل بخمسة...", "والنصيحة ببلاش، بس محدش بياخدها."], "آخر صفحة في دفتر نوّارة"),
    ("barai", (170, 120, 230), "صاحب عمارة البركة • سنّة دهب ومسبحة بيعدّ بيها الفلوس",
     ["الإيجار مش بيستنى...", "وأنا كمان مش بستنى."], "ورا الطمع ده حاجة محدش يعرفها"),
    ("wanas", (64, 214, 200), "صيدلانية بكرة أحسن • روشتة فيها كلمة تطبطب",
     ["الدوا ده للصداع...", "والكلام ده للي ورا الصداع."], "مين بيكتب الجوابات اللي من غير إمضا؟"),
]


def frame(c, col):
    c.rect(24, 24, W - 24, H - 24, None, r=46, outline=col + (255,), width=4)


def footer(c, n):
    # Latin handle drawn left-to-right, or the @ jumps to the end
    c.d.text((W / 2 * S, (H - 62) * S), f"@hara.8bit   {n}/8", font=font("Cairo", 26 * S),
             fill=NIGHT["star"], anchor="mm", direction="ltr")


def person_slide(i, key, col, role, quote, secret):
    ch = CAST[key]
    c = Canvas(W, H, NIGHT["sky"])
    frame(c, col)
    c.text(W / 2, 120, ch["name"], size=104, fill=col, shadow=SHADOW)
    c.arch(W / 2, 860, 270, NIGHT["sky2"], top=200)
    k = 0.78 * ch["scale"]
    c.at(W / 2, 828 - FEET.get(key, 564) * k, k)                          # every character stands on the floor
    ch["body"](c)
    c.at(0, 0, 1)
    c.rect(60, 830, W - 60, 862, NIGHT["sky"])               # clean floor line under the arch
    c.text(W / 2, 905, role, fnt_name="Cairo", size=31, fill=NIGHT["light2"])
    c.rect(90, 960, W - 90, 1130, NIGHT["sky2"], r=34)
    c.text(W / 2, 1012, quote[0], size=46, fill=col)
    c.text(W / 2, 1078, quote[1], size=46, fill=col)
    c.text(W / 2, 1180, ("سرّها: " if key in ("nawara", "wanas") else "سرّه: ") + secret,
           fnt_name="Cairo", size=29, fill=NIGHT["star"])
    footer(c, i)
    return c.save(OUT / f"{i:02d}_{key}.png")


def kahraman_slide(i):
    col = (255, 176, 20)
    c = Canvas(W, H, NIGHT["sky"])
    frame(c, col)
    c.text(W / 2, 120, "كهرمان", size=104, fill=col, shadow=SHADOW)
    c.arch(W / 2, 860, 270, NIGHT["sky2"], top=200)
    c.at(W / 2, 820, 2.9); kahraman(c)
    c.at(0, 0, 1)
    c.text(W / 2, 905, "قطة الحارة • مابتتكلمش خالص", fnt_name="Cairo", size=31, fill=NIGHT["light2"])
    c.rect(90, 960, W - 90, 1130, NIGHT["sky2"], r=34)
    c.text(W / 2, 1012, "دايماً بتقعد جنب أزعل واحد...", size=46, fill=col)
    c.text(W / 2, 1078, "ركّز معاها، هتعرف البطل قبل التويست.", size=46, fill=col)
    c.text(W / 2, 1180, "مستخبية في كل حلقة في مكان... كهرمان كانت فين؟",
           fnt_name="Cairo", size=29, fill=NIGHT["star"])
    footer(c, i)
    return c.save(OUT / f"{i:02d}_kahraman.png")


def cover():
    c = Canvas(W, H, NIGHT["sky"])
    frame(c, NIGHT["text"])
    c.text(W / 2, 150, "اتعرّف على", size=70, fill=NIGHT["light2"])
    c.text(W / 2, 255, "أهل حارة ٨ بِت", size=112, fill=NIGHT["text"], shadow=SHADOW)
    c.arch(W / 2, 1110, 470, NIGHT["sky2"], top=360)
    order = [("barai", 180), ("wanas", 380), ("youssef", 560), ("dahshan", 740), ("nawara", 915)]
    for key, x in order:
        ch = CAST[key]
        k = 0.52 * ch["scale"]
        c.at(x, 1078 - FEET.get(key, 564) * k, k)
        ch["body"](c)
    c.at(0, 0, 1)
    c.rect(60, 1080, W - 60, 1112, NIGHT["sky"])
    c.at(650, 1075, 0.75); kahraman(c)          # next to Youssef, the saddest one in episode 1
    c.at(0, 0, 1)
    c.text(W / 2, 1165, "كل واحد فيهم شايل سرّ... وكل سرّ ليه حلقة", fnt_name="Cairo", size=33,
           fill=NIGHT["light2"])
    c.text(W / 2 + 40, 1245, "اسحب", size=54, fill=NIGHT["text"])
    c.poly([(W / 2 - 55, 1230), (W / 2 - 55, 1260), (W / 2 - 105, 1245)], NIGHT["text"])
    c.rect(W / 2 - 65, 1239, W / 2 - 25, 1251, NIGHT["text"])
    return c.save(OUT / "01_cover.png")


def closing(i):
    teal = (64, 214, 200)
    c = Canvas(W, H, NIGHT["sky"])
    frame(c, teal)
    c.text(W / 2, 150, "وفيه عين بتراقب الحارة كلها", size=74, fill=teal, shadow=SHADOW)
    c.circle(W / 2, 560, 300, NIGHT["sky2"])
    eye = Image.open(ROOT / "assets/logo/creator_eye_source.png").convert("RGBA")
    eye = eye.resize((1840, 1840), Image.LANCZOS)            # 460 px at the 4x supersample
    c.img.alpha_composite(eye, (int((W / 2 - 230) * 4), int((560 - 230) * 4)))
    c.text(W / 2, 935, "مستخبية في كل حلقة... هتلاقيها؟", size=56, fill=NIGHT["light2"])
    c.rect(90, 1010, W - 90, 1190, NIGHT["sky2"], r=34)
    c.text(W / 2, 1065, "أول حكاية: الكوباية التالتة", size=50, fill=NIGHT["text"])
    c.text(W / 2, 1140, "تابع عشان ماتفوتكش ولا حكاية", fnt_name="Cairo", size=32, fill=NIGHT["light2"])
    footer(c, i)
    return c.save(OUT / f"{i:02d}_follow.png")


if __name__ == "__main__":
    print(cover())
    for n, p in enumerate(PEOPLE, start=2):
        print(person_slide(n, *p))
    print(kahraman_slide(7))
    print(closing(8))
