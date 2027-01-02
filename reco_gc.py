"""새 /추천 화면(개척 가이드 모양). 데이터는 예전 화면(reco_web)과 같은 reco_page_data 결과를 쓴다.

- 뼈대·CSS는 개척 가이드(guide_w1/gaecheok/index.html, /w1/css/style.css)를 그대로 쓰고, 장(章) 7개에 추천 내용을 넣는다.
- 01장 내 추천 편성은 숨은 계산기(iframe /reco?ui=eng = 예전 화면의 계산 코드 + reco_gc/eng.js)가 계산한 결과를
  reco_gc/gc-app.js가 그린다. 시뮬레이션도 같은 계산기를 쓴다.
- 03장 등록은 /api/reco op own·tr(예전 화면과 같은 저장)을 부른다.
- 편성기·공유마켓·게시판·지략가·연무·상성 차트는 예전 화면(?ui=old)으로 연다.
"""
import html, json, re
from pathlib import Path
from urllib.parse import urlencode

import reco_img

HERE = Path(__file__).parent
ASSET_DIR = HERE / "reco_gc"
ASSETS = {"gc-extra.css", "gc-anim.css", "gc-tools.js", "gc-anim.js", "gc-reg.js", "gc-app.js", "eng.js", "main.js", "stone.png"}
_SK = []



def season_label(k):
    """시즌3은 W1, 시즌5는 W2로 부른다(두배님 12-31)."""
    return {"3": "W1", "5": "W2"}.get(str(k), f"시즌{k}")


_AR = re.compile(r"[\d.]+\s*%?\s*(?:→|->)\s*(?=[\d.])")


def _ar(t):
    """전법 설명은 → 뒤 수치만 보여 준다(두배님 12-31)."""
    return _AR.sub("", str(t or ""))

def asset_ver():
    try: return str(int(max((ASSET_DIR / f).stat().st_mtime for f in ASSETS)))
    except OSError: return "0"


def _skeleton():
    """개척 가이드 페이지에서 머리·아이콘 정의·바탕 장식·꼬리를 떼어 온다(처음 한 번)."""
    if not _SK:
        g = (HERE / "guide_w1" / "gaecheok" / "index.html").read_text("utf-8")
        head = g[:g.find("<body")]
        i = g.find("<body"); j = g.find("</svg>", g.find("</defs>", i)) + 6
        defs = g[g.find(">", i) + 1:j]
        chrome = g[g.find('<div class="bgscene"'):g.find("<main>")]
        tail = g[g.find("</main>"):]
        _SK.append((head, defs, chrome, tail))
    return _SK[0]


e = lambda s: html.escape(str(s if s is not None else ""), quote=True)
nk = lambda s: re.sub(r"[\s·\-*]", "", s or "")
NAT_O = {"촉": 0, "위": 1, "오": 2, "군": 3}
TO = ["지휘", "액티브", "패시브", "추격", "병종", "기타"]
GO = {"전설": 0, "영웅": 1, "희귀": 2}
TOOL_TABS = [("t0", "편성기", "시뮬레이션", "build", "5부대를 직접 짜고, 티어덱으로 채우거나 내 상황 맞춤 자동 편성을 써요. 모의전으로 승률을 바로 확인해요.", ["장수·전법 칸을 눌러 고르기", "티어덱 불러오기 · 자동 편성", "티어덱 상대 모의 승률"]),
             ("t05", "공유마켓", "동맹", "market", "덱을 짜기 어려우면 보유 장수·전법을 올려 의뢰하고, 동맹원이 짜 준 5부대를 채택해요.", ["의뢰 올리기 · 답변 달기", "👍 · 채택"]),
             ("t1", "자유게시판", "동맹", "board", "동맹원끼리 덱 이야기와 질문을 나눠요.", ["글쓰기 · 댓글"]),
             ("t1", "지략가", "동맹", "strat", "채택과 추천을 많이 받은 동맹원 순위예요.", ["🥇🥈🥉 순위"]),
             ("t2", "연무", "기록", "ym", "연무 상대와 결과를 기록하고 돌아봐요.", ["연무 기록 보기"]),
             ("t05", "상성 차트 · 상성표", "상성", "chart", "티어덱끼리 어느 쪽이 유리한지 차트와 표로 봐요.", ["상성 차트", "덱별 강한 상대 · 약한 상대"]),
             ("t2", "개척 가이드", "가이드", "devg", "시즌 개척 순서와 토지 수비군 정보를 봐요.", ["개척 가이드 열기"])]


# 페이지 사용 안내(bot_server의 pageguide/, /pg/ 주소). 글은 pageguide/guides.json 의 "reco".
PG_TAGS = '<link rel="stylesheet" href="/pg/pageguide.css"><script src="/pg/guides.js"></script><script src="/pg/pageguide.js" data-page="reco" defer></script>'


ENGINE_WIP = "엔진 추천(덱 전수 분석)은 지금 작업 중이에요. 준비되면 다시 열어 드릴게요."
_PG_ANY = re.compile(r'<link rel="stylesheet" href="/pg/pageguide\.css[^"]*">\s*|<script src="/pg/guides\.js[^"]*"></script>\s*|<script src="/pg/pageguide\.js[^"]*"[^>]*></script>\s*')


def who_name(D):
    """화면에 쓸 이름. 명부에 이름이 없으면 봇이 '내'를 넘겨 주는데, 그때는 이름을 쓰지 않는다('내 님'이 되지 않게)."""
    w = str((D or {}).get("who") or "").strip()
    return "" if w in ("", "내") else w


def season_view(data):
    """고른 시즌까지(그 시즌 포함, 순서 S1 → S2 → W1 → W2 → W3) 나온 장수·전법만 화면에 보이게 한다(두배님 1-2).
    등록·도감·시뮬레이션·보유 수 모두 이 목록을 쓴다. 저장된 보유 목록은 건드리지 않는다."""
    cur = data.get("season") or 1
    ok = lambda x: (x.get("season") or 1) <= cur
    hs = [h for h in data["all"]["h"] if ok(h)]; ss = [s for s in data["all"].get("s") or [] if ok(s)]
    hn = {h["n"] for h in hs}; sn = {nk(s["n"]) for s in ss}
    own = dict(data.get("own") or {})
    own["h"] = [x for x in own.get("h") or [] if x in hn]
    own["s"] = [x for x in own.get("s") or [] if nk(x) in sn]
    own["tr"] = {k: v for k, v in (own.get("tr") or {}).items() if k in hn}
    return {**data, "all": {**data["all"], "h": hs, "s": ss}, "own": own}


class _Page:
    def __init__(self, D):
        self.D = D
        self.HA = {h["n"]: h for h in D["all"]["h"]}
        self.SA = {s["n"]: s for s in D["all"]["s"]}
        self.SAK = {nk(k): v for k, v in self.SA.items()}
        self.OWN_H = set(D["own"]["h"]); self.OWN_S = {nk(x) for x in D["own"]["s"]}

    # ---------- 그림 주소 ----------
    def pic(self, kind, n, w, h):
        n = (n or "").strip()
        if kind == "SKI" and n not in self.SA: n = (self.SAK.get(nk(n)) or {}).get("n", n)
        try: return reco_img.url(kind, n, w, h)
        except Exception: return ""

    # ---------- 카드 조각 ----------
    def hero_attrs(self, n, h=None):
        a = self.HA.get(n) or {}; h = h or {}
        tm = " · ".join(x for x in [a.get("nation") or h.get("nation"), a.get("pos") or h.get("pos"), a.get("troop") or h.get("troop")] if x)
        sk = a.get("sk") or h.get("sk")
        ts = f'고유 전법 · {sk} ({" · ".join(x for x in [a.get("sktype") or h.get("sktype"), ("발동률 " + a["rate"]) if a.get("rate") else ""] if x)})' if sk else ""
        return f'tabindex="0" data-tt="{e(n)}"' + (f' data-tm="{e(tm)}"' if tm else "") + (f' data-ts="{e(ts)}"' if ts else "") + f' data-td="{e(_ar(a.get("sdesc")) or "설명 자료가 없는 장수입니다.")}"'

    def tac(self, t, extra=""):
        n = t["n"] if isinstance(t, dict) else t; s = self.SA.get(n) or self.SAK.get(nk(n)) or {}
        tm = " · ".join(x for x in [s.get("grade"), s.get("type") or (t.get("type") if isinstance(t, dict) else ""), s.get("trait") or (t.get("trait") if isinstance(t, dict) else ""), ("발동률 " + s["rate"]) if s.get("rate") else ""] if x)
        td = (_ar(s.get("desc") or s.get("sdesc")) or "설명 자료가 없는 전법입니다.") + extra
        src = self.pic("SKI", s.get("n") or n, 104, 160)
        im = f'<img loading="lazy" src="{e(src)}" width="104" height="160" alt="{e(n)}">' if src else f'<div class="ph"><b>{e(n)}</b></div>'
        return f'<div class="slot"><div class="tac" tabindex="0" data-tt="{e(n)}"' + (f' data-tm="{e(tm)}"' if tm else "") + f' data-td="{e(td)}">{im}<span>{e(n)}</span></div></div>'

    def mem(self, n, tacs, dl, h=None):
        src = self.pic("HERO", n, 120, 188)
        im = f'<img loading="lazy" src="{e(src)}" width="120" height="188" alt="{e(n)}">' if src else f'<div class="ph"><b>{e(n)}</b></div>'
        tl = " · ".join((t["n"] if isinstance(t, dict) else t) for t in tacs) or "전법 부족"
        pos = "전법"
        if not tacs:
            a = self.HA.get(n) or {}; pos = " · ".join(x for x in [a.get("nation"), a.get("pos"), a.get("troop")] if x) or "-"; tl = ("고유 " + a["sk"]) if a.get("sk") else "-"
        dls = "".join(f"<dt>{e(k)}</dt><dd>{e(v)}</dd>" for k, v in dl if v)
        slots = "".join(self.tac(t, (" 대체: " + " / ".join(t.get("alt"))) if isinstance(t, dict) and t.get("alt") else "") for t in tacs)
        return (f'<div class="mem s3m"><div class="por"><div class="pimg" {self.hero_attrs(n, h)}>{im}</div><div><div class="nm">{e(n)}</div><div class="pos">{e(pos)}</div><div class="tl">{e(tl)}</div></div></div>'
                f'<div class="slots">{slots}</div>' + (f'<dl class="dh-t">{dls}</dl>' if dls else "") + '</div>')

    @staticmethod
    def combo(cid, no, name, alias, form, mems, descs):
        d = "".join(f'<div class="desc cp"><b class="lab">{e(l)}</b>{t}</div>' for l, t in descs if t)
        return f'<div class="combo s3c" id="{cid}"><div class="combo-h"><span class="n">{no:02d}</span><h3>{e(name)} <small class="alias">{e(alias)}</small></h3><span class="form">{e(form)}</span></div><div class="trio">{"".join(mems)}</div>{d}</div>'

    @staticmethod
    def sec(i, icon, title, sub, chips, body, sub_attr=""):
        return (f'<section class="sec" id="s{i}" data-chips="{e(chips)}">\n <div class="battlement"></div>\n <div class="sec-head">\n  <svg class="ico"><use href="#{icon}"/></svg>\n'
                f'  <div class="no">CHAPTER {i:02d}</div>\n  <h2>{e(title)}</h2>\n  <div class="orn"><span></span></div>\n  <p{sub_attr}>{e(sub)}</p>\n </div>\n{body}\n</section>\n')

    def hinfo(self, n):
        a = self.HA.get(n) or {}
        return " · ".join(x for x in [a.get("nation"), a.get("pos"), a.get("troop")] if x), a

    # ---------- 장 ----------
    def ch_mine(self, opt_url=""):
        D = self.D; nh, ns = len(D["own"]["h"]), len(D["own"]["s"])
        base = f"{season_label(D.get('season'))} · 보유 장수 {nh}명 · 보유 전법 {ns}개 기준"
        go = bool(opt_url)
        # 엔진 추천(덱 전수 분석)은 작업 중: 누르면 알림만 띄우고 분석·결제 페이지(/opt)로는 보내지 않는다(두배님 1-2)
        top = (f'<div class="panel" id="rk"><div class="note"><b>내 덱 추천</b> · 아래 PvP 추천은 티어덱을 내 보유 장수·전법으로 채운 결과예요. '
               '<b>엔진 추천(덱 전수 분석)</b>은 지금 작업 중이에요.</div>'
               f'<p style="margin:10px 0 0"><button type="button" class="cc-go" style="border:0;cursor:pointer;font:inherit;font-weight:700" onclick="alert({e(json.dumps(ENGINE_WIP, ensure_ascii=False))})">엔진 추천 (작업 중)</button></p></div>') if go else ""
        b = (top + '<div class="panel"><div class="note" id="rp"><b>PvP 추천</b> · 티어덱 순서대로 내 보유로 채워요. 장수 3명이 다 찬 덱이 먼저 나오고, 없는 장수는 비슷한 보유 장수로 채워요. 장수가 겹치지 않게 최대 5부대.</div><div data-gc="pvp"></div></div><div data-gc="pvp-cards"></div>'
             '<div class="panel"><div class="note" id="rd"><b>개척 추천</b> · 보유 장수와 전법에 맞춘 개척용 부대.</div><div data-gc="dev"></div></div><div data-gc="dev-cards"></div>')
        return self.sec(1, "e-ram", "내 추천 편성", base + " · 계산 중", ("엔진 추천:rk|" if go else "") + "PvP 추천:rp|개척 추천:rd", b, f' data-gc="sub1" data-base="{e(base)}"')

    def ch_tier(self, old_url=""):
        """02 티어덱: 요약 카드 3개 · 장수 이름 찾기 · 정렬 · 덱마다 한 줄(장수 사진·추천 전법·티어·내 상황), 누르면 부대 카드가 펼쳐진다."""
        D = self.D; decks = D["rank"]["decks"]; groups = []; rows = []
        put = lambda n: (old_url + ("&" if "?" in old_url else "?") + urlencode({"from": "gc", "tab": "build", "put": n})) if old_url else ""      # 편성기는 새 화면 모양(from=gc)으로 연다
        pics = lambda d, w, h: "".join((f'<img loading="lazy" src="{e(self.pic("HERO", c["n"], w, h))}" alt="{e(c["n"])}" title="{e(c["n"])}" data-oh="{e(c["n"])}">' if self.pic("HERO", c["n"], w, h) else f'<span class="ph" title="{e(c["n"])}" data-oh="{e(c["n"])}">{e(c["n"][:2])}</span>') for c in d.get("cards") or [])
        for k, d in enumerate(decks):
            first = not groups or groups[-1][0] != d.get("tier")
            if first: groups.append((d.get("tier"), f"rk{k + 1}"))
            mems = []; I = d.get("info") or {}
            for i, c in enumerate(d.get("cards") or []):
                g = lambda key: " / ".join(x for x in ((I.get(key) or [])[i] if i < len(I.get(key) or []) else []) if x)
                mems.append(self.mem(c["n"], c.get("tac") or [], [("병종", g("병종")), ("스탯", g("스탯")), ("병법", g("병법")), ("장비", g("장비 속성"))], c))
            card = self.combo(f"rkc{k + 1}", k + 1, d["name"], d.get("tier") or "", d.get("form", ""), mems,
                              [("부족한 것 메우기", f'<span data-ds="{e(d["name"])}" data-dk="miss">확인 중…</span>'), ("비고", e(d.get("note", "")))])
            ti = lambda src, n: ('<img loading="lazy" src="' + e(src) + '" alt="" data-oh="' + e(n) + '">') if src else ""
            tn = lambda t: t["n"] if isinstance(t, dict) else t
            tacs = "".join(f'<div class="rkx-tc">{ti(self.pic("HERO", c["n"], 60, 94), c["n"])}<span>{" · ".join(f"<span data-os={chr(34)}{e(tn(t))}{chr(34)}>{e(tn(t))}</span>" for t in (c.get("tac") or [])[:2]) or "추천 전법 정보 없음"}</span></div>' for c in d.get("cards") or [])
            heroes = " · ".join(c["n"] for c in d.get("cards") or []) or " · ".join(d.get("heroes") or [])
            pu = put(d["name"])
            rows.append(f'<details class="rkx" id="rk{k + 1}" data-i="{k}" data-q="{e(nk(d["name"] + heroes + " ".join(d.get("heroes") or [])))}"><summary class="rkx-row">'
                        f'<span class="rkx-no">{k + 1}</span><div class="rkx-deck"><div class="rkx-pics">{pics(d, 120, 188)}</div><div class="rkx-nm"><b>{e(heroes)}</b><span>{e(d["name"])}{(" · " + e(d.get("form"))) if d.get("form") else ""}</span>'
                        + (f'<a class="rkx-put" href="{e(pu)}" onclick="event.stopPropagation()">편성기에 담기 (전법까지) ›</a>' if pu else "")
                        + f'</div></div><div class="rkx-tacs">{tacs}</div><span class="rkx-t">{e(d.get("tier") or "")}</span><span class="rkx-ds" data-ds="{e(d["name"])}">확인 중…</span></summary>{card}</details>')
        short = lambda t: re.sub(r"\s*\(.*\)", "", t or "")
        top = ""
        if decks:
            d0 = decks[0]
            top = (f'<div class="rkx-top"><div class="rkx-hl"><small>추천 1위</small><b>{e(" · ".join(c["n"] for c in d0.get("cards") or []))}</b><div class="rkx-pics big">{pics(d0, 120, 188)}</div><em>{e(d0.get("tier") or "")}</em></div>'
                   f'<div class="rkx-hl" data-rkx="near"><small>내 보유로 바로 가능</small><b>확인 중…</b></div>'
                   f'<div class="rkx-hl"><small>내 보유로 가능한 덱</small><div class="rkx-big"><span data-rkx="cnt">–</span><small> / {len(decks)}</small></div>'
                   # 보유(도감)가 비어 있을 때만 '보유 등록' 단추, 있으면 내 보유로 가까운 덱 추천(gc-app.js rkxSum이 채움, 두배님 1-2)
                   f'<div data-rkx="reco"{"" if self.OWN_H else " hidden"}><p>내 보유로 추천하는 덱</p><ol class="rkx-rl"><li>확인 중…</li></ol></div>'
                   f'<div data-rkx="reg"{" hidden" if self.OWN_H else ""}><p>아직 등록한 보유 장수가 없어요. 장수·전법을 등록하면 덱마다 바로 가능한지, 무엇이 부족한지 알려 드려요.</p><a class="rkx-put" href="#s3" onclick="if(window.GCNAV){{event.preventDefault();event.stopPropagation();GCNAV.open(2)}}">보유 등록 ›</a></div></div></div>')
        tools = ('<div class="rkx-tools"><input type="search" class="rkx-q" placeholder="장수 이름으로 덱 찾기 (여러 명은 띄어 쓰기)" aria-label="덱 찾기" oninput="window.RKX&&RKX.find(this.value)">'
                 '<button type="button" class="rkx-sb on" data-s="tier" onclick="window.RKX&&RKX.sort(\'tier\')">추천 순</button><button type="button" class="rkx-sb" data-s="own" onclick="window.RKX&&RKX.sort(\'own\')">내 상황 순</button></div>')
        b = (f'<div class="panel" id="rkt"><div class="note">덱을 누르면 장수별 전법·병종·병법과 <b>부족한 것</b>이 펼쳐져요. <b>편성기에 담기</b>를 누르면 빈 부대에 이 덱을 내 보유 기준으로 채워 편성기로 넘어가요.</div>'
             f'{top}{tools}<div class="rkx-hd"><span>#</span><span>덱</span><span>추천 전법</span><span>티어</span><span>내 상황</span></div><div class="rkx-list">{"".join(rows)}</div><p class="rkx-none" hidden>찾는 장수가 들어간 덱이 없어요.</p></div>')
        return self.sec(2, "e-tower", "티어덱", f"{season_label(D.get('season'))} 티어덱 {len(decks)}개 · 추천 순 · 내 보유 기준 부족한 것", "표:rkt|" + "|".join(f"{short(t)}:{i}" for t, i in groups), b)

    def ch_reg(self, byn, ss):
        D = self.D
        def rg_hero(h):
            n = h["n"]; tm, a = self.hinfo(n); src = self.pic("HERO", n, 120, 188)
            im = f'<img loading="lazy" src="{e(src)}" width="120" height="188" alt="">' if src else f'<span class="ph"><b>{e(n)}</b></span>'
            k = " ".join(x for x in [n, a.get("nation"), a.get("pos"), a.get("troop"), a.get("sk")] if x).replace(" ", "")
            on = n in self.OWN_H
            st = "".join(f'<button type="button" class="rg-sg" aria-label="돌 {i}단계" onclick="GCR.st(this,{i})"></button>' for i in range(1, 6))
            return (f'<div class="rg-h{" on" if on else ""}" data-rh="{e(n)}" data-k="{e(k)}"><button type="button" class="rg-b" aria-pressed="{"true" if on else "false"}" onclick="GCR.t(this)">{im}'
                    f'<span class="rg-n">{e(n)}</span><span class="rg-m">{e(" · ".join(x for x in [a.get("nation"), a.get("troop")] if x))}</span></button>'
                    f'<div class="rg-st" title="돌 단계 (눌러서 바꾸기)">{st}</div></div>')
        def rg_tac(s):
            n = s["n"]; src = self.pic("SKI", n, 104, 160); on = nk(n) in self.OWN_S
            im = f'<img loading="lazy" src="{e(src)}" width="104" height="160" alt="">' if src else f'<span class="ph"><b>{e(n)}</b></span>'
            k = " ".join(x for x in [n, s.get("type"), s.get("trait"), s.get("grade"), s.get("desc")] if x).replace(" ", "")
            return (f'<button type="button" class="rg-s{" on" if on else ""}" data-rs="{e(n)}" data-k="{e(k)}" aria-pressed="{"true" if on else "false"}" onclick="GCR.t(this)">{im}'
                    f'<span class="rg-n">{e(n)}</span><span class="rg-m">{e(" · ".join(x for x in [s.get("grade"), s.get("trait")] if x))}</span></button>')
        nats = sorted(byn, key=lambda x: NAT_O.get(x, 9))
        hs = "".join(f'<div class="gj-w rg-g" id="rg-{e(nat)}">{e(nat)} <small>{len(byn[nat])}명</small></div><div class="rg-grid">' + "".join(rg_hero(h) for h in sorted(byn[nat], key=lambda x: x["n"])) + '</div>' for nat in nats)
        sg = {}
        for s in ss: sg.setdefault(s.get("type") or "기타", []).append(s)
        sts = "".join(f'<div class="gj-w rg-g">{e(t)} <small>{len(v)}개</small></div><div class="rg-grid rg-grid-s">' + "".join(rg_tac(x) for x in v) + '</div>' for t, v in sg.items())
        nown_s = sum(1 for x in D["all"]["s"] if nk(x["n"]) in self.OWN_S)
        top = ('<div class="panel" id="rg"><div class="note">장수나 전법을 누르면 <b>보유</b>로 등록되고, 한 번 더 누르면 빠져요. 보유 장수 아래 <b>붉은 돌</b>을 눌러 돌 단계(0~5)를 정해요. 누를 때마다 봇에 저장돼요.</div>'
               '<p class="rg-redo" hidden style="margin:10px 0 0"><button type="button" class="cc-go" style="border:0;cursor:pointer;font:inherit;font-weight:700" onclick="GCR.redo()">바뀐 보유로 내 추천 다시 짜기</button></p>'
               '<p class="rg-msg cp-hint" hidden role="status"></p>'
               '<div class="rg-bar"><input type="search" placeholder="이름·병종·키워드 (예: 위협, 치유, 기병)" aria-label="등록 목록 검색" oninput="GCR.q(this)">'
               '<span class="rg-f"><button type="button" class="on" data-f="all" onclick="GCR.f(this)">전체</button><button type="button" data-f="own" onclick="GCR.f(this)">보유</button><button type="button" data-f="no" onclick="GCR.f(this)">미보유</button></span></div>'
               f'<p class="rg-cnt">보유 장수 <b data-own-n="h">{len(self.OWN_H)}</b>명 · 보유 전법 <b data-own-n="s">{nown_s}</b>개</p></div>')
        b = ('<div class="greg">' + top
             + f'<div class="combo s3c" id="rg-h"><div class="combo-h"><span class="n">{len(D["all"]["h"])}</span><h3>장수 등록 <small class="alias">나라별 · 가나다순</small></h3><span class="form">누르면 보유</span></div>{hs}</div>'
             + f'<div class="combo s3c" id="rg-s"><div class="combo-h"><span class="n">{len(D["all"]["s"])}</span><h3>전법 등록 <small class="alias">종류별 · 등급순</small></h3><span class="form">누르면 보유</span></div>{sts}</div></div>')
        return self.sec(3, "e-ladder", "장수 · 전법 등록", f"장수 {len(D['all']['h'])}명 · 전법 {len(D['all']['s'])}개 · 누르면 보유 등록 · 돌 단계 정하기", "등록 방법:rg|장수:rg-h|전법:rg-s", b)

    def ch_equip(self):
        GR = {"필수": "S", "권장": "A", "상황별": "B", "하위": "C"}
        def eqt(rows, cid, cap):
            return (f'<div class="panel" id="{cid}"><div class="scroll"><table class="t gtab"><tr><th>등급</th><th>{cap}</th><th>효과</th><th>메모</th></tr>'
                    + "".join(f'<tr><td class="lv">{GR.get(r[1], r[1])}</td><td><b>{e(r[0])}</b><br>{e(r[1])}</td><td class="cp">{e(r[2])}</td><td>{e(r[3] if len(r) > 3 else "")}</td></tr>' for r in rows) + '</table></div></div>')
        E = self.D.get("equip") or {"traits": [], "effects": []}
        b = (f'<div class="panel"><div class="note">장비 특기 {len(E.get("traits") or [])}종 · 이펙트 {len(E.get("effects") or [])}종. 추천 부대 카드의 <b>특기 · 이펙트</b>는 장수 역할과 쓰는 전법 종류로 고른 추천이에요. 평가는 중국 서버 기준이라 한국 서버와 다를 수 있어요. (출처: cheonha-deck.xyz)</div></div>'
             + eqt(E.get("traits") or [], "eq-t", "특기") + eqt(E.get("effects") or [], "eq-e", "이펙트"))
        return self.sec(4, "e-wall", "장비 추천", "장비 특기 · 이펙트 · 필수부터 하위까지", "특기:eq-t|이펙트:eq-e", b)

    def ch_dex(self, byn, ss):
        D = self.D; dex_h = ""
        for nat in sorted(byn, key=lambda x: NAT_O.get(x, 9)):
            ms = []
            for h in sorted(byn[nat], key=lambda x: x["n"]):
                n = h["n"]; tm, a = self.hinfo(n)
                m = self.mem(n, [], [("고유", f'{a.get("sk", "")} ({a.get("sktype", "")}{", " + a["rate"] if a.get("rate") else ""})' if a.get("sk") else ""), ("병종", a.get("troop") or ""), ("시즌", season_label(a.get("season")) if a.get("season") else "")])
                kb = " ".join(x for x in [n, a.get("nation"), a.get("pos"), a.get("troop"), a.get("sk")] if x).replace(" ", "")
                k = kb + ("보유" if n in self.OWN_H else "")
                m = m.replace('<div class="mem s3m">', f'<div class="mem s3m" data-hn="{e(n)}" data-kb="{e(kb)}" data-k="{e(k)}">', 1)
                m = m.replace(f'<div class="nm">{e(n)}</div>', f'<div class="nm">{e(n)}<span class="chk"{"" if n in self.OWN_H else " hidden"}>보유</span></div>', 1)
                ms.append(m)
            dex_h += f'<div class="combo s3c" id="dx-{e(nat)}"><div class="combo-h"><span class="n">{len(ms)}</span><h3>{e(nat)} <small class="alias">장수 {len(ms)}명</small></h3><span class="form">장수 도감</span></div><div class="trio">{"".join(ms)}</div></div>'
        rows = []
        for s in ss:
            n = s["n"]; src = self.pic("SKI", n, 40, 62)
            im = f'<img loading="lazy" src="{e(src)}" width="40" height="62" alt="" style="float:left;margin:0 8px 0 0;border-radius:3px">' if src else ""
            kb = " ".join(x for x in [n, s.get("type"), s.get("trait"), s.get("grade")] if x).replace(" ", "")
            k = kb + ("보유" if nk(n) in self.OWN_S else "")
            rows.append(f'<tr data-sn="{e(n)}" data-kb="{e(kb)}" data-k="{e(k)}"><td class="lv">{e(s.get("type") or "-")}</td><td>{im}<b>{e(n)}</b><span class="chk"{"" if nk(n) in self.OWN_S else " hidden"}>보유</span><br>'
                        f'{e(" · ".join(x for x in [s.get("grade"), s.get("trait"), ("발동률 " + s["rate"]) if s.get("rate") else ""] if x))}</td><td class="cp">{e(_ar(s.get("desc") or s.get("sdesc")))}</td></tr>')
        dex_s = f'<div class="panel" id="dx-s"><div class="scroll"><table class="t gtab"><tr><th>종류</th><th>전법</th><th>효과</th></tr>{"".join(rows)}</table></div></div>'
        nh, ns = len(D["all"]["h"]), len(D["all"]["s"])
        srch = (f'<div class="panel"><div class="note">장수 {nh}명 · 전법 {ns}개. 이름, 국가, 병종, 종류로 찾을 수 있고 <b>보유</b>라고 치면 가진 것만 나와요. 보유 표시는 03장 등록과 함께 바뀌어요. 초상에 손가락을 대거나 마우스를 올리면 고유 전법 설명이 나와요.</div>'
                '<p style="margin:10px 0 0"><input type="search" placeholder="예: 제갈량, 기병, 액티브, 보유" aria-label="도감 검색" oninput="GCD.q(this)" style="font:inherit;width:100%;max-width:420px;padding:8px 12px;border:1px solid #cfd3da;border-radius:4px;background:#fff"> <span class="gcd-n cp-hint"></span></p></div>')
        b = '<div class="gcdex">' + srch + '<div class="gj-w" id="dx-h">장수 도감</div>' + dex_h + '<div class="gj-w">전법 도감</div>' + dex_s + '</div>'
        chips = "|".join(f"{n}:dx-{n}" for n in sorted(byn, key=lambda x: NAT_O.get(x, 9)))
        return self.sec(5, "e-wheel", "도감", f"장수 {nh}명 · 전법 {ns}개 · 보유 표시 · 이름이나 병종으로 찾기", chips + "|전법 도감:dx-s", b)

    def ch_sim(self, opt_url=""):
        decks = self.D["rank"]["decks"]
        optT = lambda first: '<optgroup label="티어덱">' + "".join(f'<option value="t:{e(d["name"])}"{" selected" if first and k == 0 else ""}>{e(d.get("tier"))} · {e(d["name"])}</option>' for k, d in enumerate(decks)) + '</optgroup>'
        sel = lambda side, opts: f'<select class="gcs-sel" data-side="{side}" aria-label="{"왼쪽" if side == "L" else "오른쪽"} 덱" onchange="GCS.pick(this)" style="font:inherit;width:100%;max-width:100%;padding:6px 8px;margin:4px 0 8px">{opts}</select>'
        optL = optT(True)
        b = ('<div class="panel" id="sm"><div class="note">왼쪽은 <b>내 추천이나 티어덱</b>, 오른쪽은 <b>티어덱</b>을 골라 붙여 봐요. 전법 칸을 바꿔 비교할 수 있고, 장수마다 <b>병종·병종 특화·병법·특기·이펙트</b>를 고를 수 있어요. '
             '처음 값은 티어덱 정보와 추천 장비에서 가져와요. 병법은 <b>그 장수에 매핑된 금병법</b>(병법 시트)과 <b>공통 병법</b>만 고를 수 있고, 티어덱 원문 중 둘 다 아닌 이름은 빼고 시작해요. 내 추천은 01장 계산이 끝나면 목록에 들어와요. 한 번 누르면 100번 싸운 결과가 나와요.</div>'
             '<div class="note" style="margin-top:8px">계산은 덱 전수 분석과 같은 시뮬레이터예요. 진형과 장수마다 돌 단계·스탯 배분도 고를 수 있어요. 병종 정통·특화는 시즌2에서만 계산해요. 아직 계산에 없는 것: 특기 중 간계·설한·묘책·의지·신궁·침착, 효과 자료가 없는 병법(설정 칸에 <i>설명만</i>으로 표시), 탈것 특기.</div></div>'
             '<div class="gcsim">'
             f'<div class="gver"><div class="gv"><span class="gv-t">왼쪽 · 내 편</span>{sel("L", optL)}<div class="gcs-deck" data-side="L"></div></div>'
             f'<div class="gv sp"><span class="gv-t">오른쪽 · 상대</span>{sel("R", optT(True))}<div class="gcs-deck" data-side="R"></div></div></div>'
             +
             '<div class="panel" id="sm-run"><div class="gx-match"></div><p style="margin:0;display:flex;flex-wrap:wrap;gap:10px;align-items:center"><label>스탯 보정 + <input class="gcs-up" type="number" min="0" max="200" value="0" style="font:inherit;width:70px;padding:4px 6px"> %</label>'
             '<button type="button" class="cc-go" style="border:0;cursor:pointer;font:inherit;font-weight:700" onclick="GCS.run(this)">⚔ 시뮬레이션 실행 (100회)</button></p><div class="gcs-res" id="sm-res"></div></div></div>')
        return self.sec(6, "e-treb", "시뮬레이션", "내 덱과 티어덱을 붙여 100번 싸워 보기 · 병종·병법·특기·이펙트까지 고르기 · 첫 전투 재생", "덱 고르기:sm|실행·결과:sm-run", b)

    def ch_tools(self, old_url):
        cards = "".join(
            f'<div class="gjob {c}"><div class="gj-h"><b>{e(n)}</b><span>{e(tg)}</span></div><p class="cp">{e(p)}</p><div class="gj-w">할 수 있는 것</div><ol>{"".join(f"<li class=cp>{e(x)}</li>" for x in L)}</ol>'
            f'<p style="margin:10px 0 0"><a class="cc-go" href="{e(old_url + ("&" if "?" in old_url else "?") + urlencode({"from": "gc", "tab": tab}))}" data-old-tab="{e(tab)}" onclick="try{{sessionStorage.setItem(\'rtab\',this.dataset.oldTab)}}catch(e){{}}">열기</a></p></div>'
            for c, n, tg, tab, p, L in TOOL_TABS)
        don = self.D.get("don") or {}
        dhtml = ""
        if don.get("link") or don.get("img"):
            img = f'<img alt="후원 QR" src="data:image/{e(don.get("ext") or "png")};base64,{e(don["img"])}" style="max-width:200px;width:60%;border-radius:10px;display:block;margin:8px 0">' if don.get("img") else ""
            link = f'<a class="cc-go" href="{e(don["link"])}" target="_blank" rel="noopener">후원하러 가기</a>' if str(don.get("link") or "").startswith("https://") else ""
            dhtml = f'<div class="panel" id="tl-d"><div class="note">☕ {e(don.get("text") or "봇 제작자의 커피타임을 만들어주시면 더욱 좋은 기능으로 찾아뵙겠습니다!")}</div>{img}{link}</div>'
        b = (f'<div class="panel" id="tl-a"><div class="note">도감과 시뮬레이션은 앞 장에서 바로 쓸 수 있어요. 편성기처럼 손으로 고치는 나머지 도구는 <b>열기</b>를 누르면 이 페이지와 같은 모양의 도구 화면으로 열리고, 위쪽 <b>← 추천 페이지</b>로 돌아올 수 있어요. '
             f'예전 화면 전체는 <a href="{e(old_url)}">여기</a>에서 볼 수 있어요.</div><div class="gjobs">{cards}</div></div>{dhtml}')
        return self.sec(7, "e-wall", "도구 모음", "편성기 · 공유마켓 · 자유게시판 · 지략가 · 상성 · 연무 · 개척 가이드", "도구 7가지:tl-a" + ("|후원:tl-d" if dhtml else ""), b)

    # ---------- 계산기·화면 스크립트에 넘길 자료 ----------
    def gcdata(self, ss):
        D = self.D; grp = {}; cur = D.get("season") or 1
        use = [s for s in ss if (s.get("season") or 1) <= cur]           # 시뮬레이션 전법 칸은 이 시즌에 쓸 수 있는 전법만(시즌1 화면에 W2 전법이 나오지 않게)
        for s in use: grp.setdefault(s.get("type") or "기타", []).append(s["n"])
        himg = {}; hinf = {}
        for h in D["all"]["h"]:
            n = h["n"]; tm, a = self.hinfo(n); himg[n] = self.pic("HERO", n, 120, 188)
            hinf[n] = {"tm": tm, "sk": a.get("sk") or "", "skx": " · ".join(x for x in [a.get("sktype"), ("발동률 " + a["rate"]) if a.get("rate") else ""] if x), "td": _ar(a.get("sdesc"))}
        tinf = {}
        for s in D["all"]["s"]:
            tinf[s["n"]] = {"tm": " · ".join(x for x in [s.get("grade"), s.get("type"), s.get("trait"), ("발동률 " + s["rate"]) if s.get("rate") else ""] if x),
                            "td": _ar(s.get("desc") or s.get("sdesc")), "img": self.pic("SKI", s["n"], 104, 160)}
        return {"api": {"t": D.get("t"), "acct": D.get("acct") or "", "season": D.get("season")},
                "own": {"h": sorted(self.OWN_H), "s": [x["n"] for x in D["all"]["s"] if nk(x["n"]) in self.OWN_S], "tr": D["own"].get("tr") or {}},
                "pvp": [], "dev": [], "tacs": [[t, grp[t]] for t in grp], "tacIdx": {s["n"]: 1 for s in use},
                "himg": {k: v for k, v in himg.items() if v}, "hinfo": hinf, "tinfo": tinf}


def render(data, err=None, seasons=(1, 2, 3), q=None):
    """새 화면 HTML. q = 지금 주소의 검색어(dict: t, s, acct). 예전 화면·계산기 주소를 만든다."""
    q = {k: v for k, v in (q or {}).items() if v}
    url = lambda **kw: "/reco?" + urlencode({**q, **kw})
    old_url, eng_url = url(ui="old"), url(ui="eng")
    opt_url = "/opt?" + urlencode({k: v for k, v in q.items() if k in ("t", "acct")}) if q.get("t") else ""
    if err or not isinstance(data, dict) or not (data.get("all") or {}).get("h"):
        return ('<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>덱 검색기</title></head>'
                f'<body style="font-family:sans-serif;padding:24px;line-height:1.7"><h2>덱 검색기</h2><p>{e(err or "추천 자료를 불러오지 못했습니다.")}</p><p><a href="{e(old_url)}">예전 화면으로 보기</a></p></body></html>')
    data = season_view(data)
    P = _Page(data); D = data; v = asset_ver()
    head, defs, chrome, tail = _skeleton()
    byn = {}
    for h in D["all"]["h"]: byn.setdefault(h.get("nation") or "기타", []).append(h)
    ss = sorted(D["all"]["s"], key=lambda s: (TO.index(s.get("type")) if s.get("type") in TO else 9, GO.get(s.get("grade"), 5), s["n"]))
    secs = P.ch_mine(opt_url) + P.ch_tier(old_url) + P.ch_reg(byn, ss) + P.ch_equip() + P.ch_dex(byn, ss) + P.ch_sim(opt_url) + P.ch_tools(old_url)
    names = ["내 추천 편성", "티어덱", "장수·전법 등록", "장비 추천", "도감", "시뮬레이션", "도구 모음"]
    brief = '<div class="brief">' + "".join(f'<a href="#s{k + 1}"><i>{k + 1:02d}</i><b>{n}</b></a>' for k, n in enumerate(names)) + "</div>"
    # 머리
    hd = re.sub(r"<title>.*?</title>", f"<title>{' · '.join(x for x in ['덱 검색기', e(who_name(D)), e(season_label(D.get('season')))] if x)}</title>", head, flags=re.S)
    hd = re.sub(r'<meta name="claude:search"[^>]*>\s*', "", hd)
    # 개척 가이드가 style.css 뒤에 캐시 무효화 ?v= 를 붙여도(1-2) 경로를 바꾸고 추천 전용 CSS를 잇는다
    hd = re.sub(r'href="(?:\.\./|/w1/)css/style\.css(\?[^"]*)?"', lambda m: f'href="/w1/css/style.css{m.group(1) or ""}"', hd)
    hd = re.sub(r'(<link\b[^>]*href="/w1/css/style\.css[^"]*"[^>]*>)', lambda m: m.group(1) + f'\n<link rel="stylesheet" href="/reco-gc/gc-extra.css?v={v}">\n<link rel="stylesheet" href="/reco-gc/gc-anim.css?v={v}">', hd, count=1)
    # 바탕 장식·머리 막대
    ch = chrome.replace('src="../img/', 'src="/w1/img/').replace("url(../img/", "url(/w1/img/")
    who = who_name(D)
    meta = " · ".join(x for x in [(e(who) + " 님") if who else "", e(D["ally"]) if isinstance(D.get("ally"), str) and D.get("ally") else "", e(season_label(D.get("season")))] if x)
    ch = re.sub(r"<b>[^<]*</b><small>[^<]*</small>", f"<b>덱 검색기</b><small>{meta}</small>", ch, count=1)
    sopt = "".join(f'<option value="{e(url(s=str(s)))}"{" selected" if s == D.get("season") else ""}>{season_label(s)} 추천</option>' for s in seasons)
    acc = ""
    if D.get("accts"):
        mn = D.get("mainName") or ""
        acc = "".join([f'<option value="{e(url(acct=""))}">{e(mn + " (본계)" if mn and mn != "본계" else "본계")}</option>'] + [f'<option value="{e(url(acct=a["cid"]))}"{" selected" if a["cid"] == D.get("acct") else ""}>{e(a["name"])} (부계)</option>' for a in D["accts"]])
    ch = re.sub(r'<select id="seasonSel".*?</select>', f'<select id="seasonSel" aria-label="시즌 선택">{sopt}</select>'
                + (f'<select class="acctSel" aria-label="계정 선택" onchange="location.href=this.value">{acc}</select>' if acc else ""), ch, count=1, flags=re.S)
    ch = ch.replace('<span class="sr">페이지 선택</span>', '<span class="sr">시즌 선택</span>')
    # 꼬리
    tl = re.sub(r"<footer>.*?</footer>", f'<footer>\n <div>덱 검색기 · {e(season_label(D.get("season")))} · <a href="{e(old_url)}">예전 화면으로 보기</a></div>\n</footer>', tail, flags=re.S)
    tl = tl.replace('src="../js/vendor/', 'src="/w1/js/vendor/').replace('src="../js/main.js"', 'src="/reco-gc/main.js?v=' + v + '"')
    gd = json.dumps(P.gcdata(ss), ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    tl = tl.replace(f'<script src="/reco-gc/main.js?v={v}"></script>',
                    f'<script>window.GCDATA={gd};</script>\n<script src="/reco-gc/main.js?v={v}"></script>\n<script src="/reco-gc/gc-anim.js?v={v}"></script>\n'
                    f'<script src="/reco-gc/gc-tools.js?v={v}"></script>\n<script src="/reco-gc/gc-reg.js?v={v}"></script>\n<script src="/reco-gc/gc-app.js?v={v}"></script>', 1)
    tl = tl.replace("</main>", f'</main>\n<iframe id="gceng" src="{e(eng_url)}" title="시뮬레이션 계산기" hidden tabindex="-1" aria-hidden="true" style="display:none"></iframe>', 1)
    tl = _PG_ANY.sub("", tl)
    tl = tl.replace("</body>", PG_TAGS + "\n</body>", 1)
    return hd + '<body class="nojs">' + defs + "\n" + ch + "<main> " + brief + "\n" + secs + tl


def engine_html(classic_html, ver=None):
    """예전 화면 HTML에 계산기 내보내기(eng.js)를 붙인다. 화면은 그리지 않는다(첫 draw() 호출 제거)."""
    v = ver or asset_ver()
    h = classic_html
    k = h.rfind("draw();")
    if k > 0 and h.find("</script>", k) == h.rfind("</script>"): h = h[:k] + h[k + len("draw();"):]
    return h.replace("</body>", f'<script src="/reco-gc/eng.js?v={v}"></script></body>', 1)
