"""Step 6: coverage numbers for the README (by rank band), largest gains from gathering editions, reach changes.
Usage: python3 report_stats.py <N>"""
import csv, sys, json, collections, duckdb
N = int(sys.argv[1]); SUF = '' if N == 300 else f'-{N}'
db = duckdb.connect('cache/base.duckdb', read_only=True); db.execute("SET memory_limit='4GB'; SET threads=4")
top = {p: (r, w) for r, p, w in db.execute("select rnk, person, wd from top where rnk<=?", [N]).fetchall()}
band = lambda r: '1-300' if r <= 300 else '301-1000' if r <= 1000 else '1001-3000'
cl = {r['cluster_id']: r for r in csv.DictReader(open(f'work-clusters{SUF}.csv'))}
mem = list(csv.DictReader(open(f'cluster-members{SUF}.csv')))
out = {}
# person QID coverage by band; person has any WD authored item
wdp = {r[0] for r in db.execute("select distinct person from wd_items where role in ('author','edition')").fetchall()}
pb = collections.defaultdict(collections.Counter)
for p, (r, w) in top.items():
    b = band(r); pb[b]['persons'] += 1; pb[b]['with_qid'] += bool(w); pb[b]['qid_with_any_wikidata_work'] += bool(w and w in wdp)
out['persons_by_band'] = pb
# clusters by band of their best-ranked person
cb = collections.defaultdict(collections.Counter)
tc = collections.defaultdict(set)
db.execute("create temp table M(cluster_id varchar, wkey varchar)")
db.executemany("insert into M values (?,?)", [(m['cluster_id'], m['key']) for m in mem])
edges = dict(db.execute("select M.cluster_id, count(*) from tc join M on M.wkey=tc.wkey group by 1").fetchall())
for c in cl.values():
    ps = [p for p in c['persons'].split('|') if p in top]
    b = band(min(top[p][0] for p in ps)) if ps else 'none'
    cb[b]['clusters'] += 1; cb[b]['with_wikidata_work'] += bool(c['wikidata_work'])
    cb[b]['multi_member'] += int(c['n_member_keys']) > 1
    cb[b]['thesis_edges'] += edges.get(c['cluster_id'], 0)
    cb[b]['thesis_edges_on_wikidata_clusters'] += edges.get(c['cluster_id'], 0) if c['wikidata_work'] else 0
out['clusters_by_band'] = cb
tot = db.execute("select count(*) from tc").fetchone()[0]
out['all_thesis_edges'] = tot
out['edges_on_member_keys'] = sum(edges.values())
out['edges_on_wikidata_clusters'] = sum(v for c, v in edges.items() if cl[c]['wikidata_work'])
out['edges_on_multi_member_clusters'] = sum(v for c, v in edges.items() if int(cl[c]['n_member_keys']) > 1)
out['edges_on_wikidata_or_multi'] = sum(v for c, v in edges.items() if cl[c]['wikidata_work'] or int(cl[c]['n_member_keys']) > 1)
gain = sorted(cl.values(), key=lambda c: -(int(c['theses_all_members']) - int(c['theses_largest_member'])))[:15]
out['largest_gains'] = [(c['cluster_id'], c['person_labels'], c['original_title'][:70], c['wikidata_work'], c['theses_largest_member'], c['theses_all_members'], c['n_member_keys']) for c in gain]
pr = list(csv.DictReader(open(f'person-reach{SUF}.csv')))
out['persons_reach_falls'] = sum(1 for r in pr if int(r['change']) < 0)
out['biggest_falls'] = [(r['rank'], r['person_label'], r['theses_now'], r['theses_after'], r['change'], r['theses_touched_a'], r['theses_touched_b'], r['theses_touched_c'], r['theses_touched_d']) for r in sorted(pr, key=lambda r: int(r['change']))[:15]]
top20 = sorted(pr, key=lambda r: int(r['rank']))[:300]
before = [r['person_label'] for r in sorted(top20, key=lambda r: -int(r['theses_now']))[:20]]
after = [r['person_label'] for r in sorted(top20, key=lambda r: -int(r['theses_after']))[:20]]
out['top20_before'] = before; out['top20_after'] = after
mis = list(csv.DictReader(open(f'miscredits{SUF}.csv')))
out['miscredit_rows'] = collections.Counter(m['mis_class'] for m in mis)
out['miscredit_people'] = {c: len({m['person'] for m in mis if m['mis_class'] == c}) for c in ('a', 'b', 'c', 'd', 'a?')}
print(json.dumps(out, indent=1, default=dict))
json.dump(out, open(f'cache/report-stats{SUF}.json', 'w'), indent=1, default=dict)
