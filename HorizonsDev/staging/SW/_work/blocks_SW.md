# Batch SW - the two fenced blocks the installer writes (for the tools agent)

`r16-py`, 2026-12-07. `tools\integrate.py` learns the round name `sunward` and writes these blocks; removal deletes
them (and the batch's files). The text between the code fences is the EXACT block, fence lines included; indentation
is tabs. Tests `W1`-`W3` of `_work\py_check\test_sw.py` read this file and run block 1 under python24.

## 1. `Assets\Python\EntryPoints\CvRandomEventInterface.py`

Place: directly after `# horizons-voyages end` (today line 7419), as round 15's block was placed after round 13's.

```python
# horizons-sunward begin - round 16 "Sunward": the swarm's pulse, the story rules, a story's gift of mass (Contrib\HzSunward.py)
######## HORIZONS SUNWARD: THE SWARM AROUND THE SUN ########
# The DLL looks these functions up by name in this module (PythonCanDo of EVENTTRIGGER_HZ_SW_PULSE and of the round-16
# stories, PythonCallback of a story choice). They import HzSunward lazily; HzSunward catches its own errors. If the
# module cannot be imported or fails: the pulse does nothing (its trigger never fires anyway), a story does NOT fire and
# a gift of mass is not given. The first failure of each is written to PythonErr.log with its traceback; later ones
# are not.
_hzSunwardFailed = []

def _hzSunwardFail(where):
	try:
		if where in _hzSunwardFailed:
			return
		_hzSunwardFailed.append(where)
		import sys
		sys.stderr.write("HzSunward wrapper %s: HzSunward could not be used - safe default; not logged again\n" % where)
		import traceback
		traceback.print_exc()
	except:
		pass

def hzSunwardPulse(argsList):
	try:
		import HzSunward
		return HzSunward.pulse(argsList)
	except:
		_hzSunwardFail("hzSunwardPulse")
		return False

def hzSunwardStory(argsList):
	try:
		import HzSunward
		return HzSunward.storyCanDo(argsList)
	except:
		_hzSunwardFail("hzSunwardStory")
		return False

def hzSunwardGiveMass(argsList):
	try:
		import HzSunward
		HzSunward.giveMassCallback(argsList)
	except:
		_hzSunwardFail("hzSunwardGiveMass")
# horizons-sunward end
```

## 2. `Assets\Config\init.xml` - inside `<bug>`, after the `horizons-voyages` block

Place: directly after `<!-- horizons-voyages end -->` (today line 121), before the `HorizonsBench` line.

```xml
	<!-- horizons-sunward begin - round 16 "Sunward": build / unit / load / net handlers, the three hooks, the Book facts, the Swarm tab -->
	<events module="HzSunward"/>
	<!-- horizons-sunward end -->
```

## Removal

Delete both blocks (fence lines included) and the batch's files. The record `("Horizons", "sunward")` stays in a save
unread; the three hooks lived in memory only, so `HzCrescendo.swarmEpilogue`, `HzCrescendoData.EXTRA_DESTINIES` and
`HzWorldwrightData.STAGES` / `SOL` are the files' own again at the next start. Round 15's ledger entries keep the
shortened `T` and two unread keys (`sw`, `sc`).
