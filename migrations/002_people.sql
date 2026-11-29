-- 인사 고도화: CID 기준 사람 표, 닉네임 이력, 시즌별 소속, 공유 블랙리스트, 경고 (Supabase SQL Editor에서 한 번 실행)
-- CID는 게임 계정 고유값이라 서버(guild)와 무관하게 하나의 사람으로 봅니다.
-- 단, 아군·적·중립 구분은 서버·시즌마다 다르므로 sam_person_season에만 저장합니다(서버 간에 공유하는 정보는 블랙리스트뿐).
create table if not exists public.sam_person (
  cid        text primary key,                       -- 숫자 CID. 닉네임만 아는 외부 인원은 서버별 임시 ID 'N:서버번호:닉네임'
  nick       text,                                   -- 가장 최근 닉네임
  pending    boolean not null default false,         -- true면 CID 미확인(닉네임만 입력)
  first_seen date,
  last_seen  date,
  note       text,
  updated_at timestamptz not null default now()
);
create table if not exists public.sam_person_nick (
  cid        text   not null,
  nick       text   not null,
  guild_id   bigint not null,
  first_seen date,
  last_seen  date,
  primary key (cid, nick, guild_id)
);
create index if not exists sam_person_nick_nick_idx on public.sam_person_nick (nick);
create table if not exists public.sam_person_season (
  guild_id bigint  not null,
  season   integer not null,
  cid      text    not null,
  nick     text,
  side     text    not null default 'ally',
  job      text,
  source   text    not null default 'roster',        -- roster | manual | upload | history
  updated_at timestamptz not null default now(),
  primary key (guild_id, season, cid)
);
create index if not exists sam_person_season_cid_idx on public.sam_person_season (cid);
create table if not exists public.sam_blacklist (
  cid        text   not null,
  guild_id   bigint not null,                        -- 등록한 서버(서버마다 따로 한 줄)
  nick       text,
  reason     text,
  shared     boolean not null default true,          -- true: 모든 서버에서 보이고 인증을 막음 / false: 등록한 서버만
  added_by   text,
  created_at timestamptz not null default now(),
  primary key (cid, guild_id)
);
create index if not exists sam_blacklist_shared_idx on public.sam_blacklist (shared, guild_id);
create table if not exists public.sam_warn (
  id         bigserial primary key,
  guild_id   bigint not null,
  cid        text   not null,
  nick       text,
  kind       text   not null default '경고',
  reason     text,
  by_name    text,
  at         timestamptz not null default now(),
  cleared    boolean not null default false
);
create index if not exists sam_warn_cid_idx on public.sam_warn (guild_id, cid);
alter table public.sam_person        enable row level security;   -- 봇은 service key로만 접근
alter table public.sam_person_nick   enable row level security;
alter table public.sam_person_season enable row level security;
alter table public.sam_blacklist     enable row level security;
alter table public.sam_warn          enable row level security;
