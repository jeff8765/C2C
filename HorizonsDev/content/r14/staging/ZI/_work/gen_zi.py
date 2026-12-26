# -*- coding: ascii -*-
"""Generator of batch ZI (round 14 "Cavalcade", Part II infill F1): 16 ordinary buildings on thin live pack
technologies of the Classical and Medieval eras (columns 40-60).

    python gen_zi.py

ONE table (below) holds every name, number and text. It writes
  Modules\\Horizons\\Horizons_ZI_CIV4BuildingInfos.xml, XML\\GameText\\Modules\\Horizons\\Horizons_ZI_CIV4GameText.xml,
  _work\\art_ZI.tsv
Prices come from content\\r14\\tools\\cost_r14.py (house rule, cost_col of the live technology) at every run.
Edit here and re-run; never hand-edit the generated files. notes_ZI.md is by hand (sources, neighbours, doubts).
"""
import os, sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from emit_infill import *  # noqa: F401,F403  (helpers only)
import emit_infill as X

BATCH, PLAN_CODE = 'ZI', 'F1'
ROOT = os.path.dirname(HERE)
SPEC = []
# reviewer r14-rev-f, 2026-12-05: three plan rows duplicated a live building of the same technology (see
# review_ZI.md); their entries are removed below and their name claims released
DROPPED = {
    'Bronze Mirror Foundry': 'duplicates the live Mirror Maker\'s Workshop (same tech Catoptrics, the same bronze '
                             'mirrors, Bronze Wares gate, gold and culture)',
    'Wakala': 'duplicates the live Funduq (same tech Merchant Inns; wikala is the Egyptian name of the same urban '
              'caravanserai, Warehouse gate, trade and gold)',
    'Fabri Hall': 'duplicates the live Collegium Schola (same tech Collegia, the hall of a Roman craft association, '
                  'production, gold, crime); its fire role is the core Fire Brigade\'s',
}


def B(**k):
    k.setdefault('cats', EARTH)
    k.setdefault('sizes', (1, 1, 1, 1))
    k.setdefault('gates', [])
    k.setdefault('props', [])
    SPEC.append(k)


MARKET_LINE = ['BUILDING_MARKET', 'BUILDING_SUPERMARKET', 'BUILDING_HYPERMARKET']
WAREHOUSE_LINE = ['BUILDING_WAREHOUSE', 'BUILDING_MODERN_WAREHOUSE']
SHIPYARD_LINE = ['BUILDING_SHIPYARD', 'BUILDING_DRYDOCK', 'BUILDING_NAVAL_YARD']

# ====================================================================================== THE TABLE
# ------------------------------------------------------------------ Star Catalogues (Classical, column 40)
B(key='HZ_ARMILLARY_WORKSHOP', name='Armillary Workshop', tech='TECH_HZ_STAR_CATALOGUES', adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 2),
  gates=[('PrereqBonuses', bonuses(['BONUS_BRONZE_WARES', 'BONUS_BRASS_WARES']))],
  eff=[('CommerceChanges', commerce(0, 2, 1))],
  props=[('EDUCATION', 2)], flav=[('SCIENCE', 4), ('CULTURE', 1)],
  summary='+2 research, +1 culture, education 2; needs Bronze Wares or Brass Wares',
  pedia="An armillary sphere is a model of the sky built of rings. Each ring stands for one of the circles that "
        "astronomers drew on the heavens: the celestial equator, the ecliptic along which the Sun moves, the "
        "meridian and the horizon, with a small globe of the Earth at the centre. Set to match the sky, the rings "
        "let an observer read the place of a star or of the Sun in degrees. The instrument was invented separately "
        "in China, perhaps as early as the fourth century BC, when the astronomers Shi Shen and Gan De are said to "
        "have used a simple single ring, and in Greece in the third century BC; it was later made in the Islamic "
        "world and in medieval Europe. An armillary workshop cast, graduated and fitted the metal rings, and its "
        "makers had to be both metalworkers and astronomers.",
  strategy="Making ringed models of the sky adds research and a little culture to a city with bronze or brass "
           "wares.",
  icon='A bronze armillary sphere of interlocking rings around a tiny globe, standing on a carved wooden stand. '
       'Bronze gold, dark wood and night blue.')

# ------------------------------------------------------------------ Historiography (Classical, column 40)
B(key='HZ_BUREAU_OF_HISTORIOGRAPHY', name='Bureau of Historiography', tech='TECH_HZ_HISTORIOGRAPHY',
  adv='ADVISOR_CULTURE',
  eff=[('CommerceChanges', commerce(-1, 0, 3))], gp=('UNIT_ARTIST', 1),
  props=[('EDUCATION', 2)], flav=[('CULTURE', 4), ('SCIENCE', 1)],
  summary='+3 culture, -1 gold (a state office), Great Artist points, education 2',
  pedia="The official histories of China were written by the state. From the Tang dynasty on, each dynasty set up "
        "an official office to write the history of the dynasty before it from the court's own records, partly to "
        "show its own link to the earliest times. Under Emperor Taizong of Tang a committee of twenty-one led by "
        "the chancellor Fang Xuanling compiled the Book of Jin between 646 and 648, part of a project to fill the "
        "gaps in the record, and the emperor wrote some of its essays himself. The historian Liu Zhiji, who worked "
        "on such compilations at court from 699, resigned in 708 and wrote the Shitong, called the first "
        "comprehensive work of historical criticism in any language. The official histories, later gathered as the "
        "Twenty-Four Histories, run from legend to the Ming dynasty.",
  strategy="A state office that writes the history of earlier reigns adds culture and Great Artists at a small "
           "cost in gold.",
  icon='A low wooden desk piled with tied bamboo slips and scrolls, a brush resting on an ink stone. Bamboo yellow, '
       'black ink and vermilion.')

# ------------------------------------------------------------------ Court Ceremonial (Medieval, column 45)
B(key='HZ_ROBING_ROOM', name='Robing Room', tech='TECH_HZ_COURT_CEREMONIAL', adv='ADVISOR_CULTURE',
  gates=[('PrereqInCityBuildings', blist(['BUILDING_PALACE']))],
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(0, 0, 3))],
  props=[('TOURISM', 1)], flav=[('CULTURE', 4), ('GROWTH', 1)],
  summary='+1 happiness, +3 culture, tourism 1; needs the Palace in the city',
  pedia="A ruler who appears in state must first be dressed for it, and some palaces keep a room for the "
        "purpose. The best known is the Robing Room of the Palace of Westminster in London, at "
        "the south end of the palace, where the Sovereign prepares for the State Opening of Parliament by putting "
        "on the official robes and the Imperial State Crown. Its theme is the legend of King Arthur, which many Victorians saw as the source of their "
        "nation, and five frescoes painted by William Dyce between 1848 and 1864 cover its walls. After the House "
        "of Commons was destroyed in the Blitz in 1941, the Lords sat in the Robing Room while the Commons used "
        "their chamber.",
  strategy="A dressing chamber for the ceremonies of state adds culture and happiness to the capital; it can only be "
           "built in the city with the Palace.",
  icon='A tall carved oak chair beside a stand holding a crimson ermine-trimmed robe and a jewelled crown. '
       'Crimson, gold and dark oak.')

# ------------------------------------------------------------------ Automata (Medieval, column 45)
B(key='HZ_CLEPSYDRA_TOWER', name='Clepsydra Tower', tech='TECH_HZ_AUTOMATA', adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 2),
  gates=[('PrereqOrBuildings', blist(MARKET_LINE))],
  eff=[('CommerceChanges', commerce(2, 1))],
  props=[('EDUCATION', 1)], flav=[('GOLD', 3), ('SCIENCE', 2)],
  # reviewer: a water clock, so it retires as the live water clocks do (Waterclock, Water Master's Clock)
  obs=('TECH_MANAGEMENT', 'BUILDING_TOWNCLOCK', ['BUILDING_TOWNCLOCK']),
  summary='+2 gold, +1 research, education 1; needs a Market (or its successors); gives way to the Townclock',
  pedia="A clepsydra, a water thief, measures time by the steady flow of water. Ctesibius of Alexandria, an "
        "inventor of the third century BC, improved it by regulating the flow, and for more than 1,800 years, until "
        "Christiaan Huygens built the pendulum clock in 1656, the water clock was the most accurate clock there "
        "was. The Tower of the Winds in Athens, an octagonal tower of Pentelic marble in the Roman Agora completed "
        "by about 50 BC and designed by Andronicus of Cyrrhus, is the only clock tower of classical antiquity to "
        "survive. It housed a large water clock fed with water coming down from the Acropolis, carried sundials on "
        "its outer faces and a wind vane on its roof, and reliefs of the eight winds ran round its top.",
  strategy="A public water clock by the market adds gold and a little research to a city with a Market.",
  icon='A slender octagonal marble tower with a bronze wind vane on top and water trickling from a spout at its '
       'base. White marble, bronze and blue water.')

# ------------------------------------------------------------------ Collegia (Medieval, column 45)
# HZ_FABRI_HALL dropped by the reviewer (DROPPED above, review_ZI.md)

# ------------------------------------------------------------------ Catoptrics (Medieval, column 45)
# HZ_BRONZE_MIRROR_FOUNDRY dropped by the reviewer (DROPPED above, review_ZI.md)

# ------------------------------------------------------------------ Catacomb Burial (Medieval, column 46)
B(key='HZ_FOSSORS_LODGE', name="Fossors' Lodge", tech='TECH_HZ_CATACOMB_BURIAL', adv='ADVISOR_GROWTH',
  eff=[('iHealth', 1), ('CommerceChanges', commerce(0, 0, 1))],
  props=[('DISEASE', -3)], flav=[('GROWTH', 3), ('CULTURE', 1)],
  summary='+1 health, +1 culture, disease -3',
  pedia="Fossor, from the Latin fodere, to dig, is the name given to the diggers of the Roman catacombs. From the "
        "second century on, long galleries were cut into the tufa, a volcanic rock soft to dig that hardens in the "
        "air, and the dead were laid in niches called loculi in the walls; when space ran short, graves were dug in "
        "the floors. Some catacombs went down in four levels more than twenty metres deep, and those of "
        "Domitilla run for about seventeen kilometres. Unlike the despised undertakers of pagan Rome, the Christian "
        "fossors were early counted among the lower clergy: Optatus of Milevis, describing the house where the "
        "Christians of Cirta met in 303, lists the clergy from the bishop down and then the fossors Januarius, "
        "Heraclius and Fructuosus.",
  strategy="The guild that digs and keeps the burial galleries adds health and a little culture and helps keep "
           "disease down.",
  icon='A narrow underground gallery cut in brown rock, rows of wall niches and an oil lamp on a ledge. Brown tufa, '
       'lamp yellow and shadow black.')

# ------------------------------------------------------------------ Merchant Inns (Medieval, column 52)
# HZ_WAKALA dropped by the reviewer (DROPPED above, review_ZI.md)

# ------------------------------------------------------------------ Monasticism (Medieval, column 52)
B(key='HZ_MONASTIC_GRANGE', name='Monastic Grange', tech='TECH_HZ_MONASTICISM', adv='ADVISOR_GROWTH',
  eff=[('YieldChanges', yields(0, 2)), ('iFoodKept', 5)],
  flav=[('GROWTH', 3), ('PRODUCTION', 2)],
  summary='+2 production, keeps 5 percent of food on growth',
  pedia="A monastic grange was an outlying estate of a monastery, held outside the manorial system. The "
        "Cistercians founded the first, and other orders followed; a rich house might own many, some beside the "
        "abbey and others far away wherever it held land. Most were farms that fed the community, centred on a "
        "farmyard and outbuildings and perhaps a mill or a tithe barn, but there were also sheep runs, cattle "
        "ranges, horse studs, fisheries and industrial granges that helped to build up medieval iron working. "
        "Some granges were worked by the lay brothers of the order, the conversi, who handled the temporal business "
        "of the abbey and did not sing in choir; others by paid labourers.",
  strategy="An outlying farm with its barn and mill adds production and lets the city keep some food when it "
           "grows.",
  icon='A stone tithe barn with a steep thatched roof beside a small mill wheel and a sheaf of wheat. Grey stone, '
       'straw gold and green.')

# ------------------------------------------------------------------ Dikes and Sluices (Medieval, column 52)
B(key='HZ_DIKE_REEVES_COURT', name="Dike Reeve's Court", tech='TECH_HZ_DIKES_AND_SLUICES', adv='ADVISOR_GROWTH',
  gates=[('bFreshWater', 1)],
  eff=[('iHealth', 1), ('CommerceChanges', commerce(-1))],
  props=[('HZ_PREPAREDNESS', 4), ('CRIME', -2)], flav=[('GROWTH', 3)],
  summary='+1 health, -1 gold (dike tax), preparedness 4, crime -2; needs fresh water',
  # reviewer: the text no longer retells the live national Water Board (same tech: 1255, William II, oldest
  # democratic institutions); it is now the local board of one polder or dike
  pedia="Low land behind dikes stays dry only if someone keeps the dikes. In the Netherlands they were built and "
        "maintained by the people who benefited from them, mostly farmers and landowners, and from the twelfth "
        "century these people formed local water councils, often for a single polder or a single dike. Every "
        "farmer was given his own stretch of dike to keep, and the board's officers came to review the work; the "
        "old rule was 'Whom the water harms stops the water'. The councils were chaired at first by the local "
        "nobility and could make their own bylaws, and by the seventeenth century many of them levied their own "
        "taxes and administered justice.",
  strategy="A board that inspects the dikes and taxes the landowners for them adds health and readiness against "
           "floods; it needs fresh water.",
  icon='A brick court house with stepped gables standing on top of a grassy dike, water on one side and a field '
       'on the other. Brick red, grass green and grey water.')

B(key='HZ_SLUICE_HOUSE', name='Sluice House', tech='TECH_HZ_DIKES_AND_SLUICES', adv='ADVISOR_GROWTH',
  gates=[('bRiver', 1), ('PrereqInCityBuildings', blist(['BUILDING_HZ_DIKE_REEVES_COURT']))],
  eff=[('RiverPlotYieldChanges', yields(1))],
  flav=[('GROWTH', 4)],
  summary='+1 food on river tiles; needs a river and a Dike Reeve\'s Court',
  pedia="A sluice is a water channel shut by a gate. The word comes through Old French escluse from the Late "
        "Latin exclusa, short for aqua exclusa, the water shut out. In a polder, land lying lower than the water "
        "around it, the surplus water is pumped out or let out by opening the sluices at low tide and closing them "
        "again before the water rises. A sluice house sheltered the gate and its gear where a polder's drains met "
        "the river or the sea. Sluices also sent water to mills and, on steep hillsides, carried "
        "logs down to the valley.",
  strategy="Letting the polders drain at low water adds food to river tiles; build it in a river city that keeps "
           "a Dike Reeve's Court.",
  icon='A small brick gatehouse straddling a channel, a heavy wooden sluice gate raised on chains above rushing '
       'water. Brick red, dark timber and white foam.')

# ------------------------------------------------------------------ Arsenal Production (Renaissance, column 57)
B(key='HZ_COVERED_SLIPWAY', name='Covered Slipway', tech='TECH_HZ_ARSENAL_PRODUCTION', adv='ADVISOR_MILITARY',
  sizes=(1, 1, 1, 2),
  # reviewer: the live State Arsenal on the same tech has the same gate, the same sea-production line and the same
  # flammability; the slipway is made its add-on, and the text no longer retells the core Venetian Arsenal wonder
  gates=[('bWater', 1), ('PrereqInCityBuildings', blist(['BUILDING_HZ_STATE_ARSENAL']))],
  eff=[('YieldChanges', yields(0, 1)), ('DomainProductionModifiers', domain_prod([('DOMAIN_SEA', 15)]))],
  once=[('FLAMMABILITY', 5)], flav=[('MILITARY', 3), ('PRODUCTION', 2)],
  summary='+1 production, +15 percent naval unit production, flammability 5 (once); coastal, needs a State '
          'Arsenal',
  pedia="Ships were built on slipways, ramps running down into the water, and a greased hull slid off the slip at "
        "its launch. A wooden hull could stand on the slip for a long time, and rain and sun could rot its timbers "
        "before it ever floated, so the great naval dockyards began to roof their slips. At Chatham on the Medway "
        "two slips were given wooden covers in 1817, and from 1838 to 1855 the dockyard built a row of covered "
        "slips under great timber and then metal roofs. No. 7 Slip, whose roof of 1852 is one of the earliest "
        "modern metal trussed roofs, was used for building ships until 1966; the first submarine built in a royal "
        "dockyard was launched from it in 1908.",
  strategy="A roofed building slip lets a coastal city with a State Arsenal build its warships faster.",
  icon='A long timber shed with a pitched tile roof open at the water end, the ribs of a galley hull inside. '
       'Weathered wood, terracotta and lagoon green.')

# ------------------------------------------------------------------ Quarantine (Renaissance, column 57)
B(key='HZ_PEST_HOUSE', name='Pest House', tech='TECH_HZ_QUARANTINE', adv='ADVISOR_GROWTH',
  eff=[('iHealth', 1), ('CommerceChanges', commerce(-1))],
  props=[('DISEASE', -8)], flav=[('GROWTH', 3)],
  # reviewer: retires as the live Lazaretto on the same tech does; the Doctor's Office (col 53) is NOT a
  # replacement here, or the house could not be built in most cities when its tech arrives
  obs=('TECH_ELIXIRS_AND_TONICS', 'BUILDING_DOCTORS_OFFICE',
       ['BUILDING_SURGEONS_OFFICE', 'BUILDING_MEDICAL_CLINIC', 'BUILDING_HEALTHCARE_MEGACOMPLEX']),
  summary='+1 health, -1 gold, disease -8; gives way to the Doctor\'s Office',
  pedia="A pest house, plague house or fever shed was a building for people sick with a contagious disease such "
        "as smallpox, typhus, cholera or tuberculosis, set apart from the town and often used for forced "
        "quarantine. Many towns had one or more, usually with a burial ground or a pit nearby, and names such as "
        "Pesthouse Common in Richmond near London still recall them. In 1847 Irish emigrants fleeing the famine arrived in Canada sick with typhus; at Windmill Point in "
        "Montreal fever sheds 150 feet long grew from three to twenty-two, guarded by troops, and between 3,500 "
        "and 6,000 people died in them.",
  strategy="A house outside the walls for the sick cuts disease and adds health, at a small cost in gold.",
  icon='A plain whitewashed house standing alone in a field behind a low fence, a red cross painted on its shut '
       'door. White, dull red and pale green.')

# ------------------------------------------------------------------ Coronation Rites (Renaissance, column 57)
B(key='HZ_REGALIA_TREASURY', name='Regalia Treasury', tech='TECH_HZ_CORONATION_RITES', adv='ADVISOR_CULTURE',
  gates=[('PrereqInCityBuildings', blist(['BUILDING_PALACE']))],
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(1, 0, 2))],
  props=[('TOURISM', 2)], flav=[('CULTURE', 3), ('GOLD', 2)],
  summary='+1 happiness, +1 gold, +2 culture, tourism 2; needs the Palace in the city',
  # reviewer: the English regalia in the Tower are the live Crown Jewels wonder's subject; text now Nuremberg / Vienna
  pedia="Crowns, sceptres, orbs and swords of state were kept under guard between coronations, in treasuries meant "
        "also to show the power and reach of the dynasty that owned them. The Holy Roman Empire kept its Imperial "
        "Regalia, the crown, sceptre and sword, at Nuremberg from 1424 until about 1800, when they were taken to "
        "Vienna to save them from the advancing French. There they joined the treasury of the Habsburgs, a "
        "collection set up from 1556 by the scholar Jacopo Strada for Ferdinand I, which also holds the crown of "
        "Rudolf II, made the Imperial Crown of Austria in 1804, the sceptre and orb of Bohemia and a narwhal tusk "
        "once thought to be the horn of a unicorn.",
  strategy="A guarded vault for the crown and sceptre adds culture, a little gold and happiness to the capital; "
           "it can only be built in the city with the Palace.",
  icon='A heavy iron-bound vault door standing open on a velvet cushion with a jewelled crown and sceptre. Iron '
       'black, purple velvet and gold.')

# ------------------------------------------------------------------ Flash Locks (Renaissance, column 59)
B(key='HZ_WEIR_KEEPERS_HOUSE', name="Weir Keeper's House", tech='TECH_HZ_FLASH_LOCKS', adv='ADVISOR_ECONOMY',
  gates=[('bRiver', 1)],
  eff=[('YieldChanges', yields(0, 1)), ('CommerceChanges', commerce(1)), ('iTradeRouteModifier', 10)],
  flav=[('GOLD', 3), ('PRODUCTION', 1)],
  summary='+1 production, +1 gold, +10 percent trade route yield; needs a river',
  pedia="A flash lock was a single gate in a river weir. On the Thames, where such locks are recorded from at "
        "least 1295, the gate was a row of boards called paddles held against the current by upright timbers. To "
        "let a boat downstream the paddles were pulled out and a flash of water carried it through; boats going "
        "upstream were winched or hauled against the stream. Flash locks are documented in China since at least "
        "the first century BC. Many were built into weirs that held back water to drive a mill, and since it "
        "could take a day or more for the level to recover after a boat had passed, millers disliked them. Pulling "
        "the paddles at the right moment and steering a boat through the flash took considerable skill.",
  strategy="A keeper who lets boats through the weir adds trade and a little production to a river city.",
  icon='A small timber cottage on a river weir, a row of wooden paddles in the gap and a barge waiting above. '
       'Brown timber, river blue and moss green.')

# ------------------------------------------------------------------ Windmill Drainage (Renaissance, column 60)
B(key='HZ_POLDER_MILL', name='Polder Mill', tech='TECH_HZ_WINDMILL_DRAINAGE', adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 2),
  eff=[('iHealth', 1), ('TerrainYieldChanges', terrain_yields([('TERRAIN_MARSH', (1, 1))]))],
  flav=[('GROWTH', 3), ('PRODUCTION', 1)],
  summary='+1 health, +1 food and +1 production on marsh tiles',
  pedia="A drainage mill is a windmill that pumps water instead of grinding corn. From the late Middle Ages such "
        "mills were used across the Netherlands and in East Anglia to drain land for farming and building, lifting "
        "water from the ditches of a polder into higher canals. Simon Stevin, who received a patent for his "
        "improvements in 1586, made them about three times as efficient. Along the Old Rhine such mills were "
        "set up from 1408, the first at Zoeterwoude, and at Kinderdijk in the Alblasserwaard nineteen mills built in 1738 and "
        "1740 still stand on the dikes; they have been a World Heritage Site since 1997.",
  strategy="A wind-driven pump makes marshland farmable and the city healthier.",
  icon='A tall thatched windmill with four great sails standing on a dike above a straight drainage ditch. Thatch '
       'brown, white sails and green polder.')


# ====================================================================================== WRITE
def main():
    X.write_all(sys.modules[__name__])
    X.report(sys.modules[__name__])


if __name__ == '__main__':
    sys.modules.setdefault('gen_zi', sys.modules[__name__])
    main()
