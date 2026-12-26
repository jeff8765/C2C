# horizons-grandeur begin - the Ages of Glory, the round-11 story pacer and prospectors (Contrib\HzGrandeur.py)
######## HORIZONS GRANDEUR: AGES OF GLORY, STORIES, PROSPECTORS ########
# The DLL looks these functions up by name in this module. Each imports HzGrandeur lazily; HzGrandeur catches its own
# errors, and nothing can leave these functions. If the module cannot be imported or fails: no Age is proclaimed and
# nothing is placed (EVENTTRIGGER_HZ_LG_PULSE never fires anyway), the surveyors' question is not asked, and a round-11
# story does not fire (review LG 2026-11-28: NOT "unpaced" - every weight -1 story of the era window would come at
# once). The first failure of each wrapper is written to PythonErr.log with its traceback; later ones are not.
_hzGrandeurFailed = []

def _hzGrandeurFail(where):
	try:
		if where in _hzGrandeurFailed:
			return
		_hzGrandeurFailed.append(where)
		import sys
		sys.stderr.write("HzGrandeur wrapper %s: HzGrandeur could not be used - safe default; not logged again\n" % where)
		import traceback
		traceback.print_exc()
	except:
		pass

def hzGrandeurPulse(argsList):
	try:
		import HzGrandeur
		return HzGrandeur.pulse(argsList)
	except:
		_hzGrandeurFail("hzGrandeurPulse")
		return False

def hzGrandeurStoryTurn(argsList):
	try:
		import HzGrandeur
		return HzGrandeur.storyTurn(argsList)
	except:
		_hzGrandeurFail("hzGrandeurStoryTurn")
		return False

def hzGrandeurCanAsk(argsList):
	try:
		import HzGrandeur
		return HzGrandeur.canAsk(argsList)
	except:
		_hzGrandeurFail("hzGrandeurCanAsk")
		return False

def hzGrandeurCanSend(argsList):
	try:
		import HzGrandeur
		return HzGrandeur.canSend(argsList)
	except:
		_hzGrandeurFail("hzGrandeurCanSend")
		return False

def hzGrandeurDoSend(argsList):
	try:
		import HzGrandeur
		HzGrandeur.doSend(argsList)
	except:
		_hzGrandeurFail("hzGrandeurDoSend")

def hzGrandeurDecline(argsList):
	try:
		import HzGrandeur
		HzGrandeur.doDecline(argsList)
	except:
		_hzGrandeurFail("hzGrandeurDecline")

def hzGrandeurAskHelp(argsList):
	try:
		import HzGrandeur
		return HzGrandeur.getAskHelp(argsList)
	except:
		_hzGrandeurFail("hzGrandeurAskHelp")
		return u""
# horizons-grandeur end
