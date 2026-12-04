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

## Added 2026-12-03: comparing within subject, using title codes

Every thesis now carries codes from its title: the period studied, the region, and the
subfield (a main one and up to two others). This lets us ask the question again with a
different topic measure: compare a supervisor's students only with students who write on the
same period, the same region and a shared subfield.

**Do supervisors take (or steer) students onto the same subject?** Yes, strongly. Of 11,376
pairs of a supervisor's students finishing within five years of each other, 2,250 (20%) share
period, region and a subfield. Among other students of the same department in the same years
it is 3 pairs in 100: six times less often. Same main subfield: 13% against 5%. Four in five
pairs of a supervisor's students still differ on at least one of the three.

**Within subject, how much more alike are their bibliographies?** Students compared with other
students in the same country and language, within five years, with bibliographies of similar
length, who share the codes listed:

| Comparison students share … | Pairs of a supervisor's students | How much more alike |
| --- | --- | --- |
| period, region and a subfield | 2,202 | 2.1 times (2.0–2.2) |
| the same, with every code the two students share | 1,919 | 1.6 times (1.5–1.7) |
| … and the same main subfield | 422 | 1.5 times (1.35–1.65) |
| … and the same institution | 175 | 1.3 times (1.2–1.55) |
| … and title words at least as close as the pair's own | 119 | 1.1 times (0.9–1.3): not distinguishable from no difference |

Counting each supervisor equally gives the same figures. By country, at the second step: United
States 1.6, Canada 1.6, Britain 1.6, Brazil 1.6. The last two steps rest mostly on Brazilian
pairs (122 of 175). English titles alone, with the same institution and title words at least
as close (without the extra codes): 1.6 (1.2–2.1), on 40 pairs.

Rarely cited works hold up better: at the same-institution step, 27% of a supervisor's pairs
share a work cited by only two to five theses in the whole corpus, against 16% of matched
pairs (1.7 times, range 1.25–2.2).

**For scale** (English-language theses 2010–2025, each thesis's own author and supervisor
removed from its list): of every 100 names one thesis cites, another thesis picked at random
also cites 0.6. Two theses on the same period, place and theme: 4.2. A supervisor's two
students: 6.4. A supervisor's two students on the same period, place and theme: 10. Two other
students of that department on the same period, place and theme: 5.5.

**In plain terms.** Most of what a supervisor's students share comes from writing on similar
subjects, and they write on similar subjects far more often than their colleagues do. Compared
with students on exactly the same subject, a supervisor's students still read somewhat more
alike, about one and a third to one and a half times. The figure keeps falling as the match
tightens, and at the very tightest comparison (few pairs, mostly Brazilian) the difference is
no longer clear. This agrees with the 1.5 above and does not settle the question.

**Still open.** Training and selection cannot be told apart. Matching on subject removes
whatever the supervisor achieved by choosing or steering the subject; what remains fits a
reading list passed on, and equally fits students choosing supervisors whose reading they
already share. Title codes are a rough measure of subject (the main subfield is the least
reliable code), and the comparison covers only the fifth of pairs who share all three codes.

Source: `canon-tests-2026-12-03/by-subject/` (README.md sections 1 and 3, `sup-codes.json`,
`sup-codes-tables.txt`, `overlap.json`).
