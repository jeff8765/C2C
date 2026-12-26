# W2 dump (run with and without the stage): the two retuned entries and the three live work units, every getter
it = T("TECH_KARDASHEV_ASCENSION")
ib = T("BUILDING_DYSON_SWARM_COORDINATOR")
say("tech %d building %d" % (it, ib))
wfile("dump_tech.tsv", dumpInfo(GC.getTechInfo(it)))
wfile("dump_coord.tsv", dumpInfo(GC.getBuildingInfo(ib)))
say("tech cost %d (research cost for team 0: %d); coordinator cost %d" % (GC.getTechInfo(it).getResearchCost(),
    GC.getTeam(0).getResearchCost(it), GC.getBuildingInfo(ib).getProductionCost()))
for ut in ("UNIT_HZ_SWARM_RIGGER", "UNIT_HZ_ORBITAL_ASSEMBLY_SWARM", "UNIT_HZ_BELT_PROSPECTOR", "UNIT_HZ_SW_COLLECTOR_COHORT"):
    iu = T(ut)
    if iu < 0:
        say("%s absent" % ut)
        continue
    ui = GC.getUnitInfo(iu)
    rows = dumpInfo(ui)
    builds = [GC.getBuildInfo(ui.getBuild(k)).getType() for k in range(ui.getNumBuilds())]
    builds.sort()
    rows.append("BUILDS\t%s" % " ".join(builds))
    wfile("dump_%s.tsv" % ut, rows)
    say("%s builds %d: %s" % (ut, len(builds), " ".join(builds)))
say("\n".join(logState()))
