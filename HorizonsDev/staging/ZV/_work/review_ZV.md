# Review of batch ZV (13 ladder rungs) - r14-rev-c, 2026-12-05

Pre-review generator kept as `_work\gen_zv.py.pre_review`. Reviewer tools in `_work`: `rev_ai_zv.py` (AI climb check per city
count, with what-if overrides), `rev_fact.py` + `rev_checks_zv*.txt` (my own page fetches into `_work\rev_src\`).

## 1. Rebuild and re-check

| check | before | after |
|---|---|---|
| `gen_zv.py` | byte-identical to the staged XML (md5 7ef0fb8c / e91db9ab) | regenerated (c9ce948d / 53f57171) |
| `names_r14.py --batch ZV` | 0 clashes | 0 clashes |
| `validate_r14.py staging\ZV` | `ERRORS: 0  WARNINGS: 3` | `ERRORS: 0  WARNINGS: 5` (+2: `iAIWeight` 1 on Functional City and Flexible Response, deliberate, section 4) |
| `cost_r14.py check` | 0 buildings, nothing to price | same |
| `verify_civ_r14.py ZV` | 0 errors | 0 errors |
| `ladder_r14.py` (player view, S16 / L160) | every step WINS | every step WINS |

## 2. Against the plan

All 13 V1 rows of `plan\civics_r14.tsv` are written, on the planned technologies (live or planned round-14 techs, columns
76-165, none `bGlobal`, none disabled; validator R14-CUTOFF / R14-HOME clean). Category counts after ZV+ZW+ZX: Family,
Urbanism, Doctrine 15, Language 19 - no category past 21. New Types only in `Horizons_ZV_CIV4CivicInfos.xml`, no merge entry.

## 3. Engine: every tag is read for civics and does what the text says

Read `CvCivicInfo::read` (`c2cbuild15\Sources\CvInfos.cpp` 9201-9771): every tag of the batch is read there
(`iGreatPeopleRateModifier`, `iExtraHealth`, `iCivicHappiness`, `iPopulationgrowthratepercentage`, the four maintenance
modifiers, `iLargestCityHappiness`, `iCivicPercentAnger`, `iGreatGeneralRateModifier`, `iExpInBorderModifier`,
`iWarWearinessModifier`, `iNationalCaptureResistanceModifier`, `YieldModifiers`, `CommerceModifiers`,
`CapitalCommerceModifiers`, `SpecialistExtraCommerces` (positional lists), `BuildingHappinessChanges` and
`UnitCombatProductionModifiers` (`SetVariableListTagPair`, type then value), `BuildingProductionModifiers`
(`m_aBuildingProductionModifier.read`), `CivicAttitudeChanges` (CivicType, value, reason - the order 9732-9767 reads),
`Flavors`, `iAIWeight`). No dead tag (`iLandmarkHappiness`, `iCorporationSpreadRate`, `iInflation` ...) is used. Every
building / unit combat / civic name resolves (validator identifiers; the building list is the one an unknown name would
silently re-target - all 12 names live and alive in their rung's era, author's table checked against `hz_refs_r14.json`
by `verify_civ_r14.py`). Strategy texts match the lines (re-read all 13; one updated with its line, below).

## 4. Ladders and the AI (decision 21) - what I changed

Method: round 11's model (`ladder_r11.value`, AI side, peace) for AIs of 2 / 5 / 10 / 20 / 50 / 100 / 160 cities; a rung
must rate strictly above the best earlier rung at its own column (`CvPlayerAI.cpp` 17398), and the next live rung must
then still rate above it. Checked against the engine's integer terms where margins were small (`AI_civicValue`
13236-13262 base and weight, 13621 unit combats `(v*2)/3`, 13632 buildings `(v*2)/5`, 14311 war weariness
`-(W*C)/50`, 14380-14408 commerce with espionage `x espionage weight / 500`): flat lines decide small AIs.

Found (before): Torus Planning skipped by AIs of every size (-2 .. -62 under Arcological Planning); Town and Country
Planning (live) tied the new Functional City at 2-5 cities; Mission Command (live) tied the new Corps System (identical
unit and building lists - its only extra lines, XP in borders and war weariness, are worth 0 to a peaceful small AI);
AirLand Battle tied Flexible Response and Networked Forces (live) tied AirLand Battle in the engine's integer arithmetic
up to about 9 cities; Family Allowances cleared Protected Childhood by only 1-2 at 2-5 cities.

| civic | change | why |
|---|---|---|
| Torus Planning | `iAIWeight` 3 -> 7 | weight window +2.4 .. +6.1 over 3; 7 = middle: margin over Arcological Planning +5 / +40 / +344 (2 / 20 / 100 cities), Orbital Megalopolis still above it |
| Functional City | `iAIWeight` 2 -> 1, research +1 -> +2 | Great Renovation (w 2) and Town and Country Planning (w 0) leave only ~1.3 value points between them at 2 cities; this splits it (+1 / +0.x at 2 cities, +20 / +13 at 20, +110 / +77 at 100). Research 2 = T&C's, never past the rung above; strategy text says so |
| Family Allowances | `iAIWeight` 4 -> 5 | margins now +3 / +30 / +153 over Protected Childhood and +2 / +22 / +113 for Planned Families above it |
| Corps System | military academy production +20 -> +10 | gives Mission Command a flat +4 over it (and Corps keeps +8 flat over Drill and Volley) |
| Flexible Response | `iAIWeight` 2 -> 1 | a per-city step between Deep Operations (0) and AirLand Battle (2) |
| AirLand Battle | army group HQ production +20 -> +18; war weariness -14 -> -15 | the flat -1 lets Networked Forces (live, same weight 2, its espionage line rounds to 0 for small AIs) stay above it; -15 keeps the player-view step over Flexible Response positive (it was -0.2 after the -1) |

After: no stall and no skipped rung in Family, Urbanism or Doctrine for any AI size 2-160 (`rev_ai_zv.py`; the only marks
left are round 11's accepted Ancient ones: Patrilineal Clans, Heroic Warfare, Combined Arms in a 100-160-city Ancient
empire). Language Revitalization still rates below Plain Language for AIs, exactly as the live Universal Translator does
- allowed by decision 21. Doctrine margins stay small (+1 .. +20 at 2-20 cities) because the category's lines are flat for
the AI - as round 11's own Doctrine. The two validator warnings "iAIWeight 1: use 2 to 10" are accepted: that range is
round 7's advice for property-only civics; here 1 is the only integer that fits between the live neighbours' weights.

Player view (`ladder_r14.py`, S16 / L160) after the changes: every new rung beats the rung below and the live rung above
beats it, both empires (smallest: Flexible Response over Deep Operations +1 / +6, AirLand Battle +0.x / +6 - Doctrine is
priced on visible-only lines, as round 11's was).

Upkeep / anarchy: Family and Doctrine LOW, anarchy 0 / 1 as the category (DECISIONS_R11 22); Urbanism MEDIUM - HIGH -
HIGH - EXTREME between live neighbours of the same classes; Language Revitalization EXTREME = the next rung's class
(round 11's IE rule), anarchy 0. `iInflation` nowhere.

## 5. Facts (pages fetched by me, `rev_src\`)

Confirmed on the fetched pages: coverture, 1870 / 1882 acts, Caroline Norton 1836, Mississippi 1839, New York 1848 template;
Romanet 1916 Joya Grenoble, Morbihan fund January 1918, loi Landry 11 March 1932; Rathbone from 1918 for allowances paid to
mothers, The Disinherited Family 1924; Beveridge 1942, five shillings, all but the eldest, in force 6 August 1946; Sweden
1974 (180-day maternity benefit before), Nordic followers, late-1970s campaign with a weightlifter (unnamed), 480 days, 90
reserved; Mehrgenerationenhaus 2003 / Lower Saxony / programme 2006-2011 and successors; improvement commissioners 1662,
1765, 1769, about 300 boards, paving / cleansing / lighting / watchmen, superseded from 1835 and 1848; CIAM Patris
Marseille-Athens 1933, four functions, Charter 1942 / 1943 (text: "during the Second World War"), 1950s Charter of Habitat;
Finger Plan 1947, Curitiba, Mexico City after Curitiba, Arlington 30+ years and the first EPA smart-growth award 2002;
Stanford torus 1975 study, 10,000 people, 1.8 km, once a minute, 0.9-1.0 g, non-rotating mirror, 1977 book, O'Neill's
alternative; corps order to Moreau 1 March 1800, Boulogne 1804, six corps, Ulm, Austerlitz 2 December 1805, battalion
square, Davout's III Corps at Auerstedt; Kennedy / McNamara 1961, The Uncertain Trumpet, MC 14/3 end of 1967, three
responses; Active Defense 1976, "you would lose every time", Starry TRADOC 1977, 12 / 24 / 72 hours, 1982, NATO 1984,
Full Spectrum Operations 2001; 2018 NDS, FM Operations 1 October 2022, UK Multi-Domain Integration; Maori first language
until WWII, English schooling and urbanisation, kohanga reo 1982 Wainuiomata; Hawaiian outlawed 1896, Punana Leo 1983,
Kekaha 1984 illegally, graduates 1999, Hilo master's 2002.

Changed: Transit-Oriented Development "a quarter to half a mile, about eight hundred metres" -> "half a mile, about eight
hundred metres" (the page's general rule; the quarter mile is 400 m and only in the Arlington paragraph). Torus Planning:
the 1977 book's editors (Richard D. Johnson, Charles H. Holbrow) taken out - I could not confirm either is dead
(decision 19); the text now says "published by NASA in 1977 as Space Settlements, A Design Study". Every other person named
in ZV is dead (Napoleon, Moreau, Davout, Kennedy, Eisenhower, McNamara, Taylor, Starry 2011, Le Corbusier, Romanet,
Rathbone, Caroline Norton, O'Neill, Beveridge in the act name only).

## 6. Text rules and art

ASCII, no percent sign, no ':' in a Description (validator R13-COLON clean); pedias 130-148 words, strategies 21-33 words,
no numbers in strategies. Doctrine texts read as museum labels; Maori and Hawaiian revival told from the movements' own
history with respect. Art: 13 icon briefs say shape, material, setting; no two share a silhouette; no flag, no protected
emblem, no real face (the Multi-Domain star is a plain five-pointed star in a ring of symbols - no national marking).

## 7. Open

- R14-LANG warning: the Language ladder table needs its row for Language Revitalization (56 / 57, column 137) in tools
  Stage B (decision 21).
- The AI soak decides the Doctrine ladder in practice (flat lines; war plans add XP in borders and war weariness x5).
