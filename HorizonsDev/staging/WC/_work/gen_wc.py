# -*- coding: utf-8 -*-
"""Generator for batch WC (round 8 "Crescendo"): twenty-four native cultures.

All names, numbers and texts live in wc_table.py (THE table). This script writes from it:
  Modules\\Horizons\\Horizons_WC_CIV4BuildingInfos.xml      24 culture wonders (template BUILDING_CULTURE_MAORI)
  Modules\\Horizons\\Horizons_WC_CIV4BonusInfos.xml         24 culture resources (template BONUS_MAORI)
  Modules\\Horizons\\Horizons_WC_CIV4ArtDefines_Bonus.xml   their art defines (template ART_DEF_BONUS_MAORI: Art/Empty.nif,
                                                            the shared culture glyph FontButtonIndex 145)
  Modules\\Horizons\\Horizons_WC_CIV4UnitCombatInfos.xml    24 culture unit combats (template UNITCOMBAT_CULTURE_MAORI)
  Modules\\Horizons\\Horizons_WC_CIV4UnitInfos.xml          24 culture units (deep copies of live culture units)
  Modules\\Horizons\\Horizons_WC_CIV4ArtDefines_Unit.xml    24 unit art defines (copies of live defines, new Type + Button)
  XML\\GameText\\Modules\\Horizons\\Horizons_WC_CIV4GameText.xml
  art_WC.tsv, _work\\diff_wc.txt (every tag in which a unit differs from its clone)
Re-run after any edit:  python gen_wc.py
"""
import copy, csv, json, os, re, sys
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
WC = os.path.abspath(os.path.join(HERE, '..'))
HZ = os.path.abspath(os.path.join(WC, '..', '..'))
MOD = os.path.dirname(HZ)
sys.path.insert(0, HERE)
from wc_table import CULTURES, FEATS  # noqa: E402

R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
WW_FACTOR = 6                       # house cost rule: World Wonder x6 (culture wonders are world-unique, live = x6)
GLYPH = 145                         # the one glyph cell all 400 live culture resources share


def ln(el):
    t = el.tag
    return t.rsplit('}', 1)[-1] if isinstance(t, str) else None


def child(el, tag):
    for c in el:
        if ln(c) == tag:
            return c
    return None


def strip_ns(el):
    for e in el.iter():
        if isinstance(e.tag, str) and '}' in e.tag:
            e.tag = e.tag.split('}', 1)[1]
    return el


def load_live(kind, files=None):
    out = {}
    for rel in files or R['kinds'][kind]['files']:
        if os.path.basename(rel).lower().startswith('zdepend'):
            continue
        root = etree.parse(os.path.join(MOD, rel), etree.XMLParser(remove_comments=True, huge_tree=True)).getroot()
        for e in root.iter():
            if ln(e) == kind:
                t = child(e, 'Type')
                if t is not None and t.text and t.text.strip() not in out:
                    out[t.text.strip()] = e
    return out


# ------------------------------------------------------------------------------------------------ cost tables
def cost_cols():
    d = {}
    for r in csv.DictReader(open(os.path.join(HZ, 'content', 'r7', 'cost_columns.tsv'), encoding='utf-8'), delimiter='\t'):
        d[r['type']] = int(r['cost_col'])
    return d


def unit_medians():
    d = {}
    for r in csv.DictReader(open(os.path.join(HZ, 'content', 'r8', 'cost_levels_r8.tsv'), encoding='utf-8'), delimiter='\t'):
        if r['median_unit']:
            d[int(r['cost_col'])] = float(r['median_unit'])
    return d


COLS = cost_cols()
UMED = unit_medians()


def median_unit(col):
    """median unit cost of the nearest column that has units"""
    for k in range(0, 20):
        for c in (col - k, col + k):
            if c in UMED:
                return UMED[c]
    raise KeyError(col)


def ww_cost(tech):
    return WW_FACTOR * int(R['cost_base'][str(COLS[tech])])


def unit_cost(clone_cost, clone_tech, tech):
    if tech == clone_tech:
        return clone_cost
    v = clone_cost * median_unit(COLS[tech]) / median_unit(COLS[clone_tech])
    return int(round(v / 5.0)) * 5 if v > 60 else int(round(v))


# ------------------------------------------------------------------------------------------------ XML helpers
def ser(el, depth, out):
    ind = '\t' * depth
    kids_ = [c for c in el if ln(c)]
    if not kids_:
        txt = (el.text or '').strip()
        out.append('%s<%s>%s</%s>' % (ind, ln(el), txt, ln(el)) if txt else '%s<%s/>' % (ind, ln(el)))
        return
    out.append('%s<%s>' % (ind, ln(el)))
    for c in kids_:
        ser(c, depth + 1, out)
    out.append('%s</%s>' % (ind, ln(el)))


def write(path, lines):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    data = '\n'.join(lines) + '\n'
    data.encode('ascii')
    open(path, 'w', encoding='ascii', newline='\n').write(data)


def esc(s):
    if re.search(r'[<>%]', s) or re.search(r'&(?!#\d+;)', s):
        raise ValueError('forbidden character in text: %r' % s[:80])
    s.encode('ascii')
    for bad in ('--', '—', '–'):
        if bad in s:
            raise ValueError('long dash in text: %r' % s[:80])
    return s


def lower(k):
    return k.lower()


# ------------------------------------------------------------------------------------------------ the entries
def building_xml(c):
    k = c['key']
    feats = FEATS[c['feat']]
    L = ['\t\t<BuildingInfo>',
         '\t\t\t<Type>BUILDING_HZ_CULTURE_%s</Type>' % k,
         '\t\t\t<bNoLimit>1</bNoLimit>',
         '\t\t\t<SpecialBuildingType>SPECIALBUILDING_C2C_CULTURE</SpecialBuildingType>',
         '\t\t\t<Description>TXT_KEY_BUILDING_HZ_CULTURE_%s</Description>' % k,
         '\t\t\t<Civilopedia>TXT_KEY_BUILDING_HZ_CULTURE_%s_PEDIA</Civilopedia>' % k,
         '\t\t\t<Strategy>TXT_KEY_BUILDING_HZ_CULTURE_%s_STRATEGY</Strategy>' % k,
         '\t\t\t<Advisor>ADVISOR_CULTURE</Advisor>',
         '\t\t\t<ArtDefineTag>ART_DEF_BUILDING_HZ_CULTURE_%s</ArtDefineTag>' % k,
         '\t\t\t<MapCategoryTypes>',
         '\t\t\t\t<MapCategoryType>MAPCATEGORY_EARTH</MapCategoryType>',
         '\t\t\t</MapCategoryTypes>',
         '\t\t\t<PrereqTech>%s</PrereqTech>' % c['tech']]
    if c['water']:
        L.append('\t\t\t<bWater>1</bWater>')
    L.append('\t\t\t<RawVicinityBonus>%s</RawVicinityBonus>' % c['vicinity'])
    fs = [f for kind, f in feats if kind == 'F']
    ts = [f for kind, f in feats if kind == 'T']
    if fs:
        L.append('\t\t\t<PrereqOrFeature>')
        for f in fs:
            L += ['\t\t\t\t<PrereqFeature>', '\t\t\t\t\t<FeatureType>%s</FeatureType>' % f,
                  '\t\t\t\t\t<bPrereqFeature>1</bPrereqFeature>', '\t\t\t\t</PrereqFeature>']
        L.append('\t\t\t</PrereqOrFeature>')
    if ts:
        L.append('\t\t\t<PrereqOrTerrain>')
        for f in ts:
            L += ['\t\t\t\t<PrereqTerrain>', '\t\t\t\t\t<TerrainType>%s</TerrainType>' % f,
                  '\t\t\t\t\t<bPrereqTerrain>1</bPrereqTerrain>', '\t\t\t\t</PrereqTerrain>']
        L.append('\t\t\t</PrereqOrTerrain>')
    L += ['\t\t\t<PrereqInCityBuildings>',
          '\t\t\t\t<BuildingType>BUILDING_C_AC_%s</BuildingType>' % c['region'],
          '\t\t\t\t<BuildingType>BUILDING_C_L_%s</BuildingType>' % c['region'],
          '\t\t\t</PrereqInCityBuildings>',
          '\t\t\t<iCost>%d</iCost>' % ww_cost(c['tech']),
          '\t\t\t<CommerceChanges>', '\t\t\t\t<iCommerce>0</iCommerce>', '\t\t\t\t<iCommerce>0</iCommerce>',
          '\t\t\t\t<iCommerce>1</iCommerce>', '\t\t\t</CommerceChanges>',
          '\t\t\t<ExtraFreeBonuses>', '\t\t\t\t<ExtraFreeBonus>', '\t\t\t\t\t<FreeBonus>BONUS_HZ_%s</FreeBonus>' % k,
          '\t\t\t\t\t<iNumFreeBonuses>1</iNumFreeBonuses>', '\t\t\t\t</ExtraFreeBonus>', '\t\t\t</ExtraFreeBonuses>',
          '\t\t\t<iConquestProb>100</iConquestProb>',
          '\t\t\t<iHurryCostModifier>200</iHurryCostModifier>',
          '\t\t\t<bNukeImmune>1</bNukeImmune>',
          '\t\t\t<iMaxGlobalInstances>1</iMaxGlobalInstances>',
          '\t\t</BuildingInfo>']
    return L


def bonus_xml(c):
    k = c['key']
    return ['\t\t<BonusInfo>',
            '\t\t\t<Type>BONUS_HZ_%s</Type>' % k,
            '\t\t\t<Description>TXT_KEY_BONUS_HZ_%s</Description>' % k,
            '\t\t\t<Civilopedia>TXT_KEY_BONUS_CULTURE_PEDIA</Civilopedia>',
            '\t\t\t<BonusClassType>BONUSCLASS_CULTURE</BonusClassType>',
            '\t\t\t<ArtDefineTag>ART_DEF_BONUS_HZ_%s</ArtDefineTag>' % k,
            '\t\t\t<TechReveal>NONE</TechReveal>',       # as 191 live culture bonuses (e.g. BONUS_BATEK); engine: NONE = no tech
            '\t\t\t<TechCityTrade>NONE</TechCityTrade>',
            '\t\t</BonusInfo>']


def bonus_art_xml(c):
    k = c['key']
    return ['\t\t<BonusArtInfo>',
            '\t\t\t<Type>ART_DEF_BONUS_HZ_%s</Type>' % k,
            '\t\t\t<fScale>1.0</fScale>',
            '\t\t\t<fInterfaceScale>1.0</fInterfaceScale>',
            '\t\t\t<NIF>Art/Empty.nif</NIF>',
            '\t\t\t<KFM/>',
            '\t\t\t<Button>Art/Interface/Buttons/Horizons/hz_culture_%s.dds</Button>' % lower(k),
            '\t\t\t<FontButtonIndex>%d</FontButtonIndex>' % GLYPH,
            '\t\t</BonusArtInfo>']


def ucombat_xml(c):
    k = c['key']
    return ['\t\t<UnitCombatInfo>',
            '\t\t\t<Type>UNITCOMBAT_HZ_CULTURE_%s</Type>' % k,
            '\t\t\t<Description>TXT_KEY_UNITCOMBAT_HZ_CULTURE_%s</Description>' % k,
            '\t\t\t<CultureType>BONUS_HZ_%s</CultureType>' % k,
            '\t\t\t<Button>Art/Interface/Buttons/Horizons/hz_culture_%s.dds</Button>' % lower(k),
            '\t\t</UnitCombatInfo>']


UNITS = None
ARTS = None


def unit_entry(c):
    """deep copy of the clone + the edits; returns (element, [diff lines])"""
    u = c['unit']
    src = UNITS[u['clone']]
    e = strip_ns(copy.deepcopy(src))
    diffs = []

    def put(tag, value):
        el = child(e, tag)
        old = (el.text or '').strip() if el is not None else None
        if el is None:
            raise KeyError('%s has no <%s>' % (u['clone'], tag))
        el.text = str(value)
        diffs.append('%s: %s -> %s' % (tag, old, value))

    name = u['type']
    put('Type', name)
    put('Description', 'TXT_KEY_%s' % name)
    put('Civilopedia', 'TXT_KEY_%s_PEDIA' % name)
    h = child(e, 'Help')
    if h is None:
        h = etree.Element('Help')
        child(e, 'Civilopedia').addnext(h)
        diffs.append('Help: (none) -> TXT_KEY_%s_HELP' % name)
    else:
        diffs.append('Help: %s -> TXT_KEY_%s_HELP' % ((h.text or '').strip(), name))
    h.text = 'TXT_KEY_%s_HELP' % name
    put('BonusType', 'BONUS_HZ_%s' % c['key'])
    ctech = child(e, 'PrereqTech').text.strip()
    tech = u['tech'] or ctech
    if tech != ctech:
        put('PrereqTech', tech)
        ccost = int(child(e, 'iCost').text)
        ncost = unit_cost(ccost, ctech, tech)
        put('iCost', ncost)
        # what the unit gives back must scale with what it costs (review WC finding 3): the hurry-production action's
        # ADAPT_BUILDING_AND_UNIT_COSTS constant and the trade-mission base
        for ad in e.iter():
            if ln(ad) == 'Adapt' and (child(ad, 'ID').text or '').strip() == 'ADAPT_BUILDING_AND_UNIT_COSTS':
                cst = child(ad, 'Constant')
                old = int(cst.text)
                cst.text = str(int(round(old * ncost / float(ccost))))
                diffs.append('Action hurry Constant: %d -> %s' % (old, cst.text))
        bt = child(e, 'iBaseTrade')
        if bt is not None and int(bt.text):
            put('iBaseTrade', int(round(int(bt.text) * ncost / float(ccost))))
    # never carry a culture sub-combat of the clone's people (the engine adds ours from the BonusType)
    sct = child(e, 'SubCombatTypes')
    if sct is not None:
        for s in list(sct):
            if ln(s) and (s.text or '').strip().startswith('UNITCOMBAT_CULTURE_'):
                sct.remove(s)
                diffs.append('SubCombatTypes: dropped %s' % s.text.strip())
    # ... and carry our own culture's sub-combat explicitly (game test 2026-11-15: none of the 24 culture combats was
    # on any unit type). The engine's own culture pass (CvUnitInfo::doPostLoadCaching) skips a unit that already lists
    # a culture combat, so this never doubles it.
    if sct is None:
        sct = etree.Element('SubCombatTypes')
        child(e, 'Combat').addnext(sct)
    own = etree.SubElement(sct, 'SubCombatType')
    own.text = 'UNITCOMBAT_HZ_CULTURE_%s' % c['key']
    diffs.append('SubCombatTypes: added %s' % own.text)
    # mesh group 0 -> our art define (gives the button); other groups keep the clone's figures
    tags = [x for x in e.iter() if ln(x) == 'EarlyArtDefineTag']
    old = tags[0].text.strip()
    tags[0].text = 'ART_DEF_%s' % name
    diffs.append('UnitMeshGroup[0] EarlyArtDefineTag: %s -> ART_DEF_%s (model of %s)' % (old, name, u['art']))
    for x in tags[1:]:
        if x.text.strip() == old and u['art'] != old:
            x.text = 'ART_DEF_%s' % name
    return e, diffs


def unit_art(c):
    u = c['unit']
    a = strip_ns(copy.deepcopy(ARTS[u['art']]))
    child(a, 'Type').text = 'ART_DEF_%s' % u['type']
    child(a, 'Button').text = 'Art/Interface/Buttons/Horizons/%s.dds' % u['type'][len('UNIT_'):].lower()
    return a


# ------------------------------------------------------------------------------------------------ writers
HEAD_COMMENT = ('<!-- Horizons module, batch WC (round 8 "Crescendo"): twenty-four native cultures the mod lacked, built '
                'exactly as the live cultures of Modules\\Cultures. Written by _work\\gen_wc.py from _work\\wc_table.py. -->')


def main():
    global UNITS, ARTS
    UNITS = load_live('UnitInfo')
    ARTS = load_live('UnitArtInfo')
    mh = os.path.join(WC, 'Modules', 'Horizons')

    out = ["<?xml version='1.0' encoding='UTF-8'?>", HEAD_COMMENT,
           '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">', '\t<BuildingInfos>']
    for c in CULTURES:
        out.append('\t\t<!-- Culture (%s): %s region, %s, %s in radius; model %s -->' % (
            c['people'], c['region'], c['tech'], c['vicinity'], c['model']))
        out += building_xml(c)
    out += ['\t</BuildingInfos>', '</Civ4BuildingInfos>']
    write(os.path.join(mh, 'Horizons_WC_CIV4BuildingInfos.xml'), out)

    out = ["<?xml version='1.0' encoding='UTF-8'?>", HEAD_COMMENT,
           '<Civ4BonusInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4TerrainSchema.xml">', '\t<BonusInfos>']
    for c in CULTURES:
        out += bonus_xml(c)
    out += ['\t</BonusInfos>', '</Civ4BonusInfos>']
    write(os.path.join(mh, 'Horizons_WC_CIV4BonusInfos.xml'), out)

    out = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<!-- Horizons module, batch WC: art defines of the 24 culture resources, as ART_DEF_BONUS_MAORI: no model, the '
           'shared culture glyph 145 (no font cell is free; a culture resource never shows on the map). Written by '
           '_work\\gen_wc.py. -->',
           '<Civ4ArtDefines xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:noNamespaceSchemaLocation="..\\..\\Xml\\Schema\\Caveman2Cosmos.xsd">', '\t<BonusArtInfos>']
    for c in CULTURES:
        out += bonus_art_xml(c)
    out += ['\t</BonusArtInfos>', '</Civ4ArtDefines>']
    write(os.path.join(mh, 'Horizons_WC_CIV4ArtDefines_Bonus.xml'), out)

    out = ["<?xml version='1.0' encoding='UTF-8'?>", HEAD_COMMENT,
           '<Civ4UnitCombatInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4UnitSchema.xml">', '\t<UnitCombatInfos>']
    for c in CULTURES:
        out += ucombat_xml(c)
    out += ['\t</UnitCombatInfos>', '</Civ4UnitCombatInfos>']
    write(os.path.join(mh, 'Horizons_WC_CIV4UnitCombatInfos.xml'), out)

    out = ["<?xml version='1.0' encoding='UTF-8'?>", HEAD_COMMENT,
           '<Civ4UnitInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4UnitSchema.xml">', '\t<UnitInfos>']
    arts = ['<?xml version="1.0" encoding="UTF-8"?>',
            '<!-- Horizons module, batch WC: unit art defines; every model and animation is a live one, only Type and Button '
            'are new. Written by _work\\gen_wc.py. -->',
            '<Civ4ArtDefines xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
            'xsi:noNamespaceSchemaLocation="..\\..\\Xml\\Schema\\Caveman2Cosmos.xsd">', '\t<UnitArtInfos>']
    diff = []
    for c in CULTURES:
        e, d = unit_entry(c)
        u = c['unit']
        out.append('\t\t<!-- %s (culture %s): copy of %s -->' % (u['name'], c['people'], u['clone']))
        ser(e, 2, out)
        a = unit_art(c)
        arts.append('\t\t<!-- %s: copy of %s (model %s) -->' % (u['name'], u['art'], (child(a, 'NIF').text or '').strip()))
        ser(a, 2, arts)
        diff.append('%s (%s) <- %s' % (u['type'], u['name'], u['clone']))
        diff += ['    ' + x for x in d]
    out += ['\t</UnitInfos>', '</Civ4UnitInfos>']
    arts += ['\t</UnitArtInfos>', '</Civ4ArtDefines>']
    write(os.path.join(mh, 'Horizons_WC_CIV4UnitInfos.xml'), out)
    write(os.path.join(mh, 'Horizons_WC_CIV4ArtDefines_Unit.xml'), arts)
    write(os.path.join(HERE, 'diff_wc.txt'), diff)

    T = ["<?xml version='1.0' encoding='UTF-8'?>",
         '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
         'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']

    def txt(key, val):
        T.extend(['\t<TEXT>', '\t\t<Tag>%s</Tag>' % key, '\t\t<English>%s</English>' % esc(val), '\t</TEXT>'])

    for c in CULTURES:
        k, p, u = c['key'], c['people'], c['unit']
        txt('TXT_KEY_BUILDING_HZ_CULTURE_%s' % k, 'Culture (%s)' % p)
        txt('TXT_KEY_BUILDING_HZ_CULTURE_%s_PEDIA' % k, c['pedia'])
        txt('TXT_KEY_BUILDING_HZ_CULTURE_%s_STRATEGY' % k,
            'One in the whole world, for a civilization of the %s region: it gives the %s culture resource, which '
            'lets its owner (and anyone it trades the resource to) train %s.' % (
                REGION_NAMES[c['region']], c.get('bonus_name', p), u['name']))
        txt('TXT_KEY_BONUS_HZ_%s' % k, c.get('bonus_name', p))
        txt('TXT_KEY_UNITCOMBAT_HZ_CULTURE_%s' % k, 'Culture Units (%s)' % p)   # live: = building name; ours must differ
        txt('TXT_KEY_%s' % u['type'], u['name'])
        txt('TXT_KEY_%s_PEDIA' % u['type'], u['pedia'])
        txt('TXT_KEY_%s_HELP' % u['type'], help_text(c))
    T.append('</Civ4GameText>')
    write(os.path.join(WC, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_WC_CIV4GameText.xml'), T)

    rows = ['id\tkind\tsubject\tbrief']
    for c in CULTURES:
        rows.append('\t'.join(['hz_culture_%s' % lower(c['key']), 'icon',
                               'Culture (%s) - culture wonder; the same picture is the button of the %s culture resource '
                               'and unit combat' % (c['people'], c['people']), esc(c['icon'])]))
    for c in CULTURES:
        u = c['unit']
        rows.append('\t'.join([u['type'][len('UNIT_'):].lower(), 'icon', '%s (unit of the %s culture)' % (u['name'], c['people']),
                               esc(u['brief'])]))
    write(os.path.join(WC, 'art_WC.tsv'), rows)

    for c in CULTURES:
        u = c['unit']
        print('%-13s %-15s %-28s %5d | %-34s %-26s %s' % (c['key'], c['region'][:15], c['tech'], ww_cost(c['tech']),
                                                         u['type'], u['clone'], u['tech'] or '(clone tech)'))
    print('cultures: %d' % len(CULTURES))


def help_text(c):
    """the unit help; its last sentence names the resource by its in-game name (review WC finding 5)"""
    h = c['unit']['help']
    m = re.search(r' Trainable only with the .+ culture resource\.$', h)
    if not m:
        raise ValueError('help of %s lacks the resource sentence' % c['key'])
    return h[:m.start()] + ' Trainable only with the %s culture resource.' % c.get('bonus_name', c['people'])


REGION_NAMES = {'OCEANIAN': 'Oceanian', 'NORTH_AMERICAN': 'North American', 'SOUTH_AMERICAN': 'South American',
                'AFRICAN': 'African', 'MIDDLE_EASTERN': 'Middle Eastern', 'ASIAN': 'Asian', 'EUROPEAN': 'European'}

if __name__ == '__main__':
    main()
