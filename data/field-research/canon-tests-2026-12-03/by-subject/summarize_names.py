"""Compact per-name table from canon_cells.py outputs (D=25, P=40 run). Writes canon-names-summary.csv.
Full-depth reach = share of half-B theses in a cell citing the person at all; cells as in canon_cells.py.
'spread' = effective number of cells (depth-equalised, equal thesis numbers) as a share of the null's (same thesis
numbers, cells drawn at random): 1 = as evenly spread as chance, lower = concentrated."""
import os, pandas as pd, numpy as np
H = os.path.dirname(os.path.abspath(__file__))
c = pd.read_csv(H + '/canon-names-cells-D25.csv'); d = pd.read_csv(H + '/canon-names-D25.csv')
rows = []
for p, g in d.groupby('person', sort=False):
    r = {'person': p, 'label': g.label.iloc[0], 'rank_in_pick_half': int(g['rank'].iloc[0]),
         'reach_full_halfB': g.reach_full.iloc[0]}
    for dim in ('subfield', 'period', 'region'):
        cc = c[(c.person == p) & (c.dim == dim)]; gg = g[g.dim == dim].iloc[0]
        r[f'{dim}_cells'] = len(cc)
        r[f'{dim}_cells_ge5pct'] = int((cc.reach_full >= .05).sum())
        r[f'{dim}_cells_zero'] = int((cc.reach_full == 0).sum())
        lo = cc.loc[cc.reach_full.idxmin()]; hi = cc.loc[cc.reach_full.idxmax()]
        r[f'{dim}_lowest'] = f"{lo.cell} {lo.reach_full:.3f}"; r[f'{dim}_highest'] = f"{hi.cell} {hi.reach_full:.3f}"
        r[f'{dim}_spread_vs_chance'] = round(gg.eff / gg.null_eff, 2)
    rows.append(r)
out = pd.DataFrame(rows).sort_values('rank_in_pick_half')
out.to_csv(H + '/canon-names-summary.csv', index=False)
pd.set_option('display.width', 250); pd.set_option('display.max_rows', 200)
print(out[['rank_in_pick_half', 'label', 'reach_full_halfB', 'subfield_cells_ge5pct', 'subfield_cells_zero', 'subfield_highest',
           'subfield_spread_vs_chance', 'period_cells_ge5pct', 'region_cells_ge5pct', 'region_spread_vs_chance']].to_string(index=False))
