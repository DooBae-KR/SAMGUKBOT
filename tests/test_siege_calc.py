"""정철 페이지 '공성 계산기' 탭: 인사 명단에서 맹별 동맹원 수·천공 인원 수를 센다."""
import os

os.environ.setdefault("DISCORD_TOKEN", "x"); os.environ.setdefault("GUILD_ID", "1")


def _mem(*jobs): return [{"_c": str(i), "n": f"p{i}", "j": j} for i, j in enumerate(jobs)]


def test_counts_cheongong_per_unit(monkeypatch):
    import bot
    rosters = {1: _mem("천공", "천공", "군략", "", "패업"), -5: _mem("천공", "진충")}
    monkeypatch.setattr(bot, "SB_ON", True)
    monkeypatch.setattr(bot, "units_get", lambda g: {"items": [{"id": -5, "name": "2군"}], "staff": {}})
    monkeypatch.setattr(bot, "roster_build_db", lambda u: ({}, rosters[u], [], "2026-12-30"))
    d = bot.siege_calc_data(1)
    assert d["cj"] == "천공"
    assert [(u["nm"], u["n"], u["cg"], u["snap"]) for u in d["u"]] == [("본맹", 5, 2, "2026-12-30"), ("2군", 2, 1, "2026-12-30")]
    assert d["u"][0]["jobs"][0] == ["천공", 2] and ["(직업 없음)", 1] in d["u"][0]["jobs"]


def test_one_unit_failure_keeps_others(monkeypatch):
    import bot
    def rb(u):
        if u == -5: raise RuntimeError("db")
        return {}, _mem("천공"), [], ""
    monkeypatch.setattr(bot, "SB_ON", True)
    monkeypatch.setattr(bot, "units_get", lambda g: {"items": [{"id": -5, "name": "2군"}], "staff": {}})
    monkeypatch.setattr(bot, "roster_build_db", rb)
    assert [(u["n"], u["cg"]) for u in bot.siege_calc_data(1)["u"]] == [(1, 1)]
