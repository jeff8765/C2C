# -*- coding: utf-8 -*-
"""Role of a live generic unit (planner's own classification, from Combat + DefaultUnitAI + domain + map category)."""
from common import U, L, num

ERAS = [('Ancient', 19, 33), ('Classical', 34, 44), ('Medieval', 45, 55), ('Renaissance', 56, 69),
        ('Industrial', 70, 84), ('Atomic', 85, 104), ('Information', 105, 122), ('Nanotech', 123, 136),
        ('Transhuman', 137, 149), ('Stellar', 150, 164)]


def era_of(col):
    if col is None:
        return '-'
    for n, a, b in ERAS:
        if a <= col <= b:
            return n
    return 'Prehistoric'


def is_space(r):
    cats = L(r, 'MapCategoryTypes')
    return bool(cats) and 'MAPCATEGORY_EARTH' not in cats


SEA_AI = {'ASSAULT_SEA': 'naval transport', 'ATTACK_SEA': 'naval warship', 'RESERVE_SEA': 'naval warship',
          'EXPLORE_SEA': 'naval explorer', 'CARRIER_SEA': 'naval carrier', 'PIRATE_SEA': 'naval raider',
          'HEALER': 'naval support', 'HEALER_SEA': 'naval support', 'MISSILE_CARRIER_SEA': 'naval carrier',
          'ESCORT_SEA': 'naval warship', 'SETTLER_SEA': 'naval transport'}


def role(r):
    c = (r.get('Combat') or '').replace('UNITCOMBAT_', '')
    ai = (r.get('DefaultUnitAI') or '').replace('UNITAI_', '')
    dom = (r.get('Domain') or '').replace('DOMAIN_', '')
    if c in ('TRADE', 'MISSIONARY', 'EXECUTIVE', 'ADMINISTRATOR', 'PRODIGY', 'CAPTAIN') or ai in ('MERCHANT',):
        if c == 'ENTERTAINER':
            return 'entertainer'
        return 'out of scope'
    if c in ('SETTLER',):
        return 'out of scope'
    if c == 'ENTERTAINER':
        return 'entertainer'
    if c == 'DOOM':
        return 'nuclear (no upgrades by design)'
    if ai == 'GENERAL':
        return 'warlord (general)'
    if c in ('SPACE_WORKER',) or (is_space(r) and ai == 'WORKER'):
        return 'space worker'
    if is_space(r):
        if c in ('LAW_ENFORCEMENT',):
            return 'space law enforcement'
        if ai in ('HEALER',):
            return 'space support'
        if ai == 'EXPLORE':
            return 'space recon'
        if dom == 'IMMOBILE' or c == 'ROBOT':
            return 'space garrison'
        if c == 'HITECH':
            return 'space marines'
        return 'space warship'
    if c in ('WORKER',):
        return 'worker'
    if c == 'SEA_WORKER':
        return 'sea worker'
    if c in ('LAW_ENFORCEMENT', 'FELINE'):
        if ai == 'CITY_DEFENSE':
            return 'imperial guard'
        return 'law enforcement'
    if c in ('CRIMINAL', 'RUFFIAN'):
        return 'criminal / ruffian'
    if c == 'SPY' or ai == 'SPY':
        return 'spy'
    if c == 'HUNTER':
        return 'hunter'
    if c == 'RECON' or (c in ('WHEELED', 'HITECH') and ai == 'EXPLORE'):
        return 'recon'
    if ai in ('HEALER', 'PROPERTY_CONTROL') and dom != 'SEA':
        if c == 'HEALTH_CARE' and ai == 'HEALER':
            return 'veterinary'
        if c in ('HEALTH_CARE',) or 'MEDIVAC' in r['Type'] or 'MEDEVAC' in r['Type']:
            return 'medic'
        if ai == 'PROPERTY_CONTROL':
            return 'property support (IT)'
        return 'mechanic / repair'
    if dom == 'SEA':
        if c == 'SUBMARINE':
            return 'naval submarine'
        return SEA_AI.get(ai, 'naval warship')
    if dom == 'AIR' or c in ('BALLOON',):
        if c == 'MISSILE':
            return 'air missile'
        if c == 'AIR_RECON':
            return 'air recon'
        if ai in ('ATTACK_AIR',) or c in ('BOMBERS', 'EARLY_BOMBERS'):
            return 'air bomber'
        return 'air fighter'
    if c in ('HELICOPTER',):
        return 'helicopter'
    if c in ('MELEE',):
        return 'melee'
    if c in ('ARCHER', 'THROWING'):
        return 'archer / thrown'
    if c == 'ROCKET_LAUNCHER':
        if (r['_col'] or 0) < 70:
            return 'archer / thrown'
        return 'anti-armour / anti-air infantry'
    if c == 'MOUNTED':
        return 'mounted'
    if c == 'SIEGE':
        if ai == 'CITY_SPECIAL':
            if 'FLAME' in r['Type'] or 'PLASMA' in r['Type']:
                return 'flame'
            return 'machine gun'
        if 'SAPPER' in r['Type'] or 'MINER' in r['Type']:
            return 'siege'
        return 'siege'
    if c in ('WHEELED',):
        if ai == 'CITY_COUNTER':
            return 'anti-armour / anti-air infantry'
        return 'wheeled / APC'
    if c in ('TRACKED', 'DREADNOUGHT'):
        if 'MECHANIZED' in r['Type'] or 'APC' in r['Type']:
            return 'wheeled / APC'
        return 'armour'
    if c == 'HOVERCRAFT':
        return 'hovercraft'
    if c == 'STRIKE_TEAM':
        return 'skirmisher / special forces'
    if c in ('GUN', 'HITECH', 'CLONES', 'ROBOT', 'ASSAULT_MECH', 'NANITE'):
        if 'APC' in r['Type']:
            return 'wheeled / APC'
        if ai == 'PARADROP':
            return 'airborne infantry'
        if 'MARINE' in r['Type']:
            return 'marine infantry'
        if c in ('ROBOT', 'ASSAULT_MECH', 'NANITE'):
            return 'robot / mech'
        return 'gunpowder infantry'
    if c == 'EARLY_SPACESHIP':
        return 'space warship'
    return 'other: ' + c
