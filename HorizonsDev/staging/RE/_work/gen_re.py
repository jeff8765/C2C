# -*- coding: ascii -*-
"""Generator for Horizons batch RE (round 11 "Grandeur"): the thread "the Feast" - festivals and exhibitions.

    python gen_re.py

ONE table (the data section below) holds every name, number and text of the batch. It writes:
  Modules\\Horizons\\Horizons_RE_CIV4BuildingInfos.xml        ordinary buildings (Earth and orbital), World Wonders, capstone
  XML\\GameText\\Modules\\Horizons\\Horizons_RE_CIV4GameText.xml   buildings and the four texts of each technology
  techs_RE.tsv, art_RE.tsv, rehome_RE.tsv, gp_names_RE.tsv, hints_RE.json
Edit here and re-run; never hand-edit the generated files. notes_RE.md is written by hand.
No units (the brief allows 0 to 2; notes_RE.md "Units" says why none).

Prices (ROUND11_GUIDE 4.2): read from content\\r11\\TECH_PLAN_R11.tsv (rows of round 11, thread RE) every run; a
technology not yet in the plan gets a PROVISIONAL cost_col = the middle cost_col of the live technologies of its draft
era, and one line "PROVISIONAL: <type>" is printed for it.

Switch: USE_TRADITION - the capstone's free promotion PROMOTION_HZ_TRADITION_FEAST (batch NA writes the promotion).
"""
import io, json, os, re, statistics, sys

USE_TRADITION = True     # wanted; switched off automatically below while no staged / installed file defines the promotion

HERE = os.path.dirname(os.path.abspath(__file__))
RE_DIR = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(RE_DIR))
MOD = os.path.dirname(HZ)
R11 = os.path.join(HZ, 'content', 'r11')
PLAN = os.path.join(R11, 'TECH_PLAN_R11.tsv')
DRAFT = os.path.join(R11, 'TECH_DRAFT_R11.tsv')
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs_r11_installed.json'), encoding='utf-8'))
COST_BASE = dict((int(k), v) for k, v in R['cost_base'].items())
EARTH = ['MAPCATEGORY_EARTH']
ORBITAL = ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_SOLAR_SYSTEM']    # "orbital building" of ROUND9_GUIDE 2
MULT = {'REG': 1, 'NW': 2, 'WW': 6}
THREAD = 'FEAST'
BATCH = 'RE'


def read_tsv(p):
    if not os.path.isfile(p):
        return []
    lines = io.open(p, encoding='utf-8').read().splitlines()
    head = lines[0].split('\t')
    return [dict(zip(head, l.split('\t'))) for l in lines[1:] if l.strip()]


def era_key(e):
    e = (e or '').strip().upper()
    return 'C2C_ERA_GALACTIC' if e == 'STELLAR' else (e if e.startswith('C2C_ERA_') else 'C2C_ERA_' + e)


def provisional_cols():
    """era -> middle cost_col of the era's live enabled technologies (cost_columns.tsv for core / r7, the r8 plan)."""
    cc = dict((r['type'], int(r['cost_col'])) for r in read_tsv(os.path.join(HZ, 'content', 'r7', 'cost_columns.tsv')))
    for r in read_tsv(os.path.join(HZ, 'content', 'r8', 'TECH_PLAN_R8.tsv')):
        cc.setdefault(r['type'], int(r['cost_col']))
    by = {}
    for r in read_tsv(os.path.join(R11, 'research', 'save_techs.tsv')):
        if r.get('enabled') == '1' and r['Type'] in cc:
            by.setdefault(r['era'], []).append(cc[r['Type']])
    return dict((e, int(statistics.median_low(sorted(v)))) for e, v in by.items())


def plan_rows():
    """Type -> {name, era, cost_col, x, state, or, and, required_by} for the thread's `must` technologies.

    A technology with a round-11 row of thread RE in TECH_PLAN_R11.tsv takes the plan's values (state 'plan'); one
    without (the plan is still being built, or dropped it) keeps the draft row with a PROVISIONAL cost_col (state
    'draft'). A placed `spare` row of the thread joins the list and must then get texts and a building."""
    plan = dict((r['type'], r) for r in read_tsv(PLAN) if r.get('round') == '11' and r.get('thread') == BATCH)
    rows, provisional = {}, []
    prov = provisional_cols()
    for r in read_tsv(DRAFT):
        if r.get('batch') != BATCH:
            continue
        t = r['type']
        if t in plan:
            q = plan[t]
            rows[t] = dict(name=q['name'], era=era_key(q['era']), cost_col=int(q['cost_col']), x=float(q['x_new']),
                           state='plan', orp=q.get('or', ''), andp=q.get('and', ''), req=q.get('required_by', ''))
        elif r.get('priority') == 'must':
            e = era_key(r['era'])
            rows[t] = dict(name=r['name'], era=e, cost_col=prov[e], x=float(prov[e]), state='draft',
                           orp=r.get('from', ''), andp=r.get('also', ''), req=r.get('to', ''))
            provisional.append(t)
    src = 'plan' if not provisional else ('draft' if len(provisional) == len(rows) else 'plan + draft')
    return rows, provisional, src


PLAN_RE, PROVISIONAL, PLAN_SOURCE = plan_rows()


def tradition_known():
    """PROMOTION_HZ_TRADITION_FEAST is written by batch NA (guide 3.1); emit the block only once a file defines it."""
    want = '<Type>PROMOTION_HZ_TRADITION_%s</Type>' % THREAD
    for root in (os.path.join(HZ, 'staging', 'NA'), os.path.join(MOD, 'Assets', 'Modules', 'Horizons')):
        for d, _, fs in os.walk(root):
            for f in fs:
                if f.endswith('PromotionInfos.xml') and want in io.open(os.path.join(d, f), encoding='utf-8',
                                                                         errors='replace').read():
                    return True
    return False


TRADITION_KNOWN = tradition_known()


def cost(tech, kind):
    """The mod's cost table at the technology's cost_col, x1 / x2 / x6 (house rule)."""
    return COST_BASE[PLAN_RE[tech]['cost_col']] * MULT[kind]


# ------------------------------------------------------------------ XML value helpers (RD / CO pattern)
def trim(vals):
    vals = list(vals)
    while vals and vals[-1] == 0:
        vals.pop()
    return vals


def commerce(g=0, r=0, c=0, e=0):            # gold, research, culture, espionage
    return ('list', 'iCommerce', trim([g, r, c, e]))


def blist(items):
    return ('raw', [('BuildingType', b) for b in items])


def gbec(pairs):
    return ('raw', [('BuildingExtraCommerce', [('BuildingType', b), ('CommerceChanges', commerce(*c))]) for b, c in pairs])


def bhappy(pairs):
    return ('raw', [('BuildingHappinessChange', [('BuildingType', b), ('iHappinessChange', h)]) for b, h in pairs])


def amount(pairs):
    return ('raw', [('PrereqBuilding', [('BuildingType', b), ('iNumBuildingNeeded', n)]) for b, n in pairs])


def flavors(pairs):
    return ('raw', [('Flavor', [('FlavorType', 'FLAVOR_' + f), ('iFlavor', n)]) for f, n in pairs])


def props(pairs):
    return ('raw', [('PropertySource', [('PropertySourceType', 'PROPERTYSOURCE_CONSTANT'), ('PropertyType', 'PROPERTY_' + p),
                                        ('iAmountPerTurn', a)]) for p, a in pairs])


def pop_gate(n):
    """the ONE-TIME big-city gate: population greater than n (PRIMER 4.1)"""
    return ('ConstructCondition', [('Greater', [('AttributeType', 'ATTRIBUTE_POPULATION'), ('Constant', n)])])


def culture_doubling():
    return [('CommerceChangeDoubleTimes', commerce(0, 0, 1000))]


NY, CF, CS, PG, WE, ME, SF = ('TECH_HZ_NEW_YEAR_FESTIVALS', 'TECH_HZ_CIVIC_FESTIVALS', 'TECH_HZ_CARNIVAL_SEASON',
                              'TECH_HZ_PLEASURE_GARDENS', 'TECH_HZ_WORLD_EXHIBITIONS', 'TECH_HZ_MEGA_EVENTS',
                              'TECH_HZ_STATION_FESTIVALS')

# ====================================================================================== THE TABLE
# ---------------------------------------------------------------- technologies
# type: (advisor, flavors, effect, quote_source, pedia, quote, strategy, icon brief)
TECHS = {}
TECHS[NY] = (
    'ADVISOR_CULTURE', 'FLAVOR_CULTURE:4;FLAVOR_RELIGION:3;FLAVOR_GROWTH:1', 'iHappiness:1',
    'Nabonidus Chronicle (ABC 7), year 9, col. ii 10-11, translation as published by livius.org ("ABC 7 (Nabonidus '
    'Chronicle)", read 2026-11-28) - an epigraph from a primary document',
    "In the old cities of the Near East the turn of the year was the greatest festival of all, and it renewed the bond "
    "between the gods, the king and the people. Babylon kept the Akitu in the spring month of Nisannu: for twelve days "
    "the statues of the gods came to the city, Marduk was carried out in procession to the Akitu house beyond the walls, "
    "and on the fifth day the high priest struck the king to humble him; the king's tears were read as a good omen for "
    "the coming year. Without the king there was no festival, and the chronicle of Nabonidus notes year after year that "
    "the Akitu did not take place while he stayed away at Tema in Arabia. At Thebes in Egypt the Opet festival carried "
    "the barques of Amun, Mut and Khons from Karnak to Luxor to renew the divine power of kingship; it lasted eleven days "
    "under Thutmose III and twenty-seven by the end of the reign of Ramesses III. Nowruz, the new day of the spring "
    "equinox, is still celebrated by many peoples from Iran to Central Asia.",
    '"The king, in the month Nisanu, to Babylon did not come. Nabu did not come to Babylon. Bel did not come out. The '
    'Akitu festival did not take place." - Nabonidus Chronicle',
    "New Year Festivals bring the Akitu House, which makes a city happier and adds culture, and the Avenue of Sphinxes, "
    "a wonder of the procession.",
    'A tall golden-horned divine statue on a carrying pole, borne under a canopy past a blue glazed-brick gate. Lapis blue, '
    'gold and sand.')
TECHS[CF] = (
    'ADVISOR_CULTURE', 'FLAVOR_CULTURE:5;FLAVOR_RELIGION:2;FLAVOR_GOLD:1', '',
    'Thucydides, History of the Peloponnesian War 2.38 (Funeral Oration of Pericles), translated by Richard Crawley '
    '(1874); text: Fordham Ancient History Sourcebook, "Pericles\' Funeral Oration", read 2026-11-28',
    "The cities of the Greek and Roman world honoured their gods, and themselves, on fixed days of the civic calendar. "
    "From 566 BC Athens held the Panathenaia, with a great procession to the Acropolis and contests whose winners took "
    "home painted amphorae full of olive oil. At the City Dionysia in spring, tragedies were performed in competition "
    "from about 534 BC, when tradition names Thespis as the first victor, and comedies from the 480s BC. Rich citizens "
    "paid for the choruses as a public duty, and a public fund, the theorikon, helped poorer citizens to pay for their "
    "seats, so that the whole citizen body could take part. Rome's calendar filled with ludi, games given by the "
    "magistrates in honour of the gods, with chariot races, plays and shows that by the end of the Republic took up "
    "many days of every year. The civic festival made the city visible to itself, and drama, sport and public "
    "building all grew up inside it.",
    '"We celebrate games and sacrifices all the year round, and the elegance of our private establishments forms a '
    'daily source of pleasure and helps to banish the spleen." - Pericles, in Thucydides',
    "Civic Festivals bring the Theoric Fund, which makes a city happier and adds culture at a small cost in gold.",
    'A painted black-figure amphora showing a running athlete, with a sprig of olive beside it. Terracotta orange, black '
    'and olive green.')
TECHS[CS] = (
    'ADVISOR_CULTURE', 'FLAVOR_CULTURE:4;FLAVOR_GOLD:3;FLAVOR_RELIGION:1', '',
    'Johann Wolfgang von Goethe, "Das Roemische Karneval" (1789; part of the Italienische Reise), first sentence: "Das '
    'Roemische Karneval ist ein Fest, das dem Volke eigentlich nicht gegeben wird, sondern das sich das Volk selbst '
    'gibt." (German text: projekt-gutenberg.org, Italienische Reise, read 2026-11-28); English translation by the author '
    'of this batch',
    "In the Christian towns of medieval Europe the weeks before the fast of Lent became a season of feasting and "
    "licence, when the ordinary order of things could be turned upside down for a while. A document of the Doge Vitale "
    "Falier of 1094 is the first in Venice to use the word carnival, and in 1296 the Senate of the Republic declared the "
    "day before Lent a public holiday. Masks let people of every rank mingle unknown, and the Great Council had to make "
    "it a crime for masked people to throw scented eggs; the mask makers of Venice received a statute of their own in "
    "1436. In Nuremberg the masked runners of the Schembartlauf paraded from 1449 until the festival was banned in 1539. "
    "Youth societies, guilds and companies of fools elected mock kings and abbots, staged parades and farces and mocked "
    "the powerful within limits the authorities tolerated. Pieter Bruegel the Elder painted the season in 1559 as The "
    "Fight Between Carnival and Lent, and in Venice carnival grew into a season of theatre and music.",
    '"The Roman Carnival is a festival that is not really given to the people, but one that the people give '
    'themselves." - Johann Wolfgang von Goethe',
    "Carnival Season brings the Mask Makers' Guild and the Abbey of Misrule, which make cities happier, and the "
    "Compagnie della Calza, the National Wonder of the Feast.",
    'A white Venetian carnival mask with gilded edges and a black tricorn hat above it. White, gold and deep crimson.')
TECHS[PG] = (
    'ADVISOR_CULTURE', 'FLAVOR_CULTURE:4;FLAVOR_GOLD:3;FLAVOR_GROWTH:1', '',
    'Samuel Pepys, diary, 28 May 1667 (visit to Fox-hall, i.e. Vauxhall); wording verified verbatim by the reviewer '
    '(2026-11-28) on en.wikisource.org "Diary of Samuel Pepys/1667/May"',
    "In the cities of the seventeenth and eighteenth centuries pleasure became a business: anyone who could pay at the "
    "gate could walk at night in a garden of lamps, music and fireworks. London led. The New Spring Garden at Vauxhall, "
    "on the south bank of the Thames, was open before 1660 and Samuel Pepys walked there in the 1660s; from 1728 its "
    "proprietor Jonathan Tyers made it a garden of lit walks, supper boxes and an orchestra. Ranelagh Gardens in Chelsea "
    "opened in 1742 around a great round hall, the Rotunda, where the boy Mozart was engaged to play in June 1764. In "
    "1749 a rehearsal of Handel's Music for the Royal Fireworks at Vauxhall drew a reported twelve thousand people. "
    "Vienna's emperor Joseph II opened the Prater to the public in 1766, and in 1843 the Tivoli Gardens opened in "
    "Copenhagen. Pleasure gardens mixed classes and sexes in public, set the fashion for concerts in the open air, and "
    "were the ancestors of the amusement park.",
    '"...to hear the nightingale and other birds, and here fiddles, and there a harp, and here a Jew\'s trump, and '
    'here laughing, and there fine people walking, is mighty divertising." - Samuel Pepys',
    "Pleasure Gardens bring the Pleasure Ground, which makes a city happier and earns gold and culture, and Vauxhall "
    "Gardens.",
    'A burst of fireworks over a tree-lined garden walk hung with small glowing lamps. Night blue, gold sparks and '
    'leaf green.')
TECHS[WE] = (
    'ADVISOR_ECONOMY', 'FLAVOR_GOLD:4;FLAVOR_CULTURE:3;FLAVOR_PRODUCTION:2', 'iGlobalTradeModifier:5',
    'Albert, Prince Consort, speech at the Mansion House, London, 21 March 1850 (The Principal Speeches and Addresses of '
    'H.R.H. the Prince Consort, John Murray, 1862, pp. 109-110); text: en.wikiquote.org "Albert, Prince Consort", '
    'read 2026-11-28; the reviewer confirmed there that the passage is cited to this Mansion House speech',
    "In the industrial age nations put their machines, materials and arts on show to the world. France held national "
    "exhibitions of its industry from the end of the eighteenth century, but the first to invite every nation was the Great Exhibition of the Works "
    "of Industry of All Nations, held in Hyde Park, London, from 1 May to 15 October 1851 in the Crystal Palace of iron "
    "and glass designed by Joseph Paxton. About six million visits were counted, and its surplus helped to found the "
    "museums of South Kensington. Paris answered with universal exhibitions in 1855, 1867, 1878, 1889, when the Eiffel "
    "Tower was built as their entrance, and 1900; Vienna, Philadelphia, Melbourne and Chicago held their own, and "
    "Chicago's of 1893 gave the world the Ferris wheel. Exhibitions brought inventions such as the telephone and "
    "electric light before a wide public, fed the rivalry of nations and drew crowds by railway and steamship. In 1928 "
    "a convention signed in Paris created an international bureau to regulate them.",
    '"Nobody who has paid any attention to the peculiar features of our present era will doubt for a moment that we are '
    'living at a period of most wonderful transition..." - Prince Albert, 1850',
    "World Exhibitions bring the Exhibition Hall and the Royal Exhibition Building, and make foreign trade a little "
    "richer.",
    'A great arched hall of iron and glass with flags along its roof ridge. Pale glass blue, iron grey and red.')
TECHS[ME] = (
    'ADVISOR_ECONOMY', 'FLAVOR_GOLD:4;FLAVOR_CULTURE:4', '',
    'Official theme of the Japan World Exposition, Osaka, 1970 ("Progress and Harmony for Mankind"; en.wikipedia.org '
    '"Expo \'70", read 2026-11-28) - an epigraph from a primary document',
    "From the 1960s some events grew too big for one place to stage alone: they were planned for years, built new "
    "districts, railways and airports, and were watched all over the world. The Tokyo Olympics of 1964 were the first "
    "Games relayed abroad by communications satellite, and the Tokaido Shinkansen, the first high-speed railway, opened "
    "on 1 October, nine days before they began. Expo 67 in Montreal, under the theme Man and His World taken from a book "
    "by Antoine de Saint-Exupery, counted about 55 million visits, and Expo 70 in Osaka about 64 million, the largest "
    "attendance of any world exhibition of the century. Such events changed their host cities for decades, and their "
    "costs, debts and displaced residents became a subject of public argument. Gatherings of faith could be larger "
    "still: the Kumbh Mela, the Hindu pilgrimage held in turn at Prayagraj, Haridwar, Nashik and Ujjain, where its "
    "tradition holds that drops of the nectar of immortality fell to Earth, was inscribed by UNESCO as an intangible "
    "heritage of humanity in 2017.",
    '"Progress and Harmony for Mankind." - Theme of Expo 70, Osaka, 1970',
    "Mega-Events bring the Organising Committee and the Tower of the Sun, which make cities happier and draw visitors.",
    'A tall white tower with a golden sun face at its top, rising through a lattice roof. White, gold and sky blue.')
TECHS[SF] = (
    'ADVISOR_GROWTH', 'FLAVOR_GROWTH:4;FLAVOR_CULTURE:4;FLAVOR_SCIENCE:1', '',
    'Robert Falcon Scott, journal, Cape Evans, Midwinter Day 1911 (Scott\'s Last Expedition, vol. 1, ch. XI, 1913); '
    'wording verified verbatim by the reviewer (2026-11-28) on en.wikisource.org "Scott\'s Last Expedition/Volume '
    '1/Chapter 11"; third-quarter phenomenon: Kanas, Gushin and Yusupova, Aerosp Med Hum Perform 92 (2021) 689-691, '
    'abstract (PubMed 34503622)',
    "People who live for months cut off from the world, in polar stations, submarines and spacecraft, have learned to "
    "mark time with festivals of their own. Antarctic expeditions keep Midwinter Day at the southern solstice: the men "
    "of Scott's Discovery held a midwinter festival in deliberate imitation of Christmas in June 1902, and the "
    "expeditions after them, Scott's second at Cape Evans in 1911 among them, kept the day with feasts, decorations and "
    "performances. Stations still keep it with a great dinner, and the wintering crews exchange greetings across the "
    "continent. Students of isolated groups noticed that morale tends to sink after the middle of a long stay; in 1991 "
    "Bechtel and Berning proposed this third-quarter phenomenon, and later studies of long missions have tested it. The "
    "Mars-500 crew lived 520 days in a sealed module in Moscow, from June 2010 to November 2011, to learn how a crew "
    "bound for Mars would bear the isolation. A habitat that has no seasons will need a calendar of feasts of its "
    "own, and the days that hold its people together.",
    '"If good will and happy fellowship count towards success, very surely shall we deserve to succeed." - Robert '
    'Falcon Scott, Midwinter 1911',
    "Station Festivals bring the Habitat Festival Hall and the Midwinter Wardroom, which keep the citizens of orbital "
    "cities content.",
    'A long table set for a feast inside a curved habitat ring, paper garlands overhead and stars in the window. Warm '
    'gold, white and deep space blue.')

# ---------------------------------------------------------------- buildings
# key = Type without BUILDING_; kind REG / NW / WW; sizes = iCost Size/Count/Materials/Complexity
SPEC = []


def B(**k):
    SPEC.append(k)


# ------------------------------------------------------------------ New Year Festivals (Ancient)
B(key='HZ_AKITU_HOUSE', kind='REG', name='Akitu House', tech=NY, adv='ADVISOR_CULTURE',
  sizes=(1, 1, 1, 1), gates=[],
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(0, 0, 2))], props=[('TOURISM', 2)],
  flav=[('CULTURE', 3), ('RELIGION', 2)],
  neighbours='Rhapsodes\' Hall (cost_col 31: +1 happiness, +2 culture), Royal Hunting Park (31: +1, +2 culture), '
             'Fortune Teller (30: +1)',
  summary='+1 happiness, +2 culture, +2 tourism per turn',
  pedia="The Akitu house, bit akiti in Akkadian, stood outside the walls of a Mesopotamian city among gardens, at the "
        "end of a processional road. At the New Year the statue of the city's god was carried out of its temple and "
        "through the gates to it, escorted by the king, the priests and the statues of visiting gods, and the god's "
        "stay there and solemn return marked the renewal of the world and of the king's rule. At Babylon the procession "
        "left through the Ishtar Gate along the Processional Way, lined with glazed bricks showing lions. Uruk, Ashur and "
        "Nineveh had Akitu houses of their own, and the Assyrian king Sennacherib built a new one outside the walls of "
        "Ashur early in the seventh century BC.",
  strategy="The house where the city's god spent the festival makes this city happier and adds culture and visitors. "
           "Several Akitu Houses are needed for the Compagnie della Calza.",
  icon='A low mud-brick shrine in a palm garden at the end of a straight processional road. Mud brown, palm green and '
       'lapis blue.',
  splash=None)

B(key='HZ_AVENUE_OF_SPHINXES', kind='WW', name='Avenue of Sphinxes', tech=NY, adv='ADVISOR_CULTURE',
  sizes=(2, 0, 1, 2), gates=[pop_gate(4), ('bRiver', 1), ('PrereqInCityBuildings', blist(['BUILDING_HZ_AKITU_HOUSE']))],
  eff=[('CommerceChanges', commerce(0, 0, 3))] + culture_doubling() + [('iHappiness', 2), ('iAreaHappiness', 1)],
  gp=('UNIT_PROPHET', 2), props=[('TOURISM', 3)], flav=[('CULTURE', 5), ('RELIGION', 3)], nuke=True,
  summary='+3 culture (doubles), +2 happiness, +1 happiness in every city of the continent, Great Prophet points; '
          'needs pop 5, a river and an Akitu House',
  pedia="The road of sphinxes that joins the temples of Karnak and Luxor at Thebes, the modern Luxor, runs for about "
        "2.7 kilometres. Its present form was completed under the pharaoh Nectanebo I of the Thirtieth Dynasty, who "
        "reigned from 380 to 362 BC, along a far older way of procession, and more than a thousand statues are known "
        "from it, most of them sphinxes, with rams near Karnak. It was the road of the Opet festival, when the barques "
        "of Amun, Mut and Khons were carried from Karnak to Luxor with music, dancers and offerings to renew the divine "
        "power of kingship. Buried and built over for centuries, the avenue was excavated over several decades and "
        "reopened with a great procession on 25 November 2021.",
  strategy="The road of the Opet procession makes this city and every city of its continent happier and brings lasting "
           "culture and Great Prophets. It needs a river and an Akitu House.",
  icon='A long straight avenue lined on both sides with crouching stone sphinxes, a temple pylon at its end. Sandstone '
       'gold, blue sky and palm green.',
  splash='Thebes in the fourth century BC during the Opet festival: a long straight avenue lined with crouching '
         'sandstone sphinxes leads to the pylon of Luxor temple; priests in white linen carry a gilded boat-shaped shrine '
         'on poles, followed by musicians, dancers and a crowd with palm fronds. Golden stone, deep blue sky, green palms '
         'and the glint of the Nile.')

# ------------------------------------------------------------------ Civic Festivals (Classical)
B(key='HZ_THEORIC_FUND', kind='REG', name='Theoric Fund', tech=CF, adv='ADVISOR_CULTURE',
  sizes=(1, 1, 1, 1), gates=[],
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(-1, 0, 2))], props=[('TOURISM', 2)],
  flav=[('CULTURE', 3), ('GOLD', 1)],
  neighbours='Ballroom (cost_col 40: +1 happiness, +2 culture), Odeon (40: +2, +2 culture), Theatre (39: +2), '
             'Plaza (39: +1)',
  summary='+1 happiness, +2 culture, -1 gold, +2 tourism per turn',
  pedia="In classical Athens the state helped its citizens to attend the festivals. The theorikon, the theoric fund, "
        "gave poorer citizens the price of a seat in the theatre at the great festivals, and its money was also spent "
        "on sacrifices and public entertainments. Ancient writers disagreed over who began it: Plutarch named Pericles, "
        "Aristotle's school named the politician Agyrrhius, and in the middle of the fourth century BC the fund was in "
        "the hands of Eubulus, who made it the centre of the city's finances. When Athens needed money for war against "
        "Philip of Macedon, Demosthenes urged that the festival money be spent on the army instead. The quarrel shows "
        "how much the festival meant to a democracy: to take part in it was a right of the citizen.",
  strategy="Paying the poor's seats at the festival makes this city happier and adds culture, at a small cost in gold. "
           "Several Theoric Funds are needed for the Compagnie della Calza, which adds to their culture.",
  icon='A small bronze box of silver coins beside a stone theatre ticket token stamped with a letter. Bronze, silver and '
       'warm marble.',
  splash=None)

# ------------------------------------------------------------------ Carnival Season (Medieval)
B(key='HZ_MASK_MAKERS_GUILD', kind='REG', name="Mask Makers' Guild", tech=CS, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1), gates=[],
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(2, 0, 1))], props=[('CRIME', 2), ('TOURISM', 2)],
  flav=[('GOLD', 3), ('CULTURE', 2)],
  neighbours='Playing Card Maker (cost_col 49: +1 happiness, +2 gold, +1 culture), Royal Tournament (49: +2), Organ '
             'Hall (49: +1)',
  summary='+1 happiness, +2 gold, +1 culture, +2 crime and +2 tourism per turn',
  pedia="The mask makers of Venice, the mascareri, received a statute of their own on 10 April 1436, a sign of how great "
        "the trade in carnival masks had grown. They shaped masks of papier-mache and leather on moulds, painted and "
        "gilded them, and sold them for the long carnival season and for the feasts of the Republic. Masks hid rank as "
        "well as faces, so that noble and servant could meet in the street on equal terms, and the bauta, a white face "
        "that let the wearer eat and drink, worn with a black cloak and a three-cornered hat, became almost the uniform "
        "of eighteenth-century Venice. The Republic passed law after law against crimes committed in masks, and after "
        "its fall in 1797 the carnival was banned outright. It was revived in 1979.",
  strategy="Masks for the carnival season make this city happier and earn gold and a little culture, though crime "
           "hides behind them. Several Mask Makers' Guilds are needed for the Compagnie della Calza.",
  icon='A workbench with a row of unpainted white masks on moulds and one finished gilded mask in front. White, gold '
       'and warm wood.',
  splash=None)

B(key='HZ_ABBEY_OF_MISRULE', kind='REG', name='Abbey of Misrule', tech=CS, adv='ADVISOR_CULTURE',
  sizes=(1, 1, 1, 1), gates=[],
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(0, 0, 2))], props=[('CRIME', -3)],
  flav=[('CULTURE', 3), ('GROWTH', 1)],
  neighbours='Organ Hall (cost_col 49: +1 happiness, +5 culture), Fraternity House (48: +1, +3 culture), Royal '
             'Tournament (49: +2)',
  summary='+1 happiness, +2 culture, -3 crime per turn',
  pedia="In the towns of late medieval and early modern Europe the young unmarried men formed festive societies, often "
        "called abbeys and led by a mock abbot, prince or king. At carnival they paraded in costume, staged farces and "
        "mocked the follies of their neighbours, and with the rough music of the charivari they shamed couples who broke "
        "the customs of the community, such as old men who married young brides. Scotland had its Abbot of Unreason and "
        "England its Lords of Misrule, chosen to preside over the Christmas revels. Historians have argued that this "
        "licence also upheld the rules of the community it mocked, letting off pressure that might otherwise have "
        "burst. For a long time the authorities tolerated such societies, and in the end they suppressed them.",
  strategy="A festive society of the young makes this city happier, adds culture and keeps its youths' mischief within "
           "bounds, so crime falls.",
  icon='A young man in a jester\'s hood wearing a paper bishop\'s mitre and holding a ladle as a crozier. Motley red and '
       'yellow, white and black.',
  splash=None)

# the capstone's Type is fixed by the guide (3.1): BUILDING_HZ_CAPSTONE_FEAST; the display name is ours
B(key='HZ_CAPSTONE_FEAST', kind='NW', name='Compagnie della Calza', tech=CS, adv='ADVISOR_CULTURE',
  sizes=(1, 0, 0, 1),
  # review r11-rev-t4: bForceNoPrereqScaling as round 8's CAPSTONE_BELL (the 2 + 2 + 2 stay on the Giant map)
  gates=[('PrereqAmountBuildings', amount([('BUILDING_HZ_AKITU_HOUSE', 2), ('BUILDING_HZ_THEORIC_FUND', 2),
                                           ('BUILDING_HZ_MASK_MAKERS_GUILD', 2)])),
         ('bForceNoPrereqScaling', 1)],
  # review r11-rev-t4: trimmed to the capstone rule EXACTLY: 1.5 x own iCost 760 x Medieval median 6.71 / 1000 = 7.65;
  # now 7.9 (every Akitu House and Theoric Fund +1 culture, tourism 5; was 30.2 with the player-wide happiness line on
  # every Theoric Fund, own culture and Great Artist points). The author's verifier counted the prerequisites.
  # integration r11 (DECISIONS_R11 23): investment = own 760 + 2 x 200 + 2 x 280 + 2 x 380 = 2480; target 1.5 x 2480 x
  # 6.71 / 1000 = 25.0; both strengthening lines +1 -> +3 culture, tourism 5 -> 20: value 24.4
  eff=[('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_AKITU_HOUSE', (0, 0, 3)),
                                               ('BUILDING_HZ_THEORIC_FUND', (0, 0, 3))]))],
  props=[('TOURISM', 20)], flav=[('CULTURE', 5), ('GOLD', 2)], nuke=False,
  tradition=True,
  summary='capstone: every Akitu House and every Theoric Fund +3 culture, +20 tourism per turn, the Feast\'s tradition '
          'for units trained here; needs 2 Akitu Houses, 2 Theoric Funds and 2 Mask Makers\' Guilds (not scaled with '
          'the map)',
  pedia="The Compagnie della Calza, the companies of the hose, were clubs of young Venetian noblemen that organised the "
        "festivities of the city in the fifteenth and sixteenth centuries. Each company had its own name, such as the "
        "Accesi or the Sempiterni, and its members wore its colours and device embroidered on one leg of their hose. "
        "For the carnival, for the weddings of their members and for the visits of princes they staged banquets, "
        "regattas, masquerades and plays, and they hired the leading writers, painters and architects of the day: "
        "Pietro Aretino's comedy La Talanta was played for the Sempiterni in 1542 with scenery by Giorgio Vasari, and "
        "Andrea Palladio built a temporary wooden theatre for one of the companies. They turned the carnival into a "
        "season of designed spectacle.",
  strategy="The National Wonder of the Feast: every Akitu House and Theoric Fund you own adds culture, and units "
           "trained here carry the Feast's tradition. It needs several Akitu Houses, Theoric Funds and Mask Makers' "
           "Guilds.",
  icon='A young Venetian nobleman in a short cloak, one leg of his hose striped in two bright colours with an embroidered '
       'badge. Crimson, gold and green.',
  splash='Venice in carnival about 1520: on the Grand Canal a decorated barge carries young noblemen in short cloaks, '
         'each with one leg of his hose in the striped colours of his company; masked crowds watch from gondolas and '
         'from the balconies of Gothic palaces hung with carpets, and a temporary stage rises on a raft. Crimson, gold, '
         'green water and pale marble.')

# ------------------------------------------------------------------ Pleasure Gardens (Renaissance)
B(key='HZ_PLEASURE_GROUND', kind='REG', name='Pleasure Ground', tech=PG, adv='ADVISOR_CULTURE',
  sizes=(1, 1, 1, 1), gates=[],
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(2, 0, 2))], props=[('TOURISM', 3)],
  flav=[('CULTURE', 3), ('GOLD', 2)],
  neighbours='Agricultural Show Ground (cost_col 59: +1 happiness, +1 gold, +2 culture), Pinball Arcade (59: +1), '
             'Hotel (58: +3), Zoo (58: +1)',
  summary='+1 happiness, +2 gold, +2 culture, +3 tourism per turn',
  pedia="A pleasure ground was a garden laid out for walking and amusement rather than for crops, and in the eighteenth "
        "century the name went to the commercial gardens that any visitor could enter for a fee. London had many of "
        "them, among them Marylebone Gardens and Cuper's Gardens, and provincial towns copied them. They offered gravel "
        "walks under trees hung with lamps, a band in a raised orchestra, supper boxes painted with scenes, cascades "
        "and transparent pictures lit from behind, and on gala nights fireworks. The entrance was cheap enough for "
        "shopkeepers and apprentices, and the mixed crowd was part of the attraction and of the gardens' bad name. In "
        "Dublin Bartholomew Mosse paid for his lying-in hospital with the profits of the gardens he laid out beside it.",
  strategy="A garden of lamps, music and fireworks makes this city happier and earns gold, culture and visitors.",
  icon='A gravel garden walk under trees strung with small oil lamps, a little domed bandstand at its end. Dusk blue, '
       'lamp gold and dark green.',
  splash=None)

B(key='HZ_VAUXHALL_GARDENS', kind='WW', name='Vauxhall Gardens', tech=PG, adv='ADVISOR_CULTURE',
  sizes=(2, 0, 1, 2), gates=[pop_gate(7), ('bRiver', 1), ('PrereqInCityBuildings', blist(['BUILDING_HZ_PLEASURE_GROUND']))],
  # review r11-rev-t4: was 1.88 x the Renaissance median (above the 1.6 ceiling); own +1 happiness removed and Great
  # Artist points 2 -> 1: now 1.50 x
  eff=[('CommerceChanges', commerce(0, 0, 4))] + culture_doubling() +
      [('BuildingHappinessChanges', bhappy([('BUILDING_HZ_PLEASURE_GROUND', 1)]))],
  gp=('UNIT_ARTIST', 1), props=[('TOURISM', 5)], flav=[('CULTURE', 5), ('GOLD', 2)], nuke=True,
  summary='+4 culture (doubles), every Pleasure Ground +1 happiness (player-wide), Great Artist points; '
          'needs pop 8, a river and a Pleasure Ground',
  pedia="Vauxhall Gardens, on the south bank of the Thames at Lambeth, were open as the New Spring Garden before 1660, "
        "and Londoners came by boat to walk there. From 1728 Jonathan Tyers ran them and made them the model of every "
        "pleasure garden: walks lit at night by thousands of lamps, supper boxes decorated "
        "with paintings by Francis Hayman and his studio, an orchestra building and a marble statue of Handel by "
        "Louis-Francois Roubiliac. In 1749 the rehearsal of Handel's Music for the Royal Fireworks drew a reported "
        "twelve thousand people. For more than a century London society and its shopkeepers met there on summer "
        "evenings. The gardens closed in 1859 and the ground was built over; part of the site is a public park again.",
  strategy="The most famous pleasure garden of London brings lasting culture and Great Artists and makes every "
           "Pleasure Ground you own a source of happiness. It needs a river and a Pleasure Ground.",
  icon='A Gothic-style orchestra pavilion lit with lamps among tall trees, a crowd in tricorn hats below. Night blue, '
       'warm gold and dark green.',
  splash='Vauxhall Gardens on a summer night in the 1750s: a long tree-lined walk blazes with hundreds of small lamps '
         'lit at once, a fanciful Gothic orchestra building with musicians stands among the trees, ladies in wide '
         'silk gowns and gentlemen in tricorn hats stroll past painted supper boxes, and fireworks burst over the '
         'treetops. Deep night blue, golden lamplight, dark green leaves and bright sparks.')

# ------------------------------------------------------------------ World Exhibitions (Industrial)
B(key='HZ_EXHIBITION_HALL', kind='REG', name='Exhibition Hall', tech=WE, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1), gates=[],
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(3, 1, 2))], props=[('TOURISM', 5), ('EDUCATION', 3)],
  flav=[('GOLD', 3), ('CULTURE', 2), ('SCIENCE', 1)],
  neighbours='Dime Museum (cost_col 64: +1 happiness, +2 gold, +1 culture), Display Windows (64: +1, +2 gold), Golf '
             'Course and Velodrome (67: +1, +1 culture), Water Raceway (67: +4)',
  summary='+1 happiness, +3 gold, +1 research, +2 culture, +5 tourism and +3 education per turn',
  pedia="An exhibition hall is a great covered space built to show goods, machines and works of art to a paying "
        "public. The type was born with the industrial exhibitions of the nineteenth century: after Paxton's Crystal "
        "Palace of 1851, the first of many halls of iron and glass, nearly every large city built a permanent palace "
        "of exhibitions for shows of industry, agriculture and art, and later of motor cars and aircraft. Such halls "
        "needed wide spans free of columns, good daylight and room for great crowds, and their engineers developed "
        "iron trusses, prefabricated parts and new ways to heat and light large rooms. Many still stand at the heart "
        "of the exhibition grounds of their cities.",
  strategy="A hall where the city shows its goods and inventions makes it happier and earns gold, culture, a little "
           "research and visitors.",
  icon='A long exhibition hall with an arched glass roof on iron ribs, flags along the ridge. Glass blue, iron grey and '
       'red.',
  splash=None)

B(key='HZ_ROYAL_EXHIBITION_BUILDING', kind='WW', name='Royal Exhibition Building', tech=WE, adv='ADVISOR_ECONOMY',
  sizes=(2, 0, 1, 2), gates=[pop_gate(9), ('PrereqInCityBuildings', blist(['BUILDING_HZ_EXHIBITION_HALL']))],
  eff=[('CommerceChanges', commerce(0, 0, 5))] + culture_doubling() +
      [('iHappiness', 2), ('BuildingHappinessChanges', bhappy([('BUILDING_HZ_EXHIBITION_HALL', 1)]))],
  gp=('UNIT_MERCHANT', 3), props=[('TOURISM', 8)], flav=[('GOLD', 4), ('CULTURE', 4)], nuke=True,
  summary='+5 culture (doubles), +2 happiness, every Exhibition Hall +1 happiness (player-wide), Great Merchant points; '
          'needs pop 10 and an Exhibition Hall',
  pedia="The Royal Exhibition Building in the Carlton Gardens of Melbourne was designed by the architect Joseph Reed and "
        "built by David Mitchell in 1879 and 1880 for the Melbourne International Exhibition, which opened on 1 "
        "October 1880. Its great hall of brick, timber, iron and slate is crowned by a dome modelled on that of the "
        "cathedral of Florence. The colony of Victoria, grown rich from gold, used it to show itself to the world, and "
        "it held the Centennial International Exhibition of 1888 as well. On 9 May 1901 the first Parliament of the new "
        "Commonwealth of Australia was opened in it. In 2004 it became the first building in Australia to be inscribed "
        "on the World Heritage List, as one of the few great halls of the international exhibitions still standing.",
  strategy="The great hall of the Melbourne exhibitions brings lasting culture and Great Merchants, makes this city "
           "happier and makes every Exhibition Hall you own a source of happiness. It needs an Exhibition Hall.",
  icon='A long brick exhibition hall with a tall ribbed dome and corner towers in a formal garden. Warm brick, slate '
       'grey and garden green.',
  splash='Melbourne on 1 October 1880: the new Royal Exhibition Building with its long brick halls and tall ribbed dome '
         'rises behind the fountain of the Carlton Gardens, flags of many nations flying from its towers; crowds in '
         'Victorian dress, carriages and a military band gather for the opening under a bright southern sky. Warm '
         'brick red, slate grey dome, green lawns and blue sky.')

# ------------------------------------------------------------------ Mega-Events (Atomic)
B(key='HZ_ORGANISING_COMMITTEE', kind='REG', name='Organising Committee', tech=ME, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1), gates=[],
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(4, 0, 3))], props=[('TOURISM', 8)],
  flav=[('GOLD', 4), ('CULTURE', 2)],
  neighbours='Fairgrounds (cost_col 79: +1 happiness, +2 gold), Visitor Centre (79: +1, +3 gold, +3 culture), Tourist '
             'Trap (79: +1), Motel (79: +2)',
  summary='+1 happiness, +4 gold, +3 culture, +8 tourism per turn',
  pedia="Every great event since the world exhibitions has been run by an organising committee: a body set up for a few "
        "years by a city or a nation, with a president, a budget and a staff that grows into thousands as the date "
        "draws near. It prepares the bid, secures the land, commissions the buildings, sells the tickets and the "
        "rights to broadcast, recruits volunteers, and then dissolves, leaving a stadium, a park or a debt behind it. "
        "The Games of Tokyo in 1964 came with new expressways and the first high-speed railway, and Expo 67 in Montreal "
        "with islands built in the Saint Lawrence and a new metro, and the scale of such undertakings made the planning "
        "of events a profession of its own.",
  strategy="A body that plans the great events of the age makes this city happier and earns gold, culture and many "
           "visitors.",
  icon='A modern office table with a scale model of a stadium and exhibition grounds under a bright lamp. White, '
       'concrete grey and signal orange.',
  splash=None)

B(key='HZ_TOWER_OF_THE_SUN', kind='WW', name='Tower of the Sun', tech=ME, adv='ADVISOR_CULTURE',
  sizes=(2, 0, 1, 2), gates=[pop_gate(11), ('PrereqInCityBuildings', blist(['BUILDING_HZ_ORGANISING_COMMITTEE']))],
  eff=[('CommerceChanges', commerce(0, 0, 8))] + culture_doubling() +
      [('iHappiness', 3), ('BuildingHappinessChanges', bhappy([('BUILDING_HZ_ORGANISING_COMMITTEE', 1)]))],
  gp=('UNIT_ARTIST', 3), props=[('TOURISM', 10)], flav=[('CULTURE', 5), ('GOLD', 3)], nuke=True,
  summary='+8 culture (doubles), +3 happiness, every Organising Committee +1 happiness (player-wide), Great Artist '
          'points; needs pop 12 and an Organising Committee',
  pedia="The Tower of the Sun was made by the artist Taro Okamoto for Expo 70 in Osaka, where it rose through the great "
        "roof of the festival plaza at the centre of the exhibition. About seventy metres high, it has three faces: a "
        "golden mask at the top for the future, the face of the sun on its body for the present and a black sun on its "
        "back for the past; a fourth face, the sun underground, stood in the exhibition below and was lost. Inside, a "
        "sculpture of a tree of life climbs through the tower, carrying figures of living things from single cells to "
        "human beings. Kept when the exhibition was cleared, it became the emblem of the park on the site, and its "
        "interior was opened to the public again in March 2018.",
  strategy="Okamoto's tower brings lasting culture and Great Artists, makes this city happier and makes every Organising "
           "Committee you own a source of happiness. It needs an Organising Committee.",
  icon='A tall white tower with outstretched arms, a golden disc face at its top and a red-and-grey sun face on its '
       'body. White, gold and red.',
  splash='Osaka in 1970: the white Tower of the Sun with its outstretched arms and golden face at the top rises through '
         'a vast space-frame roof over the festival plaza of Expo 70; crowds in summer clothes, national pavilions and '
         'a monorail fill the grounds below under a hazy blue sky. White, gold, red, steel grey and summer blue.')

# ------------------------------------------------------------------ Station Festivals (Transhuman, orbital)
B(key='HZ_HABITAT_FESTIVAL_HALL', kind='REG', name='Habitat Festival Hall', tech=SF, adv='ADVISOR_CULTURE', cats=ORBITAL,
  sizes=(1, 1, 1, 1), gates=[pop_gate(100)],
  eff=[('iHappinessPercentPerPopulation', 2), ('CommerceChanges', commerce(5, 0, 20))], props=[],
  flav=[('CULTURE', 4), ('GROWTH', 3)],
  neighbours="Weathermakers' Pavilion (space, Transhuman: +2 happiness, +2 percent happiness per citizen, +20 culture), "
             "Earthsong Hall (+3, +30 culture), Heliopause Watch (+2)",
  cap="R9 per-citizen exception of batch BH (happiness 2 percent of population: +6 at 300 citizens, +9 at 450), as "
      "the Weathermakers' Pavilion (BH) and the Habitat Planning Office (RY, DECISIONS_R11 10); no flat happiness; "
      "commerce 25 of 60",
  summary='orbital cities: happiness +2 percent of the population (+6 at 300 citizens), +5 gold, +20 culture; needs '
          'more than 100 citizens',
  pedia="A habitat has no seasons, no harvest and no shortest day unless it chooses them. The planners of long missions "
        "and space settlements therefore expect its people to keep a calendar of festivals of their own, and a hall "
        "large enough for a whole district to gather at once: for the anniversary of the founding, for the holidays "
        "its many peoples brought from Earth and for the turning points of the voyage. Experience in polar stations "
        "suggests that such shared days hold a small community together when morale is low. The hall is an "
        "extrapolation from that experience.",
  strategy="A hall where the whole district keeps its festivals makes a large orbital city happier the more people it "
           "holds and adds culture. It needs more than a hundred citizens, and like every space building it cannot be "
           "bought with gold.",
  icon='A wide curved hall inside a spinning habitat, crowds under hanging lanterns and a starfield in the long window. '
       'Warm gold, white and deep blue.',
  splash=None)

B(key='HZ_MIDWINTER_WARDROOM', kind='REG', name='Midwinter Wardroom', tech=SF, adv='ADVISOR_CULTURE', cats=ORBITAL,
  sizes=(1, 1, 1, 1), gates=[],
  eff=[('iHappiness', 3), ('CommerceChanges', commerce(5, 0, 10))], props=[],
  flav=[('CULTURE', 3), ('GROWTH', 3)],
  neighbours="Earthsong Hall (space, Transhuman: +3 happiness, +10 gold, +30 culture), Ganymedean Magnetic Haven (+3), "
             "Brightfield Biome (+2)",
  cap='happiness + health 3 of 5, commerce 15 of 60, no percent modifier, no food',
  summary='orbital cities: +3 happiness, +5 gold, +10 culture',
  pedia="In the Antarctic stations the midwinter dinner is the high point of the year: cooked with care, eaten together "
        "at one long table, with decorations, gifts and a performance, and with greetings sent to the other wintering "
        "crews. A wardroom in a habitat would serve the same end, a dining room where a crew or a district sits down "
        "together on the days its calendar marks. The room is extrapolated from the practice of polar and naval crews; "
        "what the settlers will celebrate in it is theirs to decide.",
  strategy="A room where the habitat sits down together on its feast days makes an orbital city happier and adds "
           "culture and a little gold. Space buildings cannot be bought with gold.",
  icon='A long wardroom table set with plates and candles in a curved metal room, paper garlands overhead. Warm candle '
       'gold, brushed steel and red.',
  splash=None)

# ---------------------------------------------------------------- re-home proposals
# rehome_check_r11.py judges technologies the partial plan holds (PROVISIONAL until TECH_PLAN_R11.final exists);
# draft-only technologies "cannot be answered" yet - verdicts by hand (DECISIONS_R11 3; R8 acceptance -15 <= d <= +9,
# d >= 10 only for a World Wonder).
# review r11-rev-t4, FINAL PLAN (rehome_check_r11.py --table, new-grid columns): all four ACCEPTED - Theatre of Dionysus
# Drama 43 -> Civic Festivals 44 (SAFE-LATER, +1; a live wonder, under the 9-column limit), Festival Democracy 38 -> 44
# (SAFE-LATER, +6), Crystal Palace Imperialism 85 -> World Exhibitions 87 (SAFE-LATER, +2), World's Columbian Exposition
# Package Tours 89 -> 87 (SAFE-EARLIER, -2); together nothing waits longer. The PROVISIONAL notes below are history.
REHOME = [
    ('BUILDING_THEATRE_OF_DIONYSUS', 'building', 'TECH_DRAMA', CF,
     'The theatre of the City Dionysia, where tragedy and comedy were born as festival contests: the subject of Civic '
     'Festivals. Core Type: merge entry (Type + PrereqTech; WW). VERDICT rehome_check_r11.py 2026-11-28: SAFE-LATER '
     '(nothing stranded), Drama column 39 -> Civic Festivals cost column 40, d = +1 (PROVISIONAL until the plan is '
     'final). Player owns neither technology.'),
    ('BUILDING_FESTIVAL', 'building', 'TECH_DEMOCRACY', CF,
     'The live Festival building (+1 happiness, culture, artist and merchant slots; Proletariat civic) is a civic '
     'festival. Core Type: merge entry. VERDICT rehome_check_r11.py 2026-11-28: SAFE-LATER (nothing stranded), Democracy '
     'column 35 -> 40, d = +5 (PROVISIONAL). Player owns neither technology.'),
    ('BUILDING_CRYSTAL_PALACE', 'building', 'TECH_IMPERIALISM', WE,
     'The hall of the Great Exhibition of 1851, the first world exhibition: the very subject of World Exhibitions. Core '
     'Type, World Wonder: merge entry. VERDICT (manual; rehome_check_r11 cannot answer while World Exhibitions has no '
     'column): the draft window of World Exhibitions is Railroad (63) -> Alternating Current (68) / Package Tours (70), '
     'so d = -5 to 0 from Imperialism (68): SAFE-EARLIER expected. Re-check when the plan places the technology.'),
    ('BUILDING_HZ_WORLDS_COLUMBIAN_EXPOSITION', 'building', 'TECH_HZ_PACKAGE_TOURS', WE,
     'Chicago 1893, a world exhibition (round 8 batch CI put it on Package Tours, a technology World Exhibitions leads '
     'to). Pack Type: staged line in CI changed in place. VERDICT (manual): World Exhibitions lies before Package Tours '
     '(70), d = -7 to -2: SAFE-EARLIER expected; nothing names it as a prerequisite (grep of staging and Assets). '
     'Re-check when the plan places the technology.'),
]

# ---------------------------------------------------------------- great people names (all dead; none in the game)
GP = [
    ('UNIT_GREAT_STATESMAN', 'Eubulus', 'Athenian statesman, died about 335 BC; controlled the theoric fund in the 350s BC'),
    ('UNIT_MERCHANT', 'Jonathan Tyers', 'English proprietor of Vauxhall Gardens, 1702-1767; ran the gardens from 1728'),
    ('UNIT_ARTIST', 'Francis Hayman', 'English painter, 1708-1776; supper-box paintings of Vauxhall Gardens'),
    ('UNIT_ARTIST', 'Louis-Francois Roubiliac', 'French-born sculptor in London, 1702-1762; statue of Handel for Vauxhall (1738)'),
    ('UNIT_GREAT_STATESMAN', 'Henry Cole', 'British civil servant, 1808-1882; organiser of the Great Exhibition of 1851'),
    ('UNIT_GREAT_STATESMAN', 'Frederic Le Play', 'French engineer and sociologist, 1806-1882; commissioner-general of the Paris Exposition of 1867'),
    ('UNIT_GREAT_ENGINEER', 'Jean-Charles Alphand', 'French engineer, 1817-1891; parks of Paris, director of works of the 1889 Exposition'),
    ('UNIT_GREAT_ENGINEER', 'Joseph Reed', 'Cornish-born architect in Melbourne, 1823-1890; Royal Exhibition Building (1880)'),
    ('UNIT_MERCHANT', 'Georg Carstensen', 'Danish founder of the Tivoli Gardens in Copenhagen (1843), 1812-1857'),
    ('UNIT_ARTIST', 'Taro Okamoto', 'Japanese artist, 1911-1996; Tower of the Sun, Expo 70'),
]

HINTS = [
    "The Compagnie della Calza, the Feast's capstone, needs Akitu Houses, Theoric Funds and Mask Makers' Guilds in your "
    "realm and adds culture to every Akitu House and Theoric Fund; units trained in its city carry the Feast's tradition.",
    "The Feast's wonders each make one kind of the thread's buildings a source of happiness in every city: build "
    "Pleasure Grounds, Exhibition Halls and Organising Committees widely before you raise Vauxhall Gardens, the Royal "
    "Exhibition Building or the Tower of the Sun.",
]


# ====================================================================================== EMIT
def esc(s):
    assert not re.search(r'[<>%]', s), s
    s.encode('ascii')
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
    return e.get('cats', EARTH) != EARTH


def building_xml(e):
    t = 'BUILDING_' + e['key']
    space = is_space(e)
    L = [('Type', t)]
    if e['kind'] == 'WW':
        L.append(('iMaxGlobalInstances', 1))
    elif e['kind'] == 'NW':
        L.append(('iMaxPlayerInstances', 1))
    if USE_TRADITION and TRADITION_KNOWN and e.get('tradition'):
        # schema order: FreePromoTypes immediately before MapCategoryTypes (ROUND8_GUIDE 4.3)
        L.append(('FreePromoTypes', ('raw', [('FreePromoType', [('PromotionType', 'PROMOTION_HZ_TRADITION_' + THREAD)])])))
    L.append(('MapCategoryTypes', [('MapCategoryType', c) for c in e.get('cats', EARTH)]))
    L += [('Description', 'TXT_KEY_' + t), ('Civilopedia', 'TXT_KEY_' + t + '_PEDIA'),
          ('Strategy', 'TXT_KEY_' + t + '_STRATEGY'), ('Advisor', e['adv']), ('ArtDefineTag', 'ART_DEF_' + t)]
    if e['kind'] != 'REG':
        L.append(('MovieDefineTag', 'ART_DEF_MOVIE_' + e['key']))
    L += [('fVisibilityPriority', 1), ('PrereqTech', e['tech'])]
    L += e['gates']
    s = e['sizes']
    L += [('iCost', cost(e['tech'], e['kind'])), ('iCostSizeModifier', s[0]), ('iCostCountModifier', s[1]),
          ('iCostMaterialsModifier', s[2]), ('iCostComplexityModifier', s[3]),
          ('iHurryCostModifier', 10000 if space else 100)]
    L += e['eff']
    if e.get('gp'):
        L += [('GreatPeopleUnitType', e['gp'][0]), ('iGreatPeopleRateChange', e['gp'][1])]
    L.append(('iAsset', {'WW': 10, 'NW': 6, 'REG': 4}[e['kind']]))
    L.append(('Flavors', flavors(e['flav'])))
    if e['kind'] == 'WW':
        L.append(('iConquestProb', 100))
    elif e['kind'] == 'NW':
        L.append(('bNeverCapture', 1))
    else:
        L.append(('iConquestProb', 66 if space else 75))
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


def tech_order():
    return sorted(PLAN_RE, key=lambda x: PLAN_RE[x]['x'])


def text_entries():
    out = []
    for t in tech_order():
        adv, fl, effx, qs, pedia, quote, strat, icon = TECHS[t]
        base = 'TXT_KEY_' + t
        out += [(base, PLAN_RE[t]['name']), (base + '_PEDIA', pedia), (base + '_QUOTE', quote), (base + '_STRATEGY', strat)]
    for e in SPEC:
        t = 'TXT_KEY_BUILDING_' + e['key']
        out += [(t, e['name']), (t + '_PEDIA', e['pedia']), (t + '_STRATEGY', e['strategy'])]
    return out


def main():
    missing = [t for t in PLAN_RE if t not in TECHS] + [t for t in TECHS if t not in PLAN_RE]
    if missing:
        sys.exit('techs not matching the plan (%s): %s - move the content of a dropped technology to its neighbour'
                 % (PLAN_SOURCE, missing))
    if USE_TRADITION and not TRADITION_KNOWN:
        print('TRADITION PENDING: PROMOTION_HZ_TRADITION_%s is not defined yet (batch NA); the capstone carries no '
              'FreePromoTypes block until it is - re-run this generator after NA is staged' % THREAD)
    for t in PROVISIONAL:
        print('PROVISIONAL: %s (cost_col %d = middle of the live %s technologies)' % (t, PLAN_RE[t]['cost_col'],
                                                                                    PLAN_RE[t]['era']))
    n = dict((k, sum(1 for e in SPEC if e['kind'] == k)) for k in ('REG', 'WW', 'NW'))
    xml = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch RE (round 11 "Grandeur", thread "the Feast"): festivals and exhibitions - '
           '%d ordinary buildings (%d of them for orbital cities), %d World Wonders, %d National Wonder. Generated by '
           'HorizonsDev/staging/RE/_work/gen_re.py -->' % (n['REG'], sum(1 for e in SPEC if is_space(e)), n['WW'], n['NW']),
           '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">',
           '\t<BuildingInfos>']
    for e in SPEC:
        xml += building_xml(e)
    xml += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    write(os.path.join(RE_DIR, 'Modules', 'Horizons', 'Horizons_RE_CIV4BuildingInfos.xml'), '\n'.join(xml))

    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, v in text_entries():
        txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % esc(v), '\t</TEXT>']
    txt += ['</Civ4GameText>', '']
    write(os.path.join(RE_DIR, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_RE_CIV4GameText.xml'), '\n'.join(txt))

    rows = ['type\tadvisor\tflavors\teffects\tquote_source']
    for t in tech_order():
        adv, fl, effx, qs = TECHS[t][:4]
        rows.append('\t'.join((t, adv, fl, effx, qs)))
    write(os.path.join(RE_DIR, 'techs_RE.tsv'), '\n'.join(rows) + '\n')

    art = ['id\tkind\tsubject\tbrief']
    for t in tech_order():
        art.append('\t'.join(('hz_tech_' + t[len('TECH_HZ_'):].lower(), 'icon', PLAN_RE[t]['name'] + ' (technology)',
                              TECHS[t][7] + ' One bold object that reads at 48 pixels; no text.')))
    for e in SPEC:
        i = 'hz_' + e['key'][len('HZ_'):].lower()
        art.append('\t'.join((i, 'icon', e['name'], e['icon'] + ' Button icon: one bold silhouette, readable at 64 px; no text.')))
        if e['kind'] != 'REG':
            label = 'World Wonder' if e['kind'] == 'WW' else 'National Wonder'
            art.append('\t'.join((i, 'splash', e['name'], e['splash'] + ' %s splash; no readable text.' % label)))
    write(os.path.join(RE_DIR, 'art_RE.tsv'), '\n'.join(art) + '\n')

    rh = ['type\tkind\told_tech\tnew_tech\twhy'] + ['\t'.join(r) for r in REHOME]
    write(os.path.join(RE_DIR, 'rehome_RE.tsv'), '\n'.join(rh) + '\n')
    gp = ['unit\tname\tnote'] + ['\t'.join(r) for r in GP]
    write(os.path.join(RE_DIR, 'gp_names_RE.tsv'), '\n'.join(gp) + '\n')
    write(os.path.join(RE_DIR, 'hints_RE.json'), json.dumps(HINTS, indent=2) + '\n')

    print('plan source: %s; written: %d buildings (%s), 0 units, %d text entries, %d art rows, %d re-homes, %d great-'
          'people names, %d hints; USE_TRADITION=%s (known %s)'
          % (PLAN_SOURCE, len(SPEC), ', '.join('%s %d' % kv for kv in sorted(n.items())), len(text_entries()),
             len(art) - 1, len(REHOME), len(GP), len(HINTS), USE_TRADITION, TRADITION_KNOWN))
    for e in SPEC:
        print('  %-3s %-34s %-28s %6d  %s' % (e['kind'], e['key'], e['tech'], cost(e['tech'], e['kind']), e['summary']))


if __name__ == '__main__':
    main()
