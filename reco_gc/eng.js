/* 새 /추천 화면(reco_gc)이 숨은 iframe(/reco?ui=eng)으로 부르는 계산기.
   예전 추천 페이지(reco_web.TPL)의 시뮬레이션·추천 계산을 그대로 쓰고, 화면은 그리지 않는다. */
TAB='__eng';
window.ENG=(function(){
 /* 병종·특기·이펙트·병법 기본값은 전투 엔진의 simGear(덱 전수 분석·추천 계산과 같은 규칙)로 정한다 */
 var BASES=['창병','기병','방패병','궁병'];
 function deckCells(d,k){var I=(d&&d.info)||{},o={};['병종','병종 특화','장비 특성','장비 특기'].forEach(function(key){o[key]=(I[key]||[])[k]});return o}
 function gear(x,n,ti,tacs,eq,bf){var t=Object.assign({},ti||{});t['병법']=bf;var g=simGear(n,t,tacs,SHD,SSKD,eq,x.troop);
  x.troop=g.troop;x.tr=g.tr;x.sw=g.sw;x.ef=g.ef;x.bs=g.bs;x.src=g.src;return x}
 var NOTR=['간계','설한','묘책','의지','신궁','침착','근학'],NOEF=['파로'];
 var BFHAS=SIM_BFHAS;
 function bfCommon(){return simBfCommon()}
 function bfGold(n){return simBfGold(n)}
 function bfFix(n,raw){return simBfFix(n,raw)}
 function bfState(b,n){if(!b)return '';if(SBF[b]||BFHAS.indexOf(b)>=0)return 'on';var d=simBfDesc(b,n);return /일부 반영/.test(d)?'part':/시뮬 반영/.test(d)?'on':'off'}
 return {
  deck:function(name){var u=simFrom('t:'+name);if(!u)return null;var d=D.rank.decks.find(function(x){return x.name===name});
   u.x=u.x.map(function(x,k){return gear(x,u.h[k],deckCells(d,k),u.t[k],null,(d.cards[k]||{}).bf)});return u},
  unit:function(u){return {f:normForm(u.form),h:u.heroes.map(function(x){return x.n||''}),t:u.heroes.map(function(x){return (x.tac||[]).slice(0,2).map(function(t){return t.n})}),
   x:u.heroes.map(function(x){return gear(mineX(x.n||'',{add:x.add,stone:x.tr,bf:(x.ti||{})['병법']||[]}),x.n||'',x.ti,(x.tac||[]).map(function(t){return t.n}),x.eq,(x.ti||{})['병법'])})}},
  run:function(L,R,up){var mk=function(u){return u.h.map(function(n,k){return n?{n:n,sk:(u.t[k]||[]).filter(Boolean),x:u.x[k]}:null}).filter(Boolean)};
   return simRun(mk(L),mk(R),SHD,SSKD,{up:up||0,troops:10000,f0:L.f,f1:R.f},SIMRUNS)},
  runs:SIMRUNS,
  meta:{season:SIM_SEASON,bases:BASES,sub:SIM_TSUB,trBase:TRBASE,trSub:TRSUB,base:SIM_BASE,exc:SIM_EXC,exh:SIM_EXH,bsd:BSD,exd:EXD,eff:SIM_EFF,efd:EFD,noTr:NOTR,noEf:NOEF,win:SIM_WIN,bonus:SIM_BONUS,tm:SIM.TM},
  heroTroop:function(n){return (SHD[n]||{}).troop||''},
  forms:function(){return Object.keys(D.forms||{})},
  base:function(n){var st=((SHD[n]||{}).st||[]).slice(0,4).map(function(v){return parseFloat(v)||0});while(st.length<4)st.push(0);return st},
  /* 티어덱 배분 문구(x.plan)대로 자동으로 나눈 투자값: 장수 자리마다 [무력,지력,통솔,선공] */
  autoAdd:function(u){var ix=[],hs=[];u.h.forEach(function(n,k){if(n&&SHD[n]){ix.push(k);var x=u.x[k]||{};hs.push({n:n,x:{plan:x.plan||'',stone:x.stone||0,add:[0,0,0,0],auto:1}})}});
   var A=simAutoAdd(hs,SHD),o=[null,null,null];ix.forEach(function(k,i){o[k]=A[i]||[0,0,0,0]});return o},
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
 /* 화면에 보일 전법 수는 덱 전체 칸 기준(가진 장수 칸만 세면 장수 0명일 때 '전법 0/0'이 됐다) */
 var os=ownS(),at=0,ah=0;(d.slots||[]).forEach(function(_,k){((d.tc||[])[k]||[]).slice(0,2).forEach(function(c){var nm=cellNames(c);if(!nm.length)return;at++;if(nm.some(function(x){return os.has(x)}))ah++})});
 return {full:s.full,hh:s.hh,th:s.th,ht:s.ht,tt:s.tt,at:at,ah:ah,mh:s.mh||[],mt:s.mt||[]}};
/* 03장에서 보유를 바꾸면 새 화면이 알려 준다. 티어덱 '내 상황'을 다시 세는 데 쓴다 */
ENG.setOwn=function(h,s){D.own.h=(h||[]).slice();D.own.s=(s||[]).slice();try{OWNS=null}catch(e){}};
