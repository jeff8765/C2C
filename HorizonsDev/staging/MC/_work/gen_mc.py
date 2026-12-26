# -*- coding: utf-8 -*-
"""Generator for batch MC of round 8 "Crescendo": fourteen units of the Industrial and Atomic eras.

Method of batch UA (round 2): every unit is a deep copy of a live UnitInfo (comments stripped) with a short list of
edits; every art define is a deep copy of a live UnitArtInfo with a new Type and Button (and sometimes fScale).
Upgrade edges INTO the new units from live units are sparse merge entries in zDepend_Horizons_MC_CIV4UnitInfos.xml
(Type + UnitUpgrades + the tags a unit merge loses: FormationType always, CivilizationNames / ExtraHoverText /
iAttackCombatModifier / iDefenseCombatModifier verbatim where the live unit has them - ENGINE_FACTS_R8_UNITS 3.2.1).

ONE table (SPEC below + TEXT + ART_REQ) holds every name, number and text.  Re-run after any edit:  python gen_mc.py
Writes: Modules/Horizons/Horizons_MC_CIV4UnitInfos.xml, Horizons_MC_CIV4ArtDefines_Unit.xml,
zDepend_Horizons_MC_CIV4UnitInfos.xml, XML/GameText/Modules/Horizons/Horizons_MC_CIV4GameText.xml, art_MC.tsv,
_work/units_MC.tsv (summary table read by verify_mc.py)."""
import copy, json, os, re
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
MC = os.path.abspath(os.path.join(HERE, '..'))
S = os.path.abspath(os.path.join(MC, '..', '..'))
MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
R = json.load(open(os.path.join(S, 'tools', 'hz_refs.json'), encoding='utf-8'))


def ln(el):
    t = el.tag
    return t.rsplit('}', 1)[-1] if isinstance(t, str) else None


def load_live(kind):
    """Type -> element, first FULL definition wins (zDepend partial patches are skipped)."""
    out = {}
    for rel in R['kinds'][kind]['files']:
        if os.path.basename(rel).lower().startswith('zdepend'):
            continue
        root = etree.parse(os.path.join(MOD, rel), etree.XMLParser(remove_comments=True, huge_tree=True)).getroot()
        for e in root.iter():
            if ln(e) == kind:
                t = [c for c in e if ln(c) == 'Type']
                if t and t[0].text and t[0].text.strip() not in out:
                    out[t[0].text.strip()] = e
    return out


UNITS = load_live('UnitInfo')
ARTS = load_live('UnitArtInfo')


def strip_ns(el):
    for e in el.iter():
        if isinstance(e.tag, str) and '}' in e.tag:
            e.tag = e.tag.split('}', 1)[1]
    return el


def X(s):
    return etree.fromstring(s.strip())


def child(el, tag):
    for c in el:
        if ln(c) == tag:
            return c
    return None


def put(el, tag, value, after=None):
    """Set leaf <tag> text, or replace/insert a block when value is an element. Inserted after <after> if new."""
    old = child(el, tag)
    new = value if isinstance(value, etree._Element) else None
    if new is None:
        new = etree.Element(tag)
        new.text = str(value)
    if old is not None:
        el.replace(old, new)
        return
    if after is None:
        el.append(new)
        return
    a = child(el, after)
    if a is None:
        raise KeyError('anchor <%s> not found for <%s>' % (after, tag))
    a.addnext(new)


def drop(el, *tags):
    for tag in tags:
        c = child(el, tag)
        if c is None:
            raise KeyError('cannot drop <%s>: not present' % tag)
        el.remove(c)


def lst(outer, inner, items):
    return X('<%s>%s</%s>' % (outer, ''.join('<%s>%s</%s>' % (inner, i, inner) for i in items), outer))


def upgrades(*types):
    return lst('UnitUpgrades', 'UnitType', types)


def unit_ais(*ais):
    return X('<UnitAIs>%s</UnitAIs>' % ''.join('<UnitAI><UnitAIType>%s</UnitAIType><bUnitAI>1</bUnitAI></UnitAI>' % a for a in ais))


def subcombats(*names):
    return lst('SubCombatTypes', 'SubCombatType', ['UNITCOMBAT_' + n for n in names])


def free_promos(*promos):
    return X('<FreePromotions>%s</FreePromotions>' % ''.join(
        '<FreePromotion><PromotionType>%s</PromotionType><bFreePromotion>1</bFreePromotion></FreePromotion>' % p for p in promos))


def unit_mods(tag, inner, key, val, pairs):
    return X('<%s>%s</%s>' % (tag, ''.join('<%s><%s>%s</%s><%s>%d</%s></%s>' % (inner, key, k, key, val, v, val, inner)
                                           for k, v in pairs), tag))


def prop_block(prop, city, plot):
    s = ['<PropertyManipulators>']
    for obj, amt in (('GAMEOBJECT_CITY', city), ('GAMEOBJECT_PLOT', plot)):
        s.append('<PropertySource><PropertySourceType>PROPERTYSOURCE_CONSTANT</PropertySourceType><PropertyType>%s</PropertyType>'
                 '<GameObjectType>%s</GameObjectType><RelationType>RELATION_SAME_PLOT</RelationType>'
                 '<iAmountPerTurn>%d</iAmountPerTurn></PropertySource>' % (prop, obj, amt))
    s.append('</PropertyManipulators>')
    return X(''.join(s))


def remesh(u, group_size, melee, ranged, groups):
    """groups = [(iRequired, early_art), ...]; keeps the clone's fMaxSpeed / fPadTime."""
    old = child(u, 'UnitMeshGroups')
    s = ['<UnitMeshGroups><iGroupSize>%d</iGroupSize><fMaxSpeed>%s</fMaxSpeed><fPadTime>%s</fPadTime>'
         '<iMeleeWaveSize>%d</iMeleeWaveSize><iRangedWaveSize>%d</iRangedWaveSize>'
         % (group_size, child(old, 'fMaxSpeed').text.strip(), child(old, 'fPadTime').text.strip(), melee, ranged)]
    for req, a in groups:
        s.append('<UnitMeshGroup><iRequired>%d</iRequired><EarlyArtDefineTag>%s</EarlyArtDefineTag></UnitMeshGroup>' % (req, a))
    s.append('</UnitMeshGroups>')
    put(u, 'UnitMeshGroups', X(''.join(s)))


# ------------------------------------------------------------------------------------------------ the table
SPECS = []   # dicts: type, src, comment, el, arts [(art type, art source, fScale or None)], merge [live Types], tech


def unit(t, src, tech, comment):
    u = strip_ns(copy.deepcopy(UNITS[src]))
    put(u, 'Type', t)
    put(u, 'Description', 'TXT_KEY_%s' % t)
    put(u, 'Civilopedia', 'TXT_KEY_%s_PEDIA' % t)
    put(u, 'Help', 'TXT_KEY_%s_HELP' % t, after='Civilopedia')
    put(u, 'PrereqTech', tech)
    d = dict(type=t, src=src, comment=comment, el=u, arts=[], merge=[], tech=tech)
    SPECS.append(d)
    return u


def art(t, src, scale=None):
    SPECS[-1]['arts'].append((t, src, scale))
    return t


def merge_from(*live):
    SPECS[-1]['merge'].extend(live)


# 1 Industrial x71 - Motor War Car (wheeled line: Siege Wagon x55 =[25]=> Armored Car x80; gap 20 of ENGINE_FACTS 2.4)
u = unit('UNIT_HZ_MOTOR_WAR_CAR', 'UNIT_ARMORED_CAR', 'TECH_COMBUSTION', 'clone of UNIT_ARMORED_CAR')
put(u, 'BonusType', 'BONUS_STEEL_WARES')
put(u, 'PrereqBonuses', lst('PrereqBonuses', 'BonusType', ['BONUS_PETROLEUM_PRODUCTS']))
put(u, 'UnitUpgrades', upgrades('UNIT_ARMORED_CAR'))
put(u, 'ObsoleteTech', 'TECH_ARMORED_VEHICLES', after='PrereqTech')
put(u, 'iCost', 760)
put(u, 'iCombat', 30)
put(u, 'iAsset', 3)
put(u, 'iPower', 40)
remesh(u, 2, 2, 0, [(2, art('ART_DEF_UNIT_HZ_MOTOR_WAR_CAR', 'ART_DEF_UNIT_ARMORED_CAR', '0.36'))])
merge_from('UNIT_SIEGE_WAGON')

# 2 Industrial x71 - Rifled Field Gun (siege: Culverin / Falconet x55, Heavy Cannon x64 -> Light Artillery x75; gap 18)
u = unit('UNIT_HZ_RIFLED_FIELD_GUN', 'UNIT_CANNON', 'TECH_STEEL', 'clone of UNIT_CANNON (Heavy Cannon)')
put(u, 'Capture', 'UNIT_HZ_RIFLED_FIELD_GUN')
put(u, 'BonusType', 'BONUS_STEEL_WARES')
put(u, 'PrereqBonuses', lst('PrereqBonuses', 'BonusType', ['BONUS_AMMUNITION']))
put(u, 'ObsoleteTech', 'TECH_ARTILLERY', after='PrereqTech')
put(u, 'iCost', 690)
put(u, 'iCombat', 28)
put(u, 'iCombatLimit', 85)
put(u, 'iCollateralDamage', 90)
put(u, 'iCollateralDamageLimit', 55)
put(u, 'iCollateralDamageMaxUnits', 5)
put(u, 'iBombardRate', 13)
put(u, 'iAsset', 4)
put(u, 'iPower', 44)
remesh(u, 2, 2, 2, [(2, art('ART_DEF_UNIT_HZ_RIFLED_FIELD_GUN', 'ART_DEF_UNIT_CANNON_GERMAN'))])
merge_from('UNIT_CULVERIN', 'UNIT_FALCONET', 'UNIT_CANNON')

# 3 Industrial x70 - Flame Pioneers (flame: Ancient Flamethrower x46 =[33]=> Flamethrower x79; gap 19)
u = unit('UNIT_HZ_FLAME_PIONEERS', 'UNIT_FLAMETHROWER', 'TECH_FIREFIGHTING', 'clone of UNIT_FLAMETHROWER')
put(u, 'UnitUpgrades', upgrades('UNIT_FLAMETHROWER'))
put(u, 'ObsoleteTech', 'TECH_AUTOMATIC_WEAPONS', after='PrereqTech')
put(u, 'iCost', 680)
put(u, 'iCombat', 28)
put(u, 'iCollateralDamage', 75)
put(u, 'iCollateralDamageLimit', 25)
put(u, 'iCollateralDamageMaxUnits', 2)
put(u, 'iPower', 80)
remesh(u, 2, 3, 3, [(2, art('ART_DEF_UNIT_HZ_FLAME_PIONEERS', 'ART_DEF_UNIT_FLAMETHROWER_GERMAN'))])
merge_from('UNIT_ANCIENT_FLAMETHROWER')

# 4 Industrial x68 - Market Hunters (hunter line ends at Big Game Hunter x63; gap 15)
u = unit('UNIT_HZ_MARKET_HUNTERS', 'UNIT_BIG_GAME_HUNTER', 'TECH_RAILROAD', 'clone of UNIT_BIG_GAME_HUNTER')
put(u, 'UnitUpgrades', upgrades('UNIT_HZ_WILDLIFE_CAPTURE_TEAM'), after='PrereqTech')
put(u, 'ObsoleteTech', 'TECH_ECOLOGY', after='PrereqTech')
put(u, 'iCost', 540)
put(u, 'iCombat', 18)
put(u, 'iAnimalCombat', 135)
put(u, 'UnitCombatMods', unit_mods('UnitCombatMods', 'UnitCombatMod', 'UnitCombatType', 'iUnitCombatMod', [('UNITCOMBAT_ANIMAL', 30)]))
put(u, 'iPower', 3)
remesh(u, 2, 2, 0, [(2, art('ART_DEF_UNIT_HZ_MARKET_HUNTERS', 'ART_DEF_UNIT_GAME_HUNTER'))])
merge_from('UNIT_BIG_GAME_HUNTER')

# 5 Atomic x87 - Wildlife Capture Team (hunter, end of the line)
u = unit('UNIT_HZ_WILDLIFE_CAPTURE_TEAM', 'UNIT_BIG_GAME_HUNTER', 'TECH_ECOLOGY', 'clone of UNIT_BIG_GAME_HUNTER')
put(u, 'PrereqBonuses', lst('PrereqBonuses', 'BonusType', ['BONUS_PHARMACEUTICALS']), after='PrereqTech')
put(u, 'iCost', 950)
put(u, 'iMoves', 3)
put(u, 'iCombat', 24)
put(u, 'iAnimalCombat', 150)
put(u, 'UnitCombatMods', unit_mods('UnitCombatMods', 'UnitCombatMod', 'UnitCombatType', 'iUnitCombatMod', [('UNITCOMBAT_ANIMAL', 40)]))
put(u, 'iAsset', 3)
put(u, 'iPower', 4)
put(u, 'FreePromotions', free_promos('PROMOTION_HUNTING_SIGHT1', 'PROMOTION_HUNTING_SIGHT2', 'PROMOTION_ENTRAPMENT1', 'PROMOTION_ENTRAPMENT2'))
remesh(u, 2, 2, 0, [(1, art('ART_DEF_UNIT_HZ_WILDLIFE_CAPTURE_TEAM', 'ART_DEF_UNIT_PARK_RANGER')), (1, 'ART_DEF_UNIT_ECOLOGIST')])

# 6 Industrial x68 - Polar Party (recon: Adventurer x52 / Survey Party x62 -> Motorcycle x75)
u = unit('UNIT_HZ_POLAR_PARTY', 'UNIT_EXPLORER', 'TECH_FOOD_PRESERVATION', 'clone of UNIT_EXPLORER; weapons of UNIT_BIG_GAME_HUNTER; dogs as UA Houndsman')
put(u, 'SubCombatTypes', subcombats('EXPLORER', 'SPECIES_HUMAN', 'WEAPON_METHOD_DISTANCE_PRIMARY', 'WEAPON_STYLE_H2H_SINGLE_HAND_ONLY',
                                    'WEAPON_STYLE_SIDEARM_SINGLE_HAND_ONLY', 'WEAPON_STYLE_DIST_TWO_HANDED', 'WEAPON_STYLE_BACKUP_SINGLE_HAND_ONLY',
                                    'WEAPON_H2H_HANDGUN', 'WEAPON_SIDEARM_KNIFE', 'WEAPON_DIST_RIFLE', 'WEAPON_BACKUP_HANDGUN',
                                    'ASSISTED_DOG', 'SPEED_FAST', 'MOTILITY_FOOT', 'QUALITY_EXCEPTIONAL', 'GROUP_PARTY', 'SIZE_MEDIUM',
                                    'HEALS_AS_PEOPLE'))
put(u, 'UnitUpgrades', upgrades('UNIT_MOTORCYCLE'))
put(u, 'BonusType', 'BONUS_DOG', after='PrereqTech')
put(u, 'ObsoleteTech', 'TECH_MOTORIZED_TRANSPORTATION', after='PrereqTech')
put(u, 'iCost', 450)
put(u, 'iCombat', 13)
put(u, 'iWithdrawalProb', 70)
put(u, 'iEarlyWithdraw', 40)
put(u, 'iAnimalCombat', 50)
put(u, 'iAsset', 2)
put(u, 'iPower', 3, after='iAsset')
put(u, 'FreePromotions', free_promos('PROMOTION_GUERILLA1', 'PROMOTION_WOODSMAN1', 'PROMOTION_COLD1', 'PROMOTION_COLD2', 'PROMOTION_COLD3'))
remesh(u, 3, 3, 0, [(1, art('ART_DEF_UNIT_HZ_POLAR_PARTY', 'ART_DEF_UNIT_SKI_PATROL')), (2, 'ART_DEF_UNIT_MASTER_HUNTER_DOG')])
merge_from('UNIT_ADVENTURER')

# 7 Atomic x82 - Long-Range Patrol (recon: Motorcycle x75 =[33]=> Unmanned Trike x108; gap 14)
u = unit('UNIT_HZ_LONG_RANGE_PATROL', 'UNIT_MOTORCYCLE', 'TECH_LOGISTICS', 'clone of UNIT_MOTORCYCLE')
put(u, 'TechTypes', X('<TechTypes><PrereqTech>TECH_RADIO</PrereqTech></TechTypes>'))
put(u, 'BonusType', 'BONUS_AUTOMOBILES')
put(u, 'ObsoleteTech', 'TECH_MILITARY_ROBOTICS', after='PrereqTech')
put(u, 'iCost', 1050)
put(u, 'iCombat', 32)
put(u, 'iAnimalCombat', 40)
put(u, 'iAsset', 6)
put(u, 'iPower', 32)
remesh(u, 2, 2, 0, [(2, art('ART_DEF_UNIT_HZ_LONG_RANGE_PATROL', 'ART_DEF_UNIT_JEEP_AFRICAN'))])
merge_from('UNIT_MOTORCYCLE')

# 8 Atomic x90 - Detective Squad (law: Police Car x76 =[33]=> Police Mech; Police APC x81 =[14]=> SWAT Team x95)
u = unit('UNIT_HZ_DETECTIVE_SQUAD', 'UNIT_POLICE_CAR', 'TECH_COMPUTER_NETWORKS', 'clone of UNIT_POLICE_CAR, without the cargo of a car')
put(u, 'TechTypes', X('<TechTypes><PrereqTech>TECH_CRIMINOLOGY</PrereqTech></TechTypes>'))
put(u, 'UnitUpgrades', upgrades('UNIT_SWAT_TEAM'))
put(u, 'ObsoleteTech', 'TECH_FORENSICS', after='PrereqTech')
drop(u, 'SpecialCargo', 'SMNotSpecialCargo', 'DomainCargo', 'iCargo')
put(u, 'iCost', 1300)
put(u, 'iBaseUpkeep', 11)
put(u, 'iMoves', 3)
put(u, 'VisibilityIntensityTypes', X('<VisibilityIntensityTypes>'
                                     '<VisibilityIntensityType><InvisibleType>INVISIBLE_DISGUISED</InvisibleType><iIntensity>9</iIntensity></VisibilityIntensityType>'
                                     '<VisibilityIntensityType><InvisibleType>INVISIBLE_POLITICAL</InvisibleType><iIntensity>3</iIntensity></VisibilityIntensityType>'
                                     '</VisibilityIntensityTypes>'))
put(u, 'iCombat', 45)
put(u, 'iInvestigation', 150)
put(u, 'iAsset', 12)
put(u, 'iPower', 45)
put(u, 'PropertyManipulators', prop_block('PROPERTY_CRIME', -34, -18))
remesh(u, 2, 2, 0, [(2, art('ART_DEF_UNIT_HZ_DETECTIVE_SQUAD', 'ART_DEF_UNIT_SPECIAL_AGENT'))])
merge_from('UNIT_POLICE_CAR')

# 9 Atomic x80 - Motor Torpedo Boat (Torpedo Boat x70 =[25]=> Stealth Destroyer x95)
u = unit('UNIT_HZ_MOTOR_TORPEDO_BOAT', 'UNIT_TORPEDO_BOAT', 'TECH_COAST_GUARD', 'clone of UNIT_TORPEDO_BOAT')
put(u, 'UnitAIs', unit_ais('UNITAI_ATTACK_SEA', 'UNITAI_RESERVE_SEA', 'UNITAI_PIRATE_SEA', 'UNITAI_EXPLORE_SEA'))
drop(u, 'NotUnitAIs', 'PrereqOrCivics')
put(u, 'ObsoleteTech', 'TECH_STEALTH', after='PrereqTech')
put(u, 'iCost', 950)
put(u, 'iMoves', 6)
put(u, 'iCombat', 42)   # review FIX 1: 48 at 950 out-valued every sea unit of x78-80 per hammer
put(u, 'iWithdrawalProb', 40)
put(u, 'TerrainAttacks', unit_mods('TerrainAttacks', 'TerrainAttack', 'TerrainType', 'iTerrainAttack',
                                   [('TERRAIN_COAST', 35), ('TERRAIN_COAST_POLAR', 35), ('TERRAIN_COAST_TROPICAL', 35)]))
put(u, 'UnitAttackMods', unit_mods('UnitAttackMods', 'UnitAttackMod', 'UnitType', 'iModifier',
                                   [('UNIT_DREADNOUGHT_SHIP', 50), ('UNIT_WW2_BATTLESHIP', 50), ('UNIT_CRUISER', 50), ('UNIT_HEAVY_CRUISER', 50)]))
put(u, 'iAsset', 4)
put(u, 'iPower', 34)
remesh(u, 1, 1, 1, [(1, art('ART_DEF_UNIT_HZ_MOTOR_TORPEDO_BOAT', 'ART_DEF_UNIT_TORPEDO_BOAT', '0.40'))])
merge_from('UNIT_TORPEDO_BOAT')

# 10 Industrial x68 - Tramp Steamer (sea trade: Clipper Merchant x61 =[19]=> Liberty Merchant x80)
u = unit('UNIT_HZ_TRAMP_STEAMER', 'UNIT_CLIPPER_MERCHANT', 'TECH_SCREW_PROPELLER', 'clone of UNIT_CLIPPER_MERCHANT')
put(u, 'BonusType', 'BONUS_COAL', after='PrereqTech')
put(u, 'PrereqBonuses', lst('PrereqBonuses', 'BonusType', ['BONUS_IRON_WARES', 'BONUS_STEEL_WARES']), after='BonusType')
put(u, 'iCost', 540)
put(u, 'iMoves', 5)
put(u, 'iBaseTrade', 110)
put(u, 'iCombat', 12)
remesh(u, 1, 1, 1, [(1, art('ART_DEF_UNIT_HZ_TRAMP_STEAMER', 'ART_DEF_UNIT_TRANSPORT', '0.72'))])
merge_from('UNIT_CLIPPER_MERCHANT')

# 11 Industrial x68 - Survey Ship (sea explorers end at Sloop / Brigantine x55)
u = unit('UNIT_HZ_SURVEY_SHIP', 'UNIT_SLOOP', 'TECH_HZ_OCEANOGRAPHY', 'clone of UNIT_SLOOP, steam class')
put(u, 'Combat', 'UNITCOMBAT_STEAM_SHIPS')
sub = child(u, 'SubCombatTypes')
for c in sub:
    if c.text == 'UNITCOMBAT_WEAPON_BACKUP_LIGHT_CROSSBOW':
        c.text = 'UNITCOMBAT_WEAPON_BACKUP_HANDGUN'
put(u, 'UnitAIs', unit_ais('UNITAI_EXPLORE_SEA', 'UNITAI_ESCORT_SEA', 'UNITAI_RESERVE_SEA'))
put(u, 'UnitUpgrades', upgrades('UNIT_CG_CUTTER'))
drop(u, 'TechTypes', 'UnitAttackMods', 'UnitDefenseMods', 'BonusProductionModifiers')
put(u, 'ObsoleteTech', 'TECH_COAST_GUARD', after='PrereqTech')
put(u, 'BonusType', 'BONUS_COAL')
put(u, 'PrereqBonuses', lst('PrereqBonuses', 'BonusType', ['BONUS_IRON_WARES', 'BONUS_STEEL_WARES']))
put(u, 'iCost', 560)
put(u, 'iMoves', 6)
put(u, 'iCombat', 16)
put(u, 'iBombardRate', 0)
put(u, 'iAsset', 2)
put(u, 'iPower', 20)
remesh(u, 1, 1, 1, [(1, art('ART_DEF_UNIT_HZ_SURVEY_SHIP', 'ART_DEF_UNIT_ADVANCED_IRONCLAD', '0.16'))])
merge_from('UNIT_SLOOP')

# 12 Industrial x73 - Mounted Rifles (mounted: Cavalry x65 =[13]=> Trench Cavalry x78)
u = unit('UNIT_HZ_MOUNTED_RIFLES', 'UNIT_CAVALRY', 'TECH_IMPERIALISM', 'clone of UNIT_CAVALRY')
drop(u, 'bNoDefensiveBonus')
put(u, 'ObsoleteTech', 'TECH_TRENCH_WARFARE', after='PrereqTech')
put(u, 'iCost', 700)
put(u, 'iCombat', 30)
put(u, 'iPower', 30)
remesh(u, 3, 3, 3, [(2, art('ART_DEF_UNIT_HZ_MOUNTED_RIFLES', 'ART_DEF_UNIT_OUTLAW'))])
merge_from('UNIT_CAVALRY')

# 13 Atomic x78 - Trench Sniper (strike team: Sniper x67 =[21]=> Modern Sniper x88)
u = unit('UNIT_HZ_TRENCH_SNIPER', 'UNIT_SNIPER', 'TECH_TRENCH_WARFARE', 'clone of UNIT_SNIPER')
put(u, 'iCost', 900)
put(u, 'iCombat', 34)
put(u, 'iFirstStrikes', 2)
put(u, 'iAsset', 9)
put(u, 'iPower', 30)
remesh(u, 1, 1, 0, [(1, art('ART_DEF_UNIT_HZ_TRENCH_SNIPER', 'ART_DEF_UNIT_TRENCH_INFANTRY_ENGLISH'))])
merge_from('UNIT_SNIPER')

# 14 Industrial x67 - Francs-Tireurs (irregulars: Partisan x63 =[17]=> Guerrilla x80)
u = unit('UNIT_HZ_FRANCS_TIREURS', 'UNIT_PARTISAN', 'TECH_MILITARY_SCIENCE', 'clone of UNIT_PARTISAN')
put(u, 'iCost', 640)
put(u, 'iCombat', 28)
put(u, 'iPower', 24)
remesh(u, 3, 3, 0, [(3, art('ART_DEF_UNIT_HZ_FRANCS_TIREURS', 'ART_DEF_UNIT_PARK_RANGER_AFRICAN'))])
merge_from('UNIT_PARTISAN')


# ------------------------------------------------------------------------------------------------ text
TEXT = {
 'UNIT_HZ_MOTOR_WAR_CAR': ('Motor War Car',
  "The first armoured fighting vehicles were ordinary motor cars given steel plates and machine guns. In 1899 the British engineer Frederick Simms mounted a Maxim gun behind an iron shield on a four-wheeled motor quadricycle, his Motor Scout. His next design, the Motor War Car, was built by Vickers, Sons and Maxim and shown at the Crystal Palace in London in April 1902: a Daimler chassis covered in armour 6 millimetres thick, two Maxim guns in revolving turrets, a crew of four and a top speed of about 14 kilometres an hour. In the same year a French armoured car with a Hotchkiss gun was shown in Brussels, and in 1904 Austro-Daimler built one with four-wheel drive and a rotating turret. Armies were slow to buy them; the first effective use in combat came in August 1914, when Belgian troops fitted armour and machine guns to touring cars.",
  "The first armoured car: fast in open country and good for scouting and raids, but weak in forests and jungle. It needs steel and petroleum products and upgrades to the armored car."),
 'UNIT_HZ_RIFLED_FIELD_GUN': ('Rifled Field Gun',
  "In the middle of the nineteenth century artillery changed as fast as the infantry rifle. Barrels were rifled so that long shells spun in flight and flew farther and straighter than round shot, and loading moved from the muzzle to the breech. In Britain the rifled breech-loading guns of William Armstrong, built up from a wrought-iron tube and shrunk-on coils, were adopted in 1858 and used in China during the Second Opium War, although Britain went back to muzzle-loaders in 1865. Prussia equipped its batteries with steel breech-loaders made by Krupp. In the Franco-Prussian War of 1870 they fired shells that burst on impact and had a longer range and a higher rate of fire than the French bronze muzzle-loaders with their time fuses. At Sedan, on 1 and 2 September 1870, the two German armies around the French brought 774 guns, and the bombardment from all sides forced the army to surrender together with the emperor Napoleon III.",
  "The field gun of the industrial age, between the Renaissance cannon and light artillery: it attacks cities and damages several defenders at once. It needs a cannon forge, steel and ammunition."),
 'UNIT_HZ_FLAME_PIONEERS': ('Flame Pioneers',
  "The modern flamethrower grew out of the fire engine. In 1901 the German engineer Richard Fiedler submitted portable flame projectors to the army, and Bernhard Reddemann, an army officer who had served as a fireman, converted steam-powered fire engines into flamethrowers and demonstrated his design in 1907. From 1908 the two worked together, an experimental company of pioneers, the German army's combat engineers, tested the weapons, and in 1911 the army accepted its first flamethrower. The weapon was first used in the war on 26 February 1915, and on 30 July 1915 it was used in a concerted attack against British trenches at Hooge, near Ypres. Flame drove defenders out of trenches and bunkers and was feared out of all proportion to its range, which was short; the men who carried the fuel on their backs were easy targets.",
  "An early flame unit for clearing trenches, forests and fortified cities: strong against foot soldiers and animals, it damages several defenders at once. It needs chemicals and petroleum products and upgrades to the flamethrower."),
 'UNIT_HZ_MARKET_HUNTERS': ('Market Hunters',
  "In nineteenth-century North America market hunters killed wild animals for sale, working in organised outfits that could strip an area of game in a short time: passenger pigeons, whose meat was sold as cheap food, ducks and geese for city markets, and bison for their hides. Railways turned the trade into an industry. They carried hunters to the herds and the kill to the cities; in the winter of 1872 to 1873 alone more than 1.5 million bison were shipped east by train, and the hides became machine belts, coats and rugs. Within a decade fewer than a hundred bison were left in the wild, and the last passenger pigeon, Martha, died in the Cincinnati Zoo on 1 September 1914. The losses led to the Lacey Act of 1900, which made it a federal crime in the United States to sell game poached in one state in another, and to the end of commercial hunting.",
  "A stronger hunter for the railway age: it clears dangerous animals quickly and brings food home from the kill. It upgrades to the wildlife capture team."),
 'UNIT_HZ_WILDLIFE_CAPTURE_TEAM': ('Wildlife Capture Team',
  "By 1895 the southern white rhinoceros was believed to be extinct, but a small population, perhaps twenty to a hundred animals, survived in Zululand and was protected in what is now the Hluhluwe-iMfolozi Park. By the 1950s the reserve held about four hundred. To spread them to other reserves the Natal Parks Board needed a way to move an animal weighing close to two tonnes without killing it. In 1960 and 1961 the veterinarian Toni Harthoorn worked out how to immobilise white rhinos with drugs fired from a dart, and the warden Ian Player led the teams of Operation Rhino that crated the sleeping animals and drove them away. Etorphine, first prepared in 1960 and quickly reversed by an antidote, made the method safer still. Over the following decade hundreds of white rhinos were sent to other reserves across their former range, the start of the subspecies' recovery.",
  "A hunter of the age of ecology that brings animals back alive: strong against wild animals and far more likely to capture them. It needs pharmaceuticals."),
 'UNIT_HZ_POLAR_PARTY': ('Polar Party',
  "Polar travel became a craft of its own at the end of the nineteenth century. In 1888 Fridtjof Nansen and five companions crossed the Greenland ice sheet from east to west on skis, setting out on 15 August and reaching Godthaab on 3 October. In 1893 he let his ship Fram freeze into the Arctic pack and drift with it, and with one companion pushed north on skis and dog sledges to a record latitude of 86 degrees 14 minutes. Roald Amundsen modelled his party's clothing on the reindeer and wolf skins of the Netsilik Inuit and, like Nansen, trusted skis and sledge dogs above everything else. With four companions, four sledges and 52 dogs he set out for the South Pole on 19 October 1911 and reached it on 14 December, about five weeks before the British party of Robert Falcon Scott.",
  "An explorer for the age of polar expeditions: it travels with sledge dogs, ignores terrain costs and moves and fights well on taiga, tundra and permafrost. It needs dogs and upgrades to the motorcycle."),
 'UNIT_HZ_LONG_RANGE_PATROL': ('Long-Range Patrol',
  "Motor vehicles let small parties scout across country that armies had thought impassable. Between the wars the British officer Ralph Bagnold explored the Libyan Desert by car, learning how to drive over dunes, keep vehicles running far from help and find his way with a sun compass he designed himself; he described the journeys in his book Libyan Sands, published in 1935. In June 1940, with Italy at war, General Archibald Wavell let him raise the unit that became the Long Range Desert Group in Egypt. Its patrols of stripped-down trucks, each fitted with Bagnold's sun compass, drove deep behind the enemy lines to gather intelligence, kept a road watch on the coast road between Tripoli and Benghazi, guided raiding parties and agents across the desert and made raids of their own, until the group was disbanded on 1 August 1945.",
  "A scout of the motor age for long journeys through open and desert country: fast, hard to catch and able to spot camouflaged units. It needs automobiles and fuel and upgrades to the unmanned trike."),
 'UNIT_HZ_DETECTIVE_SQUAD': ('Detective Squad',
  "Police detectives had worked in plain clothes since the nineteenth century, but in the 1960s and 1970s their records moved from card indexes onto computers that could be searched across a whole country. In the United States the Federal Bureau of Investigation set up the National Crime Information Center in 1967, a central database of wanted persons and stolen property shared by police forces everywhere in the country. In Britain the Police National Computer went live in 1974; its first application was an index of stolen vehicles that any force could consult. Together with crime laboratories, fingerprint collections and patrol cars linked by radio, such systems let an officer check a name or a vehicle against national records while a suspect was still at hand.",
  "A plain-clothes police unit for the computer age: it fights crime in the city where it is stationed, uncovers disguised spies and criminals and investigates. It upgrades to the SWAT team."),
 'UNIT_HZ_MOTOR_TORPEDO_BOAT': ('Motor Torpedo Boat',
  "Petrol engines made torpedo boats small and fast enough to dash in, fire and get away before heavy guns could find them. The British and Italian navies developed such boats shortly before and during the First World War. In December 1917 an Italian MAS boat sank the battleship Wien in the harbour of Trieste, and on 10 June 1918 MAS 15, one of a pair of boats led by Luigi Rizzo, torpedoed the Austro-Hungarian battleship Szent Istvan, which capsized off the island of Premuda; the boat is preserved in Rome. In the Second World War every major navy used them in coastal waters: British motor torpedo boats, German fast boats that the Allies called E-boats, and the American PT boats, the letters standing for patrol torpedo. Most were about 17 to 23 metres long and could make 30 to 40 knots.",
  "A fast coastal attack boat between the torpedo boat and the stealth destroyer: strong against battleships, dreadnoughts and cruisers, above all near the coast. It needs steel and petroleum products."),
 'UNIT_HZ_TRAMP_STEAMER': ('Tramp Steamer',
  "A tramp ship has no fixed timetable or regular ports of call: it takes whatever cargo pays, wherever it is offered, unlike a liner that keeps a published schedule. The tramp trade took off in Britain in the middle of the nineteenth century, once steamships became cheaper to run than sailing ships and the demand for coal to fuel them created cargoes of its own. Efficient engines settled the contest with sail. In 1866 Alfred Holt's Agamemnon, fitted with a compact compound engine of his own design, steamed from Liverpool to Hong Kong in 65 days with two or three times the cargo of a tea clipper, and after the Suez Canal opened in 1869 the clippers lost the China trade within a few years. Tramp steamers carried coal, grain and ore around the world; their successors, the bulk carriers, still do.",
  "A steam merchant ship between the clipper and the Liberty ship: send it to a distant foreign city for a trade mission, which needs open borders. It needs coal and iron or steel."),
 'UNIT_HZ_SURVEY_SHIP': ('Survey Ship',
  "Charts are made by ships that measure. In 1795 the British Admiralty appointed Alexander Dalrymple its first Hydrographer, and under Francis Beaufort, Hydrographer from 1829 to 1855, naval survey ships charted coasts and harbours around the world. Steam made the work faster and let a ship hold its position over deep water while it sounded or dredged. On the Challenger expedition of 1872 to 1876 a warship refitted as a floating laboratory sailed about 127,600 kilometres, made 492 deep-sea soundings and, on 23 March 1875, measured a depth of 8,184 metres between Guam and Palau, at the place now called the Challenger Deep. The scientific report of the voyage filled 50 volumes and described about 4,700 new species of marine life.",
  "A steam explorer for the age of oceanography: fast, with a long reach for mapping coasts and oceans and escorting fleets. It needs coal and upgrades to the coast guard cutter."),
 'UNIT_HZ_MOUNTED_RIFLES': ('Mounted Rifles',
  "Mounted rifles rode to battle and fought on foot. The 1911 Encyclopaedia Britannica put the difference in one line: \"Mounted rifles are half cavalry, mounted infantry merely specially mobile infantry.\" Colonial forces raised many such regiments, among them the Victorian Mounted Rifles of 1885, whose men brought their own horses, and the Cape Mounted Rifles. In the Second Boer War of 1899 to 1902 the British raised mounted units such as the Imperial Light Horse and the Imperial Yeomanry to match the speed of the Boer commandos. In the First World War the Australian Light Horse and the New Zealand Mounted Rifles Brigade fought in Sinai and Palestine, and at Beersheba in 1917 the 4th Light Horse Brigade made one of the last great mounted charges.",
  "Cavalry for the age of the rifle: fast, and unlike other horsemen it keeps the defensive bonus of terrain because it fights dismounted. It needs horses, firearms and ammunition and upgrades to trench cavalry."),
 'UNIT_HZ_TRENCH_SNIPER': ('Trench Sniper',
  "On the static fronts of the First World War a hidden marksman could dominate a stretch of trench. It was common for a British regiment to lose five men a day to German snipers who could not be located. The English cricketer, explorer and writer Hesketh Hesketh-Prichard set out to change this. He calibrated and corrected the army's few telescopic sights, devised an armoured double loophole for observers, and raised dummy heads above the parapet to draw enemy snipers into giving themselves away. In August 1916 he founded the First Army School of Sniping, Observation and Scouting at Linghem in northern France. A friend estimated that his work saved more than 3,500 lives, and he told the story in his book Sniping in France, published in 1920.",
  "The marksman of the trench war: hard to see, quick to strike first and dangerous to explorers, civilians and dogs; it can also sabotage. It upgrades to the modern sniper."),
 'UNIT_HZ_FRANCS_TIREURS': ('Francs-Tireurs',
  "Francs-tireurs, free shooters, grew out of the rifle clubs and unofficial military societies formed in eastern France around the Luxembourg crisis of 1867. Their members wore no uniform and elected their own officers. When the German armies invaded during the Franco-Prussian War of 1870 and 1871, bands of francs-tireurs harassed them behind the front, and on 22 January 1871 one of them blew up the railway bridge over the Moselle at Fontenoy-sur-Moselle. The Germans refused to treat them as soldiers: captured francs-tireurs were executed as armed civilians, the German press called them murderers and highwaymen, and ambushes were answered with harsh reprisals against the nearest village or town, in which civilians were killed. The argument over who may lawfully fight in a war went on long after.",
  "Irregular riflemen of the industrial age: they cross any terrain, hide their nationality and can strike without a declaration of war, but they cannot defend cities and they raise crime where they stand. They upgrade to the guerrilla."),
}

# ------------------------------------------------------------------------------------------------ art requests
ART_REQ = {
 'UNIT_HZ_MOTOR_WAR_CAR': "An early 1900s armoured car seen from the side: a tall, boat-shaped box of grey riveted steel plates on four spoked wheels, with two small round turrets each holding a machine-gun barrel. Grey steel, black tyres and a pale road; a heavy, clumsy silhouette.",
 'UNIT_HZ_RIFLED_FIELD_GUN': "A dark steel breech-loading field gun of the 1870s on a wooden two-wheeled carriage, a gunner in a spiked helmet sliding a long pointed shell into the open breech. Dark gun-metal, brown wood and Prussian blue; the gun barrel and the shell are the main shapes.",
 'UNIT_HZ_FLAME_PIONEERS': "A First World War soldier in field grey and steel helmet carrying a round fuel tank on his back, a second man aiming a nozzle that throws a long orange jet of flame across a muddy trench. Field grey and mud brown with one bright orange flame; strong diagonal of the flame.",
 'UNIT_HZ_MARKET_HUNTERS': "A nineteenth-century hunter in a broad hat and long coat with a heavy rifle on a crossed-stick rest, a pile of stacked hides behind him and a railway track with a steam train on the prairie horizon. Dusty browns and ochre under a wide pale sky; the rifle and the train are the key shapes.",
 'UNIT_HZ_WILDLIFE_CAPTURE_TEAM': "A ranger in khaki kneeling beside a sleeping white rhinoceros with a feathered dart in its shoulder, a second ranger steadying a wooden crate on the back of a truck. Khaki, rhino grey and savanna gold; calm and careful, not violent.",
 'UNIT_HZ_POLAR_PARTY': "A polar explorer in fur clothing on skis leading a sledge pulled by a team of grey and white sledge dogs across white ice, a small flag on the sledge. Snow white, ice blue and dark fur brown; the dog team in a long diagonal.",
 'UNIT_HZ_LONG_RANGE_PATROL': "An open desert truck with no doors or windscreen, loaded with fuel cans and a mounted machine gun, crossing sand dunes; a navigator stands holding a flat brass sun compass. Sand yellow, faded green and brass; dunes and a hot pale sky.",
 'UNIT_HZ_DETECTIVE_SQUAD': "Two detectives in 1960s raincoats and hats, one holding a teleprinter printout, standing in front of a wall of computer tape drives with spinning reels. Grey, navy and a cold fluorescent white; one red file folder for contrast.",
 'UNIT_HZ_MOTOR_TORPEDO_BOAT': "A small, low grey motor boat racing across the sea at full speed with a high white bow wave, a torpedo tube on its deck and a torpedo just leaving it. Steel grey and sea green with white spray; strong sense of speed.",
 'UNIT_HZ_TRAMP_STEAMER': "A plain black-hulled cargo steamer with one tall funnel trailing coal smoke, masts with derricks and a rust-streaked hull, riding low in a grey sea. Black, rust red and smoke grey; a working ship, not a liner.",
 'UNIT_HZ_SURVEY_SHIP': "A three-masted steam warship with a single funnel lying still on a calm sea, a sounding line running over the side from a platform and a brass sounding machine on deck. Navy black and white hull, brass details and deep ocean blue.",
 'UNIT_HZ_MOUNTED_RIFLES': "A rider in a khaki uniform and slouch hat with one side of the brim turned up, rifle in hand, his horse standing while a second man kneels to fire beside it on a dry veldt. Khaki, horse brown and dusty gold grass.",
 'UNIT_HZ_TRENCH_SNIPER': "A First World War marksman in khaki lying behind a steel loophole plate in a trench parapet, eye to a rifle with a long telescopic sight, sandbags around him. Khaki, sandbag beige and muddy grey; the scope as the main line.",
 'UNIT_HZ_FRANCS_TIREURS': "Two French irregular riflemen of 1870 in civilian coats, berets and armbands, crouched by a stone wall at the edge of a wood with long rifles, a railway bridge behind them. Dark blue, brown and autumn green.",
}


# ------------------------------------------------------------------------------------------------ writers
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


HZM = os.path.join(MC, 'Modules', 'Horizons')


def write_units():
    out = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, round 8, batch MC: fourteen units of the Industrial and Atomic eras. Every unit is a copy of a live unit of the same role with a short list of edits (staging/MC/notes_MC.md) and reuses a live model; generated by _work/gen_mc.py -->',
           '<Civ4UnitInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4UnitSchema.xml">', '\t<UnitInfos>']
    for d in SPECS:
        out.append('\t\t<!-- %s: %s -->' % (TEXT[d['type']][0], d['comment']))
        ser(d['el'], 2, out)
    out += ['\t</UnitInfos>', '</Civ4UnitInfos>', '']
    write(os.path.join(HZM, 'Horizons_MC_CIV4UnitInfos.xml'), out)


MERGE_RESTATE = ('CivilizationNames', 'ExtraHoverText', 'iAttackCombatModifier', 'iDefenseCombatModifier')


def write_merges():
    targets = {}
    for d in SPECS:
        for live in d['merge']:
            targets.setdefault(live, []).append(d['type'])
    out = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, round 8, batch MC: upgrade edges from live units INTO the new MC units. -->',
           '<!-- Sparse merge entries: Type + UnitUpgrades (lists are united, CvUnitInfo::copyNonDefaults) + FormationType restated as -->',
           '<!-- FORMATION_TYPE_DEFAULT (the engine then keeps the live value) + any of CivilizationNames / ExtraHoverText / -->',
           '<!-- iAttackCombatModifier / iDefenseCombatModifier the live unit has, verbatim (ENGINE_FACTS_R8_UNITS 3.2.1). Generated by _work/gen_mc.py -->',
           '<Civ4UnitInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4UnitSchema.xml">', '\t<UnitInfos>']
    for live in sorted(targets):
        src = UNITS[live]
        e = etree.Element('UnitInfo')
        put(e, 'Type', live)
        for tag in MERGE_RESTATE:
            c = child(src, tag)
            if c is not None:
                put(e, tag, strip_ns(copy.deepcopy(c)))
        put(e, 'UnitUpgrades', upgrades(*targets[live]))
        put(e, 'FormationType', 'FORMATION_TYPE_DEFAULT')
        ser(e, 2, out)
    out += ['\t</UnitInfos>', '</Civ4UnitInfos>', '']
    write(os.path.join(HZM, 'zDepend_Horizons_MC_CIV4UnitInfos.xml'), out)
    return targets


def write_arts():
    out = ['<?xml version="1.0" encoding="utf-8"?>',
           '<!-- Horizons module, round 8, batch MC: unit art defines. Every model, animation and shadow is a live one; new are the Type, the Button and sometimes fScale -->',
           '<Civ4ArtDefines xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:noNamespaceSchemaLocation="..\\..\\Xml\\Schema\\Caveman2Cosmos.xsd">',
           '\t<UnitArtInfos>']
    for d in SPECS:
        for at, asrc, scale in d['arts']:
            a = strip_ns(copy.deepcopy(ARTS[asrc]))
            put(a, 'Type', at)
            put(a, 'Button', 'Art/Interface/Buttons/Horizons/%s.dds' % d['type'][len('UNIT_'):].lower())
            if scale:
                put(a, 'fScale', scale)
            out.append('\t\t<!-- %s: clone of %s (model %s)%s -->' % (TEXT[d['type']][0], asrc, (child(a, 'NIF').text or '').strip(),
                                                                       ', fScale %s' % scale if scale else ''))
            ser(a, 2, out)
    out += ['\t</UnitArtInfos>', '</Civ4ArtDefines>', '']
    write(os.path.join(HZM, 'Horizons_MC_CIV4ArtDefines_Unit.xml'), out)


def esc(s):
    assert not re.search(r'[<>&%]', s), s
    s.encode('ascii')
    return s.replace('"', '&quot;')


def write_text():
    out = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for d in SPECS:
        t = d['type']
        name, pedia, helpt = TEXT[t]
        for key, val in (('TXT_KEY_%s' % t, name), ('TXT_KEY_%s_PEDIA' % t, pedia), ('TXT_KEY_%s_HELP' % t, helpt)):
            out += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % key, '\t\t<English>%s</English>' % esc(val), '\t</TEXT>']
    out += ['</Civ4GameText>', '']
    write(os.path.join(MC, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_MC_CIV4GameText.xml'), out)


def write_art_requests():
    rows = ['id\tkind\tsubject\tbrief']
    for d in SPECS:
        t = d['type']
        rows.append('\t'.join([t[len('UNIT_'):].lower(), 'icon', '%s (unit)' % TEXT[t][0], esc(ART_REQ[t])]))
    write(os.path.join(MC, 'art_MC.tsv'), rows + [''])


def leaf(u, tag):
    c = child(u, tag)
    return (c.text or '').strip() if c is not None and not [k for k in c if ln(k)] else ''


def write_summary(targets):
    rows = ['type\tname\tclone\ttech\tobsolete\tcombat\tdomain\tcost\tstrength\tmoves\tupgrades\tmerged_from\tarts']
    for d in SPECS:
        u = d['el']
        ups = [c.text for c in child(u, 'UnitUpgrades')] if child(u, 'UnitUpgrades') is not None else []
        rows.append('\t'.join([d['type'], TEXT[d['type']][0], d['src'], leaf(u, 'PrereqTech'), leaf(u, 'ObsoleteTech'),
                               leaf(u, 'Combat'), leaf(u, 'Domain'), leaf(u, 'iCost'), leaf(u, 'iCombat'), leaf(u, 'iMoves'),
                               ','.join(ups), ','.join(d['merge']), ','.join(a[0] for a in d['arts'])]))
    write(os.path.join(HERE, 'units_MC.tsv'), rows + [''])


if __name__ == '__main__':
    write_units()
    targets = write_merges()
    write_arts()
    write_text()
    write_art_requests()
    write_summary(targets)
    for d in SPECS:
        print('%-32s %-22s %-26s pedia %3d words' % (d['type'], TEXT[d['type']][0], d['tech'], len(TEXT[d['type']][1].split())))
    print('units:', len(SPECS), ' art defines:', sum(len(d['arts']) for d in SPECS), ' merge entries:', len(targets))
