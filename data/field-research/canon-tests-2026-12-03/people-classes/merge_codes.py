"""Merge hand codes (codes/batch_*.txt) with list.csv into people.csv,
and problems_notes.txt into problems.csv.

Code line: key|role|disc1|disc2|straddles|area|career_country|birth_decade|
           death_year|first_work_decade|theory|confidence|basis|note
Two known slips in the hand files are repaired here, not in the files:
  * 15-field lines with an extra empty field after `straddles` (O rows
    written as disc1|||| area) -> drop field 5;
  * 15-field X (pooled) lines with an extra empty after the country -> drop
    field 7.
Duplicate code lines for one key: the first wins (reported).
Life years: graph (list.csv birth/death) first, hand values only if the
graph has none.
"""
import csv, glob, os, sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
COLS = ['key', 'role', 'disc1', 'disc2', 'straddles', 'area', 'career_country',
        'birth_decade', 'death_year', 'first_work_decade', 'theory',
        'confidence', 'basis', 'note']
ROLE = {'H': 'historian', 'O': 'other discipline', 'P': 'primary-source figure',
        'I': 'institution', 'X': 'pooled', 'U': 'unknown'}


def read_codes(paths):
    codes, log = {}, Counter()
    for p in paths:
        for ln, line in enumerate(open(p, encoding='utf-8'), 1):
            line = line.rstrip('\n')
            if not line.strip() or line.startswith('#'):
                continue
            f = line.split('|')
            if len(f) == 15:
                if f[1] == 'X' and f[7] == '':
                    del f[7]; log['repaired X extra field'] += 1
                elif f[5] == '':
                    del f[5]; log['repaired extra field after straddles'] += 1
            if len(f) != 14:
                sys.exit(f'bad field count {len(f)} in {p}:{ln}: {line}')
            r = dict(zip(COLS, f))
            if r['role'] not in ROLE:
                sys.exit(f'bad role in {p}:{ln}: {line}')
            if r['key'] in codes:
                log['duplicate code line (first kept)'] += 1
                print('  duplicate code line:', r['key'], os.path.basename(p))
                continue
            r['batch'] = os.path.basename(p)
            codes[r['key']] = r
    return codes, log


def main():
    codes, log = read_codes(sorted(glob.glob(os.path.join(HERE, 'codes', 'batch_*.txt'))))
    lst = list(csv.DictReader(open(os.path.join(HERE, 'list.csv'), encoding='utf-8')))
    lkeys = {r['key'] for r in lst}
    extra = set(codes) - lkeys
    missing = [r['key'] for r in lst if r['key'] not in codes]
    nstrata = [c for c in lst[0] if (c.startswith('n_') and c != 'n_works_cited') or c.startswith('rk_')]
    out = []
    for r in lst:
        c = codes.get(r['key'], {})
        role = c.get('role', 'U')
        gb = r.get('birth') or ''
        gd = r.get('death') or ''
        bd = c.get('birth_decade', '')
        birth_year = gb if gb else ''
        birth_decade = (str(int(float(gb)) // 10 * 10) + 's') if gb else bd
        death = gd if gd else c.get('death_year', '')
        out.append({
            'key': r['key'], 'label': r['label'],
            'role': ROLE[role], 'role_code': role,
            'discipline': c.get('disc1', ''), 'discipline2': c.get('disc2', ''),
            'straddles_history': 'yes' if c.get('straddles') == 'S' else '',
            'main_area': c.get('area', ''), 'career_country': c.get('career_country', ''),
            'birth_year': birth_year, 'birth_decade': birth_decade,
            'birth_source': 'graph' if gb else ('hand' if bd else ''),
            'death_year': death, 'death_source': 'graph' if gd else ('hand' if c.get('death_year') else ''),
            'first_work_decade': c.get('first_work_decade', ''),
            'theory': 'yes' if c.get('theory') == 'T' else '',
            'confidence': {'h': 'high', 'm': 'medium', 'l': 'low'}.get(c.get('confidence', ''), 'none'),
            'basis': {'K': 'own knowledge', 'G': 'graph anchors'}.get(c.get('basis', ''), c.get('basis', '')),
            'note': c.get('note', ''),
            'wd': r.get('wd', ''), 'lcnaf': r.get('lcnaf', ''),
            'auto_role': r.get('auto_role', ''),
            'best_rank': r['best_rank'], 'best_stratum': r['best_stratum'],
            **{k: r[k] for k in nstrata},
            'work1': r.get('work1', ''), 'work2': r.get('work2', ''), 'work3': r.get('work3', ''),
        })
    with open(os.path.join(HERE, 'people.csv'), 'w', newline='', encoding='utf-8') as fh:
        w = csv.DictWriter(fh, fieldnames=list(out[0]))
        w.writeheader(); w.writerows(out)

    # problems
    probs = []
    for line in open(os.path.join(HERE, 'codes', 'problems_notes.txt'), encoding='utf-8'):
        line = line.rstrip('\n')
        if not line.strip() or line.startswith('#'):
            continue
        k, t, o, ev = (line.split('|', 3) + ['', '', ''])[:4]
        lab = {r['key']: r['label'] for r in lst}
        probs.append({'key': k, 'label': lab.get(k, ''), 'type': t,
                      'other_key': o, 'other_label': lab.get(o, ''), 'evidence': ev})
    with open(os.path.join(HERE, 'problems.csv'), 'w', newline='', encoding='utf-8') as fh:
        w = csv.DictWriter(fh, fieldnames=['key', 'label', 'type', 'other_key', 'other_label', 'evidence'])
        w.writeheader(); w.writerows(probs)

    print('list', len(lst), 'coded', len(lkeys & set(codes)), 'uncoded', len(missing), 'extra codes', len(extra))
    if missing: print('  uncoded:', missing[:50])
    if extra: print('  extra:', sorted(extra)[:50])
    for k, v in log.items(): print(' ', k, v)
    print('roles', Counter(r['role'] for r in out))
    print('confidence', Counter(r['confidence'] for r in out))
    print('problems', len(probs), Counter(p['type'] for p in probs), 'distinct keys', len({p['key'] for p in probs}))


if __name__ == '__main__':
    main()
