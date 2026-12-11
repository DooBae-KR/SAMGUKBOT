import ranking


def test_tier_value():
    assert ranking.tier_value("T1.2") == 1.2
    assert ranking.tier_value("T1+") == 1.1 and ranking.tier_value("T1-") == 0.9
    assert ranking.tier_value("T0.8") == 0.8
    assert ranking.tier_value("돌파 단계 선발덱") == 0.3 and ranking.tier_value("고성급 고승품 선발덱") == 0.3
    assert ranking.tier_value("sp 제갈량 계열") == 0.5 and ranking.tier_value("상성 대응 변칙덱") == 0.8
    assert ranking.tier_value("두번째 연의 덱") == 0.8
    assert ranking.tier_value("???") is None


def test_deck_score_lower_tier_is_stronger():
    assert ranking.deck_score([], 0.3) == 0
    assert ranking.deck_score([0.3] * 5, 0.3) == 100                             # 시즌 최고 티어 5부대 = 만점
    assert ranking.deck_score([0.3], 0.3) == round(100 * (0.7 + 0.3 / 5), 1)
    assert ranking.deck_score([0.3] * 5, 0.3) > ranking.deck_score([0.8] * 5, 0.3) > ranking.deck_score([1.2] * 5, 0.3) > 0
    assert ranking.deck_score([0.8] * 5, 0.3) > ranking.deck_score([0.8] * 2, 0.3)       # 겹치지 않는 부대가 많을수록 높다
    assert ranking.deck_score([2.0], 0.3) == 0


def test_merit_scores_rank_and_log():
    ms = ranking.merit_scores({"a": 50000, "b": 100000, "c": 300000, "d": 0})
    assert ms["c"][0] > ms["b"][0] > ms["a"][0] > ms["d"][0]
    assert ms["c"][2] == 100 and ms["d"][2] == 0


def test_rank_and_composite():
    assert ranking.composite(100, 50) == 70
    assert ranking.rank_of({"a": 3, "b": 3, "c": 1}, "c") == (3, 3, 100)
    assert ranking.rank_of({"a": 3, "b": 3, "c": 1}, "a")[0] == 1


def test_heatmap_png():
    png = ranking.render_heatmap([("12-01", 0), ("12-02", 4), ("12-03", None)] * 2 + [("12-07", 2)])
    assert png[:8] == b"\x89PNG\r\n\x1a\n"


def test_command_registered():
    b = open("bot.py", encoding="utf-8").read()
    assert 'name="랭킹"' in b and '("/랭킹"' in b


def test_talk_ocr_reads_hanja():
    h = open("dashboard_template.html", encoding="utf-8").read()
    assert "createWorker('kor+eng+chi_tra')" in h and "createWorker('kor+eng')" in h      # 한자 닉네임: 한자 인식 + 실패 시 예전 방식


def test_talk_ocr_hanja_misread_prefix_tolerated():
    h = open("dashboard_template.html", encoding="utf-8").read()
    assert "for(const cut of [1,2])" in h and "out.fuzzy.push({k:name,n:hit})" in h      # '攻흙노'가 '24흙노'로 읽혀도 '흙노'와 연결


def test_talk_ocr_hanja_as_digits_and_separator():
    h = open("dashboard_template.html", encoding="utf-8").read()
    assert "const kpre=" in h and "knorm(kpre(name))" in h          # '攻로마'가 '24/로마'로 읽혀도 '/' 앞만 쓰는 knorm에 잘리지 않게 먼저 뗀다


def test_rank_from_reco_engine():
    import os
    os.environ.setdefault("DISCORD_TOKEN", "x"); os.environ.setdefault("GUILD_ID", "1")
    import bot
    td = bot.tier_data(); hd, skd = bot.reco_defs(); decks = td["S2"]
    own = [h for h in sorted({h.split("/")[0] for d in decks[:6] for h in d["heroes"]}) if h in hd]; sk = [x for x in skd]
    cl, ds, ng = bot.rank_from_reco(own, sk, 2, hd, skd)
    assert cl == "대장" and ng >= 3 and all(d["f"] for d in ds)                 # 장수·전법이 충분하면 대장
    cl2, ds2, ng2 = bot.rank_from_reco(own, [], 2, hd, skd)
    assert cl2 == "소대장" and ng2 == 0 and len(ds2) >= 1                       # 전법이 없으면 완성 부대만 있는 소대장
    assert bot.rank_from_reco(own[:2], sk, 2, hd, skd)[0] == "일반"             # 장수 3명 미만은 일반


def test_reco_scoring_removed(tmp_path, monkeypatch):
    """덱·전법 평가 점수는 추천에 영향을 주지 않고, 초기화는 투표/개인 전법 평가를 비운다."""
    import os
    os.environ.setdefault("DISCORD_TOKEN", "x"); os.environ.setdefault("GUILD_ID", "1")
    import bot
    assert bot.reco_scores(2) == {} and bot.reco_banned(1, 2) == set() and bot.reco_tpref(1) == {} and bot.reco_tpen(1, 2) == {}
    monkeypatch.setattr(bot, "RECO_VOTE_PATH", tmp_path / "v.json"); monkeypatch.setattr(bot, "PREF_PATH", tmp_path / "p.json")
    monkeypatch.setenv("RESET_FLAG_PATH", str(tmp_path / "f.flag"))
    bot.store_set("reco_vote", bot.RECO_VOTE_PATH, {"S2|x": {"u": ["1"], "d": []}})
    bot.store_set("pref", bot.PREF_PATH, {"1": {"tp": {"a": 1}, "keep": 5}})
    bot.reco_scoring_reset()
    assert not (bot.store_get("reco_vote", bot.RECO_VOTE_PATH, {}) or {})
    assert bot.store_get("pref", bot.PREF_PATH, {}) == {"1": {"keep": 5}}


def test_nick_change(monkeypatch):
    import os, types
    os.environ.setdefault("DISCORD_TOKEN", "x"); os.environ.setdefault("GUILD_ID", "1")
    import bot
    by = {"1001": {"name": "옛닉"}, "1002": {"name": "다른닉"}}
    calls = []
    monkeypatch.setattr(bot, "roster_for", lambda gid: types.SimpleNamespace(by_uid=by))
    monkeypatch.setattr(bot, "_sb_req", lambda *a, **k: calls.append(("req", a)) or [])
    monkeypatch.setattr(bot, "log_rows", lambda t, rows: calls.append(("log", rows)))
    monkeypatch.setattr(bot, "roster_load_db", lambda gid: None)
    monkeypatch.setattr(bot.people, "sync_allies", lambda *a, **k: 1)
    assert bot.nick_change(7, "옛닉", "새닉", "관리자") == ("1001", "옛닉")
    ev = [c for c in calls if c[0] == "log"][0][1][0]
    assert ev["kind"] == "rename" and ev["detail"]["from"] == "옛닉" and ev["detail"]["to"] == "새닉" and ev["detail"]["manual"]
    for key, new in (("옛닉", "옛닉"), ("옛닉", "다른닉"), ("없는닉", "x"), ("1001", "")):
        try: bot.nick_change(7, key, new)
        except ValueError: pass
        else: raise AssertionError((key, new))
