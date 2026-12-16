// index.html'den 30 fps mp4 ceker. node video.mjs <cikti.mp4>
import {spawn} from 'node:child_process';import {mkdtempSync,rmSync} from 'node:fs';import {tmpdir} from 'node:os';import {join,dirname} from 'node:path';import {fileURLToPath} from 'node:url';
const kok=join(dirname(fileURLToPath(import.meta.url)),'..'),dir=mkdtempSync(join(tmpdir(),'sa-')),port=9300+Math.floor(Math.random()*500),FPS=30,SN=7.4;
const c=spawn('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',['--headless=new','--hide-scrollbars','--allow-file-access-from-files','--no-first-run',`--user-data-dir=${dir}`,`--remote-debugging-port=${port}`,'about:blank'],{stdio:'ignore'});
const sleep=ms=>new Promise(r=>setTimeout(r,ms));let t;for(let i=0;i<60&&!t;i++){await sleep(200);try{t=(await(await fetch(`http://127.0.0.1:${port}/json`)).json()).find(x=>x.type==='page')}catch{}}
const ws=new WebSocket(t.webSocketDebuggerUrl);await new Promise(r=>ws.onopen=r);let id=0;const p={};ws.onmessage=e=>{const m=JSON.parse(e.data);if(p[m.id]){p[m.id](m.result??m);delete p[m.id]}};
const cmd=(method,params={})=>new Promise(r=>{p[++id]=r;ws.send(JSON.stringify({id,method,params}))});const js=async e=>{const r=await cmd('Runtime.evaluate',{expression:e,awaitPromise:true});if(r.exceptionDetails)throw Error(r.exceptionDetails.exception?.description)};
await cmd('Page.enable');await cmd('Emulation.setDeviceMetricsOverride',{width:1600,height:900,deviceScaleFactor:1.2,mobile:false});
await cmd('Page.navigate',{url:`file://${kok}/index.html?video`});await sleep(2500);
await js(`document.fonts.ready.then(()=>Promise.all(kareler.map(k=>k.decode()))).then(()=>{
 const st=document.createElement('style');st.textContent='*{transition:none!important}#im{position:absolute;z-index:9;width:34px;filter:drop-shadow(0 3px 4px #0006)}#son{position:absolute;inset:0;z-index:20;background:var(--yelek);display:none;place-items:center;font-size:150px;color:var(--gece)}#son .logo::after{border-color:var(--cizgi)}';document.head.append(st);
 hero.insertAdjacentHTML('beforeend','<svg id="im" viewBox="0 0 24 24"><path d="M4 2l15 11.500-6.600.9L9 20.500z" fill="#14233A" stroke="#fff" stroke-width="1.600" stroke-linejoin="round"/></svg><div id="son"><span class="logo">son adam</span></div>');
 const b=gel.getBoundingClientRect(),hx=b.left+b.width*.62,hy=b.top+b.height*.55,TIK=2.1,DUS=2.25;
 window.anlik=t=>{const q=Math.min(1,Math.max(0,(t-.9)/.95)),e=q<.5?4*q**3:1-(-2*q+2)**3/2;im.style.left=780+(hx-780)*e+'px';im.style.top=690+(hy-690)*e-40*Math.sin(Math.PI*e)+'px';
  nabiz(t);gel.classList.toggle('bas',t>=TIK&&t<TIK+.14);const d=t>=DUS;if(d!==tamam)durum(d);kare(d?Math.min(23,Math.floor((t-DUS)*30+1e-6)):-1);
  const s=t>=5.5;son.style.display=s?'grid':'none';document.querySelector('#son .logo').classList.toggle('dolu',t>=6.15)}})`);
const f=spawn('ffmpeg',['-y','-loglevel','error','-f','image2pipe','-c:v','mjpeg','-r',''+FPS,'-i','-','-c:v','libx264','-crf','17','-preset','slow','-pix_fmt','yuv420p','-vf','scale=1920:1080:out_range=tv','-movflags','+faststart',process.argv[2]],{stdio:['pipe','inherit','inherit']});
for(let i=0;i<SN*FPS;i++){await js(`anlik(${i/FPS})`);const s=await cmd('Page.captureScreenshot',{format:'jpeg',quality:95});if(!f.stdin.write(Buffer.from(s.data,'base64')))await new Promise(r=>f.stdin.once('drain',r))}
f.stdin.end();await new Promise(r=>f.on('close',r));ws.close();c.kill();await sleep(400);try{rmSync(dir,{recursive:true,force:true})}catch{}
