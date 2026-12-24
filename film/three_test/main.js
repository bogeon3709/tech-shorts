import * as T from 'three';
const q=new URLSearchParams(location.search), W=+(q.get('w')||540), H=+(q.get('h')||960);
const R=new T.WebGLRenderer({antialias:false,preserveDrawingBuffer:true}); R.setPixelRatio(1); R.setSize(W,H,false); R.autoClear=false;
R.toneMapping=T.NoToneMapping; R.outputColorSpace=T.LinearSRGBColorSpace; R.shadowMap.enabled=true; R.shadowMap.type=T.PCFShadowMap;
document.body.style.margin=0; document.body.appendChild(R.domElement);
let _s=7; const rnd=()=>{_s=(_s*16807)%2147483647;return _s/2147483647}, rr=(a,b)=>a+(b-a)*rnd();
const lerp=(a,b,t)=>a+(b-a)*t, clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)), ss=(a,b,x)=>{x=clamp((x-a)/(b-a));return x*x*(3-2*x)};
const spl=(pts)=>x=>{ // monotone-ish cubic through [x,y]
  const n=pts.length; if(x<=pts[0][0])return pts[0][1]; if(x>=pts[n-1][0])return pts[n-1][1];
  let i=0; while(x>pts[i+1][0])i++; const m=k=>k<=0||k>=n-1?((k<=0?(pts[1][1]-pts[0][1])/(pts[1][0]-pts[0][0]):(pts[n-1][1]-pts[n-2][1])/(pts[n-1][0]-pts[n-2][0]))):(pts[k+1][1]-pts[k-1][1])/(pts[k+1][0]-pts[k-1][0]);
  const h=pts[i+1][0]-pts[i][0],t=(x-pts[i][0])/h,t2=t*t,t3=t2*t;
  return (2*t3-3*t2+1)*pts[i][1]+(t3-2*t2+t)*h*m(i)+(-2*t3+3*t2)*pts[i+1][1]+(t3-t2)*h*m(i+1)};
const PAL=['#e9a27c','#a98bd6','#8fd0b0','#e58a9a','#8fb1e0','#d9cf7a','#c07fb8','#7cc3c9'].map(c=>new T.Color(c));
const NOISE=`float h1(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h1(i),h1(i+vec2(1,0)),f.x),mix(h1(i+vec2(0,1)),h1(i+vec2(1,1)),f.x),f.y);}
float fbm(vec2 p){float a=.5,s=0.;for(int i=0;i<4;i++){s+=a*vn(p);p=p*2.03+17.1;a*=.5;}return s;}`;
// ---------- 두 세계: real / clay ----------
const real=new T.Scene(), clay=new T.Scene();
const FOG=new T.Color(.185,.245,.205); real.fog=new T.FogExp2(FOG,0.0125); real.background=null;
const CF=new T.Color(.028,.026,.032); clay.fog=new T.FogExp2(CF,.011); clay.background=CF;
// 하늘(앞이 트인 안개 낀 숲길)
const sky=new T.Mesh(new T.SphereGeometry(300,32,24),new T.ShaderMaterial({side:T.BackSide,depthWrite:false,fog:false,vertexShader:`varying vec3 d;void main(){d=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
 fragmentShader:`varying vec3 d;void main(){vec3 n=normalize(d);float side=abs(n.z);vec3 c=mix(vec3(.185,.245,.205),vec3(.66,.72,.65),smoothstep(-.02,.45,n.y)*(1.-.55*smoothstep(.15,.8,side)));gl_FragColor=vec4(c,1.);}`})); sky.renderOrder=-10; real.add(sky);
// 반사용 환경맵
{const e=new T.Scene(); const g=new T.Mesh(new T.SphereGeometry(50,48,32),new T.ShaderMaterial({side:T.BackSide,vertexShader:`varying vec3 d;void main(){d=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
 fragmentShader:NOISE+`varying vec3 d;void main(){vec3 n=normalize(d);float az=atan(n.z,n.x);float gap=exp(-pow(n.z*2.1/max(.15,n.y+.12),2.));vec3 leaf=vec3(.018,.04,.022)*(0.5+1.6*fbm(vec2(az*14.,n.y*16.)));
 float tr=smoothstep(.55,.62,vn(vec2(az*22.,1.)));leaf=mix(leaf,vec3(.02,.017,.014),tr*.7);vec3 s=vec3(1.5,1.62,1.5);vec3 c=mix(leaf,s,gap*smoothstep(.0,.25,n.y)*smoothstep(.25,.5,fbm(vec2(az*9.,n.y*9.))+gap*.45));
 c+=vec3(.16,.2,.17)*exp(-abs(n.y)*9.);if(n.y<0.)c=mix(c,vec3(.02,.023,.023),smoothstep(0.,-.12,n.y));gl_FragColor=vec4(c,1.);}`})); e.add(g);
 const p=new T.PMREMGenerator(R); real.environment=p.fromScene(e,0,.1,100).texture; real.environmentIntensity=.95;
 const e2=new T.Scene(); e2.add(new T.Mesh(new T.SphereGeometry(50,24,16),new T.ShaderMaterial({side:T.BackSide,vertexShader:`varying vec3 d;void main(){d=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,fragmentShader:`varying vec3 d;void main(){float y=normalize(d).y;gl_FragColor=vec4(mix(vec3(.12,.11,.14),vec3(.62,.62,.66),smoothstep(-.4,.9,y)),1.);}`})));
 clay.environment=p.fromScene(e2).texture; clay.environmentIntensity=.8;}
const sunR=new T.DirectionalLight('#dfeadf',.9), sunC=new T.DirectionalLight('#fff3e6',2.3);
for(const [s,l] of [[real,sunR],[clay,sunC]]){l.castShadow=true;l.shadow.mapSize.set(1536,1536);Object.assign(l.shadow.camera,{left:-7,right:7,top:7,bottom:-7,near:1,far:40});l.shadow.bias=-.0006;l.shadow.normalBias=.02;s.add(l,l.target);}
// ---------- 자동차 (직접 그린 모양) ----------
const WX=[1.42,-1.36], WR=.345, AR=.415, WY=WR;
const fTop=spl([[-2.36,.93],[-2.2,.965],[-1.8,.955],[-1,.93],[.2,.915],[.8,.915],[1.5,.885],[2.05,.835],[2.3,.79]]);
const fHW=spl([[-2.36,.80],[-1.9,.885],[-1.3,.925],[-.5,.885],[.4,.88],[1.3,.905],[1.9,.87],[2.3,.79]]);
const fLow=spl([[-2.36,.40],[-1.9,.30],[-1,.215],[.9,.205],[1.9,.23],[2.3,.32]]);
const endR=x=>{const d=Math.min(2.34-x,x+2.40);return d<.13?Math.sqrt(1-Math.pow(1-clamp(d/.13),2)):1}; // 앞뒤 끝 둥글게
const arch=x=>{let y=fLow(x);for(const w of WX){const d=Math.abs(x-w);if(d<AR)y=Math.max(y,WY+Math.sqrt(AR*AR-d*d))}return y};
function sideZ(x,y){const m=.60;let z=fHW(x)*(y<m?1-.105*Math.pow((m-y)/.4,2):1-.07*Math.pow((y-m)/.28,2));
 for(const w of WX){const r=Math.hypot(x-w,y-WY);z+=.032*Math.exp(-Math.pow((r-AR)/.075,2))*(y>WY-.1?1:.3)}
 z+=.011*ss(.70,.725,y)*ss(-2.2,-1.6,x)*(1-ss(1.6,2.2,x)); return z*(1-.09*(1-endR(x)));}
function grid(nu,nv,f){const p=[],a=[],id=[];for(let i=0;i<=nu;i++)for(let j=0;j<=nv;j++){const r=f(i/nu,j/nv);p.push(r[0],r[1],r[2]);a.push(r[3]??0,r[4]??0)}
 for(let i=0;i<nu;i++)for(let j=0;j<nv;j++){const k=i*(nv+1)+j;id.push(k,k+nv+1,k+1,k+1,k+nv+1,k+nv+2)}
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setAttribute('aS',new T.Float32BufferAttribute(a,2));g.setIndex(id);g.computeVertexNormals();return g}
const bodyG=grid(460,120,(u,v)=>{ // v 0→1: 오른쪽 아래 → 지붕선 → 왼쪽 아래
  const x=lerp(-2.40,2.34,u), sg=v<.5?1:-1, w=v<.5?v*2:2-v*2, e=endR(x), yt0=fTop(x), yt=lerp(.62,yt0,.55+.45*e), sh=yt-.085, yb=Math.min(arch(x),sh-.02);
  if(w<.6){const y=lerp(yb,sh,w/.6);return [x,y,sg*sideZ(x,y),0,yt]}
  const th=(w-.6)/.4*Math.PI/2, k=.62; return [x,sh+(yt-sh)*Math.pow(Math.sin(th),k)+.018*Math.pow(Math.sin(th),6)*ss(.7,1.2,x)*(1-ss(1.9,2.3,x)), sg*sideZ(x,sh)*Math.pow(Math.max(0,Math.cos(th)),k),1,yt]});
const fRoof=spl([[-1.98,.93],[-1.6,1.02],[-1.1,1.18],[-.6,1.305],[-.2,1.335],[.12,1.29],[.45,1.115],[.80,.905]]);
const fCab=spl([[-1.98,.60],[-1.3,.715],[-.6,.765],[.2,.76],[.80,.70]]);
const cabG=grid(260,120,(u,v)=>{const x=lerp(-1.98,.80,u),sg=v<.5?1:-1,w=v<.5?v*2:2-v*2,yr=fRoof(x),yb=.86,h=Math.max(.001,yr-yb),th=w*Math.PI/2,k=.5;
  const yy=Math.pow(Math.sin(th),k)*h, cz=Math.pow(Math.max(0,Math.cos(th)),k); return [x,yb+yy,sg*fCab(x)*cz*(1-.42*yy),w,yr]});
const PAINT=new T.Color('#d0140c').convertSRGBToLinear();
function carMat(isClay,cab){const m=isClay?new T.MeshStandardMaterial({roughness:.75,side:T.DoubleSide}):new T.MeshPhysicalMaterial({color:PAINT,roughness:.42,metalness:.30,clearcoat:1,clearcoatRoughness:.045,side:T.DoubleSide});
 m.onBeforeCompile=s=>{s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nattribute vec2 aS;varying vec2 vS;varying vec3 vL;varying vec3 vN0;').replace('#include <begin_vertex>','#include <begin_vertex>\nvS=aS;vL=position;vN0=normal;');
 s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying vec2 vS;varying vec3 vL;varying vec3 vN0;float gGl,gTr,gGap;'+NOISE+`
 float seg(vec2 p,vec2 a,vec2 b){vec2 q=p-a,d=b-a;return length(q-d*clamp(dot(q,d)/dot(d,d),0.,1.));}
 float box(vec2 p,vec2 c,vec2 h,float r){vec2 d=abs(p-c)-h+r;return length(max(d,0.))+min(max(d.x,d.y),0.)-r;}
 void marks(){vec3 p=vL;float az=abs(p.z);gGl=9.;gTr=9.;gGap=9.;
 ${cab?`float roof=vS.y,w=vS.x;
  float sd=max(max(.965-p.y,p.y-(roof-.062)),max(p.x-(.60-(p.y-.93)*1.18),-(p.x+.96-(p.y-.95)*.62)));sd=max(sd,(w-.52)*.8);
  float ws=max(max(p.x-.70,.165-p.x),az-(.655-.42*(p.y-.9)))  ;ws=max(ws,-(vN0.y-.25)*.5);
  float rw=max(max(p.x+.92,-1.62-p.x),az-(.50+.0*p.y));rw=max(rw,-(vN0.y-.3)*.5);
  float bp=abs(p.x+.36+(p.y-.95)*.10)-.016; sd=max(sd,-bp);
  gGl=min(sd,min(ws,rw));gTr=abs(gGl-.006)-.0075;`:`
  float d=1e3;if(vS.x<.5){d=min(d,seg(p.xy,vec2(.70,.26),vec2(.74,.86)));d=min(d,seg(p.xy,vec2(-.50,.30),vec2(-.42,.86)));d=min(d,seg(p.xy,vec2(.70,.26),vec2(-.50,.27)));
   d=min(d,seg(p.xy,vec2(1.96,.40),vec2(1.93,.80)));d=min(d,seg(p.xy,vec2(-1.93,.42),vec2(-1.90,.86)));}
  else{d=min(d,abs(box(vec2(p.x,p.z),vec2(1.38,0.),vec2(.62,.70),.07)));d=min(d,abs(box(vec2(p.x,p.z),vec2(-2.10,0.),vec2(.16,.64),.04)));}
  gGap=d-.0042;gTr=vS.x<.5?abs(p.y-.285)-.010+step(1.0,p.x)+step(.92,-p.x):9.;`}}`).replace('#include <color_fragment>',`#include <color_fragment>\nmarks();float aa=max(fwidth(vL.x)+fwidth(vL.y),.0008);float kg=smoothstep(aa,-aa,gGl),kt=smoothstep(aa,-aa,gTr),kp=smoothstep(aa,-aa,gGap);
 ${isClay?(cab?`diffuseColor.rgb=mix(vec3(.80,.36,.20),vec3(.42,.27,.68),kg);`:`{float x=vL.x;vec3 c=vS.x>.5&&x>.74?vec3(.28,.45,.75):(x>.72?vec3(.80,.36,.20):(x>-.46?vec3(.28,.64,.42):(vS.x>.5&&x<-1.93?vec3(.76,.68,.22):vec3(.80,.36,.20))));diffuseColor.rgb=c;}`)+`diffuseColor.rgb*=1.-.55*kp;diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.78,.25,.32),kt);`
  :`diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.006,.008,.008),kg);diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.75),kt);diffuseColor.rgb*=1.-.93*kp;`}`);
 if(!isClay){s.fragmentShader=s.fragmentShader.replace('#include <opaque_fragment>','outgoingLight*=mix(1.,.30,kg);\n#include <opaque_fragment>').replace('#include <roughnessmap_fragment>','#include <roughnessmap_fragment>\nroughnessFactor=mix(mix(roughnessFactor,.10,kg),.16,kt);')
  .replace('#include <metalnessmap_fragment>','#include <metalnessmap_fragment>\nmetalnessFactor=mix(mix(metalnessFactor,0.,kg),1.,kt);metalnessFactor*=1.-kp;')
  .replace('#include <clearcoat_normal_fragment_begin>',`#include <clearcoat_normal_fragment_begin>
   {vec2 wp=(vS.x>.5||${cab?'true':'false'}?vL.xz:vL.xy)*95.;vec2 ip=floor(wp),fp=fract(wp)-.5;float hh=h1(ip);vec2 o=(vec2(h1(ip+3.),h1(ip+7.))-.5)*.5;float r=length(fp-o),rad=.12+.2*hh;if(hh>.62&&r<rad){vec2 g=(fp-o)/rad;clearcoatNormal=normalize(clearcoatNormal+(viewMatrix*vec4(g.x,0.,g.y,0.)).xyz*.30);}}`);}
 };m.customProgramCacheKey=()=>`${isClay}${cab}`;return m}
const std=(o)=>new T.MeshStandardMaterial(o), chrome=std({color:'#c9ced0',metalness:1,roughness:.12}), black=std({color:'#060707',roughness:.7}), rubber=std({color:'#0b0b0c',roughness:.55}), rim=std({color:'#8d9294',metalness:1,roughness:.24}),dark=std({color:'#101112',metalness:.6,roughness:.4});
const headM=new T.MeshBasicMaterial({color:new T.Color(5.2,4.5,3.5)}), tailM=new T.MeshBasicMaterial({color:new T.Color(2.3,.075,0),fog:false});
const cl=i=>std({color:PAL[i],roughness:.8});const C=[0,1,2,3,4,5,6,7].map(cl);
function lathe(pts,seg=72){return new T.LatheGeometry(pts.map(p=>new T.Vector2(...p)),seg)}
function wheel(cy){const g=new T.Group();const m=cy?[C[2],C[3],C[5],C[4]]:[rubber,rim,dark,chrome];
 const tp=[];const w=.115;for(let i=0;i<=26;i++){const a=i/26*Math.PI;tp.push([.235+(WR-.235)*Math.pow(Math.sin(a),.42),-w*Math.cos(a)*(1+.06*Math.sin(a))])}
 g.add(new T.Mesh(lathe(tp),m[0]));
 for(const yy of [-.045,-.015,.015,.045]){const r=new T.Mesh(new T.TorusGeometry(WR+.0005,.0035,6,90),cy?C[2]:black);r.rotation.x=Math.PI/2;r.position.y=yy;g.add(r)}
 g.add(new T.Mesh(lathe([[.245,.112],[.25,.10],[.225,.088],[.215,.03],[.21,-.08]]),m[1]));{const k=new T.Mesh(lathe([[0,-.06],[.24,-.06]]),cy?C[1]:black);k.material.side=T.DoubleSide;g.add(k)}
 g.add(new T.Mesh(lathe([[.0,.012],[.165,.012],[.165,-.01],[.0,-.01]]),m[2])); // 디스크
 for(let i=0;i<5;i++){const s=new T.Shape();s.moveTo(-.036,.03);s.lineTo(-.056,.222);s.lineTo(.056,.222);s.lineTo(.036,.03);s.closePath();const eg=new T.ExtrudeGeometry(s,{depth:.022,bevelEnabled:true,bevelSize:.008,bevelThickness:.012,bevelSegments:3});eg.rotateX(Math.PI/2);const k=new T.Mesh(eg,m[1]);k.position.y=.088;const h=new T.Group();h.add(k);h.rotation.y=i*Math.PI*2/5;g.add(h)}
 g.add(new T.Mesh(lathe([[0,.112],[.03,.110],[.05,.098],[.055,.06]]),m[3]));
 const o=new T.Group();g.rotation.x=Math.PI/2;o.add(g);const sp=new T.Group();sp.add(o);return sp}
function rbox(w,h,d,r=.02){const s=new T.Shape(),a=w/2-r,b=h/2-r;s.moveTo(-a,-b-r);s.lineTo(a,-b-r);s.absarc(a,-b,r,-Math.PI/2,0);s.lineTo(a+r,b);s.absarc(a,b,r,0,Math.PI/2);s.lineTo(-a,b+r);s.absarc(-a,b,r,Math.PI/2,Math.PI);s.lineTo(-a-r,-b);s.absarc(-a,-b,r,Math.PI,Math.PI*1.5);const g=new T.ExtrudeGeometry(s,{depth:d-2*Math.min(r,.012),bevelEnabled:true,bevelSize:Math.min(r,.012),bevelThickness:Math.min(r,.012),bevelSegments:3,curveSegments:8});g.translate(0,0,-d/2+Math.min(r,.012));return g}
function makeCar(cy){const g=new T.Group(),M=(geo,m,x=0,y=0,z=0,ry=0)=>{const k=new T.Mesh(geo,m);k.position.set(x,y,z);k.rotation.y=ry;g.add(k);return k};
 M(bodyG,carMat(cy,false));M(cabG,carMat(cy,true));
 M(new T.BoxGeometry(4.3,.42,1.26),cy?C[1]:black,-.02,.48,0);M(new T.BoxGeometry(1.9,.12,1.5),cy?C[1]:black,.02,.25,0);
 // 앞뒤 얼굴 (z 방향으로 넓은 판 → y축 90도)
 const P=Math.PI/2;
 M(rbox(1.40,.36,.06,.05),cy?C[0]:std({color:PAINT,metalness:.5,roughness:.3}),2.30,.62,0,P);
 M(rbox(1.36,.225,.05,.06),cy?C[1]:black,2.325,.655,0,P);
 for(let i=0;i<5;i++)M(rbox(.80,.007,.02,.003),cy?C[4]:chrome,2.352,.585+i*.034,0,P);
 for(const z of [-.545,.545]){const ring=M(new T.TorusGeometry(.098,.012,10,48),cy?C[5]:chrome,2.352,.655,z,P);const b=M(new T.SphereGeometry(.09,32,16),cy?C[5]:headM,2.325,.655,z);b.scale.set(.42,1,1);}
 M(rbox(1.62,.085,.09,.03),cy?C[3]:chrome,2.37,.455,0,P);M(rbox(1.56,.13,.06,.03),cy?C[1]:black,2.29,.345,0,P);
 M(rbox(1.42,.40,.05,.05),cy?C[0]:std({color:PAINT,metalness:.5,roughness:.3}),-2.375,.68,0,P);
 M(rbox(1.38,.13,.05,.04),cy?C[1]:black,-2.395,.745,0,P);
 for(const s of [-1,1])for(let i=0;i<2;i++)M(rbox(.27,.05+0*i,.03,.02),cy?C[3]:tailM,-2.418,.745,s*(.51-.30*i),P);
 M(rbox(1.62,.085,.09,.03),cy?C[3]:chrome,-2.43,.54,0,P);M(rbox(.36,.10,.02,.01),cy?C[5]:std({color:'#cfd3cf',roughness:.5}),-2.425,.65,0,P);
 for(const z of [-.45,.45]){const e=M(new T.CylinderGeometry(.036,.036,.22,24,1,true),cy?C[2]:chrome,-2.36,.33,z);e.rotation.z=P;e.material.side=T.DoubleSide}
 for(const s of [-1,1]){const m=M(new T.SphereGeometry(.075,24,16),cy?C[2]:chrome,.47,1.0,s*.90);m.scale.set(.9,.62,1.05);const st=M(new T.CylinderGeometry(.012,.014,.12,10),cy?C[2]:chrome,.48,.95,s*.855);st.rotation.x=s*.7;M(rbox(.14,.018,.022,.008),cy?C[5]:chrome,-.33,.79,s*(sideZ(-.33,.79)+.012))}
 g.wheels=[];for(const x of WX)for(const s of [1,-1]){const w=wheel(cy);const o=new T.Group();o.position.set(x,WY,s*.77);if(s<0)o.rotation.y=Math.PI;o.add(w);o.sg=s;g.add(o);g.wheels.push([w,s])}
 g.traverse(k=>{if(k.isMesh){k.castShadow=k.receiveShadow=true}});return g}
const carR=makeCar(false),carC=makeCar(true);real.add(carR);clay.add(carC);
// ---------- 숲 ----------
const LEN=520,X0=-90,leafT=(()=>{const c=document.createElement('canvas');c.width=c.height=512;const g=c.getContext('2d');g.lineCap='round';
 const twig=(x,y,a,L,d)=>{const n=d?16:46;for(let i=0;i<n;i++){const t=(i+.5)/n,px=x+Math.cos(a)*L*t,py=y+Math.sin(a)*L*t+(d?6:26)*t*t;if(!d){if(i%2===0)for(const sd of [-1,1])twig(px,py,a+sd*rr(.7,1.05),(1-t*.82)*rr(110,165),1)}
  else for(const sd of [-1,1]){const l=rr(11,21)*(1-t*.5),b=a+sd*rr(.5,.95),v=38+rnd()*100;g.strokeStyle=`rgb(${v*.40|0},${v|0},${v*.36|0})`;g.lineWidth=rr(2.4,4.2);g.beginPath();g.moveTo(px,py);g.lineTo(px+Math.cos(b)*l,py+Math.sin(b)*l);g.stroke()}}
  g.strokeStyle='#2a2116';g.lineWidth=d?1.6:4;g.beginPath();g.moveTo(x,y);g.lineTo(x+Math.cos(a)*L*.95,y+Math.sin(a)*L*.95);g.stroke()};twig(30,235,0,440,0);
 const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.generateMipmaps=true;t.minFilter=T.LinearMipmapLinearFilter;return t})();
const barkM=std({color:'#1d1815',roughness:.95});barkM.onBeforeCompile=s=>{s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec2 vB;').replace('#include <begin_vertex>',`#include <begin_vertex>\nvB=vec2(uv.x*26.,uv.y*30.);`);
 s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying vec2 vB;'+NOISE).replace('#include <color_fragment>','#include <color_fragment>\nfloat bk=fbm(vec2(vB.x*1.6+fbm(vB*vec2(.4,.5))*2.,vB.y*.35));diffuseColor.rgb*=.25+2.1*bk*bk;diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.018,.045,.016),smoothstep(.45,.7,fbm(vB*vec2(.3,.4)+4.)));')};
const leafM=new T.MeshLambertMaterial({map:leafT,alphaTest:.42,side:T.DoubleSide,color:'#9fc49a'});
const CH=26,NC=Math.ceil(LEN/CH);const D=new T.Object3D();
for(let c=0;c<NC;c++){const cx=X0+c*CH,tr=[],lv=[],bl=[],un=[];
 for(let i=0;i<20;i++){const near=i<7,sd=i%2?1:-1,z=sd*(near?rr(9.2,13.5):rr(14,40)),x=cx+rnd()*CH,r=near?rr(.38,.85):rr(.35,.7);tr.push([x,z,r]);
  const n=near?46:22;for(let k=0;k<n;k++){const h=near?rr(3.4,26):rr(1.5,30);const a=rnd()*6.28,S=rr(2.4,4.6),ro=r*.5+S*.45;lv.push([x+Math.cos(a)*ro,h,z+Math.sin(a)*ro,S,-a])}
  if(i<12)for(let k=0;k<4;k++)bl.push([x+rr(-1.3,1.3),rr(4.6,8.4)+k*.5,z+rr(-1,1),rr(1.4,2.5)])}
 for(let i=0;i<46;i++){const sd=i%2?1:-1;un.push([cx+rnd()*CH,rr(-.1,.5),sd*rr(7.2,17),rr(1,2.3),rnd()*6.28])}
 const tg=new T.CylinderGeometry(.6,1.15,62,16,1,true);tg.translate(0,31,0);
 const im=new T.InstancedMesh(tg,barkM,tr.length),ic=new T.InstancedMesh(new T.CylinderGeometry(.5,.7,8,7),std({roughness:.9,flatShading:true}),tr.length);
 tr.forEach(([x,z,r],i)=>{D.position.set(x,-.3,z);D.rotation.set(rr(-.02,.02),rnd()*6,rr(-.02,.02));D.scale.set(r,1,r);D.updateMatrix();im.setMatrixAt(i,D.matrix);D.position.y=3;D.scale.set(r*.55,.9,r*.55);D.updateMatrix();ic.setMatrixAt(i,D.matrix);ic.setColorAt(i,PAL[(rnd()*8)|0])});
 const lg=new T.PlaneGeometry(1,1,1,1);const il=new T.InstancedMesh(lg,leafM,lv.length+un.length);
 lv.forEach(([x,y,z,s,a],i)=>{D.position.set(x,y,z);D.rotation.set(rr(-1.25,-.25)*(rnd()<.5?1:-1),a,rr(-.45,.1),'YZX');D.scale.set(s,s,s);D.updateMatrix();il.setMatrixAt(i,D.matrix);il.setColorAt(i,new T.Color().setHSL(rr(.27,.36),.35,rr(.28,.62)))});
 un.forEach(([x,y,z,s,a],i)=>{D.position.set(x,y+s*.35,z);D.rotation.set(rr(-.5,.2),a,rr(.5,1.5),'YZX');D.scale.set(s,s,s);D.updateMatrix();il.setMatrixAt(lv.length+i,D.matrix);il.setColorAt(lv.length+i,new T.Color().setHSL(rr(.24,.33),.55,rr(.3,.6)))});
 const ib=new T.InstancedMesh(new T.IcosahedronGeometry(1,1),std({roughness:.85,flatShading:true}),bl.length);bl.forEach(([x,y,z,s],i)=>{D.position.set(x,y,z);D.rotation.set(rnd()*6,rnd()*6,0);D.scale.set(s,s*rr(.8,1.1),s);D.updateMatrix();ib.setMatrixAt(i,D.matrix);ib.setColorAt(i,PAL[(rnd()*8)|0])});
 for(const m of [im,ic,il,ib]){m.computeBoundingSphere()}real.add(im,il);clay.add(ic,ib)}
// 땅
const gnd=new T.PlaneGeometry(LEN,120,1,1);gnd.rotateX(-Math.PI/2);gnd.translate(X0+LEN/2,-.06,0);
const gm=std({color:'#1b2413',roughness:.95});gm.onBeforeCompile=s=>{s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vG;').replace('#include <begin_vertex>','#include <begin_vertex>\nvG=position;');s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying vec3 vG;'+NOISE).replace('#include <color_fragment>','#include <color_fragment>\nfloat n=fbm(vG.xz*3.);diffuseColor.rgb=mix(vec3(.02,.014,.009),vec3(.03,.065,.014),smoothstep(.3,.65,fbm(vG.xz*.6)))*(.4+1.4*n);')};
real.add(new T.Mesh(gnd,gm));{const m=new T.Mesh(gnd,std({color:'#5fae8a',roughness:.95}));m.receiveShadow=true;clay.add(m)}
// 가드레일
for(const cy of [0,1]){const S=cy?clay:real;for(const s of [-1,1]){const r=new T.Mesh(new T.BoxGeometry(LEN,.26,.05),cy?C[3]:std({color:'#5b615e',metalness:.8,roughness:.45}));r.position.set(X0+LEN/2,.62,s*6.7);S.add(r);
 const n=Math.floor(LEN/4),p=new T.InstancedMesh(new T.BoxGeometry(.1,.75,.12),cy?C[5]:std({color:'#2a2c2a',roughness:.8}),n),f=new T.InstancedMesh(new T.BoxGeometry(.03,.08,.03),cy?C[4]:new T.MeshBasicMaterial({color:new T.Color(1.6,.18,.05)}),n);for(let i=0;i<n;i++){D.rotation.set(0,0,0);D.scale.set(1,1,1);D.position.set(X0+i*4,.36,s*6.78);D.updateMatrix();p.setMatrixAt(i,D.matrix);D.position.set(X0+i*4,.80,s*6.7);D.updateMatrix();f.setMatrixAt(i,D.matrix)}S.add(p,f)}}
// 도로: 진짜 = 젖은 반사, 블록 = 단색
const RW=11.6,rg=new T.PlaneGeometry(LEN,RW,1,1);rg.rotateX(-Math.PI/2);rg.translate(X0+LEN/2,0,0);
const refl=new T.WebGLRenderTarget(Math.round(W*.5),Math.round(H*.5),{type:T.HalfFloatType});const U={tR:{value:refl.texture},tm:{value:new T.Matrix4()},car:{value:0},seed:{value:0},fogC:{value:FOG},time:{value:0},hl:{value:1}};
const LINES=`float lineMask(vec2 p){float w=smoothstep(.075,.06,abs(abs(p.y)-3.75));float d=step(fract(p.x/9.),.42)*smoothstep(.075,.06,abs(p.y));return max(w,d);}`;
const roadM=new T.ShaderMaterial({uniforms:U,vertexShader:`varying vec3 w;varying vec4 r;uniform mat4 tm;void main(){vec4 q=modelMatrix*vec4(position,1.);w=q.xyz;r=tm*q;gl_Position=projectionMatrix*viewMatrix*q;}`,
 fragmentShader:NOISE+LINES+`varying vec3 w;varying vec4 r;uniform sampler2D tR;uniform float car,seed,time,hl;uniform vec3 fogC;
 void main(){vec2 p=w.xz;vec3 V=cameraPosition-w;float D=length(V);V/=D;float lod=smoothstep(45.,8.,D);
 float pud=smoothstep(.40,.60,fbm(p*vec2(.16,.45)+3.)+.10*smoothstep(.55,0.,abs(abs(abs(p.y)-1.9)-.78)));float g=mix(.5,vn(p*95.)*.6+vn(p*210.)*.4,lod);
 vec3 alb=vec3(.016,.017,.018)*(.55+.9*g);float ln=lineMask(p)*(.72+.28*vn(p*9.));alb=mix(alb,vec3(.42,.43,.41),ln);
 float ao=1.;vec2 c=vec2(p.x-car,p.y-1.9);vec2 q=abs(c)-vec2(2.05,.72);float dd=length(max(q,0.))+min(max(q.x,q.y),0.);ao=mix(.10,1.,smoothstep(-.25,.62,dd));
 float rough=mix(.60,.10,pud)*(1.-.25*ln);float n1=h1(gl_FragCoord.xy*.731+seed*17.3),n2=h1(gl_FragCoord.yx*.517+seed*9.7+4.);
 vec2 rip=(vec2(vn(p*14.+time*3.),vn(p*14.+31.-time*3.))-.5)*.010+(vec2(vn(p*60.),vn(p*60.+9.))-.5)*.03*(1.-pud)*lod;
 vec3 rc=vec3(0.);for(int i=0;i<4;i++){float k=(float(i)+n1)/4.;float a=(float(i)+n2)*2.39996;vec2 o=vec2(cos(a)*.18,sin(a))*sqrt(k)*rough*.13;vec2 uv=r.xy/r.w+rip+o;rc+=texture2D(tR,clamp(uv,.001,.999)).rgb;}rc/=4.;
 float F=mix(.045,1.,pow(1.-clamp(V.y,0.,1.),4.2));F*=mix(.55,1.,pud);
 vec3 col=alb*vec3(.62,.70,.64)*ao+rc*F*mix(.55,1.,ao);
 // 전조등·후미등이 젖은 길에 번지는 빛
 float fx=p.x-car-2.4;for(int s=0;s<2;s++){float zz=p.y-1.9-(s==0?-.55:.55);float cone=exp(-pow(zz/(.35+.13*max(fx,0.)),2.))*smoothstep(.3,3.,fx)*exp(-max(fx,0.)*.085);col+=hl*(alb*9.+.012)*vec3(1.,.86,.66)*cone;}
 float bx=-(p.x-car+2.4);col+=vec3(.55,.012,.006)*(alb*3.+.03)*smoothstep(-.1,.5,bx)*exp(-max(bx,0.)*.75)*exp(-pow((p.y-1.9)/.9,2.));
 float f=1.-exp(-pow(D*0.0125,2.));col=mix(col,fogC,f);gl_FragColor=vec4(col,1.);}`});
const road=new T.Mesh(rg,roadM);real.add(road);
{const m=std({color:'#3a3f45',roughness:.9});m.onBeforeCompile=s=>{s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vG;').replace('#include <begin_vertex>','#include <begin_vertex>\nvG=position;');s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying vec3 vG;'+LINES).replace('#include <color_fragment>','#include <color_fragment>\nfloat e=step(abs(abs(vG.z)-3.75),.07),d=step(fract(vG.x/9.),.42)*step(abs(vG.z),.07);diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.6),e);diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.85,.52,.08),d);')};const k=new T.Mesh(rg,m);k.receiveShadow=true;clay.add(k)}
// ---------- 물보라·비·빛줄기 ----------
const VEL=23,SPN=520;const sg=new T.InstancedBufferGeometry();{const b=new T.PlaneGeometry(1,1);sg.index=b.index;sg.attributes.position=b.attributes.position;sg.attributes.uv=b.attributes.uv;const a=[];for(let i=0;i<SPN;i++)a.push(i/SPN+rnd()*.002,rnd(),rnd(),rnd());sg.setAttribute('a',new T.InstancedBufferAttribute(new Float32Array(a),4));sg.instanceCount=SPN}
const sprU={time:{value:0},car:{value:0},vel:{value:VEL},fogC:{value:FOG},amt:{value:1}};
const spray=new T.Mesh(sg,new T.ShaderMaterial({uniforms:sprU,transparent:true,depthWrite:false,vertexShader:`attribute vec4 a;uniform float time,car,vel;varying vec2 u;varying float al;varying float fine;void main(){u=uv;float rear=step(.36,a.y);float s=a.z<.5?-1.:1.;float life=mix(.45,1.15,a.w);float age=fract(time/life+a.x*7.31+a.w*3.)*life;fine=step(.62,fract(a.w*17.3));
 float bx=car-vel*age+mix(1.42,-1.36,rear);vec3 p=vec3(bx-.25,.06,1.9+s*.77);vec2 r=vec2(fract(a.x*91.7),fract(a.y*57.3));p.x+=vel*(mix(.10,.55,r.x))*age*exp(-age*1.4);p.z+=s*(.1+1.5*r.y*r.y)*age*1.5+(r.x-.5)*.35*age*3.;float vy=mix(1.0,3.1,r.y);p.y+=vy*age*.8-1.9*age*age*mix(.35,1.,fine);p.y=max(p.y,.02);
 float sz=fine>.5?mix(.02,.05,r.x):mix(.12,.85,age/life)*mix(.7,1.2,r.y);al=smoothstep(0.,.04,age)*pow(1.-age/life,1.6)*(fine>.5?.5:.10);vec4 v=viewMatrix*vec4(p,1.);v.xy+=position.xy*sz*(fine>.5?vec2(1.,1.8):vec2(1.));al*=smoothstep(.5,2.2,-v.z);gl_Position=projectionMatrix*v;}`,
 fragmentShader:NOISE+`varying vec2 u;varying float al;varying float fine;uniform float amt;void main(){float d=length(u-.5)*2.;float n=fine>.5?1.:.35+1.1*vn(u*5.+al*40.);float k=smoothstep(1.,.0,d)*al*n*amt;if(k<.003)discard;gl_FragColor=vec4(vec3(.62,.68,.65),k);}`}));spray.frustumCulled=false;real.add(spray);
const RN=1500,rag=new T.InstancedBufferGeometry();{const b=new T.PlaneGeometry(1,1);rag.index=b.index;rag.attributes.position=b.attributes.position;rag.attributes.uv=b.attributes.uv;const a=[];for(let i=0;i<RN;i++)a.push(rnd(),rnd(),rnd());rag.setAttribute('a',new T.InstancedBufferAttribute(new Float32Array(a),3));rag.instanceCount=RN}
const rainU={time:{value:0},cam:{value:new T.Vector3()},camN:{value:new T.Vector3()}};const rain=new T.Mesh(rag,new T.ShaderMaterial({uniforms:rainU,transparent:true,depthWrite:false,blending:T.AdditiveBlending,vertexShader:`attribute vec3 a;uniform float time;uniform vec3 cam,camN;varying float al;void main(){vec3 B=vec3(16.,9.,16.);vec3 w=a*B+vec3(0.,-time*9.5,0.);vec3 p=mod(w-cam+B*.5,B)-B*.5+camN;vec4 v=viewMatrix*vec4(p,1.);v.x+=position.x*.0045;v.y+=position.y*.24;al=smoothstep(.8,2.5,-v.z)*smoothstep(9.,4.,-v.z);gl_Position=projectionMatrix*v;}`,fragmentShader:`varying float al;void main(){gl_FragColor=vec4(vec3(.55,.62,.58)*al*.20*1.,1.);}`}));rain.frustumCulled=false;real.add(rain);
for(let i=0;i<34;i++){const g=new T.PlaneGeometry(rr(2.2,5),36);const m=new T.Mesh(g,new T.ShaderMaterial({transparent:true,depthWrite:false,blending:T.AdditiveBlending,side:T.DoubleSide,uniforms:{k:{value:rr(.05,.13)}},vertexShader:`varying vec2 u;varying float dz;void main(){u=uv;vec4 v=modelViewMatrix*vec4(position,1.);dz=-v.z;gl_Position=projectionMatrix*v;}`,fragmentShader:`varying vec2 u;varying float dz;uniform float k;void main(){float a=pow(sin(u.x*3.1416),2.)*smoothstep(0.,.5,u.y)*smoothstep(1.,.75,u.y)*k*smoothstep(6.,22.,dz)*exp(-dz*.012);gl_FragColor=vec4(vec3(.80,.90,.78)*a,1.);}`}));m.position.set(X0+rnd()*LEN,13,(i%2?1:-1)*rr(4,13));m.rotation.set(0,Math.PI/2+rr(-.4,.4),(i%2?1:-1)*rr(.25,.42),'YXZ');real.add(m)}
// 전조등 번짐
const flT=(()=>{const c=document.createElement('canvas');c.width=c.height=128;const g=c.getContext('2d'),r=g.createRadialGradient(64,64,0,64,64,64);r.addColorStop(0,'rgba(255,255,255,1)');r.addColorStop(.12,'rgba(255,255,255,.45)');r.addColorStop(.4,'rgba(255,255,255,.09)');r.addColorStop(1,'rgba(255,255,255,0)');g.fillStyle=r;g.fillRect(0,0,128,128);return new T.CanvasTexture(c)})();
const fl=[];for(const z of [-.545,.545])for(const b of [0,1]){const s=new T.Sprite(new T.SpriteMaterial({map:flT,blending:T.AdditiveBlending,depthWrite:false,depthTest:false,transparent:true,fog:false,color:b?new T.Color(.55,.03,.008):new T.Color(.30,.25,.17)}));s.position.set(b?-2.47:2.42,b?.745:.655,b?z*.72:z);s.b=b;carR.add(s);fl.push(s)}
// ---------- 카메라 컷 ----------
const FPS=30,Z=1.9;
const SH=[ // [길이, 모드(0블록,1실사,2전환), 시작 x, 함수(진행 k, 초 t, 차 x)→{p,l,f(각도),d(초점),a(조리개)}]
 [54,0,20,(k,t,x)=>({p:[20+3.4,.42,.15],l:[20+14,.75,.55],f:52,d:9,a:.004}),t=>(t-.06)],
 [36,0,60,(k,t,x)=>({p:[x+2.55-.5*k,.40,Z+1.75],l:[x+1.0,.44,Z+.35],f:50,d:1.7,a:.007})],
 [78,2,95,(k,t,x)=>({p:[x+lerp(-3.9,3.3,ss(0,1,k)),lerp(1.35,.95,k),Z+lerp(3.9,4.1,k)],l:[x+lerp(-.35,.25,k),.66,Z],f:54,d:4.4,a:.006})],
 [48,1,150,(k,t,x)=>({p:[x+lerp(7.4,5.7,k),lerp(.50,.62,k),Z-lerp(1.9,1.1,k)],l:[x+1.5,.66,Z-.12],f:40,d:4.6,a:.010})],
 [36,1,190,(k,t,x)=>({p:[x-3.35+.4*k,.34,Z+1.62],l:[x-1.0,.46,Z+.45],f:50,d:2.0,a:.008})],
 [54,1,225,(k,t,x)=>({p:[x-lerp(4.6,6.4,k),lerp(.95,1.5,k),Z-lerp(1.9,.4,k)],l:[x+.8,.72,Z-.1],f:46,d:4.2,a:.008})],
 [54,1,280,(k,t,x)=>({p:[280+24,.36,.25],l:[280+36,1.1,.75],f:46,d:12,a:.004}),t=>t+1.02]];
let acc=0;const ST=SH.map(s=>{const a=acc;acc+=s[0];return a});window.TOTAL=acc;window.CUTS=ST;
const cam=new T.PerspectiveCamera(50,W/H,.08,420);
function setup(fr){let i=SH.length-1;while(i>0&&fr<ST[i])i--;const s=SH[i],t0=(fr-ST[i])/FPS,k=clamp((fr-ST[i])/s[0]);const t=s[4]?s[4](t0):t0;const x=s[2]+VEL*t;const c=s[3](k,t,x);const gt=fr/FPS;
 const bob=.006*Math.sin(gt*31)+.004*Math.sin(gt*47+1);for(const g of [carR,carC]){g.position.set(x,bob,Z);g.rotation.z=.003*Math.sin(gt*13);for(const [w,sd] of g.wheels)w.rotation.z=-sd*x/WR}
 cam.fov=c.f;const sh=.012;cam.position.set(c.p[0]+sh*Math.sin(gt*9.1)*.6,c.p[1]+sh*Math.sin(gt*12.3+1)*.6,c.p[2]+sh*Math.sin(gt*7.7+2)*.6);cam.lookAt(...c.l);cam.rotateZ(.006*Math.sin(gt*3.1));cam.aspect=W/H;cam.updateProjectionMatrix();
 sprU.time.value=gt;sprU.car.value=x;U.car.value=x;U.time.value=gt;rainU.camN.value.copy(cam.position);
 return{mode:s[1],k,x,c}}
// 후처리
const rt=(w,h,d=false,t=T.HalfFloatType)=>new T.WebGLRenderTarget(w,h,{type:t,depthBuffer:d});
const A=rt(W,H,true),B=rt(W,H,true);A.depthTexture=new T.DepthTexture(W,H);const AC=rt(W,H,false,T.FloatType);const b1=rt(W>>2,H>>2),b2=rt(W>>2,H>>2),b3=rt(W>>4,H>>4),b4=rt(W>>4,H>>4);
const fs=new T.Mesh(new T.PlaneGeometry(2,2)),fsS=new T.Scene(),fsC=new T.Camera();fsS.add(fs);fs.frustumCulled=false;const FV='varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}';
const pm=(f,un,o={})=>new T.ShaderMaterial({vertexShader:FV,fragmentShader:'varying vec2 u;'+f,uniforms:un,depthTest:false,depthWrite:false,...o});const pass=(m,t)=>{fs.material=m;R.setRenderTarget(t);R.render(fsS,fsC)};
const mAdd=pm(NOISE+`uniform sampler2D a,b,z;uniform float w,mo,edge,time;uniform mat4 ip;uniform vec3 cx;void main(){vec3 c;if(mo<.5||mo>1.5)c=texture2D(b,u).rgb;else c=texture2D(a,u).rgb;if(mo>1.5){float d=texture2D(z,u).r;vec4 q=ip*vec4(vec3(u,d)*2.-1.,1.);vec3 p=q.xyz/q.w-cx;float e=p.x+.35*p.y+.10*sin(p.y*9.+time*6.)+.16*(fbm(p.zy*3.)-.5);float far=step(.99995,d);float s=e-edge;if(s<0.)c=texture2D(a,u).rgb;c+=vec3(1.,.62,.28)*(exp(-abs(s)*22.)*1.9+exp(-abs(s)*4.)*.10)*(1.-far)*step(edge,3e1);}gl_FragColor=vec4(min(c,vec3(12.))*w,1.);}`,{a:{value:A.texture},b:{value:B.texture},z:{value:null},w:{value:1},mo:{value:0},edge:{value:0},time:{value:0},ip:{value:new T.Matrix4()},cx:{value:new T.Vector3()}},{blending:T.CustomBlending,blendSrc:T.OneFactor,blendDst:T.OneFactor,blendEquation:T.AddEquation});
const mBlur=pm(`uniform sampler2D a;uniform vec2 d;uniform float th;void main(){vec3 s=vec3(0.);float w=0.;for(int i=-6;i<=6;i++){float k=exp(-float(i*i)/14.);vec3 c=texture2D(a,u+d*float(i)).rgb;c*=th>0.?smoothstep(th,th*2.2,max(c.r,max(c.g,c.b))):1.;s+=c*k;w+=k;}gl_FragColor=vec4(s/w,1.);}`,{a:{value:null},d:{value:new T.Vector2()},th:{value:0}});
const mOut=pm(NOISE+`uniform sampler2D a,b,c;uniform float seed,cl;vec3 aces(vec3 x){return clamp(x*(2.51*x+.03)/(x*(2.43*x+.59)+.14),0.,1.);}void main(){vec2 q=u-.5;vec3 x=texture2D(a,u).rgb;x+=texture2D(b,u).rgb*.20+texture2D(c,u).rgb*.075;if(cl<.5){x*=1.12;x=mix(vec3(dot(x,vec3(.25,.6,.15))),x,1.12);x*=vec3(.97,1.,.985);}else x*=1.0;x*=1.-.55*dot(q,q)*1.4;x=aces(max(x,0.));x=pow(x,vec3(1./2.2));if(cl<.5)x=mix(x,x*x*(3.-2.*x),.32);x+=(h1(gl_FragCoord.xy+seed)-.5)*.018;gl_FragColor=vec4(x,1.);}`,{a:{value:AC.texture},b:{value:b2.texture},c:{value:b4.texture},seed:{value:0},cl:{value:0}});
const mc=new T.PerspectiveCamera(),plane=new T.Plane();
function reflect(){ // 길에 비친 모습
 const e=cam.matrixWorld.elements;cam.updateMatrixWorld();const p=new T.Vector3().setFromMatrixPosition(cam.matrixWorld),f=new T.Vector3(0,0,-1).applyQuaternion(cam.quaternion),up=new T.Vector3(0,1,0).applyQuaternion(cam.quaternion);
 mc.position.set(p.x,-p.y,p.z);mc.up.set(up.x,-up.y,up.z);mc.lookAt(p.x+f.x,-(p.y+f.y),p.z+f.z);mc.updateMatrixWorld();mc.projectionMatrix.copy(cam.projectionMatrix);mc.projectionMatrixInverse.copy(cam.projectionMatrixInverse);
 U.tm.value.set(.5,0,0,.5,0,.5,0,.5,0,0,.5,.5,0,0,0,1).multiply(mc.projectionMatrix).multiply(mc.matrixWorldInverse);
 road.visible=rain.visible=false;gM.visible=false;R.clippingPlanes=[new T.Plane(new T.Vector3(0,1,0),0)];R.setRenderTarget(refl);R.setClearColor(FOG,1);R.clear();R.render(real,mc);R.clippingPlanes=[];road.visible=rain.visible=true;gM.visible=true}
const gM=real.children.find(o=>o.isMesh&&o.geometry===gnd);
window.draw=(fr,N=4,shutter=.5)=>{R.setRenderTarget(AC);R.setClearColor(0,0);R.clear();let info=setup(fr);const CUT0=Math.max(...ST.filter(c=>c<=fr));rainU.time.value=fr/FPS;rainU.cam.value.copy(cam.position);
 for(let n=0;n<N;n++){const h=(b,i)=>{let f=1,r=0;while(i>0){f/=b;r+=f*(i%b);i=Math.floor(i/b)}return r};info=setup(Math.max(CUT0,fr+shutter*((n+.5)/N-.5)));const j=n+1;
  const c=info.c,a=c.a,an=h(2,j)*6.283,ra=Math.sqrt(h(3,j))*a*2.2;const rt_=new T.Vector3(1,0,0).applyQuaternion(cam.quaternion),up=new T.Vector3(0,1,0).applyQuaternion(cam.quaternion),fw=new T.Vector3(0,0,-1).applyQuaternion(cam.quaternion),foc=cam.position.clone().addScaledVector(fw,c.d);
  const roll=cam.up.clone();cam.position.addScaledVector(rt_,Math.cos(an)*ra).addScaledVector(up,Math.sin(an)*ra);cam.up.copy(up);cam.lookAt(foc);cam.up.copy(roll);cam.setViewOffset(W,H,h(2,j)-.5,h(3,j)-.5,W,H);cam.updateMatrixWorld();
  const jx=(h(2,j)-.5),jz=(h(3,j)-.5);sunR.position.set(info.x-1+jx*7,15,Z+3+jz*7);sunC.position.set(info.x+5+jx*2.4,12,Z+7+jz*2.4);sunR.target.position.set(info.x,0,Z);sunC.target.position.set(info.x,0,Z);
  U.seed.value=n+fr*N;sky.position.copy(cam.position);const front=cam.position.x>info.x;for(const s of fl){const d=s.b?!front:front;const k=Math.max(0,((cam.position.x-info.x)*(s.b?-1:1))/cam.position.distanceTo(new T.Vector3(info.x,.7,Z)));s.visible=k>.05;s.scale.setScalar((s.b?.95:1.7)*Math.pow(k,2)+.01)}
  const mo=info.mode;if(mo!==0){reflect();R.setRenderTarget(A);R.setClearColor(FOG,1);R.clear();R.render(real,cam)}if(mo!==1){R.setRenderTarget(B);R.setClearColor(CF,1);R.clear();R.render(clay,cam)}
  const q=mAdd.uniforms;q.w.value=1/N;q.mo.value=mo;q.z.value=A.depthTexture;q.ip.value.copy(cam.matrixWorld).multiply(cam.projectionMatrixInverse);q.cx.value.set(info.x,0,Z);q.time.value=fr/FPS;{const k=info.k;q.edge.value=k<.30?-60:k<.72?lerp(-3.2,3.0,Math.pow((k-.30)/.42,1.0)):lerp(3.0,90,Math.pow((k-.72)/.28,1.6))}
  pass(mAdd,AC)}
 const b=(s,t,x,y,th)=>{mBlur.uniforms.a.value=s.texture;mBlur.uniforms.d.value.set(x,y);mBlur.uniforms.th.value=th;pass(mBlur,t)};
 b(AC,b1,3/W,0,1.0);b(b1,b2,0,4/H,0);b(b2,b3,12/W,0,0);b(b3,b4,0,16/H,0);
 mOut.uniforms.seed.value=fr%97;mOut.uniforms.cl.value=info.mode===0?1:0;pass(mOut,null);return fr};
window.U_=U;window.__road=road;window.ready=true;
