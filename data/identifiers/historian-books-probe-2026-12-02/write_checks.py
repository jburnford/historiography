"""Hand-check verdicts (2026-12-02; judged from title, publisher, year and the key's label, signals, life years and
earlier titles; no web lookups). person: y = plausibly the graph's person, u = unclear, n = another person.
history: y = history, a = adjacent (literary / art / music / religious / legal history, history education, archaeology,
classics, history of philosophy), n = not history. Writes sample-checked.csv and sample-checked-o2.csv."""
import csv
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = Path(sys.argv[1])          # folder holding the draws written by analyse.py (sample-draw.csv) and the extra O2 draw
V = """1 y y|2 y a|3 y y|4 y a|5 y y|6 y a|7 y y|8 y y|9 y n|10 u a|11 y y|12 y y|13 y y|14 y y|15 y a|16 y y|17 y y|18 y a|19 y y|20 y y
21 y a|22 y y|23 y y|24 y y|25 u a|26 y a|27 y y|28 y a|29 y y|30 y y|31 y y|32 y y|33 y y|34 n a|35 n n|36 y y|37 u n|38 y y|39 y y
40 n n|41 n n|42 n n|43 n n|44 n a|45 n n|46 y y|47 y y|48 n n|49 n n|50 n n|51 n n|52 n a|53 n a|54 n n|55 n n|56 n a|57 n n|58 n n
59 n n|60 n n|61 u a|62 n n|63 u n|64 n n|65 y n|66 u n|67 u n|68 y a|69 n n|70 u a|71 y a|72 y a|73 y a|74 u a|75 y a|76 y a|77 u a
78 y a|79 y y|80 u a|81 n n|82 u n|83 y a|84 y a|85 y a|86 y y|87 y y|88 u n|89 y a|90 n n|91 y n|92 y y|93 y a|94 n n|95 n n|96 y y
97 y a|98 y n|99 y a|100 y y|101 n n|102 u n|103 n n|104 n n|105 n n|106 u a|107 n n|108 n a|109 n n|110 n n|111 n n|112 n n|113 y a
114 n n|115 n n|116 n n|117 n n|118 n n|119 u n|120 n n|121 n n|122 n n|123 n n|124 n n|125 n n|126 y a|127 n n|128 y y|129 n n|130 n n
131 n n|132 n a|133 n n|134 n a|135 n n|136 n n|137 n n|138 n n|139 n n|140 n n|141 y a|142 y y|143 y y|144 y a|145 y y|146 n n
147 y y|148 y a|149 n n|150 u n|151 n n|152 y y|153 y y|154 y y|155 y y|156 y y|157 y a|158 y a|159 y y|160 y a|161 y y|162 u n
163 y a|164 y y|165 n n|166 y y|167 y y|168 n n|169 y y|170 y y"""
ver = {}
for cell in V.replace('\n', '|').split('|'):
    r, p, h = cell.split()
    ver[r] = (p, h)
out = {}
for src, dst in ((SRC / 'sample-draw.csv', 'sample-checked.csv'), (SRC / 'sample-draw-o2.csv', 'sample-checked-o2.csv')):
    rows = list(csv.DictReader(open(src, encoding='utf-8')))
    for r in rows:
        r['person'], r['history'] = ver[r['row']]
        r.setdefault('draw', 'O2 rare name')
    with open(HERE / dst, 'w', newline='', encoding='utf-8') as fh:
        w = csv.DictWriter(fh, ['person', 'history'] + [c for c in rows[0] if c not in ('person', 'history')])
        w.writeheader()
        w.writerows(rows)
    out[dst] = rows
for dst, rows in out.items():
    by = {}
    for r in rows:
        by.setdefault(r['draw'], []).append(r)
    for d, rs in by.items():
        p, h = Counter(r['person'] for r in rs), Counter(r['history'] for r in rs)
        print(d, len(rs), 'person', dict(p), 'history', dict(h))
    o2 = [r for r in rows if r['draw'] == 'O2 rare name']
    if o2:
        keep = [r for r in o2 if not (r['confidence'] == 'thin' and r['signals'] == 'history-phd') and r['career'] != 'out']
        print('O2 kept by the L2 rule', len(keep), dict(Counter(r['person'] for r in keep)), dict(Counter(r['history'] for r in keep)))
