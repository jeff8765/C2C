# Batch WN (round 11 "Grandeur") - tile improvements

Author `r11-wn`, 2026-11-28. Brief: the coordinator's task message + `content\r11\AUTHOR_BRIEF_R11.md`. Nothing outside
`staging\WN` was written; the game was not started. `SRC` = `HZ\engine\c2c\Sources`.

Everything is written by `_work\gen_wn.py` from ONE table (`WN`: names, numbers, texts, icon briefs). Helpers
(read-only): `_work\live_wn.py` (index of live improvements, builds, worker units, art defines, terrains, techs ->
`live_wn.json`), `_work\rule_wn.py` (worker-AI column sweep), `_work\verify_wn.py` (the batch's rules, calls the
sweep). Fact check: `_work\factcheck_WN.md`. Re-run: `python _work\live_wn.py` (after any install), then
`python _work\gen_wn.py`, `python _work\verify_wn.py`.

## The list

| # | Type (IMPROVEMENT_HZ_ / BUILD_HZ_) | name | thread | technology (fallback) | new-grid column | where | adds (food/prod/comm) -> rungs | other |
|---|---|---|---|---|---|---|---|---|
| 1 | SUMMER_PASTURE | Summer Pasture | RH Saddle | TECH_HZ_PASTORAL_NOMADISM (TECH_HORSE_BREEDING) | 34 plan, Ancient | any hills | 1/0/1 -> +1/0/0 Gene Manipulation | mark PASTURE |
| 2 | CATTLE_RANCH | Cattle Ranch | RH Saddle | TECH_HZ_RANCHING (TECH_BARBED_WIRE) | 84 PROVISIONAL, Industrial | flat plains, scrub, grassland | 2/1/1 -> +0/0/1 Refrigeration, +1/0/0 Gene Manipulation | mark PASTURE |
| 3 | TUNTIAN | Tuntian Farm Colony | RM Trek | TECH_HZ_FRONTIER_SETTLEMENT (TECH_FEUDALISM) | 58 plan, Medieval | flat grassland, plains, scrub, lush | 2/0/0 -> +1/0/0 Agricultural Engineering | +15 percent defence (as the live Wooden Palisade / Shelterbelt); a farm that needs NO irrigation; mark CROPLAND |
| 4 | BREAKWATER | Breakwater | RO Harbor | TECH_HZ_ARTIFICIAL_HARBORS (TECH_WATERPROOF_CONCRETE) | 45 plan, Classical | coast, polar coast, tropical coast | 0/0/1 -> +0/1/0 Steam Power, +0/0/1 Ecology | no mark |
| 5 | POLDER | Polder | RO Harbor | TECH_HZ_COASTAL_ENGINEERING (TECH_CIVIL_ENGINEERING) | 105 PROVISIONAL, Atomic | flat marsh | 3/0/1 -> +0/0/1 Gene Manipulation | carries irrigation, +25 health percent; mark CROPLAND |
| 6 | VILLAGE_TANK | Village Tank | (PB's idea: South Asian irrigation) | TECH_IRRIGATION (live, column 27) | 27 live, Ancient | flat plains, scrub, grassland | 1/0/1 | carries irrigation; marks WATER_SURFACE, WATERWORKS |
| 7 | SALTPETRE_BEDS | Saltpetre Beds | RP Powder | TECH_GUNPOWDER (live, column 57) | 62 live, Renaissance | flat grassland, plains, scrub, desert | 0/1/1 -> +0/0/1 Chemistry | -25 health percent; build obsolete at TECH_HZ_NITROGEN_FIXATION (Haber-Bosch); mark INDUSTRY |
| 8 | HYDROPHONE_ARRAY | Hydrophone Array | RL Tongue | TECH_HZ_INTERSPECIES_COMMUNICATION (TECH_HZ_LANGUAGE_MODELS) | 144 PROVISIONAL, Nanotech | ocean, deep sea (+polar, +tropical) | 0/0/2 | no mark |
| 9 | RODWELL | Rodwell | LF Frost | TECH_HZ_CRYOGENIC_DEPOTS (TECH_LUNAR_MANUFACTURING) | 144 PROVISIONAL, Nanotech | Mars: ice, permafrost | 2/0/1 -> +1/0/0 Extraterrestrial Agriculture | +50 health percent, bExtraterresial; mark WATERWORKS |

Counts by era: Ancient 2, Classical 1, Medieval 1, Renaissance 1, Industrial 1, Atomic 1, Nanotech 2. Earth 8 (6 land,
2 sea), other worlds 1 (Mars). No upgrade chains (no honest one: the nine stand on different ground); no routes.

Technologies: `gen_wn.py` reads `TECH_PLAN_R11.tsv` every run. Placed now: Pastoral Nomadism (x34), Frontier
Settlement (x58), Artificial Harbors (x45). PROVISIONAL (draft `must`, not in the plan yet; column = median of the
live technologies of the draft era): Ranching, Coastal Engineering, Interspecies Communication, Cryogenic Depots -
the generator prints one `PROVISIONAL:` line each. Once `TECH_PLAN_R11.final` exists and a technology is missing, the
live fallback in the table is used automatically (`FALLBACK:` line); every fallback is live, enabled and at live
column 27 or later (Irrigation 27, Horse Breeding 36, Waterproof Concrete 40, Feudalism 47, Gunpowder 57, Barbed
Wire 76, Civil Engineering 77, Language Models 122, Lunar Manufacturing 126). Rung and obsolete technologies are live and later than the main technology (checked).

Build times / gold by the era of the build's technology (live neighbours: Pasture 400 / 5, Farm 500 / 5, Reindeer
Camp 500 / 10, Salt Pans 600 / 30, Shellfish Parks 1200 / 60, Kelp Farm 2000 / 150): Ancient 500 / 10, Classical
600 / 20, Medieval 700 / 25, Renaissance 800 / 30, Industrial 1000 / 40, Atomic 1200 / 60, Nanotech 2000 / 150.
All iTime < 10000. No build removes a feature (no FeatureStructs): built on a forest tile, the forest stays.

## Balance (the worker AI) - quoted neighbours

`rule_wn.py` (run by the verifier): the worker AI picks, per plot, the buildable improvement whose plot yields are
worth most (`CvCityAI::AI_findBestImprovementForPlot`, `SRC\CvCityAI.cpp` 10111-10237; loop from the highest index
down with `>=`, so a TIE goes to the lower index = live content; health, defence and irrigation are not weighed
there). Rule kept from round 8 (WI): a WN improvement is worth at most (10 F + 8 P + 6 C) the best live PRIMARY that
is always buildable on that terrain (no irrigation / fresh water / river / feature / bonus needed, build not
obsolete) at every column from its own on, rungs counted 4 columns early. **RULE PROBLEMS 0.** So automated workers
never tear up a live tile for a WN one; the WN improvements are the player's choices, and the AI's pick only in
three real gaps:

| item | smallest margin (new grid) | gap where it is the AI's pick |
|---|---|---|
| Summer Pasture | 16 vs Hamlet 50 (grass / plains / scrub hills), vs Mine 40 (tundra / desert / taiga hills) at x34 | - |
| Cattle Ranch | 40 vs Suburbs 110 at x84 | - |
| Tuntian | 20 vs Town 92 at x58 | - |
| Breakwater | coast 14 vs Mussel Bouchots 16 (x75); tropical coast 20 vs Shellfish Parks 22 (x102) | polar coast x45-x133 (no live primary there until the Submerged Town) |
| Polder | 42 vs Wetlands Camp 50 (x117) | marsh x120-x143 (the Wetlands Camp build is obsolete; until the Vertical Farm) |
| Village Tank | 16 vs Hamlet 50 at x27 | - |
| Saltpetre Beds | desert 20 vs Geoglyph 26 (x65); elsewhere vs Town 98 | - |
| Hydrophone Array | 12 vs Submerged Town 24 at x144 | - |
| Rodwell | 26 vs Colony Habitat Large 66 at x144 | - |

Why a player builds them: food where farms cannot stand (hills: Summer Pasture; dry plains: Cattle Ranch, Tuntian,
Village Tank - the live Farm needs irrigation, `bRequiresIrrigation`), irrigation carried across dry ground and
marsh (Tank, Polder - `bCarriesIrrigation`, `SRC\CvPlot.cpp` 1822-1858), health (Polder +25, Rodwell +50:
`CvCity::updateImprovementHealth`, `SRC\CvCity.cpp` 19710-19745, +100 = +1 health in each owning city that has the
plot; live users Hybrid Forest 100, Tree Farm 50, Forest Preserve 25), defence (Tuntian, `iDefenseModifier` 15 = the
live Wooden Palisade; non-military live users Hedgerows 10, Shelterbelt 15), production on flat land before the
Workshop (Saltpetre Beds, at the cost of -25 health), commerce on open ocean (Hydrophone Array) and the first coast
improvement of the polar seas (Breakwater). Yields against live neighbours of the same era and terrain: Summer
Pasture 1/0/1 = the Reindeer Camp's 1/0/1 (Medieval, tundra); Tuntian 2/0/0 = the Farm's base 2/0/0; Ranch 2/1/1
against the Industrial Workshop -1/4/0 (+rungs) and Town 0/4/10; Breakwater 0/0/1 against the Fish Weir 1/0/0 and
Salt Pans 0/1/2 (Classical); Polder 3/0/1 against the Wetlands Camp 0/1/1 + five rungs; Hydrophone 0/0/2 against the
Submerged Town 1/1/1; Rodwell 2/0/1 against Colony Hydroponics 3/0/0 and Colony Manufactory 0/5/0.

## Art: donors, the KFM rule, round 10's tables

Every art define is the donor's live entry copied tag for tag in the donor's order; only `Type` and `Button` differ
(the button is the painted `hz_impr_<key>.dds`, the same picture as the build's button). Checked by `verify_wn.py`
B. Each donor is a live PRIMARY improvement that the plot-art file does NOT draw through its own productions (no
`Improvement` attribute in `Assets\XML\Buildings\CIV4PlotLSystem.xml` names it), so it is drawn today by the
engine's fallback placement from its art define - the copy is drawn the same way.

| item | donor improvement (art define) | model | KFM |
|---|---|---|---|
| Summer Pasture | NOMADIC_HERD | Camp.nif (herders' camp) | Camp.kfm (as the donor) |
| Cattle Ranch | HZ_STEPPE_FARMSTEAD (round 8 WT) | hz_impr_steppe_farmstead.nif | none |
| Tuntian | WOODEN_PALISADE | Palisade.nif | none |
| Breakwater | HZ_SALT_PANS (round 8 WI) | hz_impr_salt_pans.nif (walled basins) | none |
| Polder | HZ_OPEN_SKY_FIELDS (round 8 WT) | hz_impr_open_sky_fields.nif | none |
| Village Tank | HZ_CRATER_LAKE (round 8 WT) | hz_impr_crater_lake.nif | none |
| Saltpetre Beds | SALT_GATHERER (ART_DEF_IMPROVEMENT_STONE_TOOLS_WORKSHOP) | RockGatherer camp_fx.nif | Camp.kfm |
| Hydrophone Array | OFFSHORE_PLATFORM | OilRig.nif | OilRig.kfm |
| Rodwell | HZ_ICE_BOREHOLE (round 8 WI) | OilWell.nif | OilWell.kfm |

The first Hydrophone donor (EXTRACTION_FACILITY) carried `<SHADERNIF>`, a tag only one live art define uses
(validator ERROR): replaced by OFFSHORE_PLATFORM. KFM rule (decision 40): no WN improvement is complementary, none
appears in `LAYERS_R10.tsv`, `CONTENT_R10.tsv` or `layer_models.tsv`, so the generated plot-art file holds no
production for them (its generator reads only `staging\G*`, `make_layer_lsystem.py` line 272; `strata_unit.kfm_rule`
likewise, line 489) - and each define has a KFM exactly when its donor has one. `validate_r10.py staging\WN` part C:
45 ArtRefs, 0 errors. **The install engineer adds nothing to round 10's tables**: primaries are drawn by their own
art defines (R11_TOOLS "Unproved": round-11 improvements draw only through their own art defines - a bench picture of
one WN tile per donor kind is the proof still owed). No new 3D model, no model request.

## Land-use marks (the DLL's 16 names; round 10's table gives the kind)

PASTURE for Summer Pasture and Cattle Ranch (LAYERS: Pasture, herds, reindeer camp, tundra meadow); CROPLAND for
the Tuntian and the Polder (farms and fields); WATER_SURFACE + WATERWORKS for the Village Tank (WATER_SURFACE as the
live Crater Lake and Salt Pans - "the solar family refuses it"; WATERWORKS as the wells and mills, refused by nobody);
INDUSTRY for the Saltpetre Beds (works; as Workshop / Tar Gatherer - apiary, shrine, inn, hedges, terraces and pivot
refuse it); WATERWORKS for the Rodwell (a well); none for the Breakwater and the Hydrophone Array (structures, not a
use of the water surface or the seabed that a complementary should refuse). Effect: the solar ladder will not stack
on pastures, ranches, tuntian, polders or tanks; hedgerows and the other farm complementaries will not stack on
saltpetre beds.

## Builders (zDepend_Horizons_WN_CIV4UnitInfos.xml, 32 merge entries)

Land builds (6) -> every live carrier of BUILD_FARM (26 units: the core workers and work animals, the culture
workers, the Megafauna mammoth, the undead worker, and the installed pack workers Road Builders, Assarters, Navvies,
Robotic Work Crew, Hydraulic Engineers, Raised-Field Farmers, Terp Builders). Sea builds (2) -> every live carrier of
BUILD_HZ_FISH_WEIR (the four work boats and the Gone Dau). Mars build -> UNIT_MARTIAN_WORKER (carrier of the
Brickworks). Each entry restates only `Type`, `Builds`, `FormationType` with the unit's own live value; none of the
32 uses CivilizationNames, ExtraHoverText or iAttack/iDefenseCombatModifier (checked). Validator: R11-CUT exemption
X5 for all 32.

**Request to other batches' reviewers** (round-11 worker units are full copies, not merges, so they do not get
these builds unless their generators list them; I may not name another batch's new Types):
- land builds BUILD_HZ_SUMMER_PASTURE, _CATTLE_RANCH, _TUNTIAN, _POLDER, _VILLAGE_TANK, _SALTPETRE_BEDS ->
  UD `UNIT_HZ_TUNNEL_BORING_CREW`; RG `UNIT_HZ_FABRI`; RY `UNIT_HZ_CANDANGOS`; UB `UNIT_HZ_CORVEE_LABOURERS`; UC
  `UNIT_HZ_STEAM_SHOVEL_CREW`; UE `UNIT_HZ_SWARM_BUILDERS`, `UNIT_HZ_UTILITY_FOG_CREW`, `UNIT_HZ_NANOFACTORY_CREW`
  (each carries BUILD_FARM today);
- sea builds BUILD_HZ_BREAKWATER, _HYDROPHONE_ARRAY -> RN `UNIT_HZ_GADITAN_HIPPOS`, `UNIT_HZ_STEAM_TRAWLER`; UR
  `UNIT_HZ_URINATORES`, `UNIT_HZ_BUCKET_DREDGER`, `UNIT_HZ_PLATFORM_SUPPLY_VESSEL` (each carries the Fish Weir build);
- UD `UNIT_HZ_COMBAT_ENGINEER_VEHICLE`: none (a Bulldozer clone; it carries no farm, pasture or sea build).
A merge entry by WN for these Types once they are installed is the alternative (round 12, or the install engineer).

## Checks (last runs)

- `python tools\names_r11.py --batch WN`: **0 clashes**.
- `python _work\verify_wn.py`: **RULE PROBLEMS 0, PROBLEMS 0** (art defines = donors except Type / Button, KFM as
  donor, donors primary and not in the plot-art file, no WN Type in round 10's tables, nothing complementary or
  terrain-changing, marks among the 16, technologies, every build on 1-26 workers, FormationType restated, texts
  ASCII, pedias 113-146 words).
- `python tools\validate_r11.py staging\WN`: **part A ERRORS 0, WARNINGS 8** (R11-K1 for the four draft
  technologies, twice each). **Part B ERRORS 23 - all tool gaps, none a content fault:**
  - 9 x `C4 BUILD_HZ_x builds IMPROVEMENT_HZ_x, which has no row in CONTENT_R10.tsv` - round 10's layer validator
    errors on ANY new improvement that its round-10 content table lacks (R11_TOOLS "Round-10 layers" foresaw it).
    A primary needs no row; fix for the tools engineer: in `validate_r10_layers.py` C4, skip new Types staged by a
    non-`G` batch (or treat a missing row as "removes no feature"; WN removes none). Do NOT add rows to CONTENT_R10.tsv.
  - 14 x `REF ...: TECH_HZ_<round-11 tech> is not defined live or staged` - the same validator does not know round-11
    technologies (plan / draft). Fix: let its reference check accept `hz_r11` plan and draft Types.
  - Final line: `ERRORS: 23  WARNINGS: 15`.
- `python tools\validate_r10.py staging\WN` (round 10's own, accepts the folder): part A 14 errors = "unknown tech"
  for the 7 round-11 technologies (it predates round 11), part B the same 23, **part C KFM rule: 45 ArtRefs checked,
  ERRORS 0** (WN adds no ArtRef). Final `ERRORS: 37`.
- Fact check `_work\factcheck_WN.md`: 20 claims fetched; 1 wrong (Haarlemmermeer 1848, corrected), several not found
  (removed or reworded: UNESCO 2019, Columbus 1493, Leeghwater, Plymouth 1841, the English saltpetre men, blue
  whales on SOSUS, Xu), nuances fixed (Parakramabahu enlarged, Cao Cao sold oxen, Whidbey, Bader, HiRISE).

## Sources (pedia texts; all paraphrase, no quotation)

Wikipedia pages as fetched 2026-11-28 (report `content\r11\research\factfetch\fetch_051_ad7f81ef43.md`):
Summer Pasture - "Mesta", "Transhumance". Cattle Ranch - "Joseph G. McCoy", "Barbed wire", "Winter of 1886-87",
"Reefer ship", "Vaquero". Tuntian - "Tuntian", "Zhao Chongguo". Breakwater - "Caesarea Maritima", "Portus",
"Plymouth Breakwater". Polder - "Beemster", "Haarlemmermeer", "Zuiderzee Works", "Afsluitdijk", "Hendrik Lorentz",
"Water board (Netherlands)". Village Tank - "Abhaya Wewa", "Parakrama Samudra" (Culavamsa vol. 1 p. 326),
"Parakramabahu I", "Globally Important Agricultural Heritage Systems". Saltpetre Beds - "Potassium nitrate",
"Antoine Lavoisier", "Haber process". Hydrophone Array - "SOSUS", "Whale song", "Songs of the Humpback Whale
(album)". Rodwell - "Rodriguez well", "Water on Mars".

## Decisions and doubts

- Primary only, donors only, no models: as the brief orders (round 10's KFM crash).
- Ideas NOT taken: Landing Pad (Moon) - batch RO already stages the building "Sintered Landing Pad" for the same
  thing; Ice-Cutting Pond (Frost, lakes) - under the worker-AI rule it could give no more than the Fish Weir's 1/0/0
  on a lake, too weak to be worth a build; Dark Sky Reserve (Dome) - a designation, not a work; Homestead (Trek) -
  the cottage line already is one; seamarks / buoys - round 10's Navigation Buoy exists; Garden Cemetery - RT
  advised against.
- Summer Pasture is valid on every hill (`bHillsMakesValid` has no terrain filter), desert and snow hills included:
  accepted (dry upland pastures exist; it never beats the Mine there).
- Village Tank on TECH_IRRIGATION (live column 27, after the cut-off): PB's idea, no South Asian irrigation thread
  technology exists in the draft.
- WM (map resources) may stage an ice bonus for lakes (draft note of Ice Trade); nothing in WN depends on WM.

## For other batches

- WM: if an Ice resource on lakes is staged, a lake improvement could connect it in a later round.
- Stories (EA-EC): the Haarlemmermeer drained by steam (1848-1852); Zhao Chongguo's twelve advantages; McCoy's
  first cattle train out of Abilene (1867).

## Files

`Modules\Horizons\Horizons_WN_CIV4ImprovementInfos.xml`, `Horizons_WN_CIV4BuildInfos.xml`,
`Horizons_WN_CIV4ArtDefines_Improvement.xml`, `zDepend_Horizons_WN_CIV4UnitInfos.xml`;
`XML\GameText\Modules\Horizons\Horizons_WN_CIV4GameText.xml`; `art_WN.tsv` (9 icons, each also its build's
button); this file; `_work\` (gen_wn.py, live_wn.py + live_wn.json, rule_wn.py, verify_wn.py, factcheck_WN.md).
Revert = delete the five XML files.
