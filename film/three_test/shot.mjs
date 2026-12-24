import p from 'puppeteer-core';import fs from 'fs';
const [w,h,N,out,list]=process.argv.slice(2);const b=await p.launch({executablePath:'/usr/bin/google-chrome',headless:true,protocolTimeout:600000,args:['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--allow-file-access-from-files']});
const g=await b.newPage();g.on('console',m=>{const t=m.text();if(!/GPU stall|GL Driver/.test(t))console.log(t.slice(0,1500))});g.on('pageerror',e=>console.log('ERR',e.message));
await g.setViewport({width:+w,height:+h});await g.goto(`file://${process.cwd()}/index.html?w=${w}&h=${h}`);await g.waitForFunction('window.ready',{timeout:120000});
const tot=await g.evaluate('TOTAL');fs.mkdirSync(out,{recursive:true});let fr=list.includes(':')?(()=>{const [a,z,s]=list.split(':').map(Number);const r=[];for(let i=a;i<Math.min(z||tot,tot);i+=s||1)r.push(i);return r})():list.split(',').map(Number);console.log('total',tot,await g.evaluate('CUTS.join()'));
for(const f of fr){const o=`${out}/${String(f).padStart(5,'0')}.jpg`;if(fs.existsSync(o))continue;const t=Date.now();const d=await g.evaluate((f,N)=>{draw(f,N);return document.querySelector('canvas').toDataURL('image/jpeg',.95)},f,+N);fs.writeFileSync(o,Buffer.from(d.split(',')[1],'base64'));console.log(f,((Date.now()-t)/1000).toFixed(1)+'s')}
await b.close();
