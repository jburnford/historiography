"""Historian-name books L3 (2026-12-03), spark side: metadata of the 8,212 books the OpenAlex run confirmed by the dated-C2
rule (data/identifiers/historian-books-openalex-2026-12-02/classified.csv.gz), from the historian-books probe's
work.duckdb (read only) and the Crossref authors Parquet. Same output as ../historian-name-books-2026-12-02/
extract_spark.py, selected by representative DOI instead of cluster id. Metadata only.

    python -I extract_spark.py PROBE_OUT/work.duckdb dois.txt OUT
"""
import sys
from pathlib import Path
import duckdb
W, DL, OUT = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3])
OUT.mkdir(parents=True, exist_ok=True)
CR = '/mnt/data/jic823/crossref-2026-parquet'
c = duckdb.connect()
c.execute(f"SET threads=8; SET memory_limit='12GB'; SET temp_directory='{OUT}/_tmp'")
c.execute(f"ATTACH '{W}' AS w (READ_ONLY)")
c.execute('CREATE TABLE want(doi VARCHAR)')
c.executemany('INSERT INTO want VALUES (?)', [(x.lower(),) for x in DL.read_text().split()])
c.execute("CREATE TABLE b AS SELECT b.* FROM w.bk b JOIN want ON want.doi = lower(b.rep)")
c.execute("CREATE TABLE cl AS SELECT DISTINCT cluster FROM b")
print('wanted', c.execute('SELECT count(*) FROM want').fetchone(), 'found', c.execute('SELECT count(*) FROM b').fetchone())
c.execute(f"""COPY (SELECT cluster, rep, year, array_to_string(list_sort(dois), ';') dois,
                    array_to_string(list_sort(coalesce(isbns, [])), ';') isbns FROM b ORDER BY 1)
             TO '{OUT}/books.csv.gz' (HEADER, COMPRESSION gzip)""")
c.execute(f"""COPY (SELECT r.cluster, r.doi, r.type, r.title, r.subtitle, r.publisher, r.year
                    FROM w.rec r SEMI JOIN cl USING (cluster) ORDER BY 1, 2)
             TO '{OUT}/records.csv.gz' (HEADER, COMPRESSION gzip)""")
c.execute("CREATE TABLE d AS SELECT DISTINCT r.cluster, r.doi FROM w.rec r SEMI JOIN cl USING (cluster)")
c.execute(f"""COPY (SELECT d.cluster, a.doi, a.role, a.seq, a.given, a.family, a.name, a.orcid, a.affiliation
                    FROM read_parquet('{CR}/authors/*.parquet') a JOIN d ON d.doi = a.doi
                    WHERE a.role IN ('author', 'editor') ORDER BY 1, 2, 3, 4)
             TO '{OUT}/contributors.csv.gz' (HEADER, COMPRESSION gzip)""")
for t in ('books', 'records', 'contributors'):
    print(t, c.execute(f"SELECT count(*) FROM '{OUT}/{t}.csv.gz'").fetchone())
