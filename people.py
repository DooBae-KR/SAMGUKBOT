"""사람(CID) 중심 인사 기록: 닉네임 이력·시즌별 소속·외부 인원·공유 블랙리스트·경고·유저검색.
bot.py의 DB 함수를 직접 가져오지 않고 req(method, path, body=None, prefer=None, cache=0)·upsert(table, rows, conflict)를 받아 쓴다(시험하기 쉽게).
서버 격리 원칙: 아군·적·중립 구분, 시즌 소속, 경고, 닉네임 이력은 모두 서버(guild_id) 기준으로만 읽고 쓴다. 서버 간에 공유하는 것은 '공유' 블랙리스트뿐이다."""
import re, urllib.parse, datetime

SIDES = {"ally": "아군", "enemy": "적", "neutral": "중립"}
SIDE_IN = {"아군": "ally", "동맹": "ally", "ally": "ally", "적": "enemy", "적군": "enemy", "enemy": "enemy", "중립": "neutral", "neutral": "neutral"}
_Q = lambda s: urllib.parse.quote(str(s), safe="")


def _IN(vals):
    """in.(...) 목록: 값마다 큰따옴표로 감싸 쉼표·괄호가 들어 있어도 깨지지 않게 한다."""
    return "(" + ",".join('"' + str(v).replace("\\", "\\\\").replace('"', '\\"') + '"' for v in vals) + ")"


def today_kst():
    return (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=9)).strftime("%Y-%m-%d")


def clean_nick(s): return re.sub(r"\s+", " ", str(s or "")).strip()[:25]


def valid_cid(c): c = str(c or "").strip(); return c.isascii() and c.isdigit() and 4 <= len(c) <= 14


def temp_cid(gid, nick): return f"N:{gid}:{clean_nick(nick)}"


def is_temp(gid, cid): return str(cid).startswith(f"N:{gid}:")


def _chunks(a, n):
    for i in range(0, len(a), n): yield a[i:i + n]


def _fetch_in(req, table, col, vals, select, extra="", per=100):
    out = []
    for part in _chunks(list(vals), per):
        out += req("GET", f"{table}?{col}=in.{_Q(_IN(part))}{extra}&select={select}&limit=5000") or []
    return out


def _min(*a): a = [x for x in a if x]; return min(a) if a else None
def _max(*a): a = [x for x in a if x]; return max(a) if a else None


def _put_nicks(req, upsert, gid, items):
    """items: {(cid,nick): (first,last)} → 기존 이력과 합쳐(처음=가장 이른 날, 마지막=가장 늦은 날) 저장."""
    if not items: return
    old = {}
    for r in _fetch_in(req, "sam_person_nick", "cid", {k[0] for k in items}, "cid,nick,first_seen,last_seen", f"&guild_id=eq.{gid}"): old[(r["cid"], r["nick"])] = r
    out = []
    for (cid, nick), (f, l) in items.items():
        o = old.get((cid, nick)) or {}
        out.append({"cid": cid, "nick": nick, "guild_id": gid, "first_seen": _min(f, o.get("first_seen")), "last_seen": _max(l, o.get("last_seen"))})
    upsert("sam_person_nick", out, "cid,nick,guild_id")


def sync_allies(req, upsert, gid, season, day=None):
    """현재 서버 명단(sam_emp)을 사람·닉네임 이력·이번 시즌 소속으로 옮긴다(여러 번 실행해도 같은 결과). → 처리 인원"""
    day = day or today_kst()
    emp = req("GET", f"sam_emp?guild_id=eq.{gid}&select=cid,name,job&order=cid&limit=100000") or []
    if not emp: return 0
    have = {r["cid"]: r for r in _fetch_in(req, "sam_person", "cid", [e["cid"] for e in emp], "cid,first_seen")}
    pe, items, se = [], {}, []
    for e in emp:
        cid, nick = e["cid"], clean_nick(e.get("name"))
        row = {"cid": cid, "pending": False, "first_seen": _min((have.get(cid) or {}).get("first_seen"), day), "last_seen": day}
        if nick: row["nick"] = nick; items[(cid, nick)] = (day, day)
        pe.append(row)
        se.append({"guild_id": gid, "season": season, "cid": cid, "nick": nick, "side": "ally", "job": e.get("job") or "", "source": "roster"})
    upsert("sam_person", pe, "cid"); _put_nicks(req, upsert, gid, items); upsert("sam_person_season", se, "guild_id,season,cid")
    return len(emp)


def sync_left(req, upsert, gid, season):
    """이번 시즌에 활동하다 이탈한 사람(sam_emp_left)과 기록만 남은 사람(sam_emp_stat에만 있는 CID)을 사람 표·이번 시즌 소속에 넣는다.
    이미 이번 시즌 소속이 있는 사람은 건드리지 않는다(구분을 손으로 바꾼 값 보존). → 새로 넣은 인원"""
    rows = {}
    for r in req("GET", f"sam_emp_left?guild_id=eq.{gid}&select=cid,name,job,left_date&order=cid&limit=100000") or []:
        if r.get("cid"): rows[r["cid"]] = {"cid": r["cid"], "nick": clean_nick(r.get("name")), "job": r.get("job") or "", "d": str(r.get("left_date") or "")[:10] or None, "src": "left"}
    emp = {r["cid"] for r in req("GET", f"sam_emp?guild_id=eq.{gid}&select=cid&order=cid&limit=100000") or []}
    for r in req("GET", f"sam_emp_stat?guild_id=eq.{gid}&select=cid,snap_date&order=cid,snap_date&limit=100000") or []:
        c = r.get("cid")
        if c and c not in emp and c not in rows: rows[c] = {"cid": c, "nick": "", "job": "", "d": str(r.get("snap_date") or "")[:10] or None, "src": "history"}
    if not rows: return 0
    have = {r["cid"] for r in req("GET", f"sam_person_season?guild_id=eq.{gid}&season=eq.{int(season)}&select=cid&order=cid&limit=100000") or []}
    new = [v for c, v in rows.items() if c not in have]
    if not new: return 0
    ex = {r["cid"]: r for r in _fetch_in(req, "sam_person", "cid", [v["cid"] for v in new], "cid,nick,first_seen,last_seen")}
    pe, items, se = [], {}, []
    for v in new:
        h = ex.get(v["cid"]) or {}; row = {"cid": v["cid"], "pending": False, "first_seen": _min(h.get("first_seen"), v["d"]), "last_seen": _max(h.get("last_seen"), v["d"])}
        if v["nick"]:
            items[(v["cid"], v["nick"])] = (v["d"], v["d"])
            if not h.get("nick"): row["nick"] = v["nick"]
        pe.append(row); se.append({"guild_id": gid, "season": int(season), "cid": v["cid"], "nick": v["nick"], "side": "ally", "job": v["job"], "source": v["src"]})
    upsert("sam_person", pe, "cid"); _put_nicks(req, upsert, gid, items); upsert("sam_person_season", se, "guild_id,season,cid")
    return len(new)


def sync_archive(req, upsert, gid, archives):
    """시즌 결산(archive)에 남은 이름(상위 10위 목록·시상)을 그 시즌 소속으로 넣는다. 결산에는 CID가 없어, 닉네임 이력에서 한 사람으로 정해지면 그 CID, 아니면 임시 ID.
    이미 그 시즌 소속이 있는 사람은 건드리지 않는다. → 새로 넣은 (시즌,사람) 수"""
    want = {}
    for a in archives or []:
        try: no = int(a.get("no"))
        except (TypeError, ValueError): continue
        st = a.get("stats") or {}; day = str(a.get("at") or "")[:10] or None
        for k in ("top_wm", "top_ct", "top_days", "top_pg"):
            for x in st.get(k) or []:
                n = clean_nick(x.get("n")); n and want.setdefault((no, n), {"job": x.get("j") or "", "d": day})
        for x in st.get("awards") or []:
            n = clean_nick(x.get("n")); n and want.setdefault((no, n), {"job": x.get("j") or "", "d": day})
    if not want: return 0
    nicks = {n for _, n in want}; byn = {}
    for part in _chunks(sorted(nicks), 100):
        for r in req("GET", f"sam_person_nick?guild_id=eq.{gid}&nick=in.{_Q(_IN(part))}&select=cid,nick&limit=5000") or []: byn.setdefault(r["nick"], set()).add(r["cid"])
    out, pe, items = [], {}, {}
    for (no, n), v in want.items():
        c = byn.get(n); cid = next(iter(c)) if c and len(c) == 1 else temp_cid(gid, n)
        out.append({"guild_id": gid, "season": no, "cid": cid, "nick": n, "side": "ally", "job": v["job"], "source": "archive"})
        pe[cid] = {"cid": cid, "nick": n, "pending": is_temp(gid, cid), "first_seen": v["d"], "last_seen": v["d"]}; items[(cid, n)] = (v["d"], v["d"])
    have = {(r["season"], r["cid"]) for r in _fetch_in(req, "sam_person_season", "cid", [o["cid"] for o in out], "season,cid", f"&guild_id=eq.{gid}")}
    new = [o for o in out if (o["season"], o["cid"]) not in have]
    if not new: return 0
    ex = {r["cid"]: r for r in _fetch_in(req, "sam_person", "cid", list(pe), "cid,nick,first_seen,last_seen")}
    rows = []
    for c, p in pe.items():
        h = ex.get(c) or {}; row = {"cid": c, "first_seen": _min(p["first_seen"], h.get("first_seen")), "last_seen": _max(p["last_seen"], h.get("last_seen"))}
        if not h: row.update(nick=p["nick"], pending=p["pending"])
        rows.append(row)
    upsert("sam_person", rows, "cid"); _put_nicks(req, upsert, gid, items); upsert("sam_person_season", new, "guild_id,season,cid")
    return len(new)


def sync_verified(req, upsert, gid, pairs):
    """디스코드에서 CID 인증을 했던 사람(인증 시 닉네임 포함)을 사람 표·닉네임 이력에 넣는다. 지금은 명단에 없어도(이탈·이전 시즌) 검색되게 한다.
    시즌 소속은 알 수 없으므로 만들지 않는다. 이미 있는 닉네임·날짜는 건드리지 않는다. → 새로 넣은 인원"""
    items = {}
    for c, n in (pairs or {}).items():
        c = str(c or "").strip(); n = clean_nick(n)
        if valid_cid(c) and n: items[c] = n
    if not items: return 0
    have_p = {r["cid"] for r in _fetch_in(req, "sam_person", "cid", list(items), "cid")}
    have_n = {(r["cid"], r["nick"]) for r in _fetch_in(req, "sam_person_nick", "cid", list(items), "cid,nick", f"&guild_id=eq.{gid}")}
    newp = [{"cid": c, "nick": n, "pending": False} for c, n in items.items() if c not in have_p]
    newn = [{"cid": c, "nick": n, "guild_id": gid} for c, n in items.items() if (c, n) not in have_n]
    if newp: upsert("sam_person", newp, "cid")
    if newn: upsert("sam_person_nick", newn, "cid,nick,guild_id")
    return len(newn)


def backfill_history(req, upsert, gid):
    """sam_user_history(지난 시즌 보관분)에서 시즌별 소속·닉네임 이력을 복원한다. 이미 있는 값은 더 이른/늦은 날짜로만 넓힌다. → 복원한 (시즌,CID) 수"""
    rows = req("GET", f"sam_user_history?guild_id=eq.{gid}&select=season,cid,nick,job,kind,snap_date&order=season,cid,snap_date,kind&limit=100000") or []
    sea, items, pe = {}, {}, {}
    for r in rows:
        if r.get("kind") not in ("stat", "left"): continue
        d = str(r.get("snap_date") or "")[:10] or None; nick = clean_nick(r.get("nick")); k = (r["season"], r["cid"])
        cur = sea.get(k)
        if cur is None or (d or "") >= (cur["_d"] or ""):                      # 시즌 안에서 가장 늦은 날짜의 닉네임·직업을 그 시즌 값으로
            sea[k] = {"guild_id": gid, "season": r["season"], "cid": r["cid"], "nick": nick or (cur or {}).get("nick", ""), "side": "ally", "job": r.get("job") or (cur or {}).get("job", ""), "source": "history", "_d": d}
        if nick:
            f, l = items.get((r["cid"], nick), (d, d)); items[(r["cid"], nick)] = (_min(f, d), _max(l, d))
        p = pe.setdefault(r["cid"], {"cid": r["cid"], "pending": False, "first_seen": d, "last_seen": d})
        p["first_seen"] = _min(p["first_seen"], d); p["last_seen"] = _max(p["last_seen"], d)
    if not sea: return 0
    have = {r["cid"]: r for r in _fetch_in(req, "sam_person", "cid", list(pe), "cid,first_seen,last_seen")}
    out = []
    for c, p in pe.items():
        h = have.get(c)
        if h: p = {"cid": c, "first_seen": _min(p["first_seen"], h.get("first_seen")), "last_seen": _max(p["last_seen"], h.get("last_seen"))}
        else: last = max((v for (s, cc), v in sea.items() if cc == c), key=lambda v: v["_d"] or "", default=None); p = {**p, "nick": (last or {}).get("nick") or None}
        out.append(p)
    upsert("sam_person", out, "cid")
    old_se = {(r["season"], r["cid"]) for r in req("GET", f"sam_person_season?guild_id=eq.{gid}&select=season,cid&order=season,cid&limit=100000") or []}
    upsert("sam_person_season", [{k: v for k, v in s.items() if k != "_d"} for kk, s in sea.items() if kk not in old_se], "guild_id,season,cid")
    _put_nicks(req, upsert, gid, items)
    return len(sea)


def add_external(req, upsert, gid, season, side, entries, day=None, source="manual"):
    """적·중립(또는 아군) 인원을 이 서버·이번 시즌에 넣는다. entries=[{cid?, nick, job?}]. CID가 없으면 서버별 임시 ID로 넣고 나중에 병합한다.
    같은 닉네임의 임시 항목이 있는데 이번에 CID가 오면 자동으로 합친다. 같은 닉네임의 CID가 이미 이 서버에 있으면 임시 항목을 만들지 않고 알려 준다.
    → (처리 수, 자동 병합 수, 메모 목록)"""
    side = SIDE_IN.get(str(side).strip().lower()) or SIDE_IN.get(str(side).strip()) or "enemy"
    day = day or today_kst(); notes = []; ok = []
    for e in entries:
        nick = clean_nick(e.get("nick")); cid = str(e.get("cid") or "").strip()
        if cid and not valid_cid(cid): notes.append(f"CID 형식 오류: {cid}"); continue
        if cid or nick: ok.append({"cid": cid, "nick": nick, "job": clean_nick(e.get("job"))[:10]})
    if not ok: return 0, 0, notes
    nicks = {x["nick"] for x in ok if x["nick"]}
    known = {}                                                      # 이 서버에서 이미 아는 닉네임 → 실제 CID들
    for r in _fetch_in(req, "sam_person_nick", "nick", nicks, "cid,nick", f"&guild_id=eq.{gid}") if nicks else []:
        if not str(r["cid"]).startswith("N:"): known.setdefault(r["nick"], set()).add(r["cid"])
    temps = {r["cid"] for r in _fetch_in(req, "sam_person", "cid", [temp_cid(gid, n) for n in nicks], "cid")} if nicks else set()
    merged = 0; todo = []
    for x in ok:
        if not x["cid"]:
            if x["nick"] in known: notes.append(f"{x['nick']}: 같은 닉네임의 CID가 이미 있습니다({'/'.join(sorted(known[x['nick']])[:2])}) — CID를 직접 입력해 주세요"); continue
            x["cid"] = temp_cid(gid, x["nick"]); x["pend"] = True
        elif x["nick"] and temp_cid(gid, x["nick"]) in temps:
            merge_person(req, upsert, gid, temp_cid(gid, x["nick"]), x["cid"]); merged += 1
        todo.append(x)
    if not todo: return 0, merged, notes
    have = {r["cid"]: r for r in _fetch_in(req, "sam_person", "cid", [x["cid"] for x in todo], "cid,first_seen")}
    pe, items, se = [], {}, []
    for x in todo:
        row = {"cid": x["cid"], "pending": bool(x.get("pend")), "first_seen": _min((have.get(x["cid"]) or {}).get("first_seen"), day), "last_seen": day}
        if x["nick"]: row["nick"] = x["nick"]; items[(x["cid"], x["nick"])] = (day, day)
        pe.append(row); se.append({"guild_id": gid, "season": season, "cid": x["cid"], "nick": x["nick"], "side": side, "job": x["job"], "source": source})
    upsert("sam_person", pe, "cid"); _put_nicks(req, upsert, gid, items); upsert("sam_person_season", se, "guild_id,season,cid")
    return len(todo), merged, notes


def merge_person(req, upsert, gid, src, dst):
    """이 서버의 임시 항목(N:서버번호:닉네임) src의 기록을 실제 CID dst로 옮기고 src를 지운다. 닉네임 이력·시즌 소속·경고·블랙리스트가 함께 넘어간다.
    다른 서버 기록은 건드리지 않는다(임시 ID는 서버별이므로 src에는 다른 서버 기록이 없다)."""
    if not is_temp(gid, src): raise ValueError("이 서버의 임시 항목(CID 미확인)만 병합할 수 있습니다.")
    if not valid_cid(dst): raise ValueError("합칠 CID는 숫자로 입력해 주세요.")
    s = (req("GET", f"sam_person?cid=eq.{_Q(src)}&select=*&limit=1") or [None])[0]
    d = (req("GET", f"sam_person?cid=eq.{_Q(dst)}&select=*&limit=1") or [None])[0]
    nk = req("GET", f"sam_person_nick?cid=eq.{_Q(src)}&guild_id=eq.{gid}&select=*&limit=5000") or []
    if s or nk:
        row = {"cid": dst, "pending": False, "first_seen": _min((s or {}).get("first_seen"), (d or {}).get("first_seen")), "last_seen": _max((s or {}).get("last_seen"), (d or {}).get("last_seen"))}
        if not (d or {}).get("nick") and (s or {}).get("nick"): row["nick"] = s["nick"]
        upsert("sam_person", [row], "cid")
    if nk: _put_nicks(req, upsert, gid, {(dst, r["nick"]): (r.get("first_seen"), r.get("last_seen")) for r in nk})
    ss = req("GET", f"sam_person_season?cid=eq.{_Q(src)}&guild_id=eq.{gid}&select=*&limit=5000") or []
    have = {r["season"] for r in req("GET", f"sam_person_season?cid=eq.{_Q(dst)}&guild_id=eq.{gid}&select=season&limit=5000") or []}
    mv = [{**{k: v for k, v in r.items() if k != "updated_at"}, "cid": dst} for r in ss if r["season"] not in have]
    if mv: upsert("sam_person_season", mv, "guild_id,season,cid")
    req("PATCH", f"sam_warn?cid=eq.{_Q(src)}&guild_id=eq.{gid}", {"cid": dst}, prefer="return=minimal")
    bl = (req("GET", f"sam_blacklist?cid=eq.{_Q(src)}&guild_id=eq.{gid}&select=*&limit=1") or [None])[0]
    if bl and not req("GET", f"sam_blacklist?cid=eq.{_Q(dst)}&guild_id=eq.{gid}&select=cid&limit=1"): upsert("sam_blacklist", [{**bl, "cid": dst}], "cid,guild_id")
    for t in ("sam_blacklist", "sam_person_season", "sam_person_nick"): req("DELETE", f"{t}?cid=eq.{_Q(src)}&guild_id=eq.{gid}", prefer="return=minimal")
    req("DELETE", f"sam_person?cid=eq.{_Q(src)}", prefer="return=minimal")


def set_side(req, upsert, gid, season, cid, side):
    """이 서버·이번 시즌의 구분만 바꾼다. 이 서버에서 아는 사람이어야 한다."""
    side = SIDE_IN.get(str(side).strip())
    if not side: raise ValueError("구분이 올바르지 않습니다.")
    if not known_here(req, gid, cid): raise ValueError("이 서버에서 등록되지 않은 사람입니다.")
    nick = ((req("GET", f"sam_person?cid=eq.{_Q(cid)}&select=nick&limit=1") or [{}])[0] or {}).get("nick") or ""
    cur = (req("GET", f"sam_person_season?guild_id=eq.{gid}&season=eq.{int(season)}&cid=eq.{_Q(cid)}&select=job&limit=1") or [{}])[0] or {}
    upsert("sam_person_season", [{"guild_id": gid, "season": int(season), "cid": cid, "nick": nick, "side": side, "job": cur.get("job") or "", "source": "manual"}], "guild_id,season,cid")
    return side


def known_here(req, gid, cid):
    """이 서버의 시즌 소속·닉네임 이력에 있는 사람인지."""
    return bool(req("GET", f"sam_person_season?guild_id=eq.{gid}&cid=eq.{_Q(cid)}&select=cid&limit=1") or req("GET", f"sam_person_nick?guild_id=eq.{gid}&cid=eq.{_Q(cid)}&select=cid&limit=1"))


def parse_paste(text):
    """붙여넣은 표(탭·쉼표·공백 구분) → entries. 숫자만 있는 칸은 CID, 나머지는 닉네임. 머리글 줄은 건너뛴다.
    예) '12345678 홍길동' / '홍길동' / '12345678\t홍길동\t천공' / 'CID,닉네임'"""
    out, bad = [], []
    for ln in str(text or "").splitlines():
        ln = ln.strip()
        if not ln: continue
        parts = [p.strip() for p in re.split(r"\t|,|;", ln) if p.strip()]
        if len(parts) == 1 and " " in parts[0] and re.match(r"^\d{4,14}\s", parts[0]): parts = parts[0].split(None, 1)
        low = [re.sub(r"\s+", "", p).lower() for p in parts]
        if any(p in ("cid", "캐릭터id", "캐릭터아이디") for p in low) or ("닉네임" in low and not any(p.isdigit() for p in low)): continue
        cid = next((p for p in parts if p.isdigit() and 4 <= len(p) <= 14), "")
        rest = [p for p in parts if p != cid]
        nick = clean_nick(rest[0]) if rest else ""
        job = clean_nick(rest[1])[:10] if len(rest) > 1 else ""
        if not cid and not nick: bad.append(ln); continue
        out.append({"cid": cid, "nick": nick, "job": job})
    return out, bad


# ---------- 블랙리스트(서버 간 공유) ----------
def bl_visible(req, gid, cid=None, cache=0):
    """이 서버에서 볼 수 있는 블랙리스트: 공유된 것 + 이 서버가 등록한 것. 같은 CID가 여러 서버에 있으면 이 서버 것을 먼저."""
    path = f"sam_blacklist?or=(shared.eq.true,guild_id.eq.{gid})&select=*&order=created_at.desc&limit=5000"
    if cid: path = f"sam_blacklist?cid=eq.{_Q(cid)}&or=(shared.eq.true,guild_id.eq.{gid})&select=*&limit=20"
    rows = req("GET", path, cache=cache) or []
    return sorted(rows, key=lambda r: 0 if r.get("guild_id") == gid else 1)


def bl_add(req, upsert, gid, cid, nick, reason, by, shared=True):
    cid = str(cid).strip()
    if not valid_cid(cid): raise ValueError("CID는 숫자만 입력해 주세요.")
    old = (req("GET", f"sam_blacklist?cid=eq.{_Q(cid)}&guild_id=eq.{gid}&select=nick&limit=1") or [None])[0]
    nick = clean_nick(nick) or (old or {}).get("nick") or ""
    upsert("sam_blacklist", [{"cid": cid, "guild_id": gid, "nick": nick, "reason": str(reason or "")[:150], "shared": bool(shared), "added_by": str(by)[:30]}], "cid,guild_id")
    return "수정" if old else "등록"


def bl_remove(req, gid, cid):
    """이 서버가 등록한 항목만 해제한다(다른 서버 항목은 건드리지 못함)."""
    cid = str(cid).strip()
    if not req("GET", f"sam_blacklist?cid=eq.{_Q(cid)}&guild_id=eq.{gid}&select=cid&limit=1"): raise ValueError("이 서버가 등록한 블랙리스트에 없는 CID입니다.")
    req("DELETE", f"sam_blacklist?cid=eq.{_Q(cid)}&guild_id=eq.{gid}", prefer="return=minimal")


def bl_edit(req, upsert, gid, cid, fields, by):
    """이 서버가 등록한 블랙리스트 한 줄을 고친다(닉네임·사유·범위·지역·직위·최고무훈·본계·비고). 다른 서버 등록분은 고칠 수 없다.
    예전 저장소(db)에만 있던 항목은 이 표에 새로 넣는다. → 바뀐 칸 이름 목록"""
    cid = str(cid or "").strip()
    if not valid_cid(cid): raise ValueError("CID가 올바르지 않습니다.")
    f = fields or {}
    row = {}
    if "nick" in f: row["nick"] = clean_nick(f.get("nick"))
    if "reason" in f: row["reason"] = str(f.get("reason") or "").strip()[:150]
    if "shared" in f: row["shared"] = bool(f.get("shared"))
    if "region" in f: row["region"] = clean_nick(f.get("region"))[:20] or None
    if "title" in f: row["title"] = clean_nick(f.get("title"))[:20] or None
    if "merit" in f: row["merit"] = _merit(f.get("merit"))
    if "main_nick" in f: row["main_nick"] = clean_nick(f.get("main_nick")) or None
    if "note" in f: row["note"] = str(f.get("note") or "").strip()[:100] or None
    if not row: raise ValueError("고칠 내용이 없습니다.")
    mine = req("GET", f"sam_blacklist?cid=eq.{_Q(cid)}&guild_id=eq.{gid}&select=cid&limit=1")
    try:
        if mine: req("PATCH", f"sam_blacklist?cid=eq.{_Q(cid)}&guild_id=eq.{gid}", row, prefer="return=minimal")
        else: upsert("sam_blacklist", [{"cid": cid, "guild_id": gid, "nick": row.get("nick", ""), "reason": row.get("reason", ""), "shared": row.get("shared", False), "added_by": str(by)[:30], **{k: row[k] for k in BL_INFO if k in row}}], "cid,guild_id")
    except Exception as e:
        if any(x in str(e) for x in ("42703", "PGRST204", "region", "main_nick")):
            raise ValueError("블랙리스트에 지역·직위 등을 저장할 칸이 아직 없습니다. 저장소의 migrations/009_sam_blacklist_info.sql을 Supabase SQL Editor에서 실행해 주세요.")
        raise
    return list(row)


# 붙여넣은 명단의 머리글 → 블랙리스트 칸 (지역·직위·이름·cid·최고무훈·본계·비고)
BL_HEAD = {"지역": "region", "직위": "title", "이름": "nick", "닉네임": "nick", "cid": "cid", "캐릭터id": "cid", "캐릭터아이디": "cid",
           "최고무훈": "merit", "무훈": "merit", "본계": "main_nick", "본캐": "main_nick", "비고": "note", "사유": "reason"}
BL_INFO = ("region", "title", "merit", "main_nick", "note")


def _merit(v):
    v = re.sub(r"[,\s]", "", str(v or ""))
    return int(v) if v.isdigit() else None


def parse_bl_paste(text):
    """블랙리스트용 명단 붙여넣기 → (rows, bad). 머리글 줄(지역·직위·이름·cid·최고무훈·본계·비고)이 있으면 칸 위치를 따르고,
    없으면 숫자 칸은 CID, 나머지 첫 칸은 닉네임으로 본다. '총 106명' 같은 줄은 건너뛴다.
    같은 CID가 두 번 나오면 한 줄로 합치고, 지역이 다르면 '고시/하음'처럼 잇는다."""
    cols, out, bad = None, {}, []
    for ln in str(text or "").splitlines():
        if not ln.strip(): continue
        cells = [c.strip() for c in (ln.split("\t") if "\t" in ln else re.split(r",|;", ln))]
        if len(cells) == 1: cells = cells[0].split()                         # '12345678 홍길동'처럼 띄어쓰기로만 나눈 줄
        low = [re.sub(r"\s+", "", c).lower() for c in cells]
        if "cid" in low or "캐릭터id" in low or ("이름" in low and "지역" in low):
            cols = {i: BL_HEAD[c] for i, c in enumerate(low) if c in BL_HEAD}; continue
        if re.fullmatch(r"총\s*\d+\s*명", "".join(cells)): continue
        if cols:
            r = {k: cells[i] for i, k in cols.items() if i < len(cells) and cells[i]}
        else:
            cid = next((c for c in cells if c.isdigit() and 4 <= len(c) <= 14), "")
            rest = [c for c in cells if c and c != cid]
            r = {"cid": cid, "nick": rest[0] if rest else ""}
        cid = str(r.get("cid") or "").strip()
        if not valid_cid(cid): bad.append(ln.strip()[:60]); continue
        row = {"cid": cid, "nick": clean_nick(r.get("nick")), "region": clean_nick(r.get("region"))[:20], "title": clean_nick(r.get("title"))[:20],
               "merit": _merit(r.get("merit")), "main_nick": clean_nick(r.get("main_nick")), "note": str(r.get("note") or "").strip()[:100], "reason": str(r.get("reason") or "").strip()[:150]}
        o = out.get(cid)
        if o:
            if row["region"] and row["region"] not in o["region"].split("/"): o["region"] = "/".join(x for x in (o["region"], row["region"]) if x)[:20]
            for k in ("nick", "title", "main_nick", "note", "reason"): o[k] = o[k] or row[k]
            o["merit"] = _max(o["merit"], row["merit"])
        else: out[cid] = row
    return list(out.values()), bad


def bl_add_many(req, upsert, gid, rows, reason, by, shared=False):
    """붙여넣은 명단을 한꺼번에 블랙리스트에 넣는다(이미 있으면 수정). rows: parse_bl_paste 결과. → (등록 수, 수정 수)"""
    if not rows: raise ValueError("등록할 CID가 없습니다. 머리글(지역·직위·이름·cid·최고무훈·본계·비고)과 함께 붙여넣어 주세요.")
    if len(rows) > 500: raise ValueError("한 번에 500명까지 등록할 수 있습니다.")
    old = {r["cid"] for r in _fetch_in(req, "sam_blacklist", "cid", [r["cid"] for r in rows], "cid", f"&guild_id=eq.{gid}")}
    base = str(reason or "").strip()[:150]
    out = [{"cid": r["cid"], "guild_id": gid, "nick": r["nick"], "reason": r.get("reason") or base, "shared": bool(shared), "added_by": str(by)[:30],
            **{k: r.get(k) or None for k in BL_INFO}} for r in rows]
    try: upsert("sam_blacklist", out, "cid,guild_id")
    except Exception as e:
        if any(x in str(e) for x in ("42703", "PGRST204", "region", "main_nick")):
            raise ValueError("블랙리스트에 지역·직위 등을 저장할 칸이 아직 없습니다. 저장소의 migrations/009_sam_blacklist_info.sql을 Supabase SQL Editor에서 실행해 주세요.")
        raise
    n_old = sum(1 for r in rows if r["cid"] in old)
    return len(rows) - n_old, n_old


# ---------- 경고 ----------
def warn_add(req, gid, cid, nick, kind, reason, by):
    cid = str(cid or "").strip()
    if not cid or len(cid) > 60 or not known_here(req, gid, cid): raise ValueError("이 서버에서 등록된 사람이 아닙니다.")
    req("POST", "sam_warn", [{"guild_id": gid, "cid": cid, "nick": clean_nick(nick), "kind": ("우수" if str(kind).strip() == "우수" else "경고"), "reason": str(reason or "")[:200], "by_name": str(by)[:30], "cleared": False}], prefer="return=minimal")


def warn_clear(req, gid, wid):
    try: wid = int(wid)
    except (TypeError, ValueError): raise ValueError("경고 번호가 올바르지 않습니다.")
    req("PATCH", f"sam_warn?guild_id=eq.{gid}&id=eq.{wid}", {"cleared": True}, prefer="return=minimal")


# ---------- 공통코드(동맹 정보·성지 정보) · 이탈 종류 ----------
CODE_GRP = {"alliance": "동맹 정보", "shrine": "성지 정보"}
LEAVE_TYPES = ("이맹", "미접")


def _txt(v, n, label, need=False):
    v = re.sub(r"\s+", " ", str(v if v is not None else "")).strip()
    if need and not v: raise ValueError(f"{label}을(를) 입력해 주세요.")
    if len(v) > n: raise ValueError(f"{label}은(는) {n}자 이내로 입력해 주세요.")
    return v


def _int(v, lo, hi, label, blank_ok=False):
    s = str(v if v is not None else "").strip()
    if not s and blank_ok: return ""
    if not re.fullmatch(r"\d{1,7}", s) or not lo <= int(s) <= hi: raise ValueError(f"{label}은(는) {lo}~{hi} 사이 숫자로 입력해 주세요.")
    return str(int(s))


def code_list(req, gid):
    """sam_code 전체(서버별) → [{id, grp, season, name, c1..c4}]. 표가 아직 없으면 빈 목록."""
    try: return req("GET", f"sam_code?guild_id=eq.{gid}&select=id,grp,season,name,c1,c2,c3,c4,by_name&order=grp,season.desc,name&limit=5000") or []
    except Exception: return []


def code_save(req, gid, body, by):
    """동맹 정보: 주코드1=아군/적군, 주코드2=중립 여부(Y/N), 주코드3=공백. 성지 정보: 주코드1=레벨, 주코드2=정철 소모 수, 주코드3=좌표, 주코드4=성지 구분."""
    grp = str(body.get("grp") or "")
    if grp not in CODE_GRP: raise ValueError("구분이 올바르지 않습니다.")
    season = int(_int(body.get("season"), 0, 999, "분류코드(시즌)"))
    name = _txt(body.get("name"), 30, "동맹명" if grp == "alliance" else "성지명", need=True)
    if grp == "alliance":
        side, neu = str(body.get("c1") or "").strip(), "Y" if str(body.get("c2") or "").strip().upper() in ("Y", "1", "TRUE", "중립") else "N"
        if neu == "Y": side = ""                                          # 중립이면 아군·적군 구분이 없다
        elif side not in ("아군", "적군"): raise ValueError("아군/적군 여부를 고르거나 중립으로 표시해 주세요.")
        c = {"c1": side, "c2": neu, "c3": "", "c4": ""}
    else:
        c = {"c1": _int(body.get("c1"), 1, 20, "레벨"), "c2": _int(body.get("c2"), 0, 9999999, "정철 소모 개수", True) or "0",
             "c3": _txt(body.get("c3"), 24, "좌표"), "c4": _txt(body.get("c4"), 12, "성지 구분")}
    row = {"guild_id": gid, "grp": grp, "season": season, "name": name, **c, "by_name": str(by or "")[:30], "updated_at": datetime.datetime.utcnow().isoformat() + "Z"}
    cid = str(body.get("id") or "").strip()
    try:
        if cid:
            if not cid.isdigit(): raise ValueError("수정할 항목이 올바르지 않습니다.")
            req("PATCH", f"sam_code?guild_id=eq.{gid}&id=eq.{cid}", {k: v for k, v in row.items() if k not in ("guild_id", "grp")}, prefer="return=minimal")
        else:
            req("POST", "sam_code?on_conflict=guild_id,grp,season,name", [row], prefer="resolution=merge-duplicates,return=minimal")
    except RuntimeError as e:
        s = str(e)
        if "sam_code" in s and ("PGRST205" in s or "42P01" in s or "does not exist" in s): raise ValueError("공통코드 표(sam_code)가 아직 없습니다. 저장소의 migrations/006_sam_code.sql을 Supabase SQL Editor에서 실행해 주세요.")
        if "23505" in s or "duplicate" in s: raise ValueError("같은 시즌에 같은 이름이 이미 있습니다.")
        raise
    return "수정" if cid else "저장"


def code_del(req, gid, cid):
    if not str(cid).isdigit(): raise ValueError("삭제할 항목이 올바르지 않습니다.")
    req("DELETE", f"sam_code?guild_id=eq.{gid}&id=eq.{cid}", prefer="return=minimal")


def left_mark(req, gid, cid, typ, season, alliance, by):
    """이탈자에 이탈 종류를 기록한다. typ: '이맹'(시즌+동맹명 필요) | '미접' | ''(분류 해제). 이맹의 동맹명은 그 시즌의 공통코드(동맹 정보)에 있어야 한다."""
    cid = str(cid or "").strip(); typ = str(typ or "").strip()
    if not cid.isdigit(): raise ValueError("CID가 올바르지 않습니다.")
    if typ and typ not in LEAVE_TYPES: raise ValueError("이탈 종류는 이맹 또는 미접자입니다.")
    patch = {"leave_type": typ or None, "to_season": None, "to_alliance": None, "marked_by": str(by or "")[:30] if typ else None, "marked_at": datetime.datetime.utcnow().isoformat() + "Z" if typ else None}
    if typ == "이맹":
        s = int(_int(season, 0, 999, "시즌")); al = _txt(alliance, 30, "동맹명", need=True)
        if not req("GET", f"sam_code?guild_id=eq.{gid}&grp=eq.alliance&season=eq.{s}&name=eq.{_Q(al)}&select=id&limit=1"):
            raise ValueError("그 시즌의 공통코드(동맹 정보)에 없는 동맹명입니다. 먼저 공통코드 탭에서 동맹을 등록해 주세요.")
        patch.update(to_season=s, to_alliance=al)
    try:
        if not req("GET", f"sam_emp_left?guild_id=eq.{gid}&cid=eq.{_Q(cid)}&select=cid&limit=1"): raise ValueError("이탈자 목록에 없는 CID입니다.")
        req("PATCH", f"sam_emp_left?guild_id=eq.{gid}&cid=eq.{_Q(cid)}", patch, prefer="return=minimal")
    except RuntimeError as e:
        if "leave_type" in str(e) or "42703" in str(e) or "PGRST204" in str(e): raise ValueError("이탈 종류 칸이 아직 없습니다. 저장소의 migrations/006_sam_code.sql을 Supabase SQL Editor에서 실행해 주세요.")
        raise
    return typ


# ---------- 주간 인원 변동(월요일 기준) ----------
def member_flow(req, gid, who, alt_cids, today):
    """이번 주(월요일~오늘)·지난주(월~일)에 들어온 사람과 나간 사람. who = {cid: {n, j, t}}(현재 명단의 본계정).
    입장 = 처음 확인일(sam_person.first_seen, 명단을 반영한 날) 기준. 기록을 시작한 날 이전부터 있던 사람은 신규로 세지 않는다.
    이탈 = sam_emp_left.left_date 기준(부계정 제외: 지금 연결된 부계 + 정리되며 extra.alt_of가 남은 부계). 읽기에 실패한 쪽은 None."""
    D = datetime.date.fromisoformat
    td = D(today); mon = td - datetime.timedelta(days=td.weekday()); prev = mon - datetime.timedelta(days=7)
    wk = lambda d: 0 if d >= mon.isoformat() else 1 if d >= prev.isoformat() else None
    out = {"today": today, "mon": mon.isoformat(), "prev": prev.isoformat(), "base": "", "in": None, "out": None}
    try:
        fs = {r["cid"]: str(r.get("first_seen") or "")[:10] for r in _fetch_in(req, "sam_person", "cid", list(who), "cid,first_seen")}
        base = min((v for v in fs.values() if v), default="")
        out["base"] = base
        ins = []
        for c, v in fs.items():
            w = wk(v) if v and v > base else None
            if w is not None: ins.append({"n": who[c].get("n", ""), "j": who[c].get("j", ""), "t": who[c].get("t", ""), "d": v, "w": w})
        out["in"] = sorted(ins, key=lambda x: (x["w"], -int(x["d"].replace("-", "")), x["n"]))
    except Exception: pass
    try:
        outs = []
        for r in req("GET", f"sam_emp_left?guild_id=eq.{gid}&left_date=gte.{prev.isoformat()}&select=cid,name,job,left_date,last_stat,extra&order=left_date.desc&limit=5000") or []:
            d = str(r.get("left_date") or "")[:10]; w = wk(d) if d else None
            if w is None or r["cid"] in alt_cids or was_alt(r.get("extra")): continue
            ls = r.get("last_stat") or {}
            outs.append({"n": r.get("name") or "", "j": r.get("job") or "", "t": ls.get("title") or "", "d": d, "w": w, "m": ls.get("war_merit") or 0, "g": ls.get("contribution") or 0})
        out["out"] = outs
    except Exception: pass
    return out


# ---------- 본계 탈퇴 → 부계정 추방 권고·정리 ----------
def alt_plan(links, present, gone):
    """명단을 반영할 때 부계정 연결(sam_emp_alt) 처리 계획.
    links = [{alt_cid, alt_name, main_cid}], present = 반영 후 명단에 있는 CID, gone = 이번에 이탈 처리되는 CID.
    → (kick, unlink)
      kick: 이번에 본계가 동맹을 나갔는데 부계는 아직 명단에 있는 연결(추방 권고 알림 대상)
      unlink: 본계·부계가 모두 명단에 없는 연결(부계정 정보에서 뺀다. 사람 표·이탈자 표는 그대로라 유저검색에는 남는다)"""
    present, gone = set(present), set(gone)
    kick, unlink = [], []
    for l in links or []:
        a, m = str(l.get("alt_cid") or ""), str(l.get("main_cid") or "")
        if not a or not m or a == m or m in present: continue
        if a in present:
            if m in gone: kick.append(l)
        else: unlink.append(l)
    return kick, unlink


def alt_notices(kick, unlink, name):
    """#인사관리 알림 문장. name(cid) → 표시할 닉네임."""
    out = []
    if kick:
        out.append("⚠️ **부계정 추방 권고** — 본계가 동맹을 나갔는데 부계정이 아직 동맹에 남아 있습니다. 추방을 검토해 주세요.\n"
                   + "\n".join(f"• 부계 **{name(l['alt_cid'])}** (CID `{l['alt_cid']}`) ← 본계 **{name(l['main_cid'])}** 탈퇴" for l in kick[:20])
                   + (f"\n…외 {len(kick) - 20}명" if len(kick) > 20 else "")
                   + "\n추방되어 명단에서 빠지면 부계정 정보에서 자동으로 정리됩니다(유저검색에는 남아요).")
    if unlink:
        out.append("🧹 **부계정 정리** — 본계·부계가 모두 동맹을 나가 부계정 정보에서 뺐습니다. 유저검색에서는 계속 찾을 수 있어요.\n"
                   + "\n".join(f"• **{name(l['alt_cid'])}** (본계 {name(l['main_cid'])})" for l in unlink[:20])
                   + (f"\n…외 {len(unlink) - 20}명" if len(unlink) > 20 else ""))
    return out


def left_info(r):
    """이탈자 표 한 줄 → 유저검색에 보일 탈퇴 정보(나간 날·이탈 종류·옮겨 간 동맹·나갈 때 닉네임·직업·마지막 수치)."""
    ls = r.get("last_stat") or {}
    return {"date": str(r.get("left_date") or "")[:10], "name": r.get("name") or "", "job": r.get("job") or "", "type": r.get("leave_type") or "",
            "to_season": r.get("to_season"), "to_alliance": r.get("to_alliance") or "", "title": ls.get("title") or "",
            "merit": ls.get("tm", ls.get("sw", ls.get("war_merit"))), "contrib": ls.get("tc", ls.get("sc", ls.get("contribution"))), "stat_date": str(ls.get("snap_date") or "")[:10]}


def was_alt(extra):
    """이탈자 표(sam_emp_left)의 extra에 '부계정이었음' 표시가 있으면 본계 닉네임, 없으면 ''."""
    return str((extra or {}).get("alt_of") or "") if isinstance(extra, dict) else ""


# ---------- 비고(서버별 메모) ----------
def note_set(req, gid, cid, note, by, frm=None, check=False):
    """사람(CID)마다 이 서버에서만 보이는 비고 한 줄과 '중간합류 동맹'(타 동맹에서 넘어온 이력)을 저장한다.
    note·frm이 None이면 그 칸은 건드리지 않고, 둘 다 비면 기록을 지운다."""
    cid = str(cid or "").strip()
    note = None if note is None else re.sub(r"\s+", " ", str(note)).strip()[:200]
    frm = None if frm is None else re.sub(r"\s+", " ", str(frm)).strip()[:30]
    if not cid or len(cid) > 60 or (check and not known_here(req, gid, cid)): raise ValueError("이 서버에서 등록된 사람이 아닙니다.")      # 타 동맹과 오가는 사람은 이 서버 이력에 없을 수 있어 기본은 확인하지 않는다(check=True일 때만 확인)
    miss8 = ValueError("중간합류 동맹 저장용 칸이 아직 없습니다. 저장소의 migrations/008_sam_person_from_alliance.sql을 Supabase SQL Editor에서 실행해 주세요.")
    try:
        has_f = True
        try: cur = (req("GET", f"sam_person_note?guild_id=eq.{gid}&cid=eq.{_Q(cid)}&select=note,from_alliance&limit=1") or [None])[0] or {}
        except RuntimeError as e:
            if "from_alliance" not in str(e): raise
            has_f = False
            if frm: raise miss8
            cur = (req("GET", f"sam_person_note?guild_id=eq.{gid}&cid=eq.{_Q(cid)}&select=note&limit=1") or [None])[0] or {}
        n = note if note is not None else (cur.get("note") or "")
        f = frm if frm is not None else (cur.get("from_alliance") or "")
        if not n and not f: req("DELETE", f"sam_person_note?guild_id=eq.{gid}&cid=eq.{_Q(cid)}", prefer="return=minimal"); return ""
        row = {"guild_id": gid, "cid": cid, "note": n, "by_name": str(by or "")[:30], "updated_at": datetime.datetime.utcnow().isoformat() + "Z"}
        if has_f: row["from_alliance"] = f
        req("POST", "sam_person_note?on_conflict=guild_id,cid", [row], prefer="resolution=merge-duplicates,return=minimal")
    except RuntimeError as e:
        if "sam_person_note" in str(e) or "PGRST205" in str(e) or "42P01" in str(e): raise ValueError("비고 저장용 표(sam_person_note)가 아직 없습니다. 저장소의 migrations/005_sam_person_note.sql을 Supabase SQL Editor에서 실행해 주세요.")
        raise
    return n or f


def notes_for(req, gid, cids):
    """cid → {note, by, frm}. 표가 없거나 읽기에 실패하면 빈 결과(from_alliance 칸이 없으면 그 칸만 빼고 읽는다)."""
    for cols in ("cid,note,by_name,from_alliance", "cid,note,by_name"):
        try: return {r["cid"]: {"note": r.get("note") or "", "by": r.get("by_name") or "", "frm": r.get("from_alliance") or ""} for r in _fetch_in(req, "sam_person_note", "cid", cids, cols, f"&guild_id=eq.{gid}")}
        except Exception: continue
    return {}


# ---------- 인사 페이지 메모 (인원별 여러 건 + 공용 메모장) ----------
def _memo_err(e):
    if "sam_memo" in str(e) or "PGRST205" in str(e) or "42P01" in str(e):
        return ValueError("메모 저장용 표(sam_memo)가 아직 없습니다. 저장소의 migrations/007_sam_memo.sql을 Supabase SQL Editor에서 실행해 주세요.")
    return e


def memo_add(req, gid, cid, body, by):
    """cid가 비어 있으면 공용 메모장, 있으면 그 사람의 메모 한 건을 추가한다."""
    cid = str(cid or "").strip(); body = re.sub(r"[ \t]+", " ", str(body or "").replace("\r", "")).strip()[:500]
    if not body: raise ValueError("메모 내용을 입력해 주세요.")
    if len(cid) > 60: raise ValueError("잘못된 CID입니다.")      # 타 동맹 인원도 적을 수 있어 이 서버 이력은 확인하지 않는다
    try:
        if len(req("GET", f"sam_memo?guild_id=eq.{gid}&cid=eq.{_Q(cid)}&select=id&limit=201") or []) > 200: raise ValueError("메모가 너무 많습니다(200건). 오래된 메모를 지워 주세요.")
        req("POST", "sam_memo", [{"guild_id": gid, "cid": cid, "body": body, "by_name": str(by or "")[:30]}], prefer="return=minimal")
    except RuntimeError as e: raise _memo_err(e)


def memo_del(req, gid, mid):
    try: mid = int(mid)
    except Exception: raise ValueError("잘못된 메모입니다.")
    try: req("DELETE", f"sam_memo?guild_id=eq.{gid}&id=eq.{mid}", prefer="return=minimal")
    except RuntimeError as e: raise _memo_err(e)


def memo_list(req, gid, cid=""):
    try: return req("GET", f"sam_memo?guild_id=eq.{gid}&cid=eq.{_Q(str(cid or ''))}&select=id,body,by_name,created_at&order=created_at.desc&limit=200") or []
    except RuntimeError as e: raise _memo_err(e)


def memos_for(req, gid, cids):
    """cid → 메모 목록(최신순). 표가 없거나 읽기에 실패하면 빈 결과."""
    out = {}
    try:
        for r in _fetch_in(req, "sam_memo", "cid", cids, "id,cid,body,by_name,created_at", f"&guild_id=eq.{gid}&order=created_at.desc"): out.setdefault(r["cid"], []).append(r)
    except Exception: pass
    return out


# ---------- 지난 시즌 무훈·공헌 ----------
def _season_totals(rows):
    """한 사람의 한 시즌 stat 기록들 → {m: 총 무훈, c: 총 공헌, s: 공성 합, approx: 주간 값으로 추정했는지}.
    총 무훈·총 공헌(누적)이 있으면 마지막 누적값을 그대로 쓰고, 없으면 주(월~일) 사이클 상대값을 합산한 근사치를 쓴다."""
    D = datetime.date.fromisoformat
    L = sorted(rows, key=lambda r: str(r.get("snap_date") or ""))
    wk, prev = {}, {}
    for r in L:
        try: d = D(str(r["snap_date"])[:10])
        except (KeyError, ValueError): continue
        w = (d - datetime.timedelta(days=d.weekday())).isoformat()
        cur = [r.get("war_merit") or 0, r.get("contribution") or 0, r.get("siege_count") or 0]
        a = wk.setdefault(w, [0, 0, 0]); pv = prev.setdefault(w, [0, 0, 0])
        for k in range(3):
            if cur[k] == 0 and pv[k] > 0: continue
            a[k] += cur[k] - pv[k] if cur[k] >= pv[k] else cur[k]
            pv[k] = cur[k]
    weekly = [sum(v[k] for v in wk.values()) for k in range(3)]
    tm = next((r["total_merit"] for r in reversed(L) if r.get("total_merit") is not None), None)
    tc = next((r["total_contribution"] for r in reversed(L) if r.get("total_contribution") is not None), None)
    return {"m": tm if tm is not None else weekly[0], "c": tc if tc is not None else weekly[1], "s": weekly[2], "approx": tm is None or tc is None}


def season_history(req, gid, cids):
    """cid → [{season, m, c, s, approx, left}] (지난 시즌 보관분 sam_user_history에서). 표가 없거나 읽기 실패면 빈 결과."""
    out = {}
    try:
        rows = _fetch_in(req, "sam_user_history", "cid", cids, "season,kind,cid,snap_date,war_merit,contribution,siege_count,total_merit,total_contribution,extra",
                         f"&guild_id=eq.{gid}&kind=in.(stat,left)&order=season,snap_date", per=5)
    except Exception:
        return out
    g = {}
    for r in rows:
        v = g.setdefault((r["cid"], r["season"]), {"stat": [], "left": None})
        if r.get("kind") == "stat": v["stat"].append(r)
        else: v["left"] = r
    for (cid, season), v in g.items():
        if v["stat"]: x = _season_totals(v["stat"]); x["left"] = bool(v["left"])
        else:                                                       # 기록 없이 이탈 보관분만 있는 시즌: 이탈 시 저장한 시즌 합계 사용
            ls = (v["left"] or {}).get("extra") or {}
            m = ls.get("tm") if ls.get("tm") is not None else ls.get("sw", ls.get("war_merit") or 0)
            c = ls.get("tc") if ls.get("tc") is not None else ls.get("sc", ls.get("contribution") or 0)
            x = {"m": m, "c": c, "s": ls.get("ss", ls.get("siege_count") or 0), "approx": True, "left": True}
        x["season"] = season; out.setdefault(cid, []).append(x)
    for c in out: out[c].sort(key=lambda x: x["season"])
    return out


# ---------- 유저검색 ----------
def search(req, gid, q, limit=15):
    """CID(숫자) 또는 닉네임 일부로 이 서버와 관련된 사람을 찾아 시즌별 소속·닉네임 변경·경고·블랙리스트를 모아 돌려준다.
    (이 서버의 닉네임 이력·시즌 소속에 있는 사람 + 공유 블랙리스트에 오른 CID만 대상 — 다른 서버의 기록은 보이지 않는다)"""
    q = clean_nick(q)
    if len(q) < 2: return []
    cids = []
    def add(c):
        if c not in cids: cids.append(c)
    if q.isdigit() and len(q) >= 4:
        for r in req("GET", f"sam_person_season?guild_id=eq.{gid}&cid=like.{_Q(q + '*')}&select=cid&limit={limit}") or []: add(r["cid"])
        for r in req("GET", f"sam_person_nick?guild_id=eq.{gid}&cid=like.{_Q(q + '*')}&select=cid&limit={limit}") or []: add(r["cid"])
        for r in req("GET", f"sam_blacklist?cid=eq.{_Q(q)}&or=(shared.eq.true,guild_id.eq.{gid})&select=cid&limit=1") or []: add(r["cid"])
    else:
        pat = _Q('*' + re.sub(r'[*%_]', '', q) + '*')
        for r in req("GET", f"sam_person_nick?guild_id=eq.{gid}&nick=ilike.{pat}&select=cid&order=last_seen.desc&limit=200") or []: add(r["cid"])
        for r in req("GET", f"sam_blacklist?nick=ilike.{pat}&or=(shared.eq.true,guild_id.eq.{gid})&select=cid&limit=50") or []: add(r["cid"])   # 이 서버 기록 없이 블랙리스트에만 있는 사람도 닉네임으로 찾는다
    cids = cids[:limit]
    if not cids: return []
    pers = {r["cid"]: r for r in _fetch_in(req, "sam_person", "cid", cids, "*")}
    nicks, seas, warns, bls = {}, {}, {}, {}
    for r in _fetch_in(req, "sam_person_nick", "cid", cids, "cid,nick,first_seen,last_seen", f"&guild_id=eq.{gid}&order=first_seen"): nicks.setdefault(r["cid"], []).append(r)
    for r in _fetch_in(req, "sam_person_season", "cid", cids, "cid,season,nick,side,job,source", f"&guild_id=eq.{gid}&order=season"): seas.setdefault(r["cid"], []).append(r)
    for r in _fetch_in(req, "sam_warn", "cid", cids, "cid,id,kind,reason,by_name,at", f"&guild_id=eq.{gid}&cleared=eq.false&order=at.desc"): warns.setdefault(r["cid"], []).append(r)
    for r in _fetch_in(req, "sam_blacklist", "cid", cids, "*", f"&or=(shared.eq.true,guild_id.eq.{gid})"): bls.setdefault(r["cid"], []).append(r)
    real = [c for c in cids if not str(c).startswith("N:")]
    tms = {}                                                   # 사람마다 가장 최근 총 무훈(누적) — 검색 결과 수와 관계없이 모두 보여 준다
    for r in _fetch_in(req, "sam_emp_stat", "cid", real, "cid,snap_date,total_merit", f"&guild_id=eq.{gid}&total_merit=not.is.null&order=snap_date.desc"):
        if r["cid"] not in tms: tms[r["cid"]] = {"v": r["total_merit"], "at": r.get("snap_date")}
    hist = season_history(req, gid, real)
    nts = notes_for(req, gid, cids)
    alt, left, gil = {}, {}, set()                             # 부계정 표시 + 이 서버 동맹 탈퇴 기록(이탈자 표 sam_emp_left)
    try:
        try: lrows = _fetch_in(req, "sam_emp_left", "cid", real, "cid,name,job,left_date,last_stat,extra,leave_type,to_season,to_alliance", f"&guild_id=eq.{gid}")
        except Exception: lrows = _fetch_in(req, "sam_emp_left", "cid", real, "cid,name,job,left_date,last_stat,extra", f"&guild_id=eq.{gid}")   # 이탈 종류 칸이 아직 없는 DB
        for r in lrows: left[r["cid"]] = left_info(r)
        for r in _fetch_in(req, "sam_emp", "cid", real, "cid,extra", f"&guild_id=eq.{gid}"):
            if (r.get("extra") or {}).get("gil"): gil.add(r["cid"])
        now = {r["alt_cid"]: r["main_cid"] for r in _fetch_in(req, "sam_emp_alt", "alt_cid", real, "alt_cid,main_cid", f"&guild_id=eq.{gid}")}
        mn = {r["cid"]: r.get("name") or "" for r in _fetch_in(req, "sam_emp", "cid", sorted(set(now.values())), "cid,name", f"&guild_id=eq.{gid}")} if now else {}
        for r in lrows:
            if was_alt(r.get("extra")): alt[r["cid"]] = {"main": was_alt(r.get("extra")), "now": False}
        for a, m in now.items(): alt[a] = {"main": mn.get(m) or m, "now": True}
    except Exception: alt, left = {}, {}
    out = []
    for cid in cids:
        p = pers.get(cid) or {"cid": cid}
        sl = sorted(seas.get(cid, []), key=lambda r: r["season"]); last = sl[-1] if sl else None
        bl_rows = sorted(bls.get(cid, []), key=lambda r: 0 if r.get("guild_id") == gid else 1); bl = bl_rows[0] if bl_rows else None
        bl_nick = next((r["nick"] for r in bl_rows if r.get("nick")), "")   # 이 서버 기록이 없으면 블랙리스트에 저장된 닉네임을 쓴다(이 서버 등록분 우선)
        stat = None
        if len(cids) <= 5 and not str(cid).startswith("N:"):
            stat = (req("GET", f"sam_emp_stat?guild_id=eq.{gid}&cid=eq.{_Q(cid)}&select=snap_date,title,prosperity,war_merit,contribution,siege_count,total_merit,total_contribution&order=snap_date.desc&limit=1") or [None])[0]
        out.append({"cid": cid, "nick": p.get("nick") or (last or {}).get("nick") or bl_nick, "nick_from_bl": not (p.get("nick") or (last or {}).get("nick")) and bool(bl_nick), "side": (last or {}).get("side") or "", "pending": str(cid).startswith("N:"), "first": p.get("first_seen"), "last": p.get("last_seen"),
                    "nicks": [{"nick": n["nick"], "first": n.get("first_seen"), "last": n.get("last_seen")} for n in nicks.get(cid, [])],
                    "seasons": sl, "warns": warns.get(cid, []), "bl": ({"nick": bl_nick, "main_nick": bl.get("main_nick") or "", "reason": bl.get("reason") or "", "shared": bool(bl.get("shared")), "mine": bl.get("guild_id") == gid, "merit": bl.get("merit")} if bl else None), "stat": stat, "tm": tms.get(cid), "hist": hist.get(cid, []), "note": (nts.get(cid) or {}).get("note", ""), "fa": (nts.get(cid) or {}).get("frm", ""), "note_by": (nts.get(cid) or {}).get("by", ""), "alt": alt.get(cid), "left": left.get(cid), "gil": cid in gil})
    mm = memos_for(req, gid, cids)
    for o in out: o["memos"] = mm.get(o["cid"], [])
    return out


# ---------- 시즌 롤업 ----------
def rollup(req, gid, cache=0):
    """시즌별 아군·적·중립 수와 직전 시즌 대비 변화(합류·이탈·아군↔적 전환, 닉네임 변경)를 계산한다. 이탈=직전 시즌 아군 중 이번 시즌 명단에 아예 없는 사람."""
    rows = req("GET", f"sam_person_season?guild_id=eq.{gid}&select=season,cid,nick,side&order=season,cid&limit=100000", cache=cache) or []
    by = {}
    for r in rows: by.setdefault(r["season"], {})[r["cid"]] = r
    out, prev = [], None
    for s in sorted(by):
        cur = by[s]; cnt = {"ally": 0, "enemy": 0, "neutral": 0}
        for v in cur.values(): cnt[v["side"] if v["side"] in cnt else "neutral"] += 1
        item = {"season": s, "ally": cnt["ally"], "enemy": cnt["enemy"], "neutral": cnt["neutral"], "total": len(cur)}
        if prev is not None:
            p = by[prev]
            item["joined"] = sum(1 for c, v in cur.items() if v["side"] == "ally" and (c not in p or p[c]["side"] != "ally"))
            item["left"] = sum(1 for c, v in p.items() if v["side"] == "ally" and c not in cur)
            item["to_enemy"] = [{"cid": c, "nick": v.get("nick") or ""} for c, v in cur.items() if v["side"] == "enemy" and c in p and p[c]["side"] == "ally"]
            item["to_neutral"] = [{"cid": c, "nick": v.get("nick") or ""} for c, v in cur.items() if v["side"] == "neutral" and c in p and p[c]["side"] == "ally"]
            item["to_ally"] = [{"cid": c, "nick": v.get("nick") or ""} for c, v in cur.items() if v["side"] == "ally" and c in p and p[c]["side"] in ("enemy", "neutral")]
            item["renamed"] = sum(1 for c, v in cur.items() if c in p and (v.get("nick") or "") and (p[c].get("nick") or "") and v["nick"] != p[c]["nick"])
        out.append(item); prev = s
    return out


# ---------- 맹 구성: 흡수한 동맹(출신 맹) ----------
# 동맹은 하나 그대로이고, 흡수한 맹에서 온 사람에게 '출신 맹'(sam_person_note.from_alliance, 명단의 '중간합류 동맹' 칸)을 붙인다.
# 흡수 기록(맹 이름·흡수한 날·그때 명단 CID)은 bot.py가 서버 저장소(store 'absorb')에 둔다.
ABSORB_MAX = 300


def absorb_name(s):
    """흡수한 맹 이름(출신 맹 표시): 공백 정리, 1~30자."""
    s = re.sub(r"\s+", " ", str(s or "")).strip()[:30]
    if not s: raise ValueError("흡수한 맹 이름을 입력해 주세요.")
    return s


def absorb_date(s):
    """흡수한 날 YYYY-MM-DD (비우면 오늘, KST)."""
    s = str(s or "").strip()
    if not s: return today_kst()
    try: return datetime.date.fromisoformat(s[:10]).isoformat()
    except ValueError: raise ValueError("흡수한 날은 YYYY-MM-DD로 입력해 주세요.")


def absorb_plan(entries, roster, frm, bl, name):
    """흡수한 맹 명단을 지금 명단과 견준다.
    entries [(CID, 닉네임, 직업)], roster {CID: 닉네임}(지금 우리 명단), frm {CID: 출신 맹}, bl 블랙리스트 CID 집합, name 흡수한 맹 이름.
    → {"tag": 명단에 있고 출신이 비었음, "same": 이미 이 맹 출신, "other": 다른 출신이 붙어 있음, "add": 아직 명단에 없음, "bl": 블랙리스트}
       항목 {c, n, j, (o: 지금 출신, r: 명단 닉네임)}"""
    res = {"tag": [], "same": [], "other": [], "add": [], "bl": []}
    seen = set()
    for c, n, j in entries:
        c = str(c).strip()
        if c in seen: continue
        seen.add(c)
        x = {"c": c, "n": n, "j": j or ""}
        if c in bl: res["bl"].append(x); continue
        if c not in roster: res["add"].append(x); continue
        if roster.get(c) and roster[c] != n: x["r"] = roster[c]
        cur = (frm.get(c) or "").strip()
        if cur == name: res["same"].append(x)
        elif cur: res["other"].append(dict(x, o=cur))
        else: res["tag"].append(x)
    return res


def frm_set_many(req, gid, cids, frm, by):
    """여러 사람의 출신 맹을 한 번에 바꾼다(비고는 그대로 둔다). frm이 ''면 출신을 지우고, 비고도 없으면 줄을 지운다. → 바꾼 수"""
    cids = sorted({str(c).strip() for c in cids if str(c).strip()})
    if not cids: return 0
    frm = re.sub(r"\s+", " ", str(frm or "")).strip()[:30]
    try: cur = {r["cid"]: r for r in _fetch_in(req, "sam_person_note", "cid", cids, "cid,note,from_alliance", f"&guild_id=eq.{gid}")}
    except RuntimeError as e:
        if "from_alliance" in str(e): raise ValueError("출신 맹 저장용 칸이 아직 없습니다. 저장소의 migrations/008_sam_person_from_alliance.sql을 Supabase SQL Editor에서 실행해 주세요.")
        if "sam_person_note" in str(e) or "PGRST205" in str(e) or "42P01" in str(e): raise ValueError("비고 저장용 표(sam_person_note)가 아직 없습니다. 저장소의 migrations/005_sam_person_note.sql을 Supabase SQL Editor에서 실행해 주세요.")
        raise
    now = datetime.datetime.utcnow().isoformat() + "Z"
    rows, drop = [], []
    for c in cids:
        note = (cur.get(c) or {}).get("note") or ""
        if not frm and not note:
            if c in cur: drop.append(c)
            continue
        if c in cur and (cur[c].get("from_alliance") or "") == frm: continue      # 이미 같은 출신
        rows.append({"guild_id": gid, "cid": c, "note": note, "from_alliance": frm, "by_name": str(by or "")[:30], "updated_at": now})
    for part in _chunks(rows, 200):
        req("POST", "sam_person_note?on_conflict=guild_id,cid", part, prefer="resolution=merge-duplicates,return=minimal")
    for part in _chunks(drop, 100):
        req("DELETE", f"sam_person_note?guild_id=eq.{gid}&cid=in.{_Q(_IN(part))}", prefer="return=minimal")
    return len(rows) + len(drop)


def absorb_summary(items, roster, frm, left):
    """흡수 기록마다 지금 상황. items [{name, date, cids, ...}], roster 지금 명단 CID 집합, frm {CID: 출신}, left 이탈자 표 CID 집합.
    → [{name, date, n0(흡수 때 인원), kept(그중 지금 명단에 있음), left(그중 이탈자 표에 있음), now(지금 이 출신 표시가 붙은 동맹원 수)}]"""
    now_by = {}
    for c in roster:
        f = (frm.get(c) or "").strip()
        if f: now_by[f] = now_by.get(f, 0) + 1
    out = []
    for it in items:
        cs = set(it.get("cids") or [])
        out.append({"name": it["name"], "date": it.get("date") or "", "by": it.get("by") or "", "n0": len(cs), "kept": len(cs & roster), "left": len(cs & left), "now": now_by.get(it["name"], 0)})
    return out


def absorb_merge(items, name, date, cids, by):
    """흡수 기록 목록에 한 건을 더한다. 같은 이름이 있으면 CID를 합치고 흡수한 날은 이른 쪽을 쓴다. → 새 목록"""
    items = [dict(x) for x in (items or [])]
    for x in items:
        if x.get("name") == name:
            x["cids"] = sorted(set(x.get("cids") or []) | set(cids))
            if date and (not x.get("date") or date < x["date"]): x["date"] = date
            return items
    items.append({"name": name, "date": date, "cids": sorted(set(cids)), "by": str(by or "")[:30], "at": datetime.datetime.utcnow().isoformat() + "Z"})
    return items
