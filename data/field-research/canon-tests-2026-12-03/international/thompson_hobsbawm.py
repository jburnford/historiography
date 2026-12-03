"""Thompson and Hobsbawm: which book, by country and thesis year (2026-12-03). Counts only.

Theses: dissertations.csv in_analysis True, year 2000-2025, groups US, GB, CA_EN, QC, BR, FR, DE; graph thesis key
via diss-thesis:<id>; thesis citations only (cites.source contains 'thesis'). Denominator = theses of the cell
citing >= 10 keyed people (same usable rule as the rest of this folder) - the share is of usable theses, and the
count of theses citing the person at all is given too.
Works are grouped by title rules (below) applied to the graph work label, its variant titles and, for citations
that reach the work through an edition edge, the label of the edition cited (cited_as). Every work key with its
group and counts is written to th-works.csv so the grouping can be checked.
Writes th-books.csv (person x group x country x window) and th-works.csv.
"""
import csv
import re
from pathlib import Path
import duckdb

ROOT = Path('/home/jic823/historiography')
G = ROOT / 'build/graph'
DISS = ROOT / 'data/field-research/dissertation-citations-2026-10-11/dissertations.csv'
OUT = Path(__file__).resolve().parent
QC = {'laval', 'montreal', 'uqam', 'sherbrooke', 'uqtr', 'uqac', 'uqar'}
PEOPLE = {'p-380': 'E. P. Thompson', 'p-384': 'Eric Hobsbawm'}
import importlib.util
spec = importlib.util.spec_from_file_location('thr', OUT / 'th_rules.py'); thr = importlib.util.module_from_spec(spec); spec.loader.exec_module(thr)
RULES = thr.RULES
db = duckdb.connect(); db.execute("SET memory_limit='4GB'; SET threads=4")
rows = []
for i, r in enumerate(csv.DictReader(open(DISS, newline='', encoding='utf-8'))):
    if r['in_analysis'] != 'True' or r['country'] not in ('US', 'GB', 'CA', 'BR', 'FR', 'DE'):
        continue
    try:
        y = int(r['year'])
    except ValueError:
        continue
    if not 2000 <= y <= 2025:
        continue
    g = r['country'] if r['country'] != 'CA' else ('QC' if r['institution'] in QC else 'CA_EN')
    w = '2000-09' if y <= 2009 else '2010-14' if y <= 2014 else '2015-19' if y <= 2019 else '2020-25'
    rows.append((r['id'], g, w, i))
db.execute("create table d0(id varchar, grp varchar, win varchar, ord int)"); db.executemany("insert into d0 values (?,?,?,?)", rows)
db.execute(f"""create table tk as select key, substr(a, 13) id from
    (select key, unnest(anchors) a from '{G}/work.parquet' where kind='thesis') where a like 'diss-thesis:%'""")
db.execute("""create table th as select key, grp, win from (select d0.*, tk.key, row_number() over (partition by tk.key order by d0.ord) rn
    from d0 join tk using (id)) where rn=1""")
db.execute(f"""create table hp as select c."from" item, count(distinct a."from") np from '{G}/cites.parquet' c
    join '{G}/authored.parquet' a on a."to"=c."to" where c.source like '%thesis%' and c."from" in (select key from th) group by 1""")
db.execute("create table ut as select th.* from th join hp on hp.item=th.key where hp.np>=10")
den = {(g, w): n for g, w, n in db.execute("select grp, win, count(*) from ut group by 1,2").fetchall()}
db.execute(f"""create table e as select ut.key item, ut.grp, ut.win, a."from" person, c."to" wk, c.cited_as, c.edition
    from ut join '{G}/cites.parquet' c on c."from"=ut.key join '{G}/authored.parquet' a on a."to"=c."to"
    where c.source like '%thesis%' and a."from" in ('p-380','p-384')""")
wkeys = [k for (k,) in db.execute("select distinct wk from e union select distinct cited_as from e where cited_as is not null").fetchall()]
lab = {k: (l or '', v or []) for k, l, v in db.execute(f"select key, label, variant_titles from '{G}/work.parquet' where key in (select distinct wk from e union select distinct cited_as from e)").fetchall()}


def group(person, wk, cited_as):
    texts = []
    if cited_as and cited_as in lab:
        texts.append(lab[cited_as][0])
    texts.append(lab.get(wk, ('', []))[0])
    for t in texts:
        for name, rx in RULES[person]:
            if name in ('Peculiarities / other essays', 'Other'):
                continue
            if re.search(rx, t.lower()):
                return name
    for t in lab.get(wk, ('', []))[1]:
        for name, rx in RULES[person][:-1]:
            if re.search(rx, (t or '').lower()):
                return name
    return RULES[person][-1][0]


ed = db.execute("select item, grp, win, person, wk, cited_as, edition from e").fetchall()
cells, wst = {}, {}
for item, g, w, p, wk, ca, edn in ed:
    gr = group(p, wk, ca)
    for ww in (w, '2010-25' if w != '2000-09' else None):
        if ww:
            cells.setdefault((p, gr, g, ww), set()).add(item)
            cells.setdefault((p, '(any work)', g, ww), set()).add(item)
    s = wst.setdefault((p, wk, ca if edn else None, gr), {})
    s.setdefault(g, set()).add(item)
for (g, w) in list(den):
    if w != '2000-09':
        den[(g, '2010-25')] = den.get((g, '2010-25'), 0) + den[(g, w)]
GRPS = ['US', 'GB', 'CA_EN', 'QC', 'BR', 'FR', 'DE']
WINS = ['2000-09', '2010-14', '2015-19', '2020-25', '2010-25']
with open(OUT / 'th-books.csv', 'w', newline='') as f:
    wr = csv.writer(f); wr.writerow(['person', 'book_group', 'country', 'window', 'usable_theses', 'citing', 'share'])
    for p in PEOPLE:
        for gr in ['(any work)'] + [n for n, _ in RULES[p]]:
            for g in GRPS:
                for w in WINS:
                    n = den.get((g, w), 0); k = len(cells.get((p, gr, g, w), ()))
                    wr.writerow([PEOPLE[p], gr, g, w, n, k, round(k / n, 4) if n else ''])
with open(OUT / 'th-works.csv', 'w', newline='') as f:
    wr = csv.writer(f); wr.writerow(['person', 'book_group', 'work', 'work_label', 'via_edition_cited_as', 'cited_as_label', 'theses_total'] + GRPS)
    for (p, wk, ca, gr), s in sorted(wst.items(), key=lambda x: -sum(len(v) for v in x[1].values())):
        wr.writerow([PEOPLE[p], gr, wk, lab.get(wk, ('',))[0][:90], ca or '', lab.get(ca, ('',))[0][:90] if ca else '',
                     len(set().union(*s.values()))] + [len(s.get(g, ())) for g in GRPS])
print('den', sorted(den.items()))
