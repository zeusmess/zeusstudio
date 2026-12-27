/* Offline browser capture with resumable encoded chunks. Run from the repo root. */
const { chromium }=require('playwright'),fs=require('fs'),path=require('path'),{spawn,execFileSync}=require('child_process'),{once}=require('events');
const root=path.resolve(__dirname,'../..'),read=f=>fs.readFileSync(path.join(root,f),'utf8');
const [slug,mode='full']=process.argv.slice(2), hara=slug.startsWith('ep');
const dir=path.join(process.env.WORK||'/tmp/studio',slug);
fs.mkdirSync(dir,{recursive:true});
const cfg=JSON.parse(read(hara?'../page5/episodes/'+slug+'.json':'episodes/'+slug+'.json'));
cfg.proj={fps:30,frames:{1:{}}};
const out=name=>path.join(dir,name);
const nm=f=>path.join(root,'node_modules',f);
async function start(){
 const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,
 args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--disable-accelerated-2d-canvas','--disable-background-timer-throttling']});
 try {
 const p=await browser.newPage({viewport:{width:1080,height:1920}});
 p.on('pageerror',e=>console.error(e.message));p.on('console',m=>{if(m.type()==='error'||m.text().startsWith('captured'))console.error(m.text())});
 const routes={'/node_modules/three/build/three.module.js':nm('three/build/three.module.js'),'/blender/tex/earth.jpg':path.join(root,'blender/tex/earth.jpg')};
 let html='<meta charset="UTF-8"><canvas id="c" width="1080" height="1920"></canvas>';
 if(!hara) {
   html+=read('web3d/earth.html').replace('antialias:true','antialias:false').replace('anisotropy=16','anisotropy=4').replace('document.body.append(r.domElement);','').replace('window.ready=1;',()=>read('web3d/batch/space.js')+'\n'+(slug==='planets-1'?read('web3d/planets-proof.js').split('// Rotate the surface')[0]:'')+'\n'+read('web3d/batch/'+slug+'.js')+'\nwindow.ready=1;');
   for(const weight of [700,800,900]) for(const script of ['arabic','latin']){
     const font='cairo-'+script+'-'+weight+'-normal.woff2';
     routes['/'+font]=nm('@fontsource/cairo/files/'+font);
     html+='<style>@font-face{font-family:Cairo;font-weight:'+weight+';src:url(/'+font+');unicode-range:'+(script=='latin'?'U+0000-00FF,U+2000-206F':'U+0600-06FF,U+0750-077F,U+0870-08FF,U+FB50-FDFF,U+FE70-FEFF')+'}</style>';
   }
   routes['/mark.png']=path.join(dir,'mark.png');
   if(!fs.existsSync(out('mark.png'))){
     const wm=await browser.newPage({viewport:{width:1080,height:1920}});
     const source=read('watermark.mjs'), template=source.split('const html = `')[1].split('`;')[0];
     const font=f=>fs.readFileSync(nm('@fontsource/cairo/files/'+f)).toString('base64');
     const globe=fs.readFileSync(path.join(root,'logos/G.png')).toString('base64');
     const body=template.replaceAll('${W}',1080).replaceAll('${H}',1920).replace('${name}','Geo عربي').replace('${globe}',globe)
        .replace(/\$\{font\('([^']+)'\)\}/g,(_,f)=>font(f)).replace(/\$\{LAND [^}]+ : '([^']+)'\}/,'$1');
     await wm.setContent(body);await wm.evaluate(()=>document.fonts.ready);
     await wm.screenshot({path:out('mark.png'),omitBackground:true});await wm.close();
   }
 }else{
   for(const file of fs.readdirSync(out('assets')))routes['/'+file]=out('assets/'+file);
   for(const font of ['Cairo-Black','Lalezar']){
    routes['/'+font+'.ttf']=path.join(root,'../page5/assets/fonts/'+font+'.ttf');
    html+='<style>@font-face{font-family:'+font.split('-')[0]+';src:url(/'+font+'.ttf)}</style>';
   }
 }
 await p.addInitScript(data=>{window.__CFG=data},cfg);
 const http=require('http');
 let stream;
 const server=http.createServer((req,res)=>{
   if(req.method==='GET'){
     if(req.url==='/'){res.setHeader('Content-Type','text/html');res.end(html);return}
     const f=routes[req.url];
     if(!f){res.writeHead(404);res.end();return}
     if(f.endsWith('.js'))res.setHeader('Content-Type','text/javascript');
     fs.createReadStream(f).pipe(res);return
   }
   if(req.method!=='POST'||req.url!=='/frame'||req.headers.origin!=='http://127.0.0.1:'+server.address().port){res.writeHead(403);res.end();return}
   const chunks=[];req.on('data',v=>chunks.push(v));req.on('end',()=>{
    if(stream.write(Buffer.concat(chunks)))res.end();else stream.once('drain',()=>res.end())
   })
 });
 server.listen(0,'127.0.0.1');await once(server,'listening');server.unref();
 await p.goto('http://127.0.0.1:'+server.address().port+'/');
 if(!hara){
   await p.waitForFunction(()=>window.ready);
   for (const f of ['d3/dist/d3.min.js','topojson-client/dist/topojson-client.min.js'])await p.addScriptTag({path:nm(f)});
   await p.evaluate(async data=>{
     window.__DATA=data;
     for(const w of [700,800,900])await document.fonts.load(w+' 46px Cairo','أبجد 123');
     window.mark=new Image();mark.src='/mark.png';await mark.decode();
     document.querySelector('#c').getContext('2d',{alpha:false,willReadFrequently:true});
   },Object.fromEntries(['countries','land'].map(k=>[k,JSON.parse(read('node_modules/world-atlas/'+k+'-50m.json'))])));
   // Fixed grain phase avoids spending the mobile bitrate on flickering noise.
   await p.addScriptTag({path:path.join(root,'common.js')});
   await p.evaluate(()=>{const post=G.post;G.post=()=>post(0)});
   await p.addScriptTag({path:path.join(root,'scenes/geo3d.js')});
   await p.addScriptTag({path:path.join(__dirname,'beats.js')});
   await p.evaluate(()=>{
     let prev=-1;
     const frame=document.createElement('canvas');frame.width=1080;frame.height=1920;
     const bgContext=frame.getContext('2d',{alpha:false,willReadFrequently:true});
     window.paint=t=>{
       const at=stageTime(t,__CFG.slug);
       if(at!==prev) {
         bg(at);bgContext.drawImage(__BG3D,0,0);prev=at;
       }
       window.__BG3D=frame;SCENE.render(t);G.ctx.drawImage(mark,0,0)
     }
   });
   // Optional ep.timemap [[video, story], ...]: monotone cubic, so speed changes stay smooth.
   await p.evaluate(()=>{
     const T=__CFG.timemap;window.story=t=>t;if(!T)return;
     const n=T.length,d=[],m=[];for(let i=0;i<n-1;i++)d.push((T[i+1][1]-T[i][1])/(T[i+1][0]-T[i][0]));
     m[0]=d[0];m[n-1]=d[n-2];for(let i=1;i<n-1;i++)m[i]=d[i-1]*d[i]<=0?0:2/(1/d[i-1]+1/d[i]);
     window.story=t=>{let i=T.findIndex(k=>k[0]>t);if(i<0)return T[n-1][1];i=Math.max(1,i)-1;
       const h=T[i+1][0]-T[i][0],u=(t-T[i][0])/h;
       return T[i][1]*(1+2*u)*(1-u)**2+h*m[i]*u*(1-u)**2+T[i+1][1]*u*u*(3-2*u)+h*m[i+1]*u*u*(u-1)};
     const draw=paint;window.paint=t=>draw(story(t));
   });
   const cues=await p.evaluate(()=>SCENE.cues);
   cues.push({t:41,k:'ding',g:.24});
   if(slug==='planets-1') [10.6,11.6,12.6,14.2,15.8,17.2,18.4].forEach((t,i)=>cues.push({t,k:'pop',f:800-70*i,g:.24}));
   if(slug==='nile-2')cues.push({t:16.8,k:'splash',g:.42});
   const len=cfg.vdur||41;
   if(cfg.timemap){const s=await p.evaluate(n=>Array.from({length:n*100+1},(_,i)=>story(i/100)),Math.ceil(len));for(const c of cues){const i=s.findIndex(x=>x>=c.t);c.t=i<0?len:i/100}}
   fs.writeFileSync(out('sounds.json'),JSON.stringify({duration:len+3,cues}));
 }else{
   await p.evaluate(async files=>{
    window.images={};
    await Promise.all(files.map(async f=>{const im=new Image();im.src='/'+f;await im.decode();images[f.split('.')[0]]=im}));
    for(const w of ['Lalezar','Cairo'])await document.fonts.load('52px '+w,'يوسف 123');
   },fs.readdirSync(out('assets')));
   await p.addScriptTag({path:path.join(root,'../page5/tools/animate.js')});
 }
 const get=async t=>Buffer.from(await p.evaluate(t=>{paint(t);return document.getElementById('c').toDataURL('image/jpeg',.965).split(',')[1]},t),'base64');
 const times=hara?cfg.shots.map(s=>s.t+1.5):[1.8,5.9,9.8,12,15.9,18.9,20.3,23.6,26,29,34.6,40.2];
 if(mode==='test'){
   let start=Date.now();
   for(const [i,t] of times.entries())fs.writeFileSync(out('test'+String(i).padStart(2,'0')+'.jpg'),await get(t));
   console.log('ms/frame',(Date.now()-start)/times.length);
   execFileSync('montage',[...times.map((_,i)=>out('test'+String(i).padStart(2,'0')+'.jpg')),'-tile','4x','-geometry','228x405+2+2',out('check.jpg')]);
   return;
 }
 const fps=Number(process.env.FPS||120), CH=fps*4, frames=Math.round((cfg.vdur||cfg.duration)*fps), parts=[];
 for(let a=0;a<frames;a+=CH){
   const dest=out('part'+a+'.mp4');parts.push(dest);
   if(fs.existsSync(dest)||fs.existsSync(dest+'.lock'))continue;fs.writeFileSync(dest+'.lock','');
   const start=Date.now();
   const proc=spawn('ffmpeg',('-hide_banner -loglevel error -y -filter_threads 1 -threads 1 -f image2pipe -framerate '+fps+' -c:v mjpeg -i - -an -vf scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p,setsar=1 -colorspace bt709 -color_trc bt709 -color_primaries bt709 -c:v libx264 -preset veryfast -threads 2 -crf '+(hara?'16':'17')+' -maxrate '+(hara?'12000k':'16000k')+' -bufsize 20000k -g '+fps*2+' -video_track_timescale 15360 '+dest+'.tmp.mp4').split(' '),{stdio:['pipe','ignore','inherit']});
   const closed=once(proc,'close');
   stream=proc.stdin;
   await p.evaluate(async([a,end,fps,port])=>{
    const canvas=document.querySelector('#c');
    // Reuse a JPEG only while both camera and every overlay are at rest.
    let sent,b; for(let i=a;i<end;i++){
     const t=story(i/fps),before=story((i-1)/fps);
     const changing=window.stageTime && (stageTime(t,__CFG.slug)!==stageTime(before,__CFG.slug) ||
       __CFG.events.some(e=>t>=e.t0-.08 && t<=(e.t1??42)+.1 &&
         (['ring','cta','icon','span'].includes(e.k)||t>=e.t1-.5||
          t<=e.t0+(e.count?(e.cdur??1.2)+.3:e.sub?1.18:.62))));
     if(!b||!window.stageTime||changing){
     paint(i/fps);
     b=await new Promise(done=>canvas.toBlob(done,'image/jpeg',.95));
     }
     if(sent&&!(await sent).ok)throw Error('capture');sent=fetch('http://127.0.0.1:'+port+'/frame',{method:'POST',body:b.slice(0,b.size,'')});

     if((i+1)%60===0||i===9)console.log('captured '+(i+1));
    }
    if(sent&&!(await sent).ok)throw Error('capture');
   },[a,Math.min(frames,a+CH),fps,server.address().port]);
   proc.stdin.end();if((await closed)[0]!==0)throw Error('ffmpeg');
   fs.renameSync(dest+'.tmp.mp4',dest);console.log(slug,a,(Date.now()-start)/1000);
 }
 fs.writeFileSync(out('parts.txt'),parts.map(f=>'file '+f).join('\n')+'\n');
 }finally{await browser.close()}
}
start().catch(e=>{console.error(e);process.exitCode=1});
