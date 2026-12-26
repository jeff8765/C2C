# -*- coding: utf-8 -*-
"""Generates batch KZ: the in-game guide to round 11 "Grandeur" (Civilopedia, Concepts, "Grandeur 1" ... "Grandeur n")
and its loading-screen hints - in the manner of round 9's tools/gen_bk.py and round 8's tools/gen_ky.py (tools-B,
2026-11-28).

    python tools/gen_kz.py            (no arguments; tools/assemble.py runs it whenever a round-11 batch is staged)

Reads, AT RUN TIME, everything it describes (nothing is copied into this script; re-run it after any batch changes):
    content/r11/BATCHES_R11.tsv              the registry (threads, groups, titles; "dropped" rows left out)
    content/r11/TECH_PLAN_R11.tsv / TECH_DRAFT_R11.tsv   the round-11 technologies (tools/hz_r11.py; a technology
                                             the plan has not placed yet is named without a link and "column to come")
    content/r11/names_existing_r11.tsv       display names of live Types (technologies, live civic categories)
    content/r11/weave/grid_after.tsv         the live columns after the weave (the language ladder's order)
    tools/language_ladder.py                 the core language civics' gold / research of decision 6.4 (the v2 column)
    staging/<B>/ of every staged round-11 batch: module XML, GameText, hints_<B>.json; staging/LG's HzGrandeurData.py
and writes
    staging/KZ/Modules/Horizons/Horizons_KZ_CIV4NewConceptInfos.xml   pages: an overview with an index; the threads
                                         (technologies in column order, capstone, what the thread batch stages); the
                                         Ages of Glory (batch LG); the civics (the three new categories, the new civics
                                         in live categories, the language ladder of decisions 1 and 6.4); the rest of
                                         the round by kind (units, promotions, wonders, projects, great companies,
                                         stories, map resources, improvements) with counts and, where few, every item
    staging/KZ/Modules/Horizons/Horizons_KZ_CIV4Hints.xml              the batches' hints_<B>.json and the guide's own
    staging/KZ/XML/GameText/Modules/Horizons/Horizons_KZ_CIV4GameText.xml
    staging/KZ/notes_KZ.md
A name, a text or a Type that cannot be resolved stops the run (nothing is left out silently).
"""
import collections, csv, io, json, os, re, sys
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hz_r11       # noqa: E402  the round's registry, plan / draft, fixed Types

HZ = os.path.dirname(HERE)
STAGING = hz_r11.STAGING
R11 = hz_r11.R11
KZ = os.path.join(STAGING, 'KZ')
OUT_M = os.path.join(KZ, 'Modules', 'Horizons')
OUT_T = os.path.join(KZ, 'XML', 'GameText', 'Modules', 'Horizons')
PAGE_LIMIT = 8000
TITLE = 'Grandeur'
KIND = (('_civ4buildinginfos.xml', 'building'), ('_civ4unitinfos.xml', 'unit'), ('_civ4promotioninfos.xml', 'promotion'),
        ('_civ4civicinfos.xml', 'civic'), ('_civ4civicoptioninfos.xml', 'option'), ('_civ4projectinfo.xml', 'project'),
        ('_civ4corporationinfo.xml', 'corporation'), ('_civ4bonusinfos.xml', 'bonus'),
        ('_civ4improvementinfos.xml', 'improvement'), ('_civ4eventtriggerinfos.xml', 'trigger'))
ERA_ORDER = ['PREHISTORIC', 'ANCIENT', 'CLASSICAL', 'MEDIEVAL', 'RENAISSANCE', 'INDUSTRIAL', 'ATOMIC', 'INFORMATION',
             'NANOTECH', 'TRANSHUMAN', 'STELLAR', 'GALACTIC']


def die(msg):
    raise SystemExit('gen_kz: ' + msg)


def rel(p):
    return os.path.relpath(p, HZ)


def parse(path):
    try:
        return etree.parse(path, etree.XMLParser(remove_comments=True, recover=True)).getroot()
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


def num(el, name, default=0):
    try:
        return int(float(kidtxt(el, name, str(default))))
    except ValueError:
        return default


def ints(el, name):
    c = kid(el, name)
    out = []
    for x in (list(c) if c is not None else []):
        try:
            out.append(int(float((x.text or '0').strip())))
        except ValueError:
            out.append(0)
    return out


# ------------------------------------------------------------------------------------------------ what the round holds
ACTIVE, DROPPED = hz_r11.load_registry()
BATCHES = [b for b in ACTIVE if b != 'KZ' and (os.path.isdir(os.path.join(STAGING, b, 'Modules')) or
                                               os.path.isdir(os.path.join(STAGING, b, 'XML')))]
GROUP = dict((b, v['group']) for b, v in ACTIVE.items())
TEXT = {}
for b in BATCHES:
    for base, dirs, files in os.walk(os.path.join(STAGING, b, 'XML')):
        for f in sorted(files):
            if f.lower().endswith('.xml') and 'gametext' in f.lower():
                for t in parse(os.path.join(base, f)).iter():
                    if ln(t) == 'TEXT':
                        en = kid(t, 'English')
                        if kidtxt(t, 'Tag') and en is not None:
                            TEXT[kidtxt(t, 'Tag')] = ''.join(en.itertext()).strip()
NAMES = {}
for r in hz_r11.read_tsv(hz_r11.NAMES) or []:
    t, nm = (r.get('type') or '').strip(), (r.get('name') or '').strip()
    if t and nm and r.get('dead') != 'not-loaded':
        NAMES.setdefault(t, nm)
# round 12 (r12-tools, 2026-12-01): a round-11 item re-homed onto a round-12 technology (tools/rehome_r12.py: Polder,
# the Super-Greenhouse Works) carries that technology only inside an assembly with Act I (assemble.py applies the marks
# there and puts staging back afterwards) - then batch KT is installed with it, so its name and link are right. Names
# from KT's staged text (TXT_KEY_<type>), else content/r12/plan/tech_types_KT.tsv. Without the marks nothing names them.
_R12_KT = os.path.join(STAGING, 'KT')
if os.path.isdir(os.path.join(_R12_KT, 'XML')):        # KT stages texts only (its technologies come from the weave)
    for base, dirs, files in os.walk(os.path.join(_R12_KT, 'XML')):
        for f in sorted(files):
            if f.lower().endswith('.xml') and 'gametext' in f.lower():
                for t in parse(os.path.join(base, f)).iter():
                    if ln(t) == 'TEXT' and (kidtxt(t, 'Tag') or '').startswith('TXT_KEY_TECH_HZ_') and kid(t, 'English') is not None:
                        typ = kidtxt(t, 'Tag')[len('TXT_KEY_'):]
                        if not typ.endswith(('_PEDIA', '_QUOTE', '_HELP', '_STRATEGY')):
                            NAMES.setdefault(typ, ''.join(kid(t, 'English').itertext()).strip())
    _kt_tsv = os.path.join(HZ, 'content', 'r12', 'plan', 'tech_types_KT.tsv')
    for r in (hz_r11.read_tsv(_kt_tsv) if os.path.isfile(_kt_tsv) else None) or []:
        if (r.get('type') or '').startswith('TECH_') and (r.get('name') or '').strip():
            NAMES.setdefault(r['type'].strip(), r['name'].strip())
ITEMS = collections.OrderedDict()      # Type -> (batch, kind, element)
for b in BATCHES:
    d = os.path.join(STAGING, b, 'Modules', 'Horizons')
    for f in sorted(os.listdir(d)) if os.path.isdir(d) else []:
        low = f.lower()
        k = [kk for suf, kk in KIND if low.endswith(suf)]
        if not k or low.startswith('zdepend'):
            continue
        root = parse(os.path.join(d, f))
        for lst in root:
            for el in lst:
                if isinstance(el.tag, str) and kid(el, 'Type') is not None:
                    if k[0] != 'trigger' and not kidtxt(el, 'Description'):
                        continue
                    ITEMS.setdefault(kidtxt(el, 'Type'), (b, k[0], el))

# the technologies: placed (plan) and not yet placed (draft, by its batch column)
TECHS, TSRC = hz_r11.load_tech_plan()
FINAL = hz_r11.plan_is_final()
DRAFT_BATCH = {}
for r in hz_r11.read_tsv(hz_r11.DRAFT) or []:
    if (r.get('type') or '').startswith('TECH_'):
        DRAFT_BATCH[r['type']] = (r.get('batch') or '').strip()


def thread_of_tech(t):
    p = TECHS[t]
    th = p.get('thread', '')
    return th if th in ACTIVE else DRAFT_BATCH.get(t, '')


def placed(t):
    return t in TECHS and TECHS[t]['state'] == 'final' and TECHS[t].get('x') is not None


def txt(key, what):
    if key in TEXT:
        return TEXT[key]
    die('text %s (%s) is defined by no staged round-11 batch' % (key, what))


def name(t):
    if t in ITEMS:
        return txt(kidtxt(ITEMS[t][2], 'Description'), t)
    if t in TECHS:
        return TEXT.get('TXT_KEY_' + t) or TECHS[t]['name']
    if t in NAMES:
        return NAMES[t]
    die('no display name for %s' % t)


def first_sentence(key):
    s = re.sub(r'\[[A-Z_]+(?:=[^\]]*)?\]|\[\\[A-Z]+\]', '', TEXT.get(key, '')).strip()
    m = re.match(r'(.+?[.!?])(\s|$)', s)
    s = m.group(1) if m else s
    return s if len(s) <= 220 else s[:217].rsplit(' ', 1)[0] + ' ...'


def L(t, label=None):
    """a link - only to a Type the game will have (staged item, live Type, placed round-11 technology)"""
    lab = name(t) if label is None else label
    if t in TECHS and not placed(t):
        return lab
    return '[LINK=%s]%s[\\LINK]' % (t, lab)


def B(s):
    return '[BOLD]%s[\\BOLD]' % s


P, NL, BU = '[PARAGRAPH:2]', '[NEWLINE]', '[ICON_BULLET]'


def n(v):
    return '{:,}'.format(v)


def plural(k, one, many=None):
    return one if k == 1 else (many or one + 's')


def cls_of(el):
    if kidtxt(el, 'iMaxGlobalInstances') == '1':
        return 'World Wonder'
    if kidtxt(el, 'iMaxPlayerInstances') == '1':
        return 'National Wonder'
    return 'building'


def tech_of(el):
    return kidtxt(el, 'PrereqTech') or kidtxt(el, 'TechPrereq')


def of_batch(b, kind):
    return [t for t, (bb, k, el) in ITEMS.items() if bb == b and k == kind]


def of_group(group, kind):
    return [t for t, (bb, k, el) in ITEMS.items() if GROUP.get(bb) == group and k == kind]


def item_line(t, bold=False):
    b, kind, el = ITEMS[t]
    bits = [cls_of(el)] if kind == 'building' else [kind]
    tech = tech_of(el)
    if tech and tech != 'NONE':
        bits.append(L(tech) if (tech in TECHS or tech in NAMES or tech in ITEMS) else tech)
    s = first_sentence(kidtxt(el, 'Strategy')) or first_sentence(kidtxt(el, 'Help'))
    lab = B(L(t)) if bold else L(t)
    return NL + BU + ' %s (%s)%s' % (lab, ', '.join(bits), (': ' + s) if s else '')


# ------------------------------------------------------------------------------------------------ pages
PAGES, ENTRIES = [], {}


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
    return '[LINK=CONCEPT_HZ_GRANDEUR_%s]{{N:%s}}[\\LINK]' % (key, key)


# ---- the threads
FIXED = hz_r11.fixed_types()
THREADS = [b for b, v in ACTIVE.items() if v['group'] == 'thread']
rows = []
n_thread_techs = 0
for b in THREADS:
    w = hz_r11.thread_word(ACTIVE[b]['title'])
    ts = [t for t in TECHS if thread_of_tech(t) == b]
    ts.sort(key=lambda t: (0 if placed(t) else 1, TECHS[t].get('x') or 0, TECHS[t].get('y') or 0, name(t)))
    n_thread_techs += len(ts)
    cap = 'BUILDING_HZ_CAPSTONE_' + w
    staged = b in BATCHES
    title = ACTIVE[b]['title']
    # the domain: the registry's note (in rows whose status lost its tab - "chosenart of war: ..." - the status's tail)
    dom = ACTIVE[b]['note'].strip() or re.sub(r'^(chosen|planned|staged|done)', '', ACTIVE[b]['status'].strip())
    row = P + B(title[0].upper() + title[1:]) + ((' - %s.' % dom.strip().rstrip('.')) if dom.strip() else '')
    if ts:
        row += NL + 'Technologies: ' + ', '.join(L(t) + ('' if placed(t) else ' (column to come)') for t in ts) + '.'
    if cap in ITEMS:
        el = ITEMS[cap][2]
        row += NL + 'Capstone: ' + L(cap) + ' (%s)' % (L(tech_of(el)) if tech_of(el) else 'no technology')
        s = first_sentence(kidtxt(el, 'Strategy'))
        row += (': ' + s) if s else '.'
    elif staged:
        row += NL + 'Capstone: not staged yet.'
    if staged:
        bl = of_batch(b, 'building')
        nw = sum(1 for t in bl if cls_of(ITEMS[t][2]) == 'National Wonder')
        ww = sum(1 for t in bl if cls_of(ITEMS[t][2]) == 'World Wonder')
        un = of_batch(b, 'unit')
        cv = of_batch(b, 'civic')
        bits = ['%d %s' % (len(bl) - nw - ww, plural(len(bl) - nw - ww, 'building'))]
        if nw:
            bits.append('%d National %s' % (nw, plural(nw, 'Wonder')))
        if ww:
            bits.append('%d World %s' % (ww, plural(ww, 'Wonder')))
        if un:
            bits.append('%d %s' % (len(un), plural(len(un), 'unit')))
        if cv:
            bits.append('%d %s' % (len(cv), plural(len(cv), 'civic')))
        row += NL + 'The thread brings ' + ', '.join(bits) + '.'
    else:
        row += NL + 'The thread\'s buildings are not staged yet.'
    rows.append(row)
THREAD_KEYS = page('THREADS', 'The thirty threads', (
    'Round 11 weaves %d new technologies into the tree, in %d threads: each thread follows one part of human life - war, '
    'crafts, trade, the city, the sea, the body, the sky - from its beginnings to the far future. Its technologies sit '
    'in their eras like any other; the buildings, wonders and units of the thread arrive with them. The last building of '
    'a thread, its capstone, needs several of the thread\'s buildings in the city and is worth a great deal; building it '
    'begins an Age of Glory (next page). Nothing of round 11 is available before the late Ancient era (the round starts '
    'after column 24 of the tree).%s' % (n_thread_techs, len(THREADS), '' if FINAL else
                                         ' Technologies marked "column to come" are not yet placed in the tree.')), rows)

# ---- the Ages of Glory (batch LG)
AGE_KEYS = []
if 'LG' in BATCHES:
    data = os.path.join(STAGING, 'LG', 'Python', 'Contrib', 'HzGrandeurData.py')
    caps = len(set(re.findall(r'BUILDING_HZ_[A-Z0-9_]+', io.open(data, encoding='utf-8').read().split('STORIES', 1)[0]))) \
        if os.path.isfile(data) else 0
    AGE_KEYS = page('AGES', 'Ages of Glory', (
        'When a civilization completes the capstone of a thread, an Age of that thread begins there ("The Age of the '
        'Kiln has begun in America."). The builder gets a golden age of a third of its normal length, at least four '
        'turns - eight at Snail speed; a golden age already running is lengthened instead. Every civilization that has '
        'met the builder hears of it; no popup interrupts the turn.' + P +
        'Each capstone gives its Age once per civilization. %s capstones count - those of rounds 7 and 8 too: a game '
        'that already holds older capstones proclaims them one per turn, never several at once. The computer players '
        'follow the same rules.' % (n(caps) if caps else 'The')), [])

# ---- the civics
CIV_KEYS = []
OPTS = [t for t, (b, k, el) in ITEMS.items() if k == 'option']
rows = []
for o in OPTS:
    cs = [t for t, (b, k, el) in ITEMS.items() if k == 'civic' and kidtxt(el, 'CivicOptionType') == o]
    row = P + B(name(o)) + ' - a new civic category: %d %s.' % (len(cs), plural(len(cs), 'civic'))
    for t in cs:
        row += item_line(t)
    rows.append(row)
live_cat = collections.OrderedDict()
for t, (b, k, el) in ITEMS.items():
    if k == 'civic' and kidtxt(el, 'CivicOptionType') not in OPTS:
        live_cat.setdefault(kidtxt(el, 'CivicOptionType'), []).append(t)
if live_cat:
    row = P + B('New civics in the categories the game has') + ': %d.' % sum(len(v) for v in live_cat.values())
    for o, cs in live_cat.items():
        row += NL + BU + ' %s: %s' % (name(o) if o in NAMES or o in ITEMS else o, ', '.join(L(t) for t in cs))
    rows.append(row)
# the language ladder (decisions 1 and 6.4): core civics from tools/language_ladder.py (v2), pack and new rungs staged
GRID = dict((r['type'], hz_r11._int(r.get('x_new'))) for r in hz_r11.read_tsv(os.path.join(R11, 'weave', 'grid_after.tsv')) or []
            if r.get('type'))
LADDER_ROWS = []
try:
    import language_ladder as LL
    for typ, old, v1, ce, v2 in LL.LADDER:
        LADDER_ROWS.append((typ, v2[0], v2[1], 'core'))
except Exception as e:      # the tool is a shared one: say so, never guess numbers
    die('tools/language_ladder.py cannot be read for the ladder (%s)' % e)


def staged_language(roots):
    out = []
    for b in roots:
        d = os.path.join(STAGING, b, 'Modules', 'Horizons')
        for f in sorted(os.listdir(d)) if os.path.isdir(d) else []:
            if f.lower().endswith('_civ4civicinfos.xml') and not f.lower().startswith('zdepend'):
                for lst in parse(os.path.join(d, f)):
                    for el in lst:
                        if isinstance(el.tag, str) and kidtxt(el, 'CivicOptionType') == 'CIVICOPTION_LANGUAGE':
                            cm = ints(el, 'CommerceModifiers') + [0, 0]
                            out.append((kidtxt(el, 'Type'), cm[0], cm[1], b, kidtxt(el, 'TechPrereq'), el))
    return out


lang = staged_language(['TI', 'VB'] + [b for b in BATCHES if GROUP.get(b) == 'civics'])
civic_tech = {}
for typ, g, r, b, tech, el in lang:
    LADDER_ROWS.append((typ, g, r, b))
    civic_tech[typ] = tech
    if typ not in ITEMS and b in ('TI', 'VB'):
        NAMES.setdefault(typ, TEXT.get(kidtxt(el, 'Description')) or typ)
for typ, g, r, b in LADDER_ROWS:
    if typ not in civic_tech:
        civic_tech[typ] = ''
CORE_TECH = {'CIVIC_NATIVE_LANGUAGE': 'TECH_LANGUAGE', 'CIVIC_TRADE_LANGUAGE': 'TECH_TRADE', 'CIVIC_INTERPRETERS': 'TECH_WRITING',
             'CIVIC_CODIFIED': 'TECH_COMPULSORY_EDUCATION', 'CIVIC_WORLD_LANGUAGE': 'TECH_GLOBALIZATION',
             'CIVIC_UNIVERSAL_TRANSLATOR': 'TECH_UNIVERSAL_TRANSLATOR', 'CIVIC_TELEPATHIC': 'TECH_MIND_UPLOADING',
             'CIVIC_XENOSEMIOTIC': 'TECH_ASTROANTHROPOLOGY'}       # DECISIONS_R11 1 (the live technologies)


def tech_col(typ):
    t = civic_tech.get(typ) or CORE_TECH.get(typ, '')
    if t in TECHS and TECHS[t].get('x') is not None:
        return TECHS[t]['x']
    return GRID.get(t)


ladder = sorted(LADDER_ROWS, key=lambda x: (tech_col(x[0]) if tech_col(x[0]) is not None else 999, x[1], x[2]))
lrow = P + B('The language ladder') + ': every language civic is a clear step up in gold and research from the one ' \
    'before it (the player\'s wish of this round). Gold / research in percent, empire-wide:'
for typ, g, r, b in ladder:
    nm = L(typ) if (typ in ITEMS or typ in NAMES) else typ
    lrow += NL + BU + ' %s: +%d gold, +%d research' % (nm, g, r)
bad = [(a, c) for a, c in zip(ladder, ladder[1:]) if not (c[1] > a[1] and c[2] > a[2])]
if bad:
    print('  WARNING: the language ladder does not rise at every rung: %s' % '; '.join('%s %d/%d -> %s %d/%d' % (
        a[0], a[1], a[2], c[0], c[1], c[2]) for a, c in bad))
rows.append(lrow)
if rows:
    CIV_KEYS = page('CIVICS', 'Civics', (
        'Round 11 adds three civic categories and new civics in the categories the game has, and re-spaces the '
        'language civics into a ladder.'), rows)

# ---- the rest by kind
KIND_KEYS = []
rows = []
units = of_group('units', 'unit') + [t for b in THREADS for t in of_batch(b, 'unit')]
if units:
    rows.append(P + B('Units') + ': %d new units - %d in the unit-line batches, %d from the threads. They fill gaps in the '
                'lines of the game, from the Ancient era to the Stellar, at sea and in the air too.'
                % (len(units), len(of_group('units', 'unit')), len(units) - len(of_group('units', 'unit'))))
promos = [t for t, (b, k, el) in ITEMS.items() if k == 'promotion']
if promos:
    trad = [t for t in promos if t.startswith('PROMOTION_HZ_TRADITION_')]
    rows.append(P + B('Promotions') + ': %d, among them %d traditions - one for each thread\'s capstone, given to the units '
                'trained where it stands.' % (len(promos), len(trad)))
wonders = [t for t in of_group('wonders', 'building')]
if wonders:
    per = collections.OrderedDict((b, len(of_batch(b, 'building'))) for b in ACTIVE if GROUP.get(b) == 'wonders' and b in BATCHES)
    rows.append(P + B('World Wonders of every land') + ': %d - %s.' % (len(wonders), '; '.join(
        '%d %s' % (k, ACTIVE[b]['title']) for b, k in per.items())))
for kind, label, intro in (('project', 'Projects', 'great undertakings of a whole civilization'),
                           ('corporation', 'Great companies', 'founded by a great merchant or engineer in a headquarters')):
    ts = [t for t, (b, k, el) in ITEMS.items() if k == kind]
    if ts:
        row = P + B(label) + ': %d, %s.' % (len(ts), intro)
        for t in ts:
            row += item_line(t)
        rows.append(row)
stories = [t for t, (b, k, el) in ITEMS.items() if k == 'trigger' and GROUP.get(b) == 'stories']
if stories:
    rows.append(P + B('Stories') + ': %d stories and quests, spread over the eras; they come one at a time, on their own '
                'turns, so that they never crowd those of earlier rounds.' % len(stories))
res = [t for t, (b, k, el) in ITEMS.items() if k == 'bonus']
if res:
    row = P + B('Map resources') + ': %d.' % len(res)
    for t in res:
        row += NL + BU + ' %s (revealed by %s)' % (L(t), L(kidtxt(ITEMS[t][2], 'TechReveal'))
                                                   if kidtxt(ITEMS[t][2], 'TechReveal') else 'no technology')
    if 'LG' in BATCHES:
        row += NL + 'In a game that was already running when round 11 came, prospectors place them once on the map.'
    rows.append(row)
imps = [t for t, (b, k, el) in ITEMS.items() if k == 'improvement']
if imps:
    row = P + B('Tile improvements') + ': %d, each a primary improvement of its own tile.' % len(imps)
    for t in imps:
        row += item_line(t)
    rows.append(row)
if rows:
    KIND_KEYS = page('MORE', 'Units, wonders and more', '', rows)

N_BLD = collections.Counter(cls_of(el) for t, (b, k, el) in ITEMS.items() if k == 'building')
OVERVIEW = ('Round 11 "Grandeur" makes the whole game grander: %d new technologies in %d threads, %s buildings, %s National '
            'Wonders and %s World Wonders, %d units, %d civics in %d new and the existing categories, and more - all of it '
            'after the late Ancient era, so that a game already running meets it ahead. Its centre is the thread: a '
            'line of technologies, buildings and wonders that ends in a capstone and an Age of Glory.' % (
                n_thread_techs, len(THREADS), n(N_BLD['building']), n(N_BLD['National Wonder']), n(N_BLD['World Wonder']),
                len(units), sum(1 for v in ITEMS.values() if v[1] == 'civic'), len(OPTS)))
index = [NL + BU + ' ' + ref(k) + ' ' + t for k, t, body in PAGES]
PAGES.insert(0, ['OVERVIEW', 'The round', OVERVIEW + P + 'Pages:' + ''.join(index)])
if len(PAGES[0][2]) > PAGE_LIMIT:
    die('the overview is longer than the page limit')
for i, p in enumerate(PAGES, 1):
    p[1] = '%s %d - %s' % (TITLE, i, p[1])
NUM = dict((p[0], p[1].split(' - ')[0]) for p in PAGES)
for p in PAGES:
    p[2] = re.sub(r'\{\{N:(\w+)\}\}', lambda m: NUM.get(m.group(1)) or die('link to unknown page %s' % m.group(1)), p[2])

# ---- hints
HINTS = []
for b in BATCHES:
    p = os.path.join(STAGING, b, 'hints_%s.json' % b)
    if os.path.isfile(p):
        hs = json.load(io.open(p, encoding='utf-8'))
        if not isinstance(hs, list) or not all(isinstance(h, str) for h in hs):
            die('%s is not a JSON list of strings' % rel(p))
        HINTS += [(b, h.strip()) for h in hs if h.strip()]
HINTS.append(('KZ', 'A thread ends in a capstone: build it and an Age of Glory begins in your civilization.'))
HINTS.append(('KZ', 'Every language civic of round 11 brings more gold and research than the one before it.'))
HINTS.append(('KZ', 'The Civilopedia pages "%s" list everything round 11 adds.' % TITLE))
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
         '<!-- Horizons module, batch KZ: player guide to round 11 "Grandeur" (Civilopedia, Concepts). Generated by tools/gen_kz.py -->',
         '<Civ4NewConceptInfos xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:noNamespaceSchemaLocation="..\\..\\Xml\\Schema\\Caveman2Cosmos.xsd">',
         '\t<NewConceptInfos>']
    t = ["<?xml version='1.0' encoding='UTF-8'?>",
         '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for key, title, body in PAGES:
        k = 'GRANDEUR_' + key
        c += ['\t\t<NewConceptInfo>', '\t\t\t<Type>CONCEPT_HZ_%s</Type>' % k, '\t\t\t<Description>TXT_KEY_CONCEPT_HZ_%s</Description>' % k,
              '\t\t\t<Civilopedia>TXT_KEY_CONCEPT_HZ_%s_PEDIA</Civilopedia>' % k, '\t\t</NewConceptInfo>']
        t += ['\t<TEXT>', '\t\t<Tag>TXT_KEY_CONCEPT_HZ_%s</Tag>' % k, '\t\t<English>%s</English>' % clean(title), '\t</TEXT>',
              '\t<TEXT>', '\t\t<Tag>TXT_KEY_CONCEPT_HZ_%s_PEDIA</Tag>' % k, '\t\t<English>%s</English>' % clean(body), '\t</TEXT>']
    c += ['\t</NewConceptInfos>', '</Civ4NewConceptInfos>', '']
    h = ['<?xml version="1.0"?>', '<!-- Horizons module, batch KZ: loading-screen hints of round 11 "Grandeur". Generated by tools/gen_kz.py -->',
         '<Civ4Hints xmlns="x-schema:../../XML/Schema/C2C_CIV4GameInfoSchema.xml">', '\t<HintInfos>']
    for i, (b, s) in enumerate(HINTS, 1):
        h += ['\t\t<HintInfo>', '\t\t\t<Description>TXT_KEY_HZ_GRANDEUR_HINT_%d</Description>' % i, '\t\t</HintInfo>']
        t += ['\t<TEXT>', '\t\t<Tag>TXT_KEY_HZ_GRANDEUR_HINT_%d</Tag>' % i, '\t\t<English>%s</English>' % clean(s), '\t</TEXT>']
    h += ['\t</HintInfos>', '</Civ4Hints>', '']
    t += ['</Civ4GameText>', '']
    write(os.path.join(OUT_M, 'Horizons_KZ_CIV4NewConceptInfos.xml'), c)
    write(os.path.join(OUT_M, 'Horizons_KZ_CIV4Hints.xml'), h)
    write(os.path.join(OUT_T, 'Horizons_KZ_CIV4GameText.xml'), t)
    notes = ['# Batch KZ - the guide to round 11 "Grandeur" (generated by tools/gen_kz.py; do not edit by hand)', '',
             'Pages under Concepts, "%s 1" to "%s %d"; %d loading-screen hints. Everything is read from the staged '
             'round-11 batches (%s), the registry and the technology plan (%s%s) at run time; run `python tools/gen_kz.py` '
             'again after any of them changes (assemble.py does).' % (
                 TITLE, TITLE, len(PAGES), len(HINTS), ' '.join(BATCHES), TSRC, '' if FINAL else ', NOT final'), '',
             '| page | key | characters |', '|---|---|---|']
    notes += ['| %s | %s | %s |' % (tt, k, n(len(body))) for k, tt, body in PAGES]
    write(os.path.join(KZ, 'notes_KZ.md'), notes + [''])
    write(os.path.join(KZ, 'art_KZ.tsv'), ['id\tkind\tsubject\tbrief', ''])
    print('%d pages (threads %d, ages %d, civics %d, more %d), %d hints; %d staged round-11 batches read; plan %s'
          % (len(PAGES), len(THREAD_KEYS), len(AGE_KEYS), len(CIV_KEYS), len(KIND_KEYS), len(HINTS), len(BATCHES),
             hz_r11.plan_state()))


if __name__ == '__main__':
    main()
