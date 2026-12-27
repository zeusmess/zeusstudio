# إزاي تعمل الحلقات على Google Antigravity

Antigravity هو برنامج من جوجل، بتديله الطلب وهو يكتب الكود ويشغّله بنفسه.
الفولدر ده فيه **10 حلقات جاهزة** (من الحلقة 7 لـ 16) ونفس الأدوات اللي اتعملت بيها الحلقات اللي فاتت،
عشان كل حلقة تطلع **بنفس الشكل بالظبط**: نفس الكرة الأرضية، ونفس الكتابة والألوان والصوت، ونفس كارت "هتلاقينا برضه على" في الآخر.

---

## 1) أول مرة بس: التجهيز

1. نزّل **Antigravity** من: https://antigravity.google ونزّله على جهازك.
2. نزّل البرامج دي لو مش عندك:
   - **Node.js 18 أو أحدث**: https://nodejs.org
   - **Python 3.11** (لازم 3.11 بالظبط عشان Blender): https://www.python.org/downloads/release/python-3119/
   - **ffmpeg**: على الماك `brew install ffmpeg`، وعلى الويندوز استخدم **WSL** (Ubuntu) وفيه `sudo apt install ffmpeg`.
   - **Git**: https://git-scm.com
3. هات المشروع على جهازك. افتح Terminal واكتب:
   ```bash
   git clone https://github.com/zeusmess/zeusstudio.git
   cd zeusstudio
   git checkout claude/hopeful-allen-a9u6zt
   ```
4. افتح Antigravity، ومن **Open Folder** افتح فولدر `zeusstudio/geo-videos`.
5. في الـ Terminal بتاع Antigravity (تحت) اكتب:
   ```bash
   bash tools/setup.sh
   ```
6. **مفتاح ElevenLabs للصوت:** من موقع ElevenLabs ادخل Profile ← API Keys، واعمل مفتاح جديد.
   بعدها اعمل ملف اسمه `.env` جوه `geo-videos`، واكتب فيه سطر واحد:
   ```
   ELEVENLABS_API_KEY=المفتاح_بتاعك
   ```
   ⚠️ الملف ده متتبعتهوش لحد، ومتعملوش commit. هو موجود في `.gitignore`.

---

## 2) حلقة واحدة

**كود الـ 10 حلقات جاهز ومتجرّب.** لكل حلقة فيه 3 ملفات:
- `blender/<name>.py`: مشهد الـ 3D.
- `episodes/<slug>.json`: الكلام اللي بيظهر على الشاشة.
- `voice/scripts/<slug>.json`: جمل الفويس أوفر.

يعني فاضل الصوت والرندر بس.

**أسرع طريقة (من غير Agent):** اكتب الأمرين دول في الـ Terminal:
```bash
set -a; source .env; set +a
python3 voice/tts_elevenlabs.py planets-1
bash tools/make_episode.sh planets-1 planets
```
الفيديو النهائي هيطلع في `out/planets-1_final.mp4`.

| # | slug | اسم الـ blender |
|---|---|---|
| 7 | planets-1 | planets |
| 8 | people-1 | people |
| 9 | sky-1 | sky |
| 10 | sun-1 | sun |
| 11 | nile-2 | nile2 |
| 12 | sahara-1 | sahara |
| 13 | light-1 | light |
| 14 | mars-1 | mars |
| 15 | moon-1 | moon |
| 16 | pacific-1 | pacific |

**بـ Agent (Opus 5.5)، لو عايز يراجع ويظبط:**
```
اقرا AGENTS.md و antigravity/episodes/07-planets-1.md.
الكود جاهز. شغّل الصوت والرندر للحلقة planets-1،
وبعدين اعمل stills وراجعها: لو فيه كلام طالع برة الشاشة أو رقم غلط، صلّحه في episodes/planets-1.json بس.
متعدّلش أي ملف مشترك (lib.py, kit.py, geo3d.js, render.mjs, voice/script.json).
```

## 3) كذا حلقة في نفس الوقت

- في **Agent Manager** اعمل Agent جديد لكل حلقة، وابعت لكل واحد نفس الطلب بس برقم حلقة مختلف (07، 08، 09…).
- كل Agent بيشتغل على ملفات حلقته بس، فالحلقات **مش هتبوّظ بعض**.
- ⚠️ **الجهاز:** الرندر تقيل على البروسيسور، والحلقة الواحدة بتاخد حوالي ساعتين على لابتوب عادي.
  - **الأحسن:** خلي كل الـ Agents يكتبوا الكود ويجرّبوه في نفس الوقت (الخطوات 1 و2 و3، دي سريعة).
  - **وبعدين:** شغّل الرندر الكامل (الخطوة 4) **لحلقتين أو تلاتة بس في نفس الوقت**.
  - **لو عايز أسرع:** قلّل الجودة بـ `--samples 4`.

---

## 4) النشر

- الفيديو النهائي هيبقى في `out/<slug>_final.mp4`، وفي آخره كارت "هتلاقينا برضه على".
- الكابشن: في `AGENTS.md` فيه قالب لكل منصة، واللينكات بتاعة المنصتين التانيين جواه.
- لو عايزني أجدولهم على يوتيوب وتيك توك وإنستجرام، ارفع الفيديوهات على الـ repo أو ابعتهالي هنا، وأنا أكمّل.

## الحلقات

شوف القايمة في `antigravity/episodes/README.md`.
