// A physical octant removed from the globe. Three cut faces share the same
// radial material so the molten core stays continuous during the orbit.
const cut=new T.Group();s.add(cut);cut.add(earth);
air.visible=false;
M.vertexShader=M.vertexShader.replace('normalize(mat3(modelMatrix)*position)','normalize(position)');
M.fragmentShader=M.fragmentShader.replace('vec3 N=normalize(n)','if(n.x>shut && n.y<-shut && n.z>shut)discard;vec3 N=normalize(n)');
const face=new T.ShaderMaterial({side:T.DoubleSide,
 vertexShader:`varying vec3 p;void main(){p=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
 fragmentShader:`varying vec3 p;
 void main(){
  float d=length(p);
  float lava=sin(p.x*5.+p.y*7.+sin(p.x*9.))*.04+cos(24.*p.y+sin(13.*p.x))*.013;
  float a=d+lava;
  vec3 col=mix(vec3(1.,.99,.66),vec3(1.,.73,.13),smoothstep(0.,1.22,a));
  if(a>1.22)col=mix(vec3(1.,.57,.024),vec3(.92,.14,.035),smoothstep(1.22,3.48,a));
  if(a>3.48)col=mix(vec3(.40,.053,.05),vec3(.86,.315,.065),smoothstep(3.48,6.37,a));
  col+=.025*sin(a*21.);
  if(d>6.324)col=vec3(.27,.13,.08);
  gl_FragColor=vec4(col,1.);
 }`});
for(const rot of [[Math.PI/2,0,0],[0,0,-Math.PI/2],[0,-Math.PI/2,-Math.PI/2]]){
 const mesh=new T.Mesh(new T.CircleGeometry(6.371,128,0,Math.PI/2),face);
 mesh.rotation.set(...rot);cut.add(mesh)
}
const dir=V(Math.sin(32*Math.PI/180),0,Math.cos(32*Math.PI/180));
const rod=new T.Group();cut.add(rod);rod.position.copy(dir).multiplyScalar(6.39);
rod.quaternion.setFromUnitVectors(V(0,1,0),dir.clone().negate());
for(const [rad,col,a] of [[.061,0x56f9ff,1],[.109,0x16bfff,.48],[.175,0x00aaff,.20]]){
 const m=new T.Mesh(new T.CylinderGeometry(rad,rad,1,32),new T.MeshBasicMaterial({color:col,transparent:a<1,opacity:a}));
 m.position.y=.5;rod.add(m);
}
const point=new T.Mesh(new T.SphereGeometry(.112,32,16),new T.MeshBasicMaterial({color:0xffffff}));cut.add(point);
const axis=V(.62,-.66,.43).normalize();
function view(time,dist,z,tgt){
 const v=axis.clone().multiplyScalar(dist);return [time,v.x,v.y,v.z+z,tgt,0,z]
}
window.bg=t=>{
 cam(t,[view(0,27,-1.2,0),view(4.4,24,-1,0),[10,1,-18.8,.6,.6,0,.2],[16.6,1.6,-17.4,.8,.8,0,.6],[22,.4,-10.5,.2,.1,0,0],[27.6,.8,-11,.4,.2,0,0],view(33,24,0,.4),view(41,26,0,.2)],[.75,-.55,.55]);
 cut.rotation.z=interp([[0,-92],[4.4,-66],[9.6,0]],t)[0]*Math.PI/180;
 M.uniforms.shut.value=.58*(1-ease(t,4.4,8));
 M.uniforms.spin.value=cut.rotation.z/(2*Math.PI);
 const l=6.669*ease(t,16.8,22);
 rod.visible=point.visible=l>0;rod.scale.y=l;point.position.copy(dir).multiplyScalar(6.39-l);
 cut.updateMatrixWorld(true);
 pin('surfL',cut.localToWorld(V(4.735,0,4.263)));pin('center',V(0,0,0));pin('tip',cut.localToWorld(point.position.clone()));finish()
};
// Keep the octant mask in local space and the sun and atmosphere in world space.
M.fragmentShader=M.fragmentShader.replace('vec3 N=normalize(n)','vec3 N=normalize(w)');
M.uniforms.spin={value:0};M.uniforms.shut={value:.58};
M.fragmentShader='uniform float spin,shut;\n'+M.fragmentShader.replace('.5-yaw','.5-spin');
