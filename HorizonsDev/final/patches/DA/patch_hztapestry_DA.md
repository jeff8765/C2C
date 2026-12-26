# Patch of `Assets\Python\Contrib\HzTapestry.py` (round 7) for round 8 (batch DA)

For the tools engineer (install checklist item 14). Apply with a backup, together with batch DA (it reads
`Contrib\HzCrescendoData.py`); not while the game runs. Three pure insertions, each fenced
`# horizons-crescendo begin / end`; revert = remove the fenced lines. Each anchor occurs exactly once in the live file
(checked by `_work\verify_da.py`); the patched file is compiled and tested in python24.dll by `_work\py_check\
test_da.py` section 18 (the patch is taken from this file).

**Why.** Round 8's technologies share round 7's prefix `TECH_HZ_`, and round 8's story triggers
(`EVENTTRIGGER_HZ_Z[DEFG]_E<nn>_`) match round 7's story pattern. Unpatched: (1) in a game where round 7's Old Books
has not fired yet, its popup also offers the round-8 gaps, so two popups offer round-8 technologies (and round 7's
does not apply round 8's rules: no Stellar-era check, no "prerequisites held"); (2) round 7's pacer counts the ZD-ZG
stories in its eras, so round 7's cycles get longer (no clash, round-8 slots are 8r+4). Patched: round 7 offers only
its own 141 technologies (`HzCrescendoData.R7_TECHS`, listed positively, so any later round stays out) and paces only
its own stories. If `HzCrescendoData` cannot be imported, round 7 behaves exactly as before.

Known consequence: a round-7 technology needed ONLY through a round-8 gap (an owned technology requires a round-8
technology that requires a round-7 one the team lacks) is offered by neither popup; the player researches it in the
ordinary way. The round-8 Old Books then offers that round-8 technology only once its prerequisites are held.

## 1. Two helpers, before `_graph`

```anchor
def _graph():
```

```insert-before
# horizons-crescendo begin - round 8 (Contrib\HzCrescendo.py) shares the prefixes TECH_HZ_ and EVENTTRIGGER_HZ_Z
_r7Cache = None


def _roundSeven():
	"""{Type: 1} of round 7's own technologies (HzCrescendoData.R7_TECHS), or {} if that module is missing - then
	every TECH_HZ_ technology counts, as before. XML-independent data: the same on every machine."""
	global _r7Cache
	if _r7Cache is None:
		try:
			import HzCrescendoData
			_r7Cache = dict.fromkeys(HzCrescendoData.R7_TECHS, 1)
		except:
			_r7Cache = {}
	return _r7Cache


def _laterStory(sType):
	"""True for a story trigger of a later round's batch (HzCrescendoData.STORY_BATCHES: ZD ZE ZF ZG), which
	HzCrescendo paces itself."""
	try:
		import HzCrescendoData
		n = len("EVENTTRIGGER_HZ_")
		return sType[n:n + 2] in HzCrescendoData.STORY_BATCHES
	except:
		return False
# horizons-crescendo end


```

## 2. In `_graph`: only round 7's technologies are new (after the loop that collects them)

```anchor
			new[i] = (info.getGridX(), info.getGridY())
```

```insert-after
	# horizons-crescendo begin - only round 7's own technologies are round 7's gaps
	r7 = _roundSeven()
	if r7:
		for i in list(new.keys()):
			if GC.getTechInfo(i).getType() not in r7:
				del new[i]
	# horizons-crescendo end
```

(The anchor is the last line of the `for` loop; the inserted lines have ONE tab, so they run after the loop and
before `need = {}`.)

## 3. In `_stories`: skip later rounds' stories

```anchor
			iEra = _storyEra(info.getType())
			if iEra < 0:
				continue
```

```insert-after
			# horizons-crescendo begin - later rounds' stories are paced by their own module
			if _laterStory(info.getType()):
				continue
			# horizons-crescendo end
```

`_storyEra` itself is NOT changed: HzCrescendo reuses it to parse the round-8 stories.

## How to verify each change (after install, in the game's Python console or the bench)

* Change 2 (Old Books 1): `import HzTapestry; HzTapestry.resetCaches(); n, new, need, order = HzTapestry._graph()`
  then `[GC.getTechInfo(i).getType() for i in new]` - every Type is in `HzCrescendoData.R7_TECHS` (141 at most), none
  is a round-8 technology; and `HzTapestry.gapReport()` lists no round-8 Type for any player.
* Change 3 (pacer): `HzTapestry.resetCaches(); t = HzTapestry._stories()` then
  `[GC.getEventTriggerInfo(i).getType()[16:18] for i in t]` - only "ZA", "ZB", "ZC".
* Change 1 alone has no effect (two helpers); without `HzCrescendoData.py` both checks show round 7's old behaviour
  (every TECH_HZ_ technology, every Z<letter> story) - the intended fallback.
Offline the same three checks run on the live file's text in `_work\py_check\test_da.py`, section 18.
