"""페이지 사용 안내(pageguide/): 안내 글 형식과 봇이 내주는 파일이 맞는지."""
import json
from pathlib import Path

PG = Path(__file__).resolve().parent.parent / "pageguide"
PAGES = ("hr", "admin", "reco", "recotools", "gaecheok", "me")


def test_guides_json_has_every_page():
    G = json.loads((PG / "guides.json").read_text("utf-8"))
    for p in PAGES:
        g = G[p]
        assert g["title"] and g["intro"] and g["cmd"].startswith("/"), p
        assert len(g["does"]) == 3, p                      # 디스코드 메시지와 첫 화면 카드에 같은 세 줄
        for st in g.get("steps", []): assert st["el"] and st["title"] and st["text"], p
        for t in g.get("tabs", []): assert t["panel"] and t["text"], p


def test_tool_variants_cover_reco_tools():
    G = json.loads((PG / "guides.json").read_text("utf-8"))["recotools"]
    for k in ("build", "market", "board", "strat", "ym", "chart", "mx", "devg"):
        v = G["variants"][k]; assert len(v["does"]) == 3 and v["steps"], k
    assert set(G["current"][1].values()) <= set(G["variants"])


def test_assets_exist_and_read_page_name():
    js = (PG / "pageguide.js").read_text("utf-8")
    assert "data-page" in js or "dataset.page" in js
    assert (PG / "pageguide.css").read_text("utf-8").count(".pg-fab") >= 1
