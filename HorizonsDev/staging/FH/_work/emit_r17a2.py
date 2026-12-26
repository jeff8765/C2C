# -*- coding: ascii -*-
"""The writing half of gen_fq.py / gen_fh.py (round 17 "Mosaic", author r17-a2). Holds no names, numbers or texts.

Shape: ordinary buildings as HZ\\staging\\ZL (emit_zl.py: sizes 1/1/1/1, hurry 100, iAsset 4, conquest 75),
World Wonders as HZ\\staging\\ZP (wlib_r14w.py: iMaxGlobalInstances 1, sizes 2/0/1/2, iAsset 10, conquest 100,
bNukeImmune, MovieDefineTag, culture double time), National Wonders as the live Horizons NWs of the era
(Horizons_KB Canal Inspectorate: iMaxPlayerInstances 1, bNeverCapture, sizes 1/0/0/1, iAsset 6). Tags are ordered by
the building schema (wonder_rebalance.schema_order, as wlib_r14w.py); PrereqOrTerrain (engine-read, not in the
schema list) is placed after the tag before it. Prices: cost_r17.price(kind, tech) at every run.
Writes under the batch folder: Modules\\Horizons\\Horizons_<B>_CIV4BuildingInfos.xml, ..._CIV4ArtDefines_Building.xml,
XML\\GameText\\Modules\\Horizons\\Horizons_<B>_CIV4GameText.xml, _work\\art_<B>.tsv."""
import io
import os
import re
import sys

sys.dont_write_bytecode = True
WORK = os.path.dirname(os.path.abspath(__file__))
R17 = os.path.dirname(os.path.dirname(os.path.dirname(WORK)))
sys.path.insert(0, os.path.join(R17, 'tools'))
import cost_r17 as C  # noqa: E402  (read-only: house price, schema order)

ORDER = C.W.schema_order()
SIZES = {'REG': (1, 1, 1, 1), 'NW': (1, 0, 0, 1), 'WW': (2, 0, 1, 2)}
ASSET = {'REG': 4, 'NW': 6, 'WW': 10}
NONSCHEMA = ('PrereqOrTerrain', 'bFreshWater')   # engine-read, used by live content, missing from the schema list


def esc(s):
    assert not re.search(r'[<>&%]', s), s
    s.encode('ascii')
    return s


# ------------------------------------------------------------------ value helpers (ZL pattern)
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


def props(pairs):
    return ('raw', [('PropertySource', [('PropertySourceType', 'PROPERTYSOURCE_CONSTANT'), ('PropertyType', 'PROPERTY_' + p),
                                        ('iAmountPerTurn', a)]) for p, a in pairs])


def terrains(items):
    return ('raw', [('PrereqTerrain', [('TerrainType', t), ('bPrereqTerrain', 1)]) for t in items])


def specs(pairs):
    return ('raw', [('SpecialistCount', [('SpecialistType', s), ('iSpecialistCount', n)]) for s, n in pairs])


def ucxp(pairs):
    return ('raw', [('UnitCombatFreeExperience', [('UnitCombatType', u), ('iExperience', n)]) for u, n in pairs])


def domxp(pairs):
    return ('raw', [('DomainFreeExperience', [('DomainType', d), ('iExperience', n)]) for d, n in pairs])


def bonus_yield(pairs):                       # BonusYieldChanges: (bonus, (f, p, c))
    return ('raw', [('BonusYieldChange', [('BonusType', b), ('YieldChanges', yields(*v))]) for b, v in pairs])


def bonus_commerce(pairs):                    # BonusCommerceChanges: (bonus, (g, r, c, e))
    return ('raw', [('BonusCommerceChange', [('BonusType', b), ('CommerceChanges', commerce(*v))]) for b, v in pairs])


def bonus_prod(pairs):                        # BonusProductionModifiers: (bonus, percent) - speeds this building
    return ('raw', [('BonusProductionModifier', [('BonusType', b), ('iProductonModifier', n)]) for b, n in pairs])


def bonus_happy(pairs):
    return ('raw', [('BonusHappinessChange', [('BonusType', b), ('iHappinessChange', n)]) for b, n in pairs])


def bonus_health(pairs):
    return ('raw', [('BonusHealthChange', [('BonusType', b), ('iHealthChange', n)]) for b, n in pairs])


def flavors(pairs):
    return ('raw', [('Flavor', [('FlavorType', 'FLAVOR_' + f), ('iFlavor', n)]) for f, n in pairs])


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


def cost(e):
    p = C.price(e['kind'], e['tech'])
    if p is None:
        raise KeyError('no price for %s %s' % (e['kind'], e['tech']))
    return int(p)


def building_xml(e):
    t = 'BUILDING_' + e['key']
    k = e['kind']
    L = [('MapCategoryTypes', [('MapCategoryType', 'MAPCATEGORY_EARTH')]),
         ('Description', 'TXT_KEY_' + t), ('Civilopedia', 'TXT_KEY_' + t + '_PEDIA'),
         ('Strategy', 'TXT_KEY_' + t + '_STRATEGY'), ('Advisor', e['adv']), ('ArtDefineTag', 'ART_DEF_' + t),
         ('fVisibilityPriority', 1), ('PrereqTech', e['tech'])]
    if e.get('help'):
        L.append(('Help', 'TXT_KEY_' + t + '_HELP'))
    if k == 'WW':
        L += [('iMaxGlobalInstances', 1), ('MovieDefineTag', 'ART_DEF_MOVIE_' + e['key']), ('bNukeImmune', 1)]
    if k == 'NW':  # r17-rev1, decision 16: National Wonders carry a movie tag too
        L += [('iMaxPlayerInstances', 1), ('MovieDefineTag', 'ART_DEF_MOVIE_' + e['key']), ('bNeverCapture', 1)]
    if e.get('obs'):
        L.append(('ObsoleteTech', e['obs'][0]))
        if e['obs'][1]:
            L.append(('ObsoletesToBuilding', e['obs'][1]))
            L.append(('ReplacementBuildings', blist([e['obs'][1]])))
    L += e['gates']
    s = SIZES[k]
    L += [('iCost', cost(e)), ('iCostSizeModifier', s[0]), ('iCostCountModifier', s[1]),
          ('iCostMaterialsModifier', s[2]), ('iCostComplexityModifier', s[3]), ('iHurryCostModifier', 100)]
    L += e['eff']
    if e.get('gp'):
        L += [('GreatPeopleUnitType', e['gp'][0]), ('iGreatPeopleRateChange', e['gp'][1])]
    if k == 'WW':
        cc = dict(e['eff']).get('CommerceChanges')
        if cc and len(cc[2]) > 2 and cc[2][2] > 0:
            L.append(('CommerceChangeDoubleTimes', commerce(0, 0, 1000)))
    L.append(('iAsset', ASSET[k]))
    L.append(('Flavors', flavors(e['flav'])))
    if k != 'NW':
        L.append(('iConquestProb', {'REG': 75, 'WW': 100}[k]))
    if e.get('once'):
        L.append(('Properties', ('raw', [('Property', [('PropertyType', 'PROPERTY_' + p), ('iPropertyValue', v)])
                                         for p, v in e['once']])))
    if e.get('props'):
        L.append(('PropertyManipulators', props(e['props'])))
    tags = [x[0] for x in L]
    assert len(tags) == len(set(tags)), (e['key'], tags)
    missing = [g for g in tags if g not in ORDER and g not in NONSCHEMA]
    assert not missing, (e['key'], missing)
    keys, last = {}, 0.0
    for g in tags:
        last = float(ORDER.index(g)) if g in ORDER else last + 0.1
        keys[g] = last
    L.sort(key=lambda x: keys[x[0]])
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
    B, ROOT = G.BATCH, os.path.dirname(G.HERE)
    n = dict((k, sum(1 for e in G.SPEC if e['kind'] == k)) for k in ('REG', 'NW', 'WW'))
    xml = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch %s (round 17 "Mosaic", %s): %d ordinary buildings, %d National Wonders, %d World '
           'Wonders; generated by content/r17/staging/%s/_work/gen_%s.py -->' % (B, G.TITLE, n['REG'], n['NW'], n['WW'],
                                                                                B, B.lower()),
           '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">',
           '\t<BuildingInfos>']
    for e in G.SPEC:
        xml += building_xml(e)
    xml += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    write(os.path.join(ROOT, 'Modules', 'Horizons', 'Horizons_%s_CIV4BuildingInfos.xml' % B), '\n'.join(xml))

    art = ['<?xml version="1.0"?>',
           '<!-- Horizons module, batch %s (round 17 "Mosaic"): buttons of the %d buildings (requests _work/art_%s.tsv). '
           'Generated by _work/gen_%s.py. -->' % (B, len(G.SPEC), B, B.lower()),
           '<Civ4ArtDefines xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:noNamespaceSchemaLocation="..\\..\\Xml\\Schema\\Caveman2Cosmos.xsd">', '\t<BuildingArtInfos>']
    for e in G.SPEC:
        art += ['\t\t<BuildingArtInfo>', '\t\t\t<Type>ART_DEF_BUILDING_%s</Type>' % e['key'], '\t\t\t<LSystem/>',
                '\t\t\t<bAnimated>0</bAnimated>', '\t\t\t<fScale>0</fScale>', '\t\t\t<fInterfaceScale>0</fInterfaceScale>',
                '\t\t\t<NIF/>', '\t\t\t<KFM/>',
                '\t\t\t<Button>Art/Interface/Buttons/Horizons/%s.dds</Button>' % art_id(e), '\t\t</BuildingArtInfo>']
    art += ['\t</BuildingArtInfos>', '</Civ4ArtDefines>', '']
    write(os.path.join(ROOT, 'Modules', 'Horizons', 'Horizons_%s_CIV4ArtDefines_Building.xml' % B), '\n'.join(art))

    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    entries = []
    for e in G.SPEC:
        t = 'TXT_KEY_BUILDING_' + e['key']
        entries += [(t, e['name']), (t + '_PEDIA', e['pedia']), (t + '_STRATEGY', e['strategy'])]
        if e.get('help'):
            entries.append((t + '_HELP', e['help']))
    for k, v in entries:
        txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % esc(v), '\t</TEXT>']
    txt += ['</Civ4GameText>', '']
    write(os.path.join(ROOT, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_%s_CIV4GameText.xml' % B), '\n'.join(txt))

    rows = ['id\tkind\tsubject\tbrief']
    for e in G.SPEC:
        rows.append('\t'.join((art_id(e), 'icon', e['name'],
                               esc(e['icon'] + ' Button icon: one bold silhouette, readable at 64 px; no text.'))))
        if e['kind'] in ('WW', 'NW'):  # decision 16
            rows.append('\t'.join((art_id(e), 'splash', e['name'], esc(e['splash'] + ' Palette: ' + e['palette']))))
    write(os.path.join(G.HERE, 'art_%s.tsv' % B), '\n'.join(rows) + '\n')
    return entries, rows


def art_id(e):
    return 'hz_' + e['key'][len('HZ_'):].lower()


def words(s):
    return len(s.split())


def report(G):
    entries, rows = write_all(G)
    print('written: %d buildings, %d text entries, %d art rows' % (len(G.SPEC), len(entries), len(rows) - 1))
    for e in G.SPEC:
        print('  %-3s %-36s %-24s %5d  pedia %3d  %s' % (e['kind'], e['key'], e['tech'][5:], cost(e), words(e['pedia']),
                                                       e['summary']))
