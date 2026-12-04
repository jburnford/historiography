"""Adds a `resolution` column to ahr-evidence/claims-ledger.csv recording what the 2026-12-04 correction pass did with
each claim (numbers refer to the table in ahr-evidence/corrections-2026-12-04.md). Rows not listed get
'no change needed' (matches output, nothing flagged) or 'flag noted; no change' (matches output, flag left as is)."""
import csv
P = '/home/jic823/historiography/data/field-research/ahr-evidence/claims-ledger.csv'
FIX = {
 '01-02': 'fixed: headline restated with full-bibliography and equal-length series (corrections #1, #2)',
 '01-05': 'fixed: article panel defined; differs from 18-journal panel (#7)',
 '01-12': 'fixed: plain terms qualified for capture and length (#3)',
 '01-14': 'fixed: trap text says most lengthening is better recovery (#4)',
 '01-15': 'fixed: Survived bullet moved to Open as false (#5)',
 '01-16': 'fixed: half Canadian -> 40% (130 of 328) (#6)',
 '02-02': 'fixed: article panel and 2020-22 end stated (#15)',
 '02-03': 'fixed: range one in 26 to one in 9 (#10)',
 '02-06': 'fixed: Trouillot 1.96x; equal-length figures added (#12)',
 '02-07': 'fixed: limited to rise since 2010-14 for the five names (#11)',
 '02-10': 'fixed: Beckert row without forum pieces added (19/85/92) (#13)',
 '03-02': 'fixed: Canada defined as including Quebec (#17)',
 '03-04': 'fixed: 59 -> 58 with the three figures explained (#17)',
 '03-08': 'not fixed: one-thesis difference between two source files; sheet matches README',
 '03-10': 'fixed: Hobsbawm sentence reversed to match sheet 10 and international audit (#16)',
 '03-13': 'fixed: marked as from notes only; current 27.3% (#19)',
 '04-01': 'fixed: rerun 28% -> 75% added beside report figure (#23)',
 '04-02': 'fixed: about 20 per REPORT.md; rerun 18.3-20.1 added (#22)',
 '04-03': 'fixed: about 8 per REPORT.md; rerun 3.6-7.6 by window (#21)',
 '04-04': 'fixed: replaced by audit rerun 6.3 -> 2.9 with journal list on file (#20)',
 '04-05': 'fixed: replaced by audit rerun 5.8 -> 3.4 (#20)',
 '04-06': 'fixed: replaced by audit rerun mixed 6.3 -> 6.2, parsed 5.8 -> 5.3; "no change" removed (#20)',
 '04-07': 'fixed: absence attributed to JSTOR full-text set; journals spelled out (#24)',
 '05-01': 'fixed: 2,040 vs 2,008 explained (#29)',
 '05-04': 'fixed: "no earlier age of common reference" withdrawn; 7.3% out-of-sample added (#26, #30)',
 '05-09': 'fixed: depth and list stated beside each figure; cross-reference to sheet 12 (#27, #28)',
 '06-01': 'fixed: larger-pick row 8.6 -> 4.2 and rerun 9.0 -> 4.6 added (#34, #35)',
 '06-03': 'flag noted: rerun panel (20 journals, 797 per decade) shown as its own row (#35)',
 '06-04': 'fixed: audit rerun 0.85 (0.70-1.05) added (#39)',
 '06-05': 'fixed: row renamed (parsed names, not printed); residue 14% vs 7% noted (#36)',
 '06-08': 'fixed: all six turnover figures given (#37)',
 '06-09': 'fixed: "three times as likely" withdrawn; share-of-citations wording, 2-3x by pick size, reach -23.6 points (#34, #40)',
 '06-13': 'fixed: country rows added to printed-audit table (#33)',
 '06-21': 'fixed: claim and table give the by-country result; Canada drives pooled fall, US rises; 20 theses per cell (#32, #33)',
 '06-22': 'fixed: matching-audit design named; 76 attributed to rebuild design (#38)',
 '07-02': 'fixed: pair counts per row added (#45)',
 '07-06': 'fixed: 4,889 English pairs (70%) stated (#45); not rerun (needs title-embedding pipeline)',
 '07-08': 'fixed: strict-comparison figures 17.0% vs 11.1% beside headline; 18.1/3.8 labelled looser (#44, #47)',
 '07-10': 'fixed: labelled as against looser pairs; side recorded for about half (#50)',
 '07-21': 'fixed: 122 of 175 Brazilian stated in table (#48)',
 '07-22': 'fixed: 119 pairs, about two-thirds Brazilian; English titles 1.6 on 40 pairs beside it (#48, #51); not rerun',
 '07-24': 'fixed: conditions of the 40-pair step spelled out (#49)',
 '08-02': 'fixed: same language model twice; 25 of 35 other-discipline agreed; 108 of 110 historians (#53)',
 '08-06': 'fixed: outside theorist defined (#57)',
 '08-08': 'fixed: people per age row given; 2000-04 row 55 people (#54)',
 '08-09': 'fixed: Survived bullet moved to Open as false; group sizes stated (#52, #56)',
 '08-11': 'fixed: Davidoff cross-referenced in sheets 01 and 08 (#8, #59)',
 '09-02': 'fixed: Coulthard 48 and Hinton 73 citing items noted (#61)',
 '09-06': 'fixed: size gradient limited to the cohesion measure (#60)',
 '10-02': 'fixed: Weber 41% noted as close to half (#72)',
 '10-04': 'fixed: 5-10% -> 5-8% (#62)',
 '10-05': 'fixed: in every top 100 in 98.5-100% of trials (#62)',
 '10-08': 'fixed: three runs named (#63)',
 '10-09': 'fixed: home share range; career country of anyone, not historians (#63)',
 '10-10': 'fixed: Britain 3.5% added (#64)',
 '10-11': 'fixed: Britain figures added; line national not linguistic (#64)',
 '10-15': 'fixed: depth stated for US-GB (#67)',
 '10-18': 'fixed: 58 vs 59 within Quebec run; 65 not comparable (#65)',
 '10-19': 'fixed: candidates, 14 solid (#68)',
 '10-23': 'fixed: counts added; sheet 03 now agrees (#69)',
 '10-24': 'fixed: Said 57% of trials stated (#70)',
 '10-25': 'fixed: relabelled; Brazil 35 per tables.md; share of all entries added (#71)',
 '11-04': 'fixed: pooled figure limited to the ten groups read (#73, #75)',
 '11-06': 'fixed: five of six neighbouring; one working vs thin (#76)',
 '11-09': 'fixed: Beckert without 7 forum-only dissertations: 29/21/50 on 33 (audit counted 4) (#74)',
 '12-02': 'fixed: second coder named as a language model (#79)',
 '12-05': 'flag noted: general sensitivity note added; audit full-sample figure not copied (no output file) (#85)',
 '12-10': 'flag noted: general sensitivity note added (#85)',
 '12-13': 'fixed: a quarter to a half; Cronon 8 and Joan Scott 9 subfields (#82)',
 '12-17': 'fixed: 41 vs 32 (about 1.3x) beside 41 vs 13 (#78)',
 '12-19': 'fixed: depth and list stated; full-depth 28% and 78%; cross-reference to sheet 05 (#83)',
 '12-21': 'fixed: caveat corrected; reach not understated (352) (#80)',
 '12-23': 'fixed: Stoler and Richard White added; selection rule stated (#81)',
}
rows = list(csv.DictReader(open(P, newline='')))
fields = list(rows[0].keys())
if 'resolution' not in fields: fields.append('resolution')
for r in rows:
    if r['claim_id'] in FIX:
        r['resolution'] = FIX[r['claim_id']]
    elif r['status'] == 'matches output' and not (r.get('flags') or '').strip() and (r.get('difference_matters') or '').strip() in ('', 'no'):
        r['resolution'] = 'no change needed'
    else:
        r['resolution'] = 'flag noted; no change'
with open(P, 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerows(rows)
import collections
print(len(rows), collections.Counter(r['resolution'].split(':')[0].split(';')[0] for r in rows))
print('unused keys', [k for k in FIX if k not in {r['claim_id'] for r in rows}])
print('flag noted rows', [r['claim_id'] for r in rows if r['resolution'] == 'flag noted; no change'])
