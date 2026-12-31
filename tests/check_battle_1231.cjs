// 실전 전투기록(2026-12-31, 마초·원소·주태 기병 안형진 vs 주유·황개·주태 방패병 안형진) 1턴과 엔진을 맞춰 본다. 입력: {HD, SKD} (stdin)
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const {HD,SKD}=JSON.parse(fs.readFileSync(0,'utf8'));
const src=fs.readFileSync('reco_web.py','utf8');
const engine=src.slice(src.indexOf('const SIM='),src.indexOf('/* ===== 편성 저장'));
const ctx=vm.createContext({D:{season:3}});vm.runInContext(engine+';this.E={simBuild,simOnce,simParse,SIM};',ctx);const E=ctx.E;
const P=n=>{const d=SKD[n];return E.simParse(n,d.type,d.rate,d.desc)},O=n=>{const h=HD[n];return E.simParse(h.sk,h.sktype,h.rate,h.desc)};
// 전법 해석: 요새 함락 회심 +20%(화살표 없는 문장), 찬란한 위명 발동 시 2턴 회유 +30%, 기병 돌격 추격은 회심 불가·디버프 목표면 턴마다 5번
assert.equal(P('요새 함락').crit,.2);
assert.deepEqual({...P('찬란한 위명').lcSelf},{t:2,v:.3});
assert.deepEqual({...O('마초').cc},{cap:5,nocr:true});
assert.equal(P('파죽지세').crit,0,'파죽지세 2턴 회심은 상시 회심이 아님');
// 진영: 촉·군·오 혼성은 진영 효과 없음, 오 3명은 10%
const opt={up:0,troops:10000},x={auto:0};
const A=[['마초',['찬란한 위명','요새 함락']],['원소',['세금 과징수','신의 가호']],['주태',['난공불락','허점 공략']]].map(([n,sk])=>({n,sk,x}));
const B=[['주유',['충신의 기재']],['황개',['신의 가호']],['주태',['허점 공략']]].map(([n,sk])=>({n,sk,x}));
const a=E.simBuild(A,HD,SKD,opt,'안형진'),b=E.simBuild(B,HD,SKD,opt,'안형진');
const st=(n,k)=>parseFloat(HD[n].st[k]);
assert(Math.abs(a[0].b.무력-(st('마초',0)+20))<1e-6,'마초·원소·주태에 진영 효과가 붙음');
assert(Math.abs(b[0].b.지력-(st('주유',1)*1.1+20))<1e-6,'오 3명 진영 10%');
// 1턴: 기병 돌격 추격은 회심 1번에 1번, 디버프 없는 목표엔 턴마다 1번, 추격 자체는 회심 없음
let rs=7;const random=()=>(rs=rs*16807%2147483647)/2147483647;
let seen=0,lc=0;
for(let k=0;k<300;k++){const r=E.simOnce(E.simBuild(A,HD,SKD,opt,'안형진'),E.simBuild(B,HD,SKD,opt,'안형진'),{...opt,random},true);
  const per={};r.log.forEach(e=>{if(e.k==='hit'&&e.a==='마초'&&e.at===0&&e.tag==='기병 돌격(추격)'){const q=e.r+'-'+e.t;per[q]=(per[q]||0)+1;assert.equal(e.cr,'','기병 돌격 추격이 회심을 냄');seen++}
    if(e.k==='heal'&&e.a==='마초'&&e.tag==='회유')lc++});
  Object.values(per).forEach(v=>assert(v<=5,'기병 돌격 추격이 한 턴에 5번 넘음'));
  const t1=r.log.filter(e=>e.k==='hit'&&e.a==='마초'&&e.at===0&&e.r===1&&e.t===1&&e.tag==='기병 돌격(추격)').length;assert(t1<=1,'1턴(디버프 없음)에 추격이 2번 이상: '+t1)}
assert(seen>0,'기병 돌격 추격이 한 번도 안 나옴');assert(lc>0,'찬란한 위명 회유가 한 번도 안 나옴');
console.log('ok 1231 추격',seen);
