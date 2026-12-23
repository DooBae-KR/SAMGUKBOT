"""블랙리스트 행 고치기(people.bl_edit)."""
import pytest
import people

CID = "20042057935"


def make(rows):
    calls = []
    def req(method, path, body=None, prefer=None, cache=0):
        calls.append((method, path, body))
        if method == "GET" and path.startswith("sam_blacklist"): return rows
        return None
    ups = []
    def upsert(t, r, c): ups.append((t, r, c))
    return req, upsert, calls, ups


def test_patch_my_row_only_changed_fields():
    req, up, calls, ups = make([{"cid": CID}])
    ch = people.bl_edit(req, up, 7, CID, {"nick": " 새 닉 ", "merit": "5,235,835", "shared": False, "note": ""}, "u")
    m, path, body = calls[-1]
    assert m == "PATCH" and f"guild_id=eq.7" in path and body == {"nick": "새 닉", "merit": 5235835, "shared": False, "note": None}
    assert set(ch) == {"nick", "merit", "shared", "note"} and not ups


def test_legacy_row_is_inserted():
    req, up, calls, ups = make([])
    people.bl_edit(req, up, 7, CID, {"nick": "옛사람", "reason": "x", "region": "고시"}, "u")
    assert ups and ups[0][1][0]["cid"] == CID and ups[0][1][0]["region"] == "고시" and ups[0][1][0]["guild_id"] == 7


def test_bad_input():
    req, up, *_ = make([])
    with pytest.raises(ValueError): people.bl_edit(req, up, 7, "abc", {"nick": "x"}, "u")
    with pytest.raises(ValueError): people.bl_edit(req, up, 7, CID, {}, "u")
