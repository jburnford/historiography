"""Part 2c: journal spread of fields against a size-proportional null (2026-12-03).

Fields: seed lists in ../../canon-ego-fields-2026-12-03/fields.json, each seed resolved to the person key with most
citing items 2000-2025 in hits.parquet (resolution written to journal-spread-seeds.csv; same rule as field_trace.py:
'p-N' is a key, a %pattern% is a case-insensitive substring of the label, a bare name is an exact label, and
'%Surname, Given%' falls back to 'Given ... Surname').
Articles: parsed-JSTOR English articles (hits.parquet), windows 2000-04 ... 2020-25 (articles end 2022).
Panel: journals with 15+ such articles in every window. Journal size = its articles in the window.
Citing article = panel article citing 1+ seed of the field. Observed: journals with 2+ citing articles, and the share
of citing articles in the top three journals. Null: the field's n citing articles assigned to panel journals by a
multinomial draw with p proportional to journal size in that window (NULL draws). z = (obs - null mean)/null sd;
p_low = share of null draws with as few or fewer journals (one-sided: fewer journals than size implies).
Output: journal-spread.csv
"""
import json, re, csv, sys, collections, numpy as np, duckdb
from pathlib import Path
OUT = Path(__file__).resolve().parent; G = '/home/jic823/historiography/build/graph'
FIELDS = json.load(open('/home/jic823/historiography/data/field-research/canon-ego-fields-2026-12-03/fields.json'))
NULL = 5000
db = duckdb.connect(); db.execute("SET memory_limit='5GB'; SET threads=4")
db.execute(f"create table h as select * from '{OUT}/hits.parquet' where year >= 2000")
db.execute(f"create table nm as select p.key, p.label, count(distinct h.item) n from '{G}/person.parquet' p join h on h.person=p.key group by all")
q = lambda s, *a: db.execute(s, a).fetchall()
def key(n):
    if re.fullmatch(r'p-\d+', n): return (q('select key,label,n from nm where key=?', n) or [None])[0]
    r = q('select key,label,n from nm where label ilike ? order by n desc limit 1', n)
    if not r and ',' in n:
        a, b = n.strip('%').split(',', 1); r = q('select key,label,n from nm where label ilike ? order by n desc limit 1', '%' + b.strip() + '%' + a.strip() + '%')
    return r[0] if r else None
WIN = ((2000, 2004), (2005, 2009), (2010, 2014), (2015, 2019), (2020, 2025))
db.execute("create table a as select distinct item, grp journal, case " + ' '.join(f"when year<={b} then {i}" for i, (a_, b) in enumerate(WIN)) + " end w from h where kind='article'")
panel = [j for (j,) in q("select journal from (select journal, w, count(*) n from a group by all) group by 1 having count(*)=5 and min(n)>=15 order by 1")]
db.execute("create table ap as select * from a where journal in (select unnest(?::varchar[]))", [panel])
size = {(j, w): n for j, w, n in q("select journal, w, count(*) from ap group by all")}
SW = csv.writer(open(OUT / 'journal-spread-seeds.csv', 'w', newline='')); SW.writerow(['field', 'seed', 'key', 'label', 'citing_items_2000_25'])
W = csv.writer(open(OUT / 'journal-spread.csv', 'w', newline=''))
W.writerow('field window citing_articles panel_journals journals_2plus null_mean null_sd z p_low top3_share top3_null_mean top3_z'.split())
rng = np.random.default_rng(0)
for f, seeds in FIELDS.items():
    ks = []
    for s in seeds:
        k = key(s); SW.writerow([f, s] + (list(k) if k else ['', '', 0]))
        if k: ks.append(k[0])
    cit = dict(q("""select w, list(journal) from (select distinct ap.item, ap.journal, ap.w from ap join h on h.item=ap.item where h.person in (select unnest(?::varchar[]))) group by 1""", ks))
    for w in range(5):
        js = cit.get(w, []); n = len(js)
        if n < 2: continue
        p = np.array([size[(j, w)] for j in panel], float); p /= p.sum()
        obs_c = collections.Counter(js); obs = sum(v >= 2 for v in obs_c.values())
        t3 = sum(sorted(obs_c.values(), reverse=True)[:3]) / n
        D = rng.multinomial(n, p, size=NULL); nj = (D >= 2).sum(1); t3n = np.sort(D, 1)[:, -3:].sum(1) / n
        W.writerow([f, f'{WIN[w][0]}-{str(WIN[w][1])[2:]}' + (' (2020-22)' if w == 4 else ''), n, len(panel), obs, round(nj.mean(), 2), round(nj.std(), 2),
                    round((obs - nj.mean()) / nj.std(), 2) if nj.std() > 0 else '', round((nj <= obs).mean(), 4),
                    round(t3, 3), round(t3n.mean(), 3), round((t3 - t3n.mean()) / t3n.std(), 2) if t3n.std() > 0 else ''])
print('panel journals', len(panel), panel)
