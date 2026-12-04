"""Reach of a hand-made list of theorists in history dissertations. Counts only.
Usage: python3 dents.py   (writes keys-matched.csv for eyeballing, dents.csv)"""
import duckdb, csv, collections
from pathlib import Path
HERE = Path(__file__).resolve().parent; G = 'build/graph'
T = 'data/field-research/canon-tests-2026-12-03/thesis-topics/topics.csv'
NAMES = """Bruno Latour|Donna Haraway|Timothy Mitchell|Jane Bennett|Karen Barad|Anna Tsing|Michel Callon|Sheila Jasanoff|Lorraine Daston|Ian Hacking|Thomas Kuhn
Andreas Malm|Jason Moore|Rob Nixon|Amitav Ghosh|David Harvey|Thomas Piketty|Karl Polanyi|Giovanni Arrighi|Immanuel Wallerstein|Kenneth Pomeranz|Cedric Robinson|Silvia Federici|Dipesh Chakrabarty
Gayatri Spivak|Homi Bhabha|Walter Mignolo|Aníbal Quijano|Achille Mbembe|Frantz Fanon|Ranajit Guha|Partha Chatterjee|Paul Gilroy|Stuart Hall|Mahmood Mamdani|Lisa Lowe|Michel-Rolph Trouillot|Ann Stoler
Linda Smith|Glen Coulthard|Audra Simpson|Lorenzo Veracini|Patrick Wolfe|Eve Tuck|Vine Deloria
Judith Butler|Eve Sedgwick|Sara Ahmed|Lauren Berlant|Kimberlé Crenshaw|bell hooks|Barbara Rosenwein|William Reddy|Saidiya Hartman|Christina Sharpe|Katherine McKittrick|Sylvia Wynter|Marisa Fuentes
Giorgio Agamben|Hannah Arendt|Carl Schmitt|Reinhart Koselleck|François Hartog|Jacques Rancière|Gilles Deleuze|Michel de Certeau|Henri Lefebvre|Doreen Massey|Edward Soja|Jürgen Habermas|Pierre Nora|Maurice Halbwachs|Jan Assmann|Arjun Appadurai|Talal Asad|Saba Mahmood|Charles Taylor|Franco Moretti|James Scott|Michel Foucault|Benedict Anderson"""
GROUPS = ['science/material', 'environment/capital', 'postcolonial', 'indigenous/settler', 'gender/affect/Black studies', 'politics/time/space/memory']
names = [(n, GROUPS[i]) for i, line in enumerate(NAMES.split('\n')) for n in line.split('|')]
db = duckdb.connect(); db.execute("SET memory_limit='4GB'; SET threads=4")
db.execute("create table nm(name varchar, grp varchar, pat varchar, pat2 varchar)")
db.executemany("insert into nm values (?,?,?,?)", [(n, g, n.split()[0] + '%' + n.split()[-1], n.split()[-1] + ', ' + n.split()[0] + '%') for n, g in names])
db.execute(f"create table pk as select nm.name, nm.grp, p.key, p.label from nm join '{G}/person.parquet' p on (p.label ilike nm.pat or p.label ilike nm.pat2) and length(p.label) < length(nm.name) + 22")
db.execute(f"""create table th as select x.k as key, t.country, t.year, t."primary" prim, t.flags from (select unnest(anchors) a, key k from '{G}/work.parquet' where kind='thesis') x
  join read_csv_auto('{T}') t on x.a='diss-thesis:'||t.id where t.year>=2010 and coalesce(t.flags,'') not like '%not_history%'""")
db.execute(f"""create table hit as select distinct c."from" item, pk.name, pk.key from '{G}/cites.parquet' c join '{G}/authored.parquet' a on a."to"=c."to" join pk on pk.key=a."from"
  where c.source like '%thesis%' and c."from" in (select key from th)""")
with open(HERE / 'keys-matched.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['name', 'key', 'label', 'theses'])
    w.writerows(db.execute("select pk.name, pk.key, pk.label, count(distinct item) n from pk left join hit on hit.key=pk.key group by all having n>0 order by 1, n desc").fetchall())
EN = "country in ('US','GB','CA')"   # includes Quebec; fine for a first pass
win = "case when year<2015 then 'a' when year<2020 then 'b' else 'c' end"
den = dict(db.execute(f"select {win}, count(*) from th where {EN} group by 1").fetchall())
denall = db.execute("select count(*) from th where year>=2020").fetchone()[0]
subn = dict(db.execute(f"select prim, count(*) from th where {EN} group by 1 having count(*)>=100").fetchall())
rows = []
for n, g in names:
    r = dict(db.execute(f"select {win}, count(distinct item) from hit join th on th.key=item where name=? and {EN} group by 1", [n]).fetchall())
    allc = db.execute("select count(distinct item) from hit join th on th.key=item where name=? and year>=2020", [n]).fetchone()[0]
    sub = dict(db.execute(f"select prim, count(distinct item) from hit join th on th.key=item where name=? and {EN} group by 1", [n]).fetchall())
    sh = {s: sub.get(s, 0) / subn[s] for s in subn}; top = max(sh, key=sh.get) if sh else ''
    tot = sum(r.values())
    rows.append(dict(name=n, group=g, en_2010_14=r.get('a', 0), en_2015_19=r.get('b', 0), en_2020_25=r.get('c', 0),
        pct_2010_14=round(100 * r.get('a', 0) / den['a'], 1), pct_2015_19=round(100 * r.get('b', 0) / den['b'], 1), pct_2020_25=round(100 * r.get('c', 0) / den['c'], 1),
        all_countries_2020_25_pct=round(100 * allc / denall, 1), top_subfield=top, top_subfield_pct=round(100 * sh[top], 1) if top else 0,
        share_of_citers_in_top_subfield=round(100 * sub.get(top, 0) / tot) if tot else 0, subfields_ge5pct=sum(v >= 0.05 for v in sh.values()), of_subfields=len(subn)))
rows.sort(key=lambda r: -r['pct_2020_25'])
with open(HERE / 'dents.csv', 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print('denominators EN', den, 'all 2020+', denall)
for r in rows: print(f"{r['name']:24} {r['pct_2010_14']:5} {r['pct_2015_19']:5} {r['pct_2020_25']:5} | all {r['all_countries_2020_25_pct']:5} | {r['top_subfield']} {r['top_subfield_pct']} | {r['subfields_ge5pct']}/{r['of_subfields']}")
