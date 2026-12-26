# -*- coding: ascii -*-
"""Generator for Horizons batch RK (round 11 "Grandeur"): the thread "the Kiln" - ceramics and glass.

    python gen_rk.py

ONE table (the data section below) holds every name, number and text of the batch. It writes:
  Modules\\Horizons\\Horizons_RK_CIV4BuildingInfos.xml        9 ordinary buildings (3 space), 4 World Wonders, capstone
  XML\\GameText\\Modules\\Horizons\\Horizons_RK_CIV4GameText.xml   buildings and the four texts of the 7 technologies
  techs_RK.tsv, art_RK.tsv, rehome_RK.tsv, gp_names_RK.tsv, hints_RK.json
No units: the thread has no honest unit of its own (notes_RK.md section 2).
Prices come from content\\r11\\TECH_PLAN_R11.tsv (cost_col) at every run (ROUND11_GUIDE 4.2); a technology that is not
in the plan yet gets a PROVISIONAL cost_col = the median cost_col of the live technologies of its draft era, and a line
"PROVISIONAL: <type>" is printed. Edit here and re-run; never hand-edit the generated files. notes_RK.md is by hand.
Pattern: round-11 batch RZ (gen_rz.py), itself after round 8's CL.
"""
import io, json, os, re, statistics, sys

HERE = os.path.dirname(os.path.abspath(__file__))
RK = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(RK))
MOD = os.path.dirname(HZ)
R11 = os.path.join(HZ, 'content', 'r11')
PLAN = os.path.join(R11, 'TECH_PLAN_R11.tsv')
DRAFT = os.path.join(R11, 'TECH_DRAFT_R11.tsv')
COLS = os.path.join(HZ, 'content', 'r7', 'cost_columns.tsv')
LEVELS = os.path.join(HZ, 'content', 'r8', 'cost_levels_r8.tsv')
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs_r11_installed.json'), encoding='utf-8'))
EARTH = ['MAPCATEGORY_EARTH']
SPACE = ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_SOLAR_SYSTEM']     # "orbital building" (ROUND3_GUIDE, ROUND9_GUIDE 2)
RULE = {'REG': 'rule_REG', 'NW': 'rule_NW', 'WW': 'rule_WW'}
THREAD = 'RK'

USE_TRADITION = True          # the capstone's free promotion (batch NA writes PROMOTION_HZ_TRADITION_KILN)
TRADITION = 'PROMOTION_HZ_TRADITION_KILN'


def tradition_known():
    """the block is written only once the promotion exists (live, or staged by batch NA)"""
    if TRADITION in set(R['types']):
        return True
    na = os.path.join(HZ, 'staging', 'NA', 'Modules', 'Horizons')
    if os.path.isdir(na):
        for f in os.listdir(na):
            if f.endswith('PromotionInfos.xml') and ('<Type>%s</Type>' % TRADITION) in io.open(
                    os.path.join(na, f), encoding='utf-8', errors='replace').read():
                return True
    return False


TRADITION_ON = USE_TRADITION and tradition_known()


def read_tsv(path):
    lines = io.open(path, encoding='utf-8').read().splitlines()
    head = lines[0].split('\t')
    return [dict(zip(head, ln.split('\t'))) for ln in lines[1:] if ln.strip()]


PLAN_ROWS = read_tsv(PLAN)
PLAN_RK = dict((d['type'], d) for d in PLAN_ROWS if d.get('round') == '11' and d.get('thread') == THREAD)
PLAN_ALL = dict((d['type'], d) for d in PLAN_ROWS)
DRAFT_RK = dict((d['type'], d) for d in read_tsv(DRAFT) if d.get('batch') == THREAD and d.get('priority') == 'must')
DRAFT_ALL = dict((d['type'], d) for d in read_tsv(DRAFT))

LIVE_COLS = {}
for _d in read_tsv(COLS):
    if _d.get('cost_col', '').strip():
        LIVE_COLS[_d['type']] = float(_d['cost_col'])

LEVEL = {}
for _d in read_tsv(LEVELS):
    if not _d.get('cost_col', '').strip() or not _d.get('rule_REG', '').strip():
        continue
    c = int(float(_d['cost_col']))
    cur = LEVEL.setdefault(c, dict(_d))
    if not cur.get('median_unit') and _d.get('median_unit'):
        cur['median_unit'] = _d['median_unit']

ERA_MAP = {'STELLAR': 'C2C_ERA_GALACTIC'}


def era_type(name):
    name = name.strip().upper()
    if name.startswith('C2C_ERA_'):
        return name
    return ERA_MAP.get(name, 'C2C_ERA_' + name)


def era_median_cost_col(era):
    vals = []
    for t, i in R['techs'].items():
        if not i.get('enabled') or i.get('era') != era:
            continue
        if t in PLAN_ALL and PLAN_ALL[t].get('cost_col', '').strip():
            vals.append(float(PLAN_ALL[t]['cost_col']))
        elif t in LIVE_COLS:
            vals.append(LIVE_COLS[t])
    return int(round(statistics.median(vals)))


PROVISIONAL = []


def cost_col(tech):
    if tech in PLAN_ALL and PLAN_ALL[tech].get('cost_col', '').strip():
        return int(float(PLAN_ALL[tech]['cost_col']))
    if tech in LIVE_COLS:
        return int(LIVE_COLS[tech])
    if tech in DRAFT_ALL:
        if tech not in PROVISIONAL:
            PROVISIONAL.append(tech)
        return era_median_cost_col(era_type(DRAFT_ALL[tech]['era']))
    raise KeyError('no cost column for %s' % tech)


def cost(e):
    """House rule at the most advanced cost column of PrereqTech + and_techs: rule_REG / rule_NW / rule_WW."""
    c = max([cost_col(e['tech'])] + [cost_col(t) for t in e.get('and_techs', [])])
    return int(float(LEVEL[c][RULE[e['kind']]]))


def tech_era(tech):
    if tech in PLAN_RK:
        return era_type(PLAN_RK[tech]['era'])
    return era_type(DRAFT_RK[tech]['era'])


def tech_name(t):
    if t in PLAN_ALL and PLAN_ALL[t].get('name'):
        return PLAN_ALL[t]['name']
    if t in DRAFT_ALL:
        return DRAFT_ALL[t]['name']
    return R['techs'].get(t, {}).get('desc') or t


# ------------------------------------------------------------------ XML value helpers (CL / RZ pattern)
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


def free_bonus(pairs):
    return ('raw', [('ExtraFreeBonus', [('FreeBonus', b), ('iNumFreeBonuses', n)]) for b, n in pairs])


def flavors(pairs):
    return ('raw', [('Flavor', [('FlavorType', 'FLAVOR_' + f), ('iFlavor', n)]) for f, n in pairs])


def props(pairs):
    return ('raw', [('PropertySource', [('PropertySourceType', 'PROPERTYSOURCE_CONSTANT'), ('PropertyType', 'PROPERTY_' + p),
                                        ('iAmountPerTurn', a)]) for p, a in pairs])


def culture_doubling(n):
    return [('CommerceChangeDoubleTimes', commerce(0, 0, 1000))] if n else []


SCI, ENG = 'SPECIALIST_SCIENTIST', 'SPECIALIST_ENGINEER'
POR, PLA, OPT, GLF, TEC, TPS, REG = (
    'TECH_HZ_PORCELAIN_MAKING', 'TECH_HZ_PLATE_GLASS', 'TECH_HZ_OPTICAL_GLASS', 'TECH_HZ_GLASS_FIBER',
    'TECH_HZ_TECHNICAL_CERAMICS', 'TECH_HZ_THERMAL_PROTECTION', 'TECH_HZ_REGOLITH_GLASS')
ORDER = [POR, PLA, OPT, GLF, TEC, TPS, REG]

# ====================================================================================== THE TABLE
# ---------------------------------------------------------------- technologies
# type: (advisor, flavors, effect, quote_source, pedia, quote, strategy, icon brief)
TECHS = {}
TECHS[POR] = (
    'ADVISOR_ECONOMY', 'FLAVOR_GOLD:5;FLAVOR_CULTURE:4', '',
    'Marco Polo, The Book of Ser Marco Polo, Book II, ch. 82 ("Of the City of Zayton"), trans. Henry Yule, 3rd ed. '
    'rev. Henri Cordier (London: John Murray, 1903), vol. II, p. 235 - verified verbatim by the reviewer in the '
    'archive.org text of that volume (bookofsermarcopo21903polo), 2026-11-28',
    "Porcelain is pottery fired so hot that its body turns partly to glass: white, hard, ringing when struck and thin "
    "enough to let light through. Potters in China were making high-fired wares with a glassy glaze under the Eastern "
    "Han dynasty, in the second century AD, and under the Sui and Tang the kilns of Xing in Hebei fired true white "
    "porcelain. The secret lay in the materials, kaolin and porcelain stone, and in kilns that reached about 1,300 "
    "degrees. Jingdezhen in Jiangxi, named after the Jingde reign period of the early eleventh century, became the "
    "porcelain capital of the world, and its blue-and-white ware, painted with cobalt from Persia, travelled to Asia, "
    "Africa and Europe. European princes paid fortunes for it and tried for centuries to copy it, until Ehrenfried "
    "Walther von Tschirnhaus and Johann Friedrich Boettger succeeded at Dresden in 1708. Hard, clean and proof against "
    "acids and heat, porcelain then became the chemist's crucible and dish, and later the insulator that carried the "
    "first long-distance power lines.",
    '"...in this province there is a town called Tyunju, where they make vessels of porcelain of all sizes, the '
    'finest that can be imagined." - Marco Polo',
    "Porcelain Making brings the Dragon Kiln, a source of gold, culture and porcelain wherever fine clay is at hand.",
    'A white porcelain vase with a cobalt-blue dragon painted on it, standing before the glowing mouth of a kiln. '
    'White, cobalt blue and ember orange.')
TECHS[PLA] = (
    'ADVISOR_ECONOMY', 'FLAVOR_PRODUCTION:5;FLAVOR_GOLD:3;FLAVOR_CULTURE:2', '',
    '1 Corinthians 13:12, King James Version (1611)',
    "Medieval window glass was blown, either into a bubble spun out into a disc of crown glass or into a cylinder slit "
    "and flattened, and no pane could be large or truly flat. In 1687 Bernard Perrot of Orleans showed the Academy of "
    "Sciences in Paris how to cast glass on a table: molten glass was poured onto iron, rolled flat, and then ground "
    "and polished into plates large enough for great mirrors. The royal mirror-glass manufactory founded in 1665 took "
    "up casting and settled at Saint-Gobain in Picardy in 1692, and in the 1770s a British company incorporated by "
    "Parliament began casting at Ravenhead in Lancashire. In 1832 Chance Brothers of Smethwick made the first British "
    "cylinder sheet glass with French and Belgian workers, and once Parliament had repealed the duty on glass in 1845 "
    "the price fell. Joseph Paxton's Crystal Palace for the Great Exhibition "
    "of 1851 was glazed with 293,000 panes made by Chance Brothers. In the same year Frederick Scott Archer published the wet collodion "
    "process, which put the photograph on a plate of glass. Flat glass made great mirrors, shop windows and bright "
    "rooms part of ordinary city life.",
    '"For now we see through a glass, darkly; but then face to face." - Paul the Apostle, 1 Corinthians 13:12',
    "Plate Glass brings the Plate Glass Works, which adds production and glassware where there is sand, and the "
    "Ravenhead Casting Hall.",
    'A large flat sheet of clear glass tilted on an iron casting table, glowing orange at one edge. Pale blue glass, '
    'dark iron and orange.')
TECHS[OPT] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:6;FLAVOR_PRODUCTION:2', '',
    'Galileo Galilei, Sidereus Nuncius (Venice, 1610), trans. Edward Stafford Carlos, The Sidereal Messenger '
    '(London: Rivingtons, 1880) (archive.org)',
    "Lenses had been ground for centuries, but the glass itself was the weak point: streaks, bubbles and uneven "
    "density bent the light unpredictably, and the large clear discs of flint glass that achromatic telescopes needed "
    "could hardly be had. The Swiss craftsman Pierre-Louis Guinand learned to stir the melt until it was even, and "
    "he brought his method to the glassworks that Joseph von Utzschneider set up in the former abbey of "
    "Benediktbeuern in Bavaria in 1805. There the young Joseph von Fraunhofer took charge of the whole works in 1811; "
    "measuring how his glasses bent light of each colour, he mapped hundreds of dark lines in the spectrum of the Sun, "
    "the beginning of spectroscopy. In Jena the chemist Otto Schott founded a glassworks in 1884 with the physicist "
    "Ernst Abbe and the instrument maker Carl Zeiss, and it made dozens of new glasses with exactly known optical "
    "properties and, from the late 1880s, heat-resistant borosilicate glass. Microscopes, cameras and telescopes could now be designed by calculation "
    "rather than by trial, and the camera lenses of Joseph Petzval and his successors needed exactly such glass.",
    '"...I prepared a tube, at first of lead, in the ends of which I fitted two glass lenses..." - Galileo Galilei',
    "Optical Glass brings the Optical Glassworks, which adds research and an engineer, and the Glass Hut of "
    "Benediktbeuern.",
    'A thick clear glass disc on a cloth with a rainbow spectrum cast through it onto a white card. Clear glass, '
    'rainbow colours and dark blue.')
TECHS[GLF] = (
    'ADVISOR_ECONOMY', 'FLAVOR_PRODUCTION:6;FLAVOR_SCIENCE:2', '',
    'Charles K. Kao, title of his Nobel Lecture, Stockholm, 8 December 2009 - capitalisation as nobelprize.org prints '
    'it (read by the reviewer 2026-11-28)',
    "Glass can be drawn into threads finer than a hair, and glassworkers had long spun it for ornaments, but fibre in "
    "bulk came only in the 1930s. At Owens-Illinois in Ohio, Games Slayter and his colleagues found ways to blow and "
    "draw molten glass into wool and into continuous filaments, and in 1938 a new company was formed to make them. The wool insulated houses, "
    "ovens and refrigerators; woven filaments made cloth that would not burn. In the 1940s glass fibre set in "
    "polyester resin gave glass-reinforced plastic, light, strong and transparent to radio waves, used first for the "
    "radomes of aircraft radar and soon for boat hulls, car bodies and helmets: the first modern composite material. "
    "In 1954 Harold Hopkins and Narinder Singh Kapany reported in Nature that a bundle of glass fibres could carry an "
    "image, the basis of the fibrescope, and in 1966 Charles Kao and George Hockham argued that glass freed of its "
    "traces of iron and other impurities could carry light far enough to serve as a telephone line.",
    '"Sand from Centuries Past: Send Future Voices Fast." - Charles K. Kao, title of his Nobel Lecture, 2009',
    "Glass Fiber brings the Glass Wool Plant, which adds production and fiberglass to a powered industrial city.",
    'A loose skein of fine white glass threads glinting as it spills from a small spinning drum. White, silver and '
    'pale yellow.')
TECHS[TEC] = (
    'ADVISOR_SCIENCE', 'FLAVOR_PRODUCTION:5;FLAVOR_SCIENCE:4;FLAVOR_MILITARY:2', '',
    'Josiah Wedgwood, title of his paper in Philosophical Transactions of the Royal Society of London 72 (1782), '
    'doi 10.1098/rstl.1782.0021 (title as cited in Wikipedia, "Wedgwood scale")',
    "Twentieth-century engineers asked ceramics to do what metals could not: to keep their shape and insulation in "
    "great heat, to resist wear, and to carry useful electric and magnetic properties. Alumina insulators replaced "
    "porcelain in spark plugs, and steatite and other ceramics carried radio and power circuits. In 1930 Yogoro Kato "
    "and Takeshi Takei in Tokyo invented ferrites, magnetic ceramics that later filled transformers, aerials and the "
    "core memories of early computers. In wartime research of the early 1940s barium titanate was found to store "
    "electric charge far better than earlier materials, the stuff of capacitors and of piezoelectric sonar. Nuclear "
    "power was built on a ceramic too: reactor fuel became sintered pellets of uranium dioxide, which stay solid far "
    "above the melting point of uranium metal. Zirconia, which Walther Nernst had used for the glowing rod of his "
    "lamp in 1897, served Emil Baur and Hans Preis in 1937 as the solid electrolyte of a ceramic fuel cell. "
    "Universities opened schools of ceramic engineering, the first in the United States at Ohio State in 1894.",
    '"An attempt to make a thermometer for measuring the higher degrees of heat, from a red heat up to the strongest '
    'that vessels made of clay can support." - Josiah Wedgwood',
    "Technical Ceramics brings the Ceramic Insulator Works, the Solar Furnace of Odeillo and the School of Ceramic "
    "Engineering, the thread's crowning institution.",
    'A white ceramic power-line insulator with stacked ribbed discs beside a small black ring magnet. White, black '
    'and steel grey.')
TECHS[TPS] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:6;FLAVOR_PRODUCTION:3', '',
    'John F. Kennedy, address at Rice University, Houston, 12 September 1962, text as printed by Wikisource ("We '
    'choose to go to the Moon")',
    "A spacecraft coming home from orbit carries an enormous energy of motion, and almost all of it must be turned "
    "into heat in the air. In 1951 H. Julian Allen and Alfred Eggers of the National Advisory Committee for "
    "Aeronautics found that a blunt nose, unlike a pointed one, pushes a shock wave ahead of it that carries most of "
    "that heat away. The first capsules wore ablative shields of layered glass fibre that charred and boiled away layer by "
    "layer, as Mercury's did from 1961 and Apollo's did on the way back from the Moon. A reusable spaceplane needed a "
    "shield that would survive many flights: the Space Shuttle, first launched on 12 April 1981, was clad in more than "
    "twenty thousand tiles of silica fibre, so poor at conducting heat that one can be held by its edges moments after "
    "it leaves a furnace, while its nose and the leading edges of its wings were of reinforced carbon-carbon. The "
    "Soviet Buran, which flew once in 1988, used tiles of the same kind. Engineers now test ceramic-matrix composites "
    "and ultra-high-temperature ceramics in arc jets, where an electric arc heats gas to the temperatures of entry.",
    '"...re-entering the atmosphere at speeds of over 25 thousand miles per hour, causing heat about half that of '
    'the temperature of the sun..." - John F. Kennedy',
    "Thermal Protection Systems brings the Heat Shield Tile Plant and the Arc Jet Complex.",
    'A blunt capsule falling nose first through a sheet of orange plasma, its dark heat shield glowing. Orange, '
    'black and deep blue.')
TECHS[REG] = (
    'ADVISOR_ECONOMY', 'FLAVOR_PRODUCTION:6;FLAVOR_GROWTH:2;FLAVOR_SCIENCE:2', '',
    'NASA SP-413, Space Settlements: A Design Study, ed. Richard D. Johnson and Charles Holbrow (1977), chapter 4, '
    '"Mining, Transport, and Processing in Space" (settlement.nss.org/75SummerStudy/Chapt4.html)',
    "The soil of the Moon is rich in silica and metal oxides, and melted it turns to glass. Gerard O'Neill's plans "
    "for space habitats, set out in The High Frontier (1976), relied on material from the Moon, launched cheaply from "
    "its weak gravity, to build and shield them, and the NASA design study of a settlement in orbit published in 1977 "
    "called for its window glass to be made from lunar soil. Studies of the 1980s argued that glass made in the dry "
    "vacuum of space could be much stronger than glass on Earth, where traces of water weaken it, and proposed "
    "glass-glass composites and glass fibre from lunar soil as building materials. Later experiments melted and "
    "sintered imitation regolith with microwaves, lasers and concentrated sunlight, and in 2013 the European Space "
    "Agency printed a building block of one and a half tonnes from simulated lunar soil. Glass made from the dust underfoot would let settlements on the Moon and the cities in orbit glaze, "
    "insulate and reinforce themselves without lifting every tonne of material out of the deep gravity well of the "
    "Earth.",
    '"To provide window areas for the space structure, glass is to be manufactured from lunar materials." - Space '
    'Settlements: A Design Study, 1977',
    "Regolith Glass brings the Regolith Glass Fiber Mill, the Habitat Glazing Works and the Heat Shield Refit Bay, "
    "three industries for cities in space.",
    'A glowing drop of molten grey moon dust turning into clear glass under a beam of focused sunlight, the Moon '
    'behind. Grey, gold and black.')

# ---------------------------------------------------------------- buildings
# key = Type without BUILDING_; kind REG / NW / WW; sizes = iCost Size/Count/Materials/Complexity
# space = the ROUND9_GUIDE 5 cap the building sits under (notes section 4)
SPEC = []


def B(**k):
    k.setdefault('cats', EARTH)
    k.setdefault('gp', None)
    k.setdefault('nuke', False)
    SPEC.append(k)


KILN, PLATE, OPTW, WOOL, INSUL, TILE = (
    'BUILDING_HZ_DRAGON_KILN', 'BUILDING_HZ_PLATE_GLASS_WORKS', 'BUILDING_HZ_OPTICAL_GLASSWORKS',
    'BUILDING_HZ_GLASS_WOOL_PLANT', 'BUILDING_HZ_CERAMIC_INSULATOR_WORKS', 'BUILDING_HZ_HEAT_SHIELD_TILE_PLANT')
# live replacement chains, listed in full so that a PrereqOrBuildings gate survives the upgrade (PRIMER 4.1)
POTTERY_LINE = ['BUILDING_POTTERS_WORKSHOP', 'BUILDING_PORCELAIN_WORKSHOP', 'BUILDING_FACTORY_POTTERY',
                'BUILDING_FACTORY_PORCELAIN_WARES', 'BUILDING_MANUFACTURING_DISTRICT']
GLASS_LINE = ['BUILDING_GLASSBLOWERS_WORKSHOP', 'BUILDING_FACTORY_GLASSWARE', 'BUILDING_MANUFACTURING_DISTRICT']
OPTICS_LINE = ['BUILDING_HZ_OPTICAL_INSTRUMENT_MAKER', 'BUILDING_HZ_CAMERA_WORKS',
               'BUILDING_ELECTRONICS_MANUFACTURING_DISTRICT']
ROCKET_LINE = ['BUILDING_JET_PROPULSION_LABORATORY', 'BUILDING_ROCKET_FUEL_REFINERY']

# ------------------------------------------------------------------ Porcelain Making (Medieval)
B(key='HZ_DRAGON_KILN', kind='REG', name='Dragon Kiln', tech=POR, adv='ADVISOR_ECONOMY', sizes=(1, 1, 1, 1),
  gates=[('Bonus', 'BONUS_FINE_CLAY'), ('PrereqOrBuildings', blist(POTTERY_LINE))],
  eff=[('YieldChanges', yields(0, 1)), ('CommerceChanges', commerce(3, 0, 2)),
       ('ExtraFreeBonuses', free_bonus([('BONUS_PORCELAIN', 1)]))],
  props=[('AIR_POLLUTION', 1)], flav=[('GOLD', 4), ('CULTURE', 2), ('PRODUCTION', 1)],
  summary='+1 production, +3 gold, +2 culture, 1 Porcelain, air pollution 1; needs Fine Clay and a potters\' or '
          'porcelain workshop (or its successors)',
  pedia="A dragon kiln is a long, narrow tunnel of brick built straight up the slope of a hill, so that the whole kiln "
        "draws like a chimney. Potters in southern China may have built the first ones as early as the Shang dynasty, "
        "when they were only a few metres long; by the twelfth century some climbed more than a hundred metres up "
        "their hills. The ware was stacked in clay boxes called saggars along the whole length. Firing began at the bottom, and stokers fed "
        "wood through holes in the sides as the heat crept upwards, section by section, until the top glowed as hot as "
        "the bottom. One firing could hold tens of thousands of pieces, and the kilns of the south supplied the trade "
        "that carried Chinese ceramics across the Indian Ocean. Dragon kilns are still fired in parts of China and "
        "Southeast Asia.",
  strategy="A long climbing kiln adds gold, culture and a supply of porcelain to a city with fine clay and a potters' "
           "workshop. Two of them are needed for the School of Ceramic Engineering.",
  icon='A long brick tunnel kiln climbing a green hillside like a dragon, smoke rising from side holes along its back. '
       'Brick red, green and grey smoke.',
  splash=None)

# ------------------------------------------------------------------ Plate Glass (Renaissance)
B(key='HZ_PLATE_GLASS_WORKS', kind='REG', name='Plate Glass Works', tech=PLA, adv='ADVISOR_ECONOMY', sizes=(1, 1, 1, 2),
  gates=[('Bonus', 'BONUS_SAND'), ('PrereqOrBuildings', blist(GLASS_LINE))],
  eff=[('YieldChanges', yields(0, 3)), ('CommerceChanges', commerce(3)),
       ('ExtraFreeBonuses', free_bonus([('BONUS_GLASSWARE', 1)]))],
  props=[('AIR_POLLUTION', 2)], flav=[('PRODUCTION', 4), ('GOLD', 3)],
  summary='+3 production, +3 gold, 1 Glassware, air pollution 2; needs Sand and a glassblower\'s workshop (or its '
          'successors)',
  pedia="A plate glass works turned a furnace of molten glass into flat, clear sheets. Pots of glass were carried from "
        "the furnace on cranes and tipped onto a heavy iron casting table, and an iron roller pressed the glowing mass "
        "into an even plate. The plate cooled slowly for days in an annealing oven so that it would not crack, and was "
        "then ground flat with sand and water and polished with ever finer powders, at first by hand and later by "
        "machines driven by steam engines. Grinding and polishing took more time than everything else. The finished "
        "plates became mirrors, carriage and shop windows and the glazing of grand rooms, and the works needed coal, "
        "sand, alkali and a great deal of labour.",
  strategy="Casting and polishing flat glass adds production, gold and a supply of glassware to a city with sand and "
           "a glassblowers' workshop. Two of them are needed for the School of Ceramic Engineering.",
  icon='A wide iron casting table with a glowing sheet of glass being rolled flat by a heavy roller. Dark iron, '
       'orange glow and pale blue glass.',
  splash=None)

B(key='HZ_RAVENHEAD_CASTING_HALL', kind='WW', name='Ravenhead Casting Hall', tech=PLA, adv='ADVISOR_ECONOMY',
  sizes=(2, 0, 2, 2),
  gates=[('iPrereqPopulation', 6), ('PrereqInCityBuildings', blist([PLATE]))],
  # review r11-rev-t3: 2.7 x the Renaissance median at its final price (3,480): production 8 -> 4, gold 6 -> 3 and
  # the per-Plate-Glass-Works gold line removed (now about 1.55 x)
  eff=[('YieldChanges', yields(0, 4)), ('CommerceChanges', commerce(3, 0, 3))] + culture_doubling(1) +
      [('ExtraFreeBonuses', free_bonus([('BONUS_GLASSWARE', 2)]))],
  gp=('UNIT_GREAT_ENGINEER', 2), props=[('TOURISM', 2), ('AIR_POLLUTION', 3)],
  flav=[('PRODUCTION', 5), ('GOLD', 4), ('CULTURE', 1)], nuke=False,
  summary='+4 production, +3 gold, +3 culture (doubles), 2 Glassware, Great Engineer points, tourism 2, air '
          'pollution 3; needs pop 6 and a Plate Glass Works',
  pedia="For most of a century the best plate glass came from France, until a company of British investors, "
        "incorporated by Act of Parliament, set out to cast it at home in the 1770s. They built their works at "
        "Ravenhead, near St Helens in Lancashire, where coal and sand lay close at hand, and its casting hall was "
        "said to be the largest industrial building in Britain; local people called it the cathedral. Inside, "
        "crucibles of molten glass were swung from the furnaces to iron casting tables and rolled into plates, which "
        "were then ground and polished for mirrors, coach windows and the shop fronts of growing towns. The works "
        "passed through several hands and in 1901 was taken over by the glassmakers of St Helens, the town that "
        "became the centre of the British glass industry.",
  strategy="The great casting hall adds production, gold, glassware and Great Engineers, and every Plate Glass Works "
           "you own earns more. It needs a Plate Glass Works in the city.",
  icon='A very long brick hall with tall chimneys and arched windows, glowing furnace light inside. Brick red, soot '
       'black and orange.',
  splash='Inside an enormous brick casting hall in Lancashire around 1780: by the light of furnaces, teams of workmen '
         'in leather aprons swing a crucible of molten glass on a crane over a long iron table while others stand '
         'ready with a heavy roller; tall arched windows and roof beams vanish into smoke above. Orange furnace glow, '
         'brick red, iron black.')

# ------------------------------------------------------------------ Optical Glass (Industrial)
B(key='HZ_OPTICAL_GLASSWORKS', kind='REG', name='Optical Glassworks', tech=OPT, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 2),
  gates=[('Bonus', 'BONUS_GLASSWARE'), ('PrereqOrBuildings', blist(OPTICS_LINE))],
  eff=[('YieldChanges', yields(0, 1)), ('CommerceChanges', commerce(1, 5)),
       ('SpecialistCounts', specialists([(ENG, 1)]))],
  props=[('EDUCATION', 4)], flav=[('SCIENCE', 5), ('PRODUCTION', 2)],
  summary='+1 production, +1 gold, +5 research, 1 Engineer slot, education 4; needs Glassware and an Optical '
          'Instrument Maker (or its successors)',
  pedia="An optical glassworks made glass for lenses and prisms rather than for windows or bottles. Each melt was "
        "small, a single clay pot fired for a day or more and stirred again and again so that no streak remained; then "
        "the furnace was walled up and the pot left to cool for a week or longer. The cold lump was broken open, and "
        "only clear pieces without bubbles or strain were kept, sawn, polished on two faces and tested. Every glass "
        "was measured for how strongly it bent light and how widely it spread the colours, and the works sold its "
        "glasses from a printed catalogue, so that a lens designer could choose them as a chemist chooses reagents.",
  strategy="A works for glass of exactly known properties adds research and a place for an engineer to a city that "
           "already makes optical instruments. The Glass Hut of Benediktbeuern makes every one of them stronger.",
  icon='A cracked-open clay pot holding a clear block of glass, a small prism beside it throwing a rainbow. Clay '
       'brown, clear glass and rainbow colours.',
  splash=None)

B(key='HZ_BENEDIKTBEUERN_GLASS_HUT', kind='WW', name='Glass Hut of Benediktbeuern', tech=OPT, adv='ADVISOR_SCIENCE',
  sizes=(2, 0, 1, 3),
  gates=[('iPrereqPopulation', 7), ('PrereqInCityBuildings', blist([OPTW]))],
  eff=[('CommerceChanges', commerce(0, 12, 3)), ('CommerceModifiers', commerce(0, 10)),
       ('GlobalBuildingExtraCommerces', gbec([(OPTW, (0, 2))]))],
  gp=('UNIT_SCIENTIST', 3), props=[('EDUCATION', 10), ('TOURISM', 2)],
  flav=[('SCIENCE', 7), ('CULTURE', 2)], nuke=True,
  summary='+12 research, +3 culture, +10 percent research, every Optical Glassworks +2 research, Great Scientist '
          'points, education 10, tourism 2; needs pop 7 and an Optical Glassworks',
  pedia="Benediktbeuern, an old Benedictine abbey below the Bavarian Alps, was dissolved in 1803, and in 1805 Joseph "
        "von Utzschneider bought its buildings and set up glassworks there for his optical institute in Munich. The "
        "Swiss glassmaker Pierre-Louis Guinand ran the melts until 1814, and the young Joseph von Fraunhofer, who "
        "worked there from 1807 to 1819, became head of the glass grinding in 1809 and of the whole works in 1811. In "
        "the glass hut he made flint and crown glass purer than any before, and in 1814, measuring how prisms of his "
        "glass bent each colour, he found and mapped the dark lines in the spectrum of the Sun that now bear his "
        "name. His lenses made the refractors of the age the best in the world. The glass hut survives as a museum.",
  strategy="The glass hut where the dark lines of the Sun were found brings research, a research bonus and Great "
           "Scientists, and every Optical Glassworks you own grows more exact. It needs an Optical Glassworks in the "
           "city.",
  icon='A small stone glass hut with a tall chimney beside the twin baroque towers of an abbey church. Cream stone, '
       'dark roof and furnace glow.',
  splash='The former Benedictine abbey of Benediktbeuern under the Bavarian Alps around 1815: in a low stone glass hut '
         'beside the onion-domed church towers, a young man in a waistcoat looks through a small telescope at a '
         'prism while a furnace glows behind him and a narrow rainbow spectrum crossed by dark lines falls on a '
         'white card. Cream stone, alpine green, furnace orange and a rainbow.')

# ------------------------------------------------------------------ Glass Fiber (Atomic)
B(key='HZ_GLASS_WOOL_PLANT', kind='REG', name='Glass Wool Plant', tech=GLF, adv='ADVISOR_ECONOMY', sizes=(1, 1, 1, 2),
  gates=[('bPrereqPower', 1), ('Bonus', 'BONUS_SAND'), ('PrereqInCityBuildings', blist(['BUILDING_FACTORY']))],
  eff=[('YieldChanges', yields(0, 4)), ('CommerceChanges', commerce(3)),
       ('ExtraFreeBonuses', free_bonus([('BONUS_FIBERGLASS', 1)]))],
  props=[('AIR_POLLUTION', 3)], flav=[('PRODUCTION', 5), ('GOLD', 2)],
  summary='+4 production, +3 gold, 1 Fiberglass, air pollution 3; needs power, Sand and a Factory',
  pedia="A glass wool plant melts sand, soda and limestone, often with broken glass, and turns the melt into fibre. "
        "In the oldest method jets of steam or air tore thin streams of molten glass into fine fibres; later the melt "
        "was thrown through the holes of a fast-spinning cup, like candy floss. The fibres fell onto a moving belt "
        "with a binder and were cured into the soft yellow or white batts that line attics, walls, ovens and "
        "refrigerators. Other lines drew continuous filaments through hot platinum plates with hundreds of tiny "
        "holes, wound them on spools and wove them into cloth and mats for reinforced plastic. The plants used a "
        "great deal of power and kept their workers in protective clothing against the itching fibres.",
  strategy="Spinning glass into insulation and reinforcing fibre adds production, gold and a supply of fiberglass to "
           "a powered city with a Factory.",
  icon='A thick roll of fluffy yellow insulation unrolling from a factory belt. Yellow, white and steel grey.',
  splash=None)

# ------------------------------------------------------------------ Technical Ceramics (Atomic)
B(key='HZ_CERAMIC_INSULATOR_WORKS', kind='REG', name='Ceramic Insulator Works', tech=TEC, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 2),
  gates=[('bPrereqPower', 1), ('Bonus', 'BONUS_FINE_CLAY')],
  eff=[('YieldChanges', yields(0, 3)), ('CommerceChanges', commerce(2, 4))],
  props=[('AIR_POLLUTION', 2)], flav=[('PRODUCTION', 4), ('SCIENCE', 3)],
  summary='+3 production, +2 gold, +4 research, air pollution 2; needs power and Fine Clay',
  pedia="Electricity needs things that do not conduct it. A ceramic insulator works pressed and fired the white bells "
        "and ribbed columns of porcelain that hold power lines on their pylons, and from the 1930s also made smaller "
        "and stranger parts: spark-plug cores of sintered alumina, steatite bases for radio valves, ceramic "
        "capacitors, and the black ferrite cores of transformers and aerials. The raw powders were purified, mixed to "
        "exact recipes, pressed or extruded, and fired in long tunnel kilns whose temperature was held to a few "
        "degrees. Every high-voltage insulator was tested with a spark far stronger than any it would meet in "
        "service, and the rejects were broken up and fed back into the mix.",
  strategy="Firing insulators and electronic ceramics adds production, gold and research to a powered city with fine "
           "clay. The Solar Furnace of Odeillo makes every one of them stronger.",
  icon='A tall white porcelain high-voltage insulator with stacked ribbed sheds, a small spark arcing above it. '
       'White, steel grey and electric blue.',
  splash=None)

B(key='HZ_SOLAR_FURNACE_OF_ODEILLO', kind='WW', name='Solar Furnace of Odeillo', tech=TEC, adv='ADVISOR_SCIENCE',
  sizes=(2, 0, 2, 3),
  gates=[('iPrereqPopulation', 9), ('PrereqInCityBuildings', blist([INSUL]))],
  eff=[('YieldChanges', yields(0, 6)), ('CommerceChanges', commerce(0, 14, 4)), ('CommerceModifiers', commerce(0, 10)),
       ('GlobalBuildingExtraCommerces', gbec([(INSUL, (0, 2))]))],
  gp=('UNIT_SCIENTIST', 3), props=[('EDUCATION', 10), ('TOURISM', 4)],
  flav=[('SCIENCE', 7), ('PRODUCTION', 3)], nuke=False,
  summary='+6 production, +14 research, +4 culture, +10 percent research, every Ceramic Insulator Works +2 research, '
          'Great Scientist points, education 10, tourism 4; needs pop 9 and a Ceramic Insulator Works',
  pedia="The French chemist Felix Trombe used concentrated sunlight to melt and purify materials that no flame could "
        "heat cleanly enough, first with a mirror at Meudon after the Second World War and then with a solar furnace "
        "at Mont-Louis in the Pyrenees in 1949. The great furnace at Odeillo, on a sunny plateau of the eastern "
        "Pyrenees, was built from 1962 to 1968 and opened in 1969. Sixty-three flat heliostats stepped down the slope "
        "follow the Sun and throw its light onto a concave mirror of 9,600 pieces, which focuses about a megawatt "
        "onto a target a few tens of centimetres wide at temperatures of up to 3,500 degrees. Scientists use it to "
        "make and test ceramics and other materials at very high temperatures, among them shields for spacecraft.",
  strategy="The great mirror of the Pyrenees brings research, a research bonus, Great Scientists and visitors, and "
           "every Ceramic Insulator Works you own learns more. It needs a Ceramic Insulator Works in the city.",
  icon='A vast concave wall of mirrors on a mountainside reflecting a blazing point of sunlight onto a small tower. '
       'Silver, sky blue and white-hot gold.',
  splash='A sunny mountainside in the eastern Pyrenees: a huge concave wall of thousands of small mirrors, taller '
         'than a church, gathers sunlight from rows of flat mirrors stepped down the slope in front of it and focuses '
         'it into a white-hot point at the top of a slim tower, while a village and green pastures lie below. Silver, '
         'sky blue, white gold and green.')

B(key='HZ_CAPSTONE_KILN', kind='NW', name='School of Ceramic Engineering', tech=TEC, adv='ADVISOR_SCIENCE',
  capstone='KILN', sizes=(1, 0, 0, 2),
  # review r11-rev-t3: trimmed to the capstone rule exactly (1.5 x Atomic median 5.24 x investment 5,266 = 41.4;
  # now 42.8, the author's 58.4): the Heat Shield Tile Plant line (a LATER technology) and the Dragon Kiln's culture
  # went; bForceNoPrereqScaling as the installed round-8 Bell capstone (CU)
  gates=[('PrereqAmountBuildings', amount([(KILN, 2), (PLATE, 2)])), ('bForceNoPrereqScaling', 1)],
  eff=[('CommerceChanges', commerce(0, 4, 3)),
       ('GlobalBuildingExtraCommerces', gbec([(KILN, (1,)), (PLATE, (1,)), (OPTW, (0, 1)), (WOOL, (1,)),
                                               (INSUL, (0, 1))]))],
  gp=('UNIT_GREAT_ENGINEER', 2), props=[('EDUCATION', 8)], flav=[('SCIENCE', 5), ('PRODUCTION', 4), ('GOLD', 2)],
  summary='capstone: every Dragon Kiln, Plate Glass Works and Glass Wool Plant +1 gold, every Optical Glassworks and '
          'Ceramic Insulator Works +1 research; +4 research, +3 culture, Great Engineer points, education 8, Tradition '
          'of the Kiln for units trained here; needs 2 Dragon Kilns and 2 Plate Glass Works (not scaled by map size)',
  pedia="In 1894 the Ohio State University in Columbus opened the first school of ceramic engineering in the United "
        "States, with Edward Orton Jr. as its first director. Ohio's potteries and its makers of brick, tile and "
        "stoneware wanted engineers who understood clay as a chemist understands a reagent, and Orton taught raw "
        "materials, kilns and firing as a science. He is remembered for his pyrometric cones, slender pyramids of "
        "graded ceramic mixtures that bend at known temperatures and still tell potters and engineers when a firing "
        "is done. In 1898 he helped found the American Ceramic Society and was its first secretary from 1899 to 1917. "
        "Schools of ceramics and glass followed in other states and countries, and their graduates made the "
        "refractories, insulators, electronic ceramics and heat shields of the twentieth century.",
  strategy="The first school of ceramic engineering strengthens every kiln, glassworks and ceramics plant you own and "
           "gives units trained here the Tradition of the Kiln. It needs two Dragon Kilns and two Plate Glass Works in "
           "your empire.",
  icon='A university seal-like round plaque with a potter\'s cone, a flask and a gear on it, on a dark red field. '
       'Scarlet, grey and gold.',
  splash='A university laboratory in Ohio in the 1890s: young men in shirtsleeves and aprons stand around a small '
         'brick test kiln and a wheel, a professor with a moustache holds up a row of slender pyramid-shaped cones, '
         'and shelves of glazed test tiles line the walls. Brick red, cream, brown wood and lamp gold.')

# ------------------------------------------------------------------ Thermal Protection Systems (Information)
B(key='HZ_HEAT_SHIELD_TILE_PLANT', kind='REG', name='Heat Shield Tile Plant', tech=TPS, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 2),
  gates=[('Bonus', 'BONUS_CARBON_FIBER'), ('PrereqOrBuildings', blist(ROCKET_LINE))],
  eff=[('YieldChanges', yields(0, 5)), ('CommerceChanges', commerce(0, 7))],
  props=[('EDUCATION', 4)], flav=[('SCIENCE', 5), ('PRODUCTION', 3)],
  summary='+5 production, +7 research, education 4; needs Carbon Fiber and a Jet Propulsion Laboratory or Rocket '
          'Fuel Refinery',
  pedia="A heat shield is made by hand, piece by piece. For the Space Shuttle, blocks of pure silica fibre were baked "
        "into a rigid foam that is mostly empty space, then cut by machine into tiles, each with its own shape and "
        "number for its own place on the orbiter's skin, some twenty-four thousand in all. The tiles were glazed with a "
        "black or white glassy coating, made waterproof, and bonded to felt pads glued to the aluminium below, and every one was inspected "
        "after each flight. The edges that met the worst heat were moulded from layers of carbon cloth, baked again "
        "and again until they turned to reinforced carbon-carbon, and given a coat of silicon carbide against the hot "
        "air.",
  strategy="Making heat shields for spacecraft adds production and research to a city with carbon fiber and a rocket "
           "laboratory or fuel refinery. The Arc Jet Complex makes every one of them stronger.",
  icon='A black ceramic tile with a white number painted on it, lying among many others like a mosaic. Black, white '
       'and steel grey.',
  splash=None)

B(key='HZ_ARC_JET_COMPLEX', kind='WW', name='Arc Jet Complex', tech=TPS, adv='ADVISOR_SCIENCE', sizes=(2, 0, 2, 3),
  gates=[('bPrereqPower', 1), ('iPrereqPopulation', 12), ('PrereqInCityBuildings', blist([TILE]))],
  eff=[('YieldChanges', yields(0, 10)), ('CommerceChanges', commerce(0, 20)), ('CommerceModifiers', commerce(0, 10)),
       ('GlobalBuildingExtraCommerces', gbec([(TILE, (0, 3))]))],
  gp=('UNIT_GREAT_ENGINEER', 3), props=[('EDUCATION', 12)], flav=[('SCIENCE', 7), ('PRODUCTION', 3)], nuke=False,
  summary='+10 production, +20 research, +10 percent research, every Heat Shield Tile Plant +3 research, Great '
          'Engineer points, education 12; needs power, pop 12 and a Heat Shield Tile Plant',
  pedia="At the Ames Research Center in California, where H. Julian Allen and Alfred Eggers had found in 1951 that a "
        "blunt body survives entry best, the space agency built a complex of arc jets. In each, an electric arc heats "
        "a stream of gas to many thousands of degrees, and it is blown through a nozzle onto a sample of heat shield "
        "for minutes at a time, as long as a real entry lasts. The largest, the Interaction Heating Facility, draws "
        "more than sixty megawatts. Ablative shields for capsules, tiles for reusable spaceplanes and the shields of "
        "planetary probes are tested in such jets before they fly, and failed samples are cut open to see how the "
        "heat went in. The complex was listed on the National Register of Historic Places in 2017.",
  strategy="The test stands where heat shields meet the fire of entry before they fly bring research, a research "
           "bonus and Great Engineers, and every Heat Shield Tile Plant you own improves. It needs power and a Heat "
           "Shield Tile Plant in the city.",
  icon='A test sample glowing white-hot in the blue-violet jet of a nozzle inside a steel test chamber. Violet, '
       'white and steel grey.',
  splash='Inside a dim test cell full of pipes and cables: a slim silver nozzle blasts a roaring jet of violet and '
         'blue plasma onto a small black disc that glows white at its centre, while engineers watch through a thick '
         'window beside banks of instruments. Violet plasma, white glow, steel grey and amber lamps.')

# review r11-rev-t3: moved from Thermal Protection Systems (Information, column 137 - before any space city) to
# Regolith Glass, the thread's latest technology (DECISIONS_R11 13, the Screen's rule)
B(key='HZ_HEAT_SHIELD_REFIT_BAY', kind='REG', name='Heat Shield Refit Bay', tech=REG, adv='ADVISOR_ECONOMY',
  cats=SPACE, sizes=(1, 1, 1, 1), space='R9 Transhuman ordinary: commerce 14 of 60, production 8 of 15, no percent '
  'modifier',
  gates=[],
  eff=[('YieldChanges', yields(0, 8)), ('CommerceChanges', commerce(10, 4))],
  props=[], flav=[('PRODUCTION', 5), ('GOLD', 3)],
  summary='space: +8 production, +10 gold, +4 research',
  pedia="A reusable spacecraft is only cheap if it can be turned round quickly. A space city that services shuttles "
        "between orbit, the Moon and the planets keeps a refit bay for their heat shields: a pressurised hangar where "
        "returning craft are inspected tile by tile with cameras and ultrasound, damaged pieces cut out, and new tiles, "
        "ablative patches and coatings fitted from the bay's own stores. Without air or rain to spoil them, shields "
        "can be stored ready-made, and craft that never land on Earth need only light ones for planets and aerobraking.",
  strategy="A hangar that renews the heat shields of passing spacecraft adds production, gold and a little research "
           "to a space city.",
  icon='A winged spacecraft resting in a bright open hangar in orbit, a robot arm fitting a black tile to its belly. '
       'White, black and Earth blue.',
  splash=None)

# ------------------------------------------------------------------ Regolith Glass (Nanotech) - space buildings
B(key='HZ_REGOLITH_GLASS_FIBER_MILL', kind='REG', name='Regolith Glass Fiber Mill', tech=REG, adv='ADVISOR_ECONOMY',
  cats=SPACE, sizes=(1, 1, 1, 1), space='R9 Nanotech ordinary: commerce 12 of 40, production 10 of 10, no percent '
  'modifier',
  gates=[],
  eff=[('YieldChanges', yields(0, 10)), ('CommerceChanges', commerce(12)),
       ('ExtraFreeBonuses', free_bonus([('BONUS_FIBERGLASS', 1)]))],
  props=[], flav=[('PRODUCTION', 6), ('GOLD', 3)],
  summary='space: +10 production, +12 gold, 1 Fiberglass',
  pedia="Lunar soil melts at about the temperature of basalt and can be drawn into fibre much like the rock wool of "
        "Earth. A regolith glass fibre mill melts imported moon dust in a solar or electric furnace and draws it "
        "through bushings into continuous filaments, then bundles them into cable, cloth and reinforcing rods. Bound "
        "with more melted regolith they give glass-glass composites for the beams, floors and pressure shells of new "
        "habitats; in the dry vacuum such fibre keeps a strength that moist air on Earth would slowly take away.",
  strategy="Drawing fibre from moon dust adds production, gold and a supply of fiberglass to a space city.",
  icon='Glowing strands of dark glass drawn down from a small furnace onto a spinning reel, the grey Moon behind. '
       'Charcoal grey, amber and black.',
  splash=None)

B(key='HZ_HABITAT_GLAZING_WORKS', kind='REG', name='Habitat Glazing Works', tech=REG, adv='ADVISOR_CULTURE',
  cats=SPACE, sizes=(1, 1, 1, 1), space='R9 Nanotech ordinary: commerce 8 of 40, production 4 of 10, happiness 3 of '
  '4, no percent modifier',
  gates=[],
  eff=[('YieldChanges', yields(0, 4)), ('CommerceChanges', commerce(0, 0, 8)), ('iHappiness', 3)],
  props=[], flav=[('CULTURE', 4), ('GROWTH', 3), ('PRODUCTION', 2)],
  summary='space: +3 happiness, +8 culture, +4 production',
  pedia="People who live in space want to see out. Gerard O'Neill gave his habitats great windows that let in "
        "sunlight reflected from outside mirrors. A habitat glazing works casts the thick panes for such windows, for "
        "viewing domes and for greenhouse roofs from glass melted out of lunar soil. Each pane is laminated, annealed "
        "for weeks and tested under pressure, and the outer layers are made to be replaced when micrometeoroids pit "
        "them. Every new window gives a district a view of Earth, Moon and stars.",
  strategy="Casting the windows and domes of a habitat makes a space city happier and adds culture and some "
           "production.",
  icon='A huge curved window in a space habitat wall, with the blue Earth and stars beyond and tiny figures looking '
       'out. Deep blue, white and black.',
  splash=None)

# ---------------------------------------------------------------- units: none (notes_RK.md section 2)
UNITS = []

# ---------------------------------------------------------------- re-home proposals (verdicts of tools\rehome_check_r11.py)
REHOME = [
    # review r11-rev-t3: BUILDING_HZ_JINGDEZHEN_KILNS withdrawn - DECISIONS_R11 10 (22 cost columns later; no live
    # wonder moves more than 9 columns later in round 11)
]

# ---------------------------------------------------------------- great people names (real, dead)
GP = [
    ('UNIT_SCIENTIST', 'Ehrenfried Walther von Tschirnhaus', 'German mathematician and natural philosopher, 1651-1708; burning-mirror and porcelain experiments at Dresden'),
    ('UNIT_SCIENTIST', 'Johann Friedrich Boettger', 'German alchemist, 1682-1719; first European hard-paste porcelain at Dresden (1708), Meissen'),
    ('UNIT_GREAT_ENGINEER', 'Bernard Perrot', 'Italian-born glassmaker at Orleans, about 1640-1709; casting of glass plates on a table'),
    ('UNIT_MERCHANT', 'Josiah Wedgwood', 'English potter and manufacturer, 1730-1795; Etruria works, the pyrometer (1782)'),
    ('UNIT_GREAT_ENGINEER', 'Pierre-Louis Guinand', 'Swiss optician and glassmaker, 1748-1824; stirring the melt for flawless optical glass'),
    ('UNIT_SCIENTIST', 'Otto Schott', 'German glass chemist, 1851-1935; the Jena glassworks (1884), borosilicate glass'),
    ('UNIT_GREAT_ENGINEER', 'Edward Orton Jr.', 'American ceramic engineer, 1863-1932; first department of ceramic engineering, Ohio State (1894); pyrometric cones'),
    ('UNIT_GREAT_ENGINEER', 'Games Slayter', 'American engineer, 1896-1964; glass wool and continuous glass fibre (1930s)'),
    ('UNIT_SCIENTIST', 'Felix Trombe', 'French chemist, 1906-1985; the solar furnaces of Mont-Louis and Odeillo'),
    ('UNIT_GREAT_ENGINEER', 'H. Julian Allen', 'American aeronautical engineer, 1910-1977; the blunt-body principle of re-entry'),
    ('UNIT_SCIENTIST', 'Harold Hopkins', 'English physicist, 1918-1994; the fibrescope (1954), the zoom lens and the rod-lens endoscope'),
    ('UNIT_SCIENTIST', 'Narinder Singh Kapany', 'Indian-American physicist, 1926-2020; image transmission through glass fibre bundles (1954)'),
]

HINTS = [
    "The School of Ceramic Engineering, the capstone of the Kiln, needs two Dragon Kilns and two Plate Glass "
    "Works in your empire, and it strengthens every kiln, glassworks and ceramics plant you own.",
    "Space cities can build a Heat Shield Refit Bay once Thermal Protection Systems is known, and a Regolith Glass "
    "Fiber Mill and a Habitat Glazing Works with Regolith Glass.",
]


def is_space(e):
    return e['cats'] != EARTH


# ====================================================================================== WRITE
def main():
    import emit_rk as X
    want = set(DRAFT_RK) | set(PLAN_RK)
    missing = sorted(want - set(TECHS)) + sorted(set(TECHS) - want)
    if missing:
        sys.exit('techs not matching the draft / plan: %s' % missing)
    entries, art = X.write_all(sys.modules[__name__])
    print('written: %d buildings, 0 units, %d text entries, %d art rows, %d re-homes, %d great-people names, %d hints'
          % (len(SPEC), len(entries), len(art) - 1, len(REHOME), len(GP), len(HINTS)))
    for e in SPEC:
        print('  %-3s %-36s %-30s %6d  %s' % (e['kind'], e['key'], e['tech'], cost(e), e['summary']))
    if USE_TRADITION and not TRADITION_ON:
        print('TRADITION PENDING: %s is not staged yet (batch NA) - the capstone block is left out; re-run after NA' % TRADITION)
    for t in ORDER:
        if t in PROVISIONAL:
            print('PROVISIONAL: %s (cost_col %d = median of the live %s technologies)' % (t, cost_col(t), tech_era(t)))


if __name__ == '__main__':
    sys.path.insert(0, HERE)
    sys.modules.setdefault('gen_rk', sys.modules[__name__])
    main()
