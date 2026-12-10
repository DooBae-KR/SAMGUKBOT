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


def test_company_commander_rule():
    import os
    os.environ.setdefault("DISCORD_TOKEN", "x"); os.environ.setdefault("GUILD_ID", "1")
    import bot
    td = bot.tier_data(); hd, skd = bot.reco_defs()
    decks = [d for d in td["S2"] if (ranking.tier_value(d["tier"]) or 9) <= 0.5]; pick, used = [], set()
    for d in decks:
        hs = [h.split("/")[0] for h in d["heroes"]]
        if len(hs) == 3 and not (set(hs) & used): pick.append(d); used |= set(hs)
        if len(pick) == 3: break
    own, sk = sorted(used), list(skd)[:40]
    run = lambda n: bot._rank_units(own, sk, units=3, no=2, tv=ranking.tier_value, maxt=0.5, trm={h: n for h in own}, mintr=3.5)
    assert len(run(4)) == 3 and len(run(3)) == 0                      # 평균 3.5돌 이상이어야 중대장 덱으로 센다
    assert all(ranking.tier_value(u["t"]) <= 0.5 for u in run(5))     # T0.5 이하 덱만
    b = open("bot.py", encoding="utf-8").read(); h = open("dashboard_template.html", encoding="utf-8").read()
    assert 'cl, ds = "중대장", dc' in b and "'중대장'" in h
