# 05 How much any two historians share

*Corrected 2026-12-04 (claims ledger, referee report): "There was no earlier age of common reference in this record"
withdrawn, because the 2000–04 figure is measured on shorter, less completely captured bibliographies and with a list
picked on the same theses; bibliography depth and list now stated beside every pair figure, with cross-references to
sheet 12, which gives much lower figures for similar-sounding measures at 25 names per thesis; the 2,040 / 2,008
difference explained; flagship journals spelled out.*

**Claim.** Most recent dissertations cite someone from a list of the leading names of 2000–04, but two dissertations
picked at random cite the same person from that list in only about one pair in ten (full recovered bibliographies). What
they do share, they share in clusters: a few pairs share a great deal and most share nothing.

## Counts

Late dissertations (2020–25, that is 2020 to 2025 inclusive; 2,040 from the United States, Britain and Canada, Astra's
sample in `historiography-2000-2025`; sheets 01 and 02 count 2,008 English-language theses in the same window under a
different inclusion rule). Full recovered bibliographies; the list is the 100 most-cited people of 2000–04:
- 1,476 (72%) cite at least one of the 100 most-cited people of 2000–04.
- Take two of them at random: 10.2% of pairs cite the same person from that list.
- Among pairs where both cite someone on the list: 19.6%.
- The same pair figure for 2000–04 dissertations (324 theses) was 9.1%, but there the list was picked on the same theses
  it was measured on, which favours it; picked on one half and measured on the other, the audit's rerun gives 7.3%. The
  early bibliographies are also shorter (in sheet 01's sample, about 55 identified people per thesis against 103) and were captured less completely (59%
  of printed scholarly entries against 91%; sheet 06). This comparison cannot say whether pairs shared more or less in
  2000–04.

For comparison, sheet 12 measures similar-sounding quantities with every bibliography cut to 25 names and a list picked
from 2010–25 theses: there 1.2 pairs in 100 share a top-100 name and 3 in 100 share anyone. Cutting a bibliography of
about 100 names to 25 discards three-quarters of it, so pair figures fall steeply. The two sheets do not contradict each
other; they measure at different depths and with different lists.

Clustering, against a chance model that keeps every item's bibliography length and every person's popularity, within
the same journal and decade, or the same country and period (123 groups, every one of them in the same direction). Full
recovered bibliographies; theses subsampled to at most 600 per country and five-year window:

| | Pairs sharing at least one cited person | Chance model |
| --- | --- | --- |
| Two articles, same journal and decade (18-journal panel) | 20.5% | 26.7% |
| Two theses, same country and period | 30.8% | 48.1% |

(At full depth across all English theses of 2010–25, 28% of pairs share anyone; at 25 names, 3% (sheet 12;
`by-subject/README.md` sections 2c and 3).)

The total amount of sharing is the same in the data and the chance model by construction; what
differs is where it sits. The unevenness of sharing across pairs is about twice chance in
articles and nearly four times in theses.

## In plain terms

If historians drew their reading independently from a common pool, with popular authors more
likely to be drawn, about half of all pairs of dissertations from one country would have at
least one author in common. In fact fewer than a third do. The shared reading that exists is
piled up among particular pairs: people in the same specialism, and (sheet 07) the same
supervisor's students.

## Survived

- Bibliography length and author popularity (held fixed in the chance model).
- Journal and country (the comparison is made inside each).
- Co-authored books counted once.

## Open

- The 10.2% and 9.1% are not adjusted for bibliography length or capture, which both rose; they cannot be read as a rise,
  a fall or "the same".
- The pair figures use a list of 100 chosen on the early sample; other list sizes not shown here.
- Sharing is measured through a record that misses part of each bibliography (sheet 06, sheet 10); for a pair, both
  copies of a shared work must be captured, so the pair figures are lower bounds.
- The chance model says clustering exists, not what the clusters are. Topic is the obvious
  candidate and is not separated here (sheet 12 does this by title codes).
- Articles: parsed footnotes only, eighteen journals present in every decade. Not included: the *American Historical
  Review*, *Past & Present*, the *English Historical Review* and the *Canadian Historical Review*. (The *Economic History
  Review* is in the panel.)

## Figure idea

The two-reader picture: a row of 100 icons for "one dissertation" with 72 filled; beside it a
row for "two dissertations" with 10 filled.

## Source

`historiography-2000-2025/professional-practice/shared-canon.csv` (Astra's);
`canon-tests-2026-12-03/rebuild/bundling.py`, `bundling-summary.csv` (method in `rebuild/README.md`, Part 2). The 7.3%
out-of-sample figure: `canon-tests-2026-12-03/replication/rep_depth_pairs.py`, section 2
(`out-rep_depth_pairs-2026-12-04.txt`; the rerun's own rule gives 9.9% in-sample for 2000–04 and 10.0% for 2020–25).
