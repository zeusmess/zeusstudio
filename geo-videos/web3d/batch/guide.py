"""Mobile Arabic recording sheet compiled from the actual story clocks."""
from pathlib import Path
import json, sys
root=Path(__file__).resolve().parents[3]
dest=root/'deliver'
geo={7:('planets-1','كل الكواكب تدخل بين الأرض والقمر'),9:('sky-1','الفضاء بيبدأ فين؟'),10:('sun-1','الشمس قد الأرض كام مرة؟'),11:('nile-2','النيل أطول من نص قطر الأرض'),12:('sahara-1','الصحراء الكبرى قد إيه؟')}
names=dict(y='يوسف',d='عم دهشان',b='برعي',n='نوّارة',w='وَنَس')
doc=['# دليل تركيب الفويس من الموبايل','','كل وقت محسوب من أول الفيديو بالثواني. سجّل الكلام لوحده وسيب المؤثرات على التراك الأصلي. ابدأ مع التوقيت المكتوب وخلّص قبل الجملة اللي بعدها. في الحارة، الكلمة المنوّرة بتديك الإيقاع التقريبي. في Geo التوقيت مع بداية المشهد.','','في «الرقم الغلط» يوسف هو اللي بيرد، حتى لو الكابشن بيقول «صوت في التليفون». في «أسبوع مع كهرمان» مفيش أي تسجيل.','','## حارة 8 بت','','يوسف بصوت Haytham، ونوّارة بصوت Sara بطبقة 1.15، وونَس بصوت Ghizlane. برعي وعم دهشان بصوت Mazen، طبقة برعي 0.93 وطبقة عم دهشان 0.86 مع بحّة وهدوء.','']
posts=['# كابشن النشر المقترح','','## حارة 8 بت','']
index=[
    '# الحلقات على الموبايل','',
    'اضغط على اسم الحلقة عشان تنزّل الفيديو. لو اتفتحت صفحة الملف، اختار **Download raw file**. لو المشروع خاص، افتح الرابط من المتصفح اللي داخل منه على GitHub.','',
    'الفيديوهات بالطول بدقة 1080 × 1920. المؤثرات موجودة جوّه كل فيديو. سجّل الفويس على مسار تاني وسيب المسار الأصلي شغّال. حلقة «أسبوع مع كهرمان» من غير حوار.','',
    'لو حابب تركّب المؤثرات لوحدها، اقفل صوت الفيديو وحط ملف المؤثرات عند ثانية صفر عشان الصوت ما يتكررش.','',
    '[نصوص الفويس والتوقيتات](voice-guide.md) · [كابشنات النشر](captions.md)','',
]
def section(title):
    index.extend(['## '+title,'','| الحلقة | المدة | الصور | الصوت |','| --- | --- | --- | --- |'])
def links(n,slug,title,sec):
    if "--ready-only" in sys.argv and not (dest/"sfx"/(slug+".m4a")).is_file():return
    minutes,seconds=divmod(int(sec),60)
    index.append(f'| [{n:02d} · {title}]({slug}.mp4?raw=true) | {minutes}:{seconds:02d} | [الغلاف]({slug}.jpg) · [المشاهد]({slug}-check.jpg) | [المؤثرات](sfx/{slug}.m4a?raw=true) |')
section('حارة ٨ بت')
def entry(clock,who,line,path):
    doc.extend([f'- **{clock:.1f} ث • {who}**  ',f'  {line}  ',f'  `{path}`',''])
for n in range(6,11):
    name=f'ep{n:02d}'
    cfg=json.loads((root/'page5/episodes'/f'{name}.json').read_text())
    title=cfg['title']
    links(n,f'hara-{n:02d}',title,cfg['duration']+5)
    doc.extend([f'### {n:02d} • {title}',''])
    if n==8:doc.extend(['صامتة بالكامل. سيب صوت الحارة وكهرمان من غير فويس.',''])
    for s in cfg['shots']:
        if s.get('line'):entry(s['t']+.27,names[s['who']],s['line'],f"page5/assets/vo/{name}/{s['fid']}.wav")
    posts.extend([f'### {n:02d} • {title}','',cfg['hook'].replace('|',' ')+'  ',cfg['question']+'  ','دوّر على كهرمان والتفصيلة الحمرا 👀  ','#حارة_8_بت #حكايات_مصرية #انيميشن',''])
    posts.extend(['- يوتيوب شورتس · '+title+' | حارة ٨ بت | حكاية '+f'{n:02d} #Shorts',
                  '- تيك توك · '+cfg['question']+' #حارة_8_بت',
                  '- إنستجرام · شفت كهرمان في أنهي لقطة؟ #ريلز #حارة_8_بت',''])
index.append('')
section('Geo عربي')
doc.extend(['## Geo عربي','','صوت الراوي المعتاد في كل المقاطع. الأسطر مطابقة لملفات التسجيل الأصلية، والأرقام المقروءة بالتقريب.',''])
posts.extend(['## Geo عربي',''])
extra={7:'جرّبناها والقمر في أبعد نقطة، وقسنا الفراغ من سطح لسطح.',9:'من برج خليفة لمحطة الفضاء، فين خط كارمان؟',10:'تخيّل كواكب بحجم الأرض مرصوصة على قطر الشمس.',11:'لو فردنا النيل من سطح الأرض لحد مركزها، هيفضل منه قد إيه؟',12:'جرّبنا نقيس الصحراء الكبرى بمساحة مصر.'}
social={'يوتيوب':'@geo_arabic1','تيك توك':'@geo.arabic1','إنستجرام':'@geo.arabic1'}
for n,(slug,title) in geo.items():
    cfg=json.loads((root/f'geo-videos/episodes/{slug}.json').read_text())
    story=json.loads((root/f'geo-videos/voice/scripts/{slug}.json').read_text())['story']
    assert cfg['episode']==n
    links(n,'geo-'+slug,title,cfg['duration']+3)
    doc.extend([f'### {n} • {title}',''])
    for i,(t,line) in enumerate(story):entry(t,'الراوي',line,f'geo-videos/voice/lines/{slug}/{i:02d}.mp3')
    posts.extend([f'### {n} • {title}','',story[0][1]+' 🌍  ',extra[n]+'  ',cfg['cta1']+'  ','#جغرافيا #هل_تعلم #معلومات #الأرض_3D',''])
    for k in social:
        others=' • '.join(a+' '+b for a,b in social.items() if a!=k)
        posts.extend([f'- ذيل نسخة {k} — {others}'+(' #Shorts' if k=='يوتيوب' else ' #fyp' if k=='تيك توك' else ' #ريلز')])
    posts.append('')
(dest/'voice-guide.md').write_text('\n'.join(doc))
(dest/'captions.md').write_text('\n'.join(posts))
(dest/'README.md').write_text('\n'.join(index)+'\n')
