import people

SAMPLE = "총 106명\t\t\t\t\t\t\n지역\t직위\t이름\tcid\t최고무훈\t본계\t비고\n" \
    "고시\t사도\t공\t20042057275\t5,235,835\t\t\n" \
    "고시\t\t누룽지키티\t20042057334\t4,123,188\t\t풀돌\n" \
    "고시\t\t준걸\t20042057237\t541,471\t\t\n" \
    "하음\t\t준걸\t20042057237\t541,471\t\t\n" \
    "하음\t\t충차투석차\t20042057973\t724,477\t공\t\n" \
    "장안\t\t녹두\t20041057049\t0\t\t정보가림\n" \
    "\t\t병마절도사\t20043057602\t0\t\t공훈1위 휘장은있으나 정보x\n" \
    "고시\t\t이름만\t\t\t\t\n"


def test_parse_header_columns():
    rows, bad = people.parse_bl_paste(SAMPLE)
    by = {r["cid"]: r for r in rows}
    assert len(rows) == 6 and len(bad) == 1                       # 준걸 2줄은 1명으로, CID 없는 줄은 건너뜀
    assert by["20042057275"] == {"cid": "20042057275", "nick": "공", "region": "고시", "title": "사도", "merit": 5235835, "main_nick": "", "note": "", "reason": ""}
    assert by["20042057237"]["region"] == "고시/하음"
    assert by["20042057973"]["main_nick"] == "공"
    assert by["20041057049"]["merit"] == 0 and by["20041057049"]["note"] == "정보가림"
    assert by["20043057602"]["region"] == "" and by["20043057602"]["nick"] == "병마절도사"


def test_parse_without_header():
    rows, bad = people.parse_bl_paste("20042057275 공\n공상,20043057742")
    assert [(r["cid"], r["nick"]) for r in rows] == [("20042057275", "공"), ("20043057742", "공상")] and not bad


def test_add_many_upserts_info_and_counts():
    calls = {}
    def req(method, path, body=None, prefer=None, cache=0):
        return [{"cid": "20042057275"}] if path.startswith("sam_blacklist") else []
    def upsert(table, rows, conflict): calls[table] = (rows, conflict)
    rows, _ = people.parse_bl_paste(SAMPLE)
    new_n, upd_n = people.bl_add_many(req, upsert, 7, rows, "적 동맹", "tester", shared=False)
    assert (new_n, upd_n) == (5, 1)
    saved, conflict = calls["sam_blacklist"]
    assert conflict == "cid,guild_id" and all(r["shared"] is False and r["guild_id"] == 7 for r in saved)
    gong = next(r for r in saved if r["cid"] == "20042057275")
    assert gong["region"] == "고시" and gong["merit"] == 5235835 and gong["reason"] == "적 동맹" and gong["main_nick"] is None
