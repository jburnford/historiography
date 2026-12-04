# Validity check: Opus (blind) vs Sol, codebook v2

Sample: 1200 titles stratified by awarding country (sqrt-proportional; pilot and probe titles excluded), drawn before the full run (`validity/validity-sample.csv`). Opus (Claude, this session) coded all 1,200 from the same inputs Sol saw (title, year, awarding country) and wrote them to `validity/opus/` before any Sol code for these items was read. Compared: 1200 items (Opus coded 1200, Sol returned 1200).

## Overall

| facet | exact | kappa (whole set) | per-code kappa (mean, codes used >=10) | Jaccard | any overlap |
|---|---|---|---|---|---|
| period | 0.86 | 0.85 | 0.81 | 0.90 | 0.94 |
| region | 0.87 | 0.86 | 0.86 | 0.91 | 0.94 |

- primary subfield: exact 0.82, kappa 0.81; one side's primary among the other's three codes: 0.99; Jaccard of all subfield codes 0.73
- region_basis exact: 0.89
- not_history flag: Opus 65, Sol 49, both 41; kappa 0.71
- uninformative flag: Opus 12, Sol 32, both 9

## By awarding country

| group | n | period exact | period Jaccard | region exact | region Jaccard | primary exact | primary kappa | primary lenient |
|---|---|---|---|---|---|---|---|---|
| US | 207 | 0.86 | 0.91 | 0.91 | 0.95 | 0.84 | 0.83 | 0.99 |
| GB | 164 | 0.95 | 0.96 | 0.85 | 0.90 | 0.86 | 0.85 | 0.99 |
| BR | 162 | 0.88 | 0.91 | 0.88 | 0.91 | 0.80 | 0.79 | 0.99 |
| CA | 155 | 0.90 | 0.94 | 0.89 | 0.93 | 0.83 | 0.82 | 0.99 |
| FR | 152 | 0.84 | 0.88 | 0.86 | 0.91 | 0.84 | 0.83 | 0.99 |
| DE | 110 | 0.85 | 0.89 | 0.92 | 0.95 | 0.80 | 0.79 | 0.97 |
| other | 91 | 0.79 | 0.83 | 0.81 | 0.84 | 0.76 | 0.75 | 0.98 |
| SE | 83 | 0.76 | 0.82 | 0.80 | 0.81 | 0.77 | 0.76 | 1.00 |
| MX | 76 | 0.87 | 0.91 | 0.83 | 0.89 | 0.86 | 0.85 | 0.97 |

## By title language (stopword guess)

| group | n | period exact | period Jaccard | region exact | region Jaccard | primary exact | primary kappa | primary lenient |
|---|---|---|---|---|---|---|---|---|
| en | 689 | 0.86 | 0.89 | 0.88 | 0.91 | 0.81 | 0.81 | 0.98 |
| pt | 152 | 0.86 | 0.89 | 0.87 | 0.90 | 0.80 | 0.79 | 0.99 |
| fr | 120 | 0.90 | 0.93 | 0.88 | 0.91 | 0.86 | 0.85 | 1.00 |
| es | 99 | 0.89 | 0.93 | 0.82 | 0.86 | 0.86 | 0.85 | 0.99 |
| de | 79 | 0.85 | 0.89 | 0.91 | 0.95 | 0.85 | 0.84 | 0.99 |
| sv | 46 | 0.85 | 0.91 | 0.80 | 0.82 | 0.83 | 0.82 | 1.00 |
| it | 15 | 1.00 | 1.00 | 0.87 | 0.94 | 0.67 | 0.63 | 1.00 |

## By Sol confidence

| group | n | period exact | period Jaccard | region exact | region Jaccard | primary exact | primary kappa | primary lenient |
|---|---|---|---|---|---|---|---|---|
| high | 758 | 0.91 | 0.95 | 0.92 | 0.95 | 0.83 | 0.82 | 1.00 |
| medium | 407 | 0.79 | 0.84 | 0.81 | 0.85 | 0.82 | 0.81 | 0.98 |
| low | 35 | 0.66 | 0.69 | 0.54 | 0.56 | 0.69 | 0.66 | 0.86 |

## Primary subfield by code

F1-style agreement = 2*agree/(Opus uses + Sol uses).

| code | Opus | Sol | agree | agreement |
|---|---|---|---|---|
| religion | 96 | 76 | 76 | 0.88 |
| intellectual | 73 | 96 | 64 | 0.76 |
| political | 82 | 72 | 63 | 0.82 |
| military | 66 | 61 | 60 | 0.94 |
| economic_business | 64 | 56 | 46 | 0.77 |
| print_media | 59 | 55 | 44 | 0.77 |
| medicine_health | 48 | 44 | 43 | 0.93 |
| education | 51 | 34 | 34 | 0.80 |
| diplomatic_international | 36 | 42 | 34 | 0.87 |
| law_crime | 38 | 35 | 30 | 0.82 |
| state_administration | 22 | 49 | 20 | 0.56 |
| art_visual | 35 | 35 | 32 | 0.91 |
| gender_women | 32 | 38 | 29 | 0.83 |
| science | 38 | 31 | 29 | 0.84 |
| historiography_theory | 28 | 40 | 22 | 0.65 |
| memory_public | 29 | 35 | 29 | 0.91 |
| migration_diaspora | 31 | 29 | 28 | 0.93 |
| environmental | 28 | 27 | 24 | 0.87 |
| indigenous | 30 | 25 | 25 | 0.91 |
| empire_colonial | 24 | 28 | 20 | 0.77 |
| urban | 29 | 22 | 19 | 0.75 |
| music_performance | 25 | 24 | 24 | 0.98 |
| family_childhood | 25 | 22 | 20 | 0.85 |
| technology | 23 | 24 | 16 | 0.68 |
| labour | 19 | 25 | 18 | 0.82 |
| rural_agrarian | 25 | 19 | 17 | 0.77 |
| activism_social_movements | 20 | 23 | 15 | 0.70 |
| material_consumption | 17 | 19 | 17 | 0.94 |
| race_ethnicity | 14 | 16 | 12 | 0.80 |
| nationalism | 14 | 15 | 11 | 0.76 |
| sport_leisure | 13 | 11 | 11 | 0.92 |
| carceral_policing | 10 | 13 | 9 | 0.78 |
| borderlands | 7 | 12 | 7 | 0.74 |
| slavery | 8 | 10 | 8 | 0.89 |
| maritime | 9 | 9 | 7 | 0.78 |
| sexuality_queer | 9 | 7 | 7 | 0.88 |
| jewish_history | 8 | 5 | 5 | 0.77 |
| not_determinable | 5 | 5 | 3 | 0.60 |
| emotions | 3 | 4 | 3 | 0.86 |
| violence_genocide | 3 | 2 | 1 | 0.40 |
| disability | 3 | 2 | 2 | 0.80 |
| digital_methods | 0 | 2 | 0 | 0.00 |
| human_rights | 1 | 1 | 1 | 1.00 |

## Commonest primary disagreements (Opus → Sol)

| Opus | Sol | n | other side lists it as secondary |
|---|---|---|---|
| education | historiography_theory | 12 | 12 |
| political | state_administration | 8 | 7 |
| urban | state_administration | 6 | 6 |
| print_media | intellectual | 6 | 2 |
| economic_business | state_administration | 6 | 6 |
| science | intellectual | 4 | 4 |
| religion | intellectual | 4 | 3 |
| intellectual | historiography_theory | 4 | 4 |
| rural_agrarian | economic_business | 4 | 4 |
| law_crime | carceral_policing | 3 | 3 |
| technology | print_media | 3 | 3 |
| law_crime | state_administration | 3 | 3 |
| science | technology | 3 | 3 |
| political | nationalism | 3 | 3 |
| religion | political | 2 | 2 |
| economic_business | intellectual | 2 | 2 |
| historiography_theory | intellectual | 2 | 1 |
| political | intellectual | 2 | 1 |
| economic_business | diplomatic_international | 2 | 2 |
| religion | gender_women | 2 | 2 |
| religion | race_ethnicity | 2 | 2 |
| military | print_media | 2 | 2 |
| political | activism_social_movements | 2 | 2 |
| print_media | political | 2 | 2 |
| religion | family_childhood | 2 | 2 |
| jewish_history | economic_business | 2 | 2 |
| education | intellectual | 2 | 2 |
| activism_social_movements | intellectual | 2 | 2 |
| economic_business | borderlands | 2 | 2 |
| family_childhood | law_crime | 2 | 2 |

## Region codes used by one side only

| code | side | n |
|---|---|---|
| not_determinable | Sol only | 39 |
| global_transnational | Sol only | 21 |
| low_countries_nordic | Opus only | 11 |
| europe_general | Opus only | 10 |
| southern_africa | Sol only | 9 |
| central_east_africa | Opus only | 9 |
| france | Opus only | 9 |
| britain_ireland | Opus only | 9 |
| mediterranean | Sol only | 8 |
| brazil | Opus only | 8 |
| europe_general | Sol only | 7 |
| italy | Opus only | 7 |
| iberia | Sol only | 7 |
| global_transnational | Opus only | 6 |
| france | Sol only | 6 |
| italy | Sol only | 5 |
| oceania | Opus only | 5 |
| russia_eastern_europe | Sol only | 5 |
| atlantic_world | Opus only | 4 |
| not_determinable | Opus only | 4 |

## Period codes used by one side only

| code | side | n |
|---|---|---|
| not_determinable | Sol only | 45 |
| c1945_1990 | Opus only | 39 |
| c1914_1945 | Opus only | 33 |
| since_1990 | Opus only | 28 |
| long_19th | Sol only | 26 |
| c1945_1990 | Sol only | 23 |
| many_periods | Sol only | 23 |
| c1914_1945 | Sol only | 18 |
| since_1990 | Sol only | 14 |
| long_19th | Opus only | 14 |
| many_periods | Opus only | 10 |
| early_modern | Opus only | 6 |
| ancient | Opus only | 6 |
| not_determinable | Opus only | 5 |
| ancient | Sol only | 4 |
| early_modern | Sol only | 3 |
| medieval | Sol only | 2 |
| medieval | Opus only | 2 |
