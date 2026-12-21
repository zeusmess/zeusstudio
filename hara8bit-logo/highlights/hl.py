import pano
from pano import *
from PIL import Image
W2,H2=1080,1920
OUT2=ROOT/"out/highlights"; OUT2.mkdir(exist_ok=True)
G2=1150
INFO={"youssef":["شاب في العشرينات، ساكن في أول الحارة","بيلاحظ التفاصيل الصغيرة اللي محدش شايفها"],
"dahshan":["صاحب «قهوة اللي هييجي»","كفيف… بس بيعرف كل واحد من صوت خطوته"],
"nawara":["بتبيع مناديل على الإشارة","بتكتب كل حاجة في دفتر صغير مابيفارقهاش"],
"barai":["صاحب «عمارة البركة» وأغنى واحد في الحارة","سنّة دهب، ومسبحة بيعدّ بيها الفلوس"],
"wanas":["صيدلانية «بكرة أحسن»","بتكتب مع كل روشتة كلمة تطبطب"]}
def story(key,name,col,role,quote,secret,info,draw):
    c=Canvas(W2,H2,NIGHT["sky"])
    # reuse panorama world, shifted so ground sits at G2
    for i,colr in enumerate([(20,16,40),(24,19,48),(28,22,56),(32,26,64)]): c.rect(0,i*180,W2,(i+1)*180+1,colr)
    c.rect(0,720,W2,G2,(32,26,64))
    pano.GROUND=G2
    world_off=hash(key)%(W*6)
    pano.world(c,world_off) if False else None
    for sx,sy,r in STARS[:90]: c.rect(sx%W2,sy*1.6,sx%W2+r*2,sy*1.6+r*2,NIGHT["star"])
    for bx,bw,bh,r in B:
        x0=bx-world_off
        if x0>W2 or x0+bw<0: continue
        top=G2-bh; cl=NIGHT["brick"] if r<0.45 else NIGHT["wall"]
        c.rect(x0,top,x0+bw,G2,cl)
        for wy in range(top+50,G2-110,95):
            for wx in range(int(x0)+30,int(x0+bw)-60,80):
                c.rect(wx,wy,wx+40,wy+56,NIGHT["light"] if (wx*7+wy)%5<2 else NIGHT["door"],r=18)
    c.rect(0,G2,W2,H2,(16,13,32))
    c.text(W2/2,210,name,size=150,fill=col,shadow=SH)
    c.text(W2/2,330,role,fnt_name="Cairo",size=36,fill=NIGHT["light2"])
    draw(c)
    c.rect(70,G2+40,W2-70,G2+250,NIGHT["sky2"],r=36)
    c.text(W2/2,G2+105,quote[0],size=54,fill=col); c.text(W2/2,G2+185,quote[1],size=54,fill=col)
    c.text(W2/2,G2+320,info[0],fnt_name="Cairo",size=36,fill=(255,255,255))
    c.text(W2/2,G2+380,info[1],fnt_name="Cairo",size=36,fill=(255,255,255))
    c.text(W2/2,G2+470,secret,fnt_name="Cairo",size=34,fill=NIGHT["star"])
    tile(c,W2/2,H2-150,90)
    c.d.text((W2/2*S,(H2-70)*S),"@hara.8bit",font=font("Cairo",34*S),fill=NIGHT["amber"],anchor="mm",direction="ltr")
    return c.save(OUT2/f"{key}.png")
for n,(key,col,role,quote,secret) in enumerate(PEOPLE,1):
    ch=CAST[key]
    def d(c,ch=ch,key=key):
        k=0.98*ch["scale"]; c.at(W2/2,G2-FEET.get(key,564)*k,k); ch["body"](c); c.at(0,0,1)
    print(story(f"{n}_{key}",ch["name"],col,role,quote,secret,INFO[key],d))
def kd(c): c.at(W2/2,G2,3.0); kahraman(c); c.at(0,0,1)
print(story("6_kahraman","كهرمان",(255,176,20),"قطة الحارة • مابتتكلمش خالص",["دايماً بتقعد جنب أزعل واحد...","ركّز معاها، هتعرف البطل."],
 "مستخبية في كل حلقة… كهرمان كانت فين؟",["عينيها كهرمان… ومنها اسم الحارة واللوجو","بتظهر في كل حكاية في مكان مختلف"],kd))
# highlight cover
c=Canvas(1080,1920,(255,214,102)); tile(c,540,960,620)
c.save(OUT2/"0_cover.png")
