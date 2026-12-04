# 03 Thompson in Brazil

*Corrected 2026-12-04 (claims ledger, referee report): the Hobsbawm sentence is reversed to match sheet 10 and the
international audit. It said* Nations and Nationalism since 1780 *leads in Canada, the United States, Britain and
France; on a count of printed titles* The Invention of Tradition *leads there, and the graph count missed it because the
edited volume is not credited to Hobsbawm. Also: "Canada" defined (includes Quebec); The Making in Canada corrected
from 59 to 58, the figure in the named source; the 229 / 227 difference for Brazil explained; the 0.8% → 28.4% figure
marked as from notes only.*

**Claim.** Historians trained in different countries cite the same author but not the same book.
Brazilian dissertations cite Thompson's *Customs in Common* more than *The Making of the English
Working Class*; in Canada, the United States and Britain it is the reverse.

## Counts: theses citing the work, 2010–25

Here "Canada" means all Canadian theses, Quebec included (unlike the English-language samples of sheets 01, 02 and 12).

| | Brazil | Canada (incl. Quebec) | United States | Britain |
| --- | --- | --- | --- | --- |
| *Customs in Common* (*Costumes em comum*) | 229 | 17 | (below "The Moral Economy" essay, 38) | |
| *The Making of the English Working Class* (*A formação da classe operária inglesa*) | 156 | 58 | 85 | 68 |

The Canadian figure for *The Making* appears as 58 (the table file; 52 English Canada and 6 Quebec in the audit's
rerun), 59 (`canon-tests-2026-12-03/README.md`, section 3) and 53 (English Canada only, theses with 10 or more identified
people, `international/th-books.csv`). Use 58 with "Canada including Quebec". For Brazil the international audit's
window table sums to 227 against 156 (graph route) because it counts usable theses by window; the table file gives 229.

Whole corpus, all years, Brazil: *Costumes em comum* 243 theses; *A formação* 174.

Hobsbawm shows a difference of the same kind, but not the one this sheet first reported. *The Age of Extremes* leads in
Brazil (226 theses). Outside Brazil, on a count of the titles as printed in bibliographies (which, unlike the graph,
sees edited volumes), *The Invention of Tradition* (edited with Terence Ranger) leads: United States 81 theses against
42 for *Nations and Nationalism since 1780*, Britain 43 against 26, English Canada 58 against 27 (2010–25); France
2010–25, 46 against 33 when the French and English titles are added together. The graph count gives *Nations and
Nationalism* the lead only because it does not credit the edited volume to Hobsbawm. See sheet 10.

## In plain terms

A Brazilian and a Canadian doctoral student who both "cite Thompson" have, more often than not,
read different Thompsons.

## Added 2026-12-03: the translation dates fit

Portuguese: *The Making* 1987, *Customs in Common* 1998, but its core essays circulated in a
Spanish edition from 1979 and Brazilian historians of slavery cited that (Lara 1995). In
Brazilian theses the two books were level in 2000–09 (20 against 23) and *Customs* leads after
2010 (80 against 47; 99 against 71; 48 against 38 by five-year period). French: *The Making*
1988, *Customs* only 2015. In French theses *The Making* leads in every period and *Customs* is
cited by none before 2015 and by three to five after. See sheet 10 and `literature.md` section 5.

## Survived

- Title splitting: each Portuguese title is a single work in the data; the three volumes of
  *A formação* are not counted separately.

## Open

- Editions and translations have not been checked by hand. Project notes record that an earlier fix to translation
  matching moved Hobsbawm's reach in Brazilian theses from 0.8% to 28.4% (no table on file for the earlier figure; the
  current graph gives 27.3%), so matching matters here.
- Edited volumes are not credited to their editors anywhere in the graph (the Hobsbawm case above).
- Country means where the degree was awarded, not the subject or the language read.
- Why: publication dates of the Brazilian translations, the place of labour and customary-rights
  history in Brazil. Needs the Brazilian scholarship on Thompson's reception; not read.
- Empty cells above were not pulled; they are in the table file.

## Figure idea

Paired bars by country: the two books side by side.

## Source

`historiography-2000-2025/professional-practice/works-by-country.csv` (Astra's);
checked independently in `canon-tests-2026-12-03/README.md` section 3. Hobsbawm by title:
`canon-tests-2026-12-03/international/works-nameroute.csv` (United States, Britain, English Canada, 2010–25) and
`international/tables.md` section 4b (France by window); `international/README.md` section 4. Canada split and Brazil
rerun: `canon-tests-2026-12-03/replication/rep_misc.py` (`out-rep_keys_misc-2026-12-04.txt`). Hobsbawm in Brazil 27.3%:
`international/main5-core.csv`.
