#!/usr/bin/env bash
# Cloud Shell(console.cloud.google.com 오른쪽 위 >_ 버튼)에서 실행.
#   PROJECT_ID=내프로젝트ID bash cloudshell.sh
# 서울에 만들 때(유료, 무료 등급 아님):
#   PROJECT_ID=내프로젝트ID REGION=asia-northeast3 ZONE=asia-northeast3-a VM=samgukbot-seoul IP_NAME=samgukbot-ip-seoul TIER=PREMIUM bash cloudshell.sh
# GCP 프로젝트와 결제 계정은 먼저 만들어 두어야 한다. 비밀값은 이 스크립트에 넣지 않는다.
set -euo pipefail
: "${PROJECT_ID:?PROJECT_ID=... 를 앞에 붙여 실행해 주세요}"
REGION=${REGION:-us-west1}
ZONE=${ZONE:-us-west1-b}
VM=${VM:-samgukbot-1}
IP_NAME=${IP_NAME:-samgukbot-ip}
TIER=${TIER:-STANDARD}
SA=samgukbot-vm@$PROJECT_ID.iam.gserviceaccount.com

gcloud config set project "$PROJECT_ID"
gcloud services enable compute.googleapis.com secretmanager.googleapis.com iap.googleapis.com

gcloud iam service-accounts describe "$SA" >/dev/null 2>&1 || \
  gcloud iam service-accounts create samgukbot-vm --display-name="samgukbot VM"

gcloud compute addresses describe "$IP_NAME" --region=$REGION >/dev/null 2>&1 || \
  gcloud compute addresses create "$IP_NAME" --region=$REGION --network-tier=$TIER

gcloud compute firewall-rules describe samgukbot-web >/dev/null 2>&1 || \
  gcloud compute firewall-rules create samgukbot-web --allow=tcp:80,tcp:443 --target-tags=samgukbot-web
gcloud compute firewall-rules describe samgukbot-iap-ssh >/dev/null 2>&1 || \
  gcloud compute firewall-rules create samgukbot-iap-ssh --allow=tcp:22 \
    --source-ranges=35.235.240.0/20 --target-tags=samgukbot-web

gcloud compute instances describe $VM --zone=$ZONE >/dev/null 2>&1 || \
  gcloud compute instances create $VM \
    --zone=$ZONE --machine-type=e2-micro \
    --image-family=ubuntu-minimal-2404-lts-amd64 --image-project=ubuntu-os-cloud \
    --boot-disk-size=10GB --boot-disk-type=pd-standard \
    --network-tier=$TIER --address="$IP_NAME" \
    --service-account="$SA" --scopes=cloud-platform --tags=samgukbot-web

echo
echo "고정 IP: $(gcloud compute addresses describe "$IP_NAME" --region=$REGION --format='value(address)')"
echo "이 IP로 도메인의 A 레코드를 연결하세요."
echo
echo "다음: 비밀값 올리기 (파일 이름은 바꿔도 됨)"
echo "  gcloud secrets create samgukbot-env-test --data-file=./samgukbot-test.env && shred -u ./samgukbot-test.env"
echo "  gcloud secrets add-iam-policy-binding samgukbot-env-test --member=serviceAccount:$SA --role=roles/secretmanager.secretAccessor"
