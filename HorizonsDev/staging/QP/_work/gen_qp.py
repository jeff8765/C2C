# -*- coding: utf-8 -*-
"""Generator for batch QP (round 4 "Curiosities"): nine travelling troupes and the "Perform" action.

Writes, below staging/QP:
    Modules/Horizons/Horizons_QP_CIV4UnitInfos.xml       nine units, each with ONE <Action> (MISSION_HZ_PERFORM) holding
                                                          two outcomes: a show at home and a show on tour
    Modules/Horizons/Horizons_QP_CIV4OutcomeInfos.xml    OUTCOME_HZ_PERFORM_HOME (own territory) / _TOUR (not at war)
    Modules/Horizons/Horizons_QP_CIV4MissionInfos.xml    MISSION_HZ_PERFORM
    Modules/Horizons/Horizons_QP_CIV4ArtDefines_Unit.xml nine art defines = deep copies of live defines, new Type + Button
    XML/GameText/Modules/Horizons/Horizons_QP_CIV4GameText.xml
    art_requests_QP.tsv                                   nine unit icons + the mission button
    py_check/<PythonName>.py                              the 18 embedded Python blocks as plain files
    py_check/table.txt                                    the numbers the blocks were generated with (read by nothing; for people)

Re-run after any edit:  python gen_qp.py   then   python ../py_check/check_py.py
Reads the live art defines (to copy them) and hz_refs.json (building names for the help texts); writes nothing else.
"""
import io, json, os, re, copy
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
QP = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(QP))
MOD = os.path.dirname(HZ)
R = json.load(io.open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
T = '\t'

# ------------------------------------------------------------------------------------------------ design constants
TURNS = 10          # turns of temporary happiness at Normal speed (x speed percent / 100, at least 2)
CAP = 3             # resident troupes (Artists + Celebrities added by Python / great people) a city may hold
CAP_WORD = 'three'
ATT_CAP = 1         # a show abroad raises the host's "extra" attitude towards you only while it is below this (review 2026-11-12: was 2)
OPEN4 = ['CISLUNAR_SPACE', 'INNER_SOLAR_SYSTEM', 'OUTER_SOLAR_SYSTEM', 'TRANSNEPTUNIAN_SPACE']
MISSION = 'MISSION_HZ_PERFORM'
OUT_HOME = 'OUTCOME_HZ_PERFORM_HOME'
OUT_TOUR = 'OUTCOME_HZ_PERFORM_TOUR'
EARTH_SUBS = ['UNITCOMBAT_PACIFIST', 'UNITCOMBAT_CIVILIAN', 'UNITCOMBAT_SPECIES_HUMAN', 'UNITCOMBAT_MOTILITY_FOOT',
              'UNITCOMBAT_QUALITY_INFERIOR', 'UNITCOMBAT_GROUP_PARTY', 'UNITCOMBAT_SIZE_MEDIUM', 'UNITCOMBAT_HEALS_AS_PEOPLE']
SPACE_SUBS = ['UNITCOMBAT_SOLAR_SAIL_SPACESHIP', 'UNITCOMBAT_CIVILIAN', 'UNITCOMBAT_PACIFIST', 'UNITCOMBAT_SPECIES_HUMAN',
              'UNITCOMBAT_MOTILITY_PILOTING', 'UNITCOMBAT_QUALITY_INFERIOR', 'UNITCOMBAT_GROUP_SOLO', 'UNITCOMBAT_SIZE_HUGE',
              'UNITCOMBAT_HEALS_AS_PEOPLE', 'UNITCOMBAT_HEALS_AS_SPACECRAFT']
SPEC_NAME = {'SPECIALIST_ARTIST': 'Artist', 'SPECIALIST_CELEBRITY': 'Celebrity'}

# ------------------------------------------------------------------------------------------------ the troupes
# cost / culture / gold are raw XML values (Normal speed; the game scales all three by the speed percent).
# culture = the burst at home AND the gift to a host city abroad (about half the cost); gold = ticket money abroad (half the
# cost, as the live Wealth process converts; review 2026-11-12, was 3/4). spec None = no resident (review 2026-11-12: no
# ordinary building or unit gives a city a free specialist before x42, so residents start with the Troubadours, x48).
# art: (live define to copy for mesh group 0, how many of it), extra: further mesh groups that point at live defines.
UNITS = [
    dict(key='BONE_FLUTE_BAND', name='Bone-Flute Band', era='Prehistoric', tech='TECH_CELEBRATION', obs='TECH_FOLK_MUSIC',
         upg='EPIC_SINGERS', cost=60, upkeep=2, moves=2, asset=1, culture=30, gold=30, spec=None,
         gates=['BUILDING_MUSIC_HUT', 'BUILDING_DANCE_HUT', 'BUILDING_DANCE_HALL'],
         art=('ART_DEF_UNIT_TENGRI_MISSIONARY', 1), extra=[('ART_DEF_UNIT_BAND_FEMALE', 1), ('ART_DEF_UNIT_BAND_MALE', 1)],
         art_note='shaman with a frame drum (model of the Tengri missionary) and two Ice Age band members (models of the Ancestral Band)'),
    dict(key='EPIC_SINGERS', name='Epic Singers', era='Ancient', tech='TECH_FOLK_MUSIC', obs='TECH_DRAMA',
         upg='THESPIAN_WAGON', cost=90, upkeep=2, moves=2, asset=2, culture=45, gold=45, spec=None,
         gates=['BUILDING_MUSIC_HUT', 'BUILDING_DANCE_HUT', 'BUILDING_DANCE_HALL', 'BUILDING_PUPPET_THEATER', 'BUILDING_STORYTELLER'],
         art=('ART_DEF_UNIT_STORY_TELLER', 1), extra=[('ART_DEF_UNIT_ENTERTAINER_GREEK', 1)],
         art_note='hooded singer (Story Teller model) and a robed companion (Greek-style Entertainer model)'),
    dict(key='THESPIAN_WAGON', name='Thespian Wagon', era='Classical', tech='TECH_DRAMA', obs='TECH_CHIVALRY',
         upg='TROUBADOURS', cost=200, upkeep=3, moves=2, asset=3, culture=100, gold=100, spec=None,
         gates=['BUILDING_THEATRE', 'BUILDING_DRAMA_SCHOOL', 'BUILDING_ODEON'],
         art=('ART_DEF_UNIT_WORKER_WAGON', 1), extra=[('ART_DEF_UNIT_ENTERTAINER_GREEK', 1)],
         art_note='horse-drawn wagon (Industrial Worker model) and an actor walking beside it'),
    dict(key='TROUBADOURS', name='Troubadours', era='Medieval', tech='TECH_CHIVALRY', obs='TECH_FREE_ARTISTRY',
         upg='COMMEDIA_TROUPE', cost=360, upkeep=3, moves=2, asset=3, culture=180, gold=180, spec='SPECIALIST_ARTIST',
         gates=['BUILDING_BARDIC_CIRCLE', 'BUILDING_MUSIC_SCHOOL', 'BUILDING_ODEON'],
         art=('ART_DEF_UNIT_BARD_MEAST', 1), extra=[('ART_DEF_UNIT_ENTERTAINER', 1)],
         art_note='cloaked minstrel (Middle Eastern Bard model) and a performer (Great Artist model)'),
    dict(key='COMMEDIA_TROUPE', name='Commedia Troupe', era='Renaissance', tech='TECH_FREE_ARTISTRY', obs='TECH_ROMANTICISM',
         upg='CIRCUS_CARAVAN', cost=410, upkeep=4, moves=2, asset=4, culture=200, gold=205, spec='SPECIALIST_ARTIST',
         gates=['BUILDING_THEATRE', 'BUILDING_DRAMA_SCHOOL', 'BUILDING_CARNIVAL'],
         art=('ART_DEF_UNIT_ENTERTAINER', 2), extra=[('ART_DEF_UNIT_WORKER_WAGON', 1)],
         art_note='two players (Great Artist model) and their cart (Industrial Worker wagon)'),
    dict(key='CIRCUS_CARAVAN', name='Circus Caravan', era='Industrial', tech='TECH_ROMANTICISM', obs='TECH_ELECTRONICS',
         upg='TOURING_BAND', cost=620, upkeep=5, moves=2, asset=5, culture=300, gold=310, spec='SPECIALIST_CELEBRITY',
         gates=['BUILDING_CARNIVAL', 'BUILDING_HIPPODROME'],
         art=('ART_DEF_UNIT_PIONEER_CHILD', 1), extra=[('ART_DEF_UNIT_HORSEMAN', 1), ('ART_DEF_UNIT_CELEBRITY', 1)],
         art_note='covered wagon train (Pioneer model), a rider (Horseman model) and a ringmaster (Celebrity model)'),
    dict(key='TOURING_BAND', name='Touring Band', era='Atomic', tech='TECH_ELECTRONICS', obs='TECH_HOLOGRAPHICS',
         upg='HOLOGRAM_REVUE', cost=1050, upkeep=6, moves=3, asset=6, culture=500, gold=525, spec='SPECIALIST_CELEBRITY',
         gates=['BUILDING_JAZZ_CLUB', 'BUILDING_NIGHT_CLUB', 'BUILDING_DANCE_HALL', 'BUILDING_RECORDING_STUDIO',
                'BUILDING_MAJOR_LEAGUE_STADIUM'],
         art=('ART_DEF_UNIT_CELEBRITY', 1), extra=[('ART_DEF_UNIT_CELEBRITY_MEAST', 1), ('ART_DEF_UNIT_ENTERTAINER_MODERN', 1)],
         art_note='three modern performers (Celebrity, Middle Eastern Celebrity and modern Entertainer models)'),
    dict(key='HOLOGRAM_REVUE', name='Hologram Revue', era='Nanotech', tech='TECH_HOLOGRAPHICS', obs=None,
         upg=None, cost=3000, upkeep=8, moves=3, asset=8, culture=1500, gold=1500, spec='SPECIALIST_CELEBRITY',
         gates=['BUILDING_HOLOGRAPHIC_THEATER', 'BUILDING_VIRTUAL_REALITY_THEATER', 'BUILDING_HIGH_TECH_CULTURAL_ENRICHMENT',
                'BUILDING_HOLODECK'],
         art=('ART_DEF_UNIT_WORKER_ANDROID', 1), extra=[('ART_DEF_UNIT_CELEBRITY', 1)],
         art_note='stage technician (Android Worker model) and a star (Celebrity model)'),
    dict(key='ZERO_G_ACROBATS', name='Zero-G Acrobats', era='Transhuman', tech='TECH_WEIGHTLESS_FLIGHT', obs=None,
         upg=None, cost=5600, upkeep=11, moves=24, asset=10, culture=2800, gold=2800, spec='SPECIALIST_CELEBRITY',
         gates=['BUILDING_FB6_ZERO_G_GAMES_ARENA', 'BUILDING_FB6_HOLOGRAPHIC_AMPHITHEATRE'],
         art=('ART_DEF_UNIT_SPACECRAFT_SETTLER', 1), extra=[], space=True,
         art_note='the troupe\'s shuttle (model of the live space settlers)'),
]
for u in UNITS:
    u.setdefault('space', False)
    u['type'] = 'UNIT_HZ_' + u['key']
    camel = ''.join(w.capitalize() for w in u['key'].split('_'))
    u['py_home'] = 'HzQpHome' + camel
    u['py_tour'] = 'HzQpTour' + camel

# ------------------------------------------------------------------------------------------------ embedded Python
# Python 2.4 (the game's interpreter). No '<' or '&' (XML text), no '#' (the DLL's indentation stripper takes a leading
# comment for code), no '%', no blank lines, tabs only, last line an indented return (the DLL compiles the text without a
# final newline). isPossible / doOutcome / getDisplay are each one try / bare except; getAIValue returns an int.
# Every call is checked against the DLL's binding tables by py_check/check_py.py.
SPEED_FN = u"""def merryTurns():
\tgc = CyGlobalContext()
\tiTurns = @TURNS@ * gc.getGameSpeedInfo(gc.getGame().getGameSpeedType()).getSpeedPercent() // 100
\tif iTurns > 2:
\t\treturn iTurns
\treturn 2"""

TERRAIN_TEST = u"""\t\tgc = CyGlobalContext()
\t\tiTerrain = plot.getTerrainType()
\t\tif iTerrain == -1:
\t\t\treturn False
\t\tif iTerrain not in [gc.getInfoTypeForString('TERRAIN_'+t) for t in [@OPEN@]]:
\t\t\treturn False"""

HOME_PY = u"""from CvPythonExtensions import CyGlobalContext
@SPEED_FN@
def residents(city):
\tgc = CyGlobalContext()
\tiCount = 0
\tfor szSpecialist in ['SPECIALIST_ARTIST','SPECIALIST_CELEBRITY']:
\t\tiSpecialist = gc.getInfoTypeForString(szSpecialist)
\t\tif iSpecialist != -1:
\t\t\tiCount = iCount + city.getAddedFreeSpecialistCount(iSpecialist)
\treturn iCount
def isPossible(unit,plot):
\ttry:
\t\tcity = plot.getPlotCity()
\t\tif city is None or city.getOwner() != unit.getOwner():
\t\t\treturn False
\t\tif city.isDisorder() or city.isOccupation():
\t\t\treturn False
\t\tif city.getHappinessTimer() > 0:
\t\t\treturn False
@TERRAIN@
\t\treturn True
\texcept:
\t\treturn False
def doOutcome(unit,plot,eDefPlayer, eDefUnitType):
\ttry:
\t\tcity = plot.getPlotCity()
\t\tif city is None or city.getOwner() != unit.getOwner():
\t\t\treturn
\t\tcity.changeHappinessTimer(merryTurns())
\t\tiSpecialist = CyGlobalContext().getInfoTypeForString('@SPEC@')
\t\tif iSpecialist != -1 and @CAP@ > residents(city):
\t\t\tcity.changeFreeSpecialistCount(iSpecialist, 1)
\texcept:
\t\ttry:
\t\t\timport traceback
\t\t\ttraceback.print_exc()
\t\texcept:
\t\t\tpass
def getDisplay(unit,plot):
\ttry:
\t\tsText = u"+" + str(CyGlobalContext().getDefineINT('TEMP_HAPPY')) + u" happiness for " + str(merryTurns()) + u" turns"
\t\tcity = plot.getPlotCity()
\t\tif city is not None and residents(city) >= @CAP@:
\t\t\treturn sText + u"; @CAPWORD@ troupes already live here, so the players move on"
\t\treturn sText + u"; the players stay on as a resident @SPECNAME@"
\texcept:
\t\treturn u"a merry city"
def getAIValue(unit, plot):
\treturn 0"""

HOME_PY_NORES = u"""from CvPythonExtensions import CyGlobalContext
@SPEED_FN@
def isPossible(unit,plot):
	try:
		city = plot.getPlotCity()
		if city is None or city.getOwner() != unit.getOwner():
			return False
		if city.isDisorder() or city.isOccupation():
			return False
		if city.getHappinessTimer() > 0:
			return False
@TERRAIN@
		return True
	except:
		return False
def doOutcome(unit,plot,eDefPlayer, eDefUnitType):
	try:
		city = plot.getPlotCity()
		if city is None or city.getOwner() != unit.getOwner():
			return
		city.changeHappinessTimer(merryTurns())
	except:
		try:
			import traceback
			traceback.print_exc()
		except:
			pass
def getDisplay(unit,plot):
	try:
		return u"+" + str(CyGlobalContext().getDefineINT('TEMP_HAPPY')) + u" happiness for " + str(merryTurns()) + u" turns; then the players move on to the next town"
	except:
		return u"a merry city"
def getAIValue(unit, plot):
	return 0"""

TOUR_PY = u"""from CvPythonExtensions import CyGlobalContext
@SPEED_FN@
def showCulture():
\tgc = CyGlobalContext()
\treturn @CULTURE@ * gc.getGameSpeedInfo(gc.getGame().getGameSpeedType()).getSpeedPercent() // 100
def isPossible(unit,plot):
\ttry:
\t\tcity = plot.getPlotCity()
\t\tif city is None or city.getOwner() == unit.getOwner():
\t\t\treturn False
\t\tif city.isNPC() or city.isDisorder() or city.isOccupation():
\t\t\treturn False
\t\tif city.getHappinessTimer() > 0:
\t\t\treturn False
\t\tif CyGlobalContext().getTeam(unit.getTeam()).isAtWarWith(city.getTeam()):
\t\t\treturn False
@TERRAIN@
\t\treturn True
\texcept:
\t\treturn False
def doOutcome(unit,plot,eDefPlayer, eDefUnitType):
\ttry:
\t\tcity = plot.getPlotCity()
\t\tif city is None or city.getOwner() == unit.getOwner():
\t\t\treturn
\t\tiHost = city.getOwner()
\t\tiGuest = unit.getOwner()
\t\tcity.changeCulture(iHost, showCulture(), True)
\t\tcity.changeHappinessTimer(merryTurns())
\t\thost = CyGlobalContext().getPlayer(iHost)
\t\tif @ATTCAP@ > host.AI_getAttitudeExtra(iGuest):
\t\t\thost.AI_changeAttitudeExtra(iGuest, 1)
\texcept:
\t\ttry:
\t\t\timport traceback
\t\t\ttraceback.print_exc()
\t\texcept:
\t\t\tpass
def getDisplay(unit,plot):
\ttry:
\t\tsText = u"the host city gains " + str(showCulture()) + u" culture and +" + str(CyGlobalContext().getDefineINT('TEMP_HAPPY')) + u" happiness for " + str(merryTurns()) + u" turns"
\t\tcity = plot.getPlotCity()
\t\tif city is not None and CyGlobalContext().getPlayer(city.getOwner()).AI_getAttitudeExtra(unit.getOwner()) >= @ATTCAP@:
\t\t\treturn sText + u"; shows cannot raise its ruler's opinion of you any further"
\t\treturn sText + u"; its ruler's opinion of you rises by 1"
\texcept:
\t\treturn u"the host city celebrates"
def getAIValue(unit, plot):
\treturn 0"""


def qlist(names):
    return u','.join(u"'%s'" % n for n in names)


def fill(tpl, u):
    terrain = TERRAIN_TEST.replace(u'@OPEN@', qlist(OPEN4)) if u['space'] else None
    s = tpl.replace(u'@SPEED_FN@', SPEED_FN)
    if terrain is None:
        s = s.replace(u'@TERRAIN@\n', u'')
    else:
        s = s.replace(u'@TERRAIN@', terrain)
    s = (s.replace(u'@TURNS@', u'%d' % TURNS).replace(u'@CAP@', u'%d' % CAP).replace(u'@CAPWORD@', CAP_WORD)
         .replace(u'@ATTCAP@', u'%d' % ATT_CAP).replace(u'@SPEC@', u['spec'] or u'').replace(u'@SPECNAME@', SPEC_NAME.get(u['spec'], u''))
         .replace(u'@CULTURE@', u'%d' % u['culture']))
    assert u'@' not in s, s
    return s


for u in UNITS:
    u['home_code'] = fill(HOME_PY if u['spec'] else HOME_PY_NORES, u)
    u['tour_code'] = fill(TOUR_PY, u)


# ------------------------------------------------------------------------------------------------ helpers
def L(n, s):
    return T * n + s


def embed(code, n):
    """<Python> at n tabs, code lines at n+1 tabs, </Python> on its own line at n tabs (as the live P2K settlers)."""
    assert u'<' not in code and u'&' not in code and u'#' not in code and u'%' not in code and u'\n\n' not in code
    out = [L(n, '<Python>')]
    for line in code.split(u'\n'):
        assert line.strip() and not line.startswith(u' ')
        out.append(T * (n + 1) + line)
    out.append(L(n, '</Python>'))
    return out


def adapt(n, value):
    return [L(n, '<iCommerce>'), L(n + 1, '<Adapt>'), L(n + 2, '<ID>ADAPT_DEFAULT</ID>'), L(n + 2, '<Constant>%d</Constant>' % value),
            L(n + 1, '</Adapt>'), L(n, '</iCommerce>')]


def write(rel, text):
    p = os.path.join(QP, *rel.split('/'))
    d = os.path.dirname(p)
    if not os.path.isdir(d):
        os.makedirs(d)
    text.encode('ascii')
    with io.open(p, 'w', encoding='ascii', newline='\n') as f:
        f.write(text)
    print('wrote', rel, len(text))


def bname(b):
    return R['buildings'][b]['name']


def gate_text(gates):
    n = [bname(b) for b in gates]
    return n[0] if len(n) == 1 else u', '.join(n[:-1]) + u' or ' + n[-1]


# ------------------------------------------------------------------------------------------------ unit infos
def unit_xml(u):
    o = []
    a = o.append
    a(L(2, '<UnitInfo>'))
    a(L(3, '<Type>%s</Type>' % u['type']))
    if not u['space']:
        a(L(3, '<Special>SPECIALUNIT_PEOPLE</Special>'))
    a(L(3, '<Capture>UNIT_CAPTIVE_CIVILIAN</Capture>'))
    a(L(3, '<Combat>UNITCOMBAT_ENTERTAINER</Combat>'))
    a(L(3, '<SubCombatTypes>'))
    for sc in (SPACE_SUBS if u['space'] else EARTH_SUBS):
        a(L(4, '<SubCombatType>%s</SubCombatType>' % sc))
    a(L(3, '</SubCombatTypes>'))
    a(L(3, '<Domain>DOMAIN_LAND</Domain>'))
    a(L(3, '<MapCategoryTypes>'))
    for c in (['CISLUNAR', 'SOLAR_SYSTEM'] if u['space'] else ['EARTH']):
        a(L(4, '<MapCategoryType>MAPCATEGORY_%s</MapCategoryType>' % c))
    a(L(3, '</MapCategoryTypes>'))
    if u['space']:
        a(L(3, '<TerrainImpassableTypes>'))
        a(L(4, '<TerrainType>TERRAIN_SUN</TerrainType>'))
        a(L(3, '</TerrainImpassableTypes>'))
    a(L(3, '<DefaultUnitAI>UNITAI_MERCHANT</DefaultUnitAI>'))
    a(L(3, '<Description>TXT_KEY_%s</Description>' % u['type']))
    a(L(3, '<Help>TXT_KEY_%s_HELP</Help>' % u['type']))
    a(L(3, '<Civilopedia>TXT_KEY_%s_PEDIA</Civilopedia>' % u['type']))
    a(L(3, '<Advisor>ADVISOR_CULTURE</Advisor>'))
    if u['space']:
        a(L(3, '<bCanMoveAllTerrain>1</bCanMoveAllTerrain>'))
        a(L(3, '<bCanMoveImpassable>1</bCanMoveImpassable>'))
        a(L(3, '<bIgnoreTerrainCost>1</bIgnoreTerrainCost>'))
    a(L(3, '<bRivalTerritory>1</bRivalTerritory>'))
    if u['upg']:
        a(L(3, '<UnitUpgrades>'))
        a(L(4, '<UnitType>UNIT_HZ_%s</UnitType>' % u['upg']))
        a(L(3, '</UnitUpgrades>'))
    a(L(3, '<UnitAIs>'))
    a(L(4, '<UnitAI>'))
    a(L(5, '<UnitAIType>UNITAI_MERCHANT</UnitAIType>'))
    a(L(5, '<bUnitAI>1</bUnitAI>'))
    a(L(4, '</UnitAI>'))
    a(L(3, '</UnitAIs>'))
    a(L(3, '<PrereqOrBuildings>'))
    for b in u['gates']:
        a(L(4, '<BuildingType>%s</BuildingType>' % b))
    a(L(3, '</PrereqOrBuildings>'))
    a(L(3, '<PrereqTech>%s</PrereqTech>' % u['tech']))
    if u['obs']:
        a(L(3, '<ObsoleteTech>%s</ObsoleteTech>' % u['obs']))
    a(L(3, '<iCost>%d</iCost>' % u['cost']))
    a(L(3, '<iAdvancedStartCost>-1</iAdvancedStartCost>'))
    a(L(3, '<iBaseUpkeep>%d</iBaseUpkeep>' % u['upkeep']))
    a(L(3, '<iMoves>%d</iMoves>' % u['moves']))
    a(L(3, '<iAsset>%d</iAsset>' % u['asset']))
    groups = [('ART_DEF_%s' % u['type'], u['art'][1])] + list(u['extra'])
    size = sum(n for _, n in groups)
    a(L(3, '<UnitMeshGroups>'))
    a(L(4, '<iGroupSize>%d</iGroupSize>' % size))
    a(L(4, '<fMaxSpeed>1.75</fMaxSpeed>'))
    a(L(4, '<fPadTime>1</fPadTime>'))
    a(L(4, '<iMeleeWaveSize>%d</iMeleeWaveSize>' % size))
    a(L(4, '<iRangedWaveSize>0</iRangedWaveSize>'))
    for tag, n in groups:
        a(L(4, '<UnitMeshGroup>'))
        a(L(5, '<iRequired>%d</iRequired>' % n))
        a(L(5, '<EarlyArtDefineTag>%s</EarlyArtDefineTag>' % tag))
        a(L(4, '</UnitMeshGroup>'))
    a(L(3, '</UnitMeshGroups>'))
    a(L(3, '<FormationType>FORMATION_TYPE_DEFAULT</FormationType>'))
    a(L(3, '<Actions>'))
    a(L(4, '<Action>'))
    a(L(5, '<MissionType>%s</MissionType>' % MISSION))
    a(L(5, '<ActionOutcomes>'))
    # show at home: native culture (Adapt = x speed percent; DLL adds it to the nearest own city = this one) + Python
    a(L(6, '<Outcome>'))
    a(L(7, '<OutcomeType>%s</OutcomeType>' % OUT_HOME))
    a(L(7, '<iChance>100</iChance>'))
    a(L(7, '<Commerces>'))
    a(L(8, '<iCommerce>0</iCommerce>'))
    a(L(8, '<iCommerce>0</iCommerce>'))
    o.extend(adapt(8, u['culture']))
    a(L(7, '</Commerces>'))
    a(L(7, '<PythonName>%s</PythonName>' % u['py_home']))
    o.extend(embed(u['home_code'], 7))
    a(L(6, '</Outcome>'))
    # show on tour: native gold for the troupe's owner + Python for the host city and its ruler
    a(L(6, '<Outcome>'))
    a(L(7, '<OutcomeType>%s</OutcomeType>' % OUT_TOUR))
    a(L(7, '<iChance>100</iChance>'))
    a(L(7, '<Commerces>'))
    o.extend(adapt(8, u['gold']))
    a(L(7, '</Commerces>'))
    a(L(7, '<PythonName>%s</PythonName>' % u['py_tour']))
    o.extend(embed(u['tour_code'], 7))
    a(L(6, '</Outcome>'))
    a(L(5, '</ActionOutcomes>'))
    a(L(4, '</Action>'))
    a(L(3, '</Actions>'))
    a(L(2, '</UnitInfo>'))
    return o


o = [u"<?xml version='1.0' encoding='UTF-8'?>",
     u'<!-- Horizons module, batch QP: round 4 "Curiosities" - travelling players. Nine troupes (Prehistoric to Transhuman), each with ONE action, MISSION_HZ_PERFORM: a show in an own city (culture, temporary happiness, the troupe settles as a free specialist) or in the city of a civilization at peace (gold for the owner, culture and temporary happiness for the host, +1 attitude). The unit is used up (default bKill of the Action). Human toy: UNITAI_MERCHANT only, which the AI never trains. -->',
     u'<Civ4UnitInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4UnitSchema.xml">',
     L(1, '<UnitInfos>')]
for u in UNITS:
    o.append(L(2, '<!-- %s (%s): %s -> obsolete with %s; trained with %s; %s; models: %s -->' % (
        u['name'], u['era'], u['tech'], u['obs'] or 'nothing', ' / '.join(u['gates']),
        ('settles as %s (cap %d per city)' % (u['spec'], CAP)) if u['spec'] else 'leaves no resident (culture and happy turns only)',
        u['art_note'])))
    o.extend(unit_xml(u))
o.append(L(1, '</UnitInfos>'))
o.append(u'</Civ4UnitInfos>')
write('Modules/Horizons/Horizons_QP_CIV4UnitInfos.xml', u'\n'.join(o) + u'\n')

for u in UNITS:
    write('py_check/%s.py' % u['py_home'], u['home_code'] + u'\n')
    write('py_check/%s.py' % u['py_tour'], u['tour_code'] + u'\n')

# ------------------------------------------------------------------------------------------------ outcome infos
write('Modules/Horizons/Horizons_QP_CIV4OutcomeInfos.xml', u'\n'.join([
    u'<?xml version="1.0"?>',
    u'<!-- Horizons module, batch QP: the two outcomes of MISSION_HZ_PERFORM. The territory flags are read by CvOutcome::isPossible '
    u'(CvOutcome.cpp:415-454): HOME only in friendly territory (own team or a vassal), TOUR in friendly or neutral territory, never '
    u'at war, never in NPC territory (bBarbarianTerritory defaults to 0). The Python of each troupe splits own city / other owner. -->',
    u'<Civ4OutcomeInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4GameInfoSchema.xml">',
    L(1, '<OutcomeInfos>'),
    L(2, '<OutcomeInfo>'),
    L(3, '<Type>%s</Type>' % OUT_HOME),
    L(3, '<Description>TXT_KEY_%s</Description>' % OUT_HOME),
    L(3, '<Message>TXT_KEY_%s_MESSAGE</Message>' % OUT_HOME),
    L(3, '<bFriendlyTerritory>1</bFriendlyTerritory>'),
    L(3, '<bNeutralTerritory>0</bNeutralTerritory>'),
    L(3, '<bHostileTerritory>0</bHostileTerritory>'),
    L(3, '<bCity>1</bCity>'),
    L(2, '</OutcomeInfo>'),
    L(2, '<OutcomeInfo>'),
    L(3, '<Type>%s</Type>' % OUT_TOUR),
    L(3, '<Description>TXT_KEY_%s</Description>' % OUT_TOUR),
    L(3, '<Message>TXT_KEY_%s_MESSAGE</Message>' % OUT_TOUR),
    L(3, '<bFriendlyTerritory>1</bFriendlyTerritory>'),
    L(3, '<bNeutralTerritory>1</bNeutralTerritory>'),
    L(3, '<bHostileTerritory>0</bHostileTerritory>'),
    L(3, '<bCity>1</bCity>'),
    L(2, '</OutcomeInfo>'),
    L(1, '</OutcomeInfos>'),
    u'</Civ4OutcomeInfos>']) + u'\n')

# ------------------------------------------------------------------------------------------------ mission info
write('Modules/Horizons/Horizons_QP_CIV4MissionInfos.xml', u'\n'.join([
    u'<?xml version="1.0"?>',
    u'<!-- Horizons module, batch QP: the troupes\' action. Tag set of MISSION_ENTERTAIN_CITY (core) with EntityEventType NONE '
    u'(the wagon, wagon-train and shuttle models have no great-person animation; batch OU did the same) and its own button. -->',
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
    L(3, '<Button>Art/Interface/Buttons/Horizons/hz_perform.dds</Button>'),
    L(2, '</MissionInfo>'),
    L(1, '</MissionInfos>'),
    u'</Civ4MissionInfos>']) + u'\n')

# ------------------------------------------------------------------------------------------------ automation (2026-11-12)
# "Automate Tour" (user's request: "could you add an automate function to the touring groups?").  Needs the Horizons game
# DLL `rebuilt6` (engine\apply_patches6.py): AUTOMATE_PERFORM is the 20th automation type and the DLL registers its name.
# The core file has 19 AutomateInfos without <Type>, and type-less module entries are appended, so this one gets index 19
# = AUTOMATE_PERFORM, as the widget help (GC.getAutomateInfo(action.getAutomateType())) requires.  No other module adds
# AutomateInfos (checked 2026-11-12).
AUTOMATE = 'ACTION_HZ_AUTOMATE_PERFORM'
write('Modules/Horizons/Horizons_QP_CIV4AutomateInfos.xml', u'\n'.join([
    u'<?xml version="1.0"?>',
    u'<!-- Horizons module, batch QP: "Automate Tour" for the travelling players. Engine side: AUTOMATE_PERFORM in the Horizons '
    u'game DLL (rebuilt6). Must stay the only module AutomateInfo: its position (after the 19 core entries) is its number. -->',
    u'<Civ4AutomateInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4UnitSchema.xml">',
    L(1, '<AutomateInfos>'),
    L(2, '<AutomateInfo>'),
    L(3, '<Description>TXT_KEY_%s</Description>' % AUTOMATE),
    L(3, '<Help>TXT_KEY_%s_HELP</Help>' % AUTOMATE),
    L(3, '<HotKey>KB_A</HotKey>'),
    L(3, '<bAltDown>0</bAltDown>'),
    L(3, '<bShiftDown>0</bShiftDown>'),
    L(3, '<bCtrlDown>0</bCtrlDown>'),
    L(3, '<iHotKeyPriority>0</iHotKeyPriority>'),
    L(3, '<HotKeyAlt/>'),
    L(3, '<bAltDownAlt>0</bAltDownAlt>'),
    L(3, '<bShiftDownAlt>0</bShiftDownAlt>'),
    L(3, '<bCtrlDownAlt>0</bCtrlDownAlt>'),
    L(3, '<iHotKeyPriorityAlt>0</iHotKeyPriorityAlt>'),
    L(3, '<Command>COMMAND_AUTOMATE</Command>'),
    L(3, '<Automate>AUTOMATE_PERFORM</Automate>'),
    L(3, '<bVisible>1</bVisible>'),
    L(3, '<Button>Art/Interface/Buttons/Horizons/hz_perform_auto.dds</Button>'),
    L(2, '</AutomateInfo>'),
    L(1, '</AutomateInfos>'),
    u'</Civ4AutomateInfos>']) + u'\n')


# ------------------------------------------------------------------------------------------------ art defines (deep copies)
def ln(el):
    t = el.tag
    return t.rsplit('}', 1)[-1] if isinstance(t, str) else None


def load_live_art():
    out = {}
    for rel in R['kinds']['UnitArtInfo']['files']:
        root = etree.parse(os.path.join(MOD, rel), etree.XMLParser(remove_comments=True, huge_tree=True)).getroot()
        for e in root.iter():
            if ln(e) == 'UnitArtInfo':
                t = [c for c in e if ln(c) == 'Type']
                if t and t[0].text and t[0].text.strip() not in out:
                    out[t[0].text.strip()] = (e, rel)
    return out


ARTS = load_live_art()
art_out = [u'<?xml version="1.0" encoding="utf-8"?>',
           u'<!-- Horizons module, batch QP: unit art defines. Each is an exact copy of a live define with a new Type and Button; '
           u'the further mesh groups of each troupe point at live defines directly. Only the buttons are new art. -->',
           u'<Civ4ArtDefines xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:noNamespaceSchemaLocation="..\\..\\Xml\\Schema\\Caveman2Cosmos.xsd">',
           L(1, '<UnitArtInfos>')]
for u in UNITS:
    src, rel = ARTS[u['art'][0]]
    for x, _ in u['extra']:
        assert x in ARTS, x
    e = copy.deepcopy(src)
    for el in e.iter():
        if isinstance(el.tag, str) and '}' in el.tag:
            el.tag = el.tag.split('}', 1)[1]
    for c in e:
        if ln(c) == 'Type':
            c.text = 'ART_DEF_%s' % u['type']
        elif ln(c) == 'Button':
            c.text = 'Art/Interface/Buttons/Horizons/hz_%s.dds' % u['key'].lower()
    e.tail = None
    etree.indent(e, space=T, level=2)
    txt = etree.tostring(e, encoding='unicode', with_tail=False)
    art_out.append(L(2, '<!-- copy of %s (%s) -->' % (u['art'][0], rel.replace('\\', '/'))))
    art_out.append(L(2, txt.strip()))
art_out.append(L(1, '</UnitArtInfos>'))
art_out.append(u'</Civ4ArtDefines>')
write('Modules/Horizons/Horizons_QP_CIV4ArtDefines_Unit.xml', u'\n'.join(art_out) + u'\n')

# ------------------------------------------------------------------------------------------------ text
B = u'[ICON_BULLET]'
NL = u'[NEWLINE]'


def help_text(u):
    if u['space']:
        own = u'one of your own orbital cities (Cislunar Space, the Inner or Outer Solar System, Transneptunian Space)'
        abroad = u'an orbital city of a civilization you are at peace with'
    else:
        own = u'one of your own cities'
        abroad = u'a city of a civilization you are at peace with'
    if u['spec']:
        home = (u'Perform in %s: %d [ICON_CULTURE] at once, +1 [ICON_HAPPY] for %d turns, and the players stay on as a free resident %s '
                u'(at most %s resident troupes per city)' % (own, u['culture'], TURNS, SPEC_NAME[u['spec']], CAP_WORD))
    else:
        home = (u'Perform in %s: %d [ICON_CULTURE] at once and +1 [ICON_HAPPY] for %d turns; then the players move on '
                u'(troupes stay on as residents from the Troubadours onwards)' % (own, u['culture'], TURNS))
    lines = [
        home,
        u'Perform in %s: %d [ICON_GOLD] in ticket money for you; %d [ICON_CULTURE] and +1 [ICON_HAPPY] for %d turns for the host '
        u'city; its ruler thinks better of you (+1 attitude, once per civilization)' % (abroad, u['gold'], u['culture'], TURNS),
        u'One show at a time: not in a city in disorder or one already enjoying temporary happiness. The troupe is used up',
        u'Trained in %s with a %s' % (u'an orbital city' if u['space'] else u'a city', gate_text(u['gates'])),
        u'Amounts and turns are for Normal game speed and scale with it',
    ]
    return NL.join(B + l for l in lines) + NL + u['strategy']


STRATEGY = {
    'BONE_FLUTE_BAND': u'Best spent on a young city, where the culture can push the borders out; abroad, a band is a cheap way to make a first friend.',
    'EPIC_SINGERS': u'Sing where borders are cramped or tempers short; abroad, a song is often the cheapest gift a young civilization can offer a neighbour.',
    'THESPIAN_WAGON': u'Roll it into the city that most needs a lift, or take it to a neighbour you would like to keep friendly.',
    'TROUBADOURS': u'The first troupe that stays: let them settle where you want more Great Artists, or use them to woo a neighbour you would rather not fight.',
    'COMMEDIA_TROUPE': u'A cheerful fix for an unhappy city that also leaves a resident artist behind; on tour the ticket money repays half their cost.',
    'CIRCUS_CARAVAN': u'Its performers settle as Celebrities, who add gold and lasting happiness, so send the first caravans to your largest and grumpiest cities.',
    'TOURING_BAND': u'Tour the cities of the neighbour you most need on your side; at home every resident star is a little lasting happiness.',
    'HOLOGRAM_REVUE': u'Happiness that never needs feeding: fill the resident places of your biggest cities first, then sell the spare shows abroad.',
    'ZERO_G_ACROBATS': u'The only troupe that reaches your orbital cities, where every point of happiness counts.',
}

PEDIA = {
    'BONE_FLUTE_BAND':
    u'The oldest musical instruments yet found are flutes from caves in the Swabian Jura of southern Germany, made more than 35,000 years '
    u'ago from mammoth ivory and the wing bones of birds; the best preserved, from Hohle Fels, was cut from the bone of a griffon vulture '
    u'and has five finger holes. Ice Age hunters lived in small bands, and archaeologists think that several bands met at certain places '
    u'and seasons to trade, find partners and celebrate, which is when a good flute player would have been worth knowing. At Mezin in '
    u'Ukraine, mammoth bones painted with red ochre have been interpreted as a set of percussion instruments. Whether anyone danced '
    u'to them, the bones do not say.',
    'EPIC_SINGERS':
    u'Long before epics were written down, they were sung. The adventures of Gilgamesh, king of Uruk, circulated as Sumerian poems '
    u'before scribes gathered them into the Babylonian epic, and Homer\'s Odyssey shows the trade at work: the blind singer Demodokos '
    u'is given a lyre and a seat at the feast, and sings of Troy until a guest who has not yet given his name hides his face and weeps. '
    u'How could anyone remember so many thousands of lines? In the 1930s the American scholar Milman Parry and his assistant Albert '
    u'Lord took recording equipment to Yugoslavia and found the answer in its coffee houses: singers who could not read built long '
    u'epics as they went, from stock phrases and familiar scenes. One of them, Avdo Mededovic, sang them a single poem of more than '
    u'twelve thousand lines, about as long as the Odyssey.',
    'THESPIAN_WAGON':
    u'Actors are still called thespians after Thespis of Icaria, who by tradition was the first to step out of the chorus and speak as '
    u'a character, and who won the first contest for tragedy at the Athenian festival of Dionysus around 534 BC. The Roman poet Horace, '
    u'writing some five hundred years later, adds the detail that made Thespis the patron of every touring company: he carried his plays '
    u'about on wagons, with performers whose faces were smeared with wine lees. Whether the wagon is history or simply a good story, '
    u'nobody can now say, since the sources are late; but it has outlasted the plays, none of which survives. Greek drama spread far '
    u'beyond Athens, and by the third century BC guilds of professional performers, the Artists of Dionysus, travelled from festival to '
    u'festival across the Greek world.',
    'TROUBADOURS':
    u'The troubadours were poet-composers who wrote in Occitan, the language of southern France, from the end of the eleventh century '
    u'to the end of the thirteenth. The first whose songs survive was a great lord, William IX, Duke of Aquitaine, whose verses range '
    u'from devout to scandalous. About four hundred and fifty troubadours are known by name, among them a number of women, the '
    u'trobairitz, such as the Comtessa de Dia. Their great theme was fin\'amor, refined love, usually addressed to a lady who was married '
    u'to someone else and safely out of reach. Troubadours did not always perform their own songs: jongleurs, professional entertainers '
    u'who might also juggle, tumble or tell stories, carried them from court to court. Some two and a half thousand of their poems '
    u'survive, but melodies for only about a tenth of them, so we know far better what they said than how they sounded.',
    'COMMEDIA_TROUPE':
    u'On 25 February 1545 eight men met before a notary in Padua and signed an agreement to tour as a company for a season and share '
    u'the takings; it is the oldest known contract of a professional theatre company. The commedia dell\'arte that grew from such '
    u'companies played without written scripts. The actors improvised on a plot outline pinned up behind the stage, using stock '
    u'characters with fixed masks and costumes: Pantalone, the miserly Venetian merchant; the pompous Doctor; the boastful Captain; and '
    u'the servants Arlecchino and Brighella. Women played the female roles, and Isabella Andreini of the Gelosi company became one of '
    u'the most admired performers of her age. The troupes toured Italy, France and Spain, and left the stage a prop that gave English '
    u'a word: the slapstick, two wooden slats that clap with a loud crack without hurting anyone.',
    'CIRCUS_CARAVAN':
    u'The modern circus began in London in 1768, when Philip Astley, a former cavalry sergeant-major, gave displays of trick riding in a '
    u'ring and charged the public to watch. He found that a ring about thirteen metres across let a rider stand on the back of a '
    u'cantering horse, steadied by the circling, and circus rings are still made that size. Between the riding acts he added acrobats, '
    u'rope dancers and a clown, and in 1782 a rival, Charles Hughes, and his partner, the songwriter Charles Dibdin, gave the new '
    u'entertainment its name when they opened the Royal Circus nearby. Travelling companies soon carried it across Europe and America by wagon. In 1825 an American showman, Joshuah Purdy Brown, '
    u'began raising a canvas tent in each town instead of hiring a hall, and the big top was born. The parade that announced a circus '
    u'in town was a free show in itself.',
    'TOURING_BAND':
    u'Musicians have always gone where the audience was, but the twentieth century turned the tour into an industry. In the 1930s swing '
    u'bands crossed North America playing one-night stands in a different ballroom almost every evening; Duke Ellington\'s orchestra '
    u'travelled the South in chartered Pullman sleeping cars, which also spared its members the segregated hotels. Records and radio made '
    u'the bands famous, and the tour turned fame into money. On 15 August 1965 the Beatles played to more than 55,000 people at Shea '
    u'Stadium in New York, the first great stadium concert of the rock era; the amplifiers of the day were so weak that the band could '
    u'barely hear itself over the screaming. Later tours added trucks of sound and lighting equipment, stages assembled and struck in a '
    u'day, and road crews larger than the bands they served.',
    'HOLOGRAM_REVUE':
    u'In December 1862 audiences at the Royal Polytechnic Institution in London watched a ghost glide across the stage and pass through '
    u'a living actor. The trick was devised by the engineer Henry Dircks and improved by John Henry Pepper: a large '
    u'sheet of angled glass reflected a brightly lit actor hidden below the stage. It became famous as Pepper\'s ghost, and the two '
    u'inventors argued over the credit. A century and a half later the same principle, with digital projection in place of the hidden '
    u'actor, brought singers who had died years before back onto concert stages, and the newspapers called them holograms. They were '
    u'not, strictly speaking: a true hologram rebuilds the light of a scene in depth, while Pepper\'s ghost is a flat reflection in a pane '
    u'of glass. A hologram revue is the old trick finished properly, with a cast that is never late, never ages and never asks for a '
    u'dressing room.',
    'ZERO_G_ACROBATS':
    u'In November 1859 Jules Leotard swung from one trapeze to another above the audience of the Cirque Napoleon in Paris, the first '
    u'flying trapeze act, and gave his name to the close-fitting costume he wore. Just over a century later came the first musical '
    u'instruments played in space: in December 1965 the crew of Gemini 6A reported a strange object in polar orbit, piloted by a man in a red suit, and then '
    u'played Jingle Bells on a harmonica and a string of bells they had smuggled aboard. Weightlessness is an acrobat\'s dream and a '
    u'choreographer\'s puzzle. With nothing to push against, a performer turns by twisting the body, and a dropped prop stays exactly '
    u'where it was left. At the hub of a spinning habitat the pull is almost nil, so a troupe can stay aloft for minutes instead of '
    u'seconds. The safety net is still in the contract; nobody has found a use for it.',
}
for u in UNITS:
    u['strategy'] = STRATEGY[u['key']]

TEXT = []
for u in UNITS:
    TEXT.append(('TXT_KEY_%s' % u['type'], u['name']))
    TEXT.append(('TXT_KEY_%s_HELP' % u['type'], help_text(u)))
    TEXT.append(('TXT_KEY_%s_PEDIA' % u['type'], PEDIA[u['key']]))
TEXT += [
    ('TXT_KEY_%s' % MISSION, u'Perform'),
    ('TXT_KEY_%s_HELP' % MISSION, u'Stage a show in this city: at home for culture, a merry mood and perhaps a resident troupe; '
                                  u'abroad for ticket money and goodwill. The troupe is used up.'),
    ('TXT_KEY_%s' % OUT_HOME, u'Home Show'),
    ('TXT_KEY_%s_MESSAGE' % OUT_HOME, u'A full house!'),
    ('TXT_KEY_%s' % OUT_TOUR, u'Show on Tour'),
    ('TXT_KEY_%s_MESSAGE' % OUT_TOUR, u'Sold out on tour!'),
    ('TXT_KEY_%s' % AUTOMATE, u'Automate Tour'),
    ('TXT_KEY_%s_HELP' % AUTOMATE, u'The troupe travels by itself and performs wherever a show is worth most: first your own cities '
                                   u'(above all those without resident players, unhappy cities and young cities), then the cities '
                                   u'of a civilization whose ruler it can still win over. When no city can host a show it waits in a '
                                   u'city. A group of troupes stays together and stages one show per city.'),
]
o = [u"<?xml version='1.0' encoding='UTF-8'?>",
     u'<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
for k, v in TEXT:
    assert u'%' not in v and u'<' not in v and u'>' not in v and u'&' not in v, k
    o += [L(1, '<TEXT>'), L(2, '<Tag>%s</Tag>' % k), L(2, '<English>%s</English>' % v), L(1, '</TEXT>')]
o.append(u'</Civ4GameText>')
write('XML/GameText/Modules/Horizons/Horizons_QP_CIV4GameText.xml', u'\n'.join(o) + u'\n')
for k, v in TEXT:
    if k.endswith('_PEDIA'):
        n = len(v.split())
        assert 90 <= n <= 160, (k, n)
        print('  %-44s %d words' % (k, n))

# ------------------------------------------------------------------------------------------------ art requests
REQ = [
    ('hz_bone_flute_band', 'Bone-Flute Band',
     u'Three Ice Age musicians in fur cloaks round a campfire at night at the mouth of a cave: one plays a long thin white bone flute, '
     u'one beats a round hide drum, one dances with both arms raised. A woolly mammoth peers in curiously from the dark edge of the picture.',
     u'Warm orange firelight against deep blue night; the white flute must read clearly at 64 pixels.', 'unit'),
    ('hz_epic_singers', 'Epic Singers',
     u'An old bearded singer seated on a stool in a firelit hall, holding a small wooden lyre, eyes closed in mid-song. Two listeners '
     u'on a bench lean towards him; one of them hides his face in his cloak and weeps.',
     u'Earthy reds and ochres, torchlight; keep the lyre and the singer\'s open mouth large and simple.', 'unit'),
    ('hz_thespian_wagon', 'Thespian Wagon',
     u'A small wooden ox-cart used as a stage in a sunny Greek village square: an actor in a white tragic mask stands on it with arms '
     u'flung wide, while a second actor in a grinning comic mask peeks out from behind a hanging curtain at the back of the cart.',
     u'Bright Mediterranean light, olive green and terracotta; the two masks are the key shapes.', 'unit'),
    ('hz_troubadours', 'Troubadours',
     u'A troubadour in a green tunic playing a lute beneath a castle balcony at dusk, a lady in a blue gown leaning on the balcony with '
     u'a rose; beside him a jongleur in a parti-coloured costume juggles three red balls.',
     u'Twilight violet sky, warm window light; lute and juggled balls clearly visible.', 'unit'),
    ('hz_commedia_troupe', 'Commedia Troupe',
     u'A wooden trestle stage in an Italian piazza: Arlecchino in a costume of coloured diamonds and a black half-mask swings a wooden '
     u'slapstick at Pantalone, an old merchant in red tights with a long-nosed mask, who leaps into the air in surprise.',
     u'Saturated reds, yellows and greens of the diamond costume; comic, lively poses.', 'unit'),
    ('hz_circus_caravan', 'Circus Caravan',
     u'A sawdust circus ring under a red-and-yellow striped big top: a rider stands upright on the back of a cantering white horse, '
     u'arms spread, while a ringmaster in a red coat and top hat cracks a long whip in the air (not at the horse). Painted wagons '
     u'glimpsed through the tent opening.',
     u'Red, gold and white; the standing rider on the horse is the silhouette that must read.', 'unit'),
    ('hz_touring_band', 'Touring Band',
     u'A rock band on a big outdoor stage at night seen from the crowd: a guitarist with a sunburst electric guitar mid-jump, a drummer '
     u'behind, stacks of amplifiers and crossing spotlight beams; the dark heads and raised hands of the crowd along the bottom edge.',
     u'Deep purple night, white and magenta spotlights; strong diagonal of the jumping guitarist.', 'unit'),
    ('hz_hologram_revue', 'Hologram Revue',
     u'A glowing translucent singer made of pale blue light lines stands on a dark stage in a long gown, one arm raised; a faint sheet '
     u'of angled glass and the beam of a projector are visible at the side, and a small human stagehand watches from the wings.',
     u'Black and electric blue with a little warm light from the stagehand\'s lamp.', 'unit'),
    ('hz_zero_g_acrobats', 'Zero-G Acrobats',
     u'Two acrobats in silver costumes somersaulting through the weightless hub of a large rotating space habitat, one catching the '
     u'other by the wrists in mid-air; five juggling balls hang motionless around them. The curved green interior of the habitat '
     u'arches overhead.',
     u'Silver, green and soft white; nothing in the picture should look as if it is falling.', 'unit'),
    ('hz_perform', 'Perform (mission button)',
     u'A pair of theatre masks, one laughing and one weeping, in front of a red velvet curtain lit by a single round spotlight.',
     u'Classic and readable at 64 pixels: gold masks, deep red curtain, a bright spot of light.', 'button'),
    ('hz_perform_auto', 'Automate Tour (automation button)',
     u'The Perform button with a round dark badge in the lower right corner holding two gold arrows that chase each other.',
     u'Must tell apart from Perform at a glance; the badge is the difference.', 'button'),
]
rows = [u'id\tkind\ttitle\tsubject\tnotes\titem']
for i, t, s, n, item in REQ:
    assert u'\t' not in s + n
    rows.append(u'\t'.join([i, u'icon', t, s, n, item]))
write('art_requests_QP.tsv', u'\n'.join(rows) + u'\n')

# ------------------------------------------------------------------------------------------------ table for people
tab = [u'key\tname\tera\ttech\tobsolete\tupgrade\tcost\tculture\tgold\tspecialist\tgates']
for u in UNITS:
    tab.append(u'\t'.join([u['key'], u['name'], u['era'], u['tech'], u['obs'] or '-', u['upg'] or '-', str(u['cost']),
                           str(u['culture']), str(u['gold']), u['spec'] or '-', ','.join(u['gates'])]))
write('py_check/table.txt', u'\n'.join(tab) + u'\n')
