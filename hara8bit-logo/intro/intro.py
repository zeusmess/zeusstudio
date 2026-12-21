import subprocess, math, random, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
P='/tmp/claude-0/s/359256170053/scratchpad/p5full/page5/'
FL='/home/user/zeusstudio/hara8bit-logo/kit/fonts/'
W,H,FPS=1080,1920,30
NIGHT=(20,16,40); Y=(255,214,102); AMB=(255,170,0)
L=lambda s: ImageFont.truetype(FL+'Lalezar.ttf',s); C=lambda s: ImageFont.truetype(FL+'Cairo-Black.ttf',s)
random.seed(4); STARS=[(random.randrange(W),random.randrange(H),random.random()*6) for _ in range(40)]
def bg(t):
    im=Image.new('RGB',(W,H),NIGHT); d=ImageDraw.Draw(im)
    for x,y,ph in STARS:
        on=(int(t*3+ph)%3)!=0
        c=Y if on else (90,80,60); d.rectangle([x,y,x+9,y+9],fill=c)
    return im
def ease(v): v=max(0,min(1,v)); return 1-(1-v)**3
def text(im,s,y,f,col,a=1.0,dy=0):
    lay=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(lay)
    d.text((W/2,y+dy),s,font=f,fill=col+(int(255*a),),anchor='mm',direction='rtl',features=['-liga'] if False else None)
    im.paste(lay,(0,0),lay)
cards=[Image.open(P+f'out/carousel_cast/0{i}.png' if False else P+f'out/carousel_cast/{n}.png').convert('RGB') for n in ['01_cover','02_youssef','03_dahshan','04_nawara','05_barai','06_wanas','07_kahraman']]
ep1=Image.open(P+'out/ep01_cover.png').convert('RGB')
ep1b=ImageEnhance.Brightness(ep1.filter(ImageFilter.GaussianBlur(14))).enhance(0.45)
segs=[]
def segA(t):  # 0-3s hook
    im=bg(t)
    text(im,'في حارة صغيرة في مصر…',760,L(110),(255,255,255),ease(t/0.6),int((1-ease(t/0.6))*40))
    text(im,'كل ليلة… فيها حكاية',960,L(130),Y,ease((t-1.0)/0.6),int((1-ease((t-1.0)/0.6))*40))
    text(im,'حكايات قصيرة • تويست في الآخر',1160,C(50),AMB,ease((t-1.8)/0.5))
    return im
CARD_T=1.55
def segCards(t):
    im=bg(t+3)
    i=min(int(t/CARD_T),len(cards)-1); lt=t-i*CARD_T
    # previous card sliding out
    if i>0 and lt<0.35:
        k=ease(lt/0.35); pc=cards[i-1]
        im.paste(pc,(int(-k*W),285))
    k=ease(lt/0.35); c=cards[i]
    z=1+0.04*min(lt/CARD_T,1)
    cz=c.resize((int(W*z),int(1350*z)))
    x=int((1-k)*W)+(W-cz.width)//2; y=285+(1350-cz.height)//2
    im.paste(cz,(x,y))
    return im
def segD(t):
    im=ep1b.copy()
    k=ease(t/0.5)
    w=int(560+40*k); c=ep1.resize((w,int(w*1920/1080)))
    im.paste(c,((W-w)//2,250+int((1-k)*80)))
    d=ImageDraw.Draw(im)
    text(im,'أول حكاية: الكوباية التالتة',180,L(84),Y,ease(t/0.4))
    a=ease((t-0.6)/0.4)
    if a>0:
        bw,bh=720,130; x0=(W-bw)//2; y0=1560
        lay=Image.new('RGBA',(W,H),(0,0,0,0)); dd=ImageDraw.Draw(lay)
        dd.rounded_rectangle([x0,y0,x0+bw,y0+bh],radius=65,fill=Y+(int(255*a),))
        im.paste(lay,(0,0),lay)
        text(im,'الأربع ٩ بالليل',y0+bh/2,L(76),(10,8,18),a)
    text(im,'تابعنا عشان ماتفوتكش',1780,C(44),(255,255,255),ease((t-1.0)/0.4))
    return im
plan=[(segA,3.0),(segCards,CARD_T*len(cards)),(segD,2.6)]
ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-pix_fmt','yuv420p','-crf','19','body.mp4'],stdin=subprocess.PIPE)
for fn,dur in plan:
    for i in range(int(dur*FPS)): ff.stdin.write(fn(i/FPS).tobytes())
ff.stdin.close(); ff.wait()
tot=sum(d for _,d in plan)+3.5
# placeholder 8-bit bed
sr=48000; n=int(sr*tot); a=np.zeros(n)
notes=[62,65,67,69,70,69,67,65]; beat=60/84/2
def sq(f,st,du,g):
    m=int(sr*du); t=np.arange(m)/sr; w=np.sign(np.sin(2*np.pi*f*t))*g*np.exp(-t*4)
    i=int(sr*st); a[i:i+m]+=w[:max(0,n-i)][:m]
k=0; t=0.0
while t<tot-3.5:
    sq(440*2**((notes[k%8]-69)/12),t,beat*0.9,0.06)
    if k%4==0: sq(440*2**((notes[0]-12-69)/12),t,beat*3.5,0.05)
    k+=1; t+=beat
fade=np.ones(n); fe=int(sr*(tot-3.5)); fade[fe-int(sr*0.6):fe]=np.linspace(1,0,int(sr*0.6)); fade[fe:]=0; a*=fade
import wave; s=(np.stack([a,a],1).clip(-1,1)*32767).astype('<i2')
w=wave.open('bed.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes(s.tobytes())
print(tot)
