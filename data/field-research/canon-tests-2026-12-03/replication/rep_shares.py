"""Independent recompute for sheets 01 and 02 (claims ledger 2026-12-04). Uses rep.duckdb from base.py.
Thesis window by graph work.year; English theses = th.en; any eligibility (as the sheets' sample) and history_phd-only variant.
Article panel: JSTOR-parsed articles in journals (by exact journal string) with >=15 parsed articles in each window, English journals only
(non-English titles excluded by a hand list below)."""
import duckdb
db = duckdb.connect('/home/jic823/historiography/data/field-research/canon-tests-2026-12-03/replication/rep.duckdb')
db.execute("SET memory_limit='4GB'; SET threads=4")
WIN = "case when year between 2000 and 2004 then 0 when year between 2005 and 2009 then 1 when year between 2010 and 2014 then 2 when year between 2015 and 2019 then 3 when year between 2020 and 2025 then 4 end"
ELEVEN = ['p-380','p-384','p-709','p-131','p-392','p-1025','p-833','p-853','p-893','p-841','p-193']
RISE = {'Foucault':'p-422','JCScott':'p-636','Stoler':'p-78','Cooper':'p-445','WJohnson':'p-1400','Beckert':'p-1330','Trouillot':'p-994','Hartman':'p-1244','Wolfe':'p-1078','Chakrabarty':'p-308'}
NONEN = ['Annales','Revue','Studi','Quaderni','Geschichte','Zeitschrift','Historia Social','Vingt','Mouvement','Clio. Femmes','Archivio','20 & 21','Historical Social Research','Clio']
db.execute(f"create or replace temp table T as select key item, {WIN} w, eligibility, country from th where en and year between 2000 and 2025")
db.execute("create or replace temp table TP as select T.*, person from T join thp on thp.item=T.item")
ne = ' and '.join(f"journal not ilike '%{x}%'" for x in NONEN)
db.execute(f"create or replace temp table A as select key item, journal, {WIN} w from ar where year between 2000 and 2025 and journal is not null and {ne}")
db.execute("create or replace temp table AP0 as select A.*, person from A join arp on arp.item=A.item")
db.execute("create or replace temp table PJ as select journal from (select journal,w,count(distinct item) n from AP0 group by all) group by 1 having count(*)=5 and min(n)>=15")
db.execute("create or replace temp table AP as select * from AP0 where journal in (select journal from PJ)")
print('panel journals', db.execute("select count(*) from PJ").fetchone(), db.execute("select list(journal) from PJ").fetchone())
el = "(" + ",".join(f"'{k}'" for k in ELEVEN) + ")"
for lab, tab in [('THESES all eligibility', 'TP'), ('THESES history_phd only', "(select * from TP where eligibility='history_phd')"), ('ARTICLES panel', 'AP')]:
    print('==', lab)
    print(db.execute(f"""select w, count(distinct item) n,
        round(100.0*count(distinct case when person in {el} then item end)/count(distinct item),1) pct_any11,
        round(1.0*count(case when person in {el} then 1 end)/count(distinct item),2) mean11,
        round(1.0*count(*)/count(distinct item),1) people_per_item,
        round(1e4*count(case when person in {el} then 1 end)/count(*),0) per10k
        from {tab} group by w order by w""").fetchall())
    for nm, k in [('Thompson','p-380'),('Hobsbawm','p-384'),('JoanScott','p-709'),('Anderson','p-131')] + list(RISE.items()):
        print(nm, db.execute(f"""select list(x order by w) from (select w, count(distinct case when person='{k}' then item end)::varchar||' ('||round(100.0*count(distinct case when person='{k}' then item end)/count(distinct item),1)||')' x from {tab} group by w)""").fetchone()[0])
print('non-history-phd in English thesis sample by window', db.execute("select w, eligibility, count(distinct item) from TP group by all order by 1,2").fetchall())
print('US share of thesis sample', db.execute("select w, count(distinct case when country='US' then item end), count(distinct item) from TP group by 1 order by 1").fetchall())
