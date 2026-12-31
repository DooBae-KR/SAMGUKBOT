#!/usr/bin/env bash
# 1분마다 실행. /health 가 3번 연속 실패하면 봇을 재시작한다. 배포 중이면 건너뛴다.
set -uo pipefail
F=/run/samgukbot/health-fails
exec 9>/run/samgukbot-deploy.lock
flock -n 9 || exit 0
systemctl is-active -q samgukbot || exit 0
if curl -fsS -m 10 http://127.0.0.1:8080/health >/dev/null 2>&1; then
  echo 0 > "$F"; exit 0
fi
n=$(( $(cat "$F" 2>/dev/null || echo 0) + 1 ))
echo "$n" > "$F"
echo "[health] /health 실패 $n번째"
if [ "$n" -ge 3 ]; then
  echo "[health] 3번 연속 실패 → 재시작"
  echo 0 > "$F"
  systemctl restart samgukbot
fi
