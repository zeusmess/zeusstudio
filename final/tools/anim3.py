s=open('animate.v2.js').read()
def R(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a); s=s.replace(a,b)
R("b:['برعي','#d6b4ff']}","b:['برعي','#d6b4ff'],m:['يوسف بيحكي','#8fe3ff'],q:['نوّارة بتحكي','#ffbe5a']}")
R("shot.action==='hidden'?['صوت في التليفون',white]:chars[shot.who]","chars[shot.who]")
R("if(a.t>=35){\n","{\n"); R("if(a.t>=38)cat(758,1378,.94,t)","if(a.cat)cat(758,1378,.94,t)")
R("a.t>44?1:0;","a.sun?1:0;"); R("['sunChair','sunrise','window'].includes(action)","['sunChair','sunrise','window','sunIn','receipt'].includes(action)")
R("(a.t>=44&&a.t<52)","a.day===5")
R("catShot=week&&a.t>=52","catShot=week&&['fri','paw','shelter','blanket'].includes(A)")
R("const ix=[3,12,20,28,36,44,52].filter(b=>b<=a.t).length-1;","const ix=a.day??-1;")
R("const nap=A.endsWith('Nap'),f=nap?1:ease((p-.18)*1.3);","const nap=!!a.turn&&p>.62,f=ease((p-.08)*2);")
R("if(!sheltered)box(0,0,1080,1920,'#0a102c73');","if(!sheltered&&!a.dry)box(0,0,1080,1920,'#0a102c73');")
R("cat(540+sin(t*30)*(sheltered?0:4)","cat(540+sin(t*30)*(sheltered||a.dry?0:4)")
R("if(!sheltered)for(let j=0;j<96;j++)","if(!sheltered&&!a.dry)for(let j=0;j<96;j++)")
R("box(250,y,580,265,'#708daa',68);","box(250,y,580,265,'#c9283b',68);"); R("'#8daccb',8)","'#e8596a',8)")
R("box(683,y+79,94,86,red,10);for(let i=0;i<6;i++)line(691+i*14,y+88,691+i*14,y+96,white,4)","")
R("a.cast.forEach((v,i)=>{\n","a.cast.forEach((v,i)=>{\n   if(a.turn&&p>.55)v=a.turn;\n")
R("if(a.t>=34&&a.t<46)cat(862,1410,1.35,t)","if(a.cat)cat(862,1410,1.35,t)")
R("(A==='call'&&a.t>=50?'رقم غريب':'ورشة عم سيّد')","'ورشة عم سيّد'")
R("if(A==='dinner'||A==='split'){","if(A==='dinner'||a.tea){")
# the two ends of a call: who dials, who answers, who is talking
R("if(A==='split'){box(544,0,540,1920,'#0e082575');","if(A==='split'){")
R(" if(ep===10){\n"," if(ep===9&&A==='split'&&!a.tea){\n  const from=a.call==='b';\n  for(const [who,x] of [['y',95],['b',985]])group(x,1180,.42,who==='y'?.14:.28,()=>phone(0,0,1,who==='y'?'عم برعي':from?'نمرة غلط':'يوسف',from===(who==='b')?'بيتصل…':'بيرد',true));\n  const talk=a.who==='b'?'b':a.who==='y'?'y':null;\n  if(talk)fade(ease(u*5),()=>box(talk==='b'?0:545,0,540,1920,'#0a0618a8'));\n }\n if(ep===10){\n")
R("window.paint=t=>{","""function pill(s,x,y,col=gold,size=44){g.font=size+'px Cairo';const w=g.measureText(s).width+64;x=cl((x-w/2-24)/(1032-w))*(1032-w)+24+w/2;box(x-w/2,y-46,w,92,'#120c22ee',46);g.strokeStyle=col;g.lineWidth=4;g.beginPath();g.roundRect(x-w/2,y-46,w,92,46);g.stroke();text(s,x,y+2,size,col,900,'Cairo',false)}
function overlay(a,t,u){
 const duo=a.cast.length===2;
 if(a.tags)fade(ease(u*4),()=>a.tags.forEach((s,i)=>pill(s,ep===8&&a.day>=0?370:duo?[271,798][i]:a.cast.length?518:540,ep===8&&a.day>=0?1530:ep===10&&a.bg==='pharmacy'?300:230)));
 if(a.call){const b=a.call==='b';fade(ease(u*4),()=>{pill(b?'يوسف بيرد':'يوسف بيتصل',271,230,'#8fe3ff');pill(b?'برعي بيتصل':'برعي بيرد',809,230,'#d6b4ff');
   const m=(t*1.6)%1;for(let j=0;j<3;j++)fade(.25+.75*(1-Math.abs(((m+(b?j:-j)/3+1)%1)-.5)*2),()=>text(b?'◀':'▶',482+j*58,345,46,white,99,'sans-serif',false))})}
 if(a.focus){const [x,y,r,s]=a.focus,q=ease((u-.35)*3),z=r*(1.25-.25*q)+6*sin(t*5);fade(q,()=>{g.setLineDash([34,20]);g.lineDashOffset=-t*50;g.beginPath();g.arc(x,y,z,0,PI*2);g.strokeStyle='#120c22';g.lineWidth=17;g.stroke();g.strokeStyle='#fff';g.lineWidth=9;g.stroke();g.setLineDash([]);pill(s,x,y-r-78<330?y+r+80:y-r-78,'#fff',50)})}
}
window.paint=t=>{""")
R("  if(a.line)cap(a,p,t);","  overlay(a,t,u);\n  if(a.line)cap(a,p,t);")
R("envelope(540,1295+190*ease(p*1.64),1.07,A==='slide')","envelope(540,1120+170*ease(u*.9),1.07,A==='slide')")
R("near?540:ep===9&&a.who==='y'?795:313","near?540:a.cast[0][0]==='y'?795:313")
R("ep===8&&a.day>=0?1530:ep===10&&a.bg==='pharmacy'?300:230","a.bg==='shop'?410:ep===8&&a.day>=0?330:ep===10&&a.bg==='pharmacy'?300:230")
R("ep===8&&a.day>=0?370:duo","ep===8&&a.day>=0?215:duo")
R("const [x,y,r,s]=a.focus","const [x,y,r,s,ly]=a.focus"); R("pill(s,x,y-r-78<330?y+r+80:y-r-78,'#fff',50)","pill(s,x,ly||y-r-78,'#fff',50)")
open('src/page5/tools/animate.js','w').write(s)
