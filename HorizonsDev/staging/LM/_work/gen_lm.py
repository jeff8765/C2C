# -*- coding: ascii -*-
"""Generator for Horizons batch LM (round 11 "Grandeur"): the thread "the Mirror" - the care of the body.

    python gen_lm.py

ONE table (the data section below) holds every name, number and text of the batch. It writes:
  Modules\\Horizons\\Horizons_LM_CIV4BuildingInfos.xml        ordinary buildings (Earth and orbital), World Wonders, capstone
  XML\\GameText\\Modules\\Horizons\\Horizons_LM_CIV4GameText.xml   buildings and the four texts of each technology
  techs_LM.tsv, art_LM.tsv, rehome_LM.tsv, gp_names_LM.tsv, hints_LM.json
Edit here and re-run; never hand-edit the generated files. notes_LM.md is written by hand.
No units (notes_LM.md "Units" says why).

Prices (ROUND11_GUIDE 4.2): read from content\\r11\\TECH_PLAN_R11.tsv (rows of round 11, thread LM) every run; a
technology not yet in the plan gets a PROVISIONAL cost_col = the middle cost_col of the live technologies of its draft
era, and one line "PROVISIONAL: <type>" is printed for it. (Infrastructure copied from staging\\RD\\_work\\gen_rd.py.)

Switch: USE_TRADITION - the capstone's free promotion PROMOTION_HZ_TRADITION_MIRROR (batch NA writes the promotion).
"""
import io, json, os, re, statistics, sys

USE_TRADITION = True     # wanted; switched off automatically below while no staged / installed file defines the promotion

HERE = os.path.dirname(os.path.abspath(__file__))
LM = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(LM))
MOD = os.path.dirname(HZ)
R11 = os.path.join(HZ, 'content', 'r11')
PLAN = os.path.join(R11, 'TECH_PLAN_R11.tsv')
DRAFT = os.path.join(R11, 'TECH_DRAFT_R11.tsv')
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs_r11_installed.json'), encoding='utf-8'))
COST_BASE = dict((int(k), v) for k, v in R['cost_base'].items())
EARTH = ['MAPCATEGORY_EARTH']
ORBITAL = ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_SOLAR_SYSTEM']    # "orbital building" of ROUND9_GUIDE 2
MULT = {'REG': 1, 'NW': 2, 'WW': 6}
THREAD = 'MIRROR'
BATCH = 'LM'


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

    A technology with a round-11 row of thread LM in TECH_PLAN_R11.tsv takes the plan's values (state 'plan'); one
    without keeps the draft row with a PROVISIONAL cost_col (state 'draft'). A placed `spare` row of the thread joins the
    list and must then get texts and a building (the generator stops until it has them)."""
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


PLAN_LM, PROVISIONAL, PLAN_SOURCE = plan_rows()


def tradition_known():
    """PROMOTION_HZ_TRADITION_MIRROR is written by batch NA (guide 3.1); emit the block only once a file defines it."""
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
    return COST_BASE[PLAN_LM[tech]['cost_col']] * MULT[kind]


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


def xp(pairs):
    """UnitCombatFreeExperiences (shape of the live BM / Athletic Megacomplex entries)"""
    return ('UnitCombatFreeExperiences', ('raw', [('UnitCombatFreeExperience', [('UnitCombatType', 'UNITCOMBAT_' + u),
                                                                                ('iExperience', n)]) for u, n in pairs]))


def heal(n):
    """HealUnitCombatTypes for people (shape of the live Hospital / CV entries)"""
    return ('HealUnitCombatTypes', ('raw', [('HealUnitCombatType', [('UnitCombatType', 'UNITCOMBAT_HEALS_AS_PEOPLE'),
                                                                    ('iHeal', n)])]))


def slots(pairs):
    return ('SpecialistCounts', ('raw', [('SpecialistCount', [('SpecialistType', 'SPECIALIST_' + s),
                                                              ('iSpecialistCount', n)]) for s, n in pairs]))


def pop_gate(n):
    """the ONE-TIME big-city gate: population greater than n (PRIMER 4.1)"""
    return ('ConstructCondition', [('Greater', [('AttributeType', 'ATTRIBUTE_POPULATION'), ('Constant', n)])])


def culture_doubling():
    return [('CommerceChangeDoubleTimes', commerce(0, 0, 1000))]


GY, BA, DE, PC, PS, MF = ('TECH_HZ_GYMNASIA', 'TECH_HZ_BARBERING', 'TECH_HZ_DENTISTRY', 'TECH_HZ_PHYSICAL_CULTURE',
                          'TECH_HZ_PLASTIC_SURGERY', 'TECH_HZ_MICROGRAVITY_FITNESS')

HOSPITAL_CHAIN = ['BUILDING_HOSPITAL', 'BUILDING_MEDICAL_CLINIC', 'BUILDING_HEALTHCARE_MEGACOMPLEX']    # as RD
MARKET_CHAIN = ['BUILDING_TRADING_POST', 'BUILDING_SHOPPING_DISTRICT']     # the live Barber Shop's own gate list

# ====================================================================================== THE TABLE
# ---------------------------------------------------------------- technologies
# type: (advisor, flavors, effect, quote_source, pedia, quote, strategy, icon brief)
TECHS = {}
TECHS[GY] = (
    'ADVISOR_GROWTH', 'FLAVOR_GROWTH:4;FLAVOR_MILITARY:2;FLAVOR_SCIENCE:2', 'iHealth:1',
    'Xenophon, Memorabilia III.12 (Socrates to Epigenes), tr. E. C. Marchant, Loeb Classical Library (1923); text: '
    'Perseus Digital Library',
    "The Greek gymnasion took its name from gymnos, naked: there the men of a city exercised unclothed, rubbed their "
    "bodies with olive oil, ran, wrestled and threw the discus and the javelin, and afterwards scraped off oil, dust "
    "and sweat with a curved bronze strigil and washed. A gymnasiarch, usually a wealthy citizen serving for a year, "
    "paid for the oil and kept order, and paid trainers taught the young. Every Greek city of any size had at least "
    "one, often outside the walls beside water and shade trees, with a palaestra, a square court for wrestling, at "
    "its heart. Because the young men of the city spent their days there, teachers came too: Plato taught at the "
    "gymnasium of the Academy from about 387 BC and Aristotle at the Lyceum from 335 BC, and the word came to mean a "
    "school. Physicians watched the athletes as well, and in the second and third centuries AD Galen wrote on "
    "exercise with the small ball and Philostratus on the trainer's art, the first books on training the body for "
    "health.",
    '"It is a disgrace to grow old through sheer carelessness before seeing what manner of man you may become." '
    '- Xenophon, Memorabilia',
    "Gymnasia brings the Palaestra, which makes a city healthier and trains its foot soldiers, and the Gymnasium of "
    "Pergamon.",
    'A curved bronze strigil and a small round oil flask hanging from a leather thong. Bronze, olive green and warm '
    'terracotta.')
TECHS[BA] = (
    'ADVISOR_GROWTH', 'FLAVOR_GROWTH:4;FLAVOR_GOLD:2', '',
    'Ambroise Pare, his notes on the care of Captain Rat in the Piedmont campaign (1537-1538): "Je le pansai, Dieu le '
    'guerit"; English as printed in en.wikipedia "Ambroise Pare" (citing J.-P. Poirier, Ambroise Pare, 2006, p. 42) - '
    'checked by review r11-rev-t6',
    "Shaving and cutting hair is an old trade: barbers are said to have come to Rome from the Greek cities of "
    "Sicily around 300 BC. In medieval Europe the barber did much more. With razor and lancet he shaved and "
    "trimmed, let blood, set cupping glasses, pulled teeth, opened boils and dressed wounds, while physicians trained "
    "at the universities gave advice and seldom touched a patient; in German towns the keepers of the public "
    "bathhouses did the same work. The barbers of London had a guild by 1308, and in 1540 an Act of Parliament under "
    "Henry VIII united them with the small company of surgeons as the Company of Barbers and Surgeons: barbers were "
    "no longer to operate and surgeons not to shave, but the two crafts shared one company until the surgeons left "
    "in 1745. The striped pole of the barber's shop is said to recall the bandages of bloodletting. The most famous "
    "barber-surgeon, Ambroise Pare, learned his craft in Paris and then on the battlefields of the Italian wars.",
    '"I bandaged him and God healed him." - Ambroise Pare',
    "Barbering brings the Barber's Bathhouse, which makes a city healthier and happier, and lets the Barber-Surgeon "
    "serve with your armies.",
    'A straight razor crossed with a small lancet in front of a short red and white striped pole. Steel, red, white '
    'and dark wood.')
TECHS[DE] = (
    'ADVISOR_GROWTH', 'FLAVOR_GROWTH:4;FLAVOR_SCIENCE:2;FLAVOR_GOLD:1', '',
    'William Shakespeare, Much Ado About Nothing (1600 quarto), Act 5 Scene 1, Leonato',
    "Toothache is as old as humanity, and remedies for it are among the oldest medical writings. For most of history "
    "bad teeth were drawn by barbers and by travelling tooth-drawers who set up their stalls at markets and fairs. "
    "Physicians wrote on teeth as part of surgery: in Cordoba about the year 1000 al-Zahrawi described scalers and "
    "forceps for the teeth and the binding of loose teeth with gold wire. In 1728 the Paris surgeon Pierre Fauchard "
    "published The Surgeon Dentist, two volumes on fillings, braces, dentures and the care of the mouth, and made the "
    "dentist a profession of its own; the anatomist John Hunter described the teeth scientifically in 1771. The "
    "first college to teach dentistry alone opened in Baltimore in 1840, and dentists were the first to use "
    "anaesthesia: Horace Wells tried nitrous oxide in Hartford in December 1844, and William Morton gave ether at the "
    "Massachusetts General Hospital on 16 October 1846. Clean teeth became a mark of health and of a decent face, "
    "and the toothbrush a thing of every home.",
    '"For there was never yet philosopher that could endure the toothache patiently." - William Shakespeare, Much '
    'Ado About Nothing',
    "Dentistry brings the Tooth-Drawer's Booth, which makes a market city happier and a little richer.",
    'A steel dental pelican, a curved lever with a claw, beside one white molar. Polished steel, ivory white and deep '
    'red velvet.')
TECHS[PC] = (
    'ADVISOR_GROWTH', 'FLAVOR_GROWTH:4;FLAVOR_MILITARY:3;FLAVOR_CULTURE:2', 'iHealth:1',
    'John Locke, Some Thoughts Concerning Education (London, 1693), section 1, the opening sentence',
    "In the nineteenth century exercise became a duty to the nation and a cure for the ills of city life. In 1811 "
    "Friedrich Ludwig Jahn opened a gymnastics ground on the Hasenheide outside Berlin, where young men climbed, "
    "vaulted and ran to make Prussia strong enough to throw off Napoleon; Prussia closed its gymnastics grounds in "
    "1819, and Turnen spread with German emigrants to America. In 1813 Pehr Henrik Ling founded the Royal Central Institute of "
    "Gymnastics in Stockholm, whose free exercises for whole classes and medical gymnastics went round the world as "
    "Swedish gymnastics. In Prague Miroslav Tyrs and Jindrich Fugner founded Sokol in 1862, and its mass displays "
    "became festivals of the Czech nation. Gymnastics entered school timetables and the training of recruits, the "
    "international gymnastics federation was founded at Liege in 1881, the oldest of the international sports "
    "federations, and at the turn of the century the strongman Eugen Sandow made the muscular body a fashion, filling "
    "the Royal Albert Hall for a contest of physiques in 1901.",
    '"A sound mind in a sound body, is a short but full description of a happy state in this world." - John Locke, '
    'Some Thoughts Concerning Education',
    "Physical Culture brings the Gymnastics Hall, which makes a city healthier and trains its riflemen, Wat Pho, and "
    "the Royal Central Institute of Gymnastics, the National Wonder of the Mirror.",
    'A pair of wooden Indian clubs crossed over a set of parallel bars. Varnished pale wood, deep blue and white.')
TECHS[PS] = (
    'ADVISOR_GROWTH', 'FLAVOR_GROWTH:4;FLAVOR_SCIENCE:3;FLAVOR_CULTURE:1', '',
    'Gaspare Tagliacozzi, De Curtorum Chirurgia per Insitionem (Venice, 1597); the English wording as the helper report '
    'research/factfetch/fetch_031_a311d19e35.md item 13 found it printed ("rebuild", no "of the face"), usually given '
    'as the translation of M. T. Gnudi and J. P. Webster, The Life and Times of Gaspare Tagliacozzi (1950)',
    "Rebuilding a damaged face is an old art. The Sushruta Samhita of ancient India describes a new nose made from a "
    "flap of the patient's own skin, and in 1597 Gaspare Tagliacozzi of Bologna published his method of rebuilding a "
    "nose from the skin of the upper arm. The First World War made it a speciality. Shells and bullets tore away the "
    "jaws, noses and cheeks of men whose steel helmets had saved their lives, and in 1917 the surgeon Harold Gillies "
    "opened the Queen's Hospital at Sidcup, near London, to rebuild them, working with dentists, anaesthetists and "
    "artists. In the "
    "Second World War his cousin Archibald McIndoe treated burned airmen at East Grinstead, whose patients formed the "
    "Guinea Pig Club, and Peter Medawar's wartime research on skin grafts, begun for the wounded, became the "
    "beginning of transplant immunology. Cosmetic surgery grew from the same craft.",
    '"We restore, rebuild, and make whole those parts which nature hath given, but which fortune has taken away." '
    '- Gaspare Tagliacozzi',
    "Plastic Surgery brings the Burns Unit, which makes a city healthier and heals the wounded, and the Queen's "
    "Hospital at Sidcup.",
    'A surgeon\'s gloved hands holding fine curved forceps over a face drawn in profile with dotted lines on it. White, '
    'surgical green and warm skin tones.')
TECHS[MF] = (
    'ADVISOR_GROWTH', 'FLAVOR_GROWTH:5;FLAVOR_SCIENCE:3', '',
    'Juvenal, Satires X, line 356, "Orandum est ut sit mens sana in corpore sano", English as given with it by the '
    'helper report research/factfetch/fetch_031_a311d19e35.md item 16a (W. F. H. King) - review r11-rev-t6 replaced '
    'the Hippocrates line, which could not be found',
    "In weightlessness the body takes itself apart. Bones no longer carry weight, and astronauts lose about one to "
    "one and a half percent of the mineral in their hips and spine each month; muscles waste, the heart and blood "
    "vessels weaken and fluid shifts towards the head. The crews of Skylab in 1973 and 1974 exercised on a bicycle "
    "and jogged around the station's water tank. The physician Valeri Polyakov stayed 437 days on the Mir "
    "station in 1994 and 1995, the longest single flight, and exercised every day. On the International Space "
    "Station each crew member exercises at least two hours a day on a treadmill with a harness, a cycle and a "
    "resistive exercise device whose vacuum cylinders imitate free weights, and the losses became smaller. People "
    "who live and work for years in weightless or low-gravity places will need a whole regime of countermeasures - "
    "exercise, drugs, diet and, where it can be built, spin - and a space colony of thousands must make it part of "
    "every working day.",
    '"You should pray for a sound mind in a sound body." - Juvenal, Satires',
    "Microgravity Fitness brings the Resistive Exercise Bay, the Bone Density Clinic and the Short-Arm Centrifuge, "
    "which keep the citizens of orbital cities healthy.",
    'An astronaut running on a treadmill held down by elastic shoulder straps, seen from the side against a dark '
    'window. White, steel grey and deep space blue.')

# ---------------------------------------------------------------- buildings
# key = Type without BUILDING_; kind REG / NW / WW; sizes = iCost Size/Count/Materials/Complexity
SPEC = []


def B(**k):
    SPEC.append(k)


# ------------------------------------------------------------------ Gymnasia (Classical)
B(key='HZ_PALAESTRA', kind='REG', name='Palaestra', tech=GY, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 1), gates=[],
  eff=[('iHealth', 1), xp([('MELEE', 2)])], props=[('EDUCATION', 2)],
  flav=[('GROWTH', 3), ('MILITARY', 2)],
  summary='+1 health, melee units trained here +2 experience, +2 education per turn',
  pedia="A palaestra was a square courtyard of beaten sand surrounded by colonnades, where Greek men and boys "
        "learned to wrestle and box. Around the court lay rooms for undressing, for oiling the body and dusting it "
        "with fine sand, for punching bags and for cold baths. It could stand alone as a private wrestling school or "
        "form the heart of a city's gymnasium, and many Greek cities and later Roman towns had several. Trainers "
        "taught holds and throws and watched the diet of the young, and the boys of the city spent their mornings "
        "there. Wrestling was part of a citizen soldier's fitness, and the palaestra was also a place to meet, talk "
        "and be seen. The ruins at Olympia and Delphi still show the court and its rooms.",
  strategy="A wrestling ground makes this city healthier, a little better educated, and sends its foot soldiers out "
           "better trained. Several Palaestras are needed for the Royal Central Institute of Gymnastics.",
  icon='A small square sand court surrounded by a low colonnade of white Doric columns, two wrestlers grappling in the '
       'middle. Sand yellow, white marble and olive green.',
  splash=None)

B(key='HZ_GYMNASIUM_OF_PERGAMON', kind='WW', name='Gymnasium of Pergamon', tech=GY, adv='ADVISOR_SCIENCE',
  sizes=(2, 0, 1, 2), gates=[pop_gate(5), ('PrereqInCityBuildings', blist(['BUILDING_HZ_PALAESTRA']))],
  eff=[('iHealth', 2), ('iHappiness', 2), ('CommerceChanges', commerce(0, 3, 4))] + culture_doubling() +
      [xp([('MELEE', 2)])],
  gp=('UNIT_SCIENTIST', 2), props=[('EDUCATION', 6), ('TOURISM', 2)],
  flav=[('SCIENCE', 4), ('GROWTH', 4), ('CULTURE', 2)], nuke=True,
  summary='+2 health, +2 happiness, +3 research, +4 culture (doubles), melee units +2 experience, +6 education, Great '
          'Scientist points; needs pop 6 and a Palaestra',
  pedia="On the steep southern slope below the acropolis of Pergamon its kings built, in the second century BC, a "
        "great gymnasium, laid out on three terraces stepping down the hill: a gymnasium for "
        "the boys on the lowest, and on the highest, for the young men, a great palaestra with lecture halls, baths "
        "and a roofed running track below it, and under the Romans it gained a lecture hall and baths. Galen, the most famous "
        "physician of antiquity, was born in Pergamon in AD 129 and served as physician to the gladiators there "
        "from AD 157 before he went to Rome, and his writings on exercise grew from what he saw in such places. The terraces "
        "can still be walked today.",
  strategy="The great terraced gymnasium of Pergamon makes this city healthier, happier and wiser, brings Great "
           "Scientists and lasting culture, and trains its foot soldiers. It needs a Palaestra.",
  icon='Three stepped stone terraces on a steep hillside, a long colonnaded court on the top one. Grey-white stone, '
       'dark green hillside and blue sky.',
  splash='Pergamon in the second century BC: three great terraces step down a steep hillside below the acropolis; on '
         'the highest, young men wrestle and run in a broad court lined with white colonnades, boys exercise on the '
         'lowest, and a teacher lectures to youths in the shade of a hall. Warm morning light, white stone, dark '
         'cypresses and the plain far below.')

# ------------------------------------------------------------------ Barbering (Medieval)
B(key='HZ_BARBERS_BATHHOUSE', kind='REG', name="Barber's Bathhouse", tech=BA, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 1), gates=[],
  eff=[('iHealth', 1), ('iHappiness', 1), ('CommerceChanges', commerce(1))], props=[('DISEASE', -4)],
  flav=[('GROWTH', 3), ('GOLD', 1)],
  summary='+1 health, +1 happiness, +1 gold, -4 disease per turn',
  pedia="In the towns of medieval Europe the public bathhouse was where most people washed. A fire heated stones or "
        "a stove for a sweating room, and wooden tubs held hot water, often shared by several bathers. The keeper "
        "of the bath and his barbers did more than wash their customers: they shaved them and cut their hair, "
        "scrubbed their backs, set cupping glasses, let blood and treated small wounds and sores, and in German "
        "lands the bath-keeper's craft had its own rules. A visit was a pleasure as well as a cure, with food, drink "
        "and company. Many bathhouses closed in the sixteenth century, when firewood grew dear and people came to "
        "fear the new disease of syphilis, and washing moved into the home for centuries.",
  strategy="A bathhouse where barbers shave, cup and dress small wounds makes this city healthier and happier, keeps "
           "disease down and earns a little gold. Several are needed for the Royal Central Institute of Gymnastics.",
  icon='A timber-framed bathhouse with steam rising from its roof, a wooden tub and a copper basin by the open door. '
       'Dark timber, white plaster and copper.',
  splash=None)

# ------------------------------------------------------------------ Dentistry (Medieval)
B(key='HZ_TOOTH_DRAWERS_BOOTH', kind='REG', name="Tooth-Drawer's Booth", tech=DE, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 1), gates=[('PrereqOrBuildings', blist(MARKET_CHAIN))],
  eff=[('iHappiness', 1), ('iHealth', 1), ('CommerceChanges', commerce(1))], props=[],
  flav=[('GROWTH', 3), ('GOLD', 1)],
  summary='+1 happiness, +1 health, +1 gold; needs a Trading Post or a Shopping District',
  pedia="Before there were dentists, a bad tooth went to the tooth-drawer. Some were barbers; many travelled from "
        "fair to fair, set up a booth or a platform in the market place, showed strings of drawn teeth as proof of "
        "their skill and sold powders and charms beside the operation. A pull was quick and cheap, and a crowd often "
        "gathered to watch; painters of the seventeenth century, among them Gerrit van Honthorst and Jan Steen, made "
        "the scene a favourite subject. The best of them handled the pelican, an iron lever with a claw that "
        "prised a tooth out sideways, with real skill, and some towns licensed them. Their trade gave ordinary "
        "people the first relief from toothache, and the surgeon dentists of the eighteenth century grew out of it "
        "and against it.",
  strategy="A tooth-drawer in the market place makes this city happier and healthier and earns a little gold. It "
           "needs a Trading Post or a Shopping District.",
  icon='A wooden market booth with a striped awning, a string of drawn teeth hanging from its pole and an iron '
       'pelican on the counter. Faded red, ivory and dark wood.',
  splash=None)

# ------------------------------------------------------------------ Physical Culture (Industrial)
B(key='HZ_GYMNASTICS_HALL', kind='REG', name='Gymnastics Hall', tech=PC, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 1), gates=[],
  eff=[('iHealth', 1), ('iHappiness', 1), slots([('HZ_ATHLETE', 1)]), xp([('GUN', 2)])], props=[('EDUCATION', 5)],
  flav=[('GROWTH', 3), ('MILITARY', 2), ('CULTURE', 1)],
  summary='+1 health, +1 happiness, 1 Athlete slot, gunpowder units trained here +2 experience, +5 education per turn',
  pedia="The gymnastics hall was the home of the nineteenth-century movements of physical culture. German Turners "
        "built Turnhallen with wall bars, climbing ropes, rings, parallel bars and the vaulting horse, Czech Sokol "
        "clubs built halls that were also theatres and meeting rooms of the national movement, and Swedish schools "
        "fitted halls for Ling's drill. A hall let exercise go on through the winter, and the clubs that built them "
        "ran choirs, libraries and lectures as well. Emigrants took the halls with them: Turners founded clubs in "
        "many towns of the United States, and their halls still stand in several of them. Schools and armies took "
        "up the same apparatus, and gymnastics became part of a child's timetable and of the training of recruits.",
  strategy="A hall for gymnastics makes this city healthier and happier, holds an Athlete, raises education and sends "
           "its riflemen out better trained. Several are needed for the Royal Central Institute of Gymnastics.",
  icon='A tall brick hall with arched windows, inside it a pair of hanging rings and wall bars. Red brick, pale wood '
       'and white light.',
  splash=None)

B(key='HZ_WAT_PHO', kind='WW', name='Wat Pho', tech=PC, adv='ADVISOR_CULTURE',
  sizes=(2, 0, 1, 2),
  gates=[pop_gate(7), ('bRiver', 1),
         ('PrereqOrBuildings', blist(['BUILDING_HZ_GYMNASTICS_HALL', 'BUILDING_HZ_BARBERS_BATHHOUSE']))],
  eff=[('iHealth', 3), ('iHappiness', 2), ('CommerceChanges', commerce(0, 0, 5))] + culture_doubling(),
  gp=('UNIT_DOCTOR', 3), props=[('TOURISM', 4), ('EDUCATION', 8)],
  flav=[('GROWTH', 5), ('CULTURE', 4)], nuke=True,
  summary='+3 health, +2 happiness, +5 culture (doubles), +8 education, Great Doctor points; needs pop 8, a river and a '
          'Gymnastics Hall or a Barber\'s Bathhouse',
  pedia="Wat Pho, the temple of the Reclining Buddha in Bangkok, is older than the city around it. King Rama I "
        "rebuilt it from 1788 as a royal temple beside his new Grand Palace, and his "
        "grandson Rama III restored and enlarged it from the 1830s, building the hall of the Reclining Buddha, about "
        "46 metres long and covered in gold leaf. Rama III had the knowledge of the kingdom inscribed on granite "
        "slabs set into the temple's walls, among them medicine and the points and lines of the body used in "
        "massage, open to anyone who came, so that the temple is often called Thailand's first public university. "
        "Statues of hermits on a small artificial hill show postures of massage and stretching exercise. The "
        "inscriptions were listed in UNESCO's Memory of the World register in 2008, and a school of traditional medicine "
        "and massage teaches at the temple today.",
  strategy="The great temple school of traditional medicine and massage makes this city much healthier and happier, "
           "brings Great Doctors, education and lasting culture. It needs a river and a Gymnastics Hall or a Barber's "
           "Bathhouse.",
  icon='A long golden reclining Buddha seen from its head end, its arm under its cheek, in a hall of red pillars. Gold, '
       'deep red and dark green.',
  splash='Bangkok in the 1840s: the courtyards of Wat Pho with tall tiled spires glittering in white, green and orange '
         'porcelain; under a gallery a teacher guides a pupil\'s thumbs along the leg of a resting man, while on the '
         'wall behind them granite slabs show a figure marked with lines and points, and a small statue of a hermit '
         'stretches beside them. Bright tropical light, gold, white and deep green.')

# the capstone's Type is fixed by the guide (3.1): BUILDING_HZ_CAPSTONE_MIRROR; the display name is ours
B(key='HZ_CAPSTONE_MIRROR', kind='NW', name='Royal Central Institute of Gymnastics', tech=PC, adv='ADVISOR_GROWTH',
  sizes=(1, 0, 0, 1),
  gates=[('PrereqAmountBuildings', amount([('BUILDING_HZ_PALAESTRA', 3), ('BUILDING_HZ_BARBERS_BATHHOUSE', 2),
                                           ('BUILDING_HZ_GYMNASTICS_HALL', 2)])),
         # review r11-rev-t6: as round 8's CAPSTONE_BELL (CU) - the count stays 3 + 2 + 2 on the Giant map
         ('bForceNoPrereqScaling', 1)],
  # review r11-rev-t6: trimmed to the capstone rule EXACTLY (tools/capstone_plan.py: 1.5 x own iCost 1740 x Industrial
  # median 5.63 / 1000 = 14.7; it was 42): one GlobalBuildingExtraCommerces line on each prerequisite = 14.4; the
  # player-wide happiness on every Gymnastics Hall, own health and culture, and education went
  # integration r11 (DECISIONS_R11 23): investment = own 1740 + 3 x 280 + 2 x 380 + 2 x 870 = 5080; target 1.5 x 5080
  # x 5.63 / 1000 = 42.9; each strengthening line +1 -> +3 (research, gold, culture): value 43.2
  eff=[('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_PALAESTRA', (0, 3)),
                                               ('BUILDING_HZ_BARBERS_BATHHOUSE', (3,)),
                                               ('BUILDING_HZ_GYMNASTICS_HALL', (0, 0, 3))]))],
  props=[], flav=[('GROWTH', 5), ('MILITARY', 2), ('SCIENCE', 2)], nuke=False,
  tradition=True,
  summary='capstone: every Palaestra +3 research, every Barber\'s Bathhouse +3 gold, every Gymnastics Hall +3 culture; '
          'the Mirror\'s tradition for units trained here; '
          'needs 3 Palaestras, 2 Barber\'s Bathhouses and 2 Gymnastics Halls',
  pedia="Pehr Henrik Ling, a Swedish poet and fencing master who studied anatomy to understand what exercise does to "
        "the body, founded the Royal Central Institute of Gymnastics in Stockholm in 1813. He divided gymnastics "
        "into four branches: pedagogical for schools, military for soldiers, medical for the sick and aesthetic for "
        "the expression of the body, and he taught free movements without apparatus that a whole class could do "
        "together. The institute trained gymnastics teachers for Swedish schools and instructors for the army, and "
        "its medical gymnastics, carried on by his pupils, became one of the roots of physiotherapy. Teachers "
        "trained in Stockholm took the system to Britain, the United States and much of Europe. The institute "
        "still exists today as Sweden's school of sport and health sciences.",
  strategy="The National Wonder of the Mirror: every Palaestra, Barber's Bathhouse and Gymnastics Hall you own "
           "earns more, and units trained here carry the Mirror's tradition. It needs several "
           "Palaestras, Barber's Bathhouses and Gymnastics Halls.",
  icon='A plain neoclassical building with a row of tall windows, a figure in white standing with arms raised in '
       'front of it. Pale yellow, white and Swedish blue.',
  splash='Stockholm in the 1830s: in a tall, bare hall with high windows a row of young men in white linen stand with '
         'arms raised together, led by a grey-haired instructor; at the side an older man in a dark coat guides the '
         'arm of a patient through a slow movement. Pale northern light, white, pale wood and Swedish blue.')

# ------------------------------------------------------------------ Plastic Surgery (Atomic)
B(key='HZ_BURNS_UNIT', kind='REG', name='Burns Unit', tech=PS, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 1), gates=[('PrereqOrBuildings', blist(HOSPITAL_CHAIN))],
  eff=[('iHealth', 2), ('iHappiness', 1), heal(5)], props=[('DISEASE', -10)],
  flav=[('GROWTH', 4), ('MILITARY', 1)],
  summary='+2 health, +1 happiness, wounded units heal faster here, -10 disease per turn; needs a Hospital or better',
  pedia="Severe burns kill through shock, infection and the loss of fluid, and those who survive are often left "
        "scarred and crippled as the healing skin contracts. In the Second World War burned pilots and tank crews "
        "were brought to special wards. At East Grinstead the surgeon Archibald McIndoe bathed his airmen in salt "
        "water in place of the tannic acid then in use, covered their wounds with skin grafts and insisted that "
        "they be treated as men rather than invalids, with visits to the town and beer on the ward. After the war "
        "hospitals set up burns units with clean rooms and teams of surgeons, nurses and physiotherapists, replaced "
        "lost fluid by formula and grafted early, and far more of the badly burned survived and lived full lives.",
  strategy="A ward for the burned makes this city healthier and happier, keeps disease down and heals wounded units. "
           "It needs a Hospital or a better medical building.",
  icon='A hospital bed under a low tented frame, a bath with a sling hoist beside it. Clinical white, pale green and '
       'steel.',
  splash=None)

B(key='HZ_QUEENS_HOSPITAL_SIDCUP', kind='WW', name="Queen's Hospital, Sidcup", tech=PS, adv='ADVISOR_GROWTH',
  sizes=(2, 0, 1, 2), gates=[pop_gate(9), ('PrereqInCityBuildings', blist(['BUILDING_HZ_BURNS_UNIT']))],
  # review r11-rev-t6: happiness 2 -> 3, research 2 -> 4 (46.0 was under the Atomic median 53.0 at the final price)
  eff=[('iHealth', 3), ('iHappiness', 3), ('CommerceChanges', commerce(0, 4, 4))] + culture_doubling() + [heal(10)],
  gp=('UNIT_DOCTOR', 3), props=[('DISEASE', -15), ('EDUCATION', 5)], flav=[('GROWTH', 5), ('SCIENCE', 2)], nuke=True,
  summary='+3 health, +3 happiness, +4 research, +4 culture (doubles), wounded units heal much faster, -15 disease, +5 '
          'education, Great Doctor points; needs pop 10 and a Burns Unit',
  pedia="In 1917 the army surgeon Harold Gillies won the support of the authorities for a hospital for men whose "
        "faces had been destroyed in the war, and the Queen's Hospital opened that year in the grounds of Frognal "
        "House at Sidcup, south-east of London. Surgeons from Britain and the dominions worked there side by side "
        "with dentists, anaesthetists and artists; the surgeon and painter Henry Tonks made pastel drawings of the "
        "facial injuries he saw there. More than eleven thousand operations were performed on over five thousand "
        "servicemen, whose faces were rebuilt in many stages over months and years, and the methods learned there "
        "founded modern plastic surgery. In 1930 the hospital was renamed Queen Mary's Hospital.",
  strategy="The birthplace of modern plastic surgery makes this city much healthier and happier, heals wounded "
           "units, keeps disease down and brings Great Doctors. It needs a Burns Unit.",
  icon='A row of long wooden hospital huts around an old country house, a nurse pushing a man in a wheelchair. '
       'Khaki, white and green lawn.',
  splash='Sidcup in 1918: long wooden huts of a war hospital stand on the lawns around an old brick country house; men '
         'in hospital blue with bandaged faces sit on benches in the sun, a nurse walks among them, and through an '
         'open hut door a surgeon and an artist with a sketchbook bend over a patient. Soft English light, khaki, '
         'hospital blue and green lawns.')

# ------------------------------------------------------------------ Microgravity Fitness (Nanotech, orbital)
B(key='HZ_RESISTIVE_EXERCISE_BAY', kind='REG', name='Resistive Exercise Bay', tech=MF, adv='ADVISOR_GROWTH',
  cats=ORBITAL, sizes=(1, 1, 1, 1), gates=[],
  # review r11-rev-t6: health 3 -> 2 (the thread's three orbital buildings gave 7 health; now 5)
  eff=[('iHealth', 2), ('iHappiness', 1), slots([('HZ_ATHLETE', 1)])], props=[],
  flav=[('GROWTH', 5)],
  summary='orbital cities: +2 health, +1 happiness, 1 Athlete slot',
  pedia="In a habitat much of the work is done near the weightless hub, at docks, factories and laboratories, "
        "where bone and muscle waste as they do on a space station. An exercise bay beside the work places gives "
        "every shift its daily prescription: a treadmill whose harness pulls the runner down, a cycle, and a "
        "resistive device whose vacuum cylinders imitate a barbell, like the one used on the International Space "
        "Station. The bay is an extrapolation of present station practice to a working population of "
        "thousands.",
  strategy="Daily exercise for everyone who works in free fall makes an orbital city healthier and a little "
           "happier, and holds an Athlete. Space buildings cannot be bought with gold.",
  icon='A bright padded module with a treadmill, a cycle and a squat rack whose bar is held by two white cylinders. '
       'White, steel grey and orange straps.',
  splash=None)

B(key='HZ_BONE_DENSITY_CLINIC', kind='REG', name='Bone Density Clinic', tech=MF, adv='ADVISOR_SCIENCE',
  cats=ORBITAL, sizes=(1, 1, 1, 1), gates=[],
  eff=[('iHealth', 2), ('CommerceChanges', commerce(0, 10)), slots([('DOCTOR', 1)])], props=[('DISEASE', -15)],
  flav=[('GROWTH', 4), ('SCIENCE', 3)],
  summary='orbital cities: +2 health, +10 research, 1 Doctor slot, -15 disease per turn',
  pedia="Bone without load loses mineral as the bones of the very old do, and the people of a habitat must be "
        "watched. A clinic of this kind scans the hips and spine of everyone who works in low gravity, checks diet "
        "and vitamin D, and prescribes exercise and drugs that slow the loss of bone, as researchers have tried "
        "with the crews of the International Space Station. The clinic is an extrapolation of present space medicine.",
  strategy="Regular bone scans and treatment keep an orbital city healthy, cut disease, add research from the "
           "studies and hold a Doctor. Space buildings cannot be bought with gold.",
  icon='A scanning table with a C-shaped arm over it and a glowing image of a hip bone on a screen. Clinical white, '
       'pale blue and bone ivory.',
  splash=None)

B(key='HZ_SHORT_ARM_CENTRIFUGE', kind='REG', name='Short-Arm Centrifuge', tech=MF, adv='ADVISOR_GROWTH',
  cats=ORBITAL, sizes=(1, 1, 1, 1), gates=[pop_gate(39)],
  # review r11-rev-t6: health 2 -> 1 (the thread's orbital health 7 -> 5)
  eff=[('iHealth', 1), ('iHappiness', 1), ('CommerceChanges', commerce(0, 5))], props=[],
  flav=[('GROWTH', 4), ('SCIENCE', 2)],
  summary='orbital cities: +1 health, +1 happiness, +5 research; needs pop 40 (one-time gate)',
  pedia="A spinning habitat gives weight only near its rim, and people who work for months near the weightless "
        "hub could ride a short-arm centrifuge instead. Lying on a bed that turns a few metres from its axis, the "
        "rider feels weight return towards the feet. Bed-rest studies on Earth have tested short daily rides on "
        "such machines against the loss of muscle and bone. The building is an extrapolation of that research.",
  strategy="Daily rides under artificial weight keep the hub workers of a large orbital city healthy and add a little "
           "research. It can only be built in a city of some size, and like every space building not bought with "
           "gold.",
  icon='A long white arm turning in a round room, a person lying strapped on a bed at its end, feet outward. White, '
       'steel and soft blue light.',
  splash=None)

# ---------------------------------------------------------------- re-home proposals
# tools\rehome_check_r11.py: SAFE verdicts provisional until TECH_PLAN_R11.final exists (DECISIONS_R11 10).
REHOME = [
    ('UNIT_HZ_BARBER_SURGEON', 'unit', 'TECH_BATTLEFIELD_MEDICINE', BA,
     'The barber-surgeon IS the subject of Barbering (its pedia names Pare and the Company of Barber-Surgeons). Pack '
     'Type (round 8, batch MB): staged line changed in place. VERDICT: rehome_check_r11.py SAFE-EARLIER (2026-11-28, '
     're-run by review r11-rev-t6 on the FINAL plan: the same): cost column 53 -> 49.5, new grid 64 -> 59; nothing stranded. Its upgrade edges stay: Doctor -> '
     'Barber-Surgeon (MB merge) and Barber-Surgeon -> Surgeon; Doctor keeps its other target (Surgeon), so the earlier '
     'arrival does not hide the Doctor (hiding needs ALL targets), and the Barber-Surgeon\'s own window grows by 5 '
     'columns. Battlefield Medicine requires Barbering in the plan, so no player gets it out of order. Player and AIs '
     'are far from both columns.'),
    # review r11-rev-t6: BUILDING_PLASTIC_SURGERY_CLINIC WITHDRAWN - the final plan puts Plastic Surgery at new 117,
    # 12 columns after Modern Health Care (105); the author's own condition rejected 106 or later
    # (rehome_check_r11.py: SAFE-LATER, 6.5 cost columns later).
]

# ---------------------------------------------------------------- great people names (all dead; none in the game)
GP = [
    ('UNIT_DOCTOR', 'Galen', 'Greek physician, AD 129 - about 216; born at Pergamon, physician to its gladiators, wrote on exercise with the small ball'),
    ('UNIT_ARTIST', 'Philostratus', 'Greek sophist, about AD 170 - 250; wrote the Gymnasticus on the athletic trainer\'s art'),
    ('UNIT_DOCTOR', 'Gaspare Tagliacozzi', 'Italian surgeon, 1545-1599; De Curtorum Chirurgia per Insitionem (1597), rebuilding noses'),
    ('UNIT_DOCTOR', 'Horace Wells', 'American dentist, 1815-1848; nitrous oxide for drawing teeth, Hartford, December 1844'),
    ('UNIT_DOCTOR', 'Pehr Henrik Ling', 'Swedish gymnast and poet, 1776-1839; founded the Royal Central Institute of Gymnastics (1813)'),
    ('UNIT_GREAT_STATESMAN', 'Friedrich Ludwig Jahn', 'German educator, 1778-1852; first Turnplatz on the Hasenheide, Berlin (1811)'),
    ('UNIT_ARTIST', 'Miroslav Tyrs', 'Czech art historian, 1832-1884; co-founder of Sokol, Prague (1862)'),
    ('UNIT_MERCHANT', 'Eugen Sandow', 'Prussian-born strongman and showman, 1867-1925; a contest of physiques at the Royal Albert Hall (1901)'),
    ('UNIT_DOCTOR', 'Harold Gillies', 'New Zealand-born surgeon, 1882-1960; the Queen\'s Hospital, Sidcup (1917)'),
    ('UNIT_DOCTOR', 'Archibald McIndoe', 'New Zealand-born surgeon, 1900-1960; burned airmen at East Grinstead, the Guinea Pig Club'),
    ('UNIT_ARTIST', 'Henry Tonks', 'English surgeon and painter, 1862-1937; pastel portraits of the facially wounded at Sidcup'),
    ('UNIT_SCIENTIST', 'Valeri Polyakov', 'Russian physician-cosmonaut, 1942-2022; 437 days on Mir (1994-1995)'),
]

HINTS = [
    "The Royal Central Institute of Gymnastics, the Mirror's capstone, needs Palaestras, Barber's Bathhouses and "
    "Gymnastics Halls in your realm and makes every one of them pay off; units trained in its city carry the Mirror's "
    "tradition.",
    "Orbital cities of hundreds of citizens run short of health: the Mirror's Resistive Exercise Bay, Bone Density "
    "Clinic and Short-Arm Centrifuge are built for exactly that.",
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
    return sorted(PLAN_LM, key=lambda x: PLAN_LM[x]['x'])


def text_entries():
    out = []
    for t in tech_order():
        adv, fl, effx, qs, pedia, quote, strat, icon = TECHS[t]
        base = 'TXT_KEY_' + t
        out += [(base, PLAN_LM[t]['name']), (base + '_PEDIA', pedia), (base + '_QUOTE', quote), (base + '_STRATEGY', strat)]
    for e in SPEC:
        t = 'TXT_KEY_BUILDING_' + e['key']
        out += [(t, e['name']), (t + '_PEDIA', e['pedia']), (t + '_STRATEGY', e['strategy'])]
    return out


def main():
    missing = [t for t in PLAN_LM if t not in TECHS] + [t for t in TECHS if t not in PLAN_LM]
    if missing:
        sys.exit('techs not matching the plan (%s): %s - move the content of a dropped technology to its neighbour'
                 % (PLAN_SOURCE, missing))
    if USE_TRADITION and not TRADITION_KNOWN:
        print('TRADITION PENDING: PROMOTION_HZ_TRADITION_%s is not defined yet (batch NA); the capstone carries no '
              'FreePromoTypes block until it is - re-run this generator after NA is staged' % THREAD)
    for t in PROVISIONAL:
        print('PROVISIONAL: %s (cost_col %d = middle of the live %s technologies)' % (t, PLAN_LM[t]['cost_col'],
                                                                                    PLAN_LM[t]['era']))
    n = dict((k, sum(1 for e in SPEC if e['kind'] == k)) for k in ('REG', 'WW', 'NW'))
    xml = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch LM (round 11 "Grandeur", thread "the Mirror"): the care of the body - '
           '%d ordinary buildings (%d of them for orbital cities), %d World Wonders, %d National Wonder. Generated by '
           'HorizonsDev/staging/LM/_work/gen_lm.py -->' % (n['REG'], sum(1 for e in SPEC if is_space(e)), n['WW'], n['NW']),
           '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">',
           '\t<BuildingInfos>']
    for e in SPEC:
        xml += building_xml(e)
    xml += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    write(os.path.join(LM, 'Modules', 'Horizons', 'Horizons_LM_CIV4BuildingInfos.xml'), '\n'.join(xml))

    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, v in text_entries():
        txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % esc(v), '\t</TEXT>']
    txt += ['</Civ4GameText>', '']
    write(os.path.join(LM, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_LM_CIV4GameText.xml'), '\n'.join(txt))

    rows = ['type\tadvisor\tflavors\teffects\tquote_source']
    for t in tech_order():
        adv, fl, effx, qs = TECHS[t][:4]
        rows.append('\t'.join((t, adv, fl, effx, qs)))
    write(os.path.join(LM, 'techs_LM.tsv'), '\n'.join(rows) + '\n')

    art = ['id\tkind\tsubject\tbrief']
    for t in tech_order():
        art.append('\t'.join(('hz_tech_' + t[len('TECH_HZ_'):].lower(), 'icon', PLAN_LM[t]['name'] + ' (technology)',
                              TECHS[t][7] + ' One bold object that reads at 48 pixels; no text.')))
    for e in SPEC:
        i = 'hz_' + e['key'][len('HZ_'):].lower()
        art.append('\t'.join((i, 'icon', e['name'], e['icon'] + ' Button icon: one bold silhouette, readable at 64 px; no text.')))
        if e['kind'] != 'REG':
            label = 'World Wonder' if e['kind'] == 'WW' else 'National Wonder'
            art.append('\t'.join((i, 'splash', e['name'], e['splash'] + ' %s splash; no readable text.' % label)))
    write(os.path.join(LM, 'art_LM.tsv'), '\n'.join(art) + '\n')

    rh = ['type\tkind\told_tech\tnew_tech\twhy'] + ['\t'.join(r) for r in REHOME]
    write(os.path.join(LM, 'rehome_LM.tsv'), '\n'.join(rh) + '\n')
    gp = ['unit\tname\tnote'] + ['\t'.join(r) for r in GP]
    write(os.path.join(LM, 'gp_names_LM.tsv'), '\n'.join(gp) + '\n')
    write(os.path.join(LM, 'hints_LM.json'), json.dumps(HINTS, indent=2) + '\n')

    print('plan source: %s; written: %d buildings (%s), %d text entries, %d art rows, %d re-homes, %d great-people '
          'names, %d hints; USE_TRADITION=%s (promotion defined: %s)'
          % (PLAN_SOURCE, len(SPEC), ', '.join('%s %d' % kv for kv in sorted(n.items())), len(text_entries()),
             len(art) - 1, len(REHOME), len(GP), len(HINTS), USE_TRADITION, TRADITION_KNOWN))
    for e in SPEC:
        print('  %-3s %-30s %-30s %6d  %s' % (e['kind'], e['key'], e['tech'], cost(e['tech'], e['kind']), e['summary']))


if __name__ == '__main__':
    main()
