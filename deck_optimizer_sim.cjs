// 전수 덱 분석(deck_optimizer.py)용 시뮬레이션 서버.
// reco_web.py 안의 웹 전투 엔진(const SIM= ~ 편성 저장 주석 전)을 그대로 읽어 Node에서 돌린다.
// 표준 입력으로 JSON 한 줄씩 받고, 같은 순서로 한 줄씩 답한다.
//   {"op":"init","HD":{},"SKD":{},"opponents":[{"name","form","team":[{n,sk}]}],"workers":4}
//   {"op":"eval","battles":2,"salt":0,"jobs":[{"team":[{n,sk,x}],"form":""}]}
//     → {"ok":true,"results":[{"win","loss","draw","runs","per":[승수…]}]}
// 같은 상대·같은 배치(좌/우)·같은 salt에는 항상 같은 난수 시드를 써서(공통 난수), 후보끼리 비교할 때 운의 차이를 줄인다.
// salt를 바꾸면 독립된 전투를 다시 돌린다(고르는 데 쓴 전투와 보고하는 승률의 전투를 분리).
'use strict';
const fs = require('fs'), path = require('path'), vm = require('vm');
const { Worker, isMainThread, parentPort, workerData } = require('worker_threads');

function loadEngine(HD, SKD, gref, season) {
  const src = fs.readFileSync(path.join(__dirname, 'reco_web.py'), 'utf8');
  const a = src.indexOf('const SIM='), b = src.indexOf('/* ===== 편성 저장');
  if (a < 0 || b < 0) throw new Error('reco_web.py에서 전투 엔진을 찾지 못했습니다.');
  const ctx = vm.createContext({ Math, JSON, console });
  vm.runInContext(src.slice(a, b), ctx);
  if (typeof ctx.simRun !== 'function') throw new Error('simRun이 없습니다.');
  if (+season) ctx.SIM_SEASON = +season;   // 병종 특화는 시즌2에만
  if (gref && typeof gref === 'object') ctx.GREF = { yj: gref.yj || [], gbf: gref.gbf || [] };   // 금병법 목록·열전 인연(봇의 game_ref)
  return ctx;
}

// 장비·병법·병종: x.ti(티어덱 칸)가 있으면 엔진의 simGear로 병종·특기·이펙트·병법을 채운다(웹 추천·시뮬레이션과 같은 규칙, 두배님 12-31).
function gearTeam(ctx, HD, SKD, team) {
  return (team || []).map(h => {
    const x = h.x || {};
    if (!x.ti || x.bs) return h;
    const g = ctx.simGear(h.n, x.ti, h.sk || [], HD, SKD, null, x.troop); delete g.src;
    return { ...h, x: { ...x, ...g } };
  });
}

// reco_web.py의 recommendationSeed와 같은 mulberry32 생성기
function seeded(seed) {
  return () => { seed |= 0; seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed);
    t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
}

function evalJob(ctx, HD, SKD, opponents, job, battles, salt, n, sides) {
  job = { ...job, team: gearTeam(ctx, HD, SKD, job.team) };
  const dirs = +sides === 1 ? [false] : [false, true];   // sides 1: 내 덱 왼쪽에서만 battles판(좌우 바꾸지 않음)
  let win = 0, loss = 0, draw = 0; const per = [];
  for (const [j, o] of opponents.slice(0, n || opponents.length).entries()) {
    let w = 0;
    for (const reverse of dirs) {
      const random = seeded(20261212 + (salt | 0) * 7919 + j * 2 + (reverse ? 1 : 0));
      const r = ctx.simRun(reverse ? o.team : job.team, reverse ? job.team : o.team, HD, SKD,
        { up: 0, troops: 10000, f0: reverse ? o.form : job.form, f1: reverse ? job.form : o.form, random }, battles);
      const mw = reverse ? r.loss : r.win, ml = reverse ? r.win : r.loss;
      w += mw; win += mw; loss += ml; draw += r.draw;
    }
    per.push(w);
  }
  return { win, loss, draw, runs: per.length * battles * dirs.length, per };
}


// 전보: 한 부대(job)가 상대마다 어떻게 싸웠는지. 상대마다 battles판(내 덱 왼쪽)을 돌려 장수별 평균과 능력치·투자, 첫 판의 전투 기록을 줄여서 돌려준다.
// 기록 한 줄: ['r',라운드,0,[[병력,누적 손실]×6]](라운드 시작) · ['h',라운드,턴,공격자,대상,태그,피해,회심(1),대상 남은 병력%] · ['+',r,t,a,d,태그,회복,%] · ['d',r,t,a,d,태그](피신) · ['s',r,t,대상,태그](상태) · ['n',r,t,[6명 병력]]
// 장수 번호는 0~2 = 내 덱, 3~5 = 상대 덱(편성 순서).
const LOG_MAX = 1500;   // 3라운드(24턴)까지 다 담을 만큼
function packLog(sample) {
  const H = sample.H || [], tags = [], tg = t => { t = String(t || ''); let i = tags.indexOf(t); if (i < 0) { i = tags.length; tags.push(t); } return i; };
  const idx = (name, team) => { let i = H.findIndex(h => h.n === name && h.t === team); if (i < 0) i = H.findIndex(h => h.n === name); return i; };
  const pc = (hp, mx) => mx ? Math.round(Math.max(0, hp) / mx * 100) : 0, ev = [];
  let cut = false;
  for (const e of sample.log || []) {
    if (ev.length >= LOG_MAX) { cut = true; break; }
    if (e.k === 'hit') { const di = idx(e.d, 1 - e.at) < 0 ? idx(e.d, e.at) : idx(e.d, 1 - e.at); ev.push(['h', e.r, e.t, idx(e.a, e.at), di, tg(e.tag), e.dm, e.cr ? 1 : 0, pc(e.hp, e.mx)]); }
    else if (e.k === 'heal') ev.push(['+', e.r, e.t, idx(e.a, e.at), idx(e.d, e.at), tg(e.tag), e.v, pc(e.hp, e.mx)]);
    else if (e.k === 'dodge') ev.push(['d', e.r, e.t, idx(e.a, e.at), idx(e.d, 1 - e.at), tg(e.tag)]);
    else if (e.k === 'st') ev.push(['s', e.r, e.t, idx(e.d, e.dt), tg(e.tag)]);
    else if (e.k === 'rnd') ev.push(['r', e.r, 0, H.map(h => { const x = (e.h || []).find(y => y.n === h.n && y.tm === h.t); return x ? [x.hp, x.lost] : [0, 0]; })]);
    else if (e.k === 'snap') ev.push(['n', e.r, e.t, H.map(h => { const x = (e.h || []).find(y => y.n === h.n && y.tm === h.t); return x ? x.hp : 0; })]);
  }
  return { tags, ev, cut, w: sample.w, turns: sample.turns, rem: sample.r };
}

function detailJob(ctx, HD, SKD, opponents, job, battles) {
  job = { ...job, team: gearTeam(ctx, HD, SKD, job.team) };
  return opponents.map((o, j) => {
    const random = seeded(31337 + j);
    const r = ctx.simRun(job.team, o.team, HD, SKD, { up: 0, troops: 10000, f0: job.form, f1: o.form, random }, battles);
    const H = Object.values(r.hero).map(h => ({ n: h.n, t: h.t, dealt: Math.round(h.dealt), taken: Math.round(h.taken), healed: Math.round(h.healed), lost: Math.round(h.lost || 0), surv: Math.round(h.surv * 100) / 100 }));
    return { win: r.win, loss: r.loss, draw: r.draw, runs: r.runs, turns: Math.round(r.turns * 10) / 10, H, stats: r.stats, log: packLog(r.sample || {}) };
  });
}

if (!isMainThread) {
  const { HD, SKD, sides, gref } = workerData; const ctx = loadEngine(HD, SKD, gref, workerData.season);
  const opponents = workerData.opponents.map(o => ({ ...o, team: gearTeam(ctx, HD, SKD, o.team) }));
  parentPort.on('message', ({ jobs, battles, salt, n, id, op }) => {
    try { parentPort.postMessage({ id, results: jobs.map(j => op === 'detail' ? detailJob(ctx, HD, SKD, opponents, j, battles) : evalJob(ctx, HD, SKD, opponents, j, battles, salt, n, sides)) }); }
    catch (e) { parentPort.postMessage({ id, error: String(e && e.stack || e) }); }
  });
} else {
  let pool = [], state = null, seq = 0;
  const pending = new Map();
  function runOnWorker(w, jobs, battles, salt, n, op) {
    return new Promise((resolve, reject) => { const id = ++seq; pending.set(id, { resolve, reject }); w.postMessage({ id, jobs, battles, salt, n, op }); });
  }
  async function handle(msg) {
    if (msg.op === 'init') {
      for (const w of pool) await w.terminate();
      state = { HD: msg.HD, SKD: msg.SKD, opponents: msg.opponents, sides: +msg.sides === 1 ? 1 : 2, gref: msg.gref || null, season: +msg.season || 0 };
      loadEngine(state.HD, state.SKD, state.gref, state.season);    // 엔진을 읽을 수 있는지 먼저 확인
      const n = Math.max(1, Math.min(+msg.workers || 1, 16));
      pool = Array.from({ length: n }, () => {
        const w = new Worker(__filename, { workerData: state });
        w.on('message', m => { const p = pending.get(m.id); if (!p) return; pending.delete(m.id); m.error ? p.reject(new Error(m.error)) : p.resolve(m.results); });
        w.on('error', e => { for (const p of pending.values()) p.reject(e); pending.clear(); });
        return w;
      });
      return { ok: true, workers: n, opponents: state.opponents.length };
    }
    if (msg.op === 'eval' || msg.op === 'detail') {
      if (!state) throw new Error('init 먼저');
      const jobs = msg.jobs || [], battles = Math.max(1, +msg.battles || 1);
      const size = Math.max(1, Math.ceil(jobs.length / pool.length));
      const parts = [];
      for (let i = 0, k = 0; i < jobs.length; i += size, k++) parts.push(runOnWorker(pool[k % pool.length], jobs.slice(i, i + size), battles, +msg.salt || 0, +msg.n || 0, msg.op));
      return { ok: true, results: (await Promise.all(parts)).flat() };
    }
    if (msg.op === 'close') { for (const w of pool) await w.terminate(); pool = []; return { ok: true, closing: true }; }
    throw new Error('알 수 없는 op: ' + msg.op);
  }
  let buf = '', chain = Promise.resolve();
  process.stdin.setEncoding('utf8');
  process.stdin.on('data', d => {
    buf += d; let i;
    while ((i = buf.indexOf('\n')) >= 0) {
      const line = buf.slice(0, i); buf = buf.slice(i + 1); if (!line.trim()) continue;
      chain = chain.then(async () => {
        let out; try { out = await handle(JSON.parse(line)); } catch (e) { out = { ok: false, error: String(e && e.message || e) }; }
        process.stdout.write(JSON.stringify(out) + '\n');
        if (out.closing) process.exit(0);
      });
    }
  });
  process.stdin.on('end', () => chain.then(async () => { for (const w of pool) await w.terminate(); }));
}
