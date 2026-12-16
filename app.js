function telefon(el,ilk=false){
 const k=t=>Array.from({length:14},(_,i)=>`<i class="${i>6?'b':''}${i==6&&!t?' bos':''}"></i>`).join('');
 const s=p=>`<svg viewBox="0 0 24 24" aria-hidden="true">${p}</svg>`;
 el.innerHTML=`<div class="tel"><div class="foto"><img src="assets/dikey.jpg" alt="Çimde Bir kişi eksik yazısı ve oyuncular"><img class="dl" src="assets/dikey-dolu.jpg" alt=""></div>
 <div class="ust"><span>20.12</span><span>%84</span></div><div class="ada"></div>
 <div class="kart"><div class="sat"><h2>Moda Halı Saha</h2><b>180 TL</b></div><p class="alti"></p><div class="kadro" role="img"></div><button class="ana"></button>
 <ul><li><time>21.30</time><div><b>Fikirtepe Arena</b><span>Kaleci lazım, 1,8 km</span></div><span class="y"><i></i></span></li>
 <li><time>22.00</time><div><b>Kalamış Spor</b><span>Üç kişi eksik, 2,4 km</span></div><span class="y"><i></i><i></i><i></i></span></li></ul></div>
 <div class="sekme"><span class="on">${s('<rect x="3" y="4.5" width="18" height="15" rx="2.5"/><path d="M12 4.5v15"/><circle cx="12" cy="12" r="2.8"/>')}Maçlar</span><span>${s('<circle cx="8" cy="8" r="3"/><circle cx="16.5" cy="8" r="3"/><path d="M3 19c0-3.4 2-5.4 5-5.4s5 2 5 5.4M15.5 13.7c3.300-.4 5.500 1.700 5.500 5.300"/>')}Takımım</span><span>${s('<path d="M4 5.500h16v11H11l-4.500 3.500v-3.500H4z"/>')}Sohbet</span><span>${s('<circle cx="12" cy="8" r="3.600"/><path d="M4.500 20c.6-4 3.500-6 7.500-6s6.900 2 7.500 6"/>')}Ben</span></div></div>`;
 const t=el.firstChild,q=c=>t.querySelector(c);let d=ilk;
 const ciz=()=>{t.classList.toggle('tamam',d);q('.dl').style.opacity=d?1:0;q('.kadro').innerHTML=k(d);q('.kadro').setAttribute('aria-label',d?'14 kişi tamam':'14 kişiden 13’ü tamam');q('.alti').textContent=d?'Kadro tamam, 48 dakika sonra başlıyor':'Bu akşam 21.00, 900 m uzakta';q('.ana').textContent=d?'Yol tarifi al':'Ben gelirim'};
 q('.ana').onclick=()=>{d=!d;ciz()};ciz()}
