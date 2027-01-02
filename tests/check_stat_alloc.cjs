// 스탯 포인트 자동 배분(simPlanParse·simAutoAdd) 확인: node tests/check_stat_alloc.cjs
'use strict';
const fs = require('fs'), path = require('path'), vm = require('vm'), assert = require('assert');
const src = fs.readFileSync(path.join(__dirname, '..', 'reco_web.py'), 'utf8');
const ctx = vm.createContext({ Math, JSON, console });
vm.runInContext(src.slice(src.indexOf('const SIM='), src.indexOf('/* ===== 편성 저장')), ctx);
const HD = { 마초: { st: [257, 108.5, 189, 201.5] }, 원소: { st: [170, 173, 196, 169] }, 악진: { st: [219, 95, 185, 197] }, 채문희: { st: [29, 210, 166, 173] },
  강유: { st: [208.55, 224.4, 181.45, 165.55] }, SP제갈량: { st: [78.2, 260, 204.8, 137.95] }, 유비: { st: [151.5, 209.5, 215, 139] } };
const run = arr => ctx.simAutoAdd(arr.map(([n, plan, stone, add]) => ({ n, x: { plan, stone: stone || 0, add } })), HD).map(a => a && Array.from(a));
let r = run([['마초', '무력(선공 225)'], ['원소', '마초보다 선공 1 낮게, 나머지 통솔'], ['악진', '선공 1위']]);
assert.deepStrictEqual(r[0], [26, 0, 0, 24]);           // 선공 201.5 → 225.5, 나머지 무력
assert.deepStrictEqual(r[1], [0, 0, 50, 0]);
assert.deepStrictEqual(r[2], [21, 0, 0, 29]);           // 악진 선공 197+29 = 226 > 마초 225.5
r = run([['채문희', '선공 +30 후 지력', 2], ['마초', '전부 선공 (팀 1위)'], ['원소', '']]);
assert.deepStrictEqual(r[0], [0, 40, 0, 30]);           // 돌 2단계 = 70포인트
assert.deepStrictEqual(r[1], [0, 0, 0, 50]);
assert.deepStrictEqual(r[2], [0, 0, 50, 0]);            // 글이 없으면 무력·지력·통솔 중 가장 높은 것
r = run([['강유', '지력'], ['SP제갈량', '지력을 강유보다 18 높게'], ['유비', '통솔', 0, [5, 0, 0, 0]]]);
assert.deepStrictEqual(r[0], [0, 50, 0, 0]);
assert.strictEqual(r[2], null);                         // 직접 넣은 배분은 건드리지 않음
assert.deepStrictEqual(run([['마초', '선공·지력 반반']])[0], [0, 25, 0, 25]);
assert.deepStrictEqual(run([['악진', '속도 / 속도 1위']])[0], [0, 0, 0, 50]);
console.log('스탯 자동 배분 확인 통과');
