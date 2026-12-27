import json,subprocess as sp,numpy as np,os
from scipy.io import wavfile
SR=48000
A=[(0,3.28),(3.28,2.8),(6.08,3.52),(9.6,1.88),(11.48,3.88),(15.36,2.32),(17.68,2.64),(20.32,2.64),(22.96,1.76),(24.72,2.16),(26.88,3.76),(30.64,1.12),(31.76,2.88),(34.64,2.08),(36.72,1.92),(38.64,2.32),(40.96,2.08),(43.04,2.08),(45.12,1.36),(46.48,2.8),(49.28,2.88),(52.16,2.08),(54.24,2.16),(56.4,3.52),(59.92,2.48)]
B=[(0,2.64),(2.64,2.8),(5.44,2.72),(8.16,3.52),(11.68,3.6),(15.28,1.44),(16.72,2.4),(19.12,1.92),(21.04,2.4),(23.44,3.04),(26.48,1.04),(27.52,2.48),(30,3.28),(33.28,2.8),(36.08,2.48),(38.56,2.64),(41.2,2.96),(44.16,2.4),(46.56,2.32),(48.88,2.48),(51.36,2.96),(54.32,1.76)]
def ff(args,data=None):
    return np.frombuffer(sp.run(['ffmpeg','-v','error']+args+['-f','f32le','-ac','1','-ar',str(SR),'-'],input=data,capture_output=True,check=True).stdout,np.float32).copy()
def filt(a,f): return ff(['-f','f32le','-ac','1','-ar',str(SR),'-i','-','-af',f],a.astype('f').tobytes())
def rms(a,h): n=len(a)//h; return np.sqrt((a[:n*h].reshape(n,h)**2).mean(1)+1e-12)
def trim(a):
    r=rms(a,480); on=np.where(r>r.max()*.035)[0]
    a=a[max(0,on[0]-3)*480:(on[-1]+7)*480].copy(); n=480; a[:n]*=np.linspace(0,1,n); a[-n:]*=np.linspace(1,0,n); return a
def level(a):   # equal loudness per line
    r=rms(a,960); act=r[r>r.max()*.15]; return a*(.11/np.sqrt((act**2).mean()))
P={'y':1,'b':.93,'d':.86,'n':1.15,'w':1}
src={'A':ff(['-i','vo/haraA.mp3']),'B':ff(['-i','vo/haraB.mp3'])}
jobs=[(6,'A',0),(9,'A',13),(7,'B',0),(10,'B',12)]
for ep,s,off in jobs:
    f=f'src/page5/episodes/ep{ep:02d}.json'; c=json.load(open(f)); L=[x for x in c['shots'] if x.get('line')]
    T=(A if s=='A' else B); tot=np.zeros(int((c['duration']+5)*SR),'f'); os.makedirs(f'src/page5/assets/vo/ep{ep:02d}',exist_ok=True)
    for i,x in enumerate(L):
        t0,d=T[off+i]; a=trim(src[s][int(t0*SR):int((t0+d)*SR)]); k=P[x['who']]
        if k!=1: a=filt(a,f'rubberband=pitch={k}:pitchq=quality')
        a=level(trim(a)); j=c['shots'].index(x); slot=c['shots'][j+1]['t']-x['t']-.5
        tp=max(1,len(a)/SR/slot)
        if tp>1: a=filt(a,f'atempo={tp:.3f}')
        st=x['t']+.3; tot[int(st*SR):int(st*SR)+len(a)]+=a
        h=SR//60; r=rms(a,h); loc=np.convolve(r,np.ones(15)/15,'same'); m=(r>.028)&(r>.82*loc)
        # keep every open/closed state at least 3/60 s
        m=m.astype(int); 
        q=0
        while q<len(m):
            e=q
            while e<len(m) and m[e]==m[q]: e+=1
            if e-q<3 and e<len(m): m[q:q+3]=m[q]; e=min(q+3,len(m))
            q=e
        x['voice']=[round(st,3),round(st+len(a)/SR,3),''.join(map(str,m))]
        wavfile.write(f"src/page5/assets/vo/ep{ep:02d}/{x['fid']}.wav",SR,(np.clip(a,-1,1)*32767).astype('i2'))
        print(ep,x['fid'],x['who'],f'{len(a)/SR:.2f}s slot {slot:.1f} tempo {tp:.2f} open {m.mean():.2f}',x['line'])
    json.dump(c,open(f,'w'),ensure_ascii=False,indent=2); wavfile.write(f'vo/ep{ep:02d}.wav',SR,tot)
