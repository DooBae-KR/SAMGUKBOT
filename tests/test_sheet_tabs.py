"""시트에 '무장'·'전법' 탭이 없으면 구글은 첫 탭(성지 목록)을 준다. 그 성지 데이터(강한·강회 등)가 장수·전법 등록에 섞이면 안 된다."""
import os

os.environ.setdefault("DISCORD_TOKEN", "x"); os.environ.setdefault("GUILD_ID", "1")

SEONGJI = [["시즌", "지역", "레벨", "성지명", "좌표"],
           ["2", "강한", "15", "양양", "1237,521"], ["2", "강한", "13", "방릉", "1147,454"],
           ["2", "강회", "16", "시상", "1466,886"], ["2", "관중", "15", "임진"]]
MUJANG = [["시즌", "나라", "진영", "성향", "", "이름", "병종", "전법유형", "전법특성", "고유전법", "확률", "설명", "무력", "지력", "통솔", "선공"],
          ["3", "촉", "군주", "", "", "유비", "보병", "지휘", "회복", "인덕", "100%", "설명", "80", "80", "90", "70"]]
JEONBEOP = [["그림", "이름", "유형", "특성", "발동률", "설명", "등급", "시즌"],
            ["", "기선제압", "지휘", "선공", "100%", "설명", "전설", "3"]]


def _cfg(monkeypatch, tabs):
    import bot
    monkeypatch.setattr(bot, "SHEET_ID", "x")
    monkeypatch.setattr(bot, "fetch_tab_rows", lambda tab, ttl=300: tabs.get(tab))
    return bot.tier_sheet_cfg()


def test_seongji_tab_not_used_as_heroes_or_tactics(monkeypatch):
    cfg = _cfg(monkeypatch, {"무장": SEONGJI, "전법": SEONGJI})
    assert "hd" not in cfg and "skd" not in cfg


def test_real_tabs_still_read(monkeypatch):
    cfg = _cfg(monkeypatch, {"무장": MUJANG, "전법": JEONBEOP})
    assert list(cfg["hd"]) == ["유비"] and cfg["hd"]["유비"]["nation"] == "촉"
    assert list(cfg["skd"]) == ["기선제압"]


def test_tab_is():
    import bot
    assert not bot.tab_is(SEONGJI, "무장") and not bot.tab_is(SEONGJI, "전법")
    assert bot.tab_is(MUJANG, "무장") and bot.tab_is(JEONBEOP, "전법")
    assert not bot.tab_is([], "무장")
