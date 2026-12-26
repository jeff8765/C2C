# -*- coding: utf-8 -*-
"""gen_oe.py - single source of truth for Horizons batch OE (round 3 "Orbitals": random events of orbital megacities).

Writes, relative to the batch folder (the parent of this _work folder):
    Modules/Horizons/Horizons_OE_CIV4EventTriggerInfos.xml
    Modules/Horizons/Horizons_OE_CIV4EventInfos.xml
    XML/GameText/Modules/Horizons/Horizons_OE_CIV4GameText.xml
    art_requests_OE.tsv

Derived from staging/EV/_work/gen_ev.py (round 1) and staging/EL/_work/gen_el.py (round 2).  Everything is declared in
the DATA section; the emitters keep the element order of C2C_CIV4EventSchema.xml and the self-checks at the end enforce
the batch rules (see notes_OE.md and the memory note c2c-event-authoring-gotchas.md).
Run:  python gen_oe.py [--table]
"""
import os, re, sys, collections

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
BUTTON = ',Art/Interface/Buttons/Process/Blank.dds,Art/Interface/Buttons/Beyond_the_Sword_Atlas.dds,8,5'

TRIGGERS = []
SECTION_TITLES = collections.OrderedDict([
    ('A', 'A. Orbital census: one-time milestones when an orbital city passes 100, 200 and 300 population (iWeight -1, once per player)'),
    ('B', 'B. Life in a spinning world: windfalls, dilemmas and trouble of orbital megacities'),
])


def ev(desc, **fx):
    """One choice (or follow-up).  Effects:
    gold, rgold, culture, techpct, bxy=[(building, yield, n)], bxc=[(building, commerce, n)], happy, health, anger,
    happyturns, revolt, pop, add=[(index, chance)], followup=True, local=text, aivalue
    """
    d = dict(fx)
    d['desc'] = desc
    return d


def trigger(name, section, buildings, weight, news, text, art, events, recurring=False, minpop=None, obsolete=(), summary=''):
    TRIGGERS.append(dict(name=name, section=section, buildings=list(buildings), weight=weight, news=news, text=text, art=art,
                         events=events, recurring=recurring, minpop=minpop, obsolete=list(obsolete), summary=summary))


# ====================================================================================== DATA
RESEARCH, GOLDC, CULTURE = 'COMMERCE_RESEARCH', 'COMMERCE_GOLD', 'COMMERCE_CULTURE'
CORE_CIS = 'BUILDING_SPACE_COLONY_CISLUNAR'
CORE_DEEP = 'BUILDING_SPACE_COLONY_DEEP_SPACE'
CORES = [CORE_CIS, CORE_DEEP]
# Spinning habitat hulls: the OH hull chain (each needs the one before it; all six are listed so that the trigger
# keeps working if a later hull is ever made to replace an earlier one) plus the live P2K spin habitats.
OH_HULLS = ['BUILDING_HZ_BERNAL_SPHERE', 'BUILDING_HZ_STANFORD_TORUS', 'BUILDING_HZ_CYLINDER_ARCHIPELAGO',
            'BUILDING_HZ_HABITAT_CONSTELLATION', 'BUILDING_HZ_HABITAT_BELT', 'BUILDING_HZ_SUNWARD_HABITAT_SHELL']
LIVE_CYLINDERS = ['BUILDING_CISLUNAR_ONEILL_CYLINDER', 'BUILDING_DEEP_SPACE_ONEILL_CYLINDER', 'BUILDING_DEEP_SPACE_MCKENDREE_CYLINDER']
SPIN_HULLS = OH_HULLS + LIVE_CYLINDERS + ['BUILDING_DEEP_SPACE_BISHOP_RING']
# Big cylinders only (weather, sideways sunlight through window strips)
CYLINDERS = ['BUILDING_HZ_CYLINDER_ARCHIPELAGO'] + LIVE_CYLINDERS
# Overflow guard for iTechPercent (see the gotchas note): a mandatory prerequisite of TECH_KARDASHEV_ASCENSION (x135).
GUARD = 'TECH_STELLAR_ENGINE'

# ------------------------------------------------------------------ A. Orbital census milestones
trigger('ORBITAL_CENSUS_100', 'A', CORES, -1, minpop=100,
        news='The census of the %s1_civ_adjective orbital city of %s2_city has counted more people than any city of old '
             'Earth ever held.',
        text='The census-takers of %s2_city have finished their count and checked it twice. No city of ancient Earth, not '
             'the greatest capital of any empire, ever held as many people as now live in these hulls, under mirrors and '
             'spin, in a place where once there was nothing but sunlight streaming past. Those who said that people '
             'belong on the ground have run out of arguments. The city asks how we wish to mark the count.',
        art=('The census', 'Inside a huge spinning space habitat, seen from a high balcony near one end: the land curves up '
             'on both sides and meets overhead, completely covered in terraced city blocks, parks and canals, with long '
             'bright strips of window running the length of the curved sky. In the foreground a crowd fills a plaza '
             'beneath a huge blank banner, cheering and throwing confetti.',
             'Bold shapes, warm festive light, the curved inner landscape must be obvious at a glance; no letters or '
             'numbers anywhere.'),
        summary='orbital city of size 100+: census festival (culture, festival) / plan for growth (+6 health) / city bond (gold)',
        events=[
            ev('Hold a census festival in every hull.', culture=15000, happyturns=20),
            ev('Plan for the next hundred: more gardens, more air, more room.', health=6),
            ev('Float a city bond on the strength of the count.', gold=30000, rgold=15000),
        ])

trigger('ORBITAL_CENSUS_200', 'A', CORES, -1, minpop=200,
        news='The %s1_civ_adjective orbital city of %s2_city now holds more people than whole nations of old Earth.',
        text='Twice past the old mark: %s2_city now counts more people than many nations of the old Earth, and they live '
             'in hull upon hull, each ring and cylinder turning at its own pace. A child can be born, schooled, married '
             'and grow old here without meeting a tenth of the neighbors. And yet the city works. The trams run on time, '
             'the gardens feed it and the radiators glow. The council would welcome a word from us.',
        art=('A city of many hulls', 'Open space with the Earth small and blue in a corner: a great cluster of spinning '
             'habitats, long cylinders, wheels and spheres side by side, each glittering with windows, linked by thin '
             'transit tubes along which tiny lit cars travel. Long flat mirror panels angle sunlight into them; the Sun '
             'is a bright point off to one side.',
             'Deep black and gold, crisp metallic shapes, a sense of enormous scale; no text.'),
        summary='orbital city of size 200+: festival of the districts (culture, festival) / a council for every district (+10 happy) / gold',
        events=[
            ev('Light every hull for a festival of the districts.', culture=30000, happyturns=25),
            ev('Give every district a council and a voice of its own.', happy=10),
            ev('Sell the naming rights of the new hulls.', gold=60000, rgold=30000),
        ])

trigger('ORBITAL_CENSUS_300', 'A', CORES, -1, minpop=300,
        news='The census of %s2_city has made it the largest city in the history of the %s1_civ_adjective people, and '
             'perhaps of all humankind.',
        text='The census office of %s2_city has given up counting heads and now counts hulls, districts and air. By any '
             'reckoning we know it is the greatest city people have ever built: a whole nation in orbit, living on light that '
             'once streamed uselessly past the Earth into the dark. Our ancestors argued whether people could ever '
             'leave the ground at all. More of us now live here than they could have dreamed. The city waits for our word.',
        art=('The great orbital city', 'Seen from far away, a broad glittering band of countless spinning habitats '
             'encircling the Sun like a ring of jewels, the nearest few large enough to show their windows and mirrors; '
             'far in the background, a tiny blue Earth. In the foreground, the silhouette of a single person at a '
             'window, looking out at it.',
             'Majestic, golden sunlight against black space, very simple bold forms; no text.'),
        summary='orbital city of size 300+: festival (big culture burst) / room for all who come (+10 happy, +10 health) / gold',
        events=[
            ev('Declare a day of light across the whole city.', culture=60000, happyturns=30),
            ev('Write it into law: room and air for everyone who comes.', happy=10, health=10),
            ev('Share a dividend of the city among its builders.', gold=100000, rgold=50000),
        ])

# ------------------------------------------------------------------ B. Life in a spinning world
trigger('SPIN_UP_DAY', 'B', SPIN_HULLS, 30, recurring=True, minpop=20,
        news='The %s1_civ_adjective habitat of %s2_city is celebrating Spin-Up Day, the anniversary of the day its hull '
             'was first set turning.',
        text='Every year, at the same hour, the lights of %s2_city dim, the fans fall quiet, and the whole city stands '
             'still to feel the floor pressing up beneath its feet. On this day, long ago, the first hull was set turning '
             'and weight came into the world. The old tell of the slow hours before the floors grew heavy. The young '
             'mostly want the light show on the axis. The organizers ask what kind of day it should be.',
        art=('Spin-Up Day', 'Inside a rotating space habitat: a long valley of rooftops and gardens that curves upward on '
             'both sides until it meets overhead. Along the central axis of the habitat floats a glittering light show '
             'of hundreds of small glowing lanterns and drones arranged in a long spiral. In the foreground families '
             'stand still with eyes closed and hands open, feeling the floor, while children point up at the lights.',
             'Night-time, dimmed window strips, bright lights in gold and blue; joyful but solemn; no fire, no text.'),
        summary='recurring: the bell at the hour (festival) / a show on the axis (gold; culture, festival) / sell the broadcast (gold; anger)',
        events=[
            ev('Ring the old bell at the hour of spin-up, and give everyone the day.', happyturns=10),
            ev('Light the axis with the grandest show the hull has ever seen.', gold=-8000, culture=6000, happyturns=15),
            ev('Sell the broadcast to every habitat in the Solar System.', gold=6000, rgold=6000, anger=4),
        ])

trigger('FIRST_RAIN', 'B', CYLINDERS, 150, minpop=40,
        news='For the first time in its history, it has rained inside the %s1_civ_adjective habitat of %s2_city.',
        text='For a week clouds have been gathering along the axis of %s2_city, a thin gray thread running the whole length '
             'of the cylinder. This morning it broke. The rain does not fall straight: the spin bends every drop, so it '
             'slants across the valleys as if driven by a wind that is not there. All over the city people have stopped '
             'work to stand in it with their faces turned up. The climate engineers say it can be managed, even '
             'scheduled.',
        art=('The first rain', 'Inside a giant space cylinder: green valleys and small towns curve up on both sides and '
             'meet overhead, and a long thin line of gray cloud runs straight along the middle of the sky. Rain falls '
             'from it in slanted streaks. In the foreground, people on a town square stand in the rain with their faces '
             'and open hands turned up, laughing; one holds a child on her shoulders.',
             'Soft silver and green, wet shining surfaces, a gentle joyful mood; no text.'),
        summary='one-time, cylinder city of size 40+: rain holiday (culture, festival) / scheduled rain for the farms (+4 health) / sell rain-day passages (gold; anger)',
        events=[
            ev('Let it rain. Declare a holiday and let the people stand in it.', culture=8000, happyturns=15),
            ev('Teach the climate engineers to schedule rain for the farms.', health=4),
            ev('Sell rain-day passages to tourists from Earth.', gold=12000, rgold=6000, anger=4),
        ])

trigger('LONG_HOT_WEEK', 'B', ['BUILDING_HZ_RADIATOR_VANE_ARRAY'], 40, recurring=True, minpop=30,
        news='A coolant leak in its radiators has brought a week of stifling heat to the %s1_civ_adjective habitat of '
             '%s2_city.',
        text='Space is cold, but it is empty, and emptiness carries no heat away: every watt that %s2_city burns must leave '
             'through its radiators as invisible infrared light, or stay inside and cook the city. Now a coolant loop in '
             'the radiator vanes has sprung a leak, two vanes have gone cold, and the air in the lower districts is '
             'climbing past blood heat. The engineers can mend the loop in a week. What does the city do until then?',
        art=('The long hot week', 'The outside of a space habitat: rows of huge flat radiator panels sticking out like '
             'fins. Paint them as a thermal camera would show them: most panels warm orange, two of them dark blue and '
             'dead, with a thin glittering spray of escaping coolant drifting from a cracked pipe between them. Small '
             'suited workers on a tether gantry crawl toward the leak. Black space behind.',
             'Thermal-camera colors, warm oranges against black and two cold blue panels, a tense, oppressive mood; no text.'),
        summary='recurring: shut the foundries (1 turn disorder) / fly in coolant (gold) / keep working (gold; 40%: 3 turns disorder + anger)',
        events=[
            ev('Dim the mirrors and shut the foundries until the loop is mended.', revolt=1),
            ev('Fly in coolant and spare vanes on the fastest ships we have.', gold=-12000, rgold=-4000),
            ev('Keep the foundries running. People can sleep in the cool districts.', gold=6000, add=[(4, 40)]),
            ev('The heat breaks the city.', followup=True, revolt=3, anger=6,
               local='The heat won. Heat sickness has filled the clinics of %s2_city, the cool districts are packed '
                     'shoulder to shoulder, and the foundries have stopped anyway.'),
        ])

trigger('DARK_VALLEY', 'B', SPIN_HULLS, 35, recurring=True, minpop=30,
        news='A misaligned mirror has left one valley of the %s1_civ_adjective habitat of %s2_city without a dawn.',
        text='The great mirrors outside %s2_city tilt a little every hour to make the day, folding dawn, noon and dusk in '
             'through the windows. This week one mirror has jammed a few degrees off true. The other valleys wake to '
             'sunlight as usual, but one valley has had no dawn for six days. Its gardens are pale, its people sleep '
             'badly, and they have begun to call themselves the Night Ward. The mirror riggers are ready to go out.',
        art=('The valley without dawn', 'Inside a spinning habitat the land curves up on both sides: every valley is lit '
             'by warm morning light falling through long window strips, except one valley in the foreground that lies '
             'in deep blue shadow, its houses lit only by lamps and lanterns. Above, through a window, a huge mirror '
             'panel can be seen hanging at a slightly wrong angle.',
             'Strong contrast of gold sunlight and deep blue shade; melancholy but beautiful; no text.'),
        summary='recurring: lamps and patience (anger) / riggers out today (gold) / lantern festival (gold; culture, festival)',
        events=[
            ev('Lend the valley lamps and patience. The mirror crews will get to it.', anger=4),
            ev('Send the riggers out onto the mirror today, whatever it costs.', gold=-9000, rgold=-3000),
            ev('Turn the long night into a lantern festival while the crews work.', gold=-3000, culture=3000, happyturns=10),
        ])

trigger('DAY_LENGTH_VOTE', 'B', ['BUILDING_HZ_HABITAT_ASSEMBLY_HALL'], 150, minpop=40,
        news='The citizens of %s2_city have voted to give their %s1_civ_adjective habitat a day and a year of its own.',
        text='A habitat can have any day it likes: the mirrors only have to be told. For generations %s2_city has kept the '
             'twenty-four hour day of Earth. Now its assembly has voted, by a wide margin, for a twenty-five hour day that '
             'most people say suits them better, and for seasons: a cool dim winter, and a long bright summer for the '
             'orchards. The shipping houses warn that every timetable with Earth will be thrown out. The vote awaits our '
             'confirmation.',
        art=('The day-length vote', 'A large round assembly hall inside a space habitat, its curved back wall a tall window '
             'through which the land can be seen rising upward and arching overhead. Hundreds of citizens hold up '
             'colored voting paddles, most of them the same color, while on a dais a speaker points to a big model of '
             'the Sun and a mirror.',
             'Bright civic daylight, warm wood and white stone, lively crowd; no letters or numbers anywhere.'),
        summary='one-time, size 40+: confirm the vote (+4 happy) / confirm it with seasons (gold; +3 happy, +3 health) / overrule it (gold; anger)',
        events=[
            ev('Confirm the vote. The city may keep its own time.', happy=4),
            ev('Confirm the long day, and pay to add seasons for the orchards.', gold=-12000, happy=3, health=3),
            ev('Overrule the vote. Trade runs on Earth time.', gold=14000, rgold=6000, anger=6),
        ])

trigger('AXIS_FLYERS', 'B', ['BUILDING_HZ_AXIAL_PARK'], 150, minpop=40,
        news='Flying on muscle power along the axis has become the great craze of the %s1_civ_adjective habitat of '
             '%s2_city.',
        text='Near the axis of %s2_city there is almost no weight at all, yet the air is nearly as thick as on the ground below. '
             'With a pair of light wings and some determination a person can fly there on muscle alone, and this year '
             'everyone is doing it. The sky above the axial park is a swarm of homemade wings, the repair shops are full, '
             'and twice this month a flier has drifted out too far and had to be caught in the nets.',
        art=('The axis flyers', 'Inside a spinning space habitat: the land curves up on both sides and meets overhead, and '
             'along the empty central axis dozens of people fly with large colorful pedal-driven or flapping wings made '
             'of thin fabric and struts, like dragonflies. A wide safety net is strung below them. Small figures on the '
             'curved ground far below watch and wave.',
             'Bright airy daylight, many vivid colors of wings against pale sky and green land; exhilarating; no text.'),
        summary='one-time, size 40+: flying hall and league (gold; +300 culture on the Axial Park) / nets and licenses (+3 health; anger) / let them fly (culture; 30%: anger)',
        events=[
            ev('Build a proper flying hall, with lanes, nets and a racing league.', gold=-12000,
               bxc=[('BUILDING_HZ_AXIAL_PARK', CULTURE, 300)]),
            ev('Require nets, lanes and a license for every pair of wings.', health=3, anger=4),
            ev('Let them fly. A city that flies on its own muscles fears nothing.', culture=5000, add=[(4, 30)]),
            ev('A flier falls.', followup=True, anger=6,
               local='A young flier drifted out past the nets of %s2_city and fell. The city is mourning, and angry with '
                     'those who let it happen.'),
        ])

trigger('NEWCOMER_LINER', 'B', CORES, 35, recurring=True, minpop=50,
        news='A liner crowded with migrants has docked at the %s1_civ_adjective orbital city of %s2_city.',
        text='The liner was rated for four thousand passengers. It has docked at %s2_city with three times that number: '
             'families from Earth and from the older habitats, all of them sure there was work and room up here. There '
             'is work. There is not room. The berths are full, the farms are planned to the last mouth, and the newcomers '
             'are already camping in the cargo halls. The harbor master needs to know what to tell them.',
        art=('The newcomer liner', 'A vast cargo hall inside a space station, its far wall a huge open docking port with '
             'the nose of a long passenger ship visible through it. The hall is full of people sitting on luggage and '
             'bundles, families with children and elderly people, some asleep, while a few officials with tablets move '
             'among them.',
             'Cool industrial light, crowded and human, hopeful and anxious faces; no text.'),
        summary='recurring, size 50+: sponsored only (+2 population; anger) / take them all (+8 population; anger, 1 turn disorder) / emergency berths (gold; +6 population, festival)',
        events=[
            ev('Take in those with sponsors and berths, and send the rest on.', pop=2, anger=5),
            ev('Take them all. We will find room somehow.', pop=8, anger=10, revolt=1),
            ev('Open emergency berths in the new hull at state expense.', gold=-16000, rgold=-4000, pop=6, happyturns=5),
        ])

trigger('BORN_IN_SPIN', 'B', SPIN_HULLS, 150, minpop=60,
        news='Young people born in the %s1_civ_adjective habitat of %s2_city are refusing the customary journey to Earth.',
        text='Every child of %s2_city is promised one journey to Earth, to see where the family came from. This year most '
             'of them have said no. Raised in hulls that spin a little gentler than Earth pulls, they tried full Earth '
             'weight in the training centrifuge and hated it. An open sky with nothing overhead makes them dizzy, they '
             'say, and a horizon that falls away instead of rising is simply wrong. Their grandparents are hurt, and the '
             'Earth newspapers call them ungrateful.',
        art=('Born in spin', 'Split scene: on the left, a group of tall slender teenagers relax on a grassy slope inside '
             'a spinning habitat, the land curving up behind them into the sky; on the right, seen through a round '
             'window, the flat open landscape of Earth under a huge empty blue sky, looking strange and exposed. One '
             'teenager glances at the window with a doubtful face.',
             'Warm greens inside, cold pale blue outside; thoughtful mood; no text.'),
        summary='one-time, size 60+: let them be (+6 happy) / compulsory journey (culture; anger) / a great Earth hall (gold; culture, festival)',
        events=[
            ev('Let them be. Their home is here.', happy=6),
            ev('Make the journey part of every schooling, like it or not.', culture=6000, anger=9),
            ev('Bring Earth to them: a great hall of Earth sky and soil.', gold=-12000, culture=4000, happyturns=15),
        ])

trigger('CISTERN_SCANDAL', 'B', ['BUILDING_HZ_COMET_CISTERN'], 150, minpop=40,
        news='A water-ration scandal has broken out at the comet cistern of the %s1_civ_adjective habitat of %s2_city.',
        text='Every drop in %s2_city comes from comet ice melted into the great cistern, and every citizen holds a ration '
             'book for it. Now the auditors have found that the books do not balance. For years a ring of clerks has '
             'been printing extra water rights and selling them to the hotels and private gardens, while the ordinary '
             'wards made do with less. The ice is all there. The trust is not. The wards want names.',
        art=('The cistern scandal', 'A huge cavern-like tank room inside a space habitat, with a vast block of dirty '
             'comet ice slowly melting into a dark pool, pipes and valves along the walls. On a gantry in the '
             'foreground, an angry crowd of citizens waving ration books confronts a group of clerks in neat uniforms '
             'clutching folders.',
             'Cold blue water light, dramatic shadows, confrontation; no text.'),
        summary='one-time, size 40+: public trial (1 turn disorder; +4 happy) / repay the wards in water (gold; +4 health) / hush it up (gold; anger)',
        events=[
            ev('Hold a public trial and print every name.', revolt=1, happy=4),
            ev('Repay every ward in water, out of the treasury.', gold=-12000, health=4),
            ev('Hush it up, and quietly sell the spare rights to the hotels.', gold=10000, rgold=6000, anger=6),
        ])

trigger('WILDERNESS_PREDATORS', 'B', ['BUILDING_HZ_WILDERNESS_CYLINDER'], 30, recurring=True, minpop=60,
        news='The predators of the wilderness cylinder at the %s1_civ_adjective habitat of %s2_city have multiplied out '
             'of balance.',
        text='The wilderness cylinder of %s2_city was stocked to run itself: forest and meadow, deer and hares, and a few '
             'lynx to keep them honest. But a closed world has no room for a bad year. After a run of easy years the hares '
             'boomed, the lynx boomed after them, and now the hares are gone and hungry lynx are slipping into the '
             'orchards at the edge of town. The rangers have a plan. So does everyone else.',
        art=('The wilderness cylinder', 'Inside a spinning space habitat that is all wild forest: dark pine woods and '
             'meadows curve up on both sides and meet overhead, a sunlit strip of window running along the sky. In the '
             'foreground a lynx crouches at the edge of the woods beside an orchard fence, watching a row of small '
             'houses, while a ranger with binoculars watches the lynx.',
             'Deep greens and golden late-afternoon light, quiet tension; no text.'),
        summary='recurring, size 60+: cull the lynx (anger) / ship in prey (gold; culture, festival) / let nature balance (35%: 1 turn disorder + anger)',
        events=[
            ev('Close the trails and cull the lynx back to the planned number.', anger=8),
            ev('Ship in hares and deer from the farm hulls to restore the balance.', gold=-8000, rgold=-4000, culture=2000, happyturns=5),
            ev('Let the wild find its own balance. That is what it is for.', add=[(4, 35)]),
            ev('Lynx in the town.', followup=True, revolt=1, anger=8,
               local='The lynx of %s2_city did not wait for nature. A hungry one was found in a school garden, and the '
                     'town has shut its doors until the rangers finish their work.'),
        ])

trigger('LIGHT_TERRACES', 'B', SPIN_HULLS, 150, minpop=50, obsolete=[GUARD],
        news='Doctors in the %s1_civ_adjective habitat of %s2_city warn that people living near the axis are losing bone.',
        text='In %s2_city weight falls away as you climb toward the axis, and the high terraces, where a child can leap '
             'three times her own height, have become the fashionable place to live. Now the clinics report what the '
             'old studies predicted: those who never come down are slowly losing bone and muscle, as the first '
             'astronauts did. The terrace dwellers say they have never felt better. The doctors want limits on how long '
             'anyone may stay up there.',
        art=('The light terraces', 'Inside a spinning habitat: tall stepped terraces climb the inner wall toward the '
             'central axis, with elegant houses and hanging gardens on the high levels, where people leap in long slow '
             'bounds between the steps. Lower down, a doctor in a white coat holds up an X-ray image of a bone to a '
             'small crowd.',
             'Bright, elegant, airy upper levels against a more serious foreground; no text.'),
        summary='one-time, size 50+: limit residence (+5 health; anger) / spin-gyms (gold; +6 health) / fund a study (+6 percent research; -3 health)',
        events=[
            ev('Limit residence on the high terraces to a few months a year.', health=5, anger=8),
            ev('Build spin-gyms and weighted gardens up on the terraces.', gold=-12000, health=6),
            ev('Fund the doctors to study it properly before deciding anything.', techpct=6, health=-3),
        ])

trigger('NITROGEN_DEBT', 'B', CORES, 35, recurring=True, minpop=40,
        news='The %s1_civ_adjective orbital city of %s2_city is running short of nitrogen for its air.',
        text='Every hull leaks a little, through seals and airlocks and the slow seep of gas through metal, and %s2_city '
             'has grown faster than its store of nitrogen. Oxygen is easy: it can be baked out of almost any rock. '
             'Nitrogen is the scarce thing in space, the one part of good air that must be shipped in from comets and '
             'the icy moons of the outer planets. The air office says the reserve is down to its last weeks.',
        art=('The nitrogen debt', 'Inside a space station tank farm: rows of big pressure spheres, all but one with their '
             'gauge needles near empty, and a worried engineer tapping a gauge. Through a large window behind, a '
             'bulky tanker ship with frosted tanks is slowly approaching the dock, still far away.',
             'Cold steel blues and frosty whites, one warm warning lamp; anxious waiting; no text or numbers on the gauges.'),
        summary='recurring, size 40+: thin air for a season (anger) / buy a tanker (gold) / ration and wait (40%: 2 turns disorder + anger)',
        events=[
            ev('Lower the cabin pressure for a season and live in thin air.', anger=5),
            ev('Buy a full tanker of nitrogen, at whatever price is asked.', gold=-12000, rgold=-6000),
            ev('Ration the reserve and trust the next comet freighter to be on time.', add=[(4, 40)]),
            ev('The freighter is late.', followup=True, revolt=2, anger=5,
               local='The comet freighter was late. %s2_city has spent a week breathing thin, stale air behind sealed '
                     'doors, and its people have had enough.'),
        ])

trigger('SHADOW_LINE', 'B', CYLINDERS, 150, minpop=80,
        news='A quarrel over tall towers and their shadows has divided the %s1_civ_adjective habitat of %s2_city.',
        text='Inside a cylinder the sunlight comes in sideways through the long windows, so a tall tower in %s2_city throws '
             'its shadow clear across the valley floor, over the fields and homes of other people. The builders want to '
             'raise a row of towers to house the newcomers. The farmers and the old neighborhoods say the city will '
             'become a place of long shadows, and that light is the one thing a habitat must share fairly.',
        art=('The shadow line', 'Inside a giant space cylinder, with land curving up on both sides: sunlight slants in '
             'sideways from a long window strip, and a row of tall new towers casts long dark shadow stripes across the '
             'green fields and older low houses of the valley. In the foreground farmers stand in the shade, looking up '
             'at the towers.',
             'Strong raking light and long shadows, green and gold; thoughtful, slightly tense; no text.'),
        summary='one-time, cylinder city of size 80+: keep the shadow line (+5 happy) / build the towers (+6 population; -3 health, anger) / mirrored towers (gold; +4 population)',
        events=[
            ev('Hold every roof below the shadow line, as the farmers ask.', happy=5),
            ev('Build the towers. The city needs the room.', pop=6, health=-3, anger=10),
            ev('Build them with mirrored faces that throw the light onward.', gold=-15000, pop=4),
        ])

trigger('FLAWLESS_FIBER', 'B', ['BUILDING_HZ_FREEFALL_INSTITUTES'], 150, minpop=30, obsolete=[GUARD],
        news='Researchers in the %s1_civ_adjective habitat of %s2_city have drawn a flawless glass fiber in freefall.',
        text='On Earth certain glasses crystallize as they cool, and the fibers drawn from them come out cloudy and weak. '
             'In freefall, with nothing to stir the melt, they can stay perfectly clear. The freefall institutes of '
             '%s2_city have just drawn a whole kilometer of such fiber, so clean that light runs through it farther than '
             'through anything ever made on the ground. The industrial houses are already at the door with offers.',
        art=('The flawless fiber', 'A laboratory floating in weightlessness inside a space station: two researchers '
             'drift beside a slim drawing tower, one guiding a hair-thin glass fiber that glows brightly along its whole '
             'length with carried light as it winds onto a spool. Loose tools and a water droplet float nearby.',
             'Dark laboratory with the fiber as the brightest thing, cyan and white light; wonder; no text.'),
        summary='one-time, size 30+: publish (+8 percent research) / drawing towers for the institutes (+400 research on them) / sell the spools (gold)',
        events=[
            ev('Publish the method. Every laboratory will want it.', techpct=8),
            ev('Give the institutes drawing towers of their own.', bxc=[('BUILDING_HZ_FREEFALL_INSTITUTES', RESEARCH, 400)]),
            ev('Sell the first spools to the industrial houses.', gold=16000, rgold=8000),
        ])

trigger('FAR_SIDE', 'B', SPIN_HULLS, 150, minpop=70,
        news='An old rivalry between the two sides of the %s1_civ_adjective habitat of %s2_city has flared into an open '
             'quarrel.',
        text='Look up anywhere in %s2_city and you see the far side of the city arching overhead, its rooftops hanging '
             'down toward you. People there have always been the Overheads, and they call this side the same. For '
             'generations it was a joke. This year it has turned sour: a budget that paved one side and patched the '
             'other, a disputed football final, and angry slogans painted on both. The council wants us to settle it.',
        art=('The far side', 'Inside a spinning space habitat, looking straight up: the far side of the city hangs '
             'overhead upside down, its rooftops and trees pointing down. In the foreground, on this side, a crowd '
             'waves banners of one color and shakes fists upward, while tiny figures on the overhead side wave banners '
             'of another color back down at them.',
             'Playful but heated, two strong contrasting team colors (orange and teal), bold shapes; no letters on the banners.'),
        summary='one-time, size 70+: split every budget evenly (gold; +6 happy) / a match on the axis (festival) / back the richer side (gold; anger)',
        events=[
            ev('Split every budget evenly, to the last bolt.', gold=-10000, happy=6),
            ev('Let them settle it on the axis: a grand match in zero gravity.', happyturns=15),
            ev('Back the side that pays the most taxes.', gold=12000, rgold=4000, anger=10),
        ])


# ====================================================================================== EMITTERS
def ttype(t):
    return 'EVENTTRIGGER_HZ_' + t['name']


def etype(t, i):
    return 'EVENT_HZ_%s_%d' % (t['name'], i)


def art_id(t):
    return 'hz_' + t['name'].lower()


def k_news(t):
    return 'TXT_KEY_EVENTTRIGGER_HZ_' + t['name']


def k_text(t):
    return 'TXT_KEY_EVENT_TRIGGER_HZ_%s_1' % t['name']


def k_desc(t, i):
    return 'TXT_KEY_EVENT_HZ_%s_%d' % (t['name'], i)


def k_local(t, i):
    return 'TXT_KEY_NEWS_EVENT_HZ_%s_%d' % (t['name'], i)


def choices(t):
    return [(i + 1, e) for i, e in enumerate(t['events']) if not e.get('followup')]


def all_events(t):
    return [(i + 1, e) for i, e in enumerate(t['events'])]


def emit_trigger(t):
    L = []
    a = L.append
    a('\t\t<EventTriggerInfo>')
    a('\t\t\t<Type>%s</Type>' % ttype(t))
    a('\t\t\t<WorldNewsTexts>')
    a('\t\t\t\t<Text>%s</Text>' % k_news(t))
    a('\t\t\t</WorldNewsTexts>')
    a('\t\t\t<TriggerTexts>')
    a('\t\t\t\t<TriggerText>')
    a('\t\t\t\t\t<Text>%s</Text>' % k_text(t))
    a('\t\t\t\t\t<Era>NONE</Era>')
    a('\t\t\t\t</TriggerText>')
    a('\t\t\t</TriggerTexts>')
    a('\t\t\t<EventArt>Art/Event_Images/Horizons/%s.dds</EventArt>' % art_id(t))
    a('\t\t\t<iPercentGamesActive>100</iPercentGamesActive>')
    a('\t\t\t<iWeight>%d</iWeight>' % t['weight'])
    if t['minpop']:
        a('\t\t\t<iMinPopulation>%d</iMinPopulation>' % t['minpop'])
    a('\t\t\t<BuildingsRequired>')
    for b in t['buildings']:
        a('\t\t\t\t<Building>%s</Building>' % b)
    a('\t\t\t</BuildingsRequired>')
    a('\t\t\t<iNumBuildings>1</iNumBuildings>')
    a('\t\t\t<Events>')
    for i, e in choices(t):
        a('\t\t\t\t<Event>%s</Event>' % etype(t, i))
    a('\t\t\t</Events>')
    if t['obsolete']:
        a('\t\t\t<ObsoleteTechs>')
        for x in t['obsolete']:
            a('\t\t\t\t<ObsoleteTech>%s</ObsoleteTech>' % x)
        a('\t\t\t</ObsoleteTechs>')
    if t['recurring']:
        a('\t\t\t<bRecurring>1</bRecurring>')
    a('\t\t\t<bPickCity>1</bPickCity>')
    a('\t\t\t<bShowPlot>0</bShowPlot>')
    a('\t\t</EventTriggerInfo>')
    return L


def emit_event(t, i, e):
    L = []
    a = L.append
    a('\t\t<EventInfo>')
    a('\t\t\t<Type>%s</Type>' % etype(t, i))
    a('\t\t\t<Description>%s</Description>' % k_desc(t, i))
    if e.get('local'):
        a('\t\t\t<LocalInfoText>%s</LocalInfoText>' % k_local(t, i))
    a('\t\t\t<bPickCity>1</bPickCity>')
    if e.get('gold'):
        a('\t\t\t<iGold>%d</iGold>' % e['gold'])
    if e.get('rgold'):
        a('\t\t\t<iRandomGold>%d</iRandomGold>' % e['rgold'])
    if e.get('culture'):
        a('\t\t\t<iCulture>%d</iCulture>' % e['culture'])
    if e.get('techpct'):
        a('\t\t\t<iTechPercent>%d</iTechPercent>' % e['techpct'])
    if e.get('gold') or e.get('rgold'):
        a('\t\t\t<bGameSpeedScale>1</bGameSpeedScale>')
    if e.get('bxy'):
        a('\t\t\t<BuildingExtraYields>')
        for b, y, n in e['bxy']:
            a('\t\t\t\t<BuildingExtraYield>')
            a('\t\t\t\t\t<Building>%s</Building>' % b)
            a('\t\t\t\t\t<YieldType>%s</YieldType>' % y)
            a('\t\t\t\t\t<iExtraYield>%d</iExtraYield>' % n)
            a('\t\t\t\t</BuildingExtraYield>')
        a('\t\t\t</BuildingExtraYields>')
    if e.get('bxc'):
        a('\t\t\t<BuildingExtraCommerces>')
        for b, c, n in e['bxc']:
            a('\t\t\t\t<BuildingExtraCommerce>')
            a('\t\t\t\t\t<Building>%s</Building>' % b)
            a('\t\t\t\t\t<CommerceType>%s</CommerceType>' % c)
            a('\t\t\t\t\t<iExtraCommerce>%d</iExtraCommerce>' % n)
            a('\t\t\t\t</BuildingExtraCommerce>')
        a('\t\t\t</BuildingExtraCommerces>')
    if e.get('happy'):
        a('\t\t\t<iHappy>%d</iHappy>' % e['happy'])
    if e.get('health'):
        a('\t\t\t<iHealth>%d</iHealth>' % e['health'])
    if e.get('anger'):
        a('\t\t\t<iHurryAnger>%d</iHurryAnger>' % e['anger'])
    if e.get('happyturns'):
        a('\t\t\t<iHappyTurns>%d</iHappyTurns>' % e['happyturns'])
    if e.get('revolt'):
        a('\t\t\t<iRevoltTurns>%d</iRevoltTurns>' % e['revolt'])
    if e.get('pop'):
        a('\t\t\t<iPopulationChange>%d</iPopulationChange>' % e['pop'])
    if e.get('add'):
        a('\t\t\t<AdditionalEvents>')
        for j, chance in e['add']:
            a('\t\t\t\t<EventChance>')
            a('\t\t\t\t\t<Event>%s</Event>' % etype(t, j))
            a('\t\t\t\t\t<iEventChance>%d</iEventChance>' % chance)
            a('\t\t\t\t</EventChance>')
        a('\t\t\t</AdditionalEvents>')
    a('\t\t\t<Button>%s</Button>' % BUTTON)
    a('\t\t\t<iAIValue>%d</iAIValue>' % e.get('aivalue', 1))
    a('\t\t</EventInfo>')
    return L


def texts():
    out = []
    for t in TRIGGERS:
        out.append((k_news(t), t['news'], 'news', t))
        out.append((k_text(t), t['text'], 'body', t))
        for i, e in all_events(t):
            out.append((k_desc(t, i), e['desc'], 'button', t))
            if e.get('local'):
                out.append((k_local(t, i), e['local'], 'local', t))
    return out


def write(path, lines):
    d = os.path.dirname(path)
    if not os.path.isdir(d):
        os.makedirs(d)
    with open(path, 'w', encoding='ascii', newline='\n') as f:
        f.write('\n'.join(lines) + '\n')


def build():
    gen = 'Generated by HorizonsDev/staging/OE/_work/gen_oe.py'
    trig = ["<?xml version='1.0' encoding='UTF-8'?>",
            '<!-- Horizons module, batch OE (round 3 Orbitals): random event triggers of orbital megacities (census milestones, life in a spinning world). Pure XML, no Python hooks. %s -->' % gen,
            '<Civ4EventTriggerInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4EventSchema.xml">',
            '\t<EventTriggerInfos>']
    evs = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch OE (round 3 Orbitals): the choices (and chance follow-ups) of the orbital megacity event triggers. Pure XML, no Python hooks. %s -->' % gen,
           '<Civ4EventInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4EventSchema.xml">',
           '\t<EventInfos>']
    sec = None
    for t in TRIGGERS:
        if t['section'] != sec:
            sec = t['section']
            trig.append('\t\t<!-- %s -->' % SECTION_TITLES[sec])
            evs.append('\t\t<!-- %s -->' % SECTION_TITLES[sec])
        trig.extend(emit_trigger(t))
        for i, e in all_events(t):
            evs.extend(emit_event(t, i, e))
    trig += ['\t</EventTriggerInfos>', '</Civ4EventTriggerInfos>']
    evs += ['\t</EventInfos>', '</Civ4EventInfos>']
    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, eng, kind, t in texts():
        txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % eng, '\t</TEXT>']
    txt.append('</Civ4GameText>')
    art = ['id\tkind\ttitle\tsubject\tnotes']
    for t in TRIGGERS:
        title, subject, notes = t['art']
        art.append('%s\tevent\t%s\t%s\t%s Used by: %s. File: Art/Event_Images/Horizons/%s.dds (256x256).' % (
            art_id(t), title, subject, notes, ttype(t), art_id(t)))
    write(os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_OE_CIV4EventTriggerInfos.xml'), trig)
    write(os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_OE_CIV4EventInfos.xml'), evs)
    write(os.path.join(OUT, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_OE_CIV4GameText.xml'), txt)
    write(os.path.join(OUT, 'art_requests_OE.tsv'), art)


# ====================================================================================== SELF-CHECKS
PLACEHOLDER = re.compile(r'%[sdD]\d+(?::\d+)?(?:_[a-z_]+)?')
ALLOWED = {'body': {'%s2_city'}, 'news': {'%s1_civ_adjective', '%s2_city'}, 'local': {'%s1_civ_adjective', '%s2_city'},
           'button': set()}
THEME_BAN = ('alien', 'extraterrestrial', 'warp', 'faster than light', 'hyperspace', 'wormhole', 'another star', 'other stars',
             'interstellar', 'magic', 'teleport')


def words(s):
    return len(s.split())


# Megacity scale (lead's rescale, 2026-11-12): a 450-citizen orbital city carries about 490 unhappiness and 456 ill
# health, so +1..+3 is noise.  Permanent happy/health per point of the trigger's minimum size; a choice that gives both
# gives each about two thirds of the single value.  Anger bands per minimum size (a mild choice may sit at half the band).
def happy_band(minpop):
    census = {100: (6, 6), 200: (10, 10), 300: (10, 15)}
    if minpop in census:
        return census[minpop]
    return (3, 4) if minpop <= 45 else (5, 6)


def anger_band(minpop):
    return (4, 6) if minpop <= 45 else (5, 10)


def check():
    problems = []
    seen = set()
    for k, eng, kind, t in texts():
        if k in seen:
            problems.append('duplicate text key %s' % k)
        seen.add(k)
        try:
            eng.encode('ascii')
        except UnicodeEncodeError:
            problems.append('%s: non-ASCII' % k)
        for ch in '<>&"[]':
            if ch in eng:
                problems.append('%s: forbidden character %r' % (k, ch))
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
        if kind == 'body' and not (40 <= n <= 90):
            problems.append('%s: popup body has %d words (want 40-90)' % (k, n))
        if kind == 'button' and (n > 14 or not eng.endswith('.')):
            problems.append('%s: button text has %d words or no full stop' % (k, n))
        if kind in ('body', 'local') and '%s2_city' not in eng:
            problems.append('%s: %s text does not name the city' % (k, kind))
        for w in THEME_BAN:
            if re.search(r'\b%s' % re.escape(w), eng.lower()):
                problems.append('%s: theme word %r' % (k, w))
    names = set()
    for t in TRIGGERS:
        nm = t['name']
        if nm in names:
            problems.append('duplicate trigger %s' % nm)
        names.add(nm)
        if not t['minpop'] or t['minpop'] < 20:
            problems.append('%s: every OE trigger needs iMinPopulation >= 20 (megacity events)' % nm)
        if len(set(t['buildings'])) != len(t['buildings']) or not t['buildings']:
            problems.append('%s: BuildingsRequired empty or with duplicates' % nm)
        title, subject, notes = t['art']
        if words(subject) < 30 or 'no text' not in (subject + ' ' + notes).lower() and 'no letters' not in (subject + ' ' + notes).lower():
            problems.append('%s: picture brief too short or does not say no text' % nm)
        for x in (title, subject, notes):
            if '\t' in x or '\n' in x:
                problems.append('%s: tab or newline in the art brief' % nm)
        ch = choices(t)
        if not (2 <= len(ch) <= 3):
            problems.append('%s: %d choices' % (nm, len(ch)))
        free = False
        has_techpct = False
        for i, e in ch:
            cost = (e.get('gold') or 0) + min(0, e.get('rgold') or 0)
            if cost >= 0 and not e.get('techpct') and not e.get('culture') and (e.get('pop') or 0) >= 0:
                free = True
            if e.get('techpct'):
                has_techpct = True
                if e['techpct'] > 10:
                    problems.append('%s_%d: iTechPercent above 10' % (nm, i))
            if t['weight'] == -1:
                bad = (e.get('gold') or 0) < 0 or e.get('techpct') or e.get('pop', 0) < 0 or e.get('anger') \
                    or e.get('revolt') or e.get('add') or (e.get('happy') or 0) < 0 or (e.get('health') or 0) < 0
                if bad:
                    problems.append('%s_%d: milestone choice with a cost or a condition' % (nm, i))
        if has_techpct and GUARD not in t['obsolete']:
            problems.append('%s: iTechPercent without the Kardashev overflow guard %s' % (nm, GUARD))
        if t['obsolete'] and not has_techpct:
            problems.append('%s: ObsoleteTechs without an iTechPercent choice (unexpected)' % nm)
        if not free:
            problems.append('%s: no choice that is free of gold, tech, culture and population conditions' % nm)
        idx = dict(all_events(t))
        for i, e in all_events(t):
            if e.get('rgold') and not e.get('gold'):
                problems.append('%s_%d: iRandomGold without iGold does nothing' % (nm, i))
            if e.get('gold') and e.get('rgold') and (e['gold'] > 0) != (e['rgold'] > 0):
                problems.append('%s_%d: iGold and iRandomGold have different signs' % (nm, i))
            for b, _, _ in (e.get('bxc') or []) + (e.get('bxy') or []):
                if t['buildings'] != [b]:
                    problems.append('%s_%d: building bonus on %s but the trigger does not require exactly that building' % (nm, i, b))
            for j, chance in e.get('add') or []:
                if j not in idx or not idx[j].get('followup'):
                    problems.append('%s_%d: follow-up %d missing' % (nm, i, j))
                if not (0 < chance < 100):
                    problems.append('%s_%d: follow-up chance %d' % (nm, i, chance))
            if e.get('followup'):
                if not e.get('local'):
                    problems.append('%s_%d: follow-up without LocalInfoText' % (nm, i))
                if (e.get('gold') or 0) < 0 or e.get('techpct') or e.get('culture') or (e.get('pop') or 0) < 0:
                    problems.append('%s_%d: follow-up could be unavailable when rolled' % (nm, i))
                if e.get('add'):
                    problems.append('%s_%d: follow-up with its own follow-ups (keep chains one level deep)' % (nm, i))
                if not any(j == i for _, x in ch for j, _ in (x.get('add') or [])):
                    problems.append('%s_%d: follow-up not reached by any choice' % (nm, i))
            elif e.get('local'):
                problems.append('%s_%d: LocalInfoText on a button choice' % (nm, i))
            lo, hi = happy_band(t['minpop'])
            for k in ('happy', 'health'):
                v = e.get(k) or 0
                if v > 0 and not (lo <= v <= hi):
                    problems.append('%s_%d: %s %d outside the megacity band %d-%d for size %d' % (nm, i, k, v, lo, hi, t['minpop']))
                if v < 0 and v > -3:
                    problems.append('%s_%d: %s %d is noise at megacity scale (use -3 or less)' % (nm, i, k, v))
            alo, ahi = anger_band(t['minpop'])
            if e.get('anger') and not (alo <= e['anger'] <= ahi):
                problems.append('%s_%d: anger %d outside %d-%d for size %d' % (nm, i, e['anger'], alo, ahi, t['minpop']))
            if not e.get('followup') and e.get('happyturns') and (e.get('gold') or 0) < 0 and not (
                    e.get('culture') or e.get('happy') or e.get('health') or e.get('pop') or e.get('bxc') or e.get('bxy')):
                problems.append('%s_%d: a gold-costing choice whose only reward is iHappyTurns' % (nm, i))
            if e.get('pop', 0) < 0 and (t['minpop'] or 0) < 2 - e['pop']:
                problems.append('%s_%d: population loss without a matching iMinPopulation' % (nm, i))
            if t['recurring']:
                for perm in ('happy', 'health', 'bxc', 'bxy'):
                    if e.get(perm):
                        problems.append('%s_%d: permanent effect <%s> on a recurring trigger' % (nm, i, perm))
        if t['weight'] == -1 and t['recurring']:
            problems.append('%s: -1 weight and recurring' % nm)
        if t['weight'] == 0 or t['weight'] < -1:
            problems.append('%s: weight %d' % (nm, t['weight']))
    return problems


def table():
    rows = ['| Trigger (EVENTTRIGGER_HZ_...) | Gate (BuildingsRequired, any of) | Size | iWeight | Recurring | Choices: effects |',
            '|---|---|---|---|---|---|']
    for t in TRIGGERS:
        if t['buildings'] == CORES:
            gate = 'colony core (cislunar or deep space)'
        elif t['buildings'] == SPIN_HULLS:
            gate = 'any spin hull (6 OH hulls, 2 O\'Neill, McKendree, Bishop Ring)'
        elif t['buildings'] == CYLINDERS:
            gate = 'a big cylinder (HZ Cylinder Archipelago, 2 O\'Neill, McKendree)'
        else:
            gate = ', '.join(b.replace('BUILDING_', '') for b in t['buildings'])
        if t['obsolete']:
            gate += '; obsolete at ' + '/'.join(x[5:] for x in t['obsolete'])
        nf = len(t['events']) - len(choices(t))
        rows.append('| %s | %s | %d+ | %d | %s | %d%s: %s |' % (t['name'], gate, t['minpop'], t['weight'],
                                                             'yes' if t['recurring'] else 'no', len(choices(t)),
                                                             (' (+%d follow-up)' % nf) if nf else '', t['summary']))
    return '\n'.join(rows)


if __name__ == '__main__':
    probs = check()
    build()
    ne = sum(len(t['events']) for t in TRIGGERS)
    nf = sum(1 for t in TRIGGERS for e in t['events'] if e.get('followup'))
    print('triggers %d (A %d, B %d); events %d (choices %d, follow-ups %d); text keys %d; art rows %d' % (
        len(TRIGGERS), sum(1 for t in TRIGGERS if t['section'] == 'A'), sum(1 for t in TRIGGERS if t['section'] == 'B'),
        ne, ne - nf, nf, len(texts()), len(TRIGGERS)))
    bw = [words(t['text']) for t in TRIGGERS]
    print('popup body words: min %d max %d mean %.0f' % (min(bw), max(bw), sum(bw) / float(len(bw))))
    print('weights: recurring sum %d, one-time sum %d' % (sum(t['weight'] for t in TRIGGERS if t['recurring']),
                                                          sum(t['weight'] for t in TRIGGERS if not t['recurring'] and t['weight'] > 0)))
    if '--table' in sys.argv:
        print(table())
    if probs:
        print('SELF-CHECK PROBLEMS: %d' % len(probs))
        for p in probs:
            print('  - ' + p)
        sys.exit(1)
    print('self-check OK')
