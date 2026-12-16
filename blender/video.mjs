// index.html?cekim sayfasindan 30 fps mp4 ceker; butun CSS gecisleri ve saha filmi kare kare ilerletilir.
// node video.mjs <cikti.mp4>
import {spawn} from 'node:child_process';import {mkdtempSync,rmSync} from 'node:fs';import {tmpdir} from 'node:os';import {join,dirname} from 'node:path';import {fileURLToPath} from 'node:url';
const kok=join(dirname(fileURLToPath(import.meta.url)),'..'),dir=mkdtempSync(join(tmpdir(),'sa-')),port=9300+Math.floor(Math.random()*500),FPS=30,SN=11.2;
const c=spawn('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',['--headless=new','--hide-scrollbars','--allow-file-access-from-files','--no-first-run',`--user-data-dir=${dir}`,`--remote-debugging-port=${port}`,'about:blank'],{stdio:'ignore'});
const sleep=ms=>new Promise(r=>setTimeout(r,ms));let t;for(let i=0;i<60&&!t;i++){await sleep(200);try{t=(await(await fetch(`http://127.0.0.1:${port}/json`)).json()).find(x=>x.type==='page')}catch{}}
const ws=new WebSocket(t.webSocketDebuggerUrl);await new Promise(r=>ws.onopen=r);let id=0;const p={};ws.onmessage=e=>{const m=JSON.parse(e.data);if(p[m.id]){p[m.id](m.result??m);delete p[m.id]}};
const cmd=(method,params={})=>new Promise(r=>{p[++id]=r;ws.send(JSON.stringify({id,method,params}))});const js=async e=>{const r=await cmd('Runtime.evaluate',{expression:e,awaitPromise:true,returnByValue:true});if(r.exceptionDetails)throw Error(r.exceptionDetails.exception?.description);return r.result?.value};
await cmd('Page.enable');await cmd('Emulation.setDeviceMetricsOverride',{width:1600,height:900,deviceScaleFactor:1.2,mobile:false});
await cmd('Page.navigate',{url:`file://${kok}/index.html?cekim`});await sleep(2500);
await js(`document.fonts.ready.then(()=>new Promise(r=>film.readyState>=3?r():film.addEventListener('canplay',r,{once:true}))).then(()=>{
 const st=document.createElement('style');st.textContent='#im{position:absolute;z-index:9;width:36px;filter:drop-shadow(0 3px 4px #0006)}#kapak{--sx:50%;--sy:50%;position:absolute;inset:0;z-index:20;background:var(--yelek);display:grid;place-items:center;font-size:150px;color:var(--koyu);clip-path:circle(0% at var(--sx) var(--sy))}#kapak .logo{--o:var(--cizgi)}';document.head.append(st);
 sayfa.insertAdjacentHTML('beforeend','<svg id="im" viewBox="0 0 24 24"><path d="M4 2l15 11.5-6.6.9L9 20.500z" fill="#0C2A1C" stroke="#fff" stroke-width="1.600" stroke-linejoin="round"/></svg><div id="kapak"><span class="logo">s<i></i>n adam</span></div>');
 const M=new Map,yer=e=>{const b=e.getBoundingClientRect();return [b.left+b.width*.62,b.top+b.height*.55]};
 // imlec duraklari: [baslangic, varis, hedef]
 const B=$('gel'),G=$('ara');let rota=[[0,0,[560,700]]],olay=[[.15,BASLA],
  [1.7,()=>rota.push([1.7,2.25,yer(B)])],[2.3,()=>B.classList.add('basili')],[2.45,()=>{B.classList.remove('basili');window.T0=2.45;gir()}],
  [4.7,()=>B.classList.add('basili')],[4.85,()=>{B.classList.remove('basili');location.hash='maclar'}],
  [6,()=>rota.push([6,6.7,yer(LI[1].querySelector('.sat'))])],[6.95,()=>LI[1].querySelector('.sat').click()],
  [9,()=>{const b=halka.getBoundingClientRect();kapak.style.setProperty('--sx',b.x+b.width/2+'px');kapak.style.setProperty('--sy',b.y+b.height/2+'px')}],[9.95,()=>document.querySelector('#kapak .logo').classList.add('dolu')]];
 window.anlik=async t=>{while(olay.length&&olay[0][0]<=t+1e-6){olay.shift()[1]();await 0;await new Promise(r=>setTimeout(r,30))}
  let [x,y]=rota[0][2];for(const [a,b,h] of rota.slice(1)){const q=Math.min(1,Math.max(0,(t-a)/(b-a))),e=q<.5?4*q**3:1-(-2*q+2)**3/2;x+=(h[0]-x)*e;y+=(h[1]-y)*e}im.style.left=x+'px';im.style.top=y+'px';
  if(window.T0!=null&&t<=T0+1.6){const v=Math.min(film.duration-.01,(t-T0)+.001);if(Math.abs(film.currentTime-v)>.002)await new Promise(r=>{film.addEventListener('seeked',r,{once:true});film.currentTime=v})}
  const q=Math.min(1,Math.max(0,(t-9.05)/.6));kapak.style.clipPath='circle('+(q<.5?2*q*q:1-(-2*q+2)**2/2)*125+'% at var(--sx) var(--sy))';im.style.opacity=Math.min(1,Math.max(0,(t-1.35)/.3))*(1-Math.min(1,Math.max(0,(t-8.95)/.2)));
  for(const a of document.getAnimations()){if(!M.has(a)){M.set(a,t);a.pause()}a.currentTime=(t-M.get(a))*1000;if(a instanceof CSSTransition&&a.currentTime>=a.effect.getComputedTiming().endTime)a.finish()}
  await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))}})`);
const f=spawn('ffmpeg',['-y','-loglevel','error','-f','image2pipe','-c:v','mjpeg','-r',''+FPS,'-i','-','-c:v','libx264','-crf','18','-preset','slow','-pix_fmt','yuv420p','-vf','scale=1920:1080:out_range=tv','-movflags','+faststart',process.argv[2]],{stdio:['pipe','inherit','inherit']});
for(let i=0;i<SN*FPS;i++){await js(`anlik(${i/FPS})`);const s=await cmd('Page.captureScreenshot',{format:'jpeg',quality:95});if(!f.stdin.write(Buffer.from(s.data,'base64')))await new Promise(r=>f.stdin.once('drain',r))}
f.stdin.end();await new Promise(r=>f.on('close',r));ws.close();c.kill();await sleep(400);try{rmSync(dir,{recursive:true,force:true})}catch{}
