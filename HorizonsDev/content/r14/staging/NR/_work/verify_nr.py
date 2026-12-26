# -*- coding: ascii -*-
"""The batch's own checks (read only):  python verify_nr.py
1. every plan row of the thread (plan\\thread_buildings_r14.tsv, plan\\techs_r14.tsv) is in the table, or its change is
   listed in CHANGED below (with the reason, also in notes_NR.md);
2. every building's technology: live and enabled, not bGlobal, column 40 or later (round-14 planned: the plan's column);
3. texts: pedia word counts (buildings 90-160, space 60-110, techs 120-200), quote <= 220 chars and in the
   '"..." - Author' form, strategy without digits, ASCII, no percent sign, no ':' in a name;
4. chains: every ReplacementBuildings target is in this batch and later or equal in column; capstone gates name
   buildings that are never replaced."""
import io, os, re, sys, glob

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gen_nr as G  # noqa: E402

C = G.C
R14 = G.R14
MOD = os.path.dirname(os.path.dirname(os.path.dirname(R14)))
# plan Type -> (new Type or None, reason)
CHANGED = {
    'BUILDING_HZ_OYSTER_HATCHERY_REEF': ('BUILDING_HZ_OYSTER_SPAT_HATCHERY',
                                         'a hatchery is a shore building, not a reef: renamed after what it makes'),
}
REHOMED = {
    'BUILDING_HZ_HARRIS_CREEK_OYSTER_SANCTUARY': 'TECH_MARINE_ARCHITECTURE',   # one wonder per tech (PRIMER 4.3)
}


def read_tsv(p):
    L = io.open(p, encoding='utf-8').read().splitlines()
    h = L[0].split('\t')
    return [dict(zip(h, l.split('\t'))) for l in L[1:] if l.strip()]


def global_techs():
    out = set()
    for p in glob.glob(os.path.join(MOD, 'Assets', '**', '*TechInfos*.xml'), recursive=True):
        s = io.open(p, encoding='utf-8', errors='replace').read()
        s = re.sub(r'<!--.*?-->', '', s, flags=re.S)
        for b in re.findall(r'<TechInfo>(.*?)</TechInfo>', s, flags=re.S):
            t = re.search(r'<Type>(.*?)</Type>', b)
            if t and re.search(r'<bGlobal>1</bGlobal>', b):
                out.add(t.group(1))
    return out


def words(s):
    return len(s.split())


def main():
    bad = []
    spec = dict(('BUILDING_' + e['key'], e) for e in G.SPEC)
    # 1. plan rows
    for r in read_tsv(os.path.join(R14, 'plan', 'thread_buildings_r14.tsv')):
        if r['thread'] != G.BATCH:
            continue
        t = r['type']
        if t in CHANGED:
            new, why = CHANGED[t]
            if new not in spec:
                bad.append('plan row %s: replacement %s missing' % (t, new))
            print('CHANGED  %s -> %s (%s)' % (t, new, why))
            continue
        if t not in spec:
            bad.append('plan row %s missing' % t)
            continue
        e = spec[t]
        want = REHOMED.get(t, r['tech'])
        if e['tech'] != want:
            bad.append('%s on %s, plan %s' % (t, e['tech'], want))
        if want != r['tech']:
            print('REHOMED  %s: plan %s -> %s' % (t, r['tech'], want))
        if {'REG': 'REG', 'WW': 'WW', 'NW': 'NW'}[r['kind']] != e['kind']:
            bad.append('%s kind %s, plan %s' % (t, e['kind'], r['kind']))
        if e['name'] != r['name']:
            print('NAME     %s: plan "%s" -> "%s"' % (t, r['name'], e['name']))
    plan_techs = set(t for t, p in G.PLAN.items() if p['thread'] == G.BATCH)
    if plan_techs != set(G.TECHS):
        bad.append('tech texts %s vs plan %s' % (sorted(G.TECHS), sorted(plan_techs)))
    # 2. homes
    glob_t = global_techs()
    R = C.refs()
    for t, e in spec.items():
        info = C.tech_info(e['tech'])
        if info is None:
            bad.append('%s: unknown tech %s' % (t, e['tech']))
            continue
        col = info[0]
        if e['tech'] in R['techs'] and not R['techs'][e['tech']].get('enabled', True):
            bad.append('%s: disabled tech' % t)
        if e['tech'] in glob_t:
            bad.append('%s: bGlobal tech %s' % (t, e['tech']))
        if col is None or col < 40:
            bad.append('%s: column %s before 40' % (t, col))
    # 3. texts
    for t in G.ORDER:
        adv, fl, eff, qs, pedia, quote, strat, icon = G.TECHS[t]
        n = words(pedia)
        if not 120 <= n <= 200:
            bad.append('%s pedia %d words' % (t, n))
        if len(quote) > 220 or not re.match(r'^".+" - [A-Z]', quote):
            bad.append('%s quote form / length %d' % (t, len(quote)))
        if re.search(r'\d', strat):
            bad.append('%s strategy has digits' % t)
        print('tech %-40s pedia %3d words, quote %3d chars' % (t, n, len(quote)))
    for t, e in spec.items():
        n = words(e['pedia'])
        lo, hi = (60, 110) if G.is_space(e) else (90, 160)
        if not lo <= n <= hi:
            bad.append('%s pedia %d words (%d-%d)' % (t, n, lo, hi))
        if re.search(r'\d', e['strategy']):
            bad.append('%s strategy has digits' % t)
        if ':' in e['name']:
            bad.append('%s colon in name' % t)
        print('bldg %-46s pedia %3d words' % (t, n))
    for s in [x for e in G.SPEC for x in (e['name'], e['pedia'], e['strategy'], e['icon'], e.get('splash') or '')] + \
             [x for v in G.TECHS.values() for x in v]:
        try:
            s.encode('ascii')
        except UnicodeError:
            bad.append('non-ASCII: %s' % s[:60])
        if '%' in s:
            bad.append('percent sign: %s' % s[:60])
    # 4. chains and capstone
    for t, e in spec.items():
        for r in e.get('repl', []):
            if r not in spec:
                bad.append('%s replaced by %s outside the batch' % (t, r))
            elif C.tech_info(spec[r]['tech'])[0] < C.tech_info(e['tech'])[0]:
                bad.append('%s replaced by an EARLIER building %s' % (t, r))
    replaced = set(t for t, e in spec.items() if e.get('repl'))
    for t, e in spec.items():
        for tag, v in e['gates']:
            if tag == 'PrereqAmountBuildings':
                for _, kids in v[1]:
                    if kids[0][1] in replaced:
                        bad.append('%s: capstone needs %s, which is replaced' % (t, kids[0][1]))
    for b in bad:
        print('BAD ' + b)
    print('verify_%s: %d problem(s)' % (G.BATCH.lower(), len(bad)))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
