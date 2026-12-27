const V=(...p)=>new T.Vector3(...p),D=(lat,lon)=>V(Math.cos(lat*Math.PI/180)*Math.cos(lon*Math.PI/180),Math.cos(lat*Math.PI/180)*Math.sin(lon*Math.PI/180),Math.sin(lat*Math.PI/180));
const earth=s.children[0],air=s.children[1],stars=s.children[2],pins=__CFG.proj.frames[1];
const smooth=x=>x*x*(3-2*x),ease=(t,a,b)=>smooth(Math.min(1,Math.max(0,(t-a)/(b-a))));
const interp=(keys,t)=>{
 const i=keys.findIndex(k=>k[0]>t);
 if(i<1)return keys[i===0?0:keys.length-1].slice(1);
 const a=keys[i-1],b=keys[i],u=ease(t,a[0],b[0]);
 return a.slice(1).map((x,k)=>x+(b[k+1]-x)*u)
};
const cam=(t,keys,sun=[-.6,-1,.35])=>{
 const v=interp(keys,t);
 c.position.set(...v.slice(0,3));c.lookAt(...v.slice(3));c.fov=2*Math.atan(18/34)*180/Math.PI;c.near=.04;c.far=20000;c.updateProjectionMatrix();c.updateMatrixWorld();
 M.uniforms.sun.value.set(...sun).normalize();stars.position.copy(c.position);stars.scale.setScalar(9);
};
const pin=(name,v)=>{let a=v.clone().project(c);pins[name]=[(1+a.x)*540,(1-a.y)*960,v.distanceTo(c.position)]};
const globeYaw=deg=>earth.rotation.z=deg*Math.PI/180;
M.vertexShader=M.vertexShader.replace('normalize(position)','normalize(mat3(modelMatrix)*position)');
M.fragmentShader=M.fragmentShader.replace('float d=max', 'float d=max');
M.uniforms.yaw={value:0};
M.fragmentShader='uniform float yaw;\n'+M.fragmentShader.replace('atan(N.y,N.x)/6.2831853+.5','fract(atan(N.y,N.x)/6.2831853+.5-yaw)');
function finish(){
 M.uniforms.yaw.value=earth.rotation.z/(Math.PI*2);
 for(const e of __CFG.events){
   if(!e.at||!pins[e.at]||!['chip'].includes(e.k))continue;
   const [x,y]=pins[e.at];e.ox??=e.dx||0;e.oy??=e.dy||0;
   e.dx=Math.max(224,Math.min(856,x+e.ox))-x;
   e.dy=Math.max(535,Math.min(1600,y+e.oy))-y;
 }
 r.render(s,c);window.__BG3D=r.domElement;
}
