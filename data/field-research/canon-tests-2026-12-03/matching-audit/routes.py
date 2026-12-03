"""Load the two citation routes for the sample theses as sparse matrices.

keyed route: thesis key -> CITES -> graph work -> AUTHORED -> person key (as in the canon tests).
name route:  dissertation id -> strict-citations.csv.gz -> corpus work id -> authored.csv.gz -> parsed name key,
             for every cited corpus work, whether or not the graph holds it or keys its author. Only name keys
             of the form surname|given count as people (bare keys such as 'a', 'in', 'vol', 'canada', 'anonymous'
             are parse residue or corporate; 14% of 2000-04 name-route rows against 7% later).
Both are built on the same theses (common.load_theses).
"""
import numpy as np
import scipy.sparse as sp
from common import G, CORPUS, connect, load_theses


def _mat(pairs, ri, cidx):
    r = [ri[a] for a, _ in pairs]
    c = [cidx.setdefault(b, len(cidx)) for _, b in pairs]
    m = sp.csr_matrix((np.ones(len(r), dtype=np.float32), (r, c)), shape=(len(ri), len(cidx)))
    m.data[:] = 1
    return m


def load(db=None):
    db = db or connect()
    th = load_theses(db)
    ids = [t[0] for t in th]
    ri = {t: i for i, t in enumerate(ids)}
    meta = {'id': np.array(ids), 'win': np.array([t[3] for t in th]), 'country': np.array([t[2] for t in th])}
    out = {}
    # keyed
    tw = db.execute(f"""select th.id, c."to" from th join '{G}/cites.parquet' c on c."from"=th.key""").fetchall()
    wp = db.execute(f"""select "to", "from" from '{G}/authored.parquet' where "to" in
                        (select c."to" from th join '{G}/cites.parquet' c on c."from"=th.key)""").fetchall()
    out['keyed'] = _route(tw, wp, ri)
    # name
    db.execute(f"""create or replace temp table sc as select dissertation_id id, work_id
                   from read_csv('{CORPUS}/strict-citations.csv.gz', all_varchar=true) where dissertation_id in (select id from th)""")
    tw = db.execute("select id, work_id from sc").fetchall()
    wp = db.execute(f"""select work_id, person_key from read_csv('{CORPUS}/authored.csv.gz', all_varchar=true)
                        where work_id in (select work_id from sc) and person_key like '%|%'""").fetchall()
    out['name'] = _route(tw, wp, ri)
    return meta, out, db


def _route(tw, wp, ri):
    widx, pidx = {}, {}
    W = _mat(tw, ri, widx)                       # theses x works
    pairs = [(w, p) for w, p in wp if w in widx]
    r = [widx[w] for w, _ in pairs]
    c = [pidx.setdefault(p, len(pidx)) for _, p in pairs]
    A = sp.csr_matrix((np.ones(len(r), dtype=np.float32), (r, c)), shape=(len(widx), len(pidx)))
    A.data[:] = 1
    M = (W @ A); M.data[:] = 1                   # theses x persons
    M = M.tocsr()
    attrib = W @ (np.asarray(A.sum(1)).ravel() > 0).astype(np.float32)
    return {'W': W.tocsr(), 'A': A.tocsr(), 'M': M, 'works': widx, 'persons': pidx,
            'pnames': np.array(list(pidx)), 'wnames': np.array(list(widx)),
            'n_people': np.asarray(M.sum(1)).ravel(), 'n_attrib': np.asarray(attrib).ravel()}
