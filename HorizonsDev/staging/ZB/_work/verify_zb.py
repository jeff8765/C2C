# -*- coding: utf-8 -*-
"""verify_zb.py - independent post-emit check of the generated ZB files (does not import gen_zb).
Adapted from staging/AV/_work/verify_av.py (round 6).

Re-derives the rules of ROUND7_GUIDE "Stories" and of rounds 4-5 from the XML on disk, the round-7 plan
(content/r7/TECH_PLAN_R7.tsv) and the live mod files (core XML + enabled modules):
  * schema order of child tags (read from C2C_CIV4EventSchema.xml), no duplicate child tags
  * 18 triggers EVENTTRIGGER_HZ_ZB_E<nn>_<NAME>: three per thread TS TJ TP TA TF TG, spread over three eras of the
    thread; exactly ONE technology (AndPreReqs, no OrPreReqs), a TECH_HZ_* of the plan, of the thread, of era nn;
    ObsoleteTechs = exactly the gateway of era nn+2 (none for eras 9-10) and that gateway lies after the technology;
    iWeight -1 + PythonCanDo hzTapestryStoryTurn, not recurring, not global, iPercentGamesActive 100; bPickCity 1 with
    iMinPopulation > 0 and NO building, unit, plot, religion or other condition (no building of any round-7 batch);
    EventArt = Art/Event_Images/Horizons/hz_zb_<name>.dds
  * the -1 leak rule: every trigger has a choice that is always applicable (no gold cost, culture, tech, tech percent,
    population, building)
  * three events per trigger, numbered after it; every event is a city event (bPickCity 1); forbidden: iTechPercent
    (round 7: no share of research), Tech, iFood, iFoodPercent, BuildingExtra*, Building, iPopulationChange, plot
    changes (feature / improvement / bonus / route), follow-ups, quests, Python; gold with bGameSpeedScale;
    permanent happy / health 0..1; one free ordinary specialist; PlotExtraYields only +1 food / production / commerce
  * envelope per era (rounds 4-6): gold gain, gold cost at most half of it, culture
  * text: every key defined once and referenced, ASCII, placeholders per kind, popup bodies 50-105 words that name
    the city once, world news 8-30 words with the civilization and the city, buttons <= 14 words; no collision with
    other staged batches or the mod's GameText; no em-dash / curly quotes / percent
  * art_ZB.tsv: header + one event row per trigger, in file order, id = the EventArt file name, a brief of 25+ words
"""
import os, re, sys, glob, collections
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
STAGING = os.path.dirname(OUT)
HZ = os.path.dirname(STAGING)
MOD = os.path.dirname(HZ)
ASSETS = os.path.join(MOD, 'Assets')
B = 'ZB'
THREADS = ('TS', 'TJ', 'TP', 'TA', 'TF', 'TG')
HOOK = 'hzTapestryStoryTurn'
ERAS = ['C2C_ERA_PREHISTORIC', 'C2C_ERA_ANCIENT', 'C2C_ERA_CLASSICAL', 'C2C_ERA_MEDIEVAL', 'C2C_ERA_RENAISSANCE',
        'C2C_ERA_INDUSTRIAL', 'C2C_ERA_ATOMIC', 'C2C_ERA_INFORMATION', 'C2C_ERA_NANOTECH', 'C2C_ERA_TRANSHUMAN',
        'C2C_ERA_GALACTIC']
GATEWAYS = [None, 'TECH_SEDENTARY_LIFESTYLE', 'TECH_CLASSICAL_LIFESTYLE', 'TECH_MEDIEVAL_LIFESTYLE',
            'TECH_RENAISSANCE_LIFESTYLE', 'TECH_INDUSTRIAL_LIFESTYLE', 'TECH_ATOMIC_LIFESTYLE',
            'TECH_INFORMATION_LIFESTYLE', 'TECH_NANOTECH_LIFESTYLE', 'TECH_TRANSHUMAN_LIFESTYLE',
            'TECH_GALACTIC_LIFESTYLE']
GOLD_GAIN_MAX = {1: 120, 2: 250, 3: 350, 4: 1000, 5: 1800, 6: 2500, 7: 5000, 8: 5000, 9: 5000, 10: 5000}
CULTURE_MAX = {1: 200, 2: 300, 3: 300, 4: 800, 5: 1000, 6: 1500, 7: 3000, 8: 3000, 9: 3000, 10: 3000}
ORDINARY_SPEC = {'SPECIALIST_PRIEST', 'SPECIALIST_ARTIST', 'SPECIALIST_SCIENTIST', 'SPECIALIST_MERCHANT',
                 'SPECIALIST_ENGINEER', 'SPECIALIST_NOBLE', 'SPECIALIST_DOCTOR', 'SPECIALIST_LAWYER',
                 'SPECIALIST_CELEBRITY'}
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
        for m in parse(mlf).iter():
            if ln(m) == 'Module':
                name, load = val(m, 'Directory'), val(m, 'bLoad')
                if name and load == '1':
                    walk(os.path.join(d, name))
    walk(os.path.join(ASSETS, 'Modules'))
    return out


def live_types(kind_suffix, element):
    res = {}
    for root_dir in [os.path.join(ASSETS, 'XML')] + mlf_enabled_dirs():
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

# the round-7 plan (authoritative for every TECH_HZ_*)
PLAN = {}
with open(os.path.join(HZ, 'content', 'r7', 'TECH_PLAN_R7.tsv'), encoding='utf-8') as f:
    head = f.readline().rstrip('\n').split('\t')
    for line in f:
        r = dict(zip(head, line.rstrip('\n').split('\t')))
        if r.get('type', '').startswith('TECH_HZ_'):
            PLAN[r['type']] = r
print('live reference: %d techs, %d specialists; plan: %d TECH_HZ_* technologies' % (len(TECHS), len(SPECIALISTS), len(PLAN)))


def tech_x(t):
    if t in PLAN:
        return int(PLAN[t]['x_new'])
    e = TECHS[t][0] if t in TECHS else None
    return int(val(e, 'iGridX') or 0) if e is not None else -1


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

other_keys, other_types = set(), {}
for f in glob.glob(os.path.join(STAGING, '*', 'XML', 'GameText', 'Modules', 'Horizons', '*.xml')):
    if os.path.abspath(f) == os.path.abspath(TEXT_PATH):
        continue
    try:
        for t in parse(f).iter():
            if ln(t) == 'TEXT':
                other_keys.add(val(t, 'Tag'))
    except Exception:
        notes.append('could not parse %s' % f)
# Types defined by other staged batches (any kind): a story may name none of a round-7 batch
for f in glob.glob(os.path.join(STAGING, '*', 'Modules', 'Horizons', '*.xml')):
    if os.path.abspath(f) in (os.path.abspath(TRIG_PATH), os.path.abspath(EVTS_PATH)):
        continue
    bn = os.path.basename(os.path.dirname(os.path.dirname(os.path.dirname(f))))
    try:
        for el in parse(f).iter():
            t = val(el, 'Type') if len(el) else None
            if t:
                other_types.setdefault(t, bn)
    except Exception:
        notes.append('could not parse %s' % f)
for d in (os.path.join(ASSETS, 'XML', 'GameText'), os.path.join(ASSETS, 'Modules')):
    for base, dirs, fs in os.walk(d):
        for fn in fs:
            if fn.lower().endswith('.xml') and 'gametext' in fn.lower():
                try:
                    for t in parse(os.path.join(base, fn)).iter():
                        if ln(t) == 'TEXT':
                            other_keys.add(val(t, 'Tag'))
                except Exception:
                    pass
for k in texts:
    if k in other_keys:
        bad('text key %s already exists in the mod or another staged batch' % k)

ev_order = schema_order('EventInfo')
tr_order = schema_order('EventTriggerInfo')
PY = ('PythonCallback', 'PythonExpireCheck', 'PythonCanDo', 'PythonHelp', 'PythonCanDoCity', 'PythonCanDoUnit')
FORBIDDEN_EV = ('FeatureType', 'iFeatureChange', 'ImprovementType', 'iImprovementChange', 'BonusType', 'iBonusChange',
                'RouteType', 'iRouteChange', 'iFood', 'iFoodPercent', 'BuildingExtraHappies', 'BuildingExtraHealths',
                'BuildingExtraYields', 'BuildingExtraCommerces', 'BuildingCommerceModifiers', 'Tech', 'iTechPercent',
                'PrereqTech', 'TechFlavors', 'iTechCostPercent', 'AdditionalEvents', 'ClearEvents', 'EventTimes',
                'bQuest', 'bGlobal', 'bTeam', 'Building', 'iBuildingChange', 'iPopulationChange', 'iHurryAnger',
                'iRevoltTurns', 'bDeclareWar', 'Properties', 'PropertiesAllCities', 'CommerceModifiers',
                'YieldModifiers', 'FreeUnit', 'bGoldenAge', 'iMinPillage', 'iMaxPillage', 'LocalInfoText',
                'bPickOtherPlayerCity', 'BonusRevealed', 'BonusGift', 'iInflationMod', 'iSpaceProductionMod')
ALLOWED_TR = {'Type', 'WorldNewsTexts', 'TriggerTexts', 'EventArt', 'iPercentGamesActive', 'iWeight', 'iMinPopulation',
              'Events', 'AndPreReqs', 'ObsoleteTechs', 'bPickCity', 'bShowPlot', 'PythonCanDo'}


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


TRIG_RE = re.compile(r'^EVENTTRIGGER_HZ_%s_E(\d\d)_([A-Z0-9]+(?:_[A-Z0-9]+)*)$' % B)
events = collections.OrderedDict()
for e in EVTS.iter():
    if ln(e) != 'EventInfo':
        continue
    typ = val(e, 'Type')
    if typ in events:
        bad('event %s defined twice' % typ)
    if typ in other_types:
        bad('event %s collides with batch %s' % (typ, other_types[typ]))
    events[typ] = e
    if not re.match(r'^EVENT_HZ_%s_E\d\d_[A-Z0-9_]+_[123]$' % B, typ):
        bad('event Type %s does not follow EVENT_HZ_%s_E<nn>_<NAME>_<1..3>' % (typ, B))
    check_order(e, ev_order, typ)
    for tag in PY + FORBIDDEN_EV:
        if has(e, tag):
            bad('%s: forbidden tag <%s>' % (typ, tag))
    if val(e, 'Description') != 'TXT_KEY_' + typ:
        bad('%s: Description key is %s' % (typ, val(e, 'Description')))
    if val(e, 'bPickCity') != '1':
        bad('%s: bPickCity is not 1 (effects must go to the picked city)' % typ)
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
        elif s not in ORDINARY_SPEC:
            bad('%s: specialist %s is not an ordinary specialist' % (typ, s))
    for n in leaves(e, 'FreeSpecialistCounts', 'iFreeSpecialistCount'):
        if n != '1':
            bad('%s: free specialist count %s (want 1)' % (typ, n))
    for y in leaves(e, 'PlotExtraYields', 'YieldType'):
        if y not in ('YIELD_FOOD', 'YIELD_PRODUCTION', 'YIELD_COMMERCE'):
            bad('%s: yield type %s' % (typ, y))
    for n in leaves(e, 'PlotExtraYields', 'iExtraYield'):
        if n != '1':
            bad('%s: plot yield %s (want +1)' % (typ, n))
    if ival(e, 'iCulture') < 0 or ival(e, 'iHappyTurns') < 0 or ival(e, 'iHappyTurns') > 8:
        bad('%s: culture / festival turns out of range' % typ)
    for x in ('iHappy', 'iHealth'):
        if not (0 <= ival(e, x) <= 1):
            bad('%s: %s %d outside 0..1' % (typ, x, ival(e, x)))
    if g < 0 and not (ival(e, 'iHappy') or ival(e, 'iHealth') or has(e, 'FreeSpecialistCounts') or has(e, 'PlotExtraYields')):
        bad('%s: a gold cost that buys nothing lasting' % typ)

trig_types, offered = [], set()
per_thread = collections.defaultdict(list)
for t in TRIG.iter():
    if ln(t) != 'EventTriggerInfo':
        continue
    typ = val(t, 'Type')
    trig_types.append(typ)
    if typ in other_types:
        bad('trigger %s collides with batch %s' % (typ, other_types[typ]))
    check_order(t, tr_order, typ)
    m = TRIG_RE.match(typ)
    if not m:
        bad('%s: Type must be EVENTTRIGGER_HZ_%s_E<nn>_<NAME>' % (typ, B))
        continue
    nn, name = int(m.group(1)), m.group(2)
    extra = [ln(c) for c in kids(t) if ln(c) not in ALLOWED_TR]
    if extra:
        bad('%s: unexpected tags %s (no building / unit / plot / religion conditions, not recurring, not global)' % (typ, extra))
    if val(t, 'iPercentGamesActive') != '100':
        bad('%s: iPercentGamesActive' % typ)
    if ival(t, 'iWeight') != -1:
        bad('%s: iWeight must be -1' % typ)
    if val(t, 'PythonCanDo') != HOOK:
        bad('%s: PythonCanDo is %r, want %s' % (typ, val(t, 'PythonCanDo'), HOOK))
    if val(t, 'bPickCity') != '1' or ival(t, 'iMinPopulation') <= 0 or val(t, 'bShowPlot') != '0':
        bad('%s: needs bPickCity 1, an iMinPopulation and bShowPlot 0' % typ)
    pre = leaves(t, 'AndPreReqs', 'PrereqTech')
    if len(pre) != 1:
        bad('%s: must require exactly one technology (found %s)' % (typ, pre))
        continue
    tech = pre[0]
    p = PLAN.get(tech)
    if not p:
        bad('%s: %s is not a TECH_HZ_* of the round-7 plan' % (typ, tech))
        continue
    if p['thread'] not in THREADS:
        bad('%s: %s belongs to thread %s, not to batch %s' % (typ, tech, p['thread'], B))
    if ERAS.index(p['era'] if p['era'].startswith('C2C_ERA_') else 'C2C_ERA_' + p['era']) != nn:
        bad('%s: Type says era %02d but %s is %s' % (typ, nn, tech, p['era']))
    per_thread[p['thread']].append(nn)
    obs = leaves(t, 'ObsoleteTechs', 'ObsoleteTech')
    want = [GATEWAYS[nn + 2]] if nn + 2 < len(GATEWAYS) else []
    if obs != want:
        bad('%s: ObsoleteTechs %s, want %s' % (typ, obs, want))
    for x in obs:
        if x not in TECHS:
            bad('%s: obsolete tech %s does not exist' % (typ, x))
        elif tech_x(x) <= tech_x(tech):
            bad('%s: obsolete tech %s (x%d) is not after %s (x%d): empty window' % (typ, x, tech_x(x), tech, tech_x(tech)))
    art = val(t, 'EventArt')
    if art != 'Art/Event_Images/Horizons/hz_%s_%s.dds' % (B.lower(), name.lower()):
        bad('%s: EventArt is %s' % (typ, art))
    news = leaves(t, 'WorldNewsTexts', 'Text')
    body = leaves(t, 'TriggerTexts', 'Text')
    if news != ['TXT_KEY_' + typ] or body != ['TXT_KEY_EVENT_TRIGGER_HZ_%s_E%02d_%s_1' % (B, nn, name)] \
            or leaves(t, 'TriggerTexts', 'Era') != ['NONE']:
        bad('%s: text key naming' % typ)
    for k in news + body:
        used[k] += 1
        if k not in texts:
            bad('%s: text key %s is not defined' % (typ, k))
    evs = leaves(t, 'Events', 'Event')
    if evs != ['EVENT_HZ_%s_E%02d_%s_%d' % (B, nn, name, i) for i in (1, 2, 3)]:
        bad('%s: choices %s (want _1.._3)' % (typ, evs))
    free = False
    for en in evs:
        e = events.get(en)
        if e is None:
            bad('%s: choice %s is not defined' % (typ, en))
            continue
        offered.add(en)
        g, rg, cu = ival(e, 'iGold'), ival(e, 'iRandomGold'), ival(e, 'iCulture')
        if g >= 0 and rg >= 0 and not cu:
            free = True
        if max(0, g) + max(0, rg) > GOLD_GAIN_MAX[nn]:
            bad('%s: gold gain above the era-%02d envelope' % (en, nn))
        if g < 0 and -g > GOLD_GAIN_MAX[nn] // 2:
            bad('%s: gold cost above half the era-%02d envelope' % (en, nn))
        if cu > CULTURE_MAX[nn]:
            bad('%s: culture above the era-%02d envelope' % (en, nn))
    if not free:
        bad('%s: no choice that costs nothing' % typ)

if len(trig_types) != 18 or len(set(trig_types)) != 18:
    bad('%d triggers (want 18 distinct)' % len(trig_types))
for th in THREADS:
    if len(per_thread[th]) != 3 or len(set(per_thread[th])) != 3:
        bad('thread %s: stories in eras %s (want three, in three different eras)' % (th, per_thread[th]))
for en in events:
    if en not in offered:
        bad('%s: event is not offered by any trigger' % en)
eras_in_file = [int(TRIG_RE.match(x).group(1)) for x in trig_types if TRIG_RE.match(x)]
if eras_in_file != sorted(eras_in_file):
    notes.append('triggers are not grouped by era in the file (allowed; the rank counts per era)')

PH = re.compile(r'%[sdD]\d+(?::\d+)?(?:_[a-z_]+)?')
for k, eng in texts.items():
    if used[k] == 0:
        bad('text key %s is never referenced' % k)
    if re.match(r'^TXT_KEY_EVENTTRIGGER_HZ_%s_' % B, k):
        kind, allowed = 'news', {'%s1_civ_adjective', '%s2_city'}
    elif re.match(r'^TXT_KEY_EVENT_TRIGGER_HZ_%s_' % B, k):
        kind, allowed = 'body', {'%s2_city'}
    elif re.match(r'^TXT_KEY_EVENT_HZ_%s_' % B, k):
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
    if '--' in eng:
        bad('%s: double hyphen (long dash)' % k)
    n = len(eng.split())
    if kind == 'body' and (not (50 <= n <= 105) or eng.count('%s2_city') != 1):
        bad('%s: %d words / city named %d times' % (k, n, eng.count('%s2_city')))
    if kind == 'news' and (not (8 <= n <= 30) or '%s2_city' not in eng or '%s1_civ_adjective' not in eng):
        bad('%s: news has %d words or lacks the civilization / city' % (k, n))
    if kind == 'button' and (n > 14 or not eng.endswith('.')):
        bad('%s: button text length/punctuation' % k)

lines = open(ART_PATH, encoding='ascii').read().rstrip('\n').split('\n')
if lines[0] != 'id\tkind\tsubject\tbrief':
    bad('art_%s.tsv header is %r' % (B, lines[0]))
rows = [l.split('\t') for l in lines[1:]]
want_ids = ['hz_%s_%s' % (B.lower(), TRIG_RE.match(t).group(2).lower()) for t in trig_types if TRIG_RE.match(t)]
if [r[0] for r in rows] != want_ids:
    bad('art_%s.tsv does not list the triggers one per row in file order' % B)
for r in rows:
    if len(r) != 4 or r[1] != 'event' or len(r[3].split()) < 25:
        bad('art row %s: want 4 columns, kind event, a brief of 25+ words' % r[:2])

print('triggers %d, events %d, text keys %d, art rows %d' % (len(trig_types), len(events), len(texts), len(rows)))
print('stories by thread (era numbers): ' + ', '.join('%s %s' % (th, sorted(per_thread[th])) for th in THREADS))
for n_ in notes:
    print('NOTE ' + n_)
if problems:
    print('PROBLEMS: %d' % len(problems))
    for p in problems:
        print('  - ' + p)
    sys.exit(1)
print('verify_zb: all checks passed')
