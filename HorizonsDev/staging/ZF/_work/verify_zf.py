# -*- coding: utf-8 -*-
"""verify_zf.py - independent post-emit check of the generated ZF files (does not import gen_zf).
Adapted from staging/ZA/_work/verify_za.py (round 7) for the round-8 story rules (ROUND8_GUIDE.md section 11).

Re-derives the rules from the XML on disk, the round-8 plan and the live mod files (core XML + enabled modules):
  * schema order of child tags (read from C2C_CIV4EventSchema.xml), no duplicate child tags, only allowed tags
  * Types EVENTTRIGGER_HZ_ZF_E<nn>_<NAME> / EVENT_HZ_ZF_E<nn>_<NAME>_1..3; <nn> = era number of the ONE technology
    in AndPreReqs (no OrPreReqs), a round-8 TECH_HZ_* of TECH_PLAN_R8.tsv (or the draft) whose thread is one of ZF's
  * three stories per thread, in three different eras of the thread; 15 triggers
  * iWeight -1, PythonCanDo hzCrescendoStoryTurn, not recurring, iPercentGamesActive 100, bPickCity 1,
    iMinPopulation per era; plot conditions only as iNumPlotsRequired 1 + TerrainsRequired [TERRAIN_COAST]
  * ObsoleteTechs = the gateway two eras later (none for Transhuman / Stellar); on the woven tree (round-8 weave
    input graph + every plan row's prerequisites + the plan's required_by forms a / b / c) it is reported (NOTE)
    when the gateway does not require the story technology
  * Preparedness: an EventInfo PythonCanDo only as hzCrescendoPrepared, on at most one choice per trigger, at most
    four triggers, only threads CH CR CU; the gated choice costs nothing, its text starts "Prepared city: ", and a
    twin choice with the same effects and a gold price exists in the same trigger
  * the hooks: hzCrescendoStoryTurn / hzCrescendoPrepared provided by batch DA (NOTE while DA has not staged them)
  * every event is a city event (bPickCity 1); only whitelisted effects; envelopes per era; one free choice that is
    always applicable (no gold cost, no culture, no Python gate); no iTechPercent; LIVE types only
  * text: every key defined once and referenced, ASCII, no long dashes / curly quotes, placeholders per kind, popup
    bodies 50-105 words naming the city once, news 8-30 words, buttons <= 14 words; no key / Type collision with
    the mod or another staged batch; titles and button texts not already event texts of names_existing_r8.tsv
  * art_ZF.tsv: header + one event row per trigger in file order, id = EventArt file name, a brief of 20-90 words
"""
import os, re, sys, glob, csv, collections
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
STAGING = os.path.dirname(OUT)
HZ = os.path.dirname(STAGING)
MOD = os.path.dirname(HZ)
ASSETS = os.path.join(MOD, 'Assets')
R8 = os.path.join(HZ, 'content', 'r8')
B = 'ZF'
THREADS = ('CD', 'CH', 'CR', 'CU', 'CP')
PREP_THREADS = ('CH', 'CR', 'CU')
N_TRIGGERS = 15
ERAS = ['PREHISTORIC', 'ANCIENT', 'CLASSICAL', 'MEDIEVAL', 'RENAISSANCE', 'INDUSTRIAL', 'ATOMIC', 'INFORMATION',
        'NANOTECH', 'TRANSHUMAN', 'STELLAR']
GATEWAYS = [None, 'TECH_SEDENTARY_LIFESTYLE', 'TECH_CLASSICAL_LIFESTYLE', 'TECH_MEDIEVAL_LIFESTYLE',
            'TECH_RENAISSANCE_LIFESTYLE', 'TECH_INDUSTRIAL_LIFESTYLE', 'TECH_ATOMIC_LIFESTYLE',
            'TECH_INFORMATION_LIFESTYLE', 'TECH_NANOTECH_LIFESTYLE', 'TECH_TRANSHUMAN_LIFESTYLE',
            'TECH_GALACTIC_LIFESTYLE']
MIN_POP = {0: 2, 1: 3, 2: 4, 3: 5, 4: 6, 5: 8, 6: 10, 7: 12, 8: 14, 9: 14, 10: 14}
GOLD_GAIN_MAX = {0: 60, 1: 120, 2: 250, 3: 350, 4: 1000, 5: 1800, 6: 2500, 7: 5000, 8: 8000, 9: 12000, 10: 12000}
CULTURE_MAX = {0: 120, 1: 200, 2: 300, 3: 300, 4: 800, 5: 1000, 6: 1500, 7: 3000, 8: 4000, 9: 6000, 10: 6000}
HOOK = 'hzCrescendoStoryTurn'
PREP_HOOK = 'hzCrescendoPrepared'
problems, notes = [], []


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


def era_index(s):
    s = (s or '').strip().upper()
    if s.startswith('C2C_ERA_'):
        s = s[len('C2C_ERA_'):]
    return ERAS.index('STELLAR' if s == 'GALACTIC' else s)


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
TERRAINS = live_types('CIV4TerrainInfos.xml', 'TerrainInfo')
print('live reference: %d techs, %d specialists, %d terrains' % (len(TECHS), len(SPECIALISTS), len(TERRAINS)))

# ---------------------------------------------------------------- the round-8 plan (draft as fallback)
R8TECH = {}
draft = os.path.join(R8, 'TECH_DRAFT_R8.tsv')
with open(draft, encoding='utf-8-sig', newline='') as f:
    for r in csv.DictReader(f, delimiter='\t'):
        if r.get('type'):
            R8TECH[r['type'].strip()] = {'thread': r['thread'].strip(), 'era': r['era'], 'src': 'draft'}
PLANROWS = []
with open(os.path.join(R8, 'TECH_PLAN_R8.tsv'), encoding='utf-8-sig', newline='') as f:
    for r in csv.DictReader(f, delimiter='\t'):
        if not r.get('type'):
            continue
        PLANROWS.append(r)
        if (r.get('round') or '').strip() == '8':
            t = r['type'].strip()
            if t in R8TECH and r['thread'].strip() in THREADS and era_index(R8TECH[t]['era']) != era_index(r['era']):
                note('%s: era differs between draft (%s) and plan (%s); the plan wins' % (t, R8TECH[t]['era'], r['era']))
            R8TECH[t] = {'thread': r['thread'].strip(), 'era': r['era'], 'src': 'plan'}

# ---------------------------------------------------------------- the woven tree (approximation, NOTE only)
GRAPH = {}
with open(os.path.join(R8, 'weave', 'inputs', 'tech_graph.tsv'), encoding='utf-8-sig', newline='') as f:
    for r in csv.DictReader(f, delimiter='\t'):
        GRAPH[r['type'].strip()] = {'or': (r.get('or') or '').split(), 'and': (r.get('and') or '').split()}
for r in PLANROWS:
    GRAPH[r['type'].strip()] = {'or': (r.get('or') or '').split(), 'and': (r.get('and') or '').split()}
weave_errors = 0
for r in PLANROWS:
    t = r['type'].strip()
    for tok in (r.get('required_by') or '').split():
        if ':' not in tok:
            continue
        s, form = tok.split(':', 1)
        p = None
        if '=' in form:
            form, p = form.split('=', 1)
        g = GRAPH.setdefault(s, {'or': [], 'and': []})
        if form == 'a':
            if p is None:
                ors = (r.get('or') or '').split()
                p = ors[0] if len(ors) == 1 else None
            if p in g['or']:
                g['or'][g['or'].index(p)] = t
            else:
                weave_errors += 1
        elif form == 'b':
            if p in g['and']:
                g['and'][g['and'].index(p)] = t
            else:
                weave_errors += 1
        elif form == 'c':
            if t not in g['and']:
                g['and'].append(t)
if weave_errors:
    note('woven-tree approximation: %d required_by forms could not be applied (tree check is a NOTE only)' % weave_errors)
_req = {}


def requires(t, stack=()):
    """Set of techs that tech t needs in every case (AND prereqs and their needs, plus what ALL its OR options need)."""
    if t in _req:
        return _req[t]
    if t in stack:
        return set()
    g = GRAPH.get(t, {'or': [], 'and': []})
    out = set()
    for p in g['and']:
        out |= {p} | requires(p, stack + (t,))
    ors = [({p} | requires(p, stack + (t,))) for p in g['or']]
    if ors:
        out |= set.intersection(*ors)
    _req[t] = out
    return out


# ---------------------------------------------------------------- files
TRIG_PATH = os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_%s_CIV4EventTriggerInfos.xml' % B)
EVTS_PATH = os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_%s_CIV4EventInfos.xml' % B)
TEXT_PATH = os.path.join(OUT, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_%s_CIV4GameText.xml' % B)
ART_PATH = os.path.join(OUT, 'art_%s.tsv' % B)
NOTES_PATH = os.path.join(OUT, 'notes_%s.md' % B)
for p in (TRIG_PATH, EVTS_PATH, TEXT_PATH, ART_PATH, NOTES_PATH):
    if not os.path.isfile(p):
        bad('missing file %s' % p)
        continue
    raw = open(p, 'rb').read()
    try:
        raw.decode('ascii')
    except UnicodeDecodeError:
        bad('%s is not pure ASCII' % os.path.basename(p))
    if b'\r' in raw:
        bad('%s has CR characters' % os.path.basename(p))
TRIG, EVTS, TEXT = parse(TRIG_PATH), parse(EVTS_PATH), parse(TEXT_PATH)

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
for f in [os.path.join(ASSETS, 'XML', 'Events', 'CIV4EventInfos.xml'),
          os.path.join(ASSETS, 'XML', 'Events', 'CIV4EventTriggerInfos.xml')]:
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

# texts of existing events (choice texts and trigger texts) - no title or button may repeat one
existing_names = set()
with open(os.path.join(R8, 'names_existing_r8.tsv'), encoding='utf-8-sig', newline='') as f:
    for r in csv.DictReader(f, delimiter='\t'):
        if r['kind'] in ('event', 'eventtrigger', 'eventtrigger-title', 'saga-title') and r.get('hz_batch') != B:
            existing_names.add((r['name'] or '').strip().lower())

ev_order = schema_order('EventInfo')
tr_order = schema_order('EventTriggerInfo')
ALLOWED_EV = {'Type', 'Description', 'bPickCity', 'iGold', 'iRandomGold', 'iCulture', 'bGameSpeedScale', 'iHappy',
              'iHealth', 'iHappyTurns', 'FreeSpecialistCounts', 'PythonCanDo', 'Button', 'iAIValue'}
ALLOWED_TR = {'Type', 'WorldNewsTexts', 'TriggerTexts', 'EventArt', 'iPercentGamesActive', 'iWeight',
              'iMinPopulation', 'iNumPlotsRequired', 'TerrainsRequired', 'Events', 'AndPreReqs', 'ObsoleteTechs',
              'bPickCity', 'bShowPlot', 'PythonCanDo'}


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


# ---------------------------------------------------------------- the hooks (batch DA)
da_src = ''
for f in glob.glob(os.path.join(STAGING, 'DA', '**', '*.py'), recursive=True):
    da_src += open(f, encoding='utf-8', errors='replace').read() + '\n'
for h in (HOOK, PREP_HOOK):
    if ('def %s(' % h) not in da_src:
        note('%s is not (yet) defined in staging\\DA (batch DA provides it; until then hz_validate reports it)' % h)

# ---------------------------------------------------------------- events
events = collections.OrderedDict()


def effects(e):
    specs = tuple(leaves(e, 'FreeSpecialistCounts', 'SpecialistType'))
    return (ival(e, 'iCulture'), ival(e, 'iHappy'), ival(e, 'iHealth'), ival(e, 'iHappyTurns'), specs)


for e in EVTS.iter():
    if ln(e) != 'EventInfo':
        continue
    typ = val(e, 'Type')
    if typ in events:
        bad('event %s defined twice' % typ)
    if typ in other_types:
        bad('event %s collides with another batch or the mod' % typ)
    events[typ] = e
    if not re.match(r'^EVENT_HZ_%s_E[0-9][0-9]_[A-Z0-9_]+_[123]$' % B, typ):
        bad('event Type %s does not follow EVENT_HZ_%s_E<nn>_<NAME>_<1..3>' % (typ, B))
    check_order(e, ev_order, typ)
    extra = [ln(c) for c in kids(e) if ln(c) not in ALLOWED_EV]
    if extra:
        bad('%s: tags outside the whitelist %s' % (typ, extra))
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
    py = val(e, 'PythonCanDo')
    if py is not None:
        if py != PREP_HOOK:
            bad('%s: PythonCanDo %r (only %s is allowed on a choice)' % (typ, py, PREP_HOOK))
        if g < 0 or ival(e, 'iCulture'):
            bad('%s: the Preparedness-gated choice must cost nothing' % typ)
        if not (texts.get(v) or '').startswith('Prepared city: '):
            bad('%s: the gated choice text must start with "Prepared city: "' % typ)
    specs = leaves(e, 'FreeSpecialistCounts', 'SpecialistType')
    if len(specs) > 1:
        bad('%s: more than one specialist entry' % typ)
    for s in specs:
        if s not in SPECIALISTS:
            bad('%s: specialist %s is not live' % (typ, s))
        if s.startswith('SPECIALIST_HZ_'):
            bad('%s: the round-8 specialists come only from building slots (guide 3.3)' % typ)
    for n in leaves(e, 'FreeSpecialistCounts', 'iFreeSpecialistCount'):
        if n != '1':
            bad('%s: free specialist count %s (want 1)' % (typ, n))
    if ival(e, 'iCulture') < 0 or ival(e, 'iHappyTurns') < 0 or ival(e, 'iHappyTurns') > 10:
        bad('%s: culture / festival out of range' % typ)
    for x in ('iHappy', 'iHealth'):
        if not (0 <= ival(e, x) <= 1):
            bad('%s: %s %d outside 0..1' % (typ, x, ival(e, x)))
    if g < 0 and not (ival(e, 'iCulture') or ival(e, 'iHappy') or ival(e, 'iHealth') or ival(e, 'iHappyTurns') or specs):
        bad('%s: a gold cost that buys nothing' % typ)

# ---------------------------------------------------------------- triggers
TYPE_RE = re.compile(r'^EVENTTRIGGER_HZ_%s_E([0-9][0-9])_([A-Z0-9]+(?:_[A-Z0-9]+)*)$' % B)
trig_types, offered = [], set()
per_thread = collections.defaultdict(list)
rows_out = []
prep_triggers = []
for t in TRIG.iter():
    if ln(t) != 'EventTriggerInfo':
        continue
    typ = val(t, 'Type')
    trig_types.append(typ)
    if typ in other_types:
        bad('trigger %s collides with another batch or the mod' % typ)
    check_order(t, tr_order, typ)
    m = TYPE_RE.match(typ)
    if not m:
        bad('%s: Type must be EVENTTRIGGER_HZ_%s_E<nn>_<NAME>' % (typ, B))
        continue
    nn, name = int(m.group(1)), m.group(2)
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
        bad('%s: bPickCity 1 required' % typ)
    if val(t, 'bShowPlot') != '0':
        bad('%s: bShowPlot 0 required (no plot of interest)' % typ)
    if ival(t, 'iMinPopulation') != MIN_POP.get(nn):
        bad('%s: iMinPopulation %d, want %s for era %02d' % (typ, ival(t, 'iMinPopulation'), MIN_POP.get(nn), nn))
    terr = leaves(t, 'TerrainsRequired', 'TerrainType')
    if terr or has(t, 'iNumPlotsRequired'):
        if terr != ['TERRAIN_COAST'] or val(t, 'iNumPlotsRequired') != '1':
            bad('%s: plot condition must be exactly iNumPlotsRequired 1 + TERRAIN_COAST' % typ)
        for x in terr:
            if x not in TERRAINS:
                bad('%s: terrain %s is not live' % (typ, x))
    pre = leaves(t, 'AndPreReqs', 'PrereqTech')
    if len(pre) != 1:
        bad('%s: exactly one technology wanted (found %s)' % (typ, pre))
        continue
    tech = pre[0]
    p = R8TECH.get(tech)
    if p is None:
        bad('%s: %s is not a round-8 TECH_HZ_* of the plan or draft' % (typ, tech))
        continue
    th = p['thread']
    if th not in THREADS:
        bad('%s: %s belongs to thread %s, not to batch %s' % (typ, tech, th, B))
    era = era_index(p['era'])
    if era != nn:
        bad('%s: Type says E%02d but %s is of era %02d' % (typ, nn, tech, era))
    per_thread[th].append((nn, typ))
    obs = leaves(t, 'ObsoleteTechs', 'ObsoleteTech')
    want_obs = [GATEWAYS[nn + 2]] if nn + 2 < len(GATEWAYS) else []
    if obs != want_obs:
        bad('%s: ObsoleteTechs %s, want %s' % (typ, obs, want_obs))
    for x in obs:
        if x not in TECHS:
            bad('%s: obsolete tech %s is not live' % (typ, x))
        elif tech not in requires(x):
            note('%s: on the woven tree (approximation) %s does not require %s - a civilization that leaves the '
                 'technology until after the gateway never hears this story (accepted; the guide\'s obsolescence rule)'
                 % (typ, x, tech))
    art = val(t, 'EventArt')
    if art != 'Art/Event_Images/Horizons/hz_%s_%s.dds' % (B.lower(), name.lower()):
        bad('%s: EventArt is %s' % (typ, art))
    tn = 'E%02d_%s' % (nn, name)
    news = leaves(t, 'WorldNewsTexts', 'Text')
    body = leaves(t, 'TriggerTexts', 'Text')
    if news != ['TXT_KEY_EVENTTRIGGER_HZ_%s_%s' % (B, tn)] or body != ['TXT_KEY_EVENT_TRIGGER_HZ_%s_%s_1' % (B, tn)] \
            or leaves(t, 'TriggerTexts', 'Era') != ['NONE']:
        bad('%s: text key naming' % typ)
    for k in news + body:
        used[k] += 1
        if k not in texts:
            bad('%s: text key %s is not defined' % (typ, k))
    evs = leaves(t, 'Events', 'Event')
    if evs != ['EVENT_HZ_%s_%s_%d' % (B, tn, i) for i in (1, 2, 3)]:
        bad('%s: choices %s (want _1.._3)' % (typ, evs))
    free = False
    gated = []
    for en in evs:
        e = events.get(en)
        if e is None:
            bad('%s: choice %s is not defined' % (typ, en))
            continue
        offered.add(en)
        g, rg, cu = ival(e, 'iGold'), ival(e, 'iRandomGold'), ival(e, 'iCulture')
        if val(e, 'PythonCanDo') is not None:
            gated.append(e)
        elif g >= 0 and rg >= 0 and not cu:
            free = True
        gain = max(0, g) + max(0, rg)
        if gain > GOLD_GAIN_MAX[nn]:
            bad('%s: gold gain %d above the era envelope %d' % (en, gain, GOLD_GAIN_MAX[nn]))
        if g < 0 and -g > GOLD_GAIN_MAX[nn] // 2:
            bad('%s: gold cost %d above half the era envelope' % (en, -g))
        if cu > CULTURE_MAX[nn]:
            bad('%s: culture %d above the era envelope %d' % (en, cu, CULTURE_MAX[nn]))
    if not free:
        bad('%s: no choice that costs nothing and is always applicable' % typ)
    if gated:
        prep_triggers.append(typ)
        if len(gated) != 1:
            bad('%s: more than one Preparedness-gated choice' % typ)
        if th not in PREP_THREADS:
            bad('%s: Preparedness only in the threads %s' % (typ, PREP_THREADS))
        twins = [events[en] for en in evs if en in events and events[en] is not gated[0]
                 and val(events[en], 'PythonCanDo') is None and effects(events[en]) == effects(gated[0])
                 and ival(events[en], 'iGold') < 0]
        if len(twins) != 1:
            bad('%s: the gated choice needs exactly one priced twin with the same effects' % typ)
    rows_out.append((typ, tech, era, obs, val(t, 'iMinPopulation'), terr, bool(gated), p['src']))

if len(trig_types) != N_TRIGGERS or len(set(trig_types)) != N_TRIGGERS:
    bad('%d triggers (want %d distinct)' % (len(trig_types), N_TRIGGERS))
if len(prep_triggers) > 4:
    bad('%d Preparedness stories (at most four)' % len(prep_triggers))
for th in THREADS:
    got = per_thread.get(th, [])
    if len(got) != 3:
        bad('thread %s has %d stories (want 3)' % (th, len(got)))
    elif len(set(e for e, _ in got)) != 3:
        bad('thread %s: stories not in three different eras' % th)
eras_in_order = [r[2] for r in rows_out]
if eras_in_order != sorted(eras_in_order):
    note('triggers are not in era order in the file (allowed, the pacer ranks within each era)')
for en in events:
    if en not in offered:
        bad('%s: event is not offered by any trigger' % en)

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
    if '--' in eng:
        bad('%s: double hyphen used as a dash' % k)
    n = len(eng.split())
    if kind == 'body' and (not (50 <= n <= 105) or eng.count('%s2_city') != 1):
        bad('%s: %d words / city named %d times' % (k, n, eng.count('%s2_city')))
    if kind == 'news' and (not (8 <= n <= 30) or '%s2_city' not in eng or '%s1_civ_adjective' not in eng):
        bad('%s: news has %d words or lacks a placeholder' % (k, n))
    if kind == 'button':
        if n > 14 or not eng.endswith('.'):
            bad('%s: button text length/punctuation' % k)
        if eng.strip().lower() in existing_names:
            bad('%s: button text %r already exists in names_existing_r8.tsv' % (k, eng))

lines = open(ART_PATH, encoding='ascii').read().rstrip('\n').split('\n')
if lines[0] != 'id\tkind\tsubject\tbrief':
    bad('art_%s.tsv header is %r' % (B, lines[0]))
rows = [l.split('\t') for l in lines[1:]]
want_ids = []
for typ in trig_types:
    m = TYPE_RE.match(typ)
    want_ids.append('hz_%s_%s' % (B.lower(), m.group(2).lower()) if m else None)
if [r[0] for r in rows] != want_ids:
    bad('art_%s.tsv does not list the triggers one per row in file order' % B)
titles = []
for r in rows:
    if len(r) != 4 or r[1] != 'event' or not (20 <= len(r[3].split()) <= 90):
        bad('art row %s: want 4 columns, kind event and a 20-90 word brief' % r[:2])
    else:
        title = r[2].split(' (story ')[0].strip().lower()
        titles.append(title)
        if title in existing_names:
            bad('story title %r already exists in names_existing_r8.tsv' % r[2])
if len(set(titles)) != len(titles):
    bad('two stories share a title')

print('triggers %d, events %d, text keys %d, art rows %d, Preparedness stories %d' % (
    len(trig_types), len(events), len(texts), len(rows), len(prep_triggers)))
print('stories (file order; the pacer ranks them within their era together with ZD, ZE and ZG):')
for typ, tech, era, obs, mp, terr, prep, src in rows_out:
    print('  %-46s %-36s E%02d pop>=%s%s%s  until %s  [%s]' % (typ, tech, era, mp, ' coast' if terr else '',
                                                             ' PREP' if prep else '', ', '.join(obs) or 'never', src))
for n_ in notes:
    print('NOTE ' + n_)
if problems:
    print('PROBLEMS: %d' % len(problems))
    for p in problems:
        print('  - ' + p)
    sys.exit(1)
print('verify_zf: all checks passed')
