# -*- coding: ascii -*-
"""The writing half of a round-14 thread generator (gen_<b>.py) of r14-th6: XML and tables from the generator's ONE
table. Shape after HZ\\staging\\RK\\_work\\emit_rk.py (round 11, the thread model batch); round 14 has no tradition
promotion, no units, no re-homes, no Python. Holds no names, numbers or texts of its own. The same file sits in the
_work folder of JS, NP and NM."""
import io, os, re, sys

sys.dont_write_bytecode = True
HZ = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..', '..'))
T14 = os.path.join(HZ, 'content', 'r14', 'tools')
PLAN = os.path.join(HZ, 'content', 'r14', 'plan')
sys.path.insert(0, T14)
import cost_r14  # noqa: E402  (read-only: house prices)

EARTH = ['MAPCATEGORY_EARTH']
SPACE = ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_SOLAR_SYSTEM']


def read_tsv(path):
    lines = io.open(path, encoding='utf-8').read().splitlines()
    head = lines[0].split('\t')
    return [dict(zip(head, ln.split('\t'))) for ln in lines[1:] if ln.strip()]


def plan_techs(thread):
    return [d for d in read_tsv(os.path.join(PLAN, 'techs_r14.tsv')) if d['thread'] == thread]


def plan_buildings(thread):
    return [d for d in read_tsv(os.path.join(PLAN, 'thread_buildings_r14.tsv')) if d['thread'] == thread]


def cost(e):
    p = cost_r14.price({'REG': 'REG', 'NW': 'NW', 'WW': 'WW'}[e['kind']], e['tech'])
    if p is None:
        raise KeyError('no price for %s at %s' % (e['key'], e['tech']))
    return int(p)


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


def building_xml(e):
    t = 'BUILDING_' + e['key']
    space = e['cats'] != EARTH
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
    if e.get('obsolete'):                  # live order (Porcelain Workshop): gates, ObsoleteTech, ObsoletesTo, Replacement
        L.append(('ObsoleteTech', e['obsolete'][0]))
        L.append(('ObsoletesToBuilding', e['obsolete'][1]))
    if e.get('replaced_by'):
        L.append(('ReplacementBuildings', blist(e['replaced_by'])))
    s = e['sizes']
    if space and e['kind'] == 'NW':
        s = (s[0], 0, 0, s[3])
    L += [('iCost', cost(e)), ('iCostSizeModifier', s[0]), ('iCostCountModifier', s[1]),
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
    if e['props']:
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
    B, b = G.BATCH, G.BATCH.lower()
    root = G.ROOT
    names = dict((d['type'], d['name']) for d in plan_techs(G.BATCH))
    for e in G.SPEC:
        e.setdefault('cats', EARTH)
        e.setdefault('gp', None)
        e.setdefault('nuke', False)
    xml = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch %s (round 14 "Cavalcade", thread "%s") - %d ordinary buildings, %d World Wonders, '
           '%d National Wonder; generated by content/r14/staging/%s/_work/gen_%s.py -->' % (
               B, G.TITLE, sum(1 for e in G.SPEC if e['kind'] == 'REG'), sum(1 for e in G.SPEC if e['kind'] == 'WW'),
               sum(1 for e in G.SPEC if e['kind'] == 'NW'), B, b),
           '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">',
           '\t<BuildingInfos>']
    for e in G.SPEC:
        xml += building_xml(e)
    xml += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    write(os.path.join(root, 'Modules', 'Horizons', 'Horizons_%s_CIV4BuildingInfos.xml' % B), '\n'.join(xml))

    entries = []
    for t in G.ORDER:
        x = G.TECHS[t]
        base = 'TXT_KEY_' + t
        entries += [(base, names[t]), (base + '_PEDIA', x['pedia']), (base + '_QUOTE', x['quote']),
                    (base + '_STRATEGY', x['strategy'])]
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
        x = G.TECHS[t]
        rows.append('\t'.join((t, x['adv'], x['flavors'], x.get('effects', ''), x['quote_source'])))
    write(os.path.join(root, 'techs_%s.tsv' % B), '\n'.join(rows) + '\n')

    art = ['id\tkind\tsubject\tbrief']
    for t in G.ORDER:
        art.append('\t'.join(('hz_tech_' + t[len('TECH_HZ_'):].lower(), 'icon', names[t] + ' (technology)',
                              esc(G.TECHS[t]['icon'] + ' One bold object that reads at 48 pixels; no text.'))))
    for e in G.SPEC:
        i = 'hz_' + e['key'][len('HZ_'):].lower()
        art.append('\t'.join((i, 'icon', e['name'], esc(e['icon'] + ' Button icon: one bold silhouette, readable at 64 px; no text.'))))
        if e['kind'] != 'REG':
            label = 'World Wonder' if e['kind'] == 'WW' else 'National Wonder'
            art.append('\t'.join((i, 'splash', e['name'], esc(e['splash'] + ' %s splash; no readable text.' % label))))
    write(os.path.join(root, '_work', 'art_%s.tsv' % B), '\n'.join(art) + '\n')
    return entries, art


def report(G):
    entries, art = write_all(G)
    print('written: %d buildings, %d text entries, %d art rows' % (len(G.SPEC), len(entries), len(art) - 1))
    for e in G.SPEC:
        print('  %-3s %-44s %-32s %6d  %s' % (e['kind'], e['key'], e['tech'], cost(e), e['summary']))
    # plan coverage: every plan row present (Type, name, tech) or explained in G.PLAN_CHANGES
    mine = dict(('BUILDING_' + e['key'], e) for e in G.SPEC)
    for d in plan_buildings(G.BATCH):
        e = mine.get(d['type'])
        why = G.PLAN_CHANGES.get(d['type'])
        if e is None:
            print('PLAN ROW MISSING: %s %s%s' % (d['type'], d['name'], ' (explained: %s)' % why if why else ''))
        elif e['name'] != d['name'] or e['tech'] != d['tech']:
            print('PLAN ROW CHANGED: %s %r/%s -> %r/%s%s' % (d['type'], d['name'], d['tech'], e['name'], e['tech'],
                                                           ' (explained)' if why else ' NOT EXPLAINED'))
    for t, e in mine.items():
        if t not in set(d['type'] for d in plan_buildings(G.BATCH)):
            print('NOT IN PLAN: %s %s%s' % (t, e['name'], ' (explained)' if G.PLAN_CHANGES.get(t) else ' NOT EXPLAINED'))
    want = set(d['type'] for d in plan_techs(G.BATCH))
    if want != set(G.TECHS) or want != set(G.ORDER):
        print('TECHS NOT MATCHING THE PLAN: %s' % sorted(want ^ set(G.TECHS)))
    for e in G.SPEC:
        info = cost_r14.tech_info(e['tech'])
        if info is None or 'DISABLED' in info[3] or int(info[0]) < 40:
            print('BAD HOME: %s %s %s' % (e['key'], e['tech'], info))
