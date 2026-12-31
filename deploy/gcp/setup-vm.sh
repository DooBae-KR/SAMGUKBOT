#!/usr/bin/env bash
# VM에서 한 번만 실행: sudo bash setup-vm.sh <도메인> [브랜치] [비밀이름] [시작여부 yes|no]
#   시작여부 no: 설치만 하고 봇은 켜지 않는다(다른 VM에서 같은 토큰으로 돌고 있을 때. 나중에 systemctl start samgukbot)
#   예) sudo bash setup-vm.sh bot.example.com main samgukbot-env
# 테스트 때는 브랜치 bot_server, 비밀 samgukbot-env-test 로.
set -euo pipefail
DOMAIN=${1:?도메인을 넣어 주세요 (예: bot.example.com)}
BRANCH=${2:-main}
SECRET=${3:-samgukbot-env}
START=${4:-yes}
REPO=https://github.com/DooBae-KR/SAMGUKBOT.git

export DEBIAN_FRONTEND=noninteractive
apt-get update -q
apt-get install -y -q git python3-venv python3-pip curl ca-certificates caddy unattended-upgrades

# 스왑 1GB (e2-micro 메모리 1GB 보완)
if [ ! -f /swapfile ]; then
  fallocate -l 1G /swapfile && chmod 600 /swapfile && mkswap /swapfile && swapon /swapfile
  echo '/swapfile none swap sw 0 0' >> /etc/fstab
fi

id samgukbot >/dev/null 2>&1 || useradd --system --create-home --home-dir /opt/samgukbot --shell /usr/sbin/nologin samgukbot
install -d -o samgukbot -g samgukbot /opt/samgukbot
install -d /etc/samgukbot /var/lib/samgukbot
echo "$BRANCH" > /etc/samgukbot/branch
echo "$SECRET" > /etc/samgukbot/secret-name

if [ ! -d /opt/samgukbot/app/.git ]; then
  runuser -u samgukbot -- git clone -q --branch "$BRANCH" "$REPO" /opt/samgukbot/app
fi
cd /opt/samgukbot/app
runuser -u samgukbot -- git fetch -q origin "+refs/heads/$BRANCH:refs/remotes/origin/$BRANCH"
runuser -u samgukbot -- git -c advice.detachedHead=false checkout -q --force "origin/$BRANCH"
[ -x /opt/samgukbot/venv/bin/python ] || runuser -u samgukbot -- python3 -m venv /opt/samgukbot/venv
runuser -u samgukbot -- /opt/samgukbot/venv/bin/pip install -q --disable-pip-version-check -r requirements.txt

install -m 755 deploy/gcp/deploy.sh /usr/local/sbin/samgukbot-deploy
install -m 755 deploy/gcp/fetch-env.sh /usr/local/sbin/samgukbot-fetch-env
install -m 755 deploy/gcp/health.sh /usr/local/sbin/samgukbot-health
for u in deploy/gcp/systemd/*; do install -m 644 "$u" /etc/systemd/system/; done

sed "s/__DOMAIN__/$DOMAIN/" deploy/gcp/Caddyfile.template > /etc/caddy/Caddyfile
systemctl reload-or-restart caddy

systemctl daemon-reload
if [ "$START" = "no" ]; then
  systemctl enable samgukbot.service samgukbot-deploy.timer samgukbot-health.timer
  echo "설치만 했어요. 다른 VM의 봇을 멈춘 뒤: sudo systemctl start samgukbot samgukbot-deploy.timer samgukbot-health.timer"
else
  systemctl enable --now samgukbot.service
  systemctl enable --now samgukbot-deploy.timer samgukbot-health.timer
fi
runuser -u samgukbot -- git rev-parse HEAD > /var/lib/samgukbot/last-good

sleep 10
systemctl --no-pager --lines=15 status samgukbot || true
echo
echo "확인: curl -s https://$DOMAIN/health  (ok 가 나오면 성공)"
