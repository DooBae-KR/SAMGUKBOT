// 열전·금인장 병법의 조건부 효과(SIM_COND)가 전투 중에 실제로 돈다는 것을 확인한다. 입력: {HD, SKD} (stdin)
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const {HD,SKD}=JSON.parse(fs.readFileSync(0,'utf8'));
const src=fs.readFileSync('reco_web.py','utf8');
const engine=src.slice(src.indexOf('const SIM='),src.indexOf('/* ===== 편성 저장'));
const rd=n=>JSON.parse(fs.readFileSync(`game_data/${n}.json`,'utf8'));
const yj=rd('yeoljeon'),bf=rd('byeongbeop');
const D={gref:{yj:yj.map(y=>({n:y.name,need:y.need,h:y.heroes,e:y.effect})),gbf:bf.map(b=>({h:b.hero,n:b.name,b:b.base,e:b.effect}))}};
const ctx=vm.createContext({D});vm.runInContext(engine+';this.E={simBuild,simOnce,simRun,SIM_COND,simNk,SIM};',ctx);
const {simBuild,simOnce,SIM_COND,simNk}=ctx.E;
const seed=s=>()=>(s=s*16807%2147483647)/2147483647;
const opt=r=>({up:0,troops:10000,random:seed(r)});
const side=(names,bs={})=>names.map(n=>({n,sk:[],x:{bs:bs[n]||[]}}));
const FILL=['조조','유비','손권','사마의','주유','관우','장비','여포'].filter(n=>HD[n]);
const fill=(ns,k)=>{const o=ns.slice();for(const f of FILL)if(o.length<k&&!o.includes(f))o.push(f);return o};
const ENEMY=['사마의','주유','조조'].filter(n=>HD[n]);
const strip=hs=>{const r=hs.map(h=>({...h,cr:[]}));r.ref=hs.ref;return r};
const tag=(A,B,runs,r0,tg)=>{let v=0;for(let i=0;i<runs;i++){const o=simOnce(A,B,opt(r0+i),false);o.H.filter(h=>h.t===0).forEach(h=>{for(const k in h.tags)if(k.includes(tg))v+=h.tags[k]})}return v};
const taken=(A,B,runs,r0,who)=>{let v=0;for(let i=0;i<runs;i++){const o=simOnce(A,B,opt(r0+i),false);o.H.filter(h=>h.t===0&&who.includes(h.n)).forEach(h=>v+=h.taken)}return v};
let n=0,skip=[];
// 1) 규칙이 있는 열전은 인연 무장 모두에게, 병법은 가진 장수에게 붙고, 전투가 오류 없이 끝난다
for(const y of yj){const r=SIM_COND[y.name];if(!r||!r.d)continue;const hs=y.heroes.filter(h=>HD[h]).slice(0,3);if(hs.length<Math.max(2,y.need)){skip.push(y.name);continue}
  const A=simBuild(side(fill(hs,3)),HD,SKD,opt(1),''),B=simBuild(side(ENEMY),HD,SKD,opt(2),'');
  const ref=A.ref.find(x=>x.k==='열전'&&x.n===y.name);assert(ref&&ref.c,y.name);
  A.filter(h=>hs.includes(h.name)).forEach(h=>assert(h.cr.includes(y.name),y.name+' '+h.name));
  for(let i=0;i<5;i++)simOnce(A,B,opt(10+i),i===0);n++}
for(const b of bf){const k=simNk(b.hero)+' '+simNk(b.name),r=SIM_COND[k];if(!r||!r.d)continue;if(!HD[b.hero]){skip.push(k);continue}
  const A=simBuild(side(fill([b.hero],3),{[b.hero]:[b.name]}),HD,SKD,opt(1),''),B=simBuild(side(ENEMY),HD,SKD,opt(2),'');
  const h=A.find(x=>x.name===b.hero);assert(h.cr&&h.cr.includes(k),k);assert(A.ref.find(x=>x.n===b.name).c,k);
  for(let i=0;i<5;i++)simOnce(A,B,opt(10+i),i===0);n++}
// 2) 효과가 결과에 나타난다(같은 난수로 규칙을 뗀 경우와 비교)
const pair=(names,bs)=>{const A=simBuild(side(names,bs),HD,SKD,opt(1),''),B=simBuild(side(ENEMY),HD,SKD,opt(2),'');return[A,strip(A),B]};
{const[A,A0,B]=pair(fill(['손상향'],3),{손상향:['무녀전']});assert(tag(A,B,150,100,'연타')>0);assert.equal(tag(A0,B,150,100,'연타'),0)}            // 연타율 12%
{const[A,A0,B]=pair(fill(['전위'],3),{전위:['어전']});assert(tag(A,B,150,100,'어전(반격)')>0);assert.equal(tag(A0,B,150,100,'어전(반격)'),0)}      // 책략 피해 후 반격
{const[A,A0,B]=pair(fill(['황월영'],3),{황월영:['천공비록']});assert(tag(A,B,150,100,'천공비록')>0);assert.equal(tag(A0,B,150,100,'천공비록'),0)}
{const y=yj.find(x=>x.name==='천상천하'),hs=y.heroes.filter(h=>HD[h]).slice(0,3);if(hs.length>=Math.max(2,y.need)){const[A,A0,B]=pair(fill(hs,3));
  const first=X=>{const e=simOnce(X,B,opt(500),true).log.find(e=>e.k==='hit'&&e.dt!==0&&hs.includes(e.d)&&e.at===1&&e.dm>0);return e};const e1=first(A),e0=first(A0);
  assert(e1&&e0&&e1.r===1&&e1.t<=3&&e1.dm<e0.dm,'천상천하: 1~3턴 받는 피해가 줄어야 함')}}
{const[A,A0,B]=pair(fill(['허저'],3),{허저:['전서']});const cr=(X)=>{let c=0;for(let i=0;i<150;i++)c+=simOnce(X,B,opt(900+i),true).log.filter(e=>e.k==='hit'&&e.a==='허저'&&e.t<=3&&e.cr).length;return c};assert(cr(A)>cr(A0),'허저 전서: 1~3턴 회심 증가')}
console.log('ok',n,'규칙 확인',skip.length?'(장수 데이터 없음: '+skip.join(', ')+')':'');
