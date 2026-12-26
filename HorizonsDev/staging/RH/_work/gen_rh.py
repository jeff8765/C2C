# -*- coding: ascii -*-
"""Generator for Horizons batch RH (round 11 "Grandeur"): the thread "the Saddle" - horse peoples, herding, the
science of the herd and what replaced the horse.

    python gen_rh.py

ONE table (the data section below) holds every name, number and text of the batch. It writes:
  Modules\\Horizons\\Horizons_RH_CIV4BuildingInfos.xml       9 ordinary buildings, 4 World Wonders, 1 National Wonder
  Modules\\Horizons\\Horizons_RH_CIV4UnitInfos.xml           3 units (deep copies of live units + edit lists)
  Modules\\Horizons\\Horizons_RH_CIV4ArtDefines_Unit.xml     their art defines (live models, own buttons)
  XML\\GameText\\Modules\\Horizons\\Horizons_RH_CIV4GameText.xml   buildings, units + the four texts of the 7 technologies
  techs_RH.tsv, art_RH.tsv, rehome_RH.tsv, gp_names_RH.tsv, hints_RH.json, _work\\summary_RH.tsv (read by verify_rh.py)
Edit here and re-run; never hand-edit the generated files. notes_RH.md is written by hand.
Pattern: round-11 batch RR (gen_rr.py), itself after round 8's CL (buildings, texts) and MC (units).

Prices (ROUND11_GUIDE 4.2): every item is priced from its technology's cost_col in content\\r11\\TECH_PLAN_R11.tsv,
read at every run. A technology that the plan does not hold yet gets a PROVISIONAL cost_col = the middle cost_col of
the live technologies of its draft era, and one line "PROVISIONAL: <type>" is printed.
"""
import copy, io, json, os, re, statistics, sys
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
RH = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(RH))
MOD = os.path.dirname(HZ)
R11 = os.path.join(HZ, 'content', 'r11')
PLAN = os.path.join(R11, 'TECH_PLAN_R11.tsv')
DRAFT = os.path.join(R11, 'TECH_DRAFT_R11.tsv')
COLS = os.path.join(HZ, 'content', 'r7', 'cost_columns.tsv')
LEVELS = os.path.join(HZ, 'content', 'r8', 'cost_levels_r8.tsv')
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs_r11_installed.json'), encoding='utf-8'))
EARTH = ['MAPCATEGORY_EARTH']
SPACE = ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_SOLAR_SYSTEM']     # "orbital building" (ROUND3_GUIDE, ROUND9_GUIDE 2)
MOON_MARS = ['MAPCATEGORY_LUNAR', 'MAPCATEGORY_MARTIAN']         # named worlds (DECISIONS_R11 10, PH ruling)
MULT = {'REG': 'rule_REG', 'NW': 'rule_NW', 'WW': 'rule_WW'}

USE_TRADITION = True          # review r11-rev-t1: NA has staged PROMOTION_HZ_TRADITION_SADDLE

PN, CS, RA, VS, RN, LG, LR = (
    'TECH_HZ_PASTORAL_NOMADISM', 'TECH_HZ_CAMEL_SADDLES', 'TECH_HZ_RIDING_ACADEMIES', 'TECH_HZ_VETERINARY_SCHOOLS',
    'TECH_HZ_RANCHING', 'TECH_HZ_LIVESTOCK_GENOMICS', 'TECH_HZ_LEGGED_ROBOTS')
MY_TECHS = [PN, CS, RA, VS, RN, LG, LR]


# ====================================================================================== plan / draft / prices
def read_tsv(path):
    lines = io.open(path, encoding='utf-8').read().splitlines()
    head = lines[0].split('\t')
    return [dict(zip(head, ln.split('\t'))) for ln in lines[1:] if ln.strip()]


PLAN_ROWS = read_tsv(PLAN)
DRAFT_ROWS = read_tsv(DRAFT)
PLAN_R11 = [d for d in PLAN_ROWS if d.get('round') == '11']
PLAN_MINE = dict((d['type'], d) for d in PLAN_R11 if d['type'] in MY_TECHS)
DRAFT_RH = dict((d['type'], d) for d in DRAFT_ROWS if d.get('batch') == 'RH')
NAMES = {}
for d in DRAFT_ROWS:
    NAMES[d['type']] = d['name']
for d in PLAN_ROWS:
    NAMES[d['type']] = d['name']

ERA_REFS = {'PREHISTORIC': 'C2C_ERA_PREHISTORIC', 'ANCIENT': 'C2C_ERA_ANCIENT', 'CLASSICAL': 'C2C_ERA_CLASSICAL',
            'MEDIEVAL': 'C2C_ERA_MEDIEVAL', 'RENAISSANCE': 'C2C_ERA_RENAISSANCE', 'INDUSTRIAL': 'C2C_ERA_INDUSTRIAL',
            'ATOMIC': 'C2C_ERA_ATOMIC', 'INFORMATION': 'C2C_ERA_INFORMATION', 'NANOTECH': 'C2C_ERA_NANOTECH',
            'TRANSHUMAN': 'C2C_ERA_TRANSHUMAN', 'STELLAR': 'C2C_ERA_GALACTIC', 'GALACTIC': 'C2C_ERA_GALACTIC'}


def live_cost_cols():
    out = {}
    for ln in io.open(COLS, encoding='utf-8').read().splitlines()[1:]:
        p = ln.split('\t')
        if len(p) > 1 and p[1].strip():
            out[p[0]] = int(float(p[1]))
    for d in PLAN_ROWS:                       # rounds 7 / 8 (and 11) pack technologies
        if d.get('cost_col'):
            out[d['type']] = int(d['cost_col'])
    return out


LIVE_COLS = live_cost_cols()


def era_middle():
    by = {}
    for t, d in R['techs'].items():
        if d.get('enabled') and t in LIVE_COLS:
            by.setdefault(d['era'], []).append(LIVE_COLS[t])
    return dict((e, statistics.median_low(sorted(v))) for e, v in by.items())


ERA_MID = era_middle()
LEVEL = dict((ln.split('\t')[2], dict(zip(io.open(LEVELS, encoding='utf-8').readline().rstrip('\n').split('\t'),
                                           ln.split('\t'))))
             for ln in io.open(LEVELS, encoding='utf-8').read().splitlines()[1:])

PROVISIONAL = []
DROPPED = []


def tech_info(t):
    """(era key in refs form, cost_col, source) for one of my technologies"""
    if t in PLAN_MINE:
        d = PLAN_MINE[t]
        return ERA_REFS[d['era'].upper()], int(d['cost_col']), 'plan'
    era = ERA_REFS[DRAFT_RH[t]['era'].upper()]
    PROVISIONAL.append(t)
    if os.path.exists(os.path.join(R11, 'TECH_PLAN_R11.final')):
        DROPPED.append(t)          # the final plan does not hold it: dropped - move its content to a thread neighbour
    return era, ERA_MID[era], 'provisional'


TECH_INFO = dict((t, tech_info(t)) for t in MY_TECHS)


def cost_col(t):
    if t in TECH_INFO:
        return TECH_INFO[t][1]
    return LIVE_COLS[t]


def cost(e):
    """the house rule at the most advanced cost column of PrereqTech + TechTypes, x1 / x2 / x6 (rule_* columns)"""
    c = max([cost_col(e['tech'])] + [cost_col(t) for t in e.get('and_techs', [])])
    return int(LEVEL[str(c)][MULT[e['kind']]])


def unit_cost(tech):
    """the median unit cost of the cost column (nearest column that has units)"""
    c = cost_col(tech)
    for k in range(0, 30):
        for cc in (c - k, c + k):
            v = LEVEL.get(str(cc), {}).get('median_unit', '')
            if v:
                return int(float(v))
    raise SystemExit('no unit median near cost column %d' % c)


def tech_name(t):
    return NAMES.get(t) or R['techs'].get(t, {}).get('desc') or t


def leads_to(t):
    if t in PLAN_MINE:
        toks = [x.split(':')[0] for x in PLAN_MINE[t].get('required_by', '').split()]
    else:
        toks = re.findall(r'TECH_[A-Z0-9_]+', DRAFT_RH[t]['to'])
    return [SAY.get(tech_name(x), tech_name(x)) for x in toks]


SAY = {}     # Strategy texts carry no digits (R11-WORDS)


def strategy_text(t):
    # review r11-rev-t1: no "it leads to <technology>" (REVIEW_BRIEF 5)
    return TECHS[t][6] + '.'


# ------------------------------------------------------------------ XML value helpers (CL / RR pattern)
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
    return ('raw', [('Bonus', b) for b in items])


def gbec(pairs):
    return ('raw', [('BuildingExtraCommerce', [('BuildingType', b), ('CommerceChanges', commerce(*c))]) for b, c in pairs])


def amount(pairs):
    return ('raw', [('PrereqBuilding', [('BuildingType', b), ('iNumBuildingNeeded', n)]) for b, n in pairs])


def specialists(pairs):
    return ('raw', [('SpecialistCount', [('SpecialistType', s), ('iSpecialistCount', n)]) for s, n in pairs])


def heal(pairs):
    return ('raw', [('HealUnitCombatType', [('UnitCombatType', u), ('iHeal', n)]) for u, n in pairs])


def free_xp(pairs):
    return ('raw', [('UnitCombatFreeExperience', [('UnitCombatType', u), ('iExperience', n)]) for u, n in pairs])


def unit_prod(pairs):
    return ('raw', [('UnitProductionModifier', [('UnitType', u), ('iProductionModifier', n)]) for u, n in pairs])


def flavors(pairs):
    return ('raw', [('Flavor', [('FlavorType', 'FLAVOR_' + f), ('iFlavor', n)]) for f, n in pairs])


def props(pairs):
    return ('raw', [('PropertySource', [('PropertySourceType', 'PROPERTYSOURCE_CONSTANT'), ('PropertyType', 'PROPERTY_' + p),
                                        ('iAmountPerTurn', a)]) for p, a in pairs])


def culture_doubling(n):
    return [('CommerceChangeDoubleTimes', commerce(0, 0, 1000))] if n else []


# ====================================================================================== THE TABLE
# ---------------------------------------------------------------- technologies
# type: (advisor, flavors, effect, quote_source, pedia, quote, strategy, icon brief)
TECHS = {}
TECHS[PN] = (
    'ADVISOR_GROWTH', 'FLAVOR_GROWTH:4;FLAVOR_MILITARY:3;FLAVOR_CULTURE:2', '',
    'Herodotus, Histories IV.46, trans. A. D. Godley (Loeb Classical Library, 1920); read verbatim in the Perseus '
    'text (xmlchunk Perseus:text:1999.01.0126:book=4:chapter=46) by the reviewer; the first word capitalised',
    "Pastoral nomadism is a whole way of life built on moving herds: sheep, goats, cattle and horses grazed on summer "
    "and winter pastures, and their people followed them. Herders on the steppes north of the Black Sea had driven "
    "their animals with ox wagons since about 3300 BC, but riding changed everything. Mounted herders could manage far "
    "larger flocks, cross wider country and gather quickly for war. They lived on milk, cheese and meat, sheltered in "
    "felt tents and on wagons, and buried their chiefs under great mounds of earth and stone. The royal kurgan of Arzhan "
    "in Tuva, raised around 800 BC, held the bodies of many horses; the Scythians whom Herodotus "
    "described north of the Black Sea, the Saka of Central Asia and the people of the frozen tombs at Pazyryk in the "
    "Altai shared the same art of animals worked in gold, wood and felt. For two thousand years such horsemen traded "
    "with, raided and sometimes ruled the farming empires around them.",
    '"They have contrived that no one who attacks them can escape, and no one can catch them if they do not want to '
    'be found." - Herodotus',
    "Pastoral Nomadism brings the Felt Makers' Yard and the Arzhan Kurgan",
    'A round felt tent on a steppe with a saddled horse tethered beside it and a few sheep. Felt white, grass green and '
    'a wide pale sky.')
TECHS[CS] = (
    'ADVISOR_ECONOMY', 'FLAVOR_GOLD:5;FLAVOR_GROWTH:2;FLAVOR_MILITARY:2', 'iTradeRoutes:1',
    "The Qur'an, Surah al-Ghashiyah 88:17, trans. Marmaduke Pickthall, The Meaning of the Glorious Koran (1930); "
    "wording checked on corpus.quran.com (2026-11-28)",
    "A camel can carry a heavy load for days without water, but for most of antiquity it was a pack animal, led by "
    "people on foot or ridden from a seat behind the hump. What made it a mount for warriors was the North Arabian "
    "saddle, a wooden frame of two arches resting on pads in front of and behind the hump, with the rider sitting high "
    "above it. Historians date it to roughly 500 to 100 BC. Seated securely, a rider could fight with sword and spear, "
    "and the tribes of northern Arabia who bred the animals took control of the caravans that carried frankincense and "
    "myrrh from southern Arabia to the Mediterranean. Caravan cities such as Petra and Palmyra grew rich on the trade. "
    "In the following centuries the camel proved so much cheaper than the ox cart that, from Morocco to Afghanistan, "
    "wheeled transport almost disappeared, a change the historian Richard Bulliet described in The Camel and the Wheel "
    "(1975).",
    '"Will they not regard the camels, how they are created?" - The Qur\'an, 88:17',
    "Camel Saddles brings the Camel Saddler and the Great Colonnade of Palmyra, and each of your cities can keep one "
    "more trade route",
    'A wooden camel saddle frame of two arches over a folded blanket, seen against desert dunes. Pale wood, red wool and '
    'sand gold.')
TECHS[RA] = (
    'ADVISOR_CULTURE', 'FLAVOR_CULTURE:4;FLAVOR_MILITARY:3;FLAVOR_SCIENCE:1', '',
    'Xenophon, On Horsemanship XI.6, trans. E. C. Marchant, Xenophon: Scripta Minora (Loeb Classical Library, 1925); '
    'read verbatim in the archive.org scan (30081013113141) by the reviewer',
    "Riding in battle needs courage; riding as an art needs a school. In 1550 Federico Grisone of Naples published Gli "
    "ordini di cavalcare, the first printed manual of the new horsemanship, and riding academies in Naples and other "
    "Italian cities taught young nobles to collect a horse, turn it on its haunches and make it leap and rear on "
    "command. Grisone's pupils carried the art north. In Paris Antoine de Pluvinel opened his academy in 1594 and later "
    "taught the young Louis XIII; in Vienna a Spanish riding stable, named for the Spanish horses ridden there, is "
    "recorded in 1565. The academies also taught fencing, dancing and mathematics, and a young gentleman touring Europe "
    "was expected to spend months in one. Their masters looked back to Xenophon's treatise on horsemanship, written in "
    "the fourth century BC, and in the eighteenth century Francois Robichon de La Gueriniere's School of Horsemanship "
    "described the movements that classical dressage still rides.",
    '"For what a horse does under constraint, as Simon says, he does without understanding, and with no more grace '
    'than a dancer would show if he was whipped and goaded." - Xenophon',
    "Riding Academies brings the Riding Academy and the Winter Riding School",
    'A white horse rearing on its hind legs in the levade, a rider in a tricorn hat upright in the saddle. White, gold '
    'and deep red.')
TECHS[VS] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:4;FLAVOR_GROWTH:4', 'iHealth:1',
    'Louis Pasteur, lecture, University of Lille, 7 December 1854 ("Dans les champs de l\'observation le hasard ne '
    'favorise que les esprits prepares"); English and French as given by Wikiquote (checked 2026-11-28)',
    "For centuries the doctor of horses and cattle was a farrier or a herdsman who had learned by apprenticeship. In "
    "the eighteenth century cattle plague swept across Europe again and again, killing millions of animals, and "
    "governments turned to learning. Early in the century Giovanni Maria Lancisi, physician to the Pope, argued that it was "
    "better to kill all sick and suspect animals than to let the disease spread. In 1761 Claude Bourgelat, a lawyer who "
    "directed the riding academy of Lyon, founded in that city the first school in the world for the medicine of "
    "animals, and in 1765 a second at Alfort near Paris. Their pupils studied anatomy, the diseases of herds and the "
    "shoeing of horses, and schools followed across Europe, in London in 1791. A century later animals helped to prove "
    "germ theory: Robert Koch grew the anthrax bacillus in 1876, and in 1881 Louis Pasteur protected sheep against "
    "anthrax with a vaccine at Pouilly-le-Fort.",
    '"In the fields of observation chance favours only the prepared mind." - Louis Pasteur',
    "Veterinary Schools brings the Veterinary College and the Royal Veterinary School of Lyon, the capstone of the "
    "Saddle, and every city is a little healthier",
    'A horse skeleton drawn in an anatomy book, a lancet and a quill lying across the open page. Parchment cream, ink '
    'brown and red chalk.')
TECHS[RN] = (
    'ADVISOR_GROWTH', 'FLAVOR_GROWTH:5;FLAVOR_GOLD:4', '',
    'Theodore Roosevelt, Ranch Life and the Hunting-Trail (New York, 1888), chapter I; read verbatim in the 1888 '
    'edition at archive.org (ranchlifehunting00roos) by the reviewer; the sentence goes on after a semicolon',
    "Cattle came to the Americas with Columbus's second voyage in 1493, and on the open grasslands of New Spain and the "
    "Rio de la Plata they multiplied faster than anyone could count. Spanish estancias raised them for hides and "
    "tallow, and the mounted herders who worked them, vaqueros in Mexico and gauchos on the Pampas, made the lasso, the "
    "round-up and the branding iron their tools. After the American Civil War, Texas held millions of longhorns worth "
    "little at home and much in the North, and from 1866 to the mid-1880s cowboys drove herds of a few thousand head "
    "north for months to the railheads of Kansas, from where they went by train to the stockyards of Chicago. Barbed "
    "wire, patented by Joseph Glidden in 1874, fenced the open range, and refrigerated railway cars and ships soon "
    "carried beef rather than live animals to distant cities. Ranching turned grass that no plough had broken into "
    "meat for the industrial world.",
    '"Ranching is an occupation like those of vigorous, primitive pastoral peoples, having little in common with the '
    'humdrum, workaday business world of the nineteenth century." - Theodore Roosevelt',
    "Ranching brings the Estancia, the Union Stock Yards and the Cattle Drive Outfit",
    'A cowboy on horseback swinging a lasso over a running longhorn steer. Leather brown, dust ochre and sky blue.')
TECHS[LG] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:5;FLAVOR_GROWTH:5', '',
    'Charles Darwin, On the Origin of Species (London, 1859), chapter I, "Variation under Domestication", p. 30; '
    'read verbatim in the Wikisource facsimile of the first edition by the reviewer',
    "For two centuries breeders chose animals by their pedigree and by the performance of their offspring, a slow "
    "method: a dairy bull's worth was known only when his daughters had been milked, when he was already five or six "
    "years old. In 2001 Theo Meuwissen, Ben Hayes and Mike Goddard showed how thousands of genetic markers spread across "
    "the genome could predict an animal's breeding value from a sample taken at birth. The genome of the cow, read from "
    "a Hereford named L1 Dominette, was published in 2009, and in the same year the national evaluations of dairy "
    "bulls in the United States began to use genomic predictions. Breeders could now choose young bulls with "
    "confidence, and the time between generations of dairy sires fell by about half. The same tools help to keep rare "
    "breeds alive: gene banks freeze semen and embryos of herds that might otherwise vanish, under a Global Plan of "
    "Action for Animal Genetic Resources adopted in 2007.",
    '"The key is man\'s power of accumulative selection: nature gives successive variations; man adds them up in '
    'certain directions useful to him." - Charles Darwin',
    "Livestock Genomics brings the Genomic Breeding Centre, which keeps herding cities healthy and teaches them",
    'A double helix rising from the outline of a cow, small coloured markers along the strands. Pasture green, white and '
    'laboratory blue.')
TECHS[LR] = (
    'ADVISOR_ECONOMY', 'FLAVOR_PRODUCTION:5;FLAVOR_SCIENCE:4;FLAVOR_MILITARY:2', '',
    'William Shakespeare, The Tragedy of King Richard the Third, Act V, scene 4; wording as printed in Wikiquote '
    '"Richard III (play)"',
    "On level ground the wheel is hard to beat, but much of the Earth's land cannot be crossed on wheels, and animals "
    "cross it on legs. In 1878 Eadweard Muybridge's photographs of a galloping horse first showed how legs really move. "
    "Walking machines followed slowly: the walking truck that General Electric built for the United States Army in the "
    "1960s needed a driver working all four legs by hand. In the 1980s Marc Raibert's Leg Laboratory built robots "
    "that hopped and ran and kept their balance by constant small corrections, as animals do. From 2005 a four-legged "
    "robot called BigDog carried loads over rocks, mud and snow, and from 2012 the larger Legged Squad Support System, "
    "a robot mule, followed soldiers carrying their heavy gear; the army set it aside in 2015 because it was too loud. "
    "Teams of legged robots explored tunnels and caves in a subterranean challenge from 2018 to 2021, and walking and "
    "hopping robots have been tried out for the low gravity of the Moon and Mars.",
    '"A horse! A horse! My kingdom for a horse!" - William Shakespeare',
    "Legged Robots brings the Gait Laboratory, the Robot Mule and the Lava-Tube Walker, and for space cities the Hull "
    "Walker Bay and the Regolith Hauler Depot",
    'A four-legged walking robot carrying packs on its back, stepping over rocks. Graphite grey, safety orange and '
    'pale dust.')

# ---------------------------------------------------------------- buildings
# key = Type without BUILDING_; kind REG / NW / WW; sizes = iCostSize/Count/Materials/Complexity modifiers
SPEC = []


def B(**k):
    k.setdefault('cats', EARTH)
    SPEC.append(k)


MOUNTED = 'UNITCOMBAT_MOUNTED'
CAMEL_UNITS = ['UNIT_CAMEL_RIDER', 'UNIT_HZ_DROMEDARIUS', 'UNIT_CAMEL_ARCHER', 'UNIT_CAMEL_KNIGHT', 'UNIT_CAMEL_CUIRASSIER',
               'UNIT_CAMEL_GUNNER', 'UNIT_CAMEL_CAVALRY', 'UNIT_CAMEL_TRENCH_CAVALRY', 'UNIT_WORKCAMEL']

# ------------------------------------------------------------------ Pastoral Nomadism (Ancient)
B(key='HZ_FELT_MAKERS_YARD', kind='REG', name="Felt Makers' Yard", tech=PN, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 1),
  gates=[('PrereqBonuses', bonuses(['BONUS_WOOL', 'BONUS_SHEEP']))],
  eff=[('YieldChanges', yields(0, 1)), ('CommerceChanges', commerce(0, 0, 1)), ('iHealth', 1)],
  props=[], flav=[('GROWTH', 2), ('PRODUCTION', 2), ('CULTURE', 1)],
  summary='+1 production, +1 culture, +1 health; needs Wool or Sheep',
  pedia="Felt is the oldest of fabrics: wool wetted with hot water, laid out in layers, rolled up in a mat and rolled "
        "again under the feet or behind a horse until the fibres lock together. The herding peoples of the steppe made "
        "everything of it, the walls and roofs of their round tents, saddle cloths, boots, hats, rugs and the hangings "
        "of their tombs. In the frozen burials of Pazyryk in the Altai, of the fourth and third centuries BC, "
        "archaeologists found felt wall hangings with riders and fantastic beasts, felt swans that once decorated a "
        "funeral wagon, and saddle covers cut and sewn in bright colours. A felt makers' yard needed only wool, water, "
        "reed mats and many hands, and a family's felts were rolled up and loaded with the tent when the camp moved on.",
  strategy="Wool pressed into felt gives a little production, culture and health. One is needed for the Arzhan Kurgan "
           "in its city, and it never grows obsolete.",
  icon='A rolled bundle of felt and a reed mat beside a stack of coloured felt squares. Cream felt, red and blue dyes.',
  splash=None)

B(key='HZ_ARZHAN_KURGAN', kind='WW', name='Arzhan Kurgan', tech=PN, adv='ADVISOR_CULTURE',
  sizes=(2, 0, 1, 2),
  gates=[('iPrereqPopulation', 5), ('Bonus', 'BONUS_HORSE'),
         ('PrereqInCityBuildings', blist(['BUILDING_HZ_FELT_MAKERS_YARD']))],
  eff=[('CommerceChanges', commerce(3, 0, 9))] + culture_doubling(1) +
      [('iHappiness', 2), ('UnitCombatFreeExperiences', free_xp([(MOUNTED, 3)]))],
  gp=('UNIT_GREAT_GENERAL', 3), props=[('TOURISM', 3)], flav=[('CULTURE', 5), ('MILITARY', 3)],
  nuke=True,
  summary='+3 gold, +9 culture (doubles), +2 happy, new mounted units +3 experience, Great General points, tourism 3; '
          "needs pop 5, Horse and a Felt Makers' Yard",
  pedia="Arzhan 1, in the valley of the Uyuk in Tuva in southern Siberia, is one of the oldest royal burial mounds of "
        "the Scythian world. Excavated by Mikhail Gryaznov in the 1970s, it was a low mound of stones more than a hundred metres across, "
        "built over a great wheel of timber chambers. A chief and a woman lay in the centre, with many attendants "
        "around them, and the bodies of many horses, with their bridles, had been laid in the chambers, some "
        "perhaps sent as gifts by the clans who came to the funeral. Dated to around 800 BC, its bronze ornaments of "
        "rolled-up panthers show the animal art of the steppe already formed. A second mound nearby, Arzhan 2, "
        "excavated in the early 2000s, held a royal couple dressed in thousands of gold ornaments.",
  strategy="The funeral mound of a steppe king brings lasting culture, happiness and Great Generals, and the mounted "
           "units of its city start with experience. It needs Horse and a Felt Makers' Yard.",
  icon='A wide low mound of grey stones on a green steppe with a ring of horse skulls and a gold panther ornament in '
       'front. Stone grey, grass green and gold.',
  splash='A broad valley in Tuva about 800 BC: herders on horseback ride in a great circle round a low mound of stones '
         'being raised over a wheel of larch-log chambers, smoke rising from fires and felt tents pitched beyond, '
         'mountains blue in the distance. Larch brown, stone grey, gold and steppe green.')

# ------------------------------------------------------------------ Camel Saddles (Ancient)
B(key='HZ_CAMEL_SADDLER', kind='REG', name='Camel Saddler', tech=CS, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1),
  gates=[('Bonus', 'BONUS_CAMEL')],
  eff=[('CommerceChanges', commerce(2)), ('iTradeRoutes', 1),
       ('UnitProductionModifiers', unit_prod([(u, 15) for u in CAMEL_UNITS]))],
  props=[], flav=[('GOLD', 4), ('MILITARY', 1)],
  summary='+2 gold, +1 trade route, camel units built 15 percent faster; needs Camel',
  pedia="The North Arabian saddle, the shadad, is a frame of two wooden arches joined by bars, set on cushions in front "
        "of and behind the hump so that the load rests on the ribs and not on the hump itself. The rider sits on top, "
        "high enough to strike down with a sword or a long spear, and baggage hangs evenly on both sides. Saddlers made "
        "the arches from bent wood, stitched the leather pads and girths, and wove the bags, tassels and coloured "
        "blankets that still mark a camel of standing. In North Africa a smaller saddle in front of the hump let the "
        "rider steer with his feet on the animal's neck. With good saddles, camel caravans could carry incense, spices "
        "and later salt and gold across deserts that no cart could cross.",
  strategy="Saddlers who equip camel caravans bring gold and one more trade route, and they build camel units faster. "
           "One is needed for the Great Colonnade of Palmyra.",
  icon='A camel in profile wearing a high wooden two-arched saddle hung with striped bags. Sand gold, wood brown and red '
       'wool.',
  splash=None)

B(key='HZ_GREAT_COLONNADE_OF_PALMYRA', kind='WW', name='Great Colonnade of Palmyra', tech=CS, adv='ADVISOR_ECONOMY',
  sizes=(2, 0, 1, 2),
  gates=[('iPrereqPopulation', 6), ('PrereqInCityBuildings', blist(['BUILDING_HZ_CAMEL_SADDLER']))],
  eff=[('iTradeRoutes', 2), ('CommerceChanges', commerce(5, 0, 4))] + culture_doubling(1) + [('iHappiness', 1)],
  gp=('UNIT_MERCHANT', 3), props=[('TOURISM', 4)], flav=[('GOLD', 6), ('CULTURE', 3)],
  nuke=True,
  summary='+2 trade routes, +5 gold, +4 culture (doubles), +1 happy, Great Merchant points, tourism 4; needs pop 6 '
          'and a Camel Saddler',
  pedia="Palmyra, an oasis in the Syrian desert between the Roman Empire and Parthia, lived from the caravans that its "
        "merchants led to the Euphrates and on to the Persian Gulf. Its wealth paid for the Temple of Bel, dedicated in "
        "AD 32, and for the Great Colonnade, a street of more than a kilometre lined with tall columns, built in "
        "stages in the second and third centuries AD. Brackets on the columns carried statues of the citizens who had "
        "led caravans or paid for public works, with inscriptions in Greek and Palmyrene. In AD 272 the emperor "
        "Aurelian took the city from its queen Zenobia. The ruins were listed as a World Heritage Site in 1980; the "
        "Temple of Bel was blown up in 2015, and the colonnade was damaged, though large parts of it still stand.",
  strategy="The street of the caravan city brings trade routes, gold, lasting culture and Great Merchants. It needs a "
           "Camel Saddler in the city.",
  icon='A long row of tall stone columns with statue brackets, a triumphal arch at the end and a camel in front. Honey '
       'stone, desert gold and sky blue.',
  splash='Palmyra in the second century AD at sunset: a camel caravan loaded with bales walks down a long street of '
         'golden columns whose brackets carry bronze statues, merchants in robes greeting it, the Temple of Bel '
         'rising on the right and the desert beyond. Honey gold, rose sky and deep shadow.')

# ------------------------------------------------------------------ Riding Academies (Renaissance)
B(key='HZ_RIDING_ACADEMY', kind='REG', name='Riding Academy', tech=RA, adv='ADVISOR_CULTURE',
  sizes=(1, 1, 1, 2),
  gates=[('Bonus', 'BONUS_HORSE'),
         ('PrereqOrBuildings', blist(['BUILDING_STABLE', 'BUILDING_KNIGHTS_STABLE', 'BUILDING_MODERN_STABLE']))],
  eff=[('CommerceChanges', commerce(1, 0, 2)), ('UnitCombatFreeExperiences', free_xp([(MOUNTED, 3)]))],
  props=[('EDUCATION', 2)], flav=[('CULTURE', 3), ('MILITARY', 3)],
  summary='+1 gold, +2 culture, new mounted units +3 experience, education 2; needs Horse and a Stable, '
          "Knight's Stable or Modern Stable",
  pedia="A riding academy of the sixteenth to eighteenth centuries was a covered hall or an enclosed yard with sand "
        "underfoot, a gallery for spectators and stables for the school horses. Its master taught the airs of the "
        "high school, the pirouette, the passage, the leaps above the ground, on horses trained over years, and his "
        "pupils learned to sit straight, to keep their hands still and to ask rather than force. Pillars set in the "
        "ground, an invention credited to Pluvinel, held a horse while it learned to collect itself. The academy was "
        "also a school of manners: young nobles studied fencing, dancing, drawing and the mathematics of fortification "
        "there, and the riding hall was the place where a prince showed himself to his court.",
  strategy="Horses schooled in the high art make better cavalry and add culture and a little gold. Two of them are "
           "needed for the Royal Veterinary School of Lyon, and one for the Winter Riding School.",
  icon='A sanded riding hall with two wooden pillars in the centre and a horse in a collected trot. Sand, white '
       'plaster and dark oak.',
  splash=None)

B(key='HZ_WINTER_RIDING_SCHOOL', kind='WW', name='Winter Riding School', tech=RA, adv='ADVISOR_CULTURE',
  sizes=(2, 0, 1, 3),
  gates=[('iPrereqPopulation', 10), ('PrereqInCityBuildings', blist(['BUILDING_HZ_RIDING_ACADEMY']))],
  eff=[('CommerceChanges', commerce(3, 0, 6))] + culture_doubling(1) +
      [('iHappiness', 2), ('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_RIDING_ACADEMY', (0, 0, 1))]))],
  gp=('UNIT_ARTIST', 2), props=[('TOURISM', 6)], flav=[('CULTURE', 6), ('GOLD', 2)],
  nuke=True,
  summary='+3 gold, +6 culture (doubles), +2 happy, every Riding Academy +1 culture, Great Artist points, tourism 6; '
          'needs pop 10 and a Riding Academy',
  pedia="The Winter Riding School in the Hofburg of Vienna was built from 1729 to 1735 for the emperor Charles VI to "
        "plans by Joseph Emanuel Fischer von Erlach. It is a long white hall, 18 metres wide, lit by tall "
        "windows and ringed by a gallery on forty-six columns, with a portrait of the emperor on horseback facing the "
        "entrance, which riders still salute. The Spanish Riding School, recorded in Vienna since 1565, has performed "
        "there ever since, on Lipizzaner horses bred from the stud that Archduke Charles founded at Lipica in 1580. "
        "The hall also served the court for festivals and tournaments on horseback, and in 1848 the first elected "
        "Austrian parliament met in it.",
  strategy="The most beautiful riding hall in the world brings gold, lasting culture, happiness and Great Artists, and "
           "makes every Riding Academy of yours more admired. It needs a Riding Academy in the city.",
  icon='A white baroque hall with a gallery of columns and chandeliers, a white horse in a levade on the sand. White, '
       'gold and cream.',
  splash='The Winter Riding School of Vienna in the eighteenth century: white horses with gold-trimmed saddle cloths '
         'perform in a long white hall under crystal chandeliers, riders in brown coats and bicorne hats, while '
         'courtiers watch from a columned gallery and an equestrian portrait hangs at the end. White, gold, brown '
         'and candlelight.')

# ------------------------------------------------------------------ Veterinary Schools (Renaissance)
B(key='HZ_VETERINARY_COLLEGE', kind='REG', name='Veterinary College', tech=VS, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 2),
  gates=[('PrereqOrBuildings', blist(['BUILDING_ANCIENT_VETERINARIAN', 'BUILDING_VETERINARIAN']))],
  eff=[('iHealth', 1), ('CommerceChanges', commerce(0, 2)),
       ('HealUnitCombatTypes', heal([('UNITCOMBAT_HEALS_AS_ANIMALS', 10)]))],
  props=[('DISEASE', -3), ('EDUCATION', 2)], flav=[('SCIENCE', 3), ('GROWTH', 3)],
  summary='+1 health, +2 research, animal and mounted units heal 10 more here, disease -3, education 2; needs an Ancient '
          'Veterinarian or a Veterinarian',
  pedia="The first veterinary schools were built round a stable, a forge and a dissecting room. Students, often the "
        "sons of farriers and farmers sent by their provinces, learned the anatomy of the horse, the ox and the sheep, "
        "the remedies of the pharmacy garden and the art of shoeing, and they treated the animals that owners brought "
        "to the school's hospital. They were also sent to fight outbreaks of cattle plague and glanders, and their "
        "reports taught governments that sick herds should be isolated and the dead buried deep. Armies needed them "
        "too, for a cavalry regiment lost more horses to disease and lameness than to the enemy. By the nineteenth "
        "century most European countries had at least one such college.",
  strategy="A school of animal medicine makes the city healthier, adds research and heals mounted and animal units. Two "
           "of them are needed for the Royal Veterinary School of Lyon.",
  icon='A stone college front with a horse being led through its arched gate and a caduceus over the door. Stone '
       'cream, slate blue and brown.',
  splash=None)

B(key='HZ_CAPSTONE_SADDLE', kind='NW', name='Royal Veterinary School of Lyon', tech=VS, adv='ADVISOR_SCIENCE',
  capstone='SADDLE', sizes=(1, 0, 0, 2),
  gates=[('PrereqAmountBuildings', amount([('BUILDING_HZ_RIDING_ACADEMY', 2), ('BUILDING_HZ_VETERINARY_COLLEGE', 2)])),
         ('bForceNoPrereqScaling', 1)],
  # review r11-rev-t1: trimmed to the capstone rule exactly - 37.4 -> 7.1 against 1.5 x 1160 x 4.07 / 1000 = 7.1
  # integration r11 (DECISIONS_R11 23): investment = own 1160 + 2 x 580 + 2 x 580 = 3480; target 1.5 x 3480 x 4.07 /
  # 1000 = 21.2; Veterinary College +1 -> +3 research, education 1 -> 12: value 21.1
  eff=[('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_VETERINARY_COLLEGE', (0, 3))])),
       ('HealUnitCombatTypes', heal([('UNITCOMBAT_HEALS_AS_ANIMALS', 20)]))],
  props=[('EDUCATION', 12), ('DISEASE', -5)], flav=[('SCIENCE', 5), ('GROWTH', 3), ('MILITARY', 2)],
  nuke=False,
  summary='capstone: every Veterinary College +3 research; animal units heal 20 more here, education 12, disease -5, '
          'Tradition of the Saddle for units trained here; needs 2 Riding Academies and 2 Veterinary Colleges',
  pedia="Claude Bourgelat, who directed the riding academy of Lyon and had written on the anatomy of the horse, "
        "obtained a decree of the king's council on 4 August 1761 allowing him to open a school for the treatment of "
        "the diseases of cattle and horses in the city. It opened early in 1762 in an old inn, the logis de "
        "l'Abondance, in the suburb of La Guillotiere, and its students were soon sent out against outbreaks of "
        "cattle plague in the countryside. In 1764 the king made it a royal school. Bourgelat went on to found the school at Alfort near "
        "Paris in 1765, and graduates of the two schools founded or taught in many of the colleges that followed "
        "across Europe. The school at Lyon, the first of its kind in the world, still trains veterinarians.",
  strategy="The first veterinary school in the world crowns the Saddle: every Veterinary College of yours earns "
           "research, and units trained here carry the Tradition of the Saddle. A National Wonder that never "
           "grows obsolete.",
  icon='A royal fleur-de-lis shield over a horseshoe and a crossed lancet and quill. Royal blue, gold and steel.',
  splash='A courtyard in Lyon in the 1760s: students in long coats gather round a horse held by a groom while their '
         'master in a powdered wig points to its foreleg, an old coaching inn with wooden galleries behind them and '
         'the Rhone light beyond. Cream stone, blue coats, brown horse and morning gold.')

# ------------------------------------------------------------------ Ranching (Industrial)
B(key='HZ_ESTANCIA', kind='REG', name='Estancia', tech=RN, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 1),
  gates=[('Bonus', 'BONUS_COW')],
  # review r11-rev-t1: +2 food was a food gift (THREAD_NOTES_R11 9) -> +1 production, +3 gold
  eff=[('YieldChanges', yields(0, 1)), ('CommerceChanges', commerce(3))],
  props=[], flav=[('GROWTH', 4), ('GOLD', 3)],
  summary='+1 production, +3 gold; needs Cow',
  pedia="An estancia was a cattle ranch of Spanish America: a main house, corrals of posts and hide thongs, a well, a "
        "chapel and huts for the herders, set in pasture that might stretch to the horizon without a fence. Its "
        "cattle ran half wild and were gathered once or twice a year in a rodeo, the round-up, to be counted, branded "
        "and culled. For three centuries most of them were killed for their hides and tallow, which ships carried to "
        "Europe; from the late eighteenth century salting plants on the Rio de la Plata also turned their beef into "
        "dried meat. The vaquero's high-horned saddle, rawhide rope and spurs passed from the estancias of Mexico to "
        "the cowboys of Texas and California.",
  strategy="A cattle ranch on the open range adds gold and a little production. One is needed for the Union Stock Yards, and the "
           "Cattle Drive Outfit needs Cow as well.",
  icon='A low white ranch house with a tiled roof behind a wooden corral, cattle in front. White, terracotta and '
       'grass gold.',
  splash=None)

B(key='HZ_UNION_STOCK_YARDS', kind='WW', name='Union Stock Yards', tech=RN, adv='ADVISOR_GROWTH',
  sizes=(2, 0, 2, 2),
  gates=[('iPrereqPopulation', 14),
         ('PrereqOrBuildings', blist(['BUILDING_HZ_ESTANCIA', 'BUILDING_MEAT_PACKING_PLANT']))],
  eff=[('YieldChanges', yields(0, 8)), ('CommerceChanges', commerce(10)),   # review: no food (was +4 food, +6 prod, +8 gold)
       ('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_ESTANCIA', (2,))]))],
  gp=('UNIT_MERCHANT', 3), props=[('WATER_POLLUTION', 3)], flav=[('GROWTH', 5), ('GOLD', 5), ('PRODUCTION', 2)],
  nuke=True,
  summary='+8 production, +10 gold, every Estancia +2 gold, Great Merchant points, water pollution 3; needs '
          'pop 14 and an Estancia or a Meat Packing Plant',
  pedia="The Union Stock Yards opened on Christmas Day 1865 on former swampland south of Chicago, built by the Union "
        "Stock Yard and Transit Company, a venture of nine railroad companies, so that cattle, hogs and sheep from "
        "every line could be unloaded, fed, sold and slaughtered in one place. Within a few decades its pens, alleys, "
        "hotels, banks and the packing houses beside it covered hundreds of acres, and by 1890 some nine million "
        "animals a year passed through its gates. Refrigerated railway cars sent its dressed meat to the cities "
        "of the east, and the hard work in its packing houses was described by Upton Sinclair in The Jungle in 1906. "
        "The yards closed in 1971; their limestone gate still stands.",
  strategy="The meat market of a continent brings production, gold and Great Merchants, and every Estancia of "
           "yours earns more. It needs an Estancia or a Meat Packing Plant in the city.",
  icon='A limestone gateway with a carved steer head above its arch, cattle pens and chimneys behind. Grey stone, '
       'brick red and smoke.',
  splash='Chicago about 1900: an endless grid of wooden cattle pens filled with steers and hogs stretches toward smoking '
         'brick packing houses, mounted drovers move herds along the alleys, and trains of stock cars wait at the '
         'edge under a hazy sky. Weathered wood, brick red, coal smoke and pale sun.')

# ------------------------------------------------------------------ Livestock Genomics (Information)
B(key='HZ_GENOMIC_BREEDING_CENTRE', kind='REG', name='Genomic Breeding Centre', tech=LG, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 3),
  gates=[('bPrereqPower', 1), ('PrereqBonuses', bonuses(['BONUS_COW', 'BONUS_SHEEP', 'BONUS_PIG']))],
  eff=[('iHealth', 1), ('CommerceChanges', commerce(0, 4)),     # review: +3 food (a food gift) -> +1 health
       ('SpecialistCounts', specialists([('SPECIALIST_SCIENTIST', 1)]))],
  props=[], flav=[('GROWTH', 4), ('SCIENCE', 4)],
  summary='+1 health, +4 research, 1 Scientist slot; needs power and Cow, Sheep or Pig',
  pedia="A genomic breeding centre joins a farm to a laboratory. Calves, lambs and piglets are sampled soon after "
        "birth, a few hairs or a scrap of ear tissue, and their DNA is read at tens of thousands of points on a chip. "
        "Computers compare the pattern with that of a reference herd whose milk, growth, fertility and health have "
        "been recorded for years, and give each young animal a predicted breeding value long before it has offspring "
        "of its own. The best are kept for breeding, their semen and embryos frozen in liquid nitrogen and sent "
        "around the world. Such centres also watch for inbreeding and for inherited defects, and they keep frozen "
        "samples of rare breeds.",
  strategy="Breeding herds from their DNA adds health and research and gives work to a scientist. It needs power and Cow, "
           "Sheep or Pig.",
  icon='A cow and a calf in front of a glass laboratory building with a steaming nitrogen flask on the step. Green, '
       'white and blue.',
  splash=None)

# ------------------------------------------------------------------ Legged Robots (Nanotech)
B(key='HZ_GAIT_LABORATORY', kind='REG', name='Gait Laboratory', tech=LR, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 3),
  gates=[('bPrereqPower', 1), ('PrereqOrBuildings', blist(['BUILDING_ROBOTICS_LAB', 'BUILDING_LABORATORY']))],
  eff=[('YieldChanges', yields(0, 4)), ('CommerceChanges', commerce(0, 6)),
       ('SpecialistCounts', specialists([('SPECIALIST_ENGINEER', 1)]))],
  props=[('EDUCATION', 4)], flav=[('SCIENCE', 5), ('PRODUCTION', 4)],
  summary='+4 production, +6 research, 1 Engineer slot, education 4; needs power and a Robotics Lab or Laboratory',
  pedia="A gait laboratory studies how legs move and builds machines that use them. Its floor carries force plates "
        "that measure every footfall, its walls cameras that track markers on a running dog, a horse or a person, and "
        "its yard a course of steps, gravel, ice and loose sand where four-legged and two-legged robots are pushed, "
        "tripped and sent on again. The work began with Muybridge's photographs of horses and with the hopping "
        "machines of the 1980s, and it now joins animal biology, control theory and machine learning: a robot learns "
        "in simulation to recover from a slip, and the gait is then tried on the real machine. The results serve "
        "prosthetic limbs and rehabilitation as much as robots.",
  strategy="Engineers who teach machines to walk add production, research and a place for an engineer. The Robot Mule "
           "is trained in cities that have one or a Robotics Lab.",
  icon='A four-legged robot walking on a treadmill between two tall camera poles, footprints shown as glowing pads. '
       'Graphite, orange and white.',
  splash=None)

B(key='HZ_HULL_WALKER_BAY', kind='REG', name='Hull Walker Bay', tech=LR, adv='ADVISOR_ECONOMY',
  cats=SPACE, sizes=(1, 1, 1, 1),
  gates=[('PrereqOrBuildings', blist(['BUILDING_CISLUNAR_DOCKING_BAY', 'BUILDING_DEEP_SPACE_DOCKING_BAY']))],
  eff=[('YieldChanges', yields(0, 6)), ('iMaintenanceModifier', -5),
       ('HealUnitCombatTypes', heal([('UNITCOMBAT_HEALS_AS_MECHANICAL', 10)]))],
  props=[], flav=[('PRODUCTION', 5), ('GOLD', 2)],
  summary='space: +6 production, -5 percent maintenance, mechanical units heal 10 more here; needs a Cislunar or Deep '
          'Space Docking Bay',
  pedia="A hull walker bay houses small limbed robots that walk over the outside of a station, gripping handrails "
        "and fixtures with their feet, to inspect welds, swap panels and clear the scars that micrometeoroids leave. "
        "Engineers at the Jet Propulsion Laboratory built such limbed robots from the late 1990s with exactly this "
        "work in mind. Every hour a walker spends outside is an hour a crew member does not spend in a spacesuit, and "
        "a habitat inspected all over every day keeps its machinery running longer.",
  strategy="Walking inspection robots add production to a space city, lower its upkeep and repair its machines. It "
           "needs a Cislunar or Deep Space Docking Bay.",
  icon='A six-legged spidery robot clinging to the curved white hull of a station, the Earth below. White, steel and '
       'blue.',
  splash=None)

B(key='HZ_REGOLITH_HAULER_DEPOT', kind='REG', name='Regolith Hauler Depot', tech=LR, adv='ADVISOR_ECONOMY',
  cats=MOON_MARS, sizes=(1, 1, 1, 1),
  gates=[],
  eff=[('YieldChanges', yields(0, 8)), ('CommerceChanges', commerce(0, 4))],
  props=[], flav=[('PRODUCTION', 5), ('SCIENCE', 2)],
  summary='Moon and Mars: +8 production, +4 research',
  pedia="A regolith hauler depot keeps the pack robots of a lunar or Martian settlement: four-legged walkers that carry "
        "bags of soil, ice, tools and spare parts across crater rims, boulder fields and the collapsed skylights of "
        "lava tubes where no rover can drive. Legged robots built for low gravity have been tested on Earth by "
        "hopping and walking in reduced-gravity rigs and on volcanic ground that resembles the Moon. In the depot "
        "they are charged, their joints are cleaned of abrasive dust, and they are sent out again in teams.",
  strategy="Walking pack robots add production and some research to a city on the Moon or Mars.",
  icon='A four-legged pack robot with two sacks on its back walking down a grey crater slope. Lunar grey, orange and '
       'black.',
  splash=None)

# ---------------------------------------------------------------- re-home proposals: none (notes_RH.md section 2)
REHOME = []

# ---------------------------------------------------------------- great people names (real, dead, not in the game)
GP = [
    ('UNIT_ARTIST', 'Federico Grisone', 'Neapolitan riding master, 16th century; Gli ordini di cavalcare (1550)'),
    ('UNIT_ARTIST', 'Antoine de Pluvinel', 'French riding master, 1555-1620; academy in Paris (1594), taught Louis XIII'),
    ('UNIT_ARTIST', 'Francois Robichon de La Gueriniere', 'French riding master, 1688-1751; Ecole de cavalerie'),
    ('UNIT_SCIENTIST', 'Giovanni Maria Lancisi', 'Italian physician, 1654-1720; argued for killing sick and suspect cattle to stop the cattle plague'),
    ('UNIT_SCIENTIST', 'Claude Bourgelat', 'French veterinarian, 1712-1779; founded the veterinary schools of Lyon (1761) and Alfort (1765)'),
    ('UNIT_SCIENTIST', 'William Youatt', 'English veterinary writer, 1776-1847; The Horse (1831), Cattle (1834), Sheep (1837)'),
    ('UNIT_MERCHANT', 'Charles Goodnight', 'American rancher, 1836-1929; the Goodnight-Loving cattle trail (1866)'),
    ('UNIT_MERCHANT', 'Joseph G. McCoy', 'American cattle dealer, 1837-1915; made Abilene, Kansas, a cattle railhead (1867)'),
    ('UNIT_ARTIST', 'Eadweard Muybridge', 'English photographer, 1830-1904; The Horse in Motion (1878)'),
    ('UNIT_GREAT_ENGINEER', 'Pafnuty Chebyshev', 'Russian mathematician, 1821-1894; a linkage walking machine, the plantigrade machine (1878)'),
]

HINTS = [
    "The Royal Veterinary School of Lyon, the capstone of the Saddle, needs two Riding Academies and two Veterinary "
    "Colleges in your empire and makes every Veterinary College earn research.",
    "Camel Saddles gives every city one more trade route, and a Camel Saddler adds another in a city with camels.",
]

# ====================================================================================== units (MC / RR pattern)
NSX = 'x-schema:../../XML/Schema/C2C_CIV4UnitSchema.xml'


def ln(el):
    t = el.tag
    return t.rsplit('}', 1)[-1] if isinstance(t, str) else None


def load_live(kind):
    """Type -> (first FULL definition, [later partial merge entries]) over the installed game's files"""
    out = {}
    for rel in R['kinds'][kind]['files']:
        if 'P2K_Multimaps_Test' in rel:
            continue
        root = etree.parse(os.path.join(MOD, rel), etree.XMLParser(remove_comments=True, huge_tree=True)).getroot()
        zdep = os.path.basename(rel).lower().startswith('zdepend')
        for e in root.iter():
            if ln(e) == kind:
                t = [c for c in e if ln(c) == 'Type']
                if not (t and t[0].text):
                    continue
                t = t[0].text.strip()
                if zdep or t in out:
                    if t in out:
                        out[t][1].append(e)
                    continue
                out[t] = (e, [])
    return out


def strip_ns(el):
    for e in el.iter():
        if isinstance(e.tag, str) and '}' in e.tag:
            e.tag = e.tag.split('}', 1)[1]
    return el


def X(s):
    return etree.fromstring(s.strip())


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
    if after is None:
        el.append(new)
        return
    a = child(el, after)
    if a is None:
        raise KeyError('anchor <%s> not found for <%s>' % (after, tag))
    a.addnext(new)


def drop(el, *tags):
    for tag in tags:
        c = child(el, tag)
        if c is None:
            raise KeyError('cannot drop <%s>: not present' % tag)
        el.remove(c)


def lst(outer, inner, items):
    return X('<%s>%s</%s>' % (outer, ''.join('<%s>%s</%s>' % (inner, i, inner) for i in items), outer))


def effective_list(full, merges, outer):
    """a list tag of a live unit after its module merge entries (lists are united, CopyNonDefaultsFromVector)"""
    items = []
    for e in [full] + merges:
        c = child(e, outer)
        if c is not None:
            for x in c:
                if ln(x) and (x.text or '').strip() and x.text.strip() not in items:
                    items.append(x.text.strip())
    return items


UNIT_SPECS = []


def unit(t, src, tech, comment, merged_lists=()):
    full, merges = UNITS[src]
    u = strip_ns(copy.deepcopy(full))
    for outer, inner in merged_lists:          # restate what the live unit gets from module merge entries
        put(u, outer, lst(outer, inner, effective_list(full, merges, outer)))
    put(u, 'Type', t)
    put(u, 'Description', 'TXT_KEY_%s' % t)
    put(u, 'Civilopedia', 'TXT_KEY_%s_PEDIA' % t)
    put(u, 'Help', 'TXT_KEY_%s_HELP' % t, after='Civilopedia')
    put(u, 'PrereqTech', tech)
    put(u, 'iCost', unit_cost(tech))
    d = dict(type=t, src=src, comment=comment, el=u, arts=[], tech=tech)
    UNIT_SPECS.append(d)
    return u


def remesh(u, art_type, late=False):
    """every mesh group points to the batch's own art define (group 0's button is the unit's button)"""
    for g in child(u, 'UnitMeshGroups'):
        if ln(g) != 'UnitMeshGroup':
            continue
        put(g, 'EarlyArtDefineTag', art_type)
        if late or child(g, 'LateArtDefineTag') is not None:
            put(g, 'LateArtDefineTag', art_type)


def heal_xml(rows):
    return X('<HealUnitCombatTypes>' + ''.join(
        '<HealUnitCombatType><UnitCombatType>%s</UnitCombatType><iHeal>%d</iHeal><iAdjacentHeal>%d</iAdjacentHeal>'
        '</HealUnitCombatType>' % r for r in rows) + '</HealUnitCombatTypes>')


def subcombats(u, mapping):
    """swap or drop sub-combat types (a walking robot is unmanned, of the AI species and heals as a machine, as the
    live Quadruped Scout of batch MD); every key must be present"""
    sct = child(u, 'SubCombatTypes')
    seen = set()
    for x in list(sct):
        v = (x.text or '').strip() if ln(x) else ''
        if v in mapping:
            seen.add(v)
            if mapping[v] is None:
                sct.remove(x)
            else:
                x.text = mapping[v]
    if seen != set(mapping):
        raise KeyError('sub-combat types not found: %s' % sorted(set(mapping) - seen))


UNITS = load_live('UnitInfo')
ARTS = load_live('UnitArtInfo')

# 1 Industrial - Cattle Drive Outfit (trade / caravan role: clone of the Mule Train of batch MB, Colonialism)
u = unit('UNIT_HZ_CATTLE_DRIVE_OUTFIT', 'UNIT_HZ_MULE_TRAIN', RN, 'clone of UNIT_HZ_MULE_TRAIN (batch MB)')
put(u, 'Capture', 'UNIT_HZ_CATTLE_DRIVE_OUTFIT')
drop(u, 'UnitUpgrades', 'ObsoleteTech')            # never hidden, never retired (no "open for one column" trap)
put(u, 'BonusType', 'BONUS_COW', after='PrereqTech')
put(u, 'iBaseTrade', 140)
put(u, 'iMoves', 2)
for c_ in u.iter():                                  # the caravan's hurry production equals its own cost
    if ln(c_) == 'Constant' and (c_.text or '').strip() == '330':
        c_.text = str(unit_cost(RN))
UNIT_SPECS[-1]['arts'].append(('ART_DEF_UNIT_HZ_CATTLE_DRIVE_OUTFIT', 'ART_DEF_UNIT_GAUCHO_CAVALRY', None))
remesh(u, 'ART_DEF_UNIT_HZ_CATTLE_DRIVE_OUTFIT')

# 2 Nanotech - Robot Mule (field support / healer: clone of the Ambulance (WWII), medic line)
u = unit('UNIT_HZ_ROBOT_MULE', 'UNIT_AMBULANCE_II', LR, 'clone of UNIT_AMBULANCE_II')
drop(u, 'TrainCondition', 'UnitUpgrades', 'SMNotSpecialCargo', 'DomainCargo', 'iCargo', 'PropertyManipulators')
put(u, 'BonusType', 'BONUS_SERVICE_BOTS')
put(u, 'PrereqOrBuildings', lst('PrereqOrBuildings', 'BuildingType', ['BUILDING_HZ_GAIT_LABORATORY', 'BUILDING_ROBOTICS_LAB']))
put(u, 'iCombat', 60)
put(u, 'iMoves', 3)
put(u, 'iNumHealSupport', 6)
put(u, 'HealUnitCombatTypes', heal_xml([('UNITCOMBAT_HEALS_AS_PEOPLE', 20, 10)]))
# review r11-rev-t1: the Ambulance's disease PropertyManipulators are dropped above, so its default AI
# PROPERTY_CONTROL would train a unit for a job it cannot do: the mule is a HEALER only
put(u, 'DefaultUnitAI', 'UNITAI_HEALER')
put(u, 'UnitAIs', X('<UnitAIs><UnitAI><UnitAIType>UNITAI_HEALER</UnitAIType><bUnitAI>1</bUnitAI></UnitAI></UnitAIs>'))
subcombats(u, {'UNITCOMBAT_WHEELED': None, 'UNITCOMBAT_MOTILITY_DRIVING': 'UNITCOMBAT_MOTILITY_UNMANNED',
                'UNITCOMBAT_SPECIES_HUMAN': 'UNITCOMBAT_SPECIES_AI', 'UNITCOMBAT_HEALS_AS_PEOPLE': 'UNITCOMBAT_HEALS_AS_TECH',
                'UNITCOMBAT_HEALS_ANIMALS': None})
UNIT_SPECS[-1]['arts'].append(('ART_DEF_UNIT_HZ_ROBOT_MULE', 'ART_DEF_UNIT_HZ_QUADRUPED_SCOUT', '0.6'))
remesh(u, 'ART_DEF_UNIT_HZ_ROBOT_MULE')

# 3 Nanotech - Lava-Tube Walker (recon on Earth, the Moon and Mars: clone of the Lunar Rover)
u = unit('UNIT_HZ_LAVA_TUBE_WALKER', 'UNIT_LUNAR_ROVER', LR, 'clone of UNIT_LUNAR_ROVER (Pepper2000)')
drop(u, 'iMaxPlayerInstances', 'Actions', 'bPillage')
put(u, 'MapCategoryTypes', lst('MapCategoryTypes', 'MapCategoryType',
                               ['MAPCATEGORY_EARTH', 'MAPCATEGORY_LUNAR', 'MAPCATEGORY_MARTIAN']))
put(u, 'UnitAIs', X('<UnitAIs><UnitAI><UnitAIType>UNITAI_EXPLORE</UnitAIType><bUnitAI>1</bUnitAI></UnitAI></UnitAIs>'))
subcombats(u, {'UNITCOMBAT_MOTILITY_DRIVING': 'UNITCOMBAT_MOTILITY_UNMANNED',
                'UNITCOMBAT_SPECIES_HUMAN': 'UNITCOMBAT_SPECIES_AI', 'UNITCOMBAT_HEALS_AS_PEOPLE': 'UNITCOMBAT_HEALS_AS_TECH'})
put(u, 'BonusType', 'BONUS_SERVICE_BOTS')
put(u, 'iCombat', 60)
put(u, 'iMoves', 2)
put(u, 'iBaseUpkeep', 6)
UNIT_SPECS[-1]['arts'].append(('ART_DEF_UNIT_HZ_LAVA_TUBE_WALKER', 'ART_DEF_UNIT_HZ_QUADRUPED_SCOUT', '0.5'))
remesh(u, 'ART_DEF_UNIT_HZ_LAVA_TUBE_WALKER')

UNIT_TEXT = {
    'UNIT_HZ_CATTLE_DRIVE_OUTFIT': (
        'Cattle Drive Outfit',
        "A trail outfit of the American cattle drives was a herd of two or three thousand longhorns, a trail boss, a "
        "dozen cowboys with several horses each, a wrangler for the spare horses and a cook with his chuck wagon. "
        "Moving ten to fifteen miles a day, it took two or three months to bring a herd from Texas to a railhead such "
        "as Abilene or Dodge City in Kansas, where the cattle were sold to buyers from the stockyards of the east. "
        "Between 1866 and the mid-1880s several million head went north this way, until railways reached Texas and "
        "barbed wire closed the open range.",
        "Caravan unit: drive it to a distant city to sell the herd there (trade mission) or to hurry production. Needs "
        "Cow, and a Trading Post or Shopping District in the city."),
    'UNIT_HZ_ROBOT_MULE': (
        'Robot Mule',
        "A robot mule is a four-legged machine that follows a squad on foot and carries what the soldiers would "
        "otherwise carry themselves: water, food, batteries, ammunition and medical kits. The United States Legged "
        "Squad Support System, tested from 2012, could carry about 180 kilograms, follow its leader by sight and walk "
        "over rough ground for hours; it was set aside in 2015 because its engine was too loud for patrols. Quieter, "
        "electric successors are carried on by armies and by rescue services that must reach places no vehicle can.",
        "Support unit: heals people-type units in its plot and next to it, as the supplies it carries keep them in the "
        "field. Needs Service Bots and a Gait Laboratory or Robotics Lab in the city."),
    'UNIT_HZ_LAVA_TUBE_WALKER': (
        'Lava-Tube Walker',
        "Lava tubes, the hollow channels left when the surface of a lava flow cools and the molten rock drains away, "
        "are known on Earth and have been seen from orbit on the Moon and Mars as collapsed pits and skylights, among "
        "them a pit in the Marius Hills of the Moon. Their caves could shelter settlers from "
        "radiation and the extremes of temperature, but their entrances are steep slopes of broken rock. A legged "
        "walker can climb down where a rover would roll over, map the cave with its lights and lasers and come back "
        "to report.",
        "Explorer for Earth, the Moon and Mars; it climbs where wheels cannot. Needs Service Bots, Rocket Fuel and a "
        "launch site in the city."),
}
UNIT_ART = {
    'UNIT_HZ_CATTLE_DRIVE_OUTFIT': "A mounted cowboy in a wide hat driving a few longhorn steers ahead of him, dust "
                                   "rising. Leather brown, longhorn red-white and dust ochre.",
    'UNIT_HZ_ROBOT_MULE': "A boxy four-legged robot with olive packs strapped to its back walking behind a soldier's "
                          "boots. Olive green, graphite and orange.",
    'UNIT_HZ_LAVA_TUBE_WALKER': "A slim four-legged robot with a headlamp climbing down into a dark round pit on grey "
                                "lunar ground. Grey, black and a white beam of light.",
}


# ====================================================================================== EMIT
def esc(s):
    assert not re.search(r'[<>&%]', s), s
    s.encode('ascii')
    return s


def emit_value(out, ind, tag, v):
    t = '\t' * ind
    if isinstance(v, tuple) and v[0] == 'list':
        _, ch, vals = v
        out.append('%s<%s>' % (t, tag))
        for x in vals:
            out.append('%s\t<%s>%s</%s>' % (t, ch, x, ch))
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
    return e['cats'] != EARTH


def building_xml(e):
    t = 'BUILDING_' + e['key']
    L = [('Type', t)]
    if e['kind'] == 'WW':
        L.append(('iMaxGlobalInstances', 1))
    elif e['kind'] == 'NW':
        L.append(('iMaxPlayerInstances', 1))
    if e.get('capstone') and USE_TRADITION:      # schema order: immediately before MapCategoryTypes
        L.append(('FreePromoTypes', [('FreePromoType', [('PromotionType', 'PROMOTION_HZ_TRADITION_' + e['capstone'])])]))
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
    if is_space(e) and e['kind'] == 'NW':
        s = (s[0], 0, 0, s[3])
    L += [('iCost', cost(e)), ('iCostSizeModifier', s[0]), ('iCostCountModifier', s[1]),
          ('iCostMaterialsModifier', s[2]), ('iCostComplexityModifier', s[3]),
          ('iHurryCostModifier', 10000 if is_space(e) else 100)]
    L += e['eff']
    if e.get('gp'):
        L += [('GreatPeopleUnitType', e['gp'][0]), ('iGreatPeopleRateChange', e['gp'][1])]
    L.append(('iAsset', {'WW': 20 if is_space(e) else 10, 'NW': 6, 'REG': 4}[e['kind']]))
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
    return list(MY_TECHS)


def text_entries():
    out = []
    for t in tech_order():
        adv, fl, effx, qs, pedia, quote, strat, icon = TECHS[t]
        base = 'TXT_KEY_' + t
        out += [(base, tech_name(t)), (base + '_PEDIA', pedia), (base + '_QUOTE', quote),
                (base + '_STRATEGY', strategy_text(t))]
    for e in SPEC:
        t = 'TXT_KEY_BUILDING_' + e['key']
        out += [(t, e['name']), (t + '_PEDIA', e['pedia']), (t + '_STRATEGY', e['strategy'])]
    for d in UNIT_SPECS:
        name, pedia, helpt = UNIT_TEXT[d['type']]
        t = 'TXT_KEY_' + d['type']
        out += [(t, name), (t + '_PEDIA', pedia), (t + '_HELP', helpt)]
    return out


def main():
    missing = [t for t in MY_TECHS if t not in TECHS or t not in DRAFT_RH]
    if missing:
        sys.exit('techs missing from the table or the draft: %s' % missing)
    hm = os.path.join(RH, 'Modules', 'Horizons')
    nreg = sum(1 for e in SPEC if e['kind'] == 'REG')
    nww = sum(1 for e in SPEC if e['kind'] == 'WW')
    nnw = sum(1 for e in SPEC if e['kind'] == 'NW')
    xml = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch RH (round 11 "Grandeur", thread "the Saddle"): horse peoples, herding and what '
           'replaced the horse - %d ordinary buildings, %d World Wonders, %d National Wonder. Generated by '
           '_work/gen_rh.py -->' % (nreg, nww, nnw),
           '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">',
           '\t<BuildingInfos>']
    for e in SPEC:
        xml += building_xml(e)
    xml += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    write(os.path.join(hm, 'Horizons_RH_CIV4BuildingInfos.xml'), '\n'.join(xml))

    ux = ["<?xml version='1.0' encoding='UTF-8'?>",
          '<!-- Horizons module, round 11, batch RH: three units of the Saddle. Every unit is a copy of a live unit of '
          'the same role with a short list of edits (staging/RH/notes_RH.md) and reuses a live model; generated by '
          '_work/gen_rh.py -->',
          '<Civ4UnitInfos xmlns="%s">' % NSX, '\t<UnitInfos>']
    for d in UNIT_SPECS:
        ux.append('\t\t<!-- %s: %s -->' % (UNIT_TEXT[d['type']][0], d['comment']))
        ser(d['el'], 2, ux)
    ux += ['\t</UnitInfos>', '</Civ4UnitInfos>', '']
    write(os.path.join(hm, 'Horizons_RH_CIV4UnitInfos.xml'), '\n'.join(ux))

    ax = ['<?xml version="1.0" encoding="utf-8"?>',
          '<!-- Horizons module, round 11, batch RH: unit art defines. Every model, animation and shadow is a live one; '
          'new are the Type, the Button and (where given) the scale -->',
          '<Civ4ArtDefines xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
          'xsi:noNamespaceSchemaLocation="..\\..\\Xml\\Schema\\Caveman2Cosmos.xsd">', '\t<UnitArtInfos>']
    for d in UNIT_SPECS:
        for at, asrc, scale in d['arts']:
            a = strip_ns(copy.deepcopy(ARTS[asrc][0]))
            put(a, 'Type', at)
            put(a, 'Button', 'Art/Interface/Buttons/Horizons/%s.dds' % d['type'][len('UNIT_'):].lower())
            if scale:
                put(a, 'fScale', scale)
            ax.append('\t\t<!-- %s: clone of %s (model %s) -->' % (UNIT_TEXT[d['type']][0], asrc,
                                                                   (child(a, 'NIF').text or '').strip()))
            ser(a, 2, ax)
    ax += ['\t</UnitArtInfos>', '</Civ4ArtDefines>', '']
    write(os.path.join(hm, 'Horizons_RH_CIV4ArtDefines_Unit.xml'), '\n'.join(ax))

    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, v in text_entries():
        txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % esc(v), '\t</TEXT>']
    txt += ['</Civ4GameText>', '']
    write(os.path.join(RH, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_RH_CIV4GameText.xml'), '\n'.join(txt))

    rows = ['type\tadvisor\tflavors\teffects\tquote_source']
    for t in tech_order():
        adv, fl, effx, qs = TECHS[t][:4]
        rows.append('\t'.join((t, adv, fl, effx, qs)))
    write(os.path.join(RH, 'techs_RH.tsv'), '\n'.join(rows) + '\n')

    art = ['id\tkind\tsubject\tbrief']
    for t in tech_order():
        art.append('\t'.join(('hz_tech_' + t[len('TECH_HZ_'):].lower(), 'icon', tech_name(t) + ' (technology)',
                              TECHS[t][7] + ' One bold object that reads at 48 pixels; no text.')))
    for e in SPEC:
        i = 'hz_' + e['key'][len('HZ_'):].lower()
        art.append('\t'.join((i, 'icon', e['name'], e['icon'] + ' Button icon: one bold silhouette, readable at 64 px; no text.')))
        if e['kind'] != 'REG':
            label = 'World Wonder' if e['kind'] == 'WW' else 'National Wonder'
            art.append('\t'.join((i, 'splash', e['name'], e['splash'] + ' %s splash; no readable text.' % label)))
    for d in UNIT_SPECS:
        t = d['type']
        art.append('\t'.join((t[len('UNIT_'):].lower(), 'icon', '%s (unit)' % UNIT_TEXT[t][0],
                              UNIT_ART[t] + ' Unit button: one bold silhouette, readable at 64 px; no text.')))
    write(os.path.join(RH, 'art_RH.tsv'), '\n'.join(art) + '\n')

    rh = ['type\tkind\told_tech\tnew_tech\twhy'] + ['\t'.join(r) for r in REHOME]
    write(os.path.join(RH, 'rehome_RH.tsv'), '\n'.join(rh) + '\n')
    gp = ['unit\tname\tnote'] + ['\t'.join(r) for r in GP]
    write(os.path.join(RH, 'gp_names_RH.tsv'), '\n'.join(gp) + '\n')
    write(os.path.join(RH, 'hints_RH.json'), json.dumps(HINTS, indent=2) + '\n')

    summ = ['type\tkind\tname\ttech\tera\tcost_col\tsource\tcost\tcats']
    for e in SPEC:
        era, cc, src = TECH_INFO[e['tech']]
        summ.append('\t'.join(('BUILDING_' + e['key'], e['kind'], e['name'], e['tech'], era, str(cc), src,
                               str(cost(e)), ' '.join(e['cats']))))
    for d in UNIT_SPECS:
        era, cc, src = TECH_INFO[d['tech']]
        summ.append('\t'.join((d['type'], 'UNIT', UNIT_TEXT[d['type']][0], d['tech'], era, str(cc), src,
                               child(d['el'], 'iCost').text, ' '.join(x.text for x in child(d['el'], 'MapCategoryTypes')))))
    write(os.path.join(HERE, 'summary_RH.tsv'), '\n'.join(summ) + '\n')

    print('written: %d buildings, %d units, %d text entries, %d art rows, %d re-homes, %d great-people names, %d hints'
          % (len(SPEC), len(UNIT_SPECS), len(text_entries()), len(art) - 1, len(REHOME), len(GP), len(HINTS)))
    for t in PROVISIONAL:
        print('PROVISIONAL: %s (cost_col %d = middle of %s)' % (t, TECH_INFO[t][1], TECH_INFO[t][0]))
    for t in DROPPED:
        print('DROPPED BY THE FINAL PLAN: %s - move its content to a thread neighbour' % t)
    spare = [d['type'] for d in PLAN_R11 if d['type'] in DRAFT_RH and d['type'] not in MY_TECHS]
    for t in spare:
        print('PLACED SPARE: %s - give it texts and one building' % t)
    for e in SPEC:
        print('  %-3s %-36s %-32s %6d  %s' % (e['kind'], e['key'], e['tech'], cost(e), e['summary']))
    for d in UNIT_SPECS:
        print('  UNT %-36s %-32s %6s' % (d['type'], d['tech'], child(d['el'], 'iCost').text))


if __name__ == '__main__':
    main()
