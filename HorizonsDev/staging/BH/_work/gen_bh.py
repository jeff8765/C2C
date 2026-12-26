# -*- coding: ascii -*-
"""Generator for Horizons batch BH "Commons" (round 9 "Firmament"): daily life in orbital cities - medicine, food
culture, schools, sport, leisure, baths, gardens, hostels, funerals.  33 slot buildings, 5 of them National Wonders.

    python gen_bh.py

ONE table (the data section below) holds every name, number, text and source of the batch. It writes:
  Modules\\Horizons\\Horizons_BH_CIV4BuildingInfos.xml
  XML\\GameText\\Modules\\Horizons\\Horizons_BH_CIV4GameText.xml
  art_BH.tsv, notes_BH.md
Edit here and re-run; never hand-edit the generated files.

Costs: the mod's cost table (content\\r8\\cost_levels_r8.tsv, rule_REG / rule_NW) at the technology's cost_col from
content\\r9\\SLOTS_R9.tsv, read through content\\r9\\tools_wip\\hz_r9.py (read-only).
Shape: ROUND9_GUIDE 5 and batch DS (round 8): ordinary 1/1/1/1, iConquestProb 66, iAsset 4; National Wonders
iMaxPlayerInstances 1, ratings 1/0/0/1, bNeverCapture 1, iAsset 10, MovieDefineTag; iHurryCostModifier 10000.
Property sources: PROPERTYSOURCE_CONSTANT blocks as batch OH.
"""
import io, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
BH = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(BH))
sys.path.insert(0, os.path.join(HZ, 'content', 'r9', 'tools_wip'))
import hz_r9  # noqa: E402  (read-only tables)

SLOTS = hz_r9.load_slots()
COSTS = hz_r9.load_cost_levels()
ORBITAL = ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_SOLAR_SYSTEM']

DOC, ATH, SCI = 'SPECIALIST_DOCTOR', 'SPECIALIST_HZ_ATHLETE', 'SPECIALIST_SCIENTIST'
DIS, CRI, EDU, TOU, AIR, WAT = ('PROPERTY_DISEASE', 'PROPERTY_CRIME', 'PROPERTY_EDUCATION', 'PROPERTY_TOURISM',
                                'PROPERTY_AIR_POLLUTION', 'PROPERTY_WATER_POLLUTION')

# ====================================================================================== THE TABLE
# key = Type without BUILDING_HZ_; kind REG / NW; real = True for a text built on real history (pedia 90-160 words),
# False for an extrapolation (60-110 words).
# effects: happy, health (flat); happy_pct, health_pct (percent of population, guide 5: two buildings each);
#          food, prod (flat yields); com = [gold, research, culture, espionage]; cmod = (index, percent) one commerce
#          modifier; spec = {specialist: slots}; props = [(property, per turn)]; req = in-city buildings (own keys or
#          live Types).
SPEC = []


def B(**k):
    k.setdefault('kind', 'REG')
    SPEC.append(k)


# ---------------------------------------------------------------------------------------------------- Nanotech
B(key='RING_PLAYING_FIELDS', name='Ring Playing Fields', tech='TECH_NANOTECH_LIFESTYLE', real=False,
  adv='ADVISOR_CULTURE', flav=[('CULTURE', 4), ('GROWTH', 3)],
  happy=3, com=[0, 0, 10, 0], spec={ATH: 1}, props=[(CRI, -10)],
  pedia="On the floor of a spinning habitat a ball does not fly straight. The floor moves under it, so a long throw "
        "curves sideways, a high kick lands short or long depending on the direction it was struck, and every child "
        "learns the habitat's own geometry before learning any rules. The playing fields are open lawns and courts "
        "laid along the ring where the spin gives full weight, with nets at the edges to catch what the Coriolis "
        "effect carries off. Games brought from Earth change within a generation; the ones invented here make no "
        "sense anywhere else.",
  strategy="Happiness, a little culture, a slot for an Athlete and less crime: everyday sport for a young habitat. "
           "The Habitat Athletics Federation needs one.",
  src="Physics of rotating reference frames (Coriolis deflection); extrapolation. No historical claim.",
  icon='A green playing field curving upward at both ends like the inside of a wheel, a ball in flight drawn with a '
       'curved dotted path. Fresh green, white lines, steel ring frame.')

B(key='SPIN_BATHHOUSE', name='Spin Bathhouse', tech='TECH_ADVANCED_ENVIRONMENTAL_SYSTEMS', real=True,
  adv='ADVISOR_GROWTH', flav=[('GROWTH', 5)],
  happy=1, health=1, health_pct=2, props=[(DIS, -15)],
  pedia="Washing is one of the small things space takes away. Skylab, launched in 1973, carried the first shower in "
        "orbit: a collapsible cloth cylinder, a hand-held spray and a vacuum hose to suck the floating water back "
        "up, and its crews used it about once a week. Crews of the International Space Station make do with wet "
        "cloths and shampoo that needs no rinsing. In a habitat with spin gravity and a closed water loop, water "
        "falls again and can be cleaned and used again, and the bathhouse returns as what it was in Rome and in "
        "Japan: a public room where neighbours meet, warm water is a pleasure rather than a ration, and the skin "
        "infections that spread easily in recycled air are kept down.",
  strategy="Health, and more health as the city grows (2 percent of its population), with less disease. Build it "
           "early in a habitat that means to grow; the Public Health Directorate needs one.",
  src="Skylab shower (1973, used about weekly by the crews): NASA, Skylab experience bulletins and NASA History Office "
      "'Living and Working in Space: A History of Skylab' (SP-4208), ch. on habitability. ISS no-rinse hygiene: NASA "
      "'Personal hygiene' pages for ISS crews. Roman thermae and Japanese sento: general history.",
  icon='A round pool of steaming water under a vaulted ceiling with a band of windows showing stars; tiled steps. '
       'Turquoise water, warm terracotta tiles.')

B(key='COMMONS_KITCHEN', name='Commons Kitchen', tech='TECH_AUGMENTED_CONSUMABLES', real=True,
  adv='ADVISOR_GROWTH', flav=[('GROWTH', 5)],
  food=10, happy=1, happy_pct=2, com=[5, 0, 0, 0],
  pedia="On 10 August 2015 three crew members of the International Space Station ate the first lettuce grown there, "
        "red romaine raised under pink light in a small chamber called Veggie; until then everything eaten in orbit "
        "had come up in packets. Engineered crops and cultured foods let a habitat do far better than packets, but "
        "the scarce thing in a hull is not food but room to cook it and time to eat together. The commons kitchen is "
        "the answer of the early habitats: one great hall with ranges, ovens and long tables on every deck, where "
        "meals are cooked in shifts and eaten in company. Visitors from planets find it noisy; settlers say that a "
        "hull which eats together does not fall apart.",
  strategy="A little food, a little gold and happiness that grows with the city (2 percent of its population). The "
           "Academy of Orbital Cookery needs one.",
  src="Veggie red romaine lettuce eaten by the ISS crew on 10 August 2015 (Expedition 44): NASA news release "
      "'Meals Ready to Eat: Expedition 44 Crew Members Sample Leafy Greens Grown on Space Station', 10 Aug 2015.",
  icon='A long communal table under hanging lamps, steaming pots on a range at the back, many plates. Warm amber '
       'light, copper pots, curved hull wall.')

B(key='ARRIVALS_HOSTEL', name='Arrivals Hostel', tech='TECH_LUNAR_TOURISM', real=True,
  adv='ADVISOR_GROWTH', flav=[('GROWTH', 4), ('GOLD', 2)],
  happy=2, health=1, com=[10, 0, 0, 0], props=[(TOU, 5), (CRI, -10)],
  pedia="Roughly half of all people who go to space are sick for their first days there: the inner ear reports "
        "motion the eyes do not see, and nausea, headache and confusion follow until the brain adjusts. The first "
        "known case was Gherman Titov, the second person to orbit the Earth, who was sick during his day in space "
        "on Vostok 2 in August 1961 and kept it from the ground until he had landed. A habitat that takes in tourists "
        "and settlers from Earth must expect every new arrival to be helpless for a while. The arrivals hostel is "
        "where they spend it: quiet rooms near the hub, handholds everywhere, staff who teach how to move, sleep, "
        "eat and use the airlocks, and a first window on the curving landscape the newcomers have come to live in.",
  strategy="Happiness, a little health and gold, some tourism and less crime: newcomers settle in faster. Most "
           "useful in a city that grows by immigration.",
  src="Space adaptation syndrome affecting about half of space travellers (Wikipedia 'Space adaptation syndrome': "
      "about 50 percent; NASA NTRS 20040089364: nearly 70 percent - 'roughly half' kept as the lower figure); Gherman "
      "Titov, Vostok 2, 6-7 August 1961, first to suffer space sickness, hid it from mission control until he "
      "landed (Wikipedia 'Gherman Titov'; Moscow Times obituary 2000). Review r9: the Jake Garn passage (a living "
      "person, named for his illness and a joke unit) was dropped.",
  icon='A small bunk room with padded walls and handholds, a round window showing a curving green habitat floor; a '
       'folded welcome blanket. Soft blue and cream.')

B(key='RECONDITIONING_GYMNASIUM', name='Reconditioning Gymnasium', tech='TECH_RAPID_RECUPERATION', real=True,
  adv='ADVISOR_GROWTH', flav=[('GROWTH', 4), ('PRODUCTION', 2)],
  happy=1, health=2, spec={DOC: 1, ATH: 1},
  pedia="Weightlessness takes the body apart quietly. Without load, muscles waste and the heart and blood vessels "
        "forget how to work against gravity, so crews of the International Space Station exercise about two hours "
        "a day on a treadmill, a cycle and a resistance machine, and still come home needing help to walk. NASA "
        "puts returning long-duration crews through some 45 days of reconditioning with its strength and "
        "conditioning staff. In a habitat people pass between the weightless axis, where much of the work is, and "
        "the spinning rim, where they live, and every passage strains the body a little. The gymnasium is where "
        "doctors and trainers keep them able to make it: weights, pools, balance rigs and a ward for those back "
        "from long tours in free fall.",
  strategy="Health, happiness and slots for a Doctor and an Athlete. Good in any city whose people work at the "
           "axis; the College of Habitat Physicians needs one.",
  src="ISS exercise about two hours a day (ARED, treadmill, cycle ergometer) and the 45-day post-flight "
      "reconditioning programme of NASA's Astronaut Strength, Conditioning and Rehabilitation group: NASA HRP and "
      "ASCR pages ('Exercising in Space', 'Reconditioning').",
  icon='A gym ring with weight machines bolted to a curving floor, a figure on a treadmill held down by bungee '
       'straps, a nurse with a tablet. Steel grey and orange.')

B(key='ELDERS_HALL', name="Elders' Hall", tech='TECH_ANTI_AGING_MEDICINE', real=True,
  adv='ADVISOR_CULTURE', flav=[('CULTURE', 3), ('GROWTH', 3)],
  happy=2, health=1, com=[0, 0, 10, 0], props=[(EDU, 10)],
  pedia="Weightlessness looks in many ways like ageing sped up: bone thins, muscle wastes, balance and sleep falter. "
        "In October 1998 John Glenn, who in 1962 had been the first American to orbit the Earth, flew again on the "
        "shuttle Discovery at the age of 77, partly as the subject of experiments comparing the two. Once medicine "
        "slows ageing, the hardest part of a long life is not the body but loneliness. In Okinawa, whose people are "
        "among the longest-lived on Earth, friends have long formed a moai, a group that meets for life and helps "
        "its members through every trouble. The elders' hall gives a habitat's long-lived the same: rooms to meet, "
        "teach, play and argue, and a place in the city's life for people who remember its founding.",
  strategy="Happiness, a little health, culture and education: the long-lived teach the young. Build it when the city "
           "needs contentment more than medicine.",
  src="John Glenn on STS-95 (Discovery, 29 Oct - 7 Nov 1998), aged 77, subject of ageing-related experiments; "
      "Friendship 7 orbital flight 20 Feb 1962: NASA mission pages STS-95 and Mercury-Atlas 6. Okinawan moai: "
      "Willcox, Willcox and Suzuki, The Okinawa Program (2001), and the Okinawa Centenarian Study.",
  icon='Old people round a low table playing a board game and talking, a child listening, a round window full of '
       'stars. Warm wood and soft amber.')

B(key='ALLOTMENT_TERRACES', name='Allotment Terraces', tech='TECH_VERTICAL_FARMING', real=True,
  adv='ADVISOR_GROWTH', flav=[('GROWTH', 6)],
  food=15, happy=2, health=1,
  pedia="In Britain the Small Holdings and Allotments Act of 1908 obliged councils to provide plots where "
        "townspeople could grow their own food, and in both world wars the allotments helped to feed the cities. A "
        "habitat repeats that history in miniature. Its great farms are machine-tended stacks that grow more on a "
        "square metre than any field, but people still want soil under their fingernails and food they raised "
        "themselves. The allotment terraces are steps of small rented plots climbing the end walls of the hull, "
        "where the weight is lower and the light falls slantwise; each has a shed, a water tap on a meter and a "
        "waiting list. Their beans hardly count in the city's food budget; the gardeners count for a great deal in "
        "its peace.",
  strategy="A little food, happiness and health. Cheap contentment for a young habitat.",
  src="Small Holdings and Allotments Act 1908 (UK Parliament, 8 Edw. 7 c. 36); wartime allotments ('Dig for "
      "Victory', 1939-1945; the 1914-1918 expansion): UK National Archives and Wikipedia 'Allotment (gardening)'.",
  icon='Stepped terraces of small vegetable plots with tiny sheds climbing a curved end wall of a habitat; a gardener '
       'with a watering can. Leaf green, brown soil, white light.')

B(key='FLOWER_MARKET', name='Flower Market', tech='TECH_ACCELERATED_GERMINATION', real=True,
  adv='ADVISOR_ECONOMY', flav=[('GOLD', 4), ('CULTURE', 3)],
  happy=2, com=[15, 0, 10, 0], props=[(TOU, 5)],
  pedia="In January 2016 an astronaut on the International Space Station nursed a crop of zinnias in the Veggie "
        "chamber through an outbreak of mould and brought them into flower, a sign that plants more fickle than "
        "lettuce could be raised in orbit. Once seeds can be brought to bloom in weeks rather than months, a "
        "habitat has flowers in every season it chooses to have. The flower market is a covered street of growers' "
        "stalls under the mirrors, busiest before festivals and funerals. Flowers feed no one; that is the point of "
        "them, and in a city where every gram was once counted, buying a bunch for no reason is the plainest sign "
        "that the counting has stopped.",
  strategy="Happiness, gold and culture, and a little tourism. A pleasant building for a city with food enough.",
  src="Zinnias of the Veggie experiment, mould outbreak December 2015, flowering January 2016 aboard the ISS: NASA "
      "feature 'Space Station Flower Blooms', 2016, and NASA Veggie project pages.",
  icon='Market stalls overflowing with bright flowers in buckets under a curving glass roof. Many vivid colours on '
       'soft grey.')

B(key='TUTORIAL_HALL', name='Tutorial Hall', tech='TECH_SMART_DRUGS', real=True,
  adv='ADVISOR_SCIENCE', flav=[('SCIENCE', 5)],
  happy=1, com=[0, 15, 0, 0], props=[(EDU, 20)],
  pedia="In 2008 the journal Nature asked its readers whether they took drugs to sharpen their minds; of about 1,400 "
        "who answered, one in five said they had, for concentration or memory rather than illness. The drugs of the "
        "smart-drug era are safer and better understood, and what they give is not genius but stamina for learning. "
        "A habitat cannot spare anyone who does not understand the machines that keep it alive, so it teaches as "
        "Oxford and Cambridge have long taught: a tutor and one to three students, a weekly essay, an hour of "
        "argument. The tutorial hall is a corridor of small rooms on every deck where anyone can book a tutor, at "
        "any age, in any subject the city needs.",
  strategy="Education, research and a little happiness: build it early, so that the city learns the trades it "
           "needs.",
  src="Maher, 'Poll results: look who's doping', Nature 452, 674-675 (10 April 2008): about 1,400 respondents, one in "
      "five had used methylphenidate, modafinil or beta blockers for non-medical reasons. Oxford tutorials and "
      "Cambridge supervisions: University of Oxford, 'Tutorials' (ox.ac.uk).",
  icon='A small study room: a tutor and two students at a table with open books and a glowing tablet, a round window '
       'on a curving habitat. Warm lamplight, deep blue.')

B(key='QUIET_SLEEP_QUARTERS', name='Quiet Sleep Quarters', tech='TECH_HZ_CARBON_CAPTURE', real=True,
  adv='ADVISOR_GROWTH', flav=[('GROWTH', 5)],
  happy=2, health=2, props=[(AIR, -15)],
  pedia="In free fall warm air does not rise, so the carbon dioxide a sleeper breathes out gathers around the head "
        "unless a fan moves it away. Crews of the International Space Station sleep in small private cabins with "
        "their own ventilation, and studies of the station's air have linked even modestly raised carbon dioxide "
        "to headaches and poor sleep. A habitat's scrubbers capture the gas from its whole air supply and turn it "
        "back into oxygen and plant food, but sleep is where air matters most. The sleep quarters are dark, cool, "
        "quiet cabins on the low-spin decks, with a steady draught over every pillow, curtains that keep out the "
        "mirror light and a timetable that guards the city's night.",
  strategy="Health, happiness and cleaner air. A good building for a crowded city.",
  src="No convection in microgravity; ISS crew quarters with dedicated ventilation; CO2-related headaches: NASA "
      "technical reports on ISS crew quarters and the study by Law et al., 'Relationship between carbon dioxide "
      "levels and reported headaches on the International Space Station', J. Occup. Environ. Med. 56 (2014).",
  icon='A row of small padded sleeping cabins with curtains half drawn, one sleeping figure in a bag, a tiny fan '
       'grille glowing. Deep night blue and soft grey.')

B(key='COLLEGE_OF_HABITAT_PHYSICIANS', name='College of Habitat Physicians', kind='NW', tech='TECH_HZ_NANOMEDICINE',
  real=True, adv='ADVISOR_GROWTH', flav=[('GROWTH', 7), ('SCIENCE', 3)],
  health=4, com=[0, 20, 0, 0], spec={DOC: 4}, props=[(EDU, 30), (DIS, -30)], req=['RECONDITIONING_GYMNASIUM'],
  pedia="In 1518 Thomas Linacre and a few fellow doctors obtained a royal charter from Henry VIII for the College of "
        "Physicians of London, which was to examine and license those who practised medicine in and around the "
        "city. Every profession that holds lives in its hands has needed such a body since. Medicine in a habitat "
        "is an art of its own - radiation injury, bone and muscle loss, infections carried by shared air, and "
        "treatments delivered by nanomachines that only specialists understand - and the college of habitat "
        "physicians sets its examinations, publishes the standards every hull's clinics follow and trains doctors "
        "who will spend their careers in orbit. Its diploma is honoured on every deck of the nation.",
  strategy="A National Wonder: health, research, education, four Doctor slots and less disease in its city. Needs a "
           "Reconditioning Gymnasium.",
  src="Royal College of Physicians of London, founded by royal charter of Henry VIII on 23 September 1518 at the "
      "petition of Thomas Linacre and others: Royal College of Physicians, 'History of the RCP' (rcp.ac.uk).",
  icon='A heraldic shield with a serpent staff in front of a ring habitat. Deep red, gold and steel.',
  splash='A colonnaded hall inside a spinning habitat, the floor curving up behind; graduating doctors in pale gowns '
         'receive diplomas under a great window full of stars. Marble white, deep red banners, starlight.')

B(key='HABITAT_DAYLIGHT_OFFICE', name='Habitat Daylight Office', tech='TECH_HZ_SOLAR_GEOENGINEERING', real=True,
  adv='ADVISOR_GROWTH', flav=[('GROWTH', 4), ('CULTURE', 2)],
  happy=2, health=2, com=[0, 0, 5, 0],
  pedia="Low Earth orbit has sixteen sunrises a day, and body clocks cannot follow it. From August 2016 the "
        "International Space Station began replacing its fluorescent lamps with LED panels whose brightness and "
        "colour could be changed through the day, bluer to wake the crew and warmer before sleep. A habitat goes "
        "further: with the arts of shading and mirroring sunlight first worked out for planets, it controls its own "
        "sky, and its mirrors decide when dawn comes and how long the evening lasts. The daylight office is the "
        "public body that sets the habitat's day - the hour the mirrors open, the colour of noon, the slow dimming "
        "of evening - and weighs the complaints of night workers, gardeners and "
        "the old. Few offices are argued about more.",
  strategy="Happiness, health and a little culture: a city that keeps a good day sleeps better.",
  src="ISS Solid-State Lighting Assemblies replacing fluorescent General Luminaire Assemblies from August 2016, "
      "tunable for circadian effect: NASA NTRS 20160005080 and 20160006727; Space.com 'Space Station Shut-Eye: New "
      "LED Lights May Help Astronauts Sleep Better' (2017). About 16 orbits (sunrises) a day: NASA ISS facts.",
  icon='A clock face whose numerals are tiny suns and moons, set in front of a tilted mirror reflecting a dawn '
       'glow. Gold, rose and twilight blue.')

B(key='HEARING_CLINIC', name='Hearing Clinic', tech='TECH_REGENERATIVE_MEDICINE', real=True,
  adv='ADVISOR_GROWTH', flav=[('GROWTH', 4), ('PRODUCTION', 2)],
  happy=1, health=2, prod=8,
  pedia="A habitat is never quiet. Fans, pumps and scrubbers run day and night, and crews of the International Space "
        "Station are told to wear hearing protection when they exercise and in the loudest modules, because steady "
        "noise wears away the hair cells of the inner ear, which in people never grow back. Birds are luckier: in "
        "1988 two teams reported in Science that chicks and quail regrow those cells after damage by loud noise. "
        "Regenerative medicine gives people the same gift. The hearing clinic tests every worker from the machine "
        "decks, regrows what the noise has destroyed, and keeps the city's plant crews, fitters and musicians at "
        "work long after their ears would once have failed.",
  strategy="Health, happiness and production: the workers of the loud machine decks keep their hearing and their "
           "jobs. Best in an industrial city.",
  src="ISS hearing protection required at 24-hour exposures of 67 dBA or more and recommended during treadmill "
      "exercise and in the Service Module (NASA NTRS 20100039608, 'International Space Station Acoustics - A Status "
      "Report'); J. T. Corwin and D. A. Cotanche, 'Regeneration of sensory hair cells after acoustic trauma', "
      "Science 240 (1988) 1772-1774 (chicks), and B. M. Ryals and E. W. Rubel, Science 240 (1988) 1774-1776 "
      "(adult quail). Review r9: replaces the Bone Density Clinic, which repeated this batch's own Reconditioning "
      "Gymnasium (axis workers' bodies) and the live Low-Gravity Convalescence Ward and Pressurized Trauma Ring.",
  icon='A cut-away drawing of the spiral inner ear glowing as tiny new hair cells grow along it, a pair of '
       'headphones beside it. Teal, ivory and soft gold.')

B(key='HABITAT_ATHLETICS_FEDERATION', name='Habitat Athletics Federation', kind='NW', tech='TECH_BATTLEFIELD_SPORTS',
  real=True, adv='ADVISOR_CULTURE', flav=[('CULTURE', 7), ('GOLD', 3)],
  happy=6, com=[20, 0, 40, 0], spec={ATH: 4}, props=[(TOU, 20), (CRI, -15)], req=['RING_PLAYING_FIELDS'],
  pedia="Sport becomes a nation's business when somebody keeps the rules and the records. Pierre de Coubertin "
        "founded the International Olympic Committee in Paris in 1894, and in 1905 the Federation Aeronautique "
        "Internationale was founded there too to keep the records of flight; it still certifies the records of "
        "spaceflight and has long counted an altitude of 100 kilometres as the edge of space. Games played in spin "
        "and in free fall need a body of their own: on a spinning floor a record depends on the radius of the hull "
        "and the direction of the run, and in free fall there is no up to measure a jump by. The federation writes "
        "the rules, standardises the courts, keeps the records of every hull and sends its teams to the games of "
        "the worlds.",
  strategy="A National Wonder: much happiness, culture and gold, tourism, four Athlete slots and less crime in its "
           "city. Needs Ring Playing Fields.",
  src="IOC founded at the Sorbonne congress, Paris, 23 June 1894 (olympics.com 'Pierre de Coubertin'); FAI founded "
      "in Paris on 14 October 1905, keeps astronautics records and uses the 100 km (Karman) line (fai.org 'About "
      "FAI', 'The 100 km boundary for astronautics').",
  icon='A laurel wreath around a small spinning ring habitat, a stylised running figure inside it. Gold on deep '
       'blue.',
  splash='A great stadium inside a habitat cylinder: tracks and fields wrapping round the inner surface, crowds on '
         'every side and overhead, athletes leaping in the weightless middle. Bright greens, banners in many '
         'colours, white sunline along the axis.')

B(key='CHILDRENS_FARM', name="Children's Farm", tech='TECH_CYBERIMMUNOLOGY', real=True,
  adv='ADVISOR_GROWTH', flav=[('GROWTH', 5)],
  happy=2, health=2, com=[0, 0, 5, 0], props=[(DIS, -15)],
  pedia="An immune system learns from what it meets. In 2016 researchers compared Amish children in Indiana, raised "
        "on traditional family farms among animals, with Hutterite children in South Dakota, whose farms are "
        "industrial: asthma was about four times rarer among the Amish, and the dust of their homes was found to "
        "train the immune systems of mice. A habitat is cleaner than any farm, and its children risk growing up with "
        "immune systems that have had nothing to practise on. The cyberimmunology of the age can correct an immune "
        "system gone wrong, but the city prefers to prevent it: the children's farm is where its young spend their "
        "days among goats, hens, rabbits, mud and hay.",
  strategy="Health, happiness, a little culture and less disease: a habitat's children grow up healthier. Build it "
           "once families settle in the city.",
  src="Stein et al., 'Innate Immunity and Asthma Risk in Amish and Hutterite Farm Children', New England Journal of "
      "Medicine 375, 411-421 (4 August 2016): asthma 5.2 percent among Amish against 21.3 percent among Hutterite "
      "children; house dust protective in mice.",
  icon='Children feeding goats and hens in a straw-floored pen on a curving habitat deck, a rabbit in front. Straw '
       'yellow, green, warm light.')

# ---------------------------------------------------------------------------------------------------- Transhuman
B(key='SECOND_CAREER_COLLEGE', name='Second Career College', tech='TECH_TRANSHUMAN_LIFESTYLE', real=True,
  adv='ADVISOR_SCIENCE', flav=[('SCIENCE', 5), ('GROWTH', 2)],
  happy=1, com=[10, 20, 0, 0], cmod=(1, 3), props=[(EDU, 20)],
  pedia="The first folk high school opened at Rodding in Denmark in 1844, inspired by the pastor and poet N. F. S. "
        "Grundtvig: a school for adults, without examinations, meant to make farmers and workers into citizens. "
        "When medicine lets people live a century and more in good health, no one keeps one trade for a lifetime, "
        "and schooling has to come back again and again. The second career college is the habitat's school for "
        "grown-ups - welders retraining as ecologists, doctors becoming pilots, pensioners learning to sing - with "
        "terms that begin every month and no age limit. It keeps the city's skills in step with its needs and its "
        "oldest citizens curious.",
  strategy="Research, gold, education and 3 percent more research. The Open University of the Hulls needs one.",
  src="Rodding folk high school (Rodding Hojskole), opened 7 November 1844, after the ideas of N. F. S. Grundtvig: "
      "Danish Folk High Schools association (danishfolkhighschools.com, 'History') and Encyclopaedia Britannica "
      "'folk high school'.",
  icon='Adults of many ages at desks in a bright classroom with a curved window on space, one older student raising '
       'a hand. Warm wood, sky blue.')

B(key='COMMON_BAKEHOUSE', name='Common Bakehouse', tech='TECH_ARTIFICIAL_PHOTOSYNTHESIS', real=True,
  adv='ADVISOR_GROWTH', flav=[('GROWTH', 6)],
  food=15, happy=2, com=[10, 0, 0, 0],
  pedia="In September 2021 chemists of the Tianjin Institute of Industrial Biotechnology reported in Science that "
        "they had made starch from carbon dioxide, hydrogen and electricity in a chain of reactions without any "
        "plant, several times faster than a field of maize makes it. A habitat with power to spare can make its own "
        "flour. In the villages of medieval Europe, and in some towns of North Africa still, families brought their "
        "dough to a shared oven; a hull, where every open flame is a hazard, brings the custom back. The common "
        "bakehouse runs its ovens day and night, bakes the neighbourhood's bread and holiday cakes in turn, and is "
        "the warmest and best-smelling place on the deck.",
  strategy="Food, happiness and a little gold: worth building as soon as the city's growth slows.",
  src="Cai et al., 'Cell-free chemoenzymatic starch synthesis from carbon dioxide', Science 373 (24 Sept 2021), "
      "Tianjin Institute of Industrial Biotechnology, CAS (reported rate about 8.5 times that of maize). Communal "
      "village ovens (four banal) of medieval Europe and the neighbourhood ovens (ferran) of Moroccan towns: "
      "general history.",
  icon='A wide brick-lined oven mouth glowing, round loaves on a long wooden peel in front. Golden crust brown, '
       'ember orange.')

B(key='FREEBORN_PRIMARY_SCHOOL', name='Freeborn Primary School', tech='TECH_HOMO_SUPERIOR', real=True,
  adv='ADVISOR_SCIENCE', flav=[('SCIENCE', 4), ('GROWTH', 3)],
  happy=1, health=1, com=[0, 15, 5, 0], props=[(EDU, 25)],
  pedia="Christa McAuliffe, a schoolteacher from New Hampshire, was chosen in 1985 to teach lessons from orbit and "
        "died with her crewmates when Challenger broke apart on 28 January 1986; some of the lessons she had "
        "planned were finally recorded aboard the International Space Station in 2018. Teaching from space has "
        "since become ordinary; teaching children born there is new. Children raised in a habitat - and, with the "
        "arts of the Homo Superior age, children whose bodies are made for it - learn to move in three dimensions "
        "before they learn to read, and their schools must teach both the inherited knowledge of Earth and the "
        "skills of a world where air is made. The freeborn primary school is where that happens, deck by deck.",
  strategy="Education, research and a little culture, happiness and health. Every habitat with children wants one.",
  src="Christa McAuliffe, Teacher in Space Project, selected July 1985, died in STS-51-L (Challenger), 28 January "
      "1986; her lessons recorded on the ISS by educator astronauts in 2018: NASA feature 'Christa McAuliffe's "
      "Legacy Lessons' (2018).",
  icon='Small children in jumpsuits floating in a circle around a teacher, one holding a globe of water. Bright '
       'primary colours on soft white.')

B(key='SPIN_DAIRY', name='Spin Dairy', tech='TECH_NUTRACEUTICAL_ANIMALS', real=True,
  adv='ADVISOR_GROWTH', flav=[('GROWTH', 6)],
  food=10, happy=1, health=1, com=[10, 0, 5, 0],
  pedia="In February 2009 the United States approved the first drug made by a genetically engineered animal: "
        "antithrombin, a protein that stops blood from clotting, purified from the milk of goats that carried the "
        "human gene. In orbit the medicines moved into vats, which need no barn, but the animals stayed for the "
        "table. A spin dairy keeps a small herd of goats bred for milk rich in what people under artificial light "
        "run short of, such as vitamin D: small, hardy animals, content on fodder grown from farm waste and at home "
        "in the full weight of the rim decks. It sells milk, yoghurt and cheese at its own counter, and on market "
        "days the children come to watch the milking.",
  strategy="A little food, happiness, health, gold and culture: build it when the city needs a few more citizens' "
           "worth of food.",
  src="US FDA approval of ATryn (recombinant human antithrombin from transgenic goats), 6 February 2009: FDA news "
      "release 'FDA Approves Orphan Drug ATryn to Treat Rare Clotting Disorder'. Review r9: text turned from "
      "medicinal milk (the live Microgravity Nutraceutical Vatworks' subject) to a dairy and cheese counter; goats "
      "bred for vitamin-D-rich milk is extrapolation.",
  icon='Two goats on a straw-covered deck that curves upward, a milk churn and a round hull window. Cream white, '
       'straw yellow, steel.')

B(key='GARDEN_OF_RETURN', name='Garden of Return', tech='TECH_GAIA_ECOLOGY', real=True,
  adv='ADVISOR_CULTURE', flav=[('CULTURE', 4), ('GROWTH', 3)],
  happy=2, health=1, com=[0, 0, 20, 0], props=[(DIS, -10)],
  pedia="A habitat cannot bury its dead and cannot afford to burn them: every atom of carbon and nitrogen in a body "
        "belongs to the city's closed loop. In May 2019 Washington became the first state of the United States to "
        "allow natural organic reduction, in which a body is turned to soil in a few weeks in a vessel of wood "
        "chips, straw and air. Gaia ecology thinks of a world as one living system, and so must a hull. In the "
        "garden of return mourners walk the dead to the garden, the soil they become is laid under a tree chosen "
        "by the family, and the tree is tended by the neighbourhood. Habitats count these gardens among their "
        "oldest places.",
  strategy="Happiness, culture, a little health and less disease: a decent end keeps a closed city at peace.",
  src="Washington State SB 5001 (natural organic reduction), signed 21 May 2019, in force 1 May 2020: Washington "
      "State Legislature bill history; Wikipedia 'Human composting'.",
  icon='A single young tree in a circle of dark soil inside a quiet garden, a few white flowers laid at its foot, '
       'lanterns. Deep green, white, warm lantern light.')

B(key='AQUAPONIC_FISH_MARKET', name='Aquaponic Fish Market', tech='TECH_HZ_CLOSED_ECOSYSTEMS', real=True,
  adv='ADVISOR_ECONOMY', flav=[('GROWTH', 4), ('GOLD', 3)],
  food=15, happy=1, health=1, com=[20, 0, 0, 0], props=[(WAT, -10)],
  pedia="In July 1994 small Japanese killifish called medaka, carried on the shuttle Columbia, mated and laid eggs "
        "in orbit, and the young hatched normally: the first vertebrates to breed in space. In China's sealed test "
        "habitat Yuegong-1, crews who stayed inside for 370 days until May 2018 ate mealworms bred inside as well "
        "as the plants they grew. A closed ecology needs animals to close its loops, and fish are among the easiest: fed on "
        "what people will not eat, they turn it into protein while their water feeds the plants. The fish market is "
        "where the catch of the habitat's tanks is sold fresh each morning, with eels, prawns and carp beside the "
        "vegetables grown in the same water.",
  strategy="Food, gold, a little happiness and health, and cleaner water: a good choice when the city's water "
           "runs dirty.",
  src="Medaka mating and egg-laying on IML-2 (STS-65, Columbia, July 1994): Ijiri, 'Life-cycle experiments of "
      "medaka fish aboard the international microgravity laboratory 2', Biol. Sci. Space (1995); NASA IML-2 pages. "
      "Yuegong-1 'Lunar Palace 365' experiment ended 15 May 2018 after 370 days, mealworms in the diet: Xinhua and "
      "Beihang University reports, May 2018.",
  icon='A fish market stall with silver fish on ice in front of tall glass tanks full of swimming fish and green '
       'plant beds above them. Silver, aqua and leaf green.')

B(key='PUBLIC_HEALTH_DIRECTORATE', name='Public Health Directorate', kind='NW', tech='TECH_HZ_HABITAT_BIOSECURITY',
  real=True, adv='ADVISOR_GROWTH', flav=[('GROWTH', 8)],
  health=4, health_pct=2, com=[0, 10, 0, 0], spec={DOC: 2}, props=[(DIS, -35)], req=['SPIN_BATHHOUSE'],
  pedia="Public health began as a government office. In 1848 the British Parliament set up a General Board of "
        "Health to deal with cholera, filth and bad water, and in 1854 John Snow traced a cholera outbreak in Soho "
        "to a single water pump in Broad Street and had its handle removed. A nation of habitats faces the same "
        "danger with less room for error: shared air, water that circulates through every hull and ferries that "
        "carry a new infection from one city to the next within hours. The directorate is the nation's health "
        "service for space - it watches for outbreaks, sets the rules of hygiene and biosecurity, keeps the stocks "
        "of vaccines and sends doctors where they are needed.",
  strategy="A National Wonder: health that grows with the city (2 percent of its population), much less disease, "
           "two Doctor slots and a little research in its city. Needs a Spin Bathhouse.",
  src="Public Health Act 1848 establishing the General Board of Health (UK Parliament, 'Living Heritage: The 1848 "
      "Public Health Act'); John Snow and the Broad Street pump, September 1854 (UCLA Department of Epidemiology, "
      "'John Snow' site; Snow, On the Mode of Communication of Cholera, 2nd ed. 1855).",
  icon='A water pump handle crossed with a caduceus inside a ring. Dark green and brass.',
  splash='A control room of public health inside an orbital city: a large curved display of many habitats linked by '
         'lines, a few marked amber; officers at consoles; a window on a chain of hulls. Teal, amber and white.')

B(key='APIARY_GARDENS', name='Apiary Gardens', tech='TECH_HZ_ASSISTED_MIGRATION', real=True,
  adv='ADVISOR_GROWTH', flav=[('GROWTH', 5)],
  food=5, happy=2, health=2, com=[10, 0, 0, 0],
  pedia="In April 1984 a colony of honeybees flew on the shuttle Challenger in a student experiment, and in "
        "weightlessness they built honeycomb much like that made on Earth. A habitat's farms can be pollinated by "
        "hand or by machines, but gardens and orchards need bees, and bringing pollinators to a new home is a "
        "classic problem of assisted migration: they must come after the plants they feed on and before the plants "
        "that need them. The apiary gardens are flowering walks round rows of hives on the outer decks, where the "
        "bees live at full weight, beekeepers sell honey and wax, and the city's children learn where fruit comes "
        "from.",
  strategy="A little food, happiness, health and gold: a cheap all-round comfort for any habitat.",
  src="Student honeybee experiment on STS-41-C (Challenger, launched 6 April 1984), about 3,300 bees, comb built in "
      "orbit: Smithsonian National Air and Space Museum object A19880031000 'Bee Enclosure Module, STS 41-C'; UPI "
      "9 April 1984 'Honeybees buzzing and building honeycomb in space'.",
  icon='Rows of small white hives among flowering shrubs on a curving deck, bees in the air. Honey gold and blossom '
       'pink.')

B(key='WEATHERMAKERS_PAVILION', name="Weathermakers' Pavilion", tech='TECH_WEATHER_CONTROL', real=True,
  adv='ADVISOR_CULTURE', flav=[('CULTURE', 5), ('GROWTH', 2)],
  happy=2, happy_pct=2, com=[0, 0, 20, 0], props=[(TOU, 10)],
  pedia="On 13 November 1946 Vincent Schaefer of the General Electric research laboratory scattered dry ice from an "
        "aeroplane into a cloud over Mount Greylock in Massachusetts and watched snow fall from it: the first time "
        "people had made a cloud give up its water. A habitat is too small for weather of its own, but not too "
        "small to stage it. In the pavilion, a tall hall at one end of the hull, the weathermakers bring cloud, "
        "rain and snow on a published timetable; children born in space see their first snowfall there, and adults "
        "come for thunderstorms, fog and the smell of rain on warm stone.",
  strategy="Happiness that grows with the city (2 percent of its population), culture and some tourism.",
  src="Vincent Schaefer's dry-ice cloud seeding over Mount Greylock, 13 November 1946 (GE Research Laboratory): "
      "Encyclopaedia Britannica 'Vincent Joseph Schaefer'; American Meteorological Society history.",
  icon='Snow falling inside a tall glass hall, children with raised hands, a cloud hanging under the ceiling. White, '
       'pale grey-blue and warm lamplight.')

B(key='ACADEMY_OF_ORBITAL_COOKERY', name='Academy of Orbital Cookery', kind='NW',
  tech='TECH_EXTRATERRESTRIAL_AGRICULTURE', real=True, adv='ADVISOR_CULTURE', flav=[('CULTURE', 5), ('GROWTH', 4),
                                                                                   ('GOLD', 2)],
  food=15, happy=4, health=2, com=[30, 0, 30, 0], props=[(TOU, 15)], req=['COMMONS_KITCHEN'],
  pedia="On 20 February 1962 John Glenn, the first American to orbit the Earth, squeezed applesauce from a tube to "
        "show that a man could swallow in weightlessness. On Gemini 3 in March 1965 John Young smuggled a "
        "corned beef sandwich aboard and offered it to his commander; the crumbs it shed caused a stir in Congress, "
        "and the sandwich became a lesson in what not to bring. Since then space food has gone from survival to "
        "cuisine. The academy is the nation's school of cooking for low gravity and closed kitchens: it trains the "
        "cooks of every habitat, keeps the recipes that work with grown meat, algae and starch made from air, and "
        "sends its best to the tables where the envoys of the worlds are entertained.",
  strategy="A National Wonder: food, happiness, health, gold, culture and tourism in its city. Needs a Commons "
           "Kitchen.",
  src="John Glenn's applesauce on Friendship 7, 20 Feb 1962: NASA 'Space Food' history and Smithsonian NASM. John "
      "Young's corned beef sandwich on Gemini 3, 23 March 1965, and the House Appropriations hearing that followed: "
      "NASA history 'On the Shoulders of Titans' (SP-4203) and Smithsonian Magazine.",
  icon="A chef's whisk and a squeeze tube crossed over a small ring habitat. Copper, white and deep blue.",
  splash='A grand kitchen in a habitat: cooks in white working at long ranges, a few floating ingredients caught in '
         'mid-air near the weightless hub above, a table of finished dishes in front. Copper, white, warm light.')

# ---------------------------------------------------------------------------------------------------- Stellar
B(key='SWIMMING_SPHERE', name='Swimming Sphere', tech='TECH_GALACTIC_LIFESTYLE', real=False,
  adv='ADVISOR_CULTURE', flav=[('CULTURE', 5), ('GROWTH', 2)],
  happy=3, health=2, com=[0, 0, 25, 0], spec={ATH: 1}, props=[(TOU, 10)], req_live=['BUILDING_HZ_COMET_CISTERN'],
  pedia="Water left alone in free fall gathers into a ball, held together by its own surface tension. At the axis of "
        "a large habitat that ball can be many metres across, and people can swim in it, leave it on any side and "
        "dive back in. The swimming sphere is a ball of warm water held loosely in a net inside a bright room with "
        "no floor, with a current of air to keep spray from drifting and lifeguards who know that in free fall a "
        "swimmer has no up to swim toward. Its races and its water ballet are watched across the system.",
  strategy="Happiness, health, culture, an Athlete slot and tourism. Needs a Comet Cistern for its water.",
  src="Surface tension shapes free water into spheres in microgravity (demonstrated on Skylab and the ISS); "
      "extrapolation.",
  icon='A large floating sphere of clear blue water with two swimmers inside it, bubbles, a light net around it. '
       'Bright blue and white.')

B(key='HABITAT_BOTANIC_GARDEN', name='Habitat Botanic Garden', tech='TECH_ASTROECOLOGY', real=True,
  adv='ADVISOR_SCIENCE', flav=[('SCIENCE', 3), ('CULTURE', 3), ('GROWTH', 3)],
  happy=2, health=2, com=[0, 20, 25, 0], props=[(EDU, 10), (AIR, -10)],
  pedia="The botanic garden of Padua was laid out in 1545 to grow medicinal plants for the university, and it "
        "still stands on its first site. Botanic gardens have kept living collections ever since, sending seeds "
        "around the world and keeping species that have vanished in the wild. A spacefaring people needs them more "
        "than ever: plants are the base of every closed ecology, and each habitat's biosphere is a small and fragile "
        "selection. The habitat botanic garden keeps thousands of species under glass and sky, lends seeds and "
        "cuttings to any hull that loses a crop, and teaches the ecologists who keep the city alive.",
  strategy="Happiness, health, culture, research, education and cleaner air: build it once the city's research "
           "and culture matter as much as its growth.",
  src="Orto Botanico di Padova, founded 1545, still on its original site: UNESCO World Heritage List entry 824 "
      "'Botanical Garden (Orto Botanico), Padua'.",
  icon='A glass conservatory with a circular plan, palms and ferns inside, a ring habitat curving behind it. Leaf '
       'green, glass blue, white frame.')

B(key='HERITAGE_KITCHEN', name='Heritage Kitchen', tech='TECH_HZ_LIVING_HERITAGE', real=True,
  adv='ADVISOR_CULTURE', flav=[('CULTURE', 6)],
  food=10, happy=3, com=[15, 0, 40, 0], props=[(TOU, 10)],
  pedia="In 2010 UNESCO entered the gastronomic meal of the French and the traditional cuisine of Mexico in its "
        "lists of the intangible cultural heritage of humanity, and in 2013 Japanese washoku followed: recipes, "
        "table manners and the knowledge of cooks were to be kept like monuments. Far from Earth, a cuisine "
        "survives only if someone cooks it. The heritage kitchen is a house of many kitchens, each kept by families "
        "who learned the food of one place on Earth from their grandparents. Its cooks teach, it holds feasts on "
        "the old holidays, and its rule is that each dish must be made by the old method, whatever its ingredients "
        "have had to become.",
  strategy="Culture above all, happiness, a little food and gold, and tourism: best in a city that lives by its "
           "culture.",
  src="UNESCO Representative List of the Intangible Cultural Heritage of Humanity: 'Gastronomic meal of the French' "
      "and 'Traditional Mexican cuisine' (2010), 'Washoku, traditional dietary cultures of the Japanese' (2013); "
      "ich.unesco.org.",
  icon='Many small hearths side by side under one long roof, each with a different pot, family figures cooking. '
       'Earthen reds, saffron and charcoal.')

B(key='COUNSELLORS_HOUSE', name="Counsellors' House", tech='TECH_HZ_WORLDSHIP_SOCIETIES', real=True,
  adv='ADVISOR_GROWTH', flav=[('GROWTH', 5)],
  happy=4, health=1, spec={DOC: 1}, props=[(CRI, -20)],
  pedia="On 2 November 1953 a London vicar, Chad Varah, took the first call on a telephone line he had set up in "
        "the crypt of his church, St Stephen Walbrook, for anyone in despair who wanted to talk; the service, soon "
        "called the Samaritans, has answered such calls ever since. A worldship society, closed on itself for "
        "generations, has to tend the mind as carefully as the air: nobody can leave, and a grief or a quarrel can "
        "last a lifetime. The counsellors' house is a quiet building on "
        "every deck where anyone can come to talk, mediators settle quarrels before they harden, and the city "
        "keeps a watch on its own morale.",
  strategy="Happiness, a little health, a Doctor slot and less crime: the mind's share of life support.",
  src="Samaritans: first call 2 November 1953, crypt of St Stephen Walbrook, founder Chad Varah (samaritans.org "
      "'History'; Wikipedia 'Samaritans (charity)'). Review r9: the Mars-500 anchor was replaced because batch BL's "
      "Isolation Studies Laboratory tells the same Mars-500 story.",
  icon='Two chairs facing each other by a round window with a plant between them, soft lamp light. Warm sand, muted '
       'green, dusk blue.')

B(key='ARBORETUM_OF_GENERATIONS', name='Arboretum of Generations', tech='TECH_HZ_GUIDED_SUCCESSION', real=False,
  adv='ADVISOR_CULTURE', flav=[('CULTURE', 4), ('GROWTH', 4)],
  happy=2, health=3, com=[0, 0, 30, 0], props=[(AIR, -15)],
  pedia="Ecological succession is slow: a forest takes generations to pass from pioneers to old trees, and a "
        "habitat that wants one must plant for people not yet born. In the arboretum of generations each child of "
        "the city plants a tree in its first year, in an order laid down by the ecologists so that the forest "
        "passes through its stages as it would on new land. Old residents walk among trees planted by their "
        "great-grandparents; the oldest groves are the habitat's most valued places, and felling one takes a vote "
        "of the whole city.",
  strategy="Happiness, health, culture and cleaner air: plant it when the air grows dirty or the city restless.",
  src="Ecological succession (Clements 1916, cited in the live tech text); the arboretum itself is extrapolation.",
  icon='A forest on the curving floor of a cylinder, young saplings in front and tall old trees behind, a child '
       'planting. Spring green to deep green.')

B(key='OPEN_UNIVERSITY_OF_THE_HULLS', name='Open University of the Hulls', kind='NW', tech='TECH_DATA_ARCHIVAL',
  real=True, adv='ADVISOR_SCIENCE', flav=[('SCIENCE', 8), ('CULTURE', 2)],
  happy=2, com=[0, 60, 20, 0], cmod=(1, 6), spec={SCI: 2}, props=[(EDU, 35)], req=['SECOND_CAREER_COLLEGE'],
  pedia="The Open University received its royal charter in Britain in 1969 and took its first students in 1971: "
        "anyone could enrol, no previous qualification was needed, and teaching came by post, radio and "
        "television. In 2001 the Massachusetts Institute of Technology announced that it would put the materials "
        "of its courses online for anyone to use. A nation spread across the Solar System, with signals between its "
        "cities taking minutes or hours, cannot hold its lectures in one hall. The open university of the hulls "
        "archives every lecture, seminar and laboratory note its teachers have ever given, lets anyone in any "
        "habitat study at their own pace, and examines them wherever they are.",
  strategy="A National Wonder: much research and education, some culture, two Scientist slots, happiness and 6 "
           "percent more research in its city. Needs a Second Career College.",
  src="The Open University, royal charter 23 April 1969, first students January 1971: open.ac.uk 'History of the "
      "OU'. MIT OpenCourseWare announced 4 April 2001: MIT News 'MIT to make nearly all course materials available "
      "free on the World Wide Web'.",
  icon='An open book whose pages turn into beams of light reaching small habitats. White, gold and deep blue.',
  splash='Students in many different habitats, each in a lit window of a long chain of hulls, all watching the same '
         'lecture projected in the dark between them. Deep blue night, warm window lights, one bright lecturer.')

B(key='COMPARATIVE_MEDICINE_HOSPITAL', name='Comparative Medicine Hospital', tech='TECH_ADAPTIVE_RADIATION',
  real=True, adv='ADVISOR_GROWTH', flav=[('GROWTH', 5), ('SCIENCE', 2)],
  happy=1, health=4, com=[0, 15, 0, 0], spec={DOC: 2}, props=[(DIS, -30)],
  pedia="In 2019 NASA published in Science the results of its Twins Study, which compared an astronaut who spent "
        "nearly a year aboard the International Space Station with his identical twin on the ground: changes in "
        "how genes were switched on and off, in the immune system, in the eyes and in thinking, most of which "
        "reversed after landing. After generations apart the peoples of the Solar System are no longer one human "
        "body. Some lineages are adapted to weightlessness, some to cold and dim light, some to high radiation. The "
        "comparative medicine hospital treats them all: its doctors study how each lineage differs, keep the "
        "records of the many kinds of humans and work out treatments that suit each one.",
  strategy="Health, happiness, research, two Doctor slots and much less disease: the strongest clinic of the "
           "Stellar era.",
  src="Garrett-Bakelman et al., 'The NASA Twins Study: A multidimensional analysis of a year-long human spaceflight', "
      "Science 364 (12 April 2019).",
  icon='Three human silhouettes of slightly different build side by side under a medical scanner arch. Teal, white '
       'and silver.')

B(key='REEF_LAGOON', name='Reef Lagoon', tech='TECH_ECOSYNTHESIS', real=False,
  adv='ADVISOR_CULTURE', flav=[('CULTURE', 5), ('GOLD', 2)],
  happy=3, health=2, com=[20, 0, 30, 0], props=[(TOU, 15)], req_live=['BUILDING_HZ_WILDERNESS_CYLINDER'],
  pedia="Biosphere 2, sealed in the Arizona desert in 1991, held a small ocean with a coral reef, and keeping it "
        "alive taught its builders how hard a sea is to make. With ecosynthesis a habitat can design one that "
        "lasts: a warm lagoon along the floor of the wilderness cylinder, with corals, fish and a beach of fine "
        "sand, its waves and tides made by pumps. People swim, dive and sail small boats there, and come from "
        "other hulls to do so.",
  strategy="Happiness, health, culture, gold and tourism: a late luxury for a city that already has its "
           "Wilderness Cylinder, which it needs.",
  src="Biosphere 2 (sealed 26 September 1991) and its coral-reef ocean biome: University of Arizona Biosphere 2 "
      "'History' pages. The lagoon is extrapolation.",
  icon='A turquoise lagoon with coral and a sandy beach on the curving floor of a cylinder habitat, a small sail. '
       'Turquoise, coral pink, sand.')


# ====================================================================================== EMIT
def tech_x(t):
    return SLOTS[t]['x']


def cost(e):
    return COSTS[SLOTS[e['tech']]['cost_col']][e['kind']]


def trim(vals):
    vals = list(vals)
    while vals and vals[-1] == 0:
        vals.pop()
    return vals


def T(n):
    return '\t' * n


def req_types(e):
    return ['BUILDING_HZ_' + r for r in e.get('req', [])] + e.get('req_live', [])


def building_xml(e):
    t = 'BUILDING_HZ_' + e['key']
    nw = e['kind'] == 'NW'
    L = [T(2) + '<BuildingInfo>', T(3) + '<Type>%s</Type>' % t]
    a = L.append
    if nw:
        a(T(3) + '<iMaxPlayerInstances>1</iMaxPlayerInstances>')
    a(T(3) + '<MapCategoryTypes>')
    for c in ORBITAL:
        a(T(4) + '<MapCategoryType>%s</MapCategoryType>' % c)
    a(T(3) + '</MapCategoryTypes>')
    a(T(3) + '<Description>TXT_KEY_%s</Description>' % t)
    a(T(3) + '<Civilopedia>TXT_KEY_%s_PEDIA</Civilopedia>' % t)
    a(T(3) + '<Strategy>TXT_KEY_%s_STRATEGY</Strategy>' % t)
    a(T(3) + '<Advisor>%s</Advisor>' % e['adv'])
    a(T(3) + '<ArtDefineTag>ART_DEF_%s</ArtDefineTag>' % t)
    if nw:
        a(T(3) + '<MovieDefineTag>ART_DEF_MOVIE_HZ_%s</MovieDefineTag>' % e['key'])
    a(T(3) + '<fVisibilityPriority>1</fVisibilityPriority>')
    a(T(3) + '<PrereqTech>%s</PrereqTech>' % e['tech'])
    reqs = req_types(e)
    if reqs:
        a(T(3) + '<PrereqInCityBuildings>')
        for r in reqs:
            a(T(4) + '<BuildingType>%s</BuildingType>' % r)
        a(T(3) + '</PrereqInCityBuildings>')
    a(T(3) + '<iCost>%d</iCost>' % cost(e))
    sizes = (1, 0, 0, 1) if nw else (1, 1, 1, 1)
    for m, v in zip(('Size', 'Count', 'Materials', 'Complexity'), sizes):
        a(T(3) + '<iCost%sModifier>%d</iCost%sModifier>' % (m, v, m))
    a(T(3) + '<iHurryCostModifier>10000</iHurryCostModifier>')
    if e.get('health'):
        a(T(3) + '<iHealth>%d</iHealth>' % e['health'])
    if e.get('happy'):
        a(T(3) + '<iHappiness>%d</iHappiness>' % e['happy'])
    if e.get('health_pct'):
        a(T(3) + '<iHealthPercentPerPopulation>%d</iHealthPercentPerPopulation>' % e['health_pct'])
    if e.get('happy_pct'):
        a(T(3) + '<iHappinessPercentPerPopulation>%d</iHappinessPercentPerPopulation>' % e['happy_pct'])
    if e.get('food') or e.get('prod'):
        a(T(3) + '<YieldChanges>')
        for v in trim([e.get('food', 0), e.get('prod', 0)]):
            a(T(4) + '<iYield>%d</iYield>' % v)
        a(T(3) + '</YieldChanges>')
    if any(e.get('com', [])):
        a(T(3) + '<CommerceChanges>')
        for v in trim(e['com']):
            a(T(4) + '<iCommerce>%d</iCommerce>' % v)
        a(T(3) + '</CommerceChanges>')
    if e.get('cmod'):
        vals = [0, 0, 0, 0]
        vals[e['cmod'][0]] = e['cmod'][1]
        a(T(3) + '<CommerceModifiers>')
        for v in trim(vals):
            a(T(4) + '<iCommerce>%d</iCommerce>' % v)
        a(T(3) + '</CommerceModifiers>')
    if e.get('spec'):
        a(T(3) + '<SpecialistCounts>')
        for s, n in e['spec'].items():
            a(T(4) + '<SpecialistCount>')
            a(T(5) + '<SpecialistType>%s</SpecialistType>' % s)
            a(T(5) + '<iSpecialistCount>%d</iSpecialistCount>' % n)
            a(T(4) + '</SpecialistCount>')
        a(T(3) + '</SpecialistCounts>')
    if e.get('props'):
        a(T(3) + '<PropertyManipulators>')
        for p, v in e['props']:
            a(T(4) + '<PropertySource>')
            a(T(5) + '<PropertySourceType>PROPERTYSOURCE_CONSTANT</PropertySourceType>')
            a(T(5) + '<PropertyType>%s</PropertyType>' % p)
            a(T(5) + '<iAmountPerTurn>%d</iAmountPerTurn>' % v)
            a(T(4) + '</PropertySource>')
        a(T(3) + '</PropertyManipulators>')
    a(T(3) + '<iAsset>%d</iAsset>' % (10 if nw else 4))
    a(T(3) + '<Flavors>')
    for f, v in e['flav']:
        a(T(4) + '<Flavor>')
        a(T(5) + '<FlavorType>FLAVOR_%s</FlavorType>' % f)
        a(T(5) + '<iFlavor>%d</iFlavor>' % v)
        a(T(4) + '</Flavor>')
    a(T(3) + '</Flavors>')
    if nw:
        a(T(3) + '<bNeverCapture>1</bNeverCapture>')
    else:
        a(T(3) + '<iConquestProb>66</iConquestProb>')
    a(T(2) + '</BuildingInfo>')
    return L


SPN = {DOC: 'Doctor', ATH: 'Athlete', SCI: 'Scientist'}
PRN = {DIS: 'disease', CRI: 'crime', EDU: 'education', TOU: 'tourism', AIR: 'air pollution', WAT: 'water pollution'}


def summary(e):
    s = []
    for k, lab in (('happy', 'happy'), ('health', 'health'), ('food', 'food'), ('prod', 'production')):
        if e.get(k):
            s.append('+%d %s' % (e[k], lab))
    if e.get('happy_pct'):
        s.append('happiness +%d percent of population' % e['happy_pct'])
    if e.get('health_pct'):
        s.append('health +%d percent of population' % e['health_pct'])
    for nm, v in zip(('gold', 'research', 'culture', 'espionage'), e.get('com', [])):
        if v:
            s.append('+%d %s' % (v, nm))
    if e.get('cmod'):
        s.append('+%d percent %s' % (e['cmod'][1], ('gold', 'research', 'culture', 'espionage')[e['cmod'][0]]))
    for sp, n in e.get('spec', {}).items():
        s.append('%d %s slot%s' % (n, SPN[sp], 's' if n > 1 else ''))
    for p, v in e.get('props', []):
        s.append('%s %+d/turn' % (PRN[p], v))
    reqs = req_types(e)
    if reqs:
        s.append('needs ' + ', '.join(r.replace('BUILDING_HZ_', '').replace('_', ' ').title() for r in reqs))
    return '; '.join(s)


def totals():
    com = [sum((e.get('com', []) + [0, 0, 0, 0])[i] for e in SPEC) for i in range(3)]
    return (sum(e.get('happy', 0) for e in SPEC), sum(e.get('health', 0) for e in SPEC), com[0], com[1], com[2],
            sum(e.get('prod', 0) for e in SPEC))


def check_text(s, where):
    try:
        s.encode('ascii')
    except UnicodeEncodeError as ex:
        sys.exit('non-ASCII in %s: %r' % (where, s[max(0, ex.start - 20):ex.start + 20]))
    for ch in '%<>&':
        if ch in s:
            sys.exit('forbidden character %r in %s' % (ch, where))


def write(path, text):
    d = os.path.dirname(path)
    if not os.path.isdir(d):
        os.makedirs(d)
    io.open(path, 'w', encoding='ascii', newline='\n').write(text)


def main():
    keys = [e['key'] for e in SPEC]
    if len(keys) != len(set(keys)):
        sys.exit('duplicate keys')
    for e in SPEC:
        for f in ('name', 'pedia', 'strategy', 'src', 'icon'):
            check_text(e[f], e['key'] + ' ' + f)
        if e['kind'] == 'NW':
            check_text(e['splash'], e['key'] + ' splash')
        for r in e.get('req', []):
            if r not in keys:
                sys.exit('%s needs unknown %s' % (e['key'], r))
        nw_ = len(e['pedia'].split())
        lo, hi = (90, 160) if e['real'] else (60, 110)
        if not lo <= nw_ <= hi:
            sys.exit('%s: pedia %d words, wants %d-%d' % (e['key'], nw_, lo, hi))
        if e['tech'] not in SLOTS:
            sys.exit('%s: tech %s not in SLOTS_R9' % (e['key'], e['tech']))
    gen = 'Generated by HorizonsDev/staging/BH/_work/gen_bh.py - do not edit by hand.'
    nreg = sum(1 for e in SPEC if e['kind'] == 'REG')
    nnw = len(SPEC) - nreg
    x = ["<?xml version='1.0' encoding='UTF-8'?>",
         '<!-- Horizons module, batch BH (round 9 "Firmament", Commons): daily life in orbital cities - %d ordinary '
         'buildings and %d National Wonders. %s -->' % (nreg, nnw, gen),
         '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">', T(1) + '<BuildingInfos>']
    for e in SPEC:
        x += building_xml(e)
    x += [T(1) + '</BuildingInfos>', '</Civ4BuildingInfos>', '']
    write(os.path.join(BH, 'Modules', 'Horizons', 'Horizons_BH_CIV4BuildingInfos.xml'), '\n'.join(x))

    g = ["<?xml version='1.0' encoding='UTF-8'?>",
         '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
         'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for e in SPEC:
        k = 'TXT_KEY_BUILDING_HZ_' + e['key']
        for suf, v in (('', e['name']), ('_PEDIA', e['pedia']), ('_STRATEGY', e['strategy'])):
            g += [T(1) + '<TEXT>', T(2) + '<Tag>%s%s</Tag>' % (k, suf), T(2) + '<English>%s</English>' % v,
                  T(1) + '</TEXT>']
    g += ['</Civ4GameText>', '']
    write(os.path.join(BH, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_BH_CIV4GameText.xml'), '\n'.join(g))

    art = ['id\tkind\tsubject\tbrief']
    for e in SPEC:
        i = 'hz_' + e['key'].lower()
        art.append('\t'.join((i, 'icon', e['name'], e['icon'] + ' Button icon: one bold subject, readable at 64 px; '
                                                               'no text.')))
        if e['kind'] == 'NW':
            art.append('\t'.join((i, 'splash', e['name'], e['splash'] + ' National Wonder splash; no readable text.')))
    write(os.path.join(BH, 'art_BH.tsv'), '\n'.join(art) + '\n')

    # ---- notes (generated from the table)
    era_of = dict((e['key'], SLOTS[e['tech']]['era']) for e in SPEC)
    n = ['# Batch BH "Commons" (round 9 "Firmament") - notes', '',
         'Generated by `_work/gen_bh.py` from its one table; edit there. Checker: `_work/verify_bh.py`.', '',
         '## What the batch holds', '',
         '%d buildings: %d ordinary, %d National Wonders. By era: %s. All list exactly MAPCATEGORY_CISLUNAR and '
         'MAPCATEGORY_SOLAR_SYSTEM. One building per BH slot of `SLOTS_R9.tsv`; **no slot moves**.' % (
             len(SPEC), nreg, nnw, ', '.join('%s %d (%d NW)' % (er, sum(1 for e in SPEC if era_of[e['key']] == er),
                                                                sum(1 for e in SPEC if era_of[e['key']] == er and
                                                                    e['kind'] == 'NW'))
                                             for er in hz_r9.ERAS)), '',
         '| Type | name | class | technology (x / cost_col) | cost | effect |', '|---|---|---|---|---|---|']
    for e in SPEC:
        s = SLOTS[e['tech']]
        n.append('| BUILDING_HZ_%s | %s | %s | %s (%d / %d) | %d | %s |' % (e['key'], e['name'], e['kind'], s['name'],
                                                                         s['x'], s['cost_col'], cost(e), summary(e)))
    food = sum(e.get('food', 0) for e in SPEC)
    n += ['', '## Totals (guide 5)', '',
          '* food over the whole batch: %d (cap 120, no building above 15)' % food,
          '* per-citizen effects: happiness 2 percent of population on %s; health 2 percent on %s' % (
              ', '.join(e['name'] for e in SPEC if e.get('happy_pct')),
              ', '.join(e['name'] for e in SPEC if e.get('health_pct'))),
          '* flat happiness %d, flat health %d, gold %d, research %d, culture %d, production %d in a city holding all '
          '33' % totals(),
          '* at 340 citizens the two percent-of-population pairs give about +%d happiness and +%d health' % (
              round(340 * sum(e.get('happy_pct', 0) for e in SPEC) / 100.0),
              round(340 * sum(e.get('health_pct', 0) for e in SPEC) / 100.0)),
          '* percent modifiers: Second Career College +3 research, Open University of the Hulls (NW) +6 research; '
          'nothing else', '',
          '## Requirements inside the city', '',
          '* each National Wonder needs one ordinary building of the batch, of an earlier technology: ' +
          '; '.join('%s needs %s' % (e['name'], ', '.join(d['name'] for d in SPEC if d['key'] in e.get('req', [])))
                    for e in SPEC if e['kind'] == 'NW') + '.',
          '* overlap with `orbital_now` (guide 4): every technology was compared with the live orbital buildings on '
          'it (showb.py). Three first drafts repeated a live building and were replaced: a pharmacy on Smart Drugs '
          '(= Microgravity Pharmacopoeia) became the Tutorial Hall, an immunisation hall on Cyberimmunology (= Habitat '
          'Immunity Bay) became the Children\'s Farm, a low-gravity elder clinic on Anti-Aging Medicine (= '
          'Low-Gravity Convalescence Ward) became the Elders\' Hall. Remaining near neighbours, different subject: '
          'Reconditioning Gymnasium / Freefall Trauma Ward (exercise and reconditioning against injury care), Spin '
          'Dairy / Vat Protein Ranch and Microgravity Nutraceutical Vatworks (a dairy and cheese counter; its text now '
          'says the medicines moved into vats). Review r9 replaced the Bone Density Clinic by the Hearing Clinic (bone '
          'loss of axis workers was already this batch\'s Reconditioning Gymnasium and the live Convalescence Ward '
          'and Trauma Ring) - see `content\\r9\\review\\REVIEW_BH.md`.',
          '* two live round-3 buildings are required (allowed by DECISIONS_R9 6): Swimming Sphere needs '
          '`BUILDING_HZ_COMET_CISTERN` (its water), Reef Lagoon needs `BUILDING_HZ_WILDERNESS_CYLINDER` (where it '
          'lies). Both are ordinary orbital buildings of earlier technologies; nothing live is changed.', '',
          '## Sources of the historical claims (one per building)', '']
    for e in SPEC:
        n.append('* **%s** (%s): %s' % (e['name'], 'real history' if e['real'] else 'extrapolation', e['src']))
    n += ['', '## Doubts and open points', '',
          '* `SPECIALIST_HZ_ATHLETE` (round 8, batch YS) is used for slots on four buildings; it is live per '
          '`names_existing_r9.tsv`.',
          '* National Wonders carry a `MovieDefineTag` and a splash request as in batch DS (round 8); the art define '
          'and movie define Types are made by the art build.',
          '* Arrivals Hostel: the review (r9) replaced the Garn scale passage (a living person named for his illness) '
          'by Gherman Titov, the first known case (Vostok 2, 1961).',
          '* "Roughly half of all people who go to space are sick" - NASA figures range from about half to two thirds;'
          ' worded loosely on purpose.',
          '* No great-people points, no trade routes, no per-citizen yields; properties within 10-35 a turn.', '',
          '## For a later round', '',
          '* A funeral event chain (the Garden of Return) and a "first snowfall" story for the Weathermakers\' '
          'Pavilion would suit the stories rounds; events are out of round 9\'s scope (DECISIONS_R9 1).', '']
    write(os.path.join(BH, 'notes_BH.md'), '\n'.join(n))
    print('written: %d buildings (%d REG, %d NW), %d text entries, %d art rows, food %d' % (
        len(SPEC), nreg, nnw, 3 * len(SPEC), len(art) - 1, food))
    for e in SPEC:
        print('  %-3s %-32s %-38s %6d  %s' % (e['kind'], e['key'], e['tech'], cost(e), summary(e)[:80]))


if __name__ == '__main__':
    main()
