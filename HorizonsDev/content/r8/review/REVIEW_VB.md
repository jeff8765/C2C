ACCEPTED (after fixes, 2026-11-15 01:25) - first verdict 00:55 was ACCEPTED WITH FIXES (four civics useless or a trap); all four re-checked in the staged XML and GameText, see "Re-check" at the end.

# Review of batch VB - 20 civics in ten live categories

Reviewer: r8-rev-civics. Read: `notes_VB.md`, `_work\gen_vb.py` (the whole table and writer), the staged civic XML and
GameText, `art_VB.tsv`, `_work\compare_VB.md`; the live civics through `content\r7\civic_census.py`
(`review\_work\r8-rev-civics\census.txt`) and round 7's installed TV / TI files; every named Type looked up in the live
Assets XML with comments blanked (`review\_work\r8-rev-civics\findtypes.py`). Engine lines read for this review:
`CvPlot.cpp:8068-8125` (improvement yields summed over all civics), `CvPlayerAI.cpp:17538-17560, 17740-17748` (switch
brakes), `CvCity.cpp:5715-5732` (percent anger).

Housekeeping: at 00:31 I ran `_work\gen_vb.py` once by mistake while running the checkers. It rewrote the four outputs
from the unchanged table (same sizes: art 5,767, civics_VB.tsv 8,289 bytes); nothing else was touched.

## Tools (last lines)

- `verify_vb.py`: `verify_vb: ERRORS 0   WARNINGS 21   (INFO 14)`; `selftest_vb.py`: `28 OK, 0 FAIL`.
- `tools\hz_validate.py staging\VB`: `ERRORS: 50   WARNINGS: 1`. All tool limits: 40 = "civics belong to TV and TI
  only" / "not in CIVICS_PLAN_R7.tsv"; 3 = "unknown tech" for the round-8 plan technologies Commons Governance,
  Space Domain Awareness, Stellar Commons (all rows of `TECH_PLAN_R8.tsv`); 7 = round 7's installed Foreign Affairs
  Types read as staged (`CIVICOPTION_HZ_FOREIGN`, `CIVIC_HZ_ISOLATION` - tech-less, first -, `CIVIC_HZ_SOLAR_COMPACT`,
  `CIVIC_HZ_RIGHT_OF_ASYLUM`: all live in `Assets\Modules\Horizons\Horizons_TI_CIV4CivicInfos.xml`); WARN = Sol
  Commons without Upkeep (a decision, accepted below).
- `validate_r8.py staging\VB`: `ERRORS: 7   WARNINGS: 2` - the same seven Foreign Affairs lines; the two warnings
  are Sol Commons' missing Upkeep and the plan's "(scouted)" suffix on its technology.
- `names_r8.py --batch VB`: `batch VB: 0 clash(es)`.

## Checked and found sound

- Engine: live shapes and the live tag set; no "Do NOT use" tag, no `iInflation`; anarchy = the category's mode
  (1 in Economy, Currency, Workforce, Agriculture, Foreign Affairs; 0 in the five free categories - the AI's switch
  brakes are per player, `getMaxAnarchyTurns`, so free civics do not unlock turn-by-turn switching); `iAIWeight` 2-3
  per city. Every Type named is live and buildable by its time: the four Pepper2000 mine buildings, Cislunar Clearing
  House (FB4), Kuiper Ice Terminal (FB5), Closed Biosphere Deck / Biosphere Torus (FB12 / FB8, re-homed to Closed
  Ecosystems by round 7), Debris Sentinel (FB8), Planetary Defense Command (FB2), Comet Cistern (OH), Ice-Fed
  Hydroponics Reservoir (RS), Labor Union, University, Communications / Climate Satellite; the five improvements; the
  attitude targets (core Off-Planet Dumping, round 7's three, VB's own three - resolved in pass 3). Every technology is
  live and of the stated era, or a round-8 plan row.
- Sol Commons as a forced civic (the coordinator's question): no Upkeep (none charged, `getSingleCivicUpkeep`); every
  positive line needs no technology and helps any civilization (+1 trade route, foreign trade +15, +1 attitude
  between holders - under force everybody holds it); NPCs get nothing (`processCivics` returns for them). The only
  costs fall where a civilization has chosen space mining: -1 happy in a city per private asteroid-mine building
  (four Pepper2000 kinds, Information era or later; at most two in one city in practice) and -1 from AIs toward a
  player who runs Asteroid Homesteading. Bearable for anyone forced into it, a 161-city megacity empire included:
  ACCEPTED as designed. (Not VB's, for the coordinator / DC: a passed force replaces every player's chosen Foreign
  Affairs civic while it holds, and every switch sends "X adopted Sol Commons" messages - messages, not popups.)
- The five unusual upkeep levels (Peer Production, Clearing Union, Right to Disconnect, Plain Language MEDIUM;
  Planetary Defense Coalition LOW) each match a live neighbour of the same role (Platform Economy, Credit, Automated,
  Multilingualism, Non-Alignment): accepted. Upkeep is no price in the player's game; for the AI none of them makes
  the civic dominant (no new civic is first in its category by the author's estimate).
- The AI weights (+3 on seven, +2 on Planetary Defense Coalition): within the per-city rule; three of them sit on
  health / happiness civics rather than property civics (Longevity Dividend, Right to Disconnect, Planetary Defense
  Coalition) - harmless at 2-3. Accepted.
- Texts: ASCII, no `%` / `<` / `>` / `&` outside the attitude token, 90-150 words. Quotations: two, both checked -
  the Real Academia's motto "Limpia, fija y da esplendor" translated, and the title of Benkler's paper (Yale Law
  Journal 112, 2002). Facts spot-checked (well over a third): Linux 1991, Wikipedia January 2001, Ostrom 2009; CSLCA 25
  November 2015, Luxembourg 20 July 2017, UAE 2019, Japan 2021, Homestead Act 1862 / 160 acres / five years; Beveridge
  1942 and the five giants, NI Act 1946, NHS 5 July 1948, Bismarck 1883, Britain 1911; Olshansky et al. March 2006,
  seven years; Keynes from 1941, Bretton Woods July 1944, EPU 1950-58; Graham 1937 / 1944, LCROSS 2009; Potter 1891,
  Wagner Act 1935, Saltsjobaden 1938, Galbraith 1952; France 2016 / 2017, Portugal 2021, Australia 2024 / 2025; GI Bill
  22 June 1944 and 2.2 million, Robbins 1963, Trow 1973 with 15 / 50 percent; Rodding 1844, Learning to Be 1972; Crusca
  1583 / 1612, Academie 1635 / 1694, RAE 1713 / 1726-39, Gregoire 1794; Plain Writing Act 13 October 2010; Nansen 1922,
  52 countries by 1942, WBGU 2018; Pliny NH 18.35 (paraphrased correctly, six owners of half of Africa, Nero), Tiberius
  Gracchus 133 BC; BIOS-3 1972 / 180 days, Biosphere 2 from 26 September 1991 with oxygen 20.9 to 14.5, MELiSSA 1989,
  Lunar Palace 1 2014 / 105 days; Kessler and Cour-Palais 1978, IADC 2002, UN December 2007; Apollo 11 / 12 / 14
  quarantine, Galileo 2003, Cassini 2017; Chelyabinsk 2013, IAWN / SMPAG 2014, DART 26 September 2022 and 32 minutes;
  Pardo 1 November 1967, UNCLOS 1982, ISA 1994, Moon Agreement 1979 unratified by the great spacefaring powers. All
  correct. Strategy texts match the XML.

## Findings

1. **FIX (useless: dominated)** - `CIVIC_HZ_CLIMATE_PASSPORT` (Immigration, Nanotech) against round 7's Right of
   Asylum (Atomic, live, two eras back, same HIGH upkeep and anarchy 0): both have food-to-grow -15; Right of Asylum
   adds great people +15, research +3, culture +6 for gold -2; Climate Passport adds disease +3 and -1 happy in the
   largest cities, and its only good besides growth is +1 attitude from AIs that themselves run Climate Passport or
   Right of Asylum. Nobody would take it. What to do: give it the strength its own text names ("open doors bring
   workers") - recommended `YieldModifiers` (0, 4, 0) (between nothing and Guest Workers' +6) - and keep its costs.
   Strategy text: say that production rises.

2. **FIX (useless: dominated)** - `CIVIC_HZ_DEBRIS_MITIGATION` (Garbage, Information) against Recycled (Atomic, live,
   HIGH, anarchy 0): Recycled gives health +2, happy +1, yields 2/3/5, gold +5, research +2, air and water pollution
   -15, upgrades and military production +5; Debris Mitigation gives research +4, gold -3, air -5 and +1 happy / +1
   health only in cities with a Communications / Climate Satellite. It is better at nothing but 2 points of research,
   and Waste to Energy (Atomic) is stronger still. What to do: make it the research-and-orbit choice in earnest -
   recommended research 4 -> 6 and the two satellite lines +1 -> +2 (happy on Communications Satellite, health on
   Climate Satellite; whitelist 1-3), keeping gold -3 and air -5 as they are. Strategy text unchanged in kind.

3. **FIX (trap; decided as the coordinator asked)** - `CIVIC_HZ_BIOREGENERATIVE_FARMING`: the `ImprovementYieldChanges`
   line Farm -1 food. (a) For the player's empire (161 cities, Earth's cities full of farms) it costs one food on every
   farm plot for +5 percent food and +2 health: a loss everywhere except in space-only empires - the civic is a trap
   or dead. (b) The AI rates it by its own farm count (the author's estimate -182, below every live neighbour): no AI
   with farms ever takes it. (c) The line also acts when nobody runs the civic: `CvPlot::calculateImprovementYieldChange`
   sums the improvement lines of ALL civics for unowned plots and "optimal" yields (`CvPlot.cpp:8110-8121`), so it
   lowers every AI's estimate of farms on unowned land in every game. What to do: drop the Farm line and carry the
   plan's "costly detour" as a price every empire pays in proportion - recommended `CommerceModifiers` gold -3
   (sealed farms are expensive). Then it is a sidegrade to Lab-Grown Food (health and space food against Lab-Grown's
   gold, happiness and growth). Pedia / strategy: replace "every Farm yields one food less" with the gold cost.

4. **FIX (useless: dominated)** - `CIVIC_HZ_RIGHT_TO_DISCONNECT` (Workforce, Transhuman) against Automated (Nanotech,
   live, MEDIUM): Automated gives health +3 (here +2), happy +1 (here +3), three free android workers in every city,
   workers +25, trade yields, and no yield loss; Right to Disconnect's only edge is +2 happy, which a 300-citizen
   orbital does not feel, against production and research -2. What to do: give it a line that matters where its text
   says it should (calmer, healthier megacities) - recommended `iCivicPercentAnger` -5 (about 15 fewer angry citizens
   in a 300-citizen city; live range -25..+20, Phronesis / Eco-Friendly -25), keeping health +2, happy +3 and the two
   small losses; strategy text: "a share of the unrest in every city disappears".

5. NOTE - weaker than one neighbour but with a profile of their own, no change: Plain Language (below round 7's
   Multilingualism in commerce and happiness, but -10 city-count maintenance where Multilingualism pays +5, and
   MEDIUM against World Language's HIGH); Language Academies (below Vernacular Literature in happiness and great
   people, but distance maintenance -10 and the best culture line of its era); Longevity Dividend (far below
   Eco-Friendly, which costs EXTREME upkeep and anarchy 3; this one is free to switch); Planetary Protection (properties
   and HIGH upkeep against Off-Planet Dumping's happiness, growth and EXTREME upkeep).

6. NOTE - Planetary Defense Coalition's -1 toward Isolation hits players still in the Foreign Affairs default
   (possibly the player); round 7's Gunboat Diplomacy and Soft Power carry the same line. Accepted.

7. NOTE for the install (trap 3): three civics depend on round-8 technologies (`TECH_HZ_COMMONS_GOVERNANCE`,
   `TECH_HZ_SPACE_DOMAIN_AWARENESS`, `TECH_HZ_STELLAR_COMMONS`); if the weave does not emit them the civics are free from
   turn 0 - `Xml_MissingTypes.log` must not name them.

8. NOTE - Economy 19 and Education 20 civics after this batch: the list display (the player's setting) is
   unaffected; the icon display runs past 18 at 1,123 pixels.

## After the fixes

The author changes the table (findings 1-4), regenerates, re-runs `verify_vb.py`, `selftest_vb.py`, `compare_vb.py`,
refreshes `notes_VB.md`, and messages r8-rev-civics. I re-check exactly these findings.

## Re-check (2026-11-15 01:25, read in the staged files, not in the author's report)

1. Done: Climate Passport has `YieldModifiers` 0/4/0 beside its growth, disease, largest-city and attitude lines;
   strategy text "the newcomers' work raises production". Now a sidegrade to Right of Asylum (production against great
   people, research and culture).
2. Done: Debris Mitigation research +6 (gold -3 kept), Communications Satellite +2 happy, Climate Satellite +2 health,
   air -5 kept. A research-and-orbit sidegrade to Recycled.
3. Done: Bioregenerative Farming has no `IMPROVEMENT_FARM` line any more (only Colony Hydroponics +1 food), and
   `CommerceModifiers` gold -3; no text in the GameText mentions farms; strategy text "Sealed farms are a costly detour:
   gold income falls".
4. Done: Right to Disconnect has `iCivicPercentAnger` -5 beside health +2, happy +3 and the two -2 lines; strategy text
   "a share of the unrest in every city disappears".
Tools (I ran no generator this time): `verify_vb.py` ERRORS 0 WARNINGS 20 (INFO 14); `selftest_vb.py` 28 OK, 0 FAIL;
`validate_r8.py` ERRORS 7 WARNINGS 2 (unchanged: round 7's Foreign Affairs Types read as staged; Sol Commons' upkeep
decision); names 0 clashes; GameText ASCII only.
