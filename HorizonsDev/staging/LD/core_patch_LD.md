# Batch LD - changes outside the Horizons module folders

**No core XML file needs editing.** The eight existing civilizations receive their new leader through merge entries
inside `Modules/Horizons/Horizons_LD_CIV4CivilizationInfos.xml` (proof in `notes_LD.md`, section 2).

Two Python files under `Assets/Python` are touched, both by pure insertion after a unique anchor line. A tested,
idempotent helper applies them with the usual `*.pre-horizons.bak` backup (so `integrate.py uninstall` restores them):

    python "HZ\staging\LD\_work\apply_core_patch_ld.py" check     # state of each patch
    python "HZ\staging\LD\_work\apply_core_patch_ld.py" apply     # backup + insert (safe to run twice)

Tested on copies of both files: anchors found once, inserted text as below, second run reports "applied" and changes
nothing, line endings (LF) and tabs preserved.

## 1. REQUIRED - `Assets/Python/EntryPoints/CvCultureLinkInterface.py`

Why: with the game option *Culturally Linked Starts*, `CultureLink.__initRWCoordinatesList` looks every player's
civilization up in `CoordinatesDictionary`; a civilization that is not in the table prints "[ERROR] ... not defined" and
then evaluates `CoordinatesDictionary[eCivilization]` anyway -> `KeyError`, start-position assignment aborts. The table
already holds lines for many civilizations that do not exist (each guarded by `getInfoTypeForString(..., True) > -1`),
so the added lines are harmless if the module is ever removed.

Anchor (the last entry of `InitCoordinatesDictionary`, line 335 today, unique):

```
		coords.append(GeographicalCoordinate("CIVILIZATION_ARAWAK", 14.53, -75.82))
```

Insert directly after it (one tab / two tabs of indentation, as the surrounding code):

```
	# Horizons (batch LD): the four new civilizations
	if (GC.getInfoTypeForString("CIVILIZATION_HZ_SCYTHIA", True) > -1):
		coords.append(GeographicalCoordinate("CIVILIZATION_HZ_SCYTHIA", 47.480, 34.420))
	if (GC.getInfoTypeForString("CIVILIZATION_HZ_TIBET", True) > -1):
		coords.append(GeographicalCoordinate("CIVILIZATION_HZ_TIBET", 29.650, 91.100))
	if (GC.getInfoTypeForString("CIVILIZATION_HZ_POLAND", True) > -1):
		coords.append(GeographicalCoordinate("CIVILIZATION_HZ_POLAND", 50.061, 19.937))
	if (GC.getInfoTypeForString("CIVILIZATION_HZ_BENIN", True) > -1):
		coords.append(GeographicalCoordinate("CIVILIZATION_HZ_BENIN", 6.335, 5.627))
```

(Kamianka hillfort on the lower Dnieper, Lhasa, Krakow, Benin City.) The validator reports one WARN per new
civilization until this patch is installed in the live mod.

## 2. OPTIONAL (cosmetic) - `Assets/Python/Contrib/DynamicCivNames.py`

Why: under the *Dynamic Civ Names* option a monarchy led by a leader in the `femaleLeaders` tuple is called a
"Queendom", otherwise a "Kingdom". A leader missing from the tuple only gets the male wording - no error. (The live
tuple already omits several queens, e.g. Margrete, Wilhelmina, Catherine, Isabella, Salamasina.)

Anchor (unique):

```
		GC.getInfoTypeForString("LEADER_THEODORA"),
```

Insert directly after it:

```
		GC.getInfoTypeForString("LEADER_HZ_PUDUHEPA"),
		GC.getInfoTypeForString("LEADER_HZ_LADY_SIX_SKY"),
		GC.getInfoTypeForString("LEADER_HZ_ISABEL"),
		GC.getInfoTypeForString("LEADER_HZ_TOMYRIS"),
```

## Nothing else

Every other Python table that names civilizations or leaders falls back safely for unknown ones (details and line
numbers in `notes_LD.md`, section 3): RebelTypes (pre-filled empty lists), RandomNameUtils (`"DEFAULT"` entry),
Revolution / BarbarianCiv (iterate `isLeaders`), the civil-war event (no DerivativeCiv -> random civ), the Neanderthal
checks in CvEventManager (string compare only).
