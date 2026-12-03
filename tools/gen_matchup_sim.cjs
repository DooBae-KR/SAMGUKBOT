/* 시즌2 티어덱 전체 조합을 simRun으로 돌려 승률표를 만든다. 입력: stdin JSON {D,HD,SKD} */
const fs=require('node:fs'),vm=require('node:vm');
const input=JSON.parse(fs.readFileSync(0,'utf8'));
const source=fs.readFileSync('reco_web.py','utf8');
const engine=source.slice(source.indexOf('const SIM='),source.indexOf('/* ===== 편성 저장'));
const ranker=source.slice(source.indexOf('function recommendationSeed'),source.indexOf('async function loadRecommendation'));
const ctx=vm.createContext({D:input.D,SHD:input.HD,SSKD:input.SKD,setTimeout,esc:s=>String(s)});
ctx.D.forms=Object.fromEntries(['기형진','안형진','일자진','방원진','추형진','구행진','어린진','봉시진','학익진'].map(n=>[n,{}]));
const helpers=source.split('\n').filter(l=>l.startsWith('const tierNum=')||l.startsWith('const normForm=')).join('\n');
vm.runInContext(helpers+'\n'+engine+'\n'+ranker+'\nglobalThis.normForm=normForm;',ctx);
const RUNS=+(process.env.RUNS||100);
const decks=ctx.D.rank.decks.map(d=>({name:d.name,form:ctx.normForm(d.form),team:ctx.recommendationTeam(d.cards)})).filter(d=>ctx.recommendationValid(d.team));
const skipped=ctx.D.rank.decks.map(d=>d.name).filter(n=>!decks.some(d=>d.name===n));
const n=decks.length,rate=Array.from({length:n},()=>Array(n).fill(null));
for(let i=0;i<n;i++)for(let j=i+1;j<n;j++){
  let w=0,l=0,dr=0;const random=ctx.recommendationSeed(20261203+i*100+j),b=10;
  for(let k=0;k<RUNS/b;k++){const rev=k%2===1,A=rev?decks[j]:decks[i],B=rev?decks[i]:decks[j];
    const r=ctx.simRun(A.team,B.team,ctx.SHD,ctx.SSKD,{up:0,troops:10000,f0:A.form,f1:B.form,random},b);
    w+=rev?r.loss:r.win;l+=rev?r.win:r.loss;dr+=r.draw}
  const t=w+l+dr;rate[i][j]=+((w+dr/2)/t).toFixed(2);rate[j][i]=+((l+dr/2)/t).toFixed(2)}
process.stdout.write(JSON.stringify({season:2,runs:RUNS,note:'행=내 덱, 열=상대 덱. 값=내 덱 승률(무승부 0.5). 병력 1만·장비/병법 제외·양쪽 배치 번갈아 시뮬레이션(참고용). 티어덱 추천 전법·진형 기준.',decks:decks.map(d=>d.name),skipped,rate}));
