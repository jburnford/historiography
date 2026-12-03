# Most-cited people by role, discipline and age (2026-12-03)

Question: of the leading names that historians cite, what share are historians,
scholars in other disciplines, or primary-source authors, and how does this
change by period and genre? The list is defined by rule, not chosen by hand.

## Files

| file | what |
|---|---|
| `build_list.py` | builds the list from build/graph Parquet; writes `strata.csv`, `list.csv`, `hits.parquet` |
| `codes/batch_01..10.txt` | hand codes, pipe-separated (header in batch_01) |
| `codes/problems_notes.txt` | problems noted while coding |
| `merge_codes.py` | list + codes -> `people.csv`; notes -> `problems.csv` |
| `sample_150.py`, `recode/` | blind second pass on 150 random people; `agreement.py` -> `recode/agreement.md`, `recode/disagreements.csv` |
| `make_tables.py` | -> `tables.md` (plus `tables_long.csv`, `age_long.csv`) |

Run each script in the foreground under the heavy-job lock, for example
`flock build/.heavy.lock bash -c 'ulimit -v 7000000; python3 make_tables.py'`.

## Method

**Strata (13).** Each stratum is a set of citing items:

- English-language theses (US, GB, and CA outside Quebec), in five-year windows from 2000–04 to 2020–25.
- Brazilian theses 2010–25.
- French theses 2010–25.
- JSTOR-parsed articles in English-language journals, by decade from the 1960s to the 2010s. Only `cites` edges whose source contains `jstor` are used.

A person counts once per item. People are ranked by the number of distinct citing items. The list is the union of the top 400 in every stratum: **2,288 people**, all with person keys. No item falls in more than one stratum.

**Coding.** Each person was coded from the label, the graph life years, and the three most-cited works, together with my own knowledge. Every code has basis "own knowledge"; no web lookups were needed. The fields are:

- **Role**:
  - historian;
  - other discipline;
  - primary-source figure, which covers:
    - pre-20th-century thinkers, statesmen, novelists and travellers;
    - dictionaries and source editors;
    - writers such as Marx, Hume, Du Bois, Fanon and Orwell, who are cited as sources or classics;
  - institution;
  - pooled.
- **Discipline**: primary and secondary.
- **Straddles history**: set when an other-discipline scholar's work is largely historical. Examples include cliometric economists, historical sociologists and historical geographers.
- **Main area**.
- **Career country**.
- **Birth decade and death year**: taken from the graph first. Hand values are used only for the 169 people whose birth year is missing from the graph.
- **Decade of first major work**.
- **Theory flag**: a judgement that the person is cited mainly as a source of concepts or frameworks.
- **Confidence**.

Gender was not recorded.

Coding conventions:

- 20th-century academic philosophers were coded "other discipline".
- Historians of science were coded as historians.
- "Theory-flagged non-historians" covers both other-discipline scholars and primary-source figures with the flag, such as Marx and Gramsci.

**Measures.** For each stratum, the top 100 and the top 400 are measured three ways:

- **Reach** (the main measure): the share of the stratum's citing items that cite at least one group member.
- **Citation share**: the share of the top-N (item, person) pairs that go to the group.
- **Share of names**.

For age at citation, age = window midpoint − birth year. A person counts as "dead" if their death year falls before the midpoint.

## Results in brief (top 400; see tables.md)

**Share of names and citations by role, top 400 (%)**

| stratum | historian, citation share | other discipline, citation share | primary source, citation share | other discipline, reach | theory non-historian, reach |
|---|---|---|---|---|---|
| English theses 2000–04 | 77 | 20 | 3 | 53 | 45 |
| English theses 2010–14 | 74 | 23 | 3 | 69 | 68 |
| English theses 2020–25 | 72 | 23 | 5 | 70 | 71 |
| Brazil theses 2010–25 | 58 | 38 | 4 | 93 | 90 |
| France theses 2010–25 | 66 | 31 | 4 | 64 | 62 |
| JSTOR 1960s | 62 | 22 | 15 | 23 | 13 |
| JSTOR 1980s | 72 | 23 | 5 | 28 | 20 |
| JSTOR 2010s | 70 | 28 | 2 | 35 | 27 |

Points to note:

- **English theses.** The non-historian share of names and of citations is flat at about 19–23% from 2000 to 2025. Reach rises: the share of theses citing at least one top-400 other-discipline name grows from 53% to 70%. The share citing a theory-flagged non-historian grows from 45% to 71%. More theses touch the same theorists, but those theorists do not take a larger slice of the citations.
- **Brazilian and French theses** lean further outward. In Brazil, 38% of citations go to other-discipline scholars, and 90% of theses cite a theory-flagged non-historian.
- **JSTOR articles.** The other-discipline share drifts up from 22% to 28% of citations. Primary-source figures fall from 15% to 2%. Economics is the largest single outside discipline in the articles, with cliometrics in the 1970s and 2010s. Sociology and philosophy lead in the theses.
- **Theory-flagged non-historians by age at citation** (top 400). These are citation shares within the group, in %.

  | stratum | <50 | 50–64 | 65–79 | 80+ | dead |
  |---|---|---|---|---|---|
  | English theses 2000–04 | 9 | 22 | 31 | 2 | 36 |
  | English theses 2010–14 | 0 | 18 | 31 | 5 | 47 |
  | English theses 2020–25 | 0 | 4 | 20 | 13 | 62 |
  | Brazil theses 2010–25 | 0 | 2 | 15 | 8 | 73 |
  | France theses 2010–25 | 1 | 5 | 11 | 10 | 73 |
  | JSTOR 1960s | 14 | 13 | 9 | 0 | 63 |
  | JSTOR 1990s | 9 | 23 | 27 | 2 | 39 |
  | JSTOR 2010s | 3 | 11 | 30 | 15 | 41 |

  Pooled over strata, 64% of thesis citations to theory-flagged non-historians go to people who were dead at the window midpoint, against 44% for articles. Almost no thesis citations go to theorists under 50. The theorists cited in English theses are ageing: the share going to the dead rose from 36% to 62% between 2000–04 and 2020–25. In the articles the 1960s "dead" figure (24 people) is half primary-source classics (Marx, Locke, Mill, Burke) and half early-20th-century social scientists (Weber, Veblen, Keynes, Dewey).

## Agreement (blind second pass, 150 random people, seed 20261203)

| field | agreement | Cohen's kappa |
|---|---|---|
| role | 92% | 0.80 |
| historian yes/no | 94% | 0.84 |
| discipline (disc1) | 92% | 0.80 |
| discipline, where both passes said "other" | 25/25 | |
| straddles | 92% | 0.65 |
| theory | 94% | 0.63 |
| career country | 99% | 0.98 |
| first-work decade, exact | 85% | |
| first-work decade, within one decade | 99% | |
| confidence | 89% | 0.46 |

All 12 role disagreements are boundary cases: H↔O 9, O↔P 3. Examples:

- Davidoff, Ogilvie, Sternhell, Vernant, Needham, Hafertepe (first pass "other", second pass historian).
- Kleppner, J. S. H. Brown (first pass historian, second pass "other").
- Russell, Wills, Josephson (first pass "other", second pass primary source).

The first pass stands in people.csv. Treat the H/O boundary as having roughly ±5% uncertainty on shares.

**Caveat.** The same model coded both passes. The second pass saw no codes, ranks or notes, but recall of the first-pass judgement cannot be ruled out. This is a consistency check, not an independent coder. A human check of the H/O/P boundary on the most-cited 200 would be the next step.

## Problems (problems.csv, 62 keys; nothing fixed)

**Pooled or duplicated keys: 12.**

- Duplicates:
  - p-261141 = p-1129 (Bourdieu)
  - p-193923 = p-452 (Fritz Fischer)
  - p-2508 = p-222878 (Boyd Hilton)
  - p-3770 = p-129321 (A. J. P. Taylor)
- Pooled:
  - Richard Allen (p-1471)
  - Deborah Cohen (p-1884)
  - David Mills (p-3087)
  - Jean Meyer (p-3062)
  - François-André Isambert (p-2622)
  - Aristotle/translator label (p-1514)
- Possibly pooled:
  - Keith Brown (p-121865)
  - Robert Walcott (p-76745)

Pooled keys are coded `pooled` (7 people) and reported as their own group in the tables. Duplicate pairs are coded separately, so a person can appear twice. The shares are hardly affected, but the counts of names are.

**Misattributed top works: 35.** A work credited to the wrong person key. One Toews article node, for example, is linked to LaCapra, Hollinger, Kaplan, Rorty, Agnew, Megill and Jay. These inflate the counts for those people.

**Other problems:**

- Duplicate work nodes for one person: 7.
- Labels with initials only: 7.
- One doubtful graph birth year: p-137464, Grenier.

## Limits and what could not be classified

- Every person received a role. 6 codes are low confidence:
  - p-194360 Graça Salgado
  - p-251935 Pedro Moacyr Campos
  - p-2733 Ninette Kelley
  - p-44056 Thomas Govan
  - plus the 2 possibly pooled keys
- 296 codes are medium confidence.
- 48 people have no birth year from either the graph or the hand codes. They are mostly little-known Brazilian and French historians. 5 theory-flagged non-historians fall in the "birth unknown" band.
- Discipline and theory flags are judgements. "Theory" in particular is soft (kappa 0.63).
- Small strata reach thin counts at rank 400. en_2000-04 has only 329 citing items, so its top-400 tail rests on a handful of citations each. Its 2000–04 figures are the least stable.
- JSTOR reach is lower than thesis reach because articles cite far fewer works. Compare reach within a genre, not across genres.
- Errors in the graph's identity work (pooled keys, misattributed works) carry into the counts. See problems.csv.
- `straddles` is coded only for other-discipline people.
- The automatic role in the graph (person-roles.csv.gz) disagrees with the hand role for 522 of the 2,288. In 298 of those, the automatic role is "historian" for someone coded "other discipline", Bourdieu among them. Do not use the automatic role for this question.
