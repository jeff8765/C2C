from lib import *
import sys
def info(t):
    b = B.get(t)
    if b is None:
        return '%s: MISSING' % t
    ot = b.get('ObsoleteTech')
    rep = vals(b, 'ReplacementBuildings')
    liverep = [r for r in rep if r in B and is_live(B[r])]
    return '%-44s x%-4s %-5s cats=%-18s obs=%s%s  liveRepl=%s  needs: in=%s or=%s bonus=%s power=%s' % (
        t, x_of(b), 'LIVE' if is_live(b) else 'dead', ','.join(c.replace('MAPCATEGORY_', '') for c in cats(b))[:18],
        ot, ('' if not ot else (' (x%d %s)' % (T[ot]['x'], 'DISABLED' if T[ot]['disabled'] else 'enabled'))),
        [r.replace('BUILDING_', '') for r in liverep], [v.replace('BUILDING_', '') for v in vals(b, 'PrereqInCityBuildings')],
        [v.replace('BUILDING_', '') for v in vals(b, 'PrereqOrBuildings')], [v for k, v in req_bonuses(b)], b.get('bPrereqPower'))
for t in sys.argv[1:]:
    print(info(t))
