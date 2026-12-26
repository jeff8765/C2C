# -*- coding: utf-8 -*-
"""gen_sr.py - single source of truth for Horizons batch SR (round 5 "Epics": World Races).

Writes, relative to the batch folder (the parent of this _work folder):
    Modules/Horizons/Horizons_SR_CIV4EventTriggerInfos.xml   (28 triggers: an opening and a done trigger per race)
    Modules/Horizons/Horizons_SR_CIV4EventInfos.xml          (70 events: OPEN, QUEST and three DONE choices per race)
    Modules/Horizons/Horizons_SR_CIV4BuildingInfos.xml       (14 trophies that only the race winner's choice grants)
    XML/GameText/Modules/Horizons/Horizons_SR_CIV4GameText.xml
    art_requests_SR.tsv

The race pattern - the base game's own quest shape (review finding 6, approved by the coordinator 2026-11-12; see
notes_SR.md):

    EVENTTRIGGER_HZ_SR_<R>        iWeight -1, NOT global, AndPreReqs = opening tech (+ for the space races an empire-wide
                                  count of a colony core that only space maps have), no world news, no city / plot / unit /
                                  ObsoleteTechs. Fires once for each civilization when it learns the tech: its story popup.
      EVENT_HZ_SR_<R>_OPEN        not global, no effect, always doable; AdditionalEvents = the quest at 100. Once the race is
                                  won, canDoEvent refuses the quest and it is simply skipped (no leak).
      EVENT_HZ_SR_<R>_QUEST       bQuest, not global, QuestFailText - the line in that civilization's own quest log
    EVENTTRIGGER_HZ_SR_<R>_DONE   iWeight -1, bGlobal, PrereqEvents = the quest, the goal, a city in the data, world news
      EVENT_HZ_SR_<R>_DONE_1..3   bGlobal, ClearEvents quest 100 (clears every civilization's own quest, with the fail text
                                  for the others): 1 = trophy (bPickCity, Building), 2 = golden age (no city, always
                                  applicable), 3 = a great person (bPickCity, FreeUnit)

Unit lists are built from the live unit XML by explicit rules (srdata.py): every unit of the line that can ever enter
the goal plot is listed, later members included. Run:  python gen_sr.py [--table] [--units]
"""
import os, re, sys, collections

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import srdata

BUTTON = ',Art/Interface/Buttons/Process/Blank.dds,Art/Interface/Buttons/Beyond_the_Sword_Atlas.dds,8,5'
ERAS = ['Ancient', 'Classical', 'Medieval', 'Renaissance', 'Industrial', 'Atomic', 'Information', 'Nanotech',
        'Transhuman', 'Stellar']
EARTH = ['MAPCATEGORY_EARTH']
ALL_CITY_CATS = ['MAPCATEGORY_EARTH', 'MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_LUNAR', 'MAPCATEGORY_MARTIAN',
                 'MAPCATEGORY_VENUSIAN', 'MAPCATEGORY_JOVIAN', 'MAPCATEGORY_TITANIC', 'MAPCATEGORY_SOLAR_SYSTEM']

# ------------------------------------------------------------------------------------------------ goal terrains
SEA_TROPICAL = ['TERRAIN_SEA_TROPICAL', 'TERRAIN_SEA_DEEP_TROPICAL']
POLAR_WATER = ['TERRAIN_COAST_POLAR', 'TERRAIN_COAST_DEEP_POLAR', 'TERRAIN_SEA_POLAR', 'TERRAIN_SEA_DEEP_POLAR',
               'TERRAIN_OCEAN_POLAR', 'TERRAIN_TRENCH_POLAR']
OCEAN_TROPICAL = ['TERRAIN_OCEAN_TROPICAL', 'TERRAIN_TRENCH_TROPICAL']
OCEAN_ANY = ['TERRAIN_OCEAN', 'TERRAIN_OCEAN_POLAR', 'TERRAIN_OCEAN_TROPICAL', 'TERRAIN_TRENCH', 'TERRAIN_TRENCH_POLAR',
             'TERRAIN_TRENCH_TROPICAL']
ICE_WATER = ['TERRAIN_COAST_POLAR', 'TERRAIN_SEA_POLAR', 'TERRAIN_OCEAN_POLAR', 'TERRAIN_TRENCH_POLAR']  # FEATURE_ICE terrains
# cold terrains under peaks: the generic generator and C2C_World (the World script made the Snofru Earths) put Taiga and
# Jagged ("rocky cold") under many cold mountains; the player's map has 90 such peaks and none on Tundra/Permafrost/Ice
COLD_PEAK = ['TERRAIN_TAIGA', 'TERRAIN_TUNDRA', 'TERRAIN_PERMAFROST', 'TERRAIN_ICE', 'TERRAIN_JAGGED']

# ------------------------------------------------------------------------------------------------ unit lines
SHIP_COMBATS = ['UNITCOMBAT_WOODEN_SHIPS', 'UNITCOMBAT_STEAM_SHIPS', 'UNITCOMBAT_DIESEL_SHIPS', 'UNITCOMBAT_NUCLEAR_SHIPS',
                'UNITCOMBAT_SUBMARINE', 'UNITCOMBAT_TRADE']
POWERED_COMBATS = ['UNITCOMBAT_STEAM_SHIPS', 'UNITCOMBAT_DIESEL_SHIPS', 'UNITCOMBAT_NUCLEAR_SHIPS', 'UNITCOMBAT_SUBMARINE']
STEAM_X = 62                      # TECH_STEAM_POWER column: trade ships from here on are powered
EXPLORER_COMBATS = ['UNITCOMBAT_RECON', 'UNITCOMBAT_HUNTER']
AIR_EXCLUDED_COMBATS = ['UNITCOMBAT_MISSILE', 'UNITCOMBAT_DOOM']
AIR_EXCLUDED_AI = ['UNITAI_ICBM', 'UNITAI_MISSILE_AIR']     # one-shot weapons (the A-Bomb is a BOMBERS unit)
AIR_EXCLUDED = ['UNIT_BARRAGE_BALLOON']
AIR_EXTRA = ['UNIT_HZ_AIR_FREIGHTER']          # a flying LAND-domain trade unit (Horizons round 2)
CREW_COMBATS = ['UNITCOMBAT_SPACE_WORKER', 'UNITCOMBAT_TRADE', 'UNITCOMBAT_SETTLER', 'UNITCOMBAT_ENTERTAINER']
SPACE_CATS = ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_LUNAR', 'MAPCATEGORY_MARTIAN', 'MAPCATEGORY_VENUSIAN',
              'MAPCATEGORY_JOVIAN', 'MAPCATEGORY_TITANIC', 'MAPCATEGORY_SOLAR_SYSTEM']
CREW_EXCLUDED = ['UNIT_PLANET_PROBE', 'UNIT_SATELLITE', 'UNIT_INTERSTELLAR_PROBE', 'UNIT_CAPTURED_ASTEROID',
                 'UNIT_CAPTURED_COMET']        # unmanned probes, and captured bodies used as material


def ships(L, terrains):
    out = []
    for t, u in sorted(L.units.items()):
        if u.get('Domain') != 'DOMAIN_SEA' or u.get('Combat') not in SHIP_COMBATS or not L.unit_live(u):
            continue
        if u['maps'] and 'MAPCATEGORY_EARTH' not in u['maps']:
            continue
        if any(L.terrain_open(u, x) for x in terrains):
            out.append(t)
    return out


def powered_ships(L, terrains):
    out = []
    for t in ships(L, terrains):
        u = L.units[t]
        if u.get('Combat') in POWERED_COMBATS:
            out.append(t)
        elif u.get('Combat') == 'UNITCOMBAT_TRADE':
            pt = u.get('PrereqTech')
            if pt in L.techs and L.techs[pt]['x'] >= STEAM_X:
                out.append(t)
    return out


def submarines(L, terrains, feature):
    return [t for t in ships(L, terrains) if L.units[t].get('Combat') == 'UNITCOMBAT_SUBMARINE'
            and L.feature_open(L.units[t], feature)]


def explorers(L, terrains, extra=(), peak=False):
    out = []
    for t, u in sorted(L.units.items()):
        if not (u.get('Domain') == 'DOMAIN_LAND' and (u.get('Combat') in EXPLORER_COMBATS or t in extra)):
            continue
        if not L.unit_live(u) or (u['maps'] and 'MAPCATEGORY_EARTH' not in u['maps']):
            continue
        if peak and 'TERRAIN_PEAK' in u['timp'] and not L.tech_ok(u['tpass'].get('TERRAIN_PEAK')):
            continue
        if any(L.terrain_open(u, x) for x in terrains):
            out.append(t)
    return out


def aircraft(L):
    out = []
    for t, u in sorted(L.units.items()):
        if not L.unit_live(u):
            continue
        if (u.get('Domain') == 'DOMAIN_AIR' and u.get('Combat') not in AIR_EXCLUDED_COMBATS and t not in AIR_EXCLUDED
                and u.get('DefaultUnitAI') not in AIR_EXCLUDED_AI) or t in AIR_EXTRA:
            out.append(t)
    return out


def space_crew(L, terrain, route=(), water=False, feature=None):
    out = []
    for t, u in sorted(L.units.items()):
        if u.get('Domain') != 'DOMAIN_LAND' or u.get('Combat') not in CREW_COMBATS or t in CREW_EXCLUDED:
            continue
        if t.endswith('_REWARD') or not L.unit_live(u) or not (set(u['maps']) & set(SPACE_CATS)):
            continue
        if water and u.get('bCanMoveAllTerrain') != '1':
            continue
        if not L.terrain_open(u, terrain) or not all(L.terrain_open(u, r) for r in route):
            continue
        if feature and not L.feature_open(u, feature):
            continue
        out.append(t)
    return out


# ================================================================================================ DATA: the races
RACES = []


def race(name, era, opening, **kw):
    d = dict(name=name, era=era, opening=opening)
    d.update(kw)
    RACES.append(d)


def trophy(btype, name, advisor, pedia, strategy, art, maps=None, **fx):
    d = dict(type=btype, name=name, advisor=advisor, pedia=pedia, strategy=strategy, art=art, maps=maps or EARTH)
    d.update(fx)
    return d


# ------------------------------------------------------------------ 1. Ancient
race('ROUND_LIBYA', 'Ancient', 'TECH_SEAFARING', title='The Voyage Round Libya',
     goal=dict(kind='plot', line='ships', terrains=SEA_TROPICAL),
     goal_text='a ship in the open tropical sea (Tropical Sea plot)',
     open_body="Herodotus tells that Pharaoh Necho sent Phoenician crews south from the Red Sea to sail all the way round "
               "Libya, the land we call Africa. Each autumn they went ashore, sowed grain and waited for the harvest; in "
               "the third year they came home through the Pillars of Heracles. They swore that as they sailed round Libya "
               "the sun had stood on their right hand. Herodotus did not believe them. Every harbor wants to try, and "
               "the first ship to reach the open tropical sea will be famous.",
     open_button='Send our best ships south.',
     quest='The Voyage Round Libya[PARAGRAPH:1]Be the first civilization to bring a ship out into the open tropical sea: '
           'a Tropical Sea plot (open water two plots out from the coast, in the warm band near the equator). Galleys and '
           'most early ships need Seafaring to leave the coast; catamarans and triremes can sail at once, and every '
           'later ship counts too.',
     fail='The voyage round Libya is over: another civilization brought its ship into the open tropical sea first.',
     done_news='%s1_civ_adjective sailors have won the voyage round Libya: their ship has crossed the open tropical sea, '
               'and %s2_city is celebrating their return.',
     done_body='Our ship has come back from the open tropical sea, its hull green with weed and its crew brown as the '
               'sails. They saw coasts no one in %s2_city had ever heard of and traded with peoples who had always lived '
               'there, and they swear that far to the south the noon sun stood on their right hand. Let the doubters '
               'doubt. The voyage is ours, and the whole world is talking about it.',
     choices=[('trophy', 'Raise a stele by the harbor, carved with the sun on the right hand.'),
              ('golden', 'Proclaim a year of festivals in every port.'),
              ('gp', 'UNIT_MERCHANT', "Make the ship's master a merchant prince of the realm.")],
     art_open=('The voyage round Libya',
               'Dawn in a sun-bleached harbor on the Red Sea: three Phoenician merchant ships with curved prows, striped '
               'square sails and banks of oars push off southward. On the stone quay an Egyptian official in white linen '
               'holding a papyrus roll watches beside a small obelisk, while sailors carry the last jars of grain and '
               'water aboard.',
               'Warm gold dawn over turquoise water, a sense of setting out into the unknown; no text.'),
     art_done=('The sun on the right hand',
               'Noon far down the coast of Africa: a weathered Phoenician ship with a patched sail runs west along a '
               'green coast lined with baobab trees. The crew stare up in astonishment at the sun standing high in the '
               'northern sky; one sailor points at it while the helmsman looks down at his own shadow falling to the '
               'south.',
               'Bright tropical noon, deep blue sea, wonder on the faces; no text.'),
     trophy=trophy('BUILDING_HZ_STELE_OF_THE_SOUTHERN_SUN', 'Stele of the Southern Sun', 'ADVISOR_ECONOMY',
                   pedia="Herodotus, writing in the fifth century BC, records that the pharaoh Necho II, who ruled Egypt "
                         "from about 610 to 595 BC, sent ships crewed by Phoenicians down the Red Sea with orders to sail "
                         "round Libya, as the Greeks called Africa, and to come home by the Pillars of Heracles. Each "
                         "autumn the sailors landed, sowed grain and waited for the harvest before sailing on, and in the "
                         "third year they returned to Egypt. They reported that as they sailed round Libya they had the "
                         "sun on their right hand. Herodotus did not believe it. Many historians think this one detail is "
                         "the best reason to believe the voyage happened: a ship sailing west round the southern end of "
                         "Africa, south of the equator, has the noon sun to the north, on its right. No other record of "
                         "the voyage survives.",
                   strategy='A harbor monument to a famous ancient voyage: steady culture and tourism, an extra trade '
                            'route, seasoned crews for the ships built there and a stream of Great Merchants.',
                   art=('Stele of the Southern Sun',
                        'A tall sandstone stele standing on a harbor quay, carved in relief with a ship under sail and, '
                        'above it, a large sun disk with long rays. Calm blue sea and a moored ship behind; a garland of '
                        'flowers lies at the foot of the stone.',
                        'Building icon: the stele shape and the sun disk must read at 64 px; sandstone gold on sea blue; '
                        'no text or hieroglyphs that look like writing.'),
                   culture=4, trade=1, domain_xp=[('DOMAIN_SEA', 3)], gp=('UNIT_MERCHANT', 2), tourism=4),
     ai='Takes the stele (an unbuildable building is worth 300 x the speed factor to the AI, a great person 200). AI sea '
        'explorers wander into tropical seas on their own, so an AI can win this by chance soon after Seafaring.')

# ------------------------------------------------------------------ 2. Classical
race('CITY_OF_A_MILLION', 'Classical', 'TECH_CITY_PLANNING', title='The City of a Million',
     goal=dict(kind='city', minpop=45),
     goal_text='a city of 45 citizens (the size at which the census shows one million people)',
     open_body='Our planners have drawn a city that has never existed: aqueducts to bring rivers of clean water, granaries '
               'to feed a nation, theaters, markets and baths for a people as large as a whole kingdom. A million souls '
               'in one city is a number few have ever dreamed of, and the first city in the world to hold them will be '
               'remembered for as long as cities are built.',
     open_button='Lay out the streets, and let the city grow.',
     quest='The City of a Million[PARAGRAPH:1]Be the first civilization with a city of at least 45 citizens - the size '
           'at which the census of a city reaches one million people. This is a long race: it may last for many ages.',
     fail='The race for the first city of a million is over: another civilization counted its millionth citizen first.',
     done_news='The %s1_civ_adjective city of %s2_city has become the first city in the world to count a million people.',
     done_body='The census-takers of %s2_city have finished their count, checked it twice, and checked it again: a million '
               'people now live within its walls and suburbs, more than in any city that has ever stood. Its streets '
               'never empty, its markets never close, and its aqueducts carry whole rivers. Visitors from every land '
               'stand in the great square and simply stare.',
     choices=[('trophy', 'Set up a golden milestone in the forum, the point all roads count from.'),
              ('golden', 'Declare a year of games and feasts for the whole nation.'),
              ('gp', 'UNIT_GREAT_STATESMAN', "Give the city's prefect a seat on the great council.")],
     art_open=('Planning the great city',
               'Inside a hall of stone columns, architects in tunics lean over a huge painted plan of a city spread on a '
               'table, with aqueducts, forums and straight streets drawn in color. Through the tall windows a town of '
               'red-tiled roofs spreads toward the hills, where a new aqueduct strides across the plain on high arches.',
               'Warm afternoon light, a mood of ambition; no text or readable writing on the plan.'),
     art_done=('A city of a million',
               'A sweeping view over a vast ancient metropolis at its height: temples, colonnaded forums, apartment '
               'blocks, theaters and markets crowd the hills, aqueducts bring water from the far mountains, and dense '
               'crowds fill the streets around a great forum where a gilded bronze column gleams in the sun.',
               'Golden late-afternoon light, haze of a thousand hearths, overwhelming scale; no text.'),
     trophy=trophy('BUILDING_HZ_GOLDEN_MILESTONE', 'The Golden Milestone', 'ADVISOR_ECONOMY',
                   pedia="In 20 BC the emperor Augustus set up a gilded column in the Forum of Rome, the Golden "
                         "Milestone. Plutarch describes it as the column at which all the roads of Italy end, and it came "
                         "to be seen as the symbolic starting point of all the roads of the empire, although distances "
                         "along the roads were probably counted from the city gates. Rome under Augustus is usually named "
                         "as the first city in history to hold about a million people, although no full count of its "
                         "inhabitants survives - only the numbers of citizens who received free grain or gifts of money - "
                         "and modern estimates differ widely. Chang'an under the Tang emperors and Abbasid Baghdad are "
                         "thought to have reached a similar size centuries later; in Europe no city did so again until "
                         "London, around 1800. Of the milestone itself nothing certain survives; some marble fragments in "
                         "the Forum have long been thought to come from its base.",
                   strategy='The pride of the first city of a million: more contentment, more trade routes, more gold, '
                            'culture and tourism, and Great Statesmen to govern it all.',
                   art=('The Golden Milestone',
                        'A slender column of gilded bronze on a white marble base standing in a sunlit Roman forum, '
                        'with stone-paved roads leading away from it in several directions between colonnades.',
                        'Building icon: the golden column must read at 64 px; gold and white marble on blue sky; no '
                        'text.'),
                   happy=2, trade=2, gold=4, culture=3, commerce_mod=[10], gp=('UNIT_GREAT_STATESMAN', 2), tourism=6),
     ai='Takes the milestone. AI capitals grow large, so an AI often wins this long race; in a game whose cities are '
        'already larger than 45 it is won the turn it opens.')

race('THULE', 'Classical', 'TECH_SHIP_BUILDING', title='The Voyage to Thule',
     goal=dict(kind='plot', line='ships', terrains=POLAR_WATER),
     goal_text='a ship in polar waters (Polar Coast, Sea or Ocean plot)',
     open_body="A scholar from the southern ports has come back from the far north with a story no one believes. He "
               "sailed past the land of the tin miners into the far north, where in summer the night lasts only two or "
               "three hours, and on to Thule, beyond which lies a sea thick and sluggish with ice. The people of the "
               "north, he says, showed him where the sun goes to rest. Who will be the next to sail there?",
     open_button='Fit out a ship for the frozen north.',
     quest='The Voyage to Thule[PARAGRAPH:1]Be the first civilization to bring a ship into polar waters: any Polar Coast, '
           'Polar Sea or Polar Ocean plot, in the cold band near the top or bottom of the world. Coasts are open to '
           'every ship, so even early boats can try; plots covered by Ice cannot be entered.',
     fail='The voyage to Thule is over: another civilization reached the frozen sea first.',
     done_news='%s1_civ_adjective sailors have reached the frozen sea of the far north, and %s2_city is the first to '
               'hear their tales.',
     done_body='Our ship is home, its rigging still white with frost. The crew sailed north until the sun barely set at '
               'all, past islands where people fished, farmed and traded as their ancestors always had, and on to the '
               'edge of a strange sea that seemed neither land nor water nor air. In %s2_city the scholars are already '
               'arguing about what it all means. The sailors are just glad to be warm.',
     choices=[('trophy', "Set the navigator's gnomon in the market square, for every student to use."),
              ('golden', "Hold a festival for the sailors who came back from the world's end."),
              ('gp', 'UNIT_SCIENTIST', 'Give the navigator a school of astronomy of his own.')],
     art_open=('Sailing north',
               'A Greek merchant ship with one square sail runs north along a rocky green coast under a pale silver sky. '
               'At the bow a scholar in a woollen cloak holds a wax tablet and a short wooden rod, while a local fisherman '
               'in a small skin boat alongside points the way north across grey water.',
               'Cool silver-blue northern light, curiosity rather than danger; no text.'),
     art_done=('The frozen sea',
               'Midnight in high summer at the edge of the frozen sea: the sun just touches the horizon and lights a '
               'small Greek ship that rides gently among floating slush ice and drifting fog. The crew, wrapped in '
               'cloaks, stare at the strange mixture of sea, ice and mist ahead.',
               'Low golden midnight sun over icy blues and white mist; no text.'),
     trophy=trophy('BUILDING_HZ_GNOMON_OF_MASSALIA', 'Gnomon of Massalia', 'ADVISOR_SCIENCE',
                   pedia="Pytheas of Massalia, the Greek colony that is now Marseille, sailed out past the Pillars of "
                         "Heracles around 325 BC and wrote a book, On the Ocean, about what he found. The book is lost, "
                         "but later writers quote it. He described Britain and the tin mines of its southwestern tip, and "
                         "an island called Thule six days' sail to the north, near a frozen sea. In the far north, he "
                         "wrote, the summer night lasted only two or three hours; Geminus quotes him: the barbarians "
                         "showed us where the sun goes to rest. Strabo called him a liar. Yet Pytheas had measured the latitude of his home city with a "
                         "gnomon, the upright rod of a sundial, so well that Hipparchus still used his figure two centuries "
                         "later, and today he is remembered as a careful observer.",
                   strategy="A scholar's instrument in a scholar's city: steady research and education, Great "
                            "Scientists, and a little culture from the visitors who come to see it.",
                   art=('Gnomon of Massalia',
                        'A bronze gnomon - a tall upright rod on a flat stone dial cut with straight lines - casting a '
                        'long clean shadow across the dial, on a terrace above a harbor with the sea behind.',
                        'Building icon: the rod and its shadow must read at 64 px; bronze and warm stone on blue; no '
                        'text or numerals.'),
                   research=5, culture=2, gp=('UNIT_SCIENTIST', 2), education=10, tourism=2),
     ai='Takes the gnomon. Polar coasts are reached by AI exploring boats sooner or later, so the AI can win it.')

# ------------------------------------------------------------------ 3. Medieval
race('OPEN_OCEAN', 'Medieval', 'TECH_CARTOGRAPHY', title='Across the Open Ocean',
     goal=dict(kind='plot', line='ships', terrains=OCEAN_TROPICAL),
     goal_text='an ocean-going ship in the open tropical ocean (Tropical Ocean plot)',
     open_body='Our mapmakers have drawn every coast our ships have seen, and their charts end where the land ends. Yet '
               'sailors tell of the navigators of the far ocean, who cross thousands of miles of open water with no chart '
               'at all, reading the stars, the swells, the clouds and the flight of birds, and who found islands at the '
               'very ends of the world. If they could do it, so can we.',
     open_button='Build ships for the open ocean, and learn to read the stars.',
     quest="Across the Open Ocean[PARAGRAPH:1]Be the first civilization to bring a ship into the open tropical ocean: a "
           "Tropical Ocean plot, three or more plots from any land in the warm band near the equator. Only ocean-going "
           "ships get there: the dhow from Cartography, caravels and their kin from Compass, cogs, knarrs and galleasses "
           "once you know Astronomy, and every later ship.",
     fail='The race across the open ocean is over: another civilization crossed it first.',
     done_news='A %s1_civ_adjective ship has crossed the open ocean of the tropics, and %s2_city has heard the news first.',
     done_body='Our ship has come home across the open ocean, out of sight of land for weeks on end. The crew learned to '
               'read the long swells and the evening stars, and they followed the birds when the water ran short. On the '
               'far side they found islands already home to people whose ancestors had come by canoe centuries before. '
               'In %s2_city everyone wants to hear the story twice.',
     choices=[('trophy', 'Build a great voyaging canoe in honor of the first wayfinders.'),
              ('golden', 'Let every harbor ring its bells for the returning crew.'),
              ('gp', 'UNIT_GREAT_ADMIRAL', 'Make the navigator admiral of the fleet.')],
     art_open=('The wayfinders',
               'Night on the open Pacific: a navigator stands at the stern of a great double-hulled voyaging canoe with '
               'crab-claw sails, studying a band of rising stars low over the horizon and feeling the long ocean swell, '
               'while the crew rest under a thatched deck shelter between the hulls.',
               'Deep indigo night, brilliant stars and faint sea glow; respectful, no invented sacred symbols or tattoo '
               'patterns; no text.'),
     art_done=('Out of sight of land',
               'A small three-masted ocean ship under full sail far out on the open tropical ocean, flying fish leaping '
               'from the bow wave, frigate birds circling overhead and a tall white cloud on the horizon that marks an '
               'island still out of sight.',
               'Bright tropical blues and whites, a sense of vastness and hope; no text or flags with emblems.'),
     trophy=trophy('BUILDING_HZ_GREAT_VOYAGING_CANOE', 'The Great Voyaging Canoe', 'ADVISOR_CULTURE',
                   pedia="The first people to cross the open eastern Pacific were Polynesian navigators, heirs to "
                         "thousands of years of Austronesian seafaring, sailing double-hulled canoes. Without compass or "
                         "chart they read the rising and setting points of stars, the shape of "
                         "the ocean swells, the clouds that gather over land and the flight of sea birds. Moving east from "
                         "Samoa and Tonga, they reached the islands of eastern Polynesia, then Hawaii, Rapa Nui and "
                         "finally Aotearoa, New Zealand, around 1250 to 1300: the last large habitable lands on Earth to "
                         "be settled. The sweet potato, a plant of the Americas, was growing in Polynesia long before any "
                         "European ship arrived, so most scholars think their canoes reached South America and came back. "
                         "It was one of the greatest feats of seafaring in history, made without any instruments at all.",
                   strategy='A living legacy of the greatest seafarers: ships built here start with more experience, the '
                            'city gains culture, tourism and contentment, and Great Admirals are born to it.',
                   art=('The Great Voyaging Canoe',
                        'A large double-hulled voyaging canoe with two crab-claw sails, seen from the side on bright blue '
                        'water with a low island on the horizon.',
                        'Building icon: the twin hulls and crab-claw sails must read at 64 px; warm wood and ocean blue; '
                        'no text.'),
                   happy=1, culture=5, domain_xp=[('DOMAIN_SEA', 4)], gp=('UNIT_GREAT_ADMIRAL', 2), tourism=6),
     ai='Takes the canoe. AI sea explorers (dhows, caravels) roam the oceans, so an AI may well win it.')

# ------------------------------------------------------------------ 4. Renaissance
race('LONGITUDE', 'Renaissance', 'TECH_NAVIGATION', title='The Longitude Prize',
     # no plot condition (review finding 5): with bPickCity the DLL picks ONE random qualifying city per turn and only
     # then searches its plots, so a civilization with many inland clock cities could lose the race to a later rival
     goal=dict(kind='city', buildings=['BUILDING_TOWNCLOCK', 'BUILDING_WATCHMAKERS_SHOP'],
               techs=['TECH_NAVIGATION'],
               replaced_ok={'BUILDING_WATCHMAKERS_SHOP': 'its replacement, the Hypermarket, is no clock; the Townclock '
                                                         'never goes obsolete and keeps the goal open'}),
     goal_text='Navigation, and a city with a Townclock or Watchmaker\'s Shop',
     open_body="Our navigators can read their latitude from the noon sun, but east and west they still guess, and guessing "
               "has put whole fleets on the rocks. The government offers a fortune for a method that works: perhaps a "
               "clock that keeps perfect time on a pitching deck, perhaps tables of the moon's path among the stars. "
               "Astronomers and clockmakers alike are sharpening their tools. Whoever succeeds first will change the sea "
               "forever.",
     open_button='Announce the prize, and let astronomers and clockmakers compete.',
     quest="The Longitude Prize[PARAGRAPH:1]Be the first civilization that knows Navigation and has a city with a "
           "Townclock or a Watchmaker's Shop (a Watchmaker's Shop works only with Jewelry). The city need not lie on the "
           "coast: its clockmakers send their timekeeper to the fleet.",
     fail='The Longitude Prize has been won: another civilization solved the problem of longitude first.',
     done_news='Clockmakers of the %s1_civ_adjective city of %s2_city have built a sea clock that finds longitude, and '
               'won the Longitude Prize.',
     done_body='The clockmakers of %s2_city have built a timekeeper that does not care how the ship rolls. On a trial '
               'voyage across the open sea it lost only a few seconds in many weeks, and the navigator, comparing its '
               'time with the noon sun, found his longitude to within a few miles. The astronomers grumble that their '
               'tables are nearly ready too. The prize committee is still arguing. The sailors already know who won.',
     choices=[('trophy', 'Keep the sea watch in the city hall, and copy it for every ship.'),
              ('golden', 'Declare a holiday for the clockmakers and the sailors alike.'),
              ('gp', 'UNIT_GREAT_ENGINEER', 'Make the clockmaker master of the royal workshops.')],
     art_open=('The clockmaker',
               "A lamp-lit workshop of the 1730s: a clockmaker in a leather apron bends over a large brass sea clock with "
               "interlinked balance arms and gleaming wheels, tools spread on the bench. Through the window tall ships "
               "ride at anchor in a grey harbor.",
               'Warm lamplight on brass against the cool grey harbor outside; no text, numerals or readable dials.'),
     art_done=('Landfall by the clock',
               'The quarterdeck of a sailing warship in a tropical sea at noon: a navigator raises a sextant toward the '
               'sun while an officer holds open a padded box containing a large silver watch; other officers lean in to '
               'look as a green island rises on the horizon exactly where the watch said it would.',
               'Bright noon light on white sails and blue sea, the triumph of precision; no text or numerals.'),
     trophy=trophy('BUILDING_HZ_HARRISONS_SEA_WATCH', "Harrison's Sea Watch", 'ADVISOR_SCIENCE',
                   pedia="In 1714, urged on by the mathematicians William Whiston and Humphry Ditton, the British "
                         "Parliament offered up to twenty thousand pounds for a practical way to find longitude at sea. "
                         "Astronomers worked on tables of the moon's motion; John Harrison, a self-taught carpenter and "
                         "clockmaker, born in Yorkshire and raised in Lincolnshire, spent most of his life building marine "
                         "timekeepers "
                         "instead. His fourth, a large watch now called H4, lost only about five seconds on a trial voyage "
                         "to Jamaica in 1761 and 1762. The Board of Longitude remained doubtful and never paid him the full "
                         "prize, but in 1773, after King George III took his side, Parliament granted him a large award. "
                         "Captain Cook carried a copy of H4 on his second voyage and praised it highly.",
                   strategy='Precise timekeeping for a seafaring nation: research, gold and culture, an extra trade '
                            'route, and Great Engineers among the city\'s craftsmen.',
                   art=("Harrison's Sea Watch",
                        'A large silver pocket watch with a plain white enamel face and ornate blued hands, lying open '
                        'in a velvet-lined wooden box beside a brass sextant.',
                        'Building icon: the round watch face must read at 64 px; silver, deep red velvet and brass; no '
                        'text or numerals.'),
                   gold=3, research=5, culture=2, trade=1, gp=('UNIT_GREAT_ENGINEER', 2), tourism=3),
     ai='Takes the sea watch. Any AI with Navigation and a Townclock wins it at once.')

# ------------------------------------------------------------------ 5. Industrial
race('AROUND_THE_WORLD', 'Industrial', 'TECH_JOURNALISM', title='Around the World against the Clock',
     goal=dict(kind='plot', line='powered_ships', terrains=OCEAN_ANY, techs=['TECH_RAILROAD']),
     goal_text='Railroad, and a powered ship on the open ocean (Ocean plot of any climate)',
     open_body='One of our reporters has had an idea that will sell a million copies: let her go around the whole world '
               'by steamship and railway, faster than anyone has ever gone, and print every telegram she sends. '
               'Within hours a rival magazine has sent its own reporter the other way round. Steamers are booked, trains '
               'are timed to the minute, and readers everywhere are placing bets.',
     open_button='Wish our reporter luck, and book the fastest steamer.',
     quest='Around the World against the Clock[PARAGRAPH:1]Be the first civilization that knows Railroad and has a '
           'powered ship out on the open ocean: any Ocean plot, of any climate. Paddle steamers, iron frigates, transports, '
           'steam and diesel warships, submarines, powered merchant ships and every later powered ship count; sailing '
           'ships and ironclads do not.',
     fail='The race around the world is over: another civilization\'s reporter came home first.',
     done_news='A %s1_civ_adjective reporter has come home after racing around the world by steamship and railway, '
               'cheered by crowds in %s2_city.',
     done_body='She left with one small bag and came home with the whole world in it: steamers across three oceans, trains '
               'across two continents, a race against storms, missed connections and a rival going the other way, and a '
               'crowd of thousands waiting at the station in %s2_city when her train pulled in. The newspapers sold out '
               'by noon. The world, everyone agrees, has become smaller.',
     choices=[('trophy', 'Put her famous little gripsack on show in the city museum.'),
              ('golden', 'Declare a holiday, and let the whole nation read the story.'),
              ('gp', 'UNIT_ARTIST', 'Hire the reporter to write for the whole nation.')],
     art_open=('Off around the world',
               'A busy steamship pier on a crisp November morning in 1889: a young woman reporter in a plain long dark '
               'coat and a small travelling cap, carrying a single small leather bag, walks briskly up the gangway of a '
               'big black-hulled steamship with two funnels, while newspapermen and onlookers wave hats from the pier.',
               'Crisp morning light, smoke and bustle; no text, signs or numbers.'),
     art_done=('Home in seventy-two days',
               'A railway station platform at night packed with cheering crowds under gas lamps: a special train steams '
               'in, and the young woman reporter in her dark coat waves from the carriage step, holding her small bag, '
               'as hats fly into the air and a brass band plays.',
               'Warm gaslight and steam, pure celebration; no text, signs or banners with writing.'),
     trophy=trophy('BUILDING_HZ_NELLIE_BLYS_GRIPSACK', "Nellie Bly's Gripsack", 'ADVISOR_CULTURE',
                   pedia="On 14 November 1889 Nellie Bly, a reporter for the New York World, set out from Hoboken to "
                         "travel around the world faster than the eighty days of Jules Verne's famous novel, carrying "
                         "little more than one small gripsack. The same day the magazine Cosmopolitan sent another "
                         "reporter, Elizabeth Bisland, the other way round. Bly crossed the Atlantic, visited Verne himself "
                         "at Amiens, and went on by ship and train through Suez, Ceylon, Singapore, Hong Kong and Japan, "
                         "then across the Pacific and across the United States by special train. She reached New Jersey on "
                         "25 January 1890, after 72 days, 6 hours and 11 minutes. Bisland, delayed by a slow Atlantic "
                         "crossing, reached New York on 30 January, after about seventy-six days. Both had beaten the "
                         "eighty days.",
                   strategy='A famous keepsake that draws crowds: strong tourism and culture, a little contentment, an '
                            'extra trade route and Great Artists among the city\'s writers.',
                   art=("Nellie Bly's Gripsack",
                        'A small worn brown leather hand bag (a gripsack) with brass clasps and a short handle, resting '
                        'on a folded world map beside a steamship ticket.',
                        'Building icon: the little bag must read at 64 px; brown leather on warm cream; no text or '
                        'readable writing.'),
                   happy=1, trade=1, culture=6, gp=('UNIT_ARTIST', 2), tourism=8),
     ai='Takes the gripsack. Any AI with Railroad and a steamship or transport crossing an ocean can win it.')

race('SOUTH_POLE', 'Industrial', 'TECH_METEOROLOGY', title='The Race to the Pole',
     goal=dict(kind='plot', line='explorers', terrains=['TERRAIN_ICE']),
     goal_text='an explorer (scout, recon or hunter line) on ice-covered land (Ice plot)',
     open_body='Beyond the last coasts and the floating ice lies a land buried under ice more than a mile thick, where '
               'no one has ever lived, and somewhere in its middle is the Pole. Our explorers have studied the peoples of '
               'the far north, who cross the ice with dogs, sledges and fur clothing, and they believe it can be reached. '
               'Other nations believe the same, and whoever stands at the bottom of the world first will be remembered '
               'for ever.',
     open_button='Train the dogs, wax the skis, and sail for the ice.',
     quest='The Race to the Pole[PARAGRAPH:1]Be the first civilization to have an explorer stand on ice-covered land: '
           'any plot of Ice terrain. Explorers are the scout and hunter lines: wanderers, scouts, guides, explorers, '
           'adventurers, survey parties, trackers, hunters, rangers and every later recon unit such as the motorcycle.',
     fail='The race to the Pole is over: another civilization\'s explorers got there first.',
     done_news='%s1_civ_adjective explorers have reached the Pole and come back to tell of it. %s2_city has given them a '
               'hero\'s welcome.',
     done_body='Our expedition has reached the Pole. They travelled light and fast, on skis and with dog teams, the way '
               'the peoples of the far north had taught them, and at the very end of the world they left a small tent '
               'with a flag and a letter inside. They came back thin, frostbitten and laughing. In %s2_city the bells '
               'are ringing. Somewhere behind them, another party is still out on the ice.',
     choices=[('trophy', "Pitch a copy of the polar tent in the square, with the expedition's letters."),
              ('golden', 'Declare a national day of the explorers.'),
              ('gp', 'UNIT_GREAT_HUNTER', "Make the expedition's best dog driver master of our explorers.")],
     art_open=('Bound for the ice',
               'An expedition camp at the edge of a vast ice shelf under a pale sky: dog teams being harnessed to wooden '
               'sledges, men in fur anoraks waxing long skis beside a wooden hut, and a three-masted ship moored against '
               'the ice in the bay behind.',
               'Cold blue-white light, eager preparation; no text or flags with emblems.'),
     art_done=('The tent at the Pole',
               'A tiny canvas tent with a plain flag on top stands alone on an endless flat white plateau under a low '
               'sun. Five figures in fur clothing, with skis and dog sledges, stand beside it, their long blue shadows '
               'stretching across the snow.',
               'Dazzling white and pale gold, vast emptiness; the flag plain cloth without any national emblem; no text.'),
     trophy=trophy('BUILDING_HZ_POLHEIM', 'Polheim', 'ADVISOR_SCIENCE',
                   pedia="On 14 December 1911 five Norwegians - Roald Amundsen, Olav Bjaaland, Helmer Hanssen, Sverre "
                         "Hassel and Oscar Wisting - reached the South Pole with dog sledges and skis. Amundsen had learned "
                         "to travel and dress for the cold from the Netsilik Inuit during his earlier voyage through the "
                         "Northwest Passage. At the Pole they pitched a small tent, which they named Polheim, and left a "
                         "letter inside it. The next to arrive were the five men of Robert Falcon Scott's British party, "
                         "who reached the Pole on 17 January 1912 and found the tent. All five died on the march back, the "
                         "last three only about eighteen kilometers from a supply depot. Their journals, found in their "
                         "tent the following spring, are among the most moving documents of exploration.",
                   strategy='Honors the hardiest explorers: recon and hunter units trained here start with experience, '
                            'and the city gains health, research, culture and tourism.',
                   art=('Polheim',
                        'A small conical canvas tent with a plain pennant on its pole, standing alone on smooth white '
                        'snow under a deep blue polar sky.',
                        'Building icon: the tent silhouette must read at 64 px; white, blue and canvas brown; no text.'),
                   health=2, research=3, culture=4, combat_xp=[('UNITCOMBAT_RECON', 4), ('UNITCOMBAT_HUNTER', 4)],
                   tourism=6),
     ai='Takes the tent. AI explorers rarely head for the poles on purpose, so a human who sends an explorer usually wins.')

# ------------------------------------------------------------------ 6. Atomic
race('ORTEIG_PRIZE', 'Atomic', 'TECH_FLIGHT', title='The Orteig Prize',
     goal=dict(kind='city', buildings=['BUILDING_AIRPORT', 'BUILDING_AIRFIELD', 'BUILDING_COMMERCIAL_AIRPORT',
                                       'BUILDING_AEROSPACE_COMPLEX'], line='aircraft'),
     goal_text='a working airport, airfield or later air base in a city, and any aircraft of your own',
     open_body='A hotel owner who loves aviators has put up a fortune in prize money for the first airplane to fly '
               'nonstop from one great city to another across the ocean. Aircraft are fragile, engines fail, and the fuel '
               'for such a flight weighs more than any plane can lift - or so the experts say. Already crews in several '
               'countries are testing their machines, and every newspaper keeps a front page ready.',
     open_button='Let our aviators try for the prize.',
     quest='The Orteig Prize[PARAGRAPH:1]Be the first civilization with a working Airport, Airfield, Commercial Airport or '
           'Aerospace Complex in one of its cities (they need the Aircraft resource) while it owns at least one aircraft: '
           'early fighters, airships, seaplanes, bombers, recon planes, air freighters or any later aircraft. Missiles, '
           'bombs and barrage balloons do not count.',
     fail='The Orteig Prize has been won: another civilization\'s aviators flew the ocean first.',
     done_news='A %s1_civ_adjective aviator has flown nonstop across the ocean and landed before a crowd of thousands at '
               'the airfield of %s2_city.',
     done_body='Thirty-three hours alone in a tiny cockpit, fighting sleep, fog and ice, navigating by compass over an '
               'ocean with no landmarks at all - and then, at night, the lights of a great city below. A hundred thousand '
               'people broke through the fences of the airfield at %s2_city to carry the pilot on their shoulders. '
               'Tomorrow every nation will want an air service. Today the sky belongs to us.',
     choices=[('trophy', "Hang the prize and the pilot's goggles in the airport hall."),
              ('golden', 'Throw the biggest parade the country has ever seen.'),
              ('gp', 'UNIT_GREAT_ENGINEER', 'Put the pilot in charge of building a national air service.')],
     art_open=('Waiting for the weather',
               'A hangar at misty dawn in the 1920s: mechanics push a small silver single-engine monoplane out onto a '
               'muddy airfield while its tanks are filled, and a lone pilot in a leather jacket and flying helmet '
               'studies a map spread on the wing.',
               'Misty dawn greys and silver, quiet tension; no text or registration letters.'),
     art_done=('The landing',
               'Night at a great airfield on the edge of a city: a small silver monoplane rolls to a stop under crossing '
               'searchlight beams while an enormous crowd surges across the grass toward it, waving hats, with the lights '
               'of the city glowing on the horizon.',
               'Dramatic searchlights in the dark, joyful chaos; no text.'),
     trophy=trophy('BUILDING_HZ_ORTEIG_PRIZE', 'The Orteig Prize', 'ADVISOR_ECONOMY',
                   pedia="In 1919 Raymond Orteig, a French-born hotel owner in New York, offered twenty-five thousand "
                         "dollars for the first nonstop flight between New York and Paris. The first nonstop crossing of "
                         "the Atlantic was made that same year by John Alcock and Arthur Whitten Brown, from Newfoundland "
                         "to Ireland, but no plane could yet carry fuel for the longer flight. By 1927 several could, and "
                         "the race cost lives: the French aviators Charles Nungesser and Francois Coli took off from Paris "
                         "in May and were never seen again. On 20 and 21 May 1927 Charles Lindbergh flew alone from Long "
                         "Island to Le Bourget in thirty-three and a half hours, and a huge crowd met him in the dark. "
                         "Within about a decade airliners were crossing the oceans.",
                   strategy='The trophy of the air age: aircraft built here start with experience, and the city gains '
                            'trade, culture and tourism, with Great Engineers to build the airlines.',
                   art=('The Orteig Prize',
                        'A framed prize certificate with a large gold seal, a pair of leather flying goggles hanging over '
                        'one corner of the frame, and the silhouette of a small silver monoplane behind.',
                        'Building icon: the goggles and gold seal must read at 64 px; no readable writing on the '
                        'certificate; no text.'),
                   trade=1, culture=5, domain_xp=[('DOMAIN_AIR', 4)], gp=('UNIT_GREAT_ENGINEER', 2), tourism=8),
     ai='Takes the prize. The AI builds airports and aircraft as a matter of course, so this is a race against the AI.')

race('NORTH_POLE', 'Atomic', 'TECH_SUBMARINE_WARFARE', title='The Pole beneath the Ice',
     goal=dict(kind='plot', line='submarines', terrains=ICE_WATER, feature='FEATURE_ICE', tplot=False),
     goal_text='a submarine under the polar sea ice (a water plot covered by Ice)',
     open_body='For more than a century the North Pole defeated every expedition. Two explorers each claimed to have '
               'reached it by sledge, and to this day no one can say whether either did; an airship has flown over it; '
               'but no ship can sail there, for the pole lies in the middle of a frozen ocean. A ship that sails beneath '
               'the sea need not fear the ice above it, and the first to pass under the pole will be remembered.',
     open_button='Order a submarine fitted for the polar ice.',
     quest='The Pole beneath the Ice[PARAGRAPH:1]Be the first civilization to bring a submarine under the polar sea ice: '
           'any water plot covered by Ice. Submarines, U-boats and the attack, nuclear, stealth, unmanned and fusion '
           'submarines count; they are the only ships that can pass beneath the ice.',
     fail='The race to the pole beneath the ice is over: another civilization\'s submarine got there first.',
     done_news='A %s1_civ_adjective submarine has passed beneath the polar ice and come out on the other side, and %s2_city '
               'is cheering its crew.',
     done_body='For four days our submarine ran blind beneath a roof of ice, its crew watching the instruments and '
               'listening to the floes grind overhead. At the very top of the world the navigator announced the position, '
               'the crew cheered quietly, and the ship sailed on and out into open water on the far side. The message '
               'flashed home to %s2_city in three words: ninety degrees north.',
     choices=[('trophy', "Set a pole marker in the harbor, with the ship's log beside it."),
              ('golden', 'Let every ship in the fleet sound its horn for the crew.'),
              ('gp', 'UNIT_SCIENTIST', "Give the expedition's scientists a polar institute of their own.")],
     art_open=('Fitting out for the ice',
               'A long dark submarine lies at a snowy Arctic pier among floating ice floes under a low pale sun; crew in '
               'heavy parkas carry crates aboard, and the conning tower is dusted with frost.',
               'Steel grey and icy blue, purposeful calm; no hull numbers or flags; no text.'),
     art_done=('Beneath the ice',
               'Seen from under the sea: a long submarine glides through blue-green water beneath a vast ceiling of '
               'rough pack ice, faint shafts of light falling through cracks and leads in the ice above it.',
               'Underwater blue-green gloom with pale shafts of light; no text.'),
     trophy=trophy('BUILDING_HZ_NINETY_DEGREES_NORTH', 'Ninety Degrees North', 'ADVISOR_SCIENCE',
                   pedia="In 1908 Frederick Cook with two Inuit companions, Ahwelah and Etukishook, and in 1909 Robert "
                         "Peary with Matthew Henson and four Inuit companions, Ootah, Egingwah, Seegloo and Ooqueah, each "
                         "claimed to have reached the North Pole by sledge. "
                         "Neither claim has ever been proved, and both are doubted. In 1926 the airship Norge, carrying "
                         "Roald Amundsen, Lincoln Ellsworth and Umberto Nobile, flew over the pole, the first sighting that "
                         "no one disputes. No ship could follow, because the pole lies in the middle of a frozen ocean. On "
                         "3 August 1958 the nuclear-powered submarine USS Nautilus, under Commander William Anderson, "
                         "passed beneath the pole on a voyage of four days under the Arctic ice from the Pacific to the "
                         "Atlantic, and radioed home three words: Nautilus ninety north.",
                   strategy='Honors the voyage under the ice: submarines built here start with experience, and the city '
                            'gains research, Great Scientists and tourism.',
                   art=('Ninety Degrees North',
                        'A simple stone marker topped with a brass compass rose standing on white ice, with the dark '
                        'conning tower of a submarine breaking through the ice behind it.',
                        'Building icon: the compass rose must read at 64 px; brass, white and dark steel; no letters; '
                        'no text.'),
                   research=6, culture=2, combat_xp=[('UNITCOMBAT_SUBMARINE', 4)], gp=('UNIT_SCIENTIST', 2), tourism=4),
     ai='Takes the marker. AI submarines seldom go near the ice, so this race usually goes to a human who tries.')

race('EVEREST', 'Atomic', 'TECH_MODERN_SPORTS', title='The Summit of the World',
     goal=dict(kind='plot', line='climbers', terrains=COLD_PEAK, plottype=0),
     goal_text='an explorer or mountain infantry on a Peak in cold country (Taiga, Tundra, Permafrost, Ice or Jagged)',
     open_body='The highest summits in the world have turned back climber after climber with wind, cold and air too thin '
               'to breathe. Now there are oxygen sets that work, boots and tents made of new materials, and above all '
               'the mountain peoples who know the high valleys and climb as well as anyone alive. Several nations are '
               'planning expeditions, and the first climbers to stand on top will be remembered for as long as people '
               'climb.',
     open_button='Send our best climbers, with the finest mountaineers of the high valleys.',
     quest='The Summit of the World[PARAGRAPH:1]Be the first civilization to put a climber on a summit in cold country: '
           'a Peak on Taiga, Tundra, Permafrost, Ice or Jagged terrain. Climbers are the scout and hunter lines - scouts, guides, '
           'explorers, adventurers, survey parties, trackers, hunters, rangers and every later recon unit - and mountain '
           'infantry. Since Mountaineering, peaks are open to every land unit.',
     fail='The race to the summit of the world is over: another civilization\'s climbers stood on top first.',
     done_news='Two %s1_civ_adjective climbers have stood on the highest summit on Earth, and %s2_city is celebrating.',
     done_body='At half past eleven in the morning two climbers stood where no one had ever stood: a mountaineer born in '
               'the high valleys below the mountain and a beekeeper from the far side of the world, roped together as '
               'equals. They '
               'stayed about fifteen minutes, took a photograph, left a small offering in the snow and started down. When '
               'the news reached %s2_city, people danced in the streets.',
     choices=[('trophy', 'Bring the summit ice axe home, flags and all, to the city museum.'),
              ('golden', 'Let the whole nation celebrate the day we stood on top of the world.'),
              ('gp', 'UNIT_GREAT_STATESMAN', 'Send the two climbers abroad as envoys of goodwill.')],
     art_open=('Base camp',
               'A mountaineering base camp below a huge icefall: rows of canvas tents on rocky glacier ice, porters '
               'resting beside their loads, climbers checking oxygen bottles, and lines of plain colored cloth flags '
               'fluttering on cords. Far above, the summit pyramid of the highest mountain trails a long plume of snow.',
               'Clear high-altitude blue and crisp light; the cloth flags plain colors with no script; no text.'),
     art_done=('On top of the world',
               'On a narrow snowy summit against a deep blue sky, a climber in a down suit and oxygen mask holds an ice '
               'axe high, four small plain colored flags fluttering from it, while a second roped climber kneels beside '
               'him; an endless sea of white peaks lies far below.',
               'Deep stratospheric blue and brilliant sun, triumphant but respectful; flags plain colors without '
               'emblems; no text.'),
     trophy=trophy('BUILDING_HZ_SUMMIT_ICE_AXE', 'The Summit Ice Axe', 'ADVISOR_CULTURE',
                   pedia="Everest - Chomolungma in Tibetan, Sagarmatha in Nepali - was first climbed, as far as anyone "
                         "can prove, on 29 May 1953 by Tenzing Norgay, a Sherpa mountaineer, and Edmund Hillary, a "
                         "beekeeper from New "
                         "Zealand, members of a British expedition led by John Hunt. Thirty years of attempts came before "
                         "them: George Mallory and Andrew Irvine vanished high on the mountain in 1924, and in 1952 a Swiss "
                         "party in which Raymond Lambert climbed with Tenzing came within a few hundred meters of the top. "
                         "The best-known picture from the summit shows Tenzing holding up his ice axe, hung with the flags "
                         "of the United Nations, Britain, Nepal and India. At first both men said only that they had "
                         "reached the summit together; in his autobiography of 1955 Tenzing wrote that Hillary had stepped "
                         "onto it first.",
                   strategy='A symbol of courage shared: lasting contentment and health, culture and strong tourism, and '
                            'recon units trained here start with experience.',
                   art=('The Summit Ice Axe',
                        'An ice axe with a wooden shaft and steel head planted in snow on a summit, four small pennants '
                        'in plain colors tied to it and streaming in the wind against a deep blue sky.',
                        'Building icon: the axe and pennants must read at 64 px; plain colored pennants without '
                        'emblems; no text.'),
                   happy=3, health=1, culture=6, combat_xp=[('UNITCOMBAT_RECON', 3)], tourism=10),
     ai='Takes the ice axe. AI explorers climb peaks now and then, but a human who sends a climber to the cold peaks is '
        'usually first.')

# ------------------------------------------------------------------ 7. Information
race('CHESS_MACHINE', 'Information', 'TECH_COMPUTER_SCIENCE', title='The Chess Machine',
     goal=dict(kind='city', buildings=['BUILDING_SUPERCOMPUTER', 'BUILDING_OPTRONIC_SUPERCOMPUTER'], minpop=25,
               techs=['TECH_INFORMATION_LIFESTYLE']),
     goal_text='Information Lifestyle, and a Supercomputer in a city of 25 citizens',
     open_body='Two of our mathematicians have published a remarkable idea: a machine that plays chess, not by trickery '
               'but by calculation, weighing thousands of possible moves and choosing the best. Today our computers fill '
               'whole rooms and lose to schoolchildren. But machines grow faster every year, the champion of the world '
               'is only human, and the makers of the first machine to beat a reigning champion will be remembered.',
     open_button='Fund the chess machine, and let the programmers begin.',
     quest='The Chess Machine[PARAGRAPH:1]Be the first civilization that has entered the Information Age (knows '
           'Information Lifestyle) and has a city of at least 25 citizens with a Supercomputer or an Optronic '
           'Supercomputer. A long race: it opens with Computer Science and is won ages later.',
     fail='The race for the chess machine is over: another civilization\'s machine beat the world champion first.',
     done_news='A %s1_civ_adjective computer in %s2_city has beaten the reigning world chess champion in a full match.',
     done_body='The match in %s2_city is over. Six games, a packed hall, millions watching on screens around the world, '
               'and at the end the reigning world champion stood up from the board, beaten by a machine. The engineers '
               'who built it looked almost embarrassed. The champion asked for a rematch. Commentators everywhere are '
               'asking what else machines will learn to do, and nobody is quite sure of the answer.',
     choices=[('trophy', 'Keep the board from the last game, with the pieces just as they stood.'),
              ('golden', 'Declare a holiday of science, and let the schools celebrate.'),
              ('gp', 'UNIT_SCIENTIST', "Give the machine's designers a laboratory of their own.")],
     art_open=('Teaching a machine to play',
               'A computer room of the 1950s: tall cabinets of glowing vacuum tubes and blinking lamps, loops of punched '
               'paper tape, and in front of them a mathematician at a small table with a wooden chessboard, working out '
               'a move with pencil and notepad as if he were the machine.',
               'Warm tube glow and mid-century greys; no readable numbers; no text.'),
     art_done=('The champion resigns',
               'A hushed hall with a small stage under bright lights: a lone chess player sits at the board with his head '
               'in his hands, facing a monitor that shows the machine\'s move, while an operator moves the piece and a '
               'silent audience watches from the dark.',
               'Dramatic spotlight, tension and quiet; no logos or screens with writing; no text.'),
     trophy=trophy('BUILDING_HZ_CHAMPIONS_CHESSBOARD', "The Champion's Chessboard", 'ADVISOR_SCIENCE',
                   pedia="The first true chess-playing automaton was El Ajedrecista, built in 1912 by the Spanish "
                         "engineer Leonardo Torres Quevedo; it played a single endgame, king and rook against king, and "
                         "always won it, and unlike the famous automaton of the 1770s there was no one hidden inside. In "
                         "1950 Claude Shannon described how a computer could play a full game. Alan Turing and David "
                         "Champernowne had already written a chess program, but no computer of the day could run it, so "
                         "in 1952 Turing worked it through by hand. Programs improved for decades. In May 1997 IBM's "
                         "machine Deep Blue, which could examine some two hundred million positions a second, beat the "
                         "reigning world champion in a six-game match in New York by three and a half points to two and a "
                         "half. The champion had beaten an earlier version of the machine the year before.",
                   strategy='A landmark of machine intelligence: more research in the city, steady education, culture '
                            'and tourism, and Great Scientists drawn to its laboratories.',
                   art=("The Champion's Chessboard",
                        'A wooden chessboard in mid-game under a glass case, a single white king lying toppled on its '
                        'side among the pieces.',
                        'Building icon: the board and the toppled king must read at 64 px; warm wood, ivory and black; '
                        'no text.'),
                   research=10, culture=4, research_mod=10, gp=('UNIT_SCIENTIST', 3), education=20, tourism=4),
     ai='Takes the chessboard. The AI builds supercomputers in big cities, so this is a fair race against the AI.')

# ------------------------------------------------------------------ 8. Space maps (C2C_Sol and the shipped SM space
# maps, e.g. the player's Snofru map): Nanotech, Transhuman, Stellar. 'sol' = gated on a colony core only space maps have
race('ASTEROID', 'Nanotech', 'TECH_PLANETARY_COLONIZATION', title='Footprints on an Asteroid', sol=True,
     gate='BUILDING_SPACE_COLONY_CISLUNAR', gate_name='Space Colony - Cislunar',
     goal=dict(kind='plot', line='crew', terrains=['TERRAIN_ASTEROID_SURFACE'], route=['TERRAIN_INNER_SOLAR_SYSTEM']),
     goal_text='space maps only: a crewed spacecraft on an Asteroid Surface plot',
     open_body='Robot probes touched asteroids generations ago and brought home a few grains of their dust. Now there are '
               'people living in orbit, with ships that can cross to the asteroid belt and back. The first crew to step '
               'onto one of those ancient tumbling rocks will see the sun rise and set within hours and stand on stone '
               'older than the Earth itself. Several nations are preparing their ships.',
     open_button='Fit out a ship for the asteroid belt.',
     quest='Footprints on an Asteroid[PARAGRAPH:1]Space maps only: the race opens for a civilization when it owns a '
           'Space Colony - Cislunar. Be the first civilization to land a crewed spacecraft on '
           'an asteroid big enough to stand on: an Asteroid Surface plot in the asteroid belt. Construction ships, '
           'settlers, work crews, cargo tugs, freighters, tankers, liners, seed ships and other crewed spacecraft count; '
           'probes and warships do not.',
     fail='The race to set foot on an asteroid is over: another civilization\'s crew landed first.',
     done_news='A %s1_civ_adjective crew has set foot on an asteroid, and %s2_city has received their first pictures.',
     done_body='The ship matched the tumbling rock\'s spin, drifted in and touched down with barely a bump. Then the '
               'hatch opened and the first explorer stepped out onto a world so small that a strong jump would have '
               'carried her off into space. The crew planted a beacon, gathered stones older than any rock on Earth and '
               'watched the sun rise twice before lunch. In %s2_city the pictures are on every screen.',
     choices=[('trophy', 'Put the first samples on show in a vault the whole city can visit.'),
              ('golden', 'Declare a holiday on every world where our people live.'),
              ('gp', 'UNIT_GREAT_ENGINEER', "Give the mission's engineers the means to mine the belt.")],
     art_open=('Approaching the belt',
               'A small crewed spacecraft with wide solar panels and a lit cockpit window approaches a dark, '
               'potato-shaped asteroid against the black of space, the distant sun glinting hard on the rock\'s '
               'cratered, boulder-strewn surface.',
               'Stark sunlight and deep black, a sense of scale; no text, flags or insignia.'),
     art_done=('First footprints',
               'An astronaut in a white spacesuit stands on the rough grey surface of a small asteroid, planting a '
               'slender beacon; the curve of the tiny world is visibly close, the spacecraft hovers nearby and the sun '
               'rises over a jagged horizon.',
               'Hard light and long shadows on grey rock, black sky full of stars; no text or insignia.'),
     trophy=trophy('BUILDING_HZ_ASTEROID_SAMPLE_VAULT', 'Asteroid Sample Vault', 'ADVISOR_ECONOMY', maps=ALL_CITY_CATS,
                   pedia="The first spacecraft to land on an asteroid was NEAR Shoemaker, which settled gently onto Eros "
                         "on 12 February 2001 although it had never been designed to land. The Japanese probe Hayabusa "
                         "touched the small asteroid Itokawa in 2005 and in 2010 brought home the first grains of asteroid "
                         "dust ever returned to Earth; Hayabusa2 and the American OSIRIS-REx followed with larger samples "
                         "from Ryugu and Bennu. In the laboratory those grains turned out to hold water-bearing minerals "
                         "and organic molecules little changed since the birth of the solar system. The crewed landing "
                         "this vault remembers is still to come. Its samples will be as old as the solar system itself.",
                   strategy='A treasure of the space age: production and research for the city, tourism, and Great '
                            'Engineers who know how to mine the belt.',
                   art=('Asteroid Sample Vault',
                        'A softly lit glass case on a pedestal holding a dark grey, glittering rock fragment, inside a '
                        'vault with curved brushed-metal walls.',
                        'Building icon: the glowing case and dark stone must read at 64 px; cool metal greys with a '
                        'warm spotlight; no text.'),
                   production=20, research=15, gp=('UNIT_GREAT_ENGINEER', 3), tourism=10),
     ai='Takes the vault. The AI rarely flies crews into the belt, so the race usually goes to the human.')

race('TITAN_SEAS', 'Transhuman', 'TECH_ABYSS_COLONIZATION', title='The Seas of Titan', sol=True,
     gate='BUILDING_SPACE_COLONY_TITAN_BASE', gate_name='Space Colony - Titan Base',
     goal=dict(kind='plot', line='crew', terrains=['TERRAIN_METHANE_OCEAN'], route=['TERRAIN_TITAN'], water=True),
     goal_text='space maps only: a crewed vessel on a Methane Ocean plot on Titan',
     open_body='Titan is the only world besides Earth with seas on its surface, but its seas are liquid methane and '
               'ethane, some hundred and eighty degrees below freezing, under a thick orange sky. Now there are people '
               'living on its shores, and the first to push a vessel out onto those dark, still waters will be '
               'remembered on every world. Every colony on Titan wants that honor for its own.',
     open_button='Build a vessel for the methane seas.',
     quest='The Seas of Titan[PARAGRAPH:1]Space maps only: the race opens for a civilization when it owns a Space '
           'Colony - Titan Base. Be the first civilization to sail a crewed vessel onto one of '
           'Titan\'s methane seas: a Methane Ocean plot on Titan. Cargo tugs, freighters, tankers, work crews, '
           'nanoworkers, magsail workers, deep-space settlers, seed ships and colony arks count; probes and warships do '
           'not.',
     fail='The race to sail the seas of Titan is over: another civilization\'s vessel floated there first.',
     done_news='A %s1_civ_adjective vessel has sailed out onto the methane seas of Titan, watched from the shore by the '
               'people of %s2_city.',
     done_body='The little vessel slid down its ramp and floated. For a moment nobody breathed; then the shore station '
               'erupted in cheers. Under an orange sky it cruised slowly out across a sea of liquid methane so calm that '
               'its ripples were barely a finger high, its lights shining on black water a hundred and eighty degrees '
               'below freezing. In %s2_city people are naming their children after the ship.',
     choices=[('trophy', "Fly the ship's pennant over the colony, and raise a new one every year."),
              ('golden', "Hold a festival on Titan's shores and broadcast it to every world."),
              ('gp', 'UNIT_MERCHANT', "Let the ship's owners found a trading company for the outer worlds.")],
     art_open=('The shore of a methane sea',
               'The shore of a dark, mirror-smooth sea on Titan under a hazy orange sky: a domed colony settlement sits '
               'on icy ground, and a sleek boat-shaped vessel waits on a ramp at the water\'s edge, its lights on.',
               'Dim orange haze over black liquid, cold and strange but hopeful; no planets visible in the sky; no text.'),
     art_done=('Sailing Titan',
               'A small lit vessel glides across a vast, mirror-smooth black sea under a dim orange sky, leaving a faint '
               'wake, the shore lights of a colony small and far behind it.',
               'Dim orange haze over black liquid, lights reflecting on the surface; no text.'),
     trophy=trophy('BUILDING_HZ_PENNANT_OF_THE_METHANE_SEAS', 'Pennant of the Methane Seas', 'ADVISOR_CULTURE',
                   maps=ALL_CITY_CATS,
                   pedia="Titan, the largest moon of Saturn, is the only world besides Earth known to have liquid seas on "
                         "its surface. The European Huygens probe landed there on 14 January 2005, carried by the Cassini "
                         "spacecraft, and in the following years Cassini's radar mapped great dark seas near the north "
                         "pole - Kraken Mare, Ligeia Mare and Punga Mare - filled with liquid methane and ethane at about "
                         "minus 180 degrees Celsius. Their surface is so smooth that Cassini saw almost no waves at all. "
                         "Engineers have long proposed floating capsules and even submarines to explore them, and a "
                         "rotorcraft called Dragonfly is planned to fly between Titan's dunes in the 2030s. The first "
                         "crewed ship on those seas is a story still to come.",
                   strategy="The pride of Titan's sailors: lasting contentment, a wave of culture, gold and tourism, more "
                            "trade routes, and Great Merchants to run the trade of the outer worlds.",
                   art=('Pennant of the Methane Seas',
                        'A long triangular pennant in orange and deep blue flying from a slim mast above a dark, '
                        'mirror-smooth sea under a hazy orange sky.',
                        'Building icon: the pennant shape must read at 64 px; orange and blue on dark; no text or '
                        'emblems.'),
                   happy=4, trade=2, gold=20, culture=40, gp=('UNIT_MERCHANT', 3), tourism=20),
     ai='Takes the pennant. The AI almost never sails onto Titan\'s seas, so the race is the human\'s to win.')

race('OORT_CLOUD', 'Stellar', 'TECH_FUSION_SPACECRAFT', title='To the Oort Cloud', sol=True,
     gate='BUILDING_SPACE_COLONY_DEEP_SPACE', gate_name='Space Colony - Deep Space',
     goal=dict(kind='plot', line='crew', terrains=['TERRAIN_TRANSNEPTUNIAN_SPACE'], feature='FEATURE_OORT_CLOUD',
               route=['TERRAIN_OUTER_SOLAR_SYSTEM']),
     goal_text='space maps only: a crewed spacecraft on an Oort Cloud plot in trans-Neptunian space',
     open_body='Far beyond the last planet, beyond the icy worlds of the Kuiper belt, the realm of the sun fades into a '
               'vast cloud of comets, too dim and too far for any telescope to see. Two little probes launched centuries ago are '
               'still drifting toward it, carrying golden records of the sounds of Earth. Now fusion ships can follow them '
               'and go further. The first crew to reach the cloud will stand at the very edge of the solar system.',
     open_button='Fuel the fusion ships for the edge of the solar system.',
     quest='To the Oort Cloud[PARAGRAPH:1]Space maps only: the race opens for a civilization when it owns a Space '
           'Colony - Deep Space. Be the first civilization to bring a crewed spacecraft into the Oort cloud: an Oort Cloud '
           'plot in trans-Neptunian space, at the outer edge of the solar system. Freighters, tankers, '
           'work crews, nanoworkers, magsail workers, liners, deep-space settlers, seed ships, colony arks and other '
           'crewed spacecraft count; probes and warships do not.',
     fail='The race to the Oort cloud is over: another civilization\'s crew reached the edge of the realm of the sun '
          'first.',
     done_news='A %s1_civ_adjective ship has reached the Oort cloud at the edge of the solar system. Its messages take days '
               'to reach %s2_city.',
     done_body='Our ship has crossed into the Oort cloud. The sun is only the brightest star in the sky now, and the '
               'nearest comet, a mountain of dark ice, drifts past in silence. The crew read out the names of everyone '
               'who made the voyage possible and played, as an old tradition demands, a recording of the sounds of Earth. '
               'The message will take days to reach %s2_city. It will be worth the wait.',
     choices=[('trophy', 'Cut a new golden record with the voices of every world we live on.'),
              ('golden', 'Declare a celebration across the whole solar system.'),
              ('gp', 'UNIT_ARTIST', 'Let the crew tell their story in every city of every world.')],
     art_open=('Leaving the sun behind',
               'A long fusion-powered spacecraft with a brilliant blue-white drive plume pulls away from a ring-shaped '
               'space station in the dark outer solar system, the sun only a bright star far behind it.',
               'Deep black and cold blues with one brilliant drive flame; no text or insignia.'),
     art_done=('At the edge of the solar system',
               'Deep space at the edge of the solar system: a crewed ship floats beside a huge dark comet nucleus of '
               'rough ice and dust, a few faint jets of gas glinting, while the sun is only one bright star among '
               'countless others.',
               'Near darkness, starlight and silver highlights, awe and calm; no text.'),
     trophy=trophy('BUILDING_HZ_GOLDEN_RECORD', 'The Golden Record', 'ADVISOR_CULTURE', maps=ALL_CITY_CATS,
                   pedia="In 1977 the two Voyager spacecraft were launched toward the outer planets, each carrying a "
                         "gold-plated copper record with instructions for playing it. A committee chaired by Carl Sagan "
                         "chose its contents: greetings in fifty-five languages, music from many cultures, the sounds of "
                         "wind, rain, animals and a human heartbeat, and more than a hundred images of life on Earth. In "
                         "2012 Voyager 1 crossed the heliopause, the boundary where the wind of the sun gives way to the "
                         "wind between the stars, and became the first human-made object in interstellar space. Even so, "
                         "it will need about three hundred years to reach the inner edge of the Oort cloud, the vast shell "
                         "of icy bodies first suggested by Ernst Opik in 1932 and named for Jan Oort, who revived the idea "
                         "in 1950, and many thousands of years to cross it.",
                   strategy='The last great triumph of exploration in the solar system: a flood of culture and tourism, '
                            'more culture from everything in the city, Great Artists, and contentment in every city of '
                            'the empire.',
                   art=('The Golden Record',
                        'A golden disc engraved with simple line diagrams, half slid out of an aluminium cover, floating '
                        'against a field of stars.',
                        'Building icon: the gold disc must read at 64 px; gold on black; no text or readable symbols.'),
                   global_happy=2, culture=60, culture_mod=20, gp=('UNIT_ARTIST', 4), tourism=25),
     ai='Takes the record. Only crews sent on purpose reach the Oort cloud; the AI hardly ever does.')


# ================================================================================================ BUILD
def ttype(r, done=False):
    return 'EVENTTRIGGER_HZ_SR_%s%s' % (r['name'], '_DONE' if done else '')


def etype(r, suffix):
    return 'EVENT_HZ_SR_%s_%s' % (r['name'], suffix)


def art_id(r, done=False):
    return 'hz_sr_%s%s' % (r['name'].lower(), '_done' if done else '')


def icon_id(r):
    return r['trophy']['type'][len('BUILDING_'):].lower()


def unit_list(L, r):
    g = r['goal']
    line = g.get('line')
    if line == 'ships':
        return ships(L, g['terrains'])
    if line == 'powered_ships':
        return powered_ships(L, g['terrains'])
    if line == 'submarines':
        return submarines(L, g['terrains'], g['feature'])
    if line == 'explorers':
        return explorers(L, g['terrains'])
    if line == 'climbers':
        return explorers(L, g['terrains'], extra=('UNIT_HZ_MOUNTAIN_INFANTRY',), peak=True)
    if line == 'aircraft':
        return aircraft(L)
    if line == 'crew':
        return space_crew(L, g['terrains'][0], route=g.get('route', ()), water=g.get('water', False),
                          feature=g.get('feature'))
    return []


def emit_open_trigger(r):
    L = []
    a = L.append
    # not global, no world news: each civilization joins the race (and sees its story) when it learns the tech
    a('\t\t<EventTriggerInfo>')
    a('\t\t\t<Type>%s</Type>' % ttype(r))
    a('\t\t\t<TriggerTexts>')
    a('\t\t\t\t<TriggerText>')
    a('\t\t\t\t\t<Text>TXT_KEY_EVENT_TRIGGER_HZ_SR_%s_1</Text>' % r['name'])
    a('\t\t\t\t\t<Era>NONE</Era>')
    a('\t\t\t\t</TriggerText>')
    a('\t\t\t</TriggerTexts>')
    a('\t\t\t<EventArt>Art/Event_Images/Horizons/%s.dds</EventArt>' % art_id(r))
    a('\t\t\t<iPercentGamesActive>100</iPercentGamesActive>')
    a('\t\t\t<iWeight>-1</iWeight>')
    if r.get('gate'):
        a('\t\t\t<BuildingsRequired>')
        a('\t\t\t\t<Building>%s</Building>' % r['gate'])
        a('\t\t\t</BuildingsRequired>')
        a('\t\t\t<iNumBuildings>1</iNumBuildings>')
    a('\t\t\t<Events>')
    a('\t\t\t\t<Event>%s</Event>' % etype(r, 'OPEN'))
    a('\t\t\t</Events>')
    a('\t\t\t<AndPreReqs>')
    a('\t\t\t\t<PrereqTech>%s</PrereqTech>' % r['opening'])
    a('\t\t\t</AndPreReqs>')
    a('\t\t\t<bShowPlot>0</bShowPlot>')
    a('\t\t</EventTriggerInfo>')
    return L


def emit_done_trigger(r, units):
    g = r['goal']
    L = []
    a = L.append
    a('\t\t<EventTriggerInfo>')
    a('\t\t\t<Type>%s</Type>' % ttype(r, True))
    a('\t\t\t<WorldNewsTexts>')
    a('\t\t\t\t<Text>TXT_KEY_EVENTTRIGGER_HZ_SR_%s_DONE</Text>' % r['name'])
    a('\t\t\t</WorldNewsTexts>')
    a('\t\t\t<TriggerTexts>')
    a('\t\t\t\t<TriggerText>')
    a('\t\t\t\t\t<Text>TXT_KEY_EVENT_TRIGGER_HZ_SR_%s_DONE_1</Text>' % r['name'])
    a('\t\t\t\t\t<Era>NONE</Era>')
    a('\t\t\t\t</TriggerText>')
    a('\t\t\t</TriggerTexts>')
    a('\t\t\t<EventArt>Art/Event_Images/Horizons/%s.dds</EventArt>' % art_id(r, True))
    a('\t\t\t<iPercentGamesActive>100</iPercentGamesActive>')
    a('\t\t\t<iWeight>-1</iWeight>')
    if g.get('minpop'):
        a('\t\t\t<iMinPopulation>%d</iMinPopulation>' % g['minpop'])
    if units:
        a('\t\t\t<UnitsRequired>')
        for u in units:
            a('\t\t\t\t<UnitType>%s</UnitType>' % u)
        a('\t\t\t</UnitsRequired>')
        a('\t\t\t<iNumUnits>1</iNumUnits>')
        if g['kind'] == 'plot':
            a('\t\t\t<bUnitsOnPlot>1</bUnitsOnPlot>')
    if g.get('buildings'):
        a('\t\t\t<BuildingsRequired>')
        for b in g['buildings']:
            a('\t\t\t\t<Building>%s</Building>' % b)
        a('\t\t\t</BuildingsRequired>')
        a('\t\t\t<iNumBuildings>1</iNumBuildings>')
    if g.get('terrains') or g.get('feature'):
        a('\t\t\t<iNumPlotsRequired>1</iNumPlotsRequired>')
        if g.get('plottype') is not None:
            a('\t\t\t<iPlotType>%d</iPlotType>' % g['plottype'])
        if g.get('feature'):
            a('\t\t\t<FeaturesRequired>')
            a('\t\t\t\t<FeatureType>%s</FeatureType>' % g['feature'])
            a('\t\t\t</FeaturesRequired>')
        if g.get('terrains') and g.get('tplot', True):
            a('\t\t\t<TerrainsRequired>')
            for t in g['terrains']:
                a('\t\t\t\t<TerrainType>%s</TerrainType>' % t)
            a('\t\t\t</TerrainsRequired>')
    a('\t\t\t<Events>')
    for i in (1, 2, 3):
        a('\t\t\t\t<Event>%s</Event>' % etype(r, 'DONE_%d' % i))
    a('\t\t\t</Events>')
    a('\t\t\t<PrereqEvents>')
    a('\t\t\t\t<Event>%s</Event>' % etype(r, 'QUEST'))
    a('\t\t\t</PrereqEvents>')
    if g.get('techs'):
        a('\t\t\t<AndPreReqs>')
        for t in g['techs']:
            a('\t\t\t\t<PrereqTech>%s</PrereqTech>' % t)
        a('\t\t\t</AndPreReqs>')
    a('\t\t\t<bGlobal>1</bGlobal>')
    if g['kind'] == 'city':
        a('\t\t\t<bPickCity>1</bPickCity>')
        a('\t\t\t<bShowPlot>0</bShowPlot>')
    a('\t\t</EventTriggerInfo>')
    return L


def emit_events(r):
    L = []
    a = L.append
    quest = etype(r, 'QUEST')
    # OPEN: the opening trigger's only choice - not global, no effect, always doable; once the race has been won,
    # canDoEvent refuses the quest and the follow-up is simply skipped
    a('\t\t<EventInfo>')
    a('\t\t\t<Type>%s</Type>' % etype(r, 'OPEN'))
    a('\t\t\t<Description>TXT_KEY_EVENT_HZ_SR_%s_OPEN</Description>' % r['name'])
    a('\t\t\t<AdditionalEvents>')
    a('\t\t\t\t<EventChance>')
    a('\t\t\t\t\t<Event>%s</Event>' % quest)
    a('\t\t\t\t\t<iEventChance>100</iEventChance>')
    a('\t\t\t\t</EventChance>')
    a('\t\t\t</AdditionalEvents>')
    a('\t\t\t<Button>%s</Button>' % BUTTON)
    a('\t\t\t<iAIValue>1</iAIValue>')
    a('\t\t</EventInfo>')
    # QUEST: not global - each civilization's own line, under its own trigger-data ID
    a('\t\t<EventInfo>')
    a('\t\t\t<Type>%s</Type>' % quest)
    a('\t\t\t<Description>TXT_KEY_EVENT_HZ_SR_%s_QUEST</Description>' % r['name'])
    a('\t\t\t<QuestFailText>TXT_KEY_EVENT_HZ_SR_%s_FAIL</QuestFailText>' % r['name'])
    a('\t\t\t<bQuest>1</bQuest>')
    a('\t\t\t<Button>%s</Button>' % BUTTON)
    a('\t\t\t<iAIValue>1</iAIValue>')
    a('\t\t</EventInfo>')
    # DONE choices: global - ClearEvents then clear every civilization's own quest, fail text for the others
    for i, ch in enumerate(r['choices']):
        kind = ch[0]
        a('\t\t<EventInfo>')
        a('\t\t\t<Type>%s</Type>' % etype(r, 'DONE_%d' % (i + 1)))
        a('\t\t\t<Description>TXT_KEY_EVENT_HZ_SR_%s_DONE_%d</Description>' % (r['name'], i + 1))
        a('\t\t\t<bGlobal>1</bGlobal>')
        if kind in ('trophy', 'gp'):
            a('\t\t\t<bPickCity>1</bPickCity>')
        if kind == 'golden':
            a('\t\t\t<bGoldenAge>1</bGoldenAge>')
        if kind == 'gp':
            a('\t\t\t<FreeUnit>%s</FreeUnit>' % ch[1])
            a('\t\t\t<iNumFreeUnits>1</iNumFreeUnits>')
        if kind == 'trophy':
            a('\t\t\t<Building>%s</Building>' % r['trophy']['type'])
            a('\t\t\t<iBuildingChange>1</iBuildingChange>')
        a('\t\t\t<ClearEvents>')
        a('\t\t\t\t<EventChance>')
        a('\t\t\t\t\t<Event>%s</Event>' % quest)
        a('\t\t\t\t\t<iEventChance>100</iEventChance>')
        a('\t\t\t\t</EventChance>')
        a('\t\t\t</ClearEvents>')
        a('\t\t\t<Button>%s</Button>' % BUTTON)
        a('\t\t\t<iAIValue>1</iAIValue>')
        a('\t\t</EventInfo>')
    return L


def emit_trophy(r):
    t = r['trophy']
    L = []
    a = L.append
    a('\t\t<BuildingInfo>')
    a('\t\t\t<Type>%s</Type>' % t['type'])
    a('\t\t\t<MapCategoryTypes>')
    for m in t['maps']:
        a('\t\t\t\t<MapCategoryType>%s</MapCategoryType>' % m)
    a('\t\t\t</MapCategoryTypes>')
    a('\t\t\t<Description>TXT_KEY_%s</Description>' % t['type'])
    a('\t\t\t<Civilopedia>TXT_KEY_%s_PEDIA</Civilopedia>' % t['type'])
    a('\t\t\t<Strategy>TXT_KEY_%s_STRATEGY</Strategy>' % t['type'])
    a('\t\t\t<Advisor>%s</Advisor>' % t['advisor'])
    a('\t\t\t<ArtDefineTag>ART_DEF_%s</ArtDefineTag>' % t['type'])
    a('\t\t\t<bNukeImmune>1</bNukeImmune>')
    a('\t\t\t<iCost>-1</iCost>')
    a('\t\t\t<iConquestProb>100</iConquestProb>')
    if t.get('happy'):
        a('\t\t\t<iHappiness>%d</iHappiness>' % t['happy'])
    if t.get('health'):
        a('\t\t\t<iHealth>%d</iHealth>' % t['health'])
    if t.get('global_happy'):
        a('\t\t\t<iGlobalHappiness>%d</iGlobalHappiness>' % t['global_happy'])
    if t.get('trade'):
        a('\t\t\t<iTradeRoutes>%d</iTradeRoutes>' % t['trade'])
    a('\t\t\t<iAsset>8</iAsset>')
    if t.get('production'):
        a('\t\t\t<YieldChanges>')
        a('\t\t\t\t<iYield>0</iYield>')
        a('\t\t\t\t<iYield>%d</iYield>' % t['production'])
        a('\t\t\t</YieldChanges>')
    com = [t.get('gold', 0), t.get('research', 0), t.get('culture', 0)]
    while com and com[-1] == 0:
        com.pop()
    if com:
        a('\t\t\t<CommerceChanges>')
        for v in com:
            a('\t\t\t\t<iCommerce>%d</iCommerce>' % v)
        a('\t\t\t</CommerceChanges>')
    mod = [(t.get('commerce_mod') or [0])[0], t.get('research_mod', 0), t.get('culture_mod', 0)]
    while mod and mod[-1] == 0:
        mod.pop()
    if mod:
        a('\t\t\t<CommerceModifiers>')
        for v in mod:
            a('\t\t\t\t<iCommerce>%d</iCommerce>' % v)
        a('\t\t\t</CommerceModifiers>')
    if t.get('domain_xp'):
        a('\t\t\t<DomainFreeExperiences>')
        for d, n in t['domain_xp']:
            a('\t\t\t\t<DomainFreeExperience>')
            a('\t\t\t\t\t<DomainType>%s</DomainType>' % d)
            a('\t\t\t\t\t<iExperience>%d</iExperience>' % n)
            a('\t\t\t\t</DomainFreeExperience>')
        a('\t\t\t</DomainFreeExperiences>')
    if t.get('combat_xp'):
        a('\t\t\t<UnitCombatFreeExperiences>')
        for uc, n in t['combat_xp']:
            a('\t\t\t\t<UnitCombatFreeExperience>')
            a('\t\t\t\t\t<UnitCombatType>%s</UnitCombatType>' % uc)
            a('\t\t\t\t\t<iExperience>%d</iExperience>' % n)
            a('\t\t\t\t</UnitCombatFreeExperience>')
        a('\t\t\t</UnitCombatFreeExperiences>')
    if t.get('gp'):
        a('\t\t\t<GreatPeopleUnitType>%s</GreatPeopleUnitType>' % t['gp'][0])
        a('\t\t\t<iGreatPeopleRateChange>%d</iGreatPeopleRateChange>' % t['gp'][1])
    props = []
    if t.get('education'):
        props.append(('PROPERTY_EDUCATION', t['education']))
    if t.get('tourism'):
        props.append(('PROPERTY_TOURISM', t['tourism']))
    if props:
        a('\t\t\t<PropertyManipulators>')
        for p, n in props:
            a('\t\t\t\t<PropertySource>')
            a('\t\t\t\t\t<PropertySourceType>PROPERTYSOURCE_CONSTANT</PropertySourceType>')
            a('\t\t\t\t\t<PropertyType>%s</PropertyType>' % p)
            a('\t\t\t\t\t<iAmountPerTurn>%d</iAmountPerTurn>' % n)
            a('\t\t\t\t</PropertySource>')
        a('\t\t\t</PropertyManipulators>')
    a('\t\t</BuildingInfo>')
    return L


def texts():
    out = []
    for r in RACES:
        n = r['name']
        out.append(('TXT_KEY_EVENT_TRIGGER_HZ_SR_%s_1' % n, r['open_body'], 'open_body'))
        out.append(('TXT_KEY_EVENT_HZ_SR_%s_OPEN' % n, r['open_button'], 'button'))
        out.append(('TXT_KEY_EVENT_HZ_SR_%s_QUEST' % n, r['quest'], 'quest'))
        out.append(('TXT_KEY_EVENT_HZ_SR_%s_FAIL' % n, r['fail'], 'fail'))
        out.append(('TXT_KEY_EVENTTRIGGER_HZ_SR_%s_DONE' % n, r['done_news'], 'done_news'))
        out.append(('TXT_KEY_EVENT_TRIGGER_HZ_SR_%s_DONE_1' % n, r['done_body'], 'done_body'))
        for i, ch in enumerate(r['choices']):
            out.append(('TXT_KEY_EVENT_HZ_SR_%s_DONE_%d' % (n, i + 1), ch[-1], 'button'))
        t = r['trophy']
        out.append(('TXT_KEY_' + t['type'], t['name'], 'name'))
        out.append(('TXT_KEY_%s_PEDIA' % t['type'], t['pedia'], 'pedia'))
        out.append(('TXT_KEY_%s_STRATEGY' % t['type'], t['strategy'], 'strategy'))
    return out


def write(path, lines):
    d = os.path.dirname(path)
    if not os.path.isdir(d):
        os.makedirs(d)
    with open(path, 'w', encoding='ascii', newline='\n') as f:
        f.write('\n'.join(lines) + '\n')


def build(L, ulists):
    gen = 'Generated by HorizonsDev/staging/SR/_work/gen_sr.py.'
    trig = ["<?xml version='1.0' encoding='UTF-8'?>",
            '<!-- Horizons module, batch SR (round 5 Epics): World Races - 14 races, each an opening trigger (not global: '
            'fires once for each civilization when it learns the tech, shows the story and puts the race into that '
            'civilization\'s quest log) and a done trigger (global: fires only for the winner, then for nobody). Pure '
            'XML, no Python hooks. %s -->' % gen,
            '<Civ4EventTriggerInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4EventSchema.xml">',
            '\t<EventTriggerInfos>']
    evs = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch SR (round 5 Epics): the events of the World Races - per race an OPEN event (the '
           'opening trigger\'s only choice, which applies the quest while the race is open), the QUEST (each '
           'civilization\'s own) and three global DONE choices that clear it for everybody. Pure XML, no Python hooks. '
           '%s -->' % gen,
           '<Civ4EventInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4EventSchema.xml">',
           '\t<EventInfos>']
    era = None
    for r in RACES:
        if r['era'] != era:
            era = r['era']
            trig.append('\t\t<!-- %s -->' % era)
            evs.append('\t\t<!-- %s -->' % era)
        trig.extend(emit_open_trigger(r))
        trig.extend(emit_done_trigger(r, ulists[r['name']]))
        evs.extend(emit_events(r))
    trig += ['\t</EventTriggerInfos>', '</Civ4EventTriggerInfos>']
    evs += ['\t</EventInfos>', '</Civ4EventInfos>']
    bld = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch SR (round 5 Epics): the 14 World Race trophies. No city can build them (iCost -1, '
           'no PrereqTech); each is granted only by the first choice of its race\'s done trigger, which fires once in '
           'the whole game, so every trophy exists at most once in the world. %s -->' % gen,
           '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">',
           '\t<BuildingInfos>']
    for r in RACES:
        bld.extend(emit_trophy(r))
    bld += ['\t</BuildingInfos>', '</Civ4BuildingInfos>']
    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, eng, kind in texts():
        txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % eng, '\t</TEXT>']
    txt.append('</Civ4GameText>')
    art = ['id\tkind\ttitle\tsubject\tnotes\titem']
    for r in RACES:
        for done in (False, True):
            title, subject, notes = r['art_done'] if done else r['art_open']
            art.append('%s\tevent\t%s\t%s\t%s Used by: %s. File: Art/Event_Images/Horizons/%s.dds (256x256).\tevent' % (
                art_id(r, done), title, subject, notes, ttype(r, done), art_id(r, done)))
    for r in RACES:
        title, subject, notes = r['trophy']['art']
        art.append('%s\ticon\t%s\t%s\t%s World Race trophy %s (granted by an event only; ArtDefineTag ART_DEF_%s).'
                   '\tbuilding' % (icon_id(r), title, subject, notes, r['trophy']['type'], r['trophy']['type']))
    write(os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_SR_CIV4EventTriggerInfos.xml'), trig)
    write(os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_SR_CIV4EventInfos.xml'), evs)
    write(os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_SR_CIV4BuildingInfos.xml'), bld)
    write(os.path.join(OUT, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_SR_CIV4GameText.xml'), txt)
    write(os.path.join(OUT, 'art_requests_SR.tsv'), art)


# ================================================================================================ SELF-CHECKS
PLACEHOLDER = re.compile(r'%[sdD]\d+(?::\d+)?(?:_[a-z_]+)?')
ALLOWED = {'done_news': {'%s1_civ_adjective', '%s2_city'},
           'open_body': set(), 'done_body': {'%s2_city'}, 'button': set(), 'quest': set(), 'fail': set(),
           'name': set(), 'pedia': set(), 'strategy': set()}
WORDS = {'open_body': (40, 90), 'done_body': (40, 90), 'pedia': (90, 160), 'quest': (20, 80),
         'done_news': (10, 40), 'fail': (8, 30)}
# an opening popup is seen by every civilization when it joins, possibly after the race is won: no "has begun" wording
LATE_JOINER_BAD = ('has begun', 'let the race begin', 'enter the race', 'no one has ever seen', 'has never been')
GP_UNITS = ('UNIT_MERCHANT', 'UNIT_SCIENTIST', 'UNIT_GREAT_ENGINEER', 'UNIT_ARTIST', 'UNIT_GREAT_ADMIRAL',
            'UNIT_GREAT_STATESMAN', 'UNIT_GREAT_HUNTER', 'UNIT_PROPHET', 'UNIT_DOCTOR')


def words(s):
    return len(s.replace('[PARAGRAPH:1]', ' ').split())


def check(L, ulists):
    problems = []
    seen = set()
    for k, eng, kind in texts():
        if k in seen:
            problems.append('duplicate text key %s' % k)
        seen.add(k)
        try:
            eng.encode('ascii')
        except UnicodeEncodeError:
            problems.append('%s: non-ASCII' % k)
        for ch in '<>&"':
            if ch in eng:
                problems.append('%s: forbidden character %r' % (k, ch))
        rest = eng.replace('[PARAGRAPH:1]', '') if kind == 'quest' else eng
        if '[' in rest or ']' in rest:
            problems.append('%s: markup other than one [PARAGRAPH:1] in a quest line' % k)
        if kind == 'quest' and eng.count('[PARAGRAPH:1]') != 1:
            problems.append('%s: quest line must be Title[PARAGRAPH:1]Goal' % k)
        ph = set(PLACEHOLDER.findall(eng))
        if ph - ALLOWED[kind]:
            problems.append('%s (%s): placeholder(s) not allowed here: %s' % (k, kind, sorted(ph - ALLOWED[kind])))
        if '%' in PLACEHOLDER.sub('', eng):
            problems.append('%s: bare percent sign' % k)
        if re.search(r"%s\d+_[a-z_]+'", eng):
            problems.append('%s: apostrophe directly after a placeholder' % k)
        if '  ' in eng or eng != eng.strip():
            problems.append('%s: stray whitespace' % k)
        n = words(eng)
        if kind in WORDS and not (WORDS[kind][0] <= n <= WORDS[kind][1]):
            problems.append('%s: %s has %d words (want %d-%d)' % (k, kind, n, WORDS[kind][0], WORDS[kind][1]))
        if kind == 'button' and (n > 14 or not eng.endswith('.')):
            problems.append('%s: button text has %d words or no closing full stop' % (k, n))
        if kind == 'strategy' and (re.search(r'\d', eng) or eng.count('.') > 2):
            problems.append('%s: strategy quotes a number or has more than two sentences' % k)
        if kind == 'done_body' and '%s2_city' not in eng:
            problems.append('%s: done popup does not name the city' % k)
        if kind == 'done_news' and '%s1_civ_adjective' not in eng:
            problems.append('%s: world news does not name the civilization' % k)
        if (kind == 'open_body' or k.endswith('_OPEN')) and any(x in eng.lower() for x in LATE_JOINER_BAD):
            problems.append('%s: opening text does not read right for a civilization that joins late' % k)
    names, trophies, arts = set(), set(), []
    eras = collections.Counter()
    for r in RACES:
        n = r['name']
        if n in names:
            problems.append('duplicate race %s' % n)
        names.add(n)
        eras[r['era']] += 1
        if r['era'] not in ERAS:
            problems.append('%s: unknown era' % n)
        if not L.tech_ok(r['opening']):
            problems.append('%s: opening tech %s missing or disabled' % (n, r['opening']))
        g = r['goal']
        for t in g.get('techs', []):
            if not L.tech_ok(t):
                problems.append('%s: goal tech %s missing or disabled' % (n, t))
        if r.get('sol'):
            if not r.get('gate') or not r.get('gate_name'):
                problems.append('%s: space race without a space-only gate building' % n)
            elif ('Space maps only: the race opens for a civilization when it owns a %s.' % r['gate_name']) \
                    not in r['quest']:
                problems.append('%s: space race quest does not say "Space maps only" and name its gate' % n)
        elif r.get('gate'):
            problems.append('%s: gate building on an Earth race' % n)
        if g['kind'] == 'city' and (g.get('terrains') or g.get('feature')):
            problems.append('%s: a city race must not search plots (one random city per turn, review finding 5)' % n)
        if g['kind'] == 'plot' and not ulists[n]:
            problems.append('%s: no unit can reach the goal' % n)
        if g['kind'] == 'city' and not (g.get('buildings') or g.get('minpop')):
            problems.append('%s: city goal without building or population' % n)
        kinds = [c[0] for c in r['choices']]
        if kinds != ['trophy', 'golden', 'gp']:
            problems.append('%s: choices must be trophy, golden age, great person (got %s)' % (n, kinds))
        gp = [c for c in r['choices'] if c[0] == 'gp']
        if gp and gp[0][1] not in GP_UNITS:
            problems.append('%s: free unit %s is not a great person' % (n, gp[0][1]))
        t = r['trophy']
        if t['type'] in trophies or not t['type'].startswith('BUILDING_HZ_'):
            problems.append('%s: trophy Type duplicate or bad prefix' % n)
        trophies.add(t['type'])
        if t['maps'] not in (EARTH, ALL_CITY_CATS):
            problems.append('%s: trophy map categories' % n)
        if r.get('sol') and t['maps'] != ALL_CITY_CATS:
            problems.append('%s: Sol trophy must be valid in space cities too' % n)
        for blk, least in ((r['art_open'], 30), (r['art_done'], 30), (t['art'], 15)):
            title, subject, notes = blk
            if words(subject) < least or 'no text' not in notes.lower():
                problems.append('%s: picture brief "%s" too short (%d words) or does not say no text' % (
                    n, title, words(subject)))
            for x in blk:
                if '\t' in x or '\n' in x:
                    problems.append('%s: tab or newline in an art brief' % n)
        arts += [art_id(r), art_id(r, True), icon_id(r)]
        if not r.get('ai'):
            problems.append('%s: no note on AI behaviour' % n)
    if len(set(arts)) != len(arts):
        problems.append('duplicate art id')
    if len(RACES) != 14:
        problems.append('%d races (the brief asks for 14)' % len(RACES))
    if len([e for e in ERAS if eras[e]]) < 9:
        problems.append('races cover only %d eras' % len([e for e in ERAS if eras[e]]))
    return problems


def table(ulists):
    rows = ['| # | Race (EVENTTRIGGER_HZ_SR_...) | Era | Opens with | Goal | Trophy | Other choices | AI |',
            '|---|---|---|---|---|---|---|---|']
    for i, r in enumerate(RACES):
        t = r['trophy']
        gpu = [c[1] for c in r['choices'] if c[0] == 'gp'][0]
        opening = r['opening'] + ((' + own a ' + r['gate']) if r.get('gate') else '')
        rows.append('| %d | %s | %s | %s | %s (%d units listed) | %s | golden age / free %s | %s |' % (
            i + 1, r['name'], r['era'], opening, r['goal_text'], len(ulists[r['name']]), t['name'], gpu, r['ai']))
    return '\n'.join(rows)


if __name__ == '__main__':
    L = srdata.Live()
    ulists = collections.OrderedDict((r['name'], unit_list(L, r)) for r in RACES)
    probs = check(L, ulists)
    build(L, ulists)
    print('races %d; triggers %d; events %d; trophies %d; text keys %d; art rows %d' % (
        len(RACES), 2 * len(RACES), 5 * len(RACES), len(RACES), len(texts()), 3 * len(RACES)))
    for r in RACES:
        print('  %-18s %-11s %-30s units %3d' % (r['name'], r['era'], r['opening'], len(ulists[r['name']])))
    if '--units' in sys.argv:
        for n, us in ulists.items():
            print('%s: %s' % (n, ', '.join(us)))
    if '--table' in sys.argv:
        print(table(ulists))
    if probs:
        print('SELF-CHECK PROBLEMS: %d' % len(probs))
        for p in probs:
            print('  - ' + p)
        sys.exit(1)
    print('self-check OK')
