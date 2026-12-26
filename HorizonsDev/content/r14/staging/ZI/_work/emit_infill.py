# -*- coding: ascii -*-
"""The writing half of the round-14 infill generators (gen_zi.py, gen_zj.py, gen_zk.py, gen_zn.py; one identical copy
in each batch's _work). Holds no names, numbers or texts: XML, GameText and the art table are written from the
generator's ONE table. Shape after HZ\\staging\\RK\\_work\\emit_rk.py (round 11, the model batch of R14_TOOLS A)."""
import io, os, re, sys

sys.dont_write_bytecode = True
TOOLS = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'tools'))
sys.path.insert(0, TOOLS)
import cost_r14  # noqa: E402  (read only: the house price of a technology)

EARTH = ['MAPCATEGORY_EARTH']
SPACE = ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_SOLAR_SYSTEM']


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


def bonuses(items):                            # PrereqBonuses (OR list, live form <Bonus>)
    return ('raw', [('Bonus', b) for b in items])


def specialists(pairs):
    return ('raw', [('SpecialistCount', [('SpecialistType', s), ('iSpecialistCount', n)]) for s, n in pairs])


def domain_prod(pairs):
    return ('raw', [('DomainProductionModifier', [('DomainType', d), ('iProductionModifier', n)]) for d, n in pairs])


def terrain_yields(pairs):
    return ('raw', [('TerrainYieldChange', [('TerrainType', t), ('YieldChanges', yields(*y))]) for t, y in pairs])


def bonus_yields(pairs):
    return ('raw', [('BonusYieldChange', [('BonusType', b), ('YieldChanges', yields(*y))]) for b, y in pairs])


def bonus_health(pairs):
    return ('raw', [('BonusHealthChange', [('BonusType', b), ('iHealthChange', n)]) for b, n in pairs])


def bonus_happy(pairs):
    return ('raw', [('BonusHappinessChange', [('BonusType', b), ('iHappinessChange', n)]) for b, n in pairs])


def free_bonus(pairs):
    return ('raw', [('ExtraFreeBonus', [('FreeBonus', b), ('iNumFreeBonuses', n)]) for b, n in pairs])


def heal(pairs):
    return ('raw', [('HealUnitCombatType', [('UnitCombatType', u), ('iHeal', n)]) for u, n in pairs])


def ucombat_xp(pairs):
    return ('raw', [('UnitCombatFreeExperience', [('UnitCombatType', u), ('iExperience', n)]) for u, n in pairs])


def ucombat_prod(pairs):
    return ('raw', [('UnitCombatProdModifier', [('UnitCombatProd', u), ('iUnitCombatProdModifier', n)])
                    for u, n in pairs])


def domain_xp(pairs):
    return ('raw', [('DomainFreeExperience', [('DomainType', d), ('iExperience', n)]) for d, n in pairs])


def pop_greater(n):                            # the ONE-TIME big-city gate (PRIMER 4.1)
    return ('raw', [('Greater', [('AttributeType', 'ATTRIBUTE_POPULATION'), ('Constant', n)])])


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
    p = cost_r14.price('REG', e['tech'])
    if p is None:
        raise SystemExit('no price for %s (%s)' % (e['key'], e['tech']))
    return int(p)


def is_space(e):
    return e['cats'] != EARTH


def building_xml(e):
    t = 'BUILDING_' + e['key']
    space = is_space(e)
    L = [('Type', t), ('MapCategoryTypes', [('MapCategoryType', c) for c in e['cats']]),
         ('Description', 'TXT_KEY_' + t), ('Civilopedia', 'TXT_KEY_' + t + '_PEDIA'),
         ('Strategy', 'TXT_KEY_' + t + '_STRATEGY'), ('Advisor', e['adv']), ('ArtDefineTag', 'ART_DEF_' + t),
         ('fVisibilityPriority', 1), ('PrereqTech', e['tech'])]
    obs = e.get('obs')
    if obs:
        L.append(('ObsoleteTech', obs[0]))
    L += e['gates']
    s = (1, 1, 1, 1) if space else e['sizes']
    L += [('iCost', price(e)), ('iCostSizeModifier', s[0]), ('iCostCountModifier', s[1]),
          ('iCostMaterialsModifier', s[2]), ('iCostComplexityModifier', s[3]),
          ('iHurryCostModifier', 10000 if space else 100)]
    L += e['eff']
    if e.get('gp'):
        L += [('GreatPeopleUnitType', e['gp'][0]), ('iGreatPeopleRateChange', e['gp'][1])]
    if obs:
        if obs[1]:
            L.append(('ObsoletesToBuilding', obs[1]))
        if obs[2]:
            L.append(('ReplacementBuildings', blist(obs[2])))
    L.append(('iAsset', 4))
    L.append(('Flavors', flavors(e['flav'])))
    L.append(('iConquestProb', 66 if space else 75))
    if e.get('once'):
        L.append(('Properties', oneprops(e['once'])))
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
    B, root, spec = G.BATCH, G.ROOT, G.SPEC
    keys = [e['key'] for e in spec]
    assert len(keys) == len(set(keys)), 'duplicate key'
    xml = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch %s (round 14 "Cavalcade", Part II infill %s): %d ordinary buildings on live '
           'pack technologies; generated by content/r14/staging/%s/_work/gen_%s.py - never edit by hand -->'
           % (B, G.PLAN_CODE, len(spec), B, B.lower()),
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
    for k, v in entries:
        txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % esc(v), '\t</TEXT>']
    txt += ['</Civ4GameText>', '']
    write(os.path.join(root, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_%s_CIV4GameText.xml' % B),
          '\n'.join(txt))

    art = ['id\tkind\tsubject\tbrief']
    for e in spec:
        i = 'hz_' + e['key'][len('HZ_'):].lower()
        art.append('\t'.join((i, 'icon', e['name'],
                              esc(e['icon'] + ' Button icon: one bold silhouette, readable at 64 px; no text.'))))
    write(os.path.join(root, '_work', 'art_%s.tsv' % B), '\n'.join(art) + '\n')
    return entries, art


def words(s):
    return len(s.split())


def report(G):
    print('%s: %d buildings' % (G.BATCH, len(G.SPEC)))
    for e in G.SPEC:
        pw = words(e['pedia'])
        flag = '' if 90 <= pw <= 160 or (is_space(e) and 60 <= pw <= 110) else '  PEDIA WORDS %d' % pw
        print('  %-38s %-36s %6d  %s%s' % (e['key'], e['tech'], price(e), e['summary'], flag))
