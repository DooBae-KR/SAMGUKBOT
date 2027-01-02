// 실전 전투기록(2027-01-01 받음, 노숙·육손·손권 궁병 기형진 vs 하후돈·조조·사마의 방패병 기형진) — 책략 방어와 진형 칸.
// 아군 공급 14(주는 피해 50% 감소)라서 기록 피해를 2배로 되돌려 비교한다. 받는 피해·주는 피해 누적값은 기록 괄호 안 수치.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const {HD}=JSON.parse(fs.readFileSync(0,'utf8'));
const src=fs.readFileSync('reco_web.py','utf8');
const engine=src.slice(src.indexOf('const SIM='),src.indexOf('/* ===== 편성 저장'));
const ctx=vm.createContext({D:{season:3}});vm.runInContext(engine+';this.E={SIM,simDef,simDefB,simFront,simParse};',ctx);const {SIM,simDef,simDefB,simFront,simParse}=ctx.E;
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
// 두 번째 기록(감부인·조운·초선 창병 추형진 vs 마초·주태·원소 궁병 안형진): 추형진은 1번 후열·2번 전열·3번 후열, 안형진 1번 후열
assert.deepEqual([...simFront('추형진')],[false,true,false]);
// 병기 방어: 같은 용담 한 번에 맞은 두 목표의 피해 비 = 받는 피해 비 × 통솔 방어 비 (10% 안)
const yd=(a,b,ra,rb,ta,tb)=>(a/b)/((1+ra)/(1+rb))/(simDefB(ta)/simDefB(tb));
const bcases=[['용담 주태(통솔 479)/원소(286)',yd(83,160,-.4092,-.05-.212,479.13,286.18)],['용담 주태 /원소 다음 번',yd(73,140,-.4092,-.05-.212,479.13,286.18)],
  ['용담 주태/마초(219)',yd(98,297,-.4092,-.05,479.13,219.10)],
  ['통솔 무시 60%(척살 1333) ÷ 일반 공격(295, 회심 1.65·방어 73%)',(1333/.6)/(295/1.65/.27)/(SIM.PM/simDefB(259.41))]];
// 같은 기록 2턴(이어서 받은 전보): 용담 한 번에 맞은 두 목표, 조운 병력 차이까지 되돌림. 주태 받는 피해 -36.72%, 원소 -6.14%·결사 -21.2%, 마초 -5%
const hp=(a,b)=>Math.pow(a/b,SIM.TP);
bcases.push(['2턴 용담 1번 주태/원소',yd(112,198,-.3672,-.0614-.212,479.13,286.18)/hp(5602,5530)],
  ['2턴 용담 2번 주태/마초',yd(105,309,-.3672,-.05,479.13,219.10)/hp(6313,6202)],
  ['2턴 용담 3번 주태/마초',yd(93,266,-.3672,-.05,479.13,219.10)/hp(6351,6385)],
  ['2턴 용담 4번 원소/마초',yd(143,232,-.0614-.212,-.05,286.18,219.10)/hp(6481,6533)],
  ['2턴 용담 5번 주태/원소',yd(66,123,-.3672,-.0614-.212,479.13,286.18)/hp(6617,6641)],
  ['2턴 마초 척살(방어 75%) ÷ 일반 공격(방어 76%, 회심 1.65) → 초선',(182/.25/.6)/(140/.24/1.65)/(SIM.PM/simDefB(270.32))]);
for(const [m,r] of bcases)assert(Math.abs(r-1)<.12,`${m}: 기록/엔진 ${r.toFixed(3)}`);
console.log('ok 0101 병기 방어',bcases.map(c=>c[1].toFixed(3)).join(' '));
// 칠진칠출(게임 설명): 회심이 아니라 피신 35%, 용담 90%에서 매번 10%p씩 줄어 턴마다 7번
{const h=HD['조운'],o=simParse(h.sk,h.sktype,h.rate,h.desc);assert.equal(o.dodSelf,.35);assert.equal(o.crit,0);assert.deepEqual({...o.yd},{n:2,c:.9,dec:.1,max:7})}
console.log('ok 0101 책략 방어',cases.map(c=>(c[1]/c[2]).toFixed(3)).join(' '));
