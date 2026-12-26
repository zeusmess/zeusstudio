# دعوة زفاف محمد وخلود

صفحة ثابتة من غير build. بتتنشر مع الموقع على `/zeusstudio/wedding/`.

| الملف | وظيفته |
| --- | --- |
| `index.html`، `style.css`، `app.js` | الدعوة |
| `replies.html` | صفحة الردود والتهاني، بتفتح للمسموح لهم بس |
| `assets/` | الخطوط والميوزك ومشهد النيل وصورة واتساب |
| `tools/` | سكريبتات عمل الميوزك والمشهد ونسخة المعاينة |

## تشغيل حفظ الردود

الردود بتتحفظ في مشروع Firebase `starbucks-career` تحت `wedding/`، ومحتاجة القواعد الجديدة:

1. افتح Firebase Console ← مشروع `starbucks-career` ← Realtime Database ← Rules.
2. انسخ القواعد الحالية عندك كنسخة احتياطية.
3. الصق محتوى `career/database.rules.json` كامل واضغط Publish.

## مين يشوف الردود

مسؤول اللعبة (`career/admins`) يقدر يشوفها على طول. لإضافة حد تاني:

1. الشخص يفتح `replies.html` ويدخل بحساب جوجل، وهيظهر له كود.
2. من Realtime Database ← Data ضيف `wedding/admins/<الكود>` بقيمة `true` (boolean).

ده بيفتح له ردود الفرح بس، من غير أي صلاحية في اللعبة.

## لو المعاد اتغير

غيّره في `index.html` (الوصف، التاريخ، الساعة، لينك تقويم جوجل)، و`app.js` (`START` و`END`)، و`assets/wedding.ics`، وصورة `assets/share.jpg`.
