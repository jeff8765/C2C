# Batch DG - the Garden (round 8 "Crescendo", family Destinies)

STATUS 2026-11-15: complete as briefed. `python HZ\content\r8\tools_wip\validate_r8.py HZ\staging\DG` -> `ERRORS: 0
WARNINGS: 2` (both accepted, see "Validator warnings"). `python _work\verify_dg.py` -> `verify_dg: 17 buildings, 3
projects, 7 triggers, 119 text keys - 0 PROBLEMS` (the full run also confirms in the live XML, merges included, that
none of the three restoration kinds obsoletes or is replaced). `python HZ\content\r8\research\coordinator\names_r8.py
--batch DG --mine DG` -> `batch DG: 0 clash(es)`. Author: agent r8-dg. Nothing outside `HZ\staging\DG` was written; the
game was not started.

Run order: `python _work\gen_dg.py` (writes everything except this file and `rehome_DG.tsv`) -> `python
_work\verify_dg.py` (add `--quick` to skip the one-minute live-XML scan) -> the validator. Helpers (read-only):
`_work\look_dg.py` (dump live building entries), `_work\refs_dg.py` (who names a Type), `_work\src\` (the primary
sources downloaded for the quotations: Clements 1916, Gilbert 1600, Green et al. 2017, Zubrin and McKay 1993).

## Files

| file | content |
|---|---|
| `Modules\Horizons\Horizons_DG_CIV4BuildingInfos.xml` | 17 buildings: 5 stations, 8 ordinary, 3 World Wonders, the Epilogue's reward |
| `Modules\Horizons\Horizons_DG_CIV4ProjectInfo.xml` | the megaproject chain, 3 team projects |
| `Modules\Horizons\Horizons_DG_CIV4EventTriggerInfos.xml`, `..._CIV4EventInfos.xml` | 6 chronicle events + `EVENTTRIGGER_HZ_DG_EPILOGUE`, 21 choices |
| `Modules\Horizons\Horizons_DG_CIV4NewConceptInfos.xml` | `CONCEPT_HZ_DG_GARDEN` "Destiny - The Garden", `CONCEPT_HZ_DG_GARDEN_ROAD` "Destiny - The Road of the Garden" |
| `XML\GameText\Modules\Horizons\Horizons_DG_CIV4GameText.xml` | 119 keys, the four technologies' texts included |
| `techs_DG.tsv`, `art_DG.tsv` (40 rows), `hints_DG.json` (2), `rehome_DG.tsv` (2 proposals) | |

## What the batch holds

Costs = house table at the technology's `cost_col` (plan: Artificial Magnetospheres 114, Ecopoiesis 118, Volatile
Import 124, Earth Restoration 125, Guided Succession 126) x1 / x2 / x6, projects x8; finale 150,000.

| Type (BUILDING_HZ_ / PROJECT_HZ_) | name | class | tech | cost | effect |
|---|---|---|---|---|---|
| GARDEN_INSTITUTE | Institute of Planetary Ecology | station 1, NW, Earth | Ecopoiesis | 13,310 | +60 research +20 culture, 3 scientist slots, +2 health; every Terraformed World Wonder +20 percent production; needs the capstones GROVE and CLOUD (1 each, no scaling) |
| GARDEN_RESTORATION | The Great Restoration | station 2, NW, Earth | Earth Restoration | 17,510 | +2 health and +1 happiness in every city, +50 culture, air and water pollution -50; every Direct Air Capture Plant +5 gold, Rewilderness +10 culture, Biosphere Restoration Agency +10 research; needs the Institute 1, Direct Air Capture Plant 4, Rewilderness 3, Biosphere Restoration Agency 2 (no scaling) |
| GARDEN_GREEN_MARS | The Greening of Mars | station 3, marker | - | -1 | +1 happiness in every city, +50 culture; every Martian colony core (`BUILDING_SPACE_COLONY_MARTIAN`) +10 research +15 culture |
| GARDEN_LIVING_WORLDS | Three Living Worlds | station 4, marker | - | -1 | +1 health in every city, +50 culture; each of the 17 Terraformed World Wonders the player owns +25 research +25 culture |
| GARDEN_FINALE | The Garden of Worlds | station 5, finale WW, all Sol categories | Guided Succession | 150,000 | Golden Age, +3 happiness +4 health in every city, +5/+10/+15 percent gold/research/culture everywhere, +300 research +400 culture, 5 Great Scientist points, tourism 100; needs stations 1-4 (count 1, no scaling) and population above 40 while it is built; iHurryCostModifier 10000, iConquestProb 0 |
| GARDENERS_COVENANT | The Gardeners' Covenant | Epilogue reward (iCost -1) | - | -1 | +2 happiness +3 health in every city, +5/+10/+10 percent gold/research/culture, +200 research +200 culture, tourism 50 |
| AURORA_WATCH_STATION | Aurora Watch Station | REG, Mars + Moon | Artificial Magnetospheres | 5,655 | +25 research, 1 scientist slot, +1 health |
| MINI_MAGNETOSPHERE_CANOPY | Mini-Magnetosphere Canopy | REG, Moon + deep space | Artificial Magnetospheres | 5,655 | +3 health, +1 happiness |
| COMET_STEERING_STATION | Comet Steering Station | REG, deep space / Jovian / Titan | Volatile Import | 8,405 | +30 production, +1 trade route |
| ICE_RECEIVING_BASIN | Ice Receiving Basin | REG, Mars + Moon | Volatile Import | 8,405 | the city has fresh water (`bProvidesFreshWater`), +2 health, +1 happiness |
| NITROGEN_EXPORT_WORKS | Nitrogen Export Works | REG, Venus | Volatile Import | 8,405 | +40 gold, +1 trade route |
| BROWNFIELD_RECLAMATION_OFFICE | Brownfield Reclamation Office | REG, Earth | Earth Restoration | 8,755 | +2 happiness, +15 culture, air and water pollution -30, tourism 5 |
| RIVER_RESTORATION_AUTHORITY | River Restoration Authority | REG, Earth, river city | Earth Restoration | 8,755 | +8 food, +2 health, water pollution -40, tourism 5 |
| SUCCESSION_SURVEY_STATION | Succession Survey Station | REG, Mars + Moon, green terrain in reach | Guided Succession | 9,105 | +40 research +10 culture, 2 scientist slots, +1 health |
| BOREALIS_SEA | Borealis Sea | WW, Mars, Ice Receiving Basin in the city | Volatile Import | 50,430 | +4 health +3 happiness +50 culture; every Martian colony core +10 gold +10 culture; Terraformed Mars +25 percent production; tourism 20 |
| MAMMOTH_STEPPE_RESERVE | Mammoth Steppe Reserve | WW, Earth, tundra / taiga / permafrost in reach | Earth Restoration | 52,530 | +1 happiness in every city, +40 culture, air pollution -50, tourism 20; every Rewilderness +10 culture, every Wildlife Corridor +5 culture |
| JEZERO_SUCCESSION_RESERVE | Jezero Succession Reserve | WW, Mars, Green Mars in reach + Succession Survey Station | Guided Succession | 54,630 | +100 research +50 culture, 2 free scientists, tourism 15; every Succession Survey Station +15 research +5 culture |
| DG_L1_SHIELD | L1 Dipole Shield | project 1 (team) | Artificial Magnetospheres | 45,240 | +1 health in every city |
| DG_ICE_CONVOYS | Kuiper Ice Convoys | project 2 (team), needs 1 | Volatile Import | 67,240 | +10 percent gold in every city |
| DG_FIRST_SOWING | The First Sowing | project 3 (team), needs 2 | Guided Succession | 72,840 | +2 happiness in every city |

Every technology unlocks at least one ordinary building (AM 2, VI 3, ER 2, GS 1). Quotas of guide 5.3: 8 ordinary (6-8),
3 World Wonders besides the finale (3-4), 3 projects, 6 chronicle events + the Epilogue, 2 concept pages.

Chronicle events (`EVENTTRIGGER_HZ_DG_*`, all `iWeight -1`, not recurring, `bPickCity` + one required building, world
news, not paced; every choice free - no culture, gold cost, technology percent or population loss): INSTITUTE,
RESTORATION, GREEN_MARS, LIVING_WORLDS (one per station 1-4); BOREALIS ("the first sea of Mars") and MAMMOTH ("the
herds return") as the road's two great moments, one on Mars and one on Earth; EPILOGUE (finale; all three choices
grant The Gardeners' Covenant, plus 20 happy turns / 2 Great Scientists settled / +5 health in the city). On the finale
turn the Epilogue is the only DG popup (DECISIONS: one popup on a finale turn). Gold choices use `bGameSpeedScale`.

## Decisions

1. **Finale on Guided Succession**, the last DG technology, like DK's finale on its last technology; the real gates
   are the two markers (a quarter of Mars green, three Terraformed World Wonders), which take far longer than any
   technology. All Sol map categories (as DK), `ConstructCondition` population above 40 (as DK), `iConquestProb 0`
   as the Dyson Swarm Coordinator: a captured finale is destroyed, so a conqueror cannot win the Garden with
   someone else's garden.
2. **Station 2's three live kinds**: Direct Air Capture Plant (round 7 TB, Carbon Capture), Rewilderness (core, Gaia
   Ecology), Biosphere Restoration Agency (FutureBuildings, Planetary Terraforming) - the air, the land and the
   restoration agency of the terraforming age. None of the three obsoletes or is replaced (verify_dg, live XML), so
   the rule "one never obsolete" holds three times over. Counts 4 / 3 / 2 with `bForceNoPrereqScaling` (DAC needs
   Chemicals and power; Rewilderness needs a State Park and a Chemosynthesis Plant Farm in its city): easy for the
   player's 161 cities, a real goal for a 10-city AI. The Great Restoration strengthens all three kinds everywhere.
3. **Stations 1 and 2 on Earth** (DA's victory text says "built on Earth").
4. **WT's ground**: nothing of DG grows on green land; WT's improvements and buildings are not referenced (no Type of
   another round-8 batch is used except the fixed capstones and DA's victory). The two DG buildings that need green
   terrain (Succession Survey Station, Jezero Succession Reserve) are institutions that study it.
5. **Megaproject chain** = the three acts of making Mars live: shield (Green 2017), water and gas (Zubrin and McKay
   1993), sowing (Graham 2004). Team projects, so that every civilization can run its own programme (as Apollo);
   effects from ENDGAME 4b, each a tag live projects use (iGlobalHealth, CommerceModifiers, iGlobalHappiness).
6. **The "L1 Dipole Shield" is a project, not a wonder**, so that no rival can lock a civilization out of the chain;
   the World Wonders are places (a sea, a reserve on Earth, a reserve on Mars).
7. **AI**: the AI builds the institutes and wonders for their ordinary effects, but it never terraforms (WT notes) and
   the coordinator decided no Python greening (DECISIONS) - so the Greening of Mars, and the Garden, are human-led.
   The concept page says so.
8. **Texts are arrow-independent** (DECISIONS 6): technology pedias name subjects, not the technologies the tree draws
   arrows from; strategies do not say "it leads to".
9. Not made: gp_names (not in guide 5.3 for destinies); units (none fits: the volatile trade's tugs would be
   decoration); no Venus or ice-moon features (WT's reasoning holds: they would be decoration for the human only, and
   there is no living-Venus proposal).

## Validator warnings (accepted)

* `[BUILDING_HZ_GARDEN_FINALE] World Wonder without <iConquestProb>100` - deliberate (decision 1; DK's finale and the
  Dyson Swarm Coordinator have 0).
* `[BUILDING_HZ_GARDENERS_COVENANT] no <PrereqTech>` - an event-only building (`iCost -1`), as the markers and round
  4's memorials.

## Engine facts used (read in `HZ\engine\c2c\Sources` unless marked)

* `bProvidesFreshWater` -> `CvCity::changeFreshWater` in `processBuilding` (CvCity.cpp 4976); `bFreshWater` is the
  REQUIREMENT "city on fresh water" (18314) - not used.
* `bRiver`: the city plot must be on a river (`CvCity::canConstruct`, CvCity.cpp 18305).
* `bGoldenAge` read in CvBuildingInfo.cpp 2108, applied on completion (CvCity.cpp 14465).
* `iGlobalHealth`, `iGlobalHappiness`, `iTradeRoutes`, `GlobalCommerceModifiers` read in CvBuildingInfo.cpp 2165-2336.
* Markers, finale, victory, epilogue: ENDGAME_FACTS 1c, 8b, 10d; DA's `HzCrescendo._ruleGreen` / `_ruleLiving` (read):
  Green Mars counts Martian LAND plots of every Martian terrain, Green Mars included, needs ceil(land/4), at least 12,
  plots owned by the team (`CyPlot.getTeam`), gate = team owns the Institute and knows the technology of
  BUILD_TERRAFORM_MARS; Living Worlds = 3 of DA's list of 17 Terraformed World Wonders. The marker help texts state
  exactly this ("checked every few turns" because DA scans on a five-turn rhythm).
* Events (memory c2c-event-authoring-gotchas, EV notes): `BuildingExtraCommerces` with `bPickCity` is local to the
  picked city and only names the trigger's own building; no `iCulture` (int32 ceiling), no `iTechPercent`, no
  `iFood`; one always-applicable choice; world news `%s1_civ_adjective` = own civilization, body `%s2_city`.
* Live terrain names: `BUILD_TERRAFORM_MARS` is shown as "Terraform towards Green Mars" (texts use that wording).

## Quotations (all four checked at a primary source)

* Artificial Magnetospheres: "A future Mars protected from the direct solar wind should come to a new equilibrium
  allowing an extensive atmosphere to support liquid water on its surface." - J. L. Green, J. Hollingsworth, D. Brain,
  V. Airapetian, A. Glocer, A. Pulkkinen, C. Dong, R. Bamford, "A Future Mars Environment for Science and Exploration",
  Planetary Science Vision 2050 Workshop 2017 (LPI Contrib. No. 1989), abstract 8250, caption of Figure 2 - text
  extracted from the PDF (`_work\src\green2017.txt`).
* Volatile Import: "...strange as it may seem, it is easier to move an asteroid from the outer solar system to Mars
  than it is to do so from the Main Belt or any other inner solar system orbit." - R. M. Zubrin and C. P. McKay,
  "Technological Requirements for Terraforming Mars", AIAA-93-2005 (1993), section "Moving Ammonia Asteroids"
  (marspapers.org PDF, `_work\src\zubrin1993.txt`).
* Earth Restoration: "I am convinced that only by setting aside half the planet in reserve, or more, can we save the
  living part of the environment and achieve the stabilization required for our own survival." - E. O. Wilson,
  Half-Earth (2016), opening pages - wording as reproduced by the E. O. Wilson Biodiversity Foundation and Aeon (two
  independent secondary sources agree; the book itself was not reachable).
* Guided Succession: "As an organism the formation arises, grows, matures, and dies... each climax formation is able
  to reproduce itself, repeating with essential fidelity the stages of its development." - F. E. Clements, Plant
  Succession (Carnegie Institution of Washington Publ. 242, 1916), chapter I, first paragraph (archive.org full text
  `cu31924000531818`, `_work\src\clements1916.txt` line 1592 ff.; the ellipsis replaces one sentence and the word
  "Furthermore,").

## Sources of the facts in the texts

* Mars lost its field billions of years ago; Mars Express and MAVEN measured the loss; 0.1 kg/s oxygen-ion escape; 1-2
  tesla dipole at Mars-Sun L1; about 4 degrees of warming releases the CO2 of the northern cap: Green et al. 2017
  (above). MAVEN: launched 18 Nov 2013, Mars orbit 22 Sep 2014, loss rises in solar storms (NASA, Nov 2015), widespread
  aurora 2014, proton aurora (Deighan et al. 2018): Wikipedia "MAVEN". Mars-Sun L1 about 1.1 million km sunward:
  computed (r = a (m/3M)^(1/3)).
* Remnant crustal fields localised in the southern hemisphere; plasma torus from a Mars moon: Bamford et al., "How to
  create an artificial magnetosphere for Mars", Acta Astronautica 190 (2022) 323-333 (arXiv 2111.06887 abstract).
* Lunar swirls / mini-magnetospheres, the electric field at the edge does the deflecting, laboratory plasma tunnel:
  Bamford et al., Phys. Rev. Lett. 109, 081101 (2012) (arXiv 1207.2076; RAL Space and CERN Courier summaries).
* Zubrin and McKay 1993: 10 billion tonne ammonia body, 2.6 km, 12 AU, delta-v 0.3 km/s, four 5,000 MW NTRs, 10 years
  thrust + 20 years coast, a trillion tonnes of water melted and about 3 degrees per impact, 40 missions double the
  nitrogen, one a year -> temperate Mars in about half a century, each impact = about 70,000 one-megaton bombs:
  the paper (above). Fogg, Terraforming: Engineering Planetary Environments (SAE, 1995) and Birch, "Terraforming Venus
  quickly", JBIS 44 (1991): as the plan row (scout-checked); not re-fetched.
* O'Neill, "The colonization of space", Physics Today, September 1974; The High Frontier (1976): plan row.
  UN Decade on Ecosystem Restoration 2021-2030, proclaimed by UNGA resolution 73/284 of 1 March 2019: UNEP/FAO media
  advisory, UNESCO page. Kunming-Montreal framework adopted 19 December 2022 at COP15 in Montreal, 30 percent of land
  and water by 2030: Wikipedia.
* Landschaftspark Duisburg-Nord: Thyssen ironworks, pig iron 1901-1985, Latz + Partner 1991, climbers on the concrete
  walls, divers in the old gas tank, gardens in the bunkers: Wikipedia.
* Elwha: Elwha Dam (1910-13) and Glines Canyon Dam (1927); removal began September 2011, Glines Canyon finished 26
  August 2014; largest dam removal in history until 2024 (NOAA); 10.5 million tonnes of sediment; eight anadromous
  species returned; pink salmon from 250,000 to near zero: Wikipedia "Elwha Ecosystem Restoration".
* Surtsey: reached the surface 14 November 1963, eruption to 5 June 1967, nature reserve 1965, World Heritage 2008,
  only scientists may land, first vascular plant Cakile arctica (sea rocket) on the northern shore, spring 1965:
  Wikipedia "Surtsey".
* Krakatau: Treub's botanical visit June/July 1886, almost three years after the eruption (Backer 1929 via Springer
  chapter); published 1888. Mount St Helens 18 May 1980: standard. Clements 1916: the book (above). J. M. Graham,
  Astrobiology 4(2): 168-195 (2004): WT notes (verified there).
* Venus: 96.5 percent CO2, 3.5 percent nitrogen, atmosphere about 93 times the mass of Earth's, total nitrogen
  "roughly four times" Earth's (text says "several times"): Wikipedia "Atmosphere of Venus". Mars nitrogen about 2
  percent of a 6 mbar atmosphere: Wikipedia "Terraforming of Mars".
* DART struck Dimorphos 26 September 2022, orbit shortened by 32-33 minutes; the first deliberate change of a
  celestial body's motion: Wikipedia "Double Asteroid Redirection Test".
* Vastitas Borealis 4-5 km below the mean radius; possible shorelines (Viking 1976); MARSIS radar on Mars Express found
  a dielectric constant like low-density sediments; ocean on nearly a third of the surface: Wikipedia "Vastitas
  Borealis", "Mars ocean hypothesis".
* Mammoth steppe from the Iberian Peninsula across Eurasia and Beringia into north-western Canada; mammoth, woolly
  rhinoceros, horse, steppe bison, reindeer, saiga: Wikipedia "Mammoth steppe". Pleistocene Park: Kolyma River south
  of Chersky, Sakha; grazing from 1988, park 1996; Yakutian horses, moose, reindeer, muskox, wisent, yaks; trampled
  snow keeps permafrost colder: Wikipedia "Pleistocene Park".
* Jezero: 45 km, edge of Isidis, a lake and a delta, Perseverance landed 18 February 2021: Wikipedia "Jezero (crater)".
* NASA SP-414 "On the Habitability of Mars: An Approach to Planetary Ecosynthesis" (1976, eds. Averner and MacElroy,
  NASA Ames): "no fundamental, insuperable limitation of the ability of Mars to support a terrestrial ecology",
  lack of oxygen keeps people from living there unaided: NTRS record 19770005775.

## Open / for the coordinator

* `BUILDING_HZ_CAPSTONE_GROVE` / `_CLOUD` (batches CG, CC) are not staged yet; the Institute names the fixed Types.
* Re-home proposals (`rehome_DG.tsv`): the two live magnetic-field buildings (Martian Magnetic Field Generator, Uranian
  Lunar Magnetic Field) from Planetary Defenses (col 119) to Artificial Magnetospheres (col 114), SAFE-EARLIER by hand.
  NOT proposed: the four live bombardment buildings (ammonia / hydrogen / cometary) would be the subject of Volatile
  Import, but moving them later (col 119 -> 124) would strand Martian Material Supply (Asteroid Extraction) and the
  captured asteroid / comet units that build them.
* The player's game: nothing of DG fires on install (every trigger needs a new building), nothing is granted, no
  live content is changed.

## Tests wanted in the game

| id | test | look at |
|---|---|---|
| DG-1 | WorldBuilder: give a player both capstones + Ecopoiesis | Institute offered on Earth only; the 17 Terraformed wonders show +20 percent production; chronicle popup INSTITUTE on completion |
| DG-2 | the Great Restoration with 4/3/2 restoration buildings | offered only then; GBEC on the three kinds visible in their help |
| DG-3 | Python grants of the two markers (DA probe P6) | GREEN_MARS / LIVING_WORLDS popups on the turn of the grant; GBEC on Martian cores / terraformed wonders |
| DG-4 | finale | Golden Age, Epilogue popup alone on that turn, The Gardeners' Covenant in the finale's city, victory at the end of the turn (non-Mastery) |
| DG-5 | Ice Receiving Basin in a Martian city | city counts as fresh water (health line); Borealis Sea offered |
| DG-6 | project chain | stage 2 refused before stage 1; effects applied once |

## Revert

Delete the staged files from `Assets\Modules\Horizons` (`Horizons_DG_*`) and
`Assets\XML\GameText\Modules\Horizons\Horizons_DG_CIV4GameText.xml`. Buildings, projects and events are remapped by
Type in saves (ENDGAME 1e); a save that holds a DG building after the files are gone was not tested.
