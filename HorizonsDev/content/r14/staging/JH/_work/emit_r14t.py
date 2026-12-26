# -*- coding: ascii -*-
"""The writing half of a round-14 thread generator (r14-th3; after staging/RK/_work/emit_rk.py). Imported by
gen_<b>.py only; it holds no names, numbers or texts of its own. Prices come from content/r14/tools/cost_r14.py
(house table at the technology's cost_col: ordinary x1, National Wonder / capstone x2, World Wonder x6); tags are
written in the order of the live BuildingInfo schema (C2C_CIV4BuildingsSchema.xml, an XDR "seq" content model)."""
import io, json, os, re, sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
BATCH_DIR = os.path.dirname(HERE)
R14 = os.path.dirname(os.path.dirname(BATCH_DIR))
HZ = os.path.dirname(os.path.dirname(R14))
TOOLS14 = os.path.join(R14, 'tools')
sys.path.insert(0, TOOLS14)
import cost_r14 as C  # noqa: E402   (read-only: prices, plan reader)
import hz_r14  # noqa: E402
W = C.W                                                   # tools/wonder_rebalance.py (read-only)

ORDER = W.schema_order()
# tags the live corpus uses in BuildingInfo but the schema's BuildingInfo list does not name (the C2C loader reads them
# by name): written where live entries put them - PrereqOrTerrain after PrereqBonuses (core Observatory),
# BuildingProductionModifiers after iMilitaryProductionModifier (core buildings)
for _t, _after in (('PrereqOrTerrain', 'PrereqBonuses'), ('BuildingProductionModifiers', 'iMilitaryProductionModifier')):
    if _t not in ORDER:
        ORDER.insert(ORDER.index(_after) + 1, _t)
EARTH = ['MAPCATEGORY_EARTH']
SPACE = ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_SOLAR_SYSTEM']
MULT = {'REG': 'REG', 'NW': 'NW', 'WW': 'WW'}


def plan_techs(code):
    """the plan rows of the thread, in column order"""
    rows = [r for r in hz_r14.read_tsv(os.path.join(R14, 'plan', 'techs_r14.tsv')) if r.get('thread') == code]
    return sorted(rows, key=lambda r: (int(r['x_new']), int(r['y'])))


def price(e):
    p = C.price(e['kind'], e['tech'])
    if p is None:
        raise SystemExit('no price for %s at %s' % (e['key'], e['tech']))
    return p


def esc(s):
    assert not re.search(r'[<>&%]', s), s
    s.encode('ascii')
    return s


# ------------------------------------------------------------------ value helpers (CL / RZ / RK pattern)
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


def bonuses(items):
    return ('raw', [('Bonus', b) for b in items])


def flavors(pairs):
    return ('raw', [('Flavor', [('FlavorType', 'FLAVOR_' + f), ('iFlavor', n)]) for f, n in pairs])


def props(pairs):
    return ('raw', [('PropertySource', [('PropertySourceType', 'PROPERTYSOURCE_CONSTANT'), ('PropertyType', 'PROPERTY_' + p),
                                        ('iAmountPerTurn', a)]) for p, a in pairs])


def domain_xp(pairs):
    return ('raw', [('DomainFreeExperience', [('DomainType', 'DOMAIN_' + d), ('iExperience', n)]) for d, n in pairs])


def domain_prod(pairs):
    return ('raw', [('DomainProductionModifier', [('DomainType', 'DOMAIN_' + d), ('iProductionModifier', n)])
                    for d, n in pairs])


def bprod(pairs):
    return ('raw', [('BuildingProductionModifier', [('BuildingType', b), ('iProductionModifier', n)]) for b, n in pairs])


def terrain_or(items):
    return ('raw', [('PrereqTerrain', [('TerrainType', t), ('bPrereqTerrain', 1)]) for t in items])


def terrain_yields(pairs):
    return ('raw', [('TerrainYieldChange', [('TerrainType', t), ('YieldChanges', yields(*y))]) for t, y in pairs])


def tech_commerce(pairs):
    """hundredths of commerce per building once a later technology is known"""
    return ('raw', [('TechCommerceChange', [('TechType', t), ('CommercePercents', ('list', 'iCommercePercent', trim(list(c))))])
                    for t, c in pairs])


def heal(pairs):
    return ('raw', [('HealUnitCombatType', [('UnitCombatType', u), ('iHeal', n)]) for u, n in pairs])


def culture_doubling(n):
    return [('CommerceChangeDoubleTimes', commerce(0, 0, 1000))] if n else []


# ------------------------------------------------------------------ XML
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


def is_space(e):
    return e['cats'] != EARTH


def building_xml(e):
    t = 'BUILDING_' + e['key']
    space = is_space(e)
    L = [('Type', t)]
    if e['kind'] == 'WW':
        L.append(('iMaxGlobalInstances', 1))
    elif e['kind'] == 'NW':
        L.append(('iMaxPlayerInstances', 1))
    L.append(('MapCategoryTypes', [('MapCategoryType', c) for c in e['cats']]))
    L += [('Description', 'TXT_KEY_' + t), ('Civilopedia', 'TXT_KEY_' + t + '_PEDIA'),
          ('Strategy', 'TXT_KEY_' + t + '_STRATEGY'), ('Advisor', e['adv']), ('ArtDefineTag', 'ART_DEF_' + t)]
    if e['kind'] != 'REG':
        L.append(('MovieDefineTag', 'ART_DEF_MOVIE_' + e['key']))
    L += [('fVisibilityPriority', 1), ('PrereqTech', e['tech'])]
    L += e['gates']
    s = e['sizes']
    if space and e['kind'] == 'NW':
        s = (s[0], 0, 0, s[3])
    L += [('iCost', price(e)), ('iCostSizeModifier', s[0]), ('iCostCountModifier', s[1]),
          ('iCostMaterialsModifier', s[2]), ('iCostComplexityModifier', s[3]),
          ('iHurryCostModifier', 10000 if space else 100)]
    L += e['eff']
    if e.get('gp'):
        L += [('GreatPeopleUnitType', e['gp'][0]), ('iGreatPeopleRateChange', e['gp'][1])]
    L.append(('iAsset', 20 if (space and e['kind'] == 'WW') else {'WW': 10, 'NW': 6, 'REG': 4}[e['kind']]))
    L.append(('Flavors', flavors(e['flav'])))
    if e['kind'] == 'WW':
        L.append(('iConquestProb', 100))
    elif e['kind'] == 'NW':
        L.append(('bNeverCapture', 1))
    else:
        L.append(('iConquestProb', 66 if space else 75))
    if e.get('nuke'):
        L.append(('bNukeImmune', 1))
    if e.get('into'):                       # chain inside the thread: obsolete at the successor's technology
        succ, otech = e['into']
        L += [('ObsoleteTech', otech), ('ObsoletesToBuilding', succ), ('ReplacementBuildings', blist([succ]))]
    if e['props']:
        L.append(('PropertyManipulators', props(e['props'])))
    seen = set()
    for tag, _ in L:
        if tag not in ORDER:
            raise SystemExit('%s: tag %s is not in the BuildingInfo schema' % (t, tag))
        if tag in seen:
            raise SystemExit('%s: tag %s twice' % (t, tag))
        seen.add(tag)
    L.sort(key=lambda tv: ORDER.index(tv[0]))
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


def text_entries(G):
    out = []
    for r in G.PLAN:
        t = r['type']
        adv, fl, effx, qs, pedia, quote, strat, icon = G.TECHS[t]
        base = 'TXT_KEY_' + t
        out += [(base, r['name']), (base + '_PEDIA', pedia), (base + '_QUOTE', quote), (base + '_STRATEGY', strat)]
    for e in G.SPEC:
        t = 'TXT_KEY_BUILDING_' + e['key']
        out += [(t, e['name']), (t + '_PEDIA', e['pedia']), (t + '_STRATEGY', e['strategy'])]
    return out


def write_all(G):
    B, D = G.CODE, BATCH_DIR
    xml = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch %s (round 14 "Cavalcade", thread "%s"): %d ordinary buildings, %d World Wonders, '
           '%d National Wonder; generated by content/r14/staging/%s/_work/gen_%s.py -->' % (
               B, G.TITLE, sum(1 for e in G.SPEC if e['kind'] == 'REG'), sum(1 for e in G.SPEC if e['kind'] == 'WW'),
               sum(1 for e in G.SPEC if e['kind'] == 'NW'), B, B.lower()),
           '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">',
           '\t<BuildingInfos>']
    for e in G.SPEC:
        xml += building_xml(e)
    xml += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    write(os.path.join(D, 'Modules', 'Horizons', 'Horizons_%s_CIV4BuildingInfos.xml' % B), '\n'.join(xml))

    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    entries = text_entries(G)
    for k, v in entries:
        txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % esc(v), '\t</TEXT>']
    txt += ['</Civ4GameText>', '']
    write(os.path.join(D, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_%s_CIV4GameText.xml' % B), '\n'.join(txt))

    rows = ['type\tadvisor\tflavors\teffects\tquote_source']
    for r in G.PLAN:
        adv, fl, effx, qs = G.TECHS[r['type']][:4]
        rows.append('\t'.join((r['type'], adv, fl, effx, qs)))
    write(os.path.join(D, 'techs_%s.tsv' % B), '\n'.join(rows) + '\n')

    art = ['id\tkind\tsubject\tbrief']
    for r in G.PLAN:
        art.append('\t'.join(('hz_tech_' + r['type'][len('TECH_HZ_'):].lower(), 'icon', r['name'] + ' (technology)',
                              esc(G.TECHS[r['type']][7] + ' One bold object that reads at 48 pixels; no text.'))))
    for e in G.SPEC:
        i = 'hz_' + e['key'][len('HZ_'):].lower()
        art.append('\t'.join((i, 'icon', e['name'], esc(e['icon'] + ' Button icon: one bold silhouette, readable at 64 px; no text.'))))
        if e['kind'] != 'REG':
            label = 'World Wonder' if e['kind'] == 'WW' else 'National Wonder'
            art.append('\t'.join((i, 'splash', e['name'], esc(e['splash'] + ' %s splash; no readable text.' % label))))
    write(os.path.join(D, 'art_%s.tsv' % B), '\n'.join(art) + '\n')
    return entries, art


def report(G):
    """one line per item, the model value of every wonder against its target"""
    tg = C.targets()
    for e in G.SPEC:
        line = '  %-3s %-40s %-34s %6d  %s' % (e['kind'], e['key'], e['tech'], price(e), e['summary'])
        print(line)
