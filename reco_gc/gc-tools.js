/* 추천 미리보기 도구: 도감 검색, 시뮬레이션.
   개척 페이지의 main.js는 장 내용을 복사해서 카드에 넣기 때문에, 여기 기능은 id 대신
   가장 가까운 .gcsim / .gcdex 상자를 기준으로 움직인다. 계산은 추천 페이지의 시뮬레이터(engine.html)를 그대로 쓴다. */
(function(){
var GC=window.GCDATA||{};
var esc=function(s){return String(s==null?'':s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})};
function eng(){var f=document.getElementById('gceng');try{return f&&f.contentWindow&&f.contentWindow.ENG||null}catch(e){return null}}

/* ---------- 도감 ---------- */
window.GCD={
 q:function(inp){var box=inp.closest('.gcdex');if(!box)return;var v=inp.value.trim().replace(/\s+/g,'').toLowerCase();var n=0;
  box.querySelectorAll('[data-k]').forEach(function(el){var on=!v||el.getAttribute('data-k').toLowerCase().indexOf(v)>=0;el.style.display=on?'':'none';if(on)n++});
  box.querySelectorAll('.combo').forEach(function(c){var any=[].some.call(c.querySelectorAll('[data-k]'),function(x){return x.style.display!=='none'});c.style.display=any?'':'none'});
  var o=box.querySelector('.gcd-n');if(o)o.textContent=v?n+'개 찾음':''}
};

/* ---------- 시뮬레이션 ---------- */
function sideFrom(val){var E=eng();if(!E||!val)return null;var k=val.slice(0,1),v=val.slice(2);
 if(k==='t')return E.deck(v);
 var L=k==='p'?GC.pvp:GC.dev,u=L&&L[+v];return u?E.unit(u):null}
function tacSel(side,k,j,cur){
 var o='<option value="">(비움)</option>';
 (GC.tacs||[]).forEach(function(g){o+='<optgroup label="'+esc(g[0])+'">'+g[1].map(function(n){return '<option'+(n===cur?' selected':'')+'>'+esc(n)+'</option>'}).join('')+'</optgroup>'});
 if(cur&&!(GC.tacIdx||{})[cur])o='<option selected>'+esc(cur)+'</option>'+o;
 return '<select aria-label="전법 '+(j+1)+'" style="width:100%;max-width:100%;font:inherit;font-size:12.5px;margin-top:4px" onchange="GCS.tac(this,\''+side+'\','+k+','+j+')">'+o+'</select>'}
/* 병종·병종 특화·병법·특기·이펙트: 장수 카드에는 한 줄 요약, 아래 상자에서 장수별로 고친다 */
function M(){var E=eng();return E&&E.meta||{}}
function baseOf(t){var m=M();return (m.sub||{})[t]||t||''}
function subOf(t){var m=M();return (m.sub||{})[t]?t:''}
function stTag(st){return st==='on'?'<i class="gx-ok">계산 반영</i>':st==='part'?'<i class="gx-pt">일부 반영</i>':st==='off'?'<i class="gx-no">설명만</i>':''}
function trSt(n){var m=M();return (m.noTr||[]).indexOf(n)>=0?'off':'on'}
function efSt(n){var m=M();return (m.noEf||[]).indexOf(n)>=0?'off':'on'}
function troopSt(t){return 'on'}
function pts(x){return 50+10*Math.max(0,Math.min(5,+(x&&x.stone)||0))}
function isAuto(x){return !((x&&x.add)||[]).some(function(v){return +v})}
function sumLine(x){var t=x.troop||'병종 없음',bs=(x.bs||[]).filter(Boolean),ef=(x.ef||[]).filter(Boolean);
 return '<span class="gx-c">돌 '+(+x.stone||0)+' · '+(isAuto(x)?'자동 배분':'직접 배분')+'</span><span class="gx-c gx-tr">'+esc(t)+'</span><span class="gx-c">병법 '+bs.length+'</span><span class="gx-c">'+esc(x.tr||'특기 없음')+'</span><span class="gx-c">'+(ef.length?esc(ef.join('·')):'이펙트 없음')+'</span>'}
function heroCard(side,u,k,on){var n=u.h[k];if(!n)return '';var im=(GC.himg||{})[n],a=(GC.hinfo||{})[n]||{};
 var pic=im?'<img loading="lazy" src="'+esc(im)+'" width="120" height="188" alt="'+esc(n)+'">':'<div class="ph"><b>'+esc(n)+'</b></div>';
 var t=u.t[k]||[],x=u.x[k]||{};
 return '<div class="mem s3m'+(on?' gx-on':'')+'"><div class="por"><div class="pimg">'+pic+'</div><div><div class="nm">'+esc(n)+'</div></div></div>'
  +tacSel(side,k,0,t[0]||'')+tacSel(side,k,1,t[1]||'')
  +'<button type="button" class="gx-sum" aria-pressed="'+(on?'true':'false')+'" onclick="GCS.ed(this,\''+side+'\','+k+')">'+sumLine(x)+'<span class="gx-go">'+(on?'고치는 중':'설정 고치기')+'</span></button></div>'}
function opt(v,cur,l){return '<option value="'+esc(v)+'"'+(v===cur?' selected':'')+'>'+esc(l==null?v:l)+'</option>'}
function seg(side,k,key,list,cur,lab){return '<div class="gx-seg" role="group" aria-label="'+esc(lab)+'">'+list.map(function(o){var v=o[0];return '<button type="button" aria-pressed="'+(v===cur?'true':'false')+'" onclick="GCS.set(this,\''+side+'\','+k+',\''+key+'\',\''+esc(v)+'\')">'+esc(o[1])+'</button>'}).join('')+'</div>'}
function editor(side,u,k){var E=eng(),m=M(),n=u.h[k],x=u.x[k];if(!E||!n||!x)return '';
 var base=baseOf(x.troop),sub=subOf(x.troop),def=E.heroTroop(n),src=x.src||{};
 var tabs='<div class="gx-tabs" role="tablist">'+u.h.map(function(h,i){return h?'<button type="button" role="tab" aria-selected="'+(i===k?'true':'false')+'" onclick="GCS.ed(this,\''+side+'\','+i+')">'+esc(h)+'</button>':''}).join('')+'</div>';
 var row=function(l,body,st,desc){return '<div class="gx-row"><div class="gx-l">'+l+(st?' '+stTag(st):'')+'</div><div class="gx-v">'+body+(desc?'<p class="gx-d">'+desc+'</p>':'')+'</div></div>'};
 /* 돌 단계 · 스탯 배분 */
 var SN=['무력','지력','통솔','선공'],P=pts(x),au=isAuto(x),AA=(E.autoAdd(u)||[])[k]||[0,0,0,0],ad=au?AA:(x.add||[0,0,0,0]).map(function(v){return +v||0}),bs0=E.base(n);
 var used=ad.reduce(function(a,v){return a+v},0),left=P-used;
 var stn=seg(side,k,'stone',[0,1,2,3,4,5].map(function(i){return [String(i),i+'돌']}),String(+x.stone||0),'돌 단계');
 var sts='<div class="gx-st">'+SN.map(function(q,i){return '<div class="gx-sv'+(au?' gx-au':'')+'"><span class="gx-sl">'+q+'</span>'
   +'<button type="button" aria-label="'+q+' 10 빼기" onclick="GCS.stat(this,\''+side+'\','+k+','+i+',-10)"'+(ad[i]<=0?' disabled':'')+'>−</button>'
   +'<input type="number" inputmode="numeric" min="0" max="'+P+'" step="1" aria-label="'+q+' 투자" value="'+ad[i]+'" onchange="GCS.stat(this,\''+side+'\','+k+','+i+',null,this.value)">'
   +'<button type="button" aria-label="'+q+' 10 더하기" onclick="GCS.stat(this,\''+side+'\','+k+','+i+',10)"'+(left<=0?' disabled':'')+'>+</button>'
   +'<span class="gx-sf">'+Math.round(bs0[i])+' → <b>'+Math.round(bs0[i]+ad[i])+'</b></span></div>'}).join('')+'</div>';
 var sDesc='돌 '+(+x.stone||0)+'단계 · 포인트 '+P+' 중 <b>'+used+'</b> 사용 · 남은 포인트 <b'+(left>0?' class="gx-left"':'')+'>'+left+'</b>'
   +'<br>'+(au?'지금은 <b>티어덱대로 자동</b> 배분이에요'+(x.plan?'('+esc(x.plan)+')':'(티어덱 배분 정보가 없어 주 능력치에 몰아 줘요)')+'. 숫자를 바꾸면 직접 배분으로 바뀌어요.':'직접 배분이에요.')
   +' <button type="button" class="gx-auto" onclick="GCS.auto(this,\''+side+'\','+k+')"'+(au?' disabled':'')+'>티어덱대로 자동</button>'
   +'<br><span class="gx-src">50렙 50포인트에 돌 1개마다 10포인트가 더해져요. 화살표 오른쪽은 기본+투자 값이고, 진영·진형 보너스는 전투에서 더해져요.</span>';
 var r0=row('돌 · 스탯','<div>'+stn+'</div>'+sts,'on',sDesc);
 /* 병종 */
 var bl=(m.bases||[]).map(function(b){return [b,b]}),tB=(m.trBase||{})[base]||[];
 var tDesc=(m.season&&m.season!==2?'병종 정통·특화는 시즌2에만 있어요. 이 시즌은 병종 상성과 같은 병종 2명 보너스만 계산해요.':base?tB.map(function(z){return esc(z)}).join('<br>'):'병종을 고르면 기본 특성이 나와요.')+'<br><span class="gx-src">장수 기본 '+esc(def||'없음')+(src.troop==='티어덱'?' · 지금 값은 티어덱 정보에서 가져왔어요':'')+'</span>';
 var r1=row('병종',seg(side,k,'base',bl,base,'병종'),base?troopSt(x.troop):'',tDesc);
 /* 병종 특화 */
 var s2=!m.season||m.season===2,subs=s2?Object.keys(m.sub||{}).filter(function(z){return m.sub[z]===base}):[];
 var r2=row('병종 특화',subs.length?seg(side,k,'sub',[['','없음']].concat(subs.map(function(z){return [z,z]})),sub,'병종 특화'):'<span class="gx-d">'+(!s2?'병종 특화는 시즌2에만 있어요.':base?esc(base)+'은 특화가 없어요.':'병종부터 골라 주세요.')+'</span>',sub?'on':'',
  sub?((m.trSub||{})[sub]||[]).slice(1).map(function(z){return esc(z)}).join('<br>'):'');
 /* 병법 */
 var bo=E.bfOpts(n);
 var bsel=[0,1,2].map(function(i){var c=(x.bs||[])[i]||'',oth=(x.bs||[]).filter(function(z,j){return z&&j!==i});
  var o=function(L){return L.filter(function(b){return oth.indexOf(b)<0}).map(function(b){return opt(b,c)}).join('')};
  return '<select aria-label="병법 '+(i+1)+'" onchange="GCS.set(this,\''+side+'\','+k+',\'bs'+i+'\',this.value)">'+opt('',c,'병법 없음')
   +(bo.gold.length?'<optgroup label="'+esc(n)+' 금병법">'+o(bo.gold)+'</optgroup>':'')+'<optgroup label="공통 병법">'+o(bo.common)+'</optgroup></select>'}).join('');
 var bdesc=(x.bs||[]).filter(Boolean).map(function(b){return '<span class="gx-li">&lt;'+esc(b)+'&gt; '+(bo.gold.indexOf(b)>=0?'<i class="gx-gold">금병법</i> ':'')+stTag(E.bfState(b,n))+' '+esc(E.bfDesc(b,n))+'</span>'}).join('');
 var bnote='<span class="gx-src">'+(bo.gold.length?esc(n)+' 금병법 '+bo.gold.length+'개('+bo.gold.map(esc).join(', ')+')와 공통 병법만 고를 수 있어요.':esc(n)+'에게 매핑된 금병법이 시트에 없어서 공통 병법만 고를 수 있어요.')
  +((src.bfSwap||[]).length?'<br>티어덱 표기를 시트 이름으로 바꿨어요: '+src.bfSwap.map(esc).join(', '):'')
  +((src.bfDrop||[]).length?'<br>티어덱 원문 중 이 장수 금병법도 공통 병법도 아닌 것은 뺐어요: '+src.bfDrop.map(esc).join(', '):'')+'</span>';
 bdesc+=bnote;
 var r3=row('병법','<div class="gx-3">'+bsel+'</div>','',bdesc);
 /* 특기 */
 var exc=(m.exc||[]).filter(function(z){return !(m.exh||{})[z]||m.exh[z]===n});
 var tsel='<select aria-label="특기" onchange="GCS.set(this,\''+side+'\','+k+',\'tr\',this.value)">'+opt('',x.tr||'','특기 없음')+'<optgroup label="기본 옵션">'+(m.base||[]).map(function(z){return opt(z,x.tr||'')}).join('')+'</optgroup><optgroup label="절세무기 전용">'+exc.map(function(z){return opt(z,x.tr||'')}).join('')+'</optgroup></select>';
 var td=x.tr?((m.bsd||{})[x.tr]||(m.exd||{})[x.tr]||''):'';
 var r4=row('특기',tsel,x.tr?trSt(x.tr):'',x.tr?esc(td)+(src.eq?'<br><span class="gx-src">기본값은 '+esc(src.eq)+'에서 가져왔어요</span>':''):'');
 /* 이펙트 */
 var esel=[0,1].map(function(i){var c=(x.ef||[])[i]||'';return '<select aria-label="이펙트 '+(i+1)+'" onchange="GCS.set(this,\''+side+'\','+k+',\'ef'+i+'\',this.value)">'+opt('',c,'이펙트 없음')+(m.eff||[]).map(function(z){return opt(z,c)}).join('')+'</select>'}).join('');
 var edesc=(x.ef||[]).filter(Boolean).map(function(z){return '<span class="gx-li">&lt;'+esc(z)+'&gt; '+stTag(efSt(z))+' '+esc((m.efd||{})[z]||'')+'</span>'}).join('');
 var r5=row('이펙트','<div class="gx-2">'+esel+'</div>','',edesc);
 return tabs+'<div class="gx-box"><h5 class="gx-h">'+esc(n)+' 설정</h5>'+r0+r1+r2+r3+r4+r5+'</div>'}
function troopLine(u){var c={};(u.x||[]).forEach(function(x,i){if(!u.h[i])return;var b=baseOf(x&&x.troop);if(b)c[b]=(c[b]||0)+1});
 var ks=Object.keys(c);if(!ks.length)return '병종 없음';var bn=ks.filter(function(b){return c[b]>=2})[0];
 return ks.map(function(b){return b+' '+c[b]}).join(' · ')+(bn?' — <b>같은 병종 2명 보너스('+esc(bn)+')</b> 계산':'')}
function drawMatch(box){var el=box.querySelector('.gx-match');if(!el)return;var L=box._s&&box._s.L,R=box._s&&box._s.R;if(!L||!R){el.innerHTML='';return}
 var m=M(),w=m.win||{};
 el.innerHTML='<p><b>왼쪽</b> '+troopLine(L)+'</p><p><b>오른쪽</b> '+troopLine(R)+'</p><p class="cp-hint">병종 상성은 창병 → 기병 → 방패병 → 궁병 → 창병 순서로 앞이 유리해요. '+(m.tm?'상성 배율도 계산에 넣어요.':'상성 배율은 아직 계산에 넣지 않아요.')+'</p>'}
var FX={'기형진':'주장 받는 피해 6% 감소 · 부장 주는 피해 12% 증가','안형진':'주장 주는 피해 15% 증가 · 부장 통솔 +20','일자진':'세 장수 모두 받는 피해 8% 감소'};
function formSel(side,u){var E=eng(),L=(E&&E.forms&&E.forms())||[],f=u.f||'';if(f&&L.indexOf(f)<0)L=[f].concat(L);
 return '<label class="gx-fm"><b>진형</b> <select aria-label="진형" onchange="GCS.form(this,\''+side+'\')">'+opt('',f,'진형 없음')+L.map(function(z){return opt(z,f)}).join('')+'</select></label>'
  +' <span class="gx-d">'+(f?(FX[f]?esc(FX[f])+' '+stTag('on'):'이 진형의 효과는 아직 계산에 없어요 '+stTag('off')):'진형 효과 없이 싸워요')+'</span>'}
function drawSide(box,side){var el=box.querySelector('.gcs-deck[data-side="'+side+'"]');if(!el)return;var u=box._s&&box._s[side];
 box._ed=box._ed||{};
 if(!u){el.innerHTML='<p class="cp-hint">덱을 고르면 장수와 전법이 나와요.</p>';drawMatch(box);return}
 var k=box._ed[side];if(k==null||!u.h[k])k=null;
 el.innerHTML='<div class="gx-fmrow">'+formSel(side,u)+'</div><p class="cp-hint">전법 칸을 바꾸거나, 장수 아래 줄을 눌러 돌·스탯·병종·병법·특기·이펙트를 고칠 수 있어요.</p><div class="trio">'+u.h.map(function(_,i){return heroCard(side,u,i,i===k)}).join('')+'</div>'
  +(k!=null?'<div class="gx-ed'+(box._edOpen===side?' gca-open':'')+'">'+editor(side,u,k)+'</div>':'');if(box._edOpen===side)box._edOpen=null;
 drawMatch(box)}
function prep(box,cb){var E=eng();
 if(!E){var r=box.querySelector('.gcs-res');if(r&&!r.innerHTML){r.innerHTML='<p class="cp-hint gcs-wait">계산기를 불러오는 중이에요…</p>'}setTimeout(function(){prep(box,cb)},400);return}
 var w=box.querySelector('.gcs-res .gcs-wait');if(w)w.parentNode.removeChild(w);   /* 계산기가 뜨면 '불러오는 중' 문구를 지운다 */
 box._s=box._s||{};['L','R'].forEach(function(s){if(!box._s[s]){var sel=box.querySelector('select.gcs-sel[data-side="'+s+'"]');box._s[s]=sel?sideFrom(sel.value):null;drawSide(box,s)}});
 if(cb)cb()}
function pc(x){return Math.round(x*1000)/10}
function fmt(n){return Math.round(n).toLocaleString()}
function logView(log,names){var rs=[];log.forEach(function(e){if(e.r&&rs.indexOf(e.r)<0)rs.push(e.r)});if(!rs.length)return '';var rr=rs[0];
 var ts=[];log.forEach(function(e){if(e.r===rr&&ts.indexOf(e.t)<0)ts.push(e.t)});
 var side=function(t){return t?'오른쪽 ':'왼쪽 '};
 return '<div class="gsteps">'+ts.map(function(t){var es=log.filter(function(e){return e.r===rr&&e.t===t});
  var sum=[0,1].map(function(i){return es.filter(function(e){return e.k==='hit'&&e.at===i}).reduce(function(a,e){return a+e.dm},0)});
  var rows=es.map(function(e){
   if(e.k==='hit')return esc(e.a)+' → '+esc(e.d)+' · '+esc(e.tag)+' <b>-'+fmt(e.dm)+'</b>'+(e.cr?' (회심)':'');
   if(e.k==='heal')return esc(e.a)+' → '+esc(e.d)+' · '+esc(e.tag)+' <b>+'+fmt(e.v)+'</b>';
   if(e.k==='dodge')return esc(e.a)+' → '+esc(e.d)+' · '+esc(e.tag)+' 피함';
   if(e.k==='st')return esc(side(e.dt))+esc(e.d)+' · 상태 '+esc(e.tag);
   return ''}).filter(Boolean);
  var snap=es.filter(function(e){return e.k==='snap'})[0];
  return '<div class="step"><h4>'+t+'턴 <small>왼쪽이 준 피해 '+fmt(sum[0])+' · 오른쪽이 준 피해 '+fmt(sum[1])+'</small></h4><p>'+rows.join('<br>')+'</p>'
   +(snap?'<p><b>턴 끝 병력</b> '+snap.h.map(function(h){return esc(side(h.tm))+esc(h.n)+' '+fmt(h.hp)}).join(' · ')+'</p>':'')+'</div>'}).join('')+'</div>'}
function cfgView(box,o){var E=eng();if(!E)return '';var rows=[];
 ['L','R'].forEach(function(sd){var u=box._s[sd];u.h.forEach(function(n,k){if(!n)return;var x=u.x[k]||{};
  var bs=(x.bs||[]).filter(Boolean).map(function(b){var st=E.bfState(b,n);return esc(b)+(st==='off'?' <i class="gx-no">설명만</i>':st==='part'?' <i class="gx-pt">일부</i>':'')}).join(', ')||'-';
  var tr=x.tr?esc(x.tr)+(trSt(x.tr)==='off'?' <i class="gx-no">설명만</i>':''):'-';
  var ef=(x.ef||[]).filter(Boolean).map(function(z){return esc(z)+(efSt(z)==='off'?' <i class="gx-no">설명만</i>':'')}).join(', ')||'-';
  rows.push('<tr><td>'+(sd==='L'?'왼쪽':'오른쪽')+'</td><td><b>'+esc(n)+'</b></td><td>'+esc(x.troop||'-')+'</td><td>'+bs+'</td><td>'+tr+'</td><td>'+ef+'</td></tr>')})});
 var ref=[].concat((o.ref||[])[0]||[],(o.ref||[])[1]||[]).filter(function(r){return r&&r.k==='열전'});
 return '<div class="gj-w" style="margin-top:14px">계산에 넣은 설정</div><div class="scroll"><table class="t gtab gx-cfg"><tr><th>쪽</th><th>장수</th><th>병종</th><th>병법</th><th>특기</th><th>이펙트</th></tr>'+rows.join('')+'</table></div>'
  +(ref.length?'<p class="cp-hint">열전 인연도 계산했어요: '+ref.map(function(r){return esc(r.n)+'('+esc((r.who||[]).join(', '))+')'}).join(' · ')+'</p>':'')}
function clr(box){var r=box.querySelector('.gcs-res');if(r)r.innerHTML=''}
window.GCS={
 ed:function(btn,side,k){var box=btn.closest('.gcsim');if(!box||!box._s)return;box._ed=box._ed||{};var was=box._ed[side];box._ed[side]=(box._ed[side]===k&&btn.classList.contains('gx-sum'))?null:k;if(box._ed[side]!=null&&was==null)box._edOpen=side;drawSide(box,side);
  var e=box.querySelector('.gcs-deck[data-side="'+side+'"] .gx-ed');if(e&&btn.classList.contains('gx-sum')&&e.scrollIntoView)try{e.scrollIntoView({block:'nearest',behavior:'smooth'})}catch(_){}},
 set:function(el,side,k,key,v){var box=el.closest('.gcsim');if(!box||!box._s||!box._s[side])return;var x=box._s[side].x[k];if(!x)return;
  if(key==='stone'){x.stone=Math.max(0,Math.min(5,+v||0));if(!isAuto(x)){var c=pts(x);x.add=x.add.map(function(q){q=Math.max(0,Math.min(+q||0,c));c-=q;return q})}}
  else if(key==='base'){var s0=subOf(x.troop);x.troop=v;if(s0&&baseOf(s0)===v)x.troop=s0;x.src=x.src||{};x.src.troop='직접'}
  else if(key==='sub'){x.troop=v||baseOf(x.troop)}
  else if(key.slice(0,2)==='bs'){x.bs=(x.bs||['','','']).slice();x.bs[+key.slice(2)]=v}
  else if(key==='tr'){x.tr=v;x.sw=(M().exc||[]).indexOf(v)>=0}
  else if(key.slice(0,2)==='ef'){var ef=(x.ef||[]).slice();while(ef.length<2)ef.push('');ef[+key.slice(2)]=v;x.ef=ef}
  clr(box);var y=window.scrollY;drawSide(box,side);try{window.scrollTo(0,y)}catch(_){}},
 form:function(sel,side){var box=sel.closest('.gcsim');if(!box||!box._s||!box._s[side])return;box._s[side].f=sel.value;clr(box);var y=window.scrollY;drawSide(box,side);try{window.scrollTo(0,y)}catch(_){}},
 stat:function(el,side,k,i,d,val){var box=el.closest('.gcsim');if(!box||!box._s||!box._s[side])return;var u=box._s[side],x=u.x[k],E=eng();if(!x||!E)return;
  var a=isAuto(x)?((E.autoAdd(u)||[])[k]||[0,0,0,0]).slice():(x.add||[0,0,0,0]).map(function(v){return +v||0}),P=pts(x),oth=a.reduce(function(s,v,j){return j===i?s:s+v},0);
  var nv=d!=null?a[i]+d:Math.round(+val||0);a[i]=Math.max(0,Math.min(nv,P-oth));
  if(!a.some(function(v){return v})){x.add=[0,0,0,0];x.auto=1}else{x.add=a;x.auto=0}
  clr(box);var y=window.scrollY;drawSide(box,side);try{window.scrollTo(0,y)}catch(_){}},
 auto:function(el,side,k){var box=el.closest('.gcsim');if(!box||!box._s||!box._s[side])return;var x=box._s[side].x[k];if(!x)return;x.add=[0,0,0,0];x.auto=1;clr(box);var y=window.scrollY;drawSide(box,side);try{window.scrollTo(0,y)}catch(_){}},
 pick:function(sel){var box=sel.closest('.gcsim');if(!box)return;prep(box,function(){var s=sel.getAttribute('data-side');box._s[s]=sideFrom(sel.value);(box._ed=box._ed||{})[s]=null;drawSide(box,s);var r=box.querySelector('.gcs-res');if(r)r.innerHTML=''})},
 tac:function(sel,side,k,j){var box=sel.closest('.gcsim');if(!box||!box._s||!box._s[side])return;var t=box._s[side].t;while(t.length<=k)t.push([]);t[k][j]=sel.value;var r=box.querySelector('.gcs-res');if(r)r.innerHTML=''},
 run:function(btn){var box=btn.closest('.gcsim');if(!box)return;prep(box,function(){var E=eng(),r=box.querySelector('.gcs-res');
  if(!box._s.L||!box._s.R){r.innerHTML='<p class="cp-hint">왼쪽과 오른쪽 덱을 모두 골라 주세요.</p>';return}
  var up=Math.max(0,Math.min(200,+((box.querySelector('.gcs-up')||{}).value)||0));
  r.innerHTML=window.GCA?GCA.loading(E.runs):'<p class="cp-hint">'+E.runs+'번 싸우는 중이에요…</p>';
  setTimeout(function(){var o;try{o=E.run(box._s.L,box._s.R,up)}catch(err){r.innerHTML='<p class="cp-hint">계산 중 문제가 생겼어요: '+esc(err.message)+'</p>';return}
   var H=Object.keys(o.hero).map(function(k){return o.hero[k]}),mxd=Math.max.apply(null,H.map(function(h){return h.dealt}).concat([1]));
   var num=function(v,d,sf){return '<span class="gca-num" data-v="'+v+'" data-d="'+d+'" data-s="'+sf+'">'+(d?(+v).toFixed(d):fmt(v))+sf+'</span>'};
   var wl=pc(o.win/o.runs),wd=pc(o.draw/o.runs),wr=pc(o.loss/o.runs);
   r.innerHTML='<div class="gbreak"><div><b>왼쪽 승</b>'+num(wl,1,'%')+'</div><div><b>오른쪽 승</b>'+num(wr,1,'%')+'</div><div><b>무승부</b>'+num(wd,1,'%')+'</div><div><b>평균</b>'+num(o.turns,1,'턴')+'</div></div>'
    +'<div class="gca-win" role="img" aria-label="왼쪽 승 '+wl+'%, 무승부 '+wd+'%, 오른쪽 승 '+wr+'%"><i class="l" style="--w:'+wl+'%"></i><i class="d" style="--w:'+wd+'%"></i><i class="r" style="--w:'+wr+'%"></i></div><div class="gca-wl"><span>왼쪽</span><span>오른쪽</span></div>'
    +'<p class="cp-hint" style="margin-top:8px">'+o.runs+'번 싸운 결과예요. 남은 병력 평균 왼쪽 '+fmt(o.rem[0])+' · 오른쪽 '+fmt(o.rem[1])+'. 피해 공식은 실제 게임과 완전히 같지 않은 근사치라 승률은 참고용이에요.</p>'
    +'<div class="scroll"><table class="t gtab"><tr><th>쪽</th><th>장수</th><th>준 피해</th><th>받은 피해</th><th>회복</th><th>생존률</th></tr>'+H.map(function(h,i){return '<tr><td>'+(h.t?'오른쪽':'왼쪽')+'</td><td><b>'+esc(h.n)+'</b></td><td><div class="gca-dm'+(h.t?' r':'')+'" style="--gi:'+i+'"><b>'+fmt(h.dealt)+'</b><em><span style="--w:'+Math.round(h.dealt/mxd*100)+'%"></span></em></div></td><td>'+fmt(h.taken)+'</td><td>'+fmt(h.healed)+'</td><td>'+Math.round(h.surv*100)+'%</td></tr>'}).join('')+'</table></div>'
    +cfgView(box,o)+'<div class="gj-w" style="margin-top:14px">첫 전투 재생</div><p class="cp-hint">100번 중 첫 전투를 턴마다 그려 보여 줘요. 병기 공격은 붉은 화살, 책략은 보라 빛 구슬, 회복은 초록 숫자, 상태는 노란 이름표로 나와요.</p><div class="gca-rp"></div>'
    +'<details class="gca-log"><summary>첫 전투 기록 글로 보기</summary>'+logView(o.sample&&o.sample.log||[])+'</details>';
   if(window.GCA)GCA.result(r,o,box)},window.GCA&&!GCA.reduced?260:30)})}
};
/* 장이 카드에 그려질 때마다 시뮬레이션 상자의 덱을 채운다 */
/* 본문 06장 상자도 처음부터 채운다(예전에는 카드 안 상자만 채워서, 본문에서는 덱을 다시 고르기 전까지 장수 칸이 비어 있었다) */
function fill(){document.querySelectorAll('.gcsim').forEach(function(b){if(!b._s&&!b._wait){b._wait=1;prep(b,function(){b._wait=0})}})}
var cc=document.getElementById('chcard');
if(cc&&'MutationObserver' in window)new MutationObserver(function(){setTimeout(fill,0)}).observe(cc,{childList:true});
fill();
})();
