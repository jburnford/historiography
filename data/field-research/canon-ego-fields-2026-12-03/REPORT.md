# How the historiography changed, 2000–2025: a citation reading

2026-12-03, revised the same day after an outside review (changes listed at the end). English-language
doctoral theses (6,386: 329, 500, 1,466, 2,083 and 2,008 by window) and journal articles whose notes were
parsed from full text (19,981 in 42 journals: 3,896, 4,235, 4,571, 5,278 and 2,001). Windows: 2000–04,
2005–09, 2010–14, 2015–19, 2020–25. Everything is counted from who cites whom; no titles, subject
headings or keywords were used to form fields. A companion report with work-level counts, national
comparisons and depth-matched reach is in `../historiography-2000-2025/REPORT.md`.

**The last article window is really 2020–22.** Parsed notes run to 2022 (1,158 articles in 2020, 422 in
2021, 356 in 2022, 65 after). Treat 2015–19 as the last full article window.

## Method in brief

- **Citation share.** A citation is one (citing item, cited person) pair. Thesis share is a person's
  citations per 10,000 thesis citations in the window. Article share is the same, computed inside each
  panel journal and then averaged with every journal weighted equally.
- **Why parsed articles only.** Articles known only from publisher reference deposits carry about 8 keyed
  people each against about 20, and far fewer old works (12% of their citations are to works over 30
  years old, against 28%). They go from 25% of articles in 2000–04 to 71% in 2020–25. Mixing the two
  sources manufactures a fall in every older author. The first version of this report made that error.
- **A field is built around a person.** Their *citers* are the items citing them. Their *companions* are
  the 25 people ranked highest on (share of citers who also cite them) × log(lift over the whole window).
  Their *field* is every item citing two or more of the top ten companions, whether or not it cites the
  person.
- **Cohesion** is the mean pairwise cosine similarity of the citers' citation profiles (TF-IDF over cited
  people, the person removed), divided by the same for 3,000 random items. Low means cited from
  everywhere; high means one tight community. The median person with 60+ citers scores about 15.
- **Hold** is the share of the field citing the person, with their rank in it. **Inside** is the share of
  the person's citers who sit in that field.

## 1. Has the canon held?

Yes at the head of the list, and no further down. About 45% of the top 100 is replaced each decade, in
theses and articles alike. The top 100 as a whole is not losing its share of citations.

| Top 100 | Theses | Articles |
|---|---|---|
| 2010–14 list still in the top 100 in 2015–19, 2020–25 | 66, 55 | 65, 53 |
| 2000–04 list still in the top 100 in 2015–19, 2020–25 | (30, 22: unreliable) | 53, 39 |
| Share of citations to the 2010–14 list: 2010–14 → 2020–25 | 4.3% → 3.4% | 5.2% → 4.3% |
| Share of citations to the *current* list, by window | 6.2, 5.0, 4.3, 3.9, 4.0% | 5.7, 5.3, 5.2, 5.0, 5.4% |
| Median birth year of the list, 2000–04 → 2020–25 | 1942 → 1946 | 1936 → 1946 |
| Members born 1960 or later, 2000–04 → 2020–25 | 2 → 18 | 0 → 7 |
| Members dead by the end of the window | 16 → 35 | 19 → 30 |

- **Both canons are ageing.** Over twenty years the median birth year moved four years in theses and ten
  in articles. A canon of constant age would have moved twenty.
- **Concentration is flat.** In articles the current top 100 takes 5–6% of citations throughout. In
  theses it has been about 4% since 2010; the higher early figures come from a small sample with half as
  many identified people per thesis (55 against 103).
- **The 2000–04 thesis list cannot carry a turnover claim.** Two random samples of 329 theses from
  2020–25 share only 55 of their top 100 names, so most of the apparent loss from that list is sampling.
- **The old frames lost ground in articles; in theses they mostly held.** Eleven names for class,
  gender and nation (E. P. Thompson, Eric Hobsbawm, Joan Scott, Benedict Anderson, Ernest Gellner,
  Natalie Zemon Davis, Lawrence Stone, Linda Colley, Lynn Hunt, Leonore Davidoff, Catherine Hall).
  Their share of citations fell in both genres (theses 96, 80, 64, 51, 52 per 10,000; articles 77, 57,
  56, 46, 43), but in theses most of that fall is longer recovered bibliographies: identified people
  per thesis went 55, 82, 100, 105, 103. The share of theses citing at least one of the eleven was 27,
  34, 37, 33, 34%, and the mean number cited per thesis 0.53, 0.65, 0.64, 0.53, 0.54. So there is no
  decline from 2000–04, and a modest one from 2010–14 (when depth is constant). In articles depth is
  steady (19–21 people) and the fall is real: articles citing at least one went 10.6, 8.5, 9.4, 8.1,
  7.3%. (Corrected 2026-12-03 after review; the first wording read the thesis share as declining use.)

**Reading the thesis shares below:** a per-citation share falls when bibliographies lengthen, even if
as many theses cite the person. Share of theses citing, 2000–04 → 2020–25: Thompson 5.5 → 7.0%;
Hobsbawm 7.3 → 7.4%; Joan Scott 7.0 → 5.9%; Anderson 8.8 → 11.6% (peak 17.2% in 2010–14).

Thesis share per 10,000, 2000–04 → 2020–25: Foucault 17.6 → 16.0; Anderson 16.0 → 11.2; Hobsbawm
13.2 → 7.2; Joan Scott 12.7 → 5.7; Thompson 9.9 → 6.8; Said 9.9 → 7.4; James C. Scott 6.6 → 10.6;
Ann Laura Stoler 2.2 → 7.9; Frederick Cooper 1.1 → 6.1. Article share, 2000–04 → 2010–14 → 2020–22:
Foucault 18.6 → 17.3 → 16.4; Thompson 12.5 → 13.1 → 8.6; Anderson 10.3 → 9.8 → 4.7; James C. Scott
9.8 → 12.9 → 20.2; Stoler 3.0 → 6.2 → 13.9. Foucault holds in both; the first version's "halved in
articles" was the deposit artefact.

## 2. New fields: silos or reach?

Field share is the summed share of a hand-picked seed list (`fields.json`; seed counts in brackets, so
compare a row with itself over time, not rows with each other). Lists of people who broke through after
2005 must start near zero, and a list of classic names can only hold or recede; the question the table
answers is how far each travelled. Journal spread is out of the 42 panel journals and compares full
windows only.

| Field (seeds) | Theses per 10,000, 2000–04 → 2020–25 | Articles per 10,000, 2000–04 → 2015–19 → 2020–22 | Panel journals with 2+ citing articles, 2000–04 → 2015–19 |
|---|---|---|---|
| Global / international / empire (14) | 7.7 → 39.9 | 15.2 → 57.3 → 59.3 | 13 → 37 |
| Slavery's archive / Black studies (10) | 1.7 → 23.8 | 2.4 → 13.4 → 27.4 | 5 → 19 |
| New history of capitalism (13) | 1.7 → 23.1 | 0.8 → 17.9 → 23.6 | 0 → 19 |
| Anthropocene / energy / more-than-human (11) | 4.4 → 16.7 | 8.0 → 22.7 → 31.0 | 14 → 28 |
| Settler colonial / Indigenous studies (10) | 0.0 → 15.9 | 0.7 → 8.1 → 16.3 | 1 → 13 |
| History of emotions (11) | 6.6 → 16.7 | 8.1 → 13.2 → 10.2 | 11 → 20 |
| Carceral state (9) | 0.6 → 11.7 | 0.1 → 7.2 → 7.6 | 0 → 6 |
| Neoliberalism (7) | 3.3 → 10.0 | 4.6 → 9.3 → 10.4 | 5 → 21 |
| Human rights (8) | 6.6 → 8.6 | 5.8 → 9.3 → 7.4 | 10 → 17 |
| Queer / sexuality (14) | 14.9 → 16.4 | 12.6 → 18.1 → 15.7 | 14 → 18 |
| Environmental history, classic names (7) | 26.4 → 23.3 | 44.2 → 32.0 → 32.1 | 23 → 25 |
| Memory (8) | 16.0 → 11.2 | 30.4 → 22.9 → 16.8 | 17 → 23 |
| Digital history (7) | 3.3 → 4.7 | 4.2 → 10.4 → 8.3 | 4 → 18 |

Person-level measures, 2020–25, pooled theses and articles (cohesion; citers; inside; hold and rank):

| | Cohesion | Citers | Inside | Hold, rank |
|---|---|---|---|---|
| Dipesh Chakrabarty | 7 | 182 | 31% | 20%, 9th |
| Samuel Moyn | 9 | 96 | 34% | 38%, 3rd |
| Sven Beckert | 11 | 156 | 37% | 44%, 2nd |
| Saidiya Hartman | 12 | 150 | 39% | 46%, 4th |
| Patrick Wolfe | 13 | 150 | 48% | 55%, 1st |
| William Reddy | 23 | 72 | 71% | 67%, 2nd |
| George Chauncey | 28 | 43 | 58% | 39%, 5th |
| Edward Baptist | 34 | 44 | 91% | 26%, 8th |
| Elizabeth Hinton | 49 | 43 | 84% | 43%, 5th |

- **Each new field has one or two names that travel and a core that does not.** Chakrabarty, Moyn and
  Beckert are cited from many directions; Baptist, Hinton and the emotions and queer-history cores are
  cited by readers who share most of their other reading.
- **Settler colonialism did both.** Wolfe leads his own field (55% cite him) while half his citers are
  outside it. The Indigenous-studies theorists beside him are tight (Glen Coulthard 24, Audra Simpson 22).
- **The newest fields are no longer rising faster in theses than articles.** Capitalism, slavery's
  archive and settler colonialism all kept growing in articles to 2020–22.
- **Emotions and queer history are the cases for the silo reading:** tight cores and roughly flat
  article share, though both reach 18–20 journals.
- **The carceral state is narrow in this panel,** but the panel has few modern US journals, so its six
  journals are weak evidence of a silo. Its citers' reading is the most alike of any field here.
- **Small tight fields score high partly because they are small.** Read cohesion with the citer count.

**Does pooling theses and articles distort cohesion?** Partly. Computed separately for 2015–19, the
order survives inside articles (Foucault 3, Thompson 4, Moyn 7, Chakrabarty 8, Beckert 10, Reddy 14,
Wolfe 17, Walter Johnson 20, Chauncey 29) but is compressed inside theses, where long bibliographies
make everyone's citers look alike (Foucault 2, Beckert 4, Reddy 4, Wolfe 7, Chauncey 7). Hartman scored
tight in 2015–19 articles on 13 citers; her travelling-frame status rests on 2020–25 only.

## 3. Theory from outside history

A hand list of 102 theorists and social scientists from outside the discipline, by birth cohort
(`theory.py`). The cut at 1945 puts Stoler, Trouillot and Latour with the cohort whose reception in
history is recent.

| Cohort | Theses per 10,000, 2000–04 → 2020–25 | Articles per 10,000, 2000–04 → 2015–19 → 2020–22 |
|---|---|---|
| Born before 1900 (Marx, Weber, Gramsci, Benjamin, Du Bois…) | 27.5 → 34.3 | 37.0 → 25.7 → 32.2 |
| Born 1900–1934 (Foucault, Bourdieu, Habermas, Geertz, Fanon, Kuhn…) | 67.7 → 74.0 | 90.6 → 77.7 → 62.1 |
| Born 1935–1944 (Anderson, Said, James C. Scott, Harvey, Haraway…) | 45.1 → 49.9 | 47.8 → 49.2 → 57.4 |
| Born 1945 or later (Latour, Stoler, Trouillot, Butler, Hartman, Mbembe…) | 32.5 → 75.6 | 38.5 → 77.1 → 90.3 |
| All | 173 → 234 | 214 → 230 → 242 |

- **New theory took hold, and it was added, not swapped in.** The youngest cohort more than doubled in
  both genres. Total theory citation rose by a third in theses and about a tenth in articles.
- **Only the Foucault generation lost ground, and only in articles:** down 14% to 2015–19. Inside it
  Foucault held; the losses are Habermas (6.7 → 3.8 by 2010–14), Geertz and Raymond Williams. Their
  further drop in 2020–22 rests on a thin window.
- **Sources of the new theory:** anthropology (Stoler, Trouillot, Anna Tsing), Black studies (Hartman
  0 → 4.2 in theses), Indigenous studies (Coulthard, Eve Tuck, Linda Tuhiwai Smith), science studies
  (Latour), political ecology, and economics in the economic journals (Acemoglu, Piketty).
- **No new Foucault, but one near-universal reference grew:** James C. Scott, 10.6 in theses and 20.2
  in articles. Among the post-1945 cohort Stoler leads (7.9 and 13.9); Butler, Hartman, Timothy Mitchell
  and Trouillot sit near 4–5 in theses against Foucault's 16.

## Reading the three together

Theses are written for committees over five to seven years and carry long literature reviews, so they
add new reading on top of old and register a new field later and longer. That fits the thesis top 100
being younger in its newest members (18 born after 1960 against 7 in articles) while keeping its dead.
The discipline's shared references are few and stable (Foucault, James C. Scott, Anderson, Thompson);
below them a set of travelling concepts, each tied to one name, connects specialised literatures that
otherwise share little reading.

## Caveats

- **Journals.** The set lacks the American Historical Review, Past & Present, the English Historical
  Review and the Canadian Historical Review, where discipline-wide references would show most. The 42
  panel journals are specialist and regional: roughly eight on economic history, science, medicine and
  technology; seven British, Irish, European or imperial; six American; three African; three
  environmental and agricultural; two Canadian; the rest thematic or general. Each has an equal vote.
- **Thesis mix changed and is not reweighted.** 2000–04: Canada 130, Britain 120, US 79. 2020–25:
  Canada 351, Britain 757, US 900. Growth in US-centred fields (capitalism, carceral state) partly
  reflects that. The companion report weights the three countries equally and finds similar thesis
  canon figures.
- **2000–04 theses are thin** (329; some field shares there rest on one to three citations).
- **Only keyed people count,** an article citation counts only if the cited work is in the graph, and
  recent books are under-covered. This works against the newest authors in both genres.
- **Seed and theory lists are mine.** Three seeds did not resolve (Paul Crutzen, Christina Sharpe,
  Daniel Stedman Jones) and Sylvia Wynter is absent from the graph.
- **Field measures (cohesion, hold, inside) use all English items,** including deposit-only articles,
  with a floor of 30 citers per window; shares and journal counts use parsed articles only.
- **Duplicate person keys** split some people's citations.

## Changes after review (2026-12-03)

- Article series rebuilt on parsed articles only; this reversed three first-version claims (Foucault
  halving in articles, the article canon thinning and renewing, articles replacing old theory).
- Journal spread restricted to the panel (the first version counted all journals, giving impossible
  figures above the panel size) and reported for full windows only.
- Canon turnover re-based on 2010–14 after a split-sample check showed the 2000–04 thesis list is too
  noisy.
- Mis-resolved names fixed (Stuart Hall, Thomas Kuhn, Charles Taylor, Andreas Malm, Jack Halberstam,
  Jan Eckel, Kelly Lytle Hernández, Paul Ricœur); neoliberalism and human rights split; theory cohorts
  re-cut at 1945; seed counts, citer counts and hold/rank added; cohesion checked within each genre.

## Files

`ego_fields.py` → `ego-windows.csv.gz`, `companions.csv.gz`, `items-by-window.csv`. `shares.py` →
`person-window-share.csv.gz`. `canon_held.py`, `field_trace.py` + `fields.json`, `theory.py`,
`cohesion_by_kind.py`: the tables above.
