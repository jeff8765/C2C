# -*- coding: utf-8 -*-
"""verify_zc.py - independent post-emit check of the generated ZC files (does not import gen_zc).
Adapted from staging/AV/_work/verify_av.py (round 6).

Re-derives the rules of ROUND7_GUIDE.md "Stories" and of rounds 4-6 from the XML on disk, the round-7 plan
(content/r7/TECH_PLAN_R7.tsv) and the live mod (core XML + enabled modules):
  * schema order of child tags (C2C_CIV4EventSchema.xml), no duplicate child tags
  * Types EVENTTRIGGER_HZ_ZC_E<nn>_<NAME> / EVENT_HZ_ZC_E<nn>_<NAME>_1..3; three choices each
  * exactly ONE technology (AndPreReqs), a TECH_HZ_* of the plan, of one of the threads TW TU TB TE TO TD; <nn> =
    the plan era of that technology; three stories per thread on three different technologies, over >= 2 eras
  * ObsoleteTechs = the gateway technology two eras later (live, enabled), none for eras 09 and 10
  * iWeight -1, PythonCanDo hzTapestryStoryTurn and no other hook, not recurring, not global, iPercentGamesActive
    100, bPickCity 1, iMinPopulation >= 1; only the allowed trigger tags
  * BuildingsRequired only LIVE buildings that are never obsolete and never replaced (active), iNumBuildings 1; no
    Type of a round-7 batch anywhere
  * every event a city event (bPickCity 1); no forbidden effect (iTechPercent, Tech, iFood, BuildingExtra*, chains,
    quests, Python, population, buildings, plots ...); gold with bGameSpeedScale, iRandomGold only with iGold of the
    same sign; specialists exist, one each; magnitudes inside the era envelope (restated here)
  * one choice per trigger that costs nothing (no gold cost, no culture, no tech)
  * texts: every key defined once and referenced, unique against the mod and other staged batches, ASCII, no long
    dash, no curly quote, no %, < > & [ ] ", placeholders per kind, popup bodies 50-105 words naming the city once,
    buttons <= 14 words; NAMEs not already used by an existing event trigger
  * art_ZC.tsv: header id/kind/subject/brief, one event row per trigger in file order, id = EventArt file name
"""
import os, re, sys, glob, collections
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
STAGING = os.path.dirname(OUT)
HZ = os.path.dirname(STAGING)
MOD = os.path.dirname(HZ)
ASSETS = os.path.join(MOD, 'Assets')
B = 'ZC'
THREADS = ('TW', 'TU', 'TB', 'TE', 'TO', 'TD')
HOOK = 'hzTapestryStoryTurn'
ERAS = ['PREHISTORIC', 'ANCIENT', 'CLASSICAL', 'MEDIEVAL', 'RENAISSANCE', 'INDUSTRIAL', 'ATOMIC', 'INFORMATION',
        'NANOTECH', 'TRANSHUMAN', 'STELLAR']
GATEWAYS = [None, 'TECH_SEDENTARY_LIFESTYLE', 'TECH_CLASSICAL_LIFESTYLE', 'TECH_MEDIEVAL_LIFESTYLE',
            'TECH_RENAISSANCE_LIFESTYLE', 'TECH_INDUSTRIAL_LIFESTYLE', 'TECH_ATOMIC_LIFESTYLE',
            'TECH_INFORMATION_LIFESTYLE', 'TECH_NANOTECH_LIFESTYLE', 'TECH_TRANSHUMAN_LIFESTYLE',
            'TECH_GALACTIC_LIFESTYLE']
GOLD_GAIN_MAX = [60, 120, 250, 350, 1000, 1800, 2500, 5000, 24000, 30000, 40000]
CULTURE_MAX = [120, 200, 300, 300, 800, 1000, 1500, 3000, 8000, 10000, 12000]
PERM_MAX = [1, 1, 1, 1, 1, 1, 2, 2, 3, 3, 3]
FESTIVAL_MAX = [10, 10, 10, 10, 10, 10, 10, 10, 15, 15, 15]
R7_BATCH_DIRS = ('TL', 'TH', 'TN', 'TC', 'TK', 'TQ', 'TM', 'TS', 'TJ', 'TP', 'TA', 'TF', 'TG', 'TW', 'TU', 'TB', 'TE',
                 'TO', 'TD', 'TV', 'TI', 'TR', 'TX', 'TY', 'ZA', 'ZB')
problems, notes = [], []


def bad(msg):
    problems.append(msg)


def ln(el):
    t = el.tag
    return t.rsplit('}', 1)[-1] if isinstance(t, str) else None


def parse(path):
    return etree.parse(path, etree.XMLParser(remove_comments=True, huge_tree=True)).getroot()


def kids(el):
    return [c for c in el if ln(c)]


def val(el, name, default=None):
    for c in el:
        if ln(c) == name:
            return (c.text or '').strip()
    return default


def ival(el, name):
    v = val(el, name)
    return int(v) if v not in (None, '') else 0


def has(el, name):
    return any(ln(c) == name for c in el)


def leaves(el, block, leaf):
    for c in el:
        if ln(c) == block:
            return [(x.text or '').strip() for x in c.iter() if ln(x) == leaf]
    return []


def schema_order(name):
    src = open(os.path.join(ASSETS, 'XML', 'Schema', 'C2C_CIV4EventSchema.xml'), encoding='utf-8', errors='replace').read()
    m = re.search(r'<ElementType name="%s"[^>]*>(.*?)</ElementType>' % name, src, re.S)
    return re.findall(r'<element type="(\w+)"', m.group(1))


def mlf_enabled_dirs():
    out = []

    def walk(d):
        mlf = os.path.join(d, 'MLF_CIV4ModularLoadingControls.xml')
        if not os.path.isfile(mlf):
            out.append(d)
            return
        root = parse(mlf)
        for m in root.iter():
            if ln(m) == 'Module':
                name, load = val(m, 'Directory'), val(m, 'bLoad')
                if name and load == '1':
                    walk(os.path.join(d, name))
    walk(os.path.join(ASSETS, 'Modules'))
    return out


MODULE_DIRS = mlf_enabled_dirs()


def live_types(kind_suffix, element):
    res = {}
    for root_dir in [os.path.join(ASSETS, 'XML')] + MODULE_DIRS:
        for base, dirs, fs in os.walk(root_dir):
            for f in fs:
                if f.lower().endswith(kind_suffix.lower()):
                    try:
                        root = parse(os.path.join(base, f))
                    except Exception as e:
                        bad('cannot parse %s: %s' % (f, e))
                        continue
                    for el in root.iter():
                        if ln(el) == element:
                            t = val(el, 'Type')
                            if t:
                                res.setdefault(t, []).append(el)
    return res


TECHS = live_types('CIV4TechInfos.xml', 'TechInfo')
SPECIALISTS = live_types('CIV4SpecialistInfos.xml', 'SpecialistInfo')
BUILDINGS = live_types('CIV4BuildingInfos.xml', 'BuildingInfo')
LIVE_TRIGGERS = live_types('CIV4EventTriggerInfos.xml', 'EventTriggerInfo')
print('live reference: %d techs, %d specialists, %d buildings, %d event triggers' % (
    len(TECHS), len(SPECIALISTS), len(BUILDINGS), len(LIVE_TRIGGERS)))

# the round-7 plan
PLAN = {}
with open(os.path.join(HZ, 'content', 'r7', 'TECH_PLAN_R7.tsv'), encoding='utf-8') as f:
    head = f.readline().rstrip('\n').split('\t')
    for line in f:
        r = dict(zip(head, line.rstrip('\n').split('\t')))
        if r.get('type', '').startswith('TECH_HZ_'):
            PLAN[r['type']] = r

# Types of the round-7 batches (staged), which a story must not name
R7_TYPES = set()
for d in R7_BATCH_DIRS:
    for f in glob.glob(os.path.join(STAGING, d, 'Modules', '**', '*.xml'), recursive=True):
        try:
            for el in parse(f).iter():
                if ln(el) == 'Type' and el.text:
                    R7_TYPES.add(el.text.strip())
        except Exception:
            pass

TRIG_PATH = os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_%s_CIV4EventTriggerInfos.xml' % B)
EVTS_PATH = os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_%s_CIV4EventInfos.xml' % B)
TEXT_PATH = os.path.join(OUT, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_%s_CIV4GameText.xml' % B)
ART_PATH = os.path.join(OUT, 'art_%s.tsv' % B)
TRIG, EVTS, TEXT = parse(TRIG_PATH), parse(EVTS_PATH), parse(TEXT_PATH)
for p in (TRIG_PATH, EVTS_PATH, TEXT_PATH, ART_PATH):
    raw = open(p, 'rb').read()
    try:
        raw.decode('ascii')
    except UnicodeDecodeError:
        bad('%s is not pure ASCII (no long dashes, no curly quotes)' % os.path.basename(p))
    if b'\r' in raw:
        bad('%s has CR characters' % os.path.basename(p))

texts = collections.OrderedDict()
for t in TEXT.iter():
    if ln(t) == 'TEXT':
        if [ln(c) for c in kids(t)] != ['Tag', 'English']:
            bad('TEXT entry with children %s' % [ln(c) for c in kids(t)])
        k = val(t, 'Tag')
        if k in texts:
            bad('text key %s defined twice' % k)
        texts[k] = val(t, 'English')
used = collections.Counter()

other_keys, other_types = set(), set()
for f in glob.glob(os.path.join(STAGING, '*', 'XML', 'GameText', 'Modules', 'Horizons', '*.xml')):
    if os.path.abspath(f) == os.path.abspath(TEXT_PATH):
        continue
    for t in parse(f).iter():
        if ln(t) == 'TEXT':
            other_keys.add(val(t, 'Tag'))
for f in glob.glob(os.path.join(STAGING, '*', 'Modules', 'Horizons', '*_CIV4Event*.xml')):
    if os.path.abspath(f) in (os.path.abspath(TRIG_PATH), os.path.abspath(EVTS_PATH)):
        continue
    for el in parse(f).iter():
        if ln(el) in ('EventInfo', 'EventTriggerInfo'):
            other_types.add(val(el, 'Type'))
agt = os.path.join(HZ, 'survey', 'all_gametext_tags.txt')
if os.path.isfile(agt):
    for line in open(agt, encoding='utf-8', errors='replace'):
        other_keys.add(line.split('\t')[0].strip())
for k in texts:
    if k in other_keys:
        bad('text key %s already exists in the mod or another staged batch' % k)

ev_order = schema_order('EventInfo')
tr_order = schema_order('EventTriggerInfo')
PY = ('PythonCallback', 'PythonExpireCheck', 'PythonCanDo', 'PythonHelp', 'PythonCanDoCity', 'PythonCanDoUnit')
FORBIDDEN_EV = ('FeatureType', 'iFeatureChange', 'ImprovementType', 'iImprovementChange', 'BonusType', 'iBonusChange',
                'RouteType', 'iRouteChange', 'PlotExtraYields', 'iFood', 'iFoodPercent', 'BuildingExtraHappies',
                'BuildingExtraHealths', 'BuildingExtraYields', 'BuildingExtraCommerces', 'BuildingCommerceModifiers',
                'Tech', 'iTechPercent', 'PrereqTech', 'TechFlavors', 'iTechCostPercent', 'iTechMinTurnsLeft',
                'AdditionalEvents', 'ClearEvents', 'EventTimes', 'bQuest', 'bGlobal', 'bTeam', 'Building',
                'iBuildingChange', 'iPopulationChange', 'iHurryAnger', 'iRevoltTurns', 'bDeclareWar', 'Properties',
                'PropertiesAllCities', 'CommerceModifiers', 'YieldModifiers', 'FreeUnit', 'iNumFreeUnits',
                'bGoldenAge', 'iMinPillage', 'iMaxPillage', 'LocalInfoText', 'bPickOtherPlayerCity', 'BonusRevealed',
                'BonusGift', 'iInflationMod', 'iSpaceProductionMod', 'QuestFailText', 'OtherPlayerPopup',
                'WorldNewsTexts', 'bGoldToPlayer', 'iConvertOwnCities', 'iConvertOtherCities',
                'iAttitudeModifier', 'iOurAttitudeModifier', 'iTheirEnemyAttitudeModifier', 'bDisbandUnit',
                'UnitCombatPromotions', 'PromoteUnits', 'iEspionagePoints')
ALLOWED_TR = {'Type', 'WorldNewsTexts', 'TriggerTexts', 'EventArt', 'iPercentGamesActive', 'iWeight', 'iMinPopulation',
              'BuildingsRequired', 'iNumBuildings', 'Events', 'AndPreReqs', 'ObsoleteTechs', 'bPickCity',
              'bShowPlot', 'PythonCanDo'}
TRIG_RE = re.compile(r'^EVENTTRIGGER_HZ_%s_E([0-9][0-9])_([A-Z0-9]+(?:_[A-Z0-9]+)*)$' % B)


def check_order(el, order, name):
    tags = [ln(c) for c in kids(el)]
    idx = []
    for t in tags:
        if t not in order:
            bad('%s: tag <%s> is not in the schema' % (name, t))
            return
        idx.append(order.index(t))
    if idx != sorted(idx):
        bad('%s: child tags are not in schema order' % name)
    if len(set(tags)) != len(tags):
        bad('%s: duplicate child tag' % name)


def tech_disabled(t):
    return any(val(e, 'bDisable') == '1' for e in TECHS.get(t, []))


# ------------------------------------------------------------------------------------------------ events
events = collections.OrderedDict()
for e in EVTS.iter():
    if ln(e) != 'EventInfo':
        continue
    typ = val(e, 'Type')
    if typ in events:
        bad('event %s defined twice' % typ)
    if typ in other_types:
        bad('event %s collides with another staged batch' % typ)
    events[typ] = e
    if not re.match(r'^EVENT_HZ_%s_E[0-9][0-9]_[A-Z0-9_]+_[123]$' % B, typ):
        bad('event Type %s does not follow EVENT_HZ_%s_E<nn>_<NAME>_<1..3>' % (typ, B))
    check_order(e, ev_order, typ)
    for tag in PY + FORBIDDEN_EV:
        if has(e, tag):
            bad('%s: forbidden tag <%s>' % (typ, tag))
    if val(e, 'Description') != 'TXT_KEY_' + typ:
        bad('%s: Description key is %s' % (typ, val(e, 'Description')))
    if val(e, 'bPickCity') != '1':
        bad('%s: bPickCity is not 1 (effects must stay in the picked city)' % typ)
    if not val(e, 'iAIValue') or not val(e, 'Button'):
        bad('%s: Button / iAIValue' % typ)
    g, rg = ival(e, 'iGold'), ival(e, 'iRandomGold')
    if (g or rg) and val(e, 'bGameSpeedScale') != '1':
        bad('%s: gold without bGameSpeedScale' % typ)
    if rg and not g:
        bad('%s: iRandomGold without iGold has no effect in the DLL' % typ)
    if g and rg and (g > 0) != (rg > 0):
        bad('%s: iGold and iRandomGold differ in sign' % typ)
    if val(e, 'bGameSpeedScale') == '1' and not (g or rg):
        bad('%s: bGameSpeedScale without gold' % typ)
    v = val(e, 'Description')
    if v:
        used[v] += 1
        if v not in texts:
            bad('%s: text key %s is not defined' % (typ, v))
    for s in leaves(e, 'FreeSpecialistCounts', 'SpecialistType'):
        if s not in SPECIALISTS:
            bad('%s: specialist %s does not exist' % (typ, s))
    for n in leaves(e, 'FreeSpecialistCounts', 'iFreeSpecialistCount'):
        if n != '1':
            bad('%s: free specialist count %s (want 1)' % (typ, n))
    if ival(e, 'iCulture') < 0 or ival(e, 'iHappyTurns') < 0 or ival(e, 'iHappy') < 0 or ival(e, 'iHealth') < 0:
        bad('%s: negative culture / festival / happy / health' % typ)

# ------------------------------------------------------------------------------------------------ triggers
trig_types, offered = [], set()
per_thread = collections.defaultdict(list)
table = []
for t in TRIG.iter():
    if ln(t) != 'EventTriggerInfo':
        continue
    typ = val(t, 'Type')
    trig_types.append(typ)
    if typ in other_types:
        bad('trigger %s collides with another staged batch' % typ)
    check_order(t, tr_order, typ)
    m = TRIG_RE.match(typ)
    if not m:
        bad('%s: Type must be EVENTTRIGGER_HZ_%s_E<nn>_<NAME>' % (typ, B))
        continue
    nn, name = int(m.group(1)), m.group(2)
    for lt in LIVE_TRIGGERS:
        if lt.endswith('_' + name):
            bad('%s: the NAME %s is already used by the live trigger %s' % (typ, name, lt))
    for ot in other_types:
        if ot.startswith('EVENTTRIGGER_') and ot.endswith('_' + name):
            bad('%s: the NAME %s is already used by the staged trigger %s' % (typ, name, ot))
    extra = [ln(c) for c in kids(t) if ln(c) not in ALLOWED_TR]
    if extra:
        bad('%s: unexpected tags %s' % (typ, extra))
    if val(t, 'iPercentGamesActive') != '100':
        bad('%s: iPercentGamesActive' % typ)
    if ival(t, 'iWeight') != -1:
        bad('%s: iWeight must be -1' % typ)
    if val(t, 'PythonCanDo') != HOOK:
        bad('%s: PythonCanDo is %r, want %s' % (typ, val(t, 'PythonCanDo'), HOOK))
    if val(t, 'bPickCity') != '1':
        bad('%s: bPickCity 1 missing' % typ)
    if val(t, 'bShowPlot') != '0':
        bad('%s: bShowPlot 0 missing (no plot requirement; the core sets it on such triggers)' % typ)
    if ival(t, 'iMinPopulation') < 1:
        bad('%s: no iMinPopulation (a story picks its city by population)' % typ)
    # technology and era
    pre = leaves(t, 'AndPreReqs', 'PrereqTech')
    if len(pre) != 1:
        bad('%s: %d technologies (want exactly one)' % (typ, len(pre)))
        continue
    tech = pre[0]
    p = PLAN.get(tech)
    if p is None:
        bad('%s: %s is not a TECH_HZ_* of TECH_PLAN_R7.tsv' % (typ, tech))
        continue
    if p['thread'] not in THREADS:
        bad('%s: %s belongs to thread %s, not one of %s' % (typ, tech, p['thread'], THREADS))
    era = ERAS.index(p['era'].upper()) if p['era'].upper() in ERAS else -1
    if era != nn:
        bad('%s: Type says E%02d, %s is era %d (%s)' % (typ, nn, tech, era, p['era']))
    per_thread[p['thread']].append((tech, nn))
    obs = leaves(t, 'ObsoleteTechs', 'ObsoleteTech')
    want = [GATEWAYS[nn + 2]] if nn + 2 < len(GATEWAYS) else []
    if obs != want:
        bad('%s: ObsoleteTechs %s, want %s' % (typ, obs, want))
    for o in obs:
        if o not in TECHS or tech_disabled(o):
            bad('%s: obsolete tech %s is not a live enabled tech' % (typ, o))
    # city buildings
    blds = leaves(t, 'BuildingsRequired', 'Building')
    if blds:
        if val(t, 'iNumBuildings') != '1':
            bad('%s: iNumBuildings must be 1' % typ)
        for b in blds:
            be = BUILDINGS.get(b)
            if not be:
                bad('%s: building %s is not live' % (typ, b))
                continue
            be = be[-1]
            if val(be, 'ObsoleteTech') or leaves(be, 'ReplacementBuildings', 'BuildingType'):
                bad('%s: %s can go obsolete or be replaced (the trigger needs it active)' % (typ, b))
            if not b.startswith('BUILDING_SPACE_COLONY_'):
                notes.append('%s: requires %s (not a colony core)' % (typ, b))
    elif has(t, 'iNumBuildings'):
        bad('%s: iNumBuildings without BuildingsRequired' % typ)
    if p['thread'] in ('TO', 'TD') and nn < 10 and not blds:
        bad('%s: a space story without a colony core' % typ)
    for el in t.iter():
        if ln(el) and el.text and el.text.strip() in R7_TYPES and el.text.strip() != tech:
            bad('%s: names %s of a round-7 batch' % (typ, el.text.strip()))
    # art, texts
    if val(t, 'EventArt') != 'Art/Event_Images/Horizons/hz_%s_%s.dds' % (B.lower(), name.lower()):
        bad('%s: EventArt is %s' % (typ, val(t, 'EventArt')))
    news = leaves(t, 'WorldNewsTexts', 'Text')
    body = leaves(t, 'TriggerTexts', 'Text')
    if news != ['TXT_KEY_' + typ] or body != ['TXT_KEY_EVENT_TRIGGER_HZ_%s_E%02d_%s_1' % (B, nn, name)] \
            or leaves(t, 'TriggerTexts', 'Era') != ['NONE']:
        bad('%s: text key naming' % typ)
    for k in news + body:
        used[k] += 1
        if k not in texts:
            bad('%s: text key %s is not defined' % (typ, k))
    # choices
    evs = leaves(t, 'Events', 'Event')
    if evs != ['EVENT_HZ_%s_E%02d_%s_%d' % (B, nn, name, i) for i in (1, 2, 3)]:
        bad('%s: choices %s (want _1.._3)' % (typ, evs))
    free = False
    summary = []
    for en in evs:
        e = events.get(en)
        if e is None:
            bad('%s: choice %s is not defined' % (typ, en))
            continue
        offered.add(en)
        g, rg, cu = ival(e, 'iGold'), ival(e, 'iRandomGold'), ival(e, 'iCulture')
        if g >= 0 and rg >= 0 and not cu and not has(e, 'PrereqTech') and not has(e, 'iTechPercent'):
            free = True
        if max(0, g) + max(0, rg) > GOLD_GAIN_MAX[nn]:
            bad('%s: gold gain %d above the era-%02d envelope %d' % (en, max(0, g) + max(0, rg), nn, GOLD_GAIN_MAX[nn]))
        if g < 0 and -g > GOLD_GAIN_MAX[nn] // 2:
            bad('%s: gold cost %d above half the era envelope' % (en, -g))
        if cu > CULTURE_MAX[nn]:
            bad('%s: culture %d above the era envelope %d' % (en, cu, CULTURE_MAX[nn]))
        for x in ('iHappy', 'iHealth'):
            if ival(e, x) > PERM_MAX[nn]:
                bad('%s: %s %d above %d' % (en, x, ival(e, x), PERM_MAX[nn]))
        if ival(e, 'iHappyTurns') > FESTIVAL_MAX[nn]:
            bad('%s: %d festival turns' % (en, ival(e, 'iHappyTurns')))
        for s in leaves(e, 'FreeSpecialistCounts', 'SpecialistType'):
            if 'GREAT' in s and nn < 8:
                bad('%s: free great specialist before Nanotech' % en)
        summary.append('%s%s' % ('*' if g >= 0 and rg >= 0 and not cu else '', en[-1]))
    if not free:
        bad('%s: no choice that costs nothing' % typ)
    table.append((typ, tech, nn, ival(t, 'iMinPopulation'), blds, ' '.join(summary)))

if len(trig_types) != 18 or len(set(trig_types)) != 18:
    bad('%d triggers (want 18 distinct)' % len(trig_types))
for th in THREADS:
    lst = per_thread[th]
    if len(lst) != 3 or len(set(x[0] for x in lst)) != 3:
        bad('thread %s: %d stories on %d technologies (want 3 on 3)' % (th, len(lst), len(set(x[0] for x in lst))))
    if len(set(x[1] for x in lst)) < 2:
        bad('thread %s: stories not spread over eras' % th)
for en in events:
    if en not in offered:
        bad('%s: event is not offered by any trigger' % en)
eras_in_file = [int(TRIG_RE.match(t).group(1)) for t in trig_types if TRIG_RE.match(t)]
if eras_in_file != sorted(eras_in_file):
    notes.append('triggers are not grouped by era in the file (harmless for the pacer, but untidy)')

PH = re.compile(r'%[sdD]\d+(?::\d+)?(?:_[a-z_]+)?')
for k, eng in texts.items():
    if used[k] == 0:
        bad('text key %s is never referenced' % k)
    if k.startswith('TXT_KEY_EVENTTRIGGER_HZ_%s_' % B):
        kind, allowed = 'news', {'%s1_civ_adjective', '%s2_city'}
    elif k.startswith('TXT_KEY_EVENT_TRIGGER_HZ_%s_' % B):
        kind, allowed = 'body', {'%s2_city'}
    elif k.startswith('TXT_KEY_EVENT_HZ_%s_' % B):
        kind, allowed = 'button', set()
    else:
        bad('text key %s does not follow the naming scheme' % k)
        continue
    ph = set(PH.findall(eng))
    if ph - allowed:
        bad('%s: placeholders %s not valid in %s text' % (k, sorted(ph - allowed), kind))
    if '%' in PH.sub('', eng):
        bad('%s: bare percent sign' % k)
    for ch in '<>&[]"':
        if ch in eng:
            bad('%s: character %r' % (k, ch))
    n = len(eng.split())
    if kind == 'body' and (not (50 <= n <= 105) or eng.count('%s2_city') != 1):
        bad('%s: %d words / city named %d times' % (k, n, eng.count('%s2_city')))
    if kind == 'news' and not (8 <= n <= 30):
        bad('%s: news has %d words' % (k, n))
    if kind == 'button' and (n > 14 or not eng.endswith('.')):
        bad('%s: button text length/punctuation' % k)

lines = open(ART_PATH, encoding='ascii').read().rstrip('\n').split('\n')
if lines[0] != 'id\tkind\tsubject\tbrief':
    bad('art_%s.tsv header is %r' % (B, lines[0]))
rows = [l.split('\t') for l in lines[1:]]
want_ids = []
for t in trig_types:
    m = TRIG_RE.match(t)
    if m:
        want_ids.append('hz_%s_%s' % (B.lower(), m.group(2).lower()))
if [r[0] for r in rows] != want_ids:
    bad('art_%s.tsv does not list the triggers one per row in file order' % B)
for r in rows:
    if len(r) != 4 or r[1] != 'event' or len(r[3].split()) < 25:
        bad('art row %s: want 4 fields, kind event and a brief of at least 25 words' % r[:2])

# the pacer hook (batch TX)
patch = os.path.join(STAGING, 'TX', '_work', 'apply_core_patch_tx.py')
if os.path.isfile(patch) and ('def %s(' % HOOK) in open(patch, encoding='utf-8', errors='replace').read():
    print('hook %s: provided by staging/TX/_work/apply_core_patch_tx.py' % HOOK)
else:
    notes.append('hook %s not found in staging/TX/_work/apply_core_patch_tx.py' % HOOK)

print('triggers %d, events %d, text keys %d, art rows %d' % (len(trig_types), len(events), len(texts), len(rows)))
print('stories (file order): trigger / tech / era / min pop / colony cores / choices (* = free)')
for typ, tech, nn, pop, blds, summ in table:
    print('  %-46s %-34s E%02d pop %2d %s  [%s]' % (typ, tech, nn, pop,
                                                    ','.join(b.replace('BUILDING_SPACE_COLONY_', '') for b in blds) or '-', summ))
for n_ in notes:
    print('NOTE ' + n_)
if problems:
    print('PROBLEMS: %d' % len(problems))
    for p in problems:
        print('  - ' + p)
    sys.exit(1)
print('verify_zc: all checks passed')
