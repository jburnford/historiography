# 04 Two kinds of footnote record

*Corrected 2026-12-04 (claims ledger, referee report): the top-100 table had no source file and its journal set was
undefined; it is replaced by the audit's independent rerun, with the journal list on file. The earlier table gave mixed
records 8.5% → 2.6%, parsed notes 5.9% → 3.8%, and for a newly chosen list 8.5% → 6.5% and 5.9% → 5.8% ("no change");
the rerun gives the same directions at different levels and shows a small fall, not no change, on parsed notes for a
newly chosen list. Also: people per deposit-only article corrected (was "about 9–12"; the source says about 8); the
reason the AHR, Past & Present and the English Historical Review are missing corrected (it is the JSTOR full-text set we
hold, not publisher deposits); "found independently three times" corrected.*

**Claim.** What a journal article appears to cite depends on who recorded its footnotes. Our own
reading of the printed notes and the reference lists publishers deposit give different pictures,
and the mix changes sharply after 2019. Read without care, that change looks like historians
abandoning older books.

## Counts

| | 2000–04 | 2020–25 |
| --- | --- | --- |
| Articles whose citations come only from publisher deposits | 25% | 71% |
| Identified people cited per article: parsed notes | about 20 | about 20 |
| Identified people cited per article: publisher deposits only | about 8 | about 8 |

The rows above are from the report on the 42-journal panel of sheet 01 (`REPORT.md`). The audit's independent rerun, on
59 English-language journals with 15 or more articles in every window, gives 28% → 75% deposit-only; 18.3 → 20.1 people
per article from parsed notes; and, for deposit-only articles, 3.6 in 2000–04 rising to 7.6 in 2020–25 (3.6, 4.1, 5.5,
6.6, 7.6 by window). The gap between the two kinds of record is larger than the report's "about 8 against about 20"
suggests, especially early.

Share of citations going to a top 100 (the people cited by the most articles), in those 59 journals, from the audit's
rerun. Each list is picked on the same articles it is measured on, at full depth:

| | 2000–04 | 2020–25 |
| --- | --- | --- |
| Top 100 of 2000–04, both kinds of record mixed | 6.3% | 2.9% |
| Top 100 of 2000–04, parsed notes only | 5.8% | 3.4% |
| Each window's own top 100, both kinds mixed | 6.3% | 6.2% |
| Each window's own top 100, parsed notes only | 5.8% | 5.3% |

A fixed list loses much more of its share on mixed records than on parsed notes alone. A newly chosen list holds its share
on mixed records and falls slightly on parsed notes. (The earlier version of this table, with no source file, gave 8.5% →
2.6% and 5.9% → 3.8%, and 8.5% → 6.5% and 5.9% → 5.8% for newly chosen lists.)

## In plain terms

Publisher deposits capture references that carry a DOI, which mostly means recent journal
articles. A footnote to a 1978 monograph is far less likely to survive. JSTOR's moving wall
means our parsed notes stop around 2022, so the most recent years are dominated by deposits.
The apparent collapse of Foucault, Geertz and Said in articles after 2020 was this, not a
change in what historians wrote. The *American Historical Review*, *Past & Present*, the *English Historical Review*
and the *Canadian Historical Review* are absent from every article figure here because none of them is in the JSTOR
full-text set from which our footnotes are parsed, and the article figures use parsed notes only. (The panel does include
the *Economic History Review*.)

## Why it belongs in the article

This is source criticism of the kind Lara Putnam applied to digitised newspapers: the record of
scholarship is shaped by infrastructure built for other purposes, and it favours journal
articles in English over books, chapters and other languages.

## Survived

- Found three times: by an outside review, by a rerun, and by an adversarial review. All three were runs of language
  models on the same data, so they are not independent of one another.

## Open

- Whether the quality of parsed notes is even across decades back to 1960: not audited.
- The flagship gap is a gap in the argument, not only in the data, until those journals are parsed.
- The top-100 table above picks each list on the same articles it measures (in-sample), which favours the list in its own
  window (see sheet 06 for why that matters).

## Figure idea

One panel: Foucault's share of article citations by window, drawn twice (mixed records, parsed
only). The two lines part company after 2015–19.

## Source

`canon-ego-fields-2026-12-03/REPORT.md` (method section on the deposit artefact) and `shares.py`. Top-100 table,
rerun deposit figures and journal set: `canon-tests-2026-12-03/replication/rep_depth_pairs.py`, section 3 (output
`out-rep_depth_pairs-2026-12-04.txt`); the list of the 59 journals and the check that the four flagships are not among
the parsed-note journals: `replication/verify_corrections_2026_12_04.py` (`verify-corrections-2026-12-04.txt`, section 4).
