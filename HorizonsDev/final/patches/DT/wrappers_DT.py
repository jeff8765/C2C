# horizons-deeptime begin - round 13 "Deep Time" (Contrib\HzDeepTime.py): stories, the climate question, the guard on the core global warming
######## HORIZONS DEEP TIME: THE DLL'S ENTRY POINTS OF THE ROUND-13 CLIMATE (batch DT) ########
# The DLL looks these functions up by name in this module (PythonCanDo / PythonCallback / PythonHelp of the XML).
# They import HzDeepTime lazily; HzDeepTime catches its own errors. If the module cannot be imported or fails: a story
# does NOT fire, the question is not asked, an answer does nothing, and the core global warming event works as it
# always did (True). The first failure of each is written to PythonErr.log with its traceback; later ones are not.
_hzDeepTimeFailed = []

def _hzDeepTimeFail(where):
	try:
		if where in _hzDeepTimeFailed:
			return
		_hzDeepTimeFailed.append(where)
		import sys
		sys.stderr.write("HzDeepTime wrapper %s: HzDeepTime could not be used - safe default; not logged again\n" % where)
		import traceback
		traceback.print_exc()
	except:
		pass

def canDoHzDeepTimeStory(argsList):
	try:
		import HzDeepTime
		return HzDeepTime.storyCanDo(argsList)
	except:
		_hzDeepTimeFail("canDoHzDeepTimeStory")
		return False

def hzDeepTimeCanAsk(argsList):
	try:
		import HzDeepTime
		return HzDeepTime.canAsk(argsList)
	except:
		_hzDeepTimeFail("hzDeepTimeCanAsk")
		return False

def hzDeepTimeAnswer(argsList):
	try:
		import HzDeepTime
		HzDeepTime.answer(argsList)
	except:
		_hzDeepTimeFail("hzDeepTimeAnswer")

def hzDeepTimeAnswerHelp(argsList):
	try:
		import HzDeepTime
		return HzDeepTime.answerHelp(argsList)
	except:
		_hzDeepTimeFail("hzDeepTimeAnswerHelp")
		return u""

def hzDeepTimeWarmingCanDo(argsList):
	try:
		import HzDeepTime
		return HzDeepTime.warmingCanDo(argsList)
	except:
		_hzDeepTimeFail("hzDeepTimeWarmingCanDo")
		return True
# horizons-deeptime end
