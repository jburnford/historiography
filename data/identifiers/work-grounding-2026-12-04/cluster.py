"""Step 1b-4: work clusters, mis-credits, year defects and reach tables for the top-N person keys.
Usage: python3 cluster.py <N> [allowed_evidence_types_comma_separated]
Reads cache/base.duckdb (base.py, wd_fetch.py, wd_idlookup.py, lc_records.py), build/graph parquet and the LC
uniform-title clusters of 2026-11-11. Writes CSVs to this folder (suffix '' for N=300, '-N' otherwise).
Nothing is written to the key log, data/keys or build/graph."""
import sys, csv, gzip, re, json, unicodedata, collections, duckdb
N = int(sys.argv[1]) if len(sys.argv) > 1 else 300
ALLOW = set(sys.argv[2].split(',')) if len(sys.argv) > 2 else None
SUF = '' if N == 300 else f'-{N}'
G = '/home/jic823/historiography/build/graph'
LCCL = '/home/jic823/historiography/data/identifiers/cited-works-translations-2026-11-11/lc-clusters.csv.gz'
db = duckdb.connect('cache/base.duckdb'); db.execute("SET memory_limit='4GB'; SET threads=4")
Q = lambda s, *a: db.execute(s, *a).fetchall()

# ---------- normalisation helpers ----------
ART = {'the', 'a', 'an', 'le', 'la', 'les', 'l', 'el', 'los', 'las', 'o', 'os', 'as', 'der', 'die', 'das', 'il', 'lo',
       'gli', 'i', 'un', 'une', 'uma', 'um', 'ein', 'eine'}
STOPTITLE = {'works', 'selected works', 'collected works', 'selected writings', 'writings', 'essays', 'selected essays',
             'obras', 'obras escolhidas', 'oeuvres', 'werke', 'gesammelte werke', 'introduction', 'preface', 'letters',
             'correspondence', 'papers', 'selections', 'textes choisis', 'dits et ecrits', 'obras completas',
             'oeuvres completes', 'complete works', 'collected papers', 'interview', 'reply', 'response', 'review',
             'untitled', 'foreword', 'afterword', 'conclusion', 'epilogue', 'prologue', 'history', 'historia'}
def fold(s):
    s = (s or '').replace('ß', 'ss').replace('æ', 'ae').replace('œ', 'oe').replace('Œ', 'oe')
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()
    s = s.replace('&', ' and ')
    return re.sub(r'\s+', ' ', re.sub(r'[^a-z0-9 ]', ' ', s)).strip()
def strip_art(t):
    w = t.split()
    while w and w[0] in ART and len(w) > 1: w = w[1:]
    return ' '.join(w)
def main_title(s):
    s = s or ''
    s = re.split(r'\s[:;/=]\s|[:;/=]\s|\.\s|\s\(', s, maxsplit=1)[0]
    return strip_art(fold(s))
def full_title(s): return strip_art(fold(s))
def usable(t): return t and t not in STOPTITLE and (len(t.split()) >= 2 or len(t) >= 8)
LANGW = {'eng': {'the', 'of', 'and', 'in', 'to', 'an', 'history', 'from', 'on', 'for', 'with', 'its', 'their'},
         'fre': {'le', 'la', 'les', 'des', 'du', 'et', 'l', 'histoire', 'sur', 'aux', 'au', 'une', 'pour', 'dans', 'd'},
         'por': {'o', 'os', 'da', 'do', 'das', 'dos', 'uma', 'historia', 'em', 'no', 'na', 'nos', 'para', 'sobre', 'e'},
         'spa': {'el', 'los', 'las', 'del', 'y', 'historia', 'en', 'una', 'por', 'para', 'sobre', 'al'},
         'ger': {'der', 'die', 'das', 'und', 'des', 'zur', 'zum', 'geschichte', 'im', 'den', 'dem', 'von', 'uber', 'eine', 'ein'},
         'ita': {'il', 'della', 'dei', 'delle', 'storia', 'gli', 'nel', 'nella', 'degli', 'e', 'di', 'per', 'una'}}
def guess_lang(s):
    raw = (s or '').lower(); w = set(fold(s).split())
    sc = {L: len(w & ws) for L, ws in LANGW.items()}
    if re.search(r'[ãõç]', raw): sc['por'] += 2
    if re.search(r'[äöüß]', raw): sc['ger'] += 2
    if re.search(r'[èêà]', raw): sc['fre'] += 1
    if re.search(r'[ñ¿]', raw): sc['spa'] += 2
    best = max(sc.values())
    if best == 0: return None
    top = [L for L, v in sc.items() if v == best]
    return top[0] if len(top) == 1 else None
WDLANG = {'Q1860': 'eng', 'Q150': 'fre', 'Q5146': 'por', 'Q1321': 'spa', 'Q188': 'ger', 'Q652': 'ita', 'Q7737': 'rus',
          'Q7411': 'dut', 'Q9027': 'swe', 'Q9035': 'dan', 'Q809': 'pol', 'Q7850': 'chi', 'Q5287': 'jpn', 'Q9056': 'cze',
          'Q9288': 'heb', 'Q13955': 'ara', 'Q256': 'tur', 'Q9083': 'cat', 'Q9168': 'per', 'Q397': 'lat', 'Q9129': 'gre',
          'Q9043': 'nor', 'Q1412': 'fin', 'Q9067': 'hun', 'Q7913': 'rum', 'Q9176': 'kor'}
def yr(s):
    m = re.match(r'-?(\d{3,4})', s or '')
    return int(m.group(1)) if m else None

# ---------- load our side ----------
top = Q("select rnk, person, theses, label, wd, lcnaf from top where rnk<=? order by rnk", [N])
persons = {p: dict(rnk=r, theses=t, label=l, wd=w, lcnaf=lc) for r, p, t, l, w, lc in top}
qid2person = collections.defaultdict(list)
for p, d in persons.items():
    if d['wd']: qid2person[d['wd']].append(p)
db.execute("create or replace temp table P as select person from top where rnk<=?", [N])
pw = Q("select person, wkey, role, role_basis from pw where person in (select person from P)")
keys = {k for _, k, _, _ in pw}
# neighbours via edition_of / same_work that are thesis-cited
ed = Q(f"""select "from","to",relation,route from '{G}/edition_of.parquet'""")
sw = Q(f"""select "from","to",basis from '{G}/same_work.parquet'""")
tcited = {r[0] for r in Q("select distinct wkey from tc")}
nb = set()
for a, b, *_ in ed + sw:
    if a in keys and b in tcited: nb.add(b)
    if b in keys and a in tcited: nb.add(a)
allkeys = keys | nb
db.execute("create or replace temp table K(k varchar)"); db.executemany("insert into K values (?)", [(k,) for k in allkeys])
W = {r[0]: dict(label=r[1], anchors=r[2] or [], kind=r[3], lccn=r[4], year=r[5], first_year=r[6], fyb=r[7], var=r[8] or [],
                isbn=r[9], res=r[10])
     for r in Q(f"""select key,label,anchors,kind,lccn,year,first_year,first_year_basis,variant_titles,isbn,resolution
                    from '{G}/work.parquet' where key in (select k from K)""")}
for k in allkeys:
    W.setdefault(k, dict(label=None, anchors=[k], kind=None, lccn=None, year=None, first_year=None, fyb=None, var=[], isbn=None, res='?'))
credits = collections.defaultdict(set)    # key -> persons (top-N) credited, any role
roles = collections.defaultdict(dict)     # key -> person -> role
for p, k, role, rb in pw: credits[k].add(p); roles[k][p] = (role, rb)
nauth = dict(Q(f"""select au."to", count(distinct au."from") from '{G}/authored.parquet' au where au."to" in (select k from K) group by 1"""))
cit = collections.defaultdict(set)
for t, k in Q("select thesis, wkey from tc where wkey in (select k from K)"): cit[k].add(t)
thesis_grp = {t: (g, y, c) for t, g, y, c in Q("select thesis, grp, tyear, country from thesis")}
def ids_of(k):
    out = set()
    for a in W[k]['anchors']:
        pre, _, v = a.partition(':')
        if pre in ('lccn', 'isbn', 'doi', 'oclc'): out.add((pre, v.lower().replace('-', '')))
    if W[k]['lccn']: out.add(('lccn', W[k]['lccn'].lower()))
    if W[k]['isbn']: out.add(('isbn', W[k]['isbn'].replace('-', '').lower()))
    return out
KID = {k: ids_of(k) for k in allkeys}

# ---------- LC records (title, year, language, main heading) from the local LC 2016 index ----------
LCR = {}
for lccn, title, year, lang, heading, uniform in Q('select lccn,title,"year",lang,heading,uniform from lc_rec'):
    LCR[lccn] = dict(title=title, year=year, lang=lang, heading=heading, uniform=uniform)
# LC uniform-title clusters (2026-11-11)
lcc_of = {}; lcc_info = {}
with gzip.open(LCCL, 'rt') as f:
    want = {v for k in allkeys for p, v in KID[k] if p == 'lccn'} | {k for k in allkeys}
    for r in csv.DictReader(f):
        if r['role'] == 'compilation': continue
        if r['lccn'] in want or r['graph_node'] in want:
            lcc_of.setdefault(r['lccn'], r['cluster_id'])
            lcc_info[r['lccn']] = r
# ---------- Wikidata side ----------
wd_items = collections.defaultdict(set)   # item -> {(person, role)}
for qp, it, role in Q("select person, item, role from wd_items where person in (select wd from top where rnk<=?)", [N]):
    for p in qid2person.get(qp, []): wd_items[it].add((p, role))
props = collections.defaultdict(lambda: collections.defaultdict(list))
for it, p, o, lang in Q("select item,p,o,lang from wd_props where item in (select distinct item from wd_items where person in (select wd from top where rnk<=?))", [N]):
    props[it][p].append((o, lang))
# identifier lookups for unmatched LCCNs/ISBNs (wd_idlookup.py), items + their P50
idl = Q("select item, idtype, idval, authors, p629 from wd_idl") if Q("select count(*) from information_schema.tables where table_name='wd_idl'")[0][0] else []
wd_id_index = collections.defaultdict(set)
for it, d in props.items():
    for p, typ in (('P1144', 'lccn'), ('P212', 'isbn'), ('P957', 'isbn'), ('P356', 'doi'), ('P243', 'oclc')):
        for o, _ in d.get(p, []): wd_id_index[(typ, o.lower().replace('-', '').replace(' ', ''))].add(it)
idl_authors = {}
for it, typ, val, authors, p629 in idl:
    wd_id_index[(typ, val)].add(it); idl_authors[it] = (set((authors or '').split()), p629)
def wd_titles(it):
    d = props.get(it, {})
    return [o for o, _ in d.get('label', [])] + [o for o, _ in d.get('P1476', [])]
def wd_year(it):
    ys = [yr(o) for o, _ in props.get(it, {}).get('P577', [])]; ys = [y for y in ys if y]
    return min(ys) if ys else None
def wd_lang(it):
    ls = [WDLANG.get(o, o) for o, _ in props.get(it, {}).get('P407', [])]
    return ls[0] if len(ls) == 1 else (None if not ls else ls[0])
def is_edition(it): return bool(props.get(it, {}).get('P629'))
# title index per person over author/edition items (not 'about', not editor-only)
ptitle = collections.defaultdict(lambda: collections.defaultdict(set))   # person -> title -> items
pabout = collections.defaultdict(lambda: collections.defaultdict(set))
for it, prs in wd_items.items():
    for p, role in prs:
        tgt = ptitle if role in ('author', 'edition') else pabout if role == 'about' else None
        if tgt is None: continue
        for t in wd_titles(it):
            for f in {main_title(t), full_title(t)}:
                if usable(f): tgt[p][f].add(it)

# ---------- union-find ----------
par = {}
def find(x):
    par.setdefault(x, x)
    while par[x] != x: par[x] = par[par[x]]; x = par[x]
    return x
def union(a, b): ra, rb = find(a), find(b); par[ra] = rb if ra != rb else rb
links = []   # (a, b, evidence, detail)
def link(a, b, ev, detail):
    links.append((a, b, ev, detail))
    if ALLOW is None or ev in ALLOW or ev.startswith('wd-internal'): union(a, b)
for k in allkeys: find(k)
for a, b, rel, route in ed:
    if a in allkeys and b in allkeys: link(a, b, 'graph-edition_of', f'{rel}:{route}')
for a, b, basis in sw:
    if a in allkeys and b in allkeys: link(a, b, 'graph-same_work', basis)
lcc_members = collections.defaultdict(set)
for k in allkeys:
    for p, v in KID[k]:
        if p == 'lccn' and v in lcc_of: lcc_members[lcc_of[v]].add(k)
for cid, ks in lcc_members.items():
    ks = sorted(ks)
    for b in ks[1:]: link(ks[0], b, 'lc-uniform-title', cid)
def toks(t): return {w for w in fold(t).split() if len(w) > 2}
def title_compatible(k, it):
    kt = [W[k]['label'] or ''] + list(W[k]['var'])
    wt = wd_titles(it) + [t for o, _ in props.get(it, {}).get('P629', []) for t in wd_titles(o)]
    for a in kt:
        ta = toks(main_title(a)) or toks(a)
        for b in wt:
            tb = toks(main_title(b)) or toks(b)
            if ta and tb and len(ta & tb) / min(len(ta), len(tb)) >= 0.5: return True
    return False
# Wikidata: identifiers, then titles (only among items tied to a credited person)
wd_hit = collections.defaultdict(set); wd_id_hit = collections.defaultdict(set)
for k in allkeys:
    for idt in KID[k]:
        for it in wd_id_index.get(idt, ()):
            if it in wd_items:
                if title_compatible(k, it):
                    link(k, 'wd:' + it, 'wd-identifier', f'{idt[0]}:{idt[1]}'); wd_hit[k].add(it); wd_id_hit[k].add(it)
                else:
                    link(k, 'wd:' + it, 'wd-identifier-title-mismatch', f'{idt[0]}:{idt[1]}')
for k in allkeys:
    if wd_hit[k]: continue
    ts = {main_title(W[k]['label']), full_title(W[k]['label'])} | {main_title(v) for v in W[k]['var']} | {full_title(v) for v in W[k]['var']}
    ts = {t for t in ts if usable(t)}
    for p in credits.get(k, ()):
        hits = set()
        for t in ts: hits |= ptitle[p].get(t, set())
        # collapse editions to their work when the work is in the hit set's family
        if hits:
            for it in hits: link(k, 'wd:' + it, 'wd-title', f'{p}')
            wd_hit[k] |= hits
# Wikidata internal edition structure
for it in wd_items:
    for o, _ in props.get(it, {}).get('P629', []):
        if o in wd_items: link('wd:' + it, 'wd:' + o, 'wd-internal-P629', '')
    for o, _ in props.get(it, {}).get('P747', []):
        if o in wd_items: link('wd:' + it, 'wd:' + o, 'wd-internal-P747', '')
# same main title among keys of one person (no other evidence)
for p in persons:
    byt = collections.defaultdict(set)
    for k in allkeys:
        if p in credits.get(k, ()):
            t = main_title(W[k]['label'])
            if usable(t) and len(t.split()) >= 2 and W[k]['kind'] not in ('article', 'review', 'chapter'): byt[t].add(k)
    for t, ks in byt.items():
        ks = sorted(ks)
        for b in ks[1:]: link(ks[0], b, 'same-title-same-person', t)

# ---------- assemble clusters ----------
comp = collections.defaultdict(set)
for x in list(par): comp[find(x)].add(x)
clusters = []
for root, mem in comp.items():
    ks = sorted(m for m in mem if not m.startswith('wd:'))
    if not ks: continue
    its = sorted(m[3:] for m in mem if m.startswith('wd:'))
    clusters.append((ks, its))
clusters.sort(key=lambda c: (-len(set().union(*[cit[k] for k in c[0]])), c[0][0]))
link_by_key = collections.defaultdict(list)
for a, b, ev, det in links:
    if ALLOW is not None and not (ev in ALLOW or ev.startswith('wd-internal')): continue
    link_by_key[a].append((b, ev, det)); link_by_key[b].append((a, ev, det))
cl_rows, mem_rows = [], []
key2cl = {}
for n, (ks, its) in enumerate(clusters, 1):
    cid = f'wc-{N}-{n:05d}'
    for k in ks: key2cl[k] = cid
    work_items = [i for i in its if not is_edition(i) and any(r == 'author' for _, r in wd_items.get(i, ()))]
    if not work_items:   # editions only: follow P629 upward
        up = {o for i in its for o, _ in props.get(i, {}).get('P629', [])}
        work_items = sorted(up)
    has_eds = {o for i in its for o, _ in props.get(i, {}).get('P629', [])} | {i for i in its if props.get(i, {}).get('P747')}
    def edition_class(i): return any(o == 'Q3331189' for o, _ in props.get(i, {}).get('P31', []))
    work_items = [i for i in work_items if re.match(r'^Q\d+$', i)]
    work_items = sorted(set(work_items), key=lambda i: (i not in has_eds, edition_class(i), wd_year(i) or 9999, int(i[1:])))
    qid = work_items[0] if work_items else ''
    conflict = len(work_items) > 1
    # original language and first year
    olang, fy, fyb = None, None, None
    if qid:
        olang = wd_lang(qid); fy = wd_year(qid); fyb = 'Wikidata publication date of the work item' if fy else None
    lc_orig = [lcc_info[v] for k in ks for p, v in KID[k] if p == 'lccn' and v in lcc_info]
    if not olang:
        ol = [r['original_lang'] for r in lc_orig if r['original_lang']]
        olang = collections.Counter(ol).most_common(1)[0][0] if ol else None
    ed_years = [(wd_year(i), i) for i in its if wd_year(i)]
    if fy is None and lc_orig:
        oy = [int(r['year']) for r in lc_orig if r['role'] == 'original' and (r['year'] or '').isdigit()]
        if oy: fy, fyb = min(oy), 'LC record marked original in the LC uniform-title cluster'
    if fy is None and ed_years:
        fy, fyb = min(ed_years)[0], 'earliest Wikidata edition date in the cluster'
    if fy is None:
        ys = [W[k]['year'] for k in ks if W[k]['year']]
        if ys: fy, fyb = min(ys), 'earliest catalogue year among our keys (weak)'
    # wd earlier edition can beat a late work date
    if fy and ed_years and min(ed_years)[0] < fy - 2 and fyb.startswith('Wikidata publication'):
        fyb += f' (an edition item says {min(ed_years)[0]})'
    # language per key
    klang = {}
    for k in ks:
        L, b = None, None
        prim = (W[k]['lccn'] or '').lower()
        cands = ([prim] if prim else []) + sorted(v for p, v in KID[k] if p == 'lccn' and v != prim)
        for v in cands:
            if v in LCR and LCR[v]['lang']: L, b = LCR[v]['lang'], 'LC record language'; break
        if not L:
            for it in wd_id_hit.get(k, ()):
                if wd_lang(it): L, b = wd_lang(it), 'Wikidata edition language (identifier match)'; break
        if not L:
            L = guess_lang(W[k]['label']); b = 'title words (guess)' if L else None
        klang[k] = (L, b)
    if not olang:
        firsts = sorted((W[k]['year'] or 9999, k) for k in ks)
        olang = klang[firsts[0][1]][0]
    labels = [W[k]['label'] for k in ks if W[k]['label']]
    otitle = ''
    if qid:
        d = props.get(qid, {}); tl = [o for o, l in d.get('P1476', [])]
        lab = {l: o for o, l in d.get('label', [])}
        LANG2 = {'eng': 'en', 'fre': 'fr', 'por': 'pt', 'spa': 'es', 'ger': 'de', 'ita': 'it', 'rus': 'ru'}
        tll = {l: o for o, l in d.get('P1476', [])}
        L2 = LANG2.get(olang, '')
        otitle = tll.get(L2) or lab.get(L2) or (tl[0] if tl else '') or lab.get('en', '')
    if not otitle:
        same = [k for k in ks if klang[k][0] == olang and W[k]['label']]
        otitle = W[min(same, key=lambda k: W[k]['year'] or 9999)]['label'] if same else (labels[0] if labels else ks[0])
    seen_ids, seen_ty = {}, {}
    reach = set().union(*[cit[k] for k in ks])
    big = max(ks, key=lambda k: len(cit[k]))
    whom = sorted({p for k in ks for p in credits.get(k, ())}, key=lambda p: persons[p]['rnk'])
    cl_rows.append(dict(cluster_id=cid, wikidata_work=qid, wd_conflict=('|'.join(work_items) if conflict else ''),
                        original_title=otitle, original_language=olang or '', first_year=fy or '', first_year_basis=fyb or '',
                        persons='|'.join(whom), person_labels='|'.join(persons[p]['label'] for p in whom),
                        n_member_keys=len(ks), n_wikidata_items=len(its), theses_all_members=len(reach),
                        largest_member_key=big, theses_largest_member=len(cit[big])))
    for k in sorted(ks, key=lambda k: (W[k]['year'] or 9999, k)):
        L, lb = klang[k]
        idkey = tuple(sorted(KID[k])); ty = (full_title(W[k]['label']), W[k]['year'])
        if idkey and idkey in seen_ids: rel = 'duplicate key'
        elif W[k]['label'] and ty in seen_ty and len(ks) > 1: rel = 'duplicate key'
        elif L and olang and L != olang: rel = 'translation'
        elif fy and W[k]['year'] and W[k]['year'] - fy > 2: rel = 'later edition'
        else: rel = 'original'
        if idkey: seen_ids.setdefault(idkey, k)
        seen_ty.setdefault(ty, k)
        ev = sorted({f'{e}' for _, e, _ in link_by_key.get(k, [])})
        det = '; '.join(sorted({f'{e}->{o}' + (f' ({d})' if d and e != 'wd-title' else '') for o, e, d in link_by_key.get(k, [])}))[:600]
        mem_rows.append(dict(cluster_id=cid, key=k, label=W[k]['label'] or '', kind=W[k]['kind'] or '', year=W[k]['year'] or '',
                             language=L or '', language_basis=lb or '', relation=rel if len(ks) > 1 or its else 'only member',
                             evidence='|'.join(ev) or 'none', evidence_detail=det, credited_to='|'.join(sorted(credits.get(k, ()))),
                             not_credited_to_cluster_person=str(not credits.get(k)), theses=len(cit[k])))
def wcsv(name, rows, fields=None):
    fields = fields or (list(rows[0].keys()) if rows else ['empty'])
    with open(name, 'w', newline='') as f:
        w = csv.DictWriter(f, fields); w.writeheader(); w.writerows(rows)
wcsv(f'work-clusters{SUF}.csv', cl_rows); wcsv(f'cluster-members{SUF}.csv', mem_rows)
# all candidate links (for validation and for the unverified file)
lrows = [dict(a=a, b=b, evidence=ev, detail=det) for a, b, ev, det in links if not ev.startswith('wd-internal')]
wcsv(f'cache/links{SUF}.csv', lrows)
json.dump({k: v for k, v in key2cl.items()}, open(f'cache/key2cl{SUF}.json', 'w'))

# ---------- mis-credits ----------
heads = collections.defaultdict(list)
for wk, heading, lcnaf, person, relators in Q(f"""select work, heading, lcnaf, person, relators from '{G}/printed_author.parquet'
                                               where work in (select k from K)"""):
    heads[wk].append((heading or '', lcnaf, person, relators or ''))
for k in keys:   # LC 2016 main headings (100/110/111) of the LCCNs the key holds
    for p_, v in KID[k]:
        if p_ == 'lccn' and v in LCR and LCR[v]['heading']:
            for h in LCR[v]['heading'].split(' ; '): heads[k].append((h, None, None, 'lc-100'))
def name_parts(lab):
    if ',' in lab: sur, given = lab.split(',', 1)
    else:
        w = lab.split(); sur, given = (w[-1], ' '.join(w[:-1])) if len(w) > 1 else (lab, '')
    return fold(sur), (fold(given)[:1] if given else '')
PARTICLES = {'van', 'von', 'de', 'da', 'del', 'della', 'der', 'den', 'du', 'des', 'le', 'la', 'di', 'dos', 'das', 'do', 'ten', 'ter', 'af'}
SUFFIX = {'jr', 'sr', 'ii', 'iii', 'iv'}
def heading_is(h, d, p):
    """Same person if the LC heading's surname words all occur in the person label and, when the heading has given
    names, at least one given-name initial agrees (lenient: prefers missing a namesake to inventing one)."""
    if (d['lcnaf'] and h[1] == d['lcnaf']) or (h[2] and h[2] == p): return True
    head = re.sub(r'\(.*?\)', ' ', re.sub(r',\s*(\d|ca\.|fl\.|b\.|d\.|active|approximately).*$', '', h[0]))
    nap = lambda x: re.sub(r"[’'ʻ`]", '', x or '')
    head = nap(head)
    sur, _, given = head.partition(',')
    st = [x for x in fold(sur).split() if x not in PARTICLES and x not in SUFFIX]
    gt = [x for x in fold(given).split() if x not in SUFFIX and x not in PARTICLES]
    lt = [x for x in fold(re.sub(r'\(.*?\)', ' ', nap(d['label']))).split() if x not in SUFFIX]
    if not st or not (set(st) <= set(lt) or st[-1] in lt): return False
    rest = {x[0] for x in lt if x not in st}
    return not gt or not rest or bool({x[0] for x in gt} & rest)
def title_core(lab):
    t = re.sub(r'\s/\s.*$', '', lab or '')
    m = re.search(r'[“"«‘](.+)', t) or re.search(r",\s*'(.+)", t)
    return m.group(1) if m else t
allcred = collections.defaultdict(list)
for wk, pk_, lb_, cl_ in Q(f"""select au."to", p.key, p.label, p.lcnaf from '{G}/authored.parquet' au join '{G}/person.parquet' p on p.key=au."from"
                             where au."to" in (select k from K)"""):
    allcred[wk].append((pk_, lb_ or '', cl_))
FORUM = re.compile(r'\b(forum|roundtable|round table|symposium|exchange|comments on|interchange|ahr conversation)\b', re.I)
ABOUTPAT = re.compile(r"(critical reader|companion|essays on|interview with|conversations? with|studies in|reconsidered|revisited|legacy|debate|the case of|effect|after |beyond |reading |readings|introduction to|handbook|anthology of criticism|festschrift|in honou?r of|essays for|essays presented)", re.I)
mis = []
for k in sorted(keys):
    for p in sorted(credits[k]):
        d = persons[p]; role, rb = roles[k][p]
        sur = name_parts(d['label'])[0]
        lab = W[k]['label'] or ''
        reasons = []
        if role and role != 'author':
            reasons.append(('d', f'credited role {role}' + (f' ({rb})' if rb else '')))
        hs = [h for h in heads.get(k, []) if h[0]]
        mine = [h for h in hs if heading_is(h, d, p)]
        co = [h for h in hs if any(heading_is(h, dict(lcnaf=cl_, label=lb_), pk_) for pk_, lb_, cl_ in allcred.get(k, []) if pk_ != p)]
        if hs and not mine and not co:
            reasons.append(('b', 'LC main heading is ' + '; '.join(sorted({h[0] for h in hs})[:2])))
        elif mine and role == 'author' and any(re.search(r'edit|ed\.|compil', h[3], re.I) for h in mine):
            reasons.append(('d', 'LC relator for this person: ' + mine[0][3]))
        for it in wd_hit.get(k, ()):
            if it in idl_authors and d['wd'] and idl_authors[it][0] and d['wd'] not in idl_authors[it][0]:
                reasons.append(('b', f'Wikidata item {it} (matched by LCCN) has author(s) {" ".join(sorted(idl_authors[it][0]))[:60]}'))
        about_hits = set()
        for t in {main_title(lab), full_title(lab)}:
            if usable(t): about_hits |= pabout[p].get(t, set())
        wd_auth = any(any(pp == p and rr in ('author', 'edition') for pp, rr in wd_items.get(r, ())) for r in wd_hit.get(k, ()))
        byline = fold(lab).startswith(fold(d['label'] or '#')) or fold(lab).startswith(sur + ' ')
        names = not byline and sur and len(sur) > 3 and re.search(r'\b' + re.escape(sur) + r'\b', fold(title_core(lab)))
        if about_hits and not mine and not wd_auth:
            reasons.append(('a', 'title matches a Wikidata item about this person: ' + ' '.join(sorted(about_hits)[:3])))
        elif names and not mine and not wd_auth and ABOUTPAT.search(lab):
            reasons.append(('a', 'title names the person in an about/edited-by-others form; no LC heading or Wikidata authorship for them'))
        elif names and not mine and not wd_auth and not hs:
            reasons.append(('a?', 'title names the person; no LC heading at all (possible, not removed)'))
        if W[k]['kind'] in ('article', 'review', 'chapter', 'other') and (nauth.get(k, 0) >= 4 or FORUM.search(lab)):
            reasons.append(('c', f'{nauth.get(k, 0)} credited people' + ('; forum-type title' if FORUM.search(lab) else '')))
        seen = set()
        for cls, why in reasons:
            if cls in seen: continue
            seen.add(cls)
            mis.append(dict(person=p, person_label=d['label'], rank=d['rnk'], key=k, label=lab, kind=W[k]['kind'] or '',
                            mis_class=cls, reason=why, theses=len(cit[k])))
wcsv(f'miscredits{SUF}.csv', mis, ['person', 'person_label', 'rank', 'key', 'label', 'kind', 'mis_class', 'reason', 'theses'])

# ---------- person reach before / after ----------
misk = collections.defaultdict(lambda: collections.defaultdict(set))
for m in mis: misk[m['person']][m['mis_class']].add(m['key'])
pr = []
for p, d in persons.items():
    ks = [k for k in keys if p in credits[k]]
    now = set().union(*[cit[k] for k in ks]) if ks else set()
    bad = set().union(*[v for c, v in misk[p].items() if c in 'ad']) if misk[p] else set()
    bad_all = set().union(*[v for c, v in misk[p].items() if c in 'abcd']) if misk[p] else set()
    after = set().union(*[cit[k] for k in ks if k not in bad]) if ks else set()
    row = dict(rank=d['rnk'], person=p, person_label=d['label'], wikidata=d['wd'] or '', theses_now=len(now), theses_after=len(after),
               change=len(after) - len(now),
               theses_after_also_removing_b_c=len(set().union(*[cit[k] for k in ks if k not in bad_all])) if ks else 0)
    for c in ('a', 'b', 'c', 'd', 'a?'):
        kk = misk[p][c]; row[f'theses_touched_{c}'] = len(set().union(*[cit[k] for k in kk])) if kk else 0
        row[f'keys_{c}'] = len(kk)
    pr.append(row)
wcsv(f'person-reach{SUF}.csv', sorted(pr, key=lambda r: r['rank']))

# ---------- year defects ----------
cl_by = {r['cluster_id']: r for r in cl_rows}
yd = []
for m in mem_rows:
    k = m['key']; c = cl_by[m['cluster_id']]
    if W[k]['first_year'] and c['first_year'] and c['first_year_basis'] and 'weak' not in c['first_year_basis'] \
            and abs(W[k]['first_year'] - c['first_year']) > 2:
        yd.append(dict(key=k, label=W[k]['label'] or '', first_year_now=W[k]['first_year'], first_year_basis_now=W[k]['fyb'] or '',
                       cluster_id=c['cluster_id'], cluster_first_year=c['first_year'], cluster_basis=c['first_year_basis'],
                       wikidata_work=c['wikidata_work'], theses=len(cit[k])))
wcsv(f'year-defects{SUF}.csv', sorted(yd, key=lambda r: -r['theses']))

# ---------- windows and country groups ----------
kc = dict(Q("select thesis, n from keyedcount"))
eligible = {t for t, n in kc.items() if n >= 10}
WIN = [(2000, 2009, '2000-09'), (2010, 2014, '2010-14'), (2015, 2019, '2015-19'), (2020, 2025, '2020-25')]
def win(y): return next((lab for a, b, lab in WIN if y and a <= y <= b), None)
den_w = collections.Counter(win(thesis_grp[t][1]) for t in eligible if t in thesis_grp and thesis_grp[t][0] == 'EN')
den_g = collections.Counter(thesis_grp[t][0] for t in eligible if t in thesis_grp)
creach = {}
for n, (ks, its) in enumerate(clusters, 1):
    creach[f'wc-{N}-{n:05d}'] = set().union(*[cit[k] for k in ks])
def topn(filt, n=100):
    sc = {c: len({t for t in s if filt(t)}) for c, s in creach.items()}
    return sorted(sc, key=lambda c: -sc[c])[:n], sc
en = lambda t: t in thesis_grp and thesis_grp[t][0] == 'EN'
top_en, sc_en = topn(lambda t: en(t) and t in eligible)
rows = []
for i, c in enumerate(top_en, 1):
    r = cl_by[c]; s = creach[c]
    row = dict(rank=i, cluster_id=c, wikidata_work=r['wikidata_work'], original_title=r['original_title'], first_year=r['first_year'],
               persons=r['person_labels'], en_theses_all_years=sc_en[c], largest_single_key_en=max(len({t for t in cit[k] if en(t) and t in eligible}) for k in [m['key'] for m in mem_rows if m['cluster_id'] == c]))
    for a, b, lab in WIN:
        x = len({t for t in s if en(t) and t in eligible and win(thesis_grp[t][1]) == lab})
        row[f'{lab}_theses'] = x; row[f'{lab}_share_pct'] = round(100 * x / den_w[lab], 2) if den_w[lab] else ''
        row[f'{lab}_denominator'] = den_w[lab]
    rows.append(row)
wcsv(f'top-works-by-window{SUF}.csv', rows)
top_all, sc_all = topn(lambda t: t in eligible)
rows = []
for i, c in enumerate(top_all, 1):
    r = cl_by[c]; s = creach[c]
    row = dict(rank=i, cluster_id=c, wikidata_work=r['wikidata_work'], original_title=r['original_title'], first_year=r['first_year'],
               persons=r['person_labels'], theses_all=sc_all[c])
    for g in ('EN', 'BR', 'FR', 'DE', 'other'):
        x = len({t for t in s if t in eligible and thesis_grp.get(t, ('?',))[0] == g})
        row[f'{g}_theses'] = x; row[f'{g}_share_pct'] = round(100 * x / den_g[g], 2) if den_g[g] else ''; row[f'{g}_denominator'] = den_g[g]
    rows.append(row)
wcsv(f'top-works-by-country{SUF}.csv', rows)

# ---------- summary ----------
tot_edges = Q("select count(*) from tc")[0][0]
clustered_keys = {k for ks, its in clusters if len(ks) > 1 or its for k in ks}
db.execute("create or replace temp table CK(k varchar)"); db.executemany("insert into CK values (?)", [(k,) for k in clustered_keys])
summ = dict(N=N, persons=len(persons), persons_with_qid=sum(1 for d in persons.values() if d['wd']),
            work_keys_credited=len(keys), neighbour_keys_added=len(nb), clusters=len(cl_rows),
            clusters_multi_member=sum(1 for r in cl_rows if r['n_member_keys'] > 1),
            clusters_with_qid=sum(1 for r in cl_rows if r['wikidata_work']),
            clusters_with_qid_conflict=sum(1 for r in cl_rows if r['wd_conflict']),
            thesis_edges_total=tot_edges, thesis_edges_on_member_keys=Q("select count(*) from tc where wkey in (select k from K)")[0][0],
            thesis_edges_on_clustered_keys=Q("select count(*) from tc where wkey in (select k from CK)")[0][0],
            thesis_edges_on_qid_clusters=Q("select count(*) from tc where wkey in (select k from K)")[0][0] and None,
            links_by_evidence=dict(collections.Counter(l['evidence'] for l in lrows)),
            relation_counts=dict(collections.Counter(m['relation'] for m in mem_rows)),
            miscredit_rows_by_class=dict(collections.Counter(m['mis_class'] for m in mis)),
            year_defects=len(yd), eligible_theses_en_by_window=dict(den_w), eligible_theses_by_group=dict(den_g),
            allowed_evidence=sorted(ALLOW) if ALLOW else 'all')
qk = {m['key'] for m in mem_rows if cl_by[m['cluster_id']]['wikidata_work']}
db.execute("create or replace temp table QK(k varchar)"); db.executemany("insert into QK values (?)", [(k,) for k in qk])
summ['thesis_edges_on_qid_clusters'] = Q("select count(*) from tc where wkey in (select k from QK)")[0][0]
json.dump(summ, open(f'summary{SUF}.json', 'w'), indent=1)
print(json.dumps(summ, indent=1))
