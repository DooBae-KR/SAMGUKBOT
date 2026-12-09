-- 인사 페이지 메모: 서버(guild)별 메모 여러 건 (Supabase SQL Editor에서 한 번 실행)
--  cid가 ''(빈 값)이면 인사 페이지 공용 메모장, 아니면 그 사람(CID)에 대한 메모
create table if not exists public.sam_memo (
  id         bigint generated always as identity primary key,
  guild_id   bigint not null,
  cid        text   not null default '',
  body       text   not null,
  by_name    text,
  created_at timestamptz not null default now()
);
create index if not exists sam_memo_guild_cid on public.sam_memo (guild_id, cid, created_at desc);
alter table public.sam_memo enable row level security;   -- 봇은 service key로만 접근
