-- 공통코드(동맹 정보·성지 정보)와 이탈 종류. Supabase SQL Editor에서 한 번 실행하세요. 여러 번 실행해도 안전합니다.
-- 서버(guild)마다 따로 관리됩니다.
create table if not exists public.sam_code (
  id         bigint generated always as identity primary key,
  guild_id   bigint not null,
  grp        text   not null check (grp in ('alliance','shrine')),   -- alliance=동맹 정보, shrine=성지 정보
  season     integer not null,                                        -- 분류코드(시즌)
  name       text   not null,                                         -- 분류명(동맹명 / 성지명)
  c1         text,   -- 동맹: 주코드1=아군·적군 여부 / 성지: 주코드1=레벨
  c2         text,   -- 동맹: 주코드2=중립 여부(Y/N)   / 성지: 주코드2=정철 소모 개수
  c3         text,   -- 동맹: 주코드3=공백(예비)       / 성지: 주코드3=좌표
  c4         text,   --                                  성지: 주코드4=성지 구분
  by_name    text,
  updated_at timestamptz not null default now(),
  unique (guild_id, grp, season, name)
);
create index if not exists sam_code_guild_grp on public.sam_code (guild_id, grp, season);
alter table public.sam_code enable row level security;               -- 봇은 service key로만 접근

-- 이탈자: 이탈 종류(이맹·미접)와, 이맹이면 어느 시즌의 어느 동맹으로 갔는지
alter table public.sam_emp_left add column if not exists leave_type  text;      -- '이맹' | '미접' | null(미분류)
alter table public.sam_emp_left add column if not exists to_season   integer;
alter table public.sam_emp_left add column if not exists to_alliance text;
alter table public.sam_emp_left add column if not exists marked_by   text;
alter table public.sam_emp_left add column if not exists marked_at   timestamptz;
