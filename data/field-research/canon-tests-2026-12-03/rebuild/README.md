# Canon rebuild: equal pick sizes, time-symmetric lists, proper nulls (2026-12-03)

A response to the adversarial review of `../README.md`. Built on the 2026-12-03 graph (`build/graph`). Counts
and citation edges only. No thesis or JSTOR text, no network. Scripts and outputs are all in this folder.
"People" means keyed persons cited. They are not all historians.

## Data (`build_hits.py` → `hits.parquet`, `hits-onework.parquet`)

- **Unit:** the set of distinct keyed people an item cites.
- **Theses:** English-language History PhDs (US, GB, and CA outside Quebec, via `dissertations.csv`), 2000–2025.
  Only citations whose `cites.source` contains `thesis` are used.
- **Match rate** = `cited_works_in_graph / bibliography_entries`, in bands <0.6, 0.6–0.8 and ≥0.8.
- **Articles:** English-language journals, 1960–2022. Only citations whose `cites.source` contains `jstor` are
  used (parsed notes). Publisher-deposited `crossref`-only citations never enter.
- **Minimum depth:** an item needs at least 10 keyed people (at least 25 for the D25 runs).
- **Article panel:** the 18 journals with 15 or more such articles in every decade from the 1960s to the 2010s.
  Agricultural History; Bulletin of the History of Medicine; Church History; History and Theory; International
  Review of Social History; Isis; Journal of British Studies; Journal of the History of Ideas; Pacific Historical
  Review; Speculum; Business History Review; Economic History Review; Historical Journal; Journal of African
  History; Journal of American History; Journal of Economic History; Journal of Modern History; William and Mary
  Quarterly.
- **Not in the panel:** the 2020s (2020–22 is too thin), AHR, Past & Present and CHR.

## Part 1. Cross-window canon table (`canon_table.py`, `summarize.py`)

### Method

Each resample (200 per design) runs these steps:

1. **Equal n per window.** Draw the same number of items in every compared window, per stratum (country or
   journal).
2. **Pick a fixed-size set.** Draw a pick set of exactly P items, split equally over the strata.
3. **Pick the canon.** Canon = the top K people (K = 25, 100, 400) by number of picking items citing them, with
   random tie-breaks.
4. **Measure on held-out items.** Every window's list is measured on every window's held-out items, after a
   bootstrap of those items. This makes the test time-symmetric.

Three measures are taken on the held-out items:

- reach = share of items citing one or more canon members
- mean = canon members cited per item
- share = canon citations ÷ all citations

Depth modes:

- **full** uses the whole recovered set of people.
- **D10 / D25** cut each item to 10 or 25 people at random, in both the picking and the held-out half.

Designs and pick sizes:

| design | items per window | P |
|---|---|---|
| theses pooled | 76 per country (60 at D25) | 90 (30 per country) |
| theses by country | US 76, GB 76, CA 112 (D25: 66 / 60 / 97) | 30 |
| theses by match-rate band (countries pooled) | 60 / 87 / 117 | 30 |
| articles, panel, equal n | 740 per decade (D25: 79 at P30; 267 at P90, 1970s on) | 30, 90, 400 |
| articles, panel, equal journal weight | 18 per journal per decade | 90 (5 per journal) |

Intervals are 2.5–97.5 percentiles over the resamples. Contrasts are differences taken resample by resample.
All per-resample arrays are in `canon-*.npz`, and every cell is in `canon-summary.csv` (design, P, mode, K, pick
window, measure window, metric). Item counts per design are in `canon-designs.txt`.

### A. Own-window held-out share of citations to the top 100 (%, mean [95% interval])

| set | P | 2000-04 | 2005-09 | 2010-14 | 2015-19 | 2020-25 |
|---|---|---|---|---|---|---|
| Theses pooled, full | 90 | 3.41 [2.50, 4.58] | 3.50 [2.80, 4.30] | 3.06 [2.42, 3.81] | 2.96 [2.36, 3.65] | 2.99 [2.48, 3.53] |
| Theses pooled, D10 | 90 | 1.31 [0.51, 2.18] | 1.22 [0.43, 2.03] | 0.95 [0.36, 1.52] | 0.88 [0.36, 1.59] | 0.90 [0.29, 1.67] |
| Theses pooled, D25 | 90 | 2.38 [1.64, 3.29] | 2.34 [1.47, 3.20] | 1.86 [1.20, 2.85] | 1.88 [1.20, 2.85] | 1.96 [1.20, 2.80] |
| US, full | 30 | 3.14 [2.13, 4.49] | 3.10 | 2.70 [1.88, 4.04] | 2.53 | 2.58 [1.51, 3.80] |
| GB, full | 30 | 2.11 [1.38, 3.33] | 2.74 | 2.44 [1.48, 3.71] | 1.86 | 1.89 [1.07, 2.84] |
| CA, full | 30 | 7.52 [5.73, 9.83] | 6.20 | 3.90 [2.52, 5.80] | 4.27 | 3.48 [2.42, 4.71] |
| CA, D25 | 30 | 3.69 [2.21, 5.08] | 3.21 | 1.74 [0.95, 2.87] | 1.80 | 1.59 [0.78, 2.45] |
| match <0.6, full | 30 | 1.49 [0.60, 2.94] | 2.09 | 2.14 | 1.67 | 1.69 |
| match 0.6–0.8, full | 30 | 2.68 [1.55, 4.15] | 2.70 | 2.48 | 2.06 | 2.04 |
| match ≥0.8, full | 30 | 3.07 [2.14, 4.10] | 2.42 | 2.23 [1.55, 3.01] | 2.02 | 1.95 [1.32, 2.65] |

| articles (18-journal panel) | P | 1960s | 1970s | 1980s | 1990s | 2000s | 2010s |
|---|---|---|---|---|---|---|---|
| equal n, full | 90 | 6.36 [5.41, 7.36] | 5.50 | 4.60 | 3.96 | 3.15 [2.44, 3.81] | 2.96 [2.26, 3.75] |
| equal n, D10 | 90 | 5.38 [4.21, 6.42] | 4.08 | 3.20 | 2.45 | 1.76 [1.17, 2.38] | 1.73 [1.11, 2.51] |
| equal n, D25 | 90 | – | 7.32 [6.03, 8.61] | 5.52 | 4.58 | 3.25 [2.40, 4.25] | 2.88 [2.03, 3.87] |
| equal n, D10 | 400 | 8.60 [7.26, 10.00] | 7.37 | 6.07 | 4.93 | 4.20 [3.35, 5.18] | 4.04 [3.17, 5.18] |
| equal journal weight, D10 | 90 | 4.59 [3.29, 6.07] | 3.77 | 2.82 | 2.24 | 1.71 [0.94, 2.65] | 1.51 [0.85, 2.31] |

Reach and mean for every set, mode and K (top 25 / 100 / 400) are in `canon-summary.csv`. They move with share
in every design, with one exception: reach and mean at **full** depth for theses rise from 2000–04, because
early bibliographies are shorter. This is why depth-matched modes are needed.

### B. Contrasts (later minus earlier, top 100, own window held out; * = interval excludes 0)

| set | mode | contrast | share (pp) | reach (pp) | mean |
|---|---|---|---|---|---|
| Theses pooled P90 | full | 2000-04 → 2010-14 | −0.4 [−1.6, 0.8] | +7.6 [−5.1, 21.7] | +0.75 [−0.21, 1.94] |
| Theses pooled P90 | D10 | 2000-04 → 2010-14 | −0.4 [−1.3, 0.7] | −3.1 [−11.6, 5.8] | −0.04 [−0.13, 0.07] |
| Theses pooled P90 | D25 | 2000-04 → 2010-14 | −0.5 [−1.6, 0.6] | −6.6 [−22.2, 10.0] | −0.13 [−0.40, 0.14] |
| Theses US P30 | D25 | 2000-04 → 2010-14 | −0.8 [−2.4, 0.7] | −11.6 [−36.2, 14.0] | −0.19 [−0.61, 0.17] |
| Theses GB P30 | D25 | 2000-04 → 2010-14 | −0.1 [−1.5, 1.3] | −2.8 [−30.0, 23.3] | −0.03 [−0.37, 0.33] |
| Theses CA P30 | full | 2000-04 → 2010-14 | −3.6 [−6.2, −1.2] * | −4.6 [−20.7, 12.2] | −0.91 [−3.28, 1.34] |
| Theses CA P30 | D25 | 2000-04 → 2010-14 | −2.0 [−3.5, −0.3] * | −21.1 [−40.3, −2.9] * | −0.49 [−0.88, −0.07] * |
| Theses match ≥0.8 P30 | full | 2000-04 → 2010-14 | −0.8 [−2.2, 0.3] | +4.8 [−15.0, 24.2] | −0.24 [−1.56, 1.01] |
| Theses pooled P90 | full | 2010-14 → 2020-25 | −0.1 [−0.9, 0.8] | +3.1 [−10.2, 16.7] | +0.08 [−1.05, 1.25] |
| Theses pooled P90 | D10 | 2010-14 → 2020-25 | −0.1 [−0.9, 0.9] | −0.5 [−7.3, 8.0] | −0.01 [−0.09, 0.09] |
| Theses pooled P90 | D25 | 2010-14 → 2020-25 | +0.1 [−1.1, 1.2] | +2.2 [−16.7, 21.1] | +0.02 [−0.27, 0.31] |
| Articles equal n P90 | D10 | 1960s → 2000s | −3.6 [−4.9, −2.5] * | −23.6 [−31.4, −15.4] * | −0.36 [−0.49, −0.25] * |
| Articles equal n P90 | full | 1960s → 2000s | −3.2 [−4.4, −2.2] * | −10.6 [−20.8, −1.7] * | −0.22 [−0.48, 0.02] |
| Articles equal n P400 | D10 | 1960s → 2000s | −4.4 [−6.2, −2.8] * | −21.7 [−30.3, −13.5] * | −0.44 [−0.62, −0.28] * |
| Articles journal-weight P90 | D10 | 1960s → 2000s | −2.9 [−4.5, −1.3] * | −20.1 [−31.6, −9.4] * | −0.29 [−0.45, −0.13] * |
| Articles equal n P90 | D10 | 2000s → 2010s | −0.0 [−0.9, 1.1] | −0.4 [−7.4, 7.4] | −0.00 [−0.09, 0.11] |
| Articles equal n P90 | D25 | 2000s → 2010s | −0.4 [−1.7, 0.9] | −5.5 [−18.7, 7.3] | −0.09 [−0.42, 0.23] |
| Articles journal-weight P90 | D10 | 2000s → 2010s | −0.2 [−1.3, 1.0] | −1.5 [−11.5, 7.7] | −0.02 [−0.13, 0.10] |

Every row of every design, including the other match-rate bands, US/GB full and D10, and P30 articles, is
produced by `python3 summarize.py`.

### C. Time-symmetric lists (top 100, share %, P90)

The row is the window the list was picked in. The column is the window it was measured in, on held-out items.

Theses pooled, full depth:

| picked in | 2000-04 | 2005-09 | 2010-14 | 2015-19 | 2020-25 |
|---|---|---|---|---|---|
| 2000-04 | **3.41** | 3.04 | 2.58 | 2.31 | 2.00 |
| 2010-14 | 3.19 | 3.28 | **3.05** | 2.87 | 2.74 |
| 2020-25 | 2.49 | 2.63 | 2.78 | 2.80 | **2.99** |

Theses pooled, D25:

| picked in | 2000-04 | 2005-09 | 2010-14 | 2015-19 | 2020-25 |
|---|---|---|---|---|---|
| 2000-04 | **2.38** | 2.21 | 1.79 | 1.62 | 1.44 |
| 2010-14 | 1.98 | 2.06 | **1.86** | 1.79 | 1.71 |
| 2020-25 | 1.64 | 1.65 | 1.72 | 1.80 | **1.96** |

Articles, equal n, D10:

| picked in | 1960s | 1970s | 1980s | 1990s | 2000s | 2010s |
|---|---|---|---|---|---|---|
| 1960s | **5.38** | 3.85 | 2.48 | 1.54 | 1.03 | 0.73 |
| 1980s | 2.29 | 3.02 | **3.20** | 2.52 | 1.74 | 1.28 |
| 2000s | 0.83 | 1.24 | 1.61 | 1.75 | **1.76** | 1.55 |
| 2010s | 0.57 | 0.88 | 1.19 | 1.41 | 1.57 | **1.73** |

- **Lists lose share in both directions.** Away from the window they were picked in, lists lose share
  whichever way you go, so turnover accounts for much of any "decline of an old canon".
- **The 2010-14 thesis list fits 2000-04 as well as its own window.** At full depth it holds 3.19% in 2000-04
  against 3.05% at home. At D25 it holds 1.98 against 1.86. Concentration was somewhat higher early, whichever
  list is used, but the difference is small.
- **Articles are near-symmetric with steep turnover.** Each article list decays about as fast backward as
  forward.

### D. Articles against theses at equal depth and equal pick size (top 100, share %, own window held out)

| depth, P | theses | articles | articles − theses |
|---|---|---|---|
| D10, P90 (pooled theses) | 2000–09: 1.3 [0.7, 1.8] | 2000s: 1.8 [1.2, 2.4] | +0.5 [−0.2, 1.3] |
| D10, P90 | 2010–19: 0.9 [0.5, 1.4] | 2010s: 1.7 [1.1, 2.5] | +0.8 [−0.0, 1.8] |
| D25, P90 | 2000–09: 2.4 [1.8, 2.9] | 2000s: 3.3 [2.4, 4.3] | +0.9 [−0.1, 2.1] |
| D25, P90 | 2010–19: 1.9 [1.4, 2.5] | 2010s: 2.9 [2.0, 3.9] | +1.0 [0.0, 2.2] |
| full, P90 | 2000–09: 3.5 [2.8, 4.1] | 2000s: 3.1 [2.4, 3.8] | −0.3 [−1.1, 0.6] |
| full, P90 | 2010–19: 3.0 [2.5, 3.5] | 2010s: 3.0 [2.3, 3.8] | −0.0 [−0.9, 0.8] |
| D10, P30 (mean of US/GB/CA) | 2010–19: 0.9 [0.5, 1.3] | 2010s: 1.1 [0.6, 1.5] | +0.1 [−0.5, 0.8] |
| D25, P30 (mean of US/GB/CA) | 2010–19: 1.2 [0.9, 1.7] | 2010s: 1.3 [0.5, 2.5] | +0.1 [−0.9, 1.2] |
| full, P30 (mean of US/GB/CA) | 2010–19: 2.9 [2.5, 3.4] | 2010s: 1.5 [0.9, 2.2] | −1.4 [−2.2, −0.5] |

The two genres also differ in how mixed the picking set is. Pooled theses span three countries and every
subject; the article panel spans 18 journals. No item design equalises that.

### E. "The field grew" versus "concentration fell" (`conc.py` → `concentration.csv`)

The number of distinct people cited grows with the corpus. Among items with 10 or more people:

- theses: 11.9k distinct people in 2000–04 against 66.8k in 2015–19
- articles: 7.2k in the 1960s against 54.5k in the 2010s

To separate breadth from corpus size, the measures below are taken on samples of a fixed size:

1. Draw items equal-n per stratum, as in Part 1.
2. Draw M citations from those items.
3. On that sample, compute the number of distinct people, the Gini over the sampled people, the share going to
   the 50 most-cited, and the share going to the top 1% (200 resamples).

At M = 1000, distinct people per 1,000 citations:

- theses pooled: 963 → 972 → 974 (2000-04, 2010-14, 2020-25)
- articles: 882 (1960s) → 951 (2000s) → 956 (2010s)

At M = 4000 (mean [95% interval]):

| | 2000-04 | 2005-09 | 2010-14 | 2015-19 | 2020-25 |
|---|---|---|---|---|---|
| theses pooled, distinct | 3,522 [3,480, 3,554] | 3,564 | 3,632 [3,599, 3,667] | 3,651 | 3,652 [3,616, 3,680] |
| theses pooled, Gini | 0.109 [0.100, 0.119] | 0.100 | 0.086 [0.077, 0.096] | 0.081 | 0.081 [0.071, 0.089] |
| theses pooled, top-50 share | 4.7% [4.3, 5.0] | 4.6 | 4.3 [3.9, 4.8] | 4.2 | 4.2 [3.7, 4.6] |
| US Gini | 0.145 [0.138, 0.150] | 0.113 | 0.107 [0.097, 0.116] | 0.099 | 0.101 |
| GB Gini | 0.111 [0.109, 0.113] | 0.122 | 0.106 [0.099, 0.114] | 0.090 | 0.087 [0.079, 0.095] |
| CA Gini | 0.212 [0.203, 0.221] | 0.173 | 0.124 [0.116, 0.133] | 0.127 | 0.116 [0.106, 0.124] |
| match ≥0.8 Gini (countries pooled) | 0.121 [0.112, 0.128] | 0.097 | 0.087 [0.076, 0.102] | 0.082 | 0.080 [0.069, 0.091] |
| match 0.6–0.8 Gini | 0.124 [0.119, 0.129] | 0.108 | 0.102 [0.087, 0.120] | 0.089 | 0.087 |

| articles, panel, uniform | 1960s | 1970s | 1980s | 1990s | 2000s | 2010s |
|---|---|---|---|---|---|---|
| distinct | 2,771 | 2,984 | 3,137 | 3,249 | 3,399 [3,352, 3,445] | 3,451 [3,405, 3,493] |
| Gini | 0.257 [0.250, 0.264] | 0.218 | 0.189 | 0.166 | 0.135 [0.124, 0.145] | 0.125 [0.115, 0.135] |
| top-50 share | 8.2% | 7.5 | 6.7 | 6.1 | 5.3 [4.8, 5.8] | 5.1 [4.7, 5.5] |

The equal-journal-weight article version matches within 0.01 (Gini 0.243 → 0.134 → 0.122).

The marginal intervals are wider than the intervals on differences would be, so "non-overlapping" is a
conservative reading. These measures do not depend on corpus size. A fall here means reading spread out at a
fixed sample size; it is not more people simply being added. Across genres they are not comparable, because one
thesis contributes about 90 people and one article about 20, so the same M covers far fewer theses.

## Part 2. Null models

### Bundling beyond journal and country (`bundling.py` → `bundling.csv`, `bundling-summary.csv`; variant `-onework`)

**Groups:**

- theses: country × window (subsampled to 600 items once where larger)
- articles: journal × decade (18 panel journals × 6 decades)

**Null:** the curveball algorithm randomises the item × person matrix inside each group. Every item keeps its
depth and every person keeps their reach within the group. 100 samples are taken after 20 burn-in sweeps, one
every 2 sweeps.

**Mean shared people per pair cannot be a test.** It is identical in every null sample (null sd = 0 in all 123
groups), because the column sums fix it. This confirms the review's point about the old "expected" column.

| | groups | share of pairs sharing ≥1 person: observed / null | median z | groups with z < −2 | variance of shared count across pairs, observed / null (median) | median z | groups with z > +2 |
|---|---|---|---|---|---|---|---|
| articles, journal × decade | 108 | 0.205 / 0.267 | −18.7 | 108 | 1.86× | +27 | 108 |
| theses, country × window | 15 | 0.308 / 0.481 | −55 | 15 | 3.69× | +147 | 15 |
| articles, one person per cited work | 108 | 0.201 / 0.256 | −17.1 | 108 | 1.79× | +24 | 107 |
| theses, one person per cited work | 15 | 0.296 / 0.457 | −54 | 15 | 3.58× | +139 | 15 |

**Reading:** the total overlap is fixed, and it falls on far fewer pairs than chance predicts. This is
bundling: people are read together in clusters beyond what journal or country, item depth and person reach
explain.

- **It holds in every decade from the 1960s** (median variance ratio 1.7 in the 1960s, 2.0 in the 1980s–90s,
  1.85 in the 2010s).
- **Co-authorship does not explain it.** It survives when each cited work contributes only one person
  (`hits-onework.parquet`), so it is not co-authors of one book counted twice.
- **Pairs sharing two or more people** go the same way in all groups except GB 2000–04 (z +2.7, 76 theses).

**What this cannot say:** whether the bundles are subfields, schools or teaching lists. A theses-within-country
group is not a field.

The null sd may be slightly understated, because chain samples two sweeps apart are autocorrelated. The ratios
are far from 1 either way.

### Ego fields held out, against size-matched random citer sets (`ego_null.py` → `ego-null.csv`, `ego-null-named.csv`)

**Items and egos.** The items are 10,716: 4,028 English-language theses from 2015–25 and 6,688 parsed-JSTOR
articles from 2015–22. Each has 5 or more keyed people. Every person cited by 40 or more of them is an ego
(1,784 egos).

**Method.** Each ego's citers are split into halves A and B, ten times.

- **Companions** are chosen on A only. Lift is measured against the items outside the citer set.
- **Inside** is the share of B citers that cite 2 or more of the top-10 companions.
- **Cohesion** is the mean pairwise similarity of B's profiles, with the ego removed, scaled to random items.

**Null.** 40 random item sets with the ego's exact numbers of theses and articles go through the same steps.
The null uses one split per draw, so |z| is conservative.

**Size comparison.** Two measures:

- **resid_z:** the residual after an OLS of the held-out value on log(citers) and thesis share across all 1,784
  egos, divided by the residual sd.
- **peer %:** the percentile among egos with 0.8–1.25 times as many citers. The peer sets are tiny for the
  largest egos (Foucault 1, Scott 2, Stoler 6), so use resid_z for those three.

**Every ego beats the random-set null.**

| | inside | cohesion |
|---|---|---|
| median, real egos | 0.44 | 13.0 |
| median, random sets | 0.003 | 1.5 |
| egos with z > 2 | 1,701 of 1,784 | 1,784 of 1,784 |

So z against random sets only says that citing a person marks a community. Every ego does that. The question of
whether someone is tight or dispersed *for their size* is answered by the size-adjusted columns.

| person (key) | citers (theses / articles) | held-out inside | null mean | z | resid_z | peer % | held-out cohesion | null mean (sd) | z | resid_z | peer % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Patrick Wolfe (p-1078) | 192 (137/55) | 0.48 | 0.008 | 32.6 | +0.47 | 68 | 10.8 | 1.46 | 57.9 | +0.45 | 79 |
| Saidiya Hartman (p-1244) | 145 (110/35) | 0.53 | 0.009 | 30.4 | +0.64 | 75 | 11.5 | 1.56 | 43.2 | +0.26 | 73 |
| Sven Beckert (p-1330) | 274 (198/76) | 0.36 | 0.017 | 19.0 | −0.15 | 62 | 7.0 | 1.48 | 38.6 | +0.12 | 54 |
| Dipesh Chakrabarty (p-308) | 253 (144/109) | 0.34 | 0.006 | 34.8 | −0.22 | 43 | 5.5 | 1.22 | 33.1 | −0.06 | 33 |
| Samuel Moyn (p-60414) | 186 (130/56) | 0.26 | 0.005 | 19.1 | −0.85 | 20 | 6.5 | 1.43 | 29.7 | −0.30 | 28 |
| Edward E. Baptist (p-348) | 104 (67/37) | 0.77 | 0.004 | 40.8 | **+2.15** | 98 | 18.6 | 1.34 | 63.8 | +1.26 | 90 |
| Elizabeth Hinton (p-2514) | 73 (57/16) | 0.72 | 0.005 | 57.6 | +1.63 | 95 | 26.5 | 1.53 | 73.1 | **+2.13** | 98 |
| George Chauncey (p-480) | 96 (62/34) | 0.48 | 0.004 | 46.4 | +0.36 | 56 | 15.7 | 1.33 | 56.6 | +0.69 | 76 |
| Ann Laura Stoler (p-78) | 442 (328/114) | 0.41 | 0.032 | 13.1 | +0.25 | (6 peers) | 5.0 | 1.54 | 30.7 | +0.23 | (6 peers) |
| James C. Scott (p-636) | 681 (464/217) | 0.31 | 0.026 | 11.3 | −0.20 | (2 peers) | 3.2 | 1.42 | 18.8 | +0.37 | (2 peers) |
| Michel Foucault (p-422) | 890 (646/244) | 0.23 | 0.008 | 18.4 | −0.66 | (1 peer) | 2.9 | 1.49 | 23.6 | +0.53 | (1 peer) |
| William M. Reddy (p-1421) | 112 (79/33) | 0.58 | 0.004 | 44.0 | +0.95 | 79 | 8.9 | 1.52 | 32.5 | −0.36 | 31 |
| Barbara H. Rosenwein (p-116) | 168 (124/44) | 0.42 | 0.006 | 40.5 | +0.08 | 64 | 7.9 | 1.44 | 42.0 | −0.20 | 40 |
| William Cronon (p-1415) | 326 (225/101) | 0.41 | 0.023 | 16.8 | +0.17 | 67 | 6.7 | 1.42 | 33.6 | +0.26 | 60 |
| Glen Sean Coulthard (p-515) | 48 (39/9) | 0.66 | 0.002 | 72.3 | +1.13 | 87 | 18.7 | 1.67 | 31.3 | +0.40 | 70 |

**Size explains most of the differences.** Foucault and Scott have the lowest raw cohesion (2.9, 3.2), but that
is what their size predicts (resid_z +0.5, +0.4). Their raw figures are not evidence of being frames beyond
size.

**Unusually tight for their size:** Baptist (inside +2.15 sd, cohesion +1.26) and Hinton (cohesion +2.13,
inside +1.63). Coulthard leans tight (inside +1.13). Each is read from within one tight field.

**Leaning dispersed:** Moyn (inside −0.85, peer 20%) and Foucault (inside −0.66). No named person is more than
1 sd dispersed for their size.

**About average:** Wolfe, Hartman, Beckert, Chakrabarty, Chauncey, Stoler, Reddy, Rosenwein and Cronon.

### Journal spread of fields (`journal_spread.py` → `journal-spread.csv`, `journal-spread-seeds.csv`)

**Setup:**

- **Articles:** parsed-JSTOR English articles.
- **Panel:** the 42 journals with 15 or more such articles in every window from 2000–04 to 2020–22.
- **Seeds:** resolved to the most-cited matching key; the resolutions are in `journal-spread-seeds.csv`.
  "Stedman Jones, Daniel" is not found, and "Whyte, Jessica" resolves to a key with only 3 citers.
- **Observed:** the number of panel journals with two or more articles citing a seed.
- **Null:** the same number of citing articles assigned to journals at random, in proportion to journal size in
  that window (multinomial, 5,000 draws).

| field | 2000-04 | 2005-09 | 2010-14 | 2015-19 | 2020-22 |
|---|---|---|---|---|---|
| Environmental (classic) | 23 vs 37.7 (z −8.9) | 19 vs 38.9 (−13.0) | 26 vs 39.2 (−9.2) | 25 vs 39.9 (−11.7) | 13 vs 21.9 (−4.4) |
| Anthropocene / energy | 14 vs 14.4 (−0.2) | 12 vs 22.1 (−5.1) | 16 vs 30.3 (−6.8) | 27 vs 37.9 (−6.7) | 16 vs 25.2 (−4.3) |
| Settler colonial / Indigenous | n=3 | 2 vs 0.8 (+1.6) | 3 vs 1.3 (+2.0) | 13 vs 16.2 (−1.8) | 8 vs 10.1 (−1.3) |
| History of emotions | 11 vs 16.1 (−2.9) | 13 vs 19.6 (−3.5) | 11 vs 18.5 (−4.0) | 20 vs 27.2 (−3.5) | 7 vs 6.7 (+0.2) |
| New history of capitalism | n=5 | 5 vs 7.2 (−1.5) | 9 vs 17.6 (−4.7) | 18 vs 31.8 (−6.7) | 13 vs 17.4 (−2.4) |
| Queer / sexuality | 14 vs 22.2 (−4.1) | 15 vs 27.0 (−5.8) | 12 vs 27.9 (−7.7) | 18 vs 28.9 (−5.2) | 8 vs 12.3 (−2.6) |
| Slavery's archive / Black studies | 5 vs 2.7 (+2.1) | 6 vs 12.1 (−3.8) | 12 vs 18.5 (−3.5) | 19 vs 27.4 (−3.9) | 12 vs 20.2 (−4.1) |
| Carceral state | – | n=3 | 2 vs 2.7 (−0.7) | 6 vs 11.8 (−3.7) | 5 vs 3.5 (+1.3) |
| Global / international / empire | 13 vs 26.8 (−6.5) | 29 vs 39.5 (−7.4) | 30 vs 40.6 (−10.0) | 37 vs 41.9 (−13.6) | 22 vs 33.7 (−5.7) |
| Digital history | 4 vs 4.2 (−0.2) | 7 vs 8.6 (−1.1) | 8 vs 12.8 (−2.9) | 17 vs 23.0 (−2.9) | 8 vs 6.4 (+1.2) |
| Disability / animals / senses / material | 8 vs 7.5 (+0.3) | 11 vs 14.5 (−2.0) | 18 vs 22.3 (−2.2) | 18 vs 24.5 (−3.2) | 6 vs 7.4 (−1.0) |
| Memory | 16 vs 27.5 (−5.3) | 15 vs 27.7 (−6.0) | 16 vs 29.5 (−6.3) | 23 vs 32.8 (−4.8) | 8 vs 11.7 (−2.3) |
| Older frames: class, gender, nation | 39 vs 41.7 (−5.4) | 38 vs 41.6 (−6.0) | 39 vs 41.6 (−4.4) | 41 vs 41.7 (−1.4) | 30 vs 30.9 (−0.4) |
| Neoliberalism | 5 vs 6.5 (−1.1) | 13 vs 11.7 (+0.8) | 13 vs 16.4 (−1.9) | 21 vs 26.7 (−2.8) | 11 vs 8.4 (+1.8) |
| Human rights | 10 vs 12.8 (−1.7) | 11 vs 13.1 (−1.3) | 14 vs 19.0 (−2.6) | 17 vs 25.4 (−4.1) | 8 vs 9.0 (−0.7) |

**Most fields sit in fewer journals than size alone predicts.** Their share of citing articles in the top three
journals is 2–4 times the null (see `top3_*` columns). A raw count of "N journals cite the field" is therefore
not evidence of a general frame; it has to be read against this null.

**Fields that spread like the null:** the older frames from 2015 (41 of 41.7 expected), neoliberalism in most
windows, and history of emotions in 2020–22. Small fields (n < 20) cannot be told apart from the null.

## Verdicts

1. **Thesis canon thinned 2000–04 → 2010–14.** Partly survives.
   - **Top-100 share at equal pick size:** too noisy to confirm. The pooled held-out share falls 0.4–0.5 pp at
     every depth, with intervals that include 0: full −0.4 [−1.6, 0.8]; D10 −0.4 [−1.3, 0.7]; D25 −0.5
     [−1.6, 0.6]. Only Canada is significant (full −3.6 [−6.2, −1.2]; D25 −2.0 [−3.5, −0.3]). US and GB are not.
     Within match-rate bands nothing is significant.
   - **Whole distribution:** flatter, and robustly so. Rarefied Gini at 4,000 citations, pooled: 0.109
     [0.100, 0.119] → 0.086 [0.077, 0.096]. Distinct people: 3,522 → 3,632.
   - **Within the ≥0.8 match-rate band:** Gini 0.121 [0.112, 0.128] → 0.087 [0.076, 0.102]. So under-matching
     of early bibliographies does not explain it away.
   - **By country:** CA 0.212 → 0.124 and US 0.145 → 0.107. GB is flat (0.111 → 0.106).
   - **Wording that survives:** "early-2000s thesis citation was somewhat more concentrated, mainly in Canada
     and the US". "A top 100 lost share" is not demonstrated.
2. **Thesis canon flat since 2010–14.** Survives for the top-100 measures. Pooled 2010-14 → 2020-25: full −0.1
   [−0.9, 0.8]; D10 −0.1 [−0.9, 0.9]; D25 +0.1 [−1.1, 1.2]. Every country and band interval includes 0.
   - Rarefied pooled Gini: 0.086 → 0.081, with overlapping intervals.
   - **Exception, GB:** in the rarefied measure GB flattened further, Gini 0.106 [0.099, 0.114] → 0.087
     [0.079, 0.095].
3. **Article canon thinned 1960s → 2000s.** Survives in every design.
   - **Top-100 share:** equal n, D10: 5.4 → 1.8%, difference −3.6 [−4.9, −2.5]. Equal journal weight: −2.9
     [−4.5, −1.3]. Full depth: −3.2 [−4.4, −2.2]. P400: −4.4 [−6.2, −2.8].
   - **Rarefied Gini:** 0.257 → 0.135.
   - **Caveats remain:**
     - Extraction quality by decade is unaudited.
     - 1960s articles with 10 or more people are a selected subset (970 of 5,051).
     - The panel is 18 specialist and national journals, without AHR, Past & Present or CHR.
4. **Article canon flat 2000s → 2010s.** Survives for top-100 share: D10 −0.0 [−0.9, 1.1]; D25 −0.4 [−1.7, 0.9];
   journal-weight −0.2 [−1.3, 1.0]. Rarefied Gini still drifts slightly down (0.135 → 0.125, overlapping
   intervals), so "flat or slowly thinning".
5. **Article canon heavier than thesis canon at equal depth and pick size.** Does not survive as stated.
   - **At P = 90 and fixed depth:** articles are higher by 0.5–1.0 pp, with intervals that just touch 0. D25
     2010s: +1.0 [0.0, 2.2]. D10 2000s: +0.5 [−0.2, 1.3].
   - **At full depth:** no difference (−0.3 [−1.1, 0.6]; −0.0 [−0.9, 0.8]).
   - **Against single-country theses at P = 30:** articles are equal (D10, D25) or lighter (full: −1.4
     [−2.2, −0.5]).
   - **Where the old figure came from:** the earlier "about 5% against 3%" came from unequal pick sizes.
6. **Bundling beyond journal and country exists.** Survives strongly, against a degree-preserving null.
   - **Pairs sharing anyone:** fewer than chance in all 123 groups (articles 0.205 vs 0.267, median z −19;
     theses 0.308 vs 0.481, median z −55).
   - **Overlap is concentrated:** the variance of overlap is 1.9× (articles) and 3.7× (theses) the null.
   - **Robust to co-authorship:** it holds with one person per cited work (1.8×, 3.6×).
   - **The old test was not a test:** mean shared count is fixed under this null, so the earlier
     "observed/expected" ratio could not test this.
7. **Named people tight or dispersed beyond their size.** Only Baptist (inside resid_z +2.15) and Hinton (cohesion resid_z +2.13; inside +1.63) are
   unusually tight for their size. Coulthard leans tight (+1.13). Moyn (−0.85) and Foucault (−0.66) lean
   dispersed, but none is beyond 1 sd. Foucault and Scott have low raw cohesion only because they are large. Everyone
   else sits within ±1 sd of size expectation. Every ego beats the random citer-set null by a wide margin
   (cohesion z > 2 for all 1,784), so that null alone does not single anyone out.

## Could not do or not done

- **No D25 articles for the 1960s at P = 90.** Only 79 panel articles in the 1960s have 25 or more people.
- **No equal-journal-weight D25.** That needs 25+ people per article in every journal-decade.
- **No 2020s article decade.** 2020–22 is too thin to compare.
- **Article rarefaction at M = 4000 with equal journal weight** has no 1960s or 1970s (too few citations at
  18 items per journal).
- **Intervals cover the split and subsample.** Picking, held-out bootstrap and equal-n subsampling are
  resampled, but the smallest pools (US/GB 2000–04, 76 theses) are used whole in every resample. Their
  intervals therefore understate item-level uncertainty for those windows.
- **Rarefied measures are in-sample.** They say "flatter", not "a canon lost share".
- **The match-rate audit is only partial.** Bands are stratified, but a wave-specific matching audit (which
  works fail to match by period) was not possible from metadata alone.
- **Person keys are still split.** Some people sit on more than one key (see `other_keys` in
  `ego-null-named.csv`). Any share for such a person is a lower bound.
