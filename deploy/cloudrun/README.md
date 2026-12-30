# 덱 전수 분석을 Cloud Run에서 돌리기

`/opt` 페이지(추천 페이지 > 시뮬레이션 장의 **전수 분석 열기**)에서 누르면, 봇 VM이 Cloud Run 작업을 한 번 실행한다.
작업은 봇에서 입력(보유 장수·전법, 봇과 같은 장수/전법 데이터, 그 시즌 티어덱, 봇이 돌리는 커밋)을 받아
그 커밋의 `deck_optimizer.py`·전투 엔진으로 5부대를 찾고, 결과를 봇에 돌려준다. 봇 VM(e2-micro)은 계산하지 않는다.

| 파일 | 하는 일 |
| --- | --- |
| `Dockerfile` | Python + Node만 담은 작은 이미지. 분석 코드는 실행할 때 GitHub에서 그 커밋을 받는다(엔진을 고쳐도 이미지를 다시 만들 필요 없음) |
| `job.py` | 작업 한 건: 입력 받기 → 분석 → 진행 상황·결과 보내기 |
| `setup.sh` | Cloud Shell에서 한 번: 작업 만들기, 봇 VM 계정에 이 작업만 실행할 권한 주기 |

## 이용권

- 1인당 처음 1회 무료. 그 뒤는 이용권: 10회권 1,900원, 한달권 9,900원, 1년권 79,000원 (`opt_service.py`의 `PRODUCTS`).
- 한달권·1년권은 기간 안에서 30일마다 100회(`OPT_PERIOD_RUNS`)까지. 쓰는 순서: 무료 1회 → 정기권 → 10회권.
- 분석이 실패하거나 60분 안에 결과가 안 오면 쓴 이용권을 돌려준다. 동시에 도는 분석은 전체 3건(`OPT_MAX_RUNNING`), 한 사람당 1건.
- 결제는 페이앱. 결제 확정은 결제통보(`/api/opt/payapp`)에서만 한다: userid·연동 KEY·연동 VALUE(+ 결제 KEY가 있으면 hash)와 금액을 확인.
  결제 취소 통보가 오면 넣었던 이용권을 뺀다.
- 페이앱 값이 없으면 결제 버튼은 제작자(OWNER_ID)에게만 **테스트 결제**(실제 결제 없음)로 보인다.

## 켜는 순서

1. Cloud Shell(내 Google 계정)에서:
   ```bash
   git clone -b bot_recommand https://github.com/DooBae-KR/SAMGUKBOT.git && cd SAMGUKBOT/deploy/cloudrun
   PROJECT_ID=내프로젝트ID bash setup.sh
   ```
   마지막에 `OPT_JOB=projects/…/jobs/samgukbot-opt` 한 줄이 나온다.
2. 봇 비밀값(`samgukbot-env`)에 새 버전으로 아래 줄을 더한다.
   ```
   OPT_JOB=위에서 나온 값
   OPT_SECRET=아무 긴 무작위 문자열(작업 토큰용, 예: openssl rand -hex 32)
   PAYAPP_USERID=페이앱 판매자 아이디
   PAYAPP_LINKKEY=연동 KEY
   PAYAPP_LINKVAL=연동 VALUE
   PAYAPP_REQUESTKEY=결제 KEY(선택, 넣으면 결제통보 hash도 확인)
   PAYAPP_SHOPNAME=삼국지봇
   ```
   페이앱 값 없이 `OPT_JOB`·`OPT_SECRET`만 넣으면 분석은 되고 결제는 제작자 테스트 결제만 보인다.
3. VM SSH 창에서 `sudo systemctl restart samgukbot`.

## 비용 (가격 페이지 기준, 확인해서 쓸 것)

- Cloud Run 작업: 월 24만 vCPU초·45만 GiB초 무료(결제 계정마다). 그 뒤 vCPU초 $0.000018, GiB초 $0.000002. 실행 1회 최소 1분.
  5부대 전체 분석 1회 ≈ CPU 4개 × 10~15분 ≈ 3,600 vCPU초 → 무료 범위로 월 60회 남짓, 넘으면 1회 약 $0.07.
- 이미지 빌드(Cloud Build): 월 2,500 빌드분 무료. 이미지는 `setup.sh`를 다시 돌릴 때만 만든다.
- 예산 알림(월 5달러)을 그대로 두면 넘을 때 메일이 온다.

## 개발할 때

`OPT_LOCAL=1`이면 Cloud Run 대신 이 컴퓨터에서 `job.py`를 돌린다(Node 필요, 저장소 코드를 그대로 씀).
