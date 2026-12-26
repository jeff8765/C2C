# -*- coding: ascii -*-
"""Generator for Horizons batch VP (round 8 "Crescendo"): the new civic category Purpose and its 14 civics.

    python gen_vp.py

ONE table (CIVICS, filled by C(...)) holds every name, number and text. From it this script writes
    ..\\Modules\\Horizons\\Horizons_VP_CIV4CivicOptionInfos.xml     the option CIVICOPTION_HZ_PURPOSE
    ..\\Modules\\Horizons\\Horizons_VP_CIV4CivicInfos.xml           14 civics (the default, Endurance, first)
    ..\\XML\\GameText\\Modules\\Horizons\\Horizons_VP_CIV4GameText.xml
    ..\\art_VP.tsv                                                 14 icon requests
    table_VP.txt (here)                                           the short table for the notes
Edit here, re-run, then run verify_vp.py. Never hand-edit the generated files.

How an entry is written (pattern of round 7's batch TV, staging\\TV\\_work\\gen_tv.py)
    key       <NAME> of CIVIC_HZ_<NAME> (fixed by content\\r8\\CIVICS_PLAN_R8.tsv, batch VP)
    era, tech as in the plan; tech None = the default of the new category (no upkeep, no anarchy, NO effect tag)
    road      for the five destiny civics: the destiny they serve (guide section 5); None for the era civics
    upkeep    LOW / MEDIUM / HIGH / EXTREME
    anarchy   iAnarchyLength: 1 for the era civics, 2 for the destinies (no live value to inherit; round 7's new
              categories used 1, Justice 2 from the Nanotech era - see notes_VP.md "Anarchy and AI weights")
    eff       ordered (tag, value) list, the civic's effect lines. Value forms:
                int                                 scalar tags
                (f, p, c)                           YieldModifiers, CapitalYieldModifiers, TradeYieldModifiers
                (g, r, c, e)                        CommerceModifiers, CapitalCommerceModifiers
                [(TYPE, n), ...]                    the pair lists (buildings, units, unit combats)
                [(PROPERTY, n), ...]                PropertyManipulators: per turn in every city (the live constant form)
    ai        iAIWeight (0 = no tag). Per city (CvPlayerAI.cpp:13150); none of the 14 needs one (notes_VP.md)
    flav      AI flavours (FLAVOR_ omitted)
    pedia, strategy, icon=(subject, brief)
Every building and unit named in a list is LIVE (rounds 1-7 and the mod), except batch DV's six seedships and their
fitting dock in Beyond the Cradle (round 8, installed together; coordinator 2026-11-15).
"""
import os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
VP = os.path.dirname(HERE)
BATCH = 'VP'
OPTION_NEW = 'CIVICOPTION_HZ_PURPOSE'
OPTION_KEY = 'HZ_PURPOSE'
OPTION_NAME = 'Purpose'
OPTION_ABBR = 'Purp.'

CIVICS = []


def C(**k):
    k.setdefault('ai', 0)
    k.setdefault('road', None)
    CIVICS.append(k)


# lists used by more than one line ----------------------------------------------------------------------------------
SPACE_SETTLERS = ['UNIT_CISLUNARSETTLER', 'UNIT_LUNARSETTLER', 'UNIT_PLANETARYSETTLER', 'UNIT_MARSSETTLER',
                  'UNIT_VENUS_SETTLER', 'UNIT_ONEILLSETTLER']
WORLDSHIPS = ['UNIT_HZ_WORLDSHIP_ALPHA_CENTAURI', 'UNIT_HZ_WORLDSHIP_BARNARDS_STAR', 'UNIT_HZ_WORLDSHIP_EPSILON_ERIDANI',
              'UNIT_HZ_WORLDSHIP_ROSS_128', 'UNIT_HZ_WORLDSHIP_TAU_CETI', 'UNIT_HZ_WORLDSHIP_TEEGARDENS_STAR']
# round 8, batch DV (the Voyage): the six seedships and their dock get what round 6's worldships and yard get
# (coordinator 2026-11-15, INSTALL_CHECKLIST_R8 item 9) - round-8 Types, installed together with this batch
SEEDSHIPS = ['UNIT_HZ_SEEDSHIP_LALANDE_21185', 'UNIT_HZ_SEEDSHIP_GLIESE_1061', 'UNIT_HZ_SEEDSHIP_LUYTENS_STAR',
             'UNIT_HZ_SEEDSHIP_WOLF_1061', 'UNIT_HZ_SEEDSHIP_GLIESE_1002', 'UNIT_HZ_SEEDSHIP_TRAPPIST_1']

# ====================================================================================================== PURPOSE
# The first entry is the default of the category: no tech, no upkeep, no anarchy weight and NO effect tag at all
# (an old save receives it without its effects being applied, ENGINE_FACTS_R7_CIVIC.md section 6c).
C(key='ENDURANCE', name='Endurance', era='PREHISTORIC', tech=None, upkeep=None, anarchy=0, eff=[], flav=[],
  pedia="For most of the human past the purpose of a people was to last: to bring in the harvest, store enough for the "
        "winter and raise children who would do the same. Hesiod's Works and Days, a Greek poem of about 700 BC, is a "
        "farmer's calendar of that life. Begin the harvest when the Pleiades rise, it says, and plough when they set; go "
        "to sea only in the fifty days after midsummer; and if you want wealth, work with work upon work. In 1966 the "
        "anthropologist Marshall Sahlins argued that hunter-gatherers had been the original affluent society, content "
        "because they wanted little and found it with three to five hours of work a day. Peoples who ask nothing more "
        "of life can last for thousands of years. They seldom leave monuments.",
  strategy="The starting point of every people: it costs nothing and does nothing. Choose a purpose when your "
           "civilization is ready to pay for one.",
  icon=('A sheaf of grain beside a sealed storage jar',
        'One bound sheaf of ripe golden wheat leaning against a round clay storage jar with its mouth sealed, on bare '
        'earth at dusk. Straw gold, clay red-brown and a deep blue evening sky; plain and quiet.'))

C(key='ANCESTRAL_GLORY', name='Ancestral Glory', era='ANCIENT', tech='TECH_ANCESTOR_WORSHIP', upkeep='LOW', anarchy=1,
  eff=[('iWarWearinessModifier', -15),
       ('CommerceModifiers', (0, -3, 4, 0))],
  flav=[('CULTURE', 3), ('RELIGION', 2)],
  pedia="Many peoples have lived to be worthy of their dead. The kings of the late Shang dynasty, ruling from Anyang "
        "between about 1250 and 1046 BC, laid their questions before the royal ancestors: a diviner carved the question "
        "into a turtle shell or an ox shoulder blade, applied heat until it cracked and read the answer in the cracks. "
        "Harvests, wars, births and even a king's toothache were put to the ancestors. In Rome the great families kept "
        "wax images of forebears who had held high office, and at a funeral men wearing them walked before the bier; the "
        "Greek historian Polybius wrote that the sight inspired young men to endure every suffering for the common good. The "
        "custom of the ancestors, mos maiorum, was the Roman measure of right conduct. Such peoples are proud and "
        "steady, and slow to change.",
  strategy="The honoured dead give culture, and a people that fights for the glory of its forebears tires less of "
           "war. Reverence for the old ways slows research.",
  icon=('A cracked oracle bone with carved signs',
        'A pale ox shoulder blade seen flat, crossed by fine dark heat cracks shaped like the letter T, with a short '
        'column of carved ancient signs beside them and a faint scorch mark. Bone ivory and soot black on a deep red '
        'lacquer ground.'))

C(key='ETERNAL_CITY', name='Eternal City', era='CLASSICAL', tech='TECH_CONSTRUCTION', upkeep='LOW', anarchy=1,
  eff=[('CapitalYieldModifiers', (0, 5, 0)),
       ('CapitalCommerceModifiers', (0, 0, 5, 0)),
       ('iGreatPeopleRateModifier', 10),
       ('iDistanceMaintenanceModifier', 15)],
  flav=[('CULTURE', 4), ('PRODUCTION', 2)],
  pedia="Some states have existed to raise a capital that would outlast them. Darius I began Persepolis about 518 BC, "
        "and clay tablets from its archives record the grain, wine and silver paid to the many workers who built it. "
        "Augustus, says his biographer Suetonius, could boast that he had found Rome a city of brick and left it a city "
        "of marble, and in his reign the poet Tibullus called it the eternal city. Tang Chang'an, laid out on a grid of "
        "more than a hundred walled wards, held perhaps a million people within its walls in the eighth century and drew "
        "envoys, monks and merchants from across Asia. Such capitals gathered the tribute, the artists and the pilgrims "
        "of a whole realm. The provinces paid for them.",
  strategy="The capital becomes the heart of the realm, with more production and culture there for wonders, and "
           "great people are drawn to its court. Distant provinces cost more to run.",
  icon=('A marble triumphal arch before a city of domes',
        'A white marble triumphal arch with three openings in the foreground, and through the central opening a city '
        'of domes, columns and roofs glowing in warm evening light. White marble, terracotta and gold; the arch is the '
        'bold shape.'))

C(key='HOLY_MISSION', name='Holy Mission', era='MEDIEVAL', tech='TECH_THEOLOGY', upkeep='LOW', anarchy=1,
  eff=[('UnitCombatProductionModifiers', [('UNITCOMBAT_MISSIONARY', 20)]),
       ('iStateReligionHappiness', 1),
       ('iStateReligionGreatPeopleRateModifier', 10),
       ('CommerceModifiers', (-2, -3, 0, 0))],
  flav=[('RELIGION', 5)],
  pedia="Some faiths hold that the truth must be carried to every people. The emperor Ashoka, in the third century BC, "
        "counted the spread of the Dharma as far as the Greek kings of the west and the lands of the south as his true "
        "conquest, and Sri Lankan chronicles say that his son Mahinda brought the Buddha's teaching to the island. Irish "
        "monks left home for good to preach abroad: Columba founded Iona about 563, and Columbanus crossed to Gaul about "
        "590 and later founded Bobbio in Italy. In 863 the brothers Cyril and Methodius were sent from Constantinople to "
        "Moravia at its prince's request, devised an alphabet for the Slavic tongue and translated the scriptures into "
        "it. In the ports of Sumatra and Java, Islam came with merchants and Sufi teachers. A state with such a mission "
        "spends on missionaries what others spend on schools and markets.",
  strategy="The faith is carried abroad: missionaries are trained faster, and cities of the state religion are more "
           "content and bring forth great people more often. Science and commerce wait while the faith comes first.",
  icon=('A walking staff and a book on a road at sunrise',
        'A plain wooden walking staff leaning on a closed leather-bound book that rests on a milestone, beside a dusty '
        'road that winds away toward a rising sun. Warm brown, dust yellow and dawn rose; no symbol of any one faith.'))

C(key='MERCANTILE_AMBITION', name='Mercantile Ambition', era='RENAISSANCE', tech='TECH_STOCK_BROKERING', upkeep='LOW',
  anarchy=1,
  eff=[('iTradeRoutes', 1),
       ('CommerceModifiers', (5, 0, 0, 0)),
       ('iMilitaryProductionModifier', -10),
       ('iAttitudeShareMod', -1)],
  flav=[('GOLD', 5)],
  pedia="Some nations have lived to grow rich by trade. Venice and Genoa fought four wars between 1256 and 1381 over "
        "the commerce of the Levant and the Black Sea. The Dutch Republic made trade its calling: its East India "
        "Company was chartered in 1602, its shares changed hands at the exchange Amsterdam opened in 1611, and its "
        "merchant fleet was the largest in Europe. Success bred jealousy. England's Navigation Act of 1651 struck at the "
        "Dutch carrying trade, and in 1652 the first of three Anglo-Dutch wars in twenty-two years broke out, fought "
        "almost wholly at sea. A merchant state spends little on armies and much on ships, banks and warehouses, and "
        "its rivals count every cargo.",
  strategy="Trade first: an extra trade route in every city and more gold. The army is starved of funds, and two "
           "nations with this ambition become jealous rivals.",
  icon=('A merchant ship under sail above a balance scale',
        'A three-masted merchant ship with full white sails riding a blue sea, and in the foreground a brass balance '
        'scale weighing a heap of gold coins. Brass gold, sail white and sea blue.'))

C(key='MANIFEST_DESTINY', name='Manifest Destiny', era='INDUSTRIAL', tech='TECH_RAILROAD', upkeep='LOW', anarchy=1,
  eff=[('UnitProductionModifiers', [('UNIT_SETTLER', 20), ('UNIT_COLONIST', 20), ('UNIT_PIONEER', 20)]),
       ('iNumCitiesMaintenanceModifier', -15),
       ('iDistanceMaintenanceModifier', -10),
       ('iCivicHappiness', -1)],
  flav=[('GROWTH', 4), ('MILITARY', 2)],
  pedia="In 1845 the New York editor John L. O'Sullivan wrote of \"our manifest destiny to overspread the continent "
        "allotted by Providence\". Several empires of the century shared the conviction that a nation must fill the land "
        "before it, and the railway made it possible: the first line across the United States was finished in 1869, and "
        "Russia took the Amur country in 1858 and Tashkent in 1865. The land was not empty. Under the Indian Removal Act "
        "of 1830 whole nations were driven west, and thousands of Cherokee died on the forced march of 1838 and 1839. "
        "Treaties were broken and the survivors confined to reservations. In the Caucasus, Russia's victory of 1864 "
        "drove most Circassians from their homeland, and hundreds of thousands died. The expanding nations gained a "
        "continent. The peoples displaced lost their land, their lives and much of their way of life.",
  strategy="Fill the continent: settlers are trained faster, and new and distant cities cost less to run. A violent "
           "frontier leaves every city less content.",
  icon=('Railway tracks running into an open plain',
        'Two steel rails on wooden sleepers running straight from the foreground into a wide empty grassland toward '
        'distant blue mountains, a surveyor\'s wooden stake beside the line, the sky a hard orange sunset. Steel grey, '
        'grass ochre and sunset orange.'))

C(key='WORKSHOP_OF_THE_WORLD', name='Workshop of the World', era='INDUSTRIAL', tech='TECH_MACHINE_TOOLS', upkeep='LOW',
  anarchy=1,
  eff=[('YieldModifiers', (0, 4, 0)),
       ('iForeignTradeRouteModifier', 20),
       ('iExtraHealth', -1),
       ('PropertyManipulators', [('PROPERTY_AIR_POLLUTION', 4)])],
  flav=[('PRODUCTION', 5)],
  pedia="In 1851 Britain invited the nations to the Great Exhibition in Hyde Park, housed in Joseph Paxton's Crystal "
        "Palace of iron and glass; more than six million visits were paid to it in five and a half months. The host was "
        "then the workshop of the world. In the middle of the century it produced perhaps two thirds of the world's coal, "
        "half of its iron and half of its factory-made cotton cloth, and sold its goods on every continent. The price was "
        "paid in the towns. Friedrich Engels described the courts and cellars of Manchester in 1845, and cholera killed "
        "some 52,000 people in England and Wales in 1848 and 1849. The United States overtook Britain as the largest "
        "manufacturer around 1900 and kept that place until China passed it in 2010.",
  strategy="Make what the world buys: more production everywhere and richer trade routes with foreign cities. Smoke "
           "fouls the air of every city and the crowded factory towns are less healthy.",
  icon=('A great gear wheel before smoking chimneys',
        'One large black iron gear wheel in the foreground, and behind it a row of tall brick factory chimneys pouring '
        'grey smoke into a hazy yellow sky. Iron black, brick red and smoke grey.'))

C(key='GREAT_POWER_RIVALRY', name='Great-Power Rivalry', era='ATOMIC', tech='TECH_ROCKETRY', upkeep='LOW', anarchy=1,
  eff=[('CommerceModifiers', (-3, 6, 0, 3)),
       ('iMilitaryProductionModifier', 10),
       ('iAttitudeShareMod', -1)],
  flav=[('MILITARY', 3), ('SCIENCE', 3)],
  pedia="From 1947 to 1991 two powers each meant to stand first in the world. The United States and the Soviet Union "
        "competed in arms, alliances, science and sport, and every success of one was answered by the other. When "
        "Sputnik went into orbit on 4 October 1957, the United States created NASA within ten months and spent heavily "
        "on teaching science and engineering; less than twelve years after Sputnik two Americans walked on the Moon. "
        "Each side built up tens of thousands of nuclear warheads, the Soviet stock approaching forty thousand in the "
        "mid-1980s, and both spent a large share of their wealth on armed forces. The contest paid for rockets, computers "
        "and universities. It also brought the world to the edge of war, above all over Cuba in October 1962.",
  strategy="Stand first among the powers: more research, espionage and military production, paid for from the "
           "treasury. Two powers with this ambition distrust each other.",
  icon=('Two rockets climbing side by side',
        'Two slender rockets rising in parallel on columns of white exhaust against a dark blue sky, one painted red '
        'and one painted white with a blue band, both tilted slightly toward each other. Red, white and night blue.'))

C(key='HIGH_FRONTIER', name='The High Frontier', era='INFORMATION', tech='TECH_COMMERCIAL_SPACEFLIGHT', upkeep='LOW',
  anarchy=1,
  eff=[('UnitProductionModifiers', [(u, 20) for u in SPACE_SETTLERS]),
       ('iOtherAreaMaintenanceModifier', -15),
       ('iHomeAreaMaintenanceModifier', 10)],
  flav=[('GROWTH', 3), ('SCIENCE', 2)],
  pedia="In September 1974 the Princeton physicist Gerard K. O'Neill asked in Physics Today whether the surface of a "
        "planet is really the right place for an expanding industrial civilization. Cylinders kilometres long, spinning "
        "to give gravity and lit by mirrors, could hold whole towns near the stable points of the Earth-Moon system. "
        "They would be built from lunar soil hurled into space by an electric catapult, the mass driver, and their people "
        "would earn their living by building power satellites to send sunlight down to Earth. NASA ran summer studies "
        "of the idea at its Ames Research Center in 1975, 1976 and 1977, and his book The High Frontier found a wide "
        "readership. The colonies were not built in his lifetime. The conviction that industry and people belong in "
        "space outlived him.",
  strategy="Industry and people belong in space: space settlers are built faster and cities away from the home "
           "continent cost less to run. The old heartland pays more for its upkeep.",
  icon=('A long space cylinder with mirror panels',
        'A long silver cylinder habitat floating in black space, three long flat mirrors opened along its sides like '
        'petals and catching sunlight, the blue Earth small in the lower corner. Silver, black and sunlit gold.'))

C(key='HARVEST_OF_THE_SUN', name='Harvest of the Sun', era='TRANSHUMAN', tech='TECH_MEGASTRUCTURE_ENGINEERING',
  road='Swarm', upkeep='LOW', anarchy=2,
  eff=[('YieldModifiers', (0, 5, 0)),
       ('BuildingProductionModifiers', [('BUILDING_SWARM_COLLECTOR', 20), ('BUILDING_SWARM_RELAY', 20),
                                        ('BUILDING_DEEP_SPACE_MCKENDREE_CYLINDER', 20),
                                        ('BUILDING_SOLAR_DYSON_SPHERE', 20), ('BUILDING_SOLAR_MATRIOSHKA_BRAIN', 20),
                                        ('BUILDING_DYSON_SWARM_COORDINATOR', 20)]),
       ('CommerceModifiers', (-5, 0, -10, 0))],
  flav=[('PRODUCTION', 4), ('SCIENCE', 2)],
  pedia="The Earth catches about one part in two billion of the light the Sun pours out. In 1960 the physicist Freeman "
        "Dyson argued in the journal Science that a civilization whose needs kept growing would in time surround its "
        "star with collectors and live on its whole output, and that such a swarm would glow in the infrared, so that "
        "astronomers could search for one. He later stressed that he meant a loose swarm of bodies on independent "
        "orbits, since a solid shell around a star is mechanically impossible. In 1964 the Soviet astronomer Nikolai "
        "Kardashev ranked civilizations by the power they command: Type I that of a planet, Type II that of a star, "
        "Type III that of a galaxy. A people that makes the harvest of the Sun its purpose bends its whole industry to "
        "that end. Everything else waits.",
  strategy="Everything for the harvest of the Sun: more production everywhere and faster work on the swarm's "
           "collectors, relays, cylinders and great machines. Culture and the treasury are starved.",
  icon=('The Sun ringed by a swarm of golden collectors',
        'A bright yellow-white Sun in the centre, surrounded by many small golden hexagonal collectors on crossing '
        'orbits that form loose glittering rings, a few of them catching the light. Gold and white on deep black.'))

C(key='BEYOND_THE_CRADLE', name='Beyond the Cradle', era='TRANSHUMAN', tech='TECH_HZ_BEAMED_PROPULSION', road='Voyage',
  upkeep='LOW', anarchy=2,
  eff=[('BuildingProductionModifiers', [('BUILDING_HZ_WORLDSHIP_YARD', 20), ('BUILDING_HZ_SEEDSHIP_FITTING_DOCK', 20),
                                        ('BUILDING_HZ_STARSHADE_FLOTILLA', 20),
                                        ('BUILDING_HZ_SAILBEAM_ARRAY', 20), ('BUILDING_HZ_SOLAR_GRAVITATIONAL_LENS', 20)]),
       ('UnitProductionModifiers', [(u, 20) for u in WORLDSHIPS + SEEDSHIPS]),
       ('CommerceModifiers', (-10, 8, 0, 0))],
  flav=[('SCIENCE', 3), ('GROWTH', 2)],
  pedia="In 1911 the Russian schoolteacher Konstantin Tsiolkovsky, who had worked out the mathematics of the rocket, "
        "wrote in a letter that a planet is the cradle of reason, but one cannot live in the cradle forever. Even the "
        "nearest star is more than four light years away. The British Interplanetary Society's Project Daedalus, "
        "studied from 1973 to 1978, designed an uncrewed fusion probe that would reach Barnard's Star, about six light "
        "years away, in some fifty years at twelve percent of the speed of light. A ship carrying people would be slower "
        "still, and its crew would be born, live and die on the way. A civilization that makes the voyage its purpose "
        "spends its best engineers and much of its wealth on yards, telescopes and beams of light for ships whose "
        "arrival it will never see.",
  strategy="The outbound road comes first: worldships and seedships, their yard and dock, the sailbeam array and the great observatories are "
           "built faster, and research rises. Those who stay pay in gold for those who leave.",
  icon=('A light sail leaving a crescent Earth',
        'A thin crescent of the Earth curving like a cradle at the bottom, and above it a square silver light sail '
        'pushed outward by a pale violet beam toward a few distant stars. Silver, violet and deep space blue.'))

C(key='BIOPHILIA', name='Biophilia', era='TRANSHUMAN', tech='TECH_GAIA_ECOLOGY', road='Garden', upkeep='LOW', anarchy=2,
  eff=[('iExtraHealth', 2),
       ('iPopulationgrowthratepercentage', -10),
       ('iWorkerSpeedModifier', 25),
       ('BuildingProductionModifiers', [('BUILDING_TERRAFORMED_MARS', 20), ('BUILDING_TERRAFORMED_VENUS', 20),
                                        ('BUILDING_TERRAFORMED_LUNA', 20), ('BUILDING_BIOSPHERE_RESTORATION_AGENCY', 20),
                                        ('BUILDING_REWILDERNESS', 20)]),
       ('YieldModifiers', (0, -5, 0))],
  flav=[('GROWTH', 4), ('CULTURE', 1)],
  pedia="The psychoanalyst Erich Fromm used the word biophilia in 1964 for a love of all that is alive, the opposite of "
        "the pull toward destruction. Twenty years later the biologist Edward O. Wilson gave it a new meaning in his book "
        "Biophilia: an inborn tendency to attend to life and lifelike things, formed over the long ages in which human "
        "survival depended on them. A study published in Science in 1984 found that surgical patients whose windows "
        "looked onto trees went home sooner and needed fewer strong painkillers than those who faced a brick wall. A "
        "civilization that makes biophilia its purpose measures its success by the living world it keeps and restores: "
        "forests replanted, wild land given back, other worlds made green. It accepts less heavy industry as the price.",
  strategy="Life comes first: healthier and faster-growing cities, quicker workers and faster work on restoring "
           "the Earth and greening other worlds. Heavy industry is held back.",
  icon=('A green leaf whose veins draw a planet',
        'One broad fresh green leaf filling the frame, its veins drawing the outline of a round planet with continents, '
        'a drop of water on its tip. Leaf green, vein gold and sky blue.'))

C(key='LEAGUE_OF_PEACE', name='League of Peace', era='STELLAR', tech='TECH_HZ_INTERPLANETARY_FEDERALISM', road='Concord',
  upkeep='LOW', anarchy=2,
  eff=[('iTradeRoutes', 1),
       ('CommerceModifiers', (5, 0, 5, 0)),
       ('iAttitudeShareMod', 1),
       ('iWarWearinessModifier', 50),
       ('iMilitaryProductionModifier', -10)],
  flav=[('GOLD', 3), ('CULTURE', 2)],
  pedia="In 1795, the year Prussia made a separate peace with revolutionary France at Basel, Immanuel Kant published "
        "Toward Perpetual Peace, written in the form of a treaty with preliminary and definitive articles. Its second "
        "definitive article founds the law of nations on a federation of free states. Kant called it a league of peace, "
        "foedus pacificum, and set it apart from a peace treaty: a treaty ends one war, the league would end all wars "
        "for ever, without any state giving up its freedom to a world government. The idea passed into the League of "
        "Nations of 1920 and the United Nations of 1945. Among worlds separated by minutes or hours of light, where no "
        "capital can rule another, a league may be the only union possible. Its members trade, exchange envoys and keep "
        "small fleets.",
  strategy="Peace among the worlds: an extra trade route, more gold and culture, and warmer relations between members "
           "of the league. Fleets are built slowly and the people tire quickly of war.",
  icon=('An olive branch circling three small worlds',
        'A silver olive branch bent into a ring, and inside it three small planets of different colours, red, blue and '
        'ochre, joined by thin golden lines. Silver, gold and deep blue.'))

C(key='KEEPERS_OF_MEMORY', name='Keepers of Memory', era='STELLAR', tech='TECH_CULTURAL_EVOLUTION', road='Chronicle',
  upkeep='LOW', anarchy=2,
  eff=[('CommerceModifiers', (0, 0, 10, 0)),
       ('iGreatPeopleRateModifier', 10),
       ('BuildingProductionModifiers', [('BUILDING_10000_YEAR_CLOCK', 20), ('BUILDING_ENCYCLOPEDIA_GALACTICA', 20),
                                        ('BUILDING_TOTAL_HISTORY_ARCHIVE', 20), ('BUILDING_MUSEUM_OF_HUMANITY', 20),
                                        ('BUILDING_UNIVERSAL_LIBRARY', 20)]),
       ('iNumCitiesMaintenanceModifier', 15)],
  flav=[('CULTURE', 5)],
  pedia="A people can make memory its purpose. The Ptolemies of Egypt meant the Library of Alexandria to hold all the "
        "knowledge of the world; according to the physician Galen, books found on ships in the harbour were taken to "
        "the library and copied, and the library kept the originals. In 1972 the member states of UNESCO agreed to "
        "protect places of outstanding value to all humanity, and in 1992 UNESCO began its Memory of the World programme "
        "for documents; its register, first filled in 1997, holds manuscripts, maps, films and archives from every "
        "continent. The two Voyager probes launched in 1977 each carry a gold-plated record of the sounds and pictures "
        "of Earth. Keepers of memory spend on archives, museums and restorers what others spend on new cities.",
  strategy="Keep the memory of humankind: more culture, more great people and faster work on the great archives, "
           "libraries, museums and the Clock. Each new city is costlier to run.",
  icon=('A golden record before an archive arch',
        'A round gold-plated record disc standing upright in the opening of a tall stone archway lined with shelves of '
        'books and scrolls fading into the dark. Gold, warm stone and ink brown.'))


# ---------------------------------------------------------------------------------------------------------------- writer
# live tag order of CIV4CivicInfos.xml (round 7's order.py), so that diffs against the core file stay readable
ORDER = ['CivicOptionType', 'Type', 'Description', 'Civilopedia', 'Strategy', 'Button', 'TechPrereq', 'iAnarchyLength', 'Upkeep',
         'iAIWeight', 'iGreatPeopleRateModifier', 'iGreatGeneralRateModifier', 'iStateReligionGreatPeopleRateModifier',
         'iDistanceMaintenanceModifier', 'iNumCitiesMaintenanceModifier', 'iHomeAreaMaintenanceModifier',
         'iOtherAreaMaintenanceModifier', 'iCorporationMaintenanceModifier', 'iExtraHealth', 'iFreeExperience',
         'iWorkerSpeedModifier', 'iImprovementUpgradeRateModifier', 'iMilitaryProductionModifier',
         'iFreeUnitUpkeepMilitaryPopPercent', 'iHappyPerMilitaryUnit', 'iMaxConscript', 'iExpInBorderModifier',
         'iLargestCityHappiness', 'iCivicHappiness', 'iWarWearinessModifier', 'iFreeSpecialist', 'iTradeRoutes', 'bNoForeignTrade',
         'bNoCorporations', 'bNoForeignCorporations', 'iCivicPercentAnger', 'bStateReligion', 'bNoNonStateReligionSpread',
         'iStateReligionHappiness', 'iNonStateReligionHappiness', 'iStateReligionUnitProductionModifier',
         'iStateReligionBuildingProductionModifier', 'iStateReligionFreeExperience', 'YieldModifiers', 'CapitalYieldModifiers',
         'TradeYieldModifiers', 'CommerceModifiers', 'CapitalCommerceModifiers', 'SpecialistExtraCommerces',
         'SpecialistCommercePercentChanges', 'Hurrys', 'SpecialistValids', 'BuildingHappinessChanges', 'BuildingHealthChanges',
         'ImprovementYieldChanges', 'PropertyManipulators', 'bUpgradeAnywhere', 'iRevIdxLocal', 'iRevIdxNational',
         'iRevIdxSwitchTo', 'iRevReligiousFreedom', 'iRevLaborFreedom', 'iRevEnvironmentalProtection', 'iRevDemocracyLevel',
         'bCommunism', 'bCanDoElection', 'iNationalCaptureProbabilityModifier', 'iNationalCaptureResistanceModifier',
         'WeLoveTheKing', 'iAttitudeShareMod', 'UnitCombatProductionModifiers', 'BuildingProductionModifiers',
         'iForeignTradeRouteModifier', 'UnitProductionModifiers', 'CivicAttitudeChanges', 'iPopulationgrowthratepercentage',
         'iFreeUnitUpkeepCivilianPopPercent', 'Flavors', 'FreeSpecialistCounts']

YIELD3 = ('YieldModifiers', 'CapitalYieldModifiers', 'TradeYieldModifiers')
COMM4 = ('CommerceModifiers', 'CapitalCommerceModifiers', 'SpecialistExtraCommerces')
PAIRS = {  # tag -> (entry element, type element, value element)
    'BuildingHappinessChanges': ('BuildingHappinessChange', 'BuildingType', 'iHappinessChange'),
    'BuildingHealthChanges': ('BuildingHealthChange', 'BuildingType', 'iHealthChange'),
    'BuildingProductionModifiers': ('BuildingProductionModifier', 'BuildingType', 'iProductionModifier'),
    'UnitProductionModifiers': ('UnitProductionModifier', 'UnitType', 'iProductionModifier'),
    'UnitCombatProductionModifiers': ('UnitCombatProductionModifier', 'UnitCombatType', 'iProductionModifier'),
    'SpecialistValids': ('SpecialistValid', 'SpecialistType', 'bValid'),
    'FreeSpecialistCounts': ('FreeSpecialistCount', 'SpecialistType', 'iFreeSpecialistCount'),
    'Hurrys': ('Hurry', 'HurryType', 'bHurry'),
    'Flavors': ('Flavor', 'FlavorType', 'iFlavor'),
}


def xml_value(tag, v):
    """table value -> nested (tag, value) structure for emit()"""
    if tag in YIELD3:
        assert len(v) == 3, tag
        return [('iYield', x) for x in v]
    if tag in COMM4:
        assert len(v) == 4, tag
        return [('iCommerce', x) for x in v]
    if tag in PAIRS:
        ent, a, b = PAIRS[tag]
        return [(ent, [(a, t), (b, n)]) for t, n in v]
    if tag == 'PropertyManipulators':
        return [('PropertySource', [('PropertySourceType', 'PROPERTYSOURCE_CONSTANT'), ('PropertyType', p),
                                    ('GameObjectType', 'GAMEOBJECT_CITY'), ('RelationType', 'RELATION_ASSOCIATED'),
                                    ('iAmountPerTurn', n)]) for p, n in v]
    assert isinstance(v, (int, str)), (tag, v)
    return v


def emit(out, ind, tag, v):
    t = '\t' * ind
    if isinstance(v, list):
        out.append('%s<%s>' % (t, tag))
        for ctag, cval in v:
            emit(out, ind + 1, ctag, cval)
        out.append('%s</%s>' % (t, tag))
    else:
        out.append('%s<%s>%s</%s>' % (t, tag, v, tag))


def civic_tags(e):
    """All tags of one civic as an ordered list of (tag, table value)."""
    t = 'CIVIC_HZ_' + e['key']
    d = [('CivicOptionType', OPTION_NEW), ('Type', t), ('Description', 'TXT_KEY_' + t),
         ('Civilopedia', 'TXT_KEY_%s_PEDIA' % t), ('Strategy', 'TXT_KEY_%s_STRATEGY' % t),
         ('Button', 'Art/Interface/Buttons/Horizons/hz_civic_%s.dds' % e['key'].lower()),
         ('TechPrereq', e['tech'] or 'NONE')]
    if e['tech'] is None:
        # the default of the new category: nothing else at all
        assert not e['eff'] and not e['flav'] and e['upkeep'] is None and not e['anarchy'] and not e.get('ai')
        return d
    d.append(('iAnarchyLength', e['anarchy']))
    if e['upkeep']:
        d.append(('Upkeep', 'UPKEEP_' + e['upkeep']))
    if e.get('ai'):
        d.append(('iAIWeight', e['ai']))
    d += list(e['eff'])
    if e['flav']:
        d.append(('Flavors', [('FLAVOR_' + f, n) for f, n in e['flav']]))
    names = [k for k, _ in d]
    assert len(names) == len(set(names)), '%s: a tag twice' % t
    for k in names:
        assert k in ORDER, '%s: tag %s has no place in ORDER' % (t, k)
    d.sort(key=lambda kv: ORDER.index(kv[0]))
    return d


def civic_xml(e):
    out = ['\t\t<CivicInfo>']
    for tag, v in civic_tags(e):
        emit(out, 3, tag, xml_value(tag, v))
    out.append('\t\t</CivicInfo>')
    return out


# ---------------------------------------------------------------------------------------------------------------- short forms
def short(tag, v):
    s = {'iCivicHappiness': '%+d happy', 'iLargestCityHappiness': '%+d happy in the largest cities',
         'iDistanceMaintenanceModifier': 'distance maintenance %+d', 'iNumCitiesMaintenanceModifier': 'city-count maintenance %+d',
         'iHomeAreaMaintenanceModifier': 'home-area maintenance %+d', 'iOtherAreaMaintenanceModifier': 'other-area maintenance %+d',
         'iWarWearinessModifier': 'war weariness %+d', 'iMilitaryProductionModifier': 'military production %+d',
         'iGreatPeopleRateModifier': 'great people %+d', 'iStateReligionGreatPeopleRateModifier': 'state-religion great people %+d',
         'iExtraHealth': '%+d health', 'iWorkerSpeedModifier': 'workers %+d', 'iTradeRoutes': '%+d trade route',
         'iForeignTradeRouteModifier': 'foreign trade routes %+d', 'iAttitudeShareMod': 'attitude between holders %+d',
         'iStateReligionHappiness': '%+d happy with the state religion',
         'iPopulationgrowthratepercentage': 'food to grow %+d percent'}
    if tag in s:
        return s[tag] % v
    if tag in YIELD3:
        return {'YieldModifiers': 'yields', 'CapitalYieldModifiers': 'capital yields', 'TradeYieldModifiers': 'trade yields'}[tag] + \
            ' %s (F/P/C)' % '/'.join('%+d' % x if x else '0' for x in v)
    if tag in COMM4:
        return {'CommerceModifiers': 'commerce', 'CapitalCommerceModifiers': 'capital commerce',
                'SpecialistExtraCommerces': 'per specialist'}[tag] + ' %s (G/R/C/E)' % '/'.join('%+d' % x if x else '0' for x in v)
    if tag == 'PropertyManipulators':
        return ', '.join('%s %+d a turn' % (p.replace('PROPERTY_', '').lower().replace('_', ' '), n) for p, n in v)
    if tag in PAIRS:
        word = {'BuildingHappinessChanges': 'happy', 'BuildingHealthChanges': 'health', 'BuildingProductionModifiers': 'production',
                'UnitProductionModifiers': 'production', 'UnitCombatProductionModifiers': 'production'}[tag]
        names = [t.split('_', 1)[1].replace('_', ' ').title() for t, n in v]
        vals = set(n for t, n in v)
        if len(vals) == 1:
            return '%s: %+d %s' % (' / '.join(names), list(vals)[0], word)
        return '; '.join('%s %+d %s' % (nm, n, word) for nm, (t, n) in zip(names, v))
    return '%s %s' % (tag, v)


def summary(e):
    if e['tech'] is None:
        return '(default: no effect, no upkeep)'
    parts = [short(k, v) for k, v in e['eff']]
    if e.get('ai'):
        parts.append('AI weight %d' % e['ai'])
    return '; '.join(parts)


# ---------------------------------------------------------------------------------------------------------------- checks + main
def words(s):
    return len(s.split())


def sentences(s):
    return len(re.findall(r'[.!?](\s|$)', s))


def main():
    problems = []
    seen = set()
    for e in CIVICS:
        k = e['key']
        if k in seen:
            problems.append('duplicate key ' + k)
        seen.add(k)
        for label, s in (('name', e['name']), ('pedia', e['pedia']), ('strategy', e['strategy']), ('icon subject', e['icon'][0]),
                         ('icon brief', e['icon'][1])):
            if any(ord(ch) > 126 or ord(ch) < 32 for ch in s) or any(ch in s for ch in '%<>&'):
                problems.append('%s %s: bad character' % (k, label))
        if not 90 <= words(e['pedia']) <= 150:
            problems.append('%s pedia has %d words (90-150)' % (k, words(e['pedia'])))
        if re.search(r'\d', e['strategy']):
            problems.append('%s strategy has a digit' % k)
        if not 1 <= sentences(e['strategy']) <= 3:
            problems.append('%s strategy has %d sentences' % (k, sentences(e['strategy'])))
    if CIVICS[0]['tech'] is not None:
        problems.append('the first Purpose civic must be the tech-less default')
    if problems:
        print('PROBLEMS:')
        for p in problems:
            print('  ' + p)
        sys.exit(1)

    mod = os.path.join(VP, 'Modules', 'Horizons')
    txt = os.path.join(VP, 'XML', 'GameText', 'Modules', 'Horizons')
    for p in (mod, txt):
        if not os.path.isdir(p):
            os.makedirs(p)

    def write(path, lines):
        open(path, 'w', encoding='ascii', newline='\n').write('\n'.join(lines) + '\n')

    write(os.path.join(mod, 'Horizons_VP_CIV4CivicOptionInfos.xml'), [
        "<?xml version='1.0' encoding='UTF-8'?>",
        '<!-- Horizons module, batch VP (round 8 "Crescendo"): the new civic category Purpose -->',
        '<Civ4CivicOptionInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4GameInfoSchema.xml">',
        '\t<CivicOptionInfos>', '\t\t<CivicOptionInfo>', '\t\t\t<Type>%s</Type>' % OPTION_NEW,
        '\t\t\t<Description>TXT_KEY_%s</Description>' % OPTION_NEW, '\t\t</CivicOptionInfo>', '\t</CivicOptionInfos>',
        '</Civ4CivicOptionInfos>'])

    xml = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch VP (round 8 "Crescendo"): the %d civics of the new category Purpose (its default, '
           'Endurance, first; the last five serve the destinies) -->' % len(CIVICS),
           '<Civ4CivicInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4GameInfoSchema.xml">', '\t<CivicInfos>']
    for e in CIVICS:
        xml += civic_xml(e)
    xml += ['\t</CivicInfos>', '</Civ4CivicInfos>']
    write(os.path.join(mod, 'Horizons_VP_CIV4CivicInfos.xml'), xml)

    t = ["<?xml version='1.0' encoding='UTF-8'?>",
         '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
         'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']

    def text(k, v):
        t.extend(['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % v, '\t</TEXT>'])
    text('TXT_KEY_' + OPTION_NEW, OPTION_NAME)
    text('TXT_KEY_CIVICOPTION_ABBR_' + OPTION_KEY, OPTION_ABBR)
    for e in CIVICS:
        k = 'TXT_KEY_CIVIC_HZ_' + e['key']
        text(k, e['name'])
        text(k + '_PEDIA', e['pedia'])
        text(k + '_STRATEGY', e['strategy'])
    t.append('</Civ4GameText>')
    write(os.path.join(txt, 'Horizons_VP_CIV4GameText.xml'), t)

    rows = ['id\tkind\tsubject\tbrief']
    for e in CIVICS:
        rows.append('\t'.join(('hz_civic_' + e['key'].lower(), 'icon', e['icon'][0],
                               'Civic button for "%s" (category Purpose). %s One bold symbol, no text, readable at 48 pixels.'
                               % (e['name'], e['icon'][1]))))
    write(os.path.join(VP, 'art_VP.tsv'), rows)

    tab = ['name\ttype\tera\ttech\troad\tupkeep\tanarchy\teffects']
    for e in CIVICS:
        tab.append('\t'.join((e['name'], 'CIVIC_HZ_' + e['key'], e['era'].title(), e['tech'] or 'NONE', e['road'] or '-',
                              e['upkeep'] or '-', str(e['anarchy']), summary(e))))
    write(os.path.join(HERE, 'table_VP.txt'), tab)

    print('civics %d (Purpose); text keys %d; art rows %d' % (len(CIVICS), 2 + 3 * len(CIVICS), len(rows) - 1))
    for e in CIVICS:
        print('  %-22s %-11s %-34s %-7s pedia %3d w  strategy %2d w / %d s  | %s' % (
            e['name'], e['era'].title(), e['tech'] or 'NONE', e['upkeep'] or '-',
            words(e['pedia']), words(e['strategy']), sentences(e['strategy']), summary(e)))
    print('written: Horizons_VP_CIV4CivicOptionInfos.xml, Horizons_VP_CIV4CivicInfos.xml, Horizons_VP_CIV4GameText.xml, '
          'art_VP.tsv, _work\\table_VP.txt')


if __name__ == '__main__':
    main()
