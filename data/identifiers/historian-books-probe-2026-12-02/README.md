# Historian-books probe (2026-12-02): recent Crossref books BY the graph's historians. Counting only

**Question.** The graph's book side collapses after 2016 (its LC catalogue copy ends then). Can the graph find
2016-2026 books in the full Crossref copy by matching printed authors / editors to person keys whose role is historian?

**Nothing was written** to `data/graph`, the key log or the build. Numbers come from the 2026-11-27 build
(`build/graph/*.parquet`, which already holds last week's 11,337 `crossref-recent-books` nodes), `data/person-facts/`
(roles, life years) and the full Crossref copy on spark. "Historian" below always means a person key whose role in
`person-roles.csv.gz` is historian (117,663 keys), never all person keys.

## Numbers first

**Candidate books:** 832,161 Crossref book / monograph / edited-book nodes of 2016-2026 not in the graph (last week's
clustering, DOI / ISBN / title + family-name and pre-2016 drops), minus 24,560 twins of graph book / other nodes (main
title ±1 year, or full title of 5+ words, any year; last week's layer is not counted as a twin of itself) = **807,601**.
The earlier-edition rule of last week (cited / reviewed 2+ years before) was not re-run over all of them.

**Books with a printed author / editor whose name matches a historian-role key: 76,265** (after the strict name rule,
below). Each book is counted once, in its best class: a full-name match before an initial match, then a before b
before c.

| name match | (a) one historian key, no other person key of any role with that name | (b) one historian key, other-role namesakes | (c) several historian keys | total |
| --- | --- | --- | --- | --- |
| full first given name | **37,741** | 5,895 | 12,334 | 55,970 |
| initials only (weaker class) | 3,244 | 3,236 | 13,815 | 20,295 |

The first run used the loose rule: last word of the printed family name + first given name. It found 70,072 full /
38,774 initial books. The first hand-check draw showed that the loose rule matches compound surnames wrongly
("Walter Leal Filho" taken for "Fraga Filho, Walter"; "Carlos Mario Toro González" for "Carlos Gustavo Hinestroza
González"). The rule used for every number here: the **whole printed family name** equals the key's family name
(particles aside; for a "Given Family" label the printed family must end the label), the first given name agrees in
full (initial class: by initial), and a second given name or initial, when both sides print one, agrees by its initial
("Nicole C. Barnes" ≠ "Nicole Elizabeth Barnes"). Nicknames are never matched. A further 67,627 full / 16,484 initial
books (loose rule) match only person keys of another role.

**By key confidence (full name):** a: strong 16,305 / supported 6,214 / thin 15,222; b: 1,917 / 1,084 / 2,894;
c: 6,399 / 2,359 / 3,576.

**By year (full name; books not in last week's layer are in the option table further down):**

| year | a | b | c | initial a / b / c |
| --- | --- | --- | --- | --- |
| 2016 | 3,109 | 571 | 1,136 | 230 / 137 / 1,071 |
| 2017 | 4,903 | 778 | 1,612 | 246 / 202 / 1,531 |
| 2018 | 4,179 | 675 | 1,798 | 230 / 326 / 1,566 |
| 2019 | 3,376 | 519 | 1,111 | 236 / 217 / 1,108 |
| 2020 | 3,546 | 589 | 1,159 | 325 / 329 / 1,201 |
| 2021 | 3,454 | 507 | 1,062 | 366 / 384 / 1,365 |
| 2022 | 3,471 | 539 | 1,076 | 418 / 504 / 1,421 |
| 2023 | 3,609 | 542 | 1,095 | 379 / 361 / 1,469 |
| 2024 | 3,734 | 553 | 1,097 | 400 / 356 / 1,452 |
| 2025 | 3,679 | 532 | 983 | 333 / 350 / 1,361 |
| 2026 | 681 | 90 | 205 | 81 / 70 / 270 |

### 2. How common the name is outside the graph (proxy)

The proxy is Crossref works of 2016 on, of any type, printed under the exact name (first given name + last word of
the family name), and the distinct ORCIDs on them.

| 2016+ works under the name | full a | full b | full c |
| --- | --- | --- | --- |
| 1 | 284 | 1 | 11 |
| 2-5 | 1,398 | 24 | 54 |
| 6-20 | 5,855 | 147 | 268 |
| 21-100 | 14,744 | 920 | 1,073 |
| >100 | 15,460 | 4,803 | 10,928 |

| distinct ORCIDs under the name | full a | full b | full c |
| --- | --- | --- | --- |
| 0 | 12,135 | 336 | 552 |
| 1 | 9,089 | 537 | 595 |
| 2-5 | 7,353 | 1,359 | 1,450 |
| >5 | 9,164 | 3,663 | 9,737 |

**Rare names** (≤ 10 works and ≤ 1 ORCID): **3,528** class-(a) books, 72 in (b), 142 in (c). A name that is unique in
the graph is usually not unique in Crossref: 80% of class-(a) books carry a name with more than 20 Crossref works
since 2016.

### 3. Supporting evidence (class a, full name; each book counted on its best pair)

| fact | books |
| --- | --- |
| ORCID on the record = the key's ORCID | 143 |
| affiliation on the record contains one of the key's institutions | 292 |
| a rare title word (≤ 30 Crossref book titles of 2016+) shared with the key's pre-2016 titles | 1,310 |
| **any of these three ("strong fact")** | **1,709** |
| publisher among the top 50 Crossref publishers of keyed graph books of 2005-2016 | 15,638 |
| year inside the career (≥ PhD year − 5, ≤ death, ≥ birth + 22) | 27,784 |
| career unknown (no PhD, birth or death year) | 8,441 |
| *against:* year outside the career | 1,516 |
| *against:* an ORCID on the record that is not the key's | 1,216 |

The career and publisher facts are weak. In the hand check, "career only / publisher only" books did worse than books
with no fact at all (27% and 58% right). The career window is easily met by old dissertation keys with common names.
Few keyed graph books carry a Crossref DOI (Routledge 898, OUP 549, CUP 219), so the publisher list rests on few books.

### 4. Overlap with last week's round

- Of last week's **11,337** written books, **3,250** have a historian-name match: full a 2,317, b 186, c 464;
  initials 283. These are already nodes. A linked author credit could be added to them under the same rules: 310 by
  L1 and 337 by L2 (below).
- Of the **3,772** tracked "printed name = exactly one person key label" books, **1,960** have a historian-role match
  here: full a 1,697, b 79, c 97, initials 87. The remainder match keys of other roles, or fail the strict rule.
  README of 2026-11-26 said 3,759; recomputed on the 11-27 build labels it is 3,772.
- So **73,015** of the 76,265 matched books are not in last week's layer.

### 5. Hand check (`sample-checked.csv`, `sample-checked-o2.csv`; seeds 20261202, 202612021)

The checks were judged from title, subtitle, publisher, year and the key's label, signals, life years and earlier
titles. No web lookups. **person**: y = plausibly the graph's person, u = unclear, n = someone else. **history**:
y / a (adjacent: literary, art, music, religious, legal history, history education, classics, archaeology) / n.

| draw | n | person y / u / n | precision (y) | history y / a / n |
| --- | --- | --- | --- | --- |
| class (a) with a strong fact | 30 | 28 / 2 / 0 | **93%** | 19 / 10 / 1 |
| class (a), career or publisher only | 30 | 8 / 1 / 21 | **27%** | 8 / 5 / 17 |
| class (a), no fact | 40 | 23 / 10 / 7 | **58%** | 6 / 19 / 15 |
| class (b) | 40 | 3 / 3 / 34 | **8%** | 1 / 6 / 33 |
| class (a), rare name, no strong fact (extra draw) | 30 | 23 / 2 / 5 | 77% | 16 / 7 / 7 |
| … of which kept by the L2 rule | 23 | 22 / 0 / 1 | **96%** | 15 / 7 / 1 |

What the errors look like:
- **Thin keys known only by a history PhD.** A dissertation of 1936-1980 with a common name gets matched to
  2016-2025 books in nursing, transport and IT ("Daniel J. Cook", "Jennifer S. Read", "Neil Baxter", PhD 1936). These
  keys are the main source of wrong matches in the career-only stratum, and 4 of the 5 wrong rare-name matches.
- **Well-known names held by others.** "Gyan Prakash" (*Responsible AI*), "Peter Cole" (Gestalt therapy), "William
  Blair" (banking law), "Peter Ellis" (nursing). Each has more than 100 works under the name.
- **Dead authors.** Books after the key's death are mostly reissues or posthumous editions by the right person
  (Momigliano, Kellenbenz, Louis B. Wright, Roy Douglas). Where the name is common they are namesakes (Louise Brown
  1878-1955, *Introduction to speech pathology*, 2025).
- **Class (b)** is almost all namesakes. Sociologist Samuel Cohn, sociologist Jeffrey Alexander and Zheng Wang
  (*COVID-19 and U.S.-China Relations*) are all taken for the historians.
- **History content.** Even when the person is right, about a third of the books are adjacent rather than history
  (music, literature, theology, law). This route brings a historian's whole output, not only historical scholarship.

### 6. Recommendation, and books per year

| option | rule | books (new) | precision (person) |
| --- | --- | --- | --- |
| **L1: load now** | full class (a) + a strong fact (key's ORCID, institution in the affiliation, or rare shared title word) | **1,399** | 93% (28/30, 2 unclear) |
| **L2: load now** | full class (a) + rare name (≤ 10 works, ≤ 1 ORCID), no strong fact; key not "thin, history-PhD only"; year not after death | **2,065** | 96% (22/23) |
| Q1: labelling queue | all other full class-(a) books | 31,960 (8,509 of them on thin history-PhD-only keys) | 27-58% by stratum |
| hold | full (b) | 5,709 | 8% |
| hold | full (c) | 11,870 | not sampled (several historian keys share the name) |
| hold | initials (a/b/c) | 20,012 | not sampled |

Books per year (new books only, not in last week's layer), next to the graph's keyed books:

| year | keyed graph books now | L1 | L2 | **L1+L2** | Q1 (queue) | b + c + initials (hold) |
| --- | --- | --- | --- | --- | --- | --- |
| 2010 (baseline) | 13,857 | | | | | |
| 2015 | 8,481 | | | | | |
| 2016 | 3,490 | 108 | 219 | **327** | 2,625 | 3,066 |
| 2017 | 2,469 | 152 | 291 | **443** | 4,268 | 4,289 |
| 2018 | 2,016 | 135 | 194 | **329** | 3,641 | 4,486 |
| 2019 | 1,554 | 139 | 203 | **342** | 2,774 | 3,085 |
| 2020 | 1,549 | 136 | 190 | **326** | 2,952 | 3,505 |
| 2021 | 1,303 | 123 | 176 | **299** | 2,845 | 3,585 |
| 2022 | 1,248 | 118 | 180 | **298** | 2,863 | 3,829 |
| 2023 | 1,204 | 139 | 162 | **301** | 3,022 | 3,731 |
| 2024 | 1,138 | 151 | 176 | **327** | 3,173 | 3,773 |
| 2025 | 831 | 172 | 236 | **408** | 3,182 | 3,526 |
| 2026 | 565 | 26 | 38 | **64** | 615 | 716 |

"Keyed graph books now" counts book nodes not marked unkeyed in the 11-27 build, per year. It includes the few keyed
books of last week's layer.

- **L1 + L2: 3,464 books, about 300-400 a year.** Load them as linked-layer books (same loader pattern as
  `crossref_recent_books`) with a linked author / editor credit to the key. They add 9-22% to the keyed books of
  2016-2020 and 23-49% to those of 2021-2025, but they do not close the gap to the ~13,000 a year before 2013. About
  a third of them are history-adjacent, not history (see the history column in the check).
  Applying the same two rules to last week's books gives 647 more credits (310 + 337) on existing nodes.
- **Q1 (31,960) goes to the Qwen/Sol labelling queue**, as name-only positions (`data/graph/scored-links/QWEN-LABEL-STATE.md`).
  Its precision before labelling is 27-58%. If every book were judged, the yield would be about 9,000-18,000 right
  books, about 900-1,800 a year, which would bring 2016-2025 close to the pre-2013 level. The 8,509 Q1 books whose
  key is thin and known only by a history PhD should go last: they are mostly namesakes.
- **b, c and initials: do not link on names.** Class (b) is 8% right. Classes (c) and initials were not sampled. They
  need an outside identifier (ORCID or affiliation) before any credit.

**OpenAlex lookups for class-(a) books without a strong fact.** Counts of distinct representative DOIs. These
lookups would fetch the OpenAlex author profile (institution, ORCID) for the printed author.

| class | distinct DOIs |
| --- | --- |
| L2 (would raise the 96% further and catch the dead-author reissues) | 2,065 |
| Q1, all | 31,960 |
| Q1, keys not thin-PhD-only | 23,451 |
| Q1, thin history-PhD-only keys | 8,509 |
| full b / c / initials (for completeness) | 5,680 / 11,731 / 19,927 |

The class-(a) total without a strong fact is 34,025. No lookup was made in this probe. OpenAlex coverage of
monographs, especially from smaller European and Latin American presses, is unknown and should be piloted on ~200
DOIs first.

## Method

1. `export_local.py` (local, the 11-27 build Parquet, DuckDB 3 GB / 2 threads, explorer.duckdb and the heavy lock not
   used) writes the following, all metadata:
   - `persons`: key, label, role, confidence, ORCIDs, life years, first thesis year, name keys.
   - `affils`: key → institution label.
   - `ptitles`: pre-2016 AUTHORED / EDITED titles of historian keys.
   - `gtitles`: graph book / other titles, without last week's layer.
   - `curdois`: DOIs on current work nodes, without the layer. It removed 0 books beyond the 11-26 DOI drop.
2. `probe_spark.py` (spark, 12 threads, 40 GB, temp ≤ 20 GB) takes last week's `books.parquet` / `records.parquet`.
   It runs the twin check, collects every author / editor of every record of each book (`authors` of the Crossref
   copy), and matches names to keys on the loose rule. It counts the commonness proxy over all 515M Crossref author
   rows, and computes evidence for the historian-role pairs → `pairs.csv.gz`.
3. `analyse.py` (local, light) does three things:
   - applies the strict name rule and recounts namesakes over all person keys under it;
   - picks each book's best class;
   - writes `report.json` and the draws.

   `write_checks.py` holds the verdicts.

## Files

- `README.md`, `report.json` (all counts).
- `sample-checked.csv`: 140 books (30 a+strong, 30 a+career/publisher only, 40 a with no fact, 40 b) with verdicts.
- `sample-checked-o2.csv`: 30 rare-name class-(a) books with verdicts. Drawn inline (not in a script): `random.Random(202612021).sample` of the
  class-(a) rare-name books without a strong fact and outside last week's layer, from the book table `analyse.py`
  writes (`books-by-class.csv.gz`, scratchpad, not committed).
- Scripts: `export_local.py`, `probe_spark.py`, `analyse.py`, `write_checks.py`.

Run:

```
python3 export_local.py IN
python -I probe_spark.py .../recent-books-2026-11-26/out IN OUT
python3 analyse.py OUT/pairs.csv.gz tracked.txt IN names.csv.gz
python3 write_checks.py DRAWS
```

`tracked.txt` is the 3,772 tracked DOIs, recomputed with `crossref_recent_books_table.person_name` on the 11-27 build
labels. `names.csv.gz` is `con1` exported from `work.duckdb`.

**Spark intermediates the owner may remove** (all under
`/mnt/data/jic823/tools/crossref-extract/historian-books-probe-2026-12-02/`):

- `out/work.duckdb` (about 5.4 GB)
- `out/_tmp/`
- `out/pairs.csv.gz`
- `out/names.csv.gz`
- `out/probe-run1.log`
- `in/` (all, about 280 MB: copies of last week's `in/` Parquet plus this probe's exports)
