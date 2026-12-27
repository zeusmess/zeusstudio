import json
f='src/geo-videos/episodes/planets-1.json';c=json.load(open(f))
L=.12 # lead-in before the first word
c['timemap']=[[0,0],[5.72+L,4.5],[11.3+L,10.2],[12.05+L,10.6],[12.8+L,11.6],[13.55+L,12.6],[14.4+L,13.8],[15.2+L,14.2],[16.4+L,15.8],[17.0+L,17.2],[17.72+L,18.4],[18.55+L,19.6],[20.3+L,21.5],[22.45+L,27.0],[26.75+L,37.2],[30.3,40.9]]
c['vdur']=30.3
json.dump(c,open(f,'w'),ensure_ascii=False,indent=2)
f='src/geo-videos/web3d/batch/render.cjs';s=open(f).read()
if 'timemap' not in s:
    r=[("   const cues=await p.evaluate(()=>SCENE.cues);","""   // Optional ep.timemap [[video, story], ...]: monotone cubic, so speed changes stay smooth.
   await p.evaluate(()=>{
     const T=__CFG.timemap;window.story=t=>t;if(!T)return;
     const n=T.length,d=[],m=[];for(let i=0;i<n-1;i++)d.push((T[i+1][1]-T[i][1])/(T[i+1][0]-T[i][0]));
     m[0]=d[0];m[n-1]=d[n-2];for(let i=1;i<n-1;i++)m[i]=d[i-1]*d[i]<=0?0:2/(1/d[i-1]+1/d[i]);
     window.story=t=>{let i=T.findIndex(k=>k[0]>t);if(i<0)return T[n-1][1];i=Math.max(1,i)-1;
       const h=T[i+1][0]-T[i][0],u=(t-T[i][0])/h;
       return T[i][1]*(1+2*u)*(1-u)**2+h*m[i]*u*(1-u)**2+T[i+1][1]*u*u*(3-2*u)+h*m[i+1]*u*u*(u-1)};
     const draw=paint;window.paint=t=>draw(story(t));
   });
   const cues=await p.evaluate(()=>SCENE.cues);"""),
    ("   fs.writeFileSync(out('sounds.json'),JSON.stringify({duration:44,cues}));","""   const len=cfg.vdur||41;
   if(cfg.timemap){const s=await p.evaluate(n=>Array.from({length:n*100+1},(_,i)=>story(i/100)),Math.ceil(len));for(const c of cues){const i=s.findIndex(x=>x>=c.t);c.t=i<0?len:i/100}}
   fs.writeFileSync(out('sounds.json'),JSON.stringify({duration:len+3,cues}));"""),
    ("frames=Math.round(cfg.duration*fps)","frames=Math.round((cfg.vdur||cfg.duration)*fps)"),
    ("     const t=i/fps;\n","     const t=story(i/fps),before=story((i-1)/fps);\n"),
    ("stageTime(t-1/fps,__CFG.slug)","stageTime(before,__CFG.slug)")]
    for a,b in r: assert s.count(a)==1,a; s=s.replace(a,b)
    open(f,'w').write(s)
