# Round 10 "Strata" - why rebuilt8-e1 plays another game, and the fix (agent r10-eng-core1, 2026-11-17)

`R10\` = `HZ\content\r10\`; `S\` = the canonical tree `HZ\engine\c2c\Sources` (rebuilt7g = S + `engine\apply_patches7g.py`,
which touches only CvInfos.cpp, so S's line numbers are rebuilt7g's outside CvInfos.cpp). Written as the work goes.
No game, no bench, no install.

## 1. Verdict

**Cause (found by reading; the game proof is the bench run of section 6):** not a logic change of core1, but an
ADDRESS-DEPENDENT ORDER in the unchanged engine, which core1's larger `CvPlot` (and any other heap change) shifts.

* `CvUnitAI::AI_explore` (S\CvUnitAI.cpp 16281) walks a `CvReachablePlotSet` (16305) in the iteration order of its
  `stdext::hash_map<CvPlot*, CvReachablePlotInfo>` (S\CvReachablePlotSet.h 78). For each plot it draws MAP random
  numbers in that order: `getMapRandNum(4, "AI make explore faster ;)")` (16329, a draw that decides whether the
  second one happens) and `getMapRandNum(250 * ..., "AI explore")` (16349). The best value wins after an unstable
  `algo::sort` (16391; ties keep the walk order).
* The walk order of that hash map is set by the plots' ADDRESSES: the VC7.1 hash of a pointer is
  `(size_t)_Keyval ^ 0xdeadbeef` (`Build\deps\Microsoft Visual C++ Toolkit 2003\include\xhash` 70-72, used by
  `hash_compare::operator()` 130-132) and the bucket is its low bits (`_Hashval`, 576-582).
* core1 makes `CvPlot` 40 bytes larger (the layer block after `m_pagingHandle`: 2x short type, 2x short progress,
  2x int hash, 2x int cache round, 2x bool + padding, one pointer, two unsigned masks). Plot k then lies at
  `base + k * (S + 40)` instead of `base + k * S`: every plot's bucket changes, the explorer walks the plots in
  another order, each plot gets another random number, the explorer picks another target (player 1's UNIT_GUIDE
  8195: (69,43) instead of (69,42) in det1) and the map random stream (feature growth uses it too) splits. That is
  exactly the bench's picture: identical map and units at creation, the first difference an AI explorer's step, then
  features (two plots in det1; the forest / jungle near Karakorum in the big save).
* Independent support already in the bench data (`ENGINE_CORE1_RUN.md`, run B): **under rebuilt7g itself** adding the
  option ENTRY to the XML (one more GameOptionInfo, nothing reads it) changed det1's game (gold 981 -> 909). Nothing
  but the heap layout changes with such an entry, so the engine's games already depend on where things lie in
  memory. rebuilt7g reproduces itself only because the same DLL with the same XML allocates the same addresses.

Consequence for the acceptance rule of decision 26: a DLL that changes `sizeof(CvPlot)` (or the heap before the map)
can never play rebuilt7g's game, whatever its logic. The fix makes the order independent of addresses; the parity
reference is then `rebuilt7h` = rebuilt7g + the fix alone, built beside rc3 (section 4).

Predictions for the bench's two running splits (so their results can confirm or refute this page):
* split 1, `rebuilt8-gfxprobe` det1: its probe block also enlarges `CvPlot` (at the end) -> it **diverges too**,
  in the same way (an AI explorer of the first turn). If it does NOT diverge, this page is wrong about the cause.
* split 2, the random-stream probe: the first different draw is inside an `AI_explore` of player 1 in turn 380
  ("AI make explore faster" / "AI explore"); every draw before it equal.

**Split 1 came in (ENGINE_CORE1_RUN.md "Narrowing 2", 01:03): rebuilt8-gfxprobe splits at exactly e1's place - as
predicted.** The bench reads it as "older than core1: the build tree", because the probe's CvPlot block sits
elsewhere. That inference does not hold: the probe ALSO enlarges `CvPlot` (`apply_patches8probe.py` P-A1: members
appended at the end of the class, among them the proxy-host pointer `m_pVisualHost`), and what matters is the STRIDE
of the plot array, not where in the class the bytes go. So split 1 cannot tell "tree" from "stride"; both rebuilt8
builds share both. The tree question is settled without a game in section 3 (function-size comparison of rebuilt7g
against rebuilt7h, which has rebuilt7g's stride), the stride question by run P1 of section 6.

## 2. Item 1 - everything of `apply_patches8core1.py` that runs with the option off and no layers

Line numbers: the build copy `scratchpad\c2cbuild8core\Sources` as of rc1 (core1 + core2 + ai + gfx) where given,
else the patch id of the script.

| patch | runs with option off, no layers | can it change a result or the random stream? |
|---|---|---|
| 1a constants | compile time only | no |
| 1b enum: option 95 at the END, 16 land-use marks | compile time; no array in the DLL is sized by an option constant (every option array uses `GC.getNumGameOptionInfos()`: CvInitCore.cpp 131 / 172 / 594 / 675, CvGame.cpp 192 / 201 / 527, the save code 1772 / 2017) | no. `isOption(95)` with the entry missing returns false through `getOption`'s bounds check (CvInitCore.cpp 1145-1154) |
| 1c / 1d Python enum values | one more value in `GameOptionTypes` | no (Python reads it by name only; heap only) |
| 1e mark names registered as info types | 16 entries in the type-name map at load | no rule reads them; heap only |
| 1f `CvInitCore::read` forces option 95 OFF before the saved array | only when the XML holds the entry | no (det runs start new games; the old-save test (c) passed) |
| 2a-2e `CvImprovementInfo`: 4 members + 2 vectors, ctor, checksum (flag only when true), read (optional tags), merge | load time | no: untagged XML gives the same values; the asset checksum is unchanged (rc1 recipe); **the class is larger: heap layout changes** |
| 2f / 2g `setupLayers` after post-load caching | load time; logs only for tagged types | no |
| 2h Python getters | binding objects at start-up | no; heap only |
| 3a `CvPlot` layer block (40 bytes) | every plot | **YES, through the address order of section 1** (no value changes) |
| 3b / 3c / 3d ctor, uninit, reset | every plot: pointer NULL, slots empty | no |
| 3e / 3f `setRevealed` un-reveal / reveal | calls `clearRevealedComplementaryImprovements` / `updateRevealedComplementaryImprovements`; both return at once (`m_aeRevealedCompImprovement == NULL`, slot 0 empty) | no (no call order changes: they are inserted before `pCity->setRevealed`, which does not depend on them) |
| 3g map trade | the same guard, nothing done | no |
| 3h / 3i save read / write | absent element = empty; nothing written without layers | no (the run A roundtrip passed) |
| 3j `CvTeam::resetPlotAndCityData` | returns at once | no |
| 4a-4e mutator (`setImprovementType` -> `changeImprovementInLayer(0, ...)`) | every improvement change | no: layer 0 runs the rebuilt7g statements in the same order (`startLayerUpgradeTimer(0)` = the three rebuilt7g lines; `stopLayerUpgradeTimer(0)` = the one line; zobrist toggle unchanged for layer 0; the new `updateLayerMarks()` writes two cache members only) |
| 4f / 4g-4i read accessors, Python | not called by the game with no layers | no |

No core1 line calls a random function (`RandNum`, `getSorenRand`, `getMapRand`, `AsyncRand`, `CvRandom`: no hit in
any of the four round-10 scripts), none returns early on a rebuilt7g path, none reorders existing calls. The only
effect with the option off is MEMORY LAYOUT (3a, plus heap sizes from 1c-1e, 2a, 2h).

The same review for the other three scripts (they run in rc3 too): no random call; the only pointer-keyed containers
they add are in `CvPlot::validateMapLayers` (core2; `std::map<const CvArea*>` / `<const CvPlotGroup*>`, a debug
validator called only by the test scenarios, writes text); no other iteration over a pointer-keyed container.

## 3. Item 2 - the base

The RECIPE claim (e1 = S + 7g + core1) is proven for the TREE: the rc1 tree regenerated from S equals the build
copy (rc1 page section 1), and the e1 objects were compiled from S + 7g + core1. rebuilt7g's own build copy
(`...\d822031d...\scratchpad\c2cbuild7`) no longer exists, so its tree cannot be diffed; its notes
(`HZ\engine\NOTES_REBUILT7.md` 374) say it was S + 7g in that copy, incrementally (Unity7 only). A control build of S + 7g only
is replaced by a cheaper proof that needs no game: rebuilt7h (S + 7g + det) has rebuilt7g's `CvPlot` and differs only
in the two CvReachablePlotSet files, so every function that neither is one of them nor inlines a plot-set operation
must have the SAME code size in both PDBs. Tools: `R10\engine\parity\symsizes.ps1` (every function and its size from a
PDB, dbghelp only) and `R10\engine\parity\symdiff.py` (compares two tables by function and class).
* rebuilt7g against rebuilt8-e1, for scale: 43,953 / 44,042 functions, 43,754 equal, 183 of another size (core1's
  own functions, the boost.python bindings, and many 1-3 byte changes from the other `sizeof(CvPlot)` in plot-array
  arithmetic, e.g. `CvMap::plotByIndex` 60 -> 59, `CvMap::plot` 205 -> 192), 16 / 105 on one side only.
* **rebuilt7g against rebuilt7h: 43,953 / 43,954 functions, 43,944 of the 43,947 common ones of EQUAL size; the
  other 3 are `CvReachablePlotSet::Populate`, `::enumerateReachablePlotsInternal`, `::findCachedPlotSet`; only on one
  side: the 6 / 7 instantiations of the hash map type itself (`hash_compare<CvPlot*>` vs `CvReachablePlotHash`) and
  the new hash function.** So canonical + 7g IS rebuilt7g's source and toolchain (to the resolution of function
  sizes): the base is not the cause, and no control build is needed. Tables: `scratchpad\sym\7g.tsv`, `7h.tsv`,
  `e1.tsv`, `rc3.tsv`.

## 4. Fix D1 - `R10\engine\apply_patches8det.py` (new script; core1 unchanged)

* The plot sets hash a plot by its COORDINATES (a mixed `x * 73856093 ^ y * 19349663`, then two xor-shifts and a
  multiply, so the low bits that pick the bucket are well spread); plots of one bucket keep the address order, which
  within the one plot array is the index order whatever `sizeof(CvPlot)`. Type `CvReachablePlotMap`
  (CvReachablePlotSet.h), hash `CvReachablePlotHash::operator()` (CvReachablePlotSet.cpp); 9 anchored patches, only
  in those two files, which no other script touches. Every `CvReachablePlotSet` (80 mentions outside its own files: CvUnitAI.cpp 69, CvCity.cpp 3,
  CvCityAI.cpp 3, CvWorkerService.cpp 3, CvSelectionGroup.cpp 2 - explore, pillage, attack, workers, city AI) now walks a layout-independent order.
* It changes the AI's tie order against rebuilt7g (same rules, same distribution of choices, another walk): a game
  under the fix is not rebuilt7g's game. Hence the reference build **rebuilt7h = S + 7g + det**, and rebuilt8 is
  judged against it. The user starts a new game (memory `new-game-after-mod`), so the installed game does not care.
* `apply_patches8core1.py` is NOT changed (section 2 found nothing to fix in it), so there is no
  `apply_patches8core1.e1.py`; its sha1 stays 5700239e.
* Other address-ordered spots left as they are (UNVERIFIED whether they ever decide a game; run P1 tests them
  together): `CvUnit::collateralCombat` (S\CvUnit.cpp 23764-23800, `std::map<CvUnit*, int>`; only ties of
  `HP * (1 + rand)` are decided by unit address), `CvPropertySolver` (`std::map<const CvGameObject*, ...>`, plots
  in index order, cities / units by heap address; property changes are sums). If P1 fails, these are the next
  suspects, in that order.

## 5. rc3 = rebuilt7g + det + core1 + core2 + ai + gfx (rc2 folded in)

* rc2 (built 2026-11-16 23:29, DLL sha1 7e56bdd5, `dll\rebuilt8-rc2\`, no PDB kept) is SUPERSEDED and never to be
  tested. Its change (decision 24 item 2: a complementary build may not clear the feature the primary needs; the D2
  hover line) is in rc3 unchanged; `ENGINE_RC1.md` section 1b describes it.
* rc3 to-do of decision 25 done in core2's hover (T2): `TXT_KEY_STRATA_UPGRADE_WAITS` is also printed for a waiting
  COMPLEMENTARY upgrade (layer upgradable, the target allowed on the tile, `canUpgradeImprovementInLayer` false
  because a land-use mark of another layer refuses it). Text only.
* Tree proof: S + 7g + det + core1 + core2 + ai + gfx regenerated from scratch equals the build copy (`diff -rq`:
  no difference); against the rc2 tree exactly CvReachablePlotSet.h / .cpp (det) and CvGameTextMgr.cpp (the hover)
  differ; the det files are byte-identical in the rc3 and 7h trees.
* Builds (2026-11-17, both `exit=0`, started together 01:08:41, FBuild -j6 each):
  - `rebuilt7h` (`R10\engine\dll\rebuilt7h\`, full build in its own copy `scratchpad\c2cbuild7h`, end 01:41:50,
    33 m 06 s): DLL 10,326,016 bytes (= rebuilt7g's size), sha1 468032d4c5ad721172a200508381badab6af8223; PDB
    82,471,936 bytes, sha1 f97394de83b9. Warnings: `CvPlayer.cpp(7226) C4244` and `LNK4089` only.
  - `rebuilt8-rc3` (`R10\engine\dll\rebuilt8-rc3\`, incremental in `scratchpad\c2cbuild8core`, end 01:40:36,
    31 m 53 s): DLL 10,391,552 bytes, sha1 b1a184b308ac5106fc21de363a68e5aced99de04; PDB 82,979,840 bytes, sha1
    5a9a4dab072b. Warning: `LNK4089` only (CvPlayer.cpp was not recompiled).
  - `pecompare.py` against rebuilt7g, both: 1302 = 1302 exports, ordinals equal, the same 10 import DLLs with the
    same function counts: "compatible at the interface level"; .text virtual 7,765,050 -> 7,765,354 (7h) /
    7,815,610 (rc3). Reports `pecompare_vs_7g.txt` beside each DLL; recipes `RECIPE.txt`, scripts in `scripts\`.

## 6. The game runs that decide (for `r10-bench`; game closed, restore after every run)

Stage `R10\engine\dll\rebuilt7h\` and `R10\engine\dll\rebuilt8-rc3\` (DLL + PDB) to `HZ\engine\dll\rebuilt7h\` and
`HZ\engine\dll\rebuilt8-rc3\`; add `'rebuilt7h'` and `'rebuilt8-rc3'` to `KNOWS_AUTOMATE_PERFORM` (`engine\dllswap.py`
83). Then, in this order (each a det1 of 2 turns first, as in `C1\run\detdump.sh`; full lengths only after a pass):

| run | what | pass |
|---|---|---|
| P0 | rebuilt7h det1 twice | identical (7h is deterministic) |
| P1 | rebuilt7h det1 with the option ENTRY installed (`xmlstage.sh in`) against P0 (entry absent) | identical: the heap layout no longer decides the game (under rebuilt7g the same pair differed, 981 vs 909 gold) |
| P2 | `parity8.py rebuilt8-rc3 <SAVE> ref=rebuilt7h steps=save,roundtrip,det1,det2 tag=rc3a` (entry absent), then run B's det1 / det2 with the entry installed (`tag=rc3b`) | `ALL PASS` |
| P3 | the split-1 check (optional, if `rebuilt8-gfxprobe` did not diverge): nothing - then section 1 is wrong and the bench's split 2 result decides the next step |

If P1 fails, the remaining address-ordered spots of section 4 are next (a further det build); if P1 passes and P2
fails, the cause is in the round-10 code after all and the split-2 probe on 7h / rc3 names the draw.

After P2 passes, the rest of `ENGINE_RC1.md` section 4 runs on rc3 (its staging list and commands name rc3).

## 7. Decision 28: controls C0 / C1 and the hunt for reading (B) (2026-11-17, from 01:45)

The patch-by-patch reading of core1 is complete as written in section 2 (nothing found besides layout). rc3 and
rebuilt7h were already built (section 5) when decision 28 arrived; neither is to be staged until this section is
settled.

### 7.1 sizeof(CvPlot) of the builds (from their PDBs, `R10\engine\parity\typesize.ps1`)

| build | CvPlot | CvImprovementInfo | CvUnit | CvCity |
|---|---|---|---|---|
| rebuilt7g (installed) | 544 = 17 x 32 | 628 | 1432 | 2132 |
| rebuilt8-gfxprobe | 580 = 4 x 145 | 628 | 1432 | 2132 |
| rebuilt8-e1 | 584 = 8 x 73 | 676 | 1432 | 2132 |
| rebuilt7h | 544 | 628 | 1432 | 2132 |
| rebuilt8-rc3 | 600 = 8 x 75 | 676 | 1432 | 2132 |
| C1 (planned) | 548 = 4 x 137 | 628 | 1432 | 2132 |

The two rebuilt8 strides DIFFER (580 / 584), as the coordinator asked to check. Why that does not rule out (B):

* The bucket of plot k is `((base + k * stride) ^ 0xdeadbeef) & mask` (xhash 72, 576-582); the walk is by bucket,
  then by address (insert keeps a bucket sorted, xhash 350-364). The plot array is one `new CvPlot[numPlots()]`
  (S\CvMap.cpp 111), a block of 11-13 MB: an aligned large-block allocation plus a constant header and the array
  cookie, so the LOW bits of its base are the same in every build (reasoned, UNVERIFIED by measurement) and only
  `stride mod (mask + 1)` changes the walk. rebuilt7g's 544 is a multiple of 32: for every plot set with
  up to 32 buckets ALL plots fall into ONE bucket and the walk is the index order. 580 and 584 are not (580 = 4 mod 32,
  584 = 8 mod 32): 8 or 4 buckets, interleaved. Small sets (mask 3, up to about 16 plots) walk the same in all
  three builds; mask 7: rebuilt7g = e1 (584 = 0 mod 8), probe different; mask 15 and up: all three different.
  So most explorers of turn 1 (small range-3 sets) agree in every build, and only a set above a size threshold splits.
* The draw that decides is `AI_exploreRange` (S\CvUnitAI.cpp 16423-16600; the explore AI calls it first, 5130):
  ONE `getMapRandNum(10000, "AI Explore")` per candidate plot in walk order (16538), value divided by 1 + distance
  (16545), largest after an unstable `algo::sort` (16563) wins. The NUMBER of draws does not depend on the order, so
  the stream is equal before and after - exactly the bench's split-2 finding ("the random stream is still equal when
  the UNIT_GUIDE picks (69,43)") - while each plot gets another number. A one-step pick among few nearby plots can
  coincide in two different walks (e1 and probe chose the same neighbour); identical turn-380 dumps then follow,
  because nothing else differed in turn 1.
* Against (A): from turn 381 e1 and probe differ from EACH OTHER (bench: 4 player lines, 11 units, 15 plots). With the
  option off and no layers neither e1's core1 code nor the probe code does anything to the game (section 2; probe:
  every hook is identity without proxies), so under (A) - a common base fault - e1 and probe would keep playing the
  same game. Under (B) their different strides make them part as soon as a bigger plot set is walked. The turn-381
  split therefore points to (B).

### 7.2 Candidates for (B) in the unchanged source (file and line in S\)

1. **`CvReachablePlotSet`** = `stdext::hash_map<CvPlot*, CvReachablePlotInfo>` (CvReachablePlotSet.h 78), walked with
   per-plot map randoms by `CvUnitAI::AI_exploreRange` (16445-16538) and `CvUnitAI::AI_explore` (16305-16349), ties by
   walk order after `algo::sort` (16391, 16563). 80 other uses walk it too (CvUnitAI 69, CvCity 3, CvCityAI 3,
   CvWorkerService 3, CvSelectionGroup 2). FIRST SUSPECT; fixed by `apply_patches8det.py` (section 4).
2. `CvUnit::collateralCombat` (CvUnit.cpp 23764-23800): `std::map<CvUnit*, int>`, ties of `HP * (1 + rand)` broken by
   unit heap address (not by sizeof(CvPlot)). Rare ties.
3. `CvPropertySolver` (`std::map<const CvGameObject*, CvProperties>`, CvPropertySolver.h 22): cities / units in heap
   address order; the changes are summed. Unlikely to decide.
4. Not candidates (checked): `PlotMissionTargetMap` (hash_map on `const CvPlot*`, CvPlayerAI.h 688: find only, never
   walked); `g_attackOddsCache` (std::map, CvSelectionGroupAI.cpp 268: find only); `cachedTargets` (std::map<CvPlot*>,
   CvUnitAI.cpp 17075, walked at 17101: address order = index order whatever the stride); the path generator
   (CvPathGenerator.cpp 1770-1773: priority queue by cost only, ties by insertion order, no address); `plotValueSortPredicate`
   (CvUnitAI.cpp 81-85: a strict order on the value). No address comparison or address-keyed hash elsewhere
   (`hash_map` / `hash_set` / `unordered_*` keyed on a pointer: only the two above).

### 7.3 Controls

* **C0** = S + `engine\apply_patches7g.py` only (tree proven equal to a fresh S + 7g by `diff -rq`), built in
  `scratchpad\c2cbuild7h` after its two det files were put back. Byte comparison with the installed rebuilt7g:
  `R10\engine\parity\pesame.py` (all sections; the debug directory timestamps and PDB GUID masked). **Result (02:19, `exit=0`, `R10\engine\dll\rebuilt8-ctl0\`,
  sha1 2f2433a3ae69, 10,326,016 bytes = rebuilt7g's size, CvPlot 544): THE SAME MACHINE CODE AS rebuilt7g. (A) IS OUT.**
  Every section has rebuilt7g's size. The differing bytes, all explained (`pesame_vs_7g.txt`, `pereloc_vs_7g.txt`,
  tool `R10\engine\parity\pereloc.py`): `.text` 1,247 slots, EVERY ONE a relocated absolute address moved by +-4,
  none an instruction; the reason is one `.rdata` string, the `__FILE__` path of the build copy
  (`...\scratchpad\c2cbuild7\Sources\CvAllocator.cpp` vs `...\c2cbuild7h\...`, one character longer), which
  shifts the 2.3 KB of strings behind it by 4 bytes (`.rdata` +0x47b65 - +0x48414; with the 4-byte shift applied
  that region is identical up to where the padding takes the shift back); `.reloc` 252 bytes = the moved pointer
  slots of that region; `.data` 39 bytes = the anonymous-namespace hashes `?A0x...` of 5 RTTI names; the header /
  debug directory timestamps and the PDB GUID. No constant, no compiler option, no code differs.
* **C1** = C0 + `R10\engine\apply_patches8ctl1.py` (one unused `int` at the end of CvPlot, set in the constructor,
  never read or saved: CvPlot 548), full build in `scratchpad\c2cbuildctl1`. **Built (02:20, `exit=0`, `R10\engine\dll\rebuilt8-ctl1\`, sha1 6093cb127a37, CvPlot 548 from its PDB). NEEDS A
  GAME RUN** (7.4).
* Prediction from 7.1: C1 leaves rebuilt7g at the same first-turn place, and its turn-380 dump equals the PROBE's
  (548 and 580 are both 4 mod 32, so every plot set with up to 32 buckets walks the same in C1 and the probe).

### 7.4 The det1 runs wanted (bench, `e1_detdump.py`, det1, 2 turns, option entry NOT installed)

Stage `R10\engine\dll\rebuilt8-ctl1\` (and, for the fix, `rebuilt7h\` and `rebuilt8-rc3\`) to `HZ\engine\dll\...`
with their PDBs; add the names to `KNOWS_AUTOMATE_PERFORM`. Compare each with `bench\out\e1n_det1_7g` and
`e1n_det1_e1` / `e1n_det1_gfx`:

| run | DLL | decides | expected under (B) |
|---|---|---|---|
| N3a | rebuilt8-ctl1 | does a 4-byte CvPlot change alone move the game? | YES: splits from 7g in the first turn (an explorer's step); turn-380 dump most likely equal to the probe's (548 = 580 mod 32) |
| N3b | rebuilt7h | the fix: 7g's layout, coordinate order | another game than 7g by design (new tie order); then P0 / P1 of section 6 |
| N3c | (only if N3a splits) rebuilt7h with the option ENTRY installed, and rc3 against rebuilt7h | the fix makes the game layout-independent; rc3 = 7h | P1 identical; P2 `ALL PASS` |

C0 needs no game run: its code is rebuilt7g's (7.3). If N3a does NOT split, (B) is wrong as well and the next step is
a random-call trace build (draw name, caller, plot) of C0 and C1, my call.

### 7.5 After P0 failed (decision 30): what can vary from RUN TO RUN, and the draw trace

**The det patch itself** (coordinator's reading checked against xhash): the bucket is `CvReachablePlotHash(plot) &
_Mask` (xhash 576-582), growth is linear (one bucket split per insert past `size / bucket_size`, xhash 298-345),
inserts keep a bucket sorted by the comparator (350-364) = plot address = index order within the one plot array. For
the same sequence of inserts the walk is the same in every run, whatever the heap. What decides the CONTENT:
`Populate` (CvReachablePlotSet.cpp 239-282) starts from `m_group->plot()` or, when a cached set is extended, from the
plots at the old range in walk order; `enumerateReachablePlotsInternal` follows the movement rules. Deterministic, as
long as the set handed out belongs to the group that asks.

**Where the DLL's memory comes from:** every `new` / `new[]` of the DLL goes to the EXE's allocator
(`operator new` -> `CvMalloc` -> `gDLL->newMem`, CvAllocator.cpp 55-78 and 912-955; `malloc` only before `gDLL`
exists). So units, groups, cities, plot sets, path nodes share one heap with the exe's own threads (graphics,
sound, loading). What that heap does is not in our source (UNVERIFIED which Windows heap / LFH); a heap whose
allocation ORDER depends on other threads, or the Windows 8+ low-fragmentation heap with its randomised slot choice,
gives small objects other addresses in every run. The plot array (11-13 MB, one block) is not affected in its low bits.

**Run-to-run candidates, ranked by how early they act in a new game** (S\ = canonical tree):

| # | site | why it can vary between runs | first acts |
|---|---|---|---|
| 1 | plot-set CACHE: `CvReachablePlotSet::findCachedPlotSet` (CvReachablePlotSet.cpp 190-230) keys an entry by the GROUP POINTER (`m_group == pGroup`, plus flags and border range). Every plot set is cachable by default (CvReachablePlotSet.h 54, `bCachable = true`), two entries, cleared only at the start of `CvUnitAI::AI_update` (CvUnitAI.cpp 218); sets made by city AI / worker service (CvCity, CvCityAI, CvWorkerService) survive until the next unit update | a group that is deleted and a NEW group that the heap places at the same address get the OLD group's set (other position, its opaque "explored" marks of `AI_exploreRange` 16452-16457) - whether that happens depends on the heap's reuse of the address | turn 1: explorers, settlers splitting from stacks, units joining / leaving groups |
| 2 | the walk order of every plot set in rebuilt7g / e1 / rc1 (section 1) - run-stable only while the plot array's low address bits are; fixed in 7h | heap layout of the big block (stable in practice) | turn 1 |
| 3 | `CvUnit::collateralCombat` (CvUnit.cpp 23764-23800): `std::map<CvUnit*, int>`, ties broken by unit address | unit addresses (heap) | first collateral attack |
| 4 | `CvPropertySolver` (CvPropertySolver.h 22: `std::map<const CvGameObject*, CvProperties>`): cities / units in address order; changes are summed, so only clamping or order-dependent caps would show | heap | first property turn (crime, disease) |
| 5 | zobrist values from the ASYNC generator (CvPlot.cpp 121-139): used as hash KEYS (plot groups, movement caches), equality only as far as read; a collision would differ per run | the exe seeds the async generator (UNVERIFIED with what) | map creation |
| 6 | Python: `UnitNameEventManager.py` 281 and `CvTopCivs.py` 54-55 use Python's own `random` (time-seeded): unit NAMES and a screen only, no draw of the game's generators; Python dicts / sets keyed by objects (address hashes) in event code: not reviewed (UNVERIFIED) | Python heap addresses, time seed | turn 1 (unit names) |
| 7 | time: `CvGame.cpp 8495` reseeds Soren with `timeGetTime()` ON LOAD only with `GAMEOPTION_COMBAT_NEW_RANDOM_SEED` (not in a new det game; matters for big-save runs if that option is on); `GetTickCount` only for graphics / viewport timing (CvGame.cpp 2228, CvViewport.cpp 296); `CvPlayer.cpp 11857` seconds played (display) | clock | load |
| 8 | async generator in AI: CvCityAI.cpp 3771 / 3949 / 4224 / 4240, CvPlayerAI.cpp 5068-5447 / 6391 / 6522 - all behind `bAsync` (UI hints for the human) or diplomacy text; CvUnit.cpp 6275 effect graphics | async seed | UI only |

No threads in the DLL (`CreateThread`, `_beginthread`, OpenMP: no hit); no unseeded `rand()` (CvCity.cpp 18078
seeds it right before). Sorts: every `algo::sort` / `std::sort` without a predicate sorts ints / ids / pairs of
ints (CvPlayerAI.cpp 1474 group priority + id, CvCityAI.cpp 4063 / 4266, CvUnitAI.cpp 27217), not pointers.

Reading so far: candidate 1 is the only pointer-keyed CHOICE that acts in the first turns and is not fixed; the
trace decides. If the first differing trace line lies in a plot-set walk of a unit that just split or merged, it is
candidate 1 (fix: key the cache by group ID + plot + a generation counter, or clear it when a group is deleted).
If it lies in Python or in the exe (caller RVA outside the DLL's functions), the variation is outside our code - then
it is a property of the engine and decision 30's fallback applies.

**The draw trace (diagnostic, never installed for play):** `R10\engine\apply_patches8trace.py` hooks
`CvRandom::get` (so direct `getSorenRand().get()` callers are caught) and names the caller of `getSorenRandNum` /
`getMapRandNum`. One line per draw of the two synchronised generators: `n, gen (S / M), range, result, seed after,
game turn, player whose turn is active (first isTurnActive, -1 none), caller RVA (look up with the PDB), label`.
64 KB static buffer, flushed at every turn change, every 8192 lines and at exit. Async and other generators are not
traced. Builds: `rebuilt7g-trace` (7g + trace, the control) and `rebuilt7h-trace` (7g + det + trace) - 7.6.

**How the bench switches it on:** an environment variable set by `bench.py` does NOT reach the game, because Steam
(already running) starts the exe with its own environment. So the DLL also looks for a FILE SWITCH: at the first
random draw after the DLL is loaded it reads `<folder of the loaded DLL>\..\HorizonsDev\bench\rng_trace_on.txt`,
i.e. `<mod>\HorizonsDev\bench\rng_trace_on.txt` for the installed DLL; its FIRST LINE is the full path of the trace
file to write (e.g. `<mod>\HorizonsDev\bench\out\<run>\rng_trace.txt`; the folder must exist). No switch file (and no
`HZ_RNG_TRACE` variable): no trace. Per run: write the switch file with that run's path, start the game, delete the
switch file after the game ended (a non-trace DLL ignores it). The trace adds a few heap allocations of the CRT at
the first draw (the FILE object; the buffer is static) - the same in every traced run, so traced runs compare with
traced runs, not with untraced ones. Compare two traces: `fc` / `diff` of the files; the first differing line names
the draw; its caller RVA -> function with `HZ\engine\symaddr.ps1`-style lookup (or I map it from the PDB).

### 7.6 Trace builds (2026-11-17, both `exit=0`, 02:29 - 03:00)

| DLL | recipe | sha1 | size |
|---|---|---|---|
| `R10\engine\dll\rebuilt7g-trace\` | canonical + 7g + trace (control: is 7g stable?) | dcad0034fa31 | 10,334,208 |
| `R10\engine\dll\rebuilt7h-trace\` | canonical + 7g + det + trace | 44c5bb1508ff | 10,334,208 |

Both trees proven equal to a fresh application of their scripts; warnings C4244 + LNK4089 only; `pecompare.py`
against rebuilt7g: compatible at the interface level; CvPlot 544 in both (the trace adds no member to any game class).
Recipes, sha1, logs and the scripts as used beside each DLL. Not run here (no game): the switch file reading and the
trace lines are UNVERIFIED until the first bench run; the name tool was tested on a synthetic trace.

**Runs wanted:** each DLL det1, 2 turns, at least three times (the variation came in 1 of 2 pairs), each with its own
trace file, e.g. `<mod>\HorizonsDev\bench\out\<run>\rng_trace.txt`; the switch file written before each start and
deleted after. Compare the traces of the same DLL line by line; for the first differing line, name the caller with
`powershell -ExecutionPolicy Bypass -File R10\engine\parity\tracenames.ps1 -Dll <that DLL> -Trace <trace> -Out <named>`
(adds `function+offset` to each line). If the traces of one DLL are identical while the game still differs, the
variation draws nothing (decision or order without a draw), and the next step is a state dump at the player-turn
boundary, not a trace.

### 7.7 Trace 1 results (decision 33) and the fix of the trace (version 2)

**(B) is PROVEN** (bench T3, `ENGINE_CORE1_RUN.md` "Trace 1"): `rebuilt8-ctl1` (rebuilt7g + one unused int in CvPlot,
CvPlot 544 -> 548, nothing else) leaves rebuilt7g at the known place (UNIT_GUIDE 8195 on (69,43), `T 380 fp=08d0e5d6`)
with the probe's and e1's turn-380 dumps, as predicted in 7.1 (548 = 580 mod 32). The size of CvPlot alone changes
the game. Reading (A) was already out (C0 = rebuilt7g's machine code).

**Why the trace version 1 killed the game.** Version 1 opened the trace at the FIRST call of `CvRandom::get` on ANY
generator after the DLL was loaded, and then, still inside that call, read `GC.getGamePointer()`.
`CvRandom::get` is exported (CvRandom.h 20, `DllExport`) and the exe owns CvRandom objects of its own; the first call
comes from the exe during start-up, and `GC` is `*gGlobals` with the NULL check deliberately removed
(CvGlobals.h 2225-2232, `gGlobals` starts NULL, CvGlobals.cpp 68). If the exe draws before the globals exist, that
read is a NULL access - inside the very call that had just written the header. That fits all three facts: the file
holds the header, no draw line (no game generator was ever reached), and the footer `# end, 0 draws traced` (written
by the trace's own `atexit` handler when the process ended after the fault; the trace code has no exit, assert or
abort of its own). Without the switch the same first call returned before touching `GC` (the open failed first),
which is why the no-switch run played normally. (Reasoned from the source; the exe's call order is UNVERIFIED.)

**Version 2** (`apply_patches8trace.py`, same folders, new sha1 in the RECIPEs):
* `CvRandom::get` touches nothing while not armed: one int and two pointer compares
  (`g_iHzRngTrace > 0 && (this == g_pHzRngSoren || this == g_pHzRngMap)`), no `GC`, no file, no call.
* ARMING happens only inside `CvGame::getSorenRandNum` / `getMapRandNum`, i.e. in a member of a live game, and only
  when `isFinalInitialized()` is true: then the globals, the game, its generators and the player statics exist. The
  switch file is read there, once per DLL load; the armed game's two generators and the game are remembered.
* The per-draw writer reads only the remembered game (turn) and the players (only when
  `CvPlayerAI::areStaticsInitialized()`); no `GC` access at all.
* `CvGame::reset` and `CvGame::uninit` DISARM (pointers cleared before the game state goes); the next final-initialised
  game arms again and appends to the same file ("# armed at game turn ...", "# disarmed after ... draws").
* `atexit` is registered once. Consequence: draws of the map-generation phase (before final initialisation) are not
  in the trace; the det runs start identical anyway (bench: creation identical), and the trace begins at the first
  draw of the first processed turn.

**First game after a change (rebuilt7h: fp=2f4ce387 once, in the FIRST run after staging; fp=19e5ba21 twice
after).** Plausible from the source: the game's result depends on heap addresses (7.5 row 1 and rows 3-4: the plot-set
cache keyed by group address, collateral ties, the property solver's maps), and the DLL allocates from the exe's
heap, which the exe shares with its loading / graphics work. A first start after a new DLL or XML differs in what
the exe does before the game: the exe's GlobalDefines cache (`gDLL->createGlobalDefinesCacheObject("GlobalDefines.dat")`,
CvXMLLoadUtilitySet.cpp 159) is rebuilt when the XML changed, the Windows file cache is cold for a newly copied DLL
and FPK / shader files, and timing-dependent threads allocate in another order. Any of these leaves another heap,
which the address-keyed sites can turn into another game. Nothing in the DLL reads file times (`GetFileTime`,
`_stat`, `FILETIME`: no hit); C2C does not cache its own XML beyond that GlobalDefines object.
**Cheap test for the bench:** with one DLL (best `rebuilt7h-trace` with the switch, so the first differing draw is
named): stage it, then run det1 2 turns three times IN A ROW without any swap in between (runs a, b, c; `n2run.sh` puts
rebuilt7g back after every run, so these three need a runner that does not), then swap to
rebuilt7g and back and run once more (run d). Prediction if the cold start matters: a differs from b = c, and d
equals a or b depending on whether the swap makes the start "cold" again (a file copy with a new time = cold). If
a = b = c, the variation is not a first-run effect but random per run (LFH slot choice), and the trace's first
differing line decides between row 1 and the others.

**Version 2 builds (2026-11-17 04:05, both `exit=0`, C4244 + LNK4089 only, pecompare vs rebuilt7g compatible; trees
proven equal to fresh applications; script sha1 7e218d689711):** `rebuilt7g-trace` sha1 0deb76eb7413 (10,330,112
bytes), `rebuilt7h-trace` sha1 dc82bed6948e (10,334,208 bytes), same folders, version 1's sha1 kept in the RECIPEs as
superseded. (A first version-2 compile failed on a string escape in the patch script - "newline in constant" - fixed
in the script and rebuilt.) The switch file and the bench procedure of 7.5 are unchanged.
