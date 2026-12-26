ST['xres'] = 1920
say('setOption %s; isOption NO_EVENTS %d' % ([m for m in dir(GC.getGame()) if m.find('Option') >= 0], GC.getGame().isOption(GameOptionTypes.GAMEOPTION_NO_EVENTS)))
autoplay(9)
