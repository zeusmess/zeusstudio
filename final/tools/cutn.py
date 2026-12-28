import json,re,numpy as np
from scipy.io import wavfile
src=open('vo.py').read().split('P={')[0]; exec(src)
D=[5.28,2.76,3.32,2.72,3.76,3.28,3.6,2.88,3.92,5.28,2.96,2.96,2.72,3.28,3,2.2,4.8,2.4,3.48,5.24,5.12,3.28,3.04,2.48,4.24,2.88,2.08,4.24,2.56,4.24,3.6]
x=ff(['-i','vo2/narr.mp3']); t=0; out={}; J=[]
for (nid,line),d in zip(json.load(open('narration.json')),D):
    a=trim(x[int(t*SR):int((t+d)*SR)]); t+=d
    if nid[:2] in ('07','10'): a=trim(filt(a,'rubberband=pitch=1.15:pitchq=quality'))
    a=level(a); wavfile.write(f'vo2/n/{nid}.wav',SR,(np.clip(a,-1,1)*32767).astype('i2')); out[nid]=[round(len(a)/SR,3)]; J.append((f'vo2/n/{nid}.wav',0,9,line))
json.dump(out,open('narr.json','w')); json.dump(J,open('j3.json','w'),ensure_ascii=False); print(out)
