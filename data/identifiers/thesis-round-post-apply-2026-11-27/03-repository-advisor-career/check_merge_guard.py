"""Merge guard on the person merges of 03a/03b/03c (read-only; writes merge-guard.json beside this file).

    flock build/.heavy.lock python3 data/identifiers/thesis-round-post-apply-2026-11-27/03-repository-advisor-career/check_merge_guard.py
"""
import json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3] / 'scripts'))
import keylog_snapshot  # noqa: E402
from merge_guard import blocked_keys, pooled_keys, SINGLE_KEY_CHECKS  # noqa: E402

state = keylog_snapshot.read_state()
blocked = blocked_keys(state, ignore_single=SINGLE_KEY_CHECKS)
pooled = pooled_keys(state)
out = []
for name in ('03a-advisor-career-this-round', '03b-advisor-career-weak-employer', '03c-advisor-career-earlier-rounds'):
    for op in json.loads((HERE.parent / f'{name}.json').read_text())['ops']:
        if op['event'] != 'merge':
            continue
        ks = [op['key'], op['into']]
        live = {k: state.lookup(k) for k in ks}
        out.append(dict(file=name, key=op['key'], into=op['into'], labels=[state.keys[k]['label'] for k in ks], live=live,
                        blocked=[k for k in ks if k in blocked], pooled=[k for k in ks if k in pooled],
                        passes=not any(k in blocked for k in ks) and all(live[k] == [k] for k in ks)))
res = dict(cache_seq=state.seq, merges=out, passed=sum(o['passes'] for o in out), held=sum(not o['passes'] for o in out))
(HERE / 'merge-guard.json').write_text(json.dumps(res, indent=1, ensure_ascii=False))
print(json.dumps(dict(cache_seq=res['cache_seq'], passed=res['passed'], held=res['held'],
                      held_items=[o for o in out if not o['passes']]), indent=1, ensure_ascii=False))
