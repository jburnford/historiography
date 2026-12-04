# Thesis topic codebook v2 (2026-12-03)

Code history doctoral theses by period studied, region studied and subfield from the TITLE ONLY, as a topic control independent of citations. Adapted from data/field-research/topic-model-2026-10-31/subfields.json (draft of 2026-10-31). v2 applies the pilot's recommended changes (see recommendations.md).

## Rules

- Code what the thesis studies, not where it was written. The awarding country is context only; never code it as the region unless the title points there or the title is about an unnamed local subject that can only be that country (then confidence at most medium).
- period: up to 3 codes. Code every bin the stated or clearly implied span overlaps. Use many_periods when the span crosses 4 or more bins or is explicitly long-run. Use not_determinable alone when no period can be inferred.
- region: up to 3 codes. Use global_transnational only for explicitly global, world or multi-continent subjects; atlantic_world for explicitly Atlantic subjects. Use not_determinable alone when no place can be inferred.
- place: the most specific places named or unambiguously implied in the title, in English, separated by '; ' (empty string if none).
- confidence: high = title states subject, place and period plainly; medium = one facet inferred; low = mostly guessed.
- primary: exactly one subfield code, the subfield the thesis would most likely be shelved under. social and cultural may NOT be primary; they are secondary-only. If the title gives no subject at all, primary = not_determinable. secondary: 0 to 2 further codes, not repeating primary.
- political is now narrow (parties, elections, leaders, legislatures, high politics). Government machinery, bureaucracy, public finance and policy implementation go to state_administration; protest, activism, reform and social movements go to activism_social_movements.
- region_basis: named = a place in the region is named in the title; inferred = region inferred from a person, institution, event or language in the title (or, for an unnamed local subject, the awarding country); not_determinable = region code is not_determinable.
- uninformative: true when the title alone gives too little to code at least two of the three facets (for example a metaphorical title with no subtitle).
- not_history: true when the title suggests the thesis is not a history thesis at all (for example present-day law, management, engineering, medicine or education practice with no historical subject). Still code it as best you can.

## Period studied (max 3)

| code | label | definition |
|---|---|---|
| `ancient` | Ancient | To about 500 CE. |
| `medieval` | Medieval | About 500 to 1500. |
| `early_modern` | Early modern | About 1500 to 1800. |
| `long_19th` | Long nineteenth century | About 1800 to 1914. |
| `c1914_1945` | 1914 to 1945 | First World War, interwar years and Second World War. |
| `c1945_1990` | 1945 to 1990 | Postwar decades and the Cold War. |
| `since_1990` | Since 1990 | 1990 to the present. |
| `many_periods` | Spans many periods | Long-run study crossing four or more of the bins above. |
| `not_determinable` | Not determinable | No period can be inferred from the title. |

## Region studied (max 3)

| code | label | definition |
|---|---|---|
| `canada` | Canada | Canada and its predecessors (New France, British North America), including Quebec and the North. |
| `united_states` | United States | The United States and the colonies that became it. |
| `britain_ireland` | Britain and Ireland | England, Scotland, Wales and Ireland. |
| `france` | France | France (metropolitan) and its regions. |
| `german_central_europe` | German lands and Central Europe | Germany, Austria, Switzerland, the Holy Roman Empire, Habsburg Central Europe, Czech lands. |
| `low_countries_nordic` | Low Countries and Nordic countries | Netherlands, Belgium, Luxembourg, Scandinavia, Finland, Iceland, the Baltic Sea world. |
| `iberia` | Iberia | Spain and Portugal (metropolitan). |
| `italy` | Italy | Italy and its predecessor states, including Rome as a city. |
| `greece_balkans` | Greece and the Balkans | Greece (ancient and modern), the Balkans, Byzantium, Ottoman Europe. |
| `russia_eastern_europe` | Russia, USSR and Eastern Europe | Russia, the Soviet Union, Poland, Ukraine, the Baltic states, Hungary and Central Asia. |
| `mediterranean` | Mediterranean world | The Mediterranean as a whole, including the Roman Empire or classical world when not one country. |
| `europe_general` | Europe (general) | Europe as a whole or several European regions together. |
| `mexico` | Mexico | Mexico and New Spain's Mexican core. |
| `spanish_america` | Spanish America (other) | Spanish-speaking Central and South America other than Mexico; Latin America in general. |
| `brazil` | Brazil | Brazil, colonial and national. |
| `caribbean` | Caribbean | Caribbean islands and the Guianas. |
| `west_africa` | West Africa | West Africa and the Sahel. |
| `central_east_africa` | Central and East Africa | Central Africa, East Africa and the Horn. |
| `southern_africa` | Southern Africa | South Africa and its neighbours; Africa in general goes here only if southern, else use the closest region. |
| `middle_east_north_africa` | Middle East and North Africa | The Arab world, Iran, Turkey and Anatolia, Israel/Palestine, the Ottoman Empire as a whole, North Africa. |
| `south_asia` | South Asia | India, Pakistan, Bangladesh, Sri Lanka, Nepal. |
| `east_asia` | East Asia | China, Japan, Korea, Taiwan, Mongolia. |
| `southeast_asia` | Southeast Asia | Indonesia, the Philippines, Vietnam, Thailand, Malaysia and neighbours. |
| `oceania` | Oceania | Australia, New Zealand and the Pacific Islands. |
| `atlantic_world` | Atlantic world | Explicitly Atlantic subjects linking Europe, Africa and the Americas. |
| `global_transnational` | Global or transnational | World, global or multi-continent subjects; international organisations. |
| `not_determinable` | Not determinable | No region can be inferred from the title. |

## Region basis

| code | label | definition |
|---|---|---|
| `named` | Named in title | A place in the coded region is named in the title. |
| `inferred` | Inferred | Region inferred from a person, institution, event or language, or from the awarding country for an unnamed local subject. |
| `not_determinable` | Not determinable | Region is not_determinable. |

## Subfield (1 primary + up to 2 secondary; * = secondary-only)

| code | label | definition |
|---|---|---|
| `political` | Political (parties, elections, leaders) | Parties, elections, political leaders, legislatures, high politics and contests for political power. |
| `state_administration` | State and administration | Government machinery: bureaucracy, civil service, public finance and taxation, local government, policy-making and implementation, state formation. |
| `activism_social_movements` | Activism and social movements | Protest, radicalism, reform campaigns, revolutionary and civil-rights movements, activists and organised dissent. |
| `diplomatic_international` | Diplomatic and international | Relations between states: diplomacy, foreign policy, treaties, international organisations, alliances. |
| `military` | Military and war | War, armed forces, soldiers and veterans, strategy, conscription and societies at war. |
| `economic_business` | Economic and business | Economies, trade, markets, money, finance, industrialisation, firms, merchants and enterprise. |
| `labour` | Labour and working class | Workers and work, trade unions, strikes, labour movements and working-class life. |
| `social` * | Social | Social structure and everyday life: class, communities, demography, poverty, welfare and social institutions. |
| `cultural` * | Cultural | Meanings, representations, symbols, rituals, identities and popular culture. |
| `intellectual` | Intellectual and ideas | Ideas, thinkers, texts, political thought, philosophy, ideologies and intellectual networks. |
| `religion` | Religion | Religion, churches, clergy, missions, belief and devotion, religious communities, secularisation. |
| `gender_women` | Gender and women | Women's lives, work and activism; masculinity and femininity; gender relations and gendered power. |
| `sexuality_queer` | Sexuality and queer | Sexuality, sexual regulation and LGBTQ lives. |
| `family_childhood` | Family and childhood | Families, households, marriage, children, childhood, youth and generations. |
| `race_ethnicity` | Race and ethnicity | Race and racism, racial thought, Black history, ethnic communities and ethnic identity. |
| `slavery` | Slavery and emancipation | Enslavement, slave trades, enslaved people's lives and resistance, abolition and emancipation. |
| `indigenous` | Indigenous | Indigenous peoples' histories, nations, communities, treaties, land and governance. |
| `settler_colonialism` | Settler colonialism | Settler societies and dispossession: land taking, settlement, removal, settler state formation. |
| `empire_colonial` | Empire and colonialism | Empires, colonial rule and administration, imperial networks, anti-colonialism and decolonisation. |
| `migration_diaspora` | Migration and diaspora | Immigrants, emigrants, refugees, diasporas, exile and migration policy. |
| `urban` | Urban | Cities and towns: urban growth, planning, neighbourhoods, municipal politics and urban life. |
| `rural_agrarian` | Rural and agrarian | Farming, peasants, land tenure, rural communities and agrarian change. |
| `environmental` | Environmental | People and the natural world: land, water, climate, animals, resources, conservation. |
| `science` | Science | Scientific knowledge, scientists, scientific institutions, expeditions and the making of science. |
| `medicine_health` | Medicine and health | Disease, epidemics, medicine, healers, hospitals, public health, psychiatry and bodies. |
| `technology` | Technology | Machines, infrastructure, engineering, transport and communication systems. |
| `education` | Education | Schools, universities, teachers, curricula, literacy and educational policy. |
| `law_crime` | Law and crime | Law, courts, legal institutions, legal thought, crime and criminal justice. |
| `carceral_policing` | Carceral and policing | Police, prisons, punishment, asylums as confinement, surveillance and internment. |
| `print_media` | Media, print and book history | Newspapers, books, publishing, reading, broadcasting, film and other media. |
| `art_visual` | Art, architecture and visual culture | Visual art, architecture, photography, images and design as historical subjects. |
| `music_performance` | Music and performance | Music, theatre, dance, festivals and performance. |
| `sport_leisure` | Sport and leisure | Sport, games, recreation, tourism and leisure. |
| `memory_public` | Memory, heritage and public history | How the past is remembered: commemoration, monuments, museums, heritage, archives and public history. |
| `historiography_theory` | Historiography and theory | The writing of history: historians, schools, method, teaching of history and philosophy of history. |
| `digital_methods` | Digital methods | Digital, computational or quantitative-method history as the thesis's stated focus. |
| `disability` | Disability | Disabled people's lives, institutions for disability and the social meaning of impairment. |
| `emotions` | Emotions | Feelings, emotional norms and emotional communities. |
| `material_consumption` | Food, material culture and consumption | Food and drink, objects, goods, shopping, consumers and fashion. |
| `maritime` | Maritime | Seas, ships, sailors, fishing, ports and maritime trade. |
| `borderlands` | Borderlands and frontiers | Borders, frontiers and borderland societies as the subject. |
| `nationalism` | Nationalism and nation-building | Nations and nationalism, national identity, nation-building and national movements. |
| `human_rights` | Human rights and humanitarianism | Rights claims, human rights movements, humanitarian aid and relief. |
| `violence_genocide` | Violence, genocide and the Holocaust | Holocaust, genocide, massacres, pogroms, terror, political and collective violence. |
| `jewish_history` | Jewish history | Jews and Jewish communities, Judaism, antisemitism, Zionism. |
| `not_determinable` | Not determinable | The title gives no subject that can be coded. |

Changes from v1: political narrowed and split (state_administration, activism_social_movements); violence_genocide and jewish_history added; social and cultural secondary-only; other dropped, not_determinable added; region_basis field; not_history flag.

## Other fields

- `place`: free text, specific places named in the title, in English.
- `confidence`: high / medium / low.
- `uninformative`, `not_history`: true/false.
