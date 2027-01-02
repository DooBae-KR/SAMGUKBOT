"""부맹(2군…) 인원의 디스코드 인증·서비스: 본맹 명단에 없어도 그 서버에 등록된 부맹 명단에 있으면 찾는다(bot.py의 roster_find·roster_info·my_title·me_facts)."""
import ast, contextvars, pathlib, re, types, units
import hr_agent

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = (ROOT / "bot.py").read_text("utf-8")
WANT = {"unit_parent", "units_get", "_units_index", "units_put", "unit_ensure_roster", "roster_find", "roster_info", "title_norm", "my_title", "me_facts"}
P = 1000


class Roster:
    @staticmethod
    def norm_uid(v): return re.sub(r"\s+", "", str(v or "")).lstrip("'")


def load(verified=None):
    store, rosters, loaded = {}, {}, []
    def roster_for(g): return rosters.setdefault(g, types.SimpleNamespace(by_uid={}, members=[], jobs=[]))
    guild = types.SimpleNamespace(get_member=lambda i: types.SimpleNamespace(id=i))
    ns = {"units": units, "Roster": Roster, "_CTX": contextvars.ContextVar("g", default=P), "UNIT_PARENT": {}, "UNIT_HAS": set(),
          "UNITS_PATH": None, "ME_PATH": None, "_HR_PAGE": {}, "log": types.SimpleNamespace(exception=print, warning=print),
          "roster_for": roster_for, "roster_load_db": lambda g: loaded.append(g), "bot": types.SimpleNamespace(get_guild=lambda g: guild),
          "bl_get": lambda c: None, "db_load": lambda: {"uid": dict(verified or {})}}
    ns["cur_gid"] = lambda: ns["_CTX"].get()
    ns["set_gid"] = lambda g: ns["_CTX"].set(int(g))
    ns["roster"] = types.SimpleNamespace()
    ns["store_get"] = lambda n, p, d: store.get((ns["_CTX"].get(), n), d)
    ns["store_set"] = lambda n, p, d: store.__setitem__((ns["_CTX"].get(), n), d)
    code = [ast.get_source_segment(SRC, n) for n in ast.parse(SRC).body if isinstance(n, ast.FunctionDef) and n.name in WANT]
    assert len(code) == len(WANT)
    exec("\n".join(code), ns)
    # me_facts는 지금 서버 명단(roster 프록시)을 본다: 테스트에서는 지금 맹 ID의 명단으로 연결
    ns["roster"] = type("RP", (), {"__getattr__": lambda self, k: getattr(roster_for(ns["_CTX"].get()), k)})()
    return ns, roster_for, loaded


def with_unit(ns, name="부맹"):
    d, a = units.add({}, P, name, "", -5)
    ns["_CTX"].set(P); ns["units_put"](P, d)
    return a


def test_main_roster_first_and_no_unit_unchanged():
    ns, rf, _ = load()
    rf(P).by_uid["111"] = {"name": "본맹원", "job": "천공", "title": ""}
    assert ns["roster_find"]("111") == ({"name": "본맹원", "job": "천공", "title": ""}, P)
    assert ns["roster_find"]("222") == (None, P)                       # 부맹이 없으면 예전처럼 본맹만


def test_unit_member_found_from_main_server():
    ns, rf, loaded = load()
    a = with_unit(ns)
    rf(a).by_uid["222"] = {"name": "부맹원", "job": "신궁", "title": "맹주"}
    info, u = ns["roster_find"](" 222 ")
    assert info["name"] == "부맹원" and u == a                       # 본맹 서버(디스코드)에서 인증해도 부맹 명단에서 찾는다
    assert ns["roster_find"]("222", a)[1] == a                        # 부맹 ID로 물어도 같은 서버의 명단을 본다
    assert ns["roster_info"]("222")["name"] == "부맹원" and ns["roster_info"]("999") == {}
    assert ns["roster_find"]("999", None, True) == (None, P) and loaded == []    # 이미 올라온 부맹 명단은 다시 읽지 않는다
    rf(a).by_uid.clear()
    assert ns["roster_find"]("999") == (None, P) and loaded == []                 # load=False면 DB를 읽지 않는다
    assert ns["roster_find"]("999", None, True) == (None, P) and loaded == [a]    # load=True면 빈 부맹 명단을 DB에서 올린다


def test_unit_member_passes_me_page_and_title():
    ns, rf, _ = load({"222": "77"})
    a = with_unit(ns)
    rf(a).by_uid["222"] = {"name": "부맹원", "job": "신궁", "title": "부 맹주"}
    facts, _m = ns["me_facts"](P, "222", "77")
    assert facts["in_roster"] and hr_agent.check(facts) == (True, "")   # 내정보: 명단 밖으로 막히지 않음
    assert ns["my_title"]("77") == "부맹주"                              # 직책 기준 명령어 권한도 부맹 직책으로
    facts, _m = ns["me_facts"](P, "333", "77")
    assert not facts["in_roster"]                                          # 어느 명단에도 없으면 그대로 막힘


def test_verify_and_sync_use_unit_rosters():
    """인증(VerifyModal)·역할 동기화·이탈 처리·외교관 인증이 본맹 명단만 보지 않는지 코드로 확인."""
    seg = {n.name: ast.get_source_segment(SRC, n) for n in ast.walk(ast.parse(SRC)) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))}
    assert "roster_find" in seg["VerifyModal"]
    assert "roster_find(uid, guild.id)" in seg["sync_members"] and "roster.by_uid.get(uid)" not in seg["sync_members"]
    assert "roster_find(uid, gid)" in seg["lv_apply"]
