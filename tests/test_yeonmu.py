"""연무 탭: 템플릿 자리표시자와 추천 페이지 연결을 확인한다."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def test_template_placeholders():
    t = (ROOT / "yeonmu_template.html").read_text("utf-8")
    assert t.count("__HD__") == 1 and t.count("__SKD__") == 1
    assert "function simReco" in t and "덱추천받기" in t


def test_reco_page_has_yeonmu_tab():
    r = (ROOT / "reco_web.py").read_text("utf-8")
    assert "ym:'연무'" in r and "['ym'," in r and "/yeonmu?t=" in r


def test_route_registered():
    b = (ROOT / "bot.py").read_text("utf-8")
    assert 'add_get("/yeonmu", web_yeonmu)' in b


def test_sim_result_cache_present():
    """티어덱 상대 모의 승률은 장수·전법·진형이 같으면 저장 결과를 조회한다."""
    r = (ROOT / "reco_web.py").read_text("utf-8")
    assert "sim_cache_v1" in r and "simCacheGet(ckey)" in r and "simCachePut(pk" in r
