"""Print compact tables from sup-codes.json (task 1). usage: summarize_sup.py > sup-codes-tables.txt"""
import json, os
D = os.path.dirname(os.path.abspath(__file__))
R = json.load(open(D + '/sup-codes.json'))


def f(b):
    if not b or 'ratio' not in b: return 'n/a'
    return (f"{b['ratio']:.2f} [{b['ci'][0]:.2f}-{b['ci'][1]:.2f}] eq {b['ratio_sup_equal']:.2f} "
            f"[{b['ci_sup_equal'][0]:.2f}-{b['ci_sup_equal'][1]:.2f}] n={b['pairs']} sup={b['supervisors']} "
            f"({b['mean_sib']:.4f} vs {b['mean_ctl']:.4f})")


print('pairs within 5 years:', R['n_pairs_within_5y'], ' sibling pairs:', R['n_sibling_pairs_within_5y'], ' supervisors:', R['n_supervisors'])
print('\n# Selection side: share of pairs meeting each condition (within 5 years, same country and language)')
S = R['selection']
for g in ('siblings', 'non-siblings, same institution', 'non-siblings, other institution'):
    print(' ', g, {k: S[g][k] for k in ('sp', 'sr', 'ss', 'sameprim', 'a', 'b', 'a_inst', 'c', 'pairs')})
for k in ('sp', 'sr', 'ss', 'sameprim', 'a', 'b'):
    print('   siblings', k, S['siblings'][k], S['siblings'][k + '_ci'], 'eq', S['siblings'][k + '_eq'],
          'ratio to same-inst', S['siblings'][k + '_ratio_to_same_inst'], S['siblings'][k + '_ratio_to_same_inst_ci'])
for cc, v in S['by_country'].items():
    print('  ', cc, 'sib a/b', v['siblings']['a'], v['siblings']['b'], v['siblings']['pairs'], '| same-inst nonsib a/b', v['same_inst_nonsib']['a'], v['same_inst_nonsib']['b'])
print('   high-confidence both: sib', S['siblings_high_confidence_both'], '\n   same-inst', S['same_inst_nonsib_high_confidence_both'])
print('\n# Design X (anchor controls)')
for name, v in R['design_X_anchor'].items():
    if 'cos_all' not in v: print('##', name, v); continue
    print(f"## {name}: sibling pairs meeting condition {v['sibling_pairs_meeting_condition']}, with controls {v['with_controls']}, median controls/end {v['median_controls_per_end']}")
    for o in ('cos_all', 'cos_rare', 'any_rare'): print('   ', o, f(v[o]))
    for sub in ('English titles', 'both high confidence', 'no not-history/uninformative flag'):
        if v.get(sub): print('    [' + sub + '] all', f(v[sub]['cos_all']), '| any rare', f(v[sub]['any_rare']))
    for cc, w in v['by_country'].items():
        if w: print('     ', cc, 'all', f(w['cos_all']), '| rare', f(w['cos_rare']), '| any', f(w['any_rare']))
print('\n# Design S (stratified)')
for name, v in R['design_S_stratified'].items():
    print(f"## {name}: {v['kept']}/{v['sibling_pairs']}")
    for o in ('cos_all', 'cos_rare', 'any_rare'): print('   ', o, f(v[o]))
print('\n# Dose: number of shared facets, stratified + same institution')
for k, v in R['dose_shared_facets_stratified'].items():
    print(f"## {k} shared: {v['kept']}/{v['sibling_pairs']}")
    for o in ('cos_all', 'any_rare'): print('   ', o, f(v[o]))
