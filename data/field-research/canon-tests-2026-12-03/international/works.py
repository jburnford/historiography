"""Same author, different books (2026-12-03). Counts and catalogue labels only.

People: the 60 with the highest mean reach over US, GB, CA_EN, BR, FR, DE (equal country weights; usable theses,
>= 10 keyed people). For every person x country: the three works cited by most theses (a work = graph work key
reached by a thesis citation edge; translations and editions joined by an edition edge arrive on the canonical key,
cites.edition = true, cited_as = the edition key). Leader stability = share of 200 bootstrap resamples of the
country's theses in which the same work leads. A person is flagged when the leading work differs between
countries (only countries where the person is cited by >= 15 theses count).
Writes works-top3.csv, works-flags.csv, works-editions.csv (diagnostics for every work in a flagged person's
top 3 anywhere, plus the person's other works whose title shares a word of 5+ letters with one of them).
"""
import csv
import re
from pathlib import Path
import duckdb
import numpy as np

OUT = Path(__file__).resolve().parent
G = '/home/jic823/historiography/build/graph'
GR = ['US', 'GB', 'CA_EN', 'QC', 'BR', 'FR', 'DE']
MAIN = ['US', 'GB', 'CA_EN', 'BR', 'FR', 'DE']
MINN = 15
rng = np.random.default_rng(20261203)
db = duckdb.connect(); db.execute("SET memory_limit='4GB'; SET threads=4")
db.execute(f"create table th as select key, grp from '{OUT}/theses.parquet' where n_people>=10 and grp in ({','.join(repr(g) for g in GR)})")
nth = dict(db.execute("select grp, count(*) from th group by 1").fetchall())
db.execute(f"create table h as select h.item, h.person, th.grp from '{OUT}/hits.parquet' h join th on th.key=h.item")
db.execute(f"""create table top as select person, avg(r) mr from (
   select person, grp, count(*)/any_value(n) r from h join (select grp, count(*) n from th group by 1) c using(grp)
   where grp in ({','.join(repr(g) for g in MAIN)}) group by 1,2) group by 1 order by mr desc limit 60""")
# fill zero reach for countries without citations: avg above ignores missing countries, so recompute properly
db.execute(f"""create or replace table top as select person, sum(k / n)/{len(MAIN)} mr from (
   select person, grp, count(*) k from h where grp in ({','.join(repr(g) for g in MAIN)}) group by 1,2) x
   join (select grp, count(*) n from th group by 1) c using(grp) group by 1 order by mr desc limit 60""")
from merges import MERGE
db.execute("create table mg(a varchar, b varchar)"); db.executemany("insert into mg values (?,?)", list(MERGE.items()))
db.execute("create or replace table h as select distinct h.item, coalesce(mg.b, h.person) person, h.grp from h left join mg on mg.a=h.person")
db.execute(f"""create or replace table top as select person, sum(k / n)/{len(MAIN)} mr from (
   select person, grp, count(*) k from h where grp in ({','.join(repr(g) for g in MAIN)}) group by 1,2) x
   join (select grp, count(*) n from th group by 1) c using(grp) group by 1 order by mr desc limit 60""")
people = db.execute("select t.person, p.label, t.mr from top t join plabel p on p.key=t.person order by mr desc".replace(
    'plabel', f"'{OUT}/plabel.parquet'")).fetchall()
db.execute(f"""create table wh as select w.item, w.wk, w.person, th.grp, w.edition, w.cited_as from '{OUT}/workhits.parquet' w
   join th on th.key=w.item""")
db.execute("create or replace table wh as select wh.item, wh.wk, coalesce(mg.b, wh.person) person, wh.grp, wh.edition, wh.cited_as from wh left join mg on mg.a=wh.person where coalesce(mg.b, wh.person) in (select person from top)")
wl = dict(db.execute(f"select key, label from '{G}/work.parquet' where key in (select distinct wk from wh)").fetchall())
top3, flags = [], []
leaders = {}
for pk, plab, mr in people:
    rows = db.execute("select grp, item, wk from wh where person=? group by all", [pk]).fetchall()
    by = {}
    for g, item, wk in rows:
        by.setdefault(g, {}).setdefault(item, set()).add(wk)
    pl = {}
    for g in GR:
        d = by.get(g, {})
        if not d:
            continue
        items = list(d); works = sorted({w for s in d.values() for w in s})
        wi = {w: i for i, w in enumerate(works)}
        X = np.zeros((len(items), len(works)), np.int8)
        for i, it in enumerate(items):
            for w in d[it]:
                X[i, wi[w]] = 1
        cnt = X.sum(0)
        o = np.argsort(-cnt, kind='stable')
        lead = o[0]
        stab = 0
        for b in range(200):
            idx = rng.integers(0, len(items), len(items))   # citing theses resampled; non-citing add nothing
            cb = X[idx].sum(0) + rng.random(len(works)) * 1e-3
            stab += int(np.argmax(cb) == lead)
        for rk, j in enumerate(o[:3], 1):
            top3.append([pk, plab, g, rk, works[j], wl.get(works[j], ''), int(cnt[j]), round(cnt[j] / nth[g], 4),
                         len(items), round(stab / 200, 3) if rk == 1 else ''])
        if len(items) >= MINN:
            pl[g] = (works[lead], int(cnt[lead]), len(items), round(stab / 200, 3))
    leaders[pk] = pl
    distinct = {v[0] for v in pl.values()}
    if len(distinct) > 1:
        flags.append([pk, plab, round(mr, 4), len(distinct)] + ['; '.join(f"{g}:{wl.get(v[0], '')[:60]} [{v[0]}] {v[1]}/{v[2]} stab {v[3]}" for g, v in pl.items())])
with open(OUT / 'works-top3.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['person', 'label', 'country', 'rank', 'work', 'work_label', 'theses', 'reach', 'theses_citing_person', 'leader_stability'])
    w.writerows(top3)
with open(OUT / 'works-flags.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['person', 'label', 'mean_reach', 'distinct_leaders', 'leaders'])
    w.writerows(flags)
print('people', len(people), 'flagged', len(flags))
# edition diagnostics
fl = [r[0] for r in flags]
wkset = {}
for r in top3:
    if r[0] in fl:
        wkset.setdefault(r[0], set()).add(r[4])
STOP = {'history', 'histoire', 'historia', 'histoire', 'essays', 'ensaios', 'essais'}
def toks(s):
    return {t for t in re.findall(r'\w{5,}', (s or '').lower()) if t not in STOP}
ed = []
for pk in fl:
    plab = next(p[1] for p in people if p[0] == pk)
    allw = db.execute("""select wk, count(distinct item) n, count(distinct item) filter (where edition) n_ed,
        string_agg(distinct grp, ',') g from wh where person=? group by 1""", [pk]).fetchall()
    allw = {w: (n, ne, g) for w, n, ne, g in allw}
    core = wkset[pk]
    ct = set().union(*[toks(wl.get(w, '')) for w in core])
    extra = {w for w in allw if w not in core and toks(wl.get(w, '')) & ct and allw[w][0] >= 3}
    for w in sorted(core) + sorted(extra, key=lambda x: -allw[x][0]):
        info = db.execute(f"select label, kind, year, first_year, lccn, variant_titles from '{G}/work.parquet' where key=?", [w]).fetchone()
        ins = db.execute(f"""select e."from", x.label, e.relation, e.route from '{G}/edition_of.parquet' e
            left join '{G}/work.parquet' x on x.key=e."from" where e."to"=?""", [w]).fetchall()
        outs = db.execute(f"""select e."to", x.label, e.relation, e.route from '{G}/edition_of.parquet' e
            left join '{G}/work.parquet' x on x.key=e."to" where e."from"=?""", [w]).fetchall()
        same = db.execute(f"""select s."to", x.label, s.basis from '{G}/same_work.parquet' s left join '{G}/work.parquet' x on x.key=s."to" where s."from"=?
            union all select s."from", x.label, s.basis from '{G}/same_work.parquet' s left join '{G}/work.parquet' x on x.key=s."from" where s."to"=?""", [w, w]).fetchall()
        pos = db.execute(f"""select p."to", x.label, p.likelihood from '{G}/possibly_same.parquet' p left join '{G}/work.parquet' x on x.key=p."to" where p."from"=?
            union all select p."from", x.label, p.likelihood from '{G}/possibly_same.parquet' p left join '{G}/work.parquet' x on x.key=p."from" where p."to"=?""", [w, w]).fetchall()
        cas = db.execute("select cited_as, count(distinct item) from wh where wk=? and person=? and edition group by 1 order by 2 desc limit 6", [w, pk]).fetchall()
        cas = [(c, wl.get(c) or db.execute(f"select label from '{G}/work.parquet' where key=?", [c]).fetchone(), n) for c, n in cas]
        bycountry = dict(db.execute("select grp, count(distinct item) from wh where wk=? and person=? group by 1", [w, pk]).fetchall())
        n, ne, g = allw.get(w, (0, 0, ''))
        ed.append([pk, plab, 'top3' if w in core else 'title-related', w, info[0] if info else '', info[1] if info else '',
                   info[2] if info else '', info[3] if info else '', info[4] if info else '',
                   ' | '.join((info[5] or [])[:6]) if info else '', n, ne,
                   ' '.join(f'{c}={bycountry.get(c, 0)}' for c in GR),
                   ' | '.join(f'{k} "{(l or "")[:50]}" {r} {rt}' for k, l, r, rt in ins[:8]) + (f' (+{len(ins) - 8})' if len(ins) > 8 else ''),
                   ' | '.join(f'{k} "{(l or "")[:50]}" {r} {rt}' for k, l, r, rt in outs[:4]),
                   ' | '.join(f'{k} "{(l or "")[:40]}" {b}' for k, l, b in same[:4]),
                   ' | '.join(f'{k} "{(l or "")[:40]}" {b}' for k, l, b in pos[:4]),
                   ' | '.join(f'{c} "{(l[0] if isinstance(l, tuple) else l or "")[:40]}" {n2}' for c, l, n2 in cas)])
with open(OUT / 'works-editions.csv', 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['person', 'label', 'why', 'work', 'work_label', 'kind', 'year', 'first_year', 'lccn', 'variant_titles',
                'theses_all', 'theses_via_edition_edge', 'theses_by_country', 'editions_in (translation/edition -> this)',
                'edition_out (this -> canonical)', 'same_work', 'possibly_same', 'cited_as (via edition edge)'])
    w.writerows(ed)
print('edition rows', len(ed))
