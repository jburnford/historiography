"""How do corpus work ids (W:<surname>|<title>) relate to graph work keys? Build and verify a crosswalk.

Finding (checked, not assumed): graph work.anchors carry corpus ids only for 116 compilation works
('corpus:W:...'). The link lives in the crosswalk files the build reads (scripts/export_citations.py and
scripts/export_cited_works.py): key-log crosswalks (work_id -> key) and the two-layer matchers (work_id -> LCCN /
DOI / OpenAlex id / canonical of a translation). This script unions every candidate id a corpus work has,
resolves each candidate to a graph work key (the key itself, or the work whose anchors hold that id), and then
verifies each (sample thesis, corpus work) pair: the pair is 'verified' when the graph has a CITES edge from the
thesis to one of the work's candidate keys.

Writes crosswalk-verified.parquet (id, work_id, gkey) for the sample theses and crosswalk-report.json.
"""
import glob
import json
from common import G, CORPUS, OUT, ROOT, connect, load_theses

db = connect()
load_theses(db)
I = ROOT / 'data/identifiers'
db.execute(f"create temp table sc as select dissertation_id id, work_id from read_csv('{CORPUS}/strict-citations.csv.gz', all_varchar=true) where dissertation_id in (select id from th)")
db.execute("create temp table want as select distinct work_id from sc")
parts = []
for f in sorted(glob.glob(str(I / 'cited-works-2026-11-0*/crosswalk.csv.gz')) + glob.glob(str(I / 'cited-articles-*/crosswalk.csv.gz'))
                + glob.glob(str(I / 'cited-own-works-*/crosswalk.csv.gz'))):
    parts.append(f"select work_id, key cand, 'keylog' route from read_csv('{f}', all_varchar=true)")
lc = I / 'cited-works-lc-full-2026-11-10/crosswalk.csv.gz'
parts.append(f"select work_id, 'lccn:' || unnest(string_split(lccns, ';')) cand, 'lc' route from read_csv('{lc}', all_varchar=true)")
oa = I / 'cited-works-openalex-2026-11-10/crosswalk.csv.gz'
parts.append(f"select work_id, 'doi:' || lower(doi) cand, 'openalex' route from read_csv('{oa}', all_varchar=true) where doi is not null and doi<>''")
parts.append(f"select work_id, 'openalex:' || openalex_id cand, 'openalex' route from read_csv('{oa}', all_varchar=true) where openalex_id is not null")
for d, r in (('cited-works-crossref-2026-11-10', 'crossref'), ('cited-works-crossref-meta-2026-11-11', 'crossref-meta')):
    parts.append(f"select work_id, 'doi:' || lower(doi) cand, '{r}' route from read_csv('{I / d / 'crosswalk.csv.gz'}', all_varchar=true) where doi is not null and doi<>''")
jm = I / 'cited-works-journal-meta-2026-11-11/crosswalk.csv.gz'
parts.append(f"select work_id, id cand, 'journal-meta' route from read_csv('{jm}', all_varchar=true) where id is not null")
rb = I / 'cited-works-recent-books-2026-11-12/crosswalk.csv.gz'
parts.append(f"select work_id, id cand, 'recent-books' route from read_csv('{rb}', all_varchar=true) where id is not null")
parts.append(f"select work_id, unnest(string_split(alias_ids, ';')) cand, 'recent-books' route from read_csv('{rb}', all_varchar=true) where alias_ids is not null and alias_ids<>''")
tr = I / 'cited-works-translations-2026-11-11/crosswalk.csv.gz'
parts.append(f"select work_id, canonical_id cand, 'translation' route from read_csv('{tr}', all_varchar=true) where canonical_id is not null")
parts.append("select work_id, 'corpus:' || work_id cand, 'compilation' route from want")
db.execute("create temp table cand as select distinct c.work_id, c.cand, c.route from (" + " union all ".join(parts) + ") c join want using (work_id)")
# resolve a candidate id to a graph work key: the key itself, else the work holding it as an anchor
db.execute(f"create temp table wk as select key from '{G}/work.parquet'")
db.execute(f"""create temp table anc as select a, min(key) as key from (select key, unnest(anchors) a from '{G}/work.parquet')
               where a in (select cand from cand) group by a""")
db.execute("""create temp table res as select c.work_id, c.route, c.cand, coalesce(wk.key, anc.key) gkey
              from cand c left join wk on wk.key=c.cand left join anc on anc.a=c.cand""")
db.execute(f"""create temp table tc as select th.id, c."to" gkey from '{G}/cites.parquet' c join th on th.key=c."from" """)
db.execute("""create temp table ver as select distinct sc.id, sc.work_id, r.gkey from sc join res r using (work_id)
              join tc on tc.id=sc.id and tc.gkey=r.gkey""")
rep = {}
q = lambda s: db.execute(s).fetchone()
rep['sample_theses'] = q("select count(*) from th")[0]
rep['corpus_citations (thesis, corpus work)'] = q("select count(*) from sc")[0]
rep['corpus_works_cited'] = q("select count(*) from want")[0]
rep['corpus_works_with_any_candidate_id'] = q("select count(distinct work_id) from cand where route<>'compilation'")[0]
rep['candidates_resolving_to_a_graph_work'] = q("select count(*) from res where gkey is not null")[0]
rep['candidates_not_in_graph (merged away or dropped)'] = q("select count(*) from res where gkey is null and route<>'compilation'")[0]
rep['corpus_citations_with_a_resolved_candidate'] = q("select count(*) from (select distinct sc.id, sc.work_id from sc join res using (work_id) where gkey is not null)")[0]
rep['corpus_citations_verified (graph CITES edge to a candidate)'] = q("select count(*) from (select distinct id, work_id from ver)")[0]
rep['graph_thesis_cites_of_sample'] = q("select count(*) from (select distinct id, gkey from tc)")[0]
rep['graph_thesis_cites_explained_by_a_verified_corpus_work'] = q("select count(*) from (select distinct id, gkey from ver)")[0]
rep['corpus_citations_verified_to_2+_graph_works'] = q("select count(*) from (select id, work_id from ver group by all having count(*)>1)")[0]
rep['verified_by_route'] = dict(db.execute("""select route, count(*) from (select distinct v.id, v.work_id, r.route from ver v join res r on r.work_id=v.work_id and r.gkey=v.gkey) group by 1 order by 2 desc""").fetchall())
db.execute(f"copy ver to '{OUT / 'crosswalk-verified.parquet'}' (format parquet)")
json.dump(rep, open(OUT / 'crosswalk-report.json', 'w'), indent=1)
print(json.dumps(rep, indent=1))
