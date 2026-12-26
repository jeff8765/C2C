# -*- coding: ascii -*-
"""The writing and checking half of the round-14 thread generators gen_nf.py, gen_nh.py, gen_nk.py (r14-th8).
An identical copy sits in each batch's _work folder. It holds no names, numbers or texts of its own: the batch's
gen_<b>.py holds THE table and calls run(G). Shape: the round-11 model batch HZ\\staging\\RK (_work\\emit_rk.py);
prices: content\\r14\\tools\\cost_r14.py (read-only import, no bytecode written).

Writes (B = content\\r14\\staging\\<B>):
  B\\Modules\\Horizons\\Horizons_<B>_CIV4BuildingInfos.xml
  B\\XML\\GameText\\Modules\\Horizons\\Horizons_<B>_CIV4GameText.xml   (buildings + the four texts of each technology)
  B\\techs_<B>.tsv          type advisor flavors effects quote_source (PRIMER_R11 1 / 3)
  B\\_work\\art_<B>.tsv     id kind subject brief (icon per technology and building, splash per wonder)
and checks (exit 1 on a failure): every plan row of the thread present (or listed in G.ABSENT with a reason), the
technologies equal to the plan's, every home column 40 or later, price = house price, chains inside the batch,
texts ASCII without percent sign / markup / colon in a name, word windows, strategy without digits.
"""
import io, os, re, sys

sys.dont_write_bytecode = True
WORK = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(WORK)
R14 = os.path.dirname(os.path.dirname(OUT))
sys.path.insert(0, os.path.join(R14, 'tools'))
import cost_r14 as C  # noqa: E402
import hz_r14  # noqa: E402
import wonder_rebalance as WR  # noqa: E402

EARTH = ['MAPCATEGORY_EARTH']
SPACE = ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_SOLAR_SYSTEM']
EVERYWHERE = ['MAPCATEGORY_EARTH', 'MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_SOLAR_SYSTEM']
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


def gbec(pairs):
    return ('raw', [('BuildingExtraCommerce', [('BuildingType', b), ('CommerceChanges', commerce(*c))]) for b, c in pairs])


def amount(pairs):
    return ('raw', [('PrereqBuilding', [('BuildingType', b), ('iNumBuildingNeeded', n)]) for b, n in pairs])


def specialists(pairs):
    return ('raw', [('SpecialistCount', [('SpecialistType', s), ('iSpecialistCount', n)]) for s, n in pairs])


def bonuses(items):                           # PrereqBonuses: any one of them (OR list, as live core buildings)
    return ('raw', [('Bonus', b) for b in items])


def domain_xp(pairs):
    return ('raw', [('DomainFreeExperience', [('DomainType', d), ('iExperience', n)]) for d, n in pairs])


def domain_prod(pairs):
    return ('raw', [('DomainProductionModifier', [('DomainType', d), ('iProductionModifier', n)]) for d, n in pairs])


def flavors(pairs):
    return ('raw', [('Flavor', [('FlavorType', 'FLAVOR_' + f), ('iFlavor', n)]) for f, n in pairs])


def props(pairs):
    return ('raw', [('PropertySource', [('PropertySourceType', 'PROPERTYSOURCE_CONSTANT'), ('PropertyType', 'PROPERTY_' + p),
                                        ('iAmountPerTurn', a)]) for p, a in pairs])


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


def price(e):
    p = C.price('CAPSTONE' if e.get('capstone') else e['kind'], e['tech'])
    if p is None:
        FAIL.append('no price for %s at %s' % (e['key'], e['tech']))
        return 0
    return p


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
    if e.get('replaced_by'):
        L.append(('ReplacementBuildings', blist([e['replaced_by']])))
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


# ------------------------------------------------------------------ checks
def words(s):
    return len(s.split())


def check_text(G):
    for t in G.ORDER:
        d = G.TECHS[t]
        n = words(d['pedia'])
        if not 120 <= n <= 200:
            FAIL.append('tech pedia %s: %d words (120-200)' % (t, n))
        if len(d['quote']) > 220:
            FAIL.append('tech quote %s: %d chars (<= 220)' % (t, len(d['quote'])))
        if re.search(r'\d', d['strat']):
            FAIL.append('tech strategy %s has a digit' % t)
    for e in G.SPEC:
        n = words(e['pedia'])
        lo, hi = (60, 110) if (is_space(e) and e['kind'] == 'REG') else (90, 160)
        if not lo <= n <= hi:
            FAIL.append('pedia %s: %d words (%d-%d)' % (e['key'], n, lo, hi))
        if re.search(r'\d', e['strategy']):
            FAIL.append('strategy %s has a digit' % e['key'])
        if len(re.findall(r'[.!?](\s|$)', e['strategy'])) > 2:
            FAIL.append('strategy %s: more than two sentences' % e['key'])
        if ':' in e['name']:
            FAIL.append('colon in name %s' % e['key'])


def check_plan(G):
    plan_t = dict((k, v) for k, v in hz_r14.load_tech_plan()[0].items())
    rows = [l.split('\t') for l in io.open(os.path.join(R14, 'plan', 'techs_r14.tsv'), encoding='utf-8').read().splitlines()]
    head = rows[0]
    mine = [dict(zip(head, r)) for r in rows[1:] if r and r[0] == G.BATCH]
    want = set(d['type'] for d in mine)
    if want != set(G.TECHS):
        FAIL.append('technologies differ from the plan: plan %s, table %s' % (sorted(want), sorted(G.TECHS)))
    rows = [l.split('\t') for l in io.open(os.path.join(R14, 'plan', 'thread_buildings_r14.tsv'), encoding='utf-8').read().splitlines()]
    head = rows[0]
    brow = dict((d['type'], d) for d in (dict(zip(head, r)) for r in rows[1:] if r and r[0] == G.BATCH))
    have = dict(('BUILDING_' + e['key'], e) for e in G.SPEC)
    renamed = getattr(G, 'RENAMED', {})
    for old, new in renamed.items():
        if old in brow and new in have:
            d = dict(brow.pop(old))
            d['type'] = new
            d['name'] = have[new]['name']
            brow[new] = d
        else:
            FAIL.append('rename %s -> %s: not a plan row / not in the batch' % (old, new))
    for t, d in sorted(brow.items()):
        if t not in have:
            if t not in G.ABSENT:
                FAIL.append('plan row missing: %s' % t)
            continue
        e = have[t]
        if d['kind'] != e['kind']:
            FAIL.append('%s kind %s, plan %s' % (t, e['kind'], d['kind']))
        if d['tech'] != e['tech'] and not e.get('rehome'):
            FAIL.append('%s on %s, plan %s (no rehome reason)' % (t, e['tech'], d['tech']))
        if d['name'] != e['name']:
            FAIL.append('%s name %r, plan %r (say why in the notes)' % (t, e['name'], d['name']))
    for t in have:
        if t not in brow:
            FAIL.append('%s is not a plan row' % t)
    for e in G.SPEC:
        info = C.tech_info(e['tech'])
        if info is None or info[0] is None or int(info[0]) < hz_r14.FIRST_COLUMN:
            FAIL.append('%s: technology %s column %s (cut-off %d)' % (e['key'], e['tech'], info and info[0], hz_r14.FIRST_COLUMN))
        if info and 'DISABLED' in (info[3] or ''):
            FAIL.append('%s: technology %s disabled' % (e['key'], e['tech']))
        r = e.get('replaced_by')
        if r and r not in have:
            FAIL.append('%s replaced by %s, not in the batch' % (e['key'], r))


# ------------------------------------------------------------------ run
def run(G):
    B = G.BATCH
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
    write(os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_%s_CIV4BuildingInfos.xml' % B), '\n'.join(xml))

    entries = []
    plan_t = hz_r14.load_tech_plan()[0]
    for t in G.ORDER:
        d = G.TECHS[t]
        base = 'TXT_KEY_' + t
        entries += [(base, plan_t[t]['name'] if t in plan_t else t), (base + '_PEDIA', d['pedia']),
                    (base + '_QUOTE', d['quote']), (base + '_STRATEGY', d['strat'])]
    for e in G.SPEC:
        k = 'TXT_KEY_BUILDING_' + e['key']
        entries += [(k, e['name']), (k + '_PEDIA', e['pedia']), (k + '_STRATEGY', e['strategy'])]
    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, v in entries:
        txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % esc(v, k), '\t</TEXT>']
    txt += ['</Civ4GameText>', '']
    write(os.path.join(OUT, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_%s_CIV4GameText.xml' % B), '\n'.join(txt))

    rows = ['type\tadvisor\tflavors\teffects\tquote_source']
    for t in G.ORDER:
        d = G.TECHS[t]
        rows.append('\t'.join((t, d['adv'], d['flav'], d['eff'], esc(d['qsrc'], t + ' quote source'))))
    write(os.path.join(OUT, 'techs_%s.tsv' % B), '\n'.join(rows) + '\n')

    art = ['id\tkind\tsubject\tbrief']
    for t in G.ORDER:
        art.append('\t'.join(('hz_tech_' + t[len('TECH_HZ_'):].lower(), 'icon', plan_t[t]['name'] + ' (technology)',
                              esc(G.TECHS[t]['icon'] + ' One bold object that reads at 48 pixels; no text.', t))))
    for e in G.SPEC:
        i = 'hz_' + e['key'][len('HZ_'):].lower()
        art.append('\t'.join((i, 'icon', e['name'], esc(e['icon'] + ' Button icon: one bold silhouette, readable at 64 px; no text.', i))))
        if e['kind'] != 'REG':
            label = 'World Wonder' if e['kind'] == 'WW' else 'National Wonder'
            art.append('\t'.join((i, 'splash', e['name'], esc(e['splash'] + ' %s splash; no readable text.' % label, i))))
    write(os.path.join(WORK, 'art_%s.tsv' % B), '\n'.join(art) + '\n')

    check_text(G)
    check_plan(G)
    print('batch %s: %d technologies, %d buildings, %d text entries, %d art rows' % (
        B, len(G.ORDER), len(G.SPEC), len(entries), len(art) - 1))
    for e in G.SPEC:
        info = C.tech_info(e['tech'])
        print('  %-3s %-40s %-36s col %-4s %6d  %s' % (e['kind'], e['key'], e['tech'], info[0] if info else '?', price(e), e['summary']))
    for f in FAIL:
        print('FAIL ' + f)
    print('own checks: %d failure(s)' % len(FAIL))
    return 1 if FAIL else 0
