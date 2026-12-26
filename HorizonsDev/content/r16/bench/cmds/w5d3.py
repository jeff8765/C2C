cap = capital()
u = [w for w in GC.getPlayer(0).units() if w.getUnitType() == T('UNIT_HZ_SEEDSHIP_LALANDE_21185')][0]
cap.changeHasBuilding(hallOf(SHIP), True)
cap.changePopulation(-10)
u.kill(False, -1)
say('MODULE PATH: hall %d pop %d' % (cap.hasBuilding(hallOf(SHIP)), cap.getPopulation()))
autoplay(1)
