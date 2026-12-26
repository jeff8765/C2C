# Batch AW - Voices of the wild, Solar System (round 6 "Atlas")

18 event triggers `EVENTTRIGGER_HZ_AV_<NAME>`, one per space natural wonder of batch AS, three choices each
(`EVENT_HZ_AV_<NAME>_1..3`), 90 text keys, 18 art alias rows. Pure XML, no Python. Single source:
`_work/gen_aw.py` (one table); checker `_work/verify_aw.py`.

## Pattern (ROUND6_GUIDE "Events"; ENGINE_FACTS_R6 C9, C10)

* Trigger: `iNumPlotsRequired 1`, `bOwnPlot 1`, `FeaturesRequired` = that one `FEATURE_PLATY_HZ_NW_<NAME>`, no
  `bPickCity`, no `bShowPlot` (the default shows the wonder plot), not recurring, no `ObsoleteTechs`, one late
  `AndPreReqs` tech, `iWeight 40`, `iPercentGamesActive 100`, `EventArt Art/Event_Images/Horizons/hz_av_<name>.dds`.
  With a picked plot and no `bPickCity`, `CvPlayer::initTriggeredData` records `findCity(plot, owner, any area)` =
  the owner's nearest city (read in `CvPlayer.cpp` 21095-21110); `%s2_city` in the texts names it.
* Every choice has `bPickCity 1` so its city effects land on that nearest city (`canDoEvent` 21528, `applyEvent`
  22032); `PlotExtraYields` land on the wonder plot (21896-21901). The validator's "choice has bPickCity but the
  trigger does not pick a city" rule accepts a plot trigger (it treats `iNumPlotsRequired` as picking a city).
* Weight 40: round 4 used 25-30 for long windows and 40 for rare gates (QA notes, item 9); owning one specific wonder
  plot is the rarest gate there is, and the window (from the tech until the end of the game) is long.
* Not used, on purpose: `iTechPercent` (no overflow guard needed, no `ObsoleteTechs`), `iFeatureChange` /
  `FeatureType` (would delete the wonder), improvements, bonuses, buildings, `iFood`, `BuildingExtraHappies` /
  `Healths`, population changes, player-wide modifiers, golden ages, follow-ups.

## Choices: three kinds, one free

Every story offers
1. **keep** - leave the place as it is (always the free choice: no gold, no culture, no cost of any kind):
   +5 happiness in the city, in five stories also +1 commerce on the wonder plot (visitors); Caloris gives 15 turns
   of festival and +1 commerce on the plot instead.
2. **study** - 2 free Great Scientists (`SPECIALIST_GREAT_SCIENTIST`, 6 research + 1 production each, before
   modifiers), in ten stories for 20,000-30,000 gold (speed-scaled).
3. **use** - one of: 2 Great Engineers (Maxwell, Olympus with a gold cost, Caloris and Loki with -3 health), 1 Great
   Engineer + 1 production on the plot (Shackleton), a Great Artist (+ festival, culture or plot commerce), +5 health
   (Valles, Tiger Stripes, Triton), a culture burst + festival (Shangri-La, Halley), or gold (Tycho and Valhalla with
   anger 4, Great Dark Spot).

Sizing follows the round-3 orbital events (OE: permanent happy / health 4-6 in cities of 40+, festival 10-30 turns,
culture 3,000-60,000, gold in tens of thousands) and the lead's note that at the player's scale (1.3 billion gold,
3.25M research a turn) gold is small change: the permanent effects (great specialists, happiness, health) are the
rewards that matter; gold appears only as a cost or as the "cash in" option. No choice harms the wonder: drills,
probes, walkways, towers on rims and slopes; nothing quarries or removes it.

## The stories

| wonder | tech (x) | story | sources |
|---|---|---|---|
| Tycho Crater | Lunar Trade (109) | rays visible to the eye; Riccioli named it 1651; Surveyor 7, 10 Jan 1968; LRO boulder on the peak 2011; age ~100 Myr from Apollo 17 samples (inferred) | NASA NSSDC (Surveyor 7); NASA/GSFC/ASU LRO release June 2011; Apollo 17 light-mantle dating |
| Shackleton Crater | Lunar Colonization (101) | Ernest Shackleton; 21 km wide, 4+ km deep; sunlit rim, dark floor; Kaguya 2008 saw no ice sheet; LRO laser 2012 bright floor: thin frost or less weathering (both open) | Haruyama et al., Science 2008; Zuber et al., Nature 2012 (the paper itself offers both readings) |
| Caloris Basin | Thermal Negation (118) | Latin "heat", near a hot pole; Mariner 10 half (1974), MESSENGER whole (2008), ~1,550 km; antipodal hilly land thought shaken by the impact (inferred) | NASA MESSENGER pages |
| Maxwell Montes | Planetary Extraction (103) | found by Arecibo radar in the 1960s (1967), named for J. C. Maxwell; one of three non-female names on Venus; ~11 km; summit ~380 C; radar-bright, "perhaps" a metal frost | Wikipedia / Britannica "Maxwell Montes"; IAU naming rule |
| Olympus Mons | Mass Driver (101) | Schiaparelli's Nix Olympica; Mariner 9, Nov 1971, summits above the dust storm; ~22 km, ~600 km wide, cliffs to 8 km, gentle slopes | NASA Mariner 9; MOLA heights |
| Valles Marineris | Planetary Colonization (102) | Mariner 9 1971-72, named after it; ~4,000 km, up to 7 km deep; rift beside Tharsis (inferred "most scientists think"); layered walls | NASA Mars pages |
| Great Red Spot | Deep Space Colonies (111) | Cassini 1665-1713; continuous since 1831; 2024 study: probably a younger storm (argued); ~6-day turn; ~3 Earths long in the 1870s, now ~1; Juno 2017, roots hundreds of km deep | Sanchez-Lavega et al., GRL 2024 (news coverage: Space.com, Sky at Night); Bolton et al., Science 2021 |
| Loki Patera | Shielding (115) | Linda Morabito, 8 Mar 1979, Voyager 1 navigation frame (the Pele plume), days after Peale, Cassen and Reynolds predicted tidal heating; Voyager plume at Loki; ~200 km basin "thought to hold" lava; Juno 2024 glassy crust | Morabito, arXiv 1211.2554; NASA Juno release April 2024; Planetary Science Journal Jan 2025 |
| Conamara Chaos | Abyss Colonization (115) | Galileo 1996-97; after Connemara; rafts read as broken crust over warm ice or water (inferred); magnetic signs of a salty ocean; Europa Clipper launched 2024; "Whether anything lives in that ocean, no one knows" | NASA Galileo; Kivelson et al., Science 2000; NASA Europa Clipper (launch 14 Oct 2024) |
| Valhalla Basin | Planetary Defenses (119) | Voyager 1, March 1979; ~600 km bright centre, rings to ~1,900 km; largest known multi-ring structure; Norse hall of the slain; NASA HOPE study 2003 chose Callisto (outside the worst radiation) | NASA NTRS 20030063128 (Troutman et al., STAIF 2003) |
| Saturn's Hexagon | Synergetics (113) | in Voyager 1980-81 pictures, recognized later (Godfrey 1988); Cassini 2006-2017, infrared then sunlight; blue toward gold; jet stream; lab polygons; "why six" still argued | NASA/JPL Cassini; Wikipedia "Saturn's hexagon" |
| Shangri-La Dune Sea | Levitation (108) | Hubble 1990s dark region; Huygens Jan 2005; Cassini radar dunes ~100 m high, grains "probably" organic; Dragonfly to land in the Shangri-La dunes in the 2030s | Smith et al., Icarus 1996; ESA Huygens; NASA/APL and Cornell 2022 on the Dragonfly site |
| Tiger Stripes | Subterranean Exploration (119) | Cassini 2005 warm south pole, four fractures, jets feed the E ring; 28 Oct 2015 dive at 49 km; salts, silica, hydrogen "suggest" ocean on warm rock; wobble points to a global ocean; "no one knows" about life | NASA Cassini (E21); Hsu et al., Nature 2015; Waite et al., Science 2017; Thomas et al., Icarus 2016 |
| Wunda Crater | Deep Space Colonies (111) | Umbriel darkest large Uranian moon; Voyager 2, Jan 1986, sunlit half only; 131 km crater, bright ring; dark spirit of Aboriginal Australian tradition; ring "perhaps" CO2 frost or upwelling | NASA NSSDC; IAU gazetteer; Sori et al. 2017; Denton et al. 2026 (Planetary Radio) |
| Great Dark Spot | Weather Control (119) | Galle at Berlin 1846 on Le Verrier's prediction; Voyager 2 Aug 1989, Earth-sized oval, white clouds "probably" methane ice, fastest winds; Hubble 1994: gone; later spots incl. 2018 | NASA Hubble "lifecycle of giant storms on Neptune" |
| Geysers of Triton | Artificial Photosynthesis (111) | Lassell Oct 1846, 17 days after Neptune; retrograde orbit "suggests" capture; Voyager 2 25 Aug 1989; plumes ~8 km bent into long trails; sunlight-through-ice idea leading, internal heat not ruled out | Soderblom et al., Science 1990; Hofgartner et al. 2022 (arXiv 2112.04627) |
| Halley's Comet | Fusion Spacecraft (126) | Chinese record 240 BC; Bayeux Tapestry 1066; Halley's prediction; Palitzsch, Christmas 1758; Giotto 14 Mar 1986 at 596 km, ~15 km peanut nucleus, blacker than coal; aphelion beyond Neptune | ESA Giotto pages; NASA NSSDC |
| Arrokoth | Cosmic Perspective (128) | Hubble search 2014 by the New Horizons team; flyby 1 Jan 2019; two reddish lobes ~36 km; gentle merger (inferred "scientists think"); Powhatan word for sky, with the consent of Powhatan elders | NASA/JHUAPL New Horizons; Stern et al., Science 2019; NASA naming release Nov 2019 |

Tech choice: the owner can only hold a space wonder's plot through a colony (Lunar Colonization x101 for the Moon,
Planetary Colonization x102 for Mars and Venus highlands, Deep Space Colonies x111 for everything else - P2K settler
Python), so the tech mostly places the story in its age and fits the subject (a mass driver on Olympus Mons, shielding
for Io's radiation, abyss colonization for Europa's ocean, thermal negation for the "heat" basin, Buckminster Fuller's
Synergetics for the hexagon, levitation for flying in Titan's thick air, sunlight-driven geysers for Triton, fusion
craft to catch a comet, a cosmic perspective at the farthest world). All 16 techs are enabled; the checker confirms.

Observed versus inferred: everything a spacecraft or telescope recorded is stated plainly with its date; every
interpretation carries a marker ("thought to", "suggest", "perhaps", "probably", "many / most scientists think",
"argued", "still argued", "has not been ruled out"). Europa and Enceladus say outright that nobody knows whether
anything lives there. Left out because sources disagreed or could not be confirmed: Arrokoth's lobe names and flyby
distance, Neptune's exact wind speed, the hexagon's exact side length, Dragonfly's launch year.

## Doubts - please look at these

* **Who will ever see these.** The AI never founds space cities (the P2K settlers are outcome missions the AI does not
  use - memory `c2c-outcome-mission-python.md`), so in practice only human players own these plots. In games started
  before round 6 the wonders exist only if batch AY's Great Survey places them.
* **The nearest city** may be a city on another body or an orbital habitat when the colony nearest the wonder is not
  the closest by plot distance; the text then names that city. Harmless, but the story says "the people of X live
  beside it".
* **Olympus Mons on Mass Driver (x101)** is a tech earlier than any Mars colony (x102); the plot condition is the real
  gate, so the story fires as soon as the plot is owned.
* **Two Great Scientists** in every "study" choice is uniform; deliberate (clear, permanent, scales with the city's
  research modifiers), but a reviewer may prefer variety.
* **iHappy / iHealth +5** are permanent city modifiers (replayed on recalculation, non-recurring trigger, so earned
  once).
* The validator reports 18 "unknown identifier FEATURE_PLATY_HZ_NW_*" errors because it does not load staged
  FeatureInfos; all 18 Types are staged in `staging\AS\Modules\Horizons\Horizons_AS_CIV4FeatureInfos.xml`
  (verify_aw lists them as PENDING).

## Validation

```
python HZ\staging\AW\_work\gen_aw.py          stories 18, events 54, text keys 90; body words 99-116; self-check OK
python HZ\staging\AW\_work\verify_aw.py       verify_aw: all checks passed (18 PENDING notes: features staged in AS)
python HZ\tools\hz_validate.py HZ\staging\AW  ERRORS: 0   WARNINGS: 0  (AY's wrapper hzAtlasStoryTurn is staged in
                                              staging\AY\_work\apply_core_patch_ay.py; AS features and AB landmarks
                                              resolve)
```

## Current trigger shape (lead's decision, 2026-11-13) - supersedes "Pattern" above

The stories hang on the wonder's own landmark building (batch AB) instead of scanning the map:

```
<iWeight>-1</iWeight>  <BuildingsRequired><Building>BUILDING_HZ_WONDER_OF_NATURE_<NAME></Building></BuildingsRequired>
<iNumBuildings>1</iNumBuildings>  <iNumPlotsRequired>1</iNumPlotsRequired>
<FeaturesRequired><FeatureType>FEATURE_PLATY_HZ_NW_<NAME></FeatureType></FeaturesRequired>  (no bOwnPlot)
<Events>..3..</Events>  <AndPreReqs>story tech</AndPreReqs>  <bPickCity>1</bPickCity>  <PythonCanDo>hzAtlasStoryTurn</PythonCanDo>
```

Read in the DLL (`HZ\engine\c2c\Sources`, line numbers of this build):
* `CvPlayer::doEvents` 22644-22648: weight -1 -> `trigger()` every turn, but only after `getEventTriggerWeight` ->
  `CvPlayer::isEventTriggerPossible` 23030-23157 has passed (not fired yet, `AndPreReqs` known: 23066-23098). A player
  without the story tech stops there.
* `CvPlayer::initTriggeredData` 20955-20973: with `bPickCity` the city is drawn first by `pickTriggerCity`
  (22971-22999: a loop over the player's cities, `CvCity::getTriggerValue` 18494 -> `CvCity::isEventTriggerPossible`
  18322; the `BuildingsRequired` test at 18340-18355 needs the building ACTIVE in that city). No such city -> return
  NULL at once: a civilization without the landmark (every AI for the space wonders) pays one cheap pass over its
  cities, never a map scan. The player-wide building count branch (20976-20992) is the `else` of `bPickCity` and is
  not used.
* Then only that city's plots are searched: `pCity->plots(NUM_CITY_PLOTS, true)` (20966-20973; NUM_CITY_PLOTS = 37,
  `CvDefines.h` 111, the city plot excluded) with `CvPlot::canTrigger` (feature test 12019-12035; no owner test since
  `bOwnPlot` is off). The landmark's `PrereqOrFeature` was satisfied by a plot of the city's current radius (at most
  those 37), so the wonder is there. No plot -> NULL (21110-21116).
* The picked city stays the event's city (`findCity` at 21104-21109 only runs `if (!pCity)`); the popup text gets
  `pCity->getNameKey()` as `%s2` (21372-21384); city effects of the choices use `m_iCityId` (`canDoEvent` 21528-21535,
  `applyEvent` 22032-22035); `PlotExtraYields` land on the picked wonder plot (21895-21901).
* `PythonCanDo` (the pacer) is called after all of this (21337-21357) and deletes the data on False (no leak).

Consequences: the story needs BOTH its own tech and the built landmark. Edge: if the wonder plot has since passed to
another civilization's culture, the story still fires for the landmark's city (no owner test) and the +1 plot yield
lands on the other civilization's plot - rare and harmless.

Story techs raised so that none is pointlessly earlier than its landmark's tech (verify_aw enforces x(story) >=
x(landmark)): Maxwell Montes Planetary Extraction -> Levitation; Olympus Mons Mass Driver -> Planetary Colonization
(this also removes the "tech before any Mars colony" doubt); Valles Marineris Planetary Colonization -> Planetary
Extraction; Conamara Chaos Abyss Colonization -> Subterranean Exploration; Saturn's Hexagon Synergetics -> Weather
Control; Shangri-La Levitation -> Abyss Colonization; Geysers of Triton Artificial Photosynthesis -> Kuiper Belt
Exploration (fits: Triton is probably a captured Kuiper belt body). Kept later than the landmark on purpose: Tycho
(Lunar Trade), Valhalla (Planetary Defenses), Tiger Stripes (Subterranean Exploration), Great Dark Spot (Weather
Control), Halley (Fusion Spacecraft).

When each story can first appear (and then only once the landmark stands, on its 12-turn slot):

| wonder | story tech | landmark tech | first possible |
|---|---|---|---|
| Shackleton Crater | Lunar Colonization x101 | Lunar Colonization x101 | x101 |
| Olympus Mons | Planetary Colonization x102 | Planetary Colonization x102 | x102 |
| Valles Marineris | Planetary Extraction x103 | Planetary Extraction x103 | x103 |
| Maxwell Montes | Levitation x108 | Levitation x108 | x108 |
| Tycho Crater | Lunar Trade x109 | Lunar Tourism x103 | x109 |
| Great Red Spot | Deep Space Colonies x111 | Deep Space Colonies x111 | x111 |
| Wunda Crater | Deep Space Colonies x111 | Deep Space Colonies x111 | x111 |
| Geysers of Triton | Kuiper Belt Exploration x112 | Kuiper Belt Exploration x112 | x112 |
| Loki Patera | Shielding x115 | Shielding x115 | x115 |
| Shangri-La Dune Sea | Abyss Colonization x115 | Abyss Colonization x115 | x115 |
| Caloris Basin | Thermal Negation x118 | Thermal Negation x118 | x118 |
| Conamara Chaos | Subterranean Exploration x119 | Subterranean Exploration x119 | x119 |
| Valhalla Basin | Planetary Defenses x119 | Deep Space Colonies x111 | x119 |
| Saturn's Hexagon | Weather Control x119 | Weather Control x119 | x119 |
| Tiger Stripes | Subterranean Exploration x119 | Smart Dust x113 | x119 |
| Great Dark Spot | Weather Control x119 | Photonic Satellites x117 | x119 |
| Halley's Comet | Fusion Spacecraft x126 | Astrogation Constellation x114 | x126 |
| Arrokoth | Cosmic Perspective x128 | Cosmic Perspective x128 | x128 |

Popup wording: every text speaks of the people of the picked city living beside the wonder, which is exactly the
city with the landmark; nothing assumed mere plot ownership, so no text changed. Every story keeps its free "keep"
choice. The "nearest city" doubt below no longer applies.

## Review A changes (R6_review_A.md, section "AW - space stories")

* **AV-1 pacing**: every trigger is now `<iWeight>-1</iWeight>` + `<PythonCanDo>hzAtlasStoryTurn</PythonCanDo>`
  (batch AY's stateless pacer in HzAtlas: the story may fire only when `gameTurn % 12 == rank % 12`, rank = the
  trigger's position among all `EVENTTRIGGER_HZ_AV_*` in XML file order). The weight-40 text in "Pattern" above is
  superseded. Confirmed final by author-AY (2026-11-13): stateless, multiplayer-safe, AV's 28 triggers rank first and
  AW's 18 follow, so the STORY ORDER of gen_aw.py IS the pacing - reordering the table moves stories to other turn
  slots (harmless, but it changes behaviour). On any error the hook returns True and logs once. The `-1` rules hold: the trigger is not recurring, and every story keeps its free "keep" choice
  (permanent happiness and/or plot commerce or festival turns: no gold, culture, tech or population condition), so the
  popup can always open and the trigger is marked fired. verify_aw now requires weight -1 and exactly this hook. Until
  AY's wrapper is in `CvRandomEventInterface.py` (or staged as a core-patch script) the validator reports 18
  "Python function hzAtlasStoryTurn ... is neither in the live CvRandomEventInterface.py nor added by a staged
  core-patch script" errors - expected.
  Cost note (read in the DLL): `PythonCanDo` runs at the END of `CvPlayer::initTriggeredData`, after the whole-map
  plot scan, so the pacer does not save that scan: each turn, for every player that knows the story's tech and has
  not fired it, the engine walks every plot calling `CvPlot::canTrigger`, whose first test is the cheap owner check
  (`CvPlot.cpp` 12001). 18 (+28 AV) such scans per eligible player per turn.
* **AW-1**: TYCHO_3 and VALHALLA_3 lost their `iHurryAnger 4`; gold halved (25,000 + up to 12,500; 30,000 + up to
  15,000). No choice of the batch carries anger or disorder now (verify_aw enforces it).
* **AW-2**: Shackleton reads "about 21 kilometres wide and several kilometres deep". 21 km is the figure of the LRO
  literature (Zuber et al. 2012) and the usual references (21.0 km, depth 4.2 km); 20 km and 19 km appear only in
  rounded or older sources. Told author-AS (20 km) and author-AB.
* **AW-3**: British spelling throughout (kilometres, metres, centre, sterilised, recognised, vapour); verify_aw flags
  American forms.
* **Great people**: no choice grants a unit (no `FreeUnit` anywhere in the batch). The "study" and "use" choices give
  free great SPECIALISTS through `FreeSpecialistCounts` (`SPECIALIST_GREAT_SCIENTIST`, `_ENGINEER`, `_ARTIST`), settled
  in the city at once, so nothing can be stranded in a space city.

## Fact-check corrections applied (facts-space review, R6_facts_space.md section 2)

* Loki: found by Morabito on 9 March 1979 in a picture taken the day before; "a week after" the tidal-heating
  prediction (published 2 March).
* Shackleton: Kaguya photographed the floor in late 2007 (published 2008).
* Conamara: the Galileo pictures are from 1997.
* Tycho: the dated Apollo 17 rocks come from a landslide thought to have been set off by Tycho debris.
* Neptune found by Galle and d'Arrest; "the latest large one found in 2018"; the Bayeux Tapestry "shows its visit of
  1066" (it was made in the 1070s).
