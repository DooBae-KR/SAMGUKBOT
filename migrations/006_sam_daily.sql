-- 일 단위 요약(하루 1줄): 명령·웹 요청 수, 오류, 지연, 자원 사용. 지우지 않고 계속 쌓는다(포트폴리오·추이 분석용).
-- Supabase SQL Editor에서 한 번 실행하세요.
create table if not exists public.sam_daily (
  day            date primary key,            -- 한국 날짜
  cmd_total      integer not null default 0,  -- 디스코드 명령 사용 수
  cmd_err        integer not null default 0,  -- 그중 오류로 끝난 수
  web_total      integer not null default 0,  -- 웹 요청 수
  web_5xx        integer not null default 0,
  err_total      integer not null default 0,  -- 명령 오류 기록 수
  late           integer not null default 0,  -- 늦은 수신
  slow           integer not null default 0,  -- 느린 응답
  stalls         integer not null default 0,  -- 이벤트 루프 정지
  restarts       integer not null default 0,  -- 봇 시작(재시작) 횟수
  log_error      integer not null default 0,
  log_warn       integer not null default 0,
  cmd_avg_ms     integer, cmd_max_ms integer,
  web_avg_ms     integer, web_max_ms integer,
  cpu_avg        numeric, cpu_max numeric,
  mem_max        integer,
  lag_max_ms     integer, lag_p95_max_ms integer,
  guilds_active  integer not null default 0,  -- 그날 명령을 쓴 서버 수
  cmds           jsonb not null default '{}'::jsonb,   -- 명령별 {n, err, avg_ms, max_ms}
  guilds         jsonb not null default '{}'::jsonb,   -- 서버(ID)별 사용 수 상위 50
  events         jsonb not null default '{}'::jsonb,   -- 종류별 사건 수
  sums           jsonb not null default '{}'::jsonb,   -- 이어 합치기용 내부 합계
  final          boolean not null default false,        -- 하루가 끝나 확정됐는지
  updated_at     timestamptz not null default now()
);
alter table public.sam_daily enable row level security;
