# 05 How much any two historians share

**Claim.** Most historians cite someone from a recognisable list of leading names, but any two
historians rarely cite the same one. What they do share, they share in clusters: a few pairs
share a great deal and most share nothing.

## Counts

Late dissertations (2020–25; 2,040 from the United States, Britain and Canada, Astra's sample):
- 1,476 (72%) cite at least one of the 100 most-cited people of 2000–04.
- Take two of them at random: 10.2% of pairs cite the same person from that list.
- Among pairs where both cite someone on the list: 19.6%.
- The same pair figure for 2000–04 dissertations was 9.1%. There was no earlier age of common
  reference in this record.

Clustering, against a chance model that keeps every item's bibliography length and every
person's popularity, within the same journal and decade, or the same country and period
(123 groups, every one of them in the same direction):

| | Pairs sharing at least one cited person | Chance model |
| --- | --- | --- |
| Two articles, same journal and decade | 20.5% | 26.7% |
| Two theses, same country and period | 30.8% | 48.1% |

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

- The 10.2% and 9.1% are not adjusted for bibliography length, which grew; read them as "about
  one pair in ten at both ends", not as a rise.
- The pair figures use a list of 100 chosen on the early sample; other list sizes not shown here.
- The chance model says clustering exists, not what the clusters are. Topic is the obvious
  candidate and is not separated here.
- Articles: parsed footnotes only, eighteen journals present in every decade; no flagships.

## Figure idea

The two-reader picture: a row of 100 icons for "one dissertation" with 72 filled; beside it a
row for "two dissertations" with 10 filled.

## Source

`historiography-2000-2025/professional-practice/shared-canon.csv` (Astra's);
`canon-tests-2026-12-03/rebuild/bundling.py`, `bundling-summary.csv`.
