"""Round 15 "The Long Voyages" - the numbers, counted from HZ\\final (the tree an install copies), never from the plan
or the game (r14-tools, 2026-12-06). Writes content\\r15\\COUNTS_R15.md. The game's core tech file is read only for
the era of a core technology that a round-15 building needs.
    python -B count_r15.py"""
import collections
import glob
import io
import os
import re
import time

HERE = os.path.dirname(os.path.abspath(__file__))
R15 = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(R15))
MOD = os.path.dirname(HZ)
FA = os.path.join(HZ, 'final', 'Assets')
FHZ = os.path.join(FA, 'Modules', 'Horizons')
FTX = os.path.join(FA, 'XML', 'GameText', 'Modules', 'Horizons')
UNIT = ['LV', 'LO', 'LT', 'LH', 'LW', 'LK', 'LS', 'LP']
ERAS = ['C2C_ERA_PREHISTORIC', 'C2C_ERA_ANCIENT', 'C2C_ERA_CLASSICAL', 'C2C_ERA_MEDIEVAL', 'C2C_ERA_RENAISSANCE',
        'C2C_ERA_INDUSTRIAL', 'C2C_ERA_ATOMIC', 'C2C_ERA_INFORMATION', 'C2C_ERA_NANOTECH', 'C2C_ERA_TRANSHUMAN',
        'C2C_ERA_GALACTIC', 'C2C_ERA_FUTURE']


def read(p):
    return re.sub(r'<!--.*?-->', '', io.open(p, encoding='utf-8', errors='replace').read(), flags=re.S)


def blocks(text, tag):
    return re.findall(r'<%s>(.*?)</%s>' % (tag, tag), text, re.S)


def one(b, tag, default=''):
    m = re.search(r'<%s>\s*([^<]*?)\s*</%s>' % (tag, tag), b)
    return m.group(1) if m else default


def era_name(e):
    # the game's display name: C2C_ERA_GALACTIC is shown as "Stellar" (its TXT_KEY English text)
    return {'C2C_ERA_GALACTIC': 'Stellar'}.get(e) or (e.replace('C2C_ERA_', '').title() if e else '-')


# technologies: era of every tech (game core, then final's TX module - the pack's own wins)
ERA = {}
for p in [os.path.join(MOD, 'Assets', 'XML', 'Technologies', 'CIV4TechInfos.xml'), os.path.join(FHZ, 'Horizons_TX_CIV4TechInfos.xml')]:
    for b in blocks(read(p), 'TechInfo'):
        ERA[one(b, 'Type')] = one(b, 'Era')
plan = [l.split('\t') for l in io.open(os.path.join(R15, 'plan', 'techs_r15.tsv'), encoding='utf-8-sig').read().splitlines()[1:] if l.strip()]
R15T = [r[1] for r in plan]
tx = dict((one(b, 'Type'), b) for b in blocks(read(os.path.join(FHZ, 'Horizons_TX_CIV4TechInfos.xml')), 'TechInfo'))
in_final = [t for t in R15T if t in tx]

files = collections.defaultdict(list)
for b in UNIT:
    files[b] += sorted(glob.glob(os.path.join(FHZ, 'Horizons_%s_*.xml' % b))) + sorted(glob.glob(os.path.join(FHZ, 'zDepend_Horizons_%s_*.xml' % b)))
    files[b] += sorted(glob.glob(os.path.join(FTX, 'Horizons_%s_*.xml' % b)))

rows = []           # (batch, kind, type, era)
texts = collections.Counter()
for b in UNIT:
    for p in files[b]:
        t = read(p)
        if os.path.normcase(os.path.dirname(p)) == os.path.normcase(FTX):
            texts[b] += len(re.findall(r'<TEXT>', t))
            continue
        for x in blocks(t, 'BuildingInfo'):
            ty = one(x, 'Type')
            tech = one(x, 'PrereqTech')
            if one(x, 'iMaxGlobalInstances') == '1':
                kind = 'World Wonder'
            elif one(x, 'iMaxPlayerInstances') == '1':
                kind = 'National Wonder'
            elif not tech or tech == 'NONE':
                kind = 'stage marker'
            else:
                kind = 'building'
            rows.append((b, kind, ty, ERA.get(tech, '')))
        for x in blocks(t, 'ProjectInfo'):
            rows.append((b, 'project', one(x, 'Type'), ERA.get(one(x, 'TechPrereq'), '')))
        for x in blocks(t, 'EventTriggerInfo'):
            rows.append((b, 'event trigger', one(x, 'Type'), ''))
        for x in blocks(t, 'EventInfo'):
            rows.append((b, 'event outcome', one(x, 'Type'), ''))
        for x in blocks(t, 'BuildingArtInfo'):
            rows.append((b, 'building art define', one(x, 'Type'), ''))
        for x in blocks(t, 'InterfaceArtInfo'):
            rows.append((b, 'interface art define', one(x, 'Type'), ''))

# pictures in final that belong to round 15 (the art tables name them)
pics = collections.Counter()
for d, kind in ((os.path.join(FA, 'art', 'Event_Images', 'Horizons'), 'event pictures'),
                (os.path.join(FA, 'art', 'Movies', 'Horizons'), 'splashes'),
                (os.path.join(FA, 'art', 'Interface', 'Screens', 'Horizons'), 'screen plates')):
    if os.path.isdir(d):
        pics[kind] = len([f for f in os.listdir(d) if 'hz_l' in f.lower() or kind == 'screen plates'])
own = set()
for b in UNIT:
    for p in (os.path.join(HZ, 'staging', b, '_work', 'art_%s.tsv' % b), os.path.join(HZ, 'staging', b, 'art_%s.tsv' % b)):
        if os.path.isfile(p):
            for l in io.open(p, encoding='utf-8-sig').read().splitlines()[1:]:
                if l.strip():
                    own.add(l.split('\t')[0].strip().lower())
btn = os.path.join(FA, 'art', 'Interface', 'Buttons', 'Horizons')
pics['buttons'] = len([f for f in os.listdir(btn) if f.lower()[:-4] in own]) if os.path.isdir(btn) else 0
evd = os.path.join(FA, 'art', 'Event_Images', 'Horizons')
pics['event pictures'] = len([f for f in os.listdir(evd) if f.lower()[:-4] in own]) if os.path.isdir(evd) else 0
mvd = os.path.join(FA, 'art', 'Movies', 'Horizons')
pics['splashes'] = len([f for f in os.listdir(mvd) if f.lower()[:-4] in own]) if os.path.isdir(mvd) else 0

py = []
for f in ('HzVoyages.py', 'HzVoyagesData.py', 'HzVoyagesScreen.py'):
    p = os.path.join(FA, 'Python', 'Contrib', f)
    if os.path.isfile(p):
        s = io.open(p, encoding='latin-1').read()
        py.append((f, os.path.getsize(p), s.count('\n')))

K = collections.Counter((r[1]) for r in rows)
out = ['# Round 15 "The Long Voyages" - the numbers (from HZ\\final, %s)' % time.strftime('%Y-%m-%d %H:%M'), '',
       'Counted by `content\\r15\\tools\\count_r15.py` from the assembled `final\\` of Stage B proper (the files an install '
       'copies): the module and text files of the eight batches of the unit (LV LO LT LH LW LK LS LP; LI is pictures only) and '
       'the round-15 technologies of `Horizons_TX_CIV4TechInfos.xml`. A World Wonder is a building with iMaxGlobalInstances 1, a '
       'National Wonder one with iMaxPlayerInstances 1; a stage marker is a building without technology and price (LK: the '
       'four stages of each star, set by the ledger, never built). The era of a building is the era of its technology.', '',
       '## By kind', '', '| Kind | Number |', '|---|---:|',
       '| Technologies (in final\'s TX module) | %d of %d planned |' % (len(in_final), len(R15T)),
       '| Buildings that can be built | %d |' % (K['World Wonder'] + K['National Wonder'] + K['building']),
       '| - World Wonders | %d |' % K['World Wonder'],
       '| - National Wonders | %d |' % K['National Wonder'],
       '| - ordinary buildings | %d |' % K['building'],
       '| Stage markers (12 stars x 4 stages) | %d |' % K['stage marker'],
       '| Projects | %d |' % K['project'],
       '| Event triggers (stories + the ledger\'s pulse) | %d |' % K['event trigger'],
       '| Event outcomes | %d |' % K['event outcome'],
       '| Art defines in the batches\' own files (LK stage markers + LO interface) | %d + %d |' % (K['building art define'], K['interface art define']),
       '| Text entries | %d |' % sum(texts.values()),
       '| Generated entries in the shared art-define files (final): buildings / splashes | %d / %d |' % (
           read(os.path.join(FHZ, 'Horizons_CIV4ArtDefines_Building.xml')).count('<Type>ART_DEF_BUILDING_HZ_LV_'),
           len(set(re.findall(r'<Type>(ART_DEF_MOVIE_HZ_LV_[A-Z0-9_]*)</Type>', read(os.path.join(FHZ, 'Horizons_CIV4ArtDefines_Movie.xml')))))),
       '| Pictures in final: buttons / event pictures / splashes / screen plates | %d / %d / %d / %d |' % (
           pics['buttons'], pics['event pictures'], pics['splashes'], pics['screen plates']),
       '| Python modules | %d (%s) |' % (len(py), ', '.join('%s %s bytes, %d lines' % (f, format(s, ','), n) for f, s, n in py)),
       '']
# eras
out += ['## By era (technologies, and the buildings / wonders / project by the era of their technology)', '',
        '| Era | Technologies | World Wonders | National Wonders | Buildings | Projects |', '|---|---:|---:|---:|---:|---:|']
tera = collections.Counter(ERA.get(t, '') for t in in_final)
bera = collections.Counter((r[3], r[1]) for r in rows)
tot = collections.Counter()
for e in ERAS:
    v = (tera[e], bera[(e, 'World Wonder')], bera[(e, 'National Wonder')], bera[(e, 'building')], bera[(e, 'project')])
    if any(v):
        out.append('| %s | %d | %d | %d | %d | %d |' % ((era_name(e),) + v))
        for i, x in enumerate(v):
            tot[i] += x
out.append('| **All** | %d | %d | %d | %d | %d |' % tuple(tot[i] for i in range(5)))
out.append('')
# per batch
out += ['## By batch', '', '| Batch | Files in final (module + text) | What | Text entries |', '|---|---:|---|---:|']
for b in UNIT:
    c = collections.Counter(r[1] for r in rows if r[0] == b)
    what = ', '.join('%d %s' % (n, k) for k, n in sorted(c.items(), key=lambda kv: -kv[1]))
    if b == 'LT':
        what = (what + '; ' if what else '') + '%d technologies (their texts; the techs live in the TX module)' % len(in_final)
    if b in ('LV', 'LO'):
        what = (what + '; ' if what else '') + ', '.join(f for f, s, n in py if (b == 'LO') == (f == 'HzVoyagesScreen.py'))
    out.append('| %s | %d | %s | %d |' % (b, len(files[b]), what or '-', texts[b]))
out.append('')
out += ['## The technologies', '', '| Technology | Era |', '|---|---|']
for t in R15T:
    out.append('| %s | %s |' % (t, era_name(ERA.get(t, '')) if t in tx else 'NOT IN final'))
out.append('')
out += ['## The buildings, wonders and the project', '', '| Batch | Kind | Type | Era |', '|---|---|---|---|']
for r in rows:
    if r[1] in ('World Wonder', 'National Wonder', 'building', 'project'):
        out.append('| %s | %s | %s | %s |' % (r[0], r[1], r[2], era_name(r[3])))
out.append('')
io.open(os.path.join(R15, 'COUNTS_R15.md'), 'w', encoding='utf-8', newline='\n').write('\n'.join(out))
print('\n'.join(out[:40]))
