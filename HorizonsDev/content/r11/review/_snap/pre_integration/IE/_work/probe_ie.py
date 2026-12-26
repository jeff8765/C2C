# probe: new-grid columns of the live civics of IE's categories and of IE's candidate technologies (read-only)
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ie_live as L

T = L.techs()
OPTS = ['WELFARE', 'CURRENCY', 'WORKFORCE', 'IMMIGRATION', 'AGRICULTURE', 'GARBAGE', 'HZ_FOREIGN', 'HZ_JUSTICE', 'HZ_PURPOSE',
        'LANGUAGE']
by = {}
for src, e in L.live_civics():
    o = e.findtext('CivicOptionType').replace('CIVICOPTION_', '')
    t = e.findtext('TechPrereq') or 'NONE'
    rec = T.get(t, {})
    by.setdefault(o, []).append((rec.get('col') if t != 'NONE' else -1, (rec.get('era') or '-').replace('C2C_ERA_', ''),
                                 e.findtext('Type'), t, e.findtext('iAnarchyLength') or '0', e.findtext('Upkeep') or '-'))
for o in OPTS:
    print('==', o)
    print('   ' + '  '.join('%s:%s(%s,an%s)' % (c, ty.replace('CIVIC_', ''), era[:4], an) for c, era, ty, t, an, up in
                            sorted(by[o], key=lambda x: (x[0] if x[0] is not None else 999))))
for t in sys.argv[1:]:
    print(t, T.get(t))
