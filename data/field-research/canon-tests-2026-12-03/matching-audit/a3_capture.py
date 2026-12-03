"""Part A.3: for the top 100 people of each window (keyed route, all sample theses of the window), what share of
their name-route citations does the keyed route capture? (DuckDB version: the first, dict-based version ran the
machine out of memory.)

Person key -> name keys: through the verified crosswalk (crosswalk.py): every (thesis, corpus work, graph work)
triple whose graph work has the person as AUTHORED author votes for the corpus work's name keys
(authored.csv.gz). A person's name keys are those with >= 20% of its votes (at most 3; at least the top one).
Capture, per window in which it is measured:
  theses:   of the sample theses citing any corpus work by one of the person's name keys (name route), the
            share whose keyed route credits the person;
  works:    of the (thesis, corpus work by a name key) citations, the share verified to a graph work the
            person AUTHORED.
Namesakes sharing a name key lower capture (the name route over-counts them); the theses figure is less hit.
Writes a3-capture.csv (summary), a3-capture-people.csv (per person), top100-keyed.csv and top100-name.csv.
"""
from common import G, CORPUS, OUT, connect, load_theses

db = connect()
load_theses(db)
V = OUT / 'crosswalk-verified.parquet'
db.execute(f"""create temp table kc as select distinct th.id, th.win, a."from" person from th
   join '{G}/cites.parquet' c on c."from"=th.key join '{G}/authored.parquet' a on a."to"=c."to" """)
db.execute(f"""create temp table sc as select s.dissertation_id id, th.win, s.work_id
   from read_csv('{CORPUS}/strict-citations.csv.gz', all_varchar=true) s join th on th.id=s.dissertation_id""")
db.execute(f"""create temp table nk as select distinct work_id, person_key nk from read_csv('{CORPUS}/authored.csv.gz', all_varchar=true)
   where work_id in (select work_id from sc) and person_key like '%|%'""")
db.execute(f"create temp table ver as select * from '{V}'")
db.execute(f"""create temp table au as select distinct "to" gkey, "from" person from '{G}/authored.parquet'
   where "to" in (select gkey from ver)""")
db.execute("create temp table nwin as select win, count(*) n from th group by 1")
db.execute("""create temp table topk as select * from (select *, row_number() over (partition by win order by n desc, person) rank
   from (select win, person, count(*) n from kc group by all)) where rank<=100""")
db.execute("""create temp table topn as select * from (select *, row_number() over (partition by win order by n desc, nk) rank
   from (select win, nk, count(distinct id) n from sc join nk using (work_id) group by all)) where rank<=100""")
db.execute(f"""copy (select t.win "window", rank, person "key", p.label, t.n theses_citing, round(t.n/nwin.n,4) share_of_window_theses
   from topk t join nwin using (win) left join '{G}/person.parquet' p on p.key=t.person order by 1,2) to '{OUT / 'top100-keyed.csv'}' (header)""")
db.execute(f"""copy (select t.win "window", rank, nk "key", cp.name as "label", t.n theses_citing, round(t.n/nwin.n,4) share_of_window_theses
   from topn t join nwin using (win) left join read_csv('{CORPUS}/cited-people.csv', all_varchar=true) cp on cp.person_key=t.nk
   order by 1,2) to '{OUT / 'top100-name.csv'}' (header)""")
db.execute("""create temp table votes as select au.person, nk.nk, count(*) v from ver join au using (gkey) join nk using (work_id)
   where au.person in (select person from topk) group by all""")
db.execute("""create temp table pn as select person, nk from (select person, nk, v, sum(v) over (partition by person) tot,
   row_number() over (partition by person order by v desc, nk) r from votes) where r=1 or (v>=0.2*tot and r<=3)""")
db.execute("create temp table vp as select distinct ver.id, ver.work_id, au.person from ver join au using (gkey) where au.person in (select person from topk)")
# name-route citations of each list person: (person, thesis, corpus work)
db.execute("""create temp table nc as select distinct pn.person, sc.id, sc.win, sc.work_id
   from pn join nk using (nk) join sc using (work_id)""")
db.execute("""create temp table ncw as select nc.*, (vp.person is not null) wcap from nc
   left join vp on vp.id=nc.id and vp.work_id=nc.work_id and vp.person=nc.person""")
db.execute("""create temp table nct as select person, id, win, count(*) wn, sum(wcap::int) wc from ncw group by all""")
db.execute("""create temp table cap as select n.*, (k.person is not null) tcap from nct n
   left join kc k on k.id=n.id and k.person=n.person""")
db.execute("""create temp table perp as select t.win list_window, t.rank, t.person, c.win measured_in,
   count(c.id) th_name, sum(c.tcap::int) th_cap, sum(c.wn) wn, sum(c.wc) wc
   from topk t left join cap c on c.person=t.person group by all""")
db.execute(f"""copy (select p.list_window "window", p.rank, p.person person_key, pp.label as "label",
   (select string_agg(nk, ';') from pn where pn.person=p.person) name_keys,
   p.th_name theses_name_route, (select count(*) from kc where kc.person=p.person and kc.win=p.list_window) theses_keyed_route,
   p.th_cap theses_both, round(p.th_cap/p.th_name,4) thesis_capture, p.wn work_citations_name_route,
   p.wc work_citations_captured, round(p.wc/p.wn,4) work_capture
   from perp p left join '{G}/person.parquet' pp on pp.key=p.person where p.measured_in=p.list_window order by 1,2)
   to '{OUT / 'a3-capture-people.csv'}' (header)""")
db.execute(f"""copy (select list_window, measured_in, sum(th_name) thesis_person_pairs_name_route, sum(th_cap) captured_by_keyed,
   round(sum(th_cap)/sum(th_name),4) capture_pooled, round(median(th_cap/th_name),4) capture_median_person,
   sum(wn) work_citations_name_route, sum(wc) work_citations_captured, round(sum(wc)/sum(wn),4) work_capture
   from perp where measured_in is not null group by all order by 1,2) to '{OUT / 'a3-capture.csv'}' (header)""")
print(open(OUT / 'a3-capture.csv').read())
