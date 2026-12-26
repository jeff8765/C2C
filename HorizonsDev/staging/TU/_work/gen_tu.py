# -*- coding: ascii -*-
"""Generator for Horizons batch TU, round 7 "Tapestry": the thread "the Lamp" (learning and its institutions).

    python gen_tu.py

ONE table (TECHS, SPEC, REHOME, GP, HINTS) holds every name, number and text; this script writes from it:
  ..\\techs_TU.tsv, ..\\art_TU.tsv, ..\\rehome_TU.tsv, ..\\gp_names_TU.tsv, ..\\hints_TU.json,
  ..\\Modules\\Horizons\\Horizons_TU_CIV4BuildingInfos.xml,
  ..\\XML\\GameText\\Modules\\Horizons\\Horizons_TU_CIV4GameText.xml (technology texts included).
Edit here, then re-run; never hand-edit the generated files.  Costs come from the mod's cost table at the
technology's cost_col (TECH_PLAN_R7.tsv), never typed in.
"""
import csv
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TU = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(TU))
B = 'TU'

# ------------------------------------------------------------------ cost table and plan
COST_BASE = {}
for line in io.open(os.path.join(HZ, 'survey', 'house_cost_rule.txt'), encoding='utf-8'):
    p = line.rstrip('\n').split('\t')
    if p and p[0].isdigit() and len(p) >= 6:
        COST_BASE[int(p[0])] = int(p[-4])


def read_tsv(path):
    with io.open(path, encoding='utf-8') as f:
        rows = list(csv.reader(f, delimiter='\t', quoting=csv.QUOTE_NONE))
    head = rows[0]
    return [dict(zip(head, r)) for r in rows[1:] if r]


PLAN = dict((r['type'], r) for r in read_tsv(os.path.join(HZ, 'content', 'r7', 'TECH_PLAN_R7.tsv')) if r['thread'] == B)
MULT = {'B': 1, 'NW': 2, 'WW': 6}


def cost(tech, kind):
    return COST_BASE[int(PLAN[tech]['cost_col'])] * MULT[kind]


EARTH = ['MAPCATEGORY_EARTH']

# ------------------------------------------------------------------ XML value helpers (QF pattern)


def trim(vals):
    vals = list(vals)
    while vals and vals[-1] == 0:
        vals.pop()
    return vals


def commerce(g=0, r=0, c=0, e=0):            # gold, research, culture, espionage
    return ('list', 'iCommerce', trim([g, r, c, e]))


def yields(f=0, p=0, c=0):                   # food, production, commerce
    return ('list', 'iYield', trim([f, p, c]))


def blist(items):
    return ('raw', [('BuildingType', b) for b in items])


def bonus_or(items):                          # PrereqBonuses: OR list, a continuous requirement
    return ('raw', [('Bonus', b) for b in items])


def gbec(pairs):                              # GlobalBuildingExtraCommerces: every such building of the owner
    return ('raw', [('BuildingExtraCommerce', [('BuildingType', b), ('CommerceChanges', commerce(*c))]) for b, c in pairs])


def amount(pairs):                            # PrereqAmountBuildings (scales with map size)
    return ('raw', [('PrereqBuilding', [('BuildingType', b), ('iNumBuildingNeeded', n)]) for b, n in pairs])


def slots(pairs):
    return ('raw', [('SpecialistCount', [('SpecialistType', 'SPECIALIST_' + s), ('iSpecialistCount', n)]) for s, n in pairs])


def free_spec(pairs):
    return ('raw', [('FreeSpecialistCount', [('SpecialistType', 'SPECIALIST_' + s), ('iFreeSpecialistCount', n)]) for s, n in pairs])


def flavors(pairs):
    return ('raw', [('Flavor', [('FlavorType', 'FLAVOR_' + f), ('iFlavor', n)]) for f, n in pairs])


def props(pairs):
    return ('raw', [('PropertySource', [('PropertySourceType', 'PROPERTYSOURCE_CONSTANT'), ('PropertyType', 'PROPERTY_' + p),
                                        ('iAmountPerTurn', a)]) for p, a in pairs])


def culture(n, g=0, r=0):                     # wonder commerce; its culture doubles after 1000 years, as core Earth wonders do
    return [('CommerceChanges', commerce(g, r, n)), ('CommerceChangeDoubleTimes', commerce(0, 0, 1000))]


# ====================================================================================== TECHNOLOGIES
# type suffix -> advisor, flavours, effect, quote_source, (pedia, quote, strategy), art (subject, brief)
TECHS = []


def T(**k):
    TECHS.append(k)


T(key='SCRIBAL_SCHOOLS', adv='ADVISOR_SCIENCE', flav='FLAVOR_SCIENCE:5;FLAVOR_CULTURE:2', eff='bGoodyTech:1',
  qsrc='Sumerian proverb, Old Babylonian school collections, about 1800-1700 BC; ETCSL proverb collection 2, line 2.40 '
       '(t.6.1.02, Oxford translation)',
  pedia="Writing was too hard to pick up by watching. In Sumer, by the third millennium BC, boys were sent to the "
        "edubba, the tablet house, where a master and his assistants taught them to shape clay, press the wedges of "
        "cuneiform and copy, year after year, long lists of signs, words, proverbs and model contracts. At Ebla in Syria, "
        "in the twenty-fourth century BC, scribes kept word lists setting Sumerian beside their own language, the oldest "
        "bilingual dictionaries known. In Egypt the scribe's palette opened the way to office, and teachers warned their "
        "pupils that every other trade was misery. Such schools grew up beside temples and palaces, because those were "
        "the institutions that needed records, letters and accounts. What the pupils copied they also preserved: much of "
        "the Sumerian literature we can read survives on their exercise tablets. Trained scribes made the administration "
        "of the early monarchies possible, and they drew up the first treaties between kings.",
  quote='"A scribe whose hand can follow dictation is indeed a scribe!" - Sumerian proverb',
  strat="Opens the Tablet Archive, whose records make a city cheaper to run, and the Edubba of Nippur, which "
        "makes every school of scribes in your empire more learned.",
  art=('a clay tablet and a reed stylus', "A small rectangular clay tablet, pillow-shaped, its face covered with neat rows "
       "of wedge-shaped cuneiform marks, with a cut reed stylus lying diagonally across one corner. Warm terracotta and "
       "ochre clay, a pale straw-coloured stylus, on a deep blue ground."))

T(key='ACADEMIES', adv='ADVISOR_SCIENCE', flav='FLAVOR_SCIENCE:6;FLAVOR_CULTURE:3', eff='bGoodyTech:1',
  qsrc='Aristotle, Metaphysics, book I, 980a21 (4th century BC), translated by W. D. Ross (1908)',
  pedia="In the fourth century BC a new kind of school appeared in Athens. Around 387 BC Plato began to teach in the "
        "Academy, a grove and gymnasium outside the city walls named after the hero Akademos; in 335 BC Aristotle "
        "opened his own school in the Lyceum, another gymnasium, where his pupils collected the constitutions of cities "
        "and descriptions of plants and animals. Isocrates trained orators for a fee, and around 300 BC Zeno taught in "
        "the Painted Stoa of the agora, so that his followers were called Stoics. Far to the east, the rulers of Qi "
        "gathered scholars of every school near the Ji gate of their capital, Linzi, and paid them to debate government "
        "and nature. These schools outlived their founders; Plato's Academy lasted, in one form or another, for "
        "centuries. They were places where knowledge was argued over for its own sake, they gave later ages the very "
        "words academy and lyceum, and philosophy as a discipline grew out of them.",
  quote='"All men by nature desire to know." - Aristotle, Metaphysics',
  strat="Opens the Stoa, where philosophers teach in the open, and the Jixia Academy, a court of paid scholars that "
        "breeds great scientists; it leads on to Philosophy.",
  art=('a scroll with an olive branch', "A rolled papyrus scroll, half open, lying across a small olive branch, set inside the "
       "outline of a simple Greek column capital. Cream scroll, olive green leaves and white marble on a dark terracotta "
       "red ground."))

T(key='MONASTICISM', adv='ADVISOR_RELIGION', flav='FLAVOR_SCIENCE:4;FLAVOR_RELIGION:4;FLAVOR_CULTURE:2', eff='',
  qsrc='Rule of Saint Benedict, chapter 48, sixth century (about 530-560); common English rendering of '
       '"Otiositas inimica est animae"',
  pedia="Communities of monks and nuns living under a common rule appear in several religions. Buddhist monks "
        "settled in viharas from very early times, and the great monastery of Nalanda in north-eastern India taught "
        "students from all over Asia between the fifth and the twelfth centuries. In Egypt Pachomius founded the first "
        "Christian communal monasteries around 320, and in the sixth century Benedict of Nursia wrote the rule followed "
        "at Monte Cassino and later across western Europe, which set aside hours of each day for reading. Cassiodorus "
        "made the copying of books a monastic labour at his Vivarium in southern Italy. Monasteries kept libraries and "
        "scriptoria, ran schools for novices and for the sons of their neighbours, and copied the texts of earlier ages "
        "through centuries when few others could. Their singers shaped the music of the church; in Buddhist East Asia "
        "they carved the first printing blocks for scriptures; and the cathedral and monastery schools were the ground "
        "from which the medieval universities grew.",
  quote='"Idleness is the enemy of the soul." - Rule of Saint Benedict',
  strat="Opens the Monastery School, a steady source of education, and Nalanda Mahavihara, the great monastic "
        "university; it leads on to Polyphony and Woodblock Printing.",
  art=('an open book under a lamp', "A heavy open manuscript book with a red initial letter on its left page, and a small "
       "bronze oil lamp with a single flame standing behind it. Parchment cream, deep red and bronze gold on a dark "
       "stone-grey ground."))

T(key='REFORMATION', adv='ADVISOR_CULTURE', flav='FLAVOR_SCIENCE:4;FLAVOR_CULTURE:4;FLAVOR_RELIGION:3', eff='',
  qsrc='Martin Luther, To the Councilmen of All Cities in Germany That They Establish and Maintain Christian Schools '
       '(1524), Luther\'s Works vol. 45, p. 356 (trans. A. T. W. Steinhaeuser, rev. W. I. Brandt)',
  pedia="In 1517 Martin Luther, a monk and professor at the young University of Wittenberg, published ninety-five "
        "theses against the sale of indulgences. Printers carried the quarrel across Europe in pamphlets within weeks, "
        "and the Reformation that followed split the western church. Its lasting effect on learning came from one "
        "demand: that every believer should read the scriptures in his own language. Luther's German New Testament "
        "appeared in 1522, and in 1524 he urged the councillors of the German cities to found and maintain schools for "
        "boys and girls. Philipp Melanchthon reorganised schools and universities across Protestant Germany, the "
        "First Book of Discipline of 1560 asked for a school in every Scottish parish, and the Swedish church law of 1686 "
        "had pastors examine every household in reading. The Catholic Reformation answered with seminaries and the "
        "colleges of the Jesuits. Where both sides competed for readers, literacy rose, and the habit of questioning "
        "authority fed the critical thought of the following century.",
  quote='"A city\'s best and greatest welfare, safety, and strength consist rather in its having many able, learned, '
        'wise, honorable, and well-educated citizens." - Martin Luther',
  strat="Opens the Parish School, which brings reading to every town, and leads on to Critical Thought.",
  art=('a printed pamphlet nailed to a door', "A single printed sheet with dense black lines of text, pinned to a "
       "dark oak door plank by one large iron nail, a hammer resting beneath it. Off-white paper, black type, brown wood "
       "and iron grey on a muted gold ground."))

T(key='SCIENTIFIC_SOCIETIES', adv='ADVISOR_SCIENCE', flav='FLAVOR_SCIENCE:7;FLAVOR_GROWTH:2', eff='',
  qsrc='Francis Bacon, New Atlantis (published by William Rawley with Sylva Sylvarum, 1626; title page 1627), the '
       'Father of Salomon\'s House',
  pedia="The new natural philosophy of the seventeenth century was too large for one person and too new for the "
        "universities, so its followers organised themselves. The Accademia dei Lincei, the academy of the lynx-eyed, "
        "was founded in Rome in 1603 by the young Federico Cesi and counted Galileo among its members. In London a group "
        "meeting at Gresham College formed the Royal Society in 1660, chartered by Charles II two years later, with the "
        "motto nullius in verba: take nobody's word for it. Colbert founded the Paris Academie des Sciences in 1666 and "
        "the crown paid its members. The societies did something new: they repeated experiments before witnesses, "
        "corresponded across borders and printed what they found. In 1665 the Journal des scavans in Paris and the "
        "Philosophical Transactions in London became the first scientific journals. The scientific paper, peer review "
        "and the international community of researchers all grew from these meetings, which put the scientific method "
        "into practice and prepared the way for microbiology and modern physics.",
  quote='"The end of our foundation is the knowledge of causes, and secret motions of things; and the enlarging of the '
        'bounds of human empire, to the effecting of all things possible." - Francis Bacon, New Atlantis',
  strat="Opens the Philosophical Society, where scientists meet to share their work, and brings the Royal Society if it "
        "is moved here; it leads on to Microbiology and Physics.",
  art=('an air pump', "A seventeenth-century air pump: a clear glass bell jar on a brass plate, with a tall brass "
       "cylinder and crank beside it. Clear glass with white highlights, polished brass and dark walnut on a deep "
       "green ground."))

T(key='ENCYCLOPEDISM', adv='ADVISOR_SCIENCE', flav='FLAVOR_SCIENCE:6;FLAVOR_CULTURE:4', eff='',
  qsrc='Denis Diderot, article "Encyclopedie", Encyclopedie vol. 5 (1755); French: "Il faut tout examiner, tout remuer '
       'sans exception et sans menagement"; common English rendering',
  pedia="An encyclopedia tries to put the whole circle of knowledge between covers, in an order a reader can search. "
        "Compilations are old - Pliny's Natural History, Isidore's Etymologies, the Chinese leishu - but the eighteenth "
        "century made them public enterprises. Ephraim Chambers published his alphabetical Cyclopaedia in London in "
        "1728. A French translation of it grew, in the hands of Denis Diderot and Jean le Rond d'Alembert, into the "
        "Encyclopedie, published from 1751 to 1772 in seventeen volumes of text and eleven of plates, with some seventy "
        "thousand articles by well over a hundred contributors. It described the trades and machines of ordinary "
        "workshops as carefully as philosophy, and its cross-references quietly undercut church and crown; it was "
        "banned in 1759 and finished in secret. In China the Qianlong emperor had the Siku Quanshu, the Complete Library "
        "of the Four Treasuries, compiled and copied by hand from 1773, while his censors destroyed books he disliked. "
        "Reference works made knowledge something any reader could look up, and the encyclopedists' trust in reason "
        "fed the movements for representative government.",
  quote='"All things must be examined, debated, investigated without exception and without regard for anyone\'s '
        'feelings." - Denis Diderot, Encyclopedie',
  strat="Opens the Subscription Library and the Institut de France, the crown of this thread, which strengthens every "
        "school and society of learning you own; it leads on to Representative Democracy.",
  art=('a tree of knowledge on a book', "A thick leather-bound folio volume standing upright, with a small stylised tree "
       "with three main branches stamped in gold on its cover. Dark brown leather, bright gold tooling, on a deep "
       "royal blue ground."))

T(key='RESEARCH_UNIVERSITIES', adv='ADVISOR_SCIENCE', flav='FLAVOR_SCIENCE:8;FLAVOR_PRODUCTION:2', eff='',
  qsrc='Wilhelm von Humboldt, On the Internal and External Organization of the Higher Scientific Institutions in Berlin '
       '(1809/1810), trans. Thomas Dunlap, German History in Documents and Images (opening "Moreover," and closing '
       'clause omitted)',
  pedia="For most of their history universities taught what was already known. The change came in Prussia. After the "
        "defeat by Napoleon, Wilhelm von Humboldt, for a short time head of Prussian education, planned a new university "
        "in Berlin, opened in 1810, in which professors were expected to do research and to teach it, students learned "
        "by joining in, and the state paid without prescribing. Seminars, where advanced students worked on sources "
        "under a professor, spread from philology to every subject. At Giessen from 1824 Justus von Liebig built a "
        "teaching laboratory in which students moved from set exercises to original chemical research; more than seven "
        "hundred studied with him there, and his methods were copied in London, at Harvard and in Leipzig. The German "
        "model of the doctorate, the seminar and the institute was taken up in the United States, beginning with Johns "
        "Hopkins University in 1876, and in Japan and elsewhere. Organised research in the universities underlay the "
        "rise of organic chemistry and of electrical science in the decades that followed.",
  quote='"It is a peculiarity of the higher scientific institutions that they always treat science as a problem that '
        'has still not been fully resolved and therefore remain constantly engaged in research." - Wilhelm von Humboldt',
  strat="Opens the Teaching Laboratory and the Research Seminar, which turn a university town into a research centre, "
        "and Humboldt University; it leads on to Organic Chemistry and the Voltaic Pile.",
  art=('a glass flask on an open book', "A round-bottomed glass flask with a little blue liquid, standing on an open "
       "book with ruled pages. Clear glass, bright blue, cream pages, on a deep crimson ground."))

T(key='PEDAGOGY', adv='ADVISOR_GROWTH', flav='FLAVOR_SCIENCE:5;FLAVOR_GROWTH:4;FLAVOR_CULTURE:2', eff='',
  qsrc='Friedrich Froebel, his motto "Kommt, lasst uns unsern Kindern leben!"; English as in the epigraph of E. P. '
       'Peabody, Education in the Home, the Kindergarten, and the Primary School (1887)',
  pedia="Pedagogy is the study of teaching itself: how children learn, and how a teacher should help them. In the "
        "seventeenth century Johann Amos Comenius argued for schooling all children, in their own language and with "
        "pictures. Rousseau's Emile of 1762 treated childhood as a stage of life with needs of its own. In Switzerland "
        "Johann Heinrich Pestalozzi taught poor and orphaned children through observation and handling things before "
        "words, and his institute at Yverdon drew visitors from all over Europe. Friedrich Froebel, who had taught with "
        "him, opened an institution for small children at Bad Blankenburg in Thuringia in 1837 and in 1840 named it the "
        "Kindergarten, built around play, songs and simple playthings. Training schools for teachers, from the ecole "
        "normale of revolutionary France to the first state normal school of Massachusetts in 1839, made teaching a "
        "profession. The reformers prepared the ground for compulsory schooling, and Maria Montessori carried their "
        "ideas into the twentieth century.",
  quote='"Come, let us live with our children." - Friedrich Froebel',
  strat="Opens the Kindergarten and the Normal School, which trains the teachers that every school needs; it leads on "
        "to Compulsory Education.",
  art=('a set of wooden play blocks', "Three simple wooden toys stacked together - a ball, a cube and a cylinder - "
       "like Froebel's play gifts. Warm natural wood, a bright red ball, on a soft spring-green ground."))

T(key='BIG_SCIENCE', adv='ADVISOR_SCIENCE', flav='FLAVOR_SCIENCE:8;FLAVOR_PRODUCTION:3;FLAVOR_MILITARY:2', eff='',
  qsrc='Vannevar Bush, Science, the Endless Frontier, report to the President (July 1945)',
  pedia="Big Science is research done on an industrial scale: large teams, huge machines and budgets that only "
        "governments can pay. Its pattern was set in 1931, when Ernest Lawrence founded the Radiation Laboratory at "
        "Berkeley to build ever larger cyclotrons, with physicists, chemists, engineers and physicians working "
        "together. The Second World War made the pattern national. The Manhattan Project employed over a hundred "
        "thousand people at Los Alamos, Oak Ridge, Hanford and elsewhere, and in 1945 Vannevar Bush's report Science, "
        "the Endless Frontier argued for permanent public funding of research. National laboratories, the National "
        "Science Foundation of 1950 and, in Europe, CERN, founded near Geneva in 1954 by twelve countries, followed. "
        "In 1961 Alvin Weinberg, director of the Oak Ridge National Laboratory, gave the trend its name and warned of "
        "its dangers to science itself. The great accelerators, research reactors, space probes and telescopes of the "
        "following decades, and the nuclear power built on wartime research, all came out of it.",
  quote='"Basic research is the pacemaker of technological progress." - Vannevar Bush, Science, the Endless Frontier',
  strat="Opens the Science Park, where laboratories and firms gather around a university, and the Berkeley Radiation "
        "Laboratory; it leads on to Nuclear Power.",
  art=('a cyclotron', "A round flat cyclotron chamber seen from above, its two D-shaped halves glowing, with a bright "
       "spiral path of a particle beam curling outward from the centre. Steel grey, electric violet and white on a "
       "near-black ground."))

T(key='OPEN_KNOWLEDGE', adv='ADVISOR_SCIENCE', flav='FLAVOR_SCIENCE:7;FLAVOR_CULTURE:3;FLAVOR_GOLD:2', eff='',
  qsrc='Thomas Jefferson, letter to Isaac McPherson, 13 August 1813 (Founders Online; Writings, 1905 edition)',
  pedia="Open knowledge is the idea that information, and the tools to use it, should be free for anyone to read, "
        "reuse and improve. It has old roots in the scientific journal and the public library, but computer networks "
        "gave it new force. Project Gutenberg began putting public-domain books online in 1971. In 1983 the GNU project "
        "set out to write an operating system whose source code anyone could study and share, and the free software "
        "and open-source movements grew from it. In 1991 physicists began sharing their preprints openly on the arXiv "
        "server, and in 1996 the laboratories of the Human Genome Project agreed in Bermuda to publish their sequence "
        "data within a day of producing it. The Budapest Open Access Initiative of 2002 called for all peer-reviewed "
        "research to be free to read, and a free encyclopedia written by volunteers, launched in 2001, grew larger "
        "than any before it. Open knowledge carries the online communities of the internet into digitization, shared "
        "genome databases and machine learning.",
  quote='"He who receives an idea from me, receives instruction himself without lessening mine; as he who lights his '
        'taper at mine, receives light without darkening me." - Thomas Jefferson',
  strat="Opens the Preprint Server, where new research is free to read the day it is written, and the Open Encyclopedia; it leads on to "
        "Digitization, the Genomic Encyclopedia and Machine Learning.",
  art=('a candle lighting another', "Two white candles leaning towards each other, the flame of one lighting the wick "
       "of the other, both burning equally bright. Ivory wax and warm golden flames on a deep night-blue ground."))

# ====================================================================================== BUILDINGS
SPEC = []


def W(**k):
    SPEC.append(k)


SS, AC, MO, RE, SC, EN = ('TECH_HZ_SCRIBAL_SCHOOLS', 'TECH_HZ_ACADEMIES', 'TECH_HZ_MONASTICISM', 'TECH_HZ_REFORMATION',
                          'TECH_HZ_SCIENTIFIC_SOCIETIES', 'TECH_HZ_ENCYCLOPEDISM')
RU, PE, BS, OK = 'TECH_HZ_RESEARCH_UNIVERSITIES', 'TECH_HZ_PEDAGOGY', 'TECH_HZ_BIG_SCIENCE', 'TECH_HZ_OPEN_KNOWLEDGE'

# ---------------------------------------------------------------- ordinary buildings (kind B)
W(key='HZ_TABLET_ARCHIVE', kind='B', name='Tablet Archive', tech=SS, adv='ADVISOR_ECONOMY', sizes=(1, 0, 1, 1),
  obsolete='TECH_EDUCATION',
  gates=[('PrereqBonuses', bonus_or(['BONUS_TABLETS', 'BONUS_SCROLLS']))],
  eff=[('iMaintenanceModifier', -5), ('CommerceChanges', commerce(1, 2, 1))],
  gp=None, props=[('EDUCATION', 4)], flav=[('GOLD', 3), ('SCIENCE', 3)],
  pedia="Every early state that learned to write soon had more tablets than anyone could remember. At Ebla in Syria, "
        "archaeologists working in 1974 and 1975 found the archive of a palace destroyed in the twenty-fourth century "
        "BC: thousands of clay tablets and fragments that had stood on wooden shelves, arranged by kind, until the "
        "shelves burned and the tablets fell where they lay. They held accounts of textiles and metals, letters, a "
        "treaty with another city, and lists of Sumerian words with their Eblaite equivalents, made for training "
        "scribes. Archives like it at Mari, Hattusa and Amarna let rulers check what had been promised, paid and owed, "
        "and let young scribes copy from earlier masters. The archive was the working memory of a city, and wherever "
        "one stood, government became cheaper and more consistent.",
  strat="Records keep the city's officials honest and quick: its upkeep falls a little, and the archive adds a "
        "little gold, research and culture. It needs clay tablets or scrolls.",
  art=("Rows of wooden shelves stacked with small brown clay tablets, seen face-on, one tablet sliding out.",
       "Brown clay and dark wood, warm lamp light."))

W(key='HZ_STOA', kind='B', name='Stoa', tech=AC, adv='ADVISOR_SCIENCE', sizes=(2, 0, 1, 1),
  obsolete='TECH_COMPULSORY_EDUCATION',
  gates=[],
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(0, 2, 2))],
  gp=('UNIT_SCIENTIST', 1), props=[('EDUCATION', 6)], flav=[('SCIENCE', 4), ('CULTURE', 3)],
  pedia="A stoa was a long colonnade open on one side, a roofed walk where Greeks met out of the sun and the rain. The "
        "Painted Stoa on the north side of the Athenian agora, hung in the fifth century BC with paintings of famous "
        "battles, was a favourite meeting place, and around 300 BC Zeno of Citium began to teach philosophy there to "
        "whoever came by; his followers were named Stoics after the building. Philosophers of every school taught in "
        "such public places - Socrates in the agora itself, Aristotle walking in the Lyceum - and a lesson was as much "
        "a conversation as a lecture. Every Greek city of any size had its stoas. King Attalos II of Pergamon gave "
        "Athens a two-storey stoa in the second century BC; rebuilt in the 1950s, it houses the museum of the agora "
        "today. A stoa is a school without walls.",
  strat="A shaded public hall where anyone may listen: the city becomes a little happier and more learned, and its "
        "philosophers now and then become great scientists.",
  art=("A long Greek colonnade of white columns with a tiled roof, a robed philosopher talking to two listeners in its "
       "shade.", "White marble, terracotta roof, bright Mediterranean light."))

W(key='HZ_MONASTERY_SCHOOL', kind='B', name='Monastery School', tech=MO, adv='ADVISOR_SCIENCE', sizes=(2, 0, 1, 1),
  obsolete='TECH_COMPULSORY_EDUCATION',
  gates=[('PrereqBonuses', bonus_or(['BONUS_SCROLLS', 'BONUS_TABLETS', 'BONUS_PAPER', 'BONUS_BOOKS']))],
  eff=[('CommerceChanges', commerce(0, 3, 1)), ('SpecialistCounts', slots([('SCIENTIST', 1)]))],
  gp=None, props=[('EDUCATION', 10)], flav=[('SCIENCE', 5), ('CULTURE', 2)],
  pedia="From the sixth century onward, monasteries were in many lands among the few places where reading and writing "
        "were taught at all. A child given to a western monastery as an oblate learned Latin, chant and the reckoning "
        "of the church calendar, and many houses also taught the sons of their neighbours in an outer school. Irish "
        "monks carried their learning to Britain and the continent, and Alcuin of York, called to the court of "
        "Charlemagne, helped make monastery and cathedral schools a policy of the empire. In the Buddhist world the "
        "pattern was much the same: in Tibet, Burma and Thailand the monastery was the village school, and in Thailand "
        "it remained so until the state schools of the late nineteenth century. Monastery schools copied and taught "
        "the books they kept, and trained the clerks, physicians and officials of their age.",
  strat="A school behind quiet walls: a steady source of education and research, with room for a scholar. It needs "
        "something to read and write on - tablets, scrolls, paper or books.",
  art=("A small stone cloister arcade around a green garth, a robed teacher reading from a book to three seated "
       "children.", "Grey stone, green grass, warm brown robes, soft daylight."))

W(key='HZ_PARISH_SCHOOL', kind='B', name='Parish School', tech=RE, adv='ADVISOR_SCIENCE', sizes=(1, 0, 1, 1),
  gates=[('Bonus', 'BONUS_BOOKS')],
  eff=[('ReplacementBuildings', blist(['BUILDING_ELEMENTARY_SCHOOL'])), ('CommerceChanges', commerce(0, 2, 1))],
  gp=None, props=[('EDUCATION', 15)], flav=[('SCIENCE', 5), ('GROWTH', 2)],
  pedia="The Reformation asked ordinary people to read the scriptures for themselves, and that required schools near "
        "home. The church orders that Johannes Bugenhagen drew up for German cities and duchies from the 1520s "
        "provided for town schools; the Scottish reformers' First Book of Discipline of 1560 asked for a schoolmaster "
        "in every parish, and an Act of the Scottish Parliament of 1696 required each parish to keep a school and pay "
        "its teacher. In Sweden the church law of 1686 made the clergy responsible for teaching reading, and the "
        "household examinations that followed brought most Swedes to read long before most could write. The Catholic "
        "Reformation founded catechism schools of its own. A parish school was often one room, one teacher and a few "
        "books, but it reached children who had never seen a school, and it was the ancestor of the elementary school.",
  strat="Cheap literacy for every town: a strong source of education that needs printed books. An Elementary School "
        "takes its place once you build one.",
  art=("A one-room village schoolhouse of whitewashed stone with a small bell turret, children with books at the "
       "door.", "White walls, dark slate roof, green churchyard, plain northern light."))

W(key='HZ_PHILOSOPHICAL_SOCIETY', kind='B', name='Philosophical Society', tech=SC, adv='ADVISOR_SCIENCE',
  sizes=(1, 0, 1, 2),
  gates=[('PrereqInCityBuildings', blist(['BUILDING_LIBRARY']))],
  eff=[('CommerceChanges', commerce(0, 4, 1)), ('SpecialistCounts', slots([('SCIENTIST', 1)]))],
  gp=('UNIT_SCIENTIST', 1), props=[('EDUCATION', 10)], flav=[('SCIENCE', 7)],
  pedia="After the Royal Society, scientific societies multiplied in the provincial towns of Europe and America, "
        "founded not by kings but by doctors, manufacturers, clergymen and curious gentlemen. Benjamin Franklin proposed "
        "the American Philosophical Society in Philadelphia in 1743. The Lunar Society of Birmingham, which met at the "
        "full moon so that its members could ride home by its light, brought together Matthew Boulton, James Watt, "
        "Erasmus Darwin, Josiah Wedgwood and Joseph Priestley from the 1760s. The Literary and Philosophical Society of "
        "Manchester, founded in 1781, heard John Dalton read his papers on colour blindness and on atomic weights. "
        "Such societies kept libraries and instruments, held lectures and printed their members' work, and linked the "
        "workshop to the laboratory.",
  strat="Local scientists meet, argue and publish: research, a place for a scientist and great-scientist points. It "
        "needs a Library in the city, and it never goes out of date.",
  art=("A candle-lit meeting room with a long table, gentlemen in eighteenth-century coats around a brass air pump and "
       "a globe.", "Warm candle gold, dark wood panelling, brass highlights."))

W(key='HZ_SUBSCRIPTION_LIBRARY', kind='B', name='Subscription Library', tech=EN, adv='ADVISOR_CULTURE',
  sizes=(1, 0, 1, 1),
  gates=[('Bonus', 'BONUS_BOOKS'), ('PrereqInCityBuildings', blist(['BUILDING_LIBRARY']))],
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(0, 3, 2))],
  gp=None, props=[('EDUCATION', 8)], flav=[('SCIENCE', 4), ('CULTURE', 4)],
  pedia="Books were dear in the eighteenth century, and readers learned to share them. In 1731 Benjamin Franklin and "
        "the members of his discussion club in Philadelphia founded the Library Company, each paying a subscription to "
        "buy books that all could borrow; Franklin later called it the mother of all the North American subscription "
        "libraries. In Scotland the lead miners of Leadhills founded a library of their own in 1741. Commercial "
        "circulating libraries rented out novels and travel books by the volume in English market towns, and in the "
        "German lands reading societies subscribed to journals and kept reading rooms where members met to discuss "
        "them. Through such libraries the encyclopedias, journals and pamphlets of the Enlightenment reached readers "
        "who could never have bought them.",
  strat="Readers pool their money for books: the city gains research and culture and is a little happier. It needs "
        "books and a Library.",
  art=("A Georgian reading room with tall bookcases, a reader in a tricorn hat taking a volume down from a shelf.",
       "Polished mahogany, red leather spines, tall window light."))

W(key='HZ_TEACHING_LABORATORY', kind='B', name='Teaching Laboratory', tech=RU, adv='ADVISOR_SCIENCE',
  sizes=(2, 0, 2, 2),
  gates=[('Bonus', 'BONUS_GLASSWARE'), ('PrereqBonuses', bonus_or(['BONUS_CHEMICALS'])),
         ('PrereqInCityBuildings', blist(['BUILDING_UNIVERSITY']))],
  eff=[('CommerceChanges', commerce(0, 6)), ('SpecialistCounts', slots([('SCIENTIST', 1)]))],
  gp=('UNIT_SCIENTIST', 1), props=[('EDUCATION', 15)], flav=[('SCIENCE', 7), ('PRODUCTION', 1)],
  pedia="Before the nineteenth century a student learned chemistry from lectures and, with luck, by assisting a "
        "professor. Justus von Liebig changed that at the small university of Giessen, where he became professor in "
        "1824. In a laboratory first housed in the guardroom of a disused barracks he took his students through a "
        "graded course of analyses and preparations and then set them to original research of their own, whose "
        "results he published. Students came from all over Europe and America; more than seven hundred had studied "
        "with him by the time he left for Munich in 1852. The Royal College of Chemistry in London, the Lawrence "
        "Scientific School at Harvard and Kolbe's laboratory at Leipzig were modelled on his. A teaching laboratory "
        "turns students into researchers by having them do research.",
  strat="Students learn by experiment: research, education, a place for a scientist and great-scientist points. It "
        "needs a University, glassware and chemicals.",
  art=("A long laboratory bench crowded with glass flasks, retorts and a small furnace, students in aprons at work.",
       "Clear glass, copper and brick, a blue flame, bright skylight."))

W(key='HZ_RESEARCH_SEMINAR', kind='B', name='Research Seminar', tech=RU, adv='ADVISOR_SCIENCE', sizes=(1, 0, 1, 2),
  gates=[('PrereqInCityBuildings', blist(['BUILDING_UNIVERSITY']))],
  eff=[('CommerceChanges', commerce(0, 2)), ('CommerceModifiers', commerce(0, 1))],
  gp=None, props=[('EDUCATION', 10)], flav=[('SCIENCE', 6)],
  pedia="The seminar began as a training class for teachers of classical languages - one was founded at Gottingen "
        "in 1737 - and became the working unit of the nineteenth-century German university. A professor met a small "
        "group of advanced students around a table, set each a problem in the sources and criticised their papers in "
        "front of the others; Leopold von Ranke's historical exercises at Berlin from the 1830s trained a generation of "
        "historians in the critical use of archives. Seminars were given rooms and libraries of their own, then budgets "
        "and assistants, and grew into the university institutes. American students who had sat in German seminars "
        "brought them home, above all to Johns Hopkins after 1876. The seminar made research something that could be "
        "taught.",
  strat="A table of advanced students around a professor adds research and raises the city's research by a small "
        "share. It needs a University.",
  art=("A professor and five students around a green-baize table piled with old manuscripts and open books.",
       "Dark green, cream paper, gaslight yellow, book-lined walls."))

W(key='HZ_KINDERGARTEN', kind='B', name='Kindergarten', tech=PE, adv='ADVISOR_GROWTH', sizes=(1, 0, 1, 1),
  gates=[],
  eff=[('iHappiness', 1), ('iHealth', 1), ('CommerceChanges', commerce(0, 1, 2))],
  gp=None, props=[('EDUCATION', 12)], flav=[('GROWTH', 5), ('SCIENCE', 2)],
  pedia="In 1837 Friedrich Froebel, who had taught with Pestalozzi, opened an institution for small children at Bad "
        "Blankenburg in Thuringia, and in 1840 he gave it a new name: the Kindergarten, a garden in which children grow "
        "like plants under a gardener's care. Its day was built around play, songs, movement games and a series of "
        "simple playthings he called gifts - soft balls, wooden blocks, tiles and sticks - with which children "
        "discovered shape, number and order. Froebel also trained young women as kindergarten teachers, opening a new "
        "profession to them. Prussia banned kindergartens in 1851, suspecting them of radicalism, but his followers "
        "carried them abroad; the first in America was opened by Margarethe Schurz at Watertown, Wisconsin, in 1856. "
        "Today almost every country sends its youngest children to one.",
  strat="Play before school: the city's families are happier and healthier, and its children start to learn early.",
  art=("A bright garden room with small children building towers of wooden blocks around a low table, a teacher "
       "kneeling with them.", "Natural wood, red and yellow toys, spring green garden through the windows."))

W(key='HZ_NORMAL_SCHOOL', kind='B', name='Normal School', tech=PE, adv='ADVISOR_SCIENCE', sizes=(1, 0, 1, 2),
  gates=[('PrereqOrBuildings', blist(['BUILDING_HZ_PARISH_SCHOOL', 'BUILDING_ELEMENTARY_SCHOOL']))],
  eff=[('CommerceChanges', commerce(0, 3)), ('SpecialistCounts', slots([('SCIENTIST', 1)]))],
  gp=None, props=[('EDUCATION', 20)], flav=[('SCIENCE', 6), ('GROWTH', 2)],
  pedia="A normal school trains teachers, and takes its name from the French ecole normale, a school that sets the "
        "norm. Revolutionary France decreed one for Paris in 1794; it opened early the next year and closed within "
        "months, but it was revived under Napoleon and became the Ecole normale superieure. Prussia, reforming its "
        "schools after its defeat in 1806, founded teachers' seminaries on Pestalozzi's lines. In Massachusetts the "
        "reformers around Horace Mann, secretary of the new state Board of Education, opened the first public normal "
        "school in America at Lexington in 1839, with three students on its first day. By the end of the century "
        "normal schools in many countries were turning out the teachers that compulsory schooling required, and many "
        "of their students were young women.",
  strat="Teachers who have been taught to teach: a large source of education and a place for a scholar. It needs a "
        "Parish School or an Elementary School in the city.",
  art=("A plain two-storey brick school building with a cupola, young women with books and slates climbing its steps.",
       "Red brick, white trim, autumn leaves, clear New England light."))

W(key='HZ_SCIENCE_PARK', kind='B', name='Science Park', tech=BS, adv='ADVISOR_SCIENCE', sizes=(2, 0, 2, 2),
  gates=[('bPrereqPower', 1), ('PrereqInCityBuildings', blist(['BUILDING_UNIVERSITY']))],
  eff=[('CommerceChanges', commerce(4, 8)), ('SpecialistCounts', slots([('SCIENTIST', 1), ('ENGINEER', 1)]))],
  gp=None, props=[('EDUCATION', 10)], flav=[('SCIENCE', 6), ('GOLD', 3)],
  pedia="After the Second World War the line between university and industry blurred. In 1951 Stanford University, "
        "short of money and long on land, began leasing part of its campus to electronics firms, encouraged by its "
        "engineering dean Frederick Terman; the Stanford Industrial Park filled with laboratories whose engineers took "
        "courses at the university and whose founders had often studied there. Cambridge in England followed with its "
        "science park in 1970, and Japan built Tsukuba, a whole new city of national research institutes, from the "
        "1960s on. A science park gathers laboratories, workshops and young firms near a university or a national "
        "laboratory, so that ideas and people move quickly from one to the other. Such parks turned the expensive "
        "research of the age of Big Science into products, firms and jobs.",
  strat="Laboratories and young firms beside the university: research and gold, and places for a scientist and an "
        "engineer. It needs a University and power.",
  art=("Low modern glass-and-concrete laboratory buildings among lawns and trees, a university tower in the "
       "background.", "Pale concrete, blue glass, green lawns, sunny California light."))

W(key='HZ_PREPRINT_SERVER', kind='B', name='Preprint Server', tech=OK, adv='ADVISOR_SCIENCE', sizes=(1, 0, 1, 2),
  gates=[('bPrereqPower', 1), ('Bonus', 'BONUS_COMPUTERS')],
  eff=[('YieldChanges', yields(0, 3)), ('CommerceChanges', commerce(0, 6))],
  gp=('UNIT_SCIENTIST', 1), props=[('EDUCATION', 10)], flav=[('SCIENCE', 5), ('PRODUCTION', 4)],
  pedia="A preprint is a scientific paper shared before a journal has reviewed and printed it. Physicists had long "
        "mailed typed or printed copies of new papers to colleagues, because journals took many months to publish "
        "them. In August 1991 a physicist at the Los Alamos National Laboratory set up an automatic server that "
        "collected preprints in theoretical high-energy physics and sent them out by electronic mail; a web interface "
        "followed in 1993. Within a few years most of physics, then mathematics and computer science, posted new work "
        "there first. The archive took the name arXiv in 1998 and moved to Cornell University in 2001, and biologists "
        "and physicians opened servers of their own in the 2010s. A preprint server makes a result public, free to "
        "anyone, on the day it is written, so that others can check, cite and build on it at once.",
  strat="A free archive of new research papers: production, research and great-scientist points. It needs "
        "computers and power.",
  art=("A rack of servers with a sheaf of loose printed pages fanned out in front of it and an open padlock beside "
       "them.", "Dark grey steel, green status lights, white paper, a brass padlock."))

# ---------------------------------------------------------------- World Wonders (kind WW) and the capstone (NW)
W(key='HZ_EDUBBA_OF_NIPPUR', kind='WW', name='Edubba of Nippur', tech=SS, adv='ADVISOR_SCIENCE',
  sizes=(2, 0, 1, 1), obsolete='TECH_EDUCATION',
  gates=[('iPrereqPopulation', 3), ('Bonus', 'BONUS_TABLETS')],
  eff=culture(2) + [('GlobalBuildingExtraCommerces', gbec([('BUILDING_SCHOOL_OF_SCRIBES', (0, 1, 1)),
                                                           ('BUILDING_HZ_TABLET_ARCHIVE', (0, 1))]))],
  gp=('UNIT_SCIENTIST', 2), props=[('EDUCATION', 10), ('TOURISM', 2)], flav=[('SCIENCE', 6), ('CULTURE', 3)],
  nuke=True,
  pedia="In the early 1950s an expedition of the University of Chicago and the University of Pennsylvania dug a "
        "small private house, now called House F, in a residential quarter of Nippur, the religious capital of Sumer. "
        "Under its floors and in its walls lay some fourteen hundred tablets and fragments, reused as building material. "
        "Documents of the household date its use as a school to the eighteenth century BC, just after the reign of "
        "Hammurabi. About half the tablets were the work of beginners: signs and syllables pressed again and again, "
        "lists of words and names, multiplication tables and proverbs. The rest were copies of Sumerian literature, "
        "among them hymns to kings and the school stories themselves, in which pupils are caned for talking and a "
        "father wins the teacher's favour with gifts. Much of "
        "the Sumerian literature we can read was written down by pupils in an edubba, a tablet house, like this one.",
  strat="Every School of Scribes and every Tablet Archive in your empire becomes more learned, and the house trains "
        "great scientists. The city needs clay tablets; the effect ends with Education.",
  art=("A small mud-brick house cut away to show a teacher and three pupils sitting on brick benches, pressing styluses "
       "into clay tablets.",
       "Old Babylonian Nippur at golden afternoon: a small flat-roofed mud-brick house in a narrow street, its front "
       "wall cut away to show a courtyard room with low brick benches where three boys bend over wet clay tablets, "
       "copying signs, while a bearded teacher in a fringed wrap checks one tablet and holds a cane. Clay bins of "
       "water and discarded tablets lie in a corner; beyond the roofs rises the stepped temple tower of Enlil.",
       "Sun-baked brown and ochre, deep shadows, a hot clear sky."))

W(key='HZ_JIXIA_ACADEMY', kind='WW', name='Jixia Academy', tech=AC, adv='ADVISOR_SCIENCE', sizes=(2, 0, 1, 2),
  obsolete='TECH_JOURNALISM',
  gates=[('iPrereqPopulation', 5), ('PrereqOrBuildings', blist(['BUILDING_LIBRARY', 'BUILDING_HZ_STOA']))],
  eff=culture(3, 0, 6) + [('FreeSpecialistCounts', free_spec([('SCIENTIST', 1)])),
                    ('iGreatPeopleRateModifier', 15)],
  gp=('UNIT_SCIENTIST', 2), props=[('EDUCATION', 15), ('TOURISM', 3)], flav=[('SCIENCE', 7), ('CULTURE', 2)],
  nuke=True,
  pedia="Linzi, capital of the state of Qi, was one of the great cities of the Warring States. Near its Ji gate the "
        "rulers of Qi kept an academy where scholars of many schools - Confucians, Daoists, the cosmologist Zou Yan and "
        "many others - lived in fine houses at the state's expense and held the rank of high officers. In the words of "
        "the historian Sima Qian, they did not govern but debated. The academy flourished under King Xuan, who came to "
        "the throne around 319 BC, and later writers put the number of its scholars at more than a thousand. Mencius "
        "came to Qi in those years; Xunzi studied there as a young man and later served three times as its libationer, "
        "its senior scholar. The academy declined after Linzi was sacked in 284 BC. Much of the philosophy of the "
        "Hundred Schools was argued out in its halls.",
  strat="Scholars paid to argue: research, a free scientist and faster great people in this city. It needs a Library or "
        "a Stoa; it fades with Journalism.",
  art=("A Chinese hall with sweeping tiled roofs beside a city gate, scholars in robes debating on its terrace.",
       "Linzi, capital of Qi, in the fourth century BC: beside a massive rammed-earth city gate stand wide timber halls "
       "with sweeping grey-tiled roofs and red pillars. On a raised terrace two groups of robed scholars with tall caps "
       "debate face to face, one gesturing with a bamboo-slip book, while others listen on mats and a royal envoy in "
       "black and red watches from the steps. Ink brushes and bundles of bamboo slips lie on low tables.",
       "Vermilion, black lacquer, grey tile and pale bamboo; calm late-summer light."))

W(key='HZ_NALANDA_MAHAVIHARA', kind='WW', name='Nalanda Mahavihara', tech=MO, adv='ADVISOR_SCIENCE',
  sizes=(3, 0, 1, 2),
  gates=[('iPrereqPopulation', 6), ('PrereqInCityBuildings', blist(['BUILDING_HZ_MONASTERY_SCHOOL']))],
  eff=culture(4, 0, 8) + [('FreeSpecialistCounts', free_spec([('SCIENTIST', 2)])),
                    ('iTradeRoutes', 1)],
  gp=('UNIT_SCIENTIST', 2), props=[('EDUCATION', 25), ('TOURISM', 5)], flav=[('SCIENCE', 7), ('CULTURE', 3)],
  nuke=True,
  pedia="Nalanda, in what is now Bihar in north-eastern India, was the greatest of the Buddhist monastic universities. "
        "Its first monastery was founded in the fifth century under the Gupta king Kumaragupta I, and later kings and "
        "donors, one of them a king of Srivijaya in Sumatra, added monasteries, temples and libraries in long rows of "
        "red brick. The Chinese pilgrim Xuanzang studied there in the seventh century and described thousands of monks, "
        "a hard examination at the gate and debates from morning to night; his countryman Yijing recorded its daily "
        "discipline a few decades later. Grammar, logic, medicine and philosophy were taught alongside doctrine, and "
        "students came from China, Korea, Tibet and South-East Asia. Nalanda was sacked around 1200 and slowly "
        "abandoned. Its excavated ruins became a World Heritage Site in 2016.",
  strat="A monastic university for all of Asia: much research, two free scientists, education and an extra trade "
        "route as scholars come from abroad. It needs a Monastery School in the city.",
  art=("Long rows of red-brick monastery buildings and a tall stepped brick temple, monks walking between them.",
       "Nalanda in the seventh century: long parallel rows of red-brick monastery quadrangles, several storeys high, "
       "with cells around courtyards, and a great stepped brick temple with stucco Buddha niches rising beyond. Monks in "
       "saffron and maroon robes carry palm-leaf manuscripts between the buildings; in one courtyard two monks debate "
       "before a crowd of students, and a travel-worn pilgrim with a pack frame of scrolls arrives at the gate.",
       "Brick red, saffron, maroon and lush green; warm hazy Indian light."))

W(key='HZ_INSTITUT_DE_FRANCE', kind='NW', name='Institut de France', tech=EN, adv='ADVISOR_SCIENCE',
  sizes=(2, 0, 1, 2),
  gates=[('PrereqInCityBuildings', blist(['BUILDING_HZ_PHILOSOPHICAL_SOCIETY'])),
         ('PrereqAmountBuildings', amount([('BUILDING_HZ_PHILOSOPHICAL_SOCIETY', 3),
                                           ('BUILDING_HZ_SUBSCRIPTION_LIBRARY', 2)]))],
  eff=[('CommerceChanges', commerce(0, 4, 3)),
       ('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_PHILOSOPHICAL_SOCIETY', (0, 1)),
                                              ('BUILDING_HZ_SUBSCRIPTION_LIBRARY', (0, 1, 1)),
                                              ('BUILDING_HZ_PARISH_SCHOOL', (0, 1)),
                                              ('BUILDING_HZ_TEACHING_LABORATORY', (0, 1)),
                                              ('BUILDING_HZ_RESEARCH_SEMINAR', (0, 1)),
                                              ('BUILDING_HZ_NORMAL_SCHOOL', (0, 1))]))],
  gp=('UNIT_SCIENTIST', 2), props=[('EDUCATION', 15), ('TOURISM', 2)], flav=[('SCIENCE', 7), ('CULTURE', 3)],
  nuke=True,
  pedia="On 25 October 1795 the French National Convention, which two years earlier had abolished the royal academies, "
        "created in their place a single National Institute of Sciences and Arts, to gather the best minds of the "
        "republic and to advance learning by research, publication and prizes. Napoleon, proud to be one of its "
        "members, reorganised it, and in 1816 the old academies returned as its parts: the Academie francaise, the "
        "Academie des inscriptions et belles-lettres, the Academie des sciences and the Academie des beaux-arts, joined "
        "in 1832 by the Academie des sciences morales et politiques. Since 1805 they have met beneath the dome of the "
        "former College des Quatre-Nations on the left bank of the Seine, facing the Louvre. The Institut awards prizes "
        "and administers foundations, museums and libraries, and it remains the model of an academy of academies.",
  strat="The crown of learning: every Philosophical Society, Subscription Library, Parish School, Teaching Laboratory, "
        "Research Seminar and Normal School you own gains research. It needs several Philosophical Societies and "
        "Subscription Libraries in your empire.",
  art=("A domed classical building with a curved colonnaded front on a river bank.",
       "Paris on a clear morning: the golden-ribbed dome and curved colonnaded wings of the Institut de France on the "
       "left bank of the Seine, seen across the river from the footbridge facing the Louvre. Academicians in dark green "
       "coats embroidered with olive leaves, with bicorne hats and dress swords, climb the steps under the dome; "
       "booksellers' boxes line the quay below.",
       "Pale limestone, gilded dome ribs, deep green coats, silver-blue river."))

W(key='HZ_HUMBOLDT_UNIVERSITY', kind='WW', name='Humboldt University', tech=RU, adv='ADVISOR_SCIENCE',
  sizes=(3, 0, 2, 2),
  gates=[('iPrereqPopulation', 8), ('PrereqInCityBuildings', blist(['BUILDING_UNIVERSITY', 'BUILDING_HZ_RESEARCH_SEMINAR']))],
  eff=culture(3, 0, 10) + [
                    ('GlobalBuildingExtraCommerces', gbec([('BUILDING_UNIVERSITY', (0, 2))]))],
  gp=('UNIT_SCIENTIST', 2), props=[('EDUCATION', 25), ('TOURISM', 3)], flav=[('SCIENCE', 8), ('CULTURE', 2)],
  nuke=True,
  pedia="The University of Berlin opened in 1810 in the former palace of Prince Henry on Unter den Linden, at a time "
        "when Prussia had been beaten by Napoleon and had lost its old university at Halle. Wilhelm von Humboldt, who "
        "planned it during his short time as head of Prussian education, wanted a university where teachers and "
        "students served science together, which treated knowledge as never finished, and which was free of the "
        "state's direction even though the state paid for it. The philosopher Fichte became its first elected rector "
        "and Hegel taught there; in the nineteenth century its seminars and laboratories trained scholars from "
        "everywhere, and its chemists, physicists and physicians won many of the early Nobel Prizes. Its research "
        "model was copied across Europe, America and Japan. After the Second World War it lay in East Berlin, and in "
        "1949 it took the name of Wilhelm and his brother Alexander.",
  strat="The research university: every University in your empire gains research, and this city becomes a great "
        "centre of science. It needs a University and a Research Seminar.",
  art=("A long neoclassical palace front with a courtyard, two seated marble statues before its gate.",
       "Berlin in the nineteenth century: the long, pale neoclassical front of the university on Unter den Linden, its "
       "wings framing a forecourt where two seated marble statues of the Humboldt brothers face the avenue. Professors "
       "in frock coats and students with caps and portfolios stream in and out; a carriage passes under the lime "
       "trees.",
       "Cream stucco, grey slate, green lime trees, cool northern daylight."))

W(key='HZ_BERKELEY_RADIATION_LABORATORY', kind='WW', name='Berkeley Radiation Laboratory', tech=BS,
  adv='ADVISOR_SCIENCE', sizes=(3, 0, 2, 3),
  gates=[('iPrereqPopulation', 10), ('bPrereqPower', 1), ('PrereqInCityBuildings', blist(['BUILDING_HZ_SCIENCE_PARK']))],
  eff=[('CommerceModifiers', commerce(0, 20)), ('SpecialistCounts', slots([('SCIENTIST', 2), ('ENGINEER', 2)]))],
  gp=('UNIT_SCIENTIST', 3), props=[('EDUCATION', 20), ('TOURISM', 2)], flav=[('SCIENCE', 8), ('PRODUCTION', 2)],
  nuke=False,
  pedia="In August 1931 Ernest Lawrence, a young physics professor at the University of California, took over an old "
        "wooden building on the Berkeley campus to house his new particle accelerator, the cyclotron, and called it the "
        "Radiation Laboratory. Each machine was bigger than the last - the first fitted in two hands, and by 1939 one "
        "had a magnet sixty inches across - and building and running them needed physicists, chemists, engineers, "
        "physicians and machinists working as one team, paid by foundations, industry and the state. The laboratory "
        "made new isotopes for medicine, found the first elements beyond uranium and, during the war, worked on "
        "separating uranium for the Manhattan Project. Lawrence received the Nobel Prize in 1939. Historians date "
        "Big Science from his laboratory, which lives on as the Lawrence Berkeley National Laboratory.",
  strat="Team science on a grand scale: this city's research rises by a fifth, with places for scientists and "
        "engineers and many great-scientist points. It needs a Science Park and power.",
  art=("A huge round cyclotron magnet in a hall, physicists in shirtsleeves standing on its frame.",
       "Berkeley in the late 1930s: inside a tall laboratory hall a giant round cyclotron magnet, its steel yoke taller "
       "than the men around it, glows faintly violet at the beam port. A team of physicists, engineers and machinists "
       "in shirtsleeves and white coats crowd around it with clipboards and wrenches; through the high windows the "
       "campus hills and the bay are visible.",
       "Steel grey, copper coils, violet glow, warm California sunlight."))

W(key='HZ_OPEN_ENCYCLOPEDIA', kind='WW', name='The Open Encyclopedia', tech=OK, adv='ADVISOR_SCIENCE',
  sizes=(2, 0, 1, 3),
  gates=[('bPrereqPower', 1), ('PrereqInCityBuildings', blist(['BUILDING_HZ_PREPRINT_SERVER']))],
  eff=[('CommerceChanges', commerce(0, 15, 5)), ('GlobalBuildingExtraCommerces', gbec([('BUILDING_LIBRARY', (0, 2, 1))]))],
  gp=('UNIT_SCIENTIST', 3), props=[('EDUCATION', 30)], flav=[('SCIENCE', 8), ('CULTURE', 3)],
  nuke=False,
  pedia="In January 2001 an online encyclopedia was opened that anyone could edit, using wiki software that let a "
        "reader change a page in a web browser. Its articles had to be written from a neutral point of view and to "
        "cite published sources, and its text was released under a free licence so that anyone could copy and reuse "
        "it. Within a few years it was the largest encyclopedia ever made, and today it has editions in more than three "
        "hundred languages, written and checked by volunteers and kept running by donations to a non-profit "
        "foundation. Its talk pages record the arguments over every disputed fact, and editors and automatic programs "
        "watch it for vandalism around the clock. It fulfilled an old dream of the encyclopedists, the whole circle of "
        "knowledge open to all, in a form they could never have imagined.",
  strat="Knowledge free to all: every Library in your empire gains research and culture, and this city trains many "
        "great scientists. It needs a Preprint Server and power.",
  art=("A large open book whose pages break up into a glowing network of linked points.",
       "A vast reading room at night, half library and half data centre: long tables where people of every age and "
       "nation work at laptops, and above them a great translucent globe made of thousands of small open pages joined "
       "by lines of light, each page in a different script. Volunteers on ladders add new pages to the globe while "
       "others correct them.",
       "Deep blue night, warm white page light, soft gold reading lamps."))

# ====================================================================================== RE-HOME PROPOSALS
REHOME = [
    ('BUILDING_PLATOS_ACADEMY', 'building', 'TECH_MATHEMATICS', AC,
     'Plato\'s Academy is the original academy, the namesake of the technology. rehome_check.py: VERDICT: SAFE-LATER '
     '(nothing stranded); move 33 -> 36.5.'),
    ('BUILDING_LYCEUM', 'building', 'TECH_PHILOSOPHY', AC,
     'Aristotle\'s Lyceum is the second of the Athenian academies named in the plan note. rehome_check.py: VERDICT: '
     'SAFE-EARLIER; move 37 -> 36.5.'),
    ('BUILDING_HZ_ROYAL_SOCIETY', 'building', 'TECH_CRITICAL_THOUGHT', SC,
     'The Royal Society (1660) is the defining scientific society. rehome_check.py: VERDICT: SAFE-LATER (nothing '
     'stranded); move 54 -> 55.5.'),
    ('BUILDING_HZ_ENCYCLOPEDIE', 'building', 'TECH_ENLIGHTENMENT', EN,
     'The Encyclopedie is the work that names Encyclopedism. rehome_check.py: VERDICT: SAFE-LATER (nothing stranded); '
     'move 56 -> 57.'),
    ('BUILDING_CERN_ACCELERATOR', 'building', 'TECH_LASER', BS,
     'CERN (1954) is the European emblem of Big Science. rehome_check.py: VERDICT: SAFE-EARLIER; move 81 -> 75 (it '
     'still waits for its Accelerator in the city, column 81).'),
    ('BUILDING_INTERNET_ARCHIVE', 'building', 'TECH_FLASH_MEMORY', OK,
     'The Internet Archive (1996) is a free digital library, open knowledge itself. rehome_check.py: VERDICT: SAFE-SAME; '
     'move 90 -> 90.5.'),
]

# ====================================================================================== GREAT PEOPLE NAMES
GP = [
    ('UNIT_SCIENTIST', 'Xunzi', 'Chinese philosopher, about 310-235 BC; three times libationer (senior scholar) of the Jixia Academy'),
    ('UNIT_SCIENTIST', 'Cassiodorus', 'Roman statesman and scholar, about 485-585; founded the monastery of Vivarium for copying books'),
    ('UNIT_SCIENTIST', 'Alcuin of York', 'English scholar, about 735-804; head of the palace school of Charlemagne'),
    ('UNIT_SCIENTIST', 'Xuanzang', 'Chinese monk and pilgrim, 602-664; studied at Nalanda, translated the texts he brought home'),
    ('UNIT_SCIENTIST', 'Federico Cesi', 'Italian naturalist, 1585-1630; founded the Accademia dei Lincei in 1603'),
    ('UNIT_SCIENTIST', 'Henry Oldenburg', 'German-born secretary of the Royal Society, about 1619-1677; founded the Philosophical Transactions in 1665'),
    ('UNIT_SCIENTIST', 'Ephraim Chambers', 'English encyclopedist, about 1680-1740; his Cyclopaedia of 1728 inspired the Encyclopedie'),
    ('UNIT_SCIENTIST', 'Isocrates', 'Athenian teacher of rhetoric, 436-338 BC; opened one of the first fee-paying schools of higher learning, about 392 BC'),
    ('UNIT_SCIENTIST', 'Johann Amos Comenius', 'Czech educator, 1592-1670; argued for schooling all children; Orbis Pictus (1658)'),
    ('UNIT_SCIENTIST', 'Friedrich Froebel', 'German educator, 1782-1852; founded and named the kindergarten'),
    ('UNIT_GREAT_STATESMAN', 'Wilhelm von Humboldt', 'Prussian scholar and statesman, 1767-1835; planned the University of Berlin'),
    ('UNIT_GREAT_STATESMAN', 'Horace Mann', 'American education reformer, 1796-1859; secretary of the Massachusetts Board of Education, champion of normal schools'),
]

HINTS = [
    "The Institut de France, the crown of the Lamp thread, adds research to every Philosophical Society, Subscription "
    "Library, Parish School, Teaching Laboratory, Research Seminar and Normal School you own, so build those widely "
    "before Encyclopedism.",
    "A Parish School gives a lot of education for its price but makes way for the Elementary School; a Normal School "
    "accepts either of them, so you never lose the right to train teachers.",
]

# ====================================================================================== EMIT
FORBIDDEN_CH = '%<>&\t\n[]'


def bad_text(s):
    return any(ord(ch) > 126 for ch in s) or any(ch in s for ch in FORBIDDEN_CH)


def emit_value(out, ind, tag, v):
    t = '\t' * ind
    if isinstance(v, tuple) and v[0] == 'list':
        out.append('%s<%s>' % (t, tag))
        for x in v[2]:
            out.append('%s\t<%s>%s</%s>' % (t, v[1], x, v[1]))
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
    wonder = e['kind'] in ('WW', 'NW')
    L = [('Type', t)]
    if e['kind'] == 'WW':
        L.append(('iMaxGlobalInstances', 1))
    elif e['kind'] == 'NW':
        L.append(('iMaxPlayerInstances', 1))
    L.append(('MapCategoryTypes', [('MapCategoryType', c) for c in EARTH]))
    L += [('Description', 'TXT_KEY_' + t), ('Civilopedia', 'TXT_KEY_' + t + '_PEDIA'), ('Strategy', 'TXT_KEY_' + t + '_STRATEGY'),
          ('Advisor', e['adv']), ('ArtDefineTag', 'ART_DEF_' + t)]
    if wonder:
        L.append(('MovieDefineTag', 'ART_DEF_MOVIE_' + e['key']))
    L += [('fVisibilityPriority', 1), ('PrereqTech', e['tech'])]
    L += e['gates']
    if e.get('obsolete'):
        L.append(('ObsoleteTech', e['obsolete']))
    s = e['sizes']
    L += [('iCost', cost(e['tech'], e['kind'])), ('iCostSizeModifier', s[0]), ('iCostCountModifier', s[1]),
          ('iCostMaterialsModifier', s[2]), ('iCostComplexityModifier', s[3]), ('iHurryCostModifier', 100)]
    L += e['eff']
    if e['gp']:
        L += [('GreatPeopleUnitType', e['gp'][0]), ('iGreatPeopleRateChange', e['gp'][1])]
    L.append(('iAsset', 10 if wonder else 3))
    L.append(('Flavors', flavors(e['flav'])))
    if e['kind'] == 'WW':
        L.append(('iConquestProb', 100))
    elif e['kind'] == 'NW':
        L.append(('bNeverCapture', 1))
    else:
        L.append(('iConquestProb', 50))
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


def write(path, text):
    d = os.path.dirname(path)
    if not os.path.isdir(d):
        os.makedirs(d)
    with io.open(path, 'w', encoding='ascii', newline='\n') as f:
        f.write(text)


def main():
    problems = []
    plan_names = dict((t, r['name']) for t, r in PLAN.items())
    if sorted('TECH_HZ_' + x['key'] for x in TECHS) != sorted(PLAN):
        problems.append('TECHS do not match the plan rows of thread TU')
    for x in TECHS:
        for lab in ('pedia', 'quote', 'strat', 'qsrc'):
            if bad_text(x[lab].replace('[', '').replace(']', '') if lab == 'qsrc' else x[lab]):
                problems.append('tech %s %s: bad character' % (x['key'], lab))
        if not 120 <= words(x['pedia']) <= 200:
            problems.append('tech %s pedia %d words' % (x['key'], words(x['pedia'])))
        if len(x['quote']) > 220:
            problems.append('tech %s quote %d chars' % (x['key'], len(x['quote'])))
    seen = set()
    for e in SPEC:
        if e['key'] in seen:
            problems.append('duplicate ' + e['key'])
        seen.add(e['key'])
        for lab in ('name', 'pedia', 'strat'):
            if bad_text(e[lab]):
                problems.append('%s %s: bad character' % (e['key'], lab))
        if not 90 <= words(e['pedia']) <= 160:
            problems.append('%s pedia %d words' % (e['key'], words(e['pedia'])))
        if re.search(r'\d', e['strat']):
            problems.append('%s strategy has a digit' % e['key'])
    for x in TECHS:
        if re.search(r'\d', x['strat']):
            problems.append('tech %s strategy has a digit' % x['key'])
    print('technologies %d, buildings %d (B %d, WW %d, NW %d)' % (
        len(TECHS), len(SPEC), sum(e['kind'] == 'B' for e in SPEC), sum(e['kind'] == 'WW' for e in SPEC),
        sum(e['kind'] == 'NW' for e in SPEC)))
    for e in SPEC:
        print('  %-2s %-34s %-32s col %-3s %6d  pedia %3d w' % (e['kind'], e['key'], e['tech'], PLAN[e['tech']]['cost_col'],
                                                              cost(e['tech'], e['kind']), words(e['pedia'])))
    for x in TECHS:
        print('  tech %-24s pedia %3d w, quote %3d ch, strat %2d w' % (x['key'], words(x['pedia']), len(x['quote']), words(x['strat'])))
    if problems:
        print('PROBLEMS:')
        for p in problems:
            print('  ' + p)
        sys.exit(1)

    # building XML
    xml = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch TU (round 7 "Tapestry", thread the Lamp): buildings and wonders of learning and its '
           'institutions -->',
           '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">', '\t<BuildingInfos>']
    for e in SPEC:
        xml += building_xml(e)
    xml += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    write(os.path.join(TU, 'Modules', 'Horizons', 'Horizons_TU_CIV4BuildingInfos.xml'), '\n'.join(xml))

    # game text: technologies first, then buildings
    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']

    def add(k, v):
        txt.extend(['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % v, '\t</TEXT>'])
    for x in TECHS:
        t = 'TECH_HZ_' + x['key']
        add('TXT_KEY_' + t, plan_names[t])
        add('TXT_KEY_' + t + '_PEDIA', x['pedia'])
        add('TXT_KEY_' + t + '_QUOTE', x['quote'])
        add('TXT_KEY_' + t + '_STRATEGY', x['strat'])
    for e in SPEC:
        t = 'TXT_KEY_BUILDING_' + e['key']
        add(t, e['name'])
        add(t + '_PEDIA', e['pedia'])
        add(t + '_STRATEGY', e['strat'])
    txt += ['</Civ4GameText>', '']
    write(os.path.join(TU, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_TU_CIV4GameText.xml'), '\n'.join(txt))

    # techs table
    rows = ['type\tadvisor\tflavors\teffects\tquote_source']
    for x in TECHS:
        rows.append('\t'.join(('TECH_HZ_' + x['key'], x['adv'], x['flav'], x['eff'], x['qsrc'])))
    write(os.path.join(TU, 'techs_TU.tsv'), '\n'.join(rows) + '\n')

    # art requests
    rows = ['id\tkind\tsubject\tbrief']
    for x in TECHS:
        rows.append('\t'.join(('hz_tech_' + x['key'].lower(), 'icon', '%s (technology): %s' % (plan_names['TECH_HZ_' + x['key']], x['art'][0]),
                               'Technology icon, ONE bold object that reads at 48 pixels. ' + x['art'][1])))
    for e in SPEC:
        i = 'hz_' + e['key'][3:].lower()
        a = e['art']
        if e['kind'] == 'B':
            rows.append('\t'.join((i, 'icon', '%s (building)' % e['name'],
                                   'Building button, one bold silhouette readable at 64 pixels, no text. %s %s' % (a[0], a[1]))))
        else:
            label = 'World Wonder' if e['kind'] == 'WW' else 'National Wonder'
            rows.append('\t'.join((i, 'icon', '%s (%s)' % (e['name'], label),
                                   'Wonder button, one bold silhouette readable at 64 pixels, no text. %s %s' % (a[0], a[2]))))
            rows.append('\t'.join((i, 'splash', '%s (%s)' % (e['name'], label),
                                   '720x480 wonder splash, no text; the same subject as the icon. %s %s' % (a[1], a[2]))))
    write(os.path.join(TU, 'art_TU.tsv'), '\n'.join(rows) + '\n')

    rows = ['type\tkind\told_tech\tnew_tech\twhy'] + ['\t'.join(r) for r in REHOME]
    write(os.path.join(TU, 'rehome_TU.tsv'), '\n'.join(rows) + '\n')
    rows = ['unit\tname\tnote'] + ['\t'.join(r) for r in GP]
    write(os.path.join(TU, 'gp_names_TU.tsv'), '\n'.join(rows) + '\n')
    write(os.path.join(TU, 'hints_TU.json'), json.dumps(HINTS, indent=2) + '\n')
    print('written: buildings XML, game text, techs_TU.tsv, art_TU.tsv, rehome_TU.tsv, gp_names_TU.tsv, hints_TU.json')


if __name__ == '__main__':
    main()
