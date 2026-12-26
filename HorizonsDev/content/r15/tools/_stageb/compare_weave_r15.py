"""Generation r15 against generation r14 (r14-tools, round 15 Stage B preparation, 2026-12-06; read only).
    python -B compare_weave_r15.py [weave folder]      (default: content\\r15\\weave_out\\wv\\weave)
1. the nine round-15 rows of the new plan = plan\\techs_r15.tsv (x_new = col_live, y, cost, cost_col, or, and, required_by)
2. every older plan row (rounds 7-14) = content\\r14\\TECH_PLAN_R14.tsv but the listed fields
3. every older <TechInfo> block of the new TX module = content\\r14\\weave\\out byte for byte, but the listed ones
4. every core-patch entry (core_patch_techs.json) = round 14's, but the listed ones
-> the list of older technologies that gain a prerequisite; exit 1 on any difference that is not a gained AND.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
R15 = os.path.normpath(os.path.join(HERE, '..', '..'))
R14 = os.path.join(os.path.dirname(R15), 'r14')
W = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(R15, 'weave_out', 'wv', 'weave')
sys.path.insert(0, W)
import weave_conf as conf  # noqa: E402


def tsv(p):
    lines = open(p, encoding='utf-8').read().splitlines()
    h = lines[0].split('\t')
    return [dict(zip(h, ln.split('\t'))) for ln in lines[1:] if ln.strip()]


bad, gained = [], {}
new = dict((r['type'], r) for r in tsv(conf.PLAN))
old = dict((r['type'], r) for r in tsv(os.path.join(R14, 'TECH_PLAN_R14.tsv')))
plan15 = [r for r in tsv(os.path.join(R15, 'plan', 'techs_r15.tsv')) if r.get('type', '').startswith('TECH_')]
# 1
for p in plan15:
    n = new.get(p['type'])
    if n is None:
        bad.append('plan row %s missing from the new plan' % p['type'])
        continue
    for k, v in (('x_new', p['col_live']), ('y', p['y']), ('cost', p['cost']), ('cost_col', p['cost_col']),
                 ('or', p['or']), ('and', p['and']), ('required_by', p['required_by']), ('round', '15'),
                 ('thread', 'LT'), ('era', p['era'])):
        if n.get(k, '') != v:
            bad.append('%s %s: weave %r, plan %r' % (p['type'], k, n.get(k, ''), v))
print('1. round-15 rows: %d of %d in the new plan; fields x_new y cost cost_col or and required_by era: %s'
      % (sum(1 for p in plan15 if p['type'] in new), len(plan15), 'as plan\\techs_r15.tsv' if not bad else 'DIFFER'))
# 2
d2 = []
for t, o in old.items():
    n = new.get(t)
    if n is None:
        bad.append('older row %s missing' % t)
        continue
    for k in o:
        if o[k] != n.get(k):
            if k == 'and' and n[k].split()[:len(o[k].split())] == o[k].split():
                gained.setdefault(t, set()).update(n[k].split()[len(o[k].split()):])
                d2.append((t, k))
            elif k == 'required_by':
                d2.append((t, k))           # bookkeeping: the dependent list names a round-15 tech
                gone = set(o[k].split()) - set(n[k].split())
                if gone:
                    bad.append('%s required_by lost %s' % (t, ' '.join(sorted(gone))))
            else:
                bad.append('older row %s field %s: %r -> %r' % (t, k, o[k], n.get(k)))
extra = sorted(set(new) - set(old) - set(p['type'] for p in plan15))
if extra:
    bad.append('rows neither older nor round 15: %s' % ' '.join(extra))
print('2. older plan rows: %d, identical in every field but: %s' % (len(old), ', '.join('%s.%s' % x for x in d2) or 'none'))


# 3
def blocks(p):
    s = open(p, encoding='utf-8').read()
    out = {}
    for m in re.finditer(r'<TechInfo>.*?</TechInfo>', s, re.S):
        t = re.search(r'<Type>([^<]+)</Type>', m.group(0)).group(1)
        out[t] = m.group(0)
    head = s[:s.find('<TechInfo>')]
    return out, head


b14, h14 = blocks(os.path.join(R14, 'weave', 'out', 'Horizons_TX_CIV4TechInfos.xml'))
b15, h15 = blocks(os.path.join(W, 'out', 'Horizons_TX_CIV4TechInfos.xml'))
d3 = []
for t, blk in b14.items():
    if b15.get(t) == blk:
        continue
    if t not in b15:
        bad.append('TX block %s missing' % t)
        continue
    a = re.sub(r'<AndPreReqs>.*?</AndPreReqs>|<AndPreReqs/>', '', blk, flags=re.S)
    b = re.sub(r'<AndPreReqs>.*?</AndPreReqs>|<AndPreReqs/>', '', b15[t], flags=re.S)
    if re.sub(r'\s+', '', a) == re.sub(r'\s+', '', b):
        ands = set(re.findall(r'<PrereqTech>([^<]+)</PrereqTech>', b15[t].split('<AndPreReqs>')[-1].split('</AndPreReqs>')[0]))
        ands0 = set(re.findall(r'<PrereqTech>([^<]+)</PrereqTech>', blk.split('<AndPreReqs>')[-1].split('</AndPreReqs>')[0])) \
            if '<AndPreReqs>' in blk else set()
        if ands0 <= ands:
            gained.setdefault(t, set()).update(ands - ands0)
            d3.append(t)
            continue
    bad.append('TX block %s differs beyond its AndPreReqs' % t)
print('3. TX module: %d older blocks, %d new; byte-identical but the AndPreReqs of: %s; header %s'
      % (len(b14), len(b15) - len(b14), ' '.join(d3) or 'none', 'differs (expected: round 15 named)' if h14 != h15 else 'same'))
# 4
j14 = json.load(open(os.path.join(R14, 'weave', 'out', 'core_patch_techs.json'), encoding='utf-8'))['techs']
j15 = json.load(open(os.path.join(W, 'out', 'core_patch_techs.json'), encoding='utf-8'))['techs']
d4 = []
for t in sorted(set(j14) | set(j15)):
    a, b = j14.get(t), j15.get(t)
    if a == b:
        continue
    if a is None:
        bad.append('core patch: %s is new in the patch: %s' % (t, b))
        continue
    if b is None:
        bad.append('core patch: %s left the patch' % t)
        continue
    for k in set(a) | set(b):
        if a.get(k) == b.get(k):
            continue
        if k == 'and' and a[k][0] == b[k][0] and set(a[k][1]) <= set(b[k][1]):
            gained.setdefault(t, set()).update(set(b[k][1]) - set(a[k][1]))
            d4.append(t)
        elif k == 'and' and a.get(k) is None and b[k][0] is not None and set(b[k][0]) <= set(b[k][1]):
            gained.setdefault(t, set()).update(set(b[k][1]) - set(b[k][0]))
            d4.append(t)
        else:
            bad.append('core patch %s field %s: %s -> %s' % (t, k, a.get(k), b.get(k)))
print('4. core patch: %d entries (round 14: %d); equal but the AND lists of: %s' % (len(j15), len(j14), ' '.join(d4) or 'none'))
print('older technologies that gain a prerequisite (%d):' % len(gained))
for t in sorted(gained):
    print('  %-40s + %s' % (t, ' '.join(sorted(gained[t]))))
print('findings: %d' % len(bad))
for b in bad:
    print('  ' + b)
sys.exit(1 if bad else 0)
