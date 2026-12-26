# -*- coding: ascii -*-
"""The writing and checking half of the round-15 XML generators gen_lh.py and gen_lw.py (r15-xml). An identical
copy sits in LH\\_work and LW\\_work. It holds no names, numbers or texts of its own: the batch's gen_<b>.py holds THE
table and calls run(G). Shape: round 14's emit_r14t.py (content\\r14\\staging\\NF\\_work) and, for the project, round
8's DV (HZ\\staging\\DV\\Modules\\Horizons\\Horizons_DV_CIV4ProjectInfo.xml).

Prices: the house table HZ\\survey\\house_cost_rule.txt at the plan's cost_col (content\\r15\\plan\\techs_r15.tsv),
x1 ordinary, x2 National Wonder, x6 World Wonder, x8 project (PRIMER_R11 3 "Costs", 4.13). Wonder strength:
tools\\wonder_rebalance.py value() against content\\balance\\era_targets.tsv (read-only import, no bytecode).

Writes (B = content\\r15\\staging\\<B>):
  B\\Modules\\Horizons\\Horizons_<B>_CIV4BuildingInfos.xml       (if the batch has buildings)
  B\\Modules\\Horizons\\Horizons_<B>_CIV4ProjectInfo.xml         (if the batch has projects)
  B\\XML\\GameText\\Modules\\Horizons\\Horizons_<B>_CIV4GameText.xml
  B\\_work\\art_<B>.tsv     id kind subject brief
and checks (exit 1 on a failure): every plan row of the batch present (or in G.ABSENT with a reason), Type, name,
kind and technology equal to the plan's, price = house price, wonder value inside 1.0-1.6 x the era median, texts
ASCII without percent sign / markup / colon in a name, word windows, strategy without digits.
"""
import io, os, re, sys
import xml.etree.ElementTree as ET

sys.dont_write_bytecode = True
WORK = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(WORK)
R15 = os.path.dirname(os.path.dirname(OUT))
HZ = os.path.dirname(os.path.dirname(R15))
sys.path.insert(0, os.path.join(HZ, 'tools'))
import wonder_rebalance as WR  # noqa: E402

EARTH = ['MAPCATEGORY_EARTH']
SPACE = ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_SOLAR_SYSTEM']
EVERYWHERE = ['MAPCATEGORY_EARTH', 'MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_SOLAR_SYSTEM']
MULT = {'REG': 1, 'NW': 2, 'WW': 6, 'PROJECT': 8}
ERA = {'TRANSHUMAN': 'C2C_ERA_TRANSHUMAN', 'GALACTIC': 'C2C_ERA_GALACTIC'}
FAIL = []


# ------------------------------------------------------------------ value helpers used by the tables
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


def specialists(pairs):
    return ('raw', [('SpecialistCount', [('SpecialistType', s), ('iSpecialistCount', n)]) for s, n in pairs])


def flavors(pairs):
    return ('raw', [('Flavor', [('FlavorType', 'FLAVOR_' + f), ('iFlavor', n)]) for f, n in pairs])


def props(pairs):
    return ('raw', [('PropertySource', [('PropertySourceType', 'PROPERTYSOURCE_CONSTANT'), ('PropertyType', 'PROPERTY_' + p),
                                        ('iAmountPerTurn', a)]) for p, a in pairs])


# ------------------------------------------------------------------ plan and prices
def tsv(path):
    rows = [l.split('\t') for l in io.open(path, encoding='utf-8').read().splitlines() if l.strip()]
    return [dict(zip(rows[0], r)) for r in rows[1:]]


TECHS = dict((d['type'], d) for d in tsv(os.path.join(R15, 'plan', 'techs_r15.tsv')))
ITEMS = tsv(os.path.join(R15, 'plan', 'items_r15.tsv'))


def house_base():
    base = {}
    for line in io.open(os.path.join(HZ, 'survey', 'house_cost_rule.txt'), encoding='utf-8'):
        p = line.rstrip('\n').split('\t')
        if len(p) >= 3 and p[0].isdigit() and p[2].isdigit():
            base[int(p[0])] = int(p[2])
    return base


BASE = house_base()


def price(kind, tech):
    t = TECHS.get(tech)
    if t is None:
        FAIL.append('technology %s is not a round-15 plan technology (no price)' % tech)
        return 0
    return BASE[int(t['cost_col'])] * MULT[kind]


# ------------------------------------------------------------------ XML
def esc(s, where=''):
    if re.search(r'[<>&%]', s):
        FAIL.append('markup or percent sign in %s: %s' % (where, s[:80]))
    try:
        s.encode('ascii')
    except UnicodeEncodeError:
        FAIL.append('non-ASCII in %s' % where)
    return s


def emit_value(out, ind, tag, v):
    t = '\t' * ind
    if isinstance(v, tuple) and v[0] == 'list':
        out.append('%s<%s>' % (t, tag))
        for x in v[2]:
            out.append('%s\t<%s>%s</%s>' % (t, v[1], x, v[1]))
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
    return 'MAPCATEGORY_EARTH' not in e['cats']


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
    if e['kind'] == 'WW':  # splash only for World Wonders (BATCHES: LH has buttons only)
        L.append(('MovieDefineTag', 'ART_DEF_MOVIE_' + e['key']))
    L += [('fVisibilityPriority', 1), ('PrereqTech', e['tech'])]
    L += e['gates']
    s = e['sizes']
    if space and e['kind'] in ('NW', 'WW'):
        s = (s[0], 0, 0, s[3])
    L += [('iCost', price(e['kind'], e['tech'])), ('iCostSizeModifier', s[0]), ('iCostCountModifier', s[1]),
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


def project_xml(p):
    t = 'PROJECT_' + p['key']
    L = [('Type', t), ('Description', 'TXT_KEY_' + t), ('Civilopedia', 'TXT_KEY_' + t + '_PEDIA'),
         ('Strategy', 'TXT_KEY_' + t + '_STRATEGY'), ('TechPrereq', p['tech']), ('iMaxTeamInstances', 1),
         ('iCost', price('PROJECT', p['tech'])), ('Button', 'Art/Interface/Buttons/Horizons/%s.dds' % art_id(p))]
    L += p['eff']
    L.append(('MapCategoryTypes', [('MapCategoryType', c) for c in p['cats']]))
    out = ['\t\t<ProjectInfo>']
    for tag, v in L:
        emit_value(out, 3, tag, v)
    out.append('\t\t</ProjectInfo>')
    return out


def value_of(e):
    """wonder_rebalance value per turn of the emitted entry, and the era target per 1,000 hammers"""
    root = ET.fromstring('\n'.join(building_xml(e)))
    k = WR.kids(root)
    era = ERA[TECHS[e['tech']]['era']]
    v = WR.value(k, WR.era_index(era))
    v = sum(v[1].values()) if isinstance(v, tuple) else v
    targets = dict((d['era'], float(d['core_median'])) for d in tsv(os.path.join(HZ, 'content', 'balance', 'era_targets.tsv')))
    return v, targets[era]


def art_id(e):
    if e.get('project'):
        return 'hz_proj_' + e['key'][len('HZ_'):].lower()
    return 'hz_' + e['key'][len('HZ_'):].lower()


def write(path, text):
    d = os.path.dirname(path)
    if not os.path.isdir(d):
        os.makedirs(d)
    io.open(path, 'w', encoding='ascii', newline='\n').write(text)


# ------------------------------------------------------------------ checks
def words(s):
    return len(s.split())


def check_text(G):
    for e in G.SPEC + G.PROJECTS:
        n = words(e['pedia'])
        lo, hi = (60, 110) if (not e.get('project') and is_space(e) and e['kind'] == 'REG') else (90, 160)
        if not lo <= n <= hi:
            FAIL.append('pedia %s: %d words (%d-%d)' % (e['key'], n, lo, hi))
        if re.search(r'\d', e['strategy']):
            FAIL.append('strategy %s has a digit' % e['key'])
        if len(re.findall(r'[.!?](\s|$)', e['strategy'])) > 2:
            FAIL.append('strategy %s: more than two sentences' % e['key'])
        if ':' in e['name']:
            FAIL.append('colon in name %s' % e['key'])
        for w in getattr(G, 'LIVING', []):
            for f in ('pedia', 'strategy', 'name'):
                if w in e[f]:
                    FAIL.append('%s %s names a living person: %s' % (e['key'], f, w))


KINDS = {'building': 'REG', 'national wonder': 'NW', 'world wonder': 'WW', 'team project': 'PROJECT'}


def check_plan(G):
    mine = dict((d['type'], d) for d in ITEMS if d['batch'] == G.BATCH)
    have = dict(('BUILDING_' + e['key'], e) for e in G.SPEC)
    have.update(('PROJECT_' + p['key'], p) for p in G.PROJECTS)
    for t, d in sorted(mine.items()):
        if t not in have:
            if t not in G.ABSENT:
                FAIL.append('plan row missing: %s' % t)
            continue
        e = have[t]
        kind = 'PROJECT' if e.get('project') else e['kind']
        if KINDS.get(d['kind']) != kind:
            FAIL.append('%s kind %s, plan %s' % (t, kind, d['kind']))
        if d['tech'] != e['tech']:
            FAIL.append('%s on %s, plan %s' % (t, e['tech'], d['tech']))
        if d['name'] != e['name']:
            FAIL.append('%s name %r, plan %r (say why in the notes)' % (t, e['name'], d['name']))
    for t in have:
        if t not in mine:
            FAIL.append('%s is not a plan row of batch %s' % (t, G.BATCH))
    for e in G.SPEC + G.PROJECTS:
        col = int(TECHS[e['tech']]['col_live']) if e['tech'] in TECHS else 0
        if col < 171:
            FAIL.append('%s: technology column %d (nothing of round 15 before 171)' % (e['key'], col))


# ------------------------------------------------------------------ run
def run(G):
    B = G.BATCH
    if G.SPEC:
        xml = ["<?xml version='1.0' encoding='UTF-8'?>",
               '<!-- Horizons module, batch %s (round 15 "The Long Voyages", %s): %d ordinary buildings, %d National Wonders, '
               '%d World Wonders; generated by content/r15/staging/%s/_work/gen_%s.py -->' % (
                   B, G.TITLE, sum(1 for e in G.SPEC if e['kind'] == 'REG'), sum(1 for e in G.SPEC if e['kind'] == 'NW'),
                   sum(1 for e in G.SPEC if e['kind'] == 'WW'), B, B.lower()),
               '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">',
               '\t<BuildingInfos>']
        for e in G.SPEC:
            xml += building_xml(e)
        xml += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
        write(os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_%s_CIV4BuildingInfos.xml' % B), '\n'.join(xml))
    if G.PROJECTS:
        xml = ["<?xml version='1.0' encoding='UTF-8'?>",
               '<!-- Horizons module, batch %s (round 15 "The Long Voyages", %s): %d team project(s); short tag list of '
               'ENGINE_FACTS_R8_ENDGAME 4b; generated by content/r15/staging/%s/_work/gen_%s.py -->' % (
                   B, G.TITLE, len(G.PROJECTS), B, B.lower()),
               '<Civ4ProjectInfo xmlns="x-schema:../../XML/Schema/C2C_CIV4GameInfoSchema.xml">',
               '\t<ProjectInfos>']
        for p in G.PROJECTS:
            xml += project_xml(p)
        xml += ['\t</ProjectInfos>', '</Civ4ProjectInfo>', '']
        write(os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_%s_CIV4ProjectInfo.xml' % B), '\n'.join(xml))

    entries = []
    for e in G.SPEC:
        k = 'TXT_KEY_BUILDING_' + e['key']
        entries += [(k, e['name']), (k + '_PEDIA', e['pedia']), (k + '_STRATEGY', e['strategy'])]
    for p in G.PROJECTS:
        k = 'TXT_KEY_PROJECT_' + p['key']
        entries += [(k, p['name']), (k + '_PEDIA', p['pedia']), (k + '_STRATEGY', p['strategy'])]
    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, v in entries:
        txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % esc(v, k), '\t</TEXT>']
    txt += ['</Civ4GameText>', '']
    write(os.path.join(OUT, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_%s_CIV4GameText.xml' % B), '\n'.join(txt))

    art = ['id\tkind\tsubject\tbrief']
    for e in G.SPEC:
        i = art_id(e)
        art.append('\t'.join((i, 'icon', e['name'], esc(e['icon'] + ' Button icon: one bold silhouette, readable at 64 px; no text.', i))))
        if e['kind'] == 'WW':
            art.append('\t'.join((i, 'splash', e['name'], esc(e['splash'] + ' World Wonder splash; no readable text.', i))))
    for p in G.PROJECTS:
        i = art_id(p)
        art.append('\t'.join((i, 'icon', p['name'] + ' (project)', esc(p['icon'] + ' Project button, readable at 64 px; no text.', i))))
    write(os.path.join(WORK, 'art_%s.tsv' % B), '\n'.join(art) + '\n')

    check_text(G)
    check_plan(G)
    print('batch %s: %d buildings, %d projects, %d text entries, %d art rows' % (
        B, len(G.SPEC), len(G.PROJECTS), len(entries), len(art) - 1))
    for e in G.SPEC:
        cost = price(e['kind'], e['tech'])
        v, target = value_of(e)
        per = v * 1000.0 / cost if cost else 0
        note = ''
        if e['kind'] == 'WW':
            r = per / target
            note = 'WW ratio %.2f of the era median %.2f' % (r, target)
            if r < 1.0 or r > 1.6:
                FAIL.append('%s: World Wonder value %.2f per 1,000 = %.2f x the era median (1.0-1.6)' % (e['key'], per, r))
        print('  %-3s %-36s %-36s col %-3s %6d  value %6.1f = %5.2f/1000  %s' % (
            e['kind'], e['key'], e['tech'], TECHS[e['tech']]['col_live'], cost, v, per, note))
        print('        %s' % e['summary'])
    for p in G.PROJECTS:
        print('  PRJ %-36s %-36s col %-3s %6d  %s' % (p['key'], p['tech'], TECHS[p['tech']]['col_live'],
                                                    price('PROJECT', p['tech']), p['summary']))
    for f in FAIL:
        print('FAIL ' + f)
    print('own checks: %d failure(s)' % len(FAIL))
    return 1 if FAIL else 0
