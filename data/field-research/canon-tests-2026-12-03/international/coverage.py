"""Coverage by country, theses 2010-2025 (2026-12-03). Counts only. Writes coverage.csv, coverage-years.csv.

Per group (US, GB, CA_EN, QC, BR, FR, DE, MX, SE):
  csv_theses     dissertations.csv rows, in_analysis True, year 2010-2025
  graph_theses   ... with a graph thesis key (anchor diss-thesis:<id>)
  usable10/25    ... citing >= 10 / >= 25 distinct keyed people (thesis citations only)
  bib            mean printed bibliography entries (dissertations.csv)
  corpus         mean cited corpus works (dissertations.csv cited_works_in_graph)
  graph_works    mean cited graph works (cites.source contains 'thesis')
  keyed_share    keyed cited works / cited graph works, pooled over citations (keyed = has AUTHORED person)
  people         mean distinct keyed people per thesis (graph theses; and usable10 theses)
  edition_share  share of thesis citation edges that reach a work through an edition/translation edge
Year distribution: usable10 theses by 2010-14, 2015-19, 2020-25.
"""
import csv
from pathlib import Path
import duckdb

ROOT = Path('/home/jic823/historiography')
DISS = ROOT / 'data/field-research/dissertation-citations-2026-10-11/dissertations.csv'
OUT = Path(__file__).resolve().parent
QC = {'laval', 'montreal', 'uqam', 'sherbrooke', 'uqtr', 'uqac', 'uqar'}
db = duckdb.connect(); db.execute("SET memory_limit='4GB'; SET threads=4")
n_csv = {}
for r in csv.DictReader(open(DISS, newline='', encoding='utf-8')):
    try:
        y = int(r['year'])
    except ValueError:
        continue
    if r['in_analysis'] != 'True' or not 2010 <= y <= 2025:
        continue
    g = r['country']
    if g == 'CA':
        g = 'QC' if r['institution'] in QC else 'CA_EN'
    n_csv[g] = n_csv.get(g, 0) + 1
T = f"'{OUT}/theses.parquet'"
rows = db.execute(f"""select grp, count(*), sum((n_people>=10)::int), sum((n_people>=25)::int),
    avg(bib), avg(corpus_n), sum(corpus_n)/sum(bib), avg(n_graph_works), sum(n_graph_works)/sum(corpus_n),
    sum(n_keyed_works)/sum(n_graph_works), avg(n_people), avg(n_people) filter (where n_people>=10),
    median(n_people) filter (where n_people>=10), sum(n_edition_cites)/sum(n_graph_works),
    avg(n_graph_works) filter (where n_people>=10), avg(bib) filter (where n_people>=10)
    from {T} group by 1 order by 1""").fetchall()
cols = ['group', 'csv_theses', 'graph_theses', 'usable10', 'usable25', 'mean_bib', 'mean_corpus_works', 'corpus_over_bib',
        'mean_graph_works', 'graph_over_corpus', 'keyed_share', 'mean_people_all', 'mean_people_usable', 'median_people_usable',
        'edition_share', 'mean_graph_works_usable', 'mean_bib_usable']
with open(OUT / 'coverage.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(cols)
    for r in rows:
        out = [r[0], n_csv.get(r[0], 0)] + [round(x, 3) if isinstance(x, float) else x for x in r[1:]]
        w.writerow(out); print(out)
with open(OUT / 'coverage-years.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['group', 'window', 'usable10', 'mean_people'])
    for r in db.execute(f"""select grp, case when year<=2014 then '2010-14' when year<=2019 then '2015-19' else '2020-25' end,
            count(*), round(avg(n_people),1) from {T} where n_people>=10 group by all order by all""").fetchall():
        w.writerow(r); print(r)
