"""tables.md from hits.parquet + strata.csv + people.csv.

For each stratum and each top-N (100, 400 by distinct citing items):
  people  = share of the N people in the group
  reach   = share of the stratum's citing items that cite >=1 group member
            from the top N (main measure)
  cites   = share of the top-N (item, person) hits that go to the group
Then theory-flagged non-historians by age at citation (window midpoint minus
birth year), theses vs JSTOR articles.
"""
import os
import duckdb
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
con = duckdb.connect()
con.execute("SET memory_limit='4GB'; SET threads=4")
hits = con.execute(f"SELECT * FROM read_parquet('{HERE}/hits.parquet')").df()
strata = pd.read_csv(f'{HERE}/strata.csv')
people = pd.read_csv(f'{HERE}/people.csv', dtype=str, keep_default_na=False)
ORDER = ['en_2000-04', 'en_2005-09', 'en_2010-14', 'en_2015-19', 'en_2020-25',
         'br_2010-25', 'fr_2010-25', 'jstor_1960s', 'jstor_1970s', 'jstor_1980s',
         'jstor_1990s', 'jstor_2000s', 'jstor_2010s']
MID = {'en_2000-04': 2002, 'en_2005-09': 2007, 'en_2010-14': 2012, 'en_2015-19': 2017,
       'en_2020-25': 2022.5, 'br_2010-25': 2017.5, 'fr_2010-25': 2017.5,
       'jstor_1960s': 1965, 'jstor_1970s': 1975, 'jstor_1980s': 1985,
       'jstor_1990s': 1995, 'jstor_2000s': 2005, 'jstor_2010s': 2015}
citing = dict(zip(strata.stratum, strata.citing_items))
P = people.set_index('key')
DISC = {'anth': 'anthropology', 'soc': 'sociology', 'phil': 'philosophy', 'lit': 'literature/cultural studies',
        'pol': 'political science/theory', 'econ': 'economics', 'geog': 'geography', 'law': 'law',
        'gend': 'gender studies', 'sci': 'sciences', 'rel': 'religion/theology', 'art': 'art history',
        'arch': 'architecture', 'clas': 'classics', 'other': 'other'}


def groups(k):
    r = P.loc[k]
    g = [('role', r.role)]
    if r.role_code == 'O':
        g.append(('discipline', DISC.get(r.discipline, r.discipline or 'unspecified')))
        if r.straddles_history:
            g.append(('flag', 'other discipline, straddles history'))
        else:
            g.append(('flag', 'other discipline, not straddling'))
    if r.theory:
        g.append(('flag', 'theory-flagged (any role)'))
        if r.role_code != 'H':
            g.append(('flag', 'theory-flagged non-historian'))
    return g


rows = []
for s in ORDER:
    rk = pd.to_numeric(people[f'rk_{s}'], errors='coerce')
    for N in (100, 400):
        top = set(people.key[rk <= N])
        h = hits[(hits.stratum == s) & hits.person.isin(top)]
        allhits = len(h)
        memb = {}
        for k in top:
            for g in groups(k):
                memb.setdefault(g, set()).add(k)
        for g, ks in memb.items():
            hg = h[h.person.isin(ks)]
            rows.append({'stratum': s, 'N': N, 'kind': g[0], 'group': g[1],
                         'people': len(ks) / len(top), 'reach': hg.item.nunique() / citing[s],
                         'cites': len(hg) / allhits})
T = pd.DataFrame(rows)
T.to_csv(f'{HERE}/tables_long.csv', index=False)


def pivot(kind, N, measure, cols=None):
    d = T[(T.kind == kind) & (T.N == N)].pivot(index='stratum', columns='group', values=measure).reindex(ORDER).fillna(0)
    if cols: d = d.reindex(columns=[c for c in cols if c in d.columns])
    else: d = d[d.max().sort_values(ascending=False).index]
    return d


def md(d, pct=True):
    out = ['| stratum | ' + ' | '.join(d.columns) + ' |', '|---' * (len(d.columns) + 1) + '|']
    for s, r in d.iterrows():
        out.append(f'| {s} | ' + ' | '.join(f'{100*v:.0f}' if pct else str(v) for v in r) + ' |')
    return '\n'.join(out)


ROLES = ['historian', 'other discipline', 'primary-source figure', 'pooled', 'unknown', 'institution']
FLAGS = ['other discipline, straddles history', 'other discipline, not straddling',
         'theory-flagged (any role)', 'theory-flagged non-historian']
L = ['# Who are the most-cited people? Shares by role, discipline and theory flag', '',
     'Built by make_tables.py from people.csv (hand codes), hits.parquet and strata.csv.',
     'All figures are percentages. **reach** = share of the stratum\'s citing items (theses or JSTOR articles '
     'with at least one parsed citation) that cite at least one group member from the top N; it is the main '
     'measure. **cites** = share of the top-N (item, person) pairs going to the group (each person counted '
     'once per item). **people** = share of the N names. Reach for different groups can add to more than 100.', '']
for N in (100, 400):
    for measure, title in (('reach', 'Reach'), ('cites', 'Citation share'), ('people', 'Share of names')):
        L += [f'## Top {N}: {title} by role', '', md(pivot('role', N, measure, ROLES)), '']
    for measure, title in (('reach', 'Reach'), ('cites', 'Citation share')):
        L += [f'## Top {N}: {title}, non-historian flags', '', md(pivot('flag', N, measure, FLAGS)), '']
    for measure, title in (('people', 'Share of names'), ('cites', 'Citation share'), ('reach', 'Reach')):
        L += [f'## Top {N}: {title} by discipline (other-discipline scholars only)', '', md(pivot('discipline', N, measure)), '']

# age at citation, theory-flagged non-historians, top 400 per stratum
BANDS = ['<50', '50-64', '65-79', '80+', 'dead', 'birth unknown']


def band(k, mid):
    r = P.loc[k]
    by = pd.to_numeric(r.birth_year, errors='coerce')
    if pd.isna(by) and r.birth_decade[:4].isdigit():
        by = int(r.birth_decade[:4]) + 5
    dy = pd.to_numeric(r.death_year, errors='coerce')
    if not pd.isna(dy) and dy < mid: return 'dead'
    if pd.isna(by): return 'birth unknown'
    a = mid - by
    if a >= 120: return 'dead'
    return '<50' if a < 50 else '50-64' if a < 65 else '65-79' if a < 80 else '80+'


arow = []
for s in ORDER:
    rk = pd.to_numeric(people[f'rk_{s}'], errors='coerce')
    top = people[(rk <= 400) & (people.theory == 'yes') & (people.role_code != 'H')].key
    h = hits[(hits.stratum == s) & hits.person.isin(set(top))]
    for b in BANDS:
        ks = {k for k in top if band(k, MID[s]) == b}
        hb = h[h.person.isin(ks)]
        arow.append({'stratum': s, 'band': b, 'people': len(ks), 'cites': len(hb),
                     'reach': hb.item.nunique() / citing[s]})
A = pd.DataFrame(arow)
A.to_csv(f'{HERE}/age_long.csv', index=False)
L += ['## Theory-flagged non-historians by age at citation (top 400 per stratum)', '',
      'Age = window midpoint minus birth year (en windows: mid-year; Brazil/France 2010-25: 2017.5; JSTOR decades: '
      'mid-decade). "dead" = death year before the midpoint (or born 120+ years before it). Hand birth decades '
      '(decade + 5) are used only where the graph has no birth year.', '']
for genre, pref in (('Theses', ('en_', 'br_', 'fr_')), ('JSTOR articles', ('jstor_',))):
    sub = A[A.stratum.str.startswith(pref)]
    for measure, title in (('people', 'number of people'), ('share', 'share of their citations (%)'), ('reach', 'reach (% of citing items)')):
        if measure == 'share':
            d = sub.pivot(index='stratum', columns='band', values='cites')
            d = (d.div(d.sum(axis=1), axis=0)).reindex(columns=BANDS)
            d = d.reindex([s for s in ORDER if s in d.index])
            L += [f'### {genre}: {title}', '', md(d), '']
        else:
            d = sub.pivot(index='stratum', columns='band', values=measure).reindex(columns=BANDS)
            d = d.reindex([s for s in ORDER if s in d.index])
            L += [f'### {genre}: {title}', '', md(d, pct=(measure == 'reach')), '']
    # pooled across strata
    tot = sub.groupby('band')[['people', 'cites']].sum().reindex(BANDS)
    L += [f'### {genre}: pooled over strata (person-strata and citation share)', '',
          '| band | person-strata | % of citations |', '|---|---|---|']
    for b, r in tot.iterrows():
        L.append(f'| {b} | {int(r.people)} | {100*r.cites/tot.cites.sum():.0f} |')
    L.append('')
open(f'{HERE}/tables.md', 'w', encoding='utf-8').write('\n'.join(L) + '\n')
print('\n'.join(L))
