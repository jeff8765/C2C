# Round 21, worker E: the property solver (items E1, E2)

Items: `engine/perf21/items_E.py` (r21patch format). Switch bits in `GC.getHZ_PERF21_OFF()`: **16 = E1 off**, **128 = E2 off**.
Both are **result-identical** (same objects, same order, same arithmetic). The two items are independent: either can be applied, or switched off, without the other.
Line numbers below are for the unpatched `c2cbuild21\Sources`.

## How the solver's turn works

`CvGame::doTurn` -> `CvPropertySolver::doTurn` (CvPropertySolver.cpp:552):
1. `resetPropertyChanges`: clears every object's "change" record.
2. `gatherGlobalManipulators`: one `CvPropertyManipulators` per property info (crime, water and air pollution, disease, tourism, ...).
3. `gatherAndSolve` (:521):
   - `gatherActiveManipulators` (:390) visits **every object of every type** in enum order: game, teams, players, cities (102), units (2,356), plots (30,832). For each object, `callInstantiateGlobalManipulators` (:383) instantiates **all global manipulators** (every property's sources, interactions and propagators). It does this per object because each manipulator carries a `GameObjectType`, and `isActive` filters by that type plus an optional `<Active>` expression. After that, the object's own manipulators (`foreachManipulator`: terrain, feature, improvement, route, bonus for a plot; buildings and so on for a city; unit type and promotions for a unit) are instantiated in the same way.
   - `instantiatePropagator` (:290): `isActive` is already evaluated first, then the target list is built (`getTargetObjects`). The r15 P3 change keeps a context only if it has 2 or more targets. Contexts with 1 target are dropped, but where they stood is recorded, because the old correct pass read a "front" of cache1 that included their pushes.
   - Then three phases: propagators, then interactions, then sources. Each phase is predict -> `computePredictValues` -> correct -> `applyChanges` and goes through `std::map<const CvGameObject*, CvProperties>`.
4. The propagators (CIV4PropertyInfos.xml) are the same pattern for crime, water pollution, air pollution and disease:
   - CITY -> PLOT, NEAR 1 (city diffuses to the 3x3 around it)
   - PLOT -> CITY, SAME_PLOT (each plot -> the city on it; the source plot is the only target almost everywhere, so the context is dropped)
   - PLOT -> PLOT, NEAR 1, with an `<Active>` expression (owned, or not ocean) and for some a `<TargetCondition>`

   So every plot, every turn: 4 SAME_PLOT target lists, plus 2 to 4 rect target lists of 9 plots each on land or owned plots.

## What is slow and why

Profile `bench/perf14/runs/prof_p14_c2932_newturn.txt`: the solver is 44.6 % of the window, gather 32.8 %, `getTargetObjects` 23 %, ntdll (heap) 18 % self, `CvMalloc` 13.4 %.

- **`bst::function` copied by value at every level** (CvPropertyPropagator.cpp:104 -> CvGameObject.cpp:558 `enumerateRelatedCond` -> :519 `foreachRelatedCond` (wraps the functor in `bind(callFuncIf, _1, pExpr, func)`) -> :614/:496 `foreachRelated` -> :573 `foreachNear` -> per rect plot :564 `foreachOn` -> :356 `foreach`). Every signature takes `bst::function<...> func` by value. Under VC7.1, boost 1.55 cannot prove a bind functor nothrow-copyable (no type-trait intrinsics), so it never uses the small-object buffer: **every copy is a heap allocation**. A conditional functor copy is 2 allocations, because the bind holds an inner function. By estimate this is about 5 allocations per SAME_PLOT list, about 27 per NEAR list, and about 2M allocate/free pairs per turn on the Giant map. This matches the 31 % ntdll + CvMalloc.
- **VC7.1 `vector::clear()` frees the storage** (toolkit `<vector>`:742, `clear() { _Tidy(); }`). Consequences:
  - The r15 target buffer `g_hzPropagatorTargets.clear()` (CvPropertySolver.cpp:296) reallocates up to 7 times for every 10-target list.
  - `m_aPropagatorContexts.clear()` (:534), and the same for interactions (:541) and sources (:548), means the context vectors regrow from zero every turn, about 28 reallocations for about 100k contexts. Each reallocation copy-constructs every propagator context with its 2 heap vectors (profile: `_Uninit_copy` 1.4 %, `_Destroy` 0.8 %).
- **Context temporaries**: `push_back(PropertyPropagatorContext(..., g_hzPropagatorTargets))` (:300) builds a temporary with 2 heap vectors, copies it (2 more) and frees the temporary. Through `insert`/`_Insert_n` (`<vector>`:810) a third copy (`_Tmp`) is made.
- `hzDoCorrect` (:136): `std::vector<int> aiCorrect = getCache2(); aiCorrect.resize(n)` allocates for every context.
- Not touched: the `std::map` (4.9 % self / 6.1 % incl.), the BoolExpr evaluations, and the rect iterator (`increment` 1.1 % self).

## What the patch does

**E1** (bit 16). New non-virtual `CvPropertyPropagator::hzGetTargetObjects`, plus two non-virtual helpers on `CvGameObjectPlot` (`hzEnumerateOnCond`, `hzEnumerateNearCond`; they need `m_pPlot`).
- Covered case: a PLOT or CITY source, PLOT or CITY targets, and relation NEAR or SAME_PLOT. This is every propagator in the XML. Every other case calls the old `getTargetObjects` unchanged.
- How: it pushes the source, takes `pObject->getPlot()`, and either walks `m_pPlot->rect(d, d)` with the same `foreach_` and the same iterator (NEAR), or looks at that one plot (SAME_PLOT). It pushes the plot itself (PLOT) or its city if it has one (CITY), whenever the target condition is absent or `evaluate` is true.
- `instantiatePropagator` calls it unless bit 16 is set.

**E2** (bit 128):
- `g_hzPropagatorTargets` and the three context vectors are emptied with `erase(begin(), end())`, which keeps the capacity.
- The propagator context is pushed empty (made from a never-written, file-static empty target list, so no vector is copied) and then filled in place by new non-virtual `PropertyPropagatorContext::hzSetTargets`. Its body is the 3-argument constructor's body.
- `hzDoCorrect` uses a file-static buffer refilled by `assign(n, 0)`.

What is changed:
- Header changes are non-virtual member functions only: `CvGameObjectPlot`, `CvPropertyPropagator`, `PropertyPropagatorContext`.
- No data member is changed, no virtual is added, and the save format is untouched. `CvPropertySolver`, which is a member of `CvGame`, is not changed at all.
- Touching `CvGameObject.h` recompiles most of the tree.

## Why the results are identical

**E1.** The old path for the covered cases:
- **PLOT source:** `CvGameObjectPlot::foreachRelated` (relation != WORKING) -> base `CvGameObject::foreachRelated`. NEAR -> virtual `foreachNear` = `CvGameObjectPlot::foreachNear` on the plot itself. SAME_PLOT -> `foreachOn` on the plot itself.
- **CITY source:** `CvGameObjectCity::foreachRelated` (not TRADE / WORKING) -> base. City overrides neither `foreachNear` nor `foreachOn`, so the base versions call `getPlot()->foreachNear / foreachOn`, which is the city's plot object. For a plot, `getPlot()` returns `this`. That is why the patch always uses `getPlot()`, and it keeps the base's NULL check.
- **Per rect plot:** `CvGameObjectPlot::foreachOn`. PLOT -> `func(this)`. Otherwise `foreach(eType)`, where CITY -> `if (getPlotCity()) func(city->getGameObject())`. Here `func` is `callFuncIf` (`if (pExpr->evaluate(o)) addToVector(o)`), or `addToVector` when there is no condition.
- `foreachRelatedCond` and `enumerateRelatedCond` are not overridden anywhere. `foreachOn` and `foreachNear` are overridden only by `CvGameObjectPlot`, which has no subclass. `getPlotCity()` is a const lookup.

The new code does the same sequence:
- the same rect iterator, so the same plots in the same order, including the centre plot and any wrap duplicates
- the same pushes, at the same pointer addresses (the const and non-const `getGameObject` return the same member)
- the same `evaluate` calls on the same objects in the same order

So `g_hzPropagatorTargets` is identical element by element. Everything downstream (the r15 drop decision, `g_iHzPropagatorCap`, the record of dropped contexts, context order, predict / correct / front) is therefore unchanged.

**E2.**
- `erase(begin(), end())` and `clear()` both leave an empty vector; only the capacity differs.
- The pushed context: the 3-argument constructor with an empty list sets `m_pPropagator` and `m_pObject` and leaves the vectors empty. `hzSetTargets` then runs that constructor's body exactly (copy the targets, reserve, push `getValueByProperty` in order). The resulting element is equal member by member, at the same position.
- `m_aiCache2` is only ever copied (`doCorrect`, `hzDoCorrect`; no other user in the tree), so it is always empty. The old `aiCorrect` was therefore n zeros, and `assign(n, 0)` gives n zeros. Every `getCorrect` (Spread, Gather, Diffuse) writes every index anyway.
- The `addChange` loop is identical.
- File-static state cannot be read stale: the correct buffer is refilled before each use, and the empty list is const.

r15 P3 (`hzDoCorrect`, the dropped-context record, `correctPropagators`' front) is untouched. Its inputs (the order of `instantiatePropagator` calls and the target lists) are identical.

## Self-test done

- Applied with `--check`, then for real, on `C:\Users\jeffr\HorizonsStore\engine\perf21_scratch_E\Sources`. A second check reports "applied already".
- Diff reviewed by hand.
- **Compiler check passed.** Setup: a fresh complete copy of `c2cbuild21\Sources`, with items_A (A0, A1) applied and then E1 and E2.
- `perf21/syntaxcheck.sh` (the tree's VC++ 2003, `/Zs`) reports **OK, 0 warnings** for:
  - the touched files: CvPropertySolver.cpp, CvPropertyPropagator.cpp, CvGameObject.cpp
  - files that include the changed headers: CvPropertySource.cpp, BoolExpr.cpp, CvGame.cpp
- No `EXTRA_FI` was needed.

## Expected saving

E1 removes nearly all `bst::function` heap traffic in the gather; what is left is the rect walk, the BoolExpr evaluations and the `push_back`. My guess is that `getTargetObjects` drops from 23 % to about 5 % of the window. E2 removes the regrowth copies, the temporary copies, the target-buffer regrowth and the correct-buffer allocations: about 3 to 4 % more.

**Estimate: about 20 % of the profiled window, roughly 0.35 to 0.5 s per turn of the solver's about 0.9 s on the Giant game.** This is estimated from the profile and allocation counts, not measured. A perf14-style run with `HZ_PERF21_OFF` = 0 versus 16 | 128 will show the real number.

## Risks

- E1 duplicates the semantics of `foreachOn` / `foreach(CITY)` for PLOT and CITY targets. If someone later changes `CvGameObjectPlot::foreachOn` or `foreach`, the fast path would not follow. Comments point at this.
- `GC.getHZ_PERF21_OFF()` is read for every propagator instance (an inline cached getter, so cheap). Flipping it mid-game is safe, because both paths give the same result.
- Memory: the context vectors keep their capacity, a few MB at most (about 100k contexts x 40 bytes, plus the source contexts).

## Rejected / not drafted

- **Skip objects or contexts whose values are all zero.** Not provably identical, so not drafted:
  - (a) A Diffuse context with source 0 and a negative neighbour does change values.
  - (b) A zero-change `addChange` still creates a map entry, and `getPredictValue` (map `operator[]`) returns the entry's value for an object with an entry but **0 and inserts** for one without. Dropping zero contexts can therefore change the predicted values that fill r15's front (the first `iCap` values read by every propagator's `getCorrect`), for objects that carry another property's zero entry.
  - (c) The zero test needs the target values, so the target list must be built anyway.

  Possible saving: a large share of the remaining gather and predict/correct, maybe 0.1 to 0.2 s per turn after E1/E2. Only worth it if the owner accepts small differences in crime, pollution and disease spread.
- **Direct 8-neighbour enumeration instead of `rect` for distance 1.** The rect costs about 1.4 % self. Matching its exact order and wrap / duplicate behaviour is risk for almost no gain.
- **Replacing the `std::map`** (about 6 %). This can only be identical if the pointer-order iteration in `computePredictValues` / `applyChanges` (whose side effects reach `propagateChange` / `eventPropertyChanged`) and the insert-on-read `getPredictValue` semantics are reproduced exactly. It is a possible later item (for example a hash map plus a sort before the two walks), not drafted now.
- **"Evaluate isActive before building the target list."** Already the case in this engine (`instantiatePropagator` :292).
- **Per-object-type pre-filtered global manipulator lists.** Small (`instantiateManipulators` self 0.9 %), and relation-based sources bypass the type filter, so it is not a simple filter.
- **Caching target lists across turns.** Ownership, cities, improvements and terrain change the lists and conditions, and the invalidation cannot be proved complete.
