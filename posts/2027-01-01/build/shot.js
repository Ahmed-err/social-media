// node shot.js snap t1 t2 ...   |   node shot.js run k n outdir [from to]
const {chromium}=require('playwright');(async()=>{const [mode,...r]=process.argv.slice(2);const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('file://'+__dirname+'/video.html');await p.evaluate(()=>window.__ready);
const go=async(t,f,q=95)=>{await p.evaluate(async t=>{render(t);const e=document.getElementById('ey');if(e&&e.src)await e.decode().catch(()=>{});await new Promise(r=>requestAnimationFrame(r))},t);await p.screenshot({path:f,type:'jpeg',quality:q})};
const S='/tmp/claude-0/s/922289675591/scratchpad';
if(mode=='snap')for(const t of r)await go(+t,`${S}/x_${t}.jpg`,85);
else{const k=+r[0],n=+r[1],o=r[2],a=+(r[3]||0),z=+(r[4]||1900);
 // sub-frame sampling on fast camera moves = real motion blur
 const fast=[[1.95,2.65],[4.3,5.05],[7.7,8.1],[8.88,9.08],[9.88,10.08],[11.1,11.75],[15.4,15.9],[18.7,19.6],[22.4,22.9],[24.1,24.6],[27.1,27.8],[30.9,31.35],[35.05,35.8]];
 for(let i=a+k;i<z;i+=n){const t=i/30,c=await p.evaluate(v=>sv(v),t+1e-4),m=fast.some(q=>c>=q[0]&&c<q[1])?5:1;for(let j=0;j<m;j++)await go(t+(m>1?j/m*.6/30:0),`${o}/f${String(i).padStart(4,'0')}_${j}.jpg`)}}
await b.close()})()
