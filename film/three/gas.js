// 땅에 깔려 흐르는 무거운 구름 + 호수 물기둥. 겹칠 때마다 한 번씩, 장면 깊이까지 광선 전진 (m)
import {T,noise3D} from './lib.js';import {GL,H} from './nyosland.js';let NT=null;
export const BX=[-1800,-1500,3600,9000];
export function makeGas(st,{sun,div=2,steps=30}={}){NT=NT||noise3D(64,5);const nx=360,nz=900,D=new Float32Array(nx*nz);for(let j=0;j<nz;j++)for(let i=0;i<nx;i++)D[j*nx+i]=H(BX[0]+BX[2]*(i+.5)/nx,BX[1]+BX[3]*(j+.5)/nz);const hf=new Uint16Array(nx*nz);for(let i=0;i<hf.length;i++)hf[i]=T.DataUtils.toHalfFloat(D[i]);const ht=new T.DataTexture(hf,nx,nz,T.RedFormat,T.HalfFloatType);ht.minFilter=ht.magFilter=T.LinearFilter;ht.needsUpdate=true;
 const U={n:{value:NT},ht:{value:ht},dp:{value:st.A.depthTexture},im:{value:new T.Matrix4()},ro:{value:new T.Vector3()},sun:{value:sun},sc:{value:new T.Vector3(1,1,1)},amb:{value:new T.Vector3(.3,.3,.35)},t:{value:0},front:{value:0},th:{value:50},lk:{value:0},jet:{value:0},jw:{value:1},dn:{value:1},seed:{value:0},mxd:{value:9000},near:{value:0},lp:{value:new T.Vector4(0,-999,0,0)}};
 const m=st.pm(`precision highp sampler3D;uniform sampler3D n;uniform sampler2D ht,dp;uniform mat4 im;uniform vec3 ro,sun,sc,amb;uniform vec4 lp;uniform float t,front,th,lk,jet,jw,dn,seed,mxd,near;${GL}
 float ter(vec2 p){return texture2D(ht,(p-vec2(${BX[0]}.,${BX[1]}.))/vec2(${BX[2]}.,${BX[3]}.)).r;}
 float bil(vec3 q){float a=abs(texture(n,q).r-.5)*2.6,b=abs(texture(n,q*2.6+.3).r-.5)*2.6;return a*.62+b*.36+(near>0.?near*(abs(texture(n,q*9.1+.7).r-.5)*.7-.12):0.);}
 float raw(vec3 p,float fine){float d=-9.;float z=p.z;vec3 q=p/vec3(420.,210.,420.);q.z-=t*.010;q.y+=t*.006;float N=bil(q.xzy)-.42;
  if(front>-1000.){float e=length(vec2(p.x/600.,p.z/900.));float top=z>930.?min(lk+4.,fl_(z)+th):lk;float s=(top*(1.)-p.y)/(4.+th*.52);if(z<930.)s=min(s,(1.10-e)*5.);float f=(front-z+N*220.)/90.;s=min(s,f);s=min(s,1.);d=s+N*1.15;}
  if(jet>.5){vec2 c=p.xz-vec2(0.,120.);float r=length(c);float y=p.y/jet;float R=jw*(38.+p.y*.26+40.*smoothstep(.45,1.,y)+40.*exp(-p.y*.10));vec3 q2=vec3(c/190.,p.y/210.-t*.16);float N2=bil(q2)-.42;float s=min((R-r)/(R*.42),(1.04-y)*4.);d=max(d,min(s,1.)+N2*1.05);}
  return d;}
 float den(vec3 p,float f){return clamp(raw(p,f)*2.6,0.,1.);}
 void main(){float dz=texture2D(dp,u).r;vec4 a=im*vec4(u*2.-1.,dz*2.-1.,1.);vec3 e=a.xyz/a.w-ro;float te=length(e);vec3 d=e/te;if(dz>.99999)te=mxd;te=min(te,mxd);
  float ymx=max(max(lk,front>-1000.?th*1.3+10.:0.),jet*1.25)+28.;float t0=0.;if(ro.y>ymx){if(d.y>=0.){gl_FragColor=vec4(0.);return;}t0=(ymx-ro.y)/d.y;}else if(d.y>0.)te=min(te,(ymx-ro.y)/d.y);if(t0>=te){gl_FragColor=vec4(0.);return;}
  float j=fract(sin(dot(gl_FragCoord.xy,vec2(12.9898,78.233))+seed*17.31)*43758.5);float T=1.;vec3 L=vec3(0.);float mu=max(dot(d,sun),0.);float K=1./float(${steps});float pw=te-t0>600.?2.2:1.5;
  for(int i=0;i<${steps};i++){float k0=pow(float(i)*K,pw),k1=pow(float(i+1)*K,pw);float dt=(k1-k0)*(te-t0),x=t0+mix(k0,k1,j)*(te-t0);vec3 p=ro+d*x;float r=den(p,1.);if(r>.003){float sh=den(p+sun*14.,0.)*.8+den(p+sun*42.,0.)*1.5;float li=exp(-sh*1.0)*.85+exp(-sh*.25)*.15;vec3 c=sc*li*(.6+1.1*pow(mu,5.))+amb*(.55+.45*clamp(1.-den(p+vec3(0.,22.,0.),0.),0.,1.));vec3 q=p-lp.xyz;c+=vec3(1.,.55,.22)*lp.w/(6.+dot(q,q));float al=1.-exp(-r*dt*.020*dn);L+=T*al*c;T*=1.-al;if(T<.015)break;}}
  gl_FragColor=vec4(L,1.-T);}`,U);
 const BG=st.rt(Math.round(st.W/div),Math.round(st.H/div));const cm=st.pm(`uniform sampler2D a;uniform vec2 px;void main(){gl_FragColor=texture2D(a,u)*.4+.15*(texture2D(a,u+px*vec2(.8,.3))+texture2D(a,u-px*vec2(.8,.3))+texture2D(a,u+px*vec2(-.3,.8))+texture2D(a,u+px*vec2(.3,-.8)));}`,{a:{value:BG.texture},px:{value:new T.Vector2(1/BG.width,1/BG.height)}},{transparent:true,blending:T.CustomBlending,blendSrc:T.OneFactor,blendDst:T.OneMinusSrcAlphaFactor});
 return{U,post(cam,t,n){U.im.value.multiplyMatrices(cam.matrixWorld,cam.projectionMatrixInverse);U.ro.value.copy(cam.position);U.t.value=t;U.seed.value=n+1;st.pass(m,BG);st.pass(cm,st.A)}}}
