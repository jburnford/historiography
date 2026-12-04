# Codebook v2 re-test on the pilot 200 (one pass)

Items returned: 200 of 200. Compared with v1 pass 1 (`pass1.json`). Same model and settings; v2 schema (`output-schema-v2.json`).

- period identical v1→v2: 0.97; region identical: 0.99
- primary unchanged: 167 of 200
- region_basis: named 161, inferred 31, not_determinable 8
- flagged not_history: 9; uninformative: 3

## Where the 30 former `political` primaries went

| v2 primary | n |
|---|---|
| political | 15 |
| state_administration | 7 |
| activism_social_movements | 5 |
| military | 1 |
| print_media | 1 |
| family_childhood | 1 |

## Where former `social` / `cultural` primaries went

| v1 primary | v2 primary | n |
|---|---|---|
| cultural | intellectual | 2 |
| cultural | print_media | 2 |
| cultural | music_performance | 2 |
| cultural | empire_colonial | 1 |
| cultural | urban | 1 |
| social | labour | 1 |
| social | urban | 1 |
| cultural | nationalism | 1 |

## v2 primary counts (new codes marked)

| code | n |
|---|---|
| religion | 18 |
| political | 16 |
| intellectual | 13 |
| economic_business | 11 |
| print_media | 11 |
| state_administration (new) | 9 |
| empire_colonial | 8 |
| rural_agrarian | 8 |
| military | 8 |
| art_visual | 7 |
| science | 6 |
| activism_social_movements (new) | 6 |
| music_performance | 6 |
| urban | 5 |
| family_childhood | 5 |
| education | 5 |
| memory_public | 4 |
| slavery | 3 |
| environmental | 3 |
| historiography_theory | 3 |
| technology | 3 |
| labour | 3 |
| migration_diaspora | 3 |
| race_ethnicity | 3 |
| diplomatic_international | 3 |
| gender_women | 3 |
| borderlands | 3 |
| material_consumption | 3 |
| nationalism | 3 |
| carceral_policing | 2 |
| settler_colonialism | 2 |
| sport_leisure | 2 |
| emotions | 2 |
| indigenous | 2 |
| medicine_health | 2 |
| law_crime | 2 |
| disability | 1 |
| digital_methods | 1 |
| violence_genocide (new) | 1 |
| maritime | 1 |

New codes in any position: activism_social_movements 17, jewish_history 2, not_determinable 0, state_administration 34, violence_genocide 1

## All former political items

| item | title | v1 | v2 |
|---|---|---|---|
| T126 | Energizing the Right: Economy, Ecology, and Culture in the 1970s US Energy Crisis | political [environmental, economic_business] | political [economic_business, environmental] |
| T168 | The influence of the Orange lodges on Irish and British politics, 1795-1836. | political [religion] | political [religion] |
| T169 | The Administrations Of Loris-melikov And Ignatiev, 1880-1882. | political [] | state_administration [political] |
| T171 | Les transformations politiques au Niger, 1958-1960 | political [empire_colonial] | political [empire_colonial, state_administration] |
| T200 | The China Democratic League And Chinese Politics, 1939-1947. | political [] | political [] |
| T265 | The French Left and the New Deal (1932-1936) ; La gauche française et le New Deal (1932-1936) ; The French Left and the New Deal (1932-1936): A thesis submitted in partial fulfillment (...) | political [intellectual] | political [intellectual, state_administration] |
| T295 | Cidade “verde” ou cidade “vermelha”: AIB e ANL em Petrópolis | political [] | political [activism_social_movements] |
| T318 | Maria aragão: a trajetória de uma médica e militante comunista no brasil do século xx | political [medicine_health, gender_women] | activism_social_movements [medicine_health, gender_women] |
| T441 | Poitou and the French west lands between France and England from 1337 to 1415 ; Le Poitou et les Pays de l'Ouest entre la France et l'Angleterre, 1337-1415 | political [military, diplomatic_international] | political [military, diplomatic_international] |
| T501 | CONSELHO GERAL DE PROVÍNCIA: espaço de experiência política na Bahia 1828-1834 | political [] | political [state_administration] |
| T503 | The French Legion of veterans : ordinary sociabilities and political commitment during the National Revolution (1940-1945) ; La Légion française des combattants : sociabilités ordinaires (...) | political [military, social] | military [social, political] |
| T583 | The French Revolution and English Reform | political [intellectual] | activism_social_movements [political] |
| T597 | Le pouvoir d’informer : écriture, transmission et usages politiques de l’information autour de la maison des princes de Condé (vers 1630 - vers 1670) | political [print_media] | print_media [political] |
| T607 | Scottish public opinion and the making of the Union of 1707. | political [] | political [state_administration] |
| T611 | Prelude to statehood : the southwest territory, 1790-1796 | political [settler_colonialism] | state_administration [political] |
| T646 | Canada's Disarmers: The Complicated Struggle Against Nuclear Weapons, 1959-1963 | political [military, diplomatic_international] | activism_social_movements [military] |
| T651 | Ulster Unionism and America, 1880-1920 | political [nationalism] | political [nationalism] |
| T670 | The Tây Sơn uprising: society and rebellion in late eighteenth-century Việt Nam, 1771-1802 | political [social, military] | activism_social_movements [social, political] |
| T674 | Projetos para as novas gerações: juventudes e relações de força na política brasileira (1926-1945) | political [family_childhood] | family_childhood [political] |
| T682 | The formation of the Ukrainian Republic in the First World War, 1917-1918. | political [nationalism, military] | state_administration [nationalism, political] |
| T696 | Divided power and deliberation: decision-making procedures in the Greek City-States (434-150 B.C.) | political [] | political [state_administration] |
| T782 | Local powers in Upper Mesopotamia : composition, organisation and administration of the Middle- and Neo-Assyrian Empire (14th-18th centuries BC) ; Les pouvoirs locaux en Haute Mésopotamie (...) | political [empire_colonial] | state_administration [empire_colonial] |
| T786 | The government is seeking a mandate : the Liberal Party of Canada’s use of democratic rhetoric in the interwar years, 1919–1940 | political [intellectual] | political [intellectual] |
| T796 | Radical Ambition: A Portrait of the Toronto New Left, 1958-1985 | political [intellectual] | activism_social_movements [intellectual] |
| T838 | "Fare well to all Radicals": Redeeming Tennessee, 1869-1870 | political [race_ethnicity] | political [race_ethnicity] |
| T840 | The Chinese Revolution On the Tibetan Frontier: State Building, National Integration, and Socialist Transformation, Zeku (Tsékhok) County, 1953-58 | political [borderlands, nationalism] | state_administration [borderlands, nationalism] |
| T902 | The evolution of the English Party in Scotland, 1513-1544. | political [diplomatic_international] | political [diplomatic_international] |
| T924 | Gouverner les rebelles : une histoire provinciale de la Mahdiyya au Soudan-Est (1883-1891) | political [religion] | state_administration [religion, activism_social_movements] |
| T982 | That barbarous and mountainous country: the Highlands and government 1745-1760 | political [] | state_administration [political] |
| T983 | The Portuguese communist party and the colonial issue, 1921-1974. ; Le Parti communiste portugais et la question coloniale, 1921-1974. | political [empire_colonial] | political [empire_colonial] |

## Other items whose primary changed

| item | title | v1 | v2 |
|---|---|---|---|
| T114 | Indian Princes As Imperial Politicians 1914-1939. | empire_colonial [political] | political [empire_colonial] |
| T152 | Anglo-American relations with the Chinese in Shanghai, 1860-1875 : a study in cultural conflict | cultural [empire_colonial, race_ethnicity] | empire_colonial [cultural, diplomatic_international] |
| T176 | La Cappadoce et le Pont dans le 12e livre de la Géographie de Strabon. Aux origines d'une identité | cultural [intellectual] | intellectual [cultural, race_ethnicity] |
| T222 | "príncipe dos municípios": a invenção da identidade de são caetano do sul (1948-1957) | cultural [urban] | urban [cultural] |
| T270 | Occupational expansion, fertility decline and recruitment to the professions in Scotland 1850-1914 (with special reference to the chartered accountants of Edinburgh) | social [labour, family_childhood] | labour [social, family_childhood] |
| T279 | Etude démographique économique et sociale de la cité de Toulon du début du XVème siècle au premier tiers du XVIème siècle (1535) | social [economic_business, urban] | urban [social, economic_business] |
| T281 | Le pouvoir de l'ombre : l'imaginaire du complot durant la Révolution française (1789-1801) | cultural [political, intellectual] | intellectual [cultural, political] |
| T388 | Il était une fois la fin du monde...Histoire culturelle du genre post-apocalyptique | cultural [] | print_media [cultural] |
| T396 | Treblinka (1942-1943) : lieu paradigmatique de la ''Solution Finale'' de la question juive : rendre compte des limites de l'extrême : essai de réinscription dans l'histoire | race_ethnicity [historiography_theory, carceral_policing] | violence_genocide [jewish_history, historiography_theory] |
| T430 | Late-20th Century Consumer Advocacy, Pharmaceuticals, and Public Health: Public Citizen's Health Research Group in Historical Perspective | medicine_health [material_consumption, political] | activism_social_movements [medicine_health, material_consumption] |
| T491 | The English State Lottery-Loan and the Origins of Modern Public Finance in the Atlantic World, 1694 - 1826 | economic_business [political] | state_administration [economic_business] |
| T511 | Favelas ecológicas: passado, presente e futuro da favela turística | sport_leisure [urban, environmental] | urban [sport_leisure, environmental] |
| T598 | Royal administration and the keeping of the seas, 1422-1485 | maritime [political, military] | state_administration [maritime, military] |
| T698 | Politics of magnificence in Ferrara, 1405-1505: a study in the socio-political implications of Renaissance spectacle | cultural [political, music_performance] | music_performance [political, cultural] |
| T743 | The philosophy of agriculture; the promise of the intellect in Ontario farming, 1835-1914. | intellectual [rural_agrarian] | rural_agrarian [intellectual] |
| T819 | The Soviet-Afghan War in Russian Literature | cultural [military] | print_media [military, cultural] |
| T943 | O Samhain Go Bealtaine: Folklores, myths and origins of the Irish May festival ; O Samhain Go Bealtaine : Folklores, mythes et origines de la fête de mai en Irlande | cultural [music_performance, religion] | music_performance [cultural, religion] |
| T984 | Sights and Sounds of Cubanidad: Race, Nation, and the Arts in Cuba, 1938-1958 | cultural [race_ethnicity, nationalism] | nationalism [race_ethnicity, cultural] |
