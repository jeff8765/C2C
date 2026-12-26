# -*- coding: utf-8 -*-
"""Checker for batch WC (native cultures). Read-only. python verify_wc.py  -> exit 1 on any FAIL.

Rules checked (guide 12 item 2, ENGINE_FACTS_R8_WORLD Q6 + 3.9, ENGINE_FACTS_R8_UNITS 7):
 B1 24 cultures, Majapahit and Shawnee among them, 7 regions used, no region with more than 4
 B2 no culture exists live already (BUILDING_CULTURE_<key> / BONUS_<key>), Types unique and new
 B3 every culture wonder has exactly the tag set of the live template BUILDING_CULTURE_MAORI (plus the optional
    PrereqOrFeature / PrereqOrTerrain / bWater, plus <Strategy>), the region pair C_AC_ + C_L_ of a live region,
    MAPCATEGORY_EARTH, +1 culture, ExtraFreeBonuses = its own bonus x1, iMaxGlobalInstances 1, iConquestProb 100,
    iHurryCostModifier 200, bNukeImmune, SPECIALBUILDING_C2C_CULTURE, bNoLimit
 B4 PrereqTech is a live, enabled, non-religion technology; RawVicinityBonus a live map resource; features / terrains live
 B5 iCost = 6 x base(cost_col of the tech) (house rule, World Wonder)
 B6 bonus = BONUSCLASS_CULTURE, shared culture pedia key, own art define; art define: Art/Empty.nif, FontButtonIndex 145
    (the glyph every live culture resource uses - checked against the live file), button = the wonder's icon
 B7 unit combat CultureType = own bonus
 B8 unit: copy of a live CULTURE unit (clone has a BONUSCLASS_CULTURE BonusType); BonusType = own bonus; MAPCATEGORY_EARTH;
    PrereqTech live + enabled; every upgrade target live, and its tech column >= the unit's; mesh group 0 = own art define;
    no foreign culture sub-combat; art define copies a live define, model file present in the art index, button own
 B9 texts: every referenced key defined, every defined key referenced (or a known shared key), ASCII, no forbidden chars
 B11 the unit's ObsoleteTech column >= the wonder's tech column + 8 (review WC 4)
 B12 a hurry-production action gives back at most 0.90 of the unit's cost (review WC 3)
 B13 the unit help names the resource by its in-game name (review WC 5)
 B10 the regions of the pack civilizations: Majapahit's culture in CIVILIZATION_HZ_MAJAPAHIT's region, Shawnee's likewise
"""
import collections, csv, json, os, re, sys
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
WC = os.path.abspath(os.path.join(HERE, '..'))
HZ = os.path.abspath(os.path.join(WC, '..', '..'))
MOD = os.path.dirname(HZ)
sys.path.insert(0, HERE)
from wc_table import CULTURES  # noqa: E402
import gen_wc as G  # noqa: E402

R = G.R
fails, oks = [], 0


def check(cond, msg):
    global oks
    if cond:
        oks += 1
    else:
        fails.append(msg)


def parse(p):
    return etree.parse(p, etree.XMLParser(remove_comments=True, huge_tree=True)).getroot()


def entries(path, kind):
    out = collections.OrderedDict()
    for e in parse(path).iter():
        if G.ln(e) == kind:
            out[G.child(e, 'Type').text.strip()] = e
    return out


def t(e, tag):
    c = G.child(e, tag)
    return (c.text or '').strip() if c is not None else None


MH = os.path.join(WC, 'Modules', 'Horizons')
BLD = entries(os.path.join(MH, 'Horizons_WC_CIV4BuildingInfos.xml'), 'BuildingInfo')
BON = entries(os.path.join(MH, 'Horizons_WC_CIV4BonusInfos.xml'), 'BonusInfo')
BART = entries(os.path.join(MH, 'Horizons_WC_CIV4ArtDefines_Bonus.xml'), 'BonusArtInfo')
UC = entries(os.path.join(MH, 'Horizons_WC_CIV4UnitCombatInfos.xml'), 'UnitCombatInfo')
UN = entries(os.path.join(MH, 'Horizons_WC_CIV4UnitInfos.xml'), 'UnitInfo')
UART = entries(os.path.join(MH, 'Horizons_WC_CIV4ArtDefines_Unit.xml'), 'UnitArtInfo')
TXT = {}
for e in parse(os.path.join(WC, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_WC_CIV4GameText.xml')).iter():
    if G.ln(e) == 'TEXT':
        TXT[t(e, 'Tag')] = t(e, 'English')

LIVE_TYPES = set(R['types'])
CULT = os.path.join(MOD, 'Assets', 'Modules', 'Cultures')
LIVE_CB = entries(os.path.join(CULT, 'Cultures_CIV4BuildingInfos.xml'), 'BuildingInfo')
LIVE_BON = entries(os.path.join(CULT, 'Cultures_CIV4BonusInfos.xml'), 'BonusInfo')
MAORI = LIVE_CB['BUILDING_CULTURE_MAORI']
TEMPLATE_TAGS = [G.ln(c) for c in MAORI if G.ln(c)]
OPTIONAL = {'PrereqOrFeature', 'PrereqOrTerrain', 'bWater', 'Strategy'}
REGIONS = {'OCEANIAN', 'NORTH_AMERICAN', 'SOUTH_AMERICAN', 'AFRICAN', 'MIDDLE_EASTERN', 'ASIAN', 'EUROPEAN'}

# live map resources (placed on the map) and techs
map_bonus = set()
for rel in R['kinds']['BonusInfo']['files']:
    if 'Terrain' not in rel and 'Horizons' not in rel:
        continue
    for e in parse(os.path.join(MOD, rel)).iter():
        if G.ln(e) == 'BonusInfo':
            po = t(e, 'iPlacementOrder')
            cls = t(e, 'BonusClassType') or ''
            if po not in (None, '-1') and 'CULTURE' not in cls and 'MANUFACTURED' not in cls:
                map_bonus.add(t(e, 'Type'))
TECHS = R['techs']
RELIGION_TECHS = set()
for e in parse(os.path.join(MOD, 'Assets', 'XML', 'GameInfo', 'CIV4ReligionInfo.xml')).iter():
    if G.ln(e) == 'ReligionInfo':
        RELIGION_TECHS.add(t(e, 'TechPrereq'))

# glyph of the live culture resources
live_glyphs = collections.Counter()
for e in parse(os.path.join(MOD, 'Assets', 'XML', 'Art', 'Culture_CIV4ArtDefines_Bonus.xml')).iter():
    if G.ln(e) == 'BonusArtInfo':
        live_glyphs[t(e, 'FontButtonIndex')] += 1
check(list(live_glyphs) == [str(G.GLYPH)], 'B6 live culture glyphs are %s, not only %d' % (dict(live_glyphs), G.GLYPH))

# ---------------------------------------------------------------------------------------------- B1 / B2
keys = [c['key'] for c in CULTURES]
check(len(CULTURES) == 24, 'B1 %d cultures, not 24' % len(CULTURES))
check('MAJAPAHIT' in keys and 'SHAWNEE' in keys, 'B1 Majapahit or Shawnee missing')
reg = collections.Counter(c['region'] for c in CULTURES)
check(set(reg) == REGIONS, 'B1 regions used: %s' % dict(reg))
check(max(reg.values()) <= 4, 'B1 region over 4: %s' % dict(reg))
check(len(set(keys)) == len(keys), 'B2 duplicate keys')
for c in CULTURES:
    k = c['key']
    for live in ('BUILDING_CULTURE_%s' % k, 'BONUS_%s' % k, 'CIVILIZATION_%s' % k):
        check(live not in LIVE_TYPES, 'B2 %s exists live' % live)
mine = list(BLD) + list(BON) + list(BART) + list(UC) + list(UN) + list(UART)
check(len(mine) == len(set(mine)) == 6 * 24, 'B2 %d Types (want 144 unique)' % len(set(mine)))
for ty in mine:
    check(ty not in LIVE_TYPES, 'B2 Type %s exists live' % ty)

# ---------------------------------------------------------------------------------------------- B3 - B7
for c in CULTURES:
    k = c['key']
    b = BLD.get('BUILDING_HZ_CULTURE_%s' % k)
    check(b is not None, 'B3 building of %s missing' % k)
    if b is None:
        continue
    tags = [G.ln(x) for x in b if G.ln(x)]
    check(set(tags) - OPTIONAL == set(TEMPLATE_TAGS) - OPTIONAL, 'B3 %s tag set differs from Maori: +%s -%s' % (
        k, sorted(set(tags) - set(TEMPLATE_TAGS) - OPTIONAL), sorted(set(TEMPLATE_TAGS) - set(tags) - OPTIONAL)))
    check(t(b, 'bNoLimit') == '1' and t(b, 'SpecialBuildingType') == 'SPECIALBUILDING_C2C_CULTURE', 'B3 %s special/nolimit' % k)
    check([x.text for x in G.child(b, 'MapCategoryTypes')] == ['MAPCATEGORY_EARTH'], 'B3 %s map category' % k)
    pib = [x.text for x in G.child(b, 'PrereqInCityBuildings')]
    check(c['region'] in REGIONS and pib == ['BUILDING_C_AC_%s' % c['region'], 'BUILDING_C_L_%s' % c['region']], 'B3 %s region pair %s' % (k, pib))
    for x in pib:
        check(x in LIVE_TYPES, 'B3 %s region building %s not live' % (k, x))
    check([x.text for x in G.child(b, 'CommerceChanges')] == ['0', '0', '1'], 'B3 %s commerce' % k)
    efb = G.child(b, 'ExtraFreeBonuses')
    check(len(efb) == 1 and t(efb[0], 'FreeBonus') == 'BONUS_HZ_%s' % k and t(efb[0], 'iNumFreeBonuses') == '1', 'B3 %s free bonus' % k)
    for tag, want in (('iMaxGlobalInstances', '1'), ('iConquestProb', '100'), ('iHurryCostModifier', '200'), ('bNukeImmune', '1'),
                      ('Advisor', 'ADVISOR_CULTURE'), ('ArtDefineTag', 'ART_DEF_BUILDING_HZ_CULTURE_%s' % k)):
        check(t(b, tag) == want, 'B3 %s %s = %s, want %s' % (k, tag, t(b, tag), want))
    tech = t(b, 'PrereqTech')
    check(tech in TECHS and TECHS[tech]['enabled'], 'B4 %s tech %s not live/enabled' % (k, tech))
    check(tech not in RELIGION_TECHS, 'B4 %s tech %s founds a religion' % (k, tech))
    check(not tech.startswith('TECH_HZ_'), 'B4 %s uses a pack tech' % k)
    check(t(b, 'RawVicinityBonus') in map_bonus, 'B4 %s vicinity %s is not a live map resource' % (k, t(b, 'RawVicinityBonus')))
    for x in b.iter():
        if G.ln(x) in ('FeatureType', 'TerrainType'):
            check(x.text in LIVE_TYPES, 'B4 %s %s not live' % (k, x.text))
    check(int(t(b, 'iCost')) == 6 * int(R['cost_base'][str(G.COLS[tech])]), 'B5 %s cost %s' % (k, t(b, 'iCost')))
    # B6
    bo = BON.get('BONUS_HZ_%s' % k)
    check(bo is not None and t(bo, 'BonusClassType') == 'BONUSCLASS_CULTURE' and t(bo, 'Civilopedia') == 'TXT_KEY_BONUS_CULTURE_PEDIA'
          and t(bo, 'ArtDefineTag') == 'ART_DEF_BONUS_HZ_%s' % k, 'B6 bonus %s' % k)
    check([G.ln(x) for x in bo if G.ln(x)] == [G.ln(x) for x in LIVE_BON['BONUS_BATEK'] if G.ln(x)], 'B6 bonus %s tag set differs from BONUS_BATEK' % k)
    check(t(bo, 'TechReveal') == 'NONE' and t(bo, 'TechCityTrade') == 'NONE', 'B6 bonus %s TechReveal / TechCityTrade not NONE' % k)
    check(t(LIVE_BON['BONUS_BATEK'], 'TechCityTrade') == 'NONE', 'B6 live BONUS_BATEK no longer has TechCityTrade NONE')
    a = BART.get('ART_DEF_BONUS_HZ_%s' % k)
    check(a is not None and t(a, 'NIF') == 'Art/Empty.nif' and t(a, 'FontButtonIndex') == str(G.GLYPH)
          and t(a, 'Button') == 'Art/Interface/Buttons/Horizons/hz_culture_%s.dds' % k.lower(), 'B6 bonus art %s' % k)
    u = UC.get('UNITCOMBAT_HZ_CULTURE_%s' % k)
    check(u is not None and t(u, 'CultureType') == 'BONUS_HZ_%s' % k, 'B7 unit combat %s' % k)

# ---------------------------------------------------------------------------------------------- B8 units
LIVE_U = G.load_live('UnitInfo')
LIVE_A = G.load_live('UnitArtInfo')
LIVE_BCLASS = {}
for rel in R['kinds']['BonusInfo']['files']:
    for e in parse(os.path.join(MOD, rel)).iter():
        if G.ln(e) == 'BonusInfo' and G.child(e, 'Type') is not None:
            LIVE_BCLASS.setdefault(t(e, 'Type'), t(e, 'BonusClassType'))
ART_INDEX = R.get('art')


_RV = []


def art_ok(path):
    """the validator's own art index (loose files + the mod's FPK archives)"""
    import hz_validate
    if not _RV:
        _RV.append(hz_validate.load_refs())
    return hz_validate.art_exists(_RV[0], path)


sys.path.insert(0, os.path.join(HZ, 'tools'))
for c in CULTURES:
    k, ud = c['key'], c['unit']
    u = UN.get(ud['type'])
    check(u is not None, 'B8 unit of %s missing' % k)
    if u is None:
        continue
    clone = LIVE_U[ud['clone']]
    check(LIVE_BCLASS.get(t(clone, 'BonusType')) == 'BONUSCLASS_CULTURE', 'B8 %s clone %s is not a culture unit' % (k, ud['clone']))
    check(t(u, 'BonusType') == 'BONUS_HZ_%s' % k, 'B8 %s BonusType' % k)
    check([x.text for x in G.child(u, 'MapCategoryTypes')] == ['MAPCATEGORY_EARTH'], 'B8 %s map category' % k)
    tech = t(u, 'PrereqTech')
    check(tech in TECHS and TECHS[tech]['enabled'], 'B8 %s unit tech %s' % (k, tech))
    up = G.child(u, 'UnitUpgrades')
    for x in (up if up is not None else []):
        tgt = LIVE_U.get(x.text.strip())
        check(tgt is not None, 'B8 %s upgrade %s not live' % (k, x.text))
        if tgt is not None:
            tt = t(tgt, 'PrereqTech')
            check(G.COLS.get(tt, 0) >= G.COLS[tech], 'B8 %s upgrade %s (%s col %s) earlier than the unit (%s col %s)' % (
                k, x.text, tt, G.COLS.get(tt), tech, G.COLS[tech]))
    ob = t(u, 'ObsoleteTech')
    if ob:
        check(G.COLS.get(ob, 0) > G.COLS[tech], 'B8 %s obsolete at %s, not after its tech %s' % (k, ob, tech))
        # B11 (review WC 4): the resource exists only from the WONDER's tech on - the unit must live clearly after it
        wcol = G.COLS[c['tech']]
        check(G.COLS.get(ob, 0) >= wcol + 8, 'B11 %s obsolete at %s (col %s), too soon after its wonder tech %s (col %s)' % (
            k, ob, G.COLS.get(ob), c['tech'], wcol))
    # B12 (review WC 3): a hurry-production action gives back at most 0.90 of the unit's cost
    for ad in u.iter():
        if G.ln(ad) == 'Adapt' and t(ad, 'ID') == 'ADAPT_BUILDING_AND_UNIT_COSTS':
            check(int(t(ad, 'Constant')) <= 0.90 * int(t(u, 'iCost')), 'B12 %s hurry %s for cost %s' % (k, t(ad, 'Constant'), t(u, 'iCost')))
    # B13 (review WC 5): the help names the resource by its in-game name
    bname = TXT.get('TXT_KEY_BONUS_HZ_%s' % k)
    check(TXT.get('TXT_KEY_%s_HELP' % ud['type'], '').endswith('Trainable only with the %s culture resource.' % bname),
          'B13 %s help does not name the resource %s' % (k, bname))
    tt_ = G.child(u, 'TechTypes')
    for x in (tt_ if tt_ is not None else []):
        check(G.COLS.get(x.text.strip(), 999) <= G.COLS[tech], 'B8 %s extra tech %s later than %s' % (k, x.text, tech))
    tags = [x for x in u.iter() if G.ln(x) == 'EarlyArtDefineTag']
    check(tags[0].text == 'ART_DEF_%s' % ud['type'], 'B8 %s mesh group 0' % k)
    for x in tags:
        check(x.text in LIVE_A or x.text in UART, 'B8 %s art define %s unknown' % (k, x.text))
    for x in u.iter():
        if G.ln(x) == 'SubCombatType':
            check(not x.text.startswith('UNITCOMBAT_CULTURE_'), 'B8 %s foreign culture sub-combat %s' % (k, x.text))
    a = UART.get('ART_DEF_%s' % ud['type'])
    check(a is not None, 'B8 %s art define missing' % k)
    if a is not None:
        src = LIVE_A[ud['art']]
        check(t(a, 'NIF') == t(src, 'NIF') and t(a, 'KFM') == t(src, 'KFM'), 'B8 %s art is not a copy of %s' % (k, ud['art']))
        check(t(a, 'Button') == 'Art/Interface/Buttons/Horizons/%s.dds' % ud['type'][5:].lower(), 'B8 %s button' % k)
        ok = art_ok(t(a, 'NIF'))
        check(ok is not False, 'B8 %s model %s not in the art index' % (k, t(a, 'NIF')))
    # cost: the clone's own cost when the tech is the clone's; else scaled by the median unit cost of the two columns
    ccost, ctech = int(t(clone, 'iCost')), t(clone, 'PrereqTech')
    cost = int(t(u, 'iCost'))
    if tech == ctech:
        check(cost == ccost, 'B8 %s cost %d differs from the clone %d at the same tech' % (k, cost, ccost))
    else:
        want = G.unit_cost(ccost, ctech, tech)
        check(cost == want, 'B8 %s cost %d, want %d (clone %d at %s scaled by the column medians)' % (k, cost, want, ccost, ctech))

# ---------------------------------------------------------------------------------------------- B9 texts
SHARED = {'TXT_KEY_BONUS_CULTURE_PEDIA'}
refs = set()
for d in (BLD, BON, UC, UN):
    for e in d.values():
        for x in e.iter():
            if x.text and x.text.strip().startswith('TXT_KEY_'):
                refs.add(x.text.strip())
for r in sorted(refs):
    check(r in TXT or r in SHARED, 'B9 text %s not defined' % r)
for k_ in TXT:
    check(k_ in refs, 'B9 text %s defined but not used' % k_)
for k_, v in TXT.items():
    check(v and not re.search(r'[<>%]|&(?!#\d+;)|--', v), 'B9 bad character in %s' % k_)
RAW = open(os.path.join(WC, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_WC_CIV4GameText.xml'), 'rb').read()
check(all(b_ < 128 for b_ in RAW), 'B9 the GameText file holds non-ASCII bytes (accents must be numeric entities)')
words = [len(TXT['TXT_KEY_BUILDING_HZ_CULTURE_%s_PEDIA' % c['key']].split()) for c in CULTURES]
check(min(words) >= 70, 'B9 a culture pedia under 70 words: %s' % words)

# ---------------------------------------------------------------------------------------------- B10 pack civs
for civ, key in (('CIVILIZATION_HZ_MAJAPAHIT', 'MAJAPAHIT'), ('CIVILIZATION_HZ_SHAWNEE', 'SHAWNEE')):
    found = None
    for rel in ('Horizons_AP_CIV4CivilizationInfos.xml', 'Horizons_AQ_CIV4CivilizationInfos.xml'):
        p = os.path.join(MOD, 'Assets', 'Modules', 'Horizons', rel)
        if not os.path.isfile(p):
            continue
        for e in parse(p).iter():
            if G.ln(e) == 'CivilizationInfo' and t(e, 'Type') == civ:
                fb = [x.text for x in e.iter() if G.ln(x) == 'BuildingType' and x.text and x.text.startswith('BUILDING_C_AC_')]
                found = [x[len('BUILDING_C_AC_'):] for x in fb]
    reg_ = [c['region'] for c in CULTURES if c['key'] == key][0]
    check(found is not None and reg_ in found, 'B10 %s region %s, culture %s in %s' % (civ, found, key, reg_))

for f in fails:
    print('FAIL', f)
print('verify_wc: %d checks passed, %d failed' % (oks, len(fails)))
sys.exit(1 if fails else 0)
