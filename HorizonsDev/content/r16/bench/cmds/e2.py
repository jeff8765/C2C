GC.getGame().setOption(GameOptionTypes.GAMEOPTION_NO_EVENTS, False)
say("NO_EVENTS now %d (switched off in memory so the fields can be laid for the tab pictures)" % GC.getGame().isOption(GameOptionTypes.GAMEOPTION_NO_EVENTS))
autoplay(9)
