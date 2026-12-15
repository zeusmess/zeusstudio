import {geoContains} from 'd3-geo';
import * as topo from 'topojson-client';
import fs from 'fs';
for (const res of ['50m','10m']){
const c = JSON.parse(fs.readFileSync(`node_modules/world-atlas/countries-${res}.json`));
const F = topo.feature(c, c.objects.countries).features.filter(f=>f.geometry);
const lat=0.0001; let prev=null, seq=[];
for(let d=0; d<360; d+=0.02){ let lon=-10+d; if(lon>180) lon-=360;
 const hit=F.find(f=>geoContains(f,[lon,lat])); const n=hit?hit.properties.name+'|'+hit.id:null;
 if(n!==prev){ if(n) seq.push([lon.toFixed(2), n]); prev=n; } }
console.log(res, seq.map(s=>s.join(' ')).join(' ; '));}
