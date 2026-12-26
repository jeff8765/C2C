# -*- coding: utf-8 -*-
"""Generates batch DX: the in-game guide to round 13 "Deep Time" (Civilopedia, Concepts: "Deep Time - the Ice Age and the
thaw", "Deep Time - the long seasons") and its loading-screen hints - on the model of round 12's tools/gen_kx.py
(tools agent, 2026-12-05; tools/R13_TOOLS.md section G).

    python tools/gen_dx.py            (no arguments; tools/assemble.py runs it when round-13 Act I or II is assembled)

Reads AT RUN TIME (no number of the climate is typed into this script; run it again after any of these changes):
    staging/DT/Python/Contrib/HzDeepTimeData.py   the calendar (STATES: column, dials), NAME, MODEL, FORECAST / SPAN /
                                                  WINTER / SHORT and their caps, DROWNED_LAND_MIN, ASK_AFTER, the overlay
                                                  colours and KIND_WORDS, STORIES (counted per act)
    staging/DT  XML: TERRAIN_HZ_SHELF (yields, movement, bFound) and the texts (shelf name, the three answers' help)
    staging/FD, staging/YA  BuildingInfos (gate markers, technology, world / national) and their texts
    HZ/mapfix/v4/C2C_Sol.py (tools/hz_r13.map_source)  the option "World age" and its values, MIN_START_AREA
    content/r11/names_existing_r11.tsv            display names of live Types (technologies, Plains)
and writes
    staging/DX/Modules/Horizons/Horizons_DX_CIV4NewConceptInfos.xml   two pages (CONCEPT_HZ_DEEPTIME_ICE_AGE / _SEASONS)
    staging/DX/Modules/Horizons/Horizons_DX_CIV4Hints.xml              8 hints
    staging/DX/XML/GameText/Modules/Horizons/Horizons_DX_CIV4GameText.xml, staging/DX/notes_DX.md, staging/DX/art_DX.tsv
Every sentence follows content/r13/DECISIONS_R13.md (21-26 override earlier ones). A value that cannot be read stops the
run (nothing is left out silently). ASCII only, no percent sign. Act III: one sentence ("not part of this version").
"""
import csv, io, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hz_r13           # noqa: E402

HZ = os.path.dirname(HERE)
STAGING = os.environ.get('HZ_STAGING') or os.path.join(HZ, 'staging')
DX = os.path.join(STAGING, 'DX')
OUT_M = os.path.join(DX, 'Modules', 'Horizons')
OUT_T = os.path.join(DX, 'XML', 'GameText', 'Modules', 'Horizons')
PAGE_LIMIT = 8000
P, NL, BU = '[PARAGRAPH:2]', '[NEWLINE]', '[ICON_BULLET]'


def die(msg):
    raise SystemExit('gen_dx: ' + msg)


def blank(s):
    return re.sub(r'<!--.*?-->', '', s, flags=re.S)


def read(p):
    if not os.path.isfile(p):
        die('missing ' + os.path.relpath(p, HZ))
    return io.open(p, encoding='utf-8', errors='replace').read()


# ------------------------------------------------------------------------------------------------ sources
D = {}
_dp = os.path.join(STAGING, 'DT', 'Python', 'Contrib', 'HzDeepTimeData.py')
exec(compile(read(_dp), _dp, 'exec'), D)
for k in ('STATES', 'NAME', 'MODEL', 'FORECAST', 'FORECAST_MAX', 'SPAN', 'SPAN_MAX', 'WINTER', 'WINTER_MAX', 'SHORT',
          'SHORT_MAX', 'SHORT_REST', 'DROWNED_LAND_MIN', 'ASK_AFTER', 'OVERLAY_COLORS', 'KIND_WORDS', 'STORIES', 'ANSWERS'):
    if k not in D:
        die('HzDeepTimeData.py has no %s' % k)
STATE = dict((s[0], dict(zip(('id', 'act', 'kind', 'col', 'cold', 'sea', 'green', 'rows', 'dry', 'epoch'), s))) for s in D['STATES'])

TEXT = {}
for b in ('DT', 'FD', 'YA'):
    d = os.path.join(STAGING, b, 'XML', 'GameText', 'Modules', 'Horizons')
    for f in sorted(os.listdir(d)) if os.path.isdir(d) else []:
        for k, e in re.findall(r'<Tag>([^<]+)</Tag>\s*<English>(.*?)</English>', blank(read(os.path.join(d, f))), re.S):
            TEXT[k.strip()] = e.strip()


def txt(key):
    if key not in TEXT:
        die('text %s is staged by no round-13 batch' % key)
    return TEXT[key]


NAMES = {}
with io.open(os.path.join(HZ, 'content', 'r11', 'names_existing_r11.tsv'), encoding='utf-8') as f:
    for r in csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE):
        NAMES.setdefault(r['type'], r['name'])


def tech_name(t):
    if 'TXT_KEY_' + t in TEXT:
        return TEXT['TXT_KEY_' + t]
    if t in NAMES:
        return NAMES[t]
    die('no display name for %s' % t)


def tag(e, n):
    m = re.search(r'<%s>([^<]*)</%s>' % (n, n), e)
    return m.group(1).strip() if m else None


def buildings(b):
    p = os.path.join(STAGING, b, 'Modules', 'Horizons', 'Horizons_%s_CIV4BuildingInfos.xml' % b)
    out = []
    for e in re.findall(r'<BuildingInfo>.*?</BuildingInfo>', blank(read(p)), re.S):
        t = tag(e, 'Type')
        orb = re.search(r'<PrereqOrBuildings>(.*?)</PrereqOrBuildings>', e, re.S)
        ors = re.findall(r'BUILDING_HZ_MARK_[A-Z0-9_]+', orb.group(1)) if orb else []
        alls = [m for m in re.findall(r'BUILDING_HZ_MARK_[A-Z0-9_]+', e) if m not in ors]
        kind = 'world' if tag(e, 'iMaxGlobalInstances') == '1' else ('national' if tag(e, 'iMaxPlayerInstances') == '1' else 'building')
        out.append(dict(type=t, name=txt(tag(e, 'Description')), tech=tag(e, 'PrereqTech'), kind=kind, all=alls, ors=ors))
    if not out:
        die('no BuildingInfo staged in %s' % b)
    return out


FD_B, YA_B = buildings('FD'), buildings('YA')

terr = blank(read(os.path.join(STAGING, 'DT', 'Modules', 'Horizons', 'Horizons_DT_CIV4TerrainInfos.xml')))
m = re.search(r'<Yields>(.*?)</Yields>', terr, re.S)
SHELF_YIELD = [int(x) for x in re.findall(r'<iYield>(-?\d+)</iYield>', m.group(1))] if m else None
SHELF_YIELD = (SHELF_YIELD + [0, 0, 0])[:3] if SHELF_YIELD else None      # omitted yields are 0 (food, production, commerce)
SHELF_MOVE = tag(terr, 'iMovement')
if not SHELF_YIELD or len(SHELF_YIELD) != 3 or SHELF_MOVE is None or tag(terr, 'bFound') != '0':
    die('TERRAIN_HZ_SHELF: yields / movement / bFound 0 not as expected in staging/DT')
SHELF_NAME = txt('TXT_KEY_TERRAIN_HZ_SHELF')

ms = read(hz_r13.map_source())
m = re.search(r'return unicode\("([^"]+)"\)\s*\n\s*return unicode\("Earth size', ms)
OPT_NAME = m.group(1) if m else die('map script: no option name of option 1')
m = re.search(r'if iOption == 1:\s*\n\s*names = (\{[^}]*\})', ms)
OPT_VALUES = eval(m.group(1)) if m else die('map script: no values of option 1')
m = re.search(r'^MIN_START_AREA = (\d+)', ms, re.M)
MIN_START_AREA = int(m.group(1)) if m else die('map script: no MIN_START_AREA')
m = re.search(r'def getCustomMapOptionDefault\(argsList\):\s*\n\s*return (\d+)', ms)
OPT_DEFAULT = int(m.group(1)) if m else die('map script: no option default')


# ------------------------------------------------------------------------------------------------ words
def L(t, label):
    return '[LINK=%s]%s[\\LINK]' % (t, label)


def B(s):
    return '[BOLD]%s[\\BOLD]' % s


def dial(v):
    return '%.2f' % (v / 1000.0)


def scaled(v, cap):
    return '%d turns at Normal speed (scaled with the game speed, at most %d)' % (v, cap)


def rows_words(r):
    if r == 0:
        return 'cold at the baseline'
    return '%s by %d plot row%s (the ice, the tundra and the tree line move %s)' % (
        'colder' if r > 0 else 'warmer', abs(r), '' if abs(r) == 1 else 's', 'toward the equator' if r > 0 else 'toward the poles')


def dry_words(d):
    if d == 0:
        return 'the deserts at the baseline'
    return 'the deserts %d step%s wider' % (d, '' if d == 1 else 's')


def stories(act):
    return sum(1 for v in D['STORIES'].values() if STATE.get(v[0], {}).get('act') == act)


COLOR_WORD = {'COLOR_BLUE': 'blue', 'COLOR_WHITE': 'white', 'COLOR_GREEN': 'green', 'COLOR_YELLOW': 'yellow', 'COLOR_CYAN': 'cyan',
              'COLOR_MAGENTA': 'magenta'}     # patch 13.1: freeze / sea ice forming (HzDeepTimeData OVERLAY_COLORS)
# decision 30: the held plots (doorsteps, land roads) have a colour but no KIND_WORDS entry - DT's overlay text says
# "cyan is kept dry for a city"
EXTRA_KIND = {'held': 'kept dry for a city (its doorstep or land road)'}


def overlay_key():
    by = {}
    for k, c in sorted(D['OVERLAY_COLORS'].items()):
        if not c:
            continue
        if c not in COLOR_WORD:
            die('overlay colour %s has no word' % c)
        by.setdefault(c, []).append(D['KIND_WORDS'].get(k) or EXTRA_KIND.get(k) or die('KIND_WORDS has no %s' % k))
    order = [c for c in ('COLOR_BLUE', 'COLOR_WHITE', 'COLOR_MAGENTA', 'COLOR_GREEN', 'COLOR_YELLOW', 'COLOR_CYAN') if c in by]
    return [B(COLOR_WORD[c]) + ': ' + ', '.join(by[c]) for c in order]


def bld_line(x, gate_words=''):
    return '%s%s (%s; %s)%s' % (BU, L(x['type'], x['name']), {'world': 'World Wonder', 'national': 'National Wonder',
                                                               'building': 'building'}[x['kind']],
                               'needs ' + tech_name(x['tech']) if x['tech'] else 'no technology', gate_words) + NL


ACT1 = [s for s in D['STATES'] if s[1] == 1]
ACT2 = [s for s in D['STATES'] if s[1] == 2]
ANS = dict((a.upper(), a) for a in D['ANSWERS'])
if sorted(ANS) != ['GENTLE', 'LIVING', 'STILL']:
    die('ANSWERS is not Living / Gentle / Still')

# ------------------------------------------------------------------------------------------------ page 1
p1 = []
p1.append('Round 13 of the Horizons pack lets the world itself change. A new game on the Sol map can begin in an Ice Age '
          'and thaw as history advances; afterwards, in every game, the long seasons of the Holocene follow (see '
          + L('CONCEPT_HZ_DEEPTIME_SEASONS', 'Deep Time - the long seasons') + '). Every change of the land is forecast '
          'several turns ahead, and city plots never change.' + P)
p1.append(B('The map option') + NL + 'The Sol map script has the option %s: %s (the default) or %s. It must be chosen '
          'when the game is set up, because it decides how the map is made. Only the Sol map has it; other maps begin in '
          "today's world. A game set up before this round counts as %s." % (
              B(OPT_NAME), B(OPT_VALUES[OPT_DEFAULT]), B([v for k, v in sorted(OPT_VALUES.items()) if k != OPT_DEFAULT][0]),
              [v for k, v in sorted(OPT_VALUES.items()) if k != OPT_DEFAULT][0].split(' (')[0]) + P)
p1.append(B(L(hz_r13.SHELF_TERRAIN, SHELF_NAME)) + NL + 'In an Ice Age so much water lies frozen in the ice sheets that '
          'the sea stands far lower, and the shallow shelves around the continents are dry land. The new terrain %s marks '
          'that land, and its name is the warning: a shelf is sea floor, and the sea will come back. It yields %d food, '
          '%d production and %d commerce, movement cost %s. It is always flat and carries no resource. No city can be '
          'founded on it, but a city beside it may work it; most improvements cannot be built on it (only on fresh water '
          '- by a river mouth or a lake - can farms and cottages stand there, and they are lost when the plot drowns).'
          % (SHELF_NAME, SHELF_YIELD[0], SHELF_YIELD[1], SHELF_YIELD[2], SHELF_MOVE) + P)
p1.append(B('Three guarantees: no city is ever cut off by the sea') + NL +
          BU + B('Starts are chosen as if the sea had already risen.') + ' A starting plot must be a good start with every '
          '%s plot counted as water, and the land it stands on must still be at least %d plots large after the thaw.'
          % (SHELF_NAME, MIN_START_AREA) + NL +
          BU + B('No city on %s.' % SHELF_NAME) + ' Neither you nor the computer players can found one there.' + NL +
          BU + B('A city holds its doorstep.') + ' The eight plots around any city - yours, a rival\'s or a barbarian '
          'one - never drown and never turn into water. A razed city no longer holds them. When the Ice Age ends, every '
          '%s still dry becomes %s for good: settled shore is kept.' % (SHELF_NAME, NAMES.get('TERRAIN_PLAINS') or
                                                                         die('no name for TERRAIN_PLAINS')) + NL +
          'What a city can still lose: %s plots in its outer rings, which become coast it can work. Before a drowning, '
          'the forecast tells you how many plots within reach of your cities the sea will take, with how many of your '
          'improvements and routes.' % SHELF_NAME + P)
rows = []
for s in ACT1:
    st = STATE[s[0]]
    when = 'at the start' if st['col'] == 0 else 'when any major civilization first learns a technology of column %d or later' % st['col']
    rows.append('%s%s - %s. Cold %s, shelf still dry %s%s. Real model: %s.' % (
        BU, B(D['NAME'][s[0]]), when, dial(st['cold']), dial(st['sea']), ', the deserts green' if st['green'] else '',
        D['MODEL'][s[0]]) + NL)
p1.append(B('The thaw: states T0 to T5') + NL + 'Cold runs from 1 (the glacial maximum) to 0 (the baseline: the Holocene '
          'map); the share of the shelf still dry only ever falls. Cold may come back (%s), the sea never does.'
          % ', '.join(D['NAME'][b[0]] for a, b in zip(ACT1, ACT1[1:]) if b[4] > a[4]) + NL + ''.join(rows) +
          'An Ice Age world always thaws, whatever the climate answer of the game. A state does not snap into place: it '
          'plays out over several turns (at least %s), nearest the new margin first; a drowning that cuts a land bridge '
          'or opens a strait waits for the state\'s last turn.' % scaled(D['SPAN'], D['SPAN_MAX']) + P)
p1.append(B('Forecast, World page and overlay') + NL + 'Every state is announced %s before it begins, and again when it '
          'begins. The World page of the History screen shows the climate now, the next forecast and what the climate '
          'has done so far. Alt+Ctrl+F colours the plots the coming or running change will touch:' % scaled(D['FORECAST'], D['FORECAST_MAX'])
          + NL + ''.join(BU + x + NL for x in overlay_key()) + P)
iw = [x for x in FD_B if hz_r13.ICE_AGE_MARKER in x['all']]
dl = [x for x in iw if 'BUILDING_HZ_MARK_DROWNED_LAND' in x['all']]
if len(iw) != len(FD_B):
    die('an FD building is not gated on the Ice Age marker')
p1.append(B('The wonders of the Ice Age world') + NL + 'These can be built only in a game that began in an Ice Age (every '
          'city of such a game carries the hidden Ice Age marker); in a game that began in today\'s world they never '
          'appear. %d stories of the thaw come with them.' % stories(1) + NL +
          ''.join(bld_line(x, '; also needs the land you lost to the sea: a player who has lost at least %d of their own '
                              '%s plots' % (D['DROWNED_LAND_MIN'], SHELF_NAME) if x in dl else '') for x in iw))
PAGES = [('ICE_AGE', 'Deep Time - the Ice Age and the thaw', ''.join(p1))]

# ------------------------------------------------------------------------------------------------ page 2
p2 = []
p2.append('After the thaw - or from the start in a game that began in today\'s world, or in a running game - the climate '
          'keeps moving as it did in the real history of the Holocene: dry ages, warm ages, cold ages and volcanic '
          'winters. Each is forecast and comes with its stories; most open wonders of their own.' + P)
p2.append(B('The question: %s, %s or %s' % (ANS['LIVING'], ANS['GENTLE'], ANS['STILL'])) + NL + 'Once per game, from %d turns '
          'after the climate begins to be recorded on, you are asked how alive the world should be. Until you answer, the game '
          'counts as %s; a game without a human player is %s.' % (D['ASK_AFTER'], ANS['LIVING'], ANS['LIVING']) + NL +
          ''.join('%s%s: %s%s' % (BU, B(txt('TXT_KEY_EVENT_HZ_DT_%s' % k).split(':')[0]), txt('TXT_KEY_EVENT_HZ_DT_%s_HELP' % k), NL)
                  for k in ('LIVING', 'GENTLE', 'STILL')) +
          'Under %s and %s the core game\'s old global warming event, which struck without warning, is switched off; under '
          '%s it is as it always was. The late game\'s own warming is not part of this version.' % (ANS['LIVING'], ANS['GENTLE'], ANS['STILL']) + P)
rows = []
for s in ACT2:
    st = STATE[s[0]]
    if st['kind'] == 'winter':
        what = 'a volcanic winter: %s for %s, then the epoch\'s climate comes back' % (
            rows_words(st['rows']).split(' (')[0], scaled(D['WINTER'], D['WINTER_MAX']))
    elif st['kind'] == 'phase':
        what = 'the deepest phase of the epoch before: %s' % rows_words(st['rows'])
    else:
        bits = [rows_words(st['rows']), dry_words(st['dry'])]
        if s[0] == 'L1':
            bits = ['the green deserts of the late thaw dry out (on a map that never was green, nothing changes on the map)']
        what = '; '.join(bits)
        if st['kind'] == 'short':
            rest = STATE[D['SHORT_REST'][s[0]]]
            what += ' - for %s only, then back to %s' % (scaled(D['SHORT'], D['SHORT_MAX']), dry_words(rest['dry']))
    rows.append('%s%s (column %d): %s. Real model: %s.%s' % (BU, B(D['NAME'][s[0]]), st['col'], what, D['MODEL'][s[0]], NL))
p2.append(B('The epochs and the winters') + NL + 'Each begins when any major civilization first learns a technology of its '
          'column or later, after a forecast. Cold and dry are counted against the baseline of the world; a drying plot '
          'beside a river turns to flood plains where it can. The land changes only under %s; under %s the epochs come '
          'with their forecasts, stories and wonders but the land stays as it is.' % (ANS['LIVING'], ANS['GENTLE']) + NL + ''.join(rows) +
          'A winter is a brief shock: its frost bites part of the margin and then eases. If the climate is first recorded '
          'in a running game, the epoch it is in counts as the baseline and the later ones change the map from there.' + P)
p2.append(B('Worked land holds') + NL + 'In the long seasons a plot changes only if it has no improvement and is not a city '
          'plot: people tend their land, the wild shifts. Improve the land you want to keep as it is: in the long seasons '
          'the climate never removes an improvement.' + P)
seen = [x for x in YA_B if x['all'] and all(m.startswith('BUILDING_HZ_MARK_SEEN_') for m in x['all']) and not x['ors']]
only = [x for x in YA_B if x not in seen]
if len(only) != 2 or any(x['kind'] != 'building' for x in only):
    die('YA: expected two only-while buildings, found %s' % [x['type'] for x in only])


def ep_name(marker):
    return D['NAME'][marker.split('_MARK_')[1].split('_', 1)[1]]


p2.append(B('Epoch wonders') + NL + 'Each can be built from its epoch on: once the epoch or winter has begun it stays '
          'available, because it happened. Under %s no new epoch begins, so the wonders of the epochs still ahead are '
          'never offered. %d stories of the epochs and winters come with them.' % (ANS['STILL'], stories(2)) + NL +
          ''.join(bld_line(x, '; from ' + ', '.join(ep_name(m) for m in x['all']) + ' on') for x in seen) + NL +
          B('Only while it lasts') + NL + 'Two ordinary buildings can be built only while their epoch lasts; when it ends, '
          'unfinished work on them stops.' + NL +
          ''.join(bld_line(x, '; only during ' + ' or '.join(ep_name(m) for m in (x['ors'] or x['all']))) for x in only))
PAGES.append(('SEASONS', 'Deep Time - the long seasons', ''.join(p2)))

# ------------------------------------------------------------------------------------------------ hints
HINTS = [
    'Deep Time. On the Sol map the option %s decides whether the world begins in an Ice Age. Every change of the land '
    'is forecast, and the Alt+Ctrl+F overlay shows where it will fall.' % OPT_NAME,
    '%s is land the sea has given up for a while. No city can be founded on it, and the sea will come back for it.' % SHELF_NAME,
    'No city is cut off by the rising sea. The eight plots around every city never drown, and when the Ice Age ends the '
    'shore still dry becomes %s for good.' % NAMES['TERRAIN_PLAINS'],
    'The thaw plays out over several turns. Before a drowning the forecast tells you how many plots within reach of your '
    'cities, and how many of your improvements and routes, the sea will take.',
    'Worked land holds. In the long seasons the climate changes only plots without an improvement. Improve the land you '
    'want to keep.',
    'Living, Gentle or Still - the climate question is asked once per game. Gentle keeps the forecasts, stories and epoch '
    'wonders but leaves the land as it is after the thaw.',
    'Epoch wonders can be built from their epoch on. The %s and the %s can be built only while their epoch lasts.'
    % tuple(x['name'] for x in only),
    'The History screen has a World page with the climate now, the next forecast, and what the climate has done to the land.',
]


# ------------------------------------------------------------------------------------------------ writing
def clean(s, desc=False):
    if '%' in s:
        die('percent sign in guide text: %r' % s[max(0, s.index('%') - 40):s.index('%') + 20])
    s = s.replace('&', 'and').replace('<', '(').replace('>', ')')
    if desc and ':' in s:
        die('colon in a Description (decision 34 c: Civ4 cuts it there, getObjectText forms): %r' % s)
    bad = [ch for ch in s if ord(ch) > 127]
    if bad:
        die('non-ASCII character %r in guide text' % bad[0])
    return s


def write(path, lines):
    data = '\n'.join(lines)
    data.encode('ascii')
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if os.path.isfile(path) and io.open(path, encoding='ascii', newline='').read() == data:
        print('unchanged', os.path.relpath(path, HZ))
        return
    with io.open(path + '.tmp', 'w', encoding='ascii', newline='\n') as f:
        f.write(data)
    os.replace(path + '.tmp', path)
    print('wrote', os.path.relpath(path, HZ))


def main():
    for k, t, body in PAGES:
        if len(body) > PAGE_LIMIT:
            die('page %s is %d characters (limit %d)' % (k, len(body), PAGE_LIMIT))
    c = ['<?xml version="1.0"?>',
         '<!-- Horizons module, batch DX: player guide to round 13 "Deep Time" (Civilopedia, Concepts). Generated by tools/gen_dx.py -->',
         '<Civ4NewConceptInfos xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:noNamespaceSchemaLocation="..\\..\\Xml\\Schema\\Caveman2Cosmos.xsd">',
         '\t<NewConceptInfos>']
    t = ["<?xml version='1.0' encoding='UTF-8'?>",
         '<!-- Horizons module, batch DX: texts of the round-13 guide pages and hints. Generated by tools/gen_dx.py -->',
         '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for key, title, body in PAGES:
        k = 'DEEPTIME_' + key
        c += ['\t\t<NewConceptInfo>', '\t\t\t<Type>CONCEPT_HZ_%s</Type>' % k, '\t\t\t<Description>TXT_KEY_CONCEPT_HZ_%s</Description>' % k,
              '\t\t\t<Civilopedia>TXT_KEY_CONCEPT_HZ_%s_PEDIA</Civilopedia>' % k, '\t\t</NewConceptInfo>']
        t += ['\t<TEXT>', '\t\t<Tag>TXT_KEY_CONCEPT_HZ_%s</Tag>' % k, '\t\t<English>%s</English>' % clean(title, desc=True), '\t</TEXT>',
              '\t<TEXT>', '\t\t<Tag>TXT_KEY_CONCEPT_HZ_%s_PEDIA</Tag>' % k, '\t\t<English>%s</English>' % clean(body), '\t</TEXT>']
    c += ['\t</NewConceptInfos>', '</Civ4NewConceptInfos>', '']
    h = ['<?xml version="1.0"?>', '<!-- Horizons module, batch DX: loading-screen hints of round 13 "Deep Time". Generated by tools/gen_dx.py -->',
         '<Civ4Hints xmlns="x-schema:../../XML/Schema/C2C_CIV4GameInfoSchema.xml">', '\t<HintInfos>']
    for i, s in enumerate(HINTS, 1):
        h += ['\t\t<HintInfo>', '\t\t\t<Description>TXT_KEY_HZ_DEEPTIME_HINT_%d</Description>' % i, '\t\t</HintInfo>']
        t += ['\t<TEXT>', '\t\t<Tag>TXT_KEY_HZ_DEEPTIME_HINT_%d</Tag>' % i, '\t\t<English>%s</English>' % clean(s, desc=True), '\t</TEXT>']
    h += ['\t</HintInfos>', '</Civ4Hints>', '']
    t += ['</Civ4GameText>', '']
    write(os.path.join(OUT_M, 'Horizons_DX_CIV4NewConceptInfos.xml'), c)
    write(os.path.join(OUT_M, 'Horizons_DX_CIV4Hints.xml'), h)
    write(os.path.join(OUT_T, 'Horizons_DX_CIV4GameText.xml'), t)
    notes = ['# Batch DX - the guide to round 13 "Deep Time" (generated by tools/gen_dx.py; do not edit by hand)', '',
             'Two pages under Concepts and %d loading-screen hints. Read at run time from staging/DT (HzDeepTimeData.py, '
             'the shelf terrain, the answers), staging/FD and staging/YA (buildings), the map script %s and the live names; '
             'run `python tools/gen_dx.py` again after any of them changes (assemble.py does).'
             % (len(HINTS), os.path.relpath(hz_r13.map_source(), HZ).replace('\\', '/')),
             '', '| page | Type | characters |', '|---|---|---|']
    notes += ['| %s | CONCEPT_HZ_DEEPTIME_%s | %s |' % (tt, k, '{:,}'.format(len(body))) for k, tt, body in PAGES]
    write(os.path.join(DX, 'notes_DX.md'), notes + [''])
    write(os.path.join(DX, 'art_DX.tsv'), ['id\tkind\tsubject\tbrief', ''])
    print('%d pages, %d hints' % (len(PAGES), len(HINTS)))


if __name__ == '__main__':
    main()
