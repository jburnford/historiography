# Who are the most-cited people? Shares by role, discipline and theory flag

Built by make_tables.py from people.csv (hand codes), hits.parquet and strata.csv.
All figures are percentages. **reach** = share of the stratum's citing items (theses or JSTOR articles with at least one parsed citation) that cite at least one group member from the top N; it is the main measure. **cites** = share of the top-N (item, person) pairs going to the group (each person counted once per item). **people** = share of the N names. Reach for different groups can add to more than 100.

## Top 100: Reach by role

| stratum | historian | other discipline | primary-source figure | pooled |
|---|---|---|---|---|
| en_2000-04 | 60 | 36 | 5 | 3 |
| en_2005-09 | 68 | 47 | 11 | 0 |
| en_2010-14 | 72 | 53 | 13 | 0 |
| en_2015-19 | 77 | 58 | 11 | 0 |
| en_2020-25 | 74 | 56 | 18 | 0 |
| br_2010-25 | 88 | 86 | 16 | 0 |
| fr_2010-25 | 64 | 54 | 6 | 0 |
| jstor_1960s | 27 | 10 | 8 | 0 |
| jstor_1970s | 29 | 12 | 7 | 0 |
| jstor_1980s | 34 | 13 | 4 | 0 |
| jstor_1990s | 37 | 18 | 4 | 0 |
| jstor_2000s | 38 | 20 | 3 | 0 |
| jstor_2010s | 37 | 22 | 2 | 0 |

## Top 100: Citation share by role

| stratum | historian | other discipline | primary-source figure | pooled |
|---|---|---|---|---|
| en_2000-04 | 76 | 21 | 2 | 1 |
| en_2005-09 | 70 | 27 | 3 | 0 |
| en_2010-14 | 66 | 30 | 4 | 0 |
| en_2015-19 | 64 | 33 | 3 | 0 |
| en_2020-25 | 63 | 32 | 5 | 0 |
| br_2010-25 | 59 | 39 | 2 | 0 |
| fr_2010-25 | 64 | 35 | 1 | 0 |
| jstor_1960s | 65 | 21 | 15 | 0 |
| jstor_1970s | 67 | 22 | 11 | 0 |
| jstor_1980s | 74 | 21 | 4 | 0 |
| jstor_1990s | 72 | 24 | 4 | 0 |
| jstor_2000s | 70 | 27 | 3 | 0 |
| jstor_2010s | 64 | 34 | 2 | 0 |

## Top 100: Share of names by role

| stratum | historian | other discipline | primary-source figure | pooled |
|---|---|---|---|---|
| en_2000-04 | 79 | 18 | 2 | 1 |
| en_2005-09 | 71 | 25 | 4 | 0 |
| en_2010-14 | 73 | 23 | 4 | 0 |
| en_2015-19 | 72 | 25 | 3 | 0 |
| en_2020-25 | 69 | 25 | 6 | 0 |
| br_2010-25 | 57 | 41 | 2 | 0 |
| fr_2010-25 | 65 | 33 | 2 | 0 |
| jstor_1960s | 64 | 21 | 15 | 0 |
| jstor_1970s | 65 | 22 | 13 | 0 |
| jstor_1980s | 73 | 23 | 4 | 0 |
| jstor_1990s | 70 | 26 | 4 | 0 |
| jstor_2000s | 72 | 24 | 4 | 0 |
| jstor_2010s | 68 | 30 | 2 | 0 |

## Top 100: Reach, non-historian flags

| stratum | other discipline, straddles history | other discipline, not straddling | theory-flagged (any role) | theory-flagged non-historian |
|---|---|---|---|---|
| en_2000-04 | 30 | 14 | 38 | 32 |
| en_2005-09 | 37 | 29 | 51 | 47 |
| en_2010-14 | 42 | 35 | 60 | 55 |
| en_2015-19 | 46 | 35 | 67 | 59 |
| en_2020-25 | 46 | 32 | 68 | 59 |
| br_2010-25 | 71 | 72 | 89 | 83 |
| fr_2010-25 | 30 | 47 | 63 | 55 |
| jstor_1960s | 9 | 2 | 10 | 8 |
| jstor_1970s | 10 | 2 | 10 | 9 |
| jstor_1980s | 11 | 1 | 13 | 9 |
| jstor_1990s | 14 | 5 | 22 | 15 |
| jstor_2000s | 16 | 7 | 26 | 19 |
| jstor_2010s | 18 | 7 | 25 | 17 |

## Top 100: Citation share, non-historian flags

| stratum | other discipline, straddles history | other discipline, not straddling | theory-flagged (any role) | theory-flagged non-historian |
|---|---|---|---|---|
| en_2000-04 | 16 | 5 | 24 | 17 |
| en_2005-09 | 15 | 12 | 34 | 27 |
| en_2010-14 | 17 | 13 | 41 | 33 |
| en_2015-19 | 20 | 13 | 47 | 34 |
| en_2020-25 | 20 | 12 | 49 | 35 |
| br_2010-25 | 17 | 23 | 52 | 33 |
| fr_2010-25 | 9 | 26 | 57 | 36 |
| jstor_1960s | 17 | 3 | 20 | 17 |
| jstor_1970s | 20 | 2 | 16 | 15 |
| jstor_1980s | 20 | 2 | 18 | 12 |
| jstor_1990s | 19 | 5 | 30 | 18 |
| jstor_2000s | 19 | 7 | 38 | 25 |
| jstor_2010s | 27 | 8 | 35 | 22 |

## Top 100: Share of names by discipline (other-discipline scholars only)

| stratum | economics | sociology | literature/cultural studies | philosophy | political science/theory | anthropology | geography | classics | other | law | religion/theology | sciences |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| en_2000-04 | 0 | 4 | 3 | 2 | 4 | 3 | 1 | 0 | 0 | 1 | 0 | 0 |
| en_2005-09 | 0 | 6 | 3 | 7 | 4 | 3 | 1 | 0 | 0 | 1 | 0 | 0 |
| en_2010-14 | 0 | 5 | 4 | 5 | 5 | 2 | 1 | 0 | 0 | 0 | 0 | 1 |
| en_2015-19 | 0 | 4 | 5 | 5 | 5 | 3 | 1 | 0 | 0 | 1 | 0 | 1 |
| en_2020-25 | 0 | 3 | 6 | 6 | 4 | 4 | 1 | 0 | 0 | 0 | 0 | 1 |
| br_2010-25 | 1 | 14 | 10 | 5 | 4 | 3 | 2 | 0 | 1 | 1 | 0 | 0 |
| fr_2010-25 | 0 | 11 | 7 | 8 | 1 | 3 | 0 | 1 | 1 | 0 | 1 | 0 |
| jstor_1960s | 9 | 1 | 1 | 7 | 1 | 0 | 0 | 0 | 0 | 0 | 1 | 1 |
| jstor_1970s | 15 | 2 | 1 | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| jstor_1980s | 14 | 2 | 1 | 2 | 0 | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| jstor_1990s | 11 | 4 | 2 | 3 | 2 | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| jstor_2000s | 7 | 5 | 3 | 3 | 2 | 2 | 1 | 0 | 0 | 0 | 0 | 1 |
| jstor_2010s | 16 | 3 | 2 | 2 | 3 | 1 | 2 | 0 | 0 | 0 | 0 | 1 |

## Top 100: Citation share by discipline (other-discipline scholars only)

| stratum | economics | sociology | philosophy | political science/theory | literature/cultural studies | anthropology | sciences | geography | law | religion/theology | other | classics |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| en_2000-04 | 0 | 4 | 4 | 5 | 3 | 2 | 0 | 1 | 1 | 0 | 0 | 0 |
| en_2005-09 | 0 | 6 | 7 | 7 | 3 | 3 | 0 | 1 | 1 | 0 | 0 | 0 |
| en_2010-14 | 0 | 5 | 8 | 9 | 4 | 2 | 1 | 1 | 0 | 0 | 0 | 0 |
| en_2015-19 | 0 | 5 | 8 | 9 | 5 | 4 | 1 | 1 | 1 | 0 | 0 | 0 |
| en_2020-25 | 0 | 3 | 9 | 7 | 6 | 5 | 1 | 1 | 0 | 0 | 0 | 0 |
| br_2010-25 | 1 | 15 | 6 | 4 | 8 | 3 | 0 | 1 | 1 | 0 | 1 | 0 |
| fr_2010-25 | 0 | 13 | 10 | 1 | 6 | 2 | 0 | 0 | 0 | 1 | 1 | 1 |
| jstor_1960s | 9 | 1 | 7 | 1 | 1 | 0 | 1 | 0 | 0 | 1 | 0 | 0 |
| jstor_1970s | 16 | 2 | 3 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| jstor_1980s | 14 | 2 | 2 | 0 | 1 | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| jstor_1990s | 10 | 3 | 4 | 2 | 2 | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| jstor_2000s | 7 | 5 | 5 | 4 | 3 | 2 | 1 | 1 | 0 | 0 | 0 | 0 |
| jstor_2010s | 16 | 3 | 4 | 5 | 1 | 1 | 2 | 2 | 0 | 0 | 0 | 0 |

## Top 100: Reach by discipline (other-discipline scholars only)

| stratum | sociology | philosophy | literature/cultural studies | political science/theory | anthropology | economics | geography | law | other | sciences | religion/theology | classics |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| en_2000-04 | 10 | 12 | 10 | 16 | 8 | 0 | 3 | 5 | 0 | 0 | 0 | 0 |
| en_2005-09 | 18 | 21 | 11 | 25 | 11 | 0 | 3 | 3 | 0 | 0 | 0 | 0 |
| en_2010-14 | 18 | 25 | 14 | 29 | 9 | 0 | 5 | 0 | 0 | 4 | 0 | 0 |
| en_2015-19 | 17 | 25 | 16 | 28 | 14 | 0 | 5 | 3 | 0 | 5 | 0 | 0 |
| en_2020-25 | 12 | 27 | 19 | 25 | 15 | 0 | 5 | 0 | 0 | 4 | 0 | 0 |
| br_2010-25 | 64 | 43 | 41 | 33 | 23 | 10 | 10 | 8 | 6 | 0 | 0 | 0 |
| fr_2010-25 | 35 | 31 | 21 | 5 | 11 | 0 | 0 | 0 | 3 | 0 | 3 | 3 |
| jstor_1960s | 1 | 4 | 1 | 1 | 0 | 4 | 0 | 0 | 0 | 1 | 1 | 0 |
| jstor_1970s | 1 | 2 | 1 | 0 | 0 | 8 | 0 | 0 | 0 | 0 | 0 | 0 |
| jstor_1980s | 1 | 2 | 1 | 0 | 2 | 7 | 0 | 0 | 0 | 0 | 0 | 0 |
| jstor_1990s | 3 | 4 | 2 | 2 | 3 | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| jstor_2000s | 4 | 5 | 3 | 4 | 2 | 5 | 1 | 0 | 0 | 1 | 0 | 0 |
| jstor_2010s | 3 | 4 | 1 | 5 | 1 | 8 | 2 | 0 | 0 | 2 | 0 | 0 |

## Top 400: Reach by role

| stratum | historian | other discipline | primary-source figure | pooled |
|---|---|---|---|---|
| en_2000-04 | 75 | 53 | 21 | 5 |
| en_2005-09 | 83 | 59 | 26 | 3 |
| en_2010-14 | 89 | 69 | 24 | 0 |
| en_2015-19 | 92 | 69 | 24 | 2 |
| en_2020-25 | 88 | 70 | 29 | 2 |
| br_2010-25 | 92 | 93 | 44 | 0 |
| fr_2010-25 | 73 | 64 | 24 | 3 |
| jstor_1960s | 45 | 23 | 17 | 0 |
| jstor_1970s | 50 | 26 | 12 | 0 |
| jstor_1980s | 52 | 28 | 9 | 0 |
| jstor_1990s | 58 | 35 | 8 | 0 |
| jstor_2000s | 59 | 36 | 8 | 0 |
| jstor_2010s | 60 | 35 | 5 | 0 |

## Top 400: Citation share by role

| stratum | historian | other discipline | primary-source figure | pooled |
|---|---|---|---|---|
| en_2000-04 | 77 | 20 | 3 | 1 |
| en_2005-09 | 75 | 21 | 4 | 0 |
| en_2010-14 | 74 | 23 | 3 | 0 |
| en_2015-19 | 74 | 23 | 4 | 0 |
| en_2020-25 | 72 | 23 | 5 | 0 |
| br_2010-25 | 58 | 38 | 4 | 0 |
| fr_2010-25 | 66 | 31 | 4 | 0 |
| jstor_1960s | 62 | 22 | 15 | 0 |
| jstor_1970s | 68 | 24 | 9 | 0 |
| jstor_1980s | 72 | 23 | 5 | 0 |
| jstor_1990s | 70 | 26 | 4 | 0 |
| jstor_2000s | 70 | 26 | 4 | 0 |
| jstor_2010s | 70 | 28 | 2 | 0 |

## Top 400: Share of names by role

| stratum | historian | other discipline | primary-source figure | pooled |
|---|---|---|---|---|
| en_2000-04 | 77 | 19 | 4 | 0 |
| en_2005-09 | 76 | 20 | 4 | 0 |
| en_2010-14 | 78 | 19 | 3 | 0 |
| en_2015-19 | 78 | 18 | 4 | 0 |
| en_2020-25 | 76 | 19 | 5 | 0 |
| br_2010-25 | 56 | 38 | 6 | 0 |
| fr_2010-25 | 66 | 28 | 4 | 0 |
| jstor_1960s | 61 | 24 | 16 | 0 |
| jstor_1970s | 67 | 24 | 9 | 0 |
| jstor_1980s | 71 | 24 | 5 | 0 |
| jstor_1990s | 70 | 26 | 4 | 0 |
| jstor_2000s | 72 | 25 | 4 | 0 |
| jstor_2010s | 73 | 24 | 2 | 0 |

## Top 400: Reach, non-historian flags

| stratum | other discipline, straddles history | other discipline, not straddling | theory-flagged (any role) | theory-flagged non-historian |
|---|---|---|---|---|
| en_2000-04 | 43 | 32 | 52 | 45 |
| en_2005-09 | 49 | 42 | 63 | 56 |
| en_2010-14 | 58 | 47 | 75 | 68 |
| en_2015-19 | 56 | 50 | 80 | 70 |
| en_2020-25 | 59 | 47 | 80 | 71 |
| br_2010-25 | 81 | 86 | 93 | 90 |
| fr_2010-25 | 42 | 56 | 69 | 62 |
| jstor_1960s | 16 | 10 | 16 | 13 |
| jstor_1970s | 20 | 9 | 21 | 18 |
| jstor_1980s | 23 | 9 | 26 | 20 |
| jstor_1990s | 28 | 13 | 34 | 27 |
| jstor_2000s | 28 | 15 | 37 | 28 |
| jstor_2010s | 28 | 13 | 37 | 27 |

## Top 400: Citation share, non-historian flags

| stratum | other discipline, straddles history | other discipline, not straddling | theory-flagged (any role) | theory-flagged non-historian |
|---|---|---|---|---|
| en_2000-04 | 12 | 7 | 21 | 15 |
| en_2005-09 | 12 | 10 | 25 | 19 |
| en_2010-14 | 13 | 10 | 30 | 23 |
| en_2015-19 | 12 | 10 | 33 | 23 |
| en_2020-25 | 13 | 10 | 37 | 25 |
| br_2010-25 | 14 | 24 | 43 | 30 |
| fr_2010-25 | 8 | 22 | 41 | 28 |
| jstor_1960s | 14 | 8 | 14 | 12 |
| jstor_1970s | 18 | 6 | 16 | 13 |
| jstor_1980s | 18 | 5 | 19 | 14 |
| jstor_1990s | 20 | 6 | 24 | 17 |
| jstor_2000s | 18 | 8 | 29 | 19 |
| jstor_2010s | 21 | 7 | 27 | 17 |

## Top 400: Share of names by discipline (other-discipline scholars only)

| stratum | economics | sociology | literature/cultural studies | philosophy | anthropology | other | political science/theory | geography | law | art history | sciences | classics | religion/theology | architecture |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| en_2000-04 | 1 | 4 | 3 | 2 | 2 | 1 | 3 | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| en_2005-09 | 0 | 4 | 3 | 2 | 3 | 0 | 2 | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| en_2010-14 | 0 | 5 | 4 | 2 | 4 | 0 | 2 | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| en_2015-19 | 1 | 4 | 3 | 2 | 4 | 0 | 2 | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| en_2020-25 | 1 | 4 | 3 | 3 | 3 | 0 | 3 | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| br_2010-25 | 2 | 10 | 7 | 6 | 5 | 3 | 3 | 1 | 0 | 1 | 0 | 0 | 0 | 0 |
| fr_2010-25 | 0 | 8 | 4 | 6 | 3 | 2 | 3 | 0 | 0 | 1 | 0 | 0 | 0 | 0 |
| jstor_1960s | 9 | 1 | 2 | 4 | 1 | 2 | 1 | 0 | 1 | 0 | 1 | 1 | 1 | 0 |
| jstor_1970s | 10 | 3 | 1 | 2 | 2 | 2 | 2 | 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| jstor_1980s | 12 | 2 | 1 | 2 | 2 | 1 | 1 | 0 | 2 | 0 | 1 | 0 | 0 | 0 |
| jstor_1990s | 11 | 3 | 3 | 2 | 4 | 1 | 1 | 1 | 1 | 0 | 0 | 0 | 0 | 0 |
| jstor_2000s | 9 | 4 | 2 | 2 | 3 | 0 | 2 | 1 | 1 | 0 | 0 | 0 | 0 | 0 |
| jstor_2010s | 10 | 2 | 2 | 2 | 2 | 0 | 2 | 2 | 0 | 0 | 1 | 0 | 0 | 0 |

## Top 400: Citation share by discipline (other-discipline scholars only)

| stratum | economics | sociology | philosophy | literature/cultural studies | political science/theory | anthropology | geography | other | law | sciences | religion/theology | art history | classics | architecture |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| en_2000-04 | 1 | 4 | 3 | 3 | 3 | 2 | 2 | 1 | 1 | 0 | 0 | 0 | 0 | 0 |
| en_2005-09 | 0 | 5 | 4 | 3 | 4 | 3 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| en_2010-14 | 0 | 5 | 4 | 4 | 4 | 3 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| en_2015-19 | 1 | 4 | 4 | 3 | 4 | 4 | 1 | 0 | 0 | 1 | 0 | 0 | 0 | 0 |
| en_2020-25 | 1 | 4 | 5 | 4 | 4 | 3 | 2 | 0 | 0 | 1 | 0 | 0 | 0 | 0 |
| br_2010-25 | 1 | 12 | 6 | 7 | 3 | 4 | 1 | 2 | 1 | 0 | 0 | 0 | 0 | 0 |
| fr_2010-25 | 0 | 10 | 8 | 5 | 2 | 3 | 0 | 1 | 0 | 0 | 0 | 1 | 0 | 0 |
| jstor_1960s | 9 | 1 | 5 | 2 | 1 | 1 | 0 | 1 | 1 | 1 | 1 | 0 | 0 | 0 |
| jstor_1970s | 12 | 2 | 2 | 1 | 1 | 2 | 0 | 1 | 1 | 0 | 0 | 0 | 0 | 0 |
| jstor_1980s | 12 | 2 | 2 | 1 | 1 | 2 | 0 | 1 | 1 | 1 | 0 | 0 | 0 | 0 |
| jstor_1990s | 11 | 3 | 3 | 2 | 1 | 3 | 1 | 1 | 1 | 0 | 0 | 0 | 0 | 0 |
| jstor_2000s | 9 | 4 | 3 | 3 | 2 | 3 | 1 | 0 | 1 | 1 | 0 | 0 | 0 | 0 |
| jstor_2010s | 12 | 3 | 3 | 2 | 3 | 2 | 2 | 0 | 0 | 1 | 0 | 0 | 0 | 0 |

## Top 400: Reach by discipline (other-discipline scholars only)

| stratum | sociology | philosophy | literature/cultural studies | political science/theory | anthropology | other | economics | geography | law | art history | sciences | religion/theology | classics | architecture |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| en_2000-04 | 19 | 18 | 18 | 22 | 13 | 7 | 5 | 11 | 6 | 0 | 4 | 0 | 0 | 0 |
| en_2005-09 | 30 | 25 | 21 | 29 | 19 | 4 | 3 | 10 | 4 | 2 | 2 | 2 | 0 | 0 |
| en_2010-14 | 34 | 29 | 25 | 31 | 22 | 4 | 2 | 13 | 3 | 0 | 4 | 0 | 0 | 0 |
| en_2015-19 | 30 | 28 | 23 | 32 | 25 | 2 | 5 | 11 | 3 | 0 | 6 | 0 | 0 | 0 |
| en_2020-25 | 27 | 30 | 26 | 31 | 22 | 4 | 5 | 12 | 2 | 0 | 6 | 0 | 0 | 0 |
| br_2010-25 | 74 | 55 | 52 | 40 | 40 | 28 | 16 | 12 | 10 | 7 | 3 | 4 | 0 | 0 |
| fr_2010-25 | 40 | 36 | 25 | 17 | 19 | 10 | 3 | 3 | 2 | 5 | 3 | 4 | 4 | 0 |
| jstor_1960s | 1 | 5 | 2 | 2 | 1 | 2 | 9 | 0 | 1 | 1 | 1 | 1 | 1 | 0 |
| jstor_1970s | 3 | 4 | 2 | 2 | 3 | 2 | 11 | 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| jstor_1980s | 4 | 4 | 2 | 2 | 4 | 2 | 13 | 1 | 2 | 0 | 1 | 0 | 0 | 0 |
| jstor_1990s | 7 | 6 | 5 | 3 | 6 | 2 | 12 | 2 | 1 | 0 | 1 | 0 | 0 | 0 |
| jstor_2000s | 8 | 7 | 6 | 5 | 5 | 0 | 11 | 3 | 1 | 0 | 2 | 0 | 0 | 0 |
| jstor_2010s | 6 | 7 | 3 | 7 | 4 | 0 | 12 | 5 | 1 | 0 | 2 | 0 | 0 | 0 |

## Theory-flagged non-historians by age at citation (top 400 per stratum)

Age = window midpoint minus birth year (en windows: mid-year; Brazil/France 2010-25: 2017.5; JSTOR decades: mid-decade). "dead" = death year before the midpoint (or born 120+ years before it). Hand birth decades (decade + 5) are used only where the graph has no birth year.

### Theses: number of people

| stratum | <50 | 50-64 | 65-79 | 80+ | dead | birth unknown |
|---|---|---|---|---|---|---|
| en_2000-04 | 5 | 15 | 13 | 2 | 20 | 0 |
| en_2005-09 | 0 | 21 | 8 | 4 | 33 | 0 |
| en_2010-14 | 0 | 15 | 22 | 4 | 35 | 0 |
| en_2015-19 | 0 | 8 | 17 | 6 | 41 | 1 |
| en_2020-25 | 0 | 5 | 18 | 9 | 47 | 1 |
| br_2010-25 | 0 | 5 | 22 | 14 | 70 | 2 |
| fr_2010-25 | 1 | 6 | 15 | 12 | 62 | 1 |

### Theses: share of their citations (%)

| stratum | <50 | 50-64 | 65-79 | 80+ | dead | birth unknown |
|---|---|---|---|---|---|---|
| en_2000-04 | 9 | 22 | 31 | 2 | 36 | 0 |
| en_2005-09 | 0 | 25 | 21 | 5 | 49 | 0 |
| en_2010-14 | 0 | 18 | 31 | 5 | 47 | 0 |
| en_2015-19 | 0 | 10 | 19 | 12 | 58 | 1 |
| en_2020-25 | 0 | 4 | 20 | 13 | 62 | 1 |
| br_2010-25 | 0 | 2 | 15 | 8 | 73 | 2 |
| fr_2010-25 | 1 | 5 | 11 | 10 | 73 | 1 |

### Theses: reach (% of citing items)

| stratum | <50 | 50-64 | 65-79 | 80+ | dead | birth unknown |
|---|---|---|---|---|---|---|
| en_2000-04 | 10 | 19 | 26 | 3 | 28 | 0 |
| en_2005-09 | 0 | 26 | 26 | 9 | 43 | 0 |
| en_2010-14 | 0 | 26 | 42 | 10 | 51 | 0 |
| en_2015-19 | 0 | 19 | 29 | 24 | 59 | 2 |
| en_2020-25 | 0 | 10 | 30 | 26 | 60 | 2 |
| br_2010-25 | 0 | 11 | 45 | 31 | 87 | 8 |
| fr_2010-25 | 2 | 11 | 21 | 20 | 58 | 4 |

### Theses: pooled over strata (person-strata and citation share)

| band | person-strata | % of citations |
|---|---|---|
| <50 | 6 | 0 |
| 50-64 | 75 | 7 |
| 65-79 | 115 | 18 |
| 80+ | 51 | 9 |
| dead | 308 | 64 |
| birth unknown | 5 | 1 |

### JSTOR articles: number of people

| stratum | <50 | 50-64 | 65-79 | 80+ | dead | birth unknown |
|---|---|---|---|---|---|---|
| jstor_1960s | 5 | 7 | 5 | 0 | 24 | 0 |
| jstor_1970s | 7 | 11 | 9 | 1 | 24 | 0 |
| jstor_1980s | 4 | 14 | 13 | 2 | 24 | 0 |
| jstor_1990s | 7 | 16 | 16 | 2 | 24 | 0 |
| jstor_2000s | 3 | 15 | 14 | 5 | 26 | 1 |
| jstor_2010s | 1 | 8 | 15 | 9 | 23 | 0 |

### JSTOR articles: share of their citations (%)

| stratum | <50 | 50-64 | 65-79 | 80+ | dead | birth unknown |
|---|---|---|---|---|---|---|
| jstor_1960s | 14 | 13 | 9 | 0 | 63 | 0 |
| jstor_1970s | 10 | 25 | 15 | 1 | 50 | 0 |
| jstor_1980s | 5 | 24 | 22 | 2 | 46 | 0 |
| jstor_1990s | 9 | 23 | 27 | 2 | 39 | 0 |
| jstor_2000s | 3 | 19 | 24 | 8 | 44 | 1 |
| jstor_2010s | 3 | 11 | 30 | 15 | 41 | 0 |

### JSTOR articles: reach (% of citing items)

| stratum | <50 | 50-64 | 65-79 | 80+ | dead | birth unknown |
|---|---|---|---|---|---|---|
| jstor_1960s | 2 | 2 | 2 | 0 | 9 | 0 |
| jstor_1970s | 2 | 5 | 3 | 0 | 10 | 0 |
| jstor_1980s | 1 | 6 | 6 | 1 | 11 | 0 |
| jstor_1990s | 4 | 8 | 9 | 1 | 14 | 0 |
| jstor_2000s | 1 | 7 | 9 | 4 | 16 | 0 |
| jstor_2010s | 1 | 4 | 11 | 6 | 14 | 0 |

### JSTOR articles: pooled over strata (person-strata and citation share)

| band | person-strata | % of citations |
|---|---|---|
| <50 | 27 | 6 |
| 50-64 | 71 | 19 |
| 65-79 | 72 | 24 |
| 80+ | 19 | 7 |
| dead | 145 | 44 |
| birth unknown | 1 | 0 |

