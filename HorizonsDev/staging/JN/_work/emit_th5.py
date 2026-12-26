# -*- coding: ascii -*-
"""The writing half of the round-14 thread generators of r14-th5 (gen_je.py, gen_jn.py, gen_ju.py; one identical copy
in each batch's _work). Shape from the round-11 model batch HZ\\staging\\RK (_work\\emit_rk.py); prices from
content\\r14\\tools\\cost_r14.py; wonder / capstone strength from tools\\wonder_rebalance.py value() through cost_r14.
It holds no names, numbers or texts of its own: everything comes from the generator's table (module G).

G must define: BATCH, OUT (batch folder), TITLE, ORDER (tech Types), TECHS {type: dict(adv, flav, eff, qsrc, pedia,
quote, strat, icon)}, SPEC (list of building dicts, see B() below), EARTH."""
import io, os, re, sys
import xml.etree.ElementTree as ET

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
R14 = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(R14, 'tools'))
import cost_r14 as C  # noqa: E402  (read-only: prices, tech facts, era targets, value model)
W = C.W
KIND_MULT = {'REG': 'REG', 'NW': 'NW', 'WW': 'WW'}


# ------------------------------------------------------------------ value helpers for the table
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


def gbec(pairs):
    return ('raw', [('BuildingExtraCommerce', [('BuildingType', b), ('CommerceChanges', commerce(*c))]) for b, c in pairs])


def amount(pairs):
    return ('raw', [('PrereqBuilding', [('BuildingType', b), ('iNumBuildingNeeded', n)]) for b, n in pairs])


def specialists(pairs):
    return ('raw', [('SpecialistCount', [('SpecialistType', s), ('iSpecialistCount', n)]) for s, n in pairs])


def flavors(pairs):
    return ('raw', [('Flavor', [('FlavorType', 'FLAVOR_' + f), ('iFlavor', n)]) for f, n in pairs])


def props(pairs):
    return ('raw', [('PropertySource', [('PropertySourceType', 'PROPERTYSOURCE_CONSTANT'), ('PropertyType', 'PROPERTY_' + p),
                                        ('iAmountPerTurn', a)]) for p, a in pairs])


def culture_doubling():
    return [('CommerceChangeDoubleTimes', commerce(0, 0, 1000))]


# ------------------------------------------------------------------ writing
def esc(s):
    assert not re.search(r'[<>&%]', s), s
    s.encode('ascii')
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


def price(e):
    p = C.price(KIND_MULT[e['kind']], e['tech'])
    if p is None:
        raise SystemExit('no price for %s (%s)' % (e['key'], e['tech']))
    return p


def building_xml(G, e):
    t = 'BUILDING_' + e['key']
    L = [('Type', t)]
    if e['kind'] == 'WW':
        L.append(('iMaxGlobalInstances', 1))
    elif e['kind'] == 'NW':
        L.append(('iMaxPlayerInstances', 1))
    L.append(('MapCategoryTypes', [('MapCategoryType', c) for c in e.get('cats', G.EARTH)]))
    L += [('Description', 'TXT_KEY_' + t), ('Civilopedia', 'TXT_KEY_' + t + '_PEDIA'),
          ('Strategy', 'TXT_KEY_' + t + '_STRATEGY'), ('Advisor', e['adv']), ('ArtDefineTag', 'ART_DEF_' + t)]
    if e['kind'] != 'REG':
        L.append(('MovieDefineTag', 'ART_DEF_MOVIE_' + e['key']))
    L += [('fVisibilityPriority', 1), ('PrereqTech', e['tech'])]
    L += e.get('gates', [])
    s = e['sizes']
    L += [('iCost', price(e)), ('iCostSizeModifier', s[0]), ('iCostCountModifier', s[1]),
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
    if e.get('props'):
        L.append(('PropertyManipulators', props(e['props'])))
    order = schema_order()
    miss = [tag for tag, v in L if tag not in order]
    if miss:
        raise SystemExit('%s: tags not in the BuildingInfo schema: %s' % (t, miss))
    # order: the model RK's (live core files do not follow the schema's sequence either - checked on
    # Regular_CIV4BuildingInfos.xml 2026-12-05); only membership in the BuildingInfo schema is enforced here
    out = ['\t\t<BuildingInfo>']
    for tag, v in L:
        emit_value(out, 3, tag, v)
    out.append('\t\t</BuildingInfo>')
    return out


_ORDER = []


def schema_order():
    if not _ORDER:
        _ORDER.extend(W.schema_order())
    return _ORDER


def write(path, text):
    d = os.path.dirname(path)
    if not os.path.isdir(d):
        os.makedirs(d)
    io.open(path, 'w', encoding='ascii', newline='\n').write(text)


def tech_name(t):
    p = C.hz_r14.load_tech_plan()[0].get(t)
    return p['name'] if p and p.get('name') else t


def text_entries(G):
    out = []
    for t in G.ORDER:
        d = G.TECHS[t]
        base = 'TXT_KEY_' + t
        out += [(base, tech_name(t)), (base + '_PEDIA', d['pedia']), (base + '_QUOTE', d['quote']),
                (base + '_STRATEGY', d['strat'])]
    for e in G.SPEC:
        k = 'TXT_KEY_BUILDING_' + e['key']
        out += [(k, e['name']), (k + '_PEDIA', e['pedia']), (k + '_STRATEGY', e['strategy'])]
    return out


def words(s):
    return len(s.split())


def strength(G, e, xml_lines):
    """(value, need, what) of a World Wonder or capstone, as cost_r14.py check judges it"""
    k = W.kids(ET.fromstring('\n'.join(xml_lines)))
    col, cc, era, src = C.tech_info(e['tech'])
    tg = C.targets()[era]
    v = W.value(k, W.era_index(era))[0]
    cost = price(e)
    if e['kind'] == 'WW':
        return v, tg * cost / 1000.0, 'WW %.2f x %d' % (tg, cost)
    inv = cost + sum(price(x) * n for x, n in e.get('wonder_prereqs', []))
    return v, C.CAP_FACTOR * tg * inv / 1000.0, 'capstone 1.5 x %.2f x %d' % (tg, inv)


def write_all(G):
    B = G.BATCH
    xml = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch %s (round 14 "Cavalcade", thread "%s"): %d ordinary buildings, %d World Wonders, '
           '%d National Wonder; generated by content/r14/staging/%s/_work/gen_%s.py -->' % (
               B, G.TITLE, sum(1 for e in G.SPEC if e['kind'] == 'REG'), sum(1 for e in G.SPEC if e['kind'] == 'WW'),
               sum(1 for e in G.SPEC if e['kind'] == 'NW'), B, B.lower()),
           '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">',
           '\t<BuildingInfos>']
    report = []
    for e in G.SPEC:
        bx = building_xml(G, e)
        xml += bx
        if e['kind'] != 'REG':
            v, need, what = strength(G, e, bx)
            report.append('  %-3s %-40s value %6.1f need %6.1f ratio %.2f (%s)%s' % (
                e['kind'], e['key'], v, need, v / need, what, '  WEAK' if v < need * 0.97 else (
                    '  STRONG' if e['kind'] == 'WW' and v > need * 1.6 else '')))
    xml += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    write(os.path.join(G.OUT, 'Modules', 'Horizons', 'Horizons_%s_CIV4BuildingInfos.xml' % B), '\n'.join(xml))

    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    entries = text_entries(G)
    for k, v in entries:
        txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % esc(v), '\t</TEXT>']
    txt += ['</Civ4GameText>', '']
    write(os.path.join(G.OUT, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_%s_CIV4GameText.xml' % B), '\n'.join(txt))

    rows = ['type\tadvisor\tflavors\teffects\tquote_source']
    for t in G.ORDER:
        d = G.TECHS[t]
        rows.append('\t'.join((t, d['adv'], d['flav'], d['eff'], d['qsrc'])))
    write(os.path.join(G.OUT, 'techs_%s.tsv' % B), '\n'.join(rows) + '\n')

    art = ['id\tkind\tsubject\tbrief']
    for t in G.ORDER:
        art.append('\t'.join(('hz_tech_' + t[len('TECH_HZ_'):].lower(), 'icon', tech_name(t) + ' (technology)',
                              esc(G.TECHS[t]['icon'] + ' One bold object that reads at 48 pixels; no text.'))))
    for e in G.SPEC:
        i = 'hz_' + e['key'][len('HZ_'):].lower()
        art.append('\t'.join((i, 'icon', e['name'], esc(e['icon'] + ' Button icon: one bold silhouette, readable at 64 px; no text.'))))
        if e['kind'] != 'REG':
            label = 'World Wonder' if e['kind'] == 'WW' else 'National Wonder'
            art.append('\t'.join((i, 'splash', e['name'], esc(e['splash'] + ' %s splash; no readable text.' % label))))
    write(os.path.join(G.OUT, '_work', 'art_%s.tsv' % B), '\n'.join(art) + '\n')

    # table of what was made (for the notes) + word counts
    tab = ['| Type | name | kind | technology | iCost | effect |', '|---|---|---|---|---|---|']
    for e in G.SPEC:
        tab.append('| BUILDING_%s | %s | %s | %s | %d | %s |' % (e['key'], e['name'], e['kind'], e['tech'], price(e),
                                                             e['summary']))
    write(os.path.join(G.OUT, '_work', 'table_%s.md' % B.lower()), '\n'.join(tab) + '\n')
    warn = []
    for t in G.ORDER:
        n = words(G.TECHS[t]['pedia'])
        if not 120 <= n <= 200:
            warn.append('WORDS tech %s pedia %d' % (t, n))
        if len(G.TECHS[t]['quote']) > 220:
            warn.append('QUOTE tech %s %d chars' % (t, len(G.TECHS[t]['quote'])))
    for e in G.SPEC:
        n = words(e['pedia'])
        if not 90 <= n <= 160:
            warn.append('WORDS %s pedia %d' % (e['key'], n))
        if re.search(r'\d', e['strategy']):
            warn.append('DIGIT in strategy of %s' % e['key'])
        if ':' in e['name']:
            warn.append('COLON in name of %s' % e['key'])
    return entries, art, report, warn


def main(G):
    want = set(t for t, p in C.hz_r14.load_tech_plan()[0].items() if p.get('thread') == G.BATCH) \
        if 'thread' in next(iter(C.hz_r14.load_tech_plan()[0].values())) else set(G.ORDER)
    miss = sorted(want ^ set(G.ORDER))
    if miss:
        print('TECHS NOT MATCHING THE PLAN: %s' % miss)
    entries, art, report, warn = write_all(G)
    print('written %s: %d buildings, %d text entries, %d art rows' % (G.BATCH, len(G.SPEC), len(entries), len(art) - 1))
    for e in G.SPEC:
        print('  %-3s %-40s %-32s %6d  %s' % (e['kind'], e['key'], e['tech'], price(e), e['summary'][:90]))
    print('strength:')
    for r in report:
        print(r)
    for w in warn:
        print(w)
