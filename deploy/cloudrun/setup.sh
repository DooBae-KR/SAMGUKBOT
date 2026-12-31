#!/usr/bin/env bash
# Cloud Shell에서 한 번: 덱 전수 분석용 Cloud Run 작업 만들기(또는 설정 바꾸기).
#   cd SAMGUKBOT/deploy/cloudrun && PROJECT_ID=내프로젝트ID bash setup.sh
# 만드는 것: Cloud Run 작업 samgukbot-opt(us-west1, CPU 4·메모리 2GiB, 재시도 없음, 최대 40분),
#           작업 전용 서비스 계정 samgukbot-opt(권한 없음), 봇 VM 계정(samgukbot-vm)에게 이 작업만 실행할 권한.
# 비용: 실행한 시간만큼만 나간다(Cloud Run 무료 등급: 월 24만 vCPU초). 이미지는 Cloud Build로 한 번 만든다.
set -euo pipefail
: "${PROJECT_ID:?PROJECT_ID=... 를 앞에 붙여 실행해 주세요}"
REGION=${REGION:-us-west1}
JOB=${JOB:-samgukbot-opt}
CPU=${CPU:-4}
MEM=${MEM:-2Gi}
VM_SA=samgukbot-vm@$PROJECT_ID.iam.gserviceaccount.com
JOB_SA=samgukbot-opt@$PROJECT_ID.iam.gserviceaccount.com

gcloud config set project "$PROJECT_ID"
gcloud services enable run.googleapis.com cloudbuild.googleapis.com artifactregistry.googleapis.com

gcloud iam service-accounts describe "$JOB_SA" >/dev/null 2>&1 || \
  gcloud iam service-accounts create samgukbot-opt --display-name="samgukbot deck optimizer job"

# 새 프로젝트는 소스 빌드에 기본 Compute 계정을 쓰는데 권한이 없어 빌드가 실패한다 → Cloud Run Builder 역할을 준다
NUM=$(gcloud projects describe "$PROJECT_ID" --format='value(projectNumber)')
gcloud projects add-iam-policy-binding "$PROJECT_ID" --member "serviceAccount:$NUM-compute@developer.gserviceaccount.com" \
  --role roles/run.builder --condition=None >/dev/null

gcloud run jobs deploy "$JOB" --source . --region "$REGION" \
  --cpu "$CPU" --memory "$MEM" --tasks 1 --max-retries 0 --task-timeout 40m \
  --service-account "$JOB_SA"

# 봇 VM이 이 작업만 실행할 수 있게(입력값을 실행마다 넘기므로 Developer 역할, 이 작업 하나에만)
gcloud run jobs add-iam-policy-binding "$JOB" --region "$REGION" --member "serviceAccount:$VM_SA" --role roles/run.developer
gcloud iam service-accounts add-iam-policy-binding "$JOB_SA" --member "serviceAccount:$VM_SA" --role roles/iam.serviceAccountUser

echo
echo "다 됐어요. 봇 비밀값(samgukbot-env)에 아래 한 줄을 더하고 봇을 재시작하세요:"
echo "  OPT_JOB=projects/$PROJECT_ID/locations/$REGION/jobs/$JOB"
