#!/usr/bin/env bash
# Secret Manager의 비밀(.env 전체)을 받아 /run/samgukbot/env 에 쓴다(메모리 디스크, 권한 600).
# VM 서비스 계정 토큰은 메타데이터 서버에서 받는다. gcloud 없이 curl·python3만 쓴다.
set -euo pipefail
CONF=/etc/samgukbot
SECRET=$(cat "$CONF/secret-name" 2>/dev/null || echo samgukbot-env)
OUT_DIR=/run/samgukbot
OUT=$OUT_DIR/env
MD=http://metadata.google.internal/computeMetadata/v1
H="Metadata-Flavor: Google"

PROJECT=$(curl -fsS -H "$H" "$MD/project/project-id")
TOKEN=$(curl -fsS -H "$H" "$MD/instance/service-accounts/default/token" | python3 -c 'import json,sys;print(json.load(sys.stdin)["access_token"])')

install -d -m 750 -o root -g samgukbot "$OUT_DIR"
TMP=$(mktemp "$OUT_DIR/env.XXXXXX")
trap 'rm -f "$TMP"' EXIT
# 토큰은 명령줄 인자 대신 표준입력 헤더로 넘긴다
printf 'Authorization: Bearer %s\n' "$TOKEN" | \
  curl -fsS --retry 5 --retry-delay 3 -H @- \
  "https://secretmanager.googleapis.com/v1/projects/$PROJECT/secrets/$SECRET/versions/latest:access" | \
  python3 -c 'import base64,json,sys;sys.stdout.buffer.write(base64.b64decode(json.load(sys.stdin)["payload"]["data"]))' > "$TMP"
test -s "$TMP" || { echo "비밀 $SECRET 이 비어 있습니다" >&2; exit 1; }
chown root:samgukbot "$TMP"; chmod 640 "$TMP"
mv -f "$TMP" "$OUT"
trap - EXIT
echo "env 받음: 비밀 $SECRET ($(grep -c '=' "$OUT") 줄)"
