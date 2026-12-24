// node shot.mjs <장면> <컷> <가로> <세로> <겹> <폴더> <시작:끝[:간격] 또는 1,2,3>
import p from 'puppeteer-core';import fs from 'fs';import path from 'path';
const [scene,shot,w,h,N,out,list]=process.argv.slice(2);const b=await p.launch({executablePath:process.env.CHROME||'/usr/bin/google-chrome',headless:true,protocolTimeout:1200000,args:['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--allow-file-access-from-files']});
const g=await b.newPage();let bad=0;g.on('console',m=>{const t=m.text();if(!/GPU stall|GL Driver|GroupMarker/.test(t))console.log(t.slice(0,1800))});g.on('pageerror',e=>{console.log('ERR',e.message);bad=1});
await g.setViewport({width:+w,height:+h});await g.goto(`file://${process.cwd()}/index.html?w=${w}&h=${h}&scene=${scene}`);for(let i=0;i<600&&!bad&&!(await g.evaluate('!!window.ready'));i++)await new Promise(r=>setTimeout(r,500));if(bad)process.exit(1);
const tot=(await g.evaluate('shots'))[shot];fs.mkdirSync(out,{recursive:true});let fr;if(list.includes(':')){const [a,z,s]=list.split(':').map(Number);fr=[];for(let i=a;i<Math.min(z||tot,tot);i+=s||1)fr.push(i)}else fr=list.split(',').map(Number);
for(const f of fr){const o=path.join(out,`${shot}_${String(f).padStart(4,'0')}.jpg`);if(fs.existsSync(o))continue;const t=Date.now();const d=await g.evaluate((s,f,N)=>{drawShot(s,f,N);return document.querySelector('canvas').toDataURL('image/jpeg',.96)},shot,f,+N);fs.writeFileSync(o,Buffer.from(d.split(',')[1],'base64'));console.log(shot,f,((Date.now()-t)/1000).toFixed(1)+'s')}
await b.close();
