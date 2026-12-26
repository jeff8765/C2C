# Batch NT - how a capstone's FreePromoTypes reaches a unit (read in the engine source, 2026-11-14)

`SRC` = `HZ\engine\c2c\Sources`.

## Answer

**Only to units for which the promotion is valid.** The engine checks each unit against the promotion's
unit-combat list (plus domain, map category, game options, obsolete tech) before it grants anything. No
`FreePromotionCondition` is needed. One trap: a promotion with an EMPTY unit-combat list goes to EVERY unit that
has a combat type - so every tradition promotion must list its `UnitCombats` (batch NT does).

## The chain

1. `CvCity::addProductionExperience` (`SRC\CvCity.cpp` 3278-3294): after the city's free XP, it loops over
   every building the city has (`getHasBuildings()`), skips disabled ones (`isDisabledBuilding`), and calls
   `assignPromotionsFromBuildingChecked(building, pUnit)` (3291). Called when a unit is finished in the build
   queue (`popOrder`, 15640), for conscripts (`initConscriptedUnit` 4333, `emergencyConscript` 19487),
   property-spawned units (`doPropertyUnitSpawn` 24052) and from Python (`CvEventManager.py` 529, 1337, 2341,
   2671, 2688).
2. `CvCity::assignPromotionsFromBuildingChecked` (`SRC\CvCity.cpp` 23236-23253): for each `FreePromoType`,
   `if (unit->canAcquirePromotion(ePromotion, Promote | ForFree))` (23241), then the optional
   `FreePromotionCondition` BoolExpr is evaluated on the unit (23246-23247; absent = true), then
   `unit->setHasPromotion(ePromotion, true)` (23249) - the bool overload, whose default is `bFree = true`
   (`SRC\CvUnit.h` 1567), so the promotion is recorded as free.
3. `CvUnit::canAcquirePromotion` (`SRC\CvUnit.cpp` 19215-19620) with `bForFree`: fails if the unit already has
   it (19221), if `isPromotionValid(ePromotion, true)` fails (19238), if obsolete (19268), if the unit has no
   combat type (19274), on `iLevelPrereq` (19284 - NOT skipped for free grants), on map categories of plot and
   unit (19293), on `NotOnDomainTypes` (19372-19377), and - also NOT skipped for free grants - on the previous
   rank of a promotion LINE (19401-19413). Skipped for free grants: `PromotionPrereq` / `PromotionPrereqOr1/2`
   (19298) and `TechPrereq` / line tech (19470).
4. `CvUnit::isPromotionValid(ePromotion, bFree = true)` (`SRC\CvUnit.cpp` 19622-19760): game options (19634-19648);
   spies only if `SS_ENABLED` (19629; `Assets\XML\GlobalDefinesAlt.xml` 133 sets it to 1); disqualified combats
   (`NotOnUnitCombatTypes`, 19698-19704); then **the qualification test** 19709-19726:
   `bool bValid = bFree;` and for each qualified combat `bValid = false; if (isHasUnitCombat(combat)) { bValid =
   true; break; }`. The qualified list is the promotion's `UnitCombats` plus its line's `UnitCombatPrereqTypes`
   (`CvPromotionInfo::setQualifiedUnitCombatTypes`, `SRC\CvInfos.cpp` 4577-4602). `isHasUnitCombat` counts the
   unit's primary combat AND its sub-combats. So: list non-empty -> the unit must have one of them; list empty ->
   `bValid` stays `bFree` = true -> every unit qualifies.
5. Later keep-checks (`CvUnit::checkPromotionObsoletion` 30871 -> `canKeepPromotion` 31097-31577) treat the grant
   as free (`isPromotionFree`), so they skip tech and prerequisite-promotion tests; the unit keeps the tradition
   through upgrades as long as its new type still has a qualifying combat (else it is removed, 30912-30915).

Scope reminder (ENGINE_FACTS_R8_UNITS 5.3): units BUILT (or drafted) in the capstone's city only; we do not set
`bApplyFreePromotionOnMove` (that would hand it every turn to every unit standing in the city, `CvCity::doPromotion`
20155-20184). The AI values the capstone a little higher without a condition: `CvCityAI.cpp` 5153-5163 counts a
free promotion x3/2 when it has no `FreePromotionCondition`, x1 with one.

## How NT keeps the traditions capstone-only

Without a `TechPrereq` any qualifying unit could also PICK the promotion with experience (canAcquirePromotion
without `bForFree` checks only tech / prerequisites, and a promotion with neither is open to all). NT therefore
gives every tradition `<TechPrereq>TECH_DUMMY</TechPrereq>` - the mod's own idiom for building-only promotions
(`PROMOTION_ARCHER_TRADITION`, `PROMOTION_TATTOO`, `PROMOTION_WEATHER_FORECAST_*`, `PROMOTION_CULTURE_*` all do this
and are handed out by buildings). Free grants skip the tech (19470, 19681), so the capstone still gives it.
Traditions are NOT in a promotion line (a line rank above 1 would be refused even as a free grant, 19401).

### Proof that TECH_DUMMY does not block the free grant (every step read, `SRC\CvUnit.cpp`)

Every place on the grant and keep paths that tests the promotion's technology is guarded by the free flag:

| step | where | tech test | guarded by |
|---|---|---|---|
| grant check | `CvCity::assignPromotionsFromBuildingChecked` `CvCity.cpp` 23241 calls `canAcquirePromotion(e, Promote \| ForFree)` | - | - |
| flags -> bools | `canAcquirePromotion(e, flags)` 19201-19213: `bForFree = flags & ForFree` | - | - |
| validity | `canAcquirePromotion` 19238: `isPromotionValid(ePromotion, bForFree)` | `isPromotionValid` 19681-19695: TechPrereq and line PrereqTech | `if (!bFree)` - skipped |
| acquire | `canAcquirePromotion` 19470-19484: TechPrereq and line PrereqTech | | `if (!bForFree)` - skipped |
| other gates in canAcquirePromotion | 19221-19468, 19486-19619 | none touches a technology except ObsoleteTech (19268) | traditions have no ObsoleteTech |
| set | `setHasPromotion(e, true)` (bool overload, `bFree` default true, `CvUnit.h` 1567) 21152-21162: `canKeepPromotion(e, true, false)`; 21182-21197 re-runs `canAcquirePromotion` only for equipment / afflictions | see next row | - |
| keep | `canKeepPromotion(e, bAssertFree = true)` 31126-31136: `bIsFreePromotion = true`; its only tech tests are ObsoleteTech (31198) and `isPromotionValid(e, bIsFreePromotion, true)` (31547) | 19681 | free -> skipped |
| free bookkeeping | 21216-21218 `setPromotionFreeCount(e, 1)`; saved and loaded as "FreePromoCount" (23187-23190, 21896-21907) | - | - |
| later keep-checks | `checkPromotionObsoletion` 30908-30910: `canKeepPromotion(e, isPromotionFree(e), true)` -> free count 1 -> free | 19681 | free -> skipped |
| upgrade | `CvUnit::convert` 1338-1340: `setHasPromotion(e, true, pUnit->isPromotionFree(e), true)` - free status carried to the new unit | 19681 | free -> skipped |

So nothing on the path asks whether the team knows TECH_DUMMY. The traditions' TechPrereq is checked only when a unit tries to EARN the promotion with experience (`bForFree` false), which is exactly what it is there to block. Live proof of the same idiom: `PROMOTION_ARCHER_TRADITION` (TechPrereq TECH_DUMMY) is granted by the live building `BUILDING_EFFECT_TRADITION_ARCHERY` (Bronze Working); likewise `PROMOTION_TATTOO` (Tattoo Parlor, Tattooer) and `PROMOTION_WEATHER_FORECAST_*` (Weather Station).

**For the validator's author:** in batch NT, `<TechPrereq>TECH_DUMMY</TechPrereq>` on the 20 `PROMOTION_HZ_TRADITION_*` is an INTENTIONAL gate ("free grant only, never earned"), not dead content. A promotion with TECH_DUMMY that some live or staged building names in `FreePromoTypes` should not be counted as an error (suggested rule: error only when no building grants it).

## The exact block a capstone carries (behind `USE_TRADITION = True`)

```xml
<FreePromoTypes>
	<FreePromoType>
		<PromotionType>PROMOTION_HZ_TRADITION_<THREAD></PromotionType>
	</FreePromoType>
</FreePromoTypes>
```

No `FreePromotionCondition`, no `bApplyFreePromotionOnMove`. **Placement matters**: `BuildingInfo` in
`Assets\XML\Schema\C2C_CIV4BuildingsSchema.xml` (735 ff.) is an ordered sequence; `FreePromoTypes` is element 1024,
right after `bDamageAllAttackers` / `iDamageToAttacker` and right BEFORE `MapCategoryTypes` (1025),
`UnitCombatRetrainTypes`, `UnitCombatProdModifiers`. Emit it immediately before `<MapCategoryTypes>` (or where that
would be). The reader itself (`SRC\CvBuildingInfo.cpp` 3045-3069) resolves the Type with `GetInfoClass`. `<THREAD>` = ARENA BRUSH STAGE TALE INN LENS FLASK MINE WHEEL WING SEAL SHADOW WALL BELL ALTAR BEAST GROVE
CLOUD HOME MIND. Which units qualify: `HZ\staging\NT\traditions_NT.tsv`.
