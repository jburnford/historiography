"""Part A.1: coverage by window and country (English-language theses). Counts only.

Per window x country: theses; mean bibliography entries; mean cited corpus works (dissertations.csv
cited_works_in_graph = rows in strict-citations); mean cited graph works (CITES from the thesis key); share of
graph-cited works (per citation edge, pooled) with >= 1 AUTHORED person (the keyed route), with only a
LINKED_AUTHORED person (credited by the two-layer linkers but not used by the canon tests), with neither.
The no-AUTHORED citations are broken down by work.kind, by year band of the cited work, and by how many
theses in the whole graph (all countries) cite the work (1, 2-5, 6+).
Writes a1-coverage.csv, a1-unkeyed-breakdown.csv.
"""
import csv
from common import G, OUT, connect, load_theses

db = connect()
load_theses(db)
db.execute(f"""create temp table nth as select "to" w, count(distinct "from") n from '{G}/cites.parquet'
   where "from" in (select key from '{G}/work.parquet' where kind='thesis') group by 1""")
db.execute(f"""create temp table e as
  select th.id, th.country, th.win, c."to" w, wk.kind, coalesce(wk.first_year, wk.year) y,
         exists (select 1 from '{G}/authored.parquet' a where a."to"=c."to") keyed,
         exists (select 1 from '{G}/linked_authored.parquet' l where l."to"=c."to") linked,
         nth.n
  from th join '{G}/cites.parquet' c on c."from"=th.key join '{G}/work.parquet' wk on wk.key=c."to"
  left join nth on nth.w=c."to" """)
cols = ['win', 'country', 'theses', 'mean_bib_entries', 'mean_corpus_cited_works', 'corpus_over_bib',
        'mean_graph_cited_works', 'graph_over_corpus', 'share_keyed', 'share_linked_only', 'share_none',
        'mean_keyed_works_per_thesis', 'mean_thesis_share_keyed']
out = []
for grp in ("win, country", "win"):
    rows = db.execute(f"""
      with t as (select th.id, th.win, th.country, th.bib, th.corpus_n, count(e.w) g, sum(e.keyed::int) k,
                        sum((not e.keyed and e.linked)::int) l
                 from th left join e using (id) group by all)
      select {grp}, count(*), avg(bib), avg(corpus_n), sum(corpus_n)/sum(bib), avg(g), sum(g)/sum(corpus_n),
             sum(k)/sum(g), sum(l)/sum(g), 1-sum(k)/sum(g)-sum(l)/sum(g), avg(k), avg(k/nullif(g,0))
      from t group by all order by all""").fetchall()
    for r in rows:
        if grp == 'win':
            r = (r[0], 'ALL') + r[1:]
        out.append([r[0], r[1]] + [round(x, 4) if isinstance(x, float) else x for x in r[2:]])
with open(OUT / 'a1-coverage.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(cols); w.writerows(out)
for r in out:
    print(r)

band = """case when y is null then 'unknown' when y<1900 then '<1900' when y<1950 then '1900-49' when y<1980 then '1950-79'
          when y<2000 then '1980-99' when y<2010 then '2000-09' else '2010+' end"""
cit = "case when n<=1 then '1' when n<=5 then '2-5' else '6+' end"
rows = []
for dim, expr in (('kind', 'coalesce(kind,\'none\')'), ('year_band', band), ('cited_by_theses', cit)):
    for r in db.execute(f"""select win, country, {expr} v, count(*) n, sum((not keyed)::int) unkeyed
                            from e group by all order by all""").fetchall():
        rows.append([dim] + list(r))
    for r in db.execute(f"""select win, 'ALL', {expr} v, count(*) n, sum((not keyed)::int) unkeyed
                            from e group by all order by all""").fetchall():
        rows.append([dim] + list(r))
# shares: of unkeyed citations in window x country, what fraction falls in each value; and unkeyed rate within value
tot = {}
for d, wn, c, v, n, u in rows:
    tot[(d, wn, c)] = tot.get((d, wn, c), 0) + u
with open(OUT / 'a1-unkeyed-breakdown.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['dimension', 'win', 'country', 'value', 'citations', 'unkeyed', 'unkeyed_rate', 'share_of_unkeyed'])
    for d, wn, c, v, n, u in rows:
        w.writerow([d, wn, c, v, n, u, round(u / n, 4), round(u / tot[(d, wn, c)], 4)])
print(db.execute("select win, count(*), sum((not keyed)::int) from e group by 1 order by 1").fetchall())
