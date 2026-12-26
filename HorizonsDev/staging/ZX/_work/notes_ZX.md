# Batch ZX - round 14 civics V3: 17 sidegrades from column 120 (r14-civics, 2026-12-05)

Files (all from `_work\gen_zx.py`; writer `..\..\ZV\_work\civwriter_r14.py`): `Modules\Horizons\Horizons_ZX_CIV4CivicInfos.xml`
(17 civics), `XML\GameText\Modules\Horizons\Horizons_ZX_CIV4GameText.xml` (51 keys), `_work\art_ZX.tsv` (17 icons),
`_work\table_ZX.txt`, `_work\side_ZX.md` (the sidegrade test, full).
Checks: `validate_r14.py staging\ZX` -> `ERRORS: 0  WARNINGS: 0`; `names_r14.py --batch ZX` 0 clashes (17 claimed);
`ZV\_work\verify_civ_r14.py ZV ZW ZX` 0 errors; `ZV\_work\side_r14.py ZX` 17 of 17 sidegrades against both live neighbours.

## 1. Plan rows and category counts

- All 17 V3 rows written, tech homes as planned (all live, column >= 40, not global, not disabled).
- Category counts with ZV + ZW + ZX staged (verify R): Agriculture, Currency, Education, Garbage, Religion, Welfare, Workforce
  21; Foreign Affairs, Justice, Purpose, Immigration 20; Language 19; Family, Urbanism, Doctrine 15. None above 21.
- Decision 11's two optional replacement rows: NOT used. Justice already gains three rungs at 121-126 and Foreign / Purpose /
  Immigration two or three each in 100-137; another row there would crowd the same columns. The four categories are left at
  20, room for a later round.

## 2. The list

| Type | name | category | tech (col) | upkeep / anarchy / AI | lines |
|---|---|---|---|---|---|
| CIVIC_HZ_SEEKER_SPIRITUALITY | Seeker Spirituality | Religion | TECH_ONLINE_COMMUNITY (125) | LOW / 1 / 0 | GP +5; +1 happy other religions; culture +4; no state religion |
| CIVIC_HZ_INFLATION_TARGETING | Inflation Targeting | Currency | TECH_DERIVATIVES (125) | MEDIUM / 1 / 0 | +1 happy; +1 trade route; gold +4; gold hurry |
| CIVIC_HZ_FOUR_DAY_WEEK | Four-Day Week | Workforce | TECH_AUTOMATED_ROBOTICS (141) | MEDIUM / 1 / 0 | +1 health; +2 happy; production -4; modern specialists, free labour |
| CIVIC_HZ_FREE_MOVEMENT_AREA | Free Movement Area | Immigration | TECH_HZ_E_GOVERNMENT (124) | HIGH / 0 / 0 | +1 trade route; trade commerce +5; crime +2; growth -5 |
| CIVIC_HZ_REGULARIZATION | Regularization | Immigration | TECH_HZ_DIGITAL_RIGHTS (129) | MEDIUM / 0 / 0 | +1 happy; production -2; gold +4 |
| CIVIC_HZ_REGENERATIVE_AGRICULTURE | Regenerative Agriculture | Agriculture | TECH_HZ_CARBON_CAPTURE (146) | MEDIUM / 1 / 3 | +2 health; food -3; air -10, water -10 pollution |
| CIVIC_HZ_LAND_SPARING | Land Sparing | Agriculture | TECH_ARTIFICIAL_PHOTOSYNTHESIS (153) | HIGH / 1 / 0 | +1 happy; gold -2; farm +2 food |
| CIVIC_HZ_HAZARDOUS_WASTE_MANIFESTS | Hazardous Waste Manifests | Garbage | TECH_ECOLOGICAL_ENGINEERING (125) | HIGH / 0 / 3 | +2 health; production -1; water pollution -10, disease -3; Garbage attitude block |
| CIVIC_HZ_ZERO_WASTE | Zero Waste | Garbage | TECH_ENVIRONMENTAL_ECONOMICS (147) | EXTREME / 0 / 3 | +1 happy; production -2; air -20, water -20 pollution; Garbage attitude block |
| CIVIC_HZ_REGIONAL_INTEGRATION | Regional Integration | Foreign Affairs | TECH_COMMUNICATION_NETWORKS (123) | MEDIUM / 1 / 0 | WW +10; +1 trade route; trade commerce +4; gold +2; shared attitude +1 |
| CIVIC_HZ_CLIMATE_DIPLOMACY | Climate Diplomacy | Foreign Affairs | TECH_HZ_SOLAR_GEOENGINEERING (147) | MEDIUM / 1 / 3 | +1 health; C -1/0/2/0; shared attitude +1; air pollution -10 |
| CIVIC_HZ_UNIVERSAL_JURISDICTION | Universal Jurisdiction | Justice | TECH_FORENSICS (121) | HIGH / 1 / 2 | WW -10; C -2/0/3/0; crime -3 |
| CIVIC_HZ_PARLIAMENTARY_OMBUDSMAN | Parliamentary Ombudsman | Justice | TECH_KNOWLEDGE_MANAGEMENT (124) | MEDIUM / 1 / 3 | distance maint -10; anger -3; gold -2; crime -2 |
| CIVIC_HZ_TRUTH_COMMISSIONS | Truth Commissions | Justice | TECH_HZ_OPEN_KNOWLEDGE (126) | MEDIUM / 1 / 2 | +1 happy; WW -10; culture +2; crime +2 |
| CIVIC_HZ_SUSTAINABLE_DEVELOPMENT | Sustainable Development | Purpose | TECH_ADVANCED_ENVIRONMENTAL_SYSTEMS (139) | LOW / 1 / 3 | +2 health; production -3; air -10, water -5 pollution |
| CIVIC_HZ_MOONSHOT_MISSIONS | Moonshot Missions | Purpose | TECH_QUANTUM_COMPUTING (147) | LOW / 1 / 0 | GP +10; C -5/1/0/0 |
| CIVIC_HZ_WELLBEING_BUDGET | Wellbeing Budget | Purpose | TECH_PLANETARY_ECONOMICS (148) | LOW / 1 / 0 | +1 health; +2 happy; gold -5 |

Rules of the numbers as in notes_ZW.md section 3 (2-4 lines + upkeep, category anarchy and conventions, AI weight only for
invisible main lines). Plan characters followed, with these changes: Seeker Spirituality's "happiness from culture buildings,
less from temples" became other-religion happiness + culture and no state religion (no culture-building list fits a whole
era); Inflation Targeting carries no iInflation (validator rule) - its steadiness is happiness; Regularization's "a little
crime risk" became a production cost (the 1986 Act fined employers) - crime is not what the source supports; Land Sparing's
"happiness from nature tiles" became a flat +1 happy (FeatureHappinessChanges is not in this writer); Universal Jurisdiction's
"relations with some down" is not written (no attitude line fits a court; see the critics in its text).

## 3. Sidegrade test (`side_r14.py`; round-11 model, player view, valued at the new civic's era and column)

| new civic | live neighbour below | S16 | L160 | live neighbour above | S16 | L160 |
|---|---|---|---|---|---|---|
| Seeker Spirituality | Interfaith Dialogue | -7 / -34 | -273 / -758 | Liberation Theology | -7 / -83 | -273 / -1,112 |
| Inflation Targeting | Digital | 580 / 520 | 5,948 / 5,060 | Cryptocurrency | 580 / 1,559 | 5,948 / 19,412 |
| Four-Day Week | Teleoperated Labor | 142 / -54 | 1,073 / -894 | Automated | 142 / 182 | 1,073 / 1,474 |
| Free Movement Area | Points-Based Immigration | -6 / 1,420 | -1,203 / 18,292 | Climate Passport | -6 / -65 | -1,203 / -1,047 |
| Regularization | Points-Based Immigration | 557 / 1,611 | 5,304 / 18,292 | Climate Passport | 557 / -65 | 5,304 / -1,047 |
| Regenerative Agriculture | Lab-Grown Food | 26 / 859 | -94 / 3,782 | Bioregenerative Farming | 26 / -399 | -94 / -2,815 |
| Land Sparing | Lab-Grown Food | -333 / 793 | -2,861 / 3,786 | Bioregenerative Farming | -333 / -375 | -2,861 / -2,815 |
| Hazardous Waste Manifests | Recycled | 48 / 5,048 | -350 / 60,627 | Debris Mitigation | 48 / 2,749 | -350 / 34,362 |
| Zero Waste | Producer Responsibility | -87 / 152 | -2,246 / 842 | Off-Planet Dumping | -87 / 261 | -2,246 / 219 |
| Regional Integration | Soft Power | 207 / 1,730 | 2,086 / 22,652 | Solar Compact | 207 / 2,396 | 2,086 / 32,174 |
| Climate Diplomacy | Solar Compact | -156 / 4,813 | -1,292 / 32,174 | Planetary Defense Coalition | -156 / 4,560 | -1,292 / 30,886 |
| Universal Jurisdiction | Rehabilitative Justice | -279 / -160 | -4,132 / -3,173 | Restorative Justice | -279 / -136 | -4,132 / -1,540 |
| Parliamentary Ombudsman | Rehabilitative Justice | -109 / -182 | -824 / -3,173 | Restorative Justice | -109 / -158 | -824 / -1,540 |
| Truth Commissions | Rehabilitative Justice | 99 / -199 | 579 / -3,173 | Restorative Justice | 99 / -176 | 579 / -1,540 |
| Sustainable Development | The High Frontier | 74 / -24 | 567 / -418 | Harvest of the Sun | 74 / -759 | 567 / -6,116 |
| Moonshot Missions | The High Frontier | 8 / -24 | -147 / -418 | Harvest of the Sun | 8 / -860 | -147 / -6,116 |
| Wellbeing Budget | The High Frontier | -663 / -24 | -3,697 / -418 | Harvest of the Sun | -663 / -860 | -3,697 / -6,116 |

Every pair trades a better line for a worse one. Tuning on the way: Seeker Spirituality research +1 removed (it was 15 x
above both neighbours); Moonshot Missions research +5 -> +1 (it was 4,054 against -24 / -860); Climate Diplomacy gold -3 -> -1;
Regional Integration + gold 2; Hazardous Waste Manifests production -2 -> -1; Zero Waste production -3 -> -2.
Known gaps as in ZW: properties (pollution, crime, disease), attitude, farm yields and the neighbours' unit / building lists
are not priced, so the Garbage, Agriculture and Foreign rows read low against strong core neighbours (Recycled, Lab-Grown Food)
and against Solar Compact / Planetary Defense Coalition (their maintenance and production lines); AI weights 2-3 cover the
invisible lines.

## 4. Text changes against the plan (only fetched facts used)

- Seeker Spirituality: no plan date; Erlandson 2000, Pew 2007 / 2012 (page), 1960s Romantic roots (page, "possibly").
- Inflation Targeting: New Zealand March 1990 and Canada / UK early 1990s confirmed.
- Four-Day Week: no plan date; Belgium, Japan 2021, Keynes 1930, 100-80-100 model (page). Iceland trials not on the page - not used.
- Free Movement Area: Nordic 1952 / 1954 / Iceland 1966 and Schengen 1985 / 1990, 29 countries (pages).
- Regularization: IRCA 6 November 1986, before 1 January 1982, about 2.7 million approved (page).
- Regenerative Agriculture: Rodale early 1980s, books 1987-88, review of 2020 (page).
- Land Sparing: the en "Land sparing" title redirects to Conservation agriculture; the page sets sparing against wildlife-friendly
  farming (Green et al. 2005) - used without a further date.
- Hazardous Waste Manifests: RCRA 1976, "cradle to grave", generators and transporters track waste (RCRA, Hazardous waste
  pages); Love Canal 19,800 tonnes, sold 1953; Basel Convention 1992 (page wording).
- Zero Waste: ZWIA first meeting 2002 (Robin Murray), San Francisco goal 2002, ordinance 2009 (page).
- Regional Integration: ECSC Treaty of Paris 1951, ASEAN Declaration 8 August 1967 (pages).
- Climate Diplomacy: UNFCCC 1992 / 1994 / 198 parties, Paris in force 2016 (page).
- Universal Jurisdiction: the Pinochet arrest is NOT used - the page says it was not on universal-jurisdiction grounds; Eichmann
  1961 (as argued by Roth), Belgium 1993 law and 2001 convictions (page).
- Parliamentary Ombudsman: Sweden 1809, Riksdag, six-year terms (pages). Later national offices not dated on the pages - no years.
- Truth Commissions: Uganda 1974, Argentina 15 December 1983, South Africa act of 1995 and commission of 1996 (pages).
- Sustainable Development: Our Common Future October 1987 and its definition (page).
- Moonshot Missions: Horizon Europe five missions to 2030, proposal of May 2018, about 100 billion euros (page).
- Wellbeing Budget: New Zealand Budget 2019, 30 May 2019 (page).

## 5. Sources (Wikipedia plain-text extracts fetched 2026-12-05 into `..\..\ZV\_work\src\`; URL on line 1 of each file)

en: Spiritual but not religious; Inflation targeting; Four-day workweek; Schengen Area; Nordic Passport Union; Immigration Reform
and Control Act of 1986; Regenerative agriculture; Conservation agriculture (file Land_sparing); Resource Conservation and
Recovery Act; Hazardous waste; Love Canal; Zero waste; Regional integration; European Coal and Steel Community; ASEAN Declaration;
United Nations Framework Convention on Climate Change; Universal jurisdiction; Parliamentary Ombudsman (Sweden); Ombudsman; Truth
commission; Truth and Reconciliation Commission (South Africa); Our Common Future; Horizon Europe; 2019 New Zealand budget
(file Wellbeing_Budget).

## 6. Doubts for the coordinator

1. The two optional decision-11 rows were not written (section 1).
2. Living public figures are named in texts (Kenneth Roth, Gro Harlem Brundtland, Grant Robertson, Sven Erlandson) - public
   office holders / authors, not private persons; swap them out if the house rule is stricter.
