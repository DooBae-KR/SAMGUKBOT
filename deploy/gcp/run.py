"""GCP VM에서 봇을 띄운다. /run/samgukbot/env(Secret Manager에서 받은 .env)를 읽어 환경변수로 넣고 bot.py를 실행한다.

값에 띄어쓰기가 있어도(예: OFFICER_TITLES) 그대로 쓰도록 셸 source 대신 직접 읽는다.
줄 형식: KEY=VALUE. 빈 줄과 #으로 시작하는 줄은 건너뛴다. 값 양끝의 따옴표 한 쌍은 벗긴다.
"""
import os
import sys
from pathlib import Path

ENV_FILE = Path(os.environ.get("SAMGUKBOT_ENV_FILE", "/run/samgukbot/env"))
APP_DIR = Path(__file__).resolve().parents[2]


def parse(text):
    out = {}
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        if line.startswith("export "):
            line = line[7:].lstrip()
        k, v = line.split("=", 1)
        k, v = k.strip(), v.strip()
        if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'":
            v = v[1:-1]
        if k:
            out[k] = v
    return out


def main():
    if not ENV_FILE.exists():
        sys.exit(f"{ENV_FILE} 이 없습니다. samgukbot-fetch-env 가 먼저 돌아야 합니다.")
    env = parse(ENV_FILE.read_text(encoding="utf-8"))
    os.environ.update(env)
    os.environ.setdefault("WEB_PORT", "8080")
    os.environ.setdefault("PYTHONUNBUFFERED", "1")
    os.chdir(APP_DIR)
    os.execv(sys.executable, [sys.executable, str(APP_DIR / "bot.py")])


if __name__ == "__main__":
    main()
