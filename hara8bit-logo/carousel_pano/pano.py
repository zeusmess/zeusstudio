import random, math
from PIL import Image
from style import Canvas, NIGHT, S, font, ROOT
from characters import CAST, kahraman
W,H,N=1080,1350,9
FEET={"nawara":423}
GROUND=900
SH=NIGHT["brick_d"]
OUT=ROOT/"out/pano"; OUT.mkdir(exist_ok=True)
TILE=Image.open("/home/user/zeusstudio/hara8bit-logo/C-kahraman-8x8.png").convert("RGBA")
random.seed(8)
# buildings across whole world
B=[]; x=-100
while x<W*N+100:
    w=random.randint(240,400); h=random.randint(300,470); B.append((x,w,h,random.random())); x+=w+random.randint(-20,10)
STARS=[(random.uniform(0,W*N),random.uniform(20,380),random.choice([3,4,5])) for _ in range(260)]
PEOPLE=[("youssef",(255,214,102),"البطل • بيشوف اللي محدش واخد باله منه",["هي الدنيا كده...","ولا إحنا اللي مش واخدين بالنا؟"],"سرّه: شايل جواب من أبوه ماتفتحش من سنين"),
("dahshan",(226,170,120),"صاحب قهوة اللي هييجي • كفيف وشايف كل حاجة",["العين بتشوف الوش...","والودن بتشوف القلب."],"سرّه: ماكانش كفيف طول عمره"),
("nawara",(255,176,20),"بنت الإشارة • ١٠ سنين • أذكى واحدة في الحارة",["المناديل بخمسة...","والنصيحة ببلاش، بس محدش بياخدها."],"سرّها: آخر صفحة في دفتر نوّارة"),
("barai",(190,140,240),"صاحب عمارة البركة • سنّة دهب ومسبحة",["الإيجار مش بيستنى...","وأنا كمان مش بستنى."],"سرّه: ورا الطمع ده حاجة محدش يعرفها"),
("wanas",(64,214,200),"صيدلانية بكرة أحسن • روشتة فيها كلمة تطبطب",["الدوا ده للصداع...","والكلام ده للي ورا الصداع."],"سرّها: مين بيكتب الجوابات اللي من غير إمضا؟")]
def tile(c,cx,cy,size):
    t=TILE.resize((size*S,size*S),Image.NEAREST); c.img.alpha_composite(t,(int((cx-size/2)*S),int((cy-size/2)*S)))
def world(c,OX):
    # sky bands (8-bit gradient)
    for i,col in enumerate([(20,16,40),(24,19,48),(28,22,56),(32,26,64)]):
        c.rect(0,i*120,W,(i+1)*120+1,col)
    c.rect(0,480,W,GROUND,(32,26,64))
    for sx,sy,r in STARS:
        if -10<sx-OX<W+10: c.rect(sx-OX,sy,sx-OX+r*2,sy+r*2,NIGHT["star"])
    mx=W*N-170
    c.circle(mx-OX,420,80,NIGHT["moon"]); c.circle(mx-OX+34,398,72,(32,26,64))
    for bx,bw,bh,r in B:
        x0=bx-OX
        if x0>W+20 or x0+bw<-20: continue
        top=GROUND-bh; col=NIGHT["brick"] if r<0.45 else NIGHT["wall"]
        c.rect(x0,top,x0+bw,GROUND,col)
        c.rect(x0,top,x0+bw,top+14,NIGHT["brick_d"] if r<0.45 else NIGHT["sky2"])
        random.seed(int(bx))
        for wy in range(top+50,GROUND-110,95):
            for wx in range(int(x0)+30,int(x0+bw)-60,80):
                lit=random.random()<0.45
                c.rect(wx,wy,wx+40,wy+56,NIGHT["light"] if lit else NIGHT["door"],r=18)
    # lantern cable, catenary sagging between poles every 540
    for p in range(-1,2*N+2):
        a=p*540-OX; b=a+540
        if b<-10 or a>W+10: continue
        pts=[(a+t*540,330+90*math.sin(math.pi*t)) for t in [i/24 for i in range(25)]]
        c.line(pts,(60,50,90),5)
        for t in (0.25,0.5,0.75):
            lx=a+t*540; ly=330+90*math.sin(math.pi*t)
            c.circle(lx,ly+34,30,(70,56,64)); c.rect(lx-12,ly+14,lx+12,ly+52,NIGHT["amber"],r=6)
    # ground
    c.rect(0,GROUND,W,H,(16,13,32))
    for gx in range(-OX%120-120,W+120,120):
        c.rect(gx,GROUND+8,gx+112,GROUND+30,(26,21,48),r=6)
def panel(c,lines,y0,col):
    c.rect(80,y0,W-80,y0+190,NIGHT["sky2"]+(235,),r=34)
    c.text(W/2,y0+58,lines[0],size=48,fill=col); c.text(W/2,y0+128,lines[1],size=48,fill=col)
def handle(c,i):
    c.d.text((W/2*S,(H-45)*S),f"@hara.8bit   {i}/{N}",font=font("Cairo",26*S),fill=NIGHT["star"],anchor="mm",direction="ltr")
for i in range(N):
    OX=i*W; c=Canvas(W,H,NIGHT["sky"]); world(c,OX)
    cx=W/2
    # seam cat walking between slide 1 and 2
    for sx in ():
        if -200<sx-OX<W+200: c.at(sx-OX,GROUND+4,1.0); kahraman(c); c.at(0,0,1)
    if i==0:
        c.text(cx,150,"اتعرّف على",size=76,fill=NIGHT["light2"])
        c.text(cx,265,"أهل حارة ٨ بِت",size=120,fill=NIGHT["text"],shadow=SH)
        tile(c,cx,640,300)
        c.text(cx,1000,"كل واحد فيهم شايل سرّ... وكل سرّ ليه حكاية",fnt_name="Cairo",size=36,fill=NIGHT["light2"])
        c.text(cx+40,1110,"اسحب",size=64,fill=NIGHT["text"])
        c.poly([(cx-60,1092),(cx-60,1128),(cx-118,1110)],NIGHT["text"]); c.rect(cx-75,1103,cx-30,1117,NIGHT["text"])
    elif 1<=i<=5:
        key,col,role,quote,secret=PEOPLE[i-1]; ch=CAST[key]
        c.text(cx,140,ch["name"],size=120,fill=col,shadow=SH)
        c.text(cx,235,role,fnt_name="Cairo",size=33,fill=NIGHT["light2"])
        k=0.80*ch["scale"]; c.at(cx,GROUND-FEET.get(key,564)*k,k); ch["body"](c); c.at(0,0,1)
        panel(c,quote,960,col)
        c.text(cx,1220,secret,fnt_name="Cairo",size=30,fill=NIGHT["star"])
    elif i==6:
        col=(255,176,20)
        c.text(cx,140,"كهرمان",size=120,fill=col,shadow=SH)
        c.text(cx,235,"قطة الحارة • مابتتكلمش خالص",fnt_name="Cairo",size=33,fill=NIGHT["light2"])
        c.at(cx,GROUND,2.2); kahraman(c); c.at(0,0,1)
        panel(c,["دايماً بتقعد جنب أزعل واحد...","ركّز معاها، هتعرف البطل قبل التويست."],960,col)
        c.text(cx,1220,"مستخبية في كل حلقة في مكان... كهرمان كانت فين؟",fnt_name="Cairo",size=30,fill=NIGHT["star"])
    elif i==7:
        red=NIGHT["accent"]
        c.text(cx,140,"التفصيلة الحمرا",size=120,fill=red,shadow=SH)
        c.text(cx,235,"لعبة البيج اللي في كل حكاية",fnt_name="Cairo",size=33,fill=NIGHT["light2"])
        # empty chair with red cushion + tea glass on a small table
        wood=(120,78,46)
        c.rect(cx-150,GROUND-430,cx-120,GROUND,wood); c.rect(cx+90,GROUND-430,cx+120,GROUND,wood)
        for yy in (GROUND-410,GROUND-330,GROUND-250): c.rect(cx-150,yy,cx+120,yy+22,wood)
        c.rect(cx-160,GROUND-200,cx+130,GROUND-176,wood)
        c.rect(cx-150,GROUND-176,cx-124,GROUND,wood); c.rect(cx+94,GROUND-176,cx+120,GROUND,wood)
        c.rect(cx-165,GROUND-275,cx+135,GROUND-195,red,r=26)
        c.rect(cx+200,GROUND-230,cx+380,GROUND-210,wood); c.rect(cx+280,GROUND-210,cx+300,GROUND,wood)
        c.rect(cx+268,GROUND-310,cx+312,GROUND-232,(255,240,190,150),r=6); c.rect(cx+272,GROUND-285,cx+308,GROUND-236,(176,84,52))
        panel(c,["في كل حكاية حاجة واحدة بس لونها أحمر...","وهي مفتاح التويست. لاحظتها؟"],960,NIGHT["light"])
        c.text(cx,1220,"لو لقيتها من أول مرة… اكتبها في الكومنتس",fnt_name="Cairo",size=30,fill=NIGHT["star"])
    else:
        c.text(cx,150,"حارة ٨ بِت",size=130,fill=NIGHT["text"],shadow=SH)
        c.text(cx,262,"حكاية جديدة كل يومين",fnt_name="Cairo",size=44,fill=(255,255,255))
        tile(c,cx-160,640,240)
        c.rect(80,960,W-80,1150,NIGHT["sky2"]+(235,),r=34)
        c.text(cx,1018,"أول حكاية: الكوباية التالتة",size=52,fill=NIGHT["text"])
        c.text(cx,1092,"الأربع ٩ بالليل • تابعنا عشان ماتفوتكش",fnt_name="Cairo",size=32,fill=NIGHT["light2"])
        c.d.text((cx*S,1220*S),"@hara.8bit",font=font("Cairo",44*S),fill=NIGHT["amber"],anchor="mm",direction="ltr")
    if i<N-1: handle(c,i+1)
    c.save(OUT/f"{i+1:02d}.png")
# full panorama preview
full=Image.new("RGB",(W*N,H))
for i in range(N): full.paste(Image.open(OUT/f"{i+1:02d}.png").convert("RGB"),(i*W,0))
full.resize((W*N//6,H//6)).save(OUT/"preview.png")
print("ok")
