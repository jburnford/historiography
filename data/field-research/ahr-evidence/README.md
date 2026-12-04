# Evidence sheets for the AHR draft

One file per finding, for the author to write from. Each sheet has the same parts: the claim in
one sentence; the counts; how it was measured in plain terms; objections it has survived;
objections still open; a figure idea; where the code and tables are. Counts only, no thesis text.

Built on the 2026-12-03 graph. "Theses" here are English-language history doctorates (United
States, Britain, Canada outside Quebec) unless a sheet says otherwise. Each sheet states its own set of theses; the
counts differ between sheets because the inclusion rules differ (for example 2,008 English theses in 2020–25 in sheets
01–02, 2,040 in sheet 05, 5,239 theses of 2010–25 with 25 or more identified people in sheet 12). "Articles" are
articles whose footnotes were parsed from JSTOR full text: 42 English-language journals with 15 or more parsed articles
in every window in sheets 01 and 02; 18 journals present in every decade since the 1960s in sheets 05 and 06. Parsed
notes end in 2022. The *American Historical Review*, *Past & Present*, the *English Historical Review* and the
*Canadian Historical Review* are not in the parsed set; the *Economic History Review* is.

**Windows.** "2020–25" means 2020 to 2025 inclusive (six years). 2025 is less complete than earlier years (678 coded
theses dated 2025 in the whole set, against about 830 a year in 2020–24; `canon-tests-2026-12-03/thesis-topics/summary.md`).
For articles the last window is in practice 2020–22.

**Language models.** Several layers were coded by language models, not people: thesis subject codes (one model,
checked by a second model), the historian / other discipline / theorist sorting and career countries (one model,
twice), and the reading of citations in sheet 11 (one model, twice). Agreement between models, or between two runs of
one model, shows consistency, not correctness. No historian has yet checked any of these layers.

| Sheet | Status |
| --- | --- |
| [01 The older social and cultural history names](01-older-names.md) | corrected 2026-12-04: headline changed ("steady" in theses not established) |
| [02 The names that rose](02-rising-names.md) | corrected 2026-12-04 |
| [03 Thompson in Brazil](03-thompson-brazil.md) | corrected 2026-12-04: Hobsbawm sentence reversed; editions not yet verified |
| [04 Two kinds of footnote record](04-two-footnote-records.md) | corrected 2026-12-04: top-100 table replaced by a rerun with a source file |
| [05 How much any two historians share](05-what-two-historians-share.md) | corrected 2026-12-04: "no earlier age of common reference" withdrawn |
| [06 Has the canon thinned?](06-has-the-canon-thinned.md) | corrected 2026-12-04: printed audit by country; article ratio restated; result unsettled |
| [07 Students of the same supervisor](07-same-supervisor.md) | corrected 2026-12-04: rare-work figures from the strict comparison; selection effect in the claim |
| [08 Theory from outside history](08-theory-from-outside.md) | corrected 2026-12-04: length defence withdrawn; model coding disclosed |
| [09 Which names travel and which stay home](09-names-that-travel.md) | corrected 2026-12-04 (minor) |
| [10 Whose canon? Five countries compared](10-whose-canon.md) | corrected 2026-12-04: four sentences brought into line with the tables; coverage differs by country |
| [11 What a citation does on the page](11-what-citations-do.md) | corrected 2026-12-04: Beckert without forum pieces; needs a historian's check of a sample |
| [12 A shared canon across subjects?](12-canon-across-subjects.md) | corrected 2026-12-04: general-list comparison beside the headline; subjects from thesis titles |
| [Reading list, verified](literature.md) | 82 entries; read-depth marked per entry; corpus-size line corrected 2026-12-04; not checked by the audits |
| [Claims ledger](claims-ledger.md) ([CSV](claims-ledger.csv)) | 2026-12-04 replication audit: 182 checkable claims in sheets 01–12 traced to their source files, 86 recomputed independently; 13 differed, 6 had an ambiguous source, 3 had none. The CSV's `resolution` column records what was done about each |
| [Referee report](referee-report-2026-12-04.md) | 2026-12-04 hostile referee report (written by a language model): objections to the five-point argument, structural threats, 18 internal contradictions, ten tasks before submission |
| [Corrections of 2026-12-04](corrections-2026-12-04.md) | every correction made after the two audits, with old and new text and the file checked; audit items not fixed, with reasons |

## Status of the argument after the 2026-12-04 audits

**Firm (direction survived every rerun; sizes soft, round them):**
- In journal articles, the period's top hundred took a shrinking share of footnotes from the 1960s to the 2000s (two to
  three times larger in the 1960s, depending on how the list is picked) and the share was flat from the 2000s to the
  2010s (sheet 06). This rests on 18 specialist and field journals; the flagship journals are absent.
- Publisher-deposited reference lists and parsed footnotes give different pictures of what articles cite, and mixing
  them manufactures a fall in older authors after 2019 (sheet 04).
- Shared citations are clustered: within every journal-decade and country-period group, pairs share less often than a
  chance model predicts, so the shared reading sits in particular pairs (sheet 05, 123 groups).
- Brazilian theses read Thompson and Foucault through different books from English-language theses, partly Brazilian
  compilations, and the Thompson difference fits the translation dates (sheets 03, 10).
- A supervisor's students write on the same period, region and subfield about six times as often as departmental
  colleagues, and within the same subject their bibliographies remain about 1.3 to 1.6 times as alike (sheet 07).
- The five-name core shared by all five countries' top hundreds, and the two groups of countries (English-speaking;
  Brazil with France) (sheet 10).
- Hartman, Wolfe, Johnson, Beckert and Trouillot rose in English-language theses after 2010–14, also when every
  bibliography is cut to the same length (sheet 02).

**Weakened:**
- "The older names hold steady in dissertations" (sheet 01): not established. On full bibliographies the share of
  theses citing one of the eleven rose; at equal length it fell by a quarter to a third; and most of the lengthening of
  recovered bibliographies is better capture.
- The thesis canon since 2000 (sheet 06): no firm evidence either way; the printed-bibliography check points to a
  pooled fall that is Canadian and is reversed in the United States, on 20 theses per country and window.
- "Two dissertations rarely share a name" (sheets 05, 12): the pair figures on file run from about 1 in 100 to about 1
  in 3, depending on bibliography depth, which list, which set of theses, and whether "share" means a top-100 name or
  anyone; each must be stated with its measure. "No earlier age of common reference" is withdrawn.
- "Theory imported from outside" (sheet 08): the rise in theses citing an outside theorist falls in the window when
  capture improved, and has been flat since 2010–14; the historian/other-discipline line rests on one language model
  (25 of 35 "other discipline" cases agreed on a second pass); "ageing" has no comparison with historians yet.
- "A subject's own names reach three times as many theses" (sheet 12): against a large general list the margin is about
  1.3 times.
- Country claims (sheet 10): home shares are under half in Brazil and Germany; the newer names are low in Britain too,
  so the line is national, not linguistic.
- "Citation is half engagement" (sheet 11): describes the ten groups read, by one language model; Beckert's "thin"
  share is partly a graph error.
- The tightest supervision step (1.1, sheet 07) rests on 119 pairs, mostly Brazilian; English titles give 1.6 on 40.
- Hobsbawm's leading title outside Brazil (sheet 03) was reversed.

**Unsupported so far:**
- Nothing on file yet supports claims about Europe's share of North American dissertations, or about the home nation's
  share shrinking: no sheet reports region of study by window. Any counts of these made so far are exploratory only.
- Nothing on file yet supports claims about the reception of Chakrabarty's "The Climate of History: Four Theses": no
  sheet counts its citations. Any counts made so far are exploratory only.
- "No successor to Foucault": no rule-based test of risers has been run; the hand-picked lists cannot settle it, and
  James C. Scott and Frederick Cooper, both risers, are read across most subfields (sheets 02, 12).
- "Rising names are subject-bound": sheet 09 finds Wolfe, Hartman, Beckert, Chakrabarty and Stoler about as widely read
  as their size predicts.
- Any claim about "the discipline" from articles: the generalist flagship journals are absent.
- Every model-coded layer awaits a historian's check.
