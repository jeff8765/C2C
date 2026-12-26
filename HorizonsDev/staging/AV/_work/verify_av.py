# -*- coding: utf-8 -*-
"""verify_av.py - independent post-emit check of the generated AV files (does not import gen_av).
Adapted from staging/QA/_work/verify_qa.py (round 4).

Re-derives the batch rules from the XML on disk and from the live mod files (core XML + enabled modules):
  * schema order of child tags (read from C2C_CIV4EventSchema.xml), no duplicate child tags
  * 28 triggers EVENTTRIGGER_HZ_AV_<NAME>, one per AN wonder; each bound to exactly its own feature
    FEATURE_PLATY_HZ_NW_<NAME> (FeaturesRequired with that one entry) and to exactly its own Wonder of Nature
    building BUILDING_HZ_WONDER_OF_NATURE_<NAME> of batch AB (BuildingsRequired with that one entry, iNumBuildings 1,
    bPickCity 1 - the team-lead decision that replaced the whole-map plot scan), iNumPlotsRequired 1, NO bOwnPlot;
    the building must exist (live or staged in AB) and name the same feature in its PrereqOrFeature, have no
    ObsoleteTech and no replacement (the trigger needs it ACTIVE); no other condition, not recurring, not global,
    iPercentGamesActive 100,
    iWeight -1 with <PythonCanDo>hzAtlasStoryTurn</PythonCanDo> (review A, AV-1: batch AY's turn-slot pacer; rank =
    position in file order, so the file order is reported), and the -1 leak rule: every trigger keeps a choice that
    is always applicable
  * the features are reported as pending while batch AN is not installed (looked up live and in staging\AN)
  * every tech exists and is enabled; every obsolete tech lies after the prerequisites (non-empty window)
  * three events per trigger, numbered after it; every event is a city event (bPickCity 1: the keeper city)
  * one choice per trigger that costs nothing (no gold cost, culture, tech, tech percent, population, building)
  * no forbidden effect: nothing that can touch the wonder (iFeatureChange, FeatureType, ImprovementType, BonusType,
    RouteType), no iFood / iFoodPercent / BuildingExtra*, no iTechPercent (int32 guard not needed then), no Python,
    no follow-ups, no quests; PlotExtraYields only +1 of food / production / commerce
  * text: every key defined once and referenced, ASCII, placeholders per kind, popup bodies 50-105 words that name
    the city once, buttons <= 14 words, no collisions with other staged batches or with the mod's GameText
  * art_AV.tsv: header + one alias row per trigger: hz_av_<name> event = hz_nw_<name>, id = EventArt file name
"""
import os, re, sys, glob, collections
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
STAGING = os.path.dirname(OUT)
HZ = os.path.dirname(STAGING)
MOD = os.path.dirname(HZ)
ASSETS = os.path.join(MOD, 'Assets')
problems, notes = [], []
AN_NAMES = ['GRAND_CANYON', 'MONUMENT_VALLEY', 'BEAR_LODGE', 'GIANT_SEQUOIAS', 'GREAT_GEYSIR', 'TORRES_DEL_PAINE',
            'SALAR_DE_UYUNI', 'IGUAZU_FALLS', 'PERITO_MORENO', 'GALAPAGOS', 'MATTERHORN', 'MAELSTROM', 'CAPPADOCIA',
            'TSINGY', 'RICHAT', 'DALLOL', 'SOSSUSVLEI', 'BAOBABS', 'ZHANGJIAJIE', 'ZHANGYE_DANXIA', 'KAILASH',
            'HA_LONG_BAY', 'CHOCOLATE_HILLS', 'HEAVEN_LAKE', 'BUNGLE_BUNGLE', 'TWELVE_APOSTLES', 'EREBUS',
            'GREAT_BLUE_HOLE']          # ROUND6_GUIDE.md, AN table (fixed)


def bad(msg):
    problems.append(msg)


def note(msg):
    notes.append(msg)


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


def live_types(kind_suffix, element, extra_dirs=()):
    res = {}
    files = []
    for root_dir in [os.path.join(ASSETS, 'XML')] + MODULE_DIRS + list(extra_dirs):
        for base, dirs, fs in os.walk(root_dir):
            for f in fs:
                if f.lower().endswith(kind_suffix.lower()):
                    files.append(os.path.join(base, f))
    for f in files:
        try:
            root = parse(f)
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
FEATURES = live_types('CIV4FeatureInfos.xml', 'FeatureInfo')
AN_DIR = os.path.join(STAGING, 'AN')
STAGED_FEATURES = live_types('CIV4FeatureInfos.xml', 'FeatureInfo', [AN_DIR]) if os.path.isdir(AN_DIR) else {}
AB_DIR = os.path.join(STAGING, 'AB')
BUILDINGS = live_types('CIV4BuildingInfos.xml', 'BuildingInfo', [AB_DIR] if os.path.isdir(AB_DIR) else [])
print('live reference: %d techs, %d specialists, %d features; staged AN features: %d' % (
    len(TECHS), len(SPECIALISTS), len(FEATURES), sum(1 for t in STAGED_FEATURES if t not in FEATURES)))


def tech_x(t):
    e = TECHS[t][0] if t in TECHS else None
    return int(val(e, 'iGridX') or 0) if e is not None else -1


def pre_x(trig):
    return max([tech_x(x) for x in leaves(trig, 'AndPreReqs', 'PrereqTech')] or [0])


def tech_disabled(t):
    return any(val(e, 'bDisable') == '1' for e in TECHS.get(t, []))


TRIG_PATH = os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_AV_CIV4EventTriggerInfos.xml')
EVTS_PATH = os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_AV_CIV4EventInfos.xml')
TEXT_PATH = os.path.join(OUT, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_AV_CIV4GameText.xml')
ART_PATH = os.path.join(OUT, 'art_AV.tsv')
TRIG, EVTS, TEXT = parse(TRIG_PATH), parse(EVTS_PATH), parse(TEXT_PATH)
for p in (TRIG_PATH, EVTS_PATH, TEXT_PATH, ART_PATH):
    raw = open(p, 'rb').read()
    try:
        raw.decode('ascii')
    except UnicodeDecodeError:
        bad('%s is not pure ASCII' % os.path.basename(p))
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
# anything that could touch the wonder's plot other than an added yield, the round-4 hazards, chains and quests
FORBIDDEN_EV = ('FeatureType', 'iFeatureChange', 'ImprovementType', 'iImprovementChange', 'BonusType', 'iBonusChange',
                'RouteType', 'iRouteChange', 'iFood', 'iFoodPercent', 'BuildingExtraHappies', 'BuildingExtraHealths',
                'BuildingExtraYields', 'BuildingExtraCommerces', 'BuildingCommerceModifiers', 'Tech', 'iTechPercent',
                'PrereqTech', 'TechFlavors', 'iTechCostPercent', 'AdditionalEvents', 'ClearEvents', 'EventTimes',
                'bQuest', 'bGlobal', 'bTeam', 'Building', 'iBuildingChange', 'iPopulationChange', 'iHurryAnger',
                'iRevoltTurns', 'bDeclareWar', 'Properties', 'PropertiesAllCities', 'CommerceModifiers',
                'YieldModifiers', 'FreeUnit', 'bGoldenAge', 'iMinPillage', 'iMaxPillage', 'LocalInfoText',
                'bPickOtherPlayerCity', 'BonusRevealed', 'BonusGift', 'iInflationMod', 'iSpaceProductionMod')
ALLOWED_TR = {'Type', 'WorldNewsTexts', 'TriggerTexts', 'EventArt', 'iPercentGamesActive', 'iWeight',
              'BuildingsRequired', 'iNumBuildings', 'iNumPlotsRequired', 'FeaturesRequired', 'Events', 'AndPreReqs',
              'ObsoleteTechs', 'bPickCity', 'PythonCanDo'}
HOOK = 'hzAtlasStoryTurn'            # batch AY (HzAtlas), wrapper in CvRandomEventInterface.py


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
    if not re.match(r'^EVENT_HZ_AV_[A-Z0-9_]+_[123]$', typ):
        bad('event Type %s does not follow EVENT_HZ_AV_<NAME>_<1..3>' % typ)
    check_order(e, ev_order, typ)
    for tag in PY + FORBIDDEN_EV:
        if has(e, tag):
            bad('%s: forbidden tag <%s>' % (typ, tag))
    if val(e, 'Description') != 'TXT_KEY_' + typ:
        bad('%s: Description key is %s' % (typ, val(e, 'Description')))
    if val(e, 'bPickCity') != '1':
        bad('%s: bPickCity is not 1 (effects must go to the nearest city)' % typ)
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
    for y in leaves(e, 'PlotExtraYields', 'YieldType'):
        if y not in ('YIELD_FOOD', 'YIELD_PRODUCTION', 'YIELD_COMMERCE'):
            bad('%s: yield type %s' % (typ, y))
    for n in leaves(e, 'PlotExtraYields', 'iExtraYield'):
        if n != '1':
            bad('%s: plot yield %s (want +1)' % (typ, n))
    if ival(e, 'iCulture') < 0 or ival(e, 'iHappyTurns') < 0:
        bad('%s: negative culture / festival' % typ)
    for x in ('iHappy', 'iHealth'):
        if not (0 <= ival(e, x) <= 1):
            bad('%s: %s %d outside 0..1' % (typ, x, ival(e, x)))

trig_types, offered, windows = [], set(), []
feature_pending = []
for t in TRIG.iter():
    if ln(t) != 'EventTriggerInfo':
        continue
    typ = val(t, 'Type')
    trig_types.append(typ)
    if typ in other_types:
        bad('trigger %s collides with another staged batch' % typ)
    check_order(t, tr_order, typ)
    if not typ.startswith('EVENTTRIGGER_HZ_AV_'):
        bad('%s: prefix' % typ)
        continue
    name = typ[len('EVENTTRIGGER_HZ_AV_'):]
    if name not in AN_NAMES:
        bad('%s: %s is not an AN wonder' % (typ, name))
    extra = [ln(c) for c in kids(t) if ln(c) not in ALLOWED_TR]
    if extra:
        bad('%s: unexpected tags %s (no bOwnPlot, no other city / unit conditions, not recurring)' % (typ, extra))
    if val(t, 'iPercentGamesActive') != '100':
        bad('%s: iPercentGamesActive' % typ)
    w = ival(t, 'iWeight')
    if w != -1:
        bad('%s: iWeight %d (review A AV-1: must be -1, paced by %s)' % (typ, w, HOOK))
    if val(t, 'PythonCanDo') != HOOK:
        bad('%s: PythonCanDo is %r, want %s' % (typ, val(t, 'PythonCanDo'), HOOK))
    for tag in PY:
        if tag != 'PythonCanDo' and has(t, tag):
            bad('%s: unexpected Python hook <%s>' % (typ, tag))
    if val(t, 'bRecurring') not in (None, '0'):
        bad('%s: a -1 trigger must not recur' % typ)
    if val(t, 'iNumPlotsRequired') != '1' or has(t, 'bOwnPlot') or val(t, 'bPickCity') != '1':
        bad('%s: needs iNumPlotsRequired 1, bPickCity 1 and no bOwnPlot' % typ)
    keep = 'BUILDING_HZ_WONDER_OF_NATURE_' + name
    if leaves(t, 'BuildingsRequired', 'Building') != [keep] or val(t, 'iNumBuildings') != '1':
        bad('%s: BuildingsRequired %s / iNumBuildings %s, want exactly [%s] / 1' % (
            typ, leaves(t, 'BuildingsRequired', 'Building'), val(t, 'iNumBuildings'), keep))
    be = BUILDINGS.get(keep)
    if not be:
        bad('%s: building %s is neither live nor staged in AB' % (typ, keep))
    else:
        be = be[-1]
        if leaves(be, 'PrereqOrFeature', 'FeatureType') != ['FEATURE_PLATY_HZ_NW_' + name]:
            bad('%s: %s PrereqOrFeature is %s (must be exactly this wonder, so the feature lies in the city' % (
                typ, keep, leaves(be, 'PrereqOrFeature', 'FeatureType')) + chr(39) + 's 37 plots)')
        if val(be, 'ObsoleteTech') or leaves(be, 'ReplacementBuildings', 'BuildingType'):
            bad('%s: %s can go obsolete or be replaced (the trigger needs it active)' % (typ, keep))
        bt = val(be, 'PrereqTech')
        if bt and bt in TECHS and pre_x(t) < tech_x(bt):
            note('%s: building tech %s comes after the story tech' % (typ, bt))
    feats = leaves(t, 'FeaturesRequired', 'FeatureType')
    want = 'FEATURE_PLATY_HZ_NW_' + name
    if feats != [want]:
        bad('%s: FeaturesRequired is %s, want exactly [%s]' % (typ, feats, want))
    elif want in FEATURES:
        pass
    elif want in STAGED_FEATURES:
        feature_pending.append(want + ' (staged in AN, not installed)')
    else:
        feature_pending.append(want + ' (not yet written by AN)')
    art = val(t, 'EventArt')
    if art != 'Art/Event_Images/Horizons/hz_av_%s.dds' % name.lower():
        bad('%s: EventArt is %s' % (typ, art))
    news = leaves(t, 'WorldNewsTexts', 'Text')
    body = leaves(t, 'TriggerTexts', 'Text')
    if news != ['TXT_KEY_EVENTTRIGGER_HZ_AV_' + name] or body != ['TXT_KEY_EVENT_TRIGGER_HZ_AV_%s_1' % name] \
            or leaves(t, 'TriggerTexts', 'Era') != ['NONE']:
        bad('%s: text key naming' % typ)
    for k in news + body:
        used[k] += 1
        if k not in texts:
            bad('%s: text key %s is not defined' % (typ, k))
    pre = leaves(t, 'AndPreReqs', 'PrereqTech')
    obs = leaves(t, 'ObsoleteTechs', 'ObsoleteTech')
    if not pre:
        bad('%s: no technology prerequisite (the story has no age)' % typ)
    for x in pre + obs:
        if x not in TECHS:
            bad('%s: tech %s does not exist' % (typ, x))
        elif tech_disabled(x):
            bad('%s: tech %s is disabled' % (typ, x))
    start = max([tech_x(x) for x in pre] or [0])
    end = min([tech_x(o) for o in obs] or [999])
    if end <= start:
        bad('%s: window x%d..x%d is empty' % (typ, start, end))
    windows.append((typ, start, end, w, pre, obs))
    evs = leaves(t, 'Events', 'Event')
    if evs != ['EVENT_HZ_AV_%s_%d' % (name, i) for i in (1, 2, 3)]:
        bad('%s: choices %s (want _1.._3)' % (typ, evs))
    free = False
    for en in evs:
        e = events.get(en)
        if e is None:
            bad('%s: choice %s is not defined' % (typ, en))
            continue
        offered.add(en)
        if ival(e, 'iGold') >= 0 and ival(e, 'iRandomGold') >= 0 and not ival(e, 'iCulture') \
                and not has(e, 'iTechPercent') and not has(e, 'PrereqTech') and not has(e, 'Building'):
            free = True
    if not free:
        bad('%s: no choice that costs nothing' % typ)

missing = sorted(set(AN_NAMES) - set(t[len('EVENTTRIGGER_HZ_AV_'):] for t in trig_types))
if missing or len(trig_types) != 28:
    bad('%d triggers; AN wonders without a story: %s' % (len(trig_types), missing))
if len(set(trig_types)) != len(trig_types):
    bad('duplicate trigger Types')
for en in events:
    if en not in offered:
        bad('%s: event is not offered by any trigger' % en)

PH = re.compile(r'%[sdD]\d+(?::\d+)?(?:_[a-z_]+)?')
for k, eng in texts.items():
    if used[k] == 0:
        bad('text key %s is never referenced' % k)
    if k.startswith('TXT_KEY_EVENTTRIGGER_HZ_AV_'):
        kind, allowed = 'news', {'%s1_civ_adjective', '%s2_city'}
    elif k.startswith('TXT_KEY_EVENT_TRIGGER_HZ_AV_'):
        kind, allowed = 'body', {'%s2_city'}
    elif k.startswith('TXT_KEY_EVENT_HZ_AV_'):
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
    bad('art_AV.tsv header is %r' % lines[0])
rows = [l.split('\t') for l in lines[1:]]
want_ids = ['hz_av_' + t[len('EVENTTRIGGER_HZ_AV_'):].lower() for t in trig_types]
if [r[0] for r in rows] != want_ids:
    bad('art_AV.tsv does not list the triggers one per row in file order')
for r in rows:
    if len(r) != 4 or r[1] != 'event' or r[2] != '= hz_nw_' + r[0][len('hz_av_'):]:
        bad('art_AV.tsv row %s is not an alias row "hz_av_<name> event = hz_nw_<name>"' % r[:3])

print('triggers %d, events %d, text keys %d, art rows %d' % (len(trig_types), len(events), len(texts), len(rows)))
print('pacing (rank in file order -> turn slot = rank mod 12):')
for r, typ in enumerate(trig_types):
    print('  rank %2d slot %2d  %s' % (r, r % 12, typ))
print('tech windows (grid column of the latest prerequisite .. first obsolete tech):')
for typ, s, e, w, pre, obs in windows:
    print('  %-40s x%3d..%s  %s%s' % (typ, s, ('x%3d' % e) if e < 999 else 'open', ', '.join(x[5:] for x in pre),
                                     (' / until ' + ', '.join(x[5:] for x in obs)) if obs else ''))
if feature_pending:
    print('PENDING (expected until batch AN is installed): %d features not in the live mod:' % len(feature_pending))
    for f in feature_pending:
        print('  ' + f)
for n_ in notes:
    print('NOTE ' + n_)
if problems:
    print('PROBLEMS: %d' % len(problems))
    for p in problems:
        print('  - ' + p)
    sys.exit(1)
print('verify_av: all checks passed')
