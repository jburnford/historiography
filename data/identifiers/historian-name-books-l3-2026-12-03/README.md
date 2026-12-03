# Historian-name books L3, refuted pairs, publisher screen (2026-12-03). Nothing in the key log

Three things the owner approved on 2026-12-03, on top of the 2026-12-02 layer
(`../historian-name-books-2026-12-02/`, L1 + L2) and the OpenAlex classification of queue Q1
(`../historian-books-openalex-2026-12-02/`):

- **A.** Load the books the OpenAlex run confirmed by the **stricter dated-C2 rule** (8,212) as class **L3**. The 377
  books only the looser main rule confirms are not loaded.
- **B.** Write the OpenAlex main-rule **refutations** (1,513) as a tracked exclusion table, and keep those (book, key)
  pairs out of this layer and out of any future queue of this probe.
- **C.** Hand-check the loaded L1 / L2 books from publishers mostly outside the humanities. Drop the `wrong` ones.

**Not built.** Table builder: `scripts/crossref_historian_books_table.py` (now writes all three classes, the refuted
table, and this folder's `report.json` / `excluded.csv.gz`). Loader unchanged in logic (`historian_books` in
`scripts/crossref_historian_books.py`; its counters are per class, so L3 gets `historian_name_books_nodes_added_L3`,
`..._AUTHORED_L3`, `..._EDITED_L3`). Key-log cache checked at the log's end before the run.

"Keys with historian evidence" means person keys whose role in `data/person-facts/person-roles.csv.gz` is historian.

## Final table `data/graph/crossref-historian-books.csv.gz`: 11,519 books, 6,935 distinct person keys

| year | L1 | L2 | L3 | total |
| --- | --- | --- | --- | --- |
| 2016 | 99 | 218 | 608 | 925 |
| 2017 | 139 | 287 | 1,477 | 1,903 |
| 2018 | 130 | 190 | 1,058 | 1,378 |
| 2019 | 135 | 200 | 652 | 987 |
| 2020 | 129 | 186 | 703 | 1,018 |
| 2021 | 117 | 175 | 684 | 976 |
| 2022 | 116 | 177 | 685 | 978 |
| 2023 | 137 | 161 | 676 | 974 |
| 2024 | 145 | 175 | 723 | 1,043 |
| 2025 | 167 | 234 | 723 | 1,124 |
| 2026 | 26 | 38 | 149 | 213 |
| **total** | **1,340** | **2,041** | **8,138** | **11,519** |

By role: L1 895 author / 445 editor; L2 1,461 / 580; L3 6,576 / 1,562. L3 credits 4,510 distinct keys; 808 L3
books carry alternate DOIs.

## A. L3: why 8,138 and not 8,212 (74 books, `excluded.csv.gz`)

| reason | books |
| --- | --- |
| DOI named by `author-works/authors.csv.gz` (a version of a keyed graph work) | 18 |
| DOI in `crossref-cited-works-2026-11-17/crosswalk.csv.gz` (edition / reprint of a graph work) | 17 |
| DOI in `cited-works/chapter-volumes.csv.gz` (volume of cited chapters) | 7 |
| DOI in `volume-editors.csv.gz` | 3 |
| DOI in `work-containers.csv.gz` | 2 |
| DOI in `cited-works/cites.csv.gz`, `crossref-cites-2026-11-17/cited-works.csv.gz`, `.../citing-works.csv.gz`, `crossref-recent-book-reviews.csv.gz` (1 each) | 4 |
| ISBN in `crossref-recent-books.csv.gz` (the same book under another DOI) | 2 |
| main title +-1 year = an L1 book of the same current key (one book in two Crossref clusters; the L1 node kept) | 5 |
| refuted pair: hand check (section C) | 16 |

No DOI or ISBN is a key-log anchor or on a work node of the 12-02 build (this layer's own L1 / L2 nodes left out of
that check). No graph title twin. No probe key was merged, split, withdrawn or retyped since the OpenAlex run; every L3
key is still historian-role. The thin-PhD-only rule of L2 is not applied to L3 (the approved 8,212 include 542 books
of keys resting on an old history PhD).

**The `fact` column for L3** is the OpenAlex evidence that confirmed the book, re-read from `classified.csv.gz`:
`orcid:<id> (OpenAlex author A… = key ORCID)`; `orcid on the key's works:<id>`; `shared works:N under OpenAlex author A…,
e.g. W…(year)` (only works of the 15 years before the book, or undated, as the dated rule counts them); `institution:` /
`institution, undated:` with the match and its years. Counts of written L3 rows by fact: shared works 5,871, ORCID
1,356, ORCID on the key's works 16, institution dated 1,403, undated 2,469 (a book can carry several).

**Metadata route.** `extract_spark.py` (spark, 8 threads, DuckDB 12 GB, read only on the probe's `work.duckdb` and
the Crossref authors Parquet, selected by representative DOI) wrote `spark-books.csv.gz` (8,212 books),
`spark-records.csv.gz` (9,330 records) and `spark-contributors.csv.gz` (22,254 printed authors / editors). All 8,212
DOIs were found. Spark folder: `/mnt/data/jic823/tools/crossref-extract/historian-books-l3-2026-12-03/`
(`l3-dois.txt`, the script, `extract.log`, `out/` incl. `_tmp/`), removable.

## B. Refuted pairs `data/graph/crossref-historian-books-refuted.csv.gz`: 1,545 rows

Columns: `doi, person, rule, evidence, probe_key, title, year, round`. The person is the current key (merges followed).

| rule | pairs |
| --- | --- |
| `openalex:R1-orcid-conflict` | 703 |
| `openalex:R2-orcid-on-key-works-differs` | 694 |
| `openalex:R3-dated-employment-elsewhere` | 116 |
| `hand-check` (section C) | 32 |

The 1,513 OpenAlex rows are the main-rule refutations (the hand check of the 12-02 round found 19/20 of them right;
the known error is Matthias N. Lorenz). None of them was in the layer. The builder drops any book whose DOI (any of its
DOIs) and current key form a refuted pair, and does not read this table as a graph table (`refuted` joins the
not-loaded names). `../historian-books-openalex-2026-12-02/run_full.py books` now leaves these pairs out of the queue.
No other graph change.

## C. Publisher screen `publisher-screen.csv`: 186 rows with verdict and one-line reason

Screen: publisher matching `math|springer|elsevier|ieee|wiley|medic|nomos|steuer|law|juris|physic|chem|engineer|american
mathematical|thieme|karger|sage` (case-insensitive). The question for each row: is the book's author the person
behind the key? Judged from the key's credited works, career facts, affiliations and life years in the 12-02 build
against the book. Topic alone did not refute. `wrong` needs positive evidence of a different person.

| screen | class | rows | right | wrong | unclear |
| --- | --- | --- | --- | --- | --- |
| publisher regex (all loaded L1 / L2) | L1 | 48 | 41 | 7 | 0 |
| publisher regex (all loaded L1 / L2) | L2 | 90 | 72 | 6 | 12 |
| L3 sample: 30 of the 701 L3 rows from these publishers (seed 2026120301) | L3 | 30 | 26 | 3 | 1 |
| other books of a key with a `wrong` verdict | L2 | 3 | 0 | 3 | 0 |
| other books of a key with a `wrong` verdict | L3 | 15 | 1 | 13 | 1 |

**Precision within the screen:** L1 41/48 = **85%**; L2 72/90 = **80%** right, 72/78 = **92%** of the decided rows;
L3 sample 26/30 = **87%** right, 26/29 = 90% of the decided (3 wrong of 29, Wilson 95% about 4-26%). These are the
worst-case publishers, not the layer's precision.

**The wrong rows are one defect class:** a key whose works pool a namesake (Michael Decker x4: Karlsruhe technology
assessment vs the Byzantinist; Zsolt Nagy: embryologist; Ulrike Freitag: environmental informatics; Michael Fröhlich:
sports science x12; Roger Nichols: mathematician and a music writer), or a common name where the book's author has a
plainly different career (Bonita Lawrence, Robert Messer, Mark Greenberg x3, Joseph Bongiorno, Jacques Simon x3,
Dana Frank, Karin Hess x2, Peter Ullrich's calculus book). For L1 the wrong rows came mostly from the rare-title-word
fact matching words on pooled namesake works; for L3 from OpenAlex author ids or institutions shared with the namesake.
All 32 `wrong` rows were removed from the table and written to the refuted table as `hand-check`. The 14 `unclear`
rows stay loaded and are flagged in the CSV.

**Web pages:** the Springer book pages answer an automated fetch with a redirect to a login / cookie service, so they
were treated as a refusing host and not used. No page was fetched for any verdict. Four rows rest partly on a
profile recalled rather than read (Karin Hess's Corwin book, Peter Ullrich's calculus book, and the two James F.
Epperson rows judged right); they say "recalled, not fetched" in the reason.

## What is unverified

- 671 of the 701 L3 rows from these publishers are not hand-checked; at the sample's rate about 70 of them (range
  roughly 25-180) could be namesakes. The rest of L3 (7,437 rows from humanities publishers) is checked only by the
  12-02 round's 20/20 draw.
- The 14 `unclear` rows (12 L2, 2 L3) remain loaded.
- Keys pooling namesakes (Decker p-6628, Nagy p-8274, Freitag p-25920, Fröhlich p-112172, Nichols p-61549) were not
  changed; their pooled works stay on them. They need a key-log split proposal, not made here.
- Nothing is built: loader counters and the overview route are untested on the real graph.

## Files

- `README.md`, `report.json` (all counters of the builder run), `excluded.csv.gz` (all classes, one row per book with
  the reason; replaces the 12-02 round's file for current runs).
- `publisher-screen.csv` (column `screen` says which part of the screen a row belongs to).
- `extract_spark.py`, `spark-books.csv.gz`, `spark-records.csv.gz`, `spark-contributors.csv.gz`.

    python3 scripts/crossref_historian_books_table.py
