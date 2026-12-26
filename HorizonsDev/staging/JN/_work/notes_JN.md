# JN - "the Field Note" (round 14, Part I thread; author r14-th5, 2026-12-05)

Generator `_work\gen_jn.py` (+ `emit_th5.py`, the writer shared by JE JN JU); own verifier `_work\verify_th5.py JN`;
fetch helpers `_work\fetch.py`, `g.py`, `slowfetch.py` (lists `list1.txt`, `list2.txt`); fetched source texts in
`_work\src\` (first line of each = its URL).
Written: `Modules\Horizons\Horizons_JN_CIV4BuildingInfos.xml`, `XML\GameText\Modules\Horizons\Horizons_JN_CIV4GameText.xml`,
`techs_JN.tsv` (batch root, as the model RK), `_work\art_JN.tsv` (17 icons + 3 splashes), `_work\table_jn.md`.

## 1. The list (every name claimed for JN with `names_r14.py --mine JN`; `--batch JN`: 0 clashes)

Technologies (plan rows, unchanged): Ethnography (Industrial, col 89, cost_col 68) > Participant Observation (Atomic,
col 106, cost_col 76) > Cultural Repatriation (Atomic, col 125, cost_col 85) and Cross-Cultural Survey (Atomic, col 125,
cost_col 85). No technology effect (all four `effects` empty).

| Type | name | kind | tech | iCost | gates | effect | chain |
|---|---|---|---|---|---|---|---|
| BUILDING_HZ_ETHNOGRAPHIC_MUSEUM | Ethnographic Museum | REG | Ethnography | 800 | Museum in city | +2 research, +3 culture, tourism 3, education 2 | replaced by Museum of World Cultures |
| BUILDING_HZ_ETHNOLOGICAL_SOCIETY | Ethnological Society | REG | Ethnography | 800 | - | +3 research, Great Scientist 1, education 3 | capstone prerequisite |
| BUILDING_HZ_EXPEDITION_OUTFITTER | Expedition Outfitter | REG | Ethnography | 800 | - | +2 gold, explorer units +25 percent production and 3 experience | - |
| BUILDING_HZ_PITT_RIVERS_MUSEUM | Pitt Rivers Museum | WW | Ethnography | 4800 | pop 9, Ethnographic Museum or Museum of World Cultures | +5 research, +6 culture (doubles), +10 percent research, every Ethnographic Museum and Museum of World Cultures +1 research +1 culture, Great Scientist 2, education 8, tourism 4 | - |
| BUILDING_HZ_FIELD_STATION | Field Station | REG | Participant Observation | 1130 | - | +3 research, +2 culture, education 3 | - |
| BUILDING_HZ_PHONOGRAM_ARCHIVE | Phonogram Archive | REG | Participant Observation | 1130 | - | +2 research, +3 culture, education 2, tourism 1 | - |
| BUILDING_HZ_DEPARTMENT_OF_ANTHROPOLOGY | Department of Anthropology | REG | Participant Observation | 1130 | University in city | +3 research, +5 percent research, education 5 | capstone prerequisite |
| BUILDING_HZ_MUSEE_DE_LHOMME | Musee de l'Homme | WW | Participant Observation | 6780 | pop 10, Department of Anthropology | +8 research, +6 culture, +4 espionage, +10 percent research, every Field Station +2 research, Great Scientist 3, education 8, tourism 3 | - |
| BUILDING_HZ_AREA_FILES_CENTRE | Area Files Centre | REG | Cross-Cultural Survey | 1685 | - | +4 research, +2 espionage, +10 percent research, education 4 | - |
| BUILDING_HZ_ETHNOGRAPHIC_FILM_UNIT | Ethnographic Film Unit | REG | Cross-Cultural Survey | 1685 | - | +2 research, +4 culture, education 3, tourism 2 | - |
| BUILDING_HZ_CAPSTONE_FIELD_NOTE | Institute of Ethnology | NW (capstone) | Cross-Cultural Survey | 3370 | 2 Ethnological Societies + 2 Departments of Anthropology, `bForceNoPrereqScaling` | every Ethnological Society, Department of Anthropology, Area Files Centre +1 research; every Film Unit +1 culture; +4 research, +2 culture, education 6 | - |
| BUILDING_HZ_MUSEUM_OF_WORLD_CULTURES | Museum of World Cultures | REG | Cultural Repatriation | 1685 | Ethnographic Museum | +1 happy, +2 research, +4 culture, +15 percent culture, tourism 4, education 3 | from Ethnographic Museum |
| BUILDING_HZ_COMMUNITY_HERITAGE_CENTRE | Community Heritage Centre | REG | Cultural Repatriation | 1685 | - | +2 happy, +3 culture, crime -3, education 2 | - |

## 2. Numbers and decisions

- Prices: `cost_r14.py check` 13 ok, 0 PRICE / WEAK. Pitt Rivers value 39.8 vs Industrial 27.0 (1.47 x, under the
  1.6 ceiling); Musee de l'Homme 45.6 vs Atomic 35.5 (1.28 x); capstone 28.7 vs 1.5 x 5.24 x 3370 / 1000 = 26.5 (1.08 x;
  no wonder among its prerequisites, so the investment is its own iCost).
- One chain only (plan): Ethnographic Museum -> Museum of World Cultures, written as in JE (`ReplacementBuildings` on the
  older, the older in the newer's `PrereqOrBuildings`; no `ObsoleteTech`). Pitt Rivers needs either member. Capstone
  prerequisites (Ethnological Society, Department of Anthropology) are never replaced, never obsolete.
- Plan effect phrases changed (intent kept): Expedition Outfitter "cheaper explorers and expeditions" = explorer units
  +25 percent production and 3 free experience (`UnitCombatProdModifiers`, `UnitCombatFreeExperiences` on
  UNITCOMBAT_EXPLORER); Field Station "+relations with minor peoples" = research / culture / education (no live
  mechanism for minor-people relations in BuildingInfo); Area Files Centre "+diplomacy" = espionage (knowledge of
  foreign ways); Museum of World Cultures "+happiness of minorities" = +1 happy; Community Heritage Centre "stability in
  cities of foreign culture" = +2 happy, crime -3.
- Wonder dates vs thread techs (decision 12): Pitt Rivers 1884 on an Industrial tech, Musee de l'Homme 1937 on an Atomic
  tech - neither more than one era early; both stay.
- Live Types used: BUILDING_MUSEUM, BUILDING_UNIVERSITY (never obsolete, never replaced), UNIT_SCIENTIST,
  UNITCOMBAT_EXPLORER, PROPERTY_EDUCATION / TOURISM / CRIME. No other batch's new Type.
- Tone: living peoples in museum-label tone; takings (war, colonial rule, graves, confiscation of 1921) and returns
  (U'mista, Royal Ontario Museum 1988, NAGPRA 1990, Horniman 2022, Pitt Rivers 2020, Sakalava skulls 2025) said plainly.
  Malinowski's word "native" (1922) kept only inside his quotation, with a note in quote_source.

## 3. Sources (fetched 2026-12-05; Wikipedia plain extracts and pages in `_work\src\`)

- Herodotus / Tacitus as starting points, G. F. Mueller and the Second Kamchatka Expedition 1733-43, Schloezer and
  Gatterer at Goettingen: en.wikipedia.org/wiki/Ethnography.
- Societies Paris 1839 (W. F. Edwards), New York 1842, London 1843 as offshoot of the Aborigines' Protection Society
  (founded by Quakers), Hodgkin and the BAAS questionnaire 1841, merger 1871 with the Anthropological Society of London:
  en.wikipedia.org/wiki/Ethnological_Society_of_London.
- Notes and Queries 1874, Tylor, editions to the sixth in 1951, "travellers and non-specialists":
  en.wikipedia.org/wiki/Notes_and_Queries_on_Anthropology.
- Malinowski (LSE 1910, June 1914 departure, Aug 1914 - Mar 1915 Mailu, expeditions May 1915 - May 1916 and Oct 1917 -
  Oct 1918, Kula, students at LSE): en.wikipedia.org/wiki/Bronislaw_Malinowski; Argonauts text (quotation, "camping
  right in their villages", base for stores): gutenberg.org/cache/epub/55822/pg55822.txt.
- Cushing and the Zuni; Mead 1928, Evans-Pritchard 1940: en.wikipedia.org/wiki/Participant_observation.
- Boas (Baffin Island 1883, lived and worked closely with the Inuit; emigrated 1887; Columbia 1899; cultural relativism;
  opponent of scientific racism; students founding departments): en.wikipedia.org/wiki/Franz_Boas.
- Pitt Rivers Museum (1884, ~22,000 items, lecturer condition, Tylor Reader 1885, Balfour, building at the rear of the
  natural history museum, typological arrangement and deed of gift, >600,000 items, closure 17 Mar - 22 Sep 2020 and
  removal of human remains incl. tsantsas, meetings on repatriation, Haida house post 11.36 m):
  en.wikipedia.org/wiki/Pitt_Rivers_Museum.
- Musee de l'Homme (Trocadero museum, Rivet director 1928, palace demolished 1935, Chaillot / 1937 Exposition, Passy wing,
  Kipling's If on the door 14 June 1940, resistance group, quai Branly 2006, reopened Oct 2015, "Humanity is one and
  indivisible", March 2025 Sakalava skulls): en.wikipedia.org/wiki/Mus%C3%A9e_de_l%27Homme; Rivet (Institut d'ethnologie
  with Mauss and Levy-Bruhl, "1926" there): en.wikipedia.org/wiki/Paul_Rivet.
- Berlin Ethnologisches Museum (Bastian, Africa collection 7,000 objects at the Berlin Conference, +50,000 in the colonial
  era; Phonogramm-Archiv 1893-1954, >16,000 wax cylinders, UNESCO Memory of the World 1999; with the Sound Archive >150,000
  recordings): smb.museum/en/museums-institutions/ethnologisches-museum/collection-research/about-the-collection/.
- Ethnographic film (Regnault 1895, Haddon Torres Strait 1898, Spencer 7,000 feet, Flaherty, Bateson and Mead 1930s,
  Rouch 1950s): en.wikipedia.org/wiki/Ethnographic_film; Nanook 1922, Ungava / northern Quebec, staged sequences:
  en.wikipedia.org/wiki/Nanook_of_the_North.
- HRAF (1935 Institute of Human Relations, May and Murdock, OCM and OWC, incorporated in Connecticut 1949 with Harvard,
  Oklahoma, Penn, Washington, Yale; joined within the year by Chicago, North Carolina, USC; 5 x 8 inch slips until 1958;
  microfiche; CD-ROM 1993; online 1997): hraf.yale.edu/about/history-and-development/.
- Bureau of American Ethnology (1879 act of Congress, Interior -> Smithsonian, Powell, staff Cushing / Mooney / M. C.
  Stevenson, Boas a collaborator, merged 1965, National Anthropological Archives 1968):
  en.wikipedia.org/wiki/Bureau_of_American_Ethnology.
- NAGPRA 1990, the "dignity and respect" finding, lineal descendants / Indian Tribes / Native Hawaiian organizations:
  nps.gov/subjects/nagpra/index.htm. Repatriation overview (UNESCO 1970, Sarr-Savoy report 2018, Horniman 72 objects
  Nov 2022): en.wikipedia.org/wiki/Repatriation_(cultural_property).
- Potlatch collection (Village Island 1921, 45 arrested, goods to Ottawa and Toronto, 33 pieces sold to Heye, Section 149
  deleted 1951, national museum return, U'mista Society 1974, ROM 1988, museums at Cape Mudge and Alert Bay):
  umista.ca/pages/collection-history; ban 1885-1951, centre opened November 1980, regalia shown at U'mista and the
  Nuyumbalees Museum: umista.ca/pages/about-us.

## 4. Quotations (techs_JN.tsv column quote_source)

| tech | quotation | check |
|---|---|---|
| Ethnography | "...each race of men ... thus all think that their own customs are by far the best." - Herodotus III.38 (Macaulay) | verbatim in Gutenberg ebook 2707 |
| Participant Observation | "This goal is, briefly, to grasp the native's point of view ..." - Malinowski 1922 | verbatim in Gutenberg ebook 55822 |
| Cultural Repatriation | "...must at all times be treated with dignity and respect." - Congress, NAGPRA 1990 | as the NPS page prints it |
| Cross-Cultural Survey | "No man ever looks at the world with pristine eyes. ..." - Benedict, Patterns of Culture 1934 | Wikiquote "Ruth Benedict" |

## 5. Checks (last run 2026-12-05)

- `validate_r14.py ...\staging\JN`: ERRORS 0, WARNINGS 0.
- `cost_r14.py check ...\staging\JN`: 13 ok, 0 PRICE / WEAK.
- `names_r14.py --batch JN`: 0 clashes.
- `verify_th5.py JN`: 13 buildings, 4 techs, 0 findings.

## 6. Doubts / for the coordinator

- Capstone, decisions 23 / 25: counting copies the inclusive bar is 1.5 x 5.24 x (3370 + 2 x 800 + 2 x 1130) / 1000 =
  56.8, value 28.7, ratio 0.51 - left for the one capstone pass at the end, as decision 23 says.
- Second-hand quotations for the reviewer (decision 20): the NAGPRA words are Congress's as the NPS page prints them;
  Benedict's is as Wikiquote gives it (Patterns of Culture is not on Project Gutenberg).
- Decision 19: every person named in the texts is dead; the authors of the 2018 French report are not named.

- Institut d'ethnologie: the plan says 1925, the fetched Rivet article 1926; the capstone text says "the mid-1920s".
- "U'mista" is commonly glossed as the return of something important; the centre's own pages fetched did not state it in
  text, so it is not used.
- The Expedition Outfitter's explorer bonus uses UnitCombatProdModifiers / UnitCombatFreeExperiences (schema-valid, the
  validator accepts them); whether UNITCOMBAT_EXPLORER covers every explorer-type unit was not checked unit by unit.
