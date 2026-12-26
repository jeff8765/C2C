# -*- coding: ascii -*-
"""Generator for Horizons batch RD (round 11 "Grandeur"): the thread "the Cradle" - family, childhood, population.

    python gen_rd.py

ONE table (the data section below) holds every name, number and text of the batch. It writes:
  Modules\\Horizons\\Horizons_RD_CIV4BuildingInfos.xml        ordinary buildings (Earth and orbital), World Wonders, capstone
  Modules\\Horizons\\Horizons_RD_CIV4UnitInfos.xml            two healer units (deep copies of live units + edit list)
  Modules\\Horizons\\Horizons_RD_CIV4ArtDefines_Unit.xml      their art defines (live models, own buttons)
  XML\\GameText\\Modules\\Horizons\\Horizons_RD_CIV4GameText.xml   buildings, units, the four texts of each technology
  techs_RD.tsv, art_RD.tsv, rehome_RD.tsv, gp_names_RD.tsv, hints_RD.json
Edit here and re-run; never hand-edit the generated files. notes_RD.md is written by hand.

Prices (ROUND11_GUIDE 4.2): read from content\\r11\\TECH_PLAN_R11.tsv (rows of round 11, thread RD) every run; a
technology not yet in the plan gets a PROVISIONAL cost_col = the middle cost_col of the live technologies of its draft
era, and one line "PROVISIONAL: <type>" is printed for it.

Switch: USE_TRADITION - the capstone's free promotion PROMOTION_HZ_TRADITION_CRADLE (batch NA writes the promotion).
"""
import copy, io, json, os, re, statistics, sys

from lxml import etree

USE_TRADITION = True     # wanted; switched off automatically below while no staged / installed file defines the promotion

HERE = os.path.dirname(os.path.abspath(__file__))
RD = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(RD))
MOD = os.path.dirname(HZ)
R11 = os.path.join(HZ, 'content', 'r11')
PLAN = os.path.join(R11, 'TECH_PLAN_R11.tsv')
DRAFT = os.path.join(R11, 'TECH_DRAFT_R11.tsv')
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs_r11_installed.json'), encoding='utf-8'))
COST_BASE = dict((int(k), v) for k, v in R['cost_base'].items())
EARTH = ['MAPCATEGORY_EARTH']
ORBITAL = ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_SOLAR_SYSTEM']    # "orbital building" of ROUND9_GUIDE 2
MULT = {'REG': 1, 'NW': 2, 'WW': 6}
THREAD = 'CRADLE'
BATCH = 'RD'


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

    A technology with a round-11 row of thread RD in TECH_PLAN_R11.tsv takes the plan's values (state 'plan'); one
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


PLAN_RD, PROVISIONAL, PLAN_SOURCE = plan_rows()


def tradition_known():
    """PROMOTION_HZ_TRADITION_CRADLE is written by batch NA (guide 3.1); emit the block only once a file defines it."""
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
    return COST_BASE[PLAN_RD[tech]['cost_col']] * MULT[kind]


def unit_cost(tech):
    """units: the median live unit cost at the technology's cost_col (cost_levels_r8.tsv; nearest column with one)."""
    rows = read_tsv(os.path.join(HZ, 'content', 'r8', 'cost_levels_r8.tsv'))
    c = PLAN_RD[tech]['cost_col']
    have = sorted((abs(int(r['cost_col']) - c), int(r['cost_col']), int(float(r['median_unit'])))
                  for r in rows if r.get('median_unit'))
    return have[0][2]


# ------------------------------------------------------------------ XML value helpers (CO pattern)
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


MW, FH, OB, CP, FP, GE, SC = ('TECH_HZ_MIDWIFERY', 'TECH_HZ_FOUNDLING_HOSPITALS', 'TECH_HZ_OBSTETRICS',
                              'TECH_HZ_CHILD_PROTECTION', 'TECH_HZ_FAMILY_PLANNING', 'TECH_HZ_GERONTOLOGY',
                              'TECH_HZ_SPACEBORN_CHILDHOOD')

MEDICAL_CHAIN = ['BUILDING_HZ_INFIRMARY', 'BUILDING_DOCTORS_OFFICE', 'BUILDING_SURGEONS_OFFICE', 'BUILDING_HOSPITAL',
                 'BUILDING_MEDICAL_CLINIC', 'BUILDING_HEALTHCARE_MEGACOMPLEX']      # as the live Isolation Hospital (TM)
HOSPITAL_CHAIN = ['BUILDING_HOSPITAL', 'BUILDING_MEDICAL_CLINIC', 'BUILDING_HEALTHCARE_MEGACOMPLEX']

# ====================================================================================== THE TABLE
# ---------------------------------------------------------------- technologies
# type: (advisor, flavors, effect, quote_source, pedia, quote, strategy, icon brief)
TECHS = {}
TECHS[MW] = (
    'ADVISOR_GROWTH', 'FLAVOR_GROWTH:5;FLAVOR_SCIENCE:2;FLAVOR_RELIGION:1', 'iHealth:1',
    'Exodus 1:17, King James Version (1611); the midwives Shiphrah and Puah of Exodus 1:15-21',
    "Helping a woman through childbirth grew out of the folk medicine of every village into the first craft of "
    "medicine to be handed down from one practitioner to the next. In Egypt the Kahun Gynaecological Papyrus, written about 1825 BC and found at Lahun in 1889, is among the "
    "oldest surviving medical texts, and a painted birth brick from Abydos, of about 1750 BC, shows a mother with "
    "her newborn child; women knelt on such bricks to give birth, under the protection of the goddess Meskhenet. The Book "
    "of Exodus names two midwives, Shiphrah and Puah, who would not obey a king's order to kill the newborn boys. In "
    "Athens Phaenarete, the mother of Socrates, was a midwife, and Plato has her son call his own way of questioning "
    "a midwife's art. Soranus of Ephesus, a Greek physician in Rome early in the second century AD, wrote a Gynaecology "
    "that opened with the anatomy of the womb and described the good midwife and her birthing chair.",
    '"But the midwives feared God, and did not as the king of Egypt commanded them, but saved the men children alive." '
    '- The Book of Exodus',
    "Midwifery brings the Birthing House, which makes cities healthier and lets them grow faster, and the Mammisi of "
    "Dendera.",
    'A painted mud birth brick seen from above, with a small figure of a mother holding a newborn child. Mud brown, '
    'Egyptian blue and red ochre.')
TECHS[FH] = (
    'ADVISOR_GROWTH', 'FLAVOR_GROWTH:4;FLAVOR_RELIGION:2;FLAVOR_CULTURE:2', '',
    'The corporate name in the Royal Charter of the Foundling Hospital, London, granted 17 October 1739 (Coram; London '
    'Metropolitan Archives, Foundling Hospital records) - an epigraph from a primary document',
    "Abandoning a baby one could not feed was common in the ancient and medieval world, and most such children died. "
    "Homes to take them in were founded by the Church, and in the later Middle Ages hospitals in the towns of Italy, "
    "France and Spain set aside cradles and wet nurses for foundlings. "
    "In 1419 the silk guild of Florence commissioned the Ospedale degli Innocenti from Filippo Brunelleschi, and its "
    "first foundling was left there in February 1445. Paris made its Hopital des Enfants-Trouves a royal institution in "
    "1670, and in 1739 the retired sea captain Thomas Coram won a royal charter for the Foundling Hospital in London, "
    "whose rooms of donated paintings became the first public art gallery in Britain. Paid for by a guild and built in the new style, the "
    "Innocenti was a monument of the civic humanism of fifteenth-century Florence.",
    '"The Hospital for the Maintenance and Education of Exposed and Deserted Young Children." - Royal Charter of the '
    'Foundling Hospital, London, 1739',
    "Foundling Hospitals bring the Foundling Wheel, which makes cities happier and lets them grow faster, and the "
    "Ospedale degli Innocenti.",
    'A round wooden turning cradle set into a stone wall, a small swaddled baby lying in its open side. Warm wood brown, '
    'pale stone and white linen.')
TECHS[OB] = (
    'ADVISOR_GROWTH', 'FLAVOR_GROWTH:5;FLAVOR_SCIENCE:3', '',
    'Oliver Wendell Holmes, "The Contagiousness of Puerperal Fever", New England Quarterly Journal of Medicine and '
    'Surgery, April 1843 (full text: Fordham Modern History Sourcebook, read 2026-11-28)',
    "In the sixteenth century the printing press put the midwife's craft into books and birth became a subject of "
    "science. Eucharius Roesslin's Rosengarten for pregnant women and midwives appeared in German in 1513, and the "
    "French royal midwife Louise Bourgeois published her own observations in 1609. The Chamberlen family of surgeons "
    "kept their obstetric forceps a family secret for generations. In 1745 Bartholomew Mosse opened a lying-in "
    "hospital in Dublin, the house that became the Rotunda; in London William Smellie published his Treatise on "
    "midwifery in 1752, and in France Angelique du Coudray taught thousands of country midwives on a cloth birthing "
    "machine of her own design. Hospitals also spread childbed fever: in Vienna in 1847 Ignaz Semmelweis showed that "
    "washing hands in chlorinated lime cut the deaths in his clinic, long before germs were understood, and in the same "
    "year James Young Simpson first gave a woman in labour anaesthesia.",
    '"The woman about to become a mother or with her newborn infant upon her bosom, should be the object of trembling '
    'care and sympathy..." - Oliver Wendell Holmes',
    "Obstetrics brings the Lying-in Hospital, the Rotunda Hospital and the Accoucheurs, who keep disease down in a "
    "city.",
    'A pair of steel obstetric forceps with curved wooden-handled blades crossed over each other. Polished steel, '
    'dark walnut and a cream background.')
TECHS[CP] = (
    'ADVISOR_GROWTH', 'FLAVOR_GROWTH:4;FLAVOR_CULTURE:3;FLAVOR_SCIENCE:1', 'iHappiness:1',
    'Declaration of the Rights of the Child (Declaration of Geneva), International Save the Children Union 1923, '
    'adopted by the League of Nations in 1924, preamble (text: University of Minnesota Human Rights Library)',
    "For most of history a child's welfare was the business of its father. That changed in the late nineteenth "
    "century. In New York in 1874 the case of Mary Ellen Wilson, a girl beaten by her guardians, was brought to court "
    "with the help of Henry Bergh, founder of the society against cruelty to animals, and in 1875 the New York "
    "Society for the Prevention of Cruelty to Children was founded. Britain passed its Prevention of Cruelty to "
    "Children Act, called the children's charter, in 1889. In 1899 Illinois created the first juvenile court, in Chicago, "
    "so that children who broke the law would be helped rather than jailed with adults. After the First World War "
    "Eglantyne Jebb, founder of a relief fund for the starving children of Central Europe, wrote a short declaration of "
    "the rights of the child, which the League of Nations adopted in 1924. Laws that took children out of the workshop "
    "and the street demanded schools in their place, and the rights of the child became part of the law of human "
    "rights.",
    '"...mankind owes to the Child the best that it has to give..." - Declaration of Geneva, 1924',
    "Child Protection brings the Juvenile Court, Dom Sierot, the Health Visitors and the International Union for Child "
    "Relief, the National Wonder of the Cradle.",
    'A large open hand held protectively over the small silhouette of a running child. Warm gold, deep blue and white.')
TECHS[FP] = (
    'ADVISOR_GROWTH', 'FLAVOR_GROWTH:4;FLAVOR_SCIENCE:2;FLAVOR_GOLD:2', '',
    'Proclamation of Teheran, International Conference on Human Rights, 13 May 1968, paragraph 16 (text: University '
    'of Minnesota Human Rights Library; UNFPA)',
    "Choosing how many children to have, and when, became a public cause in the decades around 1900. From 1882 the "
    "Dutch physician Aletta Jacobs gave contraceptive advice to poor women in Amsterdam; in October 1916 the nurse "
    "Margaret Sanger opened a clinic in Brownsville, Brooklyn, which the police closed within days, and in 1921 Marie "
    "Stopes opened the Mothers' Clinic in London. Demographers described how falling death rates were followed, a "
    "generation later, by falling birth rates, a pattern later called the demographic transition. The International "
    "Planned Parenthood Federation was founded in Bombay in 1952, the year India began the first national family "
    "planning programme, and in 1960 the United States approved the first oral contraceptive pill. In 1968 the "
    "Proclamation of Teheran declared it a basic human right of parents to decide the number and spacing of their "
    "children. Fewer, later and healthier births changed the lives of women and of whole societies.",
    '"Parents have a basic human right to determine freely and responsibly the number and the spacing of their '
    'children." - Proclamation of Teheran, 1968',
    "Family Planning brings the Family Planning Clinic, which makes cities healthier, happier and better "
    "educated.",
    'A round blister card of small white pills arranged in a circle around a tiny green leaf. White, soft pink and fresh '
    'green.')
TECHS[GE] = (
    'ADVISOR_GROWTH', 'FLAVOR_GROWTH:4;FLAVOR_SCIENCE:4', '',
    'United Nations Principles for Older Persons, General Assembly resolution 46/91, 16 December 1991, principle 17 '
    '(Dignity) (text: UN DESA)',
    "Old age had always been known, but its study as a science began in the twentieth century. In 1903 the Russian "
    "biologist Elie Metchnikoff, working at the Pasteur Institute in Paris, proposed the word gerontology for it, and in "
    "1909 the New York physician Ignatz Nascher named the medicine of the old geriatrics. In the 1930s Marjory Warren, "
    "at the West Middlesex Hospital, showed that many bedridden old patients in the chronic wards could be assessed, "
    "treated and sent home, and she founded geriatric medicine in Britain. Long studies began to follow the same "
    "volunteers through the rest of their lives, and in 1961 Leonard Hayflick and Paul Moorhead found that ordinary human cells divide only a limited number of times. The ends of chromosomes and the "
    "genes that change the lifespan of worms made ageing a problem of molecular biology, to be measured in each person "
    "and perhaps one day slowed.",
    '"Older persons should be able to live in dignity and security and be free of exploitation and physical or mental '
    'abuse." - United Nations Principles for Older Persons, 1991',
    "Gerontology brings the Geriatric Ward, which keeps a city's old people healthy and content.",
    'An old hand and a small child\'s hand touching, framed by a curved double helix. Warm skin tones, silver and soft '
    'teal.')
TECHS[SC] = (
    'ADVISOR_GROWTH', 'FLAVOR_GROWTH:5;FLAVOR_SCIENCE:3', '',
    'NASA SP-413, Space Settlements: A Design Study, ed. R. D. Johnson and C. Holbrow (1977), the 1975 NASA Ames / '
    'Stanford summer study, chapter "Human Needs in Space" (text: space.nss.org, read 2026-11-28)',
    "An outpost can be staffed by adults who come and go; a settlement must raise its own children. Animals were "
    "the first test. In 1990 Japanese quail chicks hatched from eggs incubated aboard the Soviet station Mir, and on the "
    "Space Shuttle flight STS-65 in July 1994 small medaka fish mated in orbit and their eggs hatched in space. Freeze-"
    "dried mouse sperm kept for up to six years on the International Space Station gave healthy pups on Earth, as a "
    "Japanese team reported in 2021, and in 2023 the same group reported mouse embryos that had begun to develop on the "
    "station. How weightlessness, partial gravity and radiation act on a pregnancy and a growing child is not known, "
    "and spin gravity is the likely answer the planners give. Only a colony that bears and raises its own children "
    "can last, and a ship that carries people for generations must do the same.",
    '"...the artificiality of the interior would be reduced by the presence of... children playing and exhibiting the '
    'chaos of youth..." - NASA Space Settlements study, 1977',
    "Spaceborn Childhood brings the Spaceborn Creche and the Habitat Gamete Bank, so that orbital cities grow their own "
    "citizens.",
    'A small infant floating curled up inside a glowing ring of a spinning space habitat, stars behind. Soft white, '
    'warm gold and deep space blue.')

# ---------------------------------------------------------------- buildings
# review r11-rev-t3: growth 3 percent on the two orbital buildings = their one percent modifier, ACCEPTED by
# DECISIONS_R11 10 (RD); tools\validate_r11.py rule R9-E8 still counts a growth rate as food and reports it as
# an ERROR. If the coordinator prefers the validator, set this to [] (no other change needed).
# integration r11 (DECISIONS_R11 25): space buildings give NO growth percent (the validator's R9-E8 counts growth as
# food and stands; the earlier acceptance is withdrawn). The Gamete Bank gets +1 health instead (2 -> 3, under the
# Nanotech space cap of 4 happiness + health); the Creche is at that cap already (2 + 2) and gets nothing in place.
SPACE_GROWTH = []
# key = Type without BUILDING_; kind REG / NW / WW; sizes = iCost Size/Count/Materials/Complexity
SPEC = []


def B(**k):
    SPEC.append(k)


# ------------------------------------------------------------------ Midwifery (Ancient)
B(key='HZ_BIRTHING_HOUSE', kind='REG', name='Birthing House', tech=MW, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 1), gates=[],
  eff=[('iHealth', 1), ('iPopulationgrowthratepercentage', -5)], props=[('DISEASE', -3)],
  flav=[('GROWTH', 4)],
  summary='+1 health, city grows 5 percent faster, -3 disease per turn',
  pedia="In many early societies a woman gave birth not where she slept but in a place set apart for it, attended by "
        "the older women of the community and a midwife. Houses in the village of the royal tomb builders at Deir "
        "el-Medina in Egypt had a raised brick platform in the front room that may have served as a birthing bed, and a "
        "birth brick for the mother to kneel on, painted with a mother and her child, has been found at Abydos. The midwife washed and "
        "wrapped the child, cut the cord and cared for the mother in the days after the birth, when most of the dangers "
        "lay. A clean, quiet place with a skilled attendant saved more mothers and children than any remedy of the age.",
  strategy="A clean place and a skilled midwife for every birth make this city healthier and let it grow faster. "
           "Several Birthing Houses are needed for the International Union for Child Relief.",
  icon='A small whitewashed mud-brick house with a reed awning, a clay jar of water and folded white linen at its door. '
       'White, mud brown and Nile green.',
  splash=None)

B(key='HZ_MAMMISI_OF_DENDERA', kind='WW', name='Mammisi of Dendera', tech=MW, adv='ADVISOR_GROWTH',
  sizes=(2, 0, 1, 2), gates=[pop_gate(4), ('bRiver', 1), ('PrereqInCityBuildings', blist(['BUILDING_HZ_BIRTHING_HOUSE']))],
  eff=[('CommerceChanges', commerce(0, 0, 3))] + culture_doubling() +
      [('iHealth', 2), ('iAreaHealth', 1), ('iPopulationgrowthratepercentage', -10)],
  gp=('UNIT_DOCTOR', 2), props=[('TOURISM', 2)], flav=[('GROWTH', 5), ('CULTURE', 3), ('RELIGION', 2)], nuke=True,
  summary='+3 culture (doubles), +2 health, +1 health in every city of the continent, city grows 10 percent faster, '
          'Great Doctor points; needs pop 5, a river and a Birthing House',
  pedia="In the temple precincts of late Egypt a small sanctuary called a mammisi, a birth house, celebrated the birth "
        "of a divine child. At Dendera, the great sanctuary of the goddess Hathor on the Nile, Pharaoh Nectanebo I built "
        "one in the fourth century BC for her son Ihy, and its walls show the god's conception, birth and nursing, "
        "attended by the deities of childbirth. When the Ptolemies rebuilt the temple, a new wall cut across it, and "
        "under the emperors Trajan and Hadrian a larger birth house was decorated beside it; both still stand. Every "
        "year the birth of the divine child was celebrated there, and the reliefs are the fullest picture of how the "
        "Egyptians imagined a birth protected by the gods.",
  strategy="The birth house of Hathor's son makes this city healthier and faster-growing, brings lasting culture and "
           "Great Doctors, and improves health across its continent. It needs a river and a Birthing House.",
  icon='A small sandstone temple with an ambulatory of columns topped by carved Bes figures, beside the Nile. Sandstone '
       'gold, river blue and palm green.',
  splash='Dendera at dawn on the Nile in the fourth century BC: a small sandstone birth house with a colonnade whose '
         'columns are crowned by squat carved figures of the god Bes stands before the larger temple of Hathor; priests '
         'in white linen carry offerings, and inside a painted relief shows the goddess nursing a child. Golden '
         'sandstone, deep blue sky, green palms and the glint of the river.')

# ------------------------------------------------------------------ Foundling Hospitals (Medieval)
B(key='HZ_FOUNDLING_WHEEL', kind='REG', name='Foundling Wheel', tech=FH, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 1), gates=[('PrereqOrBuildings', blist(['BUILDING_ORPHANAGE', 'BUILDING_HIGH_TECH_CULTURAL_ENRICHMENT']))],
  eff=[('iHappiness', 1), ('iPopulationgrowthratepercentage', -5)], props=[('CRIME', -3)],
  flav=[('GROWTH', 3), ('RELIGION', 1)],
  summary='+1 happiness, city grows 5 percent faster, -3 crime per turn; needs an Orphanage',
  pedia="A foundling wheel, ruota in Italian and tour in French, was a wooden cylinder open on one side and set into "
        "the wall of a hospital or convent. A mother who could not keep her baby laid it in the opening, turned the "
        "cylinder so that the child passed inside, and rang a bell; she could leave without being seen, and the baby "
        "was taken in, baptised and given to a wet nurse instead of being left in the street. Wheels were used in Italy "
        "from the Middle Ages, and the Innocenti of Florence replaced its open basin with one in 1660. A decree of "
        "Napoleon in 1811 required one at every foundling home in France, and most were closed in the course of the "
        "nineteenth century, when the anonymity they offered came to be debated.",
  strategy="Abandoned babies taken in rather than left to die make this city happier and let it grow faster. It needs "
           "an Orphanage, and several Foundling Wheels are needed for the International Union for Child Relief.",
  icon='A wooden turning cylinder set in an arched stone wall niche, a small brass bell hanging beside it. Dark oak, '
       'grey stone and brass.',
  splash=None)

B(key='HZ_OSPEDALE_DEGLI_INNOCENTI', kind='WW', name='Ospedale degli Innocenti', tech=FH, adv='ADVISOR_CULTURE',
  sizes=(2, 0, 1, 2), gates=[pop_gate(5), ('bRiver', 1), ('PrereqInCityBuildings', blist(['BUILDING_HZ_FOUNDLING_WHEEL']))],
  eff=[('CommerceChanges', commerce(0, 0, 4))] + culture_doubling() +
      [('iPopulationgrowthratepercentage', -10),
       ('BuildingHappinessChanges', bhappy([('BUILDING_HZ_FOUNDLING_WHEEL', 1)]))],
  gp=('UNIT_ARTIST', 2), props=[('TOURISM', 3)], flav=[('CULTURE', 5), ('GROWTH', 4)], nuke=True,
  summary='+4 culture (doubles), city grows 10 percent faster, every Foundling Wheel +1 happiness (player-wide), '
          'Great Artist points; needs pop 6, a river and a Foundling Wheel',
  pedia="In 1419 the Arte della Seta, the silk guild of Florence, took charge of a new home for abandoned children and "
        "gave the design to Filippo Brunelleschi. Its loggia of slender columns and round arches on the Piazza della "
        "Santissima Annunziata is counted among the first buildings of the Renaissance, and in 1487 Andrea della Robbia "
        "set blue and white glazed roundels of swaddled infants between its arches. The hospital took in its first "
        "child in February 1445. Babies were left at an open basin under the loggia, after 1660 in a turning wheel, "
        "nursed by wet nurses in the countryside, taught a trade and given a dowry or an apprenticeship. The institution "
        "still works for children in the same building, which also houses a museum of its history.",
  strategy="The great foundling hospital of Florence brings lasting culture and Great Artists, makes this "
           "city grow faster, and makes every Foundling Wheel you own a source of happiness. It needs a river and a "
           "Foundling Wheel.",
  icon='A long loggia of slender grey stone columns and round arches with small blue and white roundels of swaddled '
       'babies above them. Pietra serena grey, white and della Robbia blue.',
  splash='Florence in 1450: the long, light loggia of the Ospedale degli Innocenti, with slender grey columns and round '
         'arches, faces a sunny piazza; nurses in white headcloths carry swaddled babies, a woman in a hooded cloak '
         'pauses at the basin under the arcade, and silk merchants of the guild look on. Grey stone, warm plaster, blue '
         'and white roundels and a clear Tuscan sky.')

# ------------------------------------------------------------------ Obstetrics (Renaissance)
B(key='HZ_LYING_IN_HOSPITAL', kind='REG', name='Lying-in Hospital', tech=OB, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 1), gates=[('PrereqOrBuildings', blist(MEDICAL_CHAIN))],
  eff=[('iHealth', 2), ('iPopulationgrowthratepercentage', -10)], props=[('DISEASE', -8)],
  flav=[('GROWTH', 5), ('SCIENCE', 1)],
  summary='+2 health, city grows 10 percent faster, -8 disease per turn; needs an Infirmary, a Doctor\'s Office or a '
          'better medical building',
  pedia="To lie in was to keep to bed for the weeks around a birth, and a lying-in hospital took in poor women who had "
        "no safe place for it. In the eighteenth century charitable hospitals for the purpose were founded in the "
        "cities of Britain and Ireland, the first in Dublin in 1745, followed by several in London from 1749, and "
        "they became the schools of the new man-midwives and of midwives alike. They had a dark side: crowded wards "
        "spread childbed fever, and until antiseptic practice arrived more mothers died in some of them than at home. "
        "With clean hands and clean linen they became the maternity hospitals of today.",
  strategy="A hospital for mothers in childbirth makes this city much healthier, cuts disease and lets it grow faster. "
           "It needs a medical building, and several are needed for the International Union for Child Relief.",
  icon='A long Georgian brick building with tall sash windows and a cradle carved in the pediment over its door. '
       'Red brick, white stone and slate grey.',
  splash=None)

B(key='HZ_ROTUNDA_HOSPITAL', kind='WW', name='Rotunda Hospital', tech=OB, adv='ADVISOR_GROWTH',
  sizes=(2, 0, 1, 2), gates=[pop_gate(7), ('PrereqInCityBuildings', blist(['BUILDING_HZ_LYING_IN_HOSPITAL']))],
  eff=[('CommerceChanges', commerce(0, 0, 3))] + culture_doubling() +
      [('iHealth', 4), ('iPopulationgrowthratepercentage', -15)],    # review: health 3 -> 4 (Medieval median, final plan)
  gp=('UNIT_DOCTOR', 3), props=[('DISEASE', -15), ('TOURISM', 3)], flav=[('GROWTH', 6), ('CULTURE', 2)], nuke=True,
  summary='+3 culture (doubles), +4 health, city grows 15 percent faster, -15 disease per turn, Great Doctor points; '
          'needs pop 8 and a Lying-in Hospital',
  pedia="In 1745 the Dublin surgeon and man-midwife Bartholomew Mosse opened a small hospital for poor women in "
        "childbirth in George's Lane, in a house that had been a theatre; it became the model for the lying-in "
        "hospitals of London. To pay for a larger one he laid out pleasure gardens with concerts and "
        "raffles; chartered by the king in 1756, the hospital moved in December 1757 into a new building by the "
        "architect Richard Castle. A round assembly room added beside it in the 1760s, the Rotunda, gave the whole "
        "its name, and its entertainments kept the wards open. The Rotunda still delivers children today and is "
        "counted the oldest maternity hospital in continuous use in the world.",
  strategy="The oldest working maternity hospital makes this city much healthier and faster-growing, keeps disease "
           "down and brings Great Doctors and lasting culture. It needs a Lying-in Hospital.",
  icon='A Palladian stone hospital front with a cupola tower, a round domed assembly hall beside it. Granite grey, '
       'warm cream and copper green.',
  splash='Dublin in the 1770s: the long Palladian front of the Rotunda lying-in hospital with its small cupola tower, '
         'and beside it the round domed assembly hall lit for an evening concert; ladies and gentlemen stroll in the '
         'pleasure gardens with lanterns among the trees, while a nurse with a newborn looks down from a window of the '
         'ward. Grey stone, warm lamplight, deep green gardens and a dusky blue sky.')

# ------------------------------------------------------------------ Child Protection (Industrial)
B(key='HZ_JUVENILE_COURT', kind='REG', name='Juvenile Court', tech=CP, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 1), gates=[('PrereqInCityBuildings', blist(['BUILDING_COURTHOUSE']))],
  eff=[('iHappiness', 1)], props=[('CRIME', -10), ('EDUCATION', 5)],
  flav=[('GROWTH', 3), ('CULTURE', 1)],
  summary='+1 happiness, -10 crime, +5 education per turn; needs a Courthouse',
  pedia="In 1899 Illinois passed the first law creating a separate court for children, and the Cook County "
        "Juvenile Court heard its first case in Chicago in July of that year. Reformers of the settlement house Hull House had pressed for it: "
        "children who stole or ran away were no longer to be tried with adults and sent to adult jails, but heard by a "
        "judge who acted, as the phrase went, like a wise parent, and placed under the care of probation officers. "
        "Within twenty-five years almost every American state had such a court, and Britain created juvenile courts by "
        "its Children Act of 1908. Courts of this kind came to deal with neglected and abused children too, and to "
        "decide where a child should live when its family failed it.",
  strategy="A court that helps young offenders instead of jailing them makes this city happier, cuts crime and "
           "improves education. It needs a Courthouse.",
  icon='A small wooden judge\'s bench with a low chair before it and a child-sized pair of shoes beside the chair. '
       'Oak brown, deep green and brass.',
  splash=None)

B(key='HZ_DOM_SIEROT', kind='WW', name='Dom Sierot', tech=CP, adv='ADVISOR_GROWTH',
  sizes=(2, 0, 1, 2), gates=[pop_gate(9), ('PrereqInCityBuildings', blist(['BUILDING_HZ_JUVENILE_COURT']))],
  eff=[('CommerceChanges', commerce(0, 0, 4))] + culture_doubling() +
      [('iHappiness', 3), ('iPopulationgrowthratepercentage', -10)],
  gp=('UNIT_DOCTOR', 2), props=[('CRIME', -20), ('EDUCATION', 20), ('TOURISM', 2)],
  flav=[('GROWTH', 5), ('CULTURE', 3)], nuke=True,
  summary='+4 culture (doubles), +3 happiness, city grows 10 percent faster, -20 crime, +20 education per turn, Great '
          'Doctor points; needs pop 10 and a Juvenile Court',
  pedia="In 1912 the Warsaw paediatrician and writer Janusz Korczak and the educator Stefania Wilczynska opened Dom "
        "Sierot, an orphans' home for about a hundred Jewish children, in a new building at Krochmalna Street 92. "
        "Korczak ran it as a children's republic: the children had a parliament, a newspaper and a court of their own "
        "peers that judged the adults' conduct as well as their own, and his books taught that a child is a person "
        "now, not one day. In 1940 the home was forced into the Warsaw ghetto. In August 1942 Korczak refused the offers "
        "to save himself and walked with Wilczynska and the children to the deportation trains; all were killed at "
        "Treblinka. Korczak's diary of the ghetto survived the war.",
  strategy="A children's republic makes this city happier, far better educated and safer, lets it grow faster and "
           "brings Great Doctors and lasting culture. It needs a Juvenile Court.",
  icon='A plain four-storey white building with tall windows and children\'s drawings in several of them. White, '
       'warm brick red and soft yellow.',
  splash='Warsaw in 1913: the new white four-storey orphans\' home on Krochmalna Street with tall windows; in its '
         'courtyard a group of children sit in a circle on benches holding a meeting, one standing to speak, while a '
         'bald, bespectacled doctor in a plain coat listens from the side with a woman teacher. Soft morning light, '
         'white walls, green trees and a pale sky.')

# the capstone's Type is fixed by the guide (3.1): BUILDING_HZ_CAPSTONE_CRADLE; the display name is ours
B(key='HZ_CAPSTONE_CRADLE', kind='NW', name='International Union for Child Relief', tech=CP, adv='ADVISOR_GROWTH',
  sizes=(1, 0, 0, 1),
  # review r11-rev-t3: trimmed to the capstone rule exactly (1.5 x Industrial median 5.63 x investment 4,046 = 34.2;
  # now 34.8, the author's 49.2); bForceNoPrereqScaling as the installed round-8 Bell capstone (CU)
  gates=[('PrereqAmountBuildings', amount([('BUILDING_HZ_BIRTHING_HOUSE', 3), ('BUILDING_HZ_FOUNDLING_WHEEL', 2),
                                           ('BUILDING_HZ_LYING_IN_HOSPITAL', 2)])),
         ('bForceNoPrereqScaling', 1)],
  eff=[('BuildingHappinessChanges', bhappy([('BUILDING_HZ_BIRTHING_HOUSE', 1)])),
       ('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_FOUNDLING_WHEEL', (0, 0, 1)),
                                               ('BUILDING_HZ_LYING_IN_HOSPITAL', (0, 1))]))],
  gp=('UNIT_GREAT_STATESMAN', 1), props=[('EDUCATION', 5)], flav=[('GROWTH', 5), ('CULTURE', 3)], nuke=False,
  tradition=True,
  summary='capstone: every Birthing House +1 happiness, every Foundling Wheel +1 culture, every Lying-in Hospital +1 '
          'research; +5 education, Great Statesman points, the Cradle\'s tradition for units trained here; needs 3 '
          'Birthing Houses, 2 Foundling Wheels and 2 Lying-in Hospitals (not scaled by map size)',
  pedia="In 1919 Eglantyne Jebb and her sister Dorothy Buxton founded a fund in London to feed the starving children of "
        "Central Europe after the war, and on 6 January 1920, with the support of the International Committee of the "
        "Red Cross, Jebb founded in Geneva the Union internationale de secours aux enfants, known in English as the "
        "International Save the Children Union, to join such relief bodies across the world. In 1923 its general "
        "assembly adopted the five short articles Jebb had drafted on the rights of the child, and in 1924 the League "
        "of Nations endorsed them as the Declaration of Geneva. The Union fed children in Russia during "
        "the famine of 1921 and 1922. In 1946 it merged into the International Union for Child Welfare.",
  strategy="The National Wonder of the Cradle: every Birthing House you own makes its city happier, every Foundling "
           "Wheel adds culture and every Lying-in Hospital research, and units trained here carry the Cradle's tradition. It needs "
           "several Birthing Houses, Foundling Wheels and Lying-in Hospitals.",
  icon='A simple round emblem of a mother bending over a child inside a ring of small linked hands. White, Geneva red '
       'and deep blue.',
  splash='Geneva in 1924: delegates in dark suits and a few women in hats leave a lakeside hall carrying a printed '
         'sheet of five short articles; on the quay below, relief workers load crates of milk tins and blankets marked '
         'for children onto a steamer, with the lake and snowy mountains behind. Grey stone, blue lake, white peaks '
         'and touches of red.')

# ------------------------------------------------------------------ Family Planning (Atomic)
B(key='HZ_FAMILY_PLANNING_CLINIC', kind='REG', name='Family Planning Clinic', tech=FP, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 1), gates=[('PrereqOrBuildings', blist(HOSPITAL_CHAIN))],
  eff=[('iHealth', 2), ('iHappiness', 1)], props=[('EDUCATION', 8), ('DISEASE', -5)],
  flav=[('GROWTH', 4), ('SCIENCE', 1)],
  summary='+2 health, +1 happiness, +8 education, -5 disease per turn; needs a Hospital or better',
  pedia="A family planning clinic gives advice and the means to space or limit births. The first opened as acts of "
        "protest: Margaret Sanger's in Brownsville in 1916 was closed by the police within days, and Marie Stopes' "
        "Mothers' Clinic opened in Holloway, London, on 17 March 1921, staffed by midwives and offering advice free to "
        "married women. After the Second World War governments took up the work. Clinics came to check the health of "
        "mothers and babies, test for disease and give advice on infertility as well, and spacing births by two years "
        "or more is linked to healthier mothers and children who survive more often. In many countries the clinic "
        "became the place where women first met a health service of their own.",
  strategy="Advice and care for mothers who choose when to have children make this city healthier, happier and better "
           "educated. It needs a Hospital or a better medical building.",
  icon='A small clinic doorway with a green cross sign and a mother holding a toddler\'s hand on the step. Mint green, '
       'white and warm brown.',
  splash=None)

# ------------------------------------------------------------------ Gerontology (Information)
B(key='HZ_GERIATRIC_WARD', kind='REG', name='Geriatric Ward', tech=GE, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 1), gates=[('PrereqOrBuildings', blist(HOSPITAL_CHAIN))],
  eff=[('iHealth', 2), ('iHappiness', 2), ('CommerceChanges', commerce(0, 3))], props=[('DISEASE', -10)],
  flav=[('GROWTH', 4), ('SCIENCE', 2)],
  summary='+2 health, +2 happiness, +3 research, -10 disease per turn; needs a Hospital or better',
  pedia="When Marjory Warren took over the old workhouse infirmary wards of the West Middlesex Hospital in 1935, she "
        "found hundreds of old people lying in bed with no diagnosis and no hope of leaving. She examined each of them, "
        "treated what could be treated, got them up and walking, and sent many home or to care that suited them; in "
        "1943 she argued in the medical press that every general hospital needed a department for the old. Her methods "
        "became geriatric medicine: a full assessment of body, mind and circumstances, rehabilitation by a team of "
        "doctors, nurses and therapists, and a plan for life after the ward. Britain's national health service made "
        "such wards common after 1948.",
  strategy="Care that gets the old back on their feet keeps this city healthier and happier, cuts disease and adds a "
           "little research. It needs a Hospital or a better medical building.",
  icon='A bright hospital ward with an old woman walking between parallel bars, a nurse beside her. Pale blue, white '
       'and warm yellow.',
  splash=None)

# ------------------------------------------------------------------ Spaceborn Childhood (Nanotech, orbital)
B(key='HZ_SPACEBORN_CRECHE', kind='REG', name='Spaceborn Creche', tech=SC, adv='ADVISOR_GROWTH', cats=ORBITAL,
  sizes=(1, 1, 1, 1), gates=[('PrereqInCityBuildings', blist(['BUILDING_HZ_SPIN_NURSERY']))],
  eff=[('iHappiness', 2), ('iHealth', 2)] + SPACE_GROWTH, props=[('EDUCATION', 15)],
  flav=[('GROWTH', 5), ('SCIENCE', 1)],
  summary='orbital cities: +2 happiness, +2 health, +15 education per turn; needs a Spin '
          'Nursery',
  pedia="Children born in a habitat would need a place to grow up in it: rooms in the outer, full-weight ring where "
        "they can run, climb and fall safely, daylight that keeps the rhythm of an Earth day, and teachers who know "
        "what a planet is only from pictures. The space-settlement studies of the 1970s already counted children among "
        "the residents and asked for play spaces and long views for them. A creche of this kind is extrapolation: no "
        "child has yet been born or raised off the Earth.",
  strategy="A place where children born in orbit can grow up makes an orbital city happier, healthier and better "
           "educated. It needs a Spin Nursery, and like every space building it "
           "cannot be bought with gold.",
  icon='A curved bright playroom on the rim of a spinning habitat, children climbing a soft frame under a long window '
       'full of stars. Warm white, soft orange and deep blue.',
  splash=None)

B(key='HZ_HABITAT_GAMETE_BANK', kind='REG', name='Habitat Gamete Bank', tech=SC, adv='ADVISOR_SCIENCE', cats=ORBITAL,
  sizes=(1, 1, 1, 1), gates=[],
  eff=[('iHealth', 3), ('CommerceChanges', commerce(0, 8))] + SPACE_GROWTH, props=[],
  flav=[('GROWTH', 4), ('SCIENCE', 3)],
  summary='orbital cities: +3 health, +8 research',
  pedia="A small closed population loses genetic variety from one generation to the next. Studies of the founding crews "
        "needed for long voyages have proposed carrying frozen sperm, eggs and embryos to widen the gene pool, and "
        "experiments have begun: freeze-dried mouse sperm kept for up to six years on the International Space Station "
        "gave healthy young on Earth. A habitat's gamete bank would store such cells shielded from radiation, with a "
        "clinic for couples who need help to conceive. It is an extrapolation of existing fertility medicine.",
  strategy="Stored cells and a fertility clinic keep an orbital city's families healthy and its gene pool wide, add "
           "research. Space buildings cannot be bought with gold.",
  icon='A row of frosted cylindrical cryogenic vials in a shielded steel rack, faint blue vapour rising. Steel grey, '
       'icy blue and white.',
  splash=None)

# ---------------------------------------------------------------- units (MB pattern: deep copy of a live unit + edits)
UNITS = [
    dict(t='UNIT_HZ_ACCOUCHEURS', name='Accoucheurs', src='UNIT_DR', tech=OB, combat=7, support=7,
         heal=(11, 1, 0, 0), disease=(-15, -5), upg=['UNIT_HZ_HEALTH_VISITORS'],
         prereq_or=['BUILDING_HZ_LYING_IN_HOSPITAL', 'BUILDING_DOCTORS_OFFICE', 'BUILDING_SURGEONS_OFFICE',
                    'BUILDING_MEDICAL_CLINIC', 'BUILDING_HEALTHCARE_MEGACOMPLEX'],
         art_src='ART_DEF_UNIT_DOCTOR', scale=1.0,
         diff='UNIT_DR (Doctor, live column 51) -> Type, texts, PrereqTech Obstetrics, iCost by the column median; '
              'BonusType Drugs dropped (hands and instruments, no medicines); PrereqOrBuildings + Lying-in Hospital; '
              'heal of people 13 -> 11, of animals 9 -> 0 (birth attendants, not farriers); city disease -10 -> -15, '
              'plot -5 unchanged; UnitUpgrades Surgeon -> Health Visitors (later column of the same thread)',
         pedia="Accoucheur, French for one who delivers, was the name of the man-midwife of the eighteenth century, a "
               "surgeon who attended births. In London the Scottish physician William Smellie, in practice there from "
               "1739, taught midwifery to some nine hundred pupils within ten years on an obstetric manikin of his own "
               "making, and he delivered poor women without fee if his pupils could watch. His Treatise of 1752 "
               "explained the mechanism of labour and the careful use of forceps. Accoucheurs worked in the new "
               "lying-in hospitals and among the rich, and their rivalry with midwives, who called them rash with "
               "instruments, lasted a century.",
         help="An early modern healer of mothers and children: keep it in a city to fight disease there, or with an army to "
              "tend the wounded a little. It needs a Lying-in Hospital or a doctor's office or better, and upgrades to "
              "Health Visitors.",
         brief='An eighteenth-century man in a powdered wig and dark coat carrying a leather instrument bag, walking up '
               'the steps of a poor brick house at night with a lantern. Dark blue, warm lantern gold and brick red.'),
    dict(t='UNIT_HZ_HEALTH_VISITORS', name='Health Visitors', src='UNIT_MEDIC', tech=CP, combat=8, support=6,
         heal=(10, 1, 0, 0), disease=(-30, -10), upg=['UNIT_MEDICAL_LAB_TECH'],
         prereq_or=['BUILDING_DOCTORS_OFFICE', 'BUILDING_SURGEONS_OFFICE', 'BUILDING_HOSPITAL',
                    'BUILDING_MEDICAL_CLINIC', 'BUILDING_HEALTHCARE_MEGACOMPLEX'],
         art_src='ART_DEF_UNIT_MEDIC', scale=1.0,
         diff='UNIT_MEDIC (Medic, live column 76) -> Type, texts, PrereqTech Child Protection, iCost by the column '
              'median; BonusType Pharmaceuticals dropped (advice and hygiene, no drugs); PrereqOrBuildings Hospital / '
              'Megacomplex -> doctor\'s office chain (home visiting needed no hospital); iCombat 10 -> 8, '
              'iNumHealSupport 9 -> 6, heal of people 17 -> 10, of animals 13 -> 0 (they visited homes, not fields); city '
              'disease -20 -> -30, plot -10 unchanged; UnitUpgrades Ambulance + Medical Lab Tech -> Medical Lab Tech only '
              '(Ambulance x79 may share the column of Child Protection)',
         pedia="In 1862 the Ladies' Sanitary Reform Association of Manchester and Salford began to pay working-class "
               "women to visit homes in the poorest streets, carrying carbolic soap and leaflets and teaching mothers "
               "how to keep a house clean and feed and nurse a baby. They are counted the first health visitors. As "
               "infant deaths became a national worry around 1900, towns employed trained women visitors, the law "
               "required births to be notified so that a visitor could call within days, and the health visitor "
               "became a public nurse of mothers and young children, weighing babies at clinics and in kitchens.",
         help="Industrial health workers who visit homes: keep them in a city to cut its disease sharply; they heal "
              "wounded soldiers only a little. They need a doctor's office or better, and upgrade to the Medical Lab "
              "Technician.",
         brief='A woman in a long dark coat and plain hat with a black bag, kneeling to weigh a baby on a small scale in '
               'a cramped Victorian kitchen while the mother watches. Dark navy, warm firelight and white linen.'),
]

# ---------------------------------------------------------------- re-home proposals
# tools\rehome_check.py does not know round-11 technologies yet ("unknown technology"): verdicts by hand (DECISIONS_R11 3;
# R8 acceptance -15 <= d <= +9; the draft's from / to give the window of the new technology's column).
REHOME = [
    # review r11-rev-t3: BUILDING_HZ_SPIN_NURSERY withdrawn - on the final plan Spin Gravity is new column 144 and
    # Spaceborn Childhood 166: d = +22 for an ordinary building (limit +9; rehome_check_r11 SAFE-LATER only)
    ('BUILDING_ORPHANAGE', 'building', 'TECH_CIVIL_SERVICE', FH,
     'A home for children without parents: the subject of Foundling Hospitals. Core Type: merge entry (Type + '
     'PrereqTech). rehome_check_r11 on the final plan (review): SAFE-LATER, nothing stranded; Foundling Hospitals '
     'at new column 55 (the ruling: 55 or earlier), Civil Service new 48: d = +7. '
     'Dependants: two core civics name it in building lists (CIV4CivicInfos.xml lines 13365, 13411 - bonuses, not '
     'gates), the Foundling Wheel (this batch, same technology) and batch IA\'s Protected Childhood (later); it keeps its '
     'obsolete link to High-Tech Cultural Enrichment. Player owns neither technology. Reject if a later plan moves '
     'Foundling Hospitals to 56 or later (d >= 10).'),
]

# ---------------------------------------------------------------- great people names (all dead; none in the game)
GP = [
    ('UNIT_DOCTOR', 'Soranus of Ephesus', 'Greek physician in Rome, fl. about AD 98-138; wrote the Gynaecology, the ancient handbook of midwifery'),
    ('UNIT_DOCTOR', 'Louise Bourgeois', 'French royal midwife, 1563-1636; delivered the children of Marie de Medici, Observations (1609)'),
    ('UNIT_DOCTOR', 'Bartholomew Mosse', 'Irish surgeon and man-midwife, 1712-1759; founded the Dublin lying-in hospital (Rotunda), 1745'),
    ('UNIT_DOCTOR', 'William Smellie', 'Scottish obstetrician, 1697-1763; A Treatise on the Theory and Practice of Midwifery (1752)'),
    ('UNIT_DOCTOR', 'Angelique du Coudray', 'French midwife, 1712-1794; taught midwives across France with her birthing machine'),
    ('UNIT_MERCHANT', 'Thomas Coram', 'English sea captain and shipwright, about 1668-1751; founded the Foundling Hospital of London (1739)'),
    ('UNIT_SCIENTIST', 'Johann Heinrich Pestalozzi', 'Swiss educator, 1746-1827; cared for war orphans at Stans (1799)'),
    ('UNIT_GREAT_STATESMAN', 'Eglantyne Jebb', 'British relief organiser, 1876-1928; drafted the Declaration of the Rights of the Child (1923)'),
    ('UNIT_ARTIST', 'Janusz Korczak', 'Polish-Jewish paediatrician and writer, 1878-1942; Dom Sierot orphans\' home in Warsaw'),
    ('UNIT_DOCTOR', 'Aletta Jacobs', 'Dutch physician, 1854-1929; contraceptive advice for poor women in Amsterdam from 1882'),
    ('UNIT_SCIENTIST', 'Marie Stopes', 'British palaeobotanist and birth-control campaigner, 1880-1958; Mothers\' Clinic, London (1921)'),
    ('UNIT_DOCTOR', 'Marjory Warren', 'British physician, 1897-1960; founder of geriatric medicine at the West Middlesex Hospital (1935)'),
]

HINTS = [
    "The International Union for Child Relief, the Cradle's capstone, needs Birthing Houses, Foundling Wheels and "
    "Lying-in Hospitals in your realm and makes every one of them pay off; units trained in its city carry the "
    "Cradle's tradition.",
    "Almost every building of the Cradle makes its city grow faster: stack the Birthing House, the Foundling Wheel and "
    "the Lying-in Hospital in a city you want to grow big, and add a wonder of the thread on top.",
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


# ---------------------------------------------------------------- units (gen_mb.py helpers)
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


def drop(el, *tags):
    for tag in tags:
        c = child(el, tag)
        if c is None:
            raise KeyError('cannot drop <%s>: not present' % tag)
        el.remove(c)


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
    drop(u, 'BonusType')
    put(u, 'PrereqOrBuildings', X('<PrereqOrBuildings>%s</PrereqOrBuildings>' % ''.join(
        '<BuildingType>%s</BuildingType>' % b for b in r['prereq_or'])))
    put(u, 'UnitUpgrades', X('<UnitUpgrades>%s</UnitUpgrades>' % ''.join('<UnitType>%s</UnitType>' % x for x in r['upg'])))
    put(u, 'iCost', unit_cost(r['tech']))
    put(u, 'iCombat', r['combat'])
    put(u, 'iNumHealSupport', r['support'])
    nums = [x for x in child(u, 'HealUnitCombatTypes').iter() if ln(x) in ('iHeal', 'iAdjacentHeal')]
    assert len(nums) == 4, nums
    for x, v in zip(nums, r['heal']):
        x.text = str(v)
    amts = [x for x in child(u, 'PropertyManipulators').iter() if ln(x) == 'iAmountPerTurn']
    assert len(amts) == 2
    amts[0].text, amts[1].text = str(r['disease'][0]), str(r['disease'][1])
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
    return sorted(PLAN_RD, key=lambda x: PLAN_RD[x]['x'])


def text_entries():
    out = []
    for t in tech_order():
        adv, fl, effx, qs, pedia, quote, strat, icon = TECHS[t]
        base = 'TXT_KEY_' + t
        out += [(base, PLAN_RD[t]['name']), (base + '_PEDIA', pedia), (base + '_QUOTE', quote), (base + '_STRATEGY', strat)]
    for e in SPEC:
        t = 'TXT_KEY_BUILDING_' + e['key']
        out += [(t, e['name']), (t + '_PEDIA', e['pedia']), (t + '_STRATEGY', e['strategy'])]
    for r in UNITS:
        out += [('TXT_KEY_' + r['t'], r['name']), ('TXT_KEY_%s_PEDIA' % r['t'], r['pedia']),
                ('TXT_KEY_%s_HELP' % r['t'], r['help'])]
    return out


def main():
    missing = [t for t in PLAN_RD if t not in TECHS] + [t for t in TECHS if t not in PLAN_RD]
    if missing:
        sys.exit('techs not matching the plan (%s): %s - move the content of a dropped technology to its neighbour'
                 % (PLAN_SOURCE, missing))
    if USE_TRADITION and not TRADITION_KNOWN:
        print('TRADITION PENDING: PROMOTION_HZ_TRADITION_%s is not defined yet (batch NA); the capstone carries no '
              'FreePromoTypes block until it is - re-run this generator after NA is staged' % THREAD)
    for t in PROVISIONAL:
        print('PROVISIONAL: %s (cost_col %d = middle of the live %s technologies)' % (t, PLAN_RD[t]['cost_col'],
                                                                                    PLAN_RD[t]['era']))
    n = dict((k, sum(1 for e in SPEC if e['kind'] == k)) for k in ('REG', 'WW', 'NW'))
    xml = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch RD (round 11 "Grandeur", thread "the Cradle"): family, childhood and population - '
           '%d ordinary buildings (%d of them for orbital cities), %d World Wonders, %d National Wonder. Generated by '
           'HorizonsDev/staging/RD/_work/gen_rd.py -->' % (n['REG'], sum(1 for e in SPEC if is_space(e)), n['WW'], n['NW']),
           '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">',
           '\t<BuildingInfos>']
    for e in SPEC:
        xml += building_xml(e)
    xml += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    write(os.path.join(RD, 'Modules', 'Horizons', 'Horizons_RD_CIV4BuildingInfos.xml'), '\n'.join(xml))

    live_units, live_arts = load_live('UnitInfo'), load_live('UnitArtInfo')
    built = [(r, build_unit(r, live_units)) for r in UNITS]
    out = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch RD (round 11, the Cradle): two healer units of the cities. Each is a clone of a '
           'live unit with a short list of edits; generated by HorizonsDev/staging/RD/_work/gen_rd.py -->',
           '<Civ4UnitInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4UnitSchema.xml">', '\t<UnitInfos>']
    for r, u in built:
        out.append('\t\t<!-- %s: clone of %s -->' % (r['name'], r['src']))
        ser(u, 2, out)
    out += ['\t</UnitInfos>', '</Civ4UnitInfos>', '']
    write(os.path.join(RD, 'Modules', 'Horizons', 'Horizons_RD_CIV4UnitInfos.xml'), '\n'.join(out))

    out = ['<?xml version="1.0" encoding="utf-8"?>',
           '<!-- Horizons module, batch RD: unit art defines. Every model, animation and shadow is an existing one; only '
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
    write(os.path.join(RD, 'Modules', 'Horizons', 'Horizons_RD_CIV4ArtDefines_Unit.xml'), '\n'.join(out))

    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, v in text_entries():
        txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % esc(v), '\t</TEXT>']
    txt += ['</Civ4GameText>', '']
    write(os.path.join(RD, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_RD_CIV4GameText.xml'), '\n'.join(txt))

    rows = ['type\tadvisor\tflavors\teffects\tquote_source']
    for t in tech_order():
        adv, fl, effx, qs = TECHS[t][:4]
        rows.append('\t'.join((t, adv, fl, effx, qs)))
    write(os.path.join(RD, 'techs_RD.tsv'), '\n'.join(rows) + '\n')

    art = ['id\tkind\tsubject\tbrief']
    for t in tech_order():
        art.append('\t'.join(('hz_tech_' + t[len('TECH_HZ_'):].lower(), 'icon', PLAN_RD[t]['name'] + ' (technology)',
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
    write(os.path.join(RD, 'art_RD.tsv'), '\n'.join(art) + '\n')

    rh = ['type\tkind\told_tech\tnew_tech\twhy'] + ['\t'.join(r) for r in REHOME]
    write(os.path.join(RD, 'rehome_RD.tsv'), '\n'.join(rh) + '\n')
    gp = ['unit\tname\tnote'] + ['\t'.join(r) for r in GP]
    write(os.path.join(RD, 'gp_names_RD.tsv'), '\n'.join(gp) + '\n')
    write(os.path.join(RD, 'hints_RD.json'), json.dumps(HINTS, indent=2) + '\n')

    print('plan source: %s; written: %d buildings (%s), %d units, %d text entries, %d art rows, %d re-homes, %d great-'
          'people names, %d hints; USE_TRADITION=%s'
          % (PLAN_SOURCE, len(SPEC), ', '.join('%s %d' % kv for kv in sorted(n.items())), len(UNITS), len(text_entries()),
             len(art) - 1, len(REHOME), len(GP), len(HINTS), USE_TRADITION))
    for e in SPEC:
        print('  %-3s %-30s %-28s %6d  %s' % (e['kind'], e['key'], e['tech'], cost(e['tech'], e['kind']), e['summary']))
    for r in UNITS:
        print('  UNI %-30s %-28s %6d  clone of %s' % (r['t'], r['tech'], unit_cost(r['tech']), r['src']))


if __name__ == '__main__':
    main()
