# -*- coding: ascii -*-
"""The writing half of gen_fp.py (round 17 "Mosaic", batch FP). Holds no names, numbers or texts: the XML, the
GameText and the art table are written from the generator's ONE table.

Shape: ordinary entries as round 14's infill writer (HZ\\staging\\ZI\\_work\\emit_infill.py), World Wonders as
round 14's wonder writer (HZ\\staging\\ZP\\_work\\wlib_r14w.py: iMaxGlobalInstances, MovieDefineTag, ratings 2/0/1/2,
iAsset 10, iConquestProb 100, bNukeImmune), National Wonders as PRIMER_R11 4.2 (iMaxPlayerInstances 1,
bNeverCapture 1; MovieDefineTag and a splash row since decision 16). Tags are sorted into the schema order
(HZ\\tools\\wonder_rebalance.py schema_order, imported read-only). Prices: content\\r17\\tools\\cost_r17.py price().
"""
import io
import os
import re
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
R17 = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(R17, 'tools'))
import cost_r17 as C  # noqa: E402  (read only: house price, tech info)
import wonder_rebalance as WR  # noqa: E402  (read only: schema order; on the path via cost_r17)

EARTH = ['MAPCATEGORY_EARTH']
STORE_LINE = ['BUILDING_STORAGE_PIT', 'BUILDING_GRANARY', 'BUILDING_MODERN_GRANARY']


# ------------------------------------------------------------------ value helpers (RK / ZI pattern)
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


def bonuses(items):                            # PrereqBonuses (OR list, live form <Bonus>)
    return ('raw', [('Bonus', b) for b in items])


def terrains(items):                           # PrereqOrTerrain (vicinity), nested two levels
    return ('raw', [('PrereqTerrain', [('TerrainType', t), ('bPrereqTerrain', 1)]) for t in items])


def features(items):                           # PrereqOrFeature (vicinity), live form of Lascaux Paints
    return ('raw', [('PrereqFeature', [('FeatureType', t), ('bPrereqFeature', 1)]) for t in items])


def bonus_ymod(pairs):                         # BonusYieldModifiers: +x percent of the city's yield with the bonus
    return ('raw', [('BonusYieldModifier', [('BonusType', b), ('YieldModifiers', yields(*y))]) for b, y in pairs])


def ucombat_xp(pairs):
    return ('raw', [('UnitCombatFreeExperience', [('UnitCombatType', u), ('iExperience', n)]) for u, n in pairs])


def ucombat_prod(pairs):
    return ('raw', [('UnitCombatProdModifier', [('UnitCombatProd', u), ('iUnitCombatProdModifier', n)])
                    for u, n in pairs])


def domain_prod(pairs):
    return ('raw', [('DomainProductionModifier', [('DomainType', d), ('iProductionModifier', n)]) for d, n in pairs])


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
    p = C.price(e['kind'], e['tech'])
    if p is None:
        raise SystemExit('no price for %s (%s)' % (e['key'], e['tech']))
    return int(p)


_ORDER = []


def order():
    if not _ORDER:
        _ORDER.append(WR.schema_order())
    return _ORDER[0]


def building_xml(e):
    t = 'BUILDING_' + e['key']
    kind = e['kind']
    L = []
    if kind == 'WW':
        L.append(('iMaxGlobalInstances', 1))
    elif kind == 'NW':
        L.append(('iMaxPlayerInstances', 1))
    L += [('MapCategoryTypes', [('MapCategoryType', c) for c in EARTH]),
          ('Description', 'TXT_KEY_' + t), ('Civilopedia', 'TXT_KEY_' + t + '_PEDIA'),
          ('Strategy', 'TXT_KEY_' + t + '_STRATEGY'), ('Advisor', e['adv']), ('ArtDefineTag', 'ART_DEF_' + t)]
    if kind in ('WW', 'NW'):  # r17-rev1, decision 16: National Wonders too
        L.append(('MovieDefineTag', 'ART_DEF_MOVIE_' + e['key']))
    L += [('fVisibilityPriority', 1), ('PrereqTech', e['tech'])]
    obs = e.get('obs')
    if obs:
        L.append(('ObsoleteTech', obs[0]))
    L += e['gates']
    sizes = e['sizes'] or ((2, 0, 1, 2) if kind == 'WW' else (1, 1, 1, 1))
    L += [('iCost', price(e)), ('iCostSizeModifier', sizes[0]), ('iCostCountModifier', sizes[1]),
          ('iCostMaterialsModifier', sizes[2]), ('iCostComplexityModifier', sizes[3]), ('iHurryCostModifier', 100)]
    L += e['eff']
    if e.get('gp'):
        L += [('GreatPeopleUnitType', e['gp'][0]), ('iGreatPeopleRateChange', e['gp'][1])]
    if obs:
        if obs[1]:
            L.append(('ObsoletesToBuilding', obs[1]))
        if obs[2]:
            L.append(('ReplacementBuildings', blist(obs[2])))
    L.append(('iAsset', 10 if kind == 'WW' else 4))
    L.append(('Flavors', flavors(e['flav'])))
    L.append(('iConquestProb', 100 if kind == 'WW' else 75))
    if kind == 'WW':
        L.append(('bNukeImmune', 1))
    if kind == 'NW':
        L.append(('bNeverCapture', 1))
    if e.get('once'):
        L.append(('Properties', oneprops(e['once'])))
    if e.get('props'):
        L.append(('PropertyManipulators', props(e['props'])))
    tags = [x[0] for x in L]
    assert len(tags) == len(set(tags)), (e['key'], tags)
    ORD = order()
    missing = [g for g in tags if g not in ORD and g not in ('PrereqOrTerrain', 'PrereqOrFeature')]
    assert not missing, (e['key'], missing)
    keys, last = {}, 0.0
    for g in tags:
        last = float(ORD.index(g)) if g in ORD else last + 0.1
        keys[g] = last
    L.sort(key=lambda x: keys[x[0]])
    out = ['\t\t<BuildingInfo>']
    emit_value(out, 3, 'Type', t)
    for tag, v in L:
        emit_value(out, 3, tag, v)
    out.append('\t\t</BuildingInfo>')
    return out


def write(path, text):
    d = os.path.dirname(path)
    if not os.path.isdir(d):
        os.makedirs(d)
    io.open(path, 'w', encoding='ascii', newline='\n').write(text)


def art_id(e):
    return 'hz_' + e['key'][len('HZ_'):].lower()


def write_all(G):
    B, root, spec = G.BATCH, G.ROOT, G.SPEC
    keys = [e['key'] for e in spec]
    assert len(keys) == len(set(keys)), 'duplicate key'
    n = dict((k, sum(1 for e in spec if e['kind'] == k)) for k in ('REG', 'NW', 'WW'))
    xml = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch %s (round 17 "Mosaic", %s): %d ordinary buildings, %d National Wonders, '
           '%d World Wonders on thin live technologies; generated by content/r17/staging/%s/_work/gen_%s.py - '
           'never edit by hand -->' % (B, G.TITLE, n['REG'], n['NW'], n['WW'], B, B.lower()),
           '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">',
           '\t<BuildingInfos>']
    for e in spec:
        xml += building_xml(e)
    xml += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    write(os.path.join(root, 'Modules', 'Horizons', 'Horizons_%s_CIV4BuildingInfos.xml' % B), '\n'.join(xml))

    # button art defines, form of Assets\Modules\Horizons\Horizons_ST_CIV4ArtDefines_Building.xml (R17_TOOLS)
    ad = ['<?xml version="1.0"?>',
          '<!-- Horizons module, batch %s (round 17): buttons of the %d buildings (request table _work/art_%s.tsv). '
          'Generated by _work/gen_%s.py. -->' % (B, len(spec), B, B.lower()),
          '<Civ4ArtDefines xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
          'xsi:noNamespaceSchemaLocation="..\\..\\Xml\\Schema\\Caveman2Cosmos.xsd">',
          '\t<BuildingArtInfos>']
    for e in spec:
        ad += ['\t\t<BuildingArtInfo>', '\t\t\t<Type>ART_DEF_BUILDING_%s</Type>' % e['key'], '\t\t\t<LSystem/>',
               '\t\t\t<bAnimated>0</bAnimated>', '\t\t\t<fScale>0</fScale>', '\t\t\t<fInterfaceScale>0</fInterfaceScale>',
               '\t\t\t<NIF/>', '\t\t\t<KFM/>',
               '\t\t\t<Button>Art/Interface/Buttons/Horizons/%s.dds</Button>' % art_id(e), '\t\t</BuildingArtInfo>']
    ad += ['\t</BuildingArtInfos>', '</Civ4ArtDefines>', '']
    write(os.path.join(root, 'Modules', 'Horizons', 'Horizons_%s_CIV4ArtDefines_Building.xml' % B), '\n'.join(ad))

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

    art = ['id\tkind\tsubject\tbrief']
    for e in spec:
        art.append('\t'.join((art_id(e), 'icon', e['name'],
                              esc(e['icon'] + ' Button icon: one bold silhouette, readable at 64 px; no text.'))))
        if e['kind'] in ('WW', 'NW'):  # decision 16
            art.append('\t'.join((art_id(e), 'splash', e['name'], esc(e['splash']))))
    write(os.path.join(root, '_work', 'art_%s.tsv' % B), '\n'.join(art) + '\n')
    return entries, art


def words(s):
    return len(s.split())


def report(G):
    n = dict((k, sum(1 for e in G.SPEC if e['kind'] == k)) for k in ('REG', 'NW', 'WW'))
    print('%s: %d items (%d ordinary, %d NW, %d WW)' % (G.BATCH, len(G.SPEC), n['REG'], n['NW'], n['WW']))
    for e in G.SPEC:
        pw = words(e['pedia'])
        flag = '' if 90 <= pw <= 160 else '  PEDIA WORDS %d' % pw
        if len(re.findall(r'[.!?](\s|$)', e['strategy'])) > 2 or re.search(r'\d', e['strategy']):
            flag += '  STRATEGY FORM'
        print('  %-3s %-34s %-30s %5d  %s%s' % (e['kind'], e['key'], e['tech'], price(e), e['summary'], flag))
