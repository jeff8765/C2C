M = GC.getMap()
opts = []
for i in range(M.getNumCustomMapOptions()):
    opts.append(int(M.getCustomMapOption(i)))
say('NEWGAME grid %d x %d, world %s, options %d %s, TERRAIN_SUN %d, potential-city-work strip %d of %d' % (M.getGridWidth(), M.getGridHeight(), GC.getWorldInfo(M.getWorldSize()).getType(), M.getNumCustomMapOptions(), str(opts), len([1 for i in range(M.numPlots()) if M.plotByIndex(i).getTerrainType() == GC.getInfoTypeForString('TERRAIN_SUN')]), len([1 for i in range(M.numPlots()) if M.plotByIndex(i).getX() >= 164 and M.plotByIndex(i).isPotentialCityWork()]), len([1 for i in range(M.numPlots()) if M.plotByIndex(i).getX() >= 164])))

