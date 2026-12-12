// 전수 덱 분석(deck_optimizer.py)용 시뮬레이션 서버.
// reco_web.py 안의 웹 전투 엔진(const SIM= ~ 편성 저장 주석 전)을 그대로 읽어 Node에서 돌린다.
// 표준 입력으로 JSON 한 줄씩 받고, 같은 순서로 한 줄씩 답한다.
//   {"op":"init","HD":{},"SKD":{},"opponents":[{"name","form","team":[{n,sk}]}],"workers":4}
//   {"op":"eval","battles":2,"salt":0,"jobs":[{"team":[{n,sk,x}],"form":""}]}
//     → {"ok":true,"results":[{"win","loss","draw","runs","per":[승수…]}]}
// 같은 상대·같은 배치(좌/우)·같은 salt에는 항상 같은 난수 시드를 써서(공통 난수), 후보끼리 비교할 때 운의 차이를 줄인다.
// salt를 바꾸면 독립된 전투를 다시 돌린다(고르는 데 쓴 전투와 보고하는 승률의 전투를 분리).
'use strict';
const fs = require('node:fs'), path = require('node:path'), vm = require('node:vm');
const { Worker, isMainThread, parentPort, workerData } = require('node:worker_threads');

function loadEngine(HD, SKD) {
  const src = fs.readFileSync(path.join(__dirname, 'reco_web.py'), 'utf8');
  const a = src.indexOf('const SIM='), b = src.indexOf('/* ===== 편성 저장');
  if (a < 0 || b < 0) throw new Error('reco_web.py에서 전투 엔진을 찾지 못했습니다.');
  const ctx = vm.createContext({ Math, JSON, console });
  vm.runInContext(src.slice(a, b), ctx);
  if (typeof ctx.simRun !== 'function') throw new Error('simRun이 없습니다.');
  return ctx;
}

// reco_web.py의 recommendationSeed와 같은 mulberry32 생성기
function seeded(seed) {
  return () => { seed |= 0; seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed);
    t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
}

function evalJob(ctx, HD, SKD, opponents, job, battles, salt) {
  let win = 0, loss = 0, draw = 0; const per = [];
  for (const [j, o] of opponents.entries()) {
    let w = 0;
    for (const reverse of [false, true]) {
      const random = seeded(20261212 + (salt | 0) * 7919 + j * 2 + (reverse ? 1 : 0));
      const r = ctx.simRun(reverse ? o.team : job.team, reverse ? job.team : o.team, HD, SKD,
        { up: 0, troops: 10000, f0: reverse ? o.form : job.form, f1: reverse ? job.form : o.form, random }, battles);
      const mw = reverse ? r.loss : r.win, ml = reverse ? r.win : r.loss;
      w += mw; win += mw; loss += ml; draw += r.draw;
    }
    per.push(w);
  }
  return { win, loss, draw, runs: opponents.length * battles * 2, per };
}

if (!isMainThread) {
  const { HD, SKD, opponents } = workerData; const ctx = loadEngine(HD, SKD);
  parentPort.on('message', ({ jobs, battles, salt, id }) => {
    try { parentPort.postMessage({ id, results: jobs.map(j => evalJob(ctx, HD, SKD, opponents, j, battles, salt)) }); }
    catch (e) { parentPort.postMessage({ id, error: String(e && e.stack || e) }); }
  });
} else {
  let pool = [], state = null, seq = 0;
  const pending = new Map();
  function runOnWorker(w, jobs, battles, salt) {
    return new Promise((resolve, reject) => { const id = ++seq; pending.set(id, { resolve, reject }); w.postMessage({ id, jobs, battles, salt }); });
  }
  async function handle(msg) {
    if (msg.op === 'init') {
      for (const w of pool) await w.terminate();
      state = { HD: msg.HD, SKD: msg.SKD, opponents: msg.opponents };
      loadEngine(state.HD, state.SKD);    // 엔진을 읽을 수 있는지 먼저 확인
      const n = Math.max(1, Math.min(+msg.workers || 1, 16));
      pool = Array.from({ length: n }, () => {
        const w = new Worker(__filename, { workerData: state });
        w.on('message', m => { const p = pending.get(m.id); if (!p) return; pending.delete(m.id); m.error ? p.reject(new Error(m.error)) : p.resolve(m.results); });
        w.on('error', e => { for (const p of pending.values()) p.reject(e); pending.clear(); });
        return w;
      });
      return { ok: true, workers: n, opponents: state.opponents.length };
    }
    if (msg.op === 'eval') {
      if (!state) throw new Error('init 먼저');
      const jobs = msg.jobs || [], battles = Math.max(1, +msg.battles || 1);
      const size = Math.max(1, Math.ceil(jobs.length / pool.length));
      const parts = [];
      for (let i = 0, k = 0; i < jobs.length; i += size, k++) parts.push(runOnWorker(pool[k % pool.length], jobs.slice(i, i + size), battles, +msg.salt || 0));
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
