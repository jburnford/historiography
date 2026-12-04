"""Shared helpers for the by-subject tests (2026-12-03): thesis title codes as bitmasks.

Reads ../thesis-topics/topics.csv (period, region, subfield codes from thesis titles; codebook v2).
'not_determinable' never counts as a shared code. Subfield codes = primary + secondaries.
"""
import os
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
TOPICS = os.path.join(HERE, '..', 'thesis-topics', 'topics.csv')
ND = 'not_determinable'


def _split(s):
    return [x for x in (s.split('|') if isinstance(s, str) and s else []) if x and x != ND]


def load_topics():
    t = pd.read_csv(TOPICS, dtype=str, keep_default_na=False)
    per = sorted({c for s in t.periods for c in _split(s)})
    reg = sorted({c for s in t.regions for c in _split(s)})
    sub = sorted({c for s in list(t.primary) + list(t.secondaries) for c in _split(s)})
    assert len(per) < 63 and len(reg) < 63 and len(sub) < 63
    pi = {c: k for k, c in enumerate(per)}; ri = {c: k for k, c in enumerate(reg)}; si = {c: k for k, c in enumerate(sub)}
    mask = lambda cs, ix: int(sum(1 << ix[c] for c in set(cs)))
    t['pmask'] = [mask(_split(s), pi) for s in t.periods]
    t['rmask'] = [mask(_split(s), ri) for s in t.regions]
    t['smask'] = [mask(_split(a) + _split(b), si) for a, b in zip(t.primary, t.secondaries)]
    t['prim'] = [si[a] if a in si else -1 for a in t.primary]
    t['high'] = t.confidence == 'high'
    t['flagged'] = t['flags'].str.len() > 0
    t['pmask'] = t.pmask.astype(np.int64); t['rmask'] = t.rmask.astype(np.int64); t['smask'] = t.smask.astype(np.int64)
    return t, dict(periods=per, regions=reg, subfields=sub)


def popcount(x):
    x = np.asarray(x, dtype=np.int64).copy()
    c = np.zeros(x.shape, np.int8)
    while np.any(x):
        c += (x & 1).astype(np.int8); x >>= 1
    return c
