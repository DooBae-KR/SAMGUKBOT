// 발동 시점(트리거)으로 넣은 전법이 실제로 발동하는지 확인(두배님 01-01: 지휘=턴 시작, 패시브=장수 턴 처음·조건, 액티브=발동 시). 입력: {HD, SKD} (stdin)
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const {HD,SKD}=JSON.parse(fs.readFileSync(0,'utf8'));
const src=fs.readFileSync('reco_web.py','utf8');
const engine=src.slice(src.indexOf('const SIM='),src.indexOf('/* ===== 편성 저장'));
const ctx=vm.createContext({D:{season:3}});vm.runInContext(engine+';this.E={simBuild,simOnce,SIM_COND};',ctx);const E=ctx.E;
const opt={up:0,troops:10000},x={auto:0};
const mk=a=>a.map(([n,sk])=>({n,sk,x}));
const games=[
  [mk([['조운',['병력 강화','위기의 결전']],['제갈량',['패잔병 척결','지략운용']],['사마의',['충신의 기재','끝없는 대응']]]),
   mk([['마초',['적시의 행동','천군돌파']],['황월영',['지혜의 바람','평화의 기운']],['원소',['심연의 잠룡','음양 조화']]])],
  [mk([['유비',['신의 가호','고요한 제압']],['관우',['전쟁 종식','적군 굴복']],['장비',['전략 계획','유현정책']]]),
   mk([['손권',['적재적소','공성계']],['주유',['신체개조','준비 완료']],['육손',['맹렬한 화염','청풍 질주']]])]];
let rs=11;const random=()=>(rs=rs*16807%2147483647)/2147483647;
const seen={},heal={};
for(const [A,B] of games)for(let k=0;k<150;k++){
  const r=E.simOnce(E.simBuild(A,HD,SKD,opt,'일자진'),E.simBuild(B,HD,SKD,opt,'일자진'),{...opt,random},true);
  r.log.forEach(e=>{if(e.k==='hit')seen[e.tag]=(seen[e.tag]||0)+1;if(e.k==='heal')heal[e.tag]=(heal[e.tag]||0)+1;
    if(e.k==='hit'&&e.a==='원소'&&e.tag==='일반 공격'&&e.t<=3)assert.fail('심연의 잠룡: 1~3턴에 일반 공격함')})}
for(const t of ['일반 공격(반격)','심연의 잠룡','천군돌파','적시의 행동','끝없는 대응'])assert(seen[t]>0,t+' 피해가 한 번도 안 나옴');
for(const t of ['지혜의 바람','평화의 기운','음양 조화','신체개조'])assert(heal[t]>0,t+' 회복이 한 번도 안 나옴');
const need=['신의 가호','고요한 제압','평화의 기운','전쟁 종식','충신의 기재','적군 굴복','전략 계획','유현정책','지혜의 바람','적재적소','지략운용','공성계','병력 강화','신체개조','패잔병 척결','준비 완료','심연의 잠룡','음양 조화','천군돌파','적시의 행동','끝없는 대응'];
need.forEach(n=>assert(E.SIM_COND['전법:'+n],n+' 트리거 없음'));
/* 재해 이용(전투기록 01-02): 폭풍인 아군에게는 침묵 없음, 화공인 적군은 40% 혼란(자신 외 전체에서 랜덤 일반 공격), 고육지계는 맞은 적에게 화공 */
const A2=mk([['대교',['재해 이용','수중전']],['황개',[]],['황월영',['광풍의 분노']]]),B2=mk([['주유',[]],['주태',[]],['손권',[]]]);
let silA=0,conf=0,fire=0,zh=0;
for(let k=0;k<200;k++){const r=E.simOnce(E.simBuild(A2,HD,SKD,opt,'일자진'),E.simBuild(B2,HD,SKD,opt,'일자진'),{...opt,random},true);
  const tA=new Set(A2.map(h=>h.n));
  r.log.forEach(e=>{if(e.k==='st'&&e.tag==='침묵'&&tA.has(e.d))silA++;if(e.k==='st'&&e.tag==='혼란')conf+=tA.has(e.d)?1000:1;if(e.k==='hit'&&e.tag==='재해 이용')zh++;
    if(e.k==='hit'&&/^일반 공격/.test(e.tag)&&!tA.has(e.a)&&!tA.has(e.d))fire++})}
assert(zh>0,'재해 이용 피해가 안 나옴');assert.equal(silA,0,'재해 이용이 아군(폭풍)에게 침묵을 줌');assert(conf>0&&conf<1000,'혼란이 안 나오거나 아군에게 걸림');
console.log('ok 트리거',need.length,'혼란',conf,'반격',seen['일반 공격(반격)']);
