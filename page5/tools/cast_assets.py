"""Cache the existing cast in acting poses for the browser compositor."""
import os,sys
from pathlib import Path
from PIL import Image
import numpy as np
import ep1,ep2,ep3,ep4,ep5,epkit as K,trailer2
from trailer import layer
from characters import kahraman
from craft2 import lit_sprite
root=Path(os.getenv('WORK','/tmp/studio'))
cache=root/'cast'
cache.mkdir(exist_ok=True,parents=True)
def save(name,im):
    im.save(cache/(name+'.png'),compress_level=2)
def make():
    for key,value in dict(cafe=ep2.cafe_room(),shop=ep4.shop_bg(True),pharmacy=ep3.pharmacy_bg(),room=ep5.flat_bg(True,True),dayroom=ep5.flat_bg(),roof=ep3.roof_bg(),end=ep5.end_bg(),table=ep1.table_front(),eye=trailer2.creator_eye(),wink=trailer2.creator_eye(True),handle=ep5.handle_img(),chair=ep5.shawl_chair(),iron=ep4.foot_iron()).items():
        if key in ['cafe','shop','roof']:
            bg=Image.new('RGBA',value.size,(30,19,38,255));bg.alpha_composite(value);value=bg
        save(key,value)
    for day in ['night','day']:
        im=Image.open(ep5.ROOT/('assets/world/alley_'+day+'.png')).convert('RGBA')
        a=np.array(im)
        red=(a[:,:,0]>176)&(a[:,:,1]<70)&(a[:,:,2]<112)
        a[red,:3]=(242,172,55)
        save(day,Image.fromarray(a))
    for blink in (0,1):
        save('cat'+str(blink),layer(600,600,lambda c:(c.at(265,565,2.6),kahraman(c,blink))))
    for who in 'dybnws':
        for expr in ['neutral','smile','sad','shock','angry','cry']:
            if expr in ('shock','angry','cry') and who not in 'ybnd':continue
            for state in ['rest','talk','blink']:
                if who=='s' and state=='talk':continue
                key=who+'_'+expr+'_'+state
                if (cache/(key+'.png')).exists():continue
                im=K.bust(who,expr,.71 if state=='talk' else 0.,float(state=='blink'),.48 if who in 'bdy' else -.5)
                fr=Image.new('RGBA',im.size)
                lit_sprite(fr,im)
                save(key,fr)
                K.bust.cache_clear()
        print(who,flush=True)
if __name__=='__main__':make()
