-- 인사 명단 '중간합류 동맹'(타 동맹에서 넘어온 이력): 비고(sam_person_note)에 칸 하나를 더한다 (Supabase SQL Editor에서 한 번 실행)
alter table public.sam_person_note add column if not exists from_alliance text;
