"""usage: fin2.py <slug> <name>: retimed Geo episode = voice + soft bed + effects"""
import sys,json,subprocess as sp,numpy as np,os,glob,re
from scipy.io import wavfile
SR=48000; slug,name=sys.argv[1:3]; W='work2/'+slug; os.makedirs('out2',exist_ok=True)
def run(*a,**k): return sp.run([str(x) for x in a],check=True,**k)
def ff(f,ch): return np.frombuffer(run('ffmpeg','-v','error','-i',f,'-f','f32le','-ac',ch,'-ar',SR,'-',capture_output=True).stdout,np.float32).copy().reshape(-1,ch)
py='src/page5/.venv/bin/python'; c=json.load(open(f'src/geo-videos/episodes/{slug}.json')); total=c['vdur']+3; N=round(total*SR)
run(py,'src/geo-videos/sfx.py',W+'/sounds.json',W+'/sfx.wav',0); run(py,'src/geo-videos/voice/music.py',total,W+'/bed.wav',7)
fit=lambda a:np.pad(a[:N],((0,max(0,N-len(a))),(0,0)))
fx=fit(ff(W+'/sfx.wav',2)); bed=fit(ff(W+'/bed.wav',2)); v=ff(f'vo2/{slug}.mp3',1); v=np.concatenate([np.zeros((int(.12*SR),1),'f'),v]); v=fit(v)
rms=lambda a:np.sqrt((a**2).mean())
act=np.sqrt((v[:N//960*960,0].reshape(-1,960)**2).mean(1)); v*=.13/rms(act[act>act.max()*.15])
e=(np.abs(v[:N//480*480,0]).reshape(-1,480).max(1)>.02).astype(float); d=np.clip(np.convolve(e,np.ones(35)/35,'same')*2,0,1); g=np.interp(np.arange(N),np.arange(len(d))*480+240,d)[:,None]
fade=np.ones((N,1)); fade[-int(.8*SR):,0]=np.linspace(1,0,int(.8*SR))
mix=v+fx*(.034/rms(fx))*(1-.5*g)+bed*(.03/rms(bed))*(1-.45*g)*fade
wavfile.write(W+'/mix.wav',SR,(mix/max(1,np.abs(mix).max()/.98)).astype('f'))
ln='loudnorm=I=-14:TP=-1.5:LRA=11'; o=run('ffmpeg','-hide_banner','-i',W+'/mix.wav','-af',ln+':print_format=json','-f','null','-',capture_output=True,text=True).stderr; m=json.loads(o[o.rindex('{'):])
ln+=f":measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,aresample=48000"
parts=sorted([p for p in glob.glob(W+'/part*.mp4') if 'tmp' not in p],key=lambda p:int(re.findall(r'part(\d+)',p)[0]))
open(W+'/all.txt','w').write(''.join(f"file '{os.path.abspath(p)}'\n" for p in parts+['work/geo-end.mp4']))
o=f'out2/{name}.mp4'; run('ffmpeg','-v','error','-y','-f','concat','-safe',0,'-i',W+'/all.txt','-i',W+'/mix.wav','-map','0:v','-map','1:a','-c:v','copy','-af',ln,'-c:a','aac','-b:a','192k','-movflags','+faststart',o)
r=run('ffprobe','-v','error','-show_entries','stream=codec_name,avg_frame_rate,nb_frames,duration','-of','csv=p=0',o,capture_output=True,text=True).stdout; print(r); assert f'{round(total*120)}' in r,total
