#!/usr/bin/env python3
"""Mechanical checks for Egyptian Arabic hooks. One hook per line on stdin.

Catches only what a script can catch; the editorial questions are in gate.md.
Exit code: 0 when nothing must be fixed, 1 when something must, 2 on no input.

Adapted from Hook Lab, (c) 2026 Brody Glanville, MIT (LICENSE-hook-lab.txt).
"""

import argparse
import re
import sys
import unicodedata

AIM_WORDS = 12
MAX_WORDS = 16
FIX, REVIEW = "صلّح", "راجع"

WARM_UPS = [
    "اهلا", "السلام عليكم", "سلام عليكم", "ازيكم", "ازيك", "مرحبا", "هاي",
    "صباح الخير", "مساء الخير", "يا جماعه", "يا شباب", "يا اصدقاء",
    "النهارده هنتكلم", "النهارده هنعرف", "النهارده هنشوف", "النهارده معانا",
    "في الفيديو ده", "في فيديو النهارده", "في حلقه النهارده", "في الحلقه دي",
    "تعالوا نتكلم", "تعالوا نعرف", "خلينا نتكلم", "حابب اكلمكم", "عايز اكلمكم",
]
CLICHES = [
    "لن تصدق", "مش هتصدق", "مش هتصدقوا", "هل تعلم", "هل كنت تعلم", "اكتشف معنا",
    "اكتشف معانا", "رحله شيقه", "رحله ممتعه", "انطلق معنا", "في عالم مليء",
    "في عصرنا الحالي", "في ظل التطور", "نقله نوعيه", "بلا حدود", "اطلق العنان",
    "هيغير حياتك", "هتغير حياتك", "سيغير حياتك", "محدش بيتكلم عنه", "السر الخطير",
    "سر خطير", "هيكسر الدنيا", "صدمه للجميع", "استعد للمفاجاه", "شاهد قبل الحذف",
]
FORMAL = {
    "لماذا": "ليه", "ماذا": "إيه", "الان": "دلوقتي", "ليس": "مش", "ليست": "مش",
    "سوف": "هـ", "الذي": "اللي", "التي": "اللي", "الذين": "اللي", "هذا": "ده",
    "هذه": "دي", "نحن": "إحنا", "يريد": "عايز", "تريد": "عايز", "اريد": "عايز",
    "كيف": "إزاي", "لن": "مش هـ", "ايضا": "كمان", "عندما": "لما",
}
OTHER_DIALECTS = {"شو", "وش", "هلا", "هلق", "ليش", "شلون", "كتير", "بدي", "بدك", "هيك", "زين", "ابغي"}
SUPERLATIVES = {"اول", "اكبر", "اصغر", "اطول", "اقدم", "اخطر", "اغني", "اسرع", "الوحيد", "الوحيده", "عمر"}
NUMBER_WORDS = {
    "مليون", "مليونين", "ملايين", "مليار", "مليارات", "الف", "الفين", "الاف", "ميه", "ميتين",
    "عشره", "عشرين", "تلاتين", "اربعين", "خمسين", "ستين", "سبعين", "تمانين", "تسعين",
}


def normalize(text):
    """Fold diacritics and spelling variants so أهلًا and اهلا compare equal."""
    text = unicodedata.normalize("NFKD", text)
    text = "".join(c for c in text if not unicodedata.combining(c) and c != "\u0640")
    text = text.translate(str.maketrans("ىةٱ٫", "يها."))
    # Keep decimals, drop thousands separators.
    text = re.sub(r"(?<=\d)[,٬](?=\d{3}(?!\d))", "", text)
    return "".join(str(unicodedata.digit(c)) if c.isdigit() else c for c in text).lower()


def words(text):
    return re.findall(r"\d+(?:\.\d+)?|[^\W\d_]+", normalize(text))


def bare(word):
    """Drop a leading و ("and") from longer words."""
    return word[1:] if len(word) > 3 and word.startswith("و") else word


def claims(text):
    found = set()
    for w in words(text):
        if w[0].isdigit():
            found.add(w)
        else:
            found |= {v for v in (w, bare(w)) if v in NUMBER_WORDS}
    return found


def check(line, proof=""):
    issues = []
    ws = words(line)
    joined = " " + " ".join(ws) + " "
    vocab = set(ws) | {bare(w) for w in ws}

    if len(ws) < 2:
        issues.append((FIX, "قصير جدًا أو فاضي."))
    if len(ws) > MAX_WORDS:
        issues.append((FIX, f"{len(ws)} كلمة. الحد {MAX_WORDS} والأحسن {AIM_WORDS} أو أقل."))
    elif len(ws) > AIM_WORDS:
        issues.append((REVIEW, f"{len(ws)} كلمة. قوله بصوت عالي: بيتقال في نفس واحد؟"))

    warm = next((w for w in WARM_UPS if joined.startswith(f" {w} ")), None)
    if warm:
        issues.append((FIX, f"مقدمة تسخين ({warm}). ابدأ من قلب الموضوع."))
    hits = [c for c in CLICHES if f" {c} " in joined]
    if hits:
        issues.append((FIX, "كليشيه: " + "، ".join(hits) + "."))
    formal = [f"{w} (قول: {FORMAL[w]})" for w in FORMAL if w in vocab]
    if formal:
        issues.append((FIX, "فصحى: " + "، ".join(formal) + "."))
    foreign = sorted(OTHER_DIALECTS & vocab)
    if foreign:
        issues.append((REVIEW, "ممكن تكون لهجة تانية: " + "، ".join(foreign) + "."))

    if "!" in line or "\uff01" in line:
        issues.append((FIX, "علامة تعجب. خلي الكلام هو اللي يشد."))
    if re.search(r"[\u2012-\u2015]|\s-\s", line):
        issues.append((FIX, "فيه شَرطة. اقسم الجملة أو استخدم فاصلة."))
    if any(unicodedata.category(c) == "So" for c in line):
        issues.append((FIX, "فيه إيموجي أو رمز. الهوك بيتقال بالصوت."))
    if len(re.findall(r"[؟?]+", line)) > 1:
        issues.append((FIX, "أكتر من سؤال. اختار واحد."))
    if len([s for s in re.split(r"(?:(?<!\d)\.|\.(?!\d)|[؟?!\u2026])+", line) if s.strip()]) > 2:
        issues.append((FIX, "أكتر من جملتين. الهوك فكرة واحدة."))

    numbers = claims(line)
    missing = sorted(numbers - claims(proof))
    if missing and proof:
        issues.append((FIX, "مش موجود في الدليل: " + "، ".join(missing) + "."))
    elif missing:
        issues.append((REVIEW, "رقم محتاج مصدر: " + "، ".join(missing) + "."))
    big = sorted(SUPERLATIVES & vocab)
    if big:
        issues.append((REVIEW, "لو ده ادعاء، محتاج مصدر: " + "، ".join(big) + "."))
    return issues


def main():
    parser = argparse.ArgumentParser(description="Check Egyptian Arabic hooks, one per line on stdin.")
    parser.add_argument("--proof", default="", help="source note that must contain every number in the hooks")
    args = parser.parse_args()
    sys.stdin.reconfigure(encoding="utf-8")
    sys.stdout.reconfigure(encoding="utf-8")

    hooks = [line.strip() for line in sys.stdin if line.strip()]
    if not hooks:
        print("مفيش هوك. اكتب سطر لكل هوك.", file=sys.stderr)
        return 2
    blocked = False
    for number, hook in enumerate(hooks, 1):
        issues = check(hook, args.proof)
        blocked |= any(state == FIX for state, _ in issues)
        print(f"{number}. {hook}  [{len(words(hook))} كلمة]")
        for state, note in issues or [("تمام", "الفحص الآلي نضيف. كمّل على gate.md.")]:
            print(f"   {state}: {note}")
    return int(blocked)


if __name__ == "__main__":
    sys.exit(main())
