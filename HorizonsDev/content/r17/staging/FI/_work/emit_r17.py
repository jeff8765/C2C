# -*- coding: ascii -*-
"""The writing half of the round-17 generators gen_fi.py / gen_fo.py (r17-a5; one identical copy in each batch's
_work). Holds no names, numbers or texts: the BuildingInfo XML, the GameText and the art table are written from the
generator's ONE table (SPEC). Shapes: ordinary buildings as round 14's infill writer (HZ\\staging\\ZI\\_work\\
emit_infill.py), National Wonders as the live pack NWs (HZ\\staging\\RA, iMaxPlayerInstances / bNeverCapture /
ratings 1-0-0-1 / iAsset 6), World Wonders as round 14's wonder writer (HZ\\staging\\ZR\\_work\\wlib_r14w.py: ratings
2-0-1-2, iAsset 10, bNukeImmune, culture doubling). Tags are written in the schema's BuildingInfo order
(HZ\\tools\\wonder_rebalance.schema_order(), read only). Prices from content\\r17\\tools\\cost_r17.py (read only).

Item keys (gen_<b>.py):  key name kind(ORD|NW|WW) tech adv flav=[(FLAVOR, n)] gates=[(tag, v)] eff=[(tag, v)]
    gp=(UNIT, n) props=[(PROPERTY, per turn)] once=[(PROPERTY, value)] obs=(tech, to_building, [replacements])
    terrain=[TERRAIN_...] (PrereqOrTerrain)  summary  pedia  strategy  help(optional)  icon  splash(WW)  palette(wonders)
    place(wonders)  anchor (the real thing, for the notes)  sources=[url ...]
"""
import io
import os
import re
import sys

sys.dont_write_bytecode = True
WORK = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(WORK)
R17 = os.path.dirname(os.path.dirname(OUT))
sys.path.insert(0, os.path.join(R17, 'tools'))
import cost_r17 as C  # noqa: E402  (read only)
import wonder_rebalance as WR  # noqa: E402  (read only; on the path via cost_r17)

EARTH = ['MAPCATEGORY_EARTH']
PRICE_KIND = {'ORD': 'REG', 'NW': 'NW', 'WW': 'WW'}


# ------------------------------------------------------------------ value helpers (round-14 pattern)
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


def bonuses(items):                            # PrereqBonuses (OR list)
    return ('raw', [('Bonus', b) for b in items])


def specialists(pairs):
    return ('raw', [('SpecialistCount', [('SpecialistType', s), ('iSpecialistCount', n)]) for s, n in pairs])


def domain_prod(pairs):
    return ('raw', [('DomainProductionModifier', [('DomainType', d), ('iProductionModifier', n)]) for d, n in pairs])


def domain_xp(pairs):
    return ('raw', [('DomainFreeExperience', [('DomainType', d), ('iExperience', n)]) for d, n in pairs])


def ucombat_xp(pairs):
    return ('raw', [('UnitCombatFreeExperience', [('UnitCombatType', u), ('iExperience', n)]) for u, n in pairs])


def ucombat_prod(pairs):
    return ('raw', [('UnitCombatProdModifier', [('UnitCombatProd', u), ('iUnitCombatProdModifier', n)])
                    for u, n in pairs])


def bonus_yield_mod(pairs):                    # BonusYieldModifiers: + percent of the CITY's yield while it has the bonus
    return ('raw', [('BonusYieldModifier', [('BonusType', b), ('YieldModifiers', yields(*y))]) for b, y in pairs])


def bonus_health(pairs):
    return ('raw', [('BonusHealthChange', [('BonusType', b), ('iHealthChange', n)]) for b, n in pairs])


def bonus_happy(pairs):
    return ('raw', [('BonusHappinessChange', [('BonusType', b), ('iHappinessChange', n)]) for b, n in pairs])


def free_bonus(pairs):
    return ('raw', [('ExtraFreeBonus', [('FreeBonus', b), ('iNumFreeBonuses', n)]) for b, n in pairs])


def heal(pairs):
    return ('raw', [('HealUnitCombatType', [('UnitCombatType', u), ('iHeal', n)]) for u, n in pairs])


def gbec(pairs):                               # GlobalBuildingExtraCommerces (player-wide, per building of that type)
    return ('raw', [('BuildingExtraCommerce', [('BuildingType', b), ('CommerceChanges', commerce(*c))])
                    for b, c in pairs])


def flavors(pairs):
    return ('raw', [('Flavor', [('FlavorType', 'FLAVOR_' + f), ('iFlavor', n)]) for f, n in pairs])


def props(pairs):
    return ('raw', [('PropertySource', [('PropertySourceType', 'PROPERTYSOURCE_CONSTANT'), ('PropertyType', 'PROPERTY_' + p),
                                        ('iAmountPerTurn', a)]) for p, a in pairs])


def oneprops(pairs):                           # one-time Properties form (flammability, PRIMER 4.1)
    return ('raw', [('Property', [('PropertyType', 'PROPERTY_' + p), ('iPropertyValue', a)]) for p, a in pairs])


def terrains(items):
    return ('raw', [('PrereqTerrain', [('TerrainType', t), ('bPrereqTerrain', 1)]) for t in items])


# ------------------------------------------------------------------ writing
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
    p = C.price(PRICE_KIND[e['kind']], e['tech'])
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
          ('Strategy', 'TXT_KEY_' + t + '_STRATEGY')]
    if e.get('help'):
        L.append(('Help', 'TXT_KEY_' + t + '_HELP'))
    L += [('Advisor', e['adv']), ('ArtDefineTag', 'ART_DEF_' + t)]
    if k in ('NW', 'WW'):
        L.append(('MovieDefineTag', 'ART_DEF_MOVIE_' + e['key']))
    L += [('fVisibilityPriority', 1), ('PrereqTech', e['tech'])]
    obs = e.get('obs')
    if obs:
        L.append(('ObsoleteTech', obs[0]))
    L += e.get('gates', [])
    if e.get('terrain'):
        L.append(('PrereqOrTerrain', terrains(e['terrain'])))
    sizes = {'ORD': (1, 1, 1, 1), 'NW': (1, 0, 0, 1), 'WW': (2, 0, 1, 2)}[k]
    L += [('iCost', price(e)), ('iCostSizeModifier', sizes[0]), ('iCostCountModifier', sizes[1]),
          ('iCostMaterialsModifier', sizes[2]), ('iCostComplexityModifier', sizes[3]), ('iHurryCostModifier', 100)]
    L += e.get('eff', [])
    if k == 'WW':
        for tag, v in e.get('eff', []):
            if tag == 'CommerceChanges' and len(v[2]) > 2 and v[2][2] > 0:
                L.append(('CommerceChangeDoubleTimes', commerce(0, 0, 1000)))
    if e.get('gp'):
        L += [('GreatPeopleUnitType', e['gp'][0]), ('iGreatPeopleRateChange', e['gp'][1])]
    if obs:
        if obs[1]:
            L.append(('ObsoletesToBuilding', obs[1]))
        if obs[2]:
            L.append(('ReplacementBuildings', blist(obs[2])))
    L.append(('iAsset', {'ORD': 4, 'NW': 6, 'WW': 10}[k]))
    L.append(('Flavors', flavors(e['flav'])))
    L.append(('iConquestProb', {'ORD': 75, 'NW': 0, 'WW': 100}[k]) if k != 'NW' else ('bNeverCapture', 1))
    if k == 'WW':
        L.append(('bNukeImmune', 1))
    if e.get('once'):
        L.append(('Properties', oneprops(e['once'])))
    if e.get('props'):
        L.append(('PropertyManipulators', props(e['props'])))
    ORDER = order()
    tags = [g for g, _ in L]
    missing = [g for g in tags if g not in ORDER and g != 'PrereqOrTerrain']
    assert not missing, (e['key'], missing)
    assert len(tags) == len(set(tags)), (e['key'], tags)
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


# ------------------------------------------------------------------ text checks
def text_faults(key, s, kind):
    bad = []
    if any(ord(ch) > 127 for ch in s):
        bad.append('non-ASCII')
    for ch in ('%', '<', '>', '--', '[', ']'):
        if ch in s:
            bad.append('contains %r' % ch)
    if '&' in s and not re.search(r'&#\d+;', s):
        bad.append('raw &')
    if kind == 'name' and ':' in s:
        bad.append("':' in a Description")
    if kind == 'pedia':
        n = len(s.split())
        if not 90 <= n <= 160:
            bad.append('pedia %d words (90-160)' % n)
    if kind == 'strategy':
        n = len(re.findall(r'[.!?](\s|$)', s))
        if n < 1 or n > 2:
            bad.append('strategy %d sentences (1-2)' % n)
        if re.search(r'\d', s):
            bad.append('digit in strategy')
    return ['%s %s: %s' % (key, kind, x) for x in bad]


def write(path, text):
    d = os.path.dirname(path)
    if not os.path.isdir(d):
        os.makedirs(d)
    io.open(path, 'w', encoding='ascii', newline='\n').write(text)


def write_all(G):
    B, spec = G.BATCH, G.SPEC
    keys = [e['key'] for e in spec]
    assert len(keys) == len(set(keys)), 'duplicate key'
    faults = []
    xml = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch %s (round 17 "Mosaic", %s): %d buildings and wonders on thin technologies; '
           'generated by content/r17/staging/%s/_work/gen_%s.py - never edit by hand -->'
           % (B, G.TITLE, len(spec), B, B.lower()),
           '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">',
           '\t<BuildingInfos>']
    for e in spec:
        xml += building_xml(e)
        faults += text_faults(e['key'], e['name'], 'name')
        faults += text_faults(e['key'], e['pedia'], 'pedia')
        faults += text_faults(e['key'], e['strategy'], 'strategy')
        for f in ('icon', 'splash', 'palette', 'place', 'help', 'summary'):
            if e.get(f):
                faults += text_faults(e['key'], e[f], 'text')
        if e['kind'] != 'ORD':
            for f in ('palette', 'place'):
                if not e.get(f):
                    faults.append('%s: wonder without %s' % (e['key'], f))
        if e['kind'] == 'WW' and not e.get('splash'):
            faults.append('%s: World Wonder without splash brief' % e['key'])
        if not e.get('sources'):
            faults.append('%s: no source noted' % e['key'])
    xml += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    write(os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_%s_CIV4BuildingInfos.xml' % B), '\n'.join(xml))

    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for e in spec:
        t = 'TXT_KEY_BUILDING_' + e['key']
        ent = [(t, e['name']), (t + '_PEDIA', e['pedia']), (t + '_STRATEGY', e['strategy'])]
        if e.get('help'):
            ent.append((t + '_HELP', e['help']))
        for k, v in ent:
            txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % v, '\t</TEXT>']
    txt += ['</Civ4GameText>', '']
    write(os.path.join(OUT, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_%s_CIV4GameText.xml' % B),
          '\n'.join(txt))

    ad = ['<?xml version="1.0"?>',
          '<!-- Horizons module, batch %s (round 17 "Mosaic"): buttons of its %d buildings (request table _work/art_%s.tsv). '
          'Generated by _work/gen_%s.py - never edit by hand. -->' % (B, len(spec), B, B.lower()),
          '<Civ4ArtDefines xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
          'xsi:noNamespaceSchemaLocation="..\\..\\Xml\\Schema\\Caveman2Cosmos.xsd">', '\t<BuildingArtInfos>']
    for e in spec:
        ad += ['\t\t<BuildingArtInfo>', '\t\t\t<Type>ART_DEF_BUILDING_%s</Type>' % e['key'], '\t\t\t<LSystem/>',
               '\t\t\t<bAnimated>0</bAnimated>', '\t\t\t<fScale>0</fScale>', '\t\t\t<fInterfaceScale>0</fInterfaceScale>',
               '\t\t\t<NIF/>', '\t\t\t<KFM/>',
               '\t\t\t<Button>Art/Interface/Buttons/Horizons/hz_%s.dds</Button>' % e['key'][len('HZ_'):].lower(),
               '\t\t</BuildingArtInfo>']
    ad += ['\t</BuildingArtInfos>', '</Civ4ArtDefines>', '']
    write(os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_%s_CIV4ArtDefines_Building.xml' % B), '\n'.join(ad))

    art = ['id\tkind\tsubject\tbrief']
    for e in spec:
        i = 'hz_' + e['key'][len('HZ_'):].lower()
        if e['kind'] == 'ORD':
            art.append('\t'.join((i, 'icon', e['name'], e['icon'] +
                                  ' Button icon: one bold silhouette, readable at 64 px; no text.')))
        else:
            pre = '%s; ' % e['place']
            art.append('\t'.join((i, 'icon', e['name'], pre + e['icon'] + ' ' + e['palette'] +
                                  ' Button icon: one bold silhouette, readable at 64 px; no text.')))
            if e['kind'] == 'WW' or e.get('splash'):
                art.append('\t'.join((i, 'splash', e['name'], pre + e['splash'] + ' ' + e['palette'] +
                                      (' World Wonder' if e['kind'] == 'WW' else ' National Wonder') +
                                      ' splash; no readable text.')))
    write(os.path.join(WORK, 'art_%s.tsv' % B), '\n'.join(art) + '\n')
    return faults


def report(G, faults):
    from collections import Counter
    n = Counter(e['kind'] for e in G.SPEC)
    print('%s: %d items (ordinary %d, NW %d, WW %d)' % (G.BATCH, len(G.SPEC), n['ORD'], n['NW'], n['WW']))
    for e in G.SPEC:
        print('  %-3s %-40s %-34s %6d  %s' % (e['kind'], e['key'], e['tech'], price(e), e['summary']))
    for f in faults:
        print('FAULT ' + f)
    print('%s: %d text/shape fault(s)' % (G.BATCH, len(faults)))
    return 1 if faults else 0


def main(G):
    faults = write_all(G)
    return report(G, faults)
