# -*- coding: utf-8 -*-
"""techgraph_r11.py - the round-11 technology tree as the stage will give it, and as the game reports it (r11-bench).

    python techgraph_r11.py offline                  the EXPECTED tree: the core tech file's pre-pack backup with the
                                                     weave's core patch (content\\r11\\weave\\out\\core_patch_techs.json)
                                                     applied + the weave's module file Horizons_TX_CIV4TechInfos.xml
    python techgraph_r11.py game <grandeur_data dump> [--compare]
                                                     the tree the GAME reports (rows "TECH" of grandeur_data.py's dump);
                                                     --compare: every expected tech exists in the game with the same
                                                     column, row, era, disabled flag and prerequisites

Both modes then check (BENCH_BRIEF_R11 B2):
  R1 every technology of TECH_PLAN_R11.tsv (518 rows; 202 of round 11) has its plan column (x_new) and era
  R2 no enabled technology is unresearchable: starting from the technologies the player's team has in the save
     (content\\r11\\research\\save_techs.tsv, human_has 1), a fixpoint over "all AND prerequisites and one OR
     prerequisite (if any) are reachable" reaches every enabled technology up to the last column
  R3 every prerequisite of an enabled technology is enabled and sits in an EARLIER column (arrows go right)
  R4 nothing of round 11 at column 24 or earlier (DECISIONS_R11 3)
Last line: "RESULT: ... FAILED" (0 = pass).
"""
import io, json, os, re, sys
import xml.etree.ElementTree as ET

HZ = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
MOD = os.path.dirname(HZ)
R11 = os.path.join(HZ, 'content', 'r11')
WOUT = os.path.join(R11, 'weave', 'out')
CORE_BAK = os.path.join(MOD, 'Assets', 'XML', 'Technologies', 'CIV4TechInfos.xml.pre-horizons.bak')


def ln(e):
    return e.tag.split('}')[-1]


def kid(e, name):
    for c in e:
        if ln(c) == name:
            return c
    return None


def val(e, name, d=''):
    c = kid(e, name)
    return (c.text or '').strip() if c is not None and c.text is not None else d


def prereqs(e, name):
    c = kid(e, name)
    return [(x.text or '').strip() for x in c if ln(x) == 'PrereqTech'] if c is not None else []


def techs_from_xml(path):
    out = {}
    root = ET.parse(path).getroot()
    for lst in root:
        for t in lst:
            if ln(t) != 'TechInfo':
                continue
            ty = val(t, 'Type')
            out[ty] = {'x': int(val(t, 'iGridX', '0') or 0), 'y': int(val(t, 'iGridY', '0') or 0), 'era': val(t, 'Era'),
                       'dis': val(t, 'bDisable', '0') == '1', 'or': prereqs(t, 'OrPreReqs'), 'and': prereqs(t, 'AndPreReqs'),
                       'glob': val(t, 'bGlobal', '0') == '1', 'src': os.path.basename(path)}
    return out


def expected():
    t = techs_from_xml(CORE_BAK)
    patch = json.load(open(os.path.join(WOUT, 'core_patch_techs.json')))
    for ty, ch in patch['techs'].items():
        if ty not in t:
            raise SystemExit('core patch names %s, not in the core file' % ty)
        if 'x' in ch:
            t[ty]['x'] = ch['x'][1]
        if 'or' in ch:
            t[ty]['or'] = list(ch['or'][1])
        if 'and' in ch:
            t[ty]['and'] = list(ch['and'][1])
    mod = techs_from_xml(os.path.join(WOUT, 'Horizons_TX_CIV4TechInfos.xml'))
    clash = set(mod) & set(t)
    if clash:
        raise SystemExit('module techs that exist in the core: %s' % sorted(clash)[:10])
    t.update(mod)
    return t


def from_game(path):
    t = {}
    for line in io.open(path, encoding='utf-8', errors='replace'):
        f = line.rstrip('\n').split('\t')
        if f[0] != 'TECH':
            continue
        # TECH Type x y era disabled global or(,) and(,)
        t[f[1]] = {'x': int(f[2]), 'y': int(f[3]), 'era': f[4], 'dis': f[5] == '1', 'glob': f[6] == '1',
                   'or': [x for x in f[7].split(',') if x], 'and': [x for x in f[8].split(',') if x], 'src': 'game'}
    return t


def plan():
    rows = []
    lines = io.open(os.path.join(R11, 'TECH_PLAN_R11.tsv'), encoding='utf-8').read().splitlines()
    head = lines[0].split('\t')
    for l in lines[1:]:
        if l.strip():
            rows.append(dict(zip(head, l.split('\t'))))
    return rows


def known():
    s = set()
    lines = io.open(os.path.join(R11, 'research', 'save_techs.tsv'), encoding='utf-8').read().splitlines()
    head = lines[0].split('\t')
    for l in lines[1:]:
        d = dict(zip(head, l.split('\t')))
        if d.get('human_has') == '1':
            s.add(d['Type'])
    return s


def checks(t, label):
    fails = []
    pl = plan()
    # the plan's era names; the Stellar era's Type is C2C_ERA_GALACTIC (displayed "Stellar")
    era_of = lambda e: {'GALACTIC': 'STELLAR'}.get(e.replace('C2C_ERA_', ''), e.replace('C2C_ERA_', ''))
    n11 = 0
    for r in pl:
        ty = r['type']
        if r.get('round') == '11':
            n11 += 1
        g = t.get(ty)
        if g is None:
            fails.append('R1 %s (plan row, round %s) is missing' % (ty, r.get('round')))
            continue
        if str(g['x']) != r['x_new']:
            fails.append('R1 %s column %d, plan %s' % (ty, g['x'], r['x_new']))
        if era_of(g['era']) != r['era']:
            fails.append('R1 %s era %s, plan %s' % (ty, g['era'], r['era']))
        if r.get('round') == '11' and g['x'] <= 24:
            fails.append('R4 %s (round 11) at column %d' % (ty, g['x']))
    have = known()
    miss = [x for x in have if x not in t]
    if miss:
        fails.append('R2 the save knows techs the tree lacks: %s' % miss[:10])
    reach = set(x for x in have if x in t)
    enabled = [x for x in t if not t[x]['dis']]
    changed = True
    while changed:
        changed = False
        for ty in enabled:
            if ty in reach:
                continue
            g = t[ty]
            if all(p in reach for p in g['and']) and (not g['or'] or any(p in reach for p in g['or'])):
                reach.add(ty)
                changed = True
    unr = sorted([x for x in enabled if x not in reach and x != 'TECH_DUMMY'], key=lambda x: (t[x]['x'], x))
    for ty in unr:
        g = t[ty]
        why = [p for p in g['and'] if p not in reach] + (['OR(' + ','.join(g['or']) + ')'] if g['or'] and not any(p in reach for p in g['or']) else [])
        fails.append('R2 unreachable: %s (column %d) - blocked by %s' % (ty, g['x'], ' '.join(why)))
    nr3 = 0
    for ty in enabled:
        g = t[ty]
        for p in g['and'] + g['or']:
            q = t.get(p)
            if q is None:
                fails.append('R3 %s names a missing prerequisite %s' % (ty, p))
            elif q['dis']:
                fails.append('R3 %s names the DISABLED prerequisite %s' % (ty, p))
            elif q['x'] >= g['x']:
                fails.append('R3 %s (column %d) has prerequisite %s at column %d' % (ty, g['x'], p, q['x']))
            nr3 += 1
    last = max(t[x]['x'] for x in enabled)
    lastcol = [x for x in enabled if t[x]['x'] == last]
    print('%s: %d technologies (%d enabled, %d disabled), last column %d (%s); plan rows %d (round 11: %d); save knows %d; '
          'reachable %d of %d enabled; prerequisite links checked %d' % (
              label, len(t), len(enabled), len(t) - len(enabled), last, ','.join(sorted(lastcol)), len(pl), n11, len(have),
              len([x for x in enabled if x in reach]), len(enabled), nr3))
    return fails


def main():
    a = sys.argv[1:]
    if not a:
        raise SystemExit(__doc__)
    fails = []
    if a[0] == 'offline':
        t = expected()
        fails = checks(t, 'expected tree (core backup + weave patch + TX module)')
    elif a[0] == 'game':
        t = from_game(a[1])
        fails = checks(t, 'game tree (%s)' % os.path.basename(a[1]))
        if '--compare' in a:
            e = expected()
            for ty, g in e.items():
                h = t.get(ty)
                if h is None:
                    fails.append('CMP %s expected, not in the game' % ty)
                    continue
                for k in ('x', 'y', 'era', 'dis'):
                    if g[k] != h[k]:
                        fails.append('CMP %s %s: game %r, expected %r' % (ty, k, h[k], g[k]))
                for k in ('or', 'and'):
                    if sorted(g[k]) != sorted(h[k]):
                        fails.append('CMP %s %s: game %s, expected %s' % (ty, k, sorted(h[k]), sorted(g[k])))
            extra = sorted(set(t) - set(e))
            if extra:
                fails.append('CMP techs in the game that are not expected: %s' % extra[:20])
            print('compare: %d expected techs, %d in the game' % (len(e), len(t)))
    for f in fails[:200]:
        print('FAIL ' + f)
    if len(fails) > 200:
        print('... %d more' % (len(fails) - 200))
    print('RESULT: %d FAILED' % len(fails))
    sys.exit(1 if fails else 0)


if __name__ == '__main__':
    main()
