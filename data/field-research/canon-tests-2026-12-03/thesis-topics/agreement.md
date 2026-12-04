# Thesis topic pilot: agreement between two Sol passes

Sample: 200 theses (`pilot-sample.csv`), coded twice from title + year + awarding country only, different shuffled order and batch composition per pass (8 batches of 25 per pass). Model: gpt-6.2-astra via `codex exec` (reasoning effort high, read-only sandbox, no web search), output constrained by `output-schema.json`.

Items coded in both passes: 200.

## Validity

- none
- (Out-of-vocabulary codes were structurally prevented by the JSON schema enum; this checks it held.)

## Overall agreement

Kappa for multi-selects treats the whole code set as one label (`kappa_set`, strict); `kappa_percode_mean` averages a presence/absence kappa over codes used at least 5 times.

| facet | n | exact | kappa | per-code kappa (mean) | Jaccard | any overlap |
|---|---|---|---|---|---|---|
| period | 200 | 0.98 | 0.98 | 0.98 | 0.99 | 0.99 |
| region | 200 | 0.98 | 0.98 | 0.97 | 0.99 | 0.99 |

| primary subfield | n | exact | kappa | primary in other's primary/secondary | Jaccard of all 3 subfield codes |
|---|---|---|---|---|---|
| all | 200 | 0.95 | 0.95 | 1.00 | 0.95 |

## By awarding country

| group | n | period exact | period Jaccard | region exact | region Jaccard | primary exact | primary kappa | primary lenient |
|---|---|---|---|---|---|---|---|---|
| BR | 40 | 0.95 | 0.96 | 1.00 | 1.00 | 0.97 | 0.97 | 1.00 |
| CA | 40 | 0.97 | 0.99 | 1.00 | 1.00 | 0.95 | 0.95 | 1.00 |
| FR | 40 | 1.00 | 1.00 | 0.97 | 0.97 | 0.93 | 0.92 | 1.00 |
| GB | 40 | 1.00 | 1.00 | 0.97 | 0.99 | 0.93 | 0.92 | 1.00 |
| US | 40 | 0.97 | 0.99 | 0.97 | 0.99 | 0.97 | 0.97 | 1.00 |

## By title language (stopword guess)

| group | n | period exact | period Jaccard | region exact | region Jaccard | primary exact | primary kappa | primary lenient |
|---|---|---|---|---|---|---|---|---|
| en | 123 | 0.98 | 0.99 | 0.98 | 0.99 | 0.95 | 0.95 | 1.00 |
| pt | 39 | 0.95 | 0.96 | 1.00 | 1.00 | 0.97 | 0.97 | 1.00 |
| fr | 38 | 1.00 | 1.00 | 0.97 | 0.97 | 0.92 | 0.91 | 1.00 |

## By pass-1 confidence

| group | n | period exact | period Jaccard | region exact | region Jaccard | primary exact | primary kappa | primary lenient |
|---|---|---|---|---|---|---|---|---|
| high | 134 | 1.00 | 1.00 | 0.99 | 1.00 | 0.96 | 0.95 | 1.00 |
| medium | 62 | 0.94 | 0.96 | 0.98 | 0.98 | 0.95 | 0.95 | 1.00 |
| low | 4 | 1.00 | 1.00 | 1.00 | 1.00 | 0.75 | 0.69 | 1.00 |

## By confidence in both passes

| group | n | period exact | period Jaccard | region exact | region Jaccard | primary exact | primary kappa | primary lenient |
|---|---|---|---|---|---|---|---|---|
| high/high | 132 | 1.00 | 1.00 | 0.98 | 0.99 | 0.95 | 0.95 | 1.00 |
| medium/medium | 60 | 0.93 | 0.96 | 0.98 | 0.98 | 0.95 | 0.95 | 1.00 |
| differs | 5 | 1.00 | 1.00 | 1.00 | 1.00 | 0.80 | 0.76 | 1.00 |
| low/low | 3 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |

## By decade

| group | n | period exact | period Jaccard | region exact | region Jaccard | primary exact | primary kappa | primary lenient |
|---|---|---|---|---|---|---|---|---|
| 2010s | 64 | 0.97 | 0.98 | 0.97 | 0.98 | 0.98 | 0.98 | 1.00 |
| 2020s | 48 | 0.98 | 0.99 | 0.98 | 0.99 | 0.90 | 0.89 | 1.00 |
| 2000s | 31 | 0.97 | 0.98 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
| 1990s | 14 | 1.00 | 1.00 | 1.00 | 1.00 | 0.93 | 0.92 | 1.00 |
| 1970s | 11 | 1.00 | 1.00 | 1.00 | 1.00 | 0.91 | 0.89 | 1.00 |
| 1980s | 9 | 1.00 | 1.00 | 1.00 | 1.00 | 0.78 | 0.75 | 1.00 |
| unknown | 8 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
| 1960s | 7 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
| 1950s | 5 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
| 1930s | 2 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
| 1940s | 1 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |

## Confidence and uninformative flags

- pass1: confidence high 134, medium 62, low 4; uninformative 3 (1.5%)
- pass2: confidence high 134, medium 63, low 3; uninformative 3 (1.5%)
- uninformative in both: 3; in either: 3
- period not_determinable (either pass): 15; region not_determinable (either pass): 9

## Primary subfield by code

Use = times chosen as primary (pass1 + pass2); agree = items where both passes chose it; consistency = 2*agree/use.

| code | use | agree | consistency | in any of 3 codes, both passes / either |
|---|---|---|---|---|
| political | 61 | 30 | 0.98 | 70/76 |
| religion | 35 | 17 | 0.97 | 29/29 |
| economic_business | 24 | 12 | 1.00 | 21/22 |
| intellectual | 24 | 11 | 0.92 | 24/29 |
| cultural | 16 | 7 | 0.88 | 34/36 |
| art_visual | 15 | 7 | 0.93 | 8/8 |
| empire_colonial | 15 | 7 | 0.93 | 18/18 |
| print_media | 15 | 7 | 0.93 | 9/9 |
| rural_agrarian | 14 | 6 | 0.86 | 10/10 |
| military | 13 | 6 | 0.92 | 20/22 |
| education | 11 | 5 | 0.91 | 10/10 |
| science | 11 | 5 | 0.91 | 8/8 |
| family_childhood | 8 | 4 | 1.00 | 6/6 |
| memory_public | 8 | 4 | 1.00 | 9/10 |
| music_performance | 8 | 4 | 1.00 | 8/8 |
| race_ethnicity | 8 | 4 | 1.00 | 13/15 |
| diplomatic_international | 7 | 3 | 0.86 | 8/9 |
| borderlands | 6 | 3 | 1.00 | 5/6 |
| environmental | 6 | 3 | 1.00 | 11/12 |
| historiography_theory | 6 | 3 | 1.00 | 10/10 |
| material_consumption | 6 | 3 | 1.00 | 8/9 |
| medicine_health | 6 | 3 | 1.00 | 9/9 |
| migration_diaspora | 6 | 3 | 1.00 | 5/6 |
| slavery | 6 | 3 | 1.00 | 3/3 |
| sport_leisure | 6 | 3 | 1.00 | 3/3 |
| technology | 6 | 3 | 1.00 | 6/6 |
| gender_women | 5 | 2 | 0.80 | 5/5 |
| indigenous | 5 | 2 | 0.80 | 8/8 |
| law_crime | 5 | 2 | 0.80 | 6/6 |
| social | 5 | 2 | 0.80 | 28/31 |
| urban | 5 | 2 | 0.80 | 10/10 |
| carceral_policing | 4 | 2 | 1.00 | 5/5 |
| emotions | 4 | 2 | 1.00 | 4/4 |
| labour | 4 | 2 | 1.00 | 9/10 |
| maritime | 4 | 2 | 1.00 | 2/2 |
| nationalism | 4 | 2 | 1.00 | 9/10 |
| settler_colonialism | 4 | 2 | 1.00 | 3/4 |
| digital_methods | 2 | 1 | 1.00 | 1/1 |
| disability | 2 | 1 | 1.00 | 1/1 |
| sexuality_queer | 0 | 0 | n/a | 0/1 |

Never used in either pass: human_rights, other

## Region codes

| code | items with code in both / either |
|---|---|
| britain_ireland | 34/34 |
| brazil | 33/33 |
| united_states | 30/30 |
| france | 27/28 |
| canada | 19/19 |
| russia_eastern_europe | 11/11 |
| not_determinable | 8/9 |
| middle_east_north_africa | 8/8 |
| german_central_europe | 7/7 |
| east_asia | 6/6 |
| spanish_america | 6/6 |
| italy | 5/5 |
| global_transnational | 3/5 |
| south_asia | 4/4 |
| greece_balkans | 4/4 |
| europe_general | 3/3 |
| west_africa | 3/3 |
| central_east_africa | 3/3 |
| atlantic_world | 3/3 |
| mexico | 2/2 |
| southeast_asia | 2/2 |
| mediterranean | 2/2 |
| low_countries_nordic | 1/1 |
| oceania | 1/1 |
| iberia | 1/1 |
| caribbean | 1/1 |

## Period codes

| code | items with code in both / either |
|---|---|
| long_19th | 60/60 |
| c1914_1945 | 55/56 |
| c1945_1990 | 53/54 |
| early_modern | 45/45 |
| since_1990 | 16/18 |
| not_determinable | 14/15 |
| medieval | 13/13 |
| ancient | 10/11 |
| many_periods | 2/2 |

## Most frequently swapped primary subfields

Unordered pairs of disagreeing primaries; 'covered' = the other pass still listed it as secondary.

| pair | n | covered by secondary |
|---|---|---|
| cultural / intellectual | 1 | 1 |
| cultural / urban | 1 | 1 |
| art_visual / print_media | 1 | 1 |
| rural_agrarian / social | 1 | 1 |
| education / science | 1 | 1 |
| empire_colonial / indigenous | 1 | 1 |
| diplomatic_international / military | 1 | 1 |
| intellectual / rural_agrarian | 1 | 1 |
| political / religion | 1 | 1 |
| gender_women / law_crime | 1 | 1 |

## Most frequent region disagreements (pass1 set vs pass2 set)

| pass1 | pass2 | n |
|---|---|---|
| france | not_determinable | 1 |
| britain_ireland,united_states | britain_ireland,global_transnational,united_states | 1 |
| global_transnational,southeast_asia,spanish_america | southeast_asia,spanish_america | 1 |

## Most frequent period disagreements

| pass1 | pass2 | n |
|---|---|---|
| c1945_1990,since_1990 | not_determinable | 1 |
| c1945_1990 | c1945_1990,since_1990 | 1 |
| c1914_1945,c1945_1990 | c1945_1990 | 1 |
| ancient,long_19th | long_19th | 1 |
