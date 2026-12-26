from lib import *
import re, sys
pat = re.compile(sys.argv[1])
rows = []
for t, b in B.items():
    nm = NAMES.get(t) or ''
    if pat.search(t) or pat.search(nm.upper()):
        rows.append((x_of(b) or 0, t, nm, 'LIVE' if is_live(b) else 'dead', ','.join(c.replace('MAPCATEGORY_', '') for c in cats(b)), tech(b), b.get('iCost'), ';'.join('%s' % a for a, n in free_bonuses(b)), ';'.join(k + ':' + v.replace('BONUS_', '') for k, v in req_bonuses(b))))
rows.sort()
for r in rows:
    print('x%-3s %-50s %-38s %-4s %-28s %-34s c=%-6s free=[%s] need=[%s]' % r)
print(len(rows))
