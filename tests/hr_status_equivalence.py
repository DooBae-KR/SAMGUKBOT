"""bot.py 의 activity_calc(파이썬)와 migrations/004_hr_status.sql 의 sam_hr_status(DB)가 같은 판정을 내는지 대조한다.
빈 PostgreSQL 데이터베이스가 필요하다(표를 만들고 지우므로 운영 DB에는 쓰지 말 것).
  PGHOST=/tmp/pg PGPORT=5544 PGUSER=postgres python tests/hr_status_equivalence.py [시드 수]
무작위 명단·기록(빠진 날, 월요일 초기화, 누적값 도입 시점, 부계정, 조용한 날)으로 여러 기준 수치를 돌려 구성원별 판정·근거를 비교한다."""
import ast,datetime,random,re,subprocess,json,sys,io,csv
ROOT=__import__("pathlib").Path(__file__).resolve().parent.parent
SRC=(ROOT/"bot.py").read_text(encoding="utf-8");T=ast.parse(SRC)
want={"_med","activity_comparison","activity_calc"};consts={"HR_DENSE","HR_PZ","ACT_DAYS"}
ns={"datetime":datetime,"os":__import__("os"),"SB_ON":True,"SB_CACHE_SEC":0,"HR_DB_JUDGE":""}
code=[]
for n in T.body:
    if isinstance(n,ast.FunctionDef) and n.name in want: code.append(ast.get_source_segment(SRC,n))
    if isinstance(n,ast.Assign) and any(getattr(t,'id',None) in consts for t in n.targets): code.append(ast.get_source_segment(SRC,n))
RULES={}
ns["rules_get"]=lambda gid=None:RULES
DATA=[]
def sbreq(method,path,body=None,prefer=None,cache=0):
    since=re.search(r"snap_date=gte\.([\d-]+)",path).group(1);m=re.search(r"snap_date=lte\.([\d-]+)",path);up=m.group(1) if m else "9999"
    return sorted([r for r in DATA if since<=r["snap_date"]<=up],key=lambda r:(r["cid"],r["snap_date"])) if False else sorted([r for r in DATA if since<=r["snap_date"]<=up],key=lambda r:r["snap_date"])
ns["_sb_req"]=sbreq
exec("\n".join(code),ns)
RD={"hr_days":7,"hr_p":30,"hr_m":30,"hr_c":30,"hr_mean":0,"hr_either":0,"hr_growth":0,"hr_war":1,"warn":50000,"need":30,"quiet":30,"wm":55,"wc":35,"wt":10}
def gen(seed,nmem=60,ndays=34,end="2026-11-30"):
    rnd=random.Random(seed);end=datetime.date.fromisoformat(end);rows=[];mem=[f"c{i}" for i in range(nmem)];alts=[f"a{i}" for i in range(6)]
    quiet={(end-datetime.timedelta(days=rnd.randint(1,12))) for _ in range(rnd.choice([0,1,2]))}
    tot_start=rnd.randint(8,26)       # 이 날부터 누적(total) 값이 들어옴(앞쪽은 주간값만)
    for cid in mem+alts:
        lvl=rnd.choice([0,0.1,0.5,1,1,1,2,4]);pros=rnd.randint(1000,9000);tm=rnd.randint(0,10**6);tc=rnd.randint(0,10**6)
        miss=set(rnd.sample(range(ndays),rnd.choice([0,0,0,0,1,2])));nullp=rnd.random()<0.03;wm=0;cn=0
        for i in range(ndays):
            d=end-datetime.timedelta(days=ndays-1-i)
            war=rnd.random()<0.7 and d.weekday()<6
            inc_m=int(rnd.expovariate(1/60000)*lvl) if war else 0;inc_c=int(rnd.expovariate(1/30000)*lvl)
            if d in quiet: inc_m=int(inc_m*0.02)
            if d.weekday()==0: wm=0;cn=0
            wm+=inc_m;cn+=inc_c;tm+=inc_m;tc+=inc_c;pros+=int(rnd.random()*lvl*300)
            if d>=end-datetime.timedelta(days=ndays-1-tot_start) :hasT=True
            else: hasT=False
            if i in miss: continue
            rows.append({"guild_id":"g1","cid":cid,"snap_date":d.isoformat(),"war_merit":wm,"contribution":cn,"prosperity":None if (nullp and i==ndays-3) else pros,
              "total_merit":tm if hasT else None,"total_contribution":tc if hasT else None,"siege_count":0})
    # 조용한 날(전원 거의 0)
    qd=end-datetime.timedelta(days=rnd.randint(2,9))
    return mem,alts,rows
def pg(sql,inp=None):
    r=subprocess.run(["psql","-X","-At","-v","ON_ERROR_STOP=1","-c",sql],capture_output=True,text=True)
    if r.returncode: raise SystemExit(r.stderr)
    return r.stdout
def load(rows):
    pg("drop table if exists sam_emp_stat;create table sam_emp_stat(guild_id text,cid text,snap_date date,war_merit bigint,contribution bigint,prosperity bigint,total_merit bigint,total_contribution bigint,siege_count int,primary key(guild_id,cid,snap_date))")
    b=io.StringIO();w=csv.writer(b)
    for r in rows: w.writerow([r[k] if r[k] is not None else "\\N" for k in("guild_id","cid","snap_date","war_merit","contribution","prosperity","total_merit","total_contribution","siege_count")])
    open("/tmp/hr_rows.csv","w").write(b.getvalue())
    pg("\\copy sam_emp_stat from '/tmp/hr_rows.csv' with (format csv, null '\\N')")
def lit(a): return "array["+",".join("'"+x+"'" for x in a)+"]::text[]"
def sqlres(mem,skip,upto,rules):
    q=f"select coalesce(jsonb_agg(jsonb_build_object('cid',cid,'st',st,'d',hr_delta,'r',hr_ref,'k',streak)),'[]') from sam_hr_status('g1',{lit(mem)},{lit(skip)},{('%r'%upto) if upto else 'null'},'{json.dumps(rules)}'::jsonb)"
    return {x["cid"]:x for x in json.loads(pg(q))}
if __name__=="__main__":
    pg((ROOT/"migrations"/"004_hr_status.sql").read_text(encoding="utf-8").replace("revoke all","-- revoke all"))
    variants=[{},{"hr_days":3},{"hr_days":14},{"hr_mean":1},{"hr_either":1,"hr_growth":1},{"hr_war":0},{"hr_p":60,"hr_m":60,"hr_c":10},{"warn":200000,"quiet":60},{"hr_days":30,"hr_mean":1,"hr_either":1},{"quiet":0}]
    bad=0;n=0;stat={}
    for seed in range(int(sys.argv[1]) if len(sys.argv)>1 else 12):
        mem,alts,rows=gen(seed);DATA[:]=rows;load(rows)
        for upto in (None,"2026-11-28"):
            for v in variants:
                RULES.clear();RULES.update(RD);RULES.update(v)
                members=[{"_c":c,"n":c} for c in mem]
                py=ns["activity_calc"]("g1",members,set(),set(alts),upto=upto)["rows"]
                sq=sqlres(mem,alts,upto,v);n+=1
                for m,p in zip(mem,py):
                    s=sq.get(m)
                    ps=p["st"] if p else None;ss=s["st"] if s else None
                    stat[ps]=stat.get(ps,0)+1
                    pd=p.get("hr_delta") if p else None;sd=s["d"] if s else None
                    pr=p.get("hr_ref") if p else None;sr=s["r"] if s else None
                    ok=ps==ss and (pd or None)==(sd or None) or (ps==ss and pd is not None and sd is not None and all(abs(a-b)<1e-6 for a,b in zip(pd,sd)))
                    if ok and pr and sr: ok=all(abs(a-b)<=1e-6*max(1,abs(a)) for a,b in zip(pr,sr))
                    if ok and p and s and p.get("warn")!=s["k"] and p["st"]!="집계 중" : ok=False
                    if not ok:
                        bad+=1
                        if bad<=8: print("DIFF seed",seed,"upto",upto,v,m,"py",ps,pd,pr,p and p.get("warn"),"| sql",ss,sd,sr,s and s["k"])
    print("cases",n,"members compared",sum(stat.values()),"mismatch",bad,"status dist",stat)
