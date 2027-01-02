"""새 /추천 화면(reco_gc.py): 장 7개가 나오고, 계산기 주소·자료 파일이 맞는지."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import reco_gc  # noqa: E402

D = {"who": "테스트", "season": 3, "t": "tok", "acct": "", "accts": [], "ally": "동맹",
     "all": {"h": [{"n": "유비", "nation": "촉", "pos": "전열", "troop": "창병", "sk": "인덕", "sktype": "지휘"}],
             "s": [{"n": "허점 공략", "type": "지휘", "grade": "전설", "trait": "방어", "desc": "설명"}]},
     "own": {"h": ["유비"], "s": ["허점 공략"], "tr": {"유비": 2}},
     "rank": {"decks": [{"name": "덱A", "tier": "1티어", "heroes": ["유비"], "form": "구행진", "cards": [{"n": "유비", "tac": [{"n": "허점 공략"}]}], "info": {}}]},
     "equip": {"traits": [["선방", "필수", "효과", "메모"]], "effects": []}, "don": {}}


def test_render_has_chapters_and_engine():
    h = reco_gc.render(D, None, (1, 2, 3, 5), {"t": "tok", "s": "3"})
    for n in range(1, 8): assert f'id="s{n}"' in h
    assert 'src="/reco?t=tok&amp;s=3&amp;ui=eng"' in h and "ui=old" in h
    assert "window.GCDATA=" in h and '"api":{"t":"tok"' in h
    assert 'data-rh="유비"' in h and 'data-ds="덱A"' in h
    for a in ("gc-app.js", "gc-reg.js", "gc-tools.js", "gc-anim.js", "main.js", "gc-extra.css", "gc-anim.css"): assert f"/reco-gc/{a}?v=" in h
    assert "../" not in h.replace("../img", "")  # 상대 경로가 남지 않게


def test_assets_exist():
    for a in reco_gc.ASSETS: assert (reco_gc.ASSET_DIR / a).is_file(), a


def test_engine_html_drops_first_draw():
    c = "<html><body><script>function draw(){}\ndraw();\n</script></body></html>"
    h = reco_gc.engine_html(c, "1")
    assert "draw();" not in h and '<script src="/reco-gc/eng.js?v=1"></script></body>' in h


def test_error_page():
    h = reco_gc.render(None, "오류", (1, 2, 3), {"t": "tok"})
    assert "오류" in h and "ui=old" in h


def test_page_guide_tags():
    h = reco_gc.render(D, None, (1, 2, 3, 5), {"t": "tok", "s": "3"})
    assert h.count('data-page="reco"') == 1 and h.index('data-page="reco"') < h.index("</body>")
    import reco_web
    assert 'data-page="recotools"' in reco_web.render(D)


def test_render_style_link_with_cache_version():
    """개척 가이드가 style.css?v=… 로 바꿔도 추천 화면 CSS 경로·추천 전용 CSS가 살아 있어야 한다(1-2 추천 화면 CSS 깨짐)."""
    head, defs, chrome, tail = reco_gc._skeleton()
    saved = list(reco_gc._SK)
    try:
        for link in ('href="../css/style.css"', 'href="../css/style.css?v=20270102b"'):
            import re as _re
            h2 = _re.sub(r'href="\.\./css/style\.css[^"]*"', link, head)
            reco_gc._SK[:] = [(h2, defs, chrome, tail)]
            h = reco_gc.render(D, None, (1, 2, 3), {"t": "tok"})
            assert 'href="/w1/css/style.css' in h and "../css/" not in h
            assert "/reco-gc/gc-extra.css?v=" in h and "/reco-gc/gc-anim.css?v=" in h
    finally:
        reco_gc._SK[:] = saved


def test_audit_0102_guide_ids_header_and_season_tacs():
    """1-2 전수 점검: 개척 가이드용 사용 안내가 같이 붙지 않고, id가 겹치지 않고, 이름 없는 '내 님'·'본계 (본계)'가 안 나오고, 시뮬레이션 전법은 그 시즌 것만."""
    import copy, re as _re
    d = copy.deepcopy(D)
    d["all"]["s"].append({"n": "훗날전법", "type": "지휘", "grade": "전설", "trait": "방어", "desc": "설명", "season": 5})
    d["who"] = "내"; d["accts"] = [{"cid": "7", "name": "부계A"}]; d["mainName"] = ""
    h = reco_gc.render(d, None, (1, 2, 3, 5), {"t": "tok", "s": "3"})
    assert h.count("/pg/pageguide.js") == 1 and 'data-page="gaecheok"' not in h
    ids = _re.findall(r'\sid="([^"]+)"', h)
    assert len(ids) == len(set(ids)), [i for i in set(ids) if ids.count(i) > 1]
    assert "내 님" not in h and "본계 (본계)" not in h and ">본계</option>" in h
    i = h.index("window.GCDATA=") + len("window.GCDATA=")
    g = json.JSONDecoder().raw_decode(h[i:])[0]
    names = [n for _t, L in g["tacs"] for n in L]
    assert "허점 공략" in names and "훗날전법" not in names


def test_engine_reco_is_wip_alert_only():
    """1-2 두배님: 엔진 추천(덱 전수 분석)은 작업 중 — 누르면 알림만, 분석·결제 페이지(/opt)로 가는 주소가 없어야 한다."""
    h = reco_gc.render(D, None, (1, 2, 3, 5), {"t": "tok", "s": "3"})
    assert "/opt?" not in h and "엔진 추천 (작업 중)" in h and "onclick=\"alert(" in h
    assert "모의 승률 순" not in h


def test_season_view_and_owned_summary_card():
    """1-2 두배님: 고른 시즌까지 나온 장수·전법만 보이고, 보유가 없을 때만 02장 '보유 등록' 단추가 보인다."""
    import copy
    d = copy.deepcopy(D)
    d["all"]["h"].append({"n": "나중장수", "nation": "위", "pos": "전열", "troop": "기병", "season": 5})
    h = reco_gc.render(d, None, (1, 2, 3, 5), {"t": "tok", "s": "3"})
    assert 'data-rh="나중장수"' not in h and 'data-rh="유비"' in h
    assert '<div data-rkx="reco">' in h and '<div data-rkx="reg" hidden>' in h
    d["season"] = 5; assert 'data-rh="나중장수"' in reco_gc.render(d, None, (1, 2, 3, 5), {"t": "tok", "s": "5"})
    e = copy.deepcopy(D); e["own"] = {"h": [], "s": [], "tr": {}}
    h = reco_gc.render(e, None, (1, 2, 3, 5), {"t": "tok", "s": "3"})
    assert '<div data-rkx="reco" hidden>' in h and '<div data-rkx="reg">' in h


def test_tier_marks_for_grayscale():
    """1-2 두배님: 티어덱의 장수 사진·추천 전법에 흑백 표시용 이름표(data-oh / data-os)가 붙는다."""
    h = reco_gc.render(D, None, (1, 2, 3, 5), {"t": "tok", "s": "3"})
    assert 'data-oh="유비"' in h and 'data-os="허점 공략"' in h


def test_tools_open_in_new_look():
    """1-2 두배님: 추천 페이지에서 편성기 등 도구로 넘어가면 새 화면 모양(from=gc)으로 연다."""
    import reco_web
    h = reco_gc.render(D, None, (1, 2, 3, 5), {"t": "tok", "s": "3"})
    assert "ui=old&amp;from=gc&amp;tab=build" in h and "from=gc&amp;tab=market" in h
    o = reco_web.render({"units": [], "rank": {"decks": [], "tacs": [], "syn": []}, "t": "", "season": 3, "who": "", "stone": ""})
    assert "GCSKIN" in o and "gc-top" in o and "html.gc{" in o and "← 추천 페이지" in o
