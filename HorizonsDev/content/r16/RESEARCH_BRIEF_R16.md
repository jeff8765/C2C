# Round 16 "Sunward" - research briefs (Stage 1, read only)

Two agents, one paper each, in `R16\research\`. Read `R16\AGENT_RULES_R16.md` and `R16\DECISIONS_R16.md` first.
Each answer: the fact, the file + function / line (or XML Type) it rests on, and one line "so for round 16:".
Tables where a table fits. Write the paper as you go. Your own scratch files: `R16\research\_work_<your name>`.

---

## `r16-eng` -> `R16\research\ENGINE_SWARM.md` (mechanisms)

Source to read: the `rebuilt18` tree (place in `HZ\content\r14\ENGINE_R18.md`), the live Python under
`<mod>\Assets\Python\Contrib\Hz*.py`, and the earlier rounds' research papers before you re-derive anything:
`HZ\content\r12\research\ENGINE_MAP_EARTH.md`, `ENGINE_MAP_EARTHAI.md`, `HZ\content\r12\engine\ENGINE_BUILD_R15.md`,
`HZ\content\r13\research\ENGINE_MAP_CLIMATE.md`, `HZ\content\r15\PYTHON_SPEC_R15.md`, round 10's guide
(`HZ\content\ROUND10_GUIDE.md`: several improvements per plot). Memory notes: `worldwright-round.md`,
`strata-round.md`, `long-voyages-round.md`, `c2c-megacity-engine-facts.md`, `c2c-merge-entry-losses.md`,
`c2c-outcome-mission-python.md`, `c2c-event-authoring-gotchas.md`.

E1. **A visible thing on a plot next to the Sun** - every way the installed engine offers, with what each costs
    and what removal of the round does to a save: (a) an improvement laid by a work unit's build (how round 12's
    map works are hooked: `mapWorkCompleted`, the caps read from defines, the "works slot"); (b) a feature set by
    Python (round 12's Sol stage features: how they are swapped, redraw cost per plot, what a feature needs in
    XML to be legal on `TERRAIN_INNER_SOLAR_SYSTEM`); (c) round 10's second / third improvement layer; (d) a
    bonus; (e) anything else. Which of them survive on a plot that ALSO holds an ordinary improvement or lies in
    a city's work radius?
E2. **A visible change ON the Sun's own plots** (`TERRAIN_SUN`, impassable): can Python set a feature there; can
    the terrain type be swapped at run time (round 13 swaps terrain: cost per plot, `recalculateAreas`, unit
    rules) and what would a second "veiled Sun" terrain need; anything in the exe / art defines that forbids it.
E3. **Who lays a field.** Live units that can enter `TERRAIN_INNER_SOLAR_SYSTEM` and carry builds (the two P2K
    units that list `BUILD_DYSON_SPHERE`, the pack's space work units), where they are trained, at which
    technologies. Can a build be done on a plot nobody owns, on a plot a rival owns, on a plot outside every
    city radius (`CvPlot::canBuild`, `CvUnit::canBuild`, `CvPlayer::canBuild`)? Who owns the improvement
    afterwards and how can Python know who LAID it (the build-finished event's arguments)?
E4. **The worker AI.** Would AI work units lay an improvement near the Sun by themselves if it has yields, or
    only inside a city's radius, or never in space (AI of space work units; round 12's finding that the AI never
    trains or uses action units; decision A5 / A6 there)? State plainly whether rivals need the scripted route
    of round 15 (`HzVoyages.py`: how its AI launch is driven, what it charges the AI).
E5. **Limited places.** Counting fields per player cheaply; a cap per player and world-wide enforced so that the
    build button is refused BEFORE the work starts (round 12's caps: how).
E6. **Mass.** Ways to make a field need mass from Mercury / asteroids: a bonus count, a consumed unit
    (`bKill` builds, cargo), a per-field Python charge against a ledger. What "working Mercury down" could be on
    the map (improvement upgrade ladder, a feature stage, terrain swap) under rule 11.
E7. **The beam.** How a per-player dial (four or five uses, in steps) becomes yields that survive a
    recalculation: marker buildings by level in the capital (round 15's stage markers, round 11's ledger: how
    granted and swapped, cost), limits (how many levels are sane). How round 15's flight time and round 12's
    Sol stages could be sped up FROM ANOTHER MODULE without editing their files (a hook, a table they read, a
    rule that can be replaced the way round 15 replaced `HzCrescendo._RULES`), or what the smallest clean hook
    would be if none exists.
E8. **The player's choice in the save.** How earlier rounds store a human's setting and take a click in a
    screen (round 13's climate question, round 12's work switches, the governor): the mechanism, where it lives
    in the save, what a recalculation or the round's removal does.
E9. **The History screen.** `HzHistory.registerTab` and the drawing kit: what the Voyages tab uses; can a tab
    hold clickable controls (dials, buttons) and get the click; cost while closed.
E10. **The victory gate.** `BUILDING_DYSON_SWARM_COORDINATOR` and `VICTORY_DYSON_SWARM` as live: every way to
    make the Coordinator need a finished swarm from round 16's own files (a marker building as an in-city
    prerequisite via a merge entry - which tags a sparse merge entry loses; a Python `canConstruct` path and its
    cost per call; replacing the building by the pack's own), with what removal does; how round 8 lists the
    swarm among the destinies (`HzCrescendoData.EXTRA_DESTINIES`) and the Mastery limitation.
E11. **Risks**: anything in the above that can crash, desync or lose a save, and what the bench must prove.

---

## `r16-census` -> `R16\research\CENSUS_SWARM.md` (what is live, the map, pace)

Tools you may reuse read-only: `HZ\tools\hz_r15.py` (registry), `HZ\tools\view_dump.py`, the census scripts of
`HZ\content\r14\research`, `HZ\engine\savetools` (reading a save COPY), the weave of `HZ\final\weave`.

C1. **The live swarm road, complete.** Every live (not dead) building, wonder, project, unit, technology, event,
    civic and text whose subject is the Dyson swarm / sphere, the Matrioshka brain, star lifting, statites,
    solar collectors in solar orbit: Type, file, technology + column, cost, prerequisites (buildings, counts,
    population), effects in numbers, who can build it and where (map category). Include the `<!--
    endgame-redesign -->` edits, round 8's batch DS (13 items), `TECH_HZ_SWARM_ORCHESTRATION`,
    `BUILDING_HZ_DYSON_TREE_GROVE`, the dead `IMPROVEMENT_DYSON_SPHERE` + `BUILD_DYSON_SPHERE` and the units
    that list that build. One table; mark dead content dead.
C2. **Pace of the road today.** Real costs at Normal and at the player's speed (read it from the newest save
    COPY): technologies in beakers (iCost x TECH_COST_MODIFIER x era percent x speed), the buildings in hammers;
    what a strong late empire makes per turn (use the figures of earlier benches / the space-production notes,
    say which); turns from Astroengineering to the Coordinator and to `TECH_KARDASHEV_ASCENSION`. Recommend a
    capstone cost with the arithmetic (decision 2.7).
C3. **The Sun and Mercury on the map.** From `<mod>\PrivateMaps\C2C_Sol.py` (v4), computed offline for every
    world size the script offers (Giant = what the player plays): the number of `TERRAIN_SUN` plots, of plots at
    distance 1 and at distance 2 from the disc (the "ring"), their terrain, how far the ring is from Mercury,
    Venus, the edge; Mercury's plots and terrain; the asteroid plots one can build on. What can be founded or
    improved on each of these terrains today (`bFound`, live improvements valid there, live features). A small
    picture of the Giant layout around the Sun (PNG from your own script) helps the designer.
C4. **The player's game.** Newest save (work on a copy in `R16\research\save_copy_r16\`): which map script and
    size, the turn, the technology frontier (column), whether the map HAS `TERRAIN_SUN` plots and how many, who
    owns plots near the Sun (nobody, presumably). Is the save a Mastery game.
C5. **Free names and codes.** Two-letter batch codes free in every round's registry (NC is reserved); the
    names already taken that this round would naturally want (swarm, statite, soletta, sunshade, Mercury mass
    driver, laser sail, collector ...), with their Types, so that the designer does not collide.
C6. **Real anchors** (short, each with its source): Dyson 1960; statites (Forward); the Mercury-dismantling
    estimates; solettas / orbital mirrors for Mars; a Venus sunshade; laser-driven light sails; power beaming;
    what share of sunlight realistic early swarms intercept. Fetch pages yourself; status as the sources give it.
