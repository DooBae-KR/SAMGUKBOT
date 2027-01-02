-- 웹페이지 다국어 어휘표: 화면의 한국어 문구 → 중국어 간체(중국)·번체(대만). Supabase SQL Editor에서 한 번 실행하세요. 여러 번 실행해도 안전합니다.
-- 표를 만든 뒤 봇이 켜지면 레포의 i18n/web_vocab.json 에 있는 문구(약 6,900개)를 이 표에 자동으로 채웁니다.
-- 번역을 고치려면 이 표의 zh_cn(중국)·zh_tw(대만) 칸을 바꾸면 됩니다. 봇은 표에 이미 있는 행을 덮어쓰지 않고, 30분 안에 화면에 반영합니다.
-- 표를 만들기 전에도 봇은 레포 파일로 똑같이 번역본을 보여 줍니다.
create table if not exists public.sam_i18n (
  ko         text primary key,                    -- 화면에 보이는 한국어 문구(그대로)
  zh_cn      text not null default '',            -- 중국(간체)
  zh_tw      text not null default '',            -- 대만(번체)
  src        text not null default '',            -- 문구가 나온 파일(참고용)
  note       text not null default '',            -- 메모(직접 고친 이유 등)
  updated_at timestamptz not null default now()
);
alter table public.sam_i18n enable row level security;   -- 봇은 service key로만 접근
