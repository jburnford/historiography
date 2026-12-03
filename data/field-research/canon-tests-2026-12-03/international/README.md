# Whose canon? An international comparison of what doctoral historians cite, 2010-2025 (2026-12-03)

Built on the 2026-12-03 graph (`build/graph`). Counts, keys and catalogue titles only; no thesis text, no
`graph.json` / `graph.graphml` / `entries.jsonl`. Every number below is in a CSV in this folder, and
`tables.md` (from `make_tables.py`) has the full tables. "People" means keyed persons cited; they are not all
historians (role and discipline come from `../people-classes/people.csv`).

## Method

**Theses.** `dissertations.csv` rows with `in_analysis` True and year 2010-2025, with a graph thesis work carrying
`diss-thesis:<id>` (one id per key). Only `cites` edges whose `source` contains `thesis`. A thesis cites a person when it
cites a graph work the person AUTHORED (keyed route). Translations and editions joined by an edition edge arrive on the
canonical work (`cites.edition = true`, `cited_as` = the edition). Canada is split: **QC** = laval, montreal, uqam,
sherbrooke, uqtr, uqac, uqar; **CA_EN** = the rest (Ottawa, McGill and Concordia are in CA_EN).

**Usable thesis** = cites at least 10 distinct keyed people (at least 25 for the depth-matched D25 runs).

**Known duplicate keys folded** (`merges.py`, from `people-classes/problems.csv`):
- Bourdieu p-1129 + p-261141. The second key is "Bourdıeu" with a dotless ı; it holds 289 citing theses, 142 of them Brazilian.
- Fritz Fischer.
- Boyd Hilton.
- A. J. P. Taylor.

**Which countries are in.** DE, MX and SE needed 300 or more usable theses to enter:
- **DE:** 344 usable. In, but treat with care (see coverage).
- **MX:** 16 usable. Out. Only 20 of 382 csv theses have a graph thesis key.
- **SE:** 129 usable. Out. Only 154 of 452 have a graph key.

**Designs** (`canon_intl.py`; 200 split-resamples each; intervals = 2.5-97.5 percentiles over resamples). In every
resample, each country draws a pick half of exactly P theses (P equal across countries) and the rest is held out.

- **Lists.** A country's top 100 = the people cited by the most pick-half theses, with random tie-breaks.
- **Ceiling.** The within-country ceiling is the overlap between the list and a list picked on a second, disjoint P-thesis half of the same country.
- **Measures.** All reach, share and home-bias measures use held-out theses only.
- **Runs.** P is half the smallest country:

| run | countries | P full depth | P at D25 |
|---|---|---|---|
| `main5` | US, GB, CA_EN, BR, FR (main) | 436 | 350 |
| `main6` | main5 + DE | 172 | 116 |
| `qc3` | QC, CA_EN, FR | 105 | 99 |

- **D25.** Each thesis is cut to 25 random people (a fresh draw every resample), in both the pick and the held-out halves.
- **Over-representation.**
  - Selection: in each resample, people cited by at least 2% of the pick half are ranked by the reach ratio (country ÷ mean of the other countries in the design; +0.5 pseudo-count). The top 30 are recorded.
  - Measurement: the ratio is measured on held-out halves.
  - Reporting: the reported list is the 30 most often selected. Ratios of 50-100 mean "almost never cited elsewhere"; their size is set by the pseudo-count.
- **Home bias.**
  - Measure: the share of held-out (thesis, person) pairs to the country's own top 100, by the person's career country.
  - Classes: home; other anglophone (US, GB, CA, AU, NZ, IE); francophone (FR, BE, CH); German (DE, AT); Ibero-American; other.
  - Coding: career country comes from people.csv. 128 list members that people.csv lacks (mostly Quebec and German names) were coded by me from own knowledge in `career-supplement.csv`.
  - Canada: CA counts as "home" for both QC and CA_EN.

## 1. Coverage (`coverage.csv`, `coverage-years.csv`)

Columns:
- **csv:** csv theses.
- **key:** theses with a graph key.
- **usable:** usable theses.
- **corp/bib:** corpus works over bibliography entries.
- **graph/corp:** cited graph works over corpus works.
- **keyed:** share of cited graph works that have a keyed author.
- **people:** mean keyed people per usable thesis.
- **ed.:** share of citation edges reaching a work through an edition edge.

| | csv | key | usable | corp/bib | graph/corp | keyed | people | ed. | usable 2010-14 / 15-19 / 20-25 |
|---|---|---|---|---|---|---|---|---|---|
| US | 2,977 | 2,852 | 2,794 | 0.83 | 0.57 | 0.81 | 108 | 0.025 | 831 / 1,078 / 885 |
| GB | 1,629 | 1,623 | 1,496 | 0.77 | 0.47 | 0.74 | 98 | 0.025 | 258 / 524 / 714 |
| CA_EN | 1,148 | 1,148 | 1,135 | 0.80 | 0.55 | 0.78 | 108 | 0.023 | 344 / 440 / 351 |
| QC | 227 | 227 | 210 | 0.78 | 0.41 | 0.74 | 86 | 0.024 | 67 / 76 / 67 |
| BR | 2,280 | 2,280 | 2,015 | 0.58 | 0.36 | 0.83 | 50 | 0.174 | 531 / 868 / 616 |
| FR | 2,057 | 1,255 | 873 | 0.62 | 0.29 | 0.68 | 68 | 0.026 | 223 / 362 / 288 |
| DE | 972 | 922 | 344 | 0.49 | 0.12 | 0.78 | 46 | 0.032 | 92 / 105 / 147 |
| MX | 382 | 20 | 16 | | | | | | out |
| SE | 452 | 154 | 129 | | | | | | out |

The countries differ sharply in coverage:

- **US, GB and CA_EN.** Comparable coverage, at about 100 keyed people per thesis.
- **Brazil.** Half the depth (50 people). It depends heavily on translation joining: 17% of its citation edges come through edition edges, against 2-3% elsewhere.
- **France.** 39% of csv theses have no graph thesis key, and France has the lowest keyed share.
- **Germany.** Only 12% of its corpus works reach the graph.
- **Quebec.** Good per-thesis coverage, but only 210 theses.

## 2. Shared and national canons (`*-overlap.csv`, `*-core.csv`, `*-lists.csv`, `*-overrep.csv`)

Main run (`main5`, P = 436, full depth): shared people out of 100, with the within-country ceiling on the diagonal.

| | US | GB | CA_EN | BR | FR |
|---|---|---|---|---|---|
| US | **62 [55, 68]** | 22 [17, 28] | 22 [17, 27] | 13 [10, 17] | 11 [8, 15] |
| GB | | **60 [53, 67]** | 20 [15, 25] | 17 [13, 21] | 15 [11, 19] |
| CA_EN | | | **72 [66, 77]** | 10 [7, 13] | 9 [6, 12] |
| BR | | | | **81 [77, 86]** | 27 [23, 30] |
| FR | | | | | **75 [71, 80]** |

Cross-country overlap as a share of the ceiling (geometric mean of the two ceilings):

| pair | share of ceiling, full depth | share of ceiling, D25 (P 350) |
|---|---|---|
| US-GB | 0.36 [0.28, 0.46] | 0.47 [0.29, 0.68] |
| US-CA_EN | 0.33 [0.25, 0.42] | 0.40 [0.28, 0.55] |
| GB-CA_EN | 0.30 [0.23, 0.40] | 0.34 [0.22, 0.52] |
| BR-FR | 0.35 [0.30, 0.39] | 0.39 [0.32, 0.46] |
| GB-BR | 0.24 | 0.31 |
| GB-FR | 0.22 | 0.29 |
| US-BR | 0.19 [0.14, 0.24] | 0.23 |
| US-FR | 0.17 [0.12, 0.22] | 0.22 |
| CA_EN-BR | 0.13 | 0.15 |
| CA_EN-FR | 0.12 [0.08, 0.17] | 0.14 [0.08, 0.22] |

**Reading.**
- **How much the lists share.** Two countries' lists share a sixth to a third of what two random halves of one country share.
- **Two blocs.**
  - Anglophone: US, GB and CA_EN share about a third of the ceiling.
  - Brazil-France: about a third of the ceiling.
  - Between the blocs: a fifth or less.
- **The widest gaps.** English Canada and France are furthest apart (8-9 shared names).
- **Germany** (`main6`, P = 172):
  - Ceiling: 50 [44, 56].
  - Overlap with the others: 16-22 names. Closest to GB: 22, or 0.48 of the ceiling [0.35, 0.65].
  - DE sits between the blocs, because its list is 45% anglophone and 16% francophone (section 6).
- **Brazil's high ceiling (81).** Part of it is coverage, not consensus. With 50 keyed people per thesis, drawn mostly from works that matched (famous and translated), Brazilian bibliographies look more alike than they are.

**International core.** These are the people in every country's top 100, as the share of resamples in which they are:

| person | role | in all 5 lists (`main5`) | in all 6 lists (`main6`, with DE) |
|---|---|---|---|
| Foucault | other discipline | 1.00 | 1.00 |
| Benedict Anderson | other discipline | 1.00 | 0.92 |
| Hobsbawm | historian | 0.985 | 0.76 |
| Bourdieu | other discipline | 0.98 | 0.65 |
| Said | other discipline | 0.895 | 0.55 |

- **Weber** (0.41), **Habermas** (0.31) and **Marx** (0.30) are next.
- At D25 only Foucault (1.0), Anderson (0.93) and Said (0.57) remain.
- Four of the five are not historians. Hobsbawm is the only historian, and his Brazilian reach (27%) is 3-5 times his reach anywhere else.
- Quebec / English Canada / France core: Foucault 1.0, Anderson 0.87, Bourdieu 0.66, Said 0.54, Hobsbawm 0.40.

**Most over-represented** (top 30 per country in `tables.md` §2c, with role, discipline and career country). Every
country's distinctive names are its own scholars of national history:

| country | examples | held-out ratio | note |
|---|---|---|---|
| US | Ngai, Hahn, Molina, Muhammad, Lassiter, Kruse | 12-26 | |
| GB | Langhamer, Knowles, Blair, Todd, Lynch, Summerfield | 12-20 | the most cosmopolitan list |
| CA_EN | Owram, McKay, Christie, Heron, Iacovetta, Berger, J. R. Miller, Carter | 70-100 | almost never cited elsewhere |
| BR | Pesavento, Caio Prado Jr., Ciro Cardoso, Renato Ortiz, Milton Santos, Capelato, Novais, Buarque de Holanda, J. M. de Carvalho | 50-95 | |
| FR | Thébaud, Lemercier, Offenstadt, Chaline, Florence Weber, Duclert | 40-70 | |
| DE | Bachmann-Medick, A. and J. Assmann, Münkler, Luhmann, Osterhammel, Wehler, Welzer | 8-60 | |
| QC (vs CA_EN and FR) | Petitclerc, Gallichan, Paquet, Léon Dion, R. Gagnon, Ferretti, Rouillard, F. Dumont | 20-85 | |

## 3. Who reads whom (`*-reach.csv`)

Read each cell as: the share of country B's held-out theses that cite at least one member of country A's top 100.
The diagonal is the country's own list, held out.

| list of → measured in | US | GB | CA_EN | BR | FR |
|---|---|---|---|---|---|
| US full | **85.9** | 62.9 | 81.1 | 84.2 | 57.4 |
| GB full | 71.8 | **83.5** | 80.0 | 88.6 | 65.8 |
| CA_EN full | 69.4 | 56.6 | **84.7** | 79.4 | 52.9 |
| BR full | 58.5 | 58.8 | 63.3 | **97.5** | 70.3 |
| FR full | 56.6 | 58.0 | 63.1 | 91.4 | **85.0** |
| US D25 | **54.6** | 31.2 | 44.1 | 64.4 [52, 74] | 36.4 |
| GB D25 | 35.1 | **49.5** | 39.8 | 71.5 [64, 78] | 43.2 |
| CA_EN D25 | 33.0 | 25.5 | **59.7** | 56.2 | 30.4 |
| BR D25 | 27.1 [25, 30] | 28.1 | 28.6 | **96.8** | 55.3 [51, 61] |
| FR D25 | 24.9 | 27.5 | 27.9 | 83.2 [80, 86] | **75.5** |

Raw reach is inflated wherever bibliographies are canon-heavy, and Brazil's are, since every list reaches 56-97% of
Brazilian theses. So the asymmetry is normalised. For each direction, the reach of A's list in B is divided by B's own
list in B, and the two directions are then subtracted (D25, resample by resample; above 0 means B reads A more than A reads B).

| pair | normalised asymmetry |
|---|---|
| US → BR | +0.17 [0.04, 0.30] |
| GB → BR | +0.17 [0.06, 0.27] |
| US → CA_EN | +0.13 [0.01, 0.27] |
| GB → CA_EN | +0.15 [0.00, 0.31] |
| BR → FR | −0.13 [−0.20, −0.03] |
| CA_EN → BR | +0.10 [−0.06, 0.22] |
| US ↔ GB | −0.01 [−0.15, 0.14] |
| US ↔ FR | +0.02 [−0.12, 0.16] |
| GB ↔ FR | +0.02 [−0.13, 0.15] |
| CA_EN ↔ FR | −0.07 [−0.21, 0.08] |

The full-depth version agrees and is tighter (US → BR +0.18 [0.12, 0.24]; GB → CA_EN +0.27 [0.19, 0.36]; BR → FR −0.11
[−0.15, −0.07]). It also shows US theses reading the British list slightly more than the reverse: US → GB −0.08
[−0.17, −0.00].

**Reading.** Brazil and English Canada read the US and British canons more than those countries read them. Brazil reads
the French canon more than France reads the Brazilian one. The US and Britain read each other about equally, and so do
the US/GB and France at D25. With Germany (`main6-d25`, P = 116) the intervals are wide. The one clear asymmetry is GB
reading the German list more than the reverse (−0.28 [−0.59, −0.02]), which comes from the anglophone names on the German
list. In the Quebec run (D25) every asymmetry interval spans 0.

## 4. Same author, different books (`works-top3.csv`, `works-flags.csv`, `works-editions.csv`, `works-nameroute.csv`, `th-*.csv`)

**How the cases were found.** For the 60 people with the highest mean reach over the six countries, the top three works
per country are listed in `works-top3.csv`, with thesis counts and a bootstrap leader-stability figure. 41 of the 60 have
a different leading work in at least one country (countries with 15 or more citing theses).

**How each case was checked.**
- **Graph side.** For every work in a flagged person's top three, `works-editions.csv` gives the key, label, variant titles, edition edges in and out (with route), `same_work` / `possibly_same` partners, and how many theses arrive through an edition edge and as which edition.
- **Name route.** `works_nameroute.py` re-counts titles from the parsed bibliographies (corpus work ids), independent of graph keys and edition joins.

**Solid** (same leader on both routes; leader stable at 0.9 or above, or a wide margin):

| person | Brazil | elsewhere | margin and note |
|---|---|---|---|
| E. P. Thompson | *Costumes em comum* (*Customs in Common*) | US, GB, CA_EN, FR: *The Making* | Brazil 2010-25: 227 vs 156 on the graph route, 228 vs 156 on the name route |
| Hobsbawm | *Era dos extremos* | — | Leads in Brazil on both routes (179 vs 97 for *A invenção das tradições*, name route) |
| Foucault | *Microfísica do poder* (a Brazilian compilation) | *Surveiller et punir* everywhere else | 213 vs 162 on the name route |
| Bourdieu | *O poder simbólico* (a Portuguese-language compilation) | *La distinction* everywhere else | 272 vs 61 for *A distinção*; the title sits on two work keys in the graph |
| Le Goff | *História e memória* | France also leads with *Histoire et mémoire* (28); US with *La naissance du Purgatoire*, but only 8 theses | 324 theses |
| Braudel | *Civilização material* | *La Méditerranée* leads in US, GB, CA_EN and FR | 77 vs 35 |
| Chartier | *A história cultural* (a 1990 compilation) | US: *The Order of Books* (16); FR: the article "Le monde comme représentation" (38) | 289; the compilation is split over three or four graph keys, including the English *Cultural History* key. The French leader sits on graph key w-466 with a misleading label |
| Stuart Hall | *A identidade cultural na pós-modernidade* | | 130 |
| Pocock | *Linguagens do ideário político* | | 93 |
| Benjamin | *Magia e técnica, arte e política* | | 102 |
| Halbwachs | *A memória coletiva* | US: *On Collective Memory* (Coser's selection, mainly *Les cadres sociaux*); France roughly even (40 vs 37) | 206 |
| Veyne | *Comment on écrit l'histoire* (Brazil and France) | GB: *Le pain et le cirque* | |
| Prost | *Douze leçons* (Brazil and France) | US and GB: *The Great War in History* | |
| Harvey | | US: *A Brief History of Neoliberalism*; other countries: *The Condition of Postmodernity* | |

Many of the Brazilian cases (Foucault, Bourdieu, Chartier, Hall, Pocock, Benjamin, Gramsci) are **Brazilian compilations
with no equivalent elsewhere**. They are a real difference in what was read, but it is set by how publishers packaged the
texts, not by a choice between two existing books.

**Matching problems or not a real difference:**

| person | what the graph shows | what is actually going on |
|---|---|---|
| Edward Said | *Representations of the Intellectual* leads in Brazil; *Orientalism* has only 7 Brazilian theses | *Orientalismo* is not joined to *Orientalism*: 77 Brazilian theses on the name route. *Orientalism* leads everywhere, so there is no real difference |
| Hobsbawm, outside Brazil | *Nations and Nationalism* leads in US, GB, CA_EN and FR | Not supported. *The Invention of Tradition* (edited with Ranger) is not an AUTHORED work of Hobsbawm's in the graph, so the keyed route almost never counts it. On the name route it leads in the US (81 vs 42), in France 2010-25 (46 vs 33), and in GB in most windows |
| de Certeau | *The Practice of Everyday Life* and *L'Invention du quotidien* sit on separate keys | The US/Brazil split is exaggerated. US: *Practice* 77 vs *Writing of History* 13 (name route). Brazil: *A escrita da história* 245 vs *A invenção do cotidiano* 233+27. France: 39 vs 33. The US does lean to *Practice*; Brazil and France are close to even |
| Ginzburg | Brazil: *Miti, emblemi, spie* leads | Tie: 170 vs 168 for *O queijo e os vermes* on the name route (stability 0.78) |
| Adorno | Two leaders | *Dialectic of Enlightenment* is on two keys ("Philosophische Fragmente" and "Dialektik der Aufklärung") |
| Pierre Nora | France: *Faire de l'histoire* leads | The French leader is *Les lieux de mémoire* (61, name route), an edited work the keyed route does not count. Elsewhere the leader is "Between Memory and History", the introduction to the same work |
| Gramsci | Different leaders | The *Selections* anthology vs *Cadernos do cárcere*: the same notebooks, packaged differently |
| Weber, Arendt (FR), Burke, N. Z. Davis, Barthes, Latour, Corbin, Bayly, Cooper, Skinner, J. C. Scott (BR, FR), Marx (DE), J. M. de Carvalho (US), Stoler (GB) | Different leaders | Low counts or leader stability below 0.8. Not interpretable |

**Thompson and Hobsbawm by thesis year** (coordinator's addition; `thompson_hobsbawm.py`, `th_corpus.py` →
`th-books.csv`, `th-corpus-books.csv`, `th-works.csv`, `th-corpus-titles.csv`; the full table is in `tables.md` §4b).
Counts are theses, given as graph route / name route. The name-route denominator is theses with 30 or more parsed
citations, which includes French theses that have no graph key.

- **France, Thompson.** *The Making* (translated 1988) leads in every window:

  | window | *The Making* | *Customs in Common* | denominator |
  |---|---|---|---|
  | 2000-09 | 1/1 | 0/0 | 63/113 |
  | 2010-14 | 4/5 | 0/0 | 223/361 |
  | 2015-19 | 8/10 | 3/4 | 362/675 |
  | 2020-25 | 6/10 | 3/5 | 288/738 |

  *Customs* is absent before 2015 and appears only after the 2015 translation (*Les usages de la coutume*), which matches
  the prediction. But the numbers are a handful of theses: Thompson reaches about 3% of French theses. The moral-economy
  essays reach 5 theses in 2020-25 on the name route.
- **Brazil, Thompson.** *Customs* (translated 1998) was already level in 2000-09: 20 vs 23-24. It leads from 2010-14 on:

  | window | *Customs* | *The Making* |
  |---|---|---|
  | 2010-14 | 80 | 47 |
  | 2015-19 | 99 | 71 |
  | 2020-25 | 48 | 38 |

  The Spanish essay collection *Tradición, revuelta y consciencia de clase* (1979) is cited by 2-8 Brazilian theses per
  window on the name route, but has no keyed author in the graph (`corpus:W:thompson|tradicion revuelta…`, 25 theses in
  all). That is a gap in the keyed route; the Spanish route of the essays into Brazil is visible only by name.
- **US, GB, CA_EN, Thompson.** *The Making* leads in every window. The moral-economy and time-discipline essays together
  roughly equal *Customs*.
- **Hobsbawm.**
  - **Brazil:** *Age of Extremes* leads in every window (40, 63-65, 94-96, 67-68), ahead of *A invenção das tradições*
    (28, 42, 74, 24, name route only).
  - **US:** *Invention of Tradition* leads (name route 17, 43, 33, 19), against *Nations* (11, 17, 10, 16).
  - **France:** *Invention* and *Nations* are close; *L'âge des extrêmes* is third.
  - **Age of Revolution / Capital / Empire:** substantial only in Brazil (14-43 theses each per window).
  - **Spelling:** "Hobsbawn" spellings are joined on both routes.

## 5. Travel of named people (`names-reach.csv`; keys in `names_keys.py`, checked with `names-candidates.csv` and a fuzzy label search)

Reach over 2010-25, as a percentage. The full table, with 95% bootstrap intervals, the D25 version and 5-year windows, is
in `tables.md` §5.

| | US | GB | CA_EN | QC | BR | FR | DE |
|---|---|---|---|---|---|---|---|
| Stoler | 8.7 | 3.5 | 10.7 | 3.3 | 0.1 | 1.0 | 3.2 |
| Wolfe | 3.1 | 0.5 | 4.5 | 0.9 | 0.0 | 0.3 | 0.6 |
| Hartman | 3.3 | 1.0 | 1.2 | 0.5 | 0.3 | 0.0 | 0.3 |
| W. Johnson | 6.7 | 1.3 | 1.8 | 0.9 | 0.7 | 0.1 | 0.3 |
| Beckert | 6.0 | 2.0 | 2.3 | 0.0 | 0.4 | 0.3 | 1.2 |
| Trouillot | 4.8 | 1.1 | 3.8 | 1.4 | 1.0 | 0.3 | 1.2 |
| Chakrabarty | 4.2 | 2.3 | 4.1 | 1.4 | 0.4 | 1.1 | 4.4 |
| J. C. Scott | 14.0 | 5.8 | 13.6 | 4.8 | 1.2 | 1.7 | 6.1 |
| Coulthard | 0.4 | 0.2 | 2.3 | 0.0 | 0.0 | 0.0 | 0.0 |
| Cronon | 7.8 | 0.8 | 7.0 | 1.9 | 0.4 | 0.5 | 1.5 |
| Joan Scott | 5.9 | 3.3 | 8.3 | 8.6 | 3.7 | 2.5 | 1.7 |
| Foucault | 16.9 | 13.6 | 18.7 | 21.9 | 25.7 | 22.6 | 18.3 |
| Bourdieu (2 keys) | 6.2 | 7.5 | 5.9 | 26.2 | 29.8 | 24.6 | 10.2 |
| Hobsbawm | 6.4 | 7.7 | 8.2 | 6.2 | 27.3 | 5.1 | 10.2 |
| Thompson | 6.0 | 7.5 | 7.9 | 3.8 | 20.4 | 2.9 | 2.9 |
| Ginzburg | 2.8 | 2.9 | 3.9 | 9.0 | 22.4 | 8.9 | 2.9 |
| Chartier | 1.9 | 1.5 | 2.4 | 14.8 | 27.8 | 13.2 | 1.7 |
| Le Goff | 1.3 | 2.9 | 1.7 | 12.9 | 25.5 | 12.3 | 1.7 |
| Braudel | 4.2 | 3.5 | 3.9 | 6.7 | 10.6 | 11.0 | 2.0 |
| Koselleck | 2.2 | 2.3 | 1.2 | 4.8 | 17.8 | 4.6 | 7.0 |
| de Certeau | 3.4 | 1.8 | 3.4 | 9.5 | 24.4 | 8.9 | 2.9 |
| Chalhoub | 1.1 | 0.1 | 0.3 | 0.0 | 13.9 | 0.1 | 0.3 |
| Freyre | 1.1 | 0.3 | 0.5 | 0.0 | 14.4 | 1.0 | 0.6 |
| Buarque de Holanda | 0.4 | 0.2 | 0.1 | 0.0 | 17.8 | 0.5 | 0.3 |

**Key resolution.**
- Single keys for everyone except Bourdieu, which uses both keys (the dotless-ı key, see Method). The fuzzy label search (Jaro-Winkler 0.88 or above on surname tokens) found no other split key with 5 or more citing theses.
- Namesakes were excluded: Mark Stoler; Jens Beckert; Bidyut Chakrabarty; Edmund Cronon; Elizabeth, E. A. and Emily Thompson; Heloísa Buarque de Hollanda and Aurélio Buarque de Holanda.
- Hobsbawm, Thompson and Bourdieu reach is a lower bound: edited volumes are not counted (see section 4).

**Reading.**
- **The newer English-language names hardly travel.** In Brazil and France they reach 0-1.7% of theses, against 3-14% in the US and CA_EN.
- **Trends by window.** They are rising in the anglophone countries:
  - Wolfe in CA_EN: 1 → 3 → 10%.
  - Hartman in the US: 1 → 2 → 7%.
  - Coulthard in CA_EN: 0 → 2 → 5%.
  - Beckert in the US: 2 → 7 → 8%.
  - Stoler in CA_EN: 8 → 10 → 15%.
- **Joan Scott** travels best of them (QC 8.6, BR 3.7, FR 2.5).
- **The European theorists and Annales/microhistory names.** Their reach in Brazil is 2-15 times their anglophone reach, and Quebec sits with France.
- **The Brazilian classics** (Chalhoub, Freyre, Buarque de Holanda) reach 14-18% in Brazil and about 1% or less anywhere else. Buarque de Holanda falls from 24% to 12% between 2010-14 and 2020-25.

## 6. Home bias (`*-home.csv`)

Share of held-out citations to each country's own top 100, by the career country of the person cited (%). Values are
mean [95%] from `main5`; DE from `main6`; QC from `qc3`.

| | home | other anglophone | francophone | German | other or not coded |
|---|---|---|---|---|---|
| US | 80 [76, 84] | 9 | 8 | 3 | 1 |
| FR | 86 [85, 88] | 7 | (home) | 5 | 2 |
| CA_EN | 65 [62, 68] | 29 | 5 | 1 | 0 |
| QC (home = CA) | 58 [54, 62] | 9 | 27 [24, 31] | 3 | 2 |
| GB | 53 [48, 57] | 28 | 10 | 4 | 4 |
| BR | 40 [38, 42] | 21 | 26 | 6 | 7 |
| DE | 36 [32, 40] | 45 | 16 | (home) | 2 |

- **Most self-referential.** France and the US. In both, the outside names in the top 100 are mainly the same theorists.
- **Least self-referential.** Brazil and Germany. Brazil splits its outside citations between francophone and anglophone names. Germany looks mostly to anglophone names.
- **The definition of "home".**
  - Anderson counts as US (career at Cornell).
  - Hobsbawm counts as GB.
  - For QC, "home" means any Canadian career, so it includes English-Canadian historians as well as Quebec ones. Most of the QC list's Canadian names are Quebec historians; see `qc3-lists.csv`.

## 7. Quebec, English Canada and France (`qc3*`, P = 105 full and 99 at D25)

| pair | shared people, full depth | share of ceiling, full depth | share of ceiling, D25 |
|---|---|---|---|
| QC-FR | 24.7 [18, 31] | 0.45 [0.33, 0.59] | 0.53 [0.31, 0.76] |
| QC-CA_EN | 16.2 [11, 23] | 0.31 [0.20, 0.43] | 0.37 [0.17, 0.62] |
| CA_EN-FR | 7.3 [3, 12] | 0.15 [0.07, 0.24] | 0.19 [0.05, 0.34] |

Ceilings: QC 59 [50, 66], CA_EN 48, FR 51.

**Reading.**
- **Shared canon.** Quebec shares more of its canon with France than with English Canada. The point estimates hold at both depths, but the QC-FR and QC-CA_EN intervals overlap.
- **Language and state together.** Quebec shares more with English Canada than English Canada shares with France (QC-CA_EN 0.31 against CA_EN-FR 0.15). Both language and state matter: Quebec is a bridge.
- **Home bias.** Quebec's home share (58%, Canadian career) is close to English Canada's (59% in this run). The rest goes mostly to France (27% francophone), where English Canada's goes to the US and Britain (31% anglophone).
- **Theorists.** Bourdieu is at 26% in QC, 6% in CA_EN and 25% in FR; Chartier at 15 / 2 / 13; Le Goff at 13 / 2 / 12. On theorists Quebec reads like France.
- **Who reads whom.** At D25, none of the normalised asymmetries among the three differs from 0.

## Limits

- **Coverage drives some results.**
  - Brazil: thin, translation-dependent bibliographies (50 people) inflate the Brazilian ceiling and the reach of every list in Brazil. The normalised asymmetry and D25 reduce this but do not remove it.
  - France: 39% of csv theses have no graph key, and France has the lowest keyed share.
  - Germany: rests on 12% of its corpus works.
  - Quebec: 210 theses.
  - Weakest results: French and German. Brazilian results are reliable for the big translated names and less so for the tail.
- **Edited volumes are not on the keyed route.** *The Invention of Tradition* and *Les lieux de mémoire* are examples. This lowers Hobsbawm's and Nora's counts everywhere and changes which of their books leads. Other heavily cited edited volumes are probably affected the same way. This has not been audited.
- **Unjoined translations remain.** *Orientalismo* is one, and the Spanish Thompson essays are unkeyed. The name route is the check, but it pools namesakes under surname-initial keys. `works-nameroute.csv` keeps Thompson to his titles.
- **Duplicate work keys split counts.** *O poder simbólico*, *A história cultural*, *Comment on écrit l'histoire* and Adorno are examples. Only four person duplicates were folded.
- **Pick size is set by the smallest country.**
  - The six-country run (P = 172, D25 P = 116) and the Quebec run (P = 105) have much wider intervals than `main5`.
  - Ceilings rise with P, so overlap is comparable only within one run. The share of the ceiling is the comparable figure.
- **Career country is a hand code.**
  - The people.csv code has 99% agreement on a blind recode, but the same model coded both passes.
  - The 128 additions in `career-supplement.csv` come from my own knowledge, single-coded. "Hélène Paré" and "Strauss, A." are low confidence.
  - Anglophone, francophone and other are broad classes, and CA is treated as anglophone for countries other than Canada.
- **Who counts as a country.** "Country" is where the degree was awarded. Ottawa, McGill and Concordia count as English Canada, though Ottawa awards French-language theses.
- **What the intervals cover.** Intervals cover splitting and resampling. They do not cover matching error. Person keys are not all historians.

## Files

**Scripts** (run each in the foreground under `flock build/.heavy.lock`, with `ulimit -v 7000000` and DuckDB at 4 GB / 4 threads):

| script | does |
|---|---|
| `build_base.py` | writes `theses.parquet`, `hits.parquet`, `workhits.parquet` and `plabel.parquet` |
| `coverage.py` | coverage tables |
| `canon_intl.py` | the canon designs: `--tag --groups --mode full/d25` → `{tag}-overlap/lists/core/reach/home/overrep.csv`, `-meta.txt` |
| `works.py` | same author, different books, from the graph route |
| `works_nameroute.py` | name-route check of the flagged cases |
| `thompson_hobsbawm.py` and `th_corpus.py` | Thompson and Hobsbawm books by window, on the graph and name routes; title rules in `th_rules.py` |
| `names_candidates.py` and `names.py` | key resolution and reach of the named people (`names_keys.py`) |
| `make_tables.py` | builds `tables.md` |

**Hand-made inputs:**
- `merges.py`: the four folded person duplicates.
- `career-supplement.csv`: career countries for list members missing from people.csv.
