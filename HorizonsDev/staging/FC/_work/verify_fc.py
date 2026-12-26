# -*- coding: ascii -*-
"""Checker for Horizons batch FC (eight corporations). Read-only.

    python verify_fc.py

Rules (ENGINE_FACTS_R8_FAITH.md 2.1, 4.2, 6.2, 6.3; ROUND8_GUIDE 1.2, 1.3, 8.2):
  C1  iTGAIndex present, unique across core + modules + staging, contiguous 23..30 after the live maximum (22)
  C2  prereq bonuses exist, are not dead, and share NO bonus with any live or staged corporation or with each other
      (sharing = competition, CvGame::isCompetingCorporation) - prints each bonus's TechCityTrade
  C3  per corporation: one HQ (SPECIALBUILDING_CORPORATION_HQ, FoundsCorporation, GlobalCorporationCommerce,
      iMaxGlobalInstances 1, no iCost), listed in a Great Person merge entry; one office (SPECIALBUILDING_CORPORATION,
      PrereqCorporation, iCost); one executive (UNITAI_MISSIONARY, CorporationSpreads, PrereqCorporation,
      PrereqAndBuildings = the HQ, FormationType)
  C4  every PrereqTech is a LIVE enabled technology (tech_tree_r8.tsv)
  C5  merge entries: live Great Person units, only Type / Buildings / FormationType, none of the loss-list tags
  C6  space firms: HQ, office and executive share EARTH + the seven space categories; the executive can cross space
  C7  texts: every referenced key exists, ASCII only, no percent sign, no raw markup, no long dashes
  C8  names: no Type and no display name collides with the live game (names_existing_r8.tsv) or another staged batch
  C9  art: art_FC.tsv has an icon for every corporation, building and unit and a glyph for every corporation; unit art
      defines exist for every executive and point at live model files
"""
import io, os, re, sys, glob
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
FC = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(FC))
MOD = os.path.dirname(HZ)
ASSETS = os.path.join(MOD, 'Assets')
R8 = os.path.join(HZ, 'content', 'r8')
SPACE = {'MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_LUNAR', 'MAPCATEGORY_MARTIAN', 'MAPCATEGORY_VENUSIAN',
         'MAPCATEGORY_JOVIAN', 'MAPCATEGORY_TITANIC', 'MAPCATEGORY_SOLAR_SYSTEM'}
LOSS_TAGS = ['CivilizationNames', 'ExtraHoverText', 'iAttackCombatModifier', 'iDefenseCombatModifier']
GP_UNITS = {'UNIT_MERCHANT', 'UNIT_SCIENTIST', 'UNIT_GREAT_ENGINEER', 'UNIT_GREAT_ADMIRAL', 'UNIT_ARTIST',
            'UNIT_GREAT_GENERAL', 'UNIT_PROPHET'}

errors = []
notes = []


def err(rule, msg):
    errors.append('%s %s' % (rule, msg))


def blank_comments(s):
    return re.sub(r'<!--.*?-->', lambda m: ' ' * len(m.group()), s, flags=re.S)


def strip_ns(root):
    for el in root.iter():
        if '}' in el.tag:
            el.tag = el.tag.split('}', 1)[1]
    return root


def load(path):
    return strip_ns(ET.fromstring(blank_comments(io.open(path, encoding='utf-8').read()).encode('utf-8')))


def t(el, tag, default=None):
    x = el.find(tag)
    return x.text.strip() if x is not None and x.text else default


def lst(el, path):
    return [x.text.strip() for x in el.findall(path) if x.text]


def tsv(path):
    lines = io.open(path, encoding='utf-8').read().splitlines()
    head = lines[0].split('\t')
    return [dict(zip(head, ln.split('\t'))) for ln in lines[1:] if ln.strip()]


MODS = os.path.join(FC, 'Modules', 'Horizons')
corp_root = load(os.path.join(MODS, 'Horizons_FC_CIV4CorporationInfo.xml'))
bld_root = load(os.path.join(MODS, 'Horizons_FC_CIV4BuildingInfos.xml'))
unit_root = load(os.path.join(MODS, 'Horizons_FC_CIV4UnitInfos.xml'))
merge_root = load(os.path.join(MODS, 'zDepend_Horizons_FC_CIV4UnitInfos.xml'))
art_root = load(os.path.join(MODS, 'Horizons_FC_CIV4ArtDefines_Unit.xml'))
text_root = load(os.path.join(FC, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_FC_CIV4GameText.xml'))
TEXT = dict((t(x, 'Tag'), t(x, 'English')) for x in text_root.findall('TEXT'))

corps = corp_root.findall('.//CorporationInfo')
blds = dict((t(b, 'Type'), b) for b in bld_root.findall('.//BuildingInfo'))
units = dict((t(u, 'Type'), u) for u in unit_root.findall('.//UnitInfo'))
merges = merge_root.findall('.//UnitInfo')
arts = dict((t(a, 'Type'), a) for a in art_root.findall('.//UnitArtInfo'))
techs = dict((r['type'], r) for r in tsv(os.path.join(R8, 'tech_tree_r8.tsv')))
names = tsv(os.path.join(R8, 'names_existing_r8.tsv'))

# ---------------------------------------------------------------- live + other corporations
other_corps = {}          # Type -> (tga, [bonuses], source)
files = [os.path.join(ASSETS, 'XML', 'GameInfo', 'CIV4CorporationInfo.xml')]
files += [f for f in glob.glob(os.path.join(ASSETS, 'Modules', '**', '*.xml'), recursive=True)
          if f.lower().endswith('_civ4corporationinfo.xml')]
files += [f for f in glob.glob(os.path.join(HZ, 'staging', '*', 'Modules', '**', '*.xml'), recursive=True)
          if f.lower().endswith('_civ4corporationinfo.xml') and os.sep + 'FC' + os.sep not in f]
for f in files:
    for c in load(f).findall('.//CorporationInfo'):
        other_corps[t(c, 'Type')] = (int(t(c, 'iTGAIndex', '-1')), lst(c, 'PrereqBonuses/BonusType'),
                                     os.path.relpath(f, MOD))
live_max = max(v[0] for v in other_corps.values())
notes.append('other corporations read: %d (%d files), highest iTGAIndex %d' % (len(other_corps), len(files), live_max))

# ---------------------------------------------------------------- C1 TGA
tgas = [int(t(c, 'iTGAIndex', '-1')) for c in corps]
if sorted(tgas) != list(range(live_max + 1, live_max + 1 + len(corps))):
    err('C1', 'TGA indices %s are not contiguous after the live maximum %d' % (sorted(tgas), live_max))
if sorted(tgas) != list(range(23, 31)):
    err('C1', 'TGA indices %s are not 23..30 (guide 8.2)' % sorted(tgas))
for c, g in zip(corps, tgas):
    for o, v in other_corps.items():
        if v[0] == g:
            err('C1', '%s shares iTGAIndex %d with %s' % (t(c, 'Type'), g, o))
    if g > 49:
        err('C1', '%s iTGAIndex %d above 49' % (t(c, 'Type'), g))

# C1b: tag order of each CorporationInfo follows the schema (C2C_CIV4GameInfoSchema.xml, ElementType CorporationInfo)
sch = io.open(os.path.join(ASSETS, 'XML', 'Schema', 'C2C_CIV4GameInfoSchema.xml'), encoding='utf-8').read()
m = re.search(r'<ElementType name="CorporationInfo".*?</ElementType>', sch, re.S)
order = re.findall(r'<element type="([^"]+)"', m.group(0))
for c in corps:
    tags = [ch.tag for ch in c]
    if any(tg not in order for tg in tags) or [order.index(tg) for tg in tags] != sorted(order.index(tg) for tg in tags):
        err('C1', '%s: tags not in schema order: %s' % (t(c, 'Type'), tags))

# ---------------------------------------------------------------- C2 bonuses
bonus_rows = dict((r['type'], r) for r in names if r['kind'] == 'bonus')
trade = {}
for f in glob.glob(os.path.join(ASSETS, 'XML', 'Terrain', '*BonusInfos.xml')) + \
        glob.glob(os.path.join(ASSETS, 'Modules', '**', '*BonusInfos.xml'), recursive=True):
    for b in load(f).findall('.//BonusInfo'):
        if t(b, 'TechCityTrade'):
            trade[t(b, 'Type')] = t(b, 'TechCityTrade')
seen = {}
for c in corps:
    ct = t(c, 'Type')
    bon = lst(c, 'PrereqBonuses/BonusType')
    if not bon:
        err('C2', '%s has no prereq bonus' % ct)
    for b in bon:
        if b not in bonus_rows:
            err('C2', '%s: unknown bonus %s' % (ct, b))
        elif bonus_rows[b]['dead']:
            err('C2', '%s: dead bonus %s' % (ct, b))
        for o, v in other_corps.items():
            if b in v[1]:
                err('C2', '%s competes with %s (shared bonus %s)' % (ct, o, b))
        if b in seen:
            err('C2', '%s competes with %s (shared bonus %s)' % (ct, seen[b], b))
        seen[b] = ct
        tt = trade.get(b)
        if tt is None or tt not in techs or techs[tt]['enabled'] != 'yes':
            err('C2', '%s: bonus %s has no live TechCityTrade (%s)' % (ct, b, tt))
    hq_tech = None
    for bl in blds.values():
        if t(bl, 'FoundsCorporation') == ct:
            hq_tech = t(bl, 'PrereqTech')
    hx = int(techs[hq_tech]['iGridX']) if hq_tech in techs else 0
    notes.append('%-40s TGA %s  HQ %s (col %d)  bonuses: %s' % (
        ct, t(c, 'iTGAIndex'), hq_tech, hx,
        ', '.join('%s [%s col %s%s]' % (b[6:], trade.get(b, '?')[5:], techs.get(trade.get(b), {}).get('iGridX', '?'),
                                         ' LATER' if int(techs.get(trade.get(b), {}).get('iGridX', 0)) > hx else '')
                  for b in bon)))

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
    if hq.find('iCost') is not None:
        err('C3', '%s: an HQ has no iCost (built by a Great Person)' % hqt)
    builders = [g for g, l in gp_lists.items() if hqt in l]
    if not builders:
        err('C3', '%s: no Great Person merge lists it - it could never be built' % hqt)
    if t(hq, 'GreatPeopleUnitType') not in builders:
        err('C3', '%s: GreatPeopleUnitType %s is not one of its builders %s' % (hqt, t(hq, 'GreatPeopleUnitType'), builders))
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
    for el in (hq, off, ex):
        tech = t(el, 'PrereqTech')
        if tech is not None and (tech not in techs or techs[tech]['enabled'] != 'yes'):
            err('C4', '%s: PrereqTech %s is not a live enabled technology' % (t(el, 'Type'), tech))
    if t(hq, 'PrereqTech') not in techs or techs[t(hq, 'PrereqTech')]['enabled'] != 'yes':
        err('C4', '%s: HQ technology missing' % hqt)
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
    # CvCity::calculateCorporationMaintenanceTimes100 (CvCity.cpp 7840-7891, read): every city with the firm pays
    # (100 x sum(HeadquarterCommerces) + iMaintenance x copies of prereq bonuses x world %) x (17 + pop) / 18
    # x handicap % (then civic / team modifiers). Shown: one copy of each bonus, world 100, handicap 100.
    maint = int(t(c, 'iMaintenance'))
    nb = len(lst(c, 'PrereqBonuses/BonusType'))
    hqc = sum(int(x) for x in lst(c, 'HeadquarterCommerces/iHeadquarterCommerce'))
    base = 100 * hqc + maint * nb
    up10, up340 = base * 27 / 18.0 / 100, base * 357 / 18.0 / 100
    notes.append('  %s upkeep per city with all bonuses: size 10 %.1f gold, size 340 %.1f gold '
                 '(HQ term %d + bonus term %d, x (17 + pop) / 18, handicap 100)' % (ct, up10, up340, 100 * hqc, maint * nb))
    if cat[0] & SPACE and up340 > 70:
        err('C6', '%s: upkeep %.0f gold at size 340 is not low (guide 8.2)' % (ct, up340))
    if hqc > 4:
        err('C6', '%s: HeadquarterCommerces sum %d above the live 4 (charged in every city, x (17 + pop) / 18)' % (ct, hqc))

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
            err('C5', 'merge entry %s lists %s, which is not an FC building' % (mt, b))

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
raw = io.open(os.path.join(FC, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_FC_CIV4GameText.xml'),
              encoding='utf-8').read()
for i, ch in enumerate(raw):
    if ord(ch) > 126 or (ord(ch) < 32 and ch not in '\n\t'):
        err('C7', 'non-ASCII character at %d' % i)
        break
for k, v in TEXT.items():
    if '%' in v or '--' in v or '<' in v or '>' in v:
        err('C7', '%s: forbidden character (percent, double dash or markup)' % k)

# ---------------------------------------------------------------- C8 names
live_types = set(r['type'] for r in names)
live_names = {}
for r in names:
    live_names.setdefault(r['name'].strip().lower(), r['type'])
staged_names = {}
for f in glob.glob(os.path.join(HZ, 'staging', '*', 'XML', 'GameText', '**', '*.xml'), recursive=True):
    if os.sep + 'FC' + os.sep in f:
        continue
    try:
        s = io.open(f, encoding='utf-8', errors='replace').read()
    except Exception:
        continue
    for m in re.finditer(r'<Tag>([^<]*)</Tag>\s*<English>([^<]*)</English>', s):
        if not m.group(1).endswith(('_PEDIA', '_STRATEGY', '_HELP', '_QUOTE')):
            staged_names.setdefault(m.group(2).strip().lower(), (m.group(1), os.path.relpath(f, HZ)))
display = [(t(c, 'Type'), TEXT.get(t(c, 'Description'))) for c in corps]
display += [(k, TEXT.get(t(b, 'Description'))) for k, b in blds.items()]
display += [(k, TEXT.get(t(u, 'Description'))) for k, u in units.items()]
for typ, nm in display:
    if typ in live_types:
        err('C8', 'Type %s already exists in the live game' % typ)
    if nm is None:
        continue
    if nm.lower() in live_names:
        err('C8', '%s: display name "%s" collides with live %s' % (typ, nm, live_names[nm.lower()]))
    if nm.lower() in staged_names:
        err('C8', '%s: display name "%s" collides with staged %s' % (typ, nm, staged_names[nm.lower()]))
if len(set(n.lower() for _, n in display)) != len(display):
    err('C8', 'duplicate display names inside FC')

# ---------------------------------------------------------------- C9 art
art_rows = tsv(os.path.join(FC, 'art_FC.tsv'))
have = set((r['id'], r['kind']) for r in art_rows)
want = []
for c in corps:
    cid = re.search(r'hz_corp_[a-z_]+', t(c, 'Button')).group(0)
    want += [(cid, 'icon'), (cid, 'glyph')]
want += [('hz_' + k[len('BUILDING_HZ_'):].lower(), 'icon') for k in blds]
want += [('hz_' + k[len('UNIT_HZ_'):].lower(), 'icon') for k in units]
for w in want:
    if w not in have:
        err('C9', 'art_FC.tsv lacks %s %s' % w)
for r in art_rows:
    if len(r.get('brief', '')) < 60:
        err('C9', 'art brief too short for %s' % r['id'])
for k, u in units.items():
    for tag in ('UnitMeshGroups/UnitMeshGroup/EarlyArtDefineTag', 'UnitMeshGroups/UnitMeshGroup/LateArtDefineTag'):
        a = t(u, tag)
        if a not in arts:
            err('C9', '%s: art define %s not in the FC art file' % (k, a))
fpk = os.path.join(HZ, 'art', 'fpk_catalog.json')
fpk_txt = io.open(fpk, encoding='utf-8').read().lower().replace('\\\\', '/') if os.path.exists(fpk) else ''
live_art = set()          # model paths used by live unit art defines (core + modules): proven to load
for f in glob.glob(os.path.join(ASSETS, 'XML', 'Art', '*ArtDefines_Unit*.xml')) + \
        glob.glob(os.path.join(ASSETS, 'Modules', '**', '*ArtDefines_Unit*.xml'), recursive=True):
    s = blank_comments(io.open(f, encoding='utf-8', errors='replace').read())
    live_art.update(m.lower() for m in re.findall(r'<(?:NIF|KFM|SHADERNIF|ShadowNIF)>([^<]+)<', s))
for a, el in arts.items():
    for tag in ('NIF', 'KFM', 'SHADERNIF', 'ShadowDef/ShadowNIF'):
        p = t(el, tag)
        if not p:
            continue
        loose = os.path.exists(os.path.join(ASSETS, p.replace('/', os.sep)))
        packed = p.lower().replace('\\', '/') in fpk_txt
        used = p.lower() in live_art
        if not loose and not packed and not used:
            err('C9', '%s: %s %s found neither loose, nor in the FPK catalogue, nor in a live art define'
                % (a, tag, p))

for n in notes:
    print(n)
print()
for e in errors:
    print('FAIL', e)
print('verify_fc: %d corporations, %d buildings, %d units, %d merge entries, %d texts - %d errors'
      % (len(corps), len(blds), len(units), len(merges), len(TEXT), len(errors)))
sys.exit(1 if errors else 0)
