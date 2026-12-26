# -*- coding: ascii -*-
"""Generator for Horizons batch KT (round 12 "Worldwright", Act I): the Earthworks thread - 22 technologies woven
into the main tree (14 of the Earth, 8 of the Sol bodies).

    python gen_kt.py            write the batch files from the table below and run the batch's checks
    python gen_kt.py --check    checks only (writes nothing)

ONE table (TECHS below) holds every name, number and text of the batch. It writes:
  XML\\GameText\\Modules\\Horizons\\Horizons_KT_CIV4GameText.xml   the four texts of each technology (name, pedia,
                                                                  quotation, strategy)
  _work\\techs_KT.tsv  (+ a copy techs_KT.tsv at the batch root: the weave's emit reads staging\\KT\\techs_KT.tsv)
  _work\\art_KT.tsv    (+ a copy art_KT.tsv at the batch root, round 11's place for the art tools)
Edit here and re-run; never hand-edit the generated files. notes_KT.md and factcheck_KT.md are written by hand.

The technologies' cells, prerequisites, costs and eras are NOT here: they are the weave's
(content\\r12\\weave\\weave_src_r12.py -> content\\r12\\TECH_PLAN_R12.tsv, emitted by content\\r12\\weave\\techweave.py).
This generator reads the plan to check that the Types, names and eras agree with it and with the published Type
list content\\r12\\plan\\tech_types_KT.tsv.

Checks (exit 1 on any failure): ASCII only, no '%', no raw '<' '>' '&' in a text; pedia 120-200 words; quotation
'"...". - Author' and at most 220 characters; strategy 1-2 sentences, no "leads to"; at most a third of the
technologies with an effect, each from the whitelist; every text key new against the live game
(<mod>\\Assets, read only) and against every other staged batch.
"""
import io
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
KT = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(KT))
MOD = os.path.dirname(HZ)
R12 = os.path.join(HZ, 'content', 'r12')
PLAN = os.path.join(R12, 'TECH_PLAN_R12.tsv')
TYPES = os.path.join(R12, 'plan', 'tech_types_KT.tsv')
TEXT_OUT = os.path.join(KT, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_KT_CIV4GameText.xml')
TECHS_OUT = os.path.join(HERE, 'techs_KT.tsv')
ART_OUT = os.path.join(HERE, 'art_KT.tsv')
ROOT_COPIES = {TECHS_OUT: os.path.join(KT, 'techs_KT.tsv'), ART_OUT: os.path.join(KT, 'art_KT.tsv')}
EFFECT_WHITELIST = ('iWorkerSpeedModifier', 'iGlobalForeignTradeModifier', 'iGlobalTradeModifier', 'iTradeRoutes',
                    'iHealth', 'iHappiness', 'iFeatureProductionModifier', 'iTradeMissionModifier')
ART_TAIL = 'One clear object on a plain ground that reads at 64 pixels; no text.'

# ====================================================================================== THE TABLE
# type: dict(name, advisor, flavors, effect, quote_source, pedia, quote, strategy, icon)
#   strategy names the unlocks of the later round-12 batches by the plan's working names (CONTENT_PLAN_R12 B, C, D, E):
#   if KA / KB / KS / KU rename one, change it here and re-run.
TECHS = {}
ORDER = []


def T(type_, **k):
    ORDER.append(type_)
    TECHS[type_] = k


T('TECH_HZ_EARTHEN_DAMS', name='Earthen Dams', advisor='ADVISOR_GROWTH', flavors='FLAVOR_GROWTH:5;FLAVOR_PRODUCTION:3',
  effect='',
  quote_source='Herodotus, Histories II.99, trans. G. C. Macaulay (1890); Project Gutenberg 2707',
  pedia="A ditch moves water; a dam keeps it. The oldest known dam lies at Jawa in the Black Desert of eastern Jordan, a "
        "settlement of the late fourth millennium BC, where walls of masonry protected the town from the flash floods "
        "of the wadis. In Egypt, in the first half of the third millennium BC, builders began the Sadd el-Kafara, the Dam of the "
        "Infidels, across a wadi near Helwan: an embankment of earth and stone more than a hundred metres long, meant to "
        "hold back floods. It was never finished; after ten or twelve years of work a flood swept it away. In southern "
        "Arabia the Sabaeans raised the Great Dam of Marib, whose surest dates reach back to about the eighth century BC, "
        "and watered the fields of their capital from it for centuries. The lesson was learned again and again: a bank "
        "of earth turns a flood into a reserve for the dry season, but the water it holds is a danger to everyone "
        "below it on the day the bank gives way, and the bank must be watched and mended every year.",
  quote='"The bank is repaired every year; for if the river should break through and overflow in this direction, '
        'Memphis would be in danger of being overwhelmed by flood." - Herodotus',
  strategy='Earthen Dams bring the Flood Reservoir work of your workers and the Marib Dam',
  icon='A low curved embankment of packed earth with a stone facing, holding back a small blue pool on one side. '
       'Earth brown, stone grey and water blue.')

T('TECH_HZ_DIVERSION_WEIRS', name='Diversion Weirs', advisor='ADVISOR_GROWTH',
  flavors='FLAVOR_GROWTH:5;FLAVOR_PRODUCTION:3', effect='',
  quote_source='Sima Qian, Records of the Grand Historian (c. 94 BC), on the Zheng Guo Canal, trans. Raymond Dawson, '
               'The First Emperor (Oxford 2007) p. 102, as quoted in Wikipedia "Zhengguo Canal" (fetched 2026-12-01)',
  pedia="A weir does not stop a river. It turns part of the stream aside into a canal and lets the rest, and the floods, "
        "pass over its crest, so it survives floods that would break a dam. Around 256 BC the state of Qin built "
        "Dujiangyan on the Min River in Sichuan, where the Fish Mouth levee divides the river into a deep inner "
        "stream and a wide outer one; the system is still in use. Soon after, Qin led the Jing River across the "
        "Guanzhong plain north of modern Xi'an in the canal of the engineer Zheng Guo; its water washed the salty land "
        "of the plain, and Qin grew rich and strong enough to unify China. In southern India the Kallanai on the Kaveri, attributed to the "
        "Chola king Karikala, is the oldest water-diversion work in India still in service. Every mill leat and "
        "irrigation canal of later centuries began at such a low wall across a river.",
  quote='"There were no calamitous years, and thus Qin became rich and strong, and in the end unified the feudal '
        'states." - Sima Qian',
  strategy='Diversion Weirs bring the Zhengguo Canal',
  icon='A low stepped stone wall across a river, white water spilling evenly over its crest while a side channel '
       'branches off. Stone grey, white foam and green banks.')

T('TECH_HZ_DIKES_AND_SLUICES', name='Dikes and Sluices', advisor='ADVISOR_GROWTH',
  flavors='FLAVOR_GROWTH:5;FLAVOR_PRODUCTION:2;FLAVOR_GOLD:2', effect='',
  quote_source='Dante Alighieri, Inferno XV.4-6 (c. 1310), trans. Henry Wadsworth Longfellow (1867); Project Gutenberg 1004',
  pedia="On the coasts of Frisia and Holland the land sank as its peat bogs were cultivated, and the sea came in. Farmers "
        "answered with dikes, first around single fields, then joined into long rings: the Westfriese Omringdijk, about "
        "126 kilometres of dike around West Friesland, was closed by 1250, in time to spare the region in the St. "
        "Lucia's flood of 1287. A dike keeps the sea out, but the land's own rain must still leave it; sluices in the "
        "dike let the water out when the tide was low and closed when it rose. No farmer could keep such works alone, "
        "because a breach anywhere drowned everyone, so the people behind one dike formed water boards that levied "
        "dues, inspected the banks and punished neglect. In 1255 Count William II of Holland gave the board of Rijnland "
        "its commission to protect the land from flooding; it is the oldest water authority of the Netherlands and "
        "still at work. Shared danger made shared government.",
  quote='"Even as the Flemings, \'twixt Cadsand and Bruges, / Fearing the flood that tow\'rds them hurls itself, / '
        'Their bulwarks build to put the sea to flight" - Dante Alighieri',
  strategy='Dikes and Sluices bring the Empolder work of your sea workers, the Polder improvement, the Water Board and '
           'the Dike of Nezahualcoyotl',
  icon='A grassy dike seen end-on with a small wooden sluice gate set into its foot, sea on one side and green field '
       'on the other. Green, wood brown and grey-blue.')

T('TECH_HZ_FLASH_LOCKS', name='Flash Locks', advisor='ADVISOR_ECONOMY', flavors='FLAVOR_GOLD:4;FLAVOR_PRODUCTION:3',
  effect='',
  quote_source='Leonardo da Vinci, notebooks, no. 1001 "Canal of Florence", in J. P. Richter (ed.), The Notebooks of '
               'Leonardo da Vinci (1883); Project Gutenberg 5000',
  pedia="Medieval rivers were crossed by weirs built for mills and fish traps, and boats had to get past them. The "
        "answer was the flash lock, or staunch: a gap in the weir closed by boards or a gate. A boat going downstream "
        "waited until the gate was opened and rode the rush of released water through; a boat going upstream was "
        "winched up against the current. It could take a day or more to raise the water again, so millers hated the "
        "locks and quarrelled with boatmen over every flash, but they made long rivers navigable. Milan's Naviglio "
        "Grande, begun in 1177 and finished in 1272, brought the water of the Ticino to the city. The next step was "
        "a second gate above the first, closing a short stretch of water between them that alone had to be filled and "
        "emptied: the pound lock.",
  quote='"Sluices should be made in the valley of la Chiana at Arezzo, so that when, in the summer, the Arno lacks '
        'water, the canal may not remain dry." - Leonardo da Vinci',
  strategy='Flash Locks bring the Naviglio Grande, and the Barge Canal yields one more commerce',
  icon='A single wooden gate in a river weir, swung half open, with a rush of white water and a small barge just '
       'beyond. Timber brown, white water and blue.')

T('TECH_HZ_WINDMILL_DRAINAGE', name='Windmill Drainage', advisor='ADVISOR_GROWTH',
  flavors='FLAVOR_GROWTH:5;FLAVOR_GOLD:3', effect='',
  quote_source='Andrew Marvell, "The Character of Holland" (c. 1653), lines as printed in The Works of Andrew Marvell '
               '(London 1776), vol. 3; archive.org worksofandrewmar03marv',
  pedia="A dike protects land that is already dry. To win land that lies under water, the water has to be lifted out, "
        "and neither men nor horses can lift a lake. The drainage windmill could: a mill driving a scoop wheel raised "
        "water over a dike day and night for the price of its sails. Around 1605 private investors set out to drain the "
        "Beemster, a lake in North Holland. In 1610 the work was nearly done when a breach in the Zuiderzee dikes filled "
        "the lake again, but the investors built a stronger ring dike and, with the millwright Jan Leeghwater "
        "supervising the mills, the lake was pumped dry by windmills by 1612. The Beemster, laid out in a grid of "
        "fields, roads and canals that survives today, was the first polder in the Netherlands made from a lake, and "
        "the Purmer, the Schermer and the Heerhugowaard followed within a generation. Drained land had become an "
        "investment, and Holland grew by its own arithmetic of mills, dikes and shares.",
  quote='"Who best could know to pump an earth so leak, / Him they their Lord, and Country\'s Father, speak, / To make '
        'a bank, was a great plot of state; / Invent a shov\'l, and be a magistrate." - Andrew Marvell',
  strategy='Windmill Drainage brings the Beemster Polder and the Mud Mill, and polders yield one more food',
  icon='A tall Dutch drainage windmill with four sails beside a dike, a scoop wheel spilling water into a raised '
       'canal. Brown, cream sails and blue water.')

T('TECH_HZ_RIVER_HYDRAULICS', name='River Hydraulics', advisor='ADVISOR_SCIENCE',
  flavors='FLAVOR_SCIENCE:4;FLAVOR_GROWTH:3', effect='',
  quote_source='Leonardo da Vinci, notebooks, no. 2, in J. P. Richter (ed.), The Notebooks of Leonardo da Vinci '
               '(1883); Project Gutenberg 5000',
  pedia="For thousands of years rivers were managed by experience, custom and lawsuits. In the seventeenth century "
        "the new mathematics of Galileo's circle turned to running water. His pupil Benedetto Castelli, a Benedictine "
        "monk and mathematician, wrote Della misura dell'acque correnti, a book on the measurement of running "
        "waters. In Bologna "
        "Domenico Guglielmini studied the rivers of the Po plain and their frequent floods, and his Della natura de' "
        "fiumi became a founding work of river hydraulics. In China the Ming official Pan Jixun used the clear water of "
        "the Huai to flush the silt of the Yellow River, and in England the Dutch engineer Cornelius Vermuyden drained "
        "the Fens of East Anglia, leaving broad washes where floodwater could spread. Engineers began to ask how much a "
        "river would carry, how fast a cut would drain and where its silt would settle, and to answer with numbers.",
  quote='"When you put together the science of the motions of water, remember to include under each proposition its '
        'application and use, in order that this science may not be useless." - Leonardo da Vinci',
  strategy='River Hydraulics brings Bedford Level',
  icon='A brass current meter with a small propeller on a rod, held in a stream of flowing blue water. Brass, blue and '
       'white.')

T('TECH_HZ_RIVER_REGULATION', name='River Regulation', advisor='ADVISOR_ECONOMY',
  flavors='FLAVOR_PRODUCTION:4;FLAVOR_GROWTH:3', effect='iWorkerSpeedModifier:5',
  quote_source='Mark Twain, Life on the Mississippi (1883), chapter 28; Project Gutenberg 245',
  pedia="By 1800 engineers knew enough to take on a whole river. The Upper Rhine wandered through its plain in braided "
        "channels around many islands, shifting its bed with every flood. Johann Gottfried Tulla, an engineer of "
        "the Grand Duchy of Baden who in 1817 became director of its office for water and roads, proposed to give it "
        "one channel: new cuts straightened its loops, embankments narrowed it, and the islands were removed. The work "
        "went on until 1879, half a century after Tulla's death, and gave the Upper Rhine a completely new appearance: "
        "a river deepened and channelled between embankments. On the Mississippi a federal "
        "commission set out to confine the river with stone and piles, and Mark Twain doubted that it could be done. "
        "Whether a great river can be trained, or only persuaded, is a question every age has argued again.",
  quote='"Ten thousand River Commissions, with the mines of the world at their back, cannot tame that lawless stream, '
        'cannot curb it or confine it." - Mark Twain',
  strategy='River Regulation brings The Upper Rhine Correction, and your workers work five percent faster',
  icon='A straight cut channel slicing across an old looping river bend, seen from above, with stone-faced banks. '
       'Blue water, green land and grey stone.')

T('TECH_HZ_STEAM_DREDGING', name='Steam Dredging', advisor='ADVISOR_ECONOMY',
  flavors='FLAVOR_PRODUCTION:5;FLAVOR_GOLD:3', effect='',
  quote_source='Thomas Carlyle, "Signs of the Times", Edinburgh Review (1829); text at victorianweb.org '
               '(authors/carlyle/signs1.html, fetched 2026-12-01)',
  pedia="Harbours and rivers silt up, and for centuries they were cleared by men with spoons, buckets and horse-driven "
        "mud mills; at Marseille the remains of three dredging boats of the first and second centuries AD still lie on "
        "the bottom of the old harbour, and Leonardo da Vinci drew a design for a drag dredger. The steam engine "
        "changed the scale of the work. In 1805 the Philadelphia Board of Health contracted the inventor "
        "Oliver Evans to clean the city's docks, and he built the Oruktor Amphibolos, a flat-bottomed scow with bucket "
        "chains driven by his high-pressure engine; it is also counted as the first automobile of the United States. "
        "Steam dredgers with endless chains of buckets deepened rivers and harbours for the growing ships of the "
        "century, and dredging machines worked on the construction of the Suez Canal. The spoil that had been a "
        "nuisance became a resource for new quays and new land. From then on a port could be made as deep as the "
        "ships that wanted it.",
  quote='"We remove mountains, and make seas our smooth highways; nothing can resist us. We war with rude Nature; and, '
        'by our resistless engines, come off always victorious." - Thomas Carlyle',
  strategy='Steam Dredging brings the Land Fill work of your sea workers and the Manchester Ship Canal',
  icon='A steam bucket dredger on the water, its chain of iron buckets lifting dark mud, a short smokestack trailing '
       'smoke. Black iron, brown mud and grey-blue water.')

T('TECH_HZ_SHIP_CANALS', name='Ship Canals', advisor='ADVISOR_ECONOMY',
  flavors='FLAVOR_GOLD:5;FLAVOR_PRODUCTION:3;FLAVOR_MILITARY:2', effect='iGlobalForeignTradeModifier:5',
  quote_source='J. P. Eckermann, Conversations of Goethe with Eckermann and Soret, 21 February 1827, trans. John '
               'Oxenford (1850), vol. 1; archive.org conversationsofg01goetuoft',
  pedia="The canals of the eighteenth century were dug for barges and horses; the nineteenth century dug them for ocean "
        "ships. The Suez Canal, begun in 1859 by the company Ferdinand de Lesseps had founded the year before and "
        "opened in 1869, joined the Mediterranean to the Red Sea and shortened the voyage from the Arabian Sea to "
        "London by about 8,900 kilometres. Germany cut the Kiel Canal across Holstein between 1887 and 1895, sought by "
        "merchants and by a navy that wanted to link its bases on the North Sea and the Baltic without sailing around "
        "Denmark, and Manchester made itself a seaport by digging the 36-mile Manchester Ship Canal to the Irish Sea, "
        "begun in 1887 and opened to traffic in 1894. Such canals were works of states and great companies, dug by "
        "armies of labourers and machines. Each redrew the map of trade and of fleets, and each became a "
        "strategic point that every power wished to hold.",
  quote='"I should wish to see England in possession of a canal through the Isthmus of Suez. Would I could live to see '
        'these three great works!" - Johann Wolfgang von Goethe',
  strategy='Ship Canals bring the Cut Ship Canal work of your workers and the Kiel Canal, and foreign trade routes '
           'yield five percent more',
  icon='A large steamship passing between two straight sandy canal banks, seen from the front. Black hull, sand yellow '
       'and turquoise water.')

T('TECH_HZ_PERENNIAL_IRRIGATION', name='Perennial Irrigation', advisor='ADVISOR_GROWTH',
  flavors='FLAVOR_GROWTH:6;FLAVOR_GOLD:2', effect='',
  quote_source='Winston S. Churchill, The River War (1899; 1902 edition), chapter 1; Project Gutenberg 4943',
  pedia="For thousands of years Egypt watered its fields once a year, when the Nile flood filled the basins along the "
        "river. Perennial irrigation keeps water in the canals all year: a barrage across the river holds it at a set "
        "level and feeds the canals even at low water, so that a field can bear a crop in the dry season too. The Delta "
        "Barrage north of Cairo, built in stages between 1833 and 1862 for irrigation and navigation, began the change; "
        "the Aswan Low Dam, built from 1899 and opened in 1902, stored part of the flood for the months of low water. "
        "In the Sudan the Sennar Dam on the Blue Nile, completed in 1925, watered the long-staple cotton of the Gezira "
        "Scheme, and on the Indus the Sukkur Barrage, opened in 1932, fed the canals of Sindh. Harvests multiplied, "
        "and so did the work of keeping canals, drains and barrages in order.",
  quote='"The river below Assuan is sufficiently great to supply nine millions of people with as much water as their '
        'utmost science and energies can draw." - Winston Churchill',
  strategy='Perennial Irrigation brings the Gezira Scheme',
  icon='A long low barrage of stone arches across a wide river, with a bright green field beside it. Sandstone, river '
       'blue and green.')

T('TECH_HZ_SOIL_MECHANICS', name='Soil Mechanics', advisor='ADVISOR_ECONOMY',
  flavors='FLAVOR_PRODUCTION:5;FLAVOR_SCIENCE:3', effect='iWorkerSpeedModifier:5',
  quote_source='J. P. Eckermann, Conversations of Goethe with Eckermann and Soret, 29 February 1824 (Goethe on '
               'Charlemagne\'s canal, the Fossa Carolina), trans. John Oxenford (1850), vol. 1; archive.org '
               'conversationsofg01goetuoft',
  pedia="Builders had always known that some ground holds and some does not, but they knew it by rule of thumb, and "
        "every age had its collapsed embankments and leaning towers. After the First World War the Austrian engineer "
        "Karl Terzaghi, then teaching at Robert College in Istanbul, began to measure how water seeps through soils and "
        "how clays give way, inventing his own apparatus for it. In 1924 he published Erdbaumechanik, the mechanics of "
        "earth construction on the basis of soil physics. His principle of effective stress explained why a loaded "
        "clay settles for years while the water between its grains is slowly squeezed out, and it still underlies "
        "every foundation design. Terzaghi later taught at MIT, in Vienna and at Harvard, and his pupils spread the new "
        "science. Engineers could now say how steep a cutting would stand, how far a fill would sink and why a dam on a "
        "poor foundation might fail: the great earth dams, embankments and airfields of the century were built on "
        "numbers instead of hope.",
  quote='"Charlemagne had the same plan, and even began the work, but it soon came to a standstill. The sand would not '
        'hold, the banks were always falling in on both sides." - Johann Wolfgang von Goethe',
  strategy='Soil Mechanics brings the Cut and Fill work of your workers, the Aswan High Dam, the Hydraulics Laboratory '
           'and the Suction Dredger, and your workers work five percent faster',
  icon='A glass cylinder of layered soil in a steel test frame with a weight pressing down on it. Brown soil layers, '
       'steel grey and glass.')

T('TECH_HZ_RIVER_BASIN_PLANNING', name='River Basin Planning', advisor='ADVISOR_ECONOMY',
  flavors='FLAVOR_PRODUCTION:4;FLAVOR_GROWTH:4', effect='',
  quote_source='Franklin D. Roosevelt, message to Congress suggesting the Tennessee Valley Authority, 10 April 1933; '
               'The American Presidency Project (presidency.ucsb.edu), read through web.archive.org 2026-12-01',
  pedia="In the 1930s a new idea took hold: a river and its whole valley should be planned as one, with a chain of "
        "dams serving flood control, navigation, electric power and irrigation together. On 10 April 1933 President "
        "Franklin D. Roosevelt asked Congress for a Tennessee Valley Authority, and the corporation was founded the "
        "next month in a valley whose land had been exhausted and eroded by poor farming. In the same years the Grand "
        "Coulee Dam rose on the Columbia River, from 1933 to 1942, to give power to the Northwest and water to the "
        "farms of the Columbia Basin. After independence India took up the model: the Damodar Valley Corporation, "
        "founded in 1948, took charge of a river of floods in the east of the country. The plans brought light, work "
        "and harvests to millions. They also drowned towns, farms and graves under the new lakes; the reservoir of "
        "Grand Coulee alone forced more than three thousand people, Native Americans among them, to leave their land, "
        "and the dam was built without a passage for the salmon.",
  quote='"A corporation clothed with the power of Government but possessed of the flexibility and initiative of a '
        'private enterprise." - Franklin D. Roosevelt',
  strategy='River Basin Planning brings the Grand Coulee Dam and the River Basin Authority',
  icon='A tall concrete dam in a river valley, a wide lake behind it and power lines leading away from its foot. '
       'Concrete grey, lake blue and green hills.')

T('TECH_HZ_DESERT_RECLAMATION', name='Desert Reclamation', advisor='ADVISOR_GROWTH',
  flavors='FLAVOR_GROWTH:6;FLAVOR_SCIENCE:2', effect='',
  quote_source='John Wesley Powell, address to the International Irrigation Congress, Los Angeles, October 1893; as '
               'quoted from W. Stegner, Beyond the Hundredth Meridian, pp. 342-343, and D. Worster, A River Running '
               'West, p. 529, in Wikipedia "John Wesley Powell" (fetched 2026-12-01)',
  pedia="Water led into dry land makes it bloom, if enough of it arrives and little of it is lost on the way. The "
        "All-American Canal, authorised together with the Hoover Dam in 1928 and completed in 1942, carries water of "
        "the Colorado River to the Imperial Valley of California; it is the valley's only source of water, and it made "
        "a desert into farmland. In Israel engineers and farmers developed modern drip irrigation, which feeds water "
        "through tubes drop by drop to the roots and loses little to the sun and the wind; it is now used across the "
        "world for row crops, vineyards and greenhouses. In China the Grain for Green programme, launched in 1999 and "
        "tried first on the eroded Loess Plateau, banned the ploughing of steep slopes and free grazing and paid "
        "farmers to let the hills grow green again. Reclamation has its price: the water given to one desert is taken "
        "from a river, a lake or the people downstream, and old warnings about dividing rivers were heard again on "
        "every one that was divided.",
  quote='"Gentlemen, you are piling up a heritage of conflict and litigation over water rights, for there is not '
        'sufficient water to supply these lands." - John Wesley Powell',
  strategy='Desert Reclamation brings the Green the Desert work of your workers and the All-American Canal',
  icon='A single green seedling growing from cracked desert ground beside a thin black drip line with one shining '
       'drop. Sand yellow, green and black.')

T('TECH_HZ_BUILDING_WITH_NATURE', name='Building with Nature', advisor='ADVISOR_GROWTH',
  flavors='FLAVOR_GROWTH:4;FLAVOR_SCIENCE:3;FLAVOR_CULTURE:2', effect='',
  quote_source='Francis Bacon, Novum Organum (1620), book I aphorism CXXIX, trans. ed. Joseph Devey (New York: '
               'Collier, 1902); Project Gutenberg 45988',
  pedia="For a thousand years Dutch water management meant higher and stronger dikes. Then, in 1993 and 1995, high "
        "water on the Rhine and the Meuse threatened the river country and more than 200,000 people were evacuated, "
        "although no dike broke. The Netherlands tried the opposite of a higher dike. Room for the River, carried out "
        "from 2006 to 2015, moved dikes back, gave farmland back to the floods, dug and deepened side channels and "
        "lowered floodplains, so that high water could spread instead of rising. On the coast engineers stopped "
        "fighting the sea for every grain of sand. In 2011 they built the Sand Motor between Ter Heijde and Kijkduin, a "
        "hook-shaped peninsula of 128 hectares of dredged sand, and left it to waves, wind and currents to spread the "
        "sand along the shore and feed the beaches and dunes for years. Marshes, dunes, reefs and floodplains became "
        "engineering materials, and coastal engineering became the study of what nature would do for free.",
  quote='"Now the empire of man over things is founded on the arts and sciences alone, for nature is only to be '
        'commanded by obeying her." - Francis Bacon',
  strategy='Building with Nature brings The Sand Motor, and polders yield one more commerce',
  icon='A curved hook of pale sand reaching out into blue sea from a dune coast, seen from above. Sand beige, sea blue '
       'and dune green.')

T('TECH_HZ_COMPARATIVE_PLANETOLOGY', name='Comparative Planetology', advisor='ADVISOR_SCIENCE',
  flavors='FLAVOR_SCIENCE:6;FLAVOR_GROWTH:2', effect='',
  quote_source='Christiaan Huygens, The Celestial Worlds Discover\'d (English translation of Cosmotheoros, 1698; '
               'second edition London: Knapton, 1722), book 1, p. 1; Project Gutenberg 71191',
  pedia="Venus, Earth and Mars formed from much the same material at not very different distances from the Sun, yet one "
        "became an oven, one a frozen desert and one a world of oceans. Comparing them became a science when "
        "spacecraft reached them. In 1961 Carl Sagan published a study of the planet Venus in Science, and the next "
        "year Mariner 2, the first successful mission to another planet, flew past Venus on 14 December 1962 and found "
        "cool clouds above an extremely hot surface. A paper of 1969 named the runaway greenhouse: a planet a little "
        "nearer the Sun can boil its oceans into its sky and lose their water to space, as Venus probably did early in "
        "its history. In 1971 Mariner 9 became the first spacecraft to orbit Mars and mapped its volcanoes, valleys and "
        "dried riverbeds, evidence that water had once flowed there. Each world became a lesson about the others, and "
        "every serious idea of changing a planet's climate began with the question why the three went different ways.",
  quote='"A Man that is of Copernicus\'s Opinion, that this Earth of ours is a Planet ... cannot but sometimes think, '
        'that it\'s not improbable that the rest of the Planets have their Dress and Furniture." - Christiaan Huygens',
  strategy='Comparative Planetology brings the world project Grand Survey of the Inner Planets',
  icon='Three small planets side by side, a cloudy yellow one, a blue one and a rust-red one, on a dark plain ground. '
       'Yellow, blue and red.')

T('TECH_HZ_ALBEDO_MODIFICATION', name='Albedo Modification', advisor='ADVISOR_SCIENCE',
  flavors='FLAVOR_SCIENCE:5;FLAVOR_GROWTH:3', effect='',
  quote_source='William Herschel, "On the remarkable appearances at the polar regions of the planet Mars ...", '
               'Philosophical Transactions of the Royal Society 74 (1784); archive.org philtrans02085063',
  pedia="A planet's temperature depends on how much sunlight it keeps. The polar caps of Mars are bright and throw much "
        "of their sunlight back into space. William Herschel watched them shrink and grow with the Martian seasons, "
        "and in 1784 he concluded that they were made of ice and snow. In 1973 two papers in the journal Icarus asked "
        "what could be done with this. Joseph Burns and Martin Harwit wrote of a more habitable Mars and a coming "
        "Martian spring, and Carl Sagan, in Planetary Engineering on Mars, imagined making the planet habitable for "
        "human beings. One lever studied then and since is the albedo of the surface itself: darkening the bright caps, "
        "for example with dark dust from the moons Phobos and Deimos, which are among the blackest bodies of the solar "
        "system, would let them absorb more sunlight, warm and release their frozen carbon dioxide, and a thicker "
        "atmosphere would trap more heat in turn. A layer of dust is a small lever, but a planet's whole climate turns "
        "on it.",
  quote='"The bright polar spots are owing to the vivid reflection of light from frozen regions; and ... the reduction '
        'of those spots is to be ascribed to their being exposed to the sun." - William Herschel',
  strategy='Albedo Modification brings the world project Darkening the Polar Caps',
  icon='A bright white polar ice cap on a rust-red planet, with a dark streak of dust spread across one edge of the '
       'ice. White, red and charcoal.')

T('TECH_HZ_PLANETARY_QUARANTINE', name='Planetary Quarantine', advisor='ADVISOR_SCIENCE',
  flavors='FLAVOR_SCIENCE:5;FLAVOR_CULTURE:2', effect='',
  quote_source='Treaty on Principles Governing the Activities of States in the Exploration and Use of Outer Space '
               '(Outer Space Treaty, 1967), Article IX; text at unoosa.org (fetched 2026-12-01)',
  pedia="Before a world can be changed it must be searched, and the search itself must not spoil it. In 1958 the "
        "international scientific community founded the Committee on Space Research, COSPAR, and one of its tasks "
        "became the rules against carrying life from one world to another. The Outer Space Treaty of 1967 made the "
        "principle law: in its Article IX the states agreed to explore the Moon and the planets so as to avoid their "
        "harmful contamination, and COSPAR's rules for planetary protection rest on that article. When the Viking "
        "landers were sent to Mars, each was sealed in a pressurised bioshield and heated to 111 degrees Celsius for "
        "forty hours. Their search for life was inconclusive, and the perchlorate salts found later by the Phoenix "
        "lander may have hidden what they sought. Until the question is answered, no plan to change Mars can begin: if "
        "anything lives there, it would be the greatest discovery of all, and its world would not be ours to remake "
        "on our own.",
  quote='"States Parties to the Treaty shall pursue studies of outer space, including the moon and other celestial '
        'bodies, and conduct exploration of them so as to avoid their harmful contamination." - Outer Space Treaty',
  strategy='Planetary Quarantine brings the world project Life Detection Survey, which must come before any '
           'terraforming stage',
  icon='A small spacecraft lander sealed inside a clear protective shell, a red planet curve behind it. Silver, clear '
       'glass and red.')

T('TECH_HZ_SUPER_GREENHOUSE_GASES', name='Super-Greenhouse Gases', advisor='ADVISOR_SCIENCE',
  flavors='FLAVOR_SCIENCE:4;FLAVOR_PRODUCTION:4', effect='',
  quote_source='Svante Arrhenius, Worlds in the Making (1908, trans. H. Borns), chapter 2; archive.org '
               'worldsinmakingev00arrhrich',
  pedia="Carbon dioxide alone cannot warm Mars enough; there is too little of it. In 1984 James Lovelock and Michael "
        "Allaby proposed in The Greening of Mars to make up the difference with chlorofluorocarbons, and in 1991 "
        "Christopher McKay, Owen Toon and James Kasting weighed the whole task in Nature in a paper called Making Mars "
        "Habitable. Such gases trap heat thousands of times more strongly than carbon dioxide does, so a little of "
        "them goes a long way. Compounds of fluorine such as sulphur hexafluoride and the perfluorocarbons are "
        "preferred to the chlorine compounds, which destroy ozone. The amounts are still industrial: one estimate puts "
        "the gas needed to begin evaporating the carbon dioxide ice of the south pole at about 39 million tonnes, some "
        "three times what Earth produced of the ozone-destroying gases between 1972 and 1992. Because sunlight breaks "
        "the gases down, the factories would have to keep working as long as the warmth was wanted: a climate kept "
        "like a furnace.",
  quote='"By the influence of the increasing percentage of carbonic acid in the atmosphere, we may hope to enjoy ages '
        'with more equable and better climates." - Svante Arrhenius',
  strategy='Super-Greenhouse Gases bring The Super-Greenhouse Works and speed the first terraforming stage of Mars',
  icon='A squat industrial chimney on red Martian ground releasing a faint violet plume into a pale orange sky. Rust '
       'red, steel grey and violet.')

T('TECH_HZ_SOLID_STATE_GREENHOUSE', name='Solid-State Greenhouse', advisor='ADVISOR_GROWTH',
  flavors='FLAVOR_GROWTH:5;FLAVOR_SCIENCE:3', effect='',
  quote_source='John Tyndall, Heat Considered as a Mode of Motion (from the second London edition, New York: '
               'Appleton, 1869), appendix to lecture XI; archive.org heatconsideredas00tyndrich',
  pedia="Glass lets sunlight in and keeps warmth from escaping; under it cold ground grows warm, as every gardener "
        "with a cold frame knows. In 2019 Robin Wordsworth, Laura Kerber and Charles Cockell showed in Nature Astronomy that the same could be done on Mars without changing its "
        "sky. In experiments and models under Martian conditions, a layer of silica aerogel two or three centimetres "
        "thick let through enough visible light for photosynthesis, blocked the harmful ultraviolet and raised the "
        "temperature beneath it permanently above the melting point of water, with no heat source of its own. Laid "
        "over icy ground, such shields could make wide regions of the surface habitable to plants long before the "
        "planet's air could be thickened. A solid-state greenhouse works region by region, a crater floor or a plain at "
        "a time, and the first Martian fields would grow under cover, the way seedlings are raised in spring.",
  quote='"Aqueous vapour is a blanket, more necessary to the vegetable life of England than clothing is to man." '
        '- John Tyndall',
  strategy='Solid-State Greenhouse brings the hand build Thaw Ground of the Martian workers',
  icon='A thin translucent pale-blue slab lying on red Martian ground, with a patch of green shoots visible beneath it. '
       'Pale blue, rust red and green.')

T('TECH_HZ_SOIL_GENESIS', name='Soil Genesis', advisor='ADVISOR_GROWTH',
  flavors='FLAVOR_GROWTH:6;FLAVOR_SCIENCE:3', effect='',
  quote_source='Charles Darwin, The Formation of Vegetable Mould, through the Action of Worms (1881), conclusion; '
               'Project Gutenberg 2355',
  pedia="Regolith is not soil. Soil is ground that living things have worked: broken up, mixed, enriched with dead "
        "matter and crossed by roots and fungi. Darwin showed how much of it passes through the bodies of earthworms. "
        "The ground of Mars has no such history and holds its own poisons: in 2008 the Phoenix lander found almost half "
        "a percent of perchlorate salts in the soil, strong oxidants that make it far less friendly to life than had "
        "been hoped. Lunar dust is no kinder; in 2022 a team grew small plants in samples brought back by the Apollo "
        "astronauts and found that they grew under stress. Soil genesis on another world means a planned succession: "
        "microbes that consume the salts, crusts of algae, lichen and moss that bind the dust, and the first organic "
        "matter laid down year after year. The biophysicist Robert Haynes coined the word ecopoiesis for such a "
        "beginning of an ecosystem, and in 2004 James Graham described the terraforming of Mars as ecological "
        "succession on the scale of a planet.",
  quote='"It may be doubted whether there are many other animals which have played so important a part in the history '
        'of the world, as have these lowly organized creatures." - Charles Darwin',
  strategy='Soil Genesis brings the world project The Ecopoiesis Trials and the hand build Sow Lichen of the Martian '
           'workers',
  icon='A small clump of green moss and grey lichen growing on a broken red stone, a few grains of dark soil around '
       'it. Green, grey and rust red.')

T('TECH_HZ_ARTIFICIAL_LUNAR_ATMOSPHERE', name='Artificial Lunar Atmosphere', advisor='ADVISOR_SCIENCE',
  flavors='FLAVOR_SCIENCE:5;FLAVOR_GROWTH:3', effect='',
  quote_source='Galileo Galilei, Sidereus Nuncius (1610), trans. Edward Stafford Carlos, The Sidereal Messenger '
               '(1880); Project Gutenberg 46036',
  pedia="The Moon has almost no air. The traces of gas released at its surface escape quickly, and its weak gravity "
        "cannot hold them for the age of the solar system. In 1974 Richard Vondrak asked in Nature whether that would "
        "still be true if far more gas were released. He weighed the ways a lunar atmosphere is lost and concluded that "
        "above a certain density the losses become so slow that they no longer matter on a human time scale: an "
        "atmosphere would last for hundreds of years and more. An atmosphere that "
        "has to be topped up from time to time is no contradiction; every work of people must be maintained. A thin "
        "sky would soften the Moon's swings of heat and cold and still its dust, and once settlements roof its "
        "valleys, it would be the next step from living under domes to living under heaven.",
  quote='"The surface of the Moon is not perfectly smooth ... it is full of inequalities, uneven, full of hollows and '
        'protuberances, just like the surface of the Earth itself." - Galileo Galilei',
  strategy='Artificial Lunar Atmosphere brings the world project A Sky for the Moon',
  icon='The grey Moon seen in profile with a thin glowing blue band of atmosphere along its curved edge. Grey, white '
       'and pale blue.')

T('TECH_HZ_ATMOSPHERIC_FREEZE_OUT', name='Atmospheric Freeze-Out', advisor='ADVISOR_SCIENCE',
  flavors='FLAVOR_SCIENCE:5;FLAVOR_PRODUCTION:3', effect='',
  quote_source='Robert Frost, "Fire and Ice", Harper\'s Magazine (December 1920), in New Hampshire (Henry Holt, '
               '1923); public domain; text at poetryfoundation.org (fetched 2026-12-01)',
  pedia="At about 737 kelvin the surface of Venus is hotter than the melting point of lead, under an atmosphere of "
        "carbon dioxide with about ninety times the mass of Earth's air. Most plans for such a world add "
        "something to it. The plan Paul Birch published in 1991 in the Journal of the British Interplanetary Society "
        "takes something away: the light. A great shade at the point between Venus and the Sun where the pulls of the "
        "two balance would put the planet in shadow. In the cold the carbon dioxide would first condense, and below "
        "its triple point it would freeze and fall as dry ice. Birch proposed burying the frozen gas under insulation "
        "to keep it there, or even shipping it off the planet. What would remain is a world with a thin, cold sky, "
        "waiting for a gentler air to be made for it. It is one of the simplest plans for Venus: a planet made "
        "habitable by waiting in the dark.",
  quote='"Some say the world will end in fire, / Some say in ice." - Robert Frost',
  strategy='Atmospheric Freeze-Out brings the world project The Great Freeze-Out',
  icon='A large dark circular sunshade floating in front of a pale yellow planet, the planet\'s shadowed side dusted '
       'white with frost. Black, pale yellow and white.')


# ====================================================================================== EMIT
def read_tsv(path):
    lines = io.open(path, encoding='utf-8').read().splitlines()
    head = lines[0].split('\t')
    return [dict(zip(head, l.split('\t'))) for l in lines[1:] if l.strip()]


def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def text_entries():
    out = []
    for t in ORDER:
        d = TECHS[t]
        base = 'TXT_KEY_' + t
        out += [(base, d['name']), (base + '_PEDIA', d['pedia']), (base + '_QUOTE', d['quote']),
                (base + '_STRATEGY', d['strategy'] + '.')]
    return out


def gametext():
    L = ["<?xml version='1.0' encoding='UTF-8'?>",
         '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
         'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, v in text_entries():
        L += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % esc(v), '\t</TEXT>']
    L += ['</Civ4GameText>', '']
    return '\n'.join(L)


def techs_tsv():
    """The weave's author table (type advisor flavors effects quote_source - what weave_emit reads) plus, for the
    reader, the cell and prerequisites from TECH_PLAN_R12.tsv (name era column row cost or and required_by; the weave
    ignores these columns)."""
    plan = dict((r['type'], r) for r in read_tsv(PLAN)) if os.path.isfile(PLAN) else {}
    L = ['type\tadvisor\tflavors\teffects\tquote_source\tname\tera\tcolumn\trow\tcost\tor\tand\trequired_by']
    for t in ORDER:
        d = TECHS[t]
        p = plan.get(t, {})
        L.append('\t'.join([t, d['advisor'], d['flavors'], d['effect'], d['quote_source'], d['name'], p.get('era', ''),
                            p.get('x_new', ''), p.get('y', ''), p.get('cost', ''), p.get('or', ''), p.get('and', ''),
                            p.get('required_by', '')]))
    return '\n'.join(L) + '\n'


def art_tsv():
    L = ['id\tkind\tsubject\tbrief']
    for t in ORDER:
        d = TECHS[t]
        L.append('\t'.join(['hz_tech_' + t[len('TECH_HZ_'):].lower(), 'icon', '%s (technology)' % d['name'],
                            d['icon'] + ' ' + ART_TAIL]))
    return '\n'.join(L) + '\n'


def write(path, text):
    d = os.path.dirname(path)
    if not os.path.isdir(d):
        os.makedirs(d)
    io.open(path, 'w', encoding='ascii', newline='\n').write(text)


# ====================================================================================== CHECKS
def live_text_tags():
    """Every <Tag> of the live game's text files (core + modules, read only) and of every OTHER staged batch."""
    tags = {}
    roots = [os.path.join(MOD, 'Assets'), os.path.join(HZ, 'staging')]
    for root in roots:
        for dp, dn, fn in os.walk(root):
            if os.path.normcase(os.path.abspath(dp)).startswith(os.path.normcase(os.path.abspath(KT))):
                continue
            for f in fn:
                if not f.lower().endswith('.xml') or 'text' not in f.lower():
                    continue
                p = os.path.join(dp, f)
                try:
                    s = io.open(p, encoding='utf-8', errors='replace').read()
                except Exception:
                    continue
                s = re.sub(r'<!--.*?-->', '', s, flags=re.S)
                for k in re.findall(r'<Tag>\s*([^<\s]+)\s*</Tag>', s):
                    if k.startswith('TXT_KEY_TECH_HZ_'):
                        tags.setdefault(k, os.path.relpath(p, MOD))
    return tags


def checks():
    bad = []
    n_eff = 0
    for t in ORDER:
        d = TECHS[t]
        w = len(d['pedia'].split())
        if not 120 <= w <= 200:
            bad.append('%s: pedia has %d words (120-200)' % (t, w))
        q = d['quote']
        if not re.match(r'^".+" - [A-Z][^"]+$', q):
            bad.append('%s: quotation is not \'"..." - Author\'' % t)
        if len(q) > 220:
            bad.append('%s: quotation has %d characters (220 at most)' % (t, len(q)))
        st = d['strategy']
        if 'leads to' in st.lower() or st.count('.') > 1:
            bad.append('%s: strategy text' % t)
        if d['effect']:
            n_eff += 1
            if d['effect'].split(':')[0] not in EFFECT_WHITELIST:
                bad.append('%s: effect %s not on the whitelist' % (t, d['effect']))
        fl = [x.split(':') for x in d['flavors'].split(';')]
        if not 2 <= len(fl) <= 4 or any(not 1 <= int(v) <= 10 for k, v in fl):
            bad.append('%s: flavours %s' % (t, d['flavors']))
        if dict((k, int(v)) for k, v in fl).get('FLAVOR_MILITARY', 0) > 3:
            bad.append('%s: FLAVOR_MILITARY above 3' % t)
    if 3 * n_eff > len(ORDER):
        bad.append('%d of %d technologies carry an effect (a third at most)' % (n_eff, len(ORDER)))
    for k, v in text_entries():
        try:
            v.encode('ascii')
        except UnicodeEncodeError:
            bad.append('%s: not ASCII' % k)
        if '%' in v or '<' in v or '>' in v or '&' in v:
            bad.append('%s: forbidden character (percent sign or markup)' % k)
    for path in (TECHS_OUT, ART_OUT):
        pass
    # the plan and the published Type list
    if os.path.isfile(PLAN):
        plan = dict((r['type'], r) for r in read_tsv(PLAN) if r.get('round') == '12')
        for t in ORDER:
            if t not in plan:
                bad.append('%s is not a round-12 row of %s' % (t, os.path.basename(PLAN)))
            elif plan[t]['name'] != TECHS[t]['name']:
                bad.append('%s: name %r, the plan says %r' % (t, TECHS[t]['name'], plan[t]['name']))
        for t in plan:
            if t not in TECHS:
                bad.append('%s: in the plan but not in this batch' % t)
    else:
        bad.append('the plan %s is missing' % PLAN)
    if os.path.isfile(TYPES):
        pub = dict((r['type'], r) for r in read_tsv(TYPES))
        if sorted(pub) != sorted(ORDER):
            bad.append('the published Type list %s differs from this batch' % TYPES)
        for t, r in pub.items():
            if t in TECHS and r['name'] != TECHS[t]['name']:
                bad.append('%s: published name %r differs' % (t, r['name']))
            if os.path.isfile(PLAN) and t in plan and (r['column'] != plan[t]['x_new'] or r['row'] != plan[t]['y']):
                bad.append('%s: published cell (%s,%s) differs from the plan (%s,%s)' % (t, r['column'], r['row'],
                                                                                        plan[t]['x_new'], plan[t]['y']))
    tags = live_text_tags()
    clash = [(k, tags[k]) for k, v in text_entries() if k in tags]
    for k, where in clash:
        bad.append('text key %s already defined in %s' % (k, where))
    print('checked %d technologies, %d text keys (%d live / staged TXT_KEY_TECH_HZ_ keys scanned, %d clashes), '
          '%d with an effect' % (len(ORDER), len(text_entries()), len(tags), len(clash), n_eff))
    return bad


def main(argv):
    if '--check' not in argv:
        write(TEXT_OUT, gametext())
        write(TECHS_OUT, techs_tsv())
        write(ART_OUT, art_tsv())
        for src, dst in ROOT_COPIES.items():
            write(dst, io.open(src, encoding='ascii').read())
        print('wrote %s, %s, %s (+ copies at the batch root)' % (os.path.relpath(TEXT_OUT, KT), os.path.relpath(TECHS_OUT, KT),
                                                                os.path.relpath(ART_OUT, KT)))
    bad = checks()
    for b in bad:
        print('PROBLEM ' + b)
    print('gen_kt: %s' % ('OK' if not bad else '%d PROBLEMS' % len(bad)))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
