"""Checks for the 2026-12-04 corrections to the AHR evidence sheets. Reads rep.duckdb (built by base.py) and the
coded CSVs of citation-context/ (coded fields and graph-work titles only; no note text, no thesis text).
Writes nothing but stdout; run as
  flock build/.heavy.lock bash -c 'ulimit -v 7000000; python3 verify_corrections_2026_12_04.py' > verify-corrections-2026-12-04.txt
 1. Country make-up of the 2000-04 English thesis sample of sheets 01/02 (theses with >= 1 keyed person, author role).
 2. Beckert (p-1330): English theses citing him by window, all routes and with theses that reach him only through
    group-authored forum pieces (label contains conversation / interchange / forum / roundtable) removed.
 3. Sheet 11: weighted working / framing / thin shares per scholar from coded/packet-*-theses.csv and sample-v1.csv
    weights; Beckert again with the rows whose graph works (sample-v1 graph_work_titles) are only forum pieces removed.
"""
import csv, glob, collections, duckdb
R = '/home/jic823/historiography/data/field-research/canon-tests-2026-12-03/'
G = '/home/jic823/historiography/build/graph'
db = duckdb.connect(R + 'replication/rep.duckdb', read_only=True)
db.execute("SET memory_limit='4GB'; SET threads=4")
WIN = ("case when th.year between 2000 and 2004 then '2000-04' when th.year between 2005 and 2009 then '2005-09' "
       "when th.year between 2010 and 2014 then '2010-14' when th.year between 2015 and 2019 then '2015-19' "
       "when th.year between 2020 and 2025 then '2020-25' end")
print('== 1. 2000-04 English sample by country (theses with >=1 keyed person)')
print(db.execute("""select th.country, count(distinct th.key) from th join thp on thp.item=th.key
   where th.en and th.year between 2000 and 2004 group by 1 order by 1""").fetchall())
print('== 2. Beckert p-1330, English theses by window: all / only via forum pieces / without those')
FORUM = "(lab like '%conversation%' or lab like '%interchange%' or lab like '%forum%' or lab like '%roundtable%')"
rows = db.execute(f"""with tw as (select c."from" item, lower(w.label) lab, {WIN} win from '{G}/cites.parquet' c
     join '{G}/authored.parquet' a on a."to"=c."to" and a."from"='p-1330' and a.role='author'
     join '{G}/work.parquet' w on w.key=c."to" join th on th.key=c."from"
     where c.source like '%thesis%' and th.en and th.year between 2000 and 2025),
   per as (select item, win, bool_and({FORUM}) only_forum from tw group by 1, 2)
   select win, count(*), count(case when only_forum then 1 end), count(case when not only_forum then 1 end)
   from per group by 1 order by 1""").fetchall()
for r in rows: print(r)
print('forum-type works credited to p-1330 and theses citing them (all countries):')
print(db.execute(f"""select w.label, w.year, count(distinct c."from") from '{G}/authored.parquet' a join '{G}/work.parquet' w on w.key=a."to"
   join '{G}/cites.parquet' c on c."to"=w.key and c.source like '%thesis%'
   where a."from"='p-1330' and a.role='author' and (lower(w.label) like '%conversation%' or lower(w.label) like '%interchange%'
   or lower(w.label) like '%forum%' or lower(w.label) like '%roundtable%') group by all order by 3 desc""").fetchall())
print('== 3. Sheet 11 weighted shares (thin = thin + bibliography-only + not-visible)')
S = {(r['target'], r['thesis_id']): r for r in csv.DictReader(open(R + 'citation-context/sample-v1.csv'))}
coded = []
for f in sorted(glob.glob(R + 'citation-context/coded/packet-*-theses.csv')):
    for r in csv.DictReader(open(f)):
        coded.append({k: r[k] for k in ('target', 'thesis_id', 'country', 'band')})
def cls(b):
    return {'working': 'working', 'framing': 'framing'}.get(b, 'thin')
def shares(rs):
    w = collections.Counter(); n = 0
    for r in rs:
        s = S.get((r['target'], r['thesis_id']))
        if not s or not s['weight']: continue
        w[cls(r['band'])] += float(s['weight']); n += 1
    t = sum(w.values())
    return n, {k: round(100 * w[k] / t) for k in ('working', 'framing', 'thin')}
grp = collections.defaultdict(list)
for r in coded:
    grp[(r['target'], 'BR' if r['country'] == 'BR' else 'EN')].append(r)
for k in sorted(grp): print(k, len(grp[k]), 'rows; weighted', shares(grp[k]))
def forum_only(r):
    s = S.get((r['target'], r['thesis_id']))
    t = [x.strip().lower() for x in (s['graph_work_titles'] if s else '').split('|') if x.strip()]
    return bool(t) and all(('conversation' in x or 'interchange' in x or 'forum' in x or 'roundtable' in x) for x in t)
b = grp[('Sven Beckert', 'EN')]
fo = [r for r in b if forum_only(r)]
print('Beckert rows whose graph works are only forum pieces:', len(fo), collections.Counter(r['band'] for r in fo))
print('Beckert without them:', shares([r for r in b if not forum_only(r)]),
      'unweighted bands:', collections.Counter(cls(r['band']) for r in b if not forum_only(r)))
print('== 4. Sheet 04: journal set of rep_depth_pairs.py part 3 (English journals with 15+ articles carrying keyed people in every window 2000-25)')
NONEN = ['Annales','Revue','Studi','Quaderni','Geschichte','Zeitschrift','Historia Social','Vingt','Mouvement','Clio. Femmes','Archivio','20 & 21','Historical Social Research','Clio']
ne = ' and '.join(f"w.journal not ilike '%{x}%'" for x in NONEN)
W2 = WIN.replace('th.year', 'w.year')
db.execute(f"""create or replace temp table art as select w.key item, w.journal, {W2} win
   from '{G}/work.parquet' w join '{G}/cites.parquet' c on c."from"=w.key
   where w.kind='article' and w.year between 2000 and 2025 and w.journal is not null and {ne} group by all""")
db.execute(f"""create or replace temp table artp as select distinct a.item, a.win from art a join '{G}/cites.parquet' c on c."from"=a.item
   join '{G}/authored.parquet' au on au."to"=c."to" and au.role='author'""")
pj = db.execute("select journal from (select journal, win, count(*) n from art join artp using(item, win) group by all) group by 1 having count(*)=5 and min(n)>=15 order by 1").fetchall()
print(len(pj), 'journals:'); print('; '.join(j[0] for j in pj))
print('parsed-note journals whose name contains "historical review" or "past", with years and article counts:')
print(db.execute("select journal, min(year), max(year), count(*) from ar where journal ilike '%historical review%' or journal ilike '%past%' group by 1 order by 1").fetchall())
print('(no American Historical Review, Past & Present, English Historical Review or Canadian Historical Review among them)')
