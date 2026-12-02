"""Historian-books probe (2026-12-02), spark side. COUNTING ONLY: nothing goes to data/graph or the key log.

Question: of the Crossref book / monograph / edited-book records of 2016-2026 (one node per book, the clustering and
graph / pre-2016 drops of crossref-recent-books-2026-11-26), how many print an author or editor whose name is that of a
historian-role person key, how safe is the name, and what evidence backs the pair?

    python -I probe_spark.py RECENT_BOOKS_OUT IN OUT

RECENT_BOOKS_OUT = .../recent-books-2026-11-26/out (books.parquet, records.parquet);
IN  = persons / affils / ptitles / gtitles .parquet (export_local.py), graph-dois + books .parquet of 2026-11-26 (in/),
      lastweek-dois.txt (DOIs, representative + alternates, of the 11,337 written books);
OUT = pairs.csv.gz (book x printed name x historian-role key, with evidence), work.duckdb (tables, incl. con1 =
      every printed name; names.csv.gz was exported from it for analyse.py).

Name rule here (loose, tightened in analyse.py): folded last word of the family name + full first given name. A given name that is an initial only,
on either side, is the weaker 'initial' class. No nickname table: 'Bill' never meets 'William'.
"""
import csv
import gzip
import html
import re
import sys
import time
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

import duckdb

T0 = time.time()
RB, IN, OUT = (Path(x) for x in sys.argv[1:4])
OUT.mkdir(parents=True, exist_ok=True)
CR = '/mnt/data/jic823/crossref-2026-parquet'
ARTICLES = {'the', 'a', 'an', 'le', 'la', 'les', 'l', 'der', 'die', 'das', 'el', 'il', 'lo', 'los', 'las', 'un', 'une'}
STOP = set("""about after against among and between beyond during from into over since through towards under until
upon with within without their there these those which where while other first second third volume volumes edition
history histories historical histoire historia geschichte storia studies study essays essay introduction handbook
companion world worlds century centuries modern early late new life lives age ages making politics political social
culture cultural society societies power state states nation national global international european america american
british english french german britain europe""".split())
RARE_DF = 30          # a title word is rare if at most this many 2016+ Crossref book titles use it


def log(*a):
    print(f'[{time.time() - T0:7.0f}s]', *a, flush=True)


def title_key(t):
    t = re.sub(r"['’‘ʼ]", '', t or '')
    t = re.sub(r'\s*&\s*', ' and ', t)
    t = unicodedata.normalize('NFKD', t).encode('ascii', 'ignore').decode().lower()
    w = re.sub(r'[^a-z0-9 ]+', ' ', t).split()
    while w and w[0] in ARTICLES:
        w = w[1:]
    return ' '.join(w[:10])


def ctitle(t):
    return ' '.join(re.sub(r'<[^>]+>', ' ', html.unescape(t or '')).split())


def mainpart(t):
    return re.split(r'\s*[:;/]\s*|\s+[-–—]\s+|\.\s+', t or '')[0]


def fold(s):
    return ' '.join(re.sub(r'[^a-z0-9 ]+', ' ', unicodedata.normalize('NFKD', s or '').encode('ascii', 'ignore').decode().lower()).split())


def words(t):
    return {w for w in fold(ctitle(t)).split() if len(w) >= 5 and not w.isdigit() and w not in STOP}


# SQL name fold = export_local.fold: strip accents, drop non-ASCII, '.' -> ' ', drop apostrophes, others -> ' '
def sqlfold(x):
    return (f"""trim(regexp_replace(regexp_replace(replace(replace(regexp_replace(strip_accents(lower(coalesce({x}, ''))),
               '[^\\x00-\\x7f]', '', 'g'), '.', ' '), '''', ''), '[^a-z\\- ]+', ' ', 'g'), '\\s+', ' ', 'g'))""")


GIV = f"split_part({sqlfold('given')}, ' ', 1)"
FAM = f"list_filter(string_split({sqlfold('family')}, ' '), lambda x: x NOT IN ('jr', 'sr', 'ii', 'iii', 'iv', ''))[-1]"

c = duckdb.connect(str(OUT / 'work.duckdb'))
c.execute(f"SET threads=12; SET memory_limit='40GB'; SET temp_directory='{OUT}/_tmp'; SET max_temp_directory_size='20GB'")
c.execute("SET preserve_insertion_order=false")

# ---- 1. candidate books (last week's clusters, not excluded) and the local twin check ----
c.execute(f"CREATE OR REPLACE TABLE cb AS SELECT cluster, rep, dois, year, isbns FROM '{RB}/books.parquet' WHERE excluded IS NULL")
c.execute(f"CREATE OR REPLACE TABLE rec AS SELECT r.* FROM '{RB}/records.parquet' r SEMI JOIN cb USING (cluster)")
log('candidate books', c.execute('SELECT count(*) FROM cb').fetchone(), 'records', c.execute('SELECT count(*) FROM rec').fetchone())
gt, gf = defaultdict(set), set()
for lab, y in c.execute(f"SELECT label, year FROM '{IN}/gtitles.parquet'").fetchall():
    t = lab.split(' / ')[0]
    if y is not None and y >= 2014:
        gt[title_key(mainpart(t))].add(y)
    fk = title_key(t)
    if len(fk.split()) >= 5:
        gf.add(fk)
twins = []
reps = c.execute('SELECT b.cluster, b.year, r.title, r.subtitle FROM cb b JOIN rec r ON r.doi = b.rep').fetchall()
for cl, y, t, sub in reps:
    t, sub = ctitle(t), ctitle(sub)
    mk = title_key(mainpart(t))
    fk = title_key(t + ' ' + sub) if sub and not t.lower().startswith(sub.lower()) else title_key(t)
    if (mk and any(abs(g - y) <= 1 for g in gt.get(mk, ()))) or fk in gf:
        twins.append(cl)
del gt, gf
c.execute('CREATE OR REPLACE TABLE twin(cluster BIGINT)')
c.executemany('INSERT INTO twin VALUES (?)', [(x,) for x in twins])
c.execute(f"""INSERT INTO twin SELECT DISTINCT cluster FROM (SELECT cluster, lower(unnest(dois)) AS doi FROM cb)
             SEMI JOIN '{IN}/curdois.parquet' USING (doi) WHERE cluster NOT IN (SELECT cluster FROM twin)""")
log('plus books with a DOI on a node of the current build (11-27)', c.execute('SELECT count(*) FROM twin').fetchone()[0] - len(twins))
c.execute('CREATE OR REPLACE TABLE bk AS SELECT * FROM cb ANTI JOIN twin USING (cluster)')
log('graph title twins', len(twins), 'books left', c.execute('SELECT count(*) FROM bk').fetchone())

# ---- 2. contributors of every record of those books ----
c.execute(f"""CREATE OR REPLACE TABLE con AS
  SELECT r.cluster, a.doi, a.role, a.given, a.family, a.orcid, a.affiliation, {GIV} AS g1, {FAM} AS fam
  FROM read_parquet('{CR}/authors/*.parquet') a JOIN (SELECT doi, cluster FROM rec) r ON r.doi = a.doi
  WHERE a.role IN ('author', 'editor') AND a.family IS NOT NULL
    AND r.cluster IN (SELECT cluster FROM bk)""")
c.execute("""CREATE OR REPLACE TABLE con1 AS
  SELECT cluster, role AS crole, g1, fam, length(g1) = 1 AS cinit, any_value(given) given, any_value(family) family,
         list(DISTINCT regexp_extract(lower(orcid), '([0-9x]{4}-[0-9x]{4}-[0-9x]{4}-[0-9x]{4})', 1)) FILTER (WHERE orcid IS NOT NULL) orcids,
         list(DISTINCT affiliation) FILTER (WHERE affiliation IS NOT NULL) affs
  FROM con WHERE fam IS NOT NULL AND length(fam) > 1 AND g1 <> '' GROUP BY cluster, crole, g1, fam""")
log('contributor names (book x role x name)', c.execute('SELECT count(*) FROM con1').fetchone())

# ---- 3. the person-key name index ----
c.execute(f"CREATE OR REPLACE TABLE per AS SELECT * FROM '{IN}/persons.parquet'")
c.execute("""CREATE OR REPLACE TABLE gidx AS SELECT gk, count(*) n_all, count(*) FILTER (WHERE role = 'historian') n_hist
             FROM per WHERE gk IS NOT NULL GROUP BY 1""")
c.execute("""CREATE OR REPLACE TABLE iidx AS SELECT ik, count(*) n_all, count(*) FILTER (WHERE role = 'historian') n_hist
             FROM per WHERE ik IS NOT NULL GROUP BY 1""")
# full pairs: full given on the record = full first given of the key
c.execute("""CREATE OR REPLACE TABLE pf AS
  SELECT n.*, 'full' AS nclass, p.key, p.role, p.confidence, g.n_all, g.n_hist
  FROM con1 n JOIN per p ON p.gk = n.g1 || '|' || n.fam JOIN gidx g ON g.gk = p.gk WHERE NOT n.cinit""")
# initial pairs: an initial on the record, or a key known only by an initial; same initial + family
c.execute("""CREATE OR REPLACE TABLE pi AS
  SELECT n.*, 'initial' AS nclass, p.key, p.role, p.confidence, i.n_all, i.n_hist
  FROM con1 n JOIN per p ON p.ik = substr(n.g1, 1, 1) || '|' || n.fam JOIN iidx i ON i.ik = p.ik
  WHERE n.cinit OR (p.init_only AND p.gk IS NULL)""")
c.execute('CREATE OR REPLACE TABLE pairs AS SELECT * FROM pf UNION ALL BY NAME SELECT * FROM pi')
log('pairs', c.execute('SELECT nclass, role, count(*) FROM pairs GROUP BY ALL ORDER BY ALL').fetchall())

# ---- 4. how common the name is in Crossref 2016+ (all types): works and distinct ORCIDs per name ----
c.execute("CREATE OR REPLACE TABLE hn AS SELECT DISTINCT g1, fam, nclass FROM pairs WHERE role = 'historian'")
c.execute("CREATE OR REPLACE TABLE hfam AS SELECT DISTINCT fam FROM hn")
c.execute(f"""CREATE OR REPLACE TABLE aw AS
  SELECT a.doi, {GIV} AS g1, f.fam, regexp_extract(lower(a.orcid), '([0-9x]{{4}}-[0-9x]{{4}}-[0-9x]{{4}}-[0-9x]{{4}})', 1) orcid
  FROM read_parquet('{CR}/authors/*.parquet') a JOIN hfam f ON f.fam = {FAM}""")
log('author rows on a matched family name', c.execute('SELECT count(*) FROM aw').fetchone())
c.execute(f"""CREATE OR REPLACE TABLE aw16 AS SELECT a.* FROM aw a
  JOIN (SELECT doi FROM read_parquet('{CR}/works/*.parquet') WHERE year >= 2016) w USING (doi)""")
c.execute("""CREATE OR REPLACE TABLE common AS
  SELECT h.g1, h.fam, h.nclass, count(DISTINCT a.doi) n_works16, count(DISTINCT nullif(a.orcid, '')) n_orcids16
  FROM hn h JOIN aw16 a ON a.fam = h.fam AND (CASE WHEN h.nclass = 'full' THEN a.g1 = h.g1 ELSE substr(a.g1, 1, 1) = substr(h.g1, 1, 1) END)
  GROUP BY ALL""")
log('names with a commonness count', c.execute('SELECT count(*) FROM common').fetchone())

# ---- 5. evidence (historian-role pairs only) ----
# publishers of keyed graph books 2005-2016 (Crossref publisher of their DOIs)
c.execute(f"""CREATE OR REPLACE TABLE gpub AS
  SELECT lower(trim(w.publisher)) pub, count(DISTINCT d.key) n FROM '{IN}/graph-dois.parquet' d
  JOIN '{IN}/books.parquet' b ON b.key = d.key AND b.resolution <> 'unkeyed'
  JOIN read_parquet('{CR}/works/*.parquet') w ON lower(w.doi) = d.doi
  WHERE d.kind = 'book' AND w.year BETWEEN 2005 AND 2016 AND w.publisher IS NOT NULL GROUP BY 1 ORDER BY 2 DESC""")
top = [r[0] for r in c.execute('SELECT pub FROM gpub ORDER BY n DESC LIMIT 50').fetchall()]
log('top publishers of keyed graph books 2005-2016', c.execute('SELECT * FROM gpub ORDER BY n DESC LIMIT 50').fetchall())
hp = c.execute("""SELECT p.cluster, p.crole, p.g1, p.fam, p.nclass, p.given, p.family, p.orcids, p.affs, p.key, p.confidence,
                         p.n_all, p.n_hist FROM pairs p WHERE p.role = 'historian'""").fetchall()
hkeys = {r[9] for r in hp}
c.execute('CREATE OR REPLACE TABLE hk(key VARCHAR)')
c.executemany('INSERT INTO hk VALUES (?)', [(k,) for k in hkeys])
pinfo = {k: (o, b, d, ph) for k, o, b, d, ph in c.execute(
    'SELECT key, orcids, birth, death, phd_year FROM per SEMI JOIN hk USING (key)').fetchall()}
insts = defaultdict(set)
for k, i in c.execute(f"SELECT key, inst FROM '{IN}/affils.parquet' SEMI JOIN hk USING (key)").fetchall():
    f = fold(i)
    if len(f) >= 6:
        insts[k].add(f)
ptw = defaultdict(set)
for k, t in c.execute(f"SELECT key, title FROM '{IN}/ptitles.parquet' SEMI JOIN hk USING (key)").fetchall():
    ptw[k] |= words(t)
# book metadata (representative record) + rare words over all 2016+ Crossref book records
binfo = {cl: (y, t, s, pub, typ, rep) for cl, y, t, s, pub, typ, rep in c.execute(
    """SELECT b.cluster, b.year, r.title, r.subtitle, r.publisher, r.type, b.rep FROM bk b JOIN rec r ON r.doi = b.rep
       WHERE b.cluster IN (SELECT DISTINCT cluster FROM pairs)""").fetchall()}
df = Counter()
for t, s in c.execute(f"SELECT title, subtitle FROM '{RB}/records.parquet'").fetchall():
    df.update(words((t or '') + ' ' + (s or '')))
lw = set(Path(IN / 'lastweek-dois.txt').read_text().split())
bdois = defaultdict(list)
for cl, ds in c.execute('SELECT cluster, dois FROM bk WHERE cluster IN (SELECT DISTINCT cluster FROM pairs)').fetchall():
    bdois[cl] = [d.lower() for d in ds]
common = {(g, f, n): (w, o) for g, f, n, w, o in c.execute('SELECT * FROM common').fetchall()}
log('evidence inputs ready', len(hp), 'historian pairs')

out = []
for cl, crole, g1, fam, ncl, given, family, orcids, affs, key, conf, n_all, n_hist in hp:
    y, t, s, pub, typ, rep = binfo[cl]
    o, b, d, ph = pinfo[key]
    ev_orcid = bool(set(orcids or []) & set(o or []))
    orcid_other = bool(orcids) and not ev_orcid           # an ORCID on the record that is not the key's
    fa = [fold(a) for a in (affs or [])]
    ev_aff = any(i in a for i in insts.get(key, ()) for a in fa)
    bounds = []
    if ph is not None:
        bounds.append(y >= ph - 5)
    if d is not None:
        bounds.append(y <= d)
    if b is not None:
        bounds.append(y >= b + 22)
    career = 'unknown' if not bounds else ('ok' if all(bounds) else 'out')
    ev_pub = (pub or '').strip().lower() in top
    shared = sorted(w for w in words((t or '') + ' ' + (s or '')) & ptw.get(key, set()) if df[w] <= RARE_DF)
    w16, o16 = common.get((g1, fam, ncl), (0, 0))
    out.append(dict(cluster=cl, doi=rep, year=y, title=ctitle(t), subtitle=ctitle(s), publisher=pub, type=typ,
                    crole=crole, printed=f'{given} {family}', nclass=ncl, key=key, confidence=conf, n_all=n_all,
                    n_hist=n_hist, ev_orcid=ev_orcid, orcid_other=orcid_other, ev_aff=ev_aff, career=career,
                    ev_pub=ev_pub, rare_words=';'.join(shared), works16=w16, orcids16=o16,
                    lastweek=any(x in lw for x in bdois[cl])))
cols = list(out[0])
with gzip.open(OUT / 'pairs.csv.gz', 'wt', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, cols)
    w.writeheader()
    w.writerows(out)
# books where a name matches only other-role keys (no historian-role key): counted, not listed
log('books whose names match only non-historian keys', c.execute("""
  SELECT nclass, count(DISTINCT cluster) FROM pairs p WHERE NOT EXISTS (SELECT 1 FROM pairs q WHERE q.cluster = p.cluster AND q.role = 'historian')
  GROUP BY 1""").fetchall())
log('books by year (candidates after twins)', c.execute('SELECT year, count(*) FROM bk GROUP BY 1 ORDER BY 1').fetchall())
log('done', len(out))
