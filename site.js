const $=i=>document.getElementById(i),S=$('sayfa'),film=$('film'),sakin=matchMedia('(prefers-reduced-motion:reduce)').matches;
// art: en, boy, halka merkezi ve yaricapi, yazinin kapladigi kutu (hepsi 0-1)
const YATAY={w:2048,h:1152,x:.55543,y:.55628,r:.0415,kutu:[.055,.13,.61,.63],src:'assets/hero.jpg?v=5',film:'assets/kos.mp4'};
const DIKEY={w:1170,h:2080,x:.75264,y:.39429,r:.057,kutu:[.095,.22,.82,.425],src:'assets/dikey.jpg?v=5',film:'assets/kos-dikey.mp4'};
const MACLAR=[['21.00','Moda Halı Saha','Forvet','900 m','180 TL'],['21.30','Fikirtepe Arena','Kaleci','1,8 km','160 TL'],['22.00','Kalamış Spor','Sol bek','2,4 km','200 TL'],['23.00','Göztepe Park','Fark etmez','3,1 km','150 TL']];
const SAYI={'21.00':'21.00’de','21.30':'21.30’da','22.00':'22.00’de','23.00':'23.00’te'};
const EKSIK=['forvet','kaleci','sol bek','bir oyuncu'];
let A,secili=0,yolda=false;const gelen=new Set;
const kadro=`${Array.from({length:14},(_,i)=>`<i class="${i>6?'b':''}${i==6?' bos':''}"></i>`).join('')}`;
document.querySelectorAll('[data-kadro]').forEach(e=>e.innerHTML=kadro);
$('liste').innerHTML=MACLAR.map(([s,ad,m,km,tl],i)=>`<li style="--i:${i}"><button class="sat" aria-expanded="false"><time>${s}</time><span><b>${ad}</b><small>${m=='Fark etmez'?'Mevki fark etmez':m+' arıyor'}</small></span><span class="durum"></span></button>
 <div class="ic"><div><p class="sayi"></p><div class="kadro">${kadro}</div><p class="yer">${km} uzakta, kişi başı ${tl}</p><button class="d"></button></div></div></li>`).join('');
const LI=[...$('liste').children];
function kamera(yer=S.dataset.yer){
 const W=S.clientWidth,H=S.clientHeight,n=W/H<1.36?DIKEY:YATAY,K=$('saha').style;
 if(n!==A){A=n;$('bos').src=n.src;film.src=n.film;S.classList.toggle('dik',n===DIKEY);if(gelen.has(secili))film.addEventListener('loadedmetadata',()=>film.currentTime=film.duration,{once:true});
  K.width=n.w+'px';K.height=n.h+'px';const b=$('halka').style;b.left=n.x*100+'%';b.top=n.y*100+'%';b.width=n.r*2*n.w+'px';b.height=n.r*2*n.w*.87+'px'}
 const [x0,y0,x1,y1]=n.kutu;let s,x,y,kar=0;
 if(n===DIKEY){
  if(yer=='maclar'){const a=H-$('panel').offsetHeight;s=Math.max(W/n.w,Math.min(W/.86/n.w,a/n.h));x=W/2-(x0+x1)/2*n.w*s;x=Math.min(0,Math.max(W-n.w*s,x));y=Math.min(0,Math.max(a*.6-(y0+y1)/2*n.h*s,68-.1725*n.h*s))}
  else{s=Math.max(W/n.w,H/n.h);const en=Math.max(W/n.w,W/.84/n.w);if(s>en)s=Math.max(en,H/n.h*.93);x=Math.min(0,Math.max(W-n.w*s,W/2-(x0+x1)/2*n.w*s));y=-Math.min(Math.max(0,n.h*s-H),n.h*s*.1);kar=1}
 }else{
  const on=Math.max(W/n.w,H/n.h);
  if(yer=='maclar'){const g=W-$('panel').offsetWidth;s=Math.min(on*1.04,g*.94/((x1-x0)*n.w));x=Math.min(0,g/2-(x0+x1)/2*n.w*s);y=0;kar=n.h*s<H?1:0}
  else{s=on;x=0;y=(H-n.h*s)/2}
 }
 S.style.setProperty('--karart',kar);return {s,x,y,W,H,n}
}
const uygula=k=>$('saha').style.transform=`translate(${k.x}px,${k.y}px) scale(${k.s})`;
function ciz(){
 const t=gelen.has(secili),[s,ad]=MACLAR[secili];S.classList.toggle('tamam',t);$('logo').classList.toggle('dolu',t&&!yolda);
  $('cumle').innerHTML=t?`${yolda?'Geliyorsun':'Kadro tamam'}<small>${SAYI[s]} ${ad}</small>`:`Bu akşam ${s}, ${ad}<small>13 kişi hazır, ${EKSIK[secili]} eksik</small>`;
 $('gel').textContent=t?'Maçı gör':'Ben gelirim';$('ara').textContent=t?'Vazgeç':'Diğer maçlar';
 LI.forEach((l,i)=>{const v=gelen.has(i),a=i===secili;l.classList.toggle('acik',a);l.classList.toggle('var',v);l.querySelector('.sat').setAttribute('aria-expanded',a);l.querySelector('.kadro').children[6].classList.toggle('bos',!v);
  const mv=MACLAR[i][2],fe=mv=='Fark etmez';l.querySelector('small').textContent=fe?'Mevki fark etmez':v?mv:mv+' arıyor';l.querySelector('.sayi').innerHTML=(v?14:13)+'<small>/ 14 kişi</small>';l.querySelector('.durum').textContent=v?'Geliyorsun':a?'1 yer boş':MACLAR[i][3];l.querySelector('.d').textContent=v?'Vazgeç':'Ben gelirim'})
}
function gir(){if(gelen.has(secili))return;gelen.add(secili);yolda=!sakin;ciz();film.currentTime=0;if(sakin)film.currentTime=film.duration||2.7;else if(!window.CEKIM)film.play().catch(varis)}
// son adam halkaya girince kadro tamamlanir
function varis(){if(yolda){yolda=false;ciz()}}
film.ontimeupdate=()=>{if(film.currentTime>film.duration-.45)varis()};film.onended=varis;
function cik(){gelen.delete(secili);yolda=false;film.pause();ciz()}
function sec(i){if(i===secili)return;const once=gelen.has(secili);secili=i;yolda=false;const t=gelen.has(i);if(t){film.currentTime=film.duration||2.7}else if(once)film.pause();ciz()}
function yer(y,ani){S.classList.remove('acilis');S.dataset.yer=y;$('panel').inert=y!='maclar';$('alt').inert=y=='maclar';$('git').inert=y=='maclar';uygula(kamera(y))}
const oku=()=>location.hash=='#maclar'?'maclar':'ana';
LI.forEach((l,i)=>{l.querySelector('.sat').onclick=()=>sec(i);l.querySelector('.d').onclick=()=>gelen.has(i)?cik():gir()});
$('halka').onclick=gir;$('gel').onclick=()=>gelen.has(secili)?location.hash='maclar':gir();$('ara').onclick=()=>gelen.has(secili)?cik():location.hash='maclar';
addEventListener('hashchange',()=>yer(oku()));addEventListener('keydown',e=>{if(e.key=='Escape'&&oku()=='maclar')location.hash='ana'});
addEventListener('resize',()=>{S.classList.remove('hazir');uygula(kamera());S.offsetWidth;S.classList.add('hazir')});
// acilis: kamera bos halkadan geri cekilir
ciz();yer(oku());
// yazi hicbir karede kirpilmaz: ilk kadraj da kutunun tamamini gosterir
const son=kamera();if(!sakin&&oku()=='ana'){const {s:s0,W,H,n}=son,[x0,y0,x1,y1]=n.kutu,p=.025,z=Math.max(s0,Math.min(s0*1.7,W/((x1-x0+2*p)*n.w),H/((y1-y0+2*p)*n.h)));
 if(z>s0*1.02)uygula({s:z,x:Math.min(0,Math.max(W-n.w*z,-(x0-p)*n.w*z)),y:Math.min(0,Math.max(H-n.h*z,-(y0-p)*n.h*z))})}
const basla=()=>{S.offsetWidth;S.classList.add('hazir');if(oku()=='ana')S.classList.add('acilis');uygula(kamera());setTimeout(()=>S.classList.remove('acilis'),window.CEKIM?1e8:2600)};
window.BASLA=basla;if(!location.search.includes('cekim'))($('bos').decode?$('bos').decode():Promise.resolve()).catch(()=>{}).then(()=>requestAnimationFrame(basla));else window.CEKIM=true;
