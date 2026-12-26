# -*- coding: ascii -*-
"""Generator for Horizons batch CR (round 8 "Crescendo"): the thread "the Wall" - fortification and defence works.

    python gen_cr.py

ONE table (the data section below) holds every name, number and text of the batch. It writes:
  Modules\\Horizons\\Horizons_CR_CIV4BuildingInfos.xml     9 ordinary buildings, 4 World Wonders, 2 National Wonders
  XML\\GameText\\Modules\\Horizons\\Horizons_CR_CIV4GameText.xml   buildings + the four texts of the 7 technologies
  techs_CR.tsv, art_CR.tsv, rehome_CR.tsv, gp_names_CR.tsv, hints_CR.json
Edit here and re-run; never hand-edit the generated files. notes_CR.md is written by hand.

Switches (guide 3 items 2 and 4):
  USE_PREPAREDNESS  Preparedness sources (PROPERTY_HZ_PREPAREDNESS, batch YP) on seven buildings
  USE_TRADITION     the capstone's free promotion PROMOTION_HZ_TRADITION_WALL (batch NT)
Costs come from the house cost table at each technology's cost_col in content\\r8\\TECH_PLAN_R8.tsv (read live).
"""
import io, json, os, re, sys

USE_PREPAREDNESS = True
USE_TRADITION = True

HERE = os.path.dirname(os.path.abspath(__file__))
CR = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(CR))
PLAN = os.path.join(HZ, 'content', 'r8', 'TECH_PLAN_R8.tsv')
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
COST_BASE = dict((int(k), v) for k, v in R['cost_base'].items())
EARTH = ['MAPCATEGORY_EARTH']
MULT = {'REG': 1, 'NW': 2, 'WW': 6}


def plan_rows():
    rows = {}
    lines = io.open(PLAN, encoding='utf-8').read().splitlines()
    head = lines[0].split('\t')
    for ln in lines[1:]:
        if not ln.strip():
            continue
        d = dict(zip(head, ln.split('\t')))
        if d.get('thread') == 'CR':
            rows[d['type']] = d
    return rows


PLAN_CR = plan_rows()


def cost(tech, kind):
    """The mod's cost table at the technology's cost_col (TECH_PLAN_R8.tsv), x1 / x2 / x6."""
    return COST_BASE[int(PLAN_CR[tech]['cost_col'])] * MULT[kind]


# ------------------------------------------------------------------ XML value helpers (TK pattern)
def trim(vals):
    vals = list(vals)
    while vals and vals[-1] == 0:
        vals.pop()
    return vals


def commerce(g=0, r=0, c=0, e=0):            # gold, research, culture, espionage
    return ('list', 'iCommerce', trim([g, r, c, e]))


def yields(f=0, p=0, c=0):                    # food, production, commerce
    return ('list', 'iYield', trim([f, p, c]))


def blist(items):
    return ('raw', [('BuildingType', b) for b in items])


def gbec(pairs):
    return ('raw', [('BuildingExtraCommerce', [('BuildingType', b), ('CommerceChanges', commerce(*c))]) for b, c in pairs])


def bhappy(pairs):
    return ('raw', [('BuildingHappinessChange', [('BuildingType', b), ('iHappinessChange', h)]) for b, h in pairs])


def amount(pairs):
    return ('raw', [('PrereqBuilding', [('BuildingType', b), ('iNumBuildingNeeded', n)]) for b, n in pairs])


def specialists(pairs):
    return ('raw', [('SpecialistCount', [('SpecialistType', s), ('iSpecialistCount', n)]) for s, n in pairs])


def domain_xp(pairs):
    return ('raw', [('DomainFreeExperience', [('DomainType', d), ('iExperience', n)]) for d, n in pairs])


def domain_prod(pairs):
    return ('raw', [('DomainProductionModifier', [('DomainType', d), ('iProductionModifier', n)]) for d, n in pairs])


def flavors(pairs):
    return ('raw', [('Flavor', [('FlavorType', 'FLAVOR_' + f), ('iFlavor', n)]) for f, n in pairs])


def culture_doubling():
    return [('CommerceChangeDoubleTimes', commerce(0, 0, 1000))]


WARDEN = 'SPECIALIST_HZ_WARDEN'
FO, CB, BF, IAD, MD, AD, DED = ('TECH_HZ_FORTIFICATION', 'TECH_HZ_CASTLE_BUILDING', 'TECH_HZ_BASTION_FORTIFICATION',
                                'TECH_HZ_INTEGRATED_AIR_DEFENSE', 'TECH_HZ_MISSILE_DEFENSE', 'TECH_HZ_ASTEROID_DEFLECTION',
                                'TECH_HZ_DIRECTED_ENERGY_DEFLECTION')
# every live wall of the city-wall line (an OR list survives the replacements Walls -> High Walls -> ...)
WALLS = ['BUILDING_PALISADE', 'BUILDING_EARTH_WALL', 'BUILDING_WALLS', 'BUILDING_HIGH_WALLS', 'BUILDING_BARRICADES',
         'BUILDING_CEMENT_BARRIER', 'BUILDING_METAMATERIAL_WALLS', 'BUILDING_NANOBOT_WALLS',
         'BUILDING_SUPERSTRONG_ALLOY_WALLS', 'BUILDING_SMART_DUST_WALLS', 'BUILDING_MEGASTRONG_ALLOY_WALLS']
STONE_WALLS = WALLS[2:]
CASTLES = ['BUILDING_CASTLE', 'BUILDING_STAR_FORT', 'BUILDING_IMPERIAL_FORTRESS']      # Castle -> Star Fort -> Imperial Fortress
BASTIONS = ['BUILDING_STAR_FORT', 'BUILDING_IMPERIAL_FORTRESS']
BARRACKS = ['BUILDING_BARRACKS', 'BUILDING_GARRISON', 'BUILDING_MILITARY_BASE']        # Barracks -> Garrison -> Military Base
AIRFIELDS = ['BUILDING_AIRFIELD', 'BUILDING_MILITARY_AIRBASE', 'BUILDING_AEROSPACE_COMPLEX']   # both -> Aerospace Complex
NEAR_SPACE = ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_SOLAR_SYSTEM']
GUARD_SPACE = ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_LUNAR', 'MAPCATEGORY_SOLAR_SYSTEM']

# ====================================================================================== THE TABLE
# ---------------------------------------------------------------- technologies
# type: (advisor, flavors, effect, quote_source, pedia, quote, strategy, icon brief)
TECHS = {}
TECHS[FO] = (
    'ADVISOR_MILITARY', 'FLAVOR_MILITARY:3;FLAVOR_PRODUCTION:4;FLAVOR_GROWTH:2', '',
    'The Epic of Gilgamesh, Standard Babylonian version, Tablet I, trans. Maureen Gallery Kovacs (1989), as given by the '
    'Academy for Ancient Texts (ancienttexts.org, library/mesopotamian/gilgamesh/tab1.htm)',
    "People walled their settlements long before they could write. At Jericho a round stone tower 8.5 metres high, with "
    "a stair of 22 steps inside it, was raised around 8000 BC, in the Pre-Pottery Neolithic. The cities of Mesopotamia "
    "ringed themselves with brick: the wall of Uruk, built around 3000 BC, ran for 9 kilometres, and the Sumerian King "
    "List says that King Gilgamesh built it. In northern China the towns of the Longshan culture, between about 2600 "
    "and 2000 BC, raised walls of rammed earth; twenty walled towns are known in Shandong alone. A wall took years of "
    "labour that only a ruler could command, so walls grew with the power of Monarchy, and the wall in turn made the "
    "city: its gates, its tolls and its watch. The mud-brick gate of Tel Dan, built around 1750 BC, holds three of the "
    "oldest complete arches known. Walled places had to be supplied and relieved, and the great paved highways of Road "
    "Building were, in the Roman case, thoroughly military in their aims.",
    '"Go up on the wall of Uruk and walk around, examine its foundation, inspect its brickwork thoroughly." '
    '- The Epic of Gilgamesh',
    "Fortification brings the Siege Granary, which lets a walled city outlast hard times, and the Walls of Uruk, the "
    "pride of a walled people; it leads to Road Building.",
    'A short stretch of mud-brick city wall with one squat square tower and an arched gate in the middle, seen from the '
    'front. Warm ochre brick, dark shadow in the gate, a strip of blue sky.')
TECHS[CB] = (
    'ADVISOR_MILITARY', 'FLAVOR_MILITARY:3;FLAVOR_GOLD:3;FLAVOR_CULTURE:2', '',
    'The Anglo-Saxon Chronicle, Peterborough continuation, entry for A.D. 1137, trans. James Ingram (1823) '
    '(Project Gutenberg ebook 657); the text reads "for every rich man built his castles..."',
    "The castle was the private fortress of a lord. Castles appeared in the ninth and tenth centuries, as the "
    "Carolingian empire broke up and local lords took over justice and defence; in 864 Charles the Bald already "
    "forbade anyone to build castella without his leave. The hall at Doue-la-Fontaine in Anjou, turned into a keep "
    "around 950, is counted the oldest standing castle in Europe. Their number grew fast: Provence had 12 castles in "
    "950 and more than 100 by 1030. The motte and bailey, a timber tower on an earth mound above a fenced yard, was "
    "cheap and quick to raise, and between 1066 and 1087 William the Conqueror planted 36 castles in England. A castle "
    "held a garrison that controlled the country round it, and it was the lord's court, treasury and seat of justice; "
    "the knights who rode in Tournaments were its garrison. Stone walls held out until the fifteenth century, when the "
    "siege guns of Gunpowder learned to breach them.",
    '"Every rich man built his castles, which they held against him: and they filled the land full of castles." '
    '- The Anglo-Saxon Chronicle',
    "Castle Building brings the Castellany, which makes a castle the seat of local justice and tolls, and the Tower of "
    "London; it leads on to Gunpowder.",
    'A stone keep standing on a steep green earth mound, a wooden palisade around the foot of the mound and a pennant '
    'on the keep. Grey stone, grass green, a red pennant.')
TECHS[BF] = (
    'ADVISOR_MILITARY', 'FLAVOR_MILITARY:3;FLAVOR_PRODUCTION:4;FLAVOR_SCIENCE:2', '',
    'Niccolo Machiavelli, The Prince (written 1513, printed 1532), chapter XX, trans. W. K. Marriott (Project Gutenberg '
    'ebook 1232): "For this reason the best possible fortress is--not to be hated by the people" (the dash dropped)',
    "Gunpowder ended the high stone wall. By the 1450s guns were the favoured siege weapon, and builders answered with "
    "thicker walls backed by earth and, around 1500 in Italy, with the angled bastion: a pointed gun platform that left "
    "no ground before the wall unseen. Antonio da Sangallo the Younger built the Fortezza da Basso in Florence for Duke "
    "Alessandro de' Medici from 1534 to 1537, and the new style, the trace italienne, spread across Europe in the 1530s "
    "and 1540s with the Italian engineers who were in demand everywhere. It was ruinously dear: Siena bankrupted itself "
    "in 1544 paying for its defences. Venice founded Palmanova as a nine-pointed star in 1593, and in France Vauban "
    "directed the building of 37 new fortresses. Small bastioned forts also let Europeans hold harbours far from home: "
    "the Portuguese enlarged Mazagan in Morocco into a walled fortress in 1541 and built Fort Jesus at Mombasa between "
    "1593 and 1596. Such footholds were the frame of Colonialism.",
    '"The best possible fortress is not to be hated by the people." - Niccolo Machiavelli',
    "Bastion Fortification brings the Frontier Magazine that keeps armies supplied, Palmanova and the Mezieres School "
    "of Engineering, the guild of the Wall; it opens the way to Colonialism.",
    'A star-shaped bastioned fort seen from above: a five-pointed outline of low ramparts with a moat around it. Earth '
    'green, stone grey and water blue.')
TECHS[IAD] = (
    'ADVISOR_MILITARY', 'FLAVOR_MILITARY:3;FLAVOR_SCIENCE:3;FLAVOR_PRODUCTION:2', '',
    'Stanley Baldwin, speech in the House of Commons, 10 November 1932 (Hansard; The Times, 11 November 1932, p. 7), '
    'as quoted in en.wikipedia.org "The bomber will always get through"; the sentence begins "I think it is well also '
    'for the man in the street to realise that..."',
    "Air defence became a system when guns and fighters were joined by a reporting network. London, bombed by airships "
    "and aeroplanes in the First World War, received the London Air Defence Area in 1917 under Edward Ashmore, the "
    "forerunner of what followed. In the 1930s Britain built the first wide-area system of its kind. The Daventry "
    "experiment of 26 February 1935 showed that radio waves reflected from an aircraft could be detected; the radar "
    "stations of Chain Home were joined to the volunteers of the Observer Corps, who watched the land the radar could "
    "not see; a filter room at Bentley Priory merged their reports, and sector controllers sent fighters to meet each "
    "raid. Hugh Dowding, who led Fighter Command from its creation in 1936, made it work in the Battle of Britain in "
    "1940. Where Civil Defense sheltered the people, integrated air defence tried to stop the bombers before they "
    "arrived. The attackers' answer was the aircraft shaped to evade radar: Stealth.",
    '"There is no power on earth that can protect him from being bombed. Whatever people may tell him, the bomber will '
    'always get through." - Stanley Baldwin',
    "Integrated Air Defense brings Observer Corps Posts with room for Civil Wardens, Sector Operations Rooms for your "
    "air forces and the Cheyenne Mountain Complex; it leads to Stealth.",
    'A radar dish and a fighter aircraft silhouette inside a circle of sweeping radar arcs, as on a plotting screen. '
    'Green on black with a white aircraft.')
TECHS[MD] = (
    'ADVISOR_MILITARY', 'FLAVOR_MILITARY:3;FLAVOR_SCIENCE:4;FLAVOR_PRODUCTION:2', '',
    'Ronald Reagan, Address to the Nation on Defense and National Security, 23 March 1983 (Ronald Reagan Presidential '
    'Library, reaganlibrary.gov/archives/speech/address-nation-defense-and-national-security); words between "What if" '
    'and "we could" left out',
    "Early-warning radars could give a city only 15 to 25 minutes' notice of a ballistic missile, which falls from far "
    "above the reach of any gun. The first defences met the warheads with interceptor missiles: on 4 March 1961 a "
    "Soviet test missile destroyed a dummy warhead high over Sary-Shagan, in December 1962 an American Nike Zeus came "
    "close to an Atlas warhead over Kwajalein, Moscow's A-35 system became operational in 1971 and the American "
    "Safeguard site operated only briefly in 1975. The ABM Treaty of 1972 limited each side to 100 interceptors. On 23 "
    "March 1983 Ronald Reagan announced the Strategic Defense Initiative, and in 1984 its new organisation turned railgun "
    "research toward weapons that could strike missiles in flight. Patriot missiles were fired at Scuds in the Gulf War "
    "of 1991, with results much disputed afterwards, and an airborne laser destroyed a boosting missile in a test on 11 "
    "February 2010. No defence can rehearse a real attack, so its planners lean on test shots and War Simulations; its "
    "research fed the Railgun.",
    '"What if ... we could intercept and destroy strategic ballistic missiles before they reached our own soil or that '
    'of our allies?" - Ronald Reagan',
    "Missile Defense brings the Missile Warning Radar, which gives a city time to take cover; it leads to the Railgun "
    "and to Space Domain Awareness.",
    'An interceptor missile rising on a white trail toward a falling warhead, a small starburst where their paths meet. '
    'Night blue, white and orange.')
TECHS[AD] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:6;FLAVOR_MILITARY:2;FLAVOR_GROWTH:2', '',
    'Carl Sagan, Pale Blue Dot: A Vision of the Human Future in Space (1994), p. 371, as given by en.wikiquote.org '
    '"Carl Sagan"; the sentence goes on "- not because of exploratory or romantic zeal, but for the most practical '
    'reason imaginable: staying alive."',
    "A large asteroid or comet striking the Earth would be a disaster for every nation at once, and unlike an "
    "earthquake it can be prevented. In 1992 a study for NASA recommended a coordinated Spaceguard Survey to find most "
    "of the near-Earth asteroids larger than a kilometre, and in 1998 NASA set itself the goal of cataloguing 90 "
    "percent of them within ten years. Finding a threat leaves the harder task of moving it, and a small push given "
    "years ahead is enough to make it miss. The simplest tool is the kinetic impactor, a spacecraft that strikes the "
    "asteroid. NASA's DART, launched on 24 November 2021, hit the 160-metre moonlet Dimorphos on 26 September 2022 at "
    "6.6 kilometres a second and shortened its orbit around Didymos by more than half an hour; Europe's Hera, launched "
    "in October 2024, followed to measure the result. Gentler methods include the gravity tractor proposed by Edward Lu "
    "and Stanley Love. The navigation learned on the long voyages of Jovian Exploration made such shots possible, and "
    "lasting Planetary Defenses grow from them.",
    '"Since, in the long run, every planetary society will be endangered by impacts from space, every surviving '
    'civilization is obliged to become spacefaring..." - Carl Sagan',
    "Asteroid Deflection brings the Impact Warning Office with room for Civil Wardens and, for space cities, the Kinetic "
    "Impactor Yard; it leads to Planetary Defenses.",
    'A small boxy spacecraft with two long solar wings flying head-on into a grey potato-shaped asteroid, a bright flash '
    'at the point of impact. Gold foil, grey rock, black space.')
TECHS[DED] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:6;FLAVOR_MILITARY:3;FLAVOR_PRODUCTION:2', '',
    'P. Lubin, G. B. Hughes et al., "Directed Energy Missions for Planetary Defense", Advances in Space Research (2016), '
    'doi 10.1016/j.asr.2016.05.021, first sentence of the abstract (arXiv:1604.03511)',
    "An impactor found too late for a kinetic shot might still be pushed aside by light. From 2013 a group led by "
    "Philip Lubin and Gary Hughes at the University of California, Santa Barbara, described DE-STAR, the Directed "
    "Energy System for Targeting of Asteroids and Exploration: a modular phased array of kilowatt-class lasers powered "
    "by solar cells, placed in Earth orbit and enlarged module by module. Focused on a rock far away, the combined beam "
    "heats a spot of its surface to about 3,000 kelvin; the vapour that boils off pushes like a rocket exhaust and "
    "slowly bends the orbit. A smaller stand-on version, DE-STARLITE, would travel to the target and work beside it. "
    "The group argued in 2016 that directed energy could defend the Earth against all known threats, and the same great "
    "arrays were proposed to drive light sails toward the stars. Satellites that already speak to each other by laser, "
    "the Photonic Satellites, taught engineers to point and hold a beam across space, and a laser guard able to answer "
    "a late-warning comet completes the Planetary Defenses of a spacefaring world.",
    '"Directed energy for planetary defense is now a viable option and is superior in many ways to other proposed '
    'technologies..." - Philip Lubin',
    "Directed-Energy Deflection gives space cities the Laser Ablation Station, the strongest readiness of the Wall, and "
    "lets you build the DE-STAR Array; it leads to Planetary Defenses.",
    'A grid of small square laser emitters seen at an angle in space, all firing thin parallel red beams that converge '
    'on a distant glowing asteroid. Dark blue, steel grey, laser red.')

# ---------------------------------------------------------------- buildings
# key = Type without BUILDING_; kind REG / NW / WW; sizes = iCost Size/Count/Materials/Complexity
# prep = Preparedness source per turn (2 / 5 / 10, behind USE_PREPAREDNESS); props = other properties
SPEC = []


def B(**k):
    k.setdefault('cats', EARTH)
    k.setdefault('prep', 0)
    k.setdefault('props', [])
    SPEC.append(k)


# ------------------------------------------------------------------ Fortification (Ancient)
B(key='HZ_SIEGE_GRANARY', kind='REG', name='Siege Granary', tech=FO, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 1), gates=[('Bonus', 'BONUS_GRAINS'), ('PrereqOrBuildings', blist(WALLS))],
  eff=[('iFoodKept', 10)], prep=2, flav=[('GROWTH', 4), ('MILITARY', 2)],
  summary='+10 percent food kept on growth; Preparedness +2 a turn; needs Grains and a wall',
  pedia="A wall is only as strong as the food behind it. Hunger was a besieger's surest weapon, so walled towns and "
        "citadels kept granaries and storerooms of their own inside the defences, filled in good years and guarded "
        "like the gates. The desert fortress of Masada, built by Herod between 37 and 31 BC, had a whole quarter of "
        "storerooms for food, and cisterns holding about 40,000 cubic metres of water from the rare desert rains. "
        "When the Roman siege of 73 to 74 AD reached its end, the defenders, as the historian Josephus tells it, set "
        "every building on fire except the food storerooms, to show that they had not been starved into defeat. "
        "Yigael Yadin's excavators still found remains of food in those rooms.",
  strategy="A walled city with its own grain store keeps part of its food when it grows and is readier for hard times. "
           "It needs grain and a wall.",
  icon='A low stone storehouse built against the inside of a city wall, its doorway stacked with tied grain sacks and '
       'a heap of golden wheat. Stone grey, straw gold.',
  splash=None)

B(key='HZ_WALLS_OF_URUK', kind='WW', name='Walls of Uruk', tech=FO, adv='ADVISOR_CULTURE',
  sizes=(3, 0, 2, 2), gates=[('iPrereqPopulation', 5), ('Bonus', 'BONUS_BRICKS'), ('PrereqOrBuildings', blist(STONE_WALLS))],
  eff=[('CommerceChanges', commerce(0, 0, 2))] + culture_doubling() +
      [('iDefense', 25), ('BuildingHappinessChanges', bhappy([('BUILDING_WALLS', 1), ('BUILDING_HIGH_WALLS', 1)]))],
  gp=('UNIT_GREAT_ENGINEER', 2), props=[('TOURISM', 3)], flav=[('CULTURE', 5), ('MILITARY', 4)], nuke=True,
  summary='+2 culture (doubles), +25 percent defence, +1 happiness in every city with Walls or High Walls, Great '
          'Engineer points; needs pop 5, Bricks and a stone wall',
  pedia="Uruk on the Euphrates was one of the first great cities, home to as many as 50,000 people around 3100 BC. "
        "Around 3000 BC it was enclosed by a brick wall nine kilometres long, which later Sumerians credited to their "
        "hero-king Gilgamesh; the King List says simply that he built the walls of Uruk. The Epic of Gilgamesh opens "
        "with them. It invites the reader to climb the wall and walk along it, to inspect its brickwork of kiln-fired "
        "brick, laid out, it says, by the Seven Sages themselves, and to see what it encloses: a league of city, a "
        "league of palm gardens, a league of lowlands and the open ground of the temple of Ishtar. By about 2800 BC "
        "the city inside covered some 600 hectares. In the epic the wall is the lasting work by which its king is "
        "remembered.",
  strategy="The proudest wall of the ancient world: lasting culture, Great Engineers and a stronger city, and every "
           "city of yours behind walls is happier. It needs bricks and a stone wall.",
  icon='A massive mud-brick city wall with buttress towers rising above date palms, seen from the river. Ochre brick, '
       'palm green, blue water.',
  splash='Uruk at sunset around 3000 BC: a long wall of baked and mud brick with closely spaced towers runs across the '
         'plain, palm gardens and canals in front, the white terrace of a temple rising behind it. On top of the wall '
         'a bearded king in a fringed robe walks with a scribe, pointing out the brickwork, while labourers below '
         'carry baskets of fresh bricks. Ochre, gold and palm green under a pink evening sky.')

# ------------------------------------------------------------------ Castle Building (Medieval)
B(key='HZ_CASTELLANY', kind='REG', name='Castellany', tech=CB, adv='ADVISOR_ECONOMY', obsolete='TECH_NATIONALISM',
  sizes=(1, 0, 1, 1), gates=[('PrereqOrBuildings', blist(CASTLES))],
  eff=[('CommerceChanges', commerce(2)), ('iMilitaryProductionModifier', 5)],
  props=[('CRIME', -8)], flav=[('GOLD', 3), ('MILITARY', 3)],
  summary='+2 gold, +5 percent military production, -8 crime a turn; needs a castle or later fortress; obsolete with '
          'Nationalism',
  pedia="A castle was more than a fortress: it was the seat of a district. The castellan, the governor or constable of "
        "a castle, commanded its garrison and kept its defences, and in the district around it, the castellany, he "
        "exercised the lord's ban: he heard cases, collected fines, raised taxes and called out the local men for "
        "defence. Where kings and counts were weak the castellans ruled for themselves; around Macon in Burgundy, "
        "between about 980 and 1030, the counts were largely ignored by the castellans below them. The office took "
        "many forms. In France the chatelains often became hereditary lords, the castellan of Bruges spoke for its "
        "burghers against the counts of Flanders, and in Poland the castellan sat in the senate. Most castellanies "
        "became honorary in early modern times, and the French Revolution swept the last of them away.",
  strategy="The castle's court and toll house lowers crime, brings in gold and musters men for the city's units. It "
           "needs a castle or a later fortress.",
  icon='A castle gate with a judge\'s chair and a money chest set out before it under a banner. Grey stone, oak '
       'brown, gold coins, a blue banner.',
  splash=None)

B(key='HZ_TOWER_OF_LONDON', kind='WW', name='Tower of London', tech=CB, adv='ADVISOR_MILITARY',
  sizes=(3, 0, 1, 2), gates=[('iPrereqPopulation', 7), ('PrereqOrBuildings', blist(CASTLES))],
  eff=[('CommerceChanges', commerce(0, 0, 3))] + culture_doubling() +
      [('iDefense', 50), ('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_CASTELLANY', (1, 0, 1))]))],
  gp=('UNIT_GREAT_GENERAL', 2), props=[('CRIME', -15), ('TOURISM', 4)], flav=[('MILITARY', 5), ('CULTURE', 3)],
  nuke=True,
  summary='+3 culture (doubles), +50 percent defence, -15 crime a turn, every Castellany +1 gold +1 culture, Great '
          'General points; needs pop 7 and a castle or later fortress',
  pedia="After his victory in 1066 William the Conqueror built a castle in London, and from about 1078 Gundulf, bishop "
        "of Rochester, oversaw the building of its great stone keep, the White Tower, probably finished by 1100. Later "
        "kings made it larger: Richard I added an inner ward and a moat, Henry III extended it from about 1238, and "
        "Edward I built the outer ward and had rebuilt the castle by 1285. Over the centuries it served as a royal "
        "residence, a prison, an armoury, a treasury, the home of the Royal Mint and of a royal menagerie, a public "
        "record office and the keeping place of the Crown Jewels. Its Constable was a castellan in the old sense, and "
        "the Yeoman Warders have served there since at least 1509. The Tower became a World Heritage Site in 1988.",
  strategy="A royal fortress in the heart of a capital: a much stronger city with less crime, lasting culture and Great "
           "Generals, and every Castellany you own earns more. It needs a castle or a later fortress.",
  icon='The square White Tower with its four corner turrets and onion caps, pale stone against a grey sky. White '
       'stone, lead grey, a red royal banner.',
  splash='The Tower of London seen from the Thames in the fourteenth century: the pale square White Tower with its '
         'four turreted corners rises inside two rings of curtain walls and towers, the river gate opening on the '
         'water. Boats with oarsmen and a royal barge pass in front, guards in red tunics stand on the wharf, and '
         'ravens circle the keep. Grey and white stone, river green, touches of royal red and gold.')

# ------------------------------------------------------------------ Bastion Fortification (Renaissance)
B(key='HZ_FRONTIER_MAGAZINE', kind='REG', name='Frontier Magazine', tech=BF, adv='ADVISOR_MILITARY',
  sizes=(1, 1, 1, 1), gates=[('PrereqOrBuildings', blist(BARRACKS))],
  eff=[('CommerceChanges', commerce(-1)), ('iMilitaryProductionModifier', 15)],
  flav=[('MILITARY', 6), ('PRODUCTION', 3)],
  summary='+15 percent military production, -1 gold; needs a barracks or later garrison',
  pedia="An army that lived off the land stripped the country it passed through, and the armies of the seventeenth "
        "century grew too large to feed that way. In France Michel Le Tellier, secretary of state for war, built up a "
        "system of magazines: depots of grain, fodder and munitions kept in fortified towns, from which bread could "
        "follow the troops. His son Louvois, who succeeded him in the office in 1666, improved it. During the "
        "Franco-Dutch War of 1672 to 1678 the stores could supply 200,000 rations a day for up to six months, "
        "wagons and portable ovens carried the bread forward, and the system helped to win the king's early victories. "
        "From 1673 Vauban's plan for a belt of fortresses along the northern frontier, set out in a memorandum "
        "to Louvois, gave the magazines their shield.",
  strategy="Stores of bread, powder and fodder near the frontier let this city raise military units faster, at a small "
           "cost in gold. It needs a barracks or a later garrison.",
  icon='Rows of barrels and grain sacks stacked under the vaulted brick ceiling of a store, a musket propped against '
       'them. Brick red, oak brown, sack white.',
  splash=None)

B(key='HZ_PALMANOVA', kind='WW', name='Palmanova', tech=BF, adv='ADVISOR_MILITARY',
  sizes=(3, 0, 1, 2), gates=[('iPrereqPopulation', 6), ('PrereqOrBuildings', blist(BASTIONS))],
  eff=[('CommerceChanges', commerce(0, 0, 3))] + culture_doubling() +
      [('iDefense', 50), ('iBombardDefense', 25),
       ('GlobalBuildingExtraCommerces', gbec([('BUILDING_STAR_FORT', (0, 0, 1)), ('BUILDING_IMPERIAL_FORTRESS', (0, 0, 1))]))],
  gp=('UNIT_GREAT_ENGINEER', 2), props=[('TOURISM', 3)], flav=[('MILITARY', 5), ('CULTURE', 3)], nuke=True,
  summary='+3 culture (doubles), +50 percent defence, +25 percent bombard defence, every Star Fort and Imperial '
          'Fortress +1 culture, Great Engineer points; needs pop 6 and a Star Fort or Imperial Fortress',
  pedia="On 7 October 1593 the Republic of Venice founded a new fortress town on the plain of Friuli to guard its "
        "eastern frontier against the Ottomans. Palmanova was planned as a perfect figure: a nine-pointed star of "
        "bastions around a hexagonal central square, with a moat and three gates. Vincenzo Scamozzi is credited with "
        "the design, with Giulio Savorgnan as adviser. The first ring of defences took thirty years to build; a second "
        "followed between 1658 and 1690, and an outer ring was finished under Napoleonic rule between 1806 and 1813. "
        "The ideal city found few people willing to live in it, and in 1622 Venice pardoned criminals and offered them "
        "free building plots and materials to settle there. In 2017 Palmanova joined the World Heritage List among the "
        "Venetian works of defence.",
  strategy="The star-shaped fortress town makes this city very hard to take, trains Great Engineers and adds culture "
           "to every Star Fort you own. It needs a Star Fort or a later fortress.",
  icon='Palmanova from the air: a nine-pointed star of green ramparts and moat around a hexagonal square with streets '
       'running out to the points. Grass green, water blue, red roofs.',
  splash='A bird\'s-eye view of Palmanova in the seventeenth century: the nine-pointed star of earthen bastions faced '
         'with brick, the water-filled moat and the outworks laid out on the flat green Friulian plain, red-roofed '
         'houses along straight streets that meet at the hexagonal square with its flagpole. A column of Venetian '
         'soldiers with the winged lion banner marches in through a monumental gate. Green, brick red, white stone '
         'and blue water.')

B(key='HZ_CAPSTONE_WALL', kind='NW', name='Mezieres School of Engineering', tech=BF, adv='ADVISOR_MILITARY',
  sizes=(1, 0, 0, 1), promo=True,
  gates=[('PrereqAmountBuildings', amount([('BUILDING_HZ_SIEGE_GRANARY', 3), ('BUILDING_HZ_FRONTIER_MAGAZINE', 2)]))],
  eff=[('CommerceChanges', commerce(0, 2, 2)),
       ('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_SIEGE_GRANARY', (1,)),
                                               ('BUILDING_HZ_FRONTIER_MAGAZINE', (2, 1))]))],
  gp=('UNIT_GREAT_ENGINEER', 2), props=[('EDUCATION', 10)], flav=[('MILITARY', 5), ('SCIENCE', 3)], nuke=False,
  summary='capstone: every Siege Granary +1 gold, every Frontier Magazine +2 gold +1 research; +2 research, +2 '
          'culture, +10 education, Great Engineer points, Tradition of the Wall for units trained here; needs 3 Siege '
          'Granaries and 2 Frontier Magazines',
  pedia="In 1748, on the proposal of the comte d'Argenson, the French secretary of state for war, and of Brigadier "
        "Nicolas de Chastillon, a school for military engineers opened at Mezieres on the Meuse. Its students, young "
        "nobles admitted by examination, learned mathematics, drawing and the art of fortification; in all it trained "
        "542 engineers. A draughtsman of the school, Gaspard Monge, was once set a fortification problem whose "
        "answer usually took a week of calculation; he solved it with drawings in two days, and his method grew into "
        "descriptive geometry, kept for years as a French military secret. Charles-Augustin de Coulomb graduated in "
        "1761 and spent eight years building Fort Bourbon on Martinique, and Lazare Carnot studied there from 1771. "
        "The school became royal in 1776, moved to Metz in 1793 and was closed the following year.",
  strategy="The academy that crowns the Wall: every Siege Granary and Frontier Magazine in your realm earns more, Great "
           "Engineers come faster, and units trained here carry the Tradition of the Wall. It needs several of both. A "
           "National Wonder.",
  icon='A drawing board with a plan of a star fort, a pair of brass dividers and a quill lying across it. Parchment, '
       'brass and ink black.',
  splash='A long panelled classroom of the engineering school at Mezieres in the 1760s: young officers in blue coats '
         'bend over drawing tables covered with plans of star forts, a professor in a powdered wig points to a large '
         'geometric projection on the wall, and through tall windows the bastions of the town and the river Meuse are '
         'seen. A model of a bastioned fort stands on a table in the foreground. Warm wood, white plaster, French blue.')

# ------------------------------------------------------------------ Integrated Air Defense (Atomic)
B(key='HZ_OBSERVER_CORPS_POST', kind='REG', name='Observer Corps Post', tech=IAD, adv='ADVISOR_MILITARY',
  sizes=(1, 1, 1, 1), gates=[],
  eff=[('iAirModifier', -10), ('iLineOfSight', 1), ('SpecialistCounts', specialists([(WARDEN, 1)]))],
  prep=5, flav=[('MILITARY', 4), ('GROWTH', 2)],
  summary='-10 percent damage from air attack, +1 line of sight, 1 Civil Warden slot, Preparedness +5 a turn',
  pedia="Radar looked out to sea; over land the air defence of Britain relied on people. The Observer Corps was formed "
        "on 29 October 1925, heir to the posts that special constables had kept against the Zeppelin raids of the "
        "First World War. Its volunteers, at first unpaid and without uniforms, sat in small posts with a plotting "
        "instrument and a telephone and reported every aircraft they saw or heard. In the Battle of Britain they "
        "plotted raids day and night, and Dowding wrote that once raiders crossed the coast the Corps constituted the "
        "whole means of tracking them; the King granted the title Royal in April 1941. From 1955 the Corps took on a "
        "new task, warning of nuclear fallout, and between 1958 and 1968 it built 1,563 small underground monitoring "
        "posts about eight miles apart. Most of its volunteers stood down in 1991.",
  strategy="Volunteer observers watch the sky and warn of danger: the city takes less damage from the air, sees "
           "farther and is readier for disaster, and a Civil Warden can serve here.",
  icon='A sandbagged hilltop post with a pair of binoculars and a field telephone, a small aircraft silhouette in the '
       'sky. Khaki, sky blue, black.',
  splash=None)

B(key='HZ_SECTOR_OPERATIONS_ROOM', kind='REG', name='Sector Operations Room', tech=IAD, adv='ADVISOR_MILITARY',
  sizes=(1, 1, 2, 2), gates=[('bPrereqPower', 1), ('PrereqOrBuildings', blist(AIRFIELDS))],
  eff=[('iAirModifier', -10), ('DomainFreeExperiences', domain_xp([('DOMAIN_AIR', 2)])),
       ('DomainProductionModifiers', domain_prod([('DOMAIN_AIR', 10)]))],
  flav=[('MILITARY', 6)],
  summary='+2 experience for air units built here, +10 percent air unit production, -10 percent damage from air '
          'attack; needs power and an Airfield, Military Airbase or Aerospace Complex',
  pedia="The heart of Britain's air defence in 1940 was a chain of rooms. Reports from the Chain Home radar stations "
        "and from the Observer Corps came by their own telephone lines to the filter room at Bentley Priory, the "
        "headquarters of Fighter Command, which turned them into tracks of raids. The tracks went down to the groups "
        "and from them to the sector stations, where controllers followed each raid and directed their squadrons onto "
        "it by radio. Interception trials began at Biggin Hill in 1936, and by early 1939 the basic system stood. "
        "During the Battle of Britain it found the enemy so reliably that around nine raids in ten were intercepted. "
        "It was the first wide-area network of ground-controlled interception in the world.",
  strategy="Fighter controllers in this city give its air units more experience, build them faster and blunt air "
           "raids. It needs power and an airfield.",
  icon='A large map table seen from above with coloured raid markers and a long croupier rake pushing one of them. '
       'Map green, red and black markers, wood brown.',
  splash=None)

B(key='HZ_CHEYENNE_MOUNTAIN_COMPLEX', kind='NW', name='Cheyenne Mountain Complex', tech=IAD, adv='ADVISOR_MILITARY',
  sizes=(2, 0, 2, 2), gates=[('bPrereqPower', 1), ('PrereqInCityBuildings', blist(['BUILDING_RADAR_STATION']))],
  eff=[('iAirModifier', -25), ('iNukeModifier', -50), ('iEspionageDefense', 10), ('iGlobalWarWearinessModifier', -10)],
  prep=10, flav=[('MILITARY', 6)], nuke=True,
  summary='-25 percent air damage, -50 percent nuclear damage, +10 espionage defence here; -10 percent war weariness '
          'in all cities; Preparedness +10 a turn; needs power and a Radar Station',
  pedia="The United States and Canada put the air defence of their continent under one command, NORAD, in September "
        "1957. Its combat operations centre had to outlast an attack, so on 18 May 1961 the Army Corps of Engineers "
        "began to dig it into Cheyenne Mountain in Colorado. Inside the tunnels stand fifteen three-storey buildings, "
        "each resting on springs, more than a thousand in all, so that no shock can move them more than an inch, and "
        "the main blast door weighs 25 tons. The finished complex was accepted in February 1966. From it NORAD watched "
        "first for bombers, then also for missiles and for objects in space. In 2008 the day-to-day work moved to a "
        "base nearby, and the mountain became an alternate command centre, kept ready for the day it might be needed.",
  strategy="A command centre buried in a mountain: this city is much readier, takes far less damage from the air and "
           "from nuclear strikes and resists spies, and war weighs less on all your people. A National Wonder.",
  icon='A tunnel portal cut into a granite mountainside with a massive round steel blast door half open. Granite '
       'grey, steel, warm yellow light inside.',
  splash='Inside Cheyenne Mountain in the 1960s: a vast rock-cut chamber holding a three-storey steel building on huge '
         'coiled springs, a walkway leading past a round blast door as thick as a man is tall. Officers of the air '
         'force in blue uniforms cross the walkway; through an open door a dark operations room glows with big '
         'projected maps of North America. Granite grey, steel, cold blue and warm lamplight.')

# ------------------------------------------------------------------ Missile Defense (Information)
B(key='HZ_MISSILE_WARNING_RADAR', kind='REG', name='Missile Warning Radar', tech=MD, adv='ADVISOR_MILITARY',
  sizes=(2, 1, 2, 2), gates=[('bPrereqPower', 1), ('PrereqInCityBuildings', blist(['BUILDING_RADAR_STATION']))],
  eff=[('iNukeModifier', -15), ('iLineOfSight', 2)],
  prep=2, flav=[('MILITARY', 5)],
  summary='-15 percent nuclear damage, +2 line of sight, Preparedness +2 a turn; needs power and a Radar Station',
  pedia="Once missiles could cross the Arctic in minutes, warning became a matter of radar. The United States built "
        "the Ballistic Missile Early Warning System between 1958 and 1961 at three sites: Thule in Greenland, in "
        "service from September 1960, Clear in Alaska, and Fylingdales in Yorkshire, in service from September 1963. "
        "Huge fixed reflectors scanned the horizon and tracking radars followed what they found; at Fylingdales the "
        "trackers stood in white domes known as the golf balls. The system promised from 15 to 25 minutes of warning. "
        "Fylingdales received a new radar with three faces between 1989 and 1992, and the old radars at Clear gave way "
        "to a solid-state phased array by 2001.",
  strategy="A long-range radar gives the city warning of missile attack: less damage from nuclear strikes, a wider "
           "view and greater readiness. It needs power and a Radar Station.",
  icon='Three large white radar domes standing on a bleak moor under a grey sky. White, heather purple, slate grey.',
  splash=None)

# ------------------------------------------------------------------ Asteroid Deflection (Information)
B(key='HZ_IMPACT_WARNING_OFFICE', kind='REG', name='Impact Warning Office', tech=AD, adv='ADVISOR_SCIENCE',
  sizes=(1, 0, 1, 2), gates=[],
  eff=[('CommerceChanges', commerce(0, 3)), ('SpecialistCounts', specialists([(WARDEN, 1)]))],
  prep=5, flav=[('SCIENCE', 4), ('GROWTH', 2)],
  summary='+3 research, 1 Civil Warden slot, Preparedness +5 a turn',
  pedia="Warning of an impact begins with orbits. Since 1947 the Minor Planet Center, founded by Paul Herget at the "
        "University of Cincinnati and moved to the Smithsonian Astrophysical Observatory in 1978, has gathered the "
        "world's observations of asteroids and comets, computed their orbits and called for follow-up observations of "
        "anything that might pass close to the Earth. In October 2013 a United Nations committee approved an "
        "International Asteroid Warning Network to share such knowledge among nations, and in January 2016 NASA set "
        "up a Planetary Defense Coordination Office to find and catalogue near-Earth objects and to help the "
        "government prepare for a possible impact. An impact warning office is the civil end of that chain: it turns "
        "an orbit into a forecast of where and when, and a forecast into plans for shelter and evacuation.",
  strategy="Orbit computers and emergency planners add research and make the city readier for any disaster; a Civil "
           "Warden can serve here.",
  icon='A computer screen showing an elliptical orbit crossing the Earth\'s orbit, a red warning triangle in the '
       'corner. Dark blue, white lines, warning red.',
  splash=None)

B(key='HZ_KINETIC_IMPACTOR_YARD', kind='REG', name='Kinetic Impactor Yard', tech=AD, adv='ADVISOR_MILITARY',
  sizes=(1, 1, 1, 1), gates=[], cats=NEAR_SPACE,
  eff=[('YieldChanges', yields(0, 3)), ('iDefense', 20)],
  prep=5, flav=[('PRODUCTION', 3), ('MILITARY', 3)],
  summary='space: +3 production, +20 percent defence, Preparedness +5 a turn',
  pedia="DART, the first kinetic impactor, was built at the Johns Hopkins Applied Physics Laboratory, weighed 610 "
        "kilograms at launch and struck its target at 6.6 kilometres a second. A spacefaring civilisation need not "
        "spend years building the next one when a threat is found. An impactor yard in orbit keeps a small fleet of "
        "such craft fuelled and ready, with spare guidance units and the tugs to send them out, so that the answer "
        "to a newly found asteroid can begin within weeks. Between alarms the same yard builds survey probes and tugs "
        "for the city's own industry.",
  strategy="A space city with impactors ready is safer and better defended, and its yard adds production.",
  icon='A row of small boxy spacecraft with folded solar wings held in an open orbital frame, one being released. '
       'Gold foil, steel grey, black space.',
  splash=None)

# ------------------------------------------------------------------ Directed-Energy Deflection (Transhuman)
B(key='HZ_LASER_ABLATION_STATION', kind='REG', name='Laser Ablation Station', tech=DED, adv='ADVISOR_MILITARY',
  sizes=(1, 1, 1, 1), gates=[], cats=GUARD_SPACE,
  eff=[('iDefense', 30), ('iBombardDefense', 20), ('iLineOfSight', 2)],
  prep=10, flav=[('MILITARY', 4), ('GROWTH', 2)],
  summary='space: +30 percent defence, +20 percent bombard defence, +2 line of sight, Preparedness +10 a turn',
  pedia="A laser ablation station is the working unit of a directed-energy defence: a field of laser emitters fed by "
        "solar panels and kept in phase, so that their beams meet as one on a target thousands of kilometres away. "
        "Heating a spot of rock to about 3,000 kelvin boils off a jet of vapour that pushes an asteroid, a comet "
        "fragment or a piece of orbital debris onto a new course. The DE-STAR studies from 2013 onward found that "
        "even small arrays would be useful against small targets and debris, and that an array can be enlarged by "
        "adding modules. A station of this kind keeps a city's sky clear and keeps watch for the rare large impactor.",
  strategy="The space city's own laser guard defends it, keeps its sky clear and makes it far readier for disaster.",
  icon='A square panel of laser emitters on a space station truss firing one thin red beam at a small tumbling rock. '
       'Steel, black space, laser red.',
  splash=None)

B(key='HZ_DE_STAR_ARRAY', kind='WW', name='DE-STAR Array', tech=DED, adv='ADVISOR_SCIENCE',
  sizes=(3, 0, 1, 1), gates=[], cats=['MAPCATEGORY_CISLUNAR'],
  eff=[('CommerceChanges', commerce(0, 30)), ('iDefense', 50),
       ('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_LASER_ABLATION_STATION', (0, 4))]))],
  gp=('UNIT_SCIENTIST', 3), flav=[('SCIENCE', 8), ('MILITARY', 4)], nuke=True,
  summary='space (cislunar): +30 research, +50 percent defence, every Laser Ablation Station +4 research, Great '
          'Scientist points',
  pedia="DE-STAR, the Directed Energy System for Targeting of Asteroids and Exploration, was described from 2013 by "
        "Philip Lubin, Gary Hughes and their colleagues at the University of California, Santa Barbara. It is a "
        "modular phased array of kilowatt-class lasers powered by solar cells: many small emitters whose beams are "
        "kept in step so that together they act as one great laser. Placed in Earth orbit and grown over time to "
        "about a kilometre across, such an array could heat a spot on an approaching asteroid to about 3,000 kelvin, "
        "so that the jet of vapour pushes it off course, and smaller versions could clear debris from orbit. Its "
        "authors argued that it could defend the Earth against all known threats. This wonder is that proposal built "
        "at full size.",
  strategy="A laser array that guards a whole planet: much research, Great Scientists and a strong defence in this city, and "
           "every Laser Ablation Station you own earns research. Only an orbital city near the Earth can build it.",
  icon='A vast square grid of laser emitters in orbit, the blue curve of the Earth below and a single bright beam '
       'leaving it. Steel, Earth blue, laser red.',
  splash='Earth orbit, seen from a little way off: a square array a kilometre wide made of thousands of hexagonal '
         'laser tiles backed by black solar panels hangs above the blue curve of the Earth, its surface glinting. '
         'All the tiles fire together into one thin red beam that reaches out across the stars to a distant asteroid, '
         'where a bright plume of glowing vapour streams from the struck spot. Small maintenance craft drift along the '
         'edge of the array. Black, Earth blue, steel and laser red.')

# ---------------------------------------------------------------- re-home proposals
# rehome_check.py does not know round-8 technologies (it reads only the round-7 plan); each row was judged against a
# LIVE proxy technology with the same frozen cost column as the new technology (notes_CR.md, "Re-homes").
REHOME = [
    ('BUILDING_HADRIANS_WALL', 'building', 'TECH_CONSTRUCTION', FO,
     "Hadrian's Wall is a frontier fortification, the subject of Fortification. rehome_check.py with proxy TECH_MONARCHY "
     "(cost column 31, as Fortification): VERDICT: SAFE-EARLIER"),
    ('BUILDING_CITY_GATEHOUSE', 'building', 'TECH_SIEGE_WARFARE', FO,
     'The fortified town gate is a subject of Fortification (the Tel Dan gate); it still waits for High Walls in its own '
     'list. rehome_check.py with proxy TECH_MONARCHY (cost column 31): VERDICT: SAFE-EARLIER'),
    ('BUILDING_WATCH_TOWER', 'building', 'TECH_MATHEMATICS', FO,
     'The wall tower is a subject of Fortification (the tower of Jericho); it stays before its replacement the Guard '
     'Tower (Siege Warfare). rehome_check.py with proxy TECH_MONARCHY (cost column 31): VERDICT: SAFE-EARLIER'),
    ('BUILDING_CASTLE_KEEP', 'building', 'TECH_FEUDALISM', CB,
     'The keep is the subject of Castle Building; it still needs a Castle or Star Fort. rehome_check.py with proxy '
     'TECH_TOURNAMENTS (cost column 49, as Castle Building): VERDICT: SAFE-LATER (nothing stranded)'),
    ('BUILDING_MUIDERSLOT_CASTLE', 'building', 'TECH_ENGINEERING', CB,
     'A castle built in 1285 for Count Floris V of Holland. rehome_check.py with proxy TECH_TOURNAMENTS (cost column '
     '49): VERDICT: SAFE-LATER (nothing stranded)'),
    ('BUILDING_BLARNEY_CASTLE', 'building', 'TECH_CHIVALRY', CB,
     'A castle; Chivalry and Castle Building are one column apart. rehome_check.py with proxy TECH_TOURNAMENTS (cost '
     'column 49): VERDICT: SAFE-LATER (nothing stranded)'),
    ('BUILDING_STAR_FORT', 'building', 'TECH_METALLURGY', BF,
     'The star fort IS the bastion fortification. rehome_check.py with proxy TECH_METALLURGY (its own technology, cost '
     'column 52 as Bastion Fortification): VERDICT: SAFE-SAME'),
    ('BUILDING_ANTI_MISSILE_BATTERIES', 'building', 'TECH_GUIDED_WEAPONS', MD,
     'Anti-missile batteries are the subject of Missile Defense. rehome_check.py with proxy TECH_WAR_SIMULATIONS (cost '
     'column 90, as Missile Defense): VERDICT: SAFE-LATER (nothing stranded)'),
    ('BUILDING_ASTEROID_DEFLECTION_SYSTEM', 'building', 'TECH_ASTEROID_BELT_PROBES', AD,
     'The Asteroid Deflection System is the subject of Asteroid Deflection. rehome_check.py with proxy '
     'TECH_JOVIAN_EXPLORATION (cost column 98, as Asteroid Deflection): VERDICT: SAFE-LATER (nothing stranded)'),
    ('BUILDING_HZ_SPACEGUARD', 'building', 'TECH_WEAPONIZED_GRAVITY_FIELDS', AD,
     "The pack's Spaceguard (batch FW) tells of DART and the gravity tractor, the subject of Asteroid Deflection; it "
     "leaves an optional technology. rehome_check.py with proxy TECH_JOVIAN_EXPLORATION (cost column 98): VERDICT: "
     "SAFE-EARLIER (it still waits for its Planetary Defense Command)"),
]

# ---------------------------------------------------------------- great people names
GP = [
    ('UNIT_GREAT_ENGINEER', 'Gundulf of Rochester', 'bishop and builder, c. 1024-1108; oversaw the building of the White Tower of London'),
    ('UNIT_GREAT_ENGINEER', 'James of St George', 'master mason, c. 1230-1309; master of the royal works in Wales for Edward I: Conwy, Caernarfon, Harlech, Beaumaris'),
    ('UNIT_GREAT_ENGINEER', 'Antonio da Sangallo', 'Florentine architect (the Younger), 1484-1546; the Fortezza da Basso, defences of Parma, Piacenza, Ancona'),
    ('UNIT_GREAT_ENGINEER', 'Michele Sanmicheli', 'Veronese architect, 1484-1559; the fort of Sant\'Andrea and other defences of the Venetian lagoon'),
    ('UNIT_GREAT_ENGINEER', 'Giovanni Battista Cairati', 'Italian military architect, died 1596; Fort Jesus at Mombasa and Portuguese forts from Malacca to Hormuz'),
    ('UNIT_GREAT_ENGINEER', 'Vincenzo Scamozzi', 'Venetian architect, 1548-1616; designed Palmanova'),
    ('UNIT_GREAT_ENGINEER', 'Menno van Coehoorn', 'Dutch military engineer, 1641-1704; the works of Bergen op Zoom, the Coehorn mortar'),
    ('UNIT_GREAT_GENERAL', 'Lazare Carnot', 'French engineer officer and statesman, 1753-1823; studied at Mezieres, the Organizer of Victory, wrote on the defence of fortresses (1810)'),
    ('UNIT_GREAT_GENERAL', 'Edward Ashmore', 'British general, 1872-1953; commanded the London Air Defence Area from 1917'),
    ('UNIT_GREAT_GENERAL', 'Hugh Dowding', 'British air marshal, 1882-1970; built Fighter Command\'s air defence system and led it in 1940'),
    ('UNIT_SCIENTIST', 'Robert Watson-Watt', 'Scottish physicist, 1892-1973; memorandum on the radio detection of aircraft (12 February 1935)'),
    ('UNIT_SCIENTIST', 'Paul Herget', 'American astronomer, 1908-1981; founded the Minor Planet Center (1947)'),
]

HINTS = [
    "The Mezieres School of Engineering, the Wall's capstone, needs Siege Granaries and Frontier Magazines in your "
    "empire: put a granary behind the walls of your early cities and the school will be within reach once you know "
    "Bastion Fortification.",
    "The Walls of Uruk make every city of yours that stands behind Walls or High Walls happier, and the Tower of London "
    "makes every Castellany you own richer.",
]


# ====================================================================================== EMIT
def esc(s):
    return s.replace('&', 'and')


def emit_value(out, ind, tag, v):
    t = '\t' * ind
    if isinstance(v, tuple) and v[0] == 'list':
        _, child, vals = v
        out.append('%s<%s>' % (t, tag))
        for x in vals:
            out.append('%s\t<%s>%s</%s>' % (t, child, x, child))
        out.append('%s</%s>' % (t, tag))
    elif isinstance(v, tuple) and v[0] == 'raw':
        out.append('%s<%s>' % (t, tag))
        for ctag, cval in v[1]:
            emit_value(out, ind + 1, ctag, cval)
        out.append('%s</%s>' % (t, tag))
    elif isinstance(v, list):
        out.append('%s<%s>' % (t, tag))
        for ctag, cval in v:
            emit_value(out, ind + 1, ctag, cval)
        out.append('%s</%s>' % (t, tag))
    else:
        out.append('%s<%s>%s</%s>' % (t, tag, v, tag))


def is_space(e):
    return 'MAPCATEGORY_EARTH' not in e['cats']


def prop_sources(e):
    src = [('PROPERTY_' + p, a) for p, a in e['props']]
    if USE_PREPAREDNESS and e['prep']:
        src.append(('PROPERTY_HZ_PREPAREDNESS', e['prep']))
    return src


def building_xml(e):
    t = 'BUILDING_' + e['key']
    L = [('Type', t)]
    if e['kind'] == 'WW':
        L.append(('iMaxGlobalInstances', 1))
    elif e['kind'] == 'NW':
        L.append(('iMaxPlayerInstances', 1))
    if e.get('promo') and USE_TRADITION:
        # schema order: FreePromoTypes immediately before MapCategoryTypes (guide 4.3)
        L.append(('FreePromoTypes', ('raw', [('FreePromoType', [('PromotionType', 'PROMOTION_HZ_TRADITION_WALL')])])))
    L.append(('MapCategoryTypes', [('MapCategoryType', c) for c in e['cats']]))
    L += [('Description', 'TXT_KEY_' + t), ('Civilopedia', 'TXT_KEY_' + t + '_PEDIA'),
          ('Strategy', 'TXT_KEY_' + t + '_STRATEGY'), ('Advisor', e['adv']), ('ArtDefineTag', 'ART_DEF_' + t)]
    if e['kind'] != 'REG':
        L.append(('MovieDefineTag', 'ART_DEF_MOVIE_' + e['key']))
    L += [('fVisibilityPriority', 1), ('PrereqTech', e['tech'])]
    L += e['gates']
    if e.get('obsolete'):
        L.append(('ObsoleteTech', e['obsolete']))
    s = e['sizes']
    L += [('iCost', cost(e['tech'], e['kind'])), ('iCostSizeModifier', s[0]), ('iCostCountModifier', s[1]),
          ('iCostMaterialsModifier', s[2]), ('iCostComplexityModifier', s[3]),
          ('iHurryCostModifier', 10000 if is_space(e) else 100)]
    L += e['eff']
    if e.get('gp'):
        L += [('GreatPeopleUnitType', e['gp'][0]), ('iGreatPeopleRateChange', e['gp'][1])]
    L.append(('iAsset', {'WW': 20 if is_space(e) else 10, 'NW': 6, 'REG': 4}[e['kind']]))
    L.append(('Flavors', flavors(e['flav'])))
    if e['kind'] == 'WW':
        L.append(('iConquestProb', 100))
    elif e['kind'] == 'NW':
        L.append(('bNeverCapture', 1))
    else:
        L.append(('iConquestProb', 66 if is_space(e) else 75))
    if e.get('nuke'):
        L.append(('bNukeImmune', 1))
    src = prop_sources(e)
    if src:
        L.append(('PropertyManipulators', ('raw', [
            ('PropertySource', [('PropertySourceType', 'PROPERTYSOURCE_CONSTANT'), ('PropertyType', p),
                                ('iAmountPerTurn', a)]) for p, a in src])))
    out = ['\t\t<BuildingInfo>']
    for tag, v in L:
        emit_value(out, 3, tag, v)
    out.append('\t\t</BuildingInfo>')
    return out


def write(path, text):
    d = os.path.dirname(path)
    if not os.path.isdir(d):
        os.makedirs(d)
    io.open(path, 'w', encoding='ascii', newline='\n').write(text)


def plan_order():
    return sorted(PLAN_CR, key=lambda x: float(PLAN_CR[x]['x_new']))


def text_entries():
    out = []
    for t in plan_order():
        adv, fl, effx, qs, pedia, quote, strat, icon = TECHS[t]
        base = 'TXT_KEY_' + t
        out += [(base, PLAN_CR[t]['name']), (base + '_PEDIA', pedia), (base + '_QUOTE', quote), (base + '_STRATEGY', strat)]
    for e in SPEC:
        t = 'TXT_KEY_BUILDING_' + e['key']
        out += [(t, e['name']), (t + '_PEDIA', e['pedia']), (t + '_STRATEGY', e['strategy'])]
    return out


def main():
    missing = [t for t in PLAN_CR if t not in TECHS] + [t for t in TECHS if t not in PLAN_CR]
    if missing:
        sys.exit('techs not matching the plan: %s' % missing)
    n = dict((k, sum(1 for e in SPEC if e['kind'] == k)) for k in ('REG', 'WW', 'NW'))
    xml = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch CR (round 8 "Crescendo", thread "the Wall"): fortification and defence works - '
           '%d ordinary buildings, %d World Wonders, %d National Wonders. Generated by _work/gen_cr.py '
           '(USE_PREPAREDNESS = %s, USE_TRADITION = %s) -->' % (n['REG'], n['WW'], n['NW'], USE_PREPAREDNESS, USE_TRADITION),
           '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">',
           '\t<BuildingInfos>']
    for e in SPEC:
        xml += building_xml(e)
    xml += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    write(os.path.join(CR, 'Modules', 'Horizons', 'Horizons_CR_CIV4BuildingInfos.xml'), '\n'.join(xml))

    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, v in text_entries():
        txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % esc(v), '\t</TEXT>']
    txt += ['</Civ4GameText>', '']
    write(os.path.join(CR, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_CR_CIV4GameText.xml'), '\n'.join(txt))

    rows = ['type\tadvisor\tflavors\teffects\tquote_source']
    for t in plan_order():
        adv, fl, effx, qs = TECHS[t][:4]
        rows.append('\t'.join((t, adv, fl, effx, qs)))
    write(os.path.join(CR, 'techs_CR.tsv'), '\n'.join(rows) + '\n')

    art = ['id\tkind\tsubject\tbrief']
    for t in plan_order():
        art.append('\t'.join(('hz_tech_' + t[len('TECH_HZ_'):].lower(), 'icon', PLAN_CR[t]['name'] + ' (technology)',
                              TECHS[t][7] + ' One bold object that reads at 48 pixels; no text.')))
    for e in SPEC:
        i = 'hz_' + e['key'][len('HZ_'):].lower()
        art.append('\t'.join((i, 'icon', e['name'], e['icon'] + ' Button icon: one bold silhouette, readable at 64 px; no text.')))
        if e['kind'] != 'REG':
            label = 'World Wonder' if e['kind'] == 'WW' else 'National Wonder'
            art.append('\t'.join((i, 'splash', e['name'], e['splash'] + ' %s splash; no readable text.' % label)))
    write(os.path.join(CR, 'art_CR.tsv'), '\n'.join(art) + '\n')

    rh = ['type\tkind\told_tech\tnew_tech\twhy'] + ['\t'.join(r) for r in REHOME]
    write(os.path.join(CR, 'rehome_CR.tsv'), '\n'.join(rh) + '\n')
    gp = ['unit\tname\tnote'] + ['\t'.join(r) for r in GP]
    write(os.path.join(CR, 'gp_names_CR.tsv'), '\n'.join(gp) + '\n')
    write(os.path.join(CR, 'hints_CR.json'), json.dumps(HINTS, indent=2) + '\n')

    print('written: %d buildings (%s), %d text entries, %d art rows, %d re-homes, %d great-people names, %d hints'
          % (len(SPEC), ', '.join('%s %d' % kv for kv in sorted(n.items())), len(text_entries()), len(art) - 1,
             len(REHOME), len(GP), len(HINTS)))
    for e in SPEC:
        print('  %-3s %-30s %-36s %6d  %s' % (e['kind'], e['key'], e['tech'], cost(e['tech'], e['kind']), e['summary']))


if __name__ == '__main__':
    main()
