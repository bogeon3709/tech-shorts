// 폭풍 바다 위를 스치듯 나는 거대 비행체 (카스피해의 괴물, KM · 길이 92m · 날개 37.6m · 엔진 10개)
import {T,NOISE,SKYMAP,lerp,clamp,ss,rng,halton,spl,grid,lathe,makeOcean,bakeSky,oceanMesh,mirrorCam,puffTex} from './lib.js';
const V=118, ALT=5.2;
const hw=spl([[-46,.35],[-38,1.0],[-28,2.1],[-10,3.15],[15,3.45],[31,3.25],[38,2.75],[43,1.75],[45.6,.75],[46.4,.05]]);
const yt=spl([[-46,8.9],[-30,8.3],[-10,8.2],[20,8.25],[29,8.5],[33.5,9.5],[36,9.45],[39.5,7.75],[43,6.1],[45.6,4.75],[46.4,4.0]]);
const yk=spl([[-46,7.6],[-34,4.6],[-16,1.1],[-6,.12],[4,0],[27,0],[38,1.0],[43,2.3],[45.6,3.35],[46.4,3.95]]);
function hsec(x,w){const h=yt(x)-yk(x),b=hw(x),c=.20;if(w<.28){const q=w/.28;return[yk(x)+h*c*Math.pow(q,1.15),b*.95*q]}const th=(w-.28)/.72*Math.PI/2;const s=Math.sin(th),co=Math.max(0,Math.cos(th));return[yk(x)+h*(c+(1-c)*Math.pow(s,.82)),b*Math.pow(co,.42)*(1+.05*Math.sin(th*2))]}
function hullZ(x,y){let a=.28,b=1;for(let i=0;i<24;i++){const m=(a+b)/2;hsec(x,m)[0]<y?a=m:b=m}return hsec(x,a)[1]}
function skin(sky,o={}){const m=new T.MeshPhysicalMaterial({color:o.color||'#8b959b',roughness:.46,metalness:.12,clearcoat:.55,clearcoatRoughness:.22,side:T.DoubleSide});m.defines={...m.defines,HULL:o.hull?1:0};
 m.onBeforeCompile=s=>{s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vL,vNL;').replace('#include <begin_vertex>','#include <begin_vertex>\n#ifdef USE_INSTANCING\nvL=(instanceMatrix*vec4(position,1.)).xyz;\n#else\nvL=(vec4(position,1.)).xyz;\n#endif\nvNL=normal;');
  s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying vec3 vL,vNL;float gG,gGap,gStreak,gGr;'+NOISE+`
  float ln(float x,float w){float f=abs(fract(x)-.5);return smoothstep(w,w*.35,.5-f);}
  vec2 suv(vec3 p,vec3 n){n=abs(n);return n.y>.75?p.xz:(n.x>.8?p.zy:p.xy);}
  float hgt(vec2 q){vec2 c=vec2(q.x/2.3,q.y/1.55);vec2 i=floor(c),f=fract(c);float pil=(f.x*(1.-f.x)*f.y*(1.-f.y))*16.;return pil*(.010+.016*h1(i))+.012*vn(q*.9)+.0016*vn(q*9.);}`).replace('#include <color_fragment>',`#include <color_fragment>
  vec3 nn=normalize(vNL);vec2 q=suv(vL,nn);float px=max(fwidth(q.x)+fwidth(q.y),1e-4);float lw=max(.008,px*.6);
  float g1=max(ln(q.x/2.3,lw/2.3),ln(q.y/1.55+.5*step(.5,fract(q.x/4.6)),lw/1.55));gGap=g1*smoothstep(.10,.01,px)*.75;
  vec2 pc=floor(vec2(q.x/2.3,q.y/1.55+.5*step(.5,fract(q.x/4.6))));gStreak=smoothstep(.45,.8,fbm(vec2(q.x*2.6,q.y*.23+h1(pc)*3.)))*(1.-abs(nn.y));gGr=fbm(q*.55);
  diffuseColor.rgb*=.94+.09*h1(pc+3.);diffuseColor.rgb*=mix(vec3(1.),vec3(.50,.47,.44),gStreak*.62);diffuseColor.rgb*=.74+.48*gGr;
  float rst=smoothstep(.70,.86,fbm(q*vec2(1.6,.42)+11.)+.09*g1);diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.17,.075,.035),rst*.5);
  gG=0.;
  #if HULL==1
  float wl=smoothstep(2.55,2.45,vL.y+.10*sin(vL.x*.7)*.3);diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.115,.035,.028)*(.7+.7*gGr),wl);diffuseColor.rgb*=1.-.45*smoothstep(4.4,2.4,vL.y)*(1.-wl)*fbm(q*vec2(3.,.4));
  {float x=vL.x,y=vL.y,az=abs(vL.z);float slope=8.95-(x-36.2)*.0;float bx=step(36.35,x)*step(x,38.35)*step(8.08,y)*step(y,9.12)*step(.22,abs(nn.x)+abs(nn.z)*.55);float sd=step(33.6,x)*step(x,36.15)*step(8.25,y)*step(y,8.88)*step(.45,abs(nn.z));
   float mul=step(.10,abs(fract(az/.86+.5)-.5)*.86)*1.;float mul2=step(.10,abs(fract((x-33.6)/.85+.5)-.5)*.85);gG=max(bx*mul,sd*mul2);
   float pr=0.;for(int i=0;i<9;i++){float cx=22.-float(i)*3.4;pr=max(pr,smoothstep(.27,.24,length(vec2(x-cx,y-6.3)))*step(.5,abs(nn.z)));}gG=max(gG,pr);}
  #endif
  diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.008,.012,.015),gG);diffuseColor.rgb*=1.-.72*gGap*(1.-gG);`)
  .replace('#include <roughnessmap_fragment>','float roughnessFactor=mix(clamp(roughness+.30*(gGr-.45)+.2*gStreak,.18,.95),.07,gG);').replace('#include <metalnessmap_fragment>','float metalnessFactor=metalness*(1.-gG);')
  .replace('#include <normal_fragment_maps>',`#include <normal_fragment_maps>
  {float h0=hgt(suv(vL,normalize(vNL)));vec3 dpx=dFdx(-vViewPosition),dpy=dFdy(-vViewPosition);float hx=dFdx(h0),hy=dFdy(h0);vec3 r1=cross(dpy,normal),r2=cross(normal,dpx);float det=dot(dpx,r1);vec3 gr=sign(det)*(hx*r1+hy*r2);float fd=smoothstep(.35,.03,length(dpx));vec3 pn=normalize(abs(det)*normal-gr*1.15*fd*(1.-gG));if(abs(det)>1e-9)normal=pn;}`)};
 m.customProgramCacheKey=()=>'skin'+(o.hull?1:0);return m}
const foil=u=>{ // 0→1 : 뒤끝→위→앞→아래→뒤끝
 const a=u*2*Math.PI,x=.5+.5*Math.cos(a);const t=.594689*Math.sqrt(x)-.253*x-.7*x*x*.5+.2843*x**3-.0;const y=(1.4845*Math.sqrt(x)-.63*x-1.758*x*x+1.4215*x**3-.5180*x**4);return[x,(a<Math.PI?1:-1)*y*(a<Math.PI?1:.62)]};
function wing({le0,le1,c0,c1,t=.12,vert=false,nu=24,rake=0}){return grid(nu,64,(v,u)=>{const [cx,cy]=foil(u);const e=v>.965?Math.sqrt(Math.max(0,1-((v-.965)/.035)**2)):1;const c=lerp(c0,c1,v),x=lerp(le0[0],le1[0],v)-cx*c,o=cy*c*t*Math.max(e,.02);return vert?[x,lerp(le0[1],le1[1],v),lerp(le0[2],le1[2],v)+o]:[x,lerp(le0[1],le1[1],v)+o,lerp(le0[2],le1[2],v)]})}
export function buildShip(sky){const g=new T.Group(),B=skin(sky),HU=skin(sky,{hull:true});const add=(geo,m,p,r)=>{const k=new T.Mesh(geo,m);p&&k.position.set(...p);r&&k.rotation.set(...r);k.castShadow=k.receiveShadow=true;g.add(k);return k};
 add(grid(420,160,(u,v)=>{const x=lerp(-46,46.4,u<.85?u/.85*.93:.93+(u-.85)/.15*.07),s=v<.5?-1:1,w=v<.5?1-v*2:v*2-1;const[y,z]=hsec(x,1-w);return[x,y,s*z]}).toNonIndexed?grid(420,160,(u,v)=>{const x=lerp(-46,46.4,u<.85?u/.85*.93:.93+(u-.85)/.15*.07),s=v<.5?1:-1,w=v<.5?v*2:2-v*2;const[y,z]=hsec(x,w);return[x,y,s*z]}):0,HU);
 for(const s of [1,-1]){add(wing({le0:[11,5.2,s*2.2],le1:[4.5,5.6,s*18.6],c0:19,c1:11.5,t:.125}),B);
  // 날개 끝 부표
  add(grid(60,40,(u,v)=>{const x=lerp(-8.5,6.5,u),e=Math.pow(Math.max(0,1-Math.pow(Math.abs(u*2-1),3.2)),.5),a=v*6.2832;return[x,4.4+Math.sin(a)*(1.9*e)*(Math.sin(a)<0?1.25:.75),s*18.7+Math.cos(a)*.62*e]}),B);
  add(wing({le0:[32.5,7.3,s*2.2],le1:[31.5,7.5,s*11.2],c0:7,c1:5.4,t:.16}),B);
  add(wing({le0:[-35.5,20.6,0],le1:[-41.5,25.6,s*18.4],c0:9.2,c1:5.2,t:.11}),B);
  add(wing({le0:[-27.5,11.6,s*.2],le1:[-27.5,11.9,s*2.3],c0:5.5,c1:5,t:.14}),B)}
 add(wing({le0:[-24.5,7.2,0],le1:[-37.8,21.2,0],c0:20.5,c1:8.6,t:.115,vert:true}),B);
 // 플랩 이음 자리·등줄기
 add(grid(80,12,(u,v)=>{const x=lerp(-26,31,u),a=v*Math.PI,e=Math.min(1,Math.min(u,1-u)*12);return[x,yt(x)-.12+Math.sin(a)*.42*e,Math.cos(a)*.75]}),B);
 // 엔진 10개
 const met=new T.MeshStandardMaterial({color:'#b9bdbf',metalness:1,roughness:.24,side:T.DoubleSide}),dk=new T.MeshStandardMaterial({color:'#0a0b0c',roughness:.75,metalness:.4,side:T.DoubleSide}),fanM=new T.MeshStandardMaterial({color:'#5d6469',metalness:.95,roughness:.32,side:T.DoubleSide}),burnt=new T.MeshStandardMaterial({color:'#4a4038',metalness:.9,roughness:.45,side:T.DoubleSide}),hot=new T.MeshBasicMaterial({color:new T.Color(3.0,.85,.18)});
 const cowl=lathe([[.80,3.55],[.86,3.9],[.93,4.12],[.985,4.0],[1.03,3.5],[1.06,2.2],[1.05,0],[.98,-2.2],[.80,-3.7],[.74,-3.95]],56),lip=lathe([[.79,3.4],[.83,3.85],[.90,4.13],[.965,4.14],[1.012,3.85]],56),duct=lathe([[.80,3.6],[.76,2.8],[.76,2.35]],48),noz=lathe([[.75,-3.8],[.68,-4.5],[.60,-4.52],[.64,-3.6],[.62,-3.0]],48),cone=lathe([[0,-4.7],[.16,-4.2],[.30,-3.4],[.33,-2.9]],32),spin=lathe([[0,3.15],[.10,3.02],[.19,2.75],[.22,2.4]],32);
 const bl=(()=>{const s=grid(6,2,(u,v)=>{const r=lerp(.2,.75,u),tw=lerp(.5,1.05,u),w=lerp(.045,.075,u)*(v*2-1);return[r,2.55+w*Math.cos(tw),w*Math.sin(tw)]});return s})();
 g.fans=[];const eng=(x,y,z,pitch)=>{const e=new T.Group();const a=(q,m)=>{const k=new T.Mesh(q,m);k.castShadow=k.receiveShadow=true;e.add(k);return k};a(cowl,B);a(lip,met);a(duct,dk);a(noz,burnt);a(cone,burnt);const f=new T.Group();const im=new T.InstancedMesh(bl,fanM,26),d=new T.Object3D();for(let i=0;i<26;i++){d.rotation.y=i/26*6.2832;d.updateMatrix();im.setMatrixAt(i,d.matrix)}f.add(im);f.add(new T.Mesh(spin,met));e.add(f);g.fans.push(f);const bk=a(new T.CircleGeometry(.76,40),dk);bk.rotation.x=-Math.PI/2;bk.position.y=2.2;const h=new T.Mesh(new T.RingGeometry(.33,.61,40),hot);h.rotation.x=Math.PI/2;h.position.y=-3.05;e.add(h);const o=new T.Group();e.rotation.z=-Math.PI/2;o.add(e);o.position.set(x,y,z);o.rotation.z=pitch;g.add(o)};
 for(const s of [1,-1]){for(let i=0;i<4;i++)eng(29.6-.35*i,8.45+.05*i,s*(4.25+2.22*i),.10);eng(-28.6,12.0,s*2.9,0)}
 // 잔부품: 안테나·난간·점검구·피토관
 const cy=(a,b,r,m=B)=>{const A=new T.Vector3(...a),C=new T.Vector3(...b),k=new T.Mesh(new T.CylinderGeometry(r,r,A.distanceTo(C),8),m);k.position.copy(A).add(C).multiplyScalar(.5);k.quaternion.setFromUnitVectors(new T.Vector3(0,1,0),C.clone().sub(A).normalize());k.castShadow=true;g.add(k)};
 cy([46.2,4.1,0],[50.5,4.2,0],.05,met);cy([20,8.5,0],[19.2,11.2,0],.05);cy([12,8.4,0],[11.6,10.2,0],.04);cy([26,8.9,.4],[25.7,10.6,.4],.03);cy([19.2,11.2,0],[-32.5,16.6,0],.012,dk);
 for(let i=0;i<14;i++){const x=24-i*3.2;for(const s of [1,-1])cy([x,yt(x)-.35,s*1.7],[x,yt(x)+.55,s*1.75],.022,met)}for(const s of [1,-1])cy([24,yt(20)+.52,s*1.75],[-17.6,yt(-10)+.52,s*1.75],.018,met);
 for(const [x,w,d] of [[17,1.6,1.1],[4,2.2,1.4],[-9,1.4,1]])add(new T.BoxGeometry(w,.22,d),B,[x,yt(x)+.28,0]);
 // 글자 КМ
 {const c=document.createElement('canvas');c.width=512;c.height=256;const q=c.getContext('2d');q.fillStyle='#fff';q.font='900 230px "Noto Sans CJK KR","DejaVu Sans",sans-serif';q.textAlign='center';q.textBaseline='middle';q.fillText('КМ',256,138);const t=new T.CanvasTexture(c);t.anisotropy=8;for(const s of [1,-1]){const geo=grid(40,16,(u,v)=>{const x=lerp(0,7,s>0?1-u:u),y=lerp(4.7,7.3,v);return[-x+22,y,s*(hullZ(-x+22,y)+.02)]});const uv=[];for(let i=0;i<=40;i++)for(let j=0;j<=16;j++)uv.push(i/40,j/16);geo.setAttribute('uv',new T.Float32BufferAttribute(uv,2));const k=new T.Mesh(geo,new T.MeshStandardMaterial({color:'#d9dcd8',alphaMap:t,transparent:true,roughness:.6,side:T.DoubleSide,polygonOffset:true,polygonOffsetFactor:-2}));k.receiveShadow=true;g.add(k)}}
 // 항법등
 for(const [p,c] of [[[2,5.9,19.3],[.2,6,1.5]],[[2,5.9,-19.3],[8,.3,.15]],[[-46.2,8.4,0],[5,5,5]]]){const k=new T.Mesh(new T.SphereGeometry(.16,12,8),new T.MeshBasicMaterial({color:new T.Color(...c)}));k.position.set(...p);g.add(k)}
 return g}
export function init(st){const sc={scene:new T.Scene(),cam:new T.PerspectiveCamera(40,st.W/st.H,.15,30000),bloomTh:1.6};const S=sc.scene,R=st.R;
 const sun=new T.Vector3(-.80,.125,-.60).normalize(); // 뒤쪽 구름 사이 낮은 해
 const sky=bakeSky(st,{sun,cover:.78,sunCol:[8.5,6.2,4.1],amb:[.085,.115,.140],zen:[.06,.09,.13],hor:[.27,.325,.345],gapDir:Math.atan2(sun.z,sun.x),gap:.55});S.add(sky.dome);S.environment=sky.env;S.environmentIntensity=.8;
 Object.assign(st.G.exp,{value:1.42});st.G.gain.value.set(1.0,1.0,.985);st.G.lift.value.set(-.004,.004,.008);
 const O=makeOcean({wind:15.5,dir:.9,amp:1,chop:1.3});const sea=oceanMesh(O,sky,sun);S.add(sea);sea.U.shipOn.value=1;
 const ship=buildShip(sky);S.add(ship);
 const L=new T.DirectionalLight(new T.Color(1,.74,.50),2.6),D=new T.DirectionalLight(new T.Color(.74,.86,.95),1.15);for(const l of [L,D]){l.castShadow=true;l.shadow.mapSize.set(2048,2048);Object.assign(l.shadow.camera,{left:-54,right:54,top:34,bottom:-34,near:10,far:300});l.shadow.bias=-.0008;l.shadow.normalBias=.06;S.add(l,l.target)}
 // 물보라
 const NP=3000,r=rng(11),g=new T.InstancedBufferGeometry(),pl=new T.PlaneGeometry(1,1);g.index=pl.index;g.attributes.position=pl.attributes.position;g.attributes.uv=pl.attributes.uv;const a=[],b=[];for(let i=0;i<NP;i++){a.push(r(),r(),r(),r());b.push(r(),r(),r(),r())}g.setAttribute('a',new T.InstancedBufferAttribute(new Float32Array(a),4));g.setAttribute('b',new T.InstancedBufferAttribute(new Float32Array(b),4));g.instanceCount=NP;
 const SU={t:{value:0},ship:{value:new T.Vector3()},V:{value:V},pf:{value:puffTex(st)},sun:{value:sun},sky:{value:sky.tex}};const SM=new T.ShaderMaterial({uniforms:SU,transparent:true,depthWrite:false,premultipliedAlpha:true,blending:T.CustomBlending,blendSrc:T.OneFactor,blendDst:T.OneMinusSrcAlphaFactor,blendEquation:T.AddEquation,
  vertexShader:`attribute vec4 a,b;uniform float t,V;uniform vec3 ship;varying vec2 u;varying float al,wy,dr,D;varying vec3 vd;void main(){float s=a.y<.5?-1.:1.;float ty=a.x;dr=step(.80,b.x);float life=mix(1.5,3.3,a.z)*mix(1.,.55,dr);float age=fract(t/life+a.w*7.7+a.z*3.1)*life;float k=age/life;float x0=ship.x-V*age;vec3 p,v;
   if(ty<.62){p=vec3(x0+mix(2.,-13.,b.y),.3,s*mix(3.5,17.5,b.z));v=vec3(V*.30*(1.-b.y*.5),mix(4.,13.,b.w*b.w),s*mix(3.,15.,b.z));}
   else if(ty<.86){p=vec3(x0-4.,.3,s*mix(17.5,20.,b.z));v=vec3(V*.18,mix(6.,17.,b.w*b.w),s*mix(5.,17.,b.y));}
   else{p=vec3(x0-14.-10.*b.y,.4,s*4.*b.z);v=vec3(V*.22,mix(3.,9.,b.w),s*3.);}
   float drag=mix(1.5,.7,dr);p+=v*(1.-exp(-age*drag))/drag;p.y-=mix(.55,4.6,dr)*age*age*.5*mix(1.,1.7,dr);p.x-=7.*age;p.z+=3.*age;
   float sz=dr>.5?mix(.10,.42,b.y)*(1.+age):mix(1.5,3.,b.y)+age*mix(3.2,6.4,b.z);al=smoothstep(0.,.06,k)*pow(1.-k,1.5)*(dr>.5?.75:mix(.30,.55,b.w));vec4 q=viewMatrix*vec4(p,1.);float an=a.w*6.28+age*(b.y-.5)*.8;mat2 m=mat2(cos(an),-sin(an),sin(an),cos(an));vec2 o=m*position.xy*sz*(dr>.5?vec2(1.,1.):vec2(1.25,1.));q.xy+=o;al*=smoothstep(1.,9.,-q.z);D=-q.z;wy=p.y+dot(vec3(viewMatrix[0][1],viewMatrix[1][1],viewMatrix[2][1]).xy,o);u=(uv+floor(vec2(b.x*7.9,b.y*5.7))-2.*floor(floor(vec2(b.x*7.9,b.y*5.7))/2.))*.5;vd=normalize(p-cameraPosition);gl_Position=projectionMatrix*q;}`,
  fragmentShader:SKYMAP+`varying vec2 u;varying float al,wy,dr,D;varying vec3 vd;uniform sampler2D pf,sky;uniform vec3 sun;void main(){vec4 c=texture2D(pf,u);float a=(dr>.5?smoothstep(.55,.9,c.a)*smoothstep(.4,.6,c.g):c.a)*al*smoothstep(-.4,1.6,wy);if(a<.003)discard;float fs=pow(max(dot(vd,sun),0.),5.);vec3 l=vec3(.31,.36,.385)*(.45+.75*c.r)+vec3(2.6,1.85,1.2)*(.10*c.r+fs*.55*(1.-a*.6));vec3 fg=textureLod(sky,skyuv(normalize(vec3(vd.x,.012,vd.z))),3.).rgb;l=mix(l,fg,1.-exp(-D*.00018));gl_FragColor=vec4(l*a,a);}`});const spray=new T.Mesh(g,SM);spray.frustumCulled=false;spray.renderOrder=5;S.add(spray);
 // 비
 const NR=2600,rg=new T.InstancedBufferGeometry();rg.index=pl.index;rg.attributes.position=pl.attributes.position;rg.attributes.uv=pl.attributes.uv;const ra=[];for(let i=0;i<NR;i++)ra.push(r(),r(),r());rg.setAttribute('a',new T.InstancedBufferAttribute(new Float32Array(ra),3));rg.instanceCount=NR;const RU={t:{value:0},c0:{value:new T.Vector3()},c1:{value:new T.Vector3()},k:{value:1}};
 const rain=new T.Mesh(rg,new T.ShaderMaterial({uniforms:RU,transparent:true,depthWrite:false,blending:T.AdditiveBlending,vertexShader:`attribute vec3 a;uniform float t;uniform vec3 c0,c1;varying float al;void main(){vec3 B=vec3(26.,15.,26.);vec3 vel=vec3(-3.5,-10.,2.);vec3 p=mod(a*B+vel*t-c0+B*.5,B)-B*.5;vec4 q=viewMatrix*vec4(p+c1,1.);vec3 sv=normalize((viewMatrix*vec4(vel,0.)).xyz);vec2 dir=normalize(sv.xy+1e-4),nn=vec2(-dir.y,dir.x);q.xy+=dir*position.y*.24+nn*position.x*.0055;al=smoothstep(1.2,3.5,-q.z)*smoothstep(13.,6.,-q.z);gl_Position=projectionMatrix*q;}`,fragmentShader:`varying float al;uniform float k;void main(){gl_FragColor=vec4(vec3(.50,.56,.60)*al*.17*k,1.);}`}));rain.frustumCulled=false;rain.renderOrder=6;S.add(rain);
 const RT=st.rt(st.W>>1,st.H>>1,true),mc=new T.PerspectiveCamera();mc.near=.3;mc.far=4000;
 const N3=(s,t)=>Math.sin(t*s*1.0)+.6*Math.sin(t*s*2.13+1.7)+.35*Math.sin(t*s*4.7+.6);
 const pos=(x0,t)=>[x0+V*t,ALT+.35*Math.sin(t*1.3),0];
 sc.shots={
  pass:{frames:118,x0:-372,cam:(k,t)=>{const x=pos(-372,t)[0];const near=ss(-200,-30,x);return{p:[6,3.9+.18*N3(1.1,t),10.6],l:[lerp(-60,x>-46?x+20:-60,0)*1+0,lerp(6.4,15,ss(-120,-10,x)),lerp(1.5,6.5,near)],f:lerp(17,60,ss(-230,-22,x)),d:Math.max(20,6-x-44),a:.02,r:.010*N3(1.7,t)+.02*Math.exp(-Math.pow((x+5)/40,2))*N3(23,t)}}},
  side:{frames:105,x0:0,cam:(k,t)=>{const p=pos(0,t);return{p:[p[0]+lerp(40,16,k),7.4+.4*N3(.9,t),lerp(-96,-84,k)],l:[p[0]+lerp(8,-1,k)+.25*N3(5,t),9.4+.18*N3(6.1,t),0],f:lerp(43,46,k),d:88,a:.05,r:.012*N3(1.3,t)}}},
  rear:{frames:100,x0:500,cam:(k,t)=>{const p=pos(500,t);return{p:[p[0]-lerp(104,82,k),lerp(31,24,k)+.4*N3(1,t),lerp(-46,-34,k)],l:[p[0]+4,5.5,lerp(4,1,k)],f:44,d:95,a:.05,r:.012*N3(1.1,t)}}},
  engines:{frames:90,x0:900,cam:(k,t)=>{const p=pos(900,t);return{p:[p[0]+lerp(45,40.5,k),p[1]+lerp(9.6,10.4,k)+.05*N3(7,t),lerp(17.5,14.6,k)],l:[p[0]+lerp(27,24,k),p[1]+7.7,lerp(4.6,4,k)],f:42,d:lerp(17,14,k),a:.045,r:.006*N3(9,t)}}}};
 sc.begin=(sh,t)=>{O.update(20+sh.x0*.01+t);RU.t.value=t;const c=sh.cam(clamp(t*30/sh.frames),t,sc);RU.c0.value.set(...c.p)};
 sc.sub=(t,n,N,c,fr)=>{const sh=sc.cur,p=pos(sh.x0,t),cam=sc.cam;ship.position.set(...p);ship.rotation.set(.012*Math.sin(t*1.7+1),0,.006*Math.sin(t*1.3)+.008);for(const f of ship.fans)f.rotation.y=t*140+n*.7;SU.t.value=t+3;SU.ship.value.set(...p);sea.U.ship.value.set(...p);sea.U.time.value=t;sky.dome.position.copy(cam.position);sea.follow(cam);RU.c1.value.copy(cam.position);
  const jx=halton(2,n+1),jy=halton(3,n+1);const T0=new T.Vector3(p[0],8,0);L.target.position.copy(T0);L.position.copy(T0).addScaledVector(sun,150).add(new T.Vector3((jx-.5)*7,(jy-.5)*7,(jx-.5)*7));const az=jx*6.283+n*2.4,el=Math.asin(Math.sqrt(lerp(.10,1,jy)));D.target.position.copy(T0);D.position.copy(T0).add(new T.Vector3(Math.cos(el)*Math.cos(az),Math.sin(el),Math.cos(el)*Math.sin(az)).multiplyScalar(140));
  // 바다에 비친 비행체
  const tm=mirrorCam(cam,mc);sea.visible=spray.visible=rain.visible=sky.dome.visible=false;R.setRenderTarget(RT);R.setClearColor(0,0);R.clear();R.render(S,mc);sea.visible=spray.visible=rain.visible=sky.dome.visible=true;sea.U.tR.value=RT.texture;sea.U.tm.value.copy(tm);sea.U.useR.value=1};
 return sc}
