# horizons-worldwright begin - the round-12 story pacer (Contrib\HzWorldwright.py)
######## HORIZONS WORLDWRIGHT: THE STORY PACER OF THE ROUND-12 STORIES (batch KE) ########
# The DLL looks this function up by name in this module (PythonCanDo of KE's triggers). It imports HzWorldwright
# lazily; HzWorldwright catches its own errors. If the module cannot be imported or fails, the story does NOT fire
# (review LG 2026-11-28: an unpaced weight -1 story fires at once together with every other one of its era window).
# The first failure is written to PythonErr.log with its traceback; later ones are not.
_hzWorldwrightFailed = []

def _hzWorldwrightFail(where):
	try:
		if where in _hzWorldwrightFailed:
			return
		_hzWorldwrightFailed.append(where)
		import sys
		sys.stderr.write("HzWorldwright wrapper %s: HzWorldwright could not be used - safe default; not logged again\n" % where)
		import traceback
		traceback.print_exc()
	except:
		pass

def hzWorldwrightStoryTurn(argsList):
	try:
		import HzWorldwright
		return HzWorldwright.storyTurn(argsList)
	except:
		_hzWorldwrightFail("hzWorldwrightStoryTurn")
		return False
# horizons-worldwright end
