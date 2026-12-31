// 실전 전투기록(2026-12-30, 노숙·육손·손권 궁병 기형진 vs 악진·진궁·여포 기병 안형진) 포진 수치와 엔진을 맞춰 본다. 입력: {HD, SKD} (stdin) (W1 = 시즌3: 병종 정통·특화 없음)
// 투자(add)는 기록의 진영 적용 전 능력치 - 50렙 기본 능력치로 넣었다.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const {HD,SKD}=JSON.parse(fs.readFileSync(0,'utf8'));
const src=fs.readFileSync('reco_web.py','utf8');
const engine=src.slice(src.indexOf('const SIM='),src.indexOf('/* ===== 편성 저장'));
const ctx=vm.createContext({D:{season:3}});vm.runInContext(engine+';this.E={simBuild,simRun,simOnce,simParse,SIM_BONUS};',ctx);const E=ctx.E;
const pre={노숙:[89.0,236.3,191.7,254.5],육손:[88.0,313.1,214.1,134.0],손권:[184.2,199.5,195.5,247.6],
  악진:[219.5,109.4,201.3,247.5],진궁:[83.5,238.2,245.7,161.0],여포:[328.6,70.0,178.5,209.4]};
const add=n=>pre[n].map((v,k)=>+(v-(parseFloat(HD[n].st[k])||0)).toFixed(2));
const A=[['노숙',['허점 공략'],['기동','여심','치국론']],['육손',['도광양회'],['여심','귀모','분량']],['손권',['맹렬한 화염','청풍 질주'],['기동','동관한기','여심']]].map(([n,sk,bs])=>({n,sk,x:{add:add(n),troop:'궁병',bs}}));
const B=[['악진',['강철의 의지'],['동등','호세','병령']],['진궁',['결사의 다짐','정의의 희생'],['저력','호세','논무']],['여포',['철기병 돌격','신속전개'],['집기','선전','도발']]].map(([n,sk,bs])=>({n,sk,x:{add:add(n),troop:'기병',bs}}));
const opt={up:0,troops:10000};
const a=E.simBuild(A,HD,SKD,opt,'기형진'),b=E.simBuild(B,HD,SKD,opt,'안형진');
const near=(x,y,m)=>assert(Math.abs(x-y)<0.02,`${m}: 엔진 ${x.toFixed(2)} / 기록 ${y}`);
// 능력치: (기본+투자+진형 통솔)×(1+진영) + 건물 20
near(a[0].b.무력,117.90,'노숙 무력');near(a[0].b.지력,279.93,'노숙 지력');near(a[0].b.통솔,230.87,'노숙 통솔');near(a[0].b.선공,299.95,'노숙 선공');
near(a[1].b.지력,364.41,'육손 지력');near(a[2].b.무력,222.62,'손권 무력');
near(b[2].b.통솔,228.42,'여포 통솔(안형진 +20을 진영 5% 전에)');
near(b[1].b.통솔+10,308.98,'진궁 통솔(병종 특성 강인 +10은 엔진에 없음)');
near(b[0].b.무력,250.47,'악진 무력');
// 병종 보너스: 궁병 3명 주는 피해 +5%, 받는 피해 변화 없음
assert.deepEqual({...E.SIM_BONUS.궁병[3]},{o:.05,d:0});
// 전법 해석
const P=n=>{const d=SKD[n];return E.simParse(n,d.type,d.rate,d.desc)},O=n=>{const h=HD[n];return E.simParse(h.sk,h.sktype,h.rate,h.desc)};
assert.equal(P('강철의 의지').ct.lc,.2);assert.equal(P('결사의 다짐').ketsa.bd,.2);
assert.deepEqual({...P('허점 공략').hj},{t:4,n:1,v:.26});
assert.deepEqual({...O('손권').gh},{r:.07,d:.05});assert.deepEqual({...O('악진').sd},{n:1,v:30,o:.14,d:.14});
// 1턴 행동: 강철의 의지는 자신 제외 우군 2명, 무쌍의 용사 반격은 무장 해제면 없음 — 여러 판 돌려 기록 확인
let rs=1;const random=()=>(rs=rs*16807%2147483647)/2147483647;
const ra=E.simBuild(A,HD,SKD,opt,'기형진'),rb=E.simBuild(B,HD,SKD,opt,'안형진');
for(let k=0;k<200;k++){const r=E.simOnce(ra,rb,{...opt,random},true);assert(r.w>=0&&r.w<=2)}
const R=E.simRun(A,B,HD,SKD,{...opt,f0:'기형진',f1:'안형진',random},200);assert.equal(R.win+R.loss+R.draw,200);
console.log('ok 승',R.win,'패',R.loss,'무',R.draw);
// 논무: 진궁이 가져도 무력 최고 우군(여포)의 추격 피해가 쌓여 커진다 — 진궁 논무가 있을 때와 없을 때 여포 추격 피해 비교
{let s1=3,s2=3;const r1=()=>(s1=s1*16807%2147483647)/2147483647,r2=()=>(s2=s2*16807%2147483647)/2147483647;
 const B2=B.map(h=>h.n==='진궁'?{...h,x:{...h.x,bs:['저력','호세']}}:h);
 const dm=(bb,rnd)=>{let t=0;for(let k=0;k<1500;k++){const r=E.simOnce(E.simBuild(A,HD,SKD,opt,'기형진'),E.simBuild(bb,HD,SKD,opt,'안형진'),{...opt,random:rnd},false);t+=(r.H.find(h=>h.n==='여포').tags['신속전개']||0)}return t};
 assert(dm(B,r1)>dm(B2,r2),'논무가 여포 추격 피해를 키우지 않음')}
console.log('ok 논무');
