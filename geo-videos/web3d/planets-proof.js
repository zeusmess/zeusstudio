// Single background still at 20.25 s, on the stationary wide shot of planets-1.
// Reuse the Earth, atmosphere and star field in earth.html, without changing it.
const mainLight = new T.Vector3(-.6, -1, .35).normalize();
const vertex = `
varying vec3 local, world;
void main() {
    local = position;
    world = (modelMatrix * vec4(position,1.)).xyz;
    gl_Position = projectionMatrix * viewMatrix * vec4(world,1.);
}`;
const fragment = `
varying vec3 local, world;
uniform vec3 sun, lo, hi;
uniform int kind;
uniform float radius, above, below;

// Smooth turbulence on the visible hemisphere, stretched into cloud bands.
float hash(vec2 p) {
    vec3 v = fract(p.xyx * vec3(.1031,.1030,.0973));
    v += dot(v, v.yzx + 33.33);
    return fract((v.x + v.y)*v.z);
}
float noise(vec2 p) {
    vec2 i = floor(p), f = fract(p);
    f = f*f*(3.-2.*f);
    return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),
               mix(hash(i+vec2(0,1)),hash(i+1.),f.x),f.y);
}
float clouds(vec2 p) {
    float v=0., a=.52;
    for(int j=0;j<5;j++) {
        v += a*noise(p);
        p = mat2(1.61,1.23,-1.23,1.61)*p+3.17;
        a *= .49;
    }
    return v;
}
float contact(float adjacent, float z) {
    if(adjacent==0.) return 1.;
    float h = length(vec2(length(local.xy),z-radius-adjacent))-adjacent;
    return 1.-.65*exp(-7.*max(0.,h)/min(radius,adjacent));
}
void main(){
    vec3 n=normalize(local), v=normalize(cameraPosition-world);
    float detail=clouds(n.xz*9.);
    vec3 albedo=mix(lo,hi,detail);
    if(kind==3 || kind==4 || kind==5 || kind==6) {
        float lat=asin(n.z);
        float flow=clouds(vec2(n.x*6.,lat*25.)+detail*1.5);
        vec2 vortex=(n.xz-vec2(-.32,-.31))*vec2(5.,10.);
        float dist=length(vortex);
        float warp=kind==3 ? exp(-dist*dist*.7)*vortex.y*.16 : 0.;
        float h=lat+(flow-.5)*(kind==3?.077:.021)-warp;
        float bands=.42+.21*cos(21.*h)+.15*cos(46.*h)+.09*sin(107.*h)+.25*(flow-.5);
        if(kind==3) {
            bands+=.19*cos(h*11.)+.09*sin(h*220.);
            albedo=mix(lo,hi,clamp(bands+.12,0.,1.));
            albedo=mix(albedo,vec3(.78,.26,.105)*(.86+.24*cos(dist*15.+flow*6.)),
                       1.-smoothstep(.58,1.,dist+.24*(flow-.5)));
        } else {
            albedo=mix(lo,hi,.48+.53*(bands-.35)+.18*(detail-.5));
        }
    }
    float d=max(0.,dot(n,sun));
    float edge=pow(1.-max(dot(n,v),0.),3.);
    vec3 fill=vec3(.048,.069,.125)*max(0.,dot(n,normalize(vec3(.8,.3,-.2))));
    vec3 color=albedo*(1.17*d*vec3(1.,.97,.93)+.023+fill);
    color += hi*edge*(.045+.25*d);
    color *= contact(above,local.z)*contact(below,-local.z);
    gl_FragColor=vec4(color,1.);
    #include <colorspace_fragment>
}`;
const bodies = [
    [2.4395,0x736a61,0xcfc3b7],
    [6.0518,0xce8f4d,0xffedb7],
    [3.3895,0x8f3720,0xf39964],
    [69.911,0x985334,0xffedcf],
    [58.232,0xb18854,0xffefbf],
    [25.362,0x60b7cd,0xb3eef2],
    [24.622,0x1d40af,0x568dfd],
];
function sphere(kind,z,radius,dark,light,below=0,above=0) {
    const values = {kind,radius,sun:mainLight,lo:new T.Color(dark),hi:new T.Color(light),below,above};
    const uniforms = Object.fromEntries(Object.entries(values).map(([k,value])=>[k,{value}]));
    const mesh = new T.Mesh(new T.SphereGeometry(radius,160,96),
        new T.ShaderMaterial({vertexShader:vertex,fragmentShader:fragment,uniforms}));
    mesh.position.z=z;
    s.add(mesh);
}
function rings(z,radius) {
    const material=new T.ShaderMaterial({
        side:T.DoubleSide, transparent:true, depthWrite:false,
        uniforms:{sun:{value:mainLight},z:{value:z},radius:{value:radius}},
        vertexShader:vertex,
        fragmentShader:`
        varying vec3 local, world;
        uniform vec3 sun;
        uniform float z,radius;
        void main(){
            float u=(length(local.xy)/radius-1.32)/.95;
            float gap=smoothstep(.012,.022,abs(u-.75));
            float grain=.07*sin(u*181.)+.055*cos(u*490.)+.04*sin(u*377.);
            float brightness=.38+.5*smoothstep(.16,.22,u)-.27*smoothstep(.74,.76,u)+grain;
            vec3 w=world-vec3(0.,0.,z);
            float b=dot(w,sun);
            float shade=b<0. ? smoothstep(.97,1.03,length(w-b*sun)/radius) : 1.;
            vec3 col=vec3(.92,.77,.54)*brightness*(.11+.89*shade);
            float separation=length(w+vec3(0.,0.,radius+69.911))-69.911;
            float visibility=mix(.18,1.,smoothstep(0.,22.,separation));
            gl_FragColor=vec4(col,visibility*gap*(.54+.38*smoothstep(.15,.24,u)+grain));
            #include <colorspace_fragment>
        }`
    });
    const ring=new T.Mesh(new T.RingGeometry(radius*1.32,radius*2.27,384),material);
    ring.rotation.set(70*Math.PI/180,0,10*Math.PI/180,'ZYX');
    ring.position.z=z;
    s.add(ring);
}
let top=6.371;
bodies.forEach(([radius,dark,light],i)=>{
    sphere(i,top+radius,radius,dark,light,bodies[i-1]?.[0]??6.371,bodies[i+1]?.[0]);
    if(i===4) rings(top+radius,radius);
    top+=2*radius;
});
sphere(7,405.5,1.7374,0x787575,0xe5e4de);
// Rotate the surface map by -120 degrees around the vertical axis.
s.children[0].rotation.z=-2*Math.PI/3;
M.vertexShader=M.vertexShader.replace('normalize(position)','normalize(mat3(modelMatrix)*position)');
M.fragmentShader=M.fragmentShader.replace('atan(N.y,N.x)/6.2831853+.5','fract(atan(N.y,N.x)/6.2831853+.5+1./3.)');
r.setPixelRatio(2);
window.draw([0,-440,206],[0,0,205],2*Math.atan(18/34)*180/Math.PI,mainLight.toArray());
