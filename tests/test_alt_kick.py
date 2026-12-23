"""본계 탈퇴 → 부계정 추방 권고·정리 (people.alt_plan / alt_notices / was_alt, 유저검색 부계정 표시)."""
import people
from test_people_search import fake_req

L = lambda a, m, n="": {"alt_cid": a, "main_cid": m, "alt_name": n}


def test_main_leaves_alt_stays_is_kick():
    kick, unl = people.alt_plan([L("2", "1")], present={"2", "9"}, gone={"1"})
    assert kick == [L("2", "1")] and unl == []


def test_main_left_earlier_no_repeat_kick():
    kick, unl = people.alt_plan([L("2", "1")], present={"2"}, gone=set())     # 이미 지난 반영에서 알림 보냄
    assert kick == [] and unl == []


def test_alt_kicked_after_main_left_is_unlinked():
    kick, unl = people.alt_plan([L("2", "1")], present={"9"}, gone={"2"})
    assert kick == [] and unl == [L("2", "1")]


def test_both_leave_together_unlinked():
    kick, unl = people.alt_plan([L("2", "1")], present={"9"}, gone={"1", "2"})
    assert kick == [] and unl == [L("2", "1")]


def test_main_still_here_keeps_link():
    for gone in (set(), {"2"}):                                               # 부계만 나가도 본계가 있으면 연결은 그대로
        assert people.alt_plan([L("2", "1")], present={"1"}, gone=gone) == ([], [])


def test_notices_text():
    nm = {"1": "본캐", "2": "부캐"}.get
    out = people.alt_notices([L("2", "1")], [L("2", "1")], nm)
    assert len(out) == 2
    assert "추방 권고" in out[0] and "부캐" in out[0] and "본캐" in out[0] and "`2`" in out[0]
    assert "정리" in out[1] and "유저검색" in out[1]
    assert people.alt_notices([], [], nm) == []


def test_was_alt():
    assert people.was_alt({"alt_of": "본캐"}) == "본캐"
    assert people.was_alt({}) == "" and people.was_alt(None) == "" and people.was_alt("x") == ""


def test_member_flow_skips_unlinked_alt():
    t = {"sam_person": [], "sam_emp_left": [
        {"cid": "2", "name": "부캐", "left_date": "2026-12-22", "extra": {"alt_of": "본캐"}},
        {"cid": "3", "name": "일반", "left_date": "2026-12-22", "extra": {}}]}
    out = people.member_flow(fake_req(t), 7, {}, set(), "2026-12-23")
    assert [x["n"] for x in out["out"]] == ["일반"]


def test_search_shows_former_alt():
    t = {"sam_person": [{"cid": "20042057935", "nick": "부캐"}], "sam_person_nick": [{"cid": "20042057935", "nick": "부캐"}],
         "sam_emp_left": [{"cid": "20042057935", "extra": {"alt_of": "본캐", "alt_of_cid": "1"}}]}
    r = people.search(fake_req(t), 7, "20042057935")
    assert len(r) == 1 and r[0]["alt"] == {"main": "본캐", "now": False}


def test_search_shows_current_alt():
    t = {"sam_person": [{"cid": "20042057935", "nick": "부캐"}], "sam_person_nick": [{"cid": "20042057935", "nick": "부캐"}],
         "sam_emp_alt": [{"alt_cid": "20042057935", "main_cid": "1"}], "sam_emp": [{"cid": "1", "name": "본캐"}]}
    r = people.search(fake_req(t), 7, "20042057935")
    assert r[0]["alt"] == {"main": "본캐", "now": True}


def test_search_shows_left_alliance():
    t = {"sam_person": [{"cid": "20042057935", "nick": "떠난이"}], "sam_person_nick": [{"cid": "20042057935", "nick": "떠난이"}],
         "sam_emp_left": [{"cid": "20042057935", "name": "떠난이", "job": "진군", "left_date": "2026-12-20", "leave_type": "이맹", "to_season": 3, "to_alliance": "적맹",
                           "last_stat": {"title": "사도", "tm": 5000000, "tc": 120000, "snap_date": "2026-12-19"}, "extra": {}}]}
    r = people.search(fake_req(t), 7, "20042057935")
    L = r[0]["left"]
    assert L["date"] == "2026-12-20" and L["type"] == "이맹" and L["to_alliance"] == "적맹" and L["merit"] == 5000000 and L["title"] == "사도"
    assert r[0]["alt"] is None


def test_search_no_left_when_still_member():
    t = {"sam_person": [{"cid": "20042057935", "nick": "있는이"}], "sam_person_nick": [{"cid": "20042057935", "nick": "있는이"}]}
    assert people.search(fake_req(t), 7, "20042057935")[0]["left"] is None
