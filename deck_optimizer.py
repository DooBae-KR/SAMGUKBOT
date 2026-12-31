"""보유 장수·전법 전수 비교 → 최상의 5부대 추천 (오프라인 분석기)

기존 `/추천`은 티어덱을 바탕으로 만든 최대 60개 후보만 시뮬레이션한다. 이 분석기는 보유한 **모든 장수 조합**과
**모든 전법**을 웹 전투 엔진(reco_web.py의 SIM)으로 직접 겨뤄 본다.

단계
 1. 장수 비교: 3인 조합 수가 적으면 전부, 많으면 모든 장수가 고르게 들어가도록 무작위 조합을 뽑아 장수별 평균 승률을 낸다.
 2. 조합 비교: 상위 장수들로 만들 수 있는 3인 조합을 전부 겨룬다(전법은 기존 규칙 pin/pick/finish로 먼저 채움).
 3. 전법 최적화: 상위 조합마다 6칸(장수당 2개)을 하나씩, 남은 보유 전법 전부로 바꿔 보며 승률이 오르면 바꾼다(칸은 비워 두지 않음).
    진형과 전열 장수도 같은 방식으로 고른다.
 4. 최종 평가: 상대 티어덱마다 100회(좌우 50회씩). 규칙 기반 전법과 최적화 전법 중 더 높은 쪽을 쓴다.
 5. 5부대 편성: 가장 높은 부대부터 확정하고, 쓴 장수·전법을 빼고 남은 것으로 다음 부대를 다시 찾는다.

평가 조건은 웹 추천과 같다: 현재 시즌 티어 순 상위 유효 덱 N개, 병력 1만, 양쪽 장비·병법·병종은 티어덱 칸(없으면 추천 장비)대로, 내 장수 돌 분배 적용,
상대·배치마다 고정 난수 시드(공통 난수)를 써서 후보끼리 공정하게 비교한다. 무승부는 승리로 세지 않는다.
결과는 브라우저 근사 엔진의 모의 승률이며 실제 게임 승률을 보장하지 않는다.

사용 예
  python deck_optimizer.py                          # 시즌 2, 시즌 장수·전법을 모두 보유했다고 보고 분석
  python deck_optimizer.py --owned my.json          # 내 보유 목록으로 분석
  python deck_optimizer.py --owned my.json --out result   # result.json, result.md 저장
  python deck_optimizer.py --season all --out seasons     # 시즌 1·2·3을 각각 조건 걸어 분석하고 한 문서로
시즌 조건: 선택한 시즌 이하에 나온 장수·전법만 쓰고(봇 /추천과 같은 규칙), 상대는 그 시즌 티어덱 상위 덱이다.
보유 목록 JSON: {"heroes": [...], "tactics": [...], "add": {"장수": [무력, 지력, 통솔, 선공]}}
  (추천 페이지 데이터의 {"h": [...], "s": [...], "tra": {...}} 형식도 받는다)
Node.js가 필요하다.
"""
from __future__ import annotations

import argparse
import ast
import contextvars
import itertools
import json
import math
import os
import random
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import formations  # noqa: E402

# bot.py 전체를 불러오면 Discord 등 실행 환경이 필요하므로, 추천 규칙에 필요한 함수·상수만 골라 읽는다(tests와 같은 방식).
_FUNCS = {'_nk', 'status_of', 'unit_state', 'tact_info', 'unit_trait', 'pin_tactics', 'tier_cells', 'cell_names',
          'deck_tactics', 'pick_tactics', 'finish_tactics', 'recommend_decks', 'recommendation_candidates'}
_CONSTS = {'STS', '_ST_CACHE', '_TI', 'DOT_ST', 'ORDER', 'PURSUE', 'LU_COMBO', 'LU_COUNTER', 'PURSUE_MUST',
           'PURSUE_MUST_SK', 'CHAIN_BUFFS', 'RECO_TP'}
NOT_USED = {s.strip() for s in os.environ.get("NOT_USED", "화웅,안량,감녕").split(",") if s.strip()}   # bot.py와 같은 기본값
POS_ORDER = {"전열": 0, "균형": 1, "후열": 2}


def _nk(x): return re.sub(r"[\s·\-*]", "", x or "")


def load_game():
    """tier_template.html의 장수·전법(SD)과 시즌별 티어덱(S1·S2·S3)."""
    t = (ROOT / "tier_template.html").read_text("utf-8"); dec = json.JSONDecoder(); out = {}
    for k in ("SD", "S1", "S2", "S3", "S5"):
        if f"const {k}=" not in t: continue
        i = t.index(f"const {k}=") + len(f"const {k}="); out[k] = dec.raw_decode(t[i:])[0]
    return out


def season_decks(game, season):
    """시즌 티어덱. 데이터에 없는 시즌이면 시즌 2."""
    return game.get("S%d" % season) or game.get("S2") or []


def load_rules(game, season):
    tree = ast.parse((ROOT / "bot.py").read_text("utf-8"))
    nodes = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in _FUNCS
             or isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id in _CONSTS for t in n.targets)]
    scope = dict(re=re, contextvars=contextvars, NOT_USED=set(NOT_USED), VOTE_W=1,
                 synergy_map=lambda: {}, matchup_bonus=lambda *_: 0)
    exec(compile(ast.Module(body=nodes, type_ignores=[]), "bot.py", "exec"), scope)
    decks = season_decks(game, season)
    scope["reco_decks"] = lambda _s: decks
    return scope


def tier_num(t):
    m = re.search(r"T?(\d+(?:\.\d+)?)([+-]?)", str(t or ""))
    return float(m[1]) + (-.1 if m[2] == "+" else .1 if m[2] == "-" else 0) if m else 99


def norm_form(s):
    n = formations.names(s); return n[0] if n else ""


TROOP_SUBS = {"창병": ("장창병", "단창병"), "기병": ("경기병", "중기병"), "방패병": ("중방패병", "검방패병"), "궁병": ("장궁병", "석궁병")}   # 병종 특화(시즌2에만)


def troop_base(t):
    t = t or ""
    for b, subs in TROOP_SUBS.items():
        if t == b or t in subs: return b
    for b in TROOP_SUBS:
        if b in t: return b
    return ""


class Analyzer:
    def __init__(self, season=2, owned=None, opponents=8, workers=None, seed=7, log=lambda *a: print(*a, file=sys.stderr), game=None,
                 report_opponents=0, known=None, sides=2, progress=None):
        """game: {"SD": {"HD", "SKD"}, "S<시즌>": 티어덱} — 봇이 쓰는 데이터(시트 능력치 반영)를 그대로 넘길 때. 없으면 tier_template.html.
        opponents: 고르는 단계(1~3단계)에서 겨룰 상위 티어덱 수. report_opponents: 최종 승률·상성표에 쓸 티어덱 수(0 = 그 시즌의 쓸 수 있는 덱 전부).
        known: 다른 분석에서 모인 부대 승률 [{"heroes","order","tac","form","rate","runs"}] — 보유한 장수·전법으로 만들 수 있으면 후보로 같이 겨룬다."""
        self.season, self.log, self.seed = season, log, seed
        self.progress = progress                                               # progress(퍼센트 0~100, 단계 글) — 분석 화면 진행률(두배님 12-31)
        self.game = game or load_game(); self.hd, self.skd = self.game["SD"]["HD"], self.game["SD"]["SKD"]
        self.R = load_rules(self.game, season); self.skn = {_nk(k): k for k in self.skd}
        owned = owned or {}
        hs = owned.get("heroes", owned.get("h")); ss = owned.get("tactics", owned.get("s"))
        add = owned.get("add", owned.get("tra")) or {}
        hs = list(self.hd) if hs is None else hs
        ss = list(self.skd) if ss is None else ss
        # 보유했지만 쓸 수 없는 장수(데이터에 없음·능력치 없음·실전 미사용). 선택 시즌보다 늦게 나온 장수는 조용히 뺀다.
        self.skipped = sorted({h for h in hs if h not in self.hd or self.hd[h].get("season", 1) <= season and (not self.valid_hero(h) or h in NOT_USED)})
        self.not_used = sorted(h for h in self.skipped if h in NOT_USED)
        self.no_stats = sorted(h for h in self.skipped if h in self.hd and h not in NOT_USED)       # 시즌 조건에는 맞지만 능력치 데이터가 없어 겨룰 수 없음
        self.later = sorted({h for h in hs if h in self.hd and self.hd[h].get("season", 1) > season})  # 시즌 조건으로 뺀 장수
        self.heroes = sorted({h for h in hs if h in self.hd and self.valid_hero(h) and h not in NOT_USED})
        tac = {self.skn.get(_nk(s)) for s in ss}
        self.tactics = sorted(t for t in tac if t and (self.skd[t].get("season", 1) <= season))
        self.later_tactics = sorted(t for t in tac if t and self.skd[t].get("season", 1) > season)
        # 스탯 투자: [무력,지력,통솔,선공] 또는 도감 형식 {"n": 돌 단계, "a": [투자 4개]}. 레벨 50 → 50포인트 + 돌 1개당 10포인트.
        self.add, self.stone = {}, {}
        for h, a in add.items():
            if h not in self.hd: continue
            if isinstance(a, dict):
                try: self.stone[h] = max(0, min(5, int(a.get("n") or 0)))
                except (TypeError, ValueError): pass
                a = a.get("a") or []
            vals = [int(float(v or 0)) for v in (a or [])[:4]] if isinstance(a, (list, tuple)) else []
            self.add[h] = vals + [0] * (4 - len(vals))
        for h, n in (owned.get("stone") or owned.get("trs_h") or {}).items():
            if h in self.hd and str(n).isdigit(): self.stone[h] = max(0, min(5, int(n)))
        self.plans = self.stat_plans()
        self.gears = self.gear_plans()
        self.forms = [n for n, v in formations.FORMS.items() if v["s"] <= season]
        self.opponents = self.build_opponents(report_opponents or 999)
        self.n_search = max(1, min(opponents or 8, len(self.opponents)))
        self.known = [k for k in (known or []) if isinstance(k, dict)]
        self.sides = 1 if int(sides or 2) == 1 else 2                  # 1: 상대마다 내 덱 왼쪽에서만 판수만큼(좌우 바꾸지 않음, 두배님 12-31)
        self.workers = workers or max(1, min(os.cpu_count() or 1, 8))
        self.cache, self.battles = {}, 0; self.proc = None; self.troop_tries = 0

    # ---------- 데이터 ----------
    def valid_hero(self, h):
        d = self.hd.get(h) or {}; st = d.get("st")
        try: ok = isinstance(st, list) and len(st) >= 4 and any(float(v) > 0 for v in st[:4])
        except (TypeError, ValueError): ok = False
        return ok and d.get("season", 1) <= self.season

    def stat_plans(self):
        """장수마다 티어덱 '스탯' 칸에 가장 자주 적힌 배분 글(이 시즌 덱 우선, 없으면 다른 시즌). 배분을 넣지 않은 내 장수에 쓴다."""
        out, order = {}, [self.season] + [k for k in (1, 2, 3, 5) if k != self.season]
        for k in order:
            cnt = {}
            for d in self.game.get(f"S{k}") or []:
                cells = self.R["tier_cells"](d, "스탯")
                for i, h in enumerate(d.get("heroes") or []):
                    t = ((cells[i] if i < len(cells) else None) or [""])[0].strip()
                    if t: cnt.setdefault(h.split("/")[0], {}).setdefault(t, 0); cnt[h.split("/")[0]][t] += 1
            for h, c in cnt.items():
                if h not in out: out[h] = max(c, key=lambda t: c[t])
        return out

    GEAR_KEYS = ("병종", "병종 특화", "장비 특성", "장비 특기", "병법")

    def deck_gear(self, d, k):
        """티어덱 한 줄의 k번째 장수 칸: {병종, 병종 특화, 장비 특성, 장비 특기, 병법} (엔진 simGear가 읽는 형식)."""
        out = {}
        for key in self.GEAR_KEYS:
            cells = self.R["tier_cells"](d, key)
            v = cells[k] if k < len(cells) else None
            if v: out[key] = v
        return out

    def gear_for(self, h, trio):
        """이 부대와 장수가 가장 많이 겹치는 티어덱(그 장수가 든 덱)의 칸. 상대 티어덱과 같은 설정이 되게(같은 덱끼리 붙으면 반반)."""
        best, bn = None, 1
        for d in self.game.get(f"S{self.season}") or []:
            hs = [x.split("/")[0] for x in d.get("heroes") or []]
            if h not in hs: continue
            n = len(set(hs) & set(trio))
            if n > bn: best, bn = self.deck_gear(d, hs.index(h)), n
        return best

    def gear_plans(self):
        """장수마다 티어덱에 가장 자주 적힌 장비·병법·병종 칸(이 시즌 덱 우선). 두배님 12-31: 전수 분석에도 장비·병법을 넣는다."""
        out, order = {}, [self.season] + [k for k in (1, 2, 3, 5) if k != self.season]
        for k in order:
            cnt = {}
            for d in self.game.get(f"S{k}") or []:
                for i, h in enumerate(d.get("heroes") or []):
                    g = self.deck_gear(d, i)
                    if not g: continue
                    key = json.dumps(g, ensure_ascii=False, sort_keys=True)
                    c = cnt.setdefault(h.split("/")[0], {}); c[key] = c.get(key, 0) + 1
            for h, c in cnt.items():
                if h not in out: out[h] = json.loads(max(c, key=lambda t: c[t]))
        return out

    def build_opponents(self, n):
        """웹 추천(rankRecommendations)과 같은 상대: 시즌 티어 순 상위 유효 덱."""
        decks = season_decks(self.game, self.season); out = []
        for i, d in enumerate(decks):
            rows = self.R["tier_cells"](d, "전법"); stat = self.R["tier_cells"](d, "스탯"); team = []
            for k, h in enumerate(d["heroes"]):
                tac = []
                for cell in (rows[k] if k < len(rows) else [])[:2]:
                    names = self.R["cell_names"](cell)
                    if names: tac.append(self.skn.get(_nk(names[0]), names[0]))
                plan = ((stat[k] if k < len(stat) else None) or [""])[0]
                team.append({"n": h.split("/")[0], "sk": tac, "x": {"plan": plan, "stone": 0, "ti": self.deck_gear(d, k)}})      # 상대는 돌 0단계(50포인트), 티어덱 스탯 글대로 자동 배분
            ok = len(team) == 3 and len({x["n"] for x in team}) == 3 and all(self.valid_hero(x["n"]) for x in team) \
                and all(s in self.skd and self.skd[s].get("season", 1) <= self.season for x in team for s in x["sk"])
            if ok: out.append({"name": d["name"], "tier": d.get("tier", ""), "idx": i, "form": norm_form(d.get("form", "")), "team": team})
        out.sort(key=lambda o: (tier_num(o["tier"]), o["idx"]))
        if not out: raise RuntimeError(f"시즌 {self.season}: 시뮬레이션에 쓸 티어덱(상대) 데이터가 없습니다.")
        self.opponents_wanted = n
        return out[:n]

    # ---------- 시뮬레이션 ----------
    def start(self):
        self.proc = subprocess.Popen(["node", str(ROOT / "deck_optimizer_sim.cjs")], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                     text=True, encoding="utf-8", cwd=str(ROOT))
        r = self._call({"op": "init", "HD": self.hd, "SKD": self.skd, "workers": self.workers, "sides": self.sides, "gref": self.game.get("gref") or {}, "season": self.season,
                        "opponents": [{"name": o["name"], "form": o["form"], "team": o["team"]} for o in self.opponents]})
        if not r.get("ok"): raise RuntimeError(r.get("error"))

    def close(self):
        if self.proc:
            try: self._call({"op": "close"})
            except Exception: pass
            for f in (self.proc.stdin, self.proc.stdout):
                try: f.close()
                except Exception: pass
            self.proc.wait(timeout=10); self.proc = None

    def _call(self, msg):
        self.proc.stdin.write(json.dumps(msg, ensure_ascii=False) + "\n"); self.proc.stdin.flush()
        line = self.proc.stdout.readline()
        if not line: raise RuntimeError("시뮬레이션 프로세스가 종료되었습니다.")
        return json.loads(line)

    def hero_x(self, h):
        """엔진에 넘길 장수 설정: 직접 넣은 투자가 있으면 그대로, 없으면 돌 단계 포인트(50+10×돌)를 티어덱 스탯 글대로 자동 배분."""
        return {"add": self.add.get(h, [0, 0, 0, 0]), "stone": self.stone.get(h, 0), "plan": self.plans.get(h, ""), "ti": self.gears.get(h, {})}

    def team_payload(self, u):
        out = []
        for h in u["order"]:
            x = self.hero_x(h); g = self.gear_for(h, u["order"])
            if g is not None: x = {**x, "ti": g}
            t = (u.get("troop") or {}).get(h)
            if t: x = {**x, "ti": {**(x.get("ti") or {}), "병종": [troop_base(t)], "병종 특화": [t if t in TROOP_SUBS.get(troop_base(t), ()) else ""]}}
            out.append({"n": h, "sk": list(u["tac"].get(h, [])), "x": x})
        return out

    @staticmethod
    def key(u): return (tuple((h, tuple(u["tac"].get(h, []))) for h in u["order"]), u["form"], tuple(sorted((u.get("troop") or {}).items())))

    # ---------- 병종 특화(시즌2) ----------
    def hero_troop(self, h):
        """그 장수가 지금 쓰는 병종(특화가 적혀 있으면 특화): 티어덱 칸 → 장수 기본 병종."""
        ti = self.gears.get(h) or {}
        for key in ("병종 특화", "병종"):
            txt = " ".join(v for v in (ti.get(key) or []) if isinstance(v, str)) if isinstance(ti.get(key), list) else str(ti.get(key) or "")
            for b, subs in TROOP_SUBS.items():
                for t in subs:
                    if t in txt: return t
            m = re.search(r"(창병|기병|방패병|궁병)\s*(?:으로|로)\s*전환", txt)
            if m: return m.group(1)
            for b in TROOP_SUBS:
                if b in txt: return b
        return troop_base(self.hd.get(h, {}).get("troop") or "")

    def troop_tune(self, u, battles):
        """시즌2: 장수마다 기본 병종·특화 2개를 바꿔 넣어 보고 가장 승률이 높은 것을 고른다(장수 차례대로 한 명씩, 두배님 12-31)."""
        if self.season != 2: return u
        best = {**u, "troop": dict(u.get("troop") or {})}
        self.evaluate([best], battles, salt=1); bs = self.rate(best["score"][(battles, 1)])
        for h in u["order"]:
            base = troop_base(best["troop"].get(h) or self.hero_troop(h))
            if not base: continue
            tries = [{**best, "troop": {**best["troop"], h: t}} for t in [base] + list(TROOP_SUBS.get(base, ())) if t != best["troop"].get(h)]
            self.evaluate(tries, battles, salt=1)
            for c in tries:
                r = self.rate(c["score"][(battles, 1)])
                if r > bs: best, bs = c, r
        self.troop_tries += 1
        return best

    def evaluate(self, units, battles, salt=0):
        """battles = 상대 1덱·한쪽 배치당 전투 수, salt = 난수 묶음 번호. 결과는 u['score'][battles 또는 (battles, salt)]에 저장."""
        ck = (battles, salt); sk = battles if not salt else ck
        todo = [u for u in units if (self.key(u), ck) not in self.cache]
        uniq = {}
        for u in todo: uniq.setdefault(self.key(u), u)
        if uniq:
            us = list(uniq.values())
            n = len(self.opponents) if salt else self.n_search          # 고르는 단계는 상위 n_search덱, 최종(salt 1·2)은 전부
            r = self._call({"op": "eval", "battles": battles, "salt": salt, "n": n, "jobs": [{"team": self.team_payload(u), "form": u["form"]} for u in us]})
            if not r.get("ok"): raise RuntimeError(r.get("error"))
            for u, res in zip(us, r["results"]):
                self.cache[(self.key(u), ck)] = res; self.battles += res["runs"]
        for u in units:
            res = self.cache[(self.key(u), ck)]
            u["score"] = {**(u.get("score") or {}), sk: res}      # 후보마다 새 dict (복사한 후보끼리 점수를 공유하지 않게)
        return units

    @staticmethod
    def rate(res): return res["win"] / res["runs"] if res and res["runs"] else 0.0

    # ---------- 편성 ----------
    def order(self, trio):
        return sorted(trio, key=lambda h: (POS_ORDER.get(self.hd[h].get("pos"), 1), h))

    def rule_tactics(self, trio, pool):
        """기존 /추천 규칙(pin_tactics → pick_tactics → finish_tactics)으로 장수당 전법 2개."""
        R = self.R; own = {_nk(t) for t in pool}
        st = R["unit_state"](None, [{"n": h} for h in trio], self.hd); st.update(dname="", deck=None, slots={})
        used = set()
        R["pin_tactics"](st, own, used, self.hd, self.skd, self.skn)
        R["pick_tactics"](st, 2 * len(trio) - len(st["picks"]), own, used, self.hd, self.skd, self.skn)
        tac, _ = R["finish_tactics"](st, self.hd, self.skd)
        return {h: [t for t, _ in tac.get(h, [])] for h in trio}

    def rule_form(self, trio):
        hs = [{"n": h, "pos": self.hd[h].get("pos"), "sktype": self.hd[h].get("sktype")} for h in trio]
        f, _ = formations.pick("", hs, self.season, chaser=any(h in self.R["PURSUE"] for h in trio))
        return f if f in self.forms else (self.forms[0] if self.forms else "")

    def make_unit(self, trio, pool):
        trio = self.order(trio)
        return {"heroes": list(trio), "order": list(trio), "tac": self.rule_tactics(trio, pool), "form": self.rule_form(trio), "src": "규칙"}

    def allowed(self, t, u):
        return not (_nk(t) == "원문사극" and "여포" not in u["heroes"])        # 원문사극은 여포 전용(기존 규칙과 같음)

    # ---------- 1·2단계: 장수·조합 비교 ----------
    def hero_scores(self, heroes, pool, battles, appear):
        rng = random.Random(self.seed); n = len(heroes)
        triples, cnt = set(), {h: 0 for h in heroes}
        guard = 0
        while min(cnt.values()) < appear and guard < 100000:
            guard += 1
            low = sorted(heroes, key=lambda h: (cnt[h], rng.random()))[:max(3, n // 4)]
            a = rng.choice(low); rest = [h for h in heroes if h != a]
            t = tuple(sorted([a] + rng.sample(rest, 2)))
            if t in triples: continue
            triples.add(t)
            for h in t: cnt[h] += 1
        units = [self.make_unit(t, pool) for t in sorted(triples)]
        self.evaluate(units, battles)
        acc = {h: [] for h in heroes}
        for u in units:
            for h in u["heroes"]: acc[h].append(self.rate(u["score"][battles]))
        return {h: sum(v) / len(v) for h, v in acc.items() if v}, len(units)

    def combo_search(self, heroes, pool, battles, full_limit, shortlist, appear, hscore=None):
        n = len(heroes)
        if n < 3: return [], hscore or {}, {}
        info = {"heroes": n, "total_combos": math.comb(n, 3)}
        if math.comb(n, 3) > full_limit:
            if hscore is None:
                hscore, info["screen_teams"] = self.hero_scores(heroes, pool, battles, appear)
            keep = sorted(heroes, key=lambda h: -hscore.get(h, 0))[:shortlist]
        else:
            keep = list(heroes)
        info["combos"] = math.comb(len(keep), 3)
        units = [self.make_unit(t, pool) for t in itertools.combinations(sorted(keep), 3)]
        self.evaluate(units, battles)
        units.sort(key=lambda u: -self.rate(u["score"][battles]))
        return units, hscore or {}, info

    # ---------- 3단계: 전법·진형·전열 최적화 ----------
    def optimize(self, u, pool, battles, passes=2):
        u = {**{k: v for k, v in u.items() if k != "score"}, "tac": {h: list(v) for h, v in u["tac"].items()}, "order": list(u["order"]), "src": "최적화"}
        self.evaluate([u], battles); best = self.rate(u["score"][battles])
        for _ in range(passes):
            changed = False
            for h in u["heroes"]:
                for slot in range(2):
                    cur = u["tac"][h]
                    others = {t for x, ts in u["tac"].items() for k, t in enumerate(ts) if not (x == h and k == slot)}
                    cands = []
                    for t in pool:
                        if t in others or (slot < len(cur) and cur[slot] == t) or not self.allowed(t, u): continue
                        v = {**u, "tac": {**u["tac"], h: (cur[:slot] + [t] + cur[slot + 1:]) if slot < len(cur) else cur + [t]}}
                        cands.append(v)
                    if not cands: continue
                    self.evaluate(cands, battles)
                    top = max(cands, key=lambda v: self.rate(v["score"][battles]))
                    if self.rate(top["score"][battles]) > best or slot >= len(cur):    # 빈칸은 승률이 조금 내려가도 가장 나은 전법으로 채운다
                        best = self.rate(top["score"][battles]); u = {**top, "tac": {k: list(v) for k, v in top["tac"].items()}}; changed = True
            # 진형 × 전열 장수
            cands = []
            for f in self.forms:
                for front in u["heroes"]:
                    rest = [h for h in u["order"] if h != front]
                    cands.append({**u, "form": f, "order": [front] + rest})
            self.evaluate(cands, battles)
            top = max(cands, key=lambda v: self.rate(v["score"][battles]))
            if self.rate(top["score"][battles]) > best:
                best = self.rate(top["score"][battles]); u = {**top}; changed = True
            if not changed: break
        u.pop("score", None)
        return u

    # ---------- 전체 ----------
    def known_fits(self, heroes, pool, limit=6):
        """다른 분석에서 승률이 높았던 부대 중 지금 남은 장수·전법으로 그대로(또는 전법 일부만 빼고) 만들 수 있는 것."""
        hs, ps, out, seen = set(heroes), set(pool), [], set()
        for k in sorted(self.known, key=lambda k: -float(k.get("rate") or 0)):
            trio = [h for h in (k.get("order") or k.get("heroes") or []) if h in self.hd]
            if len(trio) != 3 or not set(trio) <= hs or frozenset(trio) in seen: continue
            tac = {h: [t for t in ((k.get("tac") or {}).get(h) or []) if t in ps][:2] for h in trio}
            form = k.get("form") if k.get("form") in self.forms else self.rule_form(trio)
            seen.add(frozenset(trio)); out.append({"heroes": sorted(trio), "order": trio, "tac": tac, "form": form, "src": "모인 승률", "known": True})
            if len(out) >= limit: break
        return out

    def _p(self, pct, msg):
        if self.progress:
            try: self.progress(max(0, min(100, int(pct))), msg)
            except Exception: pass

    def run(self, units=5, quick=4, opt_battles=4, final=50, full_limit=2500, shortlist=18, appear=30, top_first=8, top_next=6, detail=10):
        t0 = time.time(); self._p(1, "분석 준비 중"); self.start()
        try:
            heroes, pool = list(self.heroes), list(self.tactics)
            plan, stages, hscore, carry = [], [], None, []
            pool_all = []                                                      # 단계마다 다듬은 후보 전부(나중에 5부대를 고르게 다시 고를 때 씀)
            sel = (final, 1)
            span = 82 / max(1, units)
            for k in range(units):
                if len(heroes) < 3: break
                base = 3 + span * k
                self._p(base, f"{k + 1}부대: 장수 조합 고르는 중")
                cands, hscore, info = self.combo_search(heroes, pool, quick, full_limit, shortlist, appear, hscore)
                if not cands: break
                m = top_first if k == 0 else top_next
                # 앞 단계에서 최적화했지만 뽑히지 않은 부대도 다시 겨룬다(장수가 남아 있으면). 앞 부대가 가져간 전법은 빼고 다시 채운다.
                hs_left, pool_set = set(heroes), set(pool)
                trial, seen = [], set()
                for c in carry:
                    if set(c["heroes"]) <= hs_left and frozenset(c["heroes"]) not in seen:
                        seen.add(frozenset(c["heroes"])); trial.append({**c, "tac": {h: [t for t in ts if t in pool_set] for h, ts in c["tac"].items()}})
                for c in cands[:m]:
                    if frozenset(c["heroes"]) not in seen: seen.add(frozenset(c["heroes"])); trial.append({**c, "fresh": True})
                kn = [c for c in self.known_fits(heroes, pool) if frozenset(c["heroes"]) not in seen]     # 다른 사람 분석에서 승률이 높았던 같은 조합도 겨룬다
                for c in kn: seen.add(frozenset(c["heroes"])); trial.append(c)
                info["known"] = len(kn)
                info["optimized"] = len(trial)
                results = []
                for i, c in enumerate(trial):
                    self._p(base + span * (.25 + .6 * i / max(1, len(trial))), f"{k + 1}부대: 후보 {i + 1}/{len(trial)} 전법·진형 다듬는 중")
                    rule = {"heroes": list(c["heroes"]), "tac": self.rule_tactics(c["heroes"], pool), "order": self.order(c["heroes"]), "form": self.rule_form(c["heroes"]), "src": "규칙"}
                    start = rule if c.get("fresh") else {k2: c[k2] for k2 in ("heroes", "tac", "order", "form")}
                    opt = self.optimize(start, pool, opt_battles)
                    self.evaluate([rule, opt], final, salt=1)                  # 고르기용 전투(최적화에 쓴 전투와 다른 난수)
                    pick = opt if self.rate(opt["score"][sel]) >= self.rate(rule["score"][sel]) else rule
                    results.append({**pick, "rule": rule, **({"from_known": True} if c.get("known") else {})})
                results.sort(key=lambda u: -self.rate(u["score"][sel]))
                pool_all.extend(results)
                if self.season == 2: self._p(base + span * .88, f"{k + 1}부대: 병종 특화 고르는 중")
                best = self.troop_tune(results[0], final); carry = results[1:9]
                plan.append(best); stages.append(info)
                usedT = {t for ts in best["tac"].values() for t in ts}
                heroes = [h for h in heroes if h not in best["heroes"]]
                pool = [t for t in pool if t not in usedT]
                self.log(f"  {k + 1}부대 {'·'.join(best['order'])} {self.rate(best['score'][sel]) * 100:.1f}%  ({time.time() - t0:.0f}초)")
            self._p(84, "추천 부대 고르게 나누는 중")
            baseline = self.baseline(final)
            plan, pick_info = self.balance(plan + pool_all + list(getattr(self, "_base_all", [])), final, units)
            self._p(86, "추천 부대 검증 전투 중")
            # 보고하는 승률은 고르는 데 쓰지 않은 새 전투(salt 2)로 다시 잰다 → 운 좋게 뽑힌 결과가 부풀려지지 않는다.
            self.evaluate(plan + [u["rule"] for u in plan if "rule" in u] + baseline.get("units", []), final, salt=2)
            self._p(95, "전보 만드는 중")
            det = self.details(plan, detail) if detail else []
            self._p(100, "결과 정리 중")
            out = self.report_data(plan, stages, hscore or {}, baseline, final, time.time() - t0, det)
            out["pick"] = pick_info
            return out
        finally:
            self.close()

    def details(self, plan, battles):
        """추천 부대마다 상대 티어덱별 전보(첫 판 기록·장수별 평균·능력치)."""
        if not plan: return []
        r = self._call({"op": "detail", "battles": battles, "jobs": [{"team": self.team_payload(u), "form": u["form"]} for u in plan]})
        if not r.get("ok"): raise RuntimeError(r.get("error"))
        return r["results"]

    def baseline(self, final):
        """같은 보유 목록·같은 평가로 기존 /추천(티어덱 후보 최대 60개 → 승률 순 중복 없이 5부대) 결과."""
        try:
            res = self.R["recommendation_candidates"](self.heroes, self.tactics, self.season, self.hd, self.skd)
        except Exception as e:                                             # 기존 규칙에서 오류가 나도 분석 결과는 낸다
            return {"error": str(e)}
        units = []
        for deck, unit, _ in res:
            hs = [h["n"] for h, _ in unit]
            if len(hs) != 3 or not all(h in self.hd and self.valid_hero(h) for h in hs): continue
            tac = {h["n"]: [t for t, _ in ts if t in self.skd] for h, ts in unit}
            units.append({"heroes": hs, "order": hs, "tac": tac, "form": norm_form((deck or {}).get("form", "")), "deck": (deck or {}).get("name", "자유 편성")})
        self.evaluate(units, final, salt=1)
        units.sort(key=lambda u: -self.rate(u["score"][(final, 1)]))
        self._base_all = units
        H, S, out = set(), set(), []
        for u in units:
            ss = [_nk(t) for ts in u["tac"].values() for t in ts]
            if H & set(u["heroes"]) or S & set(ss) or len(ss) != len(set(ss)): continue
            H |= set(u["heroes"]); S |= set(ss); out.append(u)
            if len(out) == 5: break
        return {"candidates": len(units), "units": out}

    PASS = 0.5     # 추천 부대 모두 이 승률 이상이 되게(두배님 12-31)

    def balance(self, pool, final, units=5):
        """1부대에 몰아주지 않고 장수·전법이 겹치지 않는 부대 K개를 고른다: 가장 약한 부대의 승률이 가장 높은 조합(같으면 합이 큰 쪽).
        K=5부터 시작해 가장 약한 부대가 50% 미만이면 4·3·2부대로 줄인다(두배님 12-31). 승률은 고르기용 전투(salt 1)."""
        sel = (final, 1)
        self.evaluate(pool, final, salt=1)
        seen, cands = set(), []
        for u in sorted(pool, key=lambda u: -self.rate(u["score"][sel])):
            k = self.key(u)
            if k in seen: continue
            ss = [_nk(t) for ts in u["tac"].values() for t in ts]
            if len(ss) != len(set(ss)) or len(u["heroes"]) != 3: continue
            seen.add(k); cands.append((u, set(u["heroes"]), set(ss), self.rate(u["score"][sel])))
        cands = cands[:60]

        def best_set(K):
            best = [None, -1.0, -1.0]                                      # [고른 것, 가장 약한 승률, 합]
            def go(i, H, S, chosen, total):
                if len(chosen) == K:
                    mn = chosen[-1][3]
                    if mn > best[1] or (mn == best[1] and total > best[2]): best[0], best[1], best[2] = list(chosen), mn, total
                    return
                for j in range(i, len(cands)):
                    c = cands[j]
                    if c[3] <= best[1]: break                              # 승률 순이라 더 내려가면 가장 약한 부대가 나아질 수 없다
                    if len(cands) - j < K - len(chosen): break
                    if H & c[1] or S & c[2]: continue
                    chosen.append(c); go(j + 1, H | c[1], S | c[2], chosen, total + c[3]); chosen.pop()
            go(0, set(), set(), [], 0.0)
            return best
        tried = []
        for K in range(min(units, 5), 1, -1):
            b = best_set(K)
            if b[0] is None: tried.append({"k": K, "min": None}); continue
            tried.append({"k": K, "min": round(b[1], 4)})
            if b[1] >= self.PASS:
                return [c[0] for c in b[0]], {"k": K, "min": round(b[1], 4), "pass": True, "tried": tried}
        b = best_set(2) if len(cands) >= 2 else [None]
        if b[0] is None: b = [[cands[0]] if cands else [], cands[0][3] if cands else 0]
        return [c[0] for c in b[0]], {"k": len(b[0]), "min": round(b[1], 4) if b[0] else None, "pass": False, "tried": tried}

    @staticmethod
    def grade(r): return "S" if r >= .85 else "A" if r >= .7 else "B" if r >= .55 else "C" if r >= .4 else "D"

    def evaluation(self, per, det=None):
        """종합 능력 평가: 승률·안정성(가장 약한 상대 3덱 평균)·화력(양쪽이 준 피해 중 내 몫)·생존(끝까지 남은 장수 비율)·평균 턴."""
        rates = [p["win"] / p["runs"] for p in per if p["runs"]]
        if not rates: return {}
        low = sorted(rates)[:3]
        ev = {"rate": sum(rates) / len(rates), "stable": sum(low) / len(low), "min": min(rates),
              "grade": self.grade(sum(rates) / len(rates)), "hard": [p["name"] for p in sorted(per, key=lambda p: p["win"] / max(1, p["runs"]))[:3]],
              "easy": [p["name"] for p in sorted(per, key=lambda p: -p["win"] / max(1, p["runs"]))[:3]]}
        ev["easy"] = [n for n in ev["easy"] if n not in ev["hard"]]
        if det:
            mine = sum(h["dealt"] for d in det for h in d["H"] if h["t"] == 0); theirs = sum(h["dealt"] for d in det for h in d["H"] if h["t"] == 1)
            ev["fire"] = mine / (mine + theirs) if mine + theirs else 0
            sv = [h["surv"] for d in det for h in d["H"] if h["t"] == 0]; ev["surv"] = sum(sv) / len(sv) if sv else 0
            ev["turns"] = round(sum(d["turns"] for d in det) / len(det), 1)
            top = {}
            for d in det:
                for h in d["H"]:
                    if h["t"] == 0: top[h["n"]] = top.get(h["n"], 0) + h["dealt"]
            ev["carry"] = max(top, key=top.get) if top else ""
        return ev

    def unit_json(self, u, final, det=None):
        res = u["score"][(final, 2)]
        out = {"heroes": [{"n": h, "nation": self.hd[h].get("nation"), "pos": self.hd[h].get("pos"), "style": self.hd[h].get("style"),
                           "sktype": self.hd[h].get("sktype"), "tactics": u["tac"].get(h, []),
                           **({"troop": (u.get("troop") or {}).get(h)} if (u.get("troop") or {}).get(h) else {})} for h in u["order"]],
               "form": u["form"], "rate": self.rate(res), "win": res["win"], "loss": res["loss"], "draw": res["draw"], "runs": res["runs"],
               "per": [{"name": o["name"], "tier": o["tier"], "win": w, "runs": final * self.sides} for o, w in zip(self.opponents, res["per"])]}
        out["eval"] = self.evaluation(out["per"], det)
        if det:
            st = (det[0].get("stats") or [[]])[0]
            out["stats"] = [{"n": x["n"], "add": x["add"], "auto": x["auto"], "b": x["b"], "stone": self.stone.get(x["n"], 0)} for x in st]
            out["battles"] = [{"name": o["name"], "tier": o["tier"], "form": o["form"], **d} for o, d in zip(self.opponents, det)]
        if u.get("from_known"): out["from_known"] = True
        if "rule" in u:
            r = u["rule"]; out.update(rule_rate=self.rate(r["score"][(final, 2)]), rule_tactics=r["tac"], rule_form=r["form"], changed=self.key(r) != self.key(u))
        if "deck" in u: out["deck"] = u["deck"]
        return out

    def report_data(self, plan, stages, hscore, baseline, final, secs, det=None):
        det = det or []
        return {"season": self.season, "owned": {"heroes": len(self.heroes), "tactics": len(self.tactics), "skipped": self.skipped,
                                                 "not_used": self.not_used, "no_stats": self.no_stats,
                                                 "later_heroes": len(self.later), "later_tactics": len(self.later_tactics)},
                "opponents_wanted": self.opponents_wanted,
                "opponents": [{"name": o["name"], "tier": o["tier"], "form": o["form"], "team": [{"n": x["n"], "sk": x["sk"], "plan": x["x"].get("plan", "")} for x in o["team"]]} for o in self.opponents],
                "search_opponents": self.n_search,
                "units": sorted(({**self.unit_json(u, final, det[i - 1] if i - 1 < len(det) else None), "pick": i} for i, u in enumerate(plan, 1)), key=lambda x: -x["rate"]), "stages": stages,
                "hero_rank": sorted(({"n": h, "rate": r} for h, r in hscore.items()), key=lambda x: -x["rate"]),
                "baseline": {**{k: v for k, v in baseline.items() if k != "units"}, "units": [self.unit_json(u, final) for u in baseline.get("units", [])]},
                "battles": self.battles, "seconds": round(secs, 1), "final_runs": final * self.sides * len(self.opponents)}


def render_md(d, level=1):
    pct = lambda x: f"{x * 100:.1f}%"
    o = d["owned"]
    L = [f"{'#' * level} 보유 장수·전법 전수 분석 — 추천 5부대 (시즌 {d['season']})", "",
         f"- 시즌 조건: 시즌 {d['season']} 이하에 나온 장수·전법만 쓰고, 상대는 시즌 {d['season']} 티어덱입니다" +
         (f" (시즌 {d['season'] + 1} 이후라 뺀 보유 장수 {o.get('later_heroes', 0)}명·전법 {o.get('later_tactics', 0)}개)" if o.get('later_heroes') or o.get('later_tactics') else ""),
         f"- 겨룬 보유: 장수 {o['heroes']}명 · 전법 {o['tactics']}개" + (f" (실전 미사용 제외: {', '.join(o.get('not_used', []))})" if o.get('not_used') else "")]
    if o.get("no_stats"):
        L.append(f"- ⚠ 능력치 데이터가 없어 겨루지 못한 장수 {len(o['no_stats'])}명: {', '.join(o['no_stats'])} (tier_template.html 장수 데이터에 무력·지력·통솔이 비어 있음)")
    if len(d["opponents"]) < d.get("opponents_wanted", len(d["opponents"])):
        L.append(f"- ⚠ 장수 능력치·전법 데이터가 갖춰진 상대 티어덱이 {len(d['opponents'])}개뿐이라(요청 {d['opponents_wanted']}개) 승률의 신뢰도가 낮습니다")
    L += [
         f"- 상대: 시즌 티어 순 상위 {len(d['opponents'])}덱 — " + ", ".join(x["name"] for x in d["opponents"]),
         f"- 부대 승률: 상대마다 {d['final_runs'] // len(d['opponents'])}회, 고르는 데 쓰지 않은 새 전투로 다시 잰 값 · 무승부는 승리 아님",
         f"- 부대는 승률 순입니다. 한 부대가 쓴 장수·전법은 다른 부대에서 쓰지 않습니다 · 총 모의 전투 {d['battles']:,}회 · {d['seconds']:.0f}초", ""]
    for i, u in enumerate(d["units"], 1):
        L.append(f"{'#' * (level + 1)} {i}부대 — {' · '.join(h['n'] for h in u['heroes'])} ({u['form'] or '진형 없음'}) · 모의 승률 {pct(u['rate'])}")
        changed = u.get("changed")
        if "rule_rate" in u:
            if changed:
                L.append(f"기존 규칙으로 고른 전법·진형이면 {pct(u['rule_rate'])} → 전수 비교로 바꾼 뒤 {pct(u['rate'])} ({(u['rate'] - u['rule_rate']) * 100:+.1f}%p)")
            else:
                L.append("기존 규칙으로 고른 전법·진형보다 더 나은 조합을 찾지 못해 그대로 썼습니다.")
        rt = u.get("rule_tactics") or {}
        L.append("")
        if changed:
            L.append("| 위치 | 장수 | 진영·병과·스킬 | 전법 | 기존 규칙 전법 |"); L.append("|---|---|---|---|---|")
        else:
            L.append("| 위치 | 장수 | 진영·병과·스킬 | 전법 |"); L.append("|---|---|---|---|")
        for k, h in enumerate(u["heroes"]):
            row = f"| {'전열' if k == 0 else '후열'} | {h['n']} | {h['nation']} · {h['style']} · {h['sktype']} | {' · '.join(h['tactics']) or '-'} |"
            if changed: row += f" {' · '.join(rt.get(h['n'], [])) or '-'} |"
            L.append(row)
        if changed and u.get("rule_form") != u["form"]: L.append(f"\n진형: 기존 규칙 {u.get('rule_form') or '없음'} → {u['form'] or '없음'}")
        L.append(""); L.append("상대별 승률: " + ", ".join(f"{p['name']} {p['win'] * 100 // p['runs']}%" for p in u["per"])); L.append("")
    b = d.get("baseline") or {}
    if b.get("units"):
        avg = lambda us: sum(u["rate"] for u in us) / len(us) if us else 0
        L += [f"{'#' * (level + 1)} 기존 `/추천`과 비교 (같은 보유 목록·같은 평가)", "",
              f"기존 방식(티어덱 후보 {b.get('candidates', 0)}개 중 선택) 5부대 평균 {pct(avg(b['units']))} → 전수 분석 평균 {pct(avg(d['units']))}", ""]
        for i, u in enumerate(b["units"], 1):
            L.append(f"- 기존 {i}부대 {u.get('deck', '')}: {' · '.join(h['n'] for h in u['heroes'])} — {pct(u['rate'])}")
        L.append("")
    elif b.get("error"):
        L += [f"기존 `/추천` 비교 실패: {b['error']}", ""]
    if d.get("hero_rank"):
        L += [f"{'#' * (level + 1)} 장수별 평균 모의 승률 (1단계 장수 비교, 상위 15명)", ""]
        L += [f"{i}. {h['n']} {pct(h['rate'])}" for i, h in enumerate(d["hero_rank"][:15], 1)] + [""]
    if level == 1: L += [NOTE]
    return "\n".join(L) + "\n"


NOTE = "> 브라우저 전투 엔진(BETA)의 근사 결과이며 실제 게임 승률을 보장하지 않습니다. 장비·병법·병종은 양쪽 모두 티어덱 칸(장비 칸이 비면 추천 장비)대로 넣었습니다."
SEASONS = (1, 2, 3)


def parse_seasons(text):
    """'2' · '1,3' · 'all' → [시즌, …]"""
    t = str(text).strip().lower()
    if t in ("all", "전체", "*"): return list(SEASONS)
    out = []
    for x in re.split(r"[,\s]+", t):
        if not x: continue
        if not x.isdigit() or int(x) not in SEASONS: raise ValueError(f"시즌은 {', '.join(map(str, SEASONS))} 또는 all 입니다: {x}")
        if int(x) not in out: out.append(int(x))
    if not out: raise ValueError("시즌을 하나 이상 고르세요.")
    return out


def avg_rate(us): return sum(u["rate"] for u in us) / len(us) if us else 0.0


def render_seasons(ds):
    """시즌별 결과를 한 문서로: 요약표 + 시즌마다 상세."""
    pct = lambda x: f"{x * 100:.1f}%"
    L = ["# 보유 장수·전법 전수 분석 — 시즌별 추천 5부대", "",
         "시즌마다 그 시즌 이하에 나온 장수·전법만 쓰고, 그 시즌 티어덱 상위 덱을 상대로 겨뤘습니다.", "",
         "| 시즌 | 겨룬 장수·전법 | 상대 덱 | 전수 분석 5부대 평균 | 기존 /추천 평균 | 1위 부대 |", "|---|---|---|---|---|---|"]
    for d in ds:
        if d.get("error"):
            L.append(f"| {d['season']} | - | - | 분석 못 함: {d['error']} | - | - |"); continue
        b = (d.get("baseline") or {}).get("units") or []
        top = d["units"][0] if d["units"] else None
        L.append(f"| {d['season']} | {d['owned']['heroes']}명 · {d['owned']['tactics']}개 | {len(d['opponents'])}개 | {pct(avg_rate(d['units']))} | "
                 f"{pct(avg_rate(b)) if b else '-'} | {(' · '.join(h['n'] for h in top['heroes']) + ' ' + pct(top['rate'])) if top else '-'} |")
    L.append("")
    for d in ds:
        if not d.get("error"): L.append(render_md(d, level=2))
    L.append(NOTE)
    return "\n".join(L) + "\n"


def main(argv=None):
    p = argparse.ArgumentParser(description="보유 장수·전법을 전부 비교해 최상의 5부대를 추천합니다.")
    p.add_argument("--owned", help="보유 목록 JSON (없으면 시즌 장수·전법을 모두 보유했다고 가정)")
    p.add_argument("--season", default="2", help="시즌 조건: 1 · 2 · 3 · 1,2 · all(시즌마다 따로 분석)")
    p.add_argument("--units", type=int, default=5)
    p.add_argument("--opponents", type=int, default=8, help="겨룰 상위 티어덱 수 (웹 추천과 같은 기본 8)")
    p.add_argument("--workers", type=int, default=None)
    p.add_argument("--quick", type=int, default=4, help="1·2단계 한쪽 배치당 전투 수")
    p.add_argument("--opt-battles", type=int, default=4, help="3단계(전법 최적화) 한쪽 배치당 전투 수")
    p.add_argument("--final", type=int, default=50, help="최종 평가 한쪽 배치당 전투 수 (50 → 상대당 100회)")
    p.add_argument("--shortlist", type=int, default=18, help="조합 전수 비교에 남길 상위 장수 수")
    p.add_argument("--top", type=int, default=8, help="1부대에서 전법까지 최적화할 상위 조합 수")
    p.add_argument("--out", help="결과 파일 이름(확장자 제외). .json과 .md를 저장")
    p.add_argument("--pdf", help="과제·발표용 보고서 PDF도 만들기 (예: 보고서.pdf, deck_report.py 사용)")
    p.add_argument("--author", help="보고서 표지에 넣을 이름·학번")
    a = p.parse_args(argv)
    try: seasons = parse_seasons(a.season)
    except ValueError as e: p.error(str(e))
    owned = json.loads(Path(a.owned).read_text("utf-8")) if a.owned else None
    ds = []
    for season in seasons:
        try:
            an = Analyzer(season, owned, a.opponents, a.workers)
            print(f"[시즌 {season}] 보유 장수 {len(an.heroes)}명 · 전법 {len(an.tactics)}개 · 상대 {len(an.opponents)}덱 · 작업자 {an.workers}개", file=sys.stderr)
            ds.append(an.run(units=a.units, quick=a.quick, opt_battles=a.opt_battles, final=a.final, shortlist=a.shortlist,
                             top_first=a.top, top_next=max(2, a.top * 3 // 4)))
        except RuntimeError as e:                    # 상대 데이터가 없는 시즌 등: 그 시즌만 건너뛰고 나머지는 계속
            if len(seasons) == 1: raise
            print(f"[시즌 {season}] 건너뜀: {e}", file=sys.stderr); ds.append({"season": season, "error": str(e)})
    if len(seasons) == 1: data, md = ds[0], render_md(ds[0])
    else: data, md = {"seasons": ds}, render_seasons(ds)
    if a.out:
        Path(a.out + ".json").write_text(json.dumps(data, ensure_ascii=False, indent=1), "utf-8")
        Path(a.out + ".md").write_text(md, "utf-8")
    print(md)
    if a.pdf:
        import deck_report
        args = [a.out + ".json"] if a.out else None
        if not args:
            tmp = Path(a.pdf).with_suffix(".json"); tmp.write_text(json.dumps(data, ensure_ascii=False), "utf-8"); args = [str(tmp)]
        rc = deck_report.main(args + ["--pdf", a.pdf] + (["--author", a.author] if a.author else []))
        if rc: sys.exit(rc)


if __name__ == "__main__":
    main()
