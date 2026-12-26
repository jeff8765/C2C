from lib import *
import collections
def blocks(b, tag):
    v = b.get(tag)
    if v is None or isinstance(v, str): return []
    return [c for n, c in v]
stats = collections.defaultdict(list)
ex = collections.defaultdict(list)
for t, b in B.items():
    if not is_live(b): continue
    x = x_of(b)
    if x is None or x < 95: continue
    if b.get('iMaxGlobalInstances') or b.get('iMaxPlayerInstances'): cls = 'W'
    else: cls = 'R'
    space = cats(b) != ['MAPCATEGORY_EARTH']
    key = ('space' if space else 'earth', cls)
    for tag in ('BonusYieldChanges', 'BonusYieldModifiers', 'BonusHealthChanges', 'BonusHappinessChanges', 'BonusCommercePercentChanges', 'BonusProductionModifiers'):
        for blk in blocks(b, tag):
            lv = leaves(blk)
            bon = [v for n, v in lv if n == 'BonusType']
            nums = [v for n, v in lv if n != 'BonusType']
            stats[(tag,) + key].append(tuple(nums))
            if len(ex[(tag,) + key]) < 6:
                ex[(tag,) + key].append('%s %s %s' % (t, bon, nums))
for k in sorted(stats):
    c = collections.Counter(stats[k])
    print(k, len(stats[k]))
    print('    ', c.most_common(14))
    for e in ex[k][:4]:
        print('      e.g.', e)
