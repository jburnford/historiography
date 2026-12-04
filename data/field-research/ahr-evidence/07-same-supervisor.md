# 07 Students of the same supervisor

*Corrected 2026-12-04 (claims ledger, referee report): the rare-work figures placed under the headline (18.1% against
3.8%) came from a looser comparison than the 1.5 headline; the figures from the same strictest comparison (17.0% against
11.1%) now stand beside it, and the looser pair is labelled. Pair counts added for each row (the 1.5 rests on 4,889
English pairs, not the 17,957 in the opening line). The claim now says that a supervisor's students share period,
region and subfield about six times as often as departmental colleagues, and that within subject they remain 1.3–1.6
times as alike, so that the sheet cannot be read as "supervision adds little". The last within-subject step (1.1) is
labelled as resting on 119 pairs, about two-thirds Brazilian, with the English-title figure (1.6 on 40 pairs) beside it.*

**Claim.** Two students of the same supervisor have bibliographies about one and a half times as alike as two students
at the same institution writing on equally close topics. Most of the raw resemblance between a supervisor's students
(four to five times) runs through topic and place, and topic is itself partly the supervisor's doing: a supervisor's
students write on the same period, region and subfield about six times as often as two students of the same department
in the same years. Within the same subject they remain about 1.3 to 1.6 times as alike. Matching on subject removes
whatever the supervisor did by choosing or steering the subject, so the within-subject figure is not the whole of what
supervision does.

## Counts

11,131 theses with 20 or more identified cited works; 17,957 pairs of students who share a supervisor (same country and
title language); 11,376 of those pairs finished within five years of each other, the main sample. Works written by either
student or by any of their supervisors are removed before comparing.

| Comparison group | Pairs compared | How much more alike the supervisor's students are |
| --- | --- | --- |
| Any two theses, same country and years | 11,376 | 5.1 times |
| Same institution, similar title words, similar length | 11,121 | 3.6 times |
| Same institution, titles at least as close as the pair's own | 10,330 | 2.4 times |
| The same, with titles also compared by meaning (English only) | 4,889 (70% of the English pairs; the rest had no comparison pair close enough) | 1.5 times (range 1.4 to 1.7) |

Strictest comparison by country: United States 1.5 (1.3–1.7); Canada 1.5 (1.3–1.8); Britain
1.6 (1.2–2.0). Brazil 1.8 (1.7–1.9) on the looser title comparison only.

Rarely cited works (cited by only two to five theses in the whole corpus), under the same strictest comparison as the
1.5: 17.0% of the supervisor's pairs share at least one, against 11.1% of the comparison pairs (1.5 times, range 1.35 to
1.75). In a looser comparison, matched on title words only and not on meaning or institution, the figures are 18.1%
against 3.8%; that comparison is much less strict and should not be set beside the 1.5.

## In plain terms

Students of one supervisor work on closer topics than their departmental colleagues, and that accounts for much of what
they share; how they came to work on close topics (the supervisor's choice of students, or steering, or the students'
own choice) the data cannot say. Compare them with other students at the same university whose thesis titles are just
as close, and a resemblance remains: about half as much again. About one pair in six shares a book or article that
almost nobody else in the corpus cites, against about one in nine of the closely matched comparison pairs.

## What the shared rare works are

Compared with the looser title-matched pairs: secondary scholarship, not archives: 76% books, 22% articles, 77% published
since 1980. Where bibliographies mark primary and secondary sources (about half of shared entries), about 5% are listed
as primary by both students, the same as in the comparison pairs. Works by the supervisor's other students are under 1%.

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
- The meaning-based title comparison exists for English titles only, and keeps 70% of the pairs; the closest pairs are
  the ones most likely to be lost. France has too few pairs.

Evidence that could separate training from selection lies outside the graph: acknowledgments,
comprehensive-exam reading lists, graduate handbooks, a student's MA thesis bibliography.

## Figure idea

A descending staircase: one bar per comparison group in the table, from 5.1 down to 1.5, with a
line at 1 ("no more alike than anyone else"). A separate bar beside it for "share period, region and subfield: six
times", so the reader sees both what supervision does through subject and what remains beyond it.

## Source

`canon-tests-2026-12-03/supervision2/` (README.md sections 1, 5 and 7; tables.txt, title-test.json,
cluster-sweep.json, rare-works.json). First-round test: `canon-tests-2026-12-03/supervision_test.py`.

## Added 2026-12-03: comparing within subject, using title codes

Every thesis now carries codes from its title: the period studied, the region, and the subfield (a main one and up to two
others). The codes were assigned by a language model and checked on 1,200 titles by a second language model (sheet 12).
This lets us ask the question again with a different topic measure: compare a supervisor's students only with students
who write on the same period, the same region and a shared subfield.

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
| … and the same institution | 175 (122 Brazilian) | 1.3 times (1.2–1.55) |
| … and title words at least as close as the pair's own | 119 (about two-thirds Brazilian) | 1.1 times (0.9–1.3): not distinguishable from no difference |

Counting each supervisor equally gives the same figures. By country, at the second step: United
States 1.6, Canada 1.6, Britain 1.6, Brazil 1.6. The last two steps rest mostly on Brazilian
pairs, and Brazil has the lowest ratio of any country under every comparison (supervision2, section 7). English titles
alone, at the step with period, region and a subfield shared, the same main subfield, the same institution and title
words at least as close (but without requiring every shared code): 1.6 (1.2–2.1), on 40 pairs. The fall to 1.1 is
therefore at least partly a change in which countries are left, not only a tighter match. All of the last three rows
rest on fewer than 500 pairs, and the English figure on 40.

Rarely cited works hold up better: at the same-institution step, 27% of a supervisor's pairs
share a work cited by only two to five theses in the whole corpus, against 16% of matched
pairs (1.7 times, range 1.25–2.2).

**For scale** (English-language theses 2010–2025, each thesis's own author and supervisor
removed from its list; full recovered bibliographies): of every 100 names one thesis cites, another thesis picked at
random also cites 0.6. Two theses on the same period, place and theme: 4.2. A supervisor's two
students: 6.4. A supervisor's two students on the same period, place and theme: 10. Two other
students of that department on the same period, place and theme: 5.5.

**In plain terms.** Much of what a supervisor's students share comes from writing on similar subjects, and they write
on similar subjects far more often than their colleagues do. Compared with students on exactly the same subject, a
supervisor's students still read more alike, about one and a third to one and a half times. The figure keeps falling
as the match tightens. At the very tightest comparison (119 pairs, mostly Brazilian) the difference is no longer
clear, but for English titles at the same step it stays at 1.6 (40 pairs). This agrees with the 1.5 above and does not
settle the question.

**Still open.** Training and selection cannot be told apart. Matching on subject removes
whatever the supervisor achieved by choosing or steering the subject; what remains fits a
reading list passed on, and equally fits students choosing supervisors whose reading they
already share. Title codes are a rough measure of subject (the main subfield is the least
reliable code), and the comparison covers only the fifth of pairs who share all three codes.

Source: `canon-tests-2026-12-03/by-subject/` (README.md sections 1 and 3, `sup-codes.json`,
`sup-codes-tables.txt`, `overlap.json`).
