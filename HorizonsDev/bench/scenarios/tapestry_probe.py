# Scenario for the bench hook (Python 2.4): batch TX of round 7 - the Old Books, the story pacer and the Prospectors
# (Assets\Python\Contrib\HzTapestry.py; wrappers hzTapestry* in CvRandomEventInterface.py).
# Written by the TX Python author on 2026-11-14, who starts no game. It has been played against fake engine objects
# inside the game's python24.dll (py_check\stub_test_tx.py, section 16) and every engine call in it is checked against
# the DLL's Python API (bench\api_names.py), but it has NOT run in the game: correct it where the real run disagrees.
# Copy it to HorizonsDev\bench\scenarios\ ; commands and pass criteria are in staging\TX\_work\BENCH_TESTS_TX.md.
#
# Output: "R7 OK TX <id> ..." / "R7 FAIL TX <id> ..." for every check, "TXB <mode> ..." for facts, and at the end
# "TXB RESULT <new|save>: PASS (n checks)" or "TXB RESULT <new|save>: FAIL (...)", then "TXB DONE" (stop pattern).
#
# It decides by itself what it is looking at:
#   a new game (no turn played yet) -> mode "new": for scn_turns turns nobody may have a gap, be asked or be granted;
#       the Prospectors may not come when the map generator has placed the new resources
#   a loaded save                   -> mode "save": the gaps of every player at load; the AI players are asked during
#       the loaded game turn, player 0 at the start of the next one (the AI answers for it: autoplay); who was
#       granted what, in how many seconds; the Prospectors for the active player (test switch), every plot compared
#       with the map at load
# In both: the story pacer's table against the trigger Types, its answers on every turn, and the turn of every story
# that has fired.
#
# Order of the hook's callbacks in a loaded game (bench\out\r6d2b\bench.log): onStart at load (game turn T, player 0 in
# mid-turn and already on AI autoplay) - the other players' turns T, onPlayerEnd(i, T) after each - onTurn(T) - the
# turn number goes up - onPlayerBegin(0, T+1), player 0's turn processing with its events, onPlayerEnd(0, T+1) - ...
#
# cfg keys (ctl:...), all optional:
#   scn_turns=N     new game: turns to watch (default 5)
#   scn_names=1     list every gap Type at load
#   scn_reauto=0    do NOT set AI autoplay again for player 0 when its turn starts (default: set it - the hook's
#                   autoplay is gone by then, and a human player 0 gets popups that nobody answers: ATLAS_TESTS.md)
#   scn_prospect=0  leave the Prospectors' test switch off (then nobody is asked while the AI runs the human seat)
#   scn_choice=2    the AI must take choice 2 of the Prospectors ("The maps are full enough"); default: the first
#                   possible choice, "Send out the prospectors"
#   scn_direct=1    fire the Prospectors by hand at load (CyPlayer.trigger) and compare every plot at once: the exact test
#   scn_brute=0     skip the probe's own count of CvPlot::canHaveBonus over every plot (17 x 21,600 calls on the big map)
#   scn_more=N      save: watch N more turns after player 0's turn (nobody is asked twice); run it with turns=N+3
#
# THE ORDER OF THE OFFERS (bench finding F1). No AI player may enter its Old Books while a human seat that has gaps
# has not answered. Under the hook's AI autoplay no seat is human, so the AI players enter at once (as in a game
# without a human) and the rule is not exercised. Run the save with ctl:endturn=1 (the seat stays human while the
# other players finish the loaded turn): then B6 judges that turn - no grant, no new technology in the human seat's
# team - and, when the seat's next turn starts, the probe hands the seat to the AI (scn_reauto), which answers
# "enter"; B7 judges the order of the grants when that game turn is over. With scn_reauto=0 the seat stays human, its
# popup waits (nothing unattended can press a button), and B8 judges that nobody has entered anything.
# The engine shows a chosen event to Python for three game turns only (CvPlayer::checkExpireEvent, CvPlayer.cpp
# 22764): the probe notes a choice when it sees it (latch).
from CvPythonExtensions import *
GC = CyGlobalContext()
ST = {"bad": [], "nok": 0, "seen": 0, "pseen": 0, "s2turns": 0, "s2answers": 0, "s3ok": 0, "seats": [], "ptook": [],
	"skipped": []}
TECH_PREFIX = "TECH_HZ_"
BONUS_PREFIX = "BONUS_HZ_"
STORY_PREFIX = "EVENTTRIGGER_HZ_Z"
STORY_EVENT_PREFIX = "EVENT_HZ_Z"


class D:
	"""stands in for EventTriggeredData: the hooks read only ePlayer and eTrigger"""
	def __init__(self, ePlayer, eTrigger=-1):
		self.ePlayer = ePlayer
		self.eTrigger = eTrigger


def ok(what):
	ST["nok"] += 1
	log("R7 OK TX %s" % what)


def bad(what):
	ST["bad"].append(what)
	log("R7 FAIL TX %s" % what)


def chk(cond, what):
	if cond:
		ok(what)
	else:
		bad(what)


def note(what):
	log("TXB %s %s" % (ST.get("mode", "-"), what))


def asc(s):
	try:
		return s.encode("ascii", "replace").replace("\n", " / ")
	except:
		return str(s)


def clock():
	import time
	return time.clock()


def T(s):
	return GC.getInfoTypeForString(s)


def running():
	return not ST.get("done") and ST.get("mode") in ("new", "save")


# ------------------------------------------------------------------------------------------------ the Old Books
def techCount(iTeam):
	team = GC.getTeam(iTeam)
	n = 0
	nNew = 0
	for i in xrange(GC.getNumTechInfos()):
		if team.isHasTech(i):
			n += 1
			if GC.getTechInfo(i).getType().startswith(TECH_PREFIX):
				nNew += 1
	return n, nNew


def occurred(pl):
	out = []
	for k in (0, 1):
		if ST["ev"][k] >= 0 and pl.getEventOccured(ST["ev"][k]) is not None:
			out.append(k + 1)
	return out


def snapshot(tag):
	"""{player: (team, techs, new techs, gaps)} of every living player that is no NPC; one log line each"""
	import HzTapestry
	rows = {}
	for iPlayer, iTeam, bHuman, lTypes in HzTapestry.gapReport():
		pl = GC.getPlayer(iPlayer)
		n, nNew = techCount(iTeam)
		rows[iPlayer] = (iTeam, n, nNew, len(lTypes))
		note("%s player %d team %d (%s, era %d, %d cities, human %s): techs %d (new %d), gaps %d, research %d, queue %d, "
			"adjacent %d, choices taken %s" % (tag, iPlayer, iTeam, asc(pl.getCivilizationShortDescription(0)),
			pl.getCurrentEra(), pl.getNumCities(), bHuman, n, nNew, len(lTypes), pl.getCurrentResearch(),
			pl.getLengthResearchQueue(), GC.getTeam(iTeam).getNumAdjacentResearch(), occurred(pl)))
		if cfg.get("scn_names") == "1" and tag == "load" and lTypes:
			note("%s player %d gaps: %s" % (tag, iPlayer, " ".join([t[len(TECH_PREFIX):] for t in lTypes])))
	return rows


def timing(tag):
	"""one round of every trigger test of batch TX through the real entry points, twice (cold, remembered)"""
	import CvRandomEventInterface as REI
	n = GC.getMAX_PC_PLAYERS()
	stories = ST.get("stories", {}).keys()
	for label in ("first", "again"):
		t0 = clock()
		nBooks = 0
		for iPlayer in xrange(n):
			if REI.hzTapestryCanOldBooks((D(iPlayer),)):
				nBooks += 1
		t1 = clock()
		nPro = 0
		for iPlayer in xrange(n):
			if REI.hzTapestryCanProspect((D(iPlayer),)):
				nPro += 1
		t2 = clock()
		for iTrigger in stories:
			REI.hzTapestryStoryTurn((D(0, iTrigger),))
		t3 = clock()
		note("%s trigger tests for all %d player slots (%s): Old Books %.4f s (True for %d), Prospectors %.4f s (True "
			"for %d); story pacer %.4f s for %d stories and one player" % (tag, n, label, t1 - t0, nBooks, t2 - t1, nPro,
			t3 - t2, len(stories)))


def booksStart():
	import HzTapestry
	import CvRandomEventInterface as REI
	GAME = GC.getGame()
	nNew = 0
	for i in xrange(GC.getNumTechInfos()):
		if GC.getTechInfo(i).getType().startswith(TECH_PREFIX):
			nNew += 1
	pl = GC.getPlayer(0)
	note("start: game turn %d, tech infos %d (TECH_HZ_ %d), Old Books trigger id %d, event ids %s, player 0 isHuman %s "
		"humanDisabled %s autoplay %d, active player %d, No Events option %s" % (ST["t0"], GC.getNumTechInfos(), nNew,
		ST["trigger"], ST["ev"], pl.isHuman(), pl.isHumanDisabled(), GAME.getAIAutoPlay(0), GAME.getActivePlayer(),
		GAME.isOption(GameOptionTypes.GAMEOPTION_NO_EVENTS)))
	chk(nNew > 0 and ST["trigger"] >= 0 and -1 not in ST["ev"], "B0 the round-7 technologies (%d) and the Old Books "
		"trigger and its two events are loaded" % nNew)
	if GAME.isOption(GameOptionTypes.GAMEOPTION_NO_EVENTS):
		bad("B0 the game runs with No Events: the engine never asks (CvPlayer::doEvents returns at once)")
	timing("load")
	ST["load"] = snapshot("load")
	note("load: HzTapestry errors %s" % HzTapestry._errors)
	withGaps = [(iPlayer, row[3]) for iPlayer, row in ST["load"].items() if row[3] != 0]
	withGaps.sort()
	if ST["mode"] == "save":
		g0 = ST["load"].get(0, (0, 0, 0, 0))[3]
		chk(g0 >= 3, "B2 player 0's team has %d gaps at load (3 or more = a game from before round 7, with the woven tree "
			"installed)" % g0)
		if g0 > 0 and ST["ev"][0] >= 0:
			t0 = clock()
			szHelp = asc(REI.hzTapestryOldBooksHelp((ST["ev"][0], D(0))))
			chk(szHelp.find("%d" % g0) >= 0 and szHelp.find("TXT_KEY") < 0, "B3 the help of choice 1 for player 0 names "
				"the %d technologies (%.4f s): %s" % (g0, clock() - t0, szHelp[:700]))
			szHelp2 = asc(REI.hzTapestryOldBooksHelp((ST["ev"][1], D(0))))
			chk(len(szHelp2) > 20 and szHelp2 != szHelp and szHelp2.find("TXT_KEY") < 0, "B3 the help of choice 2 says "
				"what a player who declines gets later: %s" % szHelp2[:300])
		ST["seats"] = seatsAtLoad()
		if ST["seats"]:
			note("human seats with gaps at load: %s - the order rule applies: no AI player may enter its Old Books before "
				"they have answered (checks B6 and B7, or B8)" % ST["seats"])
		else:
			note("no human seat with gaps at load (the AI holds every seat): the AI players enter at once, as in a game "
				"without a human; the order rule is not exercised in this run (for that: ctl:endturn=1)")
	else:
		chk(not withGaps, "B1 new game, start: no player has a gap (players with gaps: %s)" % (withGaps or "none"))


def seatsAtLoad():
	"""the human seats that have gaps to be offered at load: while they have not answered, no AI player may enter"""
	out = []
	for iPlayer, row in ST["load"].items():
		if row[3] >= 3 and GC.getPlayer(iPlayer).isHuman():
			out.append(iPlayer)
	out.sort()
	return out


def afterAI(iTurn):
	"""the other players' turns of the loaded game turn are over; the human seat's next turn is to come"""
	import HzTapestry
	rows = snapshot("after the AI turns")
	if not ST["seats"]:
		return
	wrong = []
	if HzTapestry.grantLog:
		wrong.append("%d grant(s) during the loaded turn, player / technologies: %s" % (len(HzTapestry.grantLog),
			[(g[1], g[3]) for g in HzTapestry.grantLog]))
	nWait = 0
	for iPlayer, row in ST["load"].items():
		if iPlayer not in ST["seats"] and iPlayer in rows and row[3] >= 3:
			nWait += 1
	facts = []
	for iPlayer in ST["seats"]:
		if iPlayer not in rows:
			continue
		iTeam, n0, new0, gaps0 = ST["load"][iPlayer]
		n1, new1, gaps1 = rows[iPlayer][1:]
		facts.append("player %d: technologies %d -> %d, new ones %d -> %d, gaps %d -> %d" % (iPlayer, n0, n1, new0, new1,
			gaps0, gaps1))
		if new1 != new0:
			wrong.append("player %d's team received %d new technologies before its own offer" % (iPlayer, new1 - new0))
	chk(not wrong, "B6 the order, loaded turn %d: while the human seat(s) %s had not answered, no AI player entered its "
		"Old Books (%d other players with 3 or more gaps waited) and no new technology reached a human seat's team "
		"before its own offer (%s)%s" % (iTurn, ST["seats"], nWait, "; ".join(facts),
		(wrong and " - BUT " + "; ".join(wrong)) or ""))


def finishOpen(iTurn):
	"""the human seat is still human after its turn processing: its popup waits, so nobody may have entered anything"""
	import HzTapestry
	after = snapshot("end")
	kept = []
	for iPlayer, row in ST["load"].items():
		if row[3] >= 3 and iPlayer in after and after[iPlayer][3] >= 3:
			kept.append(iPlayer)
	kept.sort()
	chk(not HzTapestry.grantLog, "B8 the order, turn %d: the human seat has not answered (its popup waits; nothing "
		"unattended can press a button) and nobody has entered anything: grants %d, players that keep their 3 or more "
		"gaps %s" % (iTurn, len(HzTapestry.grantLog), kept))
	storyTurn()
	prospectWatch("after player 0's turn %d" % iTurn, False)
	timing("end")
	result()


def grants(iPlayer):
	import HzTapestry
	while ST["seen"] < len(HzTapestry.grantLog):
		g = HzTapestry.grantLog[ST["seen"]]
		ST["seen"] += 1
		szTime = "not measured"
		if g[4] is not None:
			szTime = "%.2f s" % g[4]
		szWhen = "at the end of the game turn"
		if iPlayer >= 0:
			szWhen = "after player %d's turn" % iPlayer
		note("GRANT turn %d: player %d (team %d) - %d technologies entered, %s (seen %s)" % (g[0], g[1], g[2], g[3],
			szTime, szWhen))


def reauto(iTurn):
	pl = GC.getPlayer(0)
	if cfg.get("scn_reauto", "1") != "1" or not pl.isHuman():
		return
	# ATLAS_TESTS.md, run D (2026-11-13): the hook's autoplay of player 0 is gone when player 0's next turn starts, so
	# player 0 is HUMAN again when its events fire - they become popups that nobody answers, and nothing is recorded.
	GC.getGame().setAIAutoPlay(0, 3 + int(cfg.get("scn_more", "0")))
	note("autoplay set again for player 0 at the start of turn %d (isHuman now %s): the AI answers its popups"
		% (iTurn, pl.isHuman()))


def finishSave(iTurn):
	import HzTapestry
	after = snapshot("end")
	granted = {}
	for g in HzTapestry.grantLog:
		granted[g[2]] = granted.get(g[2], 0) + g[3]
	wrong = []
	nAsked = 0
	for iPlayer, row in ST["load"].items():
		iTeam, n0, new0, gaps0 = row
		if iPlayer not in after:
			note("end player %d is no longer alive" % iPlayer)
			continue
		n1, new1, gaps1 = after[iPlayer][1:]
		nGr = granted.get(iTeam, 0)
		if gaps0 >= 3:
			# asked, and the AI (autoplay: player 0 too) takes choice 1. A gap that ordinary research finished in the
			# same turn before the question (research comes before events in CvPlayer::doTurn) is not entered again.
			nAsked += 1
			if gaps1 >= 3:
				wrong.append("player %d: %d gaps at load, still %d - the question never came" % (iPlayer, gaps0, gaps1))
			if nGr > 0 and gaps1 != 0:
				wrong.append("player %d: %d gaps left after the grant" % (iPlayer, gaps1))
			if nGr > gaps0:
				wrong.append("team %d had %d gaps at load but %d technologies were entered" % (iTeam, gaps0, nGr))
			if new1 - new0 < nGr or n1 - n0 < nGr:
				wrong.append("player %d: techs %d -> %d, new %d -> %d, but %d were entered" % (iPlayer, n0, n1, new0, new1, nGr))
			if 0 < nGr < gaps0:
				note("end note: team %d - %d of its %d gaps were researched in the ordinary way before the question"
					% (iTeam, gaps0 - nGr, gaps0))
		elif nGr != 0:
			wrong.append("team %d had only %d gaps at load (fewer than 3) but %d technologies were entered" % (iTeam, gaps0, nGr))
		note("end player %d team %d: techs %d -> %d, new techs %d -> %d, gaps %d -> %d, entered by the Old Books %d"
			% (iPlayer, iTeam, n0, n1, new0, new1, gaps0, gaps1, nGr))
	for w in wrong:
		bad("B4 %s" % w)
	if not wrong:
		ok("B4 the Old Books: %d players had 3 or more gaps at load; each was asked, the AI entered them (at most the "
			"gaps at load), none is left; players with fewer than 3 gaps were not touched" % nAsked)
	if ST["seats"]:
		seatTeams = [ST["load"][i][0] for i in ST["seats"]]
		iLastSeat = -1
		iFirstOther = -1
		k = 0
		for g in HzTapestry.grantLog:
			if g[2] in seatTeams:
				iLastSeat = k
			elif iFirstOther < 0:
				iFirstOther = k
			k += 1
		facts = []
		for i in ST["seats"]:
			facts.append("player %d: %d entered of its %d gaps at load" % (i, granted.get(ST["load"][i][0], 0), ST["load"][i][3]))
		chk(iLastSeat >= 0 and (iFirstOther < 0 or iLastSeat < iFirstOther), "B7 the order: the human seat's team was "
			"entered first (%s; a difference is what ordinary research finished at that turn start), the other players "
			"after it (grants in order, player / technologies: %s)" % ("; ".join(facts),
			[(g[1], g[3]) for g in HzTapestry.grantLog]))
	times = [g[4] for g in HzTapestry.grantLog if g[4] is not None]
	if times:
		note("end grant times: player 0's team %s; largest %.2f s" % (
			["%.2f s" % g[4] for g in HzTapestry.grantLog if g[1] == 0 and g[4] is not None] or "none", max(times)))
	storyTurn()
	prospectWatch("after player 0's turn %d" % iTurn, False)
	timing("end")
	ST["grantsAtEnd"] = len(HzTapestry.grantLog)
	iMore = int(cfg.get("scn_more", "0"))
	if iMore > 0:
		ST["until"] = iTurn + iMore
		ST["idle"] = {}
		note("watching %d more turns (until the end of game turn %d)" % (iMore, ST["until"]))
	else:
		result()


def moreTurn(iTurn):
	import HzTapestry
	rows = snapshot("turn %d" % iTurn)
	for iPlayer in rows.keys():
		if GC.getPlayer(iPlayer).getCurrentResearch() < 0:
			ST["idle"][iPlayer] = ST["idle"].get(iPlayer, 0) + 1
	if iTurn >= ST["until"]:
		chk(len(HzTapestry.grantLog) == ST["grantsAtEnd"], "B5 %d more turns: nobody was asked a second time (grants %d "
			"-> %d)" % (int(cfg.get("scn_more", "0")), ST["grantsAtEnd"], len(HzTapestry.grantLog)))
		note("end of game turns without a research choice, per player: %s (every turn = look at that player: an AI with "
			"technologies left to research should have one)" % (sorted(ST["idle"].items()) or "none"))
		result()


def newTurn(iTurn):
	import HzTapestry
	rows = snapshot("turn %d" % iTurn)
	wrong = []
	for iPlayer, row in rows.items():
		if row[3] != 0:
			wrong.append("player %d has %d gaps" % (iPlayer, row[3]))
		if occurred(GC.getPlayer(iPlayer)):
			wrong.append("player %d was asked (choices %s)" % (iPlayer, occurred(GC.getPlayer(iPlayer))))
	if HzTapestry.grantLog:
		wrong.append("something was granted: %s" % HzTapestry.grantLog)
	chk(not wrong, "B1 new game, turn %d: nobody has a gap, nobody was asked, nothing was granted%s"
		% (iTurn, (wrong and " - BUT " + "; ".join(wrong)) or ""))
	if iTurn >= ST["t0"] + int(cfg.get("scn_turns", "5")):
		timing("end")
		result()


# ----------------------------------------------------------------------------------------------- the story pacer
def storyEra(sType):
	"""the probe's own reading of EVENTTRIGGER_HZ_Z<letter>_E<nn>_<NAME> (not HzTapestry's): the era number or -1"""
	if not sType.startswith(STORY_PREFIX):
		return -1
	rest = sType[len(STORY_PREFIX):]
	if len(rest) < 7 or rest[0] < "A" or rest[0] > "Z" or rest[1:3] != "_E" or not rest[3:5].isdigit() or rest[5] != "_":
		return -1
	return int(rest[3:5])


def storyStart():
	import HzTapestry
	byEra = {}
	for i in xrange(GC.getNumEventTriggerInfos()):
		iEra = storyEra(GC.getEventTriggerInfo(i).getType())
		if iEra >= 0:
			byEra.setdefault(iEra, []).append(i)
	exp = {}
	eras = byEra.keys()
	eras.sort()
	for iEra in eras:
		lst = byEra[iEra]
		for r in xrange(len(lst)):
			exp[lst[r]] = (8 * len(lst), 8 * r)
		note("stories of era %02d: %d, one may fire every 8 turns, each once in %d turns" % (iEra, len(lst), 8 * len(lst)))
	ST["stories"] = exp
	table = HzTapestry._stories()
	chk(table == exp, "S1 the story pacer's table is the slot rule applied to the loaded trigger Types: %d story "
		"triggers in %d eras (table %d entries)" % (len(exp), len(byEra), len(table)))
	evs = []
	for e in xrange(GC.getNumEventInfos()):
		if GC.getEventInfo(e).getType().startswith(STORY_EVENT_PREFIX):
			evs.append(e)
	if not evs and exp:
		evs = range(GC.getNumEventInfos())		# the events are named otherwise: look at all of them
	ST["sev"] = evs
	ST["sfired"] = {}
	storyTurn()


def storyTurn():
	"""S2: on this game turn the wrapper says True exactly for the stories whose slot it is, and True for a trigger
	that is no story. S3: every story event that has occurred carries a turn that is its story's slot."""
	if ST.get("stories") is None:
		return
	import CvRandomEventInterface as REI
	iTurn = GC.getGame().getGameTurn()
	wrong = []
	for iTrigger, pace in ST["stories"].items():
		bWant = (iTurn % pace[0] == pace[1])
		if bool(REI.hzTapestryStoryTurn((D(0, iTrigger),))) != bWant:
			wrong.append(GC.getEventTriggerInfo(iTrigger).getType())
	if ST["trigger"] >= 0 and REI.hzTapestryStoryTurn((D(0, ST["trigger"]),)) is not True:
		wrong.append("EVENTTRIGGER_HZ_OLD_BOOKS (no story: must be True)")
	ST["s2turns"] += 1
	ST["s2answers"] += len(ST["stories"]) + 1
	if wrong:
		bad("S2 game turn %d: hzTapestryStoryTurn differs from the slot rule for %s" % (iTurn, wrong[:6]))
	for iPlayer in xrange(GC.getMAX_PC_PLAYERS()):
		pl = GC.getPlayer(iPlayer)
		if not pl.isAlive():
			continue
		for e in ST["sev"]:
			d = pl.getEventOccured(e)
			if d is None:
				continue
			iTrigger = int(d.eTrigger)
			if iTrigger not in ST["stories"] or (iPlayer, iTrigger) in ST["sfired"]:
				continue
			ST["sfired"][(iPlayer, iTrigger)] = d.iTurn
			pace = ST["stories"][iTrigger]
			sType = GC.getEventTriggerInfo(iTrigger).getType()
			if d.iTurn % pace[0] == pace[1]:
				ST["s3ok"] += 1
				note("story fired: player %d %s on game turn %d (slot %d of %d), choice %s" % (iPlayer, sType, d.iTurn,
					pace[1], pace[0], GC.getEventInfo(e).getType()))
			else:
				bad("S3 story %s fired for player %d on game turn %d, which is not its slot (turn modulo %d must be %d)"
					% (sType, iPlayer, d.iTurn, pace[0], pace[1]))


# ----------------------------------------------------------------------------------------------- the Prospectors
def newBonuses():
	out = []
	for k in xrange(GC.getNumMapBonuses()):
		iBonus = GC.getMapBonus(k)
		if GC.getBonusInfo(iBonus).getType().startswith(BONUS_PREFIX):
			out.append(iBonus)
	return out


def short(iBonus):
	return GC.getBonusInfo(iBonus).getType()[len(BONUS_PREFIX):]


def snapPlots():
	snap = []
	for p in GC.getMap().plots():
		snap.append((p.getBonusType(-1), p.getImprovementType(), p.getFeatureType(), p.getRouteType(), p.getOwner()))
	ST["snap"] = snap


def brute(rep):
	"""the probe's own count, with no terrain pre-filter: for every new map resource the plots that
	CvPlot::canHaveBonus accepts (inside its latitudes; without them if there is none inside and the resource has
	no copy on the map)"""
	t0 = clock()
	MAP = GC.getMap()
	plots = MAP.plots()
	elig = {}
	wrong = []
	k = 0
	for iBonus in ST["pnew"]:
		for bNoLat in (False, True):
			here = {}
			c0 = 0
			c1 = 0
			i = 0
			for p in plots:
				if p.canHaveBonus(iBonus, bNoLat):
					here[i] = 1
					if not p.isCity():
						if p.getImprovementType() < 0:
							c0 += 1
						else:
							c1 += 1
				i += 1
			if here or MAP.getNumBonuses(iBonus) > 0:
				break
		elig[iBonus] = here
		row = rep[k]
		if (row[2], row[3], row[4], bool(row[5])) != (len(here), c0, c1, bNoLat):
			wrong.append("%s: HzTapestry %s, plain count %s" % (short(iBonus), (row[2], row[3], row[4], bool(row[5])),
				(len(here), c0, c1, bNoLat)))
		k += 1
	ST["elig"] = elig
	chk(not wrong, "P3 the scan of HzTapestry (terrain pre-filter) finds exactly the plots of a plain count of "
		"CvPlot::canHaveBonus over all %d plots, for each of the %d resources (%.2f s for the plain count)%s"
		% (len(plots), len(ST["pnew"]), clock() - t0, (wrong and " - BUT " + "; ".join(wrong[:5])) or ""))


def gate(iPlayer):
	import CvRandomEventInterface as REI
	return bool(REI.hzTapestryCanProspect((D(iPlayer),)))


def prospectStart():
	import HzTapestry
	import CvRandomEventInterface as REI
	GAME = GC.getGame()
	MAP = GC.getMap()
	lNew = newBonuses()
	ST["pnew"] = lNew
	ST["ptrigger"] = T("EVENTTRIGGER_HZ_PROSPECTORS")
	ST["pev"] = (T("EVENT_HZ_PROSPECTORS_1"), T("EVENT_HZ_PROSPECTORS_2"))
	ST["w"] = MAP.getGridWidth()
	ST["h"] = MAP.getGridHeight()
	ST["wrapX"] = MAP.isWrapX()
	ST["wrapY"] = MAP.isWrapY()
	iActive = GAME.getActivePlayer()
	chk(HzTapestry._newMapBonuses() == lNew, "P1 the new map resources: %d bonuses with the Type prefix BONUS_HZ_ in "
		"the engine's map-resource list: %s" % (len(lNew), " ".join([short(b) for b in lNew]) or "none"))
	if not lNew or ST["ptrigger"] < 0 or -1 in ST["pev"]:
		ST["pskip"] = 1
		asked = [i for i in xrange(GC.getMAX_PC_PLAYERS()) if gate(i)]
		chk(not asked, "P2 no new map resource, or the Prospectors trigger / events are not loaded (batch TR or TX's "
			"events missing): nobody is asked (trigger id %d, event ids %s)" % (ST["ptrigger"], ST["pev"]))
		return
	t0 = clock()
	rep = HzTapestry.prospectReport()
	dt = clock() - t0
	missing = []
	ground = []
	ST["phave"] = {}
	k = 0
	for iBonus in lNew:
		row = rep[k]
		k += 1
		ST["phave"][iBonus] = row[1]
		szLat = ""
		if row[5]:
			szLat = " (no plot inside its latitudes: looked for without them)"
		note("resource %s: %d on the map; %d plots can have it; candidates %d unimproved, %d improved%s"
			% (short(iBonus), row[1], row[2], row[3], row[4], szLat))
		if row[1] == 0:
			missing.append(iBonus)
			if row[3] + row[4] > 0:
				ground.append(iBonus)
	ST["pground"] = ground
	ST["pexpect"] = len(missing) * 3 >= len(lNew) * 2 and len(ground) > 0
	note("the map scan of HzTapestry.prospectReport() over %d plots: %.3f s" % (MAP.numPlots(), dt))
	szWhy = "the question is NOT expected"
	if ST["pexpect"]:
		szWhy = "the question IS expected"
	note("%d new map resources, %d without a copy on the map (two thirds or more needed), %d of those have ground: %s"
		% (len(lNew), len(missing), len(ground), szWhy))
	if ST["mode"] == "save":
		chk(ST["pexpect"], "P2 a map from before round 7: most of the new resources are missing (%d of %d) and %d of "
			"them have ground here" % (len(missing), len(lNew), len(ground)))
	else:
		chk(not ST["pexpect"], "P2 a new map: the generator has placed the new resources (%d of %d without a copy), so "
			"the question does not come" % (len(missing), len(lNew)))
	if cfg.get("scn_brute", "1") == "1":
		brute(rep)
	snapPlots()
	# the trigger's test, as the game asks it: human players only
	wrong = []
	for i in xrange(GC.getMAX_PC_PLAYERS()):
		bWant = bool(GC.getPlayer(i).isHuman()) and ST["pexpect"]
		if gate(i) != bWant:
			wrong.append(i)
	chk(not wrong, "P4 hzTapestryCanProspect without the test switch: True only for a human player while the question "
		"is expected (wrong for players %s)" % (wrong or "none"))
	ST["phuman"] = len([i for i in xrange(GC.getMAX_PC_PLAYERS()) if GC.getPlayer(i).isHuman()])
	if cfg.get("scn_prospect", "1") != "1":
		note("the Prospectors' test switch stays off (scn_prospect=0): only a human player is asked")
		return
	iChoice = int(cfg.get("scn_choice", "0"))
	HzTapestry.setTestMode(True, iChoice)
	ST["pswitch"] = 1
	ST["pchoice"] = iChoice
	note("test switch set: HzTapestry.setTestMode(True, %d) - the active player %d counts as human, the AI answers "
		"for it (0 = the first possible choice, 2 = choice 2)" % (iChoice, iActive))
	t0 = clock()
	b1 = gate(iActive)
	t1 = clock()
	b2 = gate(iActive)
	t2 = clock()
	others = [i for i in xrange(GC.getMAX_PC_PLAYERS()) if i != iActive and gate(i) and not GC.getPlayer(i).isHuman()]
	chk(b1 == ST["pexpect"] and b2 == b1 and not others, "P5 with the test switch: the active player is asked = %s "
		"(first question %.4f s - one map scan while most resources are missing -, again in the same turn %.4f s); no "
		"other AI player is asked" % (b1, t1 - t0, t2 - t1))
	t0 = clock()
	szHelp = asc(REI.hzTapestryProspectHelp((ST["pev"][0], D(iActive))))
	t1 = clock()
	bSend = bool(REI.hzTapestryCanSend((ST["pev"][0], D(iActive))))
	chk(bSend == (len(ground) > 0 and iChoice != 2) and szHelp.find("TXT_KEY") < 0 and (not ground or
		szHelp.find("%d" % len(ground)) >= 0), "P6 choice 1 possible = %s; its help (%.4f s) names the %d resources that "
		"have ground: %s" % (bSend, t1 - t0, len(ground), szHelp[:500]))
	if cfg.get("scn_direct") == "1":
		pl = GC.getPlayer(iActive)
		t0 = clock()
		pl.trigger(ST["ptrigger"])
		note("DIRECT CyPlayer.trigger(EVENTTRIGGER_HZ_PROSPECTORS) for player %d at load: %.3f s (isHuman %s; a human "
			"player gets a popup instead, and nothing can be checked before it is answered)" % (iActive, clock() - t0,
			pl.isHuman()))
		latch()
		prospectWatch("fired by hand at load", True)


def prospectWatch(tag, bExact):
	if ST.get("pskip") or ST.get("pnew") is None:
		return
	import HzTapestry
	n = len(HzTapestry.prospectLog)
	if n > ST["pseen"]:
		if ST["pseen"] > 0:
			bad("P7 the prospectors' callback ran a second time (%s)" % tag)
		ST["pseen"] = n
		prospectAfter(tag, bExact)


def dist(k1, k2):
	w = ST["w"]
	h = ST["h"]
	dx = abs(k1 % w - k2 % w)
	if ST["wrapX"] and w - dx < dx:
		dx = w - dx
	dy = abs(k1 // w - k2 // w)
	if ST["wrapY"] and h - dy < dy:
		dy = h - dy
	return max(dx, dy)


def prospectAfter(tag, bExact):
	"""the map now against the map at load: where the deposits stand and what else has changed"""
	import HzTapestry
	GAME = GC.getGame()
	MAP = GC.getMap()
	run = HzTapestry.prospectLog[-1]
	isNew = {}
	for iBonus in ST["pnew"]:
		isNew[iBonus] = 1
	snap = ST["snap"]
	plots = MAP.plots()
	iTeam = GC.getPlayer(GAME.getActivePlayer()).getTeam()
	placed = {}
	bonusAt = {}
	otherBonus = []
	onCity = []
	hadBonus = []
	impChanged = []
	notElig = []
	touched = []
	nElse = 0
	nImproved = 0
	nSeen = 0
	terr = {}
	owners = {}
	k = 0
	for p in plots:
		iBonus = p.getBonusType(-1)
		s = snap[k]
		if iBonus >= 0:
			bonusAt[k] = iBonus
		if iBonus != s[0]:
			if iBonus in isNew:
				placed.setdefault(iBonus, []).append(k)
				if s[0] != -1:
					hadBonus.append(k)
				if p.isCity():
					onCity.append(k)
				if s[1] >= 0:
					nImproved += 1
				if p.getImprovementType() != s[1]:
					impChanged.append(k)
				if (p.getFeatureType(), p.getRouteType(), p.getOwner()) != s[2:5]:
					touched.append(k)
				if ST.get("elig") is not None and k not in ST["elig"][iBonus]:
					notElig.append(k)
				if p.isRevealed(iTeam, False):
					nSeen += 1
				sTerrain = GC.getTerrainInfo(p.getTerrainType()).getType().replace("TERRAIN_", "")
				terr.setdefault(iBonus, {})
				terr[iBonus][sTerrain] = terr[iBonus].get(sTerrain, 0) + 1
				owners[p.getOwner()] = owners.get(p.getOwner(), 0) + 1
			else:
				otherBonus.append((k % ST["w"], k // ST["w"], s[0], iBonus))
		elif (p.getImprovementType(), p.getFeatureType(), p.getRouteType(), p.getOwner()) != s[1:5]:
			nElse += 1
		k += 1
	nAll = 0
	for iBonus in placed.keys():
		nAll += len(placed[iBonus])
	szTime = "not measured"
	if run[5] is not None:
		szTime = "%.3f s" % run[5]
	note("PROSPECT %s: logged on game turn %d for player %d: %d deposits of %d resources, placement %s (its own map scan "
		"included)" % (tag, run[0], run[1], run[2], run[3], szTime))
	wrong = []
	nTrickle = 0
	for iBonus in ST["pnew"]:
		sType = GC.getBonusInfo(iBonus).getType()
		nMap = len(placed.get(iBonus, []))			# plots that have got this resource since load
		nLog = run[4].get(sType, 0)
		if MAP.getNumBonuses(iBonus) != ST["phave"][iBonus] + nMap:
			wrong.append("%s: %d at load + %d plots since, but CyMap.getNumBonuses says %d" % (short(iBonus),
				ST["phave"][iBonus], nMap, MAP.getNumBonuses(iBonus)))
		if nMap < nLog or (bExact and nMap != nLog):
			wrong.append("%s: %d placed by the log, %d plots have got it" % (short(iBonus), nLog, nMap))
		elif nMap > nLog:
			nTrickle += nMap - nLog				# the engine's own discovery, in the game turn between
		note("PROSPECT %s: %d at load, wanted %d, placed %d, on the map now %d, on terrain %s" % (short(iBonus),
			ST["phave"][iBonus], run[6].get(sType, 0), nLog, MAP.getNumBonuses(iBonus),
			sorted(terr.get(iBonus, {}).items()) or "-"))
	chk(not wrong and nAll - nTrickle == run[2], "P8 the deposits on the map are those of the log: %d deposits of %d "
		"resources, and CyMap.getNumBonuses agrees for each%s%s" % (run[2], run[3], (nTrickle and " (besides them %d "
		"copies from the engine's own discovery in the game turn between; P9 and P12 cannot tell those from deposits)"
		% nTrickle) or "", (wrong and " - BUT " + "; ".join(wrong[:5])) or ""))
	chk(not onCity and not hadBonus, "P9 no deposit under a city (%d) and none on a plot that had a resource (%d)"
		% (len(onCity), len(hadBonus)))
	note("PROSPECT deposits by owner (-1 = nobody): %s; on plots the active player's team has revealed: %d of %d; on "
		"plots that had an improvement at load: %d" % (sorted(owners.items()), nSeen, nAll, nImproved))
	# spacing, as CvMapGenerator::canPlaceBonusAt: the resource's own range and the range of its class, on one area
	bMore = GAME.isOption(GameOptionTypes.GAMEOPTION_MAP_MORE_RESOURCES)
	iWorld = int(MAP.getWorldSize())
	close = []
	for iBonus in placed.keys():
		info = GC.getBonusInfo(iBonus)
		if info.getGroupRange() > 0 and info.getGroupRand() >= 1:
			continue				# cluster copies stand beside their seed by design
		iOwn = info.getUniqueRange()
		if iOwn > 0:
			iOwn += iWorld
			if bMore:
				iOwn = iOwn // 2
		iClass = info.getBonusClassType()
		iClassRange = 0
		classInfo = GC.getBonusClassInfo(iClass)		# None for class 0 (the binding tests "i > 0"); class 0 has range 0
		if classInfo is not None and classInfo.getUniqueRange() > 0:
			iClassRange = classInfo.getUniqueRange() + (iWorld + 1) // 2
			if bMore:
				iClassRange = iClassRange // 2
		lst = placed[iBonus]
		if iOwn > 0:
			for a in xrange(len(lst)):
				for b in xrange(a + 1, len(lst)):
					if dist(lst[a], lst[b]) <= iOwn and plots[lst[a]].getArea() == plots[lst[b]].getArea():
						close.append("%s %d plots apart (own range %d)" % (short(iBonus), dist(lst[a], lst[b]), iOwn))
		if iClassRange > 0:
			for k1 in lst:
				for k2, iOther in bonusAt.items():
					if k2 != k1 and dist(k1, k2) <= iClassRange and GC.getBonusInfo(iOther).getBonusClassType() == iClass \
							and plots[k1].getArea() == plots[k2].getArea():
						close.append("%s beside %s (class range %d)" % (short(iBonus), GC.getBonusInfo(iOther).getType(), iClassRange))
	chk(not close, "P10 spacing: no two deposits of one resource within its unique range on one land mass or sea, none "
		"within the class range of a resource of its class (clustering resources left out)%s"
		% ((close and " - BUT " + "; ".join(close[:5])) or ""))
	if bExact:
		chk(not impChanged and not touched and not otherBonus and nElse == 0, "P11 nothing else on the map has changed: "
			"improvement under a deposit %d, feature / route / owner of a deposit plot %d, other resource changes %d, "
			"other plots %d" % (len(impChanged), len(touched), len(otherBonus), nElse))
		if ST.get("elig") is not None:
			chk(not notElig, "P12 every deposit stands on a plot that CvPlot::canHaveBonus accepted before (terrain, "
				"relief, latitude, map category - so never on another body): %d not" % len(notElig))
	else:
		note("PROSPECT a game turn lies between the map at load and now. Since load: improvement changed under a "
			"deposit %d (must be 0 if nobody pillaged), feature / route / owner changed on a deposit plot %d, deposits on "
			"plots that could not have the resource at load %d (must be 0 unless the plot itself changed), other "
			"resource changes %d %s (the engine's own discoveries), other plots changed %d (the world at work)"
			% (len(impChanged), len(touched), len(notElig), len(otherBonus), otherBonus[:5], nElse))
		chk(not notElig and not impChanged, "P12 no deposit on a plot that could not have the resource at load, no "
			"improvement lost under a deposit (%d, %d - read the PROSPECT line above before calling this a fault: a "
			"game turn lies between)" % (len(notElig), len(impChanged)))
	asked = [i for i in xrange(GC.getMAX_PC_PLAYERS()) if gate(i)]
	holders = []
	for i in xrange(GC.getMAX_PC_PLAYERS()):
		pl = GC.getPlayer(i)
		if pl.isAlive() and (pl.getEventOccured(ST["pev"][0]) is not None or pl.getEventOccured(ST["pev"][1]) is not None):
			holders.append(i)
	note("PROSPECT afterwards: players for whom the trigger's test is still True %s (the engine no longer asks: the "
		"trigger has fired for everybody); players that hold one of the two events: %s" % (asked or "none", holders))


def latch():
	"""note the choice of the Prospectors while the engine still shows it (three game turns)"""
	if ST.get("pev") is None or ST.get("pskip"):
		return
	pl = GC.getPlayer(GC.getGame().getActivePlayer())
	for k in (0, 1):
		if ST["pev"][k] >= 0 and (k + 1) not in ST["ptook"] and pl.getEventOccured(ST["pev"][k]) is not None:
			ST["ptook"].append(k + 1)


def prospectEnd():
	"""did the question come as often as it should"""
	if ST.get("pnew") is None:
		return
	import HzTapestry
	nRuns = len(HzTapestry.prospectLog)
	if ST.get("pskip"):
		chk(nRuns == 0, "P13 nothing to prospect for: the callback never ran")
		return
	iActive = GC.getGame().getActivePlayer()
	pl = GC.getPlayer(iActive)
	latch()
	took = list(ST["ptook"])
	took.sort()
	bAsked = ST.get("pswitch") or ST.get("phuman", 0) > 0
	if not ST["pexpect"]:
		chk(nRuns == 0 and not took, "P13 the question was not expected and did not come (callback runs %d, choices of "
			"the active player %s)" % (nRuns, took))
	elif not bAsked:
		chk(nRuns == 0 and not took, "P13 nobody could be asked (no human player, test switch off): the question did "
			"not come (callback runs %d)" % nRuns)
	elif ST.get("pchoice") == 2:
		gained = [short(b) for b in ST["pnew"] if GC.getMap().getNumBonuses(b) > ST["phave"].get(b, 0)]
		chk(nRuns == 0 and took == [2], "P13 choice 2 forced: the active player took %s, the callback did not run (%d); "
			"new resources that have gained copies since load: %s (not the prospectors' work: the engine's own discovery "
			"on worked land, CvPlot::doBonusDiscovery)" % (took, nRuns, gained or "none"))
	elif pl.isHuman() and nRuns == 0 and not took:
		ST["skipped"].append("P13")
		note("P13 not judged: the active player is human and has not answered - its Prospectors popup waits (nothing "
			"unattended can press a button)")
	else:
		chk(nRuns == 1 and took == [1], "P13 the question came once: the active player took choice %s, the callback ran "
			"%d time(s)" % (took, nRuns))


# ------------------------------------------------------------------------------------------- the hook's callbacks
def onStart():
	try:
		import HzTapestry
	except:
		ST["mode"] = "none"
		log("R7 FAIL TX B0 HzTapestry cannot be imported - is apply_core_patch_tx.py applied?")
		log("TXB RESULT none: FAIL (HzTapestry cannot be imported)")
		log("TXB DONE")
		return
	GAME = GC.getGame()
	if GAME.getElapsedGameTurns() > 0:
		ST["mode"] = "save"
	else:
		ST["mode"] = "new"
	ST["ev"] = (T("EVENT_HZ_OLD_BOOKS_1"), T("EVENT_HZ_OLD_BOOKS_2"))
	ST["trigger"] = T("EVENTTRIGGER_HZ_OLD_BOOKS")
	ST["t0"] = GAME.getGameTurn()
	for szPart, fn in (("the story pacer", storyStart), ("the Old Books", booksStart), ("the Prospectors", prospectStart)):
		try:
			fn()
		except:
			fail("TXB onStart: %s" % szPart)
			bad("exception at the start in the part: %s" % szPart)


def onPlayerBegin(iPlayer, iTurn):
	# start of a player's turn processing, before its events (the hook calls this in loaded games only)
	if iPlayer != 0 or not running() or ST["mode"] != "save":
		return
	try:
		reauto(iTurn)
	except:
		fail("TXB onPlayerBegin")


def onPlayerEnd(iPlayer, iTurn):
	# after a player's turn processing, its events included (the hook calls this in loaded games only)
	if not running():
		return
	try:
		latch()
		grants(iPlayer)
		if ST["mode"] == "save" and iPlayer == 0 and iTurn > ST["t0"] and not ST.get("p0done"):
			ST["p0done"] = 1
			if not ST["seats"]:
				finishSave(iTurn)
			elif GC.getPlayer(0).isHuman():
				finishOpen(iTurn)
			else:
				ST["heldEnd"] = iTurn
				note("the seat was human at load and the AI has now answered for it; the other players follow in their "
					"turns %d, and the checks come when that game turn is over" % iTurn)
	except:
		fail("TXB onPlayerEnd")
		bad("exception in onPlayerEnd")


def onTurn(iTurn):
	# the "BeginGameTurn" event: the engine sends it when every player has finished game turn iTurn, before the turn
	# number goes up (CvGame.cpp 5711). In a save: the AI players' turns of iTurn are over, player 0's next is to come.
	if not running():
		return
	try:
		latch()
		grants(-1)
		storyTurn()
		prospectWatch("seen at the end of game turn %d" % iTurn, False)
		if ST["mode"] == "new":
			newTurn(iTurn)
		elif iTurn == ST["t0"]:
			afterAI(iTurn)
		elif ST.get("until") is not None:
			moreTurn(iTurn)
		elif ST.get("heldEnd") == iTurn:
			finishSave(iTurn)
	except:
		fail("TXB onTurn")
		bad("exception in onTurn")


def result():
	if ST.get("done"):
		return
	ST["done"] = 1
	try:
		import HzTapestry
		prospectEnd()
		if ST.get("stories") is not None:
			chk(ST["s2turns"] > 0, "S2 hzTapestryStoryTurn agreed with the slot rule on %d game turns (%d answers; a FAIL "
				"line above names any turn on which it did not)" % (ST["s2turns"], ST["s2answers"]))
			note("stories fired during the run: %d on their slot turn (S3 FAIL lines name any other)" % ST["s3ok"])
		chk(HzTapestry._errors == [], "E1 no entry point of HzTapestry has failed (HzTapestry._errors = %s)" % HzTapestry._errors)
		HzTapestry.setTestMode(False, 0)
	except:
		fail("TXB result")
		bad("exception in the final checks")
	if ST["bad"]:
		log("TXB RESULT %s: FAIL (%d of %d checks): %s" % (ST["mode"], len(ST["bad"]), len(ST["bad"]) + ST["nok"],
			"; ".join([b[:160] for b in ST["bad"]])))
	else:
		szNot = ""
		if ST["skipped"]:
			szNot = "; not judged: %s" % " ".join(ST["skipped"])
		log("TXB RESULT %s: PASS (%d checks%s)" % (ST["mode"], ST["nok"], szNot))
	log("TXB DONE")
