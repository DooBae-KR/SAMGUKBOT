"""/랭킹 계산·그림. 디스코드·DB를 모르는 순수 함수만 둔다(bot.py가 데이터를 모아 넣어 준다).

종합 점수 = 덱 점수 40% + 무훈 점수 60%
  · 덱 점수(0~100)  = 시즌에서 가장 강한(숫자가 가장 낮은) 티어를 100으로 본 환산값. 0.7 × 가장 강한 덱 + 0.3 × 장수·전법이 겹치지 않는 5부대 평균(모자라면 0)
  · 무훈 점수(0~100) = 최근 7일 무훈 증가분. 0.7 × 순위(백분위) + 0.3 × 로그 점수
"""
import io, math, re
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).parent
FONT = HERE / "fonts" / "NotoSansKR-Bold-subset.otf"
W_DECK, W_MERIT = 0.4, 0.6

# 숫자 티어가 없는 시즌3 분류 → 환산 티어(운영자가 정함)
TIER_TEXT = (("돌파 단계 선발덱", 0.3), ("고성급 고승품 선발덱", 0.3), ("sp 제갈량 계열", 0.5), ("상성 대응 변칙덱", 0.8),
             ("첫번째 연의 덱", 0.8), ("두번째 연의 덱", 0.8), ("세번째 연의 덱", 0.8))


def tier_value(label):
    """티어 표기 → 숫자. 'T1.2'=1.2, 'T1+'=1.1, 'T1-'=0.9, 'T0.8-'=0.75, 문구형 분류는 TIER_TEXT. 모르면 None."""
    s = str(label or "").strip()
    m = re.match(r"T\s*(\d+(?:\.\d+)?)\s*([+-]?)", s)
    if m:
        v = float(m.group(1)); step = 0.1 if v == int(v) else 0.05
        return round(v + (step if m.group(2) == "+" else -step if m.group(2) == "-" else 0), 2)
    for k, v in TIER_TEXT:
        if s.startswith(k): return v
    return None


TIER_CAP = 2.0                                                      # 이 티어(T2) 이상이면 강도 0 — 티어는 숫자가 낮을수록 강하다(T0이 최상위)
UNITS = 5                                                           # 장수·전법이 겹치지 않는 덱을 최대 5부대까지 센다


def deck_score(values, best):
    """values: 장수·전법이 겹치지 않는 덱들의 티어 숫자(낮을수록 강함, 최대 5), best: 그 시즌에서 가장 낮은(=가장 강한) 티어 숫자 → 0~100.
    강도 = (T2 − 티어) / (T2 − 시즌 최고 티어). 0.7 × 가장 강한 덱 + 0.3 × 5부대 평균(모자라는 부대는 0)"""
    if not values or best is None or best >= TIER_CAP: return 0.0
    st = lambda t: max(0.0, min(1.0, (TIER_CAP - t) / (TIER_CAP - best)))
    v = sorted((st(t) for t in values), reverse=True)[:UNITS]; v += [0.0] * (UNITS - len(v))
    return round(100 * (0.7 * v[0] + 0.3 * sum(v) / UNITS), 1)


def merit_scores(gains):
    """{cid: 7일 무훈 증가분} → {cid: (점수, 백분위, 로그점수)}. 순위 70% + 로그 30%."""
    vals = {c: max(0.0, float(g)) for c, g in gains.items() if g is not None}
    n = len(vals)
    if not n: return {}
    xs = sorted(vals.values()); lg = [math.log1p(x) for x in xs]; lo, hi = lg[0], lg[-1]
    out = {}
    import bisect
    for c, g in vals.items():
        below = bisect.bisect_left(xs, g); eq = bisect.bisect_right(xs, g) - below
        pct = 100 * (below + eq / 2) / n
        lgs = 50.0 if hi - lo < 1e-9 else 100 * (math.log1p(g) - lo) / (hi - lo)
        out[c] = (round(0.7 * pct + 0.3 * lgs, 1), round(pct, 1), round(lgs, 1))
    return out


def composite(deck, merit):
    return round(W_DECK * deck + W_MERIT * merit, 1)


def rank_of(scores, cid):
    """{cid: 점수}에서 cid의 (순위, 전체 수, 상위 %). 동점은 같은 순위."""
    if cid not in scores: return None
    s = scores[cid]; r = 1 + sum(1 for v in scores.values() if v > s); n = len(scores)
    return r, n, max(1, math.ceil(100 * r / n))


def heat_quantiles(all_days):
    """하루 무훈 증가분(0 초과)들의 25/50/75% 지점 — 인사 페이지 히트맵과 같은 5단계 기준"""
    v = sorted(x for x in all_days if x and x > 0)
    if not v: return [0, 0, 0]
    return [v[min(len(v) - 1, int(len(v) * p))] for p in (.25, .5, .75)]


def heat_level(m, q):
    return 0 if m <= 0 else 1 if m < q[0] else 2 if m < q[1] else 3 if m < q[2] else 4


HEAT = [(220, 228, 222), (198, 228, 184), (151, 196, 89), (99, 153, 34), (59, 109, 17)]     # 0~4단계(연한 → 진한 초록)
_F = {}


def _font(sz):
    if sz not in _F: _F[sz] = ImageFont.truetype(str(FONT), sz)
    return _F[sz]


def render_heatmap(cells, legend=True):
    """cells: [(라벨 'MM-DD', 단계 0~4 또는 None(자료 없음))] → PNG bytes"""
    cw, gap, pad = 52, 8, 16
    w = pad * 2 + len(cells) * cw + (len(cells) - 1) * gap; h = 28 + cw + 24 + (30 if legend else 0)
    im = Image.new("RGB", (w, h), (43, 45, 49)); d = ImageDraw.Draw(im)
    d.text((pad, 6), "최근 7일 활동", font=_font(15), fill=(181, 186, 193))
    for i, (lab, lv) in enumerate(cells):
        x = pad + i * (cw + gap); y = 28
        if lv is None:
            for k in range(0, cw, 6): d.line([(x + k, y), (x + min(k + 3, cw - 1), y)], fill=(110, 115, 122)); d.line([(x + k, y + cw - 1), (x + min(k + 3, cw - 1), y + cw - 1)], fill=(110, 115, 122))
            for k in range(0, cw, 6): d.line([(x, y + k), (x, y + min(k + 3, cw - 1))], fill=(110, 115, 122)); d.line([(x + cw - 1, y + k), (x + cw - 1, y + min(k + 3, cw - 1))], fill=(110, 115, 122))
        else:
            d.rounded_rectangle([x, y, x + cw - 1, y + cw - 1], radius=6, fill=HEAT[lv])
        tw = d.textlength(lab, font=_font(13)); d.text((x + (cw - tw) / 2, y + cw + 4), lab, font=_font(13), fill=(181, 186, 193))
    if legend:
        y = h - 24; x = pad; d.text((x, y), "적음", font=_font(12), fill=(148, 155, 164)); x += 32
        for c in HEAT: d.rectangle([x, y + 2, x + 13, y + 15], fill=c); x += 18
        d.text((x + 2, y), "많음", font=_font(12), fill=(148, 155, 164)); x += 44
        d.rectangle([x, y + 2, x + 13, y + 15], outline=(110, 115, 122)); d.text((x + 20, y), "자료 없음", font=_font(12), fill=(148, 155, 164))
    b = io.BytesIO(); im.save(b, "PNG"); return b.getvalue()
