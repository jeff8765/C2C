# Patch of `Assets\Python\Contrib\HzTapestry.py` (round 7) for round 9 (batch BA)

Applied by `staging\BA\_work\apply_core_patch_ba.py` (with batch BA; after round 8's DA patch of the same file; not
while the game runs). Two pure insertions, each fenced `# horizons-firmament begin / end`; revert = remove the fenced
lines. Each anchor occurs exactly once in round 7's staged file AND in the installed (DA-patched) file, and neither
touches a DA insertion (checked by `_work\verify_ba.py`; the patched file is loaded and run in python24.dll by
`_work\py_check\test_ba.py`, which takes the patch from this file).

**Why** (`staging\BR\prospectors_BR.md` section 1, binding): round 7's Prospectors place every map resource whose Type
begins with `BONUS_HZ_` - so in a game where round 7's question has not been asked yet, THAT question places round 9's
14 resources of open space too. Decision 11's guarantee (the first copy of each near an existing orbital city) must
then hold as well. Patched: for every resource of its set that is in `HzFirmament.LODES` and has no copy, round 7's
`_doProspect` first places that copy through `HzFirmament.firstCopy` (after the engine's count is drawn, before the
uniform copies - the order of round 9's own callback), and the copy counts against the engine's count (round 7
subtracts `getNumBonuses` already). Nothing else of round 7 changes: its other resources, its texts, its report (the
first copy is the first entry of the resource's list, so round 7's report points at it when the plot is revealed).
If `HzFirmament` cannot be imported, round 7 behaves exactly as before.

## 1. The helper, before `_doProspect`

```anchor
def _doProspect(argsList):
```

```insert-before
# horizons-firmament begin - round 9 (Contrib\HzFirmament.py): the first copy of each of its resources near a habitat
def _firstCopy(scan, iBonus, lPlaced):
	"""For a resource of round 9's list (HzFirmament.LODES) that has no copy: one copy in the work radius of an
	orbital city (prospectors_BR.md 3.2). Does nothing for any other resource, or when HzFirmament is missing."""
	try:
		import HzFirmament
	except:
		return
	try:
		HzFirmament.firstCopy(scan, iBonus, lPlaced)
	except:
		_log("doProspect: first copy")
# horizons-firmament end


```

## 2. In `_doProspect`: the first copy, after the count, before the uniform copies

```anchor
				wanted[iBonus] = iCount
```

```insert-after
				# horizons-firmament begin - round 9's first copy near a habitat (counted below with the others)
				_firstCopy(scan, iBonus, placed[iBonus])
				# horizons-firmament end
```

(The anchor is inside the `try:` of the loop over the resources; the inserted lines have four tabs. The very next line
of round 7, `iCount -= MAP.getNumBonuses(iBonus)`, then counts the first copy as standing, so the uniform copies
make up the rest of the engine's count.)

## How to verify (after install, in the game's Python console or the bench)

* `import HzTapestry, HzFirmament; HzTapestry._firstCopy` exists; in a game where round 7's question is pending,
  choice 1 leaves, for every resource of `HzFirmament.LODES` with ground, one copy inside the work radius of an
  orbital city when any such city reaches that ground (test P4 of `prospectors_BR.md`).
* Without `HzFirmament.py` round 7 places exactly what it placed before (offline: `_work\py_check\test_ba.py`,
  section "round 7 without HzFirmament").
