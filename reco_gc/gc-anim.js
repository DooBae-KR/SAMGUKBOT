/* 추천 페이지 미리보기 · HTML5 애니메이션
   - 장 카드 안 장수·전법 카드가 차례로 떠오르기 (CSS 키프레임 + 순번)
   - 시뮬레이션 결과: 숫자 올라가기, 승률 막대, 피해 막대
   - 첫 전투 재생: <canvas> + requestAnimationFrame 으로 턴마다 공격·회복·상태를 그린다 */
(function(){
'use strict';
var RM=false;try{RM=window.matchMedia('(prefers-reduced-motion: reduce)').matches}catch(e){}
function esc(s){return String(s==null?'':s).replace(/[&<>"']/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})}
function fmt(n){return Math.round(n).toLocaleString()}

/* ---------- 1. 장 카드 안 차례로 떠오르기 ---------- */
var STAG='.mem,.combo,.rg-s,.gjob';
function stagger(root){if(RM||!root||!root.querySelectorAll)return;
 var seen=new Map();
 root.querySelectorAll(STAG).forEach(function(el){if(el.classList.contains('gca-in'))return;var p=el.parentNode,i=seen.get(p)||0;seen.set(p,i+1);
  el.style.setProperty('--gi',Math.min(i,14));el.classList.add('gca-in')})}
function watch(){var c=document.getElementById('chcard');if(!c||c._gca)return;c._gca=1;stagger(c);
 new MutationObserver(function(ms){ms.forEach(function(m){m.addedNodes.forEach(function(n){if(n.nodeType===1){if(n.matches&&n.matches(STAG)&&!n.classList.contains('gca-in')&&n.parentNode){stagger(n.parentNode)}else stagger(n)}})})}).observe(c,{childList:true,subtree:true})}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',watch);else watch();

/* ---------- 2. 숫자·막대 ---------- */
function countUp(root){root.querySelectorAll('.gca-num').forEach(function(el){var v=+el.getAttribute('data-v')||0,d=+el.getAttribute('data-d')||0,s=el.getAttribute('data-s')||'';
 var put=function(x){el.textContent=(d?x.toFixed(d):fmt(x))+s};if(RM){put(v);return}
 var t0=null,D=900;function f(t){if(t0==null)t0=t;var k=Math.min(1,(t-t0)/D);k=1-Math.pow(1-k,3);put(v*k);if(k<1)requestAnimationFrame(f)}requestAnimationFrame(f)})}
function loading(n){return '<div class="gca-load" role="status"><span class="gca-sw" aria-hidden="true"><i></i><i></i></span><span>'+esc(n)+'번 싸우는 중이에요…</span></div>'}

/* ---------- 3. 첫 전투 재생 (canvas) ---------- */
var COL={l:'#2c4a72',r:'#b8432c',ink:'#1f2229',sub:'#6a6c72',paper:'#fffdf8',bronze:'#b08a3e',heal:'#2f8a4c',plan:'#6b4bb8',hit:'#c0392b',st:'#a7731a'};
var IMG={};
function img(n){var G=window.GCDATA||{},u=(G.himg||{})[n];if(!u)return null;if(!IMG[u]){var i=new Image();i.src=u;IMG[u]=i}return IMG[u]}

function build(log,sample){
 var rr=null;for(var i=0;i<log.length;i++){if(log[i].r){rr=log[i].r;break}}
 var L=log.filter(function(e){return e.r===rr});
 var snaps=L.filter(function(e){return e.k==='snap'});if(!snaps.length)return null;
 var units=[],byKey={};
 snaps[0].h.forEach(function(h){var side=h.tm?1:0,u={n:h.n,tm:side,mx:h.mx||10000,hp:h.mx||10000,shown:h.mx||10000,idx:units.filter(function(z){return z.tm===side}).length,flash:0,shake:0,lunge:0,glow:0,dead:false};units.push(u);byKey[side+'|'+h.n]=u});
 function find(tm,n){return byKey[tm+'|'+n]||byKey[(1-tm)+'|'+n]||null}
 var turns=[],cur=null,last=null;
 L.forEach(function(e){
  if(!cur||cur.t!==e.t){cur={t:e.t,acts:[],end:null};turns.push(cur);last=null}
  if(e.k==='snap'){cur.end=e.h;return}
  if(e.k==='st'){var tu=find(e.dt?1:0,e.d);if(!tu)return;var fx={k:'st',u:tu,tag:e.tag};if(last)last.fx.push(fx);else{last={t:e.t,a:null,tag:e.tag,fx:[fx]};cur.acts.push(last)}return}
  var at=e.at?1:0,au=find(at,e.a),du=e.k==='heal'?find(at,e.d):find(1-at,e.d);if(!du)return;
  var f={k:e.k,u:du,dm:e.dm||0,v:e.v||0,hp:e.hp,mx:e.mx,cr:e.cr,kind:e.kind||'',tag:e.tag||''};
  if(last&&last.a===au&&last.tag===e.tag&&last.kk===(e.k==='heal'?'heal':'hit')){last.fx.push(f);return}
  last={t:e.t,a:au,tag:e.tag||'',kk:e.k==='heal'?'heal':'hit',fx:[f]};cur.acts.push(last)});
 var r=sample&&sample.r||[0,0],alive=[0,1].map(function(s){return units.some(function(u){return u.tm===s&&(function(){var e=turns[turns.length-1].end;var h=e&&e.filter(function(z){return z.n===u.n&&(z.tm?1:0)===s})[0];return h?h.hp>0:true})()})});
 var win=(alive[0]&&!alive[1])?0:(alive[1]&&!alive[0])?1:(r[0]>0&&!(r[1]>0))?0:(r[1]>0&&!(r[0]>0))?1:-1;
 return {units:units,turns:turns,win:win}}

function Replay(host,o,box){
 var data=build((o.sample&&o.sample.log)||[],o.sample);if(!data){host.innerHTML='';return}
 var me=this;this.d=data;this.speed=1;this.playing=false;this.ti=0;this.ai=-1;this.at=0;this.phase='banner';this.pt=[];this.txt=[];this.done=false;
 var T=data.turns.length;
 host.innerHTML='<div class="gca-ctl"><button type="button" class="gca-play" aria-pressed="false">재생</button><button type="button" class="gca-re">처음부터</button>'
  +'<div class="gx-seg gca-sp" role="group" aria-label="재생 속도">'+[1,2,4].map(function(s){return '<button type="button" data-s="'+s+'" aria-pressed="'+(s===1?'true':'false')+'">'+s+'배</button>'}).join('')+'</div>'
  +'<label class="gca-tl">턴 <input type="range" min="1" max="'+T+'" value="1" aria-label="재생할 턴"></label><b class="gca-tn">1 / '+T+'턴</b></div>'
  +'<div class="gca-stage"><canvas role="img" aria-label="첫 전투 재생 화면"></canvas></div><p class="gca-cap" aria-live="off"></p>';
 this.cv=host.querySelector('canvas');this.ctx=this.cv.getContext&&this.cv.getContext('2d');this.cap=host.querySelector('.gca-cap');
 this.btn=host.querySelector('.gca-play');this.rng=host.querySelector('input[type=range]');this.tn=host.querySelector('.gca-tn');
 this.btn.addEventListener('click',function(){me.playing?me.pause():me.play()});
 host.querySelector('.gca-re').addEventListener('click',function(){me.seek(0);me.play()});
 host.querySelectorAll('.gca-sp button').forEach(function(b){b.addEventListener('click',function(){me.speed=+b.getAttribute('data-s');host.querySelectorAll('.gca-sp button').forEach(function(x){x.setAttribute('aria-pressed',x===b?'true':'false')})})});
 this.rng.addEventListener('input',function(){me.seek(+me.rng.value-1);me.draw()});
 this.resize();this.seek(0);this.draw();
 if(window.ResizeObserver){this.ro=new ResizeObserver(function(){me.resize();me.draw()});this.ro.observe(host)}
 if(!RM&&window.IntersectionObserver){this.io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){if(!me.started){me.started=1;me.play()}else if(me.wasOn){me.wasOn=0;me.play()}}else if(me.playing){me.wasOn=1;me.pause()}})},{threshold:.35});this.io.observe(this.cv)}
 Object.keys(IMG).forEach(function(k){if(!IMG[k].complete)IMG[k].addEventListener('load',function(){me.draw()},{once:true})});
}
Replay.prototype.resize=function(){var w=Math.max(280,Math.min(760,this.cv.parentNode.clientWidth||640)),h=w<520?300:340,dpr=Math.min(2,window.devicePixelRatio||1);
 this.W=w;this.H=h;this.pt=[];this.txt=[];this.trail=null;this.cv.width=w*dpr;this.cv.height=h*dpr;this.cv.style.width=w+'px';this.cv.style.height=h+'px';if(this.ctx)this.ctx.setTransform(dpr,0,0,dpr,0,0);
 var R=Math.max(17,Math.min(30,w*.045)),m=R+12,row=(h-44)/3;this.R=R;this.BW=Math.max(58,Math.min(120,w*.2));
 this.d.units.forEach(function(u){u.x=u.tm?w-m:m;u.y=40+row*(u.idx+.5);img(u.n)})};
Replay.prototype.seek=function(ti){var d=this.d;this.ti=Math.max(0,Math.min(d.turns.length-1,ti));this.ai=-1;this.at=0;this.phase='banner';this.pt=[];this.txt=[];this.done=false;
 var prev=this.ti>0?d.turns[this.ti-1].end:null;
 d.units.forEach(function(u){var h=prev&&prev.filter(function(z){return z.n===u.n&&(z.tm?1:0)===u.tm})[0];u.hp=h?h.hp:u.mx;u.shown=u.hp;u.dead=u.hp<=0;u.flash=u.shake=u.lunge=u.glow=0});
 this.ui()};
Replay.prototype.ui=function(){var T=this.d.turns.length,t=this.d.turns[this.ti];this.rng.value=this.ti+1;this.tn.textContent=(t?t.t:this.ti+1)+' / '+(this.d.turns[T-1].t)+'턴';
 this.btn.textContent=this.playing?'일시정지':(this.done?'다시 보기':'재생');this.btn.setAttribute('aria-pressed',this.playing?'true':'false')};
Replay.prototype.play=function(){if(this.done)this.seek(0);if(this.playing)return;this.playing=true;this.last=null;this.ui();var me=this;
 if(RM){this.stepAll();return}
 this.raf=requestAnimationFrame(function f(ts){if(!me.playing)return;var dt=me.last==null?16:Math.min(100,ts-me.last);me.last=ts;me.tick(dt*me.speed);me.draw();me.raf=requestAnimationFrame(f)})};
Replay.prototype.pause=function(){this.playing=false;cancelAnimationFrame(this.raf);clearTimeout(this.st);this.ui()};
/* 움직임을 줄이는 설정이면 한 턴씩 끝 상태만 보여 준다 */
Replay.prototype.stepAll=function(){var me=this;(function n(){if(!me.playing)return;var t=me.d.turns[me.ti];me.applyEnd(t);me.cap.textContent=t.t+'턴: 행동 '+t.acts.length+'개';me.draw();
 if(me.ti<me.d.turns.length-1){me.ti++;me.ui();me.st=setTimeout(n,900/me.speed)}else{me.finish()}})()};
Replay.prototype.applyEnd=function(t){if(!t||!t.end)return;this.d.units.forEach(function(u){var h=t.end.filter(function(z){return z.n===u.n&&(z.tm?1:0)===u.tm})[0];if(h){u.hp=h.hp;u.shown=h.hp;u.dead=h.hp<=0}})};
Replay.prototype.finish=function(){this.done=true;this.playing=false;this.phase='end';this.endT=0;var w=this.d.win;
 this.cap.textContent='첫 전투 결과: '+(w===0?'왼쪽 승리':w===1?'오른쪽 승리':'무승부');this.ui();if(!RM){this.burst(w);var me=this;this.playing=false;
  var t0=null;(function f(ts){if(t0==null)t0=ts;me.endT=Math.min(1,(ts-t0)/700);me.tickFx(16);me.draw();if(ts-t0<1600&&!me.playing)requestAnimationFrame(f)})(performance.now())}else this.draw()};
var DUR={banner:650,wind:260,hit:520};
Replay.prototype.tick=function(dt){var d=this.d,t=d.turns[this.ti];this.at+=dt;this.tickFx(dt);
 if(this.phase==='banner'){if(this.at>=DUR.banner){this.phase='act';this.at=0;this.ai=0;this.startAct()}return}
 if(this.phase==='act'){var a=t.acts[this.ai];if(!a){this.endTurn();return}
  var wind=a.a?DUR.wind:80;if(!a.hit&&this.at>=wind){a.hit=1;this.impact(a)}
  if(a.a)a.a.lunge=this.at<wind?this.at/wind:Math.max(0,1-(this.at-wind)/200);
  if(this.at>=wind+DUR.hit){if(a.a)a.a.lunge=0;this.ai++;this.at=0;this.startAct()}}};
Replay.prototype.startAct=function(){var t=this.d.turns[this.ti],a=t.acts[this.ai];if(!a){this.endTurn();return}a.hit=0;
 if(a.a)a.a.glow=1;var f=a.fx[0];
 this.cap.textContent=t.t+'턴 · '+(a.a?a.a.n+' → '+f.u.n+' · ':'')+(a.tag||'')+(a.kk==='heal'?' 회복':'')+(a.fx.length>1?' ('+a.fx.length+'번)':'')};
Replay.prototype.endTurn=function(){var t=this.d.turns[this.ti];this.applyEnd(t);
 if(this.ti>=this.d.turns.length-1){this.finish();return}this.ti++;this.phase='banner';this.at=0;this.ai=-1;this.ui()};
Replay.prototype.impact=function(a){var me=this,R=this.R,ys={};
 a.fx.forEach(function(f){var u=f.u,k=(u.tm+'|'+u.n),off=(ys[k]=(ys[k]||0)+1)-1;
  if(f.k==='hit'){u.hp=f.hp!=null?f.hp:Math.max(0,u.hp-f.dm);u.flash=1;u.shake=1;
   me.txt.push({x:u.x,y:u.y-4-off*16,s:(f.cr?'회심 ':'')+'-'+fmt(f.dm),c:f.cr?COL.bronze:COL.hit,big:!!f.cr,life:1});
   me.spark(u,f.kind==='책략'?COL.plan:COL.hit,f.cr?14:8);if(u.hp<=0&&!u.dead){u.dead=true;me.txt.push({x:u.x,y:u.y+4,s:'퇴각',c:COL.ink,big:true,life:1.4})}}
  else if(f.k==='heal'){u.hp=f.hp!=null?f.hp:Math.min(u.mx,u.hp+f.v);me.txt.push({x:u.x,y:u.y-4-off*16,s:'+'+fmt(f.v),c:COL.heal,life:1});me.rise(u)}
  else if(f.k==='dodge'){u.shake=.6;me.txt.push({x:u.x,y:u.y-4-off*16,s:'피함',c:COL.l,life:1})}
  else if(f.k==='st'){me.txt.push({x:u.tm?u.x-R-10-me.BW/2:u.x+R+10+me.BW/2,y:u.y-24-off*19,s:f.tag,c:COL.st,pill:true,life:1.3})}});
 if(a.a)this.trail={a:a.a,b:a.fx[0].u,kind:(a.fx[0].kind||''),tag:a.tag,heal:a.kk==='heal',life:1}};
Replay.prototype.spark=function(u,c,n){for(var i=0;i<n;i++){var g=Math.random()*Math.PI*2,s=40+Math.random()*90;this.pt.push({x:u.x,y:u.y,vx:Math.cos(g)*s,vy:Math.sin(g)*s-30,c:c,life:1,r:1.5+Math.random()*2})}};
Replay.prototype.rise=function(u){for(var i=0;i<8;i++)this.pt.push({x:u.x+(Math.random()-.5)*this.R*1.6,y:u.y+this.R*.6,vx:0,vy:-30-Math.random()*40,c:COL.heal,life:1,r:2+Math.random()*1.5,plus:1})};
Replay.prototype.burst=function(w){var c=w===1?COL.r:w===0?COL.l:COL.bronze;for(var i=0;i<46;i++){var g=-Math.PI/2+(Math.random()-.5)*2.4,s=120+Math.random()*160;this.pt.push({x:this.W/2,y:this.H/2,vx:Math.cos(g)*s,vy:Math.sin(g)*s,c:i%3?c:COL.bronze,life:1.6,r:2+Math.random()*2.5,g:1})}};
Replay.prototype.tickFx=function(dt){var s=dt/1000;
 this.pt=this.pt.filter(function(p){p.life-=s*1.4;p.x+=p.vx*s;p.y+=p.vy*s;if(p.g)p.vy+=260*s;else p.vy*=.96;return p.life>0});
 this.txt=this.txt.filter(function(t){t.life-=s*1.1;t.y-=24*s;return t.life>0});
 if(this.trail){this.trail.life-=s*2.6;if(this.trail.life<=0)this.trail=null}
 this.d.units.forEach(function(u){u.flash=Math.max(0,u.flash-s*3.2);u.shake=Math.max(0,u.shake-s*2.6);u.glow=Math.max(0,u.glow-s*1.6);u.shown+=(u.hp-u.shown)*Math.min(1,s*7)})};
function rr(c,x,y,w,h,r){c.beginPath();c.moveTo(x+r,y);c.arcTo(x+w,y,x+w,y+h,r);c.arcTo(x+w,y+h,x,y+h,r);c.arcTo(x,y+h,x,y,r);c.arcTo(x,y,x+w,y,r);c.closePath()}
Replay.prototype.draw=function(){var c=this.ctx;if(!c)return;var W=this.W,H=this.H,R=this.R,me=this,d=this.d,t=d.turns[this.ti];
 c.clearRect(0,0,W,H);
 var g=c.createLinearGradient(0,0,0,H);g.addColorStop(0,'#fbf6ea');g.addColorStop(1,'#efe5d0');c.fillStyle=g;c.fillRect(0,0,W,H);
 c.fillStyle='rgba(44,74,114,.06)';c.fillRect(0,0,W/2,H);c.fillStyle='rgba(184,67,44,.06)';c.fillRect(W/2,0,W/2,H);
 c.strokeStyle='rgba(169,159,139,.55)';c.setLineDash([4,6]);c.beginPath();c.moveTo(W/2,34);c.lineTo(W/2,H-10);c.stroke();c.setLineDash([]);
 c.font='600 12px '+getComputedStyle(document.body).fontFamily;c.textAlign='left';c.fillStyle=COL.l;c.fillText('왼쪽',12,20);c.textAlign='right';c.fillStyle=COL.r;c.fillText('오른쪽',W-12,20);
 c.textAlign='center';c.fillStyle=COL.sub;c.fillText((t?t.t:1)+'턴',W/2,20);
 /* 공격 궤적 */
 var tr=this.trail;if(tr){var a=tr.a,b=tr.b,p=Math.min(1,(1-tr.life)*2.2+.35),x=a.x+(b.x-a.x)*p,y=a.y+(b.y-a.y)*p;c.save();c.globalAlpha=Math.min(1,tr.life*1.5);
  if(tr.heal){c.strokeStyle=COL.heal;c.lineWidth=2;c.setLineDash([2,5]);c.beginPath();c.moveTo(a.x,a.y);c.lineTo(b.x,b.y);c.stroke();c.setLineDash([])}
  else if(tr.kind==='책략'){var og=c.createRadialGradient(x,y,0,x,y,R*.6);og.addColorStop(0,'#fff');og.addColorStop(.35,'#a58be6');og.addColorStop(1,'rgba(107,75,184,0)');c.fillStyle=og;c.beginPath();c.arc(x,y,R*.6,0,7);c.fill();
   c.strokeStyle='rgba(107,75,184,.35)';c.lineWidth=3;c.beginPath();c.moveTo(a.x,a.y);c.quadraticCurveTo((a.x+x)/2,Math.min(a.y,y)-30,x,y);c.stroke()}
  else{var lg=c.createLinearGradient(a.x,a.y,x,y);lg.addColorStop(0,'rgba(192,57,43,0)');lg.addColorStop(1,tr.tag==='일반 공격'?'#7a2a1d':COL.hit);c.strokeStyle=lg;c.lineWidth=tr.tag==='일반 공격'?3:4;c.lineCap='round';c.beginPath();c.moveTo(a.x+(x-a.x)*.55,a.y+(y-a.y)*.55);c.lineTo(x,y);c.stroke();
   var an=Math.atan2(y-a.y,x-a.x);c.fillStyle=COL.hit;c.beginPath();c.moveTo(x+Math.cos(an)*8,y+Math.sin(an)*8);c.lineTo(x+Math.cos(an+2.5)*7,y+Math.sin(an+2.5)*7);c.lineTo(x+Math.cos(an-2.5)*7,y+Math.sin(an-2.5)*7);c.fill()}
  c.restore()}
 /* 장수 */
 d.units.forEach(function(u){var dir=u.tm?-1:1,sx=Math.sin(performance.now()/26)*u.shake*5,x=u.x+dir*u.lunge*R*.9+sx,y=u.y,im=img(u.n);
  c.save();c.globalAlpha=u.dead?.38:1;
  if(u.glow>0&&!u.dead){c.shadowColor=u.tm?COL.r:COL.l;c.shadowBlur=18*u.glow}
  c.beginPath();c.arc(x,y,R+3,0,7);c.fillStyle=u.tm?COL.r:COL.l;c.fill();c.shadowBlur=0;
  c.save();c.beginPath();c.arc(x,y,R,0,7);c.clip();
  if(im&&im.complete&&im.naturalWidth){if(u.dead&&'filter' in c)c.filter='grayscale(1)';var s=R*2/Math.min(im.naturalWidth,im.naturalHeight*0.64);c.drawImage(im,x-im.naturalWidth*s/2,y-R*1.05,im.naturalWidth*s,im.naturalHeight*s);c.filter='none'}
  else{c.fillStyle='#e9e3d7';c.fillRect(x-R,y-R,R*2,R*2);c.fillStyle=COL.ink;c.font='700 '+Math.round(R*.7)+'px sans-serif';c.textAlign='center';c.textBaseline='middle';c.fillText(u.n.slice(0,1),x,y+1);c.textBaseline='alphabetic'}
  if(u.flash>0){c.fillStyle='rgba(255,255,255,'+(u.flash*.7)+')';c.fillRect(x-R,y-R,R*2,R*2)}
  c.restore();
  /* 이름 + 병력 막대: 왼쪽 편은 초상 오른쪽에, 오른쪽 편은 초상 왼쪽에 */
  var bw=me.BW,al=u.tm?'right':'left',bx=u.tm?u.x-R-10-bw:u.x+R+10,tx=u.tm?bx+bw:bx,k=Math.max(0,Math.min(1,u.shown/u.mx));
  c.font='700 13px sans-serif';c.textAlign=al;c.fillStyle=COL.ink;c.fillText(u.n,tx,y-6);
  rr(c,bx,y,bw,7,3.5);c.fillStyle='rgba(31,34,41,.12)';c.fill();
  if(k>0){rr(c,u.tm?bx+bw*(1-k):bx,y,Math.max(7,bw*k),7,3.5);c.fillStyle=k>.5?'#3f8f55':k>.25?'#c99a2e':'#c0392b';c.fill()}
  c.font='11px sans-serif';c.fillStyle=COL.sub;c.fillText(u.dead?'퇴각':fmt(Math.max(0,u.shown))+' / '+fmt(u.mx),tx,y+21);
  c.restore()});
 /* 불꽃·회복 빛 */
 this.pt.forEach(function(p){c.globalAlpha=Math.max(0,Math.min(1,p.life));c.fillStyle=p.c;if(p.plus){c.fillRect(p.x-p.r,p.y-.6,p.r*2,1.2);c.fillRect(p.x-.6,p.y-p.r,1.2,p.r*2)}else{c.beginPath();c.arc(p.x,p.y,p.r,0,7);c.fill()}});c.globalAlpha=1;
 /* 떠오르는 숫자 */
 this.txt.forEach(function(q){c.globalAlpha=Math.max(0,Math.min(1,q.life*1.6));c.textAlign='center';c.font=(q.big?'800 17px ':'700 13px ')+'sans-serif';
  if(q.pill){var w=c.measureText(q.s).width+14;rr(c,q.x-w/2,q.y-13,w,18,9);c.fillStyle='rgba(255,248,230,.95)';c.fill();c.strokeStyle=COL.st;c.lineWidth=1;c.stroke();c.fillStyle=COL.st;c.fillText(q.s,q.x,q.y)}
  else{c.lineWidth=3;c.strokeStyle='rgba(255,253,248,.9)';c.strokeText(q.s,q.x,q.y);c.fillStyle=q.c;c.fillText(q.s,q.x,q.y)}});c.globalAlpha=1;
 /* 턴 표시 */
 if(this.phase==='banner'&&t&&!RM){var k2=this.at/DUR.banner,al=k2<.25?k2/.25:k2>.75?(1-k2)/.25:1;c.globalAlpha=al;c.fillStyle='rgba(31,34,41,.78)';rr(c,W/2-58,H/2-22,116,40,20);c.fill();
  c.fillStyle='#fbf2df';c.font='700 18px '+getComputedStyle(document.body).fontFamily;c.textAlign='center';c.fillText(t.t+'턴',W/2,H/2+5);c.globalAlpha=1}
 if(this.phase==='end'){var w=d.win,e=RM?1:(this.endT||0),sc=.7+.3*(1-Math.pow(1-e,3));c.save();c.translate(W/2,H/2);c.scale(sc,sc);c.globalAlpha=Math.min(1,e*1.4);
  c.fillStyle=w===0?COL.l:w===1?COL.r:'#5a5d64';rr(c,-90,-26,180,50,12);c.fill();c.strokeStyle=COL.bronze;c.lineWidth=2;c.stroke();
  c.fillStyle='#fff';c.font='800 20px '+getComputedStyle(document.body).fontFamily;c.textAlign='center';c.fillText(w===0?'왼쪽 승리':w===1?'오른쪽 승리':'무승부',0,7);c.restore()}
};

/* ---------- 결과 화면에 붙이기 ---------- */
function result(r,o,box){if(!r)return;countUp(r);
 var host=r.querySelector('.gca-rp');if(host){if(r._rp&&r._rp.io)r._rp.io.disconnect();if(r._rp&&r._rp.ro)r._rp.ro.disconnect();if(r._rp)r._rp.pause();r._rp=new Replay(host,o,box)}}
window.GCA={result:result,loading:loading,countUp:countUp,stagger:stagger,_build:build,reduced:RM};
})();
