// 실전 전투기록(2027-01-01 받음, 노숙·육손·손권 궁병 기형진 vs 하후돈·조조·사마의 방패병 기형진) — 책략 방어와 진형 칸.
// 아군 공급 14(주는 피해 50% 감소)라서 기록 피해를 2배로 되돌려 비교한다. 받는 피해·주는 피해 누적값은 기록 괄호 안 수치.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
fs.readFileSync(0,'utf8');
const src=fs.readFileSync('reco_web.py','utf8');
const engine=src.slice(src.indexOf('const SIM='),src.indexOf('/* ===== 편성 저장'));
const ctx=vm.createContext({D:{season:3}});vm.runInContext(engine+';this.E={SIM,simDef,simFront};',ctx);const {SIM,simDef,simFront}=ctx.E;
// 진형 칸: 기형진은 1번 전열, 2·3번 후열(노숙·하후돈이 전열 받는 피해 6%), 안형진은 1번 후열, 2·3번 전열(12-30)
assert.deepEqual([...simFront('기형진')],[true,false,false]);assert.deepEqual([...simFront('안형진')],[false,true,true]);
// 책략 피해 = 계수 × (76+0.91×공격 지력) × KT × (1-목표 지력/1300) — 기록값(공급·받는 피해·주는 피해 되돌림)과 3% 안
const eng=(coef,ji,dji)=>coef*(SIM.A+SIM.B*ji)*SIM.KT*simDef(dji,SIM.DT);
const rec=(dm,taken,out)=>dm*2/(1+taken)/(1+out);
const cases=[
  ['손권 맹렬한 화염 → 하후돈',eng(.9,239.45,134.80),rec(93,-.5995,.22)],
  ['손권 맹렬한 화염 → 조조',eng(.9,239.45,302.77),rec(88,-.5645,.22)],
  ['손권 맹렬한 화염 → 사마의',eng(.9,239.45,345.67),rec(83,-.3585,-.18)],
  ['노숙 예측의 신 → 하후돈',eng(1.8,279.93,134.80),rec(187,-.6043,.10)],
  ['노숙 예측의 신 → 사마의',eng(1.8,279.93,359.67),rec(152,-.3662,-.30)]];
for(const [m,e,r] of cases)assert(Math.abs(e/r-1)<.03,`${m}: 엔진 ${e.toFixed(1)} / 기록 ${r.toFixed(1)}`);
console.log('ok 0101 책략 방어',cases.map(c=>(c[1]/c[2]).toFixed(3)).join(' '));
