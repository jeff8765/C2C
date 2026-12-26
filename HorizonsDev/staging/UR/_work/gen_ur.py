# -*- coding: utf-8 -*-
"""Generator for batch UR of round 11 "Grandeur": ships and aircraft of all ages (32 units).

Method of batches UA / MB / MC: every unit is a deep copy of a LIVE UnitInfo (the plan's `clone`, as the game merges
it - livexml_ur.py) with a short list of edits; every art define is a deep copy of the live art define of the plan's
`art_donor` (mesh group 0) with a new Type, Button and fScale (a re-scale; PRIMER 4.4).  Upgrade edges INTO the new
units from live units are sparse merge entries in zDepend_Horizons_UR_CIV4UnitInfos.xml (Type + UnitUpgrades +
FormationType DEFAULT + any CivilizationNames / ExtraHoverText / iAttackCombatModifier / iDefenseCombatModifier the
live unit has, verbatim - PRIMER 4.0).

ONE table (the SPEC blocks below + TEXT + ART_REQ) holds every name, number and text.  Re-run after any edit:
    python gen_ur.py
Technologies are resolved at RUN time (DECISIONS_R11 7.2): a slot with `prefer` takes that round-11 technology only
if content\\r11\\TECH_PLAN_R11.tsv holds it (round 11) AND its column lies strictly between the columns of the unit's
upgrade neighbours; otherwise the live technology of the plan.  Costs are the plan's numbers (gap fillers between
their line neighbours, UNITS_BRIEF_NOTES_R11 3); the generator prints the live median cost of generic units of the
same domain within two columns of the technology for comparison (guide 4.2: "units: the column's median unit cost").

Writes: Modules/Horizons/Horizons_UR_CIV4UnitInfos.xml, Horizons_UR_CIV4ArtDefines_Unit.xml,
zDepend_Horizons_UR_CIV4UnitInfos.xml, XML/GameText/Modules/Horizons/Horizons_UR_CIV4GameText.xml, art_UR.tsv,
_work/units_UR.tsv (summary read by verify_ur.py / role_scan_ur.py)."""
import copy, csv, io, os, re, statistics, sys
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
UR = os.path.abspath(os.path.join(HERE, '..'))
HZ = os.path.abspath(os.path.join(UR, '..', '..'))
MOD = os.path.dirname(HZ)
R11 = os.path.join(HZ, 'content', 'r11')
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(R11, 'units', '_work'))
from livexml_ur import load, child, ln, strip_ns  # noqa: E402
import common as PL  # noqa: E402  (planner's live_units.pkl: tech columns, unit columns, generic test)
import cols_ur as C  # noqa: E402  (one grid: round-11 columns)

UNITS, ARTS, ORIGIN = load()
TCOL = dict((t, r['col']) for t, r in PL.T.items() if r['live'])
PLAN11 = C.PLAN11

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
    return [leaf(x, 'UnitAIType') for x in c] if c is not None else []


def add_ais(el, *ais):
    have = ais_of(el)
    put(el, 'UnitAIs', unit_ais(*(have + [a for a in ais if a not in have])))


def heal_block(pairs):
    return X('<HealUnitCombatTypes>%s</HealUnitCombatTypes>' % ''.join(
        '<HealUnitCombatType><UnitCombatType>%s</UnitCombatType><iHeal>%d</iHeal><iAdjacentHeal>%d</iAdjacentHeal></HealUnitCombatType>'
        % p for p in pairs))


def free_promos(*promos):
    return X('<FreePromotions>%s</FreePromotions>' % ''.join(
        '<FreePromotion><PromotionType>%s</PromotionType><bFreePromotion>1</bFreePromotion></FreePromotion>' % p for p in promos))


def mesh_art(t):
    mg = child(UNITS[t], 'UnitMeshGroups')
    for g in mg:
        if ln(g) == 'UnitMeshGroup':
            return leaf(g, 'EarlyArtDefineTag')
    raise KeyError(t)


# ------------------------------------------------------------------ the plan rows
PLAN = dict((r['type'], r) for r in csv.DictReader(io.open(os.path.join(R11, 'units', 'UNITS_PLAN_R11.tsv'), encoding='utf-8'),
                                                     delimiter='\t') if r['batch'] == 'UR')
SPECS = []
LOG = []


def ucol(t):
    for d in SPECS:
        if d['type'] == t:
            return d['col']
    if t in PLAN:
        return C.newcol(PLAN[t]['tech'])
    return C.ucol_new(t)


MIN_WINDOW = 8   # DECISIONS_R11 10 (last ruling): trainable for at least 8 columns before all upgrade targets exist


def unit(t, strength, cost, moves=None, prefer=None, scale=1.1, comment='', tech=None, drop_from=()):
    """Common edits.  strength = iCombat (sea) or iAirCombat (air); cost = iCost.
    tech = reviewer's re-timing (a live technology in place of the plan's `tech`, 8-column rule);
    drop_from = plan `upgrades_from` sources whose merge edge the reviewer withdrew (8-column rule)."""
    p = PLAN[t]
    src = p['clone']
    u = strip_ns(copy.deepcopy(UNITS[src]))
    u.attrib.clear()
    frm = [x for x in p['upgrades_from'].split() if x != '-' and x not in drop_from]
    to = [x for x in p['upgrades_to'].split() if x != '-']
    tech = tech or p['tech']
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
    air = leaf(u, 'Domain') == 'DOMAIN_AIR'
    d['air'] = air
    old_s = int(leaf(u, 'iAirCombat' if air else 'iCombat') or 0)
    stag = 'iAirCombat' if air else 'iCombat'
    if strength or child(u, stag) is not None:
        put(u, stag, strength)
    put(u, 'iCost', cost)
    if moves is not None:
        put(u, 'iMoves', moves)
    pw = leaf(u, 'iPower')
    if pw and old_s > 1 and strength > 1:
        put(u, 'iPower', max(1, int(round(int(pw) * float(strength) / old_s))))
    return u


def resolve_techs():
    """DECISIONS_R11 7.2, then PrereqTech / TechTypes / ObsoleteTech of every unit."""
    for d in SPECS:
        if d['prefer'] and d['prefer'] in PLAN11:
            pc = PLAN11[d['prefer']]
            lo = max([ucol(x) for x in d['frm']] or [0])
            hi = min([ucol(x) for x in d['to']] or [999])
            hide = max([ucol(x) for x in d['to']] or [999])
            if lo < pc < hi and hide - pc >= MIN_WINDOW:
                d['tech'], d['col'] = d['prefer'], pc
                LOG.append('%s: preferred %s (x%d) adopted' % (d['type'], d['prefer'], pc))
            else:
                LOG.append('%s: preferred %s at x%d not strictly between x%d and x%d with a %d-column window - live %s kept'
                           % (d['type'], d['prefer'], pc, lo, hi, MIN_WINDOW, d['tech']))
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
            first = d['to'][0]
            ot = None
            for e in SPECS:
                if e['type'] == first:
                    ot = e['tech']
            put(u, 'ObsoleteTech', ot or PL.U[first]['_tech'])
        else:
            drop(u, 'ObsoleteTech')


# ================================================================== THE TABLE (32 units)
# --- UR01 Ancient x31 - Pentekonter (sea explorers: Outrigger x14 =[33]=> Longship x47)
u = unit('UNIT_HZ_PENTEKONTER', 4, 170, scale=1.25, comment='clone of UNIT_OUTRIGGER; plank-built galley, so the shipyard gate of the Longship')
put(u, 'PrereqAndBuildings', lst('PrereqAndBuildings', 'BuildingType', ['BUILDING_SHIPWRIGHT']))

# --- UR02 Classical x40 - Urinatores (sea workers: Workboat (Ancient) x22 =[25]=> Workboat (Middle Ages) x47)
u = unit('UNIT_HZ_URINATORES', 0, 170, prefer='TECH_HZ_ARTIFICIAL_HARBORS', scale=0.92, comment='clone of UNIT_WORKBOAT_CLASSIC')
put(u, 'iWorkRate', 175)

# --- UR03 Classical x38 - Wa'a Kaulua (Lapita culture line: Lapita Voyaging Canoe x22 =[32]=> Caravel x54)
u = unit('UNIT_HZ_WAA_KAULUA', 6, 230, moves=4, scale=1.2, comment='clone of UNIT_HZ_LAPITA_CANOE (keeps the Lapita culture gate); carries settlers')
put(u, 'iCargo', 2)
put(u, 'SpecialCargo', 'SPECIALUNIT_PEOPLE')
put(u, 'DomainCargo', 'DOMAIN_LAND')

# --- UR04 Medieval x47 - Wokou Raiders (pirates: Dragon Ship Pirate x35 =[22]=> Barbary Corsair x57)
u = unit('UNIT_HZ_WOKOU_RAIDERS', 11, 330, moves=3, scale=1.1, comment='clone of UNIT_DRAGON_SHIP_PIRATE')

# --- UR05 Renaissance x66 - Heavy Frigate (frigates: Frigate x59 =[16]=> Iron Frigate x75)
u = unit('UNIT_HZ_HEAVY_FRIGATE', 24, 520, scale=1.12, comment='clone of UNIT_FRIGATE')

# --- UR06 Industrial x72 - Screw Ship of the Line (Ship of the Line x62 =[17]=> Pre-Dreadnought x79)
u = unit('UNIT_HZ_SCREW_SHIP_OF_THE_LINE', 31, 800, moves=5, scale=1.06, comment='clone of UNIT_SHIP_OF_THE_LINE; coal and iron of the Pre-Dreadnought',
         tech='TECH_STEAM_POWER')   # review r11-rev-u2: Screw Propeller x80 left 7 columns before the Pre-Dreadnought x87
put(u, 'BonusType', 'BONUS_COAL')
put(u, 'PrereqBonuses', lst('PrereqBonuses', 'BonusType', ['BONUS_STEEL_WARES', 'BONUS_IRON_WARES']))

# --- UR07 Industrial x71 - Commerce Raider (raiders: Privateer x61 =[27]=> Assault Ship x88)
u = unit('UNIT_HZ_COMMERCE_RAIDER', 30, 650, moves=6, scale=0.92,
         comment='clone of UNIT_PRIVATEER (raider role, hidden nationality, civics), steam class and sub-combats of UNIT_IRONCLAD')
put(u, 'Combat', 'UNITCOMBAT_STEAM_SHIPS')
_sub = [(c.text or '').strip() for c in child(UNITS['UNIT_IRONCLAD'], 'SubCombatTypes') if ln(c)]
put(u, 'SubCombatTypes', lst('SubCombatTypes', 'SubCombatType', ['UNITCOMBAT_PIRATE'] + [s for s in _sub if s != 'UNITCOMBAT_PIRATE']))
put(u, 'BonusType', 'BONUS_COAL')
put(u, 'PrereqBonuses', lst('PrereqBonuses', 'BonusType', ['BONUS_IRON_WARES', 'BONUS_STEEL_WARES']))

# --- UR08 Industrial x77 - Bucket Dredger (sea workers: Workboat (Modern) x72 =[41]=> Constructor Ship x113)
u = unit('UNIT_HZ_BUCKET_DREDGER', 0, 650, prefer='TECH_HZ_STEAM_DREDGING', scale=1.15, comment='clone of UNIT_WORKBOAT_MODERN')
put(u, 'iWorkRate', 350)

# --- UR09 Atomic x90 - Destroyer Tender (naval support ends at Hospital Ship II x92)
u = unit('UNIT_HZ_DESTROYER_TENDER', 30, 1250,   # plan c1150: per hammer above the Fleet Replenishment Ship
         scale=1.1,
         comment='clone of UNIT_HOSPITAL_SHIP_2 as a REPAIR ship: heals ships only, no hospital gate, no disease control')
put(u, 'HealUnitCombatTypes', heal_block([('UNITCOMBAT_HEALS_AS_NAVAL', 20, 5)]))
drop(u, 'PrereqOrBuildings', 'PropertyManipulators')
put(u, 'UnitAIs', unit_ais('UNITAI_HEALER_SEA'))
put(u, 'SubCombatTypes', lst('SubCombatTypes', 'SubCombatType',
                             [(c.text or '').strip() for c in child(u, 'SubCombatTypes') if ln(c) and (c.text or '').strip() not in ('UNITCOMBAT_HEALS_PEOPLE', 'UNITCOMBAT_HEALTH_CARE')]))   # HEALTH_CARE = Medic / Disease Control lines (people healing; review r11-rev-u2)

# --- UR10 Information x106 - Fleet Replenishment Ship (line end)
u = unit('UNIT_HZ_FLEET_REPLENISHMENT_SHIP', 45, 1900, moves=6, scale=1.25,
         comment='clone of UNIT_HOSPITAL_SHIP_2 as a supply ship: heals ships only, no hospital gate, no disease control')
put(u, 'HealUnitCombatTypes', heal_block([('UNITCOMBAT_HEALS_AS_NAVAL', 25, 8)]))
put(u, 'iNumHealSupport', 8)
drop(u, 'PrereqOrBuildings', 'PropertyManipulators')
put(u, 'UnitAIs', unit_ais('UNITAI_HEALER_SEA'))
put(u, 'SubCombatTypes', lst('SubCombatTypes', 'SubCombatType',
                             [(c.text or '').strip() for c in child(u, 'SubCombatTypes') if ln(c) and (c.text or '').strip() not in ('UNITCOMBAT_HEALS_PEOPLE', 'UNITCOMBAT_HEALTH_CARE')]))   # HEALTH_CARE = Medic / Disease Control lines (people healing; review r11-rev-u2)

# --- UR11 Atomic x100 - Missile Boat (fast attack craft: Motor Torpedo Boat x88 / Torpedo Boat x74 => Stealth Destroyer x106)
u = unit('UNIT_HZ_MISSILE_BOAT', 60, 1500, moves=7, scale=1.1, comment='clone of UNIT_HZ_MOTOR_TORPEDO_BOAT')

# --- UR12 Atomic x97 - Oceanographic Research Ship (sea explorers end at Survey Ship x72)
u = unit('UNIT_HZ_OCEANOGRAPHIC_RESEARCH_SHIP', 20, 1200, scale=1.15, comment='clone of UNIT_HZ_SURVEY_SHIP, diesel class and oil fuel')
put(u, 'Combat', 'UNITCOMBAT_DIESEL_SHIPS')
put(u, 'BonusType', 'BONUS_STEEL_WARES')
put(u, 'PrereqBonuses', lst('PrereqBonuses', 'BonusType', ['BONUS_PETROLEUM_PRODUCTS']))

# --- UR13 Information x109 - Uncrewed Survey Vessel (line end)
u = unit('UNIT_HZ_UNCREWED_SURVEY_VESSEL', 30, 1800,   # plan c1700: per hammer above its source
         scale=0.7, comment='clone of UNIT_HZ_SURVEY_SHIP, diesel class and oil fuel')
put(u, 'Combat', 'UNITCOMBAT_DIESEL_SHIPS')
put(u, 'BonusType', 'BONUS_STEEL_WARES')
put(u, 'PrereqBonuses', lst('PrereqBonuses', 'BonusType', ['BONUS_PETROLEUM_PRODUCTS']))

# --- UR14 Atomic x95 - Platform Supply Vessel (sea workers, second step to Constructor Ship x113)
u = unit('UNIT_HZ_PLATFORM_SUPPLY_VESSEL', 0, 1100, moves=5, prefer='TECH_HZ_OFFSHORE_ENGINEERING', scale=1.25,
         comment='clone of UNIT_WORKBOAT_MODERN')
put(u, 'iWorkRate', 400)

# --- UR15 Atomic x101 - Landing Helicopter Dock (transports: Landing Ship Tank x92 =[32]=> Fusion Transport x124)
u = unit('UNIT_HZ_LANDING_HELICOPTER_DOCK', 55, 1700, moves=7, scale=1.15, comment='clone of UNIT_LANDING_SHIP')
put(u, 'iCargo', 10)

# --- UR16 Atomic x101 - Missile Battlecruiser (battleships: Modern Battleship x94 =[50]=> Fusion Battleship x144)
u = unit('UNIT_HZ_MISSILE_BATTLECRUISER', 95, 2100, moves=10, scale=1.1, comment='clone of UNIT_BATTLESHIP')
put(u, 'iInterceptionProbability', 15)

# --- UR17 Nanotech x125 - Railgun Battleship
u = unit('UNIT_HZ_RAILGUN_BATTLESHIP', 120, 4000, moves=10, scale=1.18, comment='clone of UNIT_BATTLESHIP')
put(u, 'iInterceptionProbability', 15)
put(u, 'iBombardRate', 30)

# --- UR18 Information x109 - Cruise Missile Submarine (Nuclear Submarine x100 / Stealth Submarine x106 => Fusion Submarine x128)
u = unit('UNIT_HZ_CRUISE_MISSILE_SUBMARINE', 115, 2500, moves=8, scale=1.1, comment='clone of UNIT_NUCLEAR_SUBMARINE')
put(u, 'iCargo', 6)

# --- UR19 Information x108 - Electromagnetic-Launch Carrier (Modern Carrier x98 =[42]=> Fusion Carrier x140)
u = unit('UNIT_HZ_EM_LAUNCH_CARRIER', 60, 2600, moves=7, scale=1.05, comment='clone of UNIT_NUCLEAR_CARRIER')
put(u, 'iCargo', 8)

# --- UR20 Nanotech x126 - Drone Carrier
u = unit('UNIT_HZ_DRONE_CARRIER', 68, 4200, moves=7, scale=0.95, comment='clone of UNIT_NUCLEAR_CARRIER')
put(u, 'iCargo', 9)

# --- UR21 Transhuman x141 - Directed-Energy Destroyer (destroyers end at Fusion Destroyer x124 / Unmanned Destroyer x120)
u = unit('UNIT_HZ_DIRECTED_ENERGY_DESTROYER', 140, 6000, scale=1.1,
         comment='clone of UNIT_FF_DESTROYER_I; missile-carrier role of the Unmanned Destroyer (role union)')
put(u, 'iInterceptionProbability', 40)
add_ais(u, 'UNITAI_MISSILE_CARRIER_SEA')

# --- UR22 Transhuman x140 - Mobile Offshore Base (transports end at Fusion Transport x124)
u = unit('UNIT_HZ_MOBILE_OFFSHORE_BASE', 80, 6500, moves=7, scale=1.4, comment='clone of UNIT_FUSION_TRANSPORT')
put(u, 'iCargo', 16)

# --- UR23 Transhuman x142 - Abyssal Submarine (submarines end at Fusion Submarine x128)
u = unit('UNIT_HZ_ABYSSAL_SUBMARINE', 150, 6500, scale=0.85, comment='clone of UNIT_FUSION_SUBMARINE')

# --- UR24 Information x116 - Loyal Wingman (Stealth Fighter x106 / Stealth Interceptor x110 => Hypersonic Fighter x125)
u = unit('UNIT_HZ_LOYAL_WINGMAN', 125, 2600, scale=0.85,
         comment='clone of UNIT_MODERN_FIGHTER; attack role and interception of the Stealth Interceptor (role union)')
put(u, 'iInterceptionProbability', 70)
put(u, 'iAirRange', 18)
add_ais(u, 'UNITAI_ATTACK_AIR')

# --- UR25 Information x116 - Long-Range Strike Bomber (Stealth Bomber x108 =[25]=> Orbital Bomber x133)
u = unit('UNIT_HZ_LONG_RANGE_STRIKE_BOMBER', 110, 3300,   # plan c3000: per hammer above both neighbours
         scale=1.1, comment='clone of UNIT_STEALTH_BOMBER')
put(u, 'iAirRange', 34)
put(u, 'iBombRate', 32)

# --- UR26 Information x119 - Unmanned Combat Aircraft (Drone Tactical Bomber x108, no upgrade => Boost-Glide Bomber x142)
u = unit('UNIT_HZ_COMBAT_DRONE', 100, 2800, scale=1.1, comment='clone of UNIT_UAV')
put(u, 'iAirRange', 18)
put(u, 'iBombRate', 25)

# --- UR27 Information x114 - High-Altitude Pseudo-Satellite (air recon ends at Recon Drone x108)
u = unit('UNIT_HZ_HIGH_ALTITUDE_PSEUDO_SATELLITE', 1, 2000, scale=1.3, comment='clone of UNIT_DRONE; solar-electric, so no fuel gate',
         tech='TECH_AUTONOMOUS_VEHICLES')   # review r11-rev-u2: on Grid Storage x129 the Recon Drone x123 (a line end today) kept 6 columns
put(u, 'iAirRange', 60)
drop(u, 'PrereqBonuses')
drop(u, 'FreePromotions')   # install r11d (decision 31): the engine never gives aircraft the free SENTRY promotions

# --- UR28 Nanotech x125 - Scramjet Reconnaissance Drone (line end)
u = unit('UNIT_HZ_SCRAMJET_RECON_DRONE', 1, 3200, scale=0.9, comment='clone of UNIT_SR71')
put(u, 'iAirRange', 70)
drop(u, 'FreePromotions')   # install r11d (decision 31): was SENTRY 1-3; the engine never gives aircraft free SENTRY

# --- UR29 Information x106 - Cruise Missile (Guided Missile x100 =[19]=> Precision Attack Missile x119)
u = unit('UNIT_HZ_CRUISE_MISSILE', 65, 2400, scale=0.95, comment='clone of UNIT_GUIDED_MISSILE')
put(u, 'iAirRange', 5)
put(u, 'iBombRate', 24)

# --- UR30 Nanotech x125 - Hypersonic Glide Missile (missiles end at Precision Attack Missile x119)
u = unit('UNIT_HZ_HYPERSONIC_GLIDE_MISSILE', 100, 3800, scale=1.1, comment='clone of UNIT_PRECISION_ATTACK_MISSILE',
         drop_from=('UNIT_PRECISION_ATTACK_MISSILE',))   # review r11-rev-u2: the live PAM x134 would be hidden at x140 (6 columns); it stays a line end
put(u, 'iAirRange', 8)
put(u, 'iBombRate', 40)

# --- UR31 Stellar x151 - Transatmospheric Strike Craft (bombers end at Boost-Glide Bomber x142)
u = unit('UNIT_HZ_TRANSATMOSPHERIC_STRIKE_CRAFT', 220, 9000, scale=1.15, comment='clone of UNIT_HZ_BOOST_GLIDE_BOMBER')
put(u, 'iAirRange', 100)
put(u, 'iBombRate', 45)

# --- UR32 Information x106 - Offshore Patrol Vessel (Coast Guard Cutter x88 has no upgrade)
u = unit('UNIT_HZ_OFFSHORE_PATROL_VESSEL', 60, 1700,   # plan c1500: per hammer above the Cutter and the Stealth Destroyer
         moves=7, scale=1.1, comment='clone of UNIT_CG_CUTTER')

resolve_techs()

# review r11-rev-u2: batch WN (staging\WN\notes_WN.md, "Request to other batches' reviewers") gives its two sea builds to
# every live carrier of BUILD_HZ_FISH_WEIR by merge; the three UR work boats are full copies and get them here.
WN_SEA_BUILDS = ['BUILD_HZ_BREAKWATER', 'BUILD_HZ_HYDROPHONE_ARRAY']
for d in SPECS:
    bl = child(d['el'], 'Builds')
    if bl is not None and 'BUILD_HZ_FISH_WEIR' in [(c.text or '').strip() for c in bl]:
        have = set((c.text or '').strip() for c in bl)
        for b in WN_SEA_BUILDS:
            if b not in have:
                etree.SubElement(bl, 'BuildType').text = b
        LOG.append('%s: WN sea builds added' % d['type'])


# ------------------------------------------------------------------ text (name, Civilopedia); no Help: no unit has an Action
TEXT = {
 'UNIT_HZ_PENTEKONTER': ("Pentekonter",
  "The pentekonter was the long-distance ship and warship of the early Greek world: a long, narrow open galley rowed by fifty men, twenty-five to a side, with a square sail for a following wind. Herodotus wrote that the Phocaeans of Ionia were the first Greeks to make long sea voyages, opening up the Adriatic, Etruria, Iberia and Tartessus, and that they sailed not in round merchant ships but in pentekonters. In the battle off Alalia in Corsica, fought around 540 BC, sixty Phocaean pentekonters by his account met a combined Carthaginian and Etruscan fleet of 120 ships and won at the cost of forty ships. The account of the voyage of Hanno of Carthage down the Atlantic coast of Africa, preserved in Greek, says that he set out with sixty pentekonters carrying colonists. From the sixth century BC the larger trireme took its place in the battle line."),
 'UNIT_HZ_URINATORES': ("Urinatores",
  "Urinatores were the professional divers of the Roman world. Working on a held breath, they salvaged cargo from wrecks, cleared harbour channels, recovered anchors and inspected the footings of moles and piers below the water. Divers were valued long before Rome: Herodotus tells of Scyllias of Scione, the best diver of his day, who deserted from the Persian fleet to the Greeks in 480 BC, and Thucydides describes divers sawing off the stakes that the Syracusans had driven into the bed of their harbour in 413 BC. In imperial Italy the divers formed guilds. At Ostia, the port of Rome, an honorary inscription of AD 150 or 151, in the reign of Antoninus Pius, was set up at its own expense by the corpus urinatorum Ostiensium, the guild of the divers of Ostia. Their work grew with the great harbours built of concrete that set under water."),
 'UNIT_HZ_WAA_KAULUA': ("Wa'a Kaulua",
  "A wa'a kaulua is a Hawaiian double-hulled canoe: two hulls joined by crossbeams that carry a deck, driven by crab-claw sails and steered with a long paddle. Canoes of this kind, known across Polynesia, carried the voyagers who settled the remote islands of the eastern Pacific, among them Hawaii and Aotearoa New Zealand, which were reached in the last great phase of the migrations between about AD 1000 and 1300. They carried families with pigs, dogs and chickens and the plants the settlers needed, such as taro, breadfruit and sweet potato, and they were navigated without instruments, by the stars, the ocean swells and the flight of birds. In 1976 the replica voyaging canoe Hokule'a sailed from Hawaii to Tahiti, guided by the Micronesian navigator Mau Piailug, and showed that such voyages could be made by design."),
 'UNIT_HZ_WOKOU_RAIDERS': ("Wokou Raiders",
  "Wokou, Japanese pirates in Chinese (waegu in Korean, wako in Japanese), raided the coasts of Korea and China from the thirteenth century to the sixteenth. The early raiders came mostly from the islands of western Japan and struck Goryeo Korea hardest in the fourteenth century, carrying off grain and captives. The great raids of the Jiajing reign in Ming China, which grew serious in the 1540s and peaked in 1555, were different: most of the raiders were Chinese smugglers and merchants, joined by Japanese and Portuguese, who traded and plundered in defiance of the Ming ban on private sea trade. The general Qi Jiguang trained new armies that broke the pirate bands in Zhejiang and then, in 1562 and 1563, in Fujian. In 1567 the court allowed private overseas trade from the Fujian port of Yuegang, and the raids subsided."),
 'UNIT_HZ_HEAVY_FRIGATE': ("Heavy Frigate",
  "At the end of the eighteenth century a frigate was a fast cruiser with a single covered gun deck, too small for the line of battle but strong enough to fight alone. The United States, which could not afford a battle fleet, ordered six frigates under the Naval Act of 1794, three of them rated at 44 guns and larger, more strongly built and more heavily armed than the frigates of other navies. The three largest, designed by Joshua Humphreys, included USS Constitution, launched at Boston on 21 October 1797. With a hull of live oak and long 24-pounder guns she could outfight any frigate and outsail any ship of the line. On 19 August 1812 she defeated the British frigate Guerriere, and because enemy shot seemed to rebound from her sides she was nicknamed Old Ironsides. She is still in commission."),
 'UNIT_HZ_SCREW_SHIP_OF_THE_LINE': ("Screw Ship of the Line",
  "Steam reached the battle fleet in the 1850s, in wooden two-deckers with an engine and a screw propeller below the waterline, where paddle wheels would have been shot away. The French Napoleon, designed by Henri Dupuy de Lome and launched in 1850, was the first ship of the line built from the outset for steam and could make more than 12 knots without sail; the first British one, HMS Agamemnon, followed in 1852. Both navies also cut older sailing ships in two and lengthened them to take engines. In the Crimean War of 1853 to 1856 screw ships of the line served in the Black Sea and the Baltic, and at the bombardment of Sevastopol in October 1854 steamers were lashed alongside sailing ships to move them into position. Within a decade the armoured Gloire of 1859 and HMS Warrior of 1860 had made them obsolete."),
 'UNIT_HZ_COMMERCE_RAIDER': ("Commerce Raider",
  "A commerce raider is a warship sent to destroy an enemy's merchant shipping rather than to fight its fleet, the war on trade that the French called the guerre de course. Steam gave raiders the speed to choose their prey. The Confederate cruiser CSS Alabama, built at Birkenhead in England and commissioned off the Azores in August 1862, cruised the Atlantic, the Indian Ocean and the East Indies under Raphael Semmes and took about 65 Union merchant ships, most of which she burned, until USS Kearsarge sank her off Cherbourg on 19 June 1864; after an international arbitration in 1872 Britain paid the United States damages for her career. In 1914 the German light cruiser Emden sank or captured more than twenty Allied merchant ships in the Indian Ocean and raided Penang before HMAS Sydney destroyed her at the Cocos Islands on 9 November."),
 'UNIT_HZ_BUCKET_DREDGER': ("Bucket Dredger",
  "A bucket dredger digs with an endless chain of steel buckets running round a long ladder that is lowered to the bottom; the buckets scoop up mud, sand and gravel and tip it into chutes or into barges moored alongside. Steam made such machines powerful enough to cut ship canals and deepen whole harbours. On the Suez Canal, after forced labour was abolished in 1864, the contractors Paul Borel and Alexandre Lavalley finished the excavation with steam dredgers of their own design. As dredging proved cheaper than digging in the dry, ground was flooded so that the machines could work wherever possible, and long iron chutes carried the spoil to the banks. The canal opened on 17 November 1869. Dredgers of the same kind deepened rivers such as the Clyde, which made Glasgow a seaport, and kept the channels of the great industrial ports open."),
 'UNIT_HZ_DESTROYER_TENDER': ("Destroyer Tender",
  "Destroyers were too small to carry the workshops and stores they needed, so navies gave them mother ships: tenders with machine shops, foundries, spare parts, torpedo stores and quarters for repair crews, which kept a flotilla at sea far from a dockyard. When the United States entered the First World War, the tender USS Melville sailed to Queenstown in Ireland, arriving in May 1917, to support the American destroyers hunting submarines in the western approaches. Larger tenders such as USS Dixie, commissioned in 1940, followed the fleet across the Pacific in the Second World War, repairing battle damage at forward anchorages, and served again off Korea and Vietnam. As repairs moved to shore bases and to the ships' own crews, the last American destroyer tenders were withdrawn in the 1990s."),
 'UNIT_HZ_FLEET_REPLENISHMENT_SHIP': ("Fleet Replenishment Ship",
  "Underway replenishment lets warships take on fuel, ammunition and stores from a supply ship steaming alongside, joined by hoses and cable rigs, without returning to port. The United States Navy learned it on a large scale in the Pacific war, when a fleet train of oilers, ammunition ships and store ships followed the carrier task forces across the ocean. The fast combat support ship USS Sacramento, commissioned in 1964, combined all three roles in one hull fast enough to keep up with a carrier group, and the four ships of the Supply class, the first of which entered service in 1994, followed the same pattern. Replenishment ships became a measure of a navy's reach: a fleet without them can only operate near its own coasts."),
 'UNIT_HZ_MISSILE_BOAT': ("Missile Boat",
  "Small boats armed with guided missiles gave coastal navies a weapon that could sink much larger ships. The Soviet Union fitted the hull of a motor torpedo boat with two launchers for the P-15 anti-ship missile, known in the West as the Styx, and built more than a hundred of these Komar-class boats from the late 1950s, many of them for other navies. On 21 October 1967 Egyptian Komar boats firing from inside the harbour of Port Said sank the Israeli destroyer Eilat, the first ship sunk by missiles launched from another ship. Navies everywhere began to build missile boats and the defences against them, and in October 1973, off Latakia, Israeli and Syrian missile boats fought the first battle between ships armed with anti-ship missiles."),
 'UNIT_HZ_OCEANOGRAPHIC_RESEARCH_SHIP': ("Oceanographic Research Ship",
  "After the Second World War the deep ocean became a field of science, explored by ships built or refitted as floating laboratories with winches, coring gear, echo sounders and magnetometers. The drilling ship Glomar Challenger, launched in 1968 for the Deep Sea Drilling Project, could hold her position over water several kilometres deep and drill into the sea floor below. On her third voyage, in the South Atlantic at the end of 1968, cores drilled on either side of the Mid-Atlantic Ridge showed that the sediments resting on the ocean crust grow older with distance from the ridge, strong evidence that the sea floor spreads outward from the ridges as the theory of plate tectonics proposed. Over fifteen years she drilled at hundreds of sites in every ocean before she was retired in 1983."),
 'UNIT_HZ_UNCREWED_SURVEY_VESSEL': ("Uncrewed Survey Vessel",
  "When the twenty-first century began, only a small fraction of the ocean floor had been mapped in detail; most of it was known from satellite measurements of the height of the sea surface, which show only features several kilometres across. Mapping the rest by crewed ships would take centuries of ship time, so survey work turned to uncrewed vessels. Autonomous underwater vehicles follow programmed tracks close to the bottom with sonar and cameras, and uncrewed surface vessels carry multibeam echo sounders across open ocean for weeks, steered by operators ashore or by their own software. In 2017 the international Seabed 2030 project set out to combine every available survey into a complete map of the ocean floor by 2030, and uncrewed vessels became one of its main tools."),
 'UNIT_HZ_PLATFORM_SUPPLY_VESSEL': ("Platform Supply Vessel",
  "Offshore oil platforms depend on a steady stream of supply boats bringing drilling mud, cement, fuel, fresh water, pipe and food, and taking back waste and equipment. The type was born in the Gulf of Mexico, where the first rigs were supplied by war-surplus landing craft, fishing boats and shrimp trawlers. In the mid-1950s the engineer Alden Laborde designed the Ebb Tide, generally counted as the first vessel built for the work, with her bridge forward and a long, low, open cargo deck aft, the layout that platform supply vessels still follow. When oil was found under the North Sea, at Ekofisk in 1969 and at Forties in 1970, larger and tougher supply vessels were built for its storms, and later ones held their position beside a platform with computer-controlled thrusters."),
 'UNIT_HZ_LANDING_HELICOPTER_DOCK': ("Landing Helicopter Dock",
  "Amphibious warfare after the Second World War needed ships that could put troops ashore both by air and by sea. The American Tarawa class, whose lead ship was commissioned in 1976, combined in one hull a full-length flight deck for helicopters, a hangar, and a floodable well deck in the stern from which landing craft sailed out loaded with troops and vehicles. The Wasp class that followed from 1989, the first ships designated landing helicopter docks, could also operate vertical-landing jets and air-cushion landing craft able to cross the beach itself. Carrying close to two thousand marines, such ships became the core of amphibious groups, and several other navies built their own versions from the 1990s on."),
 'UNIT_HZ_MISSILE_BATTLECRUISER': ("Missile Battlecruiser",
  "The Soviet Project 1144 ships, the Kirov class, were the largest surface warships other than aircraft carriers built anywhere after the Second World War. The lead ship, Kirov, entered service at the end of 1980: nuclear powered, about 250 metres long and displacing some 25,000 tonnes fully loaded, with twenty long-range P-700 anti-ship missiles in launch tubes below the forward deck and vertical launchers for surface-to-air missiles. Western navies, which had no comparable ship, called them battlecruisers. Four were built between 1974 and 1998. The United States answered in the 1980s by bringing its four Iowa-class battleships back into service, armed with cruise missiles alongside their old guns."),
 'UNIT_HZ_RAILGUN_BATTLESHIP': ("Railgun Battleship",
  "A railgun fires a projectile with electricity alone: a huge current flows up one rail, through a conducting armature and back down the other, and the magnetic field it creates drives the armature and its shot along the barrel at several times the speed of sound, with no propellant to store aboard. Naval interest grew once ships could generate electric power on a large scale. On 10 December 2010 a test gun of the United States Navy at Dahlgren, Virginia, fired a shot with a muzzle energy of 33 megajoules, a world record, and the destroyer Zumwalt, commissioned in 2016, was built with an integrated electric plant suited to such weapons. Wear on the rails and the power needed for a high rate of fire were never fully mastered, and the programme was shelved in 2021. A railgun battleship is the warship that would follow once they were."),
 'UNIT_HZ_CRUISE_MISSILE_SUBMARINE': ("Cruise Missile Submarine",
  "Submarines armed with cruise missiles go back to the 1950s, when American boats carried the Regulus missile and Soviet ones were built to fire long-range missiles at ships and coasts. The type returned in a new form when the United States converted four Ohio-class ballistic-missile submarines between 2002 and 2008. Twenty-two of each boat's twenty-four missile tubes were refitted to hold seven Tomahawk cruise missiles each, 154 in all, and the other two became lockout chambers for divers, with room aboard for about sixty-six special forces troops. The first converted boat, USS Ohio, returned to service in 2006. Quiet, nuclear powered and able to launch a heavy strike without coming near the target, such submarines were among the most powerful conventional warships of their time."),
 'UNIT_HZ_EM_LAUNCH_CARRIER': ("Electromagnetic-Launch Carrier",
  "Aircraft carriers launched their aircraft with steam catapults from the 1950s, drawing steam from the ship's boilers or reactors. An electromagnetic aircraft launch system replaces the steam piston with a linear induction motor, an electric motor unrolled flat along the deck, which accelerates the shuttle smoothly and can be tuned for anything from a light drone to a heavy strike aircraft, with less strain on the airframes. The American carrier USS Gerald R. Ford, commissioned on 22 July 2017, was the first ship built with it, together with electric arresting gear for landings; the Chinese carrier Fujian, launched in 2022, also uses electromagnetic catapults. Reliability problems delayed the first deployment of the Ford, but the method freed carrier design from steam."),
 'UNIT_HZ_DRONE_CARRIER': ("Drone Carrier",
  "Carriers were built for crewed aircraft, but unmanned aircraft need no rest for their pilots, no ejection seats and less deck space, and they can be lost without loss of life. On 14 May 2013 the experimental X-47B became the first unmanned aircraft catapulted from an aircraft carrier, USS George H. W. Bush, and on 10 July it made the first unmanned arrested landing on her deck. In the 2020s several navies began to design ships around drones: amphibious ships and converted merchant hulls were fitted to launch and recover unmanned aircraft, and designs for purpose-built drone carriers were drawn up. A drone carrier carries the idea to a fleet carrier whose air wing is mostly unmanned, controlled from the ship and able to fight in numbers."),
 'UNIT_HZ_DIRECTED_ENERGY_DESTROYER': ("Directed-Energy Destroyer",
  "Directed-energy weapons attack with a beam of light or microwaves instead of a shell or a missile. A ship's laser can engage small boats, drones and incoming missiles for the cost of the fuel its generators burn, and its magazine never runs dry while the ship has power. The United States Navy installed the Laser Weapon System, of about 30 kilowatts, on the amphibious transport dock USS Ponce in 2014, the first such weapon deployed on a warship, and in 2022 the destroyer USS Preble received the 60-kilowatt HELIOS laser. Beams are weakened by rain, haze and spray, and a laser must hold its spot on a target for seconds, so these ships still carried guns and missiles. A directed-energy destroyer is the step beyond, built around lasers powerful enough to defend a fleet against missiles."),
 'UNIT_HZ_MOBILE_OFFSHORE_BASE': ("Mobile Offshore Base",
  "A mobile offshore base is a floating airfield and supply depot that can be moved to wherever it is needed, so that forces need no permission to use a foreign port or runway. In the 1990s the United States Office of Naval Research studied designs built from several semi-submersible modules, each a few hundred metres long, which would sail separately and join at sea into a deck up to about 2 kilometres long, enough for conventional cargo aircraft to land. Japan tested the idea on a smaller scale in 1999 and 2000, landing aircraft on a floating runway a kilometre long moored in Tokyo Bay. The cost of a structure larger than any ship ever built kept the base on paper; it belongs to an age that builds megastructures at sea."),
 'UNIT_HZ_ABYSSAL_SUBMARINE': ("Abyssal Submarine",
  "The deepest point of the ocean, the Challenger Deep in the Mariana Trench, lies nearly 11 kilometres down, where the pressure is more than a thousand times that at the surface. On 23 January 1960 Jacques Piccard and Don Walsh reached its floor in the bathyscaphe Trieste, a float filled with petrol above a small steel sphere, and stayed about twenty minutes. Later crewed submersibles were built to go there again and again: the Chinese Fendouzhe, with a titanium-alloy sphere for a crew of three, reached 10,909 metres on 10 November 2020. An abyssal submarine carries the same full-ocean-depth engineering into a warship able to cruise and fight at any depth, beyond the reach of weapons built for the upper ocean."),
 'UNIT_HZ_LOYAL_WINGMAN': ("Loyal Wingman",
  "A loyal wingman is an unmanned combat aircraft that flies alongside a crewed fighter under the direction of its pilot, extending its sensors and weapons and taking risks that a crewed aircraft should not. Such aircraft are designed to be cheap enough to lose in numbers. An American demonstrator, the XQ-58A Valkyrie, first flew in March 2019, and an Australian design, later designated MQ-28 Ghost Bat, first flew in February 2021. In the 2020s several air forces began programmes for collaborative combat aircraft of this kind, with software flying the aircraft while a human keeps the decision to use force. The type marks the beginning of air combat in which a pilot commands a small formation rather than a single machine."),
 'UNIT_HZ_LONG_RANGE_STRIKE_BOMBER': ("Long-Range Strike Bomber",
  "The stealth bombers of the 1990s were few and costly: only twenty-one B-2s were built. The United States Air Force began its Long Range Strike Bomber programme to field a successor in larger numbers, a smaller flying wing able to penetrate modern air defences and to carry conventional or nuclear weapons over intercontinental ranges. The contract was awarded in 2015, the aircraft was designated B-21 and named Raider after the Doolittle raiders of 1942, and the first one flew on 10 November 2023. Built around an open computer architecture so that its electronics can be renewed, and designed to be able to fly with or without a crew, it carries the strategic bomber into the age of networked warfare."),
 'UNIT_HZ_COMBAT_DRONE': ("Unmanned Combat Aircraft",
  "Unmanned combat aircraft grew from reconnaissance drones once guidance, datalinks and stealth could be combined in a jet without a cockpit. The American X-45A demonstrator first flew on 22 May 2002 and in 2004 dropped a guided bomb on a target; its larger successor, the X-47B, flew in 2011 and later operated from an aircraft carrier, and a European demonstrator, nEUROn, flew in 2012. Unlike propeller-driven drones that loiter over a battlefield, these were tailless flying wings meant to strike defended targets at high subsonic speed, often in company with crewed aircraft. They are flown by operators on the ground or fly their programmed mission themselves, with a human approving each attack."),
 'UNIT_HZ_HIGH_ALTITUDE_PSEUDO_SATELLITE': ("High-Altitude Pseudo-Satellite",
  "A high-altitude pseudo-satellite is an uncrewed aircraft that flies in the stratosphere, above the weather and the airliners, for weeks or months at a time, doing work otherwise left to satellites: watching the ground, relaying communications and measuring the atmosphere. Most are solar-electric aircraft with very long, light wings, which charge batteries by day to fly through the night. The Helios prototype of the United States space agency NASA, a flying wing of about 75 metres span, climbed to 96,863 feet, about 29.5 kilometres, on 13 August 2001, a record for a winged aircraft in sustained level flight, before it broke up in turbulence in 2003. In 2022 a British-designed solar aircraft stayed aloft for more than 64 days in a test for the United States Army, and in 2025 another flight lasted 67 days."),
 'UNIT_HZ_SCRAMJET_RECON_DRONE': ("Scramjet Reconnaissance Drone",
  "A scramjet, a supersonic-combustion ramjet, burns its fuel in air that passes through the engine faster than sound, which makes flight at more than five times the speed of sound possible within the atmosphere. The uncrewed X-43A reached nearly ten times the speed of sound on 16 November 2004, and the X-51A Waverider flew for about three and a half minutes under scramjet power in 2013. In the same year a successor to the SR-71 reconnaissance aircraft, the SR-72, was proposed: an uncrewed aircraft to reach six times the speed of sound with a combined turbine and scramjet engine. At such speed a reconnaissance aircraft could cross a continent in under an hour and outrun any interceptor. A scramjet reconnaissance drone puts that proposal into service."),
 'UNIT_HZ_CRUISE_MISSILE': ("Cruise Missile",
  "A cruise missile is an uncrewed, self-guided aircraft that carries a warhead to its target; the first in service was the German V-1 of 1944. Modern ones fly low over sea and land at the speed of an airliner, steering by comparing the ground below with stored terrain maps, by satellite navigation, and at the end of the flight by matching a camera image of the target area. The American Tomahawk entered service in 1983 and was first used in war in January 1991, when ships and submarines fired 288 of them in the Gulf War; satellite navigation was added in a version of 1993. Launched from ships, submarines, aircraft and trucks, long-range cruise missiles let a fleet strike targets hundreds of kilometres inland without risking aircrews."),
 'UNIT_HZ_HYPERSONIC_GLIDE_MISSILE': ("Hypersonic Glide Missile",
  "A hypersonic glide vehicle is carried to the edge of space by a rocket booster and released to glide back through the upper atmosphere at more than five times the speed of sound, steering as it goes. Unlike a ballistic warhead it follows no predictable arc, and it flies too low for many early-warning radars to see it until late. The American HTV-2 test vehicle flew twice, in April 2010 and August 2011; both flights reached hypersonic speed and were lost after a few minutes, but they returned data on materials and control at extreme temperatures. Russia announced that its Avangard glide vehicle had entered service in December 2019, and China displayed the DF-17 missile with a glide vehicle in the same year. Defences against such weapons remained a problem without an easy answer."),
 'UNIT_HZ_TRANSATMOSPHERIC_STRIKE_CRAFT': ("Transatmospheric Strike Craft",
  "A transatmospheric vehicle is an aircraft that flies through the atmosphere on air-breathing engines and climbs on into orbit. In his State of the Union address of 1986 President Ronald Reagan called for a new Orient Express, and the United States began the National Aero-Space Plane, the X-30, a single-stage-to-orbit craft to be powered by scramjets; it proved beyond the materials and engines of its time and was cancelled in 1993 before any aircraft flew. In Britain, engineers who had worked on the HOTOL spaceplane of the 1980s developed SABRE, a hybrid engine that breathes air at low speed and switches to rocket mode high in the atmosphere, and in 1993 revealed their design for a single-stage spaceplane, Skylon. A transatmospheric strike craft is the military form of the idea: a craft that can reach any point on Earth from a runway within an hour."),
 'UNIT_HZ_OFFSHORE_PATROL_VESSEL': ("Offshore Patrol Vessel",
  "Offshore patrol vessels are modest, long-endurance warships built to police a nation's waters rather than to fight a fleet, and their numbers grew with the new law of the sea. The United Nations Convention on the Law of the Sea, signed at Montego Bay in Jamaica on 10 December 1982 and in force from 1994, gave coastal states exclusive economic zones reaching 200 nautical miles from shore, with rights over the fish, oil and minerals within them. A small country might now hold a sea area many times larger than its land and needed ships to patrol it: to inspect fishing vessels, stop smuggling, guard offshore platforms and rescue crews in distress. The Cod Wars between Iceland and Britain, fought by coast guard vessels and frigates between 1958 and 1976, had shown how hard such waters are to keep."),
}

# ------------------------------------------------------------------ art requests (one icon each; the painter never reads the pedia)
ART_REQ = {
 'UNIT_HZ_PENTEKONTER': "A long, low open Greek galley with a single row of twenty-five oars along its side, a square sail with a bronze ram at the bow, painted eyes on the prow, on a deep blue Aegean sea. Black hull, red and ochre trim.",
 'UNIT_HZ_URINATORES': "A Roman diver in a loincloth swimming down through clear green water with a rope round his waist, toward an amphora lying on the sea bed beside a stone harbour wall; a small boat's hull above. Sea green, sand and terracotta.",
 'UNIT_HZ_WAA_KAULUA': "A Polynesian double-hulled voyaging canoe seen three-quarters, two dark wooden hulls joined by a deck with a small hut, two red crab-claw sails, open blue Pacific and a starry dusk sky. Deep blue, dark wood and red.",
 'UNIT_HZ_WOKOU_RAIDERS': "A sixteenth-century East Asian junk with ribbed brown batten sails and a high stern, armed men on deck, smoke rising from a burning coastal village behind it. Brown sails, grey-green sea, orange smoke.",
 'UNIT_HZ_HEAVY_FRIGATE': "A big three-masted frigate under full white sail, one long row of open gunports along a black hull with a white stripe, heeling in a fresh breeze. Black and white hull, white canvas, blue sea.",
 'UNIT_HZ_SCREW_SHIP_OF_THE_LINE': "A wooden two-decker warship with two rows of gunports and three masts with furled sails, a single black funnel between the masts trailing dark smoke. Black and white hull, grey smoke, grey-blue sea.",
 'UNIT_HZ_COMMERCE_RAIDER': "A sleek black steam sloop with three masts and one raked funnel, a burning merchant sailing ship on the horizon behind it. Black hull, orange fire glow, dusky sea.",
 'UNIT_HZ_BUCKET_DREDGER': "A flat steam dredger with a tall slanted ladder carrying an endless chain of iron buckets dipping into brown water, a smoking funnel and a barge alongside full of mud. Rust red, black iron, muddy brown water.",
 'UNIT_HZ_DESTROYER_TENDER': "A large grey workshop ship with cranes and many deck houses, two slim grey destroyers moored alongside it, welding sparks on deck. Navy grey, white sparks, calm harbour water.",
 'UNIT_HZ_FLEET_REPLENISHMENT_SHIP': "A large grey supply ship steaming side by side with a warship, black fuel hoses slung between them on high cable rigs. Navy grey, black hoses, white bow waves.",
 'UNIT_HZ_MISSILE_BOAT': "A small fast grey patrol boat with two large missile launch boxes on its deck, one missile leaving on a white smoke trail. Grey hull, white spray and smoke, sea green.",
 'UNIT_HZ_OCEANOGRAPHIC_RESEARCH_SHIP': "A white research ship with a tall steel drilling derrick amidships, a long core sample being lifted onto the deck. White hull, steel grey derrick, deep ocean blue.",
 'UNIT_HZ_UNCREWED_SURVEY_VESSEL': "A small orange uncrewed boat with no windows and a mast of antennas, fan-shaped blue sonar beams spreading beneath it onto a contoured sea floor. Orange, dark blue and cyan lines.",
 'UNIT_HZ_PLATFORM_SUPPLY_VESSEL': "A red offshore supply ship with its bridge at the bow and a long flat open deck loaded with pipes, beside the steel legs of an oil platform in a grey sea. Red, white and steel grey.",
 'UNIT_HZ_LANDING_HELICOPTER_DOCK': "A large grey flat-topped amphibious ship with helicopters on its deck and a landing craft sailing out of its open stern gate. Haze grey, olive helicopters, white wake.",
 'UNIT_HZ_MISSILE_BATTLECRUISER': "A huge grey cruiser with a tall pyramid-shaped mast and rows of missile hatches open on the long foredeck, one missile launching vertically. Dark grey, white smoke, steel blue sea.",
 'UNIT_HZ_RAILGUN_BATTLESHIP': "A massive angular grey battleship with smooth slanted sides and a long box-shaped gun barrel, a blue-white electric flash at the muzzle. Dark grey, electric blue, night sea.",
 'UNIT_HZ_CRUISE_MISSILE_SUBMARINE': "A long black submarine at the surface with a row of open hatches on its back, a missile rising from one in a burst of white smoke. Black, white smoke, dark green sea.",
 'UNIT_HZ_EM_LAUNCH_CARRIER': "A modern aircraft carrier with an island set far aft, a jet streaking down a catapult track that glows with a faint blue electric line. Grey deck, blue glow, open sea.",
 'UNIT_HZ_DRONE_CARRIER': "A flat grey carrier deck crowded with small tailless flying-wing drones in rows, one drone lifting off the bow. Grey, dark drones, pale sky.",
 'UNIT_HZ_DIRECTED_ENERGY_DESTROYER': "A sharp-bowed grey destroyer with a round turret on its bridge firing a thin straight red beam into the sky at a small falling missile. Grey, red beam, dusk sky.",
 'UNIT_HZ_MOBILE_OFFSHORE_BASE': "A gigantic flat floating runway made of several square floating sections joined end to end on thick columns, a cargo plane landing on it, far out at sea. Concrete grey, white runway lines, ocean blue.",
 'UNIT_HZ_ABYSSAL_SUBMARINE': "A rounded dark submarine with glowing lights moving above the floor of a black ocean trench, pale fish in the light. Black, deep blue, cold white lights.",
 'UNIT_HZ_LOYAL_WINGMAN': "A crewed grey stealth fighter flying with two smaller tailless pilotless jets in formation beside it, above clouds. Grey jets, white clouds, blue sky.",
 'UNIT_HZ_LONG_RANGE_STRIKE_BOMBER': "A dark grey flying-wing bomber with a jagged saw-tooth trailing edge, seen from below against a high pale sky. Charcoal grey, pale blue.",
 'UNIT_HZ_COMBAT_DRONE': "A tailless grey jet drone with no cockpit, a weapons bay open beneath it, flying low over desert hills. Grey drone, sand and ochre hills.",
 'UNIT_HZ_HIGH_ALTITUDE_PSEUDO_SATELLITE': "A very long, thin solar-panelled wing with small propellers flying high above a curving blue horizon, dark blue sky above. Dark solar cells, white wing, deep blue.",
 'UNIT_HZ_SCRAMJET_RECON_DRONE': "A black wedge-shaped hypersonic aircraft with no cockpit, its nose glowing orange from friction, high in a dark blue sky. Black, glowing orange edges, deep blue.",
 'UNIT_HZ_CRUISE_MISSILE': "A slim grey missile with small stubby wings flying low over the sea, a coastline ahead. Grey missile, white exhaust, blue-green sea.",
 'UNIT_HZ_HYPERSONIC_GLIDE_MISSILE': "A small dark wedge-shaped glider wrapped in a glowing plasma trail, diving through the upper atmosphere above clouds and the curve of the Earth. Black, orange plasma, blue horizon.",
 'UNIT_HZ_TRANSATMOSPHERIC_STRIKE_CRAFT': "A long white spaceplane with stubby wings and engines at the wingtips, climbing steeply from blue sky into black space. White, black space, blue atmosphere.",
 'UNIT_HZ_OFFSHORE_PATROL_VESSEL': "A trim white and grey patrol ship with a red stripe on the bow and a small deck gun, approaching a fishing trawler on a choppy sea. White, grey, red stripe, grey-blue sea.",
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


HZM = os.path.join(UR, 'Modules', 'Horizons')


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
           '<!-- Horizons module, round 11 "Grandeur", batch UR: ships and aircraft of all ages. Every unit is a copy of a live unit of the same role with a short list of edits (staging/UR/notes_UR.md) and reuses a live model; generated by _work/gen_ur.py -->',
           '<Civ4UnitInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4UnitSchema.xml">', '\t<UnitInfos>']
    for d in SPECS:
        out.append('\t\t<!-- %s: %s -->' % (TEXT[d['type']][0].replace("'", ''), d['comment']))
        ser(d['el'], 2, out)
    out += ['\t</UnitInfos>', '</Civ4UnitInfos>', '']
    write(os.path.join(HZM, 'Horizons_UR_CIV4UnitInfos.xml'), out)


MERGE_RESTATE = ('CivilizationNames', 'ExtraHoverText', 'iAttackCombatModifier', 'iDefenseCombatModifier')


def write_merges():
    targets = {}
    new = set(d['type'] for d in SPECS)
    for d in SPECS:
        for live in d['frm']:
            if live not in new:
                targets.setdefault(live, []).append(d['type'])
    out = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, round 11, batch UR: upgrade edges from live units INTO the new UR units. -->',
           '<!-- Sparse merge entries: Type + UnitUpgrades (lists are united, CvUnitInfo::copyNonDefaults) + FormationType restated as -->',
           '<!-- FORMATION_TYPE_DEFAULT (the engine then keeps the live value) + any of CivilizationNames / ExtraHoverText / -->',
           '<!-- iAttackCombatModifier / iDefenseCombatModifier the live unit has, verbatim (PRIMER_R11 4.0). Generated by _work/gen_ur.py -->',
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
    write(os.path.join(HZM, 'zDepend_Horizons_UR_CIV4UnitInfos.xml'), out)
    return targets


def write_arts():
    out = ['<?xml version="1.0" encoding="utf-8"?>',
           '<!-- Horizons module, round 11, batch UR: unit art defines. Every model, animation and shadow is a live one; new are the Type, the Button and fScale (a re-scale of the donor) -->',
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
    write(os.path.join(HZM, 'Horizons_UR_CIV4ArtDefines_Unit.xml'), out)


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
        for key, val in (('TXT_KEY_%s' % t, name), ('TXT_KEY_%s_PEDIA' % t, pedia)):
            out += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % key, '\t\t<English>%s</English>' % esc(val), '\t</TEXT>']
    out += ['</Civ4GameText>', '']
    write(os.path.join(UR, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_UR_CIV4GameText.xml'), out)


def write_art_requests():
    rows = ['id\tkind\tsubject\tbrief']
    for d in SPECS:
        t = d['type']
        rows.append('\t'.join([t[len('UNIT_'):].lower(), 'icon', '%s (unit)' % TEXT[t][0],
                               esc(ART_REQ[t] + ' Unit button: one clear silhouette that reads at small size.')]))
    write(os.path.join(UR, 'art_UR.tsv'), rows + [''])


def median_cost(domain, col):
    v = [PL.num(r.get('iCost')) for r in PL.U.values() if PL.generic(r) and r.get('Domain') == domain
         and r['_col'] is not None and abs(r['_col'] - col) <= 2]
    if not v:
        v = [PL.num(r.get('iCost')) for r in PL.U.values() if PL.generic(r) and r.get('Domain') == domain
             and r['_col'] is not None and abs(r['_col'] - col) <= 5]
    return (statistics.median(v), len(v)) if v else (None, 0)


def write_summary(targets):
    rows = ['slot\ttype\tname\tclone\ttech\tcol\tobsolete\tcombat\tdomain\tcost\tstrength\tmoves\tcargo\tupgrades\tfrom\tmerged_from\tart\tdonor_art\tfscale\tmedian_cost']
    for d in SPECS:
        u = d['el']
        ups = [c.text for c in child(u, 'UnitUpgrades')] if child(u, 'UnitUpgrades') is not None else []
        mc, n = median_cost(leaf(u, 'Domain'), d['livecol'])
        d['median'] = mc
        rows.append('\t'.join(str(x) for x in [d['slot'], d['type'], TEXT[d['type']][0], d['src'], d['tech'], d['col'],
                                                leaf(u, 'ObsoleteTech'), leaf(u, 'Combat'), leaf(u, 'Domain'), leaf(u, 'iCost'),
                                                d['strength'], leaf(u, 'iMoves'), leaf(u, 'iCargo'), ','.join(ups), ','.join(d['frm']),
                                                ','.join(x for x in d['frm'] if x in targets), art_type(d), d['donor_art'],
                                                d['fscale'], '%s' % (mc if mc is not None else '-')]))
    write(os.path.join(HERE, 'units_UR.tsv'), rows + [''])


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
        print('%s %-40s %-30s x%-3d c%-5d s%-4d median %-7s pedia %3d words' % (
            d['slot'], d['type'], d['tech'], d['col'], d['cost'], d['strength'], d['median'], len(TEXT[d['type']][1].split())))
    print('units:', len(SPECS), ' art defines:', len(SPECS), ' merge entries:', len(targets))
