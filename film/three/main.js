import {makeStage} from './lib.js';import * as ekrano from './sc_ekrano.js';import * as car from './sc_car.js';import * as nuke from './sc_nuke.js';import * as ramp from './sc_ramp.js';import * as train from './sc_train.js';import * as hall from './sc_hall.js';import * as crawl from './sc_crawl.js';import * as misc from './sc_misc.js';
const q=new URLSearchParams(location.search),st=makeStage(+q.get('w')||960,+q.get('h')||540);const SC={ekrano,car,nuke,ramp,train,hall,crawl,misc};const sc=SC[q.get('scene')].init(st);
const CF=window.CUTF||{};for(const k in sc.shots){const n=CF[q.get('scene')+'-'+k];if(n)sc.shots[k].frames=n}window.over=10;
// 세로 화면: 가로로 보이던 너비의 q 만큼이 들어오게 화각을 넓힘
if(+q.get('h')>+q.get('w')){const r=+q.get('h')/+q.get('w');for(const k in sc.shots){const f=sc.shots[k].cam,Q=(window.CUTQ||{})[q.get('scene')+'-'+k]||.6;sc.shots[k].cam=(a,b,c)=>{const o=f(a,b,c);o.f=Math.min(105,Math.atan(Math.tan(o.f*Math.PI/360)*16/9*r*Q)*360/Math.PI);return o}}}
window.shots=Object.fromEntries(Object.entries(sc.shots).map(([k,v])=>[k,v.frames+window.over]));window.drawShot=(s,f,N)=>{sc.cur=sc.shots[s];st.draw(sc,sc.cur,f,30,N)};window.sc=sc;window.st=st;window.ready=true;
