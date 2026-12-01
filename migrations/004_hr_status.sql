-- 인사 활동 판정(액티브/주의/저조/쟁 미참여/관찰 필요/집계 중)을 DB에서 계산하는 함수.
-- bot.py 의 activity_calc() 와 같은 규칙입니다(같은 입력이면 같은 결과). Supabase SQL Editor에서 한 번 실행하세요.
--   sam_hr_status(...)  : 구성원별 판정과 근거(실제 변화량·기준값)
--   sam_hr_preview(...) : 기준 수치를 바꿨을 때의 판정별 인원(저장하지 않고 계산만 함)
-- 기준 수치(p_rules) 키: hr_days hr_p hr_m hr_c hr_mean hr_either hr_growth hr_war warn quiet  (없으면 기본값)
-- 표를 바꾸지 않습니다(읽기만 하고, 임시 표는 트랜잭션이 끝나면 사라짐).

create or replace function public.sam_hr_status(
  p_guild   text,
  p_members text[],                 -- 판정할 캐릭터 ID(명단)
  p_skip    text[] default '{}',    -- 통계에서 빼는 캐릭터 ID(부계정 등)
  p_upto    date  default null,     -- 기준일(없으면 가장 최근 기록일)
  p_rules   jsonb default '{}'::jsonb,
  p_dense   double precision default 0.35,   -- bot.py HR_DENSE
  p_pz      double precision default 1.0     -- bot.py HR_PZ
) returns table (cid text, st text, hr_delta jsonb, hr_ref jsonb, streak int)
language plpgsql volatile
as $fn$
#variable_conflict use_column
declare
  v_days   int    := coalesce((p_rules->>'hr_days')::int, 7);
  v_p      double precision := coalesce((p_rules->>'hr_p')::float8, 30);
  v_m      double precision := coalesce((p_rules->>'hr_m')::float8, 30);
  v_c      double precision := coalesce((p_rules->>'hr_c')::float8, 30);
  v_mean   boolean := coalesce((p_rules->>'hr_mean')::int, 0) = 1;
  v_either boolean := coalesce((p_rules->>'hr_either')::int, 0) = 1;
  v_growth boolean := coalesce((p_rules->>'hr_growth')::int, 0) = 1;
  v_war    boolean := coalesce((p_rules->>'hr_war')::int, 1) = 1;
  v_warn   double precision := coalesce((p_rules->>'warn')::float8, 50000);
  v_quiet  double precision := coalesce((p_rules->>'quiet')::float8, 30) / 100;
  c_days   constant int := 14;                                         -- ACT_DAYS
  v_base   date := coalesce(p_upto, ((now() at time zone 'utc') + interval '9 hours')::date);
  v_since  date;
  v_latest date;
  v_week   date;
  v_start  date;
  v_dates  date[];
  v_qdates date[] := '{}';
  v_i      int;
  v_k      int;
  v_meds   double precision[] := '{}';
  v_prev   double precision[];
  v_med    double precision;
  v_sig    double precision;
  v_ref    double precision[];
  v_pline  double precision;
  v_npeer  int;
begin
  v_since := v_base - (greatest(c_days, v_days) + 7);

  -- 1) 기간 안의 기록과 일 증가분
  create temp table _hs_rows on commit drop as
    select s.cid::text as cid, s.snap_date, s.war_merit, s.contribution, s.prosperity, s.total_merit, s.total_contribution
    from public.sam_emp_stat s
    where s.guild_id::text = p_guild and s.snap_date >= v_since and (p_upto is null or s.snap_date <= p_upto);

  create temp table _hs_delta on commit drop as
  with pr as (
    select r.*, lag(r.snap_date) over w as p_date, lag(r.war_merit) over w as p_wm, lag(r.contribution) over w as p_c,
           lag(r.total_merit) over w as p_tm, lag(r.total_contribution) over w as p_tc
    from _hs_rows r window w as (partition by r.cid order by r.snap_date)
  ), g as (
    select pr.*, greatest(1, pr.snap_date - pr.p_date) as gap0, extract(isodow from pr.snap_date) = 1 as mon
    from pr where pr.p_date is not null
  ), m as (
    select g.*,
      (g.p_tm is not null and g.total_merit is not null) as both_tm,
      (g.p_tc is not null and g.total_contribution is not null) as both_tc,
      coalesce(g.war_merit, 0)::float8 - coalesce(g.p_wm, 0)::float8 as raw_m,
      coalesce(g.contribution, 0)::float8 - coalesce(g.p_c, 0)::float8 as raw_c
    from g
  ), x as (
    select m.*,
      case when m.both_tm then greatest(0, m.total_merit - m.p_tm)::float8
           when m.raw_m < 0 or m.mon then coalesce(m.war_merit, 0)::float8
           else m.raw_m end as dm,
      case when m.both_tm then m.gap0
           when (m.raw_m < 0 or m.mon) then (case when m.mon then 1 else m.gap0 end)
           else m.gap0 end as gap,
      case when m.both_tc then greatest(0, m.total_contribution - m.p_tc)::float8
           when m.raw_c < 0 or m.mon then coalesce(m.contribution, 0)::float8
           else m.raw_c end as dc
    from m
  )
  select x.cid, x.snap_date as d, x.dm / x.gap as m, x.dc / x.gap as c, x.gap,
         (x.cid <> all(p_skip) and x.gap = 1 and x.dm > 0
          and (((x.p_tm is null) = (x.total_merit is null)) or (x.mon and x.total_merit is null))) as war_ev
  from x;

  select coalesce(max(snap_date), v_base) into v_latest from _hs_rows;
  if p_upto is not null then v_latest := p_upto; end if;
  v_week := v_latest - (extract(isodow from v_latest)::int - 1);
  v_start := v_latest - v_days;

  select coalesce(array_agg(t.d order by t.d), '{}') into v_dates
  from (select distinct d from _hs_delta order by d desc limit c_days) t;
  if coalesce(array_length(v_dates, 1), 0) = 0 then return; end if;

  -- 2) 날짜별 무훈 중앙값 → '상대 없음' 제외일(앞에서부터 차례로 판단)
  for v_i in 1..array_length(v_dates, 1) loop
    select coalesce(percentile_cont(0.5) within group (order by m), 0) into v_med
      from _hs_delta where d = v_dates[v_i] and cid <> all(p_skip);
    v_meds := v_meds || v_med;
  end loop;
  for v_i in 1..array_length(v_dates, 1) loop
    v_prev := '{}';
    for v_k in 1..(v_i - 1) loop
      if not (v_dates[v_k] = any(v_qdates)) then v_prev := v_prev || v_meds[v_k]; end if;
    end loop;
    if coalesce(array_length(v_prev, 1), 0) > 14 then v_prev := v_prev[array_length(v_prev, 1) - 13 : array_length(v_prev, 1)]; end if;
    if coalesce(array_length(v_prev, 1), 0) >= 3
       and v_meds[v_i] < v_quiet * (select avg(q) from unnest(v_prev) q) then
      v_qdates := v_qdates || v_dates[v_i];
    end if;
  end loop;

  -- 3) 전쟁 참여 확인일(제외일 아님 · 이번 주 · 무훈 증가 기록 있음)
  create temp table _hs_war on commit drop as
    select distinct d from _hs_delta where war_ev and d = any(v_dates) and not (d = any(v_qdates)) and d >= v_week;

  -- 4) 기간 합계(빠진 날·빈 값이 있으면 판정하지 않음)
  create temp table _hs_tot on commit drop as
  with cand as (
    select r.cid, count(*) as n, min(r.snap_date) as first_d, max(r.snap_date) as last_d,
           (array_agg(r.prosperity order by r.snap_date))[1] as p0,
           (array_agg(r.prosperity order by r.snap_date desc))[1] as p1,
           bool_or(r.war_merit is null and r.total_merit is null) as bad_m,
           bool_or(r.contribution is null and r.total_contribution is null) as bad_c
    from _hs_rows r
    where r.cid = any(p_members) and r.snap_date between v_start and v_latest
    group by r.cid
  )
  select c.cid, (c.p1 - c.p0)::float8 as dp, s1.sm, s2.sc
  from cand c
  join lateral (select round(sum(d.m)) as sm from _hs_delta d where d.cid = c.cid and d.d > v_start and d.d <= v_latest) s1 on true
  join lateral (select round(sum(d.c)) as sc from _hs_delta d where d.cid = c.cid and d.d > v_start and d.d <= v_latest) s2 on true
  where c.first_d = v_start and c.last_d = v_latest and c.p0 is not null and c.p1 is not null
    and not c.bad_m and not c.bad_c
    and c.n = v_days + 1                                     -- 매일 1건씩(간격 1일)이어야 함
    and (select count(*) from _hs_delta d where d.cid = c.cid and d.d > v_start and d.d <= v_latest and d.gap = 1) = v_days;

  -- 5) 비교 기준(동료의 증가량 중앙값/평균)
  select count(*) into v_npeer from _hs_tot where cid <> all(p_skip);
  if v_npeer >= 3 then
    v_ref := array[
      (select case when v_mean then avg(greatest(0, dp)) else coalesce(percentile_cont(0.5) within group (order by greatest(0, dp)), 0) end from _hs_tot where cid <> all(p_skip)),
      (select case when v_mean then avg(greatest(0, sm)) else coalesce(percentile_cont(0.5) within group (order by greatest(0, sm)), 0) end from _hs_tot where cid <> all(p_skip)),
      (select case when v_mean then avg(greatest(0, sc)) else coalesce(percentile_cont(0.5) within group (order by greatest(0, sc)), 0) end from _hs_tot where cid <> all(p_skip))];
    select coalesce(percentile_cont(0.5) within group (order by greatest(0, dp)), 0) into v_med from _hs_tot where cid <> all(p_skip);
    select 1.4826 * coalesce(percentile_cont(0.5) within group (order by abs(greatest(0, dp) - v_med)), 0) into v_sig from _hs_tot where cid <> all(p_skip);
    v_pline := v_ref[1] * v_p / 100;
    if v_med > 0 and v_sig > 0 and v_sig / v_med <= p_dense then
      v_pline := greatest(0.0, least(v_med, v_med - p_pz * v_sig));
    end if;
  end if;

  -- 6) 구성원별 판정
  return query
  with mem as (select distinct u as cid from unnest(p_members) u),
  vd as (   -- 제외일이 아닌 날(구성원별)
    select d.cid, d.d, round(d.m) as m, d.gap from _hs_delta d
    where d.d = any(v_dates) and not (d.d = any(v_qdates))
  ),
  stk as (  -- 최근 날부터 거슬러 '전쟁 참여일이면서 일 무훈이 기준 이하'가 이어진 횟수
    select v.cid,
           coalesce(min(v.rn) filter (where not (v.is_war and v.gap = 1 and v.m <= v_warn)), max(v.rn) + 1) - 1 as streak
    from (select vd.*, row_number() over (partition by vd.cid order by vd.d desc) as rn,
                 (vd.d in (select w.d from _hs_war w)) as is_war from vd) v
    group by v.cid
  ), j as (
    select mem.cid, coalesce(s.streak, 0) as streak, (s.cid is not null) as has_vd, t.dp, t.sm, t.sc,
           (t.cid is not null and v_ref is not null) as can,
           (t.dp <= 0 or t.dp < v_pline) as p_low,
           (t.sm <= 0 or t.sm < v_ref[2] * v_m / 100) as m_low,
           (t.sc <= 0 or t.sc < v_ref[3] * v_c / 100) as c_low
    from mem left join stk s on s.cid = mem.cid left join _hs_tot t on t.cid = mem.cid
  )
  select j.cid,
    case when not j.has_vd then '집계 중'
         when not j.can then '집계 중'
         when v_war and j.streak >= 2 then '쟁 미참여'
         when j.p_low and j.m_low and j.c_low then '저조'
         when (case when v_growth then not j.p_low else j.dp > 0 end)
              and (case when v_either then (j.m_low or j.c_low) else (j.m_low and j.c_low) end) then '주의'
         when not j.m_low and not j.c_low then '액티브'
         else '관찰 필요' end,
    case when j.has_vd and j.dp is not null then jsonb_build_array(j.dp, j.sm, j.sc) end,
    case when j.has_vd and v_ref is not null then to_jsonb(v_ref) end,
    j.streak::int
  from j;
end
$fn$;

create or replace function public.sam_hr_preview(
  p_guild text, p_members text[], p_skip text[] default '{}', p_upto date default null, p_rules jsonb default '{}'::jsonb
) returns table (st text, n int)
language sql volatile
as $$ select s.st, count(*)::int from public.sam_hr_status(p_guild, p_members, p_skip, p_upto, p_rules) s group by s.st $$;

-- 봇이 서비스 키로 호출합니다. 공개 키(anon)로는 호출할 수 없게 막습니다.
revoke all on function public.sam_hr_status(text, text[], text[], date, jsonb, double precision, double precision) from public, anon, authenticated;
revoke all on function public.sam_hr_preview(text, text[], text[], date, jsonb) from public, anon, authenticated;
do $$ begin
  if exists (select 1 from pg_roles where rolname = 'service_role') then
    grant execute on function public.sam_hr_status(text, text[], text[], date, jsonb, double precision, double precision) to service_role;
    grant execute on function public.sam_hr_preview(text, text[], text[], date, jsonb) to service_role;
  end if;
end $$;
