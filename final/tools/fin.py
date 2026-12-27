"""usage: fin.py <slug>  -> out120/<name>.mp4 (120 fps master) + out60/<name>.mp4 (upload copy)"""
import sys,json,subprocess as sp,numpy as np,os
from scipy.io import wavfile
SR=48000; slug=sys.argv[1]; hara=slug.startswith('ep'); W='work/'+slug; os.makedirs('out120',exist_ok=True); os.makedirs('out60',exist_ok=True)
env=dict(os.environ,WORK=os.path.abspath('work'))
def run(*a,**k): return sp.run([str(x) for x in a],check=True,env=env,**k)
def ff(args,data=None): return np.frombuffer(run('ffmpeg','-v','error',*args,'-f','f32le','-ac','1','-ar',SR,'-',input=data,capture_output=True).stdout,np.float32).copy()
py='src/page5/.venv/bin/python'
if hara:
    dur=json.load(open(f'src/page5/episodes/{slug}.json'))['duration']; end='work/hara-end.mp4'; total=dur+5
    run(py,'src/page5/tools/foley.py',slug); vo=wavfile.read(f'vo/{slug}.wav')[1] if slug!='ep08' else None
    name={'ep06':'حارة-8بت-06-الدعوة','ep07':'حارة-8بت-07-إيجار-الشمس','ep08':'حارة-8بت-08-أسبوع-مع-كهرمان','ep09':'حارة-8بت-09-الرقم-الغلط','ep10':'حارة-8بت-10-جوابات-من-غير-إمضا'}[slug]
    parts=[f'part{a*30}.mp4' for a in range(0,int(dur),10)]
else:
    dur=41; total=44; end='work/geo-end.mp4'
    if not os.path.exists(end):
        run('ffmpeg','-v','error','-y','-loop',1,'-framerate',120,'-i','src/geo-videos/logos/endcard_v.png','-an','-t',3,'-vf','fade=in:st=0:d=0.27,scale=1080:1920:out_color_matrix=bt709,format=yuv420p,setsar=1','-c:v','libx264','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-crf',17,'-preset','veryfast','-g',240,'-video_track_timescale',15360,end)
    run(py,'src/geo-videos/sfx.py',W+'/sounds.json',W+'/sfx.wav',0)
    name={'planets-1':'جيو-07-الكواكب-بين-الأرض-والقمر','sky-1':'جيو-09-الفضاء-بيبدأ-فين','sun-1':'جيو-10-الشمس-قد-الأرض-كام-مرة','nile-2':'جيو-11-النيل-ونص-قطر-الأرض','sahara-1':'جيو-12-الصحراء-الكبرى-قد-إيه'}[slug]
    parts=[f'part{a}.mp4' for a in range(0,4920,480)]
    vo=np.zeros(total*SR,'f'); src=ff(['-i',f'vo/{slug}.mp3']); story=json.load(open(f'src/geo-videos/voice/scripts/{slug}.json'))['story']
    seg=json.load(open('vo/segs.json'))[slug]; cur=0
    for j,((t,_),(a,b)) in enumerate(zip(story,seg)):
        x=src[int(max(0,a-.04)*SR):int((b+.06)*SR)].copy(); n=600; x[:n]*=np.linspace(0,1,n); x[-n:]*=np.linspace(1,0,n)
        st=max(t,cur+.1); lim=story[j+1][0]-.08 if j+1<len(story) else 42.2
        k=min(1.13,max(1,len(x)/SR/max(.3,lim-st)))
        if k>1.005: x=ff(['-f','f32le','-ac',1,'-ar',SR,'-i','-','-af',f'atempo={k:.4f}'],x.tobytes())
        vo[int(st*SR):int(st*SR)+len(x)]+=x; cur=st+len(x)/SR; print(slug,j,f'plan {t} start {st:.2f} end {cur:.2f} tempo {k:.2f}')
    r=np.sqrt((vo[:len(vo)//960*960].reshape(-1,960)**2).mean(1)); act=r[r>r.max()*.15]; vo*=.11/np.sqrt((act**2).mean())
for p in parts: assert os.path.exists(W+'/'+p),('not rendered yet',p)
sr,fx=wavfile.read(W+'/sfx.wav'); assert sr==SR; fx=fx.astype('f')/32768; N=int(total*SR)
fit=lambda a:np.pad(a[:N],[(0,max(0,N-len(a)))]+[(0,0)]*(a.ndim-1)); fx=fit(fx)
if vo is not None:
    vo=fit(vo); h=480; e=(np.abs(vo[:N//h*h]).reshape(-1,h).max(1)>.02).astype(float); d=np.convolve(e,np.ones(35)/35,'same'); d=np.clip(d*2,0,1)
    g=np.interp(np.arange(N),np.arange(len(d))*h+h/2,1-.6*d)[:,None]
    # effects sit about 12 dB under the voice while someone speaks
    fr=np.sqrt((fx**2).mean()); fx=fx*(.05/fr)*g; mix=fx+vo[:,None]*1.0
else: mix=fx
wavfile.write(W+'/mix.wav',SR,(mix/max(1,np.abs(mix).max()/.98)).astype('f'))
ln='loudnorm=I=%s:TP=-1.5:LRA=11'%(-14 if vo is not None else -16)
o=run('ffmpeg','-hide_banner','-i',W+'/mix.wav','-af',ln+':print_format=json','-f','null','-',capture_output=True,text=True).stderr; m=json.loads(o[o.rindex('{'):])
ln+=f":measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,aresample=48000"
open(W+'/all.txt','w').write(''.join(f"file '{os.path.abspath(W+'/'+p)}'\n" for p in parts)+f"file '{os.path.abspath(end)}'\n")
m1=f'out120/{name}.mp4'
run('ffmpeg','-v','error','-y','-f','concat','-safe',0,'-i',W+'/all.txt','-i',W+'/mix.wav','-map','0:v','-map','1:a','-c:v','copy','-af',ln,'-c:a','aac','-b:a','192k','-movflags','+faststart',m1)
run('ffmpeg','-v','error','-y','-i',m1,'-vf','fps=60','-c:v','libx264','-preset','veryfast','-crf',18,'-maxrate','12M','-bufsize','16M','-g',120,'-pix_fmt','yuv420p','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-c:a','copy','-movflags','+faststart',f'out60/{name}.mp4')
for f in (m1,f'out60/{name}.mp4'):
    print(f,run('ffprobe','-v','error','-show_entries','stream=codec_name,avg_frame_rate,nb_frames,duration:format=size','-of','csv=p=0',f,capture_output=True,text=True).stdout.replace('\n',' '),'want',total)
    n=int(run('ffprobe','-v','error','-select_streams','v','-show_entries','stream=nb_frames','-of','csv=p=0',f,capture_output=True,text=True).stdout.strip(',\n ')); assert n==round(total*(120 if '120' in f else 60)),(n,total)
