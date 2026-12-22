import people

CID = "20042057935"


def fake_req(tables):
    """path 앞부분(표 이름)으로 미리 넣어 둔 행을 돌려주는 가짜 Supabase 요청."""
    def req(method, path, body=None, prefer=None, cache=0):
        name = path.split("?")[0]
        rows = tables.get(name, [])
        if name == "sam_blacklist" and "nick=ilike." in path:
            want = path.split("nick=ilike.")[1].split("&")[0]
            from urllib.parse import unquote
            want = unquote(want).strip("*")
            return [r for r in rows if want in (r.get("nick") or "")]
        return list(rows)
    return req


BL = {"sam_blacklist": [{"cid": CID, "guild_id": 7, "nick": "수수겸", "reason": "시즌2. 뒤통수 침(농우)", "shared": False, "merit": 3128688, "main_nick": ""}]}


def test_blacklist_only_person_shows_blacklist_nick():
    r = people.search(fake_req(BL), 7, CID)
    assert len(r) == 1 and r[0]["cid"] == CID
    assert r[0]["nick"] == "수수겸" and r[0]["nick_from_bl"] is True
    assert r[0]["side"] == "" and r[0]["bl"]["nick"] == "수수겸" and r[0]["bl"]["merit"] == 3128688


def test_blacklist_only_person_found_by_nick():
    r = people.search(fake_req(BL), 7, "수수")
    assert [x["cid"] for x in r] == [CID] and r[0]["nick"] == "수수겸"


def test_roster_nick_wins_over_blacklist_nick():
    t = dict(BL, sam_person=[{"cid": CID, "nick": "새닉"}])
    r = people.search(fake_req(t), 7, CID)
    assert r[0]["nick"] == "새닉" and r[0]["nick_from_bl"] is False
