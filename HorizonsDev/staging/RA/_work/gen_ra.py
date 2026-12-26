# -*- coding: ascii -*-
"""Generator for Horizons batch RA (round 11 "Grandeur"): the thread "the Alms" - charity and welfare.

    python gen_ra.py

ONE table (the data section below) holds every name, number and text of the batch. It writes:
  Modules\\Horizons\\Horizons_RA_CIV4BuildingInfos.xml        ordinary buildings (Earth and orbital), World Wonders, capstone
  XML\\GameText\\Modules\\Horizons\\Horizons_RA_CIV4GameText.xml   buildings and the four texts of each technology
  techs_RA.tsv, art_RA.tsv, rehome_RA.tsv, gp_names_RA.tsv, hints_RA.json
Edit here and re-run; never hand-edit the generated files. notes_RA.md is written by hand.

No units: the thread has no honest unit of its own (notes_RA.md, "Units").

Prices (ROUND11_GUIDE 4.2): read from content\\r11\\TECH_PLAN_R11.tsv (rows of round 11, thread RA) every run; a
technology not yet in the plan gets a PROVISIONAL cost_col = the middle cost_col of the live technologies of its draft
era, and one line "PROVISIONAL: <type>" is printed for it. (Pattern and helpers: staging\\RD\\_work\\gen_rd.py.)

Switch: USE_TRADITION - the capstone's free promotion PROMOTION_HZ_TRADITION_ALMS (batch NA writes the promotion).
"""
import io, json, os, re, statistics, sys

USE_TRADITION = True     # wanted; switched off automatically below while no staged / installed file defines the promotion

HERE = os.path.dirname(os.path.abspath(__file__))
RA = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(RA))
MOD = os.path.dirname(HZ)
R11 = os.path.join(HZ, 'content', 'r11')
PLAN = os.path.join(R11, 'TECH_PLAN_R11.tsv')
DRAFT = os.path.join(R11, 'TECH_DRAFT_R11.tsv')
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs_r11_installed.json'), encoding='utf-8'))
COST_BASE = dict((int(k), v) for k, v in R['cost_base'].items())
EARTH = ['MAPCATEGORY_EARTH']
ORBITAL = ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_SOLAR_SYSTEM']    # "orbital building" of ROUND9_GUIDE 2
MULT = {'REG': 1, 'NW': 2, 'WW': 6}
THREAD = 'ALMS'
BATCH = 'RA'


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

    A technology with a round-11 row of thread RA in TECH_PLAN_R11.tsv takes the plan's values (state 'plan'); one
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
        elif r.get('priority') == 'must':
            e = era_key(r['era'])
            rows[t] = dict(name=r['name'], era=e, cost_col=prov[e], x=float(prov[e]), state='draft',
                           orp=r.get('from', ''), andp=r.get('also', ''), req=r.get('to', ''))
            provisional.append(t)
    src = 'plan' if not provisional else ('draft' if len(provisional) == len(rows) else 'plan + draft')
    return rows, provisional, src


PLAN_RA, PROVISIONAL, PLAN_SOURCE = plan_rows()


def tradition_known():
    """PROMOTION_HZ_TRADITION_ALMS is written by batch NA (guide 3.1); emit the block only once a file defines it."""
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
    return COST_BASE[PLAN_RA[tech]['cost_col']] * MULT[kind]


# ------------------------------------------------------------------ XML value helpers (CO / RD pattern)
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


AG, PE, PR, MA, PH, WS, LS = ('TECH_HZ_ALMSGIVING', 'TECH_HZ_PIOUS_ENDOWMENTS', 'TECH_HZ_POOR_RELIEF',
                              'TECH_HZ_MUTUAL_AID', 'TECH_HZ_PHILANTHROPY', 'TECH_HZ_WELFARE_STATE',
                              'TECH_HZ_LIFE_SUPPORT_RIGHTS')

CHARITY_EARLY = ['BUILDING_HZ_COMMUNITY_CHEST', 'BUILDING_HZ_IMARET', 'BUILDING_ALMSHOUSE']

# ====================================================================================== THE TABLE
# ---------------------------------------------------------------- technologies
# type: (advisor, flavors, effect, quote_source, pedia, quote, strategy, icon brief)
TECHS = {}
TECHS[AG] = (
    'ADVISOR_RELIGION', 'FLAVOR_RELIGION:4;FLAVOR_GROWTH:3;FLAVOR_CULTURE:1', 'iHappiness:1',
    'Deuteronomy 15:11, King James Version (1611)',
    "Every great faith made giving to the poor a duty, and then built institutions to carry the duty out. Jewish law "
    "left the corners of the field and the gleanings to the poor, and the Mishnah, compiled about AD 200, describes "
    "two communal funds: the tamchui, a charity dish of food for the poor passing through, and the kuppah, a "
    "fund for the town's own poor. In India the Maurya emperor Ashoka, in the third century BC, had wells dug, "
    "trees planted along the roads and medical care provided for people and animals, and Buddhist teaching counted dana, generous "
    "giving, as the first of the perfections; lay families filled the monks' alms bowls every morning. Early Christians "
    "brought their gifts to the bishop, who kept them for widows, orphans, the sick and strangers, and about AD 370 "
    "Basil of Caesarea built a whole quarter of poorhouses and sickrooms outside his city. In the seventh century the "
    "Quran made zakat, a yearly levy on wealth for the poor and needy, one of the pillars of Islam.",
    '"Thou shalt open thine hand wide unto thy brother, to thy poor, and to thy needy, in thy land." '
    '- The Book of Deuteronomy',
    "Almsgiving brings the Community Chest, which makes a city happier and safer for a little gold, and the Pillars of "
    "Ashoka.",
    'A simple round wooden alms bowl held out in two cupped hands, a few grains of rice and a coin in it. Warm wood '
    'brown, saffron and soft gold.')
TECHS[PE] = (
    'ADVISOR_RELIGION', 'FLAVOR_RELIGION:3;FLAVOR_GOLD:3;FLAVOR_CULTURE:2', '',
    'Sahih al-Bukhari, the hadith of Umar\'s land at Khaybar, in the English wording quoted by Wikipedia "Waqf" (read '
    '2026-11-28)',
    "A gift of alms is spent once; an endowment gives for ever. Islamic law developed the waqf, a word that means "
    "holding still: property, most often land, shops or baths, set aside so that it could never be sold or inherited, "
    "whose income an administrator paid out for the purpose the founder had named. Tradition traces the first to a "
    "grove of date palms in Medina; the oldest dated deeds are of the ninth century. Waqfs paid for mosques and "
    "schools, fountains and roadside inns, public kitchens and hospitals, and the great foundations of the Ottoman "
    "sultans fed thousands each day. In China the statesman Fan Zhongyan set aside fields near Suzhou "
    "as a charitable estate whose rents fed, clothed, married and buried the poorer members of his lineage. "
    "Christian founders endowed hospitals, almshouses and chapels where masses were sung for their souls, and the "
    "colleges of Oxford and Cambridge, from Merton in the 1260s, were endowments too. In England the chancellor's court came "
    "to enforce the trust, by which property held by one person served the benefit of others; whether the trust "
    "borrowed from the waqf is still argued among historians.",
    '"If you like, make the property inalienable and give the profit from it to charity." - The Prophet Muhammad to '
    'Umar ibn al-Khattab, Sahih al-Bukhari',
    "Pious Endowments bring the Imaret, a public kitchen that makes a city healthier and happier, and the Fuggerei.",
    'A heavy parchment deed with a large hanging wax seal on a cord, beside a small stone fountain. Parchment cream, '
    'deep red wax and turquoise tile blue.')
TECHS[PR] = (
    'ADVISOR_GROWTH', 'FLAVOR_GROWTH:3;FLAVOR_GOLD:3;FLAVOR_RELIGION:1', '',
    'James Boswell, The Life of Samuel Johnson (1791), entry for 1770 (vol. II, p. 182 in the edition cited by '
    'Wikiquote "Samuel Johnson", read 2026-11-28)',
    "In the sixteenth century the towns and states of Europe took relief out of the hands of private almsgivers. "
    "Franciscan preachers persuaded Perugia to found the first monte di pieta in 1462, a public pawn bank that lent to "
    "the poor at low interest. In 1523 the Saxon town of Leisnig, with Martin Luther's support, put the income of its "
    "churches into a common chest for the poor, and the humanist Juan Luis Vives, writing for the city of Bruges, argued in On the Relief of the Poor that a city "
    "should register its poor, help those who could not work and find work for those who could. England's Poor Relief "
    "Act of 1601 made every parish raise a poor rate from its householders, collected and spent by its overseers of the "
    "poor, a system that lasted more than two centuries. Its cost, its workhouses and its rules about which parish owed a pauper relief made "
    "poverty a public question for economists and for the first statisticians.",
    '"A decent provision for the poor is the true test of civilization." - Samuel Johnson',
    "Poor Relief brings the Monte di Pieta, a pawn bank of the poor that makes a city happier and safer, and the Bara "
    "Imambara.",
    'A heavy iron-bound wooden chest with four different padlocks on its front, a slot in the lid. Dark oak, black iron '
    'and brass.')
TECHS[MA] = (
    'ADVISOR_GROWTH', 'FLAVOR_GROWTH:4;FLAVOR_GOLD:2;FLAVOR_PRODUCTION:1', 'iHealth:1',
    'Title page of Peter Kropotkin, Mutual Aid: A Factor of Evolution (London, Heinemann, 1902) - an epigraph from a '
    'primary document (Wikipedia "Mutual Aid: A Factor of Evolution", read 2026-11-28)',
    "Working people who could not afford to fall ill, or to be buried as paupers, insured one another. Members of a "
    "friendly society paid a few pence each week into a common box and drew from it when sickness kept them from work, "
    "and the society paid for a decent funeral; meetings were often held in a public house, with a feast once a year. "
    "British law began to protect registered societies at the end of the eighteenth century, and in the nineteenth "
    "century they grew into national orders with branches in every town. The first building society met in Birmingham in 1775 so that its members could build houses; "
    "the Rochdale Pioneers opened their cooperative shop in 1844; Hermann Schulze-Delitzsch founded credit societies "
    "for craftsmen from 1850 and Friedrich Wilhelm Raiffeisen for farmers from 1864. Burial societies, benevolent "
    "associations of immigrants and the mutual aid societies of free Black Americans did the same work in other lands. "
    "Many early trade unions grew out of such benefit clubs and kept their sick and burial funds, and the geographer "
    "Peter Kropotkin gave the idea its name in a book of 1902.",
    '"Mutual Aid: A Factor of Evolution." - Title of Peter Kropotkin\'s book, 1902',
    "Mutual Aid brings the Friendly Society Hall, which keeps a city healthier, happier and safer.",
    'A painted silk society banner on two poles, with two clasped hands in a wreath at its centre. Crimson, gold and '
    'cream.')
TECHS[PH] = (
    'ADVISOR_CULTURE', 'FLAVOR_GOLD:3;FLAVOR_CULTURE:3;FLAVOR_SCIENCE:2', '',
    'Andrew Carnegie, "Wealth", North American Review vol. 148 no. 391, June 1889, pp. 653-665 (later called The Gospel '
    'of Wealth), p. 664 - verified by the reviewer on Wikiquote "Andrew Carnegie" 2026-11-28',
    "Some of the great industrial fortunes of the nineteenth century were turned into foundations for the public good. "
    "The American banker George Peabody gave a fund in 1862 to build decent homes for the working poor of London. "
    "Andrew Carnegie argued in his essay Wealth, in 1889, that a rich man should give his surplus away during his own "
    "lifetime, and he paid for about two and a half thousand public library buildings and for institutions of science, "
    "teaching and peace. Alfred Nobel left his fortune to fund prizes first awarded in 1901, and the Rockefeller "
    "Foundation, chartered in 1913, financed medical schools, campaigns against hookworm and yellow fever, research "
    "of every kind and, from the 1940s, a programme in Mexico that bred new high-yielding crops. Settlement houses carried "
    "the same spirit into the slums, where university men and women lived as neighbours of the poor. From the first, "
    "critics asked whether gifts on such a scale gave private fortunes too much say over public life.",
    '"The man who dies thus rich dies disgraced." - Andrew Carnegie',
    "Philanthropy brings the Settlement House, which makes a poor district happier, safer and better taught, and Hull "
    "House.",
    'A stone library doorway under a lamp, with an open book carved in the pediment above it. Warm sandstone, lamplight '
    'gold and dark green.')
TECHS[WS] = (
    'ADVISOR_GROWTH', 'FLAVOR_GROWTH:4;FLAVOR_GOLD:2;FLAVOR_CULTURE:2', '',
    'Social Insurance and Allied Services, report by Sir William Beveridge (London, HMSO, Cmd. 6404, 1942), part 1, '
    'paragraph 8 (wording as Wikiquote "William Beveridge", read 2026-11-28)',
    "In the twentieth century the state itself undertook to protect every citizen against the common risks of life. "
    "Germany had insured its workers against sickness, accident and old age since the 1880s. In 1928 the Swedish "
    "Social Democrat Per Albin Hansson described the nation as a people's home, folkhemmet, in which no one should be "
    "a stepchild; the United States passed its Social Security Act in 1935 and New Zealand its own in 1938. In wartime "
    "Britain the economist William Beveridge reported on social insurance at the end of 1942, naming five giants that "
    "barred the road to a better society, Want, Disease, Ignorance, Squalor and Idleness, and his report became a best "
    "seller. After the war Britain introduced national insurance for all and, on 5 July 1948, a National Health Service "
    "free at the point of use. The Universal Declaration of Human Rights, adopted the same year, named social security "
    "and a standard of living adequate for health as rights of everyone.",
    '"Want is one only of five giants on the road of reconstruction and in some ways the easiest to attack. The others '
    'are Disease, Ignorance, Squalor and Idleness." - William Beveridge',
    "The Welfare State brings the Social Security Office, which makes a city happier, healthier and safer at a cost in "
    "gold, and the Beveridge Committee, the National Wonder of the Alms.",
    'A plain buff paper pension book lying open beside a rubber stamp and a stack of coins. Buff, ink blue and silver.')
TECHS[LS] = (
    'ADVISOR_GROWTH', 'FLAVOR_GROWTH:4;FLAVOR_SCIENCE:2;FLAVOR_CULTURE:1', '',
    'Universal Declaration of Human Rights, Article 3 (UN General Assembly resolution 217 A, 10 December 1948) - an '
    'epigraph from a primary document',
    "On Earth the air is free and nobody can turn it off. In a sealed habitat air, water, warmth and pressure are made "
    "by machines that someone owns and runs, and whoever controls them holds every resident's life in hand. The "
    "astrobiologist Charles Cockell argued from 2008 on, in essays and in his book Extraterrestrial Liberty, that this "
    "is the deepest threat to freedom beyond the Earth, and that a free society in space must secure the means of life "
    "before any other right. The space-settlement studies of the 1970s had already budgeted the oxygen, water and food "
    "each person needs. The guarantees proposed in this spirit are sober ones: supply that no administrator may cut as "
    "a punishment or for debt, metering open to inspection, reserves held in common, and bodies independent of the "
    "operators to hear complaints. Life-Support Rights is the step that writes such guarantees into the founding law of "
    "a habitat, so that the oldest duty of almsgiving, to keep a neighbour alive, becomes a right that no one has to "
    "beg for.",
    '"Everyone has the right to life, liberty and security of person." - Universal Declaration of Human Rights',
    "Life-Support Rights brings two offices for orbital cities that make them healthier, happier and safer.",
    'A clear breathing mask with a small green valve, resting on an open charter page inside a curved habitat window. '
    'Clear glass, leaf green and starry deep blue.')

# ---------------------------------------------------------------- buildings
SPEC = []


def B(**k):
    SPEC.append(k)


# ------------------------------------------------------------------ Almsgiving (Classical)
B(key='HZ_COMMUNITY_CHEST', kind='REG', name='Community Chest', tech=AG, adv='ADVISOR_RELIGION',
  sizes=(1, 1, 1, 1), gates=[],
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(-1))], props=[('CRIME', -3)],
  flav=[('RELIGION', 2), ('GROWTH', 2)],
  summary='+1 happiness, -1 gold, -3 crime per turn',
  pedia="Wherever charity became the duty of a whole community it needed a common purse and hands that could be "
        "trusted with it. In the Jewish towns of the Mishnah's time the kuppah, the communal fund for the town's poor, "
        "was collected by two officers and given out by three, so that no one person could be suspected of keeping it. "
        "The first Christian congregations brought their gifts to the bishop on Sundays, and he kept them for widows "
        "and orphans, the sick, prisoners and strangers. Buddhist lay people gave food and cloth to the monastic "
        "community, which shared what it received, and Muslim communities gathered zakat to be paid out to the kinds "
        "of people the Quran names. The chest itself was often a strong box with several locks, each key held by a "
        "different officer.",
  strategy="A common fund for the poor makes this city happier and keeps crime down for a little gold. Several "
           "Community Chests are needed for the Beveridge Committee.",
  icon='A small sturdy wooden chest with iron bands, three padlocks and a coin slot in its lid, set on a stone step. '
       'Warm oak, black iron and pale stone.',
  splash=None)

B(key='HZ_PILLARS_OF_ASHOKA', kind='WW', name='Pillars of Ashoka', tech=AG, adv='ADVISOR_RELIGION',
  sizes=(2, 0, 1, 2), gates=[pop_gate(4), ('PrereqInCityBuildings', blist(['BUILDING_HZ_COMMUNITY_CHEST']))],
  eff=[('CommerceChanges', commerce(0, 0, 3))] + culture_doubling() +
      [('iHappiness', 1), ('iAreaHealth', 1)],
  gp=('UNIT_PROPHET', 2), props=[('TOURISM', 2)], flav=[('RELIGION', 4), ('CULTURE', 3), ('GROWTH', 3)], nuke=True,
  summary='+3 culture (doubles), +1 happiness, +1 health in every city of the continent, Great Prophet points; needs pop '
          '5 and a Community Chest',
  pedia="The Maurya emperor Ashoka, who ruled most of the Indian subcontinent in the third century BC, turned after the "
        "bloody conquest of Kalinga to the teaching he called dhamma, and had it carved on rocks and on tall pillars "
        "across his realm. The edicts announce his works of welfare: two kinds of medical treatment, for people and "
        "for animals, healing herbs and roots planted wherever they were lacking, banyan trees and mango groves "
        "planted along the roads for shade, wells dug and many watering places made for travellers and beasts. Above "
        "every other gift they praise the gift of the dhamma itself. The pillars, single shafts of polished sandstone "
        "twelve to fifteen metres high and up to fifty tonnes in weight, were crowned with carved animals; twenty "
        "survive, and the lion capital found at Sarnath became the state emblem of India in 1950.",
  strategy="The edict pillars of a king who made welfare his policy bring lasting culture and Great Prophets, make this "
           "city happier and keep every city of the continent healthier. It needs a Community Chest.",
  icon='A tall slender polished sandstone column crowned by four seated lions back to back on a round abacus. Polished '
       'cream sandstone, warm gold and sky blue.',
  splash='A road in the Gangetic plain in the third century BC: a tall polished sandstone pillar crowned with lions '
         'rises beside a stone well and a shady banyan tree; travellers rest in an open rest house, a woman draws '
         'water, an ox drinks from a trough and a monk with an alms bowl walks past. Gleaming cream stone, deep green '
         'leaves, ochre earth and a hazy golden sky.')

# ------------------------------------------------------------------ Pious Endowments (Medieval)
B(key='HZ_IMARET', kind='REG', name='Imaret', tech=PE, adv='ADVISOR_RELIGION',
  sizes=(1, 1, 1, 1), gates=[],
  eff=[('iHealth', 1), ('iHappiness', 1), ('CommerceChanges', commerce(-1, 0, 1))], props=[('CRIME', -3)],
  flav=[('RELIGION', 3), ('GROWTH', 2), ('CULTURE', 1)],
  summary='+1 health, +1 happiness, +1 culture, -1 gold, -3 crime per turn',
  pedia="An imaret was the public kitchen of an Ottoman pious foundation. It usually stood within a complex built "
        "round a mosque that could also hold schools, a hospital, baths and an inn for travellers, all paid for by the "
        "income of the founder's waqf: shops, baths and villages given up for good. It gave out soup and bread free to "
        "the people the foundation deed named, the complex's own staff, students and guests and the poor of the "
        "quarter. The kitchen that Hurrem Sultan, wife of Suleyman the Magnificent, endowed in Jerusalem in 1552 was "
        "said to feed at least five hundred people twice a day, and was still at work under British rule nearly four "
        "centuries later. From the fourteenth century to the nineteenth such kitchens fed towns across the empire.",
  strategy="A public kitchen paid for by an endowment makes this city healthier and happier and adds a little culture "
           "for a little gold.",
  icon='A low stone kitchen building with a row of small lead domes and a tall chimney, steam rising, beside a mosque '
       'courtyard. Pale limestone, lead grey and warm copper.',
  splash=None)

B(key='HZ_FUGGEREI', kind='WW', name='Fuggerei', tech=PE, adv='ADVISOR_GROWTH',
  sizes=(2, 0, 1, 2), gates=[pop_gate(5), ('bRiver', 1), ('PrereqOrBuildings', blist(CHARITY_EARLY))],
  eff=[('CommerceChanges', commerce(0, 0, 3))] + culture_doubling() +
      [('iHappiness', 3), ('iHealth', 1)],
  gp=('UNIT_MERCHANT', 2), props=[('CRIME', -10), ('TOURISM', 2)], flav=[('GROWTH', 4), ('GOLD', 3), ('CULTURE', 2)],
  nuke=True,
  summary='+3 culture (doubles), +3 happiness, +1 health, -10 crime per turn, Great Merchant points; needs pop 6, a '
          'river and a Community Chest, Imaret or Almshouse',
  pedia="In 1516 Jakob Fugger of Augsburg, the richest merchant banker of his age, founded a walled settlement of "
        "small houses for needy citizens of the town, and he endowed a charitable trust to keep it for ever. By 1523 "
        "fifty-two houses stood, built under the architect Thomas Krebs; a church followed in 1582, and the Fuggerei "
        "has grown to sixty-seven houses with a hundred and forty-seven flats. The rent has stayed at one Rhenish "
        "guilder a year, today 88 euro cents, and the residents say three prayers a day, the Lord's Prayer, the Hail "
        "Mary and the Creed, for the founder's family. Mozart's great-grandfather, a mason, lived there. Heavily "
        "damaged by bombing in the Second World War and rebuilt in its old style, it is still kept by the Fugger "
        "trust and is counted the oldest social housing complex in use.",
  strategy="The oldest working social housing estate makes this city happier, healthier and safer and brings lasting "
           "culture and Great Merchants. It needs a river and a Community Chest, an Imaret or an Almshouse.",
  icon='A quiet lane of identical two-storey ochre houses with steep tiled roofs and green doors, a wall gate at its '
       'end. Ochre yellow, terracotta red and dark green.',
  splash='Augsburg in the 1520s: a quiet lane of identical two-storey houses with ochre walls, steep red roofs and '
         'green doors runs to a small gabled church; an old couple sit on a bench by a fountain, a woman carries a '
         'basket home, and at the arched gate a gatekeeper with keys watches the evening fall. Ochre, terracotta, '
         'green and soft golden light.')

# ------------------------------------------------------------------ Poor Relief (Renaissance)
B(key='HZ_MONTE_DI_PIETA', kind='REG', name='Monte di Pieta', tech=PR, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1), gates=[],
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(1))], props=[('CRIME', -5)],
  flav=[('GOLD', 3), ('GROWTH', 2)],
  summary='+1 happiness, +1 gold, -5 crime per turn',
  pedia="A monte di pieta, a mount of piety, was a charitable pawn bank. Franciscan friars who preached against the "
        "interest charged by moneylenders persuaded the city of Perugia to found the first in 1462, and within a few "
        "decades there were dozens across Italy. Gifts formed the mount, the fund. A poor borrower left a cloak, a "
        "tool or a ring as a pledge and received about two thirds of its value for up to a year, paying only enough "
        "interest to keep the house running; pledges that were not redeemed were sold. The Fifth Lateran Council declared the "
        "monti lawful in 1515, after a long dispute over whether any interest was usury, and the institution spread "
        "to Spain, France, the Low Countries and the Americas. Some later grew into public savings banks.",
  strategy="Cheap loans against pledges keep the poor of this city out of the moneylenders' hands, making it happier "
           "and safer and earning a little gold.",
  icon='A wooden pawn counter with a bundled cloak, a ring and a brass tag on it, under a carved green mound with a '
       'cross above. Dark wood, deep green and brass.',
  splash=None)

B(key='HZ_BARA_IMAMBARA', kind='WW', name='Bara Imambara', tech=PR, adv='ADVISOR_CULTURE',
  sizes=(2, 0, 1, 2),
  gates=[pop_gate(6), ('bRiver', 1), ('PrereqOrBuildings', blist(CHARITY_EARLY + ['BUILDING_HZ_MONTE_DI_PIETA']))],
  eff=[('CommerceChanges', commerce(0, 0, 4))] + culture_doubling() +
      [('iHappiness', 3)],      # review r11-rev-t3: iAreaHappiness 1 removed (2.08 x -> 1.19 x the Renaissance median)
  gp=('UNIT_GREAT_ENGINEER', 2), props=[('TOURISM', 3)], flav=[('CULTURE', 4), ('GROWTH', 3), ('RELIGION', 2)],
  nuke=True,
  summary='+4 culture (doubles), +3 happiness, Great Engineer points; '
          'needs pop 7, a river and a Community Chest, Imaret, Almshouse or Monte di Pieta',
  pedia="In the famine years of the 1780s the Nawab Asaf-ud-Daula raised a vast building in his capital, Lucknow, "
        "to give work and wages to his hungry subjects for as long as the famine lasted; it was finished in 1784. The "
        "Bara Imambara is a great hall in which Shia Muslims gather to mourn the martyrdom of Imam Husain in the month "
        "of Muharram. Its central hall, some fifty metres long and over fifteen high, has no beams to carry its "
        "vaulted roof, and above it runs the Bhul Bhulaiya, a maze of passages with hundreds of identical doorways. "
        "Tradition says that common people built by day while nobles, ashamed to be seen in need, worked by night "
        "pulling part of it down again, so that the work and the wages would go on. Kifayatullah, the Delhi "
        "architect who won the commission, lies buried in the hall.",
  strategy="A great relief work of a famine year brings lasting culture and Great Engineers, makes this city "
           "much happier. It needs a river and a charity building.",
  icon='A long cream arched hall front with small domed kiosks along the roofline and a fish-crowned gateway before it. '
       'Cream lime plaster, pale gold and sky blue.',
  splash='Lucknow in the early 1780s: the long arched front of the Bara Imambara rises beside the Gomti river, still covered in '
         'bamboo scaffolding; hundreds of labourers carry baskets of brick and lime up ramps, and by torchlight at one '
         'corner a few richly dressed men work with their faces half hidden. Cream plaster, warm torchlight, dusky '
         'blue sky and brown river.')

# ------------------------------------------------------------------ Mutual Aid (Industrial)
B(key='HZ_FRIENDLY_SOCIETY_HALL', kind='REG', name='Friendly Society Hall', tech=MA, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 1), gates=[],
  eff=[('iHealth', 1), ('iHappiness', 1)], props=[('CRIME', -5)],
  flav=[('GROWTH', 3), ('GOLD', 1)],
  summary='+1 health, +1 happiness, -5 crime per turn',
  pedia="A friendly society met in a hired room, often the upstairs room of a public house, until it could afford a "
        "hall of its own. Its members, craftsmen and labourers, paid a small sum into the box each week; when one fell "
        "sick the society paid him an allowance and sent members to visit him, and when he died it paid for a funeral, "
        "so that he would not lie in a pauper's grave. Officers were elected, accounts read aloud and fines charged for "
        "drunkenness at meetings, and once a year the members walked through the town behind their banner to church "
        "and to a feast. The large affiliated orders of the nineteenth century built halls of their own in many towns.",
  strategy="Members who insure one another against sickness and a pauper's funeral make this city healthier, happier "
           "and safer. Several Friendly Society Halls are needed for the Beveridge Committee.",
  icon='A modest red-brick hall with a pedimented front, a painted sign of two clasped hands over the door. Red brick, '
       'cream stone and crimson.',
  splash=None)

# ------------------------------------------------------------------ Philanthropy (Industrial)
B(key='HZ_SETTLEMENT_HOUSE', kind='REG', name='Settlement House', tech=PH, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 1), gates=[],
  eff=[('iHappiness', 1)], props=[('EDUCATION', 8), ('CRIME', -6)],
  flav=[('GROWTH', 3), ('CULTURE', 2), ('SCIENCE', 1)],
  summary='+1 happiness, +8 education, -6 crime per turn',
  pedia="A settlement house was a home in a poor city district where educated volunteers lived as neighbours of the "
        "people they served. The first, Toynbee Hall, opened in Whitechapel, London, in 1884, founded by the clergyman "
        "Samuel Barnett and his wife Henrietta and named after the young economic historian Arnold Toynbee. Its "
        "residents, mostly university men, ran evening classes, lectures, clubs, a library and free legal advice, and "
        "studied the conditions around them; the young William Beveridge was one of them. The movement crossed to the "
        "United States, where women led it and hundreds of settlements opened, with kindergartens, baths, gymnasiums "
        "and English classes for immigrants. Settlement workers became the first professional social workers.",
  strategy="Volunteers living among the poor teach, advise and organise, making this city happier, better educated and "
           "safer. Several Settlement Houses are needed for the Beveridge Committee.",
  icon='A tall brick town house with many lit windows and a small sign over the steps, children going in at the door. '
       'Dark brick, warm window yellow and slate blue.',
  splash=None)

B(key='HZ_HULL_HOUSE', kind='WW', name='Hull House', tech=PH, adv='ADVISOR_GROWTH',
  sizes=(2, 0, 1, 2), gates=[pop_gate(8), ('PrereqInCityBuildings', blist(['BUILDING_HZ_SETTLEMENT_HOUSE']))],
  eff=[('CommerceChanges', commerce(0, 0, 4))] + culture_doubling() + [('iHappiness', 3)],
  gp=('UNIT_GREAT_STATESMAN', 2), props=[('EDUCATION', 20), ('CRIME', -20), ('TOURISM', 2)],
  flav=[('GROWTH', 4), ('CULTURE', 3), ('SCIENCE', 2)], nuke=True,
  summary='+4 culture (doubles), +3 happiness, +20 education, -20 crime per turn, Great Statesman points; needs pop 9 '
          'and a Settlement House',
  pedia="Jane Addams and Ellen Gates Starr opened Hull House on 18 September 1889 in a mansion of 1856 on Halsted "
        "Street in Chicago, in a crowded quarter of Italian, Irish, German, Greek and Jewish immigrants. By 1911 it had "
        "grown to thirteen buildings, with a kindergarten, a day nursery, a gymnasium, public baths, the city's first "
        "public playground, clubs, free concerts and classes in literature, history and art. Its residents mapped the neighbourhood house by house and campaigned "
        "for factory inspection, a juvenile court, limits on child labour and votes for women; Florence Kelley, Julia "
        "Lathrop and Alice Hamilton worked there. Addams shared the Nobel Peace Prize in 1931. Most of the buildings "
        "gave way to a university campus in the 1960s, but the original house survives as a museum.",
  strategy="The most famous settlement house brings lasting culture and Great Statesmen and makes this city happier, "
           "far better educated and safer. It needs a Settlement House.",
  icon='A square red-brick Italianate mansion with a white-columned porch and tall windows. Red brick, white trim and '
       'leafy green.',
  splash='Chicago in the 1890s: a square red-brick mansion with a columned porch stands among crowded tenements and '
         'new brick wings; immigrant mothers bring children to a kindergarten door, men in caps go in to an evening '
         'class, and a woman in a high-collared dress talks with neighbours on the steps. Red brick, gas-lamp gold, '
         'sooty grey and a pale evening sky.')

# ------------------------------------------------------------------ Welfare State (Atomic)
B(key='HZ_SOCIAL_SECURITY_OFFICE', kind='REG', name='Social Security Office', tech=WS, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 1), gates=[],
  eff=[('iHappiness', 2), ('iHealth', 1), ('CommerceChanges', commerce(-2))], props=[('CRIME', -10)],
  flav=[('GROWTH', 4), ('GOLD', 1)],
  summary='+2 happiness, +1 health, -2 gold, -10 crime per turn',
  pedia="The welfare states of the twentieth century needed a local office where citizens claimed what the law "
        "promised them. There people registered for insurance, handed in a doctor's note to draw sickness benefit, "
        "collected unemployment pay or a widow's pension, and asked for help when everything else had failed. Ledgers, "
        "then punched cards and later computers, kept the records of whole nations. In the United States the Social "
        "Security Board opened field offices across the country from 1936 and paid the first monthly pensions in 1940. "
        "Often resented for its queues and forms, the office became one of the most familiar faces of the state, and "
        "it meant that sickness, old age or the loss of a job no longer had to mean destitution.",
  strategy="Insurance and pensions paid through a local office make this city happier, healthier and much safer at a "
           "cost in gold.",
  icon='A plain modern office front with a long counter behind glass, a short queue and a numbered ticket machine. '
       'Pale grey, institutional green and white.',
  splash=None)

# the capstone's Type is fixed by the guide (3.1): BUILDING_HZ_CAPSTONE_ALMS; the display name is ours
B(key='HZ_CAPSTONE_ALMS', kind='NW', name='Beveridge Committee', tech=WS, adv='ADVISOR_GROWTH',
  sizes=(1, 0, 0, 1),
  # review r11-rev-t3: trimmed to the capstone rule exactly (1.5 x Atomic median 5.24 x investment 7,110 = 55.9; now
  # 56.0, the author's 62.0): own culture and the Settlement House's culture line went; bForceNoPrereqScaling as the
  # installed round-8 Bell capstone (CU)
  gates=[('PrereqAmountBuildings', amount([('BUILDING_HZ_COMMUNITY_CHEST', 3), ('BUILDING_HZ_FRIENDLY_SOCIETY_HALL', 2),
                                           ('BUILDING_HZ_SETTLEMENT_HOUSE', 2)])),
         ('bForceNoPrereqScaling', 1)],
  eff=[('BuildingHappinessChanges', bhappy([('BUILDING_HZ_COMMUNITY_CHEST', 1)])),
       ('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_FRIENDLY_SOCIETY_HALL', (1, 1)),
                                               ('BUILDING_HZ_SETTLEMENT_HOUSE', (0, 1))]))],
  gp=('UNIT_GREAT_STATESMAN', 2), props=[('CRIME', -10)], flav=[('GROWTH', 5), ('GOLD', 3), ('CULTURE', 2)], nuke=False,
  tradition=True,
  summary='capstone: every Community Chest +1 happiness, every Friendly Society Hall +1 gold +1 research, every '
          'Settlement House +1 research; -10 crime, Great '
          'Statesman points, the tradition of the Alms for units trained here; needs 3 Community Chests, 2 Friendly '
          'Society Halls and 2 Settlement Houses (not scaled by map size)',
  pedia="In June 1941 the British government set up a committee of officials on social insurance and allied services "
        "under the economist William Beveridge, expecting a tidy review of overlapping schemes. Beveridge turned it into "
        "a plan for the whole nation. His report, published late in 1942, proposed one national insurance, paid "
        "for by weekly contributions, that would cover every citizen against sickness, unemployment and old age, with "
        "family allowances, a health service for all and the avoidance of mass unemployment as its conditions; it was "
        "to slay the five giants Want, Disease, Ignorance, Squalor and Idleness. The governments after the war carried "
        "out most of it.",
  strategy="The National Wonder of the Alms: every Community Chest you own makes its city happier, every Friendly "
           "Society Hall and Settlement House earns more, and units trained here carry the "
           "tradition of the Alms. It needs several Community Chests, Friendly Society Halls and Settlement Houses.",
  icon='A thick grey government report with a plain cover lying on a committee table beside a pair of round '
       'spectacles. Government grey, oak brown and ink blue.',
  splash='London, 1942: in a plain wartime committee room with taped windows, a white-haired economist in a dark '
         'suit stands at a long table stacked with papers and a grey-covered report, while officials take notes; '
         'outside the window, a street with sandbags and a passing bus with shaded lamps. Muted greys, dark wood and '
         'the warm light of a desk lamp.')

# ------------------------------------------------------------------ Life-Support Rights (Transhuman, orbital)
B(key='HZ_COMMON_PROVISION_OFFICE', kind='REG', name='Common Provision Office', tech=LS, adv='ADVISOR_GROWTH',
  cats=ORBITAL, sizes=(1, 1, 1, 1), gates=[],
  eff=[('iHealth', 2), ('iHappiness', 2), ('CommerceChanges', commerce(-5))], props=[('CRIME', -10)],
  flav=[('GROWTH', 4), ('GOLD', 1)],
  summary='orbital cities: +2 health, +2 happiness, -5 gold, -10 crime per turn',
  pedia="In a habitat the promise of the means of life needs an office that keeps it. A provision office would issue "
        "every resident a guaranteed share of air, water, power and living space, paid from the habitat's common "
        "account whether or not the resident can pay, as a welfare state pays a pension. The per-person budgets of the "
        "space-settlement studies and the proposals for universal basic services on Earth give such an office its "
        "measure. It is an extrapolation: no habitat yet houses people who could be refused their air.",
  strategy="A guaranteed share of air, water and space for every resident makes an orbital city healthier, happier "
           "and safer at a cost in gold; like every space building it cannot be bought with gold.",
  icon='A curved habitat counter with a row of small labelled tanks of water and air behind it and a green tick light. '
       'White, leaf green and steel grey.',
  splash=None)

B(key='HZ_LIFE_SUPPORT_AUDIT_OFFICE', kind='REG', name='Life-Support Audit Office', tech=LS, adv='ADVISOR_GROWTH',
  cats=ORBITAL, sizes=(1, 1, 1, 1), gates=[],
  eff=[('iHappiness', 3), ('CommerceChanges', commerce(0, 4))], props=[('CRIME', -20)],
  flav=[('GROWTH', 3), ('SCIENCE', 1)],
  summary='orbital cities: +3 happiness, +4 research, -20 crime per turn',
  pedia="Whoever runs the pumps and scrubbers of a habitat could cut off one district, or one family, without anyone "
        "else knowing. An audit office independent of the operators would meter every supply line, publish the "
        "readings, inspect the reserves and hear complaints, so that a cut in air or water could be neither hidden nor "
        "used as a punishment. Charles Cockell's studies of liberty beyond the Earth argue that checks of this kind "
        "matter more in space than anywhere else. The office is an extrapolation of the utility regulators and "
        "ombudsmen of Earth.",
  strategy="Open metering of every air and water line makes an orbital city happier and much safer and adds a little "
           "research; space buildings cannot be bought with gold.",
  icon='A wall of slim glowing gauges and meters along a curved habitat corridor, one inspector with a tablet before '
       'it. Cool cyan, white and dark slate.',
  splash=None)

UNITS = []          # none: see notes_RA.md "Units"

# ---------------------------------------------------------------- re-home proposals
# judged with tools\rehome_check_r11.py on the partial plan (all three technologies are placed); DECISIONS_R11 3 and
# the round-8 acceptance rule -15 <= d <= +9.
REHOME = [
    ('BUILDING_ALMSHOUSE', 'building', 'TECH_CIVIL_SERVICE', AG,
     'A house where the poor and old are kept by charity: the subject of Almsgiving. Core Type: merge entry (Type + '
     'PrereqTech). rehome_check_r11 2026-11-28: SAFE-EARLIER (cost column 42 -> 40.5, new grid 48 -> 46); nothing '
     'stranded; references for information only: CIVIC_CHARITY (happiness and health lines), four medical traits '
     '(production modifiers). Not an XR target (content\\balance\\replace\\targets.tsv). Its obsolete link to the '
     'Retirement Home stays. Player owns neither technology.'),
    ('BUILDING_FOUNDATION', 'building', 'TECH_USURY', PE,
     'A charitable foundation endowed with property: the subject of Pious Endowments. Core Type: merge entry. '
     'rehome_check_r11 2026-11-28: SAFE-LATER (cost column 45 -> 49.5, new grid 51 -> 57, d = +6); nothing stranded. It '
     'keeps its civic gate (Philanthropic, on Usury, earlier) and its resource gates. Not an XR target.'),
    ('BUILDING_WORKHOUSE', 'building', 'TECH_SOCIAL_CONTRACT', PR,
     'The parish workhouse of the English poor laws (from the Workhouse Test Act of 1723): the subject of Poor Relief. '
     'Core Type: merge entry. rehome_check_r11 2026-11-28: SAFE-LATER (cost column 55 -> 60.5, new grid 67 -> 75, '
     'd = +8, inside +9); nothing stranded; two Industrious traits name it (production modifiers, information only). '
     'Reject if the final plan moves Poor Relief to new-grid column 77 or later. Not an XR target.'),
]

# ---------------------------------------------------------------- great people names (all dead; none in the game)
GP = [
    ('UNIT_PROPHET', 'Basil of Caesarea', 'bishop of Caesarea in Cappadocia, about 330-379; built the poorhouse and hospital quarter called the Basileias (about 370)'),
    ('UNIT_GREAT_ENGINEER', 'Zubaidah bint Jafar', 'Abbasid princess, died 831; paid for wells and cisterns on the pilgrim road from Kufa to Mecca'),
    ('UNIT_GREAT_STATESMAN', 'Fan Zhongyan', 'Song statesman, 989-1052; founded the charitable estate of the Fan lineage at Suzhou (1050)'),
    ('UNIT_GREAT_STATESMAN', 'Hurrem Sultan', 'wife of Suleyman I, about 1505-1558; endowed the public kitchen of the Haseki Sultan complex in Jerusalem (1552)'),
    ('UNIT_SCIENTIST', 'Juan Luis Vives', 'Valencian humanist, 1493-1540; De subventione pauperum (Bruges, 1526), a plan for city poor relief'),
    ('UNIT_PROPHET', 'Louise de Marillac', 'French founder of the Daughters of Charity with Vincent de Paul, 1591-1660'),
    ('UNIT_MERCHANT', 'George Peabody', 'American banker in London, 1795-1869; gave the fund for homes of the London poor (1862)'),
    ('UNIT_MERCHANT', 'Octavia Hill', 'English housing reformer, 1838-1912; managed homes for the poor and trained women housing managers'),
    ('UNIT_MERCHANT', 'Friedrich Wilhelm Raiffeisen', 'German mayor and cooperative founder, 1818-1888; rural credit cooperatives from 1864'),
    ('UNIT_GREAT_STATESMAN', 'Jane Addams', 'American reformer, 1860-1935; founded Hull House (1889), Nobel Peace Prize 1931'),
    ('UNIT_GREAT_STATESMAN', 'William Beveridge', 'British economist, 1879-1963; the report on Social Insurance and Allied Services (1942)'),
    ('UNIT_GREAT_STATESMAN', 'Per Albin Hansson', 'Swedish prime minister, 1885-1946; the people\'s home (folkhemmet) speech of 1928'),
]

HINTS = [
    "The Beveridge Committee, the capstone of the Alms, needs Community Chests, Friendly Society Halls and Settlement "
    "Houses in your realm and makes every one of them pay off; units trained in its city carry the tradition of the Alms.",
    "Most buildings of the Alms make their city happier and keep crime down for a small price in gold: build them in "
    "big cities whose unhappiness or crime holds them back.",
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
    return sorted(PLAN_RA, key=lambda x: PLAN_RA[x]['x'])


def text_entries():
    out = []
    for t in tech_order():
        adv, fl, effx, qs, pedia, quote, strat, icon = TECHS[t]
        base = 'TXT_KEY_' + t
        out += [(base, PLAN_RA[t]['name']), (base + '_PEDIA', pedia), (base + '_QUOTE', quote), (base + '_STRATEGY', strat)]
    for e in SPEC:
        t = 'TXT_KEY_BUILDING_' + e['key']
        out += [(t, e['name']), (t + '_PEDIA', e['pedia']), (t + '_STRATEGY', e['strategy'])]
    return out


def main():
    missing = [t for t in PLAN_RA if t not in TECHS] + [t for t in TECHS if t not in PLAN_RA]
    if missing:
        sys.exit('techs not matching the plan (%s): %s - move the content of a dropped technology to its neighbour'
                 % (PLAN_SOURCE, missing))
    if USE_TRADITION and not TRADITION_KNOWN:
        print('TRADITION PENDING: PROMOTION_HZ_TRADITION_%s is not defined yet (batch NA); the capstone carries no '
              'FreePromoTypes block until it is - re-run this generator after NA is staged' % THREAD)
    for t in PROVISIONAL:
        print('PROVISIONAL: %s (cost_col %d = middle of the live %s technologies)' % (t, PLAN_RA[t]['cost_col'],
                                                                                    PLAN_RA[t]['era']))
    n = dict((k, sum(1 for e in SPEC if e['kind'] == k)) for k in ('REG', 'WW', 'NW'))
    xml = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch RA (round 11 "Grandeur", thread "the Alms"): charity and welfare - '
           '%d ordinary buildings (%d of them for orbital cities), %d World Wonders, %d National Wonder. Generated by '
           'HorizonsDev/staging/RA/_work/gen_ra.py -->' % (n['REG'], sum(1 for e in SPEC if is_space(e)), n['WW'], n['NW']),
           '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">',
           '\t<BuildingInfos>']
    for e in SPEC:
        xml += building_xml(e)
    xml += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    write(os.path.join(RA, 'Modules', 'Horizons', 'Horizons_RA_CIV4BuildingInfos.xml'), '\n'.join(xml))

    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, v in text_entries():
        txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % esc(v), '\t</TEXT>']
    txt += ['</Civ4GameText>', '']
    write(os.path.join(RA, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_RA_CIV4GameText.xml'), '\n'.join(txt))

    rows = ['type\tadvisor\tflavors\teffects\tquote_source']
    for t in tech_order():
        adv, fl, effx, qs = TECHS[t][:4]
        rows.append('\t'.join((t, adv, fl, effx, qs)))
    write(os.path.join(RA, 'techs_RA.tsv'), '\n'.join(rows) + '\n')

    art = ['id\tkind\tsubject\tbrief']
    for t in tech_order():
        art.append('\t'.join(('hz_tech_' + t[len('TECH_HZ_'):].lower(), 'icon', PLAN_RA[t]['name'] + ' (technology)',
                              TECHS[t][7] + ' One bold object that reads at 48 pixels; no text.')))
    for e in SPEC:
        i = 'hz_' + e['key'][len('HZ_'):].lower()
        art.append('\t'.join((i, 'icon', e['name'], e['icon'] + ' Button icon: one bold silhouette, readable at 64 px; no text.')))
        if e['kind'] != 'REG':
            label = 'World Wonder' if e['kind'] == 'WW' else 'National Wonder'
            art.append('\t'.join((i, 'splash', e['name'], e['splash'] + ' %s splash; no readable text.' % label)))
    write(os.path.join(RA, 'art_RA.tsv'), '\n'.join(art) + '\n')

    rh = ['type\tkind\told_tech\tnew_tech\twhy'] + ['\t'.join(r) for r in REHOME]
    write(os.path.join(RA, 'rehome_RA.tsv'), '\n'.join(rh) + '\n')
    gp = ['unit\tname\tnote'] + ['\t'.join(r) for r in GP]
    write(os.path.join(RA, 'gp_names_RA.tsv'), '\n'.join(gp) + '\n')
    write(os.path.join(RA, 'hints_RA.json'), json.dumps(HINTS, indent=2) + '\n')

    print('plan source: %s; written: %d buildings (%s), %d units, %d text entries, %d art rows, %d re-homes, %d great-'
          'people names, %d hints; USE_TRADITION=%s'
          % (PLAN_SOURCE, len(SPEC), ', '.join('%s %d' % kv for kv in sorted(n.items())), len(UNITS), len(text_entries()),
             len(art) - 1, len(REHOME), len(GP), len(HINTS), USE_TRADITION))
    for e in SPEC:
        print('  %-3s %-34s %-28s %6d  %s' % (e['kind'], e['key'], e['tech'], cost(e['tech'], e['kind']), e['summary']))


if __name__ == '__main__':
    main()
