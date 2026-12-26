# -*- coding: utf-8 -*-
"""gen_sa.py - single source of truth for Horizons batch SA (round 5 "Epics": Sagas I - knowledge and the sky).

Three sagas (The Library, The Stars, Flight), six chapters each, every chapter a quest in the player's quest log.
Writes, relative to the batch folder (the parent of this _work folder):
    Modules/Horizons/Horizons_SA_CIV4EventTriggerInfos.xml   21 triggers: <SAGA>_START + <SAGA>_C1..C6
    Modules/Horizons/Horizons_SA_CIV4EventInfos.xml          quests <SAGA>_Q1..Q6 + choices <SAGA>_C<k>_1..3
    Modules/Horizons/Horizons_SA_CIV4BuildingInfos.xml       9 relics + 3 crowns (event-only buildings, iCost -1)
    XML/GameText/Modules/Horizons/Horizons_SA_CIV4GameText.xml
    art_requests_SA.tsv
The saga pattern is the one of content/ROUND5_GUIDE.md ("How the engine runs quests", "Saga"); every rule the guide
asks the checker to prove is enforced again by verify_sa.py, which reads the XML on disk and does not import this file.
Run:  python gen_sa.py [--table]      (needs sa_model.pickle from survey_sa.py for the building-list self-checks)
"""
import os, re, sys, pickle, collections

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
BUTTON = ',Art/Interface/Buttons/Process/Blank.dds,Art/Interface/Buttons/Beyond_the_Sword_Atlas.dds,8,5'
SPACE_ALL = ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_LUNAR', 'MAPCATEGORY_MARTIAN', 'MAPCATEGORY_VENUSIAN',
             'MAPCATEGORY_JOVIAN', 'MAPCATEGORY_TITANIC', 'MAPCATEGORY_SOLAR_SYSTEM']

SAGAS = []


def ev(desc, **fx):
    """One choice.  Effects: building (grant in the picked city), unit=(UNIT_X, n) (a free unit, in the picked city on a
    city chapter, at the capital on an empire chapter), goldenage, happyturns, happy (lasting, city), culture (city),
    specialists=[(SPECIALIST_X, n)] (lasting free specialists, city)."""
    d = dict(fx)
    d['desc'] = desc
    return d


def building(btype, name, pedia, strategy, art, advisor='ADVISOR_SCIENCE', cats=None, **fx):
    """An event-only building (relic or crown).  Effect keys: happy, ghappy, trade, gtrade, freespec, gprate, ggprate,
    sight, asset, yieldmod [food, prod, commerce], commerce [gold, research, culture], double (culture double time),
    commod (city commerce percent), gcommod (empire commerce percent), freespecs [(SPECIALIST, n)], gp (UNIT, points),
    props [(PROPERTY, amount)]"""
    d = dict(type=btype, name=name, pedia=pedia, strategy=strategy, art=art, advisor=advisor,
             cats=cats or ['MAPCATEGORY_EARTH'])
    d.update(fx)
    return d


def chapter(title, tech, kind, buildings, num=1, minpop=None, religions=None, angry=None, plots=None, goal='',
            text='', choices=None, art=None, relic=None, crown=None, news=None, summary=''):
    return dict(title=title, tech=tech, kind=kind, buildings=buildings, num=num, minpop=minpop, religions=religions,
                angry=angry, plots=plots, goal=goal, text=text, choices=choices or [], art=art, relic=relic,
                crown=crown, news=news, summary=summary)


def saga(code, name, start_tech, start_text, start_art, chapters):
    SAGAS.append(dict(code=code, name=name, start_tech=start_tech, start_text=start_text, start_art=start_art,
                      chapters=chapters))


SCI, ART_GP, MER, ENG, PROPHET = 'UNIT_SCIENTIST', 'UNIT_ARTIST', 'UNIT_MERCHANT', 'UNIT_GREAT_ENGINEER', 'UNIT_PROPHET'
EDU, TOUR = 'PROPERTY_EDUCATION', 'PROPERTY_TOURISM'
SP_SCI = 'SPECIALIST_SCIENTIST'
# the crowns are bNeverCapture; SB's crown strategies end with the same sentence (review R5 finding 8)
NO_CAPTURE = 'It can never be captured: if its city falls, the crown is lost.'

# ======================================================================================================== THE LIBRARY
FLOOD_TABLET = building(
    'BUILDING_HZ_FLOOD_TABLET', 'The Flood Tablet',
    pedia='In 1872 George Smith, a self-taught assistant at the British Museum, was sorting clay fragments brought back '
          'from the ruins of Nineveh when he recognized a story. A man warned by a god builds a great boat, saves his '
          'family and the animals, and when the waters fall sends out a dove, a swallow and a raven to look for land. It '
          'was the eleventh tablet of the Epic of Gilgamesh, copied for the library of King Ashurbanipal more than two '
          'and a half thousand years before. The story goes that Smith leapt up and rushed about the room in his '
          'excitement. When Nineveh was sacked in 612 BC the palace burned, and the fire hardened many of the clay '
          'tablets in its library. About thirty thousand tablets and fragments from it survive.',
    strategy='Gives its city lasting research, culture and education, a little contentment and a steady flow of great '
             'scientists: a first treasure for an archive that will grow with your civilization.',
    art=('The Flood Tablet',
         'A single clay tablet standing upright on a stone plinth, its face covered in neat rows of wedge-shaped marks, '
         'a crack across one corner and a band of carved waves along its top edge, glowing in warm lamplight against '
         'deep shadow.',
         'Relic icon (bronze finish): one bold object readable at 64 px; clay brown and lamp gold; cuneiform only as '
         'decorative wedges; no text.'),
    happy=1, commerce=[0, 2, 3], double=True, props=[(EDU, 5)], gp=(SCI, 1), asset=4)

BOOK_OF_ALJABR = building(
    'BUILDING_HZ_BOOK_OF_ALJABR', 'The Book of al-Jabr',
    pedia='Around 820 the mathematician Muhammad ibn Musa al-Khwarizmi, a scholar at the court of the caliph al-Mamun '
          'in Baghdad, wrote a short handbook of calculation by restoring and balancing, in Arabic al-jabr and '
          'al-muqabala. It taught, in words rather than symbols, how to solve the practical problems of inheritance, '
          'trade and land measurement by moving quantities from one side of an equation to the other and cancelling '
          'what was equal on both. Translated into Latin in the twelfth century, the book gave Europe the word algebra. '
          'Al-Khwarizmi also wrote the book that spread the Indian numerals, zero among them, through the '
          'Arabic-speaking world and on to Europe, where the Latin form of his name became the word algorithm.',
    strategy='Raises the research of its city for good and draws great scientists to it, with a little culture and '
             'education besides.',
    art=('The Book of al-Jabr',
         'An open leather-bound manuscript on a carved wooden lectern, its cream pages filled with flowing lines of ink '
         'around a simple geometric figure of squares built on a line, a brass astrolabe resting beside it, lit warmly '
         'from one side.',
         'Relic icon (bronze finish): one bold object at 64 px; ink black, cream and warm gold; no legible script, no '
         'text.'),
    commerce=[0, 0, 3], double=True, commod=[0, 10], props=[(EDU, 8)], gp=(SCI, 2), asset=6)

FIRST_EBOOK = building(
    'BUILDING_HZ_FIRST_EBOOK', 'The First Electronic Book',
    pedia='In the summer of 1971 Michael Hart, a student at the University of Illinois, was given an account on the '
          'university mainframe, with computer time that he reckoned to be worth a fortune. He decided that the '
          'greatest value a computer could create was to store and share the books of libraries. On 4 July he typed the '
          'text of the United States Declaration of Independence and made it available to the hundred or so people on '
          'the network. That file became the first text of Project Gutenberg, the oldest digital library. For many years '
          'it grew very slowly: its tenth book was finished only in 1989. Today it offers tens of thousands, free to '
          'anyone, each one typed or scanned and '
          'checked by volunteers who simply wanted others to be able to read it.',
    strategy='Raises research and education in its city, gives it one free specialist and draws great scientists.',
    art=('The First Electronic Book',
         'A small computer terminal of the early 1970s with a rounded glowing green screen, set on a pedestal like a '
         'museum treasure under a soft spotlight, a long ribbon of folded continuous printer paper spilling from a slot '
         'beside it.',
         'Relic icon (bronze finish): one bold object; green glow, beige casing and warm gold light; no readable text '
         'on the screen or the paper, no text.'),
    commerce=[0, 10, 5], commod=[0, 15], freespec=1, props=[(EDU, 15)], gp=(SCI, 2), asset=8)

LIBRARY_OF_SOL = building(
    'BUILDING_HZ_LIBRARY_OF_SOL', 'The Library of Sol',
    pedia='Many great libraries before it were lost: Ashurbanipal\'s in the fire that took Nineveh, the library of '
          'Alexandria by slow neglect over centuries, the House of Wisdom in the fall of Baghdad in 1258. The '
          'archivists of the Stellar age drew the obvious lesson. No single building, however strong, can keep a '
          'library safe; only copies can. The Library of Sol is therefore everywhere at once: every text, image and '
          'record a civilization has made, copied to vaults on the home world, in the habitats of the Lagrange points '
          'and among the moons of the outer planets, each copy checking all the others. Above its reading room is a '
          'single word: purple, the first word read in 2023 from a scroll of Herculaneum that Vesuvius had burned in '
          'AD 79, made legible by computers without the scroll ever being unrolled.',
    strategy='The crown of the saga of the Library: research and culture rise in every city of your empire and great '
             'people come faster everywhere, while its own city becomes the scholarly capital of the system. ' + NO_CAPTURE,
    art=('The Library of Sol',
         'A radiant library shaped like an open book made of light, its pages rising into a ring of glowing shelves '
         'that circles a golden Sun, with the blue Earth and the grey Moon small beside it against a starry sky.',
         'Crown icon (grandest gold finish): centred object with radiant gold light behind it; no text.'),
    cats=['MAPCATEGORY_EARTH'] + SPACE_ALL,
    happy=3, commerce=[0, 60, 40], gcommod=[0, 5, 5], ggprate=10, props=[(EDU, 60)], gp=(SCI, 4), asset=20)

saga('LIBRARY', 'the Library', 'TECH_PICTOGRAPHS',
     start_text='Your people have begun to paint signs on bark and stone: a hand for a person, wavy lines for water, a '
                'notch for every moon since the last flood. The elders call it a strange kind of memory, one that does '
                'not die with the one who remembers. One day the signs will become writing, and writing will need a '
                'home where it can be kept, copied and read. Every language has a word for that home. Yours will be a '
                'library.',
     start_art=('The first signs',
                'Inside a painted rock shelter at dusk: an old woman presses an ochre-covered hand against the stone '
                'beside rows of painted tally notches, wavy water lines and a crescent moon, while children watch by the '
                'light of a small fire. Outside, the first stars appear over a wide river valley.',
                'Warm firelight and ochre red against deep blue dusk; quietly epic; only simple painted marks on the '
                'rock, no text.'),
     chapters=[
         chapter('The King\'s Tablets', 'TECH_WRITING', 'city', ['BUILDING_SCHOOL_OF_SCRIBES', 'BUILDING_LIBRARY'],
                 minpop=6,
                 goal='When your scribes know Writing, have a city of at least 6 citizens with a School of Scribes or a '
                      'Library.',
                 text='In the seventh century BC the Assyrian king Ashurbanipal, who boasted that he could read '
                      'inscriptions from before the Flood, sent scribes across his empire to copy every text worth '
                      'keeping. Your scribes at %s2_city have begun the same work. Tablets of laws, omens, hymns, '
                      'letters and epics stand in rows on the shelves, each marked as the property of the city, and '
                      'the archive grows week by week.',
                 relic=FLOOD_TABLET,
                 choices=[ev('Keep the tablet of the great flood in the archive, for all to read.',
                             building='BUILDING_HZ_FLOOD_TABLET'),
                          ev('Make the chief scribe teacher to the whole kingdom.', unit=(SCI, 1)),
                          ev('Read the great epic aloud in the square, ten nights running.', happyturns=10)],
                 art=('The king\'s tablets',
                      'A long hall of an Assyrian palace lit by oil lamps: wooden shelves and wicker baskets full of '
                      'clay tablets covered in wedge-shaped marks, a scribe in a fringed robe pressing a reed stylus into '
                      'a fresh tablet, and a bearded king in a tall crown reading a tablet held up to the lamplight.',
                      'Warm lamplight, clay browns and lapis blue; grand and quiet; cuneiform only as decorative '
                      'wedges; no text.'),
                 summary='Flood Tablet / Great Scientist (in the city) / 10 turns of festival'),
         chapter('The Books from the Ships', 'TECH_LITERATURE', 'empire',
                 ['BUILDING_NATIONAL_ARCHIVES', 'BUILDING_THE_GREAT_LIBRARY', 'BUILDING_LIBRARY_OF_NINEVEH',
                  'BUILDING_HO_TRAI_LIBRARY'], num=1,
                 goal='When your scholars know Literature, found a National Archives (or own one of the great '
                      'libraries: the Great Library, the Library of Nineveh or the Ho Trai Library).',
                 text='The kings of Alexandria wanted a copy of every book in the world. The physician Galen tells how '
                      'Ptolemy III had every ship that put into the harbour searched for books: each one was copied, '
                      'the owners were handed the copy, and the original went to the library, labelled as coming from '
                      'the ships. Athens, Galen says, lent its official texts of the great tragedians against a huge '
                      'deposit, and got back only new copies. Your own archive now collects in the same spirit.',
                 choices=[ev('Give the scholars free meals and a salary, as Alexandria did.', unit=(SCI, 1)),
                          ev('Borrow the great plays from abroad, and gladly lose the deposit.', unit=(ART_GP, 1)),
                          ev('Charge every ship in the harbour a small fee for the copying.', unit=(MER, 1))],
                 art=('The books from the ships',
                      'The great harbour of Alexandria at sunrise with the tall lighthouse on its island in the distance: '
                      'on the stone quay, scribes in white linen sit at portable desks copying papyrus scrolls taken from '
                      'a moored merchant ship, while a sailor watches anxiously and an official stacks the original '
                      'rolls in a handcart.',
                      'Golden morning light on stone and sea, busy and grand; no letters anywhere, no text.'),
                 summary='Great Scientist / Great Artist / Great Merchant (all at the capital)'),
         chapter('The House of Wisdom', 'TECH_PAPER', 'city',
                 ['BUILDING_LIBRARY', 'BUILDING_UNIVERSITY', 'BUILDING_HOUSE_OF_WISDOM'],
                 minpop=10, religions=3,
                 goal='When your scholars know Paper, have a city of at least 10 citizens, home to at least three '
                      'religions, with a Library or a University (the House of Wisdom also counts).',
                 text='In Baghdad, under the Abbasid caliphs, scholars put the learning of Greece, Persia and India into '
                      'Arabic: Euclid and Ptolemy, Galen and Aristotle, Indian numerals and astronomy. Many of the '
                      'translators were Christians, among them Hunayn ibn Ishaq, the most famous of all, and the story '
                      'goes that the caliph al-Mamun paid him the weight of his books in gold. Paper from the city\'s '
                      'own mills made the work cheap. Now scholars of many faiths work side by side in the library of '
                      '%s2_city.',
                 relic=BOOK_OF_ALJABR,
                 choices=[ev('Keep the book of restoring and balancing as the library\'s treasure.',
                             building='BUILDING_HZ_BOOK_OF_ALJABR'),
                          ev('Pay translators of every faith a salary for life.', specialists=[(SP_SCI, 2)]),
                          ev('Invite the scholars of every faith to debate in the palace.', happy=1)],
                 art=('The House of Wisdom',
                      'A domed library hall in ninth-century Baghdad, sunlight falling through carved lattice windows '
                      'onto low tables: scholars in different robes and turbans read and copy books together, one holding '
                      'up an old scroll, another writing on fresh cream paper, an astrolabe and a geometric diagram on '
                      'the table between them, shelves of bound books along the walls.',
                      'Warm sunlit ochres, turquoise tilework and deep blue shadows; a mood of shared discovery; no '
                      'legible script, no text.'),
                 summary='Book of al-Jabr / two free Scientists for good / +1 happy for good'),
         chapter('The Printed Page', 'TECH_PRINTING_PRESS', 'empire',
                 ['BUILDING_PRINTERS_WORKSHOP', 'BUILDING_BOOK_PUBLISHER', 'BUILDING_FACTORY_BOOKS',
                  'BUILDING_MANUFACTURING_DISTRICT', 'BUILDING_HIGH_TECH_CULTURAL_ENRICHMENT',
                  'BUILDING_HZ_GUTENBERGS_PRESS', 'BUILDING_HZ_ENCYCLOPEDIE'], num=2,
                 goal='When your printers know Printing Press, own at least two Printer\'s Workshops or Book '
                      'Publishers in all (the book factories and districts that replace them count too, and so do '
                      'Gutenberg\'s Press and the Encyclopedie).',
                 # review R5 finding 7: not the story of the round-1 wonders Gutenberg's Press and the Encyclopedie
                 # (both are extra entries of the list instead), but what cheap books did to readers
                 text='Before the press, books were copied by hand, and only the Church, the universities, princes and '
                      'the rich could own many. Within a few generations of Gutenberg, pedlars carried cheap printed almanacs, ballads and '
                      'storybooks from village to village; by one estimate, the English of the 1660s bought some four '
                      'hundred thousand almanacs a year. More and more craftsmen, servants and farmers learned to read. '
                      'Later, German critics warned of a reading mania among the young, who devoured novel after novel. '
                      'Your own presses now turn out books faster than any scribe could copy them.',
                 choices=[ev('Let the presses run day and night: an age of letters begins.', goldenage=True),
                          ev('Commission an encyclopedia of everything your people know.', unit=(SCI, 1)),
                          ev('Pay your writers for novels, plays and poems.', unit=(ART_GP, 1))],
                 art=('The printed page',
                      'A busy print shop of the 1450s: a heavy wooden screw press with a printer hauling on its long '
                      'bar, a compositor setting metal letters from a slanted type case, freshly printed sheets hanging '
                      'on lines to dry overhead, and townspeople peering in at a stack of new books by the window.',
                      'Warm workshop light, oak brown, black ink and white paper; energetic; no legible letters, no '
                      'text.'),
                 summary='golden age / Great Scientist / Great Artist (at the capital)'),
         chapter('Every Book for Everyone', 'TECH_CLOUD_COMPUTING', 'city',
                 ['BUILDING_CLOUD_SERVER', 'BUILDING_UNDERWATER_DATA_CENTER', 'BUILDING_ARCTIC_DATA_CENTER',
                  'BUILDING_INTERNET_ARCHIVE', 'BUILDING_NATIONAL_ACADEMIC_DATABASE', 'BUILDING_ONLINE_UNIVERSITY'],
                 minpop=20,
                 goal='When your engineers know Cloud Computing, have a city of at least 20 citizens with a Cloud '
                      'Server or a data center (or the Internet Archive, a National Academic Database or an Online '
                      'University).',
                 text='On 4 July 1971 Michael Hart, a student with an account on the University of Illinois mainframe, '
                      'typed out the American Declaration of Independence and made it free to every user of the '
                      'network. It is often called the first electronic book, and it was the beginning of a library that '
                      'anyone could copy without end. Volunteers have since typed and scanned tens of thousands of books, '
                      'and great '
                      'archives keep copies of the web itself. In %s2_city, every book your people have ever printed is '
                      'now a moment away.',
                 relic=FIRST_EBOOK,
                 choices=[ev('Keep the first electronic book as the founding text of your archive.',
                             building='BUILDING_HZ_FIRST_EBOOK'),
                          ev('Hire the volunteers who typed and checked the old books.', unit=(SCI, 1)),
                          ev('Open the archive to every school and home, free of charge.', happyturns=10)],
                 art=('Every book for everyone',
                      'Night in a vast reading room: tall wooden bookshelves on one side and glowing glass server racks '
                      'on the other, joined by streams of light, while a lone student at a desk types on an early '
                      'computer terminal with a green screen; through tall windows, the lights of a city.',
                      'Cool blue and green glow against warm wood; a mood of wonder; no readable screens, no logos, no '
                      'text.'),
                 summary='First Electronic Book / Great Scientist (in the city) / 10 turns of festival'),
         chapter('The Library of Sol', 'TECH_DATA_ARCHIVAL', 'city',
                 ['BUILDING_TOTAL_HISTORY_ARCHIVE', 'BUILDING_UNIVERSAL_LIBRARY', 'BUILDING_QUANTUM_DATA_STORAGE',
                  'BUILDING_NOOSPHERE_ARCHIVE', 'BUILDING_ENCYCLOPEDIA_GALACTICA'],
                 minpop=40,
                 goal='When your archivists know Data Archival, have a city of at least 40 citizens with a Total '
                      'History Archive, a Universal Library or Quantum Data Storage (or the Noosphere or the '
                      'Encyclopedia Galactica).',
                 text='Many of the great libraries of history were lost in the end. Nineveh burned; the books of Alexandria '
                      'dwindled away over centuries; the House of Wisdom died when Baghdad fell in 1258, and the story '
                      'goes that the Tigris ran black with ink. Your archivists at %s2_city propose a library that '
                      'cannot be lost: everything your people have ever written, copied without end to vaults on Earth, '
                      'in orbit and among the outer moons, so that no fire, war or failure can ever silence it again.',
                 crown=LIBRARY_OF_SOL,
                 news='The %s1_civ_adjective archivists of %s2_city have completed the saga of the Library: the '
                      'Library of Sol opens its doors on every world.',
                 choices=[ev('Open the Library of Sol, and proclaim a golden age of learning.',
                             building='BUILDING_HZ_LIBRARY_OF_SOL', goldenage=True),
                          ev('Name two great scholars as its first keepers.',
                             building='BUILDING_HZ_LIBRARY_OF_SOL', unit=(SCI, 2)),
                          ev('Begin with a reading from the oldest tablet in your archive.',
                             building='BUILDING_HZ_LIBRARY_OF_SOL', happy=2)],
                 art=('The Library of Sol',
                      'A vast library hall inside a slowly turning space habitat: curving terraces of glowing shelves '
                      'and data crystals rise toward a great window where the Sun blazes and the blue Earth hangs, and a '
                      'reader floats beside a blackened ancient scroll kept in a glowing glass case at the very centre.',
                      'Grand and radiant: gold sunlight, deep space blue and warm library light; awe and calm; no '
                      'text.'),
                 summary='Library of Sol + golden age / + two Great Scientists / + 2 happy for good'),
     ])

# ========================================================================================================= THE STARS
HIPPARCHUS = building(
    'BUILDING_HZ_HIPPARCHUS_CATALOGUE', 'The Catalogue of Hipparchus',
    pedia='Hipparchus of Nicaea, who worked on Rhodes in the second century BC, is believed to have made the first '
          'comprehensive catalogue of the stars in the Greek world, giving the positions of some eight hundred and '
          'fifty of them. He also laid the foundations of trigonometry, measured the length of the year with '
          'remarkable accuracy and discovered the precession of the equinoxes. For two thousand years his catalogue '
          'was known only through later writers, above all Ptolemy. Then in 2022 scholars using multispectral imaging '
          'announced that they had found faint traces of it beneath a later Christian text on a reused parchment, '
          'probably from St Catherine\'s Monastery in Sinai: the coordinates of the outermost stars of the Northern '
          'Crown, accurate to about a degree. Other scholars have since questioned whether the passage really comes '
          'from his catalogue.',
    strategy='Gives its city lasting research and culture, a little education and a steady stream of great scientists.',
    art=('The Catalogue of Hipparchus',
         'A parchment scroll partly unrolled on a stone table, covered in neat columns of tiny dots and lines like a '
         'star chart, with a bronze armillary sphere standing behind it against a deep blue night sky full of stars.',
         'Relic icon (bronze finish): parchment cream, bronze and night blue; bold at 64 px; no readable marks, no text.'),
    commerce=[0, 4, 2], double=True, commod=[0, 5], props=[(EDU, 5)], gp=(SCI, 2), asset=4)

STARRY_MESSENGER = building(
    'BUILDING_HZ_STARRY_MESSENGER', 'The Starry Messenger',
    pedia='Sidereus Nuncius, the Starry Messenger, is a short book that Galileo Galilei published in Venice in March '
          '1610. In it he described what he had seen through telescopes he had made himself: a Moon with mountains '
          'and valleys like the Earth\'s, a Milky Way made of countless faint stars, and four small bodies circling '
          'Jupiter, which he named the Medicean Stars in honour of the family he hoped would employ him. Within months '
          'he was court mathematician and philosopher to the Grand Duke of Tuscany. The five hundred and fifty copies '
          'of the first printing sold out within a week, and the argument about the place of the Earth in the heavens '
          'was never the same again.',
    strategy='Boosts research and culture in its city and draws great scientists, and visitors come from far away to see '
             'the first copy.',
    art=('The Starry Messenger',
         'A small open book of the early 1600s with ink drawings of the cratered Moon on one page and a row of tiny '
         'star dots beside a larger circle on the other, lying on deep red velvet beside a slender brass and leather '
         'telescope.',
         'Relic icon (bronze finish): warm parchment, brass and red velvet; one bold object; no readable writing, no text.'),
    commerce=[0, 6, 4], double=True, commod=[0, 10], props=[(EDU, 8), (TOUR, 5)], gp=(SCI, 2), asset=6)

ANDROMEDA_PLATE = building(
    'BUILDING_HZ_ANDROMEDA_PLATE', 'The Andromeda Plate',
    pedia='On the night of 5 October 1923 Edwin Hubble exposed a glass photographic plate of the Andromeda nebula with '
          'the 100-inch telescope at Mount Wilson, then the largest in the world. Comparing it with older plates, he '
          'realized that one faint point he had marked N, for nova, was in fact a Cepheid, a star whose brightness '
          'rises and falls in a steady rhythm. Thanks to Henrietta Swan Leavitt\'s work on such stars, its rhythm told '
          'him how bright it really was, and so how far away: much too far to belong to our own galaxy. He crossed out '
          'the N and wrote VAR! beside it. The plate that proved Andromeda to be a galaxy of its own is kept at the '
          'Carnegie Observatories in Pasadena.',
    strategy='Raises research in its city, gives it a free scientist and makes great people appear there faster.',
    art=('The Andromeda Plate',
         'A square glass photographic plate glowing on a lightbox, showing a black-on-white negative image of a spiral '
         'galaxy sprinkled with stars, one tiny star circled by a hand-drawn ring, with a brass magnifying eyepiece '
         'lying beside it.',
         'Relic icon (bronze finish): white lightbox glow, black and silver negative, warm brass; no letters, no '
         'text.'),
    commerce=[0, 15, 5], commod=[0, 15], freespecs=[(SP_SCI, 1)], gprate=20, props=[(EDU, 10)], gp=(SCI, 3), asset=8)

EYE_OF_SOL = building(
    'BUILDING_HZ_EYE_OF_SOL', 'The Eye of Sol',
    pedia='Astronomers have long known that the sharpness of a telescope depends on its width, and in the twentieth '
          'century they learned to combine several telescopes far apart so that they act as one telescope as wide as '
          'the distance between them. With radio dishes spread across the Earth they photographed the shadow of a '
          'black hole, a picture first shown in 2019. The Eye '
          'of Sol takes the idea as far as the Solar System allows: hundreds of instruments on the home world, in lunar '
          'orbit, among the asteroids and beyond the ice giants, their signals combined into a single eye billions of '
          'kilometres wide. It can make out the continents of planets around other stars, and its keepers like to say '
          'that it has never once been switched off.',
    strategy='The crown of the saga of the Stars: great people of every kind appear faster in all your cities, and its '
             'own city becomes a powerhouse of research that sees far across the land. ' + NO_CAPTURE,
    art=('The Eye of Sol',
         'A great golden ring of linked telescope mirrors surrounding a blazing Sun, with one bright eye-shaped lens at '
         'the top of the ring catching the light, set against a black field of stars.',
         'Crown icon (grandest gold finish): centred ring with radiant gold light behind it; no text.'),
    cats=['MAPCATEGORY_EARTH', 'MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_SOLAR_SYSTEM'],
    happy=2, commerce=[0, 100, 30], commod=[0, 20], ggprate=15, sight=3, props=[(EDU, 30)], gp=(SCI, 4), asset=20)

saga('STARS', 'the Stars', 'TECH_MEGALITH_CONSTRUCTION',
     start_text='Your people have raised a ring of great stones, set so that on the longest day of the year the sun rises '
                'between two of them. Many peoples built such rings, at Stonehenge in Britain and, it is thought, at '
                'Nabta Playa in the Sahara, and no one remembers who first noticed that the sky keeps better time than '
                'anything on Earth. The watchers of the stones say the sky has much more to teach. They would like to '
                'learn it.',
     start_art=('The watchers of the stones',
                'A ring of rough standing stones on a grassy plain at dawn on midsummer day: the sun rises exactly in '
                'the gap between two great stones, casting long shadows toward a small group of people in skins and '
                'woven cloaks who raise their arms to greet it, the last stars fading overhead.',
                'Golden dawn light against deep blue sky; epic and solemn; no text.'),
     chapters=[
         # review R5 finding 7: no longer the story of the round-1 wonder Nebra Sky Disc (an extra entry of the list
         # instead), but the Pleiades as the farmers' calendar
         chapter('When the Pleiades Rise', 'TECH_STARGAZING', 'empire',
                 ['BUILDING_STARGAZERS_HUT', 'BUILDING_ASTROLOGY_SCHOOL', 'BUILDING_OBSERVATORY',
                  'BUILDING_HZ_NEBRA_SKY_DISC'], num=2,
                 goal='When your people know Stargazing, own at least two Stargazer\'s Huts or Astrology Schools in '
                      'all (Observatories count too, and so does the Nebra Sky Disc).',
                 text='Around 700 BC the Greek poet Hesiod told farmers to begin the harvest when the Pleiades rise '
                      'before dawn, and to plough when they set at dawn. In the high Andes, potato farmers still watch '
                      'the same seven stars before dawn in late June: if they shine large and bright, good rains will '
                      'come; if they look dim, planting waits. In 2000 scientists found that this works, for the high, '
                      'thin cloud of an El Nino year, a year of poor rains, dims the stars. Your own skywatchers now '
                      'keep a calendar of the fields.',
                 choices=[ev('Make the skywatchers keepers of the calendar, honoured as priests.', unit=(PROPHET, 1)),
                          ev('Teach them to measure the sky, not just to watch it.', unit=(SCI, 1)),
                          ev('Celebrate each harvest with a feast the whole land will remember.', goldenage=True)],
                 art=('When the Pleiades rise',
                      'High mountain fields before dawn: a farming family wrapped in woven wool cloaks stands on a stone '
                      'terrace with digging sticks and a basket of seed potatoes, looking east to where a small, bright '
                      'cluster of seven stars rises above dark snow-capped peaks, the first pale light of day behind '
                      'them.',
                      'Deep night blue paling toward dawn, the star cluster as the bright focus; quiet and hopeful; no '
                      'text.'),
                 summary='Great Prophet / Great Scientist (at the capital) / golden age'),
         chapter('The Catalogue of Hipparchus', 'TECH_CALENDAR', 'city',
                 ['BUILDING_ASTROLOGY_SCHOOL', 'BUILDING_OBSERVATORY', 'BUILDING_PLANETARIUM',
                  'BUILDING_ASTRONOMICAL_DATABASE'], minpop=8,
                 goal='When your astronomers know Calendar, have a city of at least 8 citizens with an Astrology School '
                      'or an Observatory (a later Planetarium or Astronomical Database also counts).',
                 text='On the island of Rhodes in the second century BC, the astronomer Hipparchus measured the '
                      'positions of the stars more carefully than anyone before him. Comparing his figures with those of '
                      'an astronomer who had worked a century and a half earlier, he found that Spica and other bright '
                      'stars had shifted by about two degrees: the slow drift we now call the precession of the '
                      'equinoxes. Your '
                      'astronomers at %s2_city have finished a catalogue of their own, star by star.',
                 relic=HIPPARCHUS,
                 choices=[ev('Keep the catalogue in the city as its greatest treasure.',
                             building='BUILDING_HZ_HIPPARCHUS_CATALOGUE'),
                          ev('Send the astronomer to teach in every school of the land.', unit=(SCI, 1)),
                          ev('Hold a night festival under the stars.', happyturns=10)],
                 art=('The catalogue of Hipparchus',
                      'A rooftop terrace on a Greek island at night: an old astronomer in a draped cloak sights a star '
                      'through a bronze armillary sphere while a young assistant writes on a wax tablet by lamplight; the '
                      'Milky Way arches over the harbour and the dark sea.',
                      'Midnight blue and silver starlight with one warm lamp; contemplative and vast; no text.'),
                 summary='Catalogue of Hipparchus / Great Scientist (in the city) / 10 turns of festival'),
         chapter('The Sextant of Samarkand', 'TECH_EDUCATION', 'empire', ['BUILDING_UNIVERSITY'], num=2,
                 goal='When your scholars know Education, have a University in at least two of your cities.',
                 text='Ulugh Beg, grandson of Timur and ruler of Samarkand, founded a college in the city around 1420 '
                      'and, a few years later, on a hill outside it, an observatory whose great meridian arc was so large '
                      'that it was cut into the rock. His astronomers measured the length of the year to within about a '
                      'minute and catalogued about a thousand stars. After his death the observatory was pulled down, and '
                      'its arc lay buried '
                      'until an archaeologist dug it out in 1908. Your universities now train astronomers of the same '
                      'calibre.',
                 choices=[ev('Found a royal college of astronomers in your capital.', unit=(SCI, 1)),
                          ev('Proclaim the new star tables across the land, and celebrate.', goldenage=True),
                          ev('Sell your star tables to the navigators of every nation.', unit=(MER, 1))],
                 art=('The sextant of Samarkand',
                      'A huge curved stone arc descending into a trench cut deep into a hillside, its polished marble '
                      'track gleaming in moonlight, with the turquoise domes of Samarkand on the horizon; two astronomers '
                      'in robes and turbans stand inside the arc, one pointing to a bright star overhead.',
                      'Moonlit silver and turquoise; monumental scale with small figures; no text.'),
                 summary='Great Scientist / golden age / Great Merchant (at the capital)'),
         chapter('The Starry Messenger', 'TECH_ASTRONOMY', 'city',
                 ['BUILDING_OBSERVATORY', 'BUILDING_PLANETARIUM', 'BUILDING_ASTRONOMICAL_DATABASE'], minpop=12,
                 goal='When your astronomers know Astronomy, have a city of at least 12 citizens with an Observatory (a '
                      'later Planetarium or Astronomical Database also counts).',
                 text='In 1609 Galileo Galilei heard of a Dutch spyglass, built a better one himself and turned it on '
                      'the night sky. Within months he had seen mountains on the Moon, countless faint stars in the Milky '
                      'Way and four small moons circling Jupiter. He published it all in March 1610 in a short book '
                      'called the Starry Messenger, and the first printing sold out within a week. Your astronomers at '
                      '%s2_city have just turned a telescope of their own on the sky.',
                 relic=STARRY_MESSENGER,
                 choices=[ev('Keep the first copy of the little book in the observatory library.',
                             building='BUILDING_HZ_STARRY_MESSENGER'),
                          ev('Give the astronomer a chair at your university, for life.', unit=(SCI, 1)),
                          ev('Let every citizen look through the telescope, one night each.', happyturns=10)],
                 art=('The starry messenger',
                      'A candlelit study in Renaissance Italy at night: a bearded astronomer looks through a long '
                      'leather-covered telescope propped at an open window toward a bright Moon and the planet Jupiter '
                      'with four tiny points of light beside it; sketches of the Moon\'s craters lie on the desk.',
                      'Warm candlelight against cool moonlight; intimate and momentous; no readable writing, no text.'),
                 summary='Starry Messenger / Great Scientist (in the city) / 10 turns of festival'),
         chapter('The Expanding Universe', 'TECH_COSMOLOGY', 'city',
                 ['BUILDING_PLANETARIUM', 'BUILDING_ASTRONOMICAL_DATABASE', 'BUILDING_RADIO_TELESCOPE',
                  'BUILDING_NEUTRINO_OBSERVATORY'], minpop=20,
                 goal='When your astronomers know Cosmology, have a city of at least 20 citizens with a Planetarium, a '
                      'Radio Telescope, an Astronomical Database or a Neutrino Observatory.',
                 text='In 1912 Henrietta Swan Leavitt, measuring photographic plates at Harvard, found that a certain '
                      'kind of pulsing star reveals its true brightness by the rhythm of its pulse, so that it can serve '
                      'as a measuring rod across space. In 1923 Edwin Hubble found one in the Andromeda nebula and showed '
                      'that it lay far outside our own galaxy; by 1929 he and others had found that the farther a galaxy '
                      'is, the faster it moves away. The universe is expanding, and your astronomers at %s2_city have '
                      'seen it too.',
                 relic=ANDROMEDA_PLATE,
                 choices=[ev('Keep the plate marked VAR! under glass in your observatory.',
                             building='BUILDING_HZ_ANDROMEDA_PLATE'),
                          ev('Give the plate measurers the posts and credit they earned.', specialists=[(SP_SCI, 2)]),
                          ev('Open the planetarium dome to every schoolchild in the land.', happyturns=10)],
                 art=('The expanding universe',
                      'Inside the dome of a great telescope at night in the 1920s: a huge open-frame steel telescope '
                      'points through the open slit toward a sky where the spiral of the Andromeda galaxy glows faintly, '
                      'an astronomer in a heavy coat sits high on an observing ladder at the eyepiece, and a glass plate '
                      'lies on a lit table below.',
                      'Deep blue night, steel greys and one warm desk lamp; vast scale; no text, no readable marks.'),
                 summary='Andromeda Plate / two free Scientists for good / 10 turns of festival'),
         chapter('The Eye of Sol', 'TECH_PLANET_SCANNING', 'city',
                 ['BUILDING_DEEP_SKY_SURVEY_NEXUS', 'BUILDING_FB12_INTERFEROMETRY_BASELINE',
                  'BUILDING_FB9_LONG_BASELINE_ARRAY', 'BUILDING_DEEP_SPACE_TELESCOPE',
                  'BUILDING_FB12_EPHEMERIS_OBSERVATORY'], minpop=40,
                 goal='When your astronomers know Planet Scanning, have a city of at least 40 citizens with a Deep Sky '
                      'Survey Nexus, a Cislunar Interferometry Baseline, a Long-Baseline Interferometer, a Deep Space '
                      'Telescope or an Ephemeris Reconciliation Observatory.',
                 text='Two telescopes far apart, their signals combined, see as sharply as one telescope as wide as the '
                      'distance between them. In 2019 astronomers showed the first picture of the shadow of a black '
                      'hole, made with that trick by a network of radio dishes spread across the Earth. Your astronomers '
                      'at %s2_city propose to '
                      'do it on the scale of the Solar System: telescopes on Earth, around the Moon, among the asteroids '
                      'and out by the ice giants, joined into one eye as wide as the orbits of the planets.',
                 crown=EYE_OF_SOL,
                 news='The %s1_civ_adjective astronomers of %s2_city have completed the saga of the Stars: the Eye of '
                      'Sol opens across the orbits of the planets.',
                 choices=[ev('Open the Eye of Sol, and proclaim a golden age of discovery.',
                             building='BUILDING_HZ_EYE_OF_SOL', goldenage=True),
                          ev('Name two great astronomers as its first directors.',
                             building='BUILDING_HZ_EYE_OF_SOL', unit=(SCI, 2)),
                          ev('Show its first picture on every screen of every world.',
                             building='BUILDING_HZ_EYE_OF_SOL', happy=2)],
                 art=('The Eye of Sol',
                      'A vast ring of telescope dishes and mirrors floating in space around a blazing Sun, linked by thin '
                      'beams of light to tiny planets along their orbits, while in the foreground an astronomer at a '
                      'habitat window watches the image of a distant world take shape in the air.',
                      'Radiant gold sunlight, deep black space and silver instruments; overwhelming scale; no text.'),
                 summary='Eye of Sol + golden age / + two Great Scientists / + 2 happy for good'),
     ])

# ============================================================================================================= FLIGHT
WINGS_IBN_FIRNAS = building(
    'BUILDING_HZ_WINGS_OF_IBN_FIRNAS', 'The Wings of Ibn Firnas',
    pedia='Abbas ibn Firnas, who was born in Ronda about 810 and died in Cordoba in 887, was a poet, musician, '
          'astronomer and inventor at the court of the Umayyad emirs. He is credited with a way of making glass from '
          'stone, with an instrument of rings for showing the movements of the heavens, and with a room in his house '
          'where visitors saw an artificial sky of stars and clouds, with thunder and lightning. His most famous '
          'exploit is first told in an eleventh-century chronicle of Cordoba; the historian al-Maqqari, writing in the '
          'seventeenth century from older sources, gives the best-known version: dressed in feathers and wearing wings, '
          'Ibn Firnas leapt from a height, flew some distance and landed badly, having forgotten to give himself a '
          'tail. A bridge in Cordoba and a crater on the Moon now bear his name.',
    strategy='Brings great engineers to its city and gives it culture and contentment, and travellers come to see the '
             'wings.',
    art=('The Wings of Ibn Firnas',
         'A pair of large wings made of brown and white feathers on a light wooden frame, one wing torn and neatly '
         'patched, mounted upright on a carved wall bracket beneath a horseshoe arch of red and white stone, warm light '
         'glowing behind.',
         'Relic icon (bronze finish): feather browns, ivory and warm gold; one bold shape; no text.'),
    advisor='ADVISOR_CULTURE',
    happy=1, commerce=[0, 0, 4], double=True, props=[(TOUR, 5)], gp=(ENG, 2), asset=5)

CODEX_FLIGHT = building(
    'BUILDING_HZ_CODEX_ON_FLIGHT', 'The Codex on the Flight of Birds',
    pedia='The Codex on the Flight of Birds is a small notebook of eighteen sheets that Leonardo da Vinci filled in '
          'Florence around 1505. In his mirror writing he studied how birds balance, how they rise without beating '
          'their wings and how they use the wind to turn and to land, and how the weight of a flying machine would have '
          'to be placed to keep it steady. He wrote that the great bird would take its first flight from the back of '
          'the great swan, Monte Ceceri above Florence, and fill the universe with amazement. No reliable record shows '
          'that the flight ever took place. Stolen and broken up in the nineteenth century, the notebook was made whole '
          'again after 1920 and is kept today in the Royal Library of Turin.',
    strategy='Makes great people of every kind appear faster in its city and adds culture and education: a home for '
             'inventors.',
    art=('The Codex on the Flight of Birds',
         'A small open notebook with brown ink sketches of a bird\'s wing and a winged machine, the handwriting running '
         'backwards as in a mirror, lying on a wooden table beside a single grey feather and a quill pen.',
         'Relic icon (bronze finish): sepia ink on cream paper and warm wood; no readable writing, no text.'),
    commerce=[0, 3, 3], double=True, gprate=25, props=[(EDU, 8)], gp=(ENG, 2), asset=6)

FLYER_CLOTH = building(
    'BUILDING_HZ_FLYER_WING_CLOTH', 'The Flyer\'s Wing Cloth',
    pedia='The aeroplane that Orville and Wilbur Wright flew at Kitty Hawk on 17 December 1903 was covered in unbleached '
          'muslin. When Orville Wright re-covered the Flyer for exhibition, the Wright family kept pieces of its '
          'original fabric, and some of them have travelled very far. In 1969 Neil Armstrong carried a piece of the '
          'wing cloth and a sliver of a propeller to the Moon. In 2021 a scrap no bigger than a postage stamp, fixed '
          'under the solar panel of Ingenuity, flew on Mars with the little helicopter that made the first powered '
          'flight there, from an airfield its team named Wright Brothers Field. The cloth that first carried Orville '
          'Wright above a '
          'beach for twelve seconds has now been to two other worlds.',
    strategy='Gives its city more production, an extra trade route and a steady stream of great engineers.',
    art=('The Flyer\'s Wing Cloth',
         'A small square of faded cream muslin cloth framed under glass in a slim gold frame, with the tiny silhouette '
         'of an early biplane etched into the glass above it and a red planet glowing softly in the dark background.',
         'Relic icon (bronze finish): cream cloth, gold frame and a red planet glow; no text.'),
    advisor='ADVISOR_ECONOMY',
    cats=['MAPCATEGORY_EARTH', 'MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_LUNAR', 'MAPCATEGORY_MARTIAN'],
    trade=1, yieldmod=[0, 10], commerce=[0, 10, 10], gp=(ENG, 3), asset=8)

WINGS_OF_SOL = building(
    'BUILDING_HZ_WINGS_OF_SOL', 'The Wings of Sol',
    pedia='On Titan, where the air is dense and gravity is weak, people can fly on wings strapped to their arms; in the '
          'spinning habitats of the Lagrange points they can fly in the weightless hub with no wings at all. The Wings '
          'of Sol began as a club of flyers who wanted to try every kind of flight the Solar System offers, and became '
          'the greatest institution of flight in history: academies, races and airways linking the skies of every '
          'inhabited world. Its great hall is painted with every attempt to fly that history remembers, from the kites '
          'of ancient China and the leap of Ibn Firnas to the little helicopter on Mars, and every new flyer touches a '
          'replica of the Wright brothers\' wing before a first flight.',
    strategy='The crown of the saga of Flight: more trade routes and contentment in every city of your empire, and its '
             'own city becomes a great hub of travel, trade and great engineers. ' + NO_CAPTURE,
    art=('The Wings of Sol',
         'A pair of great golden wings spread wide around a small blazing Sun, with tiny planets on curved orbits '
         'threaded through the feathers, against a deep blue starry sky.',
         'Crown icon (grandest gold finish): centred wings with radiant gold light behind; no text.'),
    advisor='ADVISOR_ECONOMY',
    cats=['MAPCATEGORY_EARTH', 'MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_TITANIC'],
    happy=2, ghappy=2, trade=2, gtrade=2, commerce=[40, 0, 40], props=[(TOUR, 20)], gp=(ENG, 4), asset=20)

saga('FLIGHT', 'Flight', 'TECH_FALCONRY',
     start_text='Your falconers watch the hawk ride the wind without a beat of its wings, and every child who sees it '
                'wants to follow. Every people has stories of those who tried: Daedalus and Icarus on wings of feathers '
                'and wax, Wayland the smith, King Bladud of Britain. The stories mostly end badly. The wish to fly has '
                'never ended at all.',
     start_art=('The envy of birds',
                'A rocky clifftop in a strong wind at sunset: a falconer in a leather glove watches a hawk soar on '
                'outspread wings above a deep valley, while a barefoot child beside him stretches out both arms like '
                'wings, cloak streaming behind.',
                'Warm sunset gold and wind-swept clouds; hopeful and epic; no text.'),
     chapters=[
         chapter('Kites over the City Walls', 'TECH_ANCIENT_MACHINERY', 'city',
                 ['BUILDING_WEAVER', 'BUILDING_FARM_ANIMAL_SILK', 'BUILDING_FACTORY_CLOTH',
                  'BUILDING_TEXTILE_MANUFACTURING_DISTRICT'], minpop=6, angry=-3,
                 goal='When your craftsmen know Ancient Machinery, have a city of at least 6 citizens with a Weaver or a '
                      'silk farm (or the factories that replace them) and at least three more happy than unhappy '
                      'citizens.',
                 text='Chinese writers tell of the philosopher Mozi, who is said to have spent three years building a '
                      'bird of wood that flew for a day and then broke, and of the carpenter Lu Ban, whose wooden magpie, '
                      'they say, stayed aloft for three days. Whatever the truth of those stories, kites of silk and '
                      'bamboo were flying in China more than two thousand years ago, and were later used to send '
                      'signals and to measure distances. Today the sky over %s2_city is full of them.',
                 choices=[ev('Honour the carpenters who build the kites, as Lu Ban is honoured.', unit=(ENG, 1)),
                          ev('Paint the kites with the legends of the city.', culture=150),
                          ev('Hold a kite festival every spring.', happyturns=10)],
                 art=('Kites over the city walls',
                      'A walled Chinese city on a spring day in ancient times: dozens of bright silk kites shaped like '
                      'birds, fish and dragons fly above the tiled gate towers, held by people standing on the walls, '
                      'while a craftsman in the foreground stretches silk over a bamboo frame.',
                      'Bright spring blue and silk reds; joyful; no characters on the kites, no text.'),
                 summary='Great Engineer (in the city) / +150 culture / 10 turns of festival'),
         chapter('The Leap at Cordoba', 'TECH_ENGINEERING', 'city',
                 ['BUILDING_GLASSBLOWERS_WORKSHOP', 'BUILDING_FACTORY_GLASSWARE', 'BUILDING_MANUFACTURING_DISTRICT'],
                 # review R5 finding 5: no hill condition any more (bPickCity picks one random qualifying city per
                 # turn before it searches that city's plots, so a plot condition could keep the chapter waiting)
                 minpop=8,
                 goal='When your engineers know Engineering, have a city of at least 8 citizens with a Glassblower\'s '
                      'Workshop (the glassware factories and districts that replace it count too).',
                 text='In the ninth century Abbas ibn Firnas, a poet, musician and inventor of Cordoba said to be the '
                      'first in his land to make glass from stone, decided to fly. The historian al-Maqqari tells how he '
                      'covered himself in feathers, fixed wings to his body, leapt from a height and glided a long way '
                      'before he came down hard and hurt his back, having forgotten that birds land on their tails. Today '
                      'your people at %s2_city gather on the heights to watch a new attempt.',
                 relic=WINGS_IBN_FIRNAS,
                 choices=[ev('Hang the patched wings in the palace hall, for all to see.',
                             building='BUILDING_HZ_WINGS_OF_IBN_FIRNAS'),
                          ev('Give the inventor a workshop, and a tail for the next attempt.', unit=(ENG, 1)),
                          ev('Let the whole city laugh, cheer and try again.', happyturns=10)],
                 art=('The leap at Cordoba',
                      'A sunny hilltop above a Moorish city with a great mosque and an arched stone bridge below: a man '
                      'in a feathered cloak with large wooden-framed wings spread wide leaps into the air from a rocky '
                      'ledge, while a crowd in colourful robes on the slope gasps and cheers.',
                      'Bright Andalusian sunlight, warm stone and blue sky; daring and joyful rather than comic; no '
                      'text.'),
                 summary='Wings of Ibn Firnas / Great Engineer (in the city) / 10 turns of festival'),
         chapter('The Codex on the Flight of Birds', 'TECH_INVENTION', 'city', ['BUILDING_INVENTORS_WORKSHOP'],
                 minpop=10,
                 goal='When your engineers know Invention, have a city of at least 10 citizens with an Inventor\'s '
                      'Workshop.',
                 text='Leonardo da Vinci watched birds all his life. Around 1505 he filled a small notebook with '
                      'drawings of their wings and notes on how they rise, turn and land on the wind, and on how a '
                      'machine might copy them; elsewhere he set down his earliest memory, of a kite, the bird, swooping '
                      'down to his cradle. There is no evidence that he ever flew, but his notes were centuries ahead of '
                      'their time. Your inventors at %s2_city have been studying birds the same way.',
                 relic=CODEX_FLIGHT,
                 choices=[ev('Keep the little notebook in the city library, under lock and key.',
                             building='BUILDING_HZ_CODEX_ON_FLIGHT'),
                          ev('Pay the inventor to build his great bird.', unit=(ENG, 1)),
                          ev('Hold a festival of paper birds and kites in the square.', happyturns=10)],
                 art=('The codex on the flight of birds',
                      'A sunlit Renaissance workshop: an older man with a long beard sits at a window sketching a bird '
                      'in flight in a small notebook, a wooden model of a bat-winged flying machine hangs from the '
                      'rafters, and real swallows wheel over the red roofs of Florence outside.',
                      'Warm Tuscan light, sepia ink and terracotta; thoughtful and visionary; no readable writing, no '
                      'text.'),
                 summary='Codex on the Flight of Birds / Great Engineer (in the city) / 10 turns of festival'),
         chapter('Twelve Seconds', 'TECH_FLIGHT', 'empire',
                 ['BUILDING_AIRPORT', 'BUILDING_COMMERCIAL_AIRPORT', 'BUILDING_AIRFIELD', 'BUILDING_MILITARY_AIRBASE',
                  'BUILDING_AEROSPACE_COMPLEX'], num=2,
                 goal='When your engineers know Flight, have at least two Airports, Airfields or Military Airbases '
                      '(their successors count too).',
                 text='Flight came in steps. In 1783 balloons carried the first people into the sky. In 1853 George '
                      'Cayley\'s glider carried a man, by tradition his coachman, across a valley in Yorkshire, and in '
                      'the 1890s Otto Lilienthal made some two thousand glides from hills near Berlin. Then, on 17 '
                      'December 1903 near Kitty Hawk, Orville Wright stayed aloft for twelve seconds in the powered '
                      'aeroplane that he and his brother Wilbur had built. Six years later Louis Bleriot flew across the '
                      'English Channel. Your own airfields are open now.',
                 choices=[ev('Give your best designers a contract, and a hangar of their own.', unit=(ENG, 1)),
                          ev('Fill the sky with air shows, and let everyone fly once.', goldenage=True),
                          ev('Carry the mail by air, and charge for every letter.', unit=(MER, 1))],
                 art=('Twelve seconds',
                      'A windswept beach of sand dunes under a grey December sky: a fragile biplane of wood and white '
                      'muslin lifts a few feet off a wooden launching rail with a man lying flat at its controls, while '
                      'another man in a dark suit runs alongside and a few watchers stand by a wooden shed.',
                      'Cool grey-blue winter light with bright white wings; the moment of first flight; no text.'),
                 summary='Great Engineer / golden age / Great Merchant (at the capital)'),
         chapter('Wings over Mars', 'TECH_PLANETARY_COLONIZATION', 'city',
                 ['BUILDING_COMMERCIAL_SPACEPORT', 'BUILDING_MILITARY_SPACEPORT', 'BUILDING_MAGLEV_LAUNCHER',
                  'BUILDING_WIRELESS_SPACE_LAUNCH', 'BUILDING_AEROSPACE_COMPLEX', 'BUILDING_CISLUNAR_SPACEPORT',
                  'BUILDING_LUNAR_LAUNCH_SITE', 'BUILDING_MARTIAN_SPACEPORT'], minpop=25,
                 goal='When your engineers know Planetary Colonization, have a city of at least 25 citizens with a '
                      'Commercial or Military Spaceport, a Maglev Launcher, a Wireless Space Launch or an Aerospace '
                      'Complex (or a spaceport or launch site in space).',
                 text='On 19 April 2021 a small helicopter called Ingenuity lifted itself three metres into the thin air '
                      'of Mars, hovered, and landed again forty seconds later: the first powered, controlled flight on '
                      'another world. Under its solar panel it carried a scrap of muslin from the wing of the Wright '
                      'brothers\' 1903 Flyer. It was meant to fly five times; it flew seventy-two. Your engineers at '
                      '%s2_city share the same ambition: whatever world your people reach, they mean to fly there.',
                 relic=FLYER_CLOTH,
                 choices=[ev('Set a scrap of the Flyer\'s wing cloth beside your spaceport\'s controls.',
                             building='BUILDING_HZ_FLYER_WING_CLOTH'),
                          ev('Hire the engineers who taught a machine to fly on its own.', unit=(ENG, 1)),
                          ev('Broadcast every flight live to every home in the land.', happyturns=10)],
                 art=('Wings over Mars',
                      'The rust-red plain of Mars under a pale butterscotch sky: a small four-legged helicopter with long '
                      'twin rotors hovers a few metres above the dust, casting a crisp shadow, while a six-wheeled rover '
                      'watches from a low ridge nearby.',
                      'Red and ochre landscape in cold thin light, the helicopter small and crisp against the '
                      'vastness; no logos, no text.'),
                 summary='Flyer\'s Wing Cloth / Great Engineer (in the city) / 10 turns of festival'),
         chapter('Wings over Titan', 'TECH_WEIGHTLESS_FLIGHT', 'city',
                 ['BUILDING_HYBRID_AIRSHIP_PORT', 'BUILDING_STRATOSPHERIC_SPACEPORT', 'BUILDING_FB5_DENSE_AIR_FLIGHT_HUB',
                  'BUILDING_TITAN_AIRPORT', 'BUILDING_FB12_DRONE_WING_HANGARS'],
                 minpop=40,
                 goal='When your engineers know Weightless Flight, have a city of at least 40 citizens with a Hybrid '
                      'Airship Port, a Stratospheric Spaceport, a Dense-Air Flight Hub, a Titan Airport or Orbital Drone '
                      'Wing Hangars.',
                 text='On Saturn\'s moon Titan the air is about four times as dense as at sea level on Earth, and gravity '
                      'is weaker than on our own Moon. Scientists have long calculated that a person there could fly by '
                      'flapping wings strapped to the arms, like Icarus, with no sun near enough to melt the wax. Your '
                      'people at %s2_city have made it real: gliders ride the winds of the outer moons, children learn '
                      'to fly in the weightless hubs of orbital habitats, and the oldest dream of all has become a '
                      'sport.',
                 crown=WINGS_OF_SOL,
                 news='The %s1_civ_adjective flyers of %s2_city have completed the saga of Flight: the Wings of Sol open '
                      'the skies of every world.',
                 choices=[ev('Open the flight halls to every citizen of every world, and celebrate.',
                             building='BUILDING_HZ_WINGS_OF_SOL', goldenage=True),
                          ev('Train two great engineers to design the wings of the future.',
                             building='BUILDING_HZ_WINGS_OF_SOL', unit=(ENG, 2)),
                          ev('Hold the first games of flight between the worlds.',
                             building='BUILDING_HZ_WINGS_OF_SOL', happy=2)],
                 art=('Wings over Titan',
                      'Above the orange haze of Titan, with ringed Saturn huge in the sky: dozens of people in light '
                      'pressure suits fly on great strapped-on wings over long dark dune fields and icy hills, one in '
                      'the foreground soaring past with arms spread wide.',
                      'Hazy orange-gold light and a ringed planet; freedom and triumph; no text.'),
                 summary='Wings of Sol + golden age / + two Great Engineers / + 2 happy for good'),
     ])


# ============================================================================================================ NAMING
def t_start(s):
    return 'EVENTTRIGGER_HZ_SA_%s_START' % s['code']


def t_ch(s, k):
    return 'EVENTTRIGGER_HZ_SA_%s_C%d' % (s['code'], k)


def e_q(s, k):
    return 'EVENT_HZ_SA_%s_Q%d' % (s['code'], k)


def e_ch(s, k, i):
    return 'EVENT_HZ_SA_%s_C%d_%d' % (s['code'], k, i)


def art_id(trig):
    return trig[len('EVENTTRIGGER_'):].lower()


def k_body(trig):
    return 'TXT_KEY_EVENT_TRIGGER_' + trig[len('EVENTTRIGGER_'):] + '_1'


def k_news(trig):
    return 'TXT_KEY_' + trig


def k_desc(evt):
    return 'TXT_KEY_' + evt


def k_fail(evt):
    return 'TXT_KEY_' + evt + '_FAIL'


def k_local(evt):
    return 'TXT_KEY_' + evt + '_NEWS'


def b_id(b):
    return b['type'][len('BUILDING_'):].lower()


# Quest lines, fail texts and follow-up notices are worded like batch SB's (review R5 note 9), so that the six sagas
# read alike: 'The Silk Road (1 of 6): The Envoy to the West[PARAGRAPH:1]...', '... has been lost to us, ...'.
def saga_title(s):
    return s['name'][:1].upper() + s['name'][1:]


def quest_text(s, k, ch):
    return '%s (%d of %d): %s[PARAGRAPH:1]%s' % (saga_title(s), k, len(s['chapters']), ch['title'], ch['goal'])


def fail_text(s):
    return 'The city that carried the saga of %s has been lost to us, and the saga ends there.' % s['name']


def local_text(s, ch):
    return 'The saga of %s continues in your quest log: %s.' % (s['name'], ch['title'])


# =========================================================================================================== EMITTERS
def emit_trigger(typ, body_key, art, weight_events, s=None, ch=None, prereq=None, news_key=None):
    L = []
    a = L.append
    a('\t\t<EventTriggerInfo>')
    a('\t\t\t<Type>%s</Type>' % typ)
    if news_key:
        a('\t\t\t<WorldNewsTexts>')
        a('\t\t\t\t<Text>%s</Text>' % news_key)
        a('\t\t\t</WorldNewsTexts>')
    a('\t\t\t<TriggerTexts>')
    a('\t\t\t\t<TriggerText>')
    a('\t\t\t\t\t<Text>%s</Text>' % body_key)
    a('\t\t\t\t\t<Era>NONE</Era>')
    a('\t\t\t\t</TriggerText>')
    a('\t\t\t</TriggerTexts>')
    a('\t\t\t<EventArt>Art/Event_Images/Horizons/%s.dds</EventArt>' % art)
    a('\t\t\t<iPercentGamesActive>100</iPercentGamesActive>')
    a('\t\t\t<iWeight>-1</iWeight>')
    plotty = False
    if ch is not None:
        if ch['minpop']:
            a('\t\t\t<iMinPopulation>%d</iMinPopulation>' % ch['minpop'])
        if ch['angry']:
            a('\t\t\t<iAngry>%d</iAngry>' % ch['angry'])
        a('\t\t\t<BuildingsRequired>')
        for b in ch['buildings']:
            a('\t\t\t\t<Building>%s</Building>' % b)
        a('\t\t\t</BuildingsRequired>')
        a('\t\t\t<iNumBuildings>%d</iNumBuildings>' % ch['num'])
        if ch['plots']:
            plotty = True
            a('\t\t\t<iNumPlotsRequired>%d</iNumPlotsRequired>' % ch['plots']['n'])
            a('\t\t\t<bOwnPlot>1</bOwnPlot>')
            a('\t\t\t<iPlotType>%d</iPlotType>' % ch['plots']['plottype'])
        if ch['religions']:
            a('\t\t\t<iNumReligions>%d</iNumReligions>' % ch['religions'])
    a('\t\t\t<Events>')
    for e in weight_events:
        a('\t\t\t\t<Event>%s</Event>' % e)
    a('\t\t\t</Events>')
    if prereq:
        a('\t\t\t<PrereqEvents>')
        a('\t\t\t\t<Event>%s</Event>' % prereq)
        a('\t\t\t</PrereqEvents>')
    tech = ch['tech'] if ch is not None else s['start_tech']
    a('\t\t\t<AndPreReqs>')
    a('\t\t\t\t<PrereqTech>%s</PrereqTech>' % tech)
    a('\t\t\t</AndPreReqs>')
    if ch is not None and ch['kind'] == 'city':
        a('\t\t\t<bPickCity>1</bPickCity>')
    if not plotty:
        a('\t\t\t<bShowPlot>0</bShowPlot>')
    a('\t\t</EventTriggerInfo>')
    return L


def emit_quest(s, k, ch, local):
    L = []
    a = L.append
    typ = e_q(s, k)
    a('\t\t<EventInfo>')
    a('\t\t\t<Type>%s</Type>' % typ)
    a('\t\t\t<Description>%s</Description>' % k_desc(typ))
    if local:
        a('\t\t\t<LocalInfoText>%s</LocalInfoText>' % k_local(typ))
    a('\t\t\t<QuestFailText>%s</QuestFailText>' % k_fail(typ))
    a('\t\t\t<bQuest>1</bQuest>')
    a('\t\t\t<Button>%s</Button>' % BUTTON)
    a('\t\t\t<iAIValue>1</iAIValue>')
    a('\t\t</EventInfo>')
    return L


def emit_choice(s, k, i, ch, e, last):
    L = []
    a = L.append
    typ = e_ch(s, k, i)
    city = ch['kind'] == 'city'
    a('\t\t<EventInfo>')
    a('\t\t\t<Type>%s</Type>' % typ)
    a('\t\t\t<Description>%s</Description>' % k_desc(typ))
    if city:
        a('\t\t\t<bPickCity>1</bPickCity>')
    if e.get('culture'):
        a('\t\t\t<iCulture>%d</iCulture>' % e['culture'])
    if e.get('goldenage'):
        a('\t\t\t<bGoldenAge>1</bGoldenAge>')
    if e.get('unit'):
        a('\t\t\t<FreeUnit>%s</FreeUnit>' % e['unit'][0])
        a('\t\t\t<iNumFreeUnits>%d</iNumFreeUnits>' % e['unit'][1])
    if e.get('building'):
        a('\t\t\t<Building>%s</Building>' % e['building'])
        a('\t\t\t<iBuildingChange>1</iBuildingChange>')
    if e.get('happy'):
        a('\t\t\t<iHappy>%d</iHappy>' % e['happy'])
    if e.get('happyturns'):
        a('\t\t\t<iHappyTurns>%d</iHappyTurns>' % e['happyturns'])
    if e.get('specialists'):
        a('\t\t\t<FreeSpecialistCounts>')
        for sp, n in e['specialists']:
            a('\t\t\t\t<FreeSpecialistCount>')
            a('\t\t\t\t\t<SpecialistType>%s</SpecialistType>' % sp)
            a('\t\t\t\t\t<iFreeSpecialistCount>%d</iFreeSpecialistCount>' % n)
            a('\t\t\t\t</FreeSpecialistCount>')
        a('\t\t\t</FreeSpecialistCounts>')
    if not last:
        a('\t\t\t<AdditionalEvents>')
        a('\t\t\t\t<EventChance>')
        a('\t\t\t\t\t<Event>%s</Event>' % e_q(s, k + 1))
        a('\t\t\t\t\t<iEventChance>100</iEventChance>')
        a('\t\t\t\t</EventChance>')
        a('\t\t\t</AdditionalEvents>')
    a('\t\t\t<ClearEvents>')
    a('\t\t\t\t<EventChance>')
    a('\t\t\t\t\t<Event>%s</Event>' % e_q(s, k))
    a('\t\t\t\t\t<iEventChance>100</iEventChance>')
    a('\t\t\t\t</EventChance>')
    a('\t\t\t</ClearEvents>')
    a('\t\t\t<Button>%s</Button>' % BUTTON)
    a('\t\t\t<iAIValue>1</iAIValue>')
    a('\t\t</EventInfo>')
    return L


def emit_building(b, crown):
    L = []
    a = L.append
    t = b['type']
    a('\t\t<BuildingInfo>')
    a('\t\t\t<Type>%s</Type>' % t)
    a('\t\t\t<MapCategoryTypes>')
    for c in b['cats']:
        a('\t\t\t\t<MapCategoryType>%s</MapCategoryType>' % c)
    a('\t\t\t</MapCategoryTypes>')
    a('\t\t\t<Description>TXT_KEY_%s</Description>' % t)
    a('\t\t\t<Civilopedia>TXT_KEY_%s_PEDIA</Civilopedia>' % t)
    a('\t\t\t<Strategy>TXT_KEY_%s_STRATEGY</Strategy>' % t)
    a('\t\t\t<Advisor>%s</Advisor>' % b['advisor'])
    a('\t\t\t<ArtDefineTag>ART_DEF_%s</ArtDefineTag>' % t)
    a('\t\t\t<bNukeImmune>1</bNukeImmune>')
    if crown:
        a('\t\t\t<bNeverCapture>1</bNeverCapture>')
    a('\t\t\t<iCost>-1</iCost>')
    if not crown:
        a('\t\t\t<iConquestProb>100</iConquestProb>')
    for key, tag in (('happy', 'iHappiness'), ('ghappy', 'iGlobalHappiness'), ('trade', 'iTradeRoutes'),
                     ('gtrade', 'iGlobalTradeRoutes'), ('freespec', 'iFreeSpecialist'),
                     ('gprate', 'iGreatPeopleRateModifier'), ('ggprate', 'iGlobalGreatPeopleRateModifier'),
                     ('sight', 'iLineOfSight')):
        if b.get(key):
            a('\t\t\t<%s>%d</%s>' % (tag, b[key], tag))
    a('\t\t\t<iAsset>%d</iAsset>' % b['asset'])
    if b.get('yieldmod'):
        a('\t\t\t<YieldModifiers>')
        for v in b['yieldmod']:
            a('\t\t\t\t<iYield>%d</iYield>' % v)
        a('\t\t\t</YieldModifiers>')
    if b.get('commerce'):
        a('\t\t\t<CommerceChanges>')
        for v in b['commerce']:
            a('\t\t\t\t<iCommerce>%d</iCommerce>' % v)
        a('\t\t\t</CommerceChanges>')
        if b.get('double'):
            a('\t\t\t<CommerceChangeDoubleTimes>')
            for v in [0, 0, 1000][:len(b['commerce'])]:
                a('\t\t\t\t<iCommerce>%d</iCommerce>' % v)
            a('\t\t\t</CommerceChangeDoubleTimes>')
    if b.get('commod'):
        a('\t\t\t<CommerceModifiers>')
        for v in b['commod']:
            a('\t\t\t\t<iCommerce>%d</iCommerce>' % v)
        a('\t\t\t</CommerceModifiers>')
    if b.get('gcommod'):
        a('\t\t\t<GlobalCommerceModifiers>')
        for v in b['gcommod']:
            a('\t\t\t\t<iCommerce>%d</iCommerce>' % v)
        a('\t\t\t</GlobalCommerceModifiers>')
    if b.get('freespecs'):
        a('\t\t\t<FreeSpecialistCounts>')
        for sp, n in b['freespecs']:
            a('\t\t\t\t<FreeSpecialistCount>')
            a('\t\t\t\t\t<SpecialistType>%s</SpecialistType>' % sp)
            a('\t\t\t\t\t<iFreeSpecialistCount>%d</iFreeSpecialistCount>' % n)
            a('\t\t\t\t</FreeSpecialistCount>')
        a('\t\t\t</FreeSpecialistCounts>')
    if b.get('gp'):
        a('\t\t\t<GreatPeopleUnitType>%s</GreatPeopleUnitType>' % b['gp'][0])
        a('\t\t\t<iGreatPeopleRateChange>%d</iGreatPeopleRateChange>' % b['gp'][1])
    if b.get('props'):
        a('\t\t\t<PropertyManipulators>')
        for p, n in b['props']:
            a('\t\t\t\t<PropertySource>')
            a('\t\t\t\t\t<PropertySourceType>PROPERTYSOURCE_CONSTANT</PropertySourceType>')
            a('\t\t\t\t\t<PropertyType>%s</PropertyType>' % p)
            a('\t\t\t\t\t<iAmountPerTurn>%d</iAmountPerTurn>' % n)
            a('\t\t\t\t</PropertySource>')
        a('\t\t\t</PropertyManipulators>')
    a('\t\t</BuildingInfo>')
    return L


def relics_and_crowns():
    out = []
    for s in SAGAS:
        for ch in s['chapters']:
            if ch['relic']:
                out.append((ch['relic'], False, s))
            if ch['crown']:
                out.append((ch['crown'], True, s))
    return out


def texts():
    """(key, english, kind) for every text this batch defines."""
    out = []
    for s in SAGAS:
        st = t_start(s)
        out.append((k_body(st), s['start_text'], 'body_empire'))
        n = len(s['chapters'])
        for k, ch in enumerate(s['chapters'], 1):
            q = e_q(s, k)
            out.append((k_desc(q), quest_text(s, k, ch), 'quest'))
            out.append((k_fail(q), fail_text(s), 'fail'))
            if k > 1:
                out.append((k_local(q), local_text(s, ch), 'local'))
            tr = t_ch(s, k)
            out.append((k_body(tr), ch['text'], 'body_city' if ch['kind'] == 'city' else 'body_empire'))
            if ch['news']:
                out.append((k_news(tr), ch['news'], 'news'))
            for i, e in enumerate(ch['choices'], 1):
                out.append((k_desc(e_ch(s, k, i)), e['desc'], 'button'))
    for b, crown, s in relics_and_crowns():
        out.append(('TXT_KEY_' + b['type'], b['name'], 'name'))
        out.append(('TXT_KEY_%s_PEDIA' % b['type'], b['pedia'], 'pedia'))
        out.append(('TXT_KEY_%s_STRATEGY' % b['type'], b['strategy'], 'strategy'))
    return out


def write(path, lines):
    d = os.path.dirname(path)
    if not os.path.isdir(d):
        os.makedirs(d)
    with open(path, 'w', encoding='ascii', newline='\n') as f:
        f.write('\n'.join(lines) + '\n')


def build():
    gen = 'Generated by HorizonsDev/staging/SA/_work/gen_sa.py; do not edit by hand.'
    trig = ["<?xml version='1.0' encoding='UTF-8'?>",
            '<!-- Horizons module, batch SA (round 5 Epics): Sagas I - the Library, the Stars, Flight. Per saga one '
            'opening trigger (iWeight -1 at its tech, one quest) and six chapter triggers (iWeight -1, PrereqEvents = '
            'the chapter quest, goal conditions, three choices that clear the quest and open the next one; the last '
            'chapter grants the crown). Pure XML. %s -->' % gen,
            '<Civ4EventTriggerInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4EventSchema.xml">',
            '\t<EventTriggerInfos>']
    evs = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch SA (round 5 Epics): the saga quests (bQuest, shown in the quest log) and the '
           'chapter choices. Pure XML. %s -->' % gen,
           '<Civ4EventInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4EventSchema.xml">',
           '\t<EventInfos>']
    for s in SAGAS:
        n = len(s['chapters'])
        trig.append('\t\t<!-- The saga of %s -->' % s['name'])
        evs.append('\t\t<!-- The saga of %s -->' % s['name'])
        st = t_start(s)
        trig.extend(emit_trigger(st, k_body(st), art_id(st), [e_q(s, 1)], s=s))
        for k, ch in enumerate(s['chapters'], 1):
            tr = t_ch(s, k)
            trig.extend(emit_trigger(tr, k_body(tr), art_id(tr), [e_ch(s, k, i) for i in range(1, 4)], s=s, ch=ch,
                                     prereq=e_q(s, k), news_key=k_news(tr) if ch['news'] else None))
            evs.extend(emit_quest(s, k, ch, local=k > 1))
            for i, e in enumerate(ch['choices'], 1):
                evs.extend(emit_choice(s, k, i, ch, e, last=(k == n)))
    trig += ['\t</EventTriggerInfos>', '</Civ4EventTriggerInfos>']
    evs += ['\t</EventInfos>', '</Civ4EventInfos>']
    bld = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch SA (round 5 Epics): saga relics (granted by one chapter choice; iConquestProb 100, '
           'a captured relic changes hands) and crowns (granted by every choice of a saga\'s last chapter; bNeverCapture, '
           'so a crown is lost with its city and can never already stand in the city a last chapter picks). No city can '
           'build any of them (iCost -1). %s -->' % gen,
           '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">',
           '\t<BuildingInfos>']
    for b, crown, s in relics_and_crowns():
        bld.extend(emit_building(b, crown))
    bld += ['\t</BuildingInfos>', '</Civ4BuildingInfos>']
    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, eng, kind in texts():
        txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % eng, '\t</TEXT>']
    txt.append('</Civ4GameText>')
    art = ['id\tkind\ttitle\tsubject\tnotes\titem']
    for s in SAGAS:
        st = t_start(s)
        title, subject, notes = s['start_art']
        art.append('%s\tevent\t%s\t%s\t%s Opening of the saga of %s. Used by: %s. File: Art/Event_Images/Horizons/%s.dds '
                   '(256x256).\tevent' % (art_id(st), title, subject, notes, s['name'], st, art_id(st)))
        for k, ch in enumerate(s['chapters'], 1):
            tr = t_ch(s, k)
            title, subject, notes = ch['art']
            art.append('%s\tevent\t%s\t%s\t%s Saga of %s, chapter %d. Used by: %s. File: Art/Event_Images/Horizons/'
                       '%s.dds (256x256).\tevent' % (art_id(tr), title, subject, notes, s['name'], k, tr, art_id(tr)))
    for b, crown, s in relics_and_crowns():
        title, subject, notes = b['art']
        art.append('%s\ticon\t%s\t%s\t%s %s of the saga of %s, %s (granted by an event only).\tbuilding' % (
            b_id(b), title, subject, notes, 'Crown' if crown else 'Relic', s['name'], b['type']))
    write(os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_SA_CIV4EventTriggerInfos.xml'), trig)
    write(os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_SA_CIV4EventInfos.xml'), evs)
    write(os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_SA_CIV4BuildingInfos.xml'), bld)
    write(os.path.join(OUT, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_SA_CIV4GameText.xml'), txt)
    write(os.path.join(OUT, 'art_requests_SA.tsv'), art)


# ======================================================================================================== SELF-CHECKS
PH = re.compile(r'%[sdD]\d+(?::\d+)?(?:_[a-z_]+)?')
ALLOWED_PH = {'body_city': {'%s2_city'}, 'body_empire': set(), 'news': {'%s1_civ_adjective', '%s2_city'},
              'local': set(), 'quest': set(), 'fail': set(), 'button': set(), 'name': set(), 'pedia': set(),
              'strategy': set()}
POLLUTION_STATES = ('BUILDING_POLLUTION_',)


def words(s):
    return len(s.split())


def closure(model, start):
    """Every building a listed building can turn into (ReplacementBuildings, ObsoletesToBuilding), transitively."""
    B = model['buildings']
    seen, stack = set(), list(start)
    while stack:
        b = stack.pop()
        if b in seen or b not in B:
            continue
        seen.add(b)
        stack.extend(B[b]['repl'])
        if B[b]['obs_to']:
            stack.append(B[b]['obs_to'])
    return seen


def check():
    problems = []
    model = None
    mp = os.path.join(HERE, 'sa_model.pickle')
    if os.path.exists(mp):
        model = pickle.load(open(mp, 'rb'))
    else:
        problems.append('sa_model.pickle missing: run survey_sa.py first')
    seen = set()
    for k, eng, kind in texts():
        if k in seen:
            problems.append('duplicate text key %s' % k)
        seen.add(k)
        try:
            eng.encode('ascii')
        except UnicodeEncodeError:
            problems.append('%s: non-ASCII' % k)
        for ch in '<>&"':
            if ch in eng:
                problems.append('%s: forbidden character %r' % (k, ch))
        rest = eng.replace('[PARAGRAPH:1]', '') if kind == 'quest' else eng
        if '[' in rest or ']' in rest:
            problems.append('%s: markup other than one [PARAGRAPH:1] in a quest line' % k)
        if kind == 'quest' and eng.count('[PARAGRAPH:1]') != 1:
            problems.append('%s: quest line needs exactly one [PARAGRAPH:1]' % k)
        ph = set(PH.findall(eng))
        if ph - ALLOWED_PH[kind]:
            problems.append('%s (%s): placeholders not allowed here: %s' % (k, kind, sorted(ph - ALLOWED_PH[kind])))
        if '%' in PH.sub('', eng):
            problems.append('%s: bare percent sign' % k)
        if '  ' in eng or eng != eng.strip():
            problems.append('%s: stray whitespace' % k)
        n = words(eng)
        if kind.startswith('body') and not (50 <= n <= 105):
            problems.append('%s: popup body has %d words (want 50-105)' % (k, n))
        if kind == 'body_city' and '%s2_city' not in eng:
            problems.append('%s: city chapter popup does not name the city' % k)
        if kind == 'button' and (n > 16 or not eng.endswith('.')):
            problems.append('%s: button text has %d words or no closing full stop' % (k, n))
        if kind == 'pedia' and not (90 <= n <= 160):
            problems.append('%s: pedia has %d words (want 90-160)' % (k, n))
        if kind == 'strategy' and (re.search(r'\d', eng) or eng.count('.') > 2):
            problems.append('%s: strategy quotes a number or has more than two sentences' % k)
        if kind == 'quest' and words(eng.split('[PARAGRAPH:1]')[1]) > 45:
            problems.append('%s: quest goal longer than 45 words' % k)
    all_types = set()
    for s in SAGAS:
        n = len(s['chapters'])
        if not 5 <= n <= 6:
            problems.append('%s: %d chapters (want 5-6)' % (s['code'], n))
        relics = [ch['relic'] for ch in s['chapters'] if ch['relic']]
        crowns = [ch['crown'] for ch in s['chapters'] if ch['crown']]
        if len(relics) > 3:
            problems.append('%s: more than three relics' % s['code'])
        if len(crowns) != 1 or not s['chapters'][-1]['crown']:
            problems.append('%s: exactly one crown, on the last chapter' % s['code'])
        prev_x = -1
        techs = [s['start_tech']] + [ch['tech'] for ch in s['chapters']]
        for t in techs:
            if model:
                T = model['techs']
                if t not in T or not T[t]['enabled']:
                    problems.append('%s: tech %s missing or disabled' % (s['code'], t))
                    continue
                if T[t]['x'] < prev_x:
                    problems.append('%s: tech %s (x%d) comes before the previous step (x%d)' % (s['code'], t,
                                                                                               T[t]['x'], prev_x))
                prev_x = T[t]['x']
        x_start = model['techs'][s['start_tech']]['x'] if model else 0
        if model and x_start > 31:
            problems.append('%s: opening tech is later than the Ancient era' % s['code'])
        last_x = model['techs'][s['chapters'][-1]['tech']]['x'] if model else 999
        if model and last_x < 110:
            problems.append('%s: last chapter before the Transhuman era' % s['code'])
        for k, ch in enumerate(s['chapters'], 1):
            where = '%s C%d' % (s['code'], k)
            if len(ch['choices']) != 3:
                problems.append('%s: %d choices' % (where, len(ch['choices'])))
            grants = [e.get('building') for e in ch['choices'] if e.get('building')]
            if grants and ch['kind'] != 'city':
                problems.append('%s: grants a building on an empire chapter (no city in the trigger data)' % where)
            if ch['relic']:
                if grants != [ch['relic']['type']]:
                    problems.append('%s: the relic must be granted by exactly one choice' % where)
            elif ch['crown']:
                if grants != [ch['crown']['type']] * 3:
                    problems.append('%s: every choice of the last chapter must grant the crown' % where)
            elif grants:
                problems.append('%s: grants a building that is neither its relic nor its crown' % where)
            for e in ch['choices']:
                if ch['kind'] != 'city' and any(e.get(x) for x in ('happy', 'happyturns', 'culture', 'specialists')):
                    problems.append('%s: city effect on an empire chapter' % where)
                if e.get('unit') and e['unit'][0] not in (SCI, ART_GP, MER, ENG, PROPHET):
                    problems.append('%s: free unit %s is not a great person' % (where, e['unit'][0]))
            free = [e for e in ch['choices'] if not e.get('culture') and not e.get('building')]
            if not free and not ch['crown']:
                problems.append('%s: no choice free of every cost' % where)
            if ch['kind'] == 'empire' and (ch['minpop'] or ch['angry'] or ch['plots'] or ch['religions']):
                problems.append('%s: city-only condition on an empire chapter' % where)
            if ch['kind'] == 'city' and ch['num'] != 1:
                problems.append('%s: a city chapter tests one active building (iNumBuildings 1)' % where)
            if ch['kind'] == 'empire' and ch['num'] > 2:
                problems.append('%s: empire count above two' % where)
            if not ch['goal'].startswith('When your'):
                problems.append('%s: goal text should start with the tech condition' % where)
            if model:
                B = model['buildings']
                for b in ch['buildings']:
                    if b not in B:
                        problems.append('%s: unknown building %s' % (where, b))
                    elif not B[b]['tech_on']:
                        problems.append('%s: building %s is dead content' % (where, b))
                missing = [c for c in closure(model, ch['buildings']) if c not in ch['buildings']
                           and not c.startswith(POLLUTION_STATES)]
                if missing:
                    problems.append('%s: list misses successors %s' % (where, sorted(missing)))
                buildable = [b for b in ch['buildings'] if b in B and B[b]['cls'] in ('REG', 'NW')
                             and B[b]['cost'] not in (None, '-1')]
                if not buildable:
                    problems.append('%s: no ordinary or national building in the goal list' % where)
                earliest = min(B[b]['tx'] for b in buildable) if buildable else 999
                tx = model['techs'][ch['tech']]['x']
                if earliest > tx + 8:
                    problems.append('%s: the first goal building comes %d columns after the chapter tech' % (
                        where, earliest - tx))
                if k == n and not any('MAPCATEGORY_EARTH' in B[b]['cats'] or not B[b]['cats'] for b in buildable):
                    problems.append('%s: the last chapter cannot be met on an Earth-only map' % where)
                # a wonder in the list is an extra entry the player must be told about (review R5 note 7)
                for b in ch['buildings']:
                    if b in B and B[b]['cls'] == 'WW':
                        nm = re.sub(r'^the ', '', B[b]['name'], flags=re.I).lower()
                        if nm not in ch['goal'].lower():
                            problems.append('%s: wonder %s (%s) counts but the quest line does not name it' % (
                                where, b, B[b]['name']))
            title, subject, notes = ch['art']
            if words(subject) < 30 or 'no text' not in notes.lower():
                problems.append('%s: picture brief too short or does not say no text' % where)
        title, subject, notes = s['start_art']
        if words(subject) < 30 or 'no text' not in notes.lower():
            problems.append('%s START: picture brief too short or no "no text"' % s['code'])
    for b, crown, s in relics_and_crowns():
        if b['type'] in all_types:
            problems.append('building %s defined twice' % b['type'])
        all_types.add(b['type'])
        title, subject, notes = b['art']
        if words(subject) < 25 or 'no text' not in notes.lower():
            problems.append('%s: icon brief too short or no "no text"' % b['type'])
        if crown != (NO_CAPTURE in b['strategy']):
            problems.append('%s: only a crown (bNeverCapture) says it can never be captured' % b['type'])
        # once SA is installed, a survey of the live mod sees SA's own buildings and names: those are no collision
        if model and b['type'] in model['buildings'] and \
                os.path.basename(model['buildings'][b['type']]['file']) != 'Horizons_SA_CIV4BuildingInfos.xml':
            problems.append('%s: Type already exists in the mod' % b['type'])
        if model:
            nm = b['name'].lower()
            own_keys = set('TXT_KEY_' + x['type'] for x, _, _ in relics_and_crowns())
            for k2, v in model['names'].items():
                if v and v.lower() == nm and k2 not in own_keys:
                    problems.append('%s: English name used by %s' % (b['type'], k2))
                    break
    return problems


def table():
    rows = []
    for s in SAGAS:
        rows.append('\n### The saga of %s (opens at %s)\n' % (s['name'], s['start_tech']))
        rows.append('| # | Chapter | Tech | Kind | Goal | Choices |')
        rows.append('|---|---|---|---|---|---|')
        for k, ch in enumerate(s['chapters'], 1):
            cond = []
            if ch['kind'] == 'city':
                cond.append('a city')
                if ch['minpop']:
                    cond.append('pop >= %d' % ch['minpop'])
                if ch['religions']:
                    cond.append('>= %d religions' % ch['religions'])
                if ch['angry']:
                    cond.append('happy - unhappy >= %d' % -ch['angry'])
                if ch['plots']:
                    cond.append('%d hill plot' % ch['plots']['n'])
                cond.append('one of ' + ', '.join(b[9:] for b in ch['buildings']))
            else:
                cond.append('empire owns >= %d of ' % ch['num'] + ', '.join(b[9:] for b in ch['buildings']))
            rows.append('| %d | %s | %s | %s | %s | %s |' % (k, ch['title'], ch['tech'][5:], ch['kind'], '; '.join(cond),
                                                          ch['summary']))
    return '\n'.join(rows)


if __name__ == '__main__':
    probs = check()
    build()
    nt = sum(1 + len(s['chapters']) for s in SAGAS)
    ne = sum(len(s['chapters']) * 4 for s in SAGAS)
    print('sagas %d; triggers %d; events %d; relics+crowns %d; text keys %d; art rows %d' % (
        len(SAGAS), nt, ne, len(relics_and_crowns()), len(texts()), nt + len(relics_and_crowns())))
    bw = [words(e) for k, e, kind in texts() if kind.startswith('body')]
    print('popup body words: min %d max %d mean %.0f' % (min(bw), max(bw), sum(bw) / float(len(bw))))
    print('pedia words: %s' % [words(e) for k, e, kind in texts() if kind == 'pedia'])
    if '--table' in sys.argv:
        print(table())
    if probs:
        print('SELF-CHECK PROBLEMS: %d' % len(probs))
        for p in probs:
            print('  - ' + p)
        sys.exit(1)
    print('self-check OK')
