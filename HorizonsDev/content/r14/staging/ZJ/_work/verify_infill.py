# -*- coding: ascii -*-
"""Own verifier of the infill batches of r14-infill-a (ZI ZJ ZK ZN; one copy, used for all four).

    python verify_infill.py ZI [ZJ ZK ZN]

Per batch: every row of plan\\infill_r14.tsv with the batch's plan code is staged (by name, or under the new name
of the generator's RENAMED map, or its absence explained in DROPPED); every building's tech is the plan row's tech
(or a MOVED entry with a reason); every tech is LIVE, enabled, not bGlobal, at live column 40 or later; iCost = the
house price (cost_r14); Description / Civilopedia / Strategy keys exist in the batch's GameText; an art row per
building; PrereqInCityBuildings / PrereqOrBuildings / ObsoletesToBuilding name live or same-batch Types.
Read only. Exit 1 on any FAIL."""
import io, os, re, sys, importlib
import xml.etree.ElementTree as ET

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
R14 = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
HZ = os.path.dirname(os.path.dirname(R14))
sys.path.insert(0, os.path.join(R14, 'tools'))
sys.path.insert(0, os.path.join(HZ, 'survey'))
import cost_r14  # noqa: E402
import c2c_model as M  # noqa: E402

CODE = {'ZI': 'F1', 'ZJ': 'F2', 'ZK': 'F3', 'ZN': 'F6'}
NS = '{x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml}'


def plan_rows(code):
    L = io.open(os.path.join(R14, 'plan', 'infill_r14.tsv'), encoding='utf-8').read().splitlines()
    h = L[0].split('\t')
    return [dict(zip(h, l.split('\t'))) for l in L[1:] if l.strip() and l.split('\t')[0] == code]


def load_gen(b):
    d = os.path.join(R14, 'staging', b, '_work')
    sys.path.insert(0, d)
    try:
        return importlib.import_module('gen_' + b.lower())
    finally:
        sys.path.pop(0)


def staged_types(skip):
    """Types defined in OTHER staging batches (a cross-batch edge is allowed, but reported: install together)"""
    out = {}
    sd = os.path.join(R14, 'staging')
    for b in os.listdir(sd):
        f = os.path.join(sd, b, 'Modules', 'Horizons', 'Horizons_%s_CIV4BuildingInfos.xml' % b)
        if b != skip and os.path.isfile(f):
            for t in re.findall(r'<Type>(BUILDING_[A-Z0-9_]+)</Type>', io.open(f, encoding='utf-8').read()):
                out[t] = b
    return out


def main(batches):
    m = M.build()
    fails = 0
    for b in batches:
        G = load_gen(b)
        root = os.path.join(R14, 'staging', b)
        xml = ET.parse(os.path.join(root, 'Modules', 'Horizons', 'Horizons_%s_CIV4BuildingInfos.xml' % b)).getroot()
        ents = {}
        for e in xml.iter(NS + 'BuildingInfo'):
            ents[e.find(NS + 'Type').text] = e
        txt = io.open(os.path.join(root, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_%s_CIV4GameText.xml' % b),
                      encoding='ascii').read()
        keys = set(re.findall(r'<Tag>([^<]+)</Tag>', txt))
        art = io.open(os.path.join(root, '_work', 'art_%s.tsv' % b), encoding='ascii').read()
        renamed = getattr(G, 'RENAMED', {})
        moved = getattr(G, 'MOVED', {})
        dropped = getattr(G, 'DROPPED', {})
        by_name = dict((e['name'], e) for e in G.SPEC)
        out = []
        other = staged_types(b)

        def fail(msg):
            out.append('FAIL ' + msg)

        rows = plan_rows(CODE[b])
        for r in rows:
            n = renamed.get(r['name'], r['name'])
            if r['name'] in dropped:
                out.append('ok   %-32s dropped: %s' % (r['name'], dropped[r['name']]))
                continue
            e = by_name.get(n)
            if e is None:
                fail('plan row "%s" not staged' % r['name'])
                continue
            if e['tech'] != r['tech'] and e['key'] not in moved:
                fail('%s tech %s, plan %s (no MOVED reason)' % (e['key'], e['tech'], r['tech']))
        for e in G.SPEC:
            t = 'BUILDING_' + e['key']
            x = ents.get(t)
            if x is None:
                fail('%s not in the XML' % t)
                continue
            tech = x.find(NS + 'PrereqTech').text
            te = m.techs.get(tech)
            if te is None:
                fail('%s tech %s not live' % (t, tech))
                continue
            col = int(te.get('iGridX') or 0)
            if te.get('bDisable') == '1' or te.get('bGlobal') == '1' or col < 40:
                fail('%s tech %s: col %s disable %s global %s' % (t, tech, col, te.get('bDisable'), te.get('bGlobal')))
            price = cost_r14.price('REG', tech)
            if int(x.find(NS + 'iCost').text) != int(price):
                fail('%s iCost %s != house %s' % (t, x.find(NS + 'iCost').text, price))
            for k in ('', '_PEDIA', '_STRATEGY'):
                if 'TXT_KEY_' + t + k not in keys:
                    fail('%s text key %s missing' % (t, k))
            if ('hz_' + e['key'][3:].lower() + '\ticon') not in art:
                fail('%s art row missing' % t)
            for tag in ('PrereqInCityBuildings', 'PrereqOrBuildings', 'ReplacementBuildings'):
                el = x.find(NS + tag)
                for bt in ([] if el is None else [c.text for c in el]):
                    if bt in other:
                        out.append('NOTE %s %s names %s of batch %s: install together' % (t, tag, bt, other[bt]))
                    elif bt not in m.buildings and bt not in ents:
                        fail('%s %s names unknown %s' % (t, tag, bt))
            el = x.find(NS + 'ObsoletesToBuilding')
            if el is not None and el.text in other:
                out.append('NOTE %s ObsoletesToBuilding %s of batch %s: install together' % (t, el.text, other[el.text]))
            elif el is not None and el.text not in m.buildings:
                fail('%s ObsoletesToBuilding unknown %s' % (t, el.text))
            out.append('ok   %-40s %-38s col %3d  %5s' % (t, tech, col, price))
        nf = sum(1 for l in out if l.startswith('FAIL'))
        fails += nf
        print('== %s (%s): %d plan rows, %d buildings, %d FAIL' % (b, CODE[b], len(rows), len(G.SPEC), nf))
        for l in out:
            if l.startswith('FAIL') or l.startswith('NOTE') or '-v' in sys.argv:
                print('  ' + l)
        for k, v in sorted(renamed.items()):
            print('  renamed: "%s" -> "%s"' % (k, v))
        for k, v in sorted(moved.items()):
            print('  moved: %s -> %s' % (k, v))
    sys.exit(1 if fails else 0)


if __name__ == '__main__':
    main([a for a in sys.argv[1:] if not a.startswith('-')])
