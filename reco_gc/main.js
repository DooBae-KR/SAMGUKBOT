{
document.body.classList.remove('nojs');
const root=document.documentElement;
const reduce=!!(window.matchMedia&&window.matchMedia('(prefers-reduced-motion: reduce)').matches);
const G=window.gsap;
const hasG=!!(G&&window.ScrollTrigger);
if(hasG){G.registerPlugin(ScrollTrigger);if(window.ScrollToPlugin)G.registerPlugin(ScrollToPlugin);root.classList.add('gsap')}
const $=(s,c)=>(c||document).querySelector(s);
const $$=(s,c)=>[].slice.call((c||document).querySelectorAll(s));
function store(k,v){try{if(v===undefined)return window.sessionStorage.getItem(k);window.sessionStorage.setItem(k,v)}catch(e){return null}}
const SEC_HTML={};$$('section.sec').forEach(s=>{SEC_HTML[s.id]=s.innerHTML.replace(/\sid="/g,' data-cv="')});
root.classList.remove('gate-on');
const cv=$('#fxlayer');
if(cv&&cv.getContext&&!reduce){
 const cx=cv.getContext('2d');let W=0,H=0,dpr=1,ps=[],run=true;
 const cols=[['#ffe4ec','#f7a8bf'],['#fff0f4','#f4b6c8'],['#ffd6e2','#ee8fab']];
 const mk=any=>({x:Math.random()*W*1.1-W*.1,y:any?Math.random()*H:-16,s:Math.random()*4+4,vy:(Math.random()*.55+.35)*.3,vx:(Math.random()*.45+.12)*.3,
  rot:Math.random()*6.28,vr:(Math.random()-.5)*.04*.3,ph:Math.random()*6.28,sw:(Math.random()*.7+.3)*.3,fl:Math.random()*6.28,vf:(Math.random()*.04+.02)*.3,
  a:Math.random()*.3+.6,c:cols[(Math.random()*cols.length)|0]});
 const size=()=>{dpr=Math.min(window.devicePixelRatio||1,2);W=window.innerWidth;H=window.innerHeight;cv.width=W*dpr;cv.height=H*dpr;cx.setTransform(dpr,0,0,dpr,0,0);
  const n=Math.round(Math.min(55,Math.max(20,W*H/22000)));while(ps.length<n)ps.push(mk(true));ps.length=n};
 const petal=(p)=>{const s=p.s;cx.save();cx.translate(p.x,p.y);cx.rotate(p.rot);cx.scale(1,.35+.65*Math.abs(Math.cos(p.fl)));
  const g=cx.createLinearGradient(0,-s,0,s);g.addColorStop(0,p.c[0]);g.addColorStop(1,p.c[1]);cx.fillStyle=g;
  cx.beginPath();cx.moveTo(0,s);cx.bezierCurveTo(-s*.95,s*.35,-s*.8,-s*.75,-s*.22,-s);cx.lineTo(0,-s*.72);cx.lineTo(s*.22,-s);cx.bezierCurveTo(s*.8,-s*.75,s*.95,s*.35,0,s);cx.closePath();cx.fill();
  cx.globalAlpha*=.5;cx.strokeStyle=p.c[1];cx.lineWidth=.6;cx.beginPath();cx.moveTo(0,s*.85);cx.lineTo(0,-s*.45);cx.stroke();cx.restore()};
 const tick=()=>{if(!run)return;cx.clearRect(0,0,W,H);
  for(let i=0;i<ps.length;i++){const p=ps[i];p.ph+=.0045;p.fl+=p.vf;p.rot+=p.vr;p.x+=p.vx+Math.sin(p.ph)*p.sw*.5;p.y+=p.vy;
   if(p.y>H+20||p.x>W+30){ps[i]=mk(false);continue}
   cx.globalAlpha=p.a;petal(p)}
  cx.globalAlpha=1;requestAnimationFrame(tick)};
 size();window.addEventListener('resize',size);
 document.addEventListener('visibilitychange',()=>{const was=run;run=!document.hidden;if(run&&!was)requestAnimationFrame(tick)});
 requestAnimationFrame(tick);
}
if(hasG&&!reduce&&$('.hero-art')){
 const art=$('.hero-art'),shot=$('#shot'),trail=$('#trail'),boom=$('#boom'),smoke=$('#smoke'),debris=$('#debris');
 const NS='http://www.w3.org/2000/svg';
 G.fromTo(art,{scale:1},{scale:1.07,duration:16,repeat:-1,yoyo:true,ease:'sine.inOut'});
 const pieces=[];for(let i=0;i<9;i++){const c=document.createElementNS(NS,'circle');c.setAttribute('r',(Math.random()*2.4+1.4).toFixed(1));c.setAttribute('cx','-60');c.setAttribute('cy','-60');debris.appendChild(c);pieces.push(c)}
 const shots=[{a:{x:1420,y:-40},c:{x:1000,y:-120},b:{x:590,y:238}},{a:{x:1420,y:60},c:{x:820,y:-140},b:{x:300,y:250}},{a:{x:1420,y:-20},c:{x:1080,y:-60},b:{x:780,y:262}}];
 let k=0,cur=shots[0];const fly={t:0};
 const pt=t=>{const u=1-t,a=cur.a,c=cur.c,b=cur.b;return{x:u*u*a.x+2*u*t*c.x+t*t*b.x,y:u*u*a.y+2*u*t*c.y+t*t*b.y}};
 const draw=()=>{const p=pt(fly.t);shot.setAttribute('cx',p.x.toFixed(1));shot.setAttribute('cy',p.y.toFixed(1));
  let d='';for(let j=0;j<=8;j++){const q=pt(Math.max(0,fly.t-.14+.14*j/8));d+=(j?'L':'M')+q.x.toFixed(1)+' '+q.y.toFixed(1)}trail.setAttribute('d',d)};
 const loop=G.timeline({repeat:-1,repeatDelay:2.2,delay:1.5});
 loop.add(()=>{cur=shots[k++%shots.length];fly.t=0;draw();shot.setAttribute('opacity','1');trail.setAttribute('opacity','.55')})
  .to(fly,{t:1,duration:1.6,ease:'power1.in',onUpdate:draw})
  .add(()=>{shot.setAttribute('opacity','0');trail.setAttribute('opacity','0');const P=cur.b;
    G.fromTo(boom,{attr:{cx:P.x,cy:P.y,r:8},opacity:1},{attr:{r:60},opacity:0,duration:.7,ease:'power2.out'});
    G.fromTo(smoke,{x:P.x,y:P.y,scale:.4,opacity:.75,transformOrigin:'50% 50%'},{y:P.y-60,scale:2.4,opacity:0,duration:1.8,ease:'power1.out'});
    pieces.forEach(c=>{G.fromTo(c,{attr:{cx:P.x,cy:P.y},opacity:1},{attr:{cx:P.x+(Math.random()*180-90),cy:P.y-Math.random()*100},opacity:0,duration:.9+Math.random()*.6,ease:'power2.out'})});
    G.fromTo(art,{x:0},{x:4,duration:.05,repeat:7,yoyo:true,ease:'none'});
  });
 ScrollTrigger.create({trigger:'.hero',start:'top bottom',end:'bottom top',onToggle:s=>s.isActive?loop.resume():loop.pause()});
}
const nav=$('#jobnav');
if(nav)nav.addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;
 nav.querySelectorAll('button').forEach(x=>x.classList.toggle('on',x===b));
 $$('.job').forEach(j=>j.classList.toggle('on',j.id==='job-'+b.dataset.job));
 const j=$('#job-'+b.dataset.job);
 if(hasG&&!reduce&&j){G.fromTo(j.querySelectorAll('h3,.skills li,.alloc>div,.stage,figure,p,.tip'),{y:24,autoAlpha:0},{y:0,autoAlpha:1,duration:.5,stagger:.05,ease:'power2.out',overwrite:true})}
});
const lb=$('#lb'),li=lb.querySelector('img');
$$('figure.shot').forEach(f=>f.addEventListener('click',()=>{li.src=f.querySelector('img').src;lb.classList.add('on')}));
lb.addEventListener('click',()=>lb.classList.remove('on'));
document.addEventListener('keydown',e=>{if(e.key==='Escape')lb.classList.remove('on')});
const secs=$$('section.sec'),tabs=$$('#tabs a'),chips=$('#chips'),totop=$('.totop');let cur=null;
function setChips(s){cur=s}
function onScroll(){const y=window.scrollY+160;let c=secs[0];secs.forEach(s=>{if(s.offsetTop<=y)c=s});setChips(c);totop.classList.toggle('show',window.scrollY>600)}
window.addEventListener('scroll',onScroll,{passive:true});onScroll();
const OFF=118;let jumping=false,jumpT=0;
function canScroll(){const se=document.scrollingElement||document.documentElement;return se.scrollHeight>window.innerHeight+40&&!root.classList.contains('gate-on')}
const yOf=el=>Math.max(0,Math.round(el.getBoundingClientRect().top+window.scrollY-OFF));
function goTo(el,top){
 if(!el)return;
 const there=()=>top?window.scrollY<4:Math.abs(el.getBoundingClientRect().top-OFF)<6;
 const fallback=()=>{if(there())return;
  try{if(top)window.scrollTo({top:0,behavior:'smooth'});else el.scrollIntoView({behavior:reduce?'auto':'smooth',block:'start'})}catch(err){el.scrollIntoView(true)}};
 jumping=true;clearTimeout(jumpT);
 const done=()=>{jumpT=setTimeout(()=>{jumping=false},400)};
 if(canScroll()){
  const y0=window.scrollY;
  const fix=()=>{if(!there())window.scrollTo(0,top?0:yOf(el))};
  if(hasG&&window.ScrollToPlugin&&!reduce){
   G.to(window,{scrollTo:{y:top?0:yOf(el),autoKill:false},duration:.85,ease:'power3.inOut',overwrite:true,
    onComplete:()=>{fix();requestAnimationFrame(fix);setTimeout(()=>{fix();done()},300)}});
  }else{window.scrollTo(0,top?0:yOf(el));requestAnimationFrame(fix);done()}
  setTimeout(()=>{if(Math.abs(window.scrollY-y0)<2&&!there()){fallback();done()}},260);
 }else{fallback();done()}
}
document.addEventListener('click',e=>{const a=e.target.closest('a[href^="#"]');if(!a)return;const id=a.getAttribute('href').slice(1);
 const top=id==='top'||id==='';const el=top?document.body:document.getElementById(id);if(!el)return;e.preventDefault();
 goTo(el,top);try{history.replaceState(null,'','#'+(id||'top'))}catch(err){}});
const brief=$$('.brief a');
const names=brief.map(a=>a.querySelector('b').textContent);
const N=names.length,STEP=360/N;let sel=0,shownCard=-1;const dst={rot:0};
const dial=$('#dial'),face=dial.querySelector('.face'),wrap=$('#dnodes'),ticks=$('#ticks'),svgns='http://www.w3.org/2000/svg';
for(let k=0;k<N*8;k++){const a=k*STEP/8,l=document.createElementNS(svgns,'line'),maj=k%8===0,r1=maj?126:136,rad=a*Math.PI/180;
 l.setAttribute('x1',(r1*Math.cos(rad)).toFixed(1));l.setAttribute('y1',(r1*Math.sin(rad)).toFixed(1));l.setAttribute('x2',(146*Math.cos(rad)).toFixed(1));l.setAttribute('y2',(146*Math.sin(rad)).toFixed(1));
 l.setAttribute('stroke-width',maj?'2':'1');ticks.appendChild(l)}
const nodes=names.map((n,i)=>{const b=document.createElement('button');b.type='button';b.className='dnode';b.textContent=('0'+(i+1)).slice(-2);b.setAttribute('aria-label',n);
 b.addEventListener('click',()=>{if(i===sel)jump(i);else pick(i)});wrap.appendChild(b);return b});
const dno=$('#dno'),dname=$('#dname'),dgo=$('#dgo'),dread=dno.parentNode;
const radius=()=>dial.clientWidth*.405;
function place(){const R=radius();nodes.forEach((b,i)=>{const ang=180-i*STEP-dst.rot;b.style.transform='rotate('+ang+'deg) translateX('+R+'px) rotate('+(-ang)+'deg)'});face.style.transform='rotate('+(180-dst.rot)+'deg)'}
const chcard=$('#chcard');let cvBody=null,cvChips=[],cvRaf=0;
const cvTarget=id=>id&&cvBody?cvBody.querySelector('[data-cv="'+id+'"]'):null;
function cvScroll(t){if(!cvBody)return;
 const y=t?Math.max(0,Math.round(t.getBoundingClientRect().top-cvBody.getBoundingClientRect().top+cvBody.scrollTop-10)):0;
 if(hasG&&window.ScrollToPlugin&&!reduce)G.to(cvBody,{scrollTo:{y:y,autoKill:false},duration:.55,ease:'power2.out',overwrite:true});else cvBody.scrollTop=y}
function cvSpy(){if(!cvBody||!cvChips.length)return;const top=cvBody.getBoundingClientRect().top+28;let on=cvChips[0];
 cvChips.forEach(b=>{const t=cvTarget(b.dataset.t);if(t&&t.getBoundingClientRect().top<=top)on=b});
 cvChips.forEach(b=>b.classList.toggle('on',b===on))}
function fillCard(i){const s=document.getElementById('s'+(i+1));if(!s||!chcard)return;
 const mk=(tag,cls,txt)=>{const e=document.createElement(tag);if(cls)e.className=cls;if(txt!=null)e.textContent=txt;return e};
 const h=s.querySelector('.sec-head h2'),sub=s.querySelector('.sec-head p'),no=s.querySelector('.sec-head .no');
 const title=h?(h.getAttribute('aria-label')||h.textContent):names[i];
 chcard.innerHTML='';
 const hd=mk('div','cv-head');
 hd.appendChild(mk('div','cc-no',no?no.textContent:'CHAPTER '+('0'+(i+1)).slice(-2)));
 hd.appendChild(mk('div','cc-t',title));
 if(sub)hd.appendChild(mk('div','cc-s',sub.textContent));
 cvChips=[];const d=s.dataset.chips;
 if(d){const row=mk('div','cc-c');const first=mk('button','on','처음');first.type='button';first.dataset.t='';row.appendChild(first);cvChips.push(first);
  d.split('|').forEach(x=>{const q=x.split(':');if(!q[1])return;const c=mk('button',null,q[0]);c.type='button';c.dataset.t=q[1];row.appendChild(c);cvChips.push(c)});
  hd.appendChild(row)}
 chcard.appendChild(hd);
 cvBody=mk('div','cv-body');cvBody.tabIndex=0;cvBody.setAttribute('aria-label',title+' 내용');
 const sec=mk('section','sec cv-sec');sec.innerHTML=SEC_HTML[s.id]||'';cvBody.appendChild(sec);
 chcard.appendChild(cvBody);
 cvBody.addEventListener('scroll',()=>{if(!cvRaf)cvRaf=requestAnimationFrame(()=>{cvRaf=0;cvSpy()})},{passive:true});
 if(hasG&&!reduce){
  G.fromTo(hd.children,{y:10,autoAlpha:0},{y:0,autoAlpha:1,duration:.35,stagger:.05,ease:'power2.out',overwrite:true});
  G.fromTo(sec.children,{y:18,autoAlpha:0},{y:0,autoAlpha:1,duration:.45,stagger:.04,ease:'power2.out',clearProps:'transform,opacity,visibility'})}
}
if(chcard)chcard.addEventListener('click',e=>{
 const c=e.target.closest('.cc-c button');if(c){cvScroll(cvTarget(c.dataset.t));return}
 if(!cvBody||!cvBody.contains(e.target))return;
 const a=e.target.closest('a[href^="#"]');if(a){const t=cvTarget(a.getAttribute('href').slice(1));if(t){e.preventDefault();e.stopPropagation();cvScroll(t)}return}
 const jb=e.target.closest('.jobnav button');if(jb){jb.parentNode.querySelectorAll('button').forEach(x=>x.classList.toggle('on',x===jb));
  cvBody.querySelectorAll('.job').forEach(j=>j.classList.toggle('on',j.dataset.cv==='job-'+jb.dataset.job));return}
 const f=e.target.closest('figure.shot');if(f){const im=f.querySelector('img');if(im){li.src=im.src;lb.classList.add('on')}}
});
let idx=[];
function show(light){idx.forEach((b,i)=>{const on=i===sel;b.classList.toggle('on',on);b.setAttribute('aria-current',on?'true':'false');if(on&&chips){const p=chips;const l=b.offsetLeft-p.clientWidth/2+b.clientWidth/2;try{p.scrollTo({left:l,behavior:'smooth'})}catch(e){p.scrollLeft=l}}});dial.setAttribute('aria-valuenow',sel+1);dial.setAttribute('aria-valuetext',names[sel]);if(!light)fillCard(sel);dno.textContent=('0'+(sel+1)).slice(-2);dname.textContent=names[sel];dgo.href='#s'+(sel+1);
 nodes.forEach((b,i)=>b.classList.toggle('on',i===sel));brief.forEach((a,i)=>a.classList.toggle('on',i===sel));
 if(!light&&hasG&&!reduce)G.fromTo([dno,dname],{y:16,autoAlpha:0},{y:0,autoAlpha:1,duration:.45,stagger:.06,ease:'power2.out',overwrite:true})}
function pick(i){let d=((i-sel)%N+N)%N;if(d>N/2)d-=N;const target=Math.round(dst.rot/STEP)*STEP-d*STEP;sel=i;
 if(hasG&&!reduce)G.to(dst,{rot:target,duration:.55+.12*Math.abs(d),ease:'power3.out',onUpdate:place,overwrite:true});else{dst.rot=target;place()}
 shownCard=i;show()}
function jump(i){goTo(document.getElementById('s'+(i+1)),false)}
$('#dup').addEventListener('click',()=>pick((sel-1+N)%N));
$('#ddn').addEventListener('click',()=>pick((sel+1)%N));
brief.forEach((a,i)=>{a.addEventListener('mouseenter',()=>pick(i));a.addEventListener('focus',()=>pick(i))});
const mod=(a,n)=>((a%n)+n)%n;
const idxOf=r=>mod(Math.round(-r/STEP),N);
const syncSel=()=>{const i=idxOf(dst.rot);if(i!==sel){sel=i;show(true)}};
const settle=()=>{if(shownCard!==sel){shownCard=sel;show()}};
function snapTo(rot,dir,from){let target=Math.round(rot/STEP)*STEP;
 if(dir&&from!=null){const f=Math.round(from/STEP)*STEP;if(target===f&&Math.abs(rot-from)>3)target=f-dir*STEP}
 const dist=Math.abs(target-dst.rot)/STEP;
 if(hasG&&!reduce)G.to(dst,{rot:target,duration:.35+.25*Math.min(dist,2),ease:'power3.out',onUpdate:()=>{place();syncSel()},onComplete:settle,overwrite:true});
 else{dst.rot=target;place();syncSel();settle()}}
let drag=null,justDragged=false,raf=0;
const angAt=e=>{const r=dial.getBoundingClientRect();return Math.atan2(e.clientY-(r.top+r.height/2),e.clientX-(r.left+r.width/2))*180/Math.PI};
const frame=()=>{raf=0;place();syncSel()};
dial.addEventListener('pointerdown',e=>{if(e.button!==undefined&&e.button!==0)return;
 drag={id:e.pointerId,last:angAt(e),moved:0,on:false,hist:[]};
 window.addEventListener('pointermove',onMove,{passive:false});window.addEventListener('pointerup',endDrag);window.addEventListener('pointercancel',endDrag)});
function onMove(e){if(!drag||e.pointerId!==drag.id)return;const a=angAt(e);let d=a-drag.last;if(d>180)d-=360;if(d<-180)d+=360;drag.last=a;drag.moved+=Math.abs(d);
 if(!drag.on&&drag.moved>2){drag.on=true;dial.classList.add('drag');if(hasG)G.killTweensOf(dst)}
 if(!drag.on)return;e.preventDefault();
 dst.rot-=d;const now=performance.now();drag.hist.push([now,d]);while(drag.hist.length&&now-drag.hist[0][0]>100)drag.hist.shift();
 if(!raf)raf=requestAnimationFrame(frame)}
function endDrag(e){if(!drag||(e&&e.pointerId!==drag.id))return;
 window.removeEventListener('pointermove',onMove);window.removeEventListener('pointerup',endDrag);window.removeEventListener('pointercancel',endDrag);
 const was=drag.on,h=drag.hist;drag=null;dial.classList.remove('drag');if(!was)return;
 justDragged=true;setTimeout(()=>{justDragged=false},0);
 let v=0;if(h.length>1){const dt=Math.max(16,h[h.length-1][0]-h[0][0]);v=h.reduce((s,x)=>s+x[1],0)/dt}
 const throwBy=Math.max(-2*STEP,Math.min(2*STEP,-v*260));
 snapTo(dst.rot+throwBy,0,null)}
dial.addEventListener('click',e=>{if(justDragged){e.stopPropagation();e.preventDefault()}},true);
let wheelT=0,wheelFrom=null;
dial.addEventListener('wheel',e=>{e.preventDefault();if(hasG)G.killTweensOf(dst);
 if(wheelFrom===null)wheelFrom=dst.rot;
 const dy=e.deltaMode===1?e.deltaY*33:e.deltaY;
 dst.rot-=Math.max(-STEP,Math.min(STEP,dy*.35));
 if(!raf)raf=requestAnimationFrame(frame);
 clearTimeout(wheelT);wheelT=setTimeout(()=>{const from=wheelFrom,dir=Math.sign(from-dst.rot);wheelFrom=null;snapTo(dst.rot,dir,from)},130)},{passive:false});
dial.addEventListener('keydown',e=>{const k=e.key;
 if(k==='ArrowRight'||k==='ArrowDown'){pick(mod(sel+1,N))}else if(k==='ArrowLeft'||k==='ArrowUp'){pick(mod(sel-1,N))}
 else if(k==='Home'){pick(0)}else if(k==='End'){pick(N-1)}else if(k==='Enter'||k===' '){jump(sel)}else return;e.preventDefault()});
window.addEventListener('resize',place);
if(chips){chips.innerHTML='';chips.setAttribute('aria-label','챕터 목록');
 idx=names.map((n,i)=>{const b=document.createElement('button');b.type='button';b.className='ix';b.innerHTML='<i>'+('0'+(i+1)).slice(-2)+'</i>'+n;
  b.addEventListener('click',()=>{pick(i);const h=$('.hero');if(h&&h.getBoundingClientRect().top<-40)goTo(h,true)});chips.appendChild(b);return b})}
place();shownCard=sel;show();
/* 본문의 링크가 장을 위쪽 바퀴 카드에 열 때 쓴다(02장 '보유 등록 ›' → 03장, 두배님 1-2) */
window.GCNAV={open:i=>{pick(i);const h=$('.hero');if(h&&h.getBoundingClientRect().top<-40)goTo(h,true)}};
const dbox=$('#dialbox'),heroEl=$('.hero');
if(dbox&&heroEl&&'IntersectionObserver' in window){new IntersectionObserver(es=>es.forEach(e=>dbox.classList.toggle('away',!e.isIntersecting)),{threshold:.2}).observe(heroEl)}
if(hasG&&!reduce){
 G.to('#prog',{scaleX:1,ease:'none',scrollTrigger:{start:0,end:'max',scrub:.3}});
 const hs={trigger:'.hero',start:'top top',end:'bottom top',scrub:true};
 const bs={start:0,end:'max',scrub:1};
 G.to('.bgimg',{yPercent:-6,ease:'none',scrollTrigger:bs});
 G.to('.spinw',{rotation:1080,ease:'none',scrollTrigger:{start:0,end:'max',scrub:.6}});
 $$('.sec-head').forEach(h=>{
  const h2=h.querySelector('h2'),txt=h2.textContent;h2.setAttribute('aria-label',txt);
  h2.innerHTML='';[...txt].forEach(c=>{const s=document.createElement('span');s.className='ch';s.setAttribute('aria-hidden','true');s.textContent=c;h2.appendChild(s)});
  const tl=G.timeline({scrollTrigger:{trigger:h,start:'top 82%',once:true}});
  tl.from(h.querySelector('.ico'),{y:-30,rotate:-25,autoAlpha:0,duration:.8,ease:'back.out(2)'})
    .from(h.querySelector('.no'),{letterSpacing:'1em',autoAlpha:0,duration:.8,ease:'power3.out'},'<.1')
    .from(h2.children,{y:50,rotateX:-90,autoAlpha:0,duration:.7,stagger:.05,ease:'back.out(1.6)',transformPerspective:500},'<.1')
    .from(h.querySelector('.orn span'),{scale:0,rotate:225,duration:.5,ease:'back.out(3)'},'-=.4')
    .from(h.querySelector('p'),{y:14,autoAlpha:0,duration:.5},'-=.2');
  const prev=h.previousElementSibling;
  if(prev&&prev.classList.contains('battlement'))G.from(prev,{scaleX:0,transformOrigin:'50% 50%',duration:1,ease:'power3.out',scrollTrigger:{trigger:h,start:'top 85%',once:true}});
 });
 ScrollTrigger.batch('.panel,.combo',{start:'top 88%',once:true,
  onEnter:b=>jumping||G.from(b,{y:70,autoAlpha:0,duration:.9,stagger:.12,ease:'power3.out',clearProps:'transform'})});
 ScrollTrigger.batch('.gcard',{start:'top 92%',once:true,
  onEnter:b=>jumping||G.from(b,{rotateY:-95,autoAlpha:0,duration:.75,stagger:.045,ease:'back.out(1.2)',transformOrigin:'0% 50%',clearProps:'transform'})});
 ScrollTrigger.batch('.step',{start:'top 88%',once:true,
  onEnter:b=>{if(jumping)return;G.from(b,{x:-50,autoAlpha:0,duration:.7,stagger:.12,ease:'power3.out'});G.from(b.map(x=>x.querySelector('.n')),{scale:2.2,autoAlpha:0,duration:.7,stagger:.12,ease:'back.out(2)'})}});
 $$('.flow').forEach(f=>G.from(f.children,{x:-24,autoAlpha:0,duration:.4,stagger:.07,ease:'power2.out',scrollTrigger:{trigger:f,start:'top 90%',once:true}}));
 $$('.timeline').forEach(t=>{
  const tl=G.timeline({scrollTrigger:{trigger:t,start:'top 80%',once:true}});
  tl.from(t.querySelectorAll('.tl .d'),{scale:0,rotate:-180,duration:.7,stagger:.25,ease:'back.out(2)'})
    .from(t.querySelectorAll('.tl .t,.tl p'),{y:16,autoAlpha:0,duration:.5,stagger:.1},'<.2');
 });
 const countUp=el=>{const n=[].find.call(el.childNodes,x=>x.nodeType===3&&/^\s*\d+\s*$/.test(x.nodeValue));if(!n)return;
  const end=parseInt(n.nodeValue,10),orig=n.nodeValue,o={v:0};
  G.to(o,{v:end,duration:1.4,ease:'power2.out',scrollTrigger:{trigger:el,start:'top 90%',once:true},
   onUpdate:()=>{n.nodeValue=String(Math.round(o.v))},onComplete:()=>{n.nodeValue=orig}})};
 $$('.stat .v,.tl .d b,.siege .nums b').forEach(countUp);
 $$('.bar i').forEach(i=>G.from(i,{scaleX:0,transformOrigin:'0 50%',duration:1.3,ease:'power3.out',scrollTrigger:{trigger:i,start:'top 92%',once:true}}));
 ScrollTrigger.batch('.stat,.city,.alloc>div,.cond span,.gain span',{start:'top 92%',once:true,
  onEnter:b=>jumping||G.from(b,{y:20,scale:.9,autoAlpha:0,duration:.5,stagger:.04,ease:'back.out(1.8)'})});
 $$('.tier').forEach(t=>{const tl=G.timeline({scrollTrigger:{trigger:t,start:'top 88%',once:true}});
  tl.fromTo(t.querySelector('.side'),{clipPath:'inset(0% 100% 0% 0%)'},{clipPath:'inset(0% 0% 0% 0%)',duration:.8,ease:'power3.inOut'}).from(t.querySelector('.body'),{x:30,autoAlpha:0,duration:.6,ease:'power2.out'},'-=.3')});
 $$('.camps').forEach(c=>{const tl=G.timeline({scrollTrigger:{trigger:c,start:'top 85%',once:true}});
  tl.from(c.querySelector('.camp.n'),{x:-80,autoAlpha:0,duration:.8,ease:'power3.out'}).from(c.querySelector('.camp.s'),{x:80,autoAlpha:0,duration:.8,ease:'power3.out'},'<')
    .from(c.querySelector('.vs'),{scale:3,autoAlpha:0,duration:.6,ease:'back.out(2.5)'},'-=.3')});
 $$('.trio').forEach(t=>G.from(t.children,{x:i=>i%2?80:-80,y:30,autoAlpha:0,duration:.8,stagger:.15,ease:'power3.out',scrollTrigger:{trigger:t,start:'top 85%',once:true}}));
 $$('.combo-h').forEach(h=>G.from(h.children,{x:-30,autoAlpha:0,duration:.5,stagger:.1,ease:'power2.out',scrollTrigger:{trigger:h,start:'top 88%',once:true}}));
 $$('figure.shot img').forEach(img=>G.fromTo(img,{scale:1.08},{scale:1,ease:'none',scrollTrigger:{trigger:img,start:'top bottom',end:'bottom 60%',scrub:true}}));
 if(window.matchMedia('(hover:hover)').matches){
  $$('.gcard img,.mem .por img').forEach(img=>{
   const rx=G.quickTo(img,'rotationX',{duration:.4,ease:'power2.out'}),ry=G.quickTo(img,'rotationY',{duration:.4,ease:'power2.out'}),sy=G.quickTo(img,'y',{duration:.4,ease:'power2.out'});
   G.set(img,{transformPerspective:500});
   img.addEventListener('pointermove',e=>{const r=img.getBoundingClientRect();ry(((e.clientX-r.left)/r.width-.5)*24);rx(-((e.clientY-r.top)/r.height-.5)*24);sy(-6)});
   img.addEventListener('pointerleave',()=>{rx(0);ry(0);sy(0)});
  });
 }
 G.set('.totop',{clearProps:'all'});
 let rt=0;const refresh=()=>{clearTimeout(rt);rt=setTimeout(()=>ScrollTrigger.refresh(),200)};
 $$('img').forEach(i=>{if(!i.complete)i.addEventListener('load',refresh)});
 window.addEventListener('load',refresh);
}else if('IntersectionObserver' in window&&!reduce){
 root.classList.add('rvon');
 const els=$$('.sec-head,.panel,.combo,.timeline,.brief');
 const io=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target)}}),{rootMargin:'0px 0px -8% 0px',threshold:.06});
 els.forEach(el=>{el.classList.add('rv');io.observe(el)});
}
}
{
const tip=document.createElement('div');tip.id='tip';tip.setAttribute('role','tooltip');document.body.appendChild(tip);
let cur=null;
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
function show(el){
 cur=el;const d=el.dataset;
 tip.innerHTML='<b>'+esc(d.tt||'')+'</b>'+(d.tm?'<span class="m">'+esc(d.tm)+'</span>':'')+(d.ts?'<span class="s">'+esc(d.ts)+'</span>':'')+(d.td?'<span class="d">'+esc(d.td)+'</span>':'');
 tip.classList.add('on');
 const r=el.getBoundingClientRect(),tw=tip.offsetWidth,th=tip.offsetHeight,vw=innerWidth,vh=innerHeight,m=10;
 let x=r.left+r.width/2-tw/2;x=Math.max(m,Math.min(x,vw-tw-m));
 let y=r.top-th-8;if(y<m)y=Math.min(r.bottom+8,vh-th-m);
 tip.style.left=x+'px';tip.style.top=Math.max(m,y)+'px';
}
function hide(){cur=null;tip.classList.remove('on')}
const hov=matchMedia('(hover:hover)').matches;
document.addEventListener('pointerover',e=>{if(e.pointerType!=='mouse')return;const el=e.target.closest&&e.target.closest('[data-tt]');if(el&&el!==cur)show(el);else if(!el&&cur)hide()});
document.addEventListener('pointerout',e=>{if(e.pointerType!=='mouse'||!cur)return;const to=e.relatedTarget;if(!to||!cur.contains(to))hide()});
document.addEventListener('focusin',e=>{const el=e.target.closest&&e.target.closest('[data-tt]');if(el)show(el)});
document.addEventListener('focusout',e=>{if(cur&&cur===e.target)hide()});
document.addEventListener('click',e=>{
 const el=e.target.closest&&e.target.closest('[data-tt]');
 if(el&&!hov){e.preventDefault();e.stopPropagation();if(cur===el)hide();else show(el);return}
 if(!el&&cur&&!hov)hide();
},true);
addEventListener('scroll',()=>{if(cur)hide()},true);
addEventListener('keydown',e=>{if(e.key==='Escape')hide()});
function copyText(t){
 if(navigator.clipboard&&window.isSecureContext)return navigator.clipboard.writeText(t).catch(()=>fallback(t));
 return Promise.resolve(fallback(t));
}
function fallback(t){const a=document.createElement('textarea');a.value=t;a.style.cssText='position:fixed;left:-9999px;top:0';document.body.appendChild(a);a.select();try{document.execCommand('copy')}catch(_){}a.remove()}
document.addEventListener('click',e=>{
 if(document.body.dataset.protect)return;
 let el=e.target.closest&&e.target.closest('.cp,.pull .gcard span');
 if(!el)return;
 const t=(el.dataset.copy||el.innerText||'').replace(/ /g,' ').trim();if(!t)return;
 copyText(t);el.classList.add('cp','copied');clearTimeout(el._ct);el._ct=setTimeout(()=>el.classList.remove('copied'),1100);
});
}
{const ss=document.getElementById('seasonSel');if(ss)ss.addEventListener('change',()=>{location.href=ss.value})}
if(document.body.dataset.protect){
 const R=document.documentElement;R.classList.add('prot');
 const ok=t=>t&&t.closest&&t.closest('input,textarea,select,[contenteditable]');
 ['copy','cut','contextmenu','dragstart','selectstart'].forEach(ev=>document.addEventListener(ev,e=>{if(!ok(e.target))e.preventDefault()},true));
 document.querySelectorAll('img').forEach(i=>i.setAttribute('draggable','false'));
 const sh=document.createElement('div');sh.id='shield';sh.setAttribute('aria-hidden','true');
 sh.innerHTML='<p>화면 보호 중<br><small>화면을 다시 누르면 돌아와요</small></p>';document.body.appendChild(sh);
 let tm;const on=ms=>{R.classList.add('shielded');clearTimeout(tm);if(ms)tm=setTimeout(off,ms)},off=()=>{clearTimeout(tm);R.classList.remove('shielded')};
 const wipe=()=>{try{navigator.clipboard&&navigator.clipboard.writeText(' ').catch(()=>{})}catch(_){}};
 addEventListener('blur',()=>on());addEventListener('focus',()=>off());addEventListener('pageshow',()=>off());
 document.addEventListener('visibilitychange',()=>{if(document.hidden)on()});
 sh.addEventListener('pointerdown',()=>off());
 addEventListener('keydown',e=>{
  const k=(e.key||'').toLowerCase(),m=e.ctrlKey||e.metaKey;
  if(k==='printscreen'||(e.metaKey&&e.shiftKey)||(k==='meta'&&e.shiftKey)||(k==='shift'&&e.metaKey)){on(2500);wipe();return}
  if(ok(e.target))return;
  if(k==='f12'||(m&&'scpu'.includes(k)&&k.length===1)||(m&&e.shiftKey&&'ijc'.includes(k)&&k.length===1)){e.preventDefault();on(1200)}
 },true);
 addEventListener('keyup',e=>{if((e.key||'').toLowerCase()==='printscreen'){on(2500);wipe()}},true);
 addEventListener('touchstart',e=>{if(e.touches.length>=3)on(2500)},{passive:true});
}
