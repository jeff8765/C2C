# -*- coding: utf-8 -*-
"""verify_ee.py - independent post-emit check of the generated EE files (does not import gen_ee).

* child order of every EventTriggerInfo / EventInfo follows C2C_CIV4EventSchema.xml
* every Type referenced (tech, building, unit, specialist, promotion, unitcombat, terrain, feature, improvement)
  is defined in live mod XML, techs are not disabled (read from CIV4TechInfos)
* tech windows: prerequisite and obsolete techs exist, obsolete is later than prerequisite and than the gate building
* text keys: every referenced key defined exactly once; every defined key referenced
* art: every EventArt id has exactly one row in art_requests_EE.tsv, and the tsv has the 5 columns
"""
import os, re, sys, glob, collections
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
MOD = os.path.abspath(os.path.join(OUT, '..', '..', '..'))
ASSETS = os.path.join(MOD, 'Assets')
problems = []


def ln(el):
    return el.tag.rsplit('}', 1)[-1] if isinstance(el.tag, str) else None


def load(p):
    return etree.parse(p, etree.XMLParser(remove_comments=True, huge_tree=True)).getroot()


# schema order
schema = open(os.path.join(ASSETS, 'XML', 'Schema', 'C2C_CIV4EventSchema.xml'), encoding='utf-8', errors='replace').read()
ORDER = {}
for name in ('EventTriggerInfo', 'EventInfo'):
    m = re.search(r'<ElementType name="%s"[^>]*>(.*?)</ElementType>' % name, schema, re.S)
    ORDER[name] = re.findall(r'<element type="(\w+)"', m.group(1))

# live Types
live = collections.defaultdict(set)
tech_x = {}
disabled = set()
for f in glob.glob(os.path.join(ASSETS, 'XML', '**', '*.xml'), recursive=True) + \
        glob.glob(os.path.join(ASSETS, 'Modules', '**', '*.xml'), recursive=True):
    if 'Horizons' in f or 'GameText' in f or f.endswith('.bak'):
        continue
    try:
        r = load(f)
    except Exception:
        continue
    for el in r.iter():
        n = ln(el)
        if n and n.endswith('Info'):
            t = [c for c in el if ln(c) == 'Type']
            if t and t[0].text:
                live[n].add(t[0].text.strip())
                if n == 'TechInfo':
                    gx = [c for c in el if ln(c) == 'iGridX']
                    if gx and gx[0].text:
                        tech_x[t[0].text.strip()] = int(gx[0].text)
                    dis = [c for c in el if ln(c) == 'bDisable']
                    if dis and dis[0].text and dis[0].text.strip() == '1':
                        disabled.add(t[0].text.strip())
alltypes = set().union(*live.values())

trig = load(os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_EE_CIV4EventTriggerInfos.xml'))
evs = load(os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_EE_CIV4EventInfos.xml'))
txt = load(os.path.join(OUT, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_EE_CIV4GameText.xml'))
defined = collections.Counter()
for t in txt.iter():
    if ln(t) == 'Tag':
        defined[t.text] += 1
referenced = set()
own_types = set()

for root, kind in ((trig, 'EventTriggerInfo'), (evs, 'EventInfo')):
    for el in root.iter():
        if ln(el) != kind:
            continue
        kids = [ln(c) for c in el if ln(c)]
        pos = [ORDER[kind].index(k) if k in ORDER[kind] else -1 for k in kids]
        typ = el.find('{*}Type').text if el.find('{*}Type') is not None else [c for c in el if ln(c) == 'Type'][0].text
        own_types.add(typ)
        if -1 in pos:
            problems.append('%s: tag not in schema: %s' % (typ, [k for k, p in zip(kids, pos) if p == -1]))
        if pos != sorted(pos):
            problems.append('%s: children out of schema order' % typ)
        for d in el.iter():
            v = (d.text or '').strip()
            if len(d) or not v:
                continue
            if v.startswith('TXT_KEY_'):
                referenced.add(v)
            elif re.match(r'^(TECH|BUILDING|UNIT|SPECIALIST|PROMOTION|UNITCOMBAT|TERRAIN|FEATURE|IMPROVEMENT|BONUS|YIELD|COMMERCE)_', v):
                if v.startswith(('YIELD_', 'COMMERCE_')):
                    continue
                if v not in alltypes:
                    problems.append('%s: unknown %s' % (typ, v))
                if v in disabled:
                    problems.append('%s: disabled tech %s' % (typ, v))
            elif re.match(r'^(EVENT|EVENTTRIGGER)_HZ_', v):
                pass

# events referenced exist
ev_types = set(c.text for el in evs.iter() if ln(el) == 'EventInfo' for c in el if ln(c) == 'Type')
for el in trig.iter():
    if ln(el) == 'Event' and el.text not in ev_types:
        problems.append('trigger refers to missing event %s' % el.text)

# tech windows
bld_tech = {}
for f in glob.glob(os.path.join(ASSETS, 'XML', 'Buildings', '*.xml')):
    try:
        r = load(f)
    except Exception:
        continue
    for el in r.iter():
        if ln(el) == 'BuildingInfo':
            t = [c for c in el if ln(c) == 'Type']
            pt = [c for c in el if ln(c) == 'PrereqTech']
            if t and pt and pt[0].text:
                bld_tech[t[0].text] = pt[0].text
for el in trig.iter():
    if ln(el) != 'EventTriggerInfo':
        continue
    typ = [c for c in el if ln(c) == 'Type'][0].text
    pre = [c.text for c in el.iter() if ln(c) == 'PrereqTech']
    pre += [bld_tech[c.text] for c in el.iter() if ln(c) == 'Building' and c.text in bld_tech]
    obs = [c.text for c in el.iter() if ln(c) == 'ObsoleteTech']
    if not obs:
        problems.append('%s: no ObsoleteTechs' % typ)
    for o in obs:
        for p in pre:
            if p in tech_x and o in tech_x and tech_x[o] <= tech_x[p]:
                problems.append('%s: obsolete %s (x%d) not after prerequisite %s (x%d)' % (typ, o, tech_x[o], p, tech_x[p]))
    win = '%s..%s' % (max([tech_x.get(p, 0) for p in pre] or [0]), min([tech_x.get(o, 999) for o in obs] or [999]))
    print('  %-46s window x%s' % (typ, win))

for k in referenced:
    if defined[k] != 1:
        problems.append('text key %s defined %d times' % (k, defined[k]))
for k in defined:
    if k not in referenced:
        problems.append('text key %s defined but not referenced' % k)

# art
rows = [l.rstrip('\n').split('\t') for l in open(os.path.join(OUT, 'art_requests_EE.tsv'), encoding='ascii')]
if rows[0] != ['id', 'kind', 'title', 'subject', 'notes']:
    problems.append('art tsv header wrong: %s' % rows[0])
ids = collections.Counter(r[0] for r in rows[1:])
for r in rows[1:]:
    if len(r) != 5 or r[1] != 'event' or not r[0].startswith('hz_ee_'):
        problems.append('bad art row: %s' % r[:2])
for el in trig.iter():
    if ln(el) == 'EventArt':
        m = re.match(r'^Art/Event_Images/Horizons/(hz_ee_\w+)\.dds$', el.text)
        if not m or ids[m.group(1)] != 1:
            problems.append('EventArt %s has no single art row' % el.text)

print('live reference: %d techs (%d disabled), %d types' % (len(tech_x), len(disabled), len(alltypes)))
print('triggers %d, events %d, text keys %d, art rows %d' % (
    sum(1 for e in trig.iter() if ln(e) == 'EventTriggerInfo'), len(ev_types), len(defined), len(rows) - 1))
if problems:
    print('PROBLEMS: %d' % len(problems))
    for p in problems:
        print('  - ' + p)
    sys.exit(1)
print('verify_ee: all checks passed')
