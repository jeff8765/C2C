# -*- coding: utf-8 -*-
"""Checker of batch TY (round 7 guide). Independent of tools/gen_ty.py: it does not import it. It reads the WRITTEN
files of batch TY with regular expressions and the staged round-7 batches and the plan with a real XML parser (through
tools/hz_r7.py for the plan), and checks the one against the other.

    python staging/TY/_work/verify_ty.py

Checks
  1. files: present, ASCII, every GameText key once; every English text free of percent signs and of < > & other than
     numeric character entities; markup only BOLD / LINK / NEWLINE / PARAGRAPH:2 / ICON_BULLET / SPACE.
  2. pages: every concept has its title and page text; titles run "Tapestry 1 - ..." to "Tapestry n - ..." in file
     order; no page longer than PAGE_LIMIT; every [LINK=...] resolves (a Tapestry concept, a technology of the plan,
     a staged round-7 Type or a Type of the game in names_existing_r7.tsv / tech_graph.tsv).
  3. entries: a bold entry "[BOLD][LINK=Type]" lists a thing. Every technology of the plan, every staged building and
     wonder of the 19 threads, every civic, every map resource with the buildings that use it (batch TR) and every
     re-home (content/r7/rehome_accepted.tsv, else the batches' building and unit rows) is listed exactly once, on the
     page it belongs to (its thread's pages; Civics; Resources); nothing else is listed.
  4. hints: numbered from 1, each with its text, no two alike; every hint of every staged round-7 hints_<B>.json is
     among them.
  5. names: the merge file names only great-person units, every key once, every key has its text; every name of every
     staged round-7 gp_names_<B>.tsv is written or left out with its reason in notes_TY.md; no written name is already
     a name in the game (names_existing_r7.tsv, rows of round-7 batches ignored) and none is written twice.
  6. the stories page counts every staged story trigger.
"""
import glob, io, json, os, re, sys
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
TY = os.path.dirname(HERE)
ST = os.path.dirname(TY)
HZ = os.path.dirname(ST)
sys.path.insert(0, os.path.join(HZ, 'tools'))
import hz_r7      # noqa: E402

PAGE_LIMIT = 8000
FAIL, N = [], [0]


def check(ok, msg):
    N[0] += 1
    if not ok:
        FAIL.append(msg)
    return ok


def read(p):
    with io.open(p, encoding='utf-8') as f:
        return f.read()


def ln(e):
    return e.tag.rsplit('}', 1)[-1] if isinstance(e.tag, str) else None


def xml(p):
    return etree.parse(p, etree.XMLParser(remove_comments=True)).getroot()


def kidtxt(e, name):
    for c in e:
        if ln(c) == name:
            return (c.text or '').strip()
    return ''


def staged(batch, suffix, node):
    out = []
    for p in sorted(glob.glob(os.path.join(ST, batch, 'Modules', 'Horizons', '*' + suffix))):
        if not os.path.basename(p).lower().startswith('zdepend'):
            out += [e for e in xml(p).iter() if ln(e) == node]
    return out


def norm(s):
    return re.sub(r'[^a-z0-9]', '', s.lower())


def unescape(s):
    return re.sub(r'&#(\d+);', lambda m: chr(int(m.group(1))), s)


# ------------------------------------------------------------------------------------------------ 1. files
M = os.path.join(TY, 'Modules', 'Horizons')
F_CON = os.path.join(M, 'Horizons_TY_CIV4NewConceptInfos.xml')
F_HINT = os.path.join(M, 'Horizons_TY_CIV4Hints.xml')
F_UNIT = os.path.join(M, 'zDepend_Horizons_TY_CIV4UnitInfos.xml')
F_TEXT = os.path.join(TY, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_TY_CIV4GameText.xml')
F_NOTES = os.path.join(TY, 'notes_TY.md')
for p in (F_CON, F_HINT, F_UNIT, F_TEXT, F_NOTES):
    if not check(os.path.isfile(p), 'missing %s' % p):
        print('\n'.join(FAIL))
        sys.exit(1)
    raw = open(p, 'rb').read()
    try:
        raw.decode('ascii')
        check(True, '')
    except UnicodeDecodeError as e:
        check(False, '%s: not ASCII at byte %d' % (os.path.basename(p), e.start))
    try:
        if p.endswith('.xml'):
            etree.fromstring(raw)
        check(True, '')
    except etree.XMLSyntaxError as e:
        check(False, '%s: not well-formed XML (%s)' % (os.path.basename(p), e))

TEXT = {}
pairs = re.findall(r'<Tag>([^<]+)</Tag>\s*<English>(.*?)</English>', read(F_TEXT), re.S)
for tag, en in pairs:
    check(tag not in TEXT, 'text key %s written twice' % tag)
    TEXT[tag] = en
    check('%' not in en, '%s: percent sign' % tag)
    check(not re.search(r'&(?!#\d+;)', en) and '<' not in en and '>' not in en, '%s: a raw < > or & in the text' % tag)
    bad = set(re.findall(r'\[([^\]]*)\]', en)) - {'BOLD', '\\BOLD', '\\LINK', 'NEWLINE', 'PARAGRAPH:2', 'ICON_BULLET', 'SPACE'}
    bad = [b for b in bad if not b.startswith('LINK=')]
    check(not bad, '%s: unknown markup %s' % (tag, sorted(bad)))
    check(en.count('[BOLD]') == en.count('[\\BOLD]') and en.count('[LINK=') == en.count('[\\LINK]'),
          '%s: unbalanced BOLD or LINK markup' % tag)

# ------------------------------------------------------------------------------------------------ 2. pages
PLAN, problems = hz_r7.load_plan()
check(not problems, 'plan problems: %s' % problems[:3])
GRAPH = hz_r7.load_graph()
KNOWN = set(PLAN) | set(GRAPH)
for r in hz_r7.read_tsv(os.path.join(hz_r7.R7, 'names_existing_r7.tsv'))[1]:
    if r.get('hz_batch', '') not in hz_r7.BATCHES:
        KNOWN.add(r.get('type', ''))
THREADS = list(hz_r7.THREADS)
BLD = {}
for b in THREADS + ['TR']:
    for e in staged(b, '_CIV4BuildingInfos.xml', 'BuildingInfo'):
        BLD[kidtxt(e, 'Type')] = (b, e)
UNITS = dict((kidtxt(e, 'Type'), b) for b in THREADS for e in staged(b, '_CIV4UnitInfos.xml', 'UnitInfo'))
CIVICS = [kidtxt(e, 'Type') for b in hz_r7.CIVIC_BATCHES for e in staged(b, '_CIV4CivicInfos.xml', 'CivicInfo')]
OPTIONS = [kidtxt(e, 'Type') for b in hz_r7.CIVIC_BATCHES for e in staged(b, '_CIV4CivicOptionInfos.xml', 'CivicOptionInfo')]
BONUSES = [kidtxt(e, 'Type') for e in staged('TR', '_CIV4BonusInfos.xml', 'BonusInfo')]
STORIES = [kidtxt(e, 'Type') for b in hz_r7.STORY_BATCHES for e in staged(b, '_CIV4EventTriggerInfos.xml', 'EventTriggerInfo')]
KNOWN |= set(BLD) | set(UNITS) | set(CIVICS) | set(OPTIONS) | set(BONUSES)

con = re.findall(r'<NewConceptInfo>\s*<Type>([^<]+)</Type>\s*<Description>([^<]+)</Description>\s*<Civilopedia>([^<]+)</Civilopedia>',
                 read(F_CON))
check(len(con) >= 5, 'only %d concepts' % len(con))
PAGES = {}           # key -> body
for i, (typ, desc, ped) in enumerate(con, 1):
    key = typ[len('CONCEPT_HZ_'):]
    check(typ.startswith('CONCEPT_HZ_TAPESTRY_'), '%s: not a Tapestry concept' % typ)
    check(desc == 'TXT_KEY_' + typ and ped == 'TXT_KEY_%s_PEDIA' % typ, '%s: text keys %s / %s' % (typ, desc, ped))
    title = TEXT.get(desc, '')
    check(title.startswith('Tapestry %d - ' % i), '%s: title %r is not "Tapestry %d - ..."' % (typ, title, i))
    body = TEXT.get(ped, '')
    check(len(body) > 200, '%s: page text missing or short' % typ)
    check(len(body) <= PAGE_LIMIT, '%s: page is %d characters (limit %d)' % (typ, len(body), PAGE_LIMIT))
    PAGES[key] = body
concepts = set('CONCEPT_HZ_' + k for k in PAGES)
for key, body in PAGES.items():
    for target in re.findall(r'\[LINK=([A-Za-z0-9_]+)\]', body):
        if target.startswith('CONCEPT_'):
            check(target in concepts, '%s: link to unknown page %s' % (key, target))
        else:
            check(target in KNOWN, '%s: link to unknown Type %s' % (key, target))
    check('{{' not in body, '%s: unfilled page number' % key)

# ------------------------------------------------------------------------------------------------ 3. entries
WHERE = {}
for key, body in PAGES.items():
    for t in re.findall(r'\[BOLD\]\[LINK=([A-Za-z0-9_]+)\]', body):
        check(t not in WHERE, '%s listed twice (%s and %s)' % (t, WHERE.get(t), key))
        WHERE[t] = key


def on(t, base):
    k = WHERE.get(t)
    return k is not None and re.match(r'^TAPESTRY_%s(_\d+)?$' % base, k) is not None


expected = set()
for t, rec in PLAN.items():
    check(on(t, rec['thread']), 'technology %s is not listed on the pages of thread %s (found: %s)' % (t, rec['thread'], WHERE.get(t)))
    expected.add(t)
for t, (b, e) in BLD.items():
    base = 'RESOURCES' if b == 'TR' else b
    check(on(t, base), 'building %s (%s) is not listed on the %s pages (found: %s)' % (t, b, base, WHERE.get(t)))
    expected.add(t)
for t, b in UNITS.items():
    check(on(t, b), 'unit %s is not listed on the %s pages' % (t, b))
    expected.add(t)
for t in CIVICS:
    check(on(t, 'CIVICS'), 'civic %s is not listed on the Civics pages (found: %s)' % (t, WHERE.get(t)))
    expected.add(t)
for t in BONUSES:
    check(on(t, 'RESOURCES'), 'resource %s is not listed on the Resources pages (found: %s)' % (t, WHERE.get(t)))
    expected.add(t)
REHOMES = []
if os.path.exists(hz_r7.REHOME_ACCEPTED):
    REHOMES = [r for r in hz_r7.read_tsv(hz_r7.REHOME_ACCEPTED)[1] if r.get('type')]
else:
    for b in THREADS:
        p = os.path.join(ST, b, 'rehome_%s.tsv' % b)
        if os.path.exists(p):
            REHOMES += [r for r in hz_r7.read_tsv(p)[1] if r.get('type') and r.get('kind') in ('building', 'unit')]
for r in REHOMES:
    th = PLAN.get(r['new_tech'], {}).get('thread')
    check(th is not None and on(r['type'], th), 're-home %s -> %s is not listed on the pages of thread %s (found: %s)' % (
        r['type'], r['new_tech'], th, WHERE.get(r['type'])))
    expected.add(r['type'])
    key = WHERE.get(r['type'])
    if key:
        body = PAGES[key]
        i = body.find('[BOLD][LINK=%s]' % r['type'])
        line = body[i:body.find('[NEWLINE]', i)]
        check('[LINK=%s]' % r['new_tech'] in line and '[LINK=%s]' % r['old_tech'] in line,
              're-home %s: its line does not name %s and %s' % (r['type'], r['new_tech'], r['old_tech']))
extra = set(WHERE) - expected
check(not extra, 'listed but not round-7 content: %s' % sorted(extra)[:10])

# ------------------------------------------------------------------------------------------------ 4. hints
hint_keys = re.findall(r'<Description>(TXT_KEY_HZ_TAPESTRY_HINT_\d+)</Description>', read(F_HINT))
check(hint_keys == ['TXT_KEY_HZ_TAPESTRY_HINT_%d' % i for i in range(1, len(hint_keys) + 1)], 'hint keys are not numbered 1..n')
written = []
for k in hint_keys:
    check(k in TEXT and TEXT[k].strip(), '%s has no text' % k)
    written.append(norm(unescape(TEXT.get(k, ''))))
check(len(set(written)) == len(written), 'two hints alike')
n_staged = 0
for b in hz_r7.BATCHES:
    if b == 'TY':
        continue
    for d in (os.path.join(ST, b), os.path.join(ST, b, '_work')):
        p = os.path.join(d, 'hints_%s.json' % b)
        if os.path.isfile(p):
            for h in json.loads(read(p)):
                n_staged += 1
                want = norm(h.replace('&', 'and').replace('<', '(').replace('>', ')'))
                check(want in written, 'hint of %s is missing: %r' % (b, h[:70]))
check(len(written) >= n_staged + 8, '%d hints: the %d of the batches and fewer than 8 of the guide' % (len(written), n_staged))

# ------------------------------------------------------------------------------------------------ 5. names
GP_UNITS = {'UNIT_SCIENTIST', 'UNIT_MERCHANT', 'UNIT_GREAT_ENGINEER', 'UNIT_DOCTOR', 'UNIT_ARTIST', 'UNIT_PROPHET',
            'UNIT_GREAT_GENERAL', 'UNIT_GREAT_STATESMAN', 'UNIT_GREAT_ADMIRAL', 'UNIT_GREAT_HUNTER', 'UNIT_GREAT_SPY',
            'UNIT_GREAT_DETECTIVE'}
udoc = xml(F_UNIT)
keys = []
for u in udoc.iter():
    if ln(u) == 'UnitInfo':
        check(kidtxt(u, 'Type') in GP_UNITS, 'merge entry for %s, not a great-person unit' % kidtxt(u, 'Type'))
        check(kidtxt(u, 'FormationType') == 'FORMATION_TYPE_DEFAULT', '%s: FormationType not restated' % kidtxt(u, 'Type'))
        keys += [(x.text or '').strip() for x in u.iter() if ln(x) == 'UniqueName']
check(len(keys) == len(set(keys)), 'a great-person key twice')
existing = {}
for r in hz_r7.read_tsv(os.path.join(hz_r7.R7, 'names_existing_r7.tsv'))[1]:
    if r.get('hz_batch', '') not in hz_r7.BATCHES and r.get('name'):
        existing.setdefault(norm(r['name']), '%s %s' % (r['kind'], r['type']))
written_names = {}
for k in keys:
    check(k.startswith('TXT_KEY_GREAT_PERSON_HZ_'), '%s: key shape' % k)
    nm = unescape(TEXT.get(k, ''))
    check(nm, '%s has no text' % k)
    check(norm(nm) not in existing, 'name %s is already in the game (%s)' % (nm, existing.get(norm(nm))))
    check(norm(nm) not in written_names, 'name %s written twice' % nm)
    written_names[norm(nm)] = k
notes = read(F_NOTES)
n_rows = 0
for b in hz_r7.BATCHES:
    if b == 'TY':
        continue
    for d in (os.path.join(ST, b), os.path.join(ST, b, '_work')):
        p = os.path.join(d, 'gp_names_%s.tsv' % b)
        if os.path.isfile(p):
            for r in hz_r7.read_tsv(p)[1]:
                if r.get('name'):
                    n_rows += 1
                    check(norm(r['name']) in written_names or ('* %s (%s):' % (r['name'], b)) in notes,
                          'name %s (%s) neither written nor reported as left out' % (r['name'], b))

# ------------------------------------------------------------------------------------------------ 6. stories
sp = ''.join(v for k, v in PAGES.items() if k.startswith('TAPESTRY_STORIES'))
check(('%d in all' % len(STORIES)) in sp, 'the Stories page does not count %d stories' % len(STORIES))
m = re.findall(r'\[BOLD\][A-Za-z]+\[\\BOLD\]: (\d+) stor', sp)
check(sum(int(x) for x in m) == len(STORIES), 'the era lines of the Stories page add up to %d, not %d' % (sum(int(x) for x in m), len(STORIES)))

print('verify_ty: %d pages, %d entries, %d hints, %d names (of %d staged rows), %d re-homes' % (
    len(PAGES), len(WHERE), len(hint_keys), len(keys), n_rows, len(REHOMES)))
for f in FAIL[:60]:
    print('FAIL ' + f)
print('verify_ty: %d checks, %d failed' % (N[0], len(FAIL)))
sys.exit(1 if FAIL else 0)
