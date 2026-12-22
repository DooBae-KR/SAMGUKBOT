"""/api/errstats 는 키·토큰을 Authorization 헤더로만 받는다(주소에 실린 값은 받지 않는다)."""
import asyncio
import os

os.environ.setdefault("DISCORD_TOKEN", "x"); os.environ.setdefault("GUILD_ID", "1")


def _call(bot, monkeypatch, path, headers=None):
    from aiohttp.test_utils import make_mocked_request
    async def fake_own(t): return 42 if t == "owner.0.sig" else None
    monkeypatch.setattr(bot, "own_parse", fake_own)
    monkeypatch.setattr(bot, "ERRSTAT_KEY", "k" * 20)
    monkeypatch.setattr(bot, "err_stats_flush", lambda: 0)
    monkeypatch.setattr(bot, "store_get", lambda *a: {"2026-12-21": {"k": {"오류": 1}, "s": {"a": {"n": 1}}}})
    return asyncio.run(bot.web_errstats(make_mocked_request("GET", path, headers=headers or {})))


def test_header_key_and_owner_token_accepted(monkeypatch):
    import bot
    assert _call(bot, monkeypatch, "/api/errstats?days=2", {"Authorization": "Bearer " + "k" * 20}).status == 200
    assert _call(bot, monkeypatch, "/api/errstats", {"Authorization": "bearer owner.0.sig"}).status == 200


def test_query_credentials_rejected(monkeypatch):
    import bot
    assert _call(bot, monkeypatch, "/api/errstats?k=" + "k" * 20).status == 404
    assert _call(bot, monkeypatch, "/api/errstats?t=owner.0.sig").status == 404


def test_wrong_or_odd_header_rejected(monkeypatch):
    import bot
    assert _call(bot, monkeypatch, "/api/errstats", {"Authorization": "Bearer nope"}).status == 404
    assert _call(bot, monkeypatch, "/api/errstats", {"Authorization": "Bearer 키값"}).status == 404     # 영문 외 글자도 500이 아니라 404
    assert _call(bot, monkeypatch, "/api/errstats", {"Authorization": "Basic " + "k" * 20}).status == 404
