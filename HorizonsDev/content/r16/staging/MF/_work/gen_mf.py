# -*- coding: ascii -*-
"""Generator for Horizons batch MF (round 16 "Sunward"): the collector fields around the Sun and the mass quarries.

    python -B gen_mf.py            write every staged file of the batch
    python -B gen_mf.py --check    write, then check: every MF row of plan/items_r16.tsv present, ASCII, no forbidden
                                   characters, no ':' in a name, pedia lengths, model files staged by r16-look

ONE table below (UNIT, BUILDS, PLACEHOLDERS, FEATURES, UNIT_MERGES, CONCEPT, HINTS) holds every name, number and text.
Numbers that the bench may retune are read from plan/constants_r16.tsv (C[...]) - re-run after a change there.
Writes (paths under content/r16/staging/MF):
  Modules/Horizons/Horizons_MF_CIV4UnitInfos.xml            the Collector Cohort (copy of the live Swarm Rigger)
  Modules/Horizons/Horizons_MF_CIV4ArtDefines_Unit.xml      its art define (the Rigger's model, own button)
  Modules/Horizons/Horizons_MF_CIV4BuildInfos.xml           the two FeatureChange builds
  Modules/Horizons/Horizons_MF_CIV4ImprovementInfos.xml     their placeholder improvements (never on the map)
  Modules/Horizons/Horizons_MF_CIV4FeatureInfos.xml         the 10 features
  Modules/Horizons/Horizons_MF_CIV4ArtDefines_Feature.xml   their art defines (r16-look's models)
  Modules/Horizons/zDepend_Horizons_MF_CIV4UnitInfos.xml    the quarry build merged onto 3 live work units
  Modules/Horizons/Horizons_MF_CIV4NewConceptInfos.xml      the Civilopedia page
  Modules/Horizons/Horizons_MF_CIV4Hints.xml                6 loading-screen hints
  XML/GameText/Modules/Horizons/Horizons_MF_CIV4GameText.xml all texts
  art_MF.tsv and _work/art_MF.tsv                            picture requests (id kind subject brief)
Never hand-edit the generated files; notes_MF.md is written by hand.
"""
import ast, io, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MF = os.path.dirname(HERE)
STAGING = os.path.dirname(MF)
R16 = os.path.dirname(os.path.dirname(STAGING))     # patch 16.1 copy: grow\staging\MF -> content\r16
PLAN = os.path.join(R16, 'plan')
B = 'MF'


def read_tsv(path):
    lines = io.open(path, encoding='utf-8').read().splitlines()
    head = lines[0].split('\t')
    return [dict(zip(head, l.split('\t'))) for l in lines[1:] if l.strip()]


# FIXLIST X4 / decision 16.5 (review r16-rev-x): the swarm runs on random-event triggers (HzSunward pulse)
X4_EVENTS = ("The swarm needs random events switched on: in a game without them no berths are marked, and the Dyson Swarm Coordinator brings the Swarm Keystone with it.")
X4_SHORT = "Berths are marked only in a game with random events switched on."

C = {}
for _d in read_tsv(os.path.join(PLAN, 'constants_r16.tsv')):
    C[_d['name']] = ast.literal_eval(_d['value'])

SNAIL = 600     # live CIV4GameSpeedInfo.xml iSpeedPercent of GAMESPEED_SNAIL (round 12 KS process row SPEED)


def snail(x):
    return max(1, x * SNAIL // 100)


def words(n):
    return {1: 'one', 2: 'two', 3: 'three', 4: 'four', 5: 'five', 6: 'six', 8: 'eight', 10: 'ten', 12: 'twelve'}.get(n, str(n))


# =====================================================================================================================
# THE UNIT: a copy of the live UNIT_HZ_SWARM_RIGGER (Horizons_DS_CIV4UnitInfos.xml) with the edits below
# =====================================================================================================================
UNIT = dict(
    name='Collector Cohort', final='UNIT_HZ_SW_COLLECTOR_COHORT',
    tech='TECH_HZ_SWARM_ORCHESTRATION', cost=C['COHORT_COST'], moves=C['COHORT_MOVES'], work=C['COHORT_WORK'],
    and_buildings=['BUILDING_HZ_SW_FEEDSTOCK'],
    or_buildings=['BUILDING_DEEP_SPACE_DOCKING_BAY', 'BUILDING_CISLUNAR_DOCKING_BAY'],
    builds=['BUILD_HZ_SW_LAY_FIELD'],
    own_art='ART_DEF_UNIT_HZ_SW_COLLECTOR_COHORT', button='Art/Interface/Buttons/Horizons/hz_sw_collector_cohort.dds',
    rigger_art='ART_DEF_UNIT_HZ_SWARM_RIGGER',
    pedia=("One shipment of a swarm: a stack of folded collector films with their struts and power units, carried sunward "
           "by a tug that is spent on arrival. Thin sails have already flown. The Japanese probe IKAROS, launched in May "
           "2010, was the first spacecraft to show solar sailing in interplanetary space and passed Venus that December. "
           "In 1993 Robert Forward was granted a patent for the statite, a craft held in place by the pressure of "
           "sunlight where no orbit would keep it. On a berth near the Sun the cohort unfolds its films, sets them on "
           "their own paths and becomes a Collector Field."),
    help=("Trained in a space city with a Cislunar or Deep Space Docking Bay, and only while your empire holds mass for "
          "one more field and a Collector Berth is still open: then every space city has Collector Feedstock. Without "
          "feedstock the unit stays greyed. Mass comes from Mass Quarries on Mercury and asteroid rocks; each Cohort "
          "uses %d mass at Normal speed (%d at Snail) when it is finished. The Cohort flies to a berth near the Sun and "
          "lays one Collector Field there; the work uses it up. The swarm needs random events switched on: in a game without them no berths are marked, and the Dyson Swarm Coordinator brings the Swarm Keystone with it." % (C['MASS_PER_FIELD'], snail(C['MASS_PER_FIELD']))),
    icon_brief=("A bundle of folded silver and gold films on a slim truss, a small tug with a glowing drive pushing it "
                "toward a bright yellow Sun at the top right; black space. One subject; no text."),
)

# OWN_UNIT_ART False = the plan's words ("art define of the Rigger reused"): the Cohort wears the Rigger's define and so
# its button; the round's validator (R16-KIND) allows no UnitArtInfo in MF. True = an own define (the Rigger's model, own
# button hz_sw_collector_cohort): needs UnitArtInfo allowed for MF in the tools' registry. Coordinator's choice.
OWN_UNIT_ART = True
UNIT['art'] = UNIT['own_art'] if OWN_UNIT_ART else UNIT['rigger_art']

# the live Swarm Rigger's tags that the copy keeps verbatim (printed from Horizons_DS_CIV4UnitInfos.xml)
RIGGER_SUBCOMBATS = ['UNITCOMBAT_SOLAR_SAIL_SPACESHIP', 'UNITCOMBAT_CIVILIAN', 'UNITCOMBAT_PACIFIST',
                     'UNITCOMBAT_SPECIES_AI', 'UNITCOMBAT_MOTILITY_FOOT', 'UNITCOMBAT_QUALITY_SUPERIOR',
                     'UNITCOMBAT_GROUP_COMPANY', 'UNITCOMBAT_SIZE_MEDIUM', 'UNITCOMBAT_HEALS_AS_TECH',
                     'UNITCOMBAT_HEALS_AS_MECHANICAL']
SPACE_CATS = ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_LUNAR', 'MAPCATEGORY_MARTIAN', 'MAPCATEGORY_VENUSIAN',
              'MAPCATEGORY_JOVIAN', 'MAPCATEGORY_SOLAR_SYSTEM', 'MAPCATEGORY_TITANIC']

# =====================================================================================================================
# THE BUILDS (live FeatureChange tag: the engine places the feature, never the improvement - CvPlot::changeBuildProgress,
# SRC CvPlot.cpp 12080-12154; round 12's KS pattern)
# =====================================================================================================================
BUILDS = [
    dict(type='BUILD_HZ_SW_LAY_FIELD', name='Lay a Collector Field', tech='TECH_HZ_SWARM_ORCHESTRATION',
         time=C['FIELD_TIME'], cost=0, kill=1, impr='IMPROVEMENT_HZ_SW_FIELD_SITE', feature='FEATURE_HZ_SW_FILMS_NEW',
         closed=[], button_of='FIELD',
         help=("Lays one Collector Field on a Collector Berth, a marked plot of the inner solar system within two plots "
               "of the Sun, but not inside the borders of another civilization. The Cohort is used up. A field cannot be "
               "pillaged, settled or built over, and every field, whoever lays it, counts toward the stage of the whole "
               "swarm. Your own fields give beam points, which you split on the Swarm tab of the History screen.")),
    dict(type='BUILD_HZ_SW_OPEN_QUARRY', name='Open a Mass Quarry', tech='TECH_HZ_MERCURY_DISASSEMBLY',
         time=C['QUARRY_TIME'], cost=C['QUARRY_GOLD'], kill=0, impr='IMPROVEMENT_HZ_SW_QUARRY_SITE',
         feature='FEATURE_HZ_SW_CUT_A',
         closed=[], button_of='QUARRY',    # closed on CUT_A/B/C and Caloris by their bNoImprovement (SRC CvPlot.cpp 3693)
         help=("Opens a Mass Quarry on a Mercury or Asteroid Surface plot, but not inside the borders of another "
               "civilization, not where a quarry already is and not on the Caloris Basin. The worker is kept. An improvement "
               "already on the plot stays, but no new improvement can be built on a quarry. The quarry gives your empire "
               "%d mass a turn for Collector Cohorts; after %d turns at Normal speed it deepens into a Deep Quarry "
               "(%d a turn), after %d into a Hollowed Crust (%d a turn)."
               % (C['QUARRY_RATE'][0], C['QUARRY_TURNS'][0], C['QUARRY_RATE'][1], C['QUARRY_TURNS'][1],
                  C['QUARRY_RATE'][2]))),
]
UNIT_MERGES = ['UNIT_HZ_SWARM_RIGGER', 'UNIT_HZ_ORBITAL_ASSEMBLY_SWARM', 'UNIT_HZ_BELT_PROSPECTOR']
MERGE_BUILDS = ['BUILD_HZ_SW_OPEN_QUARRY']

# =====================================================================================================================
# THE PLACEHOLDERS (shape of the live IMPROVEMENT_HZ_THAW_WORKS, Horizons_KS; no PrereqTech: the build has it)
# =====================================================================================================================
PLACEHOLDER_ART = 'ART_DEF_IMPROVEMENT_TERRAFORM_GRASS'
PLACEHOLDERS = [
    dict(type='IMPROVEMENT_HZ_SW_FIELD_SITE', name='Collector Field Site', terrains=[], features=['FEATURE_HZ_SW_BERTH']),
    dict(type='IMPROVEMENT_HZ_SW_QUARRY_SITE', name='Mass Quarry Site',
         terrains=['TERRAIN_MERCURY', 'TERRAIN_ASTEROID_SURFACE'], features=[]),
]

# =====================================================================================================================
# THE FEATURES (placed by the builds or by HzSunward.py; never by the map generator)
#   iMovement 0: the feature's cost is ADDED to the terrain's (SRC CvPlot.cpp 5306-5310) - the terrain's own cost
#   pieces = model file names of plan/models_r16.tsv (one FeatureVariety each, in this order)
# =====================================================================================================================
INNER = ['TERRAIN_INNER_SOLAR_SYSTEM']
SUN = ['TERRAIN_SUN']
ROCK = ['TERRAIN_MERCURY', 'TERRAIN_ASTEROID_SURFACE']

PEDIA = dict(
    BERTH=("A Collector Berth marks a place where a collector field may be laid: a free plot of the inner solar system "
           "within two plots of the Sun. The places are limited, as the slots of the geostationary arc around the Earth "
           "are. Satellites there must be spaced apart to avoid radio interference, so only so many can be operated, and "
           "the slots are shared out among countries through the International Telecommunication Union. A berth yields "
           "nothing and allows no other improvement. A city founded on it takes the place away. Any civilization may lay "
           "a field on a berth that lies outside the borders of others. " + X4_SHORT),
    FILMS=("A collector field is a cloud of thin reflective films, each on its own path round the Sun, with the engines "
           "and cells that turn the gathered light into power and beam it away. Freeman Dyson proposed in the journal "
           "Science in 1960 that a civilization short of energy might surround its star with a loose swarm of such "
           "objects on independent orbits, and that the swarm would betray itself by the infrared glow of the heat it "
           "must shed. A field cannot be pillaged, settled or built over. Its look follows the stage of the whole swarm: "
           "scattered glints, then arcs, then bands that join into rings round the Sun."),
    VEIL=("When most of the places around the Sun hold fields, the swarm stands between the Sun and the rest of the "
          "system. Seen from outside, the star shines through a lattice of collectors, and at the end it is dimmed. "
          "Dyson argued in 1960 that the light a swarm catches must leave again as heat, so that a star wrapped in "
          "such a swarm would glow in the infrared. Astronomers have since looked for that glow around other stars; "
          "candidates have been reported, and dust is among the ordinary explanations offered for them. The veil "
          "yields nothing, and a Sun Scoop can still be built beneath it."),
    CUT=("A mass quarry cuts the crust of Mercury or of an asteroid rock and throws the spoil into space for the film "
         "works. Gerard O'Neill proposed the electromagnetic mass driver in 1974 to launch ore from the Moon, and built "
         "the first prototype with Henry Kolm in 1976. A paper in the journal Acta Astronautica in 2013 followed the "
         "idea to its end as a thought experiment: Mercury, about seventy percent metal, would be taken completely "
         "apart and made into films a thousandth of a millimetre thick on rigid struts, each new collector powering "
         "faster mining. A quarry gives mass every turn and deepens with age, from Mass Quarry to Deep Quarry to "
         "Hollowed Crust."),
)


def F(**k):
    for x in ('no_city', 'no_impr', 'impassable'):
        k.setdefault(x, 0)
    k.setdefault('pop_destroys', None)
    return k


FEATURES = [
    F(name='BERTH', title='Collector Berth', terrains=INNER, no_impr=1, pop_destroys=0, pedia='BERTH', button='BERTH',
      pieces=['hz_sw_berth']),
    F(name='FILMS_NEW', title='Collector Field (unfurling)', terrains=INNER, no_city=1, no_impr=1, pedia='FILMS',
      button='FIELD', pieces=['hz_sw_films_new']),
    F(name='FILMS_A', title='Collector Field (glitter)', terrains=INNER, no_city=1, no_impr=1, pedia='FILMS',
      button='FIELD', pieces=['hz_sw_films_a_o%d' % i for i in range(8)]),
    F(name='FILMS_B', title='Collector Field (arcs)', terrains=INNER, no_city=1, no_impr=1, pedia='FILMS',
      button='FIELD', pieces=['hz_sw_films_b_o%d' % i for i in range(8)]),
    F(name='FILMS_C', title='Collector Field (bands)', terrains=INNER, no_city=1, no_impr=1, pedia='FILMS',
      button='FIELD', pieces=['hz_sw_films_c_o%d' % i for i in range(8)]),
    F(name='VEIL_A', title='Swarm Veil', terrains=SUN, impassable=1, pedia='VEIL', button='VEIL',
      pieces=['hz_sw_veil_a_v%d' % i for i in range(3)]),
    F(name='VEIL_B', title='Swarm Veil (closed)', terrains=SUN, impassable=1, pedia='VEIL', button='VEIL',
      pieces=['hz_sw_veil_b_v%d' % i for i in range(3)]),
    F(name='CUT_A', no_impr=1, title='Mass Quarry', terrains=ROCK, pop_destroys=0, pedia='CUT', button='QUARRY',
      pieces=['hz_sw_cut_a_v%d' % i for i in range(2)]),
    F(name='CUT_B', no_impr=1, title='Deep Quarry', terrains=ROCK, pop_destroys=0, pedia='CUT', button='QUARRY',
      pieces=['hz_sw_cut_b_v%d' % i for i in range(2)]),
    F(name='CUT_C', no_impr=1, title='Hollowed Crust', terrains=ROCK, pop_destroys=0, pedia='CUT', button='QUARRY',
      pieces=['hz_sw_cut_c_v%d' % i for i in range(2)]),
]

BUTTONS = dict(
    BERTH=('hz_sw_feat_berth', 'Collector Berth (map feature; marks a free place near the Sun)',
           'Six tiny pale-blue points of light in a faint ring on black space, a thin dotted circle joining them, the '
           'edge of a bright Sun at one corner; dim and quiet. One subject; no text.'),
    FIELD=('hz_sw_feat_field', 'Collector Field (map feature; also the button of Lay a Collector Field)',
           'A curved band of many small bright silver and gold film panels, tilted to catch light, sweeping across black '
           'space in front of a glowing yellow Sun. One subject; no text.'),
    VEIL=('hz_sw_feat_veil', 'Swarm Veil (map feature on the Sun)',
          'The disc of the Sun seen through a dark hexagonal lattice of collectors, its light dimmed to deep orange, gold '
          'glints at the lattice nodes. One subject; no text.'),
    QUARRY=('hz_sw_feat_quarry', 'Mass Quarry (map feature; also the button of Open a Mass Quarry)',
            'A stepped dark pit cut into pale grey cratered ground, a long thin rail launcher rising from its rim and a '
            'stream of small ore pellets flying off into black space. One subject; no text.'),
)


def button_path(key):
    return 'Art/Interface/Buttons/Horizons/%s.dds' % BUTTONS[key][0]


# =====================================================================================================================
# THE CIVILOPEDIA PAGE AND THE HINTS (numbers from plan/constants_r16.tsv)
# =====================================================================================================================
PCT = C['STAGE_PCT']
MULT = C['STAGE_MULT']
CONCEPT = dict(
    type='CONCEPT_HZ_SW_SWARM', title='The Swarm around the Sun',
    pedia=(
        "[BOLD]The places[\\BOLD][NEWLINE]When the first civilization learns [LINK=TECH_HZ_SWARM_ORCHESTRATION]Swarm "
        "Orchestration[\\LINK], every free plot of the inner solar system within two plots of the Sun is marked with a "
        "Collector Berth. A plot that holds another feature or an improvement, or lies next to a city, gets none. The "
        "berths are the places of the swarm, counted from the map itself: about a hundred on a Giant map, about two "
        "hundred and thirty on a map with the Sun room. Nobody can make "
        "more of them."
        "[PARAGRAPH:2][BOLD]The fields[\\BOLD][NEWLINE]A Collector Cohort is trained in a space city with a Cislunar or "
        "Deep Space Docking Bay. It flies to a berth that lies outside the borders of other civilizations and lays a "
        "Collector Field there; the Cohort is used up. A field cannot be pillaged, settled or built over. Every field "
        "counts for the civilization that laid it."
        "[PARAGRAPH:2][BOLD]Mass[\\BOLD][NEWLINE]A Cohort can only be trained while your empire holds mass for it and a "
        "berth is open; then every space city has Collector Feedstock, and without it the unit is greyed. Mass comes from "
        "Mass Quarries, opened with [LINK=TECH_HZ_MERCURY_DISASSEMBLY]Mercury Disassembly[\\LINK] by the Swarm Rigger, "
        "the Orbital Assembly Swarm and the Belt Prospector on Mercury and Asteroid Surface plots that you choose. A "
        "quarry gives %d mass a turn, a Deep Quarry %d, a Hollowed Crust %d; a quarry deepens after %d and %d turns at "
        "Normal speed (slower speeds take longer). A Cohort uses %d mass at Normal speed (%d at Snail), and the stock "
        "holds enough for %s Cohorts."
        "[PARAGRAPH:2][BOLD]The stages[\\BOLD][NEWLINE]The share of the places that hold fields, laid by anyone, is the "
        "stage of the swarm, the same for everybody: Glitter from the first field, Arcs at %d percent, Rings at %d, The "
        "Veil at %d, when the Sun begins to dim, and The Swarm Entire at %d. A stage never goes back. Each stage raises "
        "what every field gives its owner: %d, %d, %d, %d and %d percent."
        "[PARAGRAPH:2][BOLD]The beam[\\BOLD][NEWLINE]Your share of the places, times the stage, is your beam: a field "
        "is worth one point at Glitter when the Sun has %d places, less around a larger Sun and more around a smaller "
        "one, so that the whole swarm sends %d points at The Swarm Entire on any map. On the Swarm "
        "tab of the History screen you split your points in eighths: research (%d research in the capital per point, and %d "
        "percent research in every city per %d points), space industry (per %d points %d hammers and %d percent "
        "production in every space city), laser sails (your long voyages in flight arrive sooner, never by more than %d "
        "percent of the flight) and mirrors (per %d points %d percent faster terraforming of Mars and Venus). All of it "
        "goes to research until you change it."
        "[PARAGRAPH:2][BOLD]The Keystone[\\BOLD][NEWLINE]When the swarm is entire, the Swarm Keystone goes to the capital "
        "of the civilization with the most fields, human or computer, if it holds at least %d percent of the places; "
        "once no berth is "
        "open, the largest share is enough. The Dyson Swarm victory needs the Dyson Swarm Coordinator AND the Swarm "
        "Keystone. In a game without random events, or on a map without a Sun, there is no swarm to build: there the "
        "Coordinator brings the Keystone with it."
        "[PARAGRAPH:2][BOLD]Rivals[\\BOLD][NEWLINE]Computer rivals do not open quarries or train Cohorts. From "
        "Mercury Disassembly on, each opens a hidden quarry every %d turns at Normal speed, up to %d, and pays the "
        "quarry's gold; these quarries give mass as yours do. A rival who knows Swarm Orchestration buys fields with "
        "that mass and with gold: one field's mass and %s gold each (at Normal speed), at most %d percent of the places "
        "for one rival. On a purchase turn a rival buys up to %d fields for "
        "every %d places of the Sun, as far as its mass and gold reach. A rival with the most fields can receive the "
        "Keystone; their fields raise the stage for everyone. No computer player founds the space cities the Dyson "
        "Swarm Coordinator needs, so a rival that holds the Keystone and knows the Coordinator's technology may pay "
        "%s gold for it instead (at Normal speed) and raise it in its capital."
        % (C['QUARRY_RATE'][0], C['QUARRY_RATE'][1], C['QUARRY_RATE'][2], C['QUARRY_TURNS'][0], C['QUARRY_TURNS'][1],
           C['MASS_PER_FIELD'], snail(C['MASS_PER_FIELD']), words(C['MASS_CAP_FIELDS']),
           PCT[2], PCT[3], PCT[4], PCT[5], MULT[1], MULT[2], MULT[3], MULT[4], MULT[5],
           C['REF_PLACES'], C['REF_PLACES'] * MULT[5] // 100,
           C['RESEARCH_FLAT'], C['RESEARCH_PCT_PER_4'], 4, C['INDUSTRY_UNIT'], C['INDUSTRY_FLAT'], C['INDUSTRY_PCT'],
           C['SAIL_MAX_OFF'], C['MIRROR_UNIT'], C['MIRROR_PCT'],
           C['KEYSTONE_FLOOR'], C['AI_QUARRY_EVERY'], C['AI_QUARRY_MAX'],
           '{:,}'.format(C['COHORT_COST'] * C['AI_GOLD_PERCENT'] // 100), C['AI_MAX_SHARE'], C['AI_BUY_MULT'],
           C['REF_PLACES'], '{:,}'.format(C['COORDINATOR_ICOST'] * C['AI_COORD_GOLD_PERCENT'] // 100))),
)
HINTS = [
    "Collector Berths mark the places around the Sun where a Collector Field can be laid; there are only so many of them.",
    "A Collector Cohort can only be trained while your empire holds mass for it: open Mass Quarries on Mercury and on "
    "asteroid rocks.",
    "Mass Quarries deepen with age, and a Hollowed Crust gives %s times the mass of a fresh cut."
    % words(C['QUARRY_RATE'][2] // C['QUARRY_RATE'][0]),
    "Every collector field, whoever lays it, raises the stage of the swarm, and each stage raises what your own fields "
    "give.",
    "Split the beam of your collector fields on the Swarm tab of the History screen: research, space industry, laser "
    "sails or mirrors for Mars and Venus.",
    "The Dyson Swarm victory needs the Dyson Swarm Coordinator and the Swarm Keystone, which goes to the leading "
    "builder, human or computer, when the swarm is entire.",
]


# =====================================================================================================================
# writers
# =====================================================================================================================
def X(level, s):
    return '\t' * level + s


def unit_file():
    u = UNIT
    o = ["<?xml version='1.0' encoding='UTF-8'?>",
         '<!-- Horizons module, batch MF (round 16 "Sunward"): the Collector Cohort, a copy of the live Swarm Rigger '
         '(Horizons_DS) with its own cost, work rate, one consumed build and the mass gate BUILDING_HZ_SW_FEEDSTOCK '
         '(PrereqAndBuildings; HzSunward.py keeps the feed marker that grants it). Generated by _work/gen_mf.py - do not '
         'edit by hand. -->',
         '<Civ4UnitInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4UnitSchema.xml">', '\t<UnitInfos>', '\t\t<UnitInfo>']
    t = u['final']
    a = o.append
    a(X(3, '<Type>%s</Type>' % t))
    a(X(3, '<Description>TXT_KEY_%s</Description>' % t))
    a(X(3, '<Civilopedia>TXT_KEY_%s_PEDIA</Civilopedia>' % t))
    a(X(3, '<Help>TXT_KEY_%s_HELP</Help>' % t))
    a(X(3, '<Advisor>ADVISOR_ECONOMY</Advisor>'))
    # no <Capture> (decision 17, review r16-rev-x): default NO_UNIT (CvInfoUtil.h EnumWrapper::initVar -1); a defeated
    # Cohort is killed, never handed over (CvUnit.cpp 15355-15366, 1704-1708) - no field without mass by capture
    a(X(3, '<MapCategoryTypes>'))
    for c in SPACE_CATS:
        a(X(4, '<MapCategoryType>%s</MapCategoryType>' % c))
    a(X(3, '</MapCategoryTypes>'))
    a(X(3, '<Combat>UNITCOMBAT_SPACE_WORKER</Combat>'))
    a(X(3, '<SubCombatTypes>'))
    for s in RIGGER_SUBCOMBATS:
        a(X(4, '<SubCombatType>%s</SubCombatType>' % s))
    a(X(3, '</SubCombatTypes>'))
    a(X(3, '<Domain>DOMAIN_LAND</Domain>'))
    a(X(3, '<DefaultUnitAI>UNITAI_WORKER</DefaultUnitAI>'))
    a(X(3, '<bCanMoveImpassable>1</bCanMoveImpassable>'))
    a(X(3, '<bCanMoveAllTerrain>1</bCanMoveAllTerrain>'))
    a(X(3, '<bIgnoreTerrainCost>1</bIgnoreTerrainCost>'))
    a(X(3, '<UnitAIs>'))
    a(X(4, '<UnitAI>'))
    a(X(5, '<UnitAIType>UNITAI_WORKER</UnitAIType>'))
    a(X(5, '<bUnitAI>1</bUnitAI>'))
    a(X(4, '</UnitAI>'))
    a(X(3, '</UnitAIs>'))
    a(X(3, '<Builds>'))
    for b in u['builds']:
        a(X(4, '<BuildType>%s</BuildType>' % b))
    a(X(3, '</Builds>'))
    a(X(3, '<PrereqAndBuildings>'))
    for b in u['and_buildings']:
        a(X(4, '<BuildingType>%s</BuildingType>' % b))
    a(X(3, '</PrereqAndBuildings>'))
    a(X(3, '<PrereqOrBuildings>'))
    for b in u['or_buildings']:
        a(X(4, '<BuildingType>%s</BuildingType>' % b))
    a(X(3, '</PrereqOrBuildings>'))
    a(X(3, '<PrereqTech>%s</PrereqTech>' % u['tech']))
    a(X(3, '<iCost>%d</iCost>' % u['cost']))
    a(X(3, '<iHurryCostModifier>10000</iHurryCostModifier>'))
    a(X(3, '<iAdvancedStartCost>-1</iAdvancedStartCost>'))
    a(X(3, '<iMoves>%d</iMoves>' % u['moves']))
    a(X(3, '<iWorkRate>%d</iWorkRate>' % u['work']))
    a(X(3, '<iBaseUpkeep>1</iBaseUpkeep>'))
    a(X(3, '<iAsset>1</iAsset>'))
    a(X(3, '<UnitMeshGroups>'))
    a(X(4, '<iGroupSize>3</iGroupSize>'))
    a(X(4, '<fMaxSpeed>1.75</fMaxSpeed>'))
    a(X(4, '<fPadTime>1</fPadTime>'))
    a(X(4, '<iMeleeWaveSize>3</iMeleeWaveSize>'))
    a(X(4, '<iRangedWaveSize>0</iRangedWaveSize>'))
    a(X(4, '<UnitMeshGroup>'))
    a(X(5, '<iRequired>2</iRequired>'))
    a(X(5, '<EarlyArtDefineTag>%s</EarlyArtDefineTag>' % u['art']))
    a(X(5, '<LateArtDefineTag>%s</LateArtDefineTag>' % u['art']))
    a(X(4, '</UnitMeshGroup>'))
    a(X(3, '</UnitMeshGroups>'))
    a(X(3, '<FormationType>FORMATION_TYPE_DEFAULT</FormationType>'))
    o += ['\t\t</UnitInfo>', '\t</UnitInfos>', '</Civ4UnitInfos>']
    return '\n'.join(o) + '\n'


def unit_art_file():
    u = UNIT
    o = ['<?xml version="1.0" encoding="utf-8"?>',
         '<!-- Horizons module, batch MF (round 16 "Sunward"): unit art define of the Collector Cohort = the live '
         'ART_DEF_UNIT_HZ_SWARM_RIGGER (Horizons_DS) with its own button; no new model. Generated by _work/gen_mf.py - '
         'do not edit by hand. -->',
         '<Civ4ArtDefines xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
         'xsi:noNamespaceSchemaLocation="..\\..\\Xml\\Schema\\Caveman2Cosmos.xsd">', '\t<UnitArtInfos>', '\t\t<UnitArtInfo>']
    for line in ['<Type>%s</Type>' % u['art'], '<Button>%s</Button>' % u['button'], '<fScale>0.4</fScale>',
                 '<fInterfaceScale>1.0</fInterfaceScale>', '<NIF>Art/Units/FinalFrontier_Scout/Scout.nif</NIF>',
                 '<KFM>Art/Units/FinalFrontier_Scout/Scout.kfm</KFM>',
                 '<SHADERNIF>Art/Units/FinalFrontier_Scout/Scout_FX.nif</SHADERNIF>']:
        o.append(X(3, line))
    o += [X(3, '<ShadowDef>'), X(4, '<ShadowNIF>Art/Units/01_UnitShadows/FighterShadow.nif</ShadowNIF>'),
          X(4, '<ShadowAttachNode>BIP Pelvis</ShadowAttachNode>'), X(4, '<fShadowScale>0</fShadowScale>'),
          X(3, '</ShadowDef>')]
    for line in ['<fBattleDistance>0.35</fBattleDistance>', '<fRangedDeathTime>0.31</fRangedDeathTime>',
                 '<bSmoothMove>1</bSmoothMove>', '<fAngleInterpRate>720.0</fAngleInterpRate>', '<fBankRate>0.2</fBankRate>',
                 '<bActAsRanged>1</bActAsRanged>', '<TrainSound>AS2D_UNIT_BUILD_UNIT</TrainSound>',
                 '<SelectionSound>AS3D_UN_SPACESHIP_FORTIFY</SelectionSound>',
                 '<ActionSound>AS3D_UN_SPACESHIP_FORTIFY</ActionSound>']:
        o.append(X(3, line))
    o += ['\t\t</UnitArtInfo>', '\t</UnitArtInfos>', '</Civ4ArtDefines>']
    return '\n'.join(o) + '\n'


def builds_file():
    o = ["<?xml version='1.0' encoding='UTF-8'?>",
         '<!-- Horizons module, batch MF (round 16 "Sunward"): the two FeatureChange builds of the swarm (as the live '
         'BUILD_PLACE_ASTEROID and round 12\'s KS builds): the engine places the feature, never the placeholder '
         'improvement, which only decides where the build is legal. Quarry: closed on every quarry and on the Caloris '
         'Basin by their bNoImprovement (SRC CvPlot.cpp 3693; the placeholder lists none of them). Generated by '
         '_work/gen_mf.py - do not edit by hand. -->',
         '<Civ4BuildInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4UnitSchema.xml">', '\t<BuildInfos>']
    for b in BUILDS:
        a = o.append
        a('\t\t<BuildInfo>')
        a(X(3, '<Type>%s</Type>' % b['type']))
        a(X(3, '<Description>TXT_KEY_%s</Description>' % b['type']))
        a(X(3, '<Help>TXT_KEY_%s_HELP</Help>' % b['type']))
        a(X(3, '<PrereqTech>%s</PrereqTech>' % b['tech']))
        a(X(3, '<iTime>%d</iTime>' % b['time']))
        a(X(3, '<iCost>%d</iCost>' % b['cost']))
        a(X(3, '<bKill>%d</bKill>' % b['kill']))
        a(X(3, '<ImprovementType>%s</ImprovementType>' % b['impr']))
        a(X(3, '<FeatureChange>%s</FeatureChange>' % b['feature']))
        a(X(3, '<EntityEvent>ENTITY_EVENT_BUILD</EntityEvent>'))
        if b['closed']:
            a(X(3, '<FeatureStructs>'))
            for f in b['closed']:
                a(X(4, '<FeatureStruct>'))
                a(X(5, '<FeatureType>%s</FeatureType>' % f))
                a(X(5, '<PrereqTech>TECH_DUMMY</PrereqTech>'))
                a(X(5, '<iTime>0</iTime>'))
                a(X(5, '<iProduction>0</iProduction>'))
                a(X(5, '<bRemove>0</bRemove>'))
                a(X(4, '</FeatureStruct>'))
            a(X(3, '</FeatureStructs>'))
        a(X(3, '<iHotKeyPriority>0</iHotKeyPriority>'))
        a(X(3, '<Button>%s</Button>' % button_path(b['button_of'])))
        a('\t\t</BuildInfo>')
    o += ['\t</BuildInfos>', '</Civ4BuildInfos>']
    return '\n'.join(o) + '\n'


def improvements_file():
    o = ["<?xml version='1.0' encoding='UTF-8'?>",
         '<!-- Horizons module, batch MF (round 16 "Sunward"): the placeholder improvements of the two builds. A '
         'FeatureChange build never places its improvement (SRC CvPlot.cpp 12080-12154); the placeholder only decides '
         'where the build is legal (CvPlot::canHaveImprovement): the field site by the Collector Berth alone (the '
         'berth is bNoImprovement and only this site lists it), the quarry site on Mercury and Asteroid Surface. Shape '
         'of the live IMPROVEMENT_HZ_THAW_WORKS (Horizons_KS). Generated by _work/gen_mf.py - do not edit by hand. -->',
         '<Civ4ImprovementInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4TerrainSchema.xml">', '\t<ImprovementInfos>']
    for p in PLACEHOLDERS:
        a = o.append
        a('\t\t<ImprovementInfo>')
        a(X(3, '<Type>%s</Type>' % p['type']))
        a(X(3, '<Description>TXT_KEY_%s</Description>' % p['type']))
        a(X(3, '<Civilopedia>TXT_KEY_IMPROVEMENT_LAND_WORKED_PEDIA</Civilopedia>'))
        a(X(3, '<ArtDefineTag>%s</ArtDefineTag>' % PLACEHOLDER_ART))
        a(X(3, '<iAdvancedStartCost>-1</iAdvancedStartCost>'))
        a(X(3, '<iAirBombDefense>-1</iAirBombDefense>'))
        a(X(3, '<bOutsideBorders>1</bOutsideBorders>'))
        a(X(3, '<bPlacesFeature>1</bPlacesFeature>'))
        a(X(3, '<bExtraterresial>1</bExtraterresial>'))
        if p['terrains']:
            a(X(3, '<TerrainMakesValids>'))
            for t in p['terrains']:
                a(X(4, '<TerrainMakesValid>'))
                a(X(5, '<TerrainType>%s</TerrainType>' % t))
                a(X(5, '<bMakesValid>1</bMakesValid>'))
                a(X(4, '</TerrainMakesValid>'))
            a(X(3, '</TerrainMakesValids>'))
        if p['features']:
            a(X(3, '<FeatureMakesValids>'))
            for f in p['features']:
                a(X(4, '<FeatureMakesValid>'))
                a(X(5, '<FeatureType>%s</FeatureType>' % f))
                a(X(5, '<bMakesValid>1</bMakesValid>'))
                a(X(4, '</FeatureMakesValid>'))
            a(X(3, '</FeatureMakesValids>'))
        a(X(3, '<bGraphicalOnly>1</bGraphicalOnly>'))
        a('\t\t</ImprovementInfo>')
    o += ['\t</ImprovementInfos>', '</Civ4ImprovementInfos>']
    return '\n'.join(o) + '\n'


def ftype(f):
    return 'FEATURE_HZ_SW_' + f['name']


def fart(f):
    return 'ART_DEF_FEATURE_HZ_SW_' + f['name']


def fpedia(f):
    return 'TXT_KEY_FEATURE_HZ_SW_%s_PEDIA' % f['pedia']


def features_file():
    o = ["<?xml version='1.0' encoding='UTF-8'?>",
         '<!-- Horizons module, batch MF (round 16 "Sunward"): the features of the swarm. Placed only by the two builds '
         'and by HzSunward.py (CyPlot.setFeatureType), never by the map generator (iAppearance -1). Berth and fields '
         'are bNoImprovement (only the field site lists the berth), fields bNoCity, veils bImpassable, all bNukeImmune; '
         'iMovement 0 = the terrain\'s own cost (a feature\'s cost is added, SRC CvPlot.cpp 5306-5310); iGrowth and '
         'iDisappearance keep their default 0. Generated by _work/gen_mf.py - do not edit by hand. -->',
         '<Civ4FeatureInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4TerrainSchema.xml">', '\t<FeatureInfos>']
    for f in FEATURES:
        a = o.append
        a('\t\t<FeatureInfo>')
        a(X(3, '<Type>%s</Type>' % ftype(f)))
        a(X(3, '<Description>TXT_KEY_%s</Description>' % ftype(f)))
        a(X(3, '<Civilopedia>%s</Civilopedia>' % fpedia(f)))
        a(X(3, '<ArtDefineTag>%s</ArtDefineTag>' % fart(f)))
        a(X(3, '<YieldChanges>'))          # stated although all 0 (plan: no yields), as round 12's KS features
        for y in (0, 0, 0):
            a(X(4, '<iYieldChange>%d</iYieldChange>' % y))
        a(X(3, '</YieldChanges>'))
        a(X(3, '<iMovement>0</iMovement>'))
        a(X(3, '<iSeeThrough>0</iSeeThrough>'))
        a(X(3, '<iDefense>0</iDefense>'))
        a(X(3, '<iAppearance>-1</iAppearance>'))
        if f['pop_destroys'] is not None:
            a(X(3, '<iPopDestroys>%d</iPopDestroys>' % f['pop_destroys']))
        if f['impassable']:
            a(X(3, '<bImpassable>1</bImpassable>'))
        if f['no_city']:
            a(X(3, '<bNoCity>1</bNoCity>'))
        if f['no_impr']:
            a(X(3, '<bNoImprovement>1</bNoImprovement>'))
        a(X(3, '<bNukeImmune>1</bNukeImmune>'))
        a(X(3, '<TerrainBooleans>'))
        for t in f['terrains']:
            a(X(4, '<TerrainBoolean>'))
            a(X(5, '<TerrainType>%s</TerrainType>' % t))
            a(X(5, '<bTerrain>1</bTerrain>'))
            a(X(4, '</TerrainBoolean>'))
        a(X(3, '</TerrainBooleans>'))
        a('\t\t</FeatureInfo>')
    o += ['\t</FeatureInfos>', '</Civ4FeatureInfos>']
    return '\n'.join(o) + '\n'


# ---- the model folder: where r16-look staged the pieces (MODEL_BRIEF_R16: Art/Terrain/Horizons/<folder>/) -----------
ART_ROOT = os.path.join(MF, 'Assets', 'art', 'Terrain', 'Horizons')
DEFAULT_FOLDER = 'hz_sw'


def model_folder():
    if os.path.isdir(ART_ROOT):
        for d in sorted(os.listdir(ART_ROOT)):
            if os.path.isfile(os.path.join(ART_ROOT, d, 'hz_sw_berth.nif')):
                return d
    return DEFAULT_FOLDER


def model_path(piece):
    return 'Art/Terrain/Horizons/%s/%s.nif' % (model_folder(), piece)


def artdefines_file():
    o = ['<?xml version="1.0" encoding="iso-8859-1"?>',
         '<!-- Horizons round 16 ("Sunward"), batch MF: art defines of the swarm\'s features. GENERATED by '
         'HorizonsDev/content/r16/staging/MF/_work/gen_mf.py - do not edit. Header and element order as round 12\'s '
         'Horizons_KS_CIV4ArtDefines_Feature.xml. One FeatureVariety per model file of plan/models_r16.tsv, in order: '
         'the films 8 bearings (variety = the plot\'s bearing from the Sun\'s centre, 0 = east), veils 3 pattern offsets '
         '(plot index modulo 3), cuts 2 layouts; HzSunward.py passes the variety to setFeatureType. An art define is '
         'required: CvPlot::setFeatureType reads getArtInfo()->getNumVarieties(). -->',
         '<Civ4ArtDefines xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
         'xsi:noNamespaceSchemaLocation="..\\..\\Xml\\Schema\\Caveman2Cosmos.xsd">', '\t<FeatureArtInfos>']
    for f in FEATURES:
        a = o.append
        a('\t\t<FeatureArtInfo>')
        a(X(3, '<Type>%s</Type>' % fart(f)))
        a(X(3, '<bAnimated>0</bAnimated>'))
        a(X(3, '<bRiverArt>0</bRiverArt>'))
        a(X(3, '<TileArtType>TILE_ART_TYPE_NONE</TileArtType>'))
        a(X(3, '<LightType>LIGHT_TYPE_SUN</LightType>'))
        a(X(3, '<fScale>1.0</fScale>'))
        a(X(3, '<fInterfaceScale>1.0</fInterfaceScale>'))
        a(X(3, '<Button>%s</Button>' % button_path(f['button'])))
        for piece in f['pieces']:
            a(X(3, '<FeatureVariety>'))
            a(X(4, '<FeatureArtPieces>'))
            a(X(5, '<FeatureArtPiece>'))
            a(X(6, '<ModelFile>%s</ModelFile>' % model_path(piece)))
            a(X(6, '<Connections />'))
            a(X(5, '</FeatureArtPiece>'))
            a(X(4, '</FeatureArtPieces>'))
            a(X(4, '<FeatureDummyNodes />'))
            a(X(4, '<bGenerateRotations>0</bGenerateRotations>'))
            a(X(4, '<VarietyButton>%s</VarietyButton>' % button_path(f['button'])))
            a(X(3, '</FeatureVariety>'))
        a('\t\t</FeatureArtInfo>')
    o += ['\t</FeatureArtInfos>', '</Civ4ArtDefines>']
    return '\n'.join(o) + '\n'


def merges_file():
    o = ["<?xml version='1.0' encoding='UTF-8'?>",
         '<!-- Horizons module, batch MF (round 16 "Sunward"): gives Open a Mass Quarry to three live work units. Sparse '
         'merge entries: Type, Builds (the lists are united by CvUnitInfo::copyNonDefaults) and FormationType restated '
         'as FORMATION_TYPE_DEFAULT (the live value of all three; a sparse merge loses it otherwise - PRIMER 4.0, '
         'tools/rehome_model.py LOST). None of the three has CivilizationNames, ExtraHoverText or combat modifiers '
         '(_work/live_mf.py units). Do not add other tags: a restated tag replaces the live value. Generated by '
         '_work/gen_mf.py - do not edit. -->',
         '<Civ4UnitInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4UnitSchema.xml">', '\t<UnitInfos>']
    for u in UNIT_MERGES:
        a = o.append
        a('\t\t<UnitInfo>')
        a(X(3, '<Type>%s</Type>' % u))
        a(X(3, '<Builds>'))
        for b in MERGE_BUILDS:
            a(X(4, '<BuildType>%s</BuildType>' % b))
        a(X(3, '</Builds>'))
        a(X(3, '<FormationType>FORMATION_TYPE_DEFAULT</FormationType>'))
        a('\t\t</UnitInfo>')
    o += ['\t</UnitInfos>', '</Civ4UnitInfos>']
    return '\n'.join(o) + '\n'


def concept_file():
    t = CONCEPT['type']
    return ('<?xml version="1.0"?>\n'
            '<!-- Horizons module, batch MF (round 16 "Sunward"): the Civilopedia page of the swarm around the Sun. '
            'Generated by _work/gen_mf.py - do not edit by hand. -->\n'
            '<Civ4NewConceptInfos xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
            'xsi:noNamespaceSchemaLocation="..\\..\\Xml\\Schema\\Caveman2Cosmos.xsd">\n'
            '\t<NewConceptInfos>\n\t\t<NewConceptInfo>\n'
            '\t\t\t<Type>%s</Type>\n\t\t\t<Description>TXT_KEY_%s</Description>\n'
            '\t\t\t<Civilopedia>TXT_KEY_%s_PEDIA</Civilopedia>\n'
            '\t\t</NewConceptInfo>\n\t</NewConceptInfos>\n</Civ4NewConceptInfos>\n' % (t, t, t))


def hint_key(i):
    return 'TXT_KEY_HZ_SW_HINT_%d' % (i + 1)


def hints_file():
    o = ['<?xml version="1.0"?>',
         '<!-- Horizons module, batch MF (round 16 "Sunward"): loading-screen hints. Generated by _work/gen_mf.py - do not '
         'edit by hand. -->',
         '<Civ4Hints xmlns="x-schema:../../XML/Schema/C2C_CIV4GameInfoSchema.xml">', '\t<HintInfos>']
    for i in range(len(HINTS)):
        o += ['\t\t<HintInfo>', '\t\t\t<Description>%s</Description>' % hint_key(i), '\t\t</HintInfo>']
    o += ['\t</HintInfos>', '</Civ4Hints>']
    return '\n'.join(o) + '\n'


def text_entries():
    out = []
    t = UNIT['final']
    out += [('TXT_KEY_%s' % t, UNIT['name']), ('TXT_KEY_%s_PEDIA' % t, UNIT['pedia']), ('TXT_KEY_%s_HELP' % t, UNIT['help'])]
    for b in BUILDS:
        out += [('TXT_KEY_%s' % b['type'], b['name']), ('TXT_KEY_%s_HELP' % b['type'], b['help'])]
    for p in PLACEHOLDERS:
        out.append(('TXT_KEY_%s' % p['type'], p['name']))
    for f in FEATURES:
        out.append(('TXT_KEY_%s' % ftype(f), f['title']))
    for k in ('BERTH', 'FILMS', 'VEIL', 'CUT'):
        out.append(('TXT_KEY_FEATURE_HZ_SW_%s_PEDIA' % k, PEDIA[k]))
    out += [('TXT_KEY_%s' % CONCEPT['type'], CONCEPT['title']), ('TXT_KEY_%s_PEDIA' % CONCEPT['type'], CONCEPT['pedia'])]
    for i, h in enumerate(HINTS):
        out.append((hint_key(i), h))
    return out


def text_file():
    o = ["<?xml version='1.0' encoding='UTF-8'?>",
         '<!-- Horizons module, batch MF (round 16 "Sunward"): texts of the collector fields and the mass quarries. '
         'Generated by _work/gen_mf.py - do not edit by hand. -->',
         '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
         'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, v in text_entries():
        for ch in '&<>%':
            if ch in v:
                raise SystemExit('%s: character %r is not allowed in a text' % (k, ch))
        o += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % v, '\t</TEXT>']
    o.append('</Civ4GameText>')
    return '\n'.join(o) + '\n'


def art_file():
    o = ['id\tkind\tsubject\tbrief']
    if OWN_UNIT_ART:
        o.append('%s\ticon\t%s (unit)\t%s' % ('hz_sw_collector_cohort', UNIT['name'], UNIT['icon_brief']))
    for k in ('BERTH', 'FIELD', 'VEIL', 'QUARRY'):
        i, subj, brief = BUTTONS[k]
        o.append('%s\ticon\t%s\t%s' % (i, subj, brief))
    return '\n'.join(o) + '\n'


def write(path, text):
    d = os.path.dirname(path)
    if not os.path.isdir(d):
        os.makedirs(d)
    text.encode('ascii')
    io.open(path, 'w', encoding='ascii', newline='\n').write(text)


MOD_DIR = os.path.join(MF, 'Modules', 'Horizons')
OUT = {
    os.path.join(MOD_DIR, 'Horizons_MF_CIV4UnitInfos.xml'): unit_file,
    os.path.join(MOD_DIR, 'Horizons_MF_CIV4BuildInfos.xml'): builds_file,
    os.path.join(MOD_DIR, 'Horizons_MF_CIV4ImprovementInfos.xml'): improvements_file,
    os.path.join(MOD_DIR, 'Horizons_MF_CIV4FeatureInfos.xml'): features_file,
    os.path.join(MOD_DIR, 'Horizons_MF_CIV4ArtDefines_Feature.xml'): artdefines_file,
    os.path.join(MOD_DIR, 'zDepend_Horizons_MF_CIV4UnitInfos.xml'): merges_file,
    os.path.join(MOD_DIR, 'Horizons_MF_CIV4NewConceptInfos.xml'): concept_file,
    os.path.join(MOD_DIR, 'Horizons_MF_CIV4Hints.xml'): hints_file,
    os.path.join(MF, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_MF_CIV4GameText.xml'): text_file,
    os.path.join(MF, 'art_MF.tsv'): art_file,
    os.path.join(HERE, 'art_MF.tsv'): art_file,
}
UNIT_ART_PATH = os.path.join(MOD_DIR, 'Horizons_MF_CIV4ArtDefines_Unit.xml')
if OWN_UNIT_ART:
    OUT[UNIT_ART_PATH] = unit_art_file
# patch 16.1 copy (r16-py): ONLY the GameText file is written; its one changed key is TXT_KEY_CONCEPT_HZ_SW_SWARM_PEDIA
OUT = {os.path.join(MF, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_MF_CIV4GameText.xml'): text_file}

# =====================================================================================================================
# --check
# =====================================================================================================================
def check():
    problems, notes = [], []
    own = set([UNIT['final']] + [b['type'] for b in BUILDS] + [p['type'] for p in PLACEHOLDERS] +
              [ftype(f) for f in FEATURES] + UNIT_MERGES + [CONCEPT['type']])
    plan = [d for d in read_tsv(os.path.join(PLAN, 'items_r16.tsv')) if d['batch'] == B]
    for d in plan:
        if d['type'] not in own:
            problems.append('plan row missing: %s' % d['type'])
    for t in sorted(own - set(d['type'] for d in plan)):
        problems.append('Type not in the plan: %s' % t)
    # plan model files: every piece of models_r16.tsv used, varieties as planned
    pieces = set()
    for f in FEATURES:
        pieces |= set(f['pieces'])
    for d in read_tsv(os.path.join(PLAN, 'models_r16.tsv')):
        p = d['piece']
        if p.startswith('(optional)'):
            continue
        m = re.match(r'^(hz_sw_\w+?_[ov])(\d)\.\.[ov](\d)$', p)
        names = ['%s%d' % (m.group(1), i) for i in range(int(m.group(2)), int(m.group(3)) + 1)] if m else [p]
        if len(names) != int(d['files']):
            problems.append('models_r16.tsv row %s: %d names for %s files' % (p, len(names), d['files']))
        for n in names:
            if n not in pieces:
                problems.append('model file of the plan not used: %s' % n)
    staged = 0
    for f in FEATURES:
        for piece in f['pieces']:
            if os.path.isfile(os.path.join(MF, 'Assets', *model_path(piece).split('/'))):
                staged += 1
    notes.append('model folder %s: %d of %d model files staged by r16-look' % (model_folder(), staged, len(pieces)))
    seen = set()
    for k, v in text_entries():
        if k in seen:
            problems.append('text key twice: %s' % k)
        seen.add(k)
        for ch in '&<>%':
            if ch in v:
                problems.append('%s: forbidden character %r' % (k, ch))
        if ':' in v and not (k.endswith('_PEDIA') or k.endswith('_HELP') or 'HINT' in k):
            problems.append('%s: a name with a colon' % k)
        if k.endswith('_PEDIA') and 'CONCEPT' not in k:
            n = len(v.split())
            if n < 60 or n > 130:
                problems.append('%s: %d words (60-130)' % (k, n))
    for path, fn in OUT.items():
        try:
            fn().encode('ascii')
        except UnicodeEncodeError as e:
            problems.append('non-ASCII in %s: %s' % (path, e))
    for n in notes:
        print('NOTE', n)
    for p in problems:
        print('PROBLEM', p)
    print('gen_mf --check: %d Types, %d text keys, %d problems' % (len(own), len(text_entries()), len(problems)))
    return not problems


def main():
    if not OWN_UNIT_ART and os.path.isfile(UNIT_ART_PATH):
        os.remove(UNIT_ART_PATH)        # a file of this generator from the OWN_UNIT_ART = True setting
    for path, fn in OUT.items():
        write(path, fn())
    print('gen_mf: 1 unit, %d builds, %d placeholders, %d features (%d varieties), %d unit merges, 1 concept, %d hints, '
          '%d text keys; model folder %s' % (len(BUILDS), len(PLACEHOLDERS), len(FEATURES),
                                             sum(len(f['pieces']) for f in FEATURES), len(UNIT_MERGES), len(HINTS),
                                             len(text_entries()), model_folder()))
    if '--check' in sys.argv:
        if not check():
            sys.exit(1)


if __name__ == '__main__':
    main()
