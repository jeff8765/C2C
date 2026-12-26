# -*- coding: utf-8 -*-
"""Generates batch KX: the in-game guide to round 12 "Worldwright" (Civilopedia, Concepts, "Worldwright 1" ...
"Worldwright n") and its loading-screen hints - on the model of round 11's tools/gen_kz.py (r12-tools, 2026-12-01).

    python tools/gen_kx.py            (no arguments; tools/assemble.py runs it when round-12 Act I is assembled)

Reads AT RUN TIME (nothing is copied into this script; run it again after any batch changes - assemble does):
    content/r12/BATCHES_R12.tsv (tools/hz_r12.py), content/r12/TECH_PLAN_R12.tsv (tools/r12_as_r11.py: columns, eras)
    staging/KA, KB, KS, KT, KE, KP, JK: module XML, GameText, hints_<B>.json if any
    staging/KP/Python/Contrib/HzWorldwrightData.py   the works, the markers and their thresholds, the live wonders that
                                                     count as works, the Sol stages (needs, pace)
    content/r11/names_existing_r11.tsv               display names of live Types (projects, wonders, technologies)
and writes
    staging/KX/Modules/Horizons/Horizons_KX_CIV4NewConceptInfos.xml   the pages:
        the round (overview, index); the works (the eight builds with their full rules; the six placeholder works have
        no pedia entry of their own, so their full texts stand here); canals and the two units; the great works of the
        land (wonders, the markers each needs, live wonders that count); the markers (what earns each); the Earthworks
        thread (technologies in column order); new worlds (stages, projects, pace, hand builds); the History screen and
        its key; settings (the two caps and where to change them, the automation default and where to switch it on)
    staging/KX/Modules/Horizons/Horizons_KX_CIV4Hints.xml              12-15 hints (the batches' hints_<B>.json first)
    staging/KX/XML/GameText/Modules/Horizons/Horizons_KX_CIV4GameText.xml, staging/KX/notes_KX.md, staging/KX/art_KX.tsv
A name, a text or a Type that cannot be resolved stops the run (nothing is left out silently).
"""
import collections, io, json, os, re, sys
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hz_r12           # noqa: E402
import r12_as_r11       # noqa: E402,F401  (hz_r11 now knows round 12's plan)
import hz_r11           # noqa: E402

HZ = os.path.dirname(HERE)
STAGING = os.environ.get('HZ_STAGING') or os.path.join(HZ, 'staging')
KX = os.path.join(STAGING, 'KX')
OUT_M = os.path.join(KX, 'Modules', 'Horizons')
OUT_T = os.path.join(KX, 'XML', 'GameText', 'Modules', 'Horizons')
PAGE_LIMIT = 8000
TITLE = 'Worldwright'
P, NL, BU = '[PARAGRAPH:2]', '[NEWLINE]', '[ICON_BULLET]'
COUNTER = {'CH': ('river edge dug', 'river edges dug'), 'CN': ('canal tile', 'canal tiles'),
           'RC': ('plot reclaimed from the water', 'plots reclaimed from the water'),
           'RS': ('reservoir flooded', 'reservoirs flooded'), 'LV': ('hill plot levelled', 'hill plots levelled')}


def die(msg):
    raise SystemExit('gen_kx: ' + msg)


def rel(p):
    return os.path.relpath(p, HZ)


def parse(path):
    try:
        return etree.parse(path, etree.XMLParser(remove_comments=True, recover=True)).getroot()
    except Exception as e:
        die('cannot read %s (%s) - its generator may be writing it: run again' % (rel(path), e))


def ln(el):
    return el.tag.rsplit('}', 1)[-1] if isinstance(el.tag, str) else None


def kidtxt(el, name):
    for c in el:
        if ln(c) == name:
            return (c.text or '').strip()
    return ''


# ------------------------------------------------------------------------------------------------ what the round holds
BATCHES = [b for b in hz_r12.CODES if b not in hz_r12.DROPPED and b != 'KX' and os.path.isdir(os.path.join(STAGING, b))]
TEXT = {}
for b in BATCHES:
    for base, dirs, files in os.walk(os.path.join(STAGING, b, 'XML')):
        for f in sorted(files):
            if f.lower().endswith('.xml') and 'gametext' in f.lower():
                for t in parse(os.path.join(base, f)).iter():
                    if ln(t) == 'TEXT':
                        en = [c for c in t if ln(c) == 'English']
                        if kidtxt(t, 'Tag') and en:
                            TEXT[kidtxt(t, 'Tag')] = ''.join(en[0].itertext()).strip()
ITEMS = collections.OrderedDict()      # Type -> (batch, info kind, element)
for b in BATCHES:
    d = os.path.join(STAGING, b, 'Modules', 'Horizons')
    for f in sorted(os.listdir(d)) if os.path.isdir(d) else []:
        if not f.lower().endswith('.xml') or f.lower().startswith('zdepend') or 'artdefines' in f.lower():
            continue
        root = parse(os.path.join(d, f))
        for lst in root:
            for el in lst:
                if isinstance(el.tag, str) and kidtxt(el, 'Type'):
                    ITEMS.setdefault(kidtxt(el, 'Type'), (b, ln(el), el))
NAMES = {}
for r in hz_r11.read_tsv(hz_r11.NAMES) or []:
    t, nm = (r.get('type') or '').strip(), (r.get('name') or '').strip()
    if t and nm and r.get('dead') != 'not-loaded':
        NAMES.setdefault(t, nm)
TECHS, TSRC = hz_r11.load_tech_plan()
DATA = {}
_dp = os.path.join(STAGING, 'KP', 'Python', 'Contrib', 'HzWorldwrightData.py')
if not os.path.isfile(_dp):
    die('%s is missing (batch KP)' % rel(_dp))
exec(compile(io.open(_dp, encoding='latin-1').read(), _dp, 'exec'), DATA)


def txt(key, what):
    if key in TEXT:
        return TEXT[key]
    die('text %s (%s) is defined by no staged round-12 batch' % (key, what))


def name(t):
    if t in ITEMS:
        return txt(kidtxt(ITEMS[t][2], 'Description'), t)
    if t in TECHS:
        return TEXT.get('TXT_KEY_' + t) or TECHS[t]['name']
    if t in NAMES:
        return NAMES[t]
    die('no display name for %s' % t)


def plain(s):
    return re.sub(r'\[[A-Z_]+(?:=[^\]]*)?\]|\[\\[A-Z]+\]', '', s or '').strip()


def first_sentence(key):
    s = plain(TEXT.get(key, ''))
    m = re.match(r'(.+?[.!?])(\s|$)', s)
    s = m.group(1) if m else s
    return s if len(s) <= 240 else s[:237].rsplit(' ', 1)[0] + ' ...'


def L(t, label=None):
    return '[LINK=%s]%s[\\LINK]' % (t, name(t) if label is None else label)


def B(s):
    return '[BOLD]%s[\\BOLD]' % s


def col(t):
    return TECHS[t]['x'] if t in TECHS else None


def tech_bit(t):
    if not t or t == 'NONE':
        return ''
    c = col(t)
    return '%s%s' % (L(t), (' (column %d)' % c) if c else '')


def of(batch, kind):
    return [t for t, (b, k, el) in ITEMS.items() if b == batch and k == kind]


# ------------------------------------------------------------------------------------------------ pages
PAGES = []


def page(key, title, intro, rows):
    chunks, cur = [], intro
    for r in rows:
        if len(cur) + len(r) > PAGE_LIMIT and cur.strip():
            chunks.append(cur)
            cur = ''
        if len(r) > PAGE_LIMIT:
            die('page %s: one row is longer than the page limit' % key)
        cur += r
    chunks.append(cur)
    for i, body in enumerate(chunks):
        PAGES.append([key if i == 0 else '%s_%d' % (key, i + 1),
                      title if len(chunks) == 1 else '%s (%d of %d)' % (title, i + 1, len(chunks)), body])


def ref(key):
    return '[LINK=CONCEPT_HZ_WORLDWRIGHT_%s]{{N:%s}}[\\LINK]' % (key, key)


# ---- 1. the works on Earth (KA's eight builds; the six placeholders' texts in full)
WORKS = [w for w in DATA['WORKS'] if w[0] in ITEMS and ITEMS[w[0]][0] == 'KA']
if len(WORKS) != 8:
    die('expected the eight works of KA in HzWorldwrightData.WORKS, found %d' % len(WORKS))
rows = []
for bt, counter, method, terrain, canal, off in WORKS:
    el = ITEMS[bt][2]
    imp = kidtxt(el, 'ImprovementType')
    bits = [tech_bit(kidtxt(el, 'PrereqTech')), '%s work time' % kidtxt(el, 'iTime')]
    if kidtxt(el, 'iCost') not in ('', '0'):
        bits.append('%s gold' % kidtxt(el, 'iCost'))
    row = P + B(name(bt)) + ' (' + ', '.join(x for x in bits if x) + ')' + NL + txt(bt.replace('BUILD_', 'TXT_KEY_BUILD_') + '_HELP', bt)
    if imp and imp in ITEMS and imp not in [w[4] for w in WORKS]:
        ie = ITEMS[imp][2]
        if kidtxt(ie, 'bGraphicalOnly') == '1':         # a placeholder: no pedia entry of its own - its text here
            row += NL + txt(kidtxt(ie, 'Civilopedia'), imp)
    rows.append(row)
page('WORKS', 'The works on Earth', 'Eight new builds change the map itself. Each line names the technology that '
     'allows it, its work time and its gold cost; then its rules as the game states them.', rows)

# ---- 2. canals and the two units
rows = []
for t in [w[4] for w in WORKS if w[4]]:
    if t in ITEMS:
        rows.append(NL + BU + ' ' + B(L(t)) + ': ' + first_sentence(kidtxt(ITEMS[t][2], 'Civilopedia')))
for t in of('KA', 'UnitInfo'):
    el = ITEMS[t][2]
    rows.append(NL + BU + ' ' + B(L(t)) + ' (' + tech_bit(kidtxt(el, 'PrereqTech')) + '): ' +
                plain(txt(kidtxt(el, 'Help'), t)))
page('CANALS', 'Canals and the new workers', 'The canals are the only new tile improvements that stay on the map; ships '
     'pass through them. Two new units carry the works on water.', rows)

# ---- 3. the great works of the land (KB)
MARK = dict((m[1], m) for m in DATA['MARKERS'])
wonders = [t for t in of('KB', 'BuildingInfo') if not t.startswith('BUILDING_HZ_MARK_')]
rows = []
for kind_word, test in (('World Wonders', lambda el: kidtxt(el, 'iMaxGlobalInstances') == '1'),
                        ('National Wonders', lambda el: kidtxt(el, 'iMaxGlobalInstances') != '1')):
    ws = sorted([t for t in wonders if test(ITEMS[t][2])], key=lambda t: (col(kidtxt(ITEMS[t][2], 'PrereqTech')) or 999, name(t)))
    if not ws:
        continue
    rows.append(P + B(kind_word) + ' (%d)' % len(ws))
    for t in ws:
        el = ITEMS[t][2]
        needs = []
        for parent in el.iter():
            if ln(parent) in ('PrereqInCityBuildings', 'PrereqOrBuildings'):
                ms = [(c.text or '').strip() for c in parent if (c.text or '').strip().startswith('BUILDING_HZ_MARK_')]
                if ms:
                    needs.append((' or ' if ln(parent) == 'PrereqOrBuildings' else ' and ').join(L(m) for m in ms))
        rows.append(NL + BU + ' %s (%s)%s' % (B(L(t)), tech_bit(kidtxt(el, 'PrereqTech')),
                                              (': needs ' + '; '.join(needs)) if needs else ''))
feeds = collections.OrderedDict()
for bt, counter, n_, scope in DATA['FEEDS']:
    feeds.setdefault(bt, []).append('%d %s%s' % (n_, COUNTER[counter][1 if n_ != 1 else 0],
                                                 ', for the empire only' if scope == 'e' else ''))
rows.append(P + B('Wonders of earlier rounds count too') + ': each counts as works of the land in its city and for its '
           "owner's empire: " + ', '.join('%s (%s)' % (L(bt) if bt in NAMES or bt in ITEMS else bt, ', '.join(v))
                                      for bt, v in feeds.items() if bt in NAMES or bt in ITEMS) + '.')
page('WONDERS', 'Great works of the land', 'The great works of the land are wonders that need works around them: '
     'a marker (next page) in the city, earned by the works done there or in the whole empire.', rows)

# ---- 4. the markers
rows = []
for code, bt, scope, counter, n_ in DATA['MARKERS']:
    if bt not in ITEMS:
        die('marker %s is not staged in KB' % bt)
    rows.append(NL + BU + ' %s: granted to %s while %s has %d %s; it goes again when the count falls below.' % (
        B(L(bt)), 'every city of the empire' if scope == 'empire' else 'a city',
        'the empire' if scope == 'empire' else "the city's radius", n_, COUNTER[counter][1 if n_ != 1 else 0]))
page('MARKERS', 'The markers', 'A marker is a hidden building that the game grants and takes away by itself: it '
     'records the works done. Its name says what it needs. The great works of the land require them.', rows)

# ---- 5. the Earthworks thread
kt = sorted(TECHS, key=lambda t: (TECHS[t]['x'] or 999, name(t)))
rows = [NL + BU + ' %s (column %s, %s): %s' % (B(L(t)), TECHS[t]['x'], (TECHS[t]['era'] or '').title(),
                                              first_sentence('TXT_KEY_%s_STRATEGY' % t) or first_sentence('TXT_KEY_%s_PEDIA' % t))
        for t in kt]
page('THREAD', 'The Earthworks thread', '%d new technologies stand in the main technology tree, from column %s on; '
     'earlier technologies now lead to them and later ones need them.' % (len(kt), min(TECHS[t]['x'] for t in kt if TECHS[t]['x'])),
     rows)

# ---- 6. new worlds
rows = []
bodies = dict((b[0], b[4]) for b in DATA['BODIES'])


def need_text(atom):
    if isinstance(atom, list):
        return ' or '.join(need_text(a) for a in atom)
    kind, t = atom
    if kind == 'stage':
        return 'stage %s' % t
    lab = L(t) if (t in ITEMS or t in NAMES or t in TECHS) else t
    return {'project': 'the project %s', 'ww': 'the wonder %s', 'building': '%s somewhere', 'tech': '%s known'}[kind] % lab


for body in [b[0] for b in DATA['BODIES']]:
    st = [s for s in DATA['STAGES'] if s['body'] == body]
    rows.append(P + B(bodies[body]))
    for s in st:
        to = L(s['to']) if s['to'] in ITEMS or s['to'] in NAMES else s['to']
        rows.append(NL + BU + ' Stage %s: %s spreads plot by plot - it begins with %s; about %d turns at Snail speed '
                    '(faster with the wonders and buildings that speed it). "%s"' % (
                        s['id'], to, ' and '.join(need_text(a) for a in s['needs']), s['target_turns'], s['text']))
projects = of('KS', 'ProjectInfo')
rows.append(P + B('The world projects') + ':' + ''.join(NL + BU + ' %s (%s): %s' % (
    L(t), tech_bit(kidtxt(ITEMS[t][2], 'TechPrereq')), first_sentence(kidtxt(ITEMS[t][2], 'Strategy'))) for t in projects))
hb = of('KS', 'BuildInfo')
rows.append(P + B('By hand') + ':' + ''.join(NL + BU + ' %s (%s): %s' % (
    B(name(t)), tech_bit(kidtxt(ITEMS[t][2], 'PrereqTech')), first_sentence(t.replace('BUILD_', 'TXT_KEY_BUILD_') + '_HELP'))
    for t in hb))
page('WORLDS', 'New worlds (Mars, the Moon, Venus)', 'Mars and the Moon turn green in stages, Venus is cooled and '
     'given basins; each stage is started by a world project or a wonder and then spreads over many turns by itself.',
     rows)

# ---- 7. the History screen
HIST = (P + 'The History screen tells the story of your civilization: [BOLD]A History of[\\BOLD] your people, in two '
        'parts. The [BOLD]Book[\\BOLD] tells it age by age - cities founded, wonders built, discoveries, wars and faiths, '
        'and the stories your realm lived through. The [BOLD]Ledger[\\BOLD] shows where you stand in the systems of the '
        'Horizons pack: threads and capstones, races and sagas, destinies, ladders and the works of the land; a toggle '
        'shows what still lies ahead.' + P + 'Open it with [BOLD]Alt+Ctrl+H[\\BOLD] or with the book button in the row of '
        'buttons at the top left of the main screen.')
if 'JK' in BATCHES:
    page('HISTORY', 'The History screen', '', [HIST])

# ---- 8. settings
gd = os.path.join(STAGING, 'KA', 'Modules', 'Horizons', 'Horizons_KA_GlobalDefines.xml')
caps = []
if os.path.isfile(gd):
    raw = io.open(gd, encoding='latin-1').read()
    for comment, nm, v in re.findall(r'<!--\s*((?:(?!-->).)*?)\s*-->\s*<Define>\s*<DefineName>(\w+)</DefineName>\s*'
                                     r'<iDefineIntVal>(\d+)</iDefineIntVal>', raw, re.S):
        caps.append(NL + BU + ' %s = %s: %s' % (B(nm), v, re.sub(r'\s*\(DECISIONS_R12[^)]*\)', '', comment)))
if not caps:
    die('the two caps are not in %s' % rel(gd))
sys.path.insert(0, HERE)
import apply_core_patch_r12defs as DEFS     # noqa: E402
where = 'Assets\\Modules\\Horizons\\Horizons_KA_GlobalDefines.xml' + (
    ' and Assets\\XML\\GlobalDefinesAlt.xml' if DEFS.switched_on() else '')
rows = [P + B('Two caps you can change') + ' - in %s (a whole number in iDefineIntVal; take a Define out and there is no '
        'cap at all):' % where + ''.join(caps),
        P + B('Automated workers') + ': the new works are switched OFF for your automated workers when a game first meets '
        'them (computer players dig channels, flood reservoirs and win land from the sea by their own rules; they never cut '
        'canals or level hills). Switch any of them on in the Automations options of the '
        'BUG options screen; your choice is kept.']
page('SETTINGS', 'Settings, caps and automation', '', rows)

N_WW = sum(1 for t in wonders if kidtxt(ITEMS[t][2], 'iMaxGlobalInstances') == '1')
OVERVIEW = ('Round 12 "Worldwright" lets you reshape the land: dig rivers, flood reservoirs, cut canals, win land from '
            'the sea, level hills and green the desert - %d new works with %d new technologies of the Earthworks thread, '
            '%d World Wonders and %d National Wonders that need such works around them, %d stories of the land%s.' % (
                len(WORKS), len(kt), N_WW, len(wonders) - N_WW, len(DATA['STORIES']),
                ', the slow greening of Mars and the Moon' + (' and the History screen' if 'JK' in BATCHES else '')))
index = [NL + BU + ' ' + ref(k) + ' ' + t for k, t, body in PAGES]
PAGES.insert(0, ['OVERVIEW', 'The round', OVERVIEW + P + 'Pages:' + ''.join(index)])
for i, p in enumerate(PAGES, 1):
    p[1] = '%s %d - %s' % (TITLE, i, p[1])
NUM = dict((p[0], p[1].split(' - ')[0]) for p in PAGES)
for p in PAGES:
    p[2] = re.sub(r'\{\{N:(\w+)\}\}', lambda m: NUM.get(m.group(1)) or die('link to unknown page %s' % m.group(1)), p[2])

# ---- hints (the batches' own first, then the guide's - each drawn from the tables above)
HINTS = []
for b in BATCHES:
    p = os.path.join(STAGING, b, 'hints_%s.json' % b)
    if os.path.isfile(p):
        HINTS += [(b, h.strip()) for h in json.load(io.open(p, encoding='utf-8')) if h.strip()]
for bt, counter, method, terrain, canal, off in WORKS:
    el = ITEMS[bt][2]
    HINTS.append(('KX', '%s (%s): %s' % (name(bt), plain(name(kidtxt(el, 'PrereqTech'))),
                                          first_sentence(bt.replace('BUILD_', 'TXT_KEY_BUILD_') + '_HELP'))))
HINTS.append(('KX', 'The great works of the land need markers: hidden buildings your works earn for a city or for the whole '
                    'empire. The Civilopedia pages "%s" list what each needs.' % TITLE))
HINTS.append(('KX', 'Mars, the Moon and Venus change in stages: a world project starts each stage, and then it spreads by '
                    'itself over many turns.'))
if 'JK' in BATCHES:
    HINTS.append(('KX', 'Press Alt+Ctrl+H to open the History of your civilization.'))
HINTS.append(('KX', 'Your automated workers leave the new works alone until you switch them on in the BUG Automations options.'))
HINTS.append(('KX', 'Two caps of the works can be changed in Horizons_KA_GlobalDefines.xml: river edges per city and the '
                    'largest reservoir lake.'))
if not 12 <= len(HINTS) <= 15:
    die('%d hints - the guide wants 12 to 15' % len(HINTS))
_seen = set()
for b, h in HINTS:
    if h.lower() in _seen:
        die('hint listed twice: %r' % h[:80])
    _seen.add(h.lower())


# ------------------------------------------------------------------------------------------------ writing
def clean(s):
    if '%' in s:
        die('percent sign in guide text: %r' % s[max(0, s.index('%') - 40):s.index('%') + 20])
    s = s.replace('&', 'and').replace('<', '(').replace('>', ')')
    return ''.join(ch if ord(ch) < 128 else '&#%d;' % ord(ch) for ch in s)


def write(path, lines):
    data = '\n'.join(lines)
    data.encode('ascii')
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if os.path.isfile(path) and io.open(path, encoding='ascii', newline='').read() == data:
        print('unchanged', rel(path))
        return
    with io.open(path + '.tmp', 'w', encoding='ascii', newline='\n') as f:
        f.write(data)
    os.replace(path + '.tmp', path)
    print('wrote', rel(path))


def main():
    c = ['<?xml version="1.0"?>',
         '<!-- Horizons module, batch KX: player guide to round 12 "Worldwright" (Civilopedia, Concepts). Generated by tools/gen_kx.py -->',
         '<Civ4NewConceptInfos xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:noNamespaceSchemaLocation="..\\..\\Xml\\Schema\\Caveman2Cosmos.xsd">',
         '\t<NewConceptInfos>']
    t = ["<?xml version='1.0' encoding='UTF-8'?>",
         '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for key, title, body in PAGES:
        k = 'WORLDWRIGHT_' + key
        c += ['\t\t<NewConceptInfo>', '\t\t\t<Type>CONCEPT_HZ_%s</Type>' % k, '\t\t\t<Description>TXT_KEY_CONCEPT_HZ_%s</Description>' % k,
              '\t\t\t<Civilopedia>TXT_KEY_CONCEPT_HZ_%s_PEDIA</Civilopedia>' % k, '\t\t</NewConceptInfo>']
        t += ['\t<TEXT>', '\t\t<Tag>TXT_KEY_CONCEPT_HZ_%s</Tag>' % k, '\t\t<English>%s</English>' % clean(title), '\t</TEXT>',
              '\t<TEXT>', '\t\t<Tag>TXT_KEY_CONCEPT_HZ_%s_PEDIA</Tag>' % k, '\t\t<English>%s</English>' % clean(body), '\t</TEXT>']
    c += ['\t</NewConceptInfos>', '</Civ4NewConceptInfos>', '']
    h = ['<?xml version="1.0"?>', '<!-- Horizons module, batch KX: loading-screen hints of round 12 "Worldwright". Generated by tools/gen_kx.py -->',
         '<Civ4Hints xmlns="x-schema:../../XML/Schema/C2C_CIV4GameInfoSchema.xml">', '\t<HintInfos>']
    for i, (b, s) in enumerate(HINTS, 1):
        h += ['\t\t<HintInfo>', '\t\t\t<Description>TXT_KEY_HZ_WORLDWRIGHT_HINT_%d</Description>' % i, '\t\t</HintInfo>']
        t += ['\t<TEXT>', '\t\t<Tag>TXT_KEY_HZ_WORLDWRIGHT_HINT_%d</Tag>' % i, '\t\t<English>%s</English>' % clean(s), '\t</TEXT>']
    h += ['\t</HintInfos>', '</Civ4Hints>', '']
    t += ['</Civ4GameText>', '']
    write(os.path.join(OUT_M, 'Horizons_KX_CIV4NewConceptInfos.xml'), c)
    write(os.path.join(OUT_M, 'Horizons_KX_CIV4Hints.xml'), h)
    write(os.path.join(OUT_T, 'Horizons_KX_CIV4GameText.xml'), t)
    notes = ['# Batch KX - the guide to round 12 "Worldwright" (generated by tools/gen_kx.py; do not edit by hand)', '',
             'Pages under Concepts, "%s 1" to "%s %d"; %d loading-screen hints. Read at run time from the staged round-12 '
             'batches (%s), HzWorldwrightData.py, the technology plan (%s) and the live names; run `python tools/gen_kx.py` '
             'again after any of them changes (assemble.py does).' % (TITLE, TITLE, len(PAGES), len(HINTS), ' '.join(BATCHES), TSRC),
             '', '| page | key | characters |', '|---|---|---|']
    notes += ['| %s | %s | %s |' % (tt, k, '{:,}'.format(len(body))) for k, tt, body in PAGES]
    write(os.path.join(KX, 'notes_KX.md'), notes + [''])
    write(os.path.join(KX, 'art_KX.tsv'), ['id\tkind\tsubject\tbrief', ''])
    print('%d pages, %d hints; %d staged round-12 batches read' % (len(PAGES), len(HINTS), len(BATCHES)))


if __name__ == '__main__':
    main()
