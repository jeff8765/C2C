iMS = GC.getInfoTypeForString("IMPROVEMENT_HZ_MIRROR_SWARM")
q = GC.getMap().plotByIndex(5888)
say("MS type %d; plot 5888 (%d,%d) terrain %s feature %d improvement %d; canHave %s" % (iMS, q.getX(), q.getY(), GC.getTerrainInfo(q.getTerrainType()).getType(), q.getFeatureType(), q.getImprovementType(), q.canHaveImprovement(iMS, -1, True)))
