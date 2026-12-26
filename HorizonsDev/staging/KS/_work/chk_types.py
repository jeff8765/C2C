import sys, live_ks as L
techs = L.load('tech')
def tinfo(t):
    e = techs.get(t)
    if not e: return '%s MISSING' % t
    return '%s(x%s,%s%s)' % (t, e.get('iGridX'), (e.get('Era') or '').replace('C2C_ERA_',''), ' DISABLED' if e.get('bDisable')=='1' else '')
for line in open('live_find.txt'):
    k, t = line.split()[:2]
    if k not in ('building','project'): continue
    e = L.load(k)[t]
    cats = e.list('MapCategoryTypes')
    print('%-48s cost %-7s %s glob=%s ply=%s %s' % (t, e.get('iCost'), tinfo(e.get('PrereqTech') or e.get('TechPrereq')), e.get('iMaxGlobalInstances'), e.get('iMaxPlayerInstances'), ','.join(c.replace('MAPCATEGORY_','') for c in cats)))
