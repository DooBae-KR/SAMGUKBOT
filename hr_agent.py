"""인사담당: 내정보(/me) 페이지의 접근 판단·역할별 칸·세션 서명·접근 기록·개인 결산 계산.
디스코드·DB를 모르는 순수 함수만 둔다(ranking.py처럼). bot.py가 사실(서버에 있는지, 인증 주인, 권한 등)을 모아 넣어 준다.

역할
  · 맹원: 인증된 본인. 본인과 본인 부계정 칸, 공성 시각·레벨·성지명
  · 간부: + /공성 권한이면 정철량, /공성등록 권한이면 등록 단추, /인사 권한이면 접근 기록
  · 관리자(서버 관리자·승인 관리자·제작자): 전부 + 다른 동맹원 내정보 보기
허용되지 않은 칸은 화면에서 숨기는 게 아니라 데이터에서 빼고 보낸다(scrub).
"""
import base64, datetime, hashlib, hmac, json, re, statistics, time, uuid

ROLE_MEMBER, ROLE_STAFF, ROLE_ADMIN = "member", "staff", "admin"
ROLE_NAME = {ROLE_MEMBER: "맹원", ROLE_STAFF: "간부", ROLE_ADMIN: "관리자"}

# 칸 → 필요한 것. "role:admin" = 관리자만, "/명령어" = 그 명령어 권한(관리자는 항상 통과), None = 인증된 본인이면 누구나
POLICY = {
    "self": None,            # 내 활동·부계정·랭킹·덱·시즌결산(본인 것만)
    "siege": None,           # 공성 시각·레벨·성지명
    "siege_jc": "/공성",      # 공성별 정철량·동맹 보유량
    "siege_add": "/공성등록",  # 공성 등록 단추(정철 페이지 링크)
    "event_add": "/일정등록",  # 동맹 일정(회의·이벤트·쟁·기타) 등록·삭제
    "log": "/인사",           # 접근 기록 보기
    "peek": "role:admin",    # 다른 동맹원 내정보 보기
    "event_staff": "role:staff",   # 간부 전용 일정 보기(간부·관리자)
    "notice": "role:staff",        # 공지 쓰기·고치기·지우기와 확인한 사람 수(간부·관리자). 공지 읽기는 누구나
}
# 데이터에서 칸별로 빼는 키(scrub). 키는 me_template.html 의 D 구조와 같다.
SECTION_KEYS = {"siege_jc": ("jc", "stock", "need"), "siege_add": ("jcUrl",), "event_add": ("canEvent",), "log": ("canLog",), "notice": ("canNotice",), "peek": ("canPeek", "members")}

BLOCK_REASON = {
    "no_cid": "디스코드 인증 기록이 없어요",
    "reverified": "다른 디스코드 계정이 이 CID로 다시 인증했어요",
    "left_guild": "디스코드 서버에 없어요",
    "blacklist": "블랙리스트에 있어요",
    "not_roster": "이번 시즌 명단에 없어요",
    "expired": "로그인이 만료됐어요",
}


def resolve_role(is_admin, is_officer, perms=()):
    """관리자 > 간부(간부 역할이 있거나 간부 명령 권한을 개인별로 받은 사람) > 맹원"""
    if is_admin: return ROLE_ADMIN
    if is_officer or any(p in perms for p in ("/공성", "/공성등록", "/일정등록", "/인사")): return ROLE_STAFF
    return ROLE_MEMBER


def allowed(role, perms=()):
    """이 사람이 볼 수 있는 칸 집합"""
    out = set()
    for sec, need in POLICY.items():
        if need is None or role == ROLE_ADMIN: out.add(sec)
        elif need == "role:admin": continue
        elif need == "role:staff":
            if role == ROLE_STAFF: out.add(sec)
        elif need in perms: out.add(sec)
    return out


def check(facts):
    """매 요청 확인. facts = {cid, did, verified_did, in_guild, blacklisted, in_roster} → (통과 여부, 막힌 이유 코드)"""
    if not facts.get("cid") or not facts.get("verified_did"): return False, "no_cid"
    if str(facts.get("verified_did")) != str(facts.get("did")): return False, "reverified"
    if not facts.get("in_guild"): return False, "left_guild"
    if facts.get("blacklisted"): return False, "blacklist"
    if not facts.get("in_roster"): return False, "not_roster"
    return True, ""


def scrub(data, secs):
    """허용되지 않은 칸의 키를 지운 사본(siege 목록 안의 정철량 c 포함)"""
    d = dict(data)
    for sec, keys in SECTION_KEYS.items():
        if sec in secs: continue
        for k in keys: d.pop(k, None)
    if "siege_jc" not in secs and isinstance(d.get("siege"), list):
        d["siege"] = [{k: v for k, v in e.items() if k != "c"} for e in d["siege"]]
    return d


# ---------- 서명 ----------
def _b64(b): return base64.urlsafe_b64encode(b).decode().rstrip("=")
def _unb64(s): return base64.urlsafe_b64decode(s + "=" * (-len(s) % 4))


def sign(secret, payload):
    """payload(dict) → 'body.sig' (내용은 보이지만 바꿀 수 없다)"""
    body = _b64(json.dumps(payload, separators=(",", ":"), ensure_ascii=False).encode())
    return body + "." + hmac.new(secret.encode(), ("me:" + body).encode(), hashlib.sha256).hexdigest()[:32]


def unsign(secret, token, now=None):
    """서명이 맞고 만료 전이면 payload, 아니면 None"""
    try:
        body, sig = str(token or "").rsplit(".", 1)
        want = hmac.new(secret.encode(), ("me:" + body).encode(), hashlib.sha256).hexdigest()[:32]
        if not hmac.compare_digest(sig, want): return None
        p = json.loads(_unb64(body))
        if not isinstance(p, dict) or float(p.get("exp", 0)) < (now or time.time()): return None
        return p
    except Exception: return None


def make_session(secret, kind, gid, cid, did, ver=0, days=30, now=None):
    """로그인 쿠키 값. kind: d=디스코드 링크로 들어옴, k=카카오 로그인"""
    return sign(secret, {"k": kind, "g": int(gid), "c": str(cid), "d": str(did), "v": int(ver), "exp": int((now or time.time()) + days * 86400)})


def make_link(secret, gid, cid, did, hours=12, now=None):
    """/내정보 명령이 주는 링크 토큰(짧게 유효). 열면 로그인 쿠키로 바뀐다."""
    return sign(secret, {"t": "link", "g": int(gid), "c": str(cid), "d": str(did), "exp": int((now or time.time()) + hours * 3600)})


# ---------- 접근 기록 ----------
LOG_DAYS, LOG_CAP = 30, 1500


def log_entry(viewer, nick, target, via, what, ok=True, reason="", now=None):
    """[시각, 보는 사람 CID, 닉네임, 대상(본인이면 ''), 들어온 길, 연 칸, 결과]"""
    return [int(now or time.time()), str(viewer or ""), str(nick or "")[:25], str(target or "")[:40], via, str(what)[:40], "ok" if ok else (reason or "no")]


def log_prune(entries, now=None, days=LOG_DAYS, cap=LOG_CAP):
    cut = (now or time.time()) - days * 86400
    return [e for e in entries if isinstance(e, list) and e and e[0] >= cut][-cap:]


def log_summary(entries, since):
    """하루 요약: (열람 수, 막힌 수, 막힌 이유별 수)"""
    L = [e for e in entries if e[0] >= since]
    bad = [e for e in L if e[6] != "ok"]
    why = {}
    for e in bad: why[e[6]] = why.get(e[6], 0) + 1
    return len(L), len(bad), why


# ---------- 활동 계산 ----------
def _d(s): return datetime.date.fromisoformat(str(s)[:10])


def daily_deltas(rows):
    """한 사람의 sam_emp_stat 행들 → [(날짜, 그날 무훈, 그날 공헌)]. 누적값이 있으면 누적 차이, 없으면 주간 값 차이(월요일·감소면 그날 값)."""
    L = sorted(rows, key=lambda r: r["snap_date"]); out = []
    for a, b in zip(L, L[1:]):
        reset = _d(b["snap_date"]).weekday() == 0
        def one(tk, wk):
            if a.get(tk) is not None and b.get(tk) is not None: return max(0, b[tk] - a[tk])
            v = (b.get(wk) or 0) - (a.get(wk) or 0)
            return (b.get(wk) or 0) if reset or v < 0 else v
        out.append((str(b["snap_date"])[:10], one("total_merit", "war_merit"), one("total_contribution", "contribution")))
    return out


def weekly_summary(rows, n=4):
    """주별(월요일 시작) 그 주 마지막 기록의 주간 무훈·공헌·공성 → 최근 n주 [(주 시작일, 무훈, 공헌, 공성)] 최신순"""
    wk = {}
    for r in sorted(rows, key=lambda r: r["snap_date"]):
        d = _d(r["snap_date"]); w = (d - datetime.timedelta(days=d.weekday())).isoformat()
        wk[w] = (r.get("war_merit") or 0, r.get("contribution") or 0, r.get("siege_count") or 0)
    return [(w,) + wk[w] for w in sorted(wk, reverse=True)[:n]]


def idle_days(rows):
    """마지막으로 무훈·공헌이 바뀐 뒤 지난 기록 일수(바뀐 적이 없으면 기록 일수 - 1)"""
    dd = daily_deltas(rows); n = 0
    for _d0, m, c in reversed(dd):
        if m or c: break
        n += 1
    return n


# ---------- 개인 시즌 결산 ----------
AWARD_EMOJI = {"무훈왕": "⚔️", "공헌왕": "🛡️", "전천후": "🌟", "개근왕": "🏅", "번영 성장왕": "🏯", "연속 활동왕": "🔥"}


def _rank(per, cid, key):
    L = sorted((x for x in per if x.get(key, 0) > 0), key=lambda x: -x[key])
    return next((i + 1 for i, x in enumerate(L) if x["c"] == cid), None)


def recap_person(stats, per, cid, my_rows, alts=()):
    """season_stats(keep_per=True) 결과와 내 sam_emp_stat 행으로 본인 몫 결산을 만든다. 남의 이름·숫자는 넣지 않는다(동맹 합계·중앙값만).
    alts: [(부계 닉네임, 부계 행들)] → 부계는 순위·수상에서 빠지고 따로 보여 준다."""
    me = next((x for x in per if x["c"] == cid), None)
    if not me: return None
    ws = [x["wm"] for x in per if x["wm"] > 0]; cs = [x["ct"] for x in per if x["ct"] > 0]
    medw = statistics.median(ws) if ws else 0; medc = statistics.median(cs) if cs else 0
    hw, hc = me["wm"] > 0 and me["wm"] >= medw, me["ct"] > 0 and me["ct"] >= medc
    typ = "복합형" if hw and hc else "전투형" if hw else "기여형" if hc else "미활동형"
    rk = {k: _rank(per, cid, k) for k in ("wm", "ct", "days", "pg", "streak")}
    won = [{"t": a["t"], "e": AWARD_EMOJI.get(a["t"], "🏆"), "v": a["v"], "u": a["u"]} for a, c in zip(stats.get("awards") or [], stats.get("awc") or []) if c == cid]
    near = []
    for t, key, u in (("무훈왕", "wm", "무훈"), ("공헌왕", "ct", "공헌"), ("개근왕", "days", "일 활동"), ("번영 성장왕", "pg", "번영 증가"), ("연속 활동왕", "streak", "일 연속")):
        r = rk.get(key)
        if r and 2 <= r <= 3 and not any(w["t"] == t for w in won): near.append({"t": t, "e": AWARD_EMOJI.get(t, "🏆"), "r": r, "v": me[key], "u": u})
    dd = daily_deltas(my_rows)
    wk = {}
    for r in sorted(my_rows, key=lambda r: r["snap_date"]):
        d = _d(r["snap_date"]); w = (d - datetime.timedelta(days=d.weekday())).isoformat()
        wk[w] = (r.get("war_merit") or 0, r.get("contribution") or 0, r.get("siege_count") or 0)
    med_by_week = stats.get("medw") or {}
    weeks = [{"w": w[5:].replace("-", "/"), "wm": v[0], "ct": v[1], "sg": v[2], "med": med_by_week.get(w, 0)} for w, v in sorted(wk.items())]
    al = []
    for nick, rows in alts:
        if not rows: continue
        L = sorted(rows, key=lambda r: r["snap_date"])
        a_wm = L[-1].get("total_merit") if L[-1].get("total_merit") is not None else sum(m for _d0, m, _c in daily_deltas(L))
        a_ct = L[-1].get("total_contribution") if L[-1].get("total_contribution") is not None else sum(c for _d0, _m, c in daily_deltas(L))
        al.append({"n": nick, "wm": a_wm, "ct": a_ct, "sg": sum(v[3] for v in weekly_summary(L, 99))})
    return {"no": stats.get("no"), "alli": stats.get("alli") or "", "first": stats.get("first"), "last": stats.get("last"), "days": stats.get("days"),
            "n": stats.get("n"), "ally": {"wm": stats.get("wm"), "ct": stats.get("ct"), "sg": stats.get("sg")},
            "me": {"n": me["n"], "j": me["j"], "wm": me["wm"], "ct": me["ct"], "sg": me["sg"], "days": me["days"], "streak": me["streak"], "pg": me["pg"], "p": me["p"],
                   "first": me["first"], "type": typ, "rk": rk, "act": [1 if (m or c) else 0 for _d0, m, c in dd][-70:], "weeks": weeks[-10:]},
            "won": won, "near": near, "alts": al}


def main_deck(saved, reco):
    """'주로 사용한 덱': 게임 전투 기록은 봇에 없으므로 /추천에 저장한 내 편성에서 가장 많이 쓴 장수 조합을 고른다.
    saved: [{"name","u":{"h":[3명],"t":[[전법2]×3]},"ts"}], reco: 도감 추천 부대 [{"t","n","h"}] (저장한 편성이 없을 때)
    → {"src": "saved"|"reco"|"", "h": [3명], "t": [[..]], "name", "n"(같은 조합 저장 수), "top": [(장수, 들어간 편성 수)]}"""
    units = [x for x in saved if isinstance(x, dict) and isinstance(x.get("u"), dict) and any(x["u"].get("h") or [])]
    if units:
        cnt, last, hc = {}, {}, {}
        for x in units:
            hs = [h for h in (x["u"].get("h") or [])[:3] if h]; k = tuple(sorted(hs))
            cnt[k] = cnt.get(k, 0) + 1
            if x.get("ts", 0) >= last.get(k, {}).get("ts", -1): last[k] = x
            for h in hs: hc[h] = hc.get(h, 0) + 1
        k = max(cnt, key=lambda k: (cnt[k], last[k].get("ts", 0))); x = last[k]
        return {"src": "saved", "h": [h for h in (x["u"].get("h") or [])[:3]], "t": [list(t or [])[:2] for t in (x["u"].get("t") or [])[:3]], "name": x.get("name") or "내 편성",
                "n": cnt[k], "of": len(units), "top": sorted(hc.items(), key=lambda t: -t[1])[:5]}
    if reco:
        d = reco[0]; return {"src": "reco", "h": list(d.get("h") or [])[:3], "t": [], "name": d.get("n") or "", "tier": d.get("t"), "n": 0, "of": 0, "top": []}
    return {"src": "", "h": [], "t": [], "name": "", "n": 0, "of": 0, "top": []}


# ---------- 일정 ----------
NOTICE_MAX = 20                                                 # 공지는 최근 20개까지 둔다


def notice_clean(raw, now=None):
    """간부가 쓴 공지 정리 → (공지, 오류문). 제목 40자·본문 1500자, 중요(imp)는 맨 위 고정 표시."""
    raw = raw if isinstance(raw, dict) else {}
    ti = re.sub(r"\s+", " ", str(raw.get("ti") or "")).strip()[:40]
    body = re.sub(r"\n{3,}", "\n\n", str(raw.get("body") or "").replace("\r", "")).strip()[:1500]
    if not ti: return None, "공지 제목을 적어 주세요."
    if not body: return None, "공지 내용을 적어 주세요."
    return {"id": uuid.uuid4().hex[:10], "ti": ti, "body": body, "imp": 1 if raw.get("imp") else 0, "at": int(now if now is not None else time.time())}, ""


def notice_sorted(L):
    """중요 공지 먼저, 그 안에서 최신 순"""
    return sorted(L or [], key=lambda n: (0 if n.get("imp") else 1, -int(n.get("at") or 0)))


EVENT_KINDS = {"meet": "회의", "event": "이벤트", "war": "쟁", "staff": "간부", "group": "조별", "etc": "기타", "mine": "내 일정"}
EVENT_LIMITED = {"staff": "간부·관리자만 봐요", "group": "그 조와 간부만 봐요"}
EV_MAX_SHARED, EV_MAX_MINE = 300, 60


def event_clean(raw, mine=False, now=None):
    """일정 입력 정리 → dict 또는 (None, 오류문). t: 'YYYY-MM-DDTHH:MM'(한국 시각), 제목 30자, 메모 80자"""
    import re, uuid
    if not isinstance(raw, dict): return None, "형식이 올바르지 않아요"
    t = str(raw.get("t") or "")
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}", t): return None, "날짜와 시각을 넣어 주세요"
    try: datetime.datetime.strptime(t, "%Y-%m-%dT%H:%M")
    except ValueError: return None, "날짜가 올바르지 않아요"
    clean = lambda v, n: re.sub(r"[<>&\"'`\\]", "", str(v or "")).strip()[:n]
    ti = clean(raw.get("ti"), 30)
    if not ti: return None, "제목을 넣어 주세요"
    k = "mine" if mine else (raw.get("k") if raw.get("k") in EVENT_KINDS and raw.get("k") != "mine" else "etc")
    e = {"id": uuid.uuid4().hex[:10], "t": t, "ti": ti, "k": k, "no": clean(raw.get("no"), 80), "at": int(now or time.time())}
    if k == "group":
        e["g"] = clean(raw.get("g"), 12)
        if not e["g"]: return None, "조를 골라 주세요"
    return e, ""


def event_visible(e, staff=False, groups=()):
    """동맹 일정을 이 사람이 볼 수 있나: 간부 일정은 간부·관리자만, 조별 일정은 그 조(본계·부계 중 하나라도)와 간부·관리자만."""
    k = e.get("k")
    if k == "staff": return bool(staff)
    if k == "group": return bool(staff) or e.get("g", "") in set(groups or ())
    return True


def event_prune(L, keep_days=60, cap=EV_MAX_SHARED, now=None):
    """지난 지 keep_days일 넘은 일정은 지우고 최대 cap개만 남긴다"""
    cut = datetime.datetime.fromtimestamp((now or time.time()) - keep_days * 86400).strftime("%Y-%m-%dT%H:%M")
    return sorted([e for e in L if isinstance(e, dict) and e.get("t", "") >= cut], key=lambda e: e["t"])[-cap:]


EV_ALARM_SEC = 600      # 일정 10분 전 알림


def event_due(d, now=None, lead=EV_ALARM_SEC):
    """알림 보낼 일정 고르기 → [('shared'|'mine', 주인 cid 또는 '', 일정)]. 고른 일정에는 a10 표시를 남긴다(d를 고친다).
    시작까지 lead초 이하로 남았고 아직 시작 전인 일정만. 이미 시작 시각이 지난 일정은 알리지 않고 표시만 한다(봇이 꺼져 있던 동안 지나간 일정)."""
    now = now or time.time(); out = []
    def ts(e):
        try: return datetime.datetime.strptime(e.get("t", ""), "%Y-%m-%dT%H:%M").replace(tzinfo=datetime.timezone(datetime.timedelta(hours=9))).timestamp()
        except Exception: return None
    def walk(L, kind, cid):
        for e in L or []:
            if not isinstance(e, dict) or e.get("a10"): continue
            t = ts(e)
            if t is None: continue
            if t <= now:
                if t > now - 86400 * 2: e["a10"] = 1      # 지나간 일정: 늦은 알림은 보내지 않는다
                continue
            if t - now <= lead: e["a10"] = 1; out.append((kind, cid, e))
    walk(d.get("shared"), "shared", "")
    for c, L in (d.get("mine") or {}).items(): walk(L, "mine", c)
    return out


def siege_brief(sieges, day):
    """오전 8시 #공성정보 안내: 그날(day='YYYY-MM-DD', 한국 시각) 공성 일정 → 글 또는 ''(없으면 안 올림).
    시각·성지 레벨·성지명만(정철 정보는 넣지 않음). 실패 처리된 건은 뺀다."""
    L = sorted((e for e in sieges or [] if str(e.get("t", "")).startswith(day) and e.get("s") != "fail"), key=lambda e: e["t"])
    if not L: return ""
    kst = datetime.timezone(datetime.timedelta(hours=9))
    lines = []
    for e in L:
        ts = int(datetime.datetime.strptime(e["t"], "%Y-%m-%dT%H:%M").replace(tzinfo=kst).timestamp())
        lv = f"Lv{e['lv']} " if e.get("lv") else ""
        lines.append(f"• **{e['t'][11:16]}** {lv}{e.get('n') or e.get('r') or '공성'} (<t:{ts}:R>)")
    m, d = int(day[5:7]), int(day[8:10])
    return f"⚔️ **오늘({m}월 {d}일) 공성 일정 {len(L)}건**\n" + "\n".join(lines)

