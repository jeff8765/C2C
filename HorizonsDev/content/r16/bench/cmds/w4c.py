say(gate('AFTER turn'))
say('built events this turn: %s' % [e for e in EV[ST['ev0']:] if e[0] == 'built'])
for xy in ST['cities'][1:]:
    c = P(xy[0], xy[1]).getPlotCity()
    say('%s queue %d: %s progress %d' % (asc(c.getName()), c.getOrderQueueLength(), asc(c.getProductionName()), c.getProductionProgress()))
say('cohorts of mine: %s' % [(w.getX(), w.getY()) for w in GC.getPlayer(0).units() if w.getUnitType() == T('UNIT_HZ_SW_COLLECTOR_COHORT')])
