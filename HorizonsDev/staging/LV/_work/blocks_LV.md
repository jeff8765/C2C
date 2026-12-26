# Batch LV - the two fenced blocks the installer writes (for the tools agent)

`r15-py`, 2026-12-06. `tools\integrate.py` learns the round name `voyages` and writes these blocks; removal deletes
them (and the batch's files). The text between the code fences is the EXACT block, fence lines included; indentation
is tabs. Test `W1`-`W4` of `_work\py_check\test_lv.py` reads this file and runs block 1 under python24.

## 1. `Assets\Python\EntryPoints\CvRandomEventInterface.py` - appended at the end of the file

Place: after the last `# horizons-... end` line (today `# horizons-atlas end`, line 7497), as rounds 8-13 did.

```python
# horizons-voyages begin - round 15 "The Long Voyages": the ledger's pulse and the story rules (Contrib\HzVoyages.py)
######## HORIZONS VOYAGES: THE LEDGER OF THE DEPARTED SHIPS ########
# The DLL looks these functions up by name in this module (PythonCanDo of EVENTTRIGGER_HZ_LV_PULSE and of the round-15
# stories). They import HzVoyages lazily; HzVoyages catches its own errors. If the module cannot be imported or fails:
# the pulse does nothing (its trigger never fires anyway) and a story does NOT fire. The first failure of each is
# written to PythonErr.log with its traceback; later ones are not.
_hzVoyagesFailed = []

def _hzVoyagesFail(where):
	try:
		if where in _hzVoyagesFailed:
			return
		_hzVoyagesFailed.append(where)
		import sys
		sys.stderr.write("HzVoyages wrapper %s: HzVoyages could not be used - safe default; not logged again\n" % where)
		import traceback
		traceback.print_exc()
	except:
		pass

def hzVoyagesPulse(argsList):
	try:
		import HzVoyages
		return HzVoyages.pulse(argsList)
	except:
		_hzVoyagesFail("hzVoyagesPulse")
		return False

def hzVoyagesStory(argsList):
	try:
		import HzVoyages
		return HzVoyages.storyCanDo(argsList)
	except:
		_hzVoyagesFail("hzVoyagesStory")
		return False
# horizons-voyages end
```

## 2. `Assets\Config\init.xml` - inside `<bug>`, after the `horizons-deeptime` block

Place: directly after `<!-- horizons-deeptime end -->` (today line 118), before the `HorizonsBench` line. It must come
after `HzHistory` only for tidiness: `HzVoyages` imports `HzHistory` itself when it registers its Book facts.

```xml
	<!-- horizons-voyages begin - round 15 "The Long Voyages": load / game-start handlers, the Landfall rule, the Book facts, the Voyages tab -->
	<events module="HzVoyages"/>
	<!-- horizons-voyages end -->
```

## Removal

Delete both blocks (fence lines included) and the batch's files. The record `("Horizons", "voyages")` stays in a save
unread; `HzCrescendo._RULES["landfall"]` is the file's own again at the next start (nothing of round 8 was written).
