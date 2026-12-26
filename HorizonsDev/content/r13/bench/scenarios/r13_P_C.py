# Stage P run C (Python 2.4, tabs; r13-bench 2026-12-06): the thaw before / during / after on the C2+ world (seed 7002):
#   ctl:scn_mode=mid     a copy of bench\saves\C2p_mid (turn 146, T2 mid-pulse): the region with the most changes left
#                        near a city (REGION line), the overlay there (blue / yellow / green / white, cyan held), the
#                        city with the most held plots, the World tab during the pulse ("Changing now: N of M")
#   ctl:scn_mode=before  a copy of C0_w2 (turn 3) / after: a copy of C2p_end (turn 489): the same region (ctl:scn_xy=x;y)
#                        and the seafood / coast plots within 6 plots of it (FISH line)
execfile(r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev\content\r13\bench\scenarios\r13_P_lib.py", globals())

PLAY = 0.28
FAR = 0.6


def onTurn(iTurn):
	noEvents()


def region(items):
	cs = allCities()
	best = None
	for c in cs:
		n = 0
		for it in items:
			x, y = DT()._xy(it[2])
			if dist(c.getX(), c.getY(), x, y) <= 6:
				n += 1
		if best is None or n > best[0]:
			best = (n, c.getX(), c.getY(), c.getName(), c.getOwner())
	return best


def heldCity(held):
	cs = allCities()
	cnt = {}
	for it in held:
		x, y = DT()._xy(it[2])
		for c in cs:
			if dist(c.getX(), c.getY(), x, y) <= 3:
				k = (c.getX(), c.getY(), c.getName(), c.getOwner())
				cnt[k] = cnt.get(k, 0) + 1
	best = None
	for k, v in cnt.items():
		if best is None or v > best[1]:
			best = (k, v)
	return best


def fish(x, y):
	out = []
	for p in around(x, y, 6):
		b = p.getBonusType(-1)
		if p.isWater() and b >= 0:
			out.append("%s@(%d,%d)%s" % (GC.getBonusInfo(b).getType()[6:], p.getX(), p.getY(), tname(p.getTerrainType())[8:]))
	sh = 0
	coast = 0
	for p in around(x, y, 6):
		if p.getTerrainType() == T("TERRAIN_HZ_SHELF"):
			sh += 1
		if p.getTerrainType() == T("TERRAIN_COAST"):
			coast += 1
	plog("FISH around (%d,%d) r6: Shelf Plain %d, coast %d, water bonuses %s" % (x, y, sh, coast, out))


def shelfNear(x, y):
	SH = T("TERRAIN_HZ_SHELF")
	best = None
	for r in (3, 6, 10, 16):
		for p in around(x, y, r):
			if p.getTerrainType() == SH and not p.isWater() and not p.isCity() and p.getNumUnits() == 0:
				d = dist(x, y, p.getX(), p.getY())
				if best is None or d < best[2]:
					best = (p.getX(), p.getY(), d)
		if best:
			return best
	return None


def onStart():
	try:
		noEvents()
		mode = cfg.get("scn_mode", "mid")
		recLine("load " + mode)
		revealAll()
		deselect()
		G = GC.getGame()
		if mode == "mid":
			items, held, cnt = overlayCounts()
			rg = region(items)
			hc = heldCity(held)
			plog("OVERLAY list: %d change plots by kind %s; held (cyan) %d; best held city %s" % (len(items), cnt, len(held), hc))
			plog("REGION %d;%d %s (changes within 6: %d)" % (rg[1], rg[2], rg[3], rg[0]))
			x, y = rg[1], rg[2]
		else:
			x, y = [int(v) for v in cfg["scn_xy"].split(";")]
			hc = None
		look(x, y, PLAY)
		wait(3)
		look(x + 1, y, PLAY)
		wait(float(cfg.get("scn_toastwait", "12")))
		do(deselect)
		do(fish, x, y)
		interface("hideall")
		look(x, y, PLAY)
		shot("p5_%s_region_play" % mode, differ=False)
		look(x, y, FAR)
		shot("p5_%s_region_far" % mode)
		interface("show")
		if mode == "mid":
			look(x, y, PLAY)
			do(overlayOn)
			shot("p4_overlay_pulse_region_play")
			look(x, y, FAR)
			shot("p4_overlay_pulse_region_far")
			if hc:
				(hx, hy, hname, hown), hn = hc
				look(hx, hy, 0.2)
				shot("p4_overlay_held_city_close")
				look(hx, hy, PLAY)
				shot("p4_overlay_held_city_play")
			do(overlayOff)
			sh = shelfNear(x, y)
			plog("SHELF for the hover %s" % (sh,))
			if sh:
				look(sh[0], sh[1], PLAY)
				wait(3)
				do(hoverSeek, sh[0], sh[1], 773, 507, 4, "p2_shelf_hover_mid")
				wait(6)
			do(worldOpen)
			wait(3)
			shot("p4_world_tab_pulse", differ=False)
			do(worldClose)
			wait(2)
	except:
		fail("R13P C onStart")
	then_finish("R13P part C done")
