"""Print compact tables from title-test.json / cluster-sweep.json (2026-12-03)."""
import json, sys, os
D = os.path.dirname(os.path.abspath(__file__))
def f(b):
    if not b: return 'n/a'
    return f"{b['ratio']:.2f} [{b['ci'][0]:.2f}-{b['ci'][1]:.2f}] | eq {b['ratio_sup_equal']:.2f} [{b['ci_sup_equal'][0]:.2f}-{b['ci_sup_equal'][1]:.2f}] | n={b['pairs']} sup={b['supervisors']} | {b['mean_sib']:.4f} vs {b['mean_ctl']:.4f}"
R = json.load(open(D + '/title-test.json'))
for k, v in R.items():
    if not isinstance(v, dict): continue
    if 'cos_all' in v:
        print('##', k, '| coverage', v.get('coverage'), v.get('kept'), '/', v.get('sibling_pairs'))
        for o in ('cos_all', 'cos_rare', 'any_rare'): print('   ', o, f(v[o]))
        for cc, w in v.get('by_country', {}).items():
            print('     ', cc, '| all', f(w['cos_all']), '|| rare', f(w['cos_rare']) if w['cos_rare'] else 'n/a', '|| any', f(w['any_rare']) if w['any_rare'] else 'n/a')
    elif 'by' in v:
        print('##', k, '| coverage', v.get('coverage'))
        for g, w in v['by'].items():
            print('   ', g, '| all', f(w['cos_all'])); print('   ', ' ' * len(g), '| rare', f(w['cos_rare'])); print('   ', ' ' * len(g), '| anyrare', f(w['any_rare']))
    else: print('##', k, json.dumps(v))
if os.path.exists(D + '/cluster-sweep.json'):
    C = json.load(open(D + '/cluster-sweep.json'))
    for k, v in C['reference'].items(): print('## ref', k, f(v))
    for r in C['runs']:
        print(f"## K={r['K']} seed={r['seed']} sibpairs={r['sibling_pairs']} same-cluster {r['share_same_cluster']}")
        for s in r:
            if isinstance(r[s], dict) and 'all' in r[s]:
                print('   ', s, 'cov', r[s]['coverage'], '| all', f(r[s]['all']))
                print('       same-cl', f(r[s]['same_cluster_siblings']), '\n       cross-cl', f(r[s]['cross_cluster_siblings']), '\n       noflag', f(r[s]['without_flagged']))
