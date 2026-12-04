-- sam_daily 에 유저별 사용 횟수(숫자 ID만, 상위 50 + _기타 + _인원)와 리포트 발송 표시를 추가. 006 실행 뒤 한 번 실행하세요.
alter table public.sam_daily add column if not exists users jsonb not null default '{}'::jsonb;
alter table public.sam_daily add column if not exists notified_at timestamptz;
