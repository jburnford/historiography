# 07 Students of the same supervisor

**Claim.** Two students of the same supervisor have bibliographies about one and a half times as
alike as two students at the same institution writing on equally close topics. Most of the raw
resemblance between a supervisor's students (four to five times) is topic and place.

## Counts

11,131 theses with 20 or more identified cited works; 17,957 pairs of students who share a
supervisor. Works written by either student or by any of their supervisors are removed before
comparing.

| Comparison group | How much more alike the supervisor's students are |
| --- | --- |
| Any two theses, same country and years | 5.1 times |
| Same institution, similar title words, similar length | 3.6 times |
| Same institution, titles at least as close as the pair's own | 2.4 times |
| The same, with titles also compared by meaning (English only) | 1.5 times (range 1.4 to 1.7) |

Strictest comparison by country: United States 1.5 (1.3–1.7); Canada 1.5 (1.3–1.8); Britain
1.6 (1.2–2.0). Brazil 1.8 (1.7–1.9) on the looser title comparison only.

Rarely cited works (cited by only two to five theses in the whole corpus):
18.1% of same-supervisor pairs share at least one; 3.8% of title-matched pairs do.

## In plain terms

Students of one supervisor work on closer topics than their departmental colleagues, and that
accounts for most of what they share. Compare them with other students at the same university
whose thesis titles are just as close, and a smaller resemblance remains: about half as much
again. Nearly one pair in five shares a book or article that almost nobody else in the corpus
cites.

## What the shared rare works are

Secondary scholarship, not archives: 76% books, 22% articles, 77% published since 1980. Where
bibliographies mark primary and secondary sources, about 5% are listed as primary by both
students, the same as in the comparison pairs. Works by the supervisor's other students are
under 1%.

## Survived

- Topic measured without using citations (titles), same institution, same years, same length.
- Counting each supervisor equally, so that large supervisors do not dominate (1.5, range 1.4–1.6).
- Possible mistaken identity among supervisors: removing doubtful cases changes nothing.
- Time between students: the resemblance is the same for students a year apart and a decade
  apart. This is a property of the supervisor, not of a seminar cohort.

## Open: what this cannot tell us

- **Training or selection.** A student may read what a supervisor recommends, or may choose a
  supervisor whose reading they already share, or the supervisor may take students close to
  their own work. The data cannot separate these.
- **Titles are a partial measure of topic.** The resemblance keeps shrinking as title matching
  tightens and has not clearly levelled off. 1.5 is the best estimate under the tightest
  comparison we can make, not a floor.
- **If supervisors shape topics,** matching on topic removes part of the training effect itself.
- **Committee and department** cannot be told apart from the named supervisor.
- **Shared archives** are invisible: archival entries rarely match between theses.
- The meaning-based title comparison exists for English titles only. France has too few pairs.

Evidence that could separate training from selection lies outside the graph: acknowledgments,
comprehensive-exam reading lists, graduate handbooks, a student's MA thesis bibliography.

## Figure idea

A descending staircase: one bar per comparison group in the table, from 5.1 down to 1.5, with a
line at 1 ("no more alike than anyone else").

## Source

`canon-tests-2026-12-03/supervision2/` (README.md, tables.txt, title-test.json,
cluster-sweep.json, rare-works.json). First-round test: `canon-tests-2026-12-03/supervision_test.py`.
