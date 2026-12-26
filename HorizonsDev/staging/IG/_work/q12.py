# -*- coding: ascii -*-
import sys, re, collections
S = r'C:\Users\jeffr\AppData\Local\Temp\claude\7acef40f1dccca9d\99ec33f0-f481-442c-8b4b-f065fe5a7d13\scratchpad'
sys.path.insert(0, S + r'\staging\RS\_work')
import lib
from lib import B, T, NAMES, vals, tech, leaves, cats, is_live


def cls(b):
    if b.get('iMaxGlobalInstances') == '1':
        return 'WW'
    if b.get('iMaxPlayerInstances') == '1':
        return 'NW'
    return 'REG'


stat = collections.defaultdict(list)
for t, b in B.items():
    if not is_live(b):
        continue
    pt = tech(b)
    if pt not in T or T[pt]['x'] < 100:
        continue
    m = re.match(r'BUILDING_(FB\d+)_', t)
    grp = m.group(1) if m else ('P2K' if 'Pepper2000' in b['_file'] else 'core')
    space = cats(b) != ['MAPCATEGORY_EARTH']
    a = b.get('iAsset')
    stat[(grp, 'space' if space else 'earth', cls(b))].append(int(a) if a else None)
for k in sorted(stat):
    v = stat[k]
    have = sorted(x for x in v if x is not None)
    print('%-28s n=%4d  with iAsset=%4d  %s' % (k, len(v), len(have), ('min %d med %d max %d' % (have[0], have[len(have) // 2], have[-1])) if have else ''))
# how do FB8-12 pick iAsset? print cost vs asset for some
for t, b in sorted(B.items()):
    if re.match(r'BUILDING_FB(8|9|11|12)_', t) and cats(b) != ['MAPCATEGORY_EARTH']:
        x = T[tech(b)]['x']
        if x in (108, 113, 117, 119, 124, 128, 131):
            print('   %-44s x%d cost %s asset %s' % (t, x, b.get('iCost'), b.get('iAsset')))
