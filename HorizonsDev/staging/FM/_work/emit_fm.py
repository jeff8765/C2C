# -*- coding: ascii -*-
"""The writing half of batch FM (round 17 "Mosaic", Medieval). Holds no names, numbers or texts: the XML, the
GameText and the art table are written from gen_fm.py's ONE table.

Shape: ordinary buildings as HZ\\staging\\ZI\\_work\\emit_infill.py (round 14 infill), World Wonders as
HZ\\staging\\ZP\\_work\\wlib_r14w.py (cost ratings 2/0/1/2, iAsset 10, iConquestProb 100, bNukeImmune, culture
CommerceChangeDoubleTimes 1000, MovieDefineTag), National Wonders as the live pack NW BUILDING_HZ_HANLIN_ACADEMY
(HZ\\staging\\PC: iMaxPlayerInstances 1, ratings 1/0/0/2, iAsset 6, bNeverCapture, MovieDefineTag). Tags are sorted
into the order of the BuildingInfo schema (wonder_rebalance.schema_order(), read only). Prices: content\\r17\\tools\\
cost_r17.py (house rule at the technology's cost column; REG x1, NW x2, WW x6), read at every run.
"""
import io
import os
import re
import sys

sys.dont_write_bytecode = True
WORK = os.path.dirname(os.path.abspath(__file__))
R17 = os.path.normpath(os.path.join(WORK, '..', '..', '..'))
sys.path.insert(0, os.path.join(R17, 'tools'))
import cost_r17 as C  # noqa: E402  (read only)
import wonder_rebalance as WR  # noqa: E402  (read only, on the path through cost_r17)

EARTH = ['MAPCATEGORY_EARTH']
KIND_PRICE = {'ORD': 'REG', 'NW': 'NW', 'WW': 'WW'}


# ------------------------------------------------------------------ value helpers (round 14 pattern)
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


def specialists(pairs):
    return ('raw', [('SpecialistCount', [('SpecialistType', s), ('iSpecialistCount', n)]) for s, n in pairs])


def ucombat_xp(pairs):
    return ('raw', [('UnitCombatFreeExperience', [('UnitCombatType', u), ('iExperience', n)]) for u, n in pairs])


def ucombat_prod(pairs):
    return ('raw', [('UnitCombatProdModifier', [('UnitCombatProd', u), ('iUnitCombatProdModifier', n)])
                    for u, n in pairs])


def domain_prod(pairs):
    return ('raw', [('DomainProductionModifier', [('DomainType', d), ('iProductionModifier', n)]) for d, n in pairs])


def domain_xp(pairs):
    return ('raw', [('DomainFreeExperience', [('DomainType', d), ('iExperience', n)]) for d, n in pairs])


def heal(pairs):
    return ('raw', [('HealUnitCombatType', [('UnitCombatType', u), ('iHeal', n)]) for u, n in pairs])


def bonus_ymod(pairs):                         # + percent of the CITY's yield while it has the bonus
    return ('raw', [('BonusYieldModifier', [('BonusType', b), ('YieldModifiers', yields(*y))]) for b, y in pairs])


def gbe(pairs):                                # GlobalBuildingExtraCommerces: every such building of the owner
    return ('raw', [('BuildingExtraCommerce', [('BuildingType', b), ('CommerceChanges', commerce(*c))])
                    for b, c in pairs])


def bld_prod(pairs):                           # BuildingProductionModifiers (this city)
    return ('raw', [('BuildingProductionModifier', [('BuildingType', b), ('iProductionModifier', n)])
                    for b, n in pairs])


def flavors(pairs):
    return ('raw', [('Flavor', [('FlavorType', 'FLAVOR_' + f), ('iFlavor', n)]) for f, n in pairs])


def props(pairs):
    return ('raw', [('PropertySource', [('PropertySourceType', 'PROPERTYSOURCE_CONSTANT'), ('PropertyType', 'PROPERTY_' + p),
                                        ('iAmountPerTurn', a)]) for p, a in pairs])


def oneprops(pairs):                           # one-time Properties form (flammability, PRIMER 4.1)
    return ('raw', [('Property', [('PropertyType', 'PROPERTY_' + p), ('iPropertyValue', a)]) for p, a in pairs])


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
    p = C.price(KIND_PRICE[e['kind']], e['tech'])
    if p is None:
        raise SystemExit('no price for %s (%s)' % (e['key'], e['tech']))
    return int(p)


_ORDER = []


def order():
    if not _ORDER:
        _ORDER.extend(WR.schema_order())
    return _ORDER


def building_xml(e):
    t = 'BUILDING_' + e['key']
    k = e['kind']
    L = []
    if k == 'WW':
        L.append(('iMaxGlobalInstances', 1))
    if k == 'NW':
        L.append(('iMaxPlayerInstances', 1))
    L += [('MapCategoryTypes', [('MapCategoryType', c) for c in EARTH]),
          ('Description', 'TXT_KEY_' + t), ('Civilopedia', 'TXT_KEY_' + t + '_PEDIA'),
          ('Strategy', 'TXT_KEY_' + t + '_STRATEGY'), ('Advisor', e['adv']), ('ArtDefineTag', 'ART_DEF_' + t)]
    if k != 'ORD':
        L.append(('MovieDefineTag', 'ART_DEF_MOVIE_' + e['key']))
    L += [('fVisibilityPriority', 1), ('PrereqTech', e['tech'])]
    obs = e.get('obs')
    if obs:
        L.append(('ObsoleteTech', obs[0]))
    L += e['gates']
    sizes = {'ORD': e['sizes'], 'NW': (1, 0, 0, 2), 'WW': (2, 0, 1, 2)}[k]
    L += [('iCost', price(e)), ('iCostSizeModifier', sizes[0]), ('iCostCountModifier', sizes[1]),
          ('iCostMaterialsModifier', sizes[2]), ('iCostComplexityModifier', sizes[3]), ('iHurryCostModifier', 100)]
    L += e['eff']
    if k == 'WW':
        cc = dict(e['eff']).get('CommerceChanges')
        if cc and len(cc[2]) > 2 and cc[2][2] > 0:
            L.append(('CommerceChangeDoubleTimes', ('list', 'iCommerce', [0, 0, 1000])))
    if e.get('gp'):
        L += [('GreatPeopleUnitType', e['gp'][0]), ('iGreatPeopleRateChange', e['gp'][1])]
    if obs:
        if obs[1]:
            L.append(('ObsoletesToBuilding', obs[1]))
        if obs[2]:
            L.append(('ReplacementBuildings', blist(obs[2])))
    L.append(('iAsset', {'ORD': 4, 'NW': 6, 'WW': 10}[k]))
    L.append(('Flavors', flavors(e['flav'])))
    if k != 'NW':
        L.append(('iConquestProb', {'ORD': 75, 'WW': 100}[k]))
    if k == 'NW':
        L.append(('bNeverCapture', 1))
    if k == 'WW':
        L.append(('bNukeImmune', 1))
    if e.get('once'):
        L.append(('Properties', oneprops(e['once'])))
    if e.get('props'):
        L.append(('PropertyManipulators', props(e['props'])))
    tags = [x[0] for x in L]
    assert len(tags) == len(set(tags)), (e['key'], tags)
    O = order()
    miss = [g for g in tags if g not in O and g != 'Type']
    assert not miss, (e['key'], miss)
    L.sort(key=lambda x: O.index(x[0]))
    out = ['\t\t<BuildingInfo>', '\t\t\t<Type>%s</Type>' % t]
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
    B, root, spec = G.BATCH, G.ROOT, G.SPEC
    keys = [e['key'] for e in spec]
    assert len(keys) == len(set(keys)), 'duplicate key'
    xml = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch %s (round 17 "Mosaic", Medieval): %d buildings and wonders on thin technologies; '
           'generated by content/r17/staging/%s/_work/gen_%s.py - never edit by hand -->' % (B, len(spec), B, B.lower()),
           '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">',
           '\t<BuildingInfos>']
    for e in spec:
        xml += building_xml(e)
    xml += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    write(os.path.join(root, 'Modules', 'Horizons', 'Horizons_%s_CIV4BuildingInfos.xml' % B), '\n'.join(xml))

    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    entries = []
    for e in spec:
        t = 'TXT_KEY_BUILDING_' + e['key']
        assert ':' not in e['name'], e['name']
        entries += [(t, e['name']), (t + '_PEDIA', e['pedia']), (t + '_STRATEGY', e['strategy'])]
    for k, v in entries:
        txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % esc(v), '\t</TEXT>']
    txt += ['</Civ4GameText>', '']
    write(os.path.join(root, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_%s_CIV4GameText.xml' % B),
          '\n'.join(txt))

    ad = ['<?xml version="1.0"?>',
          '<!-- Horizons module, batch %s: buttons of the %d buildings and wonders (request table _work/art_%s.tsv). '
          'Generated by _work/gen_%s.py. -->' % (B, len(spec), B, B.lower()),
          '<Civ4ArtDefines xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
          'xsi:noNamespaceSchemaLocation="..\\..\\Xml\\Schema\\Caveman2Cosmos.xsd">',
          '\t<BuildingArtInfos>']
    for e in spec:
        ad += ['\t\t<BuildingArtInfo>', '\t\t\t<Type>ART_DEF_BUILDING_%s</Type>' % e['key'], '\t\t\t<LSystem/>',
               '\t\t\t<bAnimated>0</bAnimated>', '\t\t\t<fScale>0</fScale>', '\t\t\t<fInterfaceScale>0</fInterfaceScale>',
               '\t\t\t<NIF/>', '\t\t\t<KFM/>',
               '\t\t\t<Button>Art/Interface/Buttons/Horizons/hz_%s.dds</Button>' % e['key'][len('HZ_'):].lower(),
               '\t\t</BuildingArtInfo>']
    ad += ['\t</BuildingArtInfos>', '</Civ4ArtDefines>', '']
    write(os.path.join(root, 'Modules', 'Horizons', 'Horizons_%s_CIV4ArtDefines_Building.xml' % B), '\n'.join(ad))

    art = ['id\tkind\tsubject\tbrief']
    for e in spec:
        i = 'hz_' + e['key'][len('HZ_'):].lower()
        art.append('\t'.join((i, 'icon', e['name'],
                              esc(e['icon'] + ' Button icon: one bold silhouette, readable at 64 px; no text.'))))
        if e['kind'] in ('WW', 'NW'):  # decision 16: every wonder has a splash row
            if not e.get('splash'):
                raise SystemExit('wonder without splash brief: ' + e['key'])
            art.append('\t'.join((i, 'splash', e['name'],
                                  esc(e['splash'] + ' %s splash; no readable text.'
                                      % {'WW': 'World Wonder', 'NW': 'National Wonder'}[e['kind']]))))
    write(os.path.join(root, '_work', 'art_%s.tsv' % B), '\n'.join(art) + '\n')
    return entries, art


def words(s):
    return len(s.split())


def report(G):
    n = {}
    for e in G.SPEC:
        n[e['kind']] = n.get(e['kind'], 0) + 1
    print('%s: %d items (%s)' % (G.BATCH, len(G.SPEC), ', '.join('%s %d' % kv for kv in sorted(n.items()))))
    for e in G.SPEC:
        pw = words(e['pedia'])
        flag = '' if 90 <= pw <= 160 else '  PEDIA WORDS %d' % pw
        print('  %-3s %-40s %-30s %5d  %s%s' % (e['kind'], e['key'], e['tech'], price(e), e['summary'], flag))
