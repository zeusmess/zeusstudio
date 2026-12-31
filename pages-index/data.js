// بيانات الفهرس. التحديث اليومي بيعدّل الملف ده بس.
// state: wait = مستنياك، work = شغالة، done = خلصت، empty = فاضية
const UPDATED = "الخميس 31 ديسمبر، 9:50 بالليل";
const S = "https://claude.ai/code/session_";
const PAGES = [
{ id:"baqiyat", name:"باقيات", kind:"آيات وأحاديث وأدعية كل يوم", links:[
    ["تيك توك","https://www.tiktok.com/@.baqiyat"],["إنستجرام","https://www.instagram.com/baqiiyaat"]],
  sessions:[
  { n:4, art:"mushaf", title:"الجدولة اليومية", state:"wait", need:"السلسلة خلصت ومفيش حاجة متجدولة: تكمل في 2027 (ولحد إمتى) ولا تقف؟ واختار صوت فيديو الموشن بتاع 7 بالليل: مؤمن ولا راوي (ومحتاج رصيد ElevenLabs)",
    text:"كانت بتجهّز 3 فيديوهات كل يوم لتيك توك وإنستجرام، وآخر يوم كان 31 ديسمبر.",
    files:["instagram-content/out"], branch:"claude/instagram-post-scheduling-lh0001", url:S+"0156ot56NrkZbnjQPQb7k6Nh" },
  { n:5, art:"mosque", title:"نشر الجمعة والفحص اليومي", state:"done",
    text:"بتراجع كل يوم إن الريلز نزلت. فحص 31 ديسمبر: الـ 6 نزلوا من غير أخطاء. تنبيه صور الأدعية مقصود لأنك لغيت الستوريز.",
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
  { n:3, art:"dahshan", title:"إطلاق البيدج والحلقات الجديدة", state:"wait", need:"الحلقة 5 ما نزلتش على يوتيوب (حد باقة Metricool المجانية)، قول تترفع إزاي. وارفع الحلقات 1 لـ 4 الكاملة على درايف، واعمل هايلايت «أهل الحارة»، وغيّر صورة البروفايل (لو لسه)",
    text:"الحلقة 5 «٧ دقايق» خلصت بأصوات مصرية، ونزلت 31 ديسمبر على إنستجرام وتيك توك.",
    files:["hara8bit-logo"], branch:"claude/eloquent-faraday-52bdux", url:S+"0156ot55g5L7PJ1jYodr5W7z" },
  { n:5, art:"cat", title:"الحلقات 6 لـ 10 (+ 5 حلقات Geo)", state:"wait", need:"اسمع عينة صوت هيثم ووافق على تسجيل حلقات Geo، واتفرج على «شقة ٦» من 1 لـ 5 وقول تتجدول ولا فيها تعديلات، ووافق على جدولة حلقات 8 بت 6 لـ 10 على إنستجرام (3 و5 و7 و10 و12 يناير)",
    text:"أول 5 حلقات من «شقة ٦» جاهزين بالأصوات، والجاي حلقتين مصر 3000 (10 و11). حلقات 8 بت لسه مش متجدولين: الدعوة، إيجار الشمس، أسبوع مع كهرمان، الرقم الغلط، جوابات من غير إمضا. حلقات Geo الخمسة اتجدولوا. الصوت الجديد لسه ما اتسجلش، ولو عايزه لازم الشمس والنيل والصحراء يتبدّلوا قبل ميعادهم.",
    files:["final"], branch:"claude/practical-mccarthy-hqhtxs", url:S+"0156ot55XcLAB8E8H6NcF157" },
  { n:1, art:"youssef", title:"الرئيسية: الحلقات والتريلرات", state:"done",
    text:"الحلقة 3 «دفتر نوّارة» نزلت 27 ديسمبر على المنصات التلاتة. الحلقة 4 «مكوجي الكرامة» نزلت على المنصات التلاتة (إنستجرام 30 ديسمبر، بعد ما الحساب اتربط تاني). فيها كمان الحلقات الأربعة الأولى، و3 تريلرات، وكاروسيل الشخصيات، و12 ستوري. سؤالها القديم عن Buffer واليوزر اتحل: الحساب بقى hara.8bit.",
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
  { n:1, art:"earth", title:"كل الحلقات", state:"wait", need:"انشر «الفضاء» من مسودات تيك توك بإيدك، وقول تتعاد «الأهرام» على إنستجرام ولا لأ (فشلت يوم 28)، وشوف الكاروسيل الترحيبي موجود على إنستجرام geo.arabic1 ولا لأ، ووافق على ميعاد الحلقتين 6 و8",
    text:"الحلقة 8 «لو جمعنا كل البشر في كورة واحدة» خلصت بصوت «هيثم»، والحلقة 6 جاهزة. إيفرست ومركز الأرض ومية الأرض نزلوا على المنصات التلاتة. الأهرام وأنتاركتيكا نزلوا على يوتيوب وتيك توك. أنتاركتيكا نزلت كمان على إنستجرام، والكواكب نزلت 30 ديسمبر على يوتيوب وتيك توك، والفضاء 31 ديسمبر على يوتيوب. الفيديو الطويل لسه ما نزلش على تيك توك. فيه 5 حلقات جديدة في سيشن حارة 8 بت 5.",
    files:["geo-videos","spin-1_final.mp4"], branch:"claude/hopeful-allen-a9u6zt", url:S+"0156ot55kx1sp7vS2CPyvwgD",
    more:[["برومبتات الحلقات 7 لـ 16","https://claude.ai/artifact/Fky8xLE2gepzxuw3pS1Y1j"],["الكاروسيل الترحيبي على تيك توك","https://www.tiktok.com/@geo.arabic1/photo/7723193833227341077"],["الفيديو الطويل على يوتيوب","https://www.youtube.com/watch?v=8ub1hwF_KgY"]] }
  ],
  plan:{ title:"الجاي، الساعة 7 بالليل على يوتيوب وتيك توك", rows:[
    ["الجمعة 1","الشمس قد الأرض كام مرة؟"],["السبت 2","النيل لحد مركز الأرض"],["الأحد 3","الصحراء الكبرى قد مصر كام مرة؟"]] }},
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
