// بيانات الفهرس. التحديث اليومي بيعدّل الملف ده بس.
// state: wait = مستنياك، work = شغالة، done = خلصت، empty = فاضية
const UPDATED = "الاتنين 28 ديسمبر، 9:50 بالليل";
const S = "https://claude.ai/code/session_";
const PAGES = [
{ id:"baqiyat", name:"باقيات", kind:"آيات وأحاديث وأدعية كل يوم", links:[
    ["تيك توك","https://www.tiktok.com/@.baqiyat"],["إنستجرام","https://www.instagram.com/baqiiyaat"]],
  sessions:[
  { n:4, art:"mushaf", title:"الجدولة اليومية", state:"wait", need:"اختار صوت فيديو الموشن بتاع 7 بالليل: مؤمن ولا راوي",
    text:"بوستات التلات 29 ديسمبر متجدولة 12:30 و5 و9 على تيك توك وإنستجرام، وبتجهّز يوم قدام كل يوم.",
    files:["instagram-content/out"], branch:"claude/instagram-post-scheduling-lh0001", url:S+"0156ot56NrkZbnjQPQb7k6Nh" },
  { n:5, art:"mosque", title:"نشر الجمعة والفحص اليومي", state:"done",
    text:"بتراجع كل يوم إن الريلز نزلت. فحص 28 ديسمبر: الـ 6 نزلوا من غير أخطاء، وريل «لا يدخل الجنة قاطع» اتعاد نشره ونزل. تنبيه صور الأدعية مقصود لأنك لغيت الستوريز.",
    files:[], branch:"ccr-9d2510fe-mdhr7y", url:S+"0156ot55VnTKPC9dEooAGiq6" },
  { n:1, art:"misbaha", title:"ريلز الأدعية موشن", state:"done",
    text:"66 ريل أدعية جاهزين. اتأكد من حقوق مقاطع الشيوخ قبل النشر.",
    files:["baqiyat-duas"], branch:"ccr-7fe2997f-uyh4ny", url:S+"0156ot54ERCXWttbmVjTXEzQ" },
  { n:2, art:"crescent", title:"النشر التلقائي على تيك توك", state:"done",
    text:"إعداد Buffer وجدولة فيديوهات تيك توك. كل اللي كان جاهز نزل.",
    files:[], branch:"", url:S+"0156ot52XBx8GnFY49wam34s" },
  { n:3, art:"lantern", title:"مشكلة جدول تيك توك وإنستجرام", state:"done",
    text:"سبب الوقفة: طابور Buffer كان فاضي، والباقة المجانية حدها 10 بوستات.",
    files:[], branch:"", url:S+"0156ot54S9e4wGX2hBA9ZEy5" }
  ]},
{ id:"hara", name:"حارة 8 بت", kind:"كل ليلة في الحارة فيها حكاية", links:[
    ["يوتيوب","https://www.youtube.com/@hara.8bit"],["تيك توك","https://www.tiktok.com/@hara.8bit"],["إنستجرام","https://www.instagram.com/hara.8bit"]],
  sessions:[
  { n:3, art:"dahshan", title:"إطلاق البيدج والحلقات الجديدة", state:"wait", need:"ارفع الحلقات 1 لـ 4 الكاملة على درايف، واعمل هايلايت «أهل الحارة»، وغيّر صورة البروفايل (لو لسه)",
    text:"الحلقة 5 «٧ دقايق» خلصت بأصوات مصرية، ومتجدولة على المنصات التلاتة الخميس 31 ديسمبر الساعة 9 بالليل.",
    files:["hara8bit-logo"], branch:"claude/eloquent-faraday-52bdux", url:S+"0156ot55g5L7PJ1jYodr5W7z" },
  { n:5, art:"cat", title:"الحلقات 6 لـ 10 (+ 5 حلقات Geo)", state:"wait", need:"وافق على جدولة حلقات 8 بت 6 لـ 10 على إنستجرام (3 و5 و7 و10 و12 يناير)",
    text:"شغالة دلوقتي على سلسلة «شقة ٦» وآخر حلقتين من مصر 3000 بالشكل الجديد. وفيها 10 حلقات لسه مش متجدولين. 8 بت: الدعوة، إيجار الشمس، أسبوع مع كهرمان، الرقم الغلط، جوابات من غير إمضا. Geo: الكواكب، الفضاء بيبدأ فين، الشمس، النيل، الصحراء الكبرى.",
    files:["final"], branch:"claude/practical-mccarthy-hqhtxs", url:S+"0156ot55XcLAB8E8H6NcF157" },
  { n:1, art:"youssef", title:"الرئيسية: الحلقات والتريلرات", state:"wait", need:"اختياري: سلسلة «شقة ٦» بتتبني في سيشن 5. لو عايزها هنا بدلها، قولّها",
    text:"الحلقة 3 «دفتر نوّارة» نزلت 27 ديسمبر على المنصات التلاتة. الحلقة 4 «مكوجي الكرامة» بقت ببداية جديدة، ومتجدولة التلات 29 ديسمبر 9 بالليل على المنصات التلاتة. فيها كمان الحلقات الأربعة الأولى، و3 تريلرات، وكاروسيل الشخصيات، و12 ستوري. سؤالها القديم عن Buffer واليوزر اتحل: الحساب بقى hara.8bit.",
    files:["ep01_alkobaya_eltalta.mp4","ep02_nai_barai.mp4","ep03_daftar_nawara.mp4","ep04_makwagi_elkarama.mp4"], branch:"ccr-b10dc692-v3x5x3", url:S+"0156ot525HUCrFRmRrMZFK51" },
  { n:4, art:"barai", title:"جدولة تيك توك ويوتيوب", state:"done",
    text:"النشر من Metricool. الافتتاحي والتريلر والحلقة 1 والكاروسيل نزلوا، والهاشتاجات اتحدثت لكل منصة.",
    files:[], branch:"claude/fervent-ride-h26skm", url:S+"0156ot55N7LG1SojCMtg3UB7" },
  { n:2, art:"nawara", title:"تنظيم الدرايف", state:"done",
    text:"5 فيديوهات على فولدر «03 حلقات MP4» بالجودة الأصلية، ومعاها ملفات هوية مصر 3000.",
    files:[], branch:"", url:S+"0156ot54uYAstyXaqtTWCWDN" },
  { n:0, art:"chair", title:"نسخة مكررة فاضية", state:"empty",
    text:"مفيهاش شغل. ممكن تأرشفها.",
    files:[], branch:"", url:S+"0156ot54ZJ1VKBW17w8fJQrM" }
  ]},
{ id:"geo", name:"Geo بالعربي", kind:"جغرافيا بالعربي في أقل من دقيقة", links:[
    ["يوتيوب","https://www.youtube.com/@geo_arabic1"],["تيك توك","https://www.tiktok.com/@geo.arabic1"],["إنستجرام","https://www.instagram.com/geo.arabic1"]],
  sessions:[
  { n:1, art:"earth", title:"كل الحلقات", state:"wait", need:"اربط إنستجرام geo.arabic1 على Picsart تاني، وشوف «الأهرام» نزلت هناك ولا لأ، وشوف الكاروسيل الترحيبي موجود على إنستجرام geo.arabic1 ولا لأ، ووافق على ميعاد الحلقتين 6 و8",
    text:"الحلقة 8 «لو جمعنا كل البشر في كورة واحدة» خلصت بصوت «هيثم»، والحلقة 6 جاهزة. إيفرست ومركز الأرض ومية الأرض نزلوا على المنصات التلاتة. الأهرام نزلت على تيك توك، وأنتاركتيكا على يوتيوب. الفيديو الطويل لسه ما نزلش على تيك توك. فيه 5 حلقات جديدة في سيشن حارة 8 بت 5.",
    files:["geo-videos","spin-1_final.mp4"], branch:"claude/hopeful-allen-a9u6zt", url:S+"0156ot55kx1sp7vS2CPyvwgD",
    more:[["برومبتات الحلقات 7 لـ 16","https://claude.ai/artifact/Fky8xLE2gepzxuw3pS1Y1j"],["الكاروسيل الترحيبي على تيك توك","https://www.tiktok.com/@geo.arabic1/photo/7723193833227341077"],["الفيديو الطويل على يوتيوب","https://www.youtube.com/watch?v=8ub1hwF_KgY"]] }
  ],
  plan:{ title:"الجاي، كل يوم الساعة 7 بالليل", rows:[
    ["التلات 29","تيك توك: تلج أنتاركتيكا، يوتيوب: الأهرام ضد برج خليفة"]] }},
{ id:"masr", name:"مصر 3000", kind:"حكايات وكوميديا عن مصر، زمان وبعدين", links:[["تيك توك","https://www.tiktok.com/@masr_3000"]],
  sessions:[
  { n:2, art:"eye", title:"الحلقة 6: رمسيس بيدوّر على شقة", state:"wait", need:"ابعت صور رمسيس، أو قولّها «ارسمه أنت»",
    text:"ملفات اللوجو جاهزة، وناقصها شخصية رمسيس.",
    files:[], branch:"ccr-54fdc19e-xaks52", url:S+"0156ot55YTvrci2JGEPxH8jK" },
  { n:3, art:"city", title:"ناشر إنستجرام", state:"wait", need:"اربط إنستجرام مصر 3000 من زرار Connect، وقولّها «ربطت»",
    text:"نشر الحلقات على إنستجرام عن طريق Picsart.",
    files:[], branch:"", url:S+"0156ot55shp7o9TfGbA4aRuT" },
  { n:1, art:"pyramids", title:"الحلقة 4: واحد كمان ونطلع", state:"done",
    text:"فيديو بالطول مدته 54 ثانية.",
    files:["masr3000_ep04_v1.mp4"], branch:"ccr-a1a01d00-28754i", url:S+"0156ot56WHjudVPtMDzg5UYy" }
  ],
  docs:{ title:"ملفات برّه السيشنات", rows:[
    ["لوجو وهوية","https://claude.ai/artifact/L2rRRYyjVEMKom79Hur9hm"],["البوست الافتتاحي","https://claude.ai/artifact/XXQzmi9EV7MzLKB6sXPWpT"],
    ["الحلقة 10 «نفرتاري في البيت!»","https://claude.ai/artifact/WF5Y8auRHZ7eDnEe94MCGa"],["الحلقة 11 «أوامر الملكة»","https://claude.ai/artifact/CoEoj6yqxHZXeZ8mHWnVbV"]],
    note:"الحلقات 1 و2 و3 و5 و7 و8 و9 ملهاش سيشنات كود. ابعت لينك أي شات منهم ويتضاف هنا." }}
];
