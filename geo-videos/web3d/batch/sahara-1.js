// Equal-area domains on the sphere, also used as anchors for the handoff.
const north=D(23,12),south=D(-82,20);
Object.assign(M.uniforms,{area:{value:0},china:{value:0},opacity:{value:0},cap:{value:north}});
M.fragmentShader='uniform float area,china,opacity;uniform vec3 cap;\n'+M.fragmentShader.replace('gl_FragColor=vec4(col,1.);',`
  float r2=1.-dot(cap,N);
  if(area>0. && r2<area) col=mix(col,vec3(1.,.44,.018),opacity);
  if(china>0. && r2<china) col=mix(col,vec3(.004,.62,1.),.68);
  if(area>0. && abs(r2-area)<.00065)col=vec3(1.,.78,.06);
  if(china>0. && abs(r2-china)<.0005)col=vec3(.17,.99,1.);
  gl_FragColor=vec4(col,1.);`);
const tiles=[];
for(let i=0;i<3;i++)for(let j=0;j<3;j++){
 const lat=23+(1-i)*9.2,lon=12+(j-1)*9.2/Math.cos(lat*Math.PI/180);
 const obj=new T.Mesh(new T.PlaneGeometry(.94,.94),new T.MeshBasicMaterial({color:0xff8615,side:T.DoubleSide}));
 obj.position.copy(D(lat,lon)).multiplyScalar(6.39);obj.up.set(0,0,1);obj.lookAt(obj.position.clone().multiplyScalar(2));s.add(obj);
 const edge=new T.LineSegments(new T.EdgesGeometry(obj.geometry),new T.LineBasicMaterial({color:0xfff3b5}));obj.add(edge);tiles.push(obj);
}
window.bg=t=>{
 const [lat,lon,dist]=interp([[0,20,20,26],[4.4,24,14,19],[10.8,26,14,18.5],[17,25,13,18],[22.6,24,13,18.5],[25.1,-62,20,21],[30.6,-70,30,22],[33.6,18,16,21],[41,18,16,24]],t);
 cam(t,[[0,...D(lat,lon).multiplyScalar(dist).toArray(),0,0,0]],D(lat*.71+10,4).toArray());
 M.uniforms.area.value=ease(t,4.6,6.2)*9.2/255;
 M.uniforms.china.value=ease(t,11,12.4)*(1-ease(t,16.4,17))*9.6/255;
 M.uniforms.opacity.value=.73-.48*ease(t,16.6,17.2)*(1-ease(t,23,24));
 tiles.forEach((o,i)=>{const q=ease(t,17.6+i*.4,18+i*.4)*(1-ease(t,23.4,24.2));o.scale.setScalar(q);o.visible=q>0});
 pin('sahara',north.clone().multiplyScalar(6.371));pin('ant',south.clone().multiplyScalar(6.371));finish()
};
