# Claims ledger for the AHR evidence sheets (2026-12-04)

`claims-ledger.csv` has one row for each checkable number or comparison in sheets 01–12: 182 claims. For each one it gives the
sheet's figure, the file it was checked against, the status, and, where a recomputation was done, the replication figure.
The replication scripts are in `canon-tests-2026-12-03/replication/`. They are new code written against `build/graph`: `base.py`,
`rep_shares.py`, `rep_depth_pairs.py`, `rep_canon.py`, `rep_sup.py`, `rep_sup_within.py`, `rep_people_intl.py`, `rep_misc.py`,
`rep_keys.py`, and `make_ledger.py`, which writes the CSV. `literature.md` was not checked.

*Added 2026-12-04, after the correction pass:* the CSV now has a `resolution` column (written by
`replication/add_resolution_2026_12_04.py`; rerunning `make_ledger.py` would drop it) saying what was done about each
claim. The corrections themselves, with old and new text and the file checked, are in `corrections-2026-12-04.md`.

## Counts

| status against the named output | claims |
| --- | --- |
| matches output | 160 |
| differs | 13 |
| source ambiguous | 6 |
| no source found | 3 |

| recomputation | claims |
| --- | --- |
| rerun independently (own query against the graph or the coded files) | 86 |
| not rerun (reason in the row) | 7 |
| not in the recomputed sample (checked against the source file only) | 89 |
| original script rerun | 0 |

Almost every number in the sheets copies its source table correctly. The independent reruns mostly land within a point or two
of the sheets: sheets 01 and 02 counts, sheet 05 pair shares, sheet 06 thesis canon share, the whole supervision series in
sheet 07 (5.1, 2.1, 1.6, 1.5, 1.3, and the 0.6 / 4.2 / 6.4 / 10 / 5.5 "for scale" figures), sheet 08 shares, the five-name
international core and the overlaps in sheet 10, and the 41 / 13 / 18 / 32 list transfer in sheet 12. The serious problems are
about what the numbers mean, not whether they were copied correctly.

## Problems, most damaging first

**1. Sheet 01, and the defence used in sheets 02 and 08: "theses cite the older names as often as twenty years ago" depends on
bibliography length.**
The sheet's reach figure (27% → 34% of theses citing one of the eleven names) is measured on full bibliographies, and the
recovered bibliographies nearly doubled (55 → 103 identified people per thesis). The sheet says, under "Survived", that the
thesis figures "do not depend on length". The authors' own `rebuild/README.md` says the opposite: reach at full depth rises
from 2000–04 "because early bibliographies are shorter". With every bibliography cut at random to the same length, the eleven
fall in theses as well:
- cut to 25 names: 15.1% → 11.7% (about a quarter lower);
- cut to 10 names: 8.0% → 5.1% (about a third lower).

The bibliography audit (sheet 06) shows that printed bibliographies grew only about 15% (311 → 359 entries), while the
pipeline's capture of printed entries rose from 51% to 76%. Most of the lengthening is therefore better recovery, not longer
reading, so early reach is under-counted. Sheet 08 makes the same "does not depend on length" claim for its "items citing at
least one" columns and contradicts it in its own Open section.

*Fix:* report reach at equal depth beside full depth. Restate the claim as "in theses the fall is smaller than in articles, or
unclear", not "steady". Delete the "Survived: longer bibliographies" lines in sheets 01 and 08.

**2. Sheets 03 and 10 contradict each other on Hobsbawm.**
- Sheet 03 says *Nations and Nationalism* leads in Canada, the United States, Britain and France.
- Sheet 10, and the audit it rests on (`international/README.md` section 4), says that finding is "Not supported". *The
  Invention of Tradition* (edited with Ranger, so not credited to Hobsbawm in the graph) leads on the printed-name count:
  United States 81 against 42, France 46 against 33, Britain in most windows.

*Fix:* remove the Hobsbawm sentence from sheet 03, or replace it with sheet 10's finding.

**3. Sheet 06: the printed-bibliography "fall of about a quarter" is a Canadian fall offset by a rise in the United States.**
The pooled printed share falls 2.31% → 1.76%. By country (`bibliography-audit/tables.md`, section 6):
- Canada 4.06% → 1.33%;
- Britain 1.46% → 1.08%;
- United States 1.10% → 2.64%, more than double.

270 of the 413 early canon entries come from Canadian theses. Each country cell rests on 20 theses. The sheet presents
"between flat and a quarter lower" as a general finding.

*Fix:* show the country rows. Say that the direction differs by country and that the cells are 20 theses.

**4. Sheet 06: "a 1960s article was three times as likely as a 2000s article to be citing one of its era's leading names".**
- The 3× is a ratio of citation shares (5.4% / 1.8%), not of the chance that an article cites anyone on the list. That reach
  measure fell by 23.6 points, not threefold.
- The level depends on how the "top 100" is picked. The sheet's list is picked from 90 articles at 10 names each (900
  mentions), so it is mostly names cited once or twice, not the period's leading names.
- An independent rerun that picks the list from half of about 800 articles per decade gives 9.0% → 4.6%, about 2×. The
  direction holds; "three times" and "leading names" do not.

*Fix:* say "share of citations" and give the ratio as "about two to three times, depending on list size". Say that the list is
picked from 90 articles.

**5. Sheet 07: the rare-work figures are placed beside the 1.5 headline but come from a much looser comparison.**
"18.1% of same-supervisor pairs share a rarely cited work; 3.8% of title-matched pairs do" reads as a 4.8× effect. Those
comparison pairs are matched by title words only. Under the strictest comparison, the one behind the 1.5 headline, the figures
are 17.0% against 11.1% (1.53×; `supervision2/README.md` section 1).

*Fix:* quote 17.0% against 11.1%, or label the 3.8% as coming from the looser design.

**6. Sheets 05 and 12 give very different figures for what reads as the same quantity.**
- "Two theses citing the same top-100 name": 10.2% of pairs in sheet 05 (full bibliographies, the 2000–04 list) against 1.2
  in 100 in sheet 12 (bibliographies cut to 25 names, a 2010–25 list).
- "Two theses sharing anyone": 30.8% in sheet 05, 3 in 100 in sheet 12 (25 names), 28% in by-subject section 3 (full depth).

A critic will set these side by side.

*Fix:* in each sheet, state the bibliography depth and which list the figure uses, next to the number.

**7. Sheet 04: three figures have no source, and one figure differs from its source.**
- No output file contains the top-100 table: mixed records 8.5% → 2.6%, parsed notes 5.9% → 3.8%, and the newly chosen
  list's 8.5% → 6.5% and 5.9% → 5.8%. The "fixed set of journals" is not defined anywhere.
- An independent rerun on an English journal set gives the same direction at a different level:
  - mixed records 6.3% → 2.9%;
  - parsed notes 5.8% → 3.4%;
  - newly chosen lists: mixed 6.3% → 6.2%, parsed 5.8% → 5.3%. That last pair is a small fall, not "no change".
- Deposit-only articles: the sheet says "about 9–12" identified people per article. REPORT.md says "about 8"; the rerun gives
  3.6–7.6 by window.
- AHR, *Past & Present* and EHR are missing from the article figures because they are not in the JSTOR full-text set. The
  sheet says it is because OUP deposits no references.

*Fix:* write the table to a file with the journal list, use the source's figure for deposit depth, and correct the AHR
sentence.

**8. Sheet 10: several sentences go beyond, or against, its own tables.**
- "Hobsbawm owes his place largely to Brazil": he is in each country's own top 100 in 98.5–100% of trials.
- "Each country's leading names are mostly its own historians": the home share is 40% in Brazil, 36% in Germany and 53% in
  Britain. "Home" counts anyone by career country, theorists included, not historians.
- "The newer English-language names do not travel" is framed as a language divide. Wolfe (0.5%), Hartman (1.0%), Johnson
  (1.3%) and Coulthard (0.2%) are also under 2% in Britain, so the line is national.
- "Quebec's own-country share is the same as English Canada's" contradicts the sheet's own table (58% against 65%). The
  "same" comes from a different run.
- "Forty-one of sixty" is a raw count of differing leading works. About a dozen are classed solid; many are matching
  problems or "not interpretable".

*Fix:* rephrase each sentence to the numbers in the table.

**9. Sheet 08: the historian / other-discipline line is less reliable than the 92% suggests.**
The 92% agreement is carried by historians (108 of 110 agreed). Of the 35 people the first pass called "other discipline",
the second pass agreed on 25 (71%), and both passes were one model, not two people. The 20% → 23% "share of citations to
other disciplines" and the 53% → 70% reach depend on exactly this category. The top-400 lists also come from groups of very
different size (329 against 2,008 theses), and the 2000–04 age row rests on 55 people.

*Fix:* report the agreement for the other-discipline category. Have a historian code the 35 borderline cases.

**10. Beckert's person key is credited with group-authored forum pieces.**
21 of the 198 English theses from 2015–25 that "cite Beckert" do so only through the six-participant *AHR Conversation on
Transnational History* or an *Interchange* piece. This inflates his counts in sheet 02. In sheet 11, 4 of his 40 coded
dissertations are this forum, coded not-visible or thin, so part of his 54% "thin" is a graph error, not how the thesis uses
him. Sheet 11 lists the forum problem but does not connect it to the Beckert row.

*Fix:* drop the forum works from Beckert's count and recompute his sheet 02 and sheet 11 rows.

**11. Sheet 12: the headline compares against the weakest baseline, and some wording overstates.**
- "A subject's own leading names reach three times as many of its theses as another subject's" (41 against 13). Against a
  general list picked from all theses the margin is 41 against 32 (1.3×). That is the comparison that tests a "thin common
  layer".
- "Cited by few others" is wrong for Cronon (5% or more in 8–10 subfields) and Joan Scott (6–9).
- "A blind second reader" is a second model.
- The Bourdieu caveat is wrong: every thesis citing the duplicate key p-261141 also cites p-1129, so his thesis reach is not
  understated.
- The named table leaves out Richard White (8.1% overall, 12 subfields) and Stoler (7.2%, 14 subfields) without saying why.

*Fix:* give the general-list comparison alongside, and correct the four wording points.

**12. Smaller wording mismatches.**
- Sheet 02, "all at least double after 2010–14": Trouillot is 1.96× (1.66× at 25 names).
- Sheet 02, "one thesis in twenty to one in twelve": the table runs from 1 in 26 to 1 in 9.
- Sheet 11, "all six disagreements were between neighbouring classes": one is working against thin.
- Sheet 11, "a citation count is roughly half engagement": this generalises from ten chosen scholar groups, pooled
  unweighted.
- Sheet 06, "the 2020–25 list keeps a similar fraction" backward: 0.57 on the name route against 0.75 forward.
- Sheet 01, "half Canadian": 40%.
- Sheet 08 counts Davidoff outside history; sheet 01 lists her among the leading social-history names.

**13. Denominators that change between sheets or sentences.**
- 2020–25 English theses: 2,008 (sheets 01, 02) and 2,040 (sheet 05).
- English theses 2010–25: 5,239 in sheet 12. The international tables use other counts.
- Sheet 07's table opens with 17,957 pairs; its 1.5 headline rests on 4,889 English pairs (70% coverage).
- Sheet 06 quotes the 76-thesis caveat from the rebuild design, under figures that come from the matching audit (39 per
  country, 79 US theses).
- Sheet 03's "Canada" includes Quebec. *The Making* in Canada appears as 59, 58 and 53 in three sources.
- The article panel is 42 journals in sheets 01, 02 and 04 and 18 journals in sheets 05 and 06.

**14. Claims resting on fewer than about 50 units.**
- Sheet 07's last steps: 175 pairs (122 Brazilian), 119 pairs, and 40 English pairs.
- Sheet 06 audit cells: 20 theses each.
- Sheet 11: 40 dissertations per scholar. Johnson's second-reader agreement is 3 of 6.
- Sheet 09: Coulthard has 48 citers.
- Sheet 08: the 2000–04 under-50 band is 5 people.
- Sheet 10 at 25 names: Said is in the core in only 57% of trials.

## Not checked, or not rerun

- **Sheet 07, the 1.5 headline and the TF-IDF title steps (2.4, 3.6, 1.1).** These need the title-embedding pipeline. The
  independent within-subject series, which uses the title codes, does replicate: 2.12, 1.64, 1.54, 1.33.
- **Sheet 09, the ego-centred null model.** It needs 40 random draws for each of 1,784 egos, which is over the time limit.
  Only the size gradient was recomputed.
- **Sheet 06, the printed-name route (1.44 → 1.48) and the bibliography audit.** The hand codes hold printed entry text, and
  rerunning `analyse.py` would overwrite `tables.md`.
- **Sheet 05, the chance model (curveball null).** The figures were read from the output file only.
- **Sheet 03, the printed-name counts by title.** Read from the output file.
- **Sheet 11, the coding itself.** This cannot be checked without reading thesis text. The weighted shares were recomputed from
  the coded CSVs and match.
- **`literature.md`.** Not checked.
