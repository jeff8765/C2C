# -*- coding: ascii -*-
"""Generator for Horizons batch RN (round 11 "Grandeur"): the thread "the Net" - fisheries and the harvest of the sea.

    python gen_rn.py

ONE table (the data sections TEXTS and THE TABLE below) holds every name, number and text of the
batch. It writes:
  Modules\\Horizons\\Horizons_RN_CIV4BuildingInfos.xml        ordinary buildings (Earth and orbital), World Wonders, capstone
  Modules\\Horizons\\Horizons_RN_CIV4UnitInfos.xml            two fishing craft (deep copies of live sea workers + edit list)
  Modules\\Horizons\\zDepend_Horizons_RN_CIV4UnitInfos.xml    upgrade edges from the live work boats into them
  Modules\\Horizons\\Horizons_RN_CIV4ArtDefines_Unit.xml      their art defines (live models, own buttons)
  XML\\GameText\\Modules\\Horizons\\Horizons_RN_CIV4GameText.xml   buildings, units, the four texts of each technology
  techs_RN.tsv, art_RN.tsv, rehome_RN.tsv, gp_names_RN.tsv, hints_RN.json, _work\\units_RN.tsv
Edit here and re-run; never hand-edit the generated files. notes_RN.md is written by hand.

Prices (ROUND11_GUIDE 4.2): read from content\\r11\\TECH_PLAN_R11.tsv (rows of round 11, thread RN) every run; a
technology not yet in the plan gets a PROVISIONAL cost_col = the middle cost_col of the live technologies of its draft
era, and one line "PROVISIONAL: <type>" is printed for it.

Live units are read AS THE GAME MERGES THEM through batch UR's read-only helper staging\\UR\\_work\\livexml_ur.py
(core, then the module folders in load order; merge entries united) - the work boats carry merged Builds lists.

Switch: USE_TRADITION - the capstone's free promotion PROMOTION_HZ_TRADITION_NET (batch NA writes the promotion).
"""
import copy, io, json, os, re, statistics, sys

from lxml import etree

USE_TRADITION = True     # wanted; switched off automatically below while no staged / installed file defines the promotion

HERE = os.path.dirname(os.path.abspath(__file__))
RN = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(RN))
MOD = os.path.dirname(HZ)
R11 = os.path.join(HZ, 'content', 'r11')
PLAN = os.path.join(R11, 'TECH_PLAN_R11.tsv')
DRAFT = os.path.join(R11, 'TECH_DRAFT_R11.tsv')
GRID = os.path.join(R11, 'weave', 'grid_after.tsv')
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs_r11_installed.json'), encoding='utf-8'))
COST_BASE = dict((int(k), v) for k, v in R['cost_base'].items())
EARTH = ['MAPCATEGORY_EARTH']
ORBITAL = ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_SOLAR_SYSTEM']    # "orbital building" of ROUND9_GUIDE 2
MULT = {'REG': 1, 'NW': 2, 'WW': 6}
THREAD = 'NET'
BATCH = 'RN'

sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HZ, 'staging', 'UR', '_work'))
from livexml_ur import load as load_live_units  # noqa: E402  (read-only helper of batch UR)
from types import SimpleNamespace  # noqa: E402

TX = SimpleNamespace()       # the texts of the table (section "TEXTS" below the helpers)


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


GRID_X = dict((r['type'], int(r['x_new'])) for r in read_tsv(GRID) if r.get('x_new', '').strip().lstrip('-').isdigit())


def draft_window(r):
    """(lo, hi) new-grid columns a draft technology can take: after its from / also, before its first dependant."""
    def techs(cell):
        return re.findall(r'\((TECH_[A-Z0-9_]+)\)', cell or '')
    lo = max([GRID_X.get(t, 0) for t in techs(r.get('from')) + techs(r.get('also'))] or [0]) + 1
    hi = min([GRID_X.get(t, 999) for t in techs(r.get('to'))] or [999]) - 1
    return lo, hi


def plan_rows():
    """Type -> {name, era, cost_col, x, lo, hi, state, or, and, required_by} for the thread's `must` technologies.

    A technology with a round-11 row of thread RN in TECH_PLAN_R11.tsv takes the plan's values (state 'plan'); one
    without (the plan is still being built, or dropped it) keeps the draft row with a PROVISIONAL cost_col (state
    'draft') and the column window its draft neighbours allow. A placed `spare` row of the thread joins the list and
    must then get texts and a building."""
    plan = dict((r['type'], r) for r in read_tsv(PLAN) if r.get('round') == '11' and r.get('thread') == BATCH)
    rows, provisional = {}, []
    prov = provisional_cols()
    for r in read_tsv(DRAFT):
        if r.get('batch') != BATCH:
            continue
        t = r['type']
        if t in plan:
            q = plan[t]
            x = int(float(q['x_new']))
            rows[t] = dict(name=q['name'], era=era_key(q['era']), cost_col=int(q['cost_col']), x=x, lo=x, hi=x,
                           state='plan', orp=q.get('or', ''), andp=q.get('and', ''), req=q.get('required_by', ''))
        elif r.get('priority') == 'must':
            e = era_key(r['era'])
            lo, hi = draft_window(r)
            rows[t] = dict(name=r['name'], era=e, cost_col=prov[e], x=lo, lo=lo, hi=hi, state='draft',
                           orp=r.get('from', ''), andp=r.get('also', ''), req=r.get('to', ''))
            provisional.append(t)
    src = 'plan' if not provisional else ('draft' if len(provisional) == len(rows) else 'plan + draft')
    return rows, provisional, src


PLAN_RN, PROVISIONAL, PLAN_SOURCE = plan_rows()


def tradition_known():
    """PROMOTION_HZ_TRADITION_NET is written by batch NA (guide 3.1); emit the block only once a file defines it."""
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
    return COST_BASE[PLAN_RN[tech]['cost_col']] * MULT[kind]


# ------------------------------------------------------------------ XML value helpers (CO / RD pattern)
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


def bonuses(items):
    return ('raw', [('Bonus', b) for b in items])


def bonus_yield(items, y):
    return ('raw', [('BonusYieldChange', [('BonusType', b), ('YieldChanges', yields(*y))]) for b in items])


def free_bonus(b, n=1):
    return ('raw', [('ExtraFreeBonus', [('FreeBonus', b), ('iNumFreeBonuses', n)])])


def sea_xp(n):
    return ('raw', [('DomainFreeExperience', [('DomainType', 'DOMAIN_SEA'), ('iExperience', n)])])


def tech_list(items):
    return ('raw', [('PrereqTech', t) for t in items])


def gbec(pairs):
    return ('raw', [('BuildingExtraCommerce', [('BuildingType', b), ('CommerceChanges', commerce(*c))]) for b, c in pairs])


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


FS, HF, SC, FH, FSCI, FM, HA = ('TECH_HZ_FISH_SALTING', 'TECH_HZ_HERRING_FISHERY', 'TECH_HZ_SALT_COD_TRADE',
                                'TECH_HZ_FISH_HATCHERIES', 'TECH_HZ_FISHERIES_SCIENCE', 'TECH_HZ_FISHERIES_MANAGEMENT',
                                'TECH_HZ_HABITAT_AQUACULTURE')

# Sea-resource gates (PrereqBonuses = OR list, CONTINUOUS: the building switches off while the city has none of them;
# the city needs the resource in its trade network, not on its own tiles). Live seafood map resources (BonusClass
# SEAFOOD, core + TR) and the live manufactured catches RAW_FISH / SHELLFISH that the Fishmonger uses the same way.
SEAFOOD_MAP = ['BONUS_FISH', 'BONUS_CRAB', 'BONUS_CLAM', 'BONUS_SHRIMP', 'BONUS_LOBSTER', 'BONUS_HZ_OYSTERS',
               'BONUS_HZ_STURGEON']
SEAFOOD_GATE = SEAFOOD_MAP + ['BONUS_RAW_FISH', 'BONUS_SHELLFISH']
FINFISH_GATE = ['BONUS_FISH', 'BONUS_RAW_FISH']      # herring and cod are "Fish" in the game
COAST = ('bWater', 1)                                # construction-only coast rule, as the live fishing buildings

# ====================================================================================== TEXTS
# Sources of every claim: notes_RN.md "Sources"; second checks: _work\factcheck_RN.md.
# ---------------------------------------------------------------- technologies
# type: advisor, flavors, effects (whitelist; empty on most), quote_source, pedia, quote, strategy, icon brief
TX.TECHS = {}
TX.TECHS[FS] = dict(
    advisor='ADVISOR_GROWTH', flavors='FLAVOR_GROWTH:4;FLAVOR_GOLD:3', effects='iHealth:1',
    quote_source='Pliny the Elder, Natural History 31.93 (book 31, chapter 43 in the translation of J. Bostock and '
                 'H. T. Riley, 1855; Perseus Digital Library)',
    pedia="Fresh fish spoils within a day, but packed in salt it keeps for months and can cross a sea. Salting fish is "
          "very old - the Egyptians salted and dried fish beside the Nile - but it became a great trade in the western "
          "Mediterranean. Phoenician Gadir, the modern Cadiz, lay beside the waters through which bluefin tuna pass each "
          "spring, and the towns around the Strait of Gibraltar built rows of plastered vats beside the shore where the "
          "catch was gutted, layered with salt and left to cure. Rome took over the industry. Salting works lined the "
          "coasts of southern Spain, Portugal and Morocco and the northern shore of the Black Sea, and their amphorae "
          "carried salted fish and fermented fish sauce, garum, to the cities and armies of the empire. Salt fish was "
          "cheap protein that lasted through the winter, a food for soldiers, sailors and the poor of the towns, and one "
          "of the first foods of the ancient world made for a distant market.",
    quote='"Another liquid, too, of a very exquisite nature, is that known as garum: it is prepared from the intestines '
          'of fish and various parts which would otherwise be thrown away, macerated in salt..." - Pliny the Elder',
    strategy="Fish Salting brings the Fish-Salting Vats, which turn a coastal city's catch into health and gold, the "
             "Salteries of Baelo Claudia and the Gaditan Hippos, a fishing boat.",
    icon='A broken clay amphora spilling small silver fish and white salt crystals onto a stone ledge. Terracotta, '
         'silver and white.')
TX.TECHS[HF] = dict(
    advisor='ADVISOR_ECONOMY', flavors='FLAVOR_GOLD:4;FLAVOR_PRODUCTION:2;FLAVOR_GROWTH:2', effects='',
    quote_source='William Shakespeare, Pericles, Prince of Tyre, act 2 scene 1 (the Third and the First Fisherman; '
                 'text: shakespeare.mit.edu, read 2026-11-28; the page ends the answer with a colon)',
    pedia="Herring swim in vast shoals that come to the same coasts at the same season each year, and salted herring "
          "fed medieval Europe through the many fast days of the Church year. From the twelfth century the herring "
          "gathered every late summer and autumn in the Oresund off the southwestern tip of Scania, then Danish, and the "
          "Scania Market at Skanor and Falsterbo became one of the great fairs of the north: Danish fishermen landed the "
          "catch, and merchants of the Hanseatic towns, who held their own plots on the shore, salted it and packed it in "
          "barrels for sale across the Baltic and inland Europe. In the fifteenth century the Dutch took the work out to "
          "sea. Their busses, decked ships with crews of up to thirty men, followed the shoals across the North Sea for "
          "weeks, gutting and salting the herring on board, and the fishery trained the sailors and kept busy the "
          "shipyards of the Dutch Republic.",
    quote='"Master, I marvel how the fishes live in the sea." "Why, as men do a-land; the great ones eat up the little '
          'ones..." - William Shakespeare, Pericles',
    strategy="Herring Fishery brings the Herring Packing House, which earns gold and trains sailors, and the Scania "
             "Market.",
    icon='A wooden herring barrel with its lid off, packed with rows of silver herring between layers of salt. Oak '
         'brown, silver and white.')
TX.TECHS[SC] = dict(
    advisor='ADVISOR_ECONOMY', flavors='FLAVOR_GOLD:4;FLAVOR_PRODUCTION:2;FLAVOR_GROWTH:2', effects='',
    quote_source='Raimondo de Raimondi de Soncino to Ludovico Sforza, Duke of Milan, London, 18 December 1497 '
                 '(translation as printed by the University of Bristol, Sources for the Cabot voyages, '
                 '1497soncino.htm, read 2026-11-28 in three pieces)',
    pedia="In 1497 John Cabot sailed from Bristol and reached the coast he called the new found land, and his crew "
          "reported seas so full of cod that the fish could be taken in baskets. Within a few years Portuguese, Breton, "
          "Norman and Basque fishermen crossed the Atlantic each spring to the Grand Banks and the coasts of Newfoundland, "
          "and English ships followed in growing numbers. Two cures were used. Fleets with plenty of salt packed the cod "
          "wet and heavily salted in the hold, while the English, short of salt, set up stations on shore and dried "
          "lightly salted fish in the open air on raised wooden racks. Dried salt cod kept for years. It was eaten on the "
          "fast days of Catholic Europe, and it was shipped to the plantations of the Caribbean as cheap food for enslaved "
          "workers. In England the long voyages to the cod grounds were valued as a nursery of seamen for the navy.",
    quote='"They assert that the sea there is swarming with fish, which can be taken not only with the net, but in '
          'baskets let down with a stone, so that it sinks in the water." - Raimondo de Soncino, 1497',
    strategy="Salt Cod Trade brings the Flake Yard, which earns gold and helps trade routes, and the Red Bay Whaling "
             "Station.",
    icon='A split, salted cod lying flat on a rack of thin wooden poles, white salt crystals on its pale flesh. Pale '
         'cream, grey wood and sea blue.')
TX.TECHS[FH] = dict(
    advisor='ADVISOR_GROWTH', flavors='FLAVOR_GROWTH:5;FLAVOR_SCIENCE:3', effects='iHealth:1',
    quote_source='Henry David Thoreau, A Week on the Concord and Merrimack Rivers (1849), chapter "Saturday", on the '
                 'shad shut out of the river by the dams (text: en.wikisource.org, read 2026-11-28)',
    pedia="Raising fish was not new: the Chinese had kept carp in ponds for two thousand years, Hawaiians kept fish in "
          "walled ponds by the sea, and in the eighteenth century the German Stephan Ludwig Jacobi described how to "
          "fertilise trout eggs by hand. The method was found again in the early 1840s by two fishermen of La Bresse in "
          "the Vosges mountains of France, Joseph Remy and Antoine Gehin, who restocked their streams with young trout. "
          "The embryologist Victor Coste brought their work to the French government, which paid for a large "
          "establishment for fish culture at Huningue in Alsace that sent fertilised eggs across Europe. In 1871 the "
          "United States created a commission for its fisheries that bred shad, salmon, carp and later cod in hatcheries "
          "and released the young into rivers and bays emptied by dams and mills. Hatcheries were the first public "
          "attempt to put back into the water what people had taken out, though later science showed that they could "
          "not rebuild a lost stock on their own.",
    quote='"Poor shad! where is thy redress? When Nature gave thee instinct, gave she thee the heart to bear thy fate?" '
          '- Henry David Thoreau, 1849',
    strategy="Fish Hatcheries bring the Fish Hatchery, which makes a coastal city healthier and lets it grow faster, "
             "He'eia Fishpond and the Commission of Fish and Fisheries, the National Wonder of the Net.",
    icon='A shallow wooden hatching trough of clear running water with rows of tiny orange fish eggs and a few hatched '
         'fry. Pale wood, clear blue and orange.')
TX.TECHS[FSCI] = dict(
    advisor='ADVISOR_SCIENCE', flavors='FLAVOR_SCIENCE:5;FLAVOR_GROWTH:3', effects='',
    quote_source='Thomas Henry Huxley, inaugural address, Fisheries Exhibition, London, 1883 (Collected Essays; '
                 'text: Clark University Huxley archive, mathcs.clarku.edu/huxley/SM5/fish.html, read 2026-11-28)',
    pedia="In 1883 the biologist Thomas Henry Huxley told the Fisheries Exhibition in London that the great sea "
          "fisheries were probably inexhaustible. The steam trawlers that soon worked the North Sea put that belief to the "
          "test, and the nations around it founded the International Council for the Exploration of the Sea at "
          "Copenhagen in 1902 to study their fish together. Its scientists marked fish with tags, read their age from the "
          "rings on their scales and ear bones, and gathered the figures of the catch landed at every port. In 1914 the "
          "Norwegian Johan Hjort showed that herring and cod stocks rise and fall with the survival of each year's young, "
          "and soon after the Russian Fyodor Baranov wrote an equation linking the catch to the fishing effort and the size "
          "of the stock. When Umberto D'Ancona found that predatory fish had grown more common in the Adriatic markets "
          "while fishing slowed in the First World War, the mathematician Vito Volterra explained it in 1926 with his "
          "equations of predator and prey, a foundation of population ecology.",
    quote='"...the cod fishery, the herring fishery, the pilchard fishery, the mackerel fishery, and probably all the '
          'great sea fisheries, are inexhaustible..." - Thomas Henry Huxley, 1883',
    strategy="Fisheries Science brings the Landings Statistics Office, which adds research and education, and the Steam "
             "Trawler, a faster fishing boat.",
    icon='A silver herring scale under a brass magnifying lens, its growth rings clearly visible, beside a ruled '
         'notebook. Silver, brass and paper white.')
TX.TECHS[FM] = dict(
    advisor='ADVISOR_GROWTH', flavors='FLAVOR_GROWTH:4;FLAVOR_GOLD:2;FLAVOR_SCIENCE:2', effects='',
    quote_source='United Nations Convention on the Law of the Sea, Montego Bay, 10 December 1982, article 61, '
                 'paragraph 2 (un.org text) - an epigraph from a primary document',
    pedia="In the twentieth century the fleets became stronger than the fish. Diesel trawlers, factory ships that froze "
          "their catch at sea, echo sounders and nylon nets emptied grounds that had been fished for centuries. Coastal "
          "states claimed the waters off their shores. In 1947 Chile and then Peru claimed maritime zones of two "
          "hundred nautical miles, Iceland pushed its fishing limits outward in its Cod Wars "
          "with Britain, and the United Nations Convention on the Law of the Sea of 1982 gave every coastal state an "
          "exclusive economic zone of that width, with the duty to keep its living resources from over-exploitation. "
          "Within such zones governments set a total allowable catch, shared it out in quotas and closed spawning "
          "grounds. In 1982 the International Whaling Commission voted to pause commercial whaling. Not every stock was "
          "saved: the northern cod off Newfoundland collapsed, and its fishery was closed in 1992.",
    quote='"The coastal State, taking into account the best scientific evidence available to it, shall ensure through '
          'proper conservation and management measures..." - Law of the Sea Convention, 1982',
    strategy="Fisheries Management brings the Fisheries Quota Board, which adds food to every worked seafood tile of a "
             "coastal city and keeps its waters cleaner.",
    icon='A fishing net held open by two hands with small fish slipping out through its wide meshes back into blue '
         'water. Blue, net brown and silver.')
TX.TECHS[HA] = dict(
    advisor='ADVISOR_GROWTH', flavors='FLAVOR_GROWTH:5;FLAVOR_SCIENCE:3', effects='',
    quote_source='Konstantin Tsiolkovsky, The Exploration of Cosmic Space by Means of Reaction Devices (1911-1912; '
                 'Vestnik Vozdukhoplavaniya no. 3, 1912), the English form given by en.wikiquote.org (read 2026-11-28)',
    pedia="Fish were the first vertebrates to conceive and raise young in space. In July 1994, on the Space Shuttle "
          "flight STS-65, small Japanese medaka fish mated in weightlessness, and eight of their eggs hatched in orbit "
          "into healthy fry. In 1998 a closed aquarium, the C.E.B.A.S. module, kept swordtail fish, water snails and "
          "water plants together in one loop of water aboard the shuttle, and from 2012 Japan's Aquatic Habitat on the "
          "International Space Station kept medaka for weeks at a time. Fish turn feed into protein more efficiently than "
          "land animals, and their waste can nourish the algae and plants of a habitat's farms, which clean the water in "
          "return. French researchers have shaken the eggs of sea bass and meagre as hard as a rocket launch would, to "
          "see whether fish could be raised at a base on the Moon. Tanks of fish, shrimp and algae linked into one loop "
          "of water and nutrients are a likely part of the life support of a large habitat.",
    quote='"A planet is the cradle of mind, but one cannot live in a cradle forever." - Konstantin Tsiolkovsky',
    strategy="Habitat Aquaculture brings the Habitat Fish Deck and the Algae-Shrimp Loop, which keep orbital cities "
             "healthy and add gold, production and research.",
    icon='A curved transparent fish tank in a space habitat with a small shoal of silver fish and green algae, the Earth '
         'seen through a window behind. Silver, algae green and deep space blue.')

# ---------------------------------------------------------------- building texts (key -> pedia, strategy, icon, splash)
TX.BUILDING_TEXT = {}
TX.BUILDING_TEXT['HZ_FISH_SALTING_VATS'] = dict(
    pedia="A fish-salting works of the Roman world was a yard beside the beach, lined with square or round vats sunk "
          "into the ground and coated with waterproof mortar. The catch, mostly tuna, mackerel and sardines, was carried "
          "up from the boats, cleaned and cut on stone tables, and laid in the vats in alternating layers of fish and "
          "salt, where it cured for weeks before it was packed into amphorae. Small fish and the waste went into other "
          "vats to ferment slowly in brine into fish sauce. Works of this kind have been excavated around the western "
          "Mediterranean and the Black Sea, and some had dozens of vats. The salt came from pans along the same coasts, "
          "and the potters who made the jars often worked close by.",
    strategy="Salting the catch makes a coastal city healthier and earns it gold. It needs a seafood resource or a supply "
             "of caught fish, and several are needed for the Commission of Fish and Fisheries.",
    icon='Two square stone vats sunk in the ground, one filled with layers of silver fish and white salt, an amphora '
         'leaning beside them. Pale stone, silver and terracotta.',
    splash=None)
TX.BUILDING_TEXT['HZ_SALTERIES_OF_BAELO_CLAUDIA'] = dict(
    pedia="Baelo Claudia lies on the beach of Bolonia, on the Spanish shore of the Strait of Gibraltar near Tarifa. It "
          "was founded at the end of the second century BC on the trade with North Africa, and it grew into a walled "
          "Roman town with a forum, temples, a basilica and a theatre; the emperor Claudius made it a municipium, and it "
          "took his name. Its wealth came from the sea: tuna fishing, salting and the making of garum. Along the shore "
          "stood blocks of salting vats in which the tuna caught on their passage through the Strait were cured for "
          "export across the empire. A great earthquake destroyed much of the town in the second century AD, raiders "
          "came by sea in the third, and by the sixth century it was abandoned. Today its salting vats can still be seen "
          "beside the sea, within sight of the coast of Africa.",
    strategy="The greatest salting town of the Strait brings gold, lasting culture, a trade route and Great Merchants, "
             "and makes every city on its continent a little healthier. It needs a coastal city with Fish-Salting Vats.",
    icon='Rows of square stone salting vats on a sunny beach with the columns of a small Roman town behind. Sandstone '
         'gold, sea blue and white.',
    splash='The beach of Baelo Claudia in the first century AD: fishermen haul silver tuna from boats onto the sand, '
           'workers in tunics lay fish and salt in rows of square plastered vats, amphorae stand stacked by a wall, and the '
           'columns of the forum and the theatre rise behind, with the hills of Africa faint across the strait. Sandstone, '
           'deep blue sea, silver fish and bright sunlight.')
TX.BUILDING_TEXT['HZ_HERRING_PACKING_HOUSE'] = dict(
    pedia="Salted herring was only as good as its barrel. The fish were gutted soon after they were caught, the gills "
          "and part of the gut removed with one cut of a short knife, layered with coarse salt in oak barrels, and "
          "repacked ashore into barrels filled tight with brine. Towns that lived by the trade made rules for every "
          "step: the size and wood of the barrel, the salt, the season of the catch, and the marks that sworn inspectors "
          "branded on the lid. A barrel that failed the inspection could not be sold under the town's mark. Coopers, "
          "salt merchants, packers and inspectors worked side by side, and the inspected barrel became a trusted unit of "
          "trade across the Baltic and the North Sea.",
    strategy="Packing the herring catch earns a coastal city gold, makes it healthier and gives the ships it builds "
             "experience. It needs Fish or a supply of caught fish, and several are needed for the Commission of Fish "
             "and Fisheries.",
    icon='A cooper hammering the hoop of an oak barrel beside a table heaped with silver herring and coarse salt. Oak '
         'brown, iron grey and silver.',
    splash=None)
TX.BUILDING_TEXT['HZ_SCANIA_MARKET'] = dict(
    pedia="Already in the twelfth century the herring that crowded into the Oresund every autumn had made the peninsula "
          "of Skanor and Falsterbo, at the southwestern tip of Scania, then part of Denmark, a centre of the herring "
          "trade. From around 1200 the market held on its shore each year from late August to early October was one of "
          "the most important events of trade around the Baltic Sea. Danish fishermen landed the catch; merchants of "
          "Lubeck and the other Hanseatic towns brought the salt and the barrels, and on their own plots on the shore the "
          "herring was salted and packed for the Baltic and inland Europe. Royal governors held castles at both towns, "
          "and after the Peace of Stralsund in 1370 the Hanseatic League held them for fifteen years. In the fifteenth "
          "century the catches declined, and the trade passed to the Dutch herring fishery of the North Sea.",
    strategy="The great herring fair of the north brings gold, a trade route, richer foreign trade and Great Merchants. "
             "It needs a coastal city with a Herring Packing House.",
    icon='A long sandy shore lined with wooden booths and stacked herring barrels, a round-hulled cog at anchor beyond. '
         'Sand, oak brown and grey-blue sea.',
    splash='The Scania Market at Falsterbo in the fourteenth century: on a long sandy spit, rows of wooden booths fly the '
           'banners of Hanseatic towns, workers in aprons gut silver herring at long tables and pack them into barrels, '
           'small boats land the catch through the surf, and round-hulled cogs ride at anchor in the Sound under a pale '
           'northern sky. Sand, oak brown, silver herring and grey-blue sea.')
TX.BUILDING_TEXT['HZ_FLAKE_YARD'] = dict(
    pedia="A flake is a platform of poles and boughs raised on stakes, on which split and lightly salted cod were laid "
          "out to dry in sun and wind. The shore fishery of Newfoundland worked this way for centuries: crews fished from "
          "small boats close to land, and on shore the catch was headed, split, salted and then spread on the flakes by "
          "day and gathered into piles at night or in rain, until after some weeks it was hard and light enough to keep "
          "for years. Whole beaches and hillsides of the fishing villages were covered with flakes into the twentieth "
          "century. The dry cure needed little salt, and the finished fish was shipped to Spain, Portugal, Italy and the "
          "Caribbean.",
    strategy="Drying the cod catch earns a coastal city gold, makes it healthier and strengthens its trade routes. It "
             "needs Fish or a supply of caught fish, and several are needed for the Commission of Fish and Fisheries.",
    icon='A low wooden drying rack of poles and boughs covered with split white cod, on a rocky shore. Weathered grey '
         'wood, cream and sea blue.',
    splash=None)
TX.BUILDING_TEXT['HZ_RED_BAY_WHALING_STATION'] = dict(
    pedia="Basque fishermen came for the cod of Newfoundland and Labrador from about 1525, and from the middle of the "
          "sixteenth century their whalers sailed each summer to the Strait of Belle Isle, where bowhead and right whales "
          "passed on their migration. At Red Bay and other harbours of southern Labrador they built shore stations with "
          "stone ovens in which the blubber was boiled down to oil, and shipped the oil home in barrels to light the "
          "lamps and make the soap of Europe. The work was hard and dangerous: the whales were hunted from small open "
          "boats, crews were trapped by the ice, and the galleon San Juan sank in the harbour in 1565. By the 1580s the "
          "ships came home half empty, the Spanish crown held Basque ships and sailors for its Armada, and the last known "
          "winter at Red Bay was in 1603. Red Bay became a World Heritage Site in 2013.",
    strategy="The whaling station of Red Bay supplies Whale Oil to your empire and brings gold, lasting culture, "
             "seasoned sailors and Great Merchants. It needs Commercial Whaling and a coastal city with a Flake Yard.",
    icon='A stone tryworks oven on a rocky northern shore with a whaling galleon at anchor in a grey bay. Grey stone, '
         'dark red tile and cold blue.',
    splash='Red Bay, Labrador, in the 1560s: on a rocky shore Basque whalers tend smoking stone ovens where blubber boils '
           'in copper cauldrons, barrels of oil stand in rows, a small open whaleboat is drawn up on the stones, and a '
           'three-masted galleon rides at anchor in the cold grey harbour under low clouds. Grey rock, smoke, red roof '
           'tiles and cold northern blue.')
TX.BUILDING_TEXT['HZ_FISH_HATCHERY'] = dict(
    pedia="A fish hatchery takes the eggs and milt from ripe fish, mixes them in a bowl of water so that the eggs are "
          "fertilised, and keeps the eggs in trays or jars of clean running water until they hatch. The young fry are fed "
          "in troughs and ponds until they are large enough to be released into rivers, lakes or the sea, or raised for "
          "the table. The first public hatcheries of the nineteenth century, in France, Germany, Britain and North "
          "America, were built to restock rivers emptied by mills, dams and pollution, and the railways carried their "
          "eggs and fry in cans of water across whole continents. Trout and salmon raised in them were shipped to New "
          "Zealand, Australia and South America, where their descendants now live wild.",
    strategy="Raising fish from eggs makes a coastal city healthier, adds a little research and lets it grow faster.",
    icon='A row of glass hatching jars with orange fish eggs, clear water bubbling through them. Glass blue, orange and '
         'white.',
    splash=None)
TX.BUILDING_TEXT['HZ_HEEIA_FISHPOND'] = dict(
    pedia="Hawaiians built fishponds, loko i'a, along their coasts for centuries before Europeans arrived. The largest "
          "kind, the loko kuapa, closed off part of a reef flat with a wall of lava and coral stones. Sluice gates of "
          "wooden grates, makaha, let small fish swim in on the tide but kept them in once they had grown, while fresh "
          "water from streams made the pond rich in the algae on which mullet and milkfish fed. He'eia Fishpond on "
          "Kaneohe Bay in Oahu, built between the thirteenth and the fifteenth century, has a wall about two kilometres "
          "long around some thirty-six hectares of water, with sluice gates on the bay and on He'eia Stream. Caretakers "
          "managed such ponds for the chiefs, and they fed whole districts. Many ponds were filled in or left to decay "
          "in the twentieth century; since 2001 a community group has been rebuilding He'eia's wall and gates and "
          "raising fish there again.",
    strategy="The great walled fishpond of Oahu makes this city much healthier and happier, every city on its continent "
             "a little healthier, lets it grow faster and brings lasting culture. It needs a coastal city with a Fish "
             "Hatchery.",
    icon='A curving wall of black lava stones enclosing a calm green pond on a tropical bay, a wooden sluice gate in the '
         'wall. Black lava, jade green water and turquoise sea.',
    splash='Kaneohe Bay, Oahu, in the eighteenth century: a long curved wall of black lava and white coral stones '
           'encloses a calm green pond beneath steep green mountains; at a wooden sluice gate a caretaker watches young '
           'mullet slip in with the tide, outrigger canoes rest on the shore and a thatched house stands among coconut '
           'palms. Black stone, jade green water, turquoise sea and bright tropical light.')
TX.BUILDING_TEXT['HZ_CAPSTONE_NET'] = dict(
    pedia="On 9 February 1871 the United States Congress created the office of Commissioner of Fish and Fisheries to "
          "find out whether the food fishes of the coasts and lakes were declining, and if so why. President Grant "
          "appointed the naturalist Spencer Fullerton Baird of the Smithsonian Institution as the first commissioner, "
          "and Baird made the independent commission a scientific agency. He came to Woods Hole in Massachusetts in "
          "its first summer, and in 1885 the government built the first marine research building there. The "
          "commission gathered statistics of the fisheries, surveyed the oceans with the research steamer Albatross from "
          "1882, and bred shad, salmon, carp and cod in its hatcheries. In 1903 it became the Bureau of Fisheries, a "
          "forerunner of the national fisheries and wildlife services of the United States.",
    strategy="The National Wonder of the Net makes every Fish-Salting Vats, Herring Packing House and Flake Yard you own "
             "earn more and gives the ships trained here the Net's tradition. It must stand on the coast and needs "
             "several Fish-Salting Vats, Herring Packing Houses and Flake Yards.",
    icon='A round bronze seal showing a leaping fish over waves, ringed by small stars. Bronze, navy blue and silver.',
    splash='Woods Hole, Massachusetts, in the 1880s: a two-storey wooden laboratory with a cupola stands on a stone '
           'wharf, scientists in shirtsleeves sort fish from a seine into glass jars and wooden tanks, a white steamer '
           'with a tall funnel lies alongside, and fishing schooners sail in the harbour under a clear summer sky. White '
           'clapboard, grey stone, navy blue water and green shore.')
TX.BUILDING_TEXT['HZ_LANDINGS_STATISTICS_OFFICE'] = dict(
    pedia="Fisheries science rested on numbers that fishermen and merchants gave up every day. From the late nineteenth "
          "century, officers at the main fishing ports recorded how much of each kind of fish was landed, by which boats, "
          "from which grounds and after how many days at sea. Samplers measured the length of fish on the quay and took "
          "scales and ear stones to count their age. Put together year after year, such figures showed how many fish of "
          "each age were caught and how hard the fleets had to work for them, and they let scientists estimate the size "
          "of a stock and how fast fishing was wearing it down. The records of the fish markets of the northern Adriatic "
          "became famous when the mathematician Vito Volterra used them to study predators and their prey.",
    strategy="Counting the catch adds research and education to a coastal city. It needs a Fisheries Laboratory or the "
             "Aquafarm that replaces it.",
    icon='A ledger open on a wooden counter beside a set of brass scales holding a single fish, a pen resting on the '
         'page. Paper white, brass and dark green.',
    splash=None)
TX.BUILDING_TEXT['HZ_FISHERIES_QUOTA_BOARD'] = dict(
    pedia="Once science could estimate how many fish a stock could yield year after year, governments began to limit "
          "the total catch and to share it out. A quota board fixes each season's total allowable catch on the advice of "
          "its scientists, divides it among fleets, boats or companies, closes the grounds where young fish gather and "
          "sets the size of the meshes so that small fish escape. Inspectors check landings, logbooks and nets. In some "
          "countries the shares became quotas that could be bought and sold. Where the limits were kept, depleted stocks "
          "came back: the herring of the North Sea, whose fishery was closed for several years from 1977, recovered and "
          "was fished again in the following decade.",
    strategy="Limits on the catch let a coastal city's seafood stocks recover, so that every worked seafood tile feeds "
             "more people and the waters stay cleaner. It needs a seafood resource or a supply of caught fish.",
    icon='A wooden quay with a stack of fish crates and an inspector in a cap holding a clipboard and a measuring board. '
         'Weathered wood, navy blue and silver.',
    splash=None)
TX.BUILDING_TEXT['HZ_HABITAT_FISH_DECK'] = dict(
    pedia="A fish deck would be a level of an orbital habitat given over to tanks of fish such as tilapia or carp, "
          "hardy kinds that grow quickly, tolerate crowding and turn feed into protein more efficiently than land "
          "animals. Pumps and filters keep the water moving, and the waste of the fish feeds the habitat's plant and "
          "algae farms, which clean the water in turn. Small fish have lived, mated and hatched young in orbit on the "
          "Space Shuttle and the International Space Station; a deck that feeds a city is an extrapolation of that work "
          "and of fish farming on Earth.",
    strategy="Tanks of fish make an orbital city much healthier and a little happier, bring gold and keep its water "
             "cleaner. Like every space building it cannot be bought with gold.",
    icon='Rows of round blue fish tanks under bright lamps along a curved habitat deck, silver fish visible inside. '
         'Steel grey, aqua blue and silver.',
    splash=None)
TX.BUILDING_TEXT['HZ_ALGAE_SHRIMP_LOOP'] = dict(
    pedia="In a closed loop of water, microalgae grown in clear tubes under light take up the carbon dioxide and "
          "nutrients a habitat gives off and release oxygen; small shrimp graze on the algae and are harvested in turn, "
          "and their waste goes back to the algae. Soviet experiments at Krasnoyarsk grew algae to renew the air of "
          "sealed rooms from the 1960s, and closed aquariums have flown in orbit. A loop on the scale of a city would "
          "recycle much of a habitat's water, add fresh food and give its biologists a living laboratory.",
    strategy="A loop of algae and shrimp makes an orbital city healthier, adds production and research and keeps its "
             "water clean. It needs a Habitat Fish Deck.",
    icon='Coiled glass tubes full of bright green algae around a small tank of pink shrimp, lit from below. Bright green, '
         'pink and white.',
    splash=None)

# ---------------------------------------------------------------- unit texts
TX.UNIT_TEXT = {
    'UNIT_HZ_GADITAN_HIPPOS': dict(
        pedia="The Greek geographer Strabo, in a story he took from an older writer, tells that the poor men of Gades, "
              "the modern Cadiz, fitted out small ships which they called horses, hippoi, from the figures on their prows, "
              "and sailed in them on fishing voyages along the coast of Mauretania as far as the river Lixus in Morocco. "
              "Small craft of this kind served the tuna and mackerel fisheries that fed the salting works "
              "on both shores of the Strait of Gibraltar.",
        help="An ancient fishing boat that builds and repairs sea improvements a little faster than the Workboat (Ancient). "
             "It upgrades to the Workboat (Middle Ages).",
        brief='A small Phoenician wooden boat with a carved horse-head prow and a single square sail, two fishermen hauling '
              'a net full of silver fish. Warm wood brown, sea blue and silver.'),
    'UNIT_HZ_STEAM_TRAWLER': dict(
        pedia="A trawler drags a bag-shaped net along the sea bed. Under sail the trawling smacks of the English and Dutch "
              "coasts could only fish where the wind allowed; a steam engine let a trawler tow a heavier net in any "
              "weather. In 1877 David Allan of Leith built Pioneer, the first steam trawler driven by a screw propeller, "
              "and the fishing ports of Grimsby, Hull and Aberdeen soon sent out whole fleets of them. The otter trawl, "
              "held open by two boards that the water pushed apart, later replaced the old wooden beam, and the steam "
              "trawlers landed so much fish that trains carried it on ice to the cities overnight. Their catches of young "
              "plaice and haddock were among the first warnings that the North Sea could be overfished.",
        help="An industrial fishing boat that builds and repairs sea improvements faster than the Workboat (Modern) and "
             "moves further. It upgrades to the Constructor Ship.",
        brief='A black-hulled steam trawler with a tall funnel trailing smoke, its net being hauled over the side in a rough '
              'grey sea. Black, rust red and grey-green.'),
}

# ---------------------------------------------------------------- re-home proposals (verdicts by hand; notes_RN.md)
TX.REHOME = [
    ('UNIT_HZ_HERRING_BUSS', 'unit', 'TECH_MERCANTILISM', HF,
     'The herring buss is the ship of the herring fishery itself (its pedia: busses gutting and salting at sea, fleets to '
     'Dogger Bank). Pack Type (batch MB): staged line changed in place. FINAL PLAN (review): rehome_check_r11.py '
     'SAFE-EARLIER; Herring Fishery x58, Mercantilism x66 on the new grid: d = -8 (rule -15 <= d <= +9). ACCEPTED. Upgrade hiding: its '
     'source Workboat (Middle Ages) x49 keeps the target Workboat (Modern) x80, so the source hides only at x80 as today; '
     'the Buss gets the window x58-x80 (was x66-x80). Both carry the Shipwright gate. Neither the player (frontier '
     'x24) nor any AI has either technology.'),
    ('BUILDING_LUNAR_FISH_FARM', 'building', 'TECH_LUNAR_MANUFACTURING', HA,
     'A fish farm for a Moon base: the subject of Habitat Aquaculture. Live Type of the Pepper2000 module '
     '(P2K_CIV4BuildingInfos.xml): merge entry (Type + PrereqTech). VERDICT (manual): CONDITIONAL - Lunar Manufacturing '
     'is x141; Habitat Aquaculture must follow Spin Gravity x144, so d >= +4; accept only if the plan puts Habitat '
     'Aquaculture at x150 or earlier (d <= +9), else REJECT. Nothing in Assets XML or Python names the building outside '
     'its own entry, art define and texts (grep 2026-11-28); it keeps its gates (Lunar Water Extraction Facility, '
     'glassware and algae, power) and its TechYieldChanges.'),
]

# ---------------------------------------------------------------- great people names (all dead)
TX.GP = [
    ('UNIT_SCIENTIST', 'Spencer Fullerton Baird', 'American naturalist, 1823-1887; first US Commissioner of Fish and Fisheries (1871)'),
    ('UNIT_SCIENTIST', 'Victor Coste', 'French embryologist, 1807-1873; promoted the state fish-culture establishment at Huningue'),
    ('UNIT_SCIENTIST', 'Johan Hjort', 'Norwegian fisheries scientist, 1869-1948; year-class fluctuations of herring and cod (1914)'),
    ('UNIT_SCIENTIST', 'Fyodor Baranov', 'Russian fisheries scientist, 1886-1965; the catch equation'),
    ('UNIT_SCIENTIST', "Umberto D'Ancona", 'Italian marine biologist, 1896-1964; the Adriatic fish-market statistics behind Volterra\'s model'),
    ('UNIT_SCIENTIST', 'C. G. Johannes Petersen', 'Danish marine biologist, 1860-1928; tagging of fish, the Danish Biological Station'),
    ('UNIT_SCIENTIST', 'Walter Garstang', 'English marine biologist, 1868-1949; early evidence of North Sea overfishing (1900)'),
    ('UNIT_SCIENTIST', 'Michael Graham', 'English fisheries scientist, 1898-1972; The Fish Gate (1943), the "great law of fishing"'),
    ('UNIT_SCIENTIST', 'Ray Beverton', 'English fisheries scientist, 1922-1995; with Sidney Holt, the dynamics of exploited fish populations (1957)'),
    ('UNIT_GREAT_STATESMAN', 'Arvid Pardo', 'Maltese diplomat, 1914-1999; called the sea bed the common heritage of mankind at the UN (1967)'),
]

TX.HINTS = [
    "The Commission of Fish and Fisheries, the Net's capstone, needs Fish-Salting Vats, Herring Packing Houses and Flake "
    "Yards in your realm and makes every one of them pay more; units trained in its city carry the Net's tradition.",
    "Most buildings of the Net need a coastal city with a seafood resource or caught fish in its trade network; later "
    "the Fisheries Quota Board makes every worked seafood tile of its city feed more people.",
]

# ====================================================================================== THE TABLE
# ---------------------------------------------------------------- technologies
TECHS = TX.TECHS

# ---------------------------------------------------------------- buildings
# key = Type without BUILDING_; kind REG / NW / WW; sizes = iCost Size/Count/Materials/Complexity
SPEC = []


def B(**k):
    k.update(TX.BUILDING_TEXT[k['key']])     # name-independent texts: pedia, strategy, icon, splash
    SPEC.append(k)


# ------------------------------------------------------------------ Fish Salting
B(key='HZ_FISH_SALTING_VATS', kind='REG', name='Fish-Salting Vats', tech=FS, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 1), gates=[COAST, ('PrereqBonuses', bonuses(SEAFOOD_GATE))],
  eff=[('iHealth', 1), ('YieldChanges', yields(0, 1)), ('CommerceChanges', commerce(2))], props=[],
  flav=[('GROWTH', 3), ('GOLD', 2)],
  summary='+1 health, +1 production, +2 gold; coastal, needs a seafood resource or caught fish')

B(key='HZ_SALTERIES_OF_BAELO_CLAUDIA', kind='WW', name='Salteries of Baelo Claudia', tech=FS, adv='ADVISOR_ECONOMY',
  sizes=(2, 0, 1, 2), gates=[COAST, pop_gate(4), ('PrereqInCityBuildings', blist(['BUILDING_HZ_FISH_SALTING_VATS']))],
  eff=[('CommerceChanges', commerce(5, 0, 3))] + culture_doubling() +
      [('iHealth', 2), ('iAreaHealth', 1), ('iTradeRoutes', 1)],
  gp=('UNIT_MERCHANT', 2), props=[('TOURISM', 2)], flav=[('GOLD', 5), ('GROWTH', 3), ('CULTURE', 2)], nuke=True,
  summary='+5 gold, +3 culture (doubles), +2 health, +1 health in every city of the continent, +1 trade route, Great '
          'Merchant points; coastal, pop 5, Fish-Salting Vats')

# ------------------------------------------------------------------ Herring Fishery
B(key='HZ_HERRING_PACKING_HOUSE', kind='REG', name='Herring Packing House', tech=HF, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1), gates=[COAST, ('PrereqBonuses', bonuses(FINFISH_GATE))],
  eff=[('iHealth', 1), ('CommerceChanges', commerce(3)), ('DomainFreeExperiences', sea_xp(2))], props=[],
  flav=[('GOLD', 3), ('PRODUCTION', 1)],
  summary='+3 gold, +1 health, ships built here +2 experience; coastal, needs Fish or caught fish')

B(key='HZ_SCANIA_MARKET', kind='WW', name='Scania Market', tech=HF, adv='ADVISOR_ECONOMY',
  sizes=(2, 0, 1, 2), gates=[COAST, pop_gate(6), ('PrereqInCityBuildings', blist(['BUILDING_HZ_HERRING_PACKING_HOUSE']))],
  eff=[('CommerceChanges', commerce(8, 0, 2))] + culture_doubling() +
      [('iHappiness', 1), ('iTradeRoutes', 1), ('iForeignTradeRouteModifier', 25)],
  gp=('UNIT_MERCHANT', 3), props=[('TOURISM', 3)], flav=[('GOLD', 6), ('CULTURE', 2)], nuke=True,
  summary='+8 gold, +2 culture (doubles), +1 happiness, +1 trade route, foreign trade routes +25 percent, Great '
          'Merchant points; coastal, pop 7, Herring Packing House')

# ------------------------------------------------------------------ Salt Cod Trade
B(key='HZ_FLAKE_YARD', kind='REG', name='Flake Yard', tech=SC, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1), gates=[COAST, ('PrereqBonuses', bonuses(FINFISH_GATE))],
  eff=[('iHealth', 1), ('CommerceChanges', commerce(2)), ('iTradeRouteModifier', 10)], props=[],
  flav=[('GOLD', 3), ('GROWTH', 2)],
  summary='+2 gold, +1 health, trade routes +10 percent; coastal, needs Fish or caught fish')

B(key='HZ_RED_BAY_WHALING_STATION', kind='WW', name='Red Bay Whaling Station', tech=SC, adv='ADVISOR_ECONOMY',
  sizes=(2, 0, 1, 2), gates=[COAST, ('TechTypes', tech_list(['TECH_COMMERCIAL_WHALING'])), pop_gate(5),
                             ('PrereqInCityBuildings', blist(['BUILDING_HZ_FLAKE_YARD']))],
  eff=[('CommerceChanges', commerce(6, 0, 3))] + culture_doubling() +
      [('ExtraFreeBonuses', free_bonus('BONUS_WHALE_OIL')), ('DomainFreeExperiences', sea_xp(2))],
  gp=('UNIT_MERCHANT', 2), props=[('TOURISM', 2)], flav=[('GOLD', 5), ('PRODUCTION', 1), ('CULTURE', 2)], nuke=True,
  summary='provides Whale Oil, +6 gold, +3 culture (doubles), ships built here +2 experience, Great Merchant points; '
          'coastal, Commercial Whaling, pop 6, Flake Yard')

# ------------------------------------------------------------------ Fish Hatcheries
B(key='HZ_FISH_HATCHERY', kind='REG', name='Fish Hatchery', tech=FH, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 1), gates=[COAST],
  eff=[('iHealth', 2), ('CommerceChanges', commerce(0, 1)), ('iPopulationgrowthratepercentage', -5)], props=[],
  flav=[('GROWTH', 4), ('SCIENCE', 1)],
  summary='+2 health, +1 research, city grows 5 percent faster; coastal')

B(key='HZ_HEEIA_FISHPOND', kind='WW', name="He'eia Fishpond", tech=FH, adv='ADVISOR_GROWTH',
  sizes=(2, 0, 1, 2), gates=[COAST, pop_gate(6), ('PrereqInCityBuildings', blist(['BUILDING_HZ_FISH_HATCHERY']))],
  eff=[('CommerceChanges', commerce(2, 0, 3))] + culture_doubling() +
      [('iHealth', 3), ('iHappiness', 1), ('iPopulationgrowthratepercentage', -10), ('iAreaHealth', 1)],
  # review: +1 health in every city of the continent - the cell swap put Fish Hatcheries at Industrial cost column 70,
  # where the wonder was 0.59 x the core median; now 1.10 x (the ponds "fed whole districts"; Baelo Claudia has the
  # same line). Growth percent is not valued by the model.
  props=[('TOURISM', 3)], flav=[('GROWTH', 6), ('CULTURE', 3)], nuke=True,
  summary='+3 health, +1 health in every city of the continent, +1 happiness, city grows 10 percent faster, +2 gold, '
          '+3 culture (doubles); coastal, pop 7, Fish Hatchery')

# the capstone's Type is fixed by the guide (3.1): BUILDING_HZ_CAPSTONE_NET; the display name is ours
B(key='HZ_CAPSTONE_NET', kind='NW', name='Commission of Fish and Fisheries', tech=FH, adv='ADVISOR_SCIENCE',
  sizes=(1, 0, 0, 1),
  # review r11-rev-t4: COASTAL (bWater, DECISIONS_R11 19: its tradition is for ships); trimmed to the capstone rule
  # EXACTLY: 1.5 x 1740 x Industrial median 5.63 / 1000 = 14.7; now 14.4 (0.98; was 22.8 with Great Scientist points
  # and education); bForceNoPrereqScaling as round 8's CAPSTONE_BELL (the 3 + 2 + 2 stay on the Giant map).
  gates=[COAST,
         ('PrereqAmountBuildings', amount([('BUILDING_HZ_FISH_SALTING_VATS', 3), ('BUILDING_HZ_HERRING_PACKING_HOUSE', 2),
                                           ('BUILDING_HZ_FLAKE_YARD', 2)])),
         ('bForceNoPrereqScaling', 1)],
  # integration r11 (DECISIONS_R11 23): investment = own 1740 + 3 x 200 + 2 x 380 + 2 x 380 = 3860; target 1.5 x 3860
  # x 5.63 / 1000 = 32.6; Vats +1 -> +2 gold, Packing House +1 -> +2 research, Flake Yard +1 -> +3 culture: value 32.4
  eff=[('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_FISH_SALTING_VATS', (2,)),
                                               ('BUILDING_HZ_HERRING_PACKING_HOUSE', (0, 2)),
                                               ('BUILDING_HZ_FLAKE_YARD', (0, 0, 3))]))],
  props=[], flav=[('SCIENCE', 4), ('GOLD', 3), ('GROWTH', 3)], nuke=False,
  tradition=True,
  summary='capstone: every Fish-Salting Vats +2 gold, every Herring Packing House +2 research, every Flake Yard +3 '
          'culture; the Net\'s tradition for units trained here; coastal; needs 3 Fish-Salting Vats, 2 Herring Packing '
          'Houses and 2 Flake Yards (not scaled with the map)')

# ------------------------------------------------------------------ Fisheries Science
B(key='HZ_LANDINGS_STATISTICS_OFFICE', kind='REG', name='Landings Statistics Office', tech=FSCI, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 1),
  gates=[COAST, ('PrereqOrBuildings', blist(['BUILDING_HZ_FISHERIES_LABORATORY', 'BUILDING_AQUAFARM']))],
  eff=[('CommerceChanges', commerce(0, 3))], props=[('EDUCATION', 6)],
  flav=[('SCIENCE', 3), ('GROWTH', 1)],
  summary='+3 research, +6 education per turn; coastal, needs a Fisheries Laboratory (or its Aquafarm)')

# ------------------------------------------------------------------ Fisheries Management
B(key='HZ_FISHERIES_QUOTA_BOARD', kind='REG', name='Fisheries Quota Board', tech=FM, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 1), gates=[COAST, ('PrereqBonuses', bonuses(SEAFOOD_GATE))],
  eff=[('CommerceChanges', commerce(2)), ('BonusYieldChanges', bonus_yield(SEAFOOD_MAP, (1,)))],
  props=[('WATER_POLLUTION', -5)],
  flav=[('GROWTH', 4), ('GOLD', 1)],
  summary='+1 food on every worked seafood tile (Fish, Crab, Clam, Shrimp, Lobster, Oysters, Sturgeon), +2 gold, -5 '
          'water pollution per turn; coastal, needs a seafood resource or caught fish')

# ------------------------------------------------------------------ Habitat Aquaculture (Transhuman, orbital)
B(key='HZ_HABITAT_FISH_DECK', kind='REG', name='Habitat Fish Deck', tech=HA, adv='ADVISOR_GROWTH', cats=ORBITAL,
  sizes=(1, 1, 1, 1), gates=[],
  eff=[('iHealth', 4), ('iHappiness', 1), ('CommerceChanges', commerce(15))],
  props=[('WATER_POLLUTION', -5)],
  flav=[('GROWTH', 5), ('GOLD', 1)],
  summary='orbital cities: +4 health, +1 happiness, +15 gold, -5 water pollution')

B(key='HZ_ALGAE_SHRIMP_LOOP', kind='REG', name='Algae-Shrimp Loop', tech=HA, adv='ADVISOR_SCIENCE', cats=ORBITAL,
  sizes=(1, 1, 1, 1), gates=[('PrereqInCityBuildings', blist(['BUILDING_HZ_HABITAT_FISH_DECK']))],
  eff=[('iHealth', 2), ('YieldChanges', yields(0, 5)), ('CommerceChanges', commerce(0, 10))],
  props=[('WATER_POLLUTION', -10)],
  flav=[('GROWTH', 3), ('SCIENCE', 3)],
  summary='orbital cities: +2 health, +5 production, +10 research, -10 water pollution; needs a Habitat Fish Deck')

# ---------------------------------------------------------------- units (UR pattern: deep copy of a merged live unit)
# col_from / col_to: the new-grid columns of the live upgrade source and target (weave\grid_after.tsv)
UNITS = [
    dict(t='UNIT_HZ_GADITAN_HIPPOS', name='Gaditan Hippos', src='UNIT_WORKBOAT_CLASSIC', tech=FS, cost=150,
         work=165, moves=None, upg=['UNIT_WORKBOAT_MIDDLE'], obsolete='TECH_RUDDER', frm=['UNIT_WORKBOAT_CLASSIC'],
         art_src='ART_DEF_UNIT_WORKBOAT_CLASSIC', scale=0.9,
         diff='UNIT_WORKBOAT_CLASSIC (Workboat (Ancient), Sailing x22) -> Type, texts, PrereqTech Fish Salting (x33), '
              'iCost 100 -> 150 (between the line\'s 100 at x22 and 233 at x49), iWorkRate 150 -> 165 (Workboat '
              '(Middle Ages) 200), ObsoleteTech Rudder (its upgrade target\'s technology, UR convention), Capture '
              're-pointed. Upgrades to Workboat (Middle Ages) as the clone. Builds, Shipwright gate, AIs, combat '
              'classes kept.'),
    dict(t='UNIT_HZ_STEAM_TRAWLER', name='Steam Trawler', src='UNIT_WORKBOAT_MODERN', tech=FSCI, cost=560,
         work=330, moves=5, upg=['UNIT_CONSTRUCT_SHIP'], obsolete='TECH_MACHINE_LEARNING', frm=['UNIT_WORKBOAT_MODERN'],
         art_src='ART_DEF_UNIT_WORKBOAT_MODERN', scale=1.05,
         diff='UNIT_WORKBOAT_MODERN (Workboat (Modern), Screw Propeller x80) -> Type, texts, PrereqTech Fisheries '
              'Science (draft window x81-105), iCost 492 -> 560, iWorkRate 300 -> 330 (Constructor Ship 500), iMoves '
              '4 -> 5, ObsoleteTech Machine Learning (its target\'s technology), Capture re-pointed. Upgrades to '
              'Constructor Ship as the clone. Builds, AIs, combat classes kept; no resource added (the clone needs '
              'none).'),
]

WN_SEA_BUILDS = ['BUILD_HZ_BREAKWATER']

# ---------------------------------------------------------------- re-home proposals (verdicts by hand; see notes)
# review r11-rev-t4 on the final plan: Herring Buss ACCEPTED (rehome_check_r11 SAFE-EARLIER, new grid 66 -> 58, d = -8);
# Lunar Fish Farm REFUSED (Habitat Aquaculture is at column 166, not 150 or earlier: d = +25) and removed from the table.
REFUSED_REHOME = ['BUILDING_LUNAR_FISH_FARM']
REHOME = [r for r in TX.REHOME if r[0] not in REFUSED_REHOME]
GP = TX.GP
HINTS = TX.HINTS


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


# ---------------------------------------------------------------- units
def ln(el):
    t = el.tag
    return t.rsplit('}', 1)[-1] if isinstance(t, str) else None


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


def leaf(el, tag):
    c = child(el, tag)
    return (c.text or '').strip() if c is not None and not [k for k in c if ln(k)] else ''


_raw = open(os.path.join(MOD, 'Assets', 'XML', 'Schema', 'C2C_CIV4UnitSchema.xml'), encoding='utf-8', errors='replace').read()
_m = re.search(r'<ElementType name="UnitInfo"[^>]*>(.*?)</ElementType>', _raw, re.S)
UORDER = re.findall(r'<element type="([^"]+)"', _m.group(1))
UPOS = dict((t, i) for i, t in enumerate(UORDER))


def put(el, tag, value):
    """Set leaf <tag>, or replace / insert a block; a new tag goes after the last child the schema puts before it."""
    old = child(el, tag)
    new = value if isinstance(value, etree._Element) else None
    if new is None:
        new = etree.Element(tag)
        new.text = str(value)
    if old is not None:
        el.replace(old, new)
        return
    p = UPOS.get(tag, 10 ** 6)
    anchor = None
    for c in el:
        if ln(c) and UPOS.get(ln(c), -1) < p:
            anchor = c
    if anchor is None:
        el.insert(1, new)
    else:
        anchor.addnext(new)


def drop(el, *tags):
    for tag in tags:
        c = child(el, tag)
        if c is not None:
            el.remove(c)


def X(s):
    return etree.fromstring(s.strip())


def lst(outer, inner, items):
    return X('<%s>%s</%s>' % (outer, ''.join('<%s>%s</%s>' % (inner, i, inner) for i in items), outer))


def unit_art_type(r):
    return 'ART_DEF_UNIT_' + r['t'][len('UNIT_'):]


def unit_col(r):
    """(lo, hi) new-grid columns of the unit's technology (plan: one column; draft: the window)."""
    p = PLAN_RN[r['tech']]
    return p['lo'], p['hi']


def build_unit(r, live):
    u = strip_ns(copy.deepcopy(live[r['src']]))
    u.attrib.clear()
    t = r['t']
    put(u, 'Type', t)
    put(u, 'Description', 'TXT_KEY_%s' % t)
    put(u, 'Civilopedia', 'TXT_KEY_%s_PEDIA' % t)
    for tag in ('Help', 'Strategy', 'CivilizationNames', 'ExtraHoverText', 'UniqueNames', 'SupersedingUnits'):
        drop(u, tag)
    put(u, 'Help', 'TXT_KEY_%s_HELP' % t)
    put(u, 'PrereqTech', r['tech'])
    tt = child(u, 'TechTypes')
    if tt is not None:                   # keep only AND technologies earlier than the unit's own column
        lo = unit_col(r)[0]
        keep = [(c.text or '').strip() for c in tt if ln(c) and GRID_X.get((c.text or '').strip(), 999) < lo]
        if keep:
            put(u, 'TechTypes', lst('TechTypes', 'PrereqTech', keep))
        else:
            drop(u, 'TechTypes')
    put(u, 'ObsoleteTech', r['obsolete'])
    put(u, 'UnitUpgrades', lst('UnitUpgrades', 'UnitType', r['upg']))
    put(u, 'MapCategoryTypes', lst('MapCategoryTypes', 'MapCategoryType', EARTH))
    put(u, 'iCost', r['cost'])
    put(u, 'iWorkRate', r['work'])
    if r['moves'] is not None:
        put(u, 'iMoves', r['moves'])
    if leaf(u, 'Capture') == r['src']:
        put(u, 'Capture', t)
    # review r11-rev-t4: WN's sea builds (DECISIONS_R11 15), only those the unit's era reaches: the Breakwater
    # (Artificial Harbors, new grid 45) for both craft; NOT the Hydrophone Array (its technology fell back to Language
    # Models, 137, after both craft are obsolete: Rudder 49, Machine Learning 128).
    bl = child(u, 'Builds')
    if bl is not None and 'BUILD_HZ_FISH_WEIR' in [(c.text or '').strip() for c in bl]:
        have = [(c.text or '').strip() for c in bl]
        for b in WN_SEA_BUILDS:
            if b not in have:
                etree.SubElement(bl, 'BuildType').text = b
    mg = child(u, 'UnitMeshGroups')
    first = True
    for g in mg:
        if ln(g) != 'UnitMeshGroup':
            continue
        if first:
            for tag in ('MiddleArtDefineTag', 'LateArtDefineTag'):
                drop(g, tag)
            child(g, 'EarlyArtDefineTag').text = unit_art_type(r)
            first = False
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


MERGE_RESTATE = ('CivilizationNames', 'ExtraHoverText', 'iAttackCombatModifier', 'iDefenseCombatModifier')


def write(path, text):
    d = os.path.dirname(path)
    if not os.path.isdir(d):
        os.makedirs(d)
    io.open(path, 'w', encoding='ascii', newline='\n').write(text)


def tech_order():
    return sorted(PLAN_RN, key=lambda x: (PLAN_RN[x]['x'], x))


def text_entries():
    out = []
    for t in tech_order():
        d = TECHS[t]
        base = 'TXT_KEY_' + t
        out += [(base, PLAN_RN[t]['name']), (base + '_PEDIA', d['pedia']), (base + '_QUOTE', d['quote']),
                (base + '_STRATEGY', d['strategy'])]
    for e in SPEC:
        t = 'TXT_KEY_BUILDING_' + e['key']
        out += [(t, e['name']), (t + '_PEDIA', e['pedia']), (t + '_STRATEGY', e['strategy'])]
    for r in UNITS:
        u = TX.UNIT_TEXT[r['t']]
        out += [('TXT_KEY_' + r['t'], r['name']), ('TXT_KEY_%s_PEDIA' % r['t'], u['pedia']),
                ('TXT_KEY_%s_HELP' % r['t'], u['help'])]
    return out


def main():
    missing = [t for t in PLAN_RN if t not in TECHS] + [t for t in TECHS if t not in PLAN_RN]
    if missing:
        sys.exit('techs not matching the plan (%s): %s - move the content of a dropped technology to its neighbour'
                 % (PLAN_SOURCE, missing))
    if USE_TRADITION and not TRADITION_KNOWN:
        print('TRADITION PENDING: PROMOTION_HZ_TRADITION_%s is not defined yet (batch NA); the capstone carries no '
              'FreePromoTypes block until it is - re-run this generator after NA is staged' % THREAD)
    for t in PROVISIONAL:
        print('PROVISIONAL: %s (cost_col %d = middle of the live %s technologies; draft window x%d-%d)'
              % (t, PLAN_RN[t]['cost_col'], PLAN_RN[t]['era'], PLAN_RN[t]['lo'], PLAN_RN[t]['hi']))
    n = dict((k, sum(1 for e in SPEC if e['kind'] == k)) for k in ('REG', 'WW', 'NW'))
    xml = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch RN (round 11 "Grandeur", thread "the Net"): fisheries and the harvest of the sea - '
           '%d ordinary buildings (%d of them for orbital cities), %d World Wonders, %d National Wonder. Generated by '
           'HorizonsDev/staging/RN/_work/gen_rn.py -->' % (n['REG'], sum(1 for e in SPEC if is_space(e)), n['WW'], n['NW']),
           '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">',
           '\t<BuildingInfos>']
    for e in SPEC:
        xml += building_xml(e)
    xml += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    write(os.path.join(RN, 'Modules', 'Horizons', 'Horizons_RN_CIV4BuildingInfos.xml'), '\n'.join(xml))

    live_units, live_arts, _origin = load_live_units()
    built = [(r, build_unit(r, live_units)) for r in UNITS]
    out = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch RN (round 11, the Net): two fishing craft, sea workers. Each is a clone of a live '
           'work boat (as the game merges it) with a short list of edits; generated by '
           'HorizonsDev/staging/RN/_work/gen_rn.py -->',
           '<Civ4UnitInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4UnitSchema.xml">', '\t<UnitInfos>']
    for r, u in built:
        out.append('\t\t<!-- %s: clone of %s -->' % (r['name'], r['src']))
        ser(u, 2, out)
    out += ['\t</UnitInfos>', '</Civ4UnitInfos>', '']
    write(os.path.join(RN, 'Modules', 'Horizons', 'Horizons_RN_CIV4UnitInfos.xml'), '\n'.join(out))

    # merge edges live -> new (Type + UnitUpgrades + FormationType + restated loss-prone tags; PRIMER 4.0)
    targets = {}
    for r in UNITS:
        for live in r['frm']:
            targets.setdefault(live, []).append(r['t'])
    out = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, round 11, batch RN: upgrade edges from live work boats INTO the new RN fishing craft. -->',
           '<!-- Sparse merge entries: Type + UnitUpgrades (lists are united, CvUnitInfo::copyNonDefaults) + FormationType '
           'restated as FORMATION_TYPE_DEFAULT + any of CivilizationNames / ExtraHoverText / iAttackCombatModifier / '
           'iDefenseCombatModifier the live unit has, verbatim (PRIMER_R11 4.0). Generated by _work/gen_rn.py -->',
           '<Civ4UnitInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4UnitSchema.xml">', '\t<UnitInfos>']
    for live in sorted(targets):
        src = live_units[live]
        e = etree.Element('UnitInfo')
        etree.SubElement(e, 'Type').text = live
        for tag in MERGE_RESTATE:
            c = child(src, tag)
            if c is not None:
                e.append(strip_ns(copy.deepcopy(c)))
        e.append(lst('UnitUpgrades', 'UnitType', targets[live]))
        etree.SubElement(e, 'FormationType').text = 'FORMATION_TYPE_DEFAULT'
        ser(e, 2, out)
    out += ['\t</UnitInfos>', '</Civ4UnitInfos>', '']
    write(os.path.join(RN, 'Modules', 'Horizons', 'zDepend_Horizons_RN_CIV4UnitInfos.xml'), '\n'.join(out))

    out = ['<?xml version="1.0" encoding="utf-8"?>',
           '<!-- Horizons module, batch RN: unit art defines. Every model, animation and shadow is an existing one; new are '
           'the Type, the Button and fScale (a re-scale of the donor) -->',
           '<Civ4ArtDefines xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:noNamespaceSchemaLocation="..\\..\\Xml\\Schema\\Caveman2Cosmos.xsd">',
           '\t<UnitArtInfos>']
    for r, u in built:
        a = strip_ns(copy.deepcopy(live_arts[r['art_src']]))
        a.attrib.clear()
        for tag, val in (('Type', unit_art_type(r)),
                         ('Button', 'Art/Interface/Buttons/Horizons/%s.dds' % r['t'][len('UNIT_'):].lower())):
            child(a, tag).text = val
        old = float(leaf(a, 'fScale') or 1.0)
        fs = ('%.3f' % (old * r['scale'])).rstrip('0').rstrip('.')
        if child(a, 'fScale') is not None:
            child(a, 'fScale').text = fs
        else:
            etree.SubElement(a, 'fScale').text = fs
        r['fscale'] = fs
        out.append('\t\t<!-- %s: clone of %s (model %s), fScale %.2f x %.2f -->' % (
            r['name'], r['art_src'], leaf(a, 'NIF'), old, r['scale']))
        ser(a, 2, out)
    out += ['\t</UnitArtInfos>', '</Civ4ArtDefines>', '']
    write(os.path.join(RN, 'Modules', 'Horizons', 'Horizons_RN_CIV4ArtDefines_Unit.xml'), '\n'.join(out))

    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, v in text_entries():
        txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % esc(v), '\t</TEXT>']
    txt += ['</Civ4GameText>', '']
    write(os.path.join(RN, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_RN_CIV4GameText.xml'), '\n'.join(txt))

    rows = ['type\tadvisor\tflavors\teffects\tquote_source']
    for t in tech_order():
        d = TECHS[t]
        rows.append('\t'.join((t, d['advisor'], d['flavors'], d['effects'], d['quote_source'])))
    write(os.path.join(RN, 'techs_RN.tsv'), '\n'.join(rows) + '\n')

    art = ['id\tkind\tsubject\tbrief']
    for t in tech_order():
        art.append('\t'.join(('hz_tech_' + t[len('TECH_HZ_'):].lower(), 'icon', PLAN_RN[t]['name'] + ' (technology)',
                              TECHS[t]['icon'] + ' One bold object that reads at 48 pixels; no text.')))
    for e in SPEC:
        i = 'hz_' + e['key'][len('HZ_'):].lower()
        art.append('\t'.join((i, 'icon', e['name'], e['icon'] + ' Button icon: one bold silhouette, readable at 64 px; no text.')))
        if e['kind'] != 'REG':
            label = 'World Wonder' if e['kind'] == 'WW' else 'National Wonder'
            art.append('\t'.join((i, 'splash', e['name'], e['splash'] + ' %s splash; no readable text.' % label)))
    for r in UNITS:
        art.append('\t'.join((r['t'][len('UNIT_'):].lower(), 'icon', r['name'] + ' (unit)',
                              TX.UNIT_TEXT[r['t']]['brief'] + ' Unit button, readable at 64 pixels; no text.')))
    write(os.path.join(RN, 'art_RN.tsv'), '\n'.join(art) + '\n')

    rh = ['type\tkind\told_tech\tnew_tech\twhy'] + ['\t'.join(r) for r in REHOME]
    write(os.path.join(RN, 'rehome_RN.tsv'), '\n'.join(rh) + '\n')
    gp = ['unit\tname\tnote'] + ['\t'.join(r) for r in GP]
    write(os.path.join(RN, 'gp_names_RN.tsv'), '\n'.join(gp) + '\n')
    write(os.path.join(RN, 'hints_RN.json'), json.dumps(HINTS, indent=2) + '\n')

    us = ['type\tname\tclone\ttech\twindow\tcost\twork_rate\tmoves\tupgrades\tfrom\tobsolete\tfscale\tdiff']
    for r, u in built:
        lo, hi = unit_col(r)
        us.append('\t'.join((r['t'], r['name'], r['src'], r['tech'], '%d-%d' % (lo, hi), str(r['cost']), str(r['work']),
                             leaf(u, 'iMoves'), ' '.join(r['upg']), ' '.join(r['frm']), r['obsolete'], r['fscale'],
                             r['diff'])))
    write(os.path.join(HERE, 'units_RN.tsv'), '\n'.join(us) + '\n')

    print('plan source: %s; written: %d buildings (%s), %d units, %d merge entries, %d text entries, %d art rows, %d '
          're-homes, %d great-people names, %d hints; USE_TRADITION=%s (known %s)'
          % (PLAN_SOURCE, len(SPEC), ', '.join('%s %d' % kv for kv in sorted(n.items())), len(UNITS), len(targets),
             len(text_entries()), len(art) - 1, len(REHOME), len(GP), len(HINTS), USE_TRADITION, TRADITION_KNOWN))
    for e in SPEC:
        print('  %-3s %-36s %-30s %6d  %s' % (e['kind'], e['key'], e['tech'], cost(e['tech'], e['kind']), e['summary']))
    for r in UNITS:
        print('  UNI %-36s %-30s %6d  clone of %s' % (r['t'], r['tech'], r['cost'], r['src']))


if __name__ == '__main__':
    main()
