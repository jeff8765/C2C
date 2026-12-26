# horizons-crescendo begin - the destinies' pulse, the round-8 story pacer, the Old Books 2, the Great Filters (Contrib\HzCrescendo.py)
######## HORIZONS CRESCENDO: PULSE, STORY PACER, OLD BOOKS 2, GREAT FILTERS ########
# The DLL looks these functions up by name in this module. Each imports HzCrescendo lazily; HzCrescendo catches
# its own errors, and nothing can leave these functions. If the module cannot be imported or fails:
#   the pulse (EVENTTRIGGER_HZ_DA_PULSE): False - nothing is granted, the trigger never fires;
#   the story pacer (PythonCanDo of the round-8 stories EVENTTRIGGER_HZ_Z[DEFG]_E<nn>_<NAME>): True - an unpaced
#   story is better than one that never comes;
#   the Old Books 2 (EVENTTRIGGER_HZ_DA_OLD_BOOKS_2, EVENT_HZ_DA_OLD_BOOKS_2_1 / _2): not possible, nothing
#   granted, empty help;
#   the Great Filters (batch DF): no offer, no warning, no trial, "we were ready" not possible, nothing recorded;
#   hzCrescendoPrepared (prepared-city story choices, batch ZF): not possible;
#   hzSwarmEpilogue (batch DS's Epilogue): not possible.
def hzCrescendoPulse(argsList):
	try:
		import HzCrescendo
		return HzCrescendo.pulse(argsList)
	except:
		return False

def hzCrescendoStoryTurn(argsList):
	try:
		import HzCrescendo
		return HzCrescendo.storyTurn(argsList)
	except:
		return True

def hzCrescendoCanOldBooks(argsList):
	try:
		import HzCrescendo
		return HzCrescendo.canOldBooks(argsList)
	except:
		return False

def hzCrescendoCanDefer(argsList):
	try:
		import HzCrescendo
		return HzCrescendo.canDefer(argsList)
	except:
		return False

def hzCrescendoDoOldBooks(argsList):
	try:
		import HzCrescendo
		HzCrescendo.doOldBooks(argsList)
	except:
		pass

def hzCrescendoOldBooksHelp(argsList):
	try:
		import HzCrescendo
		return HzCrescendo.getOldBooksHelp(argsList)
	except:
		return u""

def hzFilterOffer(argsList):
	try:
		import HzCrescendo
		return HzCrescendo.filterOffer(argsList)
	except:
		return False

def hzFilterCanDecline(argsList):
	try:
		import HzCrescendo
		return HzCrescendo.filterCanDecline(argsList)
	except:
		return False

def hzFilterWarn(argsList):
	try:
		import HzCrescendo
		return HzCrescendo.filterWarn(argsList)
	except:
		return False

def hzFilterTrial(argsList):
	try:
		import HzCrescendo
		return HzCrescendo.filterTrial(argsList)
	except:
		return False

def hzFilterCanReady(argsList):
	try:
		import HzCrescendo
		return HzCrescendo.filterCanReady(argsList)
	except:
		return False

def hzFilterRecord(argsList):
	try:
		import HzCrescendo
		HzCrescendo.filterRecord(argsList)
	except:
		pass

def hzCrescendoPrepared(argsList):
	try:
		import HzCrescendo
		return HzCrescendo.prepared(argsList)
	except:
		return False

def hzSwarmEpilogue(argsList):
	try:
		import HzCrescendo
		return HzCrescendo.swarmEpilogue(argsList)
	except:
		return False
# horizons-crescendo end
