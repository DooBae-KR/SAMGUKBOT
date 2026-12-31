"""맹 구성: bot.py의 흡수 등록 함수(absorb_apply / absorb_edit / absorb_delete)를 가짜 저장소·DB로 돌려 본다(discord 없이 함수만 꺼내 실행)."""
import ast, pathlib, urllib.parse, people

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = (ROOT / "bot.py").read_text("utf-8")
WANT = {"absorb_items", "absorb_view", "absorb_apply", "absorb_edit", "absorb_delete"}


def load(notes, emp_add=None):
    st, calls = {}, []
    def req(method, path, body=None, prefer=None, cache=0):
        calls.append((method, path, body))
        t = path.split("?")[0]
        if method == "GET" and t == "sam_person_note":
            if "from_alliance=eq." in path:
                want = urllib.parse.unquote(path.split("from_alliance=eq.")[1].split("&")[0])
                return [{"cid": c} for c, f in notes.items() if f == want]
            return [{"cid": c, "note": "", "from_alliance": f} for c, f in notes.items()]
        if method == "POST" and t == "sam_person_note":
            for r in body: notes[r["cid"]] = r["from_alliance"]
        if method == "DELETE" and t == "sam_person_note":
            for c in list(notes):
                if c in urllib.parse.unquote(path): notes.pop(c)
        if method == "GET" and t == "sam_emp_left": return []
        return []
    ns = {"people": people, "urllib": urllib, "DB_PATH": pathlib.Path("x"), "_sb_req": req,
          "_sb_all": lambda path, page=1000: req("GET", path), "set_gid": lambda g: None,
          "store_get": lambda n, p, d: st.get(n, d), "store_set": lambda n, p, d: st.__setitem__(n, d),
          "_sb_cache_clear": lambda: None, "_HR_PAGE": {},
          "member_import": lambda gid, ppl, apply: {"add": [{"c": c} for c, n, j in ppl], "have": [], "bl": [], "dup": []}}
    code = [ast.get_source_segment(SRC, n) for n in ast.parse(SRC).body if isinstance(n, ast.FunctionDef) and n.name in WANT]
    assert len(code) == len(WANT)
    exec("ABSORB_PATH = None\n" + "\n".join(code), ns)
    return ns, st


def test_apply_tags_adds_and_records():
    notes = {"2": "은하맹"}
    ns, st = load(notes)
    pl = {"tag": [{"c": "1", "n": "가", "j": ""}], "same": [], "other": [{"c": "2", "n": "나", "j": "", "o": "은하맹"}], "add": [{"c": "3", "n": "다", "j": ""}], "bl": [{"c": "4", "n": "라", "j": ""}]}
    n, k = ns["absorb_apply"](7, pl, "새벽맹", "2026-12-20", True, False, "두배")
    assert (n, k) == (2, 1) and notes == {"1": "새벽맹", "2": "은하맹", "3": "새벽맹"}
    it = st["absorb"]["items"]
    assert len(it) == 1 and it[0]["name"] == "새벽맹" and it[0]["cids"] == ["1", "2", "3"]          # 블랙리스트는 기록에서도 뺀다


def test_rename_and_delete():
    notes = {"1": "새벽맹", "3": "새벽맹", "5": "은하맹"}
    ns, st = load(notes)
    st["absorb"] = {"items": [{"name": "새벽맹", "date": "2026-12-20", "cids": ["1", "3"]}]}
    assert ns["absorb_edit"](7, "새벽맹", "새벽", "2026-12-19", "두배") == 2
    assert notes == {"1": "새벽", "3": "새벽", "5": "은하맹"} and st["absorb"]["items"][0]["name"] == "새벽" and st["absorb"]["items"][0]["date"] == "2026-12-19"
    assert ns["absorb_delete"](7, "새벽", True, "두배") == 2
    assert notes == {"5": "은하맹"} and st["absorb"]["items"] == []
