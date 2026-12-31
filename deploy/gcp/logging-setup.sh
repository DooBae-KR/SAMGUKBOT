#!/usr/bin/env bash
# 운영 기록을 GCP에 쌓기 위한 설정. Cloud Shell에서 한 번 실행:
#   PROJECT_ID=내프로젝트ID bash logging-setup.sh
# 하는 일
#  1) Logging·BigQuery·Error Reporting API 켜기
#  2) VM 서비스 계정에 로그 쓰기 권한(roles/logging.logWriter)
#  3) BigQuery 데이터세트 samgukbot_logs 만들기
#  4) 로그 라우터 싱크: 봇이 보내는 로그(samgukbot-events/daily/err-archive)를 BigQuery로 계속 복사
# 비용: Cloud Logging 월 50GiB, BigQuery 저장 10GiB·조회 1TiB 무료 안쪽(봇 기록은 하루 수 MB 수준).
set -euo pipefail
: "${PROJECT_ID:?PROJECT_ID=... 를 앞에 붙여 실행해 주세요}"
SA=samgukbot-vm@$PROJECT_ID.iam.gserviceaccount.com
DS=${DATASET:-samgukbot_logs}
LOC=${BQ_LOCATION:-US}
SINK=samgukbot-to-bq

gcloud config set project "$PROJECT_ID" >/dev/null
gcloud services enable logging.googleapis.com bigquery.googleapis.com clouderrorreporting.googleapis.com

gcloud projects add-iam-policy-binding "$PROJECT_ID" --member="serviceAccount:$SA" \
  --role=roles/logging.logWriter --condition=None >/dev/null
echo "VM 서비스 계정에 로그 쓰기 권한을 줬어요."

bq --project_id="$PROJECT_ID" show "$DS" >/dev/null 2>&1 || \
  bq --project_id="$PROJECT_ID" --location="$LOC" mk -d --description "삼국지봇 운영 기록(Cloud Logging 싱크)" "$DS"

if ! gcloud logging sinks describe "$SINK" >/dev/null 2>&1; then
  gcloud logging sinks create "$SINK" "bigquery.googleapis.com/projects/$PROJECT_ID/datasets/$DS" \
    --log-filter='logName:"logs/samgukbot-"' --use-partitioned-tables
fi
WRITER=$(gcloud logging sinks describe "$SINK" --format='value(writerIdentity)')
gcloud projects add-iam-policy-binding "$PROJECT_ID" --member="$WRITER" \
  --role=roles/bigquery.dataEditor --condition=None >/dev/null
echo "싱크 $SINK → BigQuery $DS 준비 완료."
echo
echo "다음: 비밀값에 LOG_BACKEND=gcp 한 줄을 더하고 VM에서 sudo systemctl restart samgukbot"
