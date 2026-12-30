"""동맹원별 페이지 이용 기록(관리 페이지 '페이지 이용 통계').

누가(게임 CID, 모르면 디스코드 ID) 어느 페이지를 어느 날 몇 번 열었는지만 센다. IP·브라우저 정보는 남기지 않는다.
- 요청마다는 메모리(Buffer)에만 더하고, 몇 분마다 서버(동맹)별 저장소 문서 하나에 합친다(merge).
- 문서 모양: {"d": {"YYYY-MM-DD": {"c:CID" 또는 "d:디스코드ID": {페이지: 횟수}}}, "t": {사람: "YYYY-MM-DD HH:MM" 마지막 이용}}
- KEEP_DAYS(기본 60일)보다 오래된 날은 지운다.
디스코드·aiohttp 없이 돌아가도록 bot.py 와 떼어 두었다(테스트용).
"""
import datetime
import os
import threading

KEEP_DAYS = max(7, int(os.environ.get("PVU_KEEP_DAYS", "60")))
USER_CAP = 1000          # 한 동맹에서 하루에 따로 세는 사람 수(넘으면 그날은 '_기타'로 합산)
PAGE_CAP = 30            # 한 사람이 하루에 따로 세는 페이지 수
GUILD_CAP = 300          # 메모리에 모아 두는 서버 수


def kst_now():
    return datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=9)


class Buffer:
    """저장 전 몫. {서버: {"d": {날: {사람: {페이지: 횟수}}}, "t": {사람: 마지막}}}"""

    def __init__(self):
        self.lock = threading.Lock(); self.g = {}

    def add(self, gid, who, page, now=None):
        try:
            now = now or kst_now(); day = now.strftime("%Y-%m-%d"); gid = int(gid); who = str(who)[:40]; page = str(page)[:40]
            with self.lock:
                g = self.g.get(gid)
                if g is None:
                    if len(self.g) >= GUILD_CAP: return
                    g = self.g[gid] = {"d": {}, "t": {}}
                us = g["d"].setdefault(day, {})
                if who not in us and len(us) >= USER_CAP: who = "_기타"
                u = us.setdefault(who, {})
                if page not in u and len(u) >= PAGE_CAP: page = "_기타"
                u[page] = u.get(page, 0) + 1
                if who != "_기타": g["t"][who] = max(g["t"].get(who, ""), now.strftime("%Y-%m-%d %H:%M"))
        except Exception: pass

    def take(self, gid=None):
        """저장할 몫을 꺼낸다(gid 를 주면 그 서버만)."""
        with self.lock:
            if gid is None: out, self.g = self.g, {}
            else:
                part = self.g.pop(int(gid), None); out = {int(gid): part} if part else {}
        return out

    def put_back(self, gid, part):
        """저장에 실패한 몫을 되돌려 다음 번에 다시 저장한다."""
        with self.lock:
            g = self.g.setdefault(int(gid), {"d": {}, "t": {}})
            _add_days(g["d"], part.get("d") or {}, lambda w: w)
            for w, t in (part.get("t") or {}).items(): g["t"][w] = max(g["t"].get(w, ""), t)


def _add_days(dst, src, norm):
    for day, us in src.items():
        dd = dst.setdefault(day, {})
        for who, pages in (us or {}).items():
            cur = dd.setdefault(norm(who), {})
            for k, n in (pages or {}).items(): cur[k] = cur.get(k, 0) + int(n or 0)


def merge(doc, part, norm=lambda w: w, today=None, keep=None):
    """저장소 문서에 새 몫을 합치고 보관 기간이 지난 날을 지운다. norm 은 'd:디스코드ID' → 'c:CID' 바꾸기(인증한 사람)."""
    doc = dict(doc or {}); days = {k: dict(v) for k, v in (doc.get("d") or {}).items()}; last = dict(doc.get("t") or {})
    _add_days(days, (part or {}).get("d") or {}, norm)
    for w, t in ((part or {}).get("t") or {}).items():
        w = norm(w); last[w] = max(last.get(w, ""), t)
    cut = ((today or kst_now().date()) - datetime.timedelta(days=(keep or KEEP_DAYS) - 1)).isoformat()
    for d in [d for d in days if d < cut]: days.pop(d)
    seen = set()
    for us in days.values(): seen.update(us)
    last = {w: t for w, t in last.items() if w in seen and t[:10] >= cut}
    doc["d"] = days; doc["t"] = last
    return doc


def view(doc, days, today=None, name_of=None, norm=lambda w: w):
    """관리 페이지에 보여줄 통계. days 일(오늘 포함)과 그 앞 같은 길이(추이 비교용)."""
    today = today or kst_now().date(); days = max(1, min(int(days), KEEP_DAYS))
    dl = [(today - datetime.timedelta(days=i)).isoformat() for i in range(days - 1, -1, -1)]
    prev_from = (today - datetime.timedelta(days=2 * days - 1)).isoformat()
    src = (doc or {}).get("d") or {}
    lastseen = {}
    for w, t in ((doc or {}).get("t") or {}).items():
        w = norm(w); lastseen[w] = max(lastseen.get(w, ""), t)
    cur, prev = {}, {}
    for day, us in src.items():
        if day in dl: tgt = cur
        elif prev_from <= day < dl[0]: tgt = prev
        else: continue
        for who, pages in (us or {}).items():
            who = norm(who); u = tgt.setdefault(who, {})
            dp = u.setdefault(day, {})
            for k, n in (pages or {}).items(): dp[k] = dp.get(k, 0) + int(n or 0)
    idx = {d: i for i, d in enumerate(dl)}
    daily = [{"d": d, "v": 0, "u": 0} for d in dl]
    pages, page_users, users = {}, {}, []
    for who, byday in cur.items():
        s = [0] * days; pp = {}
        for day, dp in byday.items():
            n = sum(dp.values()); s[idx[day]] += n
            daily[idx[day]]["v"] += n
            if who != "_기타": daily[idx[day]]["u"] += 1
            for k, v in dp.items():
                pp[k] = pp.get(k, 0) + v; pages[k] = pages.get(k, 0) + v
                if who != "_기타": page_users.setdefault(k, set()).add(who)
        if who == "_기타": continue
        nm = (name_of(who) if name_of else None) or {}
        users.append({"id": who, "c": who[2:] if who.startswith("c:") else "", "n": nm.get("n", ""), "j": nm.get("j", ""),
                      "total": sum(s), "act": sum(1 for x in s if x), "last": lastseen.get(who, ""), "s": s,
                      "prev": sum(sum(dp.values()) for dp in (prev.get(who) or {}).values()),
                      "p": sorted(pp.items(), key=lambda kv: -kv[1])})
    users.sort(key=lambda u: (-u["total"], u["n"]))
    return {"days": dl, "daily": daily, "users": users,
            "pages": sorted(([k, v, len(page_users.get(k) or ())] for k, v in pages.items()), key=lambda x: -x[1]),
            "total": sum(x["v"] for x in daily), "people": len(users),
            "prevTotal": sum(sum(dp.values()) for u in prev.values() for dp in u.values()),
            "prevPeople": len([w for w in prev if w != "_기타"]), "keep": KEEP_DAYS}
