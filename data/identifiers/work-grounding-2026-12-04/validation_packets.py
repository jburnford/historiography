"""Step 5a: draw member links at random (fixed seed), stratified by evidence type, and print a packet for each with the
LC record(s) and the Wikidata item facts, for a human/model check. Usage: python3 validation_packets.py <N> <per_type> <seed> [min_rank] [types]
Writes cache/validation-packets{SUF}.tsv. Verdicts are added by hand into validation-sample{SUF}.csv."""
import sys, csv, random, collections, duckdb
N = int(sys.argv[1]); PER = int(sys.argv[2]); SEED = int(sys.argv[3]); MINR = int(sys.argv[4]) if len(sys.argv) > 4 else 1
SUF = '' if N == 300 else f'-{N}'
G = '/home/jic823/historiography/build/graph'
db = duckdb.connect('cache/base.duckdb', read_only=True); db.execute("SET memory_limit='4GB'; SET threads=4")
links = list(csv.DictReader(open(f'cache/links{SUF}.csv')))
# restrict to keys credited to people ranked MINR..N
ok = {r[0] for r in db.execute("select distinct wkey from pw where person in (select person from top where rnk between ? and ?)", [MINR, N]).fetchall()}
links = [l for l in links if l['a'] in ok or l['b'] in ok]
TYPES = set(sys.argv[5].split(',')) if len(sys.argv) > 5 else None
by = collections.defaultdict(list)
for l in links:
    if TYPES is None or l['evidence'] in TYPES: by[l['evidence']].append(l)
rng = random.Random(SEED); sample = []
for ev in sorted(by):
    ls = sorted(by[ev], key=lambda l: (l['a'], l['b'])); rng.shuffle(ls); sample += ls[:PER]
keys = {x for l in sample for x in (l['a'], l['b']) if not x.startswith('wd:')}
items = {x[3:] for l in sample for x in (l['a'], l['b']) if x.startswith('wd:')}
W = {r[0]: r[1:] for r in db.execute(f"select key,label,year,kind,anchors from '{G}/work.parquet' where list_contains(?, key)", [list(keys)]).fetchall()}
au = collections.defaultdict(list)
for k, l in db.execute(f"""select au."to", p.label from '{G}/authored.parquet' au join '{G}/person.parquet' p on p.key=au."from" where list_contains(?, au."to")""", [list(keys)]).fetchall():
    au[k].append(l)
lc = {r[0]: r[1:] for r in db.execute('select lccn,title,"year",lang,heading from lc_rec').fetchall()}
pr = collections.defaultdict(lambda: collections.defaultdict(list))
for it, p, o, lang in db.execute("select item,p,o,lang from wd_props where list_contains(?, item)", [list(items)]).fetchall():
    if p == 'label' and lang not in ('en', 'fr', 'de', 'pt', 'es', 'it'): continue
    pr[it][p].append(o if p != 'label' else f'{lang}:{o}')
def desc(x):
    if x.startswith('wd:'):
        d = pr[x[3:]]
        return f"WD {x[3:]} | {' / '.join(d['label'][:4])} | title={' / '.join(d['P1476'][:2])} | P50={' '.join(d['P50'][:3])} | date={' '.join(d['P577'][:2])} | P629={' '.join(d['P629'][:2])} | lccn={' '.join(d['P1144'][:2])} | P31={' '.join(d['P31'][:2])}"
    if x not in W: return f'{x} (not in work table)'
    lab, y, kind, an = W[x]
    lcs = [a[5:] for a in (an or []) if a.startswith('lccn:')][:2]
    lcd = ' || '.join(f'LC {c}: {lc[c][0]} [{lc[c][1]}, {lc[c][2]}] by {lc[c][3]}' for c in lcs if c in lc)
    return f"{x} | {lab} | {y} | {kind} | credited: {'; '.join(au[x][:3])} | {lcd}"
with open(f'cache/validation-packets{SUF}' + (f'-from{MINR}' if MINR > 1 else '') + '.tsv', 'w') as f:
    w = csv.writer(f, delimiter='\t'); w.writerow(['n', 'evidence', 'detail', 'a', 'b', 'a_desc', 'b_desc'])
    for n, l in enumerate(sample, 1):
        w.writerow([n, l['evidence'], l['detail'], l['a'], l['b'], desc(l['a']), desc(l['b'])])
print({ev: (len(by[ev]), min(PER, len(by[ev]))) for ev in by})
