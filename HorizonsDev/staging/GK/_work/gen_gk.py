# -*- coding: utf-8 -*-
"""Batch GK: the in-game guide to round 10 "Strata" (Civilopedia, Concepts, "Strata 1" ... "Strata n") and its
loading-screen hints - in the manner of round 9's tools/gen_bk.py.

    python -I staging/GK/_work/gen_gk.py

Reads AT RUN TIME (re-run after any of them changes):
    staging/GU/_work/r10_texts.py          the hand-written page "Sharing a tile", page intros, hints
    content/r10/CONTENT_R10.tsv            numbers of the round's Types (yields when built / with every technology, era)
    staging/GX GS GL GW GO (module XML)    what the DLL will read: layer flag, land-use marks, technology, yields
    staging/G?/XML/GameText                display names and Civilopedia texts of the new Types
    content/r9/names_existing_r9.tsv       display names of live Types (improvements, technologies)
writes
    staging/GK/Modules/Horizons/Horizons_GK_CIV4NewConceptInfos.xml
    staging/GK/Modules/Horizons/Horizons_GK_CIV4Hints.xml
    staging/GK/XML/GameText/Modules/Horizons/Horizons_GK_CIV4GameText.xml
    staging/GK/notes_GK.md
A Type, a name or a number that cannot be resolved, or a staged number that differs from the table, stops the run.
"""
import collections, csv, io, os, re, sys
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HERE)), 'GU', '_work'))
import r10_texts as T          # noqa: E402
import r10_textlib as L        # noqa: E402

WHO = 'gen_gk'
GK = os.path.join(L.STAGING, 'GK')
OUT_M = os.path.join(GK, 'Modules', 'Horizons')
OUT_T = os.path.join(GK, 'XML', 'GameText', 'Modules', 'Horizons')
CONTENT_BATCHES = ['GX', 'GS', 'GL', 'GW', 'GO']        # load order inside the round: GX's merges, then the new Types
TEXT_BATCHES = CONTENT_BATCHES + ['GU']
PAGE_LIMIT = 8000
YIELD = ('food', 'production', 'commerce')
P, NL, BU = '[PARAGRAPH:2]', '[NEWLINE]', '[ICON_BULLET]'


def die(msg):
    L.die(WHO, msg)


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


def parse(path):
    try:
        return etree.parse(path, etree.XMLParser(remove_comments=True)).getroot()
    except Exception as e:
        die('cannot read %s (%s) - its generator may be writing it: run again' % (L.rel(path), e))


def read_tsv(path):
    with io.open(path, encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader((l for l in f if not l.startswith('#')), delimiter='\t'))


# ------------------------------------------------------------------------------------------------ what the round holds
TEXT = {}
for b in TEXT_BATCHES:
    for base, dirs, files in os.walk(os.path.join(L.STAGING, b, 'XML')):
        for f in sorted(files):
            if 'gametext' in f.lower() and f.lower().endswith('.xml'):
                for t in parse(os.path.join(base, f)).iter():
                    if ln(t) == 'TEXT' and kidtxt(t, 'Tag'):
                        TEXT[kidtxt(t, 'Tag')] = (kid(t, 'English').text or '').strip()
NAMES, TECH_ERA = {}, {}
for r in read_tsv(os.path.join(L.HZ, 'content', 'r9', 'names_existing_r9.tsv')):
    t, nm = (r.get('type') or '').strip(), (r.get('name') or '').strip()
    if t and nm and r.get('dead', '') != 'not-loaded':
        NAMES.setdefault(t, nm)
    if r.get('kind') == 'tech' and r.get('tech_era'):
        TECH_ERA[t] = r['tech_era']
LIVE_TEXT = {}       # installed texts of improvements (round 9 came after names_existing_r9.tsv); round-10 test files skipped
_tagpat = re.compile(r'<Tag>\s*(TXT_KEY_IMPROVEMENT_[A-Z0-9_]+)\s*</Tag>\s*<English>([^<]*)</English>')
for base, dirs, files in os.walk(os.path.join(L.MOD, 'Assets', 'XML', 'GameText')):
    for f in files:
        if f.lower().endswith('.xml') and not re.match(r'(?i)horizons_g[a-z]_', f):
            for k, v in _tagpat.findall(io.open(os.path.join(base, f), encoding='utf-8', errors='replace').read()):
                LIVE_TEXT.setdefault(k, v.strip())
TABLE = collections.OrderedDict((r['type'], r) for r in read_tsv(os.path.join(L.R10, 'CONTENT_R10.tsv')))

IMP = collections.OrderedDict()      # Type -> merged facts of the staged entries (later entries win per tag)
for b in CONTENT_BATCHES:
    d = os.path.join(L.STAGING, b, 'Modules', 'Horizons')
    if not os.path.isdir(d):
        die('batch %s is not staged' % b)
    for f in sorted(os.listdir(d), key=lambda x: (x.lower().startswith('zdepend'), x.lower())):
        if not f.lower().endswith('_civ4improvementinfos.xml'):
            continue
        for el in parse(os.path.join(d, f)).iter():
            if ln(el) != 'ImprovementInfo':
                continue
            t = kidtxt(el, 'Type')
            e = IMP.setdefault(t, {'batch': b, 'secondary': False, 'carries': [], 'refuses': []})
            if kid(el, 'bSecondaryLayer') is not None:
                e['secondary'] = kidtxt(el, 'bSecondaryLayer') == '1'
            for tag, key in (('LandUseMarks', 'carries'), ('RefusedLandUseMarks', 'refuses')):
                if kid(el, tag) is not None:
                    e[key] = [(m.text or '').strip() for m in kid(el, tag)]
            for tag in ('Description', 'Civilopedia', 'PrereqTech'):
                if kidtxt(el, tag):
                    e[tag] = kidtxt(el, tag)
            if kid(el, 'YieldChanges') is not None:
                y = [int((c.text or '0').strip()) for c in kid(el, 'YieldChanges')] + [0, 0, 0]
                e['built'] = y[:3]
            if kid(el, 'TechYieldChanges') is not None:
                tot = [0, 0, 0]
                for tyc in kid(el, 'TechYieldChanges'):
                    ys = [int((c.text or '0').strip()) for c in kid(tyc, 'TechYields')] + [0, 0, 0]
                    tot = [tot[i] + ys[i] for i in range(3)]
                e['techsum'] = tot
            for tag, note in (('IrrigatedYieldChange', 'more when irrigated'), ('RouteYieldChanges', 'more on a route'),
                              ('BonusTypeStructs', 'more from its resource')):
                if kid(el, tag) is not None and len(kid(el, tag)):
                    e.setdefault('notes', [])
                    if note not in e['notes']:
                        e['notes'].append(note)
for t, e in IMP.items():
    for m in e['carries'] + e['refuses']:
        if m not in T.MARK_NAME:
            die('%s names an unknown land-use mark %s' % (t, m))


def name(t):
    if t in T.RENAMED:          # a live name the round's core patch changes (GU, apply_core_patch_gu.py)
        return T.RENAMED[t]
    e = IMP.get(t, {})
    if e.get('Description') in TEXT:
        return TEXT[e['Description']]
    if t in NAMES:
        return NAMES[t]
    if 'TXT_KEY_' + t in LIVE_TEXT:
        return LIVE_TEXT['TXT_KEY_' + t]
    die('no display name for %s' % t)


def link(t, label=None):
    return '[LINK=%s]%s[\\LINK]' % (t, name(t) if label is None else label)


def ytxt(y):
    s = ', '.join('%+d %s' % (y[i], YIELD[i]) for i in range(3) if y[i])
    return s or 'no yield'


def triple(s):
    try:
        return [int(x) for x in s.split('/')]
    except ValueError:
        die('bad yield triple %r in CONTENT_R10.tsv' % s)


def rules_text(t):
    """the game-rule paragraph of the Type's Civilopedia text (its second paragraph), else its first sentence"""
    key = IMP.get(t, {}).get('Civilopedia', '')
    s = TEXT.get(key) or TEXT.get('TXT_KEY_%s_PEDIA' % t.replace('IMPROVEMENT_', 'IMPROVEMENT_HZ_', 1)
                                  if not t.startswith('IMPROVEMENT_HZ_') else '') or ''
    if not s:
        return ''
    parts = [p.strip() for p in re.split(r'\[NEWLINE\]\[NEWLINE\]|\[PARAGRAPH:\d\]', s) if p.strip()]
    s = parts[1] if len(parts) > 1 else parts[0]
    s = re.sub(r'\[[A-Z_]+(?:=[^\]]*)?\]|\[\\[A-Z]+\]', '', s).strip()
    if len(s) > 420:
        s = s[:417].rsplit(' ', 1)[0] + ' ...'
    return s


def item(t):
    """one list row of a staged Type: numbers from the table, checked against the staged XML"""
    r = TABLE.get(t)
    if r is None:
        die('%s has no row in CONTENT_R10.tsv' % t)
    e = IMP[t]
    tech = 'TECH_' + r['tech']
    if e.get('PrereqTech') and e['PrereqTech'] != tech:
        die('%s: technology %s in the table, %s staged' % (t, tech, e['PrereqTech']))
    built, best = triple(r['yields_built']), triple(r['yields_all_tech'])
    ov = getattr(T, 'YIELD_OVERRIDE', {}).get(t)
    if ov:      # a ruling the table / staged XML may not show yet: either the old or the new numbers are accepted
        nb, na, (ob, oa) = triple(ov[0]), triple(ov[1]), ov[2]
        ok = [(nb, na), (triple(ob), triple(oa))]
        if (built, best) not in ok:
            die('%s: table %s / %s is neither the override nor the old value' % (t, built, best))
        st = [e['built'], [e['built'][i] + e['techsum'][i] for i in range(3)]] if 'built' in e and 'techsum' in e else None
        if st and tuple(st) not in ok:
            die('%s: staged %s / %s is neither the override nor the old value' % (t, st[0], st[1]))
        OV_STATE.append('%s: table %s, staged %s -> page shows %s / %s%s' % (
            t, 'NEW' if (built, best) == ok[0] else 'old', 'NEW' if st and tuple(st) == ok[0] else 'old', ov[0], ov[1],
            '; BOTH new: the override in r10_texts.YIELD_OVERRIDE can go' if (built, best) == ok[0] and st
            and tuple(st) == ok[0] else ''))
        built, best = nb, na
    elif 'built' in e and e['built'] != built:
        die('%s: built %s in the table, %s staged' % (t, built, e['built']))
    if not ov and 'built' in e and 'techsum' in e and [e['built'][i] + e['techsum'][i] for i in range(3)] != best:
        die('%s: with every technology %s in the table, staged lines give a different sum' % (t, best))
    bits = ['%s, %s era' % (link(tech), r['era'] or TECH_ERA.get(tech, '?'))]
    bits.append('built ' + ytxt(built) + ('' if best == built else '; at best ' + ytxt(best)))
    if e.get('notes'):
        bits.append(', '.join(e['notes']))
    if not e['secondary']:
        bits.append('a MAIN improvement')
    if e['carries']:
        bits.append('land use: ' + ', '.join(T.MARK_NAME[m] for m in e['carries']))
    if e['refuses']:
        bits.append('cannot share a tile with: ' + ', '.join(T.MARK_NAME[m] for m in e['refuses']))
    s = rules_text(t)
    return NL + BU + ' [BOLD]%s[\\BOLD] (%s)%s' % (link(t), '; '.join(bits), (' - ' + s) if s else '')


# ------------------------------------------------------------------------------------------------ pages
PAGES = []          # [key, title, body]
OV_STATE = []       # notes on r10_texts.YIELD_OVERRIDE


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
        PAGES.append(['%s_%d' % (key, i + 1) if i else key,
                      title if len(chunks) == 1 else '%s (%d of %d)' % (title, i + 1, len(chunks)), body])


def resolve(s):
    def lk(m):
        t, _, lab = m.group(1).partition('|')
        if t not in IMP and t not in NAMES:
            die('the hand-written page links to an unknown Type %s' % t)
        return link(t, lab or None)
    return re.sub(r'\{\{L:([A-Z0-9_|][^}]*)\}\}', lk, s)


page('SHARING', T.SHARING_TITLE, resolve(T.SHARING), [])

# ---- who shares with whom: per mark, who counts as it and who refuses it (the merged staged XML)
rows = []
comp = sorted((t for t, e in IMP.items() if e['secondary']), key=lambda t: name(t).lower())
for m, mname in T.MARKS:
    car = sorted((t for t, e in IMP.items() if m in e['carries']), key=lambda t: name(t).lower())
    ref = sorted((t for t, e in IMP.items() if m in e['refuses']), key=lambda t: name(t).lower())
    if not car and not ref:
        continue
    row = P + '[BOLD]%s[\\BOLD]' % mname.capitalize()
    row += NL + 'Counts as %s: %s.' % (mname, ', '.join(link(t) for t in car) if car else 'nothing yet')
    row += NL + 'Refused by: %s.' % (', '.join(link(t) for t in ref) if ref else 'nobody')
    rows.append(row)
free = [t for t in comp if not IMP[t]['carries'] and not IMP[t]['refuses']]
rows.append(P + '[BOLD]Complementary improvements[\\BOLD] (%d): %s.' % (len(comp), ', '.join(link(t) for t in comp)))
rows.append(NL + 'Of them these count as no land use and refuse none, so they share a tile with anything: %s.'
            % ', '.join(link(t) for t in free))
page('SHARES', 'Who shares with whom', T.INTRO['SHARES'], rows)

# ---- the new and retuned Types of the round, by group
staged_new = [t for t in TABLE if t in IMP and TABLE[t]['batch'] in ('GS', 'GL', 'GW', 'GO', 'GX+GS')
              and TABLE[t].get('yields_built', '-') not in ('-', '')]
energy = [t for t in staged_new if t in T.ENERGY_TYPES or TABLE[t]['batch'] == 'GW' and
          set(IMP[t]['carries']) & {'LANDUSE_SOLAR', 'LANDUSE_WIND_SEA'} or t == 'IMPROVEMENT_HZ_WAVE_CONVERTER'
          or t == 'IMPROVEMENT_HZ_SOLAR_FUEL_ARRAY']
land = [t for t in staged_new if t not in energy and TABLE[t]['batch'] == 'GL']
water_space = [t for t in staged_new if t not in energy and t not in land]
COL = dict((t, int(TABLE[t]['tech_col'] or 0)) for t in staged_new)
for key, ts in (('ENERGY', energy), ('LAND', land), ('WATER_SPACE', water_space)):
    ts.sort(key=lambda t: (COL[t], name(t)))
title = {'ENERGY': 'Energy beside the main improvement', 'LAND': 'Works of field, road and border',
         'WATER_SPACE': 'Water and open space'}
LIVE_LISTED = []
for key, ts in (('ENERGY', energy), ('LAND', land), ('WATER_SPACE', water_space)):
    live = [t for t in T.LIVE_ON_PAGE[key] if t in IMP and IMP[t]['secondary']]
    missing = [t for t in T.LIVE_ON_PAGE[key] if t not in live]
    if missing:
        die('r10_texts.LIVE_ON_PAGE names %s, which the staged XML does not make complementary' % ', '.join(missing))
    LIVE_LISTED += live
    extra = [P + T.LIVE_LINE[key] % ', '.join(link(t) for t in live)] if live else []
    page(key, title[key], T.INTRO[key], [item(t) for t in ts] + extra)
LISTED = energy + land + water_space
_left = [t for t in comp if t not in LISTED and t not in LIVE_LISTED]
if _left:
    die('complementary Types on no page: %s (add them to r10_texts.LIVE_ON_PAGE)' % ', '.join(_left))

index = ''.join(NL + BU + ' [LINK=CONCEPT_HZ_STRATA_%s]{{N:%s}}[\\LINK] %s' % (k, k, t) for k, t, b in PAGES[1:])
PAGES[0][2] += P + 'Pages:' + index
for i, p in enumerate(PAGES, 1):
    p[1] = '%s %d - %s' % (T.TITLE, i, p[1])
NUM = dict((p[0], p[1].split(' - ')[0]) for p in PAGES)
for p in PAGES:
    p[2] = re.sub(r'\{\{P:(\w+)\}\}', lambda m: '[LINK=CONCEPT_HZ_STRATA_%s]%s[\\LINK]' % (
        m.group(1), NUM.get(m.group(1)) or die('link to unknown page %s' % m.group(1))), p[2])
    p[2] = re.sub(r'\{\{N:(\w+)\}\}', lambda m: NUM.get(m.group(1)) or die('unknown page %s' % m.group(1)), p[2])
    if len(p[2]) > PAGE_LIMIT:
        die('page %s is longer than %d characters' % (p[0], PAGE_LIMIT))
    if '{{' in p[2]:
        die('unresolved placeholder on page %s' % p[0])


def main():
    c = ['<?xml version="1.0"?>',
         '<!-- Horizons module, batch GK: player guide to round 10 "Strata" (Civilopedia, Concepts). Generated by '
         'staging/GK/_work/gen_gk.py; do not edit by hand -->',
         '<Civ4NewConceptInfos xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
         'xsi:noNamespaceSchemaLocation="..\\..\\Xml\\Schema\\Caveman2Cosmos.xsd">', '\t<NewConceptInfos>']
    rows = []
    for key, ttl, body in PAGES:
        k = 'STRATA_' + key
        c += ['\t\t<NewConceptInfo>', '\t\t\t<Type>CONCEPT_HZ_%s</Type>' % k,
              '\t\t\t<Description>TXT_KEY_CONCEPT_HZ_%s</Description>' % k,
              '\t\t\t<Civilopedia>TXT_KEY_CONCEPT_HZ_%s_PEDIA</Civilopedia>' % k, '\t\t</NewConceptInfo>']
        rows += [('TXT_KEY_CONCEPT_HZ_%s' % k, ttl), ('TXT_KEY_CONCEPT_HZ_%s_PEDIA' % k, body)]
    c += ['\t</NewConceptInfos>', '</Civ4NewConceptInfos>', '']
    h = ['<?xml version="1.0"?>', '<!-- Horizons module, batch GK: loading-screen hints of round 10 "Strata". Generated '
         'by staging/GK/_work/gen_gk.py -->', '<Civ4Hints xmlns="x-schema:../../XML/Schema/C2C_CIV4GameInfoSchema.xml">',
         '\t<HintInfos>']
    for i, s in enumerate(T.HINTS, 1):
        h += ['\t\t<HintInfo>', '\t\t\t<Description>TXT_KEY_HZ_STRATA_HINT_%d</Description>' % i, '\t\t</HintInfo>']
        rows.append(('TXT_KEY_HZ_STRATA_HINT_%d' % i, s))
    h += ['\t</HintInfos>', '</Civ4Hints>', '']
    L.write(os.path.join(OUT_M, 'Horizons_GK_CIV4NewConceptInfos.xml'), c)
    L.write(os.path.join(OUT_M, 'Horizons_GK_CIV4Hints.xml'), h)
    L.write(os.path.join(OUT_T, 'Horizons_GK_CIV4GameText.xml'),
            L.gametext(WHO, 'Horizons module, batch GK: guide pages and hints of round 10 "Strata". Generated by '
                            'staging/GK/_work/gen_gk.py', rows, False))
    notes = ['# Batch GK - the guide to round 10 "Strata" (generated by staging/GK/_work/gen_gk.py; do not edit by hand)',
             '', 'Pages under Concepts, "%s 1" to "%s %d"; %d loading-screen hints. Read from %s, CONTENT_R10.tsv and '
             'r10_texts.py at run time.' % (T.TITLE, T.TITLE, len(PAGES), len(T.HINTS), ' '.join(CONTENT_BATCHES)), '',
             '| page | key | characters |', '|---|---|---|']
    notes += ['| %s | CONCEPT_HZ_STRATA_%s | %s |' % (t, k, '{:,}'.format(len(b))) for k, t, b in PAGES]
    notes += ['', 'Types listed with numbers: %d (energy %d, land %d, water and space %d); complementary Types in the '
              '"who shares" page: %d.' % (len(LISTED), len(energy), len(land), len(water_space), len(comp)), '']
    notes += ['Yield overrides (rulings ahead of the table): ' + ('; '.join(OV_STATE) or 'none'), '']
    for s in OV_STATE:
        print('override:', s)
    L.write(os.path.join(GK, 'notes_GK.md'), notes)
    print('%d pages, %d hints; %d Types listed with numbers, %d complementary Types' % (
        len(PAGES), len(T.HINTS), len(LISTED), len(comp)))


if __name__ == '__main__':
    main()
