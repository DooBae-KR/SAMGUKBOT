-- 블랙리스트에 명단 정보 칸을 더한다: 지역·직위·최고무훈·본계·비고 (Supabase SQL Editor에서 한 번 실행)
-- /인사 페이지 유저검색 > 블랙리스트 탭의 '명단 붙여넣기 등록'에서 채운다. 실행 전에도 기존 등록·해제는 그대로 동작한다.
alter table public.sam_blacklist add column if not exists region    text;
alter table public.sam_blacklist add column if not exists title     text;
alter table public.sam_blacklist add column if not exists merit     bigint;
alter table public.sam_blacklist add column if not exists main_nick text;
alter table public.sam_blacklist add column if not exists note      text;
