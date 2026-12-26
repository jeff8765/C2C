# Batch LG: round 7's Prospectors leave round 11's map resources alone (payload of `_work\apply_core_patch_lg.py`)

Coordinator's ruling (2026-11-28) and WM's notes ("The running game" 7): round 7's question (`HzTapestry.py` section 8)
takes every map resource whose Type begins with `BONUS_HZ_` - after round 11 that includes batch WM's 14 - and in a game
where it has not been asked yet it would place them, under improvements too once free plots run out. Two fenced
insertions make `HzTapestry._newMapBonuses()` (the set of that question: its gate `_missing`, its placement
`_doProspect`, round 9's wait `HzFirmament._roundSevenFirst`) leave out every Type of `HzGrandeurData.PROSPECT`. The
exclusion is data-driven: the list is the one LG's own prospectors place, generated from WM's `prospect_WM.tsv`.
Without `HzGrandeurData` (round 11 removed) the set is exactly as before.

`HzTapestry.py` is a PACK file of batch TX: TX's script rewrites it at every install, DA's and BA's scripts patch it,
and LG's script (it runs after them, BATCHES order) patches it again; `gather_final()` of the script gives final/'s
copy the same insertions (round 9's BA rule).

```file
Assets/Python/Contrib/HzTapestry.py
```

```anchor
def _newMapBonuses():
```

```insert-before
# horizons-grandeur begin - round 11 (Contrib\HzGrandeur.py) places batch WM's map resources by its own rules and after
# its own question (never under an improvement): this question leaves them out of its set
def _hzWithoutRoundEleven(lBonuses):
	"""lBonuses without the map resources of HzGrandeurData.PROSPECT; unchanged when that module is missing."""
	try:
		import HzGrandeurData
		skip = {}
		for entry in HzGrandeurData.PROSPECT:
			skip[entry[0]] = 1
	except:
		return lBonuses
	out = []
	for iBonus in lBonuses:
		if GC.getBonusInfo(iBonus).getType() not in skip:
			out.append(iBonus)
	return out
# horizons-grandeur end


```

```file
Assets/Python/Contrib/HzTapestry.py
```

```anchor
		_newBonusCache = out
```

```insert-before
		# horizons-grandeur begin - round 11's map resources are not this question's (see _hzWithoutRoundEleven)
		out = _hzWithoutRoundEleven(out)
		# horizons-grandeur end
```
