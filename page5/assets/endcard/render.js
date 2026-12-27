const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
await p.goto('file://'+process.argv[2]+'/card.html');await p.evaluate(()=>document.fonts.ready);
const N=150;for(let i=0;i<N;i++){await p.evaluate(t=>setT(t),i/30);await p.screenshot({path:`${process.argv[2]}/frames/${String(i).padStart(3,'0')}.png`});}
await b.close();})();
