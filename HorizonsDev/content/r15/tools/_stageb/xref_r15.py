# -*- coding: utf-8 -*-
"""Round 15 as ONE unit: cross-batch references (r14-tools, Stage B preparation, 2026-12-06; read only).
    python -B xref_r15.py [staging root]        (default: content\\r15\\staging)
1. Every Type / text key / art define the three Python modules name (HzVoyages.py, HzVoyagesData.py,
   HzVoyagesScreen.py; literals, MARKER_PATTERN x star keys x stages 1-4, "TXT_KEY_HZ_LO_FACT_" + star key, the
   APPROACH triggers of _STORIES) exists with that exact Type: staged round 15, the plan's techs, or the game as it is
   (hz_refs_r15.json).
2. Every reference leaf of the staged XML (BUILDING_ / EVENT_ / EVENTTRIGGER_ / TECH_ / PROJECT_ / UNIT_ / SPECIALIST_
   / PROPERTY_ / ... and TXT_KEY_) resolves; every event trigger's gate buildings exist; every trigger names only
   events that exist; every PythonCanDo is a hook of blocks_LV.md and every hzVoyagesStory trigger has a story rule
   in HzVoyages._STORIES (else it can never fire); every staged event is named by a trigger.
3. Art: ArtDefineTag / MovieDefineTag of LH / LW = the define pack writes from art_<B>.tsv; LK's own defines name
   buttons of art_LK.tsv; LO's InterfaceArtInfo path = the plate of art_LO.tsv; every EventArt = an event picture
   of art_LS / art_LP.
4. INTERFACE_CHANGES_R15.md: HzVoyages registers HzVoyagesScreen only when present; LO reads the ledger only through
   HzVoyages.ledger(); the record keys "seen" / "gone"; ledger entry "o".
Output: findings + counts; exit 1 when any finding.
"""
import glob
import json
import os
import re
import sys
import xml.etree.ElementTree as ET

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
T15 = os.path.dirname(HERE)
R15 = os.path.dirname(T15)
sys.path.insert(0, T15)
import hz_r15  # noqa: E402

ST = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(R15, 'staging')
UNIT = ['LV', 'LO', 'LT', 'LH', 'LW', 'LK', 'LS', 'LP']
REF_PREFIXES = ('BUILDING_', 'EVENTTRIGGER_', 'EVENT_', 'TECH_', 'PROJECT_', 'UNIT_', 'SPECIALIST_', 'PROPERTY_',
                'PROPERTYSOURCE_', 'COMMERCE_', 'YIELD_', 'BONUS_', 'CIVIC_', 'PROMOTION_', 'RELIGION_', 'CORPORATION_',
                'IMPROVEMENT_', 'FEATURE_', 'TERRAIN_', 'ERA_', 'C2C_ERA_', 'VICTORY_', 'BUILDINGCLASS_', 'UNITCLASS_',
                'SPECIALBUILDING_', 'COLOR_', 'INTERFACE_', 'ART_DEF_', 'TXT_KEY_')
SKIP_TAGS = {'Type', 'Tag'}
findings = []
count = {}


def bump(k, n=1):
    count[k] = count.get(k, 0) + n


def find(msg):
    findings.append(msg)


def tag(e):
    return e.tag.split('}')[-1]


def tsv(p):
    if not os.path.isfile(p):
        return []
    lines = open(p, encoding='utf-8').read().splitlines()
    head = lines[0].split('\t')
    return [dict(zip(head, ln.split('\t'))) for ln in lines[1:] if ln.strip()]


# ---------------------------------------------------------------- what exists
refs = json.load(open(hz_r15.REFS, encoding='utf-8'))
live = set(refs['types']) | set(refs['techs']) | set(refs['buildings'])
live_txt = set(refs['text_keys'])
plan_techs = set(hz_r15.load_tech_plan()[0])
r15_types, r15_txt, r15_kind, defs = {}, set(), {}, {}
xml_files = []
for b in UNIT:
    for p in sorted(glob.glob(os.path.join(ST, b, '**', '*.xml'), recursive=True)):
        rel = os.path.relpath(p, os.path.join(ST, b))
        if rel.split(os.sep)[0].startswith('_'):
            continue
        root = ET.parse(p).getroot()
        xml_files.append((b, p, root))
        if 'GameText' in os.path.basename(p):
            for t in root.iter():
                if tag(t) == 'Tag' and t.text:
                    if t.text.strip() in r15_txt:
                        find('text key %s defined twice in round 15 (%s)' % (t.text.strip(), b))
                    r15_txt.add(t.text.strip())
            continue
        for info in root.iter():
            ty = [c for c in info if tag(c) == 'Type' and c.text]
            if ty and tag(info).endswith(('Info', 'ArtInfo')):
                t = ty[0].text.strip()
                if t in r15_types and r15_types[t] != b:
                    find('Type %s defined in two batches (%s, %s)' % (t, r15_types[t], b))
                r15_types[t] = b
                r15_kind[t] = tag(info)
                defs[t] = info
bump('round-15 Types', len(r15_types))
bump('round-15 text keys', len(r15_txt))
for t in sorted(r15_types):
    if t in live:
        find('Type %s of round 15 (%s) already exists in the game' % (t, r15_types[t]))
for k in sorted(r15_txt):
    if k in live_txt:
        find('text key %s of round 15 already exists in the game' % k)


ENGINE_ENUMS = {'PROPERTYSOURCE_CONSTANT'}     # CvEnums, read by name (CvCity.cpp 22650; core GreatWonders uses it)


def exists(s):
    if s in ENGINE_ENUMS:
        return True
    if s.startswith('TXT_KEY_'):
        return s in r15_txt or s in live_txt
    return s in r15_types or s in live or s in plan_techs


# ---------------------------------------------------------------- 1. the Python modules
PY = [os.path.join(ST, 'LV', 'Python', 'Contrib', 'HzVoyages.py'),
      os.path.join(ST, 'LV', 'Python', 'Contrib', 'HzVoyagesData.py'),
      os.path.join(ST, 'LO', 'Python', 'Contrib', 'HzVoyagesScreen.py')]
stars = [r['key'] for r in hz_r15.ships()]
py_src = {}
for p in PY:
    if not os.path.isfile(p):
        find('Python module missing: %s' % p)
        continue
    s = open(p, encoding='latin-1').read()
    py_src[os.path.basename(p)] = s
    names = set(re.findall(r'["\']((?:%s)[A-Z0-9_]+)["\']' % '|'.join(REF_PREFIXES), s))
    if 'MARKER_PATTERN' in s and 'BUILDING_HZ_LV_%s_S%d' in s:
        names |= set('BUILDING_HZ_LV_%s_S%d' % (k, i) for k in stars for i in range(1, 5))
    if '"TXT_KEY_HZ_LO_FACT_" + key' in s:
        names |= set('TXT_KEY_HZ_LO_FACT_' + k for k in stars)
    if 'EVENTTRIGGER_HZ_LS_%s_APPROACH' in s:
        names |= set('EVENTTRIGGER_HZ_LS_%s_APPROACH' % k for k in stars)
    names = set(n for n in names if not n.endswith('_'))
    bad = sorted(n for n in names if not exists(n))
    bump('names read by %s' % os.path.basename(p), len(names))
    for n in bad:
        find('%s names %s - not staged, not planned, not in the game' % (os.path.basename(p), n))
# star keys of the data file = ships_r15.tsv
data = py_src.get('HzVoyagesData.py', '')
for k in stars:
    if '"%s"' % k not in data:
        find('HzVoyagesData.py lacks the star key %s of ships_r15.tsv' % k)

# _STORIES of HzVoyages
hv = py_src.get('HzVoyages.py', '')
m = re.search(r'^_STORIES = \{(.*?)^\}', hv, re.S | re.M)
stories = set(re.findall(r'"(EVENTTRIGGER_[A-Z0-9_]+)"', m.group(1))) if m else set()
if 'EVENTTRIGGER_HZ_LS_%s_APPROACH' in hv:
    stories |= set('EVENTTRIGGER_HZ_LS_%s_APPROACH' % k for k in stars)
bump('story rules in HzVoyages._STORIES', len(stories))

# ---------------------------------------------------------------- 2. the staged XML
hooks = hz_r15.hooks()
events_named = set()
gates = 0
for b, p, root in xml_files:
    if 'GameText' in os.path.basename(p):
        continue
    for info in root.iter():
        ty = [c for c in info if tag(c) == 'Type' and c.text]
        if not ty or not tag(info).endswith(('Info', 'ArtInfo')):
            continue
        t = ty[0].text.strip()
        for e in info.iter():
            if e is info or tag(e) in SKIP_TAGS or list(e) or not e.text:
                continue
            v = e.text.strip()
            if tag(e) in ('ArtDefineTag', 'MovieDefineTag', 'Path', 'Button', 'EventArt', 'NIF', 'KFM'):
                continue                                 # art: section 3
            if not v.startswith(REF_PREFIXES):
                continue
            bump('reference leaves')
            if not exists(v):
                find('%s %s <%s>%s</%s>: does not exist' % (b, t, tag(e), v, tag(e)))
        if tag(info) == 'EventTriggerInfo':
            br = [c for c in info if tag(c) == 'BuildingsRequired']
            bs = [x.text.strip() for c in br for x in c.iter() if not list(x) and x.text and x.text.strip()]
            for x in bs:
                gates += 1
                if not exists(x):
                    find('%s %s: gate building %s does not exist' % (b, t, x))
            evs = [x.text.strip() for c in info if tag(c) == 'Events' for x in c.iter() if not list(x) and x.text
                   and x.text.strip()]
            events_named |= set(evs)
            for x in evs:
                if r15_kind.get(x) != 'EventInfo' and x not in live:
                    find('%s %s: event %s does not exist' % (b, t, x))
            pc = [c.text.strip() for c in info if tag(c) == 'PythonCanDo' and c.text and c.text.strip()]
            for x in pc:
                if x not in hooks:
                    find('%s %s: PythonCanDo %s is not a hook of blocks_LV.md (%s)' % (b, t, x, ' '.join(sorted(hooks))))
                if x == 'hzVoyagesStory' and t not in stories:
                    find('%s %s: hzVoyagesStory but no story rule in HzVoyages._STORIES - it can never fire' % (b, t))
            if not pc and not bs:
                find('%s %s: neither gate buildings nor PythonCanDo' % (b, t))
            if t in stories:
                stories.discard(t)
bump('gate buildings checked', gates)
for t in sorted(stories):
    find('HzVoyages._STORIES names %s, which no staged trigger is' % t)
for t, k in sorted(r15_kind.items()):
    if k == 'EventInfo' and t not in events_named:
        find('event %s (%s) is named by no trigger' % (t, r15_types[t]))

# ---------------------------------------------------------------- 3. art
art = {}
for b in UNIT:
    for r in tsv(os.path.join(ST, b, '_work', 'art_%s.tsv' % b)) or tsv(os.path.join(ST, b, 'art_%s.tsv' % b)):
        art.setdefault(r['id'].strip().lower(), set()).add(r['kind'].strip().lower())
bump('art rows (ids)', len(art))
own_defs = set(t for t, k in r15_kind.items() if k in ('BuildingArtInfo', 'InterfaceArtInfo'))
for t, info in sorted(defs.items()):
    b = r15_types[t]
    for e in info:
        v = (e.text or '').strip()
        if tag(e) == 'ArtDefineTag':
            if v in own_defs:
                continue
            want = 'ART_DEF_' + t
            stem = t.split('_', 1)[1].lower()
            if v != want:
                find('%s %s: ArtDefineTag %s, pack writes %s' % (b, t, v, want))
            elif 'icon' not in art.get(stem, ()):
                find('%s %s: no icon row %s in art_%s.tsv' % (b, t, stem, b))
        if tag(e) == 'MovieDefineTag':
            stem = t.split('_', 1)[1].lower()
            if 'splash' not in art.get(stem, ()):
                find('%s %s: MovieDefineTag but no splash row %s' % (b, t, stem))
            bump('movie defines')
        if tag(e) == 'EventArt':
            stem = os.path.splitext(os.path.basename(v))[0].lower()
            if not v.startswith('Art/Event_Images/Horizons/') or 'event' not in art.get(stem, ()):
                find('%s %s: EventArt %s is no event picture of the art tables' % (b, t, v))
            bump('EventArt uses')
        if tag(e) in ('Button', 'Path') and r15_kind[t] in ('BuildingArtInfo', 'InterfaceArtInfo'):
            stem = os.path.splitext(os.path.basename(v))[0].lower()
            kinds = art.get(stem, set())
            if r15_kind[t] == 'InterfaceArtInfo':
                if v != 'Art/Interface/Screens/Horizons/%s.dds' % stem or 'plate' not in kinds:
                    find('%s %s: Path %s is not the plate of art_LO.tsv at Art/Interface/Screens/Horizons/' % (b, t, v))
            elif 'icon' not in kinds or not v.startswith('Art/Interface/Buttons/Horizons/'):
                find('%s %s: Button %s is no icon row of the art tables' % (b, t, v))
            bump('own art define paths')

# ---------------------------------------------------------------- 4. INTERFACE_CHANGES_R15
scr = py_src.get('HzVoyagesScreen.py', '')
if not re.search(r'HzVoyagesScreen', hv) or not re.search(r'\.register\(', hv):
    find('INTERFACE: HzVoyages does not call HzVoyagesScreen.register')
if not re.search(r'except[^\n]*:\s*\n[^\n]*(pass|return|_fail|None)', hv):
    find('INTERFACE: no guarded import pattern found in HzVoyages')
other = sorted(set(re.findall(r'HzVoyages\.(\w+)', scr)) - {'ledger'})
if 'HzVoyages.ledger(' not in scr:
    find('INTERFACE: HzVoyagesScreen never calls HzVoyages.ledger()')
bump('HzVoyages.* names used by the tab', len(set(re.findall(r'HzVoyages\.(\w+)', scr))))
for k in ('"seen"', '"gone"', '"o"'):
    if k not in hv:
        find('INTERFACE: HzVoyages lacks the record / ledger key %s' % k)

print('== xref_r15 (%s)' % ST)
for k in sorted(count):
    print('  %-40s %d' % (k, count[k]))
print('  tab reads HzVoyages: ledger%s' % (' + ' + ', '.join(other) if other else ' only'))
print('findings: %d' % len(findings))
for f in findings:
    print('  ' + f)
sys.exit(1 if findings else 0)
