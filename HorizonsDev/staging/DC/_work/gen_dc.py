# -*- coding: ascii -*-
"""Generator for Horizons batch DC (round 8 "Crescendo"): the Concord - an assembly of the whole Solar System.

    python gen_dc.py            write everything
    python gen_dc.py --table    also print the table of what was made (for notes_DC.md)

ONE table (the DATA section below) holds every name, number and text of the batch. It writes:
  Modules\\Horizons\\Horizons_DC_CIV4BuildingInfos.xml      stations, helper (General Assembly of Sol), buildings,
                                                           wonders, the epilogue's reward
  Modules\\Horizons\\Horizons_DC_CIV4VoteSourceInfos.xml    DIPLOVOTE_HZ_SOL_ASSEMBLY
  Modules\\Horizons\\Horizons_DC_CIV4VoteInfo.xml           the First Speaker election + six Charter articles
  Modules\\Horizons\\Horizons_DC_CIV4ProjectInfo.xml        the treaty chain (three projects)
  Modules\\Horizons\\Horizons_DC_CIV4EventTriggerInfos.xml  six chronicle events + the Epilogue
  Modules\\Horizons\\Horizons_DC_CIV4EventInfos.xml
  Modules\\Horizons\\Horizons_DC_CIV4NewConceptInfos.xml    two concept pages
  XML\\GameText\\Modules\\Horizons\\Horizons_DC_CIV4GameText.xml   every text, the four technologies' included
  techs_DC.tsv, art_DC.tsv
Edit here and re-run; never hand-edit the generated files. notes_DC.md is written by hand.
Element order follows the live schemas (read at run time from Assets\\XML\\Schema).
"""
import io, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
DC = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(DC))
MOD = os.path.dirname(HZ)
PLAN = os.path.join(HZ, 'content', 'r8', 'TECH_PLAN_R8.tsv')
SCHEMA = os.path.join(MOD, 'Assets', 'XML', 'Schema')
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
COST_BASE = dict((int(k), v) for k, v in R['cost_base'].items())
MULT = {'REG': 1, 'NW': 2, 'WW': 6, 'PROJECT': 8}
VICTORY = 'VICTORY_HZ_CONCORD'
SOURCE = 'DIPLOVOTE_HZ_SOL_ASSEMBLY'


def plan_rows():
    rows = {}
    lines = io.open(PLAN, encoding='utf-8').read().splitlines()
    head = lines[0].split('\t')
    for ln in lines[1:]:
        if not ln.strip():
            continue
        d = dict(zip(head, ln.split('\t')))
        if d.get('type'):
            rows[d['type']] = d
    return rows


PLAN_ALL = plan_rows()
PLAN_DC = dict((t, d) for t, d in PLAN_ALL.items() if d.get('thread') == 'DC')


def cost(tech, kind):
    """The mod's cost table at the technology's cost_col (TECH_PLAN_R8.tsv): x1 / x2 / x6 / x8."""
    return COST_BASE[int(PLAN_ALL[tech]['cost_col'])] * MULT[kind]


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


def cats(items):
    return ('raw', [('MapCategoryType', c) for c in items])


def gbec(pairs):
    return ('raw', [('BuildingExtraCommerce', [('BuildingType', b), ('CommerceChanges', commerce(*c))])
                    for b, c in pairs])


def amount(pairs):
    return ('raw', [('PrereqBuilding', [('BuildingType', b), ('iNumBuildingNeeded', n)]) for b, n in pairs])


def specs(pairs):
    return ('raw', [('SpecialistCount', [('SpecialistType', s), ('iSpecialistCount', n)]) for s, n in pairs])


def fspecs(pairs):
    return ('raw', [('FreeSpecialistCount', [('SpecialistType', s), ('iFreeSpecialistCount', n)])
                    for s, n in pairs])


def flavors(pairs):
    return ('raw', [('Flavor', [('FlavorType', 'FLAVOR_' + f), ('iFlavor', n)]) for f, n in pairs])


def threshold():
    return ('raw', [('VictoryThreshold', [('VictoryType', VICTORY), ('iThreshold', 1)])])


def pop_gt(n):
    """one-time population gate (ROUND3_GUIDE: asked while the building is in the queue)"""
    return [('Greater', [('AttributeType', 'ATTRIBUTE_POPULATION'), ('Constant', n)])]


EARTH = ['MAPCATEGORY_EARTH']
ORBIT = ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_SOLAR_SYSTEM']
DEEP = ['MAPCATEGORY_SOLAR_SYSTEM']
SOL = ['MAPCATEGORY_EARTH', 'MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_LUNAR', 'MAPCATEGORY_MARTIAN',
       'MAPCATEGORY_VENUSIAN', 'MAPCATEGORY_SOLAR_SYSTEM', 'MAPCATEGORY_JOVIAN', 'MAPCATEGORY_TITANIC']
ENVOY = 'SPECIALIST_HZ_ENVOY'

WR, VR, SC, PP = ('TECH_HZ_WEIGHTED_REPRESENTATION', 'TECH_HZ_VERIFICATION_REGIMES', 'TECH_HZ_STELLAR_COMMONS',
                  'TECH_HZ_PERPETUAL_PEACE')
CG = 'TECH_HZ_COMMONS_GOVERNANCE'      # batch CD's technology (station 1, guide 5.2)

# ====================================================================================== DATA
# ---------------------------------------------------------------- technologies
# type: (advisor, flavors, effect, quote_source, pedia, quote, strategy, icon brief)
TECHS = {}
TECHS[WR] = (
    'ADVISOR_CULTURE', 'FLAVOR_CULTURE:6;FLAVOR_GOLD:3;FLAVOR_GROWTH:2', '',
    'Treaty on European Union (consolidated after the Treaty of Lisbon, signed 13 December 2007), Article 14(2), '
    'first subparagraph (legislation.gov.uk/eut/teu/article/14)',
    "An assembly of the whole Solar System must seat Earth, with its billions, beside habitats of a few thousand "
    "people. One vote for every world hands the many to the few; one vote for every person silences every small world. "
    "Older unions met the same problem. At Philadelphia on 16 July 1787 the Constitutional Convention adopted Roger "
    "Sherman's compromise, five states to four with one divided: equal seats for every state in the Senate, seats by "
    "population in the House. In 1946 the British geneticist Lionel Penrose showed that a single voter's power to "
    "decide a majority vote shrinks with the square root of the number of voters, so that weights in proportion to the "
    "square root of each population give every citizen an equal say. In 2004 Wojciech Slomczynski and Karol Zyczkowski "
    "of the Jagiellonian University in Krakow built a voting rule for the Council of the European Union on that law, "
    "and the Treaty of Lisbon, signed in December 2007, made the seats of the European Parliament degressively "
    "proportional. Without such arithmetic a parliament of worlds could not sit at all.",
    '"Representation of citizens shall be degressively proportional, with a minimum threshold of six members per '
    'Member State." - Treaty on European Union, Article 14',
    "Weighted Representation brings the General Assembly of Sol, whose elections and Charter are the heart of the "
    "Concord, the Habitat Legation and the Constituency Office for space cities, and the Convention on "
    "Representation, the first treaty of the Concord.",
    'A balance scale whose two pans hold one large blue globe and a cluster of small silver habitat rings, the beam '
    'level. Deep blue, silver and gold.')
TECHS[VR] = (
    'ADVISOR_MILITARY', 'FLAVOR_ESPIONAGE:6;FLAVOR_SCIENCE:4;FLAVOR_MILITARY:2', '',
    'Russian proverb "doveryai, no proveryai"; used by Ronald Reagan at the signing of the INF Treaty, 8 December 1987 '
    '(en.wikipedia.org/wiki/Trust,_but_verify)',
    "Rivals disarm only when each can see that the other has done so. The International Atomic Energy Agency, founded "
    "in Vienna on 29 July 1957 after President Eisenhower's Atoms for Peace address to the United Nations, sends "
    "inspectors to verify what its member states declare about their nuclear material. The Treaty on Open Skies, "
    "signed at Helsinki on 24 March 1992, let its parties fly unarmed observation aircraft over one another's "
    "territory, and the Comprehensive Nuclear-Test-Ban Treaty, opened for signature on 24 September 1996, came with "
    "a worldwide network of 321 monitoring stations that listen for explosions underground, under water and in the air; "
    "it registered North Korea's nuclear tests of 2006, 2009 and 2013. In 1994 Carl Sagan and Steven Ostro warned in "
    "Nature that any machine able to push an asteroid away from the Earth could also push one towards it. In a Solar "
    "System of mass drivers and orbit-changing tugs, safety therefore rests on inspection open to all. Orbital "
    "Engineering, which moves whole moons, cannot be trusted without it, and every lasting peace between the worlds "
    "begins with it.",
    '"Trust, but verify." - Russian proverb',
    "Verification Regimes brings the Verification Inspectorate and the Trajectory Monitoring Station for space cities, "
    "the Interplanetary Monitoring System, the great listening network of the Solar System, and the Mutual Inspection "
    "Treaty.",
    'A magnifying glass held over a small asteroid with a dotted orbit line and a wax seal on the line. Steel grey, '
    'amber and sealing-wax red.')
TECHS[SC] = (
    'ADVISOR_ECONOMY', 'FLAVOR_GOLD:7;FLAVOR_CULTURE:3;FLAVOR_GROWTH:2', '',
    'United Nations Convention on the Law of the Sea (Montego Bay, 10 December 1982), Article 136 '
    '(un.org/depts/los/convention_agreements/texts/unclos/part112.htm)',
    "Some things are too large for anyone to own. On 1 November 1967 Arvid Pardo, Malta's ambassador to the United "
    "Nations, asked the First Committee of the General Assembly to treat the deep seabed beyond national borders as "
    "the common heritage of mankind. The Law of the Sea, signed at Montego Bay in Jamaica on 10 December 1982, wrote "
    "the phrase into its Article 136, and when the convention came into force on 16 November 1994 the International "
    "Seabed Authority met in Kingston to license the mining and share its benefits. The Moon Agreement of 1979 said "
    "the same of the Moon. The idea of a shared light is older still: under England's Prescription Act of 1832 a "
    "window that had received daylight for twenty years without interruption gained a right to it that no neighbour "
    "could build away, and the alleys of London still carry the painted words Ancient Lights. A swarm of collectors "
    "round the Sun could darken every world, so Astroengineering needs the consent of all who live by that light.",
    '"The Area and its resources are the common heritage of mankind." - United Nations Convention on the Law of the '
    'Sea, Article 136',
    "Stellar Commons brings the Light Rights Registry and the Commons Dividend Office, the Solar Commons Authority and "
    "the civic Sol Commons, which the General Assembly of Sol can make the law of all.",
    'A golden Sun whose rays are drawn as open hands passing a small disc of light from one to the next. Gold, white '
    'and sky blue.')
TECHS[PP] = (
    'ADVISOR_CULTURE', 'FLAVOR_CULTURE:7;FLAVOR_GOLD:3;FLAVOR_SCIENCE:2', 'iHappiness:1',
    'Immanuel Kant, Zum ewigen Frieden (1795), Second Definitive Article, trans. M. Campbell Smith, Perpetual Peace: '
    'A Philosophical Essay (1903), as given by en.wikipedia.org/wiki/Perpetual_Peace:_A_Philosophical_Sketch',
    "In 1795 the philosopher Immanuel Kant, in his essay Toward Perpetual Peace, argued that wars would end only when "
    "free states bound themselves into a federation under a common law of nations, and that no treaty of peace should "
    "hide the seed of a future war. Every attempt that followed was partial. The Concert of Europe, born at the "
    "Congress of Vienna in 1815, kept the great powers meeting for decades and was gone by 1914; the League of Nations "
    "of 1920 could not stop the Second World War; the United Nations of 1945 still meets. Narrower agreements did "
    "better: the Montreal Protocol of 1987 on the ozone layer became the first treaty in the history of the United "
    "Nations to be ratified by every one of its members. A Stellar Engine moves the Sun, and every world with it. No "
    "single power may take that step; only a Solar System at peace and in agreement can begin it.",
    '"The law of nations shall be founded on a federation of free states." - Immanuel Kant',
    "Perpetual Peace brings the Truce Observer Post, the Envoys' Quarter, the Ploughshare Foundry, the Treaty of "
    "Perpetual Peace and The Concord of Sol, the finale of the Concord.",
    'A white dove with an olive sprig flying across a ring of small planets that circle a golden Sun. White, olive '
    'green and gold on deep blue.')

# ---------------------------------------------------------------- buildings
# kind: REG / NW / WW / MARKER (granted station) / FINALE / REWARD (granted by the Epilogue)
# gates / eff: (tag, value) pairs; value forms as the helpers above
SPEC = []


def B(**k):
    SPEC.append(k)


# ------------------------------------------------------------------ the helper: the vote source (guide 5.2)
B(key='HZ_SOL_ASSEMBLY', kind='WW', name='General Assembly of Sol', tech=WR, adv='ADVISOR_CULTURE', cats=EARTH,
  sound='AS2D_BUILD_COURTHOUSE',
  # ART_DEF_MOVIE_HZ_SOL_ASSEMBLY is already the live splash define of FutureBuildings' "The Sol Assembly" (round 2):
  # the install tools' rule gives a round-8 define that an earlier item uses the suffix _<BATCH> (r8-tools-int)
  movie='ART_DEF_MOVIE_HZ_SOL_ASSEMBLY_DC',
  gates=[('ConstructCondition', pop_gt(40))],
  eff=[('DiploVoteType', SOURCE), ('bForceTeamVoteEligible', 1),
       ('CommerceChanges', commerce(0, 0, 60, 40)),
       ('SpecialistCounts', specs([(ENVOY, 3)])),
       ('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_HABITAT_LEGATION', (0, 0, 5, 5))]))],
  gp=('UNIT_GREAT_STATESMAN', 3), flav=[('CULTURE', 6), ('ESPIONAGE', 4)],
  summary='founds the General Assembly of Sol (vote source; its builder is always a candidate); +60 culture, +40 '
          'espionage, 3 Envoy slots, Great Statesman points; +5 culture +5 espionage on every Habitat Legation; Earth, '
          'city larger than 40 while it is built',
  pedia="The General Assembly of the United Nations first met on 10 January 1946 in the Methodist Central Hall in "
        "London, with the representatives of 51 nations and one vote for each. The General Assembly of Sol keeps the "
        "name and changes the arithmetic. Earth, the Moon, Mars and a thousand habitats sit together, their votes "
        "weighted by the square root of their peoples, so that neither the billions of Earth nor the crowd of small "
        "stations can rule alone. Delegates from the outer system, hours away by light, cannot argue in real time; "
        "they come as plenipotentiaries with full powers, as the envoys of Europe did when a letter home took weeks. "
        "Every few years the Assembly elects its First Speaker, who alone may put the articles of the Charter of Sol "
        "to the vote.",
  strategy="A World Wonder on Earth that founds the General Assembly of Sol: elections for the First Speaker of Sol and "
           "votes on the six articles of the Charter of Sol. Its builder is always a candidate. It also seats three "
           "Envoys, trains Great Statesmen and adds culture and espionage to every Habitat Legation you own.",
  icon='A round parliament chamber seen from above, its rising rings of seats facing a speaker\'s podium under a '
       'circular skylight showing the Sun and planets. Warm wood, deep blue, gold.',
  splash='A vast circular assembly hall on Earth: tiers of delegates\' desks rise in rings under a domed ceiling '
         'painted with the orbits of the planets; on great screens around the walls appear the faces of delegates '
         'speaking from the Moon, Mars and distant habitats, each screen with a small clock showing its light delay. '
         'A speaker at the central podium, flags of many worlds hanging in a ring. Deep blue, warm wood, gold light.')

# ------------------------------------------------------------------ station 1 (built National Wonder)
B(key='HZ_CONCORD_ENVOYS', kind='NW', name='School of Interplanetary Envoys', tech=CG, adv='ADVISOR_CULTURE',
  cats=EARTH, station=True, sound='AS2D_BUILD_UNIVERSITY',
  gates=[('PrereqAmountBuildings', amount([('BUILDING_HZ_CAPSTONE_SEAL', 1), ('BUILDING_HZ_CAPSTONE_ALTAR', 1)])),
         ('bForceNoPrereqScaling', 1)],
  eff=[('CommerceChanges', commerce(0, 0, 20, 20)),
       ('SpecialistCounts', specs([(ENVOY, 4)])),
       ('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_HABITAT_LEGATION', (0, 0, 0, 5)),
                                              ('BUILDING_HZ_ENVOYS_QUARTER', (0, 0, 5, 0))]))],
  gp=('UNIT_GREAT_STATESMAN', 2), flav=[('CULTURE', 5), ('ESPIONAGE', 5)],
  summary='Concord station 1: +20 culture, +20 espionage, 4 Envoy slots, Great Statesman points; +5 espionage on '
          'every Habitat Legation, +5 culture on every Envoys\' Quarter; needs the capstones of the Seal and the Altar',
  pedia="Diplomats have long been schooled. The Pontifical Academy for Noble Ecclesiastics, founded in Rome in 1701, "
        "still trains the priests of the diplomatic service of the Holy See, and on 1 January 1754 the Empress Maria "
        "Theresa opened in Vienna a school of Oriental languages that later became the Consular Academy and, in 1964, "
        "the Diplomatic Academy of Vienna. The School of Interplanetary Envoys teaches the old craft for a new "
        "distance. Its students learn the law of treaties and the manners of a hundred habitats, and above all how to "
        "negotiate alone: an envoy at Jupiter is more than half an hour from home by light, too far to ask for "
        "instructions, and must carry full powers as the envoys of the age of sail did.",
  strategy="Station 1 of the Concord. A National Wonder that needs the crowns of the Seal and the Altar threads in your "
           "empire: four Envoy slots, culture, espionage and Great Statesmen. Every other station of the Concord asks "
           "for it.",
  icon='An old leather diplomatic dispatch case with a brass clasp, a small ringed planet embossed on its lid. Brown '
       'leather, brass, deep blue.',
  splash='A sunlit lecture hall of a diplomatic academy: students of many origins, some in light pressure-suit '
         'liners, take notes while a grey-haired envoy points at a wall map of the Solar System marked with light-delay '
         'circles; old treaty volumes on shelves and a window showing a launch tower in the distance. Warm wood, '
         'paper white, deep blue.')

# ------------------------------------------------------------------ stations 2-4 (markers, granted by HzCrescendo.py)
B(key='HZ_CONCORD_SPEAKER', kind='MARKER', name='First Speaker of Sol', adv='ADVISOR_CULTURE', station=True,
  eff=[('CommerceChanges', commerce(0, 0, 50)), ('SpecialistCounts', specs([(ENVOY, 2)]))],
  flav=[('CULTURE', 3)],
  summary='Concord station 2 (granted): +50 culture and 2 Envoy slots in the capital',
  help="Granted, not built: your team receives it in its capital when a player of your team is elected First Speaker "
       "of the General Assembly of Sol. It is kept if the office is lost later. Station 2 of the Concord.",
  pedia="The Speaker of the English House of Commons began as the member who spoke for the Commons to the Crown. "
        "Thomas Hungerford, chosen in 1377, is the first recorded under that title, and a new Speaker is still dragged "
        "to the chair in pretended reluctance, a memory of the days when bringing unwelcome news to the king was "
        "dangerous. The First Speaker of Sol speaks for the Assembly to the worlds and alone may put the articles of "
        "the Charter to the vote. To be elected a civilization needs a majority of all the votes of the Assembly: its "
        "own people, and the goodwill of others.",
  strategy="Station 2 of the Concord. Win the election for First Speaker in the General Assembly of Sol: a majority of "
           "all votes, which are counted by population, so you need friends as well as people.",
  icon='A speaker\'s gavel lying across an open book, a small golden Sun on the gavel\'s head. Dark wood, gold, '
       'parchment.')
B(key='HZ_CONCORD_CHARTER', kind='MARKER', name='The Charter of Sol', adv='ADVISOR_ECONOMY', station=True,
  eff=[('iTradeRoutes', 2), ('CommerceChanges', commerce(50, 0, 25))],
  flav=[('GOLD', 3)],
  summary='Concord station 3 (granted): +2 trade routes, +50 gold, +25 culture in the capital',
  help="Granted, not built: your team receives it in its capital while a player of your team is First Speaker of Sol "
       "and at least four of the six articles of the Charter of Sol have been passed by the General Assembly of Sol "
       "and are in force. It is kept afterwards. Station 3 of the Concord.",
  pedia="The Charter of the United Nations, signed at San Francisco on 26 June 1945 and in force from 24 October that "
        "year, opens with the words \"We the peoples of the United Nations\". The Charter of Sol is built the same "
        "way, article by article: freedom of navigation, a customs union, universal transit, a Solar System without "
        "nuclear weapons, common defence, and the common heritage of the Sun's light and substance, under which every "
        "civilization takes Sol Commons as its Foreign Affairs civic for as long as the article holds. Each article is "
        "proposed by the First Speaker and passed by the Assembly. A civilization that carries most of them while it "
        "holds the chair has written the law of the Solar System.",
  strategy="Station 3 of the Concord. As First Speaker, put the articles of the Charter of Sol to the vote until four "
           "of the six are in force while you hold the chair.",
  icon='A rolled parchment charter tied with a blue ribbon and sealed with a golden seal showing the Sun. Parchment, '
       'blue, gold.')
B(key='HZ_CONCORD_OPEN_SKIES', kind='MARKER', name='Open Skies', adv='ADVISOR_ECONOMY', station=True,
  eff=[('iForeignTradeRouteModifier', 25), ('CommerceChanges', commerce(0, 0, 25, 25))],
  flav=[('GOLD', 3)],
  summary='Concord station 4 (granted): +25 percent foreign trade routes, +25 culture, +25 espionage in the capital',
  help="Granted, not built: your team receives it in its capital when it owns the School of Interplanetary Envoys, is "
       "at war with no other civilization, and has open borders with at least half (and at least one) of the living "
       "civilizations it has met. Checked every fifth turn; kept afterwards. Station 4 of the Concord.",
  pedia="At the Geneva summit of 1955 President Eisenhower proposed that the United States and the Soviet Union let "
        "each other's aircraft photograph their territory; the Soviet side refused. The idea returned as the Treaty "
        "on Open Skies, signed at Helsinki in 1992 by the United States, Russia and more than twenty other states, "
        "which allowed unarmed observation flights over all their lands until the two great powers left it in 2020 "
        "and 2021. Open Skies in the Solar System means more: a civilization at war with no one, whose borders stand "
        "open to most of the worlds it knows.",
  strategy="Station 4 of the Concord. Make peace with everyone and sign open borders with at least half of the "
           "civilizations you have met.",
  icon='An open sky-blue window frame with a small spacecraft and a bird flying through it side by side. Sky blue, '
       'white, silver.')

# ------------------------------------------------------------------ the finale (station 5)
B(key='HZ_CONCORD_FINALE', kind='FINALE', name='The Concord of Sol', tech=PP, adv='ADVISOR_CULTURE', cats=SOL,
  station=True, cost=150000, sound='AS2D_BUILD_COURTHOUSE',
  gates=[('PrereqAmountBuildings', amount([('BUILDING_HZ_CONCORD_ENVOYS', 1), ('BUILDING_HZ_CONCORD_SPEAKER', 1),
                                           ('BUILDING_HZ_CONCORD_CHARTER', 1), ('BUILDING_HZ_CONCORD_OPEN_SKIES', 1)])),
         ('bForceNoPrereqScaling', 1)],
  eff=[('bGoldenAge', 1), ('iGlobalHappiness', 3), ('iGlobalWarWearinessModifier', -50),
       ('CommerceChanges', commerce(0, 0, 500)), ('GlobalCommerceModifiers', commerce(10, 0, 25)),
       ('FreeSpecialistCounts', fspecs([('SPECIALIST_GREAT_STATESMAN', 3)]))],
  flav=[('CULTURE', 10), ('GOLD', 5)],
  summary='the Concord\'s finale (wins VICTORY_HZ_CONCORD with stations 1-4): golden age, +3 happiness in every city, '
          '-50 percent war weariness, +10 percent gold and +25 percent culture in every city, +500 culture, 3 free '
          'Great Statesmen; needs stations 1-4 in the empire',
  pedia="Kant hoped in 1795 that a federation of free states would gradually spread until it took in all nations. "
        "The Concord of Sol is that federation completed for one star. Its seat is less a building than a covenant, "
        "renewed in every habitat, and its monument is the work it makes possible: no world arms against another, the "
        "light of the Sun is shared by treaty, and the great works of the age, the swarm, the moving of moons, the slow "
        "steering of the Sun itself, are undertaken by all together or not at all. The hall that houses its archive "
        "keeps the signatures of every world in the order in which their messages arrived, the nearest first. "
        "Historians will argue whether the Concord was won by idealism or by exhaustion. Both are old roads to peace.",
  strategy="The finale of the Concord: a World Wonder that needs the School of Interplanetary Envoys, First Speaker of "
           "Sol, The Charter of Sol and Open Skies. With the Concord victory switched on, completing it wins the game; "
           "in every game it starts a golden age and brings happiness, gold, culture and Great Statesmen.",
  icon='A ring of small planets joined by thin golden lines around a bright Sun, forming one circle. Gold, white, '
       'deep blue.',
  splash='Night over the Earth seen from high orbit: a great ring-shaped hall turns slowly in the foreground, its '
         'windows open to space; inside, delegates from every world stand together around a central globe of the '
         'Sun while lines of light reach out from the hall to the Moon, to a ruddy Mars and to tiny distant habitats '
         'strung along the planets\' orbits. Calm and solemn; deep blue, gold and white.')

# ------------------------------------------------------------------ ordinary buildings (two per technology)
B(key='HZ_HABITAT_LEGATION', kind='REG', name='Habitat Legation', tech=WR, adv='ADVISOR_CULTURE', cats=ORBIT,
  sound='AS2D_BUILD_COURTHOUSE', gates=[],
  eff=[('CommerceChanges', commerce(0, 0, 10, 15)), ('iForeignTradeRouteModifier', 15),
       ('SpecialistCounts', specs([(ENVOY, 2)]))],
  flav=[('ESPIONAGE', 4), ('CULTURE', 3), ('GOLD', 2)],
  summary='+10 culture, +15 espionage, +15 percent foreign trade routes, 2 Envoy slots; space cities',
  pedia="A legation was a diplomatic mission of the second rank, led by a minister rather than an ambassador. "
        "Legations were common until the Second World War, and the last of them, those of the Baltic states, became "
        "embassies in 1991. In the Stellar age the old word returns for the missions that habitats keep with one "
        "another and with the great powers: a few rooms, a secure link home and a minister plenipotentiary. Under the "
        "Vienna Convention of 1961 the premises of a mission are inviolable, whatever the hull around them.",
  strategy="Space cities only: two Envoy slots, espionage, culture and better foreign trade routes. The General "
           "Assembly of Sol and the School of Interplanetary Envoys make every legation worth more.",
  icon='A small brass plaque with a ringed planet emblem beside an airlock door in a curved habitat corridor. '
       'Brass, white, deep blue.')
B(key='HZ_CONSTITUENCY_OFFICE', kind='REG', name='Constituency Office', tech=WR, adv='ADVISOR_GROWTH', cats=ORBIT,
  sound='AS2D_BUILD_COURTHOUSE', gates=[],
  eff=[('iHappinessPercentPerPopulation', 5), ('CommerceChanges', commerce(0, 0, 5))],
  flav=[('GROWTH', 4), ('CULTURE', 2)],
  summary='+5 percent of the population as happiness (one point for every 20 citizens), +5 culture; space cities',
  pedia="In 1774 Edmund Burke told the voters of Bristol that Parliament was not a congress of ambassadors from "
        "different and hostile interests but a deliberative assembly of one nation; a member, once chosen, served the "
        "whole. Elected members in many countries keep an office in their constituency where the people who chose "
        "them can bring their troubles. In a habitat light-minutes from the Assembly the office matters more: the "
        "delegate is far away, and the office is where citizens are heard, petitions gathered and the delegate's "
        "reports read out. A large habitat that feels represented is a calmer one.",
  strategy="Space cities only: happiness that grows with the population, one point for every twenty citizens, and a "
           "little culture. Build it in your largest habitats.",
  icon='A ballot slip being dropped into a slot in a curved habitat wall, a small speech bubble above it. White, '
       'green, steel grey.')
B(key='HZ_VERIFICATION_INSPECTORATE', kind='REG', name='Verification Inspectorate', tech=VR, adv='ADVISOR_MILITARY',
  cats=ORBIT, sound='AS2D_BUILD_COURTHOUSE', gates=[],
  eff=[('iEspionageDefense', 25), ('CommerceChanges', commerce(0, 10, 0, 20))],
  flav=[('ESPIONAGE', 5), ('SCIENCE', 2)],
  summary='+25 percent espionage defence, +20 espionage, +10 research; space cities',
  pedia="Inspection is how rivals learn to trust. Under the Intermediate-Range Nuclear Forces Treaty, signed in "
        "Washington on 8 December 1987, American and Soviet inspectors watched each other's missiles destroyed, 2,692 "
        "of them by the deadline of June 1991. A verification inspectorate does the same for the machines of the "
        "Stellar age. Its inspectors live beside the mass drivers, fusion yards and orbit-changing tugs of a habitat, "
        "read their logs, seal their controls and report to every member of the regime alike. Its presence costs a "
        "little sovereignty and buys a great deal of calm.",
  strategy="Space cities only: espionage defence, espionage and research. The Interplanetary Monitoring System adds "
           "espionage to every inspectorate you own.",
  icon='A clipboard with a checklist and a numbered metal seal tag hanging from a valve wheel. Steel grey, orange, '
       'white.')
B(key='HZ_TRAJECTORY_MONITORING_STATION', kind='REG', name='Trajectory Monitoring Station', tech=VR,
  adv='ADVISOR_SCIENCE', cats=ORBIT, sound='AS2D_BUILD_OBSERVATORY', gates=[],
  eff=[('iLineOfSight', 2), ('CommerceChanges', commerce(0, 25, 0, 10))],
  flav=[('SCIENCE', 4), ('ESPIONAGE', 3)],
  summary='+25 research, +10 espionage, +2 sight; space cities',
  pedia="Every thrust leaves a trace. The International Monitoring System of the nuclear test-ban treaty listens for "
        "explosions through 321 stations around the world, and the Space Surveillance Network of the United States "
        "catalogues the objects in orbit round the Earth down to about ten centimetres across. A trajectory monitoring "
        "station watches the space around its habitat with radar, telescopes and the beacons every registered craft "
        "must carry, and posts each change of course to a register open to all, so that nobody can push a rock towards "
        "a world unseen.",
  strategy="Space cities only: research and espionage and a wider view of the space around the city. A deep-space "
           "colony with one can build the Interplanetary Monitoring System.",
  icon='A radar dish beside a dotted orbit line that bends into a new course, marked with a small red flag. White, '
       'radar green, red.')
B(key='HZ_LIGHT_RIGHTS_REGISTRY', kind='REG', name='Light Rights Registry', tech=SC, adv='ADVISOR_ECONOMY',
  cats=ORBIT, sound='AS2D_BUILD_BANK', gates=[],
  eff=[('iTradeRoutes', 1), ('iHappiness', 2), ('CommerceChanges', commerce(25))],
  flav=[('GOLD', 5), ('GROWTH', 2)],
  summary='+25 gold, +2 happiness, +1 trade route; space cities',
  pedia="Under England's Prescription Act of 1832 a window that had enjoyed daylight for twenty years without "
        "interruption acquired a right to it, and the painted words Ancient Lights still mark such windows in the back "
        "streets of London. When collectors and mirrors crowd the inner Solar System, light becomes property in the "
        "same way. The registry records which habitat has long received which share of the Sun, licenses every new "
        "collector against that record, and settles the quarrels of shadow before they become quarrels of another "
        "kind.",
  strategy="Space cities only: gold, happiness and one more trade route. The Solar Commons Authority adds gold to "
           "every registry you own.",
  icon='An old sash window in a brick wall with a small golden Sun painted on a plaque above it and a beam of light '
       'falling through. Gold, cream, dark brick red.')
B(key='HZ_COMMONS_DIVIDEND_OFFICE', kind='REG', name='Commons Dividend Office', tech=SC, adv='ADVISOR_ECONOMY',
  cats=EARTH, sound='AS2D_BUILD_BANK', gates=[],
  eff=[('iHappiness', 3), ('CommerceModifiers', commerce(5))],
  flav=[('GOLD', 4), ('GROWTH', 3)],
  summary='+3 happiness, +5 percent gold; Earth cities',
  pedia="Since 1982 the State of Alaska has paid every qualified resident an equal yearly dividend from its Permanent "
        "Fund, created by an amendment of the state constitution in 1976 to save part of the wealth of its oil. The "
        "Commons Dividend Office applies the idea to the riches of space held in common: a share of the royalties on "
        "every commons licence is paid out, equally, to the people of the city. Nobody grows rich on it; everybody "
        "notices it.",
  strategy="An Earth building: happiness and a little more gold. The Solar Commons Authority needs one in its city and "
           "adds gold and culture to every dividend office you own.",
  icon='A coin stamped with a small Sun being dropped into an open hand, many hands below. Gold, warm skin tones, '
       'blue.')
B(key='HZ_TRUCE_OBSERVER_POST', kind='REG', name='Truce Observer Post', tech=PP, adv='ADVISOR_MILITARY', cats=ORBIT,
  sound='AS2D_BUILD_COURTHOUSE', gates=[],
  eff=[('iWarWearinessModifier', -25), ('iHappiness', 1), ('CommerceChanges', commerce(0, 0, 0, 15))],
  flav=[('MILITARY', 2), ('ESPIONAGE', 3), ('CULTURE', 2)],
  summary='-25 percent war weariness, +1 happiness, +15 espionage; space cities',
  pedia="The first peacekeeping operation of the United Nations, the Truce Supervision Organization, was set up on 29 "
        "May 1948 to watch over the truce in Palestine, and its unarmed military observers are still at work. A truce "
        "observer post keeps such observers between rivals in the Stellar age: they patrol the shared lanes, witness "
        "every incident and report to the Assembly before the rumours do. Wars that might begin by accident stay "
        "unfought, and the people of a habitat that must fight bear it better.",
  strategy="Space cities only: less war weariness, a little happiness and espionage. The Ploughshare Foundry adds "
           "culture to every observer post you own.",
  icon='A pale blue helmet beside a pair of binoculars resting on a habitat window ledge. Pale UN-style blue, white, '
       'grey.')
B(key='HZ_ENVOYS_QUARTER', kind='REG', name="Envoys' Quarter", tech=PP, adv='ADVISOR_CULTURE', cats=ORBIT,
  sound='AS2D_BUILD_COURTHOUSE', gates=[('PrereqInCityBuildings', blist(['BUILDING_HZ_HABITAT_LEGATION']))],
  eff=[('iTradeRoutes', 1), ('iForeignTradeRouteModifier', 20), ('CommerceChanges', commerce(15, 0, 25)),
       ('SpecialistCounts', specs([(ENVOY, 3)]))],
  flav=[('CULTURE', 4), ('GOLD', 3)],
  summary='+25 culture, +15 gold, +1 trade route, +20 percent foreign trade routes, 3 Envoy slots; space cities, '
          'needs a Habitat Legation',
  pedia="Capitals have long gathered foreign missions into one district: Embassy Row along Massachusetts Avenue in "
        "Washington, the Diplomatic Enclave of Islamabad. A great habitat that hosts many delegations builds them a "
        "quarter of their own, with its own docks, schools and secure links, where the envoys of rival worlds live as "
        "neighbours. Much of the Concord's business is done there over dinner rather than in the Assembly.",
  strategy="Space cities only, beside a Habitat Legation: three more Envoy slots, culture, gold, one more trade route "
           "and better foreign trade.",
  icon='A short curved street inside a habitat lined with small embassy doors, each with a different coloured flag. '
       'Many bright flag colours on white and steel.')

# ------------------------------------------------------------------ World Wonders of the road
B(key='HZ_INTERPLANETARY_MONITORING_SYSTEM', kind='WW', name='Interplanetary Monitoring System', tech=VR,
  adv='ADVISOR_SCIENCE', cats=DEEP, sound='AS2D_BUILD_OBSERVATORY',
  gates=[('PrereqInCityBuildings', blist(['BUILDING_HZ_TRAJECTORY_MONITORING_STATION']))],
  eff=[('CommerceChanges', commerce(0, 0, 30)), ('CommercePerPopChanges', commerce(0, 50, 0, 50)),
       ('FreeSpecialistCounts', fspecs([('SPECIALIST_GREAT_SPY', 1)])),
       ('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_TRAJECTORY_MONITORING_STATION', (0, 15, 0, 10)),
                                              ('BUILDING_HZ_VERIFICATION_INSPECTORATE', (0, 0, 0, 15))]))],
  flav=[('SCIENCE', 6), ('ESPIONAGE', 6)],
  summary='+0.5 research and +0.5 espionage per citizen, +30 culture, a free Great Spy; +15 research +10 espionage on '
          'every Trajectory Monitoring Station, +15 espionage on every Verification Inspectorate; deep space, needs a '
          'Trajectory Monitoring Station',
  pedia="The verification system of the Comprehensive Nuclear-Test-Ban Treaty, opened for signature on 24 September "
        "1996, was built before the treaty itself came into force: 170 seismic stations, 11 hydroacoustic and 60 "
        "infrasound stations, and 80 radionuclide stations with 16 laboratories, all feeding the International Data "
        "Centre in Vienna. It registered North Korea's nuclear tests of 2006, 2009 and 2013, and in 2013 the airburst "
        "of the Chelyabinsk meteor as its sound circled the globe. The Interplanetary Monitoring System does the same "
        "for the Solar System: a mesh of stations from Mercury to the Kuiper belt that measures every launch, every "
        "burn and every change of orbit, and lays the data before all members of the regime at once. It is the reason "
        "the worlds can afford to trust.",
  strategy="A World Wonder for a deep-space colony with a Trajectory Monitoring Station: research and espionage for "
           "every citizen of its city, a Great Spy settled there, and more from every station and inspectorate you "
           "own.",
  icon='A web of small glowing stations linked by thin lines across a dark Solar System map, the Sun at the centre. '
       'Cyan, gold, black.',
  splash='The deep dark beyond Mars: in the foreground a large station bristling with radar dishes, telescopes and '
         'antennae; behind it, a chain of smaller stations dwindles into the distance, each linked to the next by a '
         'faint line of light, and on a big holographic display inside a window, the orbits of every ship and rock '
         'traced in thin coloured lines. Black, cyan, amber.')
B(key='HZ_SOLAR_COMMONS_AUTHORITY', kind='WW', name='Solar Commons Authority', tech=SC, adv='ADVISOR_ECONOMY',
  cats=EARTH, sound='AS2D_BUILD_BANK',
  gates=[('PrereqInCityBuildings', blist(['BUILDING_HZ_COMMONS_DIVIDEND_OFFICE']))],
  eff=[('iGlobalTradeRoutes', 1), ('CommerceChanges', commerce(0, 0, 40)),
       ('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_LIGHT_RIGHTS_REGISTRY', (15,)),
                                              ('BUILDING_HZ_COMMONS_DIVIDEND_OFFICE', (10, 0, 5))]))],
  gp=('UNIT_MERCHANT', 2), flav=[('GOLD', 8), ('CULTURE', 3)],
  summary='+1 trade route in every city, +40 culture, Great Merchant points; +15 gold on every Light Rights Registry, '
          '+10 gold +5 culture on every Commons Dividend Office; Earth, needs a Commons Dividend Office',
  pedia="The International Seabed Authority held its first meeting in Kingston, Jamaica, on 16 November 1994, the day "
        "the Law of the Sea came into force. It grants the licences to mine the deep ocean floor beyond national "
        "borders, a region the convention declares the common heritage of mankind, and the convention gave it a "
        "mining arm of its own, the Enterprise, so that the poorer nations would share in the profit. The Solar "
        "Commons Authority carries the same charge for the light of the Sun and the substance of the belts: it "
        "licenses collectors, registers claims and pays a share of every royalty back to all the peoples of the "
        "Solar System.",
  strategy="A World Wonder on Earth, beside a Commons Dividend Office: one more trade route in every city, Great "
           "Merchants, and gold from every Light Rights Registry and Commons Dividend Office you own.",
  icon='A round council table seen from above with a golden Sun inlaid at its centre and a ring of chairs. Gold, '
       'mahogany, sea blue.',
  splash='A bright modern council building on a tropical harbour on Earth, palm trees and blue sea outside; inside, '
         'under a glass roof, delegates sit around a ring-shaped table whose surface shows a live map of the Sun, the '
         'collectors around it and the asteroid belt, each claim outlined in a different colour. Sea blue, white, '
         'gold.')
B(key='HZ_PLOUGHSHARE_FOUNDRY', kind='WW', name='Ploughshare Foundry', tech=PP, adv='ADVISOR_ECONOMY', cats=ORBIT,
  sound='AS2D_BUILD_FACTORY',
  gates=[('ConstructCondition', pop_gt(60))],
  eff=[('YieldPerPopChanges', yields(0, 50)), ('iGlobalWarWearinessModifier', -25),
       ('iMilitaryProductionModifier', -25),
       ('FreeSpecialistCounts', fspecs([('SPECIALIST_GREAT_ENGINEER', 1)])),
       ('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_TRUCE_OBSERVER_POST', (0, 0, 10))]))],
  flav=[('PRODUCTION', 8), ('CULTURE', 3)],
  summary='+0.5 production per citizen, -25 percent war weariness in every city, -25 percent military production in '
          'its city, a free Great Engineer; +10 culture on every Truce Observer Post; space cities larger than 60 '
          'while it is built',
  pedia="Between 1993 and 2013 the Megatons to Megawatts programme turned 500 tonnes of highly enriched uranium from "
        "Russian nuclear weapons, enough for some 20,000 warheads, into fuel for American power stations; at its height "
        "it produced as much as a tenth of the electricity of the United States. In the garden of the United Nations "
        "in New York stands Yevgeny Vuchetich's bronze of a man beating a sword into a ploughshare, a gift of the "
        "Soviet Union in 1959. The Ploughshare Foundry is the same idea at the scale of the Solar System: the "
        "warheads, beam weapons and armed tugs that the treaties retire are taken apart here, and their metals, fuels "
        "and machines go to work for the habitats.",
  strategy="A World Wonder for a large space city: production for every citizen, less war weariness everywhere, a "
           "Great Engineer settled there, and culture from every Truce Observer Post you own.",
  icon='A sword being hammered into a ploughshare on an anvil in front of a small habitat ring. Bronze, orange spark '
       'light, steel grey.',
  splash='Inside a huge orbital foundry: robotic arms take apart the grey casings of old missiles on a long line, '
         'sparks flying; at the far end glowing ingots and neat fuel canisters roll out towards cargo craft marked '
         'for distant habitats. Through a great window the Earth hangs blue in the dark, and on a pedestal by the '
         'line stands a bronze copy of a man beating a sword into a ploughshare. Steel grey, orange sparks, Earth '
         'blue.')

# ------------------------------------------------------------------ the Epilogue's reward (event-only)
B(key='HZ_LONG_PEACE', kind='REWARD', name='The Long Peace', adv='ADVISOR_CULTURE',
  eff=[('iGlobalHappiness', 2), ('iGlobalTradeRoutes', 1), ('iGlobalWarWearinessModifier', -50),
       ('GlobalCommerceModifiers', commerce(10, 10, 25))],
  flav=[('CULTURE', 3)],
  summary='granted by the Epilogue: +2 happiness and +1 trade route in every city, +10 percent gold and research and '
          '+25 percent culture in every city, -50 percent war weariness',
  help="Granted once by the Epilogue of the Concord, which follows the completion of The Concord of Sol. Cannot be "
       "built.",
  pedia="The historian John Lewis Gaddis gave the name The Long Peace, in 1986, to the decades after 1945 in which the "
        "great powers of the Earth, armed as never before, did not go to war with one another. The chroniclers of the "
        "Stellar age borrow the name for what follows the Concord: generations in which the worlds of one star argue, "
        "compete and disagree, and do not fight.",
  strategy="The lasting reward of the Concord: happiness, gold, research and culture, one more trade route in every "
           "city and far less war weariness.",
  icon='An olive branch laid across a closed book with a small golden Sun on its cover. Olive green, gold, deep '
       'blue.')

# ---------------------------------------------------------------- the vote source and its votes (template 8c)
VOTE_SOURCE = dict(
    interval=5,
    popup="As First Speaker of Sol you may put one article of the Charter of Sol before the General Assembly of Sol.",
    speaker='Speaker of the General Assembly of Sol')

# key, kind ('speaker' / 'charter'), threshold, effect tags, text
VOTES = [
    ('HZ_FIRST_SPEAKER', 'speaker', 51, [('bSecretaryGeneral', 1)],
     'General Assembly of Sol: election of the First Speaker of Sol (a majority of all votes; proposes the articles '
     'of the Charter)'),
    ('HZ_CHARTER_NAVIGATION', 'charter', 51, [('bOpenBorders', 1)],
     'Charter of Sol, Article 1: Freedom of Navigation (Open Borders between all members)'),
    ('HZ_CHARTER_CUSTOMS_UNION', 'charter', 51, [('bFreeTrade', 1)],
     'Charter of Sol, Article 2: Customs Union of Sol (Free Trade)'),
    ('HZ_CHARTER_TRANSIT', 'charter', 51, [('iTradeRoutes', 1)],
     'Charter of Sol, Article 3: Universal Transit (+1 Trade Route ([ICON_TRADE]) in all cities)'),
    ('HZ_CHARTER_NUCLEAR_FREE', 'charter', 51, [('bNoNukes', 1)],
     'Charter of Sol, Article 4: A Solar System Free of Nuclear Weapons (no nuclear weapons may be built)'),
    ('HZ_CHARTER_COMMON_DEFENCE', 'charter', 62, [('bDefensivePact', 1)],
     'Charter of Sol, Article 5: Common Defence (Defensive Pact between all members)'),
    ('HZ_CHARTER_COMMON_HERITAGE', 'charter', 51,
     [('ForceCivics', [('ForceCivic', [('CivicType', 'CIVIC_HZ_SOL_COMMONS'), ('bForce', 1)])])],
     'Charter of Sol, Article 6: Common Heritage of Sol (Global Civic - Sol Commons; while it holds it replaces the '
     'Foreign Affairs civic of every civilization)'),
]

# ---------------------------------------------------------------- the treaty chain (template 8d)
PROJECTS = [
    dict(key='DC_REPRESENTATION_CONVENTION', name='Convention on Representation', tech=WR, prereq=None,
         eff=[('iGlobalHappiness', 1)], summary='+1 happiness in every city',
         pedia="On 16 July 1787 the Constitutional Convention at Philadelphia settled, by five states to four with one "
               "divided, the question that had almost broken it: how small states and large ones could sit in one "
               "Congress. The Convention on Representation settles it for the worlds of the Sun. After years of "
               "argument the delegations sign one rule for the General Assembly of Sol: every world is counted, none "
               "by its numbers alone, and the weight of each vote follows Penrose's square root, so that a citizen of "
               "a small habitat and a citizen of Earth have the same say. Ratified, it gives every city of its "
               "signatory one more contented citizen.",
         icon='A quill pen signing a document beneath a row of planet seals of different sizes. Parchment, ink black, '
              'gold.',
         splash='A long conference table in a bright hall where delegates of many worlds, some present only as '
                'life-size screens with light-delay clocks, lean over a single document; at the head of the table a '
                'chart shows bars of different heights evened out by a square-root curve. Warm light, blue and gold.'),
    dict(key='DC_MUTUAL_INSPECTION', name='Mutual Inspection Treaty', tech=VR, prereq='DC_REPRESENTATION_CONVENTION',
         eff=[('iGlobalMaintenanceModifier', -10)], summary='-10 percent maintenance in every city',
         pedia="When the Intermediate-Range Nuclear Forces Treaty was signed on 8 December 1987, President Reagan quoted "
               "a Russian proverb, trust but verify, and Mikhail Gorbachev answered that he repeated it at every "
               "meeting. The treaty gave each side inspectors on the other's soil, and by its deadline in June 1991 "
               "some 2,692 missiles had been destroyed under their eyes. The Mutual Inspection Treaty opens every "
               "armoury, shipyard and mass driver of its signatories to the inspectors of all the others. Money once "
               "spent on guarding secrets and building against the unknown goes back to the cities.",
         icon='Two hands each holding a magnifying glass over the other\'s open toolbox. Steel grey, amber, white.',
         splash='An orbital shipyard where inspectors in suits marked with the colours of rival worlds walk along a '
                'gantry beside an unfinished hull, checking tags and sealing a control panel, while the yard\'s own '
                'engineers show them the logs on a tablet. Earth below, work lights, grey and orange.'),
    dict(key='DC_PERPETUAL_PEACE', name='Treaty of Perpetual Peace', tech=PP, prereq='DC_MUTUAL_INSPECTION',
         eff=[('iWorldHappiness', 2)], summary='+2 happiness in every city of every civilization',
         pedia="The name has been used before. On 24 January 1502 Henry VII of England and James IV of Scotland signed "
               "a Treaty of Perpetual Peace and sealed it with the marriage of James to Henry's daughter Margaret "
               "Tudor; eleven years later James went to war with England and fell at Flodden. The Treaty of Perpetual "
               "Peace of the Stellar age is drafted with that history in mind. It binds its signatories to bring "
               "every dispute before the Assembly and its courts, outlaws war between the worlds, and is renewed by "
               "every generation rather than sworn once for ever. Its benefit does not stop at its signatories: every "
               "people of the Solar System lives a little easier for it.",
         icon='Two hands clasped over a ring of planets, an olive sprig behind them. Gold, olive green, deep blue.',
         splash='A solemn signing in a great hall open to the stars: delegates of Earth, Mars, the Moon and the outer '
                'habitats sign one after another at a single desk, while screens show crowds gathered in domes and '
                'ring habitats watching; a dove-white light falls on the open treaty book. White, gold, deep blue.'),
]

# ---------------------------------------------------------------- the chronicle events and the Epilogue
TRIGGERS = []


def ev(desc, **fx):
    """One choice. Effects: culture, happyturns, gold (bGameSpeedScale), bxc=(building, COMMERCE_X, n),
    spec=(SPECIALIST_X, n), grant=building (Building + iBuildingChange 1)"""
    d = dict(fx)
    d['desc'] = desc
    return d


def trigger(name, building, news, text, art, events, source=''):
    TRIGGERS.append(dict(name=name, building=building, news=news, text=text, art=art, events=events, source=source))


C_CUL, C_GOLD, C_RES, C_ESP = 'COMMERCE_CULTURE', 'COMMERCE_GOLD', 'COMMERCE_RESEARCH', 'COMMERCE_ESPIONAGE'
GSTAT = 'SPECIALIST_GREAT_STATESMAN'

trigger('DC_ASSEMBLY_CONVENES', 'BUILDING_HZ_SOL_ASSEMBLY',
        news='The General Assembly of Sol has met for the first time, in a hall built by the %s1_civ_adjective.',
        text='The delegations have come from the furnaces of Mercury to the comet camps of the Kuiper belt, a few in '
             'person after months of travel, most as plenipotentiaries who cannot wait for orders that take hours to '
             'arrive. In the great hall of %s2_city the roll of the worlds has been called for the first time, and each '
             'has answered with a vote weighed by the square root of its people. Our clerks keep the record. How shall '
             'we mark the day?',
        art=('The first roll call', 'A circular assembly hall full of delegates of many worlds rising to their feet, '
             'a ring of screens above them showing distant delegates with light-delay clocks; a clerk at a lectern '
             'reading from a long roll.', 'Warm wood, deep blue, gold; a festive, historic moment. No text.'),
        source='UN General Assembly first session 10 January 1946 (frame only); square-root weights: Penrose 1946',
        events=[
            ev('Hold a festival of all the worlds in the city.', culture=20000, happyturns=10),
            ev('Charge the delegations for their offices and quarters.', gold=40000),
            ev('Give the Assembly a Great Statesman as its first clerk.', spec=(GSTAT, 1)),
        ])

trigger('DC_FIRST_ENVOYS', 'BUILDING_HZ_CONCORD_ENVOYS',
        news='The %s1_civ_adjective School of Interplanetary Envoys has sent its first class out to the worlds of the '
             'Sun.',
        text='Forty young envoys left %s2_city this month, each with a letter of credence, a sealed archive of treaties '
             'and the full powers that distance demands: the farthest of them will be hours from home by light and must '
             'decide alone, as the envoys of the age of sail did. Their teachers came from the old diplomatic academies '
             'of Earth and from the councils of the habitats. What shall we give the first class?',
        art=('The first class', 'A group of young envoys in formal clothes and light suit liners walking up a boarding '
             'ramp towards a sleek shuttle, each carrying a slim dispatch case; teachers wave from a balcony of an old '
             'stone academy.', 'Morning light, stone, deep blue and brass. No text.'),
        source='plenipotentiary powers before fast communication (en.wikipedia.org/wiki/Plenipotentiary)',
        events=[
            ev('Endow scholarships for students from every world.', bxc=('BUILDING_HZ_CONCORD_ENVOYS', C_CUL, 50)),
            ev('Send the envoys out with trade commissions.', gold=40000),
            ev('Keep the best graduate at home as a Great Statesman.', spec=(GSTAT, 1)),
        ])

trigger('DC_SPEAKER_ELECTED', 'BUILDING_HZ_CONCORD_SPEAKER',
        news='A %s1_civ_adjective delegate has been elected First Speaker of the General Assembly of Sol.',
        text='When the votes of the worlds were counted, ours had a majority. By the custom of the Assembly the new '
             'First Speaker was led to the chair by two delegates of rival worlds, both pretending to drag a reluctant '
             'victim, as new Speakers of the English Commons are still dragged to theirs. From now on only we may put '
             'the articles of the Charter of Sol to the vote. The news is being cried in the streets of %s2_city. How '
             'shall we use the honour?',
        art=('Led to the chair', 'Two delegates in different coloured robes of office, laughing, take the arms of a '
             'third and lead them up the steps to a high speaker\'s chair beneath a golden Sun emblem, while the '
             'chamber applauds.', 'Deep blue, gold and dark wood; warm and good-humoured. No text.'),
        source='Speaker of the House of Commons: Thomas Hungerford 1377, the dragging custom '
               '(en.wikipedia.org/wiki/Speaker_of_the_House_of_Commons_(United_Kingdom))',
        events=[
            ev('Publish the Speaker\'s rules for every world to read.', bxc=('BUILDING_HZ_CONCORD_SPEAKER', C_CUL, 75)),
            ev('Accept the trade concessions of grateful worlds.', gold=50000),
            ev('Give the city a holiday in honour of the election.', happyturns=20),
        ])

trigger('DC_CHARTER_RATIFIED', 'BUILDING_HZ_CONCORD_CHARTER',
        news='Under a %s1_civ_adjective First Speaker the General Assembly of Sol has passed most of the Charter of '
             'Sol.',
        text='Article by article the Charter has passed: open lanes, open markets, shared light. Clerks in %s2_city '
             'are copying the text into every language of the Solar System, and schools on a hundred habitats will read '
             'it aloud to children who have never seen the Earth. The Charter is ours in a way no conquest could have '
             'made it. How shall we keep it?',
        art=('The Charter', 'A great bound book open on a lectern in a quiet hall, its pages filled with columns of '
             'text in many scripts; a beam of light from a high window falls across it, and a child stands on tiptoe '
             'to look.', 'Parchment, gold, soft blue light; reverent. No text.'),
        source='frame: Charter of the United Nations, 26 June 1945 (en.wikipedia.org/wiki/Charter_of_the_United_Nations)',
        events=[
            ev('Carve the articles into the walls of the hall.', culture=25000, happyturns=10),
            ev('Collect the first dues of the customs union.', gold=60000),
            ev('Train the first judges of the Charter.', spec=(GSTAT, 1)),
        ])

trigger('DC_OPEN_SKIES', 'BUILDING_HZ_CONCORD_OPEN_SKIES',
        news='The %s1_civ_adjective are at war with no one and have opened their borders to most of the Solar '
             'System.',
        text='For the first time in our history no fleet of ours is at war, and the lanes to most of the worlds we know '
             'stand open. The customs officers of %s2_city report traders, pilgrims and students from habitats whose '
             'names they had to look up. In 1955 a President of the United States proposed open skies to a rival who '
             'refused; we have them for the asking. What shall we do with the peace?',
        art=('Open lanes', 'A busy space port seen from inside a glass concourse: small craft of many shapes and '
             'colours arriving and leaving through a wide open bay, travellers with luggage of many worlds streaming '
             'past a customs desk with no queue.', 'Bright, airy; sky blue, white and many small flag colours. No '
             'text.'),
        source='Eisenhower Open Skies proposal, Geneva 1955; Treaty on Open Skies 1992 '
               '(en.wikipedia.org/wiki/Treaty_on_Open_Skies)',
        events=[
            ev('Welcome the travellers with a festival.', culture=20000, happyturns=10),
            ev('Tax the new traffic lightly.', gold=50000),
            ev('Open the city\'s archives and laboratories to the visitors.', bxc=('BUILDING_HZ_CONCORD_OPEN_SKIES',
                                                                                 C_RES, 100)),
        ])

trigger('DC_LAST_WARHEAD', 'BUILDING_HZ_PLOUGHSHARE_FOUNDRY',
        news='The %s1_civ_adjective Ploughshare Foundry has taken apart the last warhead of the old arsenals.',
        text='The last of them came in under guard and was taken apart in an afternoon, watched by inspectors from every '
             'rival world. Its fissile core will fuel the lights of %s2_city and its casing will become hull plate for '
             'a school ship. On Earth the Megatons to Megawatts programme turned old warheads into power for twenty '
             'years; this is meant to be for good. How shall we mark it?',
        art=('The last warhead', 'A grey cone-shaped warhead casing, opened and empty, lies on a clean workbench in a '
             'bright orbital workshop; inspectors in different coloured suits watch as an engineer lifts out a small '
             'sealed canister, and through the window the Earth glows blue.', 'Steel grey, white light, Earth blue; '
             'quiet relief. No text.'),
        source='Megatons to Megawatts 1993-2013 (en.wikipedia.org/wiki/Megatons_to_Megawatts_Program)',
        events=[
            ev('Keep a fragment of the casing in the city as a memorial.', culture=25000, happyturns=10),
            ev('Sell the recovered metals and fuel.', gold=60000),
            ev('Give the foundry\'s engineers the next great work.', spec=('SPECIALIST_GREAT_ENGINEER', 1)),
        ])

EPILOGUE = dict(
    name='DC_EPILOGUE', building='BUILDING_HZ_CONCORD_FINALE',
    news='The %s1_civ_adjective have completed the Concord of Sol: the worlds of the Sun are bound by one covenant of '
         'peace.',
    text='It did not end with a battle, nor with a signature. It ended with a habit. The last delegations came in, the '
         'roll of the worlds was called, and the Concord of Sol was read out in %s2_city to the whole Solar System at '
         'once, arriving at each world as fast as light allowed: on the Moon a second later, on Mars some minutes later, '
         'at the comet camps of the Kuiper belt in the small hours of the next day. Nobody cheered at the same moment, '
         'and everyone cheered.[NEWLINE][NEWLINE]What the Concord binds is modest and enormous. No world may arm '
         'against another. The light of the Sun is shared by register and treaty. The great works that remain, the '
         'swarm, the moving of moons, the slow steering of the Sun itself, are begun by all together or not at all. '
         'Quarrels go on; they are taken to the Assembly and its courts. Children grow up for whom war is a word in '
         'their history lessons, like plague and famine before it.[NEWLINE][NEWLINE]In 1795 Kant hoped that a '
         'federation of free states would one day spread until it took in every nation. It took the worlds of one '
         'star some centuries to prove him right. The chroniclers will call what follows the Long Peace of Sol.',
    art=('The Concord of Sol', 'The whole Solar System drawn as one quiet night scene: Earth and Moon in the '
         'foreground, Mars and the giant planets beyond, and from a ring-shaped hall above Earth thin lines of soft '
         'light spread to every world and habitat at once, each world answering with a small light of its own.',
         'Deep blue, gold and white; peaceful and complete. No text.'),
    source='Kant 1795 (Second Definitive Article); Gaddis, The Long Peace (1986)',
    events=[ev('Let the Long Peace of Sol begin.', grant='BUILDING_HZ_LONG_PEACE')])

# ---------------------------------------------------------------- concept pages (guide 5.3: what it is; how to walk it)
CONCEPTS = [
    ('CONCEPT_HZ_DC_CONCORD', 'Destiny of the Concord',
     "The Concord is one of the five destinies of the Stellar age: a civilization binds the Solar System together by "
     "consent rather than conquest. It is the [LINK=VICTORY_HZ_CONCORD]Concord[\\LINK] victory, and its progress is "
     "shown on the victory screen as five stations, each a building your team must own.[PARAGRAPH:2][BOLD]The five "
     "stations[\\BOLD][NEWLINE][ICON_BULLET][LINK=BUILDING_HZ_CONCORD_ENVOYS]School of Interplanetary Envoys[\\LINK] - "
     "built: a National Wonder.[NEWLINE][ICON_BULLET][LINK=BUILDING_HZ_CONCORD_SPEAKER]First Speaker of Sol[\\LINK] - "
     "granted when a player of your team is elected First Speaker of the [LINK=BUILDING_HZ_SOL_ASSEMBLY]General "
     "Assembly of Sol[\\LINK].[NEWLINE][ICON_BULLET][LINK=BUILDING_HZ_CONCORD_CHARTER]The Charter of Sol[\\LINK] - "
     "granted while you hold the First Speaker and at least four of the six articles of the Charter are in force."
     "[NEWLINE][ICON_BULLET][LINK=BUILDING_HZ_CONCORD_OPEN_SKIES]Open Skies[\\LINK] - granted when you are at war with "
     "nobody and have open borders with at least half of the civilizations you know.[NEWLINE][ICON_BULLET]"
     "[LINK=BUILDING_HZ_CONCORD_FINALE]The Concord of Sol[\\LINK] - the finale, a World Wonder that needs the other "
     "four.[PARAGRAPH:2]The granted stations are put into your capital at the start of a turn on which their condition "
     "holds, and they are kept for good, even if the condition is lost later. The finale wins the victory at the end of "
     "the turn it is completed, if the Concord victory is switched on.[PARAGRAPH:2][BOLD]Mastery games[\\BOLD][NEWLINE]"
     "While the Mastery victory is switched on, no other victory ends the game. Completing the Concord then records the "
     "destiny as fulfilled, and the [BOLD]Epilogue[\\BOLD] tells its ending and grants [LINK=BUILDING_HZ_LONG_PEACE]The "
     "Long Peace[\\LINK], a lasting reward for the whole civilization. The Epilogue comes in every game, Mastery or "
     "not.[PARAGRAPH:2][BOLD]Why the Concord[\\BOLD][NEWLINE]The road rewards peace: envoys and legations, a parliament "
     "of worlds, treaties of inspection and of common heritage. It is the only destiny that the votes and the goodwill "
     "of other civilizations can decide."),
    ('CONCEPT_HZ_DC_CONCORD_ROAD', 'The Road to the Concord',
     "[BOLD]1. The envoys.[\\BOLD] Research [LINK=TECH_HZ_COMMONS_GOVERNANCE]Commons Governance[\\LINK] and own the "
     "crowns of two threads of knowledge, the [LINK=BUILDING_HZ_CAPSTONE_SEAL]capstone of the Seal[\\LINK] (statecraft) "
     "and the [LINK=BUILDING_HZ_CAPSTONE_ALTAR]capstone of the Altar[\\LINK] (ideas), then build the "
     "[LINK=BUILDING_HZ_CONCORD_ENVOYS]School of Interplanetary Envoys[\\LINK]. It gives Envoy specialist slots, as do "
     "the [LINK=BUILDING_HZ_HABITAT_LEGATION]Habitat Legation[\\LINK] and the [LINK=BUILDING_HZ_ENVOYS_QUARTER]Envoys' "
     "Quarter[\\LINK] of your space cities.[PARAGRAPH:2][BOLD]2. The Assembly.[\\BOLD] With "
     "[LINK=TECH_HZ_WEIGHTED_REPRESENTATION]Weighted Representation[\\LINK] any civilization may build the "
     "[LINK=BUILDING_HZ_SOL_ASSEMBLY]General Assembly of Sol[\\LINK], a World Wonder on Earth. From then on the "
     "Assembly meets every five turns at Normal speed (longer on slower speeds). Every civilization with people is a "
     "member and votes with its population. The builder of the hall is always a candidate for First Speaker; the other "
     "candidate is the member with the most votes. The First Speaker is elected at the first session and at every fifth "
     "session after it, and again at the next session whenever no candidate wins. To win you need a majority of ALL the "
     "votes of the Assembly. Computer players vote for themselves when they are candidates, otherwise for the "
     "candidate they like best, and abstain if they like neither, so goodwill counts as much as population.[PARAGRAPH:2][BOLD]3. The Charter.[\\BOLD] "
     "At every session without an election the First Speaker puts one article of the Charter of Sol to the vote: "
     "Freedom of Navigation (open borders), Customs Union (free trade), Universal Transit (one more trade route in every "
     "city), a Solar System free of nuclear weapons, Common Defence (a defensive pact between all members; it needs 62 "
     "percent of the votes, the others 51) and Common Heritage: while it holds, the civic "
     "[LINK=CIVIC_HZ_SOL_COMMONS]Sol Commons[\\LINK] replaces the Foreign Affairs civic of every civilization, member "
     "or not. An article that passes stays in force until the Assembly votes it down. Four articles in force while "
     "you hold the chair bring The Charter of Sol.[PARAGRAPH:2][BOLD]4. Open "
     "Skies.[\\BOLD] Make peace with everyone and sign open borders with at least half of the civilizations you have "
     "met; the station is checked every fifth turn.[PARAGRAPH:2][BOLD]5. The finale.[\\BOLD] With "
     "[LINK=TECH_HZ_PERPETUAL_PEACE]Perpetual Peace[\\LINK] build [LINK=BUILDING_HZ_CONCORD_FINALE]The Concord of "
     "Sol[\\LINK] (150,000 [ICON_PRODUCTION] before modifiers; gold cannot buy it).[PARAGRAPH:2][BOLD]Along the "
     "way[\\BOLD][NEWLINE][ICON_BULLET]The treaties: [LINK=PROJECT_HZ_DC_REPRESENTATION_CONVENTION]Convention on "
     "Representation[\\LINK], [LINK=PROJECT_HZ_DC_MUTUAL_INSPECTION]Mutual Inspection Treaty[\\LINK] and "
     "[LINK=PROJECT_HZ_DC_PERPETUAL_PEACE]Treaty of Perpetual Peace[\\LINK], projects that each need the one "
     "before.[NEWLINE][ICON_BULLET]The civic of Purpose that serves this road: "
     "[LINK=CIVIC_HZ_LEAGUE_OF_PEACE]League of Peace[\\LINK].[NEWLINE][ICON_BULLET]The wonders of the road: "
     "[LINK=BUILDING_HZ_INTERPLANETARY_MONITORING_SYSTEM]"
     "Interplanetary Monitoring System[\\LINK], [LINK=BUILDING_HZ_SOLAR_COMMONS_AUTHORITY]Solar Commons "
     "Authority[\\LINK], [LINK=BUILDING_HZ_PLOUGHSHARE_FOUNDRY]Ploughshare Foundry[\\LINK]."),
]


# ====================================================================================== SCHEMA ORDER
def schema_order(fname, etype):
    s = io.open(os.path.join(SCHEMA, fname), encoding='utf-8', errors='replace').read()
    s = re.sub(r'<!--.*?-->', lambda m: ' ' * len(m.group(0)), s, flags=re.S)
    m = re.search(r'<ElementType name="%s"[^>]*>(.*?)</ElementType>' % etype, s, re.S)
    if not m:
        sys.exit('schema %s has no %s' % (fname, etype))
    return re.findall(r'<element type="([^"]+)"', m.group(1))


ORDER = {
    'BuildingInfo': schema_order('C2C_CIV4BuildingsSchema.xml', 'BuildingInfo'),
    'EventTriggerInfo': schema_order('C2C_CIV4EventSchema.xml', 'EventTriggerInfo'),
    'EventInfo': schema_order('C2C_CIV4EventSchema.xml', 'EventInfo'),
    'ProjectInfo': schema_order('C2C_CIV4GameInfoSchema.xml', 'ProjectInfo'),
    'VoteInfo': schema_order('C2C_CIV4GameInfoSchema.xml', 'VoteInfo'),
    'VoteSourceInfo': schema_order('C2C_CIV4GameInfoSchema.xml', 'VoteSourceInfo'),
}
# ConstructCondition is read by the DLL but missing from the schema: keep it where batch AX has it (after MapCategoryTypes)
_bo = ORDER['BuildingInfo']
_bo.insert(_bo.index('MapCategoryTypes') + 1, 'ConstructCondition')


def ordered(kind, pairs):
    order = ORDER[kind]
    for tag, _ in pairs:
        if tag not in order:
            sys.exit('%s: tag %s is not in the schema' % (kind, tag))
    return sorted(pairs, key=lambda p: order.index(p[0]))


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


def entry(kind, pairs, ind=2):
    out = ['%s<%s>' % ('\t' * ind, kind)]
    for tag, v in ordered(kind, pairs):
        emit_value(out, ind + 1, tag, v)
    out.append('%s</%s>' % ('\t' * ind, kind))
    return out


def is_space(e):
    return any(c != 'MAPCATEGORY_EARTH' for c in e['cats'])


def bcost(e):
    if e['kind'] in ('MARKER', 'REWARD'):
        return -1
    if e['kind'] == 'FINALE':
        return e['cost']
    return cost(e['tech'], e['kind'])


def building_xml(e):
    t = 'BUILDING_' + e['key']
    k = e['kind']
    L = [('Type', t), ('Description', 'TXT_KEY_' + t), ('Civilopedia', 'TXT_KEY_' + t + '_PEDIA'),
         ('Strategy', 'TXT_KEY_' + t + '_STRATEGY'), ('Advisor', e['adv']), ('ArtDefineTag', 'ART_DEF_' + t),
         ('fVisibilityPriority', 1)]
    if e.get('help'):
        L.append(('Help', 'TXT_KEY_' + t + '_HELP'))
    movie = e.get('movie', 'ART_DEF_MOVIE_' + e['key'])
    if k in ('WW', 'FINALE'):
        L += [('iMaxGlobalInstances', 1), ('MovieDefineTag', movie)]
    elif k == 'NW':
        L += [('iMaxPlayerInstances', 1), ('MovieDefineTag', movie)]
    if e.get('station'):
        L.append(('VictoryThresholds', threshold()))
    if k in ('MARKER', 'REWARD'):
        L += [('MapCategoryTypes', cats(SOL)), ('iCost', -1), ('bNeverCapture', 1), ('bNukeImmune', 1),
              ('iAsset', 4)]
    else:
        L += [('MapCategoryTypes', cats(e['cats'])), ('PrereqTech', e['tech']), ('iCost', bcost(e))]
        sizes = {'REG': (1, 1, 1, 1), 'NW': (1, 0, 0, 1), 'WW': (2, 0, 1, 2), 'FINALE': (3, 0, 2, 3)}[k]
        L += [('iCostSizeModifier', sizes[0]), ('iCostCountModifier', sizes[1]),
              ('iCostMaterialsModifier', sizes[2]), ('iCostComplexityModifier', sizes[3])]
        L.append(('iHurryCostModifier', 10000 if (is_space(e) or k == 'FINALE') else 100))
        L.append(('ConstructSound', e['sound']))
        if k in ('WW', 'FINALE'):
            # r8-rev-destiny: the finale is destroyed on capture (iConquestProb 0), as DK/DG/DV's finales and the
            # Dyson Swarm Coordinator - a conqueror must not win the Concord or receive its Epilogue by capture.
            L += [('iConquestProb', 0 if k == 'FINALE' else 100), ('bNukeImmune', 1), ('iAsset', 20)]
        elif k == 'NW':
            L += [('bNeverCapture', 1), ('bNukeImmune', 1), ('iAsset', 10)]
        else:
            L += [('iConquestProb', 66 if is_space(e) else 75), ('iAsset', 4)]
        L += e.get('gates', [])
    L += e['eff']
    if e.get('gp'):
        L += [('GreatPeopleUnitType', e['gp'][0]), ('iGreatPeopleRateChange', e['gp'][1])]
    L.append(('Flavors', flavors(e['flav'])))
    return entry('BuildingInfo', L)


def vote_source_xml():
    L = [('Type', SOURCE), ('Description', 'TXT_KEY_BUILDING_HZ_SOL_ASSEMBLY'),
         ('PopupText', 'TXT_KEY_POPUP_HZ_SOL_ASSEMBLY_ELECTION'), ('SecretaryGeneralText', 'TXT_KEY_HZ_SOL_ASSEMBLY_SPEAKER'),
         ('iVoteInterval', VOTE_SOURCE['interval']), ('FreeSpecialist', 'NONE'), ('Civic', 'NONE'),
         ('ReligionYields', ('raw', [])), ('ReligionCommerces', ('raw', []))]
    return entry('VoteSourceInfo', L)


VOTE_FLAGS = ['iTradeRoutes', 'bSecretaryGeneral', 'bVictory', 'bFreeTrade', 'bNoNukes', 'bDefensivePact',
              'bOpenBorders', 'bForcePeace', 'bForceNoTrade', 'bForceWar', 'bAssignCity']


def vote_xml(v):
    key, kind, th, fx, text = v
    fxd = dict(fx)
    L = [('Type', 'VOTE_' + key), ('Description', 'TXT_KEY_VOTE_' + key), ('iPopulationThreshold', th),
         ('bCityVoting', 0), ('bCivVoting', 0), ('iMinVoters', 3), ('iStateReligionVotePercent', 0)]
    for f in VOTE_FLAGS:
        L.append((f, fxd.get(f, 0)))
    L.append(('ForceCivics', fxd['ForceCivics'] if 'ForceCivics' in fxd else ('raw', [])))
    L.append(('DiploVotes', [('DiploVote', [('DiploVoteType', SOURCE), ('bValid', 1)])]))
    return entry('VoteInfo', L)


def project_xml(p):
    t = 'PROJECT_HZ_' + p['key']
    art = 'hz_proj_' + p['key'].lower()
    L = [('Type', t), ('Description', 'TXT_KEY_' + t), ('Civilopedia', 'TXT_KEY_' + t + '_PEDIA'),
         ('Strategy', 'TXT_KEY_' + t + '_STRATEGY'), ('TechPrereq', p['tech']), ('iMaxTeamInstances', 1),
         ('iCost', cost(p['tech'], 'PROJECT')), ('Button', 'Art/Interface/Buttons/Horizons/%s.dds' % art),
         # r8-rev-destiny: art\build_art.py makes ART_DEF_MOVIE_HZ_<NAME> for the splash hz_proj_<name>, never _PROJ_
         ('MovieDefineTag', 'ART_DEF_MOVIE_' + t[len('PROJECT_'):]),
         ('MapCategoryTypes', cats(EARTH + ORBIT))]
    if p['prereq']:
        L.append(('PrereqProjects', [('PrereqProject', [('ProjectType', 'PROJECT_HZ_' + p['prereq']),
                                                        ('iNeeded', 1)])]))
    L += p['eff']
    return entry('ProjectInfo', L)


BUTTON = ',Art/Interface/Buttons/Process/Blank.dds,Art/Interface/Buttons/Beyond_the_Sword_Atlas.dds,8,5'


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


def trigger_xml(t):
    L = [('Type', ttype(t)), ('WorldNewsTexts', [('Text', k_news(t))]),
         ('TriggerTexts', [('TriggerText', [('Text', k_text(t)), ('Era', 'NONE')])]),
         ('EventArt', 'Art/Event_Images/Horizons/%s.dds' % art_id(t)), ('iPercentGamesActive', 100),
         ('iWeight', -1), ('BuildingsRequired', [('Building', t['building'])]), ('iNumBuildings', 1),
         ('Events', [('Event', etype(t, i + 1)) for i in range(len(t['events']))]),
         ('bPickCity', 1), ('bShowPlot', 0)]
    return entry('EventTriggerInfo', L)


def event_xml(t, i, e):
    L = [('Type', etype(t, i)), ('Description', k_desc(t, i)), ('bPickCity', 1), ('Button', BUTTON),
         ('iAIValue', 1)]
    if e.get('gold'):
        L += [('iGold', e['gold']), ('bGameSpeedScale', 1)]
    if e.get('culture'):
        L.append(('iCulture', e['culture']))
    if e.get('happyturns'):
        L.append(('iHappyTurns', e['happyturns']))
    if e.get('bxc'):
        b, c, n = e['bxc']
        L.append(('BuildingExtraCommerces', [('BuildingExtraCommerce', [('Building', b), ('CommerceType', c),
                                                                       ('iExtraCommerce', n)])]))
    if e.get('spec'):
        L.append(('FreeSpecialistCounts', [('FreeSpecialistCount', [('SpecialistType', e['spec'][0]),
                                                                   ('iFreeSpecialistCount', e['spec'][1])])]))
    if e.get('grant'):
        L += [('Building', e['grant']), ('iBuildingChange', 1)]
    return entry('EventInfo', L)


def write(path, text):
    d = os.path.dirname(path)
    if not os.path.isdir(d):
        os.makedirs(d)
    io.open(path, 'w', encoding='ascii', newline='\n').write(text)


def all_triggers():
    return TRIGGERS + [EPILOGUE]


def text_entries():
    """(key, text, kind) - kind decides the word-count range of the self-check"""
    out = []
    for t in sorted(PLAN_DC, key=lambda x: (float(PLAN_DC[x]['x_new']), x)):
        adv, fl, effx, qs, pedia, quote, strat, icon = TECHS[t]
        base = 'TXT_KEY_' + t
        out += [(base, PLAN_DC[t]['name'], 'name'), (base + '_PEDIA', pedia, 'techpedia'),
                (base + '_QUOTE', quote, 'quote'), (base + '_STRATEGY', strat, 'strategy')]
    for e in SPEC:
        t = 'TXT_KEY_BUILDING_' + e['key']
        out += [(t, e['name'], 'name'), (t + '_PEDIA', e['pedia'], 'pedia'), (t + '_STRATEGY', e['strategy'], 'strategy')]
        if e.get('help'):
            out.append((t + '_HELP', e['help'], 'help'))
    out += [('TXT_KEY_POPUP_HZ_SOL_ASSEMBLY_ELECTION', VOTE_SOURCE['popup'], 'line'),
            ('TXT_KEY_HZ_SOL_ASSEMBLY_SPEAKER', VOTE_SOURCE['speaker'], 'name')]
    for v in VOTES:
        out.append(('TXT_KEY_VOTE_' + v[0], v[4], 'vote'))
    for p in PROJECTS:
        t = 'TXT_KEY_PROJECT_HZ_' + p['key']
        out += [(t, p['name'], 'name'), (t + '_PEDIA', p['pedia'], 'pedia'),
                (t + '_STRATEGY', 'A treaty of the Concord, a project your team completes once: %s.%s' % (
                    p['summary'], (' It needs the %s first.' % [q['name'] for q in PROJECTS
                                                                 if q['key'] == p['prereq']][0]) if p['prereq'] else ''),
                 'strategy')]
    for t in all_triggers():
        out.append((k_news(t), t['news'], 'news'))
        out.append((k_text(t), t['text'], 'epilogue' if t is EPILOGUE else 'body'))
        for i, e in enumerate(t['events']):
            out.append((k_desc(t, i + 1), e['desc'], 'button'))
    for ctype, name, body in CONCEPTS:
        k = 'TXT_KEY_' + ctype
        out += [(k, name, 'name'), (k + '_PEDIA', body, 'concept')]
    return out


def words(s):
    s = re.sub(r'\[[^\]]*\]', ' ', s)
    return len(re.findall(r"[A-Za-z0-9][A-Za-z0-9'.,-]*", re.sub(r'%s\d+_[a-z_]+', 'X', s)))


LIMITS = {'techpedia': (120, 200), 'pedia': (60, 160), 'body': (60, 100), 'epilogue': (150, 300), 'button': (3, 14),
          'news': (8, 30), 'strategy': (10, 60), 'help': (12, 70), 'concept': (150, 700), 'vote': (5, 30)}


def selfcheck():
    bad = []
    for k, v, kind in text_entries():
        if any(ord(ch) > 127 for ch in v) or any(ch in v for ch in '<>&') or re.search(r'%(?!s[12]_)', v) or '--' in v:
            bad.append('%s: forbidden character' % k)
        lim = LIMITS.get(kind)
        n = words(v)
        if lim and not lim[0] <= n <= lim[1]:
            bad.append('%s: %d words, want %d-%d' % (k, n, lim[0], lim[1]))
        if kind == 'quote' and (len(v) > 220 or not re.match(r'^".+" - [A-Z]', v)):
            bad.append('%s: quote format / length %d' % (k, len(v)))
    missing = [t for t in PLAN_DC if t not in TECHS] + [t for t in TECHS if t not in PLAN_DC]
    if missing:
        bad.append('techs not matching the plan: %s' % missing)
    for t in TRIGGERS:
        if len(t['events']) != 3:
            bad.append('%s: %d choices' % (t['name'], len(t['events'])))
        if not any(not e.get('culture') and not e.get('gold') for e in t['events']):
            bad.append('%s: no free choice without culture' % t['name'])
    if bad:
        print('\n'.join(bad))
        sys.exit('gen_dc: self-check FAILED (%d)' % len(bad))


def head(root, ns, comment):
    return ["<?xml version='1.0' encoding='UTF-8'?>", '<!-- %s Generated by HorizonsDev/staging/DC/_work/gen_dc.py - '
            'edit there. -->' % comment, '<%s xmlns="x-schema:../../XML/Schema/%s">' % (root, ns)]


def main():
    selfcheck()
    mods = os.path.join(DC, 'Modules', 'Horizons')
    gen = 'Horizons module, batch DC (round 8 "Crescendo", the Concord):'

    x = head('Civ4BuildingInfos', 'C2C_CIV4BuildingsSchema.xml',
             '%s stations, the General Assembly of Sol, buildings and wonders of the road, the Epilogue\'s reward.' % gen)
    x.append('\t<BuildingInfos>')
    for e in SPEC:
        x += building_xml(e)
    x += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    write(os.path.join(mods, 'Horizons_DC_CIV4BuildingInfos.xml'), '\n'.join(x))

    x = head('Civ4VoteSourceInfos', 'C2C_CIV4GameInfoSchema.xml', '%s the vote source of the General Assembly of Sol.'
             % gen)
    x += ['\t<VoteSourceInfos>'] + vote_source_xml() + ['\t</VoteSourceInfos>', '</Civ4VoteSourceInfos>', '']
    write(os.path.join(mods, 'Horizons_DC_CIV4VoteSourceInfos.xml'), '\n'.join(x))

    x = head('Civ4VoteInfo', 'C2C_CIV4GameInfoSchema.xml', '%s the First Speaker election and the six articles of '
             'the Charter of Sol (no victory vote).' % gen)
    x.append('\t<VoteInfos>')
    for v in VOTES:
        x += vote_xml(v)
    x += ['\t</VoteInfos>', '</Civ4VoteInfo>', '']
    write(os.path.join(mods, 'Horizons_DC_CIV4VoteInfo.xml'), '\n'.join(x))

    x = head('Civ4ProjectInfo', 'C2C_CIV4GameInfoSchema.xml', '%s the treaty chain (three team projects).' % gen)
    x.append('\t<ProjectInfos>')
    for p in PROJECTS:
        x += project_xml(p)
    x += ['\t</ProjectInfos>', '</Civ4ProjectInfo>', '']
    write(os.path.join(mods, 'Horizons_DC_CIV4ProjectInfo.xml'), '\n'.join(x))

    tx = head('Civ4EventTriggerInfos', 'C2C_CIV4EventSchema.xml', '%s six chronicle events and the Epilogue (iWeight -1, '
              'not recurring, not paced). Pure XML.' % gen)
    ex = head('Civ4EventInfos', 'C2C_CIV4EventSchema.xml', '%s the choices of the chronicle events and the Epilogue.'
              % gen)
    tx.append('\t<EventTriggerInfos>')
    ex.append('\t<EventInfos>')
    for t in all_triggers():
        tx += trigger_xml(t)
        for i, e in enumerate(t['events']):
            ex += event_xml(t, i + 1, e)
    tx += ['\t</EventTriggerInfos>', '</Civ4EventTriggerInfos>', '']
    ex += ['\t</EventInfos>', '</Civ4EventInfos>', '']
    write(os.path.join(mods, 'Horizons_DC_CIV4EventTriggerInfos.xml'), '\n'.join(tx))
    write(os.path.join(mods, 'Horizons_DC_CIV4EventInfos.xml'), '\n'.join(ex))

    cx = ['<?xml version="1.0"?>', '<!-- %s two concept pages. Generated by HorizonsDev/staging/DC/_work/gen_dc.py - '
          'edit there. -->' % gen,
          '<Civ4NewConceptInfos xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
          'xsi:noNamespaceSchemaLocation="..\\..\\Xml\\Schema\\Caveman2Cosmos.xsd">', '\t<NewConceptInfos>']
    for ctype, name, body in CONCEPTS:
        cx += ['\t\t<NewConceptInfo>', '\t\t\t<Type>%s</Type>' % ctype, '\t\t\t<Description>TXT_KEY_%s</Description>'
               % ctype, '\t\t\t<Civilopedia>TXT_KEY_%s_PEDIA</Civilopedia>' % ctype, '\t\t</NewConceptInfo>']
    cx += ['\t</NewConceptInfos>', '</Civ4NewConceptInfos>', '']
    write(os.path.join(mods, 'Horizons_DC_CIV4NewConceptInfos.xml'), '\n'.join(cx))

    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, v, kind in text_entries():
        txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % esc(v), '\t</TEXT>']
    txt += ['</Civ4GameText>', '']
    write(os.path.join(DC, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_DC_CIV4GameText.xml'), '\n'.join(txt))

    rows = ['type\tadvisor\tflavors\teffects\tquote_source']
    for t in sorted(PLAN_DC, key=lambda x: (float(PLAN_DC[x]['x_new']), x)):
        adv, fl, effx, qs = TECHS[t][:4]
        rows.append('\t'.join((t, adv, fl, effx, qs)))
    write(os.path.join(DC, 'techs_DC.tsv'), '\n'.join(rows) + '\n')

    art = ['id\tkind\tsubject\tbrief']
    for t in sorted(PLAN_DC, key=lambda x: (float(PLAN_DC[x]['x_new']), x)):
        art.append('\t'.join(('hz_tech_' + t[len('TECH_HZ_'):].lower(), 'icon', PLAN_DC[t]['name'] + ' (technology)',
                              TECHS[t][7] + ' One bold object that reads at 48 pixels; no text.')))
    for e in SPEC:
        i = 'hz_' + e['key'][len('HZ_'):].lower()
        label = {'REG': 'building', 'NW': 'National Wonder', 'WW': 'World Wonder', 'FINALE': 'World Wonder, finale',
                 'MARKER': 'destiny marker', 'REWARD': 'event-only building'}[e['kind']]
        art.append('\t'.join((i, 'icon', '%s (%s)' % (e['name'], label),
                              e['icon'] + ' Button icon: one bold silhouette, readable at 64 px; no text.')))
        if e['kind'] in ('NW', 'WW', 'FINALE'):
            art.append('\t'.join((i, 'splash', '%s (%s)' % (e['name'], label),
                                  e['splash'] + ' %s splash; no readable text.' % label)))
    for p in PROJECTS:
        i = 'hz_proj_' + p['key'].lower()
        art.append('\t'.join((i, 'icon', p['name'] + ' (project)', p['icon'] + ' Button icon, readable at 64 px; no '
                                                                             'text.')))
        art.append('\t'.join((i, 'splash', p['name'] + ' (project)', p['splash'] + ' Project splash; no readable '
                                                                                 'text.')))
    for t in all_triggers():
        title, subject, notes = t['art']
        art.append('\t'.join((art_id(t), 'event', title, '%s %s 256x256, used by %s.' % (subject, notes, ttype(t)))))
    write(os.path.join(DC, 'art_DC.tsv'), '\n'.join(art) + '\n')

    print('written: %d buildings, %d votes, %d projects, %d triggers, %d concepts, %d text entries, %d art rows'
          % (len(SPEC), len(VOTES), len(PROJECTS), len(all_triggers()), len(CONCEPTS), len(text_entries()),
             len(art) - 1))
    if '--table' in sys.argv:
        print('| name | class | technology | cost | effect |\n|---|---|---|---|---|')
        for e in SPEC:
            print('| %s | %s | %s | %s | %s |' % (e['name'], e['kind'], e.get('tech', '-') or '-', bcost(e),
                                                  e['summary']))
        for p in PROJECTS:
            print('| %s | project | %s | %d | %s |' % (p['name'], p['tech'], cost(p['tech'], 'PROJECT'), p['summary']))


if __name__ == '__main__':
    main()
