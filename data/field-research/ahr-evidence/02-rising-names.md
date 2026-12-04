# 02 The names that rose

*Corrected 2026-12-04 (claims ledger): range in the claim corrected (it said "one thesis in twenty to one in twelve";
the table runs from one in twenty-six to one in nine); Trouillot does not quite double; equal-length figures added;
"not an effect of longer bibliographies" limited to the rise since 2010–14; Beckert's count shown without group-authored
forum pieces; window end dates stated.*

**Claim.** A group of scholars barely present in dissertations at the start of the century is now cited in between one
thesis in twenty-six (Chakrabarty, 3.8%) and one in nine (James C. Scott, 10.9%) in 2020–25. For the five newest names
the rise since 2010–14 holds when every bibliography is cut to the same length; rises measured from 2000–04 are partly
better recovery of early bibliographies (sheet 01).

## Counts: theses citing the person, out of all theses in the window

English-language theses (United States, Britain, Canada outside Quebec); full recovered bibliographies. 2020–25 means
2020 to 2025 inclusive.

| | 2000–04 (329) | 2005–09 (500) | 2010–14 (1,466) | 2015–19 (2,083) | 2020–25 (2,008) |
| --- | --- | --- | --- | --- | --- |
| Michel Foucault (for scale) | 32 (9.7%) | 52 (10.4%) | 241 (16.4%) | 315 (15.1%) | 331 (16.5%) |
| James C. Scott | 12 (3.6%) | 29 (5.8%) | 167 (11.4%) | 246 (11.8%) | 218 (10.9%) |
| Ann Laura Stoler | 4 (1.2%) | 21 (4.2%) | 87 (5.9%) | 165 (7.9%) | 163 (8.1%) |
| Frederick Cooper | 2 (0.6%) | 18 (3.6%) | 101 (6.9%) | 163 (7.8%) | 126 (6.3%) |
| Walter Johnson | 0 | 5 (1.0%) | 37 (2.5%) | 85 (4.1%) | 105 (5.2%) |
| Sven Beckert | 1 | 3 (0.6%) | 25 (1.7%) | 96 (4.6%) | 102 (5.1%) |
| Sven Beckert, without theses that reach him only through group-authored forum pieces | 1 | 3 | 19 (1.3%) | 85 (4.1%) | 92 (4.6%) |
| Michel-Rolph Trouillot | 0 | 9 (1.8%) | 37 (2.5%) | 54 (2.6%) | 99 (4.9%) |
| Saidiya Hartman | 0 | 0 | 10 (0.7%) | 24 (1.2%) | 86 (4.3%) |
| Patrick Wolfe | 0 | 3 (0.6%) | 7 (0.5%) | 52 (2.5%) | 85 (4.2%) |
| Dipesh Chakrabarty | 2 (0.6%) | 9 (1.8%) | 54 (3.7%) | 67 (3.2%) | 77 (3.8%) |

Beckert's record in the graph is credited with two group-authored pieces: the *AHR* Conversation "On Transnational
History" (2006; six participants) and "Interchange: The History of Capitalism" (2014). 21 of the 198 English theses of
2015–25 that cite Beckert do so only through one of these; the row above removes them.

With every bibliography cut at random to 25 names, share of theses citing, 2010–14 → 2020–25: Hartman 0.14 → 1.02%;
Wolfe 0.10 → 1.04%; Beckert 0.32 → 1.03%; Johnson 0.47 → 0.96%; Trouillot 0.77 → 1.28%. James C. Scott 2.87 → 2.74%
and Cooper 1.64 → 1.40% do not rise on this measure.

Articles citing the person (parsed footnotes, the 42-journal panel of sheet 01; 3,896 / 4,235 / 4,571 / 5,278 / 2,001
articles; the last window is 2020–22): James C. Scott 67, 81, 102, 151, 64; Stoler 22, 49, 51, 75, 40; Cooper 39, 64,
98, 149, 45; Chakrabarty 13, 31, 32, 74, 42; Beckert 0, 9, 14, 57, 23; Wolfe 3, 7, 8, 33, 19; Johnson 4, 15, 13, 34, 13;
Trouillot 5, 9, 17, 27, 20; Hartman 0, 7, 3, 13, 21.

## In plain terms

In 2000–04 not one of 329 dissertations cited Wolfe, Hartman, Johnson or Trouillot. In 2020–25 each is in roughly one
dissertation in twenty. Foucault, for comparison, is in one in six.

## Survived

- Longer bibliographies, from 2010–14 on: Hartman, Wolfe, Johnson and Beckert at least double after 2010–14 on full
  bibliographies, and Trouillot nearly doubles (2.5% to 4.9%, 1.96 times). Cut to 25 names, all five still rise
  (Trouillot 1.66 times). Rises measured from 2000–04 are not protected in the same way (sheet 01).
- Articles: the same direction in parsed footnotes, on smaller numbers.

## Open

- The names were chosen knowing they rose. This sheet shows how far, not that these are the
  ten largest rises.
- The United States share of the thesis sample grows (79 of 329 early; 900 of 2,008 late), which
  favours scholars read mainly there (Johnson, Beckert, Hartman). Needs the by-country table.
- Namesakes: the reading in sheet 11 found other people with the same surname counted under some of these names (the
  sociologist Jens Beckert; several Johnsons). The counts above have not been cleaned of them.
- 2020–25 article counts stop at 2022.
- Scott, Stoler and Cooper level off after 2015–19; Hartman and Wolfe are still climbing.

## Figure idea

Small multiples, one panel per person, share of theses citing by window, same vertical scale,
with Foucault's line in grey behind each.

## Source

`canon-ego-fields-2026-12-03/shares.duckdb`, table `h`. Equal-length figures:
`canon-tests-2026-12-03/replication/rep_depth_pairs.py` (`out-rep_depth_pairs-2026-12-04.txt`, section 1). Beckert
forum pieces: `replication/rep_keys.py` (`out-rep_keys_misc-2026-12-04.txt`) and `verify_corrections_2026_12_04.py`
(`verify-corrections-2026-12-04.txt`, section 2; by-window counts from the audit's own sample, which matches the
sheet's to within one thesis).
