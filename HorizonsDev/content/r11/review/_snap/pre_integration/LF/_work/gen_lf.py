# -*- coding: ascii -*-
"""Generator for Horizons batch LF (round 11 "Grandeur"): the thread "the Frost" - cold.

    python gen_lf.py

ONE table (the data section below) holds every name, number and text of the batch. It writes:
  Modules\\Horizons\\Horizons_LF_CIV4BuildingInfos.xml        ordinary buildings (Earth, orbital, lunar), World Wonders, capstone
  Modules\\Horizons\\Horizons_LF_CIV4UnitInfos.xml            one merchant ship (deep copy of a live unit + edit list)
  Modules\\Horizons\\Horizons_LF_CIV4ArtDefines_Unit.xml      its art define (live model, own button)
  XML\\GameText\\Modules\\Horizons\\Horizons_LF_CIV4GameText.xml   buildings, unit, the four texts of each technology
  techs_LF.tsv, art_LF.tsv, rehome_LF.tsv, gp_names_LF.tsv, hints_LF.json
Edit here and re-run; never hand-edit the generated files. notes_LF.md is written by hand.

Prices (ROUND11_GUIDE 4.2): read from content\\r11\\TECH_PLAN_R11.tsv (rows of round 11, thread LF) every run; a
technology not yet in the plan gets a PROVISIONAL cost_col = the middle cost_col of the live technologies of its draft
era, and one line "PROVISIONAL: <type>" is printed for it.

Switch: USE_TRADITION - the capstone's free promotion PROMOTION_HZ_TRADITION_FROST (batch NA writes the promotion).
"""
import copy, io, json, os, re, statistics, sys

from lxml import etree

USE_TRADITION = True     # wanted; switched off automatically below while no staged / installed file defines the promotion

HERE = os.path.dirname(os.path.abspath(__file__))
LF = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(LF))
MOD = os.path.dirname(HZ)
R11 = os.path.join(HZ, 'content', 'r11')
PLAN = os.path.join(R11, 'TECH_PLAN_R11.tsv')
DRAFT = os.path.join(R11, 'TECH_DRAFT_R11.tsv')
FINAL = os.path.join(R11, 'TECH_PLAN_R11.final')
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs_r11_installed.json'), encoding='utf-8'))
COST_BASE = dict((int(k), v) for k, v in R['cost_base'].items())
EARTH = ['MAPCATEGORY_EARTH']
ORBITAL = ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_SOLAR_SYSTEM']    # "orbital building" of ROUND9_GUIDE 2
LUNAR = ['MAPCATEGORY_LUNAR']                                     # named world (DECISIONS_R11 10, PH ruling)
MULT = {'REG': 1, 'NW': 2, 'WW': 6}
THREAD = 'FROST'
BATCH = 'LF'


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

    A technology with a round-11 row of thread LF in TECH_PLAN_R11.tsv takes the plan's values (state 'plan'); one
    without keeps the draft row with a PROVISIONAL cost_col (state 'draft'). A placed `spare` row of the thread joins
    the list and must then get texts and a building (the generator stops until it has them)."""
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
        elif r.get('priority') == 'must' and not os.path.isfile(FINAL):
            # review r11-rev-t6: once TECH_PLAN_R11.final exists only the plan counts (DECISIONS_R11 9, 18); the two
            # dropped LF technologies (Cryogenic Depots, Induced Torpor) are then simply absent
            e = era_key(r['era'])
            rows[t] = dict(name=r['name'], era=e, cost_col=prov[e], x=float(prov[e]), state='draft',
                           orp=r.get('from', ''), andp=r.get('also', ''), req=r.get('to', ''))
            provisional.append(t)
    src = 'plan' if not provisional else ('draft' if len(provisional) == len(rows) else 'plan + draft')
    return rows, provisional, src


PLAN_LF, PROVISIONAL, PLAN_SOURCE = plan_rows()


def tradition_known():
    """PROMOTION_HZ_TRADITION_FROST is written by batch NA (guide 3.1); emit the block only once a file defines it."""
    want = '<Type>PROMOTION_HZ_TRADITION_%s</Type>' % THREAD
    for root in (os.path.join(HZ, 'staging', 'NA'), os.path.join(MOD, 'Assets', 'Modules', 'Horizons')):
        for d, _, fs in os.walk(root):
            for f in fs:
                if f.endswith('PromotionInfos.xml') and want in io.open(os.path.join(d, f), encoding='utf-8',
                                                                         errors='replace').read():
                    return True
    return False


TRADITION_KNOWN = tradition_known()


def cost(tech, kind, price_col=None):
    """The mod's cost table at the technology's cost_col, x1 / x2 / x6 (house rule). price_col: a space building on a
    technology that comes before any space city can exist is priced at the column where the first space city of its
    kind can be founded (review r11-rev-t6, the coordinator's LF ruling)."""
    if not WAIT_PRICE:
        price_col = None
    return COST_BASE[price_col or PLAN_LF[tech]['cost_col']] * MULT[kind]


# review r11-rev-t6: the coordinator's ruling prices a waiting space building at the column of the first space city
# (price_col 100 / 101: 3245 / 3385 hammers), but the round's validator (R11-SPACE R9-C1, a shared tool) refuses any
# price other than the technology's cost_col (98: 2985). Off until the coordinator decides; caps stay Nanotech's.
WAIT_PRICE = False


def unit_cost(tech):
    """units: the median live unit cost at the technology's cost_col (cost_levels_r8.tsv; nearest column with one)."""
    rows = read_tsv(os.path.join(HZ, 'content', 'r8', 'cost_levels_r8.tsv'))
    c = PLAN_LF[tech]['cost_col']
    have = sorted((abs(int(r['cost_col']) - c), int(r['cost_col']), int(float(r['median_unit'])))
                  for r in rows if r.get('median_unit'))
    return have[0][2]


# ------------------------------------------------------------------ XML value helpers (RD / CO pattern)
def trim(vals):
    vals = list(vals)
    while vals and vals[-1] == 0:
        vals.pop()
    return vals


def commerce(g=0, r=0, c=0, e=0):            # gold, research, culture, espionage
    return ('list', 'iCommerce', trim([g, r, c, e]))


def yields(f=0, p=0, c=0):                   # food, production, commerce
    return ('list', 'iYield', trim([f, p, c]))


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


def specialists(pairs):
    return ('raw', [('SpecialistCount', [('SpecialistType', 'SPECIALIST_' + s), ('iSpecialistCount', n)]) for s, n in pairs])


def pop_gate(n):
    """the ONE-TIME big-city gate: population greater than n (PRIMER 4.1)"""
    return ('ConstructCondition', [('Greater', [('AttributeType', 'ATTRIBUTE_POPULATION'), ('Constant', n)])])


def culture_doubling():
    return [('CommerceChangeDoubleTimes', commerce(0, 0, 1000))]


AC, IT, GL, CP, LC, CD, TO = ('TECH_HZ_ARTIFICIAL_COLD', 'TECH_HZ_ICE_TRADE', 'TECH_HZ_GAS_LIQUEFACTION',
                              'TECH_HZ_CRYOPRESERVATION', 'TECH_HZ_LASER_COOLING', 'TECH_HZ_CRYOGENIC_DEPOTS',
                              'TECH_HZ_INDUCED_TORPOR')

# a hospital or its replacements (the live Hospital is replaced by the Healthcare Megacomplex; PRIMER 4.1: an OR list
# must name the replacement chain)
HOSPITAL_CHAIN = ['BUILDING_HOSPITAL', 'BUILDING_MEDICAL_CLINIC', 'BUILDING_HEALTHCARE_MEGACOMPLEX']
# a cold store of the city: the live Icehouse (Masonry) is replaced by the Modern Warehouse; the Hearth's Cold Store
COLD_CHAIN = ['BUILDING_ICEHOUSE', 'BUILDING_MODERN_WAREHOUSE', 'BUILDING_HZ_COLD_STORE']

# ====================================================================================== THE TABLE
# ---------------------------------------------------------------- technologies
# type: (advisor, flavors, effect, quote_source, pedia, quote, strategy, icon brief)
TECHS = {}
TECHS[AC] = (
    # review r11-rev-t6: effect removed - with five technologies at most one may carry a whitelist effect (PRIMER 3:
    # empty on at least two thirds); Ice Trade keeps its iHealth:1
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:4;FLAVOR_GROWTH:2;FLAVOR_GOLD:1', '',
    'Robert Boyle, New Experiments and Observations Touching Cold (London, 1665) - the title of the book, an epigraph '
    'from a primary document (the Bacon "two hands" sentence planned first could not be verified and was dropped)',
    "For most of history cold could only be stored, never made. In the sixteenth century European writers noticed "
    "that salt added to ice made it colder still, and by the end of the seventeenth such freezing mixtures gave the "
    "courts and cafes of Naples and Paris their sorbets and ices. Natural philosophers took up the question. Robert "
    "Boyle published his New Experiments and Observations Touching Cold in 1665, and Daniel Gabriel Fahrenheit, "
    "proposing his temperature scale in 1724, set its zero with a freezing brine of ice, water and sal ammoniac. The "
    "Scottish physician William Cullen used a pump to lower the pressure over a vessel of ether, which boiled and "
    "drew heat from its surroundings, and in 1756, at Edinburgh, he gave the first recorded public demonstration of "
    "artificial "
    "refrigeration. His pupil Joseph Black, measuring how ice melts without growing warmer, discovered latent heat, a "
    "foundation of the science of heat. Evaporation that draws heat away is the working principle of nearly every "
    "refrigerator built since.",
    '"New Experiments and Observations Touching Cold." - Robert Boyle, title of his book, 1665',
    "Artificial Cold brings the Sorbet House, which sweetens city life and earns gold.",
    'A glass flask of wine standing in a wooden tub of crushed ice and salt, frost forming on the glass. Pale ice blue, '
    'deep wine red and oak brown.')
TECHS[IT] = (
    'ADVISOR_ECONOMY', 'FLAVOR_GOLD:4;FLAVOR_GROWTH:3;FLAVOR_PRODUCTION:1', 'iHealth:1',
    'Henry David Thoreau, Walden; or, Life in the Woods (Boston, 1854), chapter "The Pond in Winter" - wording checked '
    'against en.wikisource "Walden (1854) Thoreau/The Pond in Winter" (review r11-rev-t6)',
    "In 1806 the young Boston merchant Frederic Tudor sent a cargo of New England pond ice to the Caribbean island of "
    "Martinique; the Boston Gazette hoped that it would not prove a slippery speculation. He persisted, learned to pack ice in sawdust in "
    "closed holds and insulated ice houses, and found buyers in the hot ports of the American South and the West "
    "Indies. In the 1820s his supplier Nathaniel Wyeth harnessed horses to a metal blade that cut a frozen pond into "
    "regular blocks, which could be stacked and shipped cheaply. In May 1833 the brig Tuscany sailed from Boston with "
    "180 tons of ice and reached Calcutta in September with 100 tons still frozen; from 1835 Tudor shipped ice "
    "regularly to Calcutta, Madras and Bombay. American cities kept fish, meat and milk fresh and drank cold drinks in "
    "summer, and after 1870 Norway became the great exporter, shipping lake ice to Britain and Germany. Ice machines "
    "grew up beside the trade and finally ended it: John Gorrie patented one in 1851 to cool the sickrooms of fever "
    "patients in Florida, and James Harrison built ether machines at Geelong in Victoria in the 1850s.",
    '"Thus it appears that the sweltering inhabitants of Charleston and New Orleans, of Madras and Bombay and '
    'Calcutta, drink at my well." - Henry David Thoreau, Walden',
    "Ice Trade brings the Ice Warehouse and the Ice House of Madras, which keep food fresh and cities healthy in "
    "the heat.",
    'A large clear block of ice with ice tongs biting into it, resting on sawdust. Clear ice blue, warm sawdust '
    'gold and black iron.')
TECHS[GL] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:4;FLAVOR_PRODUCTION:3', '',
    'The motto "Door meten tot weten" (through measurement to knowledge) that Heike Kamerlingh Onnes introduced in his '
    'inaugural lecture "De beteekenis van het quantitatief onderzoek in de natuurkunde", Leiden, 11 November 1882 - the '
    'watchword of his laboratory (nl.wikipedia, Heike Kamerlingh Onnes)',
    "Air was long thought a permanent gas that no cold or pressure could turn into a liquid. Michael Faraday liquefied "
    "chlorine under pressure in 1823, but oxygen, nitrogen and hydrogen resisted until Thomas Andrews showed in 1869 "
    "that every gas has a critical temperature above which no pressure can liquefy it. In 1877 Louis Cailletet in "
    "France and Raoul Pictet in Switzerland each produced the first fleeting droplets of these gases, and in 1883 "
    "Zygmunt Wroblewski and Karol Olszewski at Krakow made the first measurable quantity of liquid oxygen. James Dewar "
    "in London devised the vacuum-jacketed flask about 1892 and collected liquid hydrogen in 1898. Carl von Linde "
    "liquefied air in quantity in 1895, and from 1902 his process and Georges Claude's separated it into oxygen and "
    "nitrogen for welding torches, steelworks, hospitals and chemical plants. On 10 July 1908 Heike Kamerlingh Onnes liquefied helium at Leiden, the last of the gases to yield, and "
    "three years later found that mercury cooled in it lost all electrical resistance.",
    '"Through measurement to knowledge." - Heike Kamerlingh Onnes, motto of his Leiden laboratory',
    "Gas Liquefaction brings the Air Separation Plant, the Kamerlingh Onnes Laboratory and the International "
    "Association of Refrigeration, the National Wonder of the Frost.",
    'A silvered double-walled glass vacuum flask, white vapour curling from its open neck. Silver, frosty white and '
    'deep blue.')
TECHS[CP] = (
    'ADVISOR_GROWTH', 'FLAVOR_GROWTH:4;FLAVOR_SCIENCE:3', '',
    'C. Polge, A. U. Smith and A. S. Parkes, "Revival of Spermatozoa after Vitrification and Dehydration at Low '
    'Temperatures", Nature 164 (1949), 666 - the title of the paper, an epigraph from a primary document',
    "Freezing kills most living cells, because ice crystals form in and around them and tear them apart. In 1949 "
    "Christopher Polge, Audrey Smith and Alan Parkes at the National Institute for Medical Research in London reported "
    "in Nature that glycerol let spermatozoa survive freezing and thawing. In 1950 Polge produced the first chicks from "
    "eggs fertilised with frozen sperm, and two years later he reported high pregnancy rates in cattle bred with "
    "frozen bull semen. The method changed the breeding of "
    "livestock across the world, and frozen semen travelled in flasks of liquid nitrogen. Human medicine followed, and "
    "in 1984 the first baby was born from a frozen embryo. Banks of frozen cells now keep blood, bone marrow, eggs and "
    "embryos, the tissue of rare breeds and wild animals, and the seeds of crops. Whole organs, let alone whole people, "
    "remain beyond the method: a large body cannot be cooled evenly enough to spare it the damage of ice.",
    '"Revival of spermatozoa after vitrification and dehydration at low temperatures." - C. Polge, A. U. Smith and '
    'A. S. Parkes, Nature, 1949',
    "Cryopreservation brings the Cryobank, the Therapeutic Hypothermia Unit and the Frozen Zoo, which keep cities "
    "healthy and store the cells of rare animals for the future.",
    'A steel canister lifted from a tank of liquid nitrogen in a cloud of white vapour, small vials racked inside. '
    'Steel grey, icy white and pale blue.')
TECHS[LC] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:5', '',
    'T. W. Hansch and A. L. Schawlow, "Cooling of Gases by Laser Radiation", Optics Communications 13 (1975), 68 - the '
    'title of the paper, an epigraph from a primary document',
    "A beam of light carries momentum, and an atom that absorbs light coming towards it is slowed a little. In 1975 "
    "Theodor Hansch and Arthur Schawlow, and independently David Wineland and Hans Dehmelt, proposed laser light tuned "
    "just below an atom's absorption line to cool a gas, and Wineland's group cooled trapped magnesium ions this way "
    "in 1978. In 1985 Steven Chu and his colleagues at Bell Laboratories crossed six laser beams to hold sodium atoms "
    "in an optical molasses, a few ten-thousandths of a degree above absolute zero; Chu, Claude Cohen-Tannoudji and "
    "William Phillips shared the Nobel Prize in Physics for such methods in 1997. In June 1995 Eric Cornell and Carl "
    "Wieman at Boulder cooled rubidium atoms further, by laser and then by evaporation, into a Bose-Einstein "
    "condensate, a state of matter that Albert Einstein, building on a paper by Satyendra Nath Bose, had predicted in "
    "1924 and 1925; they shared the Nobel Prize of 2001 with Wolfgang "
    "Ketterle. Laser-cooled atoms and ions are the pendulums of the most exact clocks and the qubits of several kinds "
    "of quantum computer.",
    '"Cooling of gases by laser radiation." - T. W. Hansch and A. L. Schawlow, Optics Communications, 1975',
    "Laser Cooling brings the Atom Trapping Laboratory and two cold stores that wait for the first cities in space: "
    "the Cryocooler Plant of orbital cities and the Cold Trap Cryostore of the Moon.",
    'Six thin red laser beams crossing in a small glowing cloud of atoms inside a glass vacuum cell. Black, ruby red '
    'and a soft glowing violet.')
# review r11-rev-t6: TECHS[CD] (Cryogenic Depots) and TECHS[TO] (Induced Torpor) removed - both technologies were
# DROPPED by the final plan (DECISIONS_R11 18); their content moved or went (notes_LF.md, review_LF.md)

# ---------------------------------------------------------------- buildings
# key = Type without BUILDING_; kind REG / NW / WW; sizes = iCost Size/Count/Materials/Complexity
SPEC = []


def B(**k):
    SPEC.append(k)


# ------------------------------------------------------------------ Artificial Cold (Renaissance)
B(key='HZ_SORBET_HOUSE', kind='REG', name='Sorbet House', tech=AC, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1), gates=[('PrereqOrBuildings', blist(COLD_CHAIN))],
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(2, 0, 1))], props=[],
  flav=[('GOLD', 2), ('CULTURE', 1), ('GROWTH', 1)],
  summary='+1 happiness, +2 gold, +1 culture; needs an Icehouse, a Modern Warehouse or a Cold Store',
  pedia="In the sixteenth century the court of Paris already cooled its wine with stored ice and snow, and writers "
        "noted that salt made ice colder. By the end of the seventeenth century confectioners used that cold to "
        "freeze sweetened fruit juice and cream in pots plunged into ice and salt. In Naples Antonio Latini, steward "
        "to the first minister of the Spanish viceroy, printed recipes for sorbetti in the second volume of his Lo "
        "scalco alla moderna in 1694 and wrote that they should have the fine consistency of sugar and snow. In 1686 "
        "Francesco Procopio dei Coltelli, a cook from Sicily, opened a cafe in Paris that served ices, and some 250 "
        "Paris cafes followed his example within fifty years. A sorbet house kept its own ice cellar and a "
        "confectioner's room of freezing pots, and it was a meeting place for anyone who could afford a cold luxury "
        "on a hot day.",
  strategy="Ices and sorbets made with ice and salt make this city happier and bring gold and a little culture. It "
           "needs an Icehouse or a later cold store, and several Sorbet Houses are needed for the International "
           "Association of Refrigeration.",
  icon='A small baroque cafe counter with three tall glasses of pastel sorbet and a wooden freezing tub beside them. '
       'Pastel pink, lemon yellow and dark walnut.',
  splash=None)

# ------------------------------------------------------------------ Ice Trade (Industrial)
B(key='HZ_ICE_WAREHOUSE', kind='REG', name='Ice Warehouse', tech=IT, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 1), gates=[],
  eff=[('iFoodKept', 8), ('iHealth', 1), ('iHappiness', 1)], props=[('DISEASE', -4)],
  flav=[('GROWTH', 3), ('GOLD', 1)],
  summary='+1 health, +1 happiness, keeps 8 percent food on growth, -4 disease per turn',
  pedia="Ice was a crop: cut from northern lakes and ponds in winter, it had to last through the summer and a voyage "
        "to the tropics, and the ice merchants learned that size and insulation were everything. Their warehouses "
        "were large windowless buildings with double walls packed with sawdust, peat or tanbark, drains in the floor "
        "for the meltwater, and blocks stacked close together under hay, so that a whole season's harvest lost only "
        "part of its weight. Ice houses on the wharves received the cargoes in the hot ports, and ice wagons carried "
        "the blocks to hotels, hospitals, butchers, fishmongers and the iceboxes of private homes. Fresh meat, fish "
        "and milk kept for days in a city summer, and doctors used the ice to cool fevers.",
  strategy="Stored ice keeps food, cools fevers and cheers a hot summer: this city keeps food when it grows and is "
           "healthier and happier. Several Ice Warehouses are needed for the International Association of "
           "Refrigeration.",
  icon='A tall windowless timber warehouse with thick double walls, a stack of ice blocks under hay visible through '
       'its open loading door. Weathered grey timber, pale ice blue and straw gold.',
  splash=None)

B(key='HZ_ICE_HOUSE_OF_MADRAS', kind='WW', name='Ice House of Madras', tech=IT, adv='ADVISOR_ECONOMY',
  sizes=(2, 0, 1, 2), gates=[pop_gate(7), ('bWater', 1), ('PrereqInCityBuildings', blist(['BUILDING_HZ_ICE_WAREHOUSE']))],
  eff=[('CommerceChanges', commerce(6, 0, 4))] + culture_doubling() +
      [('iHappiness', 3), ('iHealth', 3), ('iTradeRoutes', 1)],
  # review r11-rev-t6: the player-wide "+1 happiness in every Ice Warehouse" removed (value 62.5 = 2.1 x the Industrial
  # median at the rule price; now 41.5 = 1.41 x; and no empire-wide line without a named precedent)
  gp=('UNIT_MERCHANT', 2), props=[('TOURISM', 3), ('DISEASE', -10)], flav=[('GOLD', 5), ('GROWTH', 3), ('CULTURE', 2)],
  nuke=True,
  summary='+6 gold, +4 culture (doubles), +3 happiness, +3 health, +1 trade route (its own city), -10 disease per turn, '
          'Great Merchant points; needs pop 8, the coast and an Ice Warehouse',
  pedia="In 1842 the ice merchant Frederic Tudor built a thick-walled ice house facing the Bay of Bengal at Madras, to "
        "store the New England ice that his ships brought on voyages of about four months; his ships also sold ice at "
        "Calcutta and Bombay. Packed in sawdust behind its walls, the ice kept through the heat of "
        "southern India and was sold by the pound in the city. In 1880 the business collapsed and "
        "the building was sold to Biligiri Iyengar, an advocate of the Madras High Court, who remodelled it as a house "
        "and named it Castle Kernan after a friend on the bench. When Swami Vivekananda visited Madras in 1897 he "
        "stayed there from 6 to 14 February. Renamed Vivekanandar Illam in his honour, the building on the Marina "
        "beach of Chennai is kept by the Ramakrishna Math and houses an exhibition on his life.",
  strategy="The great ice store of the Coromandel coast makes this city healthier, happier and richer, adds a trade "
           "route and Great Merchants. It needs the coast and an Ice Warehouse.",
  icon='A round white two-storey building with a parapet and narrow windows on a palm-lined tropical beach. Bright '
       'white, sand gold and Bay of Bengal blue.',
  splash='Madras in the 1840s: a round, thick-walled ice house stands on the sandy shore of the Bay of Bengal; '
         'porters in white dhotis carry blocks of clear ice wrapped in matting from a surf boat to its narrow door, '
         'while a tall American sailing ship rides at anchor beyond the breakers. Blazing white walls, golden sand, '
         'deep blue sea and the cool glint of ice.')

# ------------------------------------------------------------------ Gas Liquefaction (Industrial)
B(key='HZ_AIR_SEPARATION_PLANT', kind='REG', name='Air Separation Plant', tech=GL, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1), gates=[('PrereqInCityBuildings', blist(['BUILDING_FACTORY']))],
  eff=[('YieldChanges', yields(0, 3)), ('iHealth', 1)], props=[],
  flav=[('PRODUCTION', 4), ('SCIENCE', 1)],
  summary='+3 production, +1 health; needs a Factory',
  pedia="Air is about four parts nitrogen to one part oxygen with a little argon, and the three boil at different "
        "temperatures. An air separation plant compresses and cools air until it liquefies and then distils it in "
        "tall insulated columns, drawing off oxygen, nitrogen and argon. Carl von Linde built the first column for "
        "oxygen in 1902, and Georges Claude's process with an expansion engine followed in France at almost the same "
        "time. Cheap oxygen made the oxy-acetylene torch the tool of every shipyard and repair shop, kept patients "
        "breathing in hospitals and airmen at altitude, and from the 1950s it was blown into molten iron to make steel "
        "in minutes. Nitrogen blanketed chemicals and froze food, and argon filled electric lamps. A single works "
        "supplied a whole industrial district by pipeline and tank car.",
  strategy="Oxygen and nitrogen for the factories and the hospital raise this city's production and health. It needs "
           "a Factory, and several Air Separation Plants are needed for the International Association of "
           "Refrigeration.",
  icon='Two tall slender silver distillation columns and a squat white tank beside a brick factory, a wisp of white '
       'vapour at the top. Silver, brick red and frosty white.',
  splash=None)

B(key='HZ_KAMERLINGH_ONNES_LABORATORY', kind='WW', name='Kamerlingh Onnes Laboratory', tech=GL, adv='ADVISOR_SCIENCE',
  sizes=(2, 0, 1, 2),
  gates=[pop_gate(9), ('PrereqInCityBuildings', blist(['BUILDING_UNIVERSITY', 'BUILDING_HZ_AIR_SEPARATION_PLANT']))],
  eff=[('CommerceChanges', commerce(0, 16, 3))] + culture_doubling() +
      [('CommerceModifiers', commerce(0, 10)), ('SpecialistCounts', specialists([('SCIENTIST', 2)]))],
  gp=('UNIT_SCIENTIST', 3), props=[('EDUCATION', 15), ('TOURISM', 2)], flav=[('SCIENCE', 6), ('CULTURE', 1)], nuke=True,
  summary='+16 research, +10 percent research, +3 culture (doubles), 2 scientist slots, +15 education per turn, Great '
          'Scientist points; needs pop 10, a University and an Air Separation Plant',
  pedia="Heike Kamerlingh Onnes became professor of experimental physics at Leiden in 1882 and, under the motto "
        "through measurement to knowledge, built a physics laboratory that worked like a small factory of cold. Step "
        "by step its cascade of cooling stages reached liquid oxygen, liquid air and liquid hydrogen. On 10 July 1908 "
        "his team liquefied helium, the last of the gases, at a little over four degrees above absolute zero. "
        "Measuring how metals conduct electricity at such temperatures, his group found in 1911 that the resistance "
        "of solid mercury vanished completely: superconductivity. Kamerlingh Onnes received the Nobel Prize in "
        "Physics in 1913 for his work on matter at low temperatures. The laboratory made Leiden a world centre of "
        "low-temperature physics; instruments from it are kept in the Boerhaave Museum, and the "
        "apparatus that first liquefied helium stands in the lobby of the university's physics department.",
  strategy="The laboratory that liquefied helium brings much research, scientists and Great Scientists and raises "
           "education. It needs a University and an Air Separation Plant.",
  icon='A tall glass dewar vessel with brass fittings on an iron stand, a pale glowing liquid at its bottom, in a brick '
       'laboratory. Brass, clear glass and pale helium violet.',
  splash='Leiden, July 1908: in a brick laboratory crowded with pipes, pumps and pressure gauges, a bearded professor '
         'and his assistants in waistcoats lean towards a nested glass vessel lit by a lamp, where a clear liquid has '
         'just appeared at the bottom; the evening light comes through tall windows over the canal. Brass, brick red, '
         'glass silver and a soft violet glow.')

# the capstone's Type is fixed by the guide (3.1): BUILDING_HZ_CAPSTONE_FROST; the display name is ours
B(key='HZ_CAPSTONE_FROST', kind='NW', name='International Association of Refrigeration', tech=GL, adv='ADVISOR_ECONOMY',
  sizes=(1, 0, 0, 1),
  gates=[('PrereqAmountBuildings', amount([('BUILDING_HZ_SORBET_HOUSE', 3), ('BUILDING_HZ_ICE_WAREHOUSE', 2),
                                           ('BUILDING_HZ_AIR_SEPARATION_PLANT', 2)])),
         # review r11-rev-t6: as round 8's CAPSTONE_BELL (CU) - the count stays 3 + 2 + 2 on the player's Giant map
         ('bForceNoPrereqScaling', 1)],
  # review r11-rev-t6: trimmed to the capstone rule EXACTLY (tools/capstone_plan.py: 1.5 x own iCost 1740 x Industrial
  # median 5.63 / 1000 = 14.7; it was 83.6): three GlobalBuildingExtraCommerces lines = 14.4; own commerce, food kept,
  # the Sorbet House happiness line, Great Engineer points and education went
  eff=[('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_SORBET_HOUSE', (0, 0, 1)),
                                               ('BUILDING_HZ_ICE_WAREHOUSE', (1, 0)),
                                               ('BUILDING_HZ_AIR_SEPARATION_PLANT', (0, 1))]))],
  props=[], flav=[('GOLD', 4), ('SCIENCE', 3), ('GROWTH', 2)],
  nuke=False, tradition=True,
  summary='capstone: every Sorbet House +1 culture, every Ice Warehouse +1 gold, every Air Separation Plant +1 '
          'research; the Frost\'s tradition for units trained here; needs 3 Sorbet Houses, 2 Ice Warehouses and 2 Air Separation '
          'Plants',
  pedia="From 5 to 10 October 1908 more than five thousand participants met at the Sorbonne in Paris for the First "
        "International Congress of Refrigeration, called by a fast-growing industry and by the physicists racing "
        "towards absolute zero: engineers of cold stores and refrigerated ships, the meat, fruit and brewing trades and "
        "the low-temperature laboratories came together for the first time. From the congress came the International "
        "Association of Refrigeration, formed on 25 January 1909 by delegates of thirty-five countries to gather and "
        "publish knowledge of cold, its units and its uses. On 21 June 1920 it was reorganised as an "
        "intergovernmental institute with its seat in Paris. Its congresses, held every four years since, have set "
        "common terms for refrigerating machines, cold stores and cryogenics, and carried the results of the "
        "laboratories to industry.",
  strategy="The National Wonder of the Frost: every Sorbet House, Ice Warehouse and Air Separation Plant you own "
           "earns more, and units trained here carry the Frost's tradition. It needs several "
           "Sorbet Houses, Ice Warehouses and Air Separation Plants.",
  icon='A round emblem of a snowflake inside a cogwheel, ringed by laurel. Frost white, steel blue and gold.',
  splash='Paris in October 1908: delegates in frock coats and top hats crowd the steps of a great hall decked with '
         'flags of many nations; beside it an exhibition pavilion shows a refrigerated railway wagon, a cutaway ice '
         'machine and a glass case of frosted fruit. Grey stone, autumn gold, steel and frosty white.')

# ------------------------------------------------------------------ Cryopreservation (Atomic)
B(key='HZ_CRYOBANK', kind='REG', name='Cryobank', tech=CP, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 1), gates=[('PrereqOrBuildings', blist(HOSPITAL_CHAIN))],
  eff=[('iHealth', 2), ('CommerceChanges', commerce(0, 3))], props=[('DISEASE', -6)],
  flav=[('GROWTH', 4), ('SCIENCE', 2)],
  summary='+2 health, +3 research, -6 disease per turn; needs a Hospital or better',
  pedia="A cryobank stores living cells in tanks of liquid nitrogen at minus 196 degrees Celsius, where chemistry all "
        "but stops and samples keep for decades. The first were banks of bull semen for cattle breeders in the 1950s; "
        "blood banks learned to freeze rare red cells, and banks of human sperm opened in the following decades. A "
        "hospital cryobank keeps blood and plasma, stem cells from bone marrow and umbilical cords for transplants, "
        "skin and corneas, and the eggs, sperm and embryos of patients facing cancer treatment or wishing to wait "
        "before having children. Each sample is recorded, tested and traced, and the tanks are watched day and "
        "night, since a failed supply of nitrogen would destroy them all.",
  strategy="Frozen blood, cells and tissue for the hospital make this city healthier, cut disease and add a little "
           "research. It needs a Hospital or a better medical building.",
  icon='A row of squat steel liquid-nitrogen tanks with frosted lids in a clean white room, one lid open with white '
       'vapour spilling out. Steel grey, clinical white and icy blue.',
  splash=None)

B(key='HZ_FROZEN_ZOO', kind='WW', name='Frozen Zoo', tech=CP, adv='ADVISOR_SCIENCE',
  sizes=(2, 0, 1, 2), gates=[pop_gate(11), ('PrereqInCityBuildings', blist(['BUILDING_HZ_CRYOBANK', 'BUILDING_ZOO']))],
  eff=[('CommerceChanges', commerce(0, 14, 4))] + culture_doubling() +
      [('iHealth', 2), ('iHappiness', 2), ('CommerceModifiers', commerce(0, 10))],
  gp=('UNIT_SCIENTIST', 3), props=[('TOURISM', 3), ('EDUCATION', 10)], flav=[('SCIENCE', 5), ('GROWTH', 3)], nuke=True,
  summary='+14 research, +10 percent research, +4 culture (doubles), +2 health, +2 happiness, +10 education per turn, '
          'Great Scientist points; needs pop 12, a Cryobank and a Zoo',
  pedia="In the 1970s the pathologist Kurt Benirschke, an expert on the placenta and on reproduction, began to freeze "
        "cells and reproductive material of highly endangered animals at the San Diego Zoo. No technique yet existed "
        "to make use of them, but he trusted that one would come. The collection, known as the Frozen Zoo, grew into "
        "the first and one of the largest of its kind, with some 11,500 samples from more than 1,300 species and "
        "subspecies kept in liquid nitrogen. The foresight was proved in 2020, when skin cells of a Przewalski's horse "
        "stallion that had died in 1998 were thawed, grown and used to clone a foal, named Kurt after the founder; "
        "black-footed ferrets have been cloned from frozen cells as well. Zoos and research centres on several "
        "continents have since founded frozen collections of their own.",
  strategy="A frozen ark of the cells of rare animals brings much research, Great Scientists, culture and education "
           "and makes this city healthier and happier. It needs a Cryobank and a Zoo.",
  icon='A cutaway steel cryotank whose frosted vials each show a tiny animal silhouette: a horse, a rhinoceros, a '
       'condor. Steel blue, frost white and warm amber.',
  splash='San Diego in the 1970s: in a bright laboratory beside the zoo a grey-haired scientist in a white coat lifts a '
         'rack of vials out of a steaming nitrogen tank, while through the window a Przewalski\'s horse and a white '
         'rhinoceros graze in a sunny paddock among palms. Clinical white, icy blue, sunny gold and green.')

# ------------------------------------------------------------------ Laser Cooling (Information)
B(key='HZ_ATOM_TRAPPING_LABORATORY', kind='REG', name='Atom Trapping Laboratory', tech=LC, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 1), gates=[('PrereqInCityBuildings', blist(['BUILDING_LABORATORY']))],
  eff=[('CommerceChanges', commerce(0, 8)), ('SpecialistCounts', specialists([('SCIENTIST', 1)]))],
  props=[('EDUCATION', 5)],
  flav=[('SCIENCE', 5)],
  summary='+8 research, 1 scientist slot, +5 education per turn; needs a Laboratory',
  pedia="Cold-atom physics needs no giant machine but a quiet room: a vacuum cell the size of a shoebox, an optical "
        "table crowded with mirrors, lenses and lasers, and coils that make a magnetic field. A magneto-optical trap, "
        "first shown in 1987, gathers millions of atoms from a thin vapour and cools them to millionths of a degree "
        "above absolute zero in a fraction of a second; evaporation then takes them further, to a condensate. "
        "Laboratories of this kind spread to universities and national standards institutes around the world in the "
        "1990s and 2000s. They build atomic clocks and gravity sensors, imitate solid materials with atoms held in "
        "grids of light, and test the qubits of quantum computers.",
  strategy="Atoms cooled by laser light are among the finest tools of modern physics: this laboratory adds research, "
           "a scientist and education. It needs a Laboratory.",
  icon='An optical table crowded with small mirrors and lenses around a glass vacuum cell, thin red beams crossing at '
       'its centre. Black anodised metal, ruby red and silver.',
  splash=None)

# ------------------------------------------------------------------ Laser Cooling, continued: two space buildings that WAIT
# review r11-rev-t6: Cryogenic Depots was dropped (DECISIONS_R11 18); space buildings go to the thread's latest technology,
# Laser Cooling (new column 135, Information). No space city exists there yet: the first orbital city is founded with the
# Cislunar Settler at Advanced Environmental Systems (new 139, cost_col 100), the first lunar city with the Lunar Settler
# at Lunar Colonization (new 140, cost_col 101) - so these two simply wait, priced (price_col) and capped (Nanotech
# caps 40 / 10 / 4) by that column.
B(key='HZ_CRYOCOOLER_PLANT', kind='REG', name='Cryocooler Plant', tech=LC, price_col=100, adv='ADVISOR_ECONOMY', cats=ORBITAL,
  sizes=(1, 1, 1, 1), gates=[],
  eff=[('YieldChanges', yields(0, 6)), ('CommerceChanges', commerce(0, 10))], props=[],
  flav=[('PRODUCTION', 4), ('SCIENCE', 2)],
  summary='orbital cities: +6 production, +10 research',
  pedia="A cryocooler is a refrigerator for temperatures far below any freezer: a small closed machine of the Stirling, "
        "pulse-tube or turbo-Brayton kind that pumps heat out of a cold place and sends it to a radiator. Space "
        "telescopes have flown them for decades, and one cools the mid-infrared instrument of the James Webb Space "
        "Telescope to about seven kelvin. An orbital city that keeps propellant, samples and superconducting magnets "
        "cold would need a plant of many such machines and broad radiators turned away from the Sun. It is an "
        "extrapolation of flown hardware.",
  strategy="Machines that keep propellant, samples and magnets cold raise an orbital city's production and research. "
           "Like every space building it cannot be bought with gold.",
  icon='A cluster of small cylindrical cryocooler heads on a space station truss, broad white radiator panels fanned '
       'out behind them in shadow. White, gold foil and black space.',
  splash=None)

B(key='HZ_COLD_TRAP_CRYOSTORE', kind='REG', name='Cold Trap Cryostore', tech=LC, price_col=101, adv='ADVISOR_ECONOMY', cats=LUNAR,
  sizes=(1, 1, 1, 1), gates=[('PrereqInCityBuildings', blist(['BUILDING_SPACE_COLONY_LUNAR_BASE']))],
  eff=[('YieldChanges', yields(0, 5)), ('CommerceChanges', commerce(8, 4))], props=[],
  flav=[('PRODUCTION', 3), ('GOLD', 3)],
  summary='lunar cities: +5 production, +8 gold, +4 research; needs a Lunar Base',
  pedia="Near the lunar poles the floors of some craters lie in permanent shadow, cold enough to keep water ice for "
        "billions of years without it turning to vapour. On 9 October 2009 the spent rocket stage of the LCROSS "
        "mission struck the floor of the crater Cabeus near the south pole, and the plume it threw up contained water. "
        "A store sunk into such a cold trap would keep liquid oxygen, frozen samples and seeds with little power spent "
        "on refrigeration, its radiators facing a sky that never warms. It is an extrapolation from those "
        "measurements; no such store has been built.",
  strategy="A store in the permanent night of a polar crater keeps propellant and samples cold for free, adding "
           "production, gold and research to a lunar city. It needs a Lunar Base and cannot be bought with gold.",
  icon='A low domed store half buried in the dark floor of a lunar crater, its rim lit by a low Sun far above. Black, '
       'grey regolith and a thin rim of white light.',
  splash=None)

# review r11-rev-t6: the World Wonder Launch Complex 39 Hydrogen Sphere is DROPPED with its technology Cryogenic Depots:
# a launch-pad hydrogen tank of the 1960s cannot honestly sit on Laser Cooling, the quota for five technologies is
# round(5 / 2) = 3 World Wonders, and its last claim (a zero-loss demonstration taken up by a new sphere) was unverified.

# ------------------------------------------------------------------ Cryopreservation, continued (Atomic)
# review r11-rev-t6: moved from the dropped Induced Torpor to Cryopreservation (the medical building of the thread; its
# text tells of cooling in heart surgery and of the trials of 2002, both after the technology's 1949). Health 3 -> 2:
# beside the Cryobank (+2) on the same technology a +3 hospital annex was above the Atomic era's ordinary buildings.
B(key='HZ_THERAPEUTIC_HYPOTHERMIA_UNIT', kind='REG', name='Therapeutic Hypothermia Unit', tech=CP, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 1), gates=[('PrereqOrBuildings', blist(HOSPITAL_CHAIN))],
  eff=[('iHealth', 2), ('iHappiness', 1)], props=[('DISEASE', -10)],
  flav=[('GROWTH', 4), ('SCIENCE', 1)],
  summary='+2 health, +1 happiness, -10 disease per turn; needs a Hospital or better',
  pedia="Within minutes of the heart stopping the brain begins to die, and much of the damage follows after the heart "
        "has been restarted. Surgeons had long cooled patients to protect them during heart operations; in 2002 two "
        "trials showed that cooling unconscious survivors of cardiac arrest to about thirty-three degrees Celsius "
        "improved their survival and their chance of waking with a working mind. An intensive care unit for the method uses cooling pads or chilled "
        "fluids in the veins, close watch of the body's temperature and slow rewarming, and newborn babies starved of "
        "oxygen at birth are cooled in the same way. Later trials argued over the right temperature, and the method "
        "is now called targeted temperature management.",
  strategy="Controlled cooling saves the brains of patients after cardiac arrest: this unit makes the city "
           "healthier and a little happier and cuts disease. It needs a Hospital or a better medical building.",
  icon='A hospital bed under a soft blue light with a cooling blanket and a slim monitor showing a falling '
       'temperature curve. Pale blue, white and soft green.',
  splash=None)

# review r11-rev-t6: the orbital Torpor Ward is DROPPED with Induced Torpor - a ward for crews kept in torpor cannot
# honestly sit on Laser Cooling or Cryopreservation (no one has been kept in torpor; its technology is gone).

# ---------------------------------------------------------------- units (deep copy of a live unit + edits)
# review r11-rev-t6: the Ice Ship (clone of the Clipper Merchant) is DROPPED. On the final grid Ice Trade stands at new
# column 93 and its upgrade target, the Liberty Merchant, at Submarine Warfare (new 99), which is also the clone's
# ObsoleteTech: 6 columns < 8 (DECISIONS_R11 10). No honest re-timing exists - no earlier LF technology is the ice trade,
# and a sailing ice ship kept beyond 1914 by a later upgrade or obsolete technology would outlive the trade it depicts.
# The thread has no unit (allowed, DECISIONS_R11 10).
UNITS = []

# ---------------------------------------------------------------- re-home proposals (none: see notes_LF.md)
REHOME = []

# ---------------------------------------------------------------- great people names (all dead; none in the game)
GP = [
    ('UNIT_MERCHANT', 'Frederic Tudor', 'American merchant, 1783-1864; the "Ice King", founder of the ice trade (1806)'),
    ('UNIT_GREAT_ENGINEER', 'Nathaniel Jarvis Wyeth', 'American ice merchant and inventor, 1802-1856; horse-drawn ice cutter (1820s)'),
    ('UNIT_DOCTOR', 'William Cullen', 'Scottish physician and chemist, 1710-1790; artificial refrigeration by evaporating ether (shown 1756)'),
    ('UNIT_DOCTOR', 'John Gorrie', 'American physician, 1803-1855; patented an ice machine to cool fever patients (1851)'),
    ('UNIT_GREAT_ENGINEER', 'James Harrison', 'Scottish-Australian printer and engineer, 1816-1893; ether ice machines at Geelong'),
    ('UNIT_GREAT_ENGINEER', 'Carl von Linde', 'German engineer, 1842-1934; refrigerating machines, liquid air (1895)'),
    ('UNIT_SCIENTIST', 'James Dewar', 'Scottish chemist, 1842-1923; vacuum flask (1892), liquid hydrogen (1898)'),
    ('UNIT_SCIENTIST', 'Heike Kamerlingh Onnes', 'Dutch physicist, 1853-1926; liquid helium (1908), superconductivity (1911)'),
    ('UNIT_SCIENTIST', 'Karol Olszewski', 'Polish chemist and physicist, 1846-1915; liquid oxygen at Krakow with Wroblewski (1883)'),
    ('UNIT_GREAT_ENGINEER', 'Georges Claude', 'French engineer and inventor, 1870-1960; air liquefaction with an expansion engine'),
    ('UNIT_SCIENTIST', 'Christopher Polge', 'British cryobiologist, 1926-2006; glycerol protects frozen cells (1949)'),
    ('UNIT_DOCTOR', 'Kurt Benirschke', 'German-American pathologist, 1924-2018; founded the Frozen Zoo at San Diego (1970s)'),
]

HINTS = [
    "The International Association of Refrigeration, the Frost's capstone, needs Sorbet Houses, Ice Warehouses and "
    "Air Separation Plants in your realm and makes every one of them pay off; units trained in its city carry the "
    "Frost's tradition.",
    "A coastal city with an Ice Warehouse can raise the Ice House of Madras; the Frost's two space buildings, the "
    "Cryocooler Plant and the Cold Trap Cryostore, come with Laser Cooling and wait for your first orbital and lunar "
    "cities.",
]


# ====================================================================================== EMIT
def esc(s):
    assert not re.search(r'[<>%]', s), s
    s.encode('ascii')
    return s.replace('&', 'and')


def emit_value(out, ind, tag, v):
    t = '\t' * ind
    if isinstance(v, tuple) and v[0] == 'list':
        _, child_, vals = v
        out.append('%s<%s>' % (t, tag))
        for x in vals:
            out.append('%s\t<%s>%s</%s>' % (t, child_, x, child_))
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
    L += [('iCost', cost(e['tech'], e['kind'], e.get('price_col'))), ('iCostSizeModifier', s[0]), ('iCostCountModifier', s[1]),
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


# ---------------------------------------------------------------- units (gen_mb.py / gen_rd.py helpers)
def ln(el):
    t = el.tag
    return t.rsplit('}', 1)[-1] if isinstance(t, str) else None


def load_live(kind):
    out = {}
    for rel in R['kinds'][kind]['files']:
        if os.path.basename(rel).lower().startswith('zdepend'):
            continue
        root = etree.parse(os.path.join(MOD, rel), etree.XMLParser(remove_comments=True, huge_tree=True)).getroot()
        for el in root.iter():
            if ln(el) == kind:
                ty = [c for c in el if ln(c) == 'Type']
                if ty and ty[0].text and ty[0].text.strip() not in out:
                    out[ty[0].text.strip()] = el
    return out


def strip_ns(el):
    for x in el.iter():
        if isinstance(x.tag, str) and '}' in x.tag:
            x.tag = x.tag.split('}', 1)[1]
    return el


def child(el, tag):
    for c in el:
        if ln(c) == tag:
            return c
    return None


def put(el, tag, value, after=None):
    old = child(el, tag)
    new = value if isinstance(value, etree._Element) else None
    if new is None:
        new = etree.Element(tag)
        new.text = str(value)
    if old is not None:
        el.replace(old, new)
        return
    a = child(el, after)
    if a is None:
        raise KeyError('anchor <%s> not found for <%s>' % (after, tag))
    a.addnext(new)


def X(s):
    return etree.fromstring(s.strip())


def unit_art_type(r):
    return 'ART_DEF_UNIT_HZ_' + r['t'][len('UNIT_HZ_'):]


def build_unit(r, live):
    u = strip_ns(copy.deepcopy(live[r['src']]))
    t = r['t']
    put(u, 'Type', t)
    put(u, 'Description', 'TXT_KEY_%s' % t)
    put(u, 'Civilopedia', 'TXT_KEY_%s_PEDIA' % t)
    put(u, 'Help', 'TXT_KEY_%s_HELP' % t, after='Civilopedia')
    put(u, 'PrereqTech', r['tech'])
    put(u, 'iMaxPlayerInstances', r['instances'])
    # PrereqOrBuildings after the clone's PrereqAndBuildings (schema order of the live merchant ships)
    put(u, 'PrereqOrBuildings', X('<PrereqOrBuildings>%s</PrereqOrBuildings>' % ''.join(
        '<BuildingType>%s</BuildingType>' % b for b in r['prereq_or'])), after='PrereqAndBuildings')
    put(u, 'UnitUpgrades', X('<UnitUpgrades>%s</UnitUpgrades>' % ''.join('<UnitType>%s</UnitType>' % x for x in r['upg'])))
    put(u, 'iCost', unit_cost(r['tech']))
    put(u, 'iBaseTrade', r['trade'])
    ug = child(u, 'UnitMeshGroups')
    for x in ug.iter():
        if ln(x) == 'EarlyArtDefineTag':
            x.text = unit_art_type(r)
    return u


def ser(el, depth, out):
    ind = '\t' * depth
    kids_ = [c for c in el if ln(c)]
    if not kids_:
        out.append('%s<%s>%s</%s>' % (ind, ln(el), (el.text or '').strip(), ln(el)))
        return
    out.append('%s<%s>' % (ind, ln(el)))
    for c in kids_:
        ser(c, depth + 1, out)
    out.append('%s</%s>' % (ind, ln(el)))


def write(path, text):
    d = os.path.dirname(path)
    if not os.path.isdir(d):
        os.makedirs(d)
    io.open(path, 'w', encoding='ascii', newline='\n').write(text)


def tech_order():
    return sorted(PLAN_LF, key=lambda x: (PLAN_LF[x]['x'], x))


def text_entries():
    out = []
    for t in tech_order():
        adv, fl, effx, qs, pedia, quote, strat, icon = TECHS[t]
        base = 'TXT_KEY_' + t
        out += [(base, PLAN_LF[t]['name']), (base + '_PEDIA', pedia), (base + '_QUOTE', quote), (base + '_STRATEGY', strat)]
    for e in SPEC:
        t = 'TXT_KEY_BUILDING_' + e['key']
        out += [(t, e['name']), (t + '_PEDIA', e['pedia']), (t + '_STRATEGY', e['strategy'])]
    for r in UNITS:
        out += [('TXT_KEY_' + r['t'], r['name']), ('TXT_KEY_%s_PEDIA' % r['t'], r['pedia']),
                ('TXT_KEY_%s_HELP' % r['t'], r['help'])]
    return out


def main():
    missing = [t for t in PLAN_LF if t not in TECHS] + [t for t in TECHS if t not in PLAN_LF]
    if missing:
        sys.exit('techs not matching the plan (%s): %s - move the content of a dropped technology to its neighbour'
                 % (PLAN_SOURCE, missing))
    if USE_TRADITION and not TRADITION_KNOWN:
        print('TRADITION PENDING: PROMOTION_HZ_TRADITION_%s is not defined yet (batch NA); the capstone carries no '
              'FreePromoTypes block until it is - re-run this generator after NA is staged' % THREAD)
    for t in PROVISIONAL:
        print('PROVISIONAL: %s (cost_col %d = middle of the live %s technologies)' % (t, PLAN_LF[t]['cost_col'],
                                                                                    PLAN_LF[t]['era']))
    n = dict((k, sum(1 for e in SPEC if e['kind'] == k)) for k in ('REG', 'WW', 'NW'))
    xml = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch LF (round 11 "Grandeur", thread "the Frost"): cold - %d ordinary buildings (%d of '
           'them for orbital or lunar cities), %d World Wonders, %d National Wonder. Generated by '
           'HorizonsDev/staging/LF/_work/gen_lf.py -->' % (n['REG'], sum(1 for e in SPEC if is_space(e)), n['WW'], n['NW']),
           '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">',
           '\t<BuildingInfos>']
    for e in SPEC:
        xml += building_xml(e)
    xml += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    write(os.path.join(LF, 'Modules', 'Horizons', 'Horizons_LF_CIV4BuildingInfos.xml'), '\n'.join(xml))

    if not UNITS:
        # review r11-rev-t6: no unit any more - remove the stale unit files instead of writing empty ones
        for f in ('Horizons_LF_CIV4UnitInfos.xml', 'Horizons_LF_CIV4ArtDefines_Unit.xml'):
            f = os.path.join(LF, 'Modules', 'Horizons', f)
            if os.path.isfile(f):
                os.remove(f)
    write_units()
    write_rest(n)


def write_units():
    if not UNITS:
        return
    live_units, live_arts = load_live('UnitInfo'), load_live('UnitArtInfo')
    built = [(r, build_unit(r, live_units)) for r in UNITS]
    out = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch LF (round 11, the Frost): one merchant ship of the ice trade, a clone of a live '
           'unit with a short list of edits; generated by HorizonsDev/staging/LF/_work/gen_lf.py -->',
           '<Civ4UnitInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4UnitSchema.xml">', '\t<UnitInfos>']
    for r, u in built:
        out.append('\t\t<!-- %s: clone of %s -->' % (r['name'], r['src']))
        ser(u, 2, out)
    out += ['\t</UnitInfos>', '</Civ4UnitInfos>', '']
    write(os.path.join(LF, 'Modules', 'Horizons', 'Horizons_LF_CIV4UnitInfos.xml'), '\n'.join(out))

    out = ['<?xml version="1.0" encoding="utf-8"?>',
           '<!-- Horizons module, batch LF: unit art defines. Every model, animation and shadow is an existing one; only '
           'Type and Button are new -->',
           '<Civ4ArtDefines xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:noNamespaceSchemaLocation="..\\..\\Xml\\Schema\\Caveman2Cosmos.xsd">',
           '\t<UnitArtInfos>']
    for r, u in built:
        a = strip_ns(copy.deepcopy(live_arts[r['art_src']]))
        put(a, 'Type', unit_art_type(r))
        put(a, 'Button', 'Art/Interface/Buttons/Horizons/%s.dds' % r['t'][len('UNIT_'):].lower())
        out.append('\t\t<!-- %s: clone of %s (model %s) -->' % (r['name'], r['art_src'], (child(a, 'NIF').text or '').strip()))
        ser(a, 2, out)
    out += ['\t</UnitArtInfos>', '</Civ4ArtDefines>', '']
    write(os.path.join(LF, 'Modules', 'Horizons', 'Horizons_LF_CIV4ArtDefines_Unit.xml'), '\n'.join(out))


def write_rest(n):

    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, v in text_entries():
        txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % esc(v), '\t</TEXT>']
    txt += ['</Civ4GameText>', '']
    write(os.path.join(LF, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_LF_CIV4GameText.xml'), '\n'.join(txt))

    rows = ['type\tadvisor\tflavors\teffects\tquote_source']
    for t in tech_order():
        adv, fl, effx, qs = TECHS[t][:4]
        rows.append('\t'.join((t, adv, fl, effx, qs)))
    write(os.path.join(LF, 'techs_LF.tsv'), '\n'.join(rows) + '\n')

    art = ['id\tkind\tsubject\tbrief']
    for t in tech_order():
        art.append('\t'.join(('hz_tech_' + t[len('TECH_HZ_'):].lower(), 'icon', PLAN_LF[t]['name'] + ' (technology)',
                              TECHS[t][7] + ' One bold object that reads at 48 pixels; no text.')))
    for e in SPEC:
        i = 'hz_' + e['key'][len('HZ_'):].lower()
        art.append('\t'.join((i, 'icon', e['name'], e['icon'] + ' Button icon: one bold silhouette, readable at 64 px; no text.')))
        if e['kind'] != 'REG':
            label = 'World Wonder' if e['kind'] == 'WW' else 'National Wonder'
            art.append('\t'.join((i, 'splash', e['name'], e['splash'] + ' %s splash; no readable text.' % label)))
    for r in UNITS:
        art.append('\t'.join((r['t'][len('UNIT_'):].lower(), 'icon', r['name'] + ' (unit)',
                              r['brief'] + ' Unit button, readable at 64 pixels; no text.')))
    write(os.path.join(LF, 'art_LF.tsv'), '\n'.join(art) + '\n')

    rh = ['type\tkind\told_tech\tnew_tech\twhy'] + ['\t'.join(r) for r in REHOME]
    write(os.path.join(LF, 'rehome_LF.tsv'), '\n'.join(rh) + '\n')
    gp = ['unit\tname\tnote'] + ['\t'.join(r) for r in GP]
    write(os.path.join(LF, 'gp_names_LF.tsv'), '\n'.join(gp) + '\n')
    write(os.path.join(LF, 'hints_LF.json'), json.dumps(HINTS, indent=2) + '\n')

    print('plan source: %s; written: %d buildings (%s), %d units, %d text entries, %d art rows, %d re-homes, %d great-'
          'people names, %d hints; USE_TRADITION=%s, tradition known=%s'
          % (PLAN_SOURCE, len(SPEC), ', '.join('%s %d' % kv for kv in sorted(n.items())), len(UNITS), len(text_entries()),
             len(art) - 1, len(REHOME), len(GP), len(HINTS), USE_TRADITION, TRADITION_KNOWN))
    for e in SPEC:
        print('  %-3s %-38s %-26s %6d  %s' % (e['kind'], e['key'], e['tech'], cost(e['tech'], e['kind'], e.get('price_col')), e['summary']))
    for r in UNITS:
        print('  UNI %-38s %-26s %6d  clone of %s' % (r['t'], r['tech'], unit_cost(r['tech']), r['src']))


if __name__ == '__main__':
    main()
