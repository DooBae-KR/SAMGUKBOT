const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const input=JSON.parse(fs.readFileSync(0,'utf8'));
const source=fs.readFileSync('reco_web.py','utf8');
const engine=source.slice(source.indexOf('const SIM='),source.indexOf('/* ===== 편성 저장'));
const ranker=source.slice(source.indexOf('function recommendationSeed'),source.indexOf('async function loadRecommendation'));
const ctx=vm.createContext({D:input.D,SHD:input.HD,SSKD:input.SKD,setTimeout,
  esc:s=>String(s)});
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
  for(const [i,u] of result.entries()){
    assert.equal(u.simulation.runs,500);
    assert.equal(u.simulation.matches.length,5);
    assert(u.simulation.matches.every(m=>m.win+m.loss+m.draw===100));
    if(i)assert(result[i-1].simulation.rate>=u.simulation.rate);
  }
  const one=await ctx.rankRecommendations(candidates.slice(0,1));
  const again=await ctx.rankRecommendations(candidates.slice(0,1));
  assert.equal(JSON.stringify(one),JSON.stringify(again),'seeded results should be reproducible');
  const invalid=structuredClone(candidates[0]);invalid.heroes[0].n='missing';
  await assert.rejects(()=>ctx.rankRecommendations([invalid]),/데이터/);
  assert.equal((await ctx.rankRecommendations([])).length,0);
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
