# OpenAlex evidence for the historian-books queue (2026-12-02): full run, classify only

**What it is.** The historian-books probe (`../historian-books-probe-2026-12-02/`) left **31,960** recent Crossref books
(2016-2026) in its labelling queue Q1. In each, the printed author / editor name matches exactly one person key with
historian evidence, and no other key, but there is no supporting fact. This run asks OpenAlex about every one of them.
It uses the pilot's rules and code (`../historian-books-openalex-pilot-2026-12-02/pilot.py`: `name_match`,
`classify`, the dated-C2 variant). **Nothing was loaded.** The key log, `data/graph` and `build/graph` were only read.

Person keys were resolved against the current key log through the read-only snapshot `build/keylog-state.sqlite`.
Its seq is 6,205,278, checked equal to the log's last event. All 13,804 keys are still current (13,801 active, 3
provisional); none has been merged since the 11-27 build. Labels and ORCID anchors come from the key log. Credited
works and institutions come from the 11-27 build Parquet.

## Numbers first

**Coverage:** all 31,960 DOIs are in OpenAlex.

**Classes:**

| stratum | books | confirmed | refuted | no usable evidence |
| --- | --- | --- | --- | --- |
| unique name, no supporting fact | 4,685 | 1,073 (23%) | 161 | 3,451 |
| career / publisher fact only | 18,766 | 6,959 (37%) | 1,172 | 10,635 |
| key rests only on an old history PhD | 8,509 | 565 (7%) | 180 | 7,764 |
| **all, main rule** | **31,960** | **8,597** | **1,513** | **21,850** |
| all, dated-C2 variant | 31,960 | 8,212 | 1,514 | 22,234 |

Basis of the class, main rule:
- confirmed: shared works 6,490, key ORCID 1,383, institution 381 dated + 327 undated, ORCID on the key's works 16;
- refuted: ORCID conflict 703, ORCID on the key's works differs 694, dated employment elsewhere 116;
- no usable evidence: author id only 15,358, authorship without author id 3,978, no authorship under the name 2,446,
  suppressed ORCID conflict 68.

The pilot's 200 books classify identically here.

**Confirmed books by year:**

| year | main rule | main, without old-PhD keys | dated-C2 | dated-C2, without old-PhD keys |
| --- | --- | --- | --- | --- |
| 2016 | 652 | 620 | 619 | 588 |
| 2017 | 1,520 | 1,449 | 1,486 | 1,419 |
| 2018 | 1,090 | 1,045 | 1,062 | 1,018 |
| 2019 | 723 | 672 | 662 | 616 |
| 2020 | 740 | 672 | 709 | 642 |
| 2021 | 723 | 667 | 690 | 637 |
| 2022 | 722 | 668 | 692 | 641 |
| 2023 | 720 | 675 | 681 | 640 |
| 2024 | 769 | 700 | 733 | 665 |
| 2025 | 778 | 718 | 728 | 668 |
| 2026 | 160 | 146 | 150 | 136 |

Counts by class × stratum × year for both rules are in `report.json`.

## Precision (fresh hand check, seed 2026120205, no pilot books)

The draw: 20 books confirmed by both rules, 20 confirmed by the main rule but dropped by the dated variant (of 377
such books outside the pilot), and 20 refuted (of 1,506). Verdicts are in `handcheck.csv`. 3 verdicts rest on an open
web page (a publisher / De Gruyter catalogue, a Bern repository record plus a review, a bookseller listing). The other
57 rest on the key's credited works, life years and affiliations against the book's subject and author.

| group | y | n | u |
| --- | --- | --- | --- |
| confirmed by both rules | 20 | 0 | 0 |
| confirmed by main only (dropped by dated-C2) | 13 | 6 | 1 |
| refuted | 1 | 19 | 0 |

- **Dated-C2 variant:** **20/20** right. The 95% Wilson interval is about 84-100%; the pilot's 16/16 adds to this.
- **Main rule:** **98.6%**, with the two confirmed groups weighted by size (8,168 kept, 377 dropped). The dropped group
  is 68% right (13/19). All 6 errors there are pooled OpenAlex author ids holding an older namesake's works:
  - Frank H. Knight (economist) and an ornithological illustrator;
  - law professors taken for the historians Jens Petersen and Kenneth Veitch;
  - the trade-law Chantal Thomas;
  - the Germanist Barbara Potthast;
  - a neurologist Richard Walsh.
- **Refuted:** **95%** right (19/20). The one error is Matthias N. Lorenz (Bern), *Distant Kinship* (Metzler 2017).
  OpenAlex gives an ORCID that differs from the key's ORCID anchor.
- **Expected right-person books:** about 8,480 (main rule) or up to about 8,200 (dated variant). The gap between the
  rules is about 377 books, at 68% right.
- **Not history-only:** these are right-person counts. Several confirmed books are reissues or translations of dead
  authors (Foucault, Heidegger, Bachelard, Belloc). Others are a scholar's non-history books.

## Tracked issue: ORCID anchors that disagree with OpenAlex (Rembis class)

There are **48 keys, behind 99 pool books**, whose ORCID anchor differs from the ORCID on every OpenAlex profile that
holds the key's own credited works. They are listed in `orcid-anchor-conflicts.csv`. Nothing was changed.

These are candidates, not findings. Each conflict has one of three causes:
- a wrong anchor on the key;
- a person with two ORCIDs;
- an OpenAlex profile that pools the key's works under a namesake.

Each needs a check before any key-log change.

## Spend and run

- **Requests:** 56,398 (31,775 work-by-DOI and 16,347 author-profile singletons, which are free, and 8,276 key-works
  lists), plus 20,252 cache hits, including the pilot's cache.
- **Cost:** **$0.827**, from the response cost headers.
- **Time:** 4.64 h at 4 requests/second or fewer. No refusals or stops.
- **Daily cap:** about 8,276 paid requests over the run plus 96 from the pilot. The run crossed the 00:00 UTC daily
  reset (18:00 CST), so no single day came near the 9,000 stop. The `X-RateLimit-Credits-Used` header read 0 or 1
  throughout. A resumed run therefore also stops on its own count of paid requests, using the
  `OPENALEX_CREDITS_BEFORE` environment variable for paid requests already made that day.
- **Caching:** raw responses are cached under `build/openalex-books-2026-12-02/cache/` (git-ignored). Only 200 and 404
  responses are cached. The run is resumable from the cache and `results.jsonl`.
- **Key handling:** the key was sent as a header only, and `/rate-limit` was not called.

## What is unverified

- 57 of the 60 hand-check verdicts are judged from graph facts, not from a fetched page.
- 1 verdict is unclear: Talcott Parsons on Dillon's *Gifts and Nations*.
- The causes behind the 48 ORCID-anchor conflicts are not checked.
- History content is not judged. The probe found about a third of right-person books to be history-adjacent.
- Credited works and institutions are from the 11-27 build. Keys gained or lost since then are not seen here; the
  key-log check found no merges among these keys.

## Files

- `classified.csv.gz`: one row per book: DOI, title, year, type, publisher, printed name and role, build key / current
  key / status / label / role, stratum, class by both rules with the basis, and the evidence used. The evidence is the
  OpenAlex author id, the book author's and the key's ORCIDs, the ORCIDs on the key's works, shared work ids with their
  years, the matching institution with years, and the institutions on the book. Public metadata only.
- `report.json`: all counts, including class × stratum × year.
- `handcheck.csv`: the 60 fresh hand checks with verdicts and notes.
- `orcid-anchor-conflicts.csv`: the tracked issue above.
- `run_full.py`: run as `books`, `resolve`, `facts`, `fetch`, `classify`, `draw`, `handcheck` (see its docstring).
