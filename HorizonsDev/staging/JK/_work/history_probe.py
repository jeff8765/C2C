# Scenario for the bench hook (Python 2.4, tabs): PROBE of round 12 Act III, the History screen (batch JK).
# DECISIONS_R12 4 "first probe": one scenario on a COPY of the player's save; read times, the screen at 1366 / 1600 /
# 1920, a timed save. Run by the bench owner only (DECISIONS_R12 9), with the staged HzHistory*.py copied into
# Assets\Python\Contrib by the test stage. Nothing here writes to the player's save: saves go to NEW names in the
# run's own folder (outdir).
#
# One run per width (bench.py's screenwidth / screenheight), e.g.
#   python bench.py run r12jk_1600 turns=1 timeout=900 autorun=0 screenwidth=1600 screenheight=900 "ctl:revpopup=0"
#     "ctl:loadfile=<copy of the newest save>" "ctl:scenario=<HZ>\staging\JK\_work\history_probe.py"
#     [picture session only: "ctl:wake=1" "ctl:front=1" "ctl:frontwhen=SCENARIO loaded"]
# Keys: scn_shots=0 (values only, no pictures - the default outside a declared picture session is 0),
#       scn_save=1 (the timed saves, default 1), scn_long=1 (the 50 KB text page, default 1),
#       scn_frontwait (10), scn_toastwait (12)
#
# What it logs (bench.log, lines "HISTORY ..."; the whole book as text in <outdir>\history_book.txt):
#   P1 the module and the engine: HzHistory imported, the binding getEventOccuredTurn present or not
#   P2 the hot-key path: the BUG shortcut "Alt Ctrl H" registered (by init.xml if the stage has it, else by this probe
#      through HzHistory.HzHistory(eventManager)), called exactly as BugEventManager.onShortcutHandler calls it
#   P3 read times of the first opening: replay, cities, buildings (owned scan, notable, ordinary), pack records,
#      writing, ledger, total (HzHistory.lastTimes) - and a raw re-read of the replay for comparison
#   P4 second opening (the cache) and an opening after the cache is dropped (a "new turn")
#   P5 every page drawn (time per page), the ledger, a 50 KB page (one addMultilineText), ESC path (hideScreen ->
#      onClose), the screen registered under id 120, isActive
#   P6 the record's pickled size; a timed save to a fresh file without and with 3,000 synthetic entries in a probe
#      table (BugData "HzHistoryProbe", deleted again afterwards)
#   P7 errors: HzHistory._errors must be empty
# Pictures (scn_shots=1): every book page, the ledger at its top, the 50 KB page, named hist_<width>_<page>.
from CvPythonExtensions import *
import os
import time
GC = CyGlobalContext()
PX = {"err": [], "w": 0}


def hlog(s):
	log("HISTORY " + s)


def clockMs(t0):
	return int((time.clock() - t0) * 1000)


def call(what, fn, *args):
	try:
		return fn(*args)
	except:
		fail("HISTORY %s" % what)
		PX["err"].append(what)
	return None


def p1():
	import HzHistory
	G = GC.getGame()
	pl = GC.getPlayer(G.getActivePlayer())
	import ScreenResolution
	PX["w"] = ScreenResolution.x
	hlog("P1 module %s; screen %dx%d; turn %d; active player %d human %s; replay %d messages; binding getEventOccuredTurn %s"
		% (HzHistory.__file__, ScreenResolution.x, ScreenResolution.y, G.getGameTurn(), G.getActivePlayer(),
		pl.isHuman(), G.getNumReplayMessages(), hasattr(pl, "getEventOccuredTurn")))


def p2():
	import HzHistory
	import CvEventInterface
	import InputUtil
	em = CvEventInterface.getEventManager()
	stroke = InputUtil.stringToKeystroke("Alt Ctrl H")
	byInit = stroke in em.shortcuts
	if not byInit:
		HzHistory.HzHistory(em)
	ok = stroke in em.shortcuts
	hlog("P2 shortcut Alt Ctrl H registered %s (by init.xml: %s)" % (ok, byInit))
	t0 = time.clock()
	# exactly what BugEventManager.onShortcutHandler does on key down
	em.shortcuts[stroke]([6, stroke, 0, 0, 0, 0])
	PX["first"] = clockMs(t0)
	hlog("P2 hot key -> screen open %s in %d ms (first opening, build + draw)" % (HzHistory.screen().isOpen(), PX["first"]))
	hlog("P3 read times (ms / counts): %s" % sorted(HzHistory.lastTimes.items()))


def p3raw():
	G = GC.getGame()
	n = G.getNumReplayMessages()
	t0 = time.clock()
	k = 0
	for i in xrange(n):
		if G.getReplayMessageType(i) in (0, 1):
			G.getReplayMessageTurn(i)
			G.getReplayMessagePlayer(i)
			G.getReplayMessageText(i)
			k += 1
	ms = clockMs(t0)
	hlog("P3 raw replay re-read: %d messages, %d of type 0/1, %d ms (%.1f microseconds per message)"
		% (n, k, ms, ms * 1000.0 / max(1, n)))


def p4():
	import HzHistory
	t0 = time.clock()
	HzHistory.build()
	a = clockMs(t0)
	HzHistory._cache.clear()
	t0 = time.clock()
	HzHistory.build()
	b = clockMs(t0)
	hlog("P4 second opening from the cache %d ms; rebuild after the cache is dropped (replay tail only) %d ms" % (a, b))


def page(k):
	import HzHistory
	s = HzHistory.screen()
	t0 = time.clock()
	s.showPage(k)
	hlog("P5 page %d '%s' drawn in %d ms, body %d characters" % (k, s.book["pages"][k][0], clockMs(t0),
		len(s.book["pages"][k][2])))


def ledger():
	import HzHistory
	s = HzHistory.screen()
	t0 = time.clock()
	s.showLedger()
	hlog("P5 ledger drawn in %d ms, %d rows" % (clockMs(t0), len(s.ledger)))


def longPage():
	import HzHistory
	s = HzHistory.screen()
	body = s.book["pages"][-1][2]
	big = body
	while len(big) < 50000:
		big += "\n\n" + body
	s.book["pages"].append(("Long text probe", "", big[:50000], None, ""))
	t0 = time.clock()
	s.showPage(len(s.book["pages"]) - 1)
	hlog("P5 50 KB page drawn in %d ms" % clockMs(t0))


def longDrop():
	import HzHistory
	s = HzHistory.screen()
	if s.book["pages"][-1][0] == "Long text probe":
		s.book["pages"].pop()
	s.showPage(0)


def closeCheck():
	import HzHistory
	import CvScreensInterface
	s = HzHistory.screen()
	reg = CvScreensInterface.screenMap.get(HzHistory.SCREEN_ID) is s
	HzHistory.hide()
	hlog("P5 registered under id %d: %s; after hideScreen: active %s, onClose arrived (page widgets dropped) %s"
		% (HzHistory.SCREEN_ID, reg, s.isOpen(), s.dyn == []))


def reopen():
	import HzHistory
	t0 = time.clock()
	HzHistory.onHotKey([])
	hlog("P5 reopened by the hot-key function in %d ms, open %s" % (clockMs(t0), HzHistory.screen().isOpen()))


def p6():
	import cPickle
	import BugData
	import HzHistory
	tbl = BugData.findTable(HzHistory.TABLE_KEY)
	n = 0
	if tbl is not None:
		n = len(cPickle.dumps(tbl.data))
	hlog("P6 record table %s: %d bytes pickled; game script data now %d bytes" % (HzHistory.TABLE_KEY, n,
		len(GC.getGame().getScriptData() or "")))
	if cfg.get("scn_save", "1") != "1":
		return
	pa = os.path.join(outdir, "probe_a_without.CivBeyondSwordSave")
	pb = os.path.join(outdir, "probe_b_with3000.CivBeyondSwordSave")
	t0 = time.clock()
	GC.getGame().saveGame(pa)
	ta = clockMs(t0)
	t = BugData.getTable("HzHistoryProbe")
	ev = []
	for i in xrange(3000):
		ev.append((i // 3, i % 13, 1000 + i % 400, i % 52, i % 7))
	t["p"] = {0: {"civ": "CIVILIZATION_PROBE", "from": 0, "era": 0, "ev": ev, "types": ["X%d" % k for k in xrange(300)],
		"evseen": {}}}
	t0 = time.clock()
	GC.getGame().saveGame(pb)
	tb = clockMs(t0)
	BugData.deleteTable("HzHistoryProbe")
	sa = -1
	sb = -1
	if os.path.isfile(pa):
		sa = os.path.getsize(pa)
	if os.path.isfile(pb):
		sb = os.path.getsize(pb)
	hlog("P6 timed saves: without %d ms %d bytes; with 3,000 synthetic entries %d ms %d bytes (difference %d ms, %d bytes)"
		% (ta, sa, tb, sb, tb - ta, sb - sa))


def p7():
	import HzHistory
	hlog("P7 HzHistory errors this session: %s" % (HzHistory._errors or "none"))
	try:
		f = open(os.path.join(outdir, "history_book.txt"), "w")
		f.write(HzHistory._ascii(HzHistory.bookText()))
		f.close()
		hlog("P7 the book as text: %s" % os.path.join(outdir, "history_book.txt"))
	except:
		fail("HISTORY book text")
	hlog("RESULT %s" % ((not PX["err"] and not HzHistory._errors) and "PASS" or ("FAIL %s" % PX["err"])))


def onStart():
	try:
		bShots = cfg.get("scn_shots", "0") == "1"
		do(call, "P1", p1)
		if bShots:
			wait(float(cfg.get("scn_frontwait", "10")))
			wait(float(cfg.get("scn_toastwait", "12")))
		do(call, "P2", p2)
		wait(2)
		do(call, "P3 raw", p3raw)
		do(call, "P4", p4)
		import HzHistory
		# the number of pages is known only after the first build: queue enough steps, each skips a missing page
		for k in xrange(16):
			do(pageIf, k, bShots)
			if bShots:
				wait(1)
				do(shotIf, k)
		do(call, "ledger", ledger)
		if bShots:
			wait(2.5)
			shot("hist_%s_ledger" % cfg.get("screenwidth", "w"), differ=False)
		if cfg.get("scn_long", "1") == "1":
			do(call, "long page", longPage)
			if bShots:
				wait(3)
				shot("hist_%s_long50k" % cfg.get("screenwidth", "w"), differ=False)
			do(call, "long page drop", longDrop)
		do(call, "close", closeCheck)
		wait(1)
		do(call, "reopen", reopen)
		wait(1)
		do(call, "close again", HzHistory.hide)
		do(call, "P6", p6)
		do(call, "P7", p7)
	except:
		fail("history_probe")
	then_finish("history probe done")


def pageIf(k, bShots):
	import HzHistory
	s = HzHistory.screen()
	if getattr(s, "book", None) is None or k >= len(s.book["pages"]):
		return
	call("page %d" % k, page, k)


def shotIf(k):
	"""a picture of page k, if the book has it - put at the HEAD of the picture queue (shot() from inside a queue step
	would append it at the end; shotlib's queue items are (kind, args), as holdFile in grandeur_pictures.py uses)"""
	import HzHistory
	s = HzHistory.screen()
	if getattr(s, "book", None) is None or k >= len(s.book["pages"]):
		return
	_SQ.insert(0, ("shot", ("hist_%s_page%02d" % (cfg.get("screenwidth", "w"), k), False)))
	_SQ.insert(0, ("wait", (1.5,)))
