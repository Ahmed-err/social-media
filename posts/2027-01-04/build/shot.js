// node shot.js snap t1 t2 ...   |   node shot.js run k n outdir [from to]
const {chromium}=require('playwright');(async()=>{const [mode,...r]=process.argv.slice(2);const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('file://'+__dirname+'/video.html');await p.evaluate(()=>window.__ready);
const go=async(t,f,q=95)=>{await p.evaluate(async t=>{render(t);const e=document.getElementById('ey');if(e&&e.src)await e.decode().catch(()=>{});await new Promise(r=>requestAnimationFrame(r))},t);await p.screenshot({path:f,type:'jpeg',quality:q})};
const S='/tmp/claude-0/s/922289675591/scratchpad';
if(mode=='snap')for(const t of r)await go(+t,`${S}/x_${t}.jpg`,85);
else{const k=+r[0],n=+r[1],o=r[2],a=+(r[3]||0),z=+(r[4]||1900);
 // sub-frame sampling on fast camera moves = real motion blur
 const fast=[[.3,1],[2.3,2.75],[4.3,4.7],[9.2,9.95],[11.7,12.15],[13.5,14],[15.9,16.5],[22.9,23.5],[30.4,31.1],[35.9,36.5]];
 for(let i=a+k;i<z;i+=n){const t=i/30,c=await p.evaluate(v=>sv(v),t+1e-4),m=fast.some(q=>c>=q[0]&&c<q[1])?5:1;for(let j=0;j<m;j++)await go(t+(m>1?j/m*.6/30:0),`${o}/f${String(i).padStart(4,'0')}_${j}.jpg`)}}
await b.close()})()
