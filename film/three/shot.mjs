// node shot.mjs <장면> <컷> <가로> <세로> <겹> <폴더> <시작:끝[:간격] 또는 1,2,3>
import p from 'puppeteer-core';import fs from 'fs';import path from 'path';
const [scene,shot,w,h,N,out,list]=process.argv.slice(2);const b=await p.launch({executablePath:process.env.CHROME||'/usr/bin/google-chrome',headless:true,protocolTimeout:1200000,args:['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--allow-file-access-from-files']});
const g=await b.newPage();let bad=0;g.on('console',m=>{const t=m.text();if(!/GPU stall|GL Driver|GroupMarker/.test(t))console.log(t.slice(0,1800))});g.on('pageerror',e=>{console.log('ERR',e.message);bad=1});
await g.setViewport({width:+w,height:+h});await g.goto(`file://${process.cwd()}/index.html?w=${w}&h=${h}&scene=${scene}`);for(let i=0;i<600&&!bad&&!(await g.evaluate('!!window.ready'));i++)await new Promise(r=>setTimeout(r,500));if(bad)process.exit(1);
const tots=await g.evaluate('shots');fs.mkdirSync(out,{recursive:true});
// 컷이 '-' 이면 list 는 "컷:1,2 컷:3" 꼴 (한 번 켜서 여러 컷)
const jobs=shot==='-'?list.trim().split(/\s+/).flatMap(x=>{const [s,l]=x.split(':');return (l||'mid').split(',').map(f=>[s,f==='mid'?tots[s]>>1:f==='end'?tots[s]-1:+f])}):(()=>{const tot=tots[shot];let fr=[];if(list.includes(':')){const [a,z,k]=list.split(':').map(Number);for(let i=a;i<Math.min(z||tot,tot);i+=k||1)fr.push(i)}else fr=list.split(',').map(Number);return fr.map(f=>[shot,f])})();
for(const [s,f] of jobs){const o=path.join(out,`${s}_${String(f).padStart(4,'0')}.jpg`);if(fs.existsSync(o))continue;const t=Date.now();const d=await g.evaluate((s,f,N)=>{drawShot(s,f,N);return document.querySelector('canvas').toDataURL('image/jpeg',.96)},s,f,+N);fs.writeFileSync(o,Buffer.from(d.split(',')[1],'base64'));console.log(s,f,((Date.now()-t)/1000).toFixed(1)+'s')}
await b.close();
