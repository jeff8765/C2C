# -*- coding: ascii -*-
"""Writer for round-17 author batches FT / FU (r17-a6): ordinary buildings, National Wonders and World Wonders from ONE
table in gen_<b>.py.  Holds no names, numbers or texts of its own.  Identical copy in FT\\_work and FU\\_work.

Shape: ordinary entries as HZ\\staging\\ZL (emit_zl.py), World Wonders as HZ\\staging\\ZS (gen_zs.py), National Wonders as
the live Horizons_PB BUILDING_HZ_PLANNING_COMMISSION; tag order = tools\\wonder_rebalance.schema_order() (as gen_zs.py);
art defines in the form of Assets\\Modules\\Horizons\\Horizons_ST_CIV4ArtDefines_Building.xml (R17_TOOLS A).
Price: content\\r17\\tools\\cost_r17.py price(kind, tech) at every run.
"""
import io
import os
import re
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
R17 = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
HZ = os.path.abspath(os.path.join(R17, '..', '..'))
sys.path.insert(0, os.path.join(R17, 'tools'))
sys.path.insert(1, os.path.join(HZ, 'tools'))
import cost_r17 as C  # noqa: E402  (read-only: prices, tech facts)
import wonder_rebalance as WR  # noqa: E402  (read-only: schema order)

ORDER = WR.schema_order()
EARTH = 'MAPCATEGORY_EARTH'


def t(ind, tag, val):
    return '%s<%s>%s</%s>' % ('\t' * ind, tag, val, tag)


def trim(vals):
    vals = list(vals)
    while vals and vals[-1] == 0:
        vals.pop()
    return vals


def vec(tag, child, vals):
    return ['\t\t\t<%s>' % tag] + [t(4, child, v) for v in trim(vals)] + ['\t\t\t</%s>' % tag]


def pairs(tag, child, a, b, rows):
    L = ['\t\t\t<%s>' % tag]
    for x, n in rows:
        L += ['\t\t\t\t<%s>' % child, t(5, a, x), t(5, b, n), '\t\t\t\t</%s>' % child]
    return L + ['\t\t\t</%s>' % tag]


def blist(tag, items, child='BuildingType'):
    return ['\t\t\t<%s>' % tag] + [t(4, child, x) for x in items] + ['\t\t\t</%s>' % tag]


PARA = ' || '          # paragraph break in a table text; written as [PARAGRAPH:1]


def check_text(key, s):
    assert all(ord(ch) < 128 for ch in s), (key, s)
    for bad in ('%', '<', '>', '&', '--', '[', ']'):
        assert bad not in s, (key, bad, s)


def building_xml(b):
    """b: one table row.  kind REG | NW | WW."""
    ty = 'BUILDING_' + b['key']
    kind = b['kind']
    b['cost'] = int(C.price(kind, b['tech']))
    S = []

    def one(tag, val):
        S.append((tag, [t(3, tag, val)]))

    if kind == 'WW':
        one('iMaxGlobalInstances', 1)
    if kind == 'NW':
        one('iMaxPlayerInstances', 1)
    S.append(('MapCategoryTypes', ['\t\t\t<MapCategoryTypes>', t(4, 'MapCategoryType', EARTH), '\t\t\t</MapCategoryTypes>']))
    one('Description', 'TXT_KEY_' + ty)
    one('Civilopedia', 'TXT_KEY_' + ty + '_PEDIA')
    one('Strategy', 'TXT_KEY_' + ty + '_STRATEGY')
    one('Advisor', b['adv'])
    one('ArtDefineTag', 'ART_DEF_' + ty)
    if kind in ('WW', 'NW'):  # r17-rev3: NW too, as 221 of 223 live pack NWs and PRIMER 4.2
        one('MovieDefineTag', 'ART_DEF_MOVIE_' + b['key'])
    if b.get('obs'):
        one('ObsoleteTech', b['obs'][0])
    one('fVisibilityPriority', 1)
    one('PrereqTech', b['tech'])
    if b.get('river'):
        one('bRiver', 1)
    if b.get('water'):
        one('bWater', 1)
        one('iMinAreaSize', 10)
    if b.get('prereq_power'):
        one('bPrereqPower', 1)
    if b.get('terrain'):
        L = ['\t\t\t<PrereqOrTerrain>']
        for tr in b['terrain']:
            L += ['\t\t\t\t<PrereqTerrain>', t(5, 'TerrainType', tr), t(5, 'bPrereqTerrain', 1), '\t\t\t\t</PrereqTerrain>']
        S.append(('PrereqOrTerrain', L + ['\t\t\t</PrereqOrTerrain>']))
    if b.get('orbld'):
        S.append(('PrereqOrBuildings', blist('PrereqOrBuildings', b['orbld'])))
    one('iCost', b['cost'])
    mods = {'REG': (1, 1, 1, 1), 'NW': (1, 0, 0, 1), 'WW': (2, 0, 1, 2)}[kind]
    for nm, v in zip(('iCostSizeModifier', 'iCostCountModifier', 'iCostMaterialsModifier', 'iCostComplexityModifier'), mods):
        one(nm, v)
    one('iHurryCostModifier', 100)
    if b.get('power'):
        one('bPower', 1)
    for nm, v in b.get('ints', []):
        one(nm, v)
    if b.get('yields'):
        S.append(('YieldChanges', vec('YieldChanges', 'iYield', b['yields'])))
    if b.get('ymod'):
        S.append(('YieldModifiers', vec('YieldModifiers', 'iYield', b['ymod'])))
    if b.get('commerce'):
        S.append(('CommerceChanges', vec('CommerceChanges', 'iCommerce', b['commerce'])))
        if kind == 'WW' and b['commerce'][2] > 0:
            S.append(('CommerceChangeDoubleTimes', vec('CommerceChangeDoubleTimes', 'iCommerce', (0, 0, 1000))))
    if b.get('cmod'):
        S.append(('CommerceModifiers', vec('CommerceModifiers', 'iCommerce', b['cmod'])))
    if b.get('specs'):
        S.append(('SpecialistCounts', pairs('SpecialistCounts', 'SpecialistCount', 'SpecialistType', 'iSpecialistCount',
                                            b['specs'])))
    if b.get('ucxp'):
        S.append(('UnitCombatFreeExperiences', pairs('UnitCombatFreeExperiences', 'UnitCombatFreeExperience',
                                                     'UnitCombatType', 'iExperience', b['ucxp'])))
    if b.get('dxp'):
        S.append(('DomainFreeExperiences', pairs('DomainFreeExperiences', 'DomainFreeExperience', 'DomainType',
                                                 'iExperience', b['dxp'])))
    if b.get('dprod'):
        S.append(('DomainProductionModifiers', pairs('DomainProductionModifiers', 'DomainProductionModifier',
                                                     'DomainType', 'iProductionModifier', b['dprod'])))
    if b.get('ucprod'):
        S.append(('UnitCombatProdModifiers', pairs('UnitCombatProdModifiers', 'UnitCombatProdModifier', 'UnitCombatProd',
                                                   'iUnitCombatProdModifier', b['ucprod'])))
    if b.get('heal'):
        S.append(('HealUnitCombatTypes', pairs('HealUnitCombatTypes', 'HealUnitCombatType', 'UnitCombatType', 'iHeal',
                                               b['heal'])))
    if b.get('bonus_ymod'):
        L = ['\t\t\t<BonusYieldModifiers>']
        for bon, ys in b['bonus_ymod']:
            L += ['\t\t\t\t<BonusYieldModifier>', t(5, 'BonusType', bon), '\t\t\t\t\t<YieldModifiers>']
            L += [t(6, 'iYield', y) for y in trim(ys)]
            L += ['\t\t\t\t\t</YieldModifiers>', '\t\t\t\t</BonusYieldModifier>']
        S.append(('BonusYieldModifiers', L + ['\t\t\t</BonusYieldModifiers>']))
    if b.get('gp'):
        one('GreatPeopleUnitType', b['gp'][0])
        one('iGreatPeopleRateChange', b['gp'][1])
    one('iAsset', {'REG': 4, 'NW': 6, 'WW': 10}[kind])
    L = ['\t\t\t<Flavors>']
    for f, n in b['flav']:
        L += ['\t\t\t\t<Flavor>', t(5, 'FlavorType', 'FLAVOR_' + f), t(5, 'iFlavor', n), '\t\t\t\t</Flavor>']
    S.append(('Flavors', L + ['\t\t\t</Flavors>']))
    if kind == 'NW':
        one('bNeverCapture', 1)
    else:
        one('iConquestProb', 100 if kind == 'WW' else 75)
    if kind == 'WW':
        one('bNukeImmune', 1)
    if b.get('props'):
        L = ['\t\t\t<PropertyManipulators>']
        for p, n in b['props']:
            L += ['\t\t\t\t<PropertySource>', t(5, 'PropertySourceType', 'PROPERTYSOURCE_CONSTANT'),
                  t(5, 'PropertyType', 'PROPERTY_' + p), t(5, 'iAmountPerTurn', n), '\t\t\t\t</PropertySource>']
        S.append(('PropertyManipulators', L + ['\t\t\t</PropertyManipulators>']))
    if b.get('obs'):
        one('ObsoletesToBuilding', b['obs'][1])
        S.append(('ReplacementBuildings', blist('ReplacementBuildings', [b['obs'][1]])))
    tags = [s[0] for s in S]
    assert len(tags) == len(set(tags)), (b['key'], tags)
    keys, last = {}, 0.0
    for g in tags:
        last = float(ORDER.index(g)) if g in ORDER else last + 0.1
        keys[g] = last
    S.sort(key=lambda s: keys[s[0]])
    # MapCategoryTypes right after Type / instance caps, as the live module files write it
    S.sort(key=lambda s: 0 if s[0] in ('iMaxGlobalInstances', 'iMaxPlayerInstances') else
           (1 if s[0] == 'MapCategoryTypes' else 2))
    L = ['\t\t<BuildingInfo>', t(3, 'Type', ty)]
    for _, lines in S:
        L += lines
    return L + ['\t\t</BuildingInfo>']


def write(path, lines):
    d = os.path.dirname(path)
    if not os.path.isdir(d):
        os.makedirs(d)
    with io.open(path, 'w', encoding='ascii', newline='\n') as f:
        f.write('\n'.join(lines))


def art_id(b):
    return 'hz_' + b['key'][len('HZ_'):].lower()


def write_all(batch, title, items, root):
    keys = [b['key'] for b in items]
    assert len(keys) == len(set(keys)), 'duplicate key'
    for b in items:
        for s in (b['name'], b['pedia'].replace(PARA, ' '), b['strategy'], b['icon'], b.get('splash', '')):
            check_text(b['key'], s)
        assert b['pedia'].count(PARA) in (1, 2), (b['key'], 'two or three paragraphs')
        assert ':' not in b['name'], b['key']
        assert (b['kind'] in ('WW', 'NW')) == bool(b.get('splash')), (b['key'], 'splash only and always for a wonder')
    nk = dict((k, sum(1 for b in items if b['kind'] == k)) for k in ('REG', 'NW', 'WW'))
    head = ["<?xml version='1.0' encoding='UTF-8'?>",
            '<!-- Horizons module, batch %s (round 17 "Mosaic", %s): %d ordinary buildings, %d National Wonders, %d World '
            'Wonders. Generated by _work/gen_%s.py - do not edit by hand. -->' % (batch, title, nk['REG'], nk['NW'], nk['WW'],
                                                                                   batch.lower()),
            '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">', '\t<BuildingInfos>']
    body = []
    for b in items:
        body += building_xml(b)
    write(os.path.join(root, 'Modules', 'Horizons', 'Horizons_%s_CIV4BuildingInfos.xml' % batch),
          head + body + ['\t</BuildingInfos>', '</Civ4BuildingInfos>', ''])

    art = ['<?xml version="1.0"?>',
           '<!-- Horizons module, batch %s (round 17): buttons of its %d buildings (requests _work/art_%s.tsv). Generated by '
           '_work/gen_%s.py. -->' % (batch, len(items), batch, batch.lower()),
           '<Civ4ArtDefines xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:noNamespaceSchemaLocation="..\\..\\Xml\\Schema\\Caveman2Cosmos.xsd">', '\t<BuildingArtInfos>']
    for b in items:
        art += ['\t\t<BuildingArtInfo>', t(3, 'Type', 'ART_DEF_BUILDING_' + b['key']), '\t\t\t<LSystem/>',
                t(3, 'bAnimated', 0), t(3, 'fScale', 0), t(3, 'fInterfaceScale', 0), '\t\t\t<NIF/>', '\t\t\t<KFM/>',
                t(3, 'Button', 'Art/Interface/Buttons/Horizons/%s.dds' % art_id(b)), '\t\t</BuildingArtInfo>']
    art += ['\t</BuildingArtInfos>', '</Civ4ArtDefines>', '']
    write(os.path.join(root, 'Modules', 'Horizons', 'Horizons_%s_CIV4ArtDefines_Building.xml' % batch), art)

    tx = ["<?xml version='1.0' encoding='UTF-8'?>",
          '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
          'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for b in items:
        k = 'TXT_KEY_BUILDING_' + b['key']
        for kk, v in ((k, b['name']), (k + '_PEDIA', b['pedia'].replace(PARA, '[PARAGRAPH:1]')), (k + '_STRATEGY', b['strategy'])):
            tx += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % kk, '\t\t<English>%s</English>' % v, '\t</TEXT>']
    tx += ['</Civ4GameText>', '']
    write(os.path.join(root, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_%s_CIV4GameText.xml' % batch), tx)

    rows = ['id\tkind\tsubject\tbrief']
    for b in items:
        tail = ' Button icon: one bold silhouette, readable at 64 px; no text.'
        rows.append('\t'.join((art_id(b), 'icon', b['name'], b['icon'] + tail)))
        if b['kind'] in ('WW', 'NW'):
            rows.append('\t'.join((art_id(b), 'splash', b['name'], b['splash'] + (' World Wonder' if b['kind'] == 'WW' else
                                                                                   ' National Wonder') + ' splash; no readable text.')))
    write(os.path.join(HERE, 'art_%s.tsv' % batch), rows + [''])

    md = ['| technology (col) | Type | name | kind | iCost | effect |', '|---|---|---|---|---|---|']
    for b in items:
        info = C.tech_info(b['tech'])
        md.append('| %s (%s) | BUILDING_%s | %s | %s | %d | %s |' % (b['tech'], info[0] if info else '?', b['key'], b['name'],
                                                                     b['kind'], b['cost'], b['effect']))
    write(os.path.join(HERE, 'table_%s.md' % batch.lower()), md + [''])
    print('%s: %d items written (REG %d, NW %d, WW %d)' % (batch, len(items), nk['REG'], nk['NW'], nk['WW']))
    for b in items:
        print('  %-44s %-3s %6d  pedia %3d words  strategy %2d' % (b['key'], b['kind'], b['cost'], len(b['pedia'].replace(PARA, ' ').split()),
                                                                   len(b['strategy'].split())))
