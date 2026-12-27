globeYaw(-120);
const rs=696.35,zs=rs+46.371;
const star=new T.Mesh(new T.SphereGeometry(rs,192,96),new T.ShaderMaterial({
 uniforms:{time:{value:0}},
 vertexShader:`varying vec3 n,w;void main(){n=normalize(position);w=(modelMatrix*vec4(position,1.)).xyz;gl_Position=projectionMatrix*viewMatrix*vec4(w,1.);}`,
 fragmentShader:`uniform float time;varying vec3 n,w;
 float rand(vec2 v){vec3 p=fract(v.xyx*vec3(.1031,.103,.0973));p+=dot(p,p.yzx+33.33);return fract((p.x+p.y)*p.z);}
 float cloud(vec2 p){
   vec2 a=floor(p),b=fract(p);b=b*b*(3.-2.*b);
   return mix(mix(rand(a),rand(a+vec2(1,0)),b.x),mix(rand(a+vec2(0,1)),rand(a+1.),b.x),b.y);
 }
 float fb(vec2 p){
   float v=0.,s=.54;for(int i=0;i<6;i++){v+=s*cloud(p);p=mat2(1.8,1.,-1.,1.8)*p;s*=.53;}return v;
 }
 void main(){
   vec3 N=normalize(n);vec2 u=vec2(atan(N.x,-N.y),asin(N.z));
   u.x+=time*.014;
   float f=fb(u*7.+time*.04),b=fb(42.*u+f*6.+time*.11);
   float cells=cloud(290.*u+b*4.);
   float limb=max(0.,dot(N,normalize(cameraPosition-w)));
   float hot=clamp(.47*f+.52*b+.26*cells-.08,0.,1.);
   vec3 rgb=mix(vec3(.69,.032,.001),vec3(1.,.92,.27),hot*hot*1.58);
   rgb*=.66+.4*sqrt(limb);rgb+=vec3(.41,.08,.006)*pow(1.-limb,3.);
   gl_FragColor=vec4(rgb,1.);
   #include <colorspace_fragment>
 }`
}));star.position.z=zs;s.add(star);
const corona=new T.Mesh(new T.SphereGeometry(rs*1.17,128,64),new T.ShaderMaterial({
 side:T.BackSide,transparent:true,depthWrite:false,blending:T.AdditiveBlending,
 vertexShader:`varying vec3 w;void main(){w=(modelMatrix*vec4(position,1.)).xyz;gl_Position=projectionMatrix*viewMatrix*vec4(w,1.);}`,
 fragmentShader:`varying vec3 w;void main(){vec3 n=normalize(w-vec3(0.,0.,742.721));float f=max(0.,dot(n,normalize(w-cameraPosition)));float a=atan(n.x,n.z);
 float k=pow(min(1.,f*1.93),6.)*(.93+.07*sin(76.*a+sin(321.*a)));gl_FragColor=vec4(vec3(.97,.35,.025)*k,1.);}`
}));corona.position.z=zs;s.add(corona);
const minis=new T.InstancedMesh(new T.SphereGeometry(6.371,24,16),new T.MeshBasicMaterial({map:tex}),109);minis.frustumCulled=false;s.add(minis);
window.bg=t=>{
 cam(t,[[0,0,-30,2.5,0,0,1.2],[3.6,0,-40,6,0,0,5],[4.6,0,-45,7,0,0,6],[8.6,0,-1850,560,0,0,540],[14.6,0,-3430,740,0,0,720],[21.6,0,-3320,735,0,0,720],[28.6,0,-1830,560,0,0,470],[41,0,-2030,560,0,0,510]],[0,-.35,1]);
 star.material.uniforms.time.value=t;
 // The measuring row is closer to the camera than the solar centre.
 // Match the projected silhouette at this depth so all 109 fit edge to edge.
 const distance=c.position.distanceTo(star.position),offset=rs+12;
 minis.position.copy(star.position).lerp(c.position,offset/distance);
 minis.scale.setScalar((distance-offset)/Math.sqrt(distance*distance-rs*rs));
 const f=ease(t,21.6,22.1);
 minis.count=109;
 for(let i=0;i<minis.count;i++){
  const q=ease(t,14.8+i*.042,15.25+i*.042)*(1-f);
  minis.setMatrixAt(i,new T.Matrix4().makeScale(q,q,q).setPosition(-rs+6.371+i*(2*rs-12.742)/108,0,0));
 }
 minis.visible=t>=14.8&&t<22.1;minis.instanceMatrix.needsUpdate=true;
 pin('earthT',V(0,0,6.371));pin('sunB',V(0,-rs*.3,zs-rs));finish();
};
