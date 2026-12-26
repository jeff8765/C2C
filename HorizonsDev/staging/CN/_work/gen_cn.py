# -*- coding: ascii -*-
"""Generator for Horizons batch CN (round 8 "Crescendo"): the thread "the Mind" - the study of mind and the machines
that think.

    python gen_cn.py

ONE table (the data section below) holds every name, number and text of the batch. It writes:
  Modules\\Horizons\\Horizons_CN_CIV4BuildingInfos.xml     ordinary buildings, World Wonders, National Wonders
  XML\\GameText\\Modules\\Horizons\\Horizons_CN_CIV4GameText.xml   buildings + the four texts of the 9 technologies
  techs_CN.tsv, art_CN.tsv, rehome_CN.tsv, gp_names_CN.tsv, hints_CN.json
Edit here and re-run; never hand-edit the generated files. notes_CN.md is written by hand.
"""
import io, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
CN = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(CN))
PLAN = os.path.join(HZ, 'content', 'r8', 'TECH_PLAN_R8.tsv')
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
COST_BASE = dict((int(k), v) for k, v in R['cost_base'].items())
EARTH = ['MAPCATEGORY_EARTH']
SPACE = ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_LUNAR', 'MAPCATEGORY_MARTIAN', 'MAPCATEGORY_VENUSIAN',
         'MAPCATEGORY_JOVIAN', 'MAPCATEGORY_TITANIC', 'MAPCATEGORY_SOLAR_SYSTEM']
MULT = {'REG': 1, 'NW': 2, 'WW': 6}

# Switch of guide 4.3: the capstone carries the tradition promotion of batch NT.
USE_TRADITION = True
TRADITION = 'PROMOTION_HZ_TRADITION_MIND'
CAPSTONE = 'HZ_CAPSTONE_MIND'


def plan_rows():
    rows = {}
    lines = io.open(PLAN, encoding='utf-8').read().splitlines()
    head = lines[0].split('\t')
    for ln in lines[1:]:
        if not ln.strip():
            continue
        d = dict(zip(head, ln.split('\t')))
        if d.get('thread') == 'CN' and d.get('round') == '8':
            rows[d['type']] = d
    return rows


PLAN_CN = plan_rows()


def cost(tech, kind):
    """The mod's cost table at the technology's cost_col (TECH_PLAN_R8.tsv), x1 / x2 / x6 (guide 1.4, R8-B13)."""
    return COST_BASE[int(PLAN_CN[tech]['cost_col'])] * MULT[kind]


# ------------------------------------------------------------------ XML value helpers (TK pattern)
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


def bhappy(pairs):
    return ('raw', [('BuildingHappinessChange', [('BuildingType', b), ('iHappinessChange', h)]) for b, h in pairs])


def amount(pairs):
    return ('raw', [('PrereqBuilding', [('BuildingType', b), ('iNumBuildingNeeded', n)]) for b, n in pairs])


def specialists(pairs):
    return ('raw', [('SpecialistCount', [('SpecialistType', s), ('iSpecialistCount', n)]) for s, n in pairs])


def free_specialists(pairs):
    return ('raw', [('FreeSpecialistCount', [('SpecialistType', s), ('iFreeSpecialistCount', n)]) for s, n in pairs])


def flavors(pairs):
    return ('raw', [('Flavor', [('FlavorType', 'FLAVOR_' + f), ('iFlavor', n)]) for f, n in pairs])


def props(pairs):
    return ('raw', [('PropertySource', [('PropertySourceType', 'PROPERTYSOURCE_CONSTANT'), ('PropertyType', 'PROPERTY_' + p),
                                        ('iAmountPerTurn', a)]) for p, a in pairs])


def culture_doubling(n):
    return [('CommerceChangeDoubleTimes', commerce(0, 0, 1000))] if n else []


MA, PSY, NEU, PSA, COG, AI, LM, MP, ME = (
    'TECH_HZ_MEMORY_ARTS', 'TECH_HZ_PSYCHIATRY', 'TECH_HZ_NEUROLOGY', 'TECH_HZ_PSYCHOANALYSIS',
    'TECH_HZ_COGNITIVE_SCIENCE', 'TECH_HZ_ARTIFICIAL_INTELLIGENCE', 'TECH_HZ_LANGUAGE_MODELS',
    'TECH_HZ_MEMORY_PROSTHESES', 'TECH_HZ_MACHINE_ETHICS')
HOSPITALS = ['BUILDING_HOSPITAL', 'BUILDING_HEALTHCARE_MEGACOMPLEX']
CLINICS = ['BUILDING_MEDICAL_CLINIC', 'BUILDING_HOSPITAL', 'BUILDING_HEALTHCARE_MEGACOMPLEX']
AI_BUILDINGS = ['BUILDING_ARTIFICIAL_INTELLIGENCE_LAB', 'BUILDING_ARTIFICIAL_INTELLIGENCE_CORE']

# ====================================================================================== THE TABLE
# ---------------------------------------------------------------- technologies
# type: (advisor, flavors, effect, quote_source, pedia, quote, strategy, icon brief)
TECHS = {}
TECHS[MA] = (
    'ADVISOR_CULTURE', 'FLAVOR_CULTURE:4;FLAVOR_SCIENCE:4', 'bGoodyTech:1',
    'Rhetorica ad Herennium III.xvi.28 (first century BC), trans. Harry Caplan, Loeb Classical Library 403 (1954); '
    'wording checked on the University of Texas "Memoria" pages (laits.utexas.edu/memoria/Ad_Herennium_Passages.html)',
    "The art of memory taught a speaker to remember a long speech by placing vivid images in an imagined building and "
    "walking through it in order. The Greeks credited the method to the poet Simonides of Ceos, and the Dialexis, a "
    "fragment of about 400 BC, already gives advice on memory. The Rhetorica ad Herennium of the first century BC set "
    "out the rules: quiet, well-lit places of moderate size, about thirty feet apart, every fifth one marked, filled "
    "with striking images. Memory was the fourth of the five parts of rhetoric, and Quintilian taught the method in "
    "the Roman schools of the first century AD. Medieval scholars kept the art alive, and Thomas Aquinas counted "
    "artificial memory as part of the virtue of prudence. In 1596 the Jesuit Matteo Ricci offered a memory palace to "
    "Chinese scholars preparing for the civil examinations. For centuries learning by heart, helped by such methods, "
    "was the core of Education, though humanists such as Erasmus mocked the art's more extravagant claims.",
    '"Now let me turn to the treasure-house of the ideas supplied by Invention, to the guardian of all the parts of '
    'rhetoric, the Memory." - Rhetorica ad Herennium',
    "Memory Arts opens the Mnemonist's School, which raises research, culture and education in early cities.",
    'A small classical temple facade drawn in gold lines, with a glowing image placed between each pair of columns '
    '(a key, a ring, a hand). Gold on deep blue.')
TECHS[PSY] = (
    'ADVISOR_GROWTH', 'FLAVOR_GROWTH:4;FLAVOR_SCIENCE:4;FLAVOR_CULTURE:2', '',
    'Dorothea Dix, Memorial to the Legislature of Massachusetts (1843), p. 2, as quoted in Wikipedia "Dorothea Dix" '
    '(footnote 17); the cut words, given there as "in cages, stalls, pens!", are replaced by the ellipsis',
    "For most of history the mad were kept by their families, in monasteries or in prisons. A few hospitals set rooms "
    "apart for them: the hospital that Ahmad ibn Tulun built in Cairo in 872 cared for the insane, and the priory of "
    "Bethlem in London housed six insane men at the start of the fifteenth century. In the eighteenth century reformers "
    "began to treat them as patients. Vincenzo Chiarugi ran the Bonifacio hospital in Florence from 1788, and its rules "
    "of 1789 forbade inflicting pain. At Bic&#234;tre in revolutionary Paris the superintendent Jean-Baptiste Pussin banned "
    "chains in 1797, and the physician Philippe Pinel, who credited him, carried the reform to the Salp&#234;tri&#232;re; the "
    "Quaker William Tuke had opened the York Retreat in 1796. Their moral treatment relied on calm, work and "
    "kindness. In 1808 Johann Christian Reil named the new medicine psychiatry, and an English act of the same year let "
    "counties build public asylums. Courts began to ask asylum doctors whether an accused had understood his act, and "
    "the insanity rules of 1843 joined psychiatry to Criminology.",
    '"I proceed, Gentlemen, briefly to call your attention to the present state of Insane Persons confined within this '
    'Commonwealth... Chained, naked, beaten with rods, and lashed into obedience." - Dorothea Dix',
    "Psychiatry brings the School for the Deaf and two wonders of humane care and teaching, the York Retreat and the "
    "Institut National de Jeunes Sourds.",
    'A broken iron chain falling open around a small green sprig of leaves. Iron grey and soft green on cream.')
TECHS[NEU] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:6;FLAVOR_GROWTH:3', '',
    'Charles Sherrington, Man on His Nature (Gifford Lectures 1937-38; Cambridge University Press, 1940), chapter 7 '
    '"The Brain and its Work", pp. 224-225; wording checked on Wikiquote "Charles Scott Sherrington"',
    "Neurology made the brain and nerves the organs of the mind. In Cerebri anatome (1664) the Oxford physician Thomas "
    "Willis, one of the experimenters who founded the Royal Society, described the brain and its nerves in minute "
    "detail, with drawings by Christopher Wren; he named the ring of arteries at its base and gave the study its name, "
    "neurology. In the 1780s Luigi Galvani made the legs of dead frogs twitch with electricity "
    "and concluded that nerves carry an electrical force of their own. In 1861 the Paris "
    "surgeon Paul Broca found the damage that had taken a man's speech in a small part of the left frontal lobe: "
    "speech, at least, had a place. In 1873 Camillo Golgi found a silver stain that turned single nerve cells black, "
    "and in 1888 Santiago Ram&#243;n y Cajal used it to show that the brain is built of separate cells, the neurons; the "
    "two shared the Nobel Prize of 1906. From 1882 Jean-Martin Charcot held the first European chair of diseases of "
    "the nervous system, and Wilhelm Wundt, trained as a physiologist, made the mind itself a subject of laboratory "
    "experiment, the beginning of Psychology.",
    '"Swiftly the head mass becomes an enchanted loom where millions of flashing shuttles weave a dissolving pattern, '
    'always a meaningful pattern though never an abiding one." - Charles Sherrington',
    "Neurology opens the Neurological Clinic, the Braille Press and La Salp&#234;tri&#232;re, which heal and teach "
    "your cities.",
    'A single neuron drawn in black ink as Cajal drew them, with a star-shaped cell body, branching dendrites and one '
    'long axon. Black ink on warm parchment with a touch of red.')
TECHS[PSA] = (
    'ADVISOR_CULTURE', 'FLAVOR_CULTURE:5;FLAVOR_SCIENCE:3;FLAVOR_GROWTH:2', '',
    'Sigmund Freud, The Interpretation of Dreams (1900), chapter VII, trans. James Strachey, Standard Edition vol. 5; '
    'wording checked on Wikiquote "Sigmund Freud"',
    "Psychoanalysis grew out of the consulting rooms of Vienna. In Studies on Hysteria (1895) the physicians Josef "
    "Breuer and Sigmund Freud described patients whose symptoms eased as they talked through painful memories. Freud, "
    "who had watched Charcot at the Salp&#234;tri&#232;re, went further. In The "
    "Interpretation of Dreams, which appeared in November 1899 with 1900 on its title page, he argued that dreams, "
    "slips of the tongue and symptoms disguise wishes the mind hides from itself. His patients lay on a couch and said "
    "whatever came into their heads. From 1902 a small circle met at his home on Wednesday evenings; in 1910 the "
    "International Psychoanalytical Association was founded at Nuremberg with Carl Jung as its first president, and "
    "Jung and Alfred Adler soon went their own ways. Writers and painters took up the unconscious, and Andr&#233; "
    "Breton's Manifesto of Surrealism appeared in 1924. Freud's nephew Edward Bernays turned the "
    "same insight into public relations in Crystallizing Public Opinion (1923) and Propaganda (1928).",
    '"The interpretation of dreams is the royal road to a knowledge of the unconscious activities of the mind." '
    '- Sigmund Freud',
    "Psychoanalysis opens the Child Guidance Clinic, which calms troubled cities, and Berggasse 19, a wonder of "
    "culture.",
    'A dark green chaise longue (an analyst\'s couch) covered by a patterned oriental rug, with a cushion at its head. '
    'Deep green, rust red and gold.')
TECHS[COG] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:6;FLAVOR_GROWTH:3', '',
    'George A. Miller, "The Magical Number Seven, Plus or Minus Two", Psychological Review 63 (1956), 81-97, first '
    'sentences; wording checked on psychclassics.yorku.ca/Miller/',
    "Cognitive science treats the mind as a system that takes in, stores and transforms information. George Miller "
    "dated its birth to 11 September 1956, the second day of a symposium on information theory at the Massachusetts "
    "Institute of Technology: Allen Newell and Herbert Simon described their logic machine, Noam Chomsky set out a new "
    "theory of grammar, and Miller spoke on the narrow limits of short-term memory. The programs of Artificial "
    "Intelligence gave psychologists a model of thought, and they began to study thinking again instead of behaviour "
    "alone. Chomsky's review of Skinner's Verbal Behavior (1959), the Center for Cognitive Studies at Harvard (1960) and "
    "Ulric Neisser's Cognitive Psychology (1967) followed, and in the late 1970s the Sloan Foundation put the name "
    "cognitive science on the meeting of psychology, linguistics, neuroscience, computer science, anthropology and philosophy. "
    "Cognitive scientists also revived networks of simple units: the parallel distributed processing group of David "
    "Rumelhart and James McClelland and the backpropagation paper of 1986 prepared the way for Neural Networks, while "
    "studies of attention and persuasion fed Media Psychology.",
    '"My problem is that I have been persecuted by an integer. For seven years this number has followed me around..." '
    '- George A. Miller',
    "Cognitive Science opens the Cognitive Therapy Clinic and the Montreal Neurological Institute, the capstone of the "
    "Mind.",
    'A human head in profile drawn as a clean outline, with a small glowing grid of connected squares (a flow chart) '
    'inside it. Teal and white on dark slate.')
TECHS[AI] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:7;FLAVOR_PRODUCTION:3;FLAVOR_GOLD:2', '',
    'J. McCarthy, M. L. Minsky, N. Rochester, C. E. Shannon, "A Proposal for the Dartmouth Summer Research Project on '
    'Artificial Intelligence" (31 August 1955); wording checked on Wikipedia "Dartmouth workshop"',
    "In 1955 John McCarthy, Marvin Minsky, Nathaniel Rochester and Claude Shannon proposed a summer study at Dartmouth "
    "College on what McCarthy named artificial intelligence, and the workshop of 1956 gave the new field its programme. "
    "That year Allen Newell, Herbert Simon and Cliff Shaw's Logic Theorist proved 38 of the first 52 theorems in a "
    "chapter of Principia Mathematica. Programs for proofs, games and puzzles followed, built on symbols, rules and "
    "search, and Joseph Weizenbaum's ELIZA (1964-67) imitated the questions of a psychotherapist. At the Stanford Research Institute, Shakey (1966-72) became the first mobile robot to "
    "reason about its own actions, and its builders published the A* search that route-finding programs still use. "
    "From 1965 Edward Feigenbaum's group at Stanford wrote expert systems that held a specialist's rules of thumb: "
    "DENDRAL identified molecules and MYCIN advised on infections. Joined to Robotics, the field made machines that "
    "plan; sold to business in the 1980s, expert systems grew into Knowledge Management.",
    '"...every aspect of learning or any other feature of intelligence can in principle be so precisely described that a '
    'machine can be made to simulate it." - McCarthy, Minsky, Rochester and Shannon',
    "Artificial Intelligence opens the Expert Systems Office and Shakey the Robot, a wonder that strengthens every "
    "laboratory of robots and machine minds.",
    'A wheeled robot on a tall mast (a camera head on top, a box body below) beside a tree of branching search paths '
    'drawn in light. Steel grey, signal orange and pale blue.')
TECHS[LM] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:7;FLAVOR_CULTURE:2;FLAVOR_GOLD:2', '',
    'J. R. Firth, "A Synopsis of Linguistic Theory, 1930-1955", in Studies in Linguistic Analysis (Oxford: Philological '
    'Society, 1957), p. 11; wording checked on Wikipedia "John Rupert Firth"',
    "A language model predicts the next word from the words before it. The idea is old: Andrey Markov counted how "
    "vowels and consonants follow one another in Pushkin's Eugene Onegin, Claude Shannon in 1948 treated English as a "
    "chain of letters each depending on those before, and the linguist J. R. Firth taught that a word is known by the "
    "company it keeps. From 2013 programs learned word vectors from millions of sentences, points in a space where "
    "related words lie close together; and in 2017 "
    "researchers described the Transformer, a network that weighs every word of a passage against every other. Trained "
    "from 2018 on much of the written web, such models came to translate between many languages, summarise, write "
    "programs and hold conversations. Whether such models understand what they say is still argued; that they lead toward a Universal Translator is not.",
    '"You shall know a word by the company it keeps." - J. R. Firth',
    "Language Models open the Model Training Cluster on Earth and the Crew Companion for space cities.",
    'A speech bubble made of many small glowing dots joined by fine lines into a network. Electric blue and white on '
    'near-black.')
TECHS[MP] = (
    'ADVISOR_GROWTH', 'FLAVOR_GROWTH:5;FLAVOR_SCIENCE:5', '',
    'Title of the founding rat study: T. W. Berger and others, "A cortical neural prosthesis for restoring and enhancing '
    'memory", Journal of Neural Engineering 8 (2011) 046017; title checked in the references of Wikipedia "Hippocampal '
    'prosthesis" (an honest epigraph from a primary document, DECISIONS_R8 4)',
    "A memory prosthesis would do for remembering what a hearing aid does for hearing. The idea rests on the case of the "
    "patient H.M., who lost the inner temporal lobes on both sides in an operation for epilepsy in 1953 and could no "
    "longer form lasting new memories, although his older ones and his skills remained: the hippocampus turns "
    "experience into long-term memory. Theodore Berger's group at the University of Southern California modelled how "
    "the hippocampus transforms its signals, and with Hampson and Deadwyler's team at Wake Forest built a device "
    "that records the input of a damaged circuit and stimulates its output in the pattern a healthy one would "
    "produce. It restored memory in rats in 2011 and was tried in monkeys in 2012 and 2013, and a military research "
    "programme, Restoring Active Memory, sought an implant for soldiers with brain "
    "injuries. Implants that store and restore what a person knows would be a first step toward Mind Uploading.",
    '"A cortical neural prosthesis for restoring and enhancing memory." - Theodore Berger and others, 2011',
    "Memory Prostheses open the Memory Clinic on Earth and the Neuroprotection Ward in space.",
    'A seahorse-shaped hippocampus drawn in soft pink with a tiny gold microchip clipped to its curve and fine gold '
    'wires. Pink, gold and dark blue.')
TECHS[ME] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:5;FLAVOR_GROWTH:3;FLAVOR_GOLD:2', '',
    'The Bletchley Declaration by Countries Attending the AI Safety Summit, 1-2 November 2023 (gov.uk, policy paper, '
    'published 1 November 2023), second paragraph',
    "Machine ethics asks how a machine that acts on its own can be made to act well. Norbert Wiener warned in 1960 "
    "that a machine must be given the purpose its makers really desire, and in Moral Machines (2008) Wendell Wallach "
    "and Colin Allen asked how values could be written into software. In 2017 researchers drafted the Asilomar "
    "principles for beneficial artificial intelligence, and the same year a method was published for training systems "
    "on human judgements of their behaviour; it became the usual way of teaching language models to be helpful and "
    "honest. On 1 November 2023 twenty-eight countries and the European Union agreed the Bletchley Declaration on the "
    "risks of the most capable models, and governments founded institutes to test such models before release; the "
    "European Union adopted its AI Act in 2024. Once machines become minds in their own right, the "
    "task becomes harder and more urgent: a mind that may outthink its makers must have its values checked before it "
    "can be trusted, and before Androids live among people.",
    '"...for the good of all, AI should be designed, developed, deployed, and used, in a manner that is safe, in such a '
    'way as to be human-centric, trustworthy and responsible." - The Bletchley Declaration',
    "Machine Ethics opens the Algorithm Audit Office and the AI Safety Institute, which keep crime and misuse in "
    "check.",
    'A balance scale whose two pans hold a small human heart and a small square microchip, perfectly level. Gold and '
    'white on deep violet.')


# ---------------------------------------------------------------- buildings
# key = Type without BUILDING_; kind REG / NW / WW; sizes = iCost Size/Count/Materials/Complexity; space=True for space
# cities (Sol-wide map categories, iHurryCostModifier 10000, iConquestProb 66)
SPEC = []


def B(**k):
    SPEC.append(k)


# ------------------------------------------------------------------ Memory Arts (Classical, cost column 36)
B(key='HZ_MNEMONIST_SCHOOL', kind='REG', name="Mnemonist's School", tech=MA, adv='ADVISOR_CULTURE',
  sizes=(1, 1, 1, 1), gates=[], obsolete='TECH_COMPULSORY_EDUCATION',
  eff=[('CommerceChanges', commerce(0, 2, 1))], props=[('EDUCATION', 5)], flav=[('SCIENCE', 3), ('CULTURE', 3)],
  summary='+2 research, +1 culture, +5 education; obsolete with Compulsory Education',
  pedia="In the Greek and Roman world memory was a skill to be trained, and the teachers of rhetoric trained it. A pupil "
        "chose a real or imagined building, fixed a series of places in it in order, and set an image in each place for "
        "every point of a speech, so that a walk through the building in the mind brought the points back in order. "
        "Teachers were proud of their feats: Quintilian tells of Metrodorus of Scepsis, who found three hundred and "
        "sixty places in the twelve signs of the zodiac. The Rhetorica ad Herennium advised places in a deserted rather "
        "than a crowded building, and images that were striking, even absurd, because the mind keeps what is unusual. "
        "Lawyers, preachers and scholars used the method for two thousand years, and memory champions still use it.",
  strategy="A school of the memory arts adds research, a little culture and education to a young city. It loses its "
           "use once Compulsory Education brings modern schooling.",
  icon='A Roman teacher\'s wax tablet beside a small drawing of a house whose rooms each hold a bright symbol (a '
       'sword, a ship, a lamp). Wax yellow, terracotta and black.',
  splash=None)

# ------------------------------------------------------------------ Psychiatry (Renaissance, cost column 60)
B(key='HZ_SCHOOL_FOR_THE_DEAF', kind='REG', name='School for the Deaf', tech=PSY, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 1), gates=[],
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(0, 1, 1))], props=[('EDUCATION', 8)],
  flav=[('SCIENCE', 3), ('CULTURE', 2), ('GROWTH', 2)],
  summary='+1 happiness, +1 research, +1 culture, +8 education',
  pedia="Deaf children are not ill; what most of them lacked through history was a language they could see and a "
        "school that would use it. The first free school for the deaf opened in Paris around 1760, and its pupils and "
        "teachers carried its method abroad: the deaf teacher Laurent Clerc helped found the school at Hartford in "
        "1817, the first permanent school for deaf children in America. Other teachers taught only speech and "
        "lip-reading, and in 1880 an international congress at Milan voted 160 to 4 that speech should be preferred, "
        "so that sign language was driven out of many classrooms for almost a century. In 1960 William Stokoe of "
        "Gallaudet University published Sign Language Structure, the start of the research that showed sign languages "
        "to be true languages, and in 2010 the same congress apologised for Milan.",
  strategy="A school for deaf children adds education, a little research and culture, and some happiness to the city. "
           "It needs no other building and never goes out of date.",
  icon='Two hands forming a sign in front of an open schoolbook, drawn with soft motion lines. Warm skin tones, '
       'school-blue and white.',
  splash=None)

B(key='HZ_YORK_RETREAT', kind='WW', name='York Retreat', tech=PSY, adv='ADVISOR_GROWTH',
  sizes=(2, 0, 1, 2), gates=[('ConstructCondition', [('Greater', [('AttributeType', 'ATTRIBUTE_POPULATION'), ('Constant', 5)])]),
                             ('PrereqOrBuildings', blist(['BUILDING_INSANE_ASYLUM', 'BUILDING_HZ_INFIRMARY']))],
  eff=[('iHealth', 2), ('CommerceChanges', commerce(0, 0, 3))] + culture_doubling(1) +
      [('BuildingHappinessChanges', bhappy([('BUILDING_INSANE_ASYLUM', 1)]))],
  gp=('UNIT_DOCTOR', 2), props=[('TOURISM', 3)], flav=[('GROWTH', 5), ('CULTURE', 3)], nuke=True,
  summary='+2 health, +3 culture (doubles), +1 happiness in every city with an Insane Asylum, Great Doctor points; '
          'needs pop 6 and an Insane Asylum or an Infirmary',
  pedia="William Tuke, a Quaker tea merchant of York, persuaded his fellow Friends to found a house where those of "
        "them who suffered from mental illness could be cared for among their own, and in 1796 the Retreat opened in "
        "the countryside outside the city, planned for about thirty people and beginning with three. It "
        "used as little restraint as it could: patients lived as members of a household, were given work and exercise, "
        "and were treated with patience and respect. Tuke's grandson Samuel described the method in 1813 and made the "
        "name moral treatment known, and the Retreat became a model for asylums in Britain and America, among them the "
        "Hartford Retreat and Friends Hospital in Philadelphia. Opened at first only to Quakers, it came to take "
        "everyone, and its therapy centre still serves York.",
  strategy="Where kindness became a treatment: every Insane Asylum in your empire makes its city happier, and this "
           "city gains health, lasting culture and Great Doctors. It needs an Insane Asylum or an Infirmary.",
  icon='A plain two-storey brick house with a white cupola and a garden in front, a single tree beside it. Brick red, '
       'green and soft white.',
  splash='The York Retreat in the 1800s on its green hill outside York: a long, plain Georgian brick building with a '
         'small cupola, open gardens with no walls or bars, patients and Quaker attendants in grey and white working '
         'side by side in a vegetable garden, a woman reading on a bench, the towers of York Minster far off in the '
         'evening haze. Calm greens, brick red and soft grey.')

B(key='HZ_JEUNES_SOURDS', kind='WW', name='Institut National de Jeunes Sourds', tech=PSY, adv='ADVISOR_SCIENCE',
  sizes=(2, 0, 1, 2), gates=[('iPrereqPopulation', 6),
                             ('PrereqInCityBuildings', blist(['BUILDING_HZ_SCHOOL_FOR_THE_DEAF']))],
  eff=[('CommerceChanges', commerce(0, 4, 2)),
       ('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_SCHOOL_FOR_THE_DEAF', (0, 1, 1))]))],
  gp=('UNIT_SCIENTIST', 2), props=[('EDUCATION', 15), ('TOURISM', 2)], flav=[('SCIENCE', 5), ('CULTURE', 3)], nuke=True,
  summary='+4 research, +2 culture, every School for the Deaf +1 research +1 culture, +15 education, Great Scientist '
          'points; needs pop 6 and a School for the Deaf',
  pedia="The Abb&#233; Charles-Michel de l'&#201;p&#233;e met two deaf sisters in Paris who talked to each other in signs, and from "
        "about 1760 he taught deaf children without charge, using their signs and his own to teach them written French. "
        "He opened his lessons to the public and trained teachers from other countries, who founded schools of their "
        "own. Two years after his death the National Assembly named him a benefactor of humanity, and in 1791 his "
        "school became a national institution under his successor, the Abb&#233; Sicard. In 1794 it moved to an old "
        "seminary in the rue Saint-Jacques, where it still teaches. Its pupil Laurent Clerc carried its sign language "
        "to America, where it became a root of American Sign Language, and its physicians studied hearing: Prosper "
        "M&#233;ni&#232;re, who served there from 1838, traced a kind of vertigo to the inner ear.",
  strategy="The Paris institute for the deaf spreads its method: every School for the Deaf in your empire earns "
           "research and culture, and this city gains research, education and Great Scientists. It needs a School for "
           "the Deaf.",
  icon='The tall stone front of a Paris institution with a tree-lined courtyard, and a pair of signing hands above '
       'the gate. Pale stone, slate blue and gold.',
  splash='A sunlit classroom in Paris around 1780: the Abbe de l\'Epee in a black cassock signs a word before a '
         'blackboard of written French, deaf boys and girls answering him with their hands, while visitors in powdered '
         'wigs and foreign teachers with notebooks watch from benches along the wall. Tall windows, warm wood, '
         'black, cream and blue.')

# ------------------------------------------------------------------ Neurology (Industrial, cost column 70)
B(key='HZ_BRAILLE_PRESS', kind='REG', name='Braille Press', tech=NEU, adv='ADVISOR_CULTURE',
  sizes=(1, 1, 1, 1), gates=[('Bonus', 'BONUS_PAPER')],
  eff=[('CommerceChanges', commerce(0, 1, 3))], props=[('EDUCATION', 6)], flav=[('CULTURE', 4), ('SCIENCE', 2)],
  summary='+1 research, +3 culture, +6 education; needs Paper',
  pedia="Valentin Ha&#252;y's school for blind children in Paris printed books in large raised letters that were slow to "
        "read by touch. Louis Braille, blind from the age of five and a pupil there from 1819, learned of Charles "
        "Barbier's code of up to twelve raised dots and turned it into a cell of six dots that a fingertip reads at one "
        "touch; he published his system in 1829 and refined it in 1837. The school adopted it only in 1854, two years "
        "after his death, under pressure from its blind pupils, and a European conference of teachers took it up in "
        "1873. Presses followed: the American Printing House for the Blind, founded in Louisville in 1858, printed its "
        "first braille books in 1893 and became the national source of school books for blind children. Reading by "
        "touch opened libraries, music and examinations to blind people everywhere.",
  strategy="A braille press adds culture, education and a little research to the city. It needs paper.",
  icon='A sheet of thick paper with raised braille dots catching the light, a fingertip resting on them. Cream, '
       'warm shadow and ink blue.',
  splash=None)

B(key='HZ_NEUROLOGICAL_CLINIC', kind='REG', name='Neurological Clinic', tech=NEU, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 2), gates=[('PrereqOrBuildings', blist(['BUILDING_HZ_INFIRMARY'] + HOSPITALS))],
  eff=[('iHealth', 2), ('CommerceChanges', commerce(-3, 2)),
       ('SpecialistCounts', specialists([('SPECIALIST_DOCTOR', 1)]))],
  props=[('DISEASE', -5)], flav=[('GROWTH', 4), ('SCIENCE', 2)],
  summary='+2 health, +2 research, -3 gold, 1 Doctor slot, -5 disease; needs an Infirmary or a Hospital',
  pedia="Neurology became a hospital speciality in the nineteenth century. In 1859 Johanna Chandler founded the "
        "National Hospital for the Paralysed and Epileptic in Queen Square, London, the first hospital in England for "
        "diseases of the nervous system alone, and in 1882 Charcot opened a neurological clinic at the Salp&#234;tri&#232;re in "
        "Paris, the first of its kind in Europe. A neurological clinic tests reflexes, gait, speech and the senses, "
        "traces the damage to its place in the brain, the spinal cord or the nerves, and treats epilepsy, stroke, "
        "palsies and the wounds of war. In the twentieth century it added the electroencephalogram, nerve conduction "
        "tests and scans of the brain, and surgeons learned to remove tumours and the sources of severe epilepsy.",
  strategy="A neurological clinic adds health, research and a Doctor's place to the city, at some cost in gold. It "
           "needs an Infirmary or a Hospital, and several are needed for the Montreal Neurological Institute.",
  icon='A doctor\'s reflex hammer with a red rubber head crossed over a small drawing of a brain. Red, steel and pale '
       'blue.',
  splash=None)

B(key='HZ_SALPETRIERE', kind='WW', name='La Salp&#234;tri&#232;re', tech=NEU, adv='ADVISOR_SCIENCE',
  sizes=(2, 0, 1, 3), gates=[('iPrereqPopulation', 8),
                             ('PrereqInCityBuildings', blist(['BUILDING_HZ_NEUROLOGICAL_CLINIC']))],
  eff=[('CommerceChanges', commerce(0, 5)),
       ('FreeSpecialistCounts', free_specialists([('SPECIALIST_DOCTOR', 2)]))],
  gp=('UNIT_DOCTOR', 2), props=[('EDUCATION', 10), ('TOURISM', 3)], flav=[('SCIENCE', 5), ('GROWTH', 4)], nuke=True,
  summary='+5 research, 2 free Doctors, +10 education, Great Doctor points; needs pop 8 and a Neurological Clinic',
  pedia="The Salp&#234;tri&#232;re began as a gunpowder works on the edge of Paris, named for the saltpetre made there. In 1656 "
        "Louis XIV turned it into a hospice for the poor women of the city, and by the Revolution it was the largest "
        "hospice in the world, with room for ten thousand. Philippe Pinel became its chief physician in the 1790s and "
        "brought Jean-Baptiste Pussin, who had banned chains at Bic&#234;tre, to do the same for the women of the "
        "Salp&#234;tri&#232;re. Jean-Martin Charcot worked there for thirty-three years: he named and first described multiple "
        "sclerosis, gave the classic account of amyotrophic lateral sclerosis, received the first European chair of "
        "diseases of the nervous system in 1882 and taught in public on Tuesdays. Babinski, Gilles de la Tourette and, "
        "in 1885, the young Sigmund Freud learned there. Its domed chapel of about 1675 still rises over the great "
        "hospital of the Piti&#233;-Salp&#234;tri&#232;re.",
  strategy="The great Paris hospital of the nervous system brings research, two free Doctors and many Great Doctors to "
           "its city. It needs a Neurological Clinic.",
  icon='The great octagonal dome of the Salpetriere chapel above a long classical hospital wing. Pale stone, slate '
       'grey and gold.',
  splash='A crowded lecture hall of the Salpetriere in the 1880s: Jean-Martin Charcot in a dark frock coat speaks to '
         'rows of bearded doctors and students taking notes, a patient supported by an assistant beside him, a large '
         'anatomical drawing on the wall, grey daylight from tall windows. Muted browns, black, white and a touch of '
         'red; respectful, like a painting of the time.')

# ------------------------------------------------------------------ Psychoanalysis (Industrial, cost column 70)
B(key='HZ_CHILD_GUIDANCE_CLINIC', kind='REG', name='Child Guidance Clinic', tech=PSA, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 1), gates=[('PrereqInCityBuildings', blist(['BUILDING_COURTHOUSE']))],
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(-2))], props=[('CRIME', -15), ('EDUCATION', 3)],
  flav=[('GROWTH', 4), ('CULTURE', 2)],
  summary='+1 happiness, -2 gold, -15 crime, +3 education; needs a Courthouse',
  pedia="In 1909 Jane Addams and her colleagues, who had already won Chicago the world's first juvenile court, founded "
        "the Juvenile Psychopathic Institute and made the neurologist William Healy its director: instead of only "
        "punishing young offenders, it studied each child and the child's troubles. In Vienna Alfred Adler, once of "
        "Freud's circle, opened a child guidance clinic in 1919, and the city later ran twenty-eight of them. Clinics "
        "spread to Britain from 1927, and by 1955 England had three hundred. A child guidance clinic was a team: a "
        "doctor, later a child psychiatrist, with a psychologist and social workers who visited the family. It began "
        "as an answer to delinquency and grew into help for children's emotional, behavioural and school troubles.",
  strategy="A child guidance clinic lowers crime and makes the city happier, at a small cost in gold. It needs a "
           "Courthouse, for the juvenile courts it first served.",
  icon='A small wooden chair facing a larger armchair, a child\'s drawing of a sun pinned on the wall behind. Warm '
       'yellow, soft brown and sky blue.',
  splash=None)

B(key='HZ_BERGGASSE_19', kind='WW', name='Berggasse 19', tech=PSA, adv='ADVISOR_CULTURE',
  sizes=(2, 0, 1, 2), gates=[('iPrereqPopulation', 8),
                             ('PrereqOrBuildings', blist(['BUILDING_PSYCHOLOGY_LAB', 'BUILDING_HZ_CHILD_GUIDANCE_CLINIC']))],
  eff=[('CommerceChanges', commerce(0, 3, 5))] + culture_doubling(1) +
      [('BuildingHappinessChanges', bhappy([('BUILDING_HZ_CHILD_GUIDANCE_CLINIC', 1)]))],
  gp=('UNIT_ARTIST', 2), props=[('TOURISM', 5)], flav=[('CULTURE', 6), ('SCIENCE', 2)], nuke=True,
  summary='+3 research, +5 culture (doubles), +1 happiness in every city with a Child Guidance Clinic, Great Artist '
          'points; needs pop 8 and a Psychology Lab or a Child Guidance Clinic',
  pedia="Sigmund Freud moved into the newly built house at Berggasse 19 in Vienna in 1891 and lived and worked there for "
        "forty-seven years. In his practice, with the couch covered by an oriental rug and the cabinets of ancient "
        "figures he collected, he saw his patients and wrote most of his works. From 1902 a circle of followers met at "
        "his home on Wednesday evenings, the beginning of the psychoanalytic movement. After Austria was annexed in "
        "1938, Freud, who was of Jewish birth, had to leave for London with his daughter Anna; the photographer Edmund "
        "Engelman recorded the rooms before they were emptied. The couch went with him and is in the Freud Museum in "
        "London. In 1971 the Sigmund Freud Society opened a museum at Berggasse 19 in Anna Freud's presence, and in "
        "2020 it reopened enlarged.",
  strategy="The house where psychoanalysis began draws visitors, writers and artists: lasting culture and Great "
           "Artists here, and every Child Guidance Clinic you own makes its city happier. It needs a Psychology Lab or "
           "a Child Guidance Clinic.",
  icon='The street door of a Viennese apartment house with the number 19 above it in a stone arch. Cream stone, dark '
       'green door and brass.',
  splash='Freud\'s consulting room at Berggasse 19 around 1930: the couch covered with a red and blue oriental rug and '
         'cushions, an armchair at its head, shelves and glass cabinets crowded with small ancient statues, books and '
         'framed prints, afternoon light through lace curtains, a cigar in an ashtray on the desk. Deep reds, dark '
         'wood, brass and green; no person shown.')

# ------------------------------------------------------------------ Artificial Intelligence (Atomic, cost column 85)
B(key='HZ_EXPERT_SYSTEMS_OFFICE', kind='REG', name='Expert Systems Office', tech=AI, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 2), gates=[('bPrereqPower', 1), ('Bonus', 'BONUS_COMPUTERS')],
  eff=[('CommerceChanges', commerce(3, 1)), ('YieldModifiers', yields(0, 5))],
  props=[], flav=[('GOLD', 4), ('PRODUCTION', 3)],
  summary='+3 gold, +1 research, +5 percent production; needs power and Computers',
  pedia="An expert system put a specialist's rules of thumb into a computer. Knowledge engineers interviewed chemists, "
        "doctors or salesmen, wrote down how they decided, and turned it into hundreds or thousands of if-then rules "
        "that a program could chain together. The first worked at Stanford from the mid-1960s. The most profitable was "
        "XCON, written at Carnegie Mellon University from 1978 and used from 1980 by a computer maker to configure its "
        "customers' orders: by 1986 it had handled 80,000 orders with 95 to 98 percent accuracy and was thought to save "
        "its owner 25 million dollars a year. In the 1980s about two-thirds of the largest American companies used the "
        "technique, until the work of keeping the rules up to date and cheaper desktop tools ended the boom.",
  strategy="An office of expert systems speeds the city's work and brings in gold. It needs power and computers.",
  icon='A green-on-black computer terminal showing lines of IF and THEN rules, a stack of punched printout beside it. '
       'Black, phosphor green and beige.',
  splash=None)

B(key='HZ_SHAKEY', kind='WW', name='Shakey the Robot', tech=AI, adv='ADVISOR_SCIENCE',
  sizes=(2, 0, 2, 3), gates=[('iPrereqPopulation', 10), ('bPrereqPower', 1),
                             ('PrereqOrBuildings', blist(['BUILDING_ROBOTICS_LAB', 'BUILDING_HZ_EXPERT_SYSTEMS_OFFICE']))],
  eff=[('CommerceChanges', commerce(0, 8)),
       ('GlobalBuildingExtraCommerces', gbec([('BUILDING_ROBOTICS_LAB', (0, 2)),
                                               ('BUILDING_ARTIFICIAL_INTELLIGENCE_LAB', (0, 2))]))],
  gp=('UNIT_GREAT_ENGINEER', 2), props=[('TOURISM', 2), ('EDUCATION', 10)], flav=[('SCIENCE', 6), ('PRODUCTION', 3)],
  nuke=True,
  summary='+8 research, every Robotics Lab and Artificial Intelligence Lab +2 research, +10 education, Great Engineer '
          'points; needs pop 10, power and a Robotics Lab or an Expert Systems Office',
  pedia="Shakey was built at the Artificial Intelligence Center of the Stanford Research Institute between about 1966 "
        "and 1972, under Charles Rosen, Nils Nilsson and Peter Hart. It was a wheeled cabinet carrying a television "
        "camera, range finders and bump detectors, with a radio link to its computer, and it shook as it moved, which "
        "gave it its name. Told at a console to push a block off a platform, it found a ramp, pushed it into place, "
        "rolled up and pushed the block off: the first mobile robot to reason about its own actions. Its builders "
        "invented methods still in use, among them the A* search for the shortest route, published in 1968, the Hough "
        "transform for finding lines in a picture, and the STRIPS planner. In 1970 Life magazine called it the first "
        "electronic person. Shakey now stands in the Computer History Museum in California.",
  strategy="The first robot that planned for itself raises research here, adds research to every Robotics Lab and "
           "Artificial Intelligence Lab you own, and trains Great Engineers. It needs a Robotics Lab or an Expert "
           "Systems Office.",
  icon='Shakey the robot: a boxy wheeled base with a tall mast topped by a television camera and a range finder. '
       'Grey, black and signal orange.',
  splash='A laboratory in California around 1970: Shakey, a tall wobbly robot with a boxy base, a mast and a camera '
         'head, rolls up a wooden ramp toward a block on a platform, painted walls and doorways around it, while '
         'researchers in shirtsleeves watch from behind a console with a teletype and blinking lights. Pale greens, '
         'grey, beige and orange.')

# ------------------------------------------------------------------ Cognitive Science (Atomic, cost column 85)
B(key='HZ_COGNITIVE_THERAPY_CLINIC', kind='REG', name='Cognitive Therapy Clinic', tech=COG, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 1), gates=[('PrereqOrBuildings', blist(CLINICS))],
  eff=[('iHappiness', 2), ('CommerceChanges', commerce(-4)),
       ('SpecialistCounts', specialists([('SPECIALIST_DOCTOR', 1)]))],
  props=[], flav=[('GROWTH', 5)],
  summary='+2 happiness, -4 gold, 1 Doctor slot; needs a Medical Clinic or a Hospital',
  pedia="In the early 1960s the psychiatrist Aaron Beck of the University of Pennsylvania noticed that his depressed "
        "patients lived with automatic thoughts: quick, harsh judgements of themselves, their world and their future. "
        "Instead of searching the past, he taught them to catch such thoughts, test them against the evidence and try "
        "new ways of acting. Albert Ellis had begun a similar rational therapy in the mid-1950s, and both named the "
        "Stoic philosophers as forerunners. Beck's Depression Inventory of 1961 became one of the most used measures of "
        "depression, and hundreds of trials tested the method. Joined with the techniques of the behaviourists as "
        "cognitive behavioural therapy, it became one of the most widely tested talking treatments, offered in "
        "clinics, in groups and by telephone for depression, anxiety and many other conditions.",
  strategy="A clinic of cognitive therapy makes the city happier and adds a Doctor's place, at a cost in gold. It "
           "needs a Medical Clinic or a Hospital, and several are needed for the Montreal Neurological Institute.",
  icon='A thought bubble with a tangled scribble on one side turning into a neat straight line on the other. Soft '
       'teal, charcoal and white.',
  splash=None)

B(key=CAPSTONE, kind='NW', name='Montreal Neurological Institute', tech=COG, adv='ADVISOR_SCIENCE',
  sizes=(1, 0, 0, 2), capstone=True,
  gates=[('PrereqAmountBuildings', amount([('BUILDING_HZ_NEUROLOGICAL_CLINIC', 3),
                                           ('BUILDING_HZ_COGNITIVE_THERAPY_CLINIC', 2)]))],
  eff=[('CommerceChanges', commerce(0, 6, 2)),
       ('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_NEUROLOGICAL_CLINIC', (0, 1)),
                                               ('BUILDING_HZ_COGNITIVE_THERAPY_CLINIC', (1, 1))]))],
  gp=('UNIT_DOCTOR', 2), props=[('EDUCATION', 15)], flav=[('SCIENCE', 5), ('GROWTH', 4)], nuke=False,
  summary='capstone: every Neurological Clinic +1 research, every Cognitive Therapy Clinic +1 gold +1 research; +6 '
          'research, +2 culture, +15 education, Great Doctor points, tradition promotion; needs 3 Neurological '
          'Clinics and 2 Cognitive Therapy Clinics',
  pedia="The Montreal Neurological Institute, known as The Neuro, opened at McGill University on 27 September 1934. "
        "The neurosurgeon Wilder Penfield founded it with money from the Rockefeller Foundation. With Herbert Jasper he "
        "developed the Montreal procedure: the patient stayed awake under a local anaesthetic while the surgeon "
        "stimulated the brain to find and remove the source of severe epilepsy without harming speech or movement. "
        "From the answers Penfield drew the homunculus, the map of the body in the brain, and a few patients relived "
        "vivid scenes from their past under the electrode. After the patient H.M. lost the power to form new memories "
        "in 1953, Brenda Milner of the institute showed with him that remembering facts and learning skills rest on "
        "different parts of the brain. Surgery, hospital and laboratory worked under one roof, a model for institutes "
        "of the brain everywhere.",
  strategy="The capstone of the Mind: every Neurological Clinic and Cognitive Therapy Clinic in your realm earns more, "
           "the city gains research, education and Great Doctors, and units trained here carry the tradition of the "
           "Mind. It needs several of both clinics. A National Wonder.",
  icon='A stylised brain in profile inside a shield, with a small maple-red cross of light at its centre. Deep blue, '
       'red and silver.',
  splash='The Montreal Neurological Institute in the 1940s, a grey stone tower on the slope of Mount Royal, and in the '
         'operating theatre within, a surgeon in white bends over a draped patient who is awake and speaking, while '
         'an assistant notes each answer beside a numbered paper map of the brain. Cool greys, surgical green, white '
         'and warm lamp light.')

# ------------------------------------------------------------------ Language Models (Information, cost column 98)
B(key='HZ_MODEL_TRAINING_CLUSTER', kind='REG', name='Model Training Cluster', tech=LM, adv='ADVISOR_SCIENCE',
  sizes=(2, 1, 2, 2), gates=[('bPrereqPower', 1), ('Bonus', 'BONUS_COMPUTERS'),
                             ('PrereqOrBuildings', blist(AI_BUILDINGS))],
  eff=[('CommerceChanges', commerce(-10, 8)), ('CommerceModifiers', commerce(0, 5))],
  props=[], flav=[('SCIENCE', 6)],
  summary='+8 research, +5 percent research, -10 gold; needs power, Computers and an Artificial Intelligence Lab or Core',
  pedia="A large language model is trained once, at great cost, and then used millions of times. Training passes "
        "trillions of words through thousands of specialised chips working together for weeks in a single hall of a "
        "data centre, joined by fast networks and cooled by air or water. Such halls draw as much power as a town: by "
        "the estimate of the International Energy Agency the data centres of the world used about 415 terawatt-hours "
        "of electricity in 2024, about 1.5 percent of all the electricity used on Earth, and the share was rising fast "
        "as such models grew. A training cluster turns that power into a model of language that a whole city of "
        "researchers, programmers and offices can then put to work.",
  strategy="A training cluster turns power and gold into research. It needs power, computers and an Artificial "
           "Intelligence Lab or Core, and it is costly to run.",
  icon='Long rows of black server racks with blue status lights under a white ceiling of cable trays. Black, electric '
       'blue and white.',
  splash=None)

B(key='HZ_CREW_COMPANION', kind='REG', name='Crew Companion', tech=LM, adv='ADVISOR_GROWTH', space=True,
  sizes=(1, 1, 1, 1), gates=[],
  eff=[('iHappiness', 2), ('CommerceChanges', commerce(0, 3))], props=[], flav=[('GROWTH', 4), ('SCIENCE', 2)],
  summary='space cities: +2 happiness, +3 research',
  pedia="In June 2018 a ball-shaped robot about 32 centimetres across flew to the International Space Station: CIMON, "
        "built for the German Aerospace Center. It floated on fourteen small fans, showed a face on its screen and "
        "answered spoken questions, and a second version followed in December 2019. Its makers hoped that a companion "
        "able to talk, look up procedures and keep a log would lighten a crew's work and reduce its stress. In the "
        "space cities of later times, months from Earth and minutes away by light, such a companion belongs to every "
        "habitat: a voice that knows the station's manuals, keeps the schedules and notices when someone has gone too "
        "long without speaking to anyone.",
  strategy="A crew companion makes a space city happier and adds research.",
  icon='A floating white sphere the size of a football with a simple smiling face on its screen, small fans around its '
       'rim, against a dark station window. White, blue and black.',
  splash=None)

# ------------------------------------------------------------------ Memory Prostheses (Nanotech, cost column 106)
B(key='HZ_MEMORY_CLINIC', kind='REG', name='Memory Clinic', tech=MP, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 2), gates=[('Bonus', 'BONUS_NEUROIMPLANTS'), ('PrereqOrBuildings', blist(CLINICS))],
  eff=[('iHealth', 2), ('iHappiness', 1), ('CommerceChanges', commerce(-8, 4)),
       ('SpecialistCounts', specialists([('SPECIALIST_DOCTOR', 1)]))],
  props=[], flav=[('GROWTH', 5), ('SCIENCE', 3)],
  summary='+2 health, +1 happiness, +4 research, -8 gold, 1 Doctor slot; needs Neuroimplants and a Medical Clinic or a '
          'Hospital',
  pedia="Memory clinics, first seen in Britain in the 1980s, are places where nurses, psychiatrists, psychologists and "
        "occupational therapists examine people who fear that their memory is failing, find the cause early and help "
        "them and their families plan; Britain had about 246 of them by 2009. Memory prostheses give the clinic a new "
        "task. A patient whose hippocampus has been damaged by stroke, injury or dementia can be fitted with an implant "
        "that records the signals entering the damaged circuit and stimulates its output in the pattern a healthy one "
        "would produce. The clinic sets the device, tests recall "
        "and tunes the implant as the brain changes, so that its patients can go on living their own lives.",
  strategy="A memory clinic adds health, happiness, research and a Doctor's place, at a cost in gold. It needs "
           "neuroimplants and a Medical Clinic or a Hospital.",
  icon='A small silver implant shaped like a grain of rice resting on a doctor\'s gloved fingertip, a faint outline of '
       'a brain behind. Silver, pale blue and pink.',
  splash=None)

B(key='HZ_NEUROPROTECTION_WARD', kind='REG', name='Neuroprotection Ward', tech=MP, adv='ADVISOR_GROWTH', space=True,
  sizes=(1, 1, 1, 1), gates=[],
  eff=[('iHealth', 2), ('iHappiness', 1), ('CommerceChanges', commerce(0, 2)),
       ('SpecialistCounts', specialists([('SPECIALIST_DOCTOR', 1)]))],
  props=[], flav=[('GROWTH', 5)],
  summary='space cities: +2 health, +1 happiness, +2 research, 1 Doctor slot',
  pedia="Outside the Earth's magnetic field, crews are crossed by the heavy charged particles of the galactic cosmic "
        "rays. In experiments, mice exposed to particles like those of the cosmic rays showed lasting problems of "
        "memory and attention (Cherry and others, 2012; Parihar and others, 2016), and scans of astronauts after long "
        "missions showed changes in the shape of the brain (2017). A space city therefore keeps a ward for the brain: "
        "shielded sleeping quarters, regular tests of memory and reaction, drugs that protect nerve cells and, where "
        "damage is found, memory prostheses that bridge the injured circuits. Settlers who will spend their whole "
        "lives beyond the magnetosphere need it more than any astronaut did.",
  strategy="A ward for the brain adds health, happiness, research and a Doctor's place to a space city.",
  icon='A human head in profile inside a glowing hexagonal shield, small streaks of cosmic rays bouncing off it. '
       'Deep blue, white and amber.',
  splash=None)

# ------------------------------------------------------------------ Machine Ethics (Nanotech, cost column 106)
B(key='HZ_ALGORITHM_AUDIT_OFFICE', kind='REG', name='Algorithm Audit Office', tech=ME, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1), gates=[('PrereqOrBuildings', blist(AI_BUILDINGS + ['BUILDING_NATURAL_LANGUAGE_ALGORITHMS']))],
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(-3))], props=[('CRIME', -20)],
  flav=[('GROWTH', 3), ('GOLD', 2)],
  summary='+1 happiness, -3 gold, -20 crime; needs an Artificial Intelligence Lab or Core, or Natural Language Algorithms',
  pedia="When automated systems began to decide who was hired, who got a loan or who was held before trial, people "
        "asked who checks them. In 2016 journalists tested a risk score used in American courts and reported that it "
        "wrongly marked black defendants as high risk about twice as often as white ones. New York City set up a task "
        "force on its automated decision systems in 2018, and from 2023 it required employers who screen applicants by "
        "algorithm to commission independent bias audits and publish the results. Europe's data protection law of 2018 "
        "limited decisions made by machines alone, and the European Union's AI Act of 2024 demands checks on systems it "
        "counts as high-risk. An audit office tests such systems on real cases, looks for errors and unfairness, and "
        "has them corrected.",
  strategy="An audit office for algorithms lowers crime and makes the city a little happier, at a small cost in gold. "
           "It needs an Artificial Intelligence Lab or Core, or Natural Language Algorithms.",
  icon='A magnifying glass held over a small flow chart of boxes and arrows, one arrow marked with a red warning dot. '
       'Brass, white and red.',
  splash=None)

B(key='HZ_AI_SAFETY_INSTITUTE', kind='NW', name='AI Safety Institute', tech=ME, adv='ADVISOR_SCIENCE',
  sizes=(1, 0, 0, 2), gates=[('PrereqInCityBuildings', blist(['BUILDING_HZ_ALGORITHM_AUDIT_OFFICE']))],
  eff=[('CommerceChanges', commerce(0, 10)), ('iEspionageDefense', 25),
       ('BuildingHappinessChanges', bhappy([('BUILDING_HZ_ALGORITHM_AUDIT_OFFICE', 1)]))],
  gp=('UNIT_SCIENTIST', 2), props=[('EDUCATION', 10)], flav=[('SCIENCE', 5), ('ESPIONAGE', 3)], nuke=False,
  summary='+10 research, +25 espionage defence, +1 happiness in every city with an Algorithm Audit Office, +10 '
          'education, Great Scientist points; needs an Algorithm Audit Office in the city',
  pedia="In November 2023, at the summit at Bletchley Park, the British government turned its Frontier AI Taskforce into "
        "the AI Safety Institute, a public body charged with testing the most capable AI models for dangerous "
        "abilities. The United States founded an institute within its standards agency the same month, and Japan, "
        "Singapore, Canada, South Korea and the European Union's AI Office followed in 2024; at the Seoul summit of May "
        "2024 the countries agreed to link their institutes in a network. Their staff build evaluations, try to make "
        "models misbehave in controlled tests and publish tools for others to use; in 2025 the British institute was "
        "renamed the AI Security Institute. Every nation that builds powerful machine minds will want such an "
        "institute of its own.",
  strategy="A national institute for the safety of machine minds adds research, guards the city against enemy spies "
           "and makes every city with an Algorithm Audit Office happier. It needs an Algorithm Audit Office in the "
           "city. A National Wonder.",
  icon='A shield with a circuit pattern and a small lit eye at its centre, a checkmark below. Navy, silver and green.',
  splash='A modern government laboratory at night: researchers at long desks watch screens of test results and '
         'charts, one wall showing a large grid of model evaluations in green and red, a glass wall looking out on '
         'old brick buildings and lawns in floodlight. Navy, cool white, green and red; no logos or readable text.')

# ---------------------------------------------------------------- re-home proposals
# Judged by hand (DECISIONS_R8 1). tools\rehome_check.py does not know the round-8 plan ("VERDICT: cannot be answered (unknown technology ...)", reported
# to main 2026-11-15); the verdicts below come from a manual check of every reference in the live XML and the staged
# batches (scratch script deps.py) against content\r7\cost_columns.tsv and the plan's cost_col.
REHOME = [
    ('BUILDING_INSANE_ASYLUM', 'building', 'TECH_PSYCHOLOGY', PSY,
     'The Insane Asylum (pedia: hospitals for serious mental disorder) IS the asylum of Psychiatry. rehome_check.py: '
     'cannot be answered (round-8 technology). Manual VERDICT: SAFE-EARLIER (cost column 69 -> 60; its needs Furniture '
     '(Carpentry, 12) and Bricks (Masonry) or Cement are met earlier; the only dependant, the Psychology Lab '
     '(PrereqOrBuildings, Psychology 69), only gains; trait bonuses in Thunderbrd TraitInfos are not prerequisites; '
     'not named in Assets\\Python; obsolescence (Picotechnology) and replacement (Healthcare Megacomplex) unchanged)'),
    ('BUILDING_ARTIFICIAL_INTELLIGENCE_LAB', 'building', 'TECH_NEURAL_NETWORKS', AI,
     'The Artificial Intelligence Lab (pedia: a laboratory that studies artificial intelligence; MIT 1959, Stanford '
     '1963) is the laboratory of the AI technology. rehome_check.py: cannot be answered (round-8 technology). Manual '
     'VERDICT: SAFE-EARLIER (cost column 91 -> 85; it still needs a Computer Network in the city (Computer Networks, '
     '82) and power; the only dependant, the live AlphaGo Match (Neural Networks 91; batch CA proposes Game-Playing '
     'Machines, 90), only gains; not named in Assets\\Python)'),
    ('BUILDING_NATURAL_LANGUAGE_ALGORITHMS', 'building', 'TECH_UBIQUITOUS_COMPUTING', LM,
     'Natural Language Algorithms (pedia: programs that understand normal language) are the subject of Language '
     'Models. rehome_check.py: cannot be answered (round-8 technology). Manual VERDICT: SAFE-SAME (cost column 100 -> '
     '98, but its AND technology Thought Scanning (100) and its Intuitive Algorithms (Affective Algorithms, 95) keep it '
     'at 100; dependants Semantic Web, Knowledge Navigator, Evolutionary Algorithms unchanged; not named in '
     'Assets\\Python)'),
]

# ---------------------------------------------------------------- great people names
GP = [
    ('UNIT_DOCTOR', 'Philippe Pinel', 'French physician, 1745-1826; chief physician of Bicetre and the Salpetriere, wrote the Treatise on Insanity (1801)'),
    ('UNIT_DOCTOR', 'Vincenzo Chiarugi', 'Italian physician, 1759-1820; humane rules of the Bonifacio hospital in Florence (1788-89), On Insanity (1793-94)'),
    ('UNIT_MERCHANT', 'William Tuke', 'English Quaker tea merchant, 1732-1822; founded the York Retreat (1796)'),
    ('UNIT_GREAT_STATESMAN', 'Dorothea Dix', 'American reformer, 1802-1887; Memorial to the Legislature of Massachusetts (1843), helped found some thirty asylums'),
    ('UNIT_SCIENTIST', 'Laurent Clerc', 'French deaf teacher, 1785-1869; pupil of the Paris institute, co-founder of the American School for the Deaf (1817)'),
    ('UNIT_SCIENTIST', 'Paul Broca', 'French surgeon and anthropologist, 1824-1880; located the speech area of the brain (1861)'),
    ('UNIT_SCIENTIST', 'Camillo Golgi', 'Italian physician, 1843-1926; the black reaction stain (1873), Nobel Prize 1906'),
    ('UNIT_SCIENTIST', 'Charles Sherrington', 'English physiologist, 1857-1952; the synapse, The Integrative Action of the Nervous System (1906), Nobel Prize 1932'),
    ('UNIT_SCIENTIST', 'Wilhelm Wundt', 'German physiologist and psychologist, 1832-1920; Principles of Physiological Psychology (1873-74), first psychology laboratory (Leipzig, 1879)'),
    ('UNIT_DOCTOR', 'Aaron Beck', 'American psychiatrist, 1921-2021; founder of cognitive therapy, Beck Depression Inventory (1961)'),
    ('UNIT_SCIENTIST', 'John McCarthy', 'American computer scientist, 1927-2011; named artificial intelligence (1955), created Lisp'),
    ('UNIT_GREAT_ENGINEER', 'Nils Nilsson', 'American computer scientist, 1933-2019; led the Shakey project, co-author of A* search (1968) and STRIPS'),
]

HINTS = [
    "The Montreal Neurological Institute, capstone of the Mind, needs Neurological Clinics and Cognitive Therapy "
    "Clinics in your empire - start building clinics in your large cities from the Industrial era on.",
    "The York Retreat makes every Insane Asylum you own a source of happiness, and Berggasse 19 does the same for every "
    "Child Guidance Clinic.",
]


# ====================================================================================== EMIT
def plain(s):
    """Numeric entities -> the bare ASCII letter (the art table is read by painters, not by the game)."""
    import unicodedata
    s = re.sub(r'&#([0-9]+);', lambda m: chr(int(m.group(1))), s)
    return unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode('ascii')


def esc(s):
    # a bare '&' becomes 'and'; numeric entities for accented letters (DECISIONS_R8 2) stay as they are
    return re.sub(r'&(?!#[0-9]+;)', 'and', s)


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


def building_xml(e):
    t = 'BUILDING_' + e['key']
    space = e.get('space', False)
    L = [('Type', t)]
    if e['kind'] == 'WW':
        L.append(('iMaxGlobalInstances', 1))
    elif e['kind'] == 'NW':
        L.append(('iMaxPlayerInstances', 1))
    if e.get('capstone') and USE_TRADITION:
        # guide 4.3: exactly this block, immediately before <MapCategoryTypes>
        L.append(('FreePromoTypes', ('raw', [('FreePromoType', [('PromotionType', TRADITION)])])))
    L.append(('MapCategoryTypes', [('MapCategoryType', c) for c in (SPACE if space else EARTH)]))
    L += [('Description', 'TXT_KEY_' + t), ('Civilopedia', 'TXT_KEY_' + t + '_PEDIA'),
          ('Strategy', 'TXT_KEY_' + t + '_STRATEGY'), ('Advisor', e['adv']), ('ArtDefineTag', 'ART_DEF_' + t)]
    if e['kind'] != 'REG':
        L.append(('MovieDefineTag', 'ART_DEF_MOVIE_' + e['key']))
    L += [('fVisibilityPriority', 1), ('PrereqTech', e['tech'])]
    L += e['gates']
    if e.get('obsolete'):
        L.append(('ObsoleteTech', e['obsolete']))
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
    return sorted(PLAN_CN, key=lambda x: (float(PLAN_CN[x]['x_new']), float(PLAN_CN[x]['y'])))


def text_entries():
    out = []
    for t in tech_order():
        adv, fl, effx, qs, pedia, quote, strat, icon = TECHS[t]
        base = 'TXT_KEY_' + t
        out += [(base, PLAN_CN[t]['name']), (base + '_PEDIA', pedia), (base + '_QUOTE', quote), (base + '_STRATEGY', strat)]
    for e in SPEC:
        t = 'TXT_KEY_BUILDING_' + e['key']
        out += [(t, e['name']), (t + '_PEDIA', e['pedia']), (t + '_STRATEGY', e['strategy'])]
    return out


def main():
    missing = [t for t in PLAN_CN if t not in TECHS] + [t for t in TECHS if t not in PLAN_CN]
    if missing:
        sys.exit('techs not matching the plan: %s' % missing)
    count = lambda k: sum(1 for e in SPEC if e['kind'] == k)
    xml = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch CN (round 8 "Crescendo", thread "the Mind"): the study of mind and the machines '
           'that think - %d ordinary buildings, %d World Wonders, %d National Wonders -->' % (
               count('REG'), count('WW'), count('NW')),
           '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">',
           '\t<BuildingInfos>']
    for e in SPEC:
        xml += building_xml(e)
    xml += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    write(os.path.join(CN, 'Modules', 'Horizons', 'Horizons_CN_CIV4BuildingInfos.xml'), '\n'.join(xml))

    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, v in text_entries():
        txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % esc(v), '\t</TEXT>']
    txt += ['</Civ4GameText>', '']
    write(os.path.join(CN, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_CN_CIV4GameText.xml'), '\n'.join(txt))

    rows = ['type\tadvisor\tflavors\teffects\tquote_source']
    for t in tech_order():
        adv, fl, effx, qs = TECHS[t][:4]
        rows.append('\t'.join((t, adv, fl, effx, qs)))
    write(os.path.join(CN, 'techs_CN.tsv'), '\n'.join(rows) + '\n')

    art = ['id\tkind\tsubject\tbrief']
    for t in tech_order():
        art.append('\t'.join(('hz_tech_' + t[len('TECH_HZ_'):].lower(), 'icon', PLAN_CN[t]['name'] + ' (technology)',
                              TECHS[t][7] + ' One bold object that reads at 48 pixels; no text.')))
    for e in SPEC:
        i = 'hz_' + e['key'][len('HZ_'):].lower()
        art.append('\t'.join((i, 'icon', plain(e['name']), e['icon'] + ' Button icon: one bold silhouette, readable at 64 px; no text.')))
        if e['kind'] != 'REG':
            label = 'World Wonder' if e['kind'] == 'WW' else 'National Wonder'
            art.append('\t'.join((i, 'splash', plain(e['name']), e['splash'] + ' %s splash; no readable text.' % label)))
    write(os.path.join(CN, 'art_CN.tsv'), '\n'.join(art) + '\n')

    rh = ['type\tkind\told_tech\tnew_tech\twhy'] + ['\t'.join(r) for r in REHOME]
    write(os.path.join(CN, 'rehome_CN.tsv'), '\n'.join(rh) + '\n')
    gp = ['unit\tname\tnote'] + ['\t'.join(r) for r in GP]
    write(os.path.join(CN, 'gp_names_CN.tsv'), '\n'.join(gp) + '\n')
    write(os.path.join(CN, 'hints_CN.json'), json.dumps(HINTS, indent=2) + '\n')

    print('written: %d buildings, %d text entries, %d art rows, %d re-homes, %d great-people names, %d hints'
          % (len(SPEC), len(text_entries()), len(art) - 1, len(REHOME), len(GP), len(HINTS)))
    for e in SPEC:
        print('  %-3s %-36s %-32s %6d  %s' % (e['kind'], e['key'], e['tech'], cost(e['tech'], e['kind']), e['summary']))


if __name__ == '__main__':
    main()
