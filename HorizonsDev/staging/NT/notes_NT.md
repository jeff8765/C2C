# Batch NT - tradition promotions and the destinies' veteran lines (round 8 "Crescendo")

Author: r8-nt, 2026-11-14. Generator `_work\gen_nt.py` (one table; never hand-edit the XML), checker `_work\verify_nt.py`.

## Files

| file | what |
|---|---|
| `Modules\Horizons\Horizons_NT_CIV4PromotionInfos.xml` | 20 `PROMOTION_HZ_TRADITION_<THREAD>` + 15 `PROMOTION_HZ_VETERAN_<DESTINY>1..3` |
| `Modules\Horizons\Horizons_NT_CIV4PromotionLineInfos.xml` | 5 `PROMOTIONLINE_HZ_VETERAN_<DESTINY>` |
| `XML\GameText\Modules\Horizons\Horizons_NT_CIV4GameText.xml` | 75 keys (name + one-paragraph `_PEDIA` per promotion, used as `Help`; line names) |
| `traditions_NT.tsv` | for the thread authors: promotion, capstone, qualifying combats, effect (generated) |
| `capstone_tag_NT.md` | the engine chain (FreePromoTypes -> unit) and the exact capstone block |
| `art_NT.tsv` | 35 `promo` buttons |

Last lines: `verify_nt: 35 promotions, 5 lines, 75 texts, 35 art rows; 0 problems`;
`hz_validate`: `ERRORS: 121 WARNINGS: 6` - all of them tool limits or deliberate, listed below.

## Decisions

1. **Free grant reaches only qualifying units** (engine read, `capstone_tag_NT.md`): `CvCity::addProductionExperience`
   -> `assignPromotionsFromBuildingChecked` -> `canAcquirePromotion(Promote|ForFree)` -> `isPromotionValid` unit-combat
   test (`CvUnit.cpp` 19709-19726). No `FreePromotionCondition` is needed. An EMPTY `UnitCombats` list would hand the
   promotion to every unit (`bValid = bFree`), so every tradition lists its combats (the checker enforces it).
2. **Traditions are capstone-only**: `TechPrereq TECH_DUMMY`. Without a gate any qualifying unit could pick the
   promotion with experience. Free grants and the later keep-checks skip the tech (19470, 19681; `canKeepPromotion`
   treats the grant as free, `setHasPromotion(e, true)` defaults to `bFree = true`, `CvUnit.h` 1567). This is the mod's
   own idiom for building-only promotions, and it is live: `PROMOTION_ARCHER_TRADITION` (granted by
   `BUILDING_EFFECT_TRADITION_ARCHERY`, tech Bronze Working), `PROMOTION_TATTOO` (`BUILDING_TATTOO_PARLOR`,
   `BUILDING_TATTOOER`), `PROMOTION_WEATHER_FORECAST_*` (`BUILDING_WEATHER_STATION`) - all live buildings.
   **hz_validate counts it as 20 errors ("TECH_DUMMY is DISABLED (dead content)")** - the rule is meant for dead
   content and does not fit here. Alternatives considered and rejected: `iLevelPrereq`, `MinEraType`, game options
   (all also block the free grant: 19284, 19336, 19634); `bStatus` (blocks it too, 19228); a self-referencing
   `PromotionPrereq` (works in the code paths I read, but the pedia would list the promotion as its own prerequisite
   and I did not read the loader's handling of a self reference). **Coordinator to decide**; if TECH_DUMMY is
   refused, set `TRADITION_TECH = None` in the generator (traditions then become ordinary pickable promotions as
   well) - one line.
3. Traditions are not in a promotion line (a line rank above 1 is refused even for a free grant, 19401-19413) and
   carry no `MinEraType` / `iLevelPrereq` / options (those apply to free grants too).
4. Veteran lines: earned (not free); qualify on the home guard's late combats (ROBOT, CLONES, HITECH, ASSAULT_MECH,
   DREADNOUGHT, NANITE, TRACKED, HOVERCRAFT, ANTIGRAV_CRAFT, HELICOPTER, GUNSHIP, STRIKE_TEAM, SIEGE, GUN,
   ORBITAL_AIRCRAFT, STEALTH, SUPERSONIC_PLANES, NUCLEAR_SHIPS, SUBMARINE) and the Fleet of Sol (NS's
   `UNITCOMBAT_HZ_SPACE_ESCORT/_CAPITAL/_CARRIER/_INFANTRY` plus the live primaries EARLY_/NUCLEAR_/ANTIMATTER_SPACESHIP,
   so they work even before NS's merge entries); not on PACIFIST and `UNITCOMBAT_HZ_SPACE_CIVIL`. `MinEraType
   C2C_ERA_NANOTECH` keeps older units of the same combats (a WWI tank is TRACKED) out: the unit's era sub-combat
   comes from its PrereqAndTech's era (`CvUnitInfo::getEraInfo` 1847, `doPostLoadCaching` ~5963-5983) and is checked
   at `CvUnit.cpp` 19336-19353. Ranks: line priorities 1-3, each rank `PromotionPrereq` the one before, line combats
   restated on every rank (as NS does). Every rank's effect is one `CvPlayerAI::AI_promotionValue` scores
   (`CvPlayerAI.cpp` 27146 ff.: city defence 29206, combat percent 29756, experience 30747, collateral
   protection 30705, heals, moves, visibility, first strikes, upkeep).
5. Rank technologies: rank 1 and 2 on round-8 technologies of the draft (Types final per guide 2), rank 3 on a live
   Stellar technology. `USE_R8_TECHS = False` falls back to live technologies for every rank.
6. Display names: "Tradition of the <Thread>", "Veteran of the <Destiny> I-III" - none in `names_existing_r8.tsv`
   (checker), none in other staged batches (grep of `staging\*\XML\GameText` for "Tradition of the" / "Veteran of
   the": no hits on 2026-11-14).
7. `Help` points at the `_PEDIA` paragraph (as batch NS does), so the hover and the pedia show the history; the engine
   adds the effect lines itself.

## Traditions (what each does)

| thread | qualifying combats | effect |
|---|---|---|
| ARENA | melee, archer, throwing, mounted, gun | +5 percent strength |
| BRUSH | recon, explorer, hunter, air recon, balloon | +1 sight |
| STAGE | entertainer | +1 happiness in the city where it stands (`iCelebrityHappy`, `CvCity::getCelebrityHappiness`) |
| TALE | foot, mounted, siege, ships | +10 percent experience |
| INN | foot, mounted, trade, settler | +10 heal in friendly lands |
| LENS | ships, siege, rocket launcher | +1 sight |
| FLASK | siege, rocket launcher | +10 percent collateral damage |
| MINE | siege, combat worker, worker | +10 percent city attack; +25 percent work on hills (workers only, `CvUnit.cpp` 20818-20825) |
| WHEEL | wheeled, tracked, trade | may use enemy roads |
| WING | eight aircraft combats | +5 evasion |
| SEAL | land military | -10 percent upkeep |
| SHADOW | spy, recon, explorer, strike team | +10 evasion (spies: lowers `getSpyInterceptPercent`, `CvUnit.cpp` 11045-11049), +10 withdrawal |
| WALL | melee, archer, throwing, gun, defensive siege | +10 percent city defence |
| BELL | health care, law enforcement | +5 same-tile heal; +10 investigation |
| ALTAR | foot, mounted | 10 percent chance to heal after a victory (`CvUnit.cpp` 4680) |
| BEAST | mounted, hunter, recon, explorer | +15 percent vs animals |
| GROVE | foot, recon, hunter | +10 percent defence in six forest / jungle features |
| CLOUD | ships | +10 percent defence on the six sea terrains |
| HOME | worker, sea worker, combat worker | +10 percent work rate (`iWorkRateModifier`, read `CvInfos.cpp` 4773, applied `CvUnit.cpp` 20831) |
| MIND | land military | +10 collateral damage protection |

Space units: no tradition targets the space sub-combats (capstones stand mostly in Earth cities; a space city with a
capstone trains hulls that would get nothing). If the coordinator wants it, add `HZ_SPACE_CIVIL`/`HZ_SPACE_HULL` to
INN or HOME in the table.

## Veteran lines

| line | rank 1 | rank 2 | rank 3 |
|---|---|---|---|
| Swarm | Molecular Machines: +15 city defence | Mercury Disassembly: +15 city defence, +15 collateral protection | Star Lifting: +10 percent strength |
| Voyage | Exo-Earth Imaging: +1 sight | Cycler Orbits: +10 heal neutral and enemy lands | Generation Ships: +1 move |
| Garden | Solar Geoengineering: +10 heal friendly | Ecopoiesis: +10 adjacent heal | Planetary Terraforming: +10 percent strength |
| Concord | Commons Governance: -15 percent upkeep | Interplanetary Federalism: +15 city defence | Cultural Evolution: +10 percent strength, -15 percent upkeep |
| Chronicle | Deep-Time Archives: +25 percent experience | Memory Prostheses: +1 first strike | Cosmic Perspective: +10 percent strength |

## hz_validate errors (121) - all tool limits or deliberate

* 20 x `TECH_DUMMY ... DISABLED (dead content)` - deliberate, decision 2.
* 75 x unknown `UNITCOMBAT_HZ_SPACE_*` - batch NS's combats (fixed list in `staging\NS\subcombats_NS.tsv`); the tool
  does not read NS's UnitCombatInfos file yet.
* 15 x unknown `PROMOTIONLINE_HZ_VETERAN_*` and the WARN "file name does not match any known kind" - the tool does not
  know PromotionLineInfo (ENGINE_FACTS_R8_UNITS 11.2 says so); the TB module proves the kind loads.
* 10 x unknown `TECH_HZ_*` - round-8 technologies of the draft.
* 1 x `iWorkRateModifier` "not used by any live PromotionInfo" - the tag is read (`CvInfos.cpp` 4773) and applied
  (`CvUnit.cpp` 20831-20834); no live promotion happens to use it.
* WARN x5 "text key not referenced" for the line names - follows from the line file not being read.

Cross-check with batch MD (message from r8-md, 2026-11-14): its five Stellar home-guard units have primary combats
HITECH, DREADNOUGHT, ROBOT, ORBITAL_AIRCRAFT and NUCLEAR_SHIPS - all five are in `HOME_GUARD`, and their technologies
(columns 138-141) are Stellar, past `MinEraType C2C_ERA_NANOTECH`, so all five qualify for the veteran lines. No change needed.

## Open / for the game test

* In-game: a unit trained in a capstone city gets the tradition, a non-qualifying unit does not, the tradition is not
  offered in the promotion pick list; the veteran lines appear for a late unit and not for a WWI tank.
* Schema order: PromotionInfo tags are emitted in the schema's sequence (generator reads it). Live files are not
  always in order (`PROMOTION_BUSHIDO` puts capture tags after `Button`), so the loader seems lenient - not relied on.
* Capstone placement of `FreePromoTypes`: recommended right before `MapCategoryTypes` (schema sequence).

## Sources (every fact in a text)

* ARENA: IOC founded 23 June 1894 by Coubertin, Vikelas first president; Coubertin influenced by English public-school
  ethos - en.wikipedia.org/wiki/International_Olympic_Committee.
* BRUSH: Weir taught drawing at West Point 1834-1876, pupils incl. Whistler, Seth Eastman - en.wikipedia.org/wiki/
  Robert_Walter_Weir; Eastman's 1836 treatise on topographical drawing adopted as the academy's textbook; cadets'
  topographical drawing - nps.gov/articles/000/ulysses-s-grant-s-artwork.htm (NPS).
* STAGE: Comedie-Francaise founded 8 August 1680 by order of Louis XIV merging the Guenegaud troupe (formed 1673 from
  Moliere's troupe and the Marais) and the Hotel de Bourgogne; oldest active theatre company - en.wikipedia.org/wiki/
  Comedie-Francaise.
* TALE: Napoleon's maxim LXXVIII (read again and again the campaigns of Alexander, Hannibal, Caesar, Gustavus Adolphus,
  Turenne, Eugene, Frederick; the only way to become a great general) - The Officer's Manual: Napoleon's Maxims of War,
  Project Gutenberg 50750; napoleonguide.com/maxim_war.htm. Paraphrased, not quoted (translations differ).
* INN: Herodotus, Histories 5.52-53: royal stages and resting-places, 111 stages Sardis-Susa, 13,500 furlongs, 90 days
  at 150 a day - Macaulay translation, en.wikisource.org/wiki/The_History_of_Herodotus_(Macaulay)/Book_V.
* LENS: Galileo showed a telescope of about 8-9x to Venetian lawmakers on 25 August 1609 - en.wikipedia.org/wiki/
  Galileo_Galilei. (The sentence on a lookout's advantage is commentary, not a claim about the event.)
* FLASK: Poudre B, Paul Vieille 1884, first practical smokeless powder, Lebel cartridges from 1886 - en.wikipedia.org/
  wiki/Poudre_B.
* MINE: Messines 7 June 1917, 19 mines fired at 3:10 a.m., laid by Canadian, Australian, New Zealand and British miners,
  tunnels in blue clay 80-120 ft (24-37 m) deep - en.wikipedia.org/wiki/Battle_of_Messines_(1917).
* WHEEL: Red Ball Express 25 August - 16 November 1944, peak 5,958 vehicles, up to 12,500 tons a day - en.wikipedia.org/
  wiki/Red_Ball_Express.
* WING: Central Flying School, Upavon, 12 May 1912; "longest existing flying training school in the world" -
  en.wikipedia.org/wiki/Central_Flying_School.
* SEAL: Tab. Vindol. 154, 18 May, prefect Iulius Verecundus, First Cohort of Tungrians: 752 incl. 6 centurions, 456
  absent (337 at Coria/Corbridge), 296 present, 31 unfit (15 sick, 6 wounded, 10 inflamed eyes) - romaninscriptions
  ofbritain.org/inscriptions/TabVindol154; date c. AD 92-97 (scholarly argument cited in search results), written as
  "probably in the 90s AD".
* SHADOW: Walsingham principal secretary Dec 1573 - death 6 April 1590; Phelippes decipherer, Arthur Gregory opened and
  repaired seals; Babington Plot letters read 1586 - en.wikipedia.org/wiki/Francis_Walsingham.
* WALL: Great Siege of Malta 18 May - 8 September 1565, de Valette; masons hid artillery inside walls behind outer
  masonry; engineers tunnelled through rubble to destroy siege engines; Ottomans lost perhaps a third - en.wikipedia.org/
  wiki/Great_Siege_of_Malta.
* BELL: Metropolitan Police Act 1829 (Royal Assent 19 June 1829), introduced by Robert Peel - en.wikipedia.org/wiki/
  Metropolitan_Police_Act_1829; Nightingale Training School at St Thomas' Hospital 9 July 1860 - en.wikipedia.org/wiki/
  Florence_Nightingale.
* ALTAR: Chaplain Corps traces its origin to 29 July 1775, chaplains' pay $20 a month; clergy served in colonial militia
  before - en.wikipedia.org/wiki/United_States_Army_Chaplain_Corps.
* BEAST: Xenophon, On Horsemanship, about 355 BC, recommends hunting on horseback as training - en.wikipedia.org/wiki/
  On_Horsemanship. (Cynegeticus deliberately not mentioned: authorship disputed.)
* GROVE: Prussian mounted Jaeger detachment raised November 1740, foot Jaeger after 1744; German states recruited
  gamekeepers, huntsmen and foresters - en.wikipedia.org/wiki/Jager_(infantry).
* CLOUD: Royal Charter wrecked off Anglesey in the storm of 25-26 October 1859; FitzRoy in charge of the Met office -
  en.wikipedia.org/wiki/Royal_Charter_Storm; storm-warning cones from 1860, daily forecasts in The Times from 1861 -
  en.wikipedia.org/wiki/Robert_FitzRoy.
* HOME: Great Stink 1858; construction from 1859; 82 miles intercepting sewers, 1,100 miles street sewers; opened 1865,
  completed about ten years later - en.wikipedia.org/wiki/Joseph_Bazalgette.
* MIND: "shell shock" first published in The Lancet 13 February 1915 by Charles Myers; rest near the front - en.wikipedia
  .org/wiki/Shell_shock.
* SWARM 1: Dyson, "Search for Artificial Stellar Sources of Infra-Red Radiation", Science 131 (1960); later "a loose
  collection or swarm of objects traveling on independent orbits" - en.wikipedia.org/wiki/Dyson_sphere.
* VOYAGE 1: Project Daedalus, British Interplanetary Society 1973-1978, Alan Bond, Barnard's Star 5.9 ly, about 0.12 c,
  about 50 years - en.wikipedia.org/wiki/Project_Daedalus.
* GARDEN 1: Biosphere 2 first closed mission 26 Sep 1991 - 26 Sep 1993, four women and four men, Oracle, Arizona -
  en.wikipedia.org/wiki/Biosphere_2.
* CONCORD 1: UNEF approved by Resolution 1001 (ES-I) 7 November 1956, first UN force of its kind, proposed by Pearson
  (later Nobel Peace Prize) - en.wikipedia.org/wiki/United_Nations_Emergency_Force; 1988 Nobel Peace Prize to UN
  peacekeeping forces - en.wikipedia.org/wiki/United_Nations_peacekeeping.
* CHRONICLE 1: Tomb of the Unknown Soldier guarded 24 hours a day since midnight 2 July 1937; 3rd Infantry Regiment
  "The Old Guard" since 6 April 1948 - en.wikipedia.org/wiki/Tomb_of_the_Unknown_Soldier_(Arlington).

Ranks 2 and 3 of each veteran line are short future texts with no factual claims.
