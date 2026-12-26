# -*- coding: ascii -*-
"""Checker for batch JB (round 11 projects). Reads the STAGED files (not the generator) and the game as installed.

    python verify_jb.py

Rules:
  J1  every era from Classical to Transhuman holds at least 2 projects (era of the technology the XML names)
  J2  iCost = 8 x house cost at the technology's cost_col (content\\r8\\cost_levels_r8.tsv rule_REG, cross-checked with
      survey\\house_cost_rule.txt); cost_col from TECH_PLAN_R11.tsv (rounds 7, 8, 11) or content\\r7\\cost_columns.tsv
  J3  only the allowed tags (PRIMER 4.13 short list + the info tags: Type, Description, Civilopedia, Strategy, TechPrereq,
      iMax*Instances, iCost, MovieDefineTag, Button)
  J4  every text key (name, _PEDIA, _STRATEGY) present once; ASCII; no % & < >; pedia 90-170 words; strategy 1-2
      sentences without digits
  J5  technology: enabled live technology or a round-11 plan row, never TECH_DUMMY; new-grid column >= 25
  J6  exactly one of iMaxGlobalInstances 1 / iMaxTeamInstances 1
  J7  one project per technology; no live (core / installed module) or other staged project on the same technology
  J8  no two projects (this batch, or this batch and any live project) carry the same set of effects
  J9  AnyonePrereqProject / PrereqProjects name an existing project (live or this batch), never the project itself,
      and the prerequisite's technology lies at an earlier or equal column
  J10 art: one icon and one splash row per project, id hz_proj_<name>; Button and MovieDefineTag follow the house rule
  J11 every project carries an effect the AI values (commerce, happiness, health, world effects, tech share)
  J12 MapCategoryTypes present and include MAPCATEGORY_EARTH
  J13 every project title appears in the Sources section of notes_JB.md
"""
import glob, io, json, os, re, sys
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
JB = os.path.dirname(HERE)
STAGING = os.path.dirname(JB)
HZ = os.path.dirname(STAGING)
MOD = os.path.dirname(HZ)
R11 = os.path.join(HZ, 'content', 'r11')
ERAS = ['CLASSICAL', 'MEDIEVAL', 'RENAISSANCE', 'INDUSTRIAL', 'ATOMIC', 'INFORMATION', 'NANOTECH', 'TRANSHUMAN']
ALLOWED = set('Type Description Civilopedia Strategy TechPrereq iMaxGlobalInstances iMaxTeamInstances iCost '
              'MovieDefineTag Button MapCategoryTypes iGlobalHappiness iWorldHappiness iGlobalHealth iWorldHealth '
              'iGlobalMaintenanceModifier iDistanceMaintenanceModifier iNumCitiesMaintenanceModifier '
              'iConnectedCityMaintenanceModifier CommerceModifiers iWorldTradeRoutes iTechShare PrereqProjects '
              'AnyonePrereqProject'.split())
EFFECTS = ['iGlobalHappiness', 'iWorldHappiness', 'iGlobalHealth', 'iWorldHealth', 'iGlobalMaintenanceModifier',
           'iDistanceMaintenanceModifier', 'iNumCitiesMaintenanceModifier', 'iConnectedCityMaintenanceModifier',
           'iWorldTradeRoutes', 'iTechShare', 'iInflationModifier', 'iNukeInterception']
AI_VALUED = ['iGlobalHappiness', 'iWorldHappiness', 'iGlobalHealth', 'iWorldHealth', 'iWorldTradeRoutes', 'iTechShare']
ERRS = []


def err(m):
    ERRS.append(m)


def read_tsv(path):
    lines = io.open(path, encoding='utf-8').read().splitlines()
    head = lines[0].split('\t')
    return [dict(zip(head, l.split('\t'))) for l in lines[1:] if l.strip()]


def ln(e):
    return etree.QName(e).localname


def kids(e):
    return [c for c in e if isinstance(c.tag, str)]


def projects_in(path):
    out = []
    for p in etree.parse(path).iter():
        if isinstance(p.tag, str) and ln(p) == 'ProjectInfo':
            out.append(p)
    return out


def effect_set(p):
    d = {}
    for c in kids(p):
        n = ln(c)
        if n in EFFECTS and (c.text or '').strip() not in ('', '0'):
            d[n] = int(c.text)
        elif n == 'CommerceModifiers':
            vals = [int((x.text or '0').strip()) for x in kids(c)]
            for i, v in enumerate(vals):
                if v:
                    d['commerce%d' % i] = v
        elif n == 'BonusProductionModifiers':
            d['bonus'] = etree.tostring(c)
    return tuple(sorted(d.items()))


def ctext(p, name):
    for c in kids(p):
        if ln(c) == name:
            return (c.text or '').strip()
    return None


# ------------------------------------------------------------------ the game
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs_r11_installed.json'), encoding='utf-8'))
PLAN = dict((d['type'], d) for d in read_tsv(os.path.join(R11, 'TECH_PLAN_R11.tsv')))
LIVE_CC = dict((d['type'], int(float(d['cost_col']))) for d in read_tsv(os.path.join(HZ, 'content', 'r7', 'cost_columns.tsv'))
               if d.get('cost_col', '').strip())
GRID = dict((d['type'], float(d['x_new'])) for d in read_tsv(os.path.join(R11, 'weave', 'grid_after.tsv'))
            if d.get('x_new', '').strip())
REG = {}
for d in read_tsv(os.path.join(HZ, 'content', 'r8', 'cost_levels_r8.tsv')):
    if d.get('cost_col', '').strip() and d.get('rule_REG', '').strip():
        REG.setdefault(int(d['cost_col']), int(d['rule_REG']))
HOUSE = {}
for line in io.open(os.path.join(HZ, 'survey', 'house_cost_rule.txt'), encoding='utf-8'):
    q = line.rstrip('\n').split('\t')
    if len(q) >= 3 and q[0].strip().isdigit():
        HOUSE[int(q[0])] = int(q[2])

live_files = [os.path.join(MOD, 'Assets', 'XML', 'GameInfo', 'CIV4ProjectInfo.xml')] + \
    glob.glob(os.path.join(MOD, 'Assets', 'Modules', '**', '*ProjectInfo*.xml'), recursive=True)
LIVE = {}
for f in live_files:
    for p in projects_in(f):
        LIVE[ctext(p, 'Type')] = (ctext(p, 'TechPrereq'), effect_set(p), os.path.basename(f))
STAGED_OTHER = {}
for f in glob.glob(os.path.join(STAGING, '*', 'Modules', '**', '*ProjectInfo*.xml'), recursive=True):
    code = os.path.relpath(f, STAGING).split(os.sep)[0]
    if code == 'JB':
        continue
    for p in projects_in(f):
        t = ctext(p, 'Type')
        if t not in LIVE:
            STAGED_OTHER[t] = (ctext(p, 'TechPrereq'), code)


def era_of(tech):
    if tech in PLAN and PLAN[tech].get('round') == '11':
        return PLAN[tech]['era'].upper()
    e = (R['techs'].get(tech) or {}).get('era', '')
    return e.replace('C2C_ERA_', '')


def cost_col(tech):
    if tech in PLAN:
        return int(PLAN[tech]['cost_col'])
    return LIVE_CC.get(tech)


def col(tech):
    if tech in PLAN:
        return float(PLAN[tech]['x_new'])
    return GRID.get(tech)


# ------------------------------------------------------------------ the batch
XML = os.path.join(JB, 'Modules', 'Horizons', 'Horizons_JB_CIV4ProjectInfo.xml')
TXT = os.path.join(JB, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_JB_CIV4GameText.xml')
OWN = projects_in(XML)
own_types = [ctext(p, 'Type') for p in OWN]
texts = {}
raw = io.open(TXT, 'rb').read()
try:
    raw.decode('ascii')
except UnicodeDecodeError:
    err('J4 the text file is not ASCII')
for t in etree.parse(TXT).iter():
    if isinstance(t.tag, str) and ln(t) == 'TEXT':
        tag = english = None
        for c in kids(t):
            if ln(c) == 'Tag':
                tag = c.text
            elif ln(c) == 'English':
                english = c.text or ''
        if tag in texts:
            err('J4 text key %s twice' % tag)
        texts[tag] = english
art = read_tsv(os.path.join(JB, 'art_JB.tsv'))
notes = io.open(os.path.join(JB, 'notes_JB.md'), encoding='utf-8').read()
src = notes.split('## Sources', 1)[1] if '## Sources' in notes else ''
if not src:
    err('J13 notes_JB.md has no "## Sources" section')

per_era = dict((e, 0) for e in ERAS)
seen_tech = {}
sets = {}
for p in OWN:
    t = ctext(p, 'Type')
    name = t[len('PROJECT_HZ_'):]
    tags = [ln(c) for c in kids(p)]
    for x in tags:
        if x not in ALLOWED:
            err('J3 %s: tag <%s> is not on the allowed list' % (t, x))
    if len(set(tags)) != len(tags):
        err('J3 %s: a tag appears twice' % t)
    tech = ctext(p, 'TechPrereq')
    # J5
    if not tech or tech == 'TECH_DUMMY':
        err('J5 %s: no technology' % t)
        continue
    live_ok = (R['techs'].get(tech) or {}).get('enabled')
    plan_ok = tech in PLAN and PLAN[tech].get('round') == '11'
    if not (live_ok or plan_ok):
        err('J5 %s: %s is neither an enabled live technology nor a round-11 plan row' % (t, tech))
    c = col(tech)
    if c is None or c < 25:
        err('J5 %s: %s at column %s (cut-off: 25 or later)' % (t, tech, c))
    # J1
    e = era_of(tech)
    if e == 'GALACTIC':
        e = 'STELLAR'
    if e in per_era:
        per_era[e] += 1
    elif e != 'STELLAR':
        err('J1 %s: era %s of %s is outside Classical..Stellar' % (t, e, tech))
    # J2
    cc = cost_col(tech)
    cost = int(ctext(p, 'iCost') or 0)
    if cc is None or cc not in REG:
        err('J2 %s: no cost column for %s' % (t, tech))
    else:
        want = 8 * REG[cc]
        if cost != want:
            err('J2 %s: iCost %d, rule says 8 x %d (cost col %d) = %d' % (t, cost, REG[cc], cc, want))
        if HOUSE.get(cc) not in (None, REG[cc]):
            err('J2 cost col %d: cost_levels %d differs from house_cost_rule %d' % (cc, REG[cc], HOUSE[cc]))
    # J6
    g, tm = ctext(p, 'iMaxGlobalInstances'), ctext(p, 'iMaxTeamInstances')
    if not ((g == '1') ^ (tm == '1')):
        err('J6 %s: exactly one of iMaxGlobalInstances 1 / iMaxTeamInstances 1 (have %s / %s)' % (t, g, tm))
    # J7
    if tech in seen_tech:
        err('J7 %s and %s share %s' % (t, seen_tech[tech], tech))
    seen_tech[tech] = t
    for lt, (ltech, _s, f) in LIVE.items():
        if ltech == tech and lt not in own_types:
            err('J7 %s: live project %s (%s) is already on %s' % (t, lt, f, tech))
    for st, (stech, code) in STAGED_OTHER.items():
        if stech == tech:
            err('J7 %s: staged project %s (%s) is already on %s' % (t, st, code, tech))
    # J8
    es = effect_set(p)
    if not es:
        err('J8 %s: no effect' % t)
    for lt, (_lt, ls, f) in LIVE.items():
        if lt not in own_types and ls == es and es:
            err('J8 %s has the same effects as live %s (%s)' % (t, lt, f))
    if es in sets:
        err('J8 %s has the same effects as %s' % (t, sets[es]))
    sets[es] = t
    # J9
    any_ = ctext(p, 'AnyonePrereqProject')
    needs = []
    for cnode in kids(p):
        if ln(cnode) == 'PrereqProjects':
            for pp in kids(cnode):
                needs.append(ctext(pp, 'ProjectType'))
                if int(ctext(pp, 'iNeeded') or 0) < 1:
                    err('J9 %s: PrereqProject with iNeeded < 1' % t)
    for q in ([any_] if any_ else []) + needs:
        if q == t:
            err('J9 %s needs itself' % t)
        elif q in own_types:
            qp = OWN[own_types.index(q)]
            qc = col(ctext(qp, 'TechPrereq'))
            if qc is not None and c is not None and qc > c:
                err('J9 %s (x%s) needs %s at the later column x%s' % (t, c, q, qc))
        elif q not in LIVE:
            err('J9 %s needs %s, which does not exist' % (t, q))
        else:
            qc = col(LIVE[q][0])
            if qc is not None and c is not None and qc > c:
                err('J9 %s (x%s) needs %s at the later column x%s' % (t, c, q, qc))
    # J10
    aid = 'hz_proj_' + name.lower()
    if ctext(p, 'Button') != 'Art/Interface/Buttons/Horizons/%s.dds' % aid:
        err('J10 %s: Button %s' % (t, ctext(p, 'Button')))
    if ctext(p, 'MovieDefineTag') != 'ART_DEF_MOVIE_HZ_' + name:
        err('J10 %s: MovieDefineTag %s' % (t, ctext(p, 'MovieDefineTag')))
    kinds = sorted(r['kind'] for r in art if r['id'] == aid)
    if kinds != ['icon', 'splash']:
        err('J10 %s: art rows %s (want icon + splash)' % (t, kinds))
    for r in art:
        if r['id'] == aid and len(r.get('brief', '').split()) < 12:
            err('J10 %s: %s brief too short' % (t, r['kind']))
    # J11
    if not any(k.startswith('commerce') or k in AI_VALUED for k, _v in es):
        err('J11 %s: no effect the AI values' % t)
    # J12
    cats = [x.text for cnode in kids(p) if ln(cnode) == 'MapCategoryTypes' for x in kids(cnode)]
    if 'MAPCATEGORY_EARTH' not in cats:
        err('J12 %s: MapCategoryTypes %s' % (t, cats))
    # J4
    for key, need in (('TXT_KEY_' + t, ctext(p, 'Description')), ('TXT_KEY_%s_PEDIA' % t, ctext(p, 'Civilopedia')),
                      ('TXT_KEY_%s_STRATEGY' % t, ctext(p, 'Strategy'))):
        if need != key:
            err('J4 %s: XML names %s, expected %s' % (t, need, key))
        v = texts.get(key)
        if not v:
            err('J4 %s: text %s missing or empty' % (t, key))
            continue
        if re.search(r'[%&<>]', v):
            err('J4 %s: forbidden character in %s' % (t, key))
    pedia = texts.get('TXT_KEY_%s_PEDIA' % t) or ''
    n = len(pedia.split())
    if not 90 <= n <= 170:
        err('J4 %s: pedia %d words (90-170)' % (t, n))
    st = texts.get('TXT_KEY_%s_STRATEGY' % t) or ''
    if re.search(r'\d', st):
        err('J4 %s: digits in the strategy text' % t)
    if not 1 <= len([s for s in re.split(r'[.!?](\s|$)', st) if s and s.strip()]) <= 2:
        err('J4 %s: strategy is not 1-2 sentences' % t)
    # J13
    title = texts.get('TXT_KEY_' + t) or ''
    if title and title not in src:
        err('J13 %s: "%s" has no entry in the Sources section of notes_JB.md' % (t, title))

for e in ERAS:
    if per_era[e] < 2:
        err('J1 era %s has %d projects (at least 2)' % (e, per_era[e]))
extra = [k for k in texts if not any(k.startswith('TXT_KEY_' + t) for t in own_types)]
for k in extra:
    err('J4 text key %s belongs to no project' % k)

for m in ERRS:
    print('ERROR', m)
print('verify_jb: %d projects (%s), %d text keys, %d art rows - %d errors'
      % (len(OWN), ' '.join('%s %d' % (e[:4].title(), per_era[e]) for e in ERAS), len(texts), len(art), len(ERRS)))
sys.exit(1 if ERRS else 0)
