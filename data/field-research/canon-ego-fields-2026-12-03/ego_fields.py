"""Ego-centred citation fields, 2000-2025 (2026-12-03). Read-only from build/graph.

For every cited person key above a threshold, in each time window, the field is built AROUND the person:
  citers      = items (English-language theses + JSTOR articles) citing 1+ work the key authored
  companions  = the 25 people most distinctively co-cited by those citers (share x log lift)
  field       = items citing 2+ of the top-10 companions, whether or not they cite the person
Measures per (person, window):
  n, n_thesis, n_article; reach_thesis / reach_article (share of that kind's items citing the person;
      article reach also on a constant panel of journals present in every window)
  cohesion    = mean pairwise similarity of the citers' citation profiles (person removed), over the
                same for random items. Low = cited from everywhere (a frame); high = one tight field
  hold        = share of the field citing the person; rank = the person's rank in the field by that share
  inside      = share of the person's citers that sit inside the field
Only keyed cited people count; an item needs 5+ keyed cited people. No titles, subjects or journal names are
used to form fields (journal names only define the constant panel). Outputs: ego-windows.csv.gz,
companions.csv.gz, items-by-window.csv. Counts only; no text.
    flock build/.heavy.lock python3 ego_fields.py
"""
import csv, gzip, sys, collections, numpy as np, scipy.sparse as sp, duckdb
from pathlib import Path
from sklearn.feature_extraction.text import TfidfTransformer
from sklearn.preprocessing import normalize
sys.path.insert(0, '/home/jic823/historiography/data/field-research/jstor-fulltext-2026-11-06')
from canon_compare import jlang, DISS
G = '/home/jic823/historiography/build/graph'; OUT = Path(__file__).resolve().parent
WIN = ((2000, 2004), (2005, 2009), (2010, 2014), (2015, 2019), (2020, 2025)); MIN = 30
db = duckdb.connect(); db.execute("SET memory_limit='5GB'; SET threads=4")
db.create_function('jlang', jlang, ['VARCHAR'], 'VARCHAR')
QC = {'laval', 'montreal', 'uqam', 'sherbrooke', 'uqtr', 'uqac', 'uqar'}
rows = [('diss-thesis:' + r['id'], 1) for r in csv.DictReader(open(DISS))
        if r['country'] in ('GB', 'US') or (r['country'] == 'CA' and r['institution'] not in QC)]
db.execute("create table dl(anchor varchar, en int)"); db.executemany("insert into dl values (?,?)", rows)
db.execute(f"""create table items as
  select w.key, w.kind, w.year, w.journal from '{G}/work.parquet' w
  where w.year between 2000 and 2025 and w.key in (select "from" from '{G}/cites.parquet')
    and ((w.kind='article' and w.journal is not null and jlang(w.journal)='en')
      or (w.kind='thesis' and exists (select 1 from dl where list_contains(w.anchors, dl.anchor))))""")
db.execute(f"""create table hits as select distinct it.key item, it.kind, it.year, it.journal, au."from" person, min(cw.year) wy
  from items it join '{G}/cites.parquet' c on c."from"=it.key join '{G}/authored.parquet' au on au."to"=c."to"
  join '{G}/work.parquet' cw on cw.key=c."to" group by all""")
names = dict(db.execute(f"select key,label from '{G}/person.parquet'").fetchall())
panel = set(j for (j,) in db.execute(f"""select journal from (select journal, {','.join(f"sum((year between {a} and {b})::int) w{i}" for i,(a,b) in enumerate(WIN))}
  from (select distinct item, journal, year from hits where kind='article') group by 1) where {' and '.join(f'w{i}>=40' for i in range(len(WIN)))}""").fetchall())
print('constant journal panel', len(panel))
ew = gzip.open(OUT / 'ego-windows.csv.gz', 'wt', newline=''); W = csv.writer(ew)
W.writerow('window person label n n_thesis n_article reach_thesis reach_article reach_article_panel cohesion field_n hold rank leader inside'.split())
cf = gzip.open(OUT / 'companions.csv.gz', 'wt', newline=''); C = csv.writer(cf); C.writerow('window person rank companion companion_label share lift'.split())
iw = open(OUT / 'items-by-window.csv', 'w', newline=''); I = csv.writer(iw); I.writerow('window theses articles articles_panel people_cited median_people_thesis median_people_article'.split())
for a, b in WIN:
    h = db.execute(f"select item,kind,journal,person from hits where year between {a} and {b}").fetchall()
    ic = collections.Counter(x[0] for x in h); pc = collections.Counter(x[3] for x in h)
    items = [i for i, n in ic.items() if n >= 5]; ii = {i: k for k, i in enumerate(items)}
    people = [p for p, n in pc.items() if n >= 3]; pi = {p: k for k, p in enumerate(people)}
    kind = {}; jr = {}
    r = []; c = []
    for i, k, j, p in h:
        if i in ii:
            kind[i] = k; jr[i] = j
            if p in pi: r.append(ii[i]); c.append(pi[p])
    M = sp.csr_matrix((np.ones(len(r)), (r, c)), shape=(len(items), len(people))); M.data[:] = 1
    X = normalize(TfidfTransformer(sublinear_tf=True).fit_transform(M)).tocsr(); Xc = X.tocsc(); Mc = M.tocsc()
    th = np.array([kind[i] == 'thesis' for i in items]); pn = np.array([kind[i] == 'article' and jr[i] in panel for i in items])
    N = len(items); tot = np.asarray(M.sum(0)).ravel(); deg = np.asarray(M.sum(1)).ravel()
    I.writerow([f'{a}-{b}', int(th.sum()), int((~th).sum()), int(pn.sum()), len(people), np.median(deg[th]), np.median(deg[~th])])
    rs = np.random.RandomState(0); idx = rs.choice(N, 3000, replace=False); s = np.asarray(X[idx].sum(0)).ravel(); base = (s @ s - 3000) / (3000 * 2999)
    for t in np.where(tot >= MIN)[0]:
        rows_ = Mc[:, t].indices; n = len(rows_)
        Xr = X[rows_]; s = np.asarray(Xr.sum(0)).ravel(); xt = Xc[:, t].toarray().ravel()[rows_]; s[t] = 0
        n2 = 1 - xt ** 2; coh = (s @ s - n2.sum()) / (n * (n - 1)) / n2.mean() / base
        co = np.asarray(M[rows_].sum(0)).ravel(); co[t] = 0; sh = co / n; lift = sh / (tot / N)
        o = np.argsort(-sh * np.log(np.maximum(lift, 1e-9)))[:25]
        f = np.where(np.asarray(M[:, o[:10]].sum(1)).ravel() >= 2)[0]
        fs = np.asarray(M[f].sum(0)).ravel() / max(len(f), 1)
        lead = people[int(np.argmax(fs))]
        W.writerow([f'{a}-{b}', people[t], names.get(people[t], ''), n, int(th[rows_].sum()), int((~th[rows_]).sum()),
                    round(th[rows_].sum() / th.sum(), 5), round((~th[rows_]).sum() / (~th).sum(), 5), round(pn[rows_].sum() / pn.sum(), 5),
                    round(coh, 2), len(f), round(fs[t], 3), int((fs > fs[t]).sum()) + 1, names.get(lead, lead), round(np.isin(rows_, f).mean(), 3)])
        for k, x in enumerate(o): C.writerow([f'{a}-{b}', people[t], k + 1, people[x], names.get(people[x], ''), round(sh[x], 3), round(lift[x], 1)])
    print(a, b, 'items', N, 'theses', int(th.sum()), 'egos', int((tot >= MIN).sum()), flush=True)
db.execute(f"copy (select item, kind, year, (journal in ({','.join('?' for _ in panel)})) panel, person, wy from hits) to '/home/jic823/historiography/build/canon-ego-hits.parquet' (format parquet)", list(panel))
