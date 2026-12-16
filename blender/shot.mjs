// Kullanım: node shot.mjs <url> <out.png> <w> <h> [scale] [js]
import {spawn} from 'node:child_process';import {writeFileSync,mkdtempSync,rmSync} from 'node:fs';import {tmpdir} from 'node:os';import {join} from 'node:path';
const [,,url,out,w,h,scale='1',js='']=process.argv;const dir=mkdtempSync(join(tmpdir(),'sa-'));const port=9300+Math.floor(Math.random()*500);
const c=spawn('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',['--headless=new','--hide-scrollbars','--allow-file-access-from-files','--no-first-run',`--user-data-dir=${dir}`,`--remote-debugging-port=${port}`,'about:blank'],{stdio:'ignore'});
const sleep=ms=>new Promise(r=>setTimeout(r,ms));let t;for(let i=0;i<60&&!t;i++){await sleep(200);try{t=(await(await fetch(`http://127.0.0.1:${port}/json`)).json()).find(x=>x.type==='page')}catch{}}
const ws=new WebSocket(t.webSocketDebuggerUrl);await new Promise(r=>ws.onopen=r);let id=0;const p={};ws.onmessage=e=>{const m=JSON.parse(e.data);if(p[m.id]){p[m.id](m.result??m);delete p[m.id]}};
const cmd=(method,params={})=>new Promise(r=>{p[++id]=r;ws.send(JSON.stringify({id,method,params}))});
await cmd('Page.enable');await cmd('Emulation.setDeviceMetricsOverride',{width:+w,height:+h,deviceScaleFactor:+scale,mobile:false});
await cmd('Page.navigate',{url});await sleep(1800);await cmd('Runtime.evaluate',{expression:'document.fonts.ready',awaitPromise:true});
if(js){const r=await cmd('Runtime.evaluate',{expression:js,awaitPromise:true,returnByValue:true});console.log(JSON.stringify(r.result?.value??r));await sleep(500)}
console.log((await cmd('Runtime.evaluate',{expression:'document.title',returnByValue:true})).result.value);
writeFileSync(out,Buffer.from((await cmd('Page.captureScreenshot',{format:'png'})).data,'base64'));ws.close();c.kill();await sleep(400);try{rmSync(dir,{recursive:true,force:true})}catch{}
