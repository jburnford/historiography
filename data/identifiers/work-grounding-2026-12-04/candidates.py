"""Links of evidence types whose validated precision on the 300 was below 95%: kept apart as unverified candidates.
Usage: python3 candidates.py <N> <allowed_types>"""
import csv, sys, json
N = int(sys.argv[1]); ALLOW = set(sys.argv[2].split(',')); SUF = '' if N == 300 else f'-{N}'
k2c = json.load(open(f'cache/key2cl{SUF}.json'))
rows = [dict(a=l['a'], b=l['b'], evidence=l['evidence'], detail=l['detail'], cluster_a=k2c.get(l['a'], ''), cluster_b=k2c.get(l['b'], ''))
        for l in csv.DictReader(open(f'cache/links{SUF}.csv')) if l['evidence'] not in ALLOW]
rows = [r for r in rows if not (r['cluster_a'] and r['cluster_a'] == r['cluster_b'])]   # already joined by validated evidence
with open(f'candidates-unverified{SUF}.csv', 'w', newline='') as f:
    w = csv.DictWriter(f, list(rows[0])); w.writeheader(); w.writerows(rows)
import collections; print(len(rows), collections.Counter(r['evidence'] for r in rows))
