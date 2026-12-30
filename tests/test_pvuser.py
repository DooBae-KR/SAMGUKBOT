"""동맹원별 페이지 이용 기록: 메모리에 모았다가 서버별 문서에 합치고, 관리 페이지에 기간·사람별 추이로 보여준다."""
import datetime

import pvuser

D = datetime.date(2026, 12, 30)
AT = lambda day, hm="10:00": datetime.datetime.fromisoformat(f"{day}T{hm}")


def test_buffer_and_merge():
    b = pvuser.Buffer()
    b.add(1, "c:100", "me", AT("2026-12-30")); b.add(1, "c:100", "me", AT("2026-12-30", "11:30")); b.add(1, "d:9", "hr", AT("2026-12-29")); b.add(2, "c:5", "reco", AT("2026-12-30"))
    part = b.take(1)
    assert list(part) == [1] and list(b.g) == [2]
    doc = pvuser.merge({}, part[1], norm=lambda w: "c:200" if w == "d:9" else w, today=D)
    assert doc["d"] == {"2026-12-30": {"c:100": {"me": 2}}, "2026-12-29": {"c:200": {"hr": 1}}}
    assert doc["t"]["c:100"] == "2026-12-30 11:30"
    doc = pvuser.merge(doc, {"d": {"2026-12-30": {"c:100": {"reco": 1, "me": 1}}}, "t": {"c:100": "2026-12-30 12:00"}}, today=D)
    assert doc["d"]["2026-12-30"]["c:100"] == {"me": 3, "reco": 1} and doc["t"]["c:100"] == "2026-12-30 12:00"


def test_old_days_removed():
    doc = {"d": {"2026-09-01": {"c:1": {"me": 1}}, "2026-12-01": {"c:2": {"me": 1}}}, "t": {"c:1": "2026-09-01 10:00", "c:2": "2026-12-01 10:00"}}
    out = pvuser.merge(doc, {}, today=D, keep=60)
    assert list(out["d"]) == ["2026-12-01"] and list(out["t"]) == ["c:2"]


def test_put_back():
    b = pvuser.Buffer(); b.add(1, "c:1", "me", AT("2026-12-30"))
    part = b.take(1)[1]; b.add(1, "c:1", "me", AT("2026-12-30")); b.put_back(1, part)
    assert b.g[1]["d"]["2026-12-30"]["c:1"]["me"] == 2


def test_caps():
    b = pvuser.Buffer()
    for i in range(pvuser.USER_CAP + 5): b.add(1, f"c:{i}", "me", AT("2026-12-30"))
    us = b.g[1]["d"]["2026-12-30"]
    assert len(us) == pvuser.USER_CAP + 1 and us["_기타"]["me"] == 5 and "_기타" not in b.g[1]["t"]


def test_view_trend():
    doc = {"d": {"2026-12-30": {"c:1": {"me": 3}, "d:9": {"hr": 1}}, "2026-12-28": {"c:1": {"reco": 2}, "c:2": {"me": 1}},
                 "2026-12-26": {"c:1": {"me": 1}}, "2026-12-20": {"c:2": {"me": 9}}},
           "t": {"c:1": "2026-12-30 09:00", "d:9": "2026-12-30 08:00", "c:2": "2026-12-28 22:00"}}
    v = pvuser.view(doc, 3, today=D, name_of=lambda w: {"n": {"c:1": "유비", "c:2": "관우", "c:3": "장비"}.get(w, ""), "j": ""}, norm=lambda w: "c:3" if w == "d:9" else w)
    assert v["days"] == ["2026-12-28", "2026-12-29", "2026-12-30"]
    assert [x["v"] for x in v["daily"]] == [3, 0, 4] and [x["u"] for x in v["daily"]] == [2, 0, 2]
    u = {x["id"]: x for x in v["users"]}
    assert u["c:1"]["total"] == 5 and u["c:1"]["s"] == [2, 0, 3] and u["c:1"]["act"] == 2 and u["c:1"]["prev"] == 1 and u["c:1"]["n"] == "유비"
    assert u["c:3"]["p"] == [("hr", 1)] and u["c:3"]["last"] == "2026-12-30 08:00"
    assert v["users"][0]["id"] == "c:1" and v["total"] == 7 and v["people"] == 3 and v["prevTotal"] == 1 and v["prevPeople"] == 1
    assert v["pages"][0] == ["me", 4, 2]
