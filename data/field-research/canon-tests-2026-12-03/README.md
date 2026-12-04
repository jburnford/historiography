# Three robustness tests for the canon argument (2026-12-03)

Built on the 2026-12-03 graph. Counts and citation edges only. Scripts sit beside this file.

## 1. Do students of one supervisor read alike, beyond field and place? (`supervision_test.py`)

Each thesis's cited works are split at random into halves A and B. Theses are clustered on A
(the people they cite); similarity is measured on B (shared cited works), with works by the
supervisor or by either author removed. A thesis is compared with its sibling (same supervisor)
and with non-sibling theses in the same reading cluster within eight years.

| | 100 clusters | 300 clusters |
| --- | --- | --- |
| theses tested | 3,186 | 2,092 |
| unmatched baseline, same institution (ratio) | 4.15 | 4.18 |
| sibling vs same cluster: ratio, all works | 2.16 | 1.85 |
| sibling's mean percentile in the cluster | 0.70 | 0.68 |
| sibling vs same cluster and same institution: ratio | 1.68 | 1.44 |
| rare works (cited by 2-5 theses): ratio | 3.85 | 2.93 |
| rare works, same cluster and institution: ratio | 2.45 | 2.16 |
| pairs sharing any rare work: sibling / control | 14% / 5% | 18.5% / 8.4% |
| academic cousins (supervisors share a supervisor): ratio, all works | 1.2 (304) | 1.18 (162) |
| cousins, rare works | 1.0 | 0.52 |

The effect holds in every country (sibling percentile 0.66-0.71 for BR, CA, GB, US).
Reading: about half of the raw "four times" is field. What survives field and institution
controls is a ratio of roughly 1.5 on all works and above 2 on rare works. It does not carry
to a second generation in this sample (cousins are few; treat as open, not as a null).

## 2. How much do two random items share, at matched depth? (`pairwise_sharing.py`)

Every item is cut to 10 (or 25) cited people drawn at random. The canon is the 100 most-cited
people in one half of the items; all measures come from the other half. Articles use parsed
JSTOR notes only. Full tables: `pairwise-sharing-D10.csv`, `pairwise-sharing-D25.csv`.

Share of citations going to the canon, out of sample (depth 10; depth 25 in brackets):

| theses | 2000-04 | 2005-09 | 2010-14 | 2015-19 | 2020-25 |
| --- | --- | --- | --- | --- | --- |
| | 1.8% (2.7) | 2.6% (3.3) | 2.8% (3.4) | 3.0% (3.4) | 2.9% (3.5) |

| articles | 1960s | 1970s | 1980s | 1990s | 2000s | 2010s |
| --- | --- | --- | --- | --- | --- | --- |
| all English journals | 8.2% | 7.5% | 6.6% | 5.5% | 4.8% | 4.5% |
| 18 journals present every decade | 8.4% | 8.2% | 7.3% | 6.3% | 5.4% | 5.5% |
| pairs sharing a canon person (18 journals) | 0.85% | 0.82% | 0.63% | 0.47% | 0.36% | 0.38% |

- Theses, corrected after a time-symmetric check (below): the depth-10 figure for 2000-04 is
  too low, because a top 100 picked from 130 theses at ten names each is mostly noise. From
  2010-14 the thesis canon is flat. Between 2000-04 and 2010-14 it probably thinned somewhat.
- The article canon has thinned for sixty years, most of it before 2000; 2000s to 2010s is flat
  in the fixed journals.
- At equal depth the article canon is heavier than the thesis canon (about 5% of citations
  against 3%).
- Sharing is local. Two articles in the same journal share a canon person four to five times
  as often as chance; two in different journals 0.7 times. Two theses from the same country
  1.17 times, from different countries 0.94 (CA theses share most, GB least).
- The whole-pool "expected" column is not a test of bundling. It equals the mean number of
  shared people per pair, so observed/expected falls below 1 when sharing concentrates in the
  same pairs (review, 2026-12-03). The ratios of 0.89-0.98 therefore point to some clustering.
  A proper test needs a null that keeps each item's depth and each person's reach within
  journal or country; not yet run. The same-journal figure shows that journals read
  differently, not bundling inside a journal.

Limits: 2020-22 articles are few (1,451) and sit at the edge of the parsed notes; the 1960s
rest on 970 articles and extraction quality by decade has not been audited; the generalist
flagships (American Historical Review, Past & Present, English Historical Review, Canadian Historical Review) are absent.

### Time-symmetric check (theses, full bibliographies, 100 splits, lists picked on 165 theses)

Share of a thesis's person citations going to a top 100, mean over theses:

| list picked in | own window, held out | measured 2000-04 | 2010-14 | 2020-25 |
| --- | --- | --- | --- | --- |
| 2000-04 | 4.16% | | 2.69% | 2.04% |
| 2010-14 | 3.38% | 3.42% | | 2.96% |
| 2020-25 | 3.29% | 2.61% | 3.11% | |

A list loses share in both directions, so part of any "decline of the early canon" is turnover.
The loss is not symmetric: the early list loses half going forward, the late list a fifth going
back, and the 2010-14 list does as well in 2000-04 as in its own window. Newly picked lists hold
4.2% early against 3.3-3.4% from 2010. The early sample is half Canadian, which raises its
internal sharing; pooled, not country-weighted.

## 3. Thompson in Brazil

Brazilian theses cite *Costumes em comum* more than *A formação da classe operária inglesa*
(243 against 174 theses in the corpus work table; 229 against 156 in the graph from 2010).
Each title is one work key; no splitting by volume subtitle was found. In Canada, the United
States and Britain *The Making* leads (59 to 17; 85 to 38 for "The Moral Economy"; 68).
The claim holds.

## Open after adversarial review (2026-12-03)

- Supervision: the ratio keeps falling as controls tighten (no plateau shown), K and seed were
  changed together, no confidence intervals, and citation-based field controls cannot separate
  training from students being chosen for topical closeness. Needs a topic control independent
  of citations (titles, abstracts), a K sweep at one seed, and intervals clustered by supervisor.
- Canon share out of sample rises with the size of the half the list is picked on, so the
  article-versus-thesis and early-versus-late comparisons need equal-size picks.
- Thesis match rate (cited works in graph / bibliography entries) rose from 2000-04 to 2020-25
  in all three countries; under-matched early bibliographies keep mostly well-known books,
  which inflates early canon share. Needs a wave-specific matching audit.
- `pairwise-sharing.csv` (no depth in the name) is a stale output of the first, wrong null
  formula; ignore it.
