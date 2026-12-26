# -*- coding: ascii -*-
"""Checker for Horizons batch JC (round 11, nine corporations). Read-only. Pattern: staging\\FC\\_work\\verify_fc.py.

    python verify_jc.py

Rules (ENGINE_FACTS_R8_FAITH.md 2.1, 4.2, 6.2, 6.3; PRIMER_R11 4.9; DECISIONS_R11 3):
  C1  iTGAIndex present, unique across core + modules + staging, contiguous 31..39 after the highest other (30)
  C2  prereq bonuses exist in a loaded bonus file and share NO bonus with any other corporation (core, installed
      modules, every staged batch) or with each other; prints THE RESOURCE TABLE of every corporation and each
      bonus's TechCityTrade (column on the new grid; LATER = tradeable only after the HQ technology)
  C3  per corporation: one HQ (SPECIALBUILDING_CORPORATION_HQ, FoundsCorporation, GlobalCorporationCommerce,
      iMaxGlobalInstances 1, iCost -1 or none = never built by production), listed in a Great Person merge entry;
      one office (SPECIALBUILDING_CORPORATION, PrereqCorporation, iCost); one executive (UNITAI_MISSIONARY,
      CorporationSpreads, PrereqCorporation, PrereqAndBuildings = the HQ, FormationType)
  C4  HQ / office technology: a live enabled technology or a round-11 plan / draft must technology, at new-grid
      column 25 or later (cut-off, DECISIONS_R11 3); HQ and office on the same technology
  C5  merge entries: live Great Person units, only Type / Buildings / FormationType, none of the loss-list tags
  C6  map categories equal on HQ / office / executive and include EARTH; space firms EARTH + all seven space
      categories, executive crosses space; upkeep: space firm <= 70 gold at size 340, HQ commerces <= 4
  C7  texts: every referenced key exists and is referenced, ASCII, no percent, no markup, no long dashes; no digit in
      a Strategy text
  C8  prices: office iCost = gen_jc.office_cost, executive iCost = gen_jc.exec_cost (house rule at cost_col)
  C9  art: art_JC.tsv has an icon for every corporation, building and unit and a glyph for every corporation (cells
      8650 + 2 TGA and 8651 + 2 TGA named); unit art defines exist and point at model files live defines use
"""
import io, os, re, sys, glob, json
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
JC = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(JC))
MOD = os.path.dirname(HZ)
ASSETS = os.path.join(MOD, 'Assets')
R11 = os.path.join(HZ, 'content', 'r11')
sys.path.insert(0, HERE)
import gen_jc as G          # noqa: E402  (reads the plan and the cost table; prints nothing on import)

SPACE = {'MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_LUNAR', 'MAPCATEGORY_MARTIAN', 'MAPCATEGORY_VENUSIAN',
         'MAPCATEGORY_JOVIAN', 'MAPCATEGORY_TITANIC', 'MAPCATEGORY_SOLAR_SYSTEM'}
LOSS_TAGS = ['CivilizationNames', 'ExtraHoverText', 'iAttackCombatModifier', 'iDefenseCombatModifier']
GP_UNITS = {'UNIT_MERCHANT', 'UNIT_SCIENTIST', 'UNIT_GREAT_ENGINEER', 'UNIT_GREAT_ADMIRAL', 'UNIT_ARTIST',
            'UNIT_GREAT_GENERAL', 'UNIT_PROPHET'}
CUTOFF = 24

errors = []
notes = []


def err(rule, msg):
    errors.append('%s %s' % (rule, msg))


def blank_comments(s):
    return re.sub(r'<!--.*?-->', lambda m: ' ' * len(m.group()), s, flags=re.S)


def strip_ns(root):
    for el in root.iter():
        if isinstance(el.tag, str) and '}' in el.tag:
            el.tag = el.tag.split('}', 1)[1]
    return root


def load(path):
    return strip_ns(ET.fromstring(blank_comments(io.open(path, encoding='utf-8', errors='replace').read()).encode('utf-8')))


def t(el, tag, default=None):
    x = el.find(tag)
    return x.text.strip() if x is not None and x.text else default


def lst(el, path):
    return [x.text.strip() for x in el.findall(path) if x.text]


def tsv(path):
    lines = io.open(path, encoding='utf-8').read().splitlines()
    head = lines[0].split('\t')
    return [dict(zip(head, ln.split('\t'))) for ln in lines[1:] if ln.strip()]


MODS = os.path.join(JC, 'Modules', 'Horizons')
TXT_FILE = os.path.join(JC, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_JC_CIV4GameText.xml')
corp_root = load(os.path.join(MODS, 'Horizons_JC_CIV4CorporationInfo.xml'))
bld_root = load(os.path.join(MODS, 'Horizons_JC_CIV4BuildingInfos.xml'))
unit_root = load(os.path.join(MODS, 'Horizons_JC_CIV4UnitInfos.xml'))
merge_root = load(os.path.join(MODS, 'zDepend_Horizons_JC_CIV4UnitInfos.xml'))
art_root = load(os.path.join(MODS, 'Horizons_JC_CIV4ArtDefines_Unit.xml'))
text_root = load(TXT_FILE)
TEXT = dict((t(x, 'Tag'), t(x, 'English')) for x in text_root.findall('TEXT'))

corps = corp_root.findall('.//CorporationInfo')
blds = dict((t(b, 'Type'), b) for b in bld_root.findall('.//BuildingInfo'))
units = dict((t(u, 'Type'), u) for u in unit_root.findall('.//UnitInfo'))
merges = merge_root.findall('.//UnitInfo')
arts = dict((t(a, 'Type'), a) for a in art_root.findall('.//UnitArtInfo'))
R = G.R
GRID = dict((d['type'], float(d['x_new'])) for d in tsv(os.path.join(R11, 'weave', 'grid_after.tsv'))
            if d.get('x_new', '').strip())


def new_col(tech):
    if tech in G.PLAN_ROWS:
        return float(G.PLAN_ROWS[tech]['x_new'])
    return GRID.get(tech)


# ---------------------------------------------------------------- other corporations
other_corps = {}          # Type -> (tga, [bonuses], source)
files = [os.path.join(ASSETS, 'XML', 'GameInfo', 'CIV4CorporationInfo.xml')]
files += [f for f in glob.glob(os.path.join(ASSETS, 'Modules', '**', '*.xml'), recursive=True)
          if f.lower().endswith('_civ4corporationinfo.xml')]
files += [f for f in glob.glob(os.path.join(HZ, 'staging', '*', 'Modules', '**', '*.xml'), recursive=True)
          if f.lower().endswith('_civ4corporationinfo.xml') and os.sep + 'JC' + os.sep not in f]
for f in files:
    for c in load(f).findall('.//CorporationInfo'):
        other_corps[t(c, 'Type')] = (int(t(c, 'iTGAIndex', '-1')), lst(c, 'PrereqBonuses/BonusType'),
                                     os.path.relpath(f, MOD))
live_max = max(v[0] for v in other_corps.values())
notes.append('other corporations read: %d (%d files: core, installed modules, staged batches), highest iTGAIndex %d'
             % (len(other_corps), len(files), live_max))

# ---------------------------------------------------------------- C1 TGA
tgas = [int(t(c, 'iTGAIndex', '-1')) for c in corps]
if sorted(tgas) != list(range(live_max + 1, live_max + 1 + len(corps))):
    err('C1', 'TGA indices %s are not contiguous after the highest other %d' % (sorted(tgas), live_max))
if sorted(tgas) != list(range(31, 31 + len(corps))):
    err('C1', 'TGA indices %s do not start at 31 (PRIMER 4.9: 31-49 free)' % sorted(tgas))
for c, g in zip(corps, tgas):
    for o, v in other_corps.items():
        if v[0] == g:
            err('C1', '%s shares iTGAIndex %d with %s' % (t(c, 'Type'), g, o))
    if g > 49:
        err('C1', '%s iTGAIndex %d above 49' % (t(c, 'Type'), g))
sch = io.open(os.path.join(ASSETS, 'XML', 'Schema', 'C2C_CIV4GameInfoSchema.xml'), encoding='utf-8').read()
m = re.search(r'<ElementType name="CorporationInfo".*?</ElementType>', sch, re.S)
order = re.findall(r'<element type="([^"]+)"', m.group(0))
for c in corps:
    tags = [ch.tag for ch in c]
    if any(tg not in order for tg in tags) or [order.index(tg) for tg in tags] != sorted(order.index(tg) for tg in tags):
        err('C1', '%s: tags not in schema order: %s' % (t(c, 'Type'), tags))

# ---------------------------------------------------------------- C2 bonuses
BON = {}
bfiles = glob.glob(os.path.join(ASSETS, 'XML', 'Terrain', '*BonusInfos.xml'))
bfiles += [f for f in glob.glob(os.path.join(ASSETS, 'Modules', '**', '*BonusInfos.xml'), recursive=True)
           if 'zWIP' not in f]
for f in bfiles:
    for b in load(f).findall('.//BonusInfo'):
        d = BON.setdefault(t(b, 'Type'), {})
        for tg in ('TechCityTrade', 'TechReveal', 'BonusClassType'):
            if t(b, tg):
                d[tg] = t(b, tg)
names = dict((r['type'], r) for r in tsv(os.path.join(R11, 'names_existing_r11.tsv')) if r['kind'] == 'bonus')
seen = {}
table = []
for c in corps:
    ct = t(c, 'Type')
    bon = lst(c, 'PrereqBonuses/BonusType')
    if not bon:
        err('C2', '%s has no prereq bonus' % ct)
    hq_tech = None
    for bl in blds.values():
        if t(bl, 'FoundsCorporation') == ct:
            hq_tech = t(bl, 'PrereqTech')
    hx = new_col(hq_tech)
    if hx is None:          # a draft technology without a cell yet: judged at its live fallback's column
        gc = [x for x in G.CORPS if G.corp_type(x) == ct][0]
        hx = new_col(gc.get('fallback')) or 0
        hq_tech = '%s (draft; fallback %s col %d)' % (hq_tech, gc.get('fallback'), hx)
    cells = []
    for b in bon:
        if b not in BON:
            err('C2', '%s: unknown bonus %s' % (ct, b))
            continue
        if names.get(b, {}).get('dead'):
            err('C2', '%s: dead bonus %s' % (ct, b))
        for o, v in other_corps.items():
            if b in v[1]:
                err('C2', '%s competes with %s (shared bonus %s)' % (ct, o, b))
        if b in seen:
            err('C2', '%s competes with %s (shared bonus %s)' % (ct, seen[b], b))
        seen[b] = ct
        tt = BON[b].get('TechCityTrade')
        if not tt or not R['techs'].get(tt, {}).get('enabled'):
            err('C2', '%s: bonus %s has no live enabled TechCityTrade (%s)' % (ct, b, tt))
        tx = new_col(tt) or 0
        cells.append('%s [%s, col %d%s]' % (names.get(b, {}).get('name', b), tt, tx, ' LATER' if tx > hx else ''))
    if all('LATER' in x for x in cells):
        err('C2', '%s: no resource is tradeable when its HQ technology arrives' % ct)
    table.append('| %s | %s | %s |' % (TEXT.get(t(c, 'Description'), ct), hq_tech, '; '.join(cells)))
all_used = {}
for o, v in other_corps.items():
    for b in v[1]:
        all_used.setdefault(b, []).append(o)
for c in corps:
    for b in lst(c, 'PrereqBonuses/BonusType'):
        all_used.setdefault(b, []).append(t(c, 'Type'))
shared = dict((b, v) for b, v in all_used.items() if len(v) > 1)
jc_bonus = set(seen)
notes.append('RESOURCE TABLE (JC): corporation | HQ technology | resources [TechCityTrade, new-grid column]')
notes += table
notes.append('every corporation in the game: %d, distinct prereq resources %d; resources shared by two or more '
             'corporations: %d, of them JC resources: %d (%s)'
             % (len(other_corps) + len(corps), len(all_used), len(shared), len(jc_bonus & set(shared)),
                ', '.join(sorted(jc_bonus & set(shared))) or 'none'))

# ---------------------------------------------------------------- C3 / C4 / C6 structure
gp_lists = {}
for m in merges:
    gp_lists[t(m, 'Type')] = lst(m, 'Buildings/BuildingType')
for c in corps:
    ct = t(c, 'Type')
    hqs = [b for b in blds.values() if t(b, 'FoundsCorporation') == ct]
    offs = [b for b in blds.values() if t(b, 'PrereqCorporation') == ct]
    exs = [u for u in units.values() if t(u, 'PrereqCorporation') == ct]
    if len(hqs) != 1 or len(offs) != 1 or len(exs) != 1:
        err('C3', '%s: %d HQ, %d office, %d executive (want 1 each)' % (ct, len(hqs), len(offs), len(exs)))
        continue
    hq, off, ex = hqs[0], offs[0], exs[0]
    hqt = t(hq, 'Type')
    if t(hq, 'SpecialBuildingType') != 'SPECIALBUILDING_CORPORATION_HQ':
        err('C3', '%s: not SPECIALBUILDING_CORPORATION_HQ' % hqt)
    if t(hq, 'GlobalCorporationCommerce') != ct:
        err('C3', '%s: GlobalCorporationCommerce' % hqt)
    if t(hq, 'iMaxGlobalInstances') != '1':
        err('C3', '%s: iMaxGlobalInstances' % hqt)
    if t(hq, 'iCost', '-1') != '-1':
        err('C3', '%s: an HQ is never built by production (iCost -1 = the engine default, CvBuildingInfo.cpp 2119)'
            % hqt)
    builders = [g for g, l in gp_lists.items() if hqt in l]
    if not builders:
        err('C3', '%s: no Great Person merge lists it - it could never be built' % hqt)
    if t(hq, 'GreatPeopleUnitType') not in builders:
        err('C3', '%s: GreatPeopleUnitType %s is not one of its builders %s' % (hqt, t(hq, 'GreatPeopleUnitType'),
                                                                               builders))
    if t(off, 'SpecialBuildingType') != 'SPECIALBUILDING_CORPORATION' or off.find('iCost') is None:
        err('C3', '%s: office needs SPECIALBUILDING_CORPORATION and iCost' % t(off, 'Type'))
    et = t(ex, 'Type')
    if t(ex, 'DefaultUnitAI') != 'UNITAI_MISSIONARY' or 'UNITAI_MISSIONARY' not in lst(ex, 'UnitAIs/UnitAI/UnitAIType'):
        err('C3', '%s: UNITAI_MISSIONARY' % et)
    if lst(ex, 'CorporationSpreads/CorporationSpread/CorporationType') != [ct]:
        err('C3', '%s: CorporationSpreads' % et)
    if lst(ex, 'PrereqAndBuildings/BuildingType') != [hqt]:
        err('C3', '%s: PrereqAndBuildings must be the HQ' % et)
    if t(ex, 'FormationType') != 'FORMATION_TYPE_DEFAULT':
        err('C3', '%s: FormationType' % et)
    # C4
    if t(hq, 'PrereqTech') != t(off, 'PrereqTech'):
        err('C4', '%s: HQ and office on different technologies' % ct)
    tech = t(hq, 'PrereqTech')
    known = R['techs'].get(tech, {}).get('enabled') or tech in G.PLAN_ROWS or tech in G.DRAFT_ROWS
    if not known:
        err('C4', '%s: %s is neither a live enabled technology nor a round-11 plan / draft must technology' % (hqt, tech))
    col = new_col(tech)
    if col is not None and col <= CUTOFF:
        err('C4', '%s: %s at new-grid column %s is at or before the cut-off %d' % (hqt, tech, col, CUTOFF))
    if col is None and tech not in G.DRAFT_ROWS:
        err('C4', '%s: %s has no column' % (hqt, tech))
    # C6
    cat = [set(lst(e, 'MapCategoryTypes/MapCategoryType')) for e in (hq, off, ex)]
    if not (cat[0] == cat[1] == cat[2]) or 'MAPCATEGORY_EARTH' not in cat[0]:
        err('C6', '%s: HQ / office / executive map categories differ or lack EARTH' % ct)
    if cat[0] & SPACE:
        if cat[0] != SPACE | {'MAPCATEGORY_EARTH'}:
            err('C6', '%s: a space firm needs EARTH + all seven space categories' % ct)
        for tag in ('bCanMoveAllTerrain', 'bCanMoveImpassable', 'bIgnoreTerrainCost'):
            if t(ex, tag) != '1':
                err('C6', '%s: space executive lacks %s' % (et, tag))
        if lst(ex, 'TerrainImpassableTypes/TerrainType') != ['TERRAIN_SUN']:
            err('C6', '%s: space executive must not enter TERRAIN_SUN' % et)
    # upkeep, CvCity::calculateCorporationMaintenanceTimes100 (facts 4.2): (100 x sum(HQ commerces) + iMaintenance x
    # copies of prereq bonuses x world %) x (17 + pop) / 18 x handicap %; shown: one copy of each bonus, 100 / 100
    maint = int(t(c, 'iMaintenance'))
    nb = len(lst(c, 'PrereqBonuses/BonusType'))
    hqc = sum(int(x) for x in lst(c, 'HeadquarterCommerces/iHeadquarterCommerce'))
    base = 100 * hqc + maint * nb
    up10, up340 = base * 27 / 18.0 / 100, base * 357 / 18.0 / 100
    notes.append('  %-36s upkeep per city with all resources: size 10 %.1f gold, size 340 %.1f gold' % (ct, up10, up340))
    if cat[0] & SPACE and up340 > 70:
        err('C6', '%s: upkeep %.0f gold at size 340 is not low (PRIMER 4.9)' % (ct, up340))
    if hqc > 4:
        err('C6', '%s: HeadquarterCommerces sum %d above the live 4' % (ct, hqc))
    # C8 prices
    gc = [x for x in G.CORPS if G.corp_type(x) == ct][0]
    if t(off, 'iCost') != str(G.office_cost(gc)):
        err('C8', '%s: office iCost %s, rule %d' % (t(off, 'Type'), t(off, 'iCost'), G.office_cost(gc)))
    if t(ex, 'iCost') != str(G.exec_cost(gc)):
        err('C8', '%s: executive iCost %s, rule %d' % (et, t(ex, 'iCost'), G.exec_cost(gc)))

# ---------------------------------------------------------------- C5 merges
live_units = {}
for f in glob.glob(os.path.join(ASSETS, 'XML', 'Units', '*UnitInfos.xml')):
    for u in load(f).findall('.//UnitInfo'):
        live_units[t(u, 'Type')] = u
for m in merges:
    mt = t(m, 'Type')
    if mt not in GP_UNITS or mt not in live_units:
        err('C5', 'merge entry %s is not a live Great Person unit' % mt)
        continue
    tags = sorted(set(ch.tag for ch in m))
    if tags != ['Buildings', 'FormationType', 'Type']:
        err('C5', 'merge entry %s carries %s' % (mt, tags))
    if t(m, 'FormationType') != 'FORMATION_TYPE_DEFAULT':
        err('C5', 'merge entry %s: FormationType' % mt)
    for lt in LOSS_TAGS:
        if live_units[mt].find(lt) is not None:
            err('C5', 'live %s has %s, which a sparse merge loses - restate it' % (mt, lt))
    if t(live_units[mt], 'FormationType') != 'FORMATION_TYPE_DEFAULT':
        err('C5', 'live %s FormationType is not the default' % mt)
    for b in lst(m, 'Buildings/BuildingType'):
        if b not in blds:
            err('C5', 'merge entry %s lists %s, which is not a JC building' % (mt, b))

# ---------------------------------------------------------------- C7 texts
refs = set()
for root in (corp_root, bld_root, unit_root):
    for el in root.iter():
        if el.text and el.text.strip().startswith('TXT_KEY_'):
            refs.add(el.text.strip())
for k in sorted(refs):
    if k not in TEXT:
        err('C7', 'missing text %s' % k)
for k in TEXT:
    if k not in refs:
        err('C7', 'text %s is not referenced' % k)
raw = io.open(TXT_FILE, encoding='utf-8').read()
for i, ch in enumerate(raw):
    if ord(ch) > 126 or (ord(ch) < 32 and ch not in '\n\t'):
        err('C7', 'non-ASCII character at %d' % i)
        break
for k, v in TEXT.items():
    if '%' in v or '--' in v or '<' in v or '>' in v:
        err('C7', '%s: forbidden character (percent, double dash or markup)' % k)
    if k.endswith('_STRATEGY') and re.search(r'\d', re.sub(r'&#\d+;', '', v)):
        err('C7', '%s: a digit in a Strategy text' % k)

# ---------------------------------------------------------------- C9 art
art_rows = tsv(os.path.join(JC, 'art_JC.tsv'))
have = set((r['id'], r['kind']) for r in art_rows)
want = []
for c in corps:
    cid = re.search(r'hz_corp_[a-z_]+', t(c, 'Button')).group(0)
    want += [(cid, 'icon'), (cid, 'glyph')]
    g = int(t(c, 'iTGAIndex'))
    row = [r for r in art_rows if r['id'] == cid and r['kind'] == 'glyph']
    if row and ('%d and %d' % (8650 + 2 * g, 8651 + 2 * g)) not in row[0]['subject']:
        err('C9', '%s: glyph row does not name cells %d and %d' % (cid, 8650 + 2 * g, 8651 + 2 * g))
want += [('hz_' + k[len('BUILDING_HZ_'):].lower(), 'icon') for k in blds]
want += [('hz_' + k[len('UNIT_HZ_'):].lower(), 'icon') for k in units]
for w in want:
    if w not in have:
        err('C9', 'art_JC.tsv lacks %s %s' % w)
for r in art_rows:
    if len(r.get('brief', '')) < 60:
        err('C9', 'art brief too short for %s' % r['id'])
for k, u in units.items():
    for tag in ('UnitMeshGroups/UnitMeshGroup/EarlyArtDefineTag', 'UnitMeshGroups/UnitMeshGroup/LateArtDefineTag'):
        a = t(u, tag)
        if a not in arts:
            err('C9', '%s: art define %s not in the JC art file' % (k, a))
live_art = set()
for f in glob.glob(os.path.join(ASSETS, 'XML', 'Art', '*ArtDefines_Unit*.xml')) + \
        glob.glob(os.path.join(ASSETS, 'Modules', '**', '*ArtDefines_Unit*.xml'), recursive=True):
    s = blank_comments(io.open(f, encoding='utf-8', errors='replace').read())
    live_art.update(m.lower() for m in re.findall(r'<(?:NIF|KFM|SHADERNIF|ShadowNIF)>([^<]+)<', s))
for a, el in arts.items():
    for tag in ('NIF', 'KFM', 'SHADERNIF', 'ShadowDef/ShadowNIF'):
        p = t(el, tag)
        if p and p.lower() not in live_art and not os.path.exists(os.path.join(ASSETS, p.replace('/', os.sep))):
            err('C9', '%s: %s %s is used by no live art define and not found loose' % (a, tag, p))

for n in notes:
    print(n)
print()
for e in errors:
    print('FAIL', e)
print('verify_jc: %d corporations, %d buildings, %d units, %d merge entries, %d texts - %d errors'
      % (len(corps), len(blds), len(units), len(merges), len(TEXT), len(errors)))
sys.exit(1 if errors else 0)
