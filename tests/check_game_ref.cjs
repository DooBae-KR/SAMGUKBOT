// 열전·금인장 병법이 시뮬레이션 엔진에 들어가는지 확인한다. 입력: {HD, SKD} (stdin)
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const input=JSON.parse(fs.readFileSync(0,'utf8'));
const src=fs.readFileSync('reco_web.py','utf8');
const engine=src.slice(src.indexOf('const SIM='),src.indexOf('/* ===== 편성 저장'));
const rd=n=>JSON.parse(fs.readFileSync(`game_data/${n}.json`,'utf8'));
const gref={yj:rd('yeoljeon').map(y=>({n:y.name,need:y.need,h:y.heroes,e:y.effect})),gbf:rd('byeongbeop').map(b=>({h:b.hero,n:b.name,b:b.base,e:b.effect}))};
const run=D=>{const ctx=vm.createContext({D});vm.runInContext(engine+';this.E={simBuild,simRun,simRefParse,GREF,SIM_REFV};',ctx);return ctx.E};
const E=run({gref}),E0=run({});
const HD=input.HD,SKD=input.SKD,opt={up:0,troops:10000};
const side=(names,bs={})=>names.map(n=>({n,sk:[],x:{bs:bs[n]||[]}}));
// 하북 정장(안량·문추·장합 중 2명): 무력 +20
const a=E.simBuild(side(['안량','문추','조조']),HD,SKD,opt,''),a0=E0.simBuild(side(['안량','문추','조조']),HD,SKD,opt,'');
assert.equal(Math.round(a[0].b.무력-a0[0].b.무력),20);assert.equal(Math.round(a[1].b.무력-a0[1].b.무력),20);assert.equal(a[2].b.무력,a0[2].b.무력);
assert(a.ref.some(r=>r.k==='열전'&&r.n==='하북 정장'));
// 한 명뿐이면 발동하지 않는다
const b=E.simBuild(side(['안량','조조','유비']),HD,SKD,opt,'');assert(!b.ref.some(r=>r.n==='하북 정장'));
// 천하삼분(3명 필요): 받는 피해 6% 감소
const c=E.simBuild(side(['조조','유비','손권']),HD,SKD,opt,''),c0=E0.simBuild(side(['조조','유비','손권']),HD,SKD,opt,'');
c.forEach((h,i)=>assert.equal(+(h.dr-c0[i].dr).toFixed(3),0.06));
// 금인장 병법: 장합 <임기응변> 무력 +15, 액티브 발동률 +3%
const d=E.simBuild(side(['장합','조조','유비'],{장합:['임기응변']}),HD,SKD,opt,''),d0=E0.simBuild(side(['장합','조조','유비'],{장합:['임기응변']}),HD,SKD,opt,'');
assert.equal(Math.round(d[0].b.무력-d0[0].b.무력),15);assert.equal(+d[0].fx.actR.toFixed(3),0.03);
// 조인 <수도>: 아군 전체가 받는 액티브 전법 피해 12% 감소
const e=E.simBuild(side(['조인','유비','손권'],{조인:['수도']}),HD,SKD,opt,'');e.forEach(h=>assert.equal(+h.fx.iact.toFixed(3),0.12));
// 조건부 효과는 계산하지 않는다
assert.equal(E.simRefParse('전투 시작 후 3턴동안 자신의 회심 확률이 15% 증가한다.',1).ok.length,0);
// 이미 손으로 넣어 둔 병법(철기령)은 두 번 더하지 않는다
const f=E.simBuild(side(['마초','유비','손권'],{마초:['철기령']}),HD,SKD,opt,''),f0=E0.simBuild(side(['마초','유비','손권'],{마초:['철기령']}),HD,SKD,opt,'');
assert.equal(f[0].fx.crit,f0[0].fx.crit);
// 데이터가 바뀌면 캐시 서명도 바뀐다 / 전투가 끝까지 돈다
assert.notEqual(E.SIM_REFV,E0.SIM_REFV);
const r=E.simRun(side(['안량','문추','장합']),side(['조조','유비','손권']),HD,SKD,{...opt,random:(()=>{let s=1;return()=>(s=s*16807%2147483647)/2147483647})()},20);
assert.equal(r.win+r.loss+r.draw,20);assert(r.ref[0].length>0);
console.log('ok',a.ref.map(x=>x.n).join(','),'|',r.win,r.loss,r.draw);
