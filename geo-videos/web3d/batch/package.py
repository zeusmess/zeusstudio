"""Validate a finished master and extract a thumbnail and QC comparison."""
from pathlib import Path
import subprocess as sp, os, sys, json
from PIL import Image
root=Path(__file__).resolve().parents[3]
slug=sys.argv[1]
hara=slug.startswith('ep')
name='hara-'+slug[2:] if hara else 'geo-'+slug
dst=root/'deliver'
d=Path(os.environ['WORK'])/slug
src=dst/(name+'.mp4')
if os.getenv('REVIEW_ORIGINAL') and (d.parent/'masters'/src.name).exists():
    src=d.parent/'masters'/src.name
data=json.loads(sp.check_output(['ffprobe','-v','error','-of','json','-show_streams','-show_format',src]))
video,audio=data['streams']
assert video['width']==1080 and video['height']==1920 and video['r_frame_rate']=='30/1' and video['codec_name']=='h264'
assert audio['codec_name']=='aac' and audio['channels']==2
assert src.stat().st_size<45000000
end=float(video['duration'])
expected=json.loads((root/'page5/episodes'/f'{slug}.json').read_text())['duration']+5 if hara else 44
assert abs(end-expected)<.04 and abs(end-float(audio['duration']))<.06,(end,expected,audio['duration'])
def frame(src,t,out,width):
    sp.run(['ffmpeg','-loglevel','error','-y','-threads','1','-filter_threads','1','-ss',str(t),'-i',src,'-frames:v','1','-vf','scale='+str(width)+':-2:flags=lanczos','-q:v','2',out],check=True)
frame(src,1.58,dst/(name+'.jpg'),1080)
if hara:
    frame(root/'page5/out/ep05_sab3_da2ayeq.mp4',13.73,d/'ref.jpg',216)
    ref=Image.open(d/'ref.jpg')
else:
    ref=Image.open(root/'geo-videos/web3d/compare_blender_left_web_right.jpg').crop((558,0,1098,960)).resize((216,384))
times=([1.54,6.1,11,16,21,26,32,38,42,47,51,55,60,end-11.2,end-6.8,end-2] if hara else [1.6,5.8,7.2,9.8,11.3,14,16.8,19,21,23,26,28,31,35,37,40,42])
if slug=='ep10':
    # Sample inside the cuts, away from the brief amber transitions.
    times=[1.55,4.2,8,11.5,16,21,25,30,34,38,42,46,55,65,70,74,79]
board=Image.new('RGB',(6*220,3*388),'#100f22')
board.paste(ref,(2,2))
for i,t in enumerate(times,1):
    frame(src,t,d/'review.jpg',216)
    with Image.open(d/'review.jpg') as img:board.paste(img,(i%6*220+2,i//6*388+2))
board.save(dst/(name+'-check.jpg'),quality=90)
print(name,end,src.stat().st_size,'OK')
