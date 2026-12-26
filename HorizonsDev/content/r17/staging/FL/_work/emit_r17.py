# -*- coding: ascii -*-
"""Writer of the round-17 "Mosaic" batches of author r17-a3 (FL, FR; one identical copy in each batch's _work).
Holds no names, numbers or texts: the batch's gen_<b>.py holds THE table. Shape after round 14's infill writer
(HZ\\staging\\ZI\\_work\\emit_infill.py, ordinary buildings) and wonder writer (HZ\\staging\\ZP\\_work\\wlib_r14w.py,
World Wonders); National Wonders after the staged round-14 capstones (HZ\\staging\\JD, iMaxPlayerInstances 1,
sizes 1/0/0/2, iAsset 6, bNeverCapture). Prices: content\\r17\\tools\\cost_r17.py (house rule at the technology's
cost_col; x1 / x2 / x6), imported read-only. Tags are sorted in the schema order of tools\\wonder_rebalance.py.

Item keys: key name kind (REG | NW | WW) tech adv flav [(FLAVOR, n)] gates [(tag, value)] eff [(tag, value)]
gp (unit, points) obs (tech, successor, [replacements]) props [(PROPERTY, per turn)] once [(PROPERTY, value)]
sizes (REG only) summary pedia strategy help(optional) icon splash(wonders) palette(wonders) place(wonders)."""
import io, os, re, sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
R17 = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(R17, 'tools'))
import cost_r17 as C  # noqa: E402  (read only)

W = C.W
EARTH = ['MAPCATEGORY_EARTH']


# ------------------------------------------------------------------ value helpers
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


def domain_prod(pairs):
    return ('raw', [('DomainProductionModifier', [('DomainType', d), ('iProductionModifier', n)]) for d, n in pairs])


def domain_xp(pairs):
    return ('raw', [('DomainFreeExperience', [('DomainType', d), ('iExperience', n)]) for d, n in pairs])


def ucombat_xp(pairs):
    return ('raw', [('UnitCombatFreeExperience', [('UnitCombatType', u), ('iExperience', n)]) for u, n in pairs])


def ucombat_prod(pairs):
    return ('raw', [('UnitCombatProdModifier', [('UnitCombatProd', u), ('iUnitCombatProdModifier', n)])
                    for u, n in pairs])


def terrain_yields(pairs):
    return ('raw', [('TerrainYieldChange', [('TerrainType', t), ('YieldChanges', yields(*y))]) for t, y in pairs])


def bonus_yield_mods(pairs):                  # +X percent of the CITY's yield while it has the bonus
    return ('raw', [('BonusYieldModifier', [('BonusType', b), ('YieldModifiers', yields(*y))]) for b, y in pairs])


def bonus_happy(pairs):
    return ('raw', [('BonusHappinessChange', [('BonusType', b), ('iHappinessChange', n)]) for b, n in pairs])


def bonus_health(pairs):
    return ('raw', [('BonusHealthChange', [('BonusType', b), ('iHealthChange', n)]) for b, n in pairs])


def bonus_prod(pairs):                        # production bonus toward THIS building (live misspelling)
    return ('raw', [('BonusProductionModifier', [('BonusType', b), ('iProductonModifier', n)]) for b, n in pairs])


def bld_extra_commerce(pairs):                # GlobalBuildingExtraCommerces: player-wide, per building of that type
    return ('raw', [('BuildingExtraCommerce', [('BuildingType', b), ('CommerceChanges', commerce(*c))])
                    for b, c in pairs])


def free_bonus(pairs):
    return ('raw', [('ExtraFreeBonus', [('FreeBonus', b), ('iNumFreeBonuses', n)]) for b, n in pairs])


def flavors(pairs):
    return ('raw', [('Flavor', [('FlavorType', 'FLAVOR_' + f), ('iFlavor', n)]) for f, n in pairs])


def props(pairs):
    return ('raw', [('PropertySource', [('PropertySourceType', 'PROPERTYSOURCE_CONSTANT'), ('PropertyType', 'PROPERTY_' + p),
                                        ('iAmountPerTurn', a)]) for p, a in pairs])


def oneprops(pairs):
    return ('raw', [('Property', [('PropertyType', 'PROPERTY_' + p), ('iPropertyValue', a)]) for p, a in pairs])


def terrain_gate(terrains):                   # PrereqOrTerrain: the city's vicinity (memory gotchas)
    return ('raw', [('PrereqTerrain', [('TerrainType', t), ('bPrereqTerrain', 1)]) for t in terrains])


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
        _ORDER.extend(W.schema_order())
    return _ORDER


def building_xml(e):
    t = 'BUILDING_' + e['key']
    k = e['kind']
    L = [('Type', t)]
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
    if k in ('WW', 'NW'):
        L.append(('MovieDefineTag', 'ART_DEF_MOVIE_' + e['key']))
    L += [('fVisibilityPriority', 1), ('PrereqTech', e['tech'])]
    obs = e.get('obs')
    if obs:
        L.append(('ObsoleteTech', obs[0]))
    L += e.get('gates', [])
    sizes = {'REG': e.get('sizes', (1, 1, 1, 1)), 'NW': (1, 0, 0, 2), 'WW': (2, 0, 1, 2)}[k]
    L += [('iCost', price(e)), ('iCostSizeModifier', sizes[0]), ('iCostCountModifier', sizes[1]),
          ('iCostMaterialsModifier', sizes[2]), ('iCostComplexityModifier', sizes[3]), ('iHurryCostModifier', 100)]
    L += e.get('eff', [])
    if e.get('gp'):
        L += [('GreatPeopleUnitType', e['gp'][0]), ('iGreatPeopleRateChange', e['gp'][1])]
    if obs:
        if obs[1]:
            L.append(('ObsoletesToBuilding', obs[1]))
        if obs[2]:
            L.append(('ReplacementBuildings', blist(obs[2])))
    L.append(('iAsset', {'REG': 4, 'NW': 6, 'WW': 10}[k]))
    L.append(('Flavors', flavors(e['flav'])))
    if k == 'REG':
        L.append(('iConquestProb', 75))
    elif k == 'WW':
        L += [('iConquestProb', 100), ('bNukeImmune', 1)]
    else:
        L.append(('bNeverCapture', 1))
    if e.get('once'):
        L.append(('Properties', oneprops(e['once'])))
    if e.get('props'):
        L.append(('PropertyManipulators', props(e['props'])))
    # schema order (PrereqOrTerrain is engine-read but missing from the schema list: kept after the gates)
    ORD = order()
    tags = [g for g, _ in L]
    assert len(tags) == len(set(tags)), (e['key'], tags)
    # engine-read tags that live content uses but the schema list of wonder_rebalance lacks (ZI used them too)
    extra = ('PrereqOrTerrain', 'TerrainYieldChanges', 'SeaPlotYieldChanges', 'bFreshWater')
    missing = [g for g in tags if g not in ORD and g not in extra]
    assert not missing, (e['key'], missing)
    keyed, last = [], -1.0
    for g, v in L:
        last = float(ORD.index(g)) if g in ORD else last + 0.01
        keyed.append((last, g, v))
    keyed.sort(key=lambda x: x[0])
    out = ['\t\t<BuildingInfo>']
    for _, g, v in keyed:
        emit_value(out, 3, g, v)
    out.append('\t\t</BuildingInfo>')
    return out


def write(path, text):
    d = os.path.dirname(path)
    if not os.path.isdir(d):
        os.makedirs(d)
    with io.open(path, 'w', encoding='ascii', newline='\n') as f:
        f.write(text)


KIND_WORD = {'REG': 'ordinary building', 'NW': 'National Wonder', 'WW': 'World Wonder'}


def write_all(G):
    B, spec = G.BATCH, G.SPEC
    root = os.path.dirname(os.path.dirname(os.path.abspath(G.__file__)))
    keys = [e['key'] for e in spec]
    assert len(keys) == len(set(keys)), 'duplicate key'
    n = {k: sum(1 for e in spec if e['kind'] == k) for k in ('REG', 'NW', 'WW')}
    xml = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch %s (round 17 "Mosaic", %s): %d ordinary buildings, %d National Wonders, %d '
           'World Wonders on thin technologies; generated by content/r17/staging/%s/_work/gen_%s.py - never edit by '
           'hand -->' % (B, G.TITLE, n['REG'], n['NW'], n['WW'], B, B.lower()),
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
        entries += [(t, e['name']), (t + '_PEDIA', e['pedia']), (t + '_STRATEGY', e['strategy'])]
        if e.get('help'):
            entries.append((t + '_HELP', e['help']))
    for k, v in entries:
        txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % esc(v), '\t</TEXT>']
    txt += ['</Civ4GameText>', '']
    write(os.path.join(root, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_%s_CIV4GameText.xml' % B),
          '\n'.join(txt))

    art = ['id\tkind\tsubject\tbrief']
    for e in spec:
        i = 'hz_' + e['key'][len('HZ_'):].lower()
        if e['kind'] == 'REG':
            art.append('\t'.join((i, 'icon', e['name'],
                                  esc(e['icon'] + ' Button icon: one bold silhouette, readable at 64 px; no text.'))))
        else:
            pre = '%s; %s; ' % (G.ERA_WORD, e['place'])
            art.append('\t'.join((i, 'icon', e['name'], esc(pre + e['icon'] + ' ' + e['palette'] +
                                                            ' Button icon: one bold silhouette, readable at 64 px; no text.'))))
            art.append('\t'.join((i, 'splash', e['name'], esc(pre + e['splash'] + ' ' + e['palette'] +
                                                              ' %s splash; no readable text.' % KIND_WORD[e['kind']]))))
    write(os.path.join(root, '_work', 'art_%s.tsv' % B), '\n'.join(art) + '\n')

    # button art defines, form of Assets\Modules\Horizons\Horizons_ST_CIV4ArtDefines_Building.xml (R17_TOOLS.md)
    ad = ['<?xml version="1.0"?>',
          '<!-- Horizons module, batch %s (round 17): buttons of the %d buildings (request table _work/art_%s.tsv). '
          'Generated by _work/gen_%s.py. -->' % (B, len(spec), B, B.lower()),
          '<Civ4ArtDefines xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
          'xsi:noNamespaceSchemaLocation="..\\..\\Xml\\Schema\\Caveman2Cosmos.xsd">',
          '\t<BuildingArtInfos>']
    for e in spec:
        i = 'hz_' + e['key'][len('HZ_'):].lower()
        ad += ['\t\t<BuildingArtInfo>', '\t\t\t<Type>ART_DEF_BUILDING_%s</Type>' % e['key'], '\t\t\t<LSystem/>',
               '\t\t\t<bAnimated>0</bAnimated>', '\t\t\t<fScale>0</fScale>', '\t\t\t<fInterfaceScale>0</fInterfaceScale>',
               '\t\t\t<NIF/>', '\t\t\t<KFM/>', '\t\t\t<Button>Art/Interface/Buttons/Horizons/%s.dds</Button>' % i,
               '\t\t</BuildingArtInfo>']
    ad += ['\t</BuildingArtInfos>', '</Civ4ArtDefines>', '']
    write(os.path.join(root, 'Modules', 'Horizons', 'Horizons_%s_CIV4ArtDefines_Building.xml' % B), '\n'.join(ad))
    return entries, art


def text_faults(e):
    bad = []
    for kind, s in (('name', e['name']), ('pedia', e['pedia']), ('strategy', e['strategy']),
                    ('help', e.get('help', '')), ('icon', e['icon']), ('splash', e.get('splash', ''))):
        if any(ord(ch) > 127 for ch in s):
            bad.append('%s non-ASCII' % kind)
        for ch in ('%', '<', '>', '--', '&'):
            if ch in s:
                bad.append('%s contains %r' % (kind, ch))
    if ':' in e['name']:
        bad.append("':' in the name")
    n = len(e['pedia'].split())
    if not 90 <= n <= 160:
        bad.append('pedia %d words (90-160)' % n)
    ns = len(re.findall(r'[.!?](\s|$)', e['strategy']))
    if not 1 <= ns <= 2:
        bad.append('strategy %d sentences' % ns)
    if re.search(r'\d', e['strategy']):
        bad.append('digit in strategy')
    if e['kind'] != 'REG' and not e.get('splash'):
        bad.append('wonder without splash brief')
    return ['%s: %s' % (e['key'], b) for b in bad]


def report(G):
    faults = []
    print('%s: %d items (%s)' % (G.BATCH, len(G.SPEC), ', '.join('%s %d' % (k, sum(1 for e in G.SPEC if e['kind'] == k))
                                                                  for k in ('REG', 'NW', 'WW'))))
    for e in G.SPEC:
        faults += text_faults(e)
        print('  %-3s %-36s %-30s %6d  %s' % (e['kind'], e['key'], e['tech'], price(e), e['summary']))
    for f in faults:
        print('FAULT ' + f)
    print('%s: %d text fault(s)' % (G.BATCH, len(faults)))
    return 1 if faults else 0
