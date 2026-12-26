# -*- coding: ascii -*-
"""Own verifier of r14-th5's thread batches (JE, JN, JU; one identical copy in each _work).

    python verify_th5.py <B>

Checks (AUTHOR_BRIEF_R14 "Checks"): every plan row of plan\\thread_buildings_r14.tsv and plan\\techs_r14.tsv for the
thread is present (buildings with the plan's Type, name, kind and technology; techs with their four texts and a row in
techs_<B>.tsv); every technology home (PrereqTech) is a round-14 planned or live tech at column 40 or later, not
bGlobal, not disabled; chains: every ReplacementBuildings target is a building of the batch, and every Prereq list
that names a replaced building also names its successors (a replaced building is inactive); the capstone names only
buildings that are never replaced; the capstone has bForceNoPrereqScaling 1 and no ObsoleteTech; no Help tag.
Exit 1 on a finding."""
import io, os, sys
import xml.etree.ElementTree as ET
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
R14 = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(R14, 'tools'))
import cost_r14 as C  # noqa: E402


def tsv(p):
    L = io.open(p, encoding='utf-8').read().splitlines()
    h = L[0].split('\t')
    return [dict(zip(h, x.split('\t'))) for x in L[1:] if x.strip()]


def loc(t):
    return t.split('}')[-1]


def main(b):
    out = os.path.join(R14, 'staging', b)
    bad = []
    plan_b = [r for r in tsv(os.path.join(R14, 'plan', 'thread_buildings_r14.tsv')) if r['thread'] == b]
    plan_t = [r for r in tsv(os.path.join(R14, 'plan', 'techs_r14.tsv')) if r['thread'] == b]
    root = ET.parse(os.path.join(out, 'Modules', 'Horizons', 'Horizons_%s_CIV4BuildingInfos.xml' % b)).getroot()
    txt = ET.parse(os.path.join(out, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_%s_CIV4GameText.xml' % b)).getroot()
    texts = {}
    for t in txt.iter():
        if loc(t.tag) == 'TEXT':
            k = {loc(c.tag): (c.text or '') for c in t}
            texts[k.get('Tag')] = k.get('English')
    bl = {}
    for e in root.iter():
        if loc(e.tag) == 'BuildingInfo':
            bl[e.find('{*}Type').text if e.find('{*}Type') is not None else
               [c for c in e if loc(c.tag) == 'Type'][0].text] = e

    def kids(e):
        return {loc(c.tag): c for c in e}

    def lst(e, tag):
        k = kids(e).get(tag)
        if k is None:
            return []
        return [x.text for x in k.iter() if loc(x.tag) == 'BuildingType']
    # plan rows present
    for r in plan_b:
        e = bl.get(r['type'])
        if e is None:
            bad.append('MISSING plan building %s %s' % (r['type'], r['name']))
            continue
        k = kids(e)
        if k['PrereqTech'].text != r['tech']:
            bad.append('TECH %s: %s, plan %s' % (r['type'], k['PrereqTech'].text, r['tech']))
        kind = 'WW' if 'iMaxGlobalInstances' in k else ('NW' if 'iMaxPlayerInstances' in k else 'REG')
        if kind != r['kind']:
            bad.append('KIND %s: %s, plan %s' % (r['type'], kind, r['kind']))
        if texts.get('TXT_KEY_' + r['type']) != r['name']:
            bad.append('NAME %s: %r, plan %r' % (r['type'], texts.get('TXT_KEY_' + r['type']), r['name']))
        if 'Help' in k:
            bad.append('HELP tag on %s' % r['type'])
    extra = set(bl) - set(r['type'] for r in plan_b)
    if extra:
        bad.append('NOT IN PLAN: %s' % sorted(extra))
    trows = set(r['type'] for r in tsv(os.path.join(out, 'techs_%s.tsv' % b)))
    for r in plan_t:
        for suf in ('', '_PEDIA', '_QUOTE', '_STRATEGY'):
            if not texts.get('TXT_KEY_' + r['type'] + suf):
                bad.append('TECH TEXT missing %s%s' % (r['type'], suf))
        if texts.get('TXT_KEY_' + r['type']) != r['name']:
            bad.append('TECH NAME %s' % r['type'])
        if r['type'] not in trows:
            bad.append('techs_%s.tsv lacks %s' % (b, r['type']))
    # homes
    R = C.refs()
    for t, e in bl.items():
        tech = kids(e)['PrereqTech'].text
        info = C.tech_info(tech)
        if info is None or info[0] is None or int(info[0]) < 40:
            bad.append('HOME %s on %s: %s' % (t, tech, info))
        rec = R['techs'].get(tech)
        if rec is not None and (not rec.get('enabled', True) or rec.get('global')):
            bad.append('HOME %s on a disabled / bGlobal tech %s' % (t, tech))
    # chains
    succ = {}
    for t, e in bl.items():
        for s in lst(e, 'ReplacementBuildings'):
            if s not in bl:
                bad.append('REPLACEMENT %s -> %s is not a building of %s' % (t, s, b))
            succ.setdefault(t, []).append(s)

    def closure(t):
        out, todo = set(), list(succ.get(t, []))
        while todo:
            x = todo.pop()
            if x not in out:
                out.add(x)
                todo += succ.get(x, [])
        return out
    for t, e in bl.items():
        for tag in ('PrereqOrBuildings', 'PrereqInCityBuildings'):
            names = lst(e, tag)
            for n in names:
                if n in succ:
                    if tag == 'PrereqInCityBuildings':
                        bad.append('CHAIN %s: PrereqInCityBuildings names replaced %s' % (t, n))
                    elif t not in closure(n):
                        missing = closure(n) - set(names)
                        if missing:
                            bad.append('CHAIN %s: %s names %s but not its successors %s' % (t, tag, n, sorted(missing)))
        k = kids(e)
        if t.startswith('BUILDING_HZ_CAPSTONE_'):
            for n in lst(e, 'PrereqAmountBuildings'):
                if n in succ:
                    bad.append('CAPSTONE %s needs %s, which is replaced' % (t, n))
            if 'bForceNoPrereqScaling' not in k or k['bForceNoPrereqScaling'].text != '1':
                bad.append('CAPSTONE %s lacks bForceNoPrereqScaling' % t)
            if 'ObsoleteTech' in k:
                bad.append('CAPSTONE %s has ObsoleteTech' % t)
    for x in bad:
        print(x)
    print('%s: %d buildings, %d techs checked; %d finding(s)' % (b, len(bl), len(plan_t), len(bad)))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1]))
