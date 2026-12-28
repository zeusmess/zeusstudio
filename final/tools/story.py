"""New storytelling: Youssef narrates (who='m'); approved recorded lines are reused by id. Shot length follows the voice."""
import json,os,sys
R='src/page5/episodes/'; NV=json.load(open('narr.json')) if os.path.exists('narr.json') else {}
N=lambda text,bg,action,cast=(),sfx='wind',**k:dict(who='m',line=text,bg=bg,action=action,cast=list(cast),sfx=sfx,**k)
V=lambda fid,bg,action,cast,sfx='blip',**k:dict(fid=fid,bg=bg,action=action,cast=list(cast),sfx=sfx,**k)
D='عم دهشان';B='برعي'
E={
6:dict(hook='عم دهشان بيدعي كل ليلة…|تفتكر بيقول إيه؟',moral='فيه ناس بتدعيلك|من غير ما تقولك.',question='مين بيدعيلك من غير ما تعرف؟',next='إيجار الشمس',shots=[
 N('عم دهشان كفيف. وكل ليلة بعد ما نقفل القهوة، بيدعي في سرّه.','cafe','prayer',['d:neutral'],'cup',tags=['عم دهشان • كفيف']),
 N('وأنا كنت فاكر إنه بيدعي عشان يشوف تاني.','cafe','tea',['y:neutral','d:neutral'],'cup',tags=['يوسف','عم دهشان']),
 V('05','cafe','steam',['y:sad']),
 V('06','cafe','keys',['d:neutral'],'step'),
 V('07','cafe','keys',['y:neutral','d:neutral'],'keys'),
 N('كنت رابط في المفتاح خيط أحمر، عشان يعرفه بإيده.','cafe','thread',[],'keys',focus=[540,690,265,'الخيط الأحمر']),
 V('08','cafe','thread',['d:smile'],'cloth',cat=1),
 V('09','cafe','thread',['y:sad'],'cloth',cat=1),
 V('10','cafe','prayer',['d:sad'],'wind',cat=1),
 V('11','cafe','prayer',['d:neutral'],'wind',cat=1),
 N('طلع بيدعيلنا إحنا… مش لنفسه.','cafe','tea',['y:cry','d:smile'],'cup',cat=1),
 V('12','cafe','twoKeys',['y:smile','d:smile'],'keys',cat=1)]),
7:dict(hook='جارنا طلب إيجار…|على الشمس!',moral='فيه ناس بتعمل الخير|وتداريه بالهزار.',question='تعرف حد زي برعي؟ منشنه',next='أسبوع مع كهرمان',shots=[
 N('جدّتي تعبانة، والدكتور قال لازم تقعد في الشمس.','dayroom','emptyChair',['n:sad'],'cloth',tags=['نوّارة']),
 N('بس العمارة المهجورة اللي قدّامنا حاجبة الشمس.','dayroom','window',[],'wind',focus=[540,1040,330,'العمارة المهجورة']),
 V('01','dayroom','bill',['b:smile','n:shock'],'paper',tags=['برعي • صاحب البيت','نوّارة']),
 V('02','dayroom','bill',['n:angry']),
 V('03','dayroom','meter',['b:smile'],'coins'),
 V('04','dayroom','window',['n:sad','b:neutral'],'wind'),
 N('عم برعي سكت… وراح اشترى العمارة المهجورة.','night','deed',['b:sad'],'paper'),
 N('وهدّها… عشان الشمس تدخل لجدّتي!','dayroom','sold',[],'hit'),
 V('08','dayroom','sunrise',['n:shock','b:smile'],'birds'),
 V('09','dayroom','sunIn',['n:neutral'],'birds',sun=1),
 V('10','dayroom','sunIn',['b:smile'],'coins',sun=1),
 V('11','dayroom','sunChair',['n:smile','b:smile'],'birds',sun=1),
 V('12','dayroom','sunChair',['b:smile'],'cup',sun=1),
 N('وختم الإيصال بالأحمر: خالص. يعني ببلاش!','dayroom','receipt',['b:smile'],'paper',sun=1,focus=[770,1314,85,'الختم الأحمر: خالص',985])]),
8:dict(hook='قطة الحارة…|بتعرف مين زعلان!',moral='أوقات كل اللي محتاجينه|حد يقعد جنبنا.',question='مين بيقعد جنبك وإنت زعلان؟',next='الرقم الغلط',shots=[
 N('دي كهرمان، قطة الحارة. كل ليلة بتنام جنب أكتر حد زعلان.','night','fri',[],'purr',dry=1,tags=['كهرمان']),
 N('السبت، عم دهشان كان قاعد لوحده.','cafe','sat',['d:sad'],'purr',day=0,turn='d:smile',tags=['عم دهشان']),
 N('الأحد، عم شحاتة تعبان من الشغل.','shop','sun',['s:sad'],'purr',day=1,turn='s:smile',tags=['عم شحاتة']),
 N('الاتنين، وَنَس يومها كان صعب.','pharmacy','mon',['w:sad'],'purr',day=2,turn='w:smile',tags=['وَنَس']),
 N('التلات أنا… كان أبويا واحشني.','room','tue',['y:sad'],'purr',day=3,turn='y:smile',tags=['يوسف']),
 N('الأربع، نوّارة محدّش سأل عليها.','roof','wed',['n:sad'],'purr',day=4,turn='n:smile',tags=['نوّارة']),
 N('والخميس… حتى برعي!','room','thu',['b:sad'],'purr',day=5,turn='b:smile',tags=['برعي']),
 N('الجمعة مطّرت… وكهرمان هي اللي بقت بردانة ولوحدها.','night','paw',[],'rain',day=6),
 N('المرة دي… إحنا اللي روحنالها.','night','shelter',['y:sad','n:sad'],'cloth',day=6),
 N('بالبطانية الحمرا، وقعدنا جنبها للصبح.','night','blanket',['y:smile','n:smile'],'purr',day=6,focus=[540,1330,300,'البطانية الحمرا',940])]),
9:dict(hook='كل ليلة الساعة ١٢…|برعي بيطلب نمرة غلط!',moral='مكالمة واحدة|ممكن تونّس حد لوحده.',question='مين هتتصل بيه الليلة؟',next='جوابات من غير إمضا',shots=[
 N('برعي عايش لوحده. وكل ليلة الساعة اتناشر، بيطلب نمرة غلط بالقصد.','room','dial',['b:sad'],'tick',tags=['برعي • عايش لوحده']),
 V('01','room','split',['y:neutral','b:neutral'],'dial',call='b'),
 V('02','room','split',['y:neutral','b:neutral'],'ring',call='b'),
 N('كان بس عايز يسمع صوت حد. وأنا عرفت إنه برعي… وما قلتلوش.','room','split',['y:smile','b:sad'],'tick',call='b'),
 V('05','room','split',['y:smile','b:sad'],'phone',call='b'),
 V('06','room','split',['y:smile','b:shock'],'phone',call='b'),
 V('07','room','split',['y:smile','b:smile'],'cup',call='b'),
 N('وعمري ما دوست على الزرار الأحمر وقفلت في وشّه.','room','saved',['y:smile'],'phone',focus=[822,1285,85,'زرار القفل'],tags=['يوسف']),
 N('وفي ليلة… برعي اتكسف وما اتصلش.','room','noCall',[],'tick',cat=1),
 V('08','room','noCall',['b:sad'],'wind',cat=1),
 N('فالمرة دي… أنا اللي اتصلت!','room','split',['y:smile','b:sad'],'ring',call='y'),
 V('09','room','split',['y:smile','b:shock'],'phone',call='y'),
 V('10','room','split',['y:smile','b:cry'],'cloth',call='y'),
 V('11','room','split',['y:neutral','b:cry'],'phone',call='y'),
 V('12','room','split',['y:smile','b:smile'],'cup',call='y',tea=1)]),
10:dict(hook='جوابات من غير اسم…|مين اللي بيكتبها؟',moral='اللي بيسأل على الكل|محتاج حد يسأل عليه.',question='هتسيب جواب لمين؟',next='سلسلة جديدة… غامضة',shots=[
 N('الدكتورة وَنَس بتكتب لجيرانا جوابات حلوة، من غير اسمها.','pharmacy','write',['w:neutral'],'pen',tags=['وَنَس • دكتورة الصيدلية']),
 N('وبالليل تسيب جواب تحت كل باب.','night','letters',[],'paper'),
 N('عم شحاتة فرح بجوابه أوي.','shop','letterTwo',['s:smile'],'iron',tags=['عم شحاتة']),
 V('01','day','tax',['b:angry','n:neutral'],'coins',tags=['برعي • صاحب العمارة','نوّارة']),
 V('03','day','tax',['b:angry'],'paper'),
 N('هو مش متضايق من الجوابات… هو زعلان إن مالوش جواب.','night','stairs',['b:sad'],'step'),
 V('08','night','stairs',['b:sad'],'wind'),
 N('أنا سمعته، وجريت قلت لوَنَس.','pharmacy','secret',['n:neutral','w:neutral'],'blip',tags=['نوّارة','وَنَس']),
 N('وبالليل جاله جواب بختم أحمر. أول جواب ليه!','room','slide',[],'paper',focus=[540,1296,120,'الختم الأحمر',1010]),
 V('09','room','open',['b:cry'],'paper'),
 N('فكتبلها يسأل عليها: أنا كويس… وإنت؟','room','reply',['b:smile'],'pen')])}
allN=[]
for n,e in E.items():
    old={s['fid']:s for s in json.load(open(f'epv2/ep{n:02d}.json'))['shots'] if s.get('fid')}
    t=3.0; S=[dict(t=0.0,bg='day' if n==7 else 'night',cast=[],action='gate',sfx='street')]; k=0
    for s in e.pop('shots'):
        s=dict(s); s['t']=round(t,3)
        if s.get('fid'):
            o=old[s['fid']]; s['who']=o['who']; s['line']=o['line']; d=o['voice'][1]-o['voice'][0]; m=o['voice'][2]
        else:
            k+=1; s['who']='q' if n in (7,10) else 'm'; s['nid']=f'{n:02d}n{k:02d}'; allN.append((s['nid'],s['line'])); d=NV.get(s['nid'],[max(1.5,len(s['line'])/14.5)])[0]; m=''
        lead=.3; s['voice']=[round(t+lead,3),round(t+lead+d,3),m]; hold=.75 if s.get('focus') or s['action'] in('sold','split') and not s.get('fid') else .4
        t+=lead+d+hold; S.append(s)
    t=round(t+.3,2); S.append(dict(t=t,bg='end',cast=[],action='end',sfx='ding'))
    last=json.load(open(f'epv2/ep{n:02d}.json')); S.append(dict(t=round(t+4,2),bg='end',cast=['cat'] if n==10 else last['shots'][-1]['cast'],action='teaser',sfx='blip'))
    json.dump(dict(episode=n,title=last['title'],**e,duration=round(t+6.8,2),shots=S),open(R+f'ep{n:02d}.json','w'),ensure_ascii=False,indent=1); print(n,round(t+6.8,1),'s +5 card')
json.dump(allN,open('narration.json','w'),ensure_ascii=False,indent=0); print(sum(len(x[1]) for x in allN),'narration chars',len(allN))
