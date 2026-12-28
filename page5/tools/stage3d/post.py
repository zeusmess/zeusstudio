# bloom + volumetric light + colour grade for one plate
import sys,numpy as np
from PIL import Image,ImageFilter
R='/tmp/claude-0/s/983722786972/scratchpad/s6/pl/'; n,day=sys.argv[1],int(sys.argv[2]); im=Image.open(R+n+'.png').convert('RGB'); W,H=im.size; x=(np.asarray(im).astype('f')/255)**2.2
up=lambda a:np.dstack([np.asarray(Image.fromarray(a[...,c]).resize((W,H),Image.BICUBIC)) for c in range(3)])
fog=up(np.load(R+n+'_fog.npy').astype('f')); g=lambda a,r:np.dstack([np.asarray(Image.fromarray(a[...,c]).resize((W//4,H//4),Image.BILINEAR).filter(ImageFilter.GaussianBlur(r/4)).resize((W,H),Image.BICUBIC)) for c in range(3)]) if 0 else None
def blur(a,r):
    s=Image.fromarray((np.clip(a,0,1)*255).astype('u1')).resize((W//4,H//4),Image.BILINEAR).filter(ImageFilter.GaussianBlur(r/4)).resize((W,H),Image.BICUBIC); return np.asarray(s).astype('f')/255
fog=blur(fog,16)*({0:np.array([.30,.27,.30]),1:1,2:.45}[day]); x=1-(1-np.clip(x,0,1))*(1-np.clip(fog,0,.8))                                   # volumetrics
lum=x.max(-1,keepdims=True); hot=x*np.clip((lum-.62)/.38,0,1)**1.5; hot=hot*np.array([1,.80,.52]) if not day else hot*np.array([1,.93,.82])
k={0:.34,1:.22,2:.26}[day]; x=1-(1-x)*(1-np.clip(k*(blur(hot,14)*.6+blur(hot,48)*.8+blur(hot,130)*.9),0,.9))   # bloom, three radii
x=x if day==1 else x*(np.array([.80,.90,1.22]) if not day else np.array([.98,.99,1.06]));L0=x.min(-1,keepdims=True); hw=np.clip((L0-.42)/.35,0,1)*(0 if day==1 else 1 if not day else .8); x=x*(1-hw)+np.array([1.,.70,.26])*np.clip(L0*1.15,0,1.05)*hw;y=np.clip(x,0,1)**(1/2.2); L=y.mean(-1,keepdims=True)                                            # grade
sh=np.array([-.012,.004,.035]) if day else np.array([-.01,-.004,.04]); hi=np.array([.030,.012,-.028]); y=y+sh*(1-L)**2+hi*L**1.5
y=np.where(y<.5,2*y*y,1-2*(1-np.clip(y,0,1))**2)*.28+y*.72; L=y.mean(-1,keepdims=True); y=L+(y-L)*1.12
yy,xx=np.mgrid[:H,:W]; v=1-.20*np.clip(((xx/W-.5)**2*1.5+(yy/H-.5)**2)*2.2-.12,0,1)[...,None]
Image.fromarray((np.clip(y*v,0,1)*255).astype('u1')).save(R+n+'.jpg',quality=95,subsampling=0)
