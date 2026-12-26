# -*- coding: utf-8 -*-
"""Balance update (2026-11-18) for the Horizons catalogue: data['balance'] for the page's Balance tab.

    python build_balance.py          run after build_data.py (it adds one key to data.json), before assemble_page.py

Reads the frozen plans the balance tools wrote and installed (all verified in the engine on 2026-11-18):
    content\\balance\\wonder_plan.json + era_targets.tsv         200 World Wonders raised to the era's core median
    content\\balance\\capstones\\capstone_plan.json, capstones.tsv  15 capstones raised to 1.5 x what unlocks them
    content\\balance\\replace\\mapping.tsv                         our buildings that now obsolete into a replacement building
    Assets\\Modules\\Horizons\\zDepend_Horizons_XR_CIV4BuildingInfos.xml   the 118 rewritten replacement buildings (after)
    the core definitions of those 118 (before), the game's English texts for names
and the national-wonder cap (CIV4CultureLevelInfo.xml, every iMaxNationalWonders* -1). Stops on anything it cannot name.
"""
import glob, io, json, os, re, sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
DEV = os.path.dirname(HERE)
MOD = os.path.dirname(DEV)
A = os.path.join(MOD, 'Assets')
BAL = os.path.join(DEV, 'content', 'balance')
sys.path.insert(0, os.path.join(DEV, 'tools'))
import wonder_rebalance as W  # noqa: E402

ERA_NAME = {'C2C_ERA_PREHISTORIC': 'Prehistoric', 'C2C_ERA_ANCIENT': 'Ancient', 'C2C_ERA_CLASSICAL': 'Classical',
            'C2C_ERA_MEDIEVAL': 'Medieval', 'C2C_ERA_RENAISSANCE': 'Renaissance', 'C2C_ERA_INDUSTRIAL': 'Industrial',
            'C2C_ERA_ATOMIC': 'Atomic', 'C2C_ERA_INFORMATION': 'Information', 'C2C_ERA_NANOTECH': 'Nanotech',
            'C2C_ERA_TRANSHUMAN': 'Transhuman', 'C2C_ERA_GALACTIC': 'Stellar', 'C2C_ERA_COSMIC': 'Cosmic',
            'C2C_ERA_TRANSCENDENT': 'Transcendent'}
YN = ['food', 'production', 'commerce']
CN = ['gold', 'research', 'culture', 'espionage']
ARR = {'YieldChanges': (YN, '', ''), 'CommerceChanges': (CN, '', ''), 'YieldModifiers': (YN, '%', ''),
       'CommerceModifiers': (CN, '%', ''), 'GlobalYieldModifiers': (YN, '%', ' in all cities'),
       'GlobalCommerceModifiers': (CN, '%', ' in all cities')}
SCAL = {'iHappiness': ('happiness', ''), 'iHealth': ('health', ''), 'iGlobalHappiness': ('happiness in all cities', ''),
        'iGlobalHealth': ('health in all cities', ''), 'iAreaHappiness': ('happiness in the area', ''),
        'iAreaHealth': ('health in the area', ''), 'iGreatPeopleRateChange': ('great-person points', ''),
        'iGreatPeopleRateModifier': ('great-person rate', '%'),
        'iGlobalGreatPeopleRateModifier': ('great-person rate in all cities', '%'),
        'iFoodKept': ('food kept on growth', '%'), 'iTradeRoutes': ('trade routes', ''),
        'iGlobalTradeRoutes': ('trade routes in all cities', ''), 'iTradeRouteModifier': ('trade route yield', '%'),
        'iForeignTradeRouteModifier': ('foreign trade route yield', '%'),
        'iMilitaryProductionModifier': ('military production', '%'), 'iWorkerSpeedModifier': ('worker speed', '%')}


def die(m):
    raise SystemExit('build_balance: ' + m)


def texts():
    t = {}
    files = [p for p in glob.glob(os.path.join(A, '**', '*.xml'), recursive=True)
             if re.search(r'[\\/](Text|GameText)[\\/]', p)]
    for p in files:
        try:
            root = ET.parse(p).getroot()
        except ET.ParseError:
            continue
        for e in root.iter():
            if W.local(e.tag) != 'TEXT':
                continue
            tag, eng = None, None
            for c in e:
                n = W.local(c.tag)
                if n == 'Tag':
                    tag = (c.text or '').strip()
                elif n == 'English':
                    eng = (c.text or '').strip() or ''.join((x.text or '') for x in c if W.local(x.tag) == 'Text').strip()
            if tag and eng and tag not in t:
                t[tag] = eng
    return t


def sg(n, pct=''):
    return ('+' if n > 0 else '') + str(n) + pct


def changes(edits):
    """[[label, old, new], ...] per changed component, old/new as signed text ('' when 0)"""
    out = []
    for e in edits:
        tag, old, new = e['tag'], e['old'], e['new']
        if tag in ARR:
            names, pct, where = ARR[tag]
            old = list(old or []) + [0] * 4
            new = list(new or []) + [0] * 4
            for i, nm in enumerate(names):
                if old[i] != new[i]:
                    out.append([nm + where, sg(old[i], pct) if old[i] else '', sg(new[i], pct) if new[i] else ''])
        elif tag in SCAL:
            nm, pct = SCAL[tag]
            out.append([nm, sg(old, pct) if old else '', sg(new, pct) if new else ''])
        else:
            die('no label for the tag %s' % tag)
    return out


def merge_changes(first, second):
    """the wonder rebalance first, the capstone buff on top: one row per label, the original old and the final new"""
    rows = [list(r) for r in first]
    for lab, o, n in second:
        hit = [r for r in rows if r[0] == lab]
        if hit:
            hit[0][2] = n
        else:
            rows.append([lab, o, n])
    return rows


def stats(k):
    y = W.ints_of(k.get('YieldChanges')) + [0] * 3
    c = W.ints_of(k.get('CommerceChanges')) + [0] * 4
    return [W.num(k, 'iHappiness'), W.num(k, 'iHealth')] + y[:3] + c[:4]


def main():
    dpath = os.path.join(HERE, 'data.json')
    D = json.load(io.open(dpath, encoding='utf-8'))
    ours = {b['id']: b for b in D['buildings']}
    T = texts()
    tech_era, entries = W.load_game()

    def name(t):
        if t in entries:
            (rel, k), tech = W.effective(entries[t])
            d = W.text(k.get('Description'))
            if d in T:
                return re.sub(r'<[^>]+>', '', T[d])
        die('no name for %s' % t)

    def tech_name(t):
        for L in (entries,):
            pass
        return TECHN.get(t) or die('no name for the technology %s' % t)

    TECHN = {}
    for p in glob.glob(os.path.join(A, '**', '*TechInfos*.xml'), recursive=True):
        if not p.endswith('.xml'):
            continue
        for e in ET.parse(p).getroot().iter():
            if W.local(e.tag) == 'TechInfo':
                k = W.kids(e)
                ty, ds = W.text(k.get('Type')), W.text(k.get('Description'))
                if ty and ds in T:
                    TECHN[ty] = T[ds]

    def ref(t):
        return {'id': t, 'n': name(t), 'card': t in ours}

    # ---- era targets
    era_t = []
    for l in io.open(os.path.join(BAL, 'era_targets.tsv'), encoding='utf-8').read().splitlines()[1:]:
        p = l.split('\t')
        era_t.append([ERA_NAME[p[0]], round(float(p[2]), 2)])
    # ---- capstones
    capplan = json.load(io.open(os.path.join(BAL, 'capstones', 'capstone_plan.json'), encoding='utf-8'))
    capby = {p['type']: p for p in capplan}
    caprows = {}
    for l in io.open(os.path.join(BAL, 'capstones', 'capstones.tsv'), encoding='utf-8').read().splitlines()[1:]:
        p = l.split('\t')
        caprows[p[0]] = p
    # ---- wonders
    wplan = json.load(io.open(os.path.join(BAL, 'wonder_plan.json'), encoding='utf-8'))
    wby = {p['type']: p for p in wplan}
    wonders = []
    for p in wplan:
        ch = changes(p['edits'])
        v1 = p['v_after']
        if p['type'] in capby:
            ch = merge_changes(ch, changes(capby[p['type']]['edits']))
            v1 = capby[p['type']]['v_after']
        r = ref(p['type'])
        r.update(era=ERA_NAME[p['era']], cost=p['cost'], v0=p['v_before'], v1=v1, cap=p['type'] in capby, ch=ch)
        wonders.append(r)
    caps = []
    for p in capplan:
        row = caprows.get(p['type']) or die('capstone %s not in capstones.tsv' % p['type'])
        req = []
        for x in row[10].split(','):
            m = re.match(r'^(\w+?)(?:x(\d+))?$', x)
            req.append(dict(ref(m.group(1)), x=int(m.group(2) or 1)))
        ch = changes(p['edits'])
        if p['type'] in wby:
            ch = merge_changes(changes(wby[p['type']]['edits']), ch)
            v0 = wby[p['type']]['v_before']
        else:
            v0 = p['v_before']
        r = ref(p['type'])
        r.update(era=ERA_NAME[p['era']], inv=int(row[5]), v0=v0, target=p['target'], v1=p['v_after'], req=req, ch=ch)
        caps.append(r)
    above = [p[0] for t, p in caprows.items() if p[1] == 'ours' and t not in capby]
    core_caps = []   # the two the user named as the measure ("similar to Valley of Kings and Las Vegas Strip")
    for t in ('BUILDING_VALLEY_OF_THE_KINGS', 'BUILDING_LAS_VEGAS_STRIP'):
        p = caprows.get(t) or die('%s is no longer a capstone in capstones.tsv' % t)
        r = ref(t)
        r['n'] = re.sub(r'^Effect - ', '', r['n'])
        core_caps.append(dict(r, inv=int(p[5]), v=float(p[6]), per=float(p[7]), era=ERA_NAME['C2C_ERA_' + p[3]]))
    # ---- replacement chains
    mp = io.open(os.path.join(BAL, 'replace', 'mapping.tsv'), encoding='utf-8').read().splitlines()[1:]
    dec = {}
    by_target = {}
    for l in mp:
        p = l.split('\t')
        dec[p[1]] = dec.get(p[1], 0) + 1
        if p[1] == 'REPLACE':
            by_target.setdefault(p[2], []).append((p[0], p[3]))
    xr = os.path.join(A, 'Modules', 'Horizons', 'zDepend_Horizons_XR_CIV4BuildingInfos.xml')
    after = {}
    for e in ET.parse(xr).getroot().iter():
        if W.local(e.tag) == 'BuildingInfo':
            k = W.kids(e)
            after[W.text(k.get('Type'))] = k
    targets = []
    for t, k in after.items():
        core = [kk for rel, kk in entries[t] if '/Modules/Horizons/' not in rel]
        if not core:
            die('no core definition of %s' % t)
        mem = sorted(by_target.get(t, []), key=lambda x: name(x[0]))
        r = ref(t)
        r.update(before=stats(core[0]), after=stats(k),
                 ours=[dict(ref(x[0]), tech=tech_name(x[1]) if x[1] else '') for x in mem])
        targets.append(r)
    targets.sort(key=lambda r: (-len(r['ours']), r['n']))
    # ---- national wonder cap
    cl = os.path.join(A, 'XML', 'GameInfo', 'CIV4CultureLevelInfo.xml')
    caps_nw = set(re.findall(r'<iMaxNationalWonders(?:OCC)?>(-?\d+)<', io.open(cl, encoding='utf-8', errors='replace').read()))
    if caps_nw != {'-1'}:
        die('CIV4CultureLevelInfo.xml still has national-wonder caps %s' % caps_nw)
    D['balance'] = {
        'date': '18 November 2026',
        'eraTargets': era_t,
        'wonders': sorted(wonders, key=lambda r: (W.ERAS.index([k for k, v in ERA_NAME.items() if v == r['era']][0]), r['n'])),
        'caps': caps, 'capsAbove': len(above), 'coreCaps': core_caps, 'capFactor': 1.5,
        'chains': {'targets': targets, 'replace': dec.get('REPLACE', 0), 'keep': dec.get('KEEP', 0),
                   'existing': dec.get('EXISTING', 0)},
        'nwcap': len(re.findall(r'<iMaxNationalWonders', io.open(cl, encoding='utf-8', errors='replace').read())),
    }
    s = json.dumps(D, ensure_ascii=False, separators=(',', ':'))
    io.open(dpath, 'w', encoding='utf-8').write(s)
    b = D['balance']
    print('balance: %d wonders (%d of them on a card), %d capstones (+%d already above the line), %d replacement buildings '
          'absorbing %d of ours, %d culture-level caps removed; data.json %d bytes'
          % (len(b['wonders']), sum(1 for w in b['wonders'] if w['card']), len(caps), len(above), len(targets),
             sum(len(t['ours']) for t in targets), b['nwcap'], len(s.encode('utf-8'))))


if __name__ == '__main__':
    main()
