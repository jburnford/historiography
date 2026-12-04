# 11 What a citation does on the page

*Corrected 2026-12-04 (claims ledger, referee report): Beckert's row now also given without the dissertations whose
only link to him in our graph is a group-authored forum piece (7 of the 40 read); "mostly cited in passing" weakened to
"about half"; the pooled "half engagement, a third courtesy" limited to the ten groups read; "all six disagreements were
between neighbouring classes" corrected (five of six); every reader named as a language model.*

**Claim.** In the ten groups of dissertations we read (eight scholars in English-language theses, two in Brazilian),
about half the dissertations that cite the scholar do something with the argument; about a third cite the scholar in
passing or only in the bibliography. These are ten chosen groups, so the pooled figure does not describe citation in
general. The mix differs by scholar, and one of the eight (Beckert) is cited only in passing in about half of the
dissertations that cite him.

## What was read

360 dissertation–scholar pairs from 335 dissertations completed 2015–25: 40 each for eight
scholars in English-language theses (United States, Britain, English Canada), and 20 Brazilian
theses each for Thompson and Foucault, read in Portuguese. Drawn by a fixed rule and weighted,
so the shares below estimate all dissertations citing each scholar. For every place the scholar
appears, a language model (Claude Opus) recorded what the citation does. Each dissertation is classed by the deepest
use found:

- **Working:** the argument or concept is applied to the thesis's own evidence, carried to a new
  case, qualified or rejected.
- **Framing:** the argument is summarised, or the thesis places itself in relation to it.
- **Thin:** one name in a list, a background fact, bibliography only, or not findable in the text.

## Counts

| | Read | Working | Framing | Thin | Range on "working" |
| --- | --- | --- | --- | --- | --- |
| Michel Foucault | 40 | 67% | 21% | 13% | 51–82% |
| Ann Laura Stoler | 40 | 57% | 12% | 31% | 41–74% |
| Patrick Wolfe | 40 | 56% | 30% | 13% | 40–72% |
| Saidiya Hartman | 40 | 54% | 8% | 38% | 37–71% |
| Benedict Anderson | 39 | 51% | 22% | 27% | 35–67% |
| Walter Johnson | 40 | 45% | 8% | 48% | 28–63% |
| E. P. Thompson | 40 | 43% | 27% | 30% | 27–59% |
| Sven Beckert | 40 | 26% | 20% | 54% | 11–43% |
| Thompson, Brazilian theses | 20 | 60% | 25% | 15% | 40–80% |
| Foucault, Brazilian theses | 20 | 60% | 15% | 25% | 40–80% |

All 360: 183 working (51%), 69 framing (19%), 108 thin (30%), of which 32 bibliography only and
3 not findable. These are counts pooled without weighting over the ten groups.

**Beckert without the forum pieces.** In our graph Beckert's record is credited with two group-authored pieces: the
*AHR* Conversation "On Transnational History" (six participants) and "Interchange: The History of Capitalism". For 7 of
the 40 Beckert dissertations read, the only works of his that the graph records them citing are these pieces (6 the
*AHR* Conversation, 1 the Interchange); 3 of the 7 were coded "not findable", 3 thin or bibliography only, 1 framing. Without
those 7, the 33 remaining give: working 29%, framing 21%, thin 50% (weighted as above; range not recomputed). Part of the
54% "thin" in the table is therefore a credit error in the graph, not how the dissertations use him. (The claims audit
counted 4 such dissertations; the count of 7 comes from the graph-work titles listed for each sampled dissertation.)

## In plain terms

For these ten groups, a citation is roughly half engagement and a third courtesy; whether that holds for other
scholars has not been tested. For most of these scholars the ranges overlap, so they cannot be ranked against one
another. Two things do stand out. Beckert is cited more often than he is used, even after the forum pieces are removed
(working 29%). And Hartman and Johnson are rarely used merely
to frame: a thesis either works with them or mentions them in passing.

## What the reading showed that counts cannot

- **Concepts outrun footnotes.** "Afterlives of slavery" runs through some twenty-six pages of
  one thesis without a citation; "moral economy", "governmentality" and "imagined community"
  appear uncited in many.
- **A book cited against its own argument.** At least four theses cite Stoler's *Along the
  Archival Grain* as the authority for reading against the grain.
- **Brazilian practice differs.** Theses declare a theoretical frame in a set section (the
  *referencial teórico*); the engagement is carried in long footnotes; Thompson and Foucault
  arrive through Brazilian interpreters (Lara, Chalhoub; Rago, Candiotto) and in Brazilian
  editions. One thesis in forty cites an English original, and explains why it distrusts the
  translation.
- **Thompson carried far from England:** moral economy in a colonial Brazilian town council;
  time-discipline in late antique North Africa; the bread riot tested against a Dutch lynching
  of 1672.

## How far to trust it

- **Agreement.** A second pass by the same language model coded 54 of the pairs without seeing the first codes: same
  class in 48 (89%). Five of the six disagreements were between neighbouring classes; one was "working" in the first
  pass and "thin" in the second. Every bibliography-only finding was confirmed.
- **But every reader was the same AI model** (Claude Opus), working from located passages and
  the pages around them, at a minute or two per dissertation. Agreement between two runs of one
  model shows consistency, not correctness. A historian reading a sample of 20 to 30 is the check
  this still needs.
- **An unnamed paraphrase is invisible** to a search for names, titles and key terms. Thin and
  bibliography-only classes carry that risk.
- **Walter Johnson is the least reliable row:** readers agreed on only three of six.
- **Hartman is slightly overstated:** three of her "working" cases rest on a method note that
  names her with two or more others and would be thin under a stricter rule.
- **Open rules that move cases between framing and working** (the author's decision): a whole
  literature faulted for an omission; a famous phrase stretched to a new object; a thesis
  defining its own term against the scholar's; terms the scholar did not coin; the scholar
  studied as a historical figure.
- Forty dissertations fix a share to about fifteen points either way.

## What the reading found wrong in the graph

Seen repeatedly, in different runs of the model:
- Other people with the same surname counted as the scholar (the sociologist Jens Beckert;
  several Johnsons, Thompsons and Andersons).
- A six-author journal forum credited to one participant (Beckert; see the counts above). Across all English theses of
  2015–25, 21 of the 198 that the graph counts as citing Beckert reach him only through the two group pieces (sheet 02).
- Editors credited with other people's chapters.
- Books and reviews about a scholar credited to that scholar.
- Works used in the text that the graph never linked (essays, lectures, interviews).
- Other people's dissertations listing the scholar as a committee member, read as citations.

## Figure idea

Ten horizontal bars split working / framing / thin, ordered by "working", with the range
marked. Beckert at the bottom.

## Source

`canon-tests-2026-12-03/citation-context/` (local only; per-dissertation notes name recent PhDs
and are not in the public repository): `coded/packet-*-theses.csv`, `coded/agreement-second.md`,
`sample-v1.csv`, `codebook-v1.md`. Weighted shares, and Beckert without the forum pieces, recomputed from the coded
classes and sample weights only (no note or thesis text read): `canon-tests-2026-12-03/replication/verify_corrections_2026_12_04.py`
(`verify-corrections-2026-12-04.txt`, section 3).
