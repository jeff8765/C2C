# -*- coding: ascii -*-
"""Generator for Horizons batch JR (round 14 "Cavalcade"): the thread "the Ambulance" - emergency medicine and blood.

    python gen_jr.py

ONE table (the data section below) holds every name, number and text of the batch. It writes:
  Modules\\Horizons\\Horizons_JR_CIV4BuildingInfos.xml        10 ordinary buildings, 2 World Wonders, capstone
  XML\\GameText\\Modules\\Horizons\\Horizons_JR_CIV4GameText.xml   buildings and the four texts of the 4 technologies
  techs_JR.tsv, art_JR.tsv
Prices come from content\\r14\\tools\\cost_r14.py at every run. Edit here and re-run; never hand-edit the generated
files. notes_JR.md is by hand. Pattern: gen_nx.py of this author (after HZ\\staging\\RK\\_work\\gen_rk.py).
"""
import io, os, sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
BATCH_DIR = os.path.dirname(HERE)
R14 = os.path.dirname(os.path.dirname(BATCH_DIR))
sys.path.insert(0, os.path.join(R14, 'tools'))
import cost_r14  # noqa: E402  (read-only: prices)

BATCH, TITLE, SUBJECT = 'JR', 'the Ambulance', 'emergency medicine and blood'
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


DOC = 'SPECIALIST_DOCTOR'
PREP = 'HZ_PREPAREDNESS'          # the pack's disaster-readiness property (round 8, YP; used by CR CU CH ...)
BLB, PAR, TRA, EMP = ('TECH_HZ_BLOOD_BANKING', 'TECH_HZ_PARAMEDICINE', 'TECH_HZ_TRAUMA_SYSTEMS',
                      'TECH_HZ_EMERGENCY_PRESERVATION')
BATTLEFIELD = 'TECH_BATTLEFIELD_MEDICINE'   # live, Renaissance, column 64 - home of Larrey's wonder (DECISIONS_R14 12)
ORDER = [BLB, PAR, TRA, EMP]

# ====================================================================================== THE TABLE
# ---------------------------------------------------------------- technologies
# type: (advisor, flavors, effect, quote_source, pedia, quote, strategy, icon brief)
TECHS = {}
TECHS[BLB] = (
    'ADVISOR_GROWTH', 'FLAVOR_GROWTH:5;FLAVOR_SCIENCE:3', '',
    'Peyton Rous and J. R. Turner, "The preservation of living red blood cells in vitro. I. Methods of '
    'preservation", The Journal of Experimental Medicine 23 (2), 1 February 1916, pp. 219-237, abstract; verified '
    'verbatim by the reviewer in the full text at Europe PMC (PMC2125399, read 2026-12-06)',
    "Blood could not be stored until it could be kept from clotting, and it could not be given safely until it was "
    "matched. In 1901 Karl Landsteiner in Vienna distinguished the main human blood groups, work for which he received "
    "the Nobel Prize in 1930. In 1914 the Belgian doctor Albert Hustin and the Argentine doctor Luis Agote transfused blood that "
    "had been kept from clotting with sodium citrate, and in 1916 Peyton Rous and J. R. Turner in New York found that "
    "citrate with glucose kept blood cells intact for about four weeks. In 1917 the American army doctor Oswald "
    "Robertson stored bottles of donated blood at casualty clearing stations on the Western Front. Sergei Yudin "
    "organised the first blood bank at the Sklifosovsky Institute in Moscow in 1930, Frederic Duran-Jorda supplied "
    "Barcelona from stored blood in the Spanish Civil War, and in 1937 Bernard Fantus named the blood bank at Cook "
    "County Hospital in Chicago. From 1940 Edwin Cohn separated plasma into albumin and other fractions, and in 1950 "
    "the plastic bag replaced the breakable glass bottle.",
    '"...the cells remain intact for about 4 weeks." - Peyton Rous and J. R. Turner, 1916',
    "Blood Banking brings the blood bank, the donor session, the plasma fractionation plant and the casualty "
    "department.",
    'A glass bottle of dark red blood with a paper label hanging upside down from a metal stand, a rubber tube below. '
    'Deep red, clear glass and steel.')
TECHS[PAR] = (
    'ADVISOR_GROWTH', 'FLAVOR_GROWTH:5;FLAVOR_SCIENCE:2', '',
    'Title of the report of the Committees on Trauma and on Shock of the National Academy of Sciences - National '
    'Research Council, Washington, 1966; title verified by the reviewer in the NCBI Bookshelf record of the report '
    '(NBK222962, read 2026-12-06) - an epigraph from the primary document',
    "Until the 1960s an ambulance in many places was a vehicle from the police or an undertaker, and it brought the "
    "injured to hospital fast but with little more than first aid. In 1966 a report of the American National Academy "
    "of Sciences estimated that up to 50,000 deaths a year resulted from untrained ambulance crews and the lack of "
    "suitable hospitals within reach. In Belfast the cardiologist Frank Pantridge had already fitted an ambulance with "
    "a portable defibrillator in 1965, the start of his mobile coronary care unit, and by 1968 his machine weighed only "
    "three kilograms. In Pittsburgh the anaesthetist Peter Safar, a pioneer of cardiopulmonary resuscitation, trained "
    "the crews of the Freedom House Ambulance Service from 1967 in a course of some three hundred hours. The curriculum "
    "written for them became the basis of the first national paramedic curriculum of the United States, adopted in "
    "1975, and Miami, Los Angeles and other cities followed. Treatment now began at the roadside.",
    '"Accidental Death and Disability: The Neglected Disease of Modern Society." - title of the report of the National '
    'Academy of Sciences, 1966',
    "Paramedicine brings the dispatch centre, the paramedic school, the air rescue base, the regional transfusion "
    "centre, the Freedom House Ambulance Service and the National Blood Service, the crown of the thread.",
    'A white ambulance with a red stripe and a single blue roof light, its rear doors open, seen from behind. White, '
    'red and blue.')
TECHS[TRA] = (
    'ADVISOR_GROWTH', 'FLAVOR_GROWTH:5;FLAVOR_SCIENCE:2;FLAVOR_MILITARY:1', '',
    'Walt Whitman, "The Wound-Dresser" (first printed as "The Dresser" in Drum-Taps, 1865), section 2; verified '
    'verbatim by the reviewer in Leaves of Grass, 1891-92 edition, Project Gutenberg eBook 1322 (read 2026-12-06). '
    'Replaces the author\'s Cowley golden-hour saying, undated and known only through hospital web pages',
    "Severe injury kills in a pattern of its own: much of it within minutes or hours, from bleeding and shock. The "
    "Birmingham Accident Hospital in England, opened in 1941, was the first hospital built to treat the injured rather "
    "than the sick. In Baltimore the surgeon R Adams Cowley, who had seen the wounded of the Second World War, built a "
    "centre for shock and trauma at the University of Maryland in the 1960s and taught that the first hour after an "
    "injury decides most outcomes, the golden hour. On 16 March 1966 Cook County Hospital in Chicago opened the first "
    "civilian shock trauma unit. In the early 1970s Maryland became the first American state with a statewide system "
    "of emergency medical services, in which ambulances and helicopters took each casualty to the hospital best able "
    "to treat the injury, and a study of 1986 found survival after accidents there two and a half times the national "
    "average. Trauma centres graded by their resources spread across the country, numbering 165 by 1985.",
    '"Bearing the bandages, water and sponge, / Straight and swift to my wounded I go..." - Walt Whitman, The '
    'Wound-Dresser, 1865',
    "Trauma Systems brings the Trauma Centre, which replaces the casualty department.",
    'A red helicopter landing on a hospital roof marked with a white circle, its rotor blurred. Red, white and grey '
    'concrete.')
TECHS[EMP] = (
    'ADVISOR_GROWTH', 'FLAVOR_GROWTH:5;FLAVOR_SCIENCE:4', '',
    'ClinicalTrials.gov record NCT01042015, "Emergency Preservation and Resuscitation for Cardiac Arrest From '
    'Trauma" (EPR-CAT), brief summary - verbatim from the registry API (fetched 2026-12-05); an epigraph from a '
    'primary document',
    "A patient whose heart has stopped from loss of blood after a gunshot or stab wound almost never survives, however "
    "quickly the surgeons work, because the brain cannot wait for the bleeding to be stopped. Emergency preservation and "
    "resuscitation proposes to buy that time with cold: a large flow of ice-cold saline pumped into the aorta cools the "
    "brain and body to about ten degrees, slowing their need for oxygen, while surgeons repair the injuries; then the "
    "circulation is restored and the body slowly rewarmed by a heart-lung machine. The method grew from laboratory work "
    "at the University of Pittsburgh's Safar Center for Resuscitation Research, named after the pioneer of "
    "resuscitation. A clinical trial began in 2016 and was stopped in 2025 because too few patients could be enrolled "
    "for so demanding a treatment. Emergency Preservation imagines the method made routine: hospitals and their crews "
    "able to hold a dying patient in cold suspension for an hour or more.",
    '"The goal of this study is to rapidly cool trauma victims who have suffered cardiac arrest from bleeding with a '
    'flush of ice-cold sodium chloride to preserve the patient..." - EPR-CAT trial record',
    "Emergency Preservation brings the Emergency Preservation Unit, a late hospital for cities with a hospital and "
    "power.",
    'A pale blue frosted capsule-like stretcher with a clear lid, cold vapour curling from its edges. Ice blue, white '
    'and steel.')

# ---------------------------------------------------------------- buildings
SPEC = []


def B(**k):
    k.setdefault('cats', EARTH)
    k.setdefault('gp', None)
    k.setdefault('nuke', False)
    SPEC.append(k)


BANK, DONOR, PLASMA, CASUALTY, DISPATCH, PSCHOOL, AIR, RTC, TRAUMA, EPU = (
    'BUILDING_HZ_BLOOD_BANK', 'BUILDING_HZ_BLOOD_DONOR_HALL', 'BUILDING_HZ_PLASMA_FRACTIONATION_PLANT',
    'BUILDING_HZ_CASUALTY_DEPARTMENT', 'BUILDING_HZ_AMBULANCE_DISPATCH_CENTRE', 'BUILDING_HZ_PARAMEDIC_SCHOOL',
    'BUILDING_HZ_AIR_RESCUE_BASE', 'BUILDING_HZ_REGIONAL_TRANSFUSION_CENTRE', 'BUILDING_HZ_TRAUMA_CENTRE',
    'BUILDING_HZ_EMERGENCY_PRESERVATION_UNIT')
# live hospital line, listed in full so that a PrereqOrBuildings gate survives the upgrade (PRIMER 4.1): Hospital and
# Medical Clinic are replaced by the Healthcare Megacomplex at Picotechnology (Regular_CIV4BuildingInfos.xml)
HOSP = ['BUILDING_HOSPITAL', 'BUILDING_MEDICAL_CLINIC', 'BUILDING_HEALTHCARE_MEGACOMPLEX']
FIELD = ['BUILDING_FIELD_HOSPITAL', 'BUILDING_HEALTHCARE_MEGACOMPLEX']    # Field Hospital -> Megacomplex (same file)

# ------------------------------------------------------------------ Battlefield Medicine (live, Renaissance) - re-homed wonder
B(key='HZ_LARREYS_FLYING_AMBULANCES', kind='WW', name="Larrey's Flying Ambulances", tech=BATTLEFIELD,
  adv='ADVISOR_MILITARY', sizes=(2, 0, 1, 2),
  gates=[('iPrereqPopulation', 5), ('PrereqOrBuildings', blist(FIELD))],
  eff=[('iWarWearinessModifier', -25), ('iHealRateChange', 10), ('iHealth', 2), ('CommerceChanges', commerce(0, 0, 2))],
  gp=('UNIT_DOCTOR', 2), props=[(PREP, 4)], flav=[('MILITARY', 3), ('GROWTH', 3)], nuke=False,
  summary='-25 percent war weariness, units heal faster (+10), +2 health, +2 culture, Great Doctor points, '
          'preparedness 4; needs pop 5 and a Field Hospital (or its successor)',
  pedia="Dominique Jean Larrey, a French surgeon who joined the Army of the Rhine in 1792, saw how fast the light "
        "carriages of the horse artillery moved across a battlefield and built carriages of his own to carry the "
        "wounded: the flying ambulances, light sprung vehicles with trained crews of drivers, orderlies and "
        "stretcher-bearers that went in while the fighting was still on. He showed their worth at Metz in 1793. Larrey "
        "laid down that the wounded were to be treated in order of the seriousness of their injuries, regardless of "
        "rank or nationality, and enemy soldiers were treated with the French. He served as Napoleon's chief surgeon "
        "in Italy and Egypt and became surgeon-in-chief of the Imperial Guard.",
  strategy="The first ambulances that went into battle lower war weariness, help units heal and bring health and "
           "Great Doctors. It needs a Field Hospital in the city.",
  icon='A light two-wheeled covered horse carriage with a plain canvas top, racing over grass. Dark '
       'green, tan canvas and brown.',
  splash='A battlefield of the French Revolutionary Wars in 1793: through cannon smoke, light two-wheeled covered '
         'carriages drawn by galloping horses come forward, and orderlies in blue coats lift a wounded soldier onto a '
         'stretcher while a surgeon in a bicorne hat directs them. Smoke grey, French blue, green fields and red.')

# ------------------------------------------------------------------ Blood Banking (Atomic, cost_col 85)
B(key='HZ_BLOOD_BANK', kind='REG', name='Blood Bank', tech=BLB, adv='ADVISOR_GROWTH', sizes=(1, 1, 1, 1),
  gates=[('PrereqOrBuildings', blist(HOSP))],
  eff=[('iHealRateChange', 5), ('iHealth', 3)], props=[], flav=[('GROWTH', 4)], replaced_by=[RTC],
  summary='+3 health, units heal faster (+5); needs a Hospital line building; replaced by the Regional Transfusion '
          'Centre',
  pedia="A blood bank collects blood from donors, tests and types it, keeps it from clotting and holds it cold until "
        "a patient needs it. The name was coined in 1937 by Bernard Fantus at Cook County Hospital in Chicago, whose "
        "hospital laboratory preserved, refrigerated and stored donated blood so that it could be drawn on like money "
        "in an account. Each unit is labelled with its group, checked against the patient's blood before it is given, "
        "and used or discarded within a few weeks. With stored blood on hand surgeons could attempt longer operations, "
        "and mothers bleeding after childbirth and the victims of accidents could be given blood at once.",
  strategy="A cold store of typed blood beside the hospital adds health and helps units heal. It is replaced by the "
           "Regional Transfusion Centre, which keeps all of its effects.",
  icon='A white refrigerator cabinet with a glass door, rows of dark red blood bags hanging inside. White, deep red and '
       'chrome.',
  splash=None)

B(key='HZ_BLOOD_DONOR_HALL', kind='REG', name='Blood Donor Hall', tech=BLB, adv='ADVISOR_GROWTH', sizes=(1, 1, 1, 1),
  gates=[],
  eff=[('iHealth', 1), ('iHappiness', 1), ('CommerceChanges', commerce(0, 0, 1))], props=[],
  flav=[('GROWTH', 3), ('CULTURE', 1)],
  summary='+1 health, +1 happiness, +1 culture',
  pedia="In 1921 Percy Lane Oliver, honorary secretary of the Camberwell division of the British Red Cross, set up the world's first blood donor "
        "service in London, whose volunteers were registered, typed and called when a hospital needed them; by "
        "1925 it served almost five hundred patients. Later services took the needle to the donor: a team "
        "with folding beds, bottles or bags and a cold box set up for a day in a town hall, a church hall or a "
        "factory canteen, and neighbours came in turn, gave about half a litre each, and were given tea and a biscuit "
        "before they went back to work. Giving blood became a common civic act in many countries.",
  strategy="A session where neighbours give blood adds health, a little contentment and a little culture to any city. "
           "Two of them are needed for the National Blood Service.",
  icon='A folding camp bed in a hall with a donor\'s arm on a pillow and a small bag filling beside it, a tea cup on '
       'a stool. Cream, red and wood brown.',
  splash=None)

B(key='HZ_PLASMA_FRACTIONATION_PLANT', kind='REG', name='Plasma Fractionation Plant', tech=BLB,
  adv='ADVISOR_ECONOMY', sizes=(1, 1, 1, 2), gates=[('bPrereqPower', 1), ('PrereqOrBuildings', blist(HOSP))],
  eff=[('YieldChanges', yields(0, 1)), ('CommerceChanges', commerce(4)), ('iHealth', 2)], props=[('WATER_POLLUTION', 1)],
  flav=[('GOLD', 3), ('GROWTH', 3)],
  summary='+1 production, +4 gold, +2 health, water pollution 1; needs power and a Hospital line building',
  pedia="Blood plasma, the straw-coloured liquid in which the cells float, holds many proteins, and each can be "
        "separated and used on its own. During the Second World War the American chemist Edwin Cohn worked out how to "
        "split plasma into fractions and so isolated serum albumin, which holds fluid in the blood vessels and keeps "
        "them from collapsing in a patient in shock. A "
        "fractionation plant pools large volumes of donated plasma and draws from it albumin, clotting factors for "
        "people with haemophilia, immunoglobulins and other medicines, each purified, tested and sold.",
  strategy="A plant that turns pooled plasma into medicines adds gold, health and a little production to a powered "
           "city with a hospital. Two of them are needed for the National Blood Service.",
  icon='A row of tall stainless-steel tanks with pipes and a pale yellow liquid in a glass sight tube. Steel, pale '
       'yellow and white.',
  splash=None)

B(key='HZ_CASUALTY_DEPARTMENT', kind='REG', name='Casualty Department', tech=BLB, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 1), gates=[('PrereqOrBuildings', blist(HOSP))],
  eff=[('iHealth', 3)], props=[(PREP, 3)], flav=[('GROWTH', 4)], replaced_by=[TRAUMA],
  summary='+3 health, preparedness 3; needs a Hospital line building; replaced by the Trauma Centre',
  pedia="The casualty department, later called the accident and emergency department or the emergency room, is the "
        "door of the hospital that never shuts. Anyone hurt or suddenly ill can walk in or be carried in at any hour, "
        "and a nurse decides who is seen first by how badly they are hurt, not by when they came. As more people were "
        "hurt on the roads and in factories in the twentieth century, hospitals gave the department its own "
        "doctors, resuscitation rooms, X-ray and theatres close at hand, and the department became the place where a "
        "town met its hospital.",
  strategy="The door that never shuts adds health and makes the city better prepared for disaster. It is replaced by "
           "the Trauma Centre, which keeps all of its effects.",
  icon='A hospital entrance at night with a lit sign box above double doors and a stretcher trolley outside. Night '
       'blue, white light and red.',
  splash=None)

# ------------------------------------------------------------------ Paramedicine (Atomic, cost_col 85)
B(key='HZ_AMBULANCE_DISPATCH_CENTRE', kind='REG', name='Ambulance Dispatch Centre', tech=PAR, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 1), gates=[('bPrereqPower', 1)],
  eff=[('iHealth', 2)], props=[(PREP, 3), ('DISEASE', -2)], flav=[('GROWTH', 4)],
  summary='+2 health, preparedness 3, disease -2; needs power',
  pedia="A dispatch centre answers the emergency telephone number and sends the nearest free crew. The first such "
        "number in the world, 999, was announced in London on 30 June 1937, two years after a fire in which five "
        "women died; other countries followed with numbers of their own. The call-taker "
        "asks set questions to judge how urgent the call is, the dispatcher follows every ambulance on a board and "
        "later on a screen, and the crew is told the way while still on the road. A good centre sends the right crew "
        "first to the patients who need it most, warns the hospital what is coming and keeps track of outbreaks of "
        "illness that show in its calls.",
  strategy="One number and the nearest crew add health, readiness for disaster and some protection against the "
           "spread of disease to a powered city.",
  icon='A large wall map with coloured pins and a headset lying on a desk below it. Map cream, red pins and black.',
  splash=None)

B(key='HZ_PARAMEDIC_SCHOOL', kind='REG', name='Paramedic School', tech=PAR, adv='ADVISOR_GROWTH', sizes=(1, 1, 1, 1),
  gates=[('PrereqOrBuildings', blist(HOSP))],
  eff=[('iHealRateChange', 10), ('iHealth', 1), ('SpecialistCounts', specialists([(DOC, 1)]))],
  props=[('EDUCATION', 3), (PREP, 2)], flav=[('GROWTH', 4), ('SCIENCE', 1)],
  summary='+1 health, units heal faster (+10), 1 Doctor slot, education 3, preparedness 2; needs a Hospital line '
          'building',
  pedia="A paramedic school teaches what an ambulance crew may do before the hospital: open an airway, restart a "
        "heart with a defibrillator, put up a drip, give drugs by standing orders and judge who must be taken where. "
        "The first such course in the United States trained the crews of the Freedom House Ambulance Service in "
        "Pittsburgh from 1967, and the curriculum written for them was adopted by the federal government in 1975. "
        "Students learn on mannequins and in hospital wards, then ride with experienced crews until they can lead a "
        "call themselves.",
  strategy="A school for ambulance crews adds health, a place for a doctor and education, and units in the city heal "
           "faster.",
  icon='A resuscitation training mannequin lying on a mat with a defibrillator case open beside it. Skin tone, blue '
       'mat and orange case.',
  splash=None)

B(key='HZ_AIR_RESCUE_BASE', kind='REG', name='Air Rescue Base', tech=PAR, adv='ADVISOR_GROWTH', sizes=(1, 1, 1, 2),
  gates=[('bPrereqPower', 1)],
  eff=[('iHealth', 2), ('iHappiness', 1)], props=[(PREP, 4)], flav=[('GROWTH', 3), ('MILITARY', 1)],
  summary='+2 health, +1 happiness, preparedness 4; needs power',
  pedia="Aircraft first carried the wounded in the First World War; in 1917 a British aeroplane flew a soldier of the Camel Corps shot in the ankle to hospital in 45 minutes, and helicopters took over the work in the Korean "
        "War, flying casualties from the front to field hospitals and hospital ships. Civilian air rescue followed: a "
        "base keeps a helicopter, a pilot, a doctor or paramedic and a winch ready by day and often by night, to reach "
        "mountains, coasts, motorways and remote farms in minutes and fly the patient straight to the right hospital, "
        "as R Adams Cowley's helicopters did for the injured of Maryland from the 1970s onward.",
  strategy="A helicopter with a doctor on board adds health and contentment and makes a powered city better prepared "
           "for disaster.",
  icon='A red and white rescue helicopter on a round pad beside a small hangar, a winch arm over its door. Red, white '
       'and grass green.',
  splash=None)

B(key='HZ_REGIONAL_TRANSFUSION_CENTRE', kind='REG', name='Regional Transfusion Centre', tech=PAR,
  adv='ADVISOR_GROWTH', sizes=(1, 1, 1, 2), gates=[('PrereqOrBuildings', blist(HOSP))],
  eff=[('iHealRateChange', 5), ('iHealth', 5), ('CommerceChanges', commerce(2))], props=[(PREP, 2)],
  flav=[('GROWTH', 5), ('GOLD', 1)],
  summary='+5 health, +2 gold, units heal faster (+5), preparedness 2; needs a Hospital line building; replaces the '
          'Blood Bank',
  pedia="A regional transfusion centre serves all the hospitals of a province from one place. Its teams run the donor "
        "sessions of the region; its laboratories test every donation, and from 1950, when the plastic bag replaced "
        "the glass bottle, it could split each one into red cells, plasma and platelets, so that one gift served "
        "several patients. Vans and later couriers carry the stock to hospitals every day and in an emergency at any "
        "hour. The centres keep the records of donors and of rare groups, and they can call on one another when one "
        "region runs short.",
  strategy="One centre that supplies a whole province adds health and some gold and helps units heal. It replaces the "
           "Blood Bank and keeps all of its effects.",
  icon='A white van with an open back loaded with blue cool boxes in front of a modern low building. White, blue and '
       'red.',
  splash=None)

B(key='HZ_FREEDOM_HOUSE_AMBULANCE_SERVICE', kind='WW', name='Freedom House Ambulance Service', tech=PAR,
  adv='ADVISOR_GROWTH', sizes=(2, 0, 1, 3),
  gates=[('iPrereqPopulation', 10), ('PrereqOrBuildings', blist([PSCHOOL]))],
  eff=[('iHealth', 5), ('iHappiness', 2), ('CommerceChanges', commerce(3, 0, 4)),
       ('SpecialistCounts', specialists([(DOC, 2)]))],
  gp=('UNIT_DOCTOR', 3), props=[(PREP, 10)], flav=[('GROWTH', 6), ('CULTURE', 2)], nuke=False,
  summary='+5 health, +2 happiness, +3 gold, +4 culture, 2 Doctor slots, Great Doctor points, preparedness 10; needs '
          'pop 10 and a Paramedic School',
  pedia="Freedom House Ambulance Service was founded in 1967 in the Hill District of Pittsburgh, a poor and mostly "
        "Black neighbourhood where the police wagon that served as an ambulance often came late. It was funded from "
        "the federal War on Poverty and the Maurice Falk Fund and staffed entirely by African Americans, its first "
        "twenty-five recruits men from the district. The anaesthetist Peter Safar designed their training, a course of "
        "32 weeks and 300 hours, and the young doctor Nancy Caroline became the service's first medical director. In "
        "its first year it answered almost 5,800 calls. Its curriculum became the first national paramedic standard, "
        "but the city withdrew its support and the service was closed in 1975.",
  strategy="The first paramedic service of its kind brings health, contentment, Great Doctors and places for doctors, "
           "and makes the city much better prepared. It needs a Paramedic School in the city.",
  icon='A boxy white 1960s ambulance van with a red light on the roof, parked on a steep city street. White, red and '
       'brick brown.',
  splash='A steep street of brick row houses in Pittsburgh in the late 1960s: a boxy white ambulance van with a red '
         'roof light has stopped, and two young Black paramedics in white uniforms kneel beside a patient on the '
         'sidewalk with an oxygen bottle and a heavy defibrillator case while neighbours watch from the steps. Brick '
         'red, white, grey sky and red light.')

B(key='HZ_CAPSTONE_AMBULANCE', kind='NW', name='National Blood Service', tech=PAR, adv='ADVISOR_GROWTH',
  capstone='AMBULANCE', sizes=(1, 0, 0, 2),
  gates=[('PrereqAmountBuildings', amount([(DONOR, 2), (PLASMA, 2)])), ('bForceNoPrereqScaling', 1)],
  # capstone pass (DECISIONS_R14 23 / 25): investment counting copies = 3370 + 2 x 1685 + 2 x 1685 = 10110,
  # bar 1.5 x 5.24 x 10.110 = 79.5; per-copy rewards raised and extended to the Trauma Centre, health 2 -> 3
  eff=[('iHealth', 3),
       ('GlobalBuildingExtraCommerces', gbec([(DONOR, (3,)), (PLASMA, (4,)), (RTC, (3, 1)), (TRAUMA, (2,))]))],
  gp=('UNIT_DOCTOR', 2), props=[(PREP, 5)], flav=[('GROWTH', 5), ('GOLD', 2)],
  summary='capstone: every Blood Donor Hall +3 gold, Plasma Fractionation Plant +4 gold, Regional Transfusion Centre '
          '+3 gold +1 research, Trauma Centre +2 gold; +3 '
          'health, Great Doctor points, preparedness 5; needs 2 Blood Donor Halls and 2 Plasma Fractionation Plants '
          '(not scaled by map size)',
  pedia="War taught nations to treat blood as a public supply. In 1936 Frederic Duran-Jorda organised blood banks for "
        "the Republican side in the Spanish Civil War; he fled to Britain in 1938 and worked with Janet Vaughan at "
        "Hammersmith Hospital on a system of blood banks for London. From 1940 the Blood for Britain project collected "
        "blood in New York hospitals and sent the plasma across the Atlantic. In 1946 Britain set up its National Blood "
        "Transfusion Service, the first national service of its kind, which collected blood from donors across "
        "the country and supplied its hospitals. Other countries built national and Red Cross services of their own.",
  strategy="A national service of voluntary donors strengthens every donor hall, plasma plant and transfusion centre "
           "you own. It needs two Blood Donor Halls and two Plasma Fractionation Plants in your empire.",
  icon='A wire rack of glass blood bottles with paper labels in a cold room, one bottle lifted by a gloved hand. Red, '
       'white and navy.',
  splash='A wartime blood depot in the 1940s: rows of glass bottles of blood and pale plasma stand on racks in a cold '
         'room, nurses in white caps label them, and volunteers in coats queue at a door under a poster of a red drop. '
         'Red, white, cream and dark green.')

# ------------------------------------------------------------------ Trauma Systems (Atomic, cost_col 85)
B(key='HZ_TRAUMA_CENTRE', kind='REG', name='Trauma Centre', tech=TRA, adv='ADVISOR_GROWTH', sizes=(1, 1, 1, 2),
  gates=[('PrereqOrBuildings', blist(HOSP))],
  eff=[('iWarWearinessModifier', -10), ('iHealth', 5), ('SpecialistCounts', specialists([(DOC, 1)]))],
  props=[(PREP, 5)], flav=[('GROWTH', 5), ('MILITARY', 1)],
  summary='+5 health, -10 percent war weariness, 1 Doctor slot, preparedness 5; needs a Hospital line building; '
          'replaces the Casualty Department',
  pedia="A trauma centre keeps surgeons, anaesthetists, operating theatres, scanners and blood ready at every hour for "
        "the badly injured, who are brought straight to it past nearer hospitals. A team meets each patient at the door "
        "and works to a fixed order: airway, breathing, circulation, then everything else. The first hospital built "
        "for the injured alone was the Birmingham Accident Hospital in England, opened in 1941; in the United States "
        "Cook County Hospital in Chicago opened a civilian shock trauma unit in 1966. Centres are graded by what they "
        "can do, and the most capable also teach and do research.",
  strategy="A surgeon in the house at any hour adds much health, a place for a doctor and readiness for disaster, and "
           "softens war weariness. It replaces the Casualty Department and keeps all of its effects.",
  icon='A bright operating theatre with a round multi-lamp light over an empty table and a monitor beside it. White, '
       'surgical green and steel.',
  splash=None)

# ------------------------------------------------------------------ Emergency Preservation (Transhuman, cost_col 121)
B(key='HZ_EMERGENCY_PRESERVATION_UNIT', kind='REG', name='Emergency Preservation Unit', tech=EMP,
  adv='ADVISOR_GROWTH', sizes=(1, 1, 1, 3), gates=[('bPrereqPower', 1), ('PrereqOrBuildings', blist(HOSP))],
  eff=[('iHealRateChange', 10), ('iHealth', 5), ('SpecialistCounts', specialists([(DOC, 1)]))],
  gp=('UNIT_DOCTOR', 1), props=[(PREP, 6)], flav=[('GROWTH', 5), ('SCIENCE', 2)],
  summary='+5 health, units heal faster (+10), 1 Doctor slot, Great Doctor points, preparedness 6; needs power and a '
          'Hospital line building',
  pedia="An emergency preservation unit would stand beside the operating theatres of a trauma hospital with pumps, "
        "heat exchangers and tanks of ice-cold saline ready at all times. When a patient arrives whose heart has "
        "stopped from bleeding, the team would flush the cold solution through the aorta and bring the brain down to "
        "about ten degrees within minutes, so that surgeons can repair the wounds without the clock of a starving "
        "brain; a heart-lung machine would then restore the blood and warm the body slowly. The method has been "
        "tried only in a few patients in a trial that was stopped in 2025; a unit of this kind assumes it made safe "
        "and routine.",
  strategy="A late hospital that holds the dying in cold suspension adds much health, a place for a doctor and Great "
           "Doctors, and units in the city heal faster. It needs power and a hospital.",
  icon='A sleek pale-blue capsule bed with frost on its clear canopy and thick insulated hoses at its foot. Ice blue, '
       'white and steel.',
  splash=None)


# ====================================================================================== WRITE
def main():
    import emit_jr as X
    if sorted(TECHS) != sorted(PLAN_MINE):
        sys.exit('techs not matching the plan: %s / %s' % (sorted(TECHS), sorted(PLAN_MINE)))
    entries, art = X.write_all(sys.modules[__name__])
    print('written: %d buildings, %d text entries, %d art rows' % (len(SPEC), len(entries), len(art) - 1))
    for e in SPEC:
        print('  %-3s %-38s %-31s %6d  %s' % (e['kind'], e['key'], e['tech'], cost(e), e['summary']))


if __name__ == '__main__':
    sys.path.insert(0, HERE)
    sys.modules.setdefault('gen_jr', sys.modules[__name__])
    main()
