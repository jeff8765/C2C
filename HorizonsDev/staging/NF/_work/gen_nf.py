# -*- coding: ascii -*-
"""Generator for round-14 batch NF, the thread "the Long Flight" (space medicine) - r14-th8, 2026-12-05.

    python gen_nf.py

ONE table (below) holds every name, number and text of the batch; emit_r14t.py (identical copy in NF NH NK) writes
the XML, the texts, techs_NF.tsv and _work\\art_NF.tsv and runs the batch's own checks. Prices come from
content\\r14\\tools\\cost_r14.py at every run (house price at the technology's cost_col). Edit here and re-run;
never hand-edit the generated files. Notes and sources: _work\\notes_NF.md.
"""
import sys, os
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import emit_r14t as X  # noqa: E402
from emit_r14t import commerce, yields, blist, gbec, amount, specialists, domain_xp, EARTH, SPACE  # noqa: E402

BATCH = 'NF'
TITLE = 'the Long Flight'
AVM, SPM, TOR, RAD = ('TECH_HZ_AVIATION_MEDICINE', 'TECH_HZ_SPACE_MEDICINE', 'TECH_HZ_SYNTHETIC_TORPOR',
                      'TECH_HZ_ENGINEERED_RADIORESISTANCE')
ORDER = [AVM, SPM, TOR, RAD]
ABSENT = {}          # plan rows deliberately not written: none
SCI, DOC = 'UNIT_SCIENTIST', 'SPECIALIST_DOCTOR'

# ====================================================================================== technologies
TECHS = {}
TECHS[AVM] = dict(
    adv='ADVISOR_SCIENCE', flav='FLAVOR_SCIENCE:5;FLAVOR_GROWTH:3;FLAVOR_MILITARY:2', eff='',
    qsrc='Manual of the Medical Research Laboratory, War Department, Air Service, Division of Military Aeronautics '
         '(Washington, Government Printing Office, 1918), chapter on the effect of altitude; verbatim from the scan text '
         'at archive.org, item manualofmedicalr00usafuoft (fetched 2026-12-05); an honest epigraph from a primary '
         'document (reviewer r14-rev-t1: Stapp\'s Law has no dated print)',
    pedia="Early aviators met dangers no doctor had studied: thin cold air, falling pressure, the heavy pull of tight "
          "turns and the confusion of flying in cloud. During the First World War the British air service estimated "
          "that of all the fliers it lost, nine in ten were lost not to enemy fire or to a fault of the machine but "
          "to the physical condition of the pilot. The United States Army answered in 1918 with the first flight surgeons and, on 19 January of "
          "that year, a medical research laboratory at Hazelhurst Field on Long Island, where human tolerance of thin "
          "air was studied in a small decompression chamber. Later decades added oxygen masks, pressure suits and "
          "the g-suit, first built in 1941 by a team under Wilbur Franks at the University of Toronto and first "
          "worn in action by Fleet Air Arm pilots in 1942. Aviation medicine made the pilot a subject of research: "
          "screened for fitness, trained in chambers and centrifuges, and protected by equipment designed around "
          "the limits of the body.",
    quote='"The flier himself may not be conscious of the symptoms when they first appear." - Manual of the Medical '
          'Research Laboratory, Air Service, 1918',
    strat="Aviation Medicine brings the Altitude Chamber, the Flight Surgeon's Office, the Human Centrifuge, the "
          "Ejection Test Track and the Johnsville Centrifuge.",
    icon='A pilot\'s oxygen mask with its hose and a small round pressure gauge beside it. Olive green, black rubber '
         'and brass.')
TECHS[SPM] = dict(
    adv='ADVISOR_SCIENCE', flav='FLAVOR_SCIENCE:6;FLAVOR_GROWTH:3', eff='',
    qsrc='Valeri Polyakov, his first words on returning from 437 days aboard Mir on 22 March 1995 (Soyuz TM-20), '
         'as given by Loretta Hall, "Setting the record: Fourteen months aboard Mir was dream mission for Polyakov", '
         'RocketSTEM, 9 February 2015 (fetched 2026-12-05; the source Wikipedia cites)',
    pedia="Before anyone flew into space, no one knew whether a human body could swallow, see and think without "
          "weight, or survive the radiation above the air. The German physiologist Hubertus Strughold coined the "
          "term space medicine in 1948 and in 1949 became director of a Department of Space Medicine at the School "
          "of Aviation Medicine at Randolph Air Force Base in Texas; documents later linked him to deadly experiments "
          "on prisoners at Dachau, and honours named for him were withdrawn. Animals flew first: in 1951 a monkey "
          "and mice came back alive from a rocket flight near the edge of space, and in November 1957 the dog Laika "
          "orbited the Earth aboard Sputnik 2. Then physicians flew themselves, first Boris Yegorov aboard Voskhod 1 "
          "in 1964. Valeri Polyakov, a doctor, spent 437 days on the Mir station in 1994 and 1995, the longest "
          "single stay in space. Space medicine studies the loss of bone and muscle, the shift of body fluids, "
          "radiation, isolation and sleep: the problems of every long flight.",
    quote='"We can fly to Mars." - Valeri Polyakov, on his return from 437 days aboard Mir, 1995',
    strat="Space Medicine brings the Flight Medicine Clinic, the Bed Rest Facility, the Isolation Study Module, the "
          "Space Radiation Laboratory, the Institute of Biomedical Problems and the Institute of Aerospace Medicine, "
          "the thread's crowning institution.",
    icon='A white space helmet with a stethoscope draped over it and a small round heart-rate dial beside it. White, '
         'silver and midnight blue.')
TECHS[TOR] = dict(
    adv='ADVISOR_GROWTH', flav='FLAVOR_GROWTH:5;FLAVOR_SCIENCE:5', eff='',
    qsrc='William Shakespeare, Macbeth (about 1606), Act II, scene 2, lines of Macbeth; wording as on Wikiquote '
         '"Macbeth" (fetched 2026-12-05)',
    pedia="Bears and ground squirrels survive months of cold and hunger by slowing their bodies down, a state called "
          "torpor: the heart beats slowly, the body cools and the need for food falls far below normal. Hospitals "
          "already use a mild form on people. After a cardiac arrest, patients may be cooled by a few degrees to "
          "protect the brain, a treatment called therapeutic hypothermia. In 2013 and 2014 a study for the NASA "
          "Innovative Advanced Concepts programme proposed carrying a crew to Mars in such a state for most of the "
          "voyage, in a small habitat docked beside the landing craft; it claimed that the crew quarters for four "
          "to six people could weigh five to seven tonnes instead of twenty to fifty. A second phase, selected in "
          "2016, was to begin studies of prolonged hypothermia with medical researchers. No person has yet been held in torpor for long, and "
          "its effects on muscle, bone and mind are unknown. Synthetic Torpor here carries the proposal through: a "
          "sleep of weeks, induced, watched and reversed at will.",
    quote='"Sleep that knits up the ravell\'d sleave of care, The death of each day\'s life, sore labour\'s bath, Balm '
          'of hurt minds..." - William Shakespeare, Macbeth',
    strat="Synthetic Torpor brings the Torpor Ward, a ward for the sleeping crews of space cities.",
    icon='A ground squirrel curled up asleep in a snug burrow beside a thermometer showing a low reading. Earth '
         'brown, pale blue and white.')
TECHS[RAD] = dict(
    adv='ADVISOR_GROWTH', flav='FLAVOR_GROWTH:5;FLAVOR_SCIENCE:5', eff='',
    qsrc='T. Hashimoto et al., "Extremotolerant tardigrade genome and improved radiotolerance of human cultured cells '
         'by tardigrade-unique protein", Nature Communications 7 (2016), article 12808, doi 10.1038/ncomms12808 - '
         'last sentence of the abstract (Europe PMC, PMID 27649274, fetched 2026-12-05)',
    pedia="Tardigrades, the eight-legged water bears smaller than a millimetre, survive doses of radiation about a "
          "thousand times larger than other animals can bear. In 2016 a team of Japanese researchers published the "
          "genome of Ramazzottius varieornatus, one of the hardiest species, and found a protein unique to "
          "tardigrades that binds to DNA. They named it Dsup, for damage suppressor. Human cells grown in the "
          "laboratory with the gene for Dsup suffered about forty percent less DNA damage from X-rays and survived "
          "better. The authors called the tardigrades a possible source of new protection genes, and the idea of "
          "giving such genes to people who must live beyond the shelter of the atmosphere and the magnetic field "
          "of the Earth, where heavy ions of cosmic rays strike the body every day, has been discussed since. "
          "Engineered Radioresistance here carries that idea through: protective genes given, with consent and "
          "lifelong care, to those who work for years among the planets.",
    quote='"...tardigrades could be a bountiful source of new protection genes and mechanisms." - Nature '
          'Communications, 2016',
    strat="Engineered Radioresistance brings the Radioresistance Clinic, which keeps the people of space cities "
          "healthy.",
    icon='A tiny plump eight-legged water bear inside a glowing shield-shaped ring, a DNA helix behind it. Amber, '
         'teal and black.')

# ====================================================================================== buildings
SPEC = []


def B(**k):
    k.setdefault('cats', EARTH)
    k.setdefault('gp', None)
    k.setdefault('nuke', False)
    k.setdefault('props', [])
    SPEC.append(k)


ALT, FSO, CEN, EJT, FMC, BED, ISO, SRL = (
    'BUILDING_HZ_ALTITUDE_CHAMBER', 'BUILDING_HZ_FLIGHT_SURGEONS_OFFICE', 'BUILDING_HZ_HUMAN_CENTRIFUGE',
    'BUILDING_HZ_EJECTION_TEST_TRACK', 'BUILDING_HZ_FLIGHT_MEDICINE_CLINIC', 'BUILDING_HZ_BED_REST_FACILITY',
    'BUILDING_HZ_ISOLATION_STUDY_MODULE', 'BUILDING_HZ_SPACE_RADIATION_LABORATORY')

# ------------------------------------------------------------------ Aviation Medicine (Atomic)
B(key='HZ_ALTITUDE_CHAMBER', kind='REG', name='Altitude Chamber', tech=AVM, adv='ADVISOR_MILITARY', sizes=(1, 1, 1, 2),
  gates=[],
  eff=[('CommerceChanges', commerce(0, 2)), ('DomainFreeExperiences', domain_xp([('DOMAIN_AIR', 3)]))],
  props=[('EDUCATION', 2)], flav=[('MILITARY', 3), ('SCIENCE', 2)],
  summary='+2 research, air units trained here +3 experience, education 2',
  pedia="An altitude chamber is a steel room from which pumps draw out the air until the pressure inside equals "
        "that of a great height. Air forces have used them since the First World War, when the medical research "
        "laboratory at Hazelhurst Field on Long Island began to study thin air in a small decompression chamber. In "
        "training, a group of aircrew sits inside with oxygen masks while the chamber climbs; at a set altitude "
        "they take the masks off and do simple tasks until the first signs of hypoxia appear. "
        "The signs differ from person to person, "
        "so each flyer learns his or her own and can notice a failing oxygen supply in a real aircraft in time. "
        "The same chambers test the masks, suits and pressure cabins that make high flight possible.",
  strategy="A chamber that teaches aircrew the signs of thin air gives air units trained here extra experience and "
           "adds a little research. Two of them are needed for the Institute of Aerospace Medicine.",
  icon='A thick round steel chamber with a porthole and a heavy hatch, a pressure dial on its side. Steel grey, '
       'brass and black.',
  splash=None)

B(key='HZ_FLIGHT_SURGEONS_OFFICE', kind='REG', name="Flight Surgeon's Office", tech=AVM, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 1), gates=[], replaced_by=FMC,
  eff=[('iHealth', 1), ('iHealRateChange', 5), ('CommerceChanges', commerce(0, 1))],
  props=[], flav=[('GROWTH', 3), ('MILITARY', 2)],
  summary='+1 health, units heal faster here (+5), +1 research; replaced by the Flight Medicine Clinic',
  pedia="The flight surgeon was created in 1918. The United States Army had learned from the British that most "
        "of the fliers lost were lost to their own physical condition, not to the enemy or the machine. Colonel "
        "Theodore Lyster, the first Chief Surgeon of the Army's Aviation Section, and Major Isaac Jones proposed a "
        "Care of the Flier unit, and the first flight surgeons were attached to flying fields to examine, advise "
        "and watch over aircrew. They raised the medical standards for entry, ended the practice of sending men "
        "unfit for the infantry or cavalry to fly, and learned to see fatigue and illness before they caused a "
        "crash. A flight surgeon's office still decides who is fit to fly and treats aircrew, and in military "
        "service its doctors must log flying hours of their own.",
  strategy="The doctor of the flying field makes the city healthier and lets wounded units recover faster. It is "
           "replaced by the Flight Medicine Clinic once that is built.",
  icon='A doctor\'s black bag with a small pair of silver pilot\'s wings pinned on its flap. Black leather, silver '
       'and cream.',
  splash=None)

B(key='HZ_HUMAN_CENTRIFUGE', kind='REG', name='Human Centrifuge', tech=AVM, adv='ADVISOR_SCIENCE', sizes=(1, 1, 1, 2),
  gates=[('bPrereqPower', 1)],
  eff=[('CommerceChanges', commerce(0, 3)), ('DomainFreeExperiences', domain_xp([('DOMAIN_AIR', 2)]))],
  props=[('EDUCATION', 2)], flav=[('SCIENCE', 3), ('MILITARY', 3)],
  summary='+3 research, air units trained here +2 experience, education 2; needs power',
  pedia="A human centrifuge swings a cabin at the end of a long arm so that the person inside feels the heavy, "
        "lasting push of a turning aircraft or a launching rocket. Under high g the blood drains from the head "
        "toward the legs; vision greys and then fails, and at last the rider loses consciousness. Centrifuges let "
        "physiologists measure these limits under control, with a doctor watching and a hand on the stop switch, "
        "and they test the countermeasures: reclining seats, special straining and breathing, and the g-suit, "
        "first built at the University of Toronto in 1941 with water-filled bladders around the legs. Pilots of "
        "fast jets train in centrifuges to keep their senses through tight turns, and astronauts ride them to "
        "rehearse the loads of launch and return.",
  strategy="A spinning arm that trains crews to bear heavy loads adds research and gives air units trained here "
           "extra experience. The Johnsville Centrifuge needs one in its city.",
  icon='A long horizontal steel arm with a small enclosed capsule at its end, blurred as it spins. Steel grey, white '
       'and red.',
  splash=None)

B(key='HZ_EJECTION_TEST_TRACK', kind='REG', name='Ejection Test Track', tech=AVM, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 2), gates=[],
  eff=[('YieldChanges', yields(0, 2)), ('CommerceChanges', commerce(0, 3))],
  props=[('EDUCATION', 2)], flav=[('SCIENCE', 3), ('PRODUCTION', 2), ('MILITARY', 2)],
  summary='+2 production, +3 research, education 2',
  pedia="Before a seat can be trusted to throw a pilot out of a failing jet, it is fired on a test track: a long, "
        "straight pair of rails on which rocket-driven sleds reach great speed in seconds and are then brought to a "
        "sudden stop. At Holloman Air Force Base in New Mexico the Air Force flight surgeon John Paul Stapp rode such "
        "sleds himself to learn how much sudden deceleration a person could survive. On 10 December 1954, on his "
        "twenty-ninth and last ride, he reached 632 miles an hour and stopped so hard that he bore 46.2 g, the "
        "highest acceleration known to have been borne by a volunteer. His results shaped harnesses and seats, and "
        "in 1967 the Air Force lent him to the national highway safety agency for research on safer cars. Test "
        "tracks still fire seats, canopies and instrumented dummies down the rails.",
  strategy="A rocket-sled track for testing seats and harnesses adds research and some production.",
  icon='A rocket sled with a single open seat racing along straight rails, a long plume of flame behind it. Silver, '
       'orange flame and desert tan.',
  splash=None)

B(key='HZ_JOHNSVILLE_CENTRIFUGE', kind='WW', name='Johnsville Centrifuge', tech=AVM, adv='ADVISOR_SCIENCE',
  sizes=(2, 0, 2, 3),
  gates=[('bPrereqPower', 1), ('iPrereqPopulation', 10), ('PrereqInCityBuildings', blist([CEN]))],
  eff=[('YieldChanges', yields(0, 6)), ('CommerceChanges', commerce(0, 14)), ('CommerceModifiers', commerce(0, 10)),
       ('DomainFreeExperiences', domain_xp([('DOMAIN_AIR', 4)])), ('GlobalBuildingExtraCommerces', gbec([(CEN, (0, 2))]))],
  gp=(SCI, 3), props=[('EDUCATION', 8), ('TOURISM', 2)], flav=[('SCIENCE', 6), ('MILITARY', 3)], nuke=False,
  summary='+6 production, +14 research, +10 percent research, air units trained here +4 experience, every Human '
          'Centrifuge +2 research, Great Scientist points, education 8, tourism 2; needs power, pop 10, a Human '
          'Centrifuge',
  pedia="The United States Navy completed its great centrifuge at the Naval Air Development Center in Johnsville, "
        "Pennsylvania, in July 1950. Inside a giant round building an arm fifty feet long swung a steel gondola, "
        "the largest human centrifuge in the world, able to press its rider with some forty times the force of "
        "gravity, and it was later made to imitate the motions of real flight. Pilots of the X-15 rocket plane "
        "trained in it, and the Mercury astronauts, John Glenn among them, rode it to rehearse launch and re-entry; "
        "for them the wheel was a rite of passage. Crews of Gemini, Apollo and the early Space Shuttle followed. The "
        "centrifuge left government service in 1996, when the base closed, and its building has been kept as a "
        "museum and offices.",
  strategy="The great centrifuge of the first astronauts brings research, a research bonus and Great Scientists, "
           "trains better air crews and makes every Human Centrifuge you own more useful. It needs power and a Human "
           "Centrifuge in the city.",
  icon='A round windowless building with a long arm inside it carrying a ball-shaped gondola, seen from above. '
       'Concrete grey, steel and white.',
  splash='Inside a vast round hall in Pennsylvania around 1960: a fifty-foot steel arm sweeps a white ball-shaped '
         'gondola in a blur around the room while engineers in white shirts watch from a control window and a man '
         'in a silver pressure suit waits by a hatch. Concrete grey, steel, white and amber control lights.')

# ------------------------------------------------------------------ Space Medicine (Atomic)
B(key='HZ_FLIGHT_MEDICINE_CLINIC', kind='REG', name='Flight Medicine Clinic', tech=SPM, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 2), gates=[],
  eff=[('CommerceChanges', commerce(0, 2)), ('iHealth', 2), ('iHealRateChange', 10),
       ('SpecialistCounts', specialists([(DOC, 1)]))],
  props=[], flav=[('GROWTH', 4), ('SCIENCE', 2)],
  summary='+2 health, units heal faster here (+10), +2 research, 1 Doctor slot; replaces the Flight Surgeon\'s Office',
  pedia="Choosing people for space began with the medical tests given to military test pilots. In 1959 the "
        "candidates for the first American astronaut group went through days of examinations and stress tests, "
        "and Soviet candidates through similar trials in Moscow. A flight medicine clinic keeps that work going "
        "for every crew: selection, regular examinations, vaccinations and a period of quarantine before launch, "
        "and long checks after landing, when bones, muscles, heart and balance must learn the pull of gravity "
        "again. Its doctors follow each flyer through a whole career, and their records show which effects of "
        "flight pass and which remain. They also advise engineers, who must fit seats, suits and cabins to the "
        "bodies they carry.",
  strategy="The clinic that selects and cares for crews makes the city healthier, lets units recover faster and "
           "adds a place for a doctor. It replaces the Flight Surgeon's Office.",
  icon='A clinic examination couch under a lamp, a small model rocket and a pair of wings on the wall behind. White, '
       'pale green and silver.',
  splash=None)

B(key='HZ_BED_REST_FACILITY', kind='REG', name='Bed Rest Facility', tech=SPM, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 1), gates=[],
  eff=[('CommerceChanges', commerce(0, 4)), ('iHealth', 1)],
  props=[('EDUCATION', 2)], flav=[('SCIENCE', 4), ('GROWTH', 2)],
  summary='+4 research, +1 health, education 2',
  pedia="Lying in bed is the cheapest way to imitate spaceflight on the ground. Physicians long knew that "
        "prolonged bed rest weakens the body: muscles waste, bones lose mineral, and the heart and blood vessels "
        "lose their training. Space medicine turned that harm into an experiment. In a bed rest facility healthy "
        "volunteers lie for weeks or months with the head of the bed tilted slightly downward, so that the fluids "
        "of the body shift toward the head as they do in weightlessness. They eat, wash and work lying down, "
        "while doctors measure what changes and test the remedies meant for astronauts: exercise machines, diets, "
        "drugs and short spins on a centrifuge. At the end the volunteers are helped back onto their feet.",
  strategy="Volunteers lying tilted for months add research and a little health. Two of them are needed for the "
           "Institute of Aerospace Medicine, and the Institute of Biomedical Problems needs one in its city.",
  icon='A hospital bed tilted head-down with a figure lying in it, a monitor screen beside. White, pale blue and '
       'green.',
  splash=None)

B(key='HZ_ISOLATION_STUDY_MODULE', kind='REG', name='Isolation Study Module', tech=SPM, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 1), gates=[],
  eff=[('CommerceChanges', commerce(0, 3, 1)), ('iHappiness', 1)],
  props=[], flav=[('SCIENCE', 3), ('CULTURE', 2)],
  summary='+3 research, +1 culture, +1 happiness',
  pedia="Long voyages test companionship as much as bodies. An isolation study module is a sealed set of rooms on "
        "the ground in which a small crew lives for months as if aboard a ship to another world, with fixed "
        "rations, scheduled work and no new faces. The longest experiment was MARS-500 at the Institute of "
        "Biomedical Problems in Moscow. Its final stage, from 3 June 2010 to 4 November 2011, shut six men from "
        "Russia, France, Italy and China inside a mock spacecraft for 520 days, the length of a mission to Mars and "
        "back, and their messages to the outside were delayed by up to twenty-five minutes, as radio from Mars "
        "would be. Psychologists watch such crews for poor sleep, quarrels and withdrawal, and learn how to choose "
        "and support them.",
  strategy="A sealed module for long isolation studies adds research, a little culture and a little happiness.",
  icon='A cramped cabin interior with six narrow bunks and a small table, a wall calendar crossed off day after '
       'day. Warm yellow light, steel and wood brown.',
  splash=None)

B(key='HZ_SPACE_RADIATION_LABORATORY', kind='REG', name='Space Radiation Laboratory', tech=SPM,
  adv='ADVISOR_SCIENCE', sizes=(1, 1, 1, 3), gates=[('bPrereqPower', 1)],
  eff=[('CommerceChanges', commerce(0, 5)), ('iHealth', 1)],
  props=[('EDUCATION', 3)], flav=[('SCIENCE', 5), ('GROWTH', 1)],
  summary='+5 research, +1 health, education 3; needs power',
  pedia="Beyond the atmosphere and the magnetic field of the Earth, astronauts are crossed by galactic cosmic rays, "
        "the nuclei of atoms moving close to the speed of light, and by bursts of protons from the Sun. To learn "
        "what these do to living cells, laboratories aim beams of heavy ions from particle accelerators at cell "
        "cultures, tissues and electronics. The NASA Space Radiation Laboratory at Brookhaven National Laboratory "
        "on Long Island, run with the Department of Energy, began operating in the summer of 2003. By one NASA "
        "estimate, about a third of an astronaut's DNA would be hit directly by heavy ions for each year spent in "
        "deep space. A space radiation laboratory measures such damage and tests shielding, drugs and diets "
        "against it.",
  strategy="A beamline that fires heavy ions at cells adds research and a little health to a powered city.",
  icon='A narrow beam of violet light striking a small dish of cells inside a heavy shielded chamber. Violet, steel '
       'and black.',
  splash=None)

B(key='HZ_INSTITUTE_OF_BIOMEDICAL_PROBLEMS', kind='WW', name='Institute of Biomedical Problems', tech=SPM,
  adv='ADVISOR_SCIENCE', sizes=(2, 0, 1, 3),
  gates=[('iPrereqPopulation', 10), ('PrereqInCityBuildings', blist([BED]))],
  eff=[('CommerceChanges', commerce(0, 15)), ('CommerceModifiers', commerce(0, 10)), ('iHealth', 2),
       ('GlobalBuildingExtraCommerces', gbec([(BED, (0, 1)), (ISO, (0, 1))]))],
  gp=(SCI, 3), props=[('EDUCATION', 8)], flav=[('SCIENCE', 6), ('GROWTH', 3)], nuke=True,
  summary='+15 research, +10 percent research, +2 health, every Bed Rest Facility and Isolation Study Module +1 '
          'research, Great Scientist points, education 8; needs pop 10 and a Bed Rest Facility',
  pedia="The Institute of Biomedical Problems was founded in Moscow in 1963 to look after the health of Soviet "
        "cosmonauts, and it remains the leading Russian centre of space biology and medicine, responsible for the "
        "medical and biological support of crewed flights. It trained doctors who flew themselves. Valeri "
        "Polyakov, who specialised in space medicine there, spent 437 days aboard the Mir station in 1994 and "
        "1995, still the longest single stay in space. On the ground the institute studies what long flights do "
        "to people. Between 2007 and 2011 its MARS-500 programme shut three crews inside a mock spacecraft, the "
        "last of them six men from four countries for 520 days, the length of a voyage to Mars and back, and "
        "later isolation studies followed with international partners.",
  strategy="The institute of the long flights brings research, a research bonus, health and Great Scientists, and "
           "every Bed Rest Facility and Isolation Study Module you own learns more. It needs a Bed Rest Facility in "
           "the city.",
  icon='A long modern institute building in Moscow with a sealed silver test capsule standing in its courtyard. '
       'Pale stone, silver and winter blue.',
  splash='A grey Moscow winter day: in a hall of the institute, a long chain of sealed silver modules with small '
         'round hatches lies under bright lamps, while doctors in white coats watch monitors showing six crew members '
         'inside. Silver, white, winter blue and green monitor light.')

B(key='HZ_CAPSTONE_LONG_FLIGHT', kind='NW', name='Institute of Aerospace Medicine', tech=SPM, adv='ADVISOR_SCIENCE',
  capstone='LONG_FLIGHT', sizes=(1, 0, 0, 2),
  gates=[('PrereqAmountBuildings', amount([(ALT, 2), (BED, 2)])), ('bForceNoPrereqScaling', 1)],
  eff=[('CommerceChanges', commerce(0, 5)),
       ('GlobalBuildingExtraCommerces', gbec([(ALT, (0, 3)), (FMC, (0, 3)), (SRL, (0, 3)), (BED, (0, 1))]))],
  gp=(SCI, 1), props=[('EDUCATION', 6)], flav=[('SCIENCE', 5), ('GROWTH', 2), ('MILITARY', 1)],
  summary='capstone: every Altitude Chamber, Flight Medicine Clinic and Space Radiation Laboratory +3 research, '
          'every Bed Rest Facility +1 research; +5 research, Great Scientist points, education 6; needs 2 Altitude Chambers and 2 Bed Rest Facilities (not '
          'scaled by map size)',
  pedia="The United States Army opened its first laboratory of aviation medicine on 19 January 1918 at Hazelhurst "
        "Field in Mineola on Long Island, as the Air Service Medical Research Laboratory. It studied how to select "
        "flyers and how much thin air a person could bear, using a small decompression chamber, and it grew into "
        "the school that trained the flight surgeons of the American air arms. The school moved several times and "
        "became the Air Force School of Aerospace Medicine, where a department of space medicine was set up in "
        "1949. Other air forces founded institutes of their own. An institute of aerospace medicine is the national "
        "home of the flight surgeon: it sets the medical standards for crews, trains the doctors who care for them "
        "and runs the laboratories that study the body in flight.",
  strategy="The national school of the flight surgeon strengthens every altitude chamber, flight clinic and radiation "
           "laboratory you own. It needs two Altitude Chambers and two Bed Rest Facilities in your empire.",
  icon='A round academic seal with silver wings around a winged staff and a small rocket, no cross. Navy blue, silver and gold.',
  splash='A brick laboratory building on a flat airfield on Long Island in 1918: biplanes stand on the grass, and '
         'through an open door doctors in army uniform watch a young pilot seated inside a small iron decompression '
         'tank. Brick red, olive drab, grass green and grey sky.')

# ------------------------------------------------------------------ Synthetic Torpor (Transhuman) - space
B(key='HZ_TORPOR_WARD', kind='REG', name='Torpor Ward', tech=TOR, adv='ADVISOR_GROWTH', cats=SPACE, sizes=(1, 1, 1, 1),
  space='R9 Transhuman ordinary: commerce 25 of 60, production 0 of 15, happiness + health 4 of 5, 1 specialist, '
        'maintenance -5',
  gates=[],
  eff=[('CommerceChanges', commerce(10, 15)), ('iHealth', 3), ('iHappiness', 1), ('iMaintenanceModifier', -5),
       ('SpecialistCounts', specialists([(DOC, 1)]))],
  props=[], flav=[('GROWTH', 5), ('SCIENCE', 3), ('GOLD', 2)],
  summary='space: +3 health, +1 happiness, +10 gold, +15 research, -5 percent maintenance, 1 Doctor slot',
  pedia="A torpor ward puts travellers to sleep for the long legs of a voyage. Each sleeper lies in a cooled berth a "
        "few degrees below normal body temperature, breathing slowly and watched by machines, while the ward's "
        "physicians bring crews down into torpor and up again in turns. A sleeping crew eats, breathes and moves "
        "far less, needs less room and is spared weeks of boredom. The idea follows a study for NASA's Innovative "
        "Advanced Concepts programme of 2013 and 2014, which proposed carrying a Mars crew in this state; no person "
        "has yet slept in torpor for long.",
  strategy="A ward for crews sleeping through long voyages makes a space city healthier, adds research and gold, "
           "lowers its upkeep and offers a place for a doctor.",
  icon='A row of frosted glass sleeping berths glowing blue in a curved white corridor. Pale blue, white and silver.',
  splash=None)

# ------------------------------------------------------------------ Engineered Radioresistance (Stellar) - space
B(key='HZ_RADIORESISTANCE_CLINIC', kind='REG', name='Radioresistance Clinic', tech=RAD, adv='ADVISOR_GROWTH',
  cats=SPACE, sizes=(1, 1, 1, 1),
  space='R9 Stellar ordinary: commerce 40 of 90, production 0 of 25, happiness + health 5 of 5, 1 specialist',
  gates=[],
  eff=[('CommerceChanges', commerce(15, 25)), ('iHealth', 4), ('iHappiness', 1),
       ('SpecialistCounts', specialists([(DOC, 1)]))],
  props=[], flav=[('GROWTH', 5), ('SCIENCE', 4)],
  summary='space: +4 health, +1 happiness, +15 gold, +25 research, 1 Doctor slot',
  pedia="In a radioresistance clinic, physicians give people who will work for years among the planets genes that "
        "protect their cells. The idea starts from Dsup, a protein of tardigrades that binds to DNA and, in human "
        "cells grown in a laboratory in 2016, cut the damage done by X-rays by about forty percent. The clinic adds "
        "such protection to the blood-forming and other sensitive cells of its patients, reads each genome before "
        "and after, and keeps the treatment reversible where it can. Shielding and medicine remain the first "
        "defence; the clinic is the last.",
  strategy="Protecting the cells of those who work among the planets makes a space city healthier and adds research "
           "and gold.",
  icon='A curved white clinic bay in a space station: a patient on a couch beside a tall glowing genome readout, '
       'the planets beyond a round window. White, teal and black.',
  splash=None)


if __name__ == '__main__':
    sys.exit(X.run(sys.modules[__name__]))
