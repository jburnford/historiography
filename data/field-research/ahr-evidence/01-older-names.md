# 01 The older social and cultural history names

*Corrected 2026-12-04 (claims ledger and referee report): headline changed; equal-length rows added; "Survived: longer
bibliographies" moved to Open, because it was false; "half Canadian" corrected to 40%; article panel defined; Davidoff
cross-reference; window end dates stated. The earlier headline said doctoral students cite these names "about as often
as they did twenty years ago"; that rested on full recovered bibliographies, which lengthened mostly through better
capture, and with every bibliography cut to the same length the eleven fall in theses too.*

**Claim.** Journal articles cite the leading names of 1960s–1990s social and cultural history less than they did
twenty years ago. In dissertations the answer depends on the measure. On the bibliographies as we recovered them, the
share of theses citing at least one of the eleven rose from 27% (2000–04) to 34% (2020–25). With every bibliography cut
at random to the same length it fell: cut to 25 names, from 15.1% to 11.7%; cut to 10 names, from 8.0% to 5.1%. That the
eleven held steady in dissertations is not established.

The eleven: E. P. Thompson, Eric Hobsbawm, Joan Scott, Benedict Anderson, Ernest Gellner,
Natalie Zemon Davis, Lawrence Stone, Linda Colley, Lynn Hunt, Leonore Davidoff, Catherine Hall.
(The list is ours, chosen in advance of the counts but with hindsight about the period.)

## Counts

Theses are English-language doctorates (United States, Britain, Canada outside Quebec). Windows are by year of the
thesis; 2020–25 means 2020 to 2025 inclusive (six years). Articles: parsed footnotes in the 42 English-language journals
with 15 or more parsed articles in every window; parsed notes end in 2022, so the article 2020–25 column is 2020–22.
(Sheets 05 and 06 use a different panel: 18 journals present in every decade since the 1960s.)

| | 2000–04 | 2005–09 | 2010–14 | 2015–19 | 2020–25 |
| --- | --- | --- | --- | --- | --- |
| Theses in the sample | 329 | 500 | 1,466 | 2,083 | 2,008 |
| Theses citing at least one of the eleven (full recovered bibliography) | 27% | 34% | 37% | 33% | 34% |
| The same, every bibliography cut to 25 names | 15.1% | 14.7% | 13.5% | 11.3% | 11.7% |
| The same, every bibliography cut to 10 names | 8.0% | 6.9% | 6.0% | 4.9% | 5.1% |
| Average number of the eleven cited per thesis (full bibliography) | 0.53 | 0.65 | 0.64 | 0.53 | 0.54 |
| Identified people cited per thesis | 55 | 82 | 100 | 105 | 103 |
| Articles in the sample | 3,896 | 4,235 | 4,571 | 5,278 | 2,001 (to 2022) |
| Articles citing at least one of the eleven | 10.6% | 8.5% | 9.4% | 8.1% | 7.3% |
| Identified people cited per article | 18.5 | 19.7 | 21.1 | 21.3 | 20.6 |

The equal-length rows are the expected share of theses still citing one of the eleven if every bibliography were cut at
random to 25 (or 10) names. They come from the audit's independent rerun (328 theses in 2000–04; the other windows as
above).

Single names, share of theses citing, full bibliographies, 2000–04 → 2020–25: Thompson 5.5 → 7.0%; Hobsbawm
7.3 → 7.4%; Joan Scott 7.0 → 5.9%; Anderson 8.8 → 11.6% (17.2% in 2010–14).

## In plain terms

Open a dissertation finished in 2022 and, in the bibliography as we recovered it, the chance of finding one of these
eleven is about one in three, as in 2007. But early bibliographies reached our records less completely. A hand check of
printed bibliographies (sheet 06) found that printed bibliographies grew only about 15% (311 to 359 entries per thesis),
while the share of printed entries that reached our records rose from 51% to 76%. Most of the lengthening of the
recovered lists (55 to 103 identified people per thesis) is therefore better capture, not more reading, and the early
figures are under-counted. When every bibliography is cut to the same number of names, the eleven fall by about a
quarter (25 names) to a third (10 names) between 2000–04 and 2020–25. Open a journal article and the chance has gone from
about one in nine to one in fourteen.

## The trap to explain

Measured as a share of all citations, the eleven appear to fall by nearly half in theses (96 to 52 per 10,000). Part of
that is the longer recovered bibliographies: the same eleven names sit in a longer list. Most of that lengthening is
better recovery by our tools, not longer reading (see above). Neither the share of citations nor the full-bibliography
share of theses citing can be read on its own as a measure of how many people cite someone; the equal-length rows are the
fairer comparison across windows, and they too are affected by the poorer early capture.

## Survived

- Publisher-deposited references excluded from articles (see sheet 04). Article length is steady (18.5 to 21.3 people).

## Open

- **Bibliography length.** An earlier version listed "the thesis figures above do not depend on length" as survived. That
  was wrong: the rebuild says that reach at full depth for theses rises from 2000–04 "because early bibliographies are
  shorter" (`canon-tests-2026-12-03/rebuild/README.md`, Part 1), and the equal-length rows above fall.
- **Capture.** In 2000–04 only 59% of printed scholarly entries reached our records, against 91% in 2020–25 (sheet 06,
  hand audit). The equal-length rows correct for length, not for capture, so the early figure is still uncertain.
- The 2000–04 thesis sample is small (329) and 40% Canadian (130 of 328 in the audit's rerun: Canada 130, Britain 119,
  United States 79; the matching audit, on a slightly different rule, has 137 of 364, 38%). Treat 2005–09 as the safer start.
- From 2010–14, the per-thesis average on full bibliographies falls (0.64 to 0.54), and the 25-name figure falls from
  13.5% to 11.7%.
- Leonore Davidoff is one of the eleven here, but the sorting in sheet 08 codes her as a scholar of another discipline
  (sociology); a second pass by the same language model called her a historian. The two sheets should be read with that in mind.
- Not yet split by country.

## Figure idea

Two panels for theses, 2000–2025: share citing at least one of the eleven on full bibliographies and at 25 names, side
by side, so the reader sees that the direction depends on the measure. One line for articles.

## Source

`canon-ego-fields-2026-12-03/shares.py` (table `h` in `shares.duckdb`); person keys p-380, p-384,
p-709, p-131, p-392, p-1025, p-833, p-853, p-893, p-841, p-193. Equal-length rows and the country count:
`canon-tests-2026-12-03/replication/rep_depth_pairs.py` (output `out-rep_depth_pairs-2026-12-04.txt`, section 1) and
`verify_corrections_2026_12_04.py` (output `verify-corrections-2026-12-04.txt`, section 1). Printed-bibliography figures:
`canon-tests-2026-12-03/bibliography-audit/tables.md` sections 1, 2a and 3 (local only).
