# -*- coding: utf-8 -*-
"""Generates batch KY: the in-game guide to round 8 "Crescendo" (Civilopedia, Concepts, "Crescendo 1" ... "Crescendo n"),
its loading-screen hints and the great-people names of the round.

    python tools/gen_ky.py            (no arguments; tools/assemble.py runs it)

Reads, AT RUN TIME, everything it describes (nothing is copied into this script):
    content/r8/TECH_PLAN_R8.tsv           the round-8 technologies (rows with round 8)
    content/r8/names_existing_r8.tsv      display names of live Types, names and text keys the game has
    content/r8/rehome_accepted_r8.tsv     the accepted re-homes of round 8
    staging/<B>/ of every staged round-8 batch (tools/hz_r8.py R8_BATCHES): module XML, GameText, gp_names_<B>.tsv,
                hints_<B>.json; staging/DF/filters_DF.tsv
and writes
    staging/KY/Modules/Horizons/Horizons_KY_CIV4NewConceptInfos.xml   pages: one per thread, one per destiny, one per
                                                                       new area (split where a page would pass 8,000
                                                                       characters), an overview and the re-homes
    staging/KY/Modules/Horizons/Horizons_KY_CIV4Hints.xml              the batches' hints_<B>.json and the guide's own
    staging/KY/Modules/Horizons/zDepend_Horizons_KY_CIV4UnitInfos.xml  great-person names: merge entries (Type +
                                                                       UniqueNames + restated FormationType) as TY / AG
    staging/KY/XML/GameText/Modules/Horizons/Horizons_KY_CIV4GameText.xml
    staging/KY/notes_KY.md
An item is listed with the numbers of its staged XML (class, technology, cost, strength) and the first sentence of its
own Strategy text; a name, a technology or a Type that cannot be resolved stops the run (nothing is left out silently).
"""
import collections, csv, io, json, os, re, sys
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hz_r8        # noqa: E402  the round's batch registry, threads, stations, fixed Types

HZ = os.path.dirname(HERE)
STAGING = os.environ.get('HZ_STAGING') or os.path.join(HZ, 'staging')
R8 = os.path.join(HZ, 'content', 'r8')
KY = os.path.join(STAGING, 'KY')
OUT_M = os.path.join(KY, 'Modules', 'Horizons')
OUT_T = os.path.join(KY, 'XML', 'GameText', 'Modules', 'Horizons')
PAGE_LIMIT = 8000
TITLE = 'Crescendo'
GP_UNITS = ('UNIT_SCIENTIST', 'UNIT_MERCHANT', 'UNIT_GREAT_ENGINEER', 'UNIT_DOCTOR', 'UNIT_ARTIST', 'UNIT_PROPHET',
            'UNIT_GREAT_GENERAL', 'UNIT_GREAT_STATESMAN', 'UNIT_GREAT_ADMIRAL', 'UNIT_GREAT_HUNTER', 'UNIT_GREAT_SPY',
            'UNIT_GREAT_DETECTIVE')
ERA = {'PREHISTORIC': 'Prehistoric', 'ANCIENT': 'Ancient', 'CLASSICAL': 'Classical', 'MEDIEVAL': 'Medieval',
       'RENAISSANCE': 'Renaissance', 'INDUSTRIAL': 'Industrial', 'ATOMIC': 'Atomic', 'INFORMATION': 'Information',
       'NANOTECH': 'Nanotech', 'TRANSHUMAN': 'Transhuman', 'STELLAR': 'Stellar'}
KIND = (('_civ4buildinginfos.xml', 'building'), ('_civ4unitinfos.xml', 'unit'), ('_civ4projectinfo.xml', 'project'),
        ('_civ4civicinfos.xml', 'civic'), ('_civ4civicoptioninfos.xml', 'civicoption'),
        ('_civ4promotioninfos.xml', 'promotion'), ('_civ4promotionlineinfos.xml', 'promotionline'),
        ('_civ4unitcombatinfos.xml', 'unitcombat'), ('_civ4religioninfo.xml', 'religion'),
        ('_civ4corporationinfo.xml', 'corporation'), ('_civ4specialistinfos.xml', 'specialist'),
        ('_civ4propertyinfos.xml', 'property'), ('_civ4espionagemissioninfo.xml', 'espionage'),
        ('_civ4improvementinfos.xml', 'improvement'), ('_civ4routeinfos.xml', 'route'), ('_civ4buildinfos.xml', 'build'),
        ('_civ4bonusinfos.xml', 'bonus'), ('_civ4eventtriggerinfos.xml', 'trigger'), ('_civ4victoryinfo.xml', 'victory'),
        ('_civ4voteinfo.xml', 'vote'), ('_civ4votesourceinfos.xml', 'votesource'), ('_civ4spawninfos.xml', 'spawn'),
        ('heritageinfos.xml', 'heritage'))


def die(msg):
    raise SystemExit('gen_ky: ' + msg)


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


def read_tsv(path):
    with io.open(path, encoding='utf-8-sig', newline='') as f:
        rows = list(csv.DictReader(f, delimiter='\t'))
    return rows


# ------------------------------------------------------------------------------------------------ what the round holds
BATCHES = [b for b in hz_r8.R8_BATCHES if b != 'KY' and
           (os.path.isdir(os.path.join(STAGING, b, 'Modules')) or os.path.isdir(os.path.join(STAGING, b, 'XML')))]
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
NAMES, TAKEN_NAMES, TAKEN_KEYS = {}, {}, set()
for r in read_tsv(os.path.join(R8, 'names_existing_r8.tsv')):
    t, nm = (r.get('type') or '').strip(), (r.get('name') or '').strip()
    if t and nm:
        NAMES.setdefault(t, nm)
    if t.startswith('TXT_KEY_'):
        TAKEN_KEYS.add(t)
    if nm and r.get('kind') in ('greatperson-name', 'unit', 'leader', 'building'):
        TAKEN_NAMES.setdefault(re.sub(r'[^a-z0-9]', '', nm.lower()), (r.get('kind'), t))
PLAN = collections.OrderedDict()
for r in read_tsv(os.path.join(R8, 'TECH_PLAN_R8.tsv')):
    if r.get('type'):
        PLAN[r['type']] = r
TECHS8 = collections.OrderedDict((t, r) for t, r in PLAN.items() if r.get('round') == '8')
if not TECHS8:
    die('TECH_PLAN_R8.tsv has no round-8 row')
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
                if not kidtxt(el, 'Description'):
                    continue            # a merge entry of a live Type (WA's HeritageInfos.xml) or a nameless kind (spawns)
                ITEMS.setdefault(kidtxt(el, 'Type'), (b, k[0], el))


def txt(key, what):
    if key in TEXT:
        return TEXT[key]
    die('text %s (%s) is defined by no staged round-8 batch' % (key, what))


def name(t):
    if t in ITEMS:
        return txt(kidtxt(ITEMS[t][2], 'Description'), t)
    if t in PLAN:
        return TEXT.get('TXT_KEY_' + t) or PLAN[t]['name']
    if t in NAMES:
        return NAMES[t]
    # round 11 (tools-B 2026-11-28): a round-11 technology (a re-home onto it) - its name from content/r11's plan or
    # draft (not with HZ_NO_R11=1)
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


def era_of(t):
    return ERA.get((PLAN.get(t) or {}).get('era', '').upper(), '')


def item_line(t, bold=True):
    """one list row: name (class / kind, technology, cost, strength) - first sentence of its Strategy text"""
    b, kind, el = ITEMS[t]
    bits = []
    if kind == 'building':
        bits.append(cls_of(el))
    elif kind not in ('unit',):
        bits.append(kind)
    if kind == 'unit' and num(el, 'iCombat'):
        bits.append('strength %d' % num(el, 'iCombat'))
    tech = tech_of(el)
    if tech and tech != 'NONE':
        bits.append(L(tech))
    if num(el, 'iCost') > 0:
        bits.append('cost %s' % n(num(el, 'iCost')))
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
    return '[LINK=CONCEPT_HZ_CRESCENDO_%s]{{N:%s}}[\\LINK]' % (key, key)


def of_batches(bs, kinds):
    return [t for t, (b, k, el) in ITEMS.items() if b in bs and k in kinds]


# ---- re-homes
REHOMES = read_tsv(os.path.join(R8, 'rehome_accepted_r8.tsv')) if os.path.isfile(os.path.join(R8, 'rehome_accepted_r8.tsv')) else []
RH_BY_TECH = collections.OrderedDict()
for r in REHOMES:
    RH_BY_TECH.setdefault(r['new_tech'], []).append(r)

# ---- threads
THREAD_KEYS = []
for b, (word, tname) in hz_r8.THREADS.items():
    techs = [t for t, r in TECHS8.items() if r.get('thread') == b]
    if not techs:
        continue
    cap = 'BUILDING_HZ_CAPSTONE_' + word
    rows = []
    for t in techs:
        r = PLAN[t]
        things = [x for x, (bb, k, el) in ITEMS.items() if bb == b and tech_of(el) == t and x != cap]
        row = P + B(L(t)) + ' (%s, research %s)' % (era_of(t), n(int(float(r.get('cost') or 0))))
        row += ''.join(item_line(x) for x in things)
        for rh in RH_BY_TECH.get(t, []):
            row += NL + BU + ' %s now arrives with it (it came with %s before)' % (L(rh['type']), L(rh['old_tech']) if
                                                                                  rh['old_tech'] in PLAN or rh['old_tech'] in NAMES else rh['old_tech'])
        rows.append(row)
    intro = ('Round 8 weaves %s, %d technologies, into the tree; each of them is required by a technology of the tree, '
             'and the thread ends in a capstone.' % (tname, len(techs)))
    if cap in ITEMS:
        el = ITEMS[cap][2]
        need = [kidtxt(x, 'BuildingType') for x in kids_of(el, 'PrereqAmountBuildings')]
        row = P + 'The capstone:' + item_line(cap)[len(NL + BU):]
        if need:
            row += NL + 'It needs in your empire: ' + ', '.join(L(x) for x in need if x) + '.'
        if ('PROMOTION_HZ_TRADITION_' + word) in ITEMS:
            row += NL + 'Units trained in its city carry the tradition of the thread (%s).' % L('PROMOTION_HZ_TRADITION_' + word)
        rows.append(row)
    THREAD_KEYS += page('T_' + b, tname[0].upper() + tname[1:], intro, rows)

# ---- destinies
DESTINY_KEYS = []
VICTORIES = dict((t, el) for t, (b, k, el) in ITEMS.items() if k == 'victory')
for b, dname in hz_r8.DESTINIES.items():
    if b not in BATCHES or b == 'DF':          # the Great Filters have their own page (areas)
        continue
    rows = []
    vic = hz_r8.DESTINY_VICTORY.get(b) if hasattr(hz_r8, 'DESTINY_VICTORY') else None
    stations = [(t, v) for t, v in hz_r8.STATIONS.items() if v[0] == b]
    if stations:
        rows.append(P + B('The stations') + ' (in this order):')
        for t, (bb, no, dn, kind) in stations:
            if t not in ITEMS:
                die('station %s of %s is not staged' % (t, b))
            el = ITEMS[t][2]
            how = {'nw': 'built (National Wonder)', 'marker': 'granted when its condition holds',
                   'finale': 'built (World Wonder): the finale'}[kind]
            need = [kidtxt(x, 'BuildingType') for x in kids_of(el, 'PrereqAmountBuildings')]
            hl = first_sentence(kidtxt(el, 'Help')) or first_sentence(kidtxt(el, 'Strategy'))
            rows.append(NL + BU + ' %d. %s - %s%s%s%s' % (
                no, B(L(t)), how, (', ' + L(tech_of(el))) if tech_of(el) and tech_of(el) != 'NONE' else '',
                ('; needs ' + ', '.join(L(x) for x in need if x)) if need else '', (': ' + hl) if hl else ''))
    if vic and vic in VICTORIES:
        rows.append(P + 'The victory: %s. %s' % (L(vic), first_sentence(kidtxt(VICTORIES[vic], 'Civilopedia'))))
    techs = [t for t, r in TECHS8.items() if r.get('thread') == b]
    if techs:
        rows.append(P + B('Technologies') + ': ' + ', '.join('%s (%s)' % (L(t), era_of(t)) for t in techs) + '.')
    rest = [t for t in of_batches([b], ('building', 'project', 'unit')) if t not in hz_r8.STATIONS]
    if rest:
        rows.append(P + B('Also of this road') + ':')
        rows += [item_line(t) for t in rest]
    DESTINY_KEYS += page('D_' + b, dname[0].upper() + dname[1:], 'One of the destinies of round 8: the road, its stations '
                         'and the victory it brings.', rows)

# ---- the new areas
AREAS = [('UNITS', 'Units of every age', ('MA', 'MB', 'MC', 'MD', 'MS', 'MU'), ('unit',),
          'New units for every era, the Fleet of Sol and the culture units of the pack\'s civilizations.'),
         ('PROMO', 'Promotions and traditions', ('NS', 'NT', 'NV'), ('promotionline', 'promotion', 'unitcombat'),
          'Promotion lines for space units, the twenty traditions of the threads\' capstones, and role lines.'),
         ('FAITH', 'Religions and corporations', ('FA', 'FB', 'FC'), ('religion', 'corporation', 'building', 'unit'),
          'Six religions with their founding technologies, shrines and missionaries; eight corporations.'),
         ('SOCIETY', 'Preparedness, specialists, espionage', ('YP', 'YS', 'YE'), ('property', 'building', 'specialist',
                                                                                    'espionage'),
          'How ready a city is for disaster, three new specialists and new espionage missions.'),
         ('WORLD', 'The living world', ('WA', 'WC', 'WI', 'WT'), ('unit', 'building', 'improvement', 'route', 'build',
                                                                   'bonus', 'spawn', 'heritage'),
          'Animals, native cultures, improvements and routes, and the living worlds of Sol.'),
         ('PROJECTS', 'Projects of all ages', ('JA',), ('project',), 'Projects from the first calendars to the last age.'),
         ('ALMANAC', 'The Almanac', ('XA',), ('building',), 'Buildings and wonders for themes no thread owns.'),
         ('CIVICS', 'Civics', ('VP', 'VA', 'VB'), ('civicoption', 'civic'),
          'A new civic category, Purpose, and new civics in the categories the game has.'),
         ('FILTERS', 'The Great Filters', ('DF',), ('building', 'trigger'),
          'Late crises a civilization must survive: warnings, a trial, and what being prepared changes.')]
AREA_KEYS = []
for code, title, bs, kinds, intro in AREAS:
    if not any(b in BATCHES for b in bs):
        continue
    rows = []
    for b in bs:
        ts = [t for t in of_batches([b], kinds) if t not in ENTRIES and t not in hz_r8.STATIONS and ITEMS[t][1] != 'trigger']
        if ts:
            rows.append(P + B(hz_r8.BATCHES[b][1][0].upper() + hz_r8.BATCHES[b][1][1:]) + ':')
            rows += [item_line(t) for t in ts]
    if code == 'FILTERS' and os.path.isfile(os.path.join(STAGING, 'DF', 'filters_DF.tsv')):
        fr = read_tsv(os.path.join(STAGING, 'DF', 'filters_DF.tsv'))
        rows.append(P + 'There are %d filters, one after the other from the %s era on.' % (
            len(fr), (fr[0].get('era') or '').replace('C2C_ERA_', '').title() if fr else ''))
    if rows:
        AREA_KEYS += page('A_' + code, title, intro, rows)

# ---- stories, re-homes, overview
STORY = collections.OrderedDict()
for t, (b, k, el) in ITEMS.items():
    if k == 'trigger' and b in hz_r8.STORY_BATCHES:
        STORY.setdefault(b, []).append(t)
srows = [P + '%s tells %d stories of the threads %s.' % (B(b), len(ts), ', '.join(
    hz_r8.THREADS[x][1] for x in hz_r8.STORY_BATCHES[b])) for b, ts in STORY.items()]
if srows:
    page('STORIES', 'Stories', 'Every thread has three true stories; they come one at a time, paced so that no two '
         'arrive on the same turn.', srows)
if REHOMES:
    page('REHOMES', 'Buildings that moved', 'Round 8 gives %d existing buildings and units the technology they belong '
         'to. Nothing is taken away: a building keeps its cost and all it does.' % len(REHOMES),
         [NL + BU + ' %s: %s instead of %s' % (L(r['type']), L(r['new_tech']), L(r['old_tech']) if (r['old_tech'] in PLAN or
                                                                                                r['old_tech'] in NAMES) else r['old_tech'])
          for r in REHOMES])
N_BLD = collections.Counter(cls_of(el) for t, (b, k, el) in ITEMS.items() if k == 'building')
OVERVIEW = ('Round 8 "Crescendo": every part of the game gets louder, and it ends in several finales. %d new technologies '
            'in %d threads and the roads of the destinies; %s ordinary buildings, %s National Wonders and %s World Wonders; '
            '%d units; %d promotions; %d civics; %d projects; %d stories.' % (
                len(TECHS8), sum(1 for b in hz_r8.THREADS if any(r.get('thread') == b for r in TECHS8.values())),
                n(N_BLD['building']), n(N_BLD['National Wonder']), n(N_BLD['World Wonder']),
                sum(1 for t, v in ITEMS.items() if v[1] == 'unit'), sum(1 for t, v in ITEMS.items() if v[1] == 'promotion'),
                sum(1 for t, v in ITEMS.items() if v[1] == 'civic'), sum(1 for t, v in ITEMS.items() if v[1] == 'project'),
                sum(len(v) for v in STORY.values())))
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
HINTS += [('KY', 'Round 8 adds four victories - the Voyage, the Garden, the Concord and the Chronicle - each won by '
                 'reaching all stations of its road; the Civilopedia pages "%s" describe them.' % TITLE),
          ('KY', 'The capstones of the threads count at the end: the first station of each destiny needs two of them.')]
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
    with io.open(path + '.tmp', 'w', encoding='ascii', newline='\n') as f:
        f.write(data)
    os.replace(path + '.tmp', path)
    print('wrote', rel(path))


def main():
    c = ['<?xml version="1.0"?>',
         '<!-- Horizons module, batch KY: player guide to round 8 "Crescendo" (Civilopedia, Concepts). Generated by tools/gen_ky.py -->',
         '<Civ4NewConceptInfos xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:noNamespaceSchemaLocation="..\\..\\Xml\\Schema\\Caveman2Cosmos.xsd">',
         '\t<NewConceptInfos>']
    t = ["<?xml version='1.0' encoding='UTF-8'?>",
         '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for key, title, body in PAGES:
        k = 'CRESCENDO_' + key
        c += ['\t\t<NewConceptInfo>', '\t\t\t<Type>CONCEPT_HZ_%s</Type>' % k, '\t\t\t<Description>TXT_KEY_CONCEPT_HZ_%s</Description>' % k,
              '\t\t\t<Civilopedia>TXT_KEY_CONCEPT_HZ_%s_PEDIA</Civilopedia>' % k, '\t\t</NewConceptInfo>']
        t += ['\t<TEXT>', '\t\t<Tag>TXT_KEY_CONCEPT_HZ_%s</Tag>' % k, '\t\t<English>%s</English>' % clean(title), '\t</TEXT>',
              '\t<TEXT>', '\t\t<Tag>TXT_KEY_CONCEPT_HZ_%s_PEDIA</Tag>' % k, '\t\t<English>%s</English>' % clean(body), '\t</TEXT>']
    c += ['\t</NewConceptInfos>', '</Civ4NewConceptInfos>', '']
    h = ['<?xml version="1.0"?>', '<!-- Horizons module, batch KY: loading-screen hints of round 8 "Crescendo". Generated by tools/gen_ky.py -->',
         '<Civ4Hints xmlns="x-schema:../../XML/Schema/C2C_CIV4GameInfoSchema.xml">', '\t<HintInfos>']
    for i, (b, s) in enumerate(HINTS, 1):
        h += ['\t\t<HintInfo>', '\t\t\t<Description>TXT_KEY_HZ_CRESCENDO_HINT_%d</Description>' % i, '\t\t</HintInfo>']
        t += ['\t<TEXT>', '\t\t<Tag>TXT_KEY_HZ_CRESCENDO_HINT_%d</Tag>' % i, '\t\t<English>%s</English>' % clean(s), '\t</TEXT>']
    h += ['\t</HintInfos>', '</Civ4Hints>', '']
    by_unit = collections.OrderedDict()
    for b, unit, nm, key in GP_ROWS:
        by_unit.setdefault(unit, []).append(key)
        t += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % key, '\t\t<English>%s</English>' % clean(nm), '\t</TEXT>']
    t += ['</Civ4GameText>', '']
    zp = os.path.join(OUT_M, 'zDepend_Horizons_KY_CIV4UnitInfos.xml')
    if GP_ROWS:
        u = ["<?xml version='1.0' encoding='UTF-8'?>",
             '<!-- Horizons module, batch KY: great-person names of the people of round 8 (the batches\' gp_names tables).',
             '     Merge entries (Type + UniqueNames + restated FormationType) as zDepend_Horizons_TY_CIV4UnitInfos.xml. Generated by tools/gen_ky.py -->',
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
    write(os.path.join(OUT_M, 'Horizons_KY_CIV4NewConceptInfos.xml'), c)
    write(os.path.join(OUT_M, 'Horizons_KY_CIV4Hints.xml'), h)
    write(os.path.join(OUT_T, 'Horizons_KY_CIV4GameText.xml'), t)
    notes = ['# Batch KY - the guide to round 8 "Crescendo" (generated by tools/gen_ky.py; do not edit by hand)', '',
             'Pages under Concepts, "%s 1" to "%s %d"; %d loading-screen hints; %d great-person names (%d left out). '
             'Everything is read from the plan, the staged batches and the accepted re-homes at run time.' % (
                 TITLE, TITLE, len(PAGES), len(HINTS), len(GP_ROWS), len(GP_DROPPED)), '',
             '| page | key | characters |', '|---|---|---|']
    notes += ['| %s | %s | %s |' % (tt, k, n(len(body))) for k, tt, body in PAGES]
    notes += ['', '## Great-person names left out', ''] + (['* %s (%s): %s' % (nm, b, why) for b, nm, why in GP_DROPPED] or ['none'])
    write(os.path.join(KY, 'notes_KY.md'), notes + [''])
    print('%d pages (threads %d, destinies %d, areas %d), %d hints, %d great-person names (%d left out), %d re-homes listed'
          % (len(PAGES), len(THREAD_KEYS), len(DESTINY_KEYS), len(AREA_KEYS), len(HINTS), len(GP_ROWS), len(GP_DROPPED),
             len(REHOMES)))


if __name__ == '__main__':
    main()
