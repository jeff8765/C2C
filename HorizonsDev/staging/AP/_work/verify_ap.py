# -*- coding: utf-8 -*-
"""Checker for Horizons batch AP (rules the general validator does not know).

    python verify_ap.py

Checks: counts (9 leaders, 8 civilizations, 2 female rows); every identifier the staged XML names resolves to a live
Type / audio script id or to a staged entry; every text key used exists; >= 30 unique city keys per civilization, no
city name used twice inside the batch, a report of names shared with live civilizations; all text ASCII, no % < > &;
Civilopedia texts 120-200 words; colours: Lab delta-E >= 18 to every live player colour primary and to each other,
lightness >= 27; core_patch_AP.tsv and art_AP.tsv rows match the staged civilizations / leaders.
"""
import glob, json, math, os, re, sys
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
AP = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(AP))
MOD = os.path.dirname(HZ)
ASSETS = os.path.join(MOD, 'Assets')
P = etree.XMLParser(remove_comments=True)
errors, notes = [], []


def err(m):
    errors.append(m)


def ln(e):
    return e.tag.rsplit('}', 1)[-1] if isinstance(e.tag, str) else None


def kids(e):
    return [c for c in e if ln(c) is not None]


def txt(e):
    return (e.text or '').strip() if e is not None else ''


def parse(p):
    return etree.parse(p, P).getroot()


def live_glob(pattern):
    """Live module files, without an installed copy of this batch (Horizons_AP_*), which would match itself."""
    return [p for p in glob.glob(os.path.join(ASSETS, 'Modules', '**', pattern), recursive=True)
            if not os.path.basename(p).startswith('Horizons_AP_')]


def find(e, name):
    for c in e:
        if ln(c) == name:
            return c
    return None


# ---------------------------------------------------------------- live identifiers
live_types, audio_ids = set(), set()
for p in glob.glob(os.path.join(ASSETS, 'XML', '**', '*.xml'), recursive=True) + \
        live_glob('*.xml'):
    if os.sep + 'GameText' + os.sep in p:
        continue
    try:
        s = open(p, encoding='utf-8', errors='replace').read()
    except OSError:
        continue
    live_types.update(re.findall(r'<Type>\s*([A-Z0-9_]+)\s*</Type>', s))
    if os.sep + 'Audio' + os.sep in p:
        audio_ids.update(re.findall(r'<ScriptID>\s*([A-Za-z0-9_]+)\s*</ScriptID>', s))
        audio_ids.update(re.findall(r'<SoundID>\s*([A-Za-z0-9_]+)\s*</SoundID>', s))

gt = open(os.path.join(ASSETS, 'XML', 'GlobalTypes.xml'), encoding='utf-8', errors='replace').read()
live_types.update(re.findall(r'>\s*([A-Z][A-Z0-9_]+)\s*<', gt))

live_text = {}
for p in glob.glob(os.path.join(ASSETS, 'XML', 'GameText', '**', '*.xml'), recursive=True):
    s = open(p, encoding='utf-8', errors='replace').read()
    for m in re.finditer(r'<Tag>(\w+)</Tag>\s*<English>(.*?)</English>', s, re.S):
        live_text[m.group(1)] = m.group(2)

# ---------------------------------------------------------------- staged files
M = os.path.join(AP, 'Modules', 'Horizons')
leaders = [e for e in parse(os.path.join(M, 'Horizons_AP_CIV4LeaderHeadInfos.xml')).iter() if ln(e) == 'LeaderHeadInfo']
civs = [e for e in parse(os.path.join(M, 'Horizons_AP_CIV4CivilizationInfos.xml')).iter() if ln(e) == 'CivilizationInfo']
lart = {txt(find(e, 'Type')): e for e in parse(os.path.join(M, 'Horizons_AP_CIV4ArtDefines_Leaderhead.xml')).iter('LeaderheadArtInfo')}
cart = {txt(find(e, 'Type')): e for e in parse(os.path.join(M, 'Horizons_AP_CIV4ArtDefines_Civilization.xml')).iter('CivilizationArtInfo')}
colv = {}
for e in parse(os.path.join(M, 'Horizons_AP_CIV4ColorVals.xml')).iter():
    if ln(e) == 'ColorVal':
        d = {ln(c): txt(c) for c in kids(e)}
        colv[d['Type']] = tuple(float(d[k]) for k in ('fRed', 'fGreen', 'fBlue'))
pcol = {}
for e in parse(os.path.join(M, 'Horizons_AP_CIV4PlayerColorInfos.xml')).iter():
    if ln(e) == 'PlayerColorInfo':
        d = {ln(c): txt(c) for c in kids(e)}
        pcol[d['Type']] = d
text = {}
for e in parse(os.path.join(AP, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_AP_CIV4GameText.xml')).iter():
    if ln(e) == 'TEXT':
        d = {ln(c): c for c in kids(e)}
        k = txt(d['Tag'])
        if k in text:
            err('duplicate text key %s' % k)
        text[k] = txt(d['English'])
staged = set([txt(find(e, 'Type')) if find(e, 'Type') is not None else '' for e in leaders]) | set(lart) | set(cart) | set(colv) | set(pcol)
staged |= {''.join(txt(c) for c in kids(e) if ln(c) == 'Type') for e in leaders + civs}


def resolve(ident, where):
    if ident in ('NONE', '') or ident in staged or ident in live_types:
        return
    err('%s: %s does not resolve' % (where, ident))


# ---------------------------------------------------------------- counts
if len(leaders) != 9:
    err('expected 9 leaders, found %d' % len(leaders))
if len(civs) != 8:
    err('expected 8 civilizations, found %d' % len(civs))

# ---------------------------------------------------------------- leaders
MUSIC = ('DiplomacyIntroMusicPeace', 'DiplomacyMusicPeace', 'DiplomacyIntroMusicWar', 'DiplomacyMusicWar')
leader_types = []
for e in leaders:
    d = {ln(c): c for c in kids(e)}
    t = txt(d['Type'])
    leader_types.append(t)
    for k in ('Description', 'Civilopedia'):
        if txt(d[k]) not in text:
            err('%s: text key %s missing' % (t, txt(d[k])))
    if txt(d['ArtDefineTag']) not in lart:
        err('%s: art define missing' % t)
    resolve(txt(d['FavoriteCivic']), t)
    resolve(txt(d['FavoriteReligion']), t)
    traits = [txt(y) for x in kids(d['Traits']) for y in kids(x) if ln(y) == 'TraitType']
    for x in traits:
        resolve(x, t)
    if len(traits) != 6 or any(x + '1' not in traits for x in traits if not x.endswith('1')):
        err('%s: traits are not 3 + 3 twins: %s' % (t, traits))
    for x in kids(d['Flavors']):
        resolve(txt(find(x, 'FlavorType')) if find(x, 'FlavorType') is not None else txt(kids(x)[0]), t)
    for blk in MUSIC:
        ids = re.findall(r'AS2D_\w+', etree.tostring(d[blk]).decode())
        if not ids and 'Intro' not in blk:     # intro blocks are era lists without sounds in the live leaders too
            err('%s: %s empty' % (t, blk))
        for i in ids:
            if audio_ids and i not in audio_ids:
                err('%s: music %s is not an audio script id' % (t, i))
    for blk in ('UnitAIWeightModifiers', 'ImprovementWeightModifiers'):
        pass

# ---------------------------------------------------------------- civilizations
CITYMIN = 30
all_city_names = {}
listed_leaders = set()
existing = {}
for p in [os.path.join(ASSETS, 'XML', 'Civilizations', 'CIV4CivilizationInfos.xml')] + live_glob('*CivilizationInfos.xml'):
    for e in parse(p).iter():
        if ln(e) == 'CivilizationInfo':
            t = ''.join(txt(c) for c in kids(e) if ln(c) == 'Type')
            for c in e.iter():
                if ln(c) == 'City':
                    n = re.sub(r'[^a-z0-9]', '', live_text.get(txt(c), '').lower())
                    if n:
                        existing.setdefault(n, set()).add(t)
shared = []
for e in civs:
    d = {ln(c): c for c in kids(e)}
    t = txt(d['Type'])
    for k in ('Description', 'ShortDescription', 'Adjective', 'Civilopedia'):
        if txt(d[k]) not in text:
            err('%s: text key %s missing' % (t, txt(d[k])))
    if txt(d['ArtDefineTag']) not in cart:
        err('%s: art define missing' % t)
    if txt(d['DefaultPlayerColor']) not in pcol:
        err('%s: player colour missing' % t)
    for k in ('ArtStyleType', 'UnitArtStyleType'):
        resolve(txt(d[k]), t)
    for k in ('CivilizationSelectionSound', 'CivilizationActionSound'):
        if audio_ids and txt(d[k]) not in audio_ids:
            err('%s: sound %s is not an audio script id' % (t, txt(d[k])))
    for b in kids(d['FreeBuildings']):
        resolve(txt(b), t)
    for c in kids(d['InitialCivics']):
        resolve(txt(c), t)
    for x in kids(d['Leaders']):
        n = txt(find(x, 'LeaderName'))
        listed_leaders.add(n)
        if n not in leader_types:
            err('%s: leader %s not staged' % (t, n))
    keys = [txt(c) for c in kids(d['Cities'])]
    if len(set(keys)) != len(keys):
        err('%s: duplicate city keys' % t)
    if len(set(keys)) < CITYMIN:
        err('%s: only %d city keys' % (t, len(set(keys))))
    for k in keys:
        if k not in text:
            err('%s: city key %s has no text' % (t, k))
            continue
        n = re.sub(r'[^a-z0-9]', '', text[k].lower())
        if n in all_city_names:
            err('city name %s used by %s and %s' % (text[k], all_city_names[n], t))
        all_city_names[n] = t
        if n in existing:
            shared.append('%s: %s (also %s)' % (t[16:], text[k], ', '.join(sorted(existing[n]))))
    notes.append('%-26s %d cities' % (t, len(keys)))
for t in leader_types:
    if t not in listed_leaders:
        err('%s is not listed by any civilization' % t)

# ---------------------------------------------------------------- texts
for k, v in text.items():
    try:
        v.encode('ascii')
    except UnicodeEncodeError:
        err('%s: not ASCII' % k)
    if re.search(r'[%<>&]', v):
        err('%s: forbidden character' % k)
    if k.endswith('_PEDIA'):
        w = len(v.split())
        if not 120 <= w <= 200:
            err('%s: %d words (120-200)' % (k, w))

# ---------------------------------------------------------------- colours


def lab(c):
    def f(u):
        return ((u + 0.055) / 1.055) ** 2.4 if u > 0.04045 else u / 12.92
    r, g, b = [f(x) for x in c]
    X = (0.4124 * r + 0.3576 * g + 0.1805 * b) / 0.95047
    Y = 0.2126 * r + 0.7152 * g + 0.0722 * b
    Z = (0.0193 * r + 0.1192 * g + 0.9505 * b) / 1.08883

    def g_(t):
        return t ** (1 / 3) if t > 0.008856 else 7.787 * t + 16 / 116
    return (116 * g_(Y) - 16, 500 * (g_(X) - g_(Y)), 200 * (g_(Y) - g_(Z)))


live_cv, live_pc = {}, {}
for p in [os.path.join(ASSETS, 'XML', 'Interface', 'CIV4ColorVals.xml')] + live_glob('*ColorVals.xml'):
    s = open(p, encoding='utf-8', errors='replace').read()
    for m in re.finditer(r'<Type>(\w+)</Type>\s*<fRed>([\d.]+)</fRed>\s*<fGreen>([\d.]+)</fGreen>\s*<fBlue>([\d.]+)</fBlue>', s):
        live_cv[m.group(1)] = tuple(float(x) for x in m.group(2, 3, 4))
for p in [os.path.join(ASSETS, 'XML', 'Interface', 'CIV4PlayerColorInfos.xml')] + live_glob('*PlayerColorInfos.xml'):
    s = open(p, encoding='utf-8', errors='replace').read()
    for m in re.finditer(r'<Type>(\w+)</Type>\s*<ColorTypePrimary>(\w+)</ColorTypePrimary>', s):
        if m.group(1) != 'PLAYERCOLOR_ANIMAL':
            live_pc[m.group(1)] = live_cv.get(m.group(2))
# other round-6 people batches staged at the same time (AQ), if present
for p in glob.glob(os.path.join(HZ, 'staging', 'AQ', 'Modules', 'Horizons', '*ColorVals.xml')):
    s = open(p, encoding='utf-8', errors='replace').read()
    for m in re.finditer(r'<Type>(\w+)</Type>\s*<fRed>([\d.]+)</fRed>\s*<fGreen>([\d.]+)</fGreen>\s*<fBlue>([\d.]+)</fBlue>', s):
        live_pc['AQ:' + m.group(1)] = tuple(float(x) for x in m.group(2, 3, 4))
DMIN = 18.0
color_rows = []
for t, d in pcol.items():
    for k in ('ColorTypePrimary', 'ColorTypeSecondary', 'TextColorType'):
        if d[k] not in colv and d[k] not in live_cv:
            err('%s: colour %s undefined' % (t, d[k]))
    c = colv[d['ColorTypePrimary']]
    if lab(c)[0] < 27:      # live Rome DARK_PURPLE is L 27, DARK_RED L 32 (darker live colours exist, but read badly as text)
        err('%s: primary too dark (L %.0f)' % (t, lab(c)[0]))
    others = [(math.dist(lab(c), lab(v)), k) for k, v in live_pc.items() if v] + \
             [(math.dist(lab(c), lab(colv[pcol[o]['ColorTypePrimary']])), o) for o in pcol if o != t]
    dmin, near = min(others)
    if dmin < DMIN:
        err('%s: primary %s is only dE %.1f from %s' % (t, c, dmin, near))
    color_rows.append('%-24s RGB %.2f %.2f %.2f  secondary %-24s nearest %s (dE %.1f)' % (t, c[0], c[1], c[2], d['ColorTypeSecondary'], near, dmin))

# ---------------------------------------------------------------- core patch + art rows
civ_types = [txt(find(e, 'Type')) if find(e, 'Type') is not None else ''.join(txt(c) for c in kids(e) if ln(c) == 'Type') for e in civs]
rows = [l.rstrip('\r\n').split('\t') for l in open(os.path.join(AP, 'core_patch_AP.tsv')) if l.strip()]
coords = {r[1]: (float(r[2]), float(r[3])) for r in rows if r[0] == 'coord'}
females = {r[1] for r in rows if r[0] == 'female'}
if set(coords) != set(civ_types):
    err('core_patch coords %s != civilizations %s' % (sorted(coords), sorted(civ_types)))
for t, (la, lo) in coords.items():
    if not (-90 <= la <= 90 and -180 <= lo <= 180):
        err('%s: bad coordinate' % t)
if females != {'LEADER_HZ_TRUNG_TRAC', 'LEADER_HZ_AMANIRENAS'}:
    err('female rows %s' % sorted(females))
art = [l.rstrip('\r\n').split('\t') for l in open(os.path.join(AP, 'art_AP.tsv'))][1:]
want = {('hz_' + t[10:].lower(), 'portrait') for t in leader_types} | {('hz_' + t[16:].lower(), 'flag') for t in civ_types}
have = {(r[0], r[1]) for r in art}
if want != have or any(len(r) != 4 or not r[3] for r in art):
    err('art_AP.tsv rows differ: missing %s extra %s' % (sorted(want - have), sorted(have - want)))
for r in art:
    try:
        r[3].encode('ascii')
    except UnicodeEncodeError:
        err('art row %s not ASCII' % r[0])

# ---------------------------------------------------------------- report
print('leaders %d, civilizations %d, text keys %d, female rows %d, art rows %d' % (len(leaders), len(civs), len(text), len(females), len(art)))
print('\n'.join(notes))
print('colours:')
print('\n'.join('  ' + r for r in color_rows))
print('city names shared with live civilizations (%d):' % len(shared))
print('\n'.join('  ' + s for s in shared))
for e in errors:
    print('ERROR ' + e)
print('verify_ap: %d errors' % len(errors))
sys.exit(1 if errors else 0)
