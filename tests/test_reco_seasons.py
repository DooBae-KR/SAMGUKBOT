"""/추천은 tier_template.html 에 티어덱이 있는 시즌(1·2·3·5)을 모두 고를 수 있다."""
import os

os.environ.setdefault("DISCORD_TOKEN", "x"); os.environ.setdefault("GUILD_ID", "1")


def test_season5_decks_loaded_and_selected():
    import bot
    assert bot.RECO_SEASONS == (1, 2, 3, 5)
    td = bot.tier_data()
    assert all(td.get(f"S{n}") for n in bot.RECO_SEASONS)
    assert bot.reco_decks(5) is td["S5"] and bot.reco_decks(3) is td["S3"]
    assert bot.reco_decks(4) is td["S2"] and bot.reco_decks(None) is td["S2"]          # 데이터 없는 시즌은 예전처럼 시즌2


def test_reco_season_parsing():
    import bot
    assert bot.reco_season(5) == 5 and bot.reco_season("5") == 5 and bot.reco_season("3") == 3
    assert bot.reco_season(4) == 1 and bot.reco_season("x") == 1 and bot.reco_season(None, 0) == 0


def test_season5_selectable_in_command_and_buttons():
    import bot
    choices = [c.value for c in bot.cmd_reco._params["시즌"].choices]
    assert choices == [1, 2, 3, 5]
    assert list(bot.SeasonPick.__view_children_items__) == ["s1", "s2", "s3", "s5"]      # 처음 시즌을 묻는 버튼에도 시즌5


def test_season5_recommend_runs():
    import bot
    hd, skd = bot.reco_defs(); decks = bot.tier_data()["S5"]
    own = {h for d in decks[:6] for slot in d["heroes"] for h in slot.split("/") if h in hd}
    units = bot.recommend_decks(own, set(skd), 5, hd, skd)
    names = {d["name"] for d in decks}
    assert units and all(deck["name"] in names for deck, *_ in units)                    # 시즌5 티어덱으로 편성
