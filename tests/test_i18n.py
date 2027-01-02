"""다국어 인증 문구(i18n.py)·번역(translate.py)·bot.py 연결 확인."""
import ast, importlib, io, json, pathlib, re

import i18n

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = (ROOT / "bot.py").read_text("utf-8")


def test_every_text_has_all_languages_and_same_placeholders():
    for key, d in i18n.T.items():
        assert set(d) == set(i18n.LANGS), key
        ph = {l: sorted(re.findall(r"\{(\w+)\}", s)) for l, s in d.items()}
        assert len({tuple(v) for v in ph.values()}) == 1, (key, ph)
    assert i18n.t("zh-TW", "tries_left", err="x", n=2) == "❌ x（剩餘嘗試次數：2）"
    assert i18n.t("fr", "blocked") == i18n.T["blocked"]["ko"]             # 모르는 언어는 한국어


def test_norm_and_locale():
    assert i18n.norm("zh_CN") == i18n.norm("中国") == "zh-CN"
    assert i18n.norm("zh-Hant") == i18n.norm("台灣") == "zh-TW"
    assert i18n.norm(None) == i18n.norm("en") == "ko"
    assert i18n.from_locale("zh-TW") == "zh-TW" and i18n.from_locale("zh-CN") == "zh-CN" and i18n.from_locale("en-US") == "ko"


def test_modal_labels_fit_discord_limits():
    for l in i18n.LANGS:                                                    # 디스코드: 창 제목·칸 이름 45자, 안내문 100자
        for k in ("modal_title", "cid_label", "job_label", "nick_label"): assert len(i18n.t(l, k)) <= 45
        for k in ("cid_ph", "job_ph", "nick_ph"): assert len(i18n.t(l, k)) <= 100


def test_guess_and_targets():
    assert i18n.guess("오늘 8시 공성 모여요") == "ko"
    assert i18n.guess("我们今天八点攻城") == "zh-CN" and i18n.guess("我們今天八點攻城") == "zh-TW"
    assert i18n.guess("今天攻城") == "zh" and i18n.guess("ok 123") == ""
    assert i18n.targets_for("ko") == ["zh-CN", "zh-TW"] and i18n.targets_for("zh-TW") == ["ko", "zh-CN"]
    assert i18n.targets_for("zh") == list(i18n.LANGS)
    assert not i18n.worth("<@123> https://a.b 🙂 123") and not i18n.worth("/인증") and i18n.worth("좋아요")


def test_command_localizations_are_valid_names():
    for ko in ("인증", "언어", "나라"):                                     # 슬래시 명령·옵션 이름: 소문자·공백 없음·32자 이하
        for loc, v in i18n.CMD_LOC[ko].items(): assert re.fullmatch(r"[-_\w]{1,32}", v) and v == v.lower(), (ko, loc, v)


def _tr(monkeypatch, provider, reply):
    monkeypatch.setenv("TRANSLATE_PROVIDER", provider); monkeypatch.setenv("GOOGLE_TRANSLATE_KEY", "k"); monkeypatch.setenv("ANTHROPIC_API_KEY", "k")
    monkeypatch.setenv("TRANSLATE_DAILY_CHARS", "50")
    import translate; translate = importlib.reload(translate)
    calls = []
    class R(io.BytesIO):
        def __enter__(self): return self
        def __exit__(self, *a): pass
    def fake(req, timeout=0):
        calls.append(req); return R(json.dumps(reply(req)).encode())
    monkeypatch.setattr(translate.urllib.request, "urlopen", fake)
    return translate, calls


def test_off_by_default(monkeypatch):
    monkeypatch.delenv("TRANSLATE_PROVIDER", raising=False)
    import translate; translate = importlib.reload(translate)
    assert not translate.enabled() and "꺼짐" in translate.status()


def test_google_translate_cache_and_limit(monkeypatch):
    def reply(req):
        tgt = dict(x.split("=") for x in req.data.decode().split("&"))["target"]
        return {"data": {"translations": [{"translatedText": f"[{tgt}]", "detectedSourceLanguage": "ko"}]}}
    translate, calls = _tr(monkeypatch, "google", reply)
    src, out = translate.translate("오늘 공성", ["zh-CN", "zh-TW", "ko"])
    assert src == "ko" and out == {"zh-CN": "[zh-CN]", "zh-TW": "[zh-TW]"}     # 원문과 같은 언어(ko)는 뺀다
    n = len(calls)
    assert translate.translate("오늘 공성", ["zh-CN"])[1] == {"zh-CN": "[zh-CN]"} and len(calls) == n    # 같은 글은 다시 부르지 않음
    try: translate.translate("가" * 40, ["zh-CN", "zh-TW"]); assert False
    except translate.LimitReached: pass                                       # 하루 글자 상한


def test_claude_translate_parses_json(monkeypatch):
    def reply(req):
        body = json.loads(req.data)
        assert body["model"] == "claude-haiku-5-5" and "data only" in body["system"]
        return {"stop_reason": "end_turn", "content": [{"type": "text", "text": '{"src":"zh-TW","t":{"ko":"오늘 공성","zh-CN":"今天攻城"}}'}]}
    translate, _ = _tr(monkeypatch, "claude", reply)
    src, out = translate.translate("今天攻城", ["ko", "zh-CN", "zh-TW"])
    assert src == "zh-TW" and out == {"ko": "오늘 공성"}                       # 간체 결과가 원문과 같으면 뺀다


def test_bot_wiring():
    seg = {n.name: ast.get_source_segment(SRC, n) for n in ast.walk(ast.parse(SRC)) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))}
    vm = seg["VerifyModal"]
    assert "roster_find" in vm and 'setdefault("lang", {})[did] = L' in vm and '"연맹 인증"' not in vm     # 문구는 i18n으로
    vv = seg["VerifyView"]
    assert all(c in vv for c in ('custom_id="verify_btn"', 'custom_id="verify_btn_zhs"', 'custom_id="verify_btn_zht"'))
    assert "VerifyModal(나라.value)" in seg["cmd_verify"] and "i18n.norm" in seg["cmd_lang"]
    assert "intents.message_content = TR_AUTO" in SRC and "set_translator(LocTranslator())" in seg["setup_hook"]
    assert "VERIFY_PANEL_VER" in seg["verify_panel"]


def test_web_vocab_file_and_wiring():
    rows = json.loads((ROOT / "i18n" / "web_vocab.json").read_text("utf-8"))
    assert len(rows) > 5000 and len({r["ko"] for r in rows}) == len(rows)
    for r in rows:
        assert r["zh_cn"] and r["zh_tw"] and not re.search(r"[가-힣]", r["zh_cn"] + r["zh_tw"]), r["ko"]
    js = (ROOT / "ui" / "i18n.js").read_text("utf-8")
    assert "/api/i18n?l=" in js and "MutationObserver" in js and "data-noi18n" in js
    assert "i18n_mw], client_max_size" in SRC and 'add_get("/api/i18n", web_i18n)' in SRC
    assert '"sam_i18n": ("ko",)' in SRC
    sql = (ROOT / "migrations" / "011_sam_i18n.sql").read_text("utf-8")
    assert "create table if not exists public.sam_i18n" in sql and "ko         text primary key" in sql


def test_tr_text_discord_replies():
    names = {"tr_text", "_tr_tables", "i18n_reload", "i18n_file_rows", "i18n_maybe_reload"}
    code = [ast.get_source_segment(SRC, n) for n in ast.parse(SRC).body if isinstance(n, ast.FunctionDef) and n.name in names]
    pre = [ast.get_source_segment(SRC, n) for n in ast.parse(SRC).body if isinstance(n, ast.Assign) and any(getattr(t, "id", "") in ("_NUM", "_TRC", "_UNITS_PY", "_UNITS_RE", "_HG_RE", "I18N_FILE", "_I18N", "I18N_REFRESH") for t in n.targets)]
    import types, hashlib, threading, time, os
    ns = {"re": re, "json": json, "i18n": i18n, "Path": pathlib.Path, "__file__": str(ROOT / "bot.py"), "SB_ON": False, "hashlib": hashlib, "threading": threading, "time": time, "os": os,
          "log": types.SimpleNamespace(warning=print, info=print)}
    exec("\n".join(pre + code), ns)
    ns["i18n_reload"]()
    tr = ns["tr_text"]
    assert tr("장수 도감", "zh-TW") == "武將圖鑑" and tr("장수 도감", "ko") == "장수 도감"
    assert tr("유비", "zh-CN") == "刘备" and tr("장비", "zh-TW") == "張飛"
    assert "12" in tr("종합 12위", "zh-CN") and "第12名" in tr("종합 12위", "zh-CN")
    assert tr("hello", "zh-CN") == "hello"
    assert "i18n_discord_patch()" in SRC and "isinstance(modal, VerifyModal)" in SRC


def test_i18n_inject_handles_pre_gzipped_html():
    """추천·티어·인사·연무는 gz_html_response 로 미리 압축해 보낸다: 압축된 본문에 글자를 끼워 넣어 페이지가 깨지면 안 된다."""
    import gzip, hashlib, types
    names = {"i18n_inject", "_i18n_js_ver", "page_lang"}
    tree = ast.parse(SRC)
    code = [ast.get_source_segment(SRC, n) for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in {"i18n_inject", "_i18n_js_ver"}]
    pre = [ast.get_source_segment(SRC, n) for n in tree.body if isinstance(n, ast.Assign) and any(getattr(t, "id", "") in ("_I18N_GZC", "_I18N_JSV", "I18N_JS", "_I18N_SKIP") for t in n.targets)]

    class Resp:
        prepared = False
        def __init__(self, body, enc=None):
            self.body, self.content_type, self.headers = body, "text/html", ({"Content-Encoding": enc} if enc else {})
        def set_cookie(self, *a, **k): pass
    web = types.SimpleNamespace(Response=Resp)
    ns = {"web": web, "json": json, "gzip": gzip, "hashlib": hashlib, "Path": pathlib.Path, "__file__": str(ROOT / "bot.py"),
          "_I18N": {"ver": "v1"}, "page_lang": lambda r: "", "log": types.SimpleNamespace(warning=print)}
    exec("\n".join(pre + code), ns)
    html = ("<html><head><style>" + "x" * 10000 + "</style></head><body>추천</body></html>").encode()
    req = types.SimpleNamespace(path="/reco", cookies={})
    r = Resp(gzip.compress(html), "gzip"); ns["i18n_inject"](req, r)
    out = gzip.decompress(r.body)                                   # 그대로 풀려야 하고
    assert b"/ui/i18n.js" in out and out.index(b"/ui/i18n.js") < out.index(b"</head>") and out.endswith(b"</html>")
    r2 = Resp(gzip.compress(html), "gzip"); ns["i18n_inject"](req, r2); assert r2.body == r.body   # 두 번째는 보관본
    r3 = Resp(html); ns["i18n_inject"](req, r3); assert b"/ui/i18n.js" in r3.body and r3.body.endswith(b"</html>")
    r4 = Resp(b"\x00\x01", "br"); ns["i18n_inject"](req, r4); assert r4.body == b"\x00\x01"
