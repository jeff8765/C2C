p0 = GC.getPlayer(0)
say('trigger API %s; human %d humanDisabled %s' % ([m for m in dir(p0) if m.lower().find('trigger') >= 0], p0.isHuman(), getattr(p0, 'isHumanDisabled', lambda: '-')()))
td = p0.initTriggeredData(iTrig, True, -1, -1, -1, -1, -1, -1, -1, -1, -1)
say('initTriggeredData(force) -> %s %s' % (td, td and (td.iId, td.iCityId, td.eTrigger) or None))
