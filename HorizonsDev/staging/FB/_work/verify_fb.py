# -*- coding: ascii -*-
"""Checker for batch FB (three religions): the rules of ROUND8_GUIDE 8.1 and ENGINE_FACTS_R8_FAITH 6.1 / 6.3 that
the general validator does not know yet (it has no ReligionInfo kind).

    python verify_fb.py          -> prints every finding, last line "verify_fb: N errors, M warnings"
"""
import collections, glob, io, os, re, sys
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
FB = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(FB))
MOD = os.path.dirname(HZ)
MODS = os.path.join(FB, 'Modules', 'Horizons')
ERR, WARN = [], []


def err(m):
    ERR.append(m)


def warn(m):
    WARN.append(m)


def parse(p):
    return etree.parse(p, etree.XMLParser(remove_comments=True)).getroot()


def ln(e):
    return etree.QName(e).localname if isinstance(e.tag, str) else None


def kid(e, tag):
    for c in e:
        if ln(c) == tag:
            return c
    return None


def txt(e, tag):
    c = kid(e, tag)
    return c.text.strip() if c is not None and c.text else None


def infos(p, tag):
    return [e for e in parse(p).iter() if ln(e) == tag]


def paths(e, pre=''):
    out = set()
    for c in e:
        if ln(c) is None:
            continue
        p = pre + '/' + ln(c)
        out.add(p)
        out |= paths(c, p)
    return out


def blank_comments(t):
    return re.sub(r'<!--.*?-->', lambda m: ' ' * len(m.group(0)), t, flags=re.S)


# ------------------------------------------------------------------ load staged files
rel_file = os.path.join(MODS, 'Horizons_FB_CIV4ReligionInfo.xml')
bld_file = os.path.join(MODS, 'Horizons_FB_CIV4BuildingInfos.xml')
unit_file = os.path.join(MODS, 'Horizons_FB_CIV4UnitInfos.xml')
art_file = os.path.join(MODS, 'Horizons_FB_CIV4ArtDefines_Unit.xml')
merge_file = os.path.join(MODS, 'zDepend_Horizons_FB_CIV4UnitInfos.xml')
text_file = os.path.join(FB, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_FB_CIV4GameText.xml')
for p in (rel_file, bld_file, unit_file, art_file, merge_file, text_file):
    if not os.path.isfile(p):
        err('missing file %s' % p)
if ERR:
    print('\n'.join('ERROR ' + e for e in ERR))
    sys.exit(1)

rels = infos(rel_file, 'ReligionInfo')
blds = infos(bld_file, 'BuildingInfo')
units = infos(unit_file, 'UnitInfo')
arts = infos(art_file, 'UnitArtInfo')
merge = infos(merge_file, 'UnitInfo')
texts = {}
for e in parse(text_file).iter():
    if ln(e) == 'TEXT':
        texts[txt(e, 'Tag')] = txt(e, 'English') or ''

# root paths (the loader's literal path, CvXMLLoadUtilitySet.cpp 801)
root = parse(rel_file)
if not (ln(root) == 'Civ4ReligionInfo' and ln(root[0]) == 'ReligionInfos'):
    err('religion file root must be Civ4ReligionInfo/ReligionInfos/ReligionInfo')

# ------------------------------------------------------------------ live corpus
live_rel_file = os.path.join(MOD, 'Assets', 'XML', 'GameInfo', 'CIV4ReligionInfo.xml')
live_rels = infos(live_rel_file, 'ReligionInfo')
live_paths = set()
for r in live_rels:
    live_paths |= paths(r)
live_tga = dict((txt(r, 'Type'), int(txt(r, 'iTGAIndex'))) for r in live_rels)
live_techs = set(txt(r, 'TechPrereq') for r in live_rels)

# other round-8 religion batches being staged at the same time (FA)
other_tga = {}
for p in glob.glob(os.path.join(HZ, 'staging', '[A-Z][A-Z]', 'Modules', 'Horizons', '*_CIV4ReligionInfo.xml')):
    if os.path.abspath(p) == os.path.abspath(rel_file):
        continue
    try:
        for r in infos(p, 'ReligionInfo'):
            other_tga[txt(r, 'Type')] = int(txt(r, 'iTGAIndex') or -1)
    except Exception as ex:
        warn('could not read %s: %s' % (p, ex))

# ------------------------------------------------------------------ religions
EXPECT_TGA = {'RELIGION_HZ_MANICHAEISM': 32, 'RELIGION_HZ_SPIRITISM': 33, 'RELIGION_HZ_GAIANISM': 34}
my_tga = {}
techs_tsv = {}
for line in io.open(os.path.join(FB, 'techs_FB.tsv'), encoding='ascii').read().splitlines()[1:]:
    p = line.split('\t')
    techs_tsv[p[0]] = p
unit_types = dict((txt(u, 'Type'), u) for u in units)
bld_types = dict((txt(b, 'Type'), b) for b in blds)
for r in rels:
    t = txt(r, 'Type')
    for p in sorted(paths(r) - live_paths):
        err('[%s] tag path %s is not used by any live ReligionInfo' % (t, p))
    tga = txt(r, 'iTGAIndex')
    if tga is None:
        err('[%s] no iTGAIndex: the engine erases the religion (ENGINE_FACTS_R8_FAITH 2.1 trap 1)' % t)
        continue
    my_tga[t] = int(tga)
    if EXPECT_TGA.get(t) != int(tga):
        err('[%s] iTGAIndex %s, the guide fixes %s' % (t, tga, EXPECT_TGA.get(t)))
    tech = txt(r, 'TechPrereq')
    if tech in live_techs:
        err('[%s] TechPrereq %s already founds a live religion' % (t, tech))
    if tech not in techs_tsv:
        err('[%s] TechPrereq %s has no row in techs_FB.tsv' % (t, tech))
    if not (tech or '').startswith('TECH_HZ_'):
        err('[%s] TechPrereq must be a NEW technology' % t)
    for k in ('Description', 'Adjective', 'Civilopedia'):
        if txt(r, k) not in texts:
            err('[%s] <%s> %s has no text' % (t, k, txt(r, k)))
    if txt(r, 'Description') != 'TXT_KEY_' + tech:
        err('[%s] Description should be the founding tech\'s key (live convention)' % t)
    for k in ('_QUOTE', '_STRATEGY'):
        if 'TXT_KEY_' + tech + k not in texts:
            err('[%s] missing %s' % (t, 'TXT_KEY_' + tech + k))
    fu = txt(r, 'FreeUnit')
    if fu not in unit_types:
        err('[%s] FreeUnit %s is not a staged unit' % (t, fu))
    for blk in ('GlobalReligionCommerces', 'HolyCityCommerces', 'StateReligionCommerces'):
        c = kid(r, blk)
        if c is None or len([x for x in c if ln(x)]) != 3:
            err('[%s] %s must hold exactly 3 values (gold, research, culture)' % (t, blk))
    btn = txt(r, 'Button')
    if not btn or not btn.endswith('.dds'):
        err('[%s] Button missing' % t)
all_tga = list(live_tga.values()) + list(other_tga.values()) + list(my_tga.values())
dups = [k for k, n in collections.Counter(all_tga).items() if n > 1]
if dups:
    err('duplicate iTGAIndex across live + staged religions: %s' % dups)
if max(all_tga) > 49:
    err('iTGAIndex above 49 (GAMEFONT_TGA_RELIGIONS = 50)')
missing = sorted(set(range(0, max(all_tga) + 1)) - set(all_tga))
if missing:
    warn('TGA indices not yet contiguous (live + staged): %s missing - expected while batch FA is unfinished' % missing)
if len(rels) != 3:
    err('expected 3 religions, found %d' % len(rels))

# ------------------------------------------------------------------ techs_FB.tsv
FLAV = re.compile(r'^FLAVOR_[A-Z]+:\d+$')
for tech, p in techs_tsv.items():
    if len(p) != 9:
        err('techs_FB.tsv row %s has %d columns, header has 9' % (tech, len(p)))
        continue
    _, name, era, under, adv, fl, effx, qs, note = p
    if effx:
        err('%s: effects must stay empty (religion techs carry no direct effect)' % tech)
    if adv != 'ADVISOR_RELIGION':
        err('%s advisor %s (all live religion techs use ADVISOR_RELIGION)' % (tech, adv))
    for f in fl.split(';'):
        if not FLAV.match(f):
            err('%s bad flavour %s' % (tech, f))
        elif f.startswith('FLAVOR_MILITARY') and int(f.split(':')[1]) > 3:
            err('%s FLAVOR_MILITARY above 3' % tech)
    unders = under.split()
    if not 1 <= len(unders) <= 2:
        err('%s leaf_under needs one or two live technologies' % tech)
    tree = io.open(os.path.join(HZ, 'content', 'r8', 'tech_tree_r8.tsv'), encoding='utf-8').read()
    for u in unders:
        if not re.search(r'^%s\t' % re.escape(u), tree, re.M):
            err('%s leaf_under %s is not a live technology (tech_tree_r8.tsv)' % (tech, u))
    if texts.get('TXT_KEY_' + tech) != name:
        err('%s: text name %r differs from techs_FB.tsv %r' % (tech, texts.get('TXT_KEY_' + tech), name))

# ------------------------------------------------------------------ buildings: one full set per religion
REQ = ['SPECIALBUILDING_TEMPLE', 'SPECIALBUILDING_MONASTERY', 'SPECIALBUILDING_CATHEDRAL']
by_rel = collections.defaultdict(list)
for b in blds:
    t = txt(b, 'Type')
    rt = txt(b, 'ReligionType')
    by_rel[rt].append(b)
    if rt not in my_tga:
        err('[%s] ReligionType %s is not one of the batch' % (t, rt))
    for k in ('Description', 'Civilopedia', 'Strategy'):
        if txt(b, k) not in texts:
            err('[%s] <%s> has no text' % (t, k))
    if txt(b, 'HolyCity'):
        if txt(b, 'iCost') is not None:
            err('[%s] a shrine has no iCost (prophet-built)' % t)
        if txt(b, 'GlobalReligionCommerce') != rt:
            err('[%s] shrine without GlobalReligionCommerce of its religion' % t)
    else:
        if txt(b, 'PrereqReligion') != rt:
            err('[%s] PrereqReligion must be its own religion' % t)
        if txt(b, 'iCost') is None:
            err('[%s] no iCost' % t)
    if txt(b, 'SpecialBuildingType') == 'SPECIALBUILDING_CATHEDRAL':
        pic = kid(b, 'PrereqInCityBuildings')
        temples = [txt(x, 'SpecialBuildingType') for x in blds
                   if pic is not None and txt(x, 'Type') in [c.text for c in pic if ln(c)]]
        if 'SPECIALBUILDING_TEMPLE' not in temples:
            err('[%s] the cathedral must require its temple in the city' % t)
    mc = kid(b, 'MapCategoryTypes')
    if mc is None or [c.text for c in mc if ln(c)] != ['MAPCATEGORY_EARTH']:
        warn('[%s] not Earth-only' % t)
shrines = []
for rt in my_tga:
    lst = by_rel[rt]
    specials = [txt(b, 'SpecialBuildingType') for b in lst]
    for s in REQ:
        if specials.count(s) != 1:
            err('[%s] needs exactly one %s (has %d)' % (rt, s, specials.count(s)))
    sh = [b for b in lst if txt(b, 'HolyCity') == rt]
    if len(sh) != 1:
        err('[%s] needs exactly one holy-city shrine' % rt)
    shrines += [txt(b, 'Type') for b in sh]
    extra = [b for b in lst if txt(b, 'SpecialBuildingType') is None and not txt(b, 'HolyCity')]
    if len(extra) < 2:
        err('[%s] needs two further buildings of its own (has %d)' % (rt, len(extra)))

# costs: house table at the founding tech's cost_col (generator's choice, re-derived here)
sys.path.insert(0, HERE)
import gen_fb   # noqa: E402  (pure data + functions; main() is not run on import)
for e in gen_fb.SPEC:
    b = bld_types.get('BUILDING_' + e['key'])
    if b is None:
        err('generator entry %s not in the XML (re-run gen_fb.py)' % e['key'])
        continue
    exp = gen_fb.bcost(e)
    got = txt(b, 'iCost')
    if (exp is None) != (got is None) or (exp is not None and int(got) != exp):
        err('[BUILDING_%s] iCost %s, expected %s' % (e['key'], got, exp))
for r in gen_fb.RELS:
    col, src = gen_fb.cost_col(r['tech'])
    if src != 'plan':
        warn('%s: costs use the ESTIMATED cost_col %d - re-run gen_fb.py once TECH_PLAN_R8.tsv has the row' % (r['tech'], col))

# ------------------------------------------------------------------ missionaries, art, prophet merge
art_types = set(txt(a, 'Type') for a in arts)
for u in units:
    t = txt(u, 'Type')
    rr = txt(u, 'PrereqReligion')
    if rr not in my_tga:
        err('[%s] PrereqReligion %s not of the batch' % (t, rr))
    if txt(u, 'DefaultUnitAI') != 'UNITAI_MISSIONARY':
        err('[%s] DefaultUnitAI must be UNITAI_MISSIONARY' % t)
    spreads = [txt(s, 'ReligionType') for s in u.iter() if ln(s) == 'ReligionSpread']
    if spreads != [rr]:
        err('[%s] ReligionSpreads must name only its own religion' % t)
    pab = kid(u, 'PrereqAndBuildings')
    pab = [c.text for c in pab if ln(c)] if pab is not None else []
    mons = [txt(b, 'Type') for b in by_rel[rr] if txt(b, 'SpecialBuildingType') == 'SPECIALBUILDING_MONASTERY']
    if pab != mons:
        err('[%s] PrereqAndBuildings %s should be its monastery %s' % (t, pab, mons))
    if txt(u, 'Capture') != t:
        err('[%s] Capture should be itself (live convention)' % t)
    tags = [e.text for e in u.iter() if ln(e) == 'EarlyArtDefineTag']
    for a in tags:
        if a not in art_types:
            err('[%s] art define %s not staged' % (t, a))
    for k in ('Description', 'Civilopedia'):
        if txt(u, k) not in texts:
            err('[%s] <%s> has no text' % (t, k))
for a in arts:
    nif = txt(a, 'NIF')
    if not nif:
        err('[%s] no NIF' % txt(a, 'Type'))
if len(merge) != 1 or txt(merge[0], 'Type') != 'UNIT_PROPHET':
    err('zDepend file must hold exactly the UNIT_PROPHET merge entry')
else:
    m = merge[0]
    sp = set(txt(s, 'ReligionType') for s in m.iter() if ln(s) == 'ReligionSpread')
    if sp != set(my_tga):
        err('prophet merge ReligionSpreads %s != the batch religions' % sorted(sp))
    bl = set(c.text for c in kid(m, 'Buildings') if ln(c)) if kid(m, 'Buildings') is not None else set()
    if bl != set(shrines):
        err('prophet merge Buildings %s != the shrines %s' % (sorted(bl), sorted(shrines)))
    if txt(m, 'FormationType') != 'FORMATION_TYPE_DEFAULT':
        err('prophet merge must restate FormationType')

# ------------------------------------------------------------------ texts: ASCII, forbidden characters, lengths
raw = io.open(text_file, encoding='utf-8').read()
if any(ord(ch) > 127 for ch in raw):
    err('GameText holds non-ASCII characters')
for k, v in texts.items():
    if re.search(r'[%<>&]', v):
        err('[%s] forbidden character (percent, <, >, &)' % k)
    if '--' in v or chr(0x2014) in v:
        err('[%s] long dash' % k)
    if k.endswith('_QUOTE'):
        if len(v) > 220:
            err('[%s] quote is %d characters (max 220)' % (k, len(v)))
        if not re.match(r'^".+" - .+$', v):
            err('[%s] quote not in the live format "..." - Author' % k)
    if k.endswith('_PEDIA') and k.startswith('TXT_KEY_TECH_'):
        n = len(v.split())
        if not 120 <= n <= 200:
            err('[%s] technology pedia has %d words (120-200)' % (k, n))
    elif k.endswith('_PEDIA') and len(v.split()) < 60:
        warn('[%s] pedia only %d words' % (k, len(v.split())))

# ------------------------------------------------------------------ display names: no collision with anything
names_tsv = os.path.join(HZ, 'content', 'r8', 'names_existing_r8.tsv')
existing = collections.defaultdict(list)
for line in io.open(names_tsv, encoding='utf-8').read().splitlines()[1:]:
    p = line.split('\t')
    if len(p) > 2 and p[2]:
        existing[p[2].strip().lower()].append(p[1])
mine = dict((k, v) for k, v in texts.items() if not re.search(r'_(PEDIA|QUOTE|STRATEGY|ADJECTIVE)$', k))
for k, v in mine.items():
    if v.lower() in existing:
        err('[%s] display name %r already exists: %s' % (k, v, existing[v.lower()][:3]))
# other staged batches (round 8 writes in parallel)
for p in glob.glob(os.path.join(HZ, 'staging', '[A-Z][A-Z]', 'XML', 'GameText', 'Modules', 'Horizons', '*.xml')):
    if os.path.abspath(p) == os.path.abspath(text_file):
        continue
    try:
        t = blank_comments(io.open(p, encoding='utf-8', errors='replace').read())
    except Exception:
        continue
    for m in re.finditer(r'<Tag>([^<]+)</Tag>\s*<English>([^<]*)</English>', t):
        tag, val = m.group(1), m.group(2).strip()
        if re.search(r'_(PEDIA|QUOTE|STRATEGY|HELP|ADJECTIVE)$', tag):
            continue
        for k, v in mine.items():
            if val.lower() == v.lower():
                err('[%s] display name %r also used by %s in %s' % (k, v, tag, os.path.relpath(p, HZ)))
            if tag == k:
                err('[%s] text key also defined in %s' % (k, os.path.relpath(p, HZ)))

# ------------------------------------------------------------------ art requests
art_rows = [l.split('\t') for l in io.open(os.path.join(FB, 'art_FB.tsv'), encoding='ascii').read().splitlines()[1:]]
have = set((r[0], r[1]) for r in art_rows)
for r in gen_fb.RELS:
    n = r['tech'][len('TECH_HZ_'):].lower()
    for need in (('hz_tech_' + n, 'icon'), ('hz_rel_' + n, 'icon'), ('hz_rel_' + n, 'glyph')):
        if need not in have:
            err('art_FB.tsv lacks %s %s' % need)
for e in gen_fb.SPEC:
    i = 'hz_' + e['key'][len('HZ_'):].lower()
    if (i, 'icon') not in have:
        err('art_FB.tsv lacks %s icon' % i)
    if e['tier'] in ('SHRINE', 'NW') and (i, 'splash') not in have:
        err('art_FB.tsv lacks %s splash' % i)
for u in gen_fb.UNITS:
    if ('hz_' + u['key'][len('HZ_'):].lower(), 'icon') not in have:
        err('art_FB.tsv lacks the icon of %s' % u['key'])

for w in WARN:
    print('WARN  ' + w)
for e in ERR:
    print('ERROR ' + e)
print('verify_fb: %d errors, %d warnings (%d religions, %d buildings, %d units, %d text keys)'
      % (len(ERR), len(WARN), len(rels), len(blds), len(units), len(texts)))
sys.exit(1 if ERR else 0)
