# A bigger stage for the Sun - feasibility brief (coordinator, 2026-12-08)

For `r16-eng`. A STUDY, nothing is built or installed. Output: `R16\research\MAP_GROW_R16.md`. End your turn
with a report of at most ten lines; no messages. Rules: `R16\AGENT_RULES_R16.md` as before (you do not start
the game; the player's saves are read only through COPIES - one is in `R16\research\save_copy_r16`).

## What the player said (2026-12-08, their words)

After round 16 was installed I told them the Sun's corner of the map is cramped for the new endgame (Sun 109
plots, 7 plots from the west edge, belt 1 plot west, cislunar space 2 plots east, ring only 2 deep = 104
places; `R16\research\CENSUS_SWARM.md` C3, C4 and the two census pictures) and that a larger Sun would cost
Earth room. Their answer: "I'd like to keep the earth as is, so I can keep playing my current game, but it
might be feasible to make the map significantly bigger to give the sun more space depending on how memory
look".

So the wish is: Earth untouched, the CURRENT GAME goes on (Giant C2C_Sol 164 x 164, Large Earth, Snail, turn
1,887, 59 cities, 2,134 units, engine rebuilt18, packed saves), and the map gets MORE PLOTS so that the Sun can
be larger with a deeper, cleaner ring. A map script only shapes new games, so for the running game this means
converting the save onto a larger grid. Whether that can be done safely is the question.

## Questions

G1. **How a save holds the map** (engine source `C:\Users\jeffr\HorizonsStore\engine\c2cbuild18\Sources`, the
    save tools `HZ\engine\savetools`): where grid width / height live, how plots are written (order, by index
    or with coordinates), and EVERY saved structure that refers to a plot - list each with file and line and
    say whether it stores (x, y), a plot index (y * width + x), a pointer rebuilt on load, or an id that does
    not depend on the grid (areas, plot groups, cities' worked plots, units and their missions, selection
    groups, paths, signs, starting plots, culture / visibility arrays, the viewport and minimap, landmarks,
    property solvers, round 10's layers, anything of C2C's own).
G2. **Our own Python data** that stores coordinates or plot indices: every Horizons module (HzAtlas,
    HzTapestry, HzGrandeur, HzHistory, Earthworks of round 12, Deep Time of round 13, voyages of round 15,
    HzSunward) and the core BUG / C2C script data (signs, event data, StoredData): list what is stored and how.
G3. **The two shapes.** (a) A strip of new columns on the EAST (or new rows north / south): every (x, y) stays
    valid, only indices change - then the Sun would have to move into the new room or the room is on the wrong
    side. (b) A strip on the WEST, where the Sun is: every x shifts by the strip's width. For each: what has to
    be rewritten, and can it be done (i) inside the engine as a one-time conversion when such a save is loaded
    (a new engine build with a "grow" switch: read the old grid, place each old plot at its new place, create
    the new plots as plain space, rebuild areas / plot groups / visibility), or (ii) offline on the save file
    with the save tools, or (iii) not at all? Which is the least risky, and what could go wrong that no test
    would catch quickly? Is a non-square grid (for example 188 x 164) allowed everywhere (map script helpers,
    viewports, minimap, our tools, the tab's chart)?
G4. **Memory, from what is already measured** (no game runs by you): the bench measured the player's save copy
    at 1,617 MB peak private memory on 164 x 164 (`R16\BENCH_R16.md` W7); memory notes `sol-map-size-limit.md`
    (an older map version: 200 x 200 ran at 3.0 GB, 216 x 216 crashed the exe), `c2c-performance-findings.md`,
    `turn-profile-new-game.md`, `save-compaction-rebuilt9.md`. From the source: what does one more plot cost in
    memory (CvPlot and its per-team / per-player arrays with 24+ players, the plot's graphics, pathfinding
    nodes, culture arrays)? Estimate the cost of +12, +24, +36 columns and of a whole-map growth to 188 x 188,
    and say what the bench must measure to make the estimate a fact (which runs, which counters).
G5. **After the grid has grown: who draws the new room?** By Python in the running game (terrain and features
    set on the new plots as rounds 12 and 13 do; the old Sun plots turned into space if the Sun moves; rule 11:
    no city plot or its 8 neighbours is ever written) - what of `PrivateMaps\C2C_Sol.py` v4 (SolGeometry) can
    be reused so that a NEW game made by a revised script and the converted game end with the same Sun corner?
    What must round 16's module re-read afterwards (its record is not active in the player's game yet)?
G6. **The plain half:** for NEW games only, what the map script needs for a larger grid with the same Earth
    (grid sizes table, the layout "from the outside in", `EARTH_OPTIONS`), and what Sun radius / ring depth /
    place count each choice gives on Giant with Large Earth (reuse `_work_census\sol_geo.py`).

## Verdict wanted

One of: FEASIBLE (which shape, which method, how many agent-days, what proves it: a converted COPY of the
player's save that loads, plays 20 turns identically in every Earth-side number, saves and reloads), FEASIBLE
FOR NEW GAMES ONLY, or NOT WORTH IT - with the three biggest risks named. Facts with file and line; mark
everything you did not verify as UNVERIFIED.
