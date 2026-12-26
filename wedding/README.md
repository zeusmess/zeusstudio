# دعوة زفاف محمد وخلود

منشورة على https://mohamed-kholoud.higgsfield.app (موقع Higgsfield، Cloudflare Worker وقاعدة بيانات D1).

| الملف | وظيفته |
| --- | --- |
| `index.html`، `style.css`، `app.js` | الدعوة |
| `couple.html` | صفحة العروسين على `/couple`: الرسايل والحضور |
| `server/wedding-api.ts` | حفظ الردود وقراءتها على `/api` |
| `server/migrations/` | جداول قاعدة البيانات |
| `assets/` | الخطوط والميوزك والرسومات وصورة واتساب |
| `tools/` | سكريبتات عمل الميوزك والرسومات ونسخة المعاينة |

الملفات بتتحط في مشروع الموقع كده: الصفحات و`_headers` و`assets/` في `app/public/`، و`wedding-api.ts` في `app/src/`، والـmigration في `app/migrations/`، و`src/server.ts` بينادي `weddingApi` قبل أي حاجة.

## لينك العروسين

`/couple#<المفتاح>`. المفتاح مش محفوظ هنا، والموجود في `wedding-api.ts` هو الـSHA-256 بتاعه بس. لتغييره: اعمل مفتاح جديد من 32 رقم hex وحط الـSHA-256 بتاعه في `COUPLE_KEY_HASH`.

## كلمات الألعاب النارية

في `app.js`، في السطر اللي اسمه `WORDS`.

## لو المعاد اتغير

غيّره في `index.html` (الوصف، التاريخ، الساعة، لينك تقويم جوجل)، و`app.js` (`START` و`END`)، و`assets/wedding.ics`، وصورة `assets/share.jpg`.
