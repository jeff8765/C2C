## HzTapestry.py - Horizons pack, round 7 "Tapestry", batch TX: the Old Books (the woven technologies for a game begun
## before them), the story pacer, the Prospectors (the new map resources for a map made before them), and two helpers
## for the civic screens.
##
## Installed as Assets\Python\Contrib\HzTapestry.py by HorizonsDev\staging\TX\_work\apply_core_patch_tx.py, which also
## adds the only callers (every inserted block is fenced by "# horizons-tapestry begin" / "# horizons-tapestry end"):
##   EntryPoints\CvRandomEventInterface.py  hzTapestryCanOldBooks / hzTapestryCanDefer / hzTapestryDoOldBooks /
##                                          hzTapestryOldBooksHelp -> canOldBooks / canDefer / doOldBooks /
##                                          getOldBooksHelp (EVENTTRIGGER_HZ_OLD_BOOKS and its two events,
##                                          Horizons_TX_CIV4Event*.xml)
##   EntryPoints\CvRandomEventInterface.py  hzTapestryStoryTurn -> storyTurn (the story pacer of the round-7 stories:
##                                          EVENTTRIGGER_HZ_Z<letter>_E<nn>_<NAME>, batches ZA, ZB, ZC)
##   EntryPoints\CvRandomEventInterface.py  hzTapestryCanProspect / hzTapestryCanSend / hzTapestryDoProspect /
##                                          hzTapestryProspectHelp -> canProspect / canSend / doProspect /
##                                          getProspectHelp (EVENTTRIGGER_HZ_PROSPECTORS and its two events: the
##                                          map resources of round 7, batch TR, for a map made before them)
##   Screens\Advisors\CvCivicsScreen.py     CivicData = HzTapestry.CivicDisplay(CivicData): the screen shows each civic
##                                          category in the order of the tech tree (a display copy; CivicData itself
##                                          and its other reader, Revolution\RevUtils.py, keep index order)
##   Screens\Advisors\CvForeignAdvisor.py   drawInfo -> civicColumns(): a column title for every civic category
##
## THE OLD BOOKS. Round 7 weaves new technologies (Type prefix TECH_HZ_) into the tree: existing technologies now
## require them. A game saved before round 7 therefore has teams that own a technology without its new prerequisite
## (the engine tolerates that). A "gap" of a team is a TECH_HZ_ technology N that the team lacks, that the asking
## player could research (CvPlayer::canEverResearch: not disabled, not barred by a game option), and that
##   - stands in the AND list of a technology the team owns, or
##   - stands in the OR list of a technology the team owns while the team owns NO entry of that OR list (an OR list
##     is satisfied by any one entry: with another entry owned, N was never needed), or
##   - is required in one of these two ways by another gap (chains of new technologies are followed backwards).
## With MIN_GAPS or more gaps the event comes, once per player: "Enter them in the records" grants every gap to the
## team, prerequisites first, without splash screens or first-discoverer bonuses; "Let the scholars work through them
## one by one" (human players only) changes nothing. A tech set that was researched under the round-7 rules has no
## gap at all, so a game begun with round 7 is not asked.
##
## The order of the offers (bench finding F1, 2026-11-14): no AI player enters its books while a living human player
## who has gaps has not made its choice (see _humanToBeAsked). In a game without a human seat the AI players enter at
## once. The help of the second choice says what a player who declines gets later.
##
## Multiplayer: every answer that can change the game (canOldBooks, canDefer, the grant) is a pure function of the game
## state and the XML. The per-player memory of the gap list is only used outside network games (see _teamGaps).
##
## Defensive by design: every entry point catches its own exceptions, writes the FIRST failure of each entry point to
## PythonErr.log and returns the safe default: event not possible, choice 2 not possible, nothing granted or placed,
## empty help text, the screen's own order, the screen's own column titles. Two defaults are True on purpose: a story
## whose pacer fails may fire on any turn (unpaced is better than never), and choice 1 of the Prospectors stays
## possible when its test fails (its callback then decides, and places nothing if it fails too).
##
## Python 2.4 (the game's interpreter): no conditional expressions, no "with", no any() / all(), no str.format.

import sys
from CvPythonExtensions import *

GC = CyGlobalContext()

# ---------------------------------------------------------------------------------------------------------- constants
PREFIX = "TECH_HZ_"			# the technologies of round 7
MIN_GAPS = 3				# fewer gaps than this: no event (the engine itself now and then hands out a technology
							# without its prerequisite - tech sharing, team merges, events - and that is no old save)
HELP_NAMES = 12				# technologies the help line of choice 1 names before "and N more"
MESSAGE_TIME = 12
BOOKS_EVENTS = ("EVENT_HZ_OLD_BOOKS_1", "EVENT_HZ_OLD_BOOKS_2")	# the two choices of the Old Books popup
KNOWN_CIVIC_OPTIONS = 15	# the civic categories CvForeignAdvisor.drawInfo names itself (Government ... Garbage)
CIVIC_OPTION_PREFIX = "CIVICOPTION_"
CIVIC_ABBR_KEY = "TXT_KEY_CIVICOPTION_ABBR_"

# The story pacer (ROUND7_GUIDE.md, "Stories"). A story trigger is named EVENTTRIGGER_HZ_Z<letter>_E<nn>_<NAME>:
# <letter> = the batch (ZA, ZB, ZC ...), <nn> = the two-digit era number of the technology the story needs. The
# stories of one era share a cycle of STORY_SPACING turns per story: with n stories in the era and r = the rank of
# a story among them in trigger-index order (= XML file order, all batches together), it may fire only on game
# turns where turn % (STORY_SPACING * n) == STORY_SPACING * r.
STORY_PREFIX = "EVENTTRIGGER_HZ_Z"
STORY_SPACING = 8

# The Prospectors (EVENTTRIGGER_HZ_PROSPECTORS): the map resources of round 7 for a world that was mapped before
# them. A new map resource = a bonus whose Type begins with BONUS_PREFIX and that stands in the engine's own list of
# map resources (iPlacementOrder > -1). The question comes, once per game and to a human player, while at least
# PROSPECT_SHARE of them have no copy on the map (on a new map the generator has placed them) and the map has ground
# for at least one of the missing ones.
BONUS_PREFIX = "BONUS_HZ_"
PROSPECT_SHARE = (2, 3)			# at least two thirds
PROSPECT_HELP_NAMES = 24		# resources the help line of choice 1 names before "and N more"

# ------------------------------------------------------------------------------------------------ test switches
# OFF in normal play. A bench scenario (HorizonsDev\staging\TX\_work\BENCH_TESTS_TX.md) turns them on with
# setTestMode() - they concern the Prospectors only:
#   TEST_ACTIVE_AS_HUMAN  canProspect treats the ACTIVE player as human although the unattended harness runs it as
#                         AI (the AI then answers the popup itself: it takes the first possible choice)
#   TEST_FORCE_CHOICE     2 = choice 1 is not possible, so the AI takes choice 2 ("The maps are full enough");
#                         0 = normal
TEST_ACTIVE_AS_HUMAN = False
TEST_FORCE_CHOICE = 0


def setTestMode(bActiveAsHuman=True, iForceChoice=0):
	global TEST_ACTIVE_AS_HUMAN, TEST_FORCE_CHOICE
	TEST_ACTIVE_AS_HUMAN = bActiveAsHuman
	TEST_FORCE_CHOICE = iForceChoice

# ---------------------------------------------------------------------------------------------------------- state
# Session memory only - nothing is written into the save:
_errors = []			# entry points that have failed once (each is logged only the first time)
_graphCache = None		# (number of tech infos, {new tech: (grid x, grid y)}, {tech: (OR list, new techs of its AND
						# list)} for every tech that names a new tech as a prerequisite, [the keys of that dict, index
						# order]) - XML only, built once per session
_gapCache = {}			# player -> ((team, tech score, number of tech infos), [gap techs in grant order])
_lastTurn = None		# game turn of the last cached question (a smaller turn = another game was loaded)
grantLog = []			# (game turn, player, team, technologies entered, seconds or None) of every grant of this
						# session - for tests and the bench; never read by the game
_storyTable = None		# trigger index -> (period, slot) of every story trigger - XML only, built once per session
_newBonusCache = None	# [the new map resources, in the engine's map-resource order] - XML only
_bonusTerrainCache = {}	# bonus -> [terrains its terrain or feature-terrain list names] - XML only
_bonusClassCache = {}	# bonus -> its bonus class - XML only
_viewCache = None		# ((plots of the map, game turn), [missing new resources that have a plot]) - this turn only
_noGroundCache = None	# (plots of the map, (the missing new resources)) of a map found to have no plot for any of
						# them - so that the trigger does not scan such a map again every turn
_booksEventCache = None	# (id of EVENT_HZ_OLD_BOOKS_1, id of EVENT_HZ_OLD_BOOKS_2) - XML only
prospectLog = []		# (game turn, player, deposits placed, resources found, {bonus Type: copies}, seconds or None,
						# {bonus Type: copies wanted}) of every run of the prospectors in this session - for tests
						# and the bench; never read by the game


def resetCaches():
	"""Forget everything this module remembers (tests; harmless at any time)."""
	global _graphCache, _lastTurn, _storyTable, _newBonusCache, _viewCache, _noGroundCache, _booksEventCache
	_graphCache = None
	_lastTurn = None
	_storyTable = None
	_newBonusCache = None
	_viewCache = None
	_noGroundCache = None
	_booksEventCache = None
	_bonusTerrainCache.clear()
	_bonusClassCache.clear()
	_gapCache.clear()
	del grantLog[:]
	del prospectLog[:]


def _log(where):
	"""Report the first failure of an entry point to PythonErr.log; later failures of the same one are silent."""
	if where in _errors:
		return
	_errors.append(where)
	try:
		sys.stderr.write("HzTapestry: %s failed - safe default used; further failures of it are not logged\n" % where)
	except:
		pass
	try:
		import traceback
		traceback.print_exc()
	except:
		pass


def _clock():
	try:
		import time
		f = getattr(time, "perf_counter", None)
		if f is None:
			f = time.clock
		return f()
	except:
		return None


# ------------------------------------------------------------------------------------------- 1. who requires whom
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


def _graph():
	"""One pass over the tech infos, once per session: which technologies are new, and which technologies name a new
	one in their OR or AND list. Only those lists matter: a gap is always a new technology."""
	global _graphCache
	n = GC.getNumTechInfos()
	if _graphCache is not None and _graphCache[0] == n:
		return _graphCache
	new = {}
	for i in range(n):
		info = GC.getTechInfo(i)
		if info is None:
			continue
		sType = info.getType()
		if sType and sType.startswith(PREFIX):
			new[i] = (info.getGridX(), info.getGridY())
	# horizons-crescendo begin - only round 7's own technologies are round 7's gaps
	r7 = _roundSeven()
	if r7:
		for i in list(new.keys()):
			if GC.getTechInfo(i).getType() not in r7:
				del new[i]
	# horizons-crescendo end
	need = {}
	order = []
	if new:
		for i in range(n):
			info = GC.getTechInfo(i)
			if info is None:
				continue
			lOr = []
			bNew = False
			for j in info.getPrereqOrTechs():
				j = int(j)
				if j >= 0 and j < n and j != i:
					lOr.append(j)
					if j in new:
						bNew = True
			if not bNew:
				lOr = []			# an OR list without a new technology can never yield a gap
			lAnd = []
			for j in info.getPrereqAndTechs():
				j = int(j)
				if j in new and j != i:
					lAnd.append(j)
			if lOr or lAnd:
				need[i] = (tuple(lOr), tuple(lAnd))
				order.append(i)
	_graphCache = (n, new, need, order)
	return _graphCache


# ------------------------------------------------------------------------------------------------------ 2. the gaps
def _gaps(pPlayer, pTeam):
	"""{gap technology: 1} of the team, as this player may research them (the definition is in the file header).
	Reads the team's technologies; changes nothing. The result does not depend on the order of evaluation: ownership
	is fixed, and a technology only ever becomes a gap."""
	n, new, need, order = _graph()
	gaps = {}
	if not new:
		return gaps
	known = {}			# tech -> does the team own it (each asked once)
	refused = {}		# new techs that are owned or that this player can never research
	stack = []
	for iTech in order:
		b = pTeam.isHasTech(iTech)
		known[iTech] = b
		if b:
			stack.append(iTech)
	while stack:
		iTech = stack.pop()
		lOr, lAnd = need[iTech]
		cands = list(lAnd)
		if lOr:
			bOpen = True			# no entry of the OR list is owned
			for j in lOr:
				b = known.get(j)
				if b is None:
					b = pTeam.isHasTech(j)
					known[j] = b
				if b:
					bOpen = False
					break
			if bOpen:
				for j in lOr:
					if j in new:
						cands.append(j)
		for j in cands:
			if j in gaps or j in refused:
				continue
			# CvPlayer::canResearch(tech, bRightNow False, bSpecialRequirements False) = the team does not own it
			# and canEverResearch allows it (not disabled, not barred by a game option or the civilization)
			if pPlayer.canResearch(j, False, False):
				gaps[j] = 1
				if j in need:
					stack.append(j)
			else:
				refused[j] = 1
	return gaps


def _ordered(gaps):
	"""The gaps as a list in which every prerequisite that is itself a gap comes before the technology that needs it;
	otherwise in the order of the tech tree (grid column, row, index)."""
	n, new, need, order = _graph()
	deco = []
	for i in gaps.keys():
		x, y = new.get(i, (0, 0))
		deco.append((x, y, i))
	deco.sort()
	pending = []
	for x, y, i in deco:
		pending.append(i)
	out = []
	done = {}
	while pending:
		# the first technology, in tree order, whose prerequisites among the gaps are all listed already
		iPick = -1
		for k in range(len(pending)):
			bReady = True
			pre = need.get(pending[k])
			if pre is not None:
				for j in pre[0] + pre[1]:
					if j in gaps and j not in done:
						bReady = False
						break
			if bReady:
				iPick = k
				break
		if iPick < 0:
			out.extend(pending)		# a cycle among the prerequisites (the tree validator forbids one): tree order
			break
		i = pending.pop(iPick)
		out.append(i)
		done[i] = 1
	return out


def _teamGaps(iPlayer, pPlayer, iTeam, bFresh):
	"""[gap technologies in grant order] of the player's team.
	The trigger asks every player every turn, so the list is remembered per player and computed again only when the
	key changes: (team, CyPlayer.getTechScore(), number of tech infos). The tech score is the cheap stand-in for a
	count of owned technologies, which the DLL does not expose: every technology the team acquires adds 1 + its era
	to every living member (CvPlayer::processTech), every one it loses takes that off. Guards: the memory is dropped
	when the game turn runs backwards (another game was loaded); it is never used in a network game (every machine
	must compute the same answer from the game state alone); and the grant itself (bFresh) always computes anew."""
	global _lastTurn
	GAME = GC.getGame()
	key = (iTeam, pPlayer.getTechScore(), GC.getNumTechInfos())
	if not bFresh:
		iTurn = GAME.getGameTurn()
		if _lastTurn is not None and iTurn < _lastTurn:
			_gapCache.clear()
		_lastTurn = iTurn
		hit = _gapCache.get(iPlayer)
		if hit is not None and hit[0] == key and not GAME.isNetworkMultiPlayer():
			return hit[1]
	lGaps = _ordered(_gaps(pPlayer, GC.getTeam(iTeam)))
	_gapCache[iPlayer] = (key, lGaps)
	return lGaps


def _asker(iPlayer):
	"""(player, team id) if this player can be asked at all - a living player that is no NPC - else (None, -1)."""
	if iPlayer < 0 or iPlayer >= GC.getMAX_PC_PLAYERS():
		return None, -1
	pPlayer = GC.getPlayer(iPlayer)
	if pPlayer is None or not pPlayer.isAlive() or pPlayer.isNPC():
		return None, -1
	iTeam = pPlayer.getTeam()
	if iTeam < 0:
		return None, -1			# CyGlobalContext.getTeam does not guard a negative index
	return pPlayer, iTeam


# ---------------------------------------------------------------------------------------------- 3. the trigger
def _booksEvents():
	"""(id of EVENT_HZ_OLD_BOOKS_1, id of EVENT_HZ_OLD_BOOKS_2); -1 for one the XML does not have. Remembered for the
	session once both are known."""
	global _booksEventCache
	if _booksEventCache is not None:
		return _booksEventCache
	e1 = GC.getInfoTypeForString(BOOKS_EVENTS[0])
	e2 = GC.getInfoTypeForString(BOOKS_EVENTS[1])
	if e1 >= 0 and e2 >= 0:
		_booksEventCache = (e1, e2)
	return (e1, e2)


def _hasAnswered(pPlayer):
	"""Has this player made its choice in the Old Books popup? The DLL records the chosen event for the player when
	the choice is applied, whichever it was (CvPlayer::applyEvent -> setEventOccured, CvPlayer.cpp 21757), and shows
	the record to Python until it expires, three game turns after the popup came (checkExpireEvent 22764,
	getEventOccured 20673)."""
	for iEvent in _booksEvents():
		if iEvent >= 0 and pPlayer.getEventOccured(iEvent) is not None:
			return True
	return False


def _humanToBeAsked(iAsker):
	"""THE ORDER OF THE OFFERS. True while some living HUMAN player other than iAsker has gaps to be offered and has
	not made its choice: then no AI player enters its own books.
	Why: a team with the engine's tech sharing receives every technology that enough other teams know - announced,
	with splash screen and change-civics popup (CvTeam::updateTechShare, CvTeam.cpp 5764-5803). When the AI teams
	entered their books first, a human team with tech sharing got part of its own gaps that way before its popup came
	(the player's game: 16 of 127). With the humans first, a human who accepts owns every gap, silently, before any AI
	team does; one who declines receives what is shared the engine's way, as the help of that choice says.
	Game state only - who is human, the recorded choice, the teams' technologies: every machine of a network game
	computes the same. A seat under AI autoplay is not human: it does not make the others wait, and it enters its own
	books like any AI player. Without a human seat nobody waits.
	Limit: the record of a choice is visible for three game turns. The AI players need one. After that a human who
	declined and still has MIN_GAPS gaps looks unanswered again, so an AI player that comes by MIN_GAPS gaps only
	then (a new civilization) waits until that human has fewer."""
	for iPlayerX in range(GC.getMAX_PC_PLAYERS()):
		if iPlayerX == iAsker:
			continue
		pPlayerX = GC.getPlayer(iPlayerX)
		if pPlayerX is None or not pPlayerX.isAlive() or not pPlayerX.isHuman():
			continue
		if _hasAnswered(pPlayerX):
			continue
		iTeamX = pPlayerX.getTeam()
		if iTeamX < 0:
			continue
		if len(_teamGaps(iPlayerX, pPlayerX, iTeamX, False)) >= MIN_GAPS:
			return True
	return False


def _canOldBooks(argsList):
	iPlayer = int(argsList[0].ePlayer)
	pPlayer, iTeam = _asker(iPlayer)
	if pPlayer is None:
		return False
	if pPlayer.isHuman():
		return len(_teamGaps(iPlayer, pPlayer, iTeam, False)) >= MIN_GAPS
	if GC.getTeam(iTeam).isHuman():
		return False			# an AI in a team with a human player: the human decides for the team
	if len(_teamGaps(iPlayer, pPlayer, iTeam, False)) < MIN_GAPS:
		return False
	return not _humanToBeAsked(iPlayer)		# the humans first


def canOldBooks(argsList):
	"""Trigger PythonCanDo of EVENTTRIGGER_HZ_OLD_BOOKS, argsList = (EventTriggeredData,). True only for a living
	player that is no NPC and whose team has MIN_GAPS or more gaps; an AI member of a team with a human member is
	never asked; and no AI player is asked while a living human player who has gaps has not made its choice (the
	humans first, see _humanToBeAsked). False on any failure."""
	try:
		return _canOldBooks(argsList)
	except:
		_log("canOldBooks")
		return False


def canDefer(argsList):
	"""Event PythonCanDo of EVENT_HZ_OLD_BOOKS_2, argsList = (eEvent, EventTriggeredData): human players only, so
	that an AI always takes the first choice. False on any failure."""
	try:
		pPlayer = GC.getPlayer(int(argsList[1].ePlayer))
		if pPlayer is None:
			return False
		return bool(pPlayer.isHuman())
	except:
		_log("canDefer")
		return False


# ----------------------------------------------------------------------------------------------- 4. the choice
def _report(iPlayer, iTeam, nDone):
	"""One line to every human member of the team (and to the active player, if the choice was made for it)."""
	import CvUtil
	szText = CyTranslator().getText("TXT_KEY_HZ_TAPESTRY_OLD_BOOKS_DONE", (nDone,))
	iColor = GC.getInfoTypeForString("COLOR_TECH_TEXT")
	iActive = GC.getGame().getActivePlayer()
	for iPlayerX in range(GC.getMAX_PC_PLAYERS()):
		pPlayerX = GC.getPlayer(iPlayerX)
		if pPlayerX is None or not pPlayerX.isAlive() or pPlayerX.getTeam() != iTeam:
			continue
		if pPlayerX.isHuman() or (iPlayerX == iActive and iPlayerX == iPlayer):
			CvUtil.sendMessage(szText, iPlayerX, MESSAGE_TIME, eColor=iColor, bForce=False)


def _doOldBooks(argsList):
	iPlayer = int(argsList[1].ePlayer)
	pPlayer, iTeam = _asker(iPlayer)
	if pPlayer is None:
		return
	pTeam = GC.getTeam(iTeam)
	lGaps = _teamGaps(iPlayer, pPlayer, iTeam, True)
	t0 = _clock()
	nDone = 0
	for iTech in lGaps:
		try:
			if not pTeam.isHasTech(iTech):
				# CvTeam::setHasTech(tech, bNewValue, player, bFirst, bAnnounce). bFirst False: no first-discoverer
				# unit, free technology, religion or corporation. bAnnounce False: no splash screen, no "you have
				# discovered" message, no change-civics popup, no "what to research next" popup.
				pTeam.setHasTech(iTech, True, iPlayer, False, False)
				nDone += 1
		except:
			_log("doOldBooks: setHasTech")
	_gapCache.clear()
	fSeconds = None
	t1 = _clock()
	if t0 is not None and t1 is not None:
		fSeconds = t1 - t0
	try:
		grantLog.append((GC.getGame().getGameTurn(), iPlayer, iTeam, nDone, fSeconds))
		szTime = ""
		if fSeconds is not None:
			szTime = " in %.2f s" % fSeconds
		sys.stdout.write("HzTapestry: the Old Books - player %d (team %d): %d of %d technologies entered into the "
			"records%s\n" % (iPlayer, iTeam, nDone, len(lGaps), szTime))
	except:
		pass
	try:
		_report(iPlayer, iTeam, nDone)
	except:
		_log("doOldBooks: report")


def doOldBooks(argsList):
	"""Event PythonCallback of EVENT_HZ_OLD_BOOKS_1, argsList = (eEvent, EventTriggeredData): grant every gap
	technology to the player's team, prerequisites first, then tell the human members in one line. The gaps are
	computed anew here. A technology that fails is skipped and the rest still granted."""
	try:
		_doOldBooks(argsList)
	except:
		_log("doOldBooks")


def _help(argsList):
	iPlayer = int(argsList[1].ePlayer)
	pPlayer, iTeam = _asker(iPlayer)
	if pPlayer is None:
		return u""
	TR = CyTranslator()
	iEvent = -1
	try:
		iEvent = int(argsList[0])
	except:
		pass
	if iEvent >= 0 and iEvent == _booksEvents()[1]:
		# the second choice: nothing is entered; what tech sharing brings later comes the engine's way, announced
		return TR.getText("TXT_KEY_EVENT_HZ_OLD_BOOKS_2_HELP", ())
	lGaps = _teamGaps(iPlayer, pPlayer, iTeam, False)
	szText = TR.getText("TXT_KEY_EVENT_HZ_OLD_BOOKS_1_HELP", (len(lGaps),))
	names = []
	for iTech in lGaps[:HELP_NAMES]:
		names.append(GC.getTechInfo(iTech).getDescription())
	if names:
		szText = szText + u"\n" + u", ".join(names)
		if len(lGaps) > HELP_NAMES:
			szText = szText + u" " + TR.getText("TXT_KEY_HZ_TAPESTRY_AND_MORE", (len(lGaps) - HELP_NAMES,))
		# bench finding F2: 111 technologies took 50 seconds in a 161-city empire (CvTeam::setHasTech, 0.45 s each)
		szText = szText + u".\n" + TR.getText("TXT_KEY_EVENT_HZ_OLD_BOOKS_1_HELP_TIME", ())
	return szText


def getOldBooksHelp(argsList):
	"""Event PythonHelp of EVENT_HZ_OLD_BOOKS_1 and of EVENT_HZ_OLD_BOOKS_2, argsList = (eEvent, EventTriggeredData).
	Choice 1: how many technologies, the first HELP_NAMES of them by name, "and N more", and that entering them can
	take up to a minute in a very large empire. Choice 2: that technologies shared by other nations will arrive the
	usual way. An empty text on any failure."""
	try:
		return _help(argsList)
	except:
		_log("getOldBooksHelp")
		return u""


def gapReport():
	"""For tests and the bench: [(player, team, is human, [Types of its team's gap technologies in grant order])]
	for every living player that is no NPC. Computed anew; nothing is changed and nothing is remembered."""
	out = []
	try:
		for iPlayer in range(GC.getMAX_PC_PLAYERS()):
			pPlayer, iTeam = _asker(iPlayer)
			if pPlayer is None:
				continue
			lTypes = []
			for iTech in _ordered(_gaps(pPlayer, GC.getTeam(iTeam))):
				lTypes.append(GC.getTechInfo(iTech).getType())
			out.append((iPlayer, iTeam, bool(pPlayer.isHuman()), lTypes))
	except:
		_log("gapReport")
	return out


# ------------------------------------------------------------------------- 5. the civics screen: order of display
def sortCivicLists(civicLists):
	"""A copy of CivicData.civicLists - one list of (CvCivicInfo, civic id) entries per civic category - with each
	category in the order of the tech tree: civics without a technology first, then by the grid column of their
	TechPrereq; ties keep the order they had (index order). The entries are the same objects, so every id stays with
	its civic."""
	out = []
	for civics in civicLists:
		deco = []
		iPos = 0
		for entry in civics:
			iCol = -1
			iTech = entry[0].getTechPrereq()
			if iTech >= 0:
				info = GC.getTechInfo(iTech)
				if info is not None:
					iCol = info.getGridX()
			deco.append((iCol, iPos, entry))
			iPos += 1
		deco.sort()				# by column, then by the old position (unique): the entries are never compared
		row = []
		for iCol, iPos, entry in deco:
			row.append(entry)
		out.append(row)
	return out


class CivicDisplay:
	"""Stands in for the CivicData module inside CvCivicsScreen.py, and only there: the screen reads
	CivicData.civicLists in four places (drawCivics0, drawCivics1, setCivicText, selectCivic) and gets the display
	copy from here; every other attribute, and every other reader of CivicData, gets the module's own. The copy is
	made once per CivicData.initCivicData() and handed out again, so the four places see one and the same order.
	On any failure the module's own list is returned (index order, as before the patch)."""

	def __init__(self, module):
		self.hzModule = module
		self.hzKey = None
		self.hzLists = None

	def __getattr__(self, name):
		value = getattr(self.hzModule, name)		# AttributeError exactly as the module itself would raise it
		if name != "civicLists":
			return value
		try:
			n = 0
			for civics in value:
				n += len(civics)
			key = (id(value), len(value), n)
			if self.hzLists is None or self.hzKey != key:
				self.hzLists = sortCivicLists(value)
				self.hzKey = key
			return self.hzLists
		except:
			_log("CivicDisplay")
			return value


# ---------------------------------------------------------------- 6. the Foreign Advisor: titles of the civic columns
def civicColumns(aColTuple, w, dx, iCivicOptions):
	"""For CvForeignAdvisor.drawInfo, whose header tuple names KNOWN_CIVIC_OPTIONS civic categories by hand: returns
	(aColTuple, w) with one more [dx, title] entry before the last one (the favourite civic) for every further
	category, and the row dx wider for each. The title is the text TXT_KEY_CIVICOPTION_ABBR_<Type without
	CIVICOPTION_>; without that key, the first four letters of the category's name. Unchanged input on any failure,
	with no further category, or with a tuple that is not the one this was written for."""
	try:
		if iCivicOptions <= KNOWN_CIVIC_OPTIONS or len(aColTuple) != KNOWN_CIVIC_OPTIONS + 3:
			return aColTuple, w
		TR = CyTranslator()
		cols = list(aColTuple[:-1])
		for iCat in range(KNOWN_CIVIC_OPTIONS, iCivicOptions):
			info = GC.getCivicOptionInfo(iCat)
			sType = info.getType()
			if sType.startswith(CIVIC_OPTION_PREFIX):
				sType = sType[len(CIVIC_OPTION_PREFIX):]
			szKey = CIVIC_ABBR_KEY + sType
			szTxt = TR.getText(szKey, ())
			if not szTxt or szTxt == szKey or szTxt.startswith("TXT_KEY_"):
				szTxt = info.getDescription()[:4]
			cols.append([dx, szTxt])
		cols.append(aColTuple[-1])
		return tuple(cols), w + (iCivicOptions - KNOWN_CIVIC_OPTIONS) * dx
	except:
		_log("civicColumns")
		return aColTuple, w


# ------------------------------------------------------------------------------------------------ 7. story pacer
def _storyEra(sType):
	"""The era number <nn> of a story trigger Type EVENTTRIGGER_HZ_Z<letter>_E<nn>_<NAME> (one capital letter, two
	digits, a name that is not empty), or -1 for any other Type."""
	n = len(STORY_PREFIX)
	if not sType or not sType.startswith(STORY_PREFIX) or len(sType) < n + 7:
		return -1
	if sType[n] < "A" or sType[n] > "Z" or sType[n + 1:n + 3] != "_E" or sType[n + 5] != "_":
		return -1
	sNum = sType[n + 3:n + 5]
	if not sNum.isdigit():
		return -1
	return int(sNum)


def _stories():
	"""{trigger index: (period, slot)} for every story trigger. Built once per session from the trigger Types alone
	(trigger index order = XML file order), so every machine of a multiplayer game builds the same."""
	global _storyTable
	if _storyTable is None:
		byEra = {}
		for iTrigger in range(GC.getNumEventTriggerInfos()):
			info = GC.getEventTriggerInfo(iTrigger)
			if info is None:
				continue
			iEra = _storyEra(info.getType())
			if iEra < 0:
				continue
			# horizons-crescendo begin - later rounds' stories are paced by their own module
			if _laterStory(info.getType()):
				continue
			# horizons-crescendo end
			if iEra in byEra:
				byEra[iEra].append(iTrigger)
			else:
				byEra[iEra] = [iTrigger]
		table = {}
		for iEra in byEra.keys():
			iPeriod = STORY_SPACING * len(byEra[iEra])
			iRank = 0
			for iTrigger in byEra[iEra]:
				table[iTrigger] = (iPeriod, STORY_SPACING * iRank)
				iRank += 1
		_storyTable = table
	return _storyTable


def storyTurn(argsList):
	"""Trigger PythonCanDo of the round-7 stories (hzTapestryStoryTurn), argsList = (EventTriggeredData,).
	A story trigger: True only on its own turn slot, game turn % (8 * stories of its era) == 8 * its rank in the era -
	stateless and deterministic, so the stories of one era come at least 8 turns apart and each gets one turn in
	every cycle. Any other trigger: True. On any error: True (an unpaced story is better than one that never comes),
	logged once."""
	try:
		pace = _stories().get(int(argsList[0].eTrigger))
		if pace is None:
			return True
		return GC.getGame().getGameTurn() % pace[0] == pace[1]
	except:
		_log("storyTurn")
		return True


# --------------------------------------------------------------------------------------------- 8. the Prospectors
# How the engine itself places a map resource (CvMapGenerator.cpp: calculateNumBonusesToAdd 1003-1037, canPlaceBonusAt
# 40-131, placeBonusWithCluster 712-758; CvPlot::canHaveBonus, CvPlot.cpp 2772-2855) is repeated here for a running
# game, with three rules of its own: never a city plot; plots without an improvement first, improved ones only when
# those run out (the improvement stays - the engine's own resource discovery does the same every turn); and the
# random numbers are the game's synchronised ones. Not repeated: bArea ("one land mass first") - such a resource is
# placed like any other - and a map script's own canPlaceBonusAt hook.
#
# WHO IS ASKED is decided by the resources that have NO copy (most of them, and ground for one at least). WHAT IS
# PLACED is more: every new map resource is brought up to the engine's count, also one that already has a copy or
# two. The reason is the engine's own trickle (CvPlot::doBonusDiscovery, CvPlot.cpp 687: every worked plot without a
# resource rolls every turn for every map resource its owner can see): it runs between the game turns, so in a large
# old game a first copy of some new resource can appear in the very turn before the question - and that resource
# would otherwise be left with its one copy.
def _isAsked(ePlayer):
	"""A human player - or, with the test switch, the active player."""
	if TEST_ACTIVE_AS_HUMAN and ePlayer == GC.getGame().getActivePlayer():
		return True
	pPlayer = GC.getPlayer(ePlayer)
	return pPlayer is not None and bool(pPlayer.isHuman())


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


def _newMapBonuses():
	"""The new map resources: every entry of the engine's map-resource list (bonuses with iPlacementOrder > -1,
	CvGlobals.cpp 3096-3101) whose Type begins with BONUS_PREFIX. Read once per session."""
	global _newBonusCache
	if _newBonusCache is None:
		out = []
		for i in range(GC.getNumMapBonuses()):
			iBonus = GC.getMapBonus(i)
			info = GC.getBonusInfo(iBonus)
			if info is not None and info.getType().startswith(BONUS_PREFIX):
				out.append(iBonus)
		# horizons-grandeur begin - round 11's map resources are not this question's (see _hzWithoutRoundEleven)
		out = _hzWithoutRoundEleven(out)
		# horizons-grandeur end
		_newBonusCache = out
	return _newBonusCache


def _missing():
	"""The new map resources that have no copy on the map (CyMap.getNumBonuses: a stored count, one call each)."""
	MAP = GC.getMap()
	out = []
	for iBonus in _newMapBonuses():
		if MAP.getNumBonuses(iBonus) == 0:
			out.append(iBonus)
	return out


def _bonusTerrains(iBonus):
	"""The terrains on which the resource can stand at all: those of its terrain list and those of its
	feature-terrain list (canHaveBonus needs one or the other). The pre-filter of the map scan."""
	lTerrains = _bonusTerrainCache.get(iBonus)
	if lTerrains is None:
		info = GC.getBonusInfo(iBonus)
		lTerrains = []
		for iTerrain in range(GC.getNumTerrainInfos()):
			if info.isTerrain(iTerrain) or info.isFeatureTerrain(iTerrain):
				lTerrains.append(iTerrain)
		_bonusTerrainCache[iBonus] = lTerrains
	return lTerrains


def _bonusClass(iBonus):
	iClass = _bonusClassCache.get(iBonus)
	if iClass is None:
		iClass = GC.getBonusInfo(iBonus).getBonusClassType()
		_bonusClassCache[iBonus] = iClass
	return iClass


def _scanPass(lBonuses, bIgnoreLatitude, scan):
	"""One pass over the plots of the map for these resources. Reads only; draws no random number.
	scan["bonusAt"]: plot index -> the resource on it (every resource of the map; kept up to date while placing)
	scan["elig"]:    resource -> plots that canHaveBonus accepts now (the input of the engine's count formula)
	scan["eligAt"]:  plot index -> the resources it was counted for
	scan["cands"]:   resource -> ([plots without an improvement], [improved plots]): the eligible plots, cities left out"""
	MAP = GC.getMap()
	bFirst = scan is None
	if bFirst:
		scan = {"plots": MAP.plots(), "w": MAP.getGridWidth(), "h": MAP.getGridHeight(), "wrapX": MAP.isWrapX(),
			"wrapY": MAP.isWrapY(), "bonusAt": {}, "elig": {}, "eligAt": {}, "cands": {}, "nolat": {}, "area": {}}
	byTerrain = {}
	for iBonus in lBonuses:
		scan["elig"][iBonus] = 0
		scan["cands"][iBonus] = ([], [])
		if bIgnoreLatitude:
			scan["nolat"][iBonus] = 1
		for iTerrain in _bonusTerrains(iBonus):
			if iTerrain in byTerrain:
				byTerrain[iTerrain].append(iBonus)
			else:
				byTerrain[iTerrain] = [iBonus]
	bonusAt = scan["bonusAt"]
	elig = scan["elig"]
	eligAt = scan["eligAt"]
	cands = scan["cands"]
	iIndex = -1
	for pPlot in scan["plots"]:
		iIndex += 1
		if bFirst:
			iHere = pPlot.getBonusType(-1)		# the real resource, whoever can see it
			if iHere >= 0:
				bonusAt[iIndex] = iHere
				continue
		elif iIndex in bonusAt:
			continue
		if not byTerrain:
			continue
		lHere = byTerrain.get(pPlot.getTerrainType())
		if not lHere:
			continue
		iGroup = -1
		for iBonus in lHere:
			# no resource yet, the terrain / feature rule, relief, coast, river side, area size, latitude, and the
			# map category of the resource against the plot's (CvPlot.cpp 2772-2855) - so never another body
			if pPlot.canHaveBonus(iBonus, bIgnoreLatitude):
				elig[iBonus] += 1
				if iIndex in eligAt:
					eligAt[iIndex].append(iBonus)
				else:
					eligAt[iIndex] = [iBonus]
				if iGroup < 0:
					if pPlot.isCity():
						iGroup = 2
					elif pPlot.getImprovementType() >= 0:
						iGroup = 1
					else:
						iGroup = 0
				if iGroup < 2:
					cands[iBonus][iGroup].append(iIndex)
	return scan


def _scanFor(lBonuses):
	"""The scan for these resources. A resource that has no copy on the map and that no plot accepts inside its
	latitude limits is looked for once more without them (the limits are written for the Sol scale; on other maps
	they can leave nothing)."""
	scan = _scanPass(lBonuses, False, None)
	MAP = GC.getMap()
	lAgain = []
	for iBonus in lBonuses:
		if scan["elig"][iBonus] == 0 and MAP.getNumBonuses(iBonus) == 0:
			lAgain.append(iBonus)
	if lAgain:
		_scanPass(lAgain, True, scan)
	return scan


def _target(iBonus, nEligible, iWorldSize):
	"""How many copies the engine would place: CvMapGenerator::calculateNumBonusesToAdd. getRandAppearance() is
	iConstAppearance plus four rolls of the game's map random number generator (CvBonusInfo.cpp 140-147; saved with
	the game and part of the multiplayer checksum) - so this may only be called from the event's callback."""
	GAME = GC.getGame()
	info = GC.getBonusInfo(iBonus)
	iCount = info.getRandAppearance()
	iCount += GAME.countCivPlayersAlive() * info.getPercentPerPlayer()
	iTilesPer = info.getTilesPer()
	if iTilesPer > 0:
		iCount += nEligible * 1000 // (iTilesPer * (iWorldSize + 7))
	if GAME.isOption(GameOptionTypes.GAMEOPTION_MAP_MORE_RESOURCES):
		iCount = iCount * (GC.getDefineINT("BONUS_COUNT_PERCENTAGE_MODIFIER_ON_MORE_RESOURCES") + 100) // 100
	iCount = iCount // 100
	if iCount < 1:
		iCount = 1
	return iCount


def _ranges(iBonus, iWorldSize):
	"""(bonus class, class range, own range) as CvMapGenerator::canPlaceBonusAt uses them."""
	bMore = GC.getGame().isOption(GameOptionTypes.GAMEOPTION_MAP_MORE_RESOURCES)
	iClass = _bonusClass(iBonus)
	iClassRange = 0
	if iClass >= 0:
		# CyGlobalContext.getBonusClassInfo returns None for class 0 (its range test reads "i > 0"); class 0 is
		# BONUSCLASS_MISC, whose range is 0
		classInfo = GC.getBonusClassInfo(iClass)
		if classInfo is not None:
			iClassRange = classInfo.getUniqueRange()
	if iClassRange > 0:
		iClassRange += (iWorldSize + 1) // 2
		if bMore:
			iClassRange = iClassRange // 2
	else:
		iClassRange = 0
	iOwnRange = GC.getBonusInfo(iBonus).getUniqueRange()
	if iOwnRange > 0:
		iOwnRange += iWorldSize
		if bMore:
			iOwnRange = iOwnRange // 2
	else:
		iOwnRange = 0
	return iClass, iClassRange, iOwnRange


def _areaOf(scan, iIndex):
	iArea = scan["area"].get(iIndex)
	if iArea is None:
		iArea = scan["plots"][iIndex].getArea()
		scan["area"][iIndex] = iArea
	return iArea


# The spacing rules of canPlaceBonusAt, each on one area (land mass or water body) only: no resource of the same
# class - and none of the same kind - within the class range; none of the same kind within the larger of the two
# ranges. The second rule is kept as a table (_block: the plots around every copy of the resource are closed for its
# area), because with the usual numbers a resource wants more copies than its range lets stand, and then EVERY
# candidate plot is tried: a look into the table per plot instead of a walk over the square around it.
def _classOk(scan, iBonus, iIndex, iClass, iClassRange):
	"""No resource of the same class, and none of the same kind, within the class range on the plot's area."""
	bonusAt = scan["bonusAt"]
	iW = scan["w"]
	iH = scan["h"]
	x = iIndex % iW
	y = iIndex // iW
	iArea = None
	for dy in range(-iClassRange, iClassRange + 1):
		yy = y + dy
		if yy < 0 or yy >= iH:
			if not scan["wrapY"]:
				continue
			yy = yy % iH
		for dx in range(-iClassRange, iClassRange + 1):
			xx = x + dx
			if xx < 0 or xx >= iW:
				if not scan["wrapX"]:
					continue
				xx = xx % iW
			j = yy * iW + xx
			if j == iIndex:
				continue
			iOther = bonusAt.get(j)
			if iOther is None:
				continue
			if iOther != iBonus and _bonusClass(iOther) != iClass:
				continue
			if iArea is None:
				iArea = _areaOf(scan, iIndex)
			if _areaOf(scan, j) == iArea:
				return False
	return True


def _block(scan, blocked, iIndex, iRange):
	"""A copy of the resource stands on this plot: close the plots within iRange of it, for the copy's area."""
	iArea = _areaOf(scan, iIndex)
	iW = scan["w"]
	iH = scan["h"]
	x = iIndex % iW
	y = iIndex // iW
	for dy in range(-iRange, iRange + 1):
		yy = y + dy
		if yy < 0 or yy >= iH:
			if not scan["wrapY"]:
				continue
			yy = yy % iH
		iRow = yy * iW
		for dx in range(-iRange, iRange + 1):
			xx = x + dx
			if xx < 0 or xx >= iW:
				if not scan["wrapX"]:
					continue
				xx = xx % iW
			lAreas = blocked.get(iRow + xx)
			if lAreas is None:
				blocked[iRow + xx] = [iArea]
			elif iArea not in lAreas:
				lAreas.append(iArea)


def _setBonus(scan, iBonus, iIndex, lPlaced, blocked, iRange):
	scan["plots"][iIndex].setBonusType(iBonus)
	scan["bonusAt"][iIndex] = iBonus
	for iOther in scan["eligAt"].get(iIndex, ()):
		scan["elig"][iOther] -= 1			# the plot can no longer take any resource
	lPlaced.append((iIndex % scan["w"], iIndex // scan["w"]))
	if iRange > 0:
		_block(scan, blocked, iIndex, iRange)


def _clusterAround(scan, iBonus, iIndex, iGroupRange, iGroupRand, iMaxCluster, iLeft, lPlaced, blocked, iRange):
	"""The cluster loop of placeBonusWithCluster: every plot of the square that can have the resource gets one with
	iGroupRand percent chance, without the spacing rules, until iMaxCluster extra copies stand."""
	GAME = GC.getGame()
	bNoLatitude = iBonus in scan["nolat"]
	iW = scan["w"]
	iH = scan["h"]
	x = iIndex % iW
	y = iIndex // iW
	iCluster = 0
	for dx in range(-iGroupRange, iGroupRange + 1):
		xx = x + dx
		if xx < 0 or xx >= iW:
			if not scan["wrapX"]:
				continue
			xx = xx % iW
		for dy in range(-iGroupRange, iGroupRange + 1):
			if iLeft <= 0:
				return iLeft
			yy = y + dy
			if yy < 0 or yy >= iH:
				if not scan["wrapY"]:
					continue
				yy = yy % iH
			j = yy * iW + xx
			if j in scan["bonusAt"]:
				continue
			pPlot = scan["plots"][j]
			if pPlot.isCity() or not pPlot.canHaveBonus(iBonus, bNoLatitude):
				continue
			if GAME.getSorenRandNum(100, "HzTapestry cluster") < iGroupRand:
				_setBonus(scan, iBonus, j, lPlaced, blocked, iRange)
				iLeft -= 1
				iCluster += 1
				if iCluster >= iMaxCluster:
					return iLeft
	return iLeft


def _placeBonus(scan, iBonus, iCount, iWorldSize, lPlaced):
	"""Place up to iCount copies of one resource: its plots without an improvement in random order, then its
	improved plots; a plot is taken if it is still free, keeps the spacing rules and - for a water plot of a resource
	with iMinLandPercent - enough copies stand on land."""
	GAME = GC.getGame()
	MAP = GC.getMap()
	info = GC.getBonusInfo(iBonus)
	iClass, iClassRange, iOwnRange = _ranges(iBonus, iWorldSize)
	iMinLand = info.getMinLandPercent()
	# CvMapGenerator::setBonusClusterValues
	iGroupRange = info.getGroupRange()
	iGroupRand = info.getGroupRand()
	if iGroupRange > 0:
		if iGroupRand < 1:
			iGroupRange = 0
		elif iWorldSize // 3 > 0:
			iGroupRange += iWorldSize // 3
			iGroupRand -= iGroupRand * iGroupRange // (iGroupRange + 4)
			if iGroupRand < 0:
				iGroupRand = 1
	iMaxCluster = iGroupRange + (iWorldSize + 1) // 2
	if iMaxCluster > iCount:
		iMaxCluster = iCount
	bNoLatitude = iBonus in scan["nolat"]
	plots = scan["plots"]
	bonusAt = scan["bonusAt"]
	iRange = iClassRange				# the range within which no second copy of this resource may stand
	if iOwnRange > iRange:
		iRange = iOwnRange
	blocked = {}						# plot index -> [areas for which the plot is closed to this resource]
	if iRange > 0:
		for iIndex, iOther in bonusAt.items():
			if iOther == iBonus:		# a copy that stands already (the engine's own discovery): it keeps its range
				_block(scan, blocked, iIndex, iRange)
	iLeft = iCount
	for lIndices in scan["cands"][iBonus]:
		lFree = list(lIndices)
		while lFree and iLeft > 0:
			iIndex = lFree.pop(GAME.getSorenRandNum(len(lFree), "HzTapestry prospect"))
			if iIndex in bonusAt:
				continue			# taken in the meantime by another new resource or a cluster copy
			lAreas = blocked.get(iIndex)
			if lAreas is not None and _areaOf(scan, iIndex) in lAreas:
				continue			# too near a copy of the same resource on the same area
			if iClassRange > 0 and not _classOk(scan, iBonus, iIndex, iClass, iClassRange):
				continue
			pPlot = plots[iIndex]
			if iMinLand > 0 and pPlot.isWater():
				if MAP.getNumBonusesOnLand(iBonus) * 100 // (MAP.getNumBonuses(iBonus) + 1) < iMinLand:
					continue
			if not pPlot.canHaveBonus(iBonus, bNoLatitude):
				continue			# cannot happen within one call; costs one engine call per copy
			_setBonus(scan, iBonus, iIndex, lPlaced, blocked, iRange)
			iLeft -= 1
			if iGroupRange > 0 and iLeft > 0:
				iLeft = _clusterAround(scan, iBonus, iIndex, iGroupRange, iGroupRand, iMaxCluster, iLeft, lPlaced,
					blocked, iRange)
		if iLeft <= 0:
			break


def _canProspect(argsList):
	global _noGroundCache
	ePlayer = int(argsList[0].ePlayer)
	if not _isAsked(ePlayer):
		return False				# AI players: two or three engine calls
	GAME = GC.getGame()
	if GAME.GetWorldBuilderMode():
		return False
	lNew = _newMapBonuses()
	if not lNew:
		return False
	lMissing = _missing()
	if len(lMissing) * PROSPECT_SHARE[1] < len(lNew) * PROSPECT_SHARE[0]:
		return False				# the usual answer in a game begun with round 7: one stored count per resource
	if GAME.isNetworkMultiPlayer():
		return True					# game state only and no scan on every machine: choice 1 may then show greyed
	# Most are missing. Ask only if the prospectors could find something: one map scan, which the popup's own
	# questions (canSend, the help line) use again in this turn. A map without ground for any of them is remembered
	# for the session, so that it is not scanned again every turn.
	key = (GC.getMap().numPlots(), tuple(lMissing))
	if _noGroundCache == key:
		return False
	if _prospectView(False):
		return True
	_noGroundCache = key
	return False


def canProspect(argsList):
	"""Trigger PythonCanDo of EVENTTRIGGER_HZ_PROSPECTORS, argsList = (EventTriggeredData,). True only for a human
	player, outside WorldBuilder, while at least two thirds of the new map resources have no copy on the map and
	at least one of those has a plot to stand on. An AI player and a game that has the resources cost a few engine
	calls (one stored count per resource); the map is scanned only while most are missing - in the turn the popup
	comes, or once per session on a map with no ground for them. False on any failure."""
	try:
		return _canProspect(argsList)
	except:
		_log("canProspect")
		return False


def _prospectView(bDisplayOnly):
	"""[the missing new map resources that have at least one plot to stand on], in map-resource order. One map
	scan, no random number. Remembered for the game turn (the trigger's test asks first, then the popup when it
	opens, the help line on every hover, the engine again when the choice is made); in a network game only the help
	line uses the memory."""
	global _viewCache
	GAME = GC.getGame()
	key = (GC.getMap().numPlots(), GAME.getGameTurn())
	if _viewCache is not None and _viewCache[0] == key:
		if bDisplayOnly or not GAME.isNetworkMultiPlayer():
			return _viewCache[1]
	out = []
	lMissing = _missing()
	if lMissing:
		scan = _scanFor(lMissing)
		for iBonus in lMissing:
			if scan["cands"][iBonus][0] or scan["cands"][iBonus][1]:
				out.append(iBonus)
	_viewCache = (key, out)
	return out


def canSend(argsList):
	"""Event PythonCanDo of EVENT_HZ_PROSPECTORS_1, argsList = (eEvent, EventTriggeredData): True if at least one
	missing resource has a plot to stand on (always so when the trigger asked in a single-player game; in a network
	game the popup can come without, and then shows this choice greyed); False when a test forces choice 2. True on
	any failure (the callback then decides)."""
	try:
		if TEST_FORCE_CHOICE == 2:
			return False
		return len(_prospectView(False)) > 0
	except:
		_log("canSend")
		return True


def _reportProspect(ePlayer, placed):
	"""Tell the player who chose: one summary line, then one line for every resource found that its team can see
	(reveal technology known), pointing at a deposit on a plot the team has revealed if there is one."""
	if not _isAsked(ePlayer):
		return
	import CvUtil
	TR = CyTranslator()
	MAP = GC.getMap()
	lFound = []
	nDeposits = 0
	for iBonus in placed.keys():
		if placed[iBonus]:
			lFound.append(iBonus)
			nDeposits += len(placed[iBonus])
	lFound.sort()
	iColor = GC.getInfoTypeForString("COLOR_HIGHLIGHT_TEXT")
	if nDeposits:
		szText = TR.getText("TXT_KEY_HZ_TAPESTRY_PROSPECT_DONE", (nDeposits, len(lFound)))
	else:
		szText = TR.getText("TXT_KEY_HZ_TAPESTRY_PROSPECT_NONE", ())
	CvUtil.sendMessage(szText, ePlayer, MESSAGE_TIME, eColor=iColor, bForce=False)
	iTeam = GC.getPlayer(ePlayer).getTeam()
	if iTeam < 0:
		return
	pTeam = GC.getTeam(iTeam)
	for iBonus in lFound:
		info = GC.getBonusInfo(iBonus)
		iTech = info.getTechReveal()
		if iTech >= 0 and not pTeam.isHasTech(iTech):
			continue
		szLine = TR.getText("TXT_KEY_HZ_TAPESTRY_PROSPECT_FOUND", (info.getDescription(), len(placed[iBonus])))
		for x, y in placed[iBonus]:
			if MAP.plot(x, y).isRevealed(iTeam, False):
				CvUtil.sendMessage(szLine, ePlayer, MESSAGE_TIME, info.getButton(), iColor, x, y, True, True, bForce=False)
				break
		else:
			CvUtil.sendMessage(szLine, ePlayer, MESSAGE_TIME, info.getButton(), iColor, bForce=False)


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


def _doProspect(argsList):
	global _viewCache
	ePlayer = int(argsList[1].ePlayer)
	t0 = _clock()
	placed = {}
	wanted = {}
	nMissing = len(_missing())
	lNew = _newMapBonuses()
	if lNew:
		MAP = GC.getMap()
		scan = _scanFor(lNew)
		iWorldSize = int(MAP.getWorldSize())
		deco = []
		for iBonus in lNew:
			deco.append((GC.getBonusInfo(iBonus).getPlacementOrder(), iBonus))
		deco.sort()						# the engine's order: placement order, then index
		for iOrder, iBonus in deco:
			placed[iBonus] = []
			if not scan["cands"][iBonus][0] and not scan["cands"][iBonus][1]:
				continue				# nowhere to stand: nothing is rolled for it
			try:
				iCount = _target(iBonus, scan["elig"][iBonus], iWorldSize)
				wanted[iBonus] = iCount
				# horizons-firmament begin - round 9's first copy near a habitat (counted below with the others)
				_firstCopy(scan, iBonus, placed[iBonus])
				# horizons-firmament end
				iCount -= MAP.getNumBonuses(iBonus)		# copies the engine's own discovery has put there already
				if iCount > 0:
					_placeBonus(scan, iBonus, iCount, iWorldSize, placed[iBonus])
			except:
				_log("doProspect: placing")
	_viewCache = None
	fSeconds = None
	t1 = _clock()
	if t0 is not None and t1 is not None:
		fSeconds = t1 - t0
	try:
		counts = {}
		targets = {}
		nDeposits = 0
		nFound = 0
		for iBonus in placed.keys():
			n = len(placed[iBonus])
			sType = GC.getBonusInfo(iBonus).getType()
			counts[sType] = n
			targets[sType] = wanted.get(iBonus, 0)
			nDeposits += n
			if n:
				nFound += 1
		prospectLog.append((GC.getGame().getGameTurn(), ePlayer, nDeposits, nFound, counts, fSeconds, targets))
		szTime = ""
		if fSeconds is not None:
			szTime = " in %.2f s" % fSeconds
		sys.stdout.write("HzTapestry: the Prospectors - %d deposits of %d resources placed (%d of the %d new map "
			"resources had no copy on the map)%s\n" % (nDeposits, nFound, nMissing, len(lNew), szTime))
	except:
		pass
	try:
		_reportProspect(ePlayer, placed)
	except:
		_log("doProspect: report")


def doProspect(argsList):
	"""Event PythonCallback of EVENT_HZ_PROSPECTORS_1, argsList = (eEvent, EventTriggeredData): bring every new map
	resource up to the number of copies the engine's own formula gives (minus the copies it already has - usually
	none), by the engine's rules (see the top of this section), and tell the player. The map is scanned anew here."""
	try:
		_doProspect(argsList)
	except:
		_log("doProspect")


def _prospectHelp(argsList):
	lView = _prospectView(True)
	TR = CyTranslator()
	if not lView:
		return TR.getText("TXT_KEY_EVENT_HZ_PROSPECTORS_1_HELP_NONE", ())
	szText = TR.getText("TXT_KEY_EVENT_HZ_PROSPECTORS_1_HELP", (len(lView),))
	names = []
	for iBonus in lView[:PROSPECT_HELP_NAMES]:
		names.append(GC.getBonusInfo(iBonus).getDescription())
	szText = szText + u"\n" + u", ".join(names)
	if len(lView) > PROSPECT_HELP_NAMES:
		szText = szText + u" " + TR.getText("TXT_KEY_HZ_TAPESTRY_AND_MORE", (len(lView) - PROSPECT_HELP_NAMES,))
	return szText + u"."


def getProspectHelp(argsList):
	"""Event PythonHelp of EVENT_HZ_PROSPECTORS_1, argsList = (eEvent, EventTriggeredData): how many of the missing
	resources have a place on this map, and their names. Draws no random number. An empty text on any failure."""
	try:
		return _prospectHelp(argsList)
	except:
		_log("getProspectHelp")
		return u""


def prospectReport():
	"""For tests and the bench: [(Type, copies on the map, plots that can have it, of those without / with an
	improvement and no city, looked for without its latitude limits)] for every new map resource. One scan; nothing
	is changed, no random number drawn, nothing remembered."""
	out = []
	try:
		lNew = _newMapBonuses()
		if lNew:
			MAP = GC.getMap()
			scan = _scanFor(lNew)
			for iBonus in lNew:
				out.append((GC.getBonusInfo(iBonus).getType(), MAP.getNumBonuses(iBonus), scan["elig"][iBonus],
					len(scan["cands"][iBonus][0]), len(scan["cands"][iBonus][1]), iBonus in scan["nolat"]))
	except:
		_log("prospectReport")
	return out
