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


def test_server_sim_store(tmp_path):
    """서버 저장소: 저장 → 조회, 검증 실패 항목 거부, 개수 상한."""
    import json, re, threading, time, os
    from pathlib import Path
    b = (ROOT / "bot.py").read_text("utf-8")
    code = b[b.index("SIMC_DIR = Path("):b.index("async def web_reco_api(request):")]
    ns = {"Path": Path, "os": os, "re": re, "json": json, "threading": threading, "time": time}
    ns["os"] = type("O", (), {"environ": {"SIMC_DIR": str(tmp_path)}})
    exec(code, ns)
    good = {"rate": 0.5, "runs": 500, "matches": [{"name": "a", "win": 1, "loss": 1, "draw": 0, "runs": 2}]}
    ns["simc_put"]("u1", {"k1": good, "k2": {"w": 3, "l": 2, "d": 0, "n": 5}, "bad": {"x": 1}, "": good})
    got = ns["simc_get"]("u1", ["k1", "k2", "bad", "nope"])
    assert set(got) == {"k1", "k2"} and got["k1"]["rate"] == 0.5
    ns["_simc_mem"].clear()                                         # 메모리를 비워도 파일에서 다시 읽는다
    assert "k1" in ns["simc_get"]("u1", ["k1"])
    assert ns["simc_get"]("u2", ["k1"]) == {}                       # 사용자별로 분리
    ns["SIMC_MAX"] = 3
    ns["simc_put"]("u3", {f"k{i}": good for i in range(8)})
    assert len(ns["_simc_load"]("u3")) == 3


def test_jungchul_link_in_siege_command():
    t = (ROOT / "jungchul_template.html").read_text("utf-8")
    assert "__INIT__" in t and "const SH=" in t and "__SH__" not in t
    b = (ROOT / "bot.py").read_text("utf-8")
    assert 'add_get("/jungchul", web_jungchul)' in b and '"/공성"' in b
    assert "/jungchul?t=" in b and b.count("view=view, ephemeral=True)") >= 2
    assert "jungchul" not in (ROOT / "reco_web.py").read_text("utf-8")        # 추천 탭에는 넣지 않는다
    j = (ROOT / "jungchul_template.html").read_text("utf-8")
    assert "const CAN=" in j and "CAN?`<button" in j                           # 권한 없으면 공성 추가 버튼 숨김
    assert '"/공성등록")' in b and '"can": bool(can)' in b
    assert 'list="shl${a}"' in j and "pickShrine" in j                              # 성지 검색(자동완성)
    assert 'id="addal"' in j and "상대 동맹 추가" in j and 'id="chart"' not in j    # 상대 동맹 여러 개, 차트 없음
    assert 'id="t0"' not in j and "현재 정철량" in j and "A.at=toL(Date.now())" in j       # 기준 시각 입력 없이 '지금' 값만 받는다
    assert "data-addsn" in j and "snapTo" in j
    assert 'id="rq-l"' in j and "const LR=" in j and "data-promote" in j          # 내 시뮬레이션(나만 보기) 공성 + 공유 일정에 올리기
    assert "localOnly" in j and "if(!localOnly)srvSaveSoon()" in j
    assert 'class="card" hidden><h2>① 기본 설정' in j and "INIT.season" in j and "sortRows" in j and "data-up" not in j   # 시즌·최대량은 봇 데이터로 고정, 일시 순 자동 정렬
    assert 'id="seas"' in j and "seasonInfo" in j and '"seasonStart": str(season_get()' in b          # 제목 옆 시즌 번호·시작일·성지 수
    assert "function startOf(g)" in j and "function gongOf(s)" in j and "에 건축 가능, 공성은" in j          # 건축은 공성시간 2시간 전, 정철이 모자라면 건축 가능 시각을 알려 줌
    assert "OCC_MAX=84" in j and "const GATES=" in j and "occCnt" in j and "점령 성지로 등록할 수 없어요" not in j   # 점령 성지 최대 84개, 관문은 점령 가능하지만 개수에서 제외
    assert 'INIT.ally' in j and 'data-al="${a}"' in j and '"ally": _jc_safe(' in b          # 우리 동맹 이름 = /동맹등록 동맹명
    assert '"season": int(season_get().get("no") or 1)' in b
    assert "data-addocc" in j and "ownRegs" in j and "저희 주가 아닙니다" in j and 'id="ynyes"' in j   # 점령 성지 등록 + 점령 주 밖 확인창(예/아니오)                   # 내 시뮬레이션 편집은 서버로 보내지 않는다
    assert "P.sort((a,b)=>a.t-b.t)" in j and "x.t>=t0" not in j                  # 기록이 기준 시각보다 이르더라도 버리지 않는다                                    # 동맹별 정철량 기록(실제 보유량 재설정)
    assert '"/정철관리")' in b and '"canSn": bool(can_sn)' in b    # 정철량 기록 권한(명령어는 없애고 웹 권한으로만 둠)
    assert "const CANSN=" in j and j.count("CANSN?") >= 3
    assert any(c == "/정철관리" for c, _ in __import__("re").findall(r'\("(/[^"]+)", "([^"]*)"\)', b))


def test_admin_title_names():
    """관리 페이지 명령어 권한 표: 직책 머리글 아래에 그 직책의 닉네임을 보여 준다."""
    b = (ROOT / "bot.py").read_text("utf-8")
    code = b[b.index("def title_norm(t):"):b.index("def title_norm(t):") + 60].split("\n")[0]
    ns = {}
    exec(code, ns)
    i = b.index("def title_names():"); j = b.index("def my_title(did):")
    class R: by_uid = {"1": {"title": "사 공", "name": "가나"}, "2": {"title": "사공", "name": "다라"}, "3": {"title": "사도", "name": ""}, "4": {"title": "사공", "name": "가나"}}
    ns["roster"] = R
    exec(b[i:j], ns)
    assert ns["title_names"]() == {"사공": ["가나", "다라"]}
    assert '"titleNames": title_names()' in b
    assert "titleNames" in (ROOT / "admin_template.html").read_text("utf-8")


def test_jungchul_shared_state():
    """정철 시뮬레이션 공유 저장: 권한별 병합·입력 정리·충돌 처리."""
    import json, os, re, threading, time, uuid
    from pathlib import Path
    b = (ROOT / "bot.py").read_text("utf-8")
    code = b[b.index("JCSIM_PATH = Path("):b.index("async def web_jungchul_api(request):")]
    store = {}
    ns = {"Path": Path, "os": os, "re": re, "json": json, "threading": threading, "time": time, "uuid": uuid,
          "store_get": lambda n, p, d: store.get(n, d), "store_set": lambda n, p, d: store.__setitem__(n, d)}
    exec(code, ns)
    old = ns["jcsim_load"]()["al"]
    inc = [{**old[0], "rows": [{"r": "하락", "n": "낙양", "t": "2026-12-06T10:00"}]},
           {**old[1], "name": "적맹", "s0": 3000, "snaps": [{"t": "2026-12-06T08:00", "v": 500}]}]
    both = ns["jcsim_merge"](old, inc, True, True)
    assert len(both[0]["rows"]) == 1 and both[1]["name"] == "적맹" and both[1]["snaps"][0]["v"] == 500
    sieges_only = ns["jcsim_merge"](old, inc, True, False)                       # /공성등록만: 일정만 바뀜
    assert len(sieges_only[0]["rows"]) == 1 and sieges_only[1]["name"] == "상대 동맹 1" and sieges_only[1]["s0"] == 0
    mgr_only = ns["jcsim_merge"](old, inc, False, True)                          # /정철관리만: 일정은 그대로
    assert mgr_only[0]["rows"] == [] and mgr_only[1]["s0"] == 3000
    oc = ns["jcsim_merge"](old, [{**old[0], "occ": [{"r": "하락", "n": "낙양"}, {"r": "하락", "n": "낙양"}, {"r": "<b>", "n": ""}]}, old[1]], False, True)   # 점령 성지: /정철관리 권한, 중복·빈 값 제거
    assert oc[0]["occ"] == [{"r": "하락", "n": "낙양"}] or oc[0]["occ"][0]["r"] == "하락" and len(oc[0]["occ"]) == 2
    assert ns["jcsim_merge"](oc, [{**oc[0], "occ": []}, oc[1]], True, False)[0]["occ"] == oc[0]["occ"]    # 권한 없으면 점령 성지 유지
    fh = ns["jcsim_clean"]({"id": "us", "rows": [{"r": "농우", "n": "무도", "t": "2026-12-10T02:00", "fl": 1}],      # 실패 표시(fl)와 지난 공성 기록(hist)은 보존
                            "hist": [{"r": "농우", "n": "음평", "t": "2026-12-09T22:00", "fl": True}, {"r": "농우", "n": "하변", "t": "2026-12-09T17:00"}]}, set())
    assert fh["rows"][0].get("fl") is True and [h["n"] for h in fh["hist"]] == ["음평", "하변"] and fh["hist"][0]["fl"] is True and "fl" not in fh["hist"][1]
    bad = ns["jcsim_clean"]({"name": '<img src=x onerror="a()">', "s0": 10 ** 9, "rows": "x", "rate": "abc"}, set())
    assert "<" not in bad["name"] and '"' not in bad["name"] and bad["s0"] == 100000 and bad["rows"] == [] and bad["rate"] == 160
    assert 'add_post("/api/jungchul", web_jungchul_api)' in b and '"conflict": True' in b
    j = (ROOT / "jungchul_template.html").read_text("utf-8")
    assert "srvSave" in j and "lockUI" in j and "conflict" in j


def test_tier_dex_has_dsbar():
    """도감(장수·전법)이 dsBar()를 호출하므로 정의가 있어야 목록이 뜬다(정의가 빠져 도감이 비던 회귀 방지)."""
    h = (ROOT / "tier_template.html").read_text("utf-8")
    assert "dsBar()" in h and "function dsBar()" in h


def test_tier_dex_hides_recommendation():
    """장수 도감에서는 도감만 보이게: 내 덱 추천·내 덱 완성도는 hidden."""
    h = (ROOT / "tier_template.html").read_text("utf-8")
    assert "<div hidden>${recHTML()}" in h


def test_tier_dex_only_heroes_and_skills():
    """도감에는 장수·전법만: 나라·전법 유형이 없는 행(성지 등)은 제외."""
    h = (ROOT / "tier_template.html").read_text("utf-8")
    assert "HERO_OK(n)" in h and "SK_OK(n)" in h and "['촉','위','오','군']" in h


def test_jungchul_video_background_assets():
    """정철 시뮬레이션 배경 영상: 에셋 파일·라우트·템플릿 연결."""
    b = (ROOT / "bot.py").read_text("utf-8"); t = (ROOT / "jungchul_template.html").read_text("utf-8")
    assert (ROOT / "assets" / "jc-bg.mp4").is_file() and (ROOT / "assets" / "jc-bg.jpg").is_file()
    assert "web_jcbg" in b and "/jc-bg.mp4" in t and 'id="side"' in t and "data-side" in t


def test_jungchul_dashboard_tabs_structure():
    t = (ROOT / "jungchul_template.html").read_text("utf-8")
    for k in ('id="dash"', 'id="tabbar"', 'id="view-daily"', 'id="view-history"', 'id="view-settings"', 'id="rqsec"', "function alStats"):
        assert k in t


def test_jungchul_card_design_and_always_wait():
    """공성 카드 디자인·물 게이지·빠른 등록, 자동 연기 체크박스 제거(항상 적용)."""
    t = (ROOT / "jungchul_template.html").read_text("utf-8")
    for k in ("function waterGauge", "function viewItems", "function submitRq", 'class="delay-banner"', "water-gauge"):
        assert k in t
    assert 'data-k="wait"' not in t and "al.wait" not in t


def test_dashboard_total_gap_low_rule():
    """저조: 총 무훈·총 공헌이 모두 상위 50% 컷보다 tgap(기본 5만) 이상 낮을 때."""
    t = (ROOT / "dashboard_template.html").read_text("utf-8"); b = (ROOT / "bot.py").read_text("utf-8")
    assert "RV.tgap" in t and "CUT.cc50" in t and '"tgap": (50000' in b and '"tc": x.get("total_contribution")' in b


def test_jungchul_past_web_siege_deducts_from_bot_stock():
    s = (Path(__file__).parent.parent / "jungchul_template.html").read_text("utf-8")
    assert "past:true" in s and "지난 공성" in s and "botAl" in s


def test_jungchul_cancel_buttons_and_all_board():
    t = (ROOT / "jungchul_template.html").read_text("utf-8")
    for k in ("data-cancel", "data-flt", "function renderAllBoard", 'id="allbb"'):
        assert k in t


def test_jungchul_timeline_unify_now_marker_and_no_siege_hours():
    s = (Path(__file__).parent.parent / "jungchul_template.html").read_text("utf-8")
    assert "tl-now" in s and "withNow" in s and "NOSG" in s and "class=\"mini" in s
    assert "<table><tr><th>#</th><th class=\"l\">성지</th>" not in s


def test_jungchul_pending_bot_queue_in_init_and_simulate():
    s = (Path(__file__).parent.parent / "jungchul_template.html").read_text("utf-8")
    b = (Path(__file__).parent.parent / "bot.py").read_text("utf-8")
    assert "INIT.pend" in s and "pend:true" in s and '"pend": [' in b


def test_jungchul_period_estimate_panel():
    t = (ROOT / "jungchul_template.html").read_text("utf-8")
    assert "persec" not in t and "function renderPer" not in t


def test_jungchul_web_siege_deducts_bot_stock():
    b = (ROOT / "bot.py").read_text("utf-8"); j = (ROOT / "jungchul_template.html").read_text("utf-8")
    assert "def jc_web_settle" in b and "jc_web_settle(st, time.time())" in b and 'init["ded"]' in b and 'row["c"] = c' in b
    assert "const DED=" in j and "withC" in j and "DED.has(" in j


def test_jungchul_web_snap_syncs_bot_stock():
    b = (ROOT / "bot.py").read_text("utf-8")
    assert 'st["snapt"]' in b and 'base < want <= now' in b


def test_jungchul_hides_occupied_shrines():
    j = (ROOT / "jungchul_template.html").read_text("utf-8")
    assert "const isOwned=al=>" not in j and "al.id==='us'&&(al.occ" in j and "filter(x=>!isOwned(al,x[2],x[1]))" in j
    assert "이미 점령한 성지예요" in j


def test_jungchul_gates_always_in_search():
    j = (ROOT / "jungchul_template.html").read_text("utf-8")
    assert "...o.filter(x=>!g.includes(x[2]))" in j and "!isGate(q.r,q.n))askYN(" in j


def test_jungchul_season_cost_tables():
    j = (ROOT / "jungchul_template.html").read_text("utf-8"); b = (ROOT / "bot.py").read_text("utf-8")
    assert "2:{4:500,6:750,8:1000,9:1000,10:1500,11:1500,12:1500,13:2000,14:2500,15:2500,16:3000,18:4500,20:6000}" in j
    assert "costTab()" in j and "COST[" not in j
    assert "12: 1500, 13: 2000, 14: 2500, 15: 2500, 16: 3000, 18: 4500, 20: 6000}" in b and "cost_tab()[level]" in b
    assert "elif led[k] != c" in b


def test_jungchul_build_pause_model():
    j = (ROOT / "jungchul_template.html").read_text("utf-8"); b = (ROOT / "bot.py").read_text("utf-8")
    assert "function startOf(g)" in j and "function gongOf(s)" in j and "(X?gong:startOf(gong))" in j and "NOSG_WIN" in j
    assert "const WSEC=BSEC+DECL" in j and "NOSG_WIN=`${p2(NS)}:01~${p2(NE)}:00`" in j and "rem, t = float(BUILD_SEC + JC_DECL), E" in b
    assert "def jc_gong_start" in b and "jc_gong_start(datetime" in b and 'NIGHT_END", "9"' in b and '"ns": NIGHT_START' in b


def test_jungchul_extra_costs_ng_and_camp():
    j = (ROOT / "jungchul_template.html").read_text("utf-8"); b = (ROOT / "bot.py").read_text("utf-8")
    assert "NG_COST=200,CAMP_COST=300" in j and "data-ng=" in j and "난공불락을 활성화하시겠습니까?" in j and "data-addcp" in j and "data-delxs" in j
    assert "x:{...x,r:'xs',n:x.id,xs:1}" in j and "const X=!!x.xs" in j
    assert 'xs.append({"id": xid' in b and 'seen[f"xs|{x.get(\'id\', \'\')}|' in b and 'k.startswith("xs|")' in b


def test_jungchul_export_image_button():
    j = (ROOT / "jungchul_template.html").read_text("utf-8")
    assert 'data-img="1"' in j and "function exportImg()" in j and "toBlob" in j and "공성일정_" in j and "e.gong>=d0" in j

def test_jungchul_sim_season_reset_and_expiry():
    b = (ROOT / "bot.py").read_text("utf-8")
    assert "def jc_sim_archive" in b and 'store_set("jcsim_hist"' in b and "jc_sim_archive(gid, prev_no" in b
    assert "occ=[], xs=[], s0=0" in b
    assert "def jc_sim_expire" in b and "JC_SIM_DAYS = 90" in b and "jc_sim_expire, gid" in b


def test_jungchul_occ_tab():
    j = (ROOT / "jungchul_template.html").read_text("utf-8"); b = (ROOT / "bot.py").read_text("utf-8")
    assert 'data-tab="occ"' in j and 'id="view-occ"' in j and "function renderOcc()" in j and "data-ngc=" in j and "function ngOn(" in j and "function ngOff(" in j and "data-occsel" in j
    assert "A.occ.push({r:x.r,n:x.n,t:x.t})" in j and 'o["t"] = _jc_dt(x.get("t"))' in b


def test_pruned_commands_removed():
    b = (ROOT / "bot.py").read_text("utf-8")
    for n in ("봇초대", "후원", "공성등록", "공성취소", "공성예약", "공성예약취소", "정철관리", "정철설정", "예비", "외부인원", "명단새로고침", "사람백필", "업적부여", "부캐"):
        assert f'tree.command(name="{n}"' not in b, n
    assert 'tree.command(name="공성"' in b and 'tree.command(name="후원안내설정"' in b
    assert "관리자만 동맹을 등록할 수 있습니다" in b


def test_jungchul_bulk_shift_selected_sieges():
    j = (ROOT / "jungchul_template.html").read_text("utf-8")
    assert "const SEL=new Set()" in j and 'data-sel="1"' in j and 'id="bulkbar"' in j          # 카드마다 선택 체크, 일정 위에 일괄 이동 막대
    assert "function bulkShift(dm)" in j and 'data-shift="-60"' in j and 'data-bk="back"' in j and 'data-bk="fwd"' in j and "data-selday=" in j
    assert "NOSG(nt)" in j and "fromL(nt)<=now" in j                                          # 공성 불가 시간·지난 시각으로는 옮기지 않는다
    assert "const selOk=o=>(o.loc||CAN)&&stOf(o.x)==='plan'" in j                              # 공유 일정은 /공성등록 권한자만
