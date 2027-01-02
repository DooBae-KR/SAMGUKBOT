"""덱 전수 분석 데모 서버 — 실제 봇·디스코드·DB 없이 /opt 페이지, 이용권, 결제, 분석 흐름을 눌러 보는 용도.

- 사람 구분: 브라우저 쿠키(demo_uid). 데이터는 메모리에만 있어 서버가 다시 켜지면 처음으로 돌아간다.
- 결제: 페이앱 값(PAYAPP_USERID·PAYAPP_LINKKEY·PAYAPP_LINKVAL)이 없으면 '테스트 결제'(돈 안 나감)로 이용권을 넣는다.
  값을 넣으면 진짜 결제창이 뜨고 결제통보(/api/opt/payapp)로 이용권이 들어온다(실제로 돈이 나감).
- 분석: Cloud Run 대신 이 서버에서 deploy/cloudrun/job.py를 그대로 실행한다. 예시 보유 장수 9명·전법 24개, 3부대, 적은 전투 수로 가볍게.
- /reset: 내 이용권·결과를 지우고 무료 1회부터 다시.
실행: python deploy/demo/demo_server.py  (PORT 기본 8080, PUBLIC_URL 은 페이앱 결제 때만 필요)
"""
import ipaddress
import json
import os
import re
import socket
import urllib.request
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
LIGHT = {"quick": 2, "opt_battles": 2, "final": 20, "shortlist": 9, "top_first": 3, "top_next": 2, "detail": 5}
LIGHT_BIG = {"quick": 1, "opt_battles": 1, "final": 20, "shortlist": 7, "appear": 4, "top_first": 1, "top_next": 1, "detail": 4}   # 불러온 보유 목록(장수가 많을 때)
LOCK = threading.Lock()
PASSES, ORDERS, JOBS, OWNED = {}, {}, {}, {}     # OWNED: 사람마다 불러온 보유 목록 {"name", "heroes", "tactics"}
DETAIL, STATS = {}, {}                           # 작업별 전보, 모인 부대 승률(누가 돌렸는지 없이)


def _public_host(host):
    """사설·내부 주소로는 가지 않는다(데모 서버가 남의 내부망을 대신 열지 않게)."""
    try: infos = socket.getaddrinfo(host, 443, proto=socket.IPPROTO_TCP)
    except OSError: return False
    return bool(infos) and all(ipaddress.ip_address(i[4][0]).is_global for i in infos)


def import_owned(link):
    """실제 봇의 /추천 링크(…?t=…)로 그 사람 도감의 보유 장수·전법을 불러온다. 봇의 연무 페이지에 들어 있는 보유 목록을 읽는다."""
    u = urllib.parse.urlsplit(str(link or "").strip())
    q = urllib.parse.parse_qs(u.query); t = (q.get("t") or [""])[0]
    if u.scheme != "https" or not u.hostname or not t: raise ValueError("디스코드 /추천 으로 받은 링크(https://…?t=…)를 그대로 붙여 넣어 주세요.")
    allow = [h.strip().lower() for h in os.environ.get("DEMO_BOT_HOSTS", "").split(",") if h.strip()]
    host = u.hostname.lower()
    if allow and host not in allow: raise ValueError("이 데모가 허용한 봇 주소의 링크가 아니에요.")
    if not _public_host(host): raise ValueError("이 주소는 열 수 없어요.")
    url = f"https://{host}/yeonmu?" + urllib.parse.urlencode({"t": t})
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 samgukbot-opt-demo"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r: html = r.read(6_000_000).decode("utf-8", "replace")
    except Exception: raise ValueError("봇에서 도감을 불러오지 못했어요. 링크가 만료됐으면 /추천 으로 새 링크를 받아 주세요.")
    m = re.search(r"OWN=(\{.*?\});", html)
    if not m: raise ValueError("봇 페이지에서 보유 목록을 찾지 못했어요.")
    own = json.loads(m.group(1))
    hs = [str(x) for x in own.get("h") or []][:400]; ts = [str(x) for x in own.get("s") or []][:600]
    if len(hs) < 3: raise ValueError("도감에 보유 장수가 3명보다 적어요. /추천 페이지에서 보유 장수와 전법을 먼저 체크해 주세요.")
    return {"heroes": hs, "tactics": ts}


def demo_owned(season):
    """시즌 티어덱 상위 덱에 나오는 장수부터 15명, 전법 30개(데모용 예시 보유 목록, 5부대를 채울 만큼)."""
    hd, skd = GAME["SD"]["HD"], GAME["SD"]["SKD"]
    ok = lambda h: h in hd and hd[h].get("season", 1) <= season and isinstance(hd[h].get("st"), list) and h not in D.NOT_USED
    hs = []
    for d in D.season_decks(GAME, season):
        for h in d.get("heroes", []):
            n = h.split("/")[0]
            if ok(n) and n not in hs: hs.append(n)
    hs += [h for h in hd if ok(h) and h not in hs]
    ts = [t for t in skd if skd[t].get("season", 1) <= season]
    return {"heroes": hs[:15], "tactics": ts[:30]}


_PICS = {}


def pic(k, size, name):
    """장수(H)·전법(S) 사진. Pillow가 있으면 봇과 같은 썸네일(reco_img), 없으면 tier_template.html의 원본 그림."""
    try:
        import reco_img
        return reco_img.img_bytes(k, size, name), "image/jpeg"
    except Exception: pass
    if not _PICS:
        import base64
        t = (ROOT / "tier_template.html").read_text("utf-8"); dec = json.JSONDecoder()
        for kind, key in (("HERO", "H"), ("SKI", "S")):
            i = t.index(f"const {kind}=") + len(f"const {kind}="); _PICS[key] = dec.raw_decode(t[i:])[0]
        _PICS["_b64"] = base64
    b = (_PICS.get(k) or {}).get(name)
    if not b: return None, ""
    raw = _PICS["_b64"].b64decode(b.split(",", 1)[-1])
    return raw, "image/png" if raw[:4] == b"\x89PNG" else "image/webp" if raw[8:12] == b"WEBP" else "image/jpeg"


def state(uid):
    O.expire(JOBS, PASSES)
    mine = sorted(((k, j) for k, j in JOBS.items() if j["did"] == uid), key=lambda x: -x[1].get("created", 0))[:O.KEEP_JOBS]
    o = OWNED.get(uid)
    return {"ok": True, "pass": O.view(PASSES.get(uid)), "jobs": [O.job_view(k, j) for k, j in mine],
            "owned": {"heroes": len(o["heroes"]), "tactics": len(o["tactics"])} if o else None}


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
              f'<b>데모 서버</b> · 5부대를 가볍게 분석해요(실제 서비스보다 비교 수가 적어요). 무료 서버라 느려서 예시 장수 15명·전법 30개는 10분 안팎, 내 도감을 불러오면 20분 안팎 걸려요. 화면의 시간은 부대 하나가 끝날 때마다 바뀌어요. {note} '
              '<a href="/reset" style="color:inherit">처음부터 다시</a></p>'
              '<div class="card"><h2>내 도감 불러오기</h2><p class="note" style="margin:0 0 8px">디스코드에서 /추천 으로 받은 링크를 붙여 넣으면 그 도감의 보유 장수·전법으로 분석해요.</p>'
              '<div class="row"><input id="impLink" type="url" placeholder="https://…/reco?t=…" style="flex:1;min-width:220px;font:inherit;padding:9px 10px;border:1px solid var(--bd);border-radius:10px">'
              '<button class="btn" id="impBtn">불러오기</button><button class="btn ghost" id="impClr">예시로 되돌리기</button></div><div class="msg" id="impMsg"></div></div>')
    js = """<script>{const m=document.getElementById('impMsg'),show=o=>{m.className='msg'+(o?' ok':'');m.textContent=o?`불러온 도감: 장수 ${o.heroes}명 · 전법 ${o.tactics}개로 분석해요.`:'지금은 예시 보유 목록(장수 15명·전법 30개)으로 분석해요.'};
const go=async(op,extra)=>{const r=await fetch('/api/opt',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({op,...extra})});const j=await r.json().catch(()=>({}));if(!r.ok||!j.ok)throw new Error(j.error||'잠시 후 다시 시도해 주세요.');return j};
document.getElementById('impBtn').onclick=async e=>{e.target.disabled=true;m.className='msg';m.textContent='불러오는 중…';try{show((await go('import',{link:document.getElementById('impLink').value})).owned)}catch(x){m.className='msg err';m.textContent=x.message}finally{e.target.disabled=false}};
document.getElementById('impClr').onclick=async()=>{try{show((await go('clear_owned')).owned)}catch(x){m.className='msg err';m.textContent=x.message}};
go('state').then(j=>show(j.owned)).catch(()=>{})}</script>"""
    return html.replace('<h1>덱 전수 분석</h1>', banner + '<h1>덱 전수 분석</h1>', 1).replace("</body>", js + "</body>", 1)


class H(BaseHTTPRequestHandler):
    def log_message(self, fmt, *a): sys.stderr.write("%s %s\n" % (self.command, self.path))

    def uid(self):
        c = SimpleCookie(self.headers.get("Cookie") or "")
        v = c.get("demo_uid")
        return v.value if v and v.value.isdigit() else None

    def send(self, code, body, ctype="application/json; charset=utf-8", headers=None):
        b = body if isinstance(body, bytes) else (json.dumps(body, ensure_ascii=False) if not isinstance(body, str) else body).encode()
        self.send_response(code); self.send_header("Content-Type", ctype); self.send_header("Content-Length", str(len(b)))
        if "Cache-Control" not in (headers or {}): self.send_header("Cache-Control", "no-store")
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
                    PASSES.pop(u, None); OWNED.pop(u, None)
                    for k in [k for k, j in JOBS.items() if j["did"] == u]: JOBS.pop(k, None)
            return self.send(302, "", "text/plain", {"Location": "/opt"})
        if path == "/opt":
            u = self.uid() or str(secrets.randbelow(10 ** 12) + 10 ** 11)
            return self.send(200, page(u), "text/html; charset=utf-8", {"Set-Cookie": f"demo_uid={u}; Path=/; Max-Age=2592000; SameSite=Lax; HttpOnly"})
        if path.startswith("/api/opt/job/"): return self.job(path.rsplit("/", 1)[1], None)
        m = re.fullmatch(r"/img/([HS])/(\d+x\d+)/(.+)", path)
        if m:
            raw, ct = pic(m[1], m[2], urllib.parse.unquote(m[3]))
            if not raw: return self.send(404, b"", "text/plain")
            return self.send(200, raw, ct, {"Cache-Control": "public, max-age=86400"})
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
        if op == "import":                                    # 네트워크로 불러오는 동안 다른 요청을 막지 않게 잠금 밖에서
            try: own = import_owned(b.get("link"))
            except ValueError as e: return self.send(400, {"ok": False, "error": str(e)})
            with LOCK: OWNED[u] = own; return self.send(200, state(u))
        with LOCK:
            if op == "state": return self.send(200, state(u))
            if op == "clear_owned": OWNED.pop(u, None); return self.send(200, state(u))
            if op == "detail":
                j = JOBS.get(str(b.get("job") or "")); k = int(b.get("unit") or 0); d = DETAIL.get(str(b.get("job") or "")) or []
                if not j or j["did"] != u or j["status"] != "done": return self.send(404, {"ok": False, "error": "결과를 찾지 못했어요."})
                return self.send(200, {"ok": True, "battles": d[k] if 0 <= k < len(d) else []})
            if op == "start":
                season = int(b.get("season") or 0)
                if season not in SEASONS: return self.send(400, {"ok": False, "error": "시즌을 골라 주세요."})
                if any(j["did"] == u and j["status"] in ("queued", "running") for j in JOBS.values()): return self.send(409, {"ok": False, "error": "이미 분석 중이에요."})
                if len(O.running(JOBS)) >= O.MAX_RUNNING: return self.send(409, {"ok": False, "error": "지금 분석하는 사람이 많아요. 몇 분 뒤에 다시 눌러 주세요."})
                p, src = O.consume(PASSES.get(u))
                if not src: return self.send(402, {"ok": False, "code": "pass", "error": "무료 1회를 이미 쓰셨어요. 이용권을 사면 계속 분석할 수 있어요."})
                PASSES[u] = p; jid = O.new_job_id(1)
                JOBS[jid] = {"did": u, "season": season, "status": "queued", "src": src, "created": O.now(), "owned": OWNED.get(u) or demo_owned(season), "big": u in OWNED, "progress": "분석 서버를 켜는 중"}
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
                return self.send(200, {"ok": True, "ref": "local", "season": s, "units": 5, "opponents": 6, "report_opponents": 0, "sides": 1, "known": O.stats_known(STATS, s),
                                       "owned": j["owned"], "params": LIGHT_BIG,
                                       "game": {"SD": GAME["SD"], f"S{s}": D.season_decks(GAME, s)}})
            try: b = json.loads(raw)
            except ValueError: return self.send(400, {"ok": False})
            t = O.now()
            if "result" in b:
                r = O.slim_result(b["result"])
                if r and r.get("units"):
                    O.stats_lookup(STATS, r.get("season"), r["units"]); O.stats_learn(STATS, r.get("season"), r["units"] + (r.get("baseline") or []), t)
                    DETAIL[jid] = O.split_detail(b["result"]); j.update(status="done", result=r, finished=t, progress="")
                else: j.update(status="failed", error="결과가 비어 있어요. 이용권은 돌려드렸어요.", finished=t); PASSES[j["did"]] = O.refund(PASSES.get(j["did"]), j["src"], t)
            elif "error" in b:
                j.update(status="failed", error=str(b["error"])[:300] + " 이용권은 돌려드렸어요.", finished=t); PASSES[j["did"]] = O.refund(PASSES.get(j["did"]), j["src"], t)
            else:
                j["progress"] = str(b.get("progress") or "")[:120]
                try: j["pct"] = max(0, min(100, int(b.get("pct"))))
                except (TypeError, ValueError): pass
            if j["status"] in ("done", "failed"):
                j.pop("owned", None)
                for k in O.trim_jobs(JOBS, j["did"]): DETAIL.pop(k, None)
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
