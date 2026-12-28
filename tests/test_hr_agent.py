import time
from pathlib import Path

import hr_agent as H

ROOT = Path(__file__).resolve().parent.parent


def test_roles_and_sections():
    assert H.resolve_role(False, False) == H.ROLE_MEMBER
    assert H.resolve_role(False, True) == H.ROLE_STAFF
    assert H.resolve_role(False, False, {"/인사"}) == H.ROLE_STAFF          # 개인별로 간부 권한을 받은 맹원
    assert H.resolve_role(True, False) == H.ROLE_ADMIN
    mem = H.allowed(H.ROLE_MEMBER)
    assert mem == {"self", "siege"}                                          # 맹원: 정철량·등록·기록·남의 정보 없음
    stf = H.allowed(H.ROLE_STAFF, {"/공성"})
    assert "siege_jc" in stf and "siege_add" not in stf and "log" not in stf and "peek" not in stf
    hr = H.allowed(H.ROLE_STAFF, {"/인사", "/일정등록"})
    assert "log" in hr and "event_add" in hr and "peek" not in hr            # 인사 권한 간부는 접근 기록, 동맹원 보기는 관리자만
    adm = H.allowed(H.ROLE_ADMIN)
    assert {"siege_jc", "siege_add", "event_add", "log", "peek"} <= adm


def test_check_blocks():
    ok = {"cid": "1", "did": "9", "verified_did": "9", "in_guild": True, "blacklisted": False, "in_roster": True}
    assert H.check(ok) == (True, "")
    assert H.check({**ok, "verified_did": "8"}) == (False, "reverified")
    assert H.check({**ok, "in_guild": False}) == (False, "left_guild")
    assert H.check({**ok, "blacklisted": True}) == (False, "blacklist")
    assert H.check({**ok, "in_roster": False}) == (False, "not_roster")
    assert H.check({**ok, "verified_did": None}) == (False, "no_cid")


def test_scrub_removes_staff_data():
    d = {"acc": [], "siege": [{"t": "2026-12-28T21:00", "n": "양양", "lv": 15, "c": 1800}], "jc": 1, "stock": 9000, "need": 3000,
         "jcUrl": "x", "canLog": 1, "canPeek": 1, "members": [{"c": "2"}], "canEvent": 1}
    m = H.scrub(d, H.allowed(H.ROLE_MEMBER))
    assert "c" not in m["siege"][0] and m["siege"][0]["n"] == "양양" and m["siege"][0]["lv"] == 15
    for k in ("jc", "stock", "need", "jcUrl", "canLog", "canPeek", "members", "canEvent"): assert k not in m
    a = H.scrub(d, H.allowed(H.ROLE_ADMIN))
    assert a["siege"][0]["c"] == 1800 and a["members"] and a["canPeek"]
    assert d["siege"][0]["c"] == 1800                                       # 원본은 그대로


def test_sign_and_session():
    s = H.make_session("k" * 20, "k", 123, "456", "789", ver=2, days=30)
    p = H.unsign("k" * 20, s)
    assert p["g"] == 123 and p["c"] == "456" and p["d"] == "789" and p["v"] == 2 and p["k"] == "k"
    assert H.unsign("x" * 20, s) is None                                     # 다른 비밀키
    body, sig = s.rsplit(".", 1)
    assert H.unsign("k" * 20, body + "." + ("0" * len(sig))) is None         # 서명 바꿈
    old = H.make_link("k" * 20, 1, "2", "3", hours=1, now=time.time() - 7200)
    assert H.unsign("k" * 20, old) is None                                   # 만료
    assert H.unsign("k" * 20, H.make_link("k" * 20, 1, "2", "3"))["t"] == "link"


def test_log_prune_and_summary():
    now = 1_800_000_000
    L = [H.log_entry("1", "a", "", "카카오", "대시보드", now=now - 40 * 86400), H.log_entry("1", "a", "", "카카오", "대시보드", now=now - 100),
         H.log_entry("2", "b", "", "디스코드 링크", "막힘", False, "left_guild", now=now - 50)]
    P = H.log_prune(L, now=now)
    assert len(P) == 2
    assert H.log_summary(P, now - 86400) == (2, 1, {"left_guild": 1})


def _rows(cid, vals):
    return [{"cid": cid, "snap_date": d, "war_merit": m, "contribution": c, "siege_count": s, "total_merit": None, "total_contribution": None, "prosperity": 0}
            for d, m, c, s in vals]


def test_daily_weekly_idle():
    R = _rows("1", [("2026-12-23", 100, 10, 1), ("2026-12-24", 150, 12, 1), ("2026-12-28", 30, 3, 0), ("2026-12-29", 30, 3, 0)])   # 12-28 월요일 리셋
    dd = H.daily_deltas(R)
    assert dd == [("2026-12-24", 50, 2), ("2026-12-28", 30, 3), ("2026-12-29", 0, 0)]
    assert H.weekly_summary(R)[0] == ("2026-12-28", 30, 3, 0) and H.weekly_summary(R)[1] == ("2026-12-21", 150, 12, 1)
    assert H.idle_days(R) == 1
    T = [dict(r, total_merit=t) for r, t in zip(R, (1000, 1100, 1300, 1300))]
    assert [m for _d, m, _c in H.daily_deltas(T)] == [100, 200, 0]          # 누적값이 있으면 누적 차이


def test_recap_person_only_mine():
    per = [{"c": "1", "n": "나", "j": "창", "wm": 500, "ct": 50, "sg": 3, "days": 9, "streak": 5, "pg": 10, "p": 100, "first": "2026-12-01"},
           {"c": "2", "n": "남", "j": "궁", "wm": 900, "ct": 10, "sg": 1, "days": 10, "streak": 2, "pg": 5, "p": 90, "first": "2026-12-01"},
           {"c": "3", "n": "셋", "j": "궁", "wm": 100, "ct": 20, "sg": 1, "days": 3, "streak": 1, "pg": 1, "p": 90, "first": "2026-12-01"}]
    stats = {"no": 3, "alli": "무소유", "n": 3, "wm": 1500, "ct": 80, "sg": 5, "first": "2026-12-01", "last": "2026-12-27", "days": 27,
             "awards": [{"t": "무훈왕", "n": "남", "j": "궁", "v": 900, "u": "무훈"}, {"t": "공헌왕", "n": "나", "j": "창", "v": 50, "u": "공헌"}], "awc": ["2", "1"],
             "medw": {"2026-12-21": 40}}
    R = _rows("1", [("2026-12-21", 10, 1, 0), ("2026-12-22", 60, 4, 1)])
    rc = H.recap_person(stats, per, "1", R, [("나부캐", _rows("9", [("2026-12-21", 5, 1, 0), ("2026-12-22", 8, 1, 1)]))])
    assert rc["me"]["rk"]["wm"] == 2 and rc["me"]["rk"]["ct"] == 1 and rc["me"]["type"] == "복합형"
    assert [w["t"] for w in rc["won"]] == ["공헌왕"]                           # 남의 상은 안 나옴
    assert any(x["t"] == "무훈왕" and x["r"] == 2 for x in rc["near"])
    assert rc["me"]["weeks"][0]["med"] == 40 and rc["alts"][0]["n"] == "나부캐"
    txt = repr(rc)
    assert "'남'" not in txt and "'셋'" not in txt                            # 다른 동맹원 이름은 넣지 않는다
    assert H.recap_person(stats, per, "nobody", [], []) is None


def test_main_deck_prefers_saved():
    u = lambda h, ts: {"name": "x", "u": {"h": h, "t": [["a", "b"], ["c"], []]}, "ts": ts}
    md = H.main_deck([u(["조운", "마초", "황충"], 1), u(["황충", "조운", "마초"], 5), u(["관우", "장비", "유비"], 9)], [{"t": "T1", "n": "촉", "h": ["관우", "장비", "유비"]}])
    assert md["src"] == "saved" and sorted(md["h"]) == ["마초", "조운", "황충"] and md["n"] == 2 and md["of"] == 3
    assert H.main_deck([], [{"t": "T1", "n": "촉", "h": ["관우", "장비", "유비"]}])["src"] == "reco"
    assert H.main_deck([], [])["src"] == ""


def test_event_clean():
    e, err = H.event_clean({"t": "2026-12-30T21:00", "ti": "<b>회의</b>", "k": "meet"})
    assert not err and e["ti"] == "b회의/b" and e["k"] == "meet"
    assert H.event_clean({"t": "2026-12-30T21:00", "ti": "x", "k": "meet"}, mine=True)[0]["k"] == "mine"
    assert H.event_clean({"t": "2026-13-30T21:00", "ti": "x"})[1]
    assert H.event_clean({"t": "2026-12-30T21:00", "ti": ""})[1]


def test_bot_wiring():
    b = (ROOT / "bot.py").read_text("utf-8")
    assert 'name="내정보"' in b and '("/내정보"' in b and '("/일정등록"' in b
    for r in ('"/me", web_me', '"/api/me", web_me_api', '"/auth/kakao/start"', '"/auth/kakao/callback"', '"/me.webmanifest"', '"/ui/{name}"'): assert r in b
    t = (ROOT / "me_template.html").read_text("utf-8")
    assert "__D__" in t and "__CFG__" in t and "/ui/hr-ui.css" in t and 'rel="manifest"' in t
    assert (ROOT / "ui" / "hr-ui.css").exists() and (ROOT / "assets" / "me-192.png").exists() and (ROOT / "assets" / "me-512.png").exists()


def test_event_due_10min():
    import datetime as dt
    kst = dt.timezone(dt.timedelta(hours=9)); base = dt.datetime(2027, 1, 5, 21, 0, tzinfo=kst).timestamp()
    d = {"shared": [{"id": "a", "t": "2027-01-05T21:08", "ti": "회의"}, {"id": "b", "t": "2027-01-05T21:30", "ti": "쟁"},
                    {"id": "c", "t": "2027-01-05T20:50", "ti": "지난 일"}],
         "mine": {"111": [{"id": "m", "t": "2027-01-05T21:10", "ti": "내 일"}]}}
    due = H.event_due(d, now=base)
    assert [(k, c, e["id"]) for k, c, e in due] == [("shared", "", "a"), ("mine", "111", "m")]
    assert d["shared"][2].get("a10") and not d["shared"][1].get("a10")
    assert H.event_due(d, now=base) == []                 # 한 번만
    assert [e["id"] for _, _, e in H.event_due(d, now=base + 25 * 60)] == ["b"]



def test_staff_and_group_events():
    assert "event_staff" in H.allowed(H.ROLE_STAFF) and "event_staff" in H.allowed(H.ROLE_ADMIN)
    assert "event_staff" not in H.allowed(H.ROLE_MEMBER)
    assert H.event_clean({"t": "2027-01-01T21:00", "ti": "조 회의", "k": "group"})[0] is None
    e, _ = H.event_clean({"t": "2027-01-01T21:00", "ti": "조 회의", "k": "group", "g": "3조"})
    assert e["g"] == "3조" and e["k"] == "group"
    assert not H.event_visible({"k": "staff"}) and H.event_visible({"k": "staff"}, staff=True)
    assert H.event_visible(e, groups={"3조"}) and not H.event_visible(e, groups={"2조"}) and H.event_visible(e, staff=True)
    assert H.event_visible({"k": "meet"})


def test_siege_brief():
    sg = [{"t": "2027-01-05T21:00", "lv": 5, "n": "낙양 서문", "s": ""}, {"t": "2027-01-05T19:30", "lv": None, "n": "허창", "s": ""},
          {"t": "2027-01-05T22:00", "lv": 4, "n": "실패한 곳", "s": "fail"}, {"t": "2027-01-06T21:00", "lv": 6, "n": "내일", "s": ""}]
    txt = H.siege_brief(sg, "2027-01-05")
    assert "공성 일정 2건" in txt and txt.index("허창") < txt.index("낙양 서문") and "실패한 곳" not in txt and "내일" not in txt and "Lv5" in txt
    assert H.siege_brief(sg, "2027-01-07") == ""


def test_notice_clean_and_sort():
    n, err = H.notice_clean({"ti": "  공성  안내 ", "body": "내일 8시\r\n\n\n\n집결", "imp": True}, now=100)
    assert not err and n["ti"] == "공성 안내" and n["body"] == "내일 8시\n\n집결" and n["imp"] == 1 and n["at"] == 100
    assert H.notice_clean({"ti": "", "body": "x"})[1] and H.notice_clean({"ti": "x", "body": " "})[1]
    L = [{"id": "a", "at": 1}, {"id": "b", "at": 3}, {"id": "c", "at": 2, "imp": 1}]
    assert [x["id"] for x in H.notice_sorted(L)] == ["c", "b", "a"]
    assert H.allowed(H.ROLE_MEMBER).isdisjoint({"notice"}) and "notice" in H.allowed(H.ROLE_ADMIN)
