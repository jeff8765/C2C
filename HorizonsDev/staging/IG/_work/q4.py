import sys, collections, re
sys.path.insert(0, r'C:\Users\jeffr\AppData\Local\Temp\claude\7acef40f1dccca9d\99ec33f0-f481-442c-8b4b-f065fe5a7d13\scratchpad\staging\RS\_work')
import lib
from lib import B, T, NAMES, vals, tech, leaves
def cls(b):
    if b.get('iMaxGlobalInstances') == '1': return 'WW'
    if b.get('iMaxPlayerInstances') == '1': return 'NW'
    return 'REG'
fb = [(t, b) for t, b in B.items() if re.match(r'BUILDING_FB(4|5|6|7|8|9|10|11|12)_', t)]
print(len(fb), 'FB4-12 buildings')
# only space ones (no EARTH-only)
stats = collections.defaultdict(lambda: collections.defaultdict(list))
def walk(v, path, c):
    for n, ch in v:
        p = path + '/' + n if path else n
        if isinstance(ch, str):
            stats[p][c].append(ch)
        else:
            stats[p][c].append(None)
            walk(ch, p, c)
n = collections.Counter()
for t, b in fb:
    cats = lib.cats(b)
    if cats == ['MAPCATEGORY_EARTH']:
        continue
    c = cls(b)
    n[c] += 1
    walk([(k, v) for k, v in b.items() if not k.startswith('_')], '', c)
print(n)
skip = ('Type', 'Description', 'Civilopedia', 'Strategy', 'ArtDefineTag', 'MovieDefineTag')
for p in sorted(stats):
    if p in skip: continue
    line = []
    for c in ('REG', 'NW', 'WW'):
        vs = stats[p].get(c, [])
        if not vs: continue
        leaf = [v for v in vs if v is not None]
        if leaf:
            cnt = collections.Counter(leaf)
            if len(cnt) > 14:
                try:
                    nums = sorted(int(x) for x in leaf)
                    s = 'n=%d min=%d med=%d max=%d' % (len(nums), nums[0], nums[len(nums)//2], nums[-1])
                except ValueError:
                    s = 'n=%d distinct=%d e.g. %s' % (len(leaf), len(cnt), ', '.join(k for k, _ in cnt.most_common(6)))
            else:
                s = ' '.join('%s:%d' % kv for kv in sorted(cnt.items(), key=lambda kv: -kv[1]))
        else:
            s = 'n=%d' % len(vs)
        line.append('%s[%s]' % (c, s))
    print('%-60s %s' % (p, '  '.join(line)))
