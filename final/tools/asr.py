import sys,subprocess,numpy as np,torch,re,difflib,json
from transformers import pipeline
torch.set_num_threads(3)
p=pipeline('automatic-speech-recognition','oddadmix/whisper-large-v3-turbo-arabic-dialectal-v2',torch_dtype=torch.float32)
def norm(s):
    s=re.sub(r'[\u064b-\u0652«»…!؟،.,:?]',' ',s); s=re.sub('[أإآ]','ا',s).replace('ى','ي').replace('ة','ه'); return ' '.join(s.split())
for f,a,b,txt in json.load(open(sys.argv[1])):
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-ss',str(max(0,a)),'-t',str(b-a),'-i',f,'-f','f32le','-ac','1','-ar','16000','-'],capture_output=True).stdout,np.float32).copy()
    h=p({'raw':x,'sampling_rate':16000},generate_kwargs={'language':'arabic','task':'transcribe'})['text'].strip()
    r=difflib.SequenceMatcher(None,norm(txt),norm(h)).ratio()
    print(f"{'  ' if r>.86 else '??'} {r:.2f} | {txt} | {h}",flush=True)
