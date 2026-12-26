# -*- coding: ascii -*-
"""Generator for Horizons round 7 "Tapestry", batch TC - the thread "the Chart" (maps, travel, position).

    python gen_tc.py      writes every staged file of the batch from the ONE table below and prints a short self-check

Written from here (nothing is edited by hand except notes_TC.md):
    ..\\techs_TC.tsv, ..\\art_TC.tsv, ..\\rehome_TC.tsv, ..\\gp_names_TC.tsv, ..\\hints_TC.json
    ..\\Modules\\Horizons\\Horizons_TC_CIV4BuildingInfos.xml
    ..\\XML\\GameText\\Modules\\Horizons\\Horizons_TC_CIV4GameText.xml
"""
import io, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)                                       # ...\staging\TC
OUT_B = os.path.join(ROOT, 'Modules', 'Horizons', 'Horizons_TC_CIV4BuildingInfos.xml')
OUT_T = os.path.join(ROOT, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_TC_CIV4GameText.xml')


def clean(s):
    return ' '.join(s.split())


# ====================================================================================================== THE TABLE
# ---------------------------------------------------------------- technologies (Types, names: TECH_PLAN_R7.tsv)
TECHS = [
    dict(type='TECH_HZ_WAYFINDING', name='Wayfinding', advisor='ADVISOR_GROWTH',
         flavors='FLAVOR_GROWTH:4;FLAVOR_GOLD:3;FLAVOR_SCIENCE:2', effects='bGoodyTech:1',
         quote='"How shall we account for this nation\'s having spread itself, in so many detached islands, so widely '
               'disjoined from each other, in every quarter of the Pacific Ocean!" - James Cook',
         quote_source='James Cook, A Voyage to the Pacific Ocean (London, 1784), vol. 2, pp. 250-251, chapter on Atooi (Kauai) and the '
                      'Sandwich Islands, early 1778 (the published text, edited by John Douglas from Cook\'s journal); also quoted in '
                      'A. Crowe, Pathway of the Birds (2018), p. 236',
         icon=('A star compass of shells and stones', 'A ring of white cowrie shells laid on dark sand around a small outrigger '
               'canoe, with one bright star rising over the ring: the Pacific star compass. Sand brown, shell white, night blue; '
               'the ring of shells and the single star must read at 48 pixels.'),
         pedia="""Wayfinding is the art of crossing open ocean without instruments. Its masters were the navigators of the
         Pacific. From about 1300 BC the makers of Lapita pottery sailed east from the Bismarck Archipelago, reaching Tonga and
         Samoa within a few centuries; their Polynesian descendants went on to the Cook and Society Islands, then to Hawaii,
         Easter Island and New Zealand. A navigator steered by the rising and setting points of memorised stars, read the
         long ocean swells against the hull, watched for land birds that fly out to fish and return to land at night, and
         noted clouds standing over unseen islands. The knowledge was taught by word of mouth and held in chants. When James
         Cook met the Raiatean navigator Tupaia in 1769, Tupaia drew him a chart of the islands within about 3,200
         kilometres of his home. Wayfinding grew out of the first sailing craft and made the long-distance seafaring of the next
         age possible. In the twentieth century navigators such as Mau Piailug of Satawal taught it again to a new generation
         of voyagers.""",
         strategy="""Wayfinding opens the Wayfinders' Lodge, which trains better sailors in coastal cities, and the marae of
         Taputapuatea. It may also be learned from a goody hut."""),
    dict(type='TECH_HZ_GEOGRAPHY', name='Geography', advisor='ADVISOR_SCIENCE',
         flavors='FLAVOR_SCIENCE:5;FLAVOR_GOLD:3', effects='',
         quote='"The science of Geography, which I now propose to investigate, is, I think, quite as much as any other '
               'science, a concern of the philosopher." - Strabo',
         quote_source='Strabo, Geography 1.1.1 (written about AD 20), Loeb Classical Library vol. I, 1917, translation by H. L. Jones '
                      '(text checked on penelope.uchicago.edu, LacusCurtius)',
         icon=('A globe of the known world on a gnomon', 'A small bronze globe showing only the inhabited world of the ancients as a '
               'band of land, set on a vertical rod that casts a sharp shadow. Bronze and parchment yellow on deep blue; the '
               'globe and its shadow-casting rod must read at 48 pixels.'),
         pedia="""Geography, the written description of the Earth, became a science among the Greeks. Eratosthenes of Cyrene,
         who ran the library at Alexandria in the third century BC, coined the word, measured the size of the globe from the
         angle of the noon sun at Syene and Alexandria, and drew a map of the inhabited world on lines of latitude and
         longitude. Around the time of Augustus, Strabo wrote a Geography in seventeen books describing the lands, peoples and
         products from Iberia to India for statesmen and generals. In the second century AD Claudius Ptolemy gave coordinates
         for some eight thousand places and explained how to draw them on a map. In China, Pei Xiu set out rules for scale,
         direction and distance in the third century. Geography grew from the calendar-makers' study of the sun and stars and
         fed straight into the geocentric astronomy of Ptolemy; travellers, merchants and armies have carried its books ever
         since.""",
         strategy="""Geography brings the Geographers' School and the Mansio, a road station for travellers, and the Tabula
         Peutingeriana, a wonder of roads and trade."""),
    dict(type='TECH_HZ_PILGRIMAGE', name='Pilgrimage', advisor='ADVISOR_RELIGION',
         flavors='FLAVOR_RELIGION:5;FLAVOR_CULTURE:3;FLAVOR_GOLD:2', effects='',
         quote='"Thanne longen folk to goon on pilgrimages, and palmeres for to seken straunge strondes." - Geoffrey Chaucer',
         quote_source='Geoffrey Chaucer, The Canterbury Tales, General Prologue, lines 12-13 (about 1387-1400); text as quoted in '
                      'Wikipedia "General Prologue"',
         icon=('A pilgrim staff with a scallop shell and a water gourd', 'A tall wooden walking staff with a gourd water bottle '
               'tied to it and a white scallop shell hanging from the top. Warm wood brown, shell white, dusty road ochre; the '
               'staff and shell must read at 48 pixels.'),
         pedia="""Pilgrimage, the journey to a holy place, is shared by nearly every faith. In the late fourth century a
         woman named Egeria travelled from the far west of the Roman Empire to Jerusalem, Sinai and Edessa and wrote down what
         she saw. Faxian walked from China to the sites of the Buddha's life between 399 and 412, and Xuanzang followed him two
         centuries later. Every Muslim who can is bound to make the Hajj to Mecca, and from the ninth century Christians walked
         to the shrine of Saint James at Santiago de Compostela. In Japan the circuit of eighty-eight temples on Shikoku is
         linked to the monk Kukai. Pilgrims needed roads, bridges, hostels, guidebooks and safe conduct, and the towns along
         the way sold them food, lodging and souvenirs. Pilgrimage grew out of the organised churches and orders of the Middle
         Ages; many of its hospices grew into hospitals, and its knightly orders guarded the roads.""",
         strategy="""Pilgrimage opens the Pilgrim Hospice and the Pilgrim Badge Workshop, which bring visitors, contentment
         and gold to cities on the great roads."""),
    dict(type='TECH_HZ_MAP_PROJECTION', name='Map Projection', advisor='ADVISOR_SCIENCE',
         flavors='FLAVOR_SCIENCE:5;FLAVOR_GOLD:4', effects='',
         quote='"To spread on a plane the surface of the sphere in such a way that the positions of places shall correspond on '
               'all sides with each other." - Gerardus Mercator',
         quote_source='Gerardus Mercator, legend 3 of his world map, Duisburg 1569 ("Firstly, to spread ..."), English translation '
                      'as given in Wikipedia "Mercator 1569 world map"; the sentence goes on: "both in so far as true direction and '
                      'distance are concerned" - quoted to its first clause',
         icon=('A sea chart with a straight rhumb line', 'A square sea chart with a grid of meridians and parallels that widen '
               'towards the top, crossed by one bold straight red line from corner to corner, a small compass rose at one end. '
               'Parchment cream, ink black, red; the grid and the straight line must read at 48 pixels.'),
         pedia="""A map projection is a rule for laying the curved surface of the Earth onto a flat sheet. No flat map can be
         true in every respect, so each projection chooses what to keep. Ptolemy had described two projections in the second
         century, but the great problem arrived with ocean navigation: a ship holding one compass bearing follows a curve on
         the globe, and the plane charts of the day could not show it. In 1569 Gerardus Mercator, working at Duisburg,
         published a world map in eighteen sheets on which the parallels were spaced ever wider towards the poles, so that every
         line of constant bearing became a straight line. Thirty years later the English mathematician Edward Wright published
         tables that let any chart-maker construct it. Map projection grew from the astrolabe and the portolan charts of the
         cartographers, and it made scientific navigation possible. Equal-area, conformal and azimuthal projections followed
         for atlases, surveys and air routes.""",
         strategy="""Map Projection opens the Chart House, which sends ships out with better charts, and the Casa de
         Contratacion, the chart office of an ocean empire."""),
    dict(type='TECH_HZ_GEODESY', name='Geodesy', advisor='ADVISOR_SCIENCE',
         flavors='FLAVOR_SCIENCE:6;FLAVOR_PRODUCTION:3;FLAVOR_MILITARY:2', effects='',
         quote='"The Figure of the Earth, determined by the observations of Messieurs Maupertuis, Clairaut, Camus, Le Monnier '
               'and of the Abbe Outhier, accompanied by M. Celsius." - Maupertuis',
         quote_source='Title page of Maupertuis\'s report on the Lapland expedition, La Figure de la Terre (Paris, 1738); French '
                      'title as given in Wikipedia "Pierre Louis Maupertuis", translated literally (an epigraph from a primary '
                      'document, as the guide allows)',
         icon=('A theodolite on a tripod', 'A brass surveying theodolite with its telescope and graduated circle, standing on a '
               'wooden tripod, with a thin triangle of sight lines drawn faintly behind it. Brass gold, wood brown, sky blue; the '
               'instrument must read at 48 pixels.'),
         pedia="""Geodesy measures the size and shape of the Earth and fixes the true position of points on it. Its method was
         triangulation: measure one baseline with great care, then a chain of triangles by their angles alone. Willebrord
         Snellius used it across Holland in 1615, and Jean Picard measured a degree of the meridian near Paris in 1669. Newton
         argued that a spinning Earth must be flattened at the poles, so in the 1730s the French Academy sent one expedition
         to Lapland under Maupertuis and another to the equator near Quito; their arcs proved Newton right. The same methods,
         with the marine chronometer and the telescope, made the national surveys: the Cassini map of France, the Ordnance
         Survey of Britain, the Great Trigonometrical Survey of India and the Struve arc from Norway to the Black Sea. The metre
         itself was defined from a meridian survey. Generals wanted these maps first, and military science grew with them.""",
         strategy="""Geodesy opens the Trigonometrical Survey Office, the Struve Geodetic Arc and the Royal Geographical
         Society, which crowns the map-makers' craft."""),
    dict(type='TECH_HZ_SATELLITE_NAVIGATION', name='Satellite Navigation', advisor='ADVISOR_ECONOMY',
         flavors='FLAVOR_GOLD:5;FLAVOR_PRODUCTION:4;FLAVOR_MILITARY:3', effects='iWorkerSpeedModifier:10',
         quote='"A navigation system wherein the navigator\'s location is obtained by determining the navigator\'s distance '
               'from one or more satellites of known location." - Roger L. Easton, US patent 3789409',
         quote_source='Roger L. Easton, United States patent 3,789,409, "Navigation system using satellites and passive ranging '
                      'techniques", filed 8 October 1970, granted 29 January 1974; first sentence of the abstract (checked on Google '
                      'Patents), with the bracketed words "(or range)" left out because the guide forbids brackets',
         icon=('A satellite above a map pin', 'A small navigation satellite with two solar panel wings, sending three thin '
               'beams down to one red location pin on a curved green-blue Earth. Silver, gold foil, red, blue; the satellite and '
               'the pin must read at 48 pixels.'),
         pedia="""Satellite navigation finds a position on Earth from radio signals sent by satellites whose orbits are known.
         It began with Sputnik: in October 1957 William Guier and George Weiffenbach of the Applied Physics Laboratory worked
         out the satellite's orbit from the Doppler shift of its signal, and their colleague Frank McClure saw that the
         problem could be turned round. The resulting Transit system served the US Navy from 1964. Its successor, the Global
         Positioning System, rests on precise atomic clocks carried in orbit: a receiver compares the timed signals of four or
         more satellites and so finds its place and the time. The first satellite flew in 1978, the system reached full
         capability in 1995, and in 2000 the deliberate degrading of civilian signals was switched off. Russia's GLONASS,
         Europe's Galileo and China's BeiDou followed. Satellite navigation now guides ships, aircraft, tractors, drones,
         surveyors and every phone.""",
         strategy="""Satellite Navigation makes workers faster and opens the Satellite Reference Station, which lifts
         production and trade; precision farming and unmanned aircraft are built on it."""),
    dict(type='TECH_HZ_PULSAR_NAVIGATION', name='Pulsar Navigation', advisor='ADVISOR_SCIENCE',
         flavors='FLAVOR_SCIENCE:6;FLAVOR_GROWTH:3;FLAVOR_GOLD:3', effects='',
         quote='"I switched on the high speed recorder and it came blip... blip... blip... blip... blip..." - Jocelyn Bell Burnell',
         quote_source='Jocelyn Bell Burnell on the discovery of the first pulsar (November 1967), interviewed in the BBC programme '
                      'Beautiful Minds, 2010; text as given on English Wikiquote',
         icon=('A pulsar sending beams to a ship', 'A tiny bright star with two thin opposed beams sweeping out like a lighthouse, '
               'and a small spacecraft below it marked by a crosshair. Violet, white and black space; the twin beams and the '
               'crosshair must read at 48 pixels.'),
         pedia="""Pulsar navigation fixes a spacecraft's position and time anywhere in the Solar System from the pulses of
         distant neutron stars. The first pulsar was found by Jocelyn Bell and Antony Hewish at Cambridge in 1967, a radio
         source that in November proved to tick every 1.337 seconds. In 1982 a pulsar spinning in about 1.6 thousandths of a second was found,
         and such millisecond pulsars keep time almost as well as atomic clocks. Because each pulse reaches different places
         at different moments, a craft that times several pulsars can work out where it is, as a ship once did with a
         chronometer and the stars. The Pioneer plaques and the Voyager records already gave the Sun's place by a map of
         fourteen pulsars. China flew a test satellite in 2016, and in November 2017 the NICER telescope on the International
         Space Station demonstrated X-ray navigation. Far from Earth's radio beacons, this is how a voyage to the Kuiper Belt
         and beyond knows its way.""",
         strategy="""Pulsar Navigation lets habitats and colonies fix their own position: it opens the Pulsar Timing Station
         for space cities and leads on to the exploration of the Kuiper Belt."""),
]
# cost column of each technology (TECH_PLAN_R7.tsv cost_col; checked again by verify_tc.py)
COST_COL = {'TECH_HZ_WAYFINDING': 23, 'TECH_HZ_GEOGRAPHY': 36, 'TECH_HZ_PILGRIMAGE': 44, 'TECH_HZ_MAP_PROJECTION': 52,
            'TECH_HZ_GEODESY': 59, 'TECH_HZ_SATELLITE_NAVIGATION': 87, 'TECH_HZ_PULSAR_NAVIGATION': 111}


# ---------------------------------------------------------------- tiny XML node helpers
def leaf(tag, val):
    return (tag, str(val))


def node(tag, *children):
    return (tag, list(children))


def lst(tag, child, values):
    return node(tag, *[leaf(child, v) for v in values])


def commerce(tag, *vals):          # gold, research, culture, espionage
    return lst(tag, 'iCommerce', vals)


def yields(tag, *vals):            # food, production, commerce
    return lst(tag, 'iYield', vals)


def buildings(tag, *types):
    return lst(tag, 'BuildingType', ['BUILDING_' + t for t in types])


def bonuses(*types):               # OR list
    return lst('PrereqBonuses', 'Bonus', ['BONUS_' + t for t in types])


def amount(*pairs):
    return node('PrereqAmountBuildings', *[node('PrereqBuilding', leaf('BuildingType', 'BUILDING_' + b), leaf('iNumBuildingNeeded', n)) for b, n in pairs])


def slots(*pairs):
    return node('SpecialistCounts', *[node('SpecialistCount', leaf('SpecialistType', 'SPECIALIST_' + s), leaf('iSpecialistCount', n)) for s, n in pairs])


def great_people(unit, rate):
    return [leaf('GreatPeopleUnitType', 'UNIT_' + unit), leaf('iGreatPeopleRateChange', rate)]


def domain_xp(*pairs):
    return node('DomainFreeExperiences', *[node('DomainFreeExperience', leaf('DomainType', 'DOMAIN_' + d), leaf('iExperience', n)) for d, n in pairs])


def combat_xp(*pairs):
    return node('UnitCombatFreeExperiences', *[node('UnitCombatFreeExperience', leaf('UnitCombatType', 'UNITCOMBAT_' + c), leaf('iExperience', n)) for c, n in pairs])


def free_promos(*promos):
    return node('FreePromoTypes', *[node('FreePromoType', leaf('PromotionType', 'PROMOTION_' + p)) for p in promos])


def global_building_commerce(*pairs):
    return node('GlobalBuildingExtraCommerces', *[node('BuildingExtraCommerce', leaf('BuildingType', 'BUILDING_' + b), commerce('CommerceChanges', *vals)) for b, vals in pairs])


def flavors(*pairs):
    return node('Flavors', *[node('Flavor', leaf('FlavorType', 'FLAVOR_' + f), leaf('iFlavor', n)) for f, n in pairs])


def properties(*pairs):            # per-turn property sources
    return node('PropertyManipulators', *[node('PropertySource', leaf('PropertySourceType', 'PROPERTYSOURCE_CONSTANT'),
                                               leaf('PropertyType', 'PROPERTY_' + p), leaf('iAmountPerTurn', n)) for p, n in pairs])


def tech_and(*techs):
    return node('TechTypes', *[leaf('PrereqTech', t) for t in techs])


def cost(icost, size, count, materials, complexity):
    return [leaf('iCost', icost), leaf('iCostSizeModifier', size), leaf('iCostCountModifier', count),
            leaf('iCostMaterialsModifier', materials), leaf('iCostComplexityModifier', complexity)]


def flat(items):
    out = []
    for i in items:
        if isinstance(i, list):
            out.extend(flat(i))
        elif i is not None:
            out.append(i)
    return out


def head(name, cls, advisor, cats=('MAPCATEGORY_EARTH',), sound=None):
    t = 'BUILDING_HZ_' + name
    h = [leaf('Type', t)]
    if cls == 'WW':
        h.append(leaf('iMaxGlobalInstances', 1))
    if cls == 'NW':
        h += [leaf('iMaxPlayerInstances', 1), leaf('bNeverCapture', 1)]
    h += [node('MapCategoryTypes', *[leaf('MapCategoryType', c) for c in cats]),
          leaf('Description', 'TXT_KEY_' + t),
          leaf('Civilopedia', 'TXT_KEY_' + t + '_PEDIA'),
          leaf('Strategy', 'TXT_KEY_' + t + '_STRATEGY'),
          leaf('Advisor', 'ADVISOR_' + advisor),
          leaf('ArtDefineTag', 'ART_DEF_' + t)]
    if cls in ('WW', 'NW'):
        h.append(leaf('MovieDefineTag', 'ART_DEF_MOVIE_HZ_' + name))
    if sound:
        h.append(leaf('ConstructSound', sound))
    h.append(leaf('fVisibilityPriority', 1))
    return h


def wonder_tail():
    return [leaf('iConquestProb', 100), leaf('iHurryCostModifier', 100), leaf('bNukeImmune', 1)]


# ---------------------------------------------------------------- buildings and wonders
B = []          # dict(name, english, cls, tech, comment, nodes, pedia, strategy, icon, splash)


def add(name, english, cls, tech, comment, nodes, pedia, strategy, icon, splash=None):
    B.append(dict(name=name, type='BUILDING_HZ_' + name, english=english, cls=cls, tech=tech, comment=comment,
                  nodes=flat(nodes), pedia=clean(pedia), strategy=clean(strategy), icon=icon, splash=splash))


# ---------------- Wayfinding (Ancient, cost column 23: ordinary 139, World Wonder 834)
add('WAYFINDERS_LODGE', "Wayfinders' Lodge", 'REG', 'TECH_HZ_WAYFINDING',
    'Ancient ordinary: where navigators are taught - sea experience, a little trade and culture',
    [head('WAYFINDERS_LODGE', 'REG', 'MILITARY', sound='AS2D_BUILD_HARBOR'),
     leaf('PrereqTech', 'TECH_HZ_WAYFINDING'),
     leaf('bWater', 1),
     leaf('ObsoleteTech', 'TECH_HZ_SATELLITE_NAVIGATION'),
     cost(139, 1, 1, 0, 1),
     commerce('CommerceChanges', 0, 0, 1),
     domain_xp(('SEA', 2)),
     leaf('iTradeRouteModifier', 5),
     leaf('iAsset', 2),
     flavors(('MILITARY', 2), ('GOLD', 3), ('GROWTH', 3)),
     leaf('iConquestProb', 66),
     leaf('iHurryCostModifier', 100),
     properties(('EDUCATION', 2))],
    """In the voyaging societies of the Pacific, navigation was a profession handed down within families and guilds of
    experts. A young navigator learned for years on shore before going to sea: the rising and setting points of dozens of
    stars, the names and directions of the swells, the habits of terns and boobies, and the sailing directions to known
    islands, often memorised as chants. In the Caroline Islands teachers laid out a star compass of stones or coral pieces
    on the ground or on a mat to drill their pupils. Canoe houses on the beach sheltered the great hulls and served as
    meeting places where the navigators met, argued about routes and passed on what they knew.""",
    """The Wayfinders' Lodge gives experience to every ship built in a coastal city and a little extra yield to its trade
    routes. Build it early in port cities that will launch explorers and settlers by sea.""",
    ('A canoe house on a Pacific beach', 'A long open-sided thatched canoe house on a white beach under palms, a double-hulled '
     'voyaging canoe drawn up inside it and a ring of stones on the sand in front. Thatch gold, sea turquoise, white sand; '
     'the canoe house with its canoe must read at 48 pixels.'))

add('TAPUTAPUATEA', 'Taputapuatea', 'WW', 'TECH_HZ_WAYFINDING',
    'Ancient WW: the marae at the heart of the voyaging alliance - lodges everywhere gain, great admirals',
    [head('TAPUTAPUATEA', 'WW', 'CULTURE', sound='AS2D_BUILD_HARBOR'),
     leaf('PrereqTech', 'TECH_HZ_WAYFINDING'),
     leaf('bWater', 1),
     leaf('iPrereqPopulation', 3),
     buildings('PrereqInCityBuildings', 'HZ_WAYFINDERS_LODGE'),
     cost(834, 0, 0, 0, 2),
     commerce('CommerceChanges', 0, 0, 4),
     commerce('CommerceChangeDoubleTimes', 0, 0, 1000),
     global_building_commerce(('HZ_WAYFINDERS_LODGE', (1, 0, 1))),
     great_people('GREAT_ADMIRAL', 2),
     leaf('iAsset', 6),
     flavors(('CULTURE', 5), ('GROWTH', 4), ('GOLD', 3)),
     wonder_tail(),
     properties(('TOURISM', 4))],
    """Taputapuatea is a great marae, an open stone-paved temple court, at Opoa on the island of Raiatea in French
    Polynesia. It may have been founded around AD 1000 and was enlarged at least twice between the fourteenth and
    eighteenth centuries. Priests and navigators came to it from across eastern Polynesia to make offerings and to share
    knowledge of the deep ocean, and the voyaging network that radiated from it, remembered as a friendly alliance, joined
    islands as far apart as the Cook and Austral Islands, Hawaii and New Zealand. A stone from Taputapuatea was carried to
    each new marae as a link to the old. The site was damaged in war and abandoned in the nineteenth century, restored in
    1994, and inscribed as a World Heritage Site in 2017.""",
    """Taputapuatea gives culture and Great Admiral points to its island city and adds gold and culture to every
    Wayfinders' Lodge you own. Build it in a coastal city with a lodge, then raise lodges in all your ports.""",
    ('A stone marae court by a lagoon', 'A low rectangular platform of upright grey basalt slabs in a grassy clearing, with '
     'a pale paved court in front, coconut palms behind and a turquoise lagoon beyond. Grey stone, green, turquoise; the '
     'line of upright slabs must read at 48 pixels.'),
    ('Taputapuatea marae at dusk', 'The great marae at Opoa on Raiatea: a long ahu of upright grey basalt slabs, a paved '
     'court with standing stones, palms, and in the lagoon a double-hulled voyaging canoe arriving under a crab-claw sail '
     'as the first stars come out. Warm evening light, deep blue sea.'))

# ---------------- Geography (Classical, cost column 36: ordinary 243, World Wonder 1458)
add('GEOGRAPHERS_SCHOOL', "Geographers' School", 'REG', 'TECH_HZ_GEOGRAPHY',
    'Classical ordinary: describing the world - research, foreign trade, education; never obsolete (capstone anchor)',
    [head('GEOGRAPHERS_SCHOOL', 'REG', 'SCIENCE', sound='AS2D_BUILD_LIBRARY'),
     leaf('PrereqTech', 'TECH_HZ_GEOGRAPHY'),
     buildings('PrereqOrBuildings', 'SCHOOL_OF_SCRIBES', 'LIBRARY'),
     bonuses('TABLETS', 'SCROLLS', 'PAPER', 'BOOKS'),
     cost(243, 1, 1, 0, 1),
     commerce('CommerceChanges', 0, 2),
     leaf('iForeignTradeRouteModifier', 10),
     leaf('iAsset', 2),
     flavors(('SCIENCE', 6), ('GOLD', 3)),
     leaf('iConquestProb', 66),
     leaf('iHurryCostModifier', 100),
     properties(('EDUCATION', 3))],
    """Ancient geographers worked from libraries and from the reports of travellers. Eratosthenes gathered the
    distances measured by royal surveyors and the logs of sailors at Alexandria; Strabo travelled from Armenia to the
    borders of Ethiopia and read everything he could find; Ptolemy collected tables of latitudes and longitudes. Their
    pupils copied maps, compiled lists of cities and peoples, and wrote descriptions of coasts and harbours for merchants.
    Later centres continued the work: scholars at Baghdad corrected Ptolemy's tables in the ninth century, and
    Chinese officials kept regional gazetteers. Such knowledge told a ruler what lay beyond his borders and told a merchant
    where his goods could be sold.""",
    """The Geographers' School adds research and education and makes trade routes with foreign cities more profitable.
    It needs a School of Scribes or a Library and something to write on.""",
    ('A scholar with a world map on a table', 'A scroll map of the known ancient world spread on a stone table, held down by an '
     'oil lamp and a pair of dividers, with shelves of rolled scrolls behind. Parchment, terracotta, lamp gold; the map and '
     'the dividers must read at 48 pixels.'))

add('MANSIO', 'Mansio', 'REG', 'TECH_HZ_GEOGRAPHY',
    'Classical ordinary: road station of the imperial post - trade on the roads, couriers, a little gold',
    [head('MANSIO', 'REG', 'ECONOMY', sound='AS2D_BUILD_GRANARY'),
     leaf('PrereqTech', 'TECH_HZ_GEOGRAPHY'),
     tech_and('TECH_ROAD_BUILDING'),
     buildings('PrereqOrBuildings', 'ROADS', 'PAVED_ROADS', 'ASPHALT_ROADS'),
     leaf('ObsoleteTech', 'TECH_TELEGRAPH'),
     cost(243, 1, 1, 0, 1),
     commerce('CommerceChanges', 1, 0, 0, 2),
     leaf('iTradeRouteModifier', 5),
     leaf('iAsset', 2),
     flavors(('GOLD', 5), ('ESPIONAGE', 2)),
     leaf('iConquestProb', 66),
     leaf('iHurryCostModifier', 100)],
    """A mansio was an official stopping place on the roads of the Roman Empire. Augustus founded the state post, the
    cursus publicus, to carry dispatches, officials and taxes, and along the main roads it kept stations a day's journey
    apart where travellers with a permit could find a bed, a meal, a bath, a smithy and fresh animals; smaller changing
    posts lay between them. Lists of these stations with the miles between them, such as the Antonine Itinerary, were the
    road books of the empire, and the Peutinger Map draws many of them as small buildings beside the road. Ordinary
    travellers used private inns, but the mansiones knit the provinces to Rome.""",
    """The Mansio speeds couriers and trade along your roads, adding gold, espionage and trade route yield. It needs
    Roads in the city and gives way to the telegraph.""",
    ('A Roman road station with a courtyard', 'A two-storey Roman building with a red tiled roof around a courtyard beside '
     'a paved road, a milestone at the roadside and a horse tethered at the gate. Ochre plaster, red tiles, grey paving; '
     'the building and milestone must read at 48 pixels.'))

add('TABULA_PEUTINGERIANA', 'Tabula Peutingeriana', 'WW', 'TECH_HZ_GEOGRAPHY',
    'Classical WW: the road map of the Roman world - a trade route, trade yield, merchants',
    [head('TABULA_PEUTINGERIANA', 'WW', 'ECONOMY', sound='AS2D_BUILD_LIBRARY'),
     leaf('PrereqTech', 'TECH_HZ_GEOGRAPHY'),
     tech_and('TECH_ROAD_BUILDING'),
     leaf('iPrereqPopulation', 3),
     buildings('PrereqInCityBuildings', 'HZ_MANSIO'),
     cost(1458, 0, 0, 0, 2),
     commerce('CommerceChanges', 0, 0, 3),
     commerce('CommerceChangeDoubleTimes', 0, 0, 1000),
     leaf('iTradeRoutes', 1),
     leaf('iTradeRouteModifier', 20),
     great_people('MERCHANT', 2),
     leaf('iAsset', 6),
     flavors(('GOLD', 6), ('CULTURE', 3)),
     wonder_tail(),
     properties(('TOURISM', 2))],
    """The Tabula Peutingeriana is the only surviving map of the road network of the Roman Empire. It is a parchment
    roll about six and three-quarter metres long and only a third of a metre high, copied around AD 1200 from a late
    antique original last revised in the fourth or fifth century. Like a modern transit map it stretches the world into a
    long band and cares more for connections than for shapes: roads run from Gaul to India and Sri Lanka,
    with distances between stations and symbols for baths, harbours and great cities, some 555 towns in all. The humanist
    Conrad Celtes found it in 1494 and left it to Konrad Peutinger of Augsburg. It has been in Vienna since 1738.""",
    """The Tabula Peutingeriana gives its city an extra trade route, richer trade routes and Great Merchant points. Build it
    in a road hub that already has a Mansio.""",
    ('A long strip map of roads', 'A long narrow parchment strip unrolled across the picture, showing red road lines with '
     'little twin-towered station symbols, green sea bands above and below, and a small enthroned figure for Rome. Cream, red, '
     'pale green; the long strip with its red roads must read at 48 pixels.'),
    ('The Peutinger Map unrolled', 'A scholar\'s table in lamplight with the long Peutinger road map unrolled across it: '
     'narrow bands of sea, red roads with little station houses, the personification of Rome on her throne; an open '
     'itinerary book and a Roman milestone model beside it. Warm parchment and lamp tones.'))

# ---------------- Pilgrimage (Medieval, cost column 44: ordinary 320)
add('PILGRIM_HOSPICE', 'Pilgrim Hospice', 'REG', 'TECH_HZ_PILGRIMAGE',
    'Medieval ordinary: lodging for pilgrims of any faith - tourism, contentment, a little gold',
    [head('PILGRIM_HOSPICE', 'REG', 'RELIGION', sound='AS2D_BUILD_HOTEL'),
     leaf('PrereqTech', 'TECH_HZ_PILGRIMAGE'),
     buildings('PrereqOrBuildings', 'ROADS', 'PAVED_ROADS', 'ASPHALT_ROADS'),
     cost(320, 1, 1, 0, 1),
     leaf('iHappiness', 1),
     commerce('CommerceChanges', 1, 0, 1),
     leaf('iAsset', 2),
     flavors(('RELIGION', 4), ('CULTURE', 3), ('GOLD', 2)),
     leaf('iConquestProb', 66),
     leaf('iHurryCostModifier', 100),
     properties(('TOURISM', 4), ('CRIME', -2))],
    """Pilgrims travelled on foot for weeks or months, often poor, and the roads to the great shrines were lined with
    places that took them in. Monasteries and town brotherhoods ran hospices that gave a bed and a meal for a night or two,
    sometimes with care for the sick; on the road to Santiago the hospice at Roncesvalles in the Pyrenees received
    travellers from the twelfth century. Along the Hajj routes rulers and pious donors built way stations with cisterns,
    and Buddhist monasteries in China and Japan lodged travelling monks and pilgrims. On Shikoku the custom of giving food
    and shelter to pilgrims, osettai, survives today. Giving hospitality to a pilgrim counted as a work of merit.""",
    """The Pilgrim Hospice makes its city a little happier, brings visitors and keeps the streets quieter. Build it in
    cities on your roads, especially those with holy places and wonders.""",
    ('A stone hospice with an open door', 'A plain medieval stone hostel with a round-arched open doorway, a lantern above it '
     'and a bench where a tired traveller with a staff rests. Warm grey stone, lantern gold, evening blue; the arched door '
     'and lantern must read at 48 pixels.'))

add('PILGRIM_BADGE_WORKSHOP', 'Pilgrim Badge Workshop', 'REG', 'TECH_HZ_PILGRIMAGE',
    'Medieval ordinary: souvenirs cast in pewter for the shrines - gold, some culture and tourism',
    [head('PILGRIM_BADGE_WORKSHOP', 'REG', 'ECONOMY', sound='AS2D_BUILD_FORGE'),
     leaf('PrereqTech', 'TECH_HZ_PILGRIMAGE'),
     bonuses('LEAD_WARES', 'TIN_WARES'),
     buildings('PrereqOrBuildings', 'TRADING_POST', 'SHOPPING_DISTRICT'),
     leaf('ObsoleteTech', 'TECH_HZ_REFORMATION'),
     cost(320, 1, 1, 0, 1),
     commerce('CommerceChanges', 2, 0, 1),
     leaf('iAsset', 2),
     flavors(('GOLD', 5), ('CULTURE', 2)),
     leaf('iConquestProb', 66),
     leaf('iHurryCostModifier', 100),
     properties(('TOURISM', 2))],
    """Pilgrims wanted proof and a keepsake of their journey, and the shrines sold them by the hundred thousand. Pilgrim
    badges were small figures cast in a cheap lead alloy in moulds of stone or bronze and pinned to the hat or cloak: the
    scallop shell of Santiago, the head of Thomas Becket from Canterbury, the palm of Jerusalem. Little flasks called
    ampullae held holy water or oil. The trade flourished in the fourteenth and fifteenth centuries; Regensburg is said to
    have sold more than 120,000 badges in 1520. It declined with the Reformation. Tens of thousands of badges have since been
    found in river mud, the largest body of medieval art objects to survive.""",
    """The Pilgrim Badge Workshop turns cheap pewter into gold, with a little culture and tourism. It needs lead or tin
    wares and a market, and fades when the Reformation turns people against relics.""",
    ('A pewter pilgrim badge of a scallop shell', 'A small grey pewter badge in the shape of a scallop shell with a pin on the '
     'back, lying beside a two-part stone casting mould. Pewter grey, stone buff, a little red cloth; the shell badge must '
     'read at 48 pixels.'))

# ---------------- Map Projection (Renaissance, cost column 52: ordinary 425, World Wonder 2550)
add('CHART_HOUSE', 'Chart House', 'REG', 'TECH_HZ_MAP_PROJECTION',
    'Renaissance ordinary: Mercator charts for every ship - ships built here get one extra move (as Naval Academy)',
    [head('CHART_HOUSE', 'REG', 'MILITARY', sound='AS2D_BUILD_HARBOR'),
     leaf('PrereqTech', 'TECH_HZ_MAP_PROJECTION'),
     leaf('bWater', 1),
     leaf('Bonus', 'BONUS_PAPER'),
     buildings('PrereqOrBuildings', 'HARBORMASTERS_OFFICE', 'CARTOGRAPHERS_SHOP', 'MODERN_CARTOGRAPHER'),
     cost(425, 1, 1, 0, 1),
     commerce('CommerceChanges', 2, 1),
     free_promos('NAVIGATION1'),
     leaf('iAsset', 3),
     flavors(('MILITARY', 3), ('GOLD', 4), ('SCIENCE', 2)),
     leaf('iConquestProb', 66),
     leaf('iHurryCostModifier', 100),
     properties(('EDUCATION', 2))],
    """With the age of ocean voyages, charts became a business and a state secret. In Lisbon and Seville the crown kept
    master charts and issued copies to pilots; in Amsterdam families of chart-makers such as the Blaeus engraved and sold
    sea atlases and the Dutch East India Company employed its own chart-maker; in 1795 the British Admiralty set up a
    Hydrographic Office to gather surveys and print charts for the fleet. A chart house collected the reports and logbooks
    of returning masters, corrected the plates and sold charts on Mercator's projection, on which a pilot could rule a
    straight line between two ports and read off the compass course to steer.""",
    """Every ship built in a city with a Chart House sails with an extra move, and the house earns gold and research.
    It needs paper and a harbourmaster or a cartographer in a coastal city.""",
    ('A chart table with dividers', 'A ship\'s chart on a sloping table with a Mercator grid and a straight pencilled course, '
     'brass dividers and a parallel rule lying on it, a round window to the sea behind. Parchment cream, brass, sea green; the '
     'dividers on the chart must read at 48 pixels.'))

add('CASA_DE_CONTRATACION', 'Casa de Contratacion', 'WW', 'TECH_HZ_MAP_PROJECTION',
    'Renaissance WW: the house of trade and its master chart - sea experience, gold, foreign trade, merchants',
    [head('CASA_DE_CONTRATACION', 'WW', 'ECONOMY', sound='AS2D_BUILD_HARBOR'),
     leaf('PrereqTech', 'TECH_HZ_MAP_PROJECTION'),
     leaf('bWater', 1),
     leaf('iMinAreaSize', 10),
     leaf('iPrereqPopulation', 5),
     buildings('PrereqInCityBuildings', 'HZ_CHART_HOUSE'),
     cost(2550, 0, 0, 0, 2),
     commerce('CommerceChanges', 6, 2, 2),
     commerce('CommerceChangeDoubleTimes', 0, 0, 1000),
     domain_xp(('SEA', 3)),
     leaf('iForeignTradeRouteModifier', 20),
     great_people('MERCHANT', 2),
     leaf('iAsset', 8),
     flavors(('GOLD', 7), ('MILITARY', 3)),
     wonder_tail(),
     properties(('EDUCATION', 5))],
    """The Casa de Contratacion, the House of Trade, was founded at Seville in 1503 under Queen Isabella of Castile to
    control all shipping and trade with the Americas. It licensed ships and cargoes, collected the crown's share and kept
    the records of every fleet. It was also Spain's school of navigation: in 1508 Amerigo Vespucci became its first chief
    pilot, charged with examining and licensing pilots, and its cosmographers kept the Padron Real, the master chart of
    the new world, correcting it from the reports of every returning voyage. Pilots had to sail with copies made from it.
    The Casa sat in the Alcazar of Seville until 1717, then moved to Cadiz, and was abolished in 1790.""",
    """The Casa de Contratacion trains seasoned crews for every ship built in its city, earns gold and makes foreign trade
    routes richer. Build it in a large port that already has a Chart House.""",
    ('An arcaded house of trade on a river quay', 'A Spanish Renaissance arcaded building with a tiled roof on a river quay, '
     'a galleon moored before it and a large unrolled chart hanging from the balcony. Ochre stone, red and gold banner, river '
     'blue; the arcade and the galleon must read at 48 pixels.'),
    ('The House of Trade at Seville', 'The courtyard of the Alcazar of Seville around 1520: pilots in dark cloaks stand before '
     'examiners at a long table, a huge master chart of the Atlantic and the coasts of the New World pinned to the wall, '
     'globes and dividers on the table, and through an arch the masts of galleons on the Guadalquivir.'))

# ---------------- Geodesy (Renaissance, cost column 59: ordinary 555, National Wonder 1110, World Wonder 3330)
add('TRIGONOMETRICAL_SURVEY_OFFICE', 'Trigonometrical Survey Office', 'REG', 'TECH_HZ_GEODESY',
    'Renaissance ordinary: the national survey - cheaper administration, research, education; never obsolete',
    [head('TRIGONOMETRICAL_SURVEY_OFFICE', 'REG', 'ECONOMY', sound='AS2D_BUILD_UNIVERSITY'),
     leaf('PrereqTech', 'TECH_HZ_GEODESY'),
     leaf('Bonus', 'BONUS_GLASSWARE'),
     bonuses('BRASS_WARES', 'STEEL_WARES'),
     buildings('PrereqOrBuildings', 'SURVEYORS_OFFICE', 'CONSTRUCTION_FIRM'),
     cost(555, 1, 1, 0, 1),
     commerce('CommerceChanges', 0, 2),
     leaf('iMaintenanceModifier', -8),
     leaf('iAsset', 3),
     flavors(('GOLD', 4), ('SCIENCE', 4)),
     leaf('iConquestProb', 66),
     leaf('iHurryCostModifier', 100),
     properties(('EDUCATION', 3))],
    """From the eighteenth century, states set up permanent offices to survey their territory by triangulation. Field
    parties climbed hills and church towers with heavy theodolites to measure the angles of great triangles from a carefully
    measured base line, and computers in the office reduced the observations, fixed the positions of thousands of points
    and drew the maps. The Ordnance Survey of Great Britain began in 1791 to map the south coast against invasion, and the
    Great Trigonometrical Survey of India began in 1802. Their maps served armies first, then the drawing of property
    boundaries, taxes, roads, canals and railways; the survey marks they left on hilltops are still used.""",
    """The Trigonometrical Survey Office lowers the city's upkeep and adds research and education. It needs a Surveyor's
    Office or a Construction Firm, glass for its lenses and brass or steel for its instruments.""",
    ('A survey pillar with a theodolite', 'A white concrete triangulation pillar on a grassy hilltop with a brass theodolite '
     'mounted on top and a surveyor\'s flag on a pole beside it. White, brass, grass green, sky blue; the pillar and '
     'instrument must read at 48 pixels.'))

add('STRUVE_GEODETIC_ARC', 'Struve Geodetic Arc', 'WW', 'TECH_HZ_GEODESY',
    'Renaissance WW: the great meridian chain - research percent, Great Scientists, education',
    [head('STRUVE_GEODETIC_ARC', 'WW', 'SCIENCE', sound='AS2D_BUILD_UNIVERSITY'),
     leaf('PrereqTech', 'TECH_HZ_GEODESY'),
     leaf('iPrereqPopulation', 5),
     buildings('PrereqInCityBuildings', 'HZ_TRIGONOMETRICAL_SURVEY_OFFICE'),
     amount(('HZ_TRIGONOMETRICAL_SURVEY_OFFICE', 3)),
     cost(3330, 0, 0, 0, 2),
     commerce('CommerceChanges', 0, 4, 3),
     commerce('CommerceChangeDoubleTimes', 0, 0, 1000),
     commerce('CommerceModifiers', 0, 10),
     great_people('SCIENTIST', 2),
     leaf('iAsset', 8),
     flavors(('SCIENCE', 8)),
     wonder_tail(),
     properties(('EDUCATION', 10), ('TOURISM', 2))],
    """The Struve Geodetic Arc is a chain of survey triangles more than 2,820 kilometres long, from Hammerfest on the
    Arctic coast of Norway to the shore of the Black Sea near Izmail. Friedrich Georg Wilhelm von Struve of the Dorpat
    observatory and his colleagues measured it between 1816 and 1855 through 265 main stations, to find the true size and
    shape of the Earth along one meridian. It was the longest and most accurate arc measured until then, and its result
    helped to fix the figure of the Earth used by map-makers for decades. When it was made the arc crossed only three
    countries, Norway, Sweden and the Russian Empire; today it runs through ten countries, which jointly saw 34 of its station
    marks inscribed as a World Heritage Site in 2005.""",
    """The Struve Geodetic Arc raises research in its city and gives Great Scientist points and education. It needs a
    Trigonometrical Survey Office in the city and several more across your empire.""",
    ('A geodetic obelisk on a rocky shore', 'A slim stone obelisk with a bronze globe on top, standing on bare rock by a '
     'northern sea, with a faint dotted line of triangles running off across the land behind it. Grey granite, bronze, '
     'cold blue; the obelisk and globe must read at 48 pixels.'),
    ('Measuring the arc', 'A northern landscape in the 1820s: surveyors with a large brass instrument under a canvas shade on '
     'a hilltop signal tower, a signal mast on the next hill far away, a line of further hills and towers fading to the '
     'horizon, and at the foot of the hill a bronze-crowned obelisk marking a station. Clear cold light.'))

add('ROYAL_GEOGRAPHICAL_SOCIETY', 'Royal Geographical Society', 'NW', 'TECH_HZ_GEODESY',
    'CAPSTONE National Wonder of the Chart: strengthens Geographers\' Schools, Survey Offices and Chart Houses everywhere; explorers',
    [head('ROYAL_GEOGRAPHICAL_SOCIETY', 'NW', 'SCIENCE', sound='AS2D_BUILD_UNIVERSITY'),
     leaf('PrereqTech', 'TECH_HZ_GEODESY'),
     leaf('iPrereqPopulation', 5),
     amount(('HZ_GEOGRAPHERS_SCHOOL', 3), ('HZ_TRIGONOMETRICAL_SURVEY_OFFICE', 1)),
     cost(1110, 0, 0, 0, 2),
     commerce('CommerceChanges', 0, 3, 2),
     global_building_commerce(('HZ_GEOGRAPHERS_SCHOOL', (0, 1, 1)), ('HZ_TRIGONOMETRICAL_SURVEY_OFFICE', (1, 1)),
                              ('HZ_CHART_HOUSE', (1, 1))),
     combat_xp(('RECON', 3)),
     great_people('SCIENTIST', 1),
     leaf('iAsset', 6),
     flavors(('SCIENCE', 6), ('CULTURE', 3)),
     leaf('iConquestProb', 0),
     leaf('iHurryCostModifier', 100),
     leaf('bNukeImmune', 1),
     properties(('EDUCATION', 8))],
    """The Royal Geographical Society was founded in London on 16 July 1830 as the Geographical Society of London, to
    advance geographical science, and received a royal charter in 1859. It absorbed the older African Association and
    became the meeting place of travellers, surveyors and map-makers. It lent instruments, trained explorers in surveying,
    published their reports and awarded its gold medals to them; among those it supported were David Livingstone, Richard
    Burton and John Hanning Speke, Robert Falcon Scott and Ernest Shackleton. Its collection holds about a million sheets
    of maps and charts. Since 1913 it has had its home at Lowther Lodge in Kensington Gore, and in 1995 it merged with the
    Institute of British Geographers.""",
    """The Royal Geographical Society crowns the Chart: every Geographers' School, Trigonometrical Survey Office and
    Chart House you own earns more, and explorers trained in its city start with experience. It needs several
    Geographers' Schools and a Survey Office in your empire.""",
    ('A red-brick society house with a globe', 'A tall red-brick Victorian house with gables and tall chimneys, a large '
     'globe in front of its door and a statue of an explorer in a niche on the wall. Red brick, white stone, globe blue and '
     'gold; the house and globe must read at 48 pixels.'),
    ('An evening at the Geographical Society', 'A crowded lecture hall around 1860 lit by gas: a bearded explorer in front '
     'of a huge hand-drawn map of the African lakes points with a stick, members in dark coats on the benches, globes and '
     'surveying instruments on a table. Warm gaslight, dark wood, the pale map.'))

# ---------------- Satellite Navigation (Information, cost column 87: ordinary 1845)
add('SATELLITE_REFERENCE_STATION', 'Satellite Reference Station', 'REG', 'TECH_HZ_SATELLITE_NAVIGATION',
    'Information ordinary: centimetre corrections for machines and fleets - production percent, trade yield, gold',
    [head('SATELLITE_REFERENCE_STATION', 'REG', 'ECONOMY', sound='AS2D_BUILD_FACTORY'),
     leaf('PrereqTech', 'TECH_HZ_SATELLITE_NAVIGATION'),
     leaf('bPrereqPower', 1),
     leaf('Bonus', 'BONUS_COMPUTERS'),
     cost(1845, 1, 1, 0, 1),
     yields('YieldModifiers', 0, 10),
     commerce('CommerceChanges', 3),
     leaf('iTradeRouteModifier', 10),
     leaf('iAsset', 4),
     flavors(('PRODUCTION', 5), ('GOLD', 4)),
     leaf('iConquestProb', 66),
     leaf('iHurryCostModifier', 100)],
    """A satellite receiver on its own finds its place to within a few metres. A reference station, a receiver fixed on a
    point whose position has been surveyed exactly, compares what the satellites tell it with what it knows and broadcasts
    the difference. Nearby receivers apply the correction and find their own place to within centimetres. Networks of
    continuously operating reference stations, run by survey agencies and private firms, now cover whole countries. They
    guide earth-moving machines and tractors along programmed lines, let surveyors set out buildings and boundaries in
    minutes, track the slow drift of the continents, and keep the clocks of power grids and telephone networks in step.""",
    """The Satellite Reference Station makes its city's workshops more productive and its trade routes richer. It needs
    power and computers.""",
    ('A white antenna dome on a mast', 'A small white dome-shaped navigation antenna on a short steel mast on a flat roof, '
     'with a grey equipment cabinet below and thin signal arcs from the sky above. White, steel grey, sky blue; the dome on '
     'its mast must read at 48 pixels.'))

# ---------------- Pulsar Navigation (Transhuman, space; house style for space buildings: cost ending in 55, hurry 10000)
add('PULSAR_TIMING_STATION', 'Pulsar Timing Station', 'REG', 'TECH_HZ_PULSAR_NAVIGATION',
    'Transhuman ordinary for orbital cities: X-ray pulsar timing - research, gold, trajectory trade yield',
    [head('PULSAR_TIMING_STATION', 'REG', 'SCIENCE', cats=('MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_SOLAR_SYSTEM'),
          sound='AS2D_BUILD_FACTORY'),
     leaf('PrereqTech', 'TECH_HZ_PULSAR_NAVIGATION'),
     cost(6155, 1, 1, 1, 1),
     leaf('iHurryCostModifier', 10000),
     leaf('iConquestProb', 66),
     leaf('iAsset', 8),
     commerce('CommerceChanges', 10, 25),
     leaf('iTradeRouteModifier', 25),
     flavors(('SCIENCE', 5), ('GOLD', 4))],
    """A pulsar timing station is a set of X-ray telescopes and an atomic clock that time the flashes of millisecond
    pulsars, neutron stars that turn hundreds of times a second with great regularity. Comparing the arrival times of the
    pulses from several pulsars with a catalogue of their predicted times tells the station where it is in the Solar System
    and what time it is, without any signal from Earth. The method was demonstrated by the NICER instrument on the
    International Space Station in November 2017. A habitat that fixes its own position can plan its own transfer orbits and keep
    its clocks without waiting hours for light from Earth.""",
    """The Pulsar Timing Station gives an orbital city research and gold and makes its trade along trajectory routes more
    profitable.""",
    ('A small X-ray telescope with a pulsar', 'A compact cylinder of stacked X-ray concentrator tubes on a gimbal, pointed at a '
     'tiny pulsar with two thin beams, against black space. Gold foil, white, violet; the telescope tubes and the twin beams '
     'must read at 48 pixels.'))


# ---------------------------------------------------------------- re-homes (verdicts: tools\rehome_check.py, 2026-11-14)
REHOMES = [
    ('BUILDING_EL_CAMINO_DE_SANTIAGO', 'building', 'TECH_THEOLOGY', 'TECH_HZ_PILGRIMAGE',
     'The Way of Saint James IS a pilgrim road, the subject of Pilgrimage. rehome_check.py: column 42 -> 44, LATER by 2, '
     'stranded nothing; VERDICT: SAFE-LATER. iCost 1800 stays (set for column 42).'),
    ('BUILDING_GLOBAL_POSITIONING_SYSTEM', 'building', 'TECH_COMMUNICATION_NETWORKS', 'TECH_HZ_SATELLITE_NAVIGATION',
     'GPS IS satellite navigation (its own pedia: a space-based radionavigation system). rehome_check.py: column 88 -> 87, '
     'EARLIER by 1, stranded nothing; VERDICT: SAFE-EARLIER. Needs the Atomic Clock in the city as before.'),
    ('BUILDING_EFFECT_GPS', 'building', 'TECH_COMMUNICATION_NETWORKS', 'TECH_HZ_SATELLITE_NAVIGATION',
     'The free effect building of the Global Positioning System; moves with it so that the pair stays on one technology. '
     'rehome_check.py: column 88 -> 87, EARLIER by 1, stranded nothing; VERDICT: SAFE-EARLIER.'),
]

# ---------------------------------------------------------------- great people names (nobody living; not in the game)
GP_NAMES = [
    ('UNIT_GREAT_ADMIRAL', 'Juan de la Cosa', 'Cantabrian navigator (died 1510), master of the Santa Maria in 1492; drew the oldest surviving map to show the New World (1500)'),
    ('UNIT_SCIENTIST', 'Alexander Dalrymple', 'Scottish geographer (1737-1808), first Hydrographer of the British Admiralty from 1795'),
    ('UNIT_SCIENTIST', 'Strabo', 'Greek geographer (about 64 BC - about AD 24), author of the Geography in seventeen books'),
    ('UNIT_SCIENTIST', 'Pei Xiu', 'Chinese statesman and cartographer (224-271) who set out six principles of map-making'),
    ('UNIT_SCIENTIST', 'Willebrord Snellius', 'Dutch mathematician (1580-1626); measured a meridian arc by triangulation in 1615 (Eratosthenes Batavus, 1617)'),
    ('UNIT_SCIENTIST', 'Pierre Louis Maupertuis', 'French mathematician (1698-1759); led the Lapland expedition of 1736-37 that showed the Earth flattened at the poles'),
    ('UNIT_SCIENTIST', 'Friedrich Georg Wilhelm von Struve', 'German-Russian astronomer (1793-1864), director at Dorpat and Pulkovo; measured the Struve arc 1816-1855'),
    ('UNIT_SCIENTIST', 'Edward Wright', 'English mathematician (1561-1615); his Certaine Errors in Navigation (1599) gave the mathematics of the Mercator chart'),
    ('UNIT_GREAT_ENGINEER', 'William Lambton', 'British surveyor (died 1823) who began the Great Trigonometrical Survey of India in 1802'),
    ('UNIT_GREAT_ENGINEER', 'Roger L. Easton', 'American physicist (1921-2014) of the Naval Research Laboratory; Timation and the GPS clock-ranging principle'),
    ('UNIT_PROPHET', 'Egeria', 'pilgrim from the far west of the Roman Empire who described her journey to Jerusalem and Sinai (about 381-384)'),
    ('UNIT_PROPHET', 'Faxian', 'Chinese Buddhist monk who walked to India and Sri Lanka and back by sea (399-412) and wrote an account of it'),
]

# ---------------------------------------------------------------- loading-screen hints
HINTS = [
    "Taputapuatea makes every Wayfinders' Lodge in your empire earn gold and culture: raise a lodge in each port once the marae stands.",
    "Ships built in a city with a Chart House start with an extra move: on Mercator's chart of 1569 a compass course became a straight line.",
]


# ====================================================================================================== WRITERS
def render(n, depth, out):
    tag, val = n
    ind = '\t' * depth
    if isinstance(val, list):
        out.append('%s<%s>' % (ind, tag))
        for c in val:
            render(c, depth + 1, out)
        out.append('%s</%s>' % (ind, tag))
    else:
        out.append('%s<%s>%s</%s>' % (ind, tag, val, tag))


def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def write(path, text):
    text.encode('ascii')
    d = os.path.dirname(path)
    if not os.path.isdir(d):
        os.makedirs(d)
    with io.open(path, 'w', encoding='ascii', newline='\n') as f:
        f.write(text)


def write_buildings():
    out = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch TC (round 7, the thread "the Chart": maps, travel, position): %d buildings and wonders -->' % len(B),
           '<!-- generated from _work/gen_tc.py; new Types only, nothing existing is patched -->',
           '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">',
           '\t<BuildingInfos>']
    for b in B:
        out.append('\t\t<!-- %s -->' % b['comment'].replace('--', '-'))
        out.append('\t\t<BuildingInfo>')
        for n in b['nodes']:
            render(n, 3, out)
        out.append('\t\t</BuildingInfo>')
    out += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    write(OUT_B, '\n'.join(out))


def text_entries():
    """(key, English) in file order: technologies first, then buildings."""
    out = []
    for t in TECHS:
        k = 'TXT_KEY_' + t['type']
        out += [(k, t['name']), (k + '_PEDIA', clean(t['pedia'])), (k + '_QUOTE', t['quote']), (k + '_STRATEGY', clean(t['strategy']))]
    for b in B:
        k = 'TXT_KEY_' + b['type']
        out += [(k, b['english']), (k + '_PEDIA', b['pedia']), (k + '_STRATEGY', b['strategy'])]
    return out


def write_text():
    out = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, v in text_entries():
        out += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % esc(v), '\t</TEXT>']
    out += ['</Civ4GameText>', '']
    write(OUT_T, '\n'.join(out))


def tsv(path, header, rows):
    lines = ['\t'.join(header)]
    for r in rows:
        for c in r:
            assert '\t' not in c and '\n' not in c, c
        lines.append('\t'.join(r))
    write(path, '\n'.join(lines) + '\n')


def art_id(t):
    return ('hz_tech_' + t[len('TECH_HZ_'):].lower()) if t.startswith('TECH_HZ_') else ('hz_' + t[len('BUILDING_HZ_'):].lower())


def write_tables():
    tsv(os.path.join(ROOT, 'techs_TC.tsv'), ('type', 'advisor', 'flavors', 'effects', 'quote_source'),
        [(t['type'], t['advisor'], t['flavors'], t['effects'], t['quote_source']) for t in TECHS])
    rows = []
    for t in TECHS:
        rows.append((art_id(t['type']), 'icon', t['icon'][0], 'Technology icon for "%s". %s' % (t['name'], t['icon'][1])))
    for b in B:
        rows.append((art_id(b['type']), 'icon', b['icon'][0], 'Button for "%s". %s' % (b['english'], b['icon'][1])))
        if b['splash']:
            rows.append((art_id(b['type']), 'splash', b['splash'][0], 'Wonder splash painting for "%s". %s' % (b['english'], b['splash'][1])))
    tsv(os.path.join(ROOT, 'art_TC.tsv'), ('id', 'kind', 'subject', 'brief'), rows)
    tsv(os.path.join(ROOT, 'rehome_TC.tsv'), ('type', 'kind', 'old_tech', 'new_tech', 'why'), REHOMES)
    tsv(os.path.join(ROOT, 'gp_names_TC.tsv'), ('unit', 'name', 'note'), GP_NAMES)
    write(os.path.join(ROOT, 'hints_TC.json'), json.dumps(HINTS, indent=2) + '\n')


def selfcheck():
    ok = True
    for k, v in text_entries():
        if re.search(r'[%<>&\[\]]', v) or any(ord(c) > 126 or ord(c) < 32 for c in v):
            print('BAD CHAR', k); ok = False
        n = len(re.findall(r"[A-Za-z0-9][A-Za-z0-9'\-]*", v))
        if k.endswith('_PEDIA'):
            lo, hi = (120, 200) if k.startswith('TXT_KEY_TECH_') else (90, 160)
            if not lo <= n <= hi:
                print('PEDIA LENGTH', k, n); ok = False
        if k.endswith('_STRATEGY'):
            sents = len(re.findall(r'[.!?](\s|$)', v))
            if sents > 2 or re.search(r'\d', v):
                print('STRATEGY', k, sents); ok = False
        if k.endswith('_QUOTE') and (len(v) > 220 or not v.startswith('"') or '" - ' not in v):
            print('QUOTE', k, len(v)); ok = False
    print('technologies %d, buildings %d (REG %d, WW %d, NW %d), text keys %d, selfcheck %s'
          % (len(TECHS), len(B), sum(b['cls'] == 'REG' for b in B), sum(b['cls'] == 'WW' for b in B),
             sum(b['cls'] == 'NW' for b in B), len(text_entries()), 'OK' if ok else 'FAILED'))
    return ok


if __name__ == '__main__':
    write_buildings()
    write_text()
    write_tables()
    sys.exit(0 if selfcheck() else 1)
