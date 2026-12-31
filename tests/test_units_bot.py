"""한 서버 안의 1군·2군: bot.py의 간부 권한(staff_ok_uid)·맹 보기(unit_mode_uid)·맹 고르기(units_view)를 가짜 디스코드 서버로 돌려 본다."""
import ast, contextvars, pathlib, types, units

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = (ROOT / "bot.py").read_text("utf-8")
WANT = {"unit_parent", "units_get", "_units_index", "units_put", "unit_admin_uid", "unit_mode_uid", "unit_label", "unit_home", "units_view",
        "staff_ok_uid", "_staff_ok_uid0", "unit_ensure_roster", "units_admin_state"}
P = 1000


def member(i, admin=False, officer=True):
    return types.SimpleNamespace(id=i, bot=False, display_name=f"u{i}", guild_permissions=types.SimpleNamespace(administrator=admin),
                                 roles=[types.SimpleNamespace(name="간부")] if officer else [])


def load(store):
    mem = {1: member(1, admin=True), 11: member(11), 22: member(22), 33: member(33, officer=False)}
    guild = types.SimpleNamespace(get_member=lambda i: mem.get(int(i)), members=list(mem.values()))
    rosters = {}
    ns = {"units": units, "_CTX": contextvars.ContextVar("g", default=P), "UNIT_PARENT": {}, "UNIT_HAS": set(), "PERM": set(), "OFFICER_ROLE": "간부",
          "UNITS_PATH": None, "_HR_PAGE": {}, "PUBLIC_URL": "https://x", "log": types.SimpleNamespace(exception=print, warning=print),
          "bot": types.SimpleNamespace(get_guild=lambda g: guild), "user_grants": lambda uid: set(), "cmd_titles": lambda cmd: set(), "my_title": lambda uid: "",
          "hr_token": lambda uid, exp, g: f"{uid}.{exp}.{g}", "roster_for": lambda g: rosters.setdefault(g, types.SimpleNamespace(by_uid={1: 1}, members=[1, 2])),
          "roster_load_db": lambda g: None}
    ns["store_get"] = lambda n, p, d: store.get((ns["_CTX"].get(), n), d)
    ns["store_set"] = lambda n, p, d: store.__setitem__((ns["_CTX"].get(), n), d)
    code = [ast.get_source_segment(SRC, n) for n in ast.parse(SRC).body if isinstance(n, ast.FunctionDef) and n.name in WANT]
    assert len(code) == len(WANT)
    exec("\n".join(code), ns)
    return ns


def test_without_second_unit_nothing_changes():
    ns = load({})
    assert ns["staff_ok_uid"](P, 11, "/인사") and not ns["staff_ok_uid"](P, 33, "/인사")
    assert ns["unit_mode_uid"](P, 11) == "edit" and ns["units_view"](P, 11, 9) is None
    assert ns["units_view"](P, 1, 9) is None                                             # 부맹이 없으면 맹 고르기도 없음
    st = ns["units_admin_state"](P)                                                       # 관리 페이지 '부맹 등록'
    assert [u["name"] for u in st["list"]] == ["본맹"] and {o["id"] for o in st["officers"]} == {"1", "11", "22"}


def test_officers_manage_only_their_unit():
    ns = load({})
    d, a = units.add({}, P, "2군", "", -5)
    d = units.set_staff(d, P, 22, a)
    ns["_CTX"].set(P); ns["units_put"](P, d)
    assert ns["UNIT_PARENT"] == {a: P} and P in ns["UNIT_HAS"]
    s = ns["staff_ok_uid"]
    assert s(P, 11, "/외부인원") and not s(a, 11, "/외부인원")          # 1군 간부: 1군 관리, 2군은 못 고침
    assert ns["unit_mode_uid"](a, 11) == "view"                          # …보기만
    assert s(a, 22, "/외부인원") and not s(P, 22, "/외부인원")            # 2군 간부: 2군만
    assert ns["unit_mode_uid"](P, 22) is None
    assert s(a, 1, "/외부인원") and s(P, 1, "/외부인원")                  # 서버 관리자: 모두
    assert not s(a, 33, "/인사")                                          # 간부가 아니면 그대로 못 함
    assert ns["unit_home"](P, 22) == a and ns["unit_home"](P, 11) == P
    v1 = ns["units_view"](P, 11, 9); v2 = ns["units_view"](a, 22, 9)
    assert [(u["name"], u["mode"]) for u in v1["list"]] == [("본맹", "edit"), ("2군", "view")]
    assert [(u["name"], u["mode"]) for u in v2["list"]] == [("2군", "edit")] and not v2["admin"]
    assert ns["unit_label"](a) == "2군"
