-- 유저검색 '비고': 서버(guild)별로 사람(CID)마다 남기는 메모 한 줄 (Supabase SQL Editor에서 한 번 실행)
-- sam_person은 서버 간에 공유되는 표라서 비고는 따로 둔다(다른 서버에는 보이지 않는다).
create table if not exists public.sam_person_note (
  guild_id   bigint not null,
  cid        text   not null,
  note       text   not null,
  by_name    text,
  updated_at timestamptz not null default now(),
  primary key (guild_id, cid)
);
alter table public.sam_person_note enable row level security;   -- 봇은 service key로만 접근
