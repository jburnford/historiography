"""Part B sample: cited works with no AUTHORED (keyed) author, 150 from 2000-04 theses and 150 from 2020-25 theses,
50 per country (CA, GB, US), drawn per citation (a work cited by k sample theses of the cell is k times as likely),
without replacement of works. Seed 20261203.

What goes to Sol (sol/items-*.json): an opaque item id, the graph work label (title), year, kind, and the printed
author string of the corpus work (works.csv 'authors') when a verified corpus work maps to it. Nothing else.
Local only (b-sample.csv): the graph work key, window, country, citing-thesis count.
"""
import csv
import json
import re
import numpy as np
from common import G, CORPUS, OUT, connect, load_theses

db = connect()
load_theses(db)
V = OUT / 'crosswalk-verified.parquet'
db.execute(f"""create temp table e as select th.id, th.win, th.country, c."to" w from th join '{G}/cites.parquet' c on c."from"=th.key
   where th.win in ('2000-04','2020-25') and not exists (select 1 from '{G}/authored.parquet' a where a."to"=c."to")""")
rows = db.execute("select win, country, w, count(*) n from e group by all order by all").fetchall()
rng = np.random.default_rng(20261203)
pick = []
for win in ('2000-04', '2020-25'):
    for c in ('CA', 'GB', 'US'):
        cell = [(w, n) for wn, cc, w, n in rows if wn == win and cc == c]
        p = np.array([n for _, n in cell], dtype=float); p /= p.sum()
        idx = rng.choice(len(cell), 50, replace=False, p=p)
        pick += [(win, c, cell[i][0], cell[i][1]) for i in idx]
db.execute("create temp table pk(win varchar, country varchar, w varchar, n int)")
db.executemany("insert into pk values (?,?,?,?)", pick)
meta = {k: (lab, y, kind) for k, lab, y, kind in db.execute(
    f"select key, label, coalesce(first_year, year), kind from '{G}/work.parquet' where key in (select w from pk)").fetchall()}
auth = dict(db.execute(f"""select gkey, any_value(authors) from (select v.gkey, cw.authors from '{V}' v
   join read_csv('{CORPUS}/works.csv', all_varchar=true) cw on cw.work_id=v.work_id
   where v.gkey in (select w from pk) and cw.authors is not null and cw.authors<>'') group by 1""").fetchall())
NAME = re.compile(r"^[^\W\d_][\w'\-. ]{0,40}, [^\W\d_][\w'\-. ]{0,40}$")


def clean(a):
    """keep only name-shaped segments ('Surname, Given'): parse residue of the printed entry is never sent"""
    return '; '.join(x.strip() for x in (a or '').split(';') if NAME.match(x.strip()) and len(x.split()) <= 6)


auth = {k: clean(v) for k, v in auth.items()}
order = rng.permutation(len(pick))
items = []
with open(OUT / 'b-sample.csv', 'w', newline='') as f:
    wr = csv.writer(f)
    wr.writerow(['item', 'win', 'country', 'work_key', 'citing_theses_in_cell', 'title', 'year', 'kind', 'author_string'])
    for n, i in enumerate(order, 1):
        win, c, w, k = pick[i]
        lab, y, kind = meta.get(w, ('', None, ''))
        it = f's{n:03d}'
        wr.writerow([it, win, c, w, k, lab, y, kind, auth.get(w, '')])
        items.append({'item': it, 'title': lab, 'author_string': auth.get(w, ''), 'year': y, 'kind_in_catalogue': kind})
(OUT / 'sol').mkdir(exist_ok=True)
json.dump(items[:20], open(OUT / 'sol/items-pilot.json', 'w'), indent=1, ensure_ascii=False)
rest = items[20:]
for b in range(0, len(rest), 28):
    json.dump(rest[b:b + 28], open(OUT / f'sol/items-batch{b // 28 + 1:02d}.json', 'w'), indent=1, ensure_ascii=False)
print(len(items), 'items;', sum(1 for x in items if x['author_string']), 'with an author string')
