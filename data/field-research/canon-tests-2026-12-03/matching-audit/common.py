"""Shared loaders for the wave-specific matching audit (2026-12-03). Counts and citation edges only.

Thesis sample: dissertations.csv rows with in_analysis True, country US or GB, or CA outside Quebec
(laval, montreal, uqam, sherbrooke, uqtr, uqac, uqar excluded), year (dissertations.csv) in 2000-04, 2010-14
or 2020-25, and a graph thesis work carrying the anchor diss-thesis:<id>. One id per graph key (a key that
holds two deposit ids keeps the first id in file order).
"""
import csv
import os
for _v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ.setdefault(_v, '4')
import duckdb
from pathlib import Path

ROOT = Path('/home/jic823/historiography')
G = ROOT / 'build/graph'
CORPUS = ROOT / 'data/field-research/dissertation-citations-2026-10-11'
OUT = Path(__file__).resolve().parent
QC = {'laval', 'montreal', 'uqam', 'sherbrooke', 'uqtr', 'uqac', 'uqar'}
WIN = {'2000-04': (2000, 2004), '2010-14': (2010, 2014), '2020-25': (2020, 2025)}
COUNTRIES = ('CA', 'GB', 'US')


def win_of(y):
    for k, (a, b) in WIN.items():
        if a <= y <= b:
            return k
    return None


def connect():
    db = duckdb.connect()
    db.execute("SET memory_limit='4GB'; SET threads=4")
    return db


def load_theses(db):
    """creates table th(id, key, country, win, bib, corpus_n) and returns it as a list of tuples"""
    rows = []
    for r in csv.DictReader(open(CORPUS / 'dissertations.csv', newline='', encoding='utf-8')):
        if r['in_analysis'] != 'True':
            continue
        if not (r['country'] in ('US', 'GB') or (r['country'] == 'CA' and r['institution'] not in QC)):
            continue
        try:
            w = win_of(int(r['year']))
        except ValueError:
            continue
        if w:
            rows.append((r['id'], r['country'], w, int(r['bibliography_entries'] or 0), int(r['cited_works_in_graph'] or 0)))
    db.execute("create or replace temp table d0(id varchar, country varchar, win varchar, bib int, corpus_n int, ord int)")
    db.executemany("insert into d0 values (?,?,?,?,?,?)", [r + (i,) for i, r in enumerate(rows)])
    db.execute(f"""create or replace temp table tk as select key, substr(a, 13) id from
        (select key, unnest(anchors) a from '{G}/work.parquet' where kind='thesis') where a like 'diss-thesis:%'""")
    db.execute("""create or replace temp table th as
        select id, key, country, win, bib, corpus_n from (
          select d0.*, tk.key, row_number() over (partition by tk.key order by d0.ord) rn
          from d0 join tk using (id)) where rn = 1""")
    return db.execute("select id, key, country, win, bib, corpus_n from th").fetchall()
