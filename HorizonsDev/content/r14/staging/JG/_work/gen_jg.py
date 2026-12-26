# -*- coding: ascii -*-
"""Generator for Horizons batch JG (round 14 "Cavalcade"): the thread "the Vault" - the waste of the atomic age.

    python gen_jg.py

ONE table (the data section below) holds every name, number and text of the batch. It writes:
  Modules\\Horizons\\Horizons_JG_CIV4BuildingInfos.xml        10 ordinary buildings, 2 World Wonders, capstone
  XML\\GameText\\Modules\\Horizons\\Horizons_JG_CIV4GameText.xml   buildings and the four texts of the 5 technologies
  techs_JG.tsv, art_JG.tsv
Prices come from content\\r14\\tools\\cost_r14.py at every run. Edit here and re-run; never hand-edit the generated
files. notes_JG.md is by hand. Pattern: gen_nx.py of this author (after HZ\\staging\\RK\\_work\\gen_rk.py).
Rule for every text here (AGENT_RULES_R14, encyclopedia tone): say what a thing is and what it changed, never how to
handle or make anything dangerous.
"""
import io, os, sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
BATCH_DIR = os.path.dirname(HERE)
R14 = os.path.dirname(os.path.dirname(BATCH_DIR))
sys.path.insert(0, os.path.join(R14, 'tools'))
import cost_r14  # noqa: E402  (read-only: prices)

BATCH, TITLE, SUBJECT = 'JG', 'the Vault', 'the waste of the atomic age'
EARTH = ['MAPCATEGORY_EARTH']
PLAN = os.path.join(R14, 'plan', 'techs_r14.tsv')


def read_tsv(path):
    lines = io.open(path, encoding='utf-8').read().splitlines()
    head = lines[0].split('\t')
    return [dict(zip(head, ln.split('\t'))) for ln in lines[1:] if ln.strip()]


PLAN_ALL = dict((d['type'], d) for d in read_tsv(PLAN))
PLAN_MINE = [d['type'] for d in read_tsv(PLAN) if d['thread'] == BATCH]


def tech_name(t):
    if t in PLAN_ALL:
        return PLAN_ALL[t]['name']
    return cost_r14.refs()['techs'][t]['desc']


def cost(e):
    p = cost_r14.price(e['kind'], e['tech'])
    if p is None:
        raise KeyError('no price for %s' % e['tech'])
    return int(p)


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


def amount(pairs):
    return ('raw', [('PrereqBuilding', [('BuildingType', b), ('iNumBuildingNeeded', n)]) for b, n in pairs])


def specialists(pairs):
    return ('raw', [('SpecialistCount', [('SpecialistType', s), ('iSpecialistCount', n)]) for s, n in pairs])


def flavors(pairs):
    return ('raw', [('Flavor', [('FlavorType', 'FLAVOR_' + f), ('iFlavor', n)]) for f, n in pairs])


def props(pairs):
    return ('raw', [('PropertySource', [('PropertySourceType', 'PROPERTYSOURCE_CONSTANT'), ('PropertyType', 'PROPERTY_' + p),
                                        ('iAmountPerTurn', a)]) for p, a in pairs])


SCI, ENG = 'SPECIALIST_SCIENTIST', 'SPECIALIST_ENGINEER'
PREP = 'HZ_PREPAREDNESS'          # the pack's disaster-readiness property (round 8; used by CR CU CH ...)
WATER, AIR = 'WATER_POLLUTION', 'AIR_POLLUTION'
VIT, DEC, GEO, TRN, STW = ('TECH_HZ_VITRIFICATION', 'TECH_HZ_DECOMMISSIONING', 'TECH_HZ_GEOLOGICAL_DISPOSAL',
                           'TECH_HZ_WASTE_TRANSMUTATION', 'TECH_HZ_ROLLING_STEWARDSHIP')
ECOLOGY = 'TECH_INDUSTRIAL_ECOLOGY'   # live, Information, column 131 - home of Onkalo (DECISIONS_R14 12)
ORDER = [VIT, DEC, GEO, TRN, STW]

# ====================================================================================== THE TABLE
# ---------------------------------------------------------------- technologies
# type: (advisor, flavors, effect, quote_source, pedia, quote, strategy, icon brief)
TECHS = {}
TECHS[VIT] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:4;FLAVOR_PRODUCTION:2', '',
    'Pierre Curie, Nobel Lecture "Radioactive Substances, Especially Radium", Stockholm, 6 June 1905; verbatim from '
    'Nobel Lectures, Physics 1901-1921 (Elsevier, 1967), nobelprize.org PDF (checked by the reviewer 2026-12-06; '
    'replaces a second-hand Strauss quote, DECISIONS_R14 20)',
    "Nuclear reactors leave behind spent fuel, and where that fuel is reprocessed to recover its uranium and plutonium "
    "a small volume of intensely radioactive liquid remains, dangerous for thousands of years. For the first decades "
    "such liquid was kept in cooled steel tanks that had to be watched without pause. France chose to bind it into "
    "glass, a material that resists water and holds the radioactive atoms fixed within its structure. A pilot plant at "
    "Marcoule made such glass from 1969, and in June 1978 the vitrification workshop at Marcoule began the first "
    "industrial vitrification of high-level waste, filling steel containers with a black borosilicate glass much like "
    "laboratory glassware. The French method was taken up at La "
    "Hague and at Sellafield in Britain, while the Soviet Union used a phosphate glass. Each filled container is then "
    "stored and cooled for decades, waiting for a final place underground.",
    '"...the question can be raised whether mankind benefits from knowing the secrets of Nature, whether it is '
    'ready to profit from it..." - Pierre Curie, Nobel Lecture, 1905',
    "Vitrification brings the vitrification plant, the interim storage hall, the hot cell laboratory and the cooling "
    "pond hall.",
    'A black glossy glass cylinder standing beside an opened steel container, under a cold white light. Black, steel '
    'and white.')
TECHS[DEC] = (
    'ADVISOR_ECONOMY', 'FLAVOR_PRODUCTION:4;FLAVOR_GROWTH:2', '',
    'Dwight D. Eisenhower, "Atoms for Peace" address to the United Nations General Assembly, New York, 8 December 1953; '
    'verbatim from the text in The American Presidency Project, presidency.ucsb.edu (checked by the reviewer '
    '2026-12-06)',
    "A nuclear power station does not end when it stops making electricity. Its fuel must be taken away, the reactor "
    "vessel and the steel and concrete made radioactive by years of neutrons must be removed or sealed, and the site "
    "must be cleaned until it can be released for other uses. The first large demonstration was Shippingport in "
    "Pennsylvania, the first full-scale atomic power station devoted only to peaceful uses, which reached criticality on "
    "2 December 1957 and shut down in October 1982 after twenty-five years. Its dismantling began in September 1985; in "
    "December 1988 the reactor vessel and its shield tank, more than 900 tonnes together, were lifted out whole and sent "
    "by water to be buried at the Hanford site in Washington State, and the site was released for unrestricted use. The "
    "cleanup was estimated in 1985 at about 98 million dollars. Decommissioning now commonly takes fifteen to thirty years, or many decades more "
    "where a plant is first left in safe storage while its radioactivity decays.",
    '"...to find the way by which the miraculous inventiveness of man shall not be dedicated to his death, but '
    'consecrated to his life." - Dwight D. Eisenhower, 1953',
    "Decommissioning brings the decommissioning works, the low-level waste vault and the Waste Isolation Pilot Plant.",
    'A huge steel reactor vessel hanging from a crane above an open building, workers small below. Rust brown, '
    'yellow crane and grey.')
TECHS[GEO] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:4;FLAVOR_GROWTH:3', '',
    'K. M. Trauth, S. C. Hora, R. V. Guzowski, "Expert Judgment on Markers to Deter Inadvertent Human Intrusion into '
    'the Waste Isolation Pilot Plant", Sandia National Laboratories SAND92-1382, November 1993, Appendix F (Team A '
    'report) - verbatim from the OSTI copy, osti.gov/servlets/purl/10117359 (checked by the reviewer 2026-12-06)',
    "The waste that stays dangerous longest cannot be guarded for its whole life, so the plan of most nuclear nations "
    "is to place it where no one needs to guard it: deep in rock that has stood unchanged for millions of years. "
    "Germany stored waste in the old salt mines of Asse, used for research from 1965, and Morsleben, used from 1972 to "
    "1998. The Waste Isolation Pilot Plant in New Mexico began work in 1999, its rooms mined about 660 metres down in a "
    "salt bed laid down by an ancient sea. In Sweden the waste company SKB devised the KBS-3 method, in which spent fuel "
    "is sealed in cast iron inside copper capsules and set in bentonite clay in holes drilled from tunnels some 500 "
    "metres down in crystalline rock. Finland chose Olkiluoto for such a repository in 2000 and began a trial run of "
    "its Onkalo repository in 2024. The repositories are judged over a hundred thousand years, longer than any human "
    "institution has lasted.",
    '"This place is not a place of honor... no highly esteemed deed is commemorated here... nothing valued is here." - '
    'Sandia National Laboratories, 1993',
    "Geological Disposal brings the underground rock laboratory, the encapsulation plant and the Waste Management "
    "Agency, the crown of the thread.",
    'A cut-away block of layered bedrock with one tiny copper capsule deep at its bottom and green grass far above. '
    'Grey rock, copper and green.')
TECHS[TRN] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:5;FLAVOR_PRODUCTION:2', '',
    'E. Rutherford and F. Soddy, "The Cause and Nature of Radioactivity, Part I", Philosophical Magazine 4 (1902), '
    '370-396; verbatim from the reprint in The Collected Papers of Lord Rutherford, vol. 1 (1962), as transcribed at '
    'web.lemoyne.edu/giunta/ruthsod.html (checked by the reviewer 2026-12-06; replaces a second-hand recollection, '
    'DECISIONS_R14 20)',
    "Transmutation, the change of one element into another, was the old dream of the alchemists. In 1901 Frederick "
    "Soddy and Ernest Rutherford found that radioactive thorium was turning itself into another element, and the word "
    "returned to science. The most stubborn part of spent nuclear fuel is a handful of heavy elements formed in the "
    "reactor that stay radioactive for hundreds of thousands of years. Physicists proposed to separate them from the "
    "rest and break them apart with neutrons into lighter elements that decay within centuries, a scheme called "
    "partitioning and transmutation. One design for the purpose is the accelerator-driven system, also called the "
    "energy amplifier: a particle accelerator supplies the extra neutrons to a "
    "reactor core that cannot sustain a chain reaction alone, so that it stops when the beam is switched off. The "
    "Belgian nuclear research centre SCK CEN at Mol is building such a machine, MYRRHA, cooled by molten lead and "
    "bismuth, with its accelerator to be finished first.",
    '"...these changes must be occurring within the atom, and the radioactive elements must be undergoing '
    'spontaneous transformation." - Ernest Rutherford and Frederick Soddy, 1902',
    "Waste Transmutation brings the transmutation reactor, which supplies power to its city.",
    'An old alchemist\'s glass flask whose contents turn from dull lead grey at the bottom to bright gold at the top. '
    'Lead grey, gold and glass.')
TECHS[STW] = (
    'ADVISOR_CULTURE', 'FLAVOR_CULTURE:4;FLAVOR_SCIENCE:2', '',
    'Joint Convention on the Safety of Spent Fuel Management and on the Safety of Radioactive Waste Management '
    '(IAEA INFCIRC/546, adopted 5 September 1997), Articles 4 and 11, item (vii); verbatim from the iaea.org PDF (checked by the '
    'reviewer 2026-12-06; replaces a second-hand Weinberg quote, DECISIONS_R14 20)',
    "A repository can be sealed, but someone must still remember what lies in it. In the early 1970s the reactor physicist Alvin "
    "Weinberg warned that nuclear power asked of society a vigilance and a longevity of its institutions to which it "
    "was unaccustomed. The American Human Interference Task Force, set up in 1981, began the study of how to warn "
    "people thousands of years ahead; the linguist Thomas Sebeok proposed an atomic priesthood that would keep the "
    "knowledge alive by renewing its own members, and in 1993 a report from Sandia National Laboratories proposed "
    "markers for the Waste Isolation Pilot Plant at several levels, from a bare sign that something made by people lies "
    "here to full written records. Rolling stewardship is the proposal that each generation take custody of the waste "
    "from the last and hand it on, with the knowledge, records and money to keep it safe and to do better if it can. "
    "Its critics call it a refusal to finish the work; its defenders call it the only honest promise.",
    '"...aim to avoid imposing undue burdens on future generations." - Joint Convention on the Safety of Spent Fuel '
    'Management and on the Safety of '
    'Radioactive Waste Management, 1997',
    "Rolling Stewardship brings the stewardship chapter house, where each generation takes over the record of the "
    "last.",
    'An open bound ledger passed between two pairs of hands, one old and one young, above a stone floor. Parchment, '
    'deep blue and stone grey.')

# ---------------------------------------------------------------- buildings
SPEC = []


def B(**k):
    k.setdefault('cats', EARTH)
    k.setdefault('gp', None)
    k.setdefault('nuke', False)
    SPEC.append(k)


VPLANT, INTERIM, HOTCELL, POND, WORKS, LLW, URL, ENCAP, TREACT, CHAPTER = (
    'BUILDING_HZ_VITRIFICATION_PLANT', 'BUILDING_HZ_INTERIM_STORAGE_HALL', 'BUILDING_HZ_HOT_CELL_LABORATORY',
    'BUILDING_HZ_COOLING_POND_HALL', 'BUILDING_HZ_DECOMMISSIONING_WORKS', 'BUILDING_HZ_LOW_LEVEL_WASTE_VAULT',
    'BUILDING_HZ_UNDERGROUND_ROCK_LABORATORY', 'BUILDING_HZ_ENCAPSULATION_PLANT', 'BUILDING_HZ_TRANSMUTATION_REACTOR',
    'BUILDING_HZ_STEWARDSHIP_CHAPTER_HOUSE')
# live nuclear line, a closed set: Nuclear Plant obsolete at Industrial Ecology with these replacements, and every
# replacement only into others of the set (Regular_CIV4BuildingInfos.xml, Building_Meltdown_CIV4BuildingInfos.xml)
NUCLEAR = ['BUILDING_NUCLEAR_PLANT', 'BUILDING_FAST_BREEDER_REACTOR', 'BUILDING_GENERATION_IV_REACTOR',
           'BUILDING_D_T_FUSION_POWER_PLANT', 'BUILDING_D_HE3_FUSION_PLANT', 'BUILDING_HE3_FUSION_POWER_PLANT',
           'BUILDING_ANTIMATTER_INITIATED_FUSION_PLANT', 'BUILDING_QUANTUM_VACUUM_POWER_PLANT']

# ------------------------------------------------------------------ Vitrification (Atomic, cost_col 85)
B(key='HZ_VITRIFICATION_PLANT', kind='REG', name='Vitrification Plant', tech=VIT, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 2), gates=[('bPrereqPower', 1)],
  eff=[('YieldChanges', yields(0, 1)), ('iHealth', 2)], props=[(WATER, -3), (AIR, -1)],
  flav=[('PRODUCTION', 3), ('GROWTH', 2)],
  summary='+1 production, +2 health, water pollution -3, air pollution -1; needs power; capstone prerequisite',
  pedia="A vitrification plant turns the most radioactive liquid left by reprocessing into glass. Behind thick walls "
        "and worked entirely by remote control, the waste is dried, melted together with glass-forming material and "
        "poured into tall steel containers, where it sets into a black glass that holds the radioactive atoms within "
        "its structure and resists water. The first industrial plant of the kind began work at Marcoule in France in "
        "1978, and later plants at La Hague and Sellafield followed its method. A plant turns tanks of a liquid that "
        "must be watched without pause into solid blocks that can be stored and, one day, buried.",
  strategy="Turning liquid waste into glass makes a powered city cleaner and healthier. Two of them are needed for the "
           "Waste Management Agency.",
  icon='A row of tall steel containers on a conveyor, one with a glowing orange top. Steel, orange and dark grey.',
  splash=None)

B(key='HZ_INTERIM_STORAGE_HALL', kind='REG', name='Interim Storage Hall', tech=VIT, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 2), gates=[('PrereqOrBuildings', blist(NUCLEAR))],
  eff=[('iHealth', 1)], props=[(PREP, 3), (WATER, -2)], flav=[('PRODUCTION', 2), ('GROWTH', 2)],
  replaced_by=[ENCAP],
  summary='+1 health, preparedness 3, water pollution -2; needs a nuclear power plant; replaced by the Encapsulation '
          'Plant',
  pedia="An interim storage hall keeps spent fuel and containers of waste glass after they leave the reactor and the "
        "plant, until a final place is ready. In dry storage the fuel is sealed in thick steel casks, welded or bolted "
        "shut, surrounded by more steel or concrete to shield the people nearby, and cooled by nothing more than the "
        "air that flows past them. The casks stand in rows in a plain hall or on a concrete pad and are inspected and "
        "counted for decades. Interim storage was meant as a pause; in many countries it has become the longest stage "
        "of the whole journey.",
  strategy="Rows of sealed casks beside a nuclear plant make the city safer and cleaner. It is replaced by the "
           "Encapsulation Plant, which keeps all of its effects.",
  icon='Rows of tall grey concrete casks standing in a long hall under skylights. Concrete grey and pale light.',
  splash=None)

B(key='HZ_HOT_CELL_LABORATORY', kind='REG', name='Hot Cell Laboratory', tech=VIT, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 1), gates=[('bPrereqPower', 1)],
  eff=[('CommerceChanges', commerce(0, 4)), ('SpecialistCounts', specialists([(SCI, 1)]))],
  props=[('EDUCATION', 2)], flav=[('SCIENCE', 4)],
  summary='+4 research, 1 Scientist slot, education 2; needs power',
  pedia="A hot cell is a sealed and heavily shielded chamber in which radioactive material can be studied from "
        "outside. The workers sit at a window of thick lead glass and use mechanical arms that pass through the wall "
        "and copy the movements of their hands; in 1945 Argonne National Laboratory in the United States ordered one "
        "of the first such remote manipulators. Hot cells are used to examine spent fuel, to test the materials of "
        "reactors and to prepare the radioactive isotopes used in medicine. A laboratory of them lets scientists learn "
        "what years in a reactor have done to metal, fuel and glass.",
  strategy="Shielded laboratories for radioactive samples add research and a place for a scientist to a powered city.",
  icon='A thick amber-tinted window in a grey wall with two mechanical arms reaching inside. Amber, grey and steel.',
  splash=None)

B(key='HZ_COOLING_POND_HALL', kind='REG', name='Cooling Pond Hall', tech=VIT, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 2), gates=[('PrereqOrBuildings', blist(NUCLEAR))],
  eff=[('iHealth', 1)], props=[(PREP, 4), (AIR, -1)], flav=[('GROWTH', 3), ('PRODUCTION', 1)],
  summary='+1 health, preparedness 4, air pollution -1; needs a nuclear power plant',
  pedia="Fuel taken out of a reactor is still hot and intensely radioactive, and for its first years it is kept under "
        "water in a deep pool beside the reactor. The pools are typically twelve metres deep or more, with the fuel "
        "held in racks at the bottom; about six metres of water would be enough to shield the people working above, "
        "and the extra depth is a margin of safety. The water carries away the heat and is cleaned and watched without "
        "pause, and its chemistry is kept so that the fuel and its cladding do not decay. A pool hall gives the spent "
        "fuel time to cool before it can be moved to dry storage.",
  strategy="Deep pools for spent fuel make a city with a nuclear plant better prepared for disaster and a little "
           "cleaner.",
  icon='A deep square pool of glowing blue water with racks visible at the bottom and a railing at the edge. Electric '
       'blue and steel.',
  splash=None)

# ------------------------------------------------------------------ Decommissioning (Atomic, cost_col 85)
B(key='HZ_DECOMMISSIONING_WORKS', kind='REG', name='Decommissioning Works', tech=DEC, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 2), gates=[('PrereqOrBuildings', blist(NUCLEAR))],
  eff=[('YieldChanges', yields(0, 3)), ('iHealth', 1)], props=[(WATER, -2), (AIR, -1)],
  flav=[('PRODUCTION', 4)],
  summary='+3 production, +1 health, water pollution -2, air pollution -1; needs a nuclear power plant',
  pedia="A decommissioning works takes apart a nuclear plant that has reached the end of its life. Its crews remove "
        "the fuel, clean what can be cleaned, and cut the reactor and its pipes into pieces with tools worked from a "
        "distance, sorting every piece by how radioactive it is; most of the material is ordinary steel and concrete "
        "that can be released, and only a small part must go to a vault. At Shippingport in Pennsylvania the whole "
        "reactor vessel was lifted out in one piece in 1988 and the site was released for unrestricted use. In the "
        "United States the work must be finished within sixty years of shutdown.",
  strategy="Taking old reactors apart returns land and materials, adding production and making the city cleaner. It "
           "needs a nuclear power plant.",
  icon='Bins of cut steel pipe sections and concrete blocks sorted by coloured labels, a remote cutting arm above. '
       'Steel, yellow and grey.',
  splash=None)

B(key='HZ_LOW_LEVEL_WASTE_VAULT', kind='REG', name='Low-Level Waste Vault', tech=DEC, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 1), gates=[],
  eff=[('iHealth', 2)], props=[(WATER, -2)], flav=[('GROWTH', 3)],
  summary='+2 health, water pollution -2',
  pedia="Most radioactive waste by volume is only slightly radioactive: gloves, clothing, filters, tools and rubble "
        "from hospitals, laboratories, industry and power stations. It is buried near the surface in engineered "
        "vaults. Britain opened its Low Level Waste Repository near the village of Drigg in Cumbria in 1959, at first "
        "placing waste in clay trenches covered with stone and soil; from 1988 the waste went into steel containers "
        "set in concrete vaults. A vault of this kind gathers the small waste of a whole region in one watched place "
        "and keeps it from the water table until its radioactivity has decayed.",
  strategy="A vault for the small waste of hospitals and industry makes the city healthier and its water cleaner.",
  icon='Long concrete vault cells in the ground with stacked steel containers, a green slope beyond. Concrete, steel '
       'and grass green.',
  splash=None)

B(key='HZ_WASTE_ISOLATION_PILOT_PLANT', kind='WW', name='Waste Isolation Pilot Plant', tech=DEC,
  adv='ADVISOR_SCIENCE', sizes=(2, 0, 1, 3),
  gates=[('iPrereqPopulation', 8), ('PrereqOrBuildings', blist([LLW]))],
  eff=[('iHealth', 4), ('CommerceChanges', commerce(0, 8, 4)), ('CommerceModifiers', commerce(0, 10)),
       ('GlobalBuildingExtraCommerces', gbec([(LLW, (0, 1)), (VPLANT, (0, 1))]))],
  gp=('UNIT_GREAT_ENGINEER', 2), props=[(PREP, 6), (WATER, -6)], flav=[('SCIENCE', 4), ('GROWTH', 3)], nuke=True,
  summary='+4 health, +8 research, +4 culture, +10 percent research, every Low-Level Waste Vault and Vitrification '
          'Plant +1 research, Great Engineer points, preparedness 6, water pollution -6; needs pop 8 and a Low-Level '
          'Waste Vault',
  pedia="The Waste Isolation Pilot Plant near Carlsbad, New Mexico, is a deep geological repository for waste "
        "containing plutonium and other elements heavier than uranium from the American weapons programme. It was "
        "placed in the salt beds of the Delaware Basin, laid down by an ancient sea about 250 million years ago, "
        "because salt has no flowing water and slowly closes around anything left in it. Its rooms lie about 660 "
        "metres underground, and it received its first waste in 1999, the third repository of its kind after the "
        "German salt mines of Morsleben and Asse. It is licensed to hold its waste for ten thousand years, and a plan of "
        "markers was drawn up to warn people that far ahead.",
  strategy="The first deep repository in salt brings health, research, culture and Great Engineers, adds research to "
           "every waste vault and vitrification plant, and makes the city much cleaner.",
  icon='A low white industrial building with a tall headframe tower in a flat desert. White, tan desert and blue '
       'sky.',
  splash='A wide flat desert in New Mexico at dawn: a white industrial site with a tall steel headframe above a mine '
         'shaft, and far below, cut away, a long pale salt-walled room lit by lamps with stacked drums on pallets. '
         'Tan desert, pink dawn sky, white salt and steel.')

# ------------------------------------------------------------------ Industrial Ecology (live, Information) - re-homed wonder
B(key='HZ_ONKALO_SPENT_FUEL_REPOSITORY', kind='WW', name='Onkalo Spent-Fuel Repository', tech=ECOLOGY,
  adv='ADVISOR_SCIENCE', sizes=(2, 0, 1, 3),
  gates=[('iPrereqPopulation', 12), ('PrereqOrBuildings', blist([INTERIM, ENCAP]))],
  eff=[('iHealth', 5), ('CommerceChanges', commerce(0, 8, 2)),
       ('GlobalBuildingExtraCommerces', gbec([(INTERIM, (0, 1)), (ENCAP, (0, 1)), (POND, (0, 1))]))],
  gp=('UNIT_GREAT_ENGINEER', 3), props=[(PREP, 8), (WATER, -8)], flav=[('SCIENCE', 4), ('GROWTH', 4)], nuke=True,
  summary='+5 health, +8 research, +2 culture, every Interim Storage Hall, Encapsulation Plant and '
          'Cooling Pond Hall +1 research, Great Engineer points, preparedness 8, water pollution -8; needs pop 12 and '
          'an Interim Storage Hall or Encapsulation Plant',
  pedia="Onkalo, a Finnish word for a small cave, is the repository for the spent fuel of Finland's nuclear power "
        "stations, dug into the granite of Olkiluoto on the west coast. After a law of 1994 required Finland to dispose "
        "of its own nuclear waste, Olkiluoto was chosen in 2000; excavation began in 2004 and the access tunnel spirals "
        "down to a depth of 520 metres. Following the Swedish KBS-3 method, fuel will be sealed in copper capsules and "
        "set in bentonite clay in holes about 430 metres down. A trial run with empty canisters began in August 2024. "
        "The repository is to take fuel for about a hundred years and then be sealed, to keep its contents apart from "
        "the living world for a hundred thousand.",
  strategy="The first repository for spent fuel in deep granite brings health, research, culture and Great "
           "Engineers, adds research to every storage hall, encapsulation plant and pool hall, and makes the city "
           "cleaner.",
  icon='A dark spiral tunnel mouth in a granite cliff among pine trees. Granite grey, pine green and lamp yellow.',
  splash='Pine forest on the Finnish coast in winter light: a plain building above a tunnel portal, and in cut-away '
         'below it a spiral tunnel descending through pink-grey granite to a long gallery where copper canisters '
         'stand in round holes in the floor. Granite, copper, snow white and dark green.')

# ------------------------------------------------------------------ Geological Disposal (Transhuman, cost_col 121)
B(key='HZ_UNDERGROUND_ROCK_LABORATORY', kind='REG', name='Underground Rock Laboratory', tech=GEO,
  adv='ADVISOR_SCIENCE', sizes=(1, 1, 1, 2), gates=[],
  eff=[('YieldChanges', yields(0, 3)), ('CommerceChanges', commerce(0, 10)),
       ('SpecialistCounts', specialists([(SCI, 1), (ENG, 1)]))],
  props=[('EDUCATION', 4)], flav=[('SCIENCE', 5), ('PRODUCTION', 1)],
  summary='+3 production, +10 research, 1 Scientist and 1 Engineer slot, education 4; capstone prerequisite',
  pedia="An underground rock laboratory is a test mine dug not for ore but for knowledge: tunnels in the kind of rock "
        "that might one day hold a repository, where geologists measure how water moves through cracks, how the rock "
        "bears heat and load, and how clay and copper behave over years. Sweden began building the Aspo Hard Rock "
        "Laboratory near Oskarshamn in 1995 to study the future disposal of spent fuel, and Switzerland, France, "
        "Belgium and other countries have laboratories of their own in granite, clay and salt. What is learned there "
        "decides where and how a repository can be built.",
  strategy="A test mine in the host rock adds much research, some production and places for a scientist and an "
           "engineer. Two of them are needed for the Waste Management Agency.",
  icon='A miner\'s tunnel in grey rock with instruments bolted to the wall and cables along the floor. Grey rock, '
       'orange cables and white light.',
  splash=None)

B(key='HZ_ENCAPSULATION_PLANT', kind='REG', name='Encapsulation Plant', tech=GEO, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 2), gates=[('PrereqOrBuildings', blist(NUCLEAR))],
  eff=[('YieldChanges', yields(0, 2)), ('iHealth', 3)], props=[(PREP, 5), (WATER, -5), (AIR, -2)],
  flav=[('PRODUCTION', 3), ('GROWTH', 3)],
  summary='+2 production, +3 health, preparedness 5, water pollution -5, air pollution -2; needs a nuclear power '
          'plant; replaces the Interim Storage Hall',
  pedia="An encapsulation plant prepares spent fuel for its last journey. In the Swedish KBS-3 method, followed also "
        "in Finland, the fuel assemblies are placed in a cast iron insert inside a thick capsule of copper, a metal "
        "that corrodes very slowly in the oxygen-free water deep in rock, and the lid is sealed so that the capsule "
        "can be lowered into the repository below. The plant inspects every capsule before it leaves. Where an interim "
        "store only keeps waste waiting, an encapsulation plant readies it to be put away for good.",
  strategy="Sealing spent fuel in copper makes a city with a nuclear plant cleaner, healthier and better prepared, "
           "and adds production. It replaces the Interim Storage Hall and keeps all of its effects.",
  icon='A large polished copper canister standing upright in a bright white hall. Copper and white.',
  splash=None)

B(key='HZ_CAPSTONE_VAULT', kind='NW', name='Waste Management Agency', tech=GEO, adv='ADVISOR_SCIENCE',
  capstone='VAULT', sizes=(1, 0, 0, 2),
  gates=[('PrereqAmountBuildings', amount([(VPLANT, 2), (URL, 2)])), ('bForceNoPrereqScaling', 1)],
  eff=[('iHealth', 4), ('iHappiness', 3), ('CommerceChanges', commerce(0, 10, 4)), ('CommerceModifiers', commerce(0, 15)),
       ('GlobalBuildingExtraCommerces', gbec([(b, (2, 2)) for b in (VPLANT, HOTCELL, POND, WORKS, LLW, URL, ENCAP)]))],
  gp=('UNIT_GREAT_ENGINEER', 3), props=[(PREP, 8), (WATER, -6)], flav=[('SCIENCE', 5), ('GOLD', 2)],
  summary='capstone: every Vitrification Plant, Hot Cell Laboratory, Cooling Pond Hall, Decommissioning Works, '
          'Low-Level Waste Vault, Underground Rock Laboratory and Encapsulation Plant +2 gold +2 research; +4 health, '
          '+3 happiness, +10 research, +4 culture, +15 percent research, Great Engineer '
          'points; needs 2 Vitrification Plants and 2 Underground Rock Laboratories (not scaled by map size)',
  pedia="Nuclear nations learned that waste needs an owner of its own: a body that holds it, pays for it from a fund "
        "built up from every unit of electricity sold, and keeps the timetable that runs past every government. "
        "Switzerland's waste producers and the Confederation founded Nagra on 4 December 1972; Sweden's nuclear "
        "operators set up SKB, which devised the KBS-3 method; France created Andra within its Atomic Energy "
        "Commission in 1979 and made it independent by a law of 1991; Finland's two nuclear companies founded Posiva in "
        "1995 to build Onkalo. Such agencies choose sites with the towns that will host them, build the laboratories "
        "and repositories, and answer for them for generations.",
  strategy="A national agency that owns the waste adds gold and research to almost every building of the thread you "
           "own and brings health, contentment and research to its city. It needs two Vitrification Plants and two "
           "Underground Rock Laboratories in your empire.",
  icon='A plain seal with a stylised mountain over a horizontal line and a small capsule beneath it. Slate blue, '
       'copper and white.',
  splash='A council room with a long table, a large cut-away model of a repository in its centre showing tunnels deep '
         'in rock, and maps of a coast on the walls, the window showing a quiet coastal town. Slate blue, copper and '
         'warm wood.')

# ------------------------------------------------------------------ Waste Transmutation (Transhuman, cost_col 122)
B(key='HZ_TRANSMUTATION_REACTOR', kind='REG', name='Transmutation Reactor', tech=TRN, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 3), gates=[('bPrereqPower', 1)],
  eff=[('bPower', 1), ('YieldChanges', yields(0, 6)), ('CommerceChanges', commerce(4, 4)), ('iHealth', 3)],
  props=[(WATER, -6), (AIR, -3)], flav=[('PRODUCTION', 5), ('SCIENCE', 2)],
  summary='provides power, +6 production, +4 gold, +4 research, +3 health, water pollution -6, air pollution -3',
  pedia="A transmutation reactor would burn the longest-lived part of nuclear waste. In the accelerator-driven design "
        "a beam from a particle accelerator strikes a heavy-metal target in the heart of a reactor core that cannot "
        "keep a chain reaction going on its own, and the neutrons this releases split the heavy elements in the waste "
        "into lighter ones that decay within centuries rather than hundreds of thousands of years. When the beam stops, "
        "the reactor stops. Belgium's MYRRHA project at Mol is the first full-scale attempt; a plant of this kind "
        "assumes the idea made routine, giving power while it shortens the waste's life.",
  strategy="A reactor that burns long-lived waste supplies power to its city and adds production, gold, research and "
           "health while making the city cleaner.",
  icon='A squat round reactor vessel with a straight beam pipe entering from the side, glowing faint blue. Steel, '
       'blue and white.',
  splash=None)

# ------------------------------------------------------------------ Rolling Stewardship (Stellar, cost_col 128)
B(key='HZ_STEWARDSHIP_CHAPTER_HOUSE', kind='REG', name='Stewardship Chapter House', tech=STW, adv='ADVISOR_CULTURE',
  sizes=(1, 1, 1, 1), gates=[],
  eff=[('iHappiness', 3), ('CommerceChanges', commerce(0, 4, 10))], props=[('EDUCATION', 4), (PREP, 4)],
  flav=[('CULTURE', 5), ('SCIENCE', 1)],
  summary='+3 happiness, +4 research, +10 culture, education 4, preparedness 4',
  pedia="A stewardship chapter house is where the custody of the buried waste is handed on. Its keepers hold the "
        "maps, the inventories and the records of every repository, renew the markers, teach the next generation what "
        "lies below and why, and once in every generation hand the whole charge to their successors in public. The "
        "idea joins proposals from the 1980s, Thomas Sebeok's atomic priesthood among them, to the later proposal of "
        "rolling stewardship, in which each generation takes over from the last. The building imagines such custody "
        "made an institution as lasting as a church or a university.",
  strategy="A house that hands on the charge of the buried waste brings contentment, culture and education to any "
           "city.",
  icon='A low stone hall with a round window and a heavy wooden door, a ledger carved over the lintel. Stone grey, '
       'oak brown and deep blue.',
  splash=None)


# ====================================================================================== WRITE
def main():
    import emit_jg as X
    if sorted(TECHS) != sorted(PLAN_MINE):
        sys.exit('techs not matching the plan: %s / %s' % (sorted(TECHS), sorted(PLAN_MINE)))
    entries, art = X.write_all(sys.modules[__name__])
    print('written: %d buildings, %d text entries, %d art rows' % (len(SPEC), len(entries), len(art) - 1))
    for e in SPEC:
        print('  %-3s %-38s %-31s %6d  %s' % (e['kind'], e['key'], e['tech'], cost(e), e['summary']))


if __name__ == '__main__':
    sys.path.insert(0, HERE)
    sys.modules.setdefault('gen_jg', sys.modules[__name__])
    main()
