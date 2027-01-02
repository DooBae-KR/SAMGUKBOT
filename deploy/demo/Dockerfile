# 덱 전수 분석 데모 서버(Render 무료 웹 서비스 등). 저장소 전체를 넣고 표준 라이브러리만 쓴다.
FROM node:22-bookworm-slim
RUN apt-get update -q && apt-get install -y -q --no-install-recommends python3 ca-certificates && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY . /app
ENV PYTHONUNBUFFERED=1 OPT_WORKERS=1 OPT_JOB_TIMEOUT=7200
CMD ["python3", "/app/deploy/demo/demo_server.py"]
