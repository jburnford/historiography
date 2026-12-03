# How the historiography changed, 2000–2025: a citation reading

2026-12-03. English-language doctoral theses (6,386) and English-language journal articles (about 34,000,
of which 30,838 sit in a constant panel of 44 journals present in every window). Five windows: 2000–04,
2005–09, 2010–14, 2015–19, 2020–25. Everything here is counted from who cites whom; no titles, subject
headings or keywords were used. Scripts and tables are beside this file.

## Method in brief

- **Citation share.** A citation is one (citing item, cited person) pair. Thesis share is a person's
  citations per 10,000 thesis citations in the window. Article share is the same, computed inside each
  panel journal and then averaged with every journal weighted equally. This matters: citation depth per
  article changes by journal and year, and without it economic history swamps 2020–25.
- **A field is built around a person.** For each cited person, their *citers* are the items citing them;
  their *companions* are the people most distinctively co-cited; their *field* is every item citing two
  or more of the top ten companions, whether or not it cites the person.
- **Cohesion** is how alike the citers' other citations are, against random items (1 = random). Low means
  cited from everywhere; high means one tight community. The median person with 60+ citers scores about 15.
  Foucault scores 4, E. P. Thompson 5.
- **Weight (hold)** is the share of the field that cites the person, and their rank in it.
  **Inside** is the share of the person's citers who sit in that field.

## 1. Has the canon held?

The names at the very top held. Their weight did not.

| | Theses | Articles |
|---|---|---|
| 2000–04 top 100 still in the 2020–25 top 100 | 23 | 32 |
| 2000–04 top 50 still in the 2020–25 top 50 | 14 | 16 |
| Share of all citations going to the 2000–04 top 100: then → now | 6.2% → 2.2% | 7.5% → 3.2% |
| Share going to the *current* top 100: then → now | 6.2% → 4.0% | 7.5% → 5.7% |
| Median birth year of the top 100: then → now | 1942 → 1946 | 1943 → 1952 |
| Top 100 born 1960 or later: then → now | 2 → 18 | 4 → 23 |
| Top 100 dead by the end of the window: then → now | 15 → 35 | 12 → 14 |

- **Turnover is real.** About three quarters of the 2000–04 top 100 have left it. Between neighbouring
  windows 55–70% carry over.
- **The canon is thinner.** Whatever the top 100 is in a given window, it takes a smaller share of
  citations than it did. In theses the share has been flat at about 4% since 2010.
- **The thesis canon ages; the article canon renews.** The thesis top 100 moved four birth-years in
  twenty years and its dead members rose from 15 to 35. The article top 100 moved nine birth-years.
- **The old frames lost half their weight.** Eleven names for class, gender and nation (Thompson,
  Hobsbawm, Joan Scott, Anderson, Gellner, Davis, Stone, Colley, Hunt, Davidoff, Catherine Hall) fell
  from 96 to 52 per 10,000 in theses and from 68 to 32 in articles.

Thesis share per 10,000, first and last window: Foucault 17.6 → 16.0; Benedict Anderson 16.0 → 11.2;
Hobsbawm 13.2 → 7.2; Joan Scott 12.7 → 5.7; E. P. Thompson 9.9 → 6.8; Said 9.9 → 7.4. Rising into the
same tier: James C. Scott 6.6 → 10.6; Stoler 2.2 → 7.9; Frederick Cooper 1.1 → 6.1. In articles the
falls are steeper: Foucault 19.9 → 9.5; Joan Scott 11.0 → 3.6; Anderson 8.5 → 3.1; Hobsbawm 8.7 → 2.7;
Thompson holds at 11.0 → 9.1.

So the impression from a top-citations chart is right about the head of the list and wrong about the
whole: the same dozen names sit on top, but they and the old canon together now account for a third to
a half of the citations they once did.

## 2. New fields: silos or reach?

Field share is the summed share of a hand-picked seed list (in `fields.json`). The seeds are my choice;
everything measured about them comes from the citations.

| Field | Theses, per 10,000 | Articles, per 10,000 | Panel journals with 2+ citing articles | Reading |
|---|---|---|---|---|
| Global / international / empire | 7.7 → 39.9 | 19.5 → 45.7 | 16 → 55 | Largest growth; loose and everywhere |
| Slavery's archive / Black studies | 1.7 → 23.8 | 2.2 → 24.3 | 6 → 36 | Fast growth; one theorist travels, core is tight |
| Settler colonial / Indigenous studies | 0.0 → 15.9 | 0.5 → 23.9 | 1 → 34 | From nothing; a field and a travelling concept |
| New history of capitalism | 1.1 → 21.5 | 0.4 → 10.7 | 1 → 32 | Thesis-heavy; article share peaked 2015–19 |
| Anthropocene / energy / more-than-human | 4.4 → 16.7 | 11.5 → 31.9 | 17 → 51 | Reaches well beyond environmental history |
| History of emotions | 6.6 → 16.7 | 13.0 → 12.2 | 14 → 30 | Tight; grows in theses, flat in articles |
| Neoliberalism / human rights | 3.3 → 12.6 | 15.6 → 12.9 | 13 → 25 | Grows in theses only |
| Carceral state | 0.6 → 9.9 | 0.1 → 7.2 | 0 → 4 | The clearest silo |
| Queer / sexuality | 16.0 → 16.5 | 12.6 → 13.8 | 17 → 17 | Mature, tight, flat |
| Environmental history (classic names) | 26.4 → 23.3 | 42.7 → 25.7 | 30 → 30 | Established field, slowly receding |
| Memory | 16.0 → 11.2 | 16.9 → 8.9 | 20 → 22 | Receding |
| Digital history | 3.3 → 4.7 | 3.2 → 8.6 | 5 → 26 | No field: 91% of citers cite one name only |

What the person-level measures add (2020–25 unless stated):

- **Travelling frames** (low cohesion, most citers outside their own field): Chakrabarty (cohesion 7,
  31% inside), Moyn (9, 34%), Conrad (9, 31%), Beckert (11, 37%), Hartman (12, 39%), Trouillot (11, 44%).
  Beckert and Moyn both loosened over time: Beckert's cohesion went from 19 to 11 between 2010–14 and
  2020–25.
- **Tight communities** (cohesion above 25, two thirds or more of citers inside):
  - Carceral state: Hinton 49, Gilmore 45, Heather Ann Thompson 44, Michelle Alexander 41.
  - Slavery's archive core: Camp 43, Smallwood 31, Brown 30.
  - Capitalism core: Phillips-Fein 42, Baptist 34.
  - Emotions core: Eustace 38, Scheer 29, Plamper 28.
  - Queer history core: D'Emilio 33, Kunzel 33, Chauncey 28.
- **Settler colonialism did both.** Wolfe's cohesion is 13 and half his citers are outside his field, yet
  inside it he is cited by 55% and ranks first. The Indigenous-studies theorists around him (Coulthard
  24, Simpson 22) are tight. Citers naming three or more of the seeds rose from none to 20%, so a field
  consolidated while the concept spread to 34 journals.
- **The pattern across fields:** each new field has one or two names that travel and a core that does
  not. Reach beyond the cluster is carried by a concept attached to one person (the Anthropocene,
  settler colonialism, the archive of slavery, global intellectual history), not by the field's
  monographs.
- **Emotions and queer history are the cases for the silo reading:** tight, with flat article share.
  Butler is the one bridge out of queer history (cohesion 8.5, thesis share 2.2 → 4.6).

## 3. Theory from outside history

A hand list of 105 theorists and social scientists from outside the discipline, grouped by birth cohort
(`theory.py`). A few names failed to resolve; see caveats.

| Cohort | Theses, per 10,000 | Articles, per 10,000 |
|---|---|---|
| Born before 1900 (Marx, Weber, Gramsci, Benjamin, Du Bois…) | 27.5 → 34.3 | 29.1 → 16.7 |
| Born 1900–1934 (Foucault, Bourdieu, Habermas, Geertz, Fanon…) | 57.8 → 64.7 | 81.9 → 37.9 |
| Born 1935–1949 (Anderson, Said, J. C. Scott, Latour, Stoler…) | 63.8 → 74.5 | 86.0 → 67.3 |
| Born 1950 or later (Butler, Mitchell, Hartman, Mbembe, Tuck…) | 18.2 → 52.1 | 26.6 → 60.1 |
| All | 167 → 226 | 224 → 182 |

- **New theory has taken hold.** The post-1950 cohort roughly tripled in theses and more than doubled in
  articles.
- **Theses add; articles replace.** In theses the older cohorts did not fall, so total theory citation
  rose by about a third. In articles the Foucault generation halved and the total fell by about a fifth.
- **Where it comes from:** Black studies (Hartman 0 → 4.2 in theses), anthropology (Stoler, Trouillot
  0 → 4.8, Tsing), Indigenous studies (Coulthard, Tuck, Linda Tuhiwai Smith), political ecology and, in
  the economic journals, economics (Acemoglu, Piketty).
- **What faded in articles:** Habermas 6.4 → 0.6, Geertz 6.3 → 0.7, Skocpol 11.0 → 2.9, Raymond
  Williams 4.9 → 0.5, Giddens, Elias. Latour rose and fell (4.8 → 12.4 → 6.6).
- **No new universal theorist.** The most cited post-1950 names in theses (Butler 4.6, Hartman 4.2,
  Mitchell 4.2) sit at about a quarter of Foucault's 16.0. New theory arrives attached to a field.

## Caveats

- **Journals.** The JSTOR set lacks the American Historical Review, Past & Present, the English
  Historical Review and the Canadian Historical Review. The panel is 44 specialist and regional
  journals; equal weighting gives small specialist journals (two on the history of economic thought)
  the same voice as large ones.
- **2000–04 is thin for theses** (329, against about 2,000 in each of the last two windows), and theses
  are mostly Canadian, British and American. Early thesis figures are noisy.
- **2020–25 article citations are shallower** in many humanities journals, because they rest on
  publisher deposits and not on parsed notes. Shares correct for depth but not for which citations are
  missing.
- **Only keyed people count,** and an article citation counts only if the cited work is already in the
  graph. Recent books are under-covered, which works against the newest authors.
- **Seed and theory lists are hand-made.** A few theory names did not resolve to the right key (Thomas
  Kuhn, Stuart Hall, Charles Taylor, Sylvia Wynter, Andreas Malm, Christina Sharpe) and two field seeds
  resolved wrongly (Jack Halberstam, Jan Eckel); their effect on the sums is small.
- **Duplicate person keys** split some people's citations and lower their shares.
- **Field measures use all English items,** not the balanced panel, with a floor of 30 citers per
  window; small early fields have no cohesion figure before 2010.

## Files

- `ego_fields.py` → `ego-windows.csv.gz` (per person and window: citers, cohesion, field size, hold,
  rank, inside), `companions.csv.gz` (top 25 companions), `items-by-window.csv`.
- `shares.py` → `person-window-share.csv.gz` (balanced article share, thesis share).
- `canon_held.py`, `field_trace.py` + `fields.json`, `theory.py`: the tables above.
