# Round 16 "Sunward" - standing decisions (coordinator)

The only place where the coordinator answers questions. Newest at the end. `HZ` = `<mod>\HorizonsDev`,
`R16` = `HZ\content\r16`.

## 0. The order (2026-12-07)

Asked for ideas, the player picked one: "The visible Dyson Swarm idea seems really cool, especially if we could
integrate it with gameplay somehow". Shown the six-part proposal below, they answered: **"That sounds great!
Let's do it!"** The name "Sunward", the round number and every number are the coordinator's choices.

## 1. Shape (what the player was shown and said yes to)

Today the swarm is city buildings only (`BUILDING_SOLAR_DYSON_SPHERE`, `BUILDING_SWARM_COLLECTOR`,
`BUILDING_SWARM_RELAY`, `BUILDING_DYSON_SWARM_COORDINATOR` = the victory, round 8's batch DS on the road to it);
nothing shows on the map. On the Sol map the Sun is an impassable disc of `TERRAIN_SUN` plots ringed by
`TERRAIN_INNER_SOLAR_SYSTEM`. An old `IMPROVEMENT_DYSON_SPHERE` / `BUILD_DYSON_SPHERE` survives from the removed
interstellar content, valid only on star terrains the Sol map does not have.

| part | what |
|---|---|
| I. The Fields | space cities train a work unit that lays collector fields on the plots ringing the Sun; each field is visible; at thresholds the whole Sun changes its look in stages (scattered glitter, arcs, rings, a shell with the Sun dimmed behind it) |
| II. Mass | fields need mass, mined from Mercury and the asteroids; Mercury is visibly worked down; the PLAYER chooses the plots; a city plot and its eight neighbours are never taken (rule 11) |
| III. The Beam | a player's share of the swarm gives a beam budget that the player splits between uses: research (what the swarm does today), industry in space cities, laser sails that shorten round 15's flights, mirrors that speed round 12's Mars / Venus stages; a sunshade for Earth's climate is only a reserved hook (Anthropocene, later round) |
| IV. Victory | the Coordinator needs a finished swarm, not only hammers: the win is something the player watched go up |
| V. Rivals | rivals add fields too (by script, as their starships in round 15, unless research shows the worker AI does it by itself); share of fields = share of power; the places around the Sun are limited, so it is a race. No pillaging or capture of fields in this version |
| VI. Screen and stories | a Swarm tab in the History screen (a chart of the Sun, each empire's share, the beam dials) and a dozen or so stories |

## 2. Limits

1. Its OWN install unit, removable with one command (rule 10 of `AGENT_RULES_R16.md`).
2. Engine: none wished. An engine build only if Stage 1 proves that a part cannot be had otherwise, and then as
   a separate, separately removable step.
3. Works in a RUNNING game and in a new one, on the C2C_Sol map (v4). On a map without a Sun the round does no
   harm and the swarm stays what it is today. No map script change unless Stage 1 shows a need.
4. Look first: nothing is written in volume before the picture probe (`R16\LOOK_BRIEF_R16.md`) says what
   draws around and on the Sun.
5. Effects reach cities through marker buildings with XML effects (the proven way; Python-written city values
   are lost on a recalculation).
6. Turn cost: all players together at most 20 ms per turn; a map change costs what it costs only on the turn it
   happens; the tab costs nothing while closed. Memory: a few models, not hundreds.
7. Pace is a design duty: the whole road (first field to finished swarm to the capstone technology) must fit
   in the turns a late game is still played. The known fault of the July 2026 capstone
   (`TECH_KARDASHEV_ASCENSION`, iCost 6,000,000 = 180 M beakers at Normal, never retuned) belongs to this round.
8. Technologies: as few as the design needs (0-6), woven into the tree if any (existing technologies must come
   to depend on them); buildings and wonders only where the system needs them. This is a systems round, not a
   volume round.
9. Usage: about a dozen agents in all. New agents: `fable` for the design, `opus` for everything else.

## 3. Order of work

Stage 1 (now, in parallel): `r16-eng` (mechanisms in the engine and the earlier rounds' Python),
`r16-census` (the live swarm road, the Sun and Mercury on the map, pace), `r16-look` (probe models + the
picture probe in the real game; the game's only owner in Stage 1) -> design (`r16-design`: guide version 0,
content plan, Python specification, batch registry) -> coordinator accepts -> tools Stage A -> authors, Python,
models -> reviewers -> painters -> Stage B (assembly, sandbox proof) -> bench -> install -> catalogue, smoke
steps, guide.

## 4. The game's owner

Stage 1: `r16-look` and nobody else. Foreground picture sessions need no asking (the player, 2026-12-07: "you
don't need my permission, if you do one while I'm using the machine I'll just tell you to stop"). The owner
writes a RUN STARTED / RESTORED line for every run into its paper, never closes a game that is not its own, and
leaves the state clean whenever it ends its turn.

## 5. `r16-eng` reported (2026-12-07 evening): `research\ENGINE_SWARM.md` is accepted as the mechanism paper

What it settles (its section 0 and the "so for round 16" lines bind the design unless the picture probe
contradicts them): a field is an IMPROVEMENT laid by a work unit (`bOutsideBorders`, complementary layer with its
own land-use mark = one field per ring plot); the Sun's stage looks are FEATURES set by Python on `TERRAIN_SUN`
plots (each `bImpassable 1`); NO new terrain anywhere (a terrain is the one carrier that makes a save unloadable
after removal); rivals by a scripted pulse as in round 15, constants tried on the bench from the first run;
the layer of a field is read from `unitBuildImprovement(bFinished)`; flights are shortened in round 15's own
ledger entries, round 12's Sol stages by a bonus row appended to its table per session; the victory gate is a
new building of round 16 that carries its own victory threshold.

## 6. Its four questions, answered

1. **"Finished swarm"** is a state of the WORLD's swarm (the Sun's look is one thing everybody sees): the last
   stage is reached when the places around the Sun are (nearly) all taken, by anyone. The victory building
   then asks, in addition, that its builder holds the LEADING share and at least a floor the design sets
   (a human alone in space simply fills the ring). The design gives the numbers.
2. **Fields do not claim their plot.** No culture from fields, no change to space borders. The risk the paper
   names (anybody may pillage a field on an unowned plot without war) is closed by making a field impossible
   to pillage or to build over (`bPermanent`, if the engine honours it for the layer a field lies in - the
   designer checks `CvUnit::canPillage` / `CvPlot::canBuild` in the rebuilt18 source; if it does not, the
   design says what does). This is the "no pillaging in this version" the player was told.
3. **Mass gates TRAINING.** A field is laid by a consumed unit (one unit, one field, `bKill`): the shipment of
   collectors. Its training is gated by a marker that Python grants from the player's mass ledger, fed by the
   quarries the player chose on Mercury and the asteroids.
4. **No block in the core `CvGameUtils.py`, no `BUILD_BONUS_` names.** Places are limited by the map (one
   field per ring plot); any per-player limit sits at training time.

## 7. `r16-census` reported (2026-12-07 evening): `research\CENSUS_SWARM.md` is accepted

Numbers the design stands on: on the player's map (Giant, Large Earth option) the Sun covers 109 plots, the
ring holds 48 plots at distance 1 and 104 within distance 2 (default Earth size: 120); the player's game is
Giant Sol, SNAIL speed, a Mastery game with all 15 victories on, turn 1,887, column 32 of 188.

1. **The capstone is retuned by this round.** The player's own design of July 2026 was "the victory technology
   is about 20 turns of the full swarm"; the 6,000,000 iCost missed that by a costing mistake (1,080 M research
   at Snail). Starting point: the census's 560,000 (three times the column before it). The DESIGN sets the
   final figure together with the beam's research numbers so that the capstone is 20-30 turns for an empire
   holding most of a finished swarm with the beam on research - and says how the change is made from round
   16's own files and undone by removal.
2. **The Coordinator's hammers** (160,000 in XML): the design decides, counting the field units as the main
   cost of the road now; the whole road is judged, not one item.
3. **Batch codes:** the designer takes its codes from the census's free list (SW SU ST MF DY first); NC stays
   reserved.
4. The census's open point "a rocky volcano on one ring plot": ignore (map generator noise); a field place is
   any ring plot whose terrain and features allow the improvement - the count is taken from the real map at run
   time, never hard-coded.

## 8. `r16-look` reported (2026-12-07 night): `LOOK_R16.md` is accepted; Stage 1 is DONE

Seen in the real game (77 pictures, sheet `look\SHEET_LOOK_R16.png`; state restored, fingerprint = reference):
nothing is hidden at the Sun or on Mercury in any material kind; a dark translucent veil on every Sun plot dims
the whole Sun at every zoom; ONE big model centred on the Sun is clean up to zoom 0.6 but is dropped or cut by
the far view; a terrain swap redraws at once but changes the plot's rules.

1. **A field = rules by an improvement, look by a feature.** The improvement (decision 5) carries the rules and
   is what the unit builds; when a field is finished, round 16's Python sets a FEATURE on the same plot that
   carries the model (films laid along the Sun's circle: orientation by the plot's angle from the Sun's centre,
   as varieties). The improvement's own art is as plain as the engine allows. Reason: Python-set features with
   models are what the probe proved on these plots; layered improvements have a drawing history (round 10).
   A ring plot that already holds another feature is not a place.
2. **The stages are made of plot pieces**: the fields themselves, growing denser by stage (varieties), and for
   the last stages a veil feature on every Sun plot (`bImpassable 1`), darker by stage. Films brighter and
   larger than the probe's (silver / gold faces, emissive about 0.7, 25-35 units), `cutout_nb`.
3. **No terrain swap anywhere** (decision 5: a new terrain ties the save; a live terrain changes the rules).
   Mercury's worked look = low features on the quarry plots.
4. One big centred ring model is OPTIONAL polish for the close view, made last if usage allows; no stage may
   depend on it.
5. Still owed to eyes later: the real films at the player's resolution and with units and city bars on screen.

The designer (`r16-design`, brief `DESIGN_BRIEF_R16.md`) plans from the three papers and decisions 0-8.

## 9. The design is ACCEPTED (2026-12-07 night)

`CONTENT_PLAN_R16.md`, `PYTHON_SPEC_R16.md`, the tables in `plan\` and `BATCHES_R16.tsv` are the plan;
`HZ\content\ROUND16_GUIDE.md` version 0 is what the player will be told. Shape: 104 places in the player's game
(counted at run time), 5 stages (first field / 15 / 40 / 70 / 90 percent), 1 new unit (Collector Cohort) + the
quarry build on 3 live units, 2 builds, 10 features, 34 marker and effect buildings incl. the Swarm Keystone,
18 stories, no new technology, 38 model files from 10 built pieces, batches SW SU ST MF DY SF SP.

The plan's eight questions - all ruled as the designer recommends:

1. **Field carrier: a FEATURE placed by a FeatureChange build** whose placeholder improvement carries the rules
   (round 12's KS pattern), on a berth feature that marks each place. This REPLACES the "placed improvement"
   of decisions 5 and 8.1 (the source has no permanent improvement and no free land-use mark, and anyone may
   pillage an improvement on an unowned plot). The intent stands: rules by the placeholder, look by features.
2. Ring depth 2.
3. Capstone `TECH_KARDASHEV_ASCENSION` iCost 650,000.
4. Coordinator 80,000 hammers.
5. Live Mirror Swarms, Solar Concentrators and Sun Scoops are left alone and not counted; a plot that holds an
   improvement is not a place.
6. The Keystone never goes to an AI; an AI holds at most 15 percent of the places, all AIs together 45.
7. Round 12's Sol cap is raised in memory from 250 to 400 percent while round 16 runs (undone by removal).
8. Berths forbid other improvements on the places.

Constants live in `plan\constants_r16.tsv` and in `HzSunwardData.py`; the bench will change them.
`MASS_PER_FIELD` is the pace knob.

## 10. Wave 1 (2026-12-07 night) - who writes what

All authors write under `R16\staging\<code>` (NOT `HZ\staging`); nobody starts the game; each ends its turn
with a report.

| agent | work | brief |
|---|---|---|
| `r16-py` | batch SW (`HzSunward.py`, `HzSunwardData.py`, pulse trigger, fenced blocks), then in a second turn SU (the tab) | `PY_BRIEF_R16.md` |
| `r16-xml` | batch MF's XML (unit, builds, placeholders, features + art defines, unit merge entries, page, hints, texts), then DY (Keystone, the two cost entries) | `AUTHOR_BRIEF_R16.md` |
| `r16-story` | batch SF (18 stories) | `AUTHOR_BRIEF_R16.md` |
| `r16-look` | batch MF's models (38 files from 10 pieces) with offline previews; later the picture run | `MODEL_BRIEF_R16.md` |
| `r16-census` | the tools agent: Stage A author tools, batch ST (33 generated markers), source proof of the two sparse cost entries, Stage B preparation | `TOOLS_BRIEF_R16.md` |

File names are the interface: the model file names and feature Types are those of `plan\models_r16.tsv` and
`plan\items_r16.tsv`; whoever must depart from a name writes one dated line into `R16\INTERFACE_CHANGES_R16.md`
and everybody re-reads that file before handing back. Wave 2 after the reports: a Python reviewer, one reviewer
for XML and stories, a painter (batch SP), then Stage B, the bench, the install.

## 11. Batch SF is written (`r16-story`, 2026-12-08); its two questions

1. Research gifts stay as the author wrote them (settled Great People, never `iTechPercent`): the PRIMER's rule
   wins over plan H; the other departures in `staging\SF\_work\notes_SF.md` are accepted.
2. **A stage story fires only while its stage is the CURRENT stage** (no burst of stale stories for a player
   who joins late). `r16-py` adds a rule key per stage ("current stage equals k") to the story rules of
   `HzSunward` / `HzSunwardData.STORIES`; the XML + story reviewer then adds the `PythonCanDo` to the five stage
   triggers through `gen_sf.py`. Until both are done the five triggers stay as staged.

## 12. Batches MF and DY are staged (`r16-xml`, 2026-12-08)

1. The two departures are accepted (quarry features close the quarry build with `bNoImprovement`; the Cohort
   wears the Rigger's MODEL).
2. **The Cohort gets its own BUTTON** (the player must tell it from the Rigger in a build list): a unit art
   define in MF with the Rigger's model and a new button; the painter paints it.
3. For the tools agent (list in `FIXLIST_R16.md`): the validator learns `bImpassable` on features and drops its
   Sun rule for a feature that carries it; MF may hold a unit art define; section C of `R16_TOOLS.md` is
   finished so that `r16-xml` can write the two cost entries.
4. Open questions go to the reviewers and the bench through `FIXLIST_R16.md`, not to the authors.

## 13. Batch SW is written (`r16-py`, 2026-12-08): accepted with its departures

91 checks under python24, 0 failed. Rulings: (1) on a map with no Sun a team that owns the Coordinator
receives the Keystone, so the Dyson victory stays winnable there - kept; (2) the `hzSunwardGiveMass` callback
stays (batch SF uses it); (3) the pulse trigger stays `bRecurring 0`; (4) the rule keys `stage_1`..`stage_5`
answer decision 11.2 - the XML + story reviewer wires them into SF's five stage triggers (FIXLIST X3).
`r16-py` now writes batch SU (the tab); a Python reviewer reads SW as a stranger (`REVIEW_BRIEF_R16.md`).

## 14. Batches SU and SP are done (2026-12-08)

SU (`r16-py`): the Swarm tab, 65 checks under python24, tested at eight screen sizes against round 15's four
layout faults; accepted with its departures. `r16-rev-py` reviews it after SW. Owed to the picture run: the tab
at 1024 x 768 and 1920 x 1080, the clicks. Known limit: in a network game the page shows the old dial until
the next redraw.
SP (`r16-art`): 13 buttons + 6 story pictures in `HZ\art\out\r16_st|mf|dy|sf`, accepted; the weak lists stay
as they are unless usage is left at the end. Not promoted yet (tools, Stage B).

## 15. Tools: step D prepared (`r16-census`, 2026-12-08); the picture run of the models has the game

1. `R16\R16_TOOLS.md` section D is accepted: the round as one install unit (`--r16-unit`; remove command
   `python tools\integrate.py remove SW SU ST MF DY SF`), five patch scripts in `R16\tools\_stageb\patches`
   NOT yet applied to `HZ\tools`, both sandbox proofs pass. The shared tools stay untouched until I write
   "Stage B" here.
2. **The game's owner now: `r16-look`** (picture run of the real models on its own picture batch; brief in its
   message of 2026-12-08: P1-P6, paper `look\PICTURES_MODELS_R16.md`, sheet `look\SHEET_GAME_MODELS_R16.png`;
   it may rework the films - same file names and variety counts - if the game shows solid rails instead of a
   swarm of separate mirrors). Nobody else runs `test_stage.py`, the bench or the installers meanwhile.
3. Order from here: reviews (`r16-rev-py`: SW then SU; an XML + story reviewer: MF DY SF ST) -> CONTENT
   FROZEN -> Stage B (tools patches applied, staging mirrored, assembly, whole-round rehearsal on a sandbox,
   `INSTALL_R16.md`) -> bench on a test stage -> install on my word.

## 16. Batch SW is REVIEWED (`r16-rev-py`, 2026-12-08): 111 checks, 0 failed; eight fixes accepted

1. The no-events fix is accepted: in a game without random events (no trigger runs, so no swarm) the
   Coordinator carries the Keystone, as on a map without a Sun, and the player is told once.
2. Automation: both builds are switched off for a human seat's automated workers (as round 12 does) -
   accepted. What remains under AI AUTOPLAY of the player's seat is a known limit (autoplay is a test tool;
   rule 11's map write still never touches a city's nine plots). No XML change for it.
3. Decision 9.7 means what the reviewer made it: round 12's cap is 400 only while round 16 is running in that
   game (a Sun found, the gate technology known), never merely because round 16 is installed.
4. Multiplayer: the look cursor and the audit live in memory per machine and can go out of sync - a KNOWN
   LIMIT, to be said in the guide (the player plays alone).
5. FIXLIST X4 (for `r16-rev-x`): the Cohort's and the berth's help texts say that the swarm needs random
   events switched on.
`r16-rev-py` now reviews SU (the tab).

## 17. Batches MF, DY, SF, ST are REVIEWED (`r16-rev-x`, 2026-12-08)

Every carrier claim of plan section A holds against the `rebuilt18` source (review papers in each batch's
`_work`). X3, X4 and R3 are closed. Rulings: the Cohort's Capture becomes NONE (no field without mass through a
captured unit); "a quarry may be opened on a plot that already holds an improvement, which stays" is accepted
and told in the quarry's help; shared build progress on a berth and a fallout / smog feature hiding a field's
picture until the audit restores it are KNOWN MINOR LIMITS. The validator's 51 errors on MF are duplicates of
the modeller's temporary picture batch in `HZ\staging\QL` and vanish when that batch is removed after the
picture run - Stage B must show `ERRORS: 0` on MF with QL gone.

## 18. Batch SU is REVIEWED (`r16-rev-py`, 2026-12-08): 83 checks, 0 failed; three fixes accepted

**CONTENT FROZEN for SW SU ST MF (XML) DY SF** as of this decision: changes only by a decision written here.
Still open by design: MF's 38 model files (the picture run may rework the films inside the same names) and
batch SP's promotion. Stage B starts when `r16-look` has reported and its picture batch is out of
`HZ\staging` and the game.

## 19. The models are SEEN IN THE GAME and accepted (`r16-look`, 2026-12-08); "Stage B"

Three foreground runs, 130 frames (`look\PICTURES_MODELS_R16.md`, sheet `look\SHEET_GAME_MODELS_R16.png`): the
first films read as solid rails; rework 2 (clumped separate mirrors, broken arcs, no glow) is staged under the
same names and is accepted. Berths stay faint; veils A / B cover the Sun and follow its rim; city bar and units
stay readable. KNOWN LOOK LIMITS (polish only if usage is left at the end): the ring's outline is octagonal;
small square veil tabs at the Sun's four stepped corners; the quarry cuts look faceted and grey, cut C
overhangs a small rock. State restored at 00:46 (fingerprint = reference; the picture batch moved to
`look\ql_batch`; MF validates with 0 errors). MF's model files are now FROZEN too.

**Stage B** (`r16-census`): apply the round-16 patches to `HZ\tools` (each file first copied to `.bak_r16`),
mirror the staging, promote the pictures (batch SP incl. the Cohort button), prove the real fenced blocks of
`staging\SW\_work\blocks_SW.md`, assemble, rehearse the whole round on a SANDBOX (install, check, remove =
byte-equal), write `INSTALL_R16.md` with the test stage commands for the bench. The live game is not touched
and not started by Stage B. The game has NO owner until the bench is named here.

## 20. STAGE B DONE without an install (`r16-census`, 2026-12-08 about 01:30 local); the bench has the game

`INSTALL_R16.md` (what Stage B did, the test stage commands, the later live install, the remove command),
`COUNTS_R16.md`. Tools patched (`.bak_r16` beside each), validators ERRORS 0 on all six batches, assembly exit
0 (`final\` carries round 16: 95 files more, 2 changed), sandbox rehearsal 37 checks ALL PASS (install, check
--deep, remove = byte-equal, test stage in and out, python24 import), the live game byte-identical to
`after_p152.json`. Until the live install `integrate.py check` reports "new 94, CHANGE 1" - expected
(`INSTALL_R16.md` section 5).

**The game's owner from now: `r16-look`, as the round's bench** (`BENCH_BRIEF_R16.md`, stages W1-W11, paper
`BENCH_R16.md`; reports after W5 and after W11). Nobody else runs the game, `test_stage.py` or the installers.

## 21. Bench W1-W5 PASSED (`r16-look`, 2026-12-08 about 03:25 local); go for W6-W11 with five additions

Load, census, carriers, mass gate, the five stages at 1 / 15 / 39 / 68 / 88 of 97 places, the dial's four uses
in real yields, recalculation, capital move, Keystone, countdown only with both buildings: all pass
(`BENCH_R16.md`). State restored. Open, and added to the second half:

1. **Turn cost.** World step and pulse peaked at 33 ms in the time lapse (limit 20 ms, decision 2.6), turn not
   recorded. W9 logs the time of EVERY turn (turn number, fields laid that turn, look queue length) in a game
   where fields come one or two a turn AND in one with a burst, so that the peak has a cause.
2. **A game that really ends.** Both bench games were Mastery games (C2C clears ordinary winners there). W10
   adds a game WITHOUT Mastery in which Coordinator + Keystone end the game with the Dyson victory screen, and
   the Epilogue path is run in a Mastery game by the real hook, not by calling the function.
3. **Fog.** In the W5 pictures the Sun is dull olive at stage 2 (no veil yet) and the fields grey, unlike the
   bright picture run: I suspect fog of war on plots that are revealed but not seen. W6 settles it: the same
   stage pictured with the ring in sight (a unit beside it) and out of sight, and what a player with fields but
   no unit near the Sun sees. Python has no `changeVisibilityCount` (CyPlot.h) - report only, no remedy tried.
4. **Clean stage pictures.** Popups covered the middle of the stage 3-5 pictures: W6 retakes the five stages
   with no popup open (events off for that run, or a save reloaded with the queue empty).
5. **The real paths.** Why the round-15 Depart mission is refused on the bench seat, in one line with the
   cause; if it can be made legal in under twenty minutes, one flight by the real mission with laser sails on.

## 22. Bench verdict "INSTALL AFTER THESE FIXES" accepted (`r16-look`, 2026-12-08 about 08:00 local); fixes X5-X8

`BENCH_R16.md` W6-W11, sheet `look\SHEET_BENCH_R16.png`. Rivals' constants, `SCAN_PER_TURN` 6000 and
`KEYSTONE_FLOOR` 25 stay. The player's save copy: zero calls, no time or memory cost.

Fixes for `r16-py` (batch SW; FIXLIST X5-X8), then Stage B again for the changed files only:
- **X5** `FEATURES_PER_TURN` 40 -> 16 (a feature write costs about 0.5 ms when its plot is on screen).
- **X6** the rival news "The Viking have unfurled ...": use the civilization's short description with a
  singular verb ("Rome has unfurled a collector field at the Sun."), no adjective.
- **X7** no stage is reached while the berths are still being seeded (the places count is not final then).
- **X8** the Keystone line seen twice in the message log: find out from the code whether the story and the
  module both write it; if so, one of them goes.

Rulings on the rest:
1. **Removal.** A save in which a round-16 story has fired does not load without round 16 ("Unreadable Save
   Game ... missing class EVENTTRIGGER_HZ_SW_FIRST_FIELD"). Accepted (the same holds for every round with
   stories); `INSTALL_R16.md` and the guide must say it in plain words. Earlier saves load (ps0).
2. **Fog.** A player with fields but no unit near the Sun sees the Sun and the fields under the fog tint.
   Python cannot give sight (no `changeVisibilityCount` / `changeAdjacentSight` in CyPlot). KNOWN LIMIT for the
   install; the guide says "keep a unit at the ring to see the swarm in full colour". A remedy needs one engine
   export (a later patch 16.1 if the player wants it).
3. **The Coordinator not buildable on the bench** is the building's own old rule, not round 16: it needs a
   SOLAR_SYSTEM city, `VICTORY_DYSON_SWARM` valid, and its prerequisite buildings (1 + 5), which an Earth
   bench capital lacks (`P2K_CIV4BuildingInfos.xml` 31196-31233); W2 showed every tag but the cost unchanged.
4. **Owed to a person's eyes** (smoke steps): Mirror Swarms of a real old game keep their plots (W7 could not
   place the improvement by Python); the rebuilt record loses owners (only after a damaged record); the
   striped Sun on the stage-5 chart at small sizes; rival news pacing.

## 23. X5-X8 DONE (`r16-py`, SW 119 checks, 0 failed); X9 ordered; then Stage B2 and the live install

X8's cause: the doubled Keystone line is the story's own text, written by the engine each time an event popup
is answered (an unanswered one-time story is queued again each turn) - not the module; the module's separate
holder line is removed. **X9** (SU opened for one line): the tab's "held by the %s1" takes the short
description like X6.

**Stage B2** (`r16-census`, after X9): mirror SW and SU again, validators, assemble, a short sandbox rehearsal
(install, check --deep, remove = byte-equal, python24 import), `INSTALL_R16.md` gains the removal warning of
decision 22.1. **Then the LIVE INSTALL by `r16-census` on this decision's word**, if and only if no
`Civ4BeyondSword.exe` runs (else wait in loops of at most 9 minutes, up to an hour, then end the turn and say
so): install unit SW SU ST MF DY SF as `INSTALL_R16.md` says, `integrate.py check --dll rebuilt18` exit 0,
`check --deep`, a new fingerprint `after_r16.json`, 0 .pyc. The game is not started by `r16-census`; the live
load proof is the bench's (`r16-look`) afterwards.

## 24. ROUND 16 IS INSTALLED in the live game (`r16-census`, 2026-12-08 08:34 local); what is left

Stage B2 passed (validators 0, rehearsal 26 / 26), `integrate.py install --dll rebuilt18` exit 0 (94 new files,
3 changed by design), checks exit 0, reference fingerprint now `tools\_stageb\fp\after_r16.json`
(`INSTALL_R16.md` sections 9-10). Remove command: `python tools\integrate.py remove SW SU ST MF DY SF` (read
`INSTALL_R16.md` section 7 first: saves with a fired round-16 story do not load afterwards).

Left: (a) the LIVE LOAD PROOF by the bench `r16-look` (still the game's only owner): main menu, the player's
save COPY loaded and 3 turns played, a new Large C2C_Sol game with one field laid and the tab opened, logs
clean, then the game closed and the fingerprint = `after_r16.json`; (b) the guide `HZ\content\ROUND16_GUIDE.md`
rewritten from the installed files and the bench paper, the catalogue republished, the smoke steps (code S)
into the memory checklist - `r16-story` writes the guide and the smoke list, `r16-census` builds the catalogue, the coordinator publishes.

## 25. LIVE LOAD PROOF passed 10 of 11 (`r16-look`, 2026-12-08 09:06 local); ROUND 16 IS CLOSED

`BENCH_R16.md` section "LIVE LOAD PROOF": the installed round loads and runs, X6 / X7 / X9 seen in the game
("Scandinavia has unfurled ...", no stage while seeding, "held by Rome" from another seat), the player's save
copy loads with zero round-16 calls, state after = state before (fingerprint `after_r16.json`, 351 saves).

The one miss: with the camera ON THE SUN a look turn after a stage change costs 23-26 ms (16 writes at about
1 ms each at 1366 x 768 + story checks), about 32 ms when rivals' fields land in the same turn - above my own
20 ms of decision 2.6. RULING: accepted as it is. It lasts the 7-14 turns of a stage's redraw, only while the
Sun is on screen, and is three thousandths of a turn of the player's game (about 8 s). No reinstall for it. If
a patch 16.1 is ever made, it takes along: the rivals' field writes count against `FEATURES_PER_TURN`, and the
budget goes to 12.

Guide `HZ\content\ROUND16_GUIDE.md`, smoke list `SMOKE_R16.md` (S0-S24), catalogue published (new private
artifact, see the memory note). Open beyond the round: the fog remedy (patch 16.1, offered, not answered) and
the study of a larger map for the Sun (`MAPGROW_BRIEF_R16.md`, `research\MAP_GROW_R16.md`). The game has NO
owner now.

## 26. The map-growth study is in (`r16-eng`, 2026-12-08 09:26 local): FEASIBLE; the choice is the player's

`research\MAP_GROW_R16.md`. (A) Grow EAST by 12-36 columns in the running game: a one-time conversion in a new
engine build when the save loads (the save holds no plot indices), then a Python pass that remaps Deep Time's
and Earthworks' plot-indexed records and paints a new, larger Sun in the widened east band; about 6 agent-days;
248 / 312 / 408 places possible; memory estimate under 100 MB at +24 (unmeasured). First step = a throwaway
build and ONE load of a converted copy (does the exe take a map that changed size?). (B) No growth: repaint the
Sun into the north-east outer region of today's map, radius 11, about 200 places, Python only, about 2
agent-days. West growth and offline save surgery: not recommended.

NOT STARTED: both cost real usage, and (A)'s bench needs a test engine swapped into the game that would convert
the player's REAL save if they loaded it meanwhile - so the player is asked first, and any test build's switch
must be something their own game can never meet (a bench-only marker, not the game id alone).

## 27. The player chose A, with Mercury and Venus moved along (2026-12-08): job "Sun Room" starts

Their words: "Sounds good let's give A a try and move mercury and Venus along with the sun". Plan, order and
the job's safety rules: `GROW_PLAN_R16.md`. Chosen by me inside their choice: +24 columns east (188 x 164), a
Sun sized for 200-250 places, the engine's future build name `rebuilt19`.

Step 1, now: Part E, the engine SPIKE `spike19` by `r16-eng` (grows only, only while the bench's marker file
exists, never swapped in by its builder); in parallel Part L, the layout by `r16-design`. Step 2: the bench's
load test of a converted COPY - a decision will name the bench and the hour; the player is told before the
game is used. Nothing else is built before that test has passed.

Rider: the fog remedy offered in decision 22.2 needs one engine export; since an engine is being built anyway,
the FINAL `rebuilt19` takes it along (not the spike) unless the player objects.

## 28. The layout is ACCEPTED (`r16-design`, `grow\LAYOUT_SUNROOM.md`, 2026-12-08): candidate B, all of L7

1. Candidate **B**: Sun radius 13.5 at (169, 70), 577 plots, **232 places** (112 + 120), ring 3 clean, two
   columns free to the east edge, Mars keeps 12 plots.
2. Mercury 61 plots straight south of the Sun, Venus 69 plots south-west; both move by translation with their
   natural wonders; the old Sun, Mercury and Venus become plain inner space; Earthworks' `sol` part is cleared
   and rescanned.
3. Bands by true distance from Earth (the strip's corners are Oort cloud); about 12 resources in the strip by
   the old map's shares (dropped without loss if `canHaveBonus` refuses in the bench); the west stays plain.
4. Round 16 changes with it (a patch of batch SW / SU, built only after the load test): beam points follow the
   SHARE of the swarm (`REF_PLACES` 104: an entire swarm gives 156 points on every map); rivals buy
   `max(1, round(places / 104))` fields per purchase turn; the veil is written from the rim inward at 16 a
   turn; rivals' field writes count against the budget (decision 25). `COHORT_COST`, the stage percentages and
   `MASS_PER_FIELD` stay.
5. New games: map option "Sun room", ON by default (5 cells up to Large, 6 from Huge), one layout helper shared
   by the map script and the converter.
6. Rule 11 on the save copy holds: 644 old plots + 3,936 new ones would be written, none owned, improved,
   under a unit, a city or a city's neighbour (nearest city 19 steps).
Nothing of this is built before the load test of Part E has passed.

## 29. `spike19` is built (`r16-eng`, `grow\ENGINE_SPIKE.md`); the bench `r16-look` owns the game for the load test

Five files, +162 / -2, on a copy of the tree; registered for `dllswap`, not swapped in; rebuilt18 in use. The
load test is Part T of `GROW_PLAN_R16.md` (paper `grow\LOADTEST_SPIKE.md`). The player was told before it
started. Nobody else runs the game, `dllswap`, `test_stage.py` or the installers meanwhile.

## 30. THE LOAD TEST PASSED (`r16-look`, `grow\LOADTEST_SPIKE.md`, 2026-12-08 11:21 local): the build starts

A copy of the player's save grown to 188 x 164 loads, plays 5 turns, saves and reloads (also in plain
rebuilt18); all 26,896 old plots, 59 cities, 2,142 units and 24 players equal the unconverted load; the
minimap and the strip draw; +39 MB private memory; no Python error. State restored (rebuilt18, fingerprint
`after_r16.json`, Saves tree as before). The game has NO owner now.

Patch 16.1 "Sun Room" is built as `GROW_PLAN_R16.md` section "THE BUILD" says: `r16-eng` Part F (engine
`rebuilt19` with the final grow rule and the fog export), `r16-census` Part H (layout helper, map script v5,
the painter `HzGrow.py`), `r16-py` Part R + P (record remaps, round 16's patch). Contract:
`grow\INTERFACE_GROW.md`. My rule for the final switch: a save grows only if the define
`HZ_SUNROOM_COLUMNS` is set, the script is C2C_Sol, the grid is 164 x 164 and it stores fewer than 3 custom
map options (made before "Sun room" existed).

## 31. Parts R + P are built (`r16-py`, 2026-12-08 12:02 local); the Deep Time patch is ALLOWED

`grow\staging\SL` (`HzGrowRemap.py`, 79 / 79 tests incl. deliberately broken remaps all caught), `grow\staging\SW`
and `SU` (SW 141 / 141, SU 83 / 83): beam by share, rivals one field per 104 places per purchase turn, the
veil from the rim inward, ONE budget of 12 map writes a turn incl. rivals' fields, fog through the engine's
`hzSetExtraSight` (fallback `changeVisibilityCount`; nothing without either).

Rulings:
1. **Round 13's files may be patched** (`grow\staging\DT`, 19 / 19): Deep Time's climate rules seed by the raw
   plot index, so a converted game with a Deep Time record would move 706 climate changes; the patch keeps
   every old plot's changes and makes Deep Time wait while a remap is pending; without the new header field it
   behaves exactly as today. Rule 10 (no older round's file edited) is lifted for these files only. The
   reviewer checks the "exactly as today" claim against round 13's own tests.
2. Batch MF's pedia line about beam points ("fields times the stage") and the two papers that say 16 are
   corrected by `r16-py` (MF's text through its generator into `grow\staging\MF`).

## 32. All three parts of patch 16.1 are BUILT (2026-12-08 12:14 local); the review starts

- Part F `rebuilt19` (`grow\eng\ENGINE_R19.md`, sha1 787faaba304d, registered, not swapped in): the grow rule
  in `CvMap::read`; fog calls `CyPlot.changeVisibilityCount` (cleared by the engine at turn end / load) and
  the persistent `CyPlot.hzSetExtraSight(iTeam, bOn)` (not saved - Python sets it again after a load). OPEN
  RISK for the bench's case B1: whether a loaded save still shows its old count of custom map options.
- Part H (`grow\layout\LAYOUT_BUILD.md`, staging `SL`, `SM`): helper 274 checks, painter 65 checks (4,690
  plots = the design, plot for plot), v5 with the option off = v4 on 48 maps; 14 strip resources; the
  init.xml line now sits before the core WoodlandCycle line.
- Part R + P (decision 31; remap now 81 / 81; MF's pedia key corrected; round 13's own 517 Deep Time tests
  unchanged against the patched files).

Review: `r16-rev-py` on everything above, with the right to fix Python findings in `grow\staging` (generators
and tests included) and to report engine findings for `r16-eng`. Then Stage B, then the bench.

## 33. Patch 16.1 is REVIEWED (`r16-rev-py`, `grow\REVIEW_161.md`, 2026-12-08 12:54 local)

No fault on the player's planned conversion; six Python faults on other paths fixed in `grow\staging` (G1-G4
in `HzGrow.py`: retries, a field laid between passes, a body copied twice; R1-R2 in `HzGrowRemap.py`; R3:
Sunward and Deep Time now WAIT on a grown map until their own record is converted). Tests all pass (75 / 86 /
8 / SW 147 / SU 83 / DT 19, round 13's 517 unchanged). The load order is verified from code; risk B1 can only
fail the safe way (no growth).

Rulings:
1. **W1**: Earthworks (round 12's `HzWorldwright.py`) gets the same wait as R3 - rule 10 lifted for that file
   too; `r16-py` builds it into `grow\staging` with the proof "unchanged in a game that never grew" (round
   12's own tests) and repairs `test_rm.py`'s fake plot (`getImprovementType`).
2. **E1** (the fog sight makes first contact when another team owns or comes to own a sighted plot): ACCEPTED
   as it is - seeing a team's border at the Sun is how empires meet with any scout; no engine rebuild for it.
   Goes into the guide as a known effect. If the bench's case B1 forces a rebuild anyway, the reviewer's fix
   proposal is NOT taken along either.
3. E2-E4 are notes; E2 (`hzGrowFinish` needs Python to reach onFinalInitialized) is a bench item.
Then Stage B (`r16-census`), then the bench.

## 34. W1 DONE (`grow\staging\KP`, round 12's 88 tests unchanged, 16 new); PATCH 16.1 CONTENT FROZEN; "Stage B 16.1"

Frozen: `grow\staging\SL SM DT KP SW SU MF` and the engine `rebuilt19` (sha1 787faaba304d). Changes only by a
decision here.

**Stage B 16.1** (`r16-census`): as `grow\layout\STAGEB_SL_SM.md` and `grow\eng\ENGINE_R19.md` plan it - tool
patches into `HZ\tools` with `.bak_r161` backups (the `rebuilt19` name; the map script handling for SM so
that round 13's map batch no longer forces v4; the init.xml payload before the WoodlandCycle line; the
defines file), staging mirrored, validators, assembly, a rehearsal on a SANDBOX copy of the game (install,
check --deep, remove = byte-equal to today's `after_r16.json` state incl. the map script, install again;
python24 import of every changed module), and `grow\INSTALL_161.md`: what Stage B did; the bench's commands
(test stage in and out, `dllswap use rebuilt19` / `use rebuilt18`, what must be true after a restore); the
later live install in order (engine first or files first, and why) with the way back for each step; what
happens to the player's saves (old files never change; the first load after the install converts the game in
memory; saves made afterwards are 188 wide and need this patch's files to make sense, although plain
rebuilt18 can read them). The live game is not touched and not started by Stage B.

## 35. Stage B 16.1 ACCEPTED (`grow\INSTALL_161.md`, 56 rehearsal checks + 16 tests pass); F1 confirmed; THE BENCH: `r16-look`

1. **F1 confirmed**: `sb161\patches\patch_da_161.py` (round 8's generator skips round-16 building files) stays;
   final/'s `HzCrescendoData.py` must equal the installed one (5c1ba4931198) at every later assembly. F2, F3
   are notes; F3 goes into the live install's checklist (delete `HZ\backups\p161` if a refused install left it).
2. **The bench of patch 16.1 is `r16-look`**, from now until its end report. It alone starts the game and
   swaps DLLs. Plan: `GROW_PLAN_R16.md` Part B (P1-P9); commands: `grow\INSTALL_161.md` section 3; cases
   B1-B11: `grow\eng\ENGINE_R19.md` section 6; the reviewer's list: `grow\REVIEW_161.md` "For the bench".
   Paper `grow\BENCH_161.md`, sheet `grow\SHEET_BENCH_161.png`.
3. Order and stops:
   - **B1 first** (does the COPY of the player's save grow under the final rule?). If it does not grow: stop,
     restore everything, end the turn with what the log says - the coordinator decides the fallback rule.
   - First report after P3 (end the turn), the rest after a go here.
   - rebuilt19 is in the game ONLY while a sitting runs: before every end of turn - game closed, rebuilt18
     back (engine first out), test stage out, fingerprint = `after_r16.json`, `integrate.py check --dll
     rebuilt18` exits 0, nothing of the runs left in the player's Saves tree (bench saves go to
     `R16\grow\saves`), no marker file.
   - If a game that is not the bench's is running: do not close it, do not swap, wait (check every few
     minutes); if it is still there after 30 minutes, end the turn and say so.
   - Saves: COPIES only (`R16\research\save_copy_r16`, `R16\grow\saves`). The player's Saves folder is
     read-only for the bench; a listing before and after (names, sizes, times) goes into the paper.
   - Picture sessions in the foreground are allowed (standing OK); stop at once if the player says so.
4. The player has been told that the game is in use and must stay closed until the bench reports.

## 36. Bench P1-P3 (`grow\BENCH_161.md`): the map grows as designed; ONE BLOCKER (engine) + the turn-time question; fixes ordered

Accepted: B1-B11 pass (B1: the player's copy grows, the exe does not re-count the options); all 4,690 painted
plots match the rule, nothing else changed, rule 11 clean; memory +15..30 MB at the peak; save / reload
clean; everything restored (fingerprint 0 / 0 / 0, rebuilt18 in). Gaps accepted: Ctrl+Shift+R in B10, the
"other script at exactly 164 x 164" line of B7.

Rulings:
1. **BLOCKER - `isPotentialCityWork` False on all 3,936 grown plots** (0 of 14 resources, zero yields, saved
   for good). Engine fix by `r16-eng`, new build **`rebuilt19b`**: in the grow finish, the flag is
   recomputed for every created plot AND for every old plot within city range of the strip (mind the map's
   wrap setting). No repair path for already converted saves (only bench copies exist; they are thrown away).
2. **Audit with it** (`r16-eng`, by reading): every per-plot or per-map derived value that a normal map
   creation or load establishes and the grow path might not (yields, found values, irrigation, river
   crossings, symbols, see-from levels, area and map counters, caches sized by the plot count, anything
   else found) - a table "value / where normally set / state on a grown plot / verdict", and the fixes
   that are needed go into the same build. The bench found this one by its symptom; the rest is to be found
   by reading.
3. **Turn time +28..33 % on the converted copy is NOT accepted yet and not explained** (the PC ran other
   jobs; the engine-only control was not comparable). `r16-eng` answers by reading: is rebuilt19 built with
   exactly rebuilt18's configuration; what rebuilt19 adds on hot paths (the extra-sight flag in the
   visibility code, the grow check); what could make a load 10 s longer. The bench then measures PROCESS
   CPU TIME per turn (user + kernel), not only wall time, in one block: rebuilt18 unconverted, rebuilt19b
   unconverted (stage out), rebuilt19b converted - and, if the converted game still costs more than about
   15 %, a per-phase profile of where it goes. The player hears the measured number before any install.
4. `HorizonsGrow.log`: flush after every line (`r16-eng`, same build). Not truncating it stays.
5. **The two "waiting" notes in every new Sun-room game** (`r16-py`): no stderr text for the start-order
   transient - a new game must leave PythonErr.log empty. The warning stays for the real case (a grown map
   whose record is not converted). Proof: the modules' own tests, plus a test of the new-game order.
6. **`isActionRecommended` C++ exceptions on turn-0 C2C_Sol reloads**: open whether new. `r16-eng` reads the
   function for a cause tied to turn-0 Sol games (three sizes, not Pangaea); the bench runs the missing
   control (rebuilt18 + the installed v4 script) in its next sitting. A fault that exists today without the
   patch does not block 16.1; it gets its own fix if it is cheap.
7. `test_stage_161.py remove` restores `init.xml`'s time stamp too, and the real `integrate.py remove SL SM`
   path is checked for the same (`r16-census`, with the re-assembly after 1-6).
8. E1 stays as ruled in decision 33 (not taken along in this rebuild).

Order: `r16-eng` (1-4, 6) and `r16-py` (5) now, in parallel; then `r16-census` (name `rebuilt19b` in the
tools, re-assembly, rehearsal, item 7); then the bench's second sitting: B1 / B3 / B6 / B9 again, 14 of 14
resources and yields on the strip, the CPU-time block, the control of item 6, then P4-P9.
Until then nobody owns the game; the player may play (rebuilt18, round 16 as installed).

## 37. `rebuilt19b` BUILT (sha1 66080eb1552a, registered, not in the game; `grow\eng\ENGINE_R19.md` "rebuilt19b"); review before the bench

Five fixes in the grow finish (potential city work + yields; river crossings; city radius counts; start
distances; queued unit orders' plot indices converted to the new width), the log written by the DLL line by
line, build configuration equal to rebuilt18's, no save-format change, E1 not in it. Item 6: no cause found
by reading - the bench's control decides. The old C2C fault in the plot loader (saved AI site values read
into a local copy and dropped) is noted, NOT touched in this patch.

1. **Review** of the 19b diff by `r16-rev-py` (new section in `grow\REVIEW_161.md`; verdict "bench it" or
   "fix first") BEFORE the bench: this code runs once on the player's real game.
2. `r16-py` finishes item 5 (its test runs ended without waking it; nudged).
3. Then `r16-census`: `tools\hz_p161.py` `ENGINE = 'rebuilt19b'`, decision 36 item 7, re-assembly with
   `r16-py`'s three changed modules, rehearsal, `INSTALL_161.md` updated. Then the bench's second sitting.

## 38. Item 5 DONE (`r16-py`: `_startQuiet()` in Sunward, Deep Time, Earthworks; new `test_start_order.py` 22 / 22); "Stage B 16.1b"

Accepted: the note is skipped only while HzGrow's record has no state AND the game has 0 elapsed turns; the
modules still wait. All tests pass; round 13's one timing line (5.1 ms under a 100 % busy CPU, same on the
installed files) is not a finding. Python content frozen again.

**Stage B 16.1b** (`r16-census`, now, in parallel with the engine review): `tools\hz_p161.py` names
`rebuilt19b`; decision 36 item 7 (time stamps restored by `test_stage_161.py remove`, and the real
`integrate.py remove SL SM` checked for the same); the three changed modules into staging / mirror; assembly
(F1's patch stays in force); the sandbox rehearsal and `t161.py` again; `INSTALL_161.md` brought up to date
(engine name everywhere, the bench commands, a line on `HZ\backups\p161` = F3). The live game is not touched
and not started. If the review changes the engine once more, only the DLL's registration changes, not its name.

## 39. `rebuilt19b` REVIEWED (`grow\REVIEW_161.md` "rebuilt19b"): "bench it", no rebuild

No blocking or medium finding; the five fixes are right, the order-index conversion runs exactly once and
never on a save that did not grow; a load that does not grow runs nothing new; the log writer cannot fail a
load. L1-a (the log's fallback file name) is NOT fixed - no rebuild for it. Bench additions: a queued unit
order with a delivery plot keeps its (x, y) after the grow and after a reload. Noted for a later engine
round, not this patch: contract deliveries to plots with index > 32,767 are dropped (`short` at CvCity.cpp
15686; maps over 32,768 plots - the grown map has 30,832), and the plot loader's dropped AI site values.
The bench's second sitting starts when Stage B 16.1b reports.

## 40. Stage B 16.1b ACCEPTED (59 rehearsal checks, 17 tests; time stamps restored by the tools); THE BENCH'S SECOND SITTING: `r16-look`

Engine `rebuilt19b` (66080eb1552a); commands in `grow\INSTALL_161.md` (section 0 and 3). The rules of
decision 35 item 3 apply unchanged (copies only, restore before every end of turn, never close a game that
is not the bench's, bench saves in `R16\grow\saves`).

Sitting 2, part one (then end the turn with a report):
1. **Timing block FIRST, while the PC is quiet** (27 % CPU at 13:05): 20 turns each, back to back -
   rebuilt18 unconverted; rebuilt19b unconverted (stage out); rebuilt19b + stage converted. Per turn: wall
   time AND the game process's CPU time (user + kernel); note the machine's load beside each run. If the
   converted game costs more than about 15 % CPU per turn over the unconverted ones: a per-phase profile of
   where it goes (the round-12 sampler or the recipe of 2026-11-19).
2. B1, B3, B6, B9 again; the `GROW derived` line against `ENGINE_R19.md` b6; `HorizonsGrow.log` on disk at
   once.
3. The strip: `isPotentialCityWork` True on all 3,936 new plots, `canHaveBonus` as on an old-side plot of
   the same terrain, **14 of 14 resources**, non-zero yields where the old side has them, start distance
   >= 0; the painted corner still equal to `sunroom.py` plot for plot; rule 11.
4. The review's addition: a unit order queued in a city with a delivery plot keeps its (x, y) after the
   grow and after a reload (set one up on a copy before the grow if the player's copy holds none; say how
   many such orders the copy holds).
5. New v5 Sun-room game: PythonErr.log empty at game start (decision 38).
6. The control of decision 36 item 6: rebuilt18 + the installed v4 script, new C2C_Sol game, save at turn 0,
   reload - does `isActionRecommended` throw without the patch? The first game start after a stage change
   rebuilds the XML cache: allow 40 minutes before abandoning.
Part two (P4-P9 of the plan) follows on a go here.

Mouse: the player reported odd mouse behaviour on 2026-12-09 midday (no bench was running). Part one runs
in the BACKGROUND; the only input allowed is the guarded click on the recalculation popup, and each one is
written into the paper with its time. No foreground session in part one.

## 41. Sitting 2 part one ACCEPTED (`grow\BENCH_161.md` "Sitting 2"): the blocker is gone; part two (P4-P9) goes

Accepted: 14 of 14 resources, all 3,936 new plots workable with the old side's yields, also after a reload;
86 delivery-plot orders keep their (x, y); B1 / B3 / B6 / B9 pass on `rebuilt19b`; a new Sun-room game
leaves PythonErr.log empty; load time equal on every build.

Rulings:
1. **Turn time: +11 % CPU per turn on the converted game** (three unconverted runs spread by 16 % among
   themselves; the map has 14.6 % more plots). ACCEPTED as the price of the bigger map; the player is told
   the number. No profile.
2. **`rebuilt19b` writes no `HorizonsGrow.log`** (its writer stops on `GC.getLogging()` False). NO rebuild
   for it: the evidence of a conversion is HzGrow's own record and PythonDbg lines, the pre-conversion save
   stays, and `rebuilt19` (which logs) remains registered for diagnosis on a copy. `INSTALL_161.md` and the
   guide say that the engine log is not written. If part two forces a rebuild for another reason, the
   writer's gate is fixed with it. River crossings (the strip is space, no rivers) and start distances
   (only read for a civ born in mid-game) stay verified by review only.
3. **`isActionRecommended` on turn-0 C2C_Sol reloads is an OLD fault** (rebuilt18 + v4 shows it). Not part
   of 16.1; noted for a later engine round with the two others of decision 39.
4. The single diverging AI city is play divergence (accepted 2026-11-17).

**Part two** (`r16-look`, now): P4-P9 of `GROW_PLAN_R16.md` Part B, rules as in decisions 35 and 40.
Background first (P4-P7, P9); **P8, the pictures, LAST**, as one foreground block with its start and end
time in the paper - the player has been told. Clicks: guarded ones only, each written down. End report with
the verdict INSTALL / INSTALL AFTER THESE FIXES / DO NOT INSTALL and the sheet `grow\SHEET_BENCH_161.png`.

## 42. BENCH VERDICT "INSTALL" ACCEPTED (`grow\BENCH_161.md`, sheet `grow\SHEET_BENCH_161.png`); one last change, then the LIVE INSTALL

Accepted: P4-P9 pass - records with content convert exactly and the painter refuses a begun swarm; new v5
games on Standard / Giant / Gigantic are laid out by the rule and start clean (3,149 MB virtual at the
widest); the swarm works on 232 places (stages, 156 points, rivals 2 fields per purchase turn, veil from the
rim, 12 writes); fog as designed, E1 confirmed; every save loads on the way back. Restored, fingerprint 0/0/0.

Rulings:
1. **N1 is changed**: a player with at least one field gets at least 1 beam point (`beamPoints`:
   `max(1, P)` for `nOwn >= 1`) - the first Cohort must switch the beam on, on every Sun size. `r16-py`,
   in `grow\staging\SW` with a test; nothing else in the module moves.
2. **N2**: `INSTALL_161.md` (removal) and the guide say that a game played with 16.1 stays on 16.1 (the
   unpatched beam counts fields: 255 instead of 143 points on a 232-place swarm).
3. The eight "not verified" items go to the smoke list as owed to the player's eyes.
4. **Then `r16-census`, "Stage B 16.1c + LIVE INSTALL"**: the changed module into staging / mirror /
   final, `t161.py` and the sandbox rehearsal again; if ALL pass, the live install in the order of
   `INSTALL_161.md` (L0-L5: files first on rebuilt18, engine `rebuilt19b` last), with a new fingerprint
   `after_r161.json` and `integrate.py check --dll rebuilt19b` exit 0. Only with the game CLOSED: if a
   game is running, never close it - wait, check every few minutes, and end the turn after 60 minutes
   saying so. If any step fails: the way back of that step, the game left as `after_r16.json`, report.
5. Then the bench's live load proof (a COPY of the player's save on the live install: grows, paints, 14
   resources, no error; a new v5 game starts), then guide, smoke list, catalogue, memory, final report.
The player's real game converts when THEY next load it after the install; their save files made before
that stay as they are and remain the way back.

## 43. N1 DONE (`r16-py`: `beamPoints` gives at least 1 point from the first field; SW 149 / 149, SU 83 / 83); "Stage B 16.1c + LIVE INSTALL" GOES

Patch 16.1 content is FINAL: `grow\staging\SL SM DT KP SW SU MF` as they stand, engine `rebuilt19b`
(66080eb1552a). `r16-census` runs decision 42 items 2 and 4 now. The live install is on this decision's
word, with the game closed, in the order of `INSTALL_161.md`.

## 44. PATCH 16.1 "SUN ROOM" IS INSTALLED (2026-12-09 19:24-19:29 local; `grow\INSTALL_161.md` "INSTALLED")

Engine `rebuilt19b` (66080eb1552a) in use; fingerprint `tools\_stageb\fp\after_r161.json` (10,433 files;
against `after_r16.json`: 14 changed, 4 added); `integrate.py check --dll rebuilt19b` exit 0; verified by
the coordinator at 19:35 (0 / 0 / 0, 0 .pyc, game closed, HorizonsDev hidden). Way back, game closed:
`integrate.py engine use rebuilt18`, then `integrate.py remove SL SM`, fingerprint = `after_r16.json`.

1. **Live load proof** (`r16-look`, owns the game until its report): on the LIVE install, no test stage, no
   DLL swap - a COPY of the player's save loads, grows to 188 x 164, paints (state "done", 4,690 plots, 14
   resources), PythonErr.log empty, 3 turns, save into `R16\grow\saves` and reload (no second pass); one
   foreground frame of the conversion message if it can be caught; a new C2C_Sol v5 Giant game starts with
   an empty PythonErr.log; the first field on the 232-place Sun gives 1 beam point. Afterwards the game is
   closed, the fingerprint equals `after_r161.json`, the player's Saves folder is listed before and after.
   Section "LIVE LOAD PROOF" in `grow\BENCH_161.md`.
2. **Papers** (`r16-story`, in parallel, no game): `HZ\content\ROUND16_GUIDE.md` gets a part "Patch 16.1 -
   Sun Room" written from the installed files and the bench paper; `R16\SMOKE_R16.md` gets the steps owed
   to the player's eyes (bench "Not verified" 1-8), continuing the S codes.

## 45. LIVE LOAD PROOF PASSED (`grow\BENCH_161.md` "LIVE LOAD PROOF"); PATCH 16.1 CLOSED (2026-12-09 20:00 local)

On the live install a fresh copy of the player's save grows, paints 4,690 plots, places 14 of 14 resources,
plays 3 turns and reloads without a second pass; a new v5 Giant game starts clean and its first field gives
1 beam point. End state: game closed, `rebuilt19b` in use, fingerprint = `after_r161.json`, check exit 0,
the player's Saves folder unchanged (351 files). Nobody owns the game.

Accepted as they are: the conversion message was not caught on screen (smoke step); during seeding the share
is taken of the places seeded so far, so a very early first field shows a little more than 1 point (note);
the pedia line and the map script's size description are not re-worded; the catalogue is not rebuilt (the
patch adds no catalogue content, and the page belongs to the account used before 2026-12-09).
Papers: guide `HZ\content\ROUND16_GUIDE.md` part "Patch 16.1 - Sun Room"; smoke steps S25-S34.
Noted for a later engine round (not this patch): the `isActionRecommended` exception flood on turn-0 C2C_Sol
reloads; contract deliveries dropped on plots with index > 32,767; the plot loader's dropped AI site values;
the growth log's gate (`GC.getLogging()`).
