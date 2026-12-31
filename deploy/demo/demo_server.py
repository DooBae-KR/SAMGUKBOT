"""덱 전수 분석 데모 서버 — 실제 봇·디스코드·DB 없이 /opt 페이지, 이용권, 결제, 분석 흐름을 눌러 보는 용도.

- 사람 구분: 브라우저 쿠키(demo_uid). 데이터는 메모리에만 있어 서버가 다시 켜지면 처음으로 돌아간다.
- 결제: 페이앱 값(PAYAPP_USERID·PAYAPP_LINKKEY·PAYAPP_LINKVAL)이 없으면 '테스트 결제'(돈 안 나감)로 이용권을 넣는다.
  값을 넣으면 진짜 결제창이 뜨고 결제통보(/api/opt/payapp)로 이용권이 들어온다(실제로 돈이 나감).
- 분석: Cloud Run 대신 이 서버에서 deploy/cloudrun/job.py를 그대로 실행한다. 예시 보유 장수 9명·전법 24개, 3부대, 적은 전투 수로 가볍게.
- /reset: 내 이용권·결과를 지우고 무료 1회부터 다시.
실행: python deploy/demo/demo_server.py  (PORT 기본 8080, PUBLIC_URL 은 페이앱 결제 때만 필요)
"""
import json
import os
import secrets
import subprocess
import sys
import threading
import urllib.parse
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
import deck_optimizer as D  # noqa: E402
import opt_service as O     # noqa: E402

PORT = int(os.environ.get("PORT", "8080"))
PUBLIC_URL = (os.environ.get("PUBLIC_URL") or os.environ.get("RENDER_EXTERNAL_URL") or f"http://127.0.0.1:{PORT}").rstrip("/")
GAME = D.load_game()
SEASONS = [s for s in (1, 2, 3, 5) if GAME.get(f"S{s}")]
LIGHT = {"quick": 2, "opt_battles": 2, "final": 10, "shortlist": 9, "top_first": 3, "top_next": 2}
LOCK = threading.Lock()
PASSES, ORDERS, JOBS = {}, {}, {}


def demo_owned(season):
    """시즌 티어덱 상위 덱에 나오는 장수부터 9명, 전법 24개(데모용 예시 보유 목록)."""
    hd, skd = GAME["SD"]["HD"], GAME["SD"]["SKD"]
    ok = lambda h: h in hd and hd[h].get("season", 1) <= season and isinstance(hd[h].get("st"), list) and h not in D.NOT_USED
    hs = []
    for d in D.season_decks(GAME, season):
        for h in d.get("heroes", []):
            n = h.split("/")[0]
            if ok(n) and n not in hs: hs.append(n)
    hs += [h for h in hd if ok(h) and h not in hs]
    ts = [t for t in skd if skd[t].get("season", 1) <= season]
    return {"heroes": hs[:9], "tactics": ts[:24]}


def state(uid):
    O.expire(JOBS, PASSES)
    mine = sorted(((k, j) for k, j in JOBS.items() if j["did"] == uid), key=lambda x: -x[1].get("created", 0))[:O.KEEP_JOBS]
    return {"ok": True, "pass": O.view(PASSES.get(uid)), "jobs": [O.job_view(k, j) for k, j in mine]}


def launch(jid):
    env = {**os.environ, "OPT_JOB_ID": jid, "OPT_JOB_TOKEN": O.job_token(jid), "OPT_BOT_URL": f"http://127.0.0.1:{PORT}", "OPT_SRC_DIR": str(ROOT)}
    subprocess.Popen([sys.executable, str(ROOT / "deploy" / "cloudrun" / "job.py")], env=env)


def page(uid):
    conf = O.payapp_conf()
    boot = {"t": "demo", "acct": "", "seasons": SEASONS, "season": SEASONS[-1], "live": conf["live"], "ready": True, "owner": not conf["live"],
            "products": [{"id": k, "name": v["name"], "price": v["price"], "credits": v.get("credits", 0), "days": v.get("days", 0)} for k, v in O.PRODUCTS.items()],
            "period_runs": O.PERIOD_RUNS}
    html = (ROOT / "opt_template.html").read_text("utf-8").replace("/*__BOOT__*/null", json.dumps(boot, ensure_ascii=False).replace("</", "<\\/"))
    note = ("테스트 결제는 돈이 나가지 않아요." if not conf["live"] else "페이앱 값이 들어 있어 실제로 결제돼요.")
    banner = ('<p style="background:#F5ECDD;color:#7a4f10;border-radius:10px;padding:10px 12px;margin:0 0 14px;font-size:14px">'
              f'<b>데모 서버</b> · 예시 보유 장수 9명·전법 24개로 3부대만 가볍게 분석해요(1~3분). {note} '
              '<a href="/reset" style="color:inherit">처음부터 다시</a></p>')
    return html.replace('<h1>덱 전수 분석</h1>', banner + '<h1>덱 전수 분석</h1>', 1)


class H(BaseHTTPRequestHandler):
    def log_message(self, fmt, *a): sys.stderr.write("%s %s\n" % (self.command, self.path))

    def uid(self):
        c = SimpleCookie(self.headers.get("Cookie") or "")
        v = c.get("demo_uid")
        return v.value if v and v.value.isdigit() else None

    def send(self, code, body, ctype="application/json; charset=utf-8", headers=None):
        b = body if isinstance(body, bytes) else (json.dumps(body, ensure_ascii=False) if not isinstance(body, str) else body).encode()
        self.send_response(code); self.send_header("Content-Type", ctype); self.send_header("Content-Length", str(len(b))); self.send_header("Cache-Control", "no-store")
        for k, v in (headers or {}).items(): self.send_header(k, v)
        self.end_headers(); self.wfile.write(b)

    def body(self):
        n = int(self.headers.get("Content-Length") or 0)
        return self.rfile.read(n) if n else b""

    def do_GET(self):
        path = urllib.parse.urlsplit(self.path).path
        if path == "/health": return self.send(200, "ok", "text/plain")
        if path in ("/", ""): return self.send(302, "", "text/plain", {"Location": "/opt"})
        if path == "/reset":
            u = self.uid()
            if u:
                with LOCK:
                    PASSES.pop(u, None)
                    for k in [k for k, j in JOBS.items() if j["did"] == u]: JOBS.pop(k, None)
            return self.send(302, "", "text/plain", {"Location": "/opt"})
        if path == "/opt":
            u = self.uid() or str(secrets.randbelow(10 ** 12) + 10 ** 11)
            return self.send(200, page(u), "text/html; charset=utf-8", {"Set-Cookie": f"demo_uid={u}; Path=/; Max-Age=2592000; SameSite=Lax; HttpOnly"})
        if path.startswith("/api/opt/job/"): return self.job(path.rsplit("/", 1)[1], None)
        return self.send(404, {"ok": False, "error": "없음"})

    def do_POST(self):
        path = urllib.parse.urlsplit(self.path).path
        if path.startswith("/api/opt/job/"): return self.job(path.rsplit("/", 1)[1], self.body())
        if path == "/api/opt/payapp": return self.payapp()
        if path != "/api/opt": return self.send(404, {"ok": False, "error": "없음"})
        u = self.uid()
        if not u: return self.send(403, {"ok": False, "error": "페이지를 새로고침해 주세요."})
        try: b = json.loads(self.body() or b"{}")
        except ValueError: return self.send(400, {"ok": False, "error": "형식 오류"})
        op = b.get("op"); conf = O.payapp_conf()
        with LOCK:
            if op == "state": return self.send(200, state(u))
            if op == "start":
                season = int(b.get("season") or 0)
                if season not in SEASONS: return self.send(400, {"ok": False, "error": "시즌을 골라 주세요."})
                if any(j["did"] == u and j["status"] in ("queued", "running") for j in JOBS.values()): return self.send(409, {"ok": False, "error": "이미 분석 중이에요."})
                if len(O.running(JOBS)) >= O.MAX_RUNNING: return self.send(409, {"ok": False, "error": "지금 분석하는 사람이 많아요. 몇 분 뒤에 다시 눌러 주세요."})
                p, src = O.consume(PASSES.get(u))
                if not src: return self.send(402, {"ok": False, "code": "pass", "error": "무료 1회를 이미 쓰셨어요. 이용권을 사면 계속 분석할 수 있어요."})
                PASSES[u] = p; jid = O.new_job_id(1)
                JOBS[jid] = {"did": u, "season": season, "status": "queued", "src": src, "created": O.now(), "owned": demo_owned(season), "progress": "분석 서버를 켜는 중"}
                launch(jid)
                return self.send(200, state(u))
            if op == "buy":
                prod = b.get("product")
                if prod not in O.PRODUCTS: return self.send(400, {"ok": False, "error": "상품을 골라 주세요."})
                oid = O.new_order_id(1); pd = O.PRODUCTS[prod]
                ORDERS[oid] = {"did": u, "product": prod, "amount": pd["price"], "status": "READY", "created": O.now()}
                out = {"ok": True, "order": oid, "goodname": f"삼국지봇 덱 전수 분석 {pd['name']}", "price": pd["price"], "test": not conf["live"]}
                if conf["live"]:
                    out["payapp"] = {"userid": conf["userid"], "shopname": conf["shopname"], "feedbackurl": f"{PUBLIC_URL}/api/opt/payapp",
                                     "returnurl": f"{PUBLIC_URL}/opt", "var1": oid, "var2": f"{u}|{prod}"}
                return self.send(200, out)
            if op == "testpay":
                o = ORDERS.get(str(b.get("order") or ""))
                if conf["live"] or not o or o["did"] != u: return self.send(403, {"ok": False, "error": "권한 없음"})
                if o["status"] != "PAID":
                    o.update(status="PAID", paid=O.now(), test=True); PASSES[u] = O.grant(PASSES.get(u), o["product"], order_id=b.get("order"))
                return self.send(200, state(u))
        return self.send(400, {"ok": False, "error": "잘못된 요청"})

    def job(self, jid, raw):
        if not O.check_token(jid, self.headers.get("X-Opt-Token")): return self.send(403, {"ok": False, "error": "권한 없음"})
        with LOCK:
            j = JOBS.get(jid)
            if not j or j["status"] not in ("queued", "running"): return self.send(404, {"ok": False, "error": "끝났거나 없는 작업"})
            if raw is None:
                j.update(status="running", started=O.now(), progress="장수 조합을 겨루는 중"); s = j["season"]
                return self.send(200, {"ok": True, "ref": "local", "season": s, "units": 3, "opponents": 6, "owned": j["owned"], "params": LIGHT,
                                       "game": {"SD": GAME["SD"], f"S{s}": D.season_decks(GAME, s)}})
            try: b = json.loads(raw)
            except ValueError: return self.send(400, {"ok": False})
            t = O.now()
            if "result" in b:
                r = O.slim_result(b["result"])
                if r and r.get("units"): j.update(status="done", result=r, finished=t, progress="")
                else: j.update(status="failed", error="결과가 비어 있어요. 이용권은 돌려드렸어요.", finished=t); PASSES[j["did"]] = O.refund(PASSES.get(j["did"]), j["src"], t)
            elif "error" in b:
                j.update(status="failed", error=str(b["error"])[:300] + " 이용권은 돌려드렸어요.", finished=t); PASSES[j["did"]] = O.refund(PASSES.get(j["did"]), j["src"], t)
            else: j["progress"] = str(b.get("progress") or "")[:120]
            if j["status"] in ("done", "failed"): j.pop("owned", None); O.trim_jobs(JOBS, j["did"])
        return self.send(200, {"ok": True})

    def payapp(self):
        f = {k: v[0] for k, v in urllib.parse.parse_qs(self.body().decode("utf-8", "replace")).items()}
        chk = O.check_feedback(f, O.payapp_conf())
        if chk == "auth": return self.send(403, "FAIL", "text/plain")
        if chk == "ok":
            with LOCK: print("결제통보:", O.apply_feedback(ORDERS, PASSES, f), file=sys.stderr)
        return self.send(200, "SUCCESS", "text/plain")


if __name__ == "__main__":
    print(f"데모 서버: http://0.0.0.0:{PORT}/opt", file=sys.stderr)
    ThreadingHTTPServer(("0.0.0.0", PORT), H).serve_forever()
