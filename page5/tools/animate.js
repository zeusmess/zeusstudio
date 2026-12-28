// Canvas compositor. Coordinates refer to the original 1080 x 1920 stage.
const cv=document.querySelector('#c'),g=cv.getContext('2d',{alpha:false,willReadFrequently:true});
const cfg=__CFG,ep=cfg.episode,chars={y:['يوسف','#ffd666'],d:['عم دهشان','#f3c49b'],n:['نوّارة','#ffbe5a'],w:['وَنَس','#78f0c8'],b:['برعي','#d6b4ff'],m:['يوسف بيحكي','#8fe3ff'],q:['نوّارة بتحكي','#ffbe5a']};
const gold='#ffd666',white='#fff0be',red='#eb283c',ink='#171027',wood='#915537';
const {sin,cos,PI}=Math,cl=x=>Math.max(0,Math.min(1,x)),ease=x=>cl(x)**2*(3-2*cl(x));
function group(x,y,k,angle,draw){g.save();g.translate(x,y);g.scale(k,k);g.rotate(angle);draw();g.restore()}
function fade(a,draw){g.save();g.globalAlpha*=cl(a);draw();g.restore()}
function oval(x,y,w,h,c){g.beginPath();g.ellipse(x,y,w,h,0,0,PI*2);g.fillStyle=c;g.fill()}
function box(x,y,w,h,c,r=0){g.beginPath();g.roundRect(x,y,w,h,r);g.fillStyle=c;g.fill()}
function poly(pts,c){g.beginPath();for(let p of pts)g.lineTo(...p);g.closePath();g.fillStyle=c;g.fill()}
function line(x,y,u,v,c,w){g.strokeStyle=c;g.lineCap='round';g.lineWidth=w;g.beginPath();g.moveTo(x,y);g.lineTo(u,v);g.stroke()}
function glow(x,y,r,c){const h=g.createRadialGradient(x,y,0,x,y,r);h.addColorStop(0,c);h.addColorStop(1,'#ffbd5800');box(x-r,y-r,r*2,r*2,h)}
function img(key,x,y,k=1){let a=images[key];g.drawImage(a,x-a.width*k/2,y-a.height*k/2,a.width*k,a.height*k)}
function text(s,x,y,size,col=gold,max=900,font='Lalezar',shadow=true){
 if(font==='Lalezar')s=dots(s);
 g.font=size+'px '+font;g.direction='rtl';g.textAlign='center';g.textBaseline='middle';
 if(shadow){g.fillStyle='#110c23ae';g.fillText(s,x+3,y+6,max)}
 g.fillStyle=col;g.fillText(s,x,y,max)
}
const dots=s=>s.replace(/…/g,'...');
function cap(shot,u,t){
 const [name,col]=chars[shot.who],words=shot.line.split(' ');
 g.font='42px Cairo';const gap=g.measureText(' ').width+6,rows=[[]];let width=0;
 for(const [i,w] of words.entries()){
  let len=g.measureText(w).width;
  if(width+len>888){rows.push([]);width=0}
  rows.at(-1).push({w,i,len});width+=len+gap
 }
 const y=1460;
 fade(Math.min(ease(u*14),ease((1-u)*14)),()=>{
  box(40,y,1000,82+rows.length*74,'rgba(12,9,22,.85)',40);
  text(name,540,y+42,30,col,700,'Cairo',false);
  const v=shot.voice,total=words.reduce((n,w)=>n+w.length+1,0);
  let lit=words.length;
  if(v){const at=(t-v[0])/(v[1]-v[0])*total;let n=0;lit=-1;for(const w of words){if(at<n)break;lit++;n+=w.length+1}if(at>=total)lit=words.length}
  else lit=Math.floor(cl((u-.08)/.8)*words.length);
  for(const [j,row] of rows.entries()){
   let x=540+(row.reduce((a,b)=>a+b.len+gap,0)-gap)/2;
   for(const {w,i,len} of row){
     text(w,x-len/2,y+104+j*72,42,i===lit?col:i<lit?'#fff':'#8c869d',920,'Cairo',false);x-=len+gap
   }
  }
 })
}
function arch(x,top,r,bottom,c){g.beginPath();g.arc(x,top+r,r,PI,PI*2);g.lineTo(x+r,bottom);g.lineTo(x-r,bottom);g.fillStyle=c;g.fill()}
function cat(x,y,k,t,sleep=false){
 const z=1+.012*sin(3*t);g.save();g.translate(x,y);g.scale(k,k*z);
 oval(18,0,81,12,'#140b235e');
 const a=images['cat'+Number(sleep||t%3.82<.13)];g.drawImage(a,-265/2.6,-565/2.6,a.width/2.6,a.height/2.6);g.restore()
}
function actor(person,x,y,k,t,voice,i){
 const sp=voice?ease((t-voice[0]+.1)/.25)*ease((voice[1]+.2-t)/.25):0,open=voice&&voice[2][Math.floor((t-voice[0])*60)]==='1';
 const [who,mood]=person.split(':'),blink=(t+.6*i+who.charCodeAt(0))%3.61<.127;
 const shape=open?'talk':blink?'blink':'rest';
 const a=images[who+'_'+mood+'_'+shape];
 let dy=sin(2.1*t+i)*5+sp*sin(8*t)*4;
 oval(x,y+(who==='n'?527:who==='w'?815:861)*k,158*k,19*k,'#160e2c5e');
 group(x,y+dy,k,.012*sin(t*1.63+i)+sp*.012*sin(t*5),()=>{
   g.scale(1,1+.005*sin(t*2));g.drawImage(a,-400,-340);
   if(mood==='cry')for(let side of [-1,1])oval(side*58,30+((t+.21*side)%1.3)*60,6,12,'#ace3ffb8')
 })
}
function paper(x,y,k,label,sub,angle=0){
 group(x,y,k,angle,()=>{
 box(-311,-147,640,322,'#150e2447',22);box(-320,-160,640,320,'#ffe9b9',22);
 line(-276,-105,272,-105,'#c39e66',4);line(-276,110,272,110,'#c39e66',4);
 text(label,0,-32,58,'#493143',562,'Cairo',false);text(sub,0,55,41,'#765030',540,'Cairo',false)
 })
}
function cup(x,y,k,t){
 group(x,y,k,0,()=>{
 oval(0,10,96,19,'#2315268c');oval(0,0,85,14,'#d2ac7f');oval(0,-5,66,8,'#ffddaf');
 poly([[-61,-142],[61,-142],[43,-8],[-43,-8]],'#bdeaffbb');
 poly([[-52,-114],[52,-114],[38,-10],[-38,-10]],'#91411b');
 oval(0,-114,52,9,'#cd7224');line(-41,-122,-32,-34,'#fff9db8a',9);
 for(let j=0;j<3;j++){
 let y=-130-((t*63+31*j)%103),x=17*sin(2*t+j);
 g.beginPath();g.moveTo(x,y);g.bezierCurveTo(x-35,y-34,x+32,y-41,x,y-83);g.strokeStyle='#fff9ce42';g.lineWidth=6;g.stroke()
 }
 })
}
function envelope(x,y,k,stamp=false){
 group(x,y,k,-.07,()=>{
 box(-202,-104,420,235,'#130b234f',14);box(-210,-117,420,234,'#fcda96',14);
 poly([[-210,-116],[210,-116],[0,30]],'#fff1c5');
 line(-205,112,-65,-5,'#ddad73',4);line(205,112,65,-5,'#ddad73',4);
 if(stamp){oval(0,18,26,26,red);oval(-5,12,12,9,'#ffffff42')}
 })
}
function phone(x,y,k,title,sub,lit=false){
 group(x,y,k,-.14,()=>{
 box(-185,-311,370,644,'#19132b',50);box(-166,-288,332,584,'#29345c',38);box(-57,-270,114,12,'#13182f',6);
 oval(0,-145,66,66,'#6a76ac');oval(0,-163,23,23,white);oval(0,-113,41,21,white);
 text(title,0,-12,50,'#fff',300,'Cairo',false);text(sub,0,66,35,gold,300,'Cairo',false);
 box(-70,169,140,64,lit?red:'#46b896',36);text('☎',0,204,38,'#fff',115,'sans-serif',false)
 })
}
function curtain(amount,t){
 box(20,400,1040,1030,'#51323c',24);box(42,420,996,986,'#a0d3e7',16);
 oval(714,668,145,145,'#fff3ad');
 g.save();g.beginPath();g.rect(42,420,996,945);g.clip();
 const h=648+780*amount;
 box(45,h,990,780,'#896556',12);
 for(let i=0;i<5;i++)for(let j=0;j<3;j++){let x=77+i*191,y=h+j*266+44;arch(x+70,y,65,y+189,'#553c40');box(x+4,y+194,140,16,'#d6a270')}
 g.restore();box(515,405,50,1004,wood);box(20,1360,1040,70,'#a66b43',20);
 fade(.2+amount*.62,()=>{glow(717,673,809,'#fff3a4cd');poly([[688,520],[970,520],[690,1910],[-90,1910]],'#ffdd783d')})
}
function background(a,t,p){
 const {bg,action}=a;let im=images[bg];g.drawImage(im,0,0,1080,1920);
 if(bg==='room'||bg==='dayroom'){
   if(ep!==7&&(ep!==8||a.day===5)&&action!=='saved'){box(0,0,1080,1180,bg==='room'?'#39304b':'#d7af83');arch(827,278,188,1030,'#69473d');arch(827,300,164,1004,bg==='room'?'#171631':'#ffe3a2');box(821,301,13,708,wood);box(655,704,345,18,wood)}
   for(let y=1450;y<2000;y+=110)line(0,y,1080,y,'#20132a40',4)
 }
 if(bg==='night'||bg==='day'){
  if(action!=='gate'){g.drawImage(im,125,590,830,1330,0,0,1080,1920);box(0,0,1080,1920,'#0e0b2455')}
 }
 if(bg==='cafe'){
  for(let i=1;i<=25;i++)oval(285+(i*347)%499,705+(i*683)%492,4,4,'#ffc06492');
  line(970,600,950,567,ink,6);line(970,600,1003,601,ink,5);
  glow(540,322,476,'#ffbe585b')
 }
 if(bg==='pharmacy')box(0,0,1080,1920,'#16112c36');
 if(ep===7&&bg==='dayroom'){box(0,0,1080,1440,'#d7af83');box(0,1430,1080,490,'#814e34');
   let q=action==='sunrise'?ease(p*1.7):a.sun?1:0;
   curtain(q,t);if(['sunChair','sunrise','window','sunIn','receipt'].includes(action))img('chair',814-240*(1-q),1190,.9);
 }
 if(ep===7&&action==='sold'){
   curtain(ease((p-.25)*1.6),t);paper(540,780-490*ease(p),1,'عقد بيع','المشتري • برعي',.06);box(362,888-490*ease(p),355,70,'#5b3a8c',12);text('إزالة مرخّصة',540,923-490*ease(p),39,'white',310,'Cairo',false)
 }
 fade(.7+.18*sin(t*2),()=>img(t%6<.18?'wink':'eye',927,305,.48));
 if(bg!=='day'&&bg!=='dayroom')glow(928,602,784,'#ffc37030');
 for(let i=0;i<31;i++)oval((i*331+18*sin(i+t))%1080,1620-((i*61+t*14)%1500),2.4,2.4,'#fff1be73')
}
function story(a,t,p,u){
 const A=a.action,duo=a.cast.length===2,week=ep===8,catShot=week&&['fri','paw','shelter','blanket'].includes(A);
 const both=duo&&A!=='split',close=!duo&&!week;
 const push=(A==='gate'?.25:.05)*ease(p);
 group(540,935,1+push,0,()=>{
 g.translate(-540,-935);background(a,t,p);
 if(A==='gate')return;
 if(A==='split'){box(534,0,10,1920,'#ffc76d')}
 const x1=duo?271:week?370:A==='emptyChair'?329:518;
 const y1=catShot?880:duo?815:week?730:720;
 const k=duo?.97:week?1.03:1.25;
 a.cast.forEach((v,i)=>{
   if(a.turn&&p>.55)v=a.turn;
   const child=v.startsWith('n');
   const y=y1+(child?(close?100:247)*k:0);
   actor(v,i?798:x1,y,child?k*1.16:k,t,v[0]===a.who?a.voice:null,i);
 });
 if(a.bg==='cafe'&&!week){img('table',540,899,.98);cup(180,1370,.93,t);cup(909,1370,.88,t+.6)}
 if(ep===6){
   if(A==='prayer'){
    const y=1085-142*ease(u*1.15)+6*sin(t*3);
    for(let j of [-1,1]){
     line(517+j*193,1180,519+j*124,y+30,'#7a4e34',80);
     group(518+j*106,y,1,j*.38,()=>{oval(0,0,42,66,'#b07654');for(let l=0;l<4;l++)line(-25+l*16,-32,-25+l*16,-77+Math.abs(l-1.5)*10,'#c08460',14)})
    }
   }
   if(['thread','twoKeys'].includes(A)){
    const near=!a.cast.length;
    if(near)box(0,0,1080,1920,'#160c2480');
    group(540,near?900:1200,near?2.2:.93,.17*sin(4*t),()=>{
     oval(0,-80,57,57,'#e7ac45');oval(0,-80,33,33,'#402338');
     box(-15,-40,30,180,gold,6);box(-5,114,69,27,gold,4);box(-3,66,51,29,gold,5);
     {
      for(const s of [-1,1]){
       g.strokeStyle=red;g.lineWidth=13;g.lineJoin=g.lineCap='round';
       g.beginPath();g.moveTo(0,-131);g.bezierCurveTo(s*40,-215,s*125,-205,s*108,-150);g.bezierCurveTo(s*98,-112,s*40,-112,0,-131);g.stroke();
       g.beginPath();g.moveTo(0,-131);g.quadraticCurveTo(s*22,-95,s*62,-72);g.stroke()
      }
      oval(0,-131,15,15,red)
     }
    })
   }
   if(a.cat)cat(758,1378,.94,t)
 }
 if(ep===7){
  if(A==='bill')paper(543,1230,.84,'إيصال إيجار','بند جديد • الشمس',.07*sin(t));
  if(A==='meter'){
    box(266,1060,548,286,'#22293a',30);text('عدّاد الشمس',540,1121,61);text('٠٩:٠'+['٠','١','٢','٣','٤'][Math.min(4,Math.floor(u))],540,1250,91,'#fcdfa2')
  }
  if(A==='emptyChair') {img('chair',849,1225,.77);cat(849,1238,1,t)}
  if(A==='deed')paper(540,1225,.95,'عقد بيع','العقار المقابل لعمارة البركة',-.12);
  if(A==='receipt'){paper(540,1225,.95,'إيصال إيجار','الشمس • خالص',-.06);oval(770,1314,39,39,red)}
  if(A==='sunChair'){box(412,1370,250,36,wood,15);box(450,1400,23,222,wood);box(602,1400,23,222,wood);cup(540,1375,1.14,t);cat(930,1440,1,t)}
 }
 if(week){
  const days=['السبت','الأحد','الاتنين','التلات','الأربع','الخميس','الجمعة'];
  const ix=a.day??-1;
  // keep the day clear of the pharmacy and building signs
  const day=()=>{const y=ix===2||ix===6?150:0;if(ix>=0){box(361,74+y,358,112,ink,54);text(days[ix],540,135+y,60)}};
  if(!catShot){
    box(0,1410,1080,524,'#433043');box(0,1404,1080,46,'#ad7148',16);
    if(ix===0)cup(190,1390,1,t);
    if(ix===1)img('iron',210,1307,.92);
    if(ix===2)envelope(220,1297,.69);
    if(ix===3)img('chair',160,1215,.57);
    if(ix===4)paper(202,1250,.54,'دفتر نوّارة','',-.13);
    if(ix===5)for(let j=0;j<7;j++)oval(200,1390-j*14,72,12,j%2?gold:'#c88728');
    const nap=!!a.turn&&p>.62,f=ease((p-.08)*2);
    cat(1190-553*f,1414-172*sin(PI*f),1.48,t,nap&&p>.3);
    if(nap)glow(593,1195,491,'#ffd46c27');
  }else{
    const sheltered=A==='shelter'||A==='blanket';
    if(!sheltered&&!a.dry)box(0,0,1080,1920,'#0a102c73');
    const k=A==='paw'?3.2:2.05;
    box(0,1474,1080,446,'#281e38');cat(540+sin(t*30)*(sheltered||a.dry?0:4),1475,k,t,A==='blanket');
    if(!sheltered&&!a.dry)for(let j=0;j<96;j++){let x=j*127%1170,y=(t*1100+j*263)%2020;line(x,y,x-14,y+52,'#abd7ff80',4)}
    if(sheltered){
      let y=1246+(A==='shelter'?640*(1-ease(p*1.5)):0);
      box(250,y,580,265,'#c9283b',68);
      for(let j=0;j<4;j++)line(282,y+60+j*50,800,y+60+j*50,'#e8596a',8);
      
    }
  }
  day()
 }
 if(ep===9){
  const near=!a.cast.length,ring=A==='incoming'||A==='hidden';
  if(near){box(0,0,1080,1920,'#16122b7a');text(A==='nights'?'كل ليلة…':A==='noCall'?'أول ليلة ما اتصلش':'١٢ بالليل',540,470,84)}
  if(A==='dinner'||a.tea){box(0,1340,1080,600,wood);cup(250,1320,1,t);cup(860,1320,1,t)}
  if(A!=='split'){
   const title=({saved:'عم برعي',noCall:'١٢:٠١',incoming:'رقم غريب',hidden:'مكالمة واردة',nights:['السبت','الأحد','الاتنين','التلات'][Math.floor(p*4)]})[A]||'ورشة عم سيّد';
   phone(near?540:a.cast[0][0]==='y'?795:313,(near?998:1114)+sin(t*(ring?45:3))*(ring?9:4),near?1.53:.82,title,A==='noCall'?'مفيش مكالمات':A==='saved'?'من أول ليلة':'نص الليل',A==='saved')
  }
  if(a.cat)cat(862,1410,1.35,t)
 }
 if(ep===9&&A==='split'&&!a.tea){
  const from=a.call==='b';
  for(const [who,x] of [['y',95],['b',985]])group(x,1180,.42,who==='y'?.14:.28,()=>phone(0,0,1,who==='y'?'عم برعي':from?'نمرة غلط':'يوسف',from===(who==='b')?'بيتصل…':'بيرد',true));
  const talk=a.who==='b'?'b':a.who==='y'?'y':null;
  if(talk)fade(ease(u*5),()=>box(talk==='b'?0:545,0,540,1920,'#0a0618a8'));
 }
 if(ep===10){
   if(A==='letters'||A==='slide'||A==='under'||A==='stairs'){
    if(A!=='stairs'&&A!=='under'){box(0,0,1080,1920,'#35243c');box(0,1280,1080,640,'#654234');arch(540,277,375,1280,'#8c4f32');for(let i=0;i<7;i++)line(238+i*100,557,238+i*100,1275,'#71392d',7);box(170,1261,740,26,'#291a2e');oval(798,931,42,42,gold)}
    if(A==='letters'||A==='slide')envelope(540,1120+170*ease(u*.9),1.07,A==='slide');
    if(A==='stairs'||A==='slide')cat(906,A==='stairs'?1420:1457,1.1,t);
    if(A==='under')paper(540,1220-128*ease(p),1,'أنا كويس…','وإنت؟',-.08)
   }else if(A==='open'||A==='reply'||A==='write'||A==='letterOne'||A==='letterTwo'){
    const [l,z]=({open:['حتى إنت…','ليك حد بيسأل عليك.'],reply:['أنا كويس…','وإنت؟'],letterOne:['الشاي بيحلى','بإيدك'],letterTwo:['النهارده دورك','ترتاح شوية.'],write:['حتى إنت…','']})[A];
    paper(540,1200,.96,l,z,-.04);
    if(['write','reply'].includes(A))line(740-252*p,1043+13*sin(28*t),850-252*p,898,'#21625e',22)
   }else{envelope(531,1231,.96);if(A==='ink')text('وَنَس',540,1256,52,'#226758',197,'Cairo',false)}
 }
 });
}
function pill(s,x,y,col=gold,size=44){g.font=size+'px Cairo';const w=g.measureText(s).width+64;x=cl((x-w/2-24)/(1032-w))*(1032-w)+24+w/2;box(x-w/2,y-46,w,92,'#120c22ee',46);g.strokeStyle=col;g.lineWidth=4;g.beginPath();g.roundRect(x-w/2,y-46,w,92,46);g.stroke();text(s,x,y+2,size,col,900,'Cairo',false)}
function overlay(a,t,u){
 const duo=a.cast.length===2;
 if(a.tags)fade(ease(u*4),()=>a.tags.forEach((s,i)=>pill(s,ep===8&&a.day>=0?215:duo?[271,798][i]:a.cast.length?518:540,a.bg==='shop'?410:ep===8&&a.day>=0?330:ep===10&&a.bg==='pharmacy'?300:230)));
 if(a.call){const b=a.call==='b';fade(ease(u*4),()=>{pill(b?'يوسف بيرد':'يوسف بيتصل',271,230,'#8fe3ff');pill(b?'برعي بيتصل':'برعي بيرد',809,230,'#d6b4ff');
   const m=(t*1.6)%1;for(let j=0;j<3;j++)fade(.25+.75*(1-Math.abs(((m+(b?j:-j)/3+1)%1)-.5)*2),()=>text(b?'◀':'▶',482+j*58,345,46,white,99,'sans-serif',false))})}
 if(a.focus){const [x,y,r,s,ly]=a.focus,q=ease((u-.35)*3),z=r*(1.25-.25*q)+6*sin(t*5);fade(q,()=>{g.setLineDash([34,20]);g.lineDashOffset=-t*50;g.beginPath();g.arc(x,y,z,0,PI*2);g.strokeStyle='#120c22';g.lineWidth=17;g.stroke();g.strokeStyle='#fff';g.lineWidth=9;g.stroke();g.setLineDash([]);pill(s,x,ly||y-r-78,'#fff',50)})}
}
window.paint=t=>{
 const i=cfg.shots.findLastIndex(a=>a.t<=t),a=cfg.shots[i],u=t-a.t,p=u/((cfg.shots[i+1]?.t||cfg.duration)-a.t);
 const A=a.action;
 if(A==='end'||A==='teaser'){
  img('end',540,960);
  if(A==='end'){
   cat(540,464,1.26,t);
   cfg.moral.split('|').forEach((s,j)=>fade(ease((u-.4*j)*3),()=>text(s,540,721+125*j,92,gold,774)));
   fade(ease((u-.9)*2),()=>text(cfg.question,540,1090,43,white,774,'Cairo'));
   text('حكاية رقم '+String(ep).padStart(2,'0').replace(/\d/g,d=>'٠١٢٣٤٥٦٧٨٩'[d]),540,1310,58,'#ffbc60')
  }else{
    if(a.cast[0]==='cat')cat(540,1146,3.45,t);else actor(a.cast[0],540,696,1.28,t,null,0);
    box(80,1205,920,342,'#0e0b20ed',49);
    text('الحكاية الجاية…',540,1293,54,white,800,'Cairo');
    fade(ease((u-.35)*3),()=>text(cfg.next,540,1436,108,gold,825))
  }
 }else{
  story(a,t,p,u);
  if(A==='gate'){
    fade(ease(u*4),()=>{box(43,515,994,415,'#110c22e8',70);cfg.hook.split('|').forEach((s,j)=>text(s,540,653+139*j,105,j?white:gold,925))});
  }
  overlay(a,t,u);
  if(a.line)cap(a,p,t);
 }
 fade(.55,()=>img('handle',140,70));
 const cut=cfg.shots.find((a,i)=>i&&Math.abs(t-a.t)<.295&&(a.bg!==cfg.shots[i-1].bg||cfg.shots[i-1].action==='gate'||a.action==='teaser'));
 if(cut){let v=(t-cut.t+.295)/.59,w=40+900*ease(v*1.6);fade(1-ease((v-.55)/.45),()=>arch(540,960-w*1.3,w,1920,gold))}
};
