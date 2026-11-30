-- 로그 보관: 최근 사건(sam_log, 14일 뒤 자동 삭제)과 오류 원인별 누적 기록(sam_err_archive, 삭제하지 않음 — 포트폴리오용)
-- Supabase SQL Editor에서 한 번 실행하세요.
create table if not exists public.sam_log (
  id    bigserial primary key,
  t     timestamptz not null default now(),
  kind  text not null,                -- 오류 | 늦은수신 | 느린응답 | 정지 | 로그 | 시작
  lv    text,                         -- 로그 수준(WARNING/ERROR 등)
  cmd   text,
  msg   text,
  tb    text,
  ms    integer,
  g     text                          -- 서버(guild) ID
);
create index if not exists sam_log_t_idx on public.sam_log (t);
create table if not exists public.sam_err_archive (
  sig        text primary key,        -- 종류|명령|메시지(숫자는 #) 로 묶은 원인 식별자
  kind       text not null,
  cmd        text,
  msg        text,
  tb         text,                    -- 가장 최근 호출 경로
  first_seen date not null,
  last_seen  date not null,
  total      integer not null default 0,
  max_ms     integer,
  days       jsonb not null default '{}'::jsonb,   -- 날짜별 발생 횟수
  status     text not null default 'open',          -- open | fixed | wontfix (직접 수정)
  fix_note   text,                                  -- 원인·해결 방법·PR 번호 (직접 기록)
  updated_at timestamptz not null default now()
);
alter table public.sam_log enable row level security;
alter table public.sam_err_archive enable row level security;
