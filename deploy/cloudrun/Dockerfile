# 덱 전수 분석 Cloud Run 작업 이미지: Python + Node만 담는다.
# 분석 코드(deck_optimizer.py·전투 엔진)는 작업이 시작할 때 봇이 알려 준 커밋을 GitHub에서 받아 쓴다 → 엔진을 고쳐도 이미지를 다시 만들 필요 없음.
FROM node:22-bookworm-slim
RUN apt-get update -q && apt-get install -y -q --no-install-recommends python3 ca-certificates && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY job.py /app/job.py
ENV PYTHONUNBUFFERED=1
CMD ["python3", "/app/job.py"]
