"""덱 전수 분석 이용권·결제통보·작업 토큰 (opt_service.py)."""
import hashlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import opt_service as O  # noqa: E402

T = 1_800_000_000
CONF = {"userid": "seller", "linkkey": "LK", "linkval": "LV", "requestkey": "", "shopname": "삼국지봇", "live": True}


import pytest  # noqa: E402


@pytest.fixture(autouse=True)
def _paid_mode(monkeypatch):
    """이용권 규칙 테스트는 유료 모드로 돌린다(테스트 기간 무료 스위치 OPT_FREE와 무관하게)."""
    monkeypatch.setattr(O, "OPEN_FREE", False)


def test_open_free_uses_nothing(monkeypatch):
    monkeypatch.setattr(O, "OPEN_FREE", True)
    p0 = O.new_pass(); p, src = O.consume(p0, T)
    assert src == "open" and p == p0 and O.can_use(p, T) and O.view(p, T)["open"]
    p, src = O.consume(p, T); assert src == "open"
    assert O.refund(p, "open", T) == p


def test_free_first_then_none():
    p, src = O.consume(None, T)
    assert src == "free" and not O.view(p, T)["free"]
    p, src = O.consume(p, T)
    assert src is None and not O.can_use(p, T)


def test_credits_after_free_and_refund():
    p = O.grant(O.new_pass(), "c10", T)
    p, s1 = O.consume(p, T); p, s2 = O.consume(p, T)
    assert (s1, s2) == ("free", "credit") and p["credits"] == 9
    p = O.refund(p, "credit", T)
    assert p["credits"] == 10
    p = O.refund(p, "free", T)
    assert O.view(p, T)["free"]


def test_month_pass_limit_and_reset():
    p = {**O.new_pass(), "free": True}
    p = O.grant(p, "m1", T)
    for _ in range(O.PERIOD_RUNS):
        p, src = O.consume(p, T + 10)
        assert src == "sub"
    p, src = O.consume(p, T + 10)
    assert src is None
    assert O.view(p, T + 10)["left"] == 0
    # 30일이 지나면 정기권이 끝났으므로 못 씀
    assert not O.can_use(p, T + O.PERIOD + 1)


def test_year_pass_refills_every_30_days_and_month_uses_sub_before_credits():
    p = O.grant(O.grant({**O.new_pass(), "free": True}, "y1", T), "c10", T)
    for _ in range(O.PERIOD_RUNS): p, _ = O.consume(p, T)
    p, src = O.consume(p, T)
    assert src == "credit" and p["credits"] == 9      # 이번 30일 몫을 다 쓰면 횟수권
    p, src = O.consume(p, T + O.PERIOD + 5)
    assert src == "sub" and O.view(p, T + O.PERIOD + 5)["left"] == O.PERIOD_RUNS - 1


def test_extend_month_pass_and_revoke():
    p = O.grant(O.new_pass(), "m1", T)
    p = O.grant(p, "m1", T + 100)
    assert p["until"] == T + 60 * O.DAY
    p = O.revoke(p, "m1", T + 200)
    assert p["until"] == T + 30 * O.DAY


def feedback(**kw):
    f = {"userid": "seller", "linkkey": "LK", "linkval": "LV", "pay_state": "4", "price": "1900", "var1": "opt_123_abcdefghijklmnop", "var2": "555|c10", "mul_no": "9"}
    f.update(kw); return f


def test_check_feedback_auth_and_states():
    assert O.check_feedback(feedback(), CONF) == "ok"
    assert O.check_feedback(feedback(linkkey="x"), CONF) == "auth"
    assert O.check_feedback(feedback(pay_state="1"), CONF) == "skip"
    assert O.check_feedback(feedback(), {**CONF, "live": False}) == "auth"
    rk = {**CONF, "requestkey": "RK"}
    h = hashlib.sha256(b"seller" + b"20270101" + b"RK").hexdigest()
    assert O.check_feedback(feedback(responsedate="20270101", hash=h), rk) == "ok"
    assert O.check_feedback(feedback(responsedate="20270101", hash="0" * 64), rk) == "auth"


def test_apply_feedback_paid_once_amount_and_cancel():
    orders = {"opt_123_abcdefghijklmnop": {"did": "555", "product": "c10", "amount": 1900, "status": "READY", "created": T}}
    passes = {}
    assert O.apply_feedback(orders, passes, feedback(price="100"), T) == "금액 불일치"
    assert passes == {}
    orders["opt_123_abcdefghijklmnop"]["status"] = "READY"
    assert O.apply_feedback(orders, passes, feedback(), T) == "결제 완료"
    assert O.apply_feedback(orders, passes, feedback(), T) == "이미 처리"
    assert passes["555"]["credits"] == 10
    assert O.apply_feedback(orders, passes, feedback(pay_state="9"), T) == "결제 취소"
    assert passes["555"]["credits"] == 0


def test_apply_feedback_restores_lost_order_with_catalog_price():
    orders, passes = {}, {}
    assert O.apply_feedback(orders, passes, feedback(var2="555|m1", price="9900"), T) == "결제 완료"
    assert O.view(passes["555"], T)["plan"] == "한달권"
    assert O.apply_feedback({}, {}, feedback(var2="555|m1", price="100"), T) == "금액 불일치"
    assert O.apply_feedback({}, {}, feedback(var2="x|zz"), T) == "주문 없음"


def test_job_token_and_ids():
    j = O.new_job_id(123)
    assert O.job_gid(j) == 123 and O.check_token(j, O.job_token(j))
    assert not O.check_token(j, "x" * 40) and not O.check_token("", O.job_token(""))
    assert O.order_gid(O.new_order_id(77)) == 77 and O.order_gid("bad") is None


def test_expire_refunds_and_trim():
    passes = {"1": {**O.new_pass(), "free": True}}
    jobs = {"9-a": {"did": "1", "status": "running", "src": "free", "created": T}}
    assert O.expire(jobs, passes, T + O.JOB_TIMEOUT + 1) == 1
    assert jobs["9-a"]["status"] == "failed" and O.view(passes["1"])["free"]
    for i in range(6): jobs[f"9-{i}"] = {"did": "1", "status": "done", "created": T + i}
    O.trim_jobs(jobs, "1")
    assert len([k for k, j in jobs.items() if j["did"] == "1"]) == O.KEEP_JOBS


def test_slim_result_keeps_units():
    r = O.slim_result({"season": 2, "units": [{"heroes": [{"n": "조조"}], "rate": .9, "stage": 1}], "stages": [1], "baseline": {"units": []}, "opponents": [{"name": "a", "tier": "T1", "team": []}]})
    assert r["units"] == [{"heroes": [{"n": "조조"}], "rate": .9}] and "stages" not in r and r["opponents"] == [{"name": "a", "tier": "T1", "form": None, "team": []}]


def test_split_detail_and_stats():
    res = {"units": [{"heroes": [{"n": "a", "tactics": ["x"]}, {"n": "b", "tactics": []}, {"n": "c", "tactics": ["y", "z"]}], "form": "f", "rate": .8, "runs": 100,
                      "battles": [{"name": "o", "log": {}}]}]}
    assert O.split_detail(res) == [[{"name": "o", "log": {}}]] and "battles" not in O.slim_result(res)["units"][0]
    st = {}
    O.stats_learn(st, 3, res["units"], T); O.stats_learn(st, 3, [{**res["units"][0], "rate": .6}], T)
    (x,) = st.values()
    assert x["n"] == 2 and abs(x["rate"] - .7) < 1e-9 and x["runs"] == 200 and "did" not in x       # 누가 돌렸는지는 남기지 않음
    k = O.stats_known(st, 3); assert k[0]["order"] == ["a", "b", "c"] and k[0]["tac"]["c"] == ["y", "z"] and O.stats_known(st, 2) == []
    us = O.stats_lookup(st, 3, [dict(res["units"][0])]); assert us[0]["seen"] == {"n": 2, "rate": x["rate"]}


def test_usage_and_payment_view():
    d = {}
    O.use_add(d, "j1", T, 1, "두배", 10, "서버A", "open", 3); O.use_end(d, "j1", T + 300, "done")
    O.use_add(d, "j2", T, 2, "철수", 10, "서버A", "credit", 5); O.use_end(d, "j2", T + 50, "failed")
    o1 = {"did": "1", "product": "c10", "amount": 1900}; o2 = {"did": "2", "product": "m1", "amount": 9900}
    O.pay_add(d, "o1", T, o1, "두배", 10, "서버A"); O.pay_add(d, "o1", T, o1, "두배", 10, "서버A")      # 같은 통보 두 번은 한 번만
    O.pay_add(d, "o2", T, o2, "철수", 10, "서버A"); O.pay_add(d, "o2", T + 5, o2, "철수", 10, "서버A", "CANCELLED")
    O.pay_add(d, "o3", T, o1, "두배", 10, "서버A", "TEST")
    v = O.use_view(d, T + 60)
    a = v["period"]["all"]
    assert (a["runs"], a["done"], a["failed"], a["users"], a["avg"]) == (2, 1, 1, 2, 300)
    assert (a["pays"], a["cancels"], a["amount"]) == (2, 1, 1900)           # 테스트 결제는 안 셈, 취소는 뺌
    assert v["src"] == {"open": 1, "credit": 1} and len(v["recent"]) == 4 and v["recent"][0]["st"] == "CANCELLED"
    assert v["period"]["today"]["runs"] == 2 and O.use_view(d, T + 40 * O.DAY)["period"]["d30"]["runs"] == 0
