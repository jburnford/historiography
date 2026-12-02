"""Historian-books probe (2026-12-02), local side: export person / title metadata from the 2026-11-27 build Parquet
(read-only; no explorer lock, DuckDB 3 GB / 2 threads) for the spark join. Metadata only.

    python3 export_local.py OUTDIR

- persons.parquet   key, label, role, confidence, gk (first given|family), ik (initial|family), init_only, orcids,
                    birth, death, phd_year
- affils.parquet    key -> institution label (all affiliated_with rows)
- ptitles.parquet   key -> title of an AUTHORED / EDITED work before 2016 (historian-role keys only)
- gtitles.parquet   label, year of graph book / other work nodes (the twin check of crossref_recent_books_table.py)
"""
import re
import sys
import unicodedata
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[3]
G = ROOT / 'build/graph'
out = Path(sys.argv[1])
out.mkdir(parents=True, exist_ok=True)
c = duckdb.connect()
c.execute("SET memory_limit='3GB'; SET threads=2")

SUFFIX = {'jr', 'sr', 'ii', 'iii', 'iv'}


def fold(s):
    s = unicodedata.normalize('NFKD', s or '').encode('ascii', 'ignore').decode().lower()
    return ' '.join(re.sub(r"[^a-z\- ]+", ' ', s.replace('.', ' ').replace("'", '')).split())


def split_label(label):
    """'Family, Given, 1950-' / 'Family, E. B. (Edward Bouverie)' / 'Given Family' -> (given tokens, family token)"""
    label = (label or '').strip()
    m = re.search(r'\(([^)]*[A-Za-z]{2,}[^)]*)\)', label)
    if ',' in label:
        fam, rest = label.split(',', 1)
        given = m.group(1) if m else rest.split(',')[0]
        g, f = fold(given).split(), fold(fam).split()
    else:
        w = [x for x in fold(re.sub(r'\(.*?\)', '', label)).split() if x not in SUFFIX]
        g, f = w[:-1], w[-1:]
    f = [x for x in f if x not in SUFFIX]
    if not g or not f:
        return None
    return g, f[-1]


def keys(label):
    s = split_label(label)
    if not s:
        return None, None, None
    g, f = s
    first = g[0]
    if len(first) == 1:                                   # initial only ('E. P. Thompson')
        return None, f'{first}|{f}', True
    return f'{first}|{f}', f'{first[0]}|{f}', False


c.create_function('gk', lambda x: keys(x)[0], ['VARCHAR'], 'VARCHAR', null_handling='special')
c.create_function('ik', lambda x: keys(x)[1], ['VARCHAR'], 'VARCHAR', null_handling='special')
c.create_function('io', lambda x: keys(x)[2], ['VARCHAR'], 'BOOLEAN', null_handling='special')
c.execute(f"""COPY (
  WITH r AS (SELECT key, role, confidence FROM read_csv('{ROOT}/data/person-facts/person-roles.csv.gz')),
  ly AS (SELECT key, try_cast(birth AS INT) AS birth, try_cast(death AS INT) AS death
         FROM read_csv('{ROOT}/data/person-facts/life-years.csv.gz', all_varchar=true)),
  th AS (SELECT a."from" AS key, min(w.year) AS phd_year FROM '{G}/authored.parquet' a JOIN '{G}/work.parquet' w ON w.key = a."to"
         WHERE w.kind = 'thesis' GROUP BY 1)
  SELECT p.key, p.label, coalesce(r.role, 'unknown') AS role, r.confidence, gk(p.label) AS gk, ik(p.label) AS ik, io(p.label) AS init_only,
         list_filter(list_transform(p.anchors, x -> CASE WHEN x LIKE 'orcid:%' THEN lower(substr(x, 7)) END), x -> x IS NOT NULL) AS orcids,
         ly.birth, ly.death, th.phd_year
  FROM '{G}/person.parquet' p LEFT JOIN r USING (key) LEFT JOIN ly USING (key) LEFT JOIN th USING (key)
) TO '{out}/persons.parquet' (FORMAT parquet)""")
c.execute(f"""COPY (SELECT DISTINCT a."from" AS key, i.label AS inst FROM '{G}/affiliated_with.parquet' a JOIN '{G}/institution.parquet' i
             ON i.key = a."to" WHERE i.label IS NOT NULL) TO '{out}/affils.parquet' (FORMAT parquet)""")
c.execute(f"""COPY (
  WITH h AS (SELECT key FROM read_csv('{ROOT}/data/person-facts/person-roles.csv.gz') WHERE role = 'historian'),
  e AS (SELECT "from" AS key, "to" AS w FROM '{G}/authored.parquet' UNION SELECT "from", "to" FROM '{G}/edited.parquet')
  SELECT DISTINCT e.key, w.label AS title FROM e JOIN h USING (key) JOIN '{G}/work.parquet' w ON w.key = e.w
  WHERE w.label IS NOT NULL AND (w.year IS NULL OR w.year < 2016) AND w.kind <> 'review'
) TO '{out}/ptitles.parquet' (FORMAT parquet)""")
# the 2026-11-27 build already holds last week's 11,337 recent-books nodes: they are not twins of themselves
c.execute(f"CREATE TEMP TABLE own AS SELECT doi AS key FROM read_csv('{ROOT}/data/graph/crossref-recent-books.csv.gz', all_varchar=true)")
c.execute(f"""COPY (SELECT label, year FROM '{G}/work.parquet' WHERE kind IN ('book', 'other') AND label IS NOT NULL
             AND key NOT IN (SELECT key FROM own)) TO '{out}/gtitles.parquet' (FORMAT parquet)""")
# DOIs on work nodes of the current build (not last week's layer): the 11-26 DOI drop, brought up to date
c.execute(f"""COPY (SELECT DISTINCT lower(substr(a, 5)) AS doi FROM (SELECT key, unnest(anchors) AS a FROM '{G}/work.parquet')
             WHERE a LIKE 'doi:%' AND key NOT IN (SELECT key FROM own)) TO '{out}/curdois.parquet' (FORMAT parquet)""")
for t in ('persons', 'affils', 'ptitles', 'gtitles', 'curdois'):
    print(t, c.execute(f"SELECT count(*) FROM '{out}/{t}.parquet'").fetchone()[0])
print(c.execute(f"""SELECT role, count(*), count(gk), count(*) FILTER (WHERE init_only), count(*) FILTER (WHERE ik IS NULL)
                    FROM '{out}/persons.parquet' GROUP BY 1 ORDER BY 1""").fetchall())
print(c.execute(f"SELECT label, gk, ik FROM '{out}/persons.parquet' USING SAMPLE 12").fetchall())
