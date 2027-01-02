# GCP(Compute Engine e2-micro)에서 삼국지봇 돌리기

설계 문서: "삼국지봇 GCP 이전 설계"(2026-12-23). 이 폴더는 그 설계대로 VM에 올리는 파일이다.

| 파일 | 하는 일 |
| --- | --- |
| `cloudshell.sh` | Cloud Shell에서 한 번: 서비스 계정, 고정 IP(Standard 등급), 방화벽(80·443, IAP SSH), e2-micro VM(us-west1-b) 만들기 |
| `setup-vm.sh` | VM 안에서 한 번: 패키지·스왑·사용자·저장소·venv·systemd·Caddy 설치 |
| `fetch-env.sh` | 봇이 시작할 때마다 Secret Manager 비밀(.env 전체)을 `/run/samgukbot/env` 로 받기 |
| `run.py` | 그 env를 환경변수로 넣고 `bot.py` 실행 |
| `deploy.sh` | 2분마다: 추적 브랜치에 새 커밋이 있으면 받아서 재시작, `/health` 실패 시 이전 커밋으로 되돌림 |
| `health.sh` | 1분마다: `/health` 3번 연속 실패 시 재시작 |
| `systemd/` | 위 스크립트를 돌리는 서비스·타이머 |
| `Caddyfile.template` | HTTPS(자동 인증서) → `127.0.0.1:8080` |

## 순서

1. GCP 프로젝트·결제 계정·예산 알림(월 5달러)을 만든다.
2. Cloud Shell에서 저장소를 받아 실행한다.
   ```bash
   git clone -b bot_server https://github.com/DooBae-KR/SAMGUKBOT.git && cd SAMGUKBOT/deploy/gcp
   PROJECT_ID=내프로젝트ID bash cloudshell.sh
   ```
3. 출력된 고정 IP로 주소를 연결한다. 무료 DuckDNS를 쓰면:
   www.duckdns.org 에 Google·GitHub 계정으로 로그인 → 원하는 이름(예: `samgukbot`)으로 subdomain 추가 →
   current ip 칸에 고정 IP를 넣고 update ip. 주소는 `이름.duckdns.org` 가 된다.
   IP가 고정이라 따로 갱신 프로그램은 필요 없다. 인증서는 Caddy가 Let's Encrypt로 자동 발급한다.
4. 테스트용 env 파일을 Cloud Shell 편집기로 만든다(`samgukbot-test.env`). Render 환경변수를 옮기되
   `DISCORD_TOKEN`·`GUILD_ID` 는 **테스트 봇·테스트 서버 값**으로, 그리고 아래 두 줄을 더한다.
   ```
   PUBLIC_URL=https://도메인
   WEB_PORT=8080
   ```
   올린 뒤 파일은 지운다(`cloudshell.sh` 끝에 나오는 두 명령).
5. VM에 접속해 설치한다(테스트는 bot_server 브랜치 + 테스트 비밀).
   ```bash
   gcloud compute ssh samgukbot-1 --zone=us-west1-b --tunnel-through-iap
   sudo apt-get update -q && sudo apt-get install -y -q git   # Ubuntu Minimal 에는 git 이 없다
   git clone -b bot_server https://github.com/DooBae-KR/SAMGUKBOT.git /tmp/sg
   sudo bash /tmp/sg/deploy/gcp/setup-vm.sh 도메인 bot_server samgukbot-env-test   # 다른 VM에서 같은 토큰으로 돌고 있으면 끝에 no
   ```
6. `https://도메인/health` 가 `ok` 이고, 테스트 서버에서 명령이 되면 전환한다.

## 전환 (Render → GCP)

같은 봇 토큰을 두 곳에서 동시에 켜면 명령에 두 번 답한다. 꼭 이 순서로.

1. 운영 비밀 `samgukbot-env` 를 만든다(4번과 같되 운영 토큰·GUILD_ID). 서비스 계정에 접근 권한을 준다.
2. Render `sangukji-bot` 자동 배포를 끄고 서비스를 일시 중지한다.
3. VM에서:
   ```bash
   echo samgukbot-env | sudo tee /etc/samgukbot/secret-name
   echo main | sudo tee /etc/samgukbot/branch
   sudo samgukbot-deploy --force
   ```
4. 외부 핑(UptimeRobot 등)을 새 주소로 바꾸거나 끈다. GitHub 저장소 변수 `BOT_URL` 에 새 주소를 넣는다.

## 되돌리기 (GCP → Render)

```bash
sudo systemctl disable --now samgukbot-deploy.timer samgukbot-health.timer
sudo systemctl stop samgukbot
```
그다음 Render 서비스를 재개하고 자동 배포를 켠다. `BOT_URL` 은 지우면 Render 주소로 돌아간다.

## 운영 기록을 GCP에 쌓기 (LOG_BACKEND=gcp)

Supabase 대신 VM 디스크의 `ops.db`(SQLite)에 sam_log·sam_err_archive·sam_daily 를 같은 모양으로 쌓고(제작자 페이지·일 리포트가 다시 읽음),
같은 내용을 Cloud Logging 으로 보낸다. 오류는 Error Reporting 에 원인별로 묶이고, 로그 라우터 싱크가 BigQuery `samgukbot_logs` 에 계속 복사한다.

1. Cloud Shell: `PROJECT_ID=내프로젝트ID bash logging-setup.sh`
2. 비밀값에 `LOG_BACKEND=gcp` 한 줄 추가(새 버전) → VM: `sudo systemctl restart samgukbot`
3. 확인: 콘솔 로그 탐색기에서 `logName:"logs/samgukbot-events"`, BigQuery `samgukbot_logs` 표(첫 로그 후 몇 분 뒤 생김)

되돌리기: 비밀값의 `LOG_BACKEND` 줄을 지우고 재시작하면 예전처럼 Supabase(LOG_SUPABASE_*)로 쓴다.

## 자주 쓰는 명령

```bash
sudo journalctl -u samgukbot -f            # 봇 로그
sudo journalctl -u samgukbot-deploy -n 50  # 배포 기록
sudo systemctl restart samgukbot           # 재시작(비밀도 다시 받음)
sudo samgukbot-deploy --force              # 지금 바로 배포
```

비밀(Secret Manager)에 새 값을 넣으면 **봇이 다시 켜질 때** 읽는다(새 커밋 배포 때 자동 재시작, 아니면 위 재시작 명령).
새 버전은 **Cloud Shell(내 Google 계정)** 에서 만든다. VM 안의 gcloud는 봇 계정(samgukbot-vm)이라 읽기만 할 수 있다(그렇게 두는 게 안전).
재시작은 VM SSH 창에서 한다(Cloud Shell에는 systemd가 없어 `systemctl`이 안 된다). 새 커밋이 배포될 때도 자동으로 재시작된다.

값은 화면에 띄우지 말고 이름만 확인한다:

```bash
cat /etc/samgukbot/secret-name                                   # 이 VM이 읽는 비밀 이름
sudo grep -oE '^(KAKAO_REST_KEY|KAKAO_CLIENT_SECRET)=.' /run/samgukbot/env | cut -d= -f1   # 받은 env에 이름이 있는지(값은 안 보임)
```
