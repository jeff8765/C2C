# -*- coding: utf-8 -*-
"""Generates batch BK: the in-game guide to round 9 "Firmament" (Civilopedia, Concepts, "Firmament 1" ... "Firmament
n"), its loading-screen hints and (if any batch has a gp_names_<B>.tsv) great-people names - in the manner of round 8's
tools/gen_ky.py.

    python tools/gen_bk.py            (no arguments; tools/assemble.py runs it whenever a round-9 batch is staged)

Reads, AT RUN TIME, everything it describes (nothing is copied into this script; re-run it after any batch changes):
    content/r9/names_existing_r9.tsv     display names of live Types (technologies, live buildings named as partners)
    staging/<B>/ of every staged round-9 batch (tools/hz_r9.py BATCHES, and BA): module XML, GameText,
                hints_<B>.json, gp_names_<B>.tsv
and writes
    staging/BK/Modules/Horizons/Horizons_BK_CIV4NewConceptInfos.xml   pages: an overview with an index, one page per
                                                                       batch (split where a page would pass 8,000
                                                                       characters), the charters and their population
                                                                       steps, the space resources (where they lie, what
                                                                       reveals them, their improvements and buildings,
                                                                       and how they reach a game already running), the
                                                                       new trade goods (who makes them, who uses them)
    staging/BK/Modules/Horizons/Horizons_BK_CIV4Hints.xml              the batches' hints_<B>.json and the guide's own
    staging/BK/Modules/Horizons/zDepend_Horizons_BK_CIV4UnitInfos.xml  great-person names (only if a batch has some)
    staging/BK/XML/GameText/Modules/Horizons/Horizons_BK_CIV4GameText.xml
    staging/BK/notes_BK.md
An item is listed with the numbers of its staged XML (class, technology, cost) and the first sentence of its own
Strategy text; a name, a technology or a Type that cannot be resolved stops the run (nothing is left out silently).
"""
import collections, csv, io, json, os, re, sys
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hz_r9        # noqa: E402  the round's batch registry and fixed Types (charters)

HZ = os.path.dirname(HERE)
STAGING = os.environ.get('HZ_STAGING') or os.path.join(HZ, 'staging')
R9 = os.path.join(HZ, 'content', 'r9')
BK = os.path.join(STAGING, 'BK')
OUT_M = os.path.join(BK, 'Modules', 'Horizons')
OUT_T = os.path.join(BK, 'XML', 'GameText', 'Modules', 'Horizons')
PAGE_LIMIT = 8000
TITLE = 'Firmament'
GP_UNITS = ('UNIT_SCIENTIST', 'UNIT_MERCHANT', 'UNIT_GREAT_ENGINEER', 'UNIT_DOCTOR', 'UNIT_ARTIST', 'UNIT_PROPHET',
            'UNIT_GREAT_GENERAL', 'UNIT_GREAT_STATESMAN', 'UNIT_GREAT_ADMIRAL', 'UNIT_GREAT_HUNTER', 'UNIT_GREAT_SPY',
            'UNIT_GREAT_DETECTIVE')
KIND = (('_civ4buildinginfos.xml', 'building'), ('_civ4bonusinfos.xml', 'bonus'), ('_civ4improvementinfos.xml', 'improvement'),
        ('_civ4buildinfos.xml', 'build'), ('_civ4eventtriggerinfos.xml', 'trigger'))
ERA_NAME = {'C2C_ERA_NANOTECH': 'Nanotech', 'C2C_ERA_TRANSHUMAN': 'Transhuman', 'C2C_ERA_GALACTIC': 'Stellar'}
TERRAIN = {'TERRAIN_ORBIT': 'Earth orbit', 'TERRAIN_CISLUNAR_SPACE': 'cislunar space',
           'TERRAIN_INNER_SOLAR_SYSTEM': 'the inner Solar System', 'TERRAIN_OUTER_SOLAR_SYSTEM': 'the outer Solar System',
           'TERRAIN_TRANSNEPTUNIAN_SPACE': 'trans-Neptunian space'}
YIELD = ('food', 'production', 'commerce')


def die(msg):
    raise SystemExit('gen_bk: ' + msg)


def rel(p):
    return os.path.relpath(p, HZ)


def parse(path):
    try:
        return etree.parse(path, etree.XMLParser(remove_comments=True)).getroot()
    except Exception as e:
        die('cannot read %s (%s) - its generator may be writing it: run again' % (rel(path), e))


def ln(el):
    return el.tag.rsplit('}', 1)[-1] if isinstance(el.tag, str) else None


def kid(el, name):
    for c in el:
        if ln(c) == name:
            return c
    return None


def kidtxt(el, name, default=''):
    c = kid(el, name)
    return (c.text or '').strip() if c is not None and c.text else default


def kids_of(el, name):
    c = kid(el, name)
    return list(c) if c is not None else []


def num(el, name, default=0):
    try:
        return int(float(kidtxt(el, name, str(default))))
    except ValueError:
        return default


def ints(el, name):
    out = []
    for c in kids_of(el, name):
        try:
            out.append(int(float((c.text or '0').strip())))
        except ValueError:
            out.append(0)
    return out


def read_tsv(path):
    with io.open(path, encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t'))


# ------------------------------------------------------------------------------------------------ what the round holds
ROUND = list(hz_r9.BATCHES) + ['BA']
BATCHES = [b for b in ROUND if os.path.isdir(os.path.join(STAGING, b, 'Modules')) or
           os.path.isdir(os.path.join(STAGING, b, 'XML'))]
TEXT = {}
for b in BATCHES:
    for base, dirs, files in os.walk(os.path.join(STAGING, b, 'XML')):
        for f in sorted(files):
            if f.lower().endswith('.xml') and 'gametext' in f.lower():
                for t in parse(os.path.join(base, f)).iter():
                    if ln(t) == 'TEXT':
                        en = kid(t, 'English')
                        if kidtxt(t, 'Tag') and en is not None:
                            TEXT[kidtxt(t, 'Tag')] = (en.text or '').strip()
NAMES, TAKEN_NAMES, TAKEN_KEYS, TECH_ERA = {}, {}, set(), {}
for r in read_tsv(os.path.join(R9, 'names_existing_r9.tsv')):
    t, nm = (r.get('type') or '').strip(), (r.get('name') or '').strip()
    if t and nm:
        NAMES.setdefault(t, nm)
    if t.startswith('TXT_KEY_'):
        TAKEN_KEYS.add(t)
    if r.get('kind') == 'tech' and r.get('tech_era'):
        TECH_ERA[t] = r['tech_era']
    if nm and r.get('kind') in ('greatperson-name', 'unit', 'leader', 'building'):
        TAKEN_NAMES.setdefault(re.sub(r'[^a-z0-9]', '', nm.lower()), (r.get('kind'), t))
SLOT_ERA = dict((r['type'], r.get('era', '')) for r in read_tsv(hz_r9.SLOTS)) if os.path.isfile(hz_r9.SLOTS) else {}
ITEMS = collections.OrderedDict()      # Type -> (batch, kind, element)
for b in BATCHES:
    d = os.path.join(STAGING, b, 'Modules', 'Horizons')
    for f in sorted(os.listdir(d)) if os.path.isdir(d) else []:
        low = f.lower()
        k = [kk for suf, kk in KIND if low.endswith(suf)]
        if not k or low.startswith('zdepend'):
            continue
        for el in parse(os.path.join(d, f)).iter():
            if ln(el) and ln(el).endswith('Info') and kid(el, 'Type') is not None and el.getparent() is not None \
                    and el.getparent().getparent() is not None and el.getparent().getparent().getparent() is None:
                if k[0] != 'trigger' and not kidtxt(el, 'Description'):
                    continue
                ITEMS.setdefault(kidtxt(el, 'Type'), (b, k[0], el))


def txt(key, what):
    if key in TEXT:
        return TEXT[key]
    die('text %s (%s) is defined by no staged round-9 batch' % (key, what))


def name(t):
    if t in ITEMS:
        return txt(kidtxt(ITEMS[t][2], 'Description'), t)
    if t in NAMES:
        return NAMES[t]
    # round 11 (tools-B, sandbox proof 2026-11-29): a round-11 technology (a round-9 building re-homed onto it by
    # tools/rehome_apply_r11.py) - its name from content/r11's plan (not with HZ_NO_R11=1); as gen_ky.py
    import hz_r11
    if t.startswith('TECH_') and not hz_r11.no_r11() and hz_r11.tech_name(t):
        return TEXT.get('TXT_KEY_' + t) or hz_r11.tech_name(t)
    die('no display name for %s' % t)


def first_sentence(key):
    s = re.sub(r'\[[A-Z_]+(?:=[^\]]*)?\]|\[\\[A-Z]+\]', '', TEXT.get(key, '')).strip()
    m = re.match(r'(.+?[.!?])(\s|$)', s)
    s = m.group(1) if m else s
    return s if len(s) <= 220 else s[:217].rsplit(' ', 1)[0] + ' ...'


def L(t, label=None):
    return '[LINK=%s]%s[\\LINK]' % (t, name(t) if label is None else label)


def B(s):
    return '[BOLD]%s[\\BOLD]' % s


P, NL, BU = '[PARAGRAPH:2]', '[NEWLINE]', '[ICON_BULLET]'


def n(v):
    return '{:,}'.format(v)


def cls_of(el):
    if kidtxt(el, 'iMaxGlobalInstances') == '1':
        return 'World Wonder'
    if kidtxt(el, 'iMaxPlayerInstances') == '1':
        return 'National Wonder'
    return 'building'


def tech_of(el):
    return kidtxt(el, 'PrereqTech') or kidtxt(el, 'TechPrereq')


def era_of_tech(t):
    return SLOT_ERA.get(t) or ERA_NAME.get(TECH_ERA.get(t, ''), '')


def pop_gate(el):
    """the one-time population gate (ConstructCondition Greater ATTRIBUTE_POPULATION Constant), or None"""
    cc = kid(el, 'ConstructCondition')
    if cc is None:
        return None
    for g in cc.iter():
        if ln(g) == 'Greater' and kidtxt(g, 'AttributeType') == 'ATTRIBUTE_POPULATION':
            try:
                return int(kidtxt(g, 'Constant'))
            except ValueError:
                return None
    return None


def item_line(t, bold=True, extra=''):
    """one list row: name (class / kind, technology, cost) - first sentence of its Strategy text"""
    b, kind, el = ITEMS[t]
    bits = [cls_of(el)] if kind == 'building' else [kind]
    tech = tech_of(el)
    if tech and tech != 'NONE':
        bits.append(L(tech))
    if num(el, 'iCost') > 0:
        bits.append('cost %s' % n(num(el, 'iCost')))
    if extra:
        bits.append(extra)
    s = first_sentence(kidtxt(el, 'Strategy')) or first_sentence(kidtxt(el, 'Help'))
    lab = B(L(t)) if bold else L(t)
    return NL + BU + ' %s (%s)%s' % (lab, ', '.join(bits), (': ' + s) if s else '')


# ------------------------------------------------------------------------------------------------ pages
PAGES, ENTRIES = [], {}


def page(key, title, intro, rows):
    """one page, or as few as needed (rows are never split; each page within PAGE_LIMIT)"""
    chunks, cur = [], intro
    for r in rows:
        if len(cur) + len(r) > PAGE_LIMIT and cur.strip():
            chunks.append(cur)
            cur = ''
        if len(r) > PAGE_LIMIT:
            die('page %s: one row is longer than the page limit' % key)
        cur += r
    chunks.append(cur)
    keys = []
    for i, body in enumerate(chunks):
        k = key if i == 0 else '%s_%d' % (key, i + 1)
        t = title if len(chunks) == 1 else '%s (%d of %d)' % (title, i + 1, len(chunks))
        PAGES.append([k, t, body])
        keys.append(k)
        for typ in re.findall(r'\[BOLD\]\[LINK=([A-Z0-9_]+)\]', body):
            if typ in ENTRIES:
                die('%s is listed twice (pages %s and %s)' % (typ, ENTRIES[typ], k))
            ENTRIES[typ] = k
    return keys


def ref(key):
    return '[LINK=CONCEPT_HZ_FIRMAMENT_%s]{{N:%s}}[\\LINK]' % (key, key)


def buildings_of(b):
    return [t for t, (bb, k, el) in ITEMS.items() if bb == b and k == 'building']


def era_rank(t):
    e = era_of_tech(tech_of(ITEMS[t][2]))
    return (['Nanotech', 'Transhuman', 'Stellar'] + [e]).index(e)


# ---- the charters (BG) and their population steps
CHARTER_KEYS = []
if 'BG' in BATCHES:
    rows = []
    for ch in hz_r9.CHARTERS:
        if ch not in ITEMS:
            die('charter %s is not staged' % ch)
        el = ITEMS[ch][2]
        steps = []
        for t in buildings_of('BG'):
            if t == ch:
                continue
            need = [kidtxt(x, 'BuildingType') if ln(x) != 'BuildingType' else (x.text or '').strip()
                    for x in kids_of(ITEMS[t][2], 'PrereqInCityBuildings')]
            if ch in need:
                steps.append((pop_gate(ITEMS[t][2]) or 0, t))
        steps.sort()
        g = pop_gate(el)
        row = P + B(L(ch)) + ' (%s, cost %s, from %s citizens)' % (L(tech_of(el)), n(num(el, 'iCost')),
                                                                   ('more than %d' % g) if g else '?')
        s = first_sentence(kidtxt(el, 'Strategy'))
        row += (': ' + s) if s else ''
        for gate, t in steps:
            row += item_line(t, extra='more than %d citizens' % gate if gate else '')
        rows.append(row)
    CHARTER_KEYS = page('CHARTERS', 'The charters', (
        'A charter says what a part of the hull is FOR. Charters are not exclusive: a city may hold all eight, but each '
        'charter and each step of its line needs a bigger city, so a line unfolds as the habitat grows. A charter '
        'needs the city\'s first hull and more than 30 citizens while it is built; its four steps need the step before '
        'them and more than 40, 90, 160 and 240 citizens. The population is asked only while a building is being '
        'built: a city that shrinks keeps what it has.'), rows)

# ---- the space resources (BR)
RES_KEYS = []
BONUS_R = [t for t, (b, k, el) in ITEMS.items() if b == 'BR' and k == 'bonus']
if BONUS_R:
    impr_of, bld_of = {}, {}
    for t, (b, k, el) in ITEMS.items():
        if b == 'BR' and k == 'improvement':
            for st in kids_of(el, 'BonusTypeStructs'):
                if kidtxt(st, 'bBonusMakesValid') == '1':
                    impr_of.setdefault(kidtxt(st, 'BonusType'), []).append(t)
        if b == 'BR' and k == 'building':
            # BR names its resource as <RawVicinityBonus> (or <PrereqVicinityBonuses>, the list form)
            for x in [kid(el, 'RawVicinityBonus'), kid(el, 'VicinityBonus')] + kids_of(el, 'PrereqVicinityBonuses'):
                if x is not None and (x.text or '').strip():
                    bld_of.setdefault((x.text or '').strip(), []).append(t)
    rows = []
    for t in BONUS_R:
        el = ITEMS[t][2]
        terr = [kidtxt(tb, 'TerrainType') for tb in kids_of(el, 'TerrainBooleans') if kidtxt(tb, 'bTerrain') == '1']
        feat = [kidtxt(fb, 'FeatureType') for fb in kids_of(el, 'FeatureBooleans') if kidtxt(fb, 'bFeature') == '1']
        y = ints(el, 'YieldChanges') + [0, 0, 0]
        ytxt = ', '.join('%+d %s' % (y[i], YIELD[i]) for i in range(3) if y[i])
        where = ' or '.join(TERRAIN.get(x, NAMES.get(x, x)) for x in terr) or 'space'
        if feat:
            where += ' (also on %s plots)' % ', '.join(NAMES.get(f, f) for f in feat)
        row = P + B(L(t)) + ' - in %s; revealed by %s%s.' % (where, L(kidtxt(el, 'TechReveal')),
                                                              ('; on its plot ' + ytxt) if ytxt else '')
        for im in impr_of.get(t, []):
            row += NL + BU + ' improvement: %s (%s)' % (L(im), L(tech_of(ITEMS[im][2])) if tech_of(ITEMS[im][2]) else 'no technology')
        for bd in bld_of.get(t, []):
            row += item_line(bd, extra='needs the resource in the city\'s vicinity')
        rows.append(row)
    survey = 'EVENTTRIGGER_HZ_LODES_SURVEY' in ITEMS
    RES_KEYS = page('LODES', 'Lodes of open space', (
        'Round 9 gives open space its first map resources: places (an orbit, a Lagrange point, a low-energy corridor, '
        'the Sun\'s gravitational focus) and small bodies (asteroids, Trojans, centaurs, comets, objects of the '
        'scattered disc). A space worker builds the improvement that works each of them, and one building in a city '
        'that has the resource in its vicinity uses it.' + P +
        'How they arrive: on a NEW map the map generator places them like any other resource. In a game that was '
        'already running when round 9 came, a one-time survey%s places them once, with the rules the engine uses; the '
        'first copy of each goes, where the terrain allows, within reach of an existing orbital city. Afterwards a '
        'worked space plot may now and then turn up a further copy, as land plots do with the mod\'s other resources.'
        % (' (an event the game offers once)' if survey else '')), rows)

# ---- the trade goods (BI)
GOODS_KEYS = []
GOODS = [t for t, (b, k, el) in ITEMS.items() if b == 'BI' and k == 'bonus']
if GOODS:
    makers, users = collections.OrderedDict(), collections.OrderedDict()
    for t in buildings_of('BI'):
        el = ITEMS[t][2]
        for x in kids_of(el, 'ExtraFreeBonuses'):
            makers.setdefault(kidtxt(x, 'FreeBonus'), []).append(t)
        for blk, how in (('PrereqBonuses', 'needs it'), ('BonusHealthChanges', 'health'), ('BonusHappinessChanges', 'happiness'),
                         ('BonusProductionModifiers', 'production'), ('BonusYieldModifiers', 'production')):
            for x in kids_of(el, blk):
                bt = (x.text or '').strip() if not len(x) else kidtxt(x, 'BonusType')
                if bt in GOODS:
                    users.setdefault(bt, []).append((t, how))
    rows = []
    for g in GOODS:
        el = ITEMS[g][2]
        row = P + B(L(g)) + ' - a good made in orbit, never found on the map (%s).' % L(kidtxt(el, 'TechReveal'))
        for m in makers.get(g, []):
            row += NL + BU + ' made by %s' % L(m)
        for u, how in users.get(g, []):
            row += NL + BU + ' used by %s (%s)' % (L(u), how)
        rows.append(row)
    GOODS_KEYS = page('GOODS', 'Goods made in orbit', (
        'Batch "Foundries" makes four new trade goods and many goods the game already knows. A good is shared like any '
        'resource along the trade network of its owner; a building that needs a good stops working without it.'), rows)

# ---- one page per batch: every building not listed above, in era order
BATCH_KEYS = []
for b in [x for x in hz_r9.BATCHES if x in BATCHES]:
    ts = [t for t in buildings_of(b) if t not in ENTRIES]
    if not ts:
        continue
    ts.sort(key=lambda t: (era_rank(t), cls_of(ITEMS[t][2]) != 'building', name(t)))
    kind, title, size, era = hz_r9.BATCHES[b]
    rows, last = [], None
    for t in ts:
        e = era_of_tech(tech_of(ITEMS[t][2])) or 'Late'
        if e != last:
            rows.append(P + B(e) + ':')
            last = e
        rows.append(item_line(t))
    nw = sum(1 for t in ts if cls_of(ITEMS[t][2]) == 'National Wonder')
    ww = sum(1 for t in ts if cls_of(ITEMS[t][2]) == 'World Wonder')
    intro = ('%s: %d buildings for orbital cities%s.' % (title, len(ts), (' (%s)' % ', '.join(
        x for x in (('%d National Wonders' % nw) if nw else '', ('%d World Wonders' % ww) if ww else '') if x)) if nw or ww else ''))
    BATCH_KEYS += page('B_' + b, title, intro, rows)

N_BLD = collections.Counter(cls_of(el) for t, (b, k, el) in ITEMS.items() if k == 'building')
OVERVIEW = ('Round 9 "Firmament" closes the gap between Earth and the cities in orbit: in the last three eras an '
            'orbital city had about half as much to build as a city on Earth. It adds %s ordinary buildings, %s National '
            'Wonders and %s World Wonders for orbital cities, %d map resources of open space with %d tile improvements, '
            '%d new trade goods made in orbit, and one new idea: habitats take charters, more of them as they grow. It '
            'adds no technology: everything arrives with technologies the game has.' % (
                n(N_BLD['building']), n(N_BLD['National Wonder']), n(N_BLD['World Wonder']), len(BONUS_R),
                sum(1 for t, v in ITEMS.items() if v[0] == 'BR' and v[1] == 'improvement'), len(GOODS)))
index = [NL + BU + ' ' + ref(k) + ' ' + t for k, t, body in PAGES]
PAGES.insert(0, ['OVERVIEW', 'The round', OVERVIEW + P + 'Pages:' + ''.join(index)])
if len(PAGES[0][2]) > PAGE_LIMIT:
    die('the overview is longer than the page limit')
for i, p in enumerate(PAGES, 1):
    p[1] = '%s %d - %s' % (TITLE, i, p[1])
NUM = dict((p[0], p[1].split(' - ')[0]) for p in PAGES)
for p in PAGES:
    p[2] = re.sub(r'\{\{N:(\w+)\}\}', lambda m: NUM.get(m.group(1)) or die('link to unknown page %s' % m.group(1)), p[2])

# ---- hints and great-people names
HINTS = []
for b in BATCHES:
    p = os.path.join(STAGING, b, 'hints_%s.json' % b)
    if os.path.isfile(p):
        hs = json.load(io.open(p, encoding='utf-8'))
        if not isinstance(hs, list) or not all(isinstance(h, str) for h in hs):
            die('%s is not a JSON list of strings' % rel(p))
        HINTS += [(b, h.strip()) for h in hs if h.strip()]
HINTS += [('BK', 'A habitat may hold all eight charters, but each charter and each step of its line needs more '
                 'citizens: the order in which a small habitat takes them is a real choice.')]
if BONUS_R:
    HINTS.append(('BK', 'Open space has map resources now. A space worker builds the improvement that works one, and a '
                        'city with the resource in its vicinity can build the building that uses it.'))
if GOODS:
    HINTS.append(('BK', 'Some orbital factories need a good made in orbit; without it they stop working until the good '
                        'comes back.'))
HINTS.append(('BK', 'The Civilopedia pages "%s" list everything round 9 adds for cities in orbit.' % TITLE))
_seen = set()
for b, h in HINTS:
    if h.lower() in _seen:
        die('hint listed twice: %r' % h[:80])
    _seen.add(h.lower())
GP_ROWS, GP_DROPPED, _gp = [], [], {}
for b in BATCHES:
    p = os.path.join(STAGING, b, 'gp_names_%s.tsv' % b)
    if not os.path.isfile(p):
        continue
    for r in read_tsv(p):
        nm, unit = (r.get('name') or '').strip(), (r.get('unit') or '').strip()
        if not nm:
            continue
        if unit not in GP_UNITS:
            die('%s: %s has unknown unit %s' % (rel(p), nm, unit))
        k = re.sub(r'[^a-z0-9]', '', nm.lower())
        if k in TAKEN_NAMES:
            GP_DROPPED.append((b, nm, 'already in the game (%s %s)' % TAKEN_NAMES[k]))
            continue
        if k in _gp:
            GP_DROPPED.append((b, nm, 'also named by batch %s' % _gp[k]))
            continue
        _gp[k] = b
        key = 'TXT_KEY_GREAT_PERSON_HZ_' + re.sub(r'[^A-Z0-9]+', '_', nm.upper()).strip('_')
        if key in TAKEN_KEYS or key in TEXT:
            die('text key %s of %s (%s) already exists' % (key, nm, b))
        GP_ROWS.append((b, unit, nm, key))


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
        print('unchanged', rel(path))          # an assembly that changes nothing leaves the file (and its time) alone
        return
    with io.open(path + '.tmp', 'w', encoding='ascii', newline='\n') as f:
        f.write(data)
    os.replace(path + '.tmp', path)
    print('wrote', rel(path))


def main():
    c = ['<?xml version="1.0"?>',
         '<!-- Horizons module, batch BK: player guide to round 9 "Firmament" (Civilopedia, Concepts). Generated by tools/gen_bk.py -->',
         '<Civ4NewConceptInfos xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:noNamespaceSchemaLocation="..\\..\\Xml\\Schema\\Caveman2Cosmos.xsd">',
         '\t<NewConceptInfos>']
    t = ["<?xml version='1.0' encoding='UTF-8'?>",
         '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for key, title, body in PAGES:
        k = 'FIRMAMENT_' + key
        c += ['\t\t<NewConceptInfo>', '\t\t\t<Type>CONCEPT_HZ_%s</Type>' % k, '\t\t\t<Description>TXT_KEY_CONCEPT_HZ_%s</Description>' % k,
              '\t\t\t<Civilopedia>TXT_KEY_CONCEPT_HZ_%s_PEDIA</Civilopedia>' % k, '\t\t</NewConceptInfo>']
        t += ['\t<TEXT>', '\t\t<Tag>TXT_KEY_CONCEPT_HZ_%s</Tag>' % k, '\t\t<English>%s</English>' % clean(title), '\t</TEXT>',
              '\t<TEXT>', '\t\t<Tag>TXT_KEY_CONCEPT_HZ_%s_PEDIA</Tag>' % k, '\t\t<English>%s</English>' % clean(body), '\t</TEXT>']
    c += ['\t</NewConceptInfos>', '</Civ4NewConceptInfos>', '']
    h = ['<?xml version="1.0"?>', '<!-- Horizons module, batch BK: loading-screen hints of round 9 "Firmament". Generated by tools/gen_bk.py -->',
         '<Civ4Hints xmlns="x-schema:../../XML/Schema/C2C_CIV4GameInfoSchema.xml">', '\t<HintInfos>']
    for i, (b, s) in enumerate(HINTS, 1):
        h += ['\t\t<HintInfo>', '\t\t\t<Description>TXT_KEY_HZ_FIRMAMENT_HINT_%d</Description>' % i, '\t\t</HintInfo>']
        t += ['\t<TEXT>', '\t\t<Tag>TXT_KEY_HZ_FIRMAMENT_HINT_%d</Tag>' % i, '\t\t<English>%s</English>' % clean(s), '\t</TEXT>']
    h += ['\t</HintInfos>', '</Civ4Hints>', '']
    by_unit = collections.OrderedDict()
    for b, unit, nm, key in GP_ROWS:
        by_unit.setdefault(unit, []).append(key)
        t += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % key, '\t\t<English>%s</English>' % clean(nm), '\t</TEXT>']
    t += ['</Civ4GameText>', '']
    zp = os.path.join(OUT_M, 'zDepend_Horizons_BK_CIV4UnitInfos.xml')
    if GP_ROWS:
        u = ["<?xml version='1.0' encoding='UTF-8'?>",
             '<!-- Horizons module, batch BK: great-person names of round 9 (the batches\' gp_names tables). Merge entries',
             '     (Type + UniqueNames + restated FormationType) as zDepend_Horizons_KY_CIV4UnitInfos.xml. Generated by tools/gen_bk.py -->',
             '<Civ4UnitInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4UnitSchema.xml">', '\t<UnitInfos>']
        for unit in GP_UNITS:
            if unit in by_unit:
                u += ['\t\t<UnitInfo>', '\t\t\t<Type>%s</Type>' % unit, '\t\t\t<UniqueNames>']
                u += ['\t\t\t\t<UniqueName>%s</UniqueName>' % k for k in by_unit[unit]]
                u += ['\t\t\t</UniqueNames>', '\t\t\t<FormationType>FORMATION_TYPE_DEFAULT</FormationType>', '\t\t</UnitInfo>']
        u += ['\t</UnitInfos>', '</Civ4UnitInfos>', '']
        write(zp, u)
    elif os.path.exists(zp):
        os.remove(zp)
    write(os.path.join(OUT_M, 'Horizons_BK_CIV4NewConceptInfos.xml'), c)
    write(os.path.join(OUT_M, 'Horizons_BK_CIV4Hints.xml'), h)
    write(os.path.join(OUT_T, 'Horizons_BK_CIV4GameText.xml'), t)
    notes = ['# Batch BK - the guide to round 9 "Firmament" (generated by tools/gen_bk.py; do not edit by hand)', '',
             'Pages under Concepts, "%s 1" to "%s %d"; %d loading-screen hints; %d great-person names (%d left out). '
             'Everything is read from the staged round-9 batches (%s) at run time; run `python tools/gen_bk.py` again '
             'after any of them changes (assemble.py does).' % (
                 TITLE, TITLE, len(PAGES), len(HINTS), len(GP_ROWS), len(GP_DROPPED), ' '.join(BATCHES)), '',
             '| page | key | characters |', '|---|---|---|']
    notes += ['| %s | %s | %s |' % (tt, k, n(len(body))) for k, tt, body in PAGES]
    notes += ['', '## Great-person names left out', ''] + (['* %s (%s): %s' % (nm, b, why) for b, nm, why in GP_DROPPED] or ['none'])
    write(os.path.join(BK, 'notes_BK.md'), notes + [''])
    print('%d pages (charters %d, resources %d, goods %d, batches %d), %d hints, %d great-person names (%d left out); '
          'buildings listed %d of %d' % (len(PAGES), len(CHARTER_KEYS), len(RES_KEYS), len(GOODS_KEYS), len(BATCH_KEYS),
                                         len(HINTS), len(GP_ROWS), len(GP_DROPPED),
                                         sum(1 for x in ENTRIES if x in ITEMS and ITEMS[x][1] == 'building'),
                                         sum(1 for v in ITEMS.values() if v[1] == 'building')))


if __name__ == '__main__':
    main()
