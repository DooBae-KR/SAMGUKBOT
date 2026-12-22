/* 새 /추천 화면(reco_gc)이 숨은 iframe(/reco?ui=eng)으로 부르는 계산기.
   예전 추천 페이지(reco_web.TPL)의 시뮬레이션·추천 계산을 그대로 쓰고, 화면은 그리지 않는다. */
TAB='__eng';
window.ENG=(function(){
 /* 티어덱 정보·추천 장비 문구에서 병종·병종 특화·특기·이펙트 기본값을 뽑는다 */
 var BASES=['창병','기병','방패병','궁병'];
 function cell(v){return (Array.isArray(v)?v.join(' '):(v||'')).trim()}
 function troopOf(t){t=cell(t);if(!t)return '';var sub=Object.keys(SIM_TSUB).find(function(k){return t.indexOf(k)>=0});if(sub)return sub;
  var m=t.match(/(창병|기병|방패병|궁병)\s*(?:으로|로)\s*전환/);if(m)return m[1];return BASES.find(function(b){return t.indexOf(b)>=0})||''}
 function toks(t){return cell(t).split(/\s+/).map(function(g){return g.split('/')[0].trim()}).filter(Boolean)}
 function okTr(tr,n){return !SIM_EXH[tr]||SIM_EXH[tr]===n}
 function eqFrom(x,n,cells,eq){var tr='',ef=[];cells.forEach(function(c){toks(c).forEach(function(w){
   if(!tr&&(SIM_BASE.indexOf(w)>=0||(SIM_EXC.indexOf(w)>=0&&okTr(w,n))))tr=w;else if(SIM_EFF.indexOf(w)>=0&&ef.length<2&&ef.indexOf(w)<0)ef.push(w)})});
  var src='티어덱';
  if(!tr&&!ef.length&&eq){tr=eq.trait&&okTr(eq.trait,n)?eq.trait:'';ef=(eq.effects||[]).filter(function(e){return SIM_EFF.indexOf(e)>=0}).slice(0,2);src='추천 장비'}
  x.tr=tr;x.sw=SIM_EXC.indexOf(tr)>=0;x.ef=ef.length?ef:[''];x.src=x.src||{};x.src.eq=(tr||ef.length)?src:''}
 function infoX(x,n,ti,eq){ti=ti||{};x.src={};
  var t=troopOf(ti['병종 특화'])||troopOf(ti['병종']);if(t){var base=SIM_TSUB[t]||t,cur=x.troop||'';x.troop=(SIM_TSUB[t]?t:(SIM_TSUB[cur]===base?cur:base));x.src.troop='티어덱'}else if(x.troop)x.src.troop='장수 기본';
  eqFrom(x,n,[ti['장비 특성'],ti['장비 특기']],eq);return x}
 function deckCells(d,k){var I=(d&&d.info)||{},o={};['병종','병종 특화','장비 특성','장비 특기'].forEach(function(key){o[key]=(I[key]||[])[k]});return o}
 var NOTR=['간계','설한','묘책','의지','신궁','침착','근학'],NOEF=['파로'];
 var BFHAS=['겁지','구전','근선','금고','기임','논무','돌투','동관한기','병령','병정','비전','선위','선전','선지','승민','역전','연지','임시','적모','적용','절봉','정시','질전','질투','탈계','피용','호세','기동','귀모','여심','피험','수세','수토','기예','합전','모전','연사','철기령','복한','치국론','대략','동등','도발','원도','작전','승전','상련','신용','한녀전','풍속통의','맹덕신서'];
 /* equipment.py recommend()와 같은 규칙: 장수 성향 + 쓰는 전법 종류 → 특기 1 + 이펙트 2 */
 function eqRec(n,tacs){var h=D.all.h.find(function(z){return z.n===n})||{},s=h.style||'',r=s.indexOf('병기')>=0?'병기딜러':s.indexOf('책략')>=0?'책략딜러':(s.indexOf('문무')>=0&&s.indexOf('보조')<0)?'병기딜러':s.indexOf('방어')>=0?'탱커':'서포터';
  var ty=(tacs||[]).map(function(t){return ((SSKD[t]||{}).type)||''}),act=ty.some(function(x){return x.indexOf('액티브')>=0}),pur=ty.some(function(x){return x.indexOf('추격')>=0});
  if(r==='병기딜러')return {trait:'무외',effects:['연마',act?'결단':pur?'궁지':'단홍']};if(r==='책략딜러')return {trait:'지혜',effects:['영광',act?'결단':pur?'궁지':'극기']};
  if(r==='탱커')return {trait:'선방',effects:['철벽','진정']};return {trait:'지원',effects:['유합','극기']}}
 /* 병법 칸: 장수에 매핑된 금병법(두배님 시트) + 공통 병법만 쓴다 */
 var CBX=['기임','호세','병령','구전','돌투','질전','질투','탈계','승전'];
 function bfCommon(){return Object.keys(SBF).concat(CBX.filter(function(b){return !SBF[b]}))}
 function bfGold(n){return (GREF.gbf||[]).filter(function(g){return n&&simNk(g.h)===simNk(n)})}
 function near(a,b){if(a.length!==b.length)return false;var d=0;for(var i=0;i<a.length;i++)if(a[i]!==b[i])d++;return d===1}
 function bfMatch(t,n){if(!t)return '';var C=bfCommon();if(C.indexOf(t)>=0)return t;
  var G=bfGold(n),g=G.find(function(z){return z.n===t})||G.find(function(z){return z.b===t&&G.filter(function(y){return y.b===t}).length===1})||G.find(function(z){return (z.part&&z.part===t)||z.n.indexOf('('+t+')')>=0})
   ||G.find(function(z){return t.length>=2&&z.n.indexOf(t)===0})||G.find(function(z){return t.length>=3&&near(z.n,t)});return g?g.n:''}
 function bfFix(n,raw){var cells=Array.isArray(raw)?raw:(raw?[raw]:[]),out=[],drop=[],swap=[];
  cells.forEach(function(c){var toks=String(c||'').split(/[\/,\s]+/).map(function(t){return t.replace(/^금[·・.]/,'').replace(/\(.*?\)$/,'').trim()}).filter(Boolean),pick='';
   toks.forEach(function(t){var m=bfMatch(t,n);if(m&&!pick&&out.indexOf(m)<0){pick=m;if(m!==t)swap.push(t+'→'+m)}else if(!m&&t!=='금')drop.push(t)});
   if(pick)out.push(pick)});
  return {bs:out.concat(['','','']).slice(0,3),drop:drop.filter(function(t,i){return drop.indexOf(t)===i}),swap:swap}}
 function bfApply(x,n,raw){var f=bfFix(n,raw);x.bs=f.bs;x.src=x.src||{};x.src.bfDrop=f.drop;x.src.bfSwap=f.swap;return x}
 function bfState(b,n){if(!b)return '';if(SBF[b]||BFHAS.indexOf(b)>=0)return 'on';var d=simBfDesc(b,n);return /일부 반영/.test(d)?'part':/시뮬 반영/.test(d)?'on':'off'}
 return {
  deck:function(name){var u=simFrom('t:'+name);if(!u)return null;var d=D.rank.decks.find(function(x){return x.name===name});
   u.x=u.x.map(function(x,k){return bfApply(infoX(x,u.h[k],deckCells(d,k),eqRec(u.h[k],u.t[k])),u.h[k],(d.cards[k]||{}).bf)});return u},
  unit:function(u){return {f:normForm(u.form),h:u.heroes.map(function(x){return x.n||''}),t:u.heroes.map(function(x){return (x.tac||[]).slice(0,2).map(function(t){return t.n})}),
   x:u.heroes.map(function(x){return bfApply(infoX(mineX(x.n||'',{add:x.add,stone:x.tr,bf:(x.ti||{})['병법']||[]}),x.n||'',x.ti,x.eq),x.n||'',(x.ti||{})['병법'])})}},
  run:function(L,R,up){var mk=function(u){return u.h.map(function(n,k){return n?{n:n,sk:(u.t[k]||[]).filter(Boolean),x:u.x[k]}:null}).filter(Boolean)};
   return simRun(mk(L),mk(R),SHD,SSKD,{up:up||0,troops:10000,f0:L.f,f1:R.f},SIMRUNS)},
  runs:SIMRUNS,
  meta:{bases:BASES,sub:SIM_TSUB,trBase:TRBASE,trSub:TRSUB,base:SIM_BASE,exc:SIM_EXC,exh:SIM_EXH,bsd:BSD,exd:EXD,eff:SIM_EFF,efd:EFD,noTr:NOTR,noEf:NOEF,win:SIM_WIN,bonus:SIM_BONUS,tm:SIM.TM},
  heroTroop:function(n){return (SHD[n]||{}).troop||''},
  bfOpts:function(n){return {gold:bfGold(n).map(function(g){return g.n}),common:bfCommon()}},
  bfFix:bfFix,
  bfDesc:function(b,n){return simBfDesc(b,n)},
  bfState:bfState
 }})();

/* 내 추천(PvP·개척) 불러오기: 예전 페이지의 loadRecommendation 그대로(PvP는 티어덱 상대 승률로 순위). cb(상태)를 진행 중에도 부른다 */
ENG.recommend=function(mode,cb){var st=RECOMMEND[mode];cb=cb||function(){};
 var tick=setInterval(function(){cb(RECOMMEND[mode])},400);
 var done=function(){clearInterval(tick);cb(RECOMMEND[mode])};
 if(st.status==='ready'||st.status==='error'){done();return}
 Promise.resolve(loadRecommendation(mode,st.status==='error')).then(done,done)};
/* 티어덱 '내 상황': 가진 장수·전법으로 이 덱을 얼마나 채우는지 */
ENG.deckStat=function(name){var d=(D.rank.decks||[]).find(function(x){return x.name===name});if(!d)return null;var s=deckStat(d);
 return {full:s.full,hh:s.hh,th:s.th,ht:s.ht,tt:s.tt,mh:s.mh||[],mt:s.mt||[]}};
