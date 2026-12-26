# -*- coding: utf-8 -*-
"""Batch NV (round 8 "Crescendo"): role promotion lines - nine lines of four ranks for the roles the mod's 334
promotion lines serve worst (counts: reach_nv.py, notes_NV.md).

ONE table (LINES below) holds every name, number and text; this script writes
  Modules\\Horizons\\Horizons_NV_CIV4PromotionLineInfos.xml
  Modules\\Horizons\\Horizons_NV_CIV4PromotionInfos.xml
  XML\\GameText\\Modules\\Horizons\\Horizons_NV_CIV4GameText.xml
  art_NV.tsv
  promos_NV.tsv            (the made-things table for the notes / coordinator)
Never hand-edit the XML.  python gen_nv.py
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
NV = os.path.dirname(HERE)

ROMAN = ['I', 'II', 'III', 'IV']
SPACE_HULLS = ['UNITCOMBAT_EARLY_SPACESHIP', 'UNITCOMBAT_SOLAR_SAIL_SPACESHIP', 'UNITCOMBAT_NUCLEAR_SPACESHIP',
               'UNITCOMBAT_ANTIMATTER_SPACESHIP', 'UNITCOMBAT_WORMHOLE_SPACESHIP']
COASTS = ['TERRAIN_COAST', 'TERRAIN_COAST_POLAR', 'TERRAIN_COAST_TROPICAL', 'TERRAIN_LAKE', 'TERRAIN_LAKE_SHORE']
SEAS = ['TERRAIN_COAST_DEEP', 'TERRAIN_COAST_DEEP_POLAR', 'TERRAIN_COAST_DEEP_TROPICAL', 'TERRAIN_SEA',
        'TERRAIN_SEA_POLAR', 'TERRAIN_SEA_TROPICAL', 'TERRAIN_OCEAN', 'TERRAIN_OCEAN_POLAR', 'TERRAIN_OCEAN_TROPICAL']


def tw(terrains, n):
    return [(t, n) for t in terrains]


# ---------------------------------------------------------------------------------------------------------------
# THE TABLE.  Per line: key (Type suffix), name, role, combats (line UnitCombatPrereqTypes, also rank I's own
# UnitCombats), not_on (line NotOnUnitCombatTypes), not_dom (line NotOnDomainTypes), ai (UnitAIs of the role's
# units, for verify_nv.py), art (emblem brief), ranks: tech + effects + pedia (shown through <Help>).
# Effect keys: moves vis withdraw capres capprob upkeep celeb xp heal_support heal_same heal_adj heal_neutral
# heal_enemy always_heal investigation revolt terrain_dbl feature_dbl terrain_work feature_work props aiw
# ---------------------------------------------------------------------------------------------------------------
LINES = [
    dict(key='ITINERANCY', name='Itinerancy', role='missionaries (and the inquisitor)',
         combats=['UNITCOMBAT_MISSIONARY'], not_on=[], not_dom=['DOMAIN_SEA', 'DOMAIN_AIR'], ai=['MISSIONARY', 'MERCHANT'],
         art='a pilgrim\'s staff with a small bundle tied at the top, standing on a winding road; warm ochre road, '
             'brown staff, pale sky',
         ranks=[
             dict(tech='TECH_SCRIPTURES', eff=dict(moves=1, aiw=20),
                  pedia='Teachers of a faith have always travelled the roads that trade and empire opened. In the third '
                        'century BC the Mauryan emperor Ashoka had his edicts cut into rock across India; the thirteenth '
                        'of them names five Greek kings, Antiochus, Ptolemy, Antigonus, Magas and Alexander, among the '
                        'rulers his dhamma had reached. Sri Lankan tradition holds that his son Mahinda carried the '
                        'teaching of the Buddha to the island and won over King Devanampiya Tissa.'),
             dict(tech='TECH_HZ_PILGRIMAGE',
                  eff=dict(feature_dbl=['FEATURE_FOREST', 'FEATURE_FOREST_ANCIENT', 'FEATURE_JUNGLE'], aiw=20),
                  pedia='Around 563 Columba and twelve companions crossed from Ireland and settled on the island of Iona. '
                        'When King Oswald of Northumbria asked Iona for a teacher, the monks sent Aidan, who became the '
                        'first bishop of Lindisfarne in 635. Bede wrote that Aidan went through town and country on '
                        'foot, never on horseback unless he had to, and talked with the people he met on the way.'),
             dict(tech='TECH_PRINTING_PRESS', eff=dict(capres=25, upkeep=-20, aiw=20),
                  pedia='The Jesuit Matteo Ricci reached Beijing in 1598, and in 1601 he was invited to the imperial '
                        'court. He had learned the language, aligned himself with the Confucian scholars and even took '
                        'up their dress, and he won his hearers with mathematics and with a great map of the world '
                        'printed in 1602. Accepted as a learned guest, a missionary could live and teach where a '
                        'stranger would have been turned away.'),
             dict(tech='TECH_STEAM_POWER', eff=dict(moves=1, aiw=20),
                  pedia='Steamships carried preachers farther in a month than their forerunners could walk in a year. '
                        'Swami Vivekananda left Bombay at the end of May 1893 and travelled through China, Japan and '
                        'Canada to Chicago, where on 11 September he addressed the World\'s Parliament of Religions. '
                        'Back in India he founded the Ramakrishna Mission in 1897.'),
         ]),
    dict(key='GROUNDWORK', name='Groundwork', role='land workers (rough ground)',
         combats=['UNITCOMBAT_WORKER', 'UNITCOMBAT_COMBAT_WORKER'], not_on=[], not_dom=['DOMAIN_SEA', 'DOMAIN_AIR'],
         ai=['WORKER'],
         art='a long-handled spade driven into dark wet earth, a coil of rope beside it; dark brown soil, iron grey, '
             'a strip of green bog grass',
         ranks=[
             dict(tech='TECH_ROAD_BUILDING',
                  eff=dict(terrain_work=tw(['TERRAIN_MARSH', 'TERRAIN_MUDDY'], 20), feature_work=[('FEATURE_SWAMP', 20)], aiw=20),
                  pedia='Roman road builders drove the Appian Way south from Rome from 312 BC, under the censor Appius '
                        'Claudius Caecus, and carried it straight across the malarial Pontine Marshes. A canal dug '
                        'beside the road through the marshes took travellers by barge; the poet Horace complained in '
                        'one of his Satires of a sleepless night on that canal boat, kept awake by frogs, mosquitoes '
                        'and the songs of the boatmen.'),
             dict(tech='TECH_HZ_CANAL_LOCKS',
                  eff=dict(terrain_work=tw(['TERRAIN_MARSH', 'TERRAIN_MUDDY', 'TERRAIN_ROCKY', 'TERRAIN_BADLAND'], 20), aiw=20),
                  pedia='The canal age gave the navvy his name: the labourers who dug the navigations of eighteenth-'
                        'century Britain. The Bridgewater Canal, planned by the Duke of Bridgewater and his agent John '
                        'Gilbert and engineered by James Brindley to carry coal from the Worsley mines to Manchester, '
                        'sent its first boat across the Barton Aqueduct on 17 July 1761.'),
             dict(tech='TECH_RAILROAD',
                  eff=dict(terrain_work=tw(['TERRAIN_ROCKY', 'TERRAIN_BADLAND', 'TERRAIN_JAGGED', 'TERRAIN_BARREN',
                                            'TERRAIN_SCRUB'], 20), feature_work=[('FEATURE_SWAMP', 20)], aiw=20),
                  pedia='At the height of railway building in Britain some 250,000 navvies were at work. Their hardest '
                        'test came early: to carry the Liverpool and Manchester Railway over the bog of Chat Moss, George '
                        'Stephenson floated the line on a bed of bound heather and branches, topped with tar and rubble, '
                        'and the first train crossed the moss in 1830.'),
             dict(tech='TECH_CIVIL_ENGINEERING',
                  eff=dict(moves=1, terrain_work=tw(['TERRAIN_JAGGED', 'TERRAIN_BARREN', 'TERRAIN_SCRUB',
                                                     'TERRAIN_MARSH', 'TERRAIN_MUDDY'], 20), aiw=20),
                  pedia='At the Culebra Cut, where the Panama Canal crosses the continental divide, the rock proved '
                        'weaker than the engineers had reckoned, and slides kept pouring back into the trench: of the more '
                        'than 76 million cubic metres the Americans dug out, about 23 million had slid in. Steam shovels '
                        'met in the cut on 20 May 1913, and the canal opened in 1914.'),
         ]),
    dict(key='WATERMEN', name='Watermen', role='sea workers (work boats)',
         combats=['UNITCOMBAT_SEA_WORKER'], not_on=[], not_dom=['DOMAIN_LAND', 'DOMAIN_AIR'], ai=['WORKER_SEA'],
         art='a small wooden rowing boat seen from above with two crossed oars and a coiled net in the bow; sea green '
             'water, warm wood brown, white rope',
         ranks=[
             dict(tech='TECH_FISHING', eff=dict(moves=1, aiw=20),
                  pedia='People have worked the water for as long as they have lived beside it. In Sakitari Cave on '
                        'Okinawa, archaeologists found fishhooks carved from sea-snail shell in a layer dated to about '
                        '23,000 years ago, among the oldest known anywhere, made by people living on an island once '
                        'thought too poor to support anyone at all.'),
             dict(tech='TECH_SEAFARING', eff=dict(terrain_work=tw(COASTS, 25), aiw=20),
                  pedia='Harbour works are as old as seafaring. At Alexandria the Ptolemies raised the Pharos, a '
                        'lighthouse that may have stood more than a hundred metres high, on the island at the harbour '
                        'mouth in the first half of the third century BC; ancient writers name Sostratus of Cnidus as '
                        'its architect.'),
             dict(tech='TECH_COMMERCIAL_WHALING', eff=dict(upkeep=-20, terrain_work=tw(SEAS, 25), aiw=20),
                  pedia='In the sixteenth century Basque crews sailed each summer to Red Bay on the coast of Labrador to '
                        'hunt right and bowhead whales in the Strait of Belle Isle, working from shore stations around '
                        'the harbour. The wreck of their ship San Juan, lost in 1565, still lies near Saddle Island, and '
                        'the whaling station became a World Heritage Site in 2013.'),
             dict(tech='TECH_HZ_OCEANOGRAPHY', eff=dict(moves=1, terrain_work=tw(COASTS, 25), aiw=20),
                  pedia='HMS Challenger left Portsmouth in December 1872 and came home in May 1876 after nearly 69,000 '
                        'nautical miles of sounding, dredging and sampling the deep sea; on 23 March 1875 her line found '
                        'bottom at 8,184 metres near the Mariana Trench. Her reports described thousands of species '
                        'unknown before and made the study of the oceans a science.'),
         ]),
    dict(key='CARAVANEER', name='Caravaneer', role='traders: caravans, supply trains, merchant ships',
         combats=['UNITCOMBAT_TRADE'], not_on=SPACE_HULLS, not_dom=['DOMAIN_AIR'],
         ai=['MERCHANT', 'EXPLORE_SEA', 'ATTACK_SEA'],
         art='the head and hump of a loaded camel in profile with a striped saddle bag; sand gold, deep red, '
             'night blue sky',
         ranks=[
             dict(tech='TECH_HZ_CARAVAN_TRADE',
                  eff=dict(terrain_dbl=['TERRAIN_DESERT', 'TERRAIN_DUNES', 'TERRAIN_SALT_FLATS'], capres=10, aiw=20),
                  pedia='Caravans carried frankincense, myrrh and spices from southern Arabia to the Mediterranean, and '
                        'for centuries the Nabataeans grew rich on the trade, which ran through their city of Petra on '
                        'its way to the port of Gaza. Their kingdom kept its independence until Rome annexed it in AD '
                        '106, under Trajan.'),
             dict(tech='TECH_INSURANCE', eff=dict(capres=15, upkeep=-10, aiw=20),
                  pedia='Merchants of Genoa and the other Italian ports were writing separate contracts of insurance for '
                        'ships and cargoes by the 1340s: for a premium paid in advance, an underwriter promised to make '
                        'good a loss on the voyage. A merchant who could insure a venture could afford to risk it.'),
             dict(tech='TECH_BANKING', eff=dict(upkeep=-20, aiw=20),
                  pedia='The Medici bank, usually dated from 1397, when Giovanni di Bicci de\' Medici moved it to '
                        'Florence, made most of its money by selling bills of exchange: a merchant paid in at one branch '
                        'and his agent collected at another, in Bruges, London, Venice or Avignon, without carrying '
                        'coin along the road.'),
             dict(tech='TECH_HZ_CONTAINERIZATION', eff=dict(moves=1, aiw=20),
                  pedia='On 26 April 1956 the Ideal X, a ship of Malcom McLean\'s Pan-Atlantic Steamship Company, carried '
                        '58 containers from Port Newark to Houston. Within a generation the standard steel box, lifted '
                        'whole from truck to ship to train, had changed the way the world moves its goods.'),
         ]),
    dict(key='TRIAGE', name='Triage', role='healers (health care units)',
         combats=['UNITCOMBAT_HEALTH_CARE'], not_on=[], not_dom=[], ai=['HEALER', 'PROPERTY_CONTROL', 'RESERVE'],
         art='a white stretcher seen at an angle with a red cross on its canvas; white, red, olive green',
         ranks=[
             dict(tech='TECH_ANCIENT_MEDICINE', eff=dict(heal_support=1, aiw=20),
                  pedia='Rome\'s legions built hospitals into their fortresses. At Inchtuthil in Scotland, a fortress '
                        'raised in AD 82 or 83 and given up within a few years, the hospital, the valetudinarium, '
                        'covered some 5,000 square metres: room to care for the sick and wounded of a whole legion at '
                        'once.'),
             dict(tech='TECH_BATTLEFIELD_MEDICINE', eff=dict(moves=1, aiw=20),
                  pedia='Dominique Jean Larrey, surgeon with the French Army of the Rhine from 1792, turned light '
                        'horse-artillery carriages into ambulances volantes, flying ambulances that reached the wounded '
                        'during the fighting instead of after it. He also laid down the rule that the wounded be treated '
                        'in the order their injuries demanded, whatever their rank or nation: the beginning of triage.'),
             dict(tech='TECH_HZ_GERM_THEORY',
                  eff=dict(heal_same=5, props=[('PROPERTY_DISEASE', -1)], aiw=20),
                  pedia='Florence Nightingale reached the army hospital at Scutari early in November 1854; that winter '
                        'far more soldiers died there of disease than of wounds. After the Sanitary Commission arrived in '
                        'March 1855, flushed out the sewers and improved the ventilation, the death rate fell sharply, '
                        'and Nightingale spent years showing why, with statistics and diagrams.'),
             dict(tech='TECH_VERTICAL_FLIGHT', eff=dict(heal_support=1, heal_adj=5, aiw=20),
                  pedia='In April 1944, in Burma, Lieutenant Carter Harman of the 1st Air Commando Group flew a Sikorsky '
                        'YR-4B helicopter into enemy-held country and lifted out a downed pilot and wounded soldiers one '
                        'at a time, the first rescue of its kind in combat. Helicopter evacuation of the wounded, '
                        'medevac, grew from missions like his.'),
         ]),
    dict(key='STROLLING_PLAYERS', name='Strolling Players', role='entertainers and the pack\'s touring troupes',
         combats=['UNITCOMBAT_ENTERTAINER'], not_on=SPACE_HULLS, not_dom=['DOMAIN_AIR'],
         ai=['PROPERTY_CONTROL', 'MERCHANT'],
         art='a painted theatre wagon wheel with a comic mask hung on its rim; bright red and gold, dark wood',
         ranks=[
             dict(tech='TECH_DRAMA', eff=dict(moves=1, aiw=20),
                  pedia='In the Hellenistic world, actors, singers and musicians formed the Artists of Dionysus, '
                        'associations attested from the 270s BC that cities and kings hired to stage whole festivals. '
                        'Around 279 BC a decree at Delphi granted them freedom from seizure, so that a company could '
                        'travel from festival to festival in safety.'),
             dict(tech='TECH_HZ_OPERA', eff=dict(upkeep=-20, capres=20, aiw=20),
                  pedia='The commedia dell\'arte company I Gelosi, active from 1569 to 1604, was the first troupe of '
                        'players to enjoy noble patronage. When it set out for France in 1577 at the request of King '
                        'Henry III, Huguenot soldiers captured the actors on the road, and the king paid their ransom.'),
             dict(tech='TECH_RAILROAD', eff=dict(celeb=1, aiw=20),
                  pedia='In 1850 the Swedish soprano Jenny Lind sailed to America for a tour managed by the showman '
                        'P. T. Barnum. She sang 93 concerts under his management and earned about 350,000 dollars, most '
                        'of which she gave to charities, above all to free schools in Sweden.'),
             dict(tech='TECH_RADIO', eff=dict(celeb=1, moves=1, aiw=20),
                  pedia='On 28 November 1925 the Nashville station WSM broadcast a barn dance with the fiddler Uncle '
                        'Jimmy Thompson. Renamed the Grand Ole Opry, the show was heard in nearly thirty states once '
                        'WSM was broadcasting at 50,000 watts in the 1930s, and performers became famous in towns they '
                        'had never visited.'),
         ]),
    dict(key='FIELDCRAFT', name='Fieldcraft', role='hunters',
         combats=['UNITCOMBAT_HUNTER'], not_on=[], not_dom=['DOMAIN_SEA', 'DOMAIN_AIR'], ai=['HUNTER', 'WORKER'],
         art='a single animal track pressed into mud beside a broken grass stem; earth brown, moss green, a touch of '
             'bone white',
         ranks=[
             dict(tech='TECH_TRACKING', eff=dict(heal_neutral=10, heal_enemy=5, aiw=20),
                  pedia='At Schoningen in Lower Saxony, excavators working between 1994 and 1999 found wooden throwing '
                        'spears on an ancient lakeshore among the bones of butchered horses; the different datings place '
                        'them between about 300,000 and 200,000 years ago. Hunters who could kill, butcher and camp where '
                        'the herds came to drink could live for long seasons far from any home.'),
             dict(tech='TECH_ARCHERY', eff=dict(withdraw=15, aiw=20),
                  pedia='Small stone points from Sibudu Cave in KwaZulu-Natal, about 64,000 years old, carry the impact '
                        'damage and the traces of resin glue of arrowheads fixed to shafts. A bow let a hunter strike '
                        'from a distance and get clear of an animal that turned on him.'),
             dict(tech='TECH_WILDLIFE_CONSERVATION', eff=dict(xp=25, aiw=20),
                  pedia='Yellowstone, the first national park, was set aside on 1 March 1872, yet poaching went on '
                        'unchecked until the United States Army took over its protection in 1886, and only the Park '
                        'Protection Act of 1894 gave the park\'s wildlife the force of law. Knowing the country and its '
                        'animals became a calling of its own.'),
             dict(tech='TECH_HZ_CONSERVATION_BIOLOGY', eff=dict(always_heal=1, vis=1, aiw=20),
                  pedia='In the early 1960s the brothers Frank and John Craighead began fitting Yellowstone\'s grizzly '
                        'bears with radio collars, so that a bear could be followed day and night without being seen. '
                        'Their study, which ran until 1971, laid the ground for protecting the grizzly as a threatened '
                        'species.'),
         ]),
    dict(key='CONSTABULARY', name='Constabulary', role='police and wardens (law enforcement units)',
         combats=['UNITCOMBAT_LAW_ENFORCEMENT'], not_on=[], not_dom=['DOMAIN_SEA'],
         ai=['PROPERTY_CONTROL', 'INVESTIGATOR', 'CITY_DEFENSE'],
         art='a brass police whistle on a short chain crossed with an unlit hand lantern; brass gold, navy blue, '
             'a warm lamp glow',
         ranks=[
             dict(tech='TECH_LAW_ENFORCEMENT',
                  eff=dict(props=[('PROPERTY_CRIME', -1), ('PROPERTY_FLAMMABILITY', -1)], aiw=20),
                  pedia='In AD 6 Augustus created the vigiles of Rome: seven cohorts, paid for by a tax on the sale of '
                        'slaves, who fought the fires of the city and walked its streets at night as a watch, arresting '
                        'thieves and robbers.'),
             dict(tech='TECH_WARRANTS_AND_DECREES', eff=dict(investigation=5, aiw=20),
                  pedia='In 1749 the London magistrate Henry Fielding gathered six men at his court in Bow Street to '
                        'pursue and arrest offenders: the Bow Street Runners. Built up by his brother and successor John '
                        'Fielding, they kept the peace of London until they were disbanded in 1839.'),
             dict(tech='TECH_DEPUTIZATION', eff=dict(revolt=10, capprob=10, aiw=20),
                  pedia='Robert Peel, as Home Secretary, carried the Metropolitan Police Act of 1829, and on 29 September '
                        '1829 the first constables of the new force appeared on the streets of London under two joint '
                        'commissioners, Charles Rowan and Richard Mayne. For the first time the peace of the capital was '
                        'kept by one paid force on regular patrol.'),
             dict(tech='TECH_RADIO', eff=dict(moves=1, aiw=20),
                  pedia='On 7 April 1928 the Detroit Police Department began regular one-way radio dispatch to its patrol '
                        'cars, on a receiver developed by Patrolman Kenneth Cox and the engineering student Robert Batts. '
                        'Response times fell, arrests rose, and radio dispatch soon became standard police practice.'),
         ]),
    dict(key='WAYFINDING', name='Wayfinding', role='explorers by land and sea (not hunters)',
         combats=['UNITCOMBAT_EXPLORER'], not_on=['UNITCOMBAT_HUNTER'], not_dom=['DOMAIN_AIR'],
         ai=['EXPLORE', 'EXPLORE_SEA'],
         art='a compass rose drawn over a fragment of an old chart with a dotted route line; parchment cream, ink '
             'black, a red route',
         ranks=[
             dict(tech='TECH_EXPLORATION', eff=dict(vis=1, aiw=20),
                  pedia='About 325 BC the Greek navigator Pytheas of Massalia sailed around much of Britain and on toward '
                        'a land he called Thule, six days\' sailing to the north. He is the first person on record to '
                        'describe the midnight sun and the polar ice, and his account is the earliest known to link the '
                        'tides to the moon.'),
             dict(tech='TECH_CARTOGRAPHY', eff=dict(heal_neutral=10, aiw=20),
                  pedia='Ibn Battuta left Tangier in June 1325 and did not come home for twenty-four years, by which time '
                        'he had travelled about 117,000 kilometres. In the towns of Anatolia he was taken in by the '
                        'fityan, brotherhoods devoted to welcoming travellers, and he stayed in their hospices in more '
                        'than twenty-five towns.'),
             dict(tech='TECH_NAVIGATION', eff=dict(moves=1, aiw=20),
                  pedia='The fleet of Ferdinand Magellan left Spain on 20 September 1519 with five ships and about 270 '
                        'men. On 6 September 1522 the last of them, the Victoria under Juan Sebastian Elcano, came home '
                        'to Sanlucar de Barrameda with 18 men aboard, the first ship known to have sailed around the '
                        'world.'),
             dict(tech='TECH_HZ_SATELLITE_NAVIGATION', eff=dict(vis=1, aiw=20),
                  pedia='The first experimental GPS satellite was launched in 1978, and in April 1995 the United States '
                        'Air Force declared the system fully operational. A receiver small enough to carry could now fix '
                        'its own position anywhere on Earth from the timed signals of the satellites overhead.'),
         ]),
]

# ---------------------------------------------------------------------------------------------------------------
# XML emission (tag order = the order live promotions use them; the loader reads by name)
# ---------------------------------------------------------------------------------------------------------------
SIMPLE = [  # (effect key, XML tag) in emission order
    ('heal_support', 'iNumHealSupport'), ('always_heal', 'bAlwaysHeal'), ('vis', 'iVisibilityChange'),
    ('moves', 'iMovesChange'), ('withdraw', 'iWithdrawalChange'), ('upkeep', 'iUpkeepModifier'),
    ('capprob', 'iCaptureProbabilityModifierChange'), ('capres', 'iCaptureResistanceModifierChange'),
    ('investigation', 'iInvestigationChange'), ('celeb', 'iCelebrityHappy'), ('heal_enemy', 'iEnemyHealChange'),
    ('heal_neutral', 'iNeutralHealChange'), ('heal_same', 'iSameTileHealChange'), ('heal_adj', 'iAdjacentTileHealChange'),
    ('revolt', 'iRevoltProtection'), ('xp', 'iExperiencePercent'),
]
KNOWN_EFFECTS = set(k for k, _ in SIMPLE) | set(['terrain_dbl', 'feature_dbl', 'terrain_work', 'feature_work', 'props', 'aiw'])


def ptype(line, n):
    return 'PROMOTION_HZ_%s%d' % (line['key'], n)


def art_id(line, n):
    return 'hz_promo_%s%d' % (line['key'].lower(), n)


def button(line, n):
    return 'Art/Interface/Buttons/Horizons/%s.dds' % art_id(line, n)


def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def promo_xml(line, n, r):
    e = r['eff']
    for k in e:
        assert k in KNOWN_EFFECTS, (line['key'], n, k)
    t = ptype(line, n)
    o = ['\t\t<PromotionInfo>', '\t\t\t<Type>%s</Type>' % t,
         '\t\t\t<Description>TXT_KEY_%s</Description>' % t,
         '\t\t\t<Help>TXT_KEY_%s_PEDIA</Help>' % t,
         '\t\t\t<Sound>AS2D_IF_LEVELUP</Sound>']
    if n > 1:
        o.append('\t\t\t<PromotionPrereq>%s</PromotionPrereq>' % ptype(line, n - 1))
    o.append('\t\t\t<TechPrereq>%s</TechPrereq>' % r['tech'])
    if 'heal_support' in e:
        o.append('\t\t\t<iNumHealSupport>%d</iNumHealSupport>' % e['heal_support'])
    o.append('\t\t\t<PromotionLine>PROMOTIONLINE_HZ_%s</PromotionLine>' % line['key'])
    o.append('\t\t\t<iLinePriority>%d</iLinePriority>' % n)
    for k, tag in SIMPLE:
        if k == 'heal_support' or k not in e:
            continue
        o.append('\t\t\t<%s>%d</%s>' % (tag, e[k], tag))
    if 'terrain_dbl' in e:
        o.append('\t\t\t<TerrainDoubleMoves>')
        for x in e['terrain_dbl']:
            o += ['\t\t\t\t<TerrainDoubleMove>', '\t\t\t\t\t<TerrainType>%s</TerrainType>' % x,
                  '\t\t\t\t\t<bTerrainDoubleMove>1</bTerrainDoubleMove>', '\t\t\t\t</TerrainDoubleMove>']
        o.append('\t\t\t</TerrainDoubleMoves>')
    if 'feature_dbl' in e:
        o.append('\t\t\t<FeatureDoubleMoves>')
        for x in e['feature_dbl']:
            o += ['\t\t\t\t<FeatureDoubleMove>', '\t\t\t\t\t<FeatureType>%s</FeatureType>' % x,
                  '\t\t\t\t\t<bFeatureDoubleMove>1</bFeatureDoubleMove>', '\t\t\t\t</FeatureDoubleMove>']
        o.append('\t\t\t</FeatureDoubleMoves>')
    if 'terrain_work' in e:
        o.append('\t\t\t<TerrainWorks>')
        for x, v in e['terrain_work']:
            o += ['\t\t\t\t<TerrainWork>', '\t\t\t\t\t<TerrainType>%s</TerrainType>' % x,
                  '\t\t\t\t\t<iTerrainWork>%d</iTerrainWork>' % v, '\t\t\t\t</TerrainWork>']
        o.append('\t\t\t</TerrainWorks>')
    if 'feature_work' in e:
        o.append('\t\t\t<FeatureWorks>')
        for x, v in e['feature_work']:
            o += ['\t\t\t\t<FeatureWork>', '\t\t\t\t\t<FeatureType>%s</FeatureType>' % x,
                  '\t\t\t\t\t<iFeatureWork>%d</iFeatureWork>' % v, '\t\t\t\t</FeatureWork>']
        o.append('\t\t\t</FeatureWorks>')
    if n == 1:   # own UnitCombats on rank I: makes CvUnitInfo::canAcquireExperience true for the role (notes_NV.md)
        o.append('\t\t\t<UnitCombats>')
        for c in line['combats']:
            o += ['\t\t\t\t<UnitCombat>', '\t\t\t\t\t<UnitCombatType>%s</UnitCombatType>' % c,
                  '\t\t\t\t\t<bUnitCombat>1</bUnitCombat>', '\t\t\t\t</UnitCombat>']
        o.append('\t\t\t</UnitCombats>')
    if 'aiw' in e:
        o.append('\t\t\t<AIWeightbyUnitCombatTypes>')
        for c in line['combats']:
            o += ['\t\t\t\t<AIWeightbyUnitCombatType>', '\t\t\t\t\t<UnitCombatType>%s</UnitCombatType>' % c,
                  '\t\t\t\t\t<iAIWeight>%d</iAIWeight>' % e['aiw'], '\t\t\t\t</AIWeightbyUnitCombatType>']
        o.append('\t\t\t</AIWeightbyUnitCombatTypes>')
    if 'props' in e:
        o.append('\t\t\t<PropertyManipulators>')
        for p, v in e['props']:
            o += ['\t\t\t\t<PropertySource>', '\t\t\t\t\t<PropertySourceType>PROPERTYSOURCE_CONSTANT</PropertySourceType>',
                  '\t\t\t\t\t<PropertyType>%s</PropertyType>' % p, '\t\t\t\t\t<GameObjectType>GAMEOBJECT_CITY</GameObjectType>',
                  '\t\t\t\t\t<RelationType>RELATION_SAME_PLOT</RelationType>',
                  '\t\t\t\t\t<iAmountPerTurn>%d</iAmountPerTurn>' % v, '\t\t\t\t</PropertySource>']
        o.append('\t\t\t</PropertyManipulators>')
    o.append('\t\t\t<Button>%s</Button>' % button(line, n))
    o.append('\t\t</PromotionInfo>')
    return o


def line_xml(line):
    o = ['\t\t<PromotionLineInfo>', '\t\t\t<Type>PROMOTIONLINE_HZ_%s</Type>' % line['key'],
         '\t\t\t<Description>TXT_KEY_PROMOTIONLINE_HZ_%s</Description>' % line['key'],
         '\t\t\t<Button>%s</Button>' % button(line, 1), '\t\t\t<UnitCombatPrereqTypes>']
    o += ['\t\t\t\t<UnitCombatPrereqType>%s</UnitCombatPrereqType>' % c for c in line['combats']]
    o.append('\t\t\t</UnitCombatPrereqTypes>')
    if line['not_on']:
        o.append('\t\t\t<NotOnUnitCombatTypes>')
        o += ['\t\t\t\t<NotOnUnitCombatType>%s</NotOnUnitCombatType>' % c for c in line['not_on']]
        o.append('\t\t\t</NotOnUnitCombatTypes>')
    if line['not_dom']:
        o.append('\t\t\t<NotOnDomainTypes>')
        o += ['\t\t\t\t<DomainType>%s</DomainType>' % d for d in line['not_dom']]
        o.append('\t\t\t</NotOnDomainTypes>')
    o.append('\t\t</PromotionLineInfo>')
    return o


def effect_words(line, e):
    w = []
    names = dict(moves='+%d move', vis='+%d visibility', withdraw='+%d percent withdrawal',
                 capres='+%d percent capture resistance', capprob='+%d percent capture chance',
                 upkeep='%d percent upkeep', celeb='+%d happiness in the city it stands in', xp='+%d percent experience',
                 heal_support='+%d unit healed per turn', heal_same='+%d heal on its plot', heal_adj='+%d heal on adjacent plots',
                 heal_neutral='+%d heal in neutral land', heal_enemy='+%d heal in enemy land', always_heal='heals after moving',
                 investigation='+%d investigation', revolt='+%d percent revolt protection')
    for k, _ in SIMPLE:
        if k in e:
            w.append((names[k] % e[k]) if '%' in names[k] else names[k])
    if 'terrain_dbl' in e:
        w.append('double move on ' + '/'.join(x.replace('TERRAIN_', '').lower() for x in e['terrain_dbl']))
    if 'feature_dbl' in e:
        w.append('double move in ' + '/'.join(x.replace('FEATURE_', '').lower() for x in e['feature_dbl']))
    if 'terrain_work' in e:
        w.append('+%d percent work on %d terrains' % (e['terrain_work'][0][1], len(e['terrain_work'])))
    if 'feature_work' in e:
        w.append('+%d percent work in ' % e['feature_work'][0][1] + '/'.join(x.replace('FEATURE_', '').lower() for x, _ in e['feature_work']))
    if 'props' in e:
        w.append(', '.join('%s %+d per turn in the city' % (p.replace('PROPERTY_', '').lower(), v) for p, v in e['props']))
    return '; '.join(w)


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        f.write(text)


def main():
    head = "<?xml version='1.0' encoding='UTF-8'?>\n<!-- Horizons module, batch NV (round 8): role promotion lines - " \
           "nine lines of four ranks for missionaries, land and sea workers, traders, healers, entertainers and troupes, " \
           "hunters, police and explorers. Written by HorizonsDev/staging/NV/_work/gen_nv.py - do not edit by hand -->\n"
    lines = [head + '<Civ4PromotionLineInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4UnitSchema.xml">', '\t<PromotionLineInfos>']
    for L in LINES:
        lines += line_xml(L)
    lines += ['\t</PromotionLineInfos>', '</Civ4PromotionLineInfos>', '']
    write(os.path.join(NV, 'Modules', 'Horizons', 'Horizons_NV_CIV4PromotionLineInfos.xml'), '\n'.join(lines))

    promos = [head + '<Civ4PromotionInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4UnitSchema.xml">', '\t<PromotionInfos>']
    for L in LINES:
        for i, r in enumerate(L['ranks'], 1):
            promos += promo_xml(L, i, r)
    promos += ['\t</PromotionInfos>', '</Civ4PromotionInfos>', '']
    write(os.path.join(NV, 'Modules', 'Horizons', 'Horizons_NV_CIV4PromotionInfos.xml'), '\n'.join(promos))

    texts = []
    for L in LINES:
        texts.append(('TXT_KEY_PROMOTIONLINE_HZ_%s' % L['key'], '%s Promotion Line' % L['name']))
        for i, r in enumerate(L['ranks'], 1):
            t = ptype(L, i)
            texts.append(('TXT_KEY_%s' % t, '%s %s' % (L['name'], ROMAN[i - 1])))
            texts.append(('TXT_KEY_%s_PEDIA' % t, r['pedia']))
    gt = ["<?xml version='1.0' encoding='UTF-8'?>",
          '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
          'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, v in texts:
        gt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % esc(v), '\t</TEXT>']
    gt += ['</Civ4GameText>', '']
    write(os.path.join(NV, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_NV_CIV4GameText.xml'), '\n'.join(gt))

    art = ['id\tkind\tsubject\tbrief']
    for L in LINES:
        for i, r in enumerate(L['ranks'], 1):
            art.append('%s\tpromo\t%s %s (promotion, %s)\t%s. Rank %s of 4: show %d small %s pip%s in the lower right '
                       'corner, the same emblem on all four ranks. One bold emblem that reads at 32 pixels; no text.'
                       % (art_id(L, i), L['name'], ROMAN[i - 1], L['role'], L['art'][0].upper() + L['art'][1:], ROMAN[i - 1],
                          i, 'gold', '' if i == 1 else 's'))
    write(os.path.join(NV, 'art_NV.tsv'), '\n'.join(art) + '\n')

    tab = ['promotion\tname\tline\trank\ttech\tqualifies (line)\teffect']
    for L in LINES:
        for i, r in enumerate(L['ranks'], 1):
            tab.append('%s\t%s %s\tPROMOTIONLINE_HZ_%s\t%d\t%s\t%s%s\t%s' % (
                ptype(L, i), L['name'], ROMAN[i - 1], L['key'], i, r['tech'], ','.join(L['combats']),
                (' minus ' + ','.join(L['not_on'])) if L['not_on'] else '', effect_words(L, r['eff'])))
    write(os.path.join(NV, 'promos_NV.tsv'), '\n'.join(tab) + '\n')
    print('lines %d, promotions %d, texts %d, art rows %d' % (len(LINES), sum(len(L['ranks']) for L in LINES), len(texts), len(art) - 1))


if __name__ == '__main__':
    main()
