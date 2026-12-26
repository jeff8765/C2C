# -*- coding: utf-8 -*-
"""Generator for batch OU (round 3 "Orbitals"): three seed ships and two liners.

Writes, below staging/OU:
    Modules/Horizons/Horizons_OU_CIV4UnitInfos.xml
    Modules/Horizons/Horizons_OU_CIV4ArtDefines_Unit.xml
    Modules/Horizons/Horizons_OU_CIV4MissionInfos.xml
    XML/GameText/Modules/Horizons/Horizons_OU_CIV4GameText.xml
    art_requests_OU.tsv
    py_check/<PythonName>.py          (the embedded Python blocks, one plain file per unit)

Re-run after any edit:  python gen_ou.py   then   python ../py_check/check_py.py
(plain run = the staged head-start table; "--brief" regenerates the original table of the brief, see VARIANT below)
The unit entries are UNIT_ONEILLSETTLER (seed ships) and UNIT_CISLUNARSETTLER + UNIT_IMMIGRANT (liners) with the
differences listed in notes_OU.md.  Nothing here reads the game files.
"""
import io, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
OU = os.path.dirname(HERE)
T = '\t'

OPEN3 = ['CISLUNAR_SPACE', 'INNER_SOLAR_SYSTEM', 'OUTER_SOLAR_SYSTEM']
OPEN4 = OPEN3 + ['TRANSNEPTUNIAN_SPACE']

# ---------------------------------------------------------------------------------------------- embedded Python
# Python 2.4 (the game's interpreter).  No '<' or '&' (XML text), no comments (the DLL's indentation stripper treats
# the first '#' line as code), no blank lines, tabs only, last line is an indented return like the live units.
SEED_PY = u"""from CvPythonExtensions import CyGlobalContext
def isPossible(unit,plot):
\ttry:
\t\tgc = CyGlobalContext()
\t\tiTerrain = plot.getTerrainType()
\t\tif iTerrain == -1:
\t\t\treturn False
\t\tif iTerrain not in [gc.getInfoTypeForString('TERRAIN_'+t) for t in [@TERRAINS@]]:
\t\t\treturn False
\t\treturn gc.getPlayer(unit.getOwner()).canFound(plot.getX(),plot.getY())
\texcept:
\t\treturn False
def doOutcome(unit,plot,eDefPlayer, eDefUnitType):
\ttry:
\t\tgc = CyGlobalContext()
\t\tplayer = gc.getPlayer(unit.getOwner())
\t\tiCities = player.getNumCities()
\t\tplayer.found(plot.getX(),plot.getY())
\t\tcity = plot.getPlotCity()
\t\tif city is None or player.getNumCities() == iCities or city.getOwner() != unit.getOwner():
\t\t\treturn
\t\tif @POP@ > city.getPopulation():
\t\t\tcity.setPopulation(@POP@)
\t\tfor szBuilding in [@BUILDINGS@]:
\t\t\tiBuilding = gc.getInfoTypeForString(szBuilding)
\t\t\tif iBuilding != -1 and not city.hasBuilding(iBuilding):
\t\t\t\tcity.changeHasBuilding(iBuilding, True)
\texcept:
\t\ttry:
\t\t\timport traceback
\t\t\ttraceback.print_exc()
\t\texcept:
\t\t\tpass
def getDisplay(unit,plot):
\treturn u"@DISPLAY@"
def getAIValue(unit, plot):
\treturn 1"""

LINER_PY = u"""from CvPythonExtensions import CyGlobalContext
def isPossible(unit,plot):
\ttry:
\t\tcity = plot.getPlotCity()
\t\tif city is None or city.getOwner() != unit.getOwner():
\t\t\treturn False
\t\tif city.isDisorder() or city.isOccupation():
\t\t\treturn False
\t\tif city.foodConsumption(False, @POP@) > city.getYieldRate(0):
\t\t\treturn False
\t\tiTerrain = plot.getTerrainType()
\t\tif iTerrain == -1:
\t\t\treturn False
\t\tgc = CyGlobalContext()
\t\treturn iTerrain in [gc.getInfoTypeForString('TERRAIN_'+t) for t in [@TERRAINS@]]
\texcept:
\t\treturn False
def getDisplay(unit,plot):
\treturn u"@DISPLAY@"
def getAIValue(unit, plot):
\treturn @AIVALUE@"""


def qlist(names):
    return u','.join(u"'%s'" % n for n in names)


def seed_py(terrains, pop, buildings, display):
    return (SEED_PY.replace(u'@TERRAINS@', qlist(terrains)).replace(u'@POP@', u'%d' % pop)
            .replace(u'@BUILDINGS@', qlist(buildings)).replace(u'@DISPLAY@', display))


def liner_py(pop):
    # @POP@ is the number of newcomers of the food test; it must equal the unit's <iPopulationBoost> (check_py.py compares)
    return (LINER_PY.replace(u'@TERRAINS@', qlist(OPEN4)).replace(u'@AIVALUE@', u'%d' % (50 * pop)).replace(u'@POP@', u'%d' % pop)
            .replace(u'@DISPLAY@', u'%d population settle in this orbital city' % pop))


# Head-start buildings (batch OH).  English names as staged in OH; check_py.py compares them with OH's text file.
BNAME = {'BERNAL_SPHERE': 'Bernal Sphere', 'STANFORD_TORUS': 'Stanford Torus', 'SLAG_SHIELD_SHELL': 'Slag Shield Shell',
         'RADIATOR_VANE_ARRAY': 'Radiator Vane Array', 'CYLINDER_ARCHIPELAGO': 'Cylinder Archipelago', 'COMET_CISTERN': 'Comet Cistern',
         'SPINDLE_WORKSHOPS': 'Spindle Workshops', 'RING_COLLEGES': 'Ring Colleges', 'RING_BAZAAR': 'Ring Bazaar',
         'ZERO_G_ASSEMBLY_HALLS': 'Zero-G Assembly Halls', 'FREEFALL_INSTITUTES': 'Freefall Institutes',
         'INTER_HABITAT_EXCHANGE': 'Inter-Habitat Exchange'}
B4 = ['BERNAL_SPHERE', 'STANFORD_TORUS', 'SLAG_SHIELD_SHELL', 'RADIATOR_VANE_ARRAY']
B8 = B4 + ['CYLINDER_ARCHIPELAGO', 'COMET_CISTERN', 'SPINDLE_WORKSHOPS', 'RING_COLLEGES']
B12 = B8 + ['RING_BAZAAR', 'ZERO_G_ASSEMBLY_HALLS', 'FREEFALL_INSTITUTES', 'INTER_HABITAT_EXCHANGE']
# 'shift' = the STAGED table and the default (coordinator's decision of 2026-11-12; '--shift' is accepted and means
# the same): one rung further than the brief, because OH gives the brief's Habitat Seedship and Colony Ark buildings
# to every new orbital city anyway (NewCityFree at the ships' own techs) - see notes_OU.md.
# 'brief' = the original table of the OU brief, kept for the record only:  python gen_ou.py --brief
VARIANT = 'brief' if '--brief' in sys.argv else 'shift'
HEAD = {'brief': (B4[:1], B4, B8), 'shift': (B4, B8, B12)}[VARIANT]
# Starting population of the founded city (Habitat Seedship, Colony Ark, Swarm Seeder).  Staged: 20 / 50 / 100 (review of
# 2026-11-12: a new colony core grows to 6 / 15 / 30 by itself within one to three turns; the new cities can feed
# about 85 / 130 / 170 at the ships' technologies).  The brief's original 6 / 15 / 30 stays with the historical table.
POPS = {'brief': (6, 15, 30), 'shift': (20, 50, 100)}[VARIANT]
WORDS = {4: 'four', 8: 'eight', 12: 'twelve'}


def blds(keys):
    return ['BUILDING_HZ_' + k for k in keys]


def listing(keys):
    n = [BNAME[k] for k in keys]
    return n[0] if len(n) == 1 else u', '.join(n[:-1]) + u' and ' + n[-1]


def seed_display(pop, keys):
    if len(keys) == 1:
        return u'an orbital city with %d population and a %s' % (pop, BNAME[keys[0]])
    return u'an orbital city with %d population and %s habitat buildings' % (pop, WORDS[len(keys)])


def seed_start(pop, keys):
    if len(keys) == 1:
        return u'The new city starts with %d population and a %s' % (pop, BNAME[keys[0]])
    return u'The new city starts with %d population and %s habitat buildings: %s' % (pop, WORDS[len(keys)], listing(keys))


# ---------------------------------------------------------------------------------------------- unit data
ALL8 = ['CISLUNAR', 'EARTH', 'LUNAR', 'MARTIAN', 'VENUSIAN', 'JOVIAN', 'SOLAR_SYSTEM', 'TITANIC']   # UNIT_ONEILLSETTLER, same order
UNITS = [
    dict(kind='seed', key='HABITAT_SEEDSHIP', name='Habitat Seedship', pyname='HzSeedHabitat', tech='TECH_ORBITAL_MEGASTRUCTURES',
         cost=9000, drive='UNITCOMBAT_SOLAR_SAIL_SPACESHIP', tno_tech='TECH_SOLAR_ORDNANCE', group=1,
         py=seed_py(OPEN3, POPS[0], blds(HEAD[0]), seed_display(POPS[0], HEAD[0]))),
    dict(kind='seed', key='COLONY_ARK', name='Colony Ark', pyname='HzSeedArk', tech='TECH_COLONY_ARCOLOGY',
         cost=16000, drive='UNITCOMBAT_NUCLEAR_SPACESHIP', tno_tech='TECH_SOLAR_ORDNANCE', group=1,
         py=seed_py(OPEN4, POPS[1], blds(HEAD[1]), seed_display(POPS[1], HEAD[1]))),
    dict(kind='seed', key='SWARM_SEEDER', name='Swarm Seeder', pyname='HzSeedSwarm', tech='TECH_ASTROENGINEERING',
         cost=28000, drive='UNITCOMBAT_NUCLEAR_SPACESHIP', tno_tech='TECH_SOLAR_ORDNANCE', group=1,
         py=seed_py(OPEN4, POPS[2], blds(HEAD[2]), seed_display(POPS[2], HEAD[2]))),
    dict(kind='liner', key='EMIGRANT_LINER', name='Emigrant Liner', pyname='HzLinerEmigrant', tech='TECH_PLANETARY_TRADE',
         cost=7000, drive='UNITCOMBAT_SOLAR_SAIL_SPACESHIP', pop=3, group=1, py=liner_py(3)),
    dict(kind='liner', key='EXODUS_FLEET', name='Exodus Fleet', pyname='HzLinerExodus', tech='TECH_FUSION_SPACECRAFT',
         cost=20000, drive='UNITCOMBAT_NUCLEAR_SPACESHIP', pop=10, group=3, py=liner_py(10)),
]
MISSION = 'MISSION_HZ_SETTLE_PASSENGERS'


def L(n, s):
    return T * n + s


def embed(code, n):
    """<Python> at n tabs, code lines at n+1 tabs, </Python> on its own line at n tabs (as the live P2K settlers)."""
    assert u'<' not in code and u'&' not in code and u'#' not in code and u'\n\n' not in code
    out = [L(n, '<Python>')]
    for line in code.split(u'\n'):
        assert line.strip() and not line.startswith(u' ')
        out.append(T * (n + 1) + line)
    out.append(L(n, '</Python>'))
    return out


def unit_xml(u):
    o = []
    a = o.append
    typ = 'UNIT_HZ_' + u['key']
    seed = u['kind'] == 'seed'
    a(L(2, '<UnitInfo>'))
    a(L(3, '<Type>%s</Type>' % typ))
    a(L(3, '<Capture>UNIT_CAPTIVE_CIVILIAN</Capture>'))
    a(L(3, '<Combat>UNITCOMBAT_SETTLER</Combat>'))
    a(L(3, '<SubCombatTypes>'))
    for sc in [u['drive'], 'UNITCOMBAT_CIVILIAN', 'UNITCOMBAT_PACIFIST', 'UNITCOMBAT_SPECIES_HUMAN', 'UNITCOMBAT_MOTILITY_PILOTING',
               'UNITCOMBAT_QUALITY_INFERIOR', 'UNITCOMBAT_GROUP_SOLO', 'UNITCOMBAT_SIZE_HUGE', 'UNITCOMBAT_HEALS_AS_PEOPLE',
               'UNITCOMBAT_HEALS_AS_SPACECRAFT']:
        a(L(4, '<SubCombatType>%s</SubCombatType>' % sc))
    a(L(3, '</SubCombatTypes>'))
    a(L(3, '<Domain>DOMAIN_LAND</Domain>'))
    a(L(3, '<MapCategoryTypes>'))
    for c in (ALL8 if seed else ['EARTH', 'CISLUNAR', 'SOLAR_SYSTEM']):
        a(L(4, '<MapCategoryType>MAPCATEGORY_%s</MapCategoryType>' % c))
    a(L(3, '</MapCategoryTypes>'))
    a(L(3, '<TerrainImpassableTypes>'))
    a(L(4, '<TerrainType>TERRAIN_SUN</TerrainType>'))
    if seed:
        a(L(4, '<TerrainType>TERRAIN_TITAN</TerrainType>'))
        a(L(4, '<TerrainType>TERRAIN_TRANSNEPTUNIAN_SPACE</TerrainType>'))
    a(L(3, '</TerrainImpassableTypes>'))
    if seed:
        a(L(3, '<TerrainPassableTechs>'))
        a(L(4, '<TerrainPassableTech>'))
        a(L(5, '<TerrainType>TERRAIN_TITAN</TerrainType>'))
        a(L(5, '<PassableTech>TECH_ABYSS_COLONIZATION</PassableTech>'))
        a(L(4, '</TerrainPassableTech>'))
        if u['tno_tech']:
            a(L(4, '<TerrainPassableTech>'))
            a(L(5, '<TerrainType>TERRAIN_TRANSNEPTUNIAN_SPACE</TerrainType>'))
            a(L(5, '<PassableTech>%s</PassableTech>' % u['tno_tech']))
            a(L(4, '</TerrainPassableTech>'))
        a(L(3, '</TerrainPassableTechs>'))
    ai = 'UNITAI_SETTLE' if seed else 'UNITAI_MERCHANT'
    a(L(3, '<DefaultUnitAI>%s</DefaultUnitAI>' % ai))
    a(L(3, '<Description>TXT_KEY_%s</Description>' % typ))
    a(L(3, '<Help>TXT_KEY_%s_HELP</Help>' % typ))
    a(L(3, '<Civilopedia>TXT_KEY_%s_PEDIA</Civilopedia>' % typ))
    a(L(3, '<Advisor>ADVISOR_GROWTH</Advisor>'))
    a(L(3, '<bCanMoveAllTerrain>1</bCanMoveAllTerrain>'))
    a(L(3, '<bCanMoveImpassable>1</bCanMoveImpassable>'))
    if not seed:
        a(L(3, '<bIgnoreTerrainCost>1</bIgnoreTerrainCost>'))
    a(L(3, '<bFood>1</bFood>'))
    a(L(3, '<UnitAIs>'))
    a(L(4, '<UnitAI>'))
    a(L(5, '<UnitAIType>%s</UnitAIType>' % ai))
    a(L(5, '<bUnitAI>1</bUnitAI>'))
    a(L(4, '</UnitAI>'))
    a(L(3, '</UnitAIs>'))
    a(L(3, '<PrereqOrBuildings>'))
    for b in (['BUILDING_CISLUNAR_SPACEPORT', 'BUILDING_DEEP_SPACE_DOCKING_BAY'] if seed else ['BUILDING_COMMERCIAL_SPACEPORT', 'BUILDING_SPACE_STATION']):
        a(L(4, '<BuildingType>%s</BuildingType>' % b))
    a(L(3, '</PrereqOrBuildings>'))
    a(L(3, '<PrereqTech>%s</PrereqTech>' % u['tech']))
    a(L(3, '<iCost>%d</iCost>' % u['cost']))
    a(L(3, '<iHurryCostModifier>10000</iHurryCostModifier>'))
    a(L(3, '<iAdvancedStartCost>-1</iAdvancedStartCost>'))
    a(L(3, '<iBaseUpkeep>11</iBaseUpkeep>'))
    a(L(3, '<iMoves>24</iMoves>'))
    a(L(3, '<iAsset>1</iAsset>'))
    a(L(3, '<UnitMeshGroups>'))
    a(L(4, '<iGroupSize>%d</iGroupSize>' % u['group']))
    a(L(4, '<fMaxSpeed>1.75</fMaxSpeed>'))
    a(L(4, '<fPadTime>1</fPadTime>'))
    a(L(4, '<iMeleeWaveSize>%d</iMeleeWaveSize>' % u['group']))
    a(L(4, '<iRangedWaveSize>0</iRangedWaveSize>'))
    a(L(4, '<UnitMeshGroup>'))
    a(L(5, '<iRequired>1</iRequired>'))
    a(L(5, '<EarlyArtDefineTag>ART_DEF_%s</EarlyArtDefineTag>' % typ))
    a(L(4, '</UnitMeshGroup>'))
    a(L(3, '</UnitMeshGroups>'))
    a(L(3, '<FormationType>FORMATION_TYPE_DEFAULT</FormationType>'))
    a(L(3, '<Actions>'))
    a(L(4, '<Action>'))
    if seed:
        a(L(5, '<MissionType>MISSION_PLANET_LAND</MissionType>'))
        a(L(5, '<iCost>'))
        a(L(6, '<Adapt>'))
        a(L(7, '<ID>ADAPT_DEFAULT</ID>'))
        a(L(7, '<Constant>0</Constant>'))
        a(L(6, '</Adapt>'))
        a(L(5, '</iCost>'))
        a(L(5, '<ActionOutcomes>'))
        a(L(6, '<Outcome>'))
        a(L(7, '<OutcomeType>OUTCOME_UPGRADE_TO_PLANET_SETTLER</OutcomeType>'))
        a(L(7, '<iChance>100</iChance>'))
    else:
        a(L(5, '<MissionType>%s</MissionType>' % MISSION))
        a(L(5, '<ActionOutcomes>'))
        a(L(6, '<Outcome>'))
        a(L(7, '<OutcomeType>OUTCOME_JOIN_CITY_POPULATION</OutcomeType>'))
        a(L(7, '<iChance>100</iChance>'))
        a(L(7, '<iPopulationBoost>%d</iPopulationBoost>' % u['pop']))
    a(L(7, '<PythonName>%s</PythonName>' % u['pyname']))
    o.extend(embed(u['py'], 7))
    a(L(6, '</Outcome>'))
    a(L(5, '</ActionOutcomes>'))
    a(L(4, '</Action>'))
    a(L(3, '</Actions>'))
    a(L(2, '</UnitInfo>'))
    return o


def head_txt(keys):
    return ('a %s' % BNAME[keys[0]]) if len(keys) == 1 else ('%s habitat buildings (%s)' % (WORDS[len(keys)], listing(keys)))


COMMENT = {
    'HABITAT_SEEDSHIP': 'Habitat Seedship: UNIT_ONEILLSETTLER; founds in cislunar / inner / outer space only (it may cross trans-Neptunian space with Solar Ordnance, as the live settler, but cannot found there); city starts at population %d with %s' % (POPS[0], head_txt(HEAD[0])),
    'COLONY_ARK': 'Colony Ark: UNIT_ONEILLSETTLER; also founds in trans-Neptunian space (passable with Solar Ordnance, as for the live settler); population %d and %s' % (POPS[1], head_txt(HEAD[1])),
    'SWARM_SEEDER': 'Swarm Seeder: UNIT_ONEILLSETTLER; four open-space terrains; population %d and %s' % (POPS[2], head_txt(HEAD[2])),
    'EMIGRANT_LINER': 'Emigrant Liner: hull of UNIT_CISLUNARSETTLER, action of UNIT_IMMIGRANT (iPopulationBoost) with a Python test for "own orbital city, not in disorder"; Earth-built',
    'EXODUS_FLEET': 'Exodus Fleet: as the Emigrant Liner, 10 population, three ships (mesh group of UNIT_SPACE_SHUTTLE)',
}


def write(rel, text):
    p = os.path.join(OU, *rel.split('/'))
    d = os.path.dirname(p)
    if not os.path.isdir(d):
        os.makedirs(d)
    text.encode('ascii')
    with io.open(p, 'w', encoding='ascii', newline='\n') as f:
        f.write(text)
    print('wrote', rel, len(text))


# ---------------------------------------------------------------------------------------------- units
o = [u"<?xml version='1.0' encoding='UTF-8'?>",
     u'<!-- Horizons module, batch OU: round 3 "Orbitals" - three seed ships (found an orbital city with a head start) and two liners (carry population from Earth to an orbital city) -->',
     u'<Civ4UnitInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4UnitSchema.xml">',
     L(1, '<UnitInfos>')]
for u in UNITS:
    o.append(L(2, '<!-- %s -->' % COMMENT[u['key']]))
    o.extend(unit_xml(u))
o.append(L(1, '</UnitInfos>'))
o.append(u'</Civ4UnitInfos>')
write('Modules/Horizons/Horizons_OU_CIV4UnitInfos.xml', u'\n'.join(o) + u'\n')

for u in UNITS:
    write('py_check/%s.py' % u['pyname'], u['py'] + u'\n')
write('py_check/variant.txt', VARIANT + u'\n')

# ---------------------------------------------------------------------------------------------- mission
write('Modules/Horizons/Horizons_OU_CIV4MissionInfos.xml', u'\n'.join([
    u'<?xml version="1.0"?>',
    u'<!-- Horizons module, batch OU: the liners\' action. Tag set of MISSION_JOIN_CITY_POPULATION (core) with EntityEventType NONE as MISSION_PLANET_LAND (P2K) -->',
    u'<Civ4MissionInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4UnitSchema.xml">',
    L(1, '<MissionInfos>'),
    L(2, '<MissionInfo>'),
    L(3, '<Type>%s</Type>' % MISSION),
    L(3, '<Description>TXT_KEY_%s</Description>' % MISSION),
    L(3, '<Help>TXT_KEY_%s_HELP</Help>' % MISSION),
    L(3, '<Waypoint>NONE</Waypoint>'),
    L(3, '<EntityEventType>NONE</EntityEventType>'),
    L(3, '<iTime>0</iTime>'),
    L(3, '<bTarget>0</bTarget>'),
    L(3, '<bBuild>0</bBuild>'),
    L(3, '<bSound>0</bSound>'),
    L(3, '<bVisible>1</bVisible>'),
    L(3, '<Button>Art/Interface/Buttons/Missions/JoinCity.dds</Button>'),
    L(2, '</MissionInfo>'),
    L(1, '</MissionInfos>'),
    u'</Civ4MissionInfos>']) + u'\n')

# ---------------------------------------------------------------------------------------------- art defines
SPACE_SOUNDS = [('TrainSound', 'AS2D_UNIT_BUILD_UNIT'), ('SelectionSound', 'AS3D_UN_SPACESHIP_FORTIFY'), ('ActionSound', 'AS3D_UN_SPACESHIP_FORTIFY')]
SHUTTLE = [('fScale', '0.5'), ('fInterfaceScale', '1.0'), ('bActAsAir', '1'),
           ('NIF', 'Art/Units/spacecraft_settler/shuttle.nif'), ('KFM', 'Art/Units/Gunship/GunShip.kfm'),
           ('SHADERNIF', 'Art/Units/spacecraft_settler/shuttle.nif'),
           ('ShadowDef', ('Art/Units/01_UnitShadows/StealthBomberShadow.nif', '0.7')),
           ('iDamageStates', '4'), ('fBattleDistance', '0.35'), ('fRangedDeathTime', '0.31'), ('bSmoothMove', '1'), ('fBankRate', '0.35'),
           ('TrainSound', 'AS2D_UNIT_BUILD_UNIT'), ('PatrolSound', 'AS3D_UN_JET_PATROL'),
           ('SelectionSound', 'AS3D_UN_JET_COMMAND_PATROL'), ('ActionSound', 'AS3D_UN_JET_COMMAND_PATROL')]
ART = [
    ('HABITAT_SEEDSHIP', 'clone of ART_DEF_UNIT_SEEDSHIP (core): the seedship model of the mod FPK, unchanged values',
     [('fScale', '0.65'), ('fInterfaceScale', '.52'), ('bActAsAir', '1'),
      ('NIF', 'Art/Units/Seedship/ColonyShip.nif'), ('KFM', 'Art/Units/Seedship/ColonyShip.kfm'), ('SHADERNIF', 'Art/Units/Seedship/ColonyShip.nif'),
      ('ShadowDef', ('Art/Units/01_UnitShadows/TransportShadow.nif', '0')),
      ('iDamageStates', '4'), ('fBattleDistance', '0.35'), ('fRangedDeathTime', '0.31'), ('bSmoothMove', '1'), ('fAngleInterpRate', '720.0'),
      ('fBankRate', '0.2'), ('bActAsRanged', '1')] + SPACE_SOUNDS),
    ('COLONY_ARK', 'Final Frontier Carrier (the model of core UNIT_FUSION_CARRIER): element set of ART_DEF_UNIT_CISLUNAR_WORKER (P2K), shadow / battle distance / interface scale as the staged UN tanker; drawn a quarter larger (0.26 against 0.21)',
     [('fScale', '0.26'), ('fInterfaceScale', '0.48'),
      ('NIF', 'Art/Units/FinalFrontier_Carrier/Carrier.nif'), ('KFM', 'Art/Units/FinalFrontier_Carrier/Carrier.kfm'),
      ('SHADERNIF', 'Art/Units/FinalFrontier_Carrier/Carrier_FX.nif'),
      ('ShadowDef', ('Art/Units/01_UnitShadows/CarrierShadow.nif', '0')),
      ('fBattleDistance', '1.30'), ('fRangedDeathTime', '0.31'), ('bSmoothMove', '1'), ('fAngleInterpRate', '720.0'), ('fBankRate', '0.2'),
      ('bActAsRanged', '1')] + SPACE_SOUNDS),
    ('SWARM_SEEDER', 'Final Frontier Starbase (the model of core UNIT_SUBMERGED_TOWN_PLATFORM): values of core ART_DEF_UNIT_SUBMERGED_TOWN_PLATFORM without its water wake and destroyer sounds; scale, interface scale and bActAsAir after the Final Frontier mod\'s own starbase define (0.35 against its 0.45)',
     [('fScale', '0.35'), ('fInterfaceScale', '0.25'), ('bActAsAir', '1'),
      ('NIF', 'Art/Units/FinalFrontier_Starbase/Starbase.nif'), ('KFM', 'Art/Units/FinalFrontier_Starbase/Starbase.kfm'),
      ('SHADERNIF', 'Art/Units/FinalFrontier_Starbase/Starbase_FX.nif'),
      ('ShadowDef', ('Art/Units/01_UnitShadows/MechInfantryShadow.nif', '0')),
      ('iDamageStates', '4'), ('fBattleDistance', '0.55'), ('fRangedDeathTime', '0.12'), ('bActAsRanged', '1')] + SPACE_SOUNDS),
    ('EMIGRANT_LINER', 'clone of ART_DEF_UNIT_SPACECRAFT_SETTLER (core): the shuttle of the live space settlers', SHUTTLE),
    ('EXODUS_FLEET', 'clone of ART_DEF_UNIT_SPACE_SHUTTLE (P2K, same shuttle model); the unit shows three of them like UNIT_SPACE_SHUTTLE', SHUTTLE),
]
o = [u'<?xml version="1.0" encoding="utf-8"?>',
     u'<!-- Horizons module, batch OU: unit art defines. Every model is one that live C2C units already show; only the buttons are new -->',
     u'<Civ4ArtDefines xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:noNamespaceSchemaLocation="..\\..\\Xml\\Schema\\Caveman2Cosmos.xsd">',
     L(1, '<UnitArtInfos>')]
for key, comment, tags in ART:
    o.append(L(2, '<!-- %s -->' % comment))
    o.append(L(2, '<UnitArtInfo>'))
    o.append(L(3, '<Type>ART_DEF_UNIT_HZ_%s</Type>' % key))
    o.append(L(3, '<Button>Art/Interface/Buttons/Horizons/hz_%s.dds</Button>' % key.lower()))
    for tag, val in tags:
        if tag == 'ShadowDef':
            o.append(L(3, '<ShadowDef>'))
            o.append(L(4, '<ShadowNIF>%s</ShadowNIF>' % val[0]))
            o.append(L(4, '<ShadowAttachNode>BIP Pelvis</ShadowAttachNode>'))
            o.append(L(4, '<fShadowScale>%s</fShadowScale>' % val[1]))
            o.append(L(3, '</ShadowDef>'))
        else:
            o.append(L(3, '<%s>%s</%s>' % (tag, val, tag)))
    o.append(L(2, '</UnitArtInfo>'))
o.append(L(1, '</UnitArtInfos>'))
o.append(u'</Civ4ArtDefines>')
write('Modules/Horizons/Horizons_OU_CIV4ArtDefines_Unit.xml', u'\n'.join(o) + u'\n')

# ---------------------------------------------------------------------------------------------- text
B = u'[ICON_BULLET]'
NL = u'[NEWLINE]'
OPEN3_TXT = u'Cislunar Space, the Inner Solar System or the Outer Solar System'
OPEN4_TXT = u'Cislunar Space, the Inner Solar System, the Outer Solar System or Transneptunian Space'
SEED_TAIL = NL + B + u'The ship is used up. Build it in a city with a Cislunar Spaceport or a Deep Space Docking Bay'
LINER_HELP = (B + u'Can settle its passengers in one of your own cities in open space (' + OPEN4_TXT + u'): the city gains %d population and the '
              u'ship is used up' + NL + B + u'Not possible while that city is in disorder or occupied, or when it could not feed the newcomers, and not '
              u'in cities on a planet, moon or asteroid'
              + NL + B + u'Can be built only in Earth cities with a Commercial Spaceport or a Space Station')
TEXT = [
    ('TXT_KEY_UNIT_HZ_HABITAT_SEEDSHIP', u'Habitat Seedship'),
    ('TXT_KEY_UNIT_HZ_HABITAT_SEEDSHIP_HELP',
     B + u'Can found a city in open space: ' + OPEN3_TXT + u' (not on a planet, moon or asteroid, and not in Transneptunian Space, which it '
     u'cannot enter before Solar Ordnance)'
     + NL + B + seed_start(POPS[0], HEAD[0]) + SEED_TAIL),
    ('TXT_KEY_UNIT_HZ_HABITAT_SEEDSHIP_PEDIA',
     u'Gerard K. O\'Neill\'s plan for settling space, published in 1974, did not stop at one habitat. The first colony was to earn its keep '
     u'by building solar power satellites, and then to build larger habitats out of lunar and asteroid material with its own workforce, '
     u'each generation of colonies constructing the next. A habitat seedship is that idea made into a vehicle. It leaves its home yard '
     u'with the hull of a small Bernal sphere stowed in sections, the machines to assemble it, and several thousand volunteers. On '
     u'arrival the crew joins the hull, spins it up and moves in, and a town turns where there was only an empty orbit.'),
    ('TXT_KEY_UNIT_HZ_COLONY_ARK', u'Colony Ark'),
    ('TXT_KEY_UNIT_HZ_COLONY_ARK_HELP',
     B + u'Can found a city in open space: ' + OPEN4_TXT + u' (not on a planet, moon or asteroid)'
     + NL + B + seed_start(POPS[1], HEAD[1])
     + NL + B + u'Cannot enter Transneptunian Space before Solar Ordnance' + SEED_TAIL),
    ('TXT_KEY_UNIT_HZ_COLONY_ARK_PEDIA',
     u'The mass driver that O\'Neill\'s group developed to throw lunar ore into space was also studied as an engine: fed with any '
     u'crushed rock as reaction mass, it could push very large loads slowly and without rest. A colony ark is a finished habitat mated '
     u'to such a drive. It is a complete rotating town, with farms, a shell of slag against cosmic rays and radiators for its waste '
     u'heat, and it makes the crossing with its people already living aboard. At the destination the drive section is cut away and '
     u'recycled, and the ark becomes the first district of a new city.'),
    ('TXT_KEY_UNIT_HZ_SWARM_SEEDER', u'Swarm Seeder'),
    ('TXT_KEY_UNIT_HZ_SWARM_SEEDER_HELP',
     B + u'Can found a city in open space: ' + OPEN4_TXT + u' (not on a planet, moon or asteroid)'
     + NL + B + seed_start(POPS[2], HEAD[2])
     + NL + B + u'Cannot enter Transneptunian Space before Solar Ordnance' + SEED_TAIL),
    ('TXT_KEY_UNIT_HZ_SWARM_SEEDER_PEDIA',
     u'A swarm seeder carries not one habitat but the means to make many. Its holds are automated foundries and assemblers of the kind '
     u'first examined in a NASA summer study of 1980, which asked whether a factory could build most of a copy of itself from raw '
     u'regolith. Fed with captured asteroid rock and its own cargo of refined metal, the seeder turns out hull plates, radiators, '
     u'water tanks and farm modules faster than any crew could, while the tens of thousands of settlers it brought move into each '
     u'cylinder as it is sealed. Within a season a cluster of habitats is turning where one ship arrived.'),
    ('TXT_KEY_UNIT_HZ_EMIGRANT_LINER', u'Emigrant Liner'),
    ('TXT_KEY_UNIT_HZ_EMIGRANT_LINER_HELP', LINER_HELP % 3),
    ('TXT_KEY_UNIT_HZ_EMIGRANT_LINER_PEDIA',
     u'In 1985 the astronaut Buzz Aldrin described an orbit that passes Earth and Mars again and again with almost no fuel spent on the '
     u'way. A large ship left on such a cycler orbit can offer the room and the radiation shielding that a small craft cannot, because '
     u'its mass has to be accelerated only once; passengers ride up to it in small fast taxis and leave it the same way. Emigrant '
     u'liners keep the same kind of timetable between Earth and the habitats. Each sailing carries thousands of families with their '
     u'tools and seed stock, and a growing orbital town needs people more than anything else it imports.'),
    ('TXT_KEY_UNIT_HZ_EXODUS_FLEET', u'Exodus Fleet'),
    ('TXT_KEY_UNIT_HZ_EXODUS_FLEET_HELP', LINER_HELP % 10),
    ('TXT_KEY_UNIT_HZ_EXODUS_FLEET_PEDIA',
     u'When the regular liners can no longer carry everyone who wants to leave, whole fleets are chartered. An exodus fleet is a convoy '
     u'of fusion-driven transports that sails together, sharing spare parts, doctors and a common reserve of air and water in case one '
     u'hull fails. A cycler timetable is too slow and too rigid for it; the fleet flies a direct powered course and arrives in weeks. '
     u'It delivers the population of a large town in a single docking, with the schools, workshops and councils that its passengers '
     u'organised on the voyage already in being.'),
    ('TXT_KEY_%s' % MISSION, u'Settle Passengers'),
    ('TXT_KEY_%s_HELP' % MISSION, u'The passengers join this orbital city as new population. The ship is used up.'),
]
o = [u"<?xml version='1.0' encoding='UTF-8'?>",
     u'<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
for k, v in TEXT:
    assert u'%' not in v.replace(u'%d', u'') and u'<' not in v and u'>' not in v and u'&' not in v, k
    o += [L(1, '<TEXT>'), L(2, '<Tag>%s</Tag>' % k), L(2, '<English>%s</English>' % v), L(1, '</TEXT>')]
o.append(u'</Civ4GameText>')
write('XML/GameText/Modules/Horizons/Horizons_OU_CIV4GameText.xml', u'\n'.join(o) + u'\n')
for k, v in TEXT:
    if k.endswith('_PEDIA'):
        print('  %-40s %d words' % (k, len(v.split())))

# ---------------------------------------------------------------------------------------------- art requests
REQ = [
    ('hz_habitat_seedship', 'Habitat Seedship',
     u'A blunt cargo spacecraft carrying a half-assembled spherical habitat hull on its nose, about as wide as the ship itself, with open ribs showing on one side and flat mirror panels folded against it. Black space, the blue-white Earth small in one corner.',
     u'Silver-white hull, gold foil, one warm window glow; the round silhouette of the sphere must read at 64 pixels.'),
    ('hz_colony_ark', 'Colony Ark',
     u'A long cylindrical habitat ship seen in three-quarter view: a ring of windows along a slowly rotating drum, a thick grey shield cap at the front, four long radiator fins at the back and a pale blue engine glow. A reddish planet far behind it.',
     u'Grey and off-white hull, deep red radiator fins, cool blue exhaust; larger and heavier in feel than the seedship icon.'),
    ('hz_swarm_seeder', 'Swarm Seeder',
     u'A huge factory ship shaped like an open flower: a central hub with six girder arms, each arm releasing a small finished habitat cylinder, so that a dozen tiny cylinders drift away from it in an arc. The Sun as a bright disc behind, partly veiled by distant collector panels.',
     u'Warm gold and amber light from the Sun, dark steel girders, tiny bright cylinders; the radiating flower shape is the key silhouette.'),
    ('hz_emigrant_liner', 'Emigrant Liner',
     u'A white winged passenger shuttle with a long row of lit cabin windows climbing away from the curved blue limb of the Earth towards a small wheel-shaped habitat in the upper corner. A thin bright exhaust trail behind it.',
     u'Clean white and sky blue, warm yellow windows; hopeful mood, strong diagonal from lower left to upper right.'),
    ('hz_exodus_fleet', 'Exodus Fleet',
     u'Three large passenger transports flying in a staggered line, each with rows of lit windows and a white-violet fusion exhaust, leaving a small Earth and Moon behind them. A cluster of habitat lights ahead in the distance.',
     u'Dark blue space, white hulls, violet-white exhausts; three ships clearly countable, the nearest one largest.'),
]
rows = [u'id\tkind\ttitle\tsubject\tnotes']
for i, t, s, n in REQ:
    assert u'\t' not in s + n
    rows.append(u'\t'.join([i, u'icon', t, s, n]))
write('art_requests_OU.tsv', u'\n'.join(rows) + u'\n')
