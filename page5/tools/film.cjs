// Native Skia export of the same canvas timeline. npm install @napi-rs/canvas
const fs=require('node:fs'),path=require('node:path'),{spawn}=require('child_process'),{once}=require('events');
const {createCanvas,loadImage,GlobalFonts}=require('@napi-rs/canvas');
const slug=process.argv[2],test=process.argv[3]==='test',dir=path.join(process.env.WORK,slug),out=f=>path.join(dir,f);
const cfg=require('../episodes/'+slug+'.json');
const canvas=createCanvas(1080,1920);
for(const name of ['Cairo-Black','Lalezar'])GlobalFonts.registerFromPath(path.join(__dirname,'../assets/fonts',name+'.ttf'),name.split('-')[0]);
global.__CFG=cfg;global.document={querySelector:()=>canvas};global.images={};global.window=global;
(async()=>{
 for(const file of fs.readdirSync(out('assets')))images[file.split('.')[0]]=await loadImage(out('assets/'+file));
 require('./animate.js');
 if(test){
   let t=Date.now();
   for(let i=0;i<cfg.shots.length;i++){
    paint(cfg.shots[i].t+1.5);
    const sheet=createCanvas(216,384);sheet.getContext('2d').drawImage(canvas,0,0,216,384);
    fs.writeFileSync(out('test'+String(i).padStart(2,'0')+'.jpg'),sheet.toBuffer('image/jpeg',94));
   }
   console.log('ms/frame',(Date.now()-t)/cfg.shots.length);
   return;
 }
 const fps=Number(process.env.FPS||120),parts=[];
 const [from,to]=(process.env.PART||'0,999').split(',').map(Number);
 for(let a=0;a<cfg.duration;a+=10){
   const dest=out('part'+a*30+'.mp4');parts.push(dest);
   if(fs.existsSync(dest)||a<from||a>=to)continue;
   const start=Date.now();
   const proc=spawn('ffmpeg',('-loglevel error -y -filter_threads 1 -f rawvideo -pix_fmt rgba -s 1080x1920 -r '+fps+' -i - -an -vf scale=out_color_matrix=bt709,format=yuv420p,setsar=1 -colorspace bt709 -color_trc bt709 -color_primaries bt709 -c:v libx264 -preset veryfast -threads 2 -crf 17 -maxrate 12000k -bufsize 16000k -g '+fps*2+' -video_track_timescale 15360 '+dest+'.tmp.mp4').split(' '),{stdio:['pipe','ignore','inherit']});
   const closed=once(proc,'close');
   for(let i=a*fps;i<Math.min(cfg.duration,a+10)*fps;i++){
     paint(i/fps);
     if(!proc.stdin.write(canvas.data()))await once(proc.stdin,'drain');
   }
   proc.stdin.end();if((await closed)[0]!==0)throw Error('ffmpeg');
   fs.renameSync(dest+'.tmp.mp4',dest);console.log(slug,a,(Date.now()-start)/1000);
 }
 fs.writeFileSync(out('parts.txt'),parts.map(f=>'file '+f).join('\n')+'\n');
})().catch(e=>{console.error(e);process.exitCode=1});
