# -*- coding: utf-8 -*-
"""Checker for batch MU (culture units for the pack's civilizations).  python verify_mu.py
Reads the generated files (not the generator's memory) plus the live game XML, read-only."""
import json, os, re, sys, csv, glob
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
MU = os.path.abspath(os.path.join(HERE, '..'))
HZ = os.path.abspath(os.path.join(MU, '..', '..'))
MOD = os.path.abspath(os.path.join(HZ, '..'))
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
TYPES = set(R['types'])
ERR, NOTE = [], []


def ln(e):
    return e.tag.rsplit('}', 1)[-1] if isinstance(e.tag, str) else None


def kid(e, t):
    for c in e:
        if ln(c) == t:
            return c
    return None


def txt(e, t):
    c = kid(e, t)
    return (c.text or '').strip() if c is not None else None


def parse(p):
    return etree.parse(p, etree.XMLParser(remove_comments=True, huge_tree=True)).getroot()


def all_of(root, tag):
    return [e for e in root.iter() if ln(e) == tag]


def err(m):
    ERR.append(m)


# expected roster: civ -> culture bonus (ENGINE_FACTS_R8_UNITS 7.2; Majapahit and Shawnee belong to batch WC)
ROSTER = {'Vietnam': 'BONUS_VIETNAMESE', 'Chola': 'BONUS_CHOLA', 'Nubia': 'BONUS_NUBIAN', 'Swahili': 'BONUS_SWAHILI',
          'Kongo': 'BONUS_KONGOLESE', 'Phoenicia': 'BONUS_PHOENICIAN', 'Armenia': 'BONUS_ARMENIAN',
          'Georgia': 'BONUS_GEORGIAN', 'Hungary': 'BONUS_HUNGARIAN', 'Venice': 'BONUS_VENETIAN', 'Huns': 'BONUS_HUN',
          'Mapuche': 'BONUS_MAPUCHE', 'Haiti': 'BONUS_HAITIAN', 'Gran Colombia': 'BONUS_COLOMBIAN',
          'Scythia': 'BONUS_SCYTHIAN', 'Tibet': 'BONUS_TIBETAN', 'Poland': 'BONUS_POLISH', 'Benin': 'BONUS_BENINESE'}
EXCLUDED = ('BONUS_JAVANESE', 'BONUS_INDONESIAN')
HUMAN_ONLY_AI = {'UNITAI_MERCHANT', 'UNITAI_ENGINEER', 'UNITAI_GENERAL', 'UNITAI_PROPHET', 'UNITAI_ARTIST',
                 'UNITAI_SCIENTIST', 'UNITAI_SPY', 'UNITAI_GREAT_HUNTER', 'UNITAI_GREAT_ADMIRAL'}

# ---------------------------------------------------------------- live data
cult_units = {}      # culture bonus -> live culture unit Types gated on it
for p in [os.path.join(MOD, 'Assets', 'Modules', 'Cultures', 'Cultures_Cultural_CIV4UnitInfos.xml')]:
    for u in all_of(parse(p), 'UnitInfo'):
        b = txt(u, 'BonusType')
        if b:
            cult_units.setdefault(b, []).append(txt(u, 'Type'))
cult_bldg = {}       # culture bonus -> (building, tech)
for p in glob.glob(os.path.join(MOD, 'Assets', 'Modules', 'Cultures', '*BuildingInfos.xml')):
    for b in all_of(parse(p), 'BuildingInfo'):
        efb = kid(b, 'ExtraFreeBonuses')
        if efb is None:
            continue
        for bt in all_of(efb, 'FreeBonus'):
            cult_bldg.setdefault((bt.text or '').strip(), (txt(b, 'Type'), txt(b, 'PrereqTech')))
promos = set()
for rel in R['kinds']['PromotionInfo']['files']:
    for e in all_of(parse(os.path.join(MOD, rel)), 'PromotionInfo'):
        promos.add(txt(e, 'Type'))
live_units = set()
live_tech = {}       # live unit -> PrereqTech (first full definition)
for rel in R['kinds']['UnitInfo']['files']:
    for e in all_of(parse(os.path.join(MOD, rel)), 'UnitInfo'):
        live_units.add(txt(e, 'Type'))
        if txt(e, 'PrereqTech'):
            live_tech.setdefault(txt(e, 'Type'), txt(e, 'PrereqTech'))
names_existing = {}
with open(os.path.join(HZ, 'content', 'r8', 'names_existing_r8.tsv'), encoding='utf-8') as f:
    for row in csv.reader(f, delimiter='\t'):
        if len(row) > 2:
            names_existing.setdefault(row[2].strip().lower(), row[1])
techs = R['techs']

# ---------------------------------------------------------------- staged files
up = os.path.join(MU, 'Modules', 'Horizons', 'Horizons_MU_CIV4UnitInfos.xml')
ap = os.path.join(MU, 'Modules', 'Horizons', 'Horizons_MU_CIV4ArtDefines_Unit.xml')
tp = os.path.join(MU, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_MU_CIV4GameText.xml')
units = all_of(parse(up), 'UnitInfo')
arts = {txt(a, 'Type'): a for a in all_of(parse(ap), 'UnitArtInfo')}
texts = {txt(t, 'Tag'): txt(t, 'English') for t in all_of(parse(tp), 'TEXT')}
for f in glob.glob(os.path.join(MU, 'Modules', 'Horizons', '*')):
    if os.path.basename(f).lower().startswith('zdepend'):
        err('a merge file exists (%s): MU must not edit live units' % os.path.basename(f))
for f in (up, ap, tp):
    raw = open(f, 'rb').read()
    try:
        raw.decode('ascii')
    except UnicodeDecodeError:
        err('%s is not pure ASCII' % os.path.basename(f))

# other staged batches' display names (round 8 batches writing at the same time)
other_names = {}
for f in glob.glob(os.path.join(HZ, 'staging', '*', 'XML', 'GameText', 'Modules', 'Horizons', '*.xml')):
    if os.sep + 'MU' + os.sep in f:
        continue
    try:
        for t in all_of(parse(f), 'TEXT'):
            k = txt(t, 'Tag') or ''
            if re.match(r'TXT_KEY_[A-Z0-9_]+$', k) and not re.search(r'_(PEDIA|HELP|STRATEGY|QUOTE)$', k):
                other_names.setdefault((txt(t, 'English') or '').strip().lower(), k)
    except Exception:
        pass

seen_bonus = {}
art_rows = list(csv.reader(open(os.path.join(MU, 'art_MU.tsv'), encoding='ascii'), delimiter='\t'))
if art_rows[0] != ['id', 'kind', 'subject', 'brief']:
    err('art_MU.tsv header is %s' % art_rows[0])
art_ids = {r[0]: r for r in art_rows[1:]}

for u in units:
    t = txt(u, 'Type')
    if not t.startswith('UNIT_HZ_'):
        err('%s: Type prefix' % t)
    if t in live_units:
        err('%s: Type already exists live' % t)
    b = txt(u, 'BonusType')
    if b not in ROSTER.values():
        err('%s: BonusType %s is not a roster culture bonus' % (t, b))
    if b in EXCLUDED:
        err('%s: Majapahit belongs to batch WC' % t)
    if b in seen_bonus:
        err('%s: second unit for %s (first %s)' % (t, b, seen_bonus[b]))
    seen_bonus[b] = t
    if not cult_units.get(b):
        err('%s: no live culture unit is gated on %s' % (t, b))
    if b not in cult_bldg:
        err('%s: no culture wonder grants %s' % (t, b))
    # child order: the culture convention puts iInstanceCostModifier right after Type
    if txt(u, 'iInstanceCostModifier') != '15':
        err('%s: iInstanceCostModifier must be 15' % t)
    for bad in ('ObsoleteTech', 'SupersedingUnits', 'bForceUpgrade'):
        if kid(u, bad) is not None and txt(u, bad) not in ('0', ''):
            err('%s: carries %s' % (t, bad))
    mc = [m.text for m in all_of(u, 'MapCategoryType')]
    if 'MAPCATEGORY_EARTH' not in mc:
        err('%s: MapCategoryTypes lacks EARTH (%s)' % (t, mc))
    tech = txt(u, 'PrereqTech')
    ti = techs.get(tech)
    if not ti or not ti.get('enabled'):
        err('%s: PrereqTech %s not live / enabled' % (t, tech))
    else:
        cb = cult_bldg.get(b)
        ct = techs.get(cb[1]) if cb else None
        if ct and ct['x'] > ti['x']:
            NOTE.append('%s: PrereqTech %s (x%d) is before the culture wonder tech %s (x%d) - the unit appears with the wonder' % (t, tech, ti['x'], cb[1], ct['x']))
    for ut in all_of(kid(u, 'UnitUpgrades'), 'UnitType') if kid(u, 'UnitUpgrades') is not None else []:
        if ut.text not in live_units:
            err('%s: upgrade target %s not live' % (t, ut.text))
        # CvCity::canTrain (CvCity.cpp 2301, allUpgradesAvailable 2026-2130): a unit is hidden from the build list
        # when all its upgrade targets are trainable there - every target must come at a LATER column
        tt = techs.get(live_tech.get(ut.text))
        if ti and (tt is None or tt['x'] <= ti['x']):
            err('%s: upgrade target %s (%s, x%s) is not later than the unit (x%d)' % (t, ut.text, live_tech.get(ut.text), tt and tt['x'], ti['x']))
    if kid(u, 'UnitUpgrades') is None:
        err('%s: no upgrade target' % t)
    for p in all_of(u, 'PromotionType'):
        if p.text not in promos:
            err('%s: promotion %s unknown' % (t, p.text))
    ais = [a.text for a in all_of(kid(u, 'UnitAIs'), 'UnitAIType')]
    if not ais or set(ais) <= HUMAN_ONLY_AI:
        err('%s: no AI-trainable UnitAI (%s)' % (t, ais))
    if txt(u, 'DefaultUnitAI') not in ais and txt(u, 'DefaultUnitAI') not in ('UNITAI_EXPLORE', 'UNITAI_HUNTER'):
        NOTE.append('%s: DefaultUnitAI %s not in UnitAIs (clone convention)' % (t, txt(u, 'DefaultUnitAI')))
    for bt in all_of(u, 'BuildingType'):
        if bt.text not in TYPES:
            err('%s: building gate %s unknown' % (t, bt.text))
    for ident in all_of(u, 'ID'):
        if ident.text not in TYPES:
            err('%s: TrainCondition id %s unknown' % (t, ident.text))
    tc = kid(u, 'TrainCondition')
    if tc is not None and ln([c for c in tc if ln(c)][0]) != 'And':
        err('%s: TrainCondition root must be <And> (live form)' % t)
    if int(txt(u, 'iCombat')) <= 0 or int(txt(u, 'iCost')) <= 0:
        err('%s: combat / cost' % t)
    # art
    art_t = 'ART_DEF_UNIT_HZ_' + t[len('UNIT_HZ_'):]
    for g in all_of(u, 'UnitMeshGroup'):
        if txt(g, 'EarlyArtDefineTag') != art_t:
            err('%s: mesh group art %s' % (t, txt(g, 'EarlyArtDefineTag')))
        if kid(g, 'MiddleArtDefineTag') is not None or kid(g, 'LateArtDefineTag') is not None:
            err('%s: middle / late art define left in a mesh group' % t)
    a = arts.get(art_t)
    if a is None:
        err('%s: art define %s missing' % (t, art_t))
    else:
        want = 'Art/Interface/Buttons/Horizons/hz_%s.dds' % t[len('UNIT_HZ_'):].lower()
        if txt(a, 'Button') != want:
            err('%s: button %s' % (t, txt(a, 'Button')))
    if 'hz_' + t[len('UNIT_HZ_'):].lower() not in art_ids:
        err('%s: no art_MU.tsv row' % t)
    # texts
    name = texts.get('TXT_KEY_' + t)
    pedia = texts.get('TXT_KEY_%s_PEDIA' % t)
    helpt = texts.get('TXT_KEY_%s_HELP' % t)
    for k, v in (('name', name), ('pedia', pedia), ('help', helpt)):
        if not v:
            err('%s: %s text missing' % (t, k))
        elif re.search(r'[<>&%]', v) or '--' in v:
            err('%s: %s text has a forbidden character' % (t, k))
    if pedia and not 90 <= len(pedia.split()) <= 170:
        err('%s: pedia %d words' % (t, len(pedia.split())))
    if helpt and 'culture resource' not in helpt:
        err('%s: help does not name the culture gate' % t)
    if name and name.lower() in names_existing:
        err('%s: display name %r exists (%s)' % (t, name, names_existing[name.lower()]))
    if name and name.lower() in other_names:
        err('%s: display name %r used by staged %s' % (t, name, other_names[name.lower()]))
    for k in ('Description', 'Civilopedia', 'Help'):
        if txt(u, k) not in texts:
            err('%s: %s key %s has no text' % (t, k, txt(u, k)))

missing = set(ROSTER.values()) - set(seen_bonus)
if missing:
    err('civilizations without a unit: %s' % sorted(missing))
if len(units) != 18:
    err('expected 18 units, found %d' % len(units))
if len(art_rows) - 1 != len(units):
    err('art_MU.tsv has %d rows for %d units' % (len(art_rows) - 1, len(units)))

for n in NOTE:
    print('NOTE  ', n)
for e in ERR:
    print('ERROR ', e)
print('verify_mu: %d units, %d art defines, %d text keys; ERRORS: %d  NOTES: %d' % (len(units), len(arts), len(texts), len(ERR), len(NOTE)))
sys.exit(1 if ERR else 0)
