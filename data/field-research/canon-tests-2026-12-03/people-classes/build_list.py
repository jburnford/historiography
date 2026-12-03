"""Most-cited people list for discipline/generation coding (2026-12-03). Read-only from build/graph.

Strata (citing items; a person's count = distinct citing items citing 1+ work the key authored):
  en_2000-04 … en_2020-25  English-language theses: US, GB, CA outside Quebec (selection as ego_fields.py),
                           by work year
  br_2010-25, fr_2010-25    Brazilian / French theses (country from dissertations.csv), 2010-2025
  jstor_1960s … jstor_2010s articles citing through JSTOR-parsed edges only (cites.source contains 'jstor'),
                           English journals (jlang), by decade of the article's year
List = union of the top 400 people of every stratum (rank by count, ties broken by key).
Outputs (counts and keys only, no text beyond catalogue titles):
  list.csv            one row per listed person: graph columns, life years, automated role, per-stratum
                      counts and ranks, top-3 works (title, year) by citing items over all strata
  strata.csv          stratum, items (denominator), items with 5+ keyed cited people
  hits.parquet        stratum, item, person for listed people (input to make_tables.py)
    flock build/.heavy.lock bash -c 'ulimit -v 7000000; python3 build_list.py'
"""
import csv, gzip, sys
from pathlib import Path
import duckdb
sys.path.insert(0, '/home/jic823/historiography/data/field-research/jstor-fulltext-2026-11-06')
from canon_compare import jlang, DISS

G = '/home/jic823/historiography/build/graph'
OUT = Path(__file__).resolve().parent
TOP = 400
db = duckdb.connect(); db.execute("SET memory_limit='4GB'; SET threads=4")
db.create_function('jlang', jlang, ['VARCHAR'], 'VARCHAR')
QC = {'laval', 'montreal', 'uqam', 'sherbrooke', 'uqtr', 'uqac', 'uqar'}
rows = []
for r in csv.DictReader(open(DISS)):
    a = 'diss-thesis:' + r['id']
    if r['country'] in ('GB', 'US') or (r['country'] == 'CA' and r['institution'] not in QC):
        rows.append((a, 'en'))
    elif r['country'] in ('BR', 'FR'):
        rows.append((a, r['country'].lower()))
db.execute("create table dl(anchor varchar, grp varchar)"); db.executemany("insert into dl values (?,?)", rows)
db.execute(f"create table th as select w.key, w.year, dl.grp from '{G}/work.parquet' w, unnest(w.anchors) u(a) join dl on dl.anchor=u.a where w.kind='thesis'")
db.execute(f"""create table items as
  select distinct key, case when grp='en' then 'en_' || case when year<=2004 then '2000-04' when year<=2009 then '2005-09'
       when year<=2014 then '2010-14' when year<=2019 then '2015-19' else '2020-25' end else grp || '_2010-25' end stratum, 'thesis' kind
  from th where (grp='en' and year between 2000 and 2025) or (grp in ('br','fr') and year between 2010 and 2025)""")
db.execute(f"""insert into items select distinct w.key, 'jstor_' || (w.year//10*10)::varchar || 's', 'article'
  from '{G}/work.parquet' w where w.kind='article' and w.year between 1960 and 2019 and w.journal is not null and jlang(w.journal)='en'
  and w.key in (select "from" from '{G}/cites.parquet' where source like '%jstor%')""")
dup = db.execute("select count(*) from (select key from items group by key having count(*)>1)").fetchone()[0]
print('items in more than one stratum:', dup)
db.execute(f"""create table hits as select distinct it.stratum, it.key item, au."from" person
  from items it join '{G}/cites.parquet' c on c."from"=it.key
  join '{G}/authored.parquet' au on au."to"=c."to"
  where it.kind='thesis' or c.source like '%jstor%'""")
db.execute("""create table cnt as select stratum, person, count(*) n,
  row_number() over (partition by stratum order by count(*) desc, person) rk from hits group by 1,2""")
db.execute(f"create table sel as select distinct person from cnt where rk<={TOP}")
print('listed people:', db.execute("select count(*) from sel").fetchone()[0])
strata = [s for (s,) in db.execute("select distinct stratum from items order by 1").fetchall()]
with open(OUT / 'strata.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['stratum', 'items', 'citing_items', 'items_5plus_people'])
    for s, a, b, c in db.execute("""select i.stratum, count(distinct i.key), count(distinct h.item),
        (select count(*) from (select item from hits h2 where h2.stratum=i.stratum group by item having count(*)>=5))
        from items i left join hits h on h.item=i.key and h.stratum=i.stratum group by 1 order by 1""").fetchall():
        w.writerow([s, a, b, c]); print(s, a, b, c)
db.execute(f"copy (select h.* from hits h join sel using(person)) to '{OUT}/hits.parquet' (format parquet)")
# top works per person over all strata
db.execute(f"""create table pw as select au."from" person, c."to" wk, count(distinct c."from") n
  from items it join '{G}/cites.parquet' c on c."from"=it.key join '{G}/authored.parquet' au on au."to"=c."to"
  where au."from" in (select person from sel) and (it.kind='thesis' or c.source like '%jstor%') group by 1,2""")
tw = {}
for p, lab, y, n in db.execute(f"""select person, w.label, coalesce(w.first_year, w.year), n from
  (select *, row_number() over (partition by person order by n desc, wk) r from pw) x
  join '{G}/work.parquet' w on w.key=x.wk where r<=3 order by person, r""").fetchall():
    tw.setdefault(p, []).append(f"{(lab or '')[:110]} ({y or '?'}) [{n}]")
nworks = dict(db.execute("select person, count(*) from pw group by 1").fetchall())
life = {}
with gzip.open('/home/jic823/historiography/data/person-facts/life-years.csv.gz', 'rt') as f:
    for r in csv.DictReader(f):
        life[r['key']] = (r['birth'], r['death'], r['birth_check'])
roles = {}
with gzip.open('/home/jic823/historiography/data/person-facts/person-roles.csv.gz', 'rt') as f:
    for r in csv.DictReader(f):
        roles[r['key']] = (r['role'], r['signals'])
cnt = {}
for s, p, n, rk in db.execute("select c.* from cnt c join sel using(person)").fetchall():
    cnt[(p, s)] = (n, rk)
people = db.execute(f"""select p.key, p.label, p.resolution, p.wd, p.lcnaf, p.orcid, p.viaf
  from '{G}/person.parquet' p join sel on sel.person=p.key order by p.key""").fetchall()
missing = db.execute(f"select count(*) from sel where person not in (select key from '{G}/person.parquet')").fetchone()[0]
print('listed keys without person row:', missing)
with open(OUT / 'list.csv', 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['key', 'label', 'resolution', 'wd', 'lcnaf', 'orcid', 'viaf', 'birth', 'death', 'birth_check',
                'auto_role', 'auto_signals', 'n_works_cited', 'best_rank', 'best_stratum'] +
               [f'n_{s}' for s in strata] + [f'rk_{s}' for s in strata] + ['work1', 'work2', 'work3'])
    for k, lab, res, wd, lc, orc, viaf in people:
        b, d, bc = life.get(k, ('', '', ''))
        ro, sg = roles.get(k, ('', ''))
        rks = [(cnt[(k, s)][1], s) for s in strata if (k, s) in cnt]
        br = min(rks) if rks else ('', '')
        ws = tw.get(k, []) + ['', '', '']
        w.writerow([k, lab, res, wd, lc, orc, viaf, b, d, bc, ro, sg, nworks.get(k, 0), br[0], br[1]] +
                   [cnt.get((k, s), ('', ''))[0] for s in strata] + [cnt.get((k, s), ('', ''))[1] for s in strata] + ws[:3])
print('wrote', len(people))
