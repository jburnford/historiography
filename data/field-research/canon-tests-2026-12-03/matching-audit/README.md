# Wave-specific matching audit (2026-12-03)

Claim under test: "the canon's share of thesis citations thinned from 2000-04 to 2020-25". Threat: coverage drift.
The share of a bibliography that reaches the corpus, and of that the share that reaches the graph and a keyed
author, may differ by wave; if under-matched early bibliographies keep mostly famous books, early canon share is
inflated.

Sample: English-language theses (US, GB; CA outside Quebec: laval, montreal, uqam, sherbrooke, uqtr, uqac, uqar
excluded), dissertations.csv `in_analysis` True, year from dissertations.csv, graph thesis work with anchor
`diss-thesis:<id>` (one deposit id per key). 51 US 2000-04 theses (of 130) and 1+1+14 later have no graph thesis
key and are left out, so both routes run on the same 3,880 theses (364 / 1,488 / 2,028).
Counts and citation edges only. Scripts run in order: `crosswalk.py`, `a1_coverage.py`, `a2_canon.py` (100
split-resamples), `a3_capture.py`, `b_sample.py`, `sol/run_sol.sh`, `b_analyse.py`. Shared code: `common.py`,
`routes.py`.

## How corpus work ids relate to graph work keys (`crosswalk.py`, `crosswalk-report.json`)

Checked, not assumed: graph `work.anchors` carry corpus ids for only 116 compilation works (`corpus:W:...`). The
link is the set of crosswalk files the build reads (`data/identifiers/cited-works-*`, `cited-articles-*`,
`cited-own-works-*` give work_id -> key; the 2026-11-10/11/12 matchers give work_id -> LCCN / DOI / OpenAlex id /
journal-meta id / recent-books id / canonical of a translation). Each candidate id resolves to a graph work (the key
itself, or the work holding it as an anchor). A (thesis, corpus work) pair counts as verified when the graph has a
CITES edge from that thesis to one of the candidates.

- sample corpus citations: 1,031,677; with a candidate resolving to a graph work 519,803; verified 515,011 (99.1%)
- graph thesis CITES of the sample: 532,351, of which 513,328 (96.4%) are explained by a verified corpus work
- 228 corpus citations verify to two graph works; 6,445 candidate ids are no longer in the graph (merged/dropped)

So the graph holds about half of the corpus citations, and almost every graph thesis citation goes back to one
corpus work. `crosswalk-verified.parquet` holds the (thesis id, corpus work id, graph key) triples.

## A.1 Coverage by wave (`a1-coverage.csv`, `a1-unkeyed-breakdown.csv`)

Per citation edge (pooled within the cell); "keyed" = the cited graph work has an AUTHORED person (the route the
canon tests use); "linked only" = a LINKED_AUTHORED credit but no AUTHORED.

| window | country | theses | bib entries | corpus works | corpus/bib | graph works | graph/corpus | keyed | linked only | none |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2000-04 | CA | 137 | 316 | 201 | 0.64 | 75 | 0.37 | 79.7% | 0.7% | 19.6% |
| 2000-04 | GB | 148 | 270 | 149 | 0.55 | 45 | 0.30 | 70.7% | 0.9% | 28.4% |
| 2000-04 | US | 79 | 284 | 219 | 0.77 | 106 | 0.48 | 77.8% | 0.7% | 21.5% |
| 2010-14 | CA | 348 | 343 | 272 | 0.79 | 149 | 0.55 | 79.1% | 0.6% | 20.3% |
| 2010-14 | GB | 291 | 332 | 259 | 0.78 | 125 | 0.48 | 74.6% | 0.8% | 24.6% |
| 2010-14 | US | 849 | 303 | 246 | 0.81 | 139 | 0.56 | 81.0% | 0.8% | 18.2% |
| 2020-25 | CA | 356 | 342 | 277 | 0.81 | 148 | 0.53 | 76.8% | 0.5% | 22.7% |
| 2020-25 | GB | 767 | 421 | 322 | 0.76 | 148 | 0.46 | 73.4% | 0.5% | 26.2% |
| 2020-25 | US | 905 | 321 | 266 | 0.83 | 149 | 0.56 | 80.0% | 0.5% | 19.5% |
| 2000-04 | all | 364 | 290 | 184 | 0.63 | 69 | 0.38 | 76.7% | 0.8% | 22.5% |
| 2010-14 | all | 1,488 | 318 | 255 | 0.80 | 138 | 0.54 | 79.4% | 0.7% | 19.9% |
| 2020-25 | all | 2,028 | 362 | 289 | 0.80 | 148 | 0.51 | 77.0% | 0.5% | 22.6% |

The drift sits upstream: a 2000-04 thesis reaches the graph with 69 cited works against 148 later (corpus/bib 0.63
against 0.80; graph/corpus 0.38 against 0.51-0.54). Once a work is in the graph, the keyed-author share is flat
across waves within each country (CA 80/79/77%, GB 71/75/73%, US 78/81/80%).

The no-keyed-author citations (pooled; share of the unkeyed citations, and unkeyed rate within the class):

| | 2000-04 | 2020-25 |
| --- | --- | --- |
| books | 81% of unkeyed (rate 23%) | 67% (21%) |
| articles | 18% (26%) | 30% (29%) |
| cited by 1 thesis in the graph | 58% (55%) | 60% (51%) |
| cited by 2-5 | 28% (19%) | 29% (20%) |
| cited by 6+ | 14% (8%) | 11% (6.5%) |
| published before 1900 | 7% (32%) | 5% (29%) |
| published 2010+ | 0% | 31% (29%) |

The unkeyed tail is the rarely cited tail in both waves (unkeyed rate 51-55% for works one thesis cites, 6.5-8% for
works six or more cite). Its make-up differs only as the bibliographies do (more recent articles late).

## A.2 Canon on the keyed route and on a name route (`a2-canon-routes.csv`, `a2-thinning.csv`)

Name route, independent of the person keys: dissertation id -> `strict-citations.csv.gz` -> corpus work id ->
`authored.csv.gz` -> parsed name key, for every cited corpus work, held by the graph or not. Only keys shaped
`surname|given` count as people: bare keys (`a`, `in`, `vol`, `the`, `canada`, `anonymous`, ...) are parse residue or
corporate, and they are 14% of 2000-04 name-route rows against 7% later (itself a sign of weaker early parsing).

Design, the same for both routes (`a2_canon.py`): in each window the top 100 people (by theses citing) are picked on
130 random theses; the rest of the window is held out; other windows are measured whole; every measured set is
bootstrap-resampled within country and the measure is the mean of the three country means (country-equal weights).
By country: the list is picked on 39 theses of that country (half the smallest cell, US 2000-04 = 79). 100
split-resamples; intervals are the 2.5-97.5 percentiles over them. Measures: `share_people` (list people / distinct
people cited; the measure of the time-symmetric table in ../README.md), `share_works` (cited works with a list author
/ cited works with any person), `reach` (list people cited per thesis / 100), `canon_works` (cited works with a list
author per thesis), `d10_share` (10 people drawn per thesis, list picked at depth 10).

Share of people cited going to a list, pooled, country-equal (95% split-resample interval):

| route | list picked in | 2000-04 | 2010-14 | 2020-25 |
| --- | --- | --- | --- | --- |
| keyed | 2000-04 | **3.49%** (2.68-4.77, held out) | 2.61% | 2.19% |
| keyed | 2010-14 | 2.96% | **2.96%** (held out) | 2.87% |
| keyed | 2020-25 | 2.27% | 2.75% | **3.12%** (2.85-3.35, held out) |
| name | 2000-04 | **1.44%** (1.11-1.83, held out) | 1.34% | 1.06% |
| name | 2010-14 | 1.13% | **1.55%** (held out) | 1.42% |
| name | 2020-25 | 0.85% | 1.41% | **1.48%** (1.38-1.61, held out) |

(The name-route level is lower because its denominator holds every cited name, primary-source authors included.)

Thinning contrasts, mean of per-resample ratios (95% interval):

| contrast | keyed share_people | name share_people | keyed share_works | name share_works |
| --- | --- | --- | --- | --- |
| own list, held out: 2020-25 / 2000-04 | 0.91 (0.66-1.20) | 1.04 (0.82-1.32) | 0.95 (0.69-1.23) | 1.03 (0.81-1.30) |
| 2000-04 list: 2020-25 / own held out | 0.64 (0.46-0.83) | 0.75 (0.57-0.95) | 0.66 (0.49-0.84) | 0.74 (0.60-0.94) |
| 2020-25 list: 2000-04 / own held out | 0.73 (0.56-0.98) | 0.57 (0.48-0.72) | 0.70 (0.54-0.92) | 0.55 (0.46-0.70) |

By country, own list held out, share_people 2000-04 -> 2020-25:

| country | keyed | ratio (95%) | name | ratio (95%) |
| --- | --- | --- | --- | --- |
| CA | 6.60% -> 4.12% | 0.64 (0.43-0.86) | 3.14% -> 2.03% | 0.67 (0.42-0.92) |
| US | 3.57% -> 2.75% | 0.81 (0.49-1.22) | 1.80% -> 1.47% | 0.85 (0.56-1.31) |
| GB | 1.91% -> 2.12% | 1.61 (0.38-3.74) | 0.78% -> 0.87% | 1.20 (0.68-2.17) |

Absolute counts rise with depth: list works cited per thesis (own list, held out, pooled) keyed 2.5 -> 4.2, name
3.6 -> 5.1. Depth-10 shares are too noisy at this size to say anything (keyed 1.4% -> 1.1%, interval 0.5-1.9 for the
ratio; name about 0.2% with many zero-share resamples; per-resample ratios are infinite in some country cells).

Reading:
- With equal picks (130) and country-equal weights, neither route shows the pooled own-window share falling from
  2000-04 to 2020-25: keyed 0.91, name 1.04, both intervals wide and spanning 1. The earlier time-symmetric table
  (4.16% -> 3.29%, lists picked on 165 theses, pooled and not country-weighted) is not reproduced as a decline once
  pick size and country mix are equalised.
- What survives on both routes is turnover: a list loses a quarter to a third of its share in the other window in
  both directions. On the name route the loss is larger going back (0.57) than forward (0.75): the 2020-25 canon is
  further from 2000-04 reading than the 2000-04 canon is from 2020-25 reading, the reverse of the keyed asymmetry.
- Canada is the one country where the own-window share falls on both routes, by the same third (0.64 keyed, 0.67
  name). The name route does not shrink it.

## A.3 Does the keyed route capture canonical names equally in each wave? (`a3-capture.csv`, `a3-capture-people.csv`)

Top 100 keyed people of each window (all its sample theses). Each person's name keys come from the verified
crosswalk (votes of the corpus works behind the person's AUTHORED graph works; keys with 20%+ of votes, up to 3).

| list | measured in | thesis-person pairs on name route | captured by keyed route | median person | work citations captured |
| --- | --- | --- | --- | --- | --- |
| 2000-04 | 2000-04 | 1,328 | 82.5% | 87% | 64.0% |
| 2000-04 | 2020-25 | 5,194 | 83.7% | 88% | 72.4% |
| 2020-25 | 2000-04 | 643 | 78.9% | 81% | 62.8% |
| 2020-25 | 2020-25 | 8,912 | 89.4% | 91% | 76.7% |
| 2010-14 | 2010-14 | 6,846 | 89.6% | 92% | 78.6% |

Capture of canonical names is lower in 2000-04 theses, for any list: about 80-83% of thesis-person pairs against
84-89% later, and 63-66% of work citations against 72-78%. So the keyed route under-counts canonical people in early
theses a little more, not less. Coverage drift at this step deflates, not inflates, early keyed canon counts;
in share terms it partly cancels, since the denominator (people cited) is also under-captured early. Low-capture
cases are name keys that pool two people (`brown|robert c` with Cook for Robert Craig Brown; Marx with Engels) and
namesakes; the per-person file lists them.

## Part B: the unkeyed tail judged by Sol

Sample (`b_sample.py`, `b-sample.csv`): graph works cited by sample theses with no AUTHORED person, 150 from 2000-04
theses and 150 from 2020-25 theses, 50 per country, drawn per citation (a work cited by k theses of the cell is k
times as likely), seed 20261203. Sol (Codex CLI, `codex --search exec`, read-only, empty scratch folder, three at a
time) saw only `sol/PROMPT.md` plus the items: an opaque item id, the work title, its year, the catalogue kind and
the printed author string (name-shaped segments only; 22 items had none). Pilot of 20 checked by eye (types,
authors and DOIs/library URLs sensible; "prominent" leans generous, e.g. devotional and reference-work authors marked
yes), then 10 batches of 28. Prompts, items and JSON answers: `sol/`; per-item table `b-judged.csv`; summary
`b-summary.csv`. No shadow-library or upload-site URLs in the answers (checked). Codex logs stay outside the repo.

| share of the sampled unkeyed citations | 2000-04 (n=150) | 2020-25 (n=150) |
| --- | --- | --- |
| primary source or archival item | 26.0% | 14.7% |
| scholarly monograph | 24.0% | 24.7% |
| edited volume | 24.0% | 22.7% |
| journal article | 17.3% | 30.7% |
| literary / reference / government / thesis / chapter | 8.7% | 7.3% |
| secondary scholarship by an identifiable scholar | **68.7%** | **81.3%** |
| ... whose author Sol calls prominent (yes) | 46.0% | 54.0% |
| ... prominent unsure | 22.7% | 25.3% |
| first author's surname + first given name already on a person key (possible missed link) | 12.7% | 16.0% |
| ... and secondary scholarship by a prominent author | 6.0% | 10.7% |
| surname + initial only | 23.3% | 26.7% |
| no person key with that name | 64.0% | 56.7% |

(A name match is a possible missed link, not a verified one: namesakes are common, and person keys are not all
historians.) The secondary-scholarship gap (69% against 81%, about 2.5 standard errors) is the one clear
difference; the prominent share (46% against 54%) is within noise at n=150. Since the unkeyed share of graph
citations is the same in both waves (22.5% and 22.6%), the unkeyed tail of early theses is, if anything, less made of
known scholars' books than the late one. It does not hide early canon that the keyed route misses, and it holds
fewer possible missed links to existing keys.

## Verdict

The 2000-04 -> 2020-25 thinning is not supported once coverage and pick size are controlled; it is mostly an
artefact of comparison design, not of matching. On equal 130-thesis picks with country-equal weights, own-window
held-out canon share is flat on the keyed route (3.49% -> 3.12%, ratio 0.91, 0.66-1.20) and on the name route that
uses every cited corpus work and no person keys (1.44% -> 1.48%, ratio 1.04, 0.82-1.32). The coverage drift is
real and large upstream (69 graph-cited works per early thesis against 148), but the audited steps do not push the
early canon share up: keyed-author shares are flat by wave, the keyed route captures early canonical names a little
less well (82% vs 89% of thesis-person pairs), and the early unkeyed tail is less scholarly (more primary sources),
not a reservoir of missed famous books. What is real on both routes is turnover (a window's list loses a quarter to
two fifths of its share in the other window, both directions) and a Canadian decline (about a third, 0.64 keyed,
0.67 name). The one unaudited step, printed entry -> corpus work (0.63 against 0.80), could still bias early theses
toward well-known works; see Limits.

## Limits

- **Printed entry -> corpus work is not audited here.** The rising corpus/bib ratio (0.63 in 2000-04, 0.80 later)
  is the largest drift in the chain, and the parsed entries file is off limits for this audit. Auditing it needs a
  sample of printed bibliography entries per wave and country (say 30 theses x 20 entries each), each entry marked
  as parsed into a corpus work or not, with the reason (OCR/text layer, footnote-only citations, entry format,
  split/merged entries) and the kind and fame of the missed works, so that one can see whether early losses are
  random with respect to canon membership. It must run where the entries file may be read.
- The 2000-04 sample is small (364 theses; 79 US) and half Canadian before weighting; country cells at 39-thesis
  picks give wide intervals.
- Name keys are parse products: they pool namesakes and sometimes co-authors, and early parsing leaves more
  residue keys (14% against 7%), which lowers early name-route denominators' quality.
- Keyed route here = AUTHORED only (as in the canon tests); LINKED_AUTHORED adds under 1% of citations.
- d10 shares on these sample sizes are not informative.
