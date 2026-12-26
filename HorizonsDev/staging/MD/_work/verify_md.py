# -*- coding: utf-8 -*-
"""Checker for the rules of batch MD (round 8, guide section 6 row MD, ENGINE_FACTS_R8_UNITS 3 / 10 / 11.1).
Read-only.  python verify_md.py   -> prints every finding and 'MD CHECK: n errors, m warnings'."""
import os, re, csv
from lxml import etree
from live import load, ln, HZ

HERE = os.path.dirname(os.path.abspath(__file__))
MD = os.path.abspath(os.path.join(HERE, '..'))
MODS = os.path.join(MD, 'Modules', 'Horizons')
LIVE = load('UnitInfo')
ARTS_LIVE = load('UnitArtInfo')
errs, warns = [], []


def E(m):
    errs.append(m)
    print('ERROR ' + m)


def W(m):
    warns.append(m)
    print('WARN  ' + m)


def P(path):
    return etree.parse(path, etree.XMLParser(remove_comments=True)).getroot()


def ch(e, tag):
    for c in e:
        if ln(c) == tag:
            return c
    return None


def txt(e, tag):
    c = ch(e, tag)
    return (c.text or '').strip() if c is not None else None


def items(e, tag):
    c = ch(e, tag)
    return [(x.text or '').strip() for x in c.iter() if ln(x) and x is not c and not [k for k in x if ln(k)]] if c is not None else []


TECH = {}
for r in csv.DictReader(open(os.path.join(HZ, 'content', 'r8', 'tech_tree_r8.tsv'), encoding='utf-8'), delimiter='\t'):
    TECH[r['type']] = r
COST = {}
for r in csv.DictReader(open(os.path.join(HZ, 'content', 'r8', 'cost_levels_r8.tsv'), encoding='utf-8'), delimiter='\t'):
    COST[int(r['iGridX'])] = r
NAMES = set()
for line in open(os.path.join(HZ, 'content', 'r8', 'names_existing_r8.tsv'), encoding='utf-8').read().splitlines()[1:]:
    f = line.split('\t')
    if len(f) > 2:
        NAMES.add(f[2].strip().lower())
        NAMES.add(f[1].strip())


def x_of(t):
    return int(TECH[t]['iGridX']) if t in TECH and TECH[t]['iGridX'] else None


def bonuses_of(e):
    out = set()
    for tag in ('BonusType', 'PrereqBonuses', 'TrainCondition'):
        c = ch(e, tag)
        if c is None:
            continue
        for x in c.iter():
            if ln(x) and (x.text or '').strip().startswith('BONUS_'):
                out.add(x.text.strip())
    return out


# where each bonus is first used as a gate by a live unit (evidence that it can be had at that column)
FIRST_BONUS = {}
for t, e in LIVE.items():
    x = x_of(txt(e, 'PrereqTech') or '')
    if x is None:
        continue
    for b in bonuses_of(e):
        FIRST_BONUS[b] = min(FIRST_BONUS.get(b, 999), x)

units = [u for u in P(os.path.join(MODS, 'Horizons_MD_CIV4UnitInfos.xml')).iter() if ln(u) == 'UnitInfo']
merges = [u for u in P(os.path.join(MODS, 'zDepend_Horizons_MD_CIV4UnitInfos.xml')).iter() if ln(u) == 'UnitInfo']
arts = dict((txt(a, 'Type'), a) for a in P(os.path.join(MODS, 'Horizons_MD_CIV4ArtDefines_Unit.xml')).iter() if ln(a) == 'UnitArtInfo')
text = {}
for t in P(os.path.join(MD, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_MD_CIV4GameText.xml')).iter():
    if ln(t) == 'TEXT':
        text[txt(t, 'Tag')] = txt(t, 'English')
mine = dict((txt(u, 'Type'), u) for u in units)

# ---------------------------------------------------------------- 1. count, names, map categories, technologies
if len(units) != 16:
    E('batch MD must hold 16 units, found %d' % len(units))
role_ok = 0
for t, u in mine.items():
    if not re.match(r'^UNIT_HZ_[A-Z0-9_]+$', t) or t in LIVE:
        E('%s: bad or colliding Type' % t)
    cats = items(u, 'MapCategoryTypes')
    if cats != ['MAPCATEGORY_EARTH']:
        E('%s: MapCategoryTypes %s (Earth units carry exactly MAPCATEGORY_EARTH)' % (t, cats))
    tech = txt(u, 'PrereqTech')
    r = TECH.get(tech)
    if r is None or r['enabled'] != 'yes':
        E('%s: PrereqTech %s is not a live enabled technology' % (t, tech))
        continue
    if r['source'] not in ('core', 'module', 'p2k') and not r['source']:
        W('%s: tech source %s' % (t, r['source']))
    x = int(r['iGridX'])
    if x < 95:
        E('%s: tech column %d is before the Information era' % (t, x))
    for tt in items(u, 'TechTypes'):
        if TECH.get(tt, {}).get('enabled') != 'yes':
            E('%s: TechTypes %s not enabled' % (t, tt))
    # cost against the column
    c = COST.get(x)
    cost = int(txt(u, 'iCost'))
    reg = int(c['rule_REG']) if c and c['rule_REG'] else None
    if reg and not (0.75 * reg <= cost <= 1.25 * reg):
        W('%s: cost %d outside 75-125 percent of the column level %d (x%d)' % (t, cost, reg, x))
    # bonuses
    for b in bonuses_of(u):
        fb = FIRST_BONUS.get(b)
        if fb is None or fb > x:
            W('%s: gate bonus %s first gates a live unit at x%s, after this unit (x%d)' % (t, b, fb, x))
    # obsolete tech = the tech of an upgrade target (pack convention)
    ob = txt(u, 'ObsoleteTech')
    ups = items(u, 'UnitUpgrades')
    if ob:
        tgt_techs = [txt(LIVE[v] if v in LIVE else mine[v], 'PrereqTech') for v in ups if v in LIVE or v in mine]
        if ob not in tgt_techs:
            W('%s: ObsoleteTech %s is not the tech of an upgrade target %s' % (t, ob, tgt_techs))
        if (x_of(ob) or 0) <= x:
            E('%s: ObsoleteTech %s is not after the unit tech' % (t, ob))
    # AI roles
    ais = [v for v in items(u, 'UnitAIs') if v.startswith('UNITAI_')]
    if not ais:
        E('%s: no UnitAIs - the AI would never train it' % t)
    human_only = set(ais) <= {'UNITAI_SPY', 'UNITAI_MERCHANT', 'UNITAI_ENGINEER', 'UNITAI_GENERAL', 'UNITAI_PROPHET'}
    if human_only and 'human players' not in (text.get('TXT_KEY_%s_HELP' % t) or ''):
        E('%s: human-only UnitAIs %s but the help does not say so' % (t, ais))
    # mesh / art
    eat = [x.text for x in u.iter() if ln(x) == 'EarlyArtDefineTag']
    if not eat or eat[0] != 'ART_DEF_%s' % t:
        E('%s: mesh group 0 must use its own art define (button)' % t)
    for a in eat:
        if a not in arts and a not in ARTS_LIVE:
            E('%s: art define %s unknown' % (t, a))
    a = arts.get('ART_DEF_%s' % t)
    if a is None:
        E('%s: own art define missing' % t)
    elif txt(a, 'Button') != 'Art/Interface/Buttons/Horizons/%s.dds' % t[5:].lower():
        E('%s: button path %s' % (t, txt(a, 'Button')))
    # texts
    for k in ('', '_PEDIA', '_HELP'):
        v = text.get('TXT_KEY_%s%s' % (t, k))
        if not v:
            E('%s: text TXT_KEY_%s%s missing' % (t, t, k))
            continue
        try:
            v.encode('ascii')
        except UnicodeEncodeError:
            E('%s%s: non-ASCII text' % (t, k))
        if re.search(r'[%<>&]|--', v):
            E('%s%s: forbidden character' % (t, k))
    name = text.get('TXT_KEY_%s' % t, '')
    if name.lower() in NAMES:
        E('%s: display name %r collides with an existing name' % (t, name))
    n = len((text.get('TXT_KEY_%s_PEDIA' % t) or '').split())
    if not 90 <= n <= 170:
        W('%s: pedia has %d words' % (t, n))

# ---------------------------------------------------------------- 2. upgrade lines: targets exist, run forward, strength rises
def strength(e):
    v = txt(e, 'iAirCombat') if txt(e, 'Domain') == 'DOMAIN_AIR' else txt(e, 'iCombat')
    return int(v) if v else 0


def col(e):
    return x_of(txt(e, 'PrereqTech') or '') or 0


DEAD = set()
for tt, e in LIVE.items():
    tk = txt(e, 'PrereqTech')
    if tk and TECH.get(tk, {}).get('enabled') == 'no' or tk == 'TECH_DUMMY':
        DEAD.add(tt)
for t, u in mine.items():
    for v in items(u, 'UnitUpgrades'):
        tgt = mine[v] if v in mine else LIVE.get(v)
        if tgt is None:
            E('%s: upgrade target %s unknown' % (t, v))
            continue
        if v in DEAD:
            E('%s: upgrades into dead unit %s' % (t, v))
        if col(tgt) <= col(u):
            E('%s: upgrade target %s (x%d) is not later than x%d' % (t, v, col(tgt), col(u)))
        if strength(u) and strength(tgt) and strength(tgt) < strength(u):
            W('%s: upgrade target %s is weaker (%d < %d)' % (t, v, strength(tgt), strength(u)))

# ---------------------------------------------------------------- 3. merge entries
ALLOWED = {'Type', 'UnitUpgrades', 'FormationType', 'CivilizationNames', 'ExtraHoverText', 'iAttackCombatModifier', 'iDefenseCombatModifier'}
LOST = ('CivilizationNames', 'ExtraHoverText', 'iAttackCombatModifier', 'iDefenseCombatModifier')
seen = set()
for m in merges:
    t = txt(m, 'Type')
    if t in seen:
        E('merge %s: twice' % t)
    seen.add(t)
    live = LIVE.get(t)
    if live is None:
        E('merge %s: not a live unit' % t)
        continue
    if t in DEAD:
        E('merge %s: dead unit' % t)
    for c in m:
        if ln(c) not in ALLOWED:
            E('merge %s: tag <%s> not allowed in an upgrade merge entry' % (t, ln(c)))
    if txt(m, 'FormationType') != 'FORMATION_TYPE_DEFAULT':
        E('merge %s: FormationType must be restated as FORMATION_TYPE_DEFAULT' % t)
    for tag in LOST:
        a, b = ch(live, tag), ch(m, tag)
        sa = etree.tostring(a, method='c14n') if a is not None else None
        sb = etree.tostring(b, method='c14n') if b is not None else None
        if (a is None) != (b is None) or (a is not None and re.sub(rb'\s+|xmlns="[^"]*"', b'', sa) != re.sub(rb'\s+|xmlns="[^"]*"', b'', sb)):
            E('merge %s: <%s> must be restated verbatim from the live unit' % (t, tag))
    for v in items(m, 'UnitUpgrades'):
        tgt = mine[v] if v in mine else LIVE.get(v)
        if tgt is None:
            E('merge %s: target %s unknown' % (t, v))
            continue
        if v not in mine and v != 'UNIT_HZ_INTELLIGENCER':
            E('merge %s: adds an edge to %s, which is not a batch MD unit' % (t, v))
        if col(tgt) <= col(live):
            E('merge %s (x%d) -> %s (x%d): not forward' % (t, col(live), v, col(tgt)))
        if strength(live) and strength(tgt) and strength(tgt) <= strength(live):
            W('merge %s (%d) -> %s (%d): not stronger' % (t, strength(live), v, strength(tgt)))
        if v in [x for x in items(live, 'UnitUpgrades')]:
            W('merge %s: live unit already upgrades to %s' % (t, v))
if 'UNIT_SPY' not in seen:
    E('the merge edge Spy -> Intelligencer (guide 6, row MD) is missing')

# ---------------------------------------------------------------- 3b. an ONLY upgrade target hides its source
# CvCity::canTrain (CvCity.cpp 2301): a unit cannot be trained while all its upgrade targets are available in the city
# (allUpgradesAvailable 2026-2130 recurses). A live unit whose only upgrade is now an MD unit disappears wherever the MD
# unit can be trained - so the MD unit must carry every role of it. Capabilities compared below; an edge that loses one
# must be listed in ACCEPTED_LOSS with the reason (review of 2026-11-15, REVIEW_MD.md findings 6-8).
ACCEPTED_LOSS = {}     # coordinator 2026-11-15: no exceptions - a target must not lack a role the source has
ROLES = ('interception', 'cargo', 'investigation', 'heal', 'drop', 'bombard', 'collateral', 'airrange', 'aircombat')


def caps(e):
    def i(tag):
        return int(txt(e, tag) or 0)
    c = {'interception': i('iInterceptionProbability'), 'cargo': i('iCargo'), 'investigation': i('iInvestigation'),
         'heal': i('iNumHealSupport'), 'drop': i('iDropRange'), 'bombard': i('iBombardRate'),
         'collateral': i('iCollateralDamage'), 'airrange': i('iAirRange'), 'aircombat': i('iAirCombat')}
    c['property'] = sorted(set(x.text for x in e.iter() if ln(x) == 'PropertyType'))
    c['special_cargo'] = sorted(set(x.text for x in e.iter() if ln(x) in ('SpecialCargo', 'DomainCargo')))
    c['healcombats'] = sorted(set((x.text or '').strip() for h in e.iter() if ln(h) == 'HealUnitCombatType'
                                  for x in h if ln(x) == 'UnitCombatType'))
    return c


for m in merges:                    # EVERY merge edge (coordinator 2026-11-15), only-target or not
    t = txt(m, 'Type')
    live = LIVE.get(t)
    if live is None:
        continue
    only = not items(live, 'UnitUpgrades')
    a = caps(live)
    for v in items(m, 'UnitUpgrades'):
        tgt = mine[v] if v in mine else LIVE.get(v)
        b = caps(tgt)
        lost = [k for k in ROLES if a[k] > b[k]]
        for k in ('property', 'special_cargo', 'healcombats'):
            if set(a[k]) - set(b[k]):
                lost.append(k)
        for k in lost:
            msg = '%s -> %s loses %s (%s -> %s)%s' % (t, v, k, a[k], b[k],
                                                      ' - ONLY upgrade target: hides %s from x%d on' % (t, col(tgt)) if only else '')
            if (t, k) in ACCEPTED_LOSS:
                print('note  ' + msg + ': accepted - ' + ACCEPTED_LOSS[(t, k)])
            else:
                E(msg)
# 3c. the same role rule on the MD units' own upgrades (a new unit is hidden once its target is trainable)
OWN_ACCEPTED = {('UNIT_HZ_ACTIVE_PROTECTION_TANK', 'interception'):
                'ordinary obsolescence of a new step; the live Thermobaric Tank -> Stealth Armor loses interception 10 the same way',
                ('UNIT_HZ_DARKNET_SYNDICATE', 'heal'): 'Hacker heal 1 kept (the Hacker edge must lose nothing); the live Hacker -> Technarchist loses it the same way',
                ('UNIT_HZ_DARKNET_SYNDICATE', 'healcombats'): 'as above'}
for t, u in mine.items():
    a = caps(u)
    for v in items(u, 'UnitUpgrades'):
        tgt = mine[v] if v in mine else LIVE.get(v)
        b = caps(tgt)
        lost = [k for k in ROLES if a[k] > b[k]] + [k for k in ('property', 'special_cargo', 'healcombats') if set(a[k]) - set(b[k])]
        for k in lost:
            if (t, k) in OWN_ACCEPTED:
                print('note  %s -> %s loses %s (%s -> %s): accepted - %s' % (t, v, k, a[k], b[k], OWN_ACCEPTED[(t, k)]))
            else:
                E('%s -> %s loses %s (%s -> %s)' % (t, v, k, a[k], b[k]))
# every batch unit except chain heads has a way in
for t, u in mine.items():
    into = [txt(m, 'Type') for m in merges if t in items(m, 'UnitUpgrades')] + [s for s, v in mine.items() if t in items(v, 'UnitUpgrades')]
    if not into:
        W('%s: no unit upgrades into it' % t)

# ---------------------------------------------------------------- 4. art requests
rows = open(os.path.join(MD, 'art_MD.tsv'), encoding='ascii').read().splitlines()
if rows[0] != 'id\tkind\tsubject\tbrief':
    E('art_MD.tsv header')
ids = set(r.split('\t')[0] for r in rows[1:])
for t in mine:
    if 'hz_' + t[len('UNIT_HZ_'):].lower() not in ids:
        E('%s: no icon row in art_MD.tsv' % t)

print('MD CHECK: %d units, %d merge entries, %d art defines; %d errors, %d warnings' % (len(units), len(merges), len(arts), len(errs), len(warns)))
