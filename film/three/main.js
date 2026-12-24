import {makeStage} from './lib.js';import * as ekrano from './sc_ekrano.js';import * as car from './sc_car.js';
const q=new URLSearchParams(location.search),st=makeStage(+q.get('w')||960,+q.get('h')||540);const SC={ekrano,car};const sc=SC[q.get('scene')].init(st);
window.shots=Object.fromEntries(Object.entries(sc.shots).map(([k,v])=>[k,v.frames]));window.drawShot=(s,f,N)=>{sc.cur=sc.shots[s];st.draw(sc,sc.cur,f,30,N)};window.sc=sc;window.st=st;window.ready=true;
