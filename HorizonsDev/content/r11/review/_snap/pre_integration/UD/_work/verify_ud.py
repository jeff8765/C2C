# -*- coding: utf-8 -*-
"""Checker for the rules of batch UD (round 11; PRIMER_R11 4.0 / 4.4, UNITS_BRIEF_NOTES_R11, DECISIONS_R11 3 and 7).
Read-only.  python verify_ud.py   -> every finding and the last line 'UD CHECK: n errors, m warnings'."""
import csv, os, re
from lxml import etree
from live_ud import load, ln, kids
import gen_ud as G

LIVE = load('UnitInfo')
ARTS_LIVE = load('UnitArtInfo')
errs, warns = [], []
# deviations from the plan that notes_UD.md section 3 explains
ALLOWED_TARGET_CHANGES = {
    'UNIT_HZ_AVIONICS_TECHNICIANS': ['UNIT_SERVICE_DROID'],
    'UNIT_HZ_COMBAT_CONTROLLERS': ['UNIT_SPECIAL_INFANTRY', 'UNIT_HTSNIPER'],
}


def E(m):
    errs.append(m)
    print('ERROR ' + m)


def W(m):
    warns.append(m)
    print('WARN  ' + m)


def P(path):
    return G.strip_ns(etree.parse(path, etree.XMLParser(remove_comments=True)).getroot())


def txt(e, tag):
    c = G.child(e, tag)
    return (c.text or '').strip() if c is not None else None


def items(e, tag):
    c = G.child(e, tag)
    return [(x.text or '').strip() for x in c.iter() if ln(x) and x is not c and not kids(x)] if c is not None else []


MODS = os.path.join(G.UD, 'Modules', 'Horizons')
units = [u for u in P(os.path.join(MODS, 'Horizons_UD_CIV4UnitInfos.xml')).iter('UnitInfo')]
merges = [u for u in P(os.path.join(MODS, 'zDepend_Horizons_UD_CIV4UnitInfos.xml')).iter('UnitInfo')]
arts = dict((txt(a, 'Type'), a) for a in P(os.path.join(MODS, 'Horizons_UD_CIV4ArtDefines_Unit.xml')).iter('UnitArtInfo'))
text = {}
for t in P(os.path.join(G.UD, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_UD_CIV4GameText.xml')).iter('TEXT'):
    text[txt(t, 'Tag')] = txt(t, 'English') or ''
art_rows = list(csv.DictReader(open(os.path.join(G.UD, 'art_UD.tsv'), encoding='ascii'), delimiter='\t'))
notes = open(os.path.join(G.UD, 'notes_UD.md'), encoding='utf-8').read()
plan = [r for r in csv.DictReader(open(os.path.join(G.R11, 'units', 'UNITS_PLAN_R11.tsv'), encoding='utf-8'),
                                  delimiter='\t') if r['batch'] == 'UD']
PLAN = dict((r['type'], r) for r in plan)
NEWT = dict((txt(u, 'Type'), u) for u in units)
SPEC = dict((s['type'], s) for s in G.UNITS)


def el(t):
    return NEWT.get(t) if t in NEWT else LIVE.get(t)


def col(t):
    return G.LIVE_COL.get(txt(el(t), 'PrereqTech'))


def strength(t):
    return int(txt(el(t), 'iCombat') or 0)


def cost(t):
    return int(txt(el(t), 'iCost') or 0)


# ------------------------------------------------------------------ plan coverage
if set(NEWT) != set(PLAN):
    E('Types differ from the plan: extra %s, missing %s' % (sorted(set(NEWT) - set(PLAN)), sorted(set(PLAN) - set(NEWT))))
sources = {}
for m in merges:
    for x in items(m, 'UnitUpgrades'):
        sources.setdefault(x, []).append(txt(m, 'Type'))
for t, u in NEWT.items():
    for x in items(u, 'UnitUpgrades'):
        sources.setdefault(x, []).append(t)

for t, u in NEWT.items():
    p, s = PLAN.get(t), SPEC[t]
    if p is None:
        continue
    if text.get('TXT_KEY_' + t) != p['name']:
        E('%s: name "%s" is not the plan\'s "%s"' % (t, text.get('TXT_KEY_' + t), p['name']))
    if txt(u, 'PrereqTech') != p['tech']:
        E('%s: tech %s, plan %s' % (t, txt(u, 'PrereqTech'), p['tech']))
    if s['src'] != p['clone']:
        E('%s: clone %s, plan %s' % (t, s['src'], p['clone']))
    up = items(u, 'UnitUpgrades')
    pto = [x for x in p['upgrades_to'].split() if x != '-']
    if sorted(up) != sorted(pto):
        if sorted(up) == sorted(ALLOWED_TARGET_CHANGES.get(t, [])):
            W('%s: targets %s differ from the plan %s (explained in notes section 3)' % (t, up, pto))
        else:
            E('%s: targets %s, plan %s' % (t, up, pto))
    pfrom = [x for x in p['upgrades_from'].split() if x != '-']
    if sorted(sources.get(t, [])) != sorted(pfrom):
        E('%s: sources %s, plan %s' % (t, sorted(sources.get(t, [])), sorted(pfrom)))
    # ---------------------------------------------------------- tags
    if items(u, 'MapCategoryTypes') != ['MAPCATEGORY_EARTH']:
        E('%s: MapCategoryTypes %s' % (t, items(u, 'MapCategoryTypes')))
    if G.child(u, 'FormationType') is None:
        E('%s: no FormationType' % t)
    if G.child(u, 'TechTypes') is not None:
        E('%s: carries TechTypes %s' % (t, items(u, 'TechTypes')))
    c = col(t)
    if c is None or c < 25:
        E('%s: technology column %s (cut-off 24)' % (t, c))
    if up:
        latest = max(up, key=col)
        if txt(u, 'ObsoleteTech') != txt(el(latest), 'PrereqTech'):
            E('%s: ObsoleteTech %s, the latest target %s has %s' % (t, txt(u, 'ObsoleteTech'), latest,
                                                                    txt(el(latest), 'PrereqTech')))
    elif G.child(u, 'ObsoleteTech') is not None:
        E('%s: a line end with ObsoleteTech' % t)
    for x in up:
        if not col(x) > c:
            E('%s x%s: target %s x%s not later' % (t, c, x, col(x)))
        if G.NEW_COL.get(txt(el(x), 'PrereqTech'), 0) <= G.NEW_COL.get(txt(u, 'PrereqTech'), 0):
            E('%s: target %s not later in the round-11 grid' % (t, x))
    for x in sources.get(t, []):
        if not col(x) < c:
            E('%s x%s: source %s x%s not earlier' % (t, c, x, col(x)))
        if G.NEW_COL.get(txt(el(x), 'PrereqTech'), 0) >= G.NEW_COL.get(txt(u, 'PrereqTech'), 999):
            E('%s: source %s not earlier in the round-11 grid' % (t, x))
    # ---------------------------------------------------------- role union (UNITS_BRIEF_NOTES_R11 1.2)
    ais = set(x for x in items(u, 'UnitAIs') if x.startswith('UNITAI_'))
    for x in [s['src']] + sources.get(t, []):
        miss = set(y for y in items(el(x), 'UnitAIs') if y.startswith('UNITAI_')) - ais
        if miss:
            E('%s: lacks UnitAIs %s of %s' % (t, sorted(miss), x))
        for tag in ('PropertyManipulators', 'HealUnitCombatTypes', 'Builds', 'iCargo', 'iBombardRate',
                    'iCollateralDamage', 'iInvestigation', 'iDropRange'):
            if G.child(el(x), tag) is not None and G.child(u, tag) is None:
                E('%s: lacks %s of %s' % (t, tag, x))
        for tag in ('iCargo', 'iBombardRate', 'iCollateralDamage', 'iInterceptionProbability', 'iDropRange', 'iWorkRate',
                    'iNumHealSupport', 'iInvestigation'):
            a, b = txt(el(x), tag), txt(u, tag)
            if a and int(a) > int(b or 0):
                E('%s: %s %s below the source %s (%s)' % (t, tag, b, x, a))
        bs = set(items(el(x), 'Builds')) - set(items(u, 'Builds'))
        if bs:
            E('%s: lacks builds %s of %s' % (t, sorted(bs), x))
    # ---------------------------------------------------------- price and strength (bands, the curve)
    cc, lo, hi, med = G.unit_band(txt(u, 'PrereqTech'))
    k = cost(t)
    if cc is None:
        W('%s: no cost_col for %s (provisional)' % (t, txt(u, 'PrereqTech')))
    elif not lo / 1.5 <= k <= hi * 1.5:
        E('%s: iCost %d outside the live unit range %d-%d of cost_col %d (+-3, R8-U6 rule)' % (t, k, lo, hi, cc))
    srcc = [cost(x) for x in sources.get(t, [])]
    tgtc = [cost(x) for x in up]
    if srcc and k < max(srcc):
        W('%s: iCost %d below a source (%s)' % (t, k, srcc))
    if tgtc and k > min(tgtc):
        E('%s: iCost %d above a target (%s)' % (t, k, tgtc))
    if strength(t):
        r = strength(t) / float(k)
        for x in up:
            if strength(x) and strength(t) >= strength(x):
                E('%s: strength %d not below its target %s (%d)' % (t, strength(t), x, strength(x)))
        for x in sources.get(t, []):
            if strength(x) and strength(t) <= strength(x):
                E('%s: strength %d not above its source %s (%d)' % (t, strength(t), x, strength(x)))
        # on the line curve: strength per hammer between the neighbours' (ENGINE_FACTS_R8_UNITS 10.2)
        rs = [strength(x) / float(cost(x)) for x in up + sources.get(t, []) if strength(x) and cost(x)]
        if rs and not min(rs) * 0.97 <= r <= max(rs) * 1.03:
            W('%s: strength per hammer %.4f outside its neighbours %.4f-%.4f' % (t, r, min(rs), max(rs)))
    # ---------------------------------------------------------- art
    own = 'ART_DEF_' + t
    g0 = [g for g in G.child(u, 'UnitMeshGroups') if ln(g) == 'UnitMeshGroup'][0]
    if txt(g0, 'EarlyArtDefineTag') != own:
        E('%s: mesh group 0 is %s, not the own define' % (t, txt(g0, 'EarlyArtDefineTag')))
    for g in G.child(u, 'UnitMeshGroups'):
        if ln(g) == 'UnitMeshGroup':
            d = txt(g, 'EarlyArtDefineTag')
            if d != own and d not in ARTS_LIVE:
                E('%s: mesh define %s not live' % (t, d))
    a = arts.get(own)
    hid = 'hz_' + t[len('UNIT_HZ_'):].lower()
    if a is None:
        E('%s: no art define %s' % (t, own))
    else:
        if txt(a, 'Button') != 'Art/Interface/Buttons/Horizons/%s.dds' % hid:
            E('%s: button %s' % (t, txt(a, 'Button')))
        if own in ARTS_LIVE:
            E('%s: art define Type already live' % t)
        nif = txt(a, 'NIF')
        if not nif or not txt(a, 'KFM'):
            E('%s: art define without NIF / KFM' % t)
    if not [r for r in art_rows if r['id'] == hid and r['kind'] == 'icon' and len(r['brief']) > 40]:
        E('%s: no art_UD.tsv icon row %s' % (t, hid))
    # ---------------------------------------------------------- texts
    for key in ('TXT_KEY_%s' % t, 'TXT_KEY_%s_PEDIA' % t, 'TXT_KEY_%s_HELP' % t):
        v = text.get(key)
        if not v:
            E('%s: text %s missing' % (t, key))
            continue
        if re.search(r'[^\x20-\x7e]|%|&|<|>', v):
            E('%s: %s has a forbidden character' % (t, key))
    for tag, key in (('Description', 'TXT_KEY_%s' % t), ('Civilopedia', 'TXT_KEY_%s_PEDIA' % t),
                     ('Help', 'TXT_KEY_%s_HELP' % t)):
        if txt(u, tag) != key:
            E('%s: <%s> %s' % (t, tag, txt(u, tag)))
    n = len(text.get('TXT_KEY_%s_PEDIA' % t, '').split())
    if not 90 <= n <= 160:
        E('%s: pedia %d words (90-160)' % (t, n))
    # ---------------------------------------------------------- notes: sources + gate lines
    slot = s['slot']
    if not re.search(r'^- %s .*\S' % slot, notes[notes.find('## 5.'):], re.M):
        E('%s: no source line "- %s ..." in notes section 5' % (t, slot))
    for x in up:
        if '%s -> %s:' % (t, x) not in notes:
            E('notes: no gate line "%s -> %s:"' % (t, x))
    for x in sources.get(t, []):
        if x not in NEWT and '%s -> %s:' % (x, t) not in notes:
            E('notes: no gate line "%s -> %s:"' % (x, t))

# ------------------------------------------------------------------ merge entries
OK_TAGS = {'Type', 'UnitUpgrades', 'FormationType'} | set(G.LOST_UNIT_TAGS)
for m in merges:
    t = txt(m, 'Type')
    if t not in LIVE:
        E('merge %s: not a live unit' % t)
        continue
    extra = set(ln(c) for c in m if ln(c)) - OK_TAGS
    if extra:
        E('merge %s: other tags %s' % (t, sorted(extra)))
    if txt(m, 'FormationType') != 'FORMATION_TYPE_DEFAULT':
        E('merge %s: FormationType not restated as DEFAULT' % t)
    for tag in G.LOST_UNIT_TAGS:
        if G.child(LIVE[t], tag) is not None and G.child(m, tag) is None:
            E('merge %s: loss-prone %s not restated' % (t, tag))
    for x in items(m, 'UnitUpgrades'):
        if x not in NEWT:
            E('merge %s: target %s is not a UD unit' % (t, x))
print('units %d, merge entries %d, art defines %d, texts %d' % (len(units), len(merges), len(arts), len(text)))
print('UD CHECK: %d errors, %d warnings' % (len(errs), len(warns)))
