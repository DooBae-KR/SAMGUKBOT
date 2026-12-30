"""페이지 조회 수: 사람이 연 HTML 페이지만 세고(자동 새로고침·이미지·핑·로봇 제외), 일 집계 sums.pv·sums.pvu 에 쌓는다."""
import os

os.environ.setdefault("DISCORD_TOKEN", "x"); os.environ.setdefault("GUILD_ID", "1")
UA = "Mozilla/5.0 (Linux; Android 14) AppleWebKit/537.36 Chrome/131 Mobile Safari/537.36"


class Req:
    def __init__(self, path, ua=UA, method="GET", ip="1.2.3.4", extra=None):
        self.path = path; self.method = method; self.remote = "127.0.0.1"
        self.headers = {"User-Agent": ua, "X-Forwarded-For": ip, **(extra or {})}


class Resp:
    def __init__(self, ct="text/html"): self.content_type = ct


def test_page_key():
    import bot
    assert bot.page_key("/") == "index" and bot.page_key("/me") == "me" and bot.page_key("/w1/") == "w1"
    for p in ("/api/me", "/health", "/img/a/b/c", "/me-sw.js", "/w1/a.png", "/guide/x.png"):
        assert bot.page_key(p) is None, p


def test_counts_only_people(monkeypatch):
    import bot, monitor, threading
    m = monitor.Monitor.__new__(monitor.Monitor); m.dly = {}; m._dlock = threading.Lock()
    monkeypatch.setattr(bot, "MON", m)
    bot.count_pageview(Req("/me"), Resp(), 200); bot.count_pageview(Req("/me", ip="5.6.7.8"), Resp(), 200)
    bot.count_pageview(Req("/me", ua="Mozilla/5.0 (compatible; Discordbot/2.0)"), Resp(), 200)
    bot.count_pageview(Req("/me", ua="UptimeRobot/2.0"), Resp(), 200)
    bot.count_pageview(Req("/api/admin", method="POST"), Resp("application/json"), 200)
    bot.count_pageview(Req("/me"), Resp(), 503)
    bot.count_pageview(Req("/me", extra={"Sec-Purpose": "prefetch"}), Resp(), 200)
    day = next(iter(m.take_daily().values()))
    assert day["pv"] == {"me": 2} and len(day["pvis"]["me"]) == 2


def test_merge_and_summary():
    import bot
    sm = {}
    bot.merge_pageviews(sm, {"me": 2, "reco": 1}, {"me": {"a", "b"}, "reco": {"a"}})
    bot.merge_pageviews(sm, {"me": 1}, {"me": {"a"}})
    assert bot.pageview_summary({"sums": sm}) == (4, 2, [("me", 3, 2), ("reco", 1, 1)])
    assert bot.pageview_summary({}) == (0, 0, [])
