# -*- coding: utf-8 -*-
"""Generator for batch UA (16 units across the Earth eras).

Every unit is a deep copy of a live UnitInfo (comments stripped) with a short list of edits; every art define is a
deep copy of a live UnitArtInfo with a new Type and Button.  Re-run after any edit:  python gen_ua.py
Writes the four deliverables of the batch (unit infos, art defines, game text, art requests)."""
import json, os, re, copy
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
UA = os.path.abspath(os.path.join(HERE, '..'))
S = os.path.abspath(os.path.join(UA, '..', '..'))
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
    """Parse an XML fragment (one element)."""
    return etree.fromstring(s.strip())


def child(el, tag):
    for c in el:
        if ln(c) == tag:
            return c
    return None


def put(el, tag, value, after=None):
    """Set leaf <tag> text, or replace/insert block when value is an element. Inserted after <after> if new."""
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


def clone_unit(src):
    return strip_ns(copy.deepcopy(UNITS[src]))


def clone_art(src):
    return strip_ns(copy.deepcopy(ARTS[src]))


def upgrades(*types):
    return X('<UnitUpgrades>%s</UnitUpgrades>' % ''.join('<UnitType>%s</UnitType>' % t for t in types))


def mesh(group_size, melee, ranged, groups):
    """groups = [(iRequired, early_art), ...]"""
    s = ['<UnitMeshGroups><iGroupSize>%d</iGroupSize><fMaxSpeed>1.75</fMaxSpeed><fPadTime>1</fPadTime>'
         '<iMeleeWaveSize>%d</iMeleeWaveSize><iRangedWaveSize>%d</iRangedWaveSize>' % (group_size, melee, ranged)]
    for req, art in groups:
        s.append('<UnitMeshGroup><iRequired>%d</iRequired><EarlyArtDefineTag>%s</EarlyArtDefineTag></UnitMeshGroup>' % (req, art))
    s.append('</UnitMeshGroups>')
    return X(''.join(s))


def remesh(u, group_size, melee, ranged, groups):
    """Replace the mesh groups but keep the clone's own fMaxSpeed / fPadTime (ships use 2.25)."""
    old = child(u, 'UnitMeshGroups')
    m = mesh(group_size, melee, ranged, groups)
    for tag in ('fMaxSpeed', 'fPadTime'):
        if child(old, tag) is not None:
            child(m, tag).text = child(old, tag).text
    put(u, 'UnitMeshGroups', m)


def free_promos(*promos):
    return X('<FreePromotions>%s</FreePromotions>' % ''.join(
        '<FreePromotion><PromotionType>%s</PromotionType><bFreePromotion>1</bFreePromotion></FreePromotion>' % p for p in promos))


def prop_block(prop, city, plot=None):
    s = ['<PropertyManipulators>']
    for obj, amt in (('GAMEOBJECT_CITY', city), ('GAMEOBJECT_PLOT', plot)):
        if amt is None:
            continue
        s.append('<PropertySource><PropertySourceType>PROPERTYSOURCE_CONSTANT</PropertySourceType><PropertyType>%s</PropertyType>'
                 '<GameObjectType>%s</GameObjectType><RelationType>RELATION_SAME_PLOT</RelationType>'
                 '<iAmountPerTurn>%d</iAmountPerTurn></PropertySource>' % (prop, obj, amt))
    s.append('</PropertyManipulators>')
    return X(''.join(s))


def heal_block(people, people_adj, animals, animals_adj):
    return X('<HealUnitCombatTypes>'
             '<HealUnitCombatType><UnitCombatType>UNITCOMBAT_HEALS_AS_PEOPLE</UnitCombatType><iHeal>%d</iHeal><iAdjacentHeal>%d</iAdjacentHeal></HealUnitCombatType>'
             '<HealUnitCombatType><UnitCombatType>UNITCOMBAT_HEALS_AS_ANIMALS</UnitCombatType><iHeal>%d</iHeal><iAdjacentHeal>%d</iAdjacentHeal></HealUnitCombatType>'
             '</HealUnitCombatTypes>' % (people, people_adj, animals, animals_adj))


def entertain_block(normal, normal_anarchy, exalted, exalted_anarchy):
    return X('<Actions><Action><MissionType>MISSION_ENTERTAIN_CITY</MissionType><bKill>0</bKill><ActionOutcomes>'
             '<Outcome><OutcomeType>OUTCOME_ENTERTAIN_CITY</OutcomeType><iChance>80</iChance><Commerces><iCommerce>0</iCommerce><iCommerce>0</iCommerce>'
             '<iCommerce><Adapt><ID>ADAPT_DEFAULT</ID><Constant>%d</Constant></Adapt></iCommerce></Commerces>'
             '<iReduceAnarchyLength>%d</iReduceAnarchyLength><bKill>1</bKill></Outcome>'
             '<Outcome><OutcomeType>OUTCOME_ENTERTAIN_CITY_EXALTED</OutcomeType><iChance>20</iChance><Commerces><iCommerce>0</iCommerce><iCommerce>0</iCommerce>'
             '<iCommerce><Adapt><ID>ADAPT_DEFAULT</ID><Constant>%d</Constant></Adapt></iCommerce></Commerces>'
             '<PromotionType>PROMOTION_EXPERIENCED_ARTIST</PromotionType><iReduceAnarchyLength>%d</iReduceAnarchyLength></Outcome>'
             '</ActionOutcomes></Action></Actions>' % (normal, normal_anarchy, exalted, exalted_anarchy))


def hurry_block(constant):
    return X('<Actions><Action><MissionType>MISSION_HURRY_PRODUCTION_CARAVAN</MissionType><ActionOutcomes><Outcome>'
             '<OutcomeType>OUTCOME_HURRY_PRODUCTION_CARAVAN</OutcomeType><iChance>100</iChance><Yields><iYield>0</iYield>'
             '<iYield><Adapt><ID>ADAPT_BUILDING_AND_UNIT_COSTS</ID><Constant>%d</Constant></Adapt></iYield></Yields>'
             '</Outcome></ActionOutcomes></Action></Actions>' % constant)


def texts(u, t):
    put(u, 'Description', 'TXT_KEY_%s' % t)
    put(u, 'Civilopedia', 'TXT_KEY_%s_PEDIA' % t)
    put(u, 'Help', 'TXT_KEY_%s_HELP' % t, after='Civilopedia')


# ------------------------------------------------------------------------------------------------ the 16 units
SPECS = []   # (Type, clone source, comment, element, art list [(art type, art source)])


def unit(t, src, comment):
    u = clone_unit(src)
    put(u, 'Type', t)
    texts(u, t)
    SPECS.append([t, src, comment, u, []])
    return u


def art(t, src):
    SPECS[-1][4].append((t, src))
    return t


# 1 Prehistoric - Houndsman (hunter line: Hunter x13 -> Ranger x29)
u = unit('UNIT_HZ_HOUNDSMAN', 'UNIT_HUNTER', 'clone of UNIT_HUNTER; hunter plus two hounds (mesh pattern of UNIT_MASTER_HUNTER)')
put(u, 'PrereqTech', 'TECH_CANINE_DOMESTICATION')
put(u, 'BonusType', 'BONUS_DOG', after='PrereqTech')
put(u, 'iCost', 80)
put(u, 'iCombat', 4)
put(u, 'iPower', 3)
put(u, 'UnitUpgrades', upgrades('UNIT_RANGER'))
drop(u, 'SupersedingUnits')
remesh(u, 3, 3, 0, [(1, art('ART_DEF_UNIT_HZ_HOUNDSMAN', 'ART_DEF_UNIT_HUNTER')), (2, 'ART_DEF_UNIT_MASTER_HUNTER_DOG')])
sub = child(u, 'SubCombatTypes')
sub.insert(list(sub).index([c for c in sub if c.text == 'UNITCOMBAT_MOTILITY_FOOT'][0]) + 1, X('<SubCombatType>UNITCOMBAT_ASSISTED_DOG</SubCombatType>'))

# 2 Prehistoric - Bonesetter (healer line: Healer x9 -> Medicine Man x25)
u = unit('UNIT_HZ_BONESETTER', 'UNIT_HEALER', 'clone of UNIT_HEALER')
put(u, 'PrereqTech', 'TECH_SHAMANISM')
put(u, 'iCost', 60)
put(u, 'HealUnitCombatTypes', heal_block(6, 0, 3, 0))
put(u, 'PropertyManipulators', prop_block('PROPERTY_DISEASE', -5, -2))
put(u, 'UnitUpgrades', upgrades('UNIT_MEDICINE_MAN'))
drop(u, 'SupersedingUnits')
remesh(u, 1, 2, 0, [(2, art('ART_DEF_UNIT_HZ_BONESETTER', 'ART_DEF_UNIT_HEALER'))])

# 3 Ancient - Sickle Swordsman (sword line: Obsidian Swordsman x13 -> Light Swordsman x33)
u = unit('UNIT_HZ_SICKLE_SWORDSMAN', 'UNIT_LIGHT_SWORDSMAN', 'clone of UNIT_LIGHT_SWORDSMAN')
put(u, 'PrereqTech', 'TECH_COPPER_WORKING')
put(u, 'PrereqBonuses', X('<PrereqBonuses><BonusType>BONUS_COPPER_WARES</BonusType><BonusType>BONUS_BRONZE_WARES</BonusType></PrereqBonuses>'))
put(u, 'iCost', 120)
put(u, 'iCombat', 6)
put(u, 'UnitUpgrades', upgrades('UNIT_LIGHT_SWORDSMAN'))
remesh(u, 3, 3, 0, [(2, art('ART_DEF_UNIT_HZ_SICKLE_SWORDSMAN', 'ART_DEF_UNIT_HEAVY_SWORDSMAN_BABYLON'))])

# 4 Ancient - Lyrist (education / entertainer line: Story Teller x3 -> Bard x31)
u = unit('UNIT_HZ_LYRIST', 'UNIT_BARD', 'clone of UNIT_BARD')
put(u, 'Capture', 'UNIT_HZ_LYRIST')
put(u, 'PrereqTech', 'TECH_FOLK_MUSIC')
put(u, 'iCost', 80)
put(u, 'iBaseUpkeep', 2)
put(u, 'iAsset', 2)
put(u, 'UnitUpgrades', upgrades('UNIT_BARD'))
put(u, 'Actions', entertain_block(5, 2, 8, 3))
put(u, 'PropertyManipulators', prop_block('PROPERTY_EDUCATION', 1))
remesh(u, 1, 1, 0, [(1, art('ART_DEF_UNIT_HZ_LYRIST', 'ART_DEF_UNIT_BARD'))])

# 5 Classical - Tower Elephant (elephant line: Elephant Rider x17 -> War Elephant x47)
u = unit('UNIT_HZ_TOWER_ELEPHANT', 'UNIT_WAR_ELEPHANT', 'clone of UNIT_WAR_ELEPHANT')
put(u, 'PrereqTech', 'TECH_MOUNTED_ARCHERY')
put(u, 'TechTypes', X('<TechTypes><PrereqTech>TECH_ELEPHANT_DOMESTICATION</PrereqTech></TechTypes>'), after='PrereqTech')
drop(u, 'PrereqBonuses')
put(u, 'iCost', 235)
put(u, 'iCombat', 11)
put(u, 'iPower', 11)
put(u, 'FeatureAttacks', X('<FeatureAttacks><FeatureAttack><FeatureType>FEATURE_FOREST</FeatureType><iFeatureAttack>20</iFeatureAttack></FeatureAttack>'
                          '<FeatureAttack><FeatureType>FEATURE_JUNGLE</FeatureType><iFeatureAttack>20</iFeatureAttack></FeatureAttack></FeatureAttacks>'))
put(u, 'UnitUpgrades', upgrades('UNIT_WAR_ELEPHANT'))
remesh(u, 2, 2, 2, [(2, art('ART_DEF_UNIT_HZ_TOWER_ELEPHANT', 'ART_DEF_UNIT_HOWDAH'))])

# 6 Classical - Hydraulic Engineers (national worker, needs the round-1 wonder Dujiangyan in the city)
u = unit('UNIT_HZ_HYDRAULIC_ENGINEERS', 'UNIT_WORKER', 'clone of UNIT_WORKER; national limit and gate in the manner of UNIT_GREAT_FARMER / UNIT_JUDGE')
put(u, 'iMaxPlayerInstances', 2, after='Type')
drop(u, 'bWorkerTrade', 'ObsoleteTech')
put(u, 'UnitUpgrades', upgrades('UNIT_WORKER_INDUSTRIAL'))
put(u, 'Builds', X('<Builds><BuildType>BUILD_FARM</BuildType><BuildType>BUILD_DRAIN_SWAMP</BuildType>'
                   '<BuildType>BUILD_WATERMILL</BuildType><BuildType>BUILD_HYDRO_DAM</BuildType></Builds>'))
put(u, 'PrereqAndBuildings', X('<PrereqAndBuildings><BuildingType>BUILDING_HZ_DUJIANGYAN</BuildingType></PrereqAndBuildings>'), after='Builds')
put(u, 'PrereqTech', 'TECH_CANAL_SYSTEMS')
put(u, 'iCost', 250)
put(u, 'iAdvancedStartCost', -1, after='iCost')
put(u, 'iWorkRate', 300)
remesh(u, 2, 2, 0, [(2, art('ART_DEF_UNIT_HZ_HYDRAULIC_ENGINEERS', 'ART_DEF_UNIT_WORKER'))])

# 7 Medieval - Longship (sea explorer line: Outrigger x22 -> Caravel x49)
u = unit('UNIT_HZ_LONGSHIP', 'UNIT_OUTRIGGER', 'clone of UNIT_OUTRIGGER')
drop(u, 'PrereqAndBuildings')
put(u, 'PrereqAndBuildings', X('<PrereqAndBuildings><BuildingType>BUILDING_SHIPWRIGHT</BuildingType></PrereqAndBuildings>'), after='ObsoleteTech')
put(u, 'PrereqTech', 'TECH_RUDDER')
put(u, 'iCost', 220)
put(u, 'iMinAreaSize', 10)
put(u, 'iCombat', 6)
put(u, 'iPower', 8)
remesh(u, 2, 1, 1, [(1, art('ART_DEF_UNIT_HZ_LONGSHIP', 'ART_DEF_UNIT_DRAGON_SHIP_PIRATE'))])

# 8 Medieval - Dhow (sea trade line: Cog Merchant x28 -> Carrack Merchant x51)
u = unit('UNIT_HZ_DHOW', 'UNIT_CARRACK_MERCHANT', 'clone of UNIT_CARRACK_MERCHANT')
put(u, 'UnitUpgrades', upgrades('UNIT_CARRACK_MERCHANT'))
put(u, 'ObsoleteTech', 'TECH_ASTROLABE')
put(u, 'PrereqTech', 'TECH_CARTOGRAPHY')
put(u, 'iCost', 220)
put(u, 'iMoves', 4)
put(u, 'iBaseTrade', 60)
put(u, 'iCombat', 4)
put(u, 'iAsset', 1)
remesh(u, 1, 1, 1, [(1, art('ART_DEF_UNIT_HZ_DHOW', 'ART_DEF_UNIT_COG_MEAST'))])

# 9 Renaissance - Intelligencer (spy line: Spy x28 -> Agent x62)
u = unit('UNIT_HZ_INTELLIGENCER', 'UNIT_SPY', 'clone of UNIT_SPY, plus bInvestigate of UNIT_AGENT')
put(u, 'bInvestigate', 1, after='bSpy')
put(u, 'PrereqTech', 'TECH_POLITICAL_PHILOSOPHY')
put(u, 'iCost', 290)
put(u, 'iBaseUpkeep', 30)
remesh(u, 1, 1, 0, [(1, art('ART_DEF_UNIT_HZ_INTELLIGENCER', 'ART_DEF_UNIT_SPY'))])

# 10 Renaissance - Survey Party (recon line: Adventurer x49 -> Motorcycle x69)
u = unit('UNIT_HZ_SURVEY_PARTY', 'UNIT_EXPLORER', 'clone of UNIT_EXPLORER')
put(u, 'UnitUpgrades', upgrades('UNIT_MOTORCYCLE'))
put(u, 'PrereqTech', 'TECH_GEOLOGY')
put(u, 'iCost', 400)
put(u, 'iCombat', 12)
put(u, 'iWithdrawalProb', 65)
put(u, 'iEarlyWithdraw', 40)
remesh(u, 2, 1, 0, [(1, art('ART_DEF_UNIT_HZ_SURVEY_PARTY', 'ART_DEF_UNIT_EXPLORER'))])
put(u, 'FreePromotions', free_promos('PROMOTION_GUERILLA1', 'PROMOTION_WOODSMAN1', 'PROMOTION_SENTRY'))

# 11 Industrial - Bolt-Action Rifleman (gun line: Rifleman x58 -> Trench Infantry x72)
u = unit('UNIT_HZ_BOLT_ACTION_RIFLEMAN', 'UNIT_RIFLEMAN', 'clone of UNIT_RIFLEMAN')
put(u, 'PrereqTech', 'TECH_MILITARY_SCIENCE')
put(u, 'iCost', 560)
put(u, 'iCombat', 28)
put(u, 'iPower', 72)
put(u, 'UnitUpgrades', upgrades('UNIT_TRENCH_INFANTRY'))
remesh(u, 3, 3, 0, [(2, art('ART_DEF_UNIT_HZ_BOLT_ACTION_RIFLEMAN', 'ART_DEF_UNIT_JULES_WIJDENBOSCH'))])

# 12 Industrial - Vaudeville Troupe (education / entertainer line: Entertainer x45 -> Celebrity x77)
u = unit('UNIT_HZ_VAUDEVILLE_TROUPE', 'UNIT_ENTERTAINER', 'clone of UNIT_ENTERTAINER')
put(u, 'Capture', 'UNIT_HZ_VAUDEVILLE_TROUPE')
put(u, 'PrereqTech', 'TECH_GAS_LIGHTING')
put(u, 'iCost', 540)
put(u, 'iBaseUpkeep', 5)
put(u, 'iAsset', 6)
put(u, 'UnitUpgrades', upgrades('UNIT_CELEBRITY'))
put(u, 'Actions', entertain_block(7, 5, 14, 6))
put(u, 'PropertyManipulators', prop_block('PROPERTY_EDUCATION', 4))
remesh(u, 2, 2, 0, [(2, art('ART_DEF_UNIT_HZ_VAUDEVILLE_TROUPE', 'ART_DEF_UNIT_ENTERTAINER_MODERN'))])

# 13 Atomic - Mountain Infantry (gun line: Infantry x73 -> Modern Infantry x77)
u = unit('UNIT_HZ_MOUNTAIN_INFANTRY', 'UNIT_INFANTRY', 'clone of UNIT_INFANTRY')
put(u, 'UnitUpgrades', upgrades('UNIT_MODERN_INFANTRY'))
put(u, 'PrereqTech', 'TECH_GUERRILLA_WARFARE')
put(u, 'iCost', 1000)
put(u, 'iCombat', 32)
put(u, 'iPower', 91)
remesh(u, 3, 3, 0, [(2, art('ART_DEF_UNIT_HZ_MOUNTAIN_INFANTRY', 'ART_DEF_UNIT_INFANTRY'))])
put(u, 'FreePromotions', free_promos('PROMOTION_GUERILLA1', 'PROMOTION_GUERILLA2'), after='FormationType')

# 14 Atomic - Air Freighter (supply line: Supply Freight x69 -> none; hull of UNIT_AIRSETTLER)
u = unit('UNIT_HZ_AIR_FREIGHTER', 'UNIT_FREIGHT', 'role tags of UNIT_FREIGHT, hull / movement / gate of UNIT_AIRSETTLER')
put(u, 'Capture', 'UNIT_HZ_AIR_FREIGHTER')
put(u, 'SubCombatTypes', strip_ns(copy.deepcopy(child(UNITS['UNIT_AIRSETTLER'], 'SubCombatTypes'))))
put(u, 'bCanMoveAllTerrain', 1, after='Advisor')
put(u, 'PrereqAndBuildings', X('<PrereqAndBuildings><BuildingType>BUILDING_COMMERCIAL_AIRPORT</BuildingType></PrereqAndBuildings>'), after='NotUnitAIs')
put(u, 'PrereqTech', 'TECH_JET_PROPULSION')
put(u, 'BonusType', 'BONUS_JET_ENGINES', after='PrereqTech')
put(u, 'PrereqBonuses', X('<PrereqBonuses><BonusType>BONUS_PETROLEUM_PRODUCTS</BonusType></PrereqBonuses>'), after='BonusType')
put(u, 'iCost', 950)
put(u, 'iAdvancedStartCost', -1, after='iCost')
put(u, 'iMoves', 24)
put(u, 'iBaseTrade', 170)
drop(u, 'iAnimalCombat')
remesh(u, 1, 1, 1, [(1, art('ART_DEF_UNIT_HZ_AIR_FREIGHTER', 'ART_DEF_UNIT_AIRCRAFT_SETTLER'))])
put(u, 'Actions', hurry_block(855))

# 15 Information - Networked Infantry (gun line: Modern Infantry x77 -> Powered Exoskeleton Infantry x96)
u = unit('UNIT_HZ_NETWORKED_INFANTRY', 'UNIT_MODERN_INFANTRY', 'clone of UNIT_MODERN_INFANTRY; bonus condition in the TrainCondition form of UNIT_EXOARMORED_INFANTRY')
put(u, 'UnitUpgrades', upgrades('UNIT_EXOARMORED_INFANTRY'))
put(u, 'PrereqTech', 'TECH_COMMUNICATION_NETWORKS')
drop(u, 'PrereqBonuses')
put(u, 'TrainCondition', X('<TrainCondition><And><Has><GOMType>GOM_BONUS</GOMType><ID>BONUS_FIREARMS</ID></Has>'
                           '<Has><GOMType>GOM_BONUS</GOMType><ID>BONUS_COMPUTERS</ID></Has></And></TrainCondition>'), after='BonusType')
put(u, 'iCost', 1900)
put(u, 'iCombat', 66)
put(u, 'iPower', 162)
remesh(u, 3, 3, 0, [(2, art('ART_DEF_UNIT_HZ_NETWORKED_INFANTRY', 'ART_DEF_UNIT_SPECIAL_FORCES_GERMAN'))])

# 16 Information - Epidemic Response Team (health line: Medic x67 -> Medical Lab Technician x100)
u = unit('UNIT_HZ_EPIDEMIC_RESPONSE_TEAM', 'UNIT_MEDIC', 'clone of UNIT_MEDIC; scientist plus medic mesh')
put(u, 'PrereqTech', 'TECH_BIOINFORMATICS')
put(u, 'UnitUpgrades', upgrades('UNIT_MEDICAL_LAB_TECH'))
put(u, 'iCost', 1650)
put(u, 'iBaseUpkeep', 10)
put(u, 'iCombat', 20)
put(u, 'iNumHealSupport', 11)
put(u, 'HealUnitCombatTypes', heal_block(24, 8, 18, 4))
put(u, 'iAsset', 12)
put(u, 'iPower', 25)
put(u, 'PropertyManipulators', prop_block('PROPERTY_DISEASE', -28, -15))
remesh(u, 2, 2, 0, [(1, art('ART_DEF_UNIT_HZ_EPIDEMIC_RESPONSE_TEAM', 'ART_DEF_UNIT_MEDICAL_LAB_TECH')), (1, 'ART_DEF_UNIT_MEDIC')])


# ------------------------------------------------------------------------------------------------ text
TEXT = {
 'UNIT_HZ_HOUNDSMAN': ('Houndsman',
  "Dogs were the first animals people domesticated, and hunting was almost certainly one of the first jobs they shared. The oldest generally accepted dog burial, at Bonn-Oberkassel in Germany, is about fourteen thousand years old, well before farming. Rock engravings at Shuwaymis in Arabia, thought to be some eight thousand years old, show hunters with packs of dogs, some on leads, closing in on ibex and gazelle. Accounts of hunting peoples describe the same division of labour: the dogs find the trail, chase the animal and hold it at bay, and the hunter follows to make the kill. A few good dogs widened a hunter's range and guarded the camp at night.",
  "A stronger hunter for the late Stone Age that needs a source of dogs: use it to clear dangerous animals around your towns until rangers arrive."),
 'UNIT_HZ_BONESETTER': ('Bonesetter',
  "Setting broken bones is one of the oldest medical skills. Prehistoric skeletons often show fractures that healed straight, which is hard to achieve unless someone pulled the broken ends back into line and kept the limb still while it mended. The Neanderthal known as Shanidar 1 lived for years after a crushing blow to the head, a withered arm and injuries to his leg, which means that others fed and looked after him. In many traditional societies the bonesetter was a specialist distinct from the herbalist or the shaman, splinting fractures with bark or wood bound in fibre and hide and putting dislocated joints back by pulling and manipulation, a craft that survived in folk medicine into modern times.",
  "A better early healer: keep one with your main army to speed up healing, or in a growing town to hold back disease until medicine men are available."),
 'UNIT_HZ_SICKLE_SWORDSMAN': ('Sickle Swordsman',
  "The sickle-sword was a curved blade whose cutting edge ran along the outside of a hook, like a harvesting sickle turned into a weapon. It appears in Mesopotamian art in the later third millennium BC and became common across the Near East in the second, cast first in arsenical copper and later in tin bronze. In Egypt it was called the khopesh; soldiers carried it, pharaohs are shown holding it, and two were buried with Tutankhamun. Heavy at the tip, it delivered chopping blows and could hook the rim of a shield aside. Infantry armed with it fought beside spearmen until longer straight swords replaced it at the end of the Bronze Age.",
  "Gives civilizations without obsidian an early city attacker: send it with spearmen to take enemy towns in the Bronze Age, then upgrade it to light swordsmen."),
 'UNIT_HZ_LYRIST': ('Lyrist',
  "Stringed instruments are among the earliest known musical instruments. The royal tombs of Ur, excavated by Leonard Woolley in the 1920s, held lyres and harps from about 2500 BC, their sound boxes inlaid with shell and fronted by a bull's head of gold and lapis lazuli. Musicians who played them sang hymns, laments and the deeds of kings and heroes, and texts from Mesopotamia and Egypt name trained singers attached to temples and palaces. A clay tablet from Ugarit, written about 1400 BC, preserves a Hurrian hymn with instructions for tuning and playing a lyre, the oldest substantially complete piece of written music yet found.",
  "Station it in a city to raise education a little, or spend it on a performance for a burst of culture or a shorter period of anarchy."),
 'UNIT_HZ_TOWER_ELEPHANT': ('Tower Elephant',
  "War elephants reached the Mediterranean world after Alexander the Great faced them in India at the Hydaspes in 326 BC. His successors built elephant corps of their own, and by the early third century BC they had added a wooden tower strapped to the animal's back, from which two or three soldiers shot arrows and threw javelins while a driver on the neck steered. Pyrrhus of Epirus brought such elephants against Rome in 280 BC, and the Ptolemaic and Seleucid kings fought each other with them at Raphia in 217 BC. Tower elephants terrified horses and broke infantry lines, but a wounded or panicked animal could trample its own side.",
  "A hard-hitting Classical shock unit that is strong against mounted troops and wooden siege engines; it needs elephants and an elephant trainer, and it gains nothing from defensive terrain."),
 'UNIT_HZ_HYDRAULIC_ENGINEERS': ('Hydraulic Engineers',
  "In 256 BC Li Bing, governor of the Qin commandery of Shu, began work on the Min River in what is now Sichuan. Rather than dam the river, his workers built a long artificial levee, the Fish Mouth, that split the stream in two, cut a channel through a mountain spur by heating the rock with fire and cracking it with cold water, and added a spillway that returned surplus water and silt to the main channel in floods. They used long bamboo baskets filled with stones as dikes. The scheme still waters the Chengdu plain. Works on this scale needed specialists who could survey levels, organise labour and repair the channels every winter.",
  "Only the owner of the Dujiangyan can raise them, and only a few at a time: they build farms, drain swamps and later raise water mills and dams much faster than ordinary workers."),
 'UNIT_HZ_LONGSHIP': ('Longship',
  "The longship carried the Norse to raid, trade and explore between the eighth and eleventh centuries. Built of overlapping oak planks, light and shallow in draught, it could be rowed up rivers, beached on any shore and sailed across open sea under a single square sail. Surviving ships such as the Gokstad ship, built about 890 and found in a Norwegian burial mound, show how seaworthy the design was; in 1893 a replica crossed the Atlantic to Chicago. Norse crews used longships and their broader cargo cousins to reach Iceland, Greenland and, around the year 1000, Newfoundland.",
  "A sturdier explorer and escort for the Middle Ages: use it to scout coasts, seas and islands before caravels are available."),
 'UNIT_HZ_DHOW': ('Dhow',
  "Dhow is the name used for the lateen-rigged sailing ships of the Arabian Sea and the western Indian Ocean. Their hulls were traditionally sewn together with coconut-fibre cord rather than nailed, and their triangular sails let them use the monsoon: the winter wind, blowing from the north-east, carried them from Arabia and India towards East Africa, and the summer monsoon brought them home. The ninth-century Belitung wreck, a sewn ship found off Indonesia with a cargo of Chinese ceramics, shows how far such vessels sailed. Merchants of Siraf, Sohar and Basra grew rich on this trade, and dhows still carry cargo along the same coasts.",
  "A sea merchant that can cross open water before the carrack: send it to a distant foreign city to earn gold from a trade mission, which needs open borders."),
 'UNIT_HZ_INTELLIGENCER': ('Intelligencer',
  "In sixteenth- and seventeenth-century England an intelligencer was someone who gathered news and secrets for a patron. The best-known network was run by Sir Francis Walsingham, principal secretary to Elizabeth I from 1573 until his death in 1590, who paid informants in foreign courts and ports, intercepted letters and had them deciphered by his code-breaker Thomas Phelippes. In 1586 his agents read the correspondence of the Babington plot, which led to the trial and execution of Mary, Queen of Scots. Venice, Spain and France kept services of the same kind, and Venetian ambassadors were famous for the detail of their reports.",
  "An improved spy for the age of embassies and ciphers that can also investigate; it upgrades to the agent once photography is known."),
 'UNIT_HZ_SURVEY_PARTY': ('Survey Party',
  "Accurate maps of whole countries were a product of the eighteenth and nineteenth centuries. Survey parties of officers, chainmen and porters measured a carefully levelled baseline, then carried a chain of triangles across the land from hilltop to hilltop with heavy theodolites, checking their positions against the stars. The Cassini family's triangulation of France, finished in the 1740s, underpinned the first modern national map, and the Great Trigonometrical Survey of India, begun in 1802 under William Lambton, took most of the century and measured the heights of the Himalaya. Geological surveys followed, mapping rocks, coal and water.",
  "Bridges the long gap between the adventurer and the motorcycle: a sturdier explorer for mapping the remaining interior and escorting hunters."),
 'UNIT_HZ_BOLT_ACTION_RIFLEMAN': ('Bolt-Action Rifleman',
  "In the second half of the nineteenth century infantry weapons changed faster than in the two hundred years before. The Prussian Dreyse needle gun of 1841 showed the value of a breech-loader that a soldier could reload lying down; it was followed by bolt-action rifles firing metal cartridges, such as the Mauser of 1871 and, from 1886, magazine rifles firing smokeless powder, led by the French Lebel. Infantry armed with them could hit targets several hundred metres away and fire many times a minute, so armies abandoned shoulder-to-shoulder lines for open order, exchanged bright uniforms for khaki and field grey, and taught their soldiers to dig in.",
  "The line infantry of the industrial age: stronger than the rifleman, cheaper than the trench infantry that replaces it, and good against mounted troops."),
 'UNIT_HZ_VAUDEVILLE_TROUPE': ('Vaudeville Troupe',
  "Variety theatre grew out of the saloons and music halls of the mid-nineteenth century into one of the great popular entertainments of the industrial city. In Britain halls such as the Canterbury, opened in London in 1852, mixed comic songs, acrobats and sketches. In the United States, vaudeville was made respectable for family audiences by managers such as Tony Pastor, who opened his clean variety house in 1881, and B. F. Keith, whose circuit booked singers, dancers, comedians, jugglers and animal acts into theatres across the country. Many stars of early film and radio learned their craft on the vaudeville stage.",
  "Keep it in a city for a steady gain in education, or stage a show for culture or to shorten anarchy."),
 'UNIT_HZ_MOUNTAIN_INFANTRY': ('Mountain Infantry',
  "Specialist mountain troops appeared as armies began to plan for war along alpine frontiers. Italy raised the first Alpini companies in 1872, recruiting men from the mountain valleys themselves; France followed with its chasseurs alpins, and Austria-Hungary and Germany formed mountain units of their own. Between 1915 and 1918 they fought a war of tunnels, ropeways and fortified summits on the Italian front, sometimes above 3,000 metres. In the Second World War mountain divisions such as the German Gebirgsjaeger and the United States 10th Mountain Division, trained in climbing and skiing, were sent wherever terrain stopped ordinary infantry.",
  "Defends hills and peaks far better than ordinary infantry: garrison mountain passes and hill cities with it."),
 'UNIT_HZ_AIR_FREIGHTER': ('Air Freighter',
  "Moving goods by air began with mail, but the Berlin Airlift of 1948 and 1949, in which American and British transport aircraft flew some 2.3 million tons of food and coal into a blockaded city, showed what aircraft could carry when roads were closed. Purpose-built freighters followed, with large cargo doors and strengthened floors; the Boeing 747 was designed from the start so that it could be built as a freighter whose nose swings up for loading. Air freight remains expensive, so it is used for goods that are urgent or valuable for their weight, such as medicines, spare parts, electronics and fresh food.",
  "Built at a commercial airport, it reaches distant cities quickly to add production to their current build, or flies to a foreign city for a trade mission."),
 'UNIT_HZ_NETWORKED_INFANTRY': ('Networked Infantry',
  "From the 1990s armies began to treat the individual soldier as a node in a network. Programmes such as the American Land Warrior, the French FELIN and the German Infanterist der Zukunft equipped riflemen with radios, satellite navigation, weapon sights linked to helmet displays and small computers that showed friendly positions on a digital map. A squad could share what one soldier saw with the whole platoon, call for fire with exact coordinates and fight at night as well as by day. The weight of batteries and electronics, and the risk of jamming, remained the main limits of the approach.",
  "Bridges modern infantry and powered exoskeleton infantry; it needs computers as well as firearms and ammunition."),
 'UNIT_HZ_EPIDEMIC_RESPONSE_TEAM': ('Epidemic Response Team',
  "When an unusual outbreak appears, public health agencies send small field teams to find its source and stop its spread. The model goes back to the Epidemic Intelligence Service founded by the United States Communicable Disease Center in 1951, whose officers combined medicine, statistics and detective work; the World Health Organization's campaign against smallpox, declared successful in 1980, relied on the same method of surveillance and targeted vaccination. Teams now carry portable laboratories and genome sequencers, so that during the West African Ebola epidemic of 2014 to 2016 investigators could read the virus's genetic code in the field and trace chains of transmission.",
  "Send it to a city with an outbreak to cut disease sharply, or keep it with an army to heal wounded units."),
}

# ------------------------------------------------------------------------------------------------ art requests
ART_REQ = {
 'UNIT_HZ_HOUNDSMAN': ("A Stone Age hunter in fur clothing holding a long wooden spear, with two lean dogs straining forward at his side, seen from the side. Grassland and a low sun behind them.", "Earthy browns and ochre; dogs pale tan; strong silhouette readable at small size."),
 'UNIT_HZ_BONESETTER': ("An older woman kneeling beside a seated young man and binding a splint of two wooden slats to his forearm with plant-fibre cord. Hide clothing, a small fire behind.", "Warm firelight oranges against dark brown; focus on the hands, the splint and the cord."),
 'UNIT_HZ_SICKLE_SWORDSMAN': ("A Bronze Age Near Eastern foot soldier in a linen kilt and leather cap, holding a curved bronze sickle-sword (khopesh) raised, with a small round shield on the other arm.", "Bronze gold blade catching light, sand and ochre background; clear hook-shaped blade outline."),
 'UNIT_HZ_LYRIST': ("A Mesopotamian musician in a fringed wool robe playing a tall wooden lyre whose sound box is fronted by a golden bull's head with a blue lapis beard.", "Gold, lapis blue and warm brown; the lyre and bull's head dominate the frame."),
 'UNIT_HZ_TOWER_ELEPHANT': ("A war elephant in side view carrying a small square wooden tower on its back, two archers inside drawing bows and a driver sitting on its neck.", "Grey elephant, reddish-brown tower with bronze fittings, dusty battlefield; strong side silhouette."),
 'UNIT_HZ_HYDRAULIC_ENGINEERS': ("Ancient Chinese workers in straw hats setting a long bamboo cage filled with river stones into a fast river, a split channel and green mountains behind them.", "Jade greens, river blues and bamboo yellow; the stone-filled bamboo basket in the foreground."),
 'UNIT_HZ_LONGSHIP': ("A Viking longship with a carved dragon-head prow, a row of round shields along its side and one red-and-white striped square sail, cutting through grey waves.", "Cold sea greys and blues, red-white sail; the dragon prow and sail clearly visible."),
 'UNIT_HZ_DHOW': ("A wooden Arab dhow with a single large triangular lateen sail, low hull and raised stern, sailing on turquoise water with a palm-lined coast in the distance.", "Warm sand-coloured sail, honey-brown hull, turquoise sea; bright midday light."),
 'UNIT_HZ_INTELLIGENCER': ("An Elizabethan gentleman in a black doublet and white ruff reading a letter by candlelight, a broken red wax seal and a sheet of cipher symbols on the table.", "Deep black and candle gold, a touch of red from the seal; secretive mood."),
 'UNIT_HZ_SURVEY_PARTY': ("A nineteenth-century surveyor in a pith helmet looking through a brass theodolite on a wooden tripod on a hilltop, with a porter holding a measuring staff below.", "Brass gold, khaki and sky blue; the theodolite on its tripod as the main shape."),
 'UNIT_HZ_BOLT_ACTION_RIFLEMAN': ("A late-nineteenth-century infantryman in a khaki uniform and slouch hat kneeling and working the bolt of a long rifle, a cartridge belt across his chest.", "Khaki and olive on a pale dusty background; the rifle and bolt handle clearly shown."),
 'UNIT_HZ_VAUDEVILLE_TROUPE': ("A small vaudeville troupe on a gaslit stage: a man in a striped jacket and straw boater with a cane and a woman in a sequinned dress mid-dance, red curtains framing them.", "Theatre red and gold with warm gaslight glow; lively and cheerful."),
 'UNIT_HZ_MOUNTAIN_INFANTRY': ("A soldier in a grey-green mountain uniform with a feathered alpine hat, rifle slung, climbing a rocky ridge with a coiled rope and an ice axe, snowy peaks behind.", "Snow white, rock grey and green uniform under a clear blue sky."),
 'UNIT_HZ_AIR_FREIGHTER': ("A large four-engine jet cargo aircraft on an airport apron with its nose swung up, a cargo pallet being loaded into the opening.", "Clean white and grey aircraft, orange loader, early-morning sky; the raised nose is the key shape."),
 'UNIT_HZ_NETWORKED_INFANTRY': ("A modern soldier in camouflage and a helmet with a small flip-down display over one eye, rifle with an electronic sight, a faint glowing map overlay beside him.", "Desert tan and dark green with a cool cyan display glow."),
 'UNIT_HZ_EPIDEMIC_RESPONSE_TEAM': ("Two health workers in white protective suits, masks and goggles, one holding a sample tube to a portable laboratory case, a field tent with a red cross symbol behind.", "Clinical white and pale blue, small red accents; bright, clear and readable."),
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


def write_units():
    out = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch UA: sixteen units across the Earth eras, two per era from the Prehistoric to the Information era; every unit reuses a live model and fills a step in an existing line -->',
           '<Civ4UnitInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4UnitSchema.xml">', '\t<UnitInfos>']
    for t, src, comment, u, arts in SPECS:
        out.append('\t\t<!-- %s: %s -->' % (TEXT[t][0], comment))
        ser(u, 2, out)
    out += ['\t</UnitInfos>', '</Civ4UnitInfos>', '']
    open(os.path.join(UA, 'Modules', 'Horizons', 'Horizons_UA_CIV4UnitInfos.xml'), 'w', encoding='ascii', newline='\n').write('\n'.join(out))


def write_arts():
    out = ['<?xml version="1.0" encoding="utf-8"?>',
           '<!-- Horizons module, batch UA: unit art defines. Every model, animation and shadow is an existing one; only the buttons are new -->',
           '<Civ4ArtDefines xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:noNamespaceSchemaLocation="..\\..\\Xml\\Schema\\Caveman2Cosmos.xsd">',
           '\t<UnitArtInfos>']
    for t, src, comment, u, arts in SPECS:
        for at, asrc in arts:
            a = clone_art(asrc)
            put(a, 'Type', at)
            put(a, 'Button', 'Art/Interface/Buttons/Horizons/%s.dds' % t[len('UNIT_'):].lower())
            out.append('\t\t<!-- %s: clone of %s (model %s), new Type and Button only -->' % (TEXT[t][0], asrc, (child(a, 'NIF').text or '').strip()))
            ser(a, 2, out)
    out += ['\t</UnitArtInfos>', '</Civ4ArtDefines>', '']
    open(os.path.join(UA, 'Modules', 'Horizons', 'Horizons_UA_CIV4ArtDefines_Unit.xml'), 'w', encoding='ascii', newline='\n').write('\n'.join(out))


def esc(s):
    assert not re.search(r'[<>&%]', s), s
    s.encode('ascii')
    return s


def write_text():
    out = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for t, src, comment, u, arts in SPECS:
        name, pedia, helpt = TEXT[t]
        for key, val in (('TXT_KEY_%s' % t, name), ('TXT_KEY_%s_PEDIA' % t, pedia), ('TXT_KEY_%s_HELP' % t, helpt)):
            out += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % key, '\t\t<English>%s</English>' % esc(val), '\t</TEXT>']
    out += ['</Civ4GameText>', '']
    p = os.path.join(UA, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_UA_CIV4GameText.xml')
    open(p, 'w', encoding='ascii', newline='\n').write('\n'.join(out))


def write_art_requests():
    rows = ['id\tkind\ttitle\tsubject\tnotes']
    for t, src, comment, u, arts in SPECS:
        subj, notes = ART_REQ[t]
        rows.append('\t'.join([t[len('UNIT_'):].lower(), 'icon', TEXT[t][0], esc(subj), esc(notes)]))
    open(os.path.join(UA, 'art_requests_UA.tsv'), 'w', encoding='ascii', newline='\n').write('\n'.join(rows) + '\n')


if __name__ == '__main__':
    write_units()
    write_arts()
    write_text()
    write_art_requests()
    for t, src, comment, u, arts in SPECS:
        words = len(TEXT[t][1].split())
        print('%-34s %-24s pedia %3d words' % (t, TEXT[t][0], words))
    print('units:', len(SPECS), ' art defines:', sum(len(s[4]) for s in SPECS))
