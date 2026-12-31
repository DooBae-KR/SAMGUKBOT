"""opslog: bot.py 가 운영 기록에 보내는 PostgREST 모양 요청을 SQLite 로 처리하는지."""
import datetime
import json
import urllib.parse

import opslog


def setup_function(fn):
    opslog.EXPORT = False


def _db(tmp_path):
    opslog.reset_for_tests(str(tmp_path / "ops.db"))


def test_sam_log_insert_query_delete(tmp_path):
    _db(tmp_path)
    now = datetime.datetime.now(datetime.timezone.utc)
    t = lambda m: (now - datetime.timedelta(minutes=m)).isoformat()
    opslog.req("POST", "sam_log", [
        {"t": t(30), "kind": "오류", "lv": None, "cmd": "추천", "msg": "Unknown interaction", "tb": "Traceback", "ms": 341, "g": "1"},
        {"t": t(20), "kind": "로그", "lv": "WARNING", "cmd": "bot", "msg": "경고, 쉼표 포함", "tb": None, "ms": None, "g": None},
        {"t": t(10), "kind": "느린응답", "lv": None, "cmd": "랭킹", "msg": "느림", "tb": None, "ms": 5000, "g": "1"},
    ], prefer="return=minimal")
    cut = urllib.parse.quote(now.isoformat(), safe="")
    kinds = urllib.parse.quote("오류,늦은수신,느린응답", safe=",")
    rows = opslog.req("GET", f"sam_log?kind=in.({kinds})&t=lt.{cut}&order=t.desc&limit=10&offset=0")
    assert [r["kind"] for r in rows] == ["느린응답", "오류"]
    q = "경고"
    pat = urllib.parse.quote("*" + q + "*", safe="*")
    rows = opslog.req("GET", f"sam_log?kind=in.(로그)&t=lt.{cut}&order=t.desc&limit=5&offset=0&lv=eq.WARNING&or=(msg.ilike.{pat},cmd.ilike.{pat})")
    assert len(rows) == 1 and rows[0]["cmd"] == "bot"
    rows = opslog.req("GET", f"sam_log?kind=in.({kinds})&t=lt.{cut}&order=t.desc&limit=1&offset=1")
    assert [r["kind"] for r in rows] == ["오류"]
    opslog.req("DELETE", f"sam_log?t=lt.{urllib.parse.quote(t(15), safe='')}", prefer="return=minimal")
    assert len(opslog.req("GET", "sam_log?order=t.desc")) == 1


def test_err_archive_in_and_upsert(tmp_path):
    _db(tmp_path)
    sigs = ['오류|추천|Unknown interaction (error code: #)', '정지||loop, stalled']
    opslog.req("POST", "sam_err_archive?on_conflict=sig", [
        {"sig": sigs[0], "kind": "오류", "cmd": "추천", "msg": "m", "tb": None, "first_seen": "2026-12-28", "last_seen": "2026-12-28", "total": 1, "max_ms": 341, "days": {"2026-12-28": 1}, "updated_at": "x"},
    ], prefer="resolution=merge-duplicates,return=minimal")
    q = ",".join('"' + x.replace('"', '') + '"' for x in sigs)
    got = opslog.req("GET", f"sam_err_archive?sig=in.({urllib.parse.quote(q, safe='')})&select=sig,days,max_ms")
    assert len(got) == 1 and got[0]["days"] == {"2026-12-28": 1}
    opslog.req("POST", "sam_err_archive?on_conflict=sig", [
        {"sig": sigs[0], "kind": "오류", "cmd": "추천", "msg": "m", "tb": "tb", "first_seen": "2026-12-28", "last_seen": "2026-12-29", "total": 3, "max_ms": 500, "days": {"2026-12-28": 1, "2026-12-29": 2}, "updated_at": "y"},
        {"sig": sigs[1], "kind": "정지", "cmd": None, "msg": "s", "tb": None, "first_seen": "2026-12-29", "last_seen": "2026-12-29", "total": 1, "max_ms": 900, "days": {"2026-12-29": 1}, "updated_at": "y"},
    ], prefer="resolution=merge-duplicates,return=minimal")
    got = {r["sig"]: r for r in opslog.req("GET", f"sam_err_archive?sig=in.({urllib.parse.quote(q, safe='')})&select=sig,days,max_ms")}
    assert got[sigs[0]]["total"] == 3 and got[sigs[0]]["status"] == "open" and got[sigs[1]]["max_ms"] == 900


def test_daily_upsert_get_patch(tmp_path):
    _db(tmp_path)
    assert opslog.req("GET", "sam_daily?day=eq.2026-12-29&select=*") == []
    row = {"day": "2026-12-29", "cmd_total": 3, "web_total": 10, "cpu_avg": 2.5, "cmds": {"추천": {"n": 3}}, "users": {"_인원": 1}, "events": {}, "sums": {"cmd_ms": 10}, "guilds": {}, "final": False, "updated_at": "a"}
    opslog.req("POST", "sam_daily?on_conflict=day", [row], prefer="resolution=merge-duplicates,return=minimal")
    row2 = dict(row, cmd_total=5, final=True, updated_at="b")
    opslog.req("POST", "sam_daily?on_conflict=day", [row2], prefer="resolution=merge-duplicates,return=minimal")
    got = opslog.req("GET", "sam_daily?day=eq.2026-12-29&select=*")[0]
    assert got["cmd_total"] == 5 and got["final"] is True and got["cmds"]["추천"]["n"] == 3 and got["notified_at"] is None
    opslog.req("PATCH", "sam_daily?day=eq.2026-12-29", {"notified_at": "2026-12-30T00:00:00+00:00"}, prefer="return=minimal")
    assert opslog.req("GET", "sam_daily?day=eq.2026-12-29&select=*")[0]["notified_at"].startswith("2026-12-30")


def test_cloud_logging_entry_shape():
    e = opslog._entry("p1", "samgukbot-events", {"t": "2026-12-29T00:00:00+00:00", "kind": "오류", "cmd": "추천", "msg": "boom", "tb": "Traceback (most recent call last)", "ms": 1, "g": "1"}, "sam_log")
    assert e["severity"] == "ERROR" and e["logName"] == "projects/p1/logs/samgukbot-events"
    assert e["jsonPayload"]["@type"].endswith("ReportedErrorEvent") and "Traceback" in e["jsonPayload"]["message"]
    w = opslog._entry("p1", "samgukbot-events", {"kind": "로그", "lv": "WARNING", "msg": "x"}, "sam_log")
    assert w["severity"] == "WARNING" and "@type" not in w["jsonPayload"]
    json.dumps(e, ensure_ascii=False)


def test_bot_uses_supported_paths():
    """bot.py 의 _log_req 호출이 모두 opslog 가 아는 표·방식인지(새 호출이 생기면 여기서 걸린다)."""
    import re, pathlib
    src = pathlib.Path(__file__).resolve().parents[1].joinpath("bot.py").read_text("utf-8")
    calls = re.findall(r'_log_req\("(GET|POST|PATCH|DELETE)", f?"(sam_[a-z_]+)', src)
    assert calls and all(t in opslog.COLS for _, t in calls)
