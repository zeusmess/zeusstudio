"""Character sheets for the whole cast (same layout as Youssef's).
Run: python3 page5/tools/make_cast.py
"""
from style import Canvas, NIGHT, ROOT
from characters import CAST, EXPRS, EXPR_AR, kahraman

OUT = ROOT / "assets/sheets"
OUT.mkdir(parents=True, exist_ok=True)

TAGS = {
    "youssef": "البطل • نضارته علامته",
    "dahshan": "صاحب قهوة «اللي هييجي» • كفيف وشايف كل حاجة",
    "nawara": "بنت الإشارة • ١٠ سنين • دفتر نوّارة",
    "barai": "صاحب عمارة البركة • سنّة دهب",
    "wanas": "صيدلانية «بكرة أحسن» • جوابات من غير إمضا",
    "mamoun": "ابن برعي • ٧ سنين في الغربة",
    "shehata": "مكوجي الكرامة • مهندس دفعة ١٩٨٣",
}


def sheet(key):
    ch = CAST[key]
    c = Canvas(1920, 1080, NIGHT["sky"])
    c.arch(330, 1040, 230, NIGHT["sky2"], top=170)
    k = ch["scale"]
    c.at(330, 390 + (1 - k) * 420, k)
    ch["body"](c)
    c.text(330, 92, ch["name"], size=86, fill=NIGHT["text"], shadow=NIGHT["accent"])
    c.text(1180, 1040, TAGS[key], fnt_name="Cairo", size=30, fill=NIGHT["star"])
    for i, e in enumerate(EXPRS):
        col, row = i % 3, i // 3
        x, y = 800 + col * 390, 290 + row * 465
        c.at(0, 0, 1)
        c.rect(x - 170, y - 225, x + 170, y + 205, NIGHT["sky2"], r=40)
        c.at(x, y + 10, 0.95)
        ch["head"](c, e)
        c.at(0, 0, 1)
        c.text(x, y + 172, EXPR_AR[e], size=44, fill=NIGHT["text"])
    return c.save(OUT / f"{key}_character_sheet.png")


def kahraman_sheet():
    c = Canvas(1920, 1080, NIGHT["sky"])
    c.text(960, 90, "كهرمان", size=86, fill=NIGHT["text"], shadow=NIGHT["accent"])
    c.arch(560, 980, 260, NIGHT["sky2"], top=200)
    c.at(560, 930, 2.6); kahraman(c)
    c.at(0, 0, 1)
    c.rect(1060, 260, 1820, 980, (248, 222, 176), r=40)   # on a day background too
    c.at(1300, 900, 1.6); kahraman(c, rim=(255, 246, 214))
    c.at(1640, 900, 1.6); kahraman(c, blink=1.0, rim=(255, 246, 214))
    c.at(0, 0, 1)
    c.text(1440, 330, "بالنهار برضه واضحة", fnt_name="Cairo", size=34, fill=(60, 30, 40))
    c.text(560, 1030, "حواف منوّرة عشان تبان في الضلمة • عيون كهرماني بحدقة رفيعة",
           fnt_name="Cairo", size=28, fill=NIGHT["star"])
    return c.save(OUT / "kahraman_character_sheet.png")


def lineup():
    c = Canvas(1920, 1080, NIGHT["sky"])
    c.arch(960, 1080, 720, NIGHT["sky2"], top=120)
    c.text(960, 70, "سكان حارة ٨ بِت", size=70, fill=NIGHT["text"], shadow=NIGHT["accent"])
    order = [("barai", 290), ("youssef", 620), ("wanas", 940), ("dahshan", 1260), ("nawara", 1570)]
    for key, x in order:
        ch = CAST[key]
        k = 0.85 * ch["scale"]
        c.at(x, 430 + (1 - ch["scale"]) * 420 * 0.85, k)
        ch["body"](c)
        c.at(0, 0, 1)
        c.text(x, 1000, ch["name"], size=52, fill=NIGHT["text"])
    c.at(1760, 990, 0.9); kahraman(c)
    return c.save(OUT / "cast_lineup.png")


if __name__ == "__main__":
    for key in CAST:
        print(sheet(key))
    print(kahraman_sheet())
    print(lineup())
