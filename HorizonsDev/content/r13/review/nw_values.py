# r13-rev: value per 1000 hammers of the LIVE National Wonders by era (wonder_rebalance's model), to judge YA's NWs.
import os, sys, statistics
HZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(HZ, 'tools'))
import wonder_rebalance as WR

tech_era, entries = WR.load_game()
rows = {}
for t, ents in entries.items():
    (rel, k), tech = WR.effective(ents)
    mpi = WR.text(k.get('iMaxPlayerInstances'))
    mgi = WR.text(k.get('iMaxGlobalInstances'))
    cost = WR.text(k.get('iCost'))
    if not cost or int(cost) <= 0 or mpi != '1' or (mgi and mgi != '-1'):
        continue
    era = tech_era.get(tech)
    if not era:
        continue
    e = WR.era_index(era)
    v, parts = WR.value(k, e)
    rows.setdefault(era, []).append((1000.0 * v / int(cost), t, int(cost), v))
for era in WR.ERAS:
    r = sorted(rows.get(era, []))
    if not r:
        continue
    vals = [x[0] for x in r]
    print('%-22s n=%3d median %.1f  p75 %.1f  max %.1f' % (era, len(r), statistics.median(vals),
          vals[int(len(vals) * 0.75)], vals[-1]))
    if era in ('C2C_ERA_RENAISSANCE', 'C2C_ERA_INDUSTRIAL'):
        for x in r[-6:]:
            print('    %.1f %s cost %d value %.2f' % x)
