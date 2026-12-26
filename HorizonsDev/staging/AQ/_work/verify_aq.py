# -*- coding: utf-8 -*-
"""Checker for Horizons batch AQ (Peoples II) - the rules hz_validate.py cannot know.

    python verify_aq.py

Checks: counts (8 civilizations, 8 leaders, art defines, colours, player colours); every reference resolves against the
live mod (traits + twins, civics, religions, flavours, cloned music script ids, art styles, unit art styles, sounds,
free buildings, colours, leaders, text keys); >= 30 unique city keys per civilization, every city key has a text,
no city name repeated inside the batch, city names that another civilization already uses (reported; allowed only
where listed in ALLOWED_SHARED); all texts ASCII without % < > &; pedia lengths 120-200 words; colours: primary
readable (CIE L* >= 38), CIE76 dE >= 20 to every live primary colour, >= 25 to each other, >= 15 to AP's colours if
AP is staged, secondary contrasts with primary (dE >= 30); core_patch_AQ.tsv covers every civilization with sane
coordinates and lists the female leader; art_AQ.tsv has one portrait per leader and one flag per civilization.
Exit code 1 on any error.
"""
import glob, json, os, re, sys
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
AQ = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(AQ))
MOD = os.path.dirname(HZ)
A = os.path.join(MOD, 'Assets')
M = os.path.join(AQ, 'Modules', 'Horizons')
TXT = os.path.join(AQ, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_AQ_CIV4GameText.xml')

errors, notes = [], []


def err(m):
    errors.append(m)


def ln(e):
    return e.tag.rsplit('}', 1)[-1] if isinstance(e.tag, str) else None


def kids(e):
    return [c for c in e if ln(c)]


def t(e, name):
    for c in e:
        if ln(c) == name:
            return (c.text or '').strip()
    return None


def blk(e, name):
    for c in e:
        if ln(c) == name:
            return c
    return None


def infos(path, tag):
    root = etree.parse(path, etree.XMLParser(remove_comments=True)).getroot()
    return [e for e in root.iter() if ln(e) == tag]


def live_types(pattern, tag):
    out = set()
    for f in glob.glob(os.path.join(A, pattern), recursive=True):
        if 'zWIP' in f or f.endswith('.bak'):
            continue
        try:
            for e in infos(f, tag):
                out.add(t(e, 'Type'))
        except etree.XMLSyntaxError:
            pass
    return out


# ------------------------------------------------------------------ live reference sets
TRAITS = live_types('XML/Civilizations/CIV4TraitInfos.xml', 'TraitInfo')
CIVICS = live_types('XML/Civilizations/CIV4CivicInfos.xml', 'CivicInfo')
RELIGIONS = live_types('XML/GameInfo/CIV4ReligionInfo.xml', 'ReligionInfo') | {'NONE'}
BUILDINGS = live_types('XML/Buildings/*BuildingInfos.xml', 'BuildingInfo') | live_types('Modules/**/*BuildingInfos.xml', 'BuildingInfo')
UNITSTYLES = live_types('XML/Civilizations/CIV4UnitArtStyleTypeInfos.xml', 'UnitArtStyleTypeInfo')
COLORS = {}
for f in [os.path.join(A, 'XML', 'Interface', 'CIV4ColorVals.xml')] + glob.glob(os.path.join(A, 'Modules', '**', '*ColorVals.xml'), recursive=True):
    if 'zWIP' in f:
        continue
    for e in infos(f, 'ColorVal'):
        COLORS[t(e, 'Type')] = tuple(float(t(e, k)) for k in ('fRed', 'fGreen', 'fBlue'))
gt = etree.parse(os.path.join(A, 'XML', 'GlobalTypes.xml')).getroot()
ARTSTYLES = {(x.text or '').strip() for x in gt.iter() if ln(x) == 'ArtStyleType'}
FLAVORS = {(x.text or '').strip() for x in gt.iter() if ln(x) == 'FlavorType'}
a3d = open(os.path.join(A, 'XML', 'Audio', 'Audio3DScripts.xml'), encoding='utf-8', errors='replace').read()
a2d = open(os.path.join(A, 'XML', 'Audio', 'Audio2DScripts.xml'), encoding='utf-8', errors='replace').read()
NEG = set()
for e in infos(os.path.join(A, 'XML', 'Civilizations', 'CIV4TraitInfos.xml'), 'TraitInfo'):
    if t(e, 'bNegativeTrait') == '1':
        NEG.add(t(e, 'Type'))

# ------------------------------------------------------------------ staged files
leaders = infos(os.path.join(M, 'Horizons_AQ_CIV4LeaderHeadInfos.xml'), 'LeaderHeadInfo')
civs = infos(os.path.join(M, 'Horizons_AQ_CIV4CivilizationInfos.xml'), 'CivilizationInfo')
lart = {t(e, 'Type'): e for e in infos(os.path.join(M, 'Horizons_AQ_CIV4ArtDefines_Leaderhead.xml'), 'LeaderheadArtInfo')}
cart = {t(e, 'Type'): e for e in infos(os.path.join(M, 'Horizons_AQ_CIV4ArtDefines_Civilization.xml'), 'CivilizationArtInfo')}
cvals = {t(e, 'Type'): tuple(float(t(e, k)) for k in ('fRed', 'fGreen', 'fBlue')) for e in infos(os.path.join(M, 'Horizons_AQ_CIV4ColorVals.xml'), 'ColorVal')}
pcols = {t(e, 'Type'): e for e in infos(os.path.join(M, 'Horizons_AQ_CIV4PlayerColorInfos.xml'), 'PlayerColorInfo')}
text = {}
for e in infos(TXT, 'TEXT'):
    k = t(e, 'Tag')
    if k in text:
        err('text key twice: %s' % k)
    text[k] = t(e, 'English')

for what, n, want in (('leaders', len(leaders), 8), ('civilizations', len(civs), 8), ('leader art defines', len(lart), 8),
                      ('civ art defines', len(cart), 8), ('colours', len(cvals), 8), ('player colours', len(pcols), 8)):
    if n != want:
        err('%s: %d (want %d)' % (what, n, want))


def need_text(k, where):
    if k not in text:
        err('%s: text key %s missing' % (where, k))
        return ''
    return text[k]


def words(s):
    return len(s.split())


# ------------------------------------------------------------------ leaders
for e in leaders:
    T = t(e, 'Type')
    need_text(t(e, 'Description'), T)
    ped = need_text(t(e, 'Civilopedia'), T)
    if not 120 <= words(ped) <= 200:
        err('%s: leader pedia %d words (want 120-200)' % (T, words(ped)))
    if t(e, 'ArtDefineTag') not in lart:
        err('%s: art define %s not staged' % (T, t(e, 'ArtDefineTag')))
    tl = [t(x, 'TraitType') for x in kids(blk(e, 'Traits'))]
    base = [x for x in tl if not x.endswith('1')]
    for x in tl:
        if x not in TRAITS:
            err('%s: trait %s does not exist' % (T, x))
    if sorted(x + '1' for x in base) != sorted(x for x in tl if x.endswith('1')) or len(base) != 3:
        err('%s: traits are not 3 + 3 twins: %s' % (T, tl))
    if sum(1 for x in base if x in NEG) != 1:
        err('%s: want exactly one negative trait: %s' % (T, base))
    if t(e, 'FavoriteCivic') not in CIVICS:
        err('%s: FavoriteCivic %s does not exist' % (T, t(e, 'FavoriteCivic')))
    if t(e, 'FavoriteReligion') not in RELIGIONS:
        err('%s: FavoriteReligion %s does not exist' % (T, t(e, 'FavoriteReligion')))
    for f in kids(blk(e, 'Flavors')):
        if t(f, 'FlavorType') not in FLAVORS:
            err('%s: flavour %s does not exist' % (T, t(f, 'FlavorType')))
    for b in ('DiplomacyIntroMusicPeace', 'DiplomacyMusicPeace', 'DiplomacyIntroMusicWar', 'DiplomacyMusicWar'):
        ids = [(x.text or '').strip() for x in blk(e, b).iter() if ln(x) in ('DiploScriptId', 'DiploMusicScriptId', 'Sound')]
        ids = [x for x in ids if x]
        if not ids and 'Intro' not in b:
            err('%s: <%s> holds no script ids' % (T, b))
        for x in ids:
            if '<ScriptID>%s</ScriptID>' % x not in a2d:
                err('%s: music script %s not in Audio2DScripts.xml' % (T, x))
    notes.append('%-22s %-40s %s / %s' % (T, ', '.join(b[6:].title() for b in base), t(e, 'FavoriteCivic'), t(e, 'FavoriteReligion')))

# ------------------------------------------------------------------ trait sets vs the other new leaders (review B)
# full trait sets must differ from every live, LD and AP leader; positive pairs must differ among the 17 new leaders of
# round 6 (AP + AQ) - LD and live leaders already share pairs (e.g. Financial + Seafaring three times)
others, round6 = {}, set()
for f in glob.glob(os.path.join(HZ, 'staging', '*', 'Modules', 'Horizons', '*_CIV4LeaderHeadInfos.xml')):
    if 'Horizons_AQ_' in f:
        continue
    for e in infos(f, 'LeaderHeadInfo'):
        others[t(e, 'Type')] = [t(x, 'TraitType') for x in kids(blk(e, 'Traits')) if not t(x, 'TraitType').endswith('1')]
        if 'Horizons_AP_' in f:
            round6.add(t(e, 'Type'))
for e in infos(os.path.join(A, 'XML', 'Civilizations', 'CIV4LeaderHeadInfos.xml'), 'LeaderHeadInfo'):
    if blk(e, 'Traits') is not None:
        others.setdefault(t(e, 'Type'), [t(x, 'TraitType') for x in kids(blk(e, 'Traits')) if not t(x, 'TraitType').endswith('1')])
mine_sets = {t(e, 'Type'): [t(x, 'TraitType') for x in kids(blk(e, 'Traits')) if not t(x, 'TraitType').endswith('1')] for e in leaders}
for T, b in mine_sets.items():
    pos = frozenset(x for x in b if x not in NEG)
    for U, c in list(others.items()) + [(k, v) for k, v in mine_sets.items() if k != T]:
        if sorted(set(b)) == sorted(set(c)):
            err('%s: same trait set as %s' % (T, U))
        elif (U in round6 or U in mine_sets) and pos == frozenset(x for x in c if x not in NEG):
            err('%s: same positive pair as %s' % (T, U))

# ------------------------------------------------------------------ civilizations
used_text = set()
for e in leaders:
    used_text |= {t(e, 'Description'), t(e, 'Civilopedia')}
city_json = os.path.join(os.environ.get('AQ_SCRATCH', ''), 'citynames.json')
live_city = {}
for f in glob.glob(os.path.join(A, '**', '*.xml'), recursive=True):
    if 'GameText' not in f or 'zWIP' in f or 'Horizons_AQ_' in f:
        continue
    s = open(f, encoding='utf-8', errors='replace').read()
    for m in re.finditer(r'<Tag>(TXT_KEY_CITY_NAME_\w+)</Tag>\s*<English>([^<]*)</English>', s):
        live_city.setdefault(re.sub(r'[^a-z]', '', m.group(2).lower()), set()).add(m.group(1))
ALLOWED_SHARED = set()
all_names = {}
leader_types = {t(x, 'Type') for x in leaders}
for e in civs:
    T = t(e, 'Type')
    for k in ('Description', 'ShortDescription', 'Adjective', 'Civilopedia'):
        used_text.add(t(e, k))
        need_text(t(e, k), T)
    ped = text.get(t(e, 'Civilopedia'), '')
    if not 120 <= words(ped) <= 200:
        err('%s: civilization pedia %d words (want 120-200)' % (T, words(ped)))
    if t(e, 'ArtDefineTag') not in cart:
        err('%s: art define missing' % T)
    if t(e, 'ArtStyleType') not in ARTSTYLES:
        err('%s: ArtStyleType %s unknown' % (T, t(e, 'ArtStyleType')))
    if t(e, 'UnitArtStyleType') not in UNITSTYLES:
        err('%s: UnitArtStyleType %s unknown' % (T, t(e, 'UnitArtStyleType')))
    for k in ('CivilizationSelectionSound', 'CivilizationActionSound'):
        if '<ScriptID>%s</ScriptID>' % t(e, k) not in a3d:
            err('%s: sound %s not in Audio3DScripts.xml' % (T, t(e, k)))
    pc = t(e, 'DefaultPlayerColor')
    if pc not in pcols:
        err('%s: player colour %s not staged' % (T, pc))
    fb = [(x.text or '').strip() for x in kids(blk(e, 'FreeBuildings'))]
    for b in fb:
        if b not in BUILDINGS:
            err('%s: free building %s does not exist' % (T, b))
    if fb[0] != 'BUILDING_PALACE':
        err('%s: Palace must be the first free building' % T)
    for b in fb:
        if b.startswith('BUILDING_C_N_') and 'BUILDING_C_AC_' + b[13:] not in fb:
            err('%s: %s without its C_AC_ twin' % (T, b))
    for x in kids(blk(e, 'Leaders')):
        if t(x, 'LeaderName') not in leader_types:
            err('%s: leader %s not staged' % (T, t(x, 'LeaderName')))
    keys = [(x.text or '').strip() for x in kids(blk(e, 'Cities'))]
    if len(keys) < 30 or len(set(keys)) != len(keys):
        err('%s: %d city keys, %d unique (want >= 30 unique)' % (T, len(keys), len(set(keys))))
    for k in keys:
        used_text.add(k)
        nm = need_text(k, T)
        n = re.sub(r'[^a-z]', '', nm.lower())
        if n in all_names:
            err('%s: city %s repeats %s' % (T, nm, all_names[n]))
        all_names[n] = T
        if n in live_city and nm not in ALLOWED_SHARED:
            err('%s: city %s is already a city name in the mod (%s)' % (T, nm, ', '.join(sorted(live_city[n]))))
    notes.append('%-30s %2d cities, free buildings %s' % (T, len(keys), ' '.join(b.replace('BUILDING_', '') for b in fb[1:])))

for k, v in text.items():
    try:
        v.encode('ascii')
    except UnicodeEncodeError:
        err('%s: not ASCII' % k)
    if any(c in v for c in '%<>&'):
        err('%s: forbidden character' % k)
    if k not in used_text:
        err('%s: text key not used' % k)

# ------------------------------------------------------------------ colours


def lab(c):
    def f(u):
        return ((u + 0.055) / 1.055) ** 2.4 if u > 0.04045 else u / 12.92
    r, g, b = [f(x) for x in c]
    X = (0.4124 * r + 0.3576 * g + 0.1805 * b) / 0.95047
    Y = 0.2126 * r + 0.7152 * g + 0.0722 * b
    Z = (0.0193 * r + 0.1192 * g + 0.9505 * b) / 1.08883

    def h(v):
        return v ** (1 / 3.0) if v > 0.008856 else 7.787 * v + 16 / 116.0
    return (116 * h(Y) - 16, 500 * (h(X) - h(Y)), 200 * (h(Y) - h(Z)))


def de(a, b):
    return sum((x - y) ** 2 for x, y in zip(lab(a), lab(b))) ** 0.5


live_primary = {}
for f in [os.path.join(A, 'XML', 'Interface', 'CIV4PlayerColorInfos.xml')] + glob.glob(os.path.join(A, 'Modules', '**', '*PlayerColorInfos.xml'), recursive=True):
    if 'zWIP' in f or 'Horizons_AQ_' in f:  # our own files, once installed, are not 'live' neighbours
        continue
    for e in infos(f, 'PlayerColorInfo'):
        p = t(e, 'ColorTypePrimary')
        if p in COLORS and p not in ('COLOR_CLEAR',):
            live_primary.setdefault(p, []).append(t(e, 'Type'))
ap = {}
for f in glob.glob(os.path.join(HZ, 'staging', 'AP', 'Modules', 'Horizons', '*ColorVals.xml')):
    for e in infos(f, 'ColorVal'):
        ap[t(e, 'Type')] = tuple(float(t(e, k)) for k in ('fRed', 'fGreen', 'fBlue'))
for T, e in pcols.items():
    p, s_ = t(e, 'ColorTypePrimary'), t(e, 'ColorTypeSecondary')
    if p not in cvals:
        err('%s: primary %s not staged' % (T, p))
        continue
    if t(e, 'TextColorType') != p:
        err('%s: TextColorType should be the primary' % T)
    if s_ not in COLORS:
        err('%s: secondary %s does not exist' % (T, s_))
        continue
    c = cvals[p]
    if lab(c)[0] < 38:
        err('%s: primary too dark to read (L*=%.0f)' % (T, lab(c)[0]))
    near = sorted((de(c, COLORS[q]), q) for q in live_primary)
    if near[0][0] < 20:
        err('%s: primary within dE %.0f of live %s' % (T, near[0][0], near[0][1]))
    for q, v in cvals.items():
        if q != p and de(c, v) < 25:
            err('%s: primary within dE %.0f of %s (same batch)' % (T, de(c, v), q))
    for q, v in ap.items():
        if de(c, v) < 15:
            err('%s: primary within dE %.0f of AP colour %s' % (T, de(c, v), q))
    if de(c, COLORS[s_]) < 30:
        err('%s: secondary %s too close to primary' % (T, s_))
    notes.append('%-26s rgb %.2f %.2f %.2f / %-24s nearest live: %s dE %.0f, %s dE %.0f' % (
        T, c[0], c[1], c[2], s_, near[0][1], near[0][0], near[1][1], near[1][0]))
if not ap:
    notes.append('(AP colours not staged yet - cross-batch colour check skipped)')

# ------------------------------------------------------------------ core patch and art requests
civ_types = {t(e, 'Type') for e in civs}
rows = [r.split('\t') for r in open(os.path.join(AQ, 'core_patch_AQ.tsv')).read().splitlines() if r.strip()]
coord = {r[1]: (float(r[2]), float(r[3])) for r in rows if r[0] == 'coord'}
if set(coord) != civ_types:
    err('core_patch_AQ.tsv: coord rows %s do not match the civilizations' % sorted(set(coord) ^ civ_types))
for k, (la, lo) in coord.items():
    if not (-90 <= la <= 90 and -180 <= lo <= 180):
        err('core_patch_AQ.tsv: %s out of range' % k)
fem = [r[1] for r in rows if r[0] == 'female']
if fem != ['LEADER_HZ_TAMAR']:
    err('core_patch_AQ.tsv: female rows %s (want Tamar only)' % fem)
for r in rows:
    if r[0] not in ('coord', 'female'):
        err('core_patch_AQ.tsv: unknown row kind %s' % r[0])
art = [r.split('\t') for r in open(os.path.join(AQ, 'art_AQ.tsv')).read().splitlines()]
if art[0] != ['id', 'kind', 'subject', 'brief']:
    err('art_AQ.tsv: header %s' % art[0])
want = {('hz_' + t(e, 'Type')[10:].lower(), 'portrait') for e in leaders} | {('hz_' + t(e, 'Type')[16:].lower(), 'flag') for e in civs}
have = set()
for r in art[1:]:
    if len(r) != 4 or not all(x.strip() for x in r):
        err('art_AQ.tsv: bad row %s' % r[:2])
        continue
    have.add((r[0], r[1]))
    try:
        r[3].encode('ascii')
    except UnicodeEncodeError:
        err('art_AQ.tsv: %s not ASCII' % r[0])
if have != want:
    err('art_AQ.tsv: rows differ from the leaders / civilizations: %s' % sorted(have ^ want))
for x in sorted(want):
    pre = 'ART_DEF_LEADER_HZ_' if x[1] == 'portrait' else 'ART_DEF_CIVILIZATION_HZ_'
    if pre + x[0][3:].upper() not in (lart if x[1] == 'portrait' else cart):
        err('art id %s has no art define' % x[0])

print('\n'.join(notes))
print('\n'.join('ERROR ' + e for e in errors))
print('verify_aq: %d leaders, %d civilizations, %d text keys, %d errors' % (len(leaders), len(civs), len(text), len(errors)))
sys.exit(1 if errors else 0)
