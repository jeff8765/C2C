# Batch BG "Charters" (round 9 "Firmament") - notes

Author's notes, written by hand in `_work\notes_head.md`; `gen_bg.py` appends the generated table and the balance
sums below and writes the whole file as `notes_BG.md`. Never edit `notes_BG.md` itself.

Files: `Modules\Horizons\Horizons_BG_CIV4BuildingInfos.xml`, `XML\GameText\Modules\Horizons\Horizons_BG_CIV4GameText.xml`,
`art_BG.tsv`, `notes_BG.md`, `_work\gen_bg.py` (the one table), `_work\verify_bg.py` (batch rules V1-V14).

## What the batch is

Eight habitat charters (Types fixed by ROUND9_GUIDE 6.6), each opening a line of four buildings: 40 ordinary
buildings, no National Wonders, all for both orbital categories (`MAPCATEGORY_CISLUNAR` + `MAPCATEGORY_SOLAR_SYSTEM`).
Charters are NOT exclusive (DECISIONS_R9 10): no `PrereqNotInCityBuildings` anywhere. Pacing is by one-time population
gates only:

| step | needs in the city | population while being built | era of the technology |
|---|---|---|---|
| charter | `BUILDING_HZ_BERNAL_SPHERE` | more than 30 | Nanotech (cost columns 100-106) |
| step 1 | the charter | more than 40 | Nanotech (104-109) |
| step 2 | the charter + step 1 | more than 90 | Transhuman |
| step 3 | the charter + step 2 | more than 160 | Transhuman (Academy, Granary, Bastion, Foundry) or Stellar (the other four) |
| step 4 | the charter + step 3 | more than 240 | Stellar |

Lines and their output (guide 6.6): Academy research; Shipyard ships (production, military production, space craft
production); Granary food and health; Free Port gold and the one trade route; Retreat culture and happiness; Bastion
defence, experience (and espionage); Foundry production; Forum lower maintenance, espionage defence, stability
(happiness, loyalty, crime).

Per-citizen effects (the round's only ones, guide 6.6): the charter carries one of 20 hundredths of its line's
output (Shipyard 10; Granary none - flat food; Forum 3 percent of population as happiness) and the last step a second
one of 25 (Shipyard 15; Granary 4 percent of population as health; Forum 10 hundredths gold). Everything else obeys
section 5. Percent modifiers: at most one per building, 5 on a charter or last step, 3 elsewhere.

Comparable worth: every line has a charter, flat values that grow along the line, one or two specialist slots per
building and the same flavour weight (10 on the charter and the last step, 8 on the middle steps). While a city is
small (30-90 citizens) the flat values decide; the per-citizen parts only pull ahead late. The Granary line is bound
by the food budget of guide 5 (120 over the line) and is therefore the weakest late; it is paid partly in health,
disease reduction, a Doctor slot and a little gold.

## Engine facts used (read in `HZ\engine\c2c\Sources`, 2026-11-15)

* **The population gate.** `ConstructCondition` is read in `CvBuildingInfo::read` (CvBuildingInfo.cpp 2992,
  `BoolExpr::read`) and evaluated only in `CvCity::canConstructInternal` (CvCity.cpp 2567; the test at 3015-3041),
  skipped when `bTestVisible` or `bExposed` is set (so a gated building is still LISTED in a small city, greyed).
  `BoolExprGreater::evaluate` (BoolExpr.cpp 1084) is a strict `>`; `CvGameObjectCity::getAttribute` with
  `ATTRIBUTE_POPULATION` (CvGameObject.cpp 929) returns `CvCity::getPopulation()`. `CvCity::canContinueProduction`
  (CvCity.cpp 3189) calls `canConstruct(eBuilding, true)` for the order every turn, so the city must stay above the
  line until the building is finished; a finished building is never tested again (one-time gate). Round 3's hulls in
  `staging\OH` (`gen_oh.py`, `pop_gt`) write the same `<ConstructCondition><Greater><AttributeType>ATTRIBUTE_POPULATION`
  form, installed and game-tested (`Assets\Modules\Horizons\Horizons_OH_CIV4BuildingInfos.xml` 210-215).
* The AI sees a building whose construct condition another building would make true
  (`CvCityAI::AI_scoreBuildingsFromListThreshold`, CvCityAI.cpp 4171, `evaluateChange`); population growth itself is
  not modelled there (UNVERIFIED how eagerly the AI queues a gated step once the city crosses the line).
* `PrereqInCityBuildings` needs the prerequisite ACTIVE in the city (CvCity.cpp 2891-2904, `isActiveBuilding`).
* The free-experience tag is spelled `iExperience` in XML (CvBuildingInfo.cpp 2140).
* `iSpaceProductionModifier` speeds only spaceship projects (`CvCity::getProductionModifier(ProjectTypes)`, CvCity.cpp
  3970) - useless for a shipyard here, not used. Space craft are `DOMAIN_LAND` in P2K, so `DomainProductionModifiers`
  is not used either; the Shipyard line uses `iMilitaryProductionModifier` and `UnitCombatProdModifiers` on
  `UNITCOMBAT_SPACE_WORKER` (136 live units: the space workers, settlers and craft), read at CvBuildingInfo.cpp 3184
  with the child names of the live CZ / HA / HC entries.

## Technologies (slot plan) - no slot moves

All 40 buildings sit on BG's slots of `SLOTS_R9.tsv` exactly (16 Nanotech / 12 Transhuman / 12 Stellar); no slot was
moved. How each technology leads to its building, in one sentence each, is the pedia text. Doubtful fits, kept
because the guide allows "fill" slots: Acoustophoresis -> Academy Charter (acoustic levitation as the habitat's
clean-room laboratory), Helium-3 Mining -> Helium-3 Fusion Forge (helium-3 fusion as the forge's heat), Precision Social
Engineering -> Hall of Open Counsel (the forum's answer to steering of opinion).

Steps 3 of the Academy, Granary, Bastion and Foundry lines sit on Transhuman technologies but need more than 160
citizens; round 3 measured about 132 citizens at the end of Transhuman, so in practice they are built early in the
Stellar era. This is what the guide's gates imply; the strategy texts say "more than 160 citizens".

## Review 2026-11-15 (r9-rev-e; full record in `content\r9\review\REVIEW_BG.md`)

The review replaced eleven subjects that repeated a live building on the same technology or a staged round-9
building of the batch whose theme it is (class, cost and effects kept): Hall of Emulated Tutors -> Learning Science
Institute; Low-Spin Bathhouse -> Hub Hermitage; Outbound Bonded Warehouse -> Colonists' Outfitters; Swarm Pilotage
Office -> Swarm Rotation Fair; Great Drydock Ring -> Series Hull Line; Girder Rolling Mill -> Space Frame Node Forge;
Lifted-Metal Refinery -> Makers' Conservatory; Pulse-Hardened Keep -> Coil Interceptor Battery; Flare Bulwark ->
Bastion Staff College; Hall of Standing -> Hall of Attestation; Sortition Chamber -> Charter Review Commission. The
Stellar Lyceum and the Foundry's last step exchanged technologies (Lyceum on Stellar Husbandry, Makers' Conservatory
on Kardashev Ascension, the last technology). The source entries below for the replaced buildings are superseded; the
review's sources: Ebbinghaus 1885 (Wikipedia "Hermann Ebbinghaus"); Klondike year's-supply rule 1897 and Seattle's
larger share of the trade (Wikipedia "Klondike Gold Rush"); Champagne fairs, six a year in four towns, 12th-13th c.
(Wikipedia "Champagne fairs"); Liberty ships 2,710 by 18 yards 1941-1945, Robert E. Peary about 4 days 15.5 hours
(Wikipedia "Liberty ship"); MERO 1943, Mengeringhausen (Wikipedia "Space frame"); Kardashev 1964 and Bauhaus,
Weimar, 1 April 1919, Gropius (Wikipedia "Kardashev scale", "Bauhaus"); Birkeland's coilgun patent 1904 and the
Birkeland-Eyde process (Wikipedia "Coilgun", "Kristian Birkeland"); Kriegsakademie re-founded by Scharnhorst in Berlin
15 October 1810 (Wikipedia "Prussian Staff College"); Jefferson to Madison, Paris, 6 September 1789, "Every
constitution then, & every law, naturally expires at the end of 19 years", Madison's rebuttal of February 1790
(Founders Online; Journal of the American Revolution 2025); Robert Owen's slogan of 1817 (Wikipedia "Eight-hour day");
John Holland, Adaptation in Natural and Artificial Systems, 1975 (Wikipedia "John Henry Holland"); Amsterdam, VOC
1602, "the oldest modern securities market" (Wikipedia "Euronext Amsterdam").

## Sources of the historical claims (by building)

* Academy Charter - acoustic levitation (no dated claim).
* Biomimetics Atelier - Jack E. Steele coined "bionics"; first Bionics Symposium, Dayton, Ohio, September 1960;
  George de Mestral, burrs 1941, hook-and-loop fastener patented 1955. Wikipedia "Bionics", "Velcro", "George de
  Mestral".
* Helix Seminary - G-quadruplexes visualised in human cells: G. Biffi, D. Tannahill, J. McCafferty, S.
  Balasubramanian, "Quantitative visualization of DNA G-quadruplex structures in human cells", Nature Chemistry 5,
  182-186 (2013), University of Cambridge. Wikipedia "G-quadruplex".
* Hall of Emulated Tutors - A. Sandberg and N. Bostrom, Whole Brain Emulation: A Roadmap, Technical Report 2008-3,
  Future of Humanity Institute, Oxford University (2008).
* Stellar Lyceum - N. S. Kardashev, "Transmission of Information by Extraterrestrial Civilizations", Soviet Astronomy
  8, 217 (1964); Wikipedia "Kardashev scale".
* Shipyard Charter - Arsenal of Venice, founded about 1104; Dante, Inferno canto XXI (the boiling pitch of the
  Arsenal). Wikipedia "Venetian Arsenal".
* Maglev Hull Cradles - Hermann Kemper, German Reich patent 643316, applied for 11 August 1934 (published 5 April
  1937): de.wikipedia "Hermann Kemper", footnote, fetched 2026-11-15; Shanghai maglev (commercial service since 2004)
  and the Linimo line in Aichi, Japan (2005). Wikipedia "Shanghai maglev train", "Linimo".
* Evolved Hull Design Bureau - NASA Space Technology 5 (launched 22 March 2006) carried evolved X-band antennas
  designed at NASA Ames Research Center. Wikipedia "Evolved antenna".
* Light Sail Loft - Robert L. Forward, US patent 5,183,225 "Statite: spacecraft that utilizes sight pressure and
  method of use", granted 2 February 1993; JAXA IKAROS, launched 2010. Wikipedia "Statite", "IKAROS".
* Granary Charter - X. Ye, S. Al-Babili, A. Kloti, J. Zhang, P. Lucca, P. Beyer, I. Potrykus, "Engineering the
  provitamin A (beta-carotene) biosynthetic pathway into (carotenoid-free) rice endosperm", Science 287, 303-305
  (14 January 2000). Wikipedia "Golden rice".
* Grown Root Terraces - living root bridges of the Khasi and Jaintia peoples, Meghalaya, Ficus elastica. Wikipedia
  "Living root bridge".
* Phytochemical Orchards - Tu Youyou, artemisinin isolated by her Project 523 team in 1972 after reading Ge Hong's
  handbook; Nobel Prize in Physiology or Medicine 2015 (shared with W. C. Campbell and S. Omura). nobelprize.org
  2015 medicine prize; Wikipedia "Tu Youyou".
* Closed-Loop Granary - Paolo Soleri, Arcology: The City in the Image of Man (MIT Press, 1969); Biosphere 2 first
  closure 26 September 1991 to 26 September 1993, eight crew. Wikipedia "Arcology", "Biosphere 2".
* Free Port Charter - Leggi Livornine of Ferdinando I de' Medici, 1591 and 1593. Wikipedia "Livorno" / "Leggi
  Livornine".
* Vacuum Freight Tube - Paris pneumatic post 1866-1984: Wikipedia "Pneumatic post" ("1866: in Paris (until 1984 ...)"),
  fetched 2026-11-15.
* Outbound Bonded Warehouse - Hamburg Speicherstadt, built from 1883 inside the free port, UNESCO World Heritage
  Site 2015 ("Speicherstadt and Kontorhaus District with Chilehaus"). Wikipedia "Speicherstadt".
* Swarm Pilotage Office - Trinity House, royal charter of Henry VIII, 20 May 1514; pilotage of the Thames. Wikipedia
  "Trinity House".
* Commons Free Exchange - Elinor Ostrom, Governing the Commons (Cambridge University Press, 1990); Nobel Memorial
  Prize in Economic Sciences 2009 (shared with O. Williamson). nobelprize.org.
* Retreat Charter - J. M. Keynes, "Economic Possibilities for our Grandchildren" (1930): "three-hour shifts or a
  fifteen-hour week".
* Low-Spin Bathhouse - Baths of Caracalla, Rome, built about 212-216. Wikipedia "Baths of Caracalla".
* Cylinder Valley Preserve - G. K. O'Neill, "The Colonization of Space", Physics Today 27 (9), 32-40 (September
  1974): cylinders with three land areas alternating with three windows.
* Shifting Pavilions - Cedric Price and Joan Littlewood, Fun Palace, designed from 1961, never built. Wikipedia "Fun
  Palace".
* Bastion Charter - Cheyenne Mountain Complex, Colorado, operational 1966 (NORAD moved in, April 1966). Wikipedia
  "Cheyenne Mountain Complex".
* Pulse-Hardened Keep - Starfish Prime, 9 July 1962, 400 km altitude above Johnston Island, about 1,450 km from
  Hawaii; about 300 streetlights out, burglar alarms; satellites disabled by the artificial radiation belts:
  Wikipedia "Starfish Prime", fetched 2026-11-15. Museum-label wording only.
* Pressure Citadel - Jacques-Yves Cousteau, Conshelf II, Red Sea (Sha'ab Rumi, Sudan), 1963, crew of five for a
  month. Wikipedia "Continental Shelf Station Two".
* Flare Bulwark - Richard Carrington observed the white-light flare of 1 September 1859; the storm of 1-2 September
  1859, telegraph sparking. Wikipedia "Carrington Event".
* Foundry Charter - R. P. Feynman, "There's Plenty of Room at the Bottom", American Physical Society meeting at
  Caltech, 29 December 1959.
* Helium-3 Fusion Forge - L. J. Wittenberg, J. F. Santarius, G. L. Kulcinski, "Lunar Source of 3He for Commercial
  Fusion Power", Fusion Technology 10, 167-178 (1986), University of Wisconsin Fusion Technology Institute; D-He3
  fusion releases most of its energy in charged particles (few neutrons). (The first draft used the Eastlund-Gough
  fusion torch; batch BI staged BUILDING_HZ_FUSION_TORCH_WORKS first, so BG renamed and re-themed its step.)
* Girder Rolling Mill - the Grumman-built aluminium beam builder (ground demonstration model of an orbital machine,
  1 m deep triangular truss from 2024-T3 strip) delivered to NASA Marshall Space Flight Center in October 1978: NASA
  NTRS 19800015025 and the MSFC evaluation NTRS 19820002206 (found 2026-11-15). The company is not named in the text.
* Lifted-Metal Refinery - D. R. Criswell, "Solar system industrialization: implications for interstellar
  migration", in B. R. Finney and E. M. Jones (eds.), Interstellar Migration and the Human Experience (1985); the
  Sun's heavy-element mass fraction (about 1.4 percent of 333,000 Earth masses) exceeds the mass of all planets
  (about 450 Earth masses) - standard solar abundances, e.g. Asplund et al. 2009.
* Hall of Standing - European Parliament resolution of 16 February 2017 with recommendations to the Commission on
  Civil Law Rules on Robotics (2015/2103(INL)), paragraph 59(f), "electronic persons"; not taken up by the
  Commission.
* Geodesic Moot - R. Buckminster Fuller, US patent 2,682,235 (1954); Synergetics: Explorations in the Geometry of
  Thinking, with E. J. Applewhite (Macmillan, 1975); "moot", Old English gemot, an assembly.
* Sortition Chamber - Athenian kleroterion (Aristotle, Constitution of the Athenians 63-64); Irish Citizens' Assembly
  2016-2018, 99 randomly chosen members and a chair; its recommendations led to the referendum of 25 May 2018.
  Wikipedia "Kleroterion", "Citizens' Assembly (Ireland)".
* Forum Charter, Living Larder, Great Drydock Ring, Regolith Casemates, Megacasting Floor, Planetoid Pleasance, Hall
  of Open Counsel - extrapolated, no historical claim beyond common definitions (casemate, pleasance).

Living persons named: Ingo Potrykus, Peter Beyer, Anders Sandberg, Nick Bostrom (authors of published studies, named
for those studies, as round 3's house rules allow for real proposals). No living private persons, no brands.

## Doubts and open points

* Percent modifiers: the validator (R9-E6, `PCT_LOCAL_*`) does not count `iDefense`, `iBombardDefense`,
  `iEspionageDefense` or `iExperience`; the batch keeps them at most 25 percent (defence) and 3 experience (BM's cap,
  R9-BM1, which allows experience in the Bastion line). Forum espionage defence 10 / 15 on steps 1 and 3.
* Maintenance: guide 5 reads "-5 / -10 / -15"; the validator (R9-E7) takes that as ordinary / National / World
  Wonder, so every Forum building has -5 (three of them: charter, Geodesic Moot, Hall of Open Counsel; -15 percent
  over the line). The first draft had -5 / -10 / -15 by era; the lost value went into flat gold.
* Validator warnings kept on purpose: the Foundry Charter's technology (Nano-Architecture, cost column 100) comes
  before the Bernal Sphere's (Planetary Manufacturing, 104), so the charter waits a few columns for the hull - every
  charter needs the hull, and the earliest BG slot is column 100; the Bastion Charter sits on Civilizational Refuges
  (cost column 106, "later than middle Nanotech 99-104"), the one technology whose subject is the bastion itself.
* Defence and espionage have little use for an orbital city today; the Bastion line is the most theme-bound of the
  eight and its practical value rests on espionage per citizen, production and health. A coordinator who wants more
  pull could give it Investigator slots on every step.
* Steps 3 on Transhuman technologies are built only in the Stellar era (see above).

## For a later round

* A "charter" civic or event chain (who petitions for the next charter) - events are out of scope in round 9.
