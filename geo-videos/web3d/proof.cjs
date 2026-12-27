// One offline WebGL capture. No HTTP listener or changes to the series renderer.
const {chromium}=require('playwright');
const fs=require('node:fs'), path=require('node:path');
const read=file=>fs.readFileSync(path.join(__dirname,file),'utf8');
const html=read('earth.html').replace('window.ready=1;',()=>read('planets-proof.js')+'\nwindow.ready=1;');
const assets={
  '/node_modules/three/build/three.module.js':'../node_modules/three/build/three.module.js',
  '/blender/tex/earth.jpg':'../blender/tex/earth.jpg'
};
(async()=>{
  const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,
    args:['--use-angle=swiftshader','--enable-unsafe-swiftshader']});
  const errors=[];
  try {
    const page=await browser.newPage();
    page.on('pageerror',e=>errors.push(e.message));
    page.on('console',m=>{if(m.type()==='error') errors.push(m.text())});
    await page.route('**/*',route=>{
      const url=new URL(route.request().url());
      if(url.pathname==='/') return route.fulfill({contentType:'text/html',body:html});
      const file=assets[url.pathname];
      return file ? route.fulfill({path:path.join(__dirname,file)}) : route.abort();
    });
    await page.goto('http://proof.local/');
    await page.waitForFunction(()=>window.ready,null,{timeout:15000});
    const data=await page.evaluate(()=>document.querySelector('canvas').toDataURL('image/png'));
    fs.writeFileSync(process.argv[2],Buffer.from(data.split(',')[1],'base64'));
  } finally {
    await browser.close();
    if(errors.length) throw Error(errors.join('\n'));
  }
})()
