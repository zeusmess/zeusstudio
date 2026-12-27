const {chromium}=require('playwright'),{spawn}=require('child_process');(async()=>{
const d=process.argv[2],b=await chromium.launch(),p=await b.newPage({viewport:{width:1080,height:1920}});
await p.goto('file://'+d+'/card.html');await p.evaluate(()=>document.fonts.ready);
const f=spawn('ffmpeg',['-v','error','-y','-f','image2pipe','-framerate','120','-c:v','mjpeg','-i','-','-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p,setsar=1','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-c:v','libx264','-preset','veryfast','-crf','17','-g','240','-video_track_timescale','15360',process.argv[3]],{stdio:['pipe',1,2]});
for(let i=0;i<600;i++){await p.evaluate(t=>setT(t),i/120);const s=await p.screenshot({type:'jpeg',quality:96});if(!f.stdin.write(s))await new Promise(r=>f.stdin.once('drain',r))}
f.stdin.end();f.on('close',c=>{console.log('END',c);b.close()})})()
