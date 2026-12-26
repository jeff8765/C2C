# -*- coding: ascii -*-
"""Generator for Horizons batch TM (round 7 "Tapestry"): the thread "the Remedy" - medicine and public health.

    python gen_tm.py

ONE data table (TECHS, SPEC, REHOME, GP, HINTS) holds every name, number and text. Written from it:
  ..\\techs_TM.tsv, ..\\Modules\\Horizons\\Horizons_TM_CIV4BuildingInfos.xml,
  ..\\XML\\GameText\\Modules\\Horizons\\Horizons_TM_CIV4GameText.xml (technologies and buildings),
  ..\\art_TM.tsv, ..\\rehome_TM.tsv, ..\\gp_names_TM.tsv, ..\\hints_TM.json
Edit here, then re-run; never hand-edit the generated files. verify_tm.py checks the batch's own rules.
"""
import io, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
TM = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(TM))
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
COST_BASE = dict((int(k), v) for k, v in R['cost_base'].items())


def read_cost_cols():
    out = {}
    with io.open(os.path.join(HZ, 'content', 'r7', 'cost_columns.tsv'), encoding='utf-8') as f:
        next(f)
        for line in f:
            p = line.rstrip('\n').split('\t')
            if len(p) >= 2 and p[1].strip():
                out[p[0]] = int(float(p[1]))
    return out


COST_COL = read_cost_cols()
EARTH = ['MAPCATEGORY_EARTH']
SOL_WIDE = ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_LUNAR', 'MAPCATEGORY_MARTIAN', 'MAPCATEGORY_VENUSIAN',
            'MAPCATEGORY_JOVIAN', 'MAPCATEGORY_TITANIC', 'MAPCATEGORY_SOLAR_SYSTEM']
MULT = {'REG': 1, 'NW': 2, 'WW': 6}


def earth_cost(tech, kind):
    """The mod's cost table at the technology's frozen cost column (content\\r7\\cost_columns.tsv)."""
    return COST_BASE[COST_COL[tech]] * MULT[kind]


# ------------------------------------------------------------------ XML value helpers (QF pattern)
def trim(vals):
    vals = list(vals)
    while vals and vals[-1] == 0:
        vals.pop()
    return vals


def commerce(g=0, r=0, c=0, e=0):            # gold, research, culture, espionage
    return ('list', 'iCommerce', trim([g, r, c, e]))


def blist(items):
    return ('raw', [('BuildingType', b) for b in items])


def bonus_or(items):                          # PrereqBonuses: any one of these, CONTINUOUS
    return ('raw', [('Bonus', b) for b in items])


def bonus_health(pairs):
    return ('raw', [('BonusHealthChange', [('BonusType', b), ('iHealthChange', h)]) for b, h in pairs])


def heal(pairs):
    return ('raw', [('HealUnitCombatType', [('UnitCombatType', 'UNITCOMBAT_HEALS_AS_' + u), ('iHeal', n)]) for u, n in pairs])


def slots(pairs):
    return ('raw', [('SpecialistCount', [('SpecialistType', 'SPECIALIST_' + s), ('iSpecialistCount', n)]) for s, n in pairs])


def free_spec(pairs):
    return ('raw', [('FreeSpecialistCount', [('SpecialistType', 'SPECIALIST_' + s), ('iFreeSpecialistCount', n)]) for s, n in pairs])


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


def culture(n):                               # culture doubles after 1000 years, as most core Earth wonders do
    return [('CommerceChanges', commerce(0, 0, n)), ('CommerceChangeDoubleTimes', commerce(0, 0, 1000))]


# hospital chains of the live game (OR lists, so that replacement and obsolescence never lock a city out)
CARE_CHAIN = ['BUILDING_HZ_INFIRMARY', 'BUILDING_DOCTORS_OFFICE', 'BUILDING_SURGEONS_OFFICE', 'BUILDING_HOSPITAL',
              'BUILDING_MEDICAL_CLINIC', 'BUILDING_HEALTHCARE_MEGACOMPLEX']
HOSPITALS = ['BUILDING_HOSPITAL', 'BUILDING_HEALTHCARE_MEGACOMPLEX']

# ====================================================================================================== TECHNOLOGIES
# type: (advisor, flavours, effect, quotation, quote source, pedia, strategy, icon brief)
TECHS = []


def T(**k):
    TECHS.append(k)


T(type='TECH_HZ_SURGERY', name='Surgery', adv='ADVISOR_GROWTH', flav='FLAVOR_GROWTH:4;FLAVOR_MILITARY:2;FLAVOR_SCIENCE:2',
  eff='',
  quote='"Now a surgeon should be youthful or at any rate nearer youth than age; with a strong and steady hand which never '
        'trembles, and ready to use the left hand as well as the right." - Celsus',
  qsrc='Aulus Cornelius Celsus, De Medicina, book 7, preface, about AD 30; Loeb translation by W. G. Spencer, 1935-38 '
       '(text checked on LacusCurtius, penelope.uchicago.edu)',
  pedia="Surgery is the craft of healing with the hands and the knife: setting broken bones, closing wounds, draining "
        "abscesses, cutting out what harms. It is older than writing, but writing shows it at work. The Edwin Smith "
        "Papyrus, an Egyptian copy made around 1600 BC of a still older text, sets out 48 cases of injury from the head "
        "downwards, each with its examination, its diagnosis and a plain verdict: an ailment to treat, an ailment to "
        "contend with, or an ailment not to be treated. In India the Sushruta Samhita describes scores of blunt and sharp "
        "instruments and an operation to rebuild a lost nose from a flap of skin. The craft needed clean water and lye "
        "soap to wash wounds, and cast copper and bronze for scalpels, probes and forceps. Its patient observation of the "
        "body fed the wider learning of ancient medicine, and its instruments changed remarkably little for two thousand "
        "years.",
  strat="Surgery opens the Iatreion, where wounds are dressed and wounded units heal, and the Edwin Smith Papyrus, which "
        "gives every city one. It leads on to Ancient Medicine.",
  icon='A bronze scalpel with a leaf-shaped blade crossed with a slender probe. Warm bronze on a deep red ground, '
       'outlined in black so it reads at 48 pixels.')

T(type='TECH_HZ_INFIRMARIES', name='Infirmaries', adv='ADVISOR_GROWTH', flav='FLAVOR_GROWTH:5;FLAVOR_RELIGION:2;FLAVOR_SCIENCE:3',
  eff='',
  quote='"Before all things and above all things care must be taken of the sick, so that they may be served in very deed as '
        'Christ himself." - Rule of Saint Benedict',
  qsrc='Rule of Saint Benedict, chapter 36 (The Sick Brethren), about 530; older English translation as printed by Stanbrook '
       'Abbey (stanbrookabbey.org.uk)',
  pedia="An infirmary is care made into an institution: a building where the sick are taken in, fed, nursed and treated "
        "by people whose work it is. Around AD 370 Basil, bishop of Caesarea in Asia Minor, built just outside his city a "
        "large complex of poorhouse, hospice and hospital. Byzantine hospitals followed, with salaried physicians and "
        "separate wards. In the Islamic world the bimaristan, a Persian word for a house of the sick, spread from Baghdad, "
        "where the caliph Harun al-Rashid is said to have founded the first, to the great endowed hospitals of Damascus "
        "and Cairo, open to all. In Western Europe the Rule of Saint Benedict put the care of the sick before all things, "
        "and monasteries kept an infirmary with its own kitchen, garden and infirmarer. Town hospitals grew from the "
        "hospices that sheltered pilgrims on the road. The infirmary gathered the experience on which the medicine of the "
        "plague years would draw.",
  strat="Infirmaries open the Infirmary and the Lazar House, which keep disease down in growing medieval cities, and the "
        "Mansuri Bimaristan, which makes every city healthier.",
  icon='A simple wooden hospital bed with a white blanket, seen from the side, under a round arch. Warm brown, white and a '
       'deep blue ground.')

T(type='TECH_HZ_VACCINATION', name='Vaccination', adv='ADVISOR_GROWTH', flav='FLAVOR_GROWTH:7;FLAVOR_SCIENCE:4', eff='iHealth:1',
  quote='"Future nations will know by history only that the loathsome small-pox has existed and by you has been '
        'extirpated." - Thomas Jefferson',
  qsrc='Thomas Jefferson, letter from Monticello, 14 May 1806, thanking a Jenner for the evidence on vaccination (Founders '
       'Online records it as addressed to the Rev. George C. Jenner, the transcriptions of his Letters to Edward Jenner; the '
       'wording is that of the University of Groningen transcription)',
  pedia="Smallpox killed and scarred people on every continent, and those who survived it never caught it again. That "
        "observation was put to use long before anyone could explain it. In China, India and the Ottoman lands healers "
        "practised variolation, giving healthy people a mild case from the scabs or matter of a patient, and in 1721 Lady "
        "Mary Wortley Montagu brought the custom to Britain. It worked, but it could kill. Country people knew that "
        "milkmaids who had caught cowpox seemed safe from smallpox. On 14 May 1796 Edward Jenner, a Gloucestershire "
        "doctor, took matter from the cowpox sores of the milkmaid Sarah Nelmes and inoculated James Phipps, the "
        "eight-year-old son of his gardener; weeks later variolation could not give the boy smallpox. Jenner's Inquiry of "
        "1798 spread the method around the world within a few years, and states began to require it for their children. "
        "Vaccination became the first great work of public health, and in 1980 the World Health Organization declared "
        "smallpox eradicated.",
  strat="Vaccination makes every city a little healthier and opens the Vaccination Station and the Board of Health; the "
        "Vaccine Lab may move here too.",
  icon='A small lancet beside a single round pustule on a forearm, drawn simply. Steel grey, pink skin and a soft green '
       'ground.')

T(type='TECH_HZ_GERM_THEORY', name='Germ Theory', adv='ADVISOR_SCIENCE', flav='FLAVOR_GROWTH:6;FLAVOR_SCIENCE:6', eff='iHealth:1',
  quote='"The septic properties of the atmosphere depended not on the oxygen, or any gaseous constituent, but on minute '
        'organisms suspended in it." - Joseph Lister',
  qsrc='Joseph Lister, On the Antiseptic Principle in the Practice of Surgery, address to the British Medical Association, '
       'Dublin, 9 August 1867 (British Medical Journal 1867); text checked in the Internet Modern History Sourcebook, '
       'Fordham University; the sentence begins "it had been shown by the researches of Pasteur that"',
  pedia="Germ theory is the idea that many diseases are caused by living things too small to see, which pass from one body "
        "to the next. Ancient writers had guessed as much, but most physicians of the early nineteenth century blamed bad "
        "air. The evidence came from several directions. In 1847 Ignaz Semmelweis in Vienna made doctors wash their hands "
        "in chlorinated lime, and deaths from childbed fever fell. In 1854 John Snow traced a London cholera outbreak to a "
        "single water pump in Broad Street. Louis Pasteur showed that broth in a swan-necked flask stayed clear unless "
        "dust from the air could reach it, and that microbes caused fermentation and spoiling; Joseph Lister drew the "
        "lesson and in 1867 described how he treated wounds with carbolic acid. Robert Koch then identified the microbes "
        "of anthrax, tuberculosis and cholera one by one. Grown from microbiology and the science of preserving food, the "
        "theory turned sanitation from a matter of smells into a matter of water, sewage and clean hands.",
  strat="Germ Theory makes every city a little healthier and opens the Isolation Hospital and the Pasteur Institute, "
        "whose network rewards every Vaccine Lab you build.",
  icon='A round glass flask with a long swan neck curving down and back, clear broth inside. Glass blue, amber broth, a '
       'dark ground.')

T(type='TECH_HZ_ANESTHESIA', name='Anesthesia', adv='ADVISOR_GROWTH', flav='FLAVOR_GROWTH:6;FLAVOR_SCIENCE:3;FLAVOR_MILITARY:2',
  eff='',
  quote='"The state should, I think, be called Anaesthesia. This signifies insensibility." - Oliver Wendell Holmes',
  qsrc='Oliver Wendell Holmes, letter to William T. G. Morton, Boston, 21 November 1846; the manuscript is lost, the text is '
       'that first printed by Edward Warren in 1847 (general-anaesthesia.com; PubMed 27456290)',
  pedia="Before anesthesia, surgery was a race against pain: patients were held down, and surgeons were admired for "
        "speed. Opium, alcohol and herbs dulled the edge but could not remove it. In 1804 the Japanese surgeon Hanaoka "
        "Seishu removed a breast tumour from a sixty-year-old woman who slept under his herbal potion, and in the 1840s "
        "American doctors and dentists tried the new vapours of chemistry. Crawford Long used ether in Georgia in 1842 "
        "but did not publish; Horace Wells tried nitrous oxide; and on 16 October 1846, in the operating theatre of the "
        "Massachusetts General Hospital in Boston, the dentist William Morton gave ether to Gilbert Abbott while John "
        "Collins Warren cut a tumour from his neck. Oliver Wendell Holmes suggested the name anaesthesia within weeks. In "
        "1847 James Young Simpson in Edinburgh introduced chloroform, which John Snow later gave to Queen Victoria in "
        "childbirth. Painless surgery could be slow and careful, and it opened the way to modern medicine.",
  strat="Anesthesia opens the Operating Theatre, where wounded units heal quickly, the Ether Dome and the Royal College of "
        "Surgeons, which crowns the thread. It leads on to Medicine.",
  icon='A glass inhaler globe with a short mouthpiece, a wisp of pale vapour rising from it. Clear glass, brass fittings, '
       'a deep violet ground.')

T(type='TECH_HZ_XRAYS', name='X-Rays', adv='ADVISOR_SCIENCE', flav='FLAVOR_SCIENCE:7;FLAVOR_GROWTH:4', eff='',
  quote='"For brevity\'s sake I shall use the expression \'rays\'; and to distinguish them from others of this name I shall '
        'call them \'X-rays.\'" - Wilhelm Conrad Roentgen',
  qsrc='Wilhelm Conrad Roentgen, On a New Kind of Rays, Wurzburg, December 1895; English translation by George F. Barker in '
       'Roentgen Rays: Memoirs, Harper and Brothers, 1899 (Internet Archive scan; MIT Net Advance of Physics)',
  pedia="On 8 November 1895, in his laboratory at Wurzburg, the physicist Wilhelm Roentgen noticed that a screen coated "
        "with a fluorescent salt glowed across the room while he worked with a cathode-ray tube wrapped in black card. "
        "The rays passed through paper, wood and flesh but were stopped by bone and metal. Within weeks he had "
        "photographed the bones of his wife's hand, ring and all, and his report at the end of December went around the "
        "world. Hospitals had X-ray apparatus within months, and surgeons could at last see a fracture or a bullet "
        "without cutting. The haste had a price: early workers burned their hands, and some died of it. Henri "
        "Becquerel's discovery of radioactivity followed in 1896, then the Curies' polonium and radium, opening the road "
        "to quantum physics. Roentgen received the first Nobel Prize in Physics in 1901 and took out no patent. His "
        "tubes came from the same craft of evacuated glass bulbs that had made the electric light.",
  strat="X-Rays open the Radiology Clinic and the Radium Institute, and lead on to Quantum Physics and Modern Health Care.",
  icon='A hand seen as an X-ray picture: white finger bones and a dark ring on a blue-black ground.')

T(type='TECH_HZ_ORGAN_TRANSPLANTATION', name='Organ Transplantation', adv='ADVISOR_GROWTH',
  flav='FLAVOR_GROWTH:8;FLAVOR_SCIENCE:5', eff='',
  quote='"Suffering isn\'t ennobling, recovery is." - Christiaan Barnard',
  qsrc='Christiaan Barnard, quoted in The New York Times, 28 April 1985 (sourced on Wikiquote, Christiaan Barnard)',
  pedia="Surgeons learned to join blood vessels early in the twentieth century, but a transplanted organ was rejected "
        "and died within days. The body's defences were the obstacle: Peter Medawar's work on skin grafts showed that "
        "rejection is an immune reaction, and that the immune system can be taught tolerance. The first lasting success "
        "avoided the problem. On 23 December 1954, at the Peter Bent Brigham Hospital in Boston, Joseph Murray's team "
        "moved a kidney from Ronald Herrick into his identical twin Richard, whose body accepted it as its own. Drugs that "
        "damped the immune response made unrelated donors possible; liver, lung and heart followed, and on 3 December "
        "1967 Christiaan Barnard's team in Cape Town gave Louis Washkansky the heart of a young woman killed in a road "
        "accident. Matching donor and recipient by their tissue types, and better drugs from the 1980s, turned the "
        "heroic operation into a routine one. Transplantation drove the study of the immune system down to the level of "
        "molecules.",
  strat="Organ Transplantation opens the Transplant Center and Groote Schuur Hospital, and leads on to Molecular Biology.",
  icon='A red heart held in two cupped hands in white surgical gloves. Red, white and a teal ground.')

T(type='TECH_HZ_MEDICAL_IMAGING', name='Medical Imaging', adv='ADVISOR_SCIENCE', flav='FLAVOR_SCIENCE:7;FLAVOR_GROWTH:6',
  eff='',
  quote='"An image of an object may be defined as a graphical representation of the spatial distribution of one or more '
        'of its properties." - Paul Lauterbur',
  qsrc='Paul C. Lauterbur, Image Formation by Induced Local Interactions: Examples Employing Nuclear Magnetic Resonance, '
       'Nature 242, 190-191, 16 March 1973 (opening sentence)',
  pedia="Medical imaging is the art of seeing inside the living body without opening it, and in the 1970s it went far "
        "beyond the X-ray plate. Godfrey Hounsfield, an engineer at a British electronics firm, built a scanner that "
        "took X-ray readings from many angles and let a computer rebuild a slice of the body; it scanned its first "
        "patient in London in 1971, and he shared the 1979 Nobel Prize with Allan Cormack, who had worked out the "
        "mathematics. Magnetic resonance imaging followed: Paul Lauterbur published the principle in 1973, and Peter "
        "Mansfield made it fast. MRI needs no radiation, only a very strong magnetic field and radio waves, and its large "
        "magnets are cooled until their coils superconduct. Positron emission tomography showed not shape but activity, "
        "tracing where the body uses a labelled sugar, and ultrasound, a cousin of naval sonar, let doctors watch an "
        "unborn child. Together these machines made diagnosis precise and prepared the way for molecular medicine.",
  strat="Medical Imaging opens the Diagnostic Imaging Center, and the MRI Lab may move here; it leads on to Molecular "
        "Medicine.",
  icon='A ring-shaped scanner seen from the front, a thin slice-shaped beam across its opening. White, pale blue and a '
       'dark navy ground.')

T(type='TECH_HZ_CONNECTOMICS', name='Connectomics', adv='ADVISOR_SCIENCE', flav='FLAVOR_SCIENCE:8;FLAVOR_GROWTH:3', eff='',
  quote='"The connection matrix of the human brain, the human connectome, represents an indispensable foundation for basic '
        'and applied neurobiological research." - Olaf Sporns, Giulio Tononi and Rolf Kotter',
  qsrc='Olaf Sporns, Giulio Tononi and Rolf Kotter, The Human Connectome: A Structural Description of the Human Brain, PLoS '
       'Computational Biology 1(4), 30 September 2005 (first sentence of the abstract; in the original the words "the '
       'human connectome" stand in brackets)',
  pedia="A connectome is the complete wiring diagram of a nervous system: every nerve cell and every connection between "
        "them. The first was finished in 1986, when Sydney Brenner's laboratory in Cambridge published the nervous system "
        "of a tiny worm, Caenorhabditis elegans, traced by hand through thousands of electron micrographs: 302 neurons "
        "and some thousands of synapses. The words connectome and connectomics were proposed in 2005. Machines then took "
        "over the drudgery: brains sliced thinner than a wavelength of light, imaged by electron microscopes and traced "
        "by learning software. In 2024 researchers published the wiring of the whole brain of an adult fruit fly, about "
        "140,000 neurons. The human brain has some 86 billion neurons and perhaps a hundred trillion synapses, and "
        "mapping it in full calls for imaging and storage on a scale far beyond today's. Built on thought scanning, "
        "connectomics would let medicine find the miswiring behind a disease and read the circuits in which a mind "
        "keeps its memories.",
  strat="Connectomics opens the Brain Mapping Center, and the Human Connectome Project may move here; it leads on to "
        "Exocortex Networks.",
  icon='A small brain drawn as a dense web of glowing lines and nodes, one bright path traced across it. Electric blue and '
       'gold on black.')

T(type='TECH_HZ_NANOMEDICINE', name='Nanomedicine', adv='ADVISOR_GROWTH', flav='FLAVOR_GROWTH:8;FLAVOR_SCIENCE:6', eff='',
  quote='"It would be interesting in surgery if you could swallow the surgeon. You put the mechanical surgeon inside the '
        'blood vessel and it goes into the heart and \'looks\' around." - Richard Feynman',
  qsrc="Richard P. Feynman, There's Plenty of Room at the Bottom, talk at Caltech, 29 December 1959, printed in Engineering "
       "and Science, February 1960 (he credits the idea to Albert R. Hibbs); text checked in the transcript PDF",
  pedia="Nanomedicine is medicine at the scale of molecules: particles, and in time machines, a few millionths of a "
        "millimetre to a few thousandths of a millimetre across, working inside the body. The idea has a famous origin. "
        "In his 1959 talk There's Plenty of Room at the Bottom, Richard Feynman passed on his friend Albert Hibbs's "
        "suggestion that one might swallow the surgeon. The first real steps were humbler: drugs wrapped in tiny bubbles "
        "of fat, called liposomes, that carry a poison to a tumour and spare the rest of the body, and the lipid "
        "nanoparticles that carried the messenger RNA vaccines of 2020. In 1998 Robert Freitas published the design of "
        "the respirocyte, an artificial red blood cell built atom by atom as a pressure tank that could carry hundreds of "
        "times more oxygen than a natural one. Joining smart drugs to nanorobotics, nanomedicine aims at machines that "
        "find a single diseased cell, repair or destroy it, and report back: the ground on which regenerative medicine "
        "builds.",
  strat="Nanomedicine opens the Nanotherapy Clinic on Earth and the Radiation Repair Ward in space, and the Respirocyte "
        "Injection may move here.",
  icon='A tiny spherical machine with short spines beside a red blood cell, both drawn large. Silver, red and a pale '
       'cyan ground.')

# ====================================================================================================== BUILDINGS
# key = Type without BUILDING_; kind REG / NW / WW; sizes = iCost Size/Count/Materials/Complexity ratings;
# gates / eff = ordered (tag, value) lists; obsolete; gp = (unit, points); props; flav; space = space house rules.
SPEC = []


def W(**k):
    SPEC.append(k)


# ---------------------------------------------------------------- Surgery (Ancient, cost column 27)
W(key='HZ_IATREION', kind='REG', name='Iatreion', tech='TECH_HZ_SURGERY', adv='ADVISOR_GROWTH', sizes=(1, 0, 1, 1),
  obsolete='TECH_HZ_ANESTHESIA', gates=[],
  eff=[('iHealth', 1), ('CommerceChanges', commerce(-1)), ('BonusHealthChanges', bonus_health([('BONUS_BRONZE_WARES', 1)])),
       ('HealUnitCombatTypes', heal([('PEOPLE', 5)])), ('iConquestProb', 75)],
  props=[('DISEASE', -5)], flav=[('GROWTH', 4), ('MILITARY', 2)],
  pedia="Iatreion is the Greek word for a physician's workplace, a surgery in the old English sense. A Hippocratic "
        "treatise, In the Surgery, tells the doctor how to set it up: good light, the patient placed so that it falls on "
        "the part to be treated, instruments within easy reach, bandages clean and well rolled, the physician's nails "
        "neither too long nor too short. Here wounds were washed and dressed, bones set, dislocations put back and "
        "abscesses opened. The instruments were the bronze and iron tools of the age: scalpels, probes, hooks, forceps, "
        "specula and bone levers. Archaeologists have found whole sets of them, such as those of a surgeon of the third "
        "century AD whose house at Rimini burned down with his equipment inside. Workplaces like it existed wherever "
        "surgery was a trade, from Egypt to India.",
  strat="A cheap early workplace that makes the city a little healthier, heals wounded units faster and gains a little more "
        "health with bronze wares; it fades once Anesthesia brings the Operating Theatre.",
  icon='A small whitewashed Greek room open to the light, a stool and a wooden couch, a rack of bronze instruments on '
       'the wall. Whitewash, bronze, sky blue.',
  splash=None)

W(key='HZ_EDWIN_SMITH_PAPYRUS', kind='WW', name='Edwin Smith Papyrus', tech='TECH_HZ_SURGERY', adv='ADVISOR_GROWTH',
  sizes=(2, 0, 1, 1), gates=[('iPrereqPopulation', 3), ('PrereqInCityBuildings', blist(['BUILDING_HZ_IATREION']))],
  eff=culture(3) + [('FreeBuilding', 'BUILDING_HZ_IATREION')], gp=('UNIT_DOCTOR', 2),
  props=[('EDUCATION', 3), ('TOURISM', 3)], flav=[('GROWTH', 6), ('SCIENCE', 3)], nuke=True,
  pedia="The oldest surviving book of surgery is a scroll about four and a half metres long, written in Egypt around "
        "1600 BC in the cursive hieratic script and copied from an older original. It describes 48 cases of injury in "
        "order from the head downwards: for each, how to examine the patient, what the diagnosis is, a verdict, and a "
        "treatment. Some cases end with the verdict that this is an ailment not to be treated. It contains the earliest "
        "known descriptions of the coverings of the brain, its surface and the fluid around it, and it breaks off in the "
        "middle of a line. The American Edwin Smith bought it in Luxor in 1862; after his death his daughter gave it "
        "away, James Henry Breasted published a translation in 1930, and since 1948 it has belonged to the New York "
        "Academy of Medicine.",
  strat="Its practical advice spreads to every city: each receives an Iatreion, and the wonder draws Great Doctors and "
        "culture.",
  icon='An unrolled papyrus scroll with columns of black and red script and a small drawing of a head. Papyrus beige, '
       'black and red ink.',
  splash='An Egyptian scribe-physician kneels on a reed mat in a sunlit courtyard of the New Kingdom, a long papyrus '
         'unrolled across his knees, its columns written in black with red headings. Beside him a soldier with a bandaged '
         'head sits on a stool while an assistant holds a bowl and linen strips; palm trees and a mud-brick wall behind. '
         'Warm ochre, papyrus beige, red and black ink, lapis blue sky.')

# ---------------------------------------------------------------- Infirmaries (Medieval, cost column 45)
W(key='HZ_INFIRMARY', kind='REG', name='Infirmary', tech='TECH_HZ_INFIRMARIES', adv='ADVISOR_GROWTH', sizes=(2, 0, 1, 1),
  obsolete='TECH_MODERN_HEALTH_CARE', gates=[('Bonus', 'BONUS_FURNITURE')],
  eff=[('iHealth', 2), ('CommerceChanges', commerce(-1)), ('SpecialistCounts', slots([('DOCTOR', 1)])),
       ('HealUnitCombatTypes', heal([('PEOPLE', 5)])), ('iConquestProb', 75)],
  props=[('DISEASE', -20)], flav=[('GROWTH', 5)],
  pedia="In a medieval monastery the infirmary stood apart from the main cloister, with its own kitchen, chapel and often "
        "its own garden of herbs. The plan of an ideal monastery drawn for the abbey of Saint Gall around 820 shows one, "
        "next to a house for the physician and a house for bloodletting. An infirmarer, chosen for patience, ran it; the "
        "sick were excused fasting and given meat to build their strength, and old monks retired there. Hospitals of "
        "towns and religious orders took up the same pattern: long halls of beds, often with an altar at one end so that "
        "patients who could not rise could still hear Mass. Care was more nursing than cure, but food, warmth, rest and "
        "cleanliness saved many lives that would otherwise have been lost.",
  strat="Beds, nursing and a doctor's post keep a medieval city healthier and lower its disease; it needs furniture and "
        "gives way when Modern Health Care arrives.",
  icon='A long vaulted hall with a row of beds along one wall and a small altar at the far end. Stone grey, white linen, '
       'warm candlelight.',
  splash=None)

W(key='HZ_LAZAR_HOUSE', kind='REG', name='Lazar House', tech='TECH_HZ_INFIRMARIES', adv='ADVISOR_GROWTH', sizes=(1, 0, 1, 1),
  obsolete='TECH_ANTIBIOTICS', gates=[],
  eff=[('iHealth', 1), ('CommerceChanges', commerce(-2)), ('iConquestProb', 75)],
  props=[('DISEASE', -15)], flav=[('GROWTH', 4)],
  pedia="Leprosy, a slow infection that destroys nerves and disfigures the face and limbs, frightened medieval Europe more "
        "than almost any other disease. Towns built lazar houses, named after the beggar Lazarus of the Gospel, usually "
        "outside the walls on a road where travellers would pass and give alms, and by the thirteenth century there were "
        "thousands of them. A leper declared unclean was separated from the community and lived under a rule much like a "
        "monk's; in 1179 the Third Lateran Council allowed leper communities their own churches and cemeteries. As the "
        "disease grew rarer at the end of the Middle Ages, many houses took in other sick people instead. In 1873 "
        "Gerhard Armauer Hansen of Bergen saw the bacterium that causes leprosy, and modern drugs now cure it.",
  strat="Keeping the contagious apart cuts disease in the city sharply, at a small cost in gold, until Antibiotics make "
        "it unnecessary.",
  icon='A small stone chapel and a low walled house outside a town gate, a wooden alms bowl on a post by the road. Grey '
       'stone, brown wood, pale green fields.',
  splash=None)

W(key='HZ_MANSURI_BIMARISTAN', kind='WW', name='Mansuri Bimaristan', tech='TECH_HZ_INFIRMARIES', adv='ADVISOR_GROWTH',
  sizes=(2, 0, 1, 2), gates=[('ConstructCondition', ('raw', [('Greater', [('AttributeType', 'ATTRIBUTE_POPULATION'), ('Constant', 6)])])), ('PrereqInCityBuildings', blist(['BUILDING_HZ_INFIRMARY']))],
  eff=[('iGlobalHealth', 1), ('SpecialistCounts', slots([('DOCTOR', 2)]))] + culture(4), gp=('UNIT_DOCTOR', 2),
  props=[('DISEASE', -50), ('EDUCATION', 5), ('TOURISM', 4)], flav=[('GROWTH', 7), ('CULTURE', 3)], nuke=True,
  pedia="In 1284 Sultan al-Mansur Qalawun of Egypt began a great complex on the main street of Cairo: a mausoleum, a "
        "college and a hospital, the hospital finished first, in less than six months. As a young emir he had fallen ill "
        "in Damascus and been cured in the hospital of Nur al-Din, and he had vowed to build one like it. The Mansuri "
        "bimaristan was endowed so that its care cost the patient nothing: men and women in separate wards, the sick in "
        "mind as well as in body, with a pharmacy, a library and halls where physicians taught. Patients were fed, music "
        "was used to soothe them, and those who left were given money so they need not go straight back to work. It "
        "treated patients for more than five hundred years; most of the old building was pulled down in 1910, and a "
        "hospital still works on the site.",
  strat="Free care for all makes every one of your cities healthier, adds doctors and learning here, and draws Great "
        "Doctors. Build it in a large city with an Infirmary.",
  icon='A carved stone portal with a pointed arch and a tall minaret behind it. Honey-coloured stone, turquoise and a '
       'deep blue sky.',
  splash='Inside the courtyard of a great medieval Cairo hospital: a marble fountain in the middle, carved iwans with '
         'pointed arches on each side, patients resting on cushioned benches in the shade, a physician in a turban '
         'teaching students from a book, an attendant carrying a tray of bread and bowls, and two musicians playing an '
         'oud and a flute for the sick. A minaret and the dome of a mausoleum rise above. Honey stone, turquoise, '
         'white, warm afternoon light.')

# ---------------------------------------------------------------- Vaccination (Industrial, cost column 62)
W(key='HZ_VACCINATION_STATION', kind='REG', name='Vaccination Station', tech='TECH_HZ_VACCINATION', adv='ADVISOR_GROWTH',
  sizes=(1, 0, 1, 1), gates=[('PrereqOrBuildings', blist(CARE_CHAIN))],
  eff=[('iHealth', 2), ('CommerceChanges', commerce(-2)), ('BonusHealthChanges', bonus_health([('BONUS_COW', 1)]))],
  props=[('DISEASE', -20)], flav=[('GROWTH', 6)],
  pedia="Vaccination spread faster than the institutions to deliver it. At first a vaccinator had to keep the cowpox alive "
        "by passing it from arm to arm: matter taken from the sore of one child about a week after vaccination was used "
        "to vaccinate the next. Charitable societies opened stations where the poor could bring their children free of "
        "charge, and governments followed: Britain's National Vaccine Establishment of 1808 supplied vaccine to doctors, "
        "and from 1853 the vaccination of infants in England and Wales was compulsory, with public vaccinators paid for "
        "each child. Later in the century vaccine was grown on the skin of calves, which ended the risk of passing other "
        "diseases from arm to arm. The vaccination station, with its waiting mothers and its register of names, was "
        "among the first places where the state took charge of everyone's health.",
  strat="Cuts disease sharply and makes the city healthier, a little more so where cattle are at hand; it needs an "
        "Infirmary, a doctor's practice or a hospital.",
  icon='A plain brick doorway with a painted sign showing a lancet and a cow, mothers with babies waiting on a bench. '
       'Red brick, cream, soft green.',
  splash=None)

W(key='HZ_BOARD_OF_HEALTH', kind='REG', name='Board of Health', tech='TECH_HZ_VACCINATION', adv='ADVISOR_GROWTH',
  sizes=(1, 0, 1, 1), gates=[('PrereqInCityBuildings', blist(['BUILDING_SEWER_SYSTEM']))],
  eff=[('iHealth', 1), ('CommerceChanges', commerce(-3))],
  props=[('DISEASE', -20), ('WATER_POLLUTION', -10)], flav=[('GROWTH', 5)],
  pedia="In 1842 Edwin Chadwick's report on the sanitary condition of the labouring population showed how filth, foul "
        "water and crowding cut short the lives of the poor in Britain's industrial towns. The Public Health Act of 1848 "
        "answered with a General Board of Health in London and local boards that could lay sewers, supply clean water, "
        "clear refuse and appoint a medical officer of health. Other countries followed; in the United States, "
        "Louisiana set up a state board of health in 1855, chiefly to keep quarantine at New Orleans, and Massachusetts "
        "the first with broad public health powers in 1869. Boards of health quarantined ships, closed "
        "polluted wells, inspected lodging houses, counted deaths by their causes and published the figures, which showed "
        "where the next effort was needed. Historians credit their quiet work with much of the fall in deaths in the "
        "towns of the late nineteenth century.",
  strat="Officials with the power to clean up lower disease and water pollution in a city that already has sewers.",
  icon='A sober town-hall door with a brass plate, a ledger of death figures and a drain cover in front. Dark green, brass, '
       'grey stone.',
  splash=None)

# ---------------------------------------------------------------- Germ Theory (Industrial, cost column 64)
W(key='HZ_ISOLATION_HOSPITAL', kind='REG', name='Isolation Hospital', tech='TECH_HZ_GERM_THEORY', adv='ADVISOR_GROWTH',
  sizes=(2, 0, 1, 1), obsolete='TECH_MODERN_HEALTH_CARE', gates=[('PrereqOrBuildings', blist(CARE_CHAIN))],
  eff=[('iHealth', 1), ('CommerceChanges', commerce(-3))],
  props=[('DISEASE', -25)], flav=[('GROWTH', 5)],
  pedia="Once diseases were known to pass from person to person, separating the sick from the healthy became a public "
        "duty. The London Fever Hospital opened in 1802 for patients with typhus and other fevers, and later in the "
        "century towns across Britain and Europe built isolation hospitals for scarlet fever, diphtheria, smallpox and "
        "typhoid. They were laid out as separate pavilions, one for each disease, widely spaced, with plenty of air, "
        "washable walls and steam disinfectors for clothes and bedding. Laws required doctors to report infectious cases "
        "so that patients could be moved before they infected their families. The isolation hospital was germ theory "
        "turned into bricks: it cut epidemics short until vaccines and antibiotics left most of its wards empty.",
  strat="The strongest defence against disease of its age, for a large city that already has an Infirmary, a doctor or a "
        "hospital; it is retired by Modern Health Care.",
  icon='Three small separate brick pavilions on a lawn, each with tall windows, behind a low fence. Red brick, white '
       'window frames, green grass.',
  splash=None)

W(key='HZ_PASTEUR_INSTITUTE', kind='WW', name='Pasteur Institute', tech='TECH_HZ_GERM_THEORY', adv='ADVISOR_SCIENCE',
  sizes=(2, 0, 1, 2), gates=[('iPrereqPopulation', 7), ('PrereqInCityBuildings', blist(['BUILDING_MICROBIOLOGY_LAB']))],
  eff=[('CommerceChanges', commerce(0, 8)), ('FreeSpecialistCounts', free_spec([('SCIENTIST', 1)])),
       ('GlobalBuildingExtraCommerces', gbec([('BUILDING_VACCINE_LAB', (0, 2)), ('BUILDING_HZ_VACCINATION_STATION', (0, 1)),
                                              ('BUILDING_HZ_ISOLATION_HOSPITAL', (0, 1))]))],
  gp=('UNIT_SCIENTIST', 2), props=[('DISEASE', -50), ('EDUCATION', 10), ('TOURISM', 3)],
  flav=[('SCIENCE', 7), ('GROWTH', 4)], nuke=True,
  pedia="On 6 July 1885 Louis Pasteur treated Joseph Meister, a nine-year-old boy bitten by a rabid dog, with his "
        "experimental vaccine, and the boy lived. Gifts poured in from around the world, and with them Pasteur founded "
        "an institute in Paris for research, teaching and the making of vaccines; it was founded on 4 June 1887 and "
        "opened on 14 November 1888. Its scientists worked on everything germ theory touched: Emile Roux developed a "
        "serum against diphtheria, Albert Calmette and Camille Guerin made the BCG vaccine against tuberculosis, first "
        "given in 1921, and in 1983 a team there was the first to isolate the virus that causes AIDS. From 1891, when "
        "Calmette opened one in Saigon, Pasteur institutes spread across the world, and more than thirty belong to its "
        "network today. Pasteur himself is buried in a chapel inside the first building.",
  strat="Its worldwide network adds research to every Vaccine Lab, Vaccination Station and Isolation Hospital you own; "
        "build it in a large city with a Microbiology Lab.",
  icon='A dignified brick and stone institute front with a central pediment and a small statue before it. Brick red, '
       'cream stone, slate roof.',
  splash='Paris, 1888: the new brick-and-stone Pasteur Institute behind iron railings on a bright autumn morning. Inside a '
         'tall-windowed laboratory seen through the glass, scientists in long coats bend over microscopes, rows of '
         'swan-necked flasks and culture bottles on the benches; in the courtyard a mother leads a small boy towards the '
         'door. Brick red, cream, slate grey, the glint of glassware.')

# ---------------------------------------------------------------- Anesthesia (Industrial, cost column 65)
W(key='HZ_OPERATING_THEATRE', kind='REG', name='Operating Theatre', tech='TECH_HZ_ANESTHESIA', adv='ADVISOR_GROWTH',
  sizes=(2, 0, 2, 2), gates=[('Bonus', 'BONUS_CHEMICALS')],
  eff=[('iHealth', 2), ('CommerceChanges', commerce(-2)), ('SpecialistCounts', slots([('DOCTOR', 1)])),
       ('HealUnitCombatTypes', heal([('PEOPLE', 8), ('ANIMALS', 3)])), ('iConquestProb', 75)],
  props=[('DISEASE', -10)], flav=[('GROWTH', 5), ('MILITARY', 2)],
  pedia="Operations were once performed wherever the patient lay, or in the theatres of the teaching hospitals, where "
        "students crowded steep tiers to watch. The operating theatre of St Thomas's Hospital in London, built in 1822 in "
        "a church attic and rediscovered in 1957, still shows the old arrangement: a wooden table, standing room behind "
        "a rail, and a box of sawdust underneath to catch the blood. Anesthesia changed everything that happened in such "
        "rooms. Surgeons could work slowly and carefully, and so they could attempt operations inside the abdomen and "
        "the chest. Antisepsis and then asepsis followed: sterilized instruments, gowns, masks and, from about 1890, "
        "rubber gloves, introduced at Johns Hopkins by William Halsted. The modern operating theatre, bright, white and "
        "scrubbed, is the room where all these changes meet.",
  strat="Wounded soldiers and animals heal much faster here and the city gains health and a doctor; it needs chemicals "
        "for the anaesthetic and never goes out of date.",
  icon='An operating table under a big round lamp, a tray of steel instruments beside it. White, steel grey, pale green.',
  splash=None)

W(key='HZ_ETHER_DOME', kind='WW', name='Ether Dome', tech='TECH_HZ_ANESTHESIA', adv='ADVISOR_GROWTH', sizes=(2, 0, 1, 2),
  gates=[('iPrereqPopulation', 7), ('PrereqInCityBuildings', blist(['BUILDING_HZ_OPERATING_THEATRE']))],
  eff=[('iHealth', 2), ('BuildingHappinessChanges', bhappy([('BUILDING_HZ_OPERATING_THEATRE', 1)])),
       ('HealUnitCombatTypes', heal([('PEOPLE', 15)]))] + culture(4),
  gp=('UNIT_DOCTOR', 2), props=[('TOURISM', 4)], flav=[('GROWTH', 6), ('CULTURE', 3)], nuke=True,
  pedia="The operating amphitheatre at the top of the Bulfinch Building of the Massachusetts General Hospital in Boston "
        "was built in 1821 and used for surgery until 1867. On 16 October 1846 its tiers of seats were full of doctors "
        "and students who had come to watch a dentist, William Morton, make a claim that many expected to fail. Morton "
        "held a glass globe of ether vapour to the face of Gilbert Abbott, a young printer, and when Abbott was "
        "insensible the surgeon John Collins Warren cut away part of a tumour in his neck. Abbott felt no pain. Warren "
        "is reported to have told the audience that this was no humbug, and within weeks the news had crossed the "
        "Atlantic. The room has been called the Ether Dome ever since. It is a National Historic Landmark, and an "
        "Egyptian mummy, given to the hospital in 1823, still keeps watch there.",
  strat="Surgery without pain makes every city with an Operating Theatre happier, and wounded units heal very quickly in "
        "this city.",
  icon='A small domed amphitheatre with steep curved tiers of seats around an operating chair. White plaster, dark wood, '
       'a skylight glow.',
  splash='Boston, 16 October 1846: a steep semicircular amphitheatre under a skylit dome, its tiers crowded with men in '
         'dark frock coats leaning forward. In the centre a young man lies insensible in a red velvet operating chair; a '
         'dentist holds a glass globe of ether to his face while an elderly surgeon with a scalpel bends over his neck. '
         'Morning light falls from the dome. Dark wood, white plaster, red velvet, deep greens and blacks.')

W(key='HZ_ROYAL_COLLEGE_OF_SURGEONS', kind='NW', name='Royal College of Surgeons', tech='TECH_HZ_ANESTHESIA',
  adv='ADVISOR_GROWTH', sizes=(1, 0, 0, 1),
  gates=[('PrereqInCityBuildings', blist(['BUILDING_HZ_OPERATING_THEATRE'])),
         ('PrereqAmountBuildings', amount([('BUILDING_HZ_OPERATING_THEATRE', 2), ('BUILDING_HZ_INFIRMARY', 3)]))],
  eff=[('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_OPERATING_THEATRE', (0, 2)), ('BUILDING_HZ_INFIRMARY', (0, 1)),
                                              ('BUILDING_HZ_RADIOLOGY_CLINIC', (0, 1))]))] + culture(3),
  gp=('UNIT_DOCTOR', 2), props=[('EDUCATION', 10), ('TOURISM', 2)], flav=[('GROWTH', 5), ('SCIENCE', 4)], nuke=False,
  pedia="For centuries English surgeons were tradesmen, joined with the barbers in one London company from 1540. In 1745 "
        "they broke away as the Company of Surgeons, in 1800 a royal charter made them the Royal College of Surgeons in "
        "London, and in 1843 a new charter gave the present name, the Royal College of Surgeons of England. From its "
        "house in Lincoln's Inn Fields the College examined and licensed surgeons and set the standards of their "
        "training. In 1799 the government bought the collection of the surgeon and anatomist John Hunter, thousands of "
        "preparations showing how bodies are built and how disease alters them, and gave it to the surgeons to keep; it "
        "became the Hunterian Museum. Anesthesia and antisepsis made surgery a profession of science rather than speed, "
        "and the College made sure its members were trained for it.",
  strat="The crown of the Remedy: every Operating Theatre, Infirmary and Radiology Clinic in your empire adds research. It needs "
        "several Operating Theatres and Infirmaries first.",
  icon='A classical portico with six columns and a coat of arms above the entrance. Pale Portland stone, gold and a '
       'grey London sky.',
  splash='Lincoln\'s Inn Fields, London, in the 1850s: the pale stone portico of the Royal College of Surgeons with its '
         'six Ionic columns, gentlemen in top hats climbing the steps with books under their arms. Through a tall window '
         'beside it, glass cases of anatomical specimens and skeletons in a galleried museum hall. Pale stone, gaslight '
         'gold, plane-tree green, a soft grey sky.')

# ---------------------------------------------------------------- X-Rays (Industrial, cost column 68)
W(key='HZ_RADIOLOGY_CLINIC', kind='REG', name='Radiology Clinic', tech='TECH_HZ_XRAYS', adv='ADVISOR_GROWTH',
  sizes=(2, 0, 2, 2), gates=[('bPrereqPower', 1), ('Bonus', 'BONUS_GLASSWARE'), ('PrereqOrBuildings', blist(HOSPITALS))],
  eff=[('iHealth', 2), ('CommerceChanges', commerce(-5, 3)), ('SpecialistCounts', slots([('DOCTOR', 1)])),
       ('HealUnitCombatTypes', heal([('PEOPLE', 4)]))],
  props=[('DISEASE', -10)], flav=[('GROWTH', 4), ('SCIENCE', 3)],
  pedia="Within weeks of Roentgen's announcement, physicians and photographers were taking X-ray pictures of fractures "
        "and swallowed coins, and within months hospitals opened X-ray rooms; one of the first was set up at the Glasgow "
        "Royal Infirmary in 1896. Early radiographers worked with bare tubes and long exposures and tested the strength "
        "of their beams on their own hands; many paid with burns, amputations and cancer. Lead screens, aprons and limits "
        "on dose slowly followed. The radiology department became the place where a doctor's guess turned into a "
        "picture: a fracture, a shadow of tuberculosis on the lung, a stone in the kidney, a bullet in a soldier's thigh. "
        "In the First World War X-ray units went to the front in vans, and radiology grew into a medical specialty of "
        "its own.",
  strat="Pictures of the inside of the body make the city healthier and add a little research; it needs power, glassware "
        "for the tubes and a hospital.",
  icon='A glass X-ray tube on a wooden stand above a photographic plate showing a hand. Glass green, dark wood, '
       'blue-white glow.',
  splash=None)

W(key='HZ_RADIUM_INSTITUTE', kind='WW', name='Radium Institute', tech='TECH_HZ_XRAYS', adv='ADVISOR_SCIENCE',
  sizes=(2, 0, 2, 2), gates=[('iPrereqPopulation', 7), ('bPrereqPower', 1),
                             ('PrereqInCityBuildings', blist(['BUILDING_HZ_RADIOLOGY_CLINIC', 'BUILDING_UNIVERSITY']))],
  eff=[('CommerceChanges', commerce(-10, 12)), ('FreeSpecialistCounts', free_spec([('SCIENTIST', 2)])),
       ('SpecialistCounts', slots([('DOCTOR', 2)]))],
  gp=('UNIT_SCIENTIST', 2), props=[('EDUCATION', 15), ('TOURISM', 3)], flav=[('SCIENCE', 8), ('GROWTH', 3)], nuke=True,
  pedia="In 1909 the University of Paris and the Pasteur Institute agreed to found a Radium Institute for Marie Curie, "
        "who had discovered radium with her husband Pierre in 1898. It had two laboratories facing each other across a "
        "garden: one for physics and chemistry under Curie, and one under the physician Claudius Regaud for the effects "
        "of radiation on living things, where treatment of cancer by radiation was developed. The Curie building was "
        "finished in 1914, weeks before the First World War. Curie turned at once to X-rays: she fitted cars with X-ray "
        "tubes and generators so that surgeons near the front could find bullets and broken bones, went to the front "
        "herself with her daughter Irene, and the institute trained some 150 women to run the equipment. In 1970 it "
        "merged with the Curie Foundation to form the Institut Curie, which still treats cancer on the same site.",
  strat="A great research centre: scientists, research, education and room for doctors in a powered university city "
        "with a Radiology Clinic.",
  icon='A small glowing vial of radium in front of a two-storey Parisian laboratory building. Pale stone, green-blue glow, '
       'slate roof.',
  splash='Paris, 1914: a modest pale stone laboratory pavilion with tall windows beside a young garden of lime trees. In '
         'the street before it stands a boxy early motorcar painted with a red cross, its rear doors open to show an '
         'X-ray tube and a generator; a small woman in a dark dress and her teenage daughter load equipment into it. '
         'Pale stone, leaf green, dark blue, a faint green-blue glow in a window.')

# ---------------------------------------------------------------- Organ Transplantation (Atomic, cost column 80)
W(key='HZ_TRANSPLANT_CENTER', kind='REG', name='Transplant Center', tech='TECH_HZ_ORGAN_TRANSPLANTATION',
  adv='ADVISOR_GROWTH', sizes=(2, 0, 2, 2), gates=[('bPrereqPower', 1), ('PrereqOrBuildings', blist(HOSPITALS))],
  eff=[('iHealth', 3), ('CommerceChanges', commerce(-10, 3)), ('SpecialistCounts', slots([('DOCTOR', 2)])),
       ('BonusHealthChanges', bonus_health([('BONUS_REPLACEMENT_ORGANS', 2)]))],
  props=[], flav=[('GROWTH', 6), ('SCIENCE', 2)],
  pedia="A transplant is a race against time that involves two patients and a great many people. A transplant center "
        "keeps the surgical teams, the laboratories that type the tissues of donor and recipient, and the physicians who "
        "manage the drugs that hold rejection back for the rest of a patient's life. Kidneys came first, then livers, "
        "hearts, lungs and pancreases. Organs must be matched, kept cold and moved quickly: a heart can be kept outside "
        "the body for only a few hours. National networks keep the waiting lists and decide fairly who receives each "
        "organ, and laws define when death has occurred and how consent is given. Living donors can give a kidney or part "
        "of a liver, and many recipients have lived for decades with a donated organ.",
  strat="A powered hospital city gains much health, two doctors and some research, and more health still once "
        "replacement organs can be grown.",
  icon='An insulated organ transport box with a red heart symbol beside a hospital doorway. White, red, steel blue.',
  splash=None)

W(key='HZ_GROOTE_SCHUUR_HOSPITAL', kind='WW', name='Groote Schuur Hospital', tech='TECH_HZ_ORGAN_TRANSPLANTATION',
  adv='ADVISOR_GROWTH', sizes=(2, 0, 2, 2),
  gates=[('ConstructCondition', ('raw', [('Greater', [('AttributeType', 'ATTRIBUTE_POPULATION'), ('Constant', 6)])])), ('bPrereqPower', 1), ('PrereqInCityBuildings', blist(['BUILDING_HZ_TRANSPLANT_CENTER']))],
  eff=[('iHealth', 4), ('FreeSpecialistCounts', free_spec([('DOCTOR', 2)]))] + culture(6),
  gp=('UNIT_DOCTOR', 3), props=[('TOURISM', 6)], flav=[('GROWTH', 7), ('CULTURE', 3)], nuke=True,
  pedia="Groote Schuur Hospital opened in 1938 on the slopes of Devil's Peak above Cape Town. On 3 December 1967 a team "
        "led by the surgeon Christiaan Barnard removed the failing heart of Louis Washkansky, a fifty-five-year-old "
        "grocer, and replaced it with the heart of Denise Darvall, a woman of twenty-five who had been struck by a drunk "
        "driver and whose brain showed no more activity. The new heart beat. The news made Barnard famous overnight and "
        "set off a wave of heart transplants around the world. Washkansky lived for eighteen days, until pneumonia took "
        "him, his defences weakened by the drugs that kept the heart from being rejected; Barnard's second patient, "
        "Philip Blaiberg, lived for well over a year. Most early recipients died soon, and the operation became common "
        "only when better drugs arrived. The rooms where it happened are now a museum.",
  strat="A heart that beats in another body makes the world watch: health, free doctors, Great Doctors and lasting "
        "culture for a large powered city with a Transplant Center.",
  icon='A long white hospital building with a red-tiled roof below a flat-topped mountain. White, terracotta, mountain '
       'grey-green.',
  splash='Cape Town, December 1967, before dawn: a long white hospital with red-tiled roofs below the dark mass of Devil\'s '
         'Peak, one row of windows brightly lit. Through the nearest window, a surgical team in green gowns and masks bends '
         'over an operating table under round lamps, a heart-lung machine beside them. Deep blue pre-dawn sky, white '
         'walls, surgical green, warm window light.')

# ---------------------------------------------------------------- Medical Imaging (Information, cost column 89)
W(key='HZ_DIAGNOSTIC_IMAGING_CENTER', kind='REG', name='Diagnostic Imaging Center', tech='TECH_HZ_MEDICAL_IMAGING',
  adv='ADVISOR_GROWTH', sizes=(2, 0, 2, 2),
  gates=[('bPrereqPower', 1), ('Bonus', 'BONUS_COMPUTERS'),
         ('PrereqOrBuildings', blist(['BUILDING_MRI_LAB', 'BUILDING_HEALTHCARE_MEGACOMPLEX']))],
  eff=[('iHealth', 1), ('CommerceChanges', commerce(-10, 5)), ('SpecialistCounts', slots([('DOCTOR', 1)]))],
  props=[('DISEASE', -15)], flav=[('GROWTH', 5), ('SCIENCE', 3)],
  pedia="A modern imaging department gathers machines that each see the body differently. Computed tomography combines "
        "many X-ray views into slices of the body in seconds and is the first choice after an accident or a stroke. "
        "Magnetic resonance uses a superconducting magnet and radio waves to show soft tissue, the brain, joints and "
        "tumours, without radiation. Ultrasound shows moving organs and the unborn child, and nuclear medicine and "
        "positron emission scanners show where tissue is active, finding cancers that have spread. Radiologists read the "
        "images, now stored and sent as digital files so that a specialist far away can study them too. Imaging has "
        "replaced most exploratory operations: where a surgeon once had to open the body to find out what was wrong, a "
        "scan now answers the question first.",
  strat="CT, ultrasound and PET beside the MRI Lab find disease early: health, a doctor and research for a powered "
        "city with an MRI Lab and computers.",
  icon='A white doughnut-shaped CT scanner with a patient table sliding into it. White, pale blue, soft grey.',
  splash=None)

# ---------------------------------------------------------------- Connectomics (Nanotech, cost column 101)
W(key='HZ_BRAIN_MAPPING_CENTER', kind='REG', name='Brain Mapping Center', tech='TECH_HZ_CONNECTOMICS', adv='ADVISOR_SCIENCE',
  sizes=(2, 0, 2, 2),
  gates=[('bPrereqPower', 1), ('Bonus', 'BONUS_COMPUTERS'),
         ('PrereqOrBuildings', blist(['BUILDING_NEUROSCIENCE_CENTER', 'BUILDING_HEALTHCARE_MEGACOMPLEX']))],
  eff=[('iHealth', 1), ('CommerceChanges', commerce(-15, 10)), ('SpecialistCounts', slots([('SCIENTIST', 1)]))],
  props=[('EDUCATION', 8)], flav=[('SCIENCE', 6), ('GROWTH', 2)],
  pedia="Mapping a brain connection by connection is an industrial process. A brain mapping center joins the parts: "
        "machines that cut preserved tissue into sections thousands of times thinner than paper, banks of electron "
        "microscopes imaging them day and night, and computing halls where learning software traces every nerve fibre "
        "through millions of images while human proofreaders check its work. The fruit fly brain took such teams years; "
        "a human brain holds more than half a million times as many neurons. Here the maps of many brains are compared, "
        "so that the wiring of a healthy brain can be set beside one changed by epilepsy, injury or dementia, and "
        "treatment can be aimed at a single circuit rather than at the whole brain. It is slow, patient work, and every "
        "finished map is shared.",
  strat="Research, education and a scientist for a powered city with a Neuroscience Center and computers.",
  icon='A thin slice of brain tissue on a glass slide under the lens of a large microscope, a web of traced lines on a '
       'screen behind. Steel, violet stain, cyan lines.',
  splash=None)

# ---------------------------------------------------------------- Nanomedicine (Nanotech, cost column 106)
W(key='HZ_NANOTHERAPY_CLINIC', kind='REG', name='Nanotherapy Clinic', tech='TECH_HZ_NANOMEDICINE', adv='ADVISOR_GROWTH',
  sizes=(2, 0, 2, 2),
  gates=[('bPrereqPower', 1), ('PrereqBonuses', bonus_or(['BONUS_NANOBOTS', 'BONUS_SMART_MEDICINE'])),
         ('PrereqOrBuildings', blist(['BUILDING_MEDICAL_CLINIC', 'BUILDING_HEALTHCARE_MEGACOMPLEX']))],
  eff=[('iHealth', 3), ('CommerceChanges', commerce(-10))],
  props=[('DISEASE', -25)], flav=[('GROWTH', 6)],
  pedia="In the nanotherapy clinic medicine is delivered by machines too small to see. Patients receive infusions of "
        "particles designed to find one kind of cell: a cancer, an infected cell, the plaque in a narrowing artery. Each "
        "carries its drug sealed until it meets its target, or a tool to repair what it finds, and signals what it has "
        "done. Doctors follow the swarms with imaging and can switch them off with a signal from outside the body, and "
        "the machines break down harmlessly when their work is finished. Treatments that once meant weeks of side "
        "effects become a short visit. It is the practical form of the idea Richard Feynman passed on in 1959, that one "
        "day a patient might swallow the surgeon.",
  strat="Machines in the bloodstream make the city much healthier and cut disease; it needs power, nanobots or smart "
        "medicine and a Medical Clinic.",
  icon='A drip bag of shimmering silver fluid feeding a fine tube, tiny spheres glinting in it. Silver, white, pale '
       'cyan.',
  splash=None)

W(key='HZ_RADIATION_REPAIR_WARD', kind='REG', name='Radiation Repair Ward', tech='TECH_HZ_NANOMEDICINE', adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 1), space=True, cost=5255, cats=SOL_WIDE, gates=[],
  eff=[('iHealth', 3), ('SpecialistCounts', slots([('DOCTOR', 1)])), ('iConquestProb', 66)],
  props=[('DISEASE', -15)], flav=[('GROWTH', 6)],
  pedia="Beyond the shelter of the Earth's magnetic field and atmosphere, people live in a steady rain of cosmic rays "
        "and, now and then, the burst of particles thrown out by a solar storm. Each hit can break the DNA of a cell, and "
        "over the years the damage adds up to cancers, cataracts and harm to the brain and the heart. Shielding of water, "
        "rock and metal stops much of it but never all. A radiation repair ward treats the rest from inside: residents "
        "come in regularly for courses of medical nanomachines that check their cells, mend broken strands of DNA and "
        "clear away cells too damaged to repair. With it a family can hope to live as long in a habitat between the "
        "planets as on the Earth.",
  strat="A space health building: settlements anywhere in the Solar System become healthier and gain a doctor.",
  icon='A curved white ward module with a window of stars, a faint golden shield glow around a resting figure. White, '
       'gold, black space.',
  splash=None)

# ====================================================================================================== RE-HOMES
# (type, kind, old_tech, new_tech, why) - verdicts from tools\rehome_check.py, 2026-11-14
REHOME = [
    ('BUILDING_VACCINE_LAB', 'building', 'TECH_ANTIBIOTICS', 'TECH_HZ_VACCINATION',
     'a laboratory that makes vaccines is the subject of Vaccination, not of antibiotics; rehome_check.py: column 68 -> 62, '
     'EARLIER by 6, nothing stranded, VERDICT SAFE-EARLIER (it still waits for a Hospital, column 67)'),
    ('BUILDING_MRI_LAB', 'building', 'TECH_GENETICS', 'TECH_HZ_MEDICAL_IMAGING',
     'magnetic resonance imaging is the core of Medical Imaging and has nothing to do with genetics; rehome_check.py: '
     'column 84 -> 89, LATER by 5, nothing stranded (the Human Connectome Project needs 5 of them and comes later still), '
     'VERDICT SAFE-LATER'),
    ('BUILDING_RESPIROCYTE_INJECTION', 'building', 'TECH_SMART_DRUGS', 'TECH_HZ_NANOMEDICINE',
     'the respirocyte is Freitas\'s nanomedical machine, the textbook example of Nanomedicine; rehome_check.py: column '
     '106 -> 106.5, within one column, nothing stranded, VERDICT SAFE-SAME'),
    ('BUILDING_HZ_HUMAN_CONNECTOME', 'building', 'TECH_BRAIN_MACHINE_INTERFACE', 'TECH_HZ_CONNECTOMICS',
     'a project to map the connections of the human brain is the subject of Connectomics (this batch builds the Brain '
     'Mapping Center beside it, no second connectome wonder); rehome_check.py: column 98 -> 101, LATER by 3, nothing '
     'stranded, VERDICT SAFE-LATER'),
]

# ====================================================================================================== GREAT PEOPLE
GP = [
    ('UNIT_DOCTOR', 'Hanaoka Seishu', 'Japanese surgeon (1760-1835); in 1804 operated on a breast cancer under general anaesthesia from his herbal potion tsusensan'),
    ('UNIT_DOCTOR', 'Crawford Long', 'American physician (1815-1878); used ether for an operation in Georgia in 1842'),
    ('UNIT_DOCTOR', 'James Young Simpson', 'Scottish obstetrician (1811-1870); introduced chloroform anaesthesia in 1847'),
    ('UNIT_DOCTOR', 'John Hunter', 'Scottish surgeon and anatomist (1728-1793); his collection became the Hunterian Museum of the Royal College of Surgeons'),
    ('UNIT_DOCTOR', 'Dominique Jean Larrey', 'French military surgeon (1766-1842); created the flying ambulances of the Napoleonic armies'),
    ('UNIT_DOCTOR', 'William Halsted', 'American surgeon (1852-1922) at Johns Hopkins; introduced rubber surgical gloves around 1890 and the surgical residency'),
    ('UNIT_DOCTOR', 'Joseph Murray', 'American surgeon (1919-2012); led the first successful kidney transplant, Boston, 23 December 1954'),
    ('UNIT_SCIENTIST', 'Wilhelm Roentgen', 'German physicist (1845-1923); discovered X-rays in 1895, first Nobel Prize in Physics 1901'),
    ('UNIT_SCIENTIST', 'Peter Medawar', 'British biologist (1915-1987); showed that graft rejection is immunological and that tolerance can be acquired'),
    ('UNIT_SCIENTIST', 'Paul Lauterbur', 'American chemist (1929-2007); published the principle of magnetic resonance imaging in 1973'),
    ('UNIT_GREAT_ENGINEER', 'Godfrey Hounsfield', 'British electrical engineer (1919-2004); built the first CT scanner, first patient scan 1971'),
]

HINTS = [
    "Anesthesia's Operating Theatre never goes out of date, so build it everywhere you fight: wounded units heal fast "
    "there, and the Ether Dome makes every one of them a source of happiness.",
    "The Pasteur Institute adds research to every Vaccine Lab, Vaccination Station and Isolation Hospital you own, so "
    "build the network first and the institute second.",
]


# ====================================================================================================== emit
def esc(s):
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


def cost_of(e):
    return e['cost'] if e.get('space') else earth_cost(e['tech'], e['kind'])


def building_xml(e):
    t = 'BUILDING_' + e['key']
    kind = e['kind']
    space = e.get('space', False)
    L = [('Type', t)]
    if kind == 'WW':
        L.append(('iMaxGlobalInstances', 1))
    elif kind == 'NW':
        L.append(('iMaxPlayerInstances', 1))
    L.append(('MapCategoryTypes', [('MapCategoryType', c) for c in e.get('cats', EARTH)]))
    L += [('Description', 'TXT_KEY_' + t), ('Civilopedia', 'TXT_KEY_' + t + '_PEDIA'), ('Strategy', 'TXT_KEY_' + t + '_STRATEGY'),
          ('Advisor', e['adv']), ('ArtDefineTag', 'ART_DEF_' + t)]
    if kind in ('WW', 'NW'):
        L.append(('MovieDefineTag', 'ART_DEF_MOVIE_' + e['key']))
    L += [('fVisibilityPriority', 1), ('PrereqTech', e['tech'])]
    L += e['gates']
    if e.get('obsolete'):
        L.append(('ObsoleteTech', e['obsolete']))
    s = e['sizes']
    L += [('iCost', cost_of(e)), ('iCostSizeModifier', s[0]), ('iCostCountModifier', s[1]),
          ('iCostMaterialsModifier', s[2]), ('iCostComplexityModifier', s[3]),
          ('iHurryCostModifier', 10000 if space else 100)]
    L += e['eff']
    if e.get('gp'):
        L += [('GreatPeopleUnitType', e['gp'][0]), ('iGreatPeopleRateChange', e['gp'][1])]
    if kind in ('WW', 'NW'):
        L.append(('iAsset', 20 if space else 10))
    L.append(('Flavors', flavors(e['flav'])))
    if kind == 'WW':
        L.append(('iConquestProb', 100))
    elif kind == 'NW':
        L.append(('bNeverCapture', 1))
    if e.get('nuke'):
        L.append(('bNukeImmune', 1))
    if e['props']:
        L.append(('PropertyManipulators', props(e['props'])))
    out = ['\t\t<BuildingInfo>']
    for tag, v in L:
        emit_value(out, 3, tag, v)
    out.append('\t\t</BuildingInfo>')
    return out


def words(s):
    return len(s.split())


def bad_chars(s):
    return any(ord(ch) > 126 for ch in s) or any(ch in s for ch in '%<>&\t\n[]')


def check():
    problems = []
    keys = set()
    plan = dict((t['type'], t) for t in TECHS)
    for t in TECHS:
        for lab in ('name', 'quote', 'pedia', 'strat', 'icon', 'qsrc'):
            if bad_chars(t[lab]):
                problems.append('%s %s: bad character' % (t['type'], lab))
        if not 120 <= words(t['pedia']) <= 200:
            problems.append('%s pedia %d words' % (t['type'], words(t['pedia'])))
        if len(t['quote']) > 220:
            problems.append('%s quote %d chars' % (t['type'], len(t['quote'])))
        if re.search(r'\d', t['strat']):
            problems.append('%s strategy has a digit' % t['type'])
    for e in SPEC:
        k = e['key']
        if k in keys:
            problems.append('duplicate key ' + k)
        keys.add(k)
        for lab in ('name', 'pedia', 'strat', 'icon'):
            if bad_chars(e[lab]):
                problems.append('%s %s: bad character' % (k, lab))
        if e.get('splash') and bad_chars(e['splash']):
            problems.append('%s splash: bad character' % k)
        if (e['kind'] in ('WW', 'NW')) != bool(e.get('splash')):
            problems.append('%s: wonders need a splash brief, ordinary buildings none' % k)
        if not 90 <= words(e['pedia']) <= 160:
            problems.append('%s pedia %d words' % (k, words(e['pedia'])))
        if re.search(r'\d', e['strat']):
            problems.append('%s strategy has a digit' % k)
        if len(re.findall(r'[.!?](\s|$)', e['strat'])) > 2:
            problems.append('%s strategy has more than two sentences' % k)
        if e['tech'] not in plan:
            problems.append('%s: PrereqTech %s is not a technology of thread TM' % (k, e['tech']))
        if e.get('obsolete') and COST_COL[e['obsolete']] <= COST_COL[e['tech']]:
            problems.append('%s: obsolete tech not later than prereq' % k)
    return problems


def write(path, text):
    d = os.path.dirname(path)
    if not os.path.isdir(d):
        os.makedirs(d)
    with io.open(path, 'w', encoding='ascii', newline='\n') as f:
        f.write(text)


def main():
    problems = check()
    print('technologies %d, buildings %d (REG %d, WW %d, NW %d)' % (
        len(TECHS), len(SPEC), sum(1 for e in SPEC if e['kind'] == 'REG'), sum(1 for e in SPEC if e['kind'] == 'WW'),
        sum(1 for e in SPEC if e['kind'] == 'NW')))
    for t in TECHS:
        print('  TECH %-32s col %-4d pedia %3d w  quote %3d ch' % (t['type'], COST_COL[t['type']], words(t['pedia']), len(t['quote'])))
    for e in SPEC:
        print('  %-3s %-34s %-31s %6d  pedia %3d w  strat %2d w' % (
            e['kind'], e['key'], e['tech'], cost_of(e), words(e['pedia']), words(e['strat'])))
    if problems:
        print('PROBLEMS:')
        for p in problems:
            print('  ' + p)
        sys.exit(1)

    # techs_TM.tsv
    rows = ['type\tadvisor\tflavors\teffects\tquote_source']
    for t in TECHS:
        rows.append('\t'.join((t['type'], t['adv'], t['flav'], t['eff'], t['qsrc'])))
    write(os.path.join(TM, 'techs_TM.tsv'), '\n'.join(rows) + '\n')

    # buildings
    nreg = sum(1 for e in SPEC if e['kind'] == 'REG')
    xml = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch TM (round 7 "Tapestry", thread the Remedy): medicine and public health - %d '
           'buildings, %d World Wonders, %d National Wonder -->' % (nreg, sum(1 for e in SPEC if e['kind'] == 'WW'),
                                                                   sum(1 for e in SPEC if e['kind'] == 'NW')),
           '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">',
           '\t<BuildingInfos>']
    for e in SPEC:
        xml += building_xml(e)
    xml += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    write(os.path.join(TM, 'Modules', 'Horizons', 'Horizons_TM_CIV4BuildingInfos.xml'), '\n'.join(xml))

    # game text: technologies first, then buildings
    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']

    def text(k, v):
        return ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % esc(v), '\t</TEXT>']
    for t in TECHS:
        b = 'TXT_KEY_' + t['type']
        txt += text(b, t['name']) + text(b + '_PEDIA', t['pedia']) + text(b + '_QUOTE', t['quote']) + \
            text(b + '_STRATEGY', t['strat'])
    for e in SPEC:
        b = 'TXT_KEY_BUILDING_' + e['key']
        txt += text(b, e['name']) + text(b + '_PEDIA', e['pedia']) + text(b + '_STRATEGY', e['strat'])
    txt += ['</Civ4GameText>', '']
    write(os.path.join(TM, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_TM_CIV4GameText.xml'), '\n'.join(txt))

    # art requests
    rows = ['id\tkind\tsubject\tbrief']
    for t in TECHS:
        rows.append('\t'.join(('hz_tech_' + t['type'][len('TECH_HZ_'):].lower(), 'icon', 'technology ' + t['name'],
                               t['icon'] + ' One bold object, readable at 48 pixels; no text.')))
    for e in SPEC:
        i = 'hz_' + e['key'][len('HZ_'):].lower()
        label = {'REG': 'building', 'WW': 'World Wonder', 'NW': 'National Wonder'}[e['kind']]
        rows.append('\t'.join((i, 'icon', '%s %s' % (label, e['name']), e['icon'] + ' 64x64 button, one bold silhouette; no text.')))
        if e.get('splash'):
            rows.append('\t'.join((i, 'splash', '%s %s' % (label, e['name']), e['splash'] + ' 720x480 splash; no text.')))
    write(os.path.join(TM, 'art_TM.tsv'), '\n'.join(rows) + '\n')

    # re-homes, great people, hints
    rows = ['type\tkind\told_tech\tnew_tech\twhy'] + ['\t'.join(r) for r in REHOME]
    write(os.path.join(TM, 'rehome_TM.tsv'), '\n'.join(rows) + '\n')
    rows = ['unit\tname\tnote'] + ['\t'.join(r) for r in GP]
    write(os.path.join(TM, 'gp_names_TM.tsv'), '\n'.join(rows) + '\n')
    write(os.path.join(TM, 'hints_TM.json'), json.dumps(HINTS, indent=2) + '\n')
    print('written: techs_TM.tsv, building XML, game text, art_TM.tsv (%d rows), rehome_TM.tsv, gp_names_TM.tsv, '
          'hints_TM.json' % (sum(1 for _ in TECHS) + len(SPEC) + sum(1 for e in SPEC if e.get('splash'))))


if __name__ == '__main__':
    main()
