"""운영 기록(sam_log·sam_err_archive·sam_daily)을 GCP에 쌓는다.

LOG_BACKEND=gcp 일 때 bot.py 의 _log_req 가 여기로 온다.
- 봇이 다시 읽어야 하는 표 3개는 VM 디스크의 SQLite(OPS_DB_PATH, 기본 ops.db)에 같은 모양으로 둔다.
  bot.py 가 쓰던 PostgREST 요청 몇 가지(아래 req 참고)를 그대로 받아 SQLite 로 바꿔 처리한다.
- 쓰는 내용은 Cloud Logging 에도 보낸다(로그 이름 samgukbot-events / samgukbot-daily / samgukbot-err-archive).
  오류는 Error Reporting 형식이라 콘솔에서 원인별로 묶여 보이고, 로그 라우터 싱크로 BigQuery 에 쌓아 SQL 로 읽는다.
  GCE 메타데이터 서버의 VM 서비스 계정 토큰을 쓰고(추가 패키지 없음), 실패해도 로컬 저장은 계속한다.
"""
import csv
import datetime
import io
import json
import logging
import os
import re
import sqlite3
import threading
import time
import urllib.error
import urllib.parse
import urllib.request

log = logging.getLogger("opslog")

DB_PATH = os.environ.get("OPS_DB_PATH", "ops.db")
EXPORT = os.environ.get("OPS_CLOUD_LOGGING", "1") != "0"
SERVICE = os.environ.get("OPS_SERVICE_NAME", "samgukbot")
MD = "http://metadata.google.internal/computeMetadata/v1"

_lock = threading.RLock()
_conn = [None]
_tok = {"v": "", "exp": 0.0, "project": ""}
_warned = {"export": False}

JSON_COLS = {"sam_err_archive": {"days"}, "sam_daily": {"cmds", "guilds", "events", "sums", "users"}}
BOOL_COLS = {"sam_daily": {"final"}}
KEYS = {"sam_err_archive": "sig", "sam_daily": "day"}
COLS = {
    "sam_log": ["id", "t", "kind", "lv", "cmd", "msg", "tb", "ms", "g"],
    "sam_err_archive": ["sig", "kind", "cmd", "msg", "tb", "first_seen", "last_seen", "total", "max_ms", "days", "status", "fix_note", "updated_at"],
    "sam_daily": ["day", "cmd_total", "cmd_err", "web_total", "web_5xx", "err_total", "late", "slow", "stalls", "restarts", "log_error", "log_warn",
                  "cmd_avg_ms", "cmd_max_ms", "web_avg_ms", "web_max_ms", "cpu_avg", "cpu_max", "mem_max", "lag_max_ms", "lag_p95_max_ms",
                  "guilds_active", "cmds", "guilds", "events", "sums", "final", "updated_at", "users", "notified_at"],
}
SCHEMA = """
create table if not exists sam_log (id integer primary key autoincrement, t text not null, kind text not null, lv text, cmd text, msg text, tb text, ms integer, g text);
create index if not exists sam_log_t_idx on sam_log (t);
create table if not exists sam_err_archive (sig text primary key, kind text not null, cmd text, msg text, tb text, first_seen text not null, last_seen text not null,
  total integer not null default 0, max_ms integer, days text not null default '{}', status text not null default 'open', fix_note text, updated_at text);
create table if not exists sam_daily (day text primary key, cmd_total integer default 0, cmd_err integer default 0, web_total integer default 0, web_5xx integer default 0,
  err_total integer default 0, late integer default 0, slow integer default 0, stalls integer default 0, restarts integer default 0, log_error integer default 0, log_warn integer default 0,
  cmd_avg_ms integer, cmd_max_ms integer, web_avg_ms integer, web_max_ms integer, cpu_avg real, cpu_max real, mem_max integer, lag_max_ms integer, lag_p95_max_ms integer,
  guilds_active integer default 0, cmds text default '{}', guilds text default '{}', events text default '{}', sums text default '{}', final integer default 0,
  updated_at text, users text default '{}', notified_at text);
"""


def db():
    with _lock:
        if _conn[0] is None:
            c = sqlite3.connect(DB_PATH, check_same_thread=False, timeout=30)
            c.row_factory = sqlite3.Row
            c.execute("pragma journal_mode=wal")
            c.executescript(SCHEMA)
            _conn[0] = c
        return _conn[0]


def reset_for_tests(path):
    """테스트용: 다른 DB 파일로 다시 연다."""
    global DB_PATH
    with _lock:
        if _conn[0] is not None: _conn[0].close()
        _conn[0] = None; DB_PATH = path


def _enc(table, row):
    out = {}
    for k, v in row.items():
        if k not in COLS[table] or (table == "sam_log" and k == "id"): continue
        if k in JSON_COLS.get(table, ()): v = json.dumps(v if v is not None else {}, ensure_ascii=False)
        elif k in BOOL_COLS.get(table, ()): v = 1 if v else 0
        out[k] = v
    return out


def _dec(table, r):
    d = dict(r)
    for k in JSON_COLS.get(table, ()):
        if k in d:
            try: d[k] = json.loads(d[k]) if d[k] else {}
            except Exception: d[k] = {}
    for k in BOOL_COLS.get(table, ()):
        if k in d: d[k] = bool(d[k])
    return d


def _in_list(v):
    """PostgREST in.(a,b) / in.("a","b") → [a, b]"""
    m = re.fullmatch(r"in\.\((.*)\)", v, re.S)
    if not m: raise ValueError(f"in 조건 형식 오류: {v[:60]}")
    return [x for x in next(csv.reader(io.StringIO(m.group(1)), skipinitialspace=True), []) if x != ""]


def _where(table, params):
    w, a = [], []
    for k, v in params:
        if k in ("select", "order", "limit", "offset", "on_conflict"): continue
        if k == "or":
            m = re.fullmatch(r"\(msg\.ilike\.\*(.*)\*,cmd\.ilike\.\*(.*)\*\)", v, re.S)
            if not m: raise ValueError("or 조건 형식 오류")
            w.append("(msg like ? or cmd like ?)"); a += [f"%{m.group(1)}%", f"%{m.group(2)}%"]; continue
        if k not in COLS[table]: raise ValueError(f"모르는 열: {k}")
        if v.startswith("eq."): w.append(f"{k} = ?"); a.append(v[3:])
        elif v.startswith("lt."): w.append(f"{k} < ?"); a.append(v[3:])
        elif v.startswith("gte."): w.append(f"{k} >= ?"); a.append(v[4:])
        elif v.startswith("in."):
            xs = _in_list(v)
            if not xs: w.append("0"); continue
            w.append(f"{k} in ({','.join('?' * len(xs))})"); a += xs
        else: raise ValueError(f"모르는 조건: {k}={v[:40]}")
    return (" where " + " and ".join(w)) if w else "", a


def req(method, path, body=None, prefer=None):
    """bot._log_req 와 같은 모양. 지원: sam_log POST·GET(조건·정렬·limit/offset)·DELETE, sam_err_archive GET·POST(on_conflict=sig),
    sam_daily GET·POST(on_conflict=day)·PATCH."""
    table, _, qs = path.partition("?")
    if table not in COLS: raise ValueError(f"모르는 표: {table}")
    params = urllib.parse.parse_qsl(qs, keep_blank_values=True)
    p = dict(params)
    with _lock:
        c = db()
        if method == "GET":
            where, args = _where(table, params)
            sql = f"select * from {table}{where}"
            if p.get("order"):
                col, _, dirn = p["order"].partition(".")
                if col not in COLS[table]: raise ValueError("정렬 열 오류")
                sql += f" order by {col} {'desc' if dirn == 'desc' else 'asc'}"
            if p.get("limit"): sql += f" limit {int(p['limit'])}"
            if p.get("offset"): sql += (" limit -1" if not p.get("limit") else "") + f" offset {int(p['offset'])}"
            return [_dec(table, r) for r in c.execute(sql, args)]
        if method == "POST":
            rows = body if isinstance(body, list) else [body]
            key = p.get("on_conflict")
            for r in rows:
                e = _enc(table, r)
                cols = list(e)
                sql = f"insert into {table} ({','.join(cols)}) values ({','.join('?' * len(cols))})"
                if key:
                    if key != KEYS.get(table): raise ValueError("on_conflict 열 오류")
                    upd = [x for x in cols if x != key]
                    sql += f" on conflict({key}) do " + (("update set " + ",".join(f"{x}=excluded.{x}" for x in upd)) if upd else "nothing")
                c.execute(sql, [e[x] for x in cols])
            c.commit()
            to_export = rows
        elif method == "PATCH":
            where, args = _where(table, params)
            if not where: raise ValueError("조건 없는 PATCH 금지")
            e = _enc(table, body or {})
            if not e: return None
            c.execute(f"update {table} set {','.join(f'{x}=?' for x in e)}{where}", list(e.values()) + args); c.commit()
            return None
        elif method == "DELETE":
            where, args = _where(table, params)
            if not where: raise ValueError("조건 없는 DELETE 금지")
            c.execute(f"delete from {table}{where}", args); c.commit()
            return None
        else:
            raise ValueError(f"모르는 요청: {method}")
    _export(table, to_export)          # 잠금 밖에서 보낸다(느려도 다른 기록을 막지 않게)
    return None


# ---------- Cloud Logging 내보내기 ----------
SEV = {"오류": "ERROR", "정지": "WARNING", "느린응답": "WARNING", "늦은수신": "NOTICE", "시작": "NOTICE"}


def _token():
    now = time.time()
    if _tok["v"] and now < _tok["exp"] - 60: return _tok["v"], _tok["project"]
    h = {"Metadata-Flavor": "Google"}
    with urllib.request.urlopen(urllib.request.Request(f"{MD}/instance/service-accounts/default/token", headers=h), timeout=5) as r:
        d = json.loads(r.read())
    if not _tok["project"]:
        with urllib.request.urlopen(urllib.request.Request(f"{MD}/project/project-id", headers=h), timeout=5) as r:
            _tok["project"] = r.read().decode().strip()
    _tok["v"] = d["access_token"]; _tok["exp"] = now + int(d.get("expires_in", 300))
    return _tok["v"], _tok["project"]


def _entry(project, name, row, table):
    lab = {"table": table}
    if table == "sam_log":
        sev = SEV.get(row.get("kind"), None) or (row.get("lv") or "INFO").upper()
        if sev not in ("DEFAULT", "DEBUG", "INFO", "NOTICE", "WARNING", "ERROR", "CRITICAL", "ALERT", "EMERGENCY"): sev = "INFO"
        p = {k: row.get(k) for k in ("kind", "lv", "cmd", "msg", "tb", "ms", "g")}
        if row.get("tb") and sev in ("ERROR", "CRITICAL"):      # Error Reporting 이 원인별로 묶도록
            p["@type"] = "type.googleapis.com/google.devtools.clouderrorreporting.v1beta1.ReportedErrorEvent"
            p["message"] = f"{row.get('msg') or ''}\n{row.get('tb')}"
            p["serviceContext"] = {"service": SERVICE}
        e = {"logName": f"projects/{project}/logs/{name}", "severity": sev, "jsonPayload": p, "labels": lab}
        if row.get("t"): e["timestamp"] = row["t"]
        return e
    return {"logName": f"projects/{project}/logs/{name}", "severity": "INFO", "jsonPayload": row, "labels": lab}


def _export(table, rows):
    if not EXPORT or not rows: return
    name = {"sam_log": "samgukbot-events", "sam_daily": "samgukbot-daily", "sam_err_archive": "samgukbot-err-archive"}[table]
    try:
        tok, project = _token()
        ents = [_entry(project, name, r, table) for r in rows]
        body = json.dumps({"resource": {"type": "global", "labels": {"project_id": project}}, "entries": ents, "partialSuccess": True}, ensure_ascii=False, default=str).encode("utf-8")
        rq = urllib.request.Request("https://logging.googleapis.com/v2/entries:write", data=body, method="POST",
                                    headers={"Authorization": "Bearer " + tok, "Content-Type": "application/json"})
        with urllib.request.urlopen(rq, timeout=15) as r: r.read()
        _warned["export"] = False
    except Exception as ex:
        if not _warned["export"]:
            _warned["export"] = True
            msg = ex.read().decode("utf-8", "ignore")[:200] if isinstance(ex, urllib.error.HTTPError) else str(ex)[:200]
            log.warning("Cloud Logging 내보내기 실패(로컬 저장은 계속): %s", msg)


def stats():
    """제작자 확인용: 표별 줄 수와 마지막 시각."""
    with _lock:
        c = db()
        return {"sam_log": c.execute("select count(*), max(t) from sam_log").fetchone()[:],
                "sam_err_archive": c.execute("select count(*), max(last_seen) from sam_err_archive").fetchone()[:],
                "sam_daily": c.execute("select count(*), max(updated_at) from sam_daily").fetchone()[:],
                "db": DB_PATH, "export": EXPORT, "now": datetime.datetime.now(datetime.timezone.utc).isoformat()}
