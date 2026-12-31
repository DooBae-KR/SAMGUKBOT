"""Cloud Run 작업: 덱 전수 분석 한 건.

봇이 작업을 실행할 때 환경변수로 넘기는 값(실행마다 다름):
  OPT_JOB_ID, OPT_JOB_TOKEN  작업 번호와 그 작업 전용 토큰
  OPT_BOT_URL                봇 주소(https://…)
순서: 봇에서 입력(보유 장수·전법·시즌·장수/전법 데이터·티어덱·커밋)을 받고 → 그 커밋의 저장소를 GitHub에서 받아
deck_optimizer.Analyzer로 분석 → 결과를 봇에 보낸다. 진행 상황도 몇 번 보낸다.
"""
import io
import json
import os
import sys
import tarfile
import tempfile
import time
import traceback
import urllib.request

REPO = os.environ.get("OPT_REPO", "DooBae-KR/SAMGUKBOT")
BOT = (os.environ.get("OPT_BOT_URL") or "").rstrip("/")
JOB = os.environ.get("OPT_JOB_ID") or ""
TOK = os.environ.get("OPT_JOB_TOKEN") or ""


def call(method, path, body=None, timeout=60):
    data = json.dumps(body, ensure_ascii=False).encode() if body is not None else None
    req = urllib.request.Request(f"{BOT}{path}", data=data, method=method,
                                 headers={"Content-Type": "application/json", "X-Opt-Token": TOK, "User-Agent": "samgukbot-opt-job"})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r: return json.loads(r.read().decode() or "{}")
        except Exception as e:
            if attempt == 3: raise
            print(f"봇 호출 실패 {attempt + 1}/4: {e}", file=sys.stderr); time.sleep(3 * (attempt + 1))


def fetch_source(ref):
    url = f"https://codeload.github.com/{REPO}/tar.gz/{ref}"
    with urllib.request.urlopen(url, timeout=120) as r: raw = r.read()
    root = tempfile.mkdtemp(prefix="sg-")
    with tarfile.open(fileobj=io.BytesIO(raw), mode="r:gz") as tf:
        try: tf.extractall(root, filter="data")
        except TypeError:                                   # filter 인자가 없는 예전 Python
            for m in tf.getmembers():
                if m.name.startswith("/") or ".." in m.name.split("/") or m.issym() or m.islnk(): raise RuntimeError("소스 압축 파일이 이상합니다.")
            tf.extractall(root)
    sub = next(os.scandir(root)).path
    return sub


def main():
    if not (BOT and JOB and TOK): sys.exit("OPT_BOT_URL·OPT_JOB_ID·OPT_JOB_TOKEN이 필요합니다.")
    inp = call("GET", f"/api/opt/job/{JOB}")
    if not inp.get("ok"): sys.exit(f"입력을 받지 못했습니다: {inp.get('error')}")
    try:
        src = os.environ.get("OPT_SRC_DIR") or fetch_source(inp.get("ref") or "main")      # OPT_SRC_DIR: 개발용(받지 않고 이 폴더 코드 사용)
        sys.path.insert(0, src); os.chdir(src)
        import deck_optimizer
        last = [0.0]

        def log(*a):
            print(" ".join(str(x) for x in a).strip(), file=sys.stderr)

        sent = [-1, ""]

        def progress(pct, msg):                              # 분석 화면 진행률: 단계가 바뀌거나 8초가 지나면 보낸다
            if msg == sent[1] and time.time() - last[0] < 8: return
            if pct == sent[0] and msg == sent[1]: return
            last[0] = time.time(); sent[0], sent[1] = pct, msg
            try: call("POST", f"/api/opt/job/{JOB}", {"progress": msg, "pct": pct}, timeout=20)
            except Exception: pass

        an = deck_optimizer.Analyzer(int(inp["season"]), inp.get("owned") or {}, int(inp.get("opponents") or 8),
                                     workers=int(os.environ.get("OPT_WORKERS") or 0) or os.cpu_count(), log=log, game=inp.get("game"),
                                     report_opponents=int(inp.get("report_opponents") or 0), known=inp.get("known") or [], sides=int(inp.get("sides") or 2), progress=progress)
        log(f"보유 장수 {len(an.heroes)}명 · 전법 {len(an.tactics)}개 · 상대 {len(an.opponents)}덱(고르기 {an.n_search}덱) · 모인 승률 {len(an.known)}개 · CPU {an.workers}개")
        if len(an.heroes) < 3: raise RuntimeError("겨룰 수 있는 보유 장수가 3명보다 적어요. 도감에서 보유 장수를 먼저 체크해 주세요.")
        keep = ("quick", "opt_battles", "final", "shortlist", "appear", "top_first", "top_next", "detail")           # 데모 서버 등에서 가볍게 돌릴 때
        params = {k: int(v) for k, v in (inp.get("params") or {}).items() if k in keep}
        res = an.run(units=int(inp.get("units") or 5), **params)
        call("POST", f"/api/opt/job/{JOB}", {"result": res}, timeout=120)
    except Exception as e:
        traceback.print_exc()
        msg = str(e) if isinstance(e, RuntimeError) else "분석 중 오류가 났어요."
        call("POST", f"/api/opt/job/{JOB}", {"error": msg[:300]}, timeout=60)
        sys.exit(1)


if __name__ == "__main__":
    main()
