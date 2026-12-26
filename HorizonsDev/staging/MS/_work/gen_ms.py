# -*- coding: utf-8 -*-
"""Generator for batch MS "the Fleet of Sol" (round 8): 26 space units of the Transhuman and Stellar eras and the
upgrade merge entries that give live space units a place in their lines.

ONE table (UNITS below, with the texts of text_ms.py joined by key) holds every name, number and text; the XML is
written from it.  Every unit is a deep copy of a live unit (the clone source of its role) with the table's edits;
children are then put into the schema's element order.  Every art define is a deep copy of the pack's live
ART_DEF_UNIT_HZ_PATROL_CORVETTE (a Final Frontier hull) with the model fields of the Final Frontier mod's own define
for the chosen model.   Run:  python gen_ms.py   (then python verify_ms.py)"""
import os, re, copy, sys
from lxml import etree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from livelib import load_live, strip_ns, ln, MOD, MS
from text_ms import TEXT

UNITS_LIVE, MERGES_LIVE = load_live('UnitInfo')
ARTS_LIVE, _ = load_live('UnitArtInfo')

# ------------------------------------------------------------------------------------------------ vocabulary
OPEN3 = ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_SOLAR_SYSTEM', 'MAPCATEGORY_JOVIAN']          # open space (Patrol Corvette)
ALL7 = ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_LUNAR', 'MAPCATEGORY_MARTIAN', 'MAPCATEGORY_VENUSIAN',
        'MAPCATEGORY_JOVIAN', 'MAPCATEGORY_SOLAR_SYSTEM', 'MAPCATEGORY_TITANIC']             # every off-Earth body (UN freighters)
YARDS = ['BUILDING_CISLUNAR_DRYDOCK', 'BUILDING_DEEP_SPACE_DOCKING_BAY']                    # Patrol Corvette's gate
MONITOR_YARDS = YARDS + ['BUILDING_DEEP_SPACE_SPACECRAFT_FACTORY']                          # + Attack Ship's gate
MARINE_YARDS = YARDS + ['BUILDING_LUNAR_SHIPYARD', 'BUILDING_MARTIAN_SPACEPORT',             # + Assault Lander's gates
                        'BUILDING_VENUS_CARBONWORKS', 'BUILDING_TITAN_AIRPORT']
PORTS = ['BUILDING_CISLUNAR_DOCKING_BAY', 'BUILDING_LUNAR_LAUNCH_SITE', 'BUILDING_MARTIAN_FACTORY',   # UN freighters' port list
         'BUILDING_VENUS_CARBONWORKS', 'BUILDING_DEEP_SPACE_DOCKING_BAY', 'BUILDING_TITAN_AIRPORT']

HULL, ESC, CAP, CAR, CIV, INF = ('UNITCOMBAT_HZ_SPACE_HULL', 'UNITCOMBAT_HZ_SPACE_ESCORT', 'UNITCOMBAT_HZ_SPACE_CAPITAL',
                                 'UNITCOMBAT_HZ_SPACE_CARRIER', 'UNITCOMBAT_HZ_SPACE_CIVIL', 'UNITCOMBAT_HZ_SPACE_INFANTRY')
NS_ROLE = {'esc': [HULL, ESC], 'cap': [HULL, CAP], 'car': [HULL, CAR], 'capcar': [HULL, CAP, CAR],
           'civ': [HULL, CIV], 'inf': [INF]}          # staging/NS/subcombats_NS.tsv, row "ms"
QUALITY = {'T': 'UNITCOMBAT_QUALITY_STANDARD', 'S': 'UNITCOMBAT_QUALITY_SUPERIOR', 'F': 'UNITCOMBAT_QUALITY_ELITE'}
MARINE_SUBS = ['UNITCOMBAT_GUN', 'UNITCOMBAT_COMBATANT', 'UNITCOMBAT_SPECIES_HUMAN', 'UNITCOMBAT_WEAPON_METHOD_DISTANCE_PRIMARY',
               'UNITCOMBAT_WEAPON_STYLE_H2H_TWO_HANDED', 'UNITCOMBAT_WEAPON_SIDEARM_RIFLE_BUTT', 'UNITCOMBAT_WEAPON_STYLE_DIST_TWO_HANDED',
               'UNITCOMBAT_WEAPON_STYLE_BACKUP_SINGLE_HAND_ONLY', 'UNITCOMBAT_WEAPON_H2H_BAYONETTE', 'UNITCOMBAT_WEAPON_SIDEARM_BAYONETTE',
               'UNITCOMBAT_WEAPON_DIST_FULLY_AUTOMATIC', 'UNITCOMBAT_WEAPON_BACKUP_GRENADE', 'UNITCOMBAT_ARMOR_MODERN',
               'UNITCOMBAT_MOTILITY_FOOT', 'UNITCOMBAT_GROUP_COMPANY', 'UNITCOMBAT_SIZE_MEDIUM', 'UNITCOMBAT_HEALS_AS_PEOPLE']   # UNIT_HITECH_MARINE minus its quality

# Final Frontier models (BtS Assets\Art\Units\FinalFrontier_*; values of Mods\Final Frontier\...\CIV4ArtDefines_Unit.xml)
FF = {  # model: (folder, stem, fScale, fInterfaceScale, shadow, fBattleDistance, fRangedDeathTime, damage states)
    'Destroyer': ('FinalFrontier_Destroyer', 'Destroyer', 0.45, 0.57, 'DestroyerShadow', 1.10, 0.31, 1),
    'Cruiser': ('FinalFrontier_Cruiser', 'Cruiser', 0.25, 0.55, 'BattleshipShadow', 1.20, 0.31, 1),
    'Battleship': ('FinalFrontier_Battleship', 'Battleship', 0.21, 0.5, 'BattleshipShadow', 1.30, 0.31, 1),
    'Carrier': ('FinalFrontier_Carrier', 'Carrier', 0.21, 0.48, 'CarrierShadow', 1.30, 0.31, 1),
    'Fighter': ('FinalFrontier_Fighter', 'Fighter', 0.45, 0.6, 'JetFighterShadow', 0.35, 0.31, 1),
    'Bomber': ('FinalFrontier_Bomber', 'Bomber', 0.45, 0.48, 'StealthBomberShadow', 0.35, 0.31, 1),
    'Scout': ('FinalFrontier_Scout', 'Scout', 0.55, 1.0, 'FighterShadow', 0.35, 0.31, 1),
    'StealthShip': ('FinalFrontier_StealthShip', 'StealthShip', 0.55, 0.7, 'BattleshipShadow', 0.55, 0.31, 1),
    'InvasionShip': ('FinalFrontier_InvasionShip', 'InvasionShip', 0.5, 0.8, 'GunshipShadow', 0.5, 0.12, 1),
    'ConstructionShip': ('FinalFrontier_ConstructionShip', 'ConstructionShip', 0.5, 0.7, 'WorkboatShadow', 0.35, 0.31, 0),
    'Starbase': ('FinalFrontier_Starbase', 'Starbase', 0.35, 0.25, 'MechInfantryShadow', 0.55, 0.12, 1),   # 0.35 as OU Swarm Seeder
    'PlanetaryDefense': ('FinalFrontier_PlanetaryDefense', 'PlanetaryDefense', 0.55, 0.8, 'IroncladShadow', 0.35, 0.31, 1),
}

# ------------------------------------------------------------------------------------------------ THE TABLE
# key: role template, era step (T/S/F), tech, cost, strength, moves, map categories, gates, NS role, size,
#      AI default + list, upgrades, obsolete tech, extra settings, art (model, variant, scale factor)
def R(tmpl, step, tech, cost, strength, moves, cats, gates, ns, size, dai, ais, upg=(), obs=None, extra=None,
      art=('StealthShip', '', 1.0), combat=None):
    return dict(tmpl=tmpl, step=step, tech=tech, cost=cost, strength=strength, moves=moves, cats=cats, gates=gates, ns=ns,
                size=size, dai=dai, ais=list(ais), upg=list(upg), obs=obs, extra=extra or {}, art=art, combat=combat)

NUC, AM = 'UNITCOMBAT_NUCLEAR_SPACESHIP', 'UNITCOMBAT_ANTIMATTER_SPACESHIP'
U = 'UNIT_HZ_'
UNITS = [
 # ---- warships (clone UNIT_HZ_PATROL_CORVETTE)
 ('ESCORT_FRIGATE', R('warship', 'S', 'TECH_FUSION_SPACECRAFT', 8000, 190, 12, OPEN3, YARDS, 'esc', 'LARGE', 'UNITAI_COUNTER',
   ['UNITAI_COUNTER', 'UNITAI_ATTACK', 'UNITAI_ESCORT', 'UNITAI_RESERVE', 'UNITAI_CITY_DEFENSE'],
   extra={'iFirstStrikes': 1, 'mods': {ESC: 50}}, art=('Destroyer', '', 1.0), combat=NUC)),
 ('SIEGE_MONITOR', R('warship', 'T', 'TECH_SOLAR_ORDNANCE', 7000, 165, 8, OPEN3, MONITOR_YARDS, 'cap', 'HUGE', 'UNITAI_ATTACK_CITY',
   ['UNITAI_ATTACK_CITY', 'UNITAI_COLLATERAL'], upg=['UNIT_ATTACKSHIP', U + 'BOMBARDMENT_MONITOR'], obs='TECH_WEAPONIZED_ANTIMATTER',
   extra={'iBombardRate': 25, 'iCollateralDamage': 60, 'iCollateralDamageLimit': 50, 'iCollateralDamageMaxUnits': 4, 'iCityAttack': 25},
   art=('Cruiser', '', 1.0), combat=NUC)),
 ('BOMBARDMENT_MONITOR', R('warship', 'S', 'TECH_WEAPONIZED_ANTIMATTER', 9800, 225, 8, OPEN3, MONITOR_YARDS, 'cap', 'GARGANTUAN',
   'UNITAI_ATTACK_CITY', ['UNITAI_ATTACK_CITY', 'UNITAI_COLLATERAL'],
   extra={'iBombardRate': 40, 'iCollateralDamage': 80, 'iCollateralDamageLimit': 60, 'iCollateralDamageMaxUnits': 6, 'iCityAttack': 35},
   art=('Cruiser', 'II', 1.0), combat=AM)),
 ('STRIKE_CARRIER', R('warship', 'T', 'TECH_PLANETARY_DEFENSES', 7600, 120, 10, OPEN3, YARDS, 'car', 'GARGANTUAN', 'UNITAI_RESERVE',
   ['UNITAI_RESERVE', 'UNITAI_ESCORT', 'UNITAI_CITY_DEFENSE'], upg=[U + 'FLEET_CARRIER'], obs='TECH_ATOMIC_SCALE_ENGINEERING',
   extra={'cargo': 4, 'heal': [('UNITCOMBAT_HEALS_AS_SPACECRAFT', 15, 0)], 'iNumHealSupport': 4},
   art=('Carrier', 'II', 1.0), combat=NUC)),
 ('FLEET_CARRIER', R('warship', 'S', 'TECH_ATOMIC_SCALE_ENGINEERING', 9600, 155, 10, OPEN3, YARDS, 'car', 'COLOSSAL', 'UNITAI_RESERVE',
   ['UNITAI_RESERVE', 'UNITAI_ESCORT', 'UNITAI_CITY_DEFENSE'],
   extra={'cargo': 6, 'heal': [('UNITCOMBAT_HEALS_AS_SPACECRAFT', 20, 10)], 'iNumHealSupport': 6},
   art=('Carrier', 'III', 1.0), combat=NUC)),
 ('ORBITAL_INTERCEPTOR', R('warship', 'T', 'TECH_FRICTIONLESS_FLIGHT', 4400, 120, 16, OPEN3, YARDS, 'esc', 'SMALL', 'UNITAI_COUNTER',
   ['UNITAI_COUNTER', 'UNITAI_ATTACK'], upg=[U + 'TORCH_INTERCEPTOR'], obs='TECH_ATOMIZATION_FIELD',
   extra={'special': 'SPECIALUNIT_FIGHTER', 'iFirstStrikes': 1, 'iWithdrawalProb': 30, 'bNoDefensiveBonus': 1, 'mods': {CAP: 50, CAR: 25}, 'flight': 3},
   art=('Fighter', '', 1.0), combat=NUC)),
 ('TORCH_INTERCEPTOR', R('warship', 'S', 'TECH_ATOMIZATION_FIELD', 5800, 165, 18, OPEN3, YARDS, 'esc', 'SMALL', 'UNITAI_COUNTER',
   ['UNITAI_COUNTER', 'UNITAI_ATTACK'],
   extra={'special': 'SPECIALUNIT_FIGHTER', 'iFirstStrikes': 1, 'iWithdrawalProb': 40, 'bNoDefensiveBonus': 1, 'mods': {CAP: 60, CAR: 30}, 'flight': 3},
   art=('Fighter', 'II', 1.0), combat=NUC)),
 # ---- reconnaissance (clone UNIT_HZ_PATROL_CORVETTE + EXPLORE tags of UNIT_UNMANNED_TRIKE)
 ('ORBITAL_SURVEYOR', R('recon', 'T', 'TECH_ASTROGATION_CONSTELLATION', 3000, 30, 20, ALL7, PORTS, 'civ', 'MEDIUM', 'UNITAI_EXPLORE',
   ['UNITAI_EXPLORE'], upg=[U + 'RECON_PROBE'], obs='TECH_PLANET_SCOUTING',
   extra={'bOnlyDefensive': 1, 'iWithdrawalProb': 60, 'civil': 1, 'combat_class': 'UNITCOMBAT_RECON', 'upkeep': 2},
   art=('Scout', 'II', 1.0), combat='UNITCOMBAT_RECON')),
 ('RECON_PROBE', R('recon', 'S', 'TECH_PLANET_SCOUTING', 4600, 60, 24, ALL7, PORTS, 'esc', 'SMALL', 'UNITAI_EXPLORE',
   ['UNITAI_EXPLORE', 'UNITAI_ESCORT'], extra={'iWithdrawalProb': 80, 'upkeep': 4},
   art=('Scout', 'III', 1.0), combat='UNITCOMBAT_RECON')),
 # ---- marines (clone UNIT_HZ_ASSAULT_LANDER + sub-combats of UNIT_HITECH_MARINE)
 ('BOARDING_MARINES', R('marine', 'T', 'TECH_NANOSHIELDING', 6400, 160, 6, ALL7, MARINE_YARDS, 'inf', None, 'UNITAI_ATTACK_CITY',
   ['UNITAI_ATTACK_CITY', 'UNITAI_ATTACK', 'UNITAI_CITY_DEFENSE'], upg=[U + 'VOID_MARINES'], obs='TECH_GRAVITY_CONTROL',
   extra={'iCityAttack': 25, 'mods': {CAP: 25, INF: 25}}, art=('InvasionShip', 'II', 1.0), combat='UNITCOMBAT_HITECH')),
 ('VOID_MARINES', R('marine', 'S', 'TECH_GRAVITY_CONTROL', 9000, 215, 8, ALL7, MARINE_YARDS, 'inf', None, 'UNITAI_ATTACK_CITY',
   ['UNITAI_ATTACK_CITY', 'UNITAI_ATTACK', 'UNITAI_CITY_DEFENSE'],
   extra={'iCityAttack': 35, 'mods': {CAP: 35, INF: 35}}, art=('InvasionShip', 'III', 1.0), combat='UNITCOMBAT_HITECH')),
 # ---- fleet support (clone UNIT_HZ_PATROL_CORVETTE + healer tags of UNIT_SERVICE_DROID / UNIT_MEDEVAC_DROPSHIP)
 ('REPAIR_TENDER', R('healer', 'T', 'TECH_NANOMORPHICS', 5000, 60, 10, OPEN3, YARDS, 'car', 'HUGE', 'UNITAI_HEALER', ['UNITAI_HEALER'],
   upg=[U + 'FLEET_REPAIR_SHIP'], obs='TECH_MOLECULAR_ASSEMBLY',
   extra={'heal': [('UNITCOMBAT_HEALS_AS_SPACECRAFT', 25, 10), ('UNITCOMBAT_HEALS_AS_MECHANICAL', 15, 5)], 'iNumHealSupport': 10,
          'healer_cats': ['UNITCOMBAT_HEALS_SPACECRAFT', 'UNITCOMBAT_HEALS_MECHANICAL'], 'upkeep': 5},
   art=('ConstructionShip', '', 1.0), combat=NUC)),
 ('FLEET_REPAIR_SHIP', R('healer', 'S', 'TECH_MOLECULAR_ASSEMBLY', 7400, 90, 10, OPEN3, YARDS, 'car', 'GARGANTUAN', 'UNITAI_HEALER', ['UNITAI_HEALER'],
   extra={'heal': [('UNITCOMBAT_HEALS_AS_SPACECRAFT', 35, 15), ('UNITCOMBAT_HEALS_AS_MECHANICAL', 20, 10)], 'iNumHealSupport': 14,
          'healer_cats': ['UNITCOMBAT_HEALS_SPACECRAFT', 'UNITCOMBAT_HEALS_MECHANICAL'], 'upkeep': 6},
   art=('Starbase', 'II', 1.0), combat=NUC)),
 ('RESCUE_TENDER', R('healer', 'T', 'TECH_CRYONICS', 3600, 30, 14, ALL7, PORTS, 'civ', 'LARGE', 'UNITAI_HEALER',
   ['UNITAI_HEALER', 'UNITAI_PROPERTY_CONTROL'], upg=[U + 'FLEET_HOSPITAL_SHIP'], obs='TECH_POSTHUMANISM',
   extra={'heal': [('UNITCOMBAT_HEALS_AS_PEOPLE', 25, 10), ('UNITCOMBAT_HEALS_AS_SPACECRAFT', 10, 0)], 'iNumHealSupport': 8,
          'disease': (-15, -8), 'civil': 1, 'upkeep': 3},
   art=('Bomber', '', 1.0), combat='UNITCOMBAT_HEALTH_CARE')),
 ('FLEET_HOSPITAL_SHIP', R('healer', 'S', 'TECH_POSTHUMANISM', 7600, 80, 12, ALL7, PORTS, 'car', 'GARGANTUAN', 'UNITAI_HEALER',
   ['UNITAI_HEALER', 'UNITAI_PROPERTY_CONTROL'],
   extra={'heal': [('UNITCOMBAT_HEALS_AS_PEOPLE', 45, 25), ('UNITCOMBAT_HEALS_AS_SPACECRAFT', 15, 5)], 'iNumHealSupport': 16,
          'disease': (-50, -30), 'upkeep': 6},
   art=('Bomber', 'II', 1.0), combat='UNITCOMBAT_HEALTH_CARE')),
 # ---- police (clone UNIT_HZ_PATROL_CORVETTE + law-enforcement tags of UNIT_SENTINEL)
 ('POLICE_CUTTER', R('police', 'T', 'TECH_BINARY_LEGISLATION', 4600, 110, 10, ALL7, PORTS, 'esc', 'MEDIUM', 'UNITAI_PROPERTY_CONTROL',
   ['UNITAI_PROPERTY_CONTROL', 'UNITAI_CITY_DEFENSE', 'UNITAI_INVESTIGATOR'], upg=[U + 'CONSTABULARY_CUTTER'], obs='TECH_COLONY_GOVERNANCE',
   extra={'crime': (-40, -24), 'iInvestigation': 120, 'upkeep': 8}, art=('StealthShip', 'II', 1.0), combat='UNITCOMBAT_LAW_ENFORCEMENT')),
 ('CONSTABULARY_CUTTER', R('police', 'S', 'TECH_COLONY_GOVERNANCE', 7200, 170, 12, ALL7, PORTS, 'esc', 'MEDIUM', 'UNITAI_PROPERTY_CONTROL',
   ['UNITAI_PROPERTY_CONTROL', 'UNITAI_CITY_DEFENSE', 'UNITAI_INVESTIGATOR'],
   extra={'crime': (-60, -36), 'iInvestigation': 200, 'upkeep': 10}, art=('StealthShip', 'III', 1.0), combat='UNITCOMBAT_LAW_ENFORCEMENT')),
 # ---- civilian craft, theme G64
 ('BELT_PROSPECTOR', R('worker', 'T', 'TECH_ASTEROID_EXTRACTION', 4200, 0, 24, ALL7, PORTS, 'civ', 'LARGE', 'UNITAI_WORKER', ['UNITAI_WORKER'],
   extra={'builds': ['BUILD_ASTEROID_MINE', 'BUILD_MARTIAN_MINE', 'BUILD_JOVIAN_SCOOP', 'BUILD_PARATERRAFORMED_ASTEROID'], 'iWorkRate': 600},
   art=('PlanetaryDefense', '', 1.0))),
 ('ICE_HAULER', R('tanker', 'S', 'TECH_ASTROECOLOGY', 3600, 0, 24, ALL7, PORTS, 'civ', 'COLOSSAL', 'UNITAI_MERCHANT',
   ['UNITAI_MERCHANT', 'UNITAI_ENGINEER'], extra={'iBaseFoodChange': 2520}, art=('PlanetaryDefense', 'II', 1.0))),
 ('SHUTTLE_COURIER', R('courier', 'T', 'TECH_WEIGHTLESS_FLIGHT', 2400, 0, 30, ALL7, PORTS, 'civ', 'MEDIUM', 'UNITAI_MERCHANT',
   ['UNITAI_MERCHANT'], extra={'iBaseTrade': 60, 'iTradeMultiplier': 1}, art=('Fighter', 'III', 1.0))),
 # ---- six world-limited flagships
 ('FLAGSHIP_GAGARIN', R('warship', 'F', 'TECH_NUCLEAR_PULSE_PROPULSION', 16000, 230, 16, OPEN3, YARDS, 'cap', 'LARGE', 'UNITAI_COUNTER',
   ['UNITAI_COUNTER', 'UNITAI_ATTACK', 'UNITAI_ESCORT'], extra={'iFirstStrikes': 2, 'mods': {ESC: 50}, 'flagship': 1},
   art=('Destroyer', 'II', 1.2), combat=NUC)),
 ('FLAGSHIP_GODDARD', R('warship', 'F', 'TECH_ORBITAL_ENGINEERING', 24000, 290, 12, OPEN3, MONITOR_YARDS, 'cap', 'HUGE', 'UNITAI_ATTACK',
   ['UNITAI_ATTACK', 'UNITAI_COUNTER', 'UNITAI_ATTACK_CITY'],
   extra={'iFirstStrikes': 1, 'iCityAttack': 25, 'mods': {ESC: 25, CAP: 25}, 'flagship': 1}, art=('Cruiser', 'III', 1.2), combat=AM)),
 ('FLAGSHIP_JOHNSON', R('recon', 'F', 'TECH_PLANET_SCANNING', 18000, 200, 24, ALL7, YARDS, 'cap', 'LARGE', 'UNITAI_EXPLORE',
   ['UNITAI_EXPLORE', 'UNITAI_ESCORT', 'UNITAI_COUNTER'],
   extra={'iWithdrawalProb': 80, 'mods': {ESC: 25}, 'flagship': 1}, art=('Destroyer', 'III', 1.2), combat='UNITCOMBAT_RECON')),
 ('FLAGSHIP_RIDE', R('healer', 'F', 'TECH_ASTROANTHROPOLOGY', 18000, 150, 14, ALL7, YARDS, 'capcar', 'COLOSSAL', 'UNITAI_HEALER',
   ['UNITAI_HEALER', 'UNITAI_PROPERTY_CONTROL'],
   extra={'heal': [('UNITCOMBAT_HEALS_AS_PEOPLE', 60, 35), ('UNITCOMBAT_HEALS_AS_SPACECRAFT', 30, 15), ('UNITCOMBAT_HEALS_AS_MECHANICAL', 20, 10)],
          'iNumHealSupport': 25, 'disease': (-80, -48), 'flagship': 1}, art=('Bomber', 'III', 1.2), combat='UNITCOMBAT_HEALTH_CARE')),
 ('FLAGSHIP_KOROLEV', R('warship', 'F', 'TECH_MEGASTRONG_ALLOYS', 26000, 260, 10, OPEN3, YARDS, 'capcar', 'COLOSSAL', 'UNITAI_RESERVE',
   ['UNITAI_RESERVE', 'UNITAI_COUNTER', 'UNITAI_CITY_DEFENSE'],
   extra={'cargo': 8, 'heal': [('UNITCOMBAT_HEALS_AS_SPACECRAFT', 30, 15)], 'iNumHealSupport': 10, 'mods': {ESC: 25}, 'flagship': 1},
   art=('Carrier', '', 1.4), combat=AM)),
 ('FLAGSHIP_TSIOLKOVSKY', R('warship', 'F', 'TECH_STELLAR_ENGINE', 30000, 320, 8, OPEN3, MONITOR_YARDS, 'cap', 'COLOSSAL', 'UNITAI_ATTACK_CITY',
   ['UNITAI_ATTACK_CITY', 'UNITAI_COLLATERAL', 'UNITAI_ATTACK'],
   extra={'iBombardRate': 50, 'iCollateralDamage': 100, 'iCollateralDamageLimit': 70, 'iCollateralDamageMaxUnits': 8, 'iCityAttack': 50,
          'flagship': 1}, art=('Battleship', '', 1.2), combat=AM)),
]

# Upgrade edges INTO the Fleet from live units: sparse merge entries (lists unite; FormationType restated - c2c-merge-entry-losses)
MERGE_UPGRADES = [
    ('UNIT_CISLUNAR_INVADER', 'UNIT_HZ_PATROL_CORVETTE', 'Cislunar Invasion Force (P2K, x116, CISLUNAR, gate Cislunar Drydock) -> Patrol Corvette (same gate)'),
    ('UNIT_HZ_PATROL_CORVETTE', U + 'ESCORT_FRIGATE', 'Patrol Corvette (UN, x131) -> Escort Frigate (same categories and yards)'),
    ('UNIT_ATTACKSHIP', U + 'BOMBARDMENT_MONITOR', 'Attack Ship (P2K, x138) -> Bombardment Monitor (its gate is in the monitor yard list)'),
    ('UNIT_HZ_ASSAULT_LANDER', U + 'BOARDING_MARINES', 'Assault Lander (UN, x129, surface only) -> Boarding Marines (all its yards included)'),
    ('UNIT_CISLUNAR_INFANTRY', 'UNIT_HZ_SWARM_GUARDIAN', 'Cislunar Infantry (P2K immobile defender, x112) -> Swarm Guardian (UN immobile, no gate)'),
    ('UNIT_DEEPSPACE_INFANTRY', 'UNIT_HZ_SWARM_GUARDIAN', 'Deep Space Infantry (P2K immobile defender, x129) -> Swarm Guardian'),
]

CLONE = {'warship': 'UNIT_HZ_PATROL_CORVETTE', 'recon': 'UNIT_HZ_PATROL_CORVETTE', 'healer': 'UNIT_HZ_PATROL_CORVETTE',
         'police': 'UNIT_HZ_PATROL_CORVETTE', 'marine': 'UNIT_HZ_ASSAULT_LANDER', 'worker': 'UNIT_MAGSAIL_WORKER',
         'tanker': 'UNIT_HZ_VOLATILES_TANKER', 'courier': 'UNIT_HZ_TORCH_FREIGHTER'}
ROLE_SRC = {'recon': 'UNIT_UNMANNED_TRIKE', 'healer': 'UNIT_SERVICE_DROID / UNIT_MEDEVAC_DROPSHIP', 'police': 'UNIT_SENTINEL',
            'marine': 'UNIT_HITECH_MARINE (sub-combats)', 'courier': 'UNIT_FREIGHT (iBaseTrade, iTradeMultiplier)'}

# ------------------------------------------------------------------------------------------------ helpers
def X(s):
    return etree.fromstring(s.strip())

def child(el, tag):
    for c in el:
        if ln(c) == tag:
            return c
    return None

def put(el, tag, value):
    old = child(el, tag)
    new = value if isinstance(value, etree._Element) else None
    if new is None:
        new = etree.Element(tag)
        new.text = str(value)
    if old is not None:
        el.replace(old, new)
    else:
        el.append(new)

def drop(el, *tags):
    for tag in tags:
        c = child(el, tag)
        if c is not None:
            el.remove(c)

def lst(outer, inner, items):
    return X('<%s>%s</%s>' % (outer, ''.join('<%s>%s</%s>' % (inner, i, inner) for i in items), outer))

def ais(items):
    return X('<UnitAIs>%s</UnitAIs>' % ''.join('<UnitAI><UnitAIType>%s</UnitAIType><bUnitAI>1</bUnitAI></UnitAI>' % a for a in items))

def mods(d):
    return X('<UnitCombatMods>%s</UnitCombatMods>' % ''.join(
        '<UnitCombatMod><UnitCombatType>%s</UnitCombatType><iUnitCombatMod>%d</iUnitCombatMod></UnitCombatMod>' % (k, v) for k, v in d.items()))

def heal(rows):
    return X('<HealUnitCombatTypes>%s</HealUnitCombatTypes>' % ''.join(
        '<HealUnitCombatType><UnitCombatType>%s</UnitCombatType><iHeal>%d</iHeal><iAdjacentHeal>%d</iAdjacentHeal></HealUnitCombatType>' % r for r in rows))

def props(prop, city, plot):
    s = ''.join('<PropertySource><PropertySourceType>PROPERTYSOURCE_CONSTANT</PropertySourceType><PropertyType>%s</PropertyType>'
                '<GameObjectType>%s</GameObjectType><RelationType>RELATION_SAME_PLOT</RelationType><iAmountPerTurn>%d</iAmountPerTurn>'
                '</PropertySource>' % (prop, o, a) for o, a in (('GAMEOBJECT_CITY', city), ('GAMEOBJECT_PLOT', plot)))
    return X('<PropertyManipulators>%s</PropertyManipulators>' % s)

def mesh(art, size):
    return X('<UnitMeshGroups><iGroupSize>%d</iGroupSize><fMaxSpeed>1.75</fMaxSpeed><fPadTime>1</fPadTime><iMeleeWaveSize>%d</iMeleeWaveSize>'
             '<iRangedWaveSize>0</iRangedWaveSize><UnitMeshGroup><iRequired>1</iRequired><EarlyArtDefineTag>%s</EarlyArtDefineTag>'
             '</UnitMeshGroup></UnitMeshGroups>' % (size, size, art))

def schema_order():
    p = os.path.join(MOD, 'Assets', 'XML', 'Schema', 'C2C_CIV4UnitSchema.xml')
    s = open(p, encoding='utf-8', errors='replace').read()
    i = s.index('<ElementType name="UnitInfo"')
    j = s.index('</ElementType>', i)
    return re.findall(r'<element type="([A-Za-z0-9_]+)"', s[i:j])

ORDER = schema_order()

def reorder(u):
    kids = list(u)
    for k in kids:
        u.remove(k)
    pos = {t: n for n, t in enumerate(ORDER)}
    for k in sorted(kids, key=lambda k: pos[ln(k)]):     # KeyError = a tag the schema does not know
        u.append(k)

# Sentinel's law-enforcement blocks, verbatim
SENT = UNITS_LIVE['UNIT_SENTINEL']
def sentinel_block(tag):
    return strip_ns(copy.deepcopy(child(SENT, tag)))

# ------------------------------------------------------------------------------------------------ build
SPECS = []   # (key, Type, row, element, art type, art element)

def build(key, r):
    t = U + key
    u = strip_ns(copy.deepcopy(UNITS_LIVE[CLONE[r['tmpl']]]))
    for c in list(u):
        c.tail = None
    put(u, 'Type', t)
    put(u, 'Description', 'TXT_KEY_' + t)
    put(u, 'Civilopedia', 'TXT_KEY_%s_PEDIA' % t)
    put(u, 'Help', 'TXT_KEY_%s_HELP' % t)
    put(u, 'Advisor', 'ADVISOR_MILITARY' if r['tmpl'] not in ('worker', 'tanker', 'courier') else child(u, 'Advisor').text)
    e = r['extra']
    tm = r['tmpl']
    # sub-combats: role sub-combats of NS + generic hull list (pattern of the UN / OU space hulls)
    if tm == 'marine':
        subs = MARINE_SUBS[:]
        subs.insert(len(subs) - 3, QUALITY[r['step']])
        subs = NS_ROLE['inf'] + subs
    else:
        subs = NS_ROLE[r['ns']] + (['UNITCOMBAT_CIVILIAN', 'UNITCOMBAT_PACIFIST'] if (r['ns'] == 'civ' and r['strength'] == 0)
                                   else ['UNITCOMBAT_CIVILIAN'] if r['ns'] == 'civ' else [])
        subs += ['UNITCOMBAT_SPECIES_HUMAN', 'UNITCOMBAT_MOTILITY_PILOTING', QUALITY[r['step']], 'UNITCOMBAT_GROUP_SOLO',
                 'UNITCOMBAT_SIZE_' + r['size'], 'UNITCOMBAT_HEALS_AS_SPACECRAFT'] + e.get('healer_cats', [])
    if r['combat']:
        put(u, 'Combat', r['combat'])
    put(u, 'SubCombatTypes', lst('SubCombatTypes', 'SubCombatType', subs))
    put(u, 'MapCategoryTypes', lst('MapCategoryTypes', 'MapCategoryType', r['cats']))
    put(u, 'DefaultUnitAI', r['dai'])
    put(u, 'UnitAIs', ais(r['ais']))
    drop(u, 'PrereqAndBuildings')
    put(u, 'PrereqOrBuildings', lst('PrereqOrBuildings', 'BuildingType', r['gates']))
    put(u, 'PrereqTech', r['tech'])
    put(u, 'iCost', r['cost'])
    put(u, 'iMoves', r['moves'])
    if r['strength']:
        put(u, 'iCombat', r['strength'])
    if r['upg']:
        put(u, 'UnitUpgrades', lst('UnitUpgrades', 'UnitType', r['upg']))
    if r['obs']:
        put(u, 'ObsoleteTech', r['obs'])
    for tag in ('iFirstStrikes', 'iWithdrawalProb', 'iBombardRate', 'iCollateralDamage', 'iCollateralDamageLimit',
                'iCollateralDamageMaxUnits', 'iCityAttack', 'iNumHealSupport', 'iInvestigation', 'bOnlyDefensive', 'bNoDefensiveBonus',
                'iWorkRate', 'iBaseFoodChange', 'iBaseTrade', 'iTradeMultiplier'):
        if tag in e:
            put(u, tag, e[tag])
    if 'mods' in e:
        put(u, 'UnitCombatMods', mods(e['mods']))
    if 'heal' in e:
        put(u, 'HealUnitCombatTypes', heal(e['heal']))
    if 'special' in e:
        put(u, 'Special', e['special'])
    if 'cargo' in e:
        put(u, 'SpecialCargo', 'SPECIALUNIT_FIGHTER')
        put(u, 'DomainCargo', 'DOMAIN_LAND')
        put(u, 'iCargo', e['cargo'])
    if 'disease' in e:
        put(u, 'PropertyManipulators', props('PROPERTY_DISEASE', *e['disease']))
    if 'crime' in e:
        put(u, 'PropertyManipulators', props('PROPERTY_CRIME', *e['crime']))
        for tag in ('VisibilityIntensityTypes', 'UnitCombatTargets', 'UnitCombatDefenders'):
            put(u, tag, sentinel_block(tag))
        put(u, 'bCounterSpy', 1)
    if 'builds' in e:
        put(u, 'Builds', lst('Builds', 'BuildType', e['builds']))
    if 'upkeep' in e:
        put(u, 'iBaseUpkeep', e['upkeep'])
    # role-template specifics
    if tm == 'recon':
        put(u, 'bNoBadGoodies', 1)
        put(u, 'bNoDefensiveBonus', 1)
        put(u, 'iEarlyWithdraw', 50)
        drop(u, 'iCollateralDamage', 'iCollateralDamageLimit', 'iCollateralDamageMaxUnits', 'iChanceFirstStrikes')
    if tm in ('healer',):
        put(u, 'bOnlyDefensive', 1)
        drop(u, 'iCollateralDamage', 'iCollateralDamageLimit', 'iCollateralDamageMaxUnits', 'iChanceFirstStrikes', 'iEarlyWithdraw')
        put(u, 'iWithdrawalProb', 50)
    if tm == 'police':
        drop(u, 'iCollateralDamage', 'iCollateralDamageLimit', 'iCollateralDamageMaxUnits')
        put(u, 'iXPValueAttack', 3)
        put(u, 'iXPValueDefense', 1)
    if tm == 'marine':
        drop(u, 'iWithdrawalProb', 'iEarlyWithdraw')
    if tm == 'worker':
        drop(u, 'BonusType', 'Actions', 'Capture')
        put(u, 'Capture', u.findtext('Type'))
        put(u, 'iAdvancedStartCost', -1)
    if tm == 'tanker':
        put(u, 'Capture', t)
    if tm == 'courier':
        drop(u, 'Actions')
        put(u, 'Capture', t)
        put(u, 'Flavors', X('<Flavors><Flavor><FlavorType>FLAVOR_GOLD</FlavorType><iFlavor>10</iFlavor></Flavor></Flavors>'))
    if e.get('flagship'):
        put(u, 'iMaxGlobalInstances', 1)
        put(u, 'iAdvancedStartCost', -1)
        put(u, 'iBaseUpkeep', 20)
        put(u, 'iAsset', 10)
    art_t = 'ART_DEF_UNIT_HZ_' + key
    put(u, 'UnitMeshGroups', mesh(art_t, e.get('flight', 1)))
    put(u, 'FormationType', 'FORMATION_TYPE_DEFAULT')
    reorder(u)
    SPECS.append((key, t, r, u, art_t, make_art(art_t, key, r['art'])))

ART_SRC = 'ART_DEF_UNIT_HZ_PATROL_CORVETTE'

def make_art(art_t, key, spec):
    model, var, k = spec
    folder, stem, sc, isc, shadow, bd, rd, dmg = FF[model]
    a = strip_ns(copy.deepcopy(ARTS_LIVE[ART_SRC]))
    base = 'Art/Units/%s/%s' % (folder, var + '/' if var else '')
    put(a, 'Type', art_t)
    put(a, 'Button', 'Art/Interface/Buttons/Horizons/hz_%s.dds' % key.lower())
    put(a, 'fScale', round(sc * k, 3))
    put(a, 'fInterfaceScale', isc)
    put(a, 'NIF', base + stem + '.nif')
    put(a, 'KFM', base + stem + '.kfm')
    put(a, 'SHADERNIF', base + stem + '_FX.nif')
    child(child(a, 'ShadowDef'), 'ShadowNIF').text = 'Art/Units/01_UnitShadows/%s.nif' % shadow
    put(a, 'fBattleDistance', bd)
    put(a, 'fRangedDeathTime', rd)
    if not dmg:
        drop(a, 'iDamageStates')
    # put fields back into the corvette define's order (UnitArtInfo is an xs:all, order is free - kept for diffs)
    order = [ln(c) for c in ARTS_LIVE[ART_SRC]]
    kids = list(a)
    for c in kids:
        a.remove(c)
    for c in sorted(kids, key=lambda c: order.index(ln(c))):
        a.append(c)
    return a

for key, row in UNITS:
    build(key, row)

# ------------------------------------------------------------------------------------------------ writers
def ser(el, depth, out):
    ind = '\t' * depth
    ks = [c for c in el if ln(c)]
    if not ks:
        out.append('%s<%s>%s</%s>' % (ind, ln(el), (el.text or '').strip(), ln(el)))
        return
    out.append('%s<%s>' % (ind, ln(el)))
    for c in ks:
        ser(c, depth + 1, out)
    out.append('%s</%s>' % (ind, ln(el)))

def esc(s):
    assert not re.search(r'[<>&%]', s), s
    s.encode('ascii')
    assert '--' not in s, s
    return s

def w(rel, lines):
    p = os.path.join(MS, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, 'w', encoding='ascii', newline='\n').write('\n'.join(lines) + '\n')

def write_units():
    out = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch MS (round 8 "Crescendo"): the Fleet of Sol - escorts, monitors, carriers and interceptors, recon craft,',
           '     space marines, repair and hospital ships, police cutters, civilian craft and six world-limited flagships for the Transhuman',
           '     and Stellar eras. Generated by HorizonsDev/staging/MS/_work/gen_ms.py - do not edit by hand. -->',
           '<Civ4UnitInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4UnitSchema.xml">', '\t<UnitInfos>']
    for key, t, r, u, art_t, a in SPECS:
        src = CLONE[r['tmpl']] + ('; role tags from ' + ROLE_SRC[r['tmpl']] if r['tmpl'] in ROLE_SRC else '')
        out.append('\t\t<!-- %s: clone of %s -->' % (TEXT[key][0], src))
        ser(u, 2, out)
    out += ['\t</UnitInfos>', '</Civ4UnitInfos>']
    w(os.path.join('Modules', 'Horizons', 'Horizons_MS_CIV4UnitInfos.xml'), out)

def write_merges():
    out = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch MS (round 8): upgrade edges from live space units into the Fleet of Sol. Sparse merge entries:',
           '     Type + UnitUpgrades (united with the live list, CvUnitInfo::copyNonDefaults) + FormationType restated as',
           '     FORMATION_TYPE_DEFAULT so that the live value is kept. None of these units has the other tags a merge entry loses',
           '     (CivilizationNames, ExtraHoverText, iAttackCombatModifier, iDefenseCombatModifier). Batch NS merges sub-combats',
           '     into some of the same units in its own file; the loader chains merge entries. Generated by gen_ms.py. -->',
           '<Civ4UnitInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4UnitSchema.xml">', '\t<UnitInfos>']
    by = {}
    for src, dst, why in MERGE_UPGRADES:
        by.setdefault(src, []).append((dst, why))
    for src, rows in by.items():
        for dst, why in rows:
            out.append('\t\t<!-- %s -->' % why)
        out += ['\t\t<UnitInfo>', '\t\t\t<Type>%s</Type>' % src, '\t\t\t<UnitUpgrades>']
        out += ['\t\t\t\t<UnitType>%s</UnitType>' % d for d, _ in rows]
        out += ['\t\t\t</UnitUpgrades>', '\t\t\t<FormationType>FORMATION_TYPE_DEFAULT</FormationType>', '\t\t</UnitInfo>']
    out += ['\t</UnitInfos>', '</Civ4UnitInfos>']
    w(os.path.join('Modules', 'Horizons', 'zDepend_Horizons_MS_CIV4UnitInfos.xml'), out)

def write_arts():
    out = ['<?xml version="1.0" encoding="utf-8"?>',
           '<!-- Horizons module, batch MS: unit art defines. Models are the Final Frontier hulls that ship with BtS (Assets/Art/Units/',
           '     FinalFrontier_*, incl. Firaxis\' own II / III texture variants); element set of the pack\'s ART_DEF_UNIT_HZ_PATROL_CORVETTE,',
           '     model values of the Final Frontier mod\'s own defines. Only the buttons are new. Generated by gen_ms.py. -->',
           '<Civ4ArtDefines xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:noNamespaceSchemaLocation="..\\..\\Xml\\Schema\\Caveman2Cosmos.xsd">',
           '\t<UnitArtInfos>']
    for key, t, r, u, art_t, a in SPECS:
        out.append('\t\t<!-- %s: %s %s -->' % (TEXT[key][0], r['art'][0], r['art'][1] or 'I'))
        ser(a, 2, out)
    out += ['\t</UnitArtInfos>', '</Civ4ArtDefines>']
    w(os.path.join('Modules', 'Horizons', 'Horizons_MS_CIV4ArtDefines_Unit.xml'), out)

def write_text():
    out = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for key, t, r, u, art_t, a in SPECS:
        name, pedia, helpt, brief = TEXT[key]
        for k, v in (('TXT_KEY_' + t, name), ('TXT_KEY_%s_PEDIA' % t, pedia), ('TXT_KEY_%s_HELP' % t, helpt)):
            out += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % esc(v), '\t</TEXT>']
    out += ['</Civ4GameText>']
    w(os.path.join('XML', 'GameText', 'Modules', 'Horizons', 'Horizons_MS_CIV4GameText.xml'), out)

def write_art_tsv():
    rows = ['id\tkind\tsubject\tbrief']
    for key, t, r, u, art_t, a in SPECS:
        name, pedia, helpt, brief = TEXT[key]
        rows.append('\t'.join(['hz_' + key.lower(), 'icon', name,
                               esc(brief + ' Unit button: one clear craft silhouette that reads at small size.')]))
    w('art_MS.tsv', rows)

if __name__ == '__main__':
    assert set(TEXT) == set(k for k, _ in UNITS), set(TEXT) ^ set(k for k, _ in UNITS)
    write_units(); write_merges(); write_arts(); write_text(); write_art_tsv()
    for key, t, r, u, art_t, a in SPECS:
        print('%-34s %-30s %-34s cost %5d str %3d mv %2d  pedia %3d words' % (t, TEXT[key][0], r['tech'], r['cost'], r['strength'],
              r['moves'], len(TEXT[key][1].split())))
    print('units:', len(SPECS), ' merge edges:', len(MERGE_UPGRADES))
