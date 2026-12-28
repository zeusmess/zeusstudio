"""The original characters, whole: same drawing calls, same order, same finish as episodes 6-10."""
import sys,json,os
sys.path.insert(0,'/tmp/claude-0/s/983722786972/scratchpad/src/page5/tools')
import characters as ch, shaqqa6 as sh, style
from style import Canvas
from craft2 import lit_sprite
from PIL import Image,ImageDraw,ImageChops
W,H,CX,CY=440,900,220,250
RG={'y':(ch,'youssef',1.),'b':(ch,'barai',1.),'n':(ch,'nawara',.8),'d':(ch,'dahshan',1.),'w':(ch,'wanas',.95),'s':(ch,'shehata',.95),'q':(sh,'qadariya',.97),'a':(sh,'maati',1.),'g':(sh,'ghareeb',.97)}
def draw(w,part,**k):
    m,n,_=RG[w]; s=style.S; c=Canvas(W,H,(0,0,0)); c.img=Image.new('RGBA',(W*s,H*s),(0,0,0,0)); c.d=ImageDraw.Draw(c.img,'RGBA'); c.at(CX,CY,1.); hn=n+'_head'; hd=getattr(m,hn)
    if part!='head':
        setattr(m,hn,lambda *a,**q:None); getattr(m,n+'_body')(c); setattr(m,hn,hd)
    if part!='body': hd(c,k.get('e','neutral'),k.get('b',0),k.get('m',0),k.get('l',0))
    return c.img.resize((W*2,H*2),Image.LANCZOS)
def lit(im): o=Image.new('RGBA',im.size); lit_sprite(o,im,5); return o
def head(w,**k):                                   # lit together with the body, then cut out by the head's own shape
    h=draw(w,'head',**k); full=Image.new('RGBA',h.size); full.alpha_composite(BODY.setdefault(w,draw(w,'body'))); full.alpha_composite(h); f=lit(full); f.putalpha(h.getchannel('A')); return f
BODY={}; meta=json.load(open('wh/meta.json')) if os.path.exists('wh/meta.json') else {}; os.makedirs('wh',exist_ok=True)
def save(n,im):
    b=im.getbbox(); b=(max(0,b[0]-4),max(0,b[1]-4),min(im.width,b[2]+4),min(im.height,b[3]+4)); im.crop(b).save(f'wh/{n}.png'); meta[n]=[b[0]/2-CX,b[1]/2-CY,b[2]/2-CX,b[3]/2-CY]
for w in sys.argv[1]:
    save(w+'_body',lit(draw(w,'body')))
    for e in('neutral','smile','sad','shock','angry'):
        for l in(-6,0,6):
            for b,m in((0,0),(0,3),(0,6),(0,10),(6,0),(10,0)): save(f'{w}_{e}_{l}_{b}_{m}',head(w,e=e,l=l/10,b=b/10,m=m/10))
json.dump(meta,open('wh/meta.json','w'))
if 'chk' in sys.argv:                               # proof: body + head equals the original figure
    for w in sys.argv[1]:
        a=lit(draw(w,'all')); b=Image.new('RGBA',a.size); b.alpha_composite(lit(BODY[w])); b.alpha_composite(head(w)); d=ImageChops.difference(a.convert('RGB'),b.convert('RGB')).convert('L'); print(w,'mean difference',sum(i*v for i,v in enumerate(d.histogram()))/(d.width*d.height))
