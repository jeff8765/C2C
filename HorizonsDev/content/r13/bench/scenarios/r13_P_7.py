# Stage P run 7 (Python 2.4, tabs; r13-bench 2026-12-06): the player's game - a FRESH copy of
# content\r13\research\save_copy_r13\newest (go13 -Kind PIC without -Save path = that copy), P0 human, autoplay off.
#   1. the first picture (the recalculation question expected); then HOLD until the flag file p7_go1 exists (I answer
#      that popup from outside with ONE guarded click into the bench's own window, or just set the flag)
#   2. the guide's two pages + the Shelf Plain page in the Civilopedia
#   3. World tab ("Now: <epoch>")
#   4. a volcanic winter brought on through DT's own state begin (_begin of a queue entry for the winter, = what the
#      column grant would queue), its message, World tab again, the overlay
#   5. a YA story popup (DT's pacer answered True for that call; the engine's own conditions stand); HOLD p7_go2
#   6. the climate question popup (canAsk answered True for that call, record answer cleared in the copy)
execfile(r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev\content\r13\bench\scenarios\r13_P_A.py", globals())
import os as _os7
FLAGDIR = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev\content\r13\bench\runs"
WIN = {}


def winter():
	r = DT()._ensure()
	seen = r.get("seen", [])
	pick = cfg.get("scn_winter", "")
	if not pick:
		for w in ("W_TAMBORA", "W_SAMALAS", "W_THERA"):
			if w not in seen:
				pick = w
				break
	if not pick:
		pick = "W_TAMBORA"
	t = GC.getGame().getGameTurn()
	e = [pick, t, t]
	r["q"].append(e)
	DT()._begin(r, e)
	DT()._store(r)
	try:
		DT()._markersAll(r)
	except:
		pass
	WIN["w"] = pick
	recLine("after the winter %s began" % pick)


def yaStory():
	import HzDeepTime
	pl = GC.getPlayer(0)
	orig = HzDeepTime.storyCanDo
	HzDeepTime.storyCanDo = lambda argsList: True
	tried = 0
	try:
		order = []
		w = WIN.get("w", "")
		for i in xrange(GC.getNumEventTriggerInfos()):
			ty = GC.getEventTriggerInfo(i).getType()
			if ty.startswith("EVENTTRIGGER_HZ_YA_"):
				if w and ty.startswith("EVENTTRIGGER_HZ_YA_" + w):
					order.insert(0, i)
				else:
					order.append(i)
		for i in order:
			tried += 1
			d = None
			try:
				d = pl.initTriggeredData(i, True, -1, -1, -1, -1, -1, -1, -1, -1, -1)
			except:
				fail("R13P YA initTriggeredData")
			if d is not None:
				plog("YA story fired: %s (after %d tries)" % (GC.getEventTriggerInfo(i).getType(), tried))
				return
		plog("YA story: the engine refused all %d YA triggers" % tried)
	finally:
		HzDeepTime.storyCanDo = orig


def question7():
	import HzDeepTime
	orig = HzDeepTime.canAsk
	HzDeepTime.canAsk = lambda argsList: True
	try:
		r = DT()._ensure()
		was = r.get("ans", -1)
		r["ans"] = -1
		DT()._store(r)
		d = None
		try:
			d = GC.getPlayer(0).initTriggeredData(T("EVENTTRIGGER_HZ_DT_QUESTION"), True, -1, -1, -1, -1, -1, -1, -1, -1, -1)
		except:
			fail("R13P question7")
		plog("QUESTION (player's game) answer was %s; triggered data %s" % (was, d is not None))
	finally:
		HzDeepTime.canAsk = orig


def onStart():
	try:
		noEvents()
		recLine("load P7")
		c = capital0()
		cx, cy = c.getX(), c.getY()
		plog("CAPITAL P0 %s (%d,%d) pop %d" % (c.getName(), cx, cy, c.getPopulation()))
		deselect()
		look(cx, cy, PLAY)
		wait(3)
		look(cx + 1, cy, PLAY)
		wait(float(cfg.get("scn_toastwait", "12")))
		do(popupUp, "at load")
		shot("p7_load_first_view", differ=False)
		do(holdFile, _os7.path.join(FLAGDIR, "p7_go1"), "go1", 900)
		wait(3)
		shot("p7_after_go1", differ=False)
		for kind, ty, nm in (("concept", "CONCEPT_HZ_DEEPTIME_ICE_AGE", "p7_pg_guide_ice_age"),
				("concept", "CONCEPT_HZ_DEEPTIME_SEASONS", "p7_pg_guide_seasons"),
				("terrain", "TERRAIN_HZ_SHELF", "p7_pg_shelf_plain")):
			pedia(kind, ty)
			wait(3)
			shot(nm, differ=False)
		pedia_close()
		wait(2)
		do(worldOpen)
		wait(3)
		shot("p7_world_tab_now", differ=False)
		do(worldClose)
		wait(2)
		do(winter)
		wait(3)
		look(cx, cy, PLAY)
		shot("p7_winter_message", differ=False)
		do(worldOpen)
		wait(3)
		shot("p7_world_tab_winter", differ=False)
		do(worldClose)
		wait(2)
		look(cx, cy, FAR)
		do(overlayOn)
		shot("p7_winter_overlay_far")
		do(overlayOff)
		look(cx, cy, PLAY)
		wait(2)
		do(yaStory)
		wait(5)
		do(popupUp, "YA story")
		shot("p7_ya_story_popup", differ=False)
		do(holdFile, _os7.path.join(FLAGDIR, "p7_go2"), "go2", 900)
		wait(3)
		do(question7)
		wait(5)
		do(popupUp, "question")
		shot("p7_question_popup", differ=False)
	except:
		fail("R13P 7 onStart")
	then_finish("R13P part 7 done")
