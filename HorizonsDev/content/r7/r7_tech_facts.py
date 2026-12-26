# -*- coding: utf-8 -*-
"""Round 7 - facts about the LIVE tech tree, read from the core XML (read-only).

    python r7_tech_facts.py            prints every check used by ENGINE_FACTS_R7_TECH.md
    python r7_tech_facts.py --tags     also prints the per-tag usage table of CIV4TechInfos.xml

Parses Assets\\XML\\Technologies\\CIV4TechInfos.xml with a real XML parser (comments are ignored by it).
Nothing is written anywhere.
"""
import os
import sys
import collections
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
MOD = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
CORE = os.path.join(MOD, 'Assets', 'XML', 'Technologies', 'CIV4TechInfos.xml')

GATEWAY = {
    'C2C_ERA_ANCIENT': 'TECH_SEDENTARY_LIFESTYLE',
    'C2C_ERA_CLASSICAL': 'TECH_CLASSICAL_LIFESTYLE',
    'C2C_ERA_MEDIEVAL': 'TECH_MEDIEVAL_LIFESTYLE',
    'C2C_ERA_RENAISSANCE': 'TECH_RENAISSANCE_LIFESTYLE',
    'C2C_ERA_INDUSTRIAL': 'TECH_INDUSTRIAL_LIFESTYLE',
    'C2C_ERA_ATOMIC': 'TECH_ATOMIC_LIFESTYLE',
    'C2C_ERA_INFORMATION': 'TECH_INFORMATION_LIFESTYLE',
    'C2C_ERA_NANOTECH': 'TECH_NANOTECH_LIFESTYLE',
    'C2C_ERA_TRANSHUMAN': 'TECH_TRANSHUMAN_LIFESTYLE',
    'C2C_ERA_GALACTIC': 'TECH_GALACTIC_LIFESTYLE',
    'C2C_ERA_COSMIC': 'TECH_COSMIC_LIFESTYLE',
    'C2C_ERA_TRANSCENDENT': 'TECH_TRANSCENDENT_LIFESTYLE',
}
ERAS = ['C2C_ERA_PREHISTORIC', 'C2C_ERA_ANCIENT', 'C2C_ERA_CLASSICAL', 'C2C_ERA_MEDIEVAL', 'C2C_ERA_RENAISSANCE',
        'C2C_ERA_INDUSTRIAL', 'C2C_ERA_ATOMIC', 'C2C_ERA_INFORMATION', 'C2C_ERA_NANOTECH', 'C2C_ERA_TRANSHUMAN',
        'C2C_ERA_GALACTIC', 'C2C_ERA_COSMIC', 'C2C_ERA_TRANSCENDENT', 'C2C_ERA_FUTURE']


def strip_ns(tag):
    return tag.split('}', 1)[1] if '}' in tag else tag


def load():
    root = ET.parse(CORE).getroot()
    techs = []
    tagcount = collections.Counter()
    for ti in root.iter():
        if strip_ns(ti.tag) != 'TechInfo':
            continue
        d = {'or': [], 'and': [], 'tags': set()}
        for ch in ti:
            t = strip_ns(ch.tag)
            d['tags'].add(t)
            tagcount[t] += 1
            if t == 'OrPreReqs':
                d['or'] = [(c.text or '').strip() for c in ch]
            elif t == 'AndPreReqs':
                d['and'] = [(c.text or '').strip() for c in ch]
            elif len(ch) == 0:
                d[t] = (ch.text or '').strip()
            else:
                d[t] = ch
        d['idx'] = len(techs)
        d['x'] = int(d.get('iGridX', '0') or 0)
        d['y'] = int(d.get('iGridY', '0') or 0)
        d['cost'] = int(d['iCost']) if d.get('iCost', '') != '' else None
        d['dis'] = d.get('bDisable', '0') == '1'
        techs.append(d)
    return techs, tagcount


def main():
    techs, tagcount = load()
    by = {t['Type']: t for t in techs}
    en = [t for t in techs if not t['dis']]
    print('techs %d, enabled %d, disabled %d' % (len(techs), len(en), len(techs) - len(en)))

    # ---- grid ----
    print('\n== GRID ==')
    print('max iGridX all %d, enabled %d; min x enabled %d' % (
        max(t['x'] for t in techs), max(t['x'] for t in en), min(t['x'] for t in en)))
    ys = collections.Counter(t['y'] for t in en)
    print('iGridY values (enabled):', sorted(ys.items()))
    cells = collections.Counter((t['x'], t['y']) for t in en)
    print('duplicate cells among enabled:', [c for c, n in cells.items() if n > 1])
    cellsall = collections.Counter((t['x'], t['y']) for t in techs if t['x'] > 0)
    print('duplicate cells among all (x>0):', [c for c, n in cellsall.items() if n > 1])
    percol = collections.Counter(t['x'] for t in en)
    print('techs per column (enabled): min %d max %d, columns used %d' % (
        min(percol.values()), max(percol.values()), len(percol)))
    empty = [x for x in range(1, max(t['x'] for t in en) + 1) if x not in percol]
    print('empty columns inside the enabled range:', empty)

    print('\n== ERA BY COLUMN ==')
    for e in ERAS:
        xs = [t['x'] for t in techs if t.get('Era') == e and t['x'] > 0]
        xe = [t['x'] for t in en if t.get('Era') == e]
        if xs:
            print('%-22s all x %3d..%3d (%3d techs)   enabled x %s (%d techs)' % (
                e, min(xs), max(xs), len(xs), ('%3d..%3d' % (min(xe), max(xe))) if xe else '  -  ', len(xe)))
    # does any column hold techs of two eras?
    colera = collections.defaultdict(set)
    for t in techs:
        if t['x'] > 0:
            colera[t['x']].add(t.get('Era'))
    print('columns with techs of two eras:', sorted((x, sorted(v)) for x, v in colera.items() if len(v) > 1))

    # ---- order ----
    print('\n== INDEX ORDER vs GRID ORDER ==')
    keys = [(t['x'], t['y']) for t in techs]
    inv = [(techs[i]['Type'], keys[i], techs[i + 1]['Type'], keys[i + 1])
           for i in range(len(techs) - 1) if keys[i] > keys[i + 1]]
    print('adjacent pairs out of (x, y) order in the core file: %d' % len(inv))
    for a in inv[:12]:
        print('   ', a)
    print('index 0 is', techs[0]['Type'], 'x', techs[0]['x'])

    # ---- prereq geometry ----
    print('\n== PREREQ GEOMETRY (enabled techs) ==')
    dxor = collections.Counter()
    dxand = collections.Counter()
    bad = []
    for t in en:
        for p in t['or']:
            q = by.get(p)
            if q is None:
                bad.append((t['Type'], 'or', p, 'UNKNOWN TYPE'))
                continue
            dxor[t['x'] - q['x']] += 1
            if t['x'] - q['x'] <= 0:
                bad.append((t['Type'], 'or', p, t['x'] - q['x']))
        for p in t['and']:
            q = by.get(p)
            if q is None:
                bad.append((t['Type'], 'and', p, 'UNKNOWN TYPE'))
                continue
            dxand[t['x'] - q['x']] += 1
            if t['x'] - q['x'] <= 0:
                bad.append((t['Type'], 'and', p, t['x'] - q['x']))
    print('OR  prereq column distance (tech x - prereq x): ', sorted(dxor.items()))
    print('AND prereq column distance:                     ', sorted(dxand.items()))
    print('prereqs not strictly to the left / unknown:', bad)
    print('max OR list %d, max AND list %d' % (max(len(t['or']) for t in en), max(len(t['and']) for t in en)))
    print('OR list sizes:', sorted(collections.Counter(len(t['or']) for t in en).items()))
    print('AND list sizes:', sorted(collections.Counter(len(t['and']) for t in en).items()))
    print('enabled techs without any prereq:', [t['Type'] for t in en if not t['or'] and not t['and']])
    dup = [(t['Type'], p) for t in techs for p in set(t['or']) & set(t['and'])]
    print('same tech in both lists:', dup)
    dup2 = [t['Type'] for t in techs if len(set(t['or'])) != len(t['or']) or len(set(t['and'])) != len(t['and'])]
    print('duplicate entries inside one list:', dup2)

    # ---- disabled prereqs ----
    print('\n== DISABLED PREREQS OF ENABLED TECHS ==')
    print('AND:', [(t['Type'], p) for t in en for p in t['and'] if by[p]['dis']])
    print('OR :', [(t['Type'], p) for t in en for p in t['or'] if by[p]['dis']])
    allordis = [t['Type'] for t in en if t['or'] and all(by[p]['dis'] for p in t['or'])]
    print('enabled techs whose whole OR list is disabled:', allordis)

    # ---- cost ----
    print('\n== COST ==')
    print('enabled techs with iCost missing or <= 0:', [(t['Type'], t['cost']) for t in en if not t['cost'] or t['cost'] <= 0])
    print('disabled techs with iCost missing or <= 0:', [(t['Type'], t['cost']) for t in techs if t['dis'] and (not t['cost'] or t['cost'] <= 0)])
    # cost is a function of the column?
    colcost = collections.defaultdict(set)
    for t in en:
        colcost[t['x']].add(t['cost'])
    multi = sorted((x, sorted(v)) for x, v in colcost.items() if len(v) > 1)
    print('columns with more than one iCost value (enabled): %d of %d' % (len(multi), len(colcost)))
    for m in multi[:10]:
        print('   ', m)
    mono = all(max(colcost[a]) <= min(colcost[b]) for a, b in zip(sorted(colcost), sorted(colcost)[1:]))
    print('iCost never falls from one column to the next (enabled):', mono)

    # ---- DAG ----
    print('\n== DAG ==')
    state = {}
    cyc = []

    def visit(n, stack):
        if state.get(n) == 2:
            return
        if state.get(n) == 1:
            cyc.append(stack[stack.index(n):] + [n])
            return
        state[n] = 1
        for p in by[n]['or'] + by[n]['and']:
            if p in by:
                visit(p, stack + [n])
        state[n] = 2

    sys.setrecursionlimit(10000)
    for t in techs:
        visit(t['Type'], [])
    print('cycles:', cyc)

    # ---- gateway dominance ----
    print('\n== ERA GATEWAYS ==')
    # mandatory ancestors: M(T) = {T} + union over AND prereqs + intersection over OR prereqs
    # (prereqs that are disabled are ignored for AND = waived by canResearch; for OR they cannot be used)
    memo = {}

    def mand(n):
        if n in memo:
            return memo[n]
        memo[n] = frozenset([n])  # cycle guard
        t = by[n]
        s = {n}
        for p in t['and']:
            if not by[p]['dis']:
                s |= mand(p)
        ors = [p for p in t['or'] if not by[p]['dis']]
        if ors:
            inter = None
            for p in ors:
                m = mand(p)
                inter = set(m) if inter is None else (inter & m)
            s |= inter
        memo[n] = frozenset(s)
        return memo[n]

    for e in ERAS[1:]:
        g = GATEWAY.get(e)
        if not g:
            continue
        lst = [t for t in en if t.get('Era') == e and t['Type'] != g]
        miss = [t['Type'] for t in lst if g not in mand(t['Type'])]
        gx = by[g]['x']
        left = [t['Type'] for t in lst if t['x'] <= gx]
        print('%-22s gateway %-28s x %3d %s: %d other enabled techs, %d WITHOUT the gateway as forced ancestor %s; '
              'techs at or left of the gateway column: %s' % (
                  e, g, gx, 'DISABLED' if by[g]['dis'] else 'enabled', len(lst), len(miss), miss[:6], left[:6]))
    # gateway chain
    prev = None
    for e in ERAS[1:]:
        g = GATEWAY.get(e)
        if not g or by[g]['dis']:
            continue
        if prev:
            print('   %s requires %s (forced): %s' % (g, prev, prev in mand(g)))
        prev = g
    # techs of an era that sit before the gateway of that era / techs of earlier era after it
    for e in ERAS[1:]:
        g = GATEWAY.get(e)
        if not g:
            continue
        gx = by[g]['x']
        prevera = ERAS[ERAS.index(e) - 1]
        late = [t['Type'] for t in en if t.get('Era') == prevera and t['x'] >= gx]
        if late:
            print('   techs of %s at or right of %s column: %s' % (prevera, g, late[:8]))
    # what requires an earlier-era tech only (era E tech with no forced gateway) - already listed above

    # ---- special flags ----
    print('\n== FLAGS (all techs) ==')
    for flag in ('bDCMAirBombTech1', 'bDCMAirBombTech2', 'bRepeat', 'bGlobal', 'bLanguage', 'bGoodyTech', 'bTrade'):
        l = [t['Type'] for t in techs if t.get(flag) == '1']
        print('%-18s %4d  %s' % (flag, len(l), l[:8] if len(l) <= 8 else str(l[:5]) + ' ...'))
    for tag in ('iFirstFreeTechs', 'FirstFreeUnit', 'FirstFreeProphet', 'PrereqBuildings', 'PrereqOrBuildings',
                'PrereqGameOption', 'iAIWeight', 'iAITradeModifier', 'Help', 'Strategy', 'Categories', 'iAsset', 'iPower'):
        l = [t['Type'] for t in techs if tag in t['tags']]
        print('%-18s %4d  %s' % (tag, len(l), l[:6] if len(l) <= 6 else str(l[:4]) + ' ...'))
    noq = [t['Type'] for t in en if not t.get('Quote')]
    nos = [t['Type'] for t in en if not t.get('Sound')]
    nosm = [t['Type'] for t in en if not t.get('SoundMP')]
    nob = [t['Type'] for t in en if not t.get('Button')]
    noc = [t['Type'] for t in en if not t.get('Civilopedia')]
    noadv = [t['Type'] for t in en if not t.get('Advisor')]
    print('enabled techs without Quote %d %s, Sound %d %s, SoundMP %d, Button %d, Civilopedia %d, Advisor %d' % (
        len(noq), noq[:4], len(nos), nos[:4], len(nosm), len(nob), len(noc), len(noadv)))
    snd = collections.Counter(t.get('Sound') for t in en)
    print('distinct Sound values among enabled: %d; most common: %s' % (len(snd), snd.most_common(4)))
    aiw = collections.Counter(t.get('iAIWeight') for t in en if t.get('iAIWeight'))
    print('iAIWeight values (enabled):', sorted(aiw.items(), key=lambda kv: int(kv[0]))[:20])
    ass = sorted(set(int(t.get('iAsset')) for t in en if t.get('iAsset')))
    print('iAsset values (enabled): min %s max %s' % (ass[0], ass[-1]))
    flav = collections.Counter()
    nfl = collections.Counter()
    for t in en:
        f = t.get('Flavors')
        n = 0
        if f is not None and not isinstance(f, str):
            for fl in f:
                for c in fl:
                    if strip_ns(c.tag) == 'FlavorType':
                        flav[(c.text or '').strip()] += 1
                        n += 1
        nfl[n] += 1
    print('flavors used (enabled):', flav.most_common())
    print('number of flavors per tech (enabled):', sorted(nfl.items()))

    if '--tags' in sys.argv:
        print('\n== TAG USAGE (all %d entries) ==' % len(techs))
        for t, n in sorted(tagcount.items(), key=lambda kv: -kv[1]):
            print('%5d  %s' % (n, t))


if __name__ == '__main__':
    main()
