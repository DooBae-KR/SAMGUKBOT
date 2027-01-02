/* 새 /추천 화면: 01장 내 추천 편성(PvP·개척)과 티어덱 '내 상황'을 채운다.
   추천 계산은 숨은 계산기(iframe #gceng, 예전 추천 페이지의 계산 코드)가 하고, 여기서는 받은 결과를 개척 모양 카드로 그린다.
   개척 main.js가 장 내용을 카드(#chcard)로 복사하므로, 칸은 data-gc 이름으로 찾아 문서 전체에서 함께 칠한다. */
(function(){
'use strict';
var GC=window.GCDATA=window.GCDATA||{};
var plain=function(s){return String(s==null?'':s).replace(/\*\*|`/g,'')};
var esc=function(s){return String(s==null?'':s).replace(/[&<>"']/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})};
function eng(){var f=document.getElementById('gceng');try{return f&&f.contentWindow&&f.contentWindow.ENG||null}catch(e){return null}}
function sized(u,w,h){return u?String(u).replace(/^\/img\/([HS])\/\d+x\d+\//,'/img/$1/'+w+'x'+h+'/'):''}
var ST={pvp:{status:'loading',progress:'추천을 불러오는 중이에요…'},dev:{status:'loading',progress:'추천을 불러오는 중이에요…'}};

/* ---------- 카드 조각 (서버 reco_gc.py 의 mem·tac·combo 와 같은 모양) ---------- */
function hattrs(n){var a=(GC.hinfo||{})[n]||{};var ts=a.sk?'고유 전법 · '+a.sk+(a.skx?' ('+a.skx+')':''):'';
 return 'tabindex="0" data-tt="'+esc(n)+'"'+(a.tm?' data-tm="'+esc(a.tm)+'"':'')+(ts?' data-ts="'+esc(ts)+'"':'')+' data-td="'+esc(a.td||'설명 자료가 없는 장수입니다.')+'"'}
function tac(t){var n=t&&t.n||t||'',x=(GC.tinfo||{})[n]||{},src=sized(t&&t.img||x.img,104,160),alt=(t&&t.alt&&t.alt.length)?' 대체: '+t.alt.join(' / '):'';
 var im=src?'<img loading="lazy" src="'+esc(src)+'" width="104" height="160" alt="'+esc(n)+'">':'<div class="ph"><b>'+esc(n)+'</b></div>';
 return '<div class="slot"><div class="tac" tabindex="0" data-tt="'+esc(n)+'"'+(x.tm?' data-tm="'+esc(x.tm)+'"':'')+' data-td="'+esc((x.td||'설명 자료가 없는 전법입니다.')+alt)+'">'+im+'<span>'+esc(n)+'</span></div></div>'}
function mem(h){var n=h.n,src=sized(h.img||(GC.himg||{})[n],120,188),tacs=h.tac||[];
 var im=src?'<img loading="lazy" src="'+esc(src)+'" width="120" height="188" alt="'+esc(n)+'">':'<div class="ph"><b>'+esc(n)+'</b></div>';
 var tl=tacs.map(function(t){return t.n}).join(' · ')||'전법 부족',eq=h.eq||{},ti=h.ti||{};
 var dl=[['위치 · 병종',[h.pos,h.troop].filter(Boolean).join(' · ')],['스탯',(ti['스탯']||[]).join(' / ')],['특기',eq.trait?eq.trait+(eq.alt?' (대체 '+eq.alt+')':''):''],['이펙트',(eq.effects||[]).join(', ')],['대체',h.src||'']];
 var dls=dl.filter(function(x){return x[1]}).map(function(x){return '<dt>'+esc(x[0])+'</dt><dd>'+esc(x[1])+'</dd>'}).join('');
 return '<div class="mem s3m"><div class="por"><div class="pimg" '+hattrs(n)+'>'+im+'</div><div><div class="nm">'+esc(n)+'</div><div class="pos">전법</div><div class="tl">'+esc(tl)+'</div></div></div><div class="slots">'+tacs.map(tac).join('')+'</div>'+(dls?'<dl class="dh-t">'+dls+'</dl>':'')+'</div>'}
function flow(u){var f=u.flow||{},s=f.start||{},L=['전투 시작: 지휘 '+((s['지휘']||[]).join(' · ')||'-')+' → 패시브 '+((s['패시브']||[]).join(' · ')||'-')];
 (f.turn||[]).forEach(function(t,k){L.push((k+1)+'번째 '+t[0]+': 액티브 '+((t[2]||[]).join(' · ')||'-')+' → 평타'+((t[3]||[]).length?' → 추격 '+t[3].join(' · '):''))});
 if(u.status&&(u.status.g||[]).length)L.push('부여 이상상태 '+u.status.g.join(', '));return L.map(esc).join('<br>')}
function avg(u){var ms=u.simulation&&u.simulation.matches||[];return ms.length?Math.round(ms.reduce(function(a,m){return a+m.win},0)/ms.length):null}
function combo(u,cid){var hs=(u.heroes||[]).filter(function(h){return h.n}),ds=[],ms=u.simulation&&u.simulation.matches||[];
 if(ms.length)ds.push(['모의 승률',esc('티어덱 '+ms.length+'개 상대 평균 '+avg(u)+'% · '+ms.map(function(m){return m.name+' '+m.win+'%'}).join(' · ')+' (각 '+(ms[0].runs||0)+'판)')]);
 ds.push(['행동 순서',flow(u)]);if(u.note)ds.push(['비고',esc(u.note)]);
 return '<div class="combo s3c" id="'+cid+'"><div class="combo-h"><span class="n">'+('0'+u.i).slice(-2)+'</span><h3>'+esc(u.name||'자유 편성')+' <small class="alias">'+esc(u.tier||'')+'</small></h3><span class="form">'+esc(u.form||'')+'</span></div><div class="trio">'+hs.map(mem).join('')+'</div>'
  +ds.map(function(d){return '<div class="desc cp"><b class="lab">'+esc(d[0])+'</b>'+d[1]+'</div>'}).join('')+'</div>'}
function oneLine(units,pre){var hasW=units.some(function(u){return avg(u)!=null});return '<div class="scroll"><table class="t gtab ol-t"><tr><th>부대</th><th>장수 3명</th><th>진형</th>'+(hasW?'<th>모의 승률</th>':'<th>티어</th>')+'</tr>'+units.map(function(u,k){
  var chips=(u.heroes||[]).filter(function(h){return h.n}).map(function(h){var s=sized(h.img||(GC.himg||{})[h.n],28,44);return '<span class="ol-h">'+(s?'<img src="'+esc(s)+'" width="28" height="44" alt="">':'')+'<b>'+esc(h.n)+'</b></span>'}).join('');
  var w=avg(u);return '<tr><td class="lv"><a href="#'+pre+(k+1)+'">'+('0'+u.i).slice(-2)+'</a></td><td><div class="ol">'+chips+'</div><span class="cp-hint">'+esc(u.name||'자유 편성')+'</span></td><td>'+esc(u.form||'')+'</td><td>'+(hasW?(w==null?'-':w+'%'):esc(u.tier||'-'))+'</td></tr>'}).join('')+'</table></div>'}
function block(mode){var s=ST[mode],pre=mode==='pvp'?'rp':'rd';
 if(s.status==='loading')return '<div class="gca-load" role="status"><span class="gca-sw" aria-hidden="true"><i></i><i></i></span><span>'+esc(s.progress||'추천을 불러오는 중이에요…')+'</span></div>';
 if(s.status==='error')return '<p class="cp-hint" role="status">'+esc(s.notice||'추천을 불러오지 못했어요.')+'</p><p><button type="button" class="cc-go" style="border:0;cursor:pointer;font:inherit;font-weight:700" onclick="GCAPP.retry(\''+mode+'\')">다시 불러오기</button></p>';
 var U=s.units||[];if(!U.length)return '<p class="cp-hint">'+esc(s.notice||'지금 보유 장수로는 추천 부대를 만들지 못했어요. 03장에서 보유 장수와 전법을 등록해 주세요.')+'</p>';
 return '<p class="cp-hint" style="margin:6px 0 0">'+(mode==='pvp'?'티어덱 순서대로 내 보유로 채웠고, 장수 3명이 다 찬 덱이 먼저예요. 장수가 겹치지 않게 최대 5부대예요.':'보유 장수와 전법에 맞춘 개척용 부대예요.')+' 지금 '+U.length+'부대가 나와요.'+(s.notice?' '+esc(s.notice):'')+'</p>'+oneLine(U,pre)}
function cards(mode){var s=ST[mode];if(s.status!=='ready')return '';var pre=mode==='pvp'?'rp':'rd';return (s.units||[]).map(function(u,k){return combo(u,pre+(k+1))}).join('')}
function paint(){['pvp','dev'].forEach(function(m){
  document.querySelectorAll('[data-gc="'+m+'"]').forEach(function(el){el.innerHTML=block(m)});
  document.querySelectorAll('[data-gc="'+m+'-cards"]').forEach(function(el){var h=cards(m);
   if(el.closest&&el.closest('#chcard'))h=h.replace(/\sid="/g,' data-cv="');   /* 카드(#chcard) 안 복사본은 main.js처럼 id 대신 data-cv(본문과 id가 겹치지 않게) */
   el.innerHTML=h})});
 document.querySelectorAll('[data-gc="sub1"]').forEach(function(el){var p=ST.pvp,d=ST.dev;el.textContent=el.getAttribute('data-base')+' · PvP '+(p.status==='ready'?(p.units||[]).length+'부대':'계산 중')+' · 개척 '+(d.status==='ready'?(d.units||[]).length+'부대':'계산 중')});
 simOpts();deckStats();mono();if(window.GCA)GCA.stagger(document.getElementById('chcard'))}

/* ---------- 시뮬레이션 왼쪽 목록에 내 추천을 넣는다 ---------- */
function mini(u){return {form:u.form||'',heroes:(u.heroes||[]).map(function(h){return {n:h.n||'',tac:(h.tac||[]).slice(0,2).map(function(t){return {n:t.n}}),add:h.add,tr:h.tr,
  ti:['병법','병종','병종 특화','장비 특성','장비 특기'].reduce(function(o,k){o[k]=(h.ti||{})[k]||[];return o},{}),eq:h.eq?{trait:h.eq.trait,effects:h.eq.effects||[]}:null}})}}
function uname(u,kind,k){return kind+' '+(k+1)+' · '+(u.name||'자유 편성')+' ('+(u.heroes||[]).filter(function(h){return h.n}).map(function(h){return h.n}).join(' · ')+')'}
function simOpts(){var p=ST.pvp.status==='ready'?ST.pvp.units||[]:[],d=ST.dev.status==='ready'?ST.dev.units||[]:[];GC.pvp=p.map(mini);GC.dev=d.map(mini);
 var html=(p.length?'<optgroup class="gc-mine" label="내 PvP 추천">'+p.map(function(u,k){return '<option value="p:'+k+'">'+esc(uname(u,'PvP',k))+'</option>'}).join('')+'</optgroup>':'')
  +(d.length?'<optgroup class="gc-mine" label="내 개척 추천">'+d.map(function(u,k){return '<option value="d:'+k+'">'+esc(uname(u,'개척',k))+'</option>'}).join('')+'</optgroup>':'');
 document.querySelectorAll('select.gcs-sel[data-side="L"]').forEach(function(sel){var n=p.length+'/'+d.length;if(sel.getAttribute('data-n')===n)return;sel.setAttribute('data-n',n);
  var keep=sel.value;[].slice.call(sel.querySelectorAll('.gc-mine')).forEach(function(g){g.parentNode.removeChild(g)});
  var tmp=document.createElement('select');tmp.innerHTML=html;[].slice.call(tmp.children).reverse().forEach(function(c){sel.insertBefore(c,sel.firstChild)});
  var box=sel.closest('.gcsim');if(p.length&&box&&!box._touched&&window.GCS){sel.value='p:0';GCS.pick(sel)}else sel.value=keep})}
/* 티어덱 '내 상황' */
function deckStats(){var E=eng();if(!E||!E.deckStat)return;
 document.querySelectorAll('[data-ds]').forEach(function(el){if(el._ds)return;var s=E.deckStat(el.getAttribute('data-ds'));if(!s)return;el._ds=1;
  var t=s.full?'✓ 바로 편성 가능':'장수 '+s.hh+'/'+s.th+(s.at!=null?(s.at?' · 전법 '+s.ah+'/'+s.at:''):' · 전법 '+s.ht+'/'+s.tt);
  if(el.getAttribute('data-dk')==='miss'){var L=s.mh.map(function(m){return '장수 '+m.want+' 없음 → 대체 후보 '+((m.sub||[]).join(', ')||'없음')}).concat(s.mt.map(function(m){return m.hero+'의 전법 '+m.want+' 없음 → 대체 후보 '+((m.sub||[]).join(', ')||'없음')}));
   el.innerHTML=L.length?L.map(esc).join('<br>'):'부족한 것이 없어요.';return}
  el.innerHTML=s.full?'<b>'+esc(t)+'</b>':esc(t)})
 rkxSum()}
/* 02 티어덱: 내가 갖지 않은 장수·전법은 흑백(두배님 1-2). 03장 등록이 바뀌면 바로 다시 칠한다 */
var nkj=function(x){return String(x||'').replace(/[\s·\-*]/g,'')};
function mono(){var o=GC.own||{},H={},S={};(o.h||[]).forEach(function(n){H[n]=1});(o.s||[]).forEach(function(n){S[nkj(n)]=1});
 document.querySelectorAll('[data-oh]').forEach(function(el){el.classList.toggle('gc-no',!H[el.getAttribute('data-oh')])});
 document.querySelectorAll('[data-os]').forEach(function(el){el.classList.toggle('gc-no',!S[nkj(el.getAttribute('data-os'))])});
 document.querySelectorAll('.rkx .combo .pimg[data-tt]').forEach(function(el){el.classList.toggle('gc-no',!H[el.getAttribute('data-tt')])});
 document.querySelectorAll('.rkx .combo .tac[data-tt]').forEach(function(el){el.classList.toggle('gc-no',!S[nkj(el.getAttribute('data-tt'))])})}
/* 02 티어덱: 요약 카드 · 찾기 · 정렬 */
function rkxSum(){var E=eng();if(!E||!E.deckStat)return;var L=[].slice.call(document.querySelectorAll('details.rkx')),n=0,best=null,bs=-1;
 L.forEach(function(d){var nm=(d.querySelector('[data-ds]')||{}).getAttribute&&d.querySelector('[data-ds]').getAttribute('data-ds'),s=nm&&E.deckStat(nm);if(!s)return;var r=s.full?2:(s.hh+s.ht)/Math.max(1,s.th+s.tt);d.setAttribute('data-r',r);if(s.full)n++;if(r>bs){bs=r;best=d}});
 [].forEach.call(document.querySelectorAll('[data-rkx="cnt"]'),function(c){c.textContent=n});
 /* 세 번째 요약 카드: 보유가 없으면 '보유 등록' 단추, 있으면 내 보유로 가까운 덱 3개(다 찬 덱 먼저, 같으면 티어덱 순서) */
 var own=GC.ownN!=null?GC.ownN:((GC.own||{}).h||[]).length,rec=L.filter(function(d){return d.getAttribute('data-r')!=null&&!(d.closest&&d.closest('#chcard'))}).sort(function(a,b){return (+b.getAttribute('data-r'))-(+a.getAttribute('data-r'))||(a.getAttribute('data-i')-b.getAttribute('data-i'))}).slice(0,3);
 [].forEach.call(document.querySelectorAll('[data-rkx="reco"]'),function(box){box.hidden=!own;var ol=box.querySelector('.rkx-rl');if(!ol||!own)return;
  ol.innerHTML=rec.map(function(d){var b=d.querySelector('.rkx-nm b'),nm=d.querySelector('[data-ds]').getAttribute('data-ds'),ds=d.querySelector('.rkx-ds'),id=d.id||d.getAttribute('data-cv');
   return '<li><a href="#'+esc(id)+'" onclick="RKX.open(this)"><b>'+esc(b?b.textContent:nm)+'</b> <small>'+esc(nm)+'</small></a> <span class="rkx-ds">'+(ds?ds.innerHTML:'')+'</span></li>'}).join('')||'<li>확인 중…</li>'});
 [].forEach.call(document.querySelectorAll('[data-rkx="reg"]'),function(box){box.hidden=!!own});var h=document.querySelector('[data-rkx="near"]');
 if(h&&best){var b=best.querySelector('.rkx-nm b'),p=best.querySelector('.rkx-pics'),ds=best.querySelector('.rkx-ds');h.innerHTML='<small>'+(n?'내 보유로 바로 가능':'내 보유에 가장 가까운 덱')+'</small><b>'+esc(b?b.textContent:'')+'</b><div class="rkx-pics big">'+(p?p.innerHTML:'')+'</div><span class="rkx-ds">'+(ds?ds.innerHTML:'')+'</span>'}}
window.RKX={open:function(a){var id=(a.getAttribute('href')||'').slice(1),cc=a.closest('#chcard'),d=cc?cc.querySelector('[data-cv="'+id+'"]'):document.getElementById(id);if(d&&d.tagName==='DETAILS')d.open=true},
 find:function(v){var q=String(v||'').trim().split(/\s+/).filter(Boolean).map(function(w){return w.replace(/[\s·\-*]/g,'')}),k=0;
  [].forEach.call(document.querySelectorAll('details.rkx'),function(d){var t=d.getAttribute('data-q')||'',ok=q.every(function(w){return t.indexOf(w)>=0});d.style.display=ok?'':'none';if(ok)k++});var no=document.querySelector('.rkx-none');if(no)no.hidden=k>0},
 sort:function(m){var box=document.querySelector('.rkx-list');if(!box)return;var L=[].slice.call(box.children);
  L.sort(function(a,b){return m==='own'?((+b.getAttribute('data-r')||0)-(+a.getAttribute('data-r')||0))||(a.getAttribute('data-i')-b.getAttribute('data-i')):(a.getAttribute('data-i')-b.getAttribute('data-i'))});
  L.forEach(function(d,i){box.appendChild(d);var no=d.querySelector('.rkx-no');if(no)no.textContent=i+1});[].forEach.call(document.querySelectorAll('.rkx-sb'),function(x){x.classList.toggle('on',x.getAttribute('data-s')===m)})}};

/* ---------- 계산기가 준비되면 추천을 불러온다 ---------- */
function load(mode){var E=eng();if(!E||!E.recommend){T0=Date.now();start();return Promise.resolve()}ST[mode]={status:'loading',progress:'추천을 불러오는 중이에요…'};paint();
 return new Promise(function(res){E.recommend(mode,function(s){s=s||{};
  ST[mode]={status:s.status||'loading',progress:s.progress,units:s.units,notice:s.notice?plain(s.notice):s.notice};paint();if(s.status==='ready'||s.status==='error')res()})})}
var T0=Date.now(),ENG_WAIT=60000;
function start(){var E=eng();if(!E||!E.recommend){
  if(Date.now()-T0>ENG_WAIT){['pvp','dev'].forEach(function(m){ST[m]={status:'error',notice:'추천 계산기를 불러오지 못했어요. 새로고침해 주세요. 계속 안 되면 디스코드에서 /추천 으로 새 링크를 받아 주세요.'}});paint();
   var f=document.getElementById('gceng');if(f&&!f._re){f._re=1;T0=Date.now();f.src=f.src;setTimeout(start,400)}return}
  setTimeout(start,400);return}
 deckStats();load('pvp').then(function(){return load('dev')})}
function own(h,s){GC.ownN=(h||[]).length;GC.own=Object.assign({},GC.own||{},{h:(h||[]).slice(),s:(s||[]).slice()});mono();var E=eng();if(!E||!E.setOwn)return;E.setOwn(h,s);document.querySelectorAll('[data-ds]').forEach(function(el){el._ds=0});deckStats()}
window.GCAPP={retry:function(m){load(m)},paint:paint,state:ST,own:own};
document.addEventListener('change',function(e){var t=e.target;if(t&&t.closest&&t.closest('.gcsim')){var b=t.closest('.gcsim');b._touched=true}},true);
var cc=document.getElementById('chcard');
if(cc&&'MutationObserver' in window)new MutationObserver(function(ms){if(ms.some(function(m){return [].some.call(m.addedNodes,function(n){return n.nodeType===1&&n.classList&&n.classList.contains('cv-body')})}))setTimeout(paint,0)}).observe(cc,{childList:true});
paint();
if(document.readyState==='complete')start();else window.addEventListener('load',start);
})();
