# -*- coding: ascii -*-
"""Generator for Horizons batch JU (round 14 "Cavalcade", Part I thread "the Lamp-bearer": nursing).

    python gen_ju.py

ONE table (TECHS and SPEC below) holds every name, number and text of the batch. It writes (through emit_th5.py):
  Modules\\Horizons\\Horizons_JU_CIV4BuildingInfos.xml        10 ordinary buildings, 2 World Wonders, capstone
  XML\\GameText\\Modules\\Horizons\\Horizons_JU_CIV4GameText.xml   buildings + the four texts of the 4 technologies
  techs_JU.tsv, _work\\art_JU.tsv, _work\\table_ju.md
Technology rows are the plan's (content\\r14\\plan\\techs_r14.tsv); prices from content\\r14\\tools\\cost_r14.py.
Edit here and re-run; never hand-edit the generated files. Model: HZ\\staging\\RK. notes_JU.md is by hand.
"""
import os, sys
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from emit_th5 import commerce, yields, blist, gbec, amount, specialists, culture_doubling  # noqa: E402
import emit_th5 as X  # noqa: E402

BATCH = 'JU'
TITLE = 'the Lamp-bearer'
OUT = os.path.dirname(HERE)
EARTH = ['MAPCATEGORY_EARTH']

TN, IC, PC, CR = ('TECH_HZ_TRAINED_NURSING', 'TECH_HZ_INTENSIVE_CARE', 'TECH_HZ_PALLIATIVE_CARE',
                  'TECH_HZ_CARE_ROBOTICS')
ORDER = [TN, IC, PC, CR]


# ====================================================================================== THE TABLE
# ---------------------------------------------------------------- technologies
TECHS = {}
TECHS[TN] = dict(
    adv='ADVISOR_GROWTH', flav='FLAVOR_GROWTH:6;FLAVOR_SCIENCE:2', eff='',
    qsrc='Florence Nightingale, Notes on Nursing: What It Is, and What It Is Not (1859), chapter "Ventilation and '
         'warming" preface section - verified verbatim in the Project Gutenberg text, ebook 12439 '
         '(gutenberg.org/cache/epub/12439/pg12439.txt, read 2026-12-05)',
    pedia="For most of history the sick were nursed by their families, by religious orders, or by hired attendants "
          "with no training at all. In 1836 the pastor Theodor Fliedner and his wife Friederike opened a hospital "
          "and deaconess training centre at Kaiserswerth on the Rhine, where women learned both theology and "
          "nursing, and Florence Nightingale spent some months there in 1850 and 1851. After the Crimean War a "
          "public fund raised in her honour paid for the Nightingale Training School at St Thomas' Hospital in "
          "London, opened on 9 July 1860, the first secular nursing school in the world. Her Notes on Nursing "
          "(1859) became the cornerstone of its teaching. In Liverpool from 1859 William Rathbone sent a trained "
          "nurse into the homes of the poor, the start of district nursing, and Nightingale nurses took charge of "
          "workhouse infirmaries and hospital wards across Britain and abroad. Nursing became a trained, salaried "
          "profession for women, and in the next century a registered one.",
    quote='"And what nursing has to do in either case, is to put the patient in the best condition for nature to act '
          'upon him." - Florence Nightingale, Notes on Nursing, 1859',
    strat="Trained Nursing brings the Nursing School, the Deaconess House, the Nurses' Home, the District Nurses' "
          "Station, the School Nurse's Room and the Scutari Barrack Hospital.",
    icon='A small oil lamp of the Crimean kind, a lantern with a folded paper shade, glowing warmly. Warm gold light, '
         'dark brass and white.')
TECHS[IC] = dict(
    adv='ADVISOR_GROWTH', flav='FLAVOR_GROWTH:6;FLAVOR_SCIENCE:3', eff='',
    qsrc='H. C. Lassen, The Lancet, 3 January 1953, vol. 1 (6749), pp. 37-41 - the title of the paper, as PubMed '
         'gives it (PMID 13011944, doi 10.1016/s0140-6736(53)92530-6, read 2026-12-05); an epigraph from the primary '
         'document',
    pedia="In the summer and autumn of 1952 poliomyelitis swept Copenhagen. In six months 2,722 patients fell ill, "
          "316 of them with paralysis of breathing or of the airway, and about nine in ten of those died. The "
          "anaesthetist Bjorn Aage Ibsen proposed treating them as an anaesthetist ventilates a patient in the "
          "operating theatre: a tube into the windpipe, and air and oxygen pumped into the lungs by hand. Some 200 "
          "medical students were enlisted to work the bags, and mortality fell from about 90 to about 25 in a "
          "hundred. The physician H. C. Lassen reported the results in The Lancet in January "
          "1953. In 1953 Ibsen opened the world's first medical "
          "and surgical intensive care unit, in a converted classroom for student nurses at the Municipal "
          "Hospital of Copenhagen. Intensive care brought together machines for breathing and monitoring, round-"
          "the-clock doctors and above all nurses: today about one nurse to every two patients is recommended in a "
          "medical intensive care unit, against four or five on an ordinary ward.",
    quote='"A preliminary report on the 1952 epidemic of poliomyelitis in Copenhagen with special reference to the '
          'treatment of acute respiratory insufficiency." - H. C. Lassen, The Lancet, 1953',
    strat="Intensive Care brings the Intensive Care Ward, the Community Health Centre, the Faculty of Nursing and the "
          "College of Nursing, the crowning institution of the Lamp-bearer.",
    icon='A gloved hand squeezing a black rubber breathing bag joined to a curved tube. Black rubber, white glove '
         'and pale blue.')
TECHS[PC] = dict(
    adv='ADVISOR_GROWTH', flav='FLAVOR_GROWTH:4;FLAVOR_CULTURE:2', eff='',
    qsrc='Francis Bacon, The Advancement of Learning (1605), second book, on medicine; verified verbatim by the '
         'reviewer in Project Gutenberg eBook 5500 (Henry Morley ed., Cassell 1893, modern spelling; read '
         '2026-12-05). Replaces the author\'s Saunders saying, known only second-hand and in several variants',
    pedia="Medicine had long been organised to cure; for those it could not cure, little was offered. Cicely Saunders "
          "changed that. She trained as a nurse at the Nightingale School from 1940 to 1944, qualified as a "
          "medical social worker in 1947 and as a doctor in 1957, and spent seven years at St Joseph's Hospice in "
          "Hackney researching the control of pain. She taught that a dying person suffers 'total pain', physical, "
          "emotional, social and spiritual, and that each part can be relieved. St Christopher's Hospice, which "
          "she founded in south London in 1967, combined expert pain and symptom relief with teaching and "
          "research. The new field grew out of the hospice movement; the term palliative care was coined in 1974, "
          "from the Latin palliare, to cloak. The World Health Organization describes it as an approach that "
          "improves the quality of life of patients and their families facing life-threatening illness, through "
          "the prevention and relief of suffering.",
    quote='"I esteem it the office of a physician not only to restore health, but to mitigate pain and dolors... '
          'when it may serve to make a fair and easy passage." - Francis Bacon, The Advancement of Learning, 1605',
    strat="Palliative Care brings the Hospice and St Christopher's Hospice.",
    icon='A pair of hands gently holding an older hand on a white bed cover, a small vase of flowers beside them. '
         'Soft white, skin tones and spring green.')
TECHS[CR] = dict(
    adv='ADVISOR_GROWTH', flav='FLAVOR_GROWTH:5;FLAVOR_SCIENCE:3', eff='',
    qsrc='Karel Capek, R.U.R. (Rossum\'s Universal Robots), 1920, act I, spoken by Domin; English translation by '
         'Paul Selver and Nigel Playfair (1923); verified verbatim by the reviewer in Project Gutenberg eBook 59112 '
         '(read 2026-12-05). Replaces the author\'s Asimov First Law, known only second-hand (in copyright, the '
         '1942 wording differs from the 1950 book form)',
    pedia="As populations aged, there were more old and sick people to care for and fewer young people to do the "
          "caring. Japan, with a rapidly growing elderly population and a shrinking workforce, looked to robots. One "
          "of the hardest tasks in a care home is lifting a patient from a bed into a wheelchair: care staff do it "
          "on average 40 times a day, and it is a major cause of back pain. Researchers of the RIKEN institute in "
          "Nagoya announced a lifting robot in 2009, a second in 2011, and in 2015 a lighter one of 140 kilograms "
          "whose rubber touch sensors let it lift a person gently from a bed or help them to stand; as late as "
          "2015 no such robot was yet at work in a care home. Other machines fetch things from a refrigerator for "
          "old people living alone, coach stroke patients through their exercises, watch for falls, or keep lonely "
          "people company, like a robot baby seal made for therapy. Their makers' stated aim is to relieve the "
          "burden on carers, not to replace them.",
    quote='"The Robots will wash the feet of the beggar and prepare a bed for him in his house." - Karel Capek, '
          'R.U.R., 1920, translated by Paul Selver and Nigel Playfair',
    strat="Care Robotics brings the Assisted Living Wing.",
    icon='A white robot with soft rounded arms lifting a person gently from a bed. White, pale blue and warm grey.')

# ---------------------------------------------------------------- buildings
SPEC = []


def B(**k):
    SPEC.append(k)


NSCH, DEAC, NHOM, DIST, SCHN, ICW, CHC, FAC, HOSP, ALW = (
    'BUILDING_HZ_NURSING_SCHOOL', 'BUILDING_HZ_DEACONESS_HOUSE', 'BUILDING_HZ_NURSES_HOME',
    'BUILDING_HZ_DISTRICT_NURSES_STATION', 'BUILDING_HZ_SCHOOL_NURSES_ROOM', 'BUILDING_HZ_INTENSIVE_CARE_WARD',
    'BUILDING_HZ_COMMUNITY_HEALTH_CENTRE', 'BUILDING_HZ_FACULTY_OF_NURSING', 'BUILDING_HZ_HOSPICE',
    'BUILDING_HZ_ASSISTED_LIVING_WING')
# live: Hospital and Medical Clinic obsolete at Picotechnology into the Healthcare Megacomplex; Elementary and High
# School are replaced by the Holographic School (checked 2026-12-05) - lists naming them name the successor too
HOSPITALS = ['BUILDING_HOSPITAL', 'BUILDING_MEDICAL_CLINIC', 'BUILDING_HEALTHCARE_MEGACOMPLEX']
SCHOOLS = ['BUILDING_ELEMENTARY_SCHOOL', 'BUILDING_HIGH_SCHOOL', 'BUILDING_HOLOGRAPHIC_SCHOOL']
CHAIN_NURSE = [NSCH, FAC]
CHAIN_DIST = [DIST, CHC]

# ------------------------------------------------------------------ Trained Nursing (Industrial, cost_col 70)
B(key='HZ_NURSING_SCHOOL', kind='REG', name='Nursing School', tech=TN, adv='ADVISOR_GROWTH', sizes=(1, 1, 1, 1),
  gates=[('ReplacementBuildings', blist([FAC]))],
  eff=[('iHealth', 2), ('CommerceChanges', commerce(0, 1))],
  props=[('EDUCATION', 2)], flav=[('GROWTH', 4), ('SCIENCE', 1)],
  summary='+2 health, +1 research, education 2; replaced by the Faculty of Nursing',
  pedia="The Nightingale Training School opened at St Thomas' Hospital in London on 9 July 1860, paid for by a fund "
        "of about 45,000 pounds raised in Nightingale's honour after the Crimean War. Under the hospital's matron, "
        "Mrs Wardroper, twenty to thirty probationers a year trained for about a year on the wards, in uniform and "
        "under a matron's charge, and were taught from her Notes on Nursing; Nightingale kept notes on each of "
        "them and placed great weight on character. Between 1860 and 1903 the school certified 1,907 nurses, many "
        "of whom became matrons and superintendents, and the first trained Nightingale nurses began work at the "
        "Liverpool Workhouse Infirmary in 1865. Schools on its model spread through Britain, the Commonwealth and "
        "beyond, and Linda Richards, often called America's first trained nurse, was mentored by Nightingale in "
        "the 1870s.",
  strategy="Probationers learning on the wards make a city healthier and add a little research. It gives way to "
           "the Faculty of Nursing.",
  icon='A nurse in a long dress, white apron and cap, holding a book under her arm. Navy blue, white and warm grey.')

B(key='HZ_DEACONESS_HOUSE', kind='REG', name='Deaconess House', tech=TN, adv='ADVISOR_RELIGION', sizes=(1, 1, 1, 1),
  gates=[],
  eff=[('iHealth', 1), ('iHappiness', 1), ('CommerceChanges', commerce(0, 0, 2))],
  props=[('DISEASE', -2)], flav=[('GROWTH', 3), ('RELIGION', 3)],
  summary='+1 health, +1 happy, +2 culture, disease -2',
  pedia="A deaconess house was the motherhouse of a community of nursing sisters. The model was Kaiserswerth on the Rhine, "
        "now part of Duesseldorf, where the Lutheran pastor Theodor Fliedner and his wife Friederike opened a hospital and "
        "deaconess training centre on 13 October 1836. Fliedner had come to know the old church office of "
        "deaconess among the Moravians, who had revived it in 1745. At Kaiserswerth women learned theology and "
        "nursing together; they took vows to care for the poor and the sick, but could leave and return to "
        "ordinary life if they chose. Around the hospital Fliedner added an infants' school, a school for its "
        "teachers, a girls' orphanage and a women's asylum. Florence Nightingale spent some months there in 1850 "
        "and 1851 and published an account of it, and the Kaiserswerth model was soon carried to England and "
        "Scandinavia and, with the first four deaconesses, to the United States.",
  strategy="Nursing sisters under one roof make a city healthier and a little happier, and add culture.",
  icon='A plain brick motherhouse with a small bell turret and a cross above the door. Red brick, white and slate '
       'grey.')

B(key='HZ_NURSES_HOME', kind='REG', name="Nurses' Home", tech=TN, adv='ADVISOR_GROWTH', sizes=(1, 1, 1, 1),
  gates=[],
  eff=[('iHealth', 2), ('iMaintenanceModifier', -5)],
  props=[], flav=[('GROWTH', 3), ('PRODUCTION', 1)],
  summary='+2 health, -5 percent maintenance; two are needed for the College of Nursing',
  pedia="A hospital that trained nurses also had to house them. The probationers of the Nightingale school at St "
        "Thomas' Hospital normally lived in, each with a private room and a common room for their free hours, "
        "under the charge of a matron and her assistant. In Liverpool, where William Rathbone had begun district "
        "nursing in 1859, the Liverpool Training School and Home for Nurses was set up in 1862, and from it a "
        "district nursing system was carried through the city during the 1860s. A nurses' home gave board, "
        "lodging, a uniform and rules, and it kept trained hands close to the wards at every hour of the day and "
        "night. Housing the staff itself made a city's hospital service steadier and cheaper to run.",
  strategy="Board and lodging by the hospital make a city healthier and its upkeep a little cheaper. Two Nurses' "
           "Homes are needed for the College of Nursing.",
  icon='A long three-storey brick residence with rows of identical windows and a garden path. Brick red, cream and '
       'green.')

B(key='HZ_DISTRICT_NURSES_STATION', kind='REG', name="District Nurses' Station", tech=TN, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 1),
  gates=[('ReplacementBuildings', blist([CHC]))],
  eff=[('iHealthPercentPerPopulation', 10)],
  props=[('DISEASE', -3)], flav=[('GROWTH', 4)],
  summary='+1 health per 10 citizens, disease -3; replaced by the Community Health Centre',
  pedia="In 1858 the Liverpool merchant William Rathbone engaged a nurse, Mary Robinson, to care for his wife at "
        "home during her last illness. After his wife's death in 1859 he sent the nurse into one of the poorest "
        "districts of the city to bring care to people who could not pay for it. After a three-month trial he set "
        "about creating a system of district nursing, with Florence Nightingale's help, and it spread from "
        "Liverpool to other towns and to the countryside, paid for by local benefactors. In 1887 Queen Victoria's "
        "Jubilee Institute for Nurses took over the training, and its nurses became known as Queen's Nurses. Until "
        "the National Health Service was created in 1948 district nurses collected contributions from their "
        "patients. The station was a room, a bicycle and a bag of dressings, and a nurse who came to the door.",
  strategy="The nurse on her round keeps the poorest streets of a large city healthier. It gives way to the "
           "Community Health Centre.",
  icon='A black bicycle with a leather nurse\'s bag strapped behind the saddle, leaning on a brick wall. Black, '
       'brown leather and brick red.')

B(key='HZ_SCHOOL_NURSES_ROOM', kind='REG', name="School Nurse's Room", tech=TN, adv='ADVISOR_GROWTH', sizes=(1, 1, 1, 1),
  gates=[('PrereqOrBuildings', blist(SCHOOLS))],
  eff=[('iHealth', 1), ('iHappiness', 1)],
  props=[('EDUCATION', 3), ('DISEASE', -1)], flav=[('GROWTH', 3), ('SCIENCE', 1)],
  summary='+1 health, +1 happy, education 3, disease -1; needs an Elementary, High or Holographic School',
  pedia="In 1892 Amy Hughes, superintendent of the Queen's Nurses in Bloomsbury, London, was asked to advise an "
        "elementary school on nutrition and found its pupils suffering from minor ailments that kept them away "
        "from lessons. She arranged for Queen's Nurses to visit schools, and is counted the first school nurse in "
        "the United Kingdom; in New York City Lina Rogers Struthers became the first school nurse in the United "
        "States in 1902. The Boer War then showed that between 40 and 60 in a hundred British army volunteers were "
        "unfit for service, largely from treatable conditions left untreated. The Education Act of 1907 gave "
        "every local authority a team of school nurses, and a law of the same year required that each child be "
        "medically inspected at least three times during its school years. School nurses still watch over "
        "children's development, give vaccinations and first aid, and are often the first to notice a child in "
        "trouble.",
  strategy="Inspection and first care at school keep children healthy and in their lessons.",
  icon='A small plain white wall cabinet with a brass handle, a set of scales and a height chart beside it. White, '
       'brass and pale yellow.')

B(key='HZ_SCUTARI_BARRACK_HOSPITAL', kind='WW', name='Scutari Barrack Hospital', tech=TN, adv='ADVISOR_GROWTH',
  sizes=(2, 0, 2, 2),
  gates=[('iPrereqPopulation', 9), ('PrereqOrBuildings', blist(CHAIN_NURSE))],
  eff=[('iHealth', 3), ('iGlobalHealth', 1), ('iHealRateChange', 15)],
  gp=('UNIT_DOCTOR', 2), props=[('DISEASE', -4), ('TOURISM', 2)],
  flav=[('GROWTH', 6), ('MILITARY', 1)], nuke=True,
  summary='+3 health here and +1 health in every city, units heal 15 percent faster here, Great Doctor points, '
          'disease -4, tourism 2; needs pop 9 and a Nursing School (or a Faculty of Nursing)',
  pedia="The Selimiye Barracks at Scutari, on the Asian shore of the Bosphorus opposite Constantinople, were built "
        "in 1800 for the new army of Sultan Selim III and rebuilt in stone under Mahmud II, with a tower at each "
        "corner, by 1828. In the Crimean War they became a British Army hospital. "
        "Florence Nightingale arrived there in November 1854 with a party of nurses and nuns. The "
        "hospital stood on a broken sewer without ventilation, and in the first winter 4,077 British soldiers "
        "died there. In March 1855 the government sent out a Sanitary Commission against the overcrowding, the "
        "sewers and the stale air, and deaths fell sharply; the Dictionary of National Biography later credited "
        "her with cutting the death rate from 42 to 2 in a hundred, a claim she herself never made. Her night "
        "rounds made her the Lady with the Lamp. A tower of the barracks keeps a small museum in her memory.",
  strategy="The hospital where a profession began makes this city much healthier, every city a little healthier, "
           "heals units and brings Great Doctors. It needs a Nursing School or a Faculty of Nursing in the city.",
  icon='A great square barracks with a tower at each corner on a hill above the water. Sandstone yellow, grey roofs '
       'and blue water.',
  splash='Night in a long vaulted hospital corridor of the 1850s lined with soldiers on low beds, a woman in a dark '
         'dress and white cap walking between them carrying a small lamp, its light the only warm colour; tall '
         'arched windows show the Bosphorus under moonlight. Deep blue night, lamp gold, white linen.')

# ------------------------------------------------------------------ Intensive Care (Atomic, cost_col 85)
B(key='HZ_INTENSIVE_CARE_WARD', kind='REG', name='Intensive Care Ward', tech=IC, adv='ADVISOR_GROWTH', sizes=(1, 1, 1, 2),
  gates=[('PrereqOrBuildings', blist(HOSPITALS))],
  eff=[('iHealth', 3), ('iHealRateChange', 10)],
  props=[('DISEASE', -5)], flav=[('GROWTH', 5), ('MILITARY', 1)],
  summary='+3 health, units heal 10 percent faster, disease -5; needs a Hospital, Medical Clinic or Healthcare '
          'Megacomplex',
  pedia="An intensive care ward keeps the most gravely ill in one place under constant watch. Its idea goes back to "
        "Nightingale, who in the Crimean War kept the most seriously wounded apart from the rest, but the first "
        "modern unit was opened by Bjorn Aage Ibsen in Copenhagen in 1953, after the polio epidemic of 1952 had "
        "shown what constant ventilation and constant nursing could do. A ward of this kind has mechanical "
        "ventilators that breathe through a tube, monitors for the heart, and above all nurses: about one to every two patients is recommended on a medical intensive care ward, where an "
        "ordinary ward has one to four or five. In the United States up to 20 in a hundred hospital beds may be "
        "intensive care beds, in Britain only about 2. It is the most expensive bed in the hospital, and the one "
        "most often between life and death.",
  strategy="One nurse to every two beds saves the gravely ill and the wounded in a city with a Hospital, a Medical "
           "Clinic or a Healthcare Megacomplex. Two Intensive Care Wards are needed for the College of Nursing.",
  icon='A hospital bed under a ceiling light with a ventilator and a monitor on stands beside it. White, steel grey '
       'and monitor green.')

B(key='HZ_COMMUNITY_HEALTH_CENTRE', kind='REG', name='Community Health Centre', tech=IC, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 2),
  gates=[('PrereqOrBuildings', blist([DIST]))],
  eff=[('iHealth', 1), ('iHealthPercentPerPopulation', 15), ('SpecialistCounts', specialists([('SPECIALIST_DOCTOR', 1)]))],
  props=[('DISEASE', -6)], flav=[('GROWTH', 5)],
  summary='+1 health, +1 health per 7 citizens, 1 Doctor slot, disease -6; upgrades from the District Nurses\' '
          'Station',
  pedia="A community health centre brings the doctors, nurses, midwives and dentists of a district under one roof. "
        "The idea was set out in Britain in 1920, when Bertrand Dawson's report for the minister Christopher "
        "Addison laid down plans, with architectural drawings, for a network of primary and secondary health "
        "centres. Few were built at first, though by 1939 the name was widely used for new buildings housing local "
        "health services. A well-known centre opened at Woodberry Down in London in October 1952, with room for six "
        "general practitioners, two dentists, a pharmacist and two nurses, a day nursery and a child guidance "
        "clinic, and in the new town of Harlow every doctor worked from one of four health centres. In Canada the "
        "Mount Carmel Clinic opened in 1926; in the United States community health centres offer primary and "
        "preventive medical, dental and mental health care to neighbourhoods with too few doctors.",
  strategy="Clinic, visiting nurses and midwives under one roof keep a large city healthy. It is built on a "
           "District Nurses' Station.",
  icon='A low modern clinic building with a wide glass entrance, a pram and a bicycle by the door, a lawn in front. '
       'Glass blue, white and green.')

B(key='HZ_FACULTY_OF_NURSING', kind='REG', name='Faculty of Nursing', tech=IC, adv='ADVISOR_SCIENCE', sizes=(1, 1, 1, 2),
  gates=[('PrereqOrBuildings', blist([NSCH]))],
  eff=[('iHealth', 3), ('CommerceChanges', commerce(0, 3))],
  props=[('EDUCATION', 5)], flav=[('GROWTH', 4), ('SCIENCE', 3)],
  summary='+3 health, +3 research, education 5; upgrades from the Nursing School',
  pedia="Nursing reached the universities at the start of the twentieth century. Mary Adelaide Nutting, born in "
        "Quebec in 1858, was one of 17 students in the first class of the Johns Hopkins school of nursing in "
        "Baltimore in 1889. In 1907 she took a full-time professorship at Teachers College, Columbia University, "
        "the first nurse to hold a chair at a university, and in 1910 she became chairman of its department of "
        "nursing and health, with a curriculum of preparatory nursing, public health and social service; her "
        "History of Nursing appeared between 1907 and 1912. In Britain the Nightingale school itself became part "
        "of a university: integrated into King's College London in 1996, it is now the Florence Nightingale "
        "Faculty of Nursing, Midwifery and Palliative Care, which the Cicely Saunders Institute joined in 2017. A "
        "faculty trains nurses who teach, lead and do research of their own.",
  strategy="Nursing taught as a university degree makes a city healthier and adds research. It is built on a "
           "Nursing School.",
  icon='A university gateway with a stone arch and a nurse\'s cap carved in the keystone. Pale stone, navy blue and '
       'gold.')

# capstone: College of Nursing - needs 2 Nurses' Homes and 2 Intensive Care Wards (never replaced, never obsolete);
# no wonder among its prerequisites (investment = own iCost)
B(key='HZ_CAPSTONE_LAMP_BEARER', kind='NW', name='College of Nursing', tech=IC, adv='ADVISOR_GROWTH', sizes=(1, 0, 0, 2),
  gates=[('PrereqAmountBuildings', amount([(NHOM, 2), (ICW, 2)])), ('bForceNoPrereqScaling', 1)],
  # capstone pass (DECISIONS_R14 23 / 25): investment counting copies = 3370 + 2 x 870 + 2 x 1685 = 8480,
  # bar 1.5 x 5.24 x 8.480 = 66.7; per-copy rewards raised and spread to the gate buildings
  eff=[('iHealth', 2), ('CommerceChanges', commerce(0, 3)),
       ('GlobalBuildingExtraCommerces', gbec([(FAC, (0, 4)), (NSCH, (0, 3)), (ICW, (0, 2)), (NHOM, (1,))]))],
  gp=None, props=[('EDUCATION', 4)], flav=[('GROWTH', 5), ('SCIENCE', 3)],
  summary='capstone: every Faculty of Nursing +4 research, every Nursing School +3 research, every Intensive Care '
          'Ward +2 research, every Nurses\' Home +1 gold; +2 health, +3 research, '
          'education 4; needs 2 Nurses\' Homes and 2 Intensive Care Wards (not scaled by map size)',
  pedia="The College of Nursing was founded in London on 27 March 1916 with 34 members, as a professional body for "
        "trained nurses, on a proposal by Sarah Swift, matron of Guy's Hospital, and Arthur Stanley of the Joint "
        "War Organisation. It set out to promote better education and training, a uniform curriculum and the "
        "recognition of approved nursing schools, to keep a register of nurses with certificates of proficiency, "
        "and to press Parliament in their interest. By 1919 it had 13,047 members. That year the Nurses "
        "Registration Act, the end of a long campaign led by Ethel Gordon Fenwick, set up for the first time a "
        "register of nurses under a General Nursing Council; the College held most of the nursing seats on "
        "the first Council. It received its royal charter in 1928, and the Royal College of Nursing is today both "
        "the professional body and a trade union of the nurses of the United Kingdom.",
  strategy="The body that trains, examines and registers the profession strengthens every school and faculty of "
           "nursing you own. It needs two Nurses' Homes and two Intensive Care Wards in your empire.",
  icon='A small brass oil lamp standing on a thick closed register bound in navy cloth, a laurel sprig beside it. '
       'Navy blue, gold and white.',
  splash='A grand London lecture theatre around 1920: rows of nurses in white caps and dark capes listening to a '
         'matron at a lectern, a large framed register open on a table, tall windows and a gallery above. Navy '
         'blue, white, dark wood and gold.')

# ------------------------------------------------------------------ Palliative Care (Atomic, cost_col 85)
B(key='HZ_HOSPICE', kind='REG', name='Hospice', tech=PC, adv='ADVISOR_GROWTH', sizes=(1, 1, 1, 1),
  gates=[],
  eff=[('iHappiness', 2), ('iHealth', 1), ('CommerceChanges', commerce(0, 0, 1))],
  props=[('CRIME', -2)], flav=[('GROWTH', 4), ('CULTURE', 1)],
  summary='+2 happy, +1 health, +1 culture, crime -2',
  pedia="Hospices began as houses of hospitality for travellers and pilgrims, the sick and the dying; historians "
        "trace the first to Malta around 1065, on the road to and from the Holy Land. The hospice for the dying "
        "took its modern shape in the nineteenth century. In France the hospice of the Association des Dames du "
        "Calvaire, founded by Jeanne Garnier, opened in 1843; in Dublin the Religious Sisters of Charity opened "
        "Our Lady's Hospice in 1879, and in 1905 St Joseph's Hospice in London, where Cicely Saunders later spent "
        "seven years researching the control of pain. After St Christopher's opened in 1967 hospices spread "
        "across the world: Florence Wald, dean of the Yale School of Nursing, worked with Saunders in 1969 and "
        "founded one of the first American hospices at New Haven in 1974. A hospice is a small house with a "
        "garden, where pain is relieved, families are welcome, and the dying are cared for as people.",
  strategy="A good death, without pain and among family, makes a city calmer and happier.",
  icon='A small low house with a garden and a single lit window at dusk. Warm window gold, garden green and '
       'evening blue.')

B(key='HZ_ST_CHRISTOPHERS_HOSPICE', kind='WW', name="St Christopher's Hospice", tech=PC, adv='ADVISOR_GROWTH',
  sizes=(2, 0, 2, 3),
  gates=[('iPrereqPopulation', 10), ('PrereqInCityBuildings', blist([HOSP]))],
  eff=[('iHappiness', 3), ('iGlobalHappiness', 1), ('CommerceChanges', commerce(0, 4))],
  gp=('UNIT_DOCTOR', 2), props=[('EDUCATION', 4)],
  flav=[('GROWTH', 5), ('SCIENCE', 2)], nuke=True,
  summary='+3 happy here and +1 happy in every city, +4 research, Great Doctor points, education 4; needs pop 10 and '
          'a Hospice',
  pedia="Cicely Saunders founded St Christopher's Hospice at Sydenham in south London in 1967, the world's first "
        "purpose-built hospice. The idea had begun in 1948 with a dying patient, a refugee from the Warsaw Ghetto, "
        "who left her 500 pounds to be a window in her home; a plain sheet of glass at the entrance remembers him. "
        "The hospice combined expert relief of pain and other symptoms with care for the physical, social, "
        "psychological and spiritual needs of patients and their families, and it was built and run as a home "
        "from home, unlike the hospitals of the 1960s. From the start it also taught and researched: its staff "
        "began the first hospice home care project, Florence Wald took its ideas back to the United States and "
        "founded the hospice movement there, and from 1971 its clinical research on morphine and related drugs "
        "helped to standardise and simplify the treatment of cancer pain.",
  strategy="The first modern hospice makes this city and every city of yours happier, adds research and brings "
           "Great Doctors. It needs a Hospice in the city.",
  icon='A modern brick building of several storeys with long balconies, a lawn and a single tall glass window at '
       'the entrance. Brick brown, glass and green.',
  splash='A sunlit hospice room of the late 1960s in south London: a patient in a bed by a wide window opening onto '
         'a garden, a nurse adjusting a pillow, family members sitting close, flowers on the sill, a doctor with a '
         'notebook at the door. Warm afternoon gold, white linen, garden green.')

# ------------------------------------------------------------------ Care Robotics (Nanotech, cost_col 103)
B(key='HZ_ASSISTED_LIVING_WING', kind='REG', name='Assisted Living Wing', tech=CR, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 2),
  gates=[('bPrereqPower', 1)],
  eff=[('iHealth', 3), ('iHappiness', 2)],
  props=[], flav=[('GROWTH', 5)],
  summary='+3 health, +2 happy; needs power',
  pedia="Assisted living lies between a home of one's own and a nursing home. Residents usually have private "
        "apartments with their own bedroom and bathroom, sometimes a small kitchen, and staff help with the "
        "activities of daily living they can no longer manage alone: bathing, dressing, meals, medicines, moving "
        "from bed to chair. The United States has about 31,000 such facilities, and a report of 2010 found that "
        "54 in a hundred of their residents were 85 or older. Lifting a person from bed to wheelchair is among the "
        "heaviest tasks in such care; experimental robots built in Japan since 2009 lift patients gently and help "
        "them to stand, and others fetch things for people living alone. A wing equipped with such machines lets "
        "the old keep their own rooms, and their independence, for longer.",
  strategy="Machines that lift and fetch beside the nurse keep the old healthy and content in their own rooms. It "
           "needs power.",
  icon='A bright apartment corridor with a small wheeled robot carrying a tray beside an older person with a walking '
       'frame. White, pale wood and soft blue.')

if __name__ == '__main__':
    X.main(sys.modules[__name__])
