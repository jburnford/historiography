"""Key resolution for the named-people table (2026-12-03): every person key whose label matches a name pattern,
with the number of usable theses (2010-25, all groups) citing it and its top works. Writes names-candidates.csv.
The chosen key sets are fixed by hand in names.py after reading this file."""
import csv
from pathlib import Path
import duckdb

OUT = Path(__file__).resolve().parent
G = '/home/jic823/historiography/build/graph'
PAT = {
    'Stoler': ['%stoler%'], 'Wolfe': ['%patrick%wolfe%', 'wolfe, p%', 'p%wolfe'], 'Hartman': ['%saidiya%', '%hartman, s%', 's% hartman'],
    'Walter Johnson': ['%walter%johnson%', 'johnson, walter%'], 'Beckert': ['%beckert%'], 'Trouillot': ['%trouillot%'],
    'Chakrabarty': ['%chakrabarty%'], 'James C. Scott': ['%james%scott%', 'scott, james%', 'j%c%scott'],
    'Coulthard': ['%coulthard%'], 'Cronon': ['%cronon%'], 'Joan Scott': ['%joan%scott%', 'scott, joan%', 'j%w%scott'],
    'Foucault': ['%foucault%'], 'Bourdieu': ['%bourdieu%'], 'Hobsbawm': ['%hobsbawm%'], 'Thompson': ['%e%p%thompson%', '%edward%thompson%', 'thompson, e%'],
    'Ginzburg': ['%ginzburg%'], 'Chartier': ['%chartier%'], 'Le Goff': ['%le goff%', '%legoff%'], 'Braudel': ['%braudel%'],
    'Koselleck': ['%koselleck%'], 'de Certeau': ['%certeau%'], 'Chalhoub': ['%chalhoub%'], 'Freyre': ['%freyre%'],
    'Buarque de Holanda': ['%buarque%', '%holanda, s%'],
}
db = duckdb.connect(); db.execute("SET memory_limit='4GB'; SET threads=4")
db.execute(f"""create table n as select h.person, count(*) n from '{OUT}/hits.parquet' h join '{OUT}/theses.parquet' t on t.key=h.item
   where t.n_people>=10 group by 1""")
rows = []
for name, pats in PAT.items():
    cond = ' or '.join(f"lower(p.label) like '{x}'" for x in pats)
    for k, lab, wd, lc, n in db.execute(f"""select p.key, p.label, p.wd, p.lcnaf, n.n from '{G}/person.parquet' p join n on n.person=p.key
            where {cond} order by n.n desc limit 12""").fetchall():
        tw = db.execute(f"""select w.label, count(distinct x.item) c from '{OUT}/workhits.parquet' x join '{G}/work.parquet' w on w.key=x.wk
            where x.person=? group by 1 order by 2 desc limit 3""", [k]).fetchall()
        rows.append([name, k, lab, wd, lc, n, ' | '.join(f'{(l or "")[:50]} [{c}]' for l, c in tw)])
with open(OUT / 'names-candidates.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['name', 'key', 'label', 'wd', 'lcnaf', 'theses', 'top_works']); w.writerows(rows)
for r in rows:
    print(r[0], '|', r[1], r[2], r[3], r[5], '|', r[6][:150])
