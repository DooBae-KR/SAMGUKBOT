"""서버 사용량·과부하 모니터링(제니퍼 같은 간이 APM).

표준 라이브러리만 쓴다. 1분 단위로 지표를 모아 24시간치를 들고 있고, 5분마다 파일에 저장해 재시작 후에도 이어 본다.
봇(bot.py)이 record_* 로 값을 넣고, 제작자 페이지가 snapshot()으로 읽는다.
"""
import os, re, sys, time, json, logging, traceback, threading, collections, asyncio
from pathlib import Path

BUCKET = 60            # 초
USER_CAP = 400           # 하루에 따로 세는 유저 수 상한
PV_PAGE_CAP = 80         # 하루에 따로 세는 페이지 종류 상한(넘으면 _기타)
PV_VIS_CAP = 1000        # 페이지 하나에서 따로 기억하는 방문자 수 상한(넘으면 방문자 수는 이 값에서 멈춤)
KEEP = 24 * 60         # 보관 개수(분) = 24시간
SAVE_EVERY = 300       # 초
_PATH = Path(os.environ.get("MONITOR_PATH", "monitor.json"))
_LPATH = _PATH.with_name("monitor_log.json")
_SECRET = re.compile(r"\d{6,}\.\d{8,}\.[0-9a-f]{16,}|eyJ[\w-]{20,}\.[\w-]{20,}\.[\w-]{20,}|[\w-]{24}\.[\w-]{6}\.[\w-]{27,}|(?i:bearer\s+)[\w.-]{12,}|(?i:(?:token|key|secret|authorization|apikey)[\"' :=]+)[^\s\"',}]{12,}")


def scrub(x, n=600):
    """로그에 비밀(토큰·키)이 섞여 보이지 않게 가리고 길이를 줄인다."""
    return _SECRET.sub("«가림»", str(x))[:n]


def _pct(vals, p):
    if not vals: return 0.0
    s = sorted(vals); i = min(len(s) - 1, int(round((len(s) - 1) * p)))
    return float(s[i])


def _clamp(x): return 0.0 if x < 0 else (1.0 if x > 1 else x)


def _read(path):
    try: return Path(path).read_text().strip()
    except Exception: return ""


def sys_limits():
    """컨테이너의 CPU 코어 수·메모리 한도(MB). 확인이 안 되면 호스트 값."""
    cores = float(os.cpu_count() or 1)
    t = _read("/sys/fs/cgroup/cpu.max").split()
    if len(t) == 2 and t[0] != "max":
        try: cores = max(0.05, float(t[0]) / float(t[1]))
        except Exception: pass
    mem = 0.0
    for p in ("/sys/fs/cgroup/memory.max", "/sys/fs/cgroup/memory/memory.limit_in_bytes"):
        v = _read(p)
        if v.isdigit() and int(v) < 1 << 50: mem = int(v) / 1048576; break
    if not mem:
        for ln in _read("/proc/meminfo").splitlines():
            if ln.startswith("MemTotal:"): mem = int(ln.split()[1]) / 1024; break
    return cores, mem


def rss_mb():
    for ln in _read("/proc/self/status").splitlines():
        if ln.startswith("VmRSS:"): return int(ln.split()[1]) / 1024
    try:
        import resource
        return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024
    except Exception: return 0.0


class Monitor:
    def __init__(self):
        self.lock = threading.Lock()
        self._save_lock = threading.Lock()
        self.ring = collections.deque(maxlen=KEEP)
        self.started = time.time()
        self.cores, self.mem_limit = sys_limits()
        self.inflight = 0; self.web_inflight = 0
        self._cpu_t = time.process_time(); self._cpu_w = time.time()
        self.live = {}
        self.dig = {}; self.errs = collections.deque(maxlen=300); self.logs = collections.deque(maxlen=500)
        self.dly = {}; self._dlock = threading.Lock()           # 일 단위 집계(한국 날짜별). bot 이 주기적으로 꺼내(take_daily) DB(sam_daily)에 합친다.
        self.stalls = collections.deque(maxlen=30); self.outbox = collections.deque(maxlen=3000); self.hb = time.perf_counter(); self.loop_tid = None
        self._new_bucket(int(time.time() // BUCKET) * BUCKET)
        self._last_save = time.time()
        self._load()

    # ---------- 버킷 ----------
    def _new_bucket(self, ts):
        self.cur = {"t": ts, "cpu": [], "mem": [], "lag": [], "lat": [], "load": [], "infl": 0, "winfl": 0, "tasks": [], "thr": [],
                    "cmd": [], "cerr": 0, "web": [], "w5": 0, "cn": collections.Counter(), "cg": collections.Counter(),
                    "cms": collections.defaultdict(list), "cen": collections.Counter(), "cu": collections.Counter(), "g": 0, "m": 0}

    def _summarize(self, b):
        cmd, web = b["cmd"], b["web"]
        out = {"t": b["t"],
               "cpu": round(sum(b["cpu"]) / len(b["cpu"]), 1) if b["cpu"] else 0, "cpux": round(max(b["cpu"]), 1) if b["cpu"] else 0,
               "mem": round(sum(b["mem"]) / len(b["mem"]), 1) if b["mem"] else 0,
               "lag": round(sum(b["lag"]) / len(b["lag"]), 1) if b["lag"] else 0, "lagp": round(_pct(b["lag"], .95), 1), "lagx": round(max(b["lag"]), 1) if b["lag"] else 0,
               "lat": round(sum(b["lat"]) / len(b["lat"]), 1) if b["lat"] else 0,
               "load": round(sum(b["load"]) / len(b["load"]), 2) if b["load"] else 0,
               "infl": b["infl"], "winfl": b["winfl"], "tasks": max(b["tasks"]) if b["tasks"] else 0, "thr": max(b["thr"]) if b["thr"] else 0,
               "cn": len(cmd), "ce": b["cerr"], "cavg": round(sum(cmd) / len(cmd)) if cmd else 0, "cp95": round(_pct(cmd, .95)), "cmax": round(max(cmd)) if cmd else 0,
               "wn": len(web), "we": b["w5"], "wavg": round(sum(web) / len(web)) if web else 0, "wp95": round(_pct(web, .95)),
               "g": b["g"], "m": b["m"],
               "top": b["cn"].most_common(8), "topg": b["cg"].most_common(8),
               "slow": sorted(((k, round(sum(v) / len(v)), round(max(v)), len(v)) for k, v in b["cms"].items()), key=lambda x: -x[1])[:8]}
        return out

    def _day(self, t):
        d = self.dly.get(t)
        if d is None:
            d = self.dly[t] = {"cmd": 0, "cmd_err": 0, "cmd_ms": 0.0, "cmd_max": 0, "web": 0, "web_5xx": 0, "web_ms": 0.0, "web_max": 0, "cpu_sum": 0.0, "cpu_n": 0, "cpu_max": 0.0,
                               "mem_max": 0.0, "lag_max": 0.0, "lagp_max": 0.0, "ev": {}, "cmds": {}, "gs": {}, "us": {}, "pv": {}, "pvis": {}}
        return d

    def _acc(self, b, x):
        """끝난 1분 버킷 하나를 그날의 집계에 더한다."""
        try:
            day = time.strftime("%Y-%m-%d", time.gmtime(b["t"] + 9 * 3600))
            with self._dlock:
                d = self._day(day)
                d["cmd"] += x["cn"]; d["cmd_err"] += x["ce"]; d["cmd_ms"] += sum(b["cmd"]); d["cmd_max"] = max(d["cmd_max"], x["cmax"])
                d["web"] += x["wn"]; d["web_5xx"] += x["we"]; d["web_ms"] += sum(b["web"]); d["web_max"] = max(d["web_max"], max(b["web"]) if b["web"] else 0)
                if b["cpu"]: d["cpu_sum"] += sum(b["cpu"]); d["cpu_n"] += len(b["cpu"]); d["cpu_max"] = max(d["cpu_max"], max(b["cpu"]))
                if b["mem"]: d["mem_max"] = max(d["mem_max"], max(b["mem"]))
                d["lag_max"] = max(d["lag_max"], x["lagx"]); d["lagp_max"] = max(d["lagp_max"], x["lagp"])
                for k, n in b["cn"].items():
                    c = d["cmds"].setdefault(k, {"n": 0, "err": 0, "ms": 0.0, "max": 0}); c["n"] += n; c["err"] += b["cen"].get(k, 0)
                    v = b["cms"].get(k)
                    if v: c["ms"] += sum(v); c["max"] = max(c["max"], max(v)); c["k"] = c.get("k", 0) + len(v)
                for g, n in b["cg"].items(): d["gs"][g] = d["gs"].get(g, 0) + n
                us = d["us"]
                for u, n in b["cu"].items():                      # 유저별 횟수(숫자 ID만). 하루 400명까지만 따로 세고 그 뒤는 _기타 로 합산(메모리 상한)
                    k = u if (u in us or len(us) < USER_CAP) else "_기타"; us[k] = us.get(k, 0) + n
        except Exception: pass

    def take_daily(self):
        with self._dlock: d, self.dly = self.dly, {}
        return d

    def _finalize(self):
        self._acc(self.cur, self._summarize(self.cur))
        self.ring.append(self._summarize(self.cur))

    def _roll(self):
        ts = int(time.time() // BUCKET) * BUCKET
        if ts <= self.cur["t"]: return
        keep_t = self.cur["t"]
        self._finalize(); self._new_bucket(ts)
        if time.time() - self._last_save > SAVE_EVERY:
            self._last_save = time.time()
            threading.Thread(target=self.save, name="monitor-save", daemon=True).start()
        return keep_t

    # ---------- 기록 ----------
    def record_cmd(self, name, gid, ms, ok=True, uid=None):
        with self.lock:
            self._roll(); b = self.cur
            b["cmd"].append(ms); b["cn"][name] += 1
            if gid: b["cg"][str(gid)] += 1
            if uid: u = str(uid); b["cu"][u if (u in b["cu"] or len(b["cu"]) < 300) else "_기타"] += 1
            if len(b["cms"]) < 200 or name in b["cms"]: b["cms"][name].append(ms)
            if not ok: b["cerr"] += 1; b["cen"][name] += 1

    def record_web(self, ms, status):
        with self.lock:
            self._roll(); self.cur["web"].append(ms)
            if status >= 500: self.cur["w5"] += 1

    def record_page(self, page, vid):
        """사람이 연 페이지 한 번(조회 수). vid 는 방문자를 구분하는 짧은 해시(같은 날 같은 사람은 같은 값)."""
        try:
            day = time.strftime("%Y-%m-%d", time.gmtime(time.time() + 9 * 3600))
            with self._dlock:
                d = self._day(day); pv = d.setdefault("pv", {}); vs = d.setdefault("pvis", {})
                if page not in pv and len(pv) >= PV_PAGE_CAP: page = "_기타"
                pv[page] = pv.get(page, 0) + 1
                s = vs.setdefault(page, set())
                if vid and len(s) < PV_VIS_CAP: s.add(vid)
        except Exception: pass

    def record_lag(self, ms):
        with self.lock: self._roll(); self.cur["lag"].append(ms)

    def sample(self, latency_ms=None, guilds=0, members=0, tasks=0):
        """10초마다 호출: CPU·메모리·부하 같은 시스템 지표."""
        now = time.time(); cpu_t = time.process_time()
        dw = max(1e-6, now - self._cpu_w); cpu = (cpu_t - self._cpu_t) / dw * 100 / max(0.05, self.cores)
        self._cpu_t, self._cpu_w = cpu_t, now
        mem = rss_mb()
        try: ld = os.getloadavg()[0]
        except Exception: ld = 0.0
        with self.lock:
            self._roll(); b = self.cur
            if getattr(self, "_warm", False): b["cpu"].append(max(0.0, cpu))             # 첫 측정은 시작 직후라 기준점으로만 쓴다
            self._warm = True; b["mem"].append(mem); b["load"].append(ld)
            if latency_ms is not None and latency_ms == latency_ms: b["lat"].append(latency_ms)
            b["infl"] = max(b["infl"], self.inflight); b["winfl"] = max(b["winfl"], self.web_inflight)
            b["tasks"].append(tasks); b["thr"].append(threading.active_count())
            if guilds: b["g"] = guilds; b["m"] = members
            self.live = {"cpu": round(max(0.0, cpu), 1), "mem": round(mem, 1), "load": round(ld, 2), "lat": latency_ms, "infl": self.inflight,
                         "winfl": self.web_inflight, "tasks": tasks, "thr": threading.active_count(), "g": guilds, "m": members}

    # ---------- 과부하 판정 ----------
    def score(self, rows, up=None):
        """최근 5분(없으면 현재 버킷)의 지표로 항목별 0~100 점수와 종합(가장 나쁜 항목). 점수가 높을수록 위험."""
        r = [x for x in rows[-5:]] or []
        if not r: return {"total": 0, "state": "정상", "items": [], "warm": False}
        avg = lambda k: sum(x[k] for x in r) / len(r)
        mx = lambda k: max(x[k] for x in r)
        cn = sum(x["cn"] for x in r); ce = sum(x["ce"] for x in r)
        memp = mx("mem") / self.mem_limit * 100 if self.mem_limit else 0
        items = [
            ("이벤트 루프 지연", _clamp((mx("lagp") - 100) / 900), f"p95 {mx('lagp'):.0f}ms", "봇이 밀려 응답이 늦어지는 정도"),
            ("CPU", _clamp((avg("cpu") - 60) / 40), f"{avg('cpu'):.0f}%", "프로세스 CPU 사용률(코어 한도 대비)"),
            ("메모리", _clamp((memp - 70) / 25), f"{mx('mem'):.0f}MB ({memp:.0f}%)", "메모리 한도 대비 사용"),
            ("명령 응답", _clamp((mx("cp95") - 1500) / 6500), f"p95 {mx('cp95')}ms", "디스코드 명령 처리 시간(3초 안에 응답해야 함)"),
            ("명령 오류율", _clamp(((ce / cn if cn else 0) - .02) / .2), f"{(ce / cn * 100 if cn else 0):.1f}%", "최근 5분 명령 오류 비율"),
            ("동시 처리", _clamp((mx("infl") - 15) / 45), f"명령 {mx('infl')}건", "동시에 처리 중인 명령 수"),
        ]
        items = [{"name": n, "pct": round(v * 100), "val": s, "desc": d} for n, v, s, d in items]
        total = max(i["pct"] for i in items)
        warm = up is not None and up < 150                       # 켜진 지 2분 반 안: 시작 때의 일시적 지연이 섞여 있어 판정을 미룬다
        return {"total": total, "state": "측정 중" if warm else ("정상" if total < 30 else ("주의" if total < 60 else "과부하")), "items": items, "warm": warm}

    # ---------- 조회 ----------
    def snapshot(self, minutes=60, maxpts=180, end=None):
        with self.lock:
            self._roll(); rows = list(self.ring); live = dict(self.live)
            b = self.cur
            if b["cpu"] or b["cmd"] or b["web"] or b["lag"]: rows.append(self._summarize(b))          # 진행 중인 이번 분도 보여준다
        oldest = rows[0]["t"] if rows else int(time.time())
        hi = float(end) if end else time.time(); since = hi - minutes * 60
        rows = [x for x in rows if since <= x["t"] <= hi and x["mem"]]          # 시스템 지표가 아직 없는 분은 건너뛴다
        sc = self.score(rows, time.time() - self.started if not end else None)
        step = max(1, -(-len(rows) // maxpts)); pts = []
        for i in range(0, len(rows), step):
            g = rows[i:i + step]; n = len(g)
            m = lambda k: round(sum(x[k] for x in g) / n, 2)
            s = lambda k: sum(x[k] for x in g)
            x_ = lambda k: max(x[k] for x in g)
            pts.append({"t": g[0]["t"], "cpu": m("cpu"), "cpux": x_("cpux"), "mem": m("mem"), "lag": m("lag"), "lagp": x_("lagp"), "lagx": x_("lagx"), "lat": m("lat"),
                        "infl": x_("infl"), "cn": s("cn"), "ce": s("ce"), "cavg": m("cavg"), "cp95": x_("cp95"), "wn": s("wn"), "we": s("we"),
                        "wavg": m("wavg"), "wp95": x_("wp95"), "load": m("load")})
        top, topg, slow = collections.Counter(), collections.Counter(), {}
        for x in rows:
            for k, v in x["top"]: top[k] += v
            for k, v in x["topg"]: topg[k] += v
            for k, a, mxx, n in x["slow"]:
                o = slow.setdefault(k, [0, 0, 0]); o[0] += a * n; o[1] = max(o[1], mxx); o[2] += n
        slow_l = sorted(([k, round(v[0] / v[2]), v[1], v[2]] for k, v in slow.items() if v[2]), key=lambda x: -x[1])[:8]
        return {"ok": True, "now": live, "score": sc, "pts": pts, "step": step * 60, "top": top.most_common(8), "topg": topg.most_common(8), "slow": slow_l,
                "stalls": [x for x in reversed(list(self.stalls)) if since <= x.get("t", 0) <= hi][:15], "events": self.events_between(since, hi), "win": {"from": int(since), "to": int(hi), "oldest": int(oldest), "live": not end}, "limits": {"cores": round(self.cores, 2), "mem": round(self.mem_limit)}, "uptime": int(time.time() - self.started),
                "tot": {"cn": sum(x["cn"] for x in rows), "ce": sum(x["ce"] for x in rows), "wn": sum(x["wn"] for x in rows), "we": sum(x["we"] for x in rows)}}

    def events_between(self, a, b, limit=120):
        """차트 구간 안의 오류·정지 기록(시각 오름차순). 차트에서 시각을 눌렀을 때 그 전후에 무슨 일이 있었는지 보여 준다."""
        out = [{"t": e["t"], "k": e["k"], "cmd": e["cmd"], "msg": e["msg"][:140], "ms": e.get("ms")} for e in list(self.errs) if a <= e["t"] <= b]
        out += [{"t": x.get("t", 0), "k": "정지", "cmd": "", "msg": " → ".join((x.get("last") or x.get("where") or [])[-2:])[:140], "ms": x.get("ms")} for x in list(self.stalls) if a <= x.get("t", 0) <= b]
        out.sort(key=lambda e: e["t"]); return out[-limit:]

    # ---------- 오류·로그 기록 ----------
    def _digest(self, kind, cmd, msg, hint="", tb="", ms=None):
        """일 단위 오류 통계(같은 원인끼리 묶음). bot 이 주기적으로 꺼내(take_digest) 저장소(err_stats)에 합친다."""
        day = time.strftime("%Y-%m-%d", time.gmtime(time.time() + 9 * 3600))            # 한국 날짜
        d = self.dig.setdefault(day, {"k": {}, "s": {}}); d["k"][kind] = d["k"].get(kind, 0) + 1
        sig = f"{kind}|{cmd}|{re.sub(r'[0-9]+', '#', str(msg))[:80]}"
        e = d["s"].get(sig)
        if e is None:
            if len(d["s"]) >= 25: return
            e = d["s"][sig] = {"n": 0, "k": kind, "cmd": cmd, "msg": scrub(msg, 200), "hint": hint[:160], "tb": scrub(tb, 1000), "ms": 0}
        e["n"] += 1
        if ms: e["ms"] = max(e["ms"], round(ms))

    def out(self, kind, cmd, msg, tb="", ms=None, gid=None, lv=""):
        """DB(sam_log·sam_err_archive)에 보낼 사건 한 건을 대기열에 둔다. bot 이 주기적으로 꺼내(take_outbox) 저장한다."""
        try:
            day = time.strftime("%Y-%m-%d", time.gmtime(time.time() + 9 * 3600)); key = lv if kind == "로그" and lv else kind
            with self._dlock: d = self._day(day)["ev"]; d[key] = d.get(key, 0) + 1
        except Exception: pass
        try: self.outbox.append({"t": int(time.time()), "k": kind, "cmd": cmd or "", "msg": scrub(msg, 500), "tb": scrub(tb, 2000), "ms": None if ms is None else round(ms), "g": str(gid or ""), "lv": lv})
        except Exception: pass

    def take_outbox(self, n=1000):
        out = []
        while self.outbox and len(out) < n:
            try: out.append(self.outbox.popleft())
            except IndexError: break
        return out

    def take_digest(self):
        with self.lock: d, self.dig = self.dig, {}
        return d

    def add_err(self, kind, cmd="", gid=None, uid=None, msg="", tb="", ms=None, delay=None, hint=""):
        """명령 오류·늦은 수신·느린 응답 한 건. kind: 오류 | 늦은수신 | 느린응답."""
        try:
            with self.lock: self._digest(kind, cmd or "", msg, hint, tb, ms)
        except Exception: pass
        self.out(kind, cmd or "", msg, tb, ms, gid)
        self.errs.append({"t": int(time.time()), "k": kind, "cmd": cmd or "", "g": str(gid or ""), "u": str(uid or ""), "msg": scrub(msg, 500),
                          "tb": scrub(tb, 3000), "ms": None if ms is None else round(ms), "dl": None if delay is None else round(delay, 2), "hint": hint})

    def errors(self, kind="", q="", limit=200):
        q = (q or "").lower(); out = []
        for e in reversed(self.errs):
            if kind and e["k"] != kind: continue
            if q and q not in (e["cmd"] + e["msg"] + e["hint"] + e["g"] + e["u"]).lower(): continue
            out.append(e)
            if len(out) >= limit: break
        return out

    def loglines(self, level="", q="", limit=200):
        q = (q or "").lower(); out = []
        for e in reversed(self.logs):
            if level and e["lv"] != level: continue
            if q and q not in (e["name"] + e["msg"]).lower(): continue
            out.append(e)
            if len(out) >= limit: break
        return out

    def oldest(self, which):
        """메모리에 남은 가장 오래된 기록 시각(이보다 앞은 DB 보관분에서 가져온다). 기록이 없으면 지금."""
        d = self.logs if which == "log" else self.errs
        try: return min(e["t"] for e in list(d)) if d else int(time.time())
        except Exception: return int(time.time())

    def log_summary(self, hours=24):
        since = time.time() - hours * 3600; c = collections.Counter(); w = collections.Counter(); cmds = collections.Counter()
        for e in self.errs:
            if e["t"] >= since: c[e["k"]] += 1; cmds[e["cmd"] or "?"] += 1 if e["k"] == "오류" else 0
        for e in self.logs:
            if e["t"] >= since: w[e["lv"]] += 1
        return {"err": dict(c), "log": dict(w), "cmds": [[k, v] for k, v in cmds.most_common(5) if v]}

    # ---------- 저장 ----------
    def save(self):
        if not self._save_lock.acquire(blocking=False): return
        try:
            with self.lock: data = list(self.ring)[-KEEP:]
            tmp = _PATH.with_suffix(".tmp"); tmp.write_text(json.dumps(data, ensure_ascii=False)); tmp.replace(_PATH)
            with self.lock: lg = {"errs": list(self.errs), "logs": list(self.logs)}
            tmp = _LPATH.with_suffix(".tmp"); tmp.write_text(json.dumps(lg, ensure_ascii=False)); tmp.replace(_LPATH)
        except Exception: pass
        finally: self._save_lock.release()

    def _load(self):
        try:
            d = json.loads(_LPATH.read_text()); cut = time.time() - 7 * 86400
            for x in d.get("errs", []):
                if isinstance(x, dict) and x.get("t", 0) >= cut: self.errs.append(x)
            for x in d.get("logs", []):
                if isinstance(x, dict) and x.get("t", 0) >= cut: self.logs.append(x)
        except Exception: pass
        try:
            for x in json.loads(_PATH.read_text()):
                if isinstance(x, dict) and "t" in x and x["t"] >= time.time() - KEEP * 60: self.ring.append(x)
        except Exception: pass


MON = Monitor()


class LogCapture(logging.Handler):
    """경고(WARNING) 이상 로그를 메모리에 모아 제작자 화면에서 보게 한다. 봇 처리에는 영향 없음."""
    def emit(self, r):
        try:
            tb = "".join(traceback.format_exception(*r.exc_info))[-3000:] if r.exc_info else ""
            MON.logs.append({"t": int(r.created), "lv": r.levelname, "name": r.name, "msg": scrub(r.getMessage(), 600), "tb": scrub(tb, 3000)})
            if not r.getMessage().startswith("명령 오류"): MON.out("로그", r.name, r.getMessage(), tb, None, None, r.levelname)
            if r.levelno >= logging.ERROR and not r.getMessage().startswith("명령 오류"):          # 명령 오류는 add_err 에서 이미 집계함
                with MON.lock: MON._digest("로그", r.name, r.getMessage(), "", tb)
        except Exception: pass


def install_log_capture():
    h = LogCapture(level=logging.WARNING)
    if not any(isinstance(x, LogCapture) for x in logging.getLogger().handlers): logging.getLogger().addHandler(h)
STALL_MS = 300
_HERE = os.path.dirname(os.path.abspath(__file__))


def _where(frame):
    """정지 순간 이벤트 루프 스레드의 호출 경로(우리 코드 안쪽 9단계 + 가장 안쪽 한 줄).
    저장소 읽기(store_get > _sb_get > _sb_req > _sb_one > _sb_http)만 5단계라 부른 쪽이 잘려 보이지 않던 문제로 9단계까지 남긴다."""
    fs = traceback.extract_stack(frame)
    mine = [f for f in fs if f.filename.startswith(_HERE)][-9:]
    out = [f"{os.path.basename(f.filename)}:{f.lineno} {f.name}" for f in mine]
    last = fs[-1] if fs else None
    if last is not None:
        tail = f"{os.path.basename(last.filename)}:{last.lineno} {last.name}"
        if not out or out[-1] != tail: out.append(tail)
    return out


def watchdog():
    """별도 스레드: 이벤트 루프가 STALL_MS 넘게 멈추면 그 순간 어디서 멈췄는지(호출 경로)를 기록한다. 원인 코드를 바로 알 수 있다."""
    cur = None
    while True:
        time.sleep(0.1)
        tid = MON.loop_tid
        if not tid: continue
        gap = (time.perf_counter() - MON.hb) * 1000
        if gap > STALL_MS:
            try: fr = sys._current_frames().get(tid)
            except Exception: fr = None
            if cur is None:
                cur = {"t": int(time.time() - gap / 1000), "ms": round(gap), "where": _where(fr) if fr else []}
                MON.stalls.append(cur)
            else:
                cur["ms"] = round(gap)
                if fr is not None and gap - cur.get("last_sample_ms", 0) >= 1000:
                    cur["last"] = _where(fr); cur["last_sample_ms"] = gap
        else:
            if cur is not None:
                try: MON.out("정지", "", " > ".join(cur.get("last") or cur.get("where") or []) or "원인 불명", "", cur.get("ms"))
                except Exception: pass
            cur = None


async def heartbeat():
    """이벤트 루프가 살아 있다는 신호(50ms마다). 멈추면 watchdog 이 알아챈다."""
    MON.loop_tid = threading.get_ident()
    while True:
        MON.hb = time.perf_counter(); await asyncio.sleep(0.05)


async def sampler(get_latency, get_counts):
    """이벤트 루프 지연(1초 간격 오차)과 10초마다 시스템 지표를 잰다. 봇 시작 때 create_task 로 돌린다."""
    last_sys = 0.0
    while True:
        t0 = time.perf_counter()
        await asyncio.sleep(1)
        MON.record_lag(max(0.0, (time.perf_counter() - t0 - 1) * 1000))
        if time.time() - last_sys >= 10:
            last_sys = time.time()
            try:
                lat = get_latency(); g, m = get_counts()
                MON.sample(lat * 1000 if lat == lat and lat is not None else None, g, m, len(asyncio.all_tasks()))
            except Exception: pass
