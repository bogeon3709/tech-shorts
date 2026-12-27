// 니오스 호수와 골짜기의 땅 (m). 호수 가운데가 원점, 수면 y=0, 골짜기는 +z 로 내려감
import {lerp,clamp,ss} from './lib.js';
const h=(i,j)=>{let a=Math.imul(i|0,374761393)+Math.imul(j|0,668265263);a=Math.imul(a^(a>>>13),1274126177);return((a^(a>>>16))>>>0)/4294967296};
export const vn=(x,y)=>{const i=Math.floor(x),j=Math.floor(y),f=x-i,g=y-j,s=f*f*(3-2*f),t=g*g*(3-2*g);return lerp(lerp(h(i,j),h(i+1,j),s),lerp(h(i,j+1),h(i+1,j+1),s),t)};
export const xc=z=>260*Math.sin((z-950)/820)*ss(950,1700,z);
export const fl=z=>z<1500?lerp(4,-52,ss(930,1500,z)):z<3500?lerp(-52,-128,(z-1500)/2000):lerp(-128,-250,clamp((z-3500)/5500));
export const wv=z=>105+45*Math.sin(z/530+1)+55*ss(1500,3200,z);
export const el=(x,z)=>Math.hypot(x/(570+45*Math.sin(Math.atan2(z,x)*3+.6)),z/900);
const smin=(a,b,k)=>{const q=clamp(.5+.5*(b-a)/k);return lerp(b,a,q)-k*q*(1-q)};
export const VIL=[{x:xc(1650)-18,z:1650,r:78,n:19},{x:xc(3560)+10,z:3560,r:110,n:26},{x:xc(1760)+300,z:1760,r:30,n:3},{x:-60,z:7000,r:1,n:0}];
const raw=(x,z)=>{const e=el(x,z),d=(e-1)*690;const hills=112+150*(vn(x/950+3.3,z/950)-.42)+58*(vn(x/330,z/330+9)-.5)+15*(vn(x/95+4,z/95)-.5)+4*(vn(x/31,z/31)-.5);
 const west=ss(-.1,-.75,x/600)*ss(1150,500,Math.abs(z));let lk=d<0?-Math.min(75,-d*.75):d*lerp(.30,2.1,west)*(1+.5*(vn(x/60,z/60)-.5))+west*18*(vn(x/33,z/47)-.5)*ss(0,30,d);
 const u=Math.max(0,Math.abs(x-xc(z))-wv(z)*(.55+.45*ss(900,1300,z)));const vl=z>700?fl(z)+u*.46+u*u*.00035+2.2*(vn(x/55,z/55)-.5):1e4;let r=smin(hills,lk,38);if(z>700)r=lerp(r,smin(r,vl,26),ss(700,960,z));return r};
VIL.forEach(v=>v.y=raw(v.x,v.z)+.4);
export const H=(x,z)=>{let y=raw(x,z);for(const v of VIL){const d=Math.hypot(x-v.x,z-v.z);if(d<v.r*1.9)y=lerp(v.y,y,ss(v.r*1.02,v.r*1.9,d))}return y};
export const GL=`float ss_(float a,float b,float x){x=clamp((x-a)/(b-a),0.,1.);return x*x*(3.-2.*x);}float fl_(float z){return z<1500.?mix(4.,-52.,ss_(930.,1500.,z)):z<3500.?mix(-52.,-128.,(z-1500.)/2000.):mix(-128.,-250.,clamp((z-3500.)/5500.,0.,1.));}`;
