# Supervision test, second round: a topic control that does not use citations (2026-12-03)

**Question.** Do doctoral students of the same supervisor ("siblings") cite more of the same works than
topic, institution and period explain?

**Why a second round.** An adversarial review of `../supervision_test.py` raised six objections:
1. The field control was built from citations, so it cannot tell training apart from supervisors taking on
   students whose topics are already close.
2. No plateau was shown.
3. K and the seed were changed together.
4. There were no intervals, pairs were counted twice, and big supervisors dominated.
5. Siblings in different clusters were dropped.
6. Rare-work overlap might be a small tail, or shared archives.

This folder answers each one. It uses the 2026-12-03 graph, metadata, counts and citation edges only. No thesis
text, PDFs, `entries.jsonl`, `graph.json` or `graphml` were read.

## Data and outcome

- **Theses.** 11,131 graph thesis works with a corpus record (`diss-thesis:` anchor → `dissertations.csv`) and
  at least 20 cited works, as in round one. Countries: US 3,279, BR 2,187, CA 1,898, GB 1,827, FR 908 and others.
- **Siblings.** Two theses that share a recorded supervisor (`supervised.parquet`). There are 17,957 unordered
  sibling pairs in the same country and title language. The 1,095 lost are cross-country or cross-language
  (mostly CA English/French) or more than 30 years apart. 11,376 pairs are within 5 years (the main sample).
  **Each unordered pair counts once.**
- **Outcome.** Cosine similarity of the two bibliographies, on:
  - all works cited by at least 2 theses ("all");
  - works cited by 2-5 theses ("rare");
  - whether the pair shares any rare work ("any rare").

  Every work written or edited by either author, or by any supervisor of either thesis, is removed first.
- **Intervals.** 1,000 bootstrap resamples of supervisors: each pair is assigned to its first shared supervisor,
  and supervisors are drawn with replacement. Two versions:
  - pair-weighted ratio of sums;
  - "eq": each supervisor weighted equally (ratio of supervisor means).

  The top 10% of supervisors hold about half of all sibling pairs, so the eq column matters.
- **Implausible supervisor keys.** As specified (students spread over more than 45 years, or more than 3
  institutions), only 1 key is flagged (3 pairs). A looser flag (span over 30 years, or 3 or more institutions)
  catches up to 55 keys (48 by span, 7 by institutions) and 828 pairs. Every result moved by at most 0.05 when they were dropped; both versions are in
  `tables.txt`.

## 1. Topic control from titles

The title signals:
- **TF-IDF.** Title words are matched within country. Accents are stripped and stopwords removed for 8 languages,
  with Snowball stems and decade/century tokens taken from years in the title.
- **Embeddings.** `all-MiniLM-L6-v2`, from the local cache only (`embed.py`, offline). It covers English titles
  only (7,526 theses): no multilingual model was cached, so BR and FR titles have TF-IDF only.

Sibling titles are closer than chance, but not much: the mean TF-IDF similarity is 0.048 for siblings against
0.018 for same-institution non-siblings, and half of sibling pairs share no title word.

Two designs (`title_test.py`):

- **A. Stratified (exact cells).** A sibling pair's control is the mean over all non-sibling pairs in the same
  cell: country × language × year-gap bin × depth-band pair × title-similarity bin (× same institution).
  Cells with fewer than 5 controls are dropped; coverage is shown.
- **B. At least as close by title.** For each end i of a sibling pair (i, j), the controls are non-siblings of i
  that meet all of:
  - same country and language;
  - within ±5 years;
  - in j's bibliography-depth band;
  - title similarity to i **≥ that of j** (optionally also at i's institution).

  The pair's control is the mean of its two ends. This design over-matches on topic, because controls are on
  average closer by title than the sibling, so it leans conservative.

Ratio = sibling ÷ control, with the 95% interval in brackets (pairs within 5 years of each other):

| design | pairs | all works | eq | rare works | any rare shared |
| --- | --- | --- | --- | --- | --- |
| A0 no topic control | 11,376 | 5.10 [4.72-5.48] | 6.05 | 19.2 | 13.6 |
| A0 + same institution | 11,375 | 4.63 [4.33-4.97] | 5.44 | 12.4 | 9.5 |
| A TF-IDF bins + depth | 11,314 | 3.91 [3.69-4.16] | 4.40 | 9.5 | 7.6 |
| A TF-IDF + depth + same inst. | 11,121 | 3.60 [3.41-3.81] | 4.00 | 6.6 | 6.0 |
| A TF-IDF + named institution | 11,096 | 3.15 [2.95-3.38] | 3.56 | 6.1 | 5.8 |
| A English: embedding + TF-IDF + depth + same inst. | 6,658 | 2.89 [2.66-3.13] | 2.98 | 3.8 | 3.3 |
| B TF-IDF ≥ sibling | 11,179 | 2.92 [2.75-3.11] | 3.37 | 5.2 | 4.6 |
| B TF-IDF ≥ sibling, same institution | 10,330 | 2.37 [2.23-2.54] | 2.69 | 3.6 | 3.7 |
| B English: embedding AND TF-IDF ≥ sibling | 6,545 | 1.55 [1.43-1.69] | 1.63 [1.52-1.75] | 1.55 [1.36-1.77] | 1.64 [1.49-1.80] |
| **B English: embedding AND TF-IDF ≥ sibling, same institution** | **4,889** (70% coverage) | **1.51 [1.36-1.68]** | **1.49 [1.36-1.64]** | **1.36 [1.15-1.65]**; eq 1.23 [0.99-1.53] | **1.53 [1.35-1.75]** |

In absolute terms, on the last row: mean cosine is 0.026 for siblings against 0.017 for controls, and 17.0% of
sibling pairs share a rare work against 11.1% of controls. Dropping the flagged supervisors, or keeping only
controls whose own supervisor is recorded, changes nothing material.

## 2. Dose-response and the plateau question

### By title similarity

Siblings are compared with non-siblings who are equally close by title (cells: embedding percentile bin +
coarse TF-IDF + depth + same institution). English only; all works; each band shows the ratio [95% interval]
and the number of sibling pairs.

| embedding percentile of the pair | <p50 | p50-80 | p80-90 | p90-95 | p95-98 | p98-99 | p99-99.5 | ≥p99.5 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ratio, all works | 7.9 | 5.6 | 4.0 | 3.15 | 2.5 | 2.2 | 1.7 [1.4-2.1] | 1.7 [1.5-1.9] |
| sibling pairs | 875 | 1,557 | 1,134 | 962 | 891 | 356 | 191 | 336 |

The ratio falls steadily as the topical match tightens. It only levels off at about **1.7** in the top 1% of
title similarity, on about 500 pairs. With the named institution instead of depth, the last bands read 3.1 and
1.8 on 66 and 126 pairs.

TF-IDF bands (all languages) show the same pattern:

| TF-IDF band | 0 | (0, .05) | [.05, .1) | [.1, .2) | [.2, .3) | ≥.3 |
| --- | --- | --- | --- | --- | --- | --- |
| ratio | 4.7 | 3.2 | 3.3 | 3.2 | 2.3 | 2.3 |
| sibling pairs | 5,661 | 1,951 | 1,616 | 1,525 | 340 | 28 |

**Reading.** There is no clear plateau on the title axis. The ratio keeps falling until the closest few
hundred pairs, where it sits around 1.5-2. Those top bands are where design B's 1.5 comes from.

### Citation-cluster control

`cluster_sweep.py` uses the half-split design (clusters from half A of each bibliography, outcome on half B).
Every sibling pair is kept. Cross-cluster siblings are compared with non-siblings in the same cluster pair.

K sweep at seed 0 (split and SVD held fixed; only K varies):

| K | 50 | 100 | 200 | 300 | 500 |
| --- | --- | --- | --- | --- | --- |
| cluster pair, all siblings | 2.58 | 2.45 | 2.25 | 2.13 | 2.02 [1.94-2.11] |
| cluster pair + same institution | 2.26 | 2.06 | 1.86 | 1.85 | 1.76 [1.65-1.90] |
| coverage of the line above | 96% | 88% | 73% | 56% | 34% |
| same-cluster siblings only, + same institution | 1.95 | 1.61 | 1.44 | 1.41 | 1.52 [1.32-1.75] |
| cross-cluster siblings, + same institution | 2.67 | 2.45 | 2.12 | 2.04 | 1.83 |
| share of siblings in the same cluster | 34% | 24% | 17.5% | 14% | 10% |
| same share, same-institution non-siblings | 7.0% | 3.5% | 1.9% | 1.4% | 0.9% |
| same share, other-institution non-siblings | 5.3% | 2.6% | 1.4% | 1.0% | 0.6% |

- With no cluster control, the half-B outcome gives 4.71 [4.37-5.06].
- At K=100, seeds 0-4 give 2.06, 2.06, 2.06, 2.08 and 2.07 (cluster pair + same institution). Seed noise is
  negligible: round one's movement came from K.
- Within the same cluster, the ratio flattens at about **1.4-1.5** from K=200 on, with overlapping intervals.
  This is the nearest thing to a plateau in the data, but coverage falls quickly as K grows.
- Adding a title band inside the cluster cells gives 1.98 at K=100 and 1.80 at K=300.
- Siblings fall in the same citation cluster 5-11 times as often as random same-institution pairs (more as K
  grows).

## 3. Uncertainty

All rows above carry supervisor-clustered intervals. Weighting supervisors equally:
- gives ratios a little higher on loose controls, because small supervisors have higher ratios;
- gives about the same ratio under the strictest control (1.49 against 1.51);
- gives a lower rare-work ratio (1.23 [0.99-1.53]).

## 4. All siblings kept

No sibling pair is dropped for being in different clusters (round one dropped about 76% of them at K=100).
Cross-cluster siblings show *larger* ratios than same-cluster ones against matched cluster-pair controls.

## 5. What the shared rare works are

`rare_works.py` compares sibling pairs (within 5 years) with design-B control pairs (one random title-matched
control per end, 22,009 pairs). Counts are occurrences of a rare work shared by a pair. The graph level covers
cited works in the graph (keyed, or matched to the catalogue).

| | siblings | controls |
| --- | --- | --- |
| pairs | 11,376 | 22,009 |
| pairs sharing any rare work | 18.1% | 3.8% |
| shared rare works per pair (mean) | 0.41 | 0.065 |
| same, with each pair capped at 3 | 0.30 | 0.056 |
| share of shared works held by the top 5% of pairs | 61% | ~100% |
| kind: book / article / chapter / other / thesis | 76 / 22 / 1.1 / 0.5 / 0.3% | 79 / 20 / 0.8 / 0.6 / 0.3% |
| work has a keyed author | 89% | 87% |
| author is a doctoral student of one of the pair's supervisors | 0.9% (44) | 0.3% (5) |
| published 1980 or later | 77% | 77% |
| published before 1900 | 3.0% | 2.4% |

The corpus level counts every parsed bibliography entry, including unmatched ones; sides come from the
2026-10-23 release, where recorded:

| | siblings | controls |
| --- | --- | --- |
| pairs sharing any rare entry | 26.1% | 5.3% |
| shared entries not matched to any graph work | 61% | 57% |
| with a side recorded: both secondary | 54% | 47% |
| with a side recorded: unspecified | 29% | 36% |
| with a side recorded: one primary, one secondary | 12% | 13% |
| with a side recorded: both primary | 4.8% | 4.1% |
| side not recorded (entry or thesis newer than the release) | 49% | 60% |

**Reading.** The shared rare works are overwhelmingly secondary scholarship: books first, then articles, mostly
published since 1980, with keyed authors. Shared primary sources are a small minority, and their share is about
the same for siblings and for controls.

The excess is not a tail. Capping each pair at 3 shared works leaves a ratio of about 5, against about 6
uncapped. The share of pairs sharing anything is 4.8 times higher.

Works by fellow students of the supervisor ("lineage" works) are under 1%. Archival items almost never reach
"rare" (cited by 2-5 theses), because their entries are seldom matched across theses. Shared archives therefore
cannot be measured here.

## 6. Timing and co-supervision

Siblings are compared within year-gap bins, so the general effect of closeness in time is controlled
(TF-IDF + depth + same-institution cells):

| years between siblings | 0-1 | 2-3 | 4-5 | 6-8 | 9-12 | 13-20 | 21-30 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ratio, all works | 3.61 | 3.56 | 3.62 | 3.68 | 3.71 | 3.22 | 3.20 |
| sibling pairs | 3,757 | 4,143 | 3,221 | 3,083 | 1,984 | 1,117 | 188 |

**No seminar-cohort effect.** Siblings who overlapped are no more alike, relative to their period, than siblings
8-12 years apart. The sibling excess is a stable property of the supervisor, which fits a lasting supervisor
profile, whether that comes from training or from recruiting.

Co-supervision (ratio, all works, pair-weighted / eq):

| | pair-weighted | eq | sibling pairs |
| --- | --- | --- | --- |
| both single-supervised | 3.41 | 3.97 | 8,143 |
| one shared supervisor, a thesis co-supervised | 4.75 | 4.66 | 2,789 |
| share 2 or more supervisors | 3.99 | 6.13 | 189 |

There is no dilution under co-supervision. The baselines differ by country, so do not read much into this.

## 7. By country

| country | A: TF-IDF + depth + same inst. | B: TF-IDF ≥ sibling, same inst. | B: English, embedding + TF-IDF ≥ sibling, same inst. |
| --- | --- | --- | --- |
| US | 5.01 [4.56-5.50] (4,837) | 3.36 [2.86-4.00] | 1.49 [1.27-1.73] (3,432) |
| CA | 5.31 [4.71-6.00] (1,965) | 3.28 [2.79-3.90] | 1.54 [1.34-1.83] (1,119) |
| GB | 6.47 [4.68-8.54] (401) | 5.69 [4.04-7.74] | 1.55 [1.18-2.01] (334); eq 1.27 [0.96-1.67] |
| BR | 2.69 [2.49-2.88] (3,880) | 1.83 [1.73-1.94] | (no embedding model for Portuguese) |
| FR | 7.9 [3.8-17] (36) | 8.7 (19) | too few |

- **BR** has the lowest ratio with every control. Its baseline similarity is high: Brazilian theses share a
  common theory shelf.
- **FR** has only 55 sibling pairs, too few to report.
- **GB** rare works under the strictest control: 1.24 [0.83-1.69], which is not distinguishable from 1.

## Verdict

- **Best-controlled estimate.** English titles, with controls at least as close as the sibling by title
  embedding *and* by TF-IDF, from the same institution, within 5 years, in the same depth band:
  - siblings' bibliographies are about **1.5 times** as similar: 1.51 [1.36-1.68], or 1.49 [1.36-1.64] with
    supervisors weighted equally;
  - they are 1.5 times as likely to share a rare work: 1.53 [1.35-1.75];
  - on rare-work cosine the excess is weaker: 1.36 [1.15-1.65], and with supervisors weighted equally
    1.23 [0.99-1.53], whose interval touches 1.

  The citation-cluster route points to the same place: within-cluster siblings level off at 1.4-1.5 from K=200.
- **Plateau.** Not convincingly. Every topic control lowers the ratio, and on the title axis it is still falling
  at the 99th percentile. Only two signs of levelling:
  - within-cluster siblings level off at K≥200;
  - the top 1% of title-matched pairs both sit at about 1.7.

  A plateau around 1.4-1.7 is consistent with the data but not proven. A better topic measure (abstracts,
  subject headings) could push it lower.
- **What is shared.** Mostly secondary scholarship (books and articles, mostly post-1980). It is not primary
  sources, not the supervisor's or fellow students' work, and not a handful of outlier pairs.
- **Training lineage versus selection.** Most of the raw "four to five times" is topic and place: siblings
  write on closer subjects than random colleagues. That is a strong sign that supervisors take on, or steer
  students toward, close topics. What survives the tightest title control is a modest residual of about 1.5. It
  fits a reading list passed on through supervision, but it does **not** prove one, because:
  1. **Titles capture topic only partly.** Any residual topical closeness a title misses is still in the 1.5,
     and the falling dose-response says the control is unsaturated.
  2. **Selection on reading.** Students may choose supervisors whose bibliographies they already know. No
     before-and-after evidence is available: no pre-PhD reading, and no assignment of supervisors at random.
  3. **"Training" can include topic steering.** If supervisors assign topics, a topic control removes part of
     the training effect itself. So the residual is a lower bound on supervision's total influence, and an upper
     bound on reading transmitted beyond topic.
  4. **Citation advice from a shared committee or department** cannot be separated from the supervisor: only the
     named supervisor is recorded.

  **Plain verdict.** The data support "siblings read somewhat more alike than equally close peers at the same
  place and time" (about 1.5×). They do not separate training from topical recruitment. The no-cohort-effect
  result fits a stable supervisor profile, which both explanations predict.

## Limits

- Embeddings cover English titles only; BR and FR rest on TF-IDF of short titles.
- Design B drops pairs with no qualifying control (70% coverage on the strictest row). The very similar sibling
  pairs are the ones most likely to be lost.
- Supervisor records are uneven by country. Some "non-siblings" may be unrecorded siblings, which biases toward
  1; restricting controls to theses with a recorded supervisor raised the ratio slightly.
- Primary/secondary sides come from the 2026-10-23 release and cover about half of the shared entries.
  Corpus-level own-work removal works only through the crosswalks.
- Cosine on sparse, under-matched bibliographies: the match rate varies by period and country (see
  `../README.md`).

## Files and how to rerun

Each step runs alone, one at a time, under the lock:
`flock build/.heavy.lock bash -c 'ulimit -v 7000000; python3 …'`, with `OMP_NUM_THREADS=4`.

1. `prep.py _work/sup2.pkl`: graph tables and metadata, written to two pickles. Under a minute.
2. `embed.py _work/sup2.pkl _work`: MiniLM title embeddings, offline cache only.
3. `pairs.py _work/sup2.pkl _work`: the pair table (9.9M within-country pairs), dense only per country block.
4. `title_test.py _work .`: writes `title-test.json` (sections 1, 2, 3, 6, 7).
5. `cluster_sweep.py _work/sup2.pkl _work .`: writes `cluster-sweep.json`.
6. `rare_works.py _work/sup2.pkl _work .`: writes `rare-works.json`.
7. `summarize.py`: writes `tables.txt` (every table with intervals).

`_work/` (about 480 MB of caches) is git-ignored and can be rebuilt. `common.py` holds shared code.
