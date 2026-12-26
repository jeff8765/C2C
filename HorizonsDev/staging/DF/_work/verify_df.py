# -*- coding: ascii -*-
"""verify_df.py - the rules of batch DF (round 8 "Crescendo": the Great Filters) that the general validator cannot know.

    python verify_df.py            (read-only; run after gen_df.py)

Reads the generated XML with a real XML parser, filters_DF.tsv exactly as batch DA's _work/gen_da_data.py parses it,
the live name table (content/r8/names_existing_r8.tsv), the technology plan and DA's HzCrescendo.py constants.
Prints one line per problem and a last line "verify_df: N errors, M warnings".
"""
import csv, io, os, re, sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
STAGING = os.path.dirname(OUT)
HZ = os.path.dirname(STAGING)
R8 = os.path.join(HZ, 'content', 'r8')
sys.path.insert(0, HERE)
import gen_df as G  # noqa: E402  (the table: names, numbers, texts)

ERR, WARN = [], []


def err(s):
    ERR.append(s)


def warn(s):
    WARN.append(s)


def strip_ns(root):
    for el in root.iter():
        if '}' in el.tag:
            el.tag = el.tag.split('}', 1)[1]
    return root


def load(name):
    p = os.path.join(OUT, 'Modules', 'Horizons', name)
    return strip_ns(ET.parse(p).getroot())


def txt(el, tag, default=None):
    c = el.find(tag)
    return c.text.strip() if c is not None and c.text is not None else default


def ival(el, tag, default=0):
    v = txt(el, tag)
    return int(v) if v not in (None, '') else default


# ------------------------------------------------------------------ inputs
B = dict((txt(b, 'Type'), b) for b in load('Horizons_DF_CIV4BuildingInfos.xml').iter('BuildingInfo'))
TR = dict((txt(t, 'Type'), t) for t in load('Horizons_DF_CIV4EventTriggerInfos.xml').iter('EventTriggerInfo'))
EV = dict((txt(e, 'Type'), e) for e in load('Horizons_DF_CIV4EventInfos.xml').iter('EventInfo'))
gt = strip_ns(ET.parse(os.path.join(OUT, 'XML', 'GameText', 'Modules', 'Horizons',
                                    'Horizons_DF_CIV4GameText.xml')).getroot())
TEXT = {}
for t in gt.iter('TEXT'):
    k = txt(t, 'Tag')
    if k in TEXT:
        err('text key %s twice' % k)
    TEXT[k] = t.find('English').text or ''

LIVE = {}           # type -> (kind, name, state, dead)
with io.open(os.path.join(R8, 'names_existing_r8.tsv'), encoding='utf-8') as f:
    for ln in f.read().splitlines()[1:]:
        c = ln.split('\t')
        if len(c) >= 10 and c[1] not in LIVE:
            LIVE[c[1]] = (c[0], c[2], c[6], c[9])
TREE = {}
with io.open(os.path.join(R8, 'tech_tree_r8.tsv'), encoding='utf-8') as f:
    for r in csv.DictReader(f, delimiter='\t'):
        TREE[r['type']] = r
SOL = set(G.SOL)
HOOKS = dict(offer='hzFilterOffer', decline='hzFilterCanDecline', warn='hzFilterWarn', trial='hzFilterTrial',
             ready='hzFilterCanReady', record='hzFilterRecord')
DA_PY = os.path.join(STAGING, 'DA', 'Python', 'Contrib', 'HzCrescendo.py')
DA_WRAP = os.path.join(STAGING, 'DA', 'Python', 'wrappers_DA.py')
DA_DATA = os.path.join(STAGING, 'DA', 'Python', 'Contrib', 'HzCrescendoData.py')
CAPSTONES = ('WALL', 'BELL', 'SHADOW')
FORBIDDEN_EVENT_TAGS = ('iTechPercent', 'iTechCostPercent', 'Tech', 'iPopulationChange', 'iRevoltTurns', 'iFood',
                        'iFoodPercent', 'BuildingExtraHappies', 'BuildingExtraHealths', 'iCulture', 'bDeclareWar',
                        'CommerceModifiers', 'YieldModifiers', 'AdditionalEvents', 'ClearEvents', 'iInflationMod')


def kind_of(b):
    if txt(b, 'iMaxPlayerInstances') == '1':
        return 'NW'
    if txt(b, 'iMaxGlobalInstances') == '1':
        return 'WW'
    return 'REG'


# ------------------------------------------------------------------ 1. filters_DF.tsv, parsed as DA parses it
def da_parse(path):
    rows = []
    with open(path, encoding='utf-8') as f:
        rd = csv.DictReader(f, delimiter='\t')
        want = ['k', 'era', 'warn_trigger', 'trial_trigger', 'warn_events', 'ready_event', 'price_event',
                'endure_event', 'prepared']
        if rd.fieldnames != want:
            err('filters_DF.tsv header %s, DA expects %s' % (rd.fieldnames, want))
        for r in rd:
            alts = []
            for a in (r.get('prepared') or '').split(';'):
                a = a.strip()
                if not a:
                    continue
                if a.startswith('tech:'):
                    alts.append(('tech', a[5:].strip()))
                elif a.startswith('capstone:'):
                    alts.append(('capstone', a[9:].strip()))
                elif a.startswith('building:'):
                    t, n = a[9:].split('>=')
                    alts.append(('building', t.strip(), int(n)))
                elif a.startswith('prep>='):
                    alts.append(('prep', int(a[6:])))
                else:
                    err('filters_DF.tsv: unknown alternative %r (DA would refuse it)' % a)
            rows.append(dict(k=int(r['k']), era=r['era'].strip(), warn=r['warn_trigger'].strip(),
                             trial=r['trial_trigger'].strip(),
                             wev=[x.strip() for x in r['warn_events'].split(',') if x.strip()],
                             ready=r['ready_event'].strip(), price=r['price_event'].strip(),
                             endure=r['endure_event'].strip(), alts=alts))
    return rows


ROWS = da_parse(os.path.join(OUT, 'filters_DF.tsv'))
ERA_ORDER = ['C2C_ERA_ATOMIC', 'C2C_ERA_INFORMATION', 'C2C_ERA_NANOTECH', 'C2C_ERA_TRANSHUMAN', 'C2C_ERA_GALACTIC']
if len(ROWS) != 12:
    err('%d filters; the guide asks twelve' % len(ROWS))
if [r['k'] for r in ROWS] != list(range(1, len(ROWS) + 1)):
    err('filters_DF.tsv: k must run 1..n in file order')
last = -1
for r in ROWS:
    if r['era'] not in ERA_ORDER:
        err('filter %d: era %s outside Atomic..Galactic' % (r['k'], r['era']))
        continue
    i = ERA_ORDER.index(r['era'])
    if i < last:
        err('filter %d: rows not in era order' % r['k'])
    last = i
eras_used = set(r['era'] for r in ROWS)
for e in ERA_ORDER:
    if e not in eras_used:
        warn('no crisis in %s' % e)

# DA's era table knows every era
if os.path.exists(DA_DATA):
    dd = io.open(DA_DATA, encoding='utf-8').read()
    for e in eras_used:
        if '"%s"' % e not in dd:
            err('DA ERA_GATEWAYS lacks %s' % e)
else:
    warn('DA not staged: HzCrescendoData.py missing (era table not checked)')

# ------------------------------------------------------------------ 2. the alternatives: fixed capstones and LIVE buildings only
for r in ROWS:
    kinds = set(a[0] for a in r['alts'])
    if len(r['alts']) < 2:
        err('filter %d: fewer than two ways to be ready' % r['k'])
    if 'capstone' not in kinds:
        warn('filter %d: no capstone of the Wall / Bell / Shadow among the alternatives' % r['k'])
    for a in r['alts']:
        if a[0] == 'tech':
            t = a[1]
            if t not in G.PLAN_R8 and not (t in LIVE and LIVE[t][0] == 'tech' and not LIVE[t][2] and not LIVE[t][3]):
                err('filter %d: technology %s is neither a round-8 plan technology nor a live enabled one' % (r['k'], t))
            if t in TREE and TREE[t].get('enabled') != 'yes':
                err('filter %d: technology %s is not enabled' % (r['k'], t))
        elif a[0] == 'capstone':
            if a[1] not in CAPSTONES:
                err('filter %d: capstone %s is not one of the Wall / Bell / Shadow' % (r['k'], a[1]))
        elif a[0] == 'building':
            t, n = a[1], a[2]
            if t.startswith('BUILDING_HZ_') and t in G.SPEC_BY_TYPE:
                err('filter %d: %s is a building of this batch - only fixed capstone Types and LIVE buildings '
                    '(coordinator, 2026-11-15)' % (r['k'], t))
            elif t not in LIVE or LIVE[t][0] != 'building':
                err('filter %d: %s is not a live building' % (r['k'], t))
            elif LIVE[t][2] or LIVE[t][3]:
                err('filter %d: %s is dead / gated content (%s %s)' % (r['k'], t, LIVE[t][2], LIVE[t][3]))
            if n < 1 or n > 5:
                err('filter %d: count %d for %s outside 1..5' % (r['k'], n, t))
        elif a[0] == 'prep':
            if not G.USE_PREPAREDNESS:
                err('filter %d: prep alternative while USE_PREPAREDNESS is off' % r['k'])
            if a[1] not in G.PREP_NAMES:
                err('filter %d: Preparedness %d is not the lower bound of a YP level' % (r['k'], a[1]))

# ------------------------------------------------------------------ 3. triggers and events
def check_trigger(t, hook, events, capital):
    x = TR.get(t)
    if x is None:
        err('trigger %s missing' % t)
        return
    if ival(x, 'iWeight') != -1:
        err('%s: iWeight must be -1' % t)
    if ival(x, 'iPercentGamesActive') != 100:
        err('%s: iPercentGamesActive must be 100' % t)
    if ival(x, 'bRecurring', 0) != 0:
        err('%s: must not be recurring' % t)
    if txt(x, 'PythonCanDo') != hook:
        err('%s: PythonCanDo %s, expected %s' % (t, txt(x, 'PythonCanDo'), hook))
    evs = [e.text for e in x.find('Events')]
    if evs != events:
        err('%s: events %s, expected %s' % (t, evs, events))
    req = x.find('BuildingsRequired')
    if capital:
        if ival(x, 'bPickCity') != 1 or req is None or [b.text for b in req] != [G.PALACE] or ival(x, 'iNumBuildings') != 1:
            err('%s: must pick the capital (bPickCity 1, BuildingsRequired BUILDING_PALACE, iNumBuildings 1)' % t)
    else:
        if ival(x, 'bPickCity') or req is not None:
            err('%s: a warning picks no city' % t)
    for tag in ('AndPreReqs', 'OrPreReqs', 'ObsoleteTechs', 'PrereqEvents', 'Civic', 'iMinPopulation'):
        if x.find(tag) is not None:
            err('%s: %s would make the trigger impossible for a while; DA paces it (only PythonCanDo)' % (t, tag))
    art = txt(x, 'EventArt') or ''
    if not re.match(r'^Art/Event_Images/Horizons/hz_df_[a-z_]+\.dds$', art):
        err('%s: EventArt %r' % (t, art))
    tt = x.find('TriggerTexts/TriggerText/Text')
    if tt is None or tt.text not in TEXT:
        err('%s: trigger text missing' % t)


def effects(e):
    return dict((c.tag, (c.text or '').strip()) for c in e)


def check_event(name, beat, lesson=None):
    e = EV.get(name)
    if e is None:
        err('event %s missing' % name)
        return
    fx = effects(e)
    if txt(e, 'Description') not in TEXT:
        err('%s: description text missing' % name)
    for tag in FORBIDDEN_EVENT_TAGS:
        if tag in fx:
            err('%s: forbidden tag %s' % (name, tag))
    cb = fx.get('PythonCallback')
    cando = fx.get('PythonCanDo')
    if beat in ('warn', 'ready', 'price', 'endure') and cb != HOOKS['record']:
        err('%s: PythonCallback %s, expected %s' % (name, cb, HOOKS['record']))
    if beat in ('accept', 'decline') and cb:
        err('%s: the offer reads the ACCEPTED marker, no callback wanted' % name)
    if beat == 'warn':
        extra = [k for k in fx if k not in ('Type', 'Description', 'PythonCallback', 'Button', 'iAIValue')]
        if extra:
            err('%s: a warning has no effect (found %s)' % (name, extra))
        return
    if fx.get('bPickCity') != '1':
        err('%s: must be a city event (bPickCity 1)' % name)
    gold = int(fx.get('iGold', '0'))
    if beat == 'ready':
        if cando != HOOKS['ready']:
            err('%s: PythonCanDo %s, expected %s' % (name, cando, HOOKS['ready']))
        if gold:
            err('%s: "we were ready" costs nothing' % name)
    elif beat == 'price':
        if cando:
            err('%s: the price choice has no condition but its gold' % name)
        if gold >= 0 or fx.get('bGameSpeedScale') != '1':
            err('%s: the price must be a negative iGold with bGameSpeedScale 1' % name)
    elif beat == 'endure':
        if cando:
            err('%s: "endure it" must always be possible' % name)
        for tag in ('iGold', 'iRandomGold', 'Building', 'iBuildingChange', 'FreeUnit'):
            if tag in fx:
                err('%s: "endure it" may not carry %s (leak rule / no lesson)' % (name, tag))
        if int(fx.get('iMinPillage', '0')) > 0:
            err('%s: iMinPillage > 0 can make the choice impossible' % name)
        anger = int(fx.get('iHurryAnger', '0'))
        pill = int(fx.get('iMaxPillage', '0'))
        drain = 0
        pr = e.find('Properties')
        if pr is not None:
            for p in pr.iter('Property'):
                if txt(p, 'PropertyType') != G.PREP:
                    err('%s: only Preparedness may change' % name)
                v = ival(p, 'iPropertyValue')
                if not -300 <= v < 0:
                    err('%s: Preparedness change %d outside -300..-1' % (name, v))
                drain = -v
        if not (anger or pill or drain):
            err('%s: "endure it" carries no loss at all' % name)
        if anger > 3 or pill > 4:
            err('%s: loss too large (anger %d, pillage %d)' % (name, anger, pill))
    elif beat == 'accept':
        if cando:
            err('%s: accepting must always be possible (every AI accepts)' % name)
    elif beat == 'decline':
        if cando != HOOKS['decline']:
            err('%s: PythonCanDo %s, expected %s' % (name, cando, HOOKS['decline']))
    if lesson is not None:
        if fx.get('Building') != lesson or fx.get('iBuildingChange') != '1':
            err('%s: must grant %s (Building + iBuildingChange 1)' % (name, lesson))


check_trigger('EVENTTRIGGER_HZ_DF_OFFER', HOOKS['offer'], ['EVENT_HZ_DF_OFFER_1', 'EVENT_HZ_DF_OFFER_2'], True)
check_event('EVENT_HZ_DF_OFFER_1', 'accept', G.ACCEPTED)
check_event('EVENT_HZ_DF_OFFER_2', 'decline', G.DECLINED)
lessons_used = {}
for r in ROWS:
    check_trigger(r['warn'], HOOKS['warn'], r['wev'], False)
    check_trigger(r['trial'], HOOKS['trial'], [r['ready'], r['price'], r['endure']], True)
    if len(r['wev']) != 1:
        err('filter %d: one warning event expected' % r['k'])
    for w in r['wev']:
        check_event(w, 'warn')
    ready = EV.get(r['ready'])
    lesson = txt(ready, 'Building') if ready is not None else None
    lessons_used.setdefault(lesson, []).append(r['k'])
    check_event(r['ready'], 'ready', lesson)
    check_event(r['price'], 'price', lesson)
    check_event(r['endure'], 'endure')
    pe = EV.get(r['price'])
    if pe is not None and -ival(pe, 'iGold') != G.PRICE[r['era']]:
        err('filter %d: price %d, the era asks %d' % (r['k'], -ival(pe, 'iGold'), G.PRICE[r['era']]))
used = set(TR) - set(r['warn'] for r in ROWS) - set(r['trial'] for r in ROWS) - set(['EVENTTRIGGER_HZ_DF_OFFER'])
if used:
    err('triggers not in filters_DF.tsv: %s' % sorted(used))
for t, ks in lessons_used.items():
    if len(ks) != 1:
        err('lesson %s used by filters %s' % (t, ks))

# ------------------------------------------------------------------ 4. buildings
for t, b in B.items():
    kind = kind_of(b)
    cats = set(c.text for c in b.iter('MapCategoryType'))
    cost = ival(b, 'iCost')
    if t in (G.ACCEPTED, G.DECLINED) or t in lessons_used:
        if cost != -1 or txt(b, 'PrereqTech') or txt(b, 'bNeverCapture') != '1' or txt(b, 'bNukeImmune') != '1':
            err('%s: a granted building has iCost -1, no PrereqTech, bNeverCapture 1, bNukeImmune 1' % t)
        if cats != SOL:
            err('%s: a granted building lists the eight Sol map categories (the capital may be anywhere)' % t)
        if txt(b, 'ObsoleteTech'):
            err('%s: a lesson never obsoletes' % t)
        if t in (G.ACCEPTED, G.DECLINED):
            if txt(b, 'Help') not in TEXT:
                err('%s: a marker needs its Help text' % t)
            fx = [c.tag for c in b if c.tag.startswith(('iGlobal', 'Global', 'Yield', 'Commerce', 'iHappiness',
                                                         'iHealth', 'PropertyManipulators'))]
            if fx:
                err('%s: a marker has no effect (found %s)' % (t, fx))
        continue
    if cost == -1:
        err('%s: iCost -1 on a building no event grants' % t)
        continue
    tech = txt(b, 'PrereqTech')
    if tech not in G.PLAN_DF:
        err('%s: PrereqTech %s is not a DF technology' % (t, tech))
        continue
    want = G.COST_BASE[int(G.PLAN_DF[tech]['cost_col'])] * (2 if kind == 'NW' else 1)
    if cost != want:
        err('%s: iCost %d, the table at cost_col %s asks %d' % (t, cost, G.PLAN_DF[tech]['cost_col'], want))
    space_only = 'MAPCATEGORY_EARTH' not in cats
    if space_only and ival(b, 'iHurryCostModifier') != 10000:
        err('%s: a space building has iHurryCostModifier 10000' % t)
    if txt(b, 'ObsoleteTech'):
        err('%s: no ObsoleteTech in this batch' % t)
    for ps in b.iter('PropertySource'):
        if txt(ps, 'PropertyType') == G.PREP:
            if not G.USE_PREPAREDNESS:
                err('%s: Preparedness source while USE_PREPAREDNESS is off' % t)
            if ival(ps, 'iAmountPerTurn') not in (2, 5, 10):
                err('%s: Preparedness source must be 2, 5 or 10' % t)
            if ps.find('GameObjectType') is not None:
                err('%s: no GameObjectType on a building source (YP block 1)' % t)
    if len(list(b.iter('PropertyManipulators'))) > 1:
        err('%s: two PropertyManipulators blocks (the reader takes the first)' % t)
    if t == G.VIGIL:
        if kind != 'NW':
            err('The Long Vigil must be a National Wonder')
        pab = dict((txt(p, 'BuildingType'), ival(p, 'iNumBuildingNeeded')) for p in b.iter('PrereqBuilding'))
        for w in ('WALL', 'BELL'):
            if pab.get('BUILDING_HZ_CAPSTONE_' + w) != 1:
                err('The Long Vigil must need BUILDING_HZ_CAPSTONE_%s once' % w)
        if txt(b, 'bForceNoPrereqScaling') != '1':
            err('The Long Vigil: bForceNoPrereqScaling 1 (counts must not grow with the map)')
        if not txt(b, 'MovieDefineTag'):
            err('The Long Vigil: MovieDefineTag (splash)')
        if TEXT.get('TXT_KEY_' + t) != 'The Long Vigil':
            err('The Long Vigil: fixed display name')
if G.VIGIL not in B:
    err('The Long Vigil is missing')
for tech in G.PLAN_DF:
    regs = [t for t, b in B.items() if txt(b, 'PrereqTech') == tech and kind_of(b) == 'REG']
    if not regs:
        err('%s unlocks no ordinary building' % tech)

# ------------------------------------------------------------------ 5. texts
PH = re.compile(r'%[sdD]\d+(?::\d+)?(?:_[a-z_]+)?')
for k, v in TEXT.items():
    try:
        v.encode('ascii')
    except UnicodeEncodeError:
        err('%s: not ASCII' % k)
    if re.search(r'[<>&]', v):
        err('%s: raw < > or &' % k)
    if '--' in v or chr(0x2014) in v or chr(0x2013) in v:
        err('%s: long dash' % k)
    phs = PH.findall(v)
    bad = [p for p in phs if p != '%s2_city']
    if bad or ('%' in PH.sub('', v)):
        err('%s: stray placeholder or percent sign %s' % (k, bad))
    if phs and not k.startswith('TXT_KEY_EVENT_TRIGGER_HZ_DF_TRIAL_'):
        err('%s: %%s2_city only in a trial body (the capital is picked there)' % k)
for r in ROWS:
    body = TEXT.get('TXT_KEY_EVENT_TRIGGER_HZ_DF_TRIAL_' + r['trial'].split('_TRIAL_')[1], '')
    if body.count('%s2_city') != 1:
        err('%s: the trial body names the capital once (%%s2_city)' % r['trial'])
    for kk in ('TXT_KEY_EVENT_TRIGGER_HZ_DF_WARN_' + r['warn'].split('_WARN_')[1], 'TXT_KEY_EVENT_TRIGGER_HZ_DF_TRIAL_'
               + r['trial'].split('_TRIAL_')[1]):
        if 'We will count as ready if' not in TEXT.get(kk, ''):
            err('%s: the readiness line is missing' % kk)
    wbody = TEXT.get('TXT_KEY_EVENT_TRIGGER_HZ_DF_WARN_' + r['warn'].split('_WARN_')[1], '').split('[NEWLINE]')[0]
    n = len(wbody.split())
    if not 50 <= n <= 110:
        warn('%s: warning prose %d words (50..110)' % (r['warn'], n))
for t in G.PLAN_DF:
    p = TEXT.get('TXT_KEY_%s_PEDIA' % t, '')
    n = len(p.split())
    if not 120 <= n <= 200:
        err('%s: pedia %d words (120..200)' % (t, n))
    q = TEXT.get('TXT_KEY_%s_QUOTE' % t, '')
    if not re.match(r'^"[^"]+" - [A-Z]', q) or len(q) > 220:
        err('%s: quote format or length (%d): %s' % (t, len(q), q[:60]))
    if TEXT.get('TXT_KEY_' + t) != G.PLAN_DF[t]['name']:
        err('%s: name differs from the plan' % t)
    for s in ('_STRATEGY',):
        if not TEXT.get('TXT_KEY_%s%s' % (t, s)):
            err('%s: %s missing' % (t, s))
for t, b in B.items():
    for tag in ('Description', 'Civilopedia', 'Strategy'):
        if txt(b, tag) not in TEXT:
            err('%s: %s text missing' % (t, tag))
names = [TEXT[txt(b, 'Description')] for b in B.values()]
if len(set(names)) != len(names):
    err('two buildings share a display name')

# ------------------------------------------------------------------ 6. agreement with batch DA's Python
if os.path.exists(DA_PY):
    py = io.open(DA_PY, encoding='utf-8').read()
    m = re.search(r'^TRIAL_DELAY = (\d+)', py, re.M)
    g = re.search(r'^FILTER_GAP = (\d+)', py, re.M)
    if not m or int(m.group(1)) != 10:
        err('DA TRIAL_DELAY is %s; the texts say "about ten turns"' % (m.group(1) if m else None))
    if not g or int(g.group(1)) != 25:
        err('DA FILTER_GAP is %s; the marker help says 25 turns' % (g.group(1) if g else None))
    wr = io.open(DA_WRAP, encoding='utf-8').read() if os.path.exists(DA_WRAP) else ''
    for h in HOOKS.values():
        if 'def %s(' % h not in wr:
            err('wrapper %s is not in DA\'s wrappers_DA.py' % h)
else:
    warn('DA not staged: hooks not checked against HzCrescendo.py')

# ------------------------------------------------------------------ 7. side files
with io.open(os.path.join(OUT, 'techs_DF.tsv'), encoding='utf-8') as f:
    rows = list(csv.DictReader(f, delimiter='\t'))
if set(r['type'] for r in rows) != set(G.PLAN_DF) or len(rows) != len(G.PLAN_DF):
    err('techs_DF.tsv does not hold exactly the DF plan rows')
for r in rows:
    if r['effects'].strip():
        warn('%s carries a direct effect %s' % (r['type'], r['effects']))
    if not re.match(r'^(FLAVOR_[A-Z]+:\d+;?){2,4}$', r['flavors']):
        err('%s: flavors %r' % (r['type'], r['flavors']))
    if int(dict(x.split(':') for x in r['flavors'].split(';')).get('FLAVOR_MILITARY', '0')) > 3:
        err('%s: FLAVOR_MILITARY above 3' % r['type'])
with io.open(os.path.join(OUT, 'art_DF.tsv'), encoding='utf-8') as f:
    art = list(csv.DictReader(f, delimiter='\t'))
ids = set((a['id'], a['kind']) for a in art)
for t in G.PLAN_DF:
    if ('hz_tech_' + t[len('TECH_HZ_'):].lower(), 'icon') not in ids:
        err('art: no icon for %s' % t)
for t, b in B.items():
    i = 'hz_' + t[len('BUILDING_HZ_'):].lower()
    if (i, 'icon') not in ids:
        err('art: no icon for %s' % t)
    if kind_of(b) == 'NW' and (i, 'splash') not in ids:
        err('art: no splash for %s' % t)
for t, x in TR.items():
    i = re.sub(r'^.*/(hz_df_[a-z_]+)\.dds$', r'\1', txt(x, 'EventArt') or '')
    if (i, 'event') not in ids:
        err('art: no event picture %s for %s' % (i, t))
for a in art:
    if len(a['brief'].split()) < 15:
        warn('art %s: brief of %d words' % (a['id'], len(a['brief'].split())))

for s in ERR:
    print('ERROR  ' + s)
for s in WARN:
    print('WARN   ' + s)
print('verify_df: %d errors, %d warnings (%d filters, %d buildings, %d triggers, %d events, %d text keys)'
      % (len(ERR), len(WARN), len(ROWS), len(B), len(TR), len(EV), len(TEXT)))
sys.exit(1 if ERR else 0)
