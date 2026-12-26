# Round 10 "Strata" - standing decisions

Newest at the bottom. "USER" = the user's own words or ruling; everything else is the coordinator's choice and can
be overturned by the user.

1. USER 2026-11-16: "Let's make it a round 10, we can start design work now." The multiple-improvements feature
   of Nimek's modmod is re-implemented in our own engine (the package itself cannot be installed: it replaces our
   DLL with one built on C2C master of 2026-08-19, 929 commits past our v44.BETA.8419, and ships no source).
2. USER 2026-11-16, solar panels: "They shouldn't be able to overlap with farm tiles, but it seems like they
   should give a lot more than they currently give in game. If you blanketed a tile with solar panels, you should
   be able to get a lot more energy than you get from wind turbines. They should be able to stack with mines,
   turbines, and vertical farms, but not traditional farms."
3. Round name "Strata", batch codes `G?` (coordinator).
4. Two complementary places per tile, not one (needed for mine + turbine + solar). Coordinator's reading of 2.
5. "Traditional farms" = everything that grows crops in the open ground (mark `CROPLAND`); pastures and woodland
   improvements also refuse solar (`PASTURE`, `WOODLAND`) - coordinator's extension, not said by the user. Vertical
   Farm carries no mark.
6. Solar target: about 2 x a Wind Turbine when first built, about 3.5 x at the top of a three-rung ladder; wind
   keeps its numbers and keeps sharing with farms. Coordinator's numbers (the user said "a lot more"); grounded in
   power per land area (wind farm about 2 W per square metre, solar park 5 to 20).
7. "Energy" in this game = production + commerce of the tile, as for the live windmills. No new yield kind.
8. The game option is default ON in this mod.
9. No save migration (memory `new-game-after-mod`).
11. Rulings on `ENGINE_MAP_AI.md` section F (coordinator, 2026-11-16):
    - Q1 YES: one best build per city plot; primary and complementary candidates compete by the value they ADD.
    - Q2 NO: the AI never removes a complementary improvement to make a primary legal.
    - Q3 YES: under "leave old improvements" a build into an empty complementary place is allowed; a build over a
      member of the same family counts as replacing and is refused. The option's help text says so (batch GU).
    - Q4 YES: a build that would remove a feature which an improvement staying on the tile requires is illegal
      (core rule, for every builder, not only the AI).
    - Q5 YES, sea workers only, as its own labelled patch, measured; it changes AI play with the option off, so
      it is built AFTER the option-off parity build has passed.
    - Q6 NOT IN `rebuilt8`: the AI's bonus view stays as it is; the drawing side gets its own "connected by any
      layer" answer.
    - Q7: **`rebuilt8` must READ saves made before it** (option then off in that game; no migration, no prompt).
      This replaces guide rule 2.9 as far as loading goes: it is what makes `verify_dll.py` (option-off parity
      against `rebuilt7g` on the reference save) and the worker speed scenario possible at all. Depends on the
      core map confirming that the tagged save format gives this for free; if it does not, the coordinator
      decides again. Speed with the option ON is measured in a fixed-seed new game on both variants.
    - Q8 NO: AI-built watchtowers stay out. Q9 YES. Q10 YES (result-identical savings 1-3, proven by parity).
12. Rulings on `ENGINE_MAP_GFX.md` section E (coordinator, 2026-11-16):
    - 1 YES: proxy plots are the drawing method. The probe build `rebuilt8-gfxprobe` (drawing part only, checks
      P1-P8) is the FIRST thing Stage 3 does and is the gate: the rules engine is written in parallel but nothing
      is promised to the user about pictures before P1-P7 pass. Fall-back as in section D.
    - 2 YES: family homes (tall things in the two back corners, ground covers as the front U band, primary in the
      centre). Stage 2 gives every complementary Type its home.
    - 3 YES: solar as small terrain-following panel pieces from our model pipeline (three rungs + rooftop variants).
    - 4 YES: compact models for the archaeological and fossil sites, watermill, hydro dam, tidal harness.
    - 5 YES, at most a handful of curated composites for water pairs, only if the pictures show overlap.
    - 6 as recommended (LSystem productions are the default; the point offset only for fall-back models).
    - 7 YES: per-team revealed memory for both complementary places (core map to place it).
    - Risk 7 (option off: complementary Types drawn off-centre): accepted as cosmetic for now; revisit with the
      probe pictures.
13. Rulings on `ENGINE_MAP_CORE.md` section G (coordinator, 2026-11-16):
    - G1 YES: a PRIMARY build on a tile whose complementaries refuse it is allowed and destroys them (red "will
      destroy" line in the build help); a COMPLEMENTARY build that conflicts is refused. The AI never does the
      former (decision 11 Q2), "leave old improvements" forbids it.
    - G2 YES: best layer for sight range, see-from level and detection; sum for defence, culture, yields, health,
      happiness. Guide rule 6 is corrected.
    - G3 YES: acts-as-city, zone-of-control and goody improvements are primary only (load check). The Aquatic
      Forcefield stays primary.
    - G4 YES: reef beacons and lighthouses stay outside the layers; none of the modmod's reef-net art is taken.
    - G5: no Dismantle build in `rebuilt8` (G1 is the way out). G6 confirmed (slot order = build order, an
      upgrade keeps its age). G7, G8, G9 (option at the END of the list), G10, G11 YES as recommended.
    - G12: both old bugs (global-improvement count never kept; marauder pillage downgrades twice) are fixed as
      SEPARATE labelled patches after the option-off parity build has passed (they change play with the option
      off), like decision 11 Q5.
    - G13 noted. G15: a tile with complementaries only draws through its proxies (GFX probe case d).
    - Confirmed by the core map: the tagged save format skips unknown fields, so `rebuilt8` reads older saves
      (decision 11 Q7 stands) and its own saves round-trip.
    - Tags as proposed in C.8: `bSecondaryLayer`, `LandUseMarks`, `RefusedLandUseMarks` at the END of the
      improvement schema; fixed mark names in the DLL; `Categories` not used.
14. G14, the mark list for the Stage 3 build (16 of 32 bits; a mark costs nothing until content uses it):
    `LANDUSE_CROPLAND, LANDUSE_PASTURE, LANDUSE_WOODLAND, LANDUSE_PRESERVE, LANDUSE_SOLAR, LANDUSE_WIND,
    LANDUSE_WIND_SEA, LANDUSE_WATERWORKS, LANDUSE_MINING, LANDUSE_INDUSTRY, LANDUSE_SETTLEMENT, LANDUSE_MILITARY,
    LANDUSE_WATER_SURFACE, LANDUSE_SEABED, LANDUSE_AIRSPACE, LANDUSE_SPACE_COLLECTOR`.
15. Layer and mark table of the live improvements: `R10\LAYERS_R10.tsv` (version 1). 21 complementary Types
    (17 of the modmod's 23 - without the forcefield and, counted in its newer C2C, the beacons and lighthouses -
    plus round 8's Tide Mill and the colony and space solar arrays). Solar also refuses `PRESERVE`.
16. Space collectors (Space Solar Array, Solar Concentrator, Mirror Swarm) are complementary PENDING a re-measure
    of the round-3 test megacity (`bench\scenarios\orbitals_eras.py`) with them stacked on habitats: if a late
    cislunar megacity gains more than about a quarter in production or commerce from that alone, they go back to
    primary. The Colony Solar Array (ground of Moon, Mars, Venus) is complementary without that condition.
17. Solar ladder, technologies from the live tree (columns in brackets): Solar Panels at Solar Power (95, as
    today; the Wind Turbine comes at Ecology, 95) -> Photovoltaic Park at Renewable Energy (108) -> Tandem-Cell
    Solar Park at Plastic Electronics (127). Per-technology additions on the ladder: Lithium-Ion Batteries (107),
    Grid Storage (114), Wireless Electricity (129), Environmental Economics (132), Weather Control (146); the
    live additions at Nanotechnology, Micromechanics, Fuel Cells and Rapid Prototyping stay on rung 1.
    Yields as in guide section 3 (0/14/12, 0/22/18, 0/30/24 when built; 0/34/30 at the very top).
18. 2026-11-16 16:55 (coordinator): round 9 is INSTALLED (15:01) and its load proof passed (15:59, r9-bench's
    report in round 9's transcript); no game running, bench clean, `HZ\engine` untouched since 2026-11-15. Round
    9's main session then hung on a model request before sending its closing message (catalogue publish, closing
    message and memory note still owed; none needs the game). Step E0 therefore STARTS in its game-free part:
    agent `r10-eng-probe` (opus) writes `R10\engine\apply_patches8probe.py`, builds `rebuilt8-gfxprobe` in a
    scratchpad copy (`scratchpad\c2cbuild8`), output in `R10\engine\dll\rebuilt8-gfxprobe\`, test material in
    `R10\engine\probe\`, report `R10\ENGINE_PROBE_BUILD.md`. Everything stays under `R10\` (item 10 still holds
    for `HZ\engine`, bench, game): NO install, NO game start until round 9's session has closed or the user says
    it is dead. The files move to `HZ\engine` after that.
19. 2026-11-16 about 17:10: **ROUND 9 IS CLOSED** (closing message from `caveman2cosmos-ab`): game, bench,
    `HZ\tools`, `final`, `catalog`, `engine` are free; rounds 1-9 installed, engine still `rebuilt7g`, round 9
    never touched `HZ\engine`. Item 10 is lifted. What follows from the message:
    - The USER may start Civ4 at any time: check for a running game before every bench run or DLL swap, never
      edit `Assets\Python` while it runs, never two games.
    - Round 9 took batch codes `B?`, GameFont row 13 (round 10 signs take the next free cells), and added 14 space
      map resources with 11 per-resource improvements on open-space plots (batch BR): these are PRIMARY (the
      table's rule for per-resource improvements); the census and `LAYERS_R10.tsv` are re-run against the
      installed round 9 before batch GX.
    - The catalogue is a NEW artifact: https://claude.ai/artifact/VpwSQRfwRrvruXjEsBQML6 (the old link can no
      longer be updated after the account switch). Round 10 publishes there, reading it first; rebuild order in
      `content\r9\catalog_wip\PUBLISH_R9.md`.
    - Round 9's tools: `tools\R9_TOOLS.md` first.
    Second engine agent started: `r10-eng-core1` (opus) = step E1's patch (core steps 1-4) + build `rebuilt8-e1`
    in `scratchpad\c2cbuild8core`, report `R10\ENGINE_CORE1_BUILD.md`; no install, no game. The game runs (probe
    pictures, then option-off parity) are sequenced by the coordinator, one game at a time.
20. 2026-11-16 evening, builds in: `rebuilt8-gfxprobe` (sha1 a3b99e06, `R10\ENGINE_PROBE_BUILD.md`) and
    `rebuilt8-e1` (sha1 00059adf, `R10\ENGINE_CORE1_BUILD.md`); both 10,342,400 bytes, interface-compatible with
    `rebuilt7g`, the two patch scripts compose in either order. Rulings on the core-1 paper:
    - D1 YES: an older save loads with the option OFF (the DLL clears it between `setDefaults()` and the read).
    - D2 YES: the three tags are read and checksummed by hand so that the asset checksum equals rebuilt7g's until
      content uses them. Known and accepted: installing the option's XML entry changes the checksum, so every
      older save shows the recalculation popup once (the user starts a new game, memory `new-game-after-mod`).
    - D3 to D8 YES (the three deferred pieces come with step 6; the save block only for plots that have layers).
    - D10 (option enum and XML list swapped at indices 86 / 87, REALISTIC_BUILDING_COST against
      ADVANCED_REALISTIC_CORPORATIONS; pre-existing, unverified in the game): NOT touched in `rebuilt8`; to verify
      and, if real, to report to the user as its own labelled fix after parity (like G12).
    - `verify_dll.py` compares only against the shipped original: parity against `rebuilt7g` runs through
      `R10\engine\core1\parity8.py`.
    Running: `r10-bench` (probe pictures P1-P8 in the game; restores the install), `r10-eng-core1` (core steps 5-9
    as `apply_patches8core2.py`, build `rebuilt8-e2`, test content generator from `LAYERS_R10.tsv`, validator).
    Order of the game runs: probe, then E1 parity (a), (b), (c) of the core-1 paper section 7.
21. 2026-11-16 19:35, **PROBE PASSED: PROXY PLOTS ARE THE DRAWING METHOD** (`R10\ENGINE_PROBE_RUN.md`, pictures in
    `R10\engine\probe\run\`; the coordinator looked at the overview and the mine + watchtower + turbine tile). No
    crash in three runs, no proxy pointer reached game code, install restored (fingerprint 0 / 0 / 0).
    - P1 (drawn in the intended corners), P2 (animation; turns only on worked plots, as for real plots), P3 (fog
      memory), P5 (load), P6 (era art) pass; P4 pass by reveal / un-reveal cycles (88 builders created, 80
      destroyed, 8 alive) because this DLL does not page graphics below 2 GB.
    - P8 FAILS (the point offset does not move a model): every proxied Type needs its own corner production in
      the plot-art file - the default of decision 12 item 6 anyway. The dummy-feature fall-back (g) also draws
      (centre only); not needed.
    - One LSystem grid unit is about 15 world units: `Translate 4,4` = about 60 units off each axis (plot = 180).
    - OWED: the mouse half of P1 (hover text) and P7 (click, right-click, flyout): the bench's foreground guard
      refused every click because another program had the foreground. Moves to the run of the joined DLL (E3);
      needs the PC free or a person. Also untested: map teardown with live proxies (leave a game to the main
      menu and start another).
    - For the art: the watchtower beside a mine reads too tall at scale 1 (taller than the mine works) - the
      corner productions get a scale of about 0.7 for tower models (to settle with pictures in E3).
    - Bench fact: `load=` does not work in this bench build; `quickstart=1 "ctl:loadfile=<save>"` does.
    `r10-bench` now runs the E1 game tests (core-1 paper section 7) -> `R10\ENGINE_CORE1_RUN.md`.
22. 2026-11-16 19:50: `rebuilt8-e2` built (core steps 5-9; sha1 60a8bd99, 10,375,168 bytes;
    `R10\ENGINE_CORE2_BUILD.md`), not yet game-tested. Rulings on its decisions:
    - D1 YES: the feature rule (decision 11 Q4) applies to complementary layers only; for the primary it would
      change option-off play.
    - D2 YES: a primary UPGRADE that would destroy a conflicting complementary waits; a primary BUILD destroys
      it. The hover text must say why the upgrade waits (batch GU / text step).
    - D3 noted: `CvUnit::canPillage` allows pillaging one's own improved tile, so a player has a second way to
      clear a complementary (newest first). Still no Dismantle build.
    - Validator: `CyPlot.validateLayers()`, `validateMapLayers(bSight)` - used by every round-10 bench scenario.
    - Test content and its generator: `R10\engine\core2\make_layer_merge.py` (79 merge entries from
      `LAYERS_R10.tsv`; the generator of batch GX). Open content items it names: `doPillageGold` in Assets
      Python prices a pillaged complementary at the primary's gold; WorldBuilder save lines not ported (batch GK).
    Started: step 10, the AI part, by `r10-eng-core1` in `c2cbuild8core` -> `apply_patches8ai.py`, build
    `rebuilt8-e2ai`, paper `R10\ENGINE_AI_BUILD.md`; step E3, drawing joined to the real state, by
    `r10-eng-probe` in `c2cbuild8` -> `apply_patches8gfx.py`, plot-art generator
    `R10\engine\gfx\make_layer_lsystem.py`, build `rebuilt8-e3`, paper `R10\ENGINE_GFX_BUILD.md`.
    The final `rebuilt8` = rebuilt7g + core1 + core2 + ai + gfx, built once from a fresh copy when all four have
    passed their game tests. Game-run queue for `r10-bench`: E1 parity (running), E2 rules tests, E3 pictures,
    AI tests, then speed.
23. 2026-11-16 20:50: `rebuilt8-e3` built (rebuilt7g + core1 + core2 + `apply_patches8gfx.py`; sha1 0d419fee,
    10,379,264 bytes; `R10\ENGINE_GFX_BUILD.md`), not yet game-tested. Accepted: the three hooks the drawing
    script adds itself (bonus art counts any remembered layer; era change redraws complementary-only tiles; no
    worked-land art under a tile without primary), tower scales (0.7; wooden 1.5, radio 1.4, radar 0.45; to be
    judged on pictures), windmill and watermill taken out of the two centre productions. Placeholders needing
    art: the five solar Types, watermill, tide mill, hydro dam, both dig sites, tidal harness.
    Content sizing (guide section 5): agent `r10-design` (fable) writes `R10\CONTENT_PLAN_R10.md` +
    `R10\CONTENT_R10.tsv`: the solar ladder final, a wind rung if it earns its place, 18 to 24 new complementary
    Types that are distinct in play, at most about 30 new models, no new technologies / resources / yield kinds.
24. 2026-11-16 21:35, the content plan is in (`R10\CONTENT_PLAN_R10.md`, `R10\CONTENT_R10.tsv`; GS 3 new + Solar
    Panels retuned, GL 13, GW 5, GO 2, GX 49 mark / edge changes, 30 new models in groups A-E). It is ACCEPTED as
    the Stage 4 plan. Rulings on its section 12:
    - 1 YES: two more homes, CW and CE (plot-art generator lines; proven or dropped on the E3 pictures).
    - 2 YES, engine: a build of a COMPLEMENTARY Type must not clear a feature that the primary (or another
      staying layer) needs; the guard of decision 11 Q4 is extended for complementary builds only (no such path
      with the option off). Goes into `apply_patches8core2.py`; the test build after `rc1` is `rc2`.
    - 3 YES: the solar numbers of decisions 6 / 17 stand. Measure M1 (a late Earth city blanketed with turbine +
      top-rung solar) runs before the install; if the city's production rises by more than half, only the top
      rung is cut to 0/26/20 built and 0/30/26 at the end. THE USER IS TOLD THE MEASURED CITY FIGURE EITHER WAY
      (the plan's forecast: about +1,030 base production and +940 base commerce for 24 blanketed tiles).
    - 4 NO, coordinator's ruling against the recommendation: the Solar Fuel Array (round 8) is itself a blanket
      of collectors, so it CARRIES `LANDUSE_SOLAR` and the ladder cannot share its tile (the user's rule is about
      land area). So that it is not dead content, batch GS raises its own numbers: Solar Fuel Array + Wind
      Turbine must come within about 10 percent of (no primary + the ladder rung of the same column + Wind
      Turbine) in energy, keeping whatever else it gives.
    - 5 accept: Lithium-Ion Batteries (107) carries no solar line.
    - 6 YES: Colony Solar Array keeps its live numbers; measure M4; halve its three late lines if a Luna city
      gains more than a quarter.
    - 7 YES: one space collector per tile (they carry and refuse `SPACE_COLLECTOR`); decision 16 is judged on
      the stacked set-up against the better single-layer one.
    - 8 YES: Watermill and Windmill are additive from the Classical era; the guide page says so.
    - 9 YES: the Listening Node becomes complementary and gets a build for the three space workers.
    - 10 YES: no rooftop solar variant in round 10 (replaces the "rooftop variants" of decision 12 item 3);
      solar beside a town is judged on the E3 pictures.
    - Naming: the DLL's own text file is `Horizons_GE_CIV4GameText.xml` (core2 wrote its texts as `..._GL_...`,
      which is the land batch's code: the text writer merges both into GE).
    Stage 4, first wave (all opus): `r10-wr-xs` = batches GX + GS; `r10-wr-lwo` = GL + GW + GO; `r10-wr-text` =
    GU + GK texts and pedia; `r10-art-a` = model group A (solar ground); `r10-art-e` = group E (survey, digs
    and works, which holds the placeholder replacements). Groups B, C, D follow when the first real game
    pictures have shown that the style works. Brief for all: `R10\STAGE4_BRIEF_R10.md`.
25. 2026-11-16 23:40, Stage 4 first results (hand-backs under `R10\stage4\`): batches GX, GS, GL, GW, GO, GE, GU,
    GK are STAGED (nothing installed), `validate_r10.py` 0 errors; solar models A1-A5 built and in GS / GL;
    plot-art generator at table version 2 with homes CN / CW / CE and three band pieces per solar Type.
    - The usage limit stopped all agents at 21:35 with the test DLL installed; the coordinator restored
      `rebuilt7g` at 22:50. Rule since then: a bench agent restores the install after EVERY run.
    - Solar Fuel Array: 0/36/18, carries AND refuses `LANDUSE_SOLAR` (the conflict test is symmetric); 92
      percent of Tandem park + turbine. Accepted.
    - NAME: `IMPROVEMENT_MODERN_WINDMILL` is shown as "Wind Turbine" from round 10 on (the live English text
      "Modern Windmill" is changed by GU's core patch, reverted on remove). The user's word.
    - Same-home pairs flagged by the validator (Well + Centre Pivot, Mast + Inn, Carbon Capture + Seismic Survey,
      Inn + each lookout, Shrine + dig sites): judged on game pictures; no rule change now.
    - ENGINE TO-DO for the build after the game tests (`rc3`): print `TXT_KEY_STRATA_UPGRADE_WAITS` also for a
      waiting COMPLEMENTARY upgrade (core2's T2 complementary loop; text writer's finding). Collect further
      test findings here before building once.
    - Tools: agent `r10-tools` makes validate / assemble / test-stage / install / remove know round 10, proven
      on copies -> `HZ\tools\R10_TOOLS.md`. `tools\validate_r9.py` does not know the new tags (433 errors).
    - Model group E (`r10-art-e`) running; groups B, C, D wait for the first game pictures.
10. (LIFTED by item 19.) Round 9's session owns the game, bench, `HZ\tools`, `HZ\final`, `HZ\catalog`, `HZ\engine` until it closes.
    Round 10 writes only under `HZ\content\r10` and `HZ\content\ROUND10_GUIDE.md` until then; no DLL build, no
    game start.
26. E1 GAME TESTS (2026-11-17 00:55, `R10\ENGINE_CORE1_RUN.md`): (b) save round-trip with layers PASS, (c) old save
    PASS (option 95 reads 0), option shows in a new game. **(a) PARITY FAILS**: `rebuilt8-e1` diverges from
    `rebuilt7g` in the first processed turn with the option off and no layers (det1: player 1's UNIT_GUIDE 8195
    takes another step, map identical; big save: a feature near Karakorum (52,17) changes differently);
    `rebuilt7g` reproduces itself. Rulings:
    - NOTHING of the engine is accepted for install until the cause is found and a fixed build passes det1, det2
      and the big-save turn against `rebuilt7g`. All later tests (rules, drawing, AI, speed) wait for that build;
      `rc2` is not tested before.
    - Diagnosis in two halves, no overlap: `r10-bench` narrows in the game with DLLs that exist (split 1:
      `rebuilt8-gfxprobe` det1 for 2 turns - separates "build tree / plot size" from "core1 code"; split 2: a
      random-stream probe by Python events on `rebuilt7g` and `rebuilt8-e1` - names the player turn and the unit
      order where the stream splits) -> appended to `ENGINE_CORE1_RUN.md` as "Narrowing 2". `r10-eng-core1` reads
      its own patch for everything reachable with the option off and writes `R10\ENGINE_PARITY_FIX.md`; a
      diagnostic build is its own call, an install is not.
    - Save block: a save WITH layers is unreadable for `rebuilt7g` ("SkipElement"). ACCEPTED (the user starts a
      new game; the tagged format has no skip an older reader honours). The remove notes of round 10 must say:
      a game that used stacked improvements stays with `rebuilt8`; removing the content keeps the DLL.
    - `ENGINE_RC1.md` still holds the placeholder `@@RC2BUILD@@` and `dll\rebuilt8-rc2\` has no DLL: the engine
      agent finishes that only as part of the fixed build (rc2 as built is superseded if core1 changes).
27. TOOLS (2026-11-17 01:05, `HZ\tools\R10_TOOLS.md`): accepted. Round 10 installs, test-stages and removes as one
    unit with its DLL (`--dll <rebuilt8 variant>`); dry run on copies 27 of 27; real install not run. Follow-ups:
    - Name clashes with live buildings: the improvements "Apiary" and "Artificial Reef" get other display names
      (`r10-wr-lwo`, through its generator; suggestion "Bee Yard" and "Reef Restoration Site", the writer may
      choose a better real name). Types stay.
    - GX stages the dig-site models that `layer_models.tsv` names (`r10-wr-xs`), so gather passes without stand-ins.
    - Open, later: `art\build_art.py` round-10 slice when buttons are painted; GK guide regeneration in assemble;
      `dllswap.py` list of rebuilt8 variants (with the final DLL).
28. NARROWING 2 (2026-11-17 01:35, `ENGINE_CORE1_RUN.md`): `rebuilt8-gfxprobe` (probe code only) leaves `rebuilt7g`
    at the SAME place as `rebuilt8-e1`, with byte-identical turn dumps; the random stream is still equal when
    player 1's explorer picks another plot after its first hut. So core1's code is not the first cause. Two
    readings left, to be told apart by control builds (engine agent):
    (A) the build tree is not `rebuilt7g`'s source (canonical tree changed since, or 7g was built from
        something else): control C0 = canonical + `apply_patches7g.py` only; compare its code with the installed
        `rebuilt7g` (binary, then det1 if they differ).
    (B) old code breaks a tie by something that depends on `sizeof(CvPlot)` / plot addresses (hash container
        keyed on plot pointers, address comparison): control C1 = C0 + one unused member in `CvPlot`; det1.
    If (B): the parity test cannot hold against `rebuilt7g` as built. Then the order dependence is found and made
    index-based, and parity is proven between TWO new builds: the reference (7g + that one fix) and the round-10
    DLL (same fix + five scripts). The fix is a labelled patch of its own. If (A): the round-10 scripts are
    rebased on what `rebuilt7g` really is.
    The bench stays idle until a control DLL is ready.
29. PARITY CAUSE AND FIX (2026-11-17 01:45, `R10\ENGINE_PARITY_FIX.md`): the split is an address-dependent order in
    the UNCHANGED engine: `CvUnitAI::AI_explore` walks a `stdext::hash_map<CvPlot*>` (CvReachablePlotSet) whose
    order comes from plot addresses and draws a map random number per plot; any change of `sizeof(CvPlot)` (core1
    +40 bytes, the probe too) shifts the order. Not a fault of round 10's logic. Controls C0 / C1 of decision 28
    are replaced by the agent's proof (43,944 of 43,947 shared functions of rebuilt7g and rebuilt7h have equal
    size; the 3 others are the plot-set functions) and by run P1 below. Accepted:
    - New labelled patch `R10\engine\apply_patches8det.py` (plot sets hashed by coordinates; only
      `CvReachablePlotSet.h/.cpp`). It changes the AI's tie order against rebuilt7g - a different, equally valid
      game; told to the user.
    - Parity reference from now on: `R10\engine\dll\rebuilt7h` (= rebuilt7g + det; sha1 468032d4c5ad). Round 10's
      DLL: `rebuilt8-rc3` (= 7g + det + core1 + core2 + ai + gfx, with the decision-25 hover line; sha1
      b1a184b308ac). rc1 / rc2 / e1..e3 are superseded.
    - Acceptance (replaces decision 26's first ruling): P0 rebuilt7h det1 twice identical; P1 rebuilt7h det1 with
      the option entry installed = P0 (layout no longer decides); P2 `parity8.py rebuilt8-rc3 ref=rebuilt7h`
      save / roundtrip / det1 / det2 as run A, det1 / det2 as run B. If P1 fails: next suspects in
      `ENGINE_PARITY_FIX.md` section 4, back to the engine agent.
    - The final DLL of round 10 is built once more only if the remaining tests find something; else rc3 is it.
30. P0 FAILS (2026-11-17 02:50, `ENGINE_CORE1_RUN.md` "Parity 2"): `rebuilt7h` does not always reproduce its own
    det1 game (1 of 2 pairs differs in the first processed turn: units 43 / 46); `rebuilt8-e1` varies too (1 pair);
    `rebuilt7g` was the same in 4 of 4 pairs. P1 / P2 not run. The det patch itself reads deterministic (order of
    a plot set = function of its content), so a SECOND run-varying source exists; note the bench's probe draws
    from the Soren generator only, while `AI_explore` draws from the MAP generator - a map-stream split is
    invisible to it. Rulings:
    - Next tool: a DRAW TRACE. The engine's own random log is debug- and multiplayer-only (CvRandom.cpp 55-62),
      so the engine agent builds trace variants (every draw of the two synchronised generators with its label,
      to a file, switched by an environment variable): `rebuilt7h-trace`, and `rebuilt7g-trace` as the control
      of "is 7g really stable". The bench runs each several times on det1 (2 turns) and diffs the traces: the
      first differing line names the code site.
    - BUDGET: two rounds of trace-and-fix. If the game still varies after that, parity by identical games is
      given up as the acceptance test and replaced by: the review table of `ENGINE_PARITY_FIX.md` section 2
      (nothing of round 10 draws, returns early or reorders with the option off), the passed save tests, the
      big-save digests through all AI players, and the functional tests of `ENGINE_RC1.md` on rc3. The user is
      told which of the two it was.
31. USE OF THE BENCH WHILE PARITY IS OPEN (2026-11-17 03:00): decision 26's "all later tests wait" is lifted for
    the FUNCTIONAL tests. They do not compare games, and a later determinism patch does not touch round 10's
    rules, so they run on `rebuilt8-rc3` now, with the REAL staged content through `tools\test_stage.py install
    GX GW GS GL GO GE GU GK --dll rebuilt8-rc3` (not the hand-made phase B / C copies of `ENGINE_RC1.md`).
    Block F1: C1 rules, C7 option off with tagged content, C5 save round trip with real layers, A2 old save.
    Later blocks: C4 pictures (new models, same-home pairs, tower scales), C3 / C6 AI, C2 autoplay counters,
    M1 / M4 measures. Speed (A4) and parity (A1, B1) stay with the parity question. The trace runs take
    precedence as soon as the trace DLLs exist. A final DLL built later gets a spot re-run of C1 and C5 only.
32. F1 STOPPED AT A LOAD FAULT (2026-11-17 03:10, `R10\ENGINE_RC3_RUN.md`): with all eight batches test-staged the
    game exits silently while the exe reads the GENERATED `Assets\XML\Buildings\CIV4PlotLSystem.xml` (also under
    `rebuilt7g`; with the live file in its place the staged game starts and plays). Everything else of the
    stage loads cleanly (324 improvement types, 45 complementary in 34 families). Rulings:
    - `r10-eng-probe` (author of the generator) finds the cause: offline against the probe's file that loaded,
      then prepared variants for the bench, at most 4 game runs. Fix in `make_layer_lsystem.py` /
      `layer_models.tsv`, and `tools\apply_core_patch_r10.py` only through a patch note to me.
    - Bench order: trace runs (queued) -> F1 with the LIVE plot-art file in place (rules and saves need no
      drawing) -> plot-art variants -> pictures.
33. TRACE 1 (2026-11-17 03:30, `ENGINE_CORE1_RUN.md` "Trace 1"): T3 PROVES reading (B): `rebuilt8-ctl1` (rebuilt7g +
    one unused int in CvPlot) splits from rebuilt7g at the known place (UNIT_GUIDE 8195, `T 380 fp=08d0e5d6`, the
    probe's and e1's turn-380 dumps). Control C0 has rebuilt7g's machine code: reading (A) is out. T1 / T2 did not
    run: both trace DLLs kill the game early in the XML load when the switch file is present (trace file holds the
    header and "0 draws"); without the switch `rebuilt7h-trace` plays `T 380 fp=19e5ba21` = P0's run b. So
    rebuilt7h has shown fp=19e5ba21 twice and fp=2f4ce387 once (P0 run a, the FIRST run after staging) - to be
    checked: does the first game after a DLL / XML change differ from later ones (XML cache rebuilt, another heap)?
    Engine agent: fix the trace (trace only once a game exists), rebuild both. This counts as part of round 1 of
    decision 30's budget, not as a round of its own.
34. TRACE 2 (2026-11-17 05:00, `ENGINE_CORE1_RUN.md` "Trace 2"): the version-2 trace works. EVERY build has TWO fixed
    det1 games, also the installed code: `rebuilt7g-trace` gave `T 380 fp=06fef205` twice and `fp=131694d5` once
    (plain rebuilt7g: 131694d5 in five runs; 06fef205 is the game that run B took for "the option entry changed
    the game"); `rebuilt7h-trace` 2f4ce387 (runs 1 and 4, first after a DLL change) and 19e5ba21 (runs 2, 3). All
    4,519 draws of turn 380 are identical in both games, yet units and gold differ at the start of turn 381
    (a UNIT_BRUTE of player 3, a UNIT_WARGALLEY of the native player 50; gold of players 4 and 6): the variation
    is OUTSIDE both synchronised generators and is fixed per run (no new split later in a run). Not a property
    of round 10. Rulings:
    - PARITY IS REDEFINED AS SET EQUALITY: `rebuilt8-rc3` passes if every game it plays is one of rebuilt7h's
      games, turn line for turn line (P2'): det1 15 turns three runs in a row per DLL (a first run after a
      swap included), det2 15 turns two runs per DLL, the big-save turn two runs per DLL. A third rc3 game that
      rebuilt7h does not show within two more reference runs = FAIL.
    - Round 2 of decision 30's budget, after P2' and only once: name the source (state dump at every end of
      player turn in turn 380 until both games appear; first player whose state differs; then the engine agent
      reads that code - async generator, Python's own random, time, turn slices, the bench hook itself).
      Whatever comes out is reported; no further round.
    - The det patch stays (it removes the dependence on CvPlot's size, proven by ctl1), `rebuilt7h` stays the
      reference.
35. THE USER'S WORD ON PARITY (2026-11-17 05:10): "It's okay if things aren't exactly the same as long as the spirit
    is the same." So: identical games are NOT an acceptance condition for round 10. Replaces decision 34's
    rulings and closes decision 30's budget:
    - No further hunt for the source of the two games; no round 2.
    - Parity shrinks to ONE light sanity check: det1, 15 turns, three runs each under rebuilt7h and rebuilt8-rc3;
      reported (same set of games or not), not a gate. det2, the big-save turn and run B are dropped.
    - Acceptance of the engine = the review table (`ENGINE_PARITY_FIX.md` section 2), the save tests (passed), and
      the functional tests on rc3 with the real content: rules (C1 rerun), drawing pictures, AI, autoplay
      counters, fixed-seed new game. These now have the bench first.
    - The det patch stays in rc3 (harmless, makes scouting independent of memory layout).
36. FIRST FUNCTIONAL RESULTS ON rc3 WITH THE REAL CONTENT (2026-11-17 07:30, `R10\ENGINE_RC3_RUN.md`):
    - Rules C1 19 / 19 (the 5 early failures were setup: no culture range, size-1 city). Save round trip with real
      types, old save with content staged, option off: PASS. Parity sanity: rc3's three det1 runs are rebuilt7h's
      second game, all 15 turns identical - same set. PARITY CLOSED.
    - Plot-art load fault: cause = the generic production's `Improvement` list of 59 items / 1,627 characters
      (V1 loads, V2 exits). Fix = V1's form becomes the generator's default (`r10-eng-probe`).
    - Drawing: 69 pictures; stacked improvements draw in the real game (mine + watchtower + turbine, town +
      turbine, farm + well + bee yard, mine + qanat + pumpjack, mine + solar band, boats + sea mill), fog memory,
      era change, save / main menu / reload without a crash. Coordinator's picture verdicts: WORKS; polish:
      (1) the solar band shows as one 2 x 3 block in front of the primary - it must read as panels across the
      front of the tile; (2) wooden watchtower at scale 1.5 towers over everything - about 0.8; (3) the Wind
      Turbine has a brick box at its mast, on the hill site two of them, one floating - compare with the live
      primary drawing; on water (Sea Mill stand-in) a sand base and box; (4) the Groundwater Well stand-in is an
      oil pump - misleading, needs its own model first (group D).
    - D5 (pillage of a complementary Stone Watchtower gives a Wooden Watchtower): INTENDED - a complementary
      improvement follows its `ImprovementPillage` chain exactly as a primary does; the test's expectation
      changes, not the engine. The guide says so.
    - No engine change is owed so far: rc3 stays the candidate for the final `rebuilt8`.
37. PICTURE POLISH (2026-11-17 08:05): generator default = V1's form with a length check (`out_v2` sha1
    323e9abf131e); the solar band drew one piece because its three productions shared a name (now `_SW / _S /
    _SE`); tower scales lowered; the turbine's hut and sand disc are the live base-game model. New / changed
    models by `r10-art-a` (HANDBACK section 0): solar pieces about 50 deep, `hz_impr_wind_turbine` (no disc, no
    hut), `hz_impr_offshore_turbine`, `hz_impr_groundwater_well`. TO BRING IN AFTER THE BENCH'S BLOCK F5 ENDS
    (staging must not change while a test stage is installed - `test_stage.py remove` runs the staged revert
    scripts): `layer_models.tsv` rows (drawing agent), staging copies in GX / GS (`r10-wr-xs`) and GW
    (`r10-wr-lwo`); the Wind Turbine's new model is used for the COMPLEMENTARY place and, by the optional era
    rows, for the atomic-era Windmill; the primary art define stays live. Open: site (f) lost its stacked
    windmill at the atomic era (art define drawn at the fallback spot) - picture set 2 has a test tile.
38. BLOCK F5 AND MEASURE M1 (2026-11-17 08:55, `R10\ENGINE_RC3_RUN.md`):
    - M1, London (pop 82, 36 worked land tiles, every technology, option on): production 14,771 -> 27,874
      (+88.7 %), commerce yield 4,600 -> 6,946 (+51.0 %), food unchanged; turbine on 36 tiles, Tandem park on 28
      (refused on 6 Hybrid Forests and 2 Wildlife Sanctuaries; the 9 Vertical Farms take it, as the user ruled).
      Above the +50 % line of decision 24, so the PREPARED CUT applies: Tandem-Cell Solar Park 0 / 26 / 20 when
      built, 0 / 30 / 26 with every technology (rungs 1 and 2 unchanged). Honest arithmetic: the cut removes
      4 x 28 = 112 of 1,220 added base production, so London still gains about +81 %. Told to the user with the
      figure and one alternative (ladder flattened to about twice a turbine: about +58 %); THEIR CALL, the
      numbers sit in one table and can change until the install.
    - C6: the AI uses the feature by itself (0 -> 130 stacked improvements on AI land in 80 turns; Watermill,
      Shelterbelt, Windmill, Wayside Inn, Terraces, Bee Yard), mean turn 3.39 s. **THE GAME ENDED SILENTLY IN TURN
      821** (no box, no dump). BLOCKER until explained: bench reruns the fixed-seed game with a memory log and
      autosaves; engine agent reads.
    - C3: E10 (one tile changed layers more than twice: a Fort built, removed, then Pasture + Shelterbelt) and
      VALID (40 off-by-one yield mismatches on tiles WITHOUT complementaries) and C2's R9b (plot-group hash
      cached 0 against recount, no layers in the game): to the engine agent - validator fault or engine fault,
      with proof. `GC.getMAX_CIV_PLAYERS` does not exist in this DLL: scenarios use `getMAX_PC_PLAYERS`.
    - Models and the generator's new file come into the batches only after the bench's rerun block (decision 37).
39. F5 FINDINGS RULED, F7 (2026-11-17 09:25; `R10\ENGINE_RC3_FINDINGS.md`, `ENGINE_RC3_RUN.md` "F7"):
    - VALID yield lines = a stale golden-age +1 in the UNCHANGED engine (outer ring beyond a city's current radius
      is not refreshed when a golden age ends); R9b = the plot-group hash lags after a city founding in the
      unchanged engine (costs a recount only). Both pre-existing, both now notes in the scenarios. They join the
      list of old faults for separate labelled patches AFTER round 10 is installed (with the sea-worker routine,
      the two older bugs and the option 86 / 87 question) - not part of `rebuilt8`.
    - E10: the test was wrong (three forward changes are no oscillation); fixed in the scenario.
    - The silent exit in turn 821 did NOT come back in two reruns with a crash catcher and memory log (both
      reached turn 839; memory flat: virtual size 2.8 GB, largest free block 1.2 GB; 0 proxy pointers). The
      original game state is gone (two-games effect, no save). Ruling: not a gate by itself, but not forgotten:
      every further bench game of round 10 runs with the catcher (`R10\engine\rc3run\memwatch.py`) attached, and
      a SOAK is added before the install: 300 turns of the fixed-seed Industrial game with the final content.
      A second silent exit, with or without a dump, stops the install.
    - Staging is released: models and rows of decision 37 come in now, with the prepared cut of the Tandem park
      (decision 38). Then picture set 2 and the soak.

40. **F8 ruled (2026-11-17, main): the drawing crash has a cause, the install stays stopped until F9 proves it.**
    - CAUSE (bench, three dumps at `Civ4BeyondSword.exe+0x545cc7`, null read +0x2c): a plot-art ArtRef WITHOUT a
      `KFM:` line on an improvement whose ART DEFINE has a KFM. The exe makes the animation object from the ArtRef
      and uses it because the art define says "animated". Types hit: MODERN_WINDMILL, SEA_MILL, GROUNDWATER_WELL
      (decision 37 models), ARCHEOLOGICAL_SITE, FOSSIL_DIG_SITE (decision 27 models, already in V1), and the
      atomic-era row of WINDMILL. Our own HZ types (art define `<KFM/>`) draw static models without a fault.
    - RULE (new, checked by the generator, both directions reported): **an ArtRef has a KFM if and only if the
      improvement's art define has one.** A mismatch on a type we rewrite is an ERROR and stops the generation.
    - FIX: the five live types keep their new static models; their ART DEFINES change with them (NIF = the new
      model, KFM empty, fScale 1). The generator writes the list (`R10\engine\gfx\artdefine_overrides.tsv`), the
      tools apply and revert it (module override if the loader replaces a core art define by type, else a core
      patch with a kept copy). Proof wanted from the game: the art info's KFM reads empty for all five.
    - WINDMILL: the era split is dropped (it never took effect: in the atomic era both test windmills fell back to
      the art define's model at the tile centre). One row, the live stone mill with its live KFM, every era - as in
      the game today. The turbine look belongs to the Modern Windmill only.
    - SOAK: turn-956 access violation = the second silent exit, so the install is stopped (decision 39). The cause
      above probably explains it and the turn-821 exit (the AI builds dig sites and stacks windmills; `soak_last50`
      shows MINE + WINDMILL on AI land), NOT PROVEN. Proof = F9a: reload `soak_t940` on the UNCHANGED staging,
      watcher without debugger, read the game's own dump: the same address proves it. Then F9b after the fix:
      the same save played on to turn 1040 without an exit.
    - TURN TIME 2.84 s -> 9.42 s over 216 turns: the game grew too (units 1,245 -> 1,486 in the last 34 turns
      alone), so no verdict. F9b adds a control: the same fixed-seed game, content staged, option OFF, to turn 956;
      compare the last 50 turns and the unit / city counts.
    - C3: E10 on (47,21) is the AI's own fort removed and replaced - a primary-only event, test to be narrowed to
      tiles that held a complementary. The 32 unclassified VALID lines (cached = recount + 1 around AI cities) are
      OPEN: engine agent to classify from the logs (old stale cache, or ours).
    - D4a (fog memory) failed by setup only (site d stays in sight of the new sites); scenario to be fixed.
    - D5 confirmed in the game: Stone -> Wooden Watchtower -> empty.

41. **Picture set 2 verdicts (2026-11-17, main; frames `bench\out\rc3_gfx7\shots`).**
    - SOLAR BAND: FAILS again. One 2x4 block per tile (l, m, p the S piece, o the SE piece), although the log lists
      the three leaves `_SW / _S / _SE`. Three productions for one improvement do not all draw. New approach: ONE
      merged model per band type in tile coordinates (`hz_impr_<type>_band.nif`, the three pieces side by side
      across the tile front, origin = tile centre, translate 0,0, no rotation) - r10-art-a builds, r10-eng-probe
      points the rows at it. The look wanted is the user's "blanketed": an unbroken band over the whole front.
    - Accepted as they are: same-home pair Inn + Broadcast Mast (s), Airborne Wind (q), Carbon Capture (v), the top
      rung's raised panels with inverter (o). Town + solar (p) overlaps the town's front houses: accepted.
    - Not judged (G1 showed live art): new turbine, offshore turbine, well, dig sites - F9b.

42. **F9a ruled (2026-11-17, main): no proof by reproduction; the gate is a clean full soak on the fixed staging.**
    - The reload of `soak_t940` played turns 941-970 without the drawing fault (no faulty type came into the active
      player's sight: 33 Windmills with the live Industrial model, one Fossil Dig Site on player 3's land) and ended
      in turn 971 at 11:08:07 with EXIT CODE 1, no dump - not the fault's signature (0xC0000005 + dump). Try 1 ended
      the same way while idle at 10:32. Code 1 = a kill or a window close from outside is possible: the user was at
      the PC and photographed this game at 11:02 and 11:04 (asked whether they closed it); r10-tools ran dry
      `assemble.py` / `integrate.py gather` in those minutes (asked what those touch). Until answered: unexplained,
      but NOT counted as a silent exit of the engine.
    - The turn-956 exit keeps its reading "probably the KFM fault" (same signature as the picture crash under the
      debugger: 0xC0000005, no dump), unproven.
    - F9b gate, on the fixed staging, debugger watcher dumping on first-chance access violations: (1) pictures with
      all sites incl. dig sites and the new models; (2) a FRESH 300-turn soak of the fixed-seed game; (3) the
      option-OFF control to the same turn for turn time. A clean (2) releases the install; any exit with a dump is
      read before anything else. NO pack tool (assemble / integrate / gather / validators that write) may run while
      a bench game runs - agents were told.
    - Bench lesson: a loaded save drops autoplay (set it again at each player-0 turn); `ab.py` defaults to
      `killhuman=1`.
    - C3's 32 yield lines CLOSED (engine agent, `ENGINE_RC3_FINDINGS.md` 6-7): none of the tiles ever held a
      complementary (the game has two placements, neither among them), and round 10 changes a yield only where one
      is present. Unchanged-engine stale caches: a bonus going obsolete does not refresh the tile yield (CvTeam.cpp
      5190-5222 vs CvPlot.cpp 7150-7157), and player-wide changes reach only the current radius. Joins the list of
      old faults for patches after round 10. The per-turn validator run that would name the source per tile is NOT
      run for round 10. Classifier and E10 narrowed in `ai\strata_ai_tests.py`; C3 is expected to pass 5 of 5.
    - Side job DONE 11:3x (batch XB, `tools\gen_xb.py`, remove `integrate.py remove XB`): 750 Horizons great-person names have no `_PEDIA` text, the birth popup
      shows the raw key. r10-tools generates the texts from the `gp_names_*.tsv` rows and installs them as a
      text-only update when no stage is installed.

43. **F9b part 1 ruled (2026-11-17 12:00, main; frames `bench\out\rc3_gfx8\shots`): the drawing fix holds on camera.**
    - Fixed staging (plot-art 1,060,044 bytes, sha1 476f9f077f42; module file `Horizons_GX_ArtOverrides_...`) loads;
      picture run 3 ok 30 / fail 0, 146 pictures, no dump, both dig sites and all five overridden types drawn; the
      five override art defines read "new model, no KFM" on the staged files; C3 ok 5 / fail 0; the Bao Zheng bio
      text resolves in the game.
    - SOLAR BAND ACCEPTED (l, m, p seen by main): one unbroken 6 x 4 field of panels across the tile front.
      Wind turbine at the farm's NE corner accepted (static blades, known).
    - The goal + `art:` construct WORKS in a proxy plot: Shelterbelt, Terraces, Floating Solar draw all three
      pieces. Hedgerows shows dark specks only: its stand-in model is unsuitable -> model group D.
    - Archaeological site on a farm (w): model not visible, the farmhouse stands at its home. Open, cosmetic: judge
      on another primary, then move the home or the model.
    - Windmill in the atomic era moves to the tile centre (lone and stacked) although our row has no era list. The
      LIVE file carries the same split (stone to industrial, `WindMill_mod` from atomic, whose KFM differs from the
      art define's `WindMill.kfm`), so the fallback is the base mod's own behaviour. Not ours, cosmetic, on the
      list for later.
    - Exit code 1 = bench.py closing the game (both part-1 games). The F9a "code 1" exits are asked about; most
      likely the bench's own timeout, not an outside kill.
    - Scenario: picture names must not differ by case only (d1_a / d1_A overwrote each other on Windows).
    - Part 2 started 12:00: fresh 300-turn soak (debugger watcher), then the option-OFF control.

44. **F9b part 2 ruled (2026-11-17 14:35, main): the crash gate is passed; two things hold the install.**
    - SOAK CLEAN: 300 turns (T 740-1039) on the fixed staging with the debugger watcher, no access violation, no
      dump; 751 complementaries on AI land, 234 proxies alive, 3.0 GB virtual with 1,058 MB largest free block.
      The option-OFF control also ran 300 turns clean. The drawing fault of decision 40 is taken as the cause of
      the earlier exits (turn 821, turn 956); decision 39's stop is lifted for crashes.
    - HOLD 1, TURN TIME: under the debugger ON is 22 % slower at equal size (13.64 s against 11.14 s, T 890-939)
      and 70 % slower early (5.15 s against 3.03 s, T 740-789). The user cares about turn time, so no install on
      this number. F10 (bench): the same A/B WITHOUT the debugger (fresh game ON OFF ON OFF, 60 turns; t890 saves,
      25 turns). Engine agent: source list of per-turn costs with the option ON, cheapest fixes, a profile brief.
    - HOLD 2, YIELD CACHE ON LAYERED TILES: the end validator names 3 plots with a complementary ((29,20), (64,40)
      Qanat alone; (71,43) Terraces + Qanat). Engine agent to say whether it is ours. The other 48 plots hold no
      complementary (cache 3 food / 3 commerce short on bare tiles: new pattern, to be classified).
    - The ON game ended much larger than the control (71 cities / population 1,281 against 45 / 873). One game
      each, two possible games per build: no balance verdict from it, but noted for M4 / the megacity re-measure.
    - The F9a exits (10:32:44, 11:08:07) were NOT the bench's timeout: they came from outside. r10-tools asked
      whether any pack tool can end a running game (rule wanted: no tool ends a game it did not start).

45. **The user's word on decision 44's holds (2026-11-17 ~14:45).** "It seems intuitive and fine that stacked
    improvements should lead to faster growth. I'm not sure about the exits, I don't think it was me but I can
    report crashes when we start actual playtesting. We probably don't need another full probe just for performance
    at this point. Things will go slower if more improvements are built."
    - HOLD 1 (turn time) LIFTED. F10 cancelled mid-run; the engine agent's cost analysis dropped. The +22 % figure
      (debugger, equal size) goes into the guide as a note, nothing more.
    - The larger ON game (71 cities against 45) is accepted as the feature's intent.
    - The two F9a exits: not the user (as far as they know); left to real playtesting. Bench gets ten minutes of
      reading on `ab.py`, no runs.
    - HOLD 2 (three layered tiles with a wrong cached yield) STAYS until the engine agent's verdict: a yield fault
      is a rules fault.
    - Before playtesting: `bench.py finish()` must only end games the bench launched (it force-closed every Civ4).
    - Next: Stage 5, the real install, announced to the user and confirmed, game closed.

46. **HOLD 2 lifted (2026-11-17 14:50, main; `ENGINE_RC3_FINDINGS.md` section 8).** None of the soak's 51 mismatch
    plots is a round-10 fault. All are owned land OUTSIDE every city's workable radius; player-wide yield terms
    (golden age, civic / trait terrain yields) refresh only tiles inside a radius (CvPlayer.cpp 4311-4313 ->
    CvCity.cpp 1603-1606), in the unchanged engine too. The three Qanat plots are the same case (the Qanat yields
    nothing; bare neighbours show the same numbers). A player sees only an out-of-date hover yield on unworkable
    tiles; city totals are never wrong. Joins the old-fault list (fix after round 10: player-wide refresh over all
    owned plots; changes what the AI reads, so its own labelled patch).
    - **`rebuilt8-rc3` IS THE FINAL `rebuilt8`** (sha1 b1a184b308ac): no engine change is owed.
    - Stage 5 waits only for the bench's restore + `finish()` fix and the user's go.

47. **STAGE 5 DONE (2026-11-17, main).** The user's go ("Let's do it!") ~14:55; install by r10-tools verified 15:15:47
    (`check --deep` exit 0, 4,686 files; `rebuilt8` in use; 84 files; remove command unchanged). Installed-state
    checks S5 by the bench: load clean in four games, option ON in a fresh game, C1 19/19, C3 5/5, 16 pictures, 60
    turns without an exit (110 complementaries on AI land at turn 800; mean turn 3.21 s WITHOUT the debugger - the
    soak's 5.15 s for the same turns was debugger cost). Mouse hover / click NOT seen (the mouse server was refused:
    the game window was not in front). Catalogue published as version 2 of the same link. Owed: the help-text dump
    for the catalogue, the open items of UPDATE 12 in the `strata-round` memory note. ROUND 10 IS OPEN FOR PLAY.
