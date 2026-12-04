"""Step 5b: attach hand verdicts (checked against the LC 2016 records and the Wikidata item facts shown in the packet)
to the drawn links and report precision by evidence type. Usage: python3 make_validation_csv.py <packets.tsv> <out.csv> <verdicts.json>"""
import csv, sys, json, collections
pk, out, vj = sys.argv[1:4]
V = json.load(open(vj))   # {"n": ["ok"|"fail"|"unsure", "note"]}
rows = []
for r in csv.DictReader(open(pk), delimiter='\t'):
    v, note = V.get(r['n'], ['ok', ''])
    rows.append(dict(n=r['n'], evidence=r['evidence'], detail=r['detail'], a=r['a'], b=r['b'], verdict=v, note=note,
                     a_record=r['a_desc'][:400], b_record=r['b_desc'][:400]))
with open(out, 'w', newline='') as f:
    w = csv.DictWriter(f, list(rows[0])); w.writeheader(); w.writerows(rows)
c = collections.defaultdict(collections.Counter)
for r in rows: c[r['evidence']][r['verdict']] += 1
for ev, cc in sorted(c.items()):
    judged = cc['ok'] + cc['fail']
    print(f"{ev}: {cc['ok']}/{judged} correct ({100*cc['ok']/judged:.1f}%), unsure {cc['unsure']}")
