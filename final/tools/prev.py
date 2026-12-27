import sys,json,subprocess as sp,numpy as np,os
from scipy.io import wavfile
SR=48000;e=sys.argv[1];W=f'{os.environ["WORK"]}/{e}';c=json.load(open(f'src/page5/episodes/{e}.json'));N=int((c['duration']+5)*SR)
fps=os.environ['FPS'];out=sys.argv[2]
sp.run(['src/page5/.venv/bin/python','src/page5/tools/foley.py',e],check=True)
fx=wavfile.read(W+'/sfx.wav')[1].astype('f')/32768; fx=np.pad(fx[:N],((0,max(0,N-len(fx))),(0,0))); vo=np.zeros(N,'f')
for s in c['shots']:
    f=f"src/page5/assets/vo/{e}/{s['fid']}.wav" if s.get('fid') else f"vo2/n/{s['nid']}.wav" if s.get('nid') else None
    if f and os.path.exists(f):
        a=wavfile.read(f)[1].astype('f')/32768; i=int(s['voice'][0]*SR); vo[i:i+len(a)]+=a
h=480;q=(np.abs(vo[:N//h*h]).reshape(-1,h).max(1)>.02).astype(float);d=np.clip(np.convolve(q,np.ones(35)/35,'same')*2,0,1);g=np.interp(np.arange(N),np.arange(len(d))*h+h/2,1-.6*d)[:,None]
mix=vo[:,None]+fx*(.05/np.sqrt((fx**2).mean()))*g; wavfile.write(W+'/mix.wav',SR,(mix/max(1,abs(mix).max()/.98)).astype('f'))
parts=[f'{W}/part{a*30}.mp4' for a in range(0,int(np.ceil(c['duration'])),10) if a<c['duration']]; assert all(map(os.path.exists,parts)),parts
open(W+'/all.txt','w').write(''.join(f"file '{p}'\n" for p in parts))
sp.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',W+'/all.txt','-i',os.path.abspath('work/hara-end.mp4'),'-i',W+'/mix.wav','-filter_complex',f'[1:v]fps={fps}[e];[0:v]fps={fps}[m];[m][e]concat=n=2:v=1[v]','-map','[v]','-map','2:a','-af','loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-c:a','aac','-b:a','192k','-movflags','+faststart',out],check=True)
print(out,sp.run(['ffprobe','-v','error','-show_entries','stream=avg_frame_rate,nb_frames,duration','-of','csv=p=0',out],capture_output=True,text=True).stdout.split(),'want',c['duration']+5)
