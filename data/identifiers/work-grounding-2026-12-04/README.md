# Grounding cited works at the work level (proposal, 2026-12-04)

**Status: proposal only.** Nothing here touches the key log, `data/keys` or `build/graph`. Nothing was written to Wikidata. Nothing is committed.

## What this is for

Today a cited book in the graph is a *key* that usually stands for one catalogue record or a small group of them (an LC control number or a DOI). This round asks a different question: **which of those keys are the same work?** A work here means the book or article as an intellectual object: *Surveiller et punir* in 1975, its English translation *Discipline and Punish*, its Portuguese translation *Vigiar e punir*, and every reprint, all counted once. A work-level identity helps in two ways:

- **Namesakes.** If a key is attached to a public work record whose author is somebody else, the credit is wrong.
- **Real impact.** A work's reach should be the number of different theses that cite it in any edition or language, not the reach of whichever key happens to be biggest.

The public identifier for a work is a **Wikidata work item** (a QID such as Q334370 for *Surveiller et punir*). Where Wikidata has none, the cluster gets a local id (`wc-…`).

## Two runs

1. **Pilot: the 300 person keys with the widest thesis reach** (all countries). 294 of 300 have a Wikidata QID and 299 an LC name authority. Their works sit on 7,454 thesis-cited keys, which carry 116,298 of the 1,369,372 thesis citation links in the graph (8.5%). All seven kinds of evidence were used. Files have no suffix (`work-clusters.csv`, …).
2. **Scale-up: the 3,000 person keys with the widest thesis reach.** 2,771 of 3,000 have a QID. Their works sit on 42,262 thesis-cited keys, which carry 348,046 of 1,369,372 thesis citation links (25.4%). **Only the evidence that scored 95% or better on the pilot check was used to join keys**: links the graph already records as `same_work`, Wikidata identifier matches, and Wikidata title matches. Everything else went into `candidates-unverified-3000.csv` (309 links). Files carry the suffix `-3000`. The pipeline is the same one used for the pilot (see "Changes made after the pilot check" below for the two bug fixes).

## Headline numbers

| | 300 people | 3,000 people |
|---|---|---|
| Work clusters | 7,294 | 42,026 |
| Clusters that gather 2 or more of our keys | 139 | 210 |
| Clusters with a Wikidata work QID | 952 of 7,294 (13%) | 4,227 of 42,026 (10%) |
| Clusters with **no** public work identifier | 6,342 of 7,294 | 37,799 of 42,026 (90%) |
| Thesis citation links landing on a cluster with a QID | 43,563 of 116,298 links on these people's works (37%) | 80,419 of 348,046 (23%) |
| The same, as a share of **all** thesis citation links | 43,563 of 1,369,372 (3.2%) | 80,419 of 1,369,372 (5.9%) |
| Thesis citation links landing on a cluster with a QID **or** at least two member keys | 48,409 of 1,369,372 (3.5%) | 81,241 of 1,369,372 (5.9%) |

Most clusters have one member key. That is not a failure of the method: **the graph has already gathered most translations of the famous books onto one key** (earlier rounds, `cited-works-translations-2026-11-11`). *Discipline and Punish* (703 theses) was folded into *Surveiller et punir* then, which is why it now shows as one key with 790 theses. This round mainly adds the public work identifier and catches the remaining splits.

### Wikidata coverage by rank band (3,000-person run)

| Rank band | People | People with a QID | …of whom Wikidata lists at least one work they wrote | Clusters | Clusters with a work QID | Thesis citation links on these people's works | …landing on a cluster with a QID |
|---|---|---|---|---|---|---|---|
| 1–300 | 300 | 294 | 242 | 7,381 | 959 (13%) | 116,298 | 42,859 (37%) |
| 301–1,000 | 700 | 659 | 420 | 10,997 | 1,195 (11%) | 93,818 | 18,544 (20%) |
| 1,001–3,000 | 2,000 | 1,818 | 1,043 | 23,643 | 2,073 (9%) | 137,910 | 19,016 (14%) |

A cluster is put in the band of the best-ranked person credited with it. Five clusters had no credited person in the 3,000 (keys pulled in only through `same_work`). Coverage falls steadily with rank: below the top 1,000, roughly half of the people who have a QID have no work of theirs in Wikidata at all.

## Worked examples

- **Foucault, *Histoire de la folie*.** Three keys become one cluster (Q2335578): w-204972 *Folie et déraison* (1961, 37 theses), w-204980 the 1972 Gallimard edition (19), w-204991 *Madness and Civilization* (105). Counting distinct theses across all three gives **154**, against 105 for the largest key. Matched by Wikidata title in French and English.
- **Foucault, *Naissance de la biopolitique*.** w-205000 (34 theses) and w-601 *The Birth of Biopolitics* (76) join under Q19892164: **108 distinct theses** against 76.
- **Certeau, *L'Invention du quotidien*.** The French key and w-453 *The Practice of Everyday Life* join under Q7757995: **511 distinct theses** against 357 for the larger key. This is the biggest gain in the pilot.
- **"Microfísica do poder".** `corpus:W:foucault|microfisica do poder` and w-1188539 are each cited by 255 theses, and they are **the same 255 theses**: the citation is routed twice (one row `thesis`, one row `thesis-matched`). Counting distinct theses gives 255, not 510, so person reach was never inflated. Edge counts are doubled, though. Both keys are in one cluster (Wikidata Q111704273, a Brazilian compilation with no single French original).
- **"The Foucault effect" (w-1142716, 49 theses)** is listed as a mis-credit, class (a): a book edited by others, about Foucault, containing two of his lectures. ***Foucault: a critical reader*** (w-1162727, 7 theses) is also class (a): it matches Wikidata items about Foucault.
- **Year.** w-205024 *Surveiller et punir* has `first_year` 1967 (basis `thesis-printed`). The cluster says 1975 from the Wikidata work item. It is listed in `year-defects.csv`.

## The ten works whose reach changes most when editions are gathered

3,000-person run, validated evidence only. "Before" = the largest single key; "after" = distinct theses citing any member key. Counts are over all 13,728 citing theses in the graph.

| Work (Wikidata) | Before | After |
|---|---|---|
| Certeau, *L'Invention du quotidien* (Q7757995) | 357 | 511 |
| Smith, *Wealth of Nations* (Q233562) | 180 | 226 |
| Elias, *Die höfische Gesellschaft* (Q113015679) | 106 | 170 |
| Hobsbawm, *The Age of Revolution* (Q7712866) | 105 | 155 |
| Foucault, *Histoire de la folie* (Q2335578) | 105 | 154 |
| Foucault, *Naissance de la biopolitique* (Q19892164) | 76 | 108 |
| Huizinga, *Herfsttij der Middeleeuwen* (Q2599259) | 44 | 86 |
| Mbembe, *Politiques de l'inimitié* (Q111015520) | 33 | 63 |
| Montaigne, *Essais* (Q624852) | 22 | 44 |
| Durkheim, *Les règles de la méthode sociologique* (Q588341) | 32 | 53 |

One cluster with a bigger jump has been left out because it is wrong: Shakespeare, 23 plays joined through one Wikidata collected-works item (wc-3000-01235, 7 to 47 theses). In the pilot run, which used all the evidence, Mauss's *Essai sur le don* (115 to 184) and Adorno and Horkheimer's *Dialektik der Aufklärung* (103 to 150) also gather. Those joins rest on graph `edition_of` or LC uniform-title links, so they are not in the 3,000-person run.

In the English-language top 100 (`top-works-by-window-3000.csv`), gathering changes the count for only 4 of the 100 works (*The Middle Ground* 222 to 223, *Silencing the Past* 185 to 186, *L'Invention du quotidien* 139 to 144, *Wealth of Nations* 99 to 136). The list was already close to work level.

## Mis-credits (task 2)

Every work credited to each person was tested against four classes. The full list, with the reason for each row, is in `miscredits.csv` and `miscredits-3000.csv`.

| Class | Meaning | Rows (3,000 run) | People affected | How it was tested | Hand check |
|---|---|---|---|---|---|
| a | Work **about** the person, or edited by others in their name | 33 | 28 | Title matches a Wikidata item whose main subject is the person; or the title names the person in an "about" form (companion, essays on, interview with, after, in honour of …) and there is no LC heading or Wikidata authorship for them | top 15 rows read: right, apart from interview pieces, which are borderline |
| a? | Title names the person, with no LC record at all | 70 | 66 | Not counted as a mis-credit; listed only | not checked |
| b | LC main heading, or the Wikidata item matched by LCCN, names **another author** | 137 | 114 | LC 2016 records already on disk; Wikidata exact-LCCN lookup | **9 of 20** random rows are real mis-credits (namesake, editor of someone else's text, book about); 8 of 20 are genuine co-authorship where the graph does not credit the first author; 3 of 20 are the same person under another name form. **Not used to change reach.** |
| c | Multi-author forum piece (4 or more credited people, or a forum, roundtable or symposium title) | 483 | 386 | graph credits and title words | not checked; these are real contributions, so they are not removed |
| d | Edited volume or edition where the person is **editor, not author** | 1,039 | 696 | role already in the graph (`volume-editor`, `edition-editor` …) or LC relator "editor" | 20 of 20 random rows are edited volumes (one, "Total War", is uncertain) |

**Reach before and after** (`person-reach*.csv`). "After" removes classes a and d only. A second column, `theses_after_also_removing_b_c`, removes b and c as well, for comparison.

- Pilot: reach falls for **80 of 300 people**, 976 person–thesis links in total. **The top 20 names and their order do not change.** The largest falls are for editors of much-cited collections. Lynn Hunt goes from 393 to 254 theses (*The New Cultural History*, 148 theses, which she edited). Michael Braddick goes from 169 to 104, Angela de Castro Gomes from 381 to 324 and Marieta de Moraes Ferreira from 197 to 141. Foucault goes from 2,128 to 2,109. Bourdieu goes from 1,556 to 1,551.
- 3,000-person run: reach falls for **641 of 3,000 people**. The largest falls are again editors: Maria de Fátima Gouvêa (136 to 46), Wm. Roger Louis (131 to 65), Graça Salgado (64 to 0, because every cited work is an edited volume).

## Year defects (task 3)

`year-defects.csv` lists 115 keys (pilot) and `year-defects-3000.csv` lists 375 keys (3,000 run). These are keys whose `first_year` differs by more than two years from the cluster's first publication year. The 375 keys are cited by 7,598 thesis citations. **Read this list as disagreements, not as errors.** Which side is wrong depends on where the cluster's year came from:

- **159 of 375**: the cluster year comes from the earliest record LC holds, and our year is earlier. Here the LC side is usually the wrong one. The 2016 LC file often lacks the first edition. Examples: *Raízes do Brasil* 1936 is right, not LC's 1948; *Esprit des lois* 1748 is right, not 1867.
- **216 of 375**: the cluster year is a Wikidata publication date (186 from the work item, 30 from an edition item). In the 12 most-cited cases I read, our year was wrong 9 times: *Surveiller et punir* (1967 should be 1975), *Vergangene Zukunft* (1965 should be 1979), *Along the Archival Grain* (1974 should be 2009), *The Machiavellian Moment* (1957 should be 1975), *Les formes élémentaires* (1965 should be 1912), *The Age of Capital* (1962 should be 1975), the *Kunstwerk* essay (1963 should be 1936), *The Columbian Exchange* (1942 should be 1972), *On War* (1873 should be 1832). Wikidata was wrong once: *Das Passagen-Werk* was first published in 1982, not 1939. One case is a matter of judgment: *Die protestantische Ethik* (1905 essay against the 1920 book).

Most of our wrong years come from the `thesis-printed` basis, which takes the year printed in a thesis bibliography, and from `lc-reprint-008`.

## Top works by window and by country (task 4)

`top-works-by-window-3000.csv` covers the 100 clusters with the widest reach in English-language theses (US, GB, and Canada outside Quebec). `top-works-by-country-3000.csv` covers the 100 clusters with the widest reach in all theses, by country group. The pilot versions have no suffix.

**Denominators.** Only theses with 10 or more keyed citations (citations to a `w-` key) count, in both the numerator and the denominator. Bibliography capture differs a great deal by country and by period, so shares are comparable only within one column.

- English-language theses with 10 or more keyed citations: 2000–09 **696**, 2010–14 **1,432**, 2015–19 **2,046**, 2020–25 **1,952**. Another 737 are outside these windows or undated.
- All theses with 10 or more keyed citations, by country group: EN **6,863**, BR **2,313**, FR **957** (France only; Quebec theses are in "other"), DE **400**, other **1,151**. That is 11,684 of the 13,728 theses with citations.

Example: *Imagined Communities* is cited by 103 of 696 English-language theses in 2000–09 (14.8%) and by 225 of 1,952 in 2020–25 (11.5%). *Surveiller et punir* goes from 39 of 696 (5.6%) to 137 of 1,952 (7.0%).

**Warning.** Row 6 of the English table and row 7 of the country table say "Le souci de soi". That is wrong: the cluster is Foucault's *Histoire de la sexualité* (vol. 1, key w-204981). The LCCN on our key (77468198) is attached in Wikidata to an edition item that Wikidata files under *Le souci de soi* (vol. 3). So the members and counts are right, but the QID, the title and the year (1984, should be 1976) are wrong. This is one of the failures the identifier check predicts (about 1 in 25 links).

## Checking the clusters (task 5)

### Sample 1: the pilot (people ranked 1–300)

150 member links were drawn at random (seed 20261204), 26 per evidence type (all 20 for `graph-same_work`). Each was judged against the LC 2016 record(s) and the Wikidata item facts shown side by side (`validation-sample.csv`; verdicts in `validation-verdicts-300.json`).

| Evidence | Correct | Share | Failures |
|---|---|---|---|
| graph `same_work` | 20 of 20 | 100% | none |
| Wikidata title match | 25 of 25 (1 unsure) | 100% | none (unsure: a key typed "article" matched to a book edition) |
| Wikidata identifier match | 25 of 26 | 96% | a DOI on Kuhn's *Essential Tension* belongs to a 1981 book review in Wikidata |
| graph `edition_of` | 24 of 26 | 92% | Locke *Two tracts* joined with *Two treatises*; the *Many-Headed Hydra* book (2000) joined with the 1990 article |
| same title, same person | 24 of 26 | 92% | two different Du Bois anthologies, because the title is cut at "W.E.B."; two different Dosse books on Ricoeur |
| LC uniform title | 22 of 26 | 85% | Aristotle *Politics* with the *Constitution of Athens*; Hegel *Philosophy of Mind* with *Philosophy of Nature*; Hegel lectures on the philosophy of history with lectures on the history of philosophy; Lévi-Strauss conversations of 1969 and 1988 pooled on one key |

Four identifier links that the title guard **rejected** were also checked. Two rejections were right. Two were wrong: Maier's "Consigning the twentieth century", where the key title carries the byline, and *Centrist Liberalism Triumphant*, which is *Modern World-System IV*.

### Sample 2: people ranked 301–3,000 (validated evidence only)

150 links were drawn at random (seed 20261205), 50 per type (`validation-sample-3000.csv`; verdicts in `validation-verdicts-3000-from301.json`).

| Evidence | Correct | Share | By band |
|---|---|---|---|
| graph `same_work` | 50 of 50 | 100% | 301–1,000: 13/13; 1,001–3,000: 35/35; 2 links also touch a top-300 key |
| Wikidata identifier match | 49 of 49 (1 unsure) | 100% | 15/15; 33/33 (1 unsure); 1/1 |
| Wikidata title match | 45 of 49 (1 unsure) | **92%** | 301–1,000: 14/17; 1,001–3,000: 30/31 (1 unsure); 1/1 |

The Wikidata title failures were: *The C.L.R. James Reader* joined with *C.L.R. James's Caribbean*, and *FDR and Foreign Affairs* joined with one 1940 letter. In both, the title was cut at the initials, the same bug as the Du Bois case. Two more failures matched a book to a Wikidata item that is really a journal review (Adas) or the author's doctoral thesis (Rodney). The unsure cases are a combined Dickens volume and one volume group of Toynbee's *A Study of History*.

**So Wikidata title matching falls below the 95% bar on less famous authors** (45 of 49), and 70 of 74 over both samples (94.6%). As instructed, the 3,000-person run still uses it, because it passed on the pilot. Two fixes are below.

### Twenty famous works chosen before looking (`famous-works-blind.txt`, `famous-works-check*.csv`)

Results for the 3,000-person run:

- **Complete: 17 of 20.** *Surveiller et punir*, *Imagined Communities*, *The Making of the English Working Class*, *Orientalism*, *La distinction*, *Strukturwandel*, *Apologie pour l'histoire*, *Weapons of the Weak*, *Gender Trouble*, *Provincializing Europe*, *Il formaggio e i vermi*, *Storia e memoria*, *L'invention du quotidien*, *Über den Prozess der Zivilisation*, *The Age of Extremes*, *Les damnés de la terre*, *The Origins of Totalitarianism*. For *Provincializing Europe* and Elias, the check script flagged extra keys. These are a later article ("In Defense of Provincializing Europe") and a different book (*Quest for Excitement*, whose subtitle mentions the civilizing process), so they rightly sit apart.
- **Incomplete: 2.**
  - Braudel, *La Méditerranée*: w-242040 "méditeranéen" (misspelled, 8 theses) is left out.
  - Geertz, *The Interpretation of Cultures*: w-1188530 *A interpretação das culturas* (5 theses) is left out in the 3,000 run. It was joined in the pilot through `edition_of`, an evidence type the 3,000 run excludes.
- **Wrong identity: 1.** *Histoire de la sexualité* vol. 1 has the wrong QID (see the warning above), though its members are right.

All 20 except *Storia e memoria* have a Wikidata work QID.

## Second public route (task 6)

**Open Library works.** I hand-tested 30 book clusters (`openlibrary-hand-test-3000.csv`): 10 with a QID, 10 without, and 10 drawn at random from rank 1,000 down. The test went by exact LCCN or ISBN only, from edition to its Open Library work.

- **28 of 30 reached an Open Library work.** The two misses are Brazilian compilations with no LCCN or ISBN on our keys (*A história cultural*, *O poder simbólico*).
- Of the 20 clusters without a Wikidata QID, 18 got an Open Library work id.
- Open Library works often gather translations. *Surveiller et punir* covers 30 editions in 5 languages, *Orientalism* 34 editions in 10, *Apologie pour l'histoire* 53. But they also split. *L'Invention du quotidien* falls into two Open Library works. *Das Kapital* falls into three. Elsewhere the English edition stands alone, as with *Making of the English Working Class*, where only English editions were listed.

So Open Library could give a public work id to most clusters that Wikidata lacks, but those ids would need the same checking.

**LC name-title authorities and VIAF works.** Not tested. LC name-title authority records, and the uniform titles in the 2016 MARC file already used by the LC clusters, cover many classic works. VIAF's work clusters could not be assessed without new harvesting, so this is unverified.

## What to do next to cover the whole graph

1. **Fix two matching bugs before any wider run.** First, stop cutting titles at a full stop after initials ("W.E.B.", "C.L.R.", "Franklin D."): this caused 3 of the 6 Wikidata-title or same-title failures. Second, refuse a Wikidata title match when the item is typed as a scholarly article, review or thesis and our key is a book (2 failures). Then redraw a 150-link check.
2. **Handle multi-volume works and collected editions.** Add a guard for Wikidata items whose LCCN belongs to a multi-volume set (*Histoire de la sexualité*). Do not let one collected-works item join separate works (the Shakespeare cluster).
3. **Extend the Wikidata fetch to every person key with a QID.** This takes batched requests: the 3,000-person fetch took about 125 item-list requests (20 people each) and about 190 property requests. Leave the low-precision evidence types (LC uniform title, graph `edition_of`, same title for the same person) as a review queue, not automatic joins. Together they are 309 candidate links in the 3,000 run.
4. **Use Open Library work ids (by identifier only) as a second public route** for books Wikidata lacks, with its own precision check.
5. **For the year field**, prefer the Wikidata work date over `thesis-printed` and `lc-reprint-008`. Never let "earliest LC record" override an earlier year.
6. **Turn class b mis-credits into a review list, not a rule.** About half are co-authors the graph does not credit; adding the missing co-author credit would fix those.

## What is not verified

- **Mis-credit classes.** Only b and d were sampled (20 rows each). Classes a, a? and c were read only at the top of each list.
- **Original language** is the Wikidata language of the work. Failing that it is the LC language, and failing that a guess from title words. The member relation (original, translation, later edition, duplicate key) follows from it. Neither was checked against a sample.
- **Wikidata QID conflicts.** 233 clusters (3,000 run; 50 in the pilot) touch two or more Wikidata work items. One was chosen by a fixed rule: an item that has editions first, then non-edition items, then the earliest date. These were not reviewed. Some are true duplicates in Wikidata; others are over-merges.
- **Coverage of Wikidata P50.** Wikidata only knows the works someone has attached to an author. For 1,066 of the 2,771 people with a QID, Wikidata lists nothing they wrote. Clusters without a QID are not therefore unknown works.
- **Wikidata identifier lookup by LCCN** (an exact identifier, not a search) found Wikidata items for 676 of 29,590 LCCNs on these keys. Wikidata seldom records LCCNs for books, so most identifier matches come from ISBNs and DOIs on the items fetched by author.
- **Small samples.** 26 or 50 links per evidence type give rough precision. 25 of 26 and 26 of 26 cannot be told apart reliably.
- **Theses outside 2000–2025, and theses with fewer than 10 keyed citations,** are left out of the window and country tables.

## Changes made after the pilot check

1. **LC heading name match (mis-credits only).** The first version flagged Hobsbawm, Lévi-Strauss, O'Malley and other headings such as "Hobsbawm, E. J. (Eric J.)" as other authors. The rule now asks whether the heading's surname words occur in the person label and whether a given-name initial agrees.
2. **Reach after.** The headline "after" now removes only classes a and d, since class b proved to be mostly co-authorship.
3. **Two robustness fixes with no effect on the pilot clusters.** Wikidata "unknown value" items are skipped, and cluster numbering is deterministic (run with `PYTHONHASHSEED=0`).

The clustering itself, the evidence types and the title rules are unchanged from the pilot check.

## Files

| File | What it holds |
|---|---|
| `work-clusters*.csv` | One row per cluster: Wikidata work QID (if any), any conflicting QIDs, original title and language, first year with its basis, people, number of member keys, theses over all members, largest member key and its theses |
| `cluster-members*.csv` | One row per key: cluster, label, kind, catalogue year, language and its basis, relation (original, translation, later edition, duplicate key, only member), evidence types and details, credited people, theses |
| `candidates-unverified-3000.csv` | Links of the lower-precision types not used in the 3,000 run |
| `miscredits*.csv`, `person-reach*.csv` | Task 2 and the reach before and after |
| `year-defects*.csv` | Task 3 |
| `top-works-by-window*.csv`, `top-works-by-country*.csv` | Task 4; the denominator is in every row |
| `validation-sample*.csv`, `validation-verdicts-*.json` | Task 5 |
| `famous-works-blind.txt`, `famous-works-check*.csv` | The blind list of 20 and its check |
| `openlibrary-hand-test-3000.csv` | Task 6 hand test |
| `summary*.json` | Run counts |
| Scripts | `base.py`, `wd_fetch.py`, `wd_idlookup.py`, `lc_records.py`, `cluster.py`, `candidates.py`, `validation_packets.py`, `make_validation_csv.py`, `famous_check.py`, `report_stats.py`, `ol_test.py` |
| `cache/` | Git-ignored, about 139 MB: every Wikidata and Open Library response, plus the working DuckDB |

**To re-run:**

```
python3 base.py
python3 wd_fetch.py 300 5
python3 wd_fetch.py 3000 20
python3 wd_idlookup.py 3000
python3 lc_records.py 3000
python3 cluster.py 300
python3 cluster.py 3000 graph-same_work,wd-identifier,wd-title
```

Each command must run inside `flock build/.heavy.lock` with `ulimit -v 7000000` and `PYTHONHASHSEED=0`.

**Sources.** Wikidata: QLever SPARQL, by person QID and by exact LCCN only. No name or title search was used. LC: the 2016 MARC index already on E: and the 2026-11-11 LC uniform-title clusters. Open Library: by exact identifier only.
