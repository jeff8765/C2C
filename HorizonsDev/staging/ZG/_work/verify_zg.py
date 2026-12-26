# -*- coding: utf-8 -*-
"""verify_zg.py - independent post-emit check of the generated ZG files (does not import gen_zg).
Adapted from staging/ZA/_work/verify_za.py (round 7) for the round-8 story rules (ROUND8_GUIDE.md section 11).

Re-derives the rules from the XML on disk, the round-8 plan / draft and the live mod files (core XML + enabled modules):
  * schema order of child tags (read from C2C_CIV4EventSchema.xml), no duplicate child tags, only allowed tags
  * Types EVENTTRIGGER_HZ_ZG_E<nn>_<NAME> / EVENT_HZ_ZG_E<nn>_<NAME>_1..3; <nn> = era number of the ONE technology in
    AndPreReqs (no OrPreReqs), a TECH_HZ_* of TECH_PLAN_R8.tsv (or, until the plan holds it, TECH_DRAFT_R8.tsv) whose
    thread is one of ZG's five
  * quota: three stories each for CZ CG CC CO, six for CN; the stories of a thread in different eras, on different
    technologies
  * iWeight -1, PythonCanDo hzCrescendoStoryTurn, not recurring, iPercentGamesActive 100, bPickCity 1, iMinPopulation
    per era; plot conditions only as iNumPlotsRequired 1 + TerrainsRequired [TERRAIN_COAST]
  * ObsoleteTechs = the gateway two eras later (none for Transhuman / Stellar); when the plan holds the round-8 rows,
    a NOTE if the gateway does not require the story technology (live tree: content/r8/tech_tree_r8.tsv)
  * the hook is provided by batch DA (wrappers_DA.py + HzCrescendo.storyTurn, reading the ZG batch code)
  * every event is a city event (bPickCity 1); only whitelisted effects; envelopes per era; one free choice that is
    always applicable (no gold cost, no culture); no iTechPercent; LIVE types only (specialists, terrain, gateways);
    none of the round's reserved specialists
  * text: every key defined once and referenced, ASCII, no long dashes / curly quotes, placeholders per kind, popup
    bodies 50-105 words naming the city once, news 8-30 words, buttons <= 14 words; no key / Type collision with the
    mod or another staged batch; titles and button texts not already in names_existing_r8.tsv nor in another staged
    round-8 story batch; no building is named (no BUILDING_ Type or LINK markup in a text)
  * not told before: each story's key words do not occur in any other GameText of the live mod or of a staged batch
  * art_ZG.tsv: header + one event row per trigger in file order, id = EventArt file name, a brief of 20-90 words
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
B = 'ZG'
QUOTA = {'CZ': 3, 'CG': 3, 'CC': 3, 'CO': 3, 'CN': 6}
THREADS = tuple(QUOTA)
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
RESERVED_SPECIALISTS = ('SPECIALIST_HZ_ENVOY', 'SPECIALIST_HZ_ATHLETE', 'SPECIALIST_HZ_WARDEN')
# Key words of each story (proper names that would show the same episode told elsewhere).
KEYWORDS = {
    'GIRAFFE_PARADE': ['Callixenus', 'Philadelphus procession', 'Grand Procession'],
    'LAST_HERD': ['Pere David', 'milu', 'Woburn', 'Nanyuan'],
    'COOL_SWAMPS': ['swamp tortoise', 'swamp turtle', 'Pseudemydura'],
    'PRINCE_PLANTED': ['Cyrus the Younger', 'Oeconomicus', 'paradise at Sardis'],
    'OAKS_FOR_THE_FLEET': ['Visingso', 'Borneman'],
    'FROZEN_STALLION': ['Frozen Zoo', 'Przewalski'],
    'RAIN_VESSEL': ['cheugugi', 'Munjong', 'rain gauge'],
    'GLASS_CYLINDERS': ['Eunice Foote', 'Foote'],
    'BALLOON_GROUNDED': ['SCoPEx', 'Esrange', 'Saami Council'],
    'AJAX': ['Harington', 'Metamorphosis of Ajax', 'Kelston'],
    'PUFFING_BILLY': ['Cecil Booth', 'Puffing Billy', 'vacuum cleaner'],
    'MUSHROOM_TOWER': ['Hy-Fi', 'mycelium'],
    'FALLEN_HALL': ['Simonides', 'Scopas'],
    'HANNAH_MILLS': ['Hannah Mills', 'York Retreat', 'Tuke'],
    'TALKING_CURE': ['Pappenheim', 'Anna O', 'talking cure'],
    'LEAVE_THE_ROOM': ['Weizenbaum', 'ELIZA'],
    'OVERNIGHT_FLUENT': ['translation machine', 'neural network that translates', 'Tokyo professor'],
    'MEMORY_CODE': ['hippocampal prosthesis', 'memory prosthesis', 'Restoring Active Memory'],
}
problems, notes = [], []


def bad(msg):
    problems.append(msg)


def note(msg):
    notes.append(msg)


def ln(el):
    t = el.tag
    return t.rsplit('}', 1)[-1] if isinstance(t, str) else None


def parse(path):
    return etree.parse(path, etree.XMLParser(remove_comments=True, huge_tree=True, recover=True)).getroot()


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
TERRAINS = live_types('CIV4TerrainInfos.xml', 'TerrainInfo')
print('live reference: %d techs, %d specialists, %d terrains' % (len(TECHS), len(SPECIALISTS), len(TERRAINS)))


# ---------------------------------------------------------------- the round-8 plan / draft and the tree
def read_tsv(path):
    if not os.path.isfile(path):
        return []
    with open(path, encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t'))


PLAN = dict(((r.get('type') or '').strip(), r) for r in read_tsv(os.path.join(R8, 'TECH_PLAN_R8.tsv')) if r.get('type'))
DRAFT = dict(((r.get('type') or '').strip(), r) for r in read_tsv(os.path.join(R8, 'TECH_DRAFT_R8.tsv')) if r.get('type'))
GRAPH = {}
for r in read_tsv(os.path.join(R8, 'tech_tree_r8.tsv')):
    GRAPH[r['type'].strip()] = {'or': (r.get('or_prereqs') or '').replace(',', ' ').split(),
                                'and': (r.get('and_prereqs') or '').replace(',', ' ').split()}
for t, r in PLAN.items():
    GRAPH[t] = {'or': (r.get('or') or '').split(), 'and': (r.get('and') or '').split()}
# round-8 forms of required_by (r7 TECH_WEAVE_REPORT: T:a=X replaces X in T's OR list, T:b=X replaces X in T's AND
# list, T:c adds the new tech to T's AND list, T:n = the other row lists it).  Round-7 rows are live already.
WOVEN = 0
for t, r in PLAN.items():
    if (r.get('round') or '').strip() != '8':
        continue
    for form in (r.get('required_by') or '').split():
        m = re.match(r'^(TECH_[A-Z0-9_]+):([abcn])(?:=(TECH_[A-Z0-9_]+))?$', form)
        if not m:
            note('plan row %s: required_by form %r not understood' % (t, form))
            continue
        tgt, f, old = m.groups()
        g = GRAPH.setdefault(tgt, {'or': [], 'and': []})
        if f == 'a' and old in g['or']:
            g['or'] = [t if x == old else x for x in g['or']]
        elif f == 'b' and old in g['and']:
            g['and'] = [t if x == old else x for x in g['and']]
        elif f == 'c' and t not in g['and']:
            g['and'] = g['and'] + [t]
        elif f in 'ab':
            note('plan row %s: %s has no %s to replace (form %s)' % (t, tgt, old, f))
        WOVEN += 1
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


def tech_row(t):
    if t in PLAN:
        return PLAN[t], 'plan'
    if t in DRAFT:
        return DRAFT[t], 'draft'
    return None, None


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
for f in glob.glob(os.path.join(OUT, '**', '*'), recursive=True):
    rel = os.path.relpath(f, OUT).replace(os.sep, '/')
    if os.path.isfile(f) and not (rel.startswith('_work/') or rel in (
            'Modules/Horizons/Horizons_ZG_CIV4EventTriggerInfos.xml', 'Modules/Horizons/Horizons_ZG_CIV4EventInfos.xml',
            'XML/GameText/Modules/Horizons/Horizons_ZG_CIV4GameText.xml', 'art_ZG.tsv', 'notes_ZG.md')):
        bad('unexpected file in the batch folder: %s' % rel)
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

# other texts: every staged batch and the live mod
other_keys, other_types, other_text = set(), set(), []
staged_story_names = set()
for f in glob.glob(os.path.join(STAGING, '*', 'XML', 'GameText', 'Modules', 'Horizons', '*.xml')):
    if os.path.abspath(f) == os.path.abspath(TEXT_PATH):
        continue
    for t in parse(f).iter():
        if ln(t) == 'TEXT':
            k = val(t, 'Tag')
            other_keys.add(k)
            eng = val(t, 'English') or ''
            other_text.append((os.path.relpath(f, STAGING), k, eng))
            if re.match(r'^TXT_KEY_EVENT_HZ_Z[D-Z]_', k or ''):
                staged_story_names.add(eng.strip().lower())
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
for base, dirs, fs in os.walk(ASSETS):
    for fn in fs:
        if fn.lower().endswith('.xml') and 'gametext' in (base + fn).lower().replace('_', '').replace(' ', ''):
            try:
                root = parse(os.path.join(base, fn))
            except Exception:
                continue
            for t in root.iter():
                if ln(t) == 'TEXT':
                    k = val(t, 'Tag')
                    other_keys.add(k)
                    other_text.append((os.path.relpath(os.path.join(base, fn), ASSETS), k, val(t, 'English') or ''))
agt = os.path.join(HZ, 'survey', 'all_gametext_tags.txt')
if os.path.isfile(agt):
    for line in open(agt, encoding='utf-8', errors='replace'):
        other_keys.add(line.split('\t')[0].strip())
for k in texts:
    if k in other_keys:
        bad('text key %s already exists in the mod or another staged batch' % k)

# names already used (titles of earlier stories, choice texts)
existing_names = set()
for r in read_tsv(os.path.join(R8, 'names_existing_r8.tsv')):
    if r.get('kind') in ('eventtrigger', 'event', 'eventtrigger-title', 'saga-title'):
        existing_names.add((r.get('name') or '').strip().lower())

ev_order = schema_order('EventInfo')
tr_order = schema_order('EventTriggerInfo')
ALLOWED_EV = {'Type', 'Description', 'bPickCity', 'iGold', 'iRandomGold', 'iCulture', 'bGameSpeedScale', 'iHappy',
              'iHealth', 'iHappyTurns', 'FreeSpecialistCounts', 'Button', 'iAIValue'}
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


# ---------------------------------------------------------------- the hook (batch DA)
da_wrap = os.path.join(STAGING, 'DA', 'Python', 'wrappers_DA.py')
da_py = os.path.join(STAGING, 'DA', 'Python', 'Contrib', 'HzCrescendo.py')
da_data = os.path.join(STAGING, 'DA', 'Python', 'Contrib', 'HzCrescendoData.py')
if not os.path.isfile(da_wrap):
    note('batch DA is not staged yet: the hook %s cannot be checked' % HOOK)
else:
    if ('def %s(argsList)' % HOOK) not in open(da_wrap, encoding='utf-8', errors='replace').read():
        bad('%s is not defined in staging\\DA\\Python\\wrappers_DA.py' % HOOK)
    src = open(da_py, encoding='utf-8', errors='replace').read() if os.path.isfile(da_py) else ''
    if 'def storyTurn(' not in src:
        bad('HzCrescendo.storyTurn (batch DA) not found')
    data = open(da_data, encoding='utf-8', errors='replace').read() if os.path.isfile(da_data) else ''
    m = re.search(r'STORY_BATCHES\s*=\s*\(([^)]*)\)', data)
    if not m or ('"%s"' % B) not in m.group(1) and ("'%s'" % B) not in m.group(1):
        bad('HzCrescendoData.STORY_BATCHES (batch DA) does not list %s' % B)
live_tap = os.path.join(ASSETS, 'Python', 'Contrib', 'HzTapestry.py')
if os.path.isfile(live_tap) and 'STORY_PREFIX = "EVENTTRIGGER_HZ_Z"' in open(live_tap, encoding='utf-8', errors='replace').read():
    note('round 7\'s live pacer HzTapestry._stories counts every EVENTTRIGGER_HZ_Z<letter>_E<nn>_ trigger, these too: '
         'round-7 stories of an era will come more slowly once round 8 is installed; DA\'s slots (8 r + 4) never meet '
         'round 7\'s (multiples of 8) - for batch DA / the coordinator, nothing to change here')

# ---------------------------------------------------------------- events
events = collections.OrderedDict()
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
    specs = leaves(e, 'FreeSpecialistCounts', 'SpecialistType')
    if len(specs) > 1:
        bad('%s: more than one specialist entry' % typ)
    for s in specs:
        if s not in SPECIALISTS:
            bad('%s: specialist %s is not live' % (typ, s))
        if s in RESERVED_SPECIALISTS:
            bad('%s: specialist %s is reserved for the thread batches (guide 3.3)' % (typ, s))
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
srcs = collections.Counter()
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
    # the one technology
    pre = leaves(t, 'AndPreReqs', 'PrereqTech')
    if len(pre) != 1:
        bad('%s: exactly one technology wanted (found %s)' % (typ, pre))
        continue
    tech = pre[0]
    p, src = tech_row(tech)
    if p is None:
        bad('%s: %s is not a TECH_HZ_* of the round-8 plan or draft' % (typ, tech))
        continue
    srcs[src] += 1
    if tech in TECHS:
        note('%s: %s is already live (the weave has run?)' % (typ, tech))
    th = (p.get('thread') or '').strip()
    if th not in THREADS:
        bad('%s: %s belongs to thread %s, not to batch %s' % (typ, tech, th, B))
    era = ERAS.index(p['era'].strip().upper())
    if era != nn:
        bad('%s: Type says E%02d but %s is of era %02d (%s)' % (typ, nn, tech, era, src))
    if src == 'plan' and tech in DRAFT and DRAFT[tech]['era'].strip().upper() != p['era'].strip().upper():
        note('%s: the plan moved %s from era %s (draft) to %s' % (typ, tech, DRAFT[tech]['era'], p['era']))
    per_thread[th].append((nn, typ, tech))
    obs = leaves(t, 'ObsoleteTechs', 'ObsoleteTech')
    want_obs = [GATEWAYS[nn + 2]] if nn + 2 < len(GATEWAYS) else []
    if obs != want_obs:
        bad('%s: ObsoleteTechs %s, want %s' % (typ, obs, want_obs))
    for x in obs:
        if x not in TECHS:
            bad('%s: obsolete tech %s is not live' % (typ, x))
        elif src == 'plan' and tech not in requires(x):
            note('%s: on the planned tree %s does not require %s - a civilization that leaves the technology until after '
                 'the gateway never hears this story (accepted; the guide\'s obsolescence rule)' % (typ, x, tech))
    # art and texts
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
    for en in evs:
        e = events.get(en)
        if e is None:
            bad('%s: choice %s is not defined' % (typ, en))
            continue
        offered.add(en)
        g, rg, cu = ival(e, 'iGold'), ival(e, 'iRandomGold'), ival(e, 'iCulture')
        if g >= 0 and rg >= 0 and not cu:
            free = True
        gain = max(0, g) + max(0, rg)
        if gain > GOLD_GAIN_MAX[nn]:
            bad('%s: gold gain %d above the era envelope %d' % (en, gain, GOLD_GAIN_MAX[nn]))
        if g < 0 and -g > GOLD_GAIN_MAX[nn] // 2:
            bad('%s: gold cost %d above half the era envelope' % (en, -g))
        if cu > CULTURE_MAX[nn]:
            bad('%s: culture %d above the era envelope %d' % (en, cu, CULTURE_MAX[nn]))
    if not free:
        bad('%s: no choice that costs nothing' % typ)
    # told before?
    kw = KEYWORDS.get(name)
    if kw is None:
        bad('%s: no key words listed in verify_zg.KEYWORDS' % typ)
    else:
        mine = ' '.join(texts.get(k, '') for k in news + body).lower()
        for w in kw:
            hits = [(f, k) for f, k, eng in other_text if w.lower() in eng.lower()]
            ev_hits = [(f, k) for f, k in hits if 'EVENT' in (k or '').upper()]
            if ev_hits:
                bad('%s: key word %r already occurs in an event text: %s' % (typ, w, ev_hits[:3]))
            elif hits:
                note('%s: key word %r occurs in %d non-event text(s), e.g. %s %s (a pedia mention, not a story)' % (
                    typ, w, len(hits), hits[0][0], hits[0][1]))
        if not any(w.lower() in mine for w in kw):
            bad('%s: none of its key words occurs in its own popup (KEYWORDS out of date?)' % typ)
    rows_out.append((typ, tech, era, obs, val(t, 'iMinPopulation'), terr, src))

if len(trig_types) != sum(QUOTA.values()) or len(set(trig_types)) != len(trig_types):
    bad('%d triggers (want %d distinct)' % (len(trig_types), sum(QUOTA.values())))
for th in THREADS:
    got = per_thread.get(th, [])
    if len(got) != QUOTA[th]:
        bad('thread %s has %d stories (want %d)' % (th, len(got), QUOTA[th]))
    elif len(set(e for e, _, _ in got)) != len(got):
        bad('thread %s: stories not in different eras' % th)
    elif len(set(x for _, _, x in got)) != len(got):
        bad('thread %s: two stories on one technology' % th)
eras_in_order = [r[2] for r in rows_out]
if eras_in_order != sorted(eras_in_order):
    note('triggers are not in era order in the file (allowed, the pacer ranks within each era)')
for en in events:
    if en not in offered:
        bad('%s: event is not offered by any trigger' % en)
if srcs.get('draft'):
    note('%d of %d technologies read from TECH_DRAFT_R8.tsv (the plan has no round-8 rows for them yet): the woven-tree '
         'check of the gateways waits for the plan' % (srcs['draft'], sum(srcs.values())))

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
    if re.search(r'\bBUILDING_|\bLINK=', eng):
        bad('%s: names a building by Type or link' % k)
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
        if eng.strip().lower() in staged_story_names:
            bad('%s: button text %r is used by another staged story batch' % (k, eng))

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
# titles of the other staged round-8 story batches (from their art files)
for f in glob.glob(os.path.join(STAGING, 'Z[D-Z]', 'art_Z?.tsv')):
    if os.path.abspath(f) == os.path.abspath(ART_PATH):
        continue
    for l in open(f, encoding='utf-8', errors='replace').read().split('\n')[1:]:
        c = l.split('\t')
        if len(c) >= 3 and c[2].split(' (story ')[0].strip().lower() in titles:
            bad('story title %r is also used in %s' % (c[2], os.path.basename(f)))

print('triggers %d, events %d, text keys %d, art rows %d' % (len(trig_types), len(events), len(texts), len(rows)))
print('stories (file order; the pacer ranks them within their era together with ZD, ZE and ZF):')
for typ, tech, era, obs, mp, terr, src in rows_out:
    print('  %-46s %-38s E%02d pop>=%s%s  until %s  (%s)' % (typ, tech, era, mp, ' coast' if terr else '',
                                                           ', '.join(obs) or 'never', src))
for n_ in notes:
    print('NOTE ' + n_)
if problems:
    print('PROBLEMS: %d' % len(problems))
    for p in problems:
        print('  - ' + p)
    sys.exit(1)
print('verify_zg: all checks passed')
