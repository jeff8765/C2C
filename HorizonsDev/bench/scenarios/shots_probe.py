# Short picture probe (Python 2.4, in the game): three pictures, to try capture methods quickly.  See SHOTS.md.
GC = CyGlobalContext()


def onStart():
	try:
		pl = GC.getPlayer(GC.getGame().getActivePlayer())
		sp = pl.getStartingPlot()
		cap = pl.initCity(sp.getX(), sp.getY())
		cap.setPopulation(6)
		wait(6)
		shot("p1_start", settle=0)
		look(sp.getX(), sp.getY(), 0.5)
		shot("p2_capital_zoom_0.5")
		pedia("building", "BUILDING_HZ_HABITAT_ASSEMBLY_HALL")
		wait(2)
		shot("p3_pedia")
		pedia_close()
	except:
		fail("shots_probe")
	then_finish("probe done")
