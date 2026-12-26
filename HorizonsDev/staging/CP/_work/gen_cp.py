# -*- coding: ascii -*-
"""Generator for Horizons batch CP (round 8 "Crescendo"): the thread "the Altar" - religion and philosophy as ideas
and institutions (schools of thought, toleration, ethics, philosophy's institutions; no temple of a living religion).

    python gen_cp.py

ONE table (the data section below) holds every name, number and text of the batch. It writes:
  Modules\\Horizons\\Horizons_CP_CIV4BuildingInfos.xml     9 ordinary buildings (2 for space cities), 4 World Wonders,
                                                           2 National Wonders (one is the capstone)
  XML\\GameText\\Modules\\Horizons\\Horizons_CP_CIV4GameText.xml   buildings + the four texts of the 7 technologies
  techs_CP.tsv, art_CP.tsv, rehome_CP.tsv, gp_names_CP.tsv, hints_CP.json
Edit here and re-run; never hand-edit the generated files. notes_CP.md is written by hand.
"""
import io, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
CP = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(CP))
PLAN = os.path.join(HZ, 'content', 'r8', 'TECH_PLAN_R8.tsv')
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
COST_BASE = dict((int(k), v) for k, v in R['cost_base'].items())
EARTH = ['MAPCATEGORY_EARTH']
SOL_WIDE = ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_LUNAR', 'MAPCATEGORY_MARTIAN', 'MAPCATEGORY_VENUSIAN',
            'MAPCATEGORY_JOVIAN', 'MAPCATEGORY_TITANIC', 'MAPCATEGORY_SOLAR_SYSTEM']
MULT = {'REG': 1, 'NW': 2, 'WW': 6}

# Switch of guide 4.3: the capstone carries the tradition promotion of batch NT.
USE_TRADITION = True
TRADITION = 'PROMOTION_HZ_TRADITION_ALTAR'
ENVOY = 'SPECIALIST_HZ_ENVOY'


def plan_rows():
    rows = {}
    lines = io.open(PLAN, encoding='utf-8').read().splitlines()
    head = lines[0].split('\t')
    for ln in lines[1:]:
        if not ln.strip():
            continue
        d = dict(zip(head, ln.split('\t')))
        if d.get('thread') == 'CP' and d.get('round') == '8':
            rows[d['type']] = d
    return rows


PLAN_CP = plan_rows()


def cost(tech, kind):
    """The mod's cost table at the technology's cost_col (TECH_PLAN_R8.tsv), x1 / x2 / x6."""
    return COST_BASE[int(PLAN_CP[tech]['cost_col'])] * MULT[kind]


# ------------------------------------------------------------------ XML value helpers (TK pattern)
def trim(vals):
    vals = list(vals)
    while vals and vals[-1] == 0:
        vals.pop()
    return vals


def commerce(g=0, r=0, c=0, e=0):            # gold, research, culture, espionage
    return ('list', 'iCommerce', trim([g, r, c, e]))


def commerce4(g=0, r=0, c=0, e=0):           # all four (CommercePerPopChanges is written with four in live XML)
    return ('list', 'iCommerce', [g, r, c, e])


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


def techcom(pairs):
    """TechCommerceChanges: flat commerce in hundredths once the team knows the technology (CvCity 11988)."""
    return ('raw', [('TechCommerceChange', [('TechType', t), ('CommercePercents', ('list', 'iCommercePercent', trim(c)))])
                    for t, c in pairs])


def flavors(pairs):
    return ('raw', [('Flavor', [('FlavorType', 'FLAVOR_' + f), ('iFlavor', n)]) for f, n in pairs])


def props(pairs):
    return ('raw', [('PropertySource', [('PropertySourceType', 'PROPERTYSOURCE_CONSTANT'), ('PropertyType', 'PROPERTY_' + p),
                                        ('iAmountPerTurn', a)]) for p, a in pairs])


def culture_doubling(n):
    return [('CommerceChangeDoubleTimes', commerce(0, 0, 1000))] if n else []


AS, SC, TO, CR, CO, BI, AE = ('TECH_HZ_ASCETICISM', 'TECH_HZ_SCHOLASTICISM', 'TECH_HZ_TOLERATION',
                              'TECH_HZ_COMPARATIVE_RELIGION', 'TECH_HZ_COSMISM', 'TECH_HZ_BIOETHICS',
                              'TECH_HZ_ASTROETHICS')

# ====================================================================================== THE TABLE
# ---------------------------------------------------------------- technologies
# type: (advisor, flavors, effect, quote_source, pedia, quote, strategy, icon brief)
TECHS = {}
TECHS[AS] = (
    'ADVISOR_RELIGION', 'FLAVOR_RELIGION:6;FLAVOR_CULTURE:3;FLAVOR_GROWTH:1', '',
    'Abba Moses, saying 6 of the alphabetical collection of the Sayings of the Desert Fathers (Apophthegmata Patrum), '
    'trans. John Wortley, Give Me a Word: The Alphabetical Sayings of the Desert Fathers (St Vladimir Seminary '
    'Press, 2014), as cited by Wikiquote "Moses the Black" (reviewer r8-rev-threads-3: the earlier wording had no '
    'known translator)',
    "In the middle of the first millennium BC, in the kingdom of Magadha on the plain of the Ganges, a new kind of "
    "seeker left home, family and property behind. These sramanas, the strivers, wandered, begged their food, fasted "
    "and sat for long hours in discipline of body and mind, seeking release from the round of rebirth that the "
    "teaching of Reincarnation described. Among them were "
    "Mahavira, whom the Jains revere, the Buddha, and the Ajivikas, and the practices later called yoga took shape in "
    "the same ascetic circles. Kings honoured them: the Maurya emperor Ashoka and his grandson had caves cut into the "
    "granite hills of Barabar for the Ajivikas. Egypt found its own road out of the town around 270, when the young "
    "Christian Anthony gave away his land and withdrew into the desert, and his biographer "
    "Athanasius wrote that monks had made the desert a city. The inner discipline of the renouncers was handed on as Meditation, "
    "and their hermitages gathered into the first monasteries.",
    '"Go and stay in a cell; your cell will teach you everything." - Abba Moses',
    "Asceticism opens the Ascetics' Retreat, a small source of happiness, culture and Great Prophets, and the Barabar "
    "Caves; it leads on to Meditation.",
    'A plain round alms bowl of dark clay resting beside a straight wooden walking staff. Earth brown, saffron and '
    'stone grey.')
TECHS[SC] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:6;FLAVOR_RELIGION:4;FLAVOR_CULTURE:2', '',
    'Peter Abelard, Sic et Non, prologue (c. 1121), trans. W. J. Lewis from the edition of B. B. Boyer and R. McKeon '
    '(1976), Fordham Medieval Sourcebook "Abelard: Sic et Non Prologue"; the opening words "And indeed," left out',
    "Scholasticism was less a doctrine than a method: put a question, set the authorities against one another, answer "
    "the objections one by one, and reach a conclusion that reason can defend. It grew out of the schools of "
    "Monasticism and of the cathedrals of Europe. Anselm of Canterbury is called its father. Around 1121 Peter Abelard set out 158 "
    "questions on which the Church Fathers seemed to contradict each other, as exercises for his students; Peter "
    "Lombard's Sentences became the book every student of theology had to lecture on; and Thomas Aquinas built his "
    "Summa Theologiae of 1265 to 1274 entirely from such questions. The first universities, Bologna from 1088, Paris "
    "from about 1150 and Oxford from 1167, taught by lecture and disputation. Other schools reasoned the same way: in "
    "1065 the vizier Nizam al-Mulk founded the Nizamiyya of Baghdad, where al-Ghazali taught from 1091, and in China "
    "Zhu Xi built a system of principle and matter whose commentaries set the state examinations from 1313 to 1905. "
    "The scholastic method shaped Education as the universities practised it.",
    '"Through doubting we come to questioning and through questions we perceive the truth." - Peter Abelard',
    "Scholasticism brings the Disputation Hall and the Faculty of Theology, for learning and priests, and the White "
    "Deer Grotto Academy; it is a doorway to Education.",
    'A closed medieval book bound in red leather with brass corners, a black square scholar\'s cap lying on it. Red, '
    'brass and black on parchment cream.')
TECHS[TO] = (
    'ADVISOR_RELIGION', 'FLAVOR_RELIGION:5;FLAVOR_CULTURE:4;FLAVOR_GROWTH:3', 'iHappiness:1',
    'Sebastian Castellio, Contra libellum Calvini (written 1554, printed 1612): "Hominem occidere, non est doctrinam '
    'tueri, sed hominem occidere"; English as given by Wikipedia, "Sebastian Castellio" (fetched 2026-11-15)',
    "Toleration is the decision to live beside a belief one thinks wrong rather than to drive it out by force. Early "
    "voices spoke for it: in the third century BC the Indian emperor Ashoka urged his subjects in his rock edicts to "
    "honour the faiths of others. Christian Europe came to it after the Reformation had divided it and the wars of "
    "religion had worn it out. In January 1573 the nobles "
    "of Poland and Lithuania, in the Warsaw Confederation, promised peace among those who differed in religion, one of "
    "the first such acts in Europe; in 1575 the Mughal emperor Akbar opened his house of debate at Fatehpur Sikri; and "
    "in April 1598 Henry IV of France granted his Protestant subjects freedom of conscience in the Edict of Nantes. "
    "Writers made it a principle. Sebastian Castellio protested when Michael Servetus was burned at Geneva in 1553, "
    "and in 1689 John Locke's Letter Concerning Toleration argued that the care of souls does not belong to the "
    "magistrate. Freedom of conscience became one of the foundations of Liberalism.",
    '"To kill a man is not to protect a doctrine, it is to kill a man." - Sebastian Castellio',
    "Toleration makes every city a little happier and brings the Refugees' Quarter and the Ibadat Khana, which "
    "shortens anarchy and houses Envoys; it leads to Liberalism.",
    'A rolled parchment edict tied with two ribbons of different colours, one blue and one red, under a single round '
    'wax seal. Cream, blue, red and gold.')
TECHS[CR] = (
    'ADVISOR_CULTURE', 'FLAVOR_CULTURE:6;FLAVOR_RELIGION:5;FLAVOR_SCIENCE:3', '',
    'Friedrich Max Mueller, Introduction to the Science of Religion: Four Lectures Delivered at the Royal Institution '
    '(1873; lectures of 1870), Lecture I, where he adapts Goethe\'s paradox about languages',
    "In lectures at the Royal Institution in London in 1870, printed in 1873 as an Introduction to the Science of "
    "Religion, the Oxford philologist Max Mueller argued that religions could be studied side by side as languages "
    "were, and adapted Goethe's paradox about languages: he who knows one, knows none. He edited the fifty volumes of "
    "the Sacred Books of the East, English translations of the scriptures of Asia. Universities gave the new science "
    "chairs: Leiden for Cornelis Tiele in 1877, the College de France for Albert Reville in 1880. In September 1893 "
    "Chicago hosted the World's Parliament of Religions, the first organised interfaith gathering. Scholars then "
    "followed religion into the mind as well as across the map: James Frazer compared myth and rite around the world "
    "in The Golden Bough of 1890, William James wrote The Varieties of Religious Experience in 1902, and "
    "Psychoanalysis read faith as a fact of the inner life. Two generations later the Counterculture took up the "
    "Asian teachings this scholarship had made known in the West.",
    '"He who knows one, knows none." - Max Mueller',
    "Comparative Religion founds Faculties of Religious Studies and lets you convene the World's Parliament of "
    "Religions, the capstone of the Altar; it leads to Cosmism and the Counterculture.",
    'Three old books of different bindings, one red, one green, one ochre, leaning together on a shelf with a '
    'magnifying glass in front. Red, green, ochre and brass.')
TECHS[CO] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:6;FLAVOR_CULTURE:3;FLAVOR_RELIGION:2', '',
    'Nikolai Fyodorov, Filosofiya obshchago dela, vol. I (1906), p. 118 n. 5, as quoted in T. Zakydalsky and given by '
    'the Internet Encyclopedia of Philosophy, "Nikolai Fedorovich Fedorov" (iep.utm.edu/fedorov)',
    "Russian cosmism held that the task of humankind does not end at the edge of the Earth. Its founder, the Moscow "
    "librarian Nikolai Fyodorov, who lived from 1829 to 1903, taught a common task for all people: to bring the blind "
    "forces of nature under the rule of reason, to defeat death, to raise the ancestors to life and to spread life "
    "through the cosmos. Vladimir Solovyov saw in his project a movement forward of the human spirit, Dostoevsky wrote "
    "that he agreed with it in essence, and later the scientist Vladimir Vernadsky described a noosphere, a sphere of "
    "thought that would reshape the planet. The young Konstantin Tsiolkovsky studied for three years in the library "
    "where Fyodorov worked, and in 1903 he published the first serious scientific work on space travel, Exploration of "
    "Outer Space by Means of Rocket Devices. In the 1920s Soviet enthusiasts founded societies for the study of "
    "interplanetary travel, and their engineers went on to Rocketry.",
    '"One should live not for oneself nor for others but with all and for all." - Nikolai Fyodorov',
    "Cosmism gathers Cosmist Circles, which grow more useful once rockets fly, and raises the Tsiolkovsky House; it "
    "leads to Rocketry.",
    'A small brass rocket standing upright on an open book, a scatter of white stars behind it. Brass, white and deep '
    'night blue.')
TECHS[BI] = (
    'ADVISOR_GROWTH', 'FLAVOR_SCIENCE:5;FLAVOR_GROWTH:5;FLAVOR_CULTURE:2', '',
    'The Nuremberg Code, principle 1, from the judgment in United States v. Karl Brandt et al. (the Doctors\' Trial), '
    'Nuremberg, 20 August 1947',
    "Bioethics asks what medicine and the life sciences ought and ought not to do. Fritz Jahr coined the word in 1927 "
    "for a duty of respect toward animals and plants, and in 1970 Van Rensselaer Potter used it for the relationship "
    "between the biosphere and a growing human population. Its institutions grew out of the crimes and dilemmas of "
    "the twentieth century. In August 1947 the judges of the Doctors' Trial at Nuremberg set down ten principles for "
    "experiments on human beings, the first that the voluntary consent of the subject is absolutely essential. The "
    "World Medical Association adopted the Declaration of Helsinki in 1964, the Hastings Center opened in 1969 as "
    "the first institution devoted to the field, and the Belmont Report of 1979 named respect for persons, beneficence "
    "and justice as its principles. When genetic engineering arrived on the heels of Genetics, about 140 biologists, "
    "lawyers and physicians met at Asilomar in California in February 1975 and wrote the voluntary safety rules under "
    "which Gene Manipulation went ahead.",
    '"The voluntary consent of the human subject is absolutely essential." - The Nuremberg Code, 1947',
    "Bioethics sets up Research Ethics Committees, which add research and health, and lets you found the Institute of "
    "Society, Ethics and the Life Sciences; it opens the way to Gene Manipulation.",
    'A blue double helix standing upright between the two pans of a golden balance. Blue, gold and white on dark '
    'green.')
TECHS[AE] = (
    'ADVISOR_CULTURE', 'FLAVOR_CULTURE:6;FLAVOR_GROWTH:4;FLAVOR_SCIENCE:3', '',
    'Committee on Space Research (COSPAR), Resolution 26 (1964), as quoted by Wikipedia, "Planetary protection" '
    '(fetched 2026-11-15)',
    "Astroethics, the ethics of space and of other worlds, asks what is owed to places that may hold life of their own "
    "and to places that surely hold none. Its oldest rules are practical. In 1958 the National Academy of Sciences of "
    "the United States urged that lunar and planetary studies be planned with great care and deep concern; in 1964 "
    "the Committee on Space Research resolved that Mars must not be contaminated with life from Earth; Article IX of "
    "the Outer Space Treaty of 1967 bound its parties to avoid the harmful contamination of the Moon and other "
    "bodies, and the first crews and samples back from the Moon were held in quarantine. Philosophers then took up "
    "the larger question. Robert Zubrin argued that a failure to make Mars habitable would be a failure to live up to "
    "human nature; ecocentric thinkers answered that life elsewhere, even microbial life, has value of its own; and "
    "Christopher McKay proposed helping native Martian life, if it exists, to fill a whole planet. Planetary "
    "Terraforming made the question practical, and a shared ethic of many worlds prepares Cultural Evolution.",
    '"All practical steps should be taken to ensure that Mars be not biologically contaminated." - COSPAR, '
    'Resolution 26, 1964',
    "Astroethics brings the Settlement Ethics Council and the Hall of Quiet to cities beyond the Earth; it leads to "
    "Cultural Evolution.",
    'A small rust-red planet resting in an open human hand, seen against black space with a few stars. Rust red, warm '
    'skin tones and black.')

# ---------------------------------------------------------------- buildings
# key = Type without BUILDING_; kind REG / NW / WW; sizes = iCost Size/Count/Materials/Complexity
# space=True: map categories of every Sol world and habitat, iHurryCostModifier 10000
SPEC = []


def B(**k):
    k.setdefault('space', False)
    k.setdefault('gp', None)
    k.setdefault('props', [])
    k.setdefault('nuke', False)
    SPEC.append(k)


# ------------------------------------------------------------------ Asceticism (Ancient, cost column 31)
B(key='HZ_ASCETICS_RETREAT', kind='REG', name="Ascetics' Retreat", tech=AS, adv='ADVISOR_RELIGION',
  sizes=(1, 1, 1, 1), gates=[],
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(0, 0, 1))],
  gp=('UNIT_PROPHET', 1), flav=[('RELIGION', 4), ('CULTURE', 2)],
  summary='+1 happy, +1 culture, 1 Great Prophet point; never obsolete',
  pedia="Ascetics needed little: a cave, a hut of leaves at the edge of the forest, a bare cell outside the town. Yet "
        "the places where they gathered became schools of a kind. In India the wandering sramanas lived on alms and "
        "walked from village to village, but in the months of the monsoon rains they stayed in one place, and "
        "householders gave them shelter and food. In Egypt from the fourth century hermits settled near one another in "
        "the deserts of Nitria, Kellia and Scetis, in small groups of two to six around an elder, and came together "
        "for worship at the end of the week. Visitors walked out to such retreats to ask for a word of counsel, and "
        "many went home changed. A town that kept its ascetics found in them teachers, makers of peace in quarrels "
        "and, now and then, the founders of new traditions.",
  strategy="A quiet retreat at the edge of town makes the city a little happier and more cultured and slowly draws "
           "Great Prophets. It never goes out of date, and several are needed for the World's Parliament of Religions.",
  icon='A small hut of leaves and branches at the mouth of a rock cave, a single oil lamp burning inside. Green, '
       'earth brown and lamp gold.',
  splash=None)

B(key='HZ_BARABAR_CAVES', kind='WW', name='Barabar Caves', tech=AS, adv='ADVISOR_RELIGION',
  sizes=(2, 0, 1, 2), gates=[('iPrereqPopulation', 4), ('PrereqInCityBuildings', blist(['BUILDING_HZ_ASCETICS_RETREAT']))],
  eff=[('CommerceChanges', commerce(0, 0, 3))] + culture_doubling(1) +
      [('BuildingHappinessChanges', bhappy([('BUILDING_HZ_ASCETICS_RETREAT', 1)]))],
  gp=('UNIT_PROPHET', 2), props=[('TOURISM', 3)], flav=[('RELIGION', 5), ('CULTURE', 4)], nuke=True,
  summary="+3 culture (doubles), +1 happy in every city with an Ascetics' Retreat, Great Prophet points; needs pop 4 "
          "and an Ascetics' Retreat",
  pedia="In the rocky hills of Barabar and Nagarjuni, north of Gaya in Bihar, seven chambers were cut into solid "
        "granite under the Maurya emperors in the third century BC. They are the oldest surviving rock-cut caves in "
        "India. Inscriptions of Ashoka, from the twelfth and nineteenth years of his reign, give caves on Barabar Hill "
        "to the Ajivikas, an ascetic order that has since vanished; his grandson Dasaratha dedicated three more on "
        "Nagarjuni Hill as a hermitage for the most pious Ajivikas. Most caves have two chambers whose granite walls "
        "were polished to a mirror finish, so that every sound returns as a long echo. The Lomas Rishi cave, perhaps "
        "never finished, has a doorway carved in imitation of a wooden hut with a row of elephants along its arch, an "
        "early example of the arched doorway of later Indian cave halls. Rivals later chiselled the name of the "
        "Ajivikas out of some of the inscriptions.",
  strategy="Mirror-polished halls for the ascetics bring lasting culture and Great Prophets, and every Ascetics' "
           "Retreat in your realm makes its city happier. It needs an Ascetics' Retreat.",
  icon='The arched rock-cut doorway of the Lomas Rishi cave carved into a grey granite hillside, a row of small '
       'elephants along its curved arch. Granite grey and warm shadow.',
  splash='A boulder-strewn granite hill in Bihar under the hot sun of the third century BC: the carved doorway of the '
         'Lomas Rishi cave, shaped like a thatched hut, with a frieze of elephants above it; inside, a long chamber '
         'whose walls shine like dark glass, where a few shaven ascetics sit in silence while one chants and the sound '
         'echoes. Mauryan masons with chisels rest at the entrance. Granite grey, ochre dust, deep shadow and gold light.')

# ------------------------------------------------------------------ Scholasticism (Medieval, cost column 46)
B(key='HZ_DISPUTATION_HALL', kind='REG', name='Disputation Hall', tech=SC, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 1), gates=[('PrereqInCityBuildings', blist(['BUILDING_LIBRARY']))],
  eff=[('CommerceChanges', commerce(0, 3, 1))],
  props=[('EDUCATION', 8)], flav=[('SCIENCE', 4), ('CULTURE', 2)],
  summary='+3 research, +1 culture, +8 education; needs a Library',
  pedia="The disputation was the scholastic method performed in public. A master put a question, arguments were "
        "raised on both sides, a student answered the objections, and the master then gave his own determination and "
        "replied to every argument against it. Disputations were arranged to settle controversial questions, and in "
        "the disputations de quodlibet a master could be asked about anything at all by anyone present. Many works of "
        "the age, among them the Disputed Questions of Thomas Aquinas, are the written record of such sessions. "
        "Students learned to dispute as part of their training, and the hall where it happened was the liveliest room "
        "of a medieval school. The habit of hearing both sides of a question before deciding it outlived the "
        "schools that taught it.",
  strategy="Public debate sharpens the minds of the city: more research, a little culture and a rise in education. "
           "It needs a Library.",
  icon='A stone lectern facing a row of wooden benches under a pointed Gothic arch, an open book on the lectern. '
       'Grey stone, dark oak and red.',
  splash=None)

B(key='HZ_FACULTY_OF_THEOLOGY', kind='REG', name='Faculty of Theology', tech=SC, adv='ADVISOR_RELIGION',
  sizes=(1, 1, 1, 1), gates=[('PrereqInCityBuildings', blist(['BUILDING_HZ_DISPUTATION_HALL']))],
  eff=[('CommerceChanges', commerce(0, 1, 2)), ('SpecialistCounts', specialists([('SPECIALIST_PRIEST', 2)]))],
  props=[('EDUCATION', 5)], flav=[('RELIGION', 4), ('SCIENCE', 2)],
  summary='+1 research, +2 culture, 2 Priest slots, +5 education; needs a Disputation Hall',
  pedia="A medieval university was divided into faculties. Every student began in the faculty of arts, where the "
        "seven liberal arts were taught, logic above all, on the way to the degree of Master of Arts. A master could "
        "then go on to one of the three higher faculties, law, medicine or theology, and theology was the most "
        "prestigious of them. It was also the rarest, because the popes wished to control theological teaching: until "
        "the middle of the fourteenth century theology could be studied only at Paris, Oxford, Cambridge and Rome. "
        "Studies in a higher faculty could take up to twelve years, and students of theology had to lecture on the "
        "Sentences of Peter Lombard before they could become masters. The faculty trained preachers, teachers and "
        "counsellors of princes, and its masters' opinions on disputed questions carried weight across Europe.",
  strategy="A faculty of theology adds priests, culture and a little research to a city that already holds "
           "disputations. It needs a Disputation Hall.",
  icon='A university seal with a dove above an open book, set on a dark blue gown. Gold, white and dark blue.',
  splash=None)

B(key='HZ_WHITE_DEER_GROTTO_ACADEMY', kind='WW', name='White Deer Grotto Academy', tech=SC, adv='ADVISOR_SCIENCE',
  sizes=(2, 0, 1, 2), gates=[('iPrereqPopulation', 6), ('PrereqInCityBuildings', blist(['BUILDING_HZ_DISPUTATION_HALL']))],
  eff=[('CommerceChanges', commerce(0, 5, 3))] + culture_doubling(1) +
      [('SpecialistCounts', specialists([('SPECIALIST_SCIENTIST', 2)]))],
  gp=('UNIT_SCIENTIST', 2), props=[('EDUCATION', 20), ('TOURISM', 3)], flav=[('SCIENCE', 5), ('CULTURE', 4)],
  nuke=True,
  summary='+5 research, +3 culture (doubles), 2 Scientist slots, +20 education, Great Scientist points; needs pop 6 '
          'and a Disputation Hall',
  pedia="On Mount Lu, in the Jiangxi province of China, the Tang scholar Li Bo (not the poet Li Bai) lived in "
        "retirement around 800 and kept a tame white deer, so that people called him the White Deer Teacher and his valley the "
        "White Deer Grotto. Under the Southern Tang a school was founded there, and after 960 it became the White "
        "Deer Grotto Academy; the Song emperor Taizong sent it books. It fell into ruin until 1179, when the scholar "
        "Zhu Xi, then prefect of Nankang, rebuilt it on the plan of the Temple of Confucius at Qufu, and in 1180 it "
        "opened again to students. Zhu Xi wrote rules for its scholars whose influence on Confucian teaching lasted "
        "for centuries, and invited other thinkers to lecture there, among them Lu Jiuyuan, who disagreed with him. "
        "The academy taught, collected and kept books and held its rites for about eight hundred years.",
  strategy="The model academy of Neo-Confucian learning brings research, lasting culture, scholars and Great "
           "Scientists, and raises education. It needs a Disputation Hall.",
  icon='A Chinese academy gate with grey tiled roofs among pines at the foot of a mountain, a small white deer in '
       'front. Grey, pine green and white.',
  splash='The White Deer Grotto Academy in 1180 at the foot of a misty peak of Mount Lu: courtyards and halls with '
         'grey tiled roofs among old pines, a clear stream crossed by a stone bridge. In the lecture hall Zhu Xi, a '
         'bearded scholar in dark robes, speaks from a low platform to rows of students in blue gowns, while a white '
         'deer drinks at the stream outside. Ink-wash greys, pine green, blue and soft gold.')

# ------------------------------------------------------------------ Toleration (Renaissance, cost column 54)
B(key='HZ_REFUGEES_QUARTER', kind='REG', name="Refugees' Quarter", tech=TO, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1), gates=[],
  eff=[('YieldChanges', yields(0, 2)), ('CommerceChanges', commerce(2)),
       ('SpecialistCounts', specialists([('SPECIALIST_MERCHANT', 1)])), ('iRevIdxLocal', -5)],
  flav=[('GOLD', 3), ('PRODUCTION', 3), ('GROWTH', 2)],
  summary='+2 production, +2 gold, 1 Merchant slot, less unrest (iRevIdxLocal -5)',
  pedia="Toleration paid. When Louis XIV revoked the Edict of Nantes in October 1685 and outlawed Protestant worship "
        "in France, Frederick William, the Great Elector of Brandenburg, answered a few days later with the Edict of "
        "Potsdam of 29 October 1685. He offered the Huguenots free settlement wherever they chose, houses and land "
        "free of debts, building materials, years without property tax, full civic equality, and their own churches "
        "and schools in French. About twenty thousand came. In their new quarters the refugees practised their trades "
        "and professions freely, and the towns that received them gained craftsmen, merchants and teachers; one "
        "refugee family founded a tobacco business that lasted for generations. What France drove out, Brandenburg "
        "gained.",
  strategy="Welcoming those driven out for their faith brings craftsmen and traders: more production and gold, a "
           "Merchant, and a calmer city.",
  icon='A cluster of narrow town houses with a small plain meeting hall, newcomers carrying bundles through the '
       'gate. Brick red, slate grey and blue.',
  splash=None)

B(key='HZ_IBADAT_KHANA', kind='WW', name='Ibadat Khana', tech=TO, adv='ADVISOR_RELIGION',
  sizes=(2, 0, 1, 2),
  gates=[('iPrereqPopulation', 8),
         ('PrereqOrBuildings', blist(['BUILDING_HZ_DISPUTATION_HALL', 'BUILDING_HZ_FACULTY_OF_THEOLOGY']))],
  eff=[('CommerceChanges', commerce(0, 0, 5))] + culture_doubling(1) +
      [('SpecialistCounts', specialists([(ENVOY, 2)])), ('iAnarchyModifier', -25)],
  gp=('UNIT_GREAT_STATESMAN', 2), props=[('TOURISM', 3)], flav=[('RELIGION', 5), ('CULTURE', 4)], nuke=True,
  summary='+5 culture (doubles), 2 Envoy slots, -25 percent anarchy, Great Statesman points; needs pop 8 and a '
          'Disputation Hall or a Faculty of Theology',
  # reviewer r8-rev-threads-3 (OVERLAPS_R8.md): the debates are story ZF E04_THURSDAY_DEBATES - one sentence here
  pedia="The Ibadat Khana was the house of worship of the Mughal emperor Akbar at his new capital of Fatehpur "
        "Sikri, where scholars of many faiths debated the questions of religion before him from 1575. Akbar had "
        "already abolished in 1564 the jizya, the poll tax on his non-Muslim subjects, and his court came to call "
        "his policy sulh-i kul, peace with all. "
        "In the late 1580s he drew on many traditions for a circle of his own, the Din-i Ilahi, which only a few "
        "nobles joined. The building itself was lost, and for centuries no one knew where it had stood, until in the "
        "early 1980s an excavation at Fatehpur Sikri found steps, platforms and a boundary wall that match a painting "
        "of Akbar's time.",
  strategy="A house where every faith may argue before the throne: lasting culture, two Envoys, Great Statesmen, and "
           "shorter anarchy whenever you change civics or religion. It needs a Disputation Hall or a Faculty of "
           "Theology.",
  icon='A square Mughal pavilion of red sandstone with a domed kiosk at each corner, set on a raised platform. Red '
       'sandstone, white and gold.',
  splash='Fatehpur Sikri in 1580, by lamplight: inside a red sandstone hall, the emperor Akbar sits on a raised seat '
         'while men of many faiths debate before him, a white-robed Jain teacher, a Brahmin with a sacred thread, a '
         'Zoroastrian priest in white, two Jesuit fathers in black cassocks holding a book, and Muslim scholars in '
         'turbans; scribes write at low desks. Carved pillars, carpets, warm lamp gold and deep red.')

# ------------------------------------------------------------------ Comparative Religion (Industrial, cost column 70)
B(key='HZ_FACULTY_OF_RELIGIOUS_STUDIES', kind='REG', name='Faculty of Religious Studies', tech=CR,
  adv='ADVISOR_CULTURE', sizes=(1, 1, 1, 1), gates=[('PrereqInCityBuildings', blist(['BUILDING_UNIVERSITY']))],
  eff=[('CommerceChanges', commerce(0, 3, 3))],
  props=[('EDUCATION', 10)], flav=[('CULTURE', 4), ('SCIENCE', 3)],
  summary='+3 research, +3 culture, +10 education; needs a University',
  pedia="The scholarly study of religions as a family of human traditions found its first homes in universities in "
        "the last quarter of the nineteenth century. In the Netherlands a law of 1876 reshaped the faculties of "
        "theology, and in 1877 Leiden created a chair of the history of religions for Cornelis Tiele, who later gave "
        "the Gifford Lectures at Edinburgh on the elements of the science of religion. France appointed Albert Reville "
        "to a new chair at the College de France in 1880, and in 1886 he became head of the new section of religious "
        "sciences at the Ecole Pratique des Hautes Etudes in Paris. Such faculties read scriptures in their own "
        "languages, compared myths, rites and laws, and trained scholars who could explain one people's faith to "
        "another without preaching it.",
  strategy="Scholars of the world's faiths add research, culture and education to a university city, and the World's "
           "Parliament of Religions asks for them. It needs a University.",
  icon='A library table with three open books in different scripts and a brass reading lamp. Dark wood, cream pages '
       'and brass.',
  splash=None)

B(key='HZ_CAPSTONE_ALTAR', kind='NW', name="World's Parliament of Religions", tech=CR, adv='ADVISOR_RELIGION',
  sizes=(1, 0, 0, 1),
  gates=[('PrereqAmountBuildings', amount([('BUILDING_HZ_ASCETICS_RETREAT', 3), ('BUILDING_HZ_DISPUTATION_HALL', 2),
                                           ('BUILDING_HZ_FACULTY_OF_RELIGIOUS_STUDIES', 1)]))],
  eff=[('CommerceChanges', commerce(0, 0, 5)), ('SpecialistCounts', specialists([(ENVOY, 2)])),
       ('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_ASCETICS_RETREAT', (0, 0, 1)),
                                               ('BUILDING_HZ_DISPUTATION_HALL', (0, 1)),
                                               ('BUILDING_HZ_FACULTY_OF_RELIGIOUS_STUDIES', (0, 1, 1))]))],
  gp=('UNIT_PROPHET', 2), props=[('TOURISM', 4)], flav=[('RELIGION', 5), ('CULTURE', 5)], nuke=False,
  capstone=True,
  summary="capstone: every Ascetics' Retreat +1 culture, every Disputation Hall +1 research, every Faculty of "
          "Religious Studies +1 research +1 culture; +5 culture, 2 Envoy slots, Great Prophet points, tradition "
          "promotion; needs 3 Ascetics' Retreats, 2 Disputation Halls, 1 Faculty of Religious Studies",
  pedia="From 11 to 27 September 1893, during the World's Columbian Exposition in Chicago, representatives of the "
        "religions of the world met in the new World's Congress Auxiliary Building, which now houses the Art "
        "Institute of Chicago. The idea came from Charles Carroll Bonney, a judge and Swedenborgian layman, and the "
        "Presbyterian minister John Henry Barrows chaired its general committee. Swami Vivekananda spoke for Hindu "
        "thought, Anagarika Dharmapala for the Buddhism of the south, Soyen Shaku came from Japan as a teacher of "
        "Zen, and Virchand Gandhi represented the Jains, beside many Christian and Jewish speakers. It was the first "
        "organised interfaith gathering and is remembered as the birth of the worldwide interfaith movement. A council "
        "founded for the centenary revived it in 1993, when over eight thousand people came to Chicago, and "
        "Parliaments have met since in Cape Town, Barcelona, Melbourne, Salt Lake City and Toronto.",
  strategy="The capstone of the Altar: every Ascetics' Retreat, Disputation Hall and Faculty of Religious Studies in "
           "your realm gives more, the hall seats two Envoys, and units trained here carry its tradition. A National "
           "Wonder that the Concord of Sol will ask for.",
  icon='A speaker\'s platform hung with flags of many nations under a great arched hall, a gavel on the rostrum. '
       'Gold, red, white and blue.',
  splash='Chicago, September 1893: the great hall of the new Art Institute building packed with thousands of '
         'listeners; on the platform, under a row of flags of many nations, sit delegates in the dress of their '
         'traditions, an Indian monk in a saffron turban and robe standing to speak, a Buddhist in white, a Japanese '
         'Zen abbot, a Jain in a white turban, Christian ministers in black and a rabbi. Gaslight, golden ornament, '
         'saffron, black and white.')

# ------------------------------------------------------------------ Cosmism (Industrial, cost column 70)
B(key='HZ_COSMIST_CIRCLE', kind='REG', name='Cosmist Circle', tech=CO, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 1), gates=[('PrereqInCityBuildings', blist(['BUILDING_LIBRARY']))],
  eff=[('CommerceChanges', commerce(0, 2, 2)), ('TechCommerceChanges', techcom([('TECH_ROCKETRY', (0, 300))]))],
  gp=('UNIT_SCIENTIST', 1), flav=[('SCIENCE', 4), ('CULTURE', 2)],
  summary='+2 research, +2 culture, +3 research more once Rocketry is known, 1 Great Scientist point; needs a Library',
  pedia="Nikolai Fyodorov, a librarian of the Rumyantsev Museum in Moscow, published nothing in his lifetime. He "
        "taught that the common task of humankind was to master the blind forces of nature, defeat death and raise "
        "the ancestors, and he guided the studies of the young Konstantin Tsiolkovsky, who spent three years reading "
        "in the library. Dostoevsky, Tolstoy and Vladimir Solovyov knew and discussed his ideas. After his death in 1903 his disciples Nikolai Peterson and Vladimir Kozhevnikov printed his writings as "
        "the Philosophy of the Common Task, in 1906 and 1913, and gave the copies away. Circles of readers kept the "
        "ideas alive, and in May 1924 a Society for Studies of Interplanetary Travel, about two hundred members with "
        "Tsiolkovsky among them, met in Moscow for lectures and public debates on flight to other worlds.",
  strategy="A circle of thinkers who dream of the heavens adds research and culture and draws Great Scientists; "
           "once Rocketry is known its members turn to engineering and add more research. It needs a Library.",
  icon='A ring of chairs around a small table with an open book and a brass telescope, a starry window behind. '
       'Dark green, brass and night blue.',
  splash=None)

B(key='HZ_TSIOLKOVSKY_HOUSE', kind='WW', name='Tsiolkovsky House', tech=CO, adv='ADVISOR_SCIENCE',
  sizes=(2, 0, 1, 2), gates=[('iPrereqPopulation', 8), ('PrereqInCityBuildings', blist(['BUILDING_HZ_COSMIST_CIRCLE']))],
  eff=[('CommerceChanges', commerce(0, 6, 3))] + culture_doubling(1) + [('iSpaceProductionModifier', 25)],
  gp=('UNIT_SCIENTIST', 2), props=[('EDUCATION', 10), ('TOURISM', 3)], flav=[('SCIENCE', 6), ('PRODUCTION', 2)],
  nuke=True,
  summary='+6 research, +3 culture (doubles), +25 percent space production in the city, Great Scientist points; '
          'needs pop 8 and a Cosmist Circle',
  pedia="Konstantin Tsiolkovsky, deaf since a childhood fever and largely self-taught, came to Kaluga in 1892 as a "
        "schoolteacher, and in 1904 he bought a small house on the bank of the Oka. A flood damaged it in 1908, and in "
        "repairing it he added an upper floor. Here the provincial teacher worked on the science of leaving the Earth. "
        "His paper of 1903 had shown how a rocket could reach space; in Kaluga he went on to propose multistage rocket "
        "trains in 1929, and wrote of space stations, airlocks and closed cycles of plants to give food and air to "
        "colonies in space. He died in Kaluga on 19 September 1935, and the house became a museum the following year. "
        "German soldiers were quartered in it in 1941, and many of its belongings were lost. Since 1967 it has been "
        "part of the State Museum of the History of Cosmonautics.",
  strategy="The workshop of the father of astronautics brings research, lasting culture and Great Scientists, and "
           "speeds the building of spacecraft in its city. It needs a Cosmist Circle.",
  icon='A small wooden house with a carved porch on a riverbank, a little model rocket on the windowsill. Weathered '
       'wood, river blue and brass.',
  splash='Kaluga around 1910: a modest two-storey wooden house on the bank of the Oka, birches turning gold. In the '
         'upstairs workroom an elderly bearded man with an ear trumpet bends over drawings of rockets, a metal model '
         'of a rocket and pages of equations around him, while through the window the river and the night sky with '
         'its first stars can be seen. Warm lamplight, weathered wood, deep blue and gold.')

# ------------------------------------------------------------------ Bioethics (Atomic, cost column 85)
B(key='HZ_RESEARCH_ETHICS_COMMITTEE', kind='REG', name='Research Ethics Committee', tech=BI, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 1),
  gates=[('PrereqOrBuildings', blist(['BUILDING_HOSPITAL', 'BUILDING_MEDICAL_CLINIC', 'BUILDING_LABORATORY',
                                      'BUILDING_BIOLOGY_LAB']))],
  eff=[('iHealth', 1), ('CommerceChanges', commerce(0, 4))],
  props=[('DISEASE', -5)], flav=[('SCIENCE', 4), ('GROWTH', 3)],
  summary='+1 health, +4 research, -5 disease; needs a Hospital, Medical Clinic, Laboratory or Biology Lab',
  pedia="An ethics committee reads a research plan before a single volunteer is enrolled. It asks whether the risks "
        "are reasonable for the knowledge to be gained, whether each subject will understand and freely accept what is "
        "proposed, and whether the burdens fall fairly. The idea came out of hard lessons. The judges of the Doctors' "
        "Trial at Nuremberg set down ten principles in August 1947, beginning with the voluntary consent of the "
        "subject; the World Medical Association adopted the Declaration of Helsinki in 1964; and in the United States "
        "the Tuskegee study of untreated syphilis, run by the Public Health Service from 1932 to 1972, led to the "
        "National Research Act of 1974 and the Belmont Report, with its principles of respect for persons, "
        "beneficence and justice. Hospitals, universities and laboratories around the world now keep such "
        "committees, under names such as institutional review boards and research ethics boards.",
  strategy="Research that patients can trust: more research and health and a little less disease in a city with a "
           "hospital or a laboratory.",
  icon='A long table with five chairs, a thick bound research protocol in the middle with a green approval stamp. '
       'White, pale wood and green.',
  splash=None)

# reviewer r8-rev-threads-3: display name = the historical founding body (DECISIONS_R8 2: the Hastings Center is a
# living organisation); Type and art id unchanged
B(key='HZ_HASTINGS_CENTER', kind='NW', name='Institute of Society, Ethics and the Life Sciences', tech=BI, adv='ADVISOR_SCIENCE',
  sizes=(1, 0, 0, 1), gates=[('PrereqInCityBuildings', blist(['BUILDING_HZ_RESEARCH_ETHICS_COMMITTEE', 'BUILDING_UNIVERSITY']))],
  eff=[('CommerceChanges', commerce(0, 8, 3)),
       ('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_RESEARCH_ETHICS_COMMITTEE', (0, 2))]))],
  gp=('UNIT_DOCTOR', 2), props=[('EDUCATION', 10)], flav=[('SCIENCE', 5), ('GROWTH', 3)], nuke=False,
  summary='+8 research, +3 culture, every Research Ethics Committee +2 research, Great Doctor points; needs a '
          'Research Ethics Committee and a University in the city',
  pedia="In 1969 two scholars founded the Institute of Society, Ethics and the Life Sciences in Hastings-on-Hudson, "
        "north of New York City. It soon took the name of its town, and later moved up the Hudson to Garrison, New "
        "York. It became the first institution devoted to the interdisciplinary study of bioethics, where physicians, "
        "scientists, lawyers and philosophers could think together about questions that new medicine had made urgent. "
        "Its early work dealt with four subjects: population, the control of behaviour, death and dying, and the "
        "ethics of human genetics. From 1970 it published the Hastings Center Report, and its studies and meetings "
        "drew scholars from many fields. It is widely regarded as one of the institutions that made bioethics an "
        "academic field.",
  strategy="The first institute of bioethics adds research and culture, trains Great Doctors and makes every Research "
           "Ethics Committee in your realm more productive. A National Wonder; it needs a Research Ethics Committee "
           "and a University.",
  icon='A white country house with a portico above a wide river valley, an open journal in front. White, river '
       'blue and autumn red.',
  splash='Autumn in the Hudson valley: a white country house above the wide grey-blue river, maple trees in red and '
         'gold. In a book-lined seminar room inside, physicians in white coats, a judge, philosophers and a young '
         'scientist with a model of a double helix sit around a long table, papers spread out, deep in discussion. '
         'Warm wood, autumn red, river blue and white.')

# ------------------------------------------------------------------ Astroethics (Stellar, cost column 125): space cities
B(key='HZ_SETTLEMENT_ETHICS_COUNCIL', kind='REG', name='Settlement Ethics Council', tech=AE, adv='ADVISOR_CULTURE',
  sizes=(1, 1, 1, 1), gates=[], space=True,
  eff=[('iHappiness', 2), ('CommercePerPopChanges', commerce4(0, 0, 50, 0)),
       ('SpecialistCounts', specialists([(ENVOY, 1)])), ('iRevIdxLocal', -10)],
  flav=[('CULTURE', 5), ('GROWTH', 3)],
  summary='+2 happy, +0.5 culture per citizen, 1 Envoy slot, less unrest (iRevIdxLocal -10); every Sol world and '
          'habitat',
  pedia="Every settled world meets questions no earlier law has answered. May a valley of ancient ice be melted for "
        "water? May a habitat light the night sky of a moon? Does a microbe found in a cave of Mars have a claim on "
        "its cave? The settlement ethics council is where such questions are heard. Elected settlers sit with "
        "scientists, physicians, philosophers and envoys from other worlds, under rules that reach back to the "
        "planetary protection resolutions of the Committee on Space Research and to the principles that Margaret Race "
        "and Richard Randolph set out for the search for life in the Solar System. Its findings are advice, not law, "
        "but a colony that ignores them soon loses the trust of its neighbours.",
  strategy="A council of settlers and envoys keeps a colony calm and happy, and its culture grows with every "
           "citizen. Build it in any city beyond the Earth.",
  icon='A ring-shaped council table in a domed chamber with a window on a red planet, small figures seated around '
       'it. Silver, rust red and deep blue.',
  splash=None)

B(key='HZ_HALL_OF_QUIET', kind='REG', name='Hall of Quiet', tech=AE, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 1), gates=[], space=True,
  eff=[('iHappinessPercentPerPopulation', 5), ('CommerceChanges', commerce(0, 0, 20)), ('iRevIdxLocal', -5)],
  flav=[('GROWTH', 4), ('CULTURE', 3)],
  summary='happiness of 5 percent of the population, +20 culture, less unrest (iRevIdxLocal -5); every Sol world and '
          'habitat',
  pedia="In 1957 Dag Hammarskjold, Secretary-General of the United Nations, reopened a small room at the headquarters "
        "in New York that he had planned in every detail: benches instead of chairs, a block of Swedish iron ore of six "
        "and a half tons, and an abstract mural by his friend Bo Beskow. It was a place where anyone "
        "could withdraw into silence, whatever their faith or creed. A habitat of many peoples keeps such a room too: "
        "a hall without images where settlers of every faith and of none can sit together without speaking. In a city "
        "sealed against the vacuum, where every corridor is crowded and every hour is scheduled, it may be the most "
        "valued space aboard.",
  strategy="A room of silence for every faith keeps a crowded space city content; its calm grows with the number of "
           "citizens. Build it in any city beyond the Earth.",
  icon='A plain round room with benches around a single block of dark stone lit by a shaft of light, a starfield '
       'window behind. Dark grey, soft gold and black.',
  splash=None)

# ---------------------------------------------------------------- re-home proposals (verdicts of tools\rehome_check.py)
REHOME = []          # none: no live building has one of the seven subjects (search in notes_CP.md)

# ---------------------------------------------------------------- great people names
GP = [
    ('UNIT_PROPHET', 'Anthony the Great', 'Egyptian hermit, died 356; withdrew into the desert about 270 (Athanasius, Life of Antony)'),
    ('UNIT_SCIENTIST', 'Peter Abelard', 'French philosopher, 1079-1142; Sic et Non (c. 1121), the scholastic method'),
    ('UNIT_SCIENTIST', 'Zhu Xi', 'Chinese philosopher, 1130-1200; Neo-Confucian synthesis, restored the White Deer Grotto Academy (1179)'),
    ('UNIT_PROPHET', 'Sebastian Castellio', 'French-Swiss humanist, 1515-1563; De haereticis (1554), against the burning of Servetus'),
    ('UNIT_SCIENTIST', 'Pierre Bayle', 'French philosopher, 1647-1706; Philosophical Commentary (1686) on toleration'),
    ('UNIT_SCIENTIST', 'Max Mueller', 'German-British philologist, 1823-1900; Introduction to the Science of Religion (1873)'),
    ('UNIT_SCIENTIST', 'Cornelis Tiele', 'Dutch scholar, 1830-1902; first professor of the history of religions at Leiden (1877)'),
    ('UNIT_PROPHET', 'Swami Vivekananda', 'Indian monk, 1863-1902; spoke for Hindu thought at the 1893 Parliament of Religions'),
    ('UNIT_GREAT_STATESMAN', 'Virchand Gandhi', 'Indian lawyer, 1864-1901; represented the Jains at the 1893 Parliament of Religions'),
    ('UNIT_PROPHET', 'Nikolai Fyodorov', 'Russian librarian and philosopher, 1829-1903; the Philosophy of the Common Task'),
    ('UNIT_DOCTOR', 'Fritz Jahr', 'German teacher and writer, 1895-1953; coined the word Bio-Ethik (1927)'),
    ('UNIT_SCIENTIST', 'Van Rensselaer Potter', 'American scientist, 1911-2001; used the word bioethics for the biosphere and humankind (1970)'),
]

HINTS = [
    "The World's Parliament of Religions, the Altar's capstone, needs Ascetics' Retreats, Disputation Halls and a "
    "Faculty of Religious Studies; the Ascetics' Retreat never goes out of date, so build a few early.",
    "The Ibadat Khana shortens every anarchy, whether you change civics or religion, and seats two Envoys; the Hall "
    "of Quiet and the Settlement Ethics Council keep crowded space cities calm.",
]


# ====================================================================================== EMIT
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


def building_xml(e):
    t = 'BUILDING_' + e['key']
    L = [('Type', t)]
    if e['kind'] == 'WW':
        L.append(('iMaxGlobalInstances', 1))
    elif e['kind'] == 'NW':
        L.append(('iMaxPlayerInstances', 1))
    # guide 4.3 / C2C_CIV4BuildingsSchema.xml 1024: FreePromoTypes immediately before MapCategoryTypes
    if e.get('capstone') and USE_TRADITION:
        L.append(('FreePromoTypes', ('raw', [('FreePromoType', [('PromotionType', TRADITION)])])))
    L.append(('MapCategoryTypes', [('MapCategoryType', c) for c in (SOL_WIDE if e['space'] else EARTH)]))
    L += [('Description', 'TXT_KEY_' + t), ('Civilopedia', 'TXT_KEY_' + t + '_PEDIA'),
          ('Strategy', 'TXT_KEY_' + t + '_STRATEGY'), ('Advisor', e['adv']), ('ArtDefineTag', 'ART_DEF_' + t)]
    if e['kind'] != 'REG':
        L.append(('MovieDefineTag', 'ART_DEF_MOVIE_' + e['key']))
    L += [('fVisibilityPriority', 1), ('PrereqTech', e['tech'])]
    L += e['gates']
    s = e['sizes']
    L += [('iCost', cost(e['tech'], e['kind'])), ('iCostSizeModifier', s[0]), ('iCostCountModifier', s[1]),
          ('iCostMaterialsModifier', s[2]), ('iCostComplexityModifier', s[3]),
          ('iHurryCostModifier', 10000 if e['space'] else 100)]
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
        L.append(('iConquestProb', 66 if e['space'] else 75))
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
    return sorted(PLAN_CP, key=lambda x: float(PLAN_CP[x]['x_new']))


def text_entries():
    out = []
    for t in tech_order():
        adv, fl, effx, qs, pedia, quote, strat, icon = TECHS[t]
        base = 'TXT_KEY_' + t
        out += [(base, PLAN_CP[t]['name']), (base + '_PEDIA', pedia), (base + '_QUOTE', quote), (base + '_STRATEGY', strat)]
    for e in SPEC:
        t = 'TXT_KEY_BUILDING_' + e['key']
        out += [(t, e['name']), (t + '_PEDIA', e['pedia']), (t + '_STRATEGY', e['strategy'])]
    return out


def main():
    missing = [t for t in PLAN_CP if t not in TECHS] + [t for t in TECHS if t not in PLAN_CP]
    if missing:
        sys.exit('techs not matching the plan: %s' % missing)
    n = dict((k, sum(1 for e in SPEC if e['kind'] == k)) for k in ('REG', 'WW', 'NW'))
    xml = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch CP (round 8 "Crescendo", thread "the Altar"): religion and philosophy as ideas '
           'and institutions - %d ordinary buildings, %d World Wonders, %d National Wonders -->' % (n['REG'], n['WW'], n['NW']),
           '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">',
           '\t<BuildingInfos>']
    for e in SPEC:
        xml += building_xml(e)
    xml += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    write(os.path.join(CP, 'Modules', 'Horizons', 'Horizons_CP_CIV4BuildingInfos.xml'), '\n'.join(xml))

    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, v in text_entries():
        txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % esc(v), '\t</TEXT>']
    txt += ['</Civ4GameText>', '']
    write(os.path.join(CP, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_CP_CIV4GameText.xml'), '\n'.join(txt))

    rows = ['type\tadvisor\tflavors\teffects\tquote_source']
    for t in tech_order():
        adv, fl, effx, qs = TECHS[t][:4]
        rows.append('\t'.join((t, adv, fl, effx, qs)))
    write(os.path.join(CP, 'techs_CP.tsv'), '\n'.join(rows) + '\n')

    art = ['id\tkind\tsubject\tbrief']
    for t in tech_order():
        art.append('\t'.join(('hz_tech_' + t[len('TECH_HZ_'):].lower(), 'icon', PLAN_CP[t]['name'] + ' (technology)',
                              TECHS[t][7] + ' One bold object that reads at 48 pixels; no text.')))
    for e in SPEC:
        i = 'hz_' + e['key'][len('HZ_'):].lower()
        art.append('\t'.join((i, 'icon', e['name'], e['icon'] + ' Button icon: one bold silhouette, readable at 64 px; no text.')))
        if e['kind'] != 'REG':
            label = 'World Wonder' if e['kind'] == 'WW' else 'National Wonder'
            art.append('\t'.join((i, 'splash', e['name'], e['splash'] + ' %s splash; no readable text.' % label)))
    write(os.path.join(CP, 'art_CP.tsv'), '\n'.join(art) + '\n')

    rh = ['type\tkind\told_tech\tnew_tech\twhy'] + ['\t'.join(r) for r in REHOME]
    write(os.path.join(CP, 'rehome_CP.tsv'), '\n'.join(rh) + '\n')
    gp = ['unit\tname\tnote'] + ['\t'.join(r) for r in GP]
    write(os.path.join(CP, 'gp_names_CP.tsv'), '\n'.join(gp) + '\n')
    write(os.path.join(CP, 'hints_CP.json'), json.dumps(HINTS, indent=2) + '\n')

    print('written: %d buildings (%s), %d text entries, %d art rows, %d re-homes, %d great-people names, %d hints'
          % (len(SPEC), ', '.join('%s %d' % kv for kv in sorted(n.items())), len(text_entries()), len(art) - 1,
             len(REHOME), len(GP), len(HINTS)))
    for t in tech_order():
        print('  TECH %-30s pedia %3d words, quote %3d chars' % (t, len(TECHS[t][4].split()), len(TECHS[t][5])))
    for e in SPEC:
        print('  %-3s %-34s %-28s %6d  pedia %3d  %s' % (e['kind'], e['key'], e['tech'], cost(e['tech'], e['kind']),
                                                         len(e['pedia'].split()), e['summary']))


if __name__ == '__main__':
    main()
