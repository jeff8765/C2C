# Batch VB - 20 civics in ten live categories (round 8 "Crescendo")

Author: r8-vb, 2026-11-14/15. Brief: `content\r8\AUTHOR_BRIEF_R8.md` (family Civics), `ROUND8_GUIDE.md` section 10,
`ROUND7_GUIDE.md` "Civics", `content\r7\ENGINE_FACTS_R7_CIVIC.md`, `bench\TAPESTRY_TESTS.md` F4 / F5. Plan:
`content\r8\CIVICS_PLAN_R8.tsv` rows of batch VB (Types, names, categories, technologies, ideas: all kept as planned).

## Files

| file | what |
|---|---|
| `Modules\Horizons\Horizons_VB_CIV4CivicInfos.xml` | the 20 civics (no category file: VB adds no category) |
| `XML\GameText\Modules\Horizons\Horizons_VB_CIV4GameText.xml` | 66 keys: name, `_PEDIA`, `_STRATEGY` per civic, 6 attitude reasons `TXT_KEY_CIVIC_ATTITUDE_HZ_VB_*` |
| `art_VB.tsv` | 20 `icon` rows, id `hz_civic_<name>` (= the `<Button>` file name) |
| `_work\gen_vb.py` | THE table; writes the four outputs below |
| `_work\civics_VB.tsv` | the table in short form (generated) |
| `_work\verify_vb.py` | my checker (rules below); `_work\selftest_vb.py` proves it bites |
| `_work\compare_vb.py` -> `_work\compare_VB.md` | every category with live + round-7 + new civics, and the AI estimate |
| `_work\live_types.py` -> `_work\live_types.tsv` | live Types of every kind a civic can name (rounds 1-7 included) |
| `_work\look_census.py`, `census.txt` | helper / output of `content\r7\civic_census.py` (core civics) |

## What I made

| Civic | Category | Technology (era) | Upkeep, anarchy | Effect in one line |
|---|---|---|---|---|
| Peer Production | Economy | Commons Governance (r8 plan, Nanotech) | MEDIUM, 1 | commerce +3 %, research +8, culture +6, gold -5, great people +15 %; corporations +20 maintenance |
| Asteroid Homesteading | Economy | Asteroid Extraction (Transhuman) | HIGH, 1 | production +6 %; asteroid / lunar / Martian mines +1 production +1 commerce; gold hurry; rivals: same-civic attitude -1, -1 toward Sol Commons |
| National Insurance | Welfare | Modern Health Care (Atomic) | HIGH, 0 | health +2, happy +1, disease -3 per turn; gold -4 |
| Longevity Dividend | Welfare | Anti-Aging Medicine (Nanotech) | HIGH, 0 | health +2, great people +15 %, production +4 %; food to grow +5 % |
| Clearing Union | Currency | Lunar Trade (Nanotech) | MEDIUM, 1 | +1 trade route, trade commerce +5 %, gold +4; foreign trade -10 %; gold hurry; Cislunar Clearing House +20 % |
| Water Standard | Currency | Comet Harvesting (r7, Transhuman) | HIGH, 1 | gold +7, food to grow -10 %; +1 health on Comet Cistern, Ice-Fed Hydroponics Reservoir, Kuiper Ice Terminal; gold hurry |
| Collective Bargaining | Workforce | Conglomerates (Atomic) | HIGH, 1 | happy +1, production +5 %, Labor Union +2 happy; corporations +20 maintenance; house lines (specialists, slavery) |
| Right to Disconnect | Workforce | Terra Computer (Transhuman) | MEDIUM, 1 | health +2, happy +3, unrest -5 % of population; production -2 %, research -2; house lines |
| Mass Higher Education | Education | Big Science (r7, Atomic) | HIGH, 0 | research +6, culture +3, great people +10 %, education +10 per turn, University +20 % |
| Lifelong Learning | Education | Gerontocracy (Stellar) | HIGH, 0 | great people +25 %, research +8, culture +3, education +20; food to grow +5 % |
| Language Academies | Language | Encyclopedism (r7, Renaissance) | MEDIUM, 0 | culture +6, research +2, distance maintenance -10; happy -1; Language block |
| Plain Language | Language | Digitization (Information) | MEDIUM, 0 | city-count maintenance -10, happy +1, gold +3, research +3; culture -3; Language block |
| Climate Passport | Immigration | Advanced Environmental Systems (Nanotech) | HIGH, 0 | food to grow -15 %, production +4 %; disease +3, largest cities -1 happy; AIs running it or Right of Asylum +1 attitude |
| Upload Citizenship | Immigration | Mind Uploading (Transhuman) | HIGH, 0 | research +7, great people +10 %, food to grow -10 %; city-count maintenance +10 |
| Latifundia | Agriculture | Aristocracy (Classical) | LOW, 1 | food +3 %, capital gold +5; happy -1, food to grow +10 % |
| Bioregenerative Farming | Agriculture | Closed Ecosystems (r7, Transhuman) | HIGH, 1 | food +5 %, health +2, Colony Hydroponics +1 food, +1 health on two closed-biosphere buildings; gold -3 |
| Debris Mitigation | Garbage | Space Domain Awareness (r8 plan, Information) | HIGH, 0 | research +6, gold -3; Communications Satellite +2 happy, Climate Satellite +2 health, Orbital Debris Sentinel Net +20 %; air pollution -5; Garbage block, -1 toward Off-Planet Dumping |
| Planetary Protection | Garbage | Ocean World Exploration (r7, Transhuman) | HIGH, 0 | health +3, disease -4, water pollution -15; distance and other-area maintenance +10; Garbage block, -1 toward Off-Planet Dumping |
| Planetary Defense Coalition | Foreign Affairs | Planetary Defenses (Transhuman) | LOW, 1 | same-civic attitude +1, +1 toward Sol Commons and Solar Compact, -1 toward Isolation; happy +1; research +5, gold -2; Planetary Defense Command +20 % |
| Sol Commons (charter) | Foreign Affairs | Stellar Commons (r8 draft, Stellar) | none, 1 | +1 trade route, foreign trade +15 %, same-civic attitude +1, -1 toward Asteroid Homesteading; -1 happy on four kinds of private asteroid mine |

Counts: 20 civics (2 per category), 66 text keys, 20 icon requests. Flavours on every civic (1-5 per flavour, as round 7).
No Revolution-only tags (the user's game has the option off).

## Design per category (live neighbours from `_work\compare_VB.md`)

* **Economy.** The late Economy civics live on yield modifiers (Planned 5/5/5, Post-Scarcity 5/5/5, Autarky 4/6/0).
  *Peer Production* is the knowledge economy between Platform Economy (r7, gold and trade routes) and Post-Scarcity:
  research, culture, great people, weak gold and dearer corporations (the idea's "weak gold and corporations"). No
  gold hurry on purpose: nothing is sold (the player keeps gold hurry through any late Currency civic).
  *Asteroid Homesteading* is the space-mining economy: production, richer space mines (the three live mine
  improvements of asteroids, Moon and Mars), gold hurry like every late Economy civic; its price is upkeep and the
  friction the idea asks for: rival homesteaders like each other less (`iAttitudeShareMod -1`) and Sol Commons is
  disliked (an AI running Homesteading judges Sol Commons players -1). Sol Commons answers in kind (-1).
* **Welfare** (anarchy 0 as the category). *National Insurance* gives health and happiness as flat lines where
  Socialized gives them per building, with disease -3 per turn (the "health service") and gold -4 plus HIGH upkeep
  as the "high upkeep" of the idea. *Longevity Dividend*: health, great people and longer working lives (production
  +4 %), slower growth (+5 % food to grow; +10 sank it in the AI's eyes, see AI). Plan idea's "growing upkeep": upkeep
  grows with population anyway; HIGH (not EXTREME, see AI).
* **Currency.** Every live Currency civic after the Classical era allows gold hurry; both new ones keep it (checked).
  *Clearing Union*: domestic and Earth-Moon trade (+1 route, trade commerce, gold) with foreign routes -10 % (Keynes's
  charge on hoarded surpluses) and the FutureBuildings Cislunar Clearing House +20 %. *Water Standard*: steady gold,
  faster growth, health on the three live water stores of space cities; HIGH upkeep is the "costly reserve".
* **Workforce.** Both carry the house lines of every industrial-age Workforce civic (unlimited scientists /
  engineers / merchants / doctors; slavery -3 / emancipation +1), as round 7's Eight-Hour Day and Remote Work.
  *Collective Bargaining*: happiness, production (labour peace), Labor Union +2 happy; corporations dearer.
  *Right to Disconnect*: health +2, happy +3 and unrest -5 percent of the population (`iCivicPercentAnger` -5, review
  finding 4: the line a 300-citizen city feels) for a little less production and research; MEDIUM upkeep like
  Automated. The late live Workforce civics carry 3-4 free android workers each, which the AI values at 12 per city
  per specialist: Right to Disconnect cannot compete in the AI's eyes and is a player's choice (megacities short of
  happiness).
* **Education** (anarchy 0). *Mass Higher Education* sits next to round 7's Academic Freedom (MEDIUM, research 7,
  culture 2, espionage -3, war weariness +10): more education and culture, no war penalty, a dearer upkeep, faster
  universities. *Lifelong Learning*: great people +25 % (the old), research, culture, education 20; slower growth
  (+5 %) for "less from the young".
* **Language** (anarchy 0, the live attitude block verbatim). *Language Academies*: culture and cheaper distant
  cities (one tongue governs a realm) for happy -1 (dialects and minorities). *Plain Language*: cheaper
  administration (city-count maintenance -10), trust (happy +1), a little gold and research, culture -3 (mystique).
* **Immigration** (anarchy 0). *Climate Passport*: growth (-15 % food to grow), the newcomers' work (production +4 %,
  review finding 1: without it round 7's Right of Asylum dominated it), crowding (largest cities -1) and
  disease +3 (live cost form: Open Borders +4, Open Habitats +5); goodwill as attitude lines toward fellow
  sheltering civilizations (itself and round 7's Right of Asylum; trap 15: lines act on the AI that runs them).
  *Upload Citizenship*: research, great people, growth without bodies; servers cost: HIGH upkeep and city-count
  maintenance +10.
* **Agriculture.** *Latifundia*: food everywhere and gold in the capital (the owners' city), unrest and slower
  growth. In a 3-city Classical empire the estimate is about -9 against Smallholding's about -80 and below the
  Medieval civics: it is not one of the early civics the AI overrates (bench F5). *Bioregenerative Farming*: food
  and health, Colony Hydroponics +1 food, the two closed-biosphere buildings of Closed Ecosystems +1 health; "less
  from Earth's open fields" is now a gold cost (-3): review finding 3 removed the first design's Farm -1 food - a trap for any
  empire with Earth farms, never taken by an AI with farms, and, because `CvPlot::calculateImprovementYieldChange`
  sums the improvement lines of ALL civics for unowned plots (`CvPlot.cpp:8110-8121`), a drag on every AI's farm
  estimate even when nobody runs the civic. Now a sidegrade to Lab-Grown Food (health and space food against its
  gold, happiness and growth).
* **Garbage** (anarchy 0, the live attitude block verbatim). *Debris Mitigation*: keeps orbits usable (research +6,
  Communications Satellite +2 happy, Climate Satellite +2 health, the Orbital Debris Sentinel Net), slightly cleaner
  launches (air -5), gold -3; review finding 2 raised research 4 -> 6 and the satellite lines +1 -> +2 (Recycled and
  Waste to Energy dominated it). *Planetary Protection*:
  health, disease and water pollution; costs on distant and other-area cities (other landmasses and other worlds:
  `iOtherAreaMaintenanceModifier`, which the AI does not see). Both dislike Off-Planet Dumping (-1, own reason text).
  Plan doubt 4 (contamination control in Garbage is a stretch) stands; I kept the plan's category.
* **Foreign Affairs** (round 7's category; every non-default civic there has anarchy 1). *Planetary Defense
  Coalition*: goodwill among members (`iAttitudeShareMod +1`, +1 toward Sol Commons / Solar Compact, -1 toward
  Isolation), safety (happy +1), shared sky surveys (research +5), a gold share (-2) and LOW upkeep; the
  FutureBuildings Planetary Defense Command +20 %. *Sol Commons*: see the next section.

## The charter civic: Sol Commons

Engine, read by me: `CvGame::processVote` adds the vote's forced civics to a game-wide counter
(`CvGame.cpp:7687-7690` area, `changeForceCivicCount`); `CvPlayer::canDoCivics` (`CvPlayer.cpp:8553-8556`) returns
`isForceCivic(eCivic)` for every civic of a forced category before the technology test; `verifyCivics`
(`CvPlayer.cpp:4207-4231`) then switches every player to the first allowed civic of the category with `setCivics`
directly (no anarchy). `processCivics` returns at once for NPC players (`CvPlayer.cpp:18150`), so NPCs get no effect;
`getSingleCivicUpkeep` (`14375-14414`) charges nothing when the civic has no `Upkeep`.
Hence: **no Upkeep tag**; only lines that help any civilization of any era (+1 trade route, foreign trade +15 %,
same-civic attitude +1 - everybody runs it once it is forced, so everybody likes everybody a little); costs only
where a civilization has space industry: -1 happy on Asteroid Mine, Asteroid Mine (Rare Minerals), Cislunar Asteroid
Mine and Martian Asteroid Mine (all Information era or later, `verify_vb.py` enforces it), and AIs running Sol
Commons judge Asteroid Homesteading players -1. No property line, no `iCivicPercentAnger`, no yield or commerce
negative, no specialist / hurry / production line that needs a technology. Anarchy 1 like every non-default civic of
the category: it applies only to a voluntary switch. The validator's WARN "no Upkeep" is this decision.
Technology: `TECH_HZ_STELLAR_COMMONS`, now in `TECH_PLAN_R8.tsv` (thread DC, Stellar, x 156, cost column 129);
fallback named by the planner if it is ever dropped: `TECH_HZ_ASTROETHICS` (plan, Stellar, x 152).
Not mine: the Sol Assembly vote with `ForceCivics CIVIC_HZ_SOL_COMMONS` (batch DC / DA).

## AI (bench F4 / F5, the memory note on AI civic values)

`_work\compare_vb.py` repeats batch TI's arithmetic of `AI_civicValue` for a peaceful model empire of each era
(Atomic 18 cities x 28, Nanotech 22 x 40, Transhuman 24 x 50, Stellar 26 x 60); it ignores happiness, health and
properties, so it under-rates civics built on them. Two rounds of tuning against the live neighbours (within two
eras, round 7 included) moved: Peer Production research 6 -> 8, culture 5 -> 6, GP 10 -> 15, + commerce 3 %;
Longevity Dividend EXTREME -> HIGH, production 3 -> 4, growth +10 -> +5; Clearing Union HIGH -> MEDIUM + gold 4;
Water Standard EXTREME -> HIGH, gold 6 -> 7; Collective Bargaining production 4 -> 5; Right to Disconnect HIGH ->
MEDIUM, happy 2 -> 3, losses -3 -> -2; Mass Higher Education EXTREME -> HIGH; Lifelong Learning growth +10 -> +5;
Upload Citizenship EXTREME -> HIGH; Planetary Defense Coalition HIGH -> LOW, research 3 -> 5. (An EXTREME upkeep is
worth 350-470 negative points in this arithmetic for those model empires, far more than any one commerce line.)

Final estimate (new / median of the live neighbours / rank among new + neighbours): Peer Production 168 / 275 /
8 of 10; Asteroid Homesteading 236 / 243 / 3 of 6; National Insurance 35 / 92 / 8 of 9; Longevity Dividend 84 / 98 /
5 of 7; Clearing Union 136 / 174 / 5 of 8; Water Standard 86 / 132 / 5 of 7; Collective Bargaining 95 / 268 / 7 of 8;
Right to Disconnect 29 / 947 / 6 of 7; Mass Higher Education 133 / 165 / 7 of 9; Lifelong Learning 9 / 21 / 4 of 6;
Language Academies 81 / 79 / 3 of 7; Plain Language 103 / 69 / 2 of 7; Climate Passport 213 / 310 / 5 of 8; Upload
Citizenship 89 / 172 / 4 of 5; Latifundia 40 / 168 / 6 of 9; Bioregenerative Farming 118 / 191 / 3 of 6; Debris
Mitigation 74 / 244 / 3 of 5; Planetary Protection -50 / 240 / 3 of 5; Planetary Defense Coalition 170 / 181 / 2 of 3;
Sol Commons 211 (only Isolation within two eras, 156). No new civic is the AI's first choice in its category; none
has a flat line that would make it dominant in a small empire (bench F5); none has `iInflation`.

AI weights (per city, all within 2..3; `verify_vb.py` holds the table): National Insurance 3, Longevity Dividend 3,
Right to Disconnect 3, Mass Higher Education 3, Lifelong Learning 3, Debris Mitigation 3, Planetary Protection 3 -
the main line of each is a property, health or happiness the AI does not see or sees only where lacking;
Planetary Defense Coalition 2 (happiness and attitude lines; as round 7's Solar Compact). These are a first pass for
the bench (judge against a baseline: TAPESTRY_TESTS F4 / F5); the WARN lines "AI estimate below an empty civic's"
are this arithmetic and are left as they are (12 of the checker's 20 warnings). The estimate leaves out happiness,
health and percent anger, so Right to Disconnect's fix does not show in it (29).

## Anarchy

The coordinator's rule (round 7, binding): the most common weight of the category's live non-default civics. Read
by `verify_vb.py` from the core file plus the installed round-7 files: Economy 1 (10 x 1), Currency 1 (12 x 1),
Workforce 1 (9 x 1), Agriculture 1 (13 x 1), Foreign Affairs 1 (9 x 1); Welfare 0 (9 x 0), Education 0 (16 x 0),
Language 0 (11 x 0), Immigration 0 (11 x 0), Garbage 0 (12 x 0). Every VB civic follows it.

## Live types named (all checked live, MLF-enabled, not dead, prerequisite technology enabled)

Buildings: Labor Union, University, Communications Satellite, Climate Satellite (core); Planetary Defense Command,
Cislunar Clearing House, Orbital Debris Sentinel Net, Kuiper Ice Terminal, Closed Biosphere Deck, Closed Biosphere
Torus (FutureBuildings); Comet Cistern, Ice-Fed Hydroponics Reservoir (Horizons, installed); Asteroid Mine,
Asteroid Mine (Rare Minerals), Cislunar Asteroid Mine, Martian Asteroid Mine (Pepper2000); the two slavery effect
buildings of the house lines. Improvements: Asteroid Mine, Lunar Mine, Martian Mine, Colony Hydroponics.
Civics in attitude lines: the live Language and Garbage blocks, Off-Planet Dumping, round 7's Right of Asylum,
Solar Compact and Isolation (installed 2026-11-14), and VB's own Climate Passport, Sol Commons, Asteroid
Homesteading. No round-8 building is named. Specialists: the four of the house lines. Hurry: HURRY_GOLD.

## Checks (last runs)

* `python _work\verify_vb.py`: `verify_vb: ERRORS 0   WARNINGS 20   (INFO 14)` (after the review fixes). `python _work\selftest_vb.py`:
  `selftest_vb: 28 OK, 0 FAIL (27 cases + the undamaged copy)` - each case damages a copy in one way (no upkeep,
  upkeep on the charter, unknown / disabled technology, unknown / dead building, inflation, a DO-NOT-USE tag, anarchy
  in a free category, missing Language / Garbage block, Workforce specialists, Currency gold hurry, three charter
  costs, unknown attitude target, AI weight, category, button, tech-less civic, percent sign, short pedia, long dash,
  live text key, plan name, art row). Its WARN lines: MEDIUM / LOW upkeep
  "unusual" for the era (Peer Production, Clearing Union, Plain Language, Right to Disconnect, Planetary Defense
  Coalition: decisions above, each matching a live neighbour - Platform Economy, Credit, Multilingualism,
  Automated, Non-Alignment); Clearing Union foreign trade -10 % (a trade-off in the live form: Certified -10, Paper
  Money -5); Economy 19 and Education 20 civics with round 7 and VB (the plan's two per category; the user's civics
  screen is the list display, `ENGINE_FACTS_R7_CIVIC` 5); the 12 AI-estimate warnings (above).
* `python tools\hz_validate.py staging\VB`: its ERRORS are the round-7 tool not knowing round 8 (to the coordinator):
  "civics belong to batches TV and TI only" and "not in CIVICS_PLAN_R7.tsv" (x20 each); "unknown tech" for the
  round-8 technologies Commons Governance, Space Domain Awareness, Stellar Commons; it treats round 7's installed
  Foreign Affairs Types (`CIVICOPTION_HZ_FOREIGN`, `CIVIC_HZ_ISOLATION`, `_SOLAR_COMPACT`, `_RIGHT_OF_ASYLUM`) as
  "round-7 batch TI, not live" and demands a tech-less default first in "the new option" Foreign Affairs. All are
  live in `Assets\Modules\Horizons\Horizons_TI_*` (my live-type table reads them: 253 civics, 17 options). Its
  remaining WARN: Sol Commons has no Upkeep (decision). Word-count warnings were fixed (all 90-150 now). Last line:
  `ERRORS: 50   WARNINGS: 1` - all 50 of the kinds just listed (full output: `_work\hz_validate_out.txt`).
* `python content\r8\research\coordinator\names_r8.py --batch VB --mine VB --exact`: 0 clashes, exit 0.

## Review (r8-rev-civics, `content\r8\review\REVIEW_VB.md`, 2026-11-15: accepted with fixes)

Sol Commons accepted as designed (bearable when forced). The four binding fixes, all made in `gen_vb.py`:
1. Climate Passport + `YieldModifiers` (0, 4, 0); strategy says production rises.
2. Debris Mitigation research 4 -> 6, Communications Satellite happy +1 -> +2, Climate Satellite health +1 -> +2 (gold
   -3, air -5 kept).
3. Bioregenerative Farming: Farm -1 food dropped; `CommerceModifiers` gold -3 instead; strategy text changed (the
   pedia never named the farm line).
4. Right to Disconnect + `iCivicPercentAnger` -5; strategy text mentions the unrest that disappears.
After them: `verify_vb.py` ERRORS 0 / WARNINGS 20, `selftest_vb.py` 28 OK / 0 FAIL, `compare_vb.py` rerun (numbers
above).

## Doubts and what the coordinator must decide

1. Three round-8 technologies carry VB civics: `TECH_HZ_COMMONS_GOVERNANCE` (Nanotech x135),
   `TECH_HZ_SPACE_DOMAIN_AWARENESS` (Information x112), `TECH_HZ_STELLAR_COMMONS` (Stellar x156; batch DC's), all in
   `TECH_PLAN_R8.tsv` now. They must be emitted by the weave before VB is installed (trap 3: an unresolved TechPrereq
   makes the civic free from turn 0). A rename is one cell in `gen_vb.py`.
2. Sol Commons and the Sol Assembly: the resolution that forces it is not written by VB. If it passes, every player
   loses the Foreign Affairs civic it chose (Solar Compact, PDC ...) for Sol Commons - an engine fact of
   `ForceCivics`, as with the UN's Environmentalism today.
3. (Settled by review finding 3) Bioregenerative Farming's Farm -1 food was dropped for gold -3.
4. Economy (19) and Education (20) pass 18 civics; harmless in the list display the user runs.
5. Planetary Protection in Garbage (planner's doubt 4) kept.
6. The Water Standard is a proposal by analogy (Graham's commodity reserve applied to water); the pedia says so.

## Sources

Checked on 2026-11-14/15 (web pages fetched or searched; standard reference facts I am sure of are marked "known"
and carry a reference anyway).

* **Peer Production**: Y. Benkler, "Coase's Penguin, or, Linux and The Nature of the Firm", Yale Law Journal 112
  (2002) coined "commons-based peer production"; examples Linux, Apache, Wikipedia
  (https://en.wikipedia.org/wiki/Commons-based_peer_production). Linux begun 1991 by Linus Torvalds, a student at the
  University of Helsinki (known). Wikipedia founded 15 January 2001 (known). Elinor Ostrom, Nobel memorial prize in
  economics 2009 (known; also in TECH_DRAFT_R8 row CD).
* **Asteroid Homesteading**: US Commercial Space Launch Competitiveness Act, P.L. 114-90, signed 25 November 2015,
  Title IV "Space Resource Exploration and Utilization" (https://en.wikipedia.org/wiki/Space_law: grants US citizens
  ownership of resources they extract from asteroids or the Moon; text "possess, own, transport, use, and sell",
  51 USC 51303). Luxembourg law of 20 July 2017 on the exploration and use of space resources; UAE Federal Law No. 12
  of 2019; Japan's Space Resources Act 2021 (Library of Congress Global Legal Monitor 2021-09-15,
  https://www.loc.gov/item/global-legal-monitor/2021-09-15/japan-space-resources-act-enacted/: Japan the fourth
  country after the US, Luxembourg, UAE). Outer Space Treaty 1967, Art. I ("province of all mankind") and Art. II (no
  national appropriation) (known). Homestead Act 1862, 160 acres, five years (known).
* **National Insurance**: Beveridge, Social Insurance and Allied Services (Cmd. 6404), 1942, five giants Want,
  Disease, Ignorance, Squalor, Idleness (https://en.wikipedia.org/wiki/Beveridge_Report); National Insurance Act 1946,
  NHS Act 1946, NHS began 5 July 1948 (known); Bismarck's sickness insurance 1883, Britain's National Insurance Act
  1911 (known).
* **Longevity Dividend**: S. J. Olshansky, D. Perry, R. A. Miller, R. N. Butler, "In Pursuit of the Longevity
  Dividend", The Scientist 20 (March 2006) 28-36; about seven years' delay of ageing; Capitol Hill symposium
  12 September 2006, statement of over 90 scientists from 16 nations that slowing ageing is "scientifically
  plausible" (https://www.agingresearch.org/news/in-pursuit-of-the-longevity-dividend/, search results 2026-11-14).
* **Clearing Union**: Keynes's International Clearing Union and the bancor; charges on excess credit as well as debit
  balances (https://en.wikipedia.org/wiki/International_Clearing_Union); drafts from 1941, White Paper 1943 (Cmd.
  6437), Bretton Woods July 1944, White's plan and the IMF (known); European Payments Union 1950-1958, monthly
  clearing, settlement partly in credit, partly in gold (known).
* **Water Standard**: B. Graham, Storage and Stability: A Modern Ever-Normal Granary (McGraw-Hill, 1937), commodity
  reserve currency; World Commodities and World Currency (1944)
  (https://hetwebsite.net/het/profiles/bgraham.htm, https://sites.bu.edu/perry/files/2019/04/monetary_economics_benjamin_graham_revised.pdf).
  LCROSS impact 9 October 2009 confirmed water ice in the lunar south-polar crater Cabeus (known). The water part is
  the planner's analogy and is presented as such.
* **Collective Bargaining**: term first used 1891 by Beatrice Webb (Potter) (https://en.wikipedia.org/wiki/Collective_bargaining);
  National Labor Relations Act 1935 (same page); Saltsjobaden Agreement 1938 between LO and SAF (known);
  J. K. Galbraith, American Capitalism: The Concept of Countervailing Power (1952) (known).
* **Right to Disconnect**: France, Law no. 2016-1088 of 8 August 2016 (El Khomri), in force 1 January 2017 for
  employers of 50 or more (https://en.wikipedia.org/wiki/Right_to_disconnect); Portugal, Law 83/2021 of 6 December
  2021, Labour Code art. 199-A "duty to abstain from contact" except force majeure
  (https://legalblogs.wolterskluwer.com/global-workplace-law-and-policy/the-right-to-disconnect-or-as-portugal-calls-it-the-duty-of-absence-of-contact/);
  Australia, Fair Work Legislation Amendment (Closing Loopholes No. 2) Act 2024, from 26 August 2024, small business
  from 26 August 2025, refuse to monitor, read or respond unless unreasonable (https://www.fairwork.gov.au/right-to-disconnect).
* **Mass Higher Education**: Servicemen's Readjustment Act signed by F. D. Roosevelt 22 June 1944
  (https://en.wikipedia.org/wiki/G.I._Bill); about 2.2 million veterans at colleges and universities by the end in
  1956 (https://www.encyclopedia.com/defense/energy-government-and-defense-magazines/gi-bill-rights); Robbins Report
  1963 and its principle (https://en.wikipedia.org/wiki/Robbins_Report); M. Trow, "Problems in the Transition from
  Elite to Mass Higher Education" (1973), thresholds 15 and 50 percent (search 2026-11-14,
  https://link.springer.com/article/10.1007/s10734-016-0016-x).
* **Lifelong Learning**: first folk high school at Rodding 1844, Grundtvig the founder of the idea, spread to Norway
  1864, Sweden 1868, Finland 1889 (https://en.wikipedia.org/wiki/Folk_high_school); UNESCO, Learning to Be (1972),
  commission chaired by Edgar Faure, former French prime minister, lifelong education as master concept (known).
* **Language Academies**: Accademia della Crusca, Florence 1583, Vocabolario 1612
  (https://en.wikipedia.org/wiki/Accademia_della_Crusca); Academie francaise 1635 (Richelieu), statutes "pure,
  eloquent", dictionary 1694 (known); Real Academia Espanola 1713, motto "Limpia, fija y da esplendor"
  (https://en.wikipedia.org/wiki/Royal_Spanish_Academy); Diccionario de autoridades 1726-1739 (known); Abbe Gregoire's
  report on the necessity and means of annihilating the patois, National Convention, 4 June 1794
  (https://axl.cefan.ulaval.ca/francophonie/gregoire-rapport.htm, search 2026-11-14).
* **Plain Language**: Sweden: language experts beside lawyers in the Ministry of Justice since 1976, Plain Swedish
  Group 1993, Language Act (2009:600) s. 11 "cultivated, simple and comprehensible" (search 2026-11-14:
  plainlanguage.gov "Plain Language in Sweden, the Results After 30 Years"; https://plainlanguage.com/sweden/);
  Plain English Campaign 1979 (known); US Plain Writing Act signed 13 October 2010
  (https://en.wikipedia.org/wiki/Plain_Writing_Act_of_2010).
* **Climate Passport**: Nansen passports 1922-1938, first for Russian refugees whose citizenship the Soviet
  government revoked (about 800,000), honoured by 52 countries by 1942 (https://en.wikipedia.org/wiki/Nansen_passport);
  Nansen's Nobel Peace Prize 1922 (known); WBGU policy paper 9 "Just & In-Time Climate Policy" (2018): climate
  passport on the Nansen model, first for people of low-lying island states, later others, hosts the high emitters
  (https://www.wbgu.de/en/publications/publication/just-in-time-climate-policy-four-initiatives-for-a-fair-transformation).
* **Upload Citizenship**: A. Sandberg, N. Bostrom, Whole Brain Emulation: A Roadmap, FHI Technical Report 2008-3;
  C. Shulman, N. Bostrom, "Sharing the World with Digital Minds" (2020; in Rethinking Moral Status, 2021) (plan notes;
  known). Living authors named as published scholars, not private persons.
* **Latifundia**: Pliny the Elder, Natural History 18.35 (Perseus 18.6.35): "latifundia perdidere Italiam, iam vero et
  provincias: sex domini semissem Africae possidebant, cum interfecit eos Nero princeps"
  (https://en.wikipedia.org/wiki/Latifundium; search 2026-11-14; Ruggeri 2024, https://iris.uniss.it/handle/11388/332729,
  quotes the second sentence); Tiberius Gracchus's land law and death 133 BC (known). The pedia paraphrases, it does
  not quote.
* **Bioregenerative Farming**: BIOS-3, Institute of Biophysics Krasnoyarsk, completed 1972, 3 crew, longest 180 days
  (1972-73) (https://en.wikipedia.org/wiki/BIOS-3); Biosphere 2, Oracle, Arizona, 26 September 1991 - 26 September
  1993, eight crew, oxygen 20.9 to 14.5 percent (https://en.wikipedia.org/wiki/Biosphere_2); MELiSSA, ESA, initiated
  1989 (https://en.wikipedia.org/wiki/MELiSSA); Lunar Palace 1, Beihang University, 105 days, 3 February - 20 May 2014,
  three volunteers (https://en.wikipedia.org/wiki/Yuegong-1).
* **Debris Mitigation**: D. Kessler, B. Cour-Palais, "Collision frequency of artificial satellites: the creation of a
  debris belt", J. Geophys. Res. 83 (1978) (https://en.wikipedia.org/wiki/Space_debris); IADC Space Debris Mitigation
  Guidelines 2002; UN COPUOS guidelines endorsed by General Assembly resolution 62/217 of 22 December 2007
  (https://www.unoosa.org/documents/pdf/spacelaw/sd/COPUOS_space_debris_mitigation_guidelines.pdf; search 2026-11-14).
* **Planetary Protection**: OST Art. IX wording; COSPAR responsible from 1959 (https://en.wikipedia.org/wiki/Planetary_protection);
  Apollo 11, 12, 14 crews quarantined, 21 days, discontinued after Apollo 14
  (https://www.nasa.gov/feature/50-years-ago-apollo-14-crew-leaves-quarantine;
  https://en.wikipedia.org/wiki/Lunar_Receiving_Laboratory); Galileo into Jupiter 21 September 2003 to protect
  Europa, Cassini into Saturn 15 September 2017 to protect Enceladus and Titan (known).
* **Planetary Defense Coalition**: Chelyabinsk 15 February 2013, about 20 m, about 1,500 injured (known); IAWN and
  SMPAG recommended by COPUOS 2013, endorsed by General Assembly resolution 68/75, first meetings 2014
  (https://en.wikipedia.org/wiki/International_Asteroid_Warning_Network); DART struck Dimorphos 26 September 2022,
  orbit shortened by 32 minutes (known).
* **Sol Commons**: Arvid Pardo, Malta's first Permanent Representative to the UN (1964), First Committee 1 November
  1967, "common heritage of mankind" (https://en.wikipedia.org/wiki/Arvid_Pardo); Moon Agreement adopted 5 December
  1979 (res. 34/68), Art. 11 common heritage and international regime, no major spacefaring power has ratified
  (https://en.wikipedia.org/wiki/Moon_Treaty); UNCLOS 1982 Part XI, International Seabed Authority 1994 (known).

## Round 11 language ladder (2026-11-28)

Decision 1 of `content\r11\DECISIONS_R11.md` makes every Language civic a clear step up from the one before it. This
batch's two Language civics: Language Academies `CommerceModifiers` 0/2/6/0 -> 26/28/6/0 and its `iCivicHappiness -1`
removed; Plain Language 3/3/-3/0 -> 45/45/0/0 (its culture -3 removed). Their strategy texts were made true again
("gold, research and culture rise"; no "every city is a little less happy", no "culture falls"); pedia texts,
upkeep, technologies, attitudes and every other effect unchanged. Rule changes: `verify_vb.py` has a table
`LANGUAGE_LADDER` with the two civics' full CommerceModifiers (a different value is an ERROR), exempts their gold and
research from the whitelist's POS_MAX warning (5 / 7 / 10 by era) that the ladder deliberately breaks, and makes an
`iCivicHappiness` on Language Academies an ERROR (`LADDER_NO_TAG`); `selftest_vb.py` has two more cases (29).
`tools\hz_validate.py` (not edited) now WARNs four times "above the sane 7 / 10": expected. Run with
`HZ_EXCLUDE=Horizons` (the batch is installed): verify_vb ERRORS 12 / WARNINGS 23; the 12 errors are all older than
round 11 (round-8 technologies, `CIVICOPTION_HZ_FOREIGN` and round-7 civics not found once the installed module is
excluded) and are the same before and after this change.
