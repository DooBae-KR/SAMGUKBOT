#!/usr/bin/env bash
# 2분마다 systemd 타이머가 실행한다. 추적 브랜치(/etc/samgukbot/branch, 기본 main)에 새 커밋이 있으면
# 받아서 재시작하고 /health 를 확인한다. 실패하면 이전 커밋으로 되돌린다.
set -euo pipefail
APP=/opt/samgukbot/app
VENV=/opt/samgukbot/venv
CONF=/etc/samgukbot
STATE=/var/lib/samgukbot
BRANCH=$(cat "$CONF/branch" 2>/dev/null || echo main)
FORCE=${1:-}
as_bot() { runuser -u samgukbot -- "$@"; }
log() { echo "[deploy] $*"; }

exec 9>/run/samgukbot-deploy.lock
flock -n 9 || { log "다른 배포가 진행 중"; exit 0; }

cd "$APP"
as_bot git fetch -q origin "+refs/heads/$BRANCH:refs/remotes/origin/$BRANCH"
NEW=$(as_bot git rev-parse "origin/$BRANCH")
OLD=$(as_bot git rev-parse HEAD)
if [ "$NEW" = "$OLD" ] && [ "$FORCE" != "--force" ]; then exit 0; fi
if [ "$NEW" = "$(cat "$STATE/bad-commit" 2>/dev/null || true)" ] && [ "$FORCE" != "--force" ]; then exit 0; fi

health_ok() {
  for _ in $(seq 1 30); do
    sleep 3
    if curl -fsS -m 5 http://127.0.0.1:8080/health >/dev/null 2>&1; then return 0; fi
  done
  return 1
}

switch_to() {
  local rev=$1
  as_bot git -c advice.detachedHead=false checkout -q --force "$rev"
  as_bot "$VENV/bin/pip" install -q --disable-pip-version-check -r requirements.txt
  systemctl restart samgukbot
}

log "$BRANCH: ${OLD:0:7} -> ${NEW:0:7}"
switch_to "$NEW"
if health_ok; then
  log "배포 성공 ${NEW:0:7}"
  rm -f "$STATE/bad-commit"
  echo "$NEW" > "$STATE/last-good"
  # 배포 스크립트·유닛 갱신 (실행 중인 이 파일은 새 inode로 바뀌어 안전)
  install -m 755 deploy/gcp/deploy.sh /usr/local/sbin/samgukbot-deploy
  install -m 755 deploy/gcp/fetch-env.sh /usr/local/sbin/samgukbot-fetch-env
  install -m 755 deploy/gcp/health.sh /usr/local/sbin/samgukbot-health
  for u in deploy/gcp/systemd/*; do install -m 644 "$u" /etc/systemd/system/; done
  systemctl daemon-reload
else
  log "배포 실패 ${NEW:0:7}: /health 응답 없음 → ${OLD:0:7} 로 되돌림"
  echo "$NEW" > "$STATE/bad-commit"
  switch_to "$OLD"
  health_ok && log "되돌리기 성공" || log "되돌린 뒤에도 /health 응답 없음, 직접 확인 필요"
  exit 1
fi
