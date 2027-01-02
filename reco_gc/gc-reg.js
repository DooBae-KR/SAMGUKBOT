/* 새 /추천 화면: 장수·전법 등록. 누를 때마다 봇에 저장한다(/api/reco op own·tr, 예전 화면과 같은 저장).
   개척 페이지 main.js가 장 내용을 카드(#chcard)로 복사하므로, 같은 이름의 칸은 문서 전체에서 함께 바꾼다. */
(function(){
var GC=window.GCDATA||{},A=GC.api||{},O0=GC.own||{h:[],s:[],tr:{}};
var S={h:new Set(O0.h),s:new Set(O0.s),tr:Object.assign({},O0.tr||{})},BUSY=false,DIRTY=false;
function each(sel,f){document.querySelectorAll(sel).forEach(f)}
function post(o){return fetch('/api/reco',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(Object.assign({t:A.t,acct:A.acct||'',season:A.season},o))})
 .then(function(r){return r.json().then(function(j){if(!r.ok||!j.ok)throw new Error(j.error||'저장하지 못했어요');return j})})}
function say(msg,err){each('.rg-msg',function(el){el.hidden=!msg;el.textContent=msg||'';el.classList.toggle('err',!!err)})}
function apply(){
 each('[data-rh]',function(el){var n=el.getAttribute('data-rh'),on=S.h.has(n),lv=S.tr[n]||0;el.classList.toggle('on',on);
  var b=el.querySelector('.rg-b');if(b)b.setAttribute('aria-pressed',on?'true':'false');
  el.querySelectorAll('.rg-sg').forEach(function(g,i){g.classList.toggle('on',i<lv)})});
 each('[data-rs]',function(el){var on=S.s.has(el.getAttribute('data-rs'));el.classList.toggle('on',on);el.setAttribute('aria-pressed',on?'true':'false')});
 each('[data-hn]',function(el){mark(el,S.h.has(el.getAttribute('data-hn')))});
 each('[data-sn]',function(el){mark(el,S.s.has(el.getAttribute('data-sn')))});
 each('[data-own-n]',function(el){el.textContent=el.getAttribute('data-own-n')==='h'?S.h.size:S.s.size});
 each('.rg-redo',function(el){el.hidden=!DIRTY});
 each('.greg',filter)}
function mark(el,on){var c=el.querySelector('.chk');if(c)c.hidden=!on;var kb=el.getAttribute('data-kb');if(kb!=null)el.setAttribute('data-k',kb+(on?'보유':''))}
function filter(box){var inp=box.querySelector('.rg-bar input'),v=(inp&&inp.value||'').trim().replace(/\s+/g,'').toLowerCase(),f=box.getAttribute('data-f')||'all';
 box.querySelectorAll('[data-rh],[data-rs]').forEach(function(el){var n=el.getAttribute('data-rh')||el.getAttribute('data-rs'),own=el.hasAttribute('data-rh')?S.h.has(n):S.s.has(n);
  var ok=(!v||el.getAttribute('data-k').toLowerCase().indexOf(v)>=0)&&(f==='all'||(f==='own')===own);el.style.display=ok?'':'none'});
 box.querySelectorAll('.rg-grid').forEach(function(g){var any=[].some.call(g.children,function(x){return x.style.display!=='none'});g.style.display=any?'':'none';
  var h=g.previousElementSibling;if(h&&h.classList.contains('rg-g'))h.style.display=any?'':'none'})}
function done(){DIRTY=true;say('');apply();if(window.GCAPP&&GCAPP.own)try{GCAPP.own(Array.from(S.h),Array.from(S.s))}catch(e){}}
function fail(e){say((e&&e.message)||'저장하지 못했어요. 잠시 뒤 다시 눌러 주세요.',true)}
window.GCR={
 t:function(btn){if(BUSY)return;var el=btn.closest('[data-rh],[data-rs]');if(!el)return;var isH=el.hasAttribute('data-rh'),n=el.getAttribute(isH?'data-rh':'data-rs'),set=isH?S.h:S.s,on=!set.has(n);
  BUSY=true;btn.classList.add('busy');
  post({op:'own',kind:isH?'h':'s',name:n,on:on}).then(function(){if(on)set.add(n);else{set.delete(n);if(isH)delete S.tr[n]}done()},fail).then(function(){BUSY=false;btn.classList.remove('busy')})},
 st:function(btn,k){if(BUSY)return;var el=btn.closest('[data-rh]');if(!el)return;var n=el.getAttribute('data-rh');if(!S.h.has(n)){say('먼저 장수를 눌러 보유로 등록해 주세요.',true);return}
  var v=(S.tr[n]||0)===k?k-1:k;BUSY=true;el.classList.add('busy');
  post({op:'tr',name:n,n:v}).then(function(){if(v)S.tr[n]=v;else delete S.tr[n];done()},fail).then(function(){BUSY=false;el.classList.remove('busy')})},
 q:function(inp){var box=inp.closest('.greg');if(box)filter(box)},
 f:function(btn){var box=btn.closest('.greg');if(!box)return;box.setAttribute('data-f',btn.getAttribute('data-f'));
  btn.parentNode.querySelectorAll('button').forEach(function(b){b.classList.toggle('on',b===btn)});filter(box)},
 redo:function(){try{sessionStorage.setItem('gc-ch','1')}catch(e){}location.reload()},
 apply:apply
};
apply();
var cc=document.getElementById('chcard');
if(cc&&'MutationObserver' in window)new MutationObserver(function(){setTimeout(apply,0)}).observe(cc,{childList:true});
})();
