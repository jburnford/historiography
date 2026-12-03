# Historian-name books (2026-12-02): recent Crossref books by printed name into the linked layer. Nothing in the key log

**Superseded counts (2026-12-03):** the builder now also writes class L3 and the refuted-pairs table, and writes
`report.json` / `excluded.csv.gz` to `../historian-name-books-l3-2026-12-03/`. 16 L1 / L2 books of this round were
removed there by hand check (L1 1,340, L2 2,041). The numbers below are this round's as loaded on 2026-12-02.

**Result:** 3,397 Crossref books of 2016-2026 that the graph lacked, in `data/graph/crossref-historian-books.csv.gz`
(one `doi:` node per book, one name credit each). They are the two classes the owner approved on 2026-12-02 from the
historian-books probe (`data/identifiers/historian-books-probe-2026-12-02`): **L1 1,347** (of 1,399) and **L2 2,050**
(of 2,065). Table builder: `scripts/crossref_historian_books_table.py`. Loader: `scripts/crossref_historian_books.py`
(test `tests/test_crossref_historian_books.py`), wired into `scripts/build_graph.py` after `recent_books`.
**Not built.** The numbers below come from this round's table, the key-log cache at the log's end (seq 6,205,278,
after the 111 events of 2026-12-02) and the 2026-11-27 build Parquet.

"Keys with historian evidence" below means person keys whose role in `data/person-facts/person-roles.csv.gz` is
historian. It never means all person keys.

## Classes

- **L1**: the printed full first given name and the whole family name match exactly one person key of any role, that
  key has historian evidence, **and** a strong fact holds: the key's ORCID on the record, one of the key's institutions
  in the printed affiliation, or a rare title word (at most 30 Crossref book titles of 2016+) shared with the key's
  pre-2016 titles. Probe precision 93% (28/30, 2 unclear).
- **L2**: the same unique full-name match, the name rare in Crossref (at most 10 works of 2016+ and at most 1 ORCID
  under it), no strong fact. The key is not thin with history-PhD as its only signal, and the book year is not outside
  the key's career window. Probe precision 96% (22/23).

Each book carries one credit: the probe's best printed name. A second printed name on the same book is not credited.

## Numbers

| year | L1 | L2 | total |
| --- | --- | --- | --- |
| 2016 | 99 | 218 | 317 |
| 2017 | 140 | 289 | 429 |
| 2018 | 131 | 192 | 323 |
| 2019 | 135 | 201 | 336 |
| 2020 | 129 | 189 | 318 |
| 2021 | 119 | 175 | 294 |
| 2022 | 117 | 177 | 294 |
| 2023 | 138 | 161 | 299 |
| 2024 | 146 | 176 | 322 |
| 2025 | 167 | 234 | 401 |
| 2026 | 26 | 38 | 64 |
| **total** | **1,347** | **2,050** | **3,397** |

By role: L1 896 author / 451 editor; L2 1,470 author / 580 editor. 2,786 distinct person keys are credited. 302 books
carry alternate DOIs (anchors of the node).

L1 facts (the `fact` column): rare shared title words only 1,031; affiliation only 210; ORCID only 87; affiliation +
title words 9; affiliation + ORCID 8; ORCID + title words 2. The ORCID and the institution are re-derived here from the
printed record and the key (current ORCID anchors in the key log; institutions from the 11-27 build).

## Why 3,397 and not 3,464 (`excluded.csv.gz`, one row per book with the reason)

**67 books excluded** (L1 52, L2 15). Every one is named by another tracked `data/graph` table, although none is a node
of the 11-27 build under that DOI:

| table | books | what the table says |
| --- | --- | --- |
| `crossref-cited-works-2026-11-17/crosswalk.csv.gz` | 45 | the DOI is a later edition or reprint of a graph work (e.g. Weber, *Grundriß*, Mohr 2025; Pollard, *Thomas Cranmer*, Routledge 2019) |
| `author-works/authors.csv.gz` (+ `works.csv.gz`) | 9 | the DOI is a version of a keyed graph work (`twin_of` w-…, graph-main-title:version), skipped by the author-works loader |
| `cited-works/chapter-volumes.csv.gz` | 9 | the volume of cited chapters |
| `volume-editors.csv.gz` | 3 | a volume whose editors that layer links |
| `work-containers.csv.gz` | 1 | the container volume of a keyed work |

Nothing else dropped: no probe key was merged, split, withdrawn or retyped (all 2,786 + the excluded books' keys are
live person keys in the current key log, and none of the 111 events of 2026-12-02 touches them). Every key is still
historian-role, no L2 key is now thin-PhD-only, no DOI or ISBN is a key-log anchor or on a work node of the 11-27 build,
and none is in `crossref-recent-books.csv.gz` (DOI, alternates or ISBN; the probe had already left that layer out).
The title-twin rule (main title ±1 year from 2014 on, or the full title of 5+ words in any year, against graph book /
other nodes) found none either.

**Graph tables that do not put a book in the graph are not read** for the exclusion: held, excluded, sample, audit,
report, wrong-credit and candidate tables. A first run read them and wrongly dropped 50 more books (37 in
`crossref-cites-2026-11-17/edges-excluded/`, 13 in `crossref-cited-works-2026-11-17/held.csv.gz`).

**Recent-books titles are not twins.** A first run also dropped 3 L2 books whose main title equalled a
crossref-recent-books book within a year (two volumes of the *Akten des Kaiserlichen Reichshofrats*, a second *Making
Do*). Both layers come from the same Crossref clustering, which already joined records of one title and one family
name, so a same-title book there is by other people. The probe made the same call. Those nodes are left out of the
graph title check, like this layer's own nodes.

## Reruns

The builder leaves this layer's own `doi:` nodes out of every graph check (DOI, ISBN, title), and does not read its
own output table, so a rerun after a build does not drop its own books as twins (the bug that hit the recent-books
table). A rerun on the same inputs gives the same table (checked). After a build, other layers that are regenerated
from the build could name these DOIs; such a book would then drop, with the table named in `excluded.csv.gz`.

## Loader

`historian_books(state, types, works, wi, unkeyed, resolve, report)` in `scripts/crossref_historian_books.py`:

1. a book whose DOI or alternate already resolves to a work node is not added and gets no credit
   (`historian_name_books_book_on_existing_node`); otherwise an unkeyed `doi:` node, kind book, with title + subtitle,
   year, ISBNs, alternates as anchors, editors_printed for edited books (`historian_name_books_nodes_added`, and by class);
2. one credit per added node: AUTHORED (author) or EDITED (editor), resolution linked, state linked, source
   `historian-name-books:L1|L2`, basis = the fact. The person key is looked up again in the key log, merges followed
   (`historian_name_books_person_followed_to_successor`); a key that no longer resolves to one person key gives no credit
   (`historian_name_books_person_not_one_key`). Counters `historian_name_books_AUTHORED_L1` etc.

The KG overview (`data/field-research/kg-overview-2026-11-06/build_overview.py`) counts the nodes as unkeyed route
`historian_name_books` and the credits under "printed names matched to one key".

What this layer does not do: it mints no person key, writes nothing in the key log, and adds no credit to the books
already in the recent-books layer (the probe counted 647 such possible credits; not approved here). About a third of
the probe's checked books in these classes were history-adjacent rather than history (literary, art, music, religious,
legal history). This route brings a person's whole recent output.

## Method and files

1. `extract_spark.py` (spark, 8 threads, DuckDB 12 GB, read only on the probe's `work.duckdb` and the Crossref authors
   Parquet) writes, for the 3,464 approved clusters: `spark-books.csv.gz` (representative DOI, year, all DOIs, ISBNs),
   `spark-records.csv.gz` (title, subtitle, publisher, type of each record), `spark-contributors.csv.gz` (each printed
   author / editor with ORCID and affiliation as printed). Metadata only. Spark folder:
   `/mnt/data/jic823/tools/crossref-extract/historian-books-load-2026-12-02/` (`clusters.txt`, the script, `out/`).
2. `selected.csv.gz`: the probe's per-book rows of the two classes (from `analyse.py`'s book table, which was kept
   in a scratch folder, not in git): cluster, DOI, year, class, probe key, printed name, role, evidence.
3. `scripts/crossref_historian_books_table.py` (local, about 400 MB, 1 minute) applies the checks above and writes the
   table, `excluded.csv.gz` and `report.json`.

    python3 scripts/crossref_historian_books_table.py
