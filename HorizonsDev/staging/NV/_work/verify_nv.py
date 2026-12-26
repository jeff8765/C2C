# -*- coding: utf-8 -*-
"""READ-ONLY checker for batch NV (role promotion lines).  python verify_nv.py   -> prints findings, last line
'verify_nv: N errors, M warnings'.

Rules checked (the general validator does not know promotion lines yet):
 1. structure: Types/keys/buttons as guide 1.3; every rank has Description, Help (= _PEDIA), Sound, Button, TechPrereq,
    PromotionLine, contiguous iLinePriority 1..4, PromotionPrereq = previous rank; rank I lists the line's combats in
    its own UnitCombats; technologies live and enabled, grid column never falls inside a line
 2. lines: combats / not-on combats are live UnitCombat Types; button = rank I button
 3. AI: every rank has, for EACH UnitAI of its role, an effect CvPlayerAI::AI_promotionValue values > 0 for that
    UnitAI (table AI_VALUED below, read from SRC\\CvPlayerAI.cpp 27146-31724); AIWeight alone is reported as WARN
 4. texts: ASCII, no percent sign / raw markup, pedia 150-700 characters; display names collide with nothing in
    names_existing_r8.tsv nor with another staged batch's text
 5. reach: units that qualify per line (live core + modules), role counts before / after, units outside the role
 6. no overlap with batches NS / NT (Types, unit combats); art_NV.tsv has one promo row per button
"""
import os, sys, re, glob, collections
from lxml import etree
HERE = os.path.dirname(os.path.abspath(__file__))
NV = os.path.dirname(HERE)
STAGING = os.path.dirname(NV)
HZ = os.path.dirname(STAGING)
sys.path.insert(0, HERE)
import reach_nv as R
M = R.M

ERR, WARN = [], []


def err(s):
    ERR.append(s); print('  ERROR ' + s)


def warn(s):
    WARN.append(s); print('  WARN  ' + s)


def strip_ns(root):
    for el in root.iter():
        if isinstance(el.tag, str) and '}' in el.tag:
            el.tag = el.tag.split('}', 1)[1]
    return root


P_FILE = os.path.join(NV, 'Modules', 'Horizons', 'Horizons_NV_CIV4PromotionInfos.xml')
L_FILE = os.path.join(NV, 'Modules', 'Horizons', 'Horizons_NV_CIV4PromotionLineInfos.xml')
T_FILE = os.path.join(NV, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_NV_CIV4GameText.xml')
proot = strip_ns(etree.parse(P_FILE).getroot())
lroot = strip_ns(etree.parse(L_FILE).getroot())
troot = strip_ns(etree.parse(T_FILE).getroot())
promos = list(proot.iter('PromotionInfo'))
lines = list(lroot.iter('PromotionLineInfo'))
texts = dict((t.findtext('Tag'), t.findtext('English')) for t in troot.iter('TEXT'))


def kidlist(el, tag):
    x = el.find(tag)
    if x is None:
        return []
    out = []
    for c in x:
        if not isinstance(c.tag, str):
            continue
        out.append(c[0].text if len(c) else c.text)
    return out


# ---- live tables
techs = {}
for row in open(os.path.join(HZ, 'content', 'r8', 'tech_tree_r8.tsv'), encoding='utf-8').read().splitlines()[1:]:
    c = row.split('\t')
    techs[c[0]] = dict(era=c[2], x=int(c[3] or 0), enabled=c[8] == 'yes')
cm, _ = M.load_infos(R.files('CIV4UnitCombatInfos.xml', 'Units'), 'UnitCombatInfo')

print('== 1/2 structure')
LINE = {}
for L in lines:
    t = L.findtext('Type')
    LINE[t] = dict(combats=kidlist(L, 'UnitCombatPrereqTypes'), not_on=kidlist(L, 'NotOnUnitCombatTypes'),
                   not_dom=kidlist(L, 'NotOnDomainTypes'), button=L.findtext('Button'), ranks=[])
    if not t.startswith('PROMOTIONLINE_HZ_'):
        err('%s: line Type prefix' % t)
    if L.findtext('Description') != 'TXT_KEY_' + t or L.findtext('Description') not in texts:
        err('%s: line Description key' % t)
    for c in LINE[t]['combats'] + LINE[t]['not_on']:
        if c not in cm:
            err('%s: unit combat %s is not a live UnitCombat Type' % (t, c))
    if not LINE[t]['combats']:
        err('%s: no UnitCombatPrereqTypes' % t)
for p in promos:
    t = p.findtext('Type')
    ln = p.findtext('PromotionLine')
    if ln not in LINE:
        err('%s: line %s not in the line file' % (t, ln)); continue
    LINE[ln]['ranks'].append(p)
    for tag in ('Description', 'Help', 'Sound', 'Button', 'TechPrereq', 'iLinePriority'):
        if not p.findtext(tag):
            err('%s: no %s' % (t, tag))
    if not t.startswith('PROMOTION_HZ_'):
        err('%s: Type prefix' % t)
    if p.findtext('Description') != 'TXT_KEY_' + t or p.findtext('Help') != 'TXT_KEY_%s_PEDIA' % t:
        err('%s: text keys' % t)
    for k in (p.findtext('Description'), p.findtext('Help')):
        if k not in texts:
            err('%s: text %s missing' % (t, k))
    b = p.findtext('Button')
    if b != 'Art/Interface/Buttons/Horizons/hz_promo_%s.dds' % t[len('PROMOTION_HZ_'):].lower():
        err('%s: button %s' % (t, b))
    tech = p.findtext('TechPrereq')
    if tech not in techs or not techs[tech]['enabled']:
        err('%s: technology %s not live / not enabled' % (t, tech))
    if p.find('OnGameOptions') is not None:
        err('%s: OnGameOptions (not wanted for role lines)' % t)
for ln, d in LINE.items():
    rs = sorted(d['ranks'], key=lambda p: int(p.findtext('iLinePriority')))
    pr = [int(p.findtext('iLinePriority')) for p in rs]
    if pr != [1, 2, 3, 4]:
        err('%s: priorities %s' % (ln, pr))
    xs = [techs.get(p.findtext('TechPrereq'), {}).get('x', 0) for p in rs]
    if xs != sorted(xs):
        err('%s: rank technologies go back in the tree %s' % (ln, xs))
    for i, p in enumerate(rs):
        if i and p.findtext('PromotionPrereq') != rs[i - 1].findtext('Type'):
            err('%s: PromotionPrereq of rank %d' % (ln, i + 1))
    own = kidlist(rs[0], 'UnitCombats')
    if sorted(own) != sorted(d['combats']):
        err('%s: rank I UnitCombats %s != line combats %s' % (ln, own, d['combats']))
    if d['button'] != rs[0].findtext('Button'):
        err('%s: line button is not rank I button' % ln)
    d['ranks'] = rs
    print('  %-36s ranks %s  techs %s' % (ln, pr, ' '.join('%s(x%d)' % (p.findtext('TechPrereq'), x) for p, x in zip(rs, xs))))

print('== 3 AI value (CvPlayerAI::AI_promotionValue)')
ALL = 'ALL'
AI_VALUED = {   # tag -> UnitAIs for which the term is > 0 (ALL = every UnitAI); line numbers in SRC\CvPlayerAI.cpp
    'iMovesChange': ALL,                                                           # 28678-28703: x40 or x25
    'iVisibilityChange': {'SEE_INVISIBLE', 'SEE_INVISIBLE_SEA', 'EXPLORE', 'EXPLORE_SEA', 'PIRATE_SEA'},   # 28659
    'iWithdrawalChange': ALL,                                                      # 28853: /4 at least
    'iUpkeepModifier': ALL,                                                        # 28947: value -= modifier
    'iCaptureResistanceModifierChange': ALL,                                       # 30674: +iTemp or +1
    'iCaptureProbabilityModifierChange': ALL,                                      # 30657: x3 / x1 / +1
    'iInvestigationChange': {'PROPERTY_CONTROL', 'INVESTIGATOR'},                  # 28594
    'iCelebrityHappy': {'CITY_DEFENSE', 'CITY_COUNTER', 'HEALER', 'HEALER_SEA', 'PROPERTY_CONTROL', 'PROPERTY_CONTROL_SEA'},  # 27673
    'iExperiencePercent': ALL,                                                     # 30747: x1 or /2
    'iNumHealSupport': ALL,                                                        # 28206: x20 / x5 / x1
    'iSameTileHealChange': ALL,                                                    # 28243: x6 / x2 / /2 (>0 for >=2)
    'iAdjacentTileHealChange': ALL,                                                # 28285 (same shape)
    'iNeutralHealChange': ALL,                                                     # 28051: x3 / x1 / /2
    'iEnemyHealChange': ALL,                                                       # 28003 (same shape)
    'bAlwaysHeal': ALL,                                                            # 28443: 35 / 15 / 8
    'iRevoltProtection': set(),                                                    # 30684: only situational (culture flip)
    'TerrainDoubleMoves': ALL,                                                     # 30915: iMoves x weight (0 with no such terrain)
    'FeatureDoubleMoves': ALL,                                                     # 31027ff (same shape)
    'TerrainWorks': ALL,                                                           # 30923: WORKER x weight, others +1
    'FeatureWorks': ALL,                                                           # 31159: WORKER x weight, others +1
    'PropertyManipulators': {'PROPERTY_CONTROL', 'PROPERTY_CONTROL_SEA', 'HEALER', 'HEALER_SEA', 'CITY_DEFENSE',
                             'CITY_SPECIAL', 'INVESTIGATOR', 'ESCORT', 'SEE_INVISIBLE', 'SEE_INVISIBLE_SEA'},  # 27783
}
WEAK = {'TerrainDoubleMoves', 'FeatureDoubleMoves'}   # depend on the map around the unit
role_ai = {}
gen = {'__file__': os.path.join(HERE, 'gen_nv.py'), '__name__': 'gen_nv'}
exec(compile(open(os.path.join(HERE, 'gen_nv.py'), encoding='utf-8').read(), 'gen_nv.py', 'exec'), gen)
for L in gen['LINES']:
    role_ai['PROMOTIONLINE_HZ_' + L['key']] = L['ai']
for ln, d in LINE.items():
    for p in d['ranks']:
        tags = [c.tag for c in p if isinstance(c.tag, str)]
        row = []
        for ai in role_ai[ln]:
            hit = [tg for tg in tags if tg in AI_VALUED and (AI_VALUED[tg] == ALL or ai in AI_VALUED[tg])]
            strong = [tg for tg in hit if tg not in WEAK]
            if not hit:
                if p.find('AIWeightbyUnitCombatTypes') is not None:
                    warn('%s: for UNITAI_%s only the flat AIWeight scores (%s)' % (p.findtext('Type'), ai, ','.join(tags[9:])))
                else:
                    err('%s: nothing the AI values for UNITAI_%s' % (p.findtext('Type'), ai))
            elif not strong:
                row.append('%s:map-dependent' % ai)
            else:
                row.append('%s:%s' % (ai, strong[0]))
        print('  %-34s %s' % (p.findtext('Type'), '  '.join(row)))

print('== 4 texts and names')
names_existing = collections.defaultdict(list)
for row in open(os.path.join(HZ, 'content', 'r8', 'names_existing_r8.tsv'), encoding='utf-8').read().splitlines()[1:]:
    c = row.split('\t')
    if len(c) > 2 and c[2]:
        names_existing[c[2].strip().lower()].append('%s %s' % (c[0], c[1]))
other = collections.defaultdict(list)
for f in glob.glob(os.path.join(STAGING, '*', 'XML', 'GameText', '**', '*.xml'), recursive=True):
    if os.sep + 'NV' + os.sep in f:
        continue
    try:
        r = strip_ns(etree.parse(f).getroot())
    except Exception:
        continue
    for t in r.iter('TEXT'):
        e = (t.findtext('English') or '').strip().lower()
        if e and len(e) < 60:
            other[e].append(os.path.relpath(f, STAGING).split(os.sep)[0] + ':' + (t.findtext('Tag') or ''))
for k, v in texts.items():
    if any(ord(ch) > 126 for ch in v) or '%' in v or re.search(r'[<>]', v) or '&' in v:
        err('%s: non-ASCII, percent sign or markup' % k)
    if k.endswith('_PEDIA'):
        if not 150 <= len(v) <= 700:
            err('%s: pedia length %d' % (k, len(v)))
    else:
        n = v.strip().lower()
        if n in names_existing:
            err('%s "%s" collides with existing %s' % (k, v, names_existing[n][:3]))
        if n in other:
            err('%s "%s" collides with staged %s' % (k, v, other[n][:3]))
print('  %d texts; %d names checked against %d existing names and %d staged short texts' % (
    len(texts), len([k for k in texts if not k.endswith('_PEDIA')]), len(names_existing), len(other)))

print('== 5 reach')
newP = {}
for ln, d in LINE.items():
    for p in d['ranks']:
        q = set(d['combats']) | set(kidlist(p, 'UnitCombats'))
        nq = set(d['not_on']) | set(kidlist(p, 'NotOnUnitCombatTypes'))
        newP[p.findtext('Type')] = dict(q=q - nq, nq=nq, nd=set(d['not_dom']), line=ln)
own_flag = set()
for t, e in R.pm.items():
    if R.P[t]['dead']:
        continue
    for c in R.lst(e, 'UnitCombats'):
        own_flag.add(c)


def new_reach(u):
    e = R.um[u]
    cs = set([e.get('Combat')] + R.lst(e, 'SubCombatTypes'))
    dom = e.get('Domain') or 'DOMAIN_LAND'
    return [p for p, d in newP.items() if (d['q'] & cs) and not (d['nq'] & cs) and dom not in d['nd']]


ROLE_LINE = {'missionary': 'ITINERANCY', 'worker': 'GROUNDWORK', 'worker_sea': 'WATERMEN', 'trader': 'CARAVANEER',
             'trader_sea': 'CARAVANEER', 'healer': 'TRIAGE', 'entertainer': 'STROLLING_PLAYERS', 'hunter': 'FIELDCRAFT',
             'police': 'CONSTABULARY', 'explorer_land': 'WAYFINDING', 'explorer_sea': 'WAYFINDING'}
print('  %-14s %5s %-24s %-24s %s' % ('role', 'units', 'role-own promos before', 'after (median)', 'canAcquireExperience before -> after'))
for role in sorted(ROLE_LINE):
    us = R.roles.get(role, [])
    before, after = [], []
    for u in us:
        c = R.um[u].get('Combat')
        b = [p for p in R.reach(u) if c in R.P[p]['q'] and not R.P[p]['opt']]
        n = new_reach(u)
        before.append(len(b)); after.append(len(b) + len(n))
        if not n:
            warn('%s (%s) gets no NV promotion' % (u, role))
    before.sort(); after.sort()
    mc = collections.Counter(R.um[u].get('Combat') for u in us).most_common(1)[0][0]
    print('  %-14s %5d %-24s %-24s %s -> %s' % (role, len(us), before[len(before) // 2], after[len(after) // 2],
          mc in own_flag, True))
for ln, d in sorted(LINE.items()):
    us = [u for u in R.um if R.live(u, R.um[u]) and any(newP[p.findtext('Type')]['line'] == ln for p in d['ranks'][:1])
          and new_reach(u) and d['ranks'][0].findtext('Type') in new_reach(u)]
    odd = [u for u in us if (R.um[u].get('DefaultUnitAI') or '').replace('UNITAI_', '') not in role_ai[ln]]
    print('  %-36s %3d live units qualify; outside the role AIs: %s' % (ln, len(us), ', '.join(
        '%s(%s/%s)' % (u, (R.um[u].get('Combat') or '').replace('UNITCOMBAT_', ''), (R.um[u].get('DefaultUnitAI') or '').replace('UNITAI_', ''))
        for u in odd) or '-'))

print('== 6 overlap with NS / NT, art')
mine = set(p.findtext('Type') for p in promos) | set(LINE)
for b in ('NS', 'NT'):
    for f in glob.glob(os.path.join(STAGING, b, '**', '*'), recursive=True):
        if os.path.isfile(f) and f.endswith(('.xml', '.tsv')):
            s = open(f, encoding='utf-8', errors='replace').read()
            for t in mine:
                if re.search(r'\b%s\b' % t, s):
                    err('%s also appears in %s' % (t, os.path.relpath(f, STAGING)))
for p in promos:
    for c in kidlist(p, 'UnitCombats') + kidlist(p, 'NotOnUnitCombatTypes'):
        if c.startswith('UNITCOMBAT_HZ_'):
            err('%s uses a round-8 unit combat %s' % (p.findtext('Type'), c))
art = [r.split('\t') for r in open(os.path.join(NV, 'art_NV.tsv'), encoding='utf-8').read().splitlines()]
if art[0] != ['id', 'kind', 'subject', 'brief']:
    err('art_NV.tsv header')
ids = set(r[0] for r in art[1:] if len(r) == 4 and r[1] == 'promo')
need = set(os.path.basename(p.findtext('Button'))[:-4] for p in promos)
if ids != need:
    err('art rows %s / buttons %s differ' % (sorted(ids ^ need)[:5], ''))
print('  art rows %d, buttons %d' % (len(ids), len(need)))

print('verify_nv: %d errors, %d warnings' % (len(ERR), len(WARN)))
sys.exit(1 if ERR else 0)
