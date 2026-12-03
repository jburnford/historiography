"""Shared pieces for the second supervision test (2026-12-03). See README.md in this folder."""
import re, unicodedata, collections, pickle, itertools
import numpy as np, scipy.sparse as sp
from nltk.corpus import stopwords
from nltk.stem.snowball import SnowballStemmer

LANGS = {'en': 'english', 'fr': 'french', 'pt': 'portuguese', 'es': 'spanish', 'de': 'german', 'it': 'italian',
         'sv': 'swedish', 'nl': 'dutch'}
STOP = {l: set(stopwords.words(n)) for l, n in LANGS.items()}
ALLSTOP = set().union(*STOP.values())
GENERIC = {'history', 'histories', 'historical', 'historia', 'histoire', 'historique', 'historico', 'historica',
           'geschichte', 'storia', 'study', 'studies', 'etude', 'estudo', 'estudio', 'case', 'thesis', 'tese',
           'these', 'dissertation', 'doctoral', 'phd', 'between', 'entre', 'century', 'siecle', 'seculo', 'siglo',
           'jahrhundert', 'secolo'}
STEM = {l: SnowballStemmer(n) for l, n in LANGS.items()}
DEPTH_EDGES = [20, 50, 100, 200, 10 ** 9]
DY_EDGES = [0, 2, 4, 6, 9, 13, 21, 31]          # bins: 0-1, 2-3, 4-5, 6-8, 9-12, 13-20, 21-30
T_FINE = [0, 1e-9, .025, .05, .075, .1, .125, .15, .175, .2, .25, .3, .35, .4, .5, .7, 1.01]
T_COARSE = [0, 1e-9, .05, .1, .2, .3, 1.01]
T_COARSE_LAB = ['0', '(0,.05)', '[.05,.1)', '[.1,.2)', '[.2,.3)', '[.3,1]']


def strip(s):
    return ''.join(c for c in unicodedata.normalize('NFKD', s.lower()) if not unicodedata.combining(c))


def lang_of(title):
    w = re.findall(r"[a-zà-ÿ]+", title.lower())
    sc = {l: sum(x in STOP[l] for x in w) for l in STOP}
    best = max(sc, key=sc.get)
    if sc[best] == 0: return 'en' if re.search(r'\b(the|of|and)\b', title.lower()) else 'xx'
    return best


def tokens(title, lang):
    st = STEM.get(lang)
    out = []
    for y in re.findall(r'\b(1[0-9]{3}|20[0-2][0-9])\b', title):       # period signal: decade and century tokens
        out += ['_d' + y[:3], '_c' + y[:2]]
    for w in re.findall(r'[a-z]{3,}', strip(title)):
        if w in ALLSTOP or w in GENERIC: continue
        out.append(st.stem(w) if st else w)
    return out


def load(path):
    return pickle.load(open(path, 'rb'))


def binary_matrix(rows, ids_index, keep):
    """rows: dict thesis -> iterable of items; keep: predicate on item. Returns csr (n x items), item list."""
    widx = {}; r = []; c = []
    for t, i in ids_index.items():
        for w in rows[t]:
            if keep(w):
                r.append(i); c.append(widx.setdefault(w, len(widx)))
    M = sp.csr_matrix((np.ones(len(r), np.float32), (r, c)), shape=(len(ids_index), len(widx)))
    M.data[:] = 1
    return M, list(widx)


def boot(sib, ctl, clus, B=1000, seed=7):
    """Ratio of sums (pairs weighted) and ratio of supervisor means (supervisors weighted equally), with
    percentile intervals from a bootstrap that resamples supervisors (clusters) with replacement."""
    sib = np.asarray(sib, float); ctl = np.asarray(ctl, float)
    u, inv = np.unique(np.asarray(clus), return_inverse=True)
    k = len(u)
    if k < 10: return None
    S = np.bincount(inv, sib, k); C = np.bincount(inv, ctl, k); N = np.bincount(inv, minlength=k).astype(float)
    ms, mc = S / N, C / N
    rs = np.random.RandomState(seed)
    W = rs.multinomial(k, np.ones(k) / k, size=B).astype(float)
    rp = (W @ S) / (W @ C); re_ = (W @ ms) / (W @ mc)
    dif = (W @ S - W @ C) / (W @ N)
    f = lambda x: [round(float(np.percentile(x, 2.5)), 3), round(float(np.percentile(x, 97.5)), 3)]
    return dict(pairs=int(len(sib)), supervisors=int(k), ratio=round(float(S.sum() / C.sum()), 3), ci=f(rp),
                ratio_sup_equal=round(float(ms.mean() / mc.mean()), 3), ci_sup_equal=f(re_),
                mean_sib=round(float(sib.mean()), 5), mean_ctl=round(float(ctl.mean()), 5),
                diff=round(float(sib.mean() - ctl.mean()), 5), ci_diff=[round(float(np.percentile(dif, 2.5)), 5), round(float(np.percentile(dif, 97.5)), 5)],
                top10pct_sup_pair_share=round(float(np.sort(N)[::-1][:max(1, k // 10)].sum() / N.sum()), 3))
