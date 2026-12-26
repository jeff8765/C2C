# Review KS - Sol terraforming (mechanics) - r12-rev-m, 2026-12-01

Read: the staged XML of `staging\KS`, `_work\gen_ks.py`, `process_for_KP.tsv`, notes; engine source
`C:\Users\jeffr\HorizonsStore\engine\c2cbuild15\Sources` (line numbers of that tree); the live XML / Python under `Assets`;
`PrivateMaps\C2C_Sol.py`. My lookups (session scratchpad): `rev_terr.py` (live terrains), `rev_units2.py KS` (merged units),
`rev_proj.py` (live projects by column), `rev_bld.py` (every BUILDING_ of the process table), `tools\fpk_extract.py --list`
(stand-in models).

Result: **BLOCKER 0, FIX 1 (applied), NOTE 10, DECIDE 1.**
After my change: `gen_ks.py --check` 98 Types, 47 text keys, 0 problems; `validate_r12.py staging\KS` ERRORS 0,
WARNINGS 69 (round 6's natural-wonder warnings on plain features + live layer pairs; R12-FEAT drops the NW naming lines).

## FIX (applied in `_work\gen_ks.py`, regenerated)

**F1 - Hot keys of the three hand builds collide.** Thaw Ground = Alt+Ctrl+H = the History screen's shortcut (decision 4;
`staging\JK\Assets\Python\Contrib\HzHistory.py` 3, 700, 2626); Roof a Vale = Alt+Ctrl+O = the BUG options screen
(`Assets\Config\BUG Core.xml` 31, "Alt Ctrl O"); Sow Lichen Alt+Ctrl+L was free but has no reason to differ. KA's builds
carry no hot key either. Change: `BUILDS[*]['hotkey'] = None` (gen_ks.py 350 / 355 / 359) and `build_file()` writes
`HotKey` / `bAltDown` / `bCtrlDown` only when a hot key is set (778-782); `iHotKeyPriority 0` stays. notes_KS.md section 1
("Hot keys Alt+Ctrl+H / L / O") is now out of date - the author's file, not edited.

## DECIDE (coordinator)

**D1 - Rille and Mare may vanish before anyone can use them.** Stage L3's rule SKIP_RILLE_MARE (process_for_KP.tsv 141)
keeps a Rille / Mare plot only when it is the last of its terrain in an EXISTING lunar city's radius. Every Rille / Mare
plot outside all lunar city radii is switched to Green Moon. `BUILDING_HZ_LUNAR_ARK` (PrereqTerrain RILLE, Horizons_AO) and
`BUILDING_HZ_TRANQUILLITY_HELIUM_WORKS` (PrereqTerrain MARE, Horizons_TO) are world wonders with a construction-only
terrain test: if no city with a Rille / Mare in its radius exists when L3 runs (L3's trigger, Terraformed Luna, needs only
one lunar city), later cities can never build them. Recommendation: add to SKIP_RILLE_MARE "and every Rille / Mare plot
that lies in no lunar city's work radius keeps its terrain" (unsettled ground needs no green; a city founded later still
finds its rille). One row of the KP table; KS's to write if accepted.

## NOTE (no change)

1. **Features vs engine rules** (`CvFeatureInfo::read` CvInfos.cpp 13508-13517; `CvPlot::setFeatureType` 7085-7234):
   `iAppearance -1` (never at map making / normalisation), `iGrowth` / `iDisappearance` default 0, `iPopDestroys 1`
   (constructor default -1, 13179): a city founded on the plot clears it (CvCity.cpp 325-329) and so does growth on the
   city plot (6977-6981). No `bNoImprovement`: `canHaveImprovement` 2979 never refuses a live space improvement under them;
   `setFeatureType` removes improvements / layers only when the plot ends WITHOUT a feature (7208-7220) - and only those
   with `bRequiresFeature` (none on Sol). Builds are not blocked by them: an unlisted feature's tech is -1
   (`SetFeatureStruct` CvXMLLoadUtilitySet.cpp 2054) and `isHasTech(NO_TECH)` is true (CvTeam.cpp 5065-5068), so
   `CvPlayer::canBuild` 7671-7676 passes. Terrain lists = the map script's terrains of each body (C2C_Sol.py names exactly
   the 7 Martian, 5 lunar, 3 Venus terrains used here; ice excluded on purpose).
2. **Save safety on removal**: plot features are read with `WRAPPER_READ_CLASS_ENUM_ALLOW_MISSING` (CvPlot.cpp 12417,
   12460) and build progress with `..._ALLOW_MISSING` (12669): a removed module feature / build reads as none. Projects
   use the plain class-array read (CvGame.cpp 8412, CvTeam.cpp 6559-6579) - the same as every installed pack project of
   rounds 5-11, no new risk. KS adds no terrain (terrains are read WITHOUT allow-missing, 12459) - correct.
3. **Art defines**: one per feature (required: `setFeatureType` 7094-7096 reads `getArtInfo()`); TILE_ART_TYPE_NONE,
   no KFM field (feature art has none), `bAnimated 0`; all 7 stand-in NIFs exist in the FPKs (bog, seagrass/wheat,
   biodome, sword_grass/wheat, rockforms_dark/rockform3, rockforms_polar/rockform2, oasis) and each is used by a live
   define. Buttons (`hz_feat_*`, `hz_proj_*`) are owed by the art rows; the projects' `ART_DEF_MOVIE_HZ_*` defines come from
   the shared generated `Horizons_CIV4ArtDefines_Movie.xml` (splash rows present for all 8) - they must exist before
   install. Biodome at fScale 6: picture session.
4. **Projects**: all 8 tags are read (CvInfos.cpp 17039-17120); `AnyonePrereqProject` chains as the table says; costs are
   the 8 x REG house rule and sit on the live curve (rev_proj.py: 13,480 = ISS / Georgetown at 112-118; 34,520 = Human Cell
   Atlas at 147; 60,040 = SS Thrusters 163; 67,240 / 72,840 = DC / DG projects 168 / 170; 75,640 between 72,840 and
   78,440). No `VictoryThreshold`, so none counts for a live victory (`CvGame` 7518 tests only thresholds); no live Python
   counts projects generically (grep of `Assets\Python`). `AI_projectValue` sees happiness / health / research, not the
   maintenance modifier (the author's +1 health on the Freeze-Out is right). Research `CommerceModifiers` index 1 = research
   (positional gold, research, culture, espionage).
5. **Hand builds**: FeatureChange builds never place their placeholder (CvPlot.cpp 11336-11341) and set the feature after
   any removal (11384-11388). Placeholders `bOutsideBorders 1` (as the live Terraform Mars): unowned or own ground only
   (3438-3444). Sow Lichen is legal only on Thaw Fields (`bRequiresFeature` 3071 + FeatureMakesValid 3098). Craters are
   `bNoImprovement` (P2K_CIV4FeatureInfos.xml) - never overwritten. `bExtraterresial` is read and copied but used nowhere
   (CvImprovementInfo.cpp 1032 only) - harmless. Merges: the three units exist, `FormationType` restated with the live
   value, none has a lossy tag (rev_units2.py). Only these three carry the builds; the later space workers that can stand
   on Mars / the Moon (Nanoworker 164, Magsail / Solarsail workers, Cosmic Worker ...) do not - a choice, not a fault.
6. **process_for_KP.tsv**: complete and unambiguous for an implementer. Every Type exists (gen_ks --check); every trigger
   wonder is a real world wonder (`iMaxGlobalInstances 1`: Terraformed Mars / Luna / Venus, Venus Sunshade, Hellas Lake
   District, Martian Polar Mirror, Super-Greenhouse Works, Snow-Line Aqueduct, Magnetic Shield, Venus Rotation), so
   `getBuildingCreatedCount` is lasting (a world wonder's game count is never decremented, CvCity.cpp 14434-14444). The
   Python calls it names exist: `CyGame.getBuildingCreatedCount` / `getProjectCreatedCount` (CyGameInterface.cpp 179-184),
   `CyTeam.getBuildingCount` (CyTeamInterface.cpp 151), `CvGameSpeedInfo.getSpeedPercent` (CyInfoInterface2.cpp 87).
   Rates: integer thousandths, an accumulator cap, a per-turn budget, deterministic order - sane.
7. **After a terrain switch** the cities' can-construct cache / build list stay stale until their next turn (decision 12
   saw it for polders; Python's `setTerrainType` does not flush). Buildings that need Green Mars / Green Moon in the radius
   (Grazing Range, Succession Survey Station, Jezero Reserve, Open-Air Promenade ...) appear one turn late. Harmless; KP
   may mention it.
8. **Garden victory arithmetic** (`HzCrescendo._ruleGreen` 344-357, `_greenCounts` 311-341, `_marsPlots` 278-299): need =
   max(GREEN_MIN 12, ceil(Martian land / 4)); Martian land counts every Martian-terrain non-water plot INCLUDING the 16 ice
   plots, so 97 -> 25 owned Green Mars plots, while at most 81 plots can ever turn green (ice is never a candidate) and
   fewer after cities, wonders, SKIP_BONUS / SKIP_IMPROVEMENT. Owned plots only: green ground nobody owns counts for no
   one. TERRAIN_GREEN_MARS is in `MARS_TERRAINS` (HzCrescendoData.py 126-134), so a switch never forces the rescan. The
   check needs the technology of `BUILD_TERRAFORM_MARS` as before. Matches notes_KS section 5.
9. **A body with no player cities**: the process still runs there (ring tier 2, plot index order); features / green
   land on unowned plots give nobody yields or Garden points; N is counted at activation over all body plots. The cost is
   one candidate pass per active stage per turn over that body's plot list (~100 plots) - small. The only lasting loss is
   D1 (Rille / Mare). Hand builds can still run ahead on unowned ground (`bOutsideBorders`).
10. **AI** (rebuilt15 A1, from the patch script): Thaw Ground / Roof a Vale may be chosen by AI workers where the yield
    sum rises (0 -> 1), Sow Lichen never (1 -> 1) - as notes_KS 2.5 says. Harmless.
