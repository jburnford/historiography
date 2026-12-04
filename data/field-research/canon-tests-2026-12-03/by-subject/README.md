# By subject: supervision, shared names and topic, using the thesis title codes (2026-12-03)

Every history PhD in the corpus now carries codes read from its title: period(s) studied, region(s) studied and
subfield(s) (one primary, up to two secondary), from `../thesis-topics/topics.csv` (codebook v2). A second pass by a language model (blind to the first)
coder agreed on period 86%, region 87% and primary subfield 82% of the time; one coder's primary is among the
other's three subfield codes 99% of the time (`../thesis-topics/validity.md`). So "shares at least one subfield
code" is the safer test and "same primary subfield" is noisy. "Not determinable" never counts as a shared code.

Counts, metadata and citation edges only. No thesis text, PDFs, `entries.jsonl`, `graph.json` or `graphml`.
"People" are keyed persons in the graph; they are not all historians.

Run every script alone, under the lock, from this folder:
`flock /home/jic823/historiography/build/.heavy.lock bash -c 'ulimit -v 7000000; python3 <script>'`,
with `OMP_NUM_THREADS=4`. Fixed seeds throughout.

## 1. Students of the same supervisor, compared within subject (`sup_codes.py` → `sup-codes.json`, `sup-codes-tables.txt`)

**Data.** The pair table of `../supervision2/` (rebuild with its `prep.py` and `pairs.py` if `_work/` is gone):
11,131 theses with 20 or more cited works; every unordered pair in the same country and title language. Kept here:
pairs at most 5 years apart, 5,016,638 pairs, of which 11,376 are sibling pairs (share a recorded supervisor;
1,518 supervisors). Every work written or edited by either author or any supervisor of either thesis is removed
before comparing. Outcomes as in supervision2: cosine over all works cited by 2+ theses ("all"), over works cited
by 2–5 theses ("rare"), and whether the pair shares any rare work ("any rare").

**Conditions.**
- (a) the pair shares at least one period code, at least one region code and at least one subfield code;
- (b) (a) and the same primary subfield;
- (c) (b) and the same institution;
- "+codes" (stricter): the control thesis must also carry every period, region and subfield code the two siblings
  share (so a sibling pair on "long 19th c. / Canada / labour + gender" gets controls on exactly that).

**Design (anchor, main).** For each sibling pair (i, j) that itself meets the condition, and each end i, the
controls are non-siblings k of i in the same country and language, within 5 years, in j's bibliography-depth band,
such that the pair (i, k) meets the same condition. The pair's control value is the mean of its two ends. A
stratified version (cells of country × language × year gap × depth bands [× primary code] [× same institution])
gives the same picture (in the json).

**Intervals.** 1,000 bootstrap resamples of supervisors (each pair assigned to its first shared supervisor);
pair-weighted ratio of sums, and "eq" = each supervisor weighted equally.

### 1a. Selection: do supervisors' students share codes more often than their colleagues?

Pairs within 5 years, same country and language:

| share of pairs that … | siblings (11,376) | same institution, not siblings (537,619) | other institution (4.47M) | siblings ÷ same institution |
| --- | --- | --- | --- | --- |
| share a period code | 58.2% | 29.0% | 31.4% | 2.0 [1.9–2.1] |
| share a region code | 70.1% | 29.9% | 29.6% | 2.3 [2.2–2.5] |
| share any subfield code | 46.3% | 25.8% | 23.4% | 1.8 [1.7–1.9] |
| same primary subfield | 12.7% | 4.7% | 3.7% | 2.7 [2.4–3.0] |
| (a) period + region + subfield | 19.8% | 3.3% | 3.0% | 6.0 [5.7–6.5] |
| (b) (a) + same primary | 5.1% | 0.6% | 0.5% | 8.4 [7.4–9.6] |

Equal supervisor weight gives 20.8% for (a) and 5.3% for (b). By country, (a) for siblings / same-institution
colleagues: US 17.4% / 2.1%, CA 20.4% / 2.4%, GB 26.2% / 2.0%, BR 21.8% / 6.0%. Restricting to titles coded with
high confidence on both sides: 24.0% / 3.8%.

**Reading.** A supervisor's students write on the same period, place and kind of subject six times as often as
two students of the same department in the same years. That is the selection side (or topic steering). It is
large, but four in five sibling pairs still do *not* share all three facets.

### 1b. Bibliography similarity within subject

Ratio of sibling similarity to control similarity [95% interval]; "eq" = supervisors weighted equally.
Pairs = sibling pairs with at least one control.

| control | sibling pairs | all works | eq | rare works | any rare shared |
| --- | --- | --- | --- | --- | --- |
| none (country, language, gap, depth; stratified) | 11,374 | 4.98 [4.62–5.38] | 6.00 | 18.7 | 12.9 |
| none + same institution (stratified) | 11,365 | 4.67 [4.36–5.01] | 5.51 | 12.3 | 9.6 |
| (a) period + region + any subfield | 2,202 | 2.06 [1.97–2.16] | 2.08 | 3.38 [2.98–3.87] | 2.36 [2.14–2.59] |
| (a) + same institution | 1,666 | 1.83 [1.72–1.96] | 1.83 | 3.02 | 2.42 |
| (a) +codes | 1,919 | 1.60 [1.52–1.69] | 1.59 | 2.27 | 1.81 [1.66–1.98] |
| (b) same primary | 519 | 1.64 [1.50–1.79] | 1.71 | 2.63 | 2.03 |
| (b) +codes | 422 | 1.49 [1.35–1.65] | 1.50 [1.32–1.69] | 2.02 [1.45–2.86] | 1.73 [1.45–2.06] |
| (c) same primary, same institution | 252 | 1.45 [1.30–1.66] | 1.51 | 2.60 [1.85–3.64] | 2.06 [1.58–2.65] |
| **(c) +codes** | **175** | **1.33 [1.17–1.55]** | **1.33 [1.14–1.57]** | **2.35 [1.55–3.35]** | **1.70 [1.25–2.23]**; eq 1.55 [1.09–2.20] |
| (c) + title words at least as close as the sibling's | 159 | 1.09 [0.93–1.30] | 1.18 [1.00–1.37] | 1.67 [1.13–2.52] | 1.39 [1.04–1.90] |
| (c) +codes + title words at least as close | 119 | 1.07 [0.93–1.27] | 1.06 [0.88–1.26] | 1.54 [0.84–2.59] | 1.20 [0.78–1.80] |

Absolute values on the (c) +codes row: mean cosine 0.093 for siblings against 0.070 for controls; 27% of sibling
pairs share a rare work against 16% of controls.

Sensitivity (all works, ratio):
- Both titles coded with high confidence: (a) 2.03, (b)+codes 1.39 [1.21–1.59], (c)+codes 1.26 [1.08–1.54].
- Titles flagged "not history" or "uninformative" dropped: no change (1.60, 1.48, 1.32).
- English titles only: (a) 2.10, (a)+codes 1.64 [1.51–1.77], (b)+codes 1.50 [1.33–1.68], (c)+codes 1.64
  [1.22–2.16] on 49 pairs, (c) + title words 1.58 [1.18–2.08] on 40 pairs.
- By country, (a)+codes: US 1.63 [1.50–1.77], CA 1.60 [1.34–1.98], GB 1.62 [1.29–2.13], BR 1.58 [1.49–1.69].
  (b)+codes: US 1.60, CA 1.36, BR 1.52. The (c) rows are mostly Brazilian (122 of 175 pairs on (c)+codes; BR
  1.25 [1.09–1.46]); the US has 43 pairs on (c), too few for the +codes row.
- The English title-embedding control on top of (c)+codes leaves 18 pairs: not reported.

### 1c. Dose: how many facets the siblings share (stratified cells + same institution)

| facets shared (period, region, any subfield) | sibling pairs | all works | any rare shared |
| --- | --- | --- | --- |
| none | 767 | 5.15 [4.48–5.88] | 21 |
| one | 3,594 | 3.62 [3.30–3.95] | 7.7 |
| two | 4,753 | 2.65 [2.50–2.82] | 4.0 |
| three | 2,180 | 1.92 [1.82–2.02] | 2.2 |

Here siblings are compared with colleagues who share the same number of facets *with each other*. The ratio falls
as the siblings' own topical match rises: siblings on different subjects are 5 times as alike as colleagues on
different subjects, siblings on the same subject about twice as alike as colleagues on the same subject.

### Reading of section 1

- Within subject the sibling excess on all works is about **1.3 to 1.6**: 1.60 with period, region and subfield
  codes matched exactly, 1.49 adding the same primary subfield, 1.33 [1.17–1.55] adding the same institution.
  This agrees with supervision2's 1.5 from title embeddings, and is a little lower at the strictest step.
- **No plateau.** Each tightening lowers the ratio. Adding title words on top of the codes and institution takes
  it to about 1.1, with an interval that includes 1 (119–159 pairs, two thirds of them Brazilian, and controls
  that are on average closer by title than the sibling, so this step over-matches). For English titles the same
  step stays at 1.6 on 40 pairs.
- **Rare works** hold up better than all works: under (c)+codes siblings are about 1.7 times as likely to share a
  rarely cited work [1.25–2.23], 1.55 with supervisors weighted equally [1.09–2.20]. With title words also
  matched the interval includes 1.
- **Selection is large.** Siblings share all three facets six times as often as departmental colleagues.
- **Training and selection still cannot be separated.** Matching on topic removes whatever part of the effect
  works through topic, whether the supervisor recruited students close to their own work or steered them there.
  The within-subject residual fits a reading list passed on through supervision, but it also fits students
  choosing supervisors whose reading they already share, and title codes still miss part of the topic (the
  ratio keeps falling as the match tightens). The comparison is also confined to the fifth of sibling pairs who
  share all three facets.

**Limits.** Codes are from titles only and are noisy for primary subfield (agreement 0.82), for low-confidence
titles, Sweden and "other" countries. Supervisor records are uneven by country; unrecorded siblings among the
controls bias toward 1. Controls at the strictest steps are few (median 1–3 per end).

## 2. Is there a shared canon across subjects? (`build_people.py`, `canon_cells.py`, `summarize_names.py`, `pair_share.py`)

**Data.** English-language History PhDs (United States, Britain, Canada outside Quebec: Laval, Montréal, UQAM,
Sherbrooke, UQTR, UQAC, UQAR excluded), 2010–2025, citations whose `cites.source` contains `thesis`, people via
`authored.parquet` (`build_people.py` → `_work/people.parquet`; 5,557 theses with any cited person). Theses with at
least 25 cited people: **5,239** (US 2,708, GB 1,425, CA 1,106). Cells: primary subfield,
each period code, each region code, keeping cells with 100+ theses: **23 subfields, 8 periods, 16 regions**
(18 regions at depth 10). Periods and regions can overlap (a thesis can carry up to three of each).

**Pitfalls avoided** (see `../README.md`, `../rebuild/README.md`). Every list is picked on one random half of the
theses and measured on the other. Lists compared with each other are picked on the same number of theses. Cells
are compared at the same number of theses (40 drawn per cell, per resample). Bibliography depth is equalised: a
thesis citing L people gives each of them weight 25/L, the chance the person survives if the bibliography were cut
to 25 names at random (and 10/L in the depth-10 check). Reach at depth 25 is computed exactly, not by sampling.

### 2a. Named people (`canon-names-D25.csv`, `canon-names-cells-D25.csv`, `canon-names-summary.csv`)

The 100 people with the widest depth-25 reach in half A; everything measured in half B (2,620 theses). 77 of the
100 are the same when the halves are swapped; the spread measure correlates 0.85–0.93 between the two directions.

"Cells at ≥5%" = cells in which at least 1 in 20 half-B theses cites the person (full bibliography). "Spread vs
chance" = how evenly the person's depth-25 reach is spread over cells (effective number of cells), divided by what
the same thesis numbers give when cells are drawn at random: 1 = as even as chance, 0.3 = concentrated.

| person | cites them (half B) | subfields at ≥5% (of 23) | periods (of 8) | regions (of 16) | spread vs chance, subfield / region |
| --- | --- | --- | --- | --- | --- |
| Michel Foucault | 16.3% | 23 | 8 | 15 | 0.83 / 0.94 |
| Benedict Anderson | 14.3% | 20 | 7 | 16 | 0.80 / 0.95 |
| James C. Scott | 11.3% | 21 | 7 | 14 | 0.88 / 0.92 |
| E. P. Thompson | 7.3% | 16 | 5 | 7 | 0.79 / 0.76 |
| Edward Said | 7.8% | 15 | 6 | 14 | 0.82 / 0.89 |
| Frederick Cooper | 8.0% | 15 | 6 | 10 | 0.84 / 0.68 |
| Ann Laura Stoler | 7.2% | 14 | 5 | 8 | 0.73 / 0.71 |
| Eric Hobsbawm | 6.6% | 13 | 6 | 14 | 0.87 / 1.00 |
| Pierre Bourdieu (p-1129) | 6.8% | 12 | 8 | 14 | 0.72 / 1.07 |
| Richard White | 8.1% | 12 | 5 | 6 | 0.48 / 0.46 |
| William Cronon | 5.7% | 8 (top: environmental 51%) | 3 | 3 | 0.37 / 0.56 |
| Joan Wallach Scott | 5.8% | 9 (gender 35%) | 6 | 7 | 0.40 / 0.87 |
| Steven Shapin | 3.8% | 5 (science 53%) | 2 | 3 | 0.26 / 0.76 |
| Roy Porter | 3.5% | 5 (medicine 36%) | 2 | 4 | 0.28 / 0.83 |
| Donald Worster | 3.2% | 4 (environmental 42%) | 0 | 3 | 0.29 / 0.64 |
| Ira Berlin | 2.8% | 4 (slavery 33%) | 2 | 1 | 0.37 / 0.25 |
| Pierre Nora | 2.2% | 1 (memory 25%) | 1 | 1 | 0.37 / 1.07 |
| Partha Chatterjee | 3.1% | 2 | 2 | 3 | 1.02 / 0.27 |
| Ian McKay | 3.1% | 3 | 0 | 1 | 0.85 / 0.14 |

**Reading.**
- **Only three names are cited across nearly all subjects:** Foucault (at least 1 in 20 theses in all 23
  subfields, lowest diplomatic and international 6.5% and military 7.5%, highest medicine and health 38%), James C. Scott (21 of 23) and Benedict Anderson
  (20 of 23). The next tier (Thompson, Said, Cooper, Stoler, Hobsbawm, Bourdieu) clears 1 in 20 in 12–16 subfields.
  Of the 100, 60 clear it in five subfields or fewer; 10 clear it in twelve or more.
- **No name is spread as evenly as chance.** Even Foucault's readership is more concentrated by subfield than
  random cells would give (0.83). Theory names are concentrated by subfield but not by region (Bourdieu,
  Hobsbawm, Habermas, Weber about 1.0 on region); national-history names the other way (Chatterjee, McKay,
  Foner, Granatstein, Morton 0.14–0.30 on region, near chance on subfield).
- **Confined names** are the subfield founders: Shapin and Daston (science), Porter and Charles Rosenberg
  (medicine), Worster and Cronon (environment), Nora (memory), Berlin and Walter Johnson (slavery), Joan Scott
  and Butler (gender). Each is cited by a third to a half of theses in their own subfield and by almost none
  elsewhere.

### 2b. Do subject lists travel? Lists picked on equal numbers of theses (`canon-cells-D25-P40.json`)

Per resample (200): random split; in half A a top-25 list is picked on exactly 40 theses of each cell, and a
"general" list on 40 theses drawn from all of half A; each list is measured on 40 half-B theses of every cell.
Measure: share of theses whose bibliography, cut to 25 names, keeps at least one list member (mean [95% interval]).

| cells | own cell's list, at home | a list from another cell | general list (same pick size) | general list picked on the whole half (≈2,600 theses) |
| --- | --- | --- | --- | --- |
| 23 subfields | 41% [39–43] | 13% [12–14] | 18% [11–24] | 32% [31–34] |
| 8 periods | 32% [28–36] | 13% [11–15] | 17% [9–23] | 30% [27–33] |
| 16 regions | 46% [43–49] | 12% [10–13] | 18% [9–24] | 31% [29–33] |

Same on the share of all cited people taken by the list: subfields 2.5% at home against 0.6% elsewhere (4.2
times [3.8–4.7]); regions 3.0% against 0.5% (5.8 times); periods 1.7% against 0.6% (2.8 times).

- A subfield's own 25 names, picked from only 40 of its theses, reach 41% of its other theses at depth 25; carried
  to another subfield they reach 13%. A general list picked on the same number of theses reaches 18%.
- Even a general list picked on 65 times as many theses reaches only 0.78 [0.73–0.83] of what a subfield's own
  small list reaches at home (regions 0.67; periods 0.94, so periods are the least distinct).
- Strongest home lists: slavery 66%, environment 65%, Indigenous 64%, science 60%, medicine 53%; South Asia 76%,
  Mexico 60%, Canada 58%; ancient 55%. Weakest: political 12% (barely above other lists' 11%), religion 26%,
  state and administration 26%, Britain and Ireland 25%, the twentieth-century periods 24–26%.
- Checks: picks of 80 theses (cells of 180+; 8 subfields, 7 periods, 9 regions): home 38% against elsewhere 10%
  for subfields, general 19%. Depth 10: home 19% against 4.7% for subfields (3.95 times), general 5.8%.

### 2c. Pairs sharing a top-100 name (`pair-share-D25.json`, `pair-share-D10.json`)

As `../pairwise_sharing.py`: 20 resamples; each thesis cut to 25 names at random; top 100 picked in half A;
measured on 2,500 theses of half B (3.1 million pairs per resample).

| pairs … | share sharing a top-100 name: yes / no | ratio | share sharing anyone: yes / no |
| --- | --- | --- | --- |
| all pairs | 1.18% | | 3.3% |
| same primary subfield (3.5% of pairs) | 1.85% / 1.16% | 1.60 [1.47–1.71] | 7.8% / 3.1% |
| share any subfield code (22%) | 1.61% / 1.06% | 1.53 [1.45–1.59] | 5.3% / 2.7% |
| share a period code (30%) | 1.54% / 1.03% | 1.50 [1.42–1.60] | 5.3% / 2.4% |
| share a region code (13%) | 1.82% / 1.08% | 1.68 [1.53–2.02] | 8.5% / 2.4% |
| same country (39%) | 1.38% / 1.05% | 1.32 [1.25–1.38] | 4.2% / 2.6% |
| period + region + subfield (1.4%) | 3.11% / 1.15% | 2.70 [2.36–3.23] | 19.6% / 3.0% |

Within same-country pairs the ratios are the same (subfield 1.57, period 1.52, region 1.70). Depth 10 gives the
same ratios (1.60, 1.52, 1.54, 1.58; all three facets 2.67) on much smaller shares (0.18% of all pairs).

**Reading of section 2.** There is a thin shared layer and thick subject canons. Three names (Foucault, Scott,
Anderson) are read in nearly every subject; a dozen more in about half. Everything else is local: a subject's own
leading names reach three to four times as many of its theses as another subject's leading names do. Sharing a
leading name is 1.5 times as likely when two theses share a subfield, period or region, and 2.7 times when they
share all three; but it is the shared *top-100* that is only 1.5–2.7 times more likely, whereas sharing *anyone*
is 6.5 times more likely when all three facets match (19.6% against 3.0%). The general names connect subjects;
the subject names do the work inside them.

**Limits.**
- Person-key defects touch the named table. Bourdieu is split: p-1129 (352 theses in the whole set) and p-261141
  "Pierre Bourdıeu" (88 theses) are the same person, so his reach is understated by up to a fifth. p-1514 is
  Aristotle, with a translator's name in the label ("Aristotle, William Ellis"). Edited volumes are not credited
  to their editors. Namesakes may inflate some keys.
- Title codes are noisy for primary subfield; periods and regions overlap.
- Cells of 100 theses give 40-thesis draws: named per-cell figures are rough (one thesis = 2.5 points at full
  depth in a 40-thesis draw; the named per-cell figures use all half-B theses in the cell, 46–823).
- Full-depth "x% cite them" mixes in bibliography length (which differs by subject); the spread measure and
  section 2b are depth-equalised.

## 3. How much of who-cites-whom do the title codes explain? (`overlap.py` → `overlap.json`)

**Data.** The 5,239 theses of section 2 (25+ cited people), after removing each thesis's own author(s) and
recorded supervisor(s) from its list (mean 108 cited people per thesis). All 13.7 million pairs are classified;
up to 150,000 per group are measured (seed 0). Intervals: 200 bootstrap reweightings of theses.

Measures for a pair: **of every 100 people one thesis cites, how many the other also cites** (both directions
averaged; "per 100"); the same with each bibliography cut to 25 names at random (exact expectation; "per 100 at
depth 25"); and whether they cite anyone in common.

| pairs | pairs in the set | per 100 | per 100 at depth 25 | cite anyone in common |
| --- | --- | --- | --- | --- |
| all pairs | 13,715,703 | 0.61 [0.59–0.63] | 0.14 | 28% |
| share no facet (period, region, any subfield) | 6,675,701 (49%) | 0.29 [0.27–0.30] | 0.07 | 19% |
| share one facet | 5,288,261 (39%) | 0.60 [0.58–0.63] | 0.14 | 31% |
| share two facets | 1,563,910 (11%) | 1.57 [1.52–1.62] | 0.36 | 52% |
| share all three | 187,831 (1.4%) | 4.2 [4.1–4.3] | 0.98 | 78% |
| all three, same country | 114,988 | 4.5 [4.4–4.7] | 1.07 | 80% |
| same primary subfield + period + region | 32,268 | 5.8 [5.5–6.0] | 1.38 | 85% |
| same institution, not same supervisor | 438,901 | 0.83 [0.79–0.86] | 0.19 | 32% |
| same institution, not same supervisor, all three facets | 8,764 | 5.5 [5.2–5.8] | 1.32 | 84% |
| same supervisor | 8,020 | 6.4 [6.1–6.8] | 1.60 | 87% |
| same supervisor, all three facets | 1,496 | 10.2 [9.6–11.1] | 2.61 | 97% |

Same country, no facet shared: 0.35; one: 0.72; two: 1.83. Mean bibliography length rises only slightly with
shared facets (106 to 116 people), so the gradient is not a depth effect (the depth-25 column has the same shape).

Where the overlap sits: pairs sharing all three facets are 1.4% of pairs and hold 9% of all shared citations;
pairs sharing two or three are 13% of pairs and hold 39%; pairs sharing nothing are 49% of pairs and hold 23%.

**Reading.** Two theses picked at random share well under 1 in every 100 names they cite (0.6). Two theses on
the same period, place and theme share about 4 in 100 (5.8 if the primary subfield is also the same), seven
times the average and fifteen times two theses with nothing in common. Two students of the same supervisor share
6.4 in 100 overall and 10 in 100 when they also share period, place and theme, about twice their same-subject
departmental colleagues (5.5). The title codes explain a great deal of who reads whom, in proportion; in absolute
terms, even the closest pairs share few names.

**Limits.** Codes from titles only; persons are keyed people (not all historians), with the key defects noted in
section 2; the bootstrap reweights theses and does not cluster by supervisor (see section 1 for supervisor
intervals); full-depth figures depend on bibliography length.

## Files

| file | what |
| --- | --- |
| `codes.py` | title codes → bitmasks (shared) |
| `sup_codes.py` → `sup-codes.json`; `summarize_sup.py` → `sup-codes-tables.txt` | section 1 |
| `build_people.py` → `_work/people.parquet`, `_work/own.parquet` | base table for sections 2–3 |
| `canon_cells.py [D] [P]` → `canon-cells-D{D}-P{P}.json`, `canon-names-D{D}.csv`, `canon-names-cells-D{D}.csv`, `_work/transfer-*.npz` | section 2a, 2b (run `25 40` last: the named CSVs come from the P=40 run; `25 80` and `10 40` are checks) |
| `summarize_names.py` → `canon-names-summary.csv` | section 2a table |
| `pair_share.py [D]` → `pair-share-D25.json`, `pair-share-D10.json` | section 2c |
| `overlap.py` → `overlap.json` | section 3 |

Section 1 needs `../supervision2/_work/` (rebuild with `../supervision2/prep.py` and `pairs.py`). `_work/` here,
`*.npz` and `*.parquet` are git-ignored.
