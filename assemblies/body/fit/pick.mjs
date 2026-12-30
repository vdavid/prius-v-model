// Which parts lie under a photo's pixels, nearest first: node assemblies/body/fit/pick.mjs this-car-rear 2540 680 [1810 1840 …]
import {readFileSync} from 'node:fs';import {join} from 'node:path';
const R=join(import.meta.dirname,'../../..')+'/';
const {scene}=await import(R+'blender/scene.mjs');const f=R+'assemblies/body/fit/';
const C={...JSON.parse(readFileSync(f+'cameras.json')).photos,...JSON.parse(readFileSync(f+'cameras-more.json'))};
const [ph,...px]=process.argv.slice(2);const {size,camera:c}=C[ph];const [yaw,p,r]=c.slice(3,6);
const ah=[Math.sin(yaw)*Math.cos(p),Math.sin(p),Math.cos(yaw)*Math.cos(p)];const X=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];const n=a=>{const l=Math.hypot(...a);return a.map(v=>v/l)};
const ri=n(X(ah,[0,1,0])),dn=X(ah,ri);const rx=ri.map((v,k)=>Math.cos(r)*v+Math.sin(r)*dn[k]),ry=ri.map((v,k)=>-Math.sin(r)*v+Math.cos(r)*dn[k]);
const names=['body','glass','lamps','body-shell','doors','tailgate','cabin-trim','brakes-and-wheels','license-plates','outside-fittings','spark-plug-area','rear-wiper'];
const P=(await scene(names)).parts();const o=c.slice(0,3).map(v=>v*1000);
for(let q=0;q<px.length;q+=2){const u=(px[q]-size[0]/2)/c[6]/size[0],v=(px[q+1]-size[1]/2)/c[6]/size[0];const d=n(ah.map((a,k)=>a+u*rx[k]+v*ry[k]));const hits=[];
for(const {name,points:t,index:ix} of P)for(let i=0;i<ix.length;i+=3){const [a,b,e]=[0,1,2].map(j=>[0,1,2].map(k=>t[ix[i+j]*3+k]));const e1=b.map((x,k)=>x-a[k]),e2=e.map((x,k)=>x-a[k]);const h=X(d,e2);const det=e1[0]*h[0]+e1[1]*h[1]+e1[2]*h[2];if(Math.abs(det)<1e-9)continue;const s=o.map((x,k)=>x-a[k]);const U=(s[0]*h[0]+s[1]*h[1]+s[2]*h[2])/det;if(U<0||U>1)continue;const Q=X(s,e1);const V=(d[0]*Q[0]+d[1]*Q[1]+d[2]*Q[2])/det;if(V<0||U+V>1)continue;const T=(e2[0]*Q[0]+e2[1]*Q[1]+e2[2]*Q[2])/det;if(T>0)hits.push([T,name,o.map((x,k)=>Math.round(x+d[k]*T))])}
hits.sort((a,b)=>a[0]-b[0]);console.log(px[q],px[q+1],hits.slice(0,4).map(h=>h[1]+' '+h[2]).join(' | '))}
