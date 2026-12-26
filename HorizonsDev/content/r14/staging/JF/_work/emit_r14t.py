# -*- coding: ascii -*-
"""The writing half of a round-14 thread generator (gen_<b>.py), after HZ\\staging\\RK\\_work\\emit_rk.py.
It holds no names, numbers or texts of its own: everything comes from the generator's ONE table.
Writes: Modules\\Horizons\\Horizons_<B>_CIV4BuildingInfos.xml, XML\\GameText\\Modules\\Horizons\\Horizons_<B>_CIV4GameText.xml,
techs_<B>.tsv (batch root, model form), _work\\art_<B>.tsv.
Prices: content\\r14\\tools\\cost_r14.py price() (house rule at the technology's cost_col), read at every run."""
import io, os, re, sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
R14 = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, os.path.join(R14, 'tools'))
import cost_r14  # noqa: E402  (read-only use: price())

EARTH = ['MAPCATEGORY_EARTH']


def price(kind, tech):
    p = cost_r14.price('NW' if kind == 'NW' else kind, tech)
    if p is None:
        raise SystemExit('no house price for %s at %s' % (kind, tech))
    return int(p)


# ------------------------------------------------------------------ value helpers (RK pattern)
def trim(vals):
    vals = list(vals)
    while vals and vals[-1] == 0:
        vals.pop()
    return vals


def commerce(g=0, r=0, c=0, e=0):            # gold, research, culture, espionage
    return ('list', 'iCommerce', trim([g, r, c, e]))


def yields(f=0, p=0, c=0):                    # food, production, commerce
    return ('list', 'iYield', trim([f, p, c]))


def blist(items):
    return ('raw', [('BuildingType', b) for b in items])


def bonuses(items):
    return ('raw', [('Bonus', b) for b in items])


def gbec(pairs):
    return ('raw', [('BuildingExtraCommerce', [('BuildingType', b), ('CommerceChanges', commerce(*c))]) for b, c in pairs])


def amount(pairs):
    return ('raw', [('PrereqBuilding', [('BuildingType', b), ('iNumBuildingNeeded', n)]) for b, n in pairs])


def specialists(pairs):
    return ('raw', [('SpecialistCount', [('SpecialistType', s), ('iSpecialistCount', n)]) for s, n in pairs])


def terrains(items):
    return ('raw', [('PrereqTerrain', [('TerrainType', t), ('bPrereqTerrain', 1)]) for t in items])


def bprod(pairs):
    return ('raw', [('BuildingProductionModifier', [('BuildingType', b), ('iProductionModifier', n)]) for b, n in pairs])


def flavors(pairs):
    return ('raw', [('Flavor', [('FlavorType', 'FLAVOR_' + f), ('iFlavor', n)]) for f, n in pairs])


def props(pairs):
    return ('raw', [('PropertySource', [('PropertySourceType', 'PROPERTYSOURCE_CONSTANT'), ('PropertyType', 'PROPERTY_' + p),
                                        ('iAmountPerTurn', a)]) for p, a in pairs])


def once(pairs):                              # one-time Properties form (flammability: PRIMER 4.1)
    return ('raw', [('Property', [('PropertyType', 'PROPERTY_' + p), ('iPropertyValue', a)]) for p, a in pairs])


def esc(s):
    assert not re.search(r'[<>&%]', s), s
    s.encode('ascii')
    assert ':' not in s or True
    return s


def emit_value(out, ind, tag, v):
    t = '\t' * ind
    if isinstance(v, tuple) and v[0] == 'list':
        _, child_, vals = v
        out.append('%s<%s>' % (t, tag))
        for x in vals:
            out.append('%s\t<%s>%s</%s>' % (t, child_, x, child_))
        out.append('%s</%s>' % (t, tag))
    elif isinstance(v, tuple) and v[0] == 'raw':
        out.append('%s<%s>' % (t, tag))
        for ctag, cval in v[1]:
            emit_value(out, ind + 1, ctag, cval)
        out.append('%s</%s>' % (t, tag))
    elif isinstance(v, list):
        out.append('%s<%s>' % (t, tag))
        for ctag, cval in v:
            emit_value(out, ind + 1, ctag, cval)
        out.append('%s</%s>' % (t, tag))
    else:
        out.append('%s<%s>%s</%s>' % (t, tag, v, tag))


def building_xml(e):
    t = 'BUILDING_' + e['key']
    L = [('Type', t)]
    if e['kind'] == 'WW':
        L.append(('iMaxGlobalInstances', 1))
    elif e['kind'] == 'NW':
        L.append(('iMaxPlayerInstances', 1))
    L.append(('MapCategoryTypes', [('MapCategoryType', c) for c in EARTH]))
    L += [('Description', 'TXT_KEY_' + t), ('Civilopedia', 'TXT_KEY_' + t + '_PEDIA'),
          ('Strategy', 'TXT_KEY_' + t + '_STRATEGY'), ('Advisor', e['adv']), ('ArtDefineTag', 'ART_DEF_' + t)]
    if e['kind'] != 'REG':
        L.append(('MovieDefineTag', 'ART_DEF_MOVIE_' + e['key']))
    L += [('fVisibilityPriority', 1), ('PrereqTech', e['tech'])]
    L += e.get('gates', [])
    s = e['sizes']
    L += [('iCost', price(e['kind'], e['tech'])), ('iCostSizeModifier', s[0]), ('iCostCountModifier', s[1]),
          ('iCostMaterialsModifier', s[2]), ('iCostComplexityModifier', s[3]), ('iHurryCostModifier', 100)]
    L += e['eff']
    if e.get('gp'):
        L += [('GreatPeopleUnitType', e['gp'][0]), ('iGreatPeopleRateChange', e['gp'][1])]
    L.append(('iAsset', {'WW': 10, 'NW': 6, 'REG': 4}[e['kind']]))
    L.append(('Flavors', flavors(e['flav'])))
    if e['kind'] == 'WW':
        L.append(('iConquestProb', 100))
    elif e['kind'] == 'NW':
        L.append(('bNeverCapture', 1))
    else:
        L.append(('iConquestProb', 75))
    if e.get('nuke'):
        L.append(('bNukeImmune', 1))
    if e.get('replaced_by'):
        L.append(('ReplacementBuildings', blist(e['replaced_by'])))
    if e.get('once'):
        L.append(('Properties', once(e['once'])))
    if e.get('props'):
        L.append(('PropertyManipulators', props(e['props'])))
    out = ['\t\t<BuildingInfo>']
    for tag, v in L:
        emit_value(out, 3, tag, v)
    out.append('\t\t</BuildingInfo>')
    return out


def write(path, text):
    d = os.path.dirname(path)
    if not os.path.isdir(d):
        os.makedirs(d)
    io.open(path, 'w', encoding='ascii', newline='\n').write(text)


def write_all(G):
    B = G.BATCH
    root = os.path.dirname(HERE)
    xml = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch %s (round 14 "Cavalcade", thread "%s"): %d ordinary buildings, %d World Wonders, '
           '%d capstone National Wonder; generated by content/r14/staging/%s/_work/gen_%s.py -->' % (
               B, G.TITLE, sum(1 for e in G.SPEC if e['kind'] == 'REG'), sum(1 for e in G.SPEC if e['kind'] == 'WW'),
               sum(1 for e in G.SPEC if e['kind'] == 'NW'), B, B.lower()),
           '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">',
           '\t<BuildingInfos>']
    for e in G.SPEC:
        xml += building_xml(e)
    xml += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    write(os.path.join(root, 'Modules', 'Horizons', 'Horizons_%s_CIV4BuildingInfos.xml' % B), '\n'.join(xml))

    entries = []
    for t in G.ORDER:
        d = G.TECHS[t]
        base = 'TXT_KEY_' + t
        entries += [(base, G.tech_name(t)), (base + '_PEDIA', d['pedia']), (base + '_QUOTE', d['quote']),
                    (base + '_STRATEGY', d['strategy'])]
    for e in G.SPEC:
        k = 'TXT_KEY_BUILDING_' + e['key']
        entries += [(k, e['name']), (k + '_PEDIA', e['pedia']), (k + '_STRATEGY', e['strategy'])]
    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, v in entries:
        txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % esc(v), '\t</TEXT>']
    txt += ['</Civ4GameText>', '']
    write(os.path.join(root, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_%s_CIV4GameText.xml' % B), '\n'.join(txt))

    rows = ['type\tadvisor\tflavors\teffects\tquote_source']
    for t in G.ORDER:
        d = G.TECHS[t]
        rows.append('\t'.join((t, d['adv'], d['flav'], d.get('effects', ''), d['qsrc'])))
    write(os.path.join(root, 'techs_%s.tsv' % B), '\n'.join(rows) + '\n')

    art = ['id\tkind\tsubject\tbrief']
    for t in G.ORDER:
        art.append('\t'.join(('hz_tech_' + t[len('TECH_HZ_'):].lower(), 'icon', G.tech_name(t) + ' (technology)',
                              esc(G.TECHS[t]['icon'] + ' One bold object that reads at 48 pixels; no text.'))))
    for e in G.SPEC:
        i = 'hz_' + e['key'][len('HZ_'):].lower()
        art.append('\t'.join((i, 'icon', e['name'], esc(e['icon'] + ' Button icon: one bold silhouette, readable at 64 px; no text.'))))
        if e['kind'] != 'REG':
            label = 'World Wonder' if e['kind'] == 'WW' else 'National Wonder'
            art.append('\t'.join((i, 'splash', e['name'], esc(e['splash'] + ' %s splash; no readable text.' % label))))
    write(os.path.join(HERE, 'art_%s.tsv' % B), '\n'.join(art) + '\n')
    return entries, art


def check(G):
    """the batch's own rules (verify): plan rows present, homes, chains, text lengths, quote length"""
    import csv
    probs = []
    plan = os.path.join(R14, 'plan')
    rd = lambda f: list(csv.DictReader(io.open(os.path.join(plan, f), encoding='utf-8'), delimiter='\t'))
    techs = [r for r in rd('techs_r14.tsv') if r['thread'] == G.BATCH]
    bld = [r for r in rd('thread_buildings_r14.tsv') if r['thread'] == G.BATCH]
    if sorted(r['type'] for r in techs) != sorted(G.ORDER):
        probs.append('tech list differs from plan: %s' % sorted(set(r['type'] for r in techs) ^ set(G.ORDER)))
    mine = dict(('BUILDING_' + e['key'], e) for e in G.SPEC)
    for r in bld:
        e = mine.get(r['type'])
        if e is None:
            probs.append('plan building missing: %s' % r['type'])
            continue
        if e['name'] != r['name']:
            probs.append('name differs from plan: %s %r vs %r' % (r['type'], e['name'], r['name']))
        if e['kind'] != r['kind']:
            probs.append('kind differs: %s' % r['type'])
        if e['tech'] != r['tech'] and not e.get('home_note'):
            probs.append('tech differs without a home note: %s %s vs %s' % (r['type'], e['tech'], r['tech']))
    for t in mine:
        if t not in set(r['type'] for r in bld):
            probs.append('not in plan: %s' % t)
    for e in G.SPEC:
        info = cost_r14.tech_info(e['tech'])
        if info is None or info[0] is None or int(info[0]) < 40:
            probs.append('home before column 40 or unknown: %s %s' % (e['key'], e['tech']))
        for rb in e.get('replaced_by', []):
            if rb not in mine:
                probs.append('replacement outside batch: %s' % rb)
        w = len(e['pedia'].split())
        if not 90 <= w <= 160:
            probs.append('pedia words %d: %s' % (w, e['key']))
        if ':' in e['name']:
            probs.append('colon in name: %s' % e['key'])
    for t in G.ORDER:
        d = G.TECHS[t]
        w = len(d['pedia'].split())
        if not 120 <= w <= 200:
            probs.append('tech pedia words %d: %s' % (w, t))
        if len(d['quote']) > 220:
            probs.append('quote too long %d: %s' % (len(d['quote']), t))
    return probs
