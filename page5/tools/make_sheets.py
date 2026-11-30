"""Builds the character sheet for Youssef and the brand identity board.
Run: python3 page5/tools/make_sheets.py
"""
from style import Canvas, NIGHT, DAY, ROOT
from characters import youssef_head, youssef_body, kahraman

OUT = ROOT / "assets/sheets"
OUT.mkdir(parents=True, exist_ok=True)


def youssef_sheet():
    c = Canvas(1920, 1080, NIGHT["sky"])
    # big arch behind the full body (the logo shape)
    c.arch(330, 1040, 230, NIGHT["sky2"], top=170)
    c.at(330, 390, 1.0)
    youssef_body(c)
    c.text(330, 95, "يوسف", size=86, fill=NIGHT["text"], shadow=NIGHT["accent"])

    exprs = [("neutral", "عادي"), ("smile", "بيضحك"), ("sad", "زعلان"),
             ("shock", "مصدوم"), ("angry", "متعصب"), ("cry", "بيعيط")]
    for i, (e, label) in enumerate(exprs):
        col, row = i % 3, i // 3
        x, y = 800 + col * 390, 300 + row * 470
        c.at(0, 0, 1)
        c.d.rounded_rectangle([(x - 170) * 4, (y - 230) * 4, (x + 170) * 4, (y + 210) * 4],
                              radius=40 * 4, fill=NIGHT["sky2"])
        c.at(x, y + 10, 1.0)
        youssef_head(c, e)
        c.text(x, y + 175, label, size=44, fill=NIGHT["text"])
    c.at(1830, 1040, 0.55)
    kahraman(c)
    return c.save(OUT / "youssef_character_sheet.png")


def identity_board():
    W, H = 1080, 1920
    c = Canvas(W, H, NIGHT["sky"])
    c.text(540, 110, "هوية حارة ٨ بِت", size=84, fill=NIGHT["text"], shadow=NIGHT["accent"])

    # 1) night vs day: the same arch scene in both palettes
    for i, (pal, name) in enumerate(((NIGHT, "ليل"), (DAY, "نهار"))):
        x0 = 60 + i * 500
        card = pal["sky2"] if pal is NIGHT else pal["sky"]
        c.d.rounded_rectangle([x0 * 4, 200 * 4, (x0 + 460) * 4, 760 * 4], radius=40 * 4, fill=card)
        # sky body: crescent at night, sun by day
        if pal is NIGHT:
            c.at(0, 0); c.circle(x0 + 370, 290, 40, pal["moon"]); c.circle(x0 + 386, 278, 38, card)
        else:
            c.at(0, 0); c.circle(x0 + 370, 290, 44, pal["moon"])
        c.arch(x0 + 230, 680, 120, pal["brick"], top=360)
        c.arch(x0 + 230, 680, 88, pal["sky2"] if pal is DAY else (20, 16, 40), top=395)
        c.at(0, 0)
        c.rect(x0 + 185, 520, x0 + 275, 680, pal["door"])
        c.poly([(x0 + 228, 520), (x0 + 275, 520), (x0 + 275, 680), (x0 + 228, 680)], pal["light"])
        c.circle(x0 + 200, 600, 7, pal["accent"])
        c.rect(x0 + 90, 680, x0 + 370, 705, pal["brick_d"], r=8)
        c.text(x0 + 230, 735, name, size=40, fill=pal["text"])

    # 2) palette swatches
    c.text(540, 830, "الألوان", size=56, fill=NIGHT["text"])
    sw = [("sky", NIGHT), ("sky2", NIGHT), ("brick", NIGHT), ("light", NIGHT), ("amber", NIGHT), ("accent", NIGHT),
          ("sky", DAY), ("sky2", DAY), ("brick", DAY), ("door", DAY), ("moon", DAY), ("text", DAY)]
    for i, (k, pal) in enumerate(sw):
        col, row = i % 6, i // 6
        x, y = 115 + col * 170, 920 + row * 150
        c.at(0, 0); c.rect(x - 69, y - 59, x + 69, y + 59, (90, 80, 130), r=28)
        c.rect(x - 65, y - 55, x + 65, y + 55, pal[k], r=26)

    # 3) motifs: arch, crescent/sun, lantern, light beam, cat, rounded corners
    c.text(540, 1260, "الأشكال المتكررة", size=56, fill=NIGHT["text"])
    y = 1420
    c.arch(140, y + 70, 60, NIGHT["brick"], top=y - 80)
    c.at(0, 0); c.circle(330, y, 52, NIGHT["moon"]); c.circle(350, y - 14, 48, NIGHT["sky"])
    c.at(0, 0)
    c.rect(505, y - 60, 555, y + 10, NIGHT["amber"], r=10); c.rect(517, y - 46, 543, y - 4, NIGHT["light2"], r=6)
    c.poly([(505, y - 60), (555, y - 60), (530, y - 85)], NIGHT["brick_d"]); c.poly([(505, y + 10), (555, y + 10), (530, y + 34)], NIGHT["brick_d"])
    c.poly([(680, y - 80), (720, y - 80), (790, y + 70), (650, y + 70)], (255, 214, 102, 200))
    c.at(930, y + 75, 0.85); kahraman(c)
    for i, lab in enumerate(("القوس", "الهلال / الشمس", "الفانوس", "شعاع النور", "كهرمان")):
        c.text([140, 330, 530, 720, 930][i], y + 130, lab, size=34, fill=NIGHT["star"])

    # 4) rules
    rules = ["كل مشهد جوه «قوس» أو بيبدأ منه",
             "مفيش خطوط أوت لاين: أشكال فلات وضل واحد",
             "الأحمر = التويست بس",
             "الانتقال بين المشاهد = باب بيتفتح بالنور"]
    for i, r in enumerate(rules):
        c.text(540, 1640 + i * 64, "• " + r, fnt_name="Cairo", size=36, fill=NIGHT["light2"])
    return c.save(OUT / "brand_identity_board.png")


if __name__ == "__main__":
    print(youssef_sheet())
    print(identity_board())
