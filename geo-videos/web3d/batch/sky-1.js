// Kilometres, local tangent plane at the origin. Atmosphere thins as camera ascends.
earth.scale.setScalar(1000);earth.position.z=-6371;air.visible=false;
earth.quaternion.setFromUnitVectors(D(30,31),V(0,0,1));
M.vertexShader=M.vertexShader.replace('normalize(mat3(modelMatrix)*position)','normalize(position)');
M.fragmentShader=M.fragmentShader.replace('float d=max(dot(N,sun),0.)','float d=.77');
s.add(new T.HemisphereLight(0xe7f2ff,0x4b4e76,1.55));
const key=new T.DirectionalLight(0xfff4dd,2.5);key.position.set(-4,-7,6);s.add(key);
function box(parent,p,size,color){
 const mesh=new T.Mesh(new T.BoxGeometry(...size),new T.MeshStandardMaterial({color,metalness:.17,roughness:.45}));
 mesh.position.set(...p);parent.add(mesh);return mesh
}
const city=new T.Group();s.add(city);
for(let i=0;i<160;i++){
 const x=R()*4-2,y=R()*2.5+.16,h=.02+R()**3*.27;
 box(city,[x,y,h/2],[.08,.08,h],[0xc7a886,0xb1bfcc,0x5383ad][i%3]);
}
for(let i=0;i<19;i++){
 const h=.042,w=.138*Math.pow(.88,i);
 const block=box(city,[0,0,h*i+h/2],[w,w,h],0x90bdda);
 block.rotation.z=i*.17;
 for(const f of [.13,.37,.61,.85])box(city,[0,0,h*(i+f)],[w*1.02,w*1.02,.002],0xe3f5ff).rotation.z=i*.17;
}
box(city,[0,0,.813],[.005,.005,.03],0xf4faff);
const peaks=new T.Group();s.add(peaks);
function peak(x,y,h,rad){
 const geo=new T.ConeGeometry(rad,h,42,24),pos=geo.attributes.position,colors=[];
 for(let i=0;i<pos.count;i++){
   const u=pos.getX(i),v=pos.getZ(i),k=pos.getY(i)/h+.5,a=Math.atan2(v,u);
   const ridge=.8+.16*Math.sin(7*a)+.07*Math.cos(14*a)+.06*Math.sin(17*k+5*a);
   pos.setXYZ(i,u*ridge,pos.getY(i),v*ridge);
   const col=new T.Color(k>.61+.085*Math.sin(a*9)+.04*R()?0xeaf8ff:0x566070);
   colors.push(col.r,col.g,col.b);
 }
 geo.setAttribute('color',new T.Float32BufferAttribute(colors,3));geo.computeVertexNormals();
 let m=new T.Mesh(geo,new T.MeshStandardMaterial({vertexColors:true,flatShading:true}));
 m.position.set(x,y,h/2);m.rotation.x=Math.PI/2;peaks.add(m)
}
peak(6,3,8.849,8.4);
for(let i=0;i<15;i++)peak(R()*24-7,5+R()*5,R()*4+2,6);
const jet=new T.Group(),iss=new T.Group();s.add(jet,iss);
function hull(radii,p,color){
 const o=new T.Mesh(new T.SphereGeometry(1,32,16),new T.MeshStandardMaterial({color}));
 o.scale.set(...radii);o.position.set(...p);jet.add(o)
}
hull([1.05,.11,.115],[0,0,0],0xf4ffff);hull([.31,1.18,.038],[-.1,0,0],0xe7f5ff);
hull([.13,.46,.03],[-.82,0,.04],0xb9dcff);hull([.13,.026,.21],[-.84,0,.14],0x277dd6);
for(let i=-6;i<8;i++)hull([.024,.023,.022],[i*.09,-.104,.028],0x162757);
for(let j of [-1,1])hull([.21,.078,.082],[.04,j*.55,-.105],0x2279cd);
jet.rotation.set(.49,0,-.35);
box(iss,[0,0,0],[52,2,2],0xd8ebff);box(iss,[0,0,0],[7,5,15],0xffffff);
for(const side of [-1,1])for(const k of [12,24])for(const j of [-1,1]){
 box(iss,[side*k,0,j*11],[9,1,20],0x244597);
 for(let l=-4;l<=4;l++)box(iss,[side*k,-.6,j*11+l*2],[9,.3,.22],0xe8b659);
}
iss.rotation.set(.22,.27,.17);
const rings=[];
for(const [z,rad,w,col] of [[15,45,.35,0x63ffc2],[35,45,.35,0x63ffc2],[100,60,.7,0xffcf59]]){
 for(const mult of [1,2.7]){
 const o=new T.Mesh(new T.TorusGeometry(rad,w*mult,10,180),new T.MeshBasicMaterial({color:col,transparent:true,opacity:mult===1?1:.16}));
 o.position.z=z;rings.push(o);s.add(o)
 }}
const sky=new T.Color(0x75bcff);
window.bg=t=>{
 cam(t,[[0,1.3,-2.4,.35,0,0,.5],[4.2,1,-2,.55,0,0,.45],[7,1,-2.4,.64,0,0,.47],[8.6,8,-24,5,5,0,5],[11.5,7,-23,5,5,0,5],[13.2,4,-32,9,2,0,8],[16,2,-36,10,2,0,8],[18,0,-115,29,0,0,22],[22,0,-135,35,0,0,25],[24.5,0,-285,118,0,0,85],[28.5,0,-310,132,0,0,85],[30,0,-690,300,0,0,240],[36,0,-760,330,0,0,230],[41,0,-800,340,0,0,230]]);
 const dark=ease(t,10,26);s.background.copy(sky).lerp(new T.Color(0x050914),dark);stars.visible=t>16;stars.material.transparent=true;stars.material.opacity=dark**3;
 s.fog=new T.FogExp2(s.background,.13/(1+c.position.length()*.38)*(1-dark));
 city.visible=t<12;peaks.visible=t>6.9;jet.visible=t>11.8;
 jet.position.set(-9+ease(t,12,18)*21,0,11);jet.scale.setScalar(2.4*ease(t,11.8,13));
 iss.position.set(0,0,400);iss.scale.setScalar(ease(t,29.8,30.8)*1.55);iss.visible=t>29.8;
 rings.forEach(o=>{const a=o.position.z===100?24.2:17.8;o.visible=t>a;o.scale.setScalar(ease(t,a,a+.8))});
 pin('burjT',V(0,0,.828));pin('evT',V(6,3,8.849));pin('plane',jet.position);pin('iss',iss.position);pin('kar',V(60,0,100));finish();
};
// The sky shot uses a tangent-plane camera, so compute the rim from world
// normals and reserve the local normals for the equirectangular map.
M.fragmentShader=M.fragmentShader.replace('float f=1.-max(dot(N,V),0.);','float f=1.-max(dot(normalize(w+vec3(0.,0.,6371.)),V),0.);')
 .replace('vec3(.35,.62,1.)*pow(f,3.)','vec3(.052,.18,.40)*pow(f,5.)')
 .replace('a*(d*1.15+.03)','a*(d*.66+.03)');
for (let k=0;k<19;k++) {
 box(city,[k*.21-2,1.1,.002],[.018,3.4,.002],0x606f79);
 box(city,[0,k*.18-.65,.002],[4,.018,.002],0x606f79);
}
for(const b of city.children.slice(0,160)){
 box(city,[b.position.x+b.position.z*.36,b.position.y+b.position.z*.7,.003],[.08,.1+b.position.z,.001],0x786d60);
}
