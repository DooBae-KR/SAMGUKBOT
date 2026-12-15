const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const input=JSON.parse(fs.readFileSync(0,'utf8'));
const source=fs.readFileSync('reco_web.py','utf8');
const engine=source.slice(source.indexOf('const SIM='),source.indexOf('/* ===== 편성 저장'));
const ranker=source.slice(source.indexOf('// ---- 티어덱 상대 모의 승률 저장소'),source.indexOf('async function loadRecommendation'));
const ctx=vm.createContext({D:input.D,SHD:input.HD,SSKD:input.SKD,setTimeout,clearTimeout,SIM:{},
  fetch:()=>Promise.resolve({json:()=>({ok:true})}),esc:s=>String(s)});
ctx.D.forms=Object.fromEntries(['기형진','안형진','일자진','방원진','추형진','구행진','어린진','봉시진','학익진'].map(n=>[n,{}]));
const helpers=source.split('\n').filter(line=>line.startsWith('const tierNum=')||line.startsWith('const normForm=')).join('\n');
vm.runInContext(helpers+'\n'+engine+'\n'+ranker,ctx);
(async()=>{
  const candidates=input.candidates;
  let progress=0;
  const result=await ctx.rankRecommendations(candidates,()=>progress++);
  assert.equal(progress,candidates.length);
  assert(result.length>0&&result.length<=5);
  const heroes=result.flatMap(u=>u.heroes.map(h=>h.n));
  const skills=result.flatMap(u=>u.heroes.flatMap(h=>h.tac.map(t=>t.n.replace(/[\s·\-]/g,''))));
  assert.equal(new Set(heroes).size,heroes.length);
  assert.equal(new Set(skills).size,skills.length);
  const nopp=ctx.recoOpponents().length;
  assert(nopp>0&&nopp<=8,'default opponents: top valid tier decks, at most 8');
  for(const [i,u] of result.entries()){
    assert.equal(u.simulation.runs,nopp*100);
    assert.equal(u.simulation.matches.length,nopp);
    assert(u.simulation.matches.every(m=>m.win+m.loss+m.draw===100));
    if(i)assert(result[i-1].simulation.rate>=u.simulation.rate);
  }
  const one=await ctx.rankRecommendations(candidates.slice(0,1));
  const again=await ctx.rankRecommendations(candidates.slice(0,1));
  assert.equal(JSON.stringify(one),JSON.stringify(again),'seeded results should be reproducible');
  const invalid=structuredClone(candidates[0]);invalid.heroes[0].n='missing';
  await assert.rejects(()=>ctx.rankRecommendations([invalid]),/데이터/);
  assert.equal((await ctx.rankRecommendations([])).length,0);
  // 내가 고른 상대 티어덱(D.opp): 티어덱 그대로 + 고친 티어덱 + 직접 만든 덱, 계산할 수 없는 덱은 빠진다
  const same=(a,b,m)=>assert.equal(JSON.stringify(a),JSON.stringify(b),m);
  const def=ctx.oppList();
  const [d0,d1,d2]=def;
  ctx.D.opp={decks:[{base:d0.base},{base:d1.base,name:d1.base,f:'',h:[...d1.h],t:[[],[],[]]},{base:'',name:'내 덱 1',f:d2.f,h:[...d2.h],t:d2.t.map(a=>[...a])},{base:'',name:'빈 덱',f:'',h:['','',''],t:[[],[],[]]},{base:'없어진 티어덱'}]};
  const opp=ctx.recoOpponents();
  same(opp.map(o=>o.name),[d0.base,d1.base,'내 덱 1']);
  same(opp.map(o=>o.edited),[false,true,false]);
  assert.equal(opp[1].team.every(h=>h.sk.length===0),true,'edited deck keeps its own (empty) tactics');
  assert.equal(ctx.oppProblem(ctx.oppFull(ctx.D.opp.decks[3])),'장수 3명을 모두 골라 주세요');
  const mine=await ctx.rankRecommendations(candidates.slice(0,1));
  same(mine[0].simulation.matches.map(m=>m.name),[d0.base,d1.base,'내 덱 1']);
  assert.equal(mine[0].simulation.runs,300);
  assert.notEqual(JSON.stringify(mine[0].simulation),JSON.stringify(one[0].simulation),'custom opponents must not reuse the default cache');
  ctx.D.opp={decks:[{base:'',name:'빈 덱',f:'',h:['','',''],t:[[],[],[]]}]};
  await assert.rejects(()=>ctx.rankRecommendations(candidates.slice(0,1)),/상대 덱/);
  ctx.D.opp=null;
  same(ctx.oppList().map(o=>o.base),def.map(o=>o.base),'reset returns to the default list');
  assert.equal(JSON.stringify(await ctx.rankRecommendations(candidates.slice(0,1))),JSON.stringify(one),'default results unchanged');
  // Force known trial outcomes to verify win ordering and exclusion, independent of engine strength.
  ctx.simRun=(a,b,hd,skd,opt,n)=>({win:a[0].n==='WIN'?n:0,loss:a[0].n==='WIN'?0:n,draw:0});
  for(const n of ['WIN','X','Y','LOSE','Z','Q'])ctx.SHD[n]={st:[100,100,100,100]};
  const make=names=>({heroes:names.map(n=>({n,tac:[]})),form:''});
  const sorted=await ctx.rankRecommendations([make(['LOSE','Z','Q']),make(['WIN','X','Y'])]);
  assert.equal(sorted[0].heroes[0].n,'WIN');
  assert.equal(sorted[0].simulation.rate,1);
  assert.equal(sorted[1].simulation.rate,0.5); // synthetic stub: other team wins on alternating placement
  console.log(JSON.stringify({candidates:candidates.length,selected:result.length,battles:candidates.length*500,checks:'passed'}));
})().catch(e=>{console.error(e);process.exitCode=1});
