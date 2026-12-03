import re
import duckdb, sys, json
D='/home/jic823/historiography/data/field-research/canon-ego-fields-2026-12-03'
db=duckdb.connect(D+'/shares.duckdb',read_only=True); q=lambda s,*a: db.execute(s,a).fetchall()
G='/home/jic823/historiography/build/graph'
db.execute(f"create temp table nm as select p.key,p.label,sum(art_n+th_n) n from '{G}/person.parquet' p join s on s.person=p.key group by all")
db.execute(f"create temp table ew as select * from read_csv_auto('{D}/ego-windows.csv.gz')")
WN=['2000-2004','2005-2009','2010-2014','2015-2019','2020-2025']
F=json.load(open(sys.argv[1]))
def key(n):
    if re.fullmatch(r'p-\d+',n): return q('select key,label,n from nm where key=?',n)[0] if True else q('select key,label from nm where key=?',n)[0]
    r=q("select key,label,n from nm where label ilike ? order by n desc limit 1",n)
    if not r and ',' in n:
        a,b=n.strip('%').split(',',1); r=q("select key,label,n from nm where label ilike ? order by n desc limit 1",'%'+b.strip()+'%'+a.strip()+'%')
    return r[0] if r else None
for f,seeds in F.items():
    ks=[]; print(f'\n##### {f} ({len(seeds)} seeds)')
    for sd in seeds:
        k=key(sd)
        if not k: print('  ??',sd); continue
        ks.append(k[0])
        sh={w:(a,t,an,tn) for w,a,t,an,tn in q("select w,art,th,art_n,th_n from s where person=?",k[0])}
        e={w:(c,i,r,n,h) for w,c,i,r,n,h in q('select "window",cohesion,inside,rank,n,hold from ew where person=?',k[0])}
        print(f"  {k[1][:28]:28} th {[round(sh.get(w,(0,0))[1],1) for w in range(5)]} art {[round(sh.get(w,(0,0))[0],1) for w in range(5)]} | n {[e[w][3] if w in e else '-' for w in WN]} coh {[e[w][0] if w in e else '-' for w in WN]} inside {[e[w][1] if w in e else '-' for w in WN]} hold/rank {[f'{e[w][4]:.2f}/{e[w][2]}' if w in e else '-' for w in WN]}")
    ph=','.join("'"+k+"'" for k in ks)
    r=q(f"""select x.w, count(distinct item) filter(where kind='thesis')*100.0/any_value(t.nt), count(distinct item) filter(where kind='article' and panel)*100.0/any_value(t.na)
      from h x join (select w,count(distinct item) filter(where kind='thesis') nt,count(distinct item) filter(where kind='article' and panel) na from h group by 1) t using(w) where person in ({ph}) group by 1 order by 1""")
    print('  FIELD: % of theses citing 1+ seed', [round(x[1],1) for x in r], '; % of panel articles', [round(x[2],1) for x in r])
    r2=q(f"""select w, round(avg((k=1)::int),2), round(avg((k>=3)::int),2) from (select item,w,count(*) k from h where person in ({ph}) group by all) group by 1 order by 1""")
    print('  citers citing exactly 1 seed / 3+ seeds', r2)
    # journal-balanced share of field (sum of seeds)
    print('  field share per 10k: theses', [round(x[1],1) for x in q(f"select w,sum(th) from s where person in ({ph}) group by 1 order by 1")], 'articles', [round(x[1],1) for x in q(f"select w,sum(art) from s where person in ({ph}) group by 1 order by 1")])
    # spread across journals: how many panel journals have >=2 citing articles; share of citing articles in top-3 journals
    r3=q(f"""with j as (select w,journal,count(distinct item) n from h where kind='article' and panel and person in ({ph}) group by all) select w,count(*) filter(where n>=2), round(sum(n) filter(where rk<=3)*1.0/sum(n),2), list(journal order by n desc)[1:3] from (select *,row_number() over(partition by w order by n desc) rk from j) group by 1 order by 1""")
    print('  journals with 2+ citing articles; share in top-3 journals:', [(x[1],x[2]) for x in r3]); print('  top journals last window:', r3[-1][3])
