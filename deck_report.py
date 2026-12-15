"""deck_optimizer.py 결과(JSON)를 과제·발표용 보고서(HTML → PDF)로 만든다.

  python deck_optimizer.py --season all --out seasons     # 시뮬레이션 (결과: seasons.json, seasons.md)
  python deck_report.py seasons.json --pdf 보고서.pdf      # 보고서 (보고서.html + 보고서.pdf)

PDF는 설치된 브라우저의 '헤드리스 인쇄'로 만든다(추가 설치 없음).
  - WSL: 윈도우의 Microsoft Edge(또는 Chrome)를 찾아서 씀
  - 리눅스: chromium / google-chrome
  - 브라우저가 없고 weasyprint가 설치돼 있으면 그걸로
  - 모두 없으면 HTML만 만들고, 브라우저에서 열어 Ctrl+P → 'PDF로 저장' 하라고 안내한다.
표준 라이브러리만 쓴다.
"""
from __future__ import annotations

import argparse
import html
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

E = html.escape
pct = lambda x: f"{x * 100:.1f}%"

CSS = """
@page { size: A4; margin: 16mm 14mm; }
* { box-sizing: border-box; }
body { font-family: "Malgun Gothic", "맑은 고딕", "Noto Sans KR", "Noto Sans CJK KR", "Apple SD Gothic Neo", "NanumGothic", sans-serif;
       color: #1d2a2a; font-size: 10.5pt; line-height: 1.55; margin: 0; }
h1 { font-size: 20pt; margin: 0 0 4px; }
h2 { font-size: 14pt; margin: 22px 0 8px; padding-bottom: 4px; border-bottom: 2px solid #2f7d6b; }
h3 { font-size: 11.5pt; margin: 14px 0 6px; }
.sub { color: #5a6b69; margin: 0 0 14px; }
table { border-collapse: collapse; width: 100%; margin: 6px 0 10px; font-size: 9.5pt; }
th, td { border: 1px solid #c9d6d3; padding: 4px 6px; text-align: left; vertical-align: top; }
th { background: #eaf2f0; }
td.num, th.num { text-align: right; white-space: nowrap; }
.unit { break-inside: avoid; margin-bottom: 10px; }
.season { break-before: page; }
.note { background: #f5f8f7; border-left: 4px solid #2f7d6b; padding: 6px 10px; margin: 8px 0; }
.warn { background: #fff6e6; border-left: 4px solid #d08a00; padding: 6px 10px; margin: 8px 0; }
.small { font-size: 8.8pt; color: #5a6b69; }
ol, ul { margin: 4px 0 8px 18px; padding: 0; }
svg text { font-family: inherit; }
.heat td { text-align: center; font-size: 8.5pt; padding: 3px 2px; }
"""


def bar_chart(groups, series, title, height=190, width=640):
    """groups: [라벨…], series: [(이름, 색, [값 0~1 …])] → 묶음 막대 SVG."""
    left, bottom, top = 40, 34, 34
    ph = height - bottom - top; pw = width - left - 10
    gw = pw / max(1, len(groups)); bw = min(38, (gw - 14) / max(1, len(series)))
    out = [f'<svg width="{width}" height="{height}" viewBox="0 0 {width} {height}" xmlns="http://www.w3.org/2000/svg">',
           f'<text x="{left}" y="14" font-size="11" font-weight="bold">{E(title)}</text>']
    for t in range(0, 101, 25):
        y = top + ph * (1 - t / 100)
        out.append(f'<line x1="{left}" x2="{left + pw}" y1="{y:.1f}" y2="{y:.1f}" stroke="#dfe7e5"/>'
                   f'<text x="{left - 4}" y="{y + 3:.1f}" font-size="8" text-anchor="end" fill="#5a6b69">{t}%</text>')
    for gi, g in enumerate(groups):
        x0 = left + gi * gw + (gw - bw * len(series)) / 2
        for si, (_, color, vals) in enumerate(series):
            v = vals[gi]
            if v is None: continue
            h = ph * v; x = x0 + si * bw; y = top + ph - h
            out.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{bw - 3:.1f}" height="{h:.1f}" fill="{color}"/>'
                       f'<text x="{x + (bw - 3) / 2:.1f}" y="{y - 2:.1f}" font-size="7.5" text-anchor="middle">{v * 100:.0f}</text>')
        out.append(f'<text x="{left + gi * gw + gw / 2:.1f}" y="{top + ph + 13:.1f}" font-size="8.5" text-anchor="middle">{E(g)}</text>')
    lx = left
    for name, color, _ in series:
        out.append(f'<rect x="{lx}" y="{height - 12}" width="9" height="9" fill="{color}"/>'
                   f'<text x="{lx + 12}" y="{height - 4}" font-size="8.5">{E(name)}</text>')
        lx += 14 + 9 * len(name) + 20
    out.append("</svg>")
    return "".join(out)


def heat(v):
    """승률 → 배경색(낮음 주황, 높음 초록)."""
    v = max(0.0, min(1.0, v))
    r, g, b = (int(232 + (79 - 232) * v), int(116 + (179 - 116) * v), int(95 + (140 - 95) * v))
    return f"background: rgba({r},{g},{b},0.35)"


def avg(us): return sum(u["rate"] for u in us) / len(us) if us else 0.0


def season_block(d):
    s = d["season"]; o = d["owned"]; opp = d["opponents"]; units = d["units"]
    base = (d.get("baseline") or {}).get("units") or []
    L = ['<section class="season">', f"<h2>시즌 {s} 분석 결과</h2>"]
    later = f" (시즌 {s + 1} 이후 장수 {o.get('later_heroes', 0)}명·전법 {o.get('later_tactics', 0)}개는 조건에 따라 제외)" \
        if o.get("later_heroes") or o.get("later_tactics") else ""
    L.append(f"<p>시즌 {s} 이하에 나온 장수 {o['heroes']}명·전법 {o['tactics']}개를 겨뤘습니다{E(later)}. "
             f"상대는 시즌 {s} 티어덱 상위 {len(opp)}개, 모의 전투는 모두 {d['battles']:,}회({d['seconds'] / 60:.0f}분)입니다.</p>")
    if o.get("not_used"): L.append(f'<p class="small">실전 미사용으로 제외: {E(", ".join(o["not_used"]))}</p>')
    if o.get("no_stats"):
        L.append(f'<div class="warn">능력치 데이터가 없어 겨루지 못한 장수 {len(o["no_stats"])}명: {E(", ".join(o["no_stats"]))}</div>')
    if len(opp) < d.get("opponents_wanted", len(opp)):
        L.append(f'<div class="warn">데이터가 갖춰진 상대 덱이 {len(opp)}개뿐이라(목표 {d["opponents_wanted"]}개) 이 시즌의 승률은 신뢰도가 낮습니다.</div>')
    L.append("<h3>상대 덱</h3><table><tr><th>상대</th><th>티어</th><th>진형</th><th>장수 (전법)</th></tr>")
    for x in opp:
        team = " / ".join(f"{t['n']}({', '.join(t['sk']) or '-'})" for t in x.get("team", []))
        L.append(f"<tr><td>{E(x['name'])}</td><td>{E(x.get('tier', ''))}</td><td>{E(x.get('form', '') or '-')}</td><td>{E(team)}</td></tr>")
    L.append("</table>")

    groups = [f"{i}부대" for i in range(1, len(units) + 1)]
    L.append(bar_chart(groups, [("전수 분석 전법·진형", "#2f7d6b", [u["rate"] for u in units]),
                                ("기존 규칙 전법·진형", "#b9c8c4", [u.get("rule_rate") for u in units])],
                       f"시즌 {s} 추천 부대별 모의 승률"))

    L.append("<h3>추천 5부대</h3>")
    for i, u in enumerate(units, 1):
        L.append(f'<div class="unit"><b>{i}부대 — {E(" · ".join(h["n"] for h in u["heroes"]))}</b> '
                 f'(진형 {E(u["form"] or "없음")}) · 모의 승률 <b>{pct(u["rate"])}</b> ({u["win"]}승 {u["loss"]}패 {u["draw"]}무)')
        if "rule_rate" in u:
            L.append(f'<br><span class="small">기존 규칙으로 고른 전법·진형이면 {pct(u["rule_rate"])}'
                     + (f' → 전수 비교로 {(u["rate"] - u["rule_rate"]) * 100:+.1f}%p' if u.get("changed") else ", 더 나은 조합을 찾지 못해 그대로 사용") + "</span>")
        rt = u.get("rule_tactics") or {}
        L.append("<table><tr><th>위치</th><th>장수</th><th>진영 · 병과 · 스킬</th><th>전법 1 · 2</th>"
                 + ("<th>기존 규칙 전법</th>" if u.get("changed") else "") + "</tr>")
        for k, h in enumerate(u["heroes"]):
            L.append(f"<tr><td>{'전열' if k == 0 else '후열'}</td><td>{E(h['n'])}</td><td>{E(h['nation'])} · {E(h['style'])} · {E(h['sktype'])}</td>"
                     f"<td>{E(' · '.join(h['tactics']) or '-')}</td>"
                     + (f"<td>{E(' · '.join(rt.get(h['n'], [])) or '-')}</td>" if u.get("changed") else "") + "</tr>")
        L.append("</table></div>")

    L.append("<h3>상대별 모의 승률</h3><table class='heat'><tr><th>부대</th>" + "".join(f"<th>{E(x['name'])}</th>" for x in opp) + "</tr>")
    for i, u in enumerate(units, 1):
        per = {p["name"]: p for p in u["per"]}
        cells = []
        for x in opp:
            p = per.get(x["name"]); r = p["win"] / p["runs"] if p and p["runs"] else 0
            cells.append(f'<td style="{heat(r)}">{r * 100:.0f}%</td>')
        L.append(f"<tr><td>{i}부대</td>{''.join(cells)}</tr>")
    L.append("</table>")

    if base:
        L.append(f"<h3>기존 /추천 방식과 비교</h3><p>같은 조건에서 기존 방식(티어덱으로 만든 후보 {d['baseline'].get('candidates', '?')}개 → 승률 순 5부대)은 "
                 f"평균 <b>{pct(avg(base))}</b>, 전수 분석은 평균 <b>{pct(avg(units))}</b>입니다.</p>")
        L.append("<table><tr><th>순위</th><th>기존 방식 부대</th><th>진형</th><th class='num'>모의 승률</th></tr>")
        for i, b in enumerate(base, 1):
            L.append(f"<tr><td>{i}</td><td>{E(' · '.join(h['n'] for h in b['heroes']))}</td><td>{E(b.get('form') or '-')}</td><td class='num'>{pct(b['rate'])}</td></tr>")
        L.append("</table>")
    rank = d.get("hero_rank") or []
    if rank:
        L.append("<h3>장수별 평균 모의 승률 (1단계 상위 10명)</h3><table><tr>" + "".join(f"<th>{E(r['n'])}</th>" for r in rank[:10]) + "</tr><tr>"
                 + "".join(f"<td class='num'>{pct(r['rate'])}</td>" for r in rank[:10]) + "</tr></table>")
    L.append("</section>")
    return "\n".join(L)


def render_html(data, title=None, author=None):
    ds = [d for d in (data["seasons"] if "seasons" in data else [data]) if not d.get("error")]
    skipped = [d for d in (data.get("seasons") or []) if d.get("error")]
    title = title or "삼국지 천하결전 보유 장수·전법 전수 분석 시뮬레이션"
    L = ["<!DOCTYPE html><html lang='ko'><head><meta charset='utf-8'>", f"<title>{E(title)}</title><style>{CSS}</style></head><body>",
         f"<h1>{E(title)}</h1>",
         f"<p class='sub'>{E(author + ' · ') if author else ''}작성 {time.strftime('%Y-%m-%d')} · 분석 대상 시즌 {', '.join(str(d['season']) for d in ds)}</p>",
         "<h2>1. 개요</h2>",
         "<p><b>목적</b>: 기존 추천(티어덱에서 만든 후보 약 60개만 비교)과 달리, 보유한 <b>모든 장수 조합</b>과 <b>모든 전법</b>을 모의 전투로 직접 겨뤄 "
         "서로 겹치지 않는 최상의 5부대를 찾고, 기존 방식보다 얼마나 나은지 측정합니다.</p>",
         "<p><b>방법</b></p><ol>",
         "<li><b>장수 비교</b>: 3인 조합을 전부 또는 표본으로 겨뤄 장수별 평균 승률을 냅니다.</li>",
         "<li><b>조합 비교</b>: 상위 18명으로 만드는 3인 조합(816개)을 전부 겨룹니다. 전법은 기존 추천 규칙으로 먼저 채웁니다.</li>",
         "<li><b>전법 최적화</b>: 상위 조합마다 전법 6칸(장수당 2개)을 하나씩, 남은 보유 전법 전부로 바꿔 보며 승률이 오르면 바꿉니다. 진형과 전열 장수도 같은 방식으로 정합니다.</li>",
         "<li><b>고르기</b>: 규칙 전법과 최적화 전법을 새 난수로 상대당 100회씩 다시 겨뤄 높은 쪽을 씁니다.</li>",
         "<li><b>5부대</b>: 가장 강한 부대를 확정하고, 쓴 장수·전법을 뺀 나머지로 반복합니다.</li></ol>",
         "<p><b>평가 조건</b>: 그 시즌 이하에 나온 장수·전법·진형만 사용, 상대는 그 시즌 티어덱 상위 덱, 병력 1만, 양쪽 장비·병법·열전(인연) 효과 없음, "
         "좌우 배치 절반씩, 무승부는 승리로 세지 않음. 보고서의 승률은 고르는 데 쓰지 않은 새 전투로 다시 잰 값입니다.</p>",
         "<h2>2. 시즌별 요약</h2>",
         "<table><tr><th>시즌</th><th class='num'>장수</th><th class='num'>전법</th><th class='num'>상대 덱</th><th class='num'>전수 분석 평균</th>"
         "<th class='num'>기존 /추천 평균</th><th>1위 부대</th></tr>"]
    for d in ds:
        b = (d.get("baseline") or {}).get("units") or []; top = d["units"][0] if d["units"] else None
        L.append(f"<tr><td>시즌 {d['season']}</td><td class='num'>{d['owned']['heroes']}</td><td class='num'>{d['owned']['tactics']}</td>"
                 f"<td class='num'>{len(d['opponents'])}</td><td class='num'><b>{pct(avg(d['units']))}</b></td><td class='num'>{pct(avg(b)) if b else '-'}</td>"
                 f"<td>{E(' · '.join(h['n'] for h in top['heroes'])) + ' ' + pct(top['rate']) if top else '-'}</td></tr>")
    L.append("</table>")
    for d in skipped: L.append(f"<p class='warn'>시즌 {d['season']}: 분석하지 못함 ({E(d['error'])})</p>")
    L.append(bar_chart([f"시즌 {d['season']}" for d in ds],
                       [("전수 분석 5부대 평균", "#2f7d6b", [avg(d["units"]) for d in ds]),
                        ("기존 /추천 5부대 평균", "#b9c8c4", [avg((d.get("baseline") or {}).get("units") or []) or None for d in ds])],
                       "시즌별 5부대 평균 모의 승률"))
    for d in ds: L.append(season_block(d))
    L += ["<section class='season'><h2>한계</h2><ul>",
          "<li>단계별 탐색이라 모든 조합×전법의 수학적 최적해는 아닙니다.</li>",
          "<li>모의 승률은 근사 전투 엔진의 값이며 실제 게임 승률을 보장하지 않습니다.</li>",
          "<li>장수별 금색 병법, 열전(인연) 세트 효과, 장비는 반영하지 않았습니다.</li>",
          "<li>능력치 데이터가 없는 장수는 겨루지 못했습니다(시즌 3 장수 등).</li></ul></section>",
          "</body></html>"]
    return "\n".join(L)


# ---------- PDF ----------
WIN_BROWSERS = [r"/mnt/c/Program Files (x86)/Microsoft/Edge/Application/msedge.exe",
                r"/mnt/c/Program Files/Microsoft/Edge/Application/msedge.exe",
                r"/mnt/c/Program Files/Google/Chrome/Application/chrome.exe",
                r"/mnt/c/Program Files (x86)/Google/Chrome/Application/chrome.exe"]
LINUX_BROWSERS = ["chromium", "chromium-browser", "google-chrome", "google-chrome-stable", "microsoft-edge", "msedge"]


def _print_args(browser, src, dst):
    return [browser, "--headless", "--disable-gpu", "--no-pdf-header-footer", "--print-to-pdf-no-header",
            f"--print-to-pdf={dst}", src]


def _win_temp():
    try:
        t = subprocess.run(["cmd.exe", "/c", "echo %TEMP%"], capture_output=True, text=True, timeout=20, cwd="/mnt/c").stdout.strip()
        return subprocess.run(["wslpath", "-u", t], capture_output=True, text=True, timeout=10).stdout.strip() or None
    except Exception:
        return None


def make_pdf(html_path: Path, pdf_path: Path):
    """설치된 브라우저로 HTML을 PDF로 인쇄. 성공하면 사용한 브라우저 경로, 못 하면 None."""
    for b in [shutil.which(x) for x in LINUX_BROWSERS]:
        if not b: continue
        subprocess.run(_print_args(b, html_path.resolve().as_uri(), str(pdf_path.resolve())), capture_output=True, timeout=180)
        if pdf_path.exists() and pdf_path.stat().st_size > 0: return b
    wb = next((b for b in WIN_BROWSERS if os.path.exists(b)), None)
    if wb:   # WSL → 윈도우 브라우저: 윈도우 임시 폴더에서 인쇄한 뒤 가져온다
        tmp = _win_temp()
        if tmp:
            work = Path(tmp) / f"deck_report_{os.getpid()}"; work.mkdir(parents=True, exist_ok=True)
            src, dst = work / "report.html", work / "report.pdf"
            shutil.copyfile(html_path, src)
            w = lambda p: subprocess.run(["wslpath", "-w", str(p)], capture_output=True, text=True).stdout.strip()
            subprocess.run(_print_args(wb, "file:///" + w(src).replace("\\", "/"), w(dst)), capture_output=True, timeout=180, cwd="/mnt/c")
            for _ in range(30):
                if dst.exists() and dst.stat().st_size > 0: break
                time.sleep(1)
            if dst.exists() and dst.stat().st_size > 0:
                shutil.copyfile(dst, pdf_path); shutil.rmtree(work, ignore_errors=True); return wb
            shutil.rmtree(work, ignore_errors=True)
    try:
        import weasyprint  # 브라우저가 없을 때, 설치돼 있으면 사용(선택)
        weasyprint.HTML(filename=str(html_path)).write_pdf(str(pdf_path))
        return "weasyprint"
    except Exception:
        return None


def main(argv=None):
    p = argparse.ArgumentParser(description="deck_optimizer.py 결과 JSON → 보고서 HTML/PDF")
    p.add_argument("result", help="deck_optimizer.py --out 으로 만든 .json")
    p.add_argument("--pdf", help="만들 PDF 경로 (예: 보고서.pdf). HTML은 같은 이름으로 함께 저장")
    p.add_argument("--html", help="HTML 경로만 따로 지정")
    p.add_argument("--title"); p.add_argument("--author", help="표지에 넣을 이름·학번 등")
    a = p.parse_args(argv)
    data = json.loads(Path(a.result).read_text("utf-8"))
    out_pdf = Path(a.pdf) if a.pdf else None
    out_html = Path(a.html) if a.html else (out_pdf.with_suffix(".html") if out_pdf else Path(a.result).with_suffix(".html"))
    out_html.write_text(render_html(data, a.title, a.author), "utf-8")
    print(f"HTML: {out_html}")
    if out_pdf:
        if out_pdf.exists(): out_pdf.unlink()
        used = make_pdf(out_html, out_pdf)
        if used: print(f"PDF: {out_pdf}  ({used})")
        else:
            print("PDF를 만들 브라우저를 찾지 못했습니다. HTML 파일을 Edge나 Chrome으로 열고 Ctrl+P → 'PDF로 저장'을 고르세요.", file=sys.stderr)
            if shutil.which("wslview") or shutil.which("explorer.exe"):
                print(f"  윈도우에서 열기: explorer.exe \"$(wslpath -w {out_html})\"", file=sys.stderr)
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
