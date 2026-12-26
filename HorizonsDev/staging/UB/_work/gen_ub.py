# -*- coding: utf-8 -*-
"""Generator for batch UB of round 11 "Grandeur": unit lines, Ancient to Medieval (21 units).

Method of batches UA / MB / MC / UR: every unit is a deep copy of a LIVE UnitInfo (the plan's `clone`, as the game
merges it - livexml_ub.py) with a short list of edits; every art define is a deep copy of the live art define of the
plan's `art_donor` (mesh group 0) with a new Type, Button and fScale (a re-scale; PRIMER 4.4).  Upgrade edges INTO
the new units from live units are sparse merge entries in zDepend_Horizons_UB_CIV4UnitInfos.xml (Type + UnitUpgrades
+ FormationType DEFAULT + any CivilizationNames / ExtraHoverText / iAttackCombatModifier / iDefenseCombatModifier the
live unit has, verbatim - PRIMER 4.0).

ONE table (the unit() blocks below + TEXT + HELP + ART_REQ) holds every name, number and text.  Re-run after any edit:
    python gen_ub.py
Technologies are resolved at RUN time (DECISIONS_R11 7.2): a slot with `prefer` takes that round-11 technology only
if content\\r11\\TECH_PLAN_R11.tsv holds it (round 11) AND its column lies strictly between the columns of the unit's
upgrade neighbours (round-11 grid, cols_ub.py); otherwise the live technology of the plan.  One upgrade target lies in
batch UC (Epibatai -> Sea Soldiers): its technology is read from staging\\UC when staged, else from the UC plan row.

Writes: Modules/Horizons/Horizons_UB_CIV4UnitInfos.xml, Horizons_UB_CIV4ArtDefines_Unit.xml,
zDepend_Horizons_UB_CIV4UnitInfos.xml, XML/GameText/Modules/Horizons/Horizons_UB_CIV4GameText.xml, art_UB.tsv,
_work/units_UB.tsv (summary read by verify_ub.py)."""
import copy, csv, io, os, re, statistics, sys
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
BB = os.path.abspath(os.path.join(HERE, '..'))
HZ = os.path.abspath(os.path.join(BB, '..', '..'))
MOD = os.path.dirname(HZ)
R11 = os.path.join(HZ, 'content', 'r11')
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(R11, 'units', '_work'))
from livexml_ub import load, child, ln, strip_ns  # noqa: E402
import common as PL  # noqa: E402  (planner's live_units.pkl: tech columns, unit columns, generic test)
import cols_ub as C  # noqa: E402  (one grid: round-11 columns)

UNITS, ARTS, ORIGIN = load()
TCOL = dict((t, r['col']) for t, r in PL.T.items() if r['live'])
PLAN11 = C.PLAN11
BATCH, OTHER_B = 'UB', 'UC'   # OTHER_B: the author's other unit batch (cross-batch upgrade edges)

# ------------------------------------------------------------------ schema order (insert new tags at their place)
_raw = open(os.path.join(MOD, 'Assets', 'XML', 'Schema', 'C2C_CIV4UnitSchema.xml'), encoding='utf-8', errors='replace').read()
_m = re.search(r'<ElementType name="UnitInfo"[^>]*>(.*?)</ElementType>', _raw, re.S)
ORDER = re.findall(r'<element type="([^"]+)"', _m.group(1))
POS = dict((t, i) for i, t in enumerate(ORDER))


def X(s):
    return etree.fromstring(s.strip())


def put(el, tag, value):
    """Set leaf <tag>, or replace / insert a block (value = element). A new tag goes after the last child that the
    schema puts before it."""
    old = child(el, tag)
    new = value if isinstance(value, etree._Element) else None
    if new is None:
        new = etree.Element(tag)
        new.text = str(value)
    if old is not None:
        el.replace(old, new)
        return
    p = POS.get(tag, 10 ** 6)
    anchor = None
    for c in el:
        if ln(c) and POS.get(ln(c), -1) < p:
            anchor = c
    if anchor is None:
        el.insert(1, new)
    else:
        anchor.addnext(new)


def drop(el, *tags):
    for tag in tags:
        c = child(el, tag)
        if c is not None:
            el.remove(c)


def leaf(el, tag):
    c = child(el, tag)
    return (c.text or '').strip() if c is not None and not [k for k in c if ln(k)] else ''


def lst(outer, inner, items):
    return X('<%s>%s</%s>' % (outer, ''.join('<%s>%s</%s>' % (inner, i, inner) for i in items), outer))


def unit_ais(*ais):
    return X('<UnitAIs>%s</UnitAIs>' % ''.join('<UnitAI><UnitAIType>%s</UnitAIType><bUnitAI>1</bUnitAI></UnitAI>' % a for a in ais))


def ais_of(el):
    c = child(el, 'UnitAIs')
    return [leaf(x, 'UnitAIType') for x in c if ln(x)] if c is not None else []


def add_ais(el, *ais):
    have = ais_of(el)
    put(el, 'UnitAIs', unit_ais(*(have + [a for a in ais if a not in have])))


def union_ais(el, *units):
    """role-union rule (brief notes 1.2): every UnitAIs entry of every source (live, or staged in the other batch)."""
    for s in units:
        src = UNITS.get(s)
        if src is None:
            src = (OTHER_STAGED or {}).get(s)
        if src is None:
            LOG.append('role union: %s not staged yet - re-run after its batch is' % s)
            continue
        add_ais(el, *ais_of(src))


def heal_block(pairs):
    return X('<HealUnitCombatTypes>%s</HealUnitCombatTypes>' % ''.join(
        '<HealUnitCombatType><UnitCombatType>%s</UnitCombatType><iHeal>%d</iHeal><iAdjacentHeal>%d</iAdjacentHeal></HealUnitCombatType>'
        % p for p in pairs))


def prop_block(prop, city, plot):
    """PropertyManipulators of the live shape (PROPERTYSOURCE_CONSTANT on the city and on the plot)."""
    src = ('<PropertySource><PropertySourceType>PROPERTYSOURCE_CONSTANT</PropertySourceType><PropertyType>%s</PropertyType>'
           '<GameObjectType>%s</GameObjectType><RelationType>RELATION_SAME_PLOT</RelationType><iAmountPerTurn>%d</iAmountPerTurn>'
           '</PropertySource>')
    return X('<PropertyManipulators>%s%s</PropertyManipulators>' % (src % (prop, 'GAMEOBJECT_CITY', city),
                                                                      src % (prop, 'GAMEOBJECT_PLOT', plot)))


def free_promos(*promos):
    return X('<FreePromotions>%s</FreePromotions>' % ''.join(
        '<FreePromotion><PromotionType>%s</PromotionType><bFreePromotion>1</bFreePromotion></FreePromotion>' % p for p in promos))


# ------------------------------------------------------------------ the plan rows (this batch; the other batch's rows for cross-batch edges)
_ROWS = list(csv.DictReader(io.open(os.path.join(R11, 'units', 'UNITS_PLAN_R11.tsv'), encoding='utf-8'), delimiter='\t'))
PLAN = dict((r['type'], r) for r in _ROWS if r['batch'] == BATCH)
OTHER = dict((r['type'], r) for r in _ROWS if r['batch'] == OTHER_B)
SPECS = []
LOG = []


def _other_staged():
    """the other batch's units as staged: Type -> element (None if it is not staged yet)."""
    p = os.path.join(HZ, 'staging', OTHER_B, 'Modules', 'Horizons', 'Horizons_%s_CIV4UnitInfos.xml' % OTHER_B)
    if not os.path.exists(p):
        return None
    out = {}
    for e in etree.parse(p, etree.XMLParser(remove_comments=True)).getroot().iter('{*}UnitInfo'):
        out[e.find('{*}Type').text.strip()] = strip_ns(e)
    return out


OTHER_STAGED = _other_staged()


def other_tech(t):
    if OTHER_STAGED and t in OTHER_STAGED:
        return leaf(OTHER_STAGED[t], 'PrereqTech')
    LOG.append('%s: batch %s not staged - its plan technology used' % (t, OTHER_B))
    return OTHER[t]['tech']


def ucol(t):
    for d in SPECS:
        if d['type'] == t:
            return d['col']
    if t in PLAN:
        return C.newcol(PLAN[t]['tech'])
    if t in OTHER:
        return C.newcol(other_tech(t))
    return C.ucol_new(t)


def unit(t, strength, cost, moves=None, prefer=None, scale=1.0, comment='', retime=None):
    """Common edits.  strength = iCombat; cost = iCost.  retime = a LIVE technology replacing the plan's (review r11-rev-u1:
    the plan's technology left the unit fewer than 8 columns before its upgrade target - DECISIONS_R11 10, general rule)."""
    p = PLAN[t]
    src = p['clone']
    u = strip_ns(copy.deepcopy(UNITS[src]))
    u.attrib.clear()
    frm = [x for x in p['upgrades_from'].split() if x != '-']
    to = [x for x in p['upgrades_to'].split() if x != '-']
    tech = retime or p['tech']
    if retime:
        LOG.append('%s: re-timed from the plan\'s %s (x%d) to %s (x%d) - 8-column window rule' % (
            t, p['tech'], C.newcol(p['tech']), retime, C.newcol(retime)))
    d = dict(type=t, src=src, comment=comment, el=u, frm=frm, to=to, tech=tech, prefer=prefer, scale=scale,
             donor=p['art_donor'], strength=strength, cost=cost, slot=p['slot'], name=p['name'])
    d['col'] = C.newcol(tech)      # round-11 grid
    d['livecol'] = TCOL[tech]      # live grid (for the median cost of live units)
    SPECS.append(d)
    put(u, 'Type', t)
    put(u, 'Description', 'TXT_KEY_%s' % t)
    put(u, 'Civilopedia', 'TXT_KEY_%s_PEDIA' % t)
    for tag in ('Help', 'Strategy', 'CivilizationNames', 'ExtraHoverText', 'UniqueNames', 'SupersedingUnits'):
        if child(u, tag) is not None:
            LOG.append('%s: dropped clone tag %s' % (t, tag))
            drop(u, tag)
    if leaf(u, 'Capture') == src:
        put(u, 'Capture', t)
    put(u, 'MapCategoryTypes', lst('MapCategoryTypes', 'MapCategoryType', p['map_categories'].split()))
    if to:
        put(u, 'UnitUpgrades', lst('UnitUpgrades', 'UnitType', to))
    else:
        drop(u, 'UnitUpgrades')
    old_s = int(leaf(u, 'iCombat') or 0)
    if strength or child(u, 'iCombat') is not None:
        put(u, 'iCombat', strength)
    put(u, 'iCost', cost)
    if moves is not None:
        put(u, 'iMoves', moves)
    pw = leaf(u, 'iPower')
    if pw and old_s > 1 and strength > 1:
        put(u, 'iPower', max(1, int(round(int(pw) * float(strength) / old_s))))
    return u


def tech_of(t):
    for e in SPECS:
        if e['type'] == t:
            return e['tech']
    if t in OTHER:
        return other_tech(t)
    return PL.U[t]['_tech']


def resolve_techs():
    """DECISIONS_R11 7.2, then PrereqTech / TechTypes / ObsoleteTech of every unit."""
    for d in SPECS:
        if d['prefer'] and d['prefer'] in PLAN11:
            pc = PLAN11[d['prefer']]
            lo = max([ucol(x) for x in d['frm']] or [0])
            hi = min([ucol(x) for x in d['to']] or [999])
            if lo < pc < hi:
                d['tech'], d['col'] = d['prefer'], pc
                LOG.append('%s: preferred %s (x%d) adopted (sources up to x%d, targets from x%d)' % (d['type'], d['prefer'], pc, lo, hi))
            else:
                LOG.append('%s: preferred %s at x%d not strictly between x%d and x%d - live %s kept'
                           % (d['type'], d['prefer'], pc, lo, hi, d['tech']))
        elif d['prefer']:
            LOG.append('%s: preferred %s not in TECH_PLAN_R11 - live %s kept (%s)' % (d['type'], d['prefer'], d['tech'],   # integration r11: the label
                       'final plan: the technology was dropped (DECISIONS_R11 18) - fallback' if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'content', 'r11', 'TECH_PLAN_R11.final')) else 'PROVISIONAL'))
    for d in SPECS:
        u = d['el']
        put(u, 'PrereqTech', d['tech'])
        tt = child(u, 'TechTypes')
        if tt is not None:
            keep = [(c.text or '').strip() for c in tt if ln(c) and C.newcol((c.text or '').strip()) < d['col']]
            gone = [(c.text or '').strip() for c in tt if ln(c) and (c.text or '').strip() not in keep]
            if gone:
                LOG.append('%s: TechTypes %s dropped (not earlier than the main technology)' % (d['type'], ' '.join(gone)))
            if keep:
                put(u, 'TechTypes', lst('TechTypes', 'PrereqTech', keep))
            else:
                drop(u, 'TechTypes')
        if d['to']:
            put(u, 'ObsoleteTech', tech_of(d['to'][0]))
        else:
            drop(u, 'ObsoleteTech')


# ================================================================== THE TABLE (21 units)
# --- UB01 Ancient x33 - Corvee Labourers (workers: Worker x19 =[56]=> Industrial Era Worker x75)
u = unit('UNIT_HZ_CORVEE_LABOURERS', 0, 140, scale=1.05, comment='clone of UNIT_WORKER; a faster levy crew with every build of the Worker')
put(u, 'iWorkRate', 200)
# integration r11 (DECISIONS_R11 15): batch WN's land builds that the unit's era can reach - trainable x33 until its
# target (Industrial Era Worker) hides it at x83: Village Tank (Irrigation x27), Summer Pasture (Pastoral Nomadism x34),
# Tuntian (Frontier Settlement x58), Saltpetre Beds (Gunpowder x62); not Cattle Ranch (x94) nor Polder (x116).
_bl = child(u, 'Builds')
for _b in ('BUILD_HZ_VILLAGE_TANK', 'BUILD_HZ_SUMMER_PASTURE', 'BUILD_HZ_TUNTIAN', 'BUILD_HZ_SALTPETRE_BEDS'):
    if _b not in [(c.text or '').strip() for c in _bl]:
        etree.SubElement(_bl, 'BuildType').text = _b

# --- UB02 Classical x35 - Velites (thrown: Javelineer x24 =[16]=> Skirmisher x40)
# review: the plan's Military Training (x36) left 5 columns before the Skirmisher (x41) - re-timed to the Census (x33,
# the last Ancient column; velites were the youngest and poorest citizens of the property classes): 8 columns
u = unit('UNIT_HZ_VELITES', 7, 165, scale=0.95, comment='clone of UNIT_SKIRMISHER; roles of the Javelineer (role union)',
         retime='TECH_HZ_CENSUS')
union_ais(u, 'UNIT_JAVELINEER')

# --- UB03 Classical x35 - Korynephoroi (mace: Maceman x30 =[16]=> Flailman x46)
u = unit('UNIT_HZ_KORYNEPHOROI', 8, 180, scale=1.05, comment='clone of UNIT_EARLY_MACEMAN; resources of its target, the Flailman')
put(u, 'PrereqBonuses', lst('PrereqBonuses', 'BonusType', ['BONUS_BRONZE_WARES', 'BONUS_IRON_WARES']))

# --- UB04 Classical x41 - Legionary (sword: Light Swordsman x35 =[11]=> Swordsman x46)
# review: the plan's Citizenship (x42) left 6 columns before the Swordsman (x48) - re-timed to Construction (x38; the
# legions built their own camps, roads and walls): 10 columns
u = unit('UNIT_HZ_LEGIONARY', 9, 210,   # plan c205: 0.0439 per hammer, above 1.05 x the Swordsman's 0.0417
         scale=1.0, comment='clone of UNIT_LIGHT_SWORDSMAN with the Praetorian model; iron of its target, the Swordsman',
         retime='TECH_CONSTRUCTION')
drop(u, 'PrereqBonuses', 'BonusProductionModifiers')
put(u, 'BonusType', 'BONUS_IRON_WARES')

# --- UB05 Huscarls: DROPPED in review (r11-rev-u1). Vassalage (x48) left 5 columns before the Heavy Axeman (x53), no
# earlier technology fits an eleventh-century household guard at strength 10, and the Cultures module already has the
# same subject as a live unit, UNIT_HUSKARL "Huskarl" (Goth culture, x36, -> Swordsman; the planner's duplicate search
# looked for "huscarl" / "housecarl" only).  The Axeman keeps its live edge alone.

# --- UB06 Medieval x47 - Almogavars (thrown: Skirmisher x40 =[21]=> Musketman x61)
u = unit('UNIT_HZ_ALMOGAVARS', 11, 250, scale=1.05, comment='clone of UNIT_SKIRMISHER; iron wares only (a Medieval javelin and short sword)')
put(u, 'PrereqBonuses', lst('PrereqBonuses', 'BonusType', ['BONUS_IRON_WARES']))
put(u, 'iWithdrawalProb', 20)

# --- UB07 Medieval x48 - Fire-Pot Throwers (grenades: Arsonist x25 =[39]=> Grenadier x64)
u = unit('UNIT_HZ_FIRE_POT_THROWERS', 10, 280, prefer='TECH_HZ_FIRE_LANCES', scale=1.05,
         comment='clone of UNIT_ARSONIST; gunpowder bombs, so the sulphur of its target the Grenadier instead of lamp oils')
drop(u, 'PrereqBonuses')
put(u, 'BonusType', 'BONUS_SULPHUR')
put(u, 'iBombardRate', 4)
put(u, 'iCollateralDamage', 7)
put(u, 'iPower', 24)   # the Arsonist's 20 scaled by strength would give 40, near the Grenadier's 43

# --- UB08 Medieval x48 - Fire Lancers (rocket class: Ancient Rocketeer x40 =[18]=> Arquebusier x58)
u = unit('UNIT_HZ_FIRE_LANCERS', 11, 285, prefer='TECH_HZ_FIRE_LANCES', scale=0.95,
         comment='clone of UNIT_ANCIENT_HAND_CANNON as the ATTACK-role sibling (the Hand Cannon defaults to ATTACK_CITY)')
put(u, 'DefaultUnitAI', 'UNITAI_ATTACK')
union_ais(u, 'UNIT_ANCIENT_ROCKETEER')

# --- UB09 Medieval x48 - Thunderclap Trebuchet (siege: Trebuchet x46 / Siege Ram, Siege Tower, Hunnic Siege Tower x40 => Bombard x57)
u = unit('UNIT_HZ_THUNDERCLAP_TREBUCHET', 10, 350, prefer='TECH_HZ_FIRE_LANCES', scale=1.08,
         comment='clone of UNIT_TREBUCHET; gunpowder bombs, so sulphur (a gate of its target, the Bombard)')
union_ais(u, 'UNIT_SIEGE_RAM', 'UNIT_SIEGE_TOWER', 'UNIT_HZ_HUNNIC_SIEGE_TOWER')
put(u, 'BonusType', 'BONUS_SULPHUR')

# --- UB10 Classical x41 - Frumentarii (spies: Spy x29 =[29]=> Intelligencer x58)
u = unit('UNIT_HZ_FRUMENTARII', 0, 200, scale=1.0, comment='clone of UNIT_SPY; human-only like its clone (UNITAI_SPY)')
put(u, 'Help', 'TXT_KEY_UNIT_HZ_FRUMENTARII_HELP')

# --- UB11 Medieval x50 - Barid Officers (spies, second step)
u = unit('UNIT_HZ_BARID_OFFICERS', 0, 250, scale=1.05, comment='clone of UNIT_SPY; human-only like its clone (UNITAI_SPY); investigates like its target')
put(u, 'bInvestigate', 1)
put(u, 'Help', 'TXT_KEY_UNIT_HZ_BARID_OFFICERS_HELP')

# --- UB12 Classical x38 - Hippiatroi (veterinary: Veterinarian x30 =[29]=> Field Veterinarian x59)
u = unit('UNIT_HZ_HIPPIATROI', 5, 190, scale=1.0, comment='clone of UNIT_VET; heal and disease values between the Veterinarian and the Field Veterinarian')
put(u, 'HealUnitCombatTypes', heal_block([('UNITCOMBAT_HEALS_AS_ANIMALS', 10, 0), ('UNITCOMBAT_HEALS_AS_PEOPLE', 5, 0)]))
put(u, 'PropertyManipulators', prop_block('PROPERTY_DISEASE', -5, -2))

# --- UB13 Medieval x47 - Horse Leeches (veterinary, second step)
u = unit('UNIT_HZ_HORSE_LEECHES', 6, 260, moves=2, scale=1.05,
         comment='clone of UNIT_VET; rides with the army (2 moves, the Field Veterinarian has 3); values between its neighbours')
put(u, 'HealUnitCombatTypes', heal_block([('UNITCOMBAT_HEALS_AS_ANIMALS', 11, 1), ('UNITCOMBAT_HEALS_AS_PEOPLE', 5, 0)]))
put(u, 'PropertyManipulators', prop_block('PROPERTY_DISEASE', -5, -3))

# --- UB14 Medieval x46 - Ingeniators (repair: Siege Engineer x36 =[16]=> Gear Mechanic x52)
# review: the plan's Engineering (x48) left 6 columns before the Gear Mechanic (x54) - re-timed to Machinery (x43; the
# ingeniator was the master of machines, ingenia): 11 columns
u = unit('UNIT_HZ_INGENIATORS', 6, 220, scale=1.05,
         comment='clone of UNIT_GEAR_MECHANIC with the gates of its source the Siege Engineer (workshop, tools); no aircraft repair',
         retime='TECH_MACHINERY')
put(u, 'HealUnitCombatTypes', heal_block([('UNITCOMBAT_HEALS_AS_MECHANICAL', 11, 0)]))
put(u, 'iNumHealSupport', 5)
drop(u, 'PrereqOrBuildings', 'PrereqBonuses')
put(u, 'PrereqAndBuildings', lst('PrereqAndBuildings', 'BuildingType', ['BUILDING_SIEGE_WEAPONS_WORKSHOP']))
put(u, 'BonusType', 'BONUS_TOOLS')

# --- UB15 Medieval x46 - Vigiles (law: Patrols x37 =[16]=> Guard x53)
# review: the plan's Fire Brigades (x48) left 7 columns before the Guard (x55) - re-timed to Sanitation (x43; the city
# services of Augustan Rome, water ready in every house against fire): 12 columns
u = unit('UNIT_HZ_VIGILES', 10, 270, scale=1.0, comment='clone of UNIT_GUARD with the gate list of its source, the Patrols; values between the two',
         retime='TECH_SANITATION')
put(u, 'PrereqOrBuildings', copy.deepcopy(child(UNITS['UNIT_PATROLS'], 'PrereqOrBuildings')))
put(u, 'iInvestigation', 22)
put(u, 'PropertyManipulators', prop_block('PROPERTY_CRIME', -9, -4))

# --- UB16 Medieval x47 - Border Reivers (mounted ruffians: Bandit Rider x30 =[28]=> Highwayman x58)
u = unit('UNIT_HZ_BORDER_REIVERS', 14, 330, scale=1.0, comment='clone of UNIT_BANDIT_RIDER')

# --- UB17 Medieval x47 - Khabir Guides (recon: Explorer x36 / Bematist x38 / Pack Mule x25 => Adventurer x54)
# review: the plan's Surveying (x49) left 7 columns before the Adventurer (x56) - re-timed to Weather Lore (x43; the
# desert guide's knowledge of wind, wells and sky): 13 columns.  Display name "Caravan Guides" (Type kept): the word
# khabir could not be confirmed on any fetched page.
u = unit('UNIT_HZ_KHABIR_GUIDES', 8, 240, scale=1.0, comment='clone of UNIT_EXPLORER; roles of the Pack Mule (role union)',
         retime='TECH_WEATHER_LORE')
union_ais(u, 'UNIT_HZ_BEMATIST', 'UNIT_PACKMULE')
put(u, 'iWithdrawalProb', 65)

# --- UB18 Medieval x46 - Ghulams (horse archers: Horse Archer x37 / Horse Crossbowman x38 => Cuirassier x58)
u = unit('UNIT_HZ_GHULAMS', 12, 300, scale=1.05, comment='clone of UNIT_HORSE_ARCHER; armoured, so iron wares; COUNTER of the Horse Crossbowman (role union)')
union_ais(u, 'UNIT_HORSE_CROSSBOWMAN')
put(u, 'PrereqBonuses', lst('PrereqBonuses', 'BonusType', ['BONUS_IRON_WARES']))

# --- UB19 Classical x35 - Epibatai (marines: none before Marine x89; -> Sea Soldiers, batch UC)
u = unit('UNIT_HZ_EPIBATAI', 7, 190, scale=1.0, comment='clone of UNIT_LIGHT_SWORDSMAN; the Marine\'s amphibious free promotion')
put(u, 'FreePromotions', free_promos('PROMOTION_AMPHIBIOUS'))

# --- UB20 Ancient x28 - Midwives (medic, city health; -> Apothecary x38)
u = unit('UNIT_HZ_MIDWIVES', 3, 140,   # plan c120: 0.025 per hammer, above 1.05 x the Apothecary's 0.0227
         prefer='TECH_HZ_MIDWIFERY', scale=1.0,
         comment='clone of UNIT_MEDICINE_MAN; more city health (disease) and less battlefield healing than the Medicine Man')
put(u, 'HealUnitCombatTypes', heal_block([('UNITCOMBAT_HEALS_AS_PEOPLE', 5, 0)]))
put(u, 'PropertyManipulators', prop_block('PROPERTY_DISEASE', -7, -3))

# --- UB21 Ancient x27 - Falconers (hunters: Hunter x13 / Houndsman x16 => Venator x37)
u = unit('UNIT_HZ_FALCONERS', 5, 150,   # plan s4 c135: s4 would be no stronger than its source, the Houndsman
         scale=1.0, comment='clone of UNIT_RANGER')

resolve_techs()


# ------------------------------------------------------------------ texts: name, Civilopedia; Help only where noted
TEXT = {
 'UNIT_HZ_CORVEE_LABOURERS': ("Corvee Labourers",
  "Corvee was labour owed to the ruler instead of taxes in money or grain: so many days of work each year from every household on the rolls. The pyramids of Giza, raised in the 26th century BC, were not the work of slaves but of organised crews of craftsmen and labourers; Herodotus, writing two thousand years later, says that they worked in shifts of three months. The crews were housed and fed in a workers' town beside the pyramids, whose sleeping quarters, bakeries, breweries and cemetery archaeologists have uncovered. In China the Qin state levied men for walls, roads and canals, and legal texts on bamboo strips found at Shuihudi in 1975 set out the rules of the duty and the penalties when the work failed. The Inca mit'a sent communities in turn to build roads, bridges and terraces. Because a levy depended on knowing who owed it, corvee and the census grew up together."),
 'UNIT_HZ_VELITES': ("Velites",
  "The velites were the light infantry of the Roman legion in the middle Republic, chosen from the youngest and poorest citizens on the census rolls. The historian Polybius, writing in the second century BC, describes each as carrying a sword, javelins and a round shield three feet across; the long thin head of the javelin bent at the first impact, so that the enemy could not throw it back. Over a plain helmet some wore a wolf's skin, so that their officers could pick them out. Placed in front of the heavy maniples, they opened a battle with volleys of javelins and then fell back through the lines. The name is dated to the siege of Capua in 211 BC, when picked young soldiers were trained to ride into battle behind the cavalry and leap down to throw their javelins. They disappear from the sources at the end of the second century BC, when the legion was reorganised."),
 'UNIT_HZ_KORYNEPHOROI': ("Korynephoroi",
  "Korynephoroi, club-bearers, were guards armed with wooden clubs instead of spears. Herodotus tells how Peisistratos of Athens, around 561 BC, wounded himself and his mules, drove into the market place claiming that his enemies had attacked him outside the town, and asked the people for a bodyguard. The Athenians granted him a band of citizens who followed him carrying clubs, and with them he seized the Acropolis and made himself tyrant, the first of his three periods of rule. The club was the oldest and cheapest of weapons, for any man could carry one without the cost of bronze, yet in strong hands it could break a helmet. The Iliad remembers an older club-bearer, Areithous, a warrior who fought with no weapon but a club of iron, until Lycurgus of Arcadia caught him in a narrow pass where he could not swing it."),
 'UNIT_HZ_LEGIONARY': ("Legionary",
  "The legionary was the citizen heavy infantryman of Rome. Around 107 BC the consul Gaius Marius, raising men for the war against Jugurtha, enrolled volunteers from the poorest citizens, who owned too little property to be called up before, and over the following generations the legion became a standing army of long-service professionals: about five thousand men in ten cohorts. Each legionary threw a heavy javelin, the pilum, before closing with the short sword, the gladius, behind a large curved shield, protected by mail and later by plate armour. On the march he carried his own tools and rations on a forked pole, which earned the soldiers the nickname Marius' mules, and wherever it halted on campaign the legion dug a ditch and raised a palisade around its camp. Augustus fixed service at sixteen years in 13 BC and later at twenty, with land or money on discharge, and the legions held the frontiers of the empire for three centuries."),
 'UNIT_HZ_ALMOGAVARS': ("Almogavars",
  "The almogavars were the light infantry of the Christian frontier in medieval Iberia, above all of the Crown of Aragon. Raised in the border country facing al-Andalus, they raided, scouted and kept watch along the frontier. The Catalan chronicler Bernat Desclot describes them as men who wore only a tunic or shirt, summer and winter, with leather breeches and leather sandals, and carried a good knife, a lance and two javelins; they could go two days without eating and live on the herbs of the fields. Peter III of Aragon made war for Sicily after the revolt of the Sicilian Vespers in 1282, and there their javelins, thrown first at the horses, and their speed on foot wore down French men-at-arms through twenty years of war, until the peace of Caltabellotta in 1302. Four thousand of them then sailed east under Roger de Flor as the Catalan Company, whose battles the chronicler Ramon Muntaner recorded."),
 'UNIT_HZ_FIRE_POT_THROWERS': ("Fire-Pot Throwers",
  "Grenades began as fire. Byzantine sailors threw earthenware pots and grenades filled with Greek fire onto enemy ships, and the Tactica of the emperor Leo VI describes the use of grenades. In China the Wujing Zongyao, the military compendium completed in 1044, gives the earliest known written formulas for gunpowder and describes fire balls, huoqiu, launched by trebuchet, as well as grenades and smoke bombs. Over the next two centuries the casings grew harder, from paper and bamboo to fired clay and cast iron, and the charges stronger, until the bombs burst rather than burned. Defenders let them down from walls and soldiers carried them into close fighting, where their noise and fire broke formations as much as their fragments wounded. Japanese accounts of the Mongol invasions of 1274 and 1281 tell of iron bombs that left the defenders dizzy and confused, and a scroll painted soon afterwards depicts one."),
 'UNIT_HZ_FIRE_LANCERS': ("Fire Lancers",
  "The fire lance was the first weapon to put gunpowder into a tube. A bamboo tube filled with gunpowder and lit by a slow match, was strapped below the head of a spear; once lit it spat flame and sparks a few metres, after which the soldier fought on with the point. The earliest evidence of the weapon, a painting from Dunhuang, dates from about 950. In 1132, at the siege of De'an, the Song defenders under Chen Gui brought out fire lances, each held by two men, against the soldiers on the wheeled assault towers, called sky bridges, of a rebel army led by Li Heng, and the towers were driven back and burned. Later fire lances also shot out shards of porcelain or iron pellets, and by the late thirteenth century their barrels were made of metal; from them grew the first true guns, such as the bronze hand-gun of about 1288 found in Heilongjiang."),
 'UNIT_HZ_THUNDERCLAP_TREBUCHET': ("Thunderclap Trebuchet",
  "Chinese armies hurled gunpowder bombs long before they had cannon. The thrower was the traction trebuchet, a long beam swung by a team of men hauling together on ropes, which could cast a bomb over a city wall. The Wujing Zongyao of 1044 describes the thunderclap bomb: a length of dry bamboo packed round with gunpowder and thirty pieces of broken porcelain and wrapped into a ball. When the Jurchen Jin besieged the Song capital Kaifeng in 1126, its defenders used such bombs at night, hitting the enemy lines and throwing them into confusion, and in 1129 the Song ordered every warship to carry trebuchets for hurling gunpowder bombs. A century later the Jin themselves held Kaifeng against the Mongols and used the heaven-shaking-thunder bomb, an iron casing whose crash, according to the History of Jin, could be heard a hundred li away; the thick cowhide screens of the Mongol sappers gave no protection against it."),
 'UNIT_HZ_FRUMENTARII': ("Frumentarii",
  "The frumentarii began as soldiers who supplied grain, frumentum, to the legions, carried messages between the provinces and Rome and collected money. Because they travelled constantly, they heard a great deal, and from the reign of Hadrian in the second century AD the emperors used them as an intelligence service. They were based in the camp of soldiers from abroad, the castra peregrina, on the Caelian hill in Rome, under an officer called the princeps peregrinorum. The Life of Hadrian in the Historia Augusta says that through them he pried into the private lives of his friends so skilfully that they never knew it until he told them himself; later emperors set them to watch officials and soldiers as well. They became so hated that Diocletian abolished them, and their duties passed to civilian couriers, the agentes in rebus."),
 'UNIT_HZ_BARID_OFFICERS': ("Barid Officers",
  "The barid was the postal relay service of the Islamic caliphate: chains of stations along the main roads where riders and mounts handed on official letters at speed. Taken over from the Byzantine and Persian posts and organised under the Umayyads, it became under the Abbasid caliphs of Baghdad one of the most important institutions of government. The master of the post in each district, the sahib al-barid, reported on the acts of the governor and the judge, on trials, on the prices of essential goods and on the treasury, and the head of the post in the capital summarised the reports for the caliph, who could dismiss any official grown corrupt or rebellious. The ninth-century geographer Ibn Khurradadhbih, himself head of the post and intelligence service in the Jibal and later at Samarra and Baghdad, counted 930 stations across the empire. Centuries later the Mamluk sultan Baybars built a new barid across Egypt and Syria."),
 'UNIT_HZ_HIPPIATROI': ("Hippiatroi",
  "Hippiatroi, horse doctors, kept the cavalry and baggage animals of the late Roman and Byzantine world on their feet. Their knowledge survives because an unknown editor, probably in the fifth or sixth century, gathered excerpts from earlier veterinary writers into one collection, the Hippiatrica. Seven writers of late antiquity make up most of it: the manuals of Apsyrtus, of Eumelus, a horse doctor of Thebes, of Hierocles, Hippocrates and Theomnestus, the work of the Latin writer Pelagonius in Greek translation, and the chapter on horses from the farming handbook of Anatolius. Two more sources were added in the tenth century, and the collection survives in twenty-two manuscripts. It sets out no theory of disease but practical treatment, and it mixes letters, proverbs, poems, recipes, instructions and even incantations; the centaur Cheiron, healer of the Greek myths, is called upon twice."),
 'UNIT_HZ_HORSE_LEECHES': ("Horse Leeches",
  "In medieval English a leech was a healer, and a horse leech or marshal treated horses: he shod them, bled them, and dressed their wounds, sores and lameness. The craft gained a learned book in the thirteenth century, when Jordanus Ruffus, a nobleman of Calabria from a family in the service of the emperor Frederick II, wrote On the Medicine of Horses, De medicina equorum. In six parts he dealt with breeding, the training of foals, keeping, the good and bad qualities of horses, their diseases and their treatment. His book survives in some 170 manuscripts, was translated into Italian, French, German, Catalan, Hebrew and other languages, and was copied and reworked by later writers on the horse. In London the farriers, who shod and treated horses, organised as a craft in 1356."),
 'UNIT_HZ_INGENIATORS': ("Ingeniators",
  "An ingeniator was a master of engines, ingenia: the man who designed siege machines, and the castles built to resist them. Medieval kings kept such men in their pay. In the 1180s, when Henry II of England spent a fortune on Dover Castle, Maurice the engineer built its great keep. A century later Master James of St George, brought from Savoy, directed the castles of Edward I in North Wales, among them Conwy and Harlech, begun in 1283, and Beaumaris, begun in 1295; he was made constable of Harlech in 1290. In war such men built, mended and worked the stone-throwers, rams and siege towers; in peace they ran great building sites of masons, carpenters and smiths. The sketchbook of the French master Villard de Honnecourt, from the thirteenth century, draws lifting devices, a water-driven saw and other machines beside its churches."),
 'UNIT_HZ_VIGILES': ("Vigiles",
  "The vigiles were the night watch and fire brigade of ancient Rome. Earlier fire crews had been private bands of slaves; in AD 6 Augustus founded a public corps of seven cohorts, recruited at first from slaves and soon almost entirely from freedmen, each guarding two of the fourteen regions of the city from its own barracks, under a prefect of equestrian rank. They patrolled the streets at night, reminded every household to keep water ready against fire, and fought blazes with buckets, pumps, hooks, axes and patchwork quilts soaked in water; they also caught burglars, thieves and runaway slaves. Later, small sub-stations of forty to fifty men were built across the growing city. One such guard-house of the seventh cohort, found in Trastevere in the 1860s, has walls covered with the inscriptions of the watchmen who served there."),
 'UNIT_HZ_BORDER_REIVERS': ("Border Reivers",
  "Reivers were the raiders of the frontier between England and Scotland. The wars between the two kingdoms that began in 1296 left the border country poor, fought over and hard to govern, and by the sixteenth century its families, the Armstrongs, the Grahams and many more, lived in part by driving off livestock from each other and from across the line, whatever the victims' nationality. They rode hardy ponies, wore jacks of plate and steel bonnets, and carried light lances, swords and later pistols; the raiding season came in the early winter, when the nights were longest. Each kingdom set Wardens over its Marches and held days of truce to settle complaints, but feuds, protection money called blackmail and shifting loyalties defeated them. After the union of the crowns in 1603 James VI and I pacified the border; many of the riding families were broken up and banished, some to the new plantation of Ulster."),
 'UNIT_HZ_KHABIR_GUIDES': ("Caravan Guides",
  "The caravans that crossed the Sahara depended on well-paid guides, Berbers who knew the desert and could protect the caravan from other nomads. Ibn Battuta, who travelled with a caravan from Sijilmasa to the empire of Mali in 1352, describes the journey. After twenty-five days the caravan reached the salt mines of Taghaza, and before the last and driest stretch it hired a takshif, a man of the Massufa sent ahead alone to Iwalatan, now Oualata, with letters to the merchants' friends there, who then rode out four days into the desert to meet the caravan with water. It often happened, Ibn Battuta writes, that the takshif perished in that desert, and then the people of Iwalatan knew nothing of the caravan, and all or most of those with it perished too. Crossing the desert from Sijilmasa took the caravan two months."),
 'UNIT_HZ_GHULAMS': ("Ghulams",
  "Ghulam, a word meaning a boy or a servant, came to mean a slave soldier: a youth taken in war or in raids on the frontiers of the Islamic world, above all from the Turkic peoples of Central Asia, prized for his hardiness and skill on horseback, and trained to serve a ruler to whom alone he owed his fortune. The Abbasid caliph al-Mutasim built up such guards, and when riots against them broke out in Baghdad in 836 he moved his capital to Samarra on the Tigris. Under the weaker caliphs after him their commanders became kingmakers: in the troubles of the 860s they killed four caliphs. The system spread to the Samanids, the Ghaznavids and the Seljuks, whose armies were built around Turkish slave horsemen, and lived on in the Mamluk sultanate of Egypt and among the slave soldiers of Safavid Iran."),
 'UNIT_HZ_EPIBATAI': ("Epibatai",
  "Epibatai, the men who go aboard, were the soldiers carried on the deck of a Greek warship. A trireme won its battles mainly by ramming, but its soldiers fought off boarders, boarded crippled enemies and fought ashore when the fleet landed; on deck they sat, rising only to fight, for too many armoured men standing could upset the narrow hull. An Athenian trireme carried usually ten to twenty of them. The decree of Themistocles, preserved on a stone found at Troizen whose authenticity is still debated, orders ten marines between twenty and thirty years of age and four archers for each ship of the fleet raised against the Persians in 480 BC. Fleets less sure of their ramming carried more: at the battle of Lade in 494 BC, Herodotus says, the ships of Chios carried forty hoplites each. For the expedition to Sicily in 415 BC Athens shipped seven hundred of its poorest citizens, the thetes, as marines."),
 'UNIT_HZ_MIDWIVES': ("Midwives",
  "Midwifery is among the oldest of the healing crafts, and for most of history it was the work of women who learned it from other women. The Kahun Gynaecological Papyrus, written in Egypt about 1825 BC, is the oldest known Egyptian medical text and deals with the health of women. The Book of Exodus names two Hebrew midwives, Shiphrah and Puah, who refused the order of Pharaoh to kill newborn boys. In Plato's Theaetetus Socrates compares his own work as a philosopher with that of his mother Phaenarete, a midwife. Soranus of Ephesus, a Greek physician who practised at Alexandria and Rome under Trajan and Hadrian, wrote a Gynaecology that describes the good midwife: literate, quick of wit, of good memory, fond of work and sound of limb, with long slim fingers and short nails. His advice on the birthing stool and the care of the newborn was widely translated into Latin."),
 'UNIT_HZ_FALCONERS': ("Falconers",
  "Falconers hunt with trained birds of prey: falcons that stoop from a height onto birds in flight, and hawks and eagles that chase hares and foxes close to the ground. The art is very old in Asia; the saker falcon has been flown in the Arabian Peninsula since ancient times, and in the Middle Ages the sport spread throughout Europe. A falconer takes a young bird, accustoms it to people, carries it on the gloved fist for hours each day and trains it to return to the lure. In the 1240s the emperor Frederick II wrote The Art of Hunting with Birds, a treatise built on his own observations and experiments, which contradicts Aristotle where the emperor had seen otherwise. In 2010 falconry was inscribed by UNESCO on its list of the intangible cultural heritage of humanity, on the nomination of eleven countries."),
}

HELP = {
 'UNIT_HZ_FRUMENTARII': "Spy of the Classical era; upgrades to Barid Officers. Human players only: the AI never trains spies.",
 'UNIT_HZ_BARID_OFFICERS': "Spy of the Medieval era that can also investigate cities; upgrades to the Intelligencer. Human players only: the AI never trains spies.",
}

# ------------------------------------------------------------------ art requests (one icon each; the painter never reads the pedia)
ART_REQ = {
 'UNIT_HZ_CORVEE_LABOURERS': "A long line of bare-chested labourers hauling a huge stone block on a wooden sledge with ropes, an overseer with a staff beside them, a half-built pyramid in a sandy haze behind. Sand, ochre and blue sky.",
 'UNIT_HZ_VELITES': "A young Roman light infantryman in a plain tunic with a small round shield, a wolf-skin over his helmet, throwing a thin javelin. Brown wolf fur, off-white tunic, green field.",
 'UNIT_HZ_KORYNEPHOROI': "An ancient Greek guardsman in a short chiton holding a heavy knotted wooden club over his shoulder, the columns of an acropolis behind him. Wood brown, white marble, blue sky.",
 'UNIT_HZ_LEGIONARY': "A Roman legionary in mail with a large curved red rectangular shield and a heavy pilum raised to throw, short sword at his hip. Red shield, grey mail, bronze helmet.",
 'UNIT_HZ_ALMOGAVARS': "A lean medieval Catalan foot soldier in a short tunic and leather leggings with no armour, a javelin raised in one hand and a short heavy knife in the other, rocky hills behind. Red and yellow stripes on a pennant, earth brown.",
 'UNIT_HZ_FIRE_POT_THROWERS': "A medieval soldier about to throw a round clay pot trailing smoke and sparks from its fuse, more pots in a basket at his feet. Clay red, orange sparks, grey smoke.",
 'UNIT_HZ_FIRE_LANCERS': "A Song Chinese soldier thrusting a spear with a paper tube tied below the blade that spits a long jet of orange flame. Lacquered armour, orange flame, dark night.",
 'UNIT_HZ_THUNDERCLAP_TREBUCHET': "A tall wooden traction trebuchet with many ropes hanging from its beam, the sling flinging a round smoking bomb toward a city wall. Wood brown, black bomb, orange spark trail.",
 'UNIT_HZ_FRUMENTARII': "A Roman soldier in a cloak at night slipping a sealed wax tablet from his belt pouch, a grain sack and a lamp-lit doorway behind him. Dark red cloak, amber lamplight.",
 'UNIT_HZ_BARID_OFFICERS': "A rider in a turban and flowing robe galloping past a small domed relay station with a fresh horse waiting at its door, a sealed letter in hand. Sand, white dome, deep blue sky.",
 'UNIT_HZ_HIPPIATROI': "A Byzantine horse doctor in a tunic examining the raised foreleg of a cavalry horse, a satchel of instruments at his side. Chestnut horse, purple and gold tunic.",
 'UNIT_HZ_HORSE_LEECHES': "A medieval farrier-doctor in a leather apron holding a horse's hoof on his knee, a horseshoe and tongs on an anvil beside him. Leather brown, iron grey, glowing forge.",
 'UNIT_HZ_INGENIATORS': "A medieval master engineer with dividers and a parchment plan standing before a half-built siege engine and a castle wall with scaffolding. Parchment cream, timber brown, grey stone.",
 'UNIT_HZ_VIGILES': "A Roman night watchman carrying a leather bucket and an axe, a burning tenement behind him and a torch in a wall bracket. Orange fire, dark street, red tunic.",
 'UNIT_HZ_BORDER_REIVERS': "A horseman in a quilted jack and a steel cap with a long lance driving cattle across a moonlit moor. Grey steel, brown cattle, dark blue night.",
 'UNIT_HZ_KHABIR_GUIDES': "A veiled desert guide on a camel pointing ahead across rolling sand dunes under a starry sky, a line of camels following. Indigo veil, gold dunes, starry sky.",
 'UNIT_HZ_GHULAMS': "An armoured horse archer in mail and a pointed helmet drawing a recurved bow at full gallop, a domed city behind. Steel and brass, sandy plain, blue sky.",
 'UNIT_HZ_EPIBATAI': "A Greek hoplite with a round bronze shield and spear standing on the deck of a trireme, a row of oars below and the sea behind. Bronze, black hull, deep blue sea.",
 'UNIT_HZ_MIDWIVES': "An ancient Egyptian woman in white linen holding a newborn wrapped in cloth, a low birthing stool and two mud bricks beside her. White linen, warm earth tones.",
 'UNIT_HZ_FALCONERS': "A hunter with a falcon on his thick leather glove, the hooded bird just being unhooded, open grassland and a distant flying bird. Leather brown, grey falcon, pale sky.",
}


# ------------------------------------------------------------------ writers
def ser(el, depth, out):
    ind = '\t' * depth
    kids_ = [c for c in el if ln(c)]
    if not kids_:
        out.append('%s<%s>%s</%s>' % (ind, ln(el), (el.text or '').strip(), ln(el)))
        return
    out.append('%s<%s>' % (ind, ln(el)))
    for c in kids_:
        ser(c, depth + 1, out)
    out.append('%s</%s>' % (ind, ln(el)))


def write(path, lines):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'w', encoding='ascii', newline='\n').write('\n'.join(lines))


HZM = os.path.join(BB, 'Modules', 'Horizons')


def art_type(d):
    return 'ART_DEF_UNIT_' + d['type'][len('UNIT_'):]


def remesh(d):
    """Mesh groups of the art donor; group 0's early art define becomes the unit's own (the button)."""
    donor_mg = strip_ns(copy.deepcopy(child(UNITS[d['donor']], 'UnitMeshGroups')))
    first = True
    for g in donor_mg:
        if ln(g) != 'UnitMeshGroup':
            continue
        if first:
            for tag in ('MiddleArtDefineTag', 'LateArtDefineTag'):
                drop(g, tag)
            e = child(g, 'EarlyArtDefineTag')
            d['donor_art'] = (e.text or '').strip()
            e.text = art_type(d)
            first = False
    put(d['el'], 'UnitMeshGroups', donor_mg)


def write_units():
    out = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, round 11 "Grandeur", batch UB: unit lines, Ancient to Medieval. Every unit is a copy of a live unit of the same role with a short list of edits (staging/UB/notes_UB.md) and reuses a live model; generated by _work/gen_ub.py -->',
           '<Civ4UnitInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4UnitSchema.xml">', '\t<UnitInfos>']
    for d in SPECS:
        out.append('\t\t<!-- %s: %s -->' % (TEXT[d['type']][0].replace("'", ''), d['comment'].replace("'", '')))
        ser(d['el'], 2, out)
    out += ['\t</UnitInfos>', '</Civ4UnitInfos>', '']
    write(os.path.join(HZM, 'Horizons_UB_CIV4UnitInfos.xml'), out)


MERGE_RESTATE = ('CivilizationNames', 'ExtraHoverText', 'iAttackCombatModifier', 'iDefenseCombatModifier')


def write_merges():
    targets = {}
    new = set(d['type'] for d in SPECS)
    for d in SPECS:
        for live in d['frm']:
            if live not in new and live in UNITS:     # a source in the other batch carries the edge itself
                targets.setdefault(live, []).append(d['type'])
    out = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, round 11, batch UB: upgrade edges from live units INTO the new UB units. -->',
           '<!-- Sparse merge entries: Type + UnitUpgrades (lists are united, CvUnitInfo::copyNonDefaults) + FormationType restated as -->',
           '<!-- FORMATION_TYPE_DEFAULT (the engine then keeps the live value) + any of CivilizationNames / ExtraHoverText / -->',
           '<!-- iAttackCombatModifier / iDefenseCombatModifier the live unit has, verbatim (PRIMER_R11 4.0). Generated by _work/gen_ub.py -->',
           '<Civ4UnitInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4UnitSchema.xml">', '\t<UnitInfos>']
    for live in sorted(targets):
        src = UNITS[live]
        e = etree.Element('UnitInfo')
        etree.SubElement(e, 'Type').text = live
        for tag in MERGE_RESTATE:
            c = child(src, tag)
            if c is not None:
                e.append(strip_ns(copy.deepcopy(c)))
        e.append(lst('UnitUpgrades', 'UnitType', targets[live]))
        etree.SubElement(e, 'FormationType').text = 'FORMATION_TYPE_DEFAULT'
        ser(e, 2, out)
    out += ['\t</UnitInfos>', '</Civ4UnitInfos>', '']
    write(os.path.join(HZM, 'zDepend_Horizons_UB_CIV4UnitInfos.xml'), out)
    return targets


def write_arts():
    out = ['<?xml version="1.0" encoding="utf-8"?>',
           '<!-- Horizons module, round 11, batch UB: unit art defines. Every model, animation and shadow is a live one; new are the Type, the Button and fScale (a re-scale of the donor) -->',
           '<Civ4ArtDefines xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:noNamespaceSchemaLocation="..\\..\\Xml\\Schema\\Caveman2Cosmos.xsd">',
           '\t<UnitArtInfos>']
    for d in SPECS:
        a = strip_ns(copy.deepcopy(ARTS[d['donor_art']]))
        a.attrib.clear()
        put_art = lambda tag, val: (child(a, tag).__setattr__('text', val) if child(a, tag) is not None
                                    else etree.SubElement(a, tag).__setattr__('text', val))
        put_art('Type', art_type(d))
        put_art('Button', 'Art/Interface/Buttons/Horizons/%s.dds' % d['type'][len('UNIT_'):].lower())
        old = float(leaf(a, 'fScale') or 1.0)
        d['fscale'] = ('%.3f' % (old * d['scale'])).rstrip('0').rstrip('.')
        put_art('fScale', d['fscale'])
        out.append('\t\t<!-- %s: clone of %s (model %s), fScale %.2f x %.2f -->' % (
            TEXT[d['type']][0].replace("'", ''), d['donor_art'], leaf(a, 'NIF'), old, d['scale']))
        ser(a, 2, out)
    out += ['\t</UnitArtInfos>', '</Civ4ArtDefines>', '']
    write(os.path.join(HZM, 'Horizons_UB_CIV4ArtDefines_Unit.xml'), out)


def esc(s):
    assert not re.search(r'[<>&%]', s), s
    s.encode('ascii')
    return s.replace('"', '&quot;')


def write_text():
    out = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for d in SPECS:
        t = d['type']
        name, pedia = TEXT[t]
        keys = [('TXT_KEY_%s' % t, name), ('TXT_KEY_%s_PEDIA' % t, pedia)]
        if t in HELP:
            keys.append(('TXT_KEY_%s_HELP' % t, HELP[t]))
        for key, val in keys:
            out += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % key, '\t\t<English>%s</English>' % esc(val), '\t</TEXT>']
    out += ['</Civ4GameText>', '']
    write(os.path.join(BB, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_UB_CIV4GameText.xml'), out)


def write_art_requests():
    rows = ['id\tkind\tsubject\tbrief']
    for d in SPECS:
        t = d['type']
        rows.append('\t'.join([t[len('UNIT_'):].lower(), 'icon', '%s (unit)' % TEXT[t][0],
                               esc(ART_REQ[t] + ' Unit button: one clear silhouette that reads at small size.')]))
    write(os.path.join(BB, 'art_UB.tsv'), rows + [''])


def median_cost(domain, col):
    v = [PL.num(r.get('iCost')) for r in PL.U.values() if PL.generic(r) and r.get('Domain') == domain
         and r['_col'] is not None and abs(r['_col'] - col) <= 2]
    if not v:
        v = [PL.num(r.get('iCost')) for r in PL.U.values() if PL.generic(r) and r.get('Domain') == domain
             and r['_col'] is not None and abs(r['_col'] - col) <= 5]
    return (statistics.median(v), len(v)) if v else (None, 0)


def write_summary(targets):
    rows = ['slot\ttype\tname\tclone\ttech\tcol\tobsolete\tcombat\tdomain\tcost\tstrength\tmoves\tupgrades\tfrom\tmerged_from\tart\tdonor_art\tfscale\tmedian_cost']
    for d in SPECS:
        u = d['el']
        ups = [c.text for c in child(u, 'UnitUpgrades') if ln(c)] if child(u, 'UnitUpgrades') is not None else []
        mc, n = median_cost(leaf(u, 'Domain'), d['livecol'])
        d['median'] = mc
        rows.append('\t'.join(str(x) for x in [d['slot'], d['type'], TEXT[d['type']][0], d['src'], d['tech'], d['col'],
                                                leaf(u, 'ObsoleteTech'), leaf(u, 'Combat'), leaf(u, 'Domain'), leaf(u, 'iCost'),
                                                d['strength'], leaf(u, 'iMoves'), ','.join(ups), ','.join(d['frm']),
                                                ','.join(x for x in d['frm'] if x in targets), art_type(d), d['donor_art'],
                                                d['fscale'], '%s' % (mc if mc is not None else '-')]))
    write(os.path.join(HERE, 'units_UB.tsv'), rows + [''])


if __name__ == '__main__':
    for d in SPECS:
        remesh(d)
    write_units()
    targets = write_merges()
    write_arts()
    write_text()
    write_art_requests()
    write_summary(targets)
    for x in LOG:
        print('NOTE ' + x)
    for x in sorted(C.MISSING):
        print('NOTE %s not in the round-11 grid (weave\\grid_after.tsv): live column used' % x)
    for d in SPECS:
        print('%s %-36s %-28s x%-3d c%-4d s%-3d median %-6s pedia %3d words' % (
            d['slot'], d['type'], d['tech'], d['col'], d['cost'], d['strength'], d['median'], len(TEXT[d['type']][1].split())))
    print('units:', len(SPECS), ' art defines:', len(SPECS), ' merge entries:', len(targets))
