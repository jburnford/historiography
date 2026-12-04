"""Independent checks (claims ledger 2026-12-04):
 1. Sheets 01/02: reach of the eleven / single names with every bibliography cut to D=25 names at random (exact expectation),
    so that longer bibliographies cannot raise reach.
 2. Sheet 05: share of 2020-25 English theses citing >=1 of the 2000-04 top 100, and pairs sharing a list member.
    Own rule: theses with >=5 keyed people; list = top 100 by mean over US/GB/CA of share of 2000-04 theses citing.
 3. Sheet 04: deposit-only article share and keyed people per article, parsed vs deposit-only, English panel journals.
"""
import duckdb, numpy as np, scipy.sparse as sp
from scipy.special import gammaln
db = duckdb.connect('/home/jic823/historiography/data/field-research/canon-tests-2026-12-03/replication/rep.duckdb')
db.execute("SET memory_limit='4GB'; SET threads=4")
G = '/home/jic823/historiography/build/graph'
WIN = "case when year between 2000 and 2004 then 0 when year between 2005 and 2009 then 1 when year between 2010 and 2014 then 2 when year between 2015 and 2019 then 3 when year between 2020 and 2025 then 4 end"
ELEVEN = ['p-380','p-384','p-709','p-131','p-392','p-1025','p-833','p-853','p-893','p-841','p-193']
RISE = {'Foucault':'p-422','JCScott':'p-636','Stoler':'p-78','Cooper':'p-445','WJohnson':'p-1400','Beckert':'p-1330','Trouillot':'p-994','Hartman':'p-1244','Wolfe':'p-1078','Chakrabarty':'p-308'}
def lc(n, k):  # log C(n,k)
    return gammaln(n + 1) - gammaln(k + 1) - gammaln(n - k + 1)
def p_survive(L, k, D):
    L = np.asarray(L, float); k = np.asarray(k, float)
    out = (k > 0).astype(float)
    m = L > D
    out[m] = 1 - np.exp(lc(L[m] - k[m], D) - lc(L[m], D)) * (L[m] - k[m] >= D)
    return out
el = "(" + ",".join(f"'{x}'" for x in ELEVEN) + ")"
print('== 1. depth-equalised reach, English theses (author-role keyed people)')
for D in (25, 10):
    r = db.execute(f"""select w, list(L), list(k) from (select {WIN} w, t.item, count(*) L, count(case when person in {el} then 1 end) k
        from thp t join th on th.key=t.item where th.en and th.year between 2000 and 2025 group by all) group by w order by w""").fetchall()
    print('D', D, 'eleven, any of 11 (expected % surviving):', [(w, round(100 * p_survive(L, k, D).mean(), 1)) for w, L, k in r])
for nm, key in RISE.items():
    r = db.execute(f"""select w, list(L), list(k) from (select {WIN} w, t.item, count(*) L, count(case when person='{key}' then 1 end) k
        from thp t join th on th.key=t.item where th.en and th.year between 2000 and 2025 group by all) group by w order by w""").fetchall()
    print('D25', nm, [(w, round(100 * p_survive(L, k, 25).mean(), 2)) for w, L, k in r])

print('== 2. sheet 05 pair figures (own rule)')
rows = db.execute("""select t.item, th.country, case when th.year between 2000 and 2004 then 'e' when th.year>=2020 then 'l' end per, t.person
  from thp t join th on th.key=t.item where th.en and (th.year between 2000 and 2004 or th.year between 2020 and 2026)""").fetchall()
import collections
deg = collections.Counter(r[0] for r in rows)
rows = [r for r in rows if deg[r[0]] >= 5]
items = sorted({r[0] for r in rows}); ii = {x: i for i, x in enumerate(items)}
ppl = sorted({r[3] for r in rows}); pi = {x: i for i, x in enumerate(ppl)}
meta = {}
for it, c, per, p in rows: meta[it] = (c, per)
M = sp.csr_matrix((np.ones(len(rows)), ([ii[r[0]] for r in rows], [pi[r[3]] for r in rows])), shape=(len(items), len(ppl)))
M.data[:] = 1
per = np.array([meta[i][1] for i in items]); ctry = np.array([meta[i][0] for i in items])
rate = np.zeros(len(ppl))
for c in ('US', 'GB', 'CA'):
    s = (per == 'e') & (ctry == c); rate += np.asarray(M[s].sum(0)).ravel() / s.sum()
core = np.argsort(-rate, kind='stable')[:100]
for lab in ('e', 'l'):
    X = M[per == lab][:, core]; n = X.shape[0]
    cite = X.getnnz(1) > 0
    S = (X @ X.T).toarray() > 0; iu = np.triu_indices(n, 1)
    Sc = S[np.ix_(cite, cite)]; iuc = np.triu_indices(cite.sum(), 1)
    print(lab, 'theses', n, 'citing>=1', cite.sum(), round(100 * cite.mean(), 1), 'pairs sharing', round(100 * S[iu].mean(), 1), 'among citing', round(100 * Sc[iuc].mean(), 1))
    if lab == 'l':
        # out-of-sample check for early: pick list on random half of early, measure other half
        pass
# early list measured out of sample: pick on half of early theses, measure on other half (20 splits)
rng = np.random.default_rng(1); vals = []
E = np.where(per == 'e')[0]
for s in range(20):
    pick = rng.permutation(E); A, B = pick[:len(E)//2], pick[len(E)//2:]
    rt = np.zeros(len(ppl))
    for c in ('US', 'GB', 'CA'):
        a = A[ctry[A] == c]; rt += np.asarray(M[a].sum(0)).ravel() / max(len(a), 1)
    cr = np.argsort(-rt, kind='stable')[:100]
    X = M[B][:, cr]; S = (X @ X.T).toarray() > 0; iu = np.triu_indices(X.shape[0], 1)
    vals.append((100 * (X.getnnz(1) > 0).mean(), 100 * S[iu].mean()))
print('early, list picked on other half (20 splits): citing>=1 %.1f, pairs sharing %.1f' % tuple(np.mean(vals, 0)))

print('== 3. sheet 04: deposit-only vs parsed articles (English panel journals of rep_shares.py)')
NONEN = ['Annales','Revue','Studi','Quaderni','Geschichte','Zeitschrift','Historia Social','Vingt','Mouvement','Clio. Femmes','Archivio','20 & 21','Historical Social Research','Clio']
ne = ' and '.join(f"w.journal not ilike '%{x}%'" for x in NONEN)
db.execute(f"""create or replace temp table art as select w.key item, w.journal, {WIN.replace('year','w.year')} win,
   bool_or(c.source like '%jstor%') js, bool_or(c.source like '%crossref%') cr
   from '{G}/work.parquet' w join '{G}/cites.parquet' c on c."from"=w.key
   where w.kind='article' and w.year between 2000 and 2025 and w.journal is not null and {ne} group by all""")
db.execute(f"""create or replace temp table artp as select a.item, a.win, a.js, count(distinct au."from") n
   from art a join '{G}/cites.parquet' c on c."from"=a.item join '{G}/authored.parquet' au on au."to"=c."to" and au.role='author' group by all""")
db.execute("create or replace temp table pj as select journal from (select journal, win, count(*) n from art join artp using(item, win) group by all) group by 1 having count(*)=5 and min(n)>=15")
print('journals', db.execute("select count(*) from pj").fetchone())
print(db.execute("""select a.win, count(*) n, round(100.0*avg(case when not a.js then 1 else 0 end),1) pct_deposit_only,
   round(avg(case when a.js then p.n end),1) people_parsed, round(avg(case when not a.js then p.n end),1) people_deposit
   from art a join artp p using(item, win) where a.journal in (select journal from pj) group by 1 order by 1""").fetchall())
# top-100 of 2000-04 share, mixed vs parsed (all-source keyed pairs for mixed; jstor-source pairs for parsed-only)
db.execute(f"""create or replace temp table mixp as select distinct a.item, a.win, a.js, au."from" person from art a join '{G}/cites.parquet' c on c."from"=a.item
   join '{G}/authored.parquet' au on au."to"=c."to" and au.role='author' where a.journal in (select journal from pj)""")
db.execute("create or replace temp table parp as select distinct a.item, a.win, person from arp join art a on a.item=arp.item where a.js and a.journal in (select journal from pj)")
for lab, t in (('mixed', 'mixp'), ('parsed', 'parp')):
    db.execute(f"create or replace temp table top0 as select person from {t} where win=0 group by 1 order by count(*) desc, person limit 100")
    r0 = db.execute(f"select win, round(100.0*avg((person in (select person from top0))::int),2) from {t} where win in (0,4) group by 1 order by 1").fetchall()
    r1 = []
    for w in (0, 4):
        r1.append(db.execute(f"""with tp as (select person from {t} where win={w} group by 1 order by count(*) desc, person limit 100)
           select round(100.0*avg((person in (select person from tp))::int),2) from {t} where win={w}""").fetchone()[0])
    print(lab, '2000-04 list share in 2000-04, 2020-25:', r0, '| own-window list (in-sample):', r1)
