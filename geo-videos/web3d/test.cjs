const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');
const sv=http.createServer((q,r)=>{const f=path.join(__dirname,'..',q.url);try{r.setHeader('content-type',f.endsWith('.js')?'text/javascript':f.endsWith('.html')?'text/html':'image/jpeg');r.end(fs.readFileSync(f))}catch{r.statusCode=404;r.end()}}).listen(8123);
(async()=>{const b=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader']});const p=await b.newPage({viewport:{width:1080,height:1920}});p.on('console',m=>console.log(m.text().slice(0,300)));p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('http://localhost:8123/web3d/earth.html');await p.waitForFunction('window.ready',{timeout:20000});
let t=Date.now(),N=12;for(let i=0;i<N;i++){const a=i*.01;await p.evaluate(a=>draw([12.408*Math.cos(a)-6.122*Math.sin(a),6.122*Math.cos(a)+12.408*Math.sin(a),7.873],[0+11.651,5.7505,7.3356],55.8,[.3467,.6005,.7206]),a);const u=await p.screenshot({type:'jpeg',quality:93});if(i==0)fs.writeFileSync(path.join(__dirname,'test.jpg'),u);}
console.log('sec/frame',(Date.now()-t)/N/1000);await b.close();sv.close()})();
