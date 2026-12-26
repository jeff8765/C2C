# Batch UM (round 11 "Grandeur") - famous regiments and mercenary companies of real history

Author r11-um, 2026-11-28. Plan: the 32 `UM` rows of `content\r11\units\UNITS_PLAN_R11.tsv`, `UNITS_BRIEF_NOTES_R11.md`
2 (UM), `DECISIONS_R11.md` 7. Generator `_work\gen_um.py` (ONE table), checker `_work\verify_um.py`, clone diff
`_work\diff_um.py` -> `_work\diff_out.txt`, fact check `_work\factcheck_UM.md`. Helper scripts: `_work\common.py`
(loaders), `clones.py` (clone summary), `promos.py` (promotion-line eligibility), `show.py` (live XML).

Files: `Modules\Horizons\Horizons_UM_CIV4UnitInfos.xml` (32 units), `Horizons_UM_CIV4ArtDefines_Unit.xml` (32 defines),
`XML\GameText\Modules\Horizons\Horizons_UM_CIV4GameText.xml` (96 texts), `art_UM.tsv` (32 button requests). No merge
file: UM has no upgrade edges.

## The list (all 32 planned slots kept; none dropped or replaced)

| Type | name | era | tech (live col) | clone | art donor | strength | cost | free promotion |
|---|---|---|---|---|---|---|---|---|
| `UNIT_HZ_SHERDEN_GUARD` | Sherden Guard | Ancient | TECH_BRONZE_WORKING (30) | UNIT_HZ_SICKLE_SWORDSMAN | UNIT_HZ_SICKLE_SWORDSMAN | iCombat 9 | 300 | Shock I |
| `UNIT_HZ_TEN_THOUSAND` | The Ten Thousand | Classical | TECH_MILITARY_TRAINING (35) | UNIT_PIKEMAN | UNIT_GREEK_PHALANX | iCombat 10 | 330 | Formation I |
| `UNIT_HZ_COMPANION_CAVALRY` | Companion Cavalry | Classical | TECH_HORSE_BREEDING (36) | UNIT_LIGHT_CAVALRY | UNIT_LIGHT_CAVALRY | iCombat 13 | 400 | Charge I |
| `UNIT_HZ_TENTH_LEGION` | Tenth Legion | Classical | TECH_HZ_PROVINCIAL_ADMINISTRATION (41) | UNIT_LIGHT_SWORDSMAN | UNIT_ROME_PRAETORIAN | iCombat 12 | 410 | Combat I |
| `UNIT_HZ_VARANGIAN_GUARD` | Varangian Guard | Medieval | TECH_VASSALAGE (46) | UNIT_HEAVY_AXEMAN | UNIT_VIKING_BESERKER | iCombat 15 | 450 | Shock I |
| `UNIT_HZ_CATALAN_COMPANY` | Catalan Company | Medieval | TECH_USURY (49) | UNIT_HEAVY_SWORDSMAN | UNIT_SKIRMISHER | iCombat 16 | 530 | Guerilla I |
| `UNIT_HZ_WHITE_COMPANY` | White Company | Medieval | TECH_ARMOR_CRAFTING (51) | UNIT_LONGBOWMAN | UNIT_LONGBOWMAN | iCombat 12 | 540 | Arrow Barrage I |
| `UNIT_HZ_KNIGHTS_TEMPLAR` | Knights Templar | Medieval | TECH_CHIVALRY (53) | UNIT_KNIGHT | UNIT_KNIGHT | iCombat 18 | 660 | Charge I |
| `UNIT_HZ_STRELTSY` | Streltsy | Renaissance | TECH_GUNPOWDER (57) | UNIT_ARQUEBUSIER | UNIT_ARQUEBUSIER | iCombat 19 | 620 | City Garrison I |
| `UNIT_HZ_BLACK_BANDS` | Black Bands | Renaissance | TECH_MATCHLOCK (58) | UNIT_ARQUEBUSIER | UNIT_ARQUEBUSIER | iCombat 19 | 640 | Drill I |
| `UNIT_HZ_IRONSIDES` | Ironsides | Renaissance | TECH_LEADERSHIP (58) | UNIT_CUIRASSIER | UNIT_CUIRASSIER | iCombat 20 | 760 | Drill I |
| `UNIT_HZ_BOW_STREET_RUNNERS` | Bow Street Runners | Renaissance | TECH_JURISPRUDENCE (59) | UNIT_CITY_GUARD | UNIT_CITY_GUARD | iCombat 20 | 790 | Policing I |
| `UNIT_HZ_ROGERS_RANGERS` | Rogers' Rangers | Renaissance | TECH_COLONIALISM (59) | UNIT_SHARPSHOOTER | UNIT_SHARPSHOOTER | iCombat 21 | 1010 | Woodsman I |
| `UNIT_HZ_WILD_GEESE` | Wild Geese | Renaissance | TECH_FLINTLOCK (61) | UNIT_MUSKETMAN | UNIT_FRENCH_MUSKETEER | iCombat 25 | 680 | Combat I |
| `UNIT_HZ_HAKKAPELIITTA` | Hakkapeliitta | Renaissance | TECH_CAVALRY_TACTICS (62) | UNIT_DRAGOON | UNIT_DRAGOON | iCombat 24 | 850 | Flanking I |
| `UNIT_HZ_MYSORE_ROCKET_CORPS` | Mysore Rocket Corps | Renaissance | TECH_EXPLOSIVES (64) | UNIT_MOTAR | UNIT_ANCIENT_ROCKETEER | iCombat 30 | 990 | Barrage I |
| `UNIT_HZ_THE_THOUSAND` | Expedition of the Thousand | Renaissance | TECH_LIBERALISM (65) | UNIT_RIFLEMAN | UNIT_HZ_BRITISH_LEGION | iCombat 32 | 770 | City Raider I |
| `UNIT_HZ_ZOUAVES` | Zouaves | Renaissance | TECH_RIFLING (66) | UNIT_RIFLEMAN | UNIT_RIFLEMAN | iCombat 33 | 800 | Heat I |
| `UNIT_HZ_SCOTS_GREYS` | Scots Greys | Renaissance | TECH_NATIONALISM (67) | UNIT_DRAGOON | UNIT_DRAGOON | iCombat 25 | 990 | Charge I |
| `UNIT_HZ_OLD_GUARD` | Old Guard | Renaissance | TECH_MILITARY_TRADITION (68) | UNIT_RIFLEMAN | UNIT_FRENCH_MUSKETEER | iCombat 34 | 870 | Formation I |
| `UNIT_HZ_BERDANS_SHARPSHOOTERS` | Berdan's Sharpshooters | Industrial | TECH_MILITARY_SCIENCE (71) | UNIT_SNIPER | UNIT_SNIPER | iCombat 30 | 1450 | Cover I |
| `UNIT_HZ_BUFFALO_SOLDIERS` | Buffalo Soldiers | Industrial | TECH_EMANCIPATION (72) | UNIT_CAVALRY | UNIT_CAVALRY | iCombat 35 | 1190 | Rugged Combat I |
| `UNIT_HZ_ROUGH_RIDERS` | Rough Riders | Industrial | TECH_IMPERIALISM (77) | UNIT_HZ_MOUNTED_RIFLES | UNIT_HZ_MOUNTED_RIFLES | iCombat 39 | 1400 | Flanking I |
| `UNIT_HZ_HARLEM_HELLFIGHTERS` | Harlem Hellfighters | Atomic | TECH_TRENCH_WARFARE (86) | UNIT_TRENCH_INFANTRY | UNIT_TRENCH_INFANTRY | iCombat 39 | 1430 | Cover I |
| `UNIT_HZ_LAFAYETTE_ESCADRILLE` | Lafayette Escadrille | Atomic | TECH_FLIGHT (86) | UNIT_EARLY_FIGHTER | UNIT_EARLY_FIGHTER | iAirCombat 26 | 1700 | Interception I |
| `UNIT_HZ_INTERNATIONAL_BRIGADES` | International Brigades | Atomic | TECH_AUTOMATIC_WEAPONS (87) | UNIT_INFANTRY | UNIT_INFANTRY | iCombat 44 | 1980 | City Garrison I |
| `UNIT_HZ_CHINDITS` | Chindits | Atomic | TECH_GUERRILLA_WARFARE (88) | UNIT_GUERRILLA | UNIT_GUERRILLA | iCombat 75 | 2500 | Woodsman I |
| `UNIT_HZ_NIGHT_WITCHES` | Night Witches | Atomic | TECH_AVIATION (88) | UNIT_FIGHTER_BOMBER | UNIT_EARLY_FIGHTER | iAirCombat 45 | 2260 | Accuracy I |
| `UNIT_HZ_FLYING_TIGERS` | Flying Tigers | Atomic | TECH_AVIATION (88) | UNIT_P51_MUSTANG | UNIT_P51_MUSTANG | iAirCombat 34 | 1860 | Interception I |
| `UNIT_HZ_DESERT_RATS` | Desert Rats | Atomic | TECH_MECHANIZED_WARFARE (89) | UNIT_TANK | UNIT_TANK | iCombat 65 | 2400 | Heat I |
| `UNIT_HZ_NO_303_SQUADRON` | No. 303 Squadron | Atomic | TECH_RADAR (92) | UNIT_P51_MUSTANG | UNIT_P51_MUSTANG | iAirCombat 36 | 2130 | Interception I |
| `UNIT_HZ_TUSKEGEE_AIRMEN` | Tuskegee Airmen | Atomic | TECH_ADVANCED_AVIATION (93) | UNIT_FIGHTER | UNIT_P51_MUSTANG | iAirCombat 37 | 2220 | Combat I |

Counts by era: Ancient 1, Classical 3, Medieval 4, Renaissance 12, Industrial 3, Atomic 9. All Earth
(`MAPCATEGORY_EARTH`), all on live technologies of column 30 or later (cut-off 24); no draft technology involved.

## Decisions

1. **Convention (DECISIONS 7.3, brief notes 2 UM):** `iMaxGlobalInstances 1` directly after `Type` (as `UNIT_ITZCOATL`;
   counts units EVER made - `CvGame::isUnitMaxedOut`, ENGINE_FACTS_R8_UNITS 3.2 trap 3); no `UnitUpgrades`, no
   `ObsoleteTech` (heroes have neither; brief rule 4: none for a line end); no culture gate - any civ with the tech may
   raise the one copy; Help says "One in the world ... if it is lost it never returns. It never upgrades." Combat
   class, sub-combats, UnitAIs, gates (bonuses, buildings, TrainCondition), formation type: the clone's, unchanged.
   `LeaderPromotion` / `GreatPeoples` of the person heroes were NOT copied (these are formations, not persons).
2. **"Regiments that still serve today stay out" - the test I applied:** the formation as history knew it no longer
   exists, even where a later unit carries its lineage, number or nickname (the planner's own examples: Scots Greys
   amalgamated 1971, Desert Rats division gone 1958 while the 7th Light Mechanised Brigade keeps the jerboa). Checked
   case by case (Wikipedia current-status sections): 369th Infantry Regiment - lineage perpetuated by the 42nd
   Infantry Division Sustainment Brigade, the regiment itself redesignated 1940; 332nd Fighter Group - inactivated 1949,
   the number lives on in the 332d Expeditionary Operations Group / Air Expeditionary Wing; 9th / 10th Cavalry - the
   segregated Buffalo Soldier units ended 1951, squadrons of both regimental lineages are active in today's army;
   Lafayette Escadrille - dissolved 18 February 1918, its tradition kept by the French Escadron de chasse 2/4 La Fayette;
   AVG - disbanded 4 July 1942 (23rd Fighter Group successor); No. 303 - disbanded December 1946; 588th / 46th Guards -
   disbanded October 1945; Zouaves - 1962 (traditions at the Givet commando school until 2006). **If the coordinator
   reads the ruling as "no active lineage at all", Harlem Hellfighters, Tuskegee Airmen, Buffalo Soldiers and the
   Lafayette Escadrille fall; candidates I checked as free in the registry (names_r11 `--mine`): Charge of the Light
   Brigade (1854), Czechoslovak Legion (1914-1920), Cactus Air Force (Guadalcanal 1942).**
3. **Price rule** (guide 4.2 + brief "cost about 2 x the clone"): `cost = round10(2 x clone iCost x rule_REG(cost_col of
   the unit's tech) / rule_REG(cost_col of the clone's tech))` - twice what the clone would cost at the unit's own
   column on the house curve (`content\r8\cost_levels_r8.tsv`; cost_col from `content\r7\cost_columns.tsv`, pack techs
   from `content\r8\TECH_PLAN_R8.tsv`, round-11 techs from `TECH_PLAN_R11.tsv` once a UM tech is there - none is).
   Several plan c-values were lower (late units) or higher (early units) than this; the rule replaces them.
4. **Strength** = the plan's `strength_note` exactly (iCombat; iAirCombat for the five aircraft); `iPower` scaled by the
   same factor. All 1.2-1.4 x the clone except Tenth Legion (12 against Light Swordsman 7 = 1.71; the clone is one step
   older - the line unit at the legion's column, Swordsman, has 10, so 1.2 x; verifier WARN kept as a record).
5. **One thematic free promotion** of a live line, rank 1, added to the clone's list (clones that already have
   promotions keep them: Light Cavalry, Knight, Cuirassier, Sharpshooter, Dragoon, Cavalry, Mounted Rifles, Trench
   Infantry, Guerrilla, Tank). Eligibility checked by `promos.py` (unit's Combat / SubCombatTypes against the line's
   `UnitCombatPrereqTypes`, minus `NotOnUnitCombatTypes`) - a model of `canAcquirePromotion`, not the engine itself.
   Lines that did NOT qualify and were avoided: Drill for melee, Morale for all gun units, Accuracy for longbows and
   snipers, Air-to-Air for every aircraft. Urban Tactics (gated on TECH_SATELLITES) avoided for the 1936 brigades.
6. **Art:** the plan's `art_donor` model; its mesh groups copied with group 0's early define replaced by our own
   `ART_DEF_UNIT_HZ_<KEY>` (a verbatim copy of the donor's group-0 define with new Type and Button
   `Art/Interface/Buttons/Horizons/hz_<key>.dds`); `MiddleArtDefineTag` / `LateArtDefineTag` dropped so a formation keeps
   its period look. fScale unchanged (1.0 x donor). Flying Tigers and No. 303 use the P-51 model (they flew P-40s and
   Hurricanes): the plan's donor; the painted buttons show the right aircraft.

## Every tag that differs from the clone (`_work\diff_out.txt`)

Type 32, Description / Civilopedia / Help 32 (Help added where the clone had none), iMaxGlobalInstances 32 (new, rule 1),
UnitUpgrades 32 (removed, rule 1), ObsoleteTech 5 (removed where the clone had one: Longbowman, Sharpshooter, Sniper,
Mounted Rifles, Guerrilla), PrereqTech 18 (the plan's technology), iCost 32 (rule 3), iCombat 27 / iAirCombat 5 /
iPower 31 (rule 4; Early Fighter clone has iPower too - one clone without iPower), UnitMeshGroups 32 (rule 6),
FreePromotions 32 (rule 5). Nothing else changes; gates are the clone's (printed per unit in diff_out.txt).

## Role scan / upgrade hiding

UM adds no upgrade edge (no `UnitUpgrades`, no merge file): the upgrade-hiding rule (`CvCity.cpp` 2301) cannot hide any
live unit through this batch, and no UM unit can be hidden (it has no targets). Nothing new to scan; `verify_um.py`
asserts both.

## Texts and history

Museum-label tone: what the formation was, where, when, what it did, and its cost. Facts kept only where two
sources agree; details found in one source only were dropped (list in `_work\factcheck_UM.md`). The web-search budget
of the session ran out after one search; second sources were fetched directly (Wikipedia in other languages - separate
articles with their own references -, livius.org, Caesar's Gallic War at penelope.uchicago.edu, the Fordham Ancient
History Sourcebook, the National Army Museum, the US National Park Service).

## Sources (per unit; en = en.wikipedia.org/wiki/...)

- `UNIT_HZ_SHERDEN_GUARD`: en Sherden; en Battle_of_Kadesh; Fordham Sourcebook, Kadesh inscriptions (sourcebooks.web.fordham.edu/ancient/1294BC-egypt-kadesh.asp).
- `UNIT_HZ_TEN_THOUSAND`: en Ten_Thousand_(Greek_mercenaries); de Zug_der_Zehntausend.
- `UNIT_HZ_COMPANION_CAVALRY`: en Companion_cavalry; livius.org/articles/battle/gaugamela-331-bce/.
- `UNIT_HZ_TENTH_LEGION`: en Legio_X_Equestris; livius.org/articles/legion/legio-x-gemina/; Caesar, Gallic War 1.40-42 and 2.26 (penelope.uchicago.edu/Thayer/E/Roman/Texts/Caesar/Gallic_War/).
- `UNIT_HZ_VARANGIAN_GUARD`: en Varangian_Guard; de Warägergarde.
- `UNIT_HZ_CATALAN_COMPANY`: en Catalan_Company; ca Companyia_Catalana_d'Orient.
- `UNIT_HZ_WHITE_COMPANY`: en White_Company; it Compagnia_Bianca.
- `UNIT_HZ_KNIGHTS_TEMPLAR`: en Knights_Templar; de Templerorden.
- `UNIT_HZ_STRELTSY`: en Streltsy; ru Стрельцы.
- `UNIT_HZ_BLACK_BANDS`: en Black_Bands; it Bande_Nere; it Giovanni_dalle_Bande_Nere.
- `UNIT_HZ_IRONSIDES`: en Ironside_(cavalry); de Ironsides.
- `UNIT_HZ_BOW_STREET_RUNNERS`: en Bow_Street_Runners; en John_Fielding; fr Coureurs_de_Bow_Street; de Henry_Fielding.
- `UNIT_HZ_ROGERS_RANGERS`: en Rogers'_Rangers; fr Rangers_de_Rogers.
- `UNIT_HZ_WILD_GEESE`: en Irish_Brigade_(France); fr Brigade_irlandaise.
- `UNIT_HZ_HAKKAPELIITTA`: en Hakkapeliitta; de Hakkapeliitta; en Battle_of_Breitenfeld_(1631).
- `UNIT_HZ_MYSORE_ROCKET_CORPS`: en Mysorean_rockets; en Congreve_rocket; en Battle_of_Pollilur_(1780).
- `UNIT_HZ_THE_THOUSAND`: en Expedition_of_the_Thousand; it Spedizione_dei_Mille.
- `UNIT_HZ_ZOUAVES`: en Zouave; fr Zouaves.
- `UNIT_HZ_SCOTS_GREYS`: en Royal_Scots_Greys; de Royal_Scots_Greys; nam.ac.uk/explore/battle-waterloo.
- `UNIT_HZ_OLD_GUARD`: en Old_Guard_(France); en Imperial_Guard_(Napoleon_I); fr Garde_impériale_(Premier_Empire).
- `UNIT_HZ_BERDANS_SHARPSHOOTERS`: en 1st_United_States_Sharpshooters; en Hiram_Berdan; de Hiram_Berdan.
- `UNIT_HZ_BUFFALO_SOLDIERS`: en Buffalo_Soldier; de Buffalo_Soldier; nps.gov/articles/buffalo-soldiers.htm; en Rough_Riders (10th Cavalry in Cuba).
- `UNIT_HZ_ROUGH_RIDERS`: en Rough_Riders; de Rough_Riders.
- `UNIT_HZ_HARLEM_HELLFIGHTERS`: en 369th_Infantry_Regiment_(United_States); fr 369e_régiment_d'infanterie_(États-Unis).
- `UNIT_HZ_LAFAYETTE_ESCADRILLE`: en Lafayette_Escadrille; fr Escadrille_La_Fayette.
- `UNIT_HZ_INTERNATIONAL_BRIGADES`: en International_Brigades; de Internationale_Brigaden.
- `UNIT_HZ_CHINDITS`: en Chindits; de Chindits.
- `UNIT_HZ_NIGHT_WITCHES`: en Night_Witches; de Nachthexen.
- `UNIT_HZ_FLYING_TIGERS`: en Flying_Tigers; de American_Volunteer_Group.
- `UNIT_HZ_DESERT_RATS`: en 7th_Armoured_Division_(United_Kingdom); de 7th_Armoured_Division_(Vereinigtes_Königreich).
- `UNIT_HZ_NO_303_SQUADRON`: en No._303_Squadron_RAF; pl Dywizjon_303.
- `UNIT_HZ_TUSKEGEE_AIRMEN`: en Tuskegee_Airmen; de Tuskegee_Airmen; en 332d_Expeditionary_Operations_Group (status).

## For other batches (ideas)

- NA / NB: the brief notes' idea 23-24 (Battle Honours, Esprit de Corps) would fit these 32 exactly; a UM-only promotion
  line needs a new `UNITCOMBAT_HZ_` sub-combat added to all 32 (one generator line here once NB defines it).
- Thread RW (Sword): a "regimental museum" national wonder could reference UM units by name in its pedia.
- Stories (EA-EC): "the colours are laid up" - an event when a UM unit dies (it never returns) is Python-only work.

## Open

- Buttons: 32 `icon` rows in `art_UM.tsv` (validator warns nothing yet; painted later).
- Free promotions on units whose tech predates the promotion's own tech (e.g. Policing I needs TECH_CONDUCT) are given
  at creation as the live heroes' are; eligibility was modelled, not tested in the game (bench).

## Review (r11-rev-u1, 2026-11-28)

_work\review_UM.md: eight formations spot-checked against fetched pages (all confirmed; the Templars' founding year is
disputed between the pages - 1118 in the lead, 1119 / 1120 in the body - so the text now says "soon after the First
Crusade"); six free promotions checked against the promotion XML (all qualify) and against the engine (a unit's own
FreePromotions are granted without a class test, CvUnit.cpp 19667-19671 / 33376); the Lafayette Escadrille's art brief
no longer asks for a painted Native American head. Validator 0 / 0, verify 0 errors.
