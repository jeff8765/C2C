from lib import *
import sys, re
pat = re.compile(sys.argv[1])
xmin = int(sys.argv[2]) if len(sys.argv) > 2 else 60
rows = []
for t, b in B.items():
    if not is_live(b): continue
    if cats(b) != ['MAPCATEGORY_EARTH']: continue
    if b.get('iMaxGlobalInstances') or b.get('iMaxPlayerInstances'): continue
    x = x_of(b) or 0
    if x < xmin: continue
    nm = NAMES.get(t) or ''
    if not (pat.search(t) or pat.search(nm.upper())): continue
    ot = b.get('ObsoleteTech')
    obs = ''
    if ot:
        obs = 'obs@x%d%s' % (T[ot]['x'], '(dis)' if T[ot]['disabled'] else '')
    rep = [r for r in vals(b, 'ReplacementBuildings') if r in B and is_live(B[r])]
    rows.append((x, t.replace('BUILDING_', ''), nm, obs, 'repl:' + ','.join(r.replace('BUILDING_', '') for r in rep) if rep else '', 'in:' + ','.join(v.replace('BUILDING_', '') for v in vals(b, 'PrereqInCityBuildings')), 'bon:' + ','.join(v.replace('BONUS_', '') for k, v in req_bonuses(b))))
rows.sort()
for r in rows:
    print('x%-3d %-40s %-36s %-12s %-40s %s %s' % r)
print(len(rows))
