# OpenAlex pilot for the historian-books queue (2026-12-02): measuring only

**Question.** The historian-books probe (`../historian-books-probe-2026-12-02/`) left **31,960** recent (2016-2026)
Crossref books in its labelling queue Q1. In each, the printed author / editor name matches exactly one person key with
historian evidence, and no other key of any role. None has a supporting fact. The probe's hand checks put them at
27-58% right-person. Can OpenAlex supply the missing evidence?

**Nothing was written** to the key log, `data/graph` or `build/graph`. The graph was read only: the 11-27 build
Parquet in `build/graph/` and `data/person-facts/life-years.csv.gz`. The probe's own book table was read only. That is
`books-by-class.csv.gz`, which its `analyse.py` writes to the session scratchpad. No spark run was needed. OpenAlex
responses are cached under `build/openalex-books-pilot-2026-12-02/cache/` (git-ignored).

## Numbers first

**Sample.** 200 Q1 books, seed 2026120203, stratified:

| stratum | Q1 books | drawn |
| --- | --- | --- |
| unique name, no supporting fact | 4,685 | 120 |
| career / publisher fact only | 18,766 | 50 |
| key rests only on an old history PhD ("thin, history-phd") | 8,509 | 30 |

**(a) Coverage: 200 / 200 DOIs are in OpenAlex.** They are Crossref DOIs, and OpenAlex ingests Crossref.

**(b) Evidence for the printed author (of 200):**
- **195** have an authorship under the printed name, and **165** of those carry an OpenAlex author id. Editors are
  often listed as authorships, but 30 authorships have no author id.
- **8** have an ORCID deposited on the book itself.
- **88** have an ORCID on the OpenAlex author profile. This ORCID belongs to the profile and travels with a pooled id.
- **24** name an institution on the book's authorship.
- **130** have an author profile with dated affiliations. The median profile holds 60 works.

The graph side is the limit. Of the 194 sampled keys:
- 19 have an ORCID anchor;
- 96 have credited works with a DOI or OpenAlex id;
- 95 have any institution fact.

**(c) Classes (main rule, below):**

| stratum | confirmed | refuted | no usable evidence | not in OpenAlex |
| --- | --- | --- | --- | --- |
| unique name, no fact (120) | 25 (21%) | 3 | 92 | 0 |
| career / publisher only (50) | 24 (48%) | 4 | 22 | 0 |
| old history PhD only (30) | 3 (10%) | 0 | 27 | 0 |
| **all (200)** | **52** | **7** | **141** | **0** |

Basis of the class:
- confirmed: shared works (C2) 43, key ORCID (C1) 5, institution (C3) 4;
- refuted: ORCID conflict (R1) 4, ORCID on the key's works differs (R2) 2, dated employment elsewhere (R3) 1;
- no usable evidence: author id only 105, no author id 30, no authorship under the name 5, suppressed ORCID conflict 1.

With the **dated-C2 variant** (a shared work counts only if published within 15 years before the book) the result is
44 confirmed, 7 refuted and 149 no usable evidence.

## The rule (in order)

1. **C1 confirmed:** the book author's ORCID (authorship or profile) is one of the key's ORCID anchors.
2. **C1b confirmed:** the ORCID deposited on the book equals an ORCID deposited on one of the key's own credited works.
   It fired 0 times here.
3. **R1 refuted:** the book author has an ORCID, the key has ORCID anchors, and none is equal. R1 is *not* counted when
   the key's own credited works sit under the book author's ORCID'd OpenAlex profile. Then it is the key's ORCID anchor
   that disagrees with OpenAlex, not the name match. This was added after the hand check, from the Rembis case below.
4. **R2 refuted:** the key has no ORCID; the OpenAlex profiles that hold the key's own credited works carry an ORCID, and
   the book author's profile carries a different one.
5. **C2 confirmed:** at least one of the key's credited works (other than the book) sits under the book author's
   OpenAlex author id. That work is fetched in one list request per key, by OpenAlex id or DOI.
6. **C3 confirmed:** an institution on the book's authorship, or a profile affiliation within 3 years of the book,
   matches a key institution by ROR or normalised name. The key's institution comes from an affiliation edge or from a
   thesis via `awarded_by`. If that institution is dated, it must lie within 5 years of the book. Undated matches count
   and are flagged.
7. **R3 refuted:** the key has a dated employment that covers the book year, the book names an institution, and no
   institution on the authorship or the profile matches any key institution.
8. Otherwise: **no usable evidence**. An author id alone never counts, because OpenAlex pools namesakes.

## Hand check (40 books, seed 2026120204)

The draw was 20 confirmed, all 8 refuted under the rule as first run, and 12 'no usable evidence'. Only 8 books were
refuted, so 20 refuted could not be drawn. 7 books were checked on an open publisher, catalogue or institutional page:
routledge.com, link.springer.com, econbiz.de, cambridge.org, researchconnect.buffalo.edu and uvu.edu. The other 33 were
judged from the key's credited works and affiliations in the graph against the book's subject. These are mostly
unmistakable cases, such as a vegetable-grafting book against a Delhi Sultanate historian. Verdicts and notes are in
`sample.csv` (`check_person`, `check_note`) and in `pilot.py` (`HAND`).

| class (final rule) | y | n | u | precision |
| --- | --- | --- | --- | --- |
| confirmed (main rule) | 18 | 2 | 0 | **90%** (95% CI about 70-97%) |
| confirmed (dated-C2 variant) | 16 | 0 | 0 | 16/16 (in-sample) |
| refuted | 0 | 7 | 0 | **7/7 right to refute** |
| no usable evidence | 7 | 4 | 2 | about 55% right: the queue's base rate, unchanged |

What went wrong:
- **Both false confirmations are pooled OpenAlex author ids, not graph errors.**
  - Otto von Busch (b. 1975, design activism, The New School) holds 18 works by the historian Otto Büsch (1928-1994).
    The graph credits those works to Büsch correctly. The probe's name rule also let "von Busch" pass as "Büsch".
  - Andreas Suter (TU Graz, business organisation) holds the Swiss social historian's 1996-97 articles.
  - In both cases every shared work is 20+ years older than the book. The dated-C2 variant drops both. It also drops 6
    right confirmations: dead-author reissues (Weber, Strayer) and keys whose only credited works are old.
- **The first refutation error was a key-side ORCID.** Michael Rembis (Buffalo) wrote *Disability: A Reference
  Handbook* (ABC-CLIO, 2019). His key carries ORCID 0000-0003-0802-443X. OpenAlex uses 0000-0002-9915-5613 for him,
  both on this book and on the works the graph credits to him. Under the final rule the book is "no usable evidence",
  flagged "check the anchor". Rule 3's exception and the dated variant were both shaped on this hand-checked sample, so
  the in-sample precisions above are optimistic.

## Full-run estimate (Q1)

Request rates are from the pilot:
- 1 work-by-DOI singleton per book;
- an author-profile singleton for 82% of books;
- 1 list request per key with credited works, about 0.49 per key.

Singletons cost 0 and lists cost 1 credit ($0.0001). The daily allowance is 10,000 credits ($1).

| run | books | distinct keys | singleton requests | list requests (credits) | cost | wall time at 4 req/s |
| --- | --- | --- | --- | --- | --- | --- |
| all Q1 | 31,960 | 13,804 | ~58,200 | ~6,830 | **~$0.68** | ~4.5 h |
| Q1 without old-PhD-only keys | 23,451 | 10,095 | ~42,700 | ~5,000 | **~$0.50** | ~3.3 h |

**Pilot spend:** 460 requests (200 work-by-DOI, 164 author profile, 96 key-works lists), 96 credits, **$0.0096**, as
both the response headers and `/rate-limit` reported. The account showed a $1 daily allowance and $0 prepaid remaining.

**Expected confirmed books.** These are stratum rates weighted by stratum size. Sampling error is large: the career /
publisher stratum has n = 50, so its 48% is roughly ±14 points.

| year | main rule, all Q1 | main rule, without old-PhD keys | dated-C2, all Q1 | dated-C2, without old-PhD keys |
| --- | --- | --- | --- | --- |
| 2016 | 945 | 884 | 798 | 737 |
| 2017 | 1,623 | 1,539 | 1,367 | 1,283 |
| 2018 | 1,325 | 1,240 | 1,119 | 1,034 |
| 2019 | 928 | 852 | 787 | 711 |
| 2020 | 964 | 876 | 818 | 731 |
| 2021 | 924 | 840 | 784 | 700 |
| 2022 | 922 | 836 | 783 | 698 |
| 2023 | 964 | 872 | 819 | 728 |
| 2024 | 1,021 | 929 | 867 | 775 |
| 2025 | 1,017 | 929 | 863 | 775 |
| 2026 | 203 | 186 | 172 | 155 |
| **total** | **10,835** | **9,984** | **9,177** | **8,326** |

About 1,600 Q1 books would be refuted (2.5% of the unique-name stratum, 8% of the career / publisher stratum), and
could leave the queue. About two thirds of Q1 would stay "no usable evidence". The old-PhD-only stratum yields
little: 3 of 30 confirmed, mostly because those keys have no credited works with DOIs, no ORCID and no dated
institution. Leaving it out loses about 850 confirmations and saves about 1.2 hours.

These are right-person counts, not history counts. Several confirmed books are right-person but not history: Smil,
Boudon, Juergensmeyer, a sociology handbook, Nygren on AI in schools. The probe found about a third of right-person
books to be adjacent rather than history. That should hold here too.

## What could not be verified

- 20 refuted books for the hand check: only 8 exist under the rule.
- 2 of the 12 'no usable' checks stayed unclear:
  - Eric J. Russell (UVU emergency services) against a 2006 Saint Louis history PhD;
  - Susanne Freund, a Simenon study, with no record found.
- 33 of the 40 verdicts rest on graph facts plus the book's subject, not on a fetched page.
- Rule 3's exception and the dated-C2 variant were tuned on the hand-checked sample. A fresh draw is needed for an
  unbiased precision.
- Whether the Rembis key's ORCID anchor is wrong, or whether he has two ORCIDs: not checked. The key log was not
  touched.

## Files and run

- `pilot.py`: all stages.
- `sample.csv`: 200 books with DOI, title, year, printed name, key, stratum, OpenAlex evidence fields, class, basis,
  the dated-C2 class and the hand-check verdicts. Public metadata only.
- `report.json`: all counts.

```
python3 pilot.py sample BOOKS_BY_CLASS.csv.gz   # probe's analyse.py output (scratchpad)
python3 pilot.py facts PROBE_AFFILS.parquet     # probe's export_local.py 'affils'
python3 pilot.py fetch                          # key from openalex-api-key.txt, header only; <= 4 req/s; cached
python3 pilot.py classify
python3 pilot.py handdraw
python3 pilot.py report BOOKS_BY_CLASS.csv.gz
```

`build/openalex-books-pilot-2026-12-02/runs.jsonl` records the request counts. Run 1 is the live run. Run 2 was a
re-run from the cache after a fix for "Family, Given" names, and made 0 requests.
