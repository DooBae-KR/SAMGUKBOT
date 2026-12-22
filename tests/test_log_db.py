"""운영 기록 표(sam_log·sam_err_archive·sam_daily)는 LOG_SUPABASE_* 를 설정하면 그 DB로, 아니면 주 저장소로 간다."""
import os

os.environ.setdefault("DISCORD_TOKEN", "x"); os.environ.setdefault("GUILD_ID", "1")


def test_falls_back_to_main_store(monkeypatch):
    import bot
    calls = []
    monkeypatch.setattr(bot, "LOG_SB_SEP", False)
    monkeypatch.setattr(bot, "_sb_req", lambda *a: calls.append(a) or [{"day": "2026-12-21"}])
    assert bot._log_req("GET", "sam_daily?day=eq.2026-12-21&select=*") == [{"day": "2026-12-21"}]
    assert calls and calls[0][1].startswith("sam_daily")


def test_separate_log_db_used(monkeypatch):
    import bot, json
    seen = {}

    class R:
        def __init__(self, b): self.b = b
        def read(self): return self.b
        def __enter__(self): return self
        def __exit__(self, *a): return False

    def fake_open(req, timeout=0):
        seen["url"] = req.full_url; seen["key"] = req.get_header("Apikey"); seen["method"] = req.get_method()
        seen["body"] = req.data
        return R(b"")
    monkeypatch.setattr(bot, "LOG_SB_SEP", True)
    monkeypatch.setattr(bot, "LOG_SB_URL", "https://log.example")
    monkeypatch.setattr(bot, "LOG_SB_KEY", "sb_secret_test")
    monkeypatch.setattr(bot, "_sb_req", lambda *a: (_ for _ in ()).throw(AssertionError("주 저장소로 가면 안 됨")))
    monkeypatch.setattr(bot.urllib.request, "urlopen", fake_open)
    assert bot._log_req("POST", "sam_log", [{"kind": "오류"}], prefer="return=minimal") is None
    assert seen["url"] == "https://log.example/rest/v1/sam_log" and seen["key"] == "sb_secret_test" and seen["method"] == "POST"
    assert json.loads(seen["body"]) == [{"kind": "오류"}]


def test_daily_flush_uses_log_db(monkeypatch):
    import bot
    paths = []
    monkeypatch.setattr(bot, "_log_req", lambda m, p, *a, **k: paths.append((m, p)) or [])
    monkeypatch.setattr(bot.MON, "take_daily", lambda: {})
    assert bot.daily_flush("2026-12-21") is True
    assert ("GET", "sam_daily?day=eq.2026-12-21&select=*") in paths and any(m == "POST" and p.startswith("sam_daily") for m, p in paths)
