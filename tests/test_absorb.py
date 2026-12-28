"""맹 구성: 흡수한 맹(출신 맹) — people.absorb_plan / absorb_summary / absorb_merge / frm_set_many."""
import pytest
import people


def test_plan_buckets():
    entries = [("1", "가", "천공"), ("2", "나", ""), ("3", "다", ""), ("4", "라", ""), ("5", "마", ""), ("1", "가", "천공")]
    roster = {"1": "가", "2": "나", "3": "다새닉"}
    frm = {"2": "새벽맹", "3": "은하맹"}
    r = people.absorb_plan(entries, roster, frm, {"5"}, "새벽맹")
    assert [x["c"] for x in r["tag"]] == ["1"]
    assert [x["c"] for x in r["same"]] == ["2"]
    assert r["other"] == [{"c": "3", "n": "다", "j": "", "r": "다새닉", "o": "은하맹"}]
    assert [x["c"] for x in r["add"]] == ["4"]
    assert [x["c"] for x in r["bl"]] == ["5"]


def test_summary_counts():
    items = [{"name": "새벽맹", "date": "2026-12-20", "cids": ["1", "2", "3", "4"]}]
    s = people.absorb_summary(items, roster={"1", "2", "9"}, frm={"1": "새벽맹", "2": "새벽맹", "9": "새벽맹"}, left={"3"})
    assert s == [{"name": "새벽맹", "date": "2026-12-20", "by": "", "n0": 4, "kept": 2, "left": 1, "now": 3}]


def test_merge_same_name_unions_and_keeps_early_date():
    it = people.absorb_merge([], "은하맹", "2026-12-10", ["1", "2"], "두배")
    it = people.absorb_merge(it, "은하맹", "2026-12-06", ["2", "3"], "두배")
    assert len(it) == 1 and it[0]["cids"] == ["1", "2", "3"] and it[0]["date"] == "2026-12-06"
    it = people.absorb_merge(it, "새벽맹", "2026-12-20", ["7"], "두배")
    assert [x["name"] for x in it] == ["은하맹", "새벽맹"]


def test_name_and_date():
    assert people.absorb_name("  새벽   맹 ") == "새벽 맹"
    with pytest.raises(ValueError): people.absorb_name(" ")
    assert people.absorb_date("2026-12-20") == "2026-12-20"
    with pytest.raises(ValueError): people.absorb_date("12/20")


def test_frm_set_many_keeps_note_and_drops_empty():
    calls = []
    cur = [{"cid": "1", "note": "비고", "from_alliance": ""}, {"cid": "2", "note": "", "from_alliance": "은하맹"}, {"cid": "3", "note": "", "from_alliance": "새벽맹"}]
    def req(method, path, body=None, prefer=None, cache=0):
        calls.append((method, path, body))
        return cur if method == "GET" else None
    n = people.frm_set_many(req, 7, ["1", "2", "3", "4"], "새벽맹", "두배")
    posts = [b for m, p, b in calls if m == "POST"][0]
    assert {r["cid"]: (r["note"], r["from_alliance"]) for r in posts} == {"1": ("비고", "새벽맹"), "2": ("", "새벽맹"), "4": ("", "새벽맹")}
    assert n == 3
    calls.clear()
    people.frm_set_many(req, 7, ["1", "2", "3"], "", "두배")
    assert not [b for m, p, b in calls if m == "POST"]          # 1은 이미 출신이 비어 있고 비고는 그대로
    dels = [p for m, p, b in calls if m == "DELETE"]
    assert len(dels) == 1 and "2" in dels[0] and "3" in dels[0]
