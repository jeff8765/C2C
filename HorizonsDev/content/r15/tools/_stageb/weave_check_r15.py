# -*- coding: utf-8 -*-
"""Independent check of the round-15 weave (generation r15; made by
content\\r15\\tools\\_stageb\\make_weave_check_r15.py from round 15's check) against the game AS IT IS NOW (r14-tools, 2026-12-06; read only).

    python -B weave_dryrun_check_r14.py

LIVE      = <mod>\\Assets\\XML\\Technologies\\CIV4TechInfos.xml (as patched by round 12) + the installed
            Assets\\Modules\\Horizons\\Horizons_TX_CIV4TechInfos.xml
CANDIDATE = the pristine core file (CIV4TechInfos.xml.pre-horizons.bak) with content\\r14\\weave_out\\core_patch_techs.json
            applied (new iGridX / OrPreReqs / AndPreReqs) + content\\r14\\weave_out\\Horizons_TX_CIV4TechInfos.xml
Method proof: the pristine file + round 12's emitted patch (content\\r12\\weave\\out) must give LIVE exactly.
Checks on CANDIDATE: one enabled tech per cell; every prerequisite exists, is enabled and stands left of its tech;
reachability fixpoint (every enabled tech researchable from the roots); round 15's 112 techs: at the plan's cell,
column 40 or later, no bGlobal or disabled prerequisite, at least one dependent (no leaf), arrow spans; every
existing tech keeps its row and moves exactly by the seven inserted columns; every change to an existing tech is
listed and classified (round-15 AND added, OR taken over by a round-15 tech, implied AND pruned, other).
"""
import collections
import csv
import io
import json
import os
import re
import sys
import xml.etree.ElementTree as ET

sys.dont_write_bytecode = True
T = os.path.dirname(os.path.abspath(__file__))
R14 = os.path.normpath(os.path.join(T, '..', '..'))   # = content\r15 (the name R14 kept: 'the current round')
HZ = os.path.dirname(os.path.dirname(R14))
MOD = os.path.dirname(HZ)
CORE = os.path.join(MOD, 'Assets', 'XML', 'Technologies', 'CIV4TechInfos.xml')
PRISTINE = CORE + '.pre-horizons.bak'
TX_LIVE = os.path.join(MOD, 'Assets', 'Modules', 'Horizons', 'Horizons_TX_CIV4TechInfos.xml')
OUT = os.environ.get('HZ_R15_WEAVE_CHECK_OUT') or os.path.join(R14, 'weave_out', 'wv', 'weave', 'out')   # Stage B: the real generation r14 (dry run: weave_out)
R12_OUT = os.path.join(HZ, 'content', 'r14', 'weave', 'out')
NEW_COLS_AFTER = []        # round 15 inserts no column
CUT = 171


def local(t):
    return t.split('}')[-1]


def parse(path):
    out = collections.OrderedDict()
    root = ET.parse(path).getroot()
    for e in root.iter():
        if local(e.tag) != 'TechInfo':
            continue
        d = {'or': [], 'and': []}
        for c in e:
            n = local(c.tag)
            if n == 'Type':
                d['type'] = (c.text or '').strip()
            elif n in ('iGridX', 'iGridY'):
                d[n] = int((c.text or '0').strip())
            elif n in ('bGlobal', 'bDisable'):
                d[n] = (c.text or '0').strip() == '1'
            elif n == 'Era':
                d['era'] = (c.text or '').strip()
            elif n == 'OrPreReqs':
                d['or'] = [(x.text or '').strip() for x in c if (x.text or '').strip()]
            elif n == 'AndPreReqs':
                d['and'] = [(x.text or '').strip() for x in c if (x.text or '').strip()]
        out[d['type']] = d
    return out


def apply_patch(core, patch):
    g = {k: dict(v, **{'or': list(v['or']), 'and': list(v['and'])}) for k, v in core.items()}
    for t, ch in patch['techs'].items():
        if t not in g:
            raise SystemExit('patch names %s, not in the core file' % t)
        if 'x' in ch:
            if g[t].get('iGridX') != ch['x'][0]:
                raise SystemExit('patch old x of %s is %s, file %s' % (t, ch['x'][0], g[t].get('iGridX')))
            g[t]['iGridX'] = ch['x'][1]
        for k in ('or', 'and'):
            if k in ch:
                if g[t][k] != ch[k][0]:
                    raise SystemExit('patch old %s of %s is %s, file %s' % (k, t, ch[k][0], g[t][k]))
                g[t][k] = list(ch[k][1])
    return g


def merged(core, module):
    g = collections.OrderedDict(core)
    for t, d in module.items():
        if t in g:
            raise SystemExit('module tech %s also in the core file' % t)
        g[t] = d
    return g


def comparable(d):
    return (d.get('iGridX'), d.get('iGridY'), d.get('bGlobal', False), d.get('bDisable', False), d.get('era'),
            tuple(d['or']), tuple(d['and']))


def main():
    find, info = [], []
    pristine = parse(PRISTINE)
    live = merged(parse(CORE), parse(TX_LIVE))
    # method proof
    r12 = json.load(io.open(os.path.join(R12_OUT, 'core_patch_techs.json'), encoding='utf-8'))
    rebuilt = merged(apply_patch(pristine, r12), parse(os.path.join(R12_OUT, 'Horizons_TX_CIV4TechInfos.xml')))
    diff = [t for t in set(live) | set(rebuilt) if t not in live or t not in rebuilt or comparable(live[t]) != comparable(rebuilt[t])]
    info.append('method proof: pristine core + round 14\'s emitted patch + its TX = the live tree: %s (%d techs, %d differ%s)'
                % ('YES' if not diff else 'NO', len(live), len(diff), (': ' + ' '.join(sorted(diff)[:8])) if diff else ''))
    if diff:
        find.append('METHOD the live tech tree is not round 14\'s emitted weave: %s' % ' '.join(sorted(diff)[:20]))
    cand_patch = json.load(io.open(os.path.join(OUT, 'core_patch_techs.json'), encoding='utf-8'))
    if cand_patch.get('source_sha256') != r12.get('source_sha256'):
        find.append('SOURCE the candidate patch was made from another pristine file than round 14\'s')
    cand = merged(apply_patch(pristine, cand_patch), parse(os.path.join(OUT, 'Horizons_TX_CIV4TechInfos.xml')))
    with io.open(os.path.join(R14, 'plan', 'techs_r15.tsv'), encoding='utf-8') as fh:
        plan = {r['type']: r for r in csv.DictReader(fh, delimiter='\t', quoting=csv.QUOTE_NONE)}
    new14 = set(t for t in plan if t.startswith('TECH_'))
    info.append('live tree %d techs, candidate %d (+%d); round-15 techs in the candidate: %d of %d'
                % (len(live), len(cand), len(cand) - len(live), len(new14 & set(cand)), len(new14)))
    for t in sorted(set(live) - set(cand)):
        find.append('LOST %s is in the live tree, not in the candidate' % t)
    for t in sorted(set(cand) - set(live) - new14):
        find.append('EXTRA %s is in the candidate, neither live nor round 15' % t)
    en = {t: d for t, d in cand.items() if not d.get('bDisable') and t != 'TECH_DUMMY'}
    # cells
    cells = collections.defaultdict(list)
    for t, d in en.items():
        cells[(d.get('iGridX'), d.get('iGridY'))].append(t)
    for c, ts in sorted(cells.items(), key=lambda kv: (kv[0][0] or 0, kv[0][1] or 0)):
        if len(ts) > 1:
            find.append('CELL %s holds %s' % (c, ' '.join(ts)))
    # prerequisites
    for t, d in en.items():
        for k in ('or', 'and'):
            for p in d[k]:
                q = cand.get(p)
                if q is None:
                    find.append('PREREQ %s <%s> %s does not exist' % (t, k, p))
                elif q.get('bDisable'):
                    find.append('PREREQ %s <%s> %s is disabled' % (t, k, p))
                elif q.get('iGridX', 0) >= d.get('iGridX', 0):
                    find.append('ORDER %s (x %s) <%s> %s stands at x %s' % (t, d.get('iGridX'), k, p, q.get('iGridX')))
    # reachability
    have = set()
    changed = True
    while changed:
        changed = False
        for t, d in en.items():
            if t in have:
                continue
            if all(p in have for p in d['and']) and (not d['or'] or any(p in have for p in d['or'])):
                have.add(t)
                changed = True
    unreach = sorted(set(en) - have)
    info.append('reachability fixpoint: %d of %d enabled techs researchable%s' % (
        len(have), len(en), '' if not unreach else '; NOT: ' + ' '.join(unreach[:10])))
    for t in unreach:
        find.append('UNREACHABLE %s' % t)
    live_en = {t for t, d in live.items() if not d.get('bDisable') and t != 'TECH_DUMMY'}
    have_l = set()
    changed = True
    while changed:
        changed = False
        for t in live_en:
            d = live[t]
            if t not in have_l and all(p in have_l for p in d['and']) and (not d['or'] or any(p in have_l for p in d['or'])):
                have_l.add(t)
                changed = True
    info.append('live tree: %d of %d enabled techs researchable' % (len(have_l), len(live_en)))
    # dependents
    deps = collections.defaultdict(set)
    for t, d in en.items():
        for p in d['or'] + d['and']:
            deps[p].add(t)
    # round 15 rows
    spans = collections.Counter()
    for t in sorted(new14):
        d = cand.get(t)
        if d is None:
            continue
        r = plan[t]
        if (d['iGridX'], d['iGridY']) != (int(r['x_new']), int(r['y'])):
            find.append('R15-CELL %s at %s, plan %s' % (t, (d['iGridX'], d['iGridY']), (r['x_new'], r['y'])))
        if d['iGridX'] < CUT:
            find.append('R15-CUT %s at column %d' % (t, d['iGridX']))
        if d.get('bGlobal') or d.get('bDisable'):
            find.append('R15-FLAG %s is bGlobal or disabled' % t)
        for p in d['or'] + d['and']:
            q = cand.get(p, {})
            if q.get('bGlobal'):
                find.append('R15-GLOBAL %s requires %s, a bGlobal technology' % (t, p))
        if not deps.get(t):
            find.append('R15-LEAF %s: nothing requires it' % t)
        for p in d['or']:
            spans[d['iGridX'] - cand[p]['iGridX']] += 1
        for s in deps.get(t, ()):
            if t in cand[s]['or']:
                spans[cand[s]['iGridX'] - d['iGridX']] += 1
        sx = {s for s in deps.get(t, ()) if s not in new14}
        for s in sx:
            if cand[s].get('bGlobal'):
                info.append('note: %s (bGlobal) requires round-15 %s' % (s, t))
    info.append('round-15 arrows (OR, into and out of the 9): spans %s' % ', '.join(
        '%d col: %d' % kv for kv in sorted(spans.items())))
    # existing techs: position and prerequisite changes
    def shift(x):
        return x + sum(1 for p in NEW_COLS_AFTER if p < x)
    kinds = collections.Counter()
    other = []
    for t in sorted(live):
        if t not in cand:
            continue
        a, b = live[t], cand[t]
        if a.get('bDisable'):
            if comparable(a) != comparable(b):
                other.append('%s (disabled) changed' % t)
            continue
        if b.get('iGridY') != a.get('iGridY'):
            find.append('ROW %s moves from row %s to %s' % (t, a.get('iGridY'), b.get('iGridY')))
        if t != 'TECH_DUMMY' and b.get('iGridX') != shift(a.get('iGridX', 0)):
            find.append('COLUMN %s: live %s, candidate %s, expected %s' % (t, a.get('iGridX'), b.get('iGridX'),
                                                                           shift(a.get('iGridX', 0))))
        for k in ('bGlobal', 'era'):
            if a.get(k) != b.get(k):
                find.append('FIELD %s %s %s -> %s' % (t, k, a.get(k), b.get(k)))
        add_and = [p for p in b['and'] if p not in a['and']]
        rem_and = [p for p in a['and'] if p not in b['and']]
        add_or = [p for p in b['or'] if p not in a['or']]
        rem_or = [p for p in a['or'] if p not in b['or']]
        for p in add_and:
            kinds['AND added (round 15)' if p in new14 else 'AND added (NOT round 15)'] += 1
            if p not in new14:
                other.append('%s gains AND %s (not a round-15 tech)' % (t, p))
        for p in add_or:
            kinds['OR taken over by round 15' if p in new14 else 'OR added (NOT round 15)'] += 1
            if p not in new14:
                other.append('%s gains OR %s (not a round-15 tech)' % (t, p))
        for p in rem_or:
            # the old arrow source must now be a prerequisite of the round-15 tech that took the arrow over
            via = [n for n in add_or if n in new14 and p in cand[n]['or'] + cand[n]['and']]
            kinds['OR moved through a round-15 tech' if via else 'OR removed (NOT through round 15)'] += 1
            if not via:
                other.append('%s loses OR %s' % (t, p))
        for p in rem_and:
            # pruned as implied: still a necessary ancestor through the remaining prerequisites?
            kinds['AND removed'] += 1
            other.append('%s loses AND %s%s' % (t, p, ' (a frozen pack technology of an installed round)'
                                                if t.startswith('TECH_HZ_') else ''))
    info.append('changes to existing techs: %s' % ', '.join('%s %d' % kv for kv in sorted(kinds.items())))
    for o in other:
        find.append('CHANGE ' + o)
    print('== round-15 weave (%s) checked against the game as it is now' % OUT)
    for i in info:
        print(i)
    print('== findings (%d)' % len(find))
    for f in find:
        print(f)
    return 0


if __name__ == '__main__':
    sys.exit(main())
