execfile(os.path.join(os.path.dirname(cfg['scenario']), 'cmds', 'dlib.py'), globals())
o = ST['oldcap']
old = P(o[0], o[1]).getPlotCity()
new = capital()
pr = HzSunward._peek()['p'][0]
say('turn %d: capital %s (id %d), part cap %s; markers Rome %s | Ostia %s' % (GC.getGame().getGameTurn(), asc(new.getName()), new.getID(), pr['cap'], markers(old), markers(new)))
say(research())
say('Ostia: pop %d, disorder %d, anarchy %d' % (new.getPopulation(), new.isDisorder(), GC.getPlayer(0).isAnarchy()))
