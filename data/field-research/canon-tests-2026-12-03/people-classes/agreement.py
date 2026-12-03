"""Per-field agreement between the first-pass codes (codes/batch_*.txt) and
the blind second pass on 150 random people (recode/recode_150.txt).
Writes recode/agreement.md and recode/disagreements.csv."""
import csv, glob, os
from collections import Counter
from merge_codes import read_codes

HERE = os.path.dirname(os.path.abspath(__file__))
first, _ = read_codes(sorted(glob.glob(os.path.join(HERE, 'codes', 'batch_*.txt'))))
second, _ = read_codes([os.path.join(HERE, 'recode', 'recode_150.txt')])
keys = [k for k in second]
assert len(keys) == 150 and all(k in first for k in keys)

FIELDS = ['role', 'disc1', 'straddles', 'theory', 'career_country',
          'first_work_decade', 'confidence']


def kappa(pairs):
    n = len(pairs)
    po = sum(a == b for a, b in pairs) / n
    ca, cb = Counter(a for a, _ in pairs), Counter(b for _, b in pairs)
    pe = sum(ca[c] * cb[c] for c in set(ca) | set(cb)) / n / n
    return (po - pe) / (1 - pe) if pe < 1 else float('nan')


def decade_close(a, b):
    try:
        return abs(int(a[:4]) - int(b[:4])) <= 10
    except ValueError:
        return a == b


lines = ['# Blind second pass: agreement on 150 random people', '',
         'Seed 20261203; second pass coded from key, label, graph life years and top works only.', '',
         '| field | agree | of | % | Cohen kappa |', '|---|---|---|---|---|']
dis = []
for f in FIELDS:
    pairs = [(first[k][f], second[k][f]) for k in keys]
    ag = sum(a == b for a, b in pairs)
    lines.append(f'| {f} | {ag} | 150 | {ag/1.5:.1f} | {kappa(pairs):.2f} |')
    for k, (a, b) in zip(keys, pairs):
        if a != b:
            dis.append({'key': k, 'field': f, 'first': a, 'second': b})
# derived: historian vs non-historian; discipline among people both call O
hp = [(first[k]['role'] == 'H', second[k]['role'] == 'H') for k in keys]
ag = sum(a == b for a, b in hp)
lines.append(f'| historian yes/no | {ag} | 150 | {ag/1.5:.1f} | {kappa(hp):.2f} |')
both_o = [k for k in keys if first[k]['role'] == 'O' and second[k]['role'] == 'O']
ag = sum(first[k]['disc1'] == second[k]['disc1'] for k in both_o)
lines.append(f'| disc1 where both say O | {ag} | {len(both_o)} | {100*ag/max(1,len(both_o)):.1f} | |')
fw = [k for k in keys if first[k]['first_work_decade'] and second[k]['first_work_decade']]
ag = sum(decade_close(first[k]['first_work_decade'], second[k]['first_work_decade']) for k in fw)
lines.append(f'| first_work_decade within one decade | {ag} | {len(fw)} | {100*ag/max(1,len(fw)):.1f} | |')
lines += ['', 'Role cross-tab (rows first pass, columns second pass):', '']
cats = sorted({first[k]['role'] for k in keys} | {second[k]['role'] for k in keys})
lines.append('| | ' + ' | '.join(cats) + ' |')
lines.append('|---' * (len(cats) + 1) + '|')
for a in cats:
    lines.append(f'| {a} | ' + ' | '.join(str(sum(first[k]['role'] == a and second[k]['role'] == b for k in keys)) for b in cats) + ' |')
lines += ['', 'Role disagreements:', '']
for k in keys:
    if first[k]['role'] != second[k]['role']:
        lines.append(f"- {k}: first {first[k]['role']} {first[k]['disc1']} / second {second[k]['role']} {second[k]['disc1']} — {first[k]['area']}")
open(os.path.join(HERE, 'recode', 'agreement.md'), 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
with open(os.path.join(HERE, 'recode', 'disagreements.csv'), 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, fieldnames=['key', 'field', 'first', 'second'])
    w.writeheader(); w.writerows(dis)
print('\n'.join(lines))
