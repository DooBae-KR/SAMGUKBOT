"""덱 전수 분석 이용권·결제·작업 상태 (봇 웹서버용, 순수 로직).

- 이용권: 1인당 1회 무료 → 정기권(한달권·1년권, 기간 안에서 30일마다 OPT_PERIOD_RUNS회) → 횟수권(10회권) 순서로 쓴다.
- 결제: 페이앱(feedbackurl 결제통보). 결제 확정은 통보에서만 한다(userid·연동 KEY·연동 VALUE, 결제 KEY가 있으면 hash, 금액 확인).
- 작업: 봇이 Cloud Run 작업(deploy/cloudrun)을 실행하고, 작업은 봇에서 입력을 받아 분석한 뒤 결과를 봇에 돌려준다.
  작업 토큰은 OPT_SECRET으로 만든 HMAC이라 작업 번호를 아는 것만으로는 결과를 넣을 수 없다.
저장 형식(봇의 store_get/store_set, 서버별):
  opt_pass  {did: {"free": bool, "credits": int, "plan": "m1"|"y1", "start": ts, "until": ts, "pidx": int, "pused": int, "log": [...]}}
  opt_order {order_id: {"did", "product", "amount", "status": READY|PAID|CANCELLED|AMOUNT_MISMATCH, "created", "paid", "mul_no"}}
  opt_job   {job_id: {"did", "season", "status": queued|running|done|failed, "src", "created", "started", "finished", "progress", "result", "error"}}
"""
from __future__ import annotations

import hashlib
import hmac
import os
import secrets
import time

DAY = 86400
PERIOD = 30 * DAY
PERIOD_RUNS = int(os.environ.get("OPT_PERIOD_RUNS", "100"))     # 정기권: 30일마다 쓸 수 있는 횟수
JOB_TIMEOUT = int(os.environ.get("OPT_JOB_TIMEOUT", str(60 * 60)))   # 결과가 이 시간 안에 안 오면 실패 처리하고 이용권을 돌려준다
MAX_RUNNING = int(os.environ.get("OPT_MAX_RUNNING", "3"))          # 동시에 도는 분석 수(전체)
KEEP_JOBS = 3                                                       # 사람마다 남겨 둘 결과 수

PRODUCTS = {
    "c10": {"name": "10회권", "price": 1900, "credits": 10},
    "m1": {"name": "한달권", "price": 9900, "days": 30},
    "y1": {"name": "1년권", "price": 79000, "days": 365},
}
FINAL_CANCEL = (8, 32, 9, 64, 70, 71)      # 페이앱 취소·환불 상태


def now(): return int(time.time())


# ---------------- 이용권 ----------------
OPEN_FREE = os.environ.get("OPT_FREE", "1").strip() not in ("0", "false", "off", "")   # 테스트 기간: 이용권 없이 누구나 무료(두배님 12-31). 환경변수 OPT_FREE=0 이면 다시 유료


def new_pass(): return {"free": False, "credits": 0, "plan": "", "start": 0, "until": 0, "pidx": -1, "pused": 0, "log": []}


def _norm(p):
    q = new_pass(); q.update(p or {}); return q


def _period(p, t):
    """정기권 시작부터 30일 단위 번호. 바뀌면 사용 횟수를 0으로."""
    i = (t - p["start"]) // PERIOD if p["start"] else 0
    if i != p["pidx"]: p["pidx"], p["pused"] = i, 0


def view(p, t=None):
    t = t or now(); p = _norm(p)
    sub = p["until"] > t
    if sub: _period(p, t)
    return {"free": not p["free"], "credits": p["credits"], "plan": PRODUCTS.get(p["plan"], {}).get("name", "") if sub else "",
            "until": p["until"] if sub else 0, "left": max(0, PERIOD_RUNS - p["pused"]) if sub else 0,
            "reset": p["start"] + (p["pidx"] + 1) * PERIOD if sub else 0, "period_runs": PERIOD_RUNS, "open": OPEN_FREE}


def can_use(p, t=None):
    v = view(p, t); return OPEN_FREE or v["free"] or v["left"] > 0 or v["credits"] > 0


def consume(p, t=None):
    """이용권 1회를 쓴다. → (바뀐 이용권, 쓴 종류 'free'|'sub'|'credit') 또는 (그대로, None)."""
    t = t or now(); p = _norm(p)
    if OPEN_FREE: return p, "open"                   # 테스트 기간: 아무것도 쓰지 않는다
    if not p["free"]:
        p["free"] = True; return p, "free"
    if p["until"] > t:
        _period(p, t)
        if p["pused"] < PERIOD_RUNS:
            p["pused"] += 1; return p, "sub"
    if p["credits"] > 0:
        p["credits"] -= 1; return p, "credit"
    return p, None


def refund(p, src, t=None):
    """분석이 실패하면 쓴 이용권을 돌려준다."""
    t = t or now(); p = _norm(p)
    if src == "free": p["free"] = False
    elif src == "sub" and p["until"] > t: _period(p, t); p["pused"] = max(0, p["pused"] - 1)
    elif src == "credit": p["credits"] += 1
    return p


def grant(p, product, t=None, order_id=""):
    """결제된 상품을 넣는다. 정기권은 남은 기간 뒤에 이어 붙인다."""
    t = t or now(); p = _norm(p); pr = PRODUCTS[product]
    if "credits" in pr: p["credits"] += pr["credits"]
    else:
        if p["until"] > t:
            p["until"] += pr["days"] * DAY
            if product == "y1": p["plan"] = "y1"
        else:
            p.update(plan=product, start=t, until=t + pr["days"] * DAY, pidx=-1, pused=0)
    p["log"] = (p["log"] + [{"t": t, "add": product, "order": order_id}])[-30:]
    return p


def revoke(p, product, t=None, order_id=""):
    """결제가 취소되면 넣었던 만큼 뺀다(이미 쓴 횟수는 남은 만큼만)."""
    t = t or now(); p = _norm(p); pr = PRODUCTS[product]
    if "credits" in pr: p["credits"] = max(0, p["credits"] - pr["credits"])
    else: p["until"] = max(t, p["until"] - pr["days"] * DAY) if p["until"] > t else p["until"]
    p["log"] = (p["log"] + [{"t": t, "cancel": product, "order": order_id}])[-30:]
    return p


# ---------------- 결제(페이앱) ----------------
def new_order_id(gid): return f"opt_{int(gid)}_{secrets.token_urlsafe(12)}"


def order_gid(order_id):
    parts = str(order_id or "").split("_", 2)          # 뒤쪽 무작위 부분(token_urlsafe)에도 '_'가 들어갈 수 있다
    return int(parts[1]) if len(parts) == 3 and parts[0] == "opt" and parts[1].isdigit() and parts[2] else None


def payapp_conf(env=None):
    e = env if env is not None else os.environ
    c = {k: (e.get("PAYAPP_" + k.upper()) or "").strip() for k in ("userid", "linkkey", "linkval", "requestkey")}
    c["shopname"] = (e.get("PAYAPP_SHOPNAME") or "삼국지봇").strip()
    c["live"] = bool(c["userid"] and c["linkkey"] and c["linkval"])
    return c


def _eq(a, b): return hmac.compare_digest(str(a or "").encode(), str(b or "").encode())


def check_feedback(f, conf):
    """결제통보 검증. → 'ok' | 'skip'(중간 상태, SUCCESS만 답함) | 'auth'(거절)."""
    if not conf["live"]: return "auth"
    if not (_eq(f.get("userid"), conf["userid"]) and _eq(f.get("linkkey"), conf["linkkey"]) and _eq(f.get("linkval"), conf["linkval"])): return "auth"
    try: state = int(f.get("pay_state") or 0)
    except ValueError: return "auth"
    if state != 4 and state not in FINAL_CANCEL: return "skip"
    if conf["requestkey"]:
        expect = hashlib.sha256((str(f.get("userid")) + str(f.get("responsedate") or "") + conf["requestkey"]).encode()).hexdigest()
        if not _eq(str(f.get("hash") or "").lower(), expect): return "auth"
    return "ok"


def apply_feedback(orders, passes, f, t=None):
    """검증된 결제통보를 주문·이용권에 반영. → 알림 문구(로그용). orders·passes는 그 자리에서 바뀐다."""
    t = t or now(); oid = str(f.get("var1") or ""); o = orders.get(oid)
    if not o:
        # 주문 기록이 없어졌으면(재시작 등) var2(did|상품)로 되살린다. 금액은 상품표와 다시 맞춘다.
        did, _, prod = str(f.get("var2") or "").partition("|")
        if prod not in PRODUCTS or not did.isdigit() or order_gid(oid) is None: return "주문 없음"
        o = orders[oid] = {"did": did, "product": prod, "amount": PRODUCTS[prod]["price"], "status": "READY", "created": t, "restored": True}
    state = int(f.get("pay_state") or 0); mul = str(f.get("mul_no") or "")
    if state == 4:
        if int(float(f.get("price") or -1)) != o["amount"]:
            o["status"] = "AMOUNT_MISMATCH"; return "금액 불일치"
        if o["status"] == "PAID": return "이미 처리"
        o.update(status="PAID", paid=t, mul_no=mul)
        passes[o["did"]] = grant(passes.get(o["did"]), o["product"], t, oid)
        return "결제 완료"
    if o["status"] == "PAID" and (not o.get("mul_no") or o["mul_no"] == mul):
        o.update(status="CANCELLED", cancelled=t)
        passes[o["did"]] = revoke(passes.get(o["did"]), o["product"], t, oid)
        return "결제 취소"
    return "변경 없음"


def trim_orders(orders, keep=500):
    for k in sorted(orders, key=lambda k: orders[k].get("created", 0))[:-keep]: orders.pop(k, None)


# ---------------- 작업 ----------------
def secret():
    s = os.environ.get("OPT_SECRET") or os.environ.get("WEB_KEY") or ""
    return s.encode() or b"samgukbot-opt-dev"


def new_job_id(gid): return f"{int(gid)}-{secrets.token_hex(8)}"


def job_gid(job_id):
    g = str(job_id or "").split("-")[0]
    return int(g) if g.isdigit() else None


def job_token(job_id): return hmac.new(secret(), ("opt-job:" + str(job_id)).encode(), hashlib.sha256).hexdigest()[:40]


def check_token(job_id, tok): return bool(job_id) and _eq(tok, job_token(job_id))


def running(jobs, t=None):
    t = t or now()
    return [k for k, j in jobs.items() if j["status"] in ("queued", "running") and t - j.get("created", t) < JOB_TIMEOUT]


def expire(jobs, passes, t=None):
    """결과가 오지 않은 작업을 실패로 바꾸고 이용권을 돌려준다. → 바뀐 수."""
    t = t or now(); n = 0
    for j in jobs.values():
        if j["status"] in ("queued", "running") and t - j.get("created", t) >= JOB_TIMEOUT:
            j.update(status="failed", error="시간 안에 결과가 오지 않았어요. 이용권은 돌려드렸어요.", finished=t)
            passes[j["did"]] = refund(passes.get(j["did"]), j.get("src"), t); n += 1
    return n


def trim_jobs(jobs, did):
    mine = sorted((k for k, j in jobs.items() if j["did"] == did and j["status"] in ("done", "failed")), key=lambda k: jobs[k].get("created", 0))
    gone = mine[:-KEEP_JOBS]
    for k in gone: jobs.pop(k, None)
    return gone                                           # 지운 작업 번호(따로 저장한 전보도 비우라고)


def slim_result(r):
    """저장할 결과만 남긴다(전투 수·단계 기록·전보는 뺀다. 전보는 split_detail로 따로 저장)."""
    if not isinstance(r, dict): return None
    keys = ("heroes", "form", "rate", "win", "loss", "draw", "runs", "per", "rule_rate", "changed", "deck", "pick", "eval", "stats", "from_known", "seen")
    keep_u = lambda u: {k: u.get(k) for k in keys if k in u}
    b = r.get("baseline") or {}
    return {"season": r.get("season"), "owned": r.get("owned"), "seconds": r.get("seconds"), "search_opponents": r.get("search_opponents"),
            "opponents": [{"name": o.get("name"), "tier": o.get("tier"), "form": o.get("form"), "team": o.get("team") or []} for o in (r.get("opponents") or [])][:40],
            "units": [keep_u(u) for u in (r.get("units") or [])][:5],
            "baseline": [keep_u(u) for u in (b.get("units") or [])][:5],
            "hero_rank": (r.get("hero_rank") or [])[:15]}


def split_detail(r):
    """추천 부대마다 상대별 전보 목록(slim_result의 units 순서와 같음)."""
    return [list(u.get("battles") or [])[:40] for u in ((r or {}).get("units") or [])[:5]]


# ---------------- 모인 승률 ----------------
# 분석이 끝날 때마다 부대(장수 순서·전법·진형)별 모의 승률만 모은다. 누가 돌렸는지는 남기지 않는다.
# opt_stats {"<시즌>|<진형>|<장수:전법,전법>/…": {"s", "form", "order", "tac", "rate", "runs", "n", "t"}}
STATS_KEEP = 3000


def unit_key(season, u):
    hs = u.get("heroes") or []
    return f"{season}|{u.get('form') or ''}|" + "/".join(f"{h.get('n')}:{','.join(h.get('tactics') or [])}" for h in hs)


def stats_lookup(stats, season, units):
    """다른 분석에서 같은 부대가 나왔으면 그 승률을 붙인다(u['seen'] = {"n": 횟수, "rate": 평균})."""
    for u in units or []:
        x = (stats or {}).get(unit_key(season, u))
        if x and x.get("n"): u["seen"] = {"n": x["n"], "rate": x["rate"]}
    return units


def stats_learn(stats, season, units, t=None):
    """부대 승률을 모은다(전투 수로 가중 평균). stats는 그 자리에서 바뀐다."""
    t = t or now()
    for u in units or []:
        hs = u.get("heroes") or []
        if len(hs) != 3 or not u.get("runs"): continue
        k = unit_key(season, u); x = stats.get(k) or {"s": season, "form": u.get("form") or "", "order": [h.get("n") for h in hs],
                                                     "tac": {h.get("n"): list(h.get("tactics") or []) for h in hs}, "rate": 0.0, "runs": 0, "n": 0}
        runs = int(u["runs"]); tot = x["runs"] + runs
        x["rate"] = (x["rate"] * x["runs"] + float(u.get("rate") or 0) * runs) / tot if tot else 0.0
        x.update(runs=tot, n=x["n"] + 1, t=t); stats[k] = x
    if len(stats) > STATS_KEEP:
        for k in sorted(stats, key=lambda k: (stats[k].get("n", 0), stats[k].get("t", 0)))[:len(stats) - STATS_KEEP]: stats.pop(k, None)
    return stats


def stats_known(stats, season, limit=60):
    """작업에 넘길 이 시즌의 승률 높은 부대."""
    xs = [x for x in (stats or {}).values() if x.get("s") == season]
    return [{"order": x["order"], "tac": x["tac"], "form": x["form"], "rate": round(x["rate"], 4), "runs": x["runs"], "n": x["n"]}
            for x in sorted(xs, key=lambda x: -x["rate"])[:limit]]


def job_view(job_id, j):
    return {"id": job_id, "status": j["status"], "season": j.get("season"), "created": j.get("created"), "finished": j.get("finished"),
            "progress": j.get("progress", ""), "pct": j.get("pct"), "started": j.get("started"), "error": j.get("error", ""), "result": j.get("result") if j["status"] == "done" else None}


# ---------------- 제작자 페이지: 사용량·결제 기록 ----------------
# optuse (본 서버에 하나) {"runs": [{"id", "t", "did", "nm", "gid", "gn", "src", "season", "st", "dur"}], "pays": [{"id", "t", "did", "nm", "gid", "gn", "product", "amount", "st"}]}
USE_KEEP = 5000


def use_add(d, jid, t, did, nm, gid, gn, src, season):
    """분석을 시작할 때 한 줄. 결과가 지워져도 횟수는 남는다."""
    runs = d.setdefault("runs", [])
    runs.append({"id": jid, "t": t, "did": str(did), "nm": str(nm or "")[:40], "gid": str(gid), "gn": str(gn or "")[:60], "src": src or "", "season": season, "st": "run", "dur": 0})
    del runs[:-USE_KEEP]
    return d


def use_end(d, jid, t, status):
    for r in reversed(d.get("runs") or []):
        if r.get("id") == jid:
            if r.get("st") == "run": r.update(st=status, dur=max(0, int(t - (r.get("t") or t))))
            break
    return d


def pay_add(d, oid, t, o, nm, gid, gn, status="PAID"):
    """결제 완료·취소를 한 줄씩(같은 주문·같은 상태는 한 번만)."""
    pays = d.setdefault("pays", [])
    if any(p.get("id") == oid and p.get("st") == status for p in pays): return d
    pays.append({"id": oid, "t": t, "did": str(o.get("did", "")), "nm": str(nm or "")[:40], "gid": str(gid), "gn": str(gn or "")[:60],
                 "product": o.get("product", ""), "amount": int(o.get("amount") or 0), "st": status})
    del pays[:-USE_KEEP]
    return d


def use_view(d, t=None, tz=9 * 3600):
    """기간(오늘·7일·30일·전체)별 분석 횟수·사람 수·결제 건수·금액, 이용권 종류별·서버별 횟수, 최근 결제 20건."""
    t = t or now(); runs = d.get("runs") or []; pays = d.get("pays") or []
    day0 = (t + tz) // DAY * DAY - tz
    cut = {"today": day0, "d7": day0 - 6 * DAY, "d30": day0 - 29 * DAY, "all": 0}
    out = {}
    for k, c in cut.items():
        rs = [r for r in runs if (r.get("t") or 0) >= c]
        ps = [p for p in pays if (p.get("t") or 0) >= c]
        paid = sum(p["amount"] for p in ps if p.get("st") == "PAID"); back = sum(p["amount"] for p in ps if p.get("st") == "CANCELLED")   # 테스트 결제(TEST)는 셈하지 않음
        dn = [r["dur"] for r in rs if r.get("st") == "done" and r.get("dur")]
        out[k] = {"runs": len(rs), "done": sum(1 for r in rs if r.get("st") == "done"), "failed": sum(1 for r in rs if r.get("st") == "failed"),
                  "users": len({r["did"] for r in rs}), "avg": round(sum(dn) / len(dn)) if dn else 0,
                  "pays": sum(1 for p in ps if p.get("st") == "PAID"), "cancels": sum(1 for p in ps if p.get("st") == "CANCELLED"), "amount": paid - back}
    src, srv, prod = {}, {}, {}
    for r in runs:
        src[r.get("src") or "-"] = src.get(r.get("src") or "-", 0) + 1
        s = srv.setdefault(r.get("gid", ""), {"name": r.get("gn", ""), "n": 0}); s["n"] += 1; s["name"] = r.get("gn") or s["name"]
    for p in pays:
        q = prod.setdefault(p.get("product", ""), {"name": PRODUCTS.get(p.get("product"), {}).get("name", p.get("product", "")), "n": 0, "amount": 0})
        if p.get("st") == "PAID": q["n"] += 1; q["amount"] += p["amount"]
        elif p.get("st") == "CANCELLED": q["n"] -= 1; q["amount"] -= p["amount"]
    recent = [{"t": p["t"], "product": PRODUCTS.get(p.get("product"), {}).get("name", p.get("product", "")), "amount": p["amount"], "st": p.get("st"), "nm": p.get("nm", ""), "server": p.get("gn", "")}
              for p in sorted(pays, key=lambda p: -(p.get("t") or 0))[:20]]
    return {"period": out, "src": src, "servers": sorted(srv.values(), key=lambda s: -s["n"])[:20], "products": list(prod.values()), "recent": recent, "free_open": OPEN_FREE}
