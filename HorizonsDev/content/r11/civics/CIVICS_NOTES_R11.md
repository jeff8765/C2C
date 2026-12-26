# Round 11 civics plan - notes (civics planner, 2026-11-28)

Plan: `civics\CIVICS_PLAN_R11.tsv`, 69 rows (IA 11, IB 11, IC 11, ID 18, IE 18 = 13 + 5 Language); columns = round 8's + `col` (live
column, or `draft lo-hi` = the window to ask the architect for), `fallback`, `upkeep anarchy ai_weight effects flavors neighbours why`.
Generator + checker `civics\_work\gen_plan.py` (effect legend in its docstring; `--names` runs `tools\names_r11.py --exact`): last run
`CHECK OK`; all 69 names and "Family" / "Doctrine" free; **"Cities" clashes** with the pedia concept `CONCEPT_CITIES` -> display name
**"Urbanism"** (free; Type stays `CIVICOPTION_HZ_CITIES`). Scout-file cross-check (`_work\cand_names.py`): hits are the scouts' own
civic proposals ("Market Design" was also an undrafted Bazaar tech candidate). Live dump with today's columns: `_work\live_civics.py`
-> `live_short.txt` (301 civics; `content\r7\civic_census.py` has old columns, core only). Every tech is live at column >= 25 or a draft
`must` (45 civics: IA 4, IB 5, IC 6, ID 16, IE 14; no spares); every fallback is live at >= 25.

## The three new categories (house rule: a ladder - later era never worse; same-era pairs are sidegrades)
**Family (`CIVICOPTION_HZ_FAMILY`, IA).** How kinship, marriage, inheritance and childhood are ordered: Kin Band (default, no tags)
-> Matrilineal / Patrilineal Clans (Ancient pair) -> Filial Duty -> Marriage by Consent -> Companionate Marriage -> Protected Childhood
-> Planned Families -> Beanpole Families -> Habitat Natalism -> Generational Kinship (Stellar). Levers are people: growth (GR -5 ->
-15), happiness (+1 -> +4), health (+1 -> +3), great people (+5 -> +25), a small commerce line from the Medieval era, happiness on
family buildings (Kindergarten, Orphanage, Day Care, Retirement Home, Spin Nursery), percent anger -5 at the top. No yields, no
maintenance (Urbanism's). GR multiplies across civics (CvPlayer.cpp 26753-26756, a log sum): stacking can never reach -100.

**Urbanism (`CIVICOPTION_HZ_CITIES`, IB).** How cities are planned and run: Organic Growth (default) -> Temple Cities -> Hippodamian
Plan -> Chartered Towns -> Grand Manner -> Grand Boulevards -> Town and Country Planning -> Compact City -> Arcological Planning /
Habitat Zoning (Nanotech pair) -> Habitat Clusters (Stellar). Levers: yield percent (1/1/1 -> 4/8/6), commerce percent, city-count and
distance maintenance (-5 -> -20), health, happiness, largest-city happiness. **Megacities:** a yield percent hardly reaches an orbital
city - `CvCity::getYieldRate100` (CvCity.cpp 11128-11131) multiplies only the base (plots + trade + free yield, 23295-23304) and adds
building and per-citizen yields unmultiplied (`getExtraYield100`, 11200-11210). So the late rungs carry what scales with 300+
citizens: `SpecialistExtraCommerces` (+1 gold / +1 research per specialist = +300 base commerce, then multiplied - ROUND3_GUIDE),
`iCivicPercentAnger` -5 / -10 (15 / 30 faces at 300), `iLargestCityHappiness` +2, other-area maintenance -10 (habitats on their own
areas), commerce percent. Arcological Planning = the Earth sidegrade (yields, Arcology happiness), Habitat Zoning = the orbital one
(specialists, calm); Habitat Clusters beats both in every line. Growth stays with Family on purpose.

**Doctrine (`CIVICOPTION_HZ_DOCTRINE`, IC).** How a society thinks about fighting: Customary War (default) -> Heroic Warfare -> Combined
Arms -> Chivalric Warfare -> Drill and Volley -> Mission Command -> Deep Operations -> Networked Forces -> Space Control -> Deterrence by
Denial -> Light-Lag Command. **Difference from Military:** the live Military category is WHO fights and how many (Militia,
Conscription, Mercenaries, Standing Army, Robotic, Cloned ...), with the levers free XP for new units, military production percent,
unit upkeep and conscripts. Doctrine uses none of those four; it uses great generals (GG 10 -> 25, domestic GG 0 -> 20), XP earned in
own borders (`iExpInBorderModifier` 10 -> 40), the era's arms (`UnitCombatProductionModifiers` 10-20 on 1-4 classes), capture
resistance (10 -> 30), war weariness (0 -> -25), staff colleges (Military Academy / Planetary Defense Command +20 production), an
espionage line from the Information era (+5 / +8). Live ranges: GG 5-35, XPB 25-50, WW late -50..+100, capture resistance to 100.

New-category rules (PRIMER 4.6, ENGINE_FACTS_R7_CIVIC 6): option entry `Type` + `Description`; texts `TXT_KEY_CIVICOPTION_HZ_X` and
`TXT_KEY_CIVICOPTION_ABBR_HZ_X` (Foreign Advisor title: "Fam", "Urb", "Doct"); the default first: no `TechPrereq`, no `Upkeep`,
`iAnarchyLength` 0, no effect tag; exactly one tech-less civic per category. Anarchy (my proposal): Family 0 (daily life, like
Language / Welfare) but the two Ancient clans 1 (a near-equal pair switching free flips in golden ages, trap 10); Urbanism 1; Doctrine 1.

## Language ladder (decision 1) with the five new rungs (column: civic G/R/C/E; NEW in capitals; checked by `gen_plan.py`)
- : Nonverbal 0/0/0/0 < 1 Native Language 6/6/1/0 < 25 Trade Language 13/13/3/0 < 29 Interpreters 19/19/4/1 < 39 Sacred Language
22/23/5/0 < 52 Vernacular 24/26/5/0 < **58-64 STANDARD TONGUE 25/27/5/0** < 65 Language Academies 26/28/6/0 < **75-79 AUXILIARY
LANGUAGE 28/29/5/0** < 80 Codified 30/30/5/0 < 92 World Language 37/37/7/-2 < 98 Multilingualism 41/41/8/0 < **99-111 MACHINE-AIDED
TRANSLATION 43/43/4/0** < 112 Plain Language 45/45/0/0 < **123-132 INTERSPECIES ACCORD 47/48/4/0** < 133 Universal Translator
50/50/10/-3 < 141 Telepathic 60/60/15/-10 < **142-153 HABITAT CREOLES 65/70/16/-5** < 159 Pansemiotics 70/80/20/-5.
In one line: 0 < 6 < 13 < 19 < 22/23 < 24/26 < **25/27** < 26/28 < **28/29** < 30 < 37 < 41 < **43** < 45 < **47/48** < 50 < 60 < **65/70** < 70/80.
Values follow the column the architect gives the (draft `must`) tech: Machine Translation at 93-97 -> 39/39/7/0; Interspecies
Communication at 134-137 -> 55/55/12/-3; Colony Dialects at 139-140 -> 55/55/12/-3 (both there: 54/54 and 57/57). A column equal to a
rung's (92, 98, 112, 133, 141) breaks the order - forbid it. No neighbour moves. The three late rungs have no live fallback inside
their windows: no draft tech, no rung. Weak spot: Standard Tongue and Auxiliary Language are only +1/+1 over the rung below (rungs
52 / 65 / 80 are 2-4 apart); making them felt means re-spacing Vernacular, Academies and Codified (gen_ti.py, gen_vb.py,
tools\language_ladder.py) - the coordinator's call. Each new rung also takes the live CIVIC_NONVERBAL -3 attitude line, anarchy 0,
`iAIWeight` 0 (the AI is meant to climb).

## Live percent lines per era band (three examples each; the new rungs stay inside these)
| era | YieldModifiers f/p/c | CommerceModifiers g/r/c/e |
|---|---|---|
| Ancient | Trade 4/2/4, Despotism 3/2/1, Caste System 3/3/2 | Trade 2/3/3/0, Written Tradition 0/5/3/0, Tablet Houses 5/2/0/2 |
| Classical | Republic 5/4/3, Meritocracy 3/3/3, Proletariat 5/5/2 | Republic 4/3/3/2, Martial 3/5/5/5, Liberal Arts 0/5/5/0 |
| Medieval | Theocracy 3/3/3, Vassalage 5/5/3, Guilds 3/3/3 | Theocracy 4/3/5/4, Guilds 3/3/2/2, Apprenticeship 5/3/1/0 |
| Renaissance | Democracy 5/5/5, Federalism 5/5/5, Capitalist 4/4/4 | Democracy 5/5/5/3, Nationalist 4/4/4/4, Mercantilism 5/1/1/1 |
| Industrial | Compulsory 5/4/2, Corporate Owned 5/5/5, Centralized 1/4/3 | Compulsory 5/4/3/3, Academic Freedom 0/7/2/-3, Corporate Owned 6/2/-2/-1 |
| Atomic | Planned 5/5/5, Skilled Workers 5/5/5, Waste to Energy 2/7/5 | Waste to Energy 7/2/1/0, Open Society 0/7/3/-5, Totalitarianism 1/5/-3/5 |
| Information | Technocracy 5/6/2, Precision Farming 4/0/2, Remote Work 0/0/3 | Technocracy 5/5/-3/5, Online 5/7/1/-5, Liquid Democracy 0/5/7/-5 |
| Nanotech | Lab-Grown Food 5/0/0, Peer Production 0/0/3, Asteroid Homesteading 0/6/0 | Futarchy 8/7/0/0, Peer Production -5/8/6/0, Fast 2/7/0/0 |
| Transhuman | Post-Scarcity 5/5/5, Gestalt Mind 3/5/5, Instant 5/5/5 | Instant 3/12/2/3, Gestalt Mind 0/10/0/10, Superhuman 0/10/0/0 |
| Stellar | Ascendancy 5/15/5, Sol Federation 0/15/5, Knowledge 3/3/5 | Sol Federation 5/10/10/5, Cornucopia 10/10/3/0, Phronesis 10/0/10/15 |

Other lines: growth live -5..-30 (State Owned -30), happiness late to +8 (Sol Federation), percent anger -25 (Eco-Friendly,
Phronesis), maintenance bonuses to -50 (Polystate). Tops: Family GR -15, H +4, ANG -5; Urbanism Y 4/8/6, C 4/4/4/0, CM -20, ANG -10.

## ID / IE placement (gap = columns between the category's live civics, from `live_short.txt`)
Government 3 (Two-Party System 78-86 in 68-87; Social Democracy 90-92, Deliberative Democracy 117-133 in 87-114 / 115-134); Rule 3
(Home Rule 85-92, Digital Residency 112-124, Self-Governing Colonies 140-151 in 66-87 / 109-125 / 139-154); Power 3 (Universal
Suffrage 77 in 68-87; Tripartism 88-93, Constitutional Court 93 in the Power gap 87-122); Military 2 (Condottieri 50-57 in 47-61,
Reserve System 73-85 in 68-89); Religion 2 (Civil Religion 75-81 in 60-80; Liberation Theology 105-116 in 92-132, the longest gap of
all); Society 2 (Free Press 58-64, Civic Nationalism 75-81); Economy 3 (Just Weights 37-44 in 26-49, Market Design 100-113 in 95-114,
Distributed Manufacturing 116-125 in 114-135). Welfare 1 (Habitat Guarantee 145-151, the Alms thread's orbital charter); Currency 1
(Bretton Woods Order 85-88 in 67-89); Workforce 2 (Craft Collegia 36-44 in 29-47, Teleoperated Labor 121-125 in 107-132); Education
0 (20 already); Immigration 2 (Assisted Passage 73-75 in 57-79, Points-Based Immigration 98 in 93-124); Agriculture 1 (Catch Quotas
96-104 in 95-114); Garbage 1 (Producer Responsibility 116 in 112-133); Foreign 2 (Proxeny 32-36 - round 8's open candidate - and Porto
Franco 58-60 in the 32-63 hole); Justice 2 (Habeas Corpus 66 in 59-77, Intergenerational Justice 155 after 138); Purpose 1 (Spirit of
Adventure 100-114 in 89-115). All sidegrades of 2-4 lines + upkeep, the category's live anarchy weight (0 in Welfare, Immigration,
Garbage, Language), flavours as the pack's TV / TI civics.

## AI (memory c2c-ai-civic-value-rules; `iAIWeight` is per city, <= 10; a first pass for the bench)
- Invisible lines need a weight: Producer Responsibility 3 (pollution), Intergenerational Justice 2 (property), Self-Governing
  Colonies 3 (other-area maintenance is not rated), Liberation Theology 2, Deliberative Democracy 2 (pays WW +15).
- Ladders vs upkeep: for a 100-city AI a HIGH upkeep is ~1,000 value points (0.8 x ~1,250 gold), one commerce point ~33, so a big AI
  may rate a later rung below a cheaper earlier one. Plan weights: Family 1 (Atomic-Nanotech), 2 (Stellar); Urbanism 1-2 late;
  Doctrine 2 (Industrial-Nanotech), 3 (top two) - Doctrine's lines are mostly flat (GG, production lists) or invisible (capture).
- Small empires: flat lines decide (GR, GG, production lists): 2-4-city AIs take the clans, Heroic Warfare, Temple Cities at once -
  intended. Near-equal pairs (the clans, the Nanotech Urbanism pair) carry anarchy 1.
- No leader favours a new civic. One "new civic" popup per tech (CvTeam.cpp 5576-5590): the clans share Matriarchy / Patriarchy with
  the Power civics, Civil Religion and Civic Nationalism share National Symbols, Condottieri / Reserve System share Doctrine techs -
  only the last civic of a tech is offered (cosmetic).

## Screens for 21 categories (read 2026-11-28, as installed)
- `Screens\Advisors\CvCivicsScreen.py`: NO change for the count - each category is one block of a vertical scroll panel in both
  displays (`drawCivics0` 195-262, `drawCivics1` 264-328; lists from `DataStorage\CivicData.py` 10-15 = `getNumCivicOptionInfos()`).
  The player uses the list display (`UserSettings\CivicScreen.txt` Type = 1): any width. Icon display: row = n x (iSize + 12) + 28
  against xRes - 14 (220, 233-236; iSize 64 / 56 / 48 above 1700 / 1400 / else, 94-102). Longest row after round 11 = 22
  (Government, Rule, Economy): 1920 (1700 of 1906), 1600 (22 max) and 1366 (1348 of 1352) fit; **1440 and 1280 hold only 20** - the row
  starts at x 0 and runs off the right edge (horizontal scrolling UNVERIFIED). Optional fix before 226: `dx = min(iSize + 12,
  (wScroll - 28) / longest)`, button `min(iSize, dx - 12)`.
- `Screens\Advisors\CvForeignAdvisor.py` `drawInfo` (881-1055): the header tuple names 15 categories (926-945); the pack block
  947-955 calls `HzTapestry.civicColumns` (`Contrib\HzTapestry.py` 644-668, `KNOWN_CIVIC_OPTIONS = 15` at 62), which already adds a
  title per further category from `TXT_KEY_CIVICOPTION_ABBR_<type>` (else 4 letters) and widens the row: titles need no code, only
  the 3 ABBR keys. Row w = (N + 5) x dx + 32, dx = iSize0 + 8 (896, 919; iSize0 64 / 56 / 48 by `iResID` 95-103). N = 21: 1920 1904 of
  1906 (fits by 2 px); 1600-1700 1696 (too wide); 1440 1696 of 1426 (last 2 categories + favourite cut; with 18 the favourite is
  already cut there); 1366 1488 of 1352 (all 21 icons visible, they end at 1344; favourite column off screen). **Fix (Python, fenced
  block after 919):** `dx = min(iSize0 + 8, (xRes - 46) / (iCivicOptions + 5))`, `iSize1 = min(iSize1, dx - 8)` (dx1, iOff follow):
  1920 unchanged, 1366 -> 50 px columns / 42 px icons, 1440 -> 53 / 45. No second row needed.
- `HzTapestry.py` `sortCivicLists` / `CivicDisplay` (587-640): generic tech-column sort, no change (defaults first).
- PRIMER 8.2's Revolution list: `Contrib\DynamicCivNames.py` 115-123 is ALREADY patched (stops at the stored length);
  `Revolution\Gameready\Revolution.py` 872-876 re-records on a length change; `RevEvents.py` 748-751 and `RevUtils.py` 742-1013 loop
  over `getNumCivicOptionInfos()`. Nothing to change (Revolution is off in the player's game).
- Generic, no change: `CvMainInterface.py` 5260, `Worldbuilder\WBPlayerScreen.py` 264-293 (wraps), `Debug\CvDebugInfoScreen.py` 220,
  `Pedia\PediaCivic.py` 65-67, `autologEventManager.py` 1491-1541, `CvRandomEventInterface.py` 5433-5575; the DLL sizes by XML count.

## What an old save receives
On load every player gets the default of each new category - Kin Band, Organic Growth, Customary War - from the repair in
`CvPlayer::read` (ENGINE_FACTS_R7_CIVIC 6c, CvPlayer.cpp 18808-18820): no effect, no upkeep, so the recalculation popup changes
nothing. Nothing else opens in the player's Ancient game yet (first techs: Matriarchy 29 / Patriarchy 30, Census 33, Bronze Working
30); the AI skips a category with one allowed civic. All 69 civics sit at column 25 or later (decision 3). Once adopted they stay in
the save's history (removal: ENGINE_FACTS trap 1, rounds off in reverse order only).

## Doubts for the coordinator
1. "Cities" is taken (CONCEPT_CITIES): "Urbanism" proposed ("Townscape", "City Order" also free?). Anarchy of the three categories.
2. Government, Rule, Economy reach 22 civics (icon display overflows at 1440 / 1280; the player uses the list). Dropping Two-Party
   System, Self-Governing Colonies, Distributed Manufacturing keeps all at 21.
3. 45 civics hang on draft techs: the `col` windows are what the architect must honour (above all the five Language techs; Operational
   Art 87-88, Network-Centric Warfare 109-110, Military Treatises 37-39 have 2-3-column windows). Re-run `gen_plan.py` once
   `TECH_PLAN_R11.tsv` exists (it reads the draft today).
4. Upkeep may keep big AIs on early ladder rungs; the weights are guesses - bench check with `CyPlayer.AI_civicValue` at 20 / 100 cities.
5. `BuildingHappinessChanges` targets (Orphanage, Kindergarten, Day Care Center, Retirement Home, Arcology, Labor Union) must be ALIVE in
   the civic's era (XR replacement chains): authors check each. Arcology itself is Transhuman, so it pays only from then.
6. Liberation Theology / Civil Religion touch living faiths: own sources (Medellin 1968, Gutierrez 1971; Bellah 1967), museum tone.
7. The idea column is my reading and memory: authors fact-check every date (rule 9), above all the Menekrates stele, Lex Julia de
   collegiis, Bengtson 1990, Marin 2018, Snyder 1961, Cebrowski and Garstka 1998, Cockell on Mars.
