execfile(os.path.join(os.path.dirname(cfg['scenario']), 'cmds', 'w5lib.py'), globals())
TURN[:] = [fn for fn in TURN if getattr(fn, '__name__', '') not in ('w5turn',)] + [w5turn]
W5['replay'] = 0
SNAP.update(snapLooks())
cap = capital()
say('turn %d; hall %d; %s' % (GC.getGame().getGameTurn(), cap.hasBuilding(hallOf(SHIP)), ship15()))
say('units in capital: %s' % [tn(u.getUnitType(), 'Unit') for u in GC.getPlayer(0).units() if u.getX() == cap.getX() and u.getY() == cap.getY()])
say(industry())
say(research())
say(recS())
