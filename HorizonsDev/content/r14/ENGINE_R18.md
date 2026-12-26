# Engine `rebuilt18` - the AI values `GlobalBuildingExtraCommerces` (round 14, engineer `r14-engine`, 2026-12-06)

Brief: DECISIONS_R14 40.3 (finding: BENCH_R14.md T10 item 3b) and 41 (the reverse term). `rebuilt18` = `rebuilt17` (the
recalculation fix D1, ENGINE_R17.md, kept) + two AI terms in one function (items A1 and A2). Paths: `HZ` = `<mod>\HorizonsDev`, `T17` =
`C:\Users\jeffr\HorizonsStore\engine\c2cbuild17` (read only, = rebuilt17, DLL sha1 0c6e281e9dce), `T18` = `...\c2cbuild18`
(my tree). Line numbers are T17's unless marked T18.

**Status: BUILT and STAGED (`HZ\engine\dll\rebuilt18\`), NOT installed, never run in the game.** Build record: section 6.

## 1. The finding, checked in the source - it holds

- The tag is read into `CvBuildingInfo::m_aGlobalBuildingCommerceChanges` (`CvBuildingInfo.cpp` 2113). Every reader of
  it in the whole source (`Sources\*.cpp|h`): `CvCity::processBuilding` 5136 (the game effect), `CvGameTextMgr.cpp`
  20978 (the help text), `CvBuildingInfo.cpp` 751 / 764 (getter, Python list), `CyInfoInterface1.cpp` 558 (Python).
  **No AI file reads it** (`CvCityAI.cpp`, `CvPlayerAI.cpp`, `CvTeamAI.cpp`, `CvUnitAI.cpp`: 0 references).
- Every building-value path ends in one function for commerce: `AI_buildingValue` (4643) -> `AI_buildingValueThreshold`
  (4674, the cache) -> either `CalculateAllBuildingValues` (12972, the cached variant that fills every focus at once)
  or `AI_buildingValueThresholdOriginal` / `...OriginalUncached` (4740 / 4766; also the debug path 4647). Both
  variants value commerce ONLY through `CvCityAI::getBuildingCommerceValue(eBuilding, c, ...)` (14465): the uncached one
  per focus flag (6252-6275: GOLD, RESEARCH, CULTURE, BIGCULTURE / 5, ESPIONAGE) and in its general pass through
  `AI_getBuildingCommerceValue` (15774, all commerces, x `AI_commerceWeight`, the limited-wonder rank rule) (6230);
  the cached one the same calls (14429, 14450-14454). The tech value (`CvPlayerAI.cpp` 5792, 13955-14033) and the
  scoring lists (`AI_scoreBuildingsFromListThreshold` 4249 / 4278 / 4325) call `AI_buildingValue(Threshold)`.
- Inside `getBuildingCommerceValue` the building's own commerce comes from
  `CvCity::getBaseCommerceRateFromBuilding100` (`CvCity.cpp` 12180): XML `CommerceChanges`, the city's per-building
  change, state religion commerce, `GlobalReligionCommerce`, `GlobalCorporationCommerce` - not the tag. So the
  capstones' whole effect, and the tag on 83 core buildings (41 in GreatWonders, 31 in NationalWonders, 11 in
  zEarthBuildings: Madison Avenue, Scarborough Fair, Rosetta Stone ...) and 404 module buildings (round 14 included),
  was valued 0.

## 2. The change (items A1 + A2, `engine\apply_patches18global.py`, one file, +25 / -0 lines, no header)

### A1 - a source building counts what it gives (decision 40.3)

`CvCityAI::getBuildingCommerceValue`, right after `iBaseCommerceChange = getBaseCommerceRateFromBuilding100(c, B)`
(T18 14475-14490):

    foreach_(const BuildingCommerce& pair, kBuilding.getGlobalBuildingCommerceChanges())
    {
        const int iHzChange = pair.second[iI];
        if (iHzChange != 0)
        {
            const int iHzCopies = kOwner.getBuildingCount(pair.first) + (pair.first == eBuilding && !hasBuilding(eBuilding) ? 1 : 0);
            iBaseCommerceChange += 100 * iHzChange * iHzCopies;
        }
    }

i.e. building B's own base commerce of type c (x100) gains, per target X of its tag, N(X, c) x the copies of X the
owner has (`CvPlayer::getBuildingCount`, the count `handleBuildingCounts` keeps), plus the copy this city gains when B
names itself and the city has not got B yet. From there the function is untouched, so the term gets **exactly the
weights and focus flags of the building's own commerce**: x4, the K-Mod culture factor and the culture-victory x2, the
`CommerceChangeDoubleTime` factor, this city's total commerce modifier, gold x2 in financial trouble, research x1.5 for
space victory, the research share-of-total boost, then per focus flag (pass 0) or /2 x `AI_commerceWeight` (general
pass), and the limited-wonder rule of `AI_getBuildingCommerceValue`.

**Precedent taken:** `CvCity::getBaseCommerceRateFromBuilding100` (the function `getBuildingCommerceValue` starts from)
already folds two empire- / world-wide commerce effects into the building's own commerce the same way - commerce per
holder x number of holders: `GlobalReligionCommerce` (x `countReligionLevels`) and `GlobalCorporationCommerce`
(x `countCorporationLevels`) - and the AI values them with the own-commerce weights. A1 is that rule with the exact
number of holders (the owner's copies of the target). I did not take the `(iNumCities - 1) x 8` scaling of
`GlobalHappiness` / `GlobalHealth` (main function 5193-5255): that counts every city, while this tag reaches only the
cities that hold the target, and the count is known exactly.

### A2 - a target building counts what its owner already pays on it (decision 41)

Same function, just before `iResult = 4 * (iBaseCommerceChange + ...)` (T18 14492-14499):

    if (!hasBuilding(eBuilding))
    {
        iBaseCommerceChange += 100 * kOwner.getBuildingCommerceChange(eBuilding, (CommerceTypes)iI);
    }

**What the player array holds** (`CvPlayer::m_ppiBuildingCommerceChange`, read by `getBuildingCommerceChange` 27514):
its only writer is `CvPlayer::changeBuildingCommerceChange` (27529), called from exactly two places -
`CvCity::processBuilding` 5136-5142 (`GlobalBuildingExtraCommerces` of the owner's processed buildings) and
`CvPlayer::processCivics` 18377 (the civics' `BuildingCommerceChanges`). It is zeroed by the recalculation (28386) and
saved / loaded (18834-18861 / 20200-20219). Nothing else: events write per-building commerce straight into CITIES
(`CvCity::applyEvent` 18849, `CvPlayer::applyEvent` 22477 - every city, whether it holds the building or not), so do
vote sources (`CvCity::processVoteSourceBonus` 15091) and Python (`CyCity.setBuildingCommerceChange`); none of them
touches the player array. Both its parts are things a NEW copy of B receives the moment it is built
(`processBuilding` 4754 adds the whole array value) - exactly what A2 counts.

**No double count.** (1) With the city's own value: `getBaseCommerceRateFromBuilding100` already adds the city's
per-building change (`CvCity.cpp` 12193). That value holds the owner's part only while the city HAS the building: the
owner's changes are pushed only into fully active copies (`hasFullyActiveBuilding` needs `hasBuilding`), and
`processBuilding(B, ±1)` adds / takes the owner's part only for a building in the ledger (removal processes it out first,
or it was processed out when it was disabled / religiously limited). So when `!hasBuilding(B)` the city's value holds
only the event / vote-source / Python part, which the player array never holds - A2 adds the owner's part, nothing twice.
(The one exception was a recalculation in rebuilt16: an obsolete building removed from the ledger kept pushes it had
received; rebuilt17's D1, which is in this build, clears exactly that.) When `hasBuilding(B)` A2 adds nothing.
(2) With A1's "+1 copy when B names itself": building a new copy of a self-naming B gives the new copy the owner's
current value `O(B)` plus its own push `N`, and each of the k existing copies `N`: total `O(B) + (k + 1) N`. A2 counts
`O(B)` (which holds the k existing copies' self-pushes `k N` and every other source), A1 counts `(k + 1) N` - together
exactly that total, nothing twice.

**Cost (A1 + A2).** `getBuildingCommerceValue` runs up to 9 times per building per city in a full value pass (5 focus
calls + 4 commerces in the general pass, `CalculateAllBuildingValues`). A1: a building WITHOUT the tag (all but 487 of
the game's ~8,350 buildings) pays one empty-vector test (begin == end) per call; a building WITH it, one pass over its
pairs (1-6 targets): an array read and, where non-zero, one array read in `getBuildingCount`. A2: every building pays
one bit test (`hasBuilding`) and, when the city lacks it, one 2-D array read. No allocation, no new cache, nothing per
turn outside the value pass. Expected turn-time change: below measurement noise (bench test (b) checks it).

**What does not change:** the production-first cascade (`AI_chooseProduction`, `AI_chooseBuilding`'s call order and
thresholds), the game rules (A1 is in `CvCityAI` only; `CvCity::getBaseCommerceRateFromBuilding100`, which the game uses
for real commerce, is NOT touched), the save format (no member, no stream field, no header), the Python API. rebuilt17's
D1 is in (T17 = T16 + D1; T18 = T17 + A1 + A2).

**Approximations (said, not hidden):**
- The term uses THIS city's commerce modifier for copies that sit in other cities (no per-city loop - the function is
  hot). The same holds for the precedent.
- `getBuildingCount` counts built copies, also a copy that is disabled (replaced) or religiously limited; those do not
  receive the bonus in play. Small over-count where replacements are common.
- Capstones and the core carriers are limited wonders (max 1 per player / world), so `AI_getBuildingCommerceValue`'s
  existing rule applies to the whole commerce value: positive in the city's 4 best cities for that commerce (rank <=
  3 + limit), NEGATIVE elsewhere. Before A1 that rule only moved the small own commerce; now it also moves the global
  term. That is the function's rule for these buildings (it is how a shrine's `GlobalReligionCommerce` is treated);
  the bench should see the capstones' value jump in the top cities and drop in the rest (test (a)).
- The tech value of techs that enable a carrier rises with it (`CvPlayerAI` 5792 values buildings through
  `AI_buildingValue`). Intended side effect.

- A2 also lifts the value of buildings named by an active civic's `BuildingCommerceChanges` in cities that lack them
  (the AI's civic value already counts that civic term for built copies, `CvPlayerAI.cpp` 14122-14125; the building
  value did not count it for unbuilt ones). Same meaning as for the capstones' targets, intended.

The reverse direction that was "left open" in the first version of this paper is A2 (decision 41).

## 3. Proof that only the value moves

A1 and A2 read `kBuilding`, `kOwner.getBuildingCount`, `kOwner.getBuildingCommerceChange`, `hasBuilding` and write only
the local `iBaseCommerceChange`. A building's value differs from rebuilt17's only if (A1) it carries the tag and the
owner has copies of a target (or it names itself), or (A2) the city lacks it and the owner's per-building change on it
is non-zero (a target of a built carrier, or of an active civic's `BuildingCommerceChanges`). Every other building's
`getBuildingCommerceValue` returns the same number as in rebuilt17 for every argument - bit-identical values. The AI's
choices follow from values, so games diverge from rebuilt17 once such a building competes (as intended).

## 4. Bench tests for the staged DLL (bench agent; nothing of this was run)

Swap with dllswap only, game closed, no other bench run alive: `python engine\dllswap.py use rebuilt18` -> "in use now:
rebuilt18 (... sha1 <section 6>)"; at the end put back what was in use (`python engine\dllswap.py use rebuilt16` or
`rebuilt17`). Every run: no HOOKERROR / Traceback, PythonErr.log 0 bytes.

- **(a) Value lines.** The T10f method (`scenarios\r14_T10_aidiag.py`, city-AI log on, values from BBAI.log "base value"
  / "final value", CvCityAI.cpp 4262 / 4354; `scn_give` so the log reaches the later focus calls), run back to back on
  rebuilt17 and rebuilt18 from the same fresh save copy. Compare in the FIRST logged turn (before choices can differ):
  1. every building that is neither a carrier nor has a non-zero owner change (`CyPlayer` has no getter: take as
     "touched" every target of a carrier the player owns and every building named by its civics'
     `BuildingCommerceChanges`, from the XML): identical value lines in every city (set equality,
     `c2c-address-order-parity`);
  2. three capstones - Capstone Deed (`BUILDING_HZ_CAPSTONE_DEED`: +1 gold on Notary's / Cadastral Office, +1 research
     on Parcel Map Office), Capstone Measure, Capstone Index - and two core carriers - Madison Avenue
     (`BUILDING_MADISON_AVENUE`: Advertising Agency, Bazaar, Grocer, Market) and the European Extremely Large Telescope
     (`BUILDING_EUROPEAN_EXTREMELY_LARGE_TELESCOPE`: Observatory): wherever they are valued, rebuilt18's value is
     higher than rebuilt17's in the player's top commerce cities (lower - negative - in the others, the limited-wonder
     rule, section 2), and the difference grows with the copies of the targets the player owns.
  3. "with and without copies": a NEW small game scenario (go14 kind NEW), one AI player, one city A with the
     capstones' gates (as T7a), queue emptied each turn, city-AI log on: turn t with 0 copies of the targets (the
     capstone's base value = rebuilt17's), turn t+1 after `changeHasBuilding` gives the targets to 3 more cities
     (rebuilt18's value up by about 4 x N x 3 x A's commerce modifier / 100 per focus, before the focus weights;
     rebuilt17's unchanged). Write the five buildings' base / final values per turn into a table.
  4. **A2, the target side:** the same NEW-game scenario, turn t+2: Capstone Deed BUILT in city A (`changeHasBuilding`),
     city C (no Notary's Office, can build one - its prerequisites given) logged: the Notary's Office value in C on
     rebuilt18 exceeds rebuilt17's by the +1 gold (base value: about 4 x 1 x C's gold modifier / 100 before the focus
     weights; GOLD focus line and general line both up), the Cadastral Office the same, the Parcel Map Office by +1
     research; in city B (which HAS a Notary's Office) nothing to compare - and a building NOT named by the deed (e.g.
     a Market) identical on both. Take the deed away (turn t+3): the Notary's Office value in C back to rebuilt17's.
- **(b) Turn time.** The same save copy, every seat AI, 20 turns on rebuilt17 then 20 on rebuilt18, back to back, nothing
  else running: mean turn time within noise (accept <= +2 %; the term costs a few array reads per tagged building).
- **(c) AI game.** 60 turns (STAGE kind, the save copy, every seat AI) on rebuilt18: no crash, no error; count the tag
  carriers built (capstones + core carriers) against the same 60 turns on rebuilt17 - expected: more on rebuilt18;
  report per civilization.
- **(d) rebuilt17's checks still hold:** rerun ENGINE_R17.md test (a) (T7a after recalculation) on rebuilt18 - PASS.
- **(e) Saves:** a save written by rebuilt18 loads in rebuilt17 and in rebuilt18; the save copy (a rebuilt16 save)
  loads in rebuilt18. (No format change; this is a sanity check.)

## 5. Install and revert (game closed, after the tests pass; decision 40.4: if rebuilt18 drags or fails, rebuilt17 alone)

    E0  DONE (the coordinator, decision 41): the tools accept the name rebuilt18. The two lines, for the record:
          tools\hz_r12.py line 31:      ENGINE_PREFIX = ('rebuilt15', 'rebuilt16', 'rebuilt17')
                                    ->  ENGINE_PREFIX = ('rebuilt15', 'rebuilt16', 'rebuilt17', 'rebuilt18')
          tools\strata_unit.py line 37: DLL_PREFIX = (..., 'rebuilt16', 'rebuilt17')
                                    ->  DLL_PREFIX = (..., 'rebuilt16', 'rebuilt17', 'rebuilt18')
    E1  python tools\integrate.py engine status
    E3  python engine\verify_dll.py rebuilt18 <a save copy> steps=iface   -> "iface PASS exports: 1302 vs 1302 names"
        (verify_dll closes Steam at its end if a bench run started it - never while a bench run is alive)
    E4  python tools\integrate.py engine use rebuilt18                    -> "in use now: rebuilt18 (... sha1 <6>)"
    E5  python tools\integrate.py check                                   -> exit 0
    then in the game: Ctrl+Shift+R once (rebuilt17's repair of values an earlier rebuilt16 recalculation doubled)
    revert: python tools\integrate.py engine use rebuilt17   (or rebuilt16)
            bench only: python engine\dllswap.py use rebuilt17

## 6. Build record

**rebuilt18 = A1 + A2** (`HZ\engine\dll\rebuilt18\`, restaged 08:50: DLL, PDB, `build18b_FinalRelease.log`,
`rebuilt18.patch` (against rebuilt17), RECIPE.txt, sha1.txt, `scripts\` = `apply_patches18global.py` + `r18patch.py` +
`build18.sh`; the same scripts in `HZ\engine\`; the first build's log kept as `build18_FinalRelease_superseded.log`).
- Tree: `T17` robocopied to `T18` (1.537 GB; C: 173 GB free before), `T18\Build\unity\Unity*.cpp` deleted (absolute
  `c2cbuild17` includes), regenerated by FBuild with `c2cbuild18` paths (checked). `T17` untouched.
- Patch: `python engine\apply_patches18global.py --src=<T18>\Sources` -> "applied already: A1", "applied: A2"; again ->
  both "applied already". Proof: a fresh copy of `T17\Sources` + the script = `T18\Sources`, 0 files differing; against
  rebuilt17 1 file changed (`CvCityAI.cpp`), **+25 / -0 lines** (`rebuilt18.patch`, 35 lines, sha1 28650a997092); no
  header changed.
- Build: `bash engine\build18.sh 18b`, 08:23:05 - 08:50:08 (incremental: `Unity3.obj` = CvCityAI), `exit=0`,
  "FBuild: OK", no compiler warning, LNK4089 as rebuilt17.
- **DLL 10,461,184 bytes, sha1 `436ee9b6258da1cc458345cafa28d47eadc9e5d4`**; PDB 83,266,560 bytes, sha1
  `44affa341667a5ee280b75988281d81e76b44a73`; log sha1 938e8ee3c63c.
- The change is in the code (function sizes from the PDBs, symaddr method): `CvCityAI::getBuildingCommerceValue`
  3,321 (rebuilt17) -> 3,545 (A1 build) -> **3,577** bytes; `AI_getBuildingCommerceValue` 379,
  `CalculateAllBuildingValues` 16,281, `AI_buildingValueThresholdOriginalUncached` 16,852,
  `CvCity::getBaseCommerceRateFromBuilding100` 1,567 - unchanged; `CvCity::recalculateModifiers` 2,559 = rebuilt17's (D1).
- Interface: `engine\pecompare.py` against the original DLL and against rebuilt17: machine same, **exports 1302 vs 1302
  names, ordinals equal, "compatible at the interface level"**. `verify_dll.py` NOT run (it closes Steam; `r14-bench`
  owns the game).
- `dllswap.py status` at restaging: "in use: rebuilt17 (... 0c6e281e9dce)" (the bench's swap), "available: rebuilt18
  10461184 bytes, sha1 436ee9b6258d". **NOT installed; game, Steam and `<mod>\Assets` not touched.**
- **SUPERSEDED** (first build, A1 only, 08:20, never run, bytes replaced in the same folder): DLL sha1
  `b1864e65999e76f4ce34e942f9409bb0d2f1d42c`, PDB sha1 `476420c70df713e10cf7a6bc85b8c9021260d4bb`, patch sha1
  78ff3999cde5 (+16 lines), build `bash build18.sh 18` 07:52 - 08:20:22 (full).
