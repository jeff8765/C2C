"""Generator of batch ZK (round 14 "Cavalcade", Part II infill F3): 15 ordinary buildings on thin live pack
technologies of the late Industrial era (columns 86-95).

    python gen_zk.py

ONE table (below) holds every name, number and text. It writes
  Modules\\Horizons\\Horizons_ZK_CIV4BuildingInfos.xml, XML\\GameText\\Modules\\Horizons\\Horizons_ZK_CIV4GameText.xml,
  _work\\art_ZK.tsv
Prices come from content\\r14\\tools\\cost_r14.py (house rule, cost_col of the live technology) at every run.
Edit here and re-run; never hand-edit the generated files. notes_ZK.md is by hand (sources, neighbours, doubts).
"""
import os, sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from emit_infill import *  # noqa: F401,F403  (helpers only)
import emit_infill as X

BATCH, PLAN_CODE = 'ZK', 'F3'
ROOT = os.path.dirname(HERE)
SPEC = []


def B(**k):
    k.setdefault('cats', EARTH)
    k.setdefault('sizes', (1, 1, 1, 1))
    k.setdefault('gates', [])
    k.setdefault('props', [])
    SPEC.append(k)


# ------------------------------------------------------------------ X-Rays (column 86)
B(key='HZ_XRAY_TUBE_WORKS', name='X-Ray Tube Works', tech='TECH_HZ_XRAYS', adv='ADVISOR_GROWTH',
  gates=[('Bonus', 'BONUS_GLASSWARE'), ('bPrereqPower', 1)],
  eff=[('iHealth', 1), ('YieldChanges', yields(0, 2)), ('CommerceChanges', commerce(1))],
  props=[('AIR_POLLUTION', 1)], flav=[('PRODUCTION', 2), ('GROWTH', 2)],
  summary='+2 production, +1 health, +1 gold, air pollution 1; needs Glassware and power',
  pedia="On 8 November 1895 the German physicist Wilhelm Conrad Roentgen discovered X-rays with an experimental "
        "Crookes tube, a glass bulb that held a little air and made its electrons by ionising it. Such cold-cathode "
        "tubes, blown and evacuated by hand, were used until the 1920s. In 1913 William Coolidge improved them: in "
        "his hot-cathode tube a tungsten filament is heated until it gives off electrons, which are driven onto the "
        "anode in a near-perfect vacuum, so that the beam could at last be controlled. The controllable source of "
        "X-rays created the field of radiography, the imaging of partly opaque objects with penetrating radiation, "
        "and the works that made the tubes had to master glass, vacuum and high voltage together.",
  strategy="A works making X-ray tubes from glass adds production and a little health and gold, in a city with "
           "Glassware and power.",
  icon='A clear glass X-ray tube with a round bulb and two metal electrodes, a faint green glow inside. Glass, '
       'copper and pale green.')

# ------------------------------------------------------------------ Alternating Current (column 86)
B(key='HZ_TRANSFORMER_WORKS', name='Transformer Works', tech='TECH_HZ_ALTERNATING_CURRENT', adv='ADVISOR_ECONOMY',
  # reviewer: power added - the live Substation of the same tech gives its +5 percent only to powered cities
  gates=[('PrereqInCityBuildings', blist(['BUILDING_FACTORY'])), ('bPrereqPower', 1)],
  eff=[('YieldModifiers', yields(0, 5)), ('CommerceChanges', commerce(1))],
  once=[('FLAMMABILITY', 2)], flav=[('PRODUCTION', 3), ('GOLD', 1)],
  summary='+5 percent production, +1 gold, flammability 2 (once); needs a Factory and power',
  pedia="A transformer changes the voltage of alternating current, stepping it up for transmission and down again "
        "for use. In 1882 Lucien Gaulard and John Dixon Gibbs showed a 'secondary generator' with an open iron core "
        "in London, and in 1884 it was adopted at Turin for electric lighting. In the autumn of 1884 three engineers of "
        "the Ganz Works in Budapest, Karoly Zipernowsky, Otto Blathy and Miksa Deri, found that open cores could not "
        "hold the voltage steady; Blathy proposed closed cores, Zipernowsky parallel connection and Deri ran the tests; the Ganz factory had delivered the world's first five "
        "high-efficiency AC transformers that same autumn, the first shipped on 16 September 1884. Since the first "
        "constant-potential transformer of 1885, transformers have been essential for sending, sharing and using "
        "alternating current power.",
  strategy="A factory winding transformers lets the city's power reach every machine: more production and some "
           "gold, in a powered city with a Factory.",
  icon='A squat grey transformer with ribbed cooling fins and three white porcelain insulators on top. Steel grey, '
       'white and copper.')

# ------------------------------------------------------------------ Ship Canals (column 86)
B(key='HZ_CANAL_PILOT_STATION', name='Canal Pilot Station', tech='TECH_HZ_SHIP_CANALS', adv='ADVISOR_ECONOMY',
  gates=[('bWater', 1)],
  eff=[('CommerceChanges', commerce(3)), ('DomainFreeExperiences', domain_xp([('DOMAIN_SEA', 2)]))],
  flav=[('GOLD', 3), ('MILITARY', 1)],
  summary='+3 gold, +2 experience for ships built here; coastal',
  pedia="A maritime pilot boards a ship and joins her crew for a while to guide her safely through waters he knows: "
        "the tides, swells, currents, depths and shoals that a chart may not show. The work goes back to ancient "
        "Greece and Rome, when local fishermen were hired as harbour pilots, and pilots still meet incoming ships in "
        "fast pilot boats. A ship canal needs them most, for its channel is narrow, its banks are close and a "
        "large ship has little room to turn or stop. On the busiest canals larger ships must take on pilots and "
        "special canal helmsmen, who know every bend and bridge of the cut, and the canal's station sends them out "
        "in turn as ships arrive at either end. In the Panama Canal the pilot alone has full charge of the ship.",
  strategy="A station of canal pilots brings in fees and trains better crews for the ships built here.",
  icon='A small white pilot boat with a red-and-white flag alongside a tall ship on a straight canal. White, red '
       'and canal green.')

B(key='HZ_SWING_BRIDGE', name='Swing Bridge', tech='TECH_HZ_SHIP_CANALS', adv='ADVISOR_ECONOMY',
  gates=[('bWater', 1)],
  eff=[('iTradeRoutes', 1), ('YieldChanges', yields(0, 1))],
  flav=[('GOLD', 2), ('PRODUCTION', 1)],
  summary='+1 trade route, +1 production; coastal',
  pedia="A swing bridge is a movable bridge that turns horizontally about a vertical pivot. Closed, it carries a "
        "road or railway over a river or canal; when a ship comes, the traffic is stopped and motors turn the span, "
        "usually through a quarter turn, so that the channel is clear. Small ones over narrow canals open from one "
        "end like a gate. Because it needs no high approaches, a swing bridge lets a road or railway cross a "
        "waterway at the level of its banks, at the price of a wait whenever a ship goes by. The Tyne swing bridge "
        "at Newcastle has an 85.7-metre span on a central pivot, and the longest swing span of all, 340 metres, is "
        "the El Ferdan Railway Bridge across the Suez Canal.",
  strategy="A bridge that turns aside for ships keeps both roads and the waterway open: an extra trade route and "
           "some production, on the coast.",
  icon='An iron truss bridge turned sideways on a central round pier, a steamship passing beside it. Iron grey, '
       'water blue and white.')

# ------------------------------------------------------------------ Petrochemicals (column 90)
B(key='HZ_TANK_FARM', name='Tank Farm', tech='TECH_HZ_PETROCHEMICALS', adv='ADVISOR_ECONOMY',
  gates=[('PrereqBonuses', bonuses(['BONUS_OIL', 'BONUS_PETROLEUM_PRODUCTS']))],
  eff=[('YieldChanges', yields(0, 3)), ('CommerceChanges', commerce(1))],
  props=[('WATER_POLLUTION', 2)], once=[('FLAMMABILITY', 8)], flav=[('PRODUCTION', 3), ('GOLD', 1)],
  summary='+3 production, +1 gold, water pollution 2, flammability 8 (once); needs Oil or Petroleum Products',
  pedia="An oil terminal, also called a tank farm or oil depot, is an industrial site for storing oil, petroleum "
        "and petrochemical products and sending them on to their users or to other stores. It has tanks above or "
        "below ground, pipes to move oil between them, pumps, gantries for filling road tankers and barges, gear "
        "for loading ships, and pipeline connections; it may stand beside a refinery or on a coast where tankers "
        "load and unload. The first oil stores were open pits and square reservoirs. Working for the Branobel oil "
        "company, the Russian engineer Vladimir Shukhov showed in an article of 1883 that a cylinder needs the least "
        "steel for a given store, and he worked out tables for the steel each size of tank required.",
  strategy="Rows of storage tanks keep fuel and feedstock at hand: more production and a little gold, with some "
           "water pollution and fire risk, in a city with Oil or Petroleum Products.",
  icon='Three round white storage tanks with spiral stairs, pipes between them and a low earth wall around. White, '
       'steel grey and ochre.')

# ------------------------------------------------------------------ Helmet Diving (column 92)
B(key='HZ_DIVER_TRAINING_SCHOOL', name='Diver Training School', tech='TECH_HZ_HELMET_DIVING',
  adv='ADVISOR_MILITARY', gates=[('bWater', 1)],
  eff=[('CommerceChanges', commerce(2)), ('DomainProductionModifiers', domain_prod([('DOMAIN_SEA', 10)]))],
  props=[('EDUCATION', 2)], flav=[('MILITARY', 2), ('GOLD', 2)],
  summary='+2 gold, +10 percent sea unit production, education 2; coastal',
  pedia="Standard diving dress, the hard-hat or copper-hat gear, was for long the only kit for deep underwater "
        "work: a helmet of copper and brass or bronze clamped to a waterproof canvas suit, an air hose from a pump "
        "worked by hand at the surface, a knife, and weights to sink the diver. The brothers Charles and John Deane "
        "made the first successful diving helmets in the 1820s; in 1829 they sailed from Whitstable to try their "
        "apparatus, founding the diving trade of that town, and in 1834 Charles Deane went down to the wreck of the Royal "
        "George at Spithead and brought up 28 of her cannon. The suit was used for salvage and for "
        "all deep underwater work that needed more than one breath.",
  strategy="A school for helmet divers pays its way in salvage and speeds the building of ships.",
  icon='A round copper diving helmet with three small glass ports, a coiled air hose beside it. Copper, brass and '
       'sea green.')

# ------------------------------------------------------------------ Air Conditioning (column 92)
B(key='HZ_CHILLED_WATER_PLANT', name='Chilled Water Plant', tech='TECH_HZ_AIR_CONDITIONING', adv='ADVISOR_GROWTH',
  gates=[('bPrereqPower', 1)],
  eff=[('iHealth', 1), ('iHappiness', 1), ('CommerceChanges', commerce(1))],
  props=[('AIR_POLLUTION', 1)], flav=[('GROWTH', 3), ('GOLD', 1)],
  summary='+1 health, +1 happiness, +1 gold, air pollution 1; needs power',
  pedia="District cooling works much like district heating: a central plant chills water and sends it through "
        "pipes under the streets to offices, factories and other large buildings, so that each does not need its "
        "own machines. In Paris a cold network has run since 1991. In 2006 two stores of ice were added to it at the "
        "Les Halles cooling centre, where cooling machines give 44 megawatts and the ice can add 13 megawatts for "
        "short peaks. The network is wholly run by a single company, and the city plans to "
        "extend it as part of its climate plan.",
  strategy="A central plant that sends chilled water to the city's large buildings makes it healthier and happier "
           "and adds a little gold; needs power.",
  icon='A low concrete plant with a row of square cooling fans on its roof and blue pipes leaving it underground. '
       'Concrete grey, ice blue and white.')

# ------------------------------------------------------------------ Ranching (column 94)
B(key='HZ_RAILHEAD_STOCKYARDS', name='Railhead Stockyards', tech='TECH_HZ_RANCHING', adv='ADVISOR_ECONOMY',
  gates=[('Bonus', 'BONUS_COW')],
  eff=[('YieldChanges', yields(0, 2)), ('CommerceChanges', commerce(2))],
  props=[('DISEASE', 3), ('WATER_POLLUTION', 1)], flav=[('GOLD', 2), ('PRODUCTION', 2)],
  summary='+2 production, +2 gold, disease 3, water pollution 1; needs Cattle',
  pedia="In 1867 the Kansas Pacific Railway reached the small town of Abilene in Kansas, and the cattle dealer "
        "Joseph McCoy bought 250 acres there and built a hotel, the Drover's Cottage, a stable and stockyards for "
        "2,000 head of cattle. The railway laid a spur line so that cattle cars could be loaded at his pens, and the "
        "first twenty carloads left for Chicago on 5 September 1867. McCoy urged Texas cattlemen to drive their herds "
        "north to him, and until 1871 the Chisholm Trail ended at Abilene. In Chicago itself a group of railway "
        "companies had turned marshland into the Union Stock Yards, opened on Christmas Day 1865; the Yards made the "
        "city the centre of American meatpacking and closed only in 1971.",
  strategy="Pens and loading ramps at the railhead turn the city's cattle into production and gold, at some cost in "
           "disease.",
  icon='Wooden cattle pens beside a railway siding, a red cattle car with its ramp down. Weathered wood, red and '
       'dust brown.')

# ------------------------------------------------------------------ Arc Lighting (column 95)
B(key='HZ_CARBON_ELECTRODE_WORKS', name='Carbon Electrode Works', tech='TECH_HZ_ARC_LIGHTING',
  adv='ADVISOR_ECONOMY', gates=[('PrereqInCityBuildings', blist(['BUILDING_FACTORY']))],
  eff=[('YieldChanges', yields(0, 2)), ('CommerceChanges', commerce(2))],
  props=[('AIR_POLLUTION', 3)], flav=[('PRODUCTION', 2), ('GOLD', 2)],
  summary='+2 production, +2 gold, air pollution 3; needs a Factory',
  pedia="The carbon arc light, an electric arc struck between carbon electrodes in the open air, was invented by "
        "Humphry Davy in the first decade of the 1800s and was the first practical electric light. To light the "
        "lamp the two rods were touched together and then drawn apart; they burned slowly away in use, and the gap "
        "between them had to be adjusted again and again to keep the arc alive. The Yablochkov candle of the 1870s "
        "needed no regulator, but it could not be restarted and lasted only a few hours. From the 1870s arc lamps lit "
        "streets and large buildings until the incandescent bulb replaced them early in the twentieth century, and "
        "every one of them burned up its carbon rods.",
  strategy="A works pressing carbon rods for arc lamps adds production and gold, at a cost in smoke, in a city with "
           "a Factory.",
  icon='A bundle of long black carbon rods tied with wire, one rod glowing white at its tip. Black, white and '
       'electric blue.')

# ------------------------------------------------------------------ Documentary Film (column 95)
B(key='HZ_FILM_ARCHIVE', name='Film Archive', tech='TECH_HZ_DOCUMENTARY_FILM', adv='ADVISOR_CULTURE',
  gates=[('PrereqInCityBuildings', blist(['BUILDING_HZ_SOUND_ARCHIVE']))],
  obs=('TECH_HZ_VIDEOTAPE', 'BUILDING_HZ_TELEVISION_ARCHIVE', ['BUILDING_HZ_TELEVISION_ARCHIVE']),
  eff=[('CommerceChanges', commerce(0, 1, 3))],
  props=[('EDUCATION', 3), ('TOURISM', 1)], once=[('FLAMMABILITY', 5)], flav=[('CULTURE', 4), ('SCIENCE', 1)],
  summary='+3 culture, +1 research, education 3, tourism 1, flammability 5 (once); needs a Sound Archive; at '
          'Videotape it becomes a free Television Archive',
  pedia="Films of the first half of the twentieth century were shot on cellulose nitrate, a base so unstable and "
        "flammable that it had to be stored with care to slow its certain decay. Most nitrate films were never kept, "
        "and their negatives and prints crumbled into powder. In 1938 four archives that had set out to save them, "
        "the Cinematheque Francaise, the Reichsfilmarchiv in Berlin, the British Film Institute and the Museum of "
        "Modern Art in New York, founded the International Federation of Film Archives "
        "in Paris. Later the archivists found that safety film, the acetate base that replaced nitrate, suffered its "
        "own decay, the vinegar syndrome, and that colour stock faded: preserving film became an endless task.",
  strategy="Vaults that keep the city's films add culture, learning and visitors, in a city with a Sound Archive; "
           "at Videotape the archive becomes a Television Archive.",
  icon='Round metal film cans stacked on a steel shelf, one open with a coil of film. Steel grey, amber film and '
       'black.')

# ------------------------------------------------------------------ Mendelian Inheritance (column 95)
B(key='HZ_SEED_TESTING_STATION', name='Seed Testing Station', tech='TECH_HZ_MENDELIAN_INHERITANCE',
  adv='ADVISOR_GROWTH',
  eff=[('CommerceChanges', commerce(0, 2)), ('iFoodKept', 5)],
  props=[('EDUCATION', 2)], flav=[('GROWTH', 3), ('SCIENCE', 1)],
  summary='+2 research, keeps 5 percent food after growth, education 2',
  pedia="A farmer who buys seed cannot see whether it will grow or what weeds it carries. Seed testing answers both: "
        "a germination test reports the share of seed that sprouts, a viability test shows whether the seed is "
        "alive, and purity and weed tests show what else is in the sack. In August 1869 Friedrich Nobbe issued a "
        "statute concerning the testing of agricultural seeds. The work became international in 1924, when the fourth International Seed Testing "
        "Congress founded the International Seed Testing Association to make the tests the same everywhere. Tetrazolium tests now give a quick "
        "answer on viability within a day or two.",
  strategy="A station that tests seed for purity and germination adds research and saves food when the city "
           "grows.",
  icon='Rows of small dishes of sprouting seeds on a laboratory bench beside a sack of grain. Green shoots, white '
       'dishes and burlap brown.')

# ------------------------------------------------------------------ Gas Liquefaction (column 95)
B(key='HZ_CRYOGENIC_LABORATORY', name='Cryogenic Laboratory', tech='TECH_HZ_GAS_LIQUEFACTION',
  adv='ADVISOR_SCIENCE', gates=[('PrereqInCityBuildings', blist(['BUILDING_UNIVERSITY']))],
  eff=[('CommerceChanges', commerce(0, 4))], gp=('UNIT_SCIENTIST', 1),
  props=[('EDUCATION', 3)], flav=[('SCIENCE', 4)],
  summary='+4 research, Great Scientist points, education 3; needs a University',
  pedia="Heike Kamerlingh Onnes became professor of experimental physics at Leiden University in 1882, and in 1904 he "
        "founded a large cryogenic laboratory there and invited other researchers to work in it. On 10 July 1908, "
        "using several stages of pre-cooling and the Hampson-Linde cycle, he became the first to liquefy helium, "
        "cooling it to near 1.5 kelvin. In 1911 he used liquid helium to study the electrical conduction of solid "
        "mercury and found that its resistance vanished at 4.2 kelvin: superconductivity. He received the Nobel "
        "Prize in Physics in 1913, and the laboratory now bears his name. Cold became a tool of research in its "
        "own right.",
  strategy="A low-temperature laboratory adds research and Great Scientists, in a city with a University.",
  icon='A tall silver dewar flask with frost on its neck and white vapour spilling over, a thermometer beside it. '
       'Silver, frost white and cold blue.')

# ------------------------------------------------------------------ Child Protection (column 95)
B(key='HZ_CHILDRENS_AID_SOCIETY', name="Children's Aid Society", tech='TECH_HZ_CHILD_PROTECTION',
  adv='ADVISOR_GROWTH',
  # reviewer: faster growth removed (no food / population gifts; placing children in families is no growth)
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(-1))],
  props=[('CRIME', -6), ('EDUCATION', 2)], flav=[('GROWTH', 3)],
  summary='+1 happiness, -1 gold, crime -6, education 2',
  pedia="In 1853 Charles Loring Brace, a graduate of Yale College, founded the Children's Aid Society in New York "
        "with money from the city's businessmen and philanthropists. He was appalled by the thousands of abandoned, "
        "abused and orphaned children living in the slums and on the streets, whose only choices were begging, "
        "theft and gangs, or jails, almshouses and orphanages; he believed that life in institutions stunted "
        "children. Instead he sent them west to families settling the land. From 1854 to the last train in 1929 "
        "more than 250,000 children rode the orphan trains to new lives. The society also opened some of the first "
        "industrial schools, the first free school lunches and the first free dental clinics for children.",
  strategy="A charity that finds homes and schools for poor children makes the city happier and "
           "safer.",
  icon='A small boy with a cap and a bundle standing on a railway platform, a woman holding his hand. Warm brown, '
       'cream and soft blue.')

# ------------------------------------------------------------------ Perennial Irrigation (column 95)
B(key='HZ_CANAL_COLONY', name='Canal Colony', tech='TECH_HZ_PERENNIAL_IRRIGATION', adv='ADVISOR_GROWTH',
  gates=[('bFreshWater', 1)],
  # reviewer: faster growth removed (no food / population gifts)
  eff=[('CommerceChanges', commerce(2)), ('YieldChanges', yields(0, 1))],
  flav=[('GROWTH', 3), ('GOLD', 1)],
  summary='+2 gold, +1 production; needs fresh water',
  pedia="The Punjab Canal Colonies were parts of western Punjab brought under cultivation by new canals and planned "
        "settlement during the British Raj. Canal building on the plains had always been hard because the rivers "
        "shifted their channels, varied with the seasons and carried heavy silt, so it needed a state to sustain it. "
        "Between 1885 and 1940 nine colonies were laid out in the dry tracts between the rivers. In the first, "
        "Sidhnai in Multan district, 176,702 acres were given to 2,705 settlers between 1886 and 1888, each grant at "
        "least 50 acres. The Chenab Colony, begun in 1892, was the largest and covered the whole of Lyallpur "
        "district. Villages there are still called chak.",
  strategy="A planned settlement on a new irrigation canal brings settlers, gold and work; "
           "needs fresh water.",
  icon='A neat square grid of green fields cut by a straight canal, a small village of flat-roofed houses at one '
       'corner. Green, canal blue and mud brown.')

B(key='HZ_HEADWORKS', name='Headworks', tech='TECH_HZ_PERENNIAL_IRRIGATION', adv='ADVISOR_GROWTH',
  gates=[('bRiver', 1)],
  eff=[('RiverPlotYieldChanges', yields(1)), ('CommerceChanges', commerce(-1))],
  props=[('HZ_PREPAREDNESS', 3)], flav=[('GROWTH', 4)],
  summary='+1 food on river tiles, -1 gold, preparedness 3; needs a river',
  pedia="A barrage is a low diversion dam with a row of large gates that can be opened or closed to control the water "
        "passing through, so that the river upstream is held at a steady level for irrigation. The English word "
        "comes from the Delta Barrage across the branches of the Nile north of Cairo, built between 1833 and 1862 "
        "by Linant de Bellefonds and Eugene Mougel. Its foundations proved so poor that its main purpose was at "
        "first abandoned, but after repairs in the 1880s it did its work: the cost of lifting water to the fields "
        "fell, less silt had to be cleared from the canals, and the cotton crop doubled. A headworks pairs such a "
        "barrage with the head regulator of a canal.",
  strategy="A barrage and canal head that hold the river at a steady level give more food on river tiles and "
           "readiness for floods; needs a river.",
  icon='A long low barrage of stone arches with steel gates across a broad river, a canal leading off at one end. '
       'Sandstone, river blue and steel.')

RENAMED = {'Diving School': 'Diver Training School', 'Stockyards': 'Railhead Stockyards'}
MOVED = {}
DROPPED = {}


# ====================================================================================== WRITE
def main():
    X.write_all(sys.modules[__name__])
    X.report(sys.modules[__name__])


if __name__ == '__main__':
    sys.modules.setdefault('gen_zk', sys.modules[__name__])
    main()
