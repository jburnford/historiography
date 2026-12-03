import duckdb
db=duckdb.connect('/home/jic823/historiography/data/field-research/canon-ego-fields-2026-12-03/shares.duckdb',read_only=True); q=lambda s: db.execute(s).fetchall()
G='/home/jic823/historiography/build/graph'
db.execute("create temp table life as select * from read_csv_auto('/home/jic823/historiography/data/person-facts/life-years.csv.gz')")
db.execute(f"create temp table nm as select key,label from '{G}/person.parquet'")
for col in ('art','th'):
    db.execute(f"create temp table rk_{col} as select *, row_number() over(partition by w order by {col} desc) k from s where {col}>0")
    print(f'== {col}')
    for N in (50,100):
        print(f' top{N} of w0 still top{N}:', q(f"select b.w,count(*) from rk_{col} a join rk_{col} b using(person) where a.w=0 and a.k<={N} and b.k<={N} group by 1 order by 1"),
              ' consecutive:', q(f"select b.w,count(*) from rk_{col} a join rk_{col} b on a.person=b.person and b.w=a.w+1 where a.k<={N} and b.k<={N} group by 1 order by 1"))
        print(f'  share of all citations to the w0 top{N}:', q(f"select w,round(sum({col})/100,2) from s where person in (select person from rk_{col} where w=0 and k<={N}) group by 1 order by 1"),
              f' to the current top{N}:', q(f"select w,round(sum({col})/100,2) from rk_{col} where k<={N} group by 1 order by 1"))
        print(f'  median birth; born>=1960; dead by window end:', q(f"select w,median(l.birth),sum((l.birth>=1960)::int),sum((l.death is not null and l.death<=2004+5*w+(w=4)::int)::int) from rk_{col} left join life l on l.key=person where k<={N} group by 1 order by 1"))
print('\nTOP 30 theses w4 (share per 10k by window; art share)')
for r in q("""select a.k,nm.label,l.birth,list(round(coalesce(b.th,0),1) order by ww.w),list(round(coalesce(b.art,0),1) order by ww.w) from rk_th a join nm on nm.key=a.person left join life l on l.key=a.person cross join (select unnest([0,1,2,3,4]) w) ww left join s b on b.person=a.person and b.w=ww.w where a.w=4 and a.k<=30 group by all order by a.k"""): print(r)
print('\nTOP 30 articles (balanced) w4')
for r in q("""select a.k,nm.label,l.birth,list(round(coalesce(b.art,0),1) order by ww.w) from rk_art a join nm on nm.key=a.person left join life l on l.key=a.person cross join (select unnest([0,1,2,3,4]) w) ww left join s b on b.person=a.person and b.w=ww.w where a.w=4 and a.k<=30 group by all order by a.k"""): print(r)
print('\nTOP 30 articles (balanced) w0')
for r in q("""select a.k,nm.label,l.birth,list(round(coalesce(b.art,0),1) order by ww.w) from rk_art a join nm on nm.key=a.person left join life l on l.key=a.person cross join (select unnest([0,1,2,3,4]) w) ww left join s b on b.person=a.person and b.w=ww.w where a.w=0 and a.k<=30 group by all order by a.k"""): print(r)
print('\nRISERS combined: gain in art share + th share (w0+w1 avg -> w3+w4 avg), min n')
for r in q("""with e as (select person, avg(art) filter(where w<=1) a0, avg(art) filter(where w>=3) a1, avg(th) filter(where w<=1) t0, avg(th) filter(where w>=3) t1, sum(art_n+th_n) filter(where w>=3) n from (select p.person,ww.w,coalesce(s.art,0) art,coalesce(s.th,0) th,coalesce(art_n,0) art_n,coalesce(th_n,0) th_n from (select distinct person from s) p cross join (select unnest([0,1,2,3,4]) w) ww left join s on s.person=p.person and s.w=ww.w) group by 1)
 select nm.label,l.birth,round(a0,1),round(a1,1),round(t0,1),round(t1,1),n from e join nm on nm.key=e.person left join life l on l.key=e.person where n>=60 order by (a1-a0)/2+(t1-t0)/2 desc limit 90"""): print(r)
