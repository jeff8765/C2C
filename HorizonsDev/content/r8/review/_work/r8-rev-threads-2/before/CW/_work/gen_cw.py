# -*- coding: ascii -*-
"""Generator for Horizons batch CW (round 8 "Crescendo"): the thread "the Wheel" - land transport.

    python gen_cw.py

ONE table (the data section below) holds every name, number and text of the batch. It writes:
  Modules\\Horizons\\Horizons_CW_CIV4BuildingInfos.xml     9 ordinary buildings, 4 World Wonders, 1 National Wonder
  XML\\GameText\\Modules\\Horizons\\Horizons_CW_CIV4GameText.xml   buildings + the four texts of the 7 technologies
  techs_CW.tsv, art_CW.tsv, rehome_CW.tsv, gp_names_CW.tsv, hints_CW.json
Edit here and re-run; never hand-edit the generated files. notes_CW.md is written by hand.
Costs follow TECH_PLAN_R8.tsv (cost_col of each technology), so a re-run follows any change of the plan.
"""
import io, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
CW = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(CW))
PLAN = os.path.join(HZ, 'content', 'r8', 'TECH_PLAN_R8.tsv')
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
COST_BASE = dict((int(k), v) for k, v in R['cost_base'].items())
EARTH = ['MAPCATEGORY_EARTH']
MOON_MARS = ['MAPCATEGORY_LUNAR', 'MAPCATEGORY_MARTIAN']
MARS = ['MAPCATEGORY_MARTIAN']
MULT = {'REG': 1, 'NW': 2, 'WW': 6}

USE_TRADITION = True            # ROUND8_GUIDE 4.3 / DECISIONS_R8 7: the capstone carries PROMOTION_HZ_TRADITION_WHEEL
TRADITION = 'PROMOTION_HZ_TRADITION_WHEEL'


def plan_rows():
    rows = {}
    lines = io.open(PLAN, encoding='utf-8').read().splitlines()
    head = lines[0].split('\t')
    for ln in lines[1:]:
        if not ln.strip():
            continue
        d = dict(zip(head, ln.split('\t')))
        if d.get('thread') == 'CW' and d.get('round', '8') == '8':
            rows[d['type']] = d
    return rows


PLAN_CW = plan_rows()


def cost(tech, kind):
    """The mod's cost table at the technology's cost_col (TECH_PLAN_R8.tsv), x1 / x2 / x6."""
    return COST_BASE[int(PLAN_CW[tech]['cost_col'])] * MULT[kind]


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


def bonuses(items):
    return ('list', 'Bonus', list(items))


def gbec(pairs):
    return ('raw', [('BuildingExtraCommerce', [('BuildingType', b), ('CommerceChanges', commerce(*c))]) for b, c in pairs])


def bhappy(pairs):
    return ('raw', [('BuildingHappinessChange', [('BuildingType', b), ('iHappinessChange', h)]) for b, h in pairs])


def bprod(pairs):
    return ('raw', [('BuildingProductionModifier', [('BuildingType', b), ('iProductionModifier', n)]) for b, n in pairs])


def amount(pairs):
    return ('raw', [('PrereqBuilding', [('BuildingType', b), ('iNumBuildingNeeded', n)]) for b, n in pairs])


def specialists(pairs):
    return ('raw', [('SpecialistCount', [('SpecialistType', s), ('iSpecialistCount', n)]) for s, n in pairs])


def flavors(pairs):
    return ('raw', [('Flavor', [('FlavorType', 'FLAVOR_' + f), ('iFlavor', n)]) for f, n in pairs])


def props(pairs):
    return ('raw', [('PropertySource', [('PropertySourceType', 'PROPERTYSOURCE_CONSTANT'), ('PropertyType', 'PROPERTY_' + p),
                                        ('iAmountPerTurn', a)]) for p, a in pairs])


def culture_doubling(n):
    return [('CommerceChangeDoubleTimes', commerce(0, 0, 1000))] if n else []


SL, TP, ST, TC, HS, EV, PR = ('TECH_HZ_SLEDGES', 'TECH_HZ_TURNPIKE_ROADS', 'TECH_HZ_STREETCARS', 'TECH_HZ_TRAFFIC_CONTROL',
                              'TECH_HZ_HIGH_SPEED_RAIL', 'TECH_HZ_ELECTRIC_VEHICLES', 'TECH_HZ_PRESSURIZED_ROVERS')
# the live road chain (each replaces the one before; a replaced building is inactive, so the whole chain is listed)
ROADS = ['BUILDING_ROADS', 'BUILDING_PAVED_ROADS', 'BUILDING_ASPHALT_ROADS', 'BUILDING_SKYROAD_CONTROL_TOWER',
         'BUILDING_TELEPORT_BOOTH']
DRAUGHT = ['BONUS_HORSE', 'BONUS_DONKEY']
MEGALITH_WONDERS = ['BUILDING_STONEHENGE', 'BUILDING_GOBEKLI_TEPE', 'BUILDING_MOAI_STATUES', 'BUILDING_HAAMONGA_A_MAUI',
                    'BUILDING_HILL_OF_TARA']

# ====================================================================================== THE TABLE
# ---------------------------------------------------------------- technologies
# type: (advisor, flavors, effect, quote_source, pedia, quote, strategy, icon brief)
TECHS = {}
TECHS[SL] = (
    'ADVISOR_ECONOMY', 'FLAVOR_PRODUCTION:4;FLAVOR_GROWTH:2', 'bGoodyTech:1',
    'Inscription of Djehutihotep (Thuthotep), nomarch of the Hare nome, tomb at Deir el-Bersha, about 1900 BC; trans. '
    'J. H. Breasted, Ancient Records of Egypt I (1906), par. 696 (archive.org, cu31924082479233)',
    "Long before the wheel, people moved heavy loads by dragging them. A sledge is a platform on runners that slides "
    "instead of rolling, and it works on snow, ice, wet grass, sand and mud, where a wheel would sink or stick. On "
    "Zhokhov Island in the Siberian Arctic, hunters of reindeer and polar bear left a wooden sledge runner more than "
    "eight thousand years ago, together with the bones of dogs bred for pulling. Sledges served the first builders as "
    "well: they are attested in Sumer by about 3200 BC, and in Egypt a painting in the tomb of the governor "
    "Djehutihotep, of about 1900 BC, showed a colossal statue lashed to a sledge and hauled by 172 men on four ropes. "
    "Organised in this way, gangs of haulers could move stones of many tonnes over long distances. The sledge made it "
    "possible to move the great stones of the first monuments, and in the snows of the north it never went out of "
    "use.",
    '"Lo, the way, upon which it came, was very difficult, beyond anything." - Inscription in the tomb of Djehutihotep',
    "Sledges brings the Sledge Maker, which helps a city haul the stone for the great megalith wonders, and the "
    "Colossus of Djehutihotep, whose hauling crews make every worker faster.",
    'A simple wooden sledge seen from the side: two upturned runners and crossbars lashed with rawhide, a hauling rope '
    'trailing forward. Warm wood brown, rawhide tan, snow white.')
TECHS[TP] = (
    'ADVISOR_ECONOMY', 'FLAVOR_GOLD:5;FLAVOR_PRODUCTION:2;FLAVOR_GROWTH:2', 'iGlobalTradeModifier:5',
    'Adam Smith, An Inquiry into the Nature and Causes of the Wealth of Nations (1776), book V, chapter I, part III '
    '(Project Gutenberg ebook 3300, whose transcription misprints "made add maintained" for "made and maintained")',
    "For centuries the roads of England were kept, if at all, by the unpaid labour of each parish, and heavy wagons "
    "churned them into mud. In 1663 an English Act of Parliament let justices set up toll-gates on the Great North "
    "Road, and from 1706 Parliament created turnpike trusts: local bodies that could borrow money, repair a stretch of "
    "road and charge tolls to pay for it. By the 1830s more than a thousand trusts kept some thirty thousand miles of "
    "road in England and Wales, with almost eight thousand toll-gates and side-bars. Engineers learned to build roads "
    "that lasted. "
    "Pierre Tresaguet in France laid a bed of large stones under smaller ones; Thomas Telford rebuilt the road from "
    "London to Holyhead; John Loudon McAdam, surveyor of the Bristol turnpikes from 1816, showed that layers of small "
    "broken stone, cambered to shed the rain, made a hard and dry surface. Stagecoaches that had crawled at five miles "
    "an hour averaged about ten by 1836, and from 1784 the mail coaches ran to a strict timetable. The men who built "
    "for the trusts became the new profession of civil engineering.",
    '"A highway, a bridge, a navigable canal, for example, may, in most cases, be both made and maintained by a small '
    'toll upon the carriages which make use of them." - Adam Smith',
    "Turnpike Roads makes every trade route of your realm a little richer and brings the Stagecoach Office, the Horse "
    "Omnibus Depot and the Holyhead Road.",
    'A white-painted turnpike gate with a striped pole across a stony road, a small six-sided toll house beside it. '
    'White, brick red, road grey.')
TECHS[ST] = (
    'ADVISOR_GROWTH', 'FLAVOR_GROWTH:4;FLAVOR_GOLD:3;FLAVOR_PRODUCTION:2', '',
    'James Joyce, Ulysses (1922), episode 7 "Aeolus", opening sentence (Project Gutenberg ebook 4300)',
    "Horse-drawn cars on rails ran in New Orleans and on the New York and Harlem line from 1832, and by the mid-1880s "
    "some 415 street railway companies in the United States ran on horses, and a street car horse could expect to "
    "live about two years. Electricity promised a better motor. On 16 May 1881 the firm of Siemens and Halske opened a short "
    "electric line at Lichterfelde near Berlin, fed through its running rails. The design that spread around the "
    "world came from Frank Sprague, with an improved way of mounting the motors and a trolley pole that drew current "
    "from an overhead wire: his system at Richmond, Virginia, began regular service on 2 February 1888 on steep, "
    "curving streets, and by 1895 almost nine hundred electric street railways had been built in the United States. "
    "In 1890 London opened its first deep-level electric tube. Trams and the interurban lines that grew from them let "
    "cities spread along their tracks, so that workers could live miles from the factory, and the compact tram town "
    "became a model again for planners a century later.",
    '"Before Nelson\'s pillar trams slowed, shunted, changed trolley, started for Blackrock, Kingstown and Dalkey, '
    'Clonskea, Rathgar and Terenure..." - James Joyce',
    "Electric Tramways brings the Interurban Railway, which links your towns by electric line, and the Richmond Union "
    "Passenger Railway.",
    'A trolley pole rising from the roof of a small tram car to a single overhead wire, a bright spark at the contact. '
    'Deep green car, brass, a white spark on blue.')
TECHS[TC] = (
    'ADVISOR_ECONOMY', 'FLAVOR_GOLD:4;FLAVOR_PRODUCTION:3;FLAVOR_SCIENCE:2', '',
    'Locomotives Act 1865 (28 and 29 Vict. c. 83), the red-flag rule, as reproduced in the Wikipedia article '
    '"Locomotive Acts" (read 2026-11-15)',
    "Streets built for walkers and horses could not hold the motor age. In 1868 the railway manager John Peake Knight "
    "set up a semaphore signal with red and green lamps outside the Houses of Parliament in London; worked by a "
    "policeman, it exploded in January 1869 and was removed. The next steps came in America. William Phelps Eno, who "
    "never learned to drive, wrote a traffic code for New York in 1903, the first such code in the world, and "
    "promoted the stop sign, the pedestrian crossing and the one-way street. In 1911 Edward Hines had a centre line "
    "painted on a road in Wayne County, Michigan; in August 1914 an electric signal was installed at a Cleveland "
    "crossing; and in 1920 William Potts in Detroit built the first four-way signal in three colours. "
    "Signals were then timed, linked and finally run by computers, in Denver from 1952 and with vehicle detectors in "
    "Toronto from 1967. Traffic engineering became a science of flow and risk, and the automatic control of vehicles "
    "on reserved track made the fastest trains possible.",
    '"...shall precede such Locomotive on Foot by not less than Sixty Yards, and shall carry a Red Flag constantly '
    'displayed..." - Locomotives Act, 1865',
    "Traffic Control brings the Road Research Laboratory and the International Road Congress, the crown of the Wheel, "
    "whose drivers learn to use any road.",
    'A three-lamp traffic light on a black pole, the green lamp lit, red and amber dark. Black, signal green, red and '
    'amber.')
TECHS[HS] = (
    'ADVISOR_ECONOMY', 'FLAVOR_GOLD:5;FLAVOR_GROWTH:3;FLAVOR_PRODUCTION:2', '',
    'Charles Dickens, Dombey and Son (1848), chapter XX, the railway journey (Project Gutenberg ebook 821)',
    "On 1 October 1964, timed for the Olympic Games in Tokyo, Japanese National Railways opened the Tokaido "
    "Shinkansen, the new trunk line between Tokyo and Osaka. It was the first railway built for high speed alone: a "
    "line of its own on standard-gauge track, with automatic train control in the cab instead of signals at the "
    "trackside, for electric trains designed to run at 210 kilometres an hour. The express later made the "
    "515-kilometre journey in a little over three hours, and in the whole history of the Shinkansen no passenger has "
    "been killed in a derailment or a collision. France followed with the TGV from "
    "Paris to Lyon in 1981 and Germany in 1991; a specially prepared French test train reached 574.8 kilometres an "
    "hour in 2007, and by 2023 China's network made up more than two thirds of all the high-speed lines in the world. "
    "Its successor floats on magnets instead of rolling on wheels.",
    '"Away, with a shriek, and a roar, and a rattle, from the town, burrowing among the dwellings of men and making the '
    'streets hum, flashing out into the meadows for a moment..." - Charles Dickens',
    "High-Speed Rail brings the High-Speed Rail Station and the Tokaido Shinkansen, which carry trade and travellers "
    "between your great cities.",
    'The long rounded nose of a white high-speed train with a blue stripe, seen at an angle with speed lines behind '
    'it. White, deep blue, light grey.')
TECHS[EV] = (
    'ADVISOR_GROWTH', 'FLAVOR_GROWTH:4;FLAVOR_SCIENCE:3;FLAVOR_PRODUCTION:2', '',
    'Royal Swedish Academy of Sciences, press release for the Nobel Prize in Chemistry 2019, 9 October 2019 '
    '(nobelprize.org, read 2026-11-15)',
    "Electric cars are older than the victory of petrol. In April 1881 Gustave Trouve drove a battery-powered "
    "tricycle along a street in Paris; in 1899 Camille Jenatzy's electric car La Jamais Contente became the first "
    "road vehicle to pass 100 kilometres an hour; and in 1900 more than a quarter of the cars on American roads were "
    "electric. Petrol, with its far greater range, won, and for most of the twentieth century electric vehicles "
    "survived as milk floats, delivery vans and works trucks. In the 1990s California's clean-air agency pressed "
    "carmakers for cars without exhaust, and the first modern electric cars appeared; lithium-ion cells then gave them "
    "range, and mass-produced electric cars reached ordinary buyers from late 2010. Ten million plug-in cars and vans "
    "had been sold worldwide by the end of 2020 and twenty million by mid-2022, and in Norway they made up 86 percent "
    "of new car sales in 2021. Electric drive is quiet, has few moving parts and leaves no fumes in the street.",
    '"Lithium-ion batteries have also enabled the development of long-range electric cars and the storage of energy '
    'from renewable sources, such as solar and wind power." - Royal Swedish Academy of Sciences, 2019',
    "Electric Vehicles brings the Electric Bus Depot, which clears the air of a city and makes its people healthier.",
    'A charging cable and plug curling into the shape of a lightning bolt beside a rounded little car. Electric green, '
    'white and charcoal.')
TECHS[PR] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:5;FLAVOR_PRODUCTION:3;FLAVOR_GROWTH:2', '',
    'David Scott, commander of Apollo 15, on stepping onto the Moon at Hadley, July 1971; Apollo 15 Lunar Surface '
    'Journal (NASA, ed. E. M. Jones), as quoted in the Wikipedia article "Apollo 15" (read 2026-11-15)',
    "The first wheels on the Moon carried no air. The Soviet Lunokhod 1, landed in November 1970, was driven by remote "
    "control for 10.5 kilometres across the Sea of Rains, and the open Lunar Roving Vehicles of Apollo 15, 16 and 17 "
    "let astronauts in spacesuits range several kilometres from their landers; Apollo 15 alone drove 27.9 kilometres. "
    "Planners had already drawn the next step: in the 1960s NASA studied MOLAB, a mobile laboratory with a closed "
    "cabin. A pressurized rover is a small spacecraft on wheels, in which a crew lives and works in shirt sleeves and "
    "steps outside through an airlock or a suitport. NASA's Space Exploration Vehicle, tried out in desert field "
    "trials from 2008, rode on twelve wheels and could keep two people for two weeks over a range of 125 kilometres, "
    "and Japan's space agency is developing a pressurized lunar rover in which astronauts could live and travel for a "
    "month or more. Vehicles like these turn a single base into a network of outposts across a whole world.",
    '"As I stand out here in the wonders of the unknown at Hadley, I sort of realize there\'s a fundamental truth to '
    'our nature. Man must explore. And this is exploration at its greatest." - David Scott',
    "Pressurized Rovers brings the Pressurized Rover Garage to cities on the Moon and Mars, and the Mars Traverse "
    "Depot, whose surveys are the first step towards a greener Mars.",
    'A boxy white pressurized rover cabin with a round docking hatch and a dark windscreen on six large mesh wheels, on '
    'grey regolith. White, gold foil, grey.')

# ---------------------------------------------------------------- buildings
# key = Type without BUILDING_; kind REG / NW / WW; sizes = iCost Size/Count/Materials/Complexity; cats = map categories
SPEC = []


def B(**k):
    k.setdefault('cats', EARTH)
    SPEC.append(k)


# ------------------------------------------------------------------ Sledges (Prehistoric, cost column 12)
B(key='HZ_SLEDGE_MAKER', kind='REG', name='Sledge Maker', tech=SL, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1), gates=[('PrereqBonuses', bonuses(['BONUS_WOOD', 'BONUS_PRIME_TIMBER']))],
  obsolete='TECH_MACHINERY',
  eff=[('YieldChanges', yields(0, 1)), ('CommerceChanges', commerce(1)),
       ('BuildingProductionModifiers', bprod([(b, 10) for b in MEGALITH_WONDERS]))],
  props=[], flav=[('PRODUCTION', 3), ('GOLD', 1)],
  summary='+1 production, +1 gold, +10 percent production of the five megalith World Wonders; needs Wood or Prime '
          'Timber; obsolete with Machinery',
  pedia="A sledge looks simple, but making one that lasts is a craft. Its runners must curve up at the front, so that "
        "they ride over obstacles instead of digging in, and their undersides must slide. The Inuit qamutiik shows how "
        "much thought went into it: the crosspieces are not nailed but lashed through holes drilled in the runners, so "
        "that the whole sledge flexes as it pounds across sea ice and broken floes. Where no wood was to be had, "
        "runners were made of frozen fish wrapped in skins, and moss and ice were smeared on their undersides to cut "
        "the drag. European and American explorers of the nineteenth century who set out on nailed sledges found them "
        "shaken apart within a few miles, and took up the Inuit design. Farther south, the same skills built the "
        "heavy timber sledges on which stone and timber were hauled.",
  strategy="The sledge maker adds production and a little trade, and the city raises the great stone wonders of the "
           "megalith age faster. It needs wood and goes out of use when machinery arrives.",
  icon='A sledge maker\'s bench with a half-finished sledge: two long curved runners, crossbars and coils of rawhide '
       'lashing. Wood brown, bone white, rawhide tan.',
  splash=None)

B(key='HZ_COLOSSUS_OF_DJEHUTIHOTEP', kind='WW', name='Colossus of Djehutihotep', tech=SL, adv='ADVISOR_CULTURE',
  sizes=(2, 0, 2, 2), gates=[('iPrereqPopulation', 3), ('PrereqInCityBuildings', blist(['BUILDING_HZ_SLEDGE_MAKER']))],
  eff=[('CommerceChanges', commerce(0, 0, 2))] + culture_doubling(1) + [('iWorkerSpeedModifier', 10)],
  gp=('UNIT_GREAT_ENGINEER', 2), props=[('TOURISM', 2)], flav=[('PRODUCTION', 4), ('CULTURE', 3)], nuke=True,
  summary='+2 culture (doubles), +10 percent worker speed in the whole realm, Great Engineer points, tourism 2; needs '
          'pop 3 and a Sledge Maker',
  pedia="Djehutihotep governed the Hare nome, the fifteenth province of Upper Egypt, under three kings of the Twelfth "
        "Dynasty, about 1900 BC, and was one of the most powerful provincial governors of his age. His tomb at Deir "
        "el-Bersha held a painting of the moving of his colossal statue: thirteen cubits, nearly 6.8 metres, of stone "
        "from the alabaster quarries of Hatnub, estimated at some 58 tonnes. The statue sits lashed to a wooden "
        "sledge, and 172 men in four double rows haul on four ropes. The inscription beside it tells how young men, "
        "quarrymen and miners made a road for it, since the way was difficult beyond anything, and how the city "
        "gathered rejoicing to see it come. The statue has never been found, and the painting was smashed in 1890; "
        "it is known from a photograph taken the year before.",
  strategy="The great haul is remembered: this city gains lasting culture and Great Engineers, and every worker of "
           "your realm works a little faster. It needs a Sledge Maker.",
  icon='A seated colossal statue of an Egyptian governor in pale alabaster lashed onto a wooden sledge, ropes running '
       'forward. Alabaster white, wood brown, desert gold.',
  splash='A Middle Kingdom desert road near the Nile: a colossal seated statue of pale alabaster, lashed with ropes to '
         'a great wooden sledge, is hauled by four long double rows of men in white kilts leaning into their ropes, '
         'while an overseer claps the rhythm. Crowds of townspeople with palm branches wait ahead. Desert gold, alabaster white, Nile-blue sky.')

# ------------------------------------------------------------------ Turnpike Roads (Renaissance, cost column 51)
B(key='HZ_STAGECOACH_OFFICE', kind='REG', name='Stagecoach Office', tech=TP, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1), gates=[('PrereqOrBuildings', blist(ROADS)), ('PrereqBonuses', bonuses(DRAUGHT))],
  eff=[('CommerceChanges', commerce(2)), ('iTradeRouteModifier', 10)],
  props=[], flav=[('GOLD', 4), ('GROWTH', 1)],
  summary='+2 gold, +10 percent trade route yield; needs a road building and Horse or Donkey; never obsolete',
  pedia="A stagecoach ran its route in stages: at inns along the road, every ten or fifteen miles, tired horses were "
        "exchanged for fresh ones, and passengers and parcels were booked at the office in the town where the coach "
        "set out. The first recorded route in Britain ran from Edinburgh to Leith in 1610, and a national system was "
        "being organised by 1658. Even so, a Manchester company that advertised its Flying Coach in 1754 promised "
        "London in four and a half days. Turnpike roads changed the arithmetic: by 1836 the coach from London to "
        "Liverpool averaged about ten miles an hour, stops for fresh horses included. In America the coachbuilders of "
        "Concord, New Hampshire, built their first swinging stagecoach in 1827, and the Overland Mail ran to San "
        "Francisco from 1858. The railways ended the long-distance coach within a generation, in Britain by the "
        "early 1840s.",
  strategy="Coaches booked here carry passengers, parcels and news to the next town: the city earns gold and its trade "
           "routes pay more. It needs a road and horses or donkeys, and the International Road Congress asks for "
           "several.",
  icon='A painted wooden sign of a coach and four horses above an arched yard entrance, a coaching horn hanging '
       'beside it. Maroon, gold, black.',
  splash=None)

B(key='HZ_HORSE_OMNIBUS_DEPOT', kind='REG', name='Horse Omnibus Depot', tech=TP, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 1), gates=[('PrereqOrBuildings', blist(ROADS)), ('PrereqBonuses', bonuses(DRAUGHT))],
  obsolete='TECH_MASS_TRANSIT',
  eff=[('iHappiness', 1), ('YieldChanges', yields(0, 1)), ('CommerceChanges', commerce(1))],
  props=[], flav=[('GROWTH', 3), ('GOLD', 2)],
  summary='+1 happiness, +1 production, +1 gold; needs a road building and Horse or Donkey; obsolete with Mass Transit',
  pedia="In 1662 Blaise Pascal launched coaches in Paris that anyone could board for five sols, the first public "
        "transport service known; it ran for about fifteen years. The idea returned in the 1820s. Stanislas Baudry "
        "ran a coach service at Nantes and then in Paris, where his omnibuses, from the Latin for everyone, began "
        "service on 28 April 1828. On 4 July 1829 the coachbuilder George Shillibeer started a London omnibus from "
        "Paddington to the Bank along the New Road. Horse buses carried clerks and shoppers across growing towns for a "
        "few pence, and their depots, with stables, harness rooms and yards, became part of every large town. The London General Omnibus Company was formed in 1855 to unite the "
        "city's services. The last horse bus ran in Paris in January 1913 and in London on 4 August 1914.",
  strategy="A cheap ride across town for clerks and shoppers makes the city happier and a little busier. It needs a "
           "road and horses or donkeys, and gives way to motor buses with Mass Transit.",
  icon='A two-horse omnibus with a long boxy body, passengers seated along the roof, a destination board on its side. '
       'Yellow, dark green, chestnut.',
  splash=None)

B(key='HZ_HOLYHEAD_ROAD', kind='WW', name='Holyhead Road', tech=TP, adv='ADVISOR_ECONOMY',
  sizes=(2, 0, 2, 2), gates=[('iPrereqPopulation', 6), ('PrereqInCityBuildings', blist(['BUILDING_HZ_STAGECOACH_OFFICE']))],
  eff=[('iTradeRoutes', 1), ('iTradeRouteModifier', 25),
       ('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_STAGECOACH_OFFICE', (1,))]))],
  gp=('UNIT_GREAT_ENGINEER', 2), props=[('TOURISM', 2)], flav=[('GOLD', 5), ('PRODUCTION', 2)], nuke=True,
  summary='+1 trade route, +25 percent trade route yield, every Stagecoach Office +1 gold, Great Engineer points, '
          'tourism 2; needs pop 6 and a Stagecoach Office',
  pedia="After the Act of Union of 1800 joined Ireland to Great Britain, the road from London to Holyhead, the port "
        "for Dublin, became a road of state. The Holyhead Roads Act of 1815 paid for it to be rebuilt, the first great "
        "civilian road scheme funded by the state in Britain since Roman times, and allowed the existing turnpike "
        "interests along it to be bought out. Thomas Telford rebuilt it on deep stone foundations, with gradients "
        "gentle enough for coaches to keep their pace through the mountains of north Wales, and finished the work in "
        "1826 with the Menai Suspension Bridge to Anglesey. The London mail coach, which had needed 45 hours, now took "
        "27. The road, about 390 kilometres long, is still a main road today, and a survey of its Welsh section in 1998 "
        "to 2000 found that some two fifths of Telford's road and its works survive, with toll houses, depots, "
        "milestones and gates.",
  strategy="Telford's road makes this city a hub of the coaching age: an extra trade route, richer trade and Great "
           "Engineers, and every Stagecoach Office you own earns more gold. It needs a Stagecoach Office.",
  icon='A grey stone road curving through green Welsh mountains, a white milestone in front. Slate grey, green, white.',
  splash='A mail coach with four horses climbs Telford\'s road through the mountains of north Wales in the 1830s, the '
         'smooth grey road carried on a long stone wall above a valley; a white milestone and a small six-sided toll '
         'house stand by the roadside, and far away the chains of a suspension bridge cross a strait to an island. '
         'Slate grey, mountain green, coach maroon.')

# ------------------------------------------------------------------ Electric Tramways (Industrial, cost column 70)
B(key='HZ_INTERURBAN_RAILWAY', kind='REG', name='Interurban Railway', tech=ST, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1),
  gates=[('bPrereqPower', 1),
         ('PrereqOrBuildings', blist(['BUILDING_STREET_CARS', 'BUILDING_RAILROAD_STATION', 'BUILDING_TELEPORT_BOOTH']))],
  eff=[('iTradeRoutes', 1), ('CommerceChanges', commerce(2))],
  props=[], flav=[('GOLD', 4), ('GROWTH', 2)],
  summary='+1 trade route, +2 gold; needs power and Street Cars or a Railroad Station; never obsolete',
  pedia="Once electric trams had proved themselves in the cities, their lines reached out into the country. An "
        "interurban was an electric railway heavier and faster than a town tramway, running in the streets of the "
        "towns and on its own track between them, and carrying mostly passengers. The first in the United States opened "
        "in Ohio in 1889; by 1916 there were some 15,580 miles of interurban track, and for a few years the industry "
        "was the fifth largest in the country. In 1926 the Indianapolis Traction Terminal handled 500 trains a day. "
        "Belgium built a dense web of local light railways, the vicinal lines, which at their peak in 1945 were longer "
        "than the national railway network. Cars and buses took most of their passengers from the 1920s on, but "
        "interurban lines still run in the Netherlands, Poland, Japan and the mountains of Switzerland.",
  strategy="Electric cars run from this town to its neighbours, adding a trade route and some gold. It needs power and "
           "Street Cars or a Railroad Station, and the International Road Congress asks for several.",
  icon='A long red electric interurban car on a country track under an overhead wire, poles along the line. Red, '
       'cream, grass green.',
  splash=None)

B(key='HZ_RICHMOND_UNION_PASSENGER_RAILWAY', kind='WW', name='Richmond Union Passenger Railway', tech=ST,
  adv='ADVISOR_GROWTH', sizes=(2, 0, 1, 2),
  gates=[('iPrereqPopulation', 8), ('bPrereqPower', 1),
         ('PrereqOrBuildings', blist(['BUILDING_STREET_CARS', 'BUILDING_HZ_INTERURBAN_RAILWAY']))],
  eff=[('CommerceChanges', commerce(0, 0, 3))] + culture_doubling(1) +
      [('BuildingHappinessChanges', bhappy([('BUILDING_STREET_CARS', 1)]))],
  gp=('UNIT_GREAT_ENGINEER', 2), props=[('TOURISM', 3)], flav=[('GROWTH', 4), ('CULTURE', 3)], nuke=True,
  summary='+3 culture (doubles), +1 happiness in every city with Street Cars, Great Engineer points, tourism 3; needs '
          'pop 8, power and Street Cars or an Interurban Railway',
  pedia="Richmond, Virginia, is a city of steep hills, and it was there that the young engineer Frank Julian Sprague"
        " built the electric street railway that the world would copy. After trials late "
        "in 1887, regular service began on 2 February 1888 with ten cars, which drew current at 450 volts from "
        "overhead trolley wires. By June forty cars ran on about twelve miles of track, with steep grades and sharp "
        "curves. The system set the pattern for most of the electric tramways that followed around the world: Boston's "
        "was closely modelled on it, and by 1895 almost nine hundred electric street railways had been built in the "
        "United States. Richmond's trolleys ran until 25 November 1949, and the system is now an IEEE Milestone, an "
        "honour the engineers' institute gives to the turning points of electrical engineering.",
  strategy="The system the world copied: lasting culture and Great Engineers here, and every city of yours with Street "
           "Cars is happier. It needs power and Street Cars or an Interurban Railway.",
  icon='An 1888 electric streetcar with its trolley pole climbing a steep street under an overhead wire. Yellow car, '
       'dark red trim, blue sky.',
  splash='Richmond, Virginia, in 1888: a small open-platform electric streetcar with a trolley pole climbs a steep '
         'brick street under overhead wires, a spark at the pole; townspeople in late Victorian dress watch from the '
         'sidewalks, and a horse car waits, outmoded, at the foot of the hill. Brick red, car yellow, summer blue.')

# ------------------------------------------------------------------ Traffic Control (Atomic, cost column 84)
B(key='HZ_ROAD_RESEARCH_LABORATORY', kind='REG', name='Road Research Laboratory', tech=TC, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 1),
  gates=[('PrereqOrBuildings', blist(['BUILDING_ASPHALT_ROADS', 'BUILDING_HIGHWAY', 'BUILDING_SKYROAD_CONTROL_TOWER',
                                      'BUILDING_TELEPORT_BOOTH']))],
  eff=[('CommerceChanges', commerce(0, 3)), ('iHealth', 1), ('iTradeRouteModifier', 10)],
  props=[('EDUCATION', 3)], flav=[('SCIENCE', 4), ('GOLD', 2)],
  summary='+3 research, +1 health, +10 percent trade route yield, +3 education; needs Asphalt Roads, a Highway or a '
          'later road building',
  pedia="Britain's government set up the Road Research Laboratory in 1933 at Harmondsworth, west of London, under its "
        "Department of Scientific and Industrial Research, to study road materials and, more and more, the traffic "
        "on them. During the Second World War its engineers under William Glanville also worked on plastic armour "
        "and the bouncing bomb. After the war it became a laboratory of traffic: Reuben Smeed, later its deputy "
        "director, proposed in 1949 a formula linking road deaths to the numbers of vehicles and people, and John Glen "
        "Wardrop, head of its traffic section, set out in 1952 the principles by which drivers spread themselves over a "
        "network of roads, still the basis of traffic models. Frank Blackmore designed the mini-roundabout there, with "
        "its priority rule adopted in 1975. Renamed more than once, the laboratory was privatised in 1996.",
  strategy="Research into road surfaces, traffic flow and accidents brings science, safer streets and smoother trade. "
           "It needs asphalt roads, a highway or a later road building.",
  icon='A laboratory test rig: a heavy wheel rolling round a circular track of road surface, a dial gauge beside it. '
       'Asphalt black, steel, safety yellow.',
  splash=None)

B(key='HZ_CAPSTONE_WHEEL', kind='NW', name='International Road Congress', tech=TC, adv='ADVISOR_ECONOMY',
  sizes=(1, 0, 0, 1),
  gates=[('PrereqAmountBuildings', amount([('BUILDING_HZ_STAGECOACH_OFFICE', 2), ('BUILDING_HZ_INTERURBAN_RAILWAY', 2)]))],
  eff=[('CommerceChanges', commerce(0, 0, 3)),
       ('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_STAGECOACH_OFFICE', (1,)),
                                               ('BUILDING_HZ_INTERURBAN_RAILWAY', (2,))])),
       ('iWorkerSpeedModifier', 10)],
  gp=('UNIT_GREAT_ENGINEER', 1), props=[('EDUCATION', 5)], flav=[('GOLD', 4), ('PRODUCTION', 3)], nuke=False,
  tradition=True,
  summary='capstone: every Stagecoach Office +1 gold, every Interurban Railway +2 gold, +10 percent worker speed, +3 '
          'culture, +5 education, Great Engineer points, Tradition of the Wheel for units trained here; needs 2 '
          'Stagecoach Offices and 2 Interurban Railways (scaled by map size; neither ever obsoletes)',
  pedia="In 1907 the governments of France and Belgium decided to call an international congress on roads, which the "
        "motor car was beginning to transform. The first International Road Congress met in Paris in 1908, with "
        "nearly two thousand delegates from 28 countries, and on 27 April 1909 a permanent association was founded to "
        "hold such congresses regularly. They have met about every four years ever since, and from 1969 there have "
        "also been congresses on keeping roads open in winter. In 1931 the association published a dictionary of road "
        "terms in six languages, so that engineers of different countries could at least name the same things alike, "
        "and in 1970 it was given consultative status at the Economic and Social Council of the United Nations. Its "
        "technical committees, with members from more than a hundred countries, still compare how nations design, "
        "build, run and make safe their roads.",
  strategy="The crown of the Wheel: every Stagecoach Office and Interurban Railway of your realm earns more, workers "
           "build faster, and wheeled and supply units trained in this city learn to use any road, even the enemy's. "
           "It needs several Stagecoach Offices and Interurban Railways. A National Wonder.",
  icon='A round congress medal with a winding road and a spoked wheel under a laurel wreath. Bronze, dark green, gold.',
  splash='A congress hall in Paris in 1908: engineers from many nations in frock coats sit in tiered rows beneath '
         'national flags, a speaker at the rostrum points to a large painted cross-section of a road with its layers '
         'of stone, while through tall windows early motor cars and a horse cab pass on a boulevard raising dust. '
         'Gilt, dark wood, flag colours.')

# ------------------------------------------------------------------ High-Speed Rail (Atomic, cost column 85)
B(key='HZ_HIGH_SPEED_RAIL_STATION', kind='REG', name='High-Speed Rail Station', tech=HS, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1),
  gates=[('bPrereqPower', 1),
         ('PrereqOrBuildings', blist(['BUILDING_RAILROAD_STATION', 'BUILDING_MAGLEV_STATION', 'BUILDING_TELEPORT_BOOTH']))],
  eff=[('CommerceChanges', commerce(3)), ('iTradeRouteModifier', 15)],
  props=[('AIR_POLLUTION', -5)], flav=[('GOLD', 5), ('GROWTH', 2)],
  summary='+3 gold, +15 percent trade route yield, -5 air pollution; needs power and a Railroad Station or a later '
          'station',
  pedia="A high-speed line needs platforms of its own. The trains run on separate standard-gauge track, guided by "
        "automatic train control in the cab rather than by signals at the trackside, and long trains must be cleaned, "
        "boarded and sent on within minutes, so the timetable rules everything. The Japanese lines set the standard: "
        "in 2016 the operator of the Tokaido line reported an average delay of 24 seconds a train, natural disasters "
        "included, and earthquake detectors can bring the trains to a stop very quickly when the ground begins to "
        "shake. Since 1964 the Shinkansen lines have carried some ten billion passengers. Where such a station opens, "
        "journeys of a few hundred kilometres that once meant a flight or a long drive become a ride from city centre "
        "to city centre.",
  strategy="Fast trains bring traders and visitors: the city earns gold, its trade routes pay more and its air is "
           "cleaner. It needs power and a Railroad Station or a later station.",
  icon='A sleek white train nose at a platform edge with a departure board above. White, steel grey, signal blue.',
  splash=None)

B(key='HZ_TOKAIDO_SHINKANSEN', kind='WW', name='Tokaido Shinkansen', tech=HS, adv='ADVISOR_ECONOMY',
  sizes=(2, 0, 2, 3),
  gates=[('iPrereqPopulation', 12), ('PrereqInCityBuildings', blist(['BUILDING_HZ_HIGH_SPEED_RAIL_STATION']))],
  eff=[('iTradeRoutes', 2), ('iTradeRouteModifier', 25),
       ('BuildingHappinessChanges', bhappy([('BUILDING_HZ_HIGH_SPEED_RAIL_STATION', 1)]))],
  gp=('UNIT_GREAT_ENGINEER', 2), props=[('TOURISM', 4)], flav=[('GOLD', 5), ('GROWTH', 3)], nuke=True,
  summary='+2 trade routes, +25 percent trade route yield, +1 happiness in every city with a High-Speed Rail Station, '
          'Great Engineer points, tourism 4; needs pop 12 and a High-Speed Rail Station',
  pedia="Japanese National Railways built the Tokaido Shinkansen as an entirely new line between Tokyo and Osaka, "
        "beside the old narrow-gauge main line. Its president, Shinji Sogo, and its chief engineer, Hideo Shima, chose "
        "standard gauge, gentle curves, electric multiple-unit trains and automatic train control, and part of the "
        "money came from a World Bank loan of 80 million dollars, about 15 percent of the cost. The line opened on 1 "
        "October 1964, in time for the Olympic Games in Tokyo. Its first trains were designed for 210 kilometres an "
        "hour, and the Hikari express covered the 515 kilometres in four hours, later in three hours and ten minutes. "
        "Between 1964 and 2012 the line carried some 5.3 billion passengers, and it became the model for the fast "
        "railways of the world.",
  strategy="The first bullet train makes this city a hub: more trade routes, richer trade, Great Engineers, and every "
           "High-Speed Rail Station you own makes its city happier. It needs a High-Speed Rail Station.",
  icon='A white bullet train of 1964 with its round blue-banded nose, a snow-capped mountain small behind it. White, '
       'blue, snow grey.',
  splash='A white bullet train of 1964 with its rounded nose and blue band races along an embankment through green rice '
         'fields, snow-capped Mount Fuji rising behind it under a clear autumn sky; children on a farm track wave small '
         'flags. White, blue, rice green, Fuji grey-white.')

# ------------------------------------------------------------------ Electric Vehicles (Information, cost column 98)
B(key='HZ_ELECTRIC_BUS_DEPOT', kind='REG', name='Electric Bus Depot', tech=EV, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 1),
  gates=[('bPrereqPower', 1), ('PrereqOrBuildings', blist(['BUILDING_BUS_STATION', 'BUILDING_TELEPORT_BOOTH']))],
  eff=[('iHealth', 1), ('iHappiness', 1)],
  props=[('AIR_POLLUTION', -10)], flav=[('GROWTH', 4)],
  summary='+1 health, +1 happiness, -10 air pollution; needs power and a Bus Station',
  pedia="Electric buses are not new. On 29 April 1882 Werner Siemens demonstrated his Elektromote, a carriage drawing "
        "current from overhead wires, in a suburb of Berlin, and trolleybuses served hundreds of cities in the "
        "twentieth century. Batteries strong enough to run a full-size bus all day arrived much later, and the city "
        "that showed what they could do was Shenzhen in southern China, which replaced its entire fleet: since 1 "
        "January 2018 all of its more than sixteen thousand buses have been battery-electric. A depot for such buses is "
        "a garage, a workshop and a charging station in one, with long rows of chargers where the fleet refills, often "
        "overnight. The streets the buses serve lose the noise and the diesel fumes that buses once brought with "
        "them.",
  strategy="Quiet, clean buses make the city healthier and happier and clear its air. It needs power and a Bus Station.",
  icon='A rounded modern bus plugged into a charging post by a thick cable, a green lightning mark on its side. White, '
       'leaf green, charcoal.',
  splash=None)

# ------------------------------------------------------------------ Pressurized Rovers (Nanotech, cost column 109)
B(key='HZ_PRESSURIZED_ROVER_GARAGE', kind='REG', name='Pressurized Rover Garage', tech=PR, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 1), cats=MOON_MARS, gates=[],
  eff=[('iTradeRoutes', 1), ('YieldChanges', yields(0, 8)), ('CommerceChanges', commerce(0, 8))],
  props=[], flav=[('PRODUCTION', 3), ('SCIENCE', 3)],
  summary='Moon and Mars cities: +1 trade route, +8 production, +8 research',
  pedia="A pressurized rover is a small spacecraft on wheels, and it needs a hangar as an aircraft does. Designs such as "
        "NASA's Space Exploration Vehicle dock to a habitat through a hatch or a suitport, so that crews pass between "
        "rover and base in shirt sleeves and the dust stays outside. A garage for such rovers keeps them under cover "
        "from radiation, the cold of the lunar night and the storms of Mars. Its workshops replace the wheels and "
        "seals that sharp, abrasive regolith wears out, recharge the batteries or fuel cells and restock air, water and "
        "food for the next traverse. With a few rovers in service, one settlement can reach mines, ice fields and "
        "observatories far beyond walking range.",
  strategy="Rovers carry crews and cargo across the surface: the city gains a trade route, production and research. "
           "Moon and Mars cities only.",
  icon='A white pressurized rover with a round docking hatch backed into a lit garage bay cut into a grey crater wall. '
       'White, warm amber light, regolith grey.',
  splash=None)

B(key='HZ_MARS_TRAVERSE_DEPOT', kind='REG', name='Mars Traverse Depot', tech=PR, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 1), cats=MARS,
  gates=[('PrereqInCityBuildings', blist(['BUILDING_HZ_PRESSURIZED_ROVER_GARAGE']))],
  eff=[('CommerceChanges', commerce(0, 12)), ('SpecialistCounts', specialists([('SPECIALIST_SCIENTIST', 1)]))],
  props=[('EDUCATION', 3)], flav=[('SCIENCE', 5)],
  summary='Mars cities: +12 research, 1 Scientist slot, +3 education; needs a Pressurized Rover Garage',
  pedia="Plans for the human exploration of Mars have long counted on long drives. A study of the 1980s, The Case for "
        "Mars, sketched a long-duration rover for distant traverses, and NASA's later reference designs placed a "
        "pressurized rover for two at the outpost, powered by a radioisotope generator that does not depend on "
        "sunlight. A traverse depot is the base camp of such journeys: it plans the routes, caches oxygen, water and "
        "spare parts along them, and receives the cores, samples and soil maps the crews bring back. Its surveys are "
        "the first step towards a living Mars, because nobody can turn the deserts green before knowing where ice lies "
        "under the ground and which soils will hold it.",
  strategy="Field geology on long drives makes this Martian city a centre of research and adds a Scientist. It needs a "
           "Pressurized Rover Garage.",
  icon='A red Martian dune field with rover tracks leading to a domed depot with a tall radio mast and flagged cache '
       'markers. Rust red, white, signal orange.',
  splash=None)

# ---------------------------------------------------------------- re-home proposals (judged by hand: DECISIONS_R8 1)
MANUAL = ('VERDICT (manual; tools\\rehome_check.py cannot read the round-8 plan): ')
REHOME = [
    ('BUILDING_STREET_CARS', 'building', 'TECH_RAILROAD', ST,
     'Street Cars IS the electric street railway of the technology (the guide asks for this re-home). ' + MANUAL +
     'SAFE-LATER, nothing stranded (cost column 63 -> 70). Only dependant: BUILDING_PUBLIC_TRANSPORTATION (Mass '
     'Transit, column 70) lists it in a PrereqOrBuildings with Bus Station, Railroad Station, Subway Station and others '
     'that it has at column 70 anyway; no unit, project or Python names it.'),
    ('BUILDING_TOLL_HOUSE', 'building', 'TECH_USURY', TP,
     'Its pedia is the toll house of the English turnpike trusts (18th-19th c.), the subject of Turnpike Roads. ' +
     MANUAL + 'SAFE-LATER, nothing stranded (cost column 45 -> 51): no live building, unit or Python names it; its '
     'ObsoleteTech Applied Economics (75) and its replacement Customs Office stay later.'),
    ('BUILDING_TRAFFIC_SIGNALS', 'building', 'TECH_INCANDESCENT_LIGHTING', TC,
     'Traffic signals are the subject of Traffic Control (London 1868, Cleveland 1914, Detroit 1920). ' + MANUAL +
     'SAFE-LATER (cost column 68 -> 84). Only dependant: BUILDING_TRAFFIC_CAMERAS (Knowledge Management, column 89) '
     'needs it in the city - still later than 84, so it waits no longer. The largest move of the batch (16 columns): '
     'the coordinator may prefer to keep it.'),
    ('BUILDING_TRAFFIC_ENGINEERING_AGENCY', 'building', 'TECH_CHAOS_THEORY', TC,
     'Traffic engineering is the science of Traffic Control. ' + MANUAL + 'SAFE-EARLIER (cost column 87 -> 84); its '
     'own needs (Highway, Highway Systems 76) stay earlier; nothing names it.'),
    ('BUILDING_ELECTRIC_VEHICLE_RECHARGING_STATION', 'building', 'TECH_FUEL_CELLS', EV,
     'A charging station for electric cars is the subject of Electric Vehicles, not of fuel cells. ' + MANUAL +
     'SAFE-LATER, nothing stranded (cost column 87 -> 98): nothing names it; its ObsoleteTech Teleportation (129) and '
     'its replacement Wireless EV Charging (Electromagnetic Voltage, 108) stay later.'),
]

# ---------------------------------------------------------------- great people names
GP = [
    ('UNIT_GREAT_ENGINEER', 'Pierre-Marie-Jerome Tresaguet', 'French road engineer, 1716-1796; the first scientific method of road building (two layers of stone)'),
    ('UNIT_GREAT_ENGINEER', 'John Loudon McAdam', 'Scottish road builder, 1756-1836; surveyor of the Bristol turnpikes from 1816, macadam roads'),
    ('UNIT_MERCHANT', 'John Palmer', 'English theatre owner of Bath, 1742-1818; started the mail coaches (Bristol to London, 2 August 1784)'),
    ('UNIT_MERCHANT', 'George Shillibeer', 'English coachbuilder, 1797-1866; first London omnibus, 4 July 1829'),
    ('UNIT_GREAT_ENGINEER', 'John Peake Knight', 'English railway engineer, 1828-1886; the first traffic signal, Westminster, 1868'),
    ('UNIT_GREAT_ENGINEER', 'Frank Julian Sprague', 'American electrical engineer, 1857-1934; the Richmond electric street railway, 1888'),
    ('UNIT_GREAT_STATESMAN', 'William Phelps Eno', 'American traffic reformer, 1858-1945; wrote New York\'s traffic code of 1903'),
    ('UNIT_GREAT_STATESMAN', 'Shinji Sogo', 'Japanese railway president, 1884-1981; led Japanese National Railways to the Tokaido Shinkansen'),
    ('UNIT_GREAT_ENGINEER', 'Hideo Shima', 'Japanese engineer, 1901-1998; chief engineer of the first Shinkansen'),
    ('UNIT_SCIENTIST', 'Reuben Smeed', 'British statistician, 1909-1976; Smeed\'s law of road deaths (1949), deputy director of the Road Research Laboratory'),
    ('UNIT_SCIENTIST', 'John Glen Wardrop', 'English mathematician, 1922-1989; the equilibrium principles of traffic assignment (1952)'),
]

HINTS = [
    "The International Road Congress, the Wheel's capstone, asks for Stagecoach Offices and Interurban Railways across "
    "your realm, and since neither ever goes out of use they can be built long before you need them.",
    "The Richmond Union Passenger Railway makes every city with Street Cars happier, and the Tokaido Shinkansen does the "
    "same for every city with a High-Speed Rail Station.",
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


def building_xml(e):
    t = 'BUILDING_' + e['key']
    L = [('Type', t)]
    if e['kind'] == 'WW':
        L.append(('iMaxGlobalInstances', 1))
    elif e['kind'] == 'NW':
        L.append(('iMaxPlayerInstances', 1))
    if USE_TRADITION and e.get('tradition'):
        # schema order: FreePromoTypes immediately before MapCategoryTypes (staging\NT\capstone_tag_NT.md)
        L.append(('FreePromoTypes', [('FreePromoType', [('PromotionType', TRADITION)])]))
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
    L.append(('iAsset', {'WW': 10, 'NW': 6, 'REG': 6 if is_space(e) else 4}[e['kind']]))
    L.append(('Flavors', flavors(e['flav'])))
    if e['kind'] == 'WW':
        L.append(('iConquestProb', 100))
    elif e['kind'] == 'NW':
        L.append(('bNeverCapture', 1))
    else:
        L.append(('iConquestProb', 66 if is_space(e) else 75))
    if e.get('nuke'):
        L.append(('bNukeImmune', 1))
    if e['props']:
        L.append(('PropertyManipulators', props(e['props'])))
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


def order():
    return sorted(PLAN_CW, key=lambda x: float(PLAN_CW[x]['x_new']))


def text_entries():
    out = []
    for t in order():
        adv, fl, effx, qs, pedia, quote, strat, icon = TECHS[t]
        base = 'TXT_KEY_' + t
        out += [(base, PLAN_CW[t]['name']), (base + '_PEDIA', pedia), (base + '_QUOTE', quote), (base + '_STRATEGY', strat)]
    for e in SPEC:
        t = 'TXT_KEY_BUILDING_' + e['key']
        out += [(t, e['name']), (t + '_PEDIA', e['pedia']), (t + '_STRATEGY', e['strategy'])]
    return out


def main():
    missing = [t for t in PLAN_CW if t not in TECHS] + [t for t in TECHS if t not in PLAN_CW]
    if missing:
        sys.exit('techs not matching the plan: %s' % missing)
    n = dict((k, sum(1 for e in SPEC if e['kind'] == k)) for k in ('REG', 'WW', 'NW'))
    xml = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch CW (round 8 "Crescendo", thread "the Wheel"): land transport - %d ordinary '
           'buildings, %d World Wonders, %d National Wonder -->' % (n['REG'], n['WW'], n['NW']),
           '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">',
           '\t<BuildingInfos>']
    for e in SPEC:
        xml += building_xml(e)
    xml += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    write(os.path.join(CW, 'Modules', 'Horizons', 'Horizons_CW_CIV4BuildingInfos.xml'), '\n'.join(xml))

    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, v in text_entries():
        txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % esc(v), '\t</TEXT>']
    txt += ['</Civ4GameText>', '']
    write(os.path.join(CW, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_CW_CIV4GameText.xml'), '\n'.join(txt))

    rows = ['type\tadvisor\tflavors\teffects\tquote_source']
    for t in order():
        adv, fl, effx, qs = TECHS[t][:4]
        rows.append('\t'.join((t, adv, fl, effx, qs)))
    write(os.path.join(CW, 'techs_CW.tsv'), '\n'.join(rows) + '\n')

    art = ['id\tkind\tsubject\tbrief']
    for t in order():
        art.append('\t'.join(('hz_tech_' + t[len('TECH_HZ_'):].lower(), 'icon', PLAN_CW[t]['name'] + ' (technology)',
                              TECHS[t][7] + ' One bold object that reads at 48 pixels; no text.')))
    for e in SPEC:
        i = 'hz_' + e['key'][len('HZ_'):].lower()
        art.append('\t'.join((i, 'icon', e['name'], e['icon'] + ' Button icon: one bold silhouette, readable at 64 px; no text.')))
        if e['kind'] != 'REG':
            label = 'World Wonder' if e['kind'] == 'WW' else 'National Wonder'
            art.append('\t'.join((i, 'splash', e['name'], e['splash'] + ' %s splash; no readable text.' % label)))
    write(os.path.join(CW, 'art_CW.tsv'), '\n'.join(art) + '\n')

    rh = ['type\tkind\told_tech\tnew_tech\twhy'] + ['\t'.join(r) for r in REHOME]
    write(os.path.join(CW, 'rehome_CW.tsv'), '\n'.join(rh) + '\n')
    gp = ['unit\tname\tnote'] + ['\t'.join(r) for r in GP]
    write(os.path.join(CW, 'gp_names_CW.tsv'), '\n'.join(gp) + '\n')
    write(os.path.join(CW, 'hints_CW.json'), json.dumps(HINTS, indent=2) + '\n')

    print('written: %d buildings, %d text entries, %d art rows, %d re-homes, %d great-people names, %d hints'
          % (len(SPEC), len(text_entries()), len(art) - 1, len(REHOME), len(GP), len(HINTS)))
    for e in SPEC:
        print('  %-3s %-36s %-27s %6d  %s' % (e['kind'], e['key'], e['tech'], cost(e['tech'], e['kind']), e['summary']))


if __name__ == '__main__':
    main()
