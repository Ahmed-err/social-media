// node shot.js snap t1 t2 ...   |   node shot.js run k n outdir [from to]
const {chromium}=require('playwright');(async()=>{const [mode,...r]=process.argv.slice(2);const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('file://'+__dirname+'/video.html');await p.evaluate(()=>window.__ready);
const go=async(t,f,q=95)=>{await p.evaluate(async t=>{render(t);const e=document.getElementById('ey');if(e&&e.src)await e.decode().catch(()=>{});await new Promise(r=>requestAnimationFrame(r))},t);await p.screenshot({path:f,type:'jpeg',quality:q})};
const S='/tmp/claude-0/s/922289675591/scratchpad';
if(mode=='snap')for(const t of r)await go(+t,`${S}/x_${t}.jpg`,85);
else{const k=+r[0],n=+r[1],o=r[2],a=+(r[3]||0),z=+(r[4]||1900);
 // sub-frame sampling on fast camera moves = real motion blur
 const fast=[[2.2,2.7],[3.95,4.6],[8.1,8.7],[12.2,12.7],[15.5,16.1],[25.2,25.9],[28.9,29.5],[38.2,39.5],[43.3,43.8],[46.1,46.5],[49.4,50.2],[54.9,55.7]];
 for(let i=a+k;i<z;i+=n){const t=i/30,c=await p.evaluate(v=>sv(v),t+1e-4),m=fast.some(q=>c>=q[0]&&c<q[1])?5:1;for(let j=0;j<m;j++)await go(t+(m>1?j/m*.6/30:0),`${o}/f${String(i).padStart(4,'0')}_${j}.jpg`)}}
await b.close()})()
