# -*- coding: ascii -*-
"""Generator for Horizons batch CB (round 8 "Crescendo"): the thread "the Brush" - the visual arts.

    python gen_cb.py

ONE table (the data section below) holds every name, number and text of the batch. It writes:
  Modules\\Horizons\\Horizons_CB_CIV4BuildingInfos.xml      9 ordinary buildings, 4 World Wonders, 1 National Wonder
  XML\\GameText\\Modules\\Horizons\\Horizons_CB_CIV4GameText.xml   buildings + the four texts of the 7 technologies
  techs_CB.tsv, art_CB.tsv, rehome_CB.tsv, gp_names_CB.tsv, hints_CB.json
Edit here and re-run; never hand-edit the generated files. notes_CB.md is written by hand.

Tags of a building are emitted in the order of the BuildingInfo element list of the live schema
(Assets\\XML\\Schema\\C2C_CIV4BuildingsSchema.xml, read-only), so the capstone's FreePromoTypes block lands immediately
before MapCategoryTypes as ROUND8_GUIDE 4.3 asks.
"""
import io, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
CB = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(CB))
MOD = os.path.dirname(HZ)
PLAN = os.path.join(HZ, 'content', 'r8', 'TECH_PLAN_R8.tsv')
SCHEMA = os.path.join(MOD, 'Assets', 'XML', 'Schema', 'C2C_CIV4BuildingsSchema.xml')
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
COST_BASE = dict((int(k), v) for k, v in R['cost_base'].items())
EARTH = ['MAPCATEGORY_EARTH']
MULT = {'REG': 1, 'NW': 2, 'WW': 6}

# The capstone carries the tradition promotion of batch NT (ROUND8_GUIDE 4.3); switch off if NT's promotion is withdrawn.
USE_TRADITION = True
TRADITION = 'PROMOTION_HZ_TRADITION_BRUSH'


def plan_rows():
    rows = {}
    lines = io.open(PLAN, encoding='utf-8').read().splitlines()
    head = lines[0].split('\t')
    for ln in lines[1:]:
        if not ln.strip():
            continue
        d = dict(zip(head, ln.split('\t')))
        if d.get('thread') == 'CB' and d.get('round', '8') == '8':
            rows[d['type']] = d
    return rows


PLAN_CB = plan_rows()


def cost(tech, kind):
    """The mod's cost table at the technology's cost_col (TECH_PLAN_R8.tsv), x1 / x2 / x6."""
    return COST_BASE[int(PLAN_CB[tech]['cost_col'])] * MULT[kind]


def schema_order():
    raw = io.open(SCHEMA, encoding='utf-8', errors='replace').read()
    raw = re.sub(r'<!--.*?-->', lambda m: ' ' * len(m.group(0)), raw, flags=re.S)
    m = re.search(r'<ElementType name="BuildingInfo".*?</ElementType>', raw, re.S)
    return [t for t in re.findall(r'<element type="([A-Za-z0-9_]+)"', m.group(0))]


ORDER = dict((t, i) for i, t in enumerate(schema_order()))
# reviewer 2026-11-15: ConstructCondition (the one-time population gate) is read by the DLL but is not in the schema's
# BuildingInfo list (building files are not schema-validated); it goes right after PrereqTech, as in the installed
# round-7 batches (e.g. Horizons_TM's Mansuri Bimaristan)
ORDER.setdefault('ConstructCondition', ORDER['PrereqTech'] + 0.5)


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


def bonuses(items):
    return ('raw', [('Bonus', b) for b in items])


def free_bonus(b, n=1):
    return ('raw', [('ExtraFreeBonus', [('FreeBonus', b), ('iNumFreeBonuses', n)])])


def gbec(pairs):
    return ('raw', [('BuildingExtraCommerce', [('BuildingType', b), ('CommerceChanges', commerce(*c))]) for b, c in pairs])


def bhappy(pairs):
    return ('raw', [('BuildingHappinessChange', [('BuildingType', b), ('iHappinessChange', h)]) for b, h in pairs])


def pop_once(n):
    """reviewer 2026-11-15: one-time population gate (round-7 review finding 9) for wonders whose happiness reaches
    other cities; iPrereqPopulation is continuous (CvCity::checkBuildings switches the building off)"""
    return ('ConstructCondition', ('raw', [('Greater', [('AttributeType', 'ATTRIBUTE_POPULATION'), ('Constant', n - 1)])]))


def amount(pairs):
    return ('raw', [('PrereqBuilding', [('BuildingType', b), ('iNumBuildingNeeded', n)]) for b, n in pairs])


def specialists(pairs):
    return ('raw', [('SpecialistCount', [('SpecialistType', s), ('iSpecialistCount', n)]) for s, n in pairs])


def flavors(pairs):
    return ('raw', [('Flavor', [('FlavorType', 'FLAVOR_' + f), ('iFlavor', n)]) for f, n in pairs])


def props(pairs):
    return ('raw', [('PropertySource', [('PropertySourceType', 'PROPERTYSOURCE_CONSTANT'), ('PropertyType', 'PROPERTY_' + p),
                                        ('iAmountPerTurn', a)]) for p, a in pairs])


def culture_doubling(n):
    return [('CommerceChangeDoubleTimes', commerce(0, 0, 1000))] if n else []


FI, FP, LP, LI, PM, CO, GA = ('TECH_HZ_FIGURINES', 'TECH_HZ_FRESCO_PAINTING', 'TECH_HZ_LANDSCAPE_PAINTING',
                              'TECH_HZ_LITHOGRAPHY', 'TECH_HZ_PUBLIC_MUSEUMS', 'TECH_HZ_COMICS', 'TECH_HZ_GENERATIVE_ART')
MARKETS = ['BUILDING_STORAGE_PIT', 'BUILDING_GRANARY', 'BUILDING_MODERN_GRANARY', 'BUILDING_BARTER_POST',
           'BUILDING_TRADING_POST', 'BUILDING_SHOPPING_DISTRICT']          # the live craft-workshop gate (Boneworker, Mask Carver)
SHOPS = ['BUILDING_TRADING_POST', 'BUILDING_SHOPPING_DISTRICT']            # Printer's Workshop, Portrait Painter
KILNS = ['BUILDING_POTTERS_HUT', 'BUILDING_POTTERS_WORKSHOP', 'BUILDING_FACTORY_POTTERY']   # Terracotta Workshop's list
COPPER = ['BONUS_COPPER_ORE', 'BONUS_COPPER_INGOTS', 'BONUS_COPPER_WARES']

# ====================================================================================== THE TABLE
# ---------------------------------------------------------------- technologies
# type: (advisor, flavors, effect, quote_source, pedia, quote, strategy, icon brief)
TECHS = {}
TECHS[FI] = (
    'ADVISOR_CULTURE', 'FLAVOR_CULTURE:5;FLAVOR_RELIGION:3;FLAVOR_GROWTH:1', 'bGoodyTech:1',
    'Ovid, Metamorphoses I.87-88, trans. Brookes More (Boston: Cornhill, 1922), Perseus Digital Library '
    '(Perseus:text:1999.02.0028, book 1, card 76)',
    "About forty thousand years ago, in the caves of the Swabian Jura in southern Germany, people of the Aurignacian "
    "culture carved small figures from mammoth ivory with flint tools: horses, cave lions and bison, and at Hohle Fels "
    "a woman only six centimetres tall, found in 2008 and the oldest undisputed image of a human being. From the cave of "
    "Hohlenstein-Stadel came the Lion-man, a figure about thirty centimetres high with the head of a cave lion on a human "
    "body, found in fragments in 1939 and pieced together over the following decades. Around 29,000 years ago the "
    "people of Dolni Vestonice in Moravia modelled women and animals in clay and fired them in their hearths, making the "
    "oldest known ceramics long before anyone fired a pot. The skills were those of Bone Working, but the figures fed "
    "nobody. A being that never walked the earth, carved with such patience, is an early sign of the beliefs of Animism.",
    '"...and so it was that shapeless clay put on the form of man till then unknown to earth." - Ovid',
    "Figurines brings the Mammoth Ivory Carver, whose small works give culture to a city that has ivory, and leads on to "
    "Animism.",
    'A small carved ivory figure of a standing man with the head of a cave lion, creamy white with fine scratched lines, '
    'on a dark brown cave-rock ground. Ivory, umber and a touch of red ochre.')
TECHS[FP] = (
    'ADVISOR_CULTURE', 'FLAVOR_CULTURE:6;FLAVOR_RELIGION:2;FLAVOR_GOLD:1', '',
    'Giorgio Vasari, Introduction to the Lives (1550/1568), Of Painting, chapter V (XIX), section 81, trans. Louisa S. '
    'Maclehose, Vasari on Technique (London: Dent, 1907) (Project Gutenberg ebook 73397)',
    "In true fresco the painter works on lime plaster while it is still wet. The pigments, ground in water, sink into "
    "the surface, and as the lime takes up carbon dioxide from the air and sets, the colour becomes part of the wall. "
    "Only as much plaster is laid each morning as can be painted before it dries: the day's work that Italian painters "
    "called the giornata. Lime Mortar supplied the plaster and the colour-makers of Dyeing the pigments. The oldest "
    "frescoes of this kind are Minoan, from Crete and from Akrotiri on Thera, buried by a volcanic eruption around 1600 "
    "BC; Etruscan painters decorated the tombs of Tarquinia, and Roman painters the houses of Pompeii. The art returned "
    "in Italy: Giotto and his team covered the Arena Chapel in Padua with frescoes, completed around 1305, and "
    "Masaccio's Holy Trinity in Florence, of the 1420s, was one of the first monumental paintings built on linear "
    "perspective. Painted borders, spirals and rosettes framed every such wall and belong to the art of Ornamentation.",
    '"...painting on the wall is the most masterly and beautiful, because it consists in doing in a single day that '
    'which, in the other methods, may be retouched day after day..." - Giorgio Vasari',
    "Fresco Painting brings the Egyptian Blue Workshop, which supplies dye to your painters, and the wonder of Akrotiri; "
    "it opens the way to Ornamentation.",
    'A wet plaster wall half painted: a bright blue swallow and a red lily on fresh white plaster, a broad brush beside '
    'it. Lime white, ochre red and Egyptian blue.')
TECHS[LP] = (
    'ADVISOR_CULTURE', 'FLAVOR_CULTURE:6;FLAVOR_GROWTH:2;FLAVOR_GOLD:1', '',
    'Guo Xi (c. 1020 - c. 1090), Linquan Gaozhi (The Lofty Message of Forests and Streams), in the translation quoted '
    'by Rene Grousset, The Rise and Splendour of the Chinese Empire, p. 195 (as given in English Wikipedia, Guo Xi)',
    "For centuries mountains and rivers were only the background of pictures. In China they became the subject itself. "
    "The decisive turn to monochrome landscape is credited to the Tang poet-painter Wang Wei, and under the Song dynasty "
    "painters such as Fan Kuan, around the year 1000, and Guo Xi, whose Early Spring is dated 1072, made great hanging "
    "scrolls of peaks, mist and streams in which travellers are tiny figures. In East Asia this mountain-and-water "
    "painting became the most honoured form of visual art. Europe came to it later. Painters trained in Perspective "
    "set ever deeper views behind their figures, Joachim Patinir made panoramic world landscapes in the early 1500s, "
    "and the Dutch of the 1600s painted woods, dunes and skies for ordinary houses. Turner and Caspar David Friedrich "
    "made landscape a voice of Romanticism. In 1871 Thomas Moran joined a survey expedition to the Yellowstone country, "
    "and his paintings helped persuade the President and Congress to protect it, an early step of Wildlife "
    "Conservation.",
    '"The mountains in spring are light and seductive as if smiling... the mountains in winter are sad and tranquil as '
    'if sleeping." - Guo Xi',
    "Landscape Painting opens the Scroll Painters' Studio, a source of culture with room for an artist, and the scroll "
    "Travelers among Mountains and Streams; it leads to Romanticism and Wildlife Conservation.",
    'A tall Chinese hanging scroll partly unrolled, showing a misty ink mountain peak above a stream. Black ink, pale '
    'silk beige and a red seal.')
TECHS[LI] = (
    'ADVISOR_ECONOMY', 'FLAVOR_GOLD:4;FLAVOR_CULTURE:4;FLAVOR_SCIENCE:3', '',
    'Alois Senefelder, The Invention of Lithography, trans. J. W. Muller (New York: Fuchs and Lang, 1911), section I, '
    'part III, on his progress in colour printing since 1809 (Project Gutenberg ebook 40924)',
    "Lithography, printing from stone, rests on a piece of Chemistry: grease and water repel each other. In Munich in "
    "the 1790s the playwright Alois Senefelder, too poor to have his plays printed, experimented with writing in a "
    "greasy ink on slabs of fine limestone from the quarries of Solnhofen. From 1796 he and his partners printed music "
    "this way, and by 1799 he had a purely chemical method in which the drawn lines take the ink and the wetted stone "
    "around them refuses it. An artist could now draw straight onto the printing surface with crayon or pen. Surveying "
    "offices across Europe printed their maps from stone, Delacroix and Gericault drew on it in the 1820s, and in 1837 "
    "Godefroy Engelmann introduced chromolithography, printing in colour from several stones. Later in the century the "
    "colour posters of Jules Cheret covered the walls of Paris. Nicephore Niepce began his experiments with "
    "light-sensitive coatings because of his interest in lithography; in 1822 he fixed a copy of an engraving by the "
    "action of light, a first step towards Photography.",
    '"...I can also produce pictures quite similar to oil paintings, so that nobody can discover that they have been '
    'printed, because they possess all the distinguishing points of paintings." - Alois Senefelder',
    "Lithography brings the Lithographic Press and the Poster Printer, which earn gold and culture from pictures in "
    "print; it leads to Photography.",
    'A thick grey slab of limestone with a mirror-image drawing in black crayon on its smooth face and an ink roller '
    'lying across it. Stone grey, black and warm brown.')
TECHS[PM] = (
    'ADVISOR_CULTURE', 'FLAVOR_CULTURE:7;FLAVOR_SCIENCE:4', '',
    'Sir Joshua Reynolds, Discourse VI, delivered to the students of the Royal Academy on 10 December 1774, in The Works '
    'of Sir Joshua Reynolds, 4th ed. (1809), vol. 1, pp. 157-158 (as given by Wikiquote, Joshua Reynolds)',
    "Princes, churches and scholars had always kept treasures; the public museum opened them to everyone. In 1471 Pope "
    "Sixtus IV gave a group of ancient bronzes to the people of Rome, and in 1734 Clement XII opened the Capitoline "
    "collections to the public. The Ashmolean in Oxford, built for the cabinet of curiosities that Elias Ashmole gave "
    "the university, opened in 1683. In 1753 Parliament bought the collection of the physician Hans Sloane and founded "
    "the British Museum, belonging to neither church nor king; it opened in 1759. On 10 August 1793 revolutionary Paris "
    "opened the Louvre with 537 paintings, most of them from the royal collections. Scientific Expeditions filled the "
    "new halls with plants, animals and antiquities, and museums sent out expeditions in their turn. Before long the "
    "visitors themselves became a subject of study: Gustav Fechner, a founder of experimental Psychology, measured the "
    "sizes of paintings to learn which shapes please the eye, and his Vorschule der Aesthetik of 1876 began the "
    "experimental study of taste.",
    '"The mind is but a barren soil; a soil which is soon exhausted, and will produce no crop, or only one, unless it be '
    'continually fertilized and enriched with foreign matter." - Joshua Reynolds',
    "Public Museums brings the Plaster Cast Gallery, the British Museum and the Royal Academy of Arts, the capstone of "
    "the Brush; it leads to Psychology.",
    'A classical museum facade with a triangular pediment and columns, its great door open and a gilt picture frame '
    'visible inside. Marble white, gold and deep red.')
TECHS[CO] = (
    'ADVISOR_CULTURE', 'FLAVOR_CULTURE:5;FLAVOR_GOLD:4;FLAVOR_GROWTH:1', '',
    'Rodolphe Topffer, preface to Histoire de M. Jabot (Geneva, 1833); French text as quoted in French Wikipedia, '
    'Rodolphe Topffer (two citations); English translation by the batch author',
    "A comic tells a story in a sequence of drawings joined with words. The Genevan schoolmaster Rodolphe Topffer drew "
    "such picture stories for his pupils from 1827; persuaded by Goethe, he published them from 1833, printed by "
    "autography, a form of lithography. The mass newspapers of New York made comics a habit: Richard Outcault's Yellow "
    "Kid, from 1895 to 1898, spoke in the word balloons that later strips copied, and from 1905 Winsor McCay's Little "
    "Nemo in Slumberland filled whole Sunday pages with dreams. McCay also drew on stage in the vaudeville houses of "
    "Variety Theatre, and in 1914 his animated Gertie the Dinosaur performed tricks at his command as part of his act. "
    "Comic books followed in the 1930s, and in postwar Japan Osamu Tezuka, beginning with New Treasure Island in 1947, "
    "turned manga into long stories drawn like films. In the 1960s painters such as Roy Lichtenstein enlarged comic "
    "panels onto canvas, and the comic strip became a source of Pop Art.",
    '"The drawings, without this text, would have only an obscure meaning; the text, without the drawings, would mean '
    'nothing." - Rodolphe Topffer',
    "Comics brings the Comic Book Publisher and the Manga Studio, which add gold, culture and room for artists; it leads "
    "to Pop Art.",
    'A single comic panel with a black frame: a cheerful drawn face and a white speech balloon with a red exclamation '
    'mark. Primary red, yellow and black on white.')
TECHS[GA] = (
    'ADVISOR_CULTURE', 'FLAVOR_CULTURE:6;FLAVOR_SCIENCE:5', '',
    'Ada Lovelace, Notes by the Translator, Note G, in Sketch of the Analytical Engine invented by Charles Babbage, '
    'Scientific Memoirs, ed. Richard Taylor, vol. 3 (1843) (as given by Wikiquote, Ada Lovelace)',
    "Generative art is made by a system - a set of rules, a program, a machine - that the artist sets going and lets "
    "work. In February 1965 the mathematician Georg Nees showed drawings made by a computer and a flatbed plotter at the "
    "Technische Hochschule in Stuttgart; two months later the Howard Wise Gallery in New York showed computer-generated "
    "pictures by researchers of Bell Telephone Laboratories, and in 1968 the exhibition Cybernetic Serendipity in London "
    "brought such work to a large public. From 1968 the painter Harold Cohen spent nearly fifty years teaching a "
    "program, AARON, to draw on its own. Machine Learning changed the method: generative adversarial networks were "
    "described in 2014, and in 2022 text-to-image models began to turn a sentence into a picture in seconds. Who is the "
    "author of such a picture, and whether a program may learn from artists' work without their leave, became questions "
    "for copyright offices and courts. Pictures generated as fast as a viewer moves can also be laid over the real "
    "world, the work of Augmented Reality.",
    '"The Analytical Engine has no pretensions whatever to originate any thing. It can do whatever we know how to order '
    'it to perform." - Ada Lovelace',
    "Generative Art brings the Generative Art Studio and the wonder Cybernetic Serendipity, where research and culture "
    "meet; it leads to Augmented Reality.",
    'A pen plotter arm drawing a dense pattern of overlapping arcs on white paper, the lines shading from blue to '
    'magenta. White, electric blue and magenta.')

# ---------------------------------------------------------------- buildings
# key = Type without BUILDING_; kind REG / NW / WW; sizes = iCost Size/Count/Materials/Complexity
SPEC = []


def B(**k):
    SPEC.append(k)


# ------------------------------------------------------------------ Figurines (Prehistoric, cost column 9)
B(key='HZ_MAMMOTH_IVORY_CARVER', kind='REG', name='Mammoth Ivory Carver', tech=FI, adv='ADVISOR_CULTURE',
  sizes=(1, 1, 1, 1), obsolete='TECH_WILDLIFE_CONSERVATION',
  gates=[('Bonus', 'BONUS_IVORY'), ('PrereqOrBuildings', blist(MARKETS))],
  eff=[('CommerceChanges', commerce(1, 0, 2))], props=[], flav=[('CULTURE', 4), ('GOLD', 2)],
  summary='+1 gold, +2 culture; needs Ivory and a storage pit or market; obsolete with Wildlife Conservation',
  pedia="The hunters of the last Ice Age had one fine carving material in plenty: the tusks of mammoths, which they "
        "seem to have gathered from animals that had died rather than hunted. In the caves of the Swabian Jura, people of the "
        "Aurignacian culture cut the ivory with flint tools into beads and pendants and into small animals and people. "
        "At Vogelherd, where an amateur archaeologist noticed flint flakes in a badger's den in 1931, the excavators "
        "found among others a horse with a proudly curved neck, cave lions and a bison. Six of these caves were made a "
        "World Heritage Site in 2017 as the home of some of the oldest figurative art and the oldest musical "
        "instruments in the world. Carving ivory remained the craft of great workshops for thousands of years after the "
        "mammoths had gone, until the killing of elephants for their tusks led to international bans on the trade.",
  strategy="Small carved figures earn this city culture and a little gold. It needs ivory and a place to store or "
           "trade goods, and the craft fades once your people turn to Wildlife Conservation.",
  icon='A carved ivory horse with a curved neck held in a hand, a flint blade and a few ivory shavings beside it. '
       'Creamy ivory, flint grey and skin brown.',
  splash=None)

# ------------------------------------------------------------------ Fresco Painting (Ancient, cost column 26)
B(key='HZ_EGYPTIAN_BLUE_WORKSHOP', kind='REG', name='Egyptian Blue Workshop', tech=FP, adv='ADVISOR_CULTURE',
  sizes=(1, 1, 1, 1),
  gates=[('Bonus', 'BONUS_SAND'), ('PrereqBonuses', bonuses(COPPER)), ('PrereqOrBuildings', blist(KILNS))],
  eff=[('CommerceChanges', commerce(1, 0, 1)), ('ExtraFreeBonuses', free_bonus('BONUS_DYE'))],
  props=[('AIR_POLLUTION', 1)], flav=[('CULTURE', 4), ('GOLD', 2)],
  summary='+1 gold, +1 culture, provides Dye, +1 air pollution; needs Sand, copper and a potter\'s kiln',
  pedia="Egyptian blue is the oldest known artificial pigment, a calcium copper silicate made by heating quartz sand, "
        "a copper compound, lime and a little natron or plant ash in a furnace for several hours. It was already in "
        "use in Egypt before 3000 BC and spread with the painters of the Bronze Age; on the walls of Minoan Crete it "
        "became a favourite background, and analyses of the wall paintings of Akrotiri found it there too. The Roman "
        "architect Vitruvius describes the mixture being shaped into small balls and fired, and says that a man named "
        "Vestorius began to make it at Puteoli near Naples. After the fourth century AD the secret of its making was "
        "lost. Humphry Davy analysed it in 1815, and today it is traced by its strong infrared glow, which betrays "
        "faint blue on objects that look unpainted to the eye.",
  strategy="A colour works that turns sand and copper into blue pigment: it supplies dye to your painters and adds a "
           "little culture and gold. It needs sand, copper and a potter's kiln, and its furnace dirties the air.",
  icon='A small heap of brilliant blue pigment balls in a clay bowl beside a little furnace mouth glowing orange. '
       'Egyptian blue, terracotta and orange.',
  splash=None)

B(key='HZ_AKROTIRI', kind='WW', name='Akrotiri', tech=FP, adv='ADVISOR_CULTURE',
  sizes=(2, 0, 1, 2),
  gates=[('bWater', 1), pop_once(4),
         ('PrereqOrBuildings', blist(['BUILDING_HZ_EGYPTIAN_BLUE_WORKSHOP', 'BUILDING_FRESCO_MURAL']))],
  eff=[('CommerceChanges', commerce(0, 0, 4))] + culture_doubling(1) +
      [('BuildingHappinessChanges', bhappy([('BUILDING_FRESCO_MURAL', 1)]))],
  gp=('UNIT_ARTIST', 2), props=[('TOURISM', 3)], flav=[('CULTURE', 6), ('GROWTH', 2)], nuke=True,
  summary='+4 culture (doubles), +1 happy in every city with a Fresco Mural, Great Artist points, tourism 3; coastal, '
          'pop 4, an Egyptian Blue Workshop or a Fresco Mural',
  pedia="Around 1600 BC an eruption of the volcano of Thera, one of the largest of the last ten thousand years, buried "
        "the Bronze Age town of Akrotiri under pumice and ash. Its people had left in time: no bodies have been found, "
        "and only a single gold object, hidden beneath a floor. What they left was a town of streets and drains and "
        "houses of two and three storeys, and on their walls the finest Aegean paintings to survive, laid on lime "
        "plaster in the Minoan manner. Excavation began in 1967 under Spyridon Marinatos. A room of spring flowers and "
        "swallows was found in 1970 still standing where it had been painted; elsewhere two boys box with gloved hands, "
        "a fisherman carries his catch and blue monkeys climb among rocks. Many of the paintings are shown today in the "
        "Museum of Prehistoric Thera.",
  strategy="The painted town of Thera spreads delight in wall painting: every city with a Fresco Mural is happier, "
           "and this city gains lasting culture and Great Artists. It needs a coast and an Egyptian Blue Workshop or a "
           "Fresco Mural.",
  icon='A fresco fragment of two swallows flying above red lilies on yellow rocks, its edges broken. Ochre, red, '
       'blue-black and plaster white.',
  splash='A sunny Bronze Age room in Akrotiri on Thera: walls covered from floor to ceiling with a fresco of red lilies '
         'on coloured volcanic rocks and swallows darting in pairs, a painter on a low stool adding a blue line to wet '
         'plaster, pots of pigment at her feet. Through a doorway, flat-roofed stone houses step down to a harbour and '
         'the volcano smokes faintly over the sea. Warm ochre, red, Egyptian blue and white.')

# ------------------------------------------------------------------ Landscape Painting (Medieval, cost column 48)
B(key='HZ_SCROLL_PAINTERS_STUDIO', kind='REG', name="Scroll Painters' Studio", tech=LP, adv='ADVISOR_CULTURE',
  sizes=(1, 1, 1, 1),
  gates=[('PrereqBonuses', bonuses(['BONUS_PAPER', 'BONUS_SILK']))],
  eff=[('CommerceChanges', commerce(0, 0, 3)), ('SpecialistCounts', specialists([('SPECIALIST_ARTIST', 1)]))],
  props=[('EDUCATION', 2)], flav=[('CULTURE', 5)],
  summary='+3 culture, 1 Artist slot, +2 education; needs Paper or Silk',
  pedia="Chinese landscapes were painted with brush and ink on silk or paper and mounted as hanging scrolls, to be "
        "shown and rolled up again, or as handscrolls that were unrolled section by section like a journey. Chinese "
        "taste valued the painting of the scholar-gentleman, often a poet as well, above the work of professionals. "
        "The son of Guo Xi described how his father began: on days when he was going to paint, he sat at a clean table "
        "by a bright window, burning incense to right and left; he chose the finest brushes and the most exquisite ink, "
        "washed his hands and cleaned the ink-stone as if expecting a visitor of rank, and waited until his mind was "
        "calm and undisturbed. Finished scrolls passed from owner to owner, and each collector added a red seal or a "
        "poem of his own, so that a famous painting carries the record of everyone who loved it.",
  strategy="A quiet studio of brush and ink adds culture, a place for an artist and a little learning. It needs paper "
           "or silk, and several of them are needed for the Royal Academy of Arts.",
  icon='A low table by a window with an ink-stone, a brush resting on a stand and a half-painted scroll of misty '
       'mountains. Black ink, pale silk and red lacquer.',
  splash=None)

B(key='HZ_FAN_KUAN_TRAVELERS', kind='WW', name='Travelers among Mountains and Streams', tech=LP, adv='ADVISOR_CULTURE',
  sizes=(2, 0, 1, 2),
  gates=[('iPrereqPopulation', 6), ('PrereqInCityBuildings', blist(['BUILDING_HZ_SCROLL_PAINTERS_STUDIO']))],
  eff=[('CommerceChanges', commerce(0, 0, 5))] + culture_doubling(1) +
      [('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_LANDSCAPE_PAINTERS_COLONY', (0, 0, 2))]))],
  gp=('UNIT_ARTIST', 2), props=[('TOURISM', 3), ('EDUCATION', 5)], flav=[('CULTURE', 7)], nuke=True,
  summary="+5 culture (doubles), every Landscape Painters' Colony +2 culture, Great Artist points; needs pop 6 and a "
          "Scroll Painters' Studio",
  pedia="Fan Kuan, who lived from about 960 to about 1030 in the early Song dynasty, left one great work that is "
        "certainly his, perhaps his only surviving picture: a hanging scroll in ink and light colour on silk, about two "
        "metres high, now in the National Palace Museum in Taipei. A towering central peak fills the upper half like a "
        "wall. Below it, set off by a band of mist, the foreground is drawn at eye level in crisp strokes: jutting "
        "boulders, tough scrub trees, a temple in the forest on the cliff and a mule train coming down the road, its "
        "travellers small before the mountain. Near, middle and far are set in three planes. Later Chinese painters "
        "returned to it again and again as the ideal of the monumental landscape. Its half-hidden signature was "
        "rediscovered only in 1958.",
  strategy="The model of every monumental landscape brings lasting culture and Great Artists to this city, and every "
           "Landscape Painters' Colony you own earns more culture. It needs a Scroll Painters' Studio.",
  icon='A towering grey-green ink mountain peak above a band of white mist, with a tiny line of mules on a road '
       'below. Ink black, silk beige and muted green.',
  splash='A great Song dynasty hanging scroll seen whole: a sheer, dark mountain rising to the top edge, a thin '
         'waterfall on its flank, mist at its foot, and in the foreground boulders, twisted trees and a mule train '
         'with two travellers on a road by a stream. The scroll hangs in a quiet hall with lattice windows, a scholar '
         'in a dark robe standing before it with hands folded. Ink black, warm silk, muted greens and one red seal.')

# ------------------------------------------------------------------ Lithography (Renaissance, cost column 57)
B(key='HZ_LITHOGRAPHIC_PRESS', kind='REG', name='Lithographic Press', tech=LI, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1),
  gates=[('Bonus', 'BONUS_PAPER'), ('PrereqOrBuildings', blist(SHOPS))],
  eff=[('CommerceChanges', commerce(2, 1, 2))], props=[('EDUCATION', 3)], flav=[('GOLD', 4), ('CULTURE', 3)],
  summary='+2 gold, +1 research, +2 culture, +3 education; needs Paper and a Trading Post or Shopping District',
  pedia="A lithographic printing shop kept its stones in racks: thick slabs of fine-grained limestone, most of them "
        "from the quarries around Solnhofen in Bavaria, where lithographic stone is still cut today. The same quarries "
        "yielded the fossil bird Archaeopteryx, whose species name lithographica recalls the trade. The draughtsman "
        "drew on the smooth stone in mirror image with a greasy crayon or ink. The printer then washed the stone with "
        "gum arabic weakly acidified with nitric acid, kept it wet, and rolled on an oily ink that clung only to the "
        "drawing, and the stone and a sheet of paper passed together through the press. Because the image was drawn "
        "rather than cut, a lithograph could copy the softest shading. From 1809 Senefelder served as inspector of a "
        "Lithographic Institute in Munich that printed for the land survey, and similar institutes followed in "
        "Berlin, Paris, London and Vienna.",
  strategy="Maps, music and pictures printed from stone earn this city gold and culture and raise its learning. It "
           "needs paper and a place of trade, and several are needed for the Royal Academy of Arts.",
  icon='A heavy stone slab on a wooden press bed with a mirror-written map drawn on it and a leather ink roller. '
       'Limestone grey, black ink and oak brown.',
  splash=None)

B(key='HZ_POSTER_PRINTER', kind='REG', name='Poster Printer', tech=LI, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1),
  gates=[('Bonus', 'BONUS_DYE'), ('PrereqInCityBuildings', blist(['BUILDING_HZ_LITHOGRAPHIC_PRESS']))],
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(3, 0, 1)), ('CommerceModifiers', commerce(1))],
  props=[('TOURISM', 1)], flav=[('GOLD', 5), ('CULTURE', 2)],
  summary='+1 happy, +3 gold, +1 culture, +1 percent gold, tourism 1; needs Dye and a Lithographic Press',
  pedia="Colour lithography turned the street into a picture gallery. Jules Cheret trained in lithography in London "
        "from 1859 to 1866 and, back in Paris, made vivid posters for cabarets, music halls and theatres, with bold "
        "colours and laughing figures printed from several stones; he has been called the father of the modern poster. "
        "In 1884 the collector Ernest Maindron wrote the first essay on the illustrated poster, and from 1895 Cheret "
        "published reduced copies of the best posters of nearly a hundred Paris artists. A new generation followed "
        "him: Henri de Toulouse-Lautrec drew posters for the Moulin Rouge, and Alphonse Mucha made his name with "
        "posters for the actress Sarah Bernhardt. The poster was advertising, but collectors soon sought it out as art, "
        "and the best of them now hang in museums.",
  strategy="Colour posters brighten the streets and sell the shows: this city is a little happier, earns more gold "
           "and draws visitors. It needs dye and a Lithographic Press.",
  icon='A tall colour poster on a Paris wall: a laughing dancer in a swirling yellow skirt above big red lettering '
       'without readable words. Yellow, red and night blue.',
  splash=None)

# ------------------------------------------------------------------ Public Museums (Renaissance, cost column 60)
B(key='HZ_PLASTER_CAST_GALLERY', kind='REG', name='Plaster Cast Gallery', tech=PM, adv='ADVISOR_CULTURE',
  sizes=(1, 1, 1, 1),
  gates=[('PrereqOrBuildings', blist(['BUILDING_MUSEUM', 'BUILDING_ART_GALLERY']))],
  eff=[('iGreatPeopleRateModifier', 10), ('CommerceChanges', commerce(0, 0, 3))],
  props=[('EDUCATION', 5)], flav=[('CULTURE', 5), ('SCIENCE', 2)],
  summary='+3 culture, +10 percent Great People birth rate, +5 education; needs a Museum or an Art Gallery',
  pedia="Few people could travel to Rome or Florence, so from the sixteenth century collectors brought the masterpieces "
        "home in plaster: the sculptor Leone Leoni gathered in Milan as many of the most celebrated works, antique and "
        "modern, as he could obtain. In the nineteenth century cast collections became public institutions in Paris, "
        "Berlin, Vienna and London, and academies taught their students to draw from casts before they drew from life. "
        "At the Paris Exhibition of 1867 fifteen European princes signed a convention to exchange reproductions of the "
        "finest works of art each country possessed, and in July 1873 the museum at South Kensington in London, today "
        "the Victoria and Albert Museum, opened its Architectural Courts, where a full-size copy of Trajan's Column was "
        "assembled. Some of these casts are now better preserved than the originals, which pollution has worn since, "
        "and a few are the only record of works that have been lost.",
  strategy="Copies of the world's great sculptures teach the young artists of this city: its culture and learning "
           "rise, and its Great People are born sooner. It needs a Museum or an Art Gallery.",
  icon='A white plaster cast of a classical head on a plinth, a student\'s drawing board with a charcoal sketch of it '
       'leaning against the base. Plaster white, charcoal grey and warm brown.',
  splash=None)

B(key='HZ_BRITISH_MUSEUM', kind='WW', name='British Museum', tech=PM, adv='ADVISOR_CULTURE',
  sizes=(3, 0, 2, 1),
  gates=[pop_once(8), ('PrereqInCityBuildings', blist(['BUILDING_MUSEUM']))],
  eff=[('CommerceChanges', commerce(0, 5, 5))] + culture_doubling(1) +
      [('BuildingHappinessChanges', bhappy([('BUILDING_MUSEUM', 1)]))],
  gp=('UNIT_SCIENTIST', 2), props=[('EDUCATION', 15), ('TOURISM', 6)], flav=[('CULTURE', 6), ('SCIENCE', 5)], nuke=True,
  summary='+5 research, +5 culture (doubles), +1 happy in every city with a Museum, Great Scientist points, education '
          '15, tourism 6; needs pop 8 and a Museum',
  pedia="When the physician Sir Hans Sloane died in 1753 he left his collection of some 71,000 objects, from printed "
        "books, manuscripts and dried plants to prints, drawings and antiquities from Egypt to the Americas, to the "
        "nation for 20,000 pounds. Parliament accepted, joined it with two great libraries and founded the British "
        "Museum: the first public national museum, belonging to neither church nor king, open to the public and meant "
        "to collect everything. Its galleries and reading room opened in Montagu House in Bloomsbury on 15 January "
        "1759. The Rosetta Stone arrived in 1802. Robert Smirke's Greek Revival building rose around the old house "
        "from 1823, and the Round Reading Room, under a dome 43 metres across, opened in 1857. The natural history "
        "collections later moved to South Kensington and the library left in the late 1990s, and some of its "
        "best-known pieces are the subject of long disputes over their return.",
  strategy="A museum of the whole world makes every city with a Museum happier, and brings research, lasting culture, "
           "learning and Great Scientists to this one. It needs a Museum.",
  icon='The Greek Revival front of the British Museum with its row of Ionic columns and sculpted pediment. Portland '
       'stone white, grey shadow and a blue sky.',
  splash='Bloomsbury in the 1850s: the long colonnade and sculpted pediment of the British Museum in pale stone, '
         'visitors in top hats and crinolines climbing the steps. Inside, glimpsed through the great door, a huge '
         'Egyptian head of granite and the domed Round Reading Room with readers at radial desks. Pale stone, '
         'gaslight gold, granite red.')

B(key='HZ_CAPSTONE_BRUSH', kind='NW', name='Royal Academy of Arts', tech=PM, adv='ADVISOR_CULTURE',
  sizes=(1, 0, 0, 1),
  gates=[('PrereqAmountBuildings', amount([('BUILDING_HZ_SCROLL_PAINTERS_STUDIO', 2),
                                           ('BUILDING_HZ_LITHOGRAPHIC_PRESS', 2)]))],
  eff=[('CommerceChanges', commerce(0, 0, 4)),
       ('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_SCROLL_PAINTERS_STUDIO', (0, 0, 1)),
                                               ('BUILDING_HZ_LITHOGRAPHIC_PRESS', (1, 0, 1))]))],
  gp=('UNIT_ARTIST', 1), props=[('EDUCATION', 10)], flav=[('CULTURE', 6), ('GOLD', 2)], nuke=False, capstone=True,
  summary="capstone: every Scroll Painters' Studio +1 culture, every Lithographic Press +1 gold +1 culture; +4 culture, "
          "education 10, Great Artist points, tradition promotion; needs 2 Scroll Painters' Studios and 2 "
          "Lithographic Presses",
  pedia="In 1768 a group of artists led by the architect William Chambers won the support of King George III, and on "
        "10 December he signed the instrument that founded the Royal Academy of Arts with 34 founding members, among "
        "them Thomas Gainsborough and two women, the painters Angelica Kauffman and Mary Moser. Joshua Reynolds was its "
        "first President, and his fifteen Discourses to the students, given between 1769 and 1790, taught the copying "
        "of the old masters and drawing from casts. The first exhibition opened on 25 April 1769 with 136 works; open "
        "to any artist who submits, it has been held every year since without a break. The Academy Schools, the "
        "oldest art school in Britain and free to their students, trained Turner, Constable and Blake. Every new "
        "Academician gives a Diploma Work to the collection, and the Academy receives no money from the state.",
  strategy="The academy that crowns the Brush: every Scroll Painters' Studio and Lithographic Press in your realm "
           "earns more, units trained here carry the Tradition of the Brush, and it raises learning and Great Artists. "
           "A National Wonder.",
  icon='A heraldic shield with a painter\'s palette and brushes under a royal crown, framed by a laurel wreath. Gold, '
       'crimson and black.',
  splash='The Great Room of the Royal Academy at Somerset House on the opening day of the annual exhibition in the '
         '1780s: paintings hung frame to frame from floor to high skylit ceiling, a crowd of visitors in powdered wigs '
         'and wide hats craning upward, an academician in a dark coat pointing out a landscape to a young student with '
         'a sketchbook. Warm gold frames, crimson walls and soft skylight.')

# ------------------------------------------------------------------ Comics (Industrial, cost column 70)
B(key='HZ_COMIC_BOOK_PUBLISHER', kind='REG', name='Comic Book Publisher', tech=CO, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1),
  gates=[('Bonus', 'BONUS_PAPER'), ('PrereqOrBuildings', blist(SHOPS))],
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(3, 0, 2))], props=[('EDUCATION', 2)],
  flav=[('GOLD', 5), ('CULTURE', 3)],
  summary='+1 happy, +3 gold, +2 culture, +2 education; needs Paper and a Trading Post or Shopping District',
  pedia="The first modern American comic book, released in 1933, simply reprinted newspaper strips, but within a few "
        "years publishers in New York were buying new stories for the format, and the debut of a costumed hero in 1938 "
        "began what collectors call the Golden Age. Each page passed through many hands: a writer developed the story, "
        "a penciller laid out the panels, an inker went over the pencil lines, and a letterer filled the balloons. In "
        "Britain two weekly children's comics of the 1930s each sold about two million copies a week by 1950. Success "
        "brought alarm: in 1954 a psychiatrist's book blamed comic books for juvenile delinquency, and a committee of "
        "the United States Senate investigated the industry. Children went on reading them, trading them and reading "
        "them to pieces.",
  strategy="Cheap picture stories sell well and cheer young readers: this city gains gold, culture, happiness and a "
           "little learning. It needs paper and a place of trade.",
  icon='A stack of bright comic books with bold coloured covers, the top one showing a cartoon figure in mid-leap. '
       'Primary colours on newsprint cream.',
  splash=None)

B(key='HZ_MANGA_STUDIO', kind='REG', name='Manga Studio', tech=CO, adv='ADVISOR_CULTURE',
  sizes=(1, 1, 1, 1),
  gates=[('PrereqInCityBuildings', blist(['BUILDING_HZ_COMIC_BOOK_PUBLISHER']))],
  eff=[('CommerceChanges', commerce(0, 0, 3)), ('SpecialistCounts', specialists([('SPECIALIST_ARTIST', 2)]))],
  props=[], flav=[('CULTURE', 5)],
  summary='+3 culture, 2 Artist slots; needs a Comic Book Publisher',
  pedia="Manga are usually drawn in black and white and serialised chapter by chapter in thick magazines, then "
        "collected as books, so a popular artist must deliver pages without pause. The working studio grew up to meet "
        "that pace. Its model is often traced to Tokiwa-so, a plain two-storey wooden apartment house in Toshima, "
        "Tokyo, with no baths and only cold-water sinks, where Osamu Tezuka lived in 1953 and 1954. When he moved out "
        "he passed his room to the young pair who signed as Fujiko Fujio, and they in turn offered rooms to other "
        "beginners, so that for a few years the house held a whole generation of cartoonists working side by side. "
        "The house was pulled down in 1982. By 1995 Japan bought about 1.9 billion manga books and magazines a year.",
  strategy="A studio of cartoonists and their assistants adds culture and places for two artists. It needs a Comic "
           "Book Publisher in the city.",
  icon='A drawing desk under a lamp with a half-inked black and white manga page, nibs, a pot of ink and screentone '
       'sheets. Black, white and warm lamp yellow.',
  splash=None)

# ------------------------------------------------------------------ Generative Art (Information, cost column 93)
B(key='HZ_GENERATIVE_ART_STUDIO', kind='REG', name='Generative Art Studio', tech=GA, adv='ADVISOR_CULTURE',
  sizes=(1, 1, 1, 1),
  gates=[('bPrereqPower', 1), ('Bonus', 'BONUS_COMPUTERS')],
  eff=[('CommerceChanges', commerce(0, 3, 5)), ('SpecialistCounts', specialists([('SPECIALIST_ARTIST', 1)]))],
  props=[('EDUCATION', 5)], flav=[('CULTURE', 5), ('SCIENCE', 4)],
  summary='+3 research, +5 culture, 1 Artist slot, +5 education; needs power and Computers',
  pedia="A generative artist writes the rules and lets a machine carry them out, then chooses among the results. The "
        "first such studios were borrowed computing centres. In 1963 the mathematician Georg Nees helped his "
        "employer's data centre in Erlangen to buy a flatbed plotter, the Zuse Graphomat, and he wrote programs in "
        "ALGOL that drew arcs and lines placed by random numbers. He later said: \"There it was, the great temptation "
        "for me, for once not to represent something technical with this machine but rather something 'useless' - "
        "geometrical patterns.\" Plotters, then screens and printers, carried the work into art schools and "
        "private studios, and later artists trained neural networks on collections of images and generated pictures by "
        "the thousand to choose from. Such a studio looks much like a software office, with a large print or projection "
        "on the wall where the canvas used to be.",
  strategy="Artists who write programs add research, culture, learning and a place for an artist. It needs power and "
           "computers.",
  icon='A computer screen showing a swirl of generated coloured lines, and a pen plotter beside it drawing the same '
       'pattern on paper. Electric blue, magenta and grey.',
  splash=None)

B(key='HZ_CYBERNETIC_SERENDIPITY', kind='WW', name='Cybernetic Serendipity', tech=GA, adv='ADVISOR_CULTURE',
  sizes=(2, 0, 1, 2),
  gates=[('bPrereqPower', 1), ('iPrereqPopulation', 12),
         ('PrereqOrBuildings', blist(['BUILDING_HZ_GENERATIVE_ART_STUDIO', 'BUILDING_DIGITAL_ART_MUSEUM']))],
  eff=[('CommerceChanges', commerce(0, 6, 8)), ('CommerceModifiers', commerce(0, 0, 10)),
       ('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_GENERATIVE_ART_STUDIO', (0, 1, 2)),
                                               ('BUILDING_DIGITAL_ART_MUSEUM', (0, 1, 2))]))],
  gp=('UNIT_ARTIST', 2), props=[('TOURISM', 5), ('EDUCATION', 10)], flav=[('CULTURE', 6), ('SCIENCE', 5)], nuke=True,
  summary='+6 research, +8 culture, +10 percent culture, every Generative Art Studio and Digital Art Museum +1 research '
          '+2 culture, Great Artist points; needs pop 12, power and a Generative Art Studio or Digital Art Museum',
  pedia="Cybernetic Serendipity, shown at the Institute of Contemporary Arts in London from 2 August to 20 October "
        "1968, was the first great exhibition of art made with computers and machines. Visitors could sing or whistle "
        "a tune into a microphone and hear electronic equipment improvise music on it, join the conversation of Gordon "
        "Pask's large interacting mobiles, watch Edward Ihnatowicz's hydraulic ear turn toward their voices, meet Nam "
        "June Paik's robot and carry home patterns that drawing machines made for them. Computer programs wrote haiku "
        "and children's stories, a film from Bell Laboratories showed shapes turning in four dimensions, and plotters "
        "and oscilloscopes drew pictures. Time magazine counted 40,000 visitors, and other reports more. The show toured "
        "the United States in 1969, to Washington and to the newly opened Exploratorium in San Francisco, which later "
        "bought several pieces, and it gave the impulse for a British Computer Arts Society.",
  strategy="The first great show of computer art brings research and culture to this city and makes every Generative "
           "Art Studio and Digital Art Museum you own more productive; it trains Great Artists. It needs a Generative "
           "Art Studio or a Digital Art Museum.",
  icon='A spiral of ever smaller squares drawn in thin plotter lines, as on the poster of the exhibition. Black on '
       'white with one signal-orange square.',
  splash='London, August 1968: a white exhibition hall crowded with visitors in sixties clothes. Large abstract mobiles '
         'hang from the ceiling and turn toward one another, a hydraulic sculpture like a giant ear leans toward a '
         'laughing child, a small robot on wheels stands before a wall of plotter drawings, and a young woman whistles '
         'into a microphone beside racks of electronic equipment. White walls, chrome, signal orange and soft blue '
         'light.')

# ---------------------------------------------------------------- re-home proposals (verdicts: see notes_CB.md)
PROXY = 'rehome_check.py does not know round-8 technologies (exit 3); verdict by proxy: run against the live '
REHOME = [
    ('BUILDING_HZ_LION_MAN', 'building', 'TECH_SCRAPING', FI,
     'The Lion-man of Hohlenstein-Stadel IS the subject of Figurines (a carved ivory figure, about 40,000 years old). '
     + PROXY + 'TECH_PERSONAL_ADORNMENTS (cost column 9 = Figurines): VERDICT: SAFE-LATER (nothing stranded) (column 6 -> 9; '
     'it still obsoletes at Sculpture). Pack building (round 1, HP).'),
    ('BUILDING_VENUS_OF_WILLENDORF', 'building', 'TECH_CARVING', FI,
     'A Paleolithic figurine, the subject of Figurines. ' + PROXY + 'TECH_PERSONAL_ADORNMENTS (cost column 9): VERDICT: '
     'SAFE-LATER (nothing stranded) (column 7 -> 9; its AND tech Ritualism stays).'),
    ('BUILDING_FRESCO_MURAL', 'building', 'TECH_IDEOGRAMS', FP,
     'A fresco is the subject of Fresco Painting. ' + PROXY + 'TECH_SCULPTURE (cost column 26 = Fresco Painting): '
     'VERDICT: SAFE-LATER (nothing stranded) (column 20 -> 26; Cave Paintings, which it replaces, simply stays active '
     'longer).'),
    ('BUILDING_HZ_LANDSCAPE_PAINTERS_COLONY', 'building', 'TECH_OIL_PAINTING', LP,
     "A colony of landscape painters is the subject of Landscape Painting. " + PROXY + 'TECH_EDUCATION (cost column 48 = '
     'Landscape Painting): VERDICT: SAFE-EARLIER (column 51 -> 48). Pack building (round 1, AB).'),
    ('BUILDING_COMICBOOK_STORE', 'building', 'TECH_POP_ART', CO,
     'A shop for comic books is the subject of Comics. ' + PROXY + 'TECH_ANIMATION (cost column 70 = Comics): VERDICT: '
     'SAFE-EARLIER (column 78 -> 70).'),
    ('BUILDING_DIGITAL_ART_MUSEUM', 'building', 'TECH_DIGITIZATION', GA,
     'A museum of computer art; generative (computer) art is its subject. ' + PROXY + 'TECH_RAPID_PROTOTYPING (cost '
     'column 93 = Generative Art): VERDICT: SAFE-LATER (nothing stranded) (column 91 -> 93). Borderline: the '
     'coordinator may prefer to leave it.'),
]

# ---------------------------------------------------------------- great people names
GP = [
    ('UNIT_ARTIST', 'Wang Wei', 'Tang poet and painter, 699-759; the turn to monochrome landscape is credited to him'),
    ('UNIT_ARTIST', 'Fan Kuan', 'Song landscape painter, c. 960 - c. 1030; Travelers among Mountains and Streams'),
    ('UNIT_ARTIST', 'Guo Xi', 'Song court painter, c. 1020 - c. 1090; Early Spring (1072), The Lofty Message of Forests and Streams'),
    ('UNIT_GREAT_ENGINEER', 'Alois Senefelder', 'Bavarian playwright and inventor, 1771-1834; invented lithography (1796-1799)'),
    ('UNIT_ARTIST', 'Joshua Reynolds', 'English painter, 1723-1792; first President of the Royal Academy of Arts'),
    ('UNIT_ARTIST', 'Angelica Kauffman', 'Swiss painter, 1741-1807; founding member of the Royal Academy of Arts'),
    ('UNIT_DOCTOR', 'Hans Sloane', 'physician and collector, 1660-1753; his collection founded the British Museum'),
    ('UNIT_ARTIST', 'Rodolphe Topffer', 'Genevan teacher and cartoonist, 1799-1846; the first picture stories (1827-1846)'),
    ('UNIT_ARTIST', 'Winsor McCay', 'American cartoonist and animator, c. 1867/71-1934; Little Nemo, Gertie the Dinosaur'),
    ('UNIT_ARTIST', 'Mary Moser', 'English flower painter, 1744-1819; one of the two women among the founders of the Royal Academy of Arts (1768)'),
    ('UNIT_SCIENTIST', 'Georg Nees', 'German mathematician, 1926-2016; first exhibition of computer graphics (Stuttgart 1965)'),
    ('UNIT_ARTIST', 'Harold Cohen', 'British-American painter, 1928-2016; the drawing program AARON (from 1968)'),
]

HINTS = [
    "The Egyptian Blue Workshop supplies Dye, which Fresco Murals, Printer's Workshops and many later painters need - "
    "build one early in a city with sand, copper and a potter.",
    "The Royal Academy of Arts needs Scroll Painters' Studios and Lithographic Presses across your realm and makes every "
    "one of them earn more; the Chronicle's Hall of the Ages asks for it.",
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
    L.append(('MapCategoryTypes', [('MapCategoryType', c) for c in EARTH]))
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
          ('iCostMaterialsModifier', s[2]), ('iCostComplexityModifier', s[3]), ('iHurryCostModifier', 100)]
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
        L.append(('iConquestProb', 75))
    if e.get('nuke'):
        L.append(('bNukeImmune', 1))
    if e['props']:
        L.append(('PropertyManipulators', props(e['props'])))
    if e.get('capstone') and USE_TRADITION:
        L.append(('FreePromoTypes', [('FreePromoType', [('PromotionType', TRADITION)])]))
    tags = [tag for tag, v in L]
    unknown = [tag for tag in tags if tag not in ORDER]
    if unknown or len(set(tags)) != len(tags):
        sys.exit('%s: tag not in the schema or repeated: %s' % (t, unknown or tags))
    L.sort(key=lambda tv: ORDER[tv[0]])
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


def by_x(t):
    return float(PLAN_CB[t]['x_new'])


def text_entries():
    out = []
    for t in sorted(PLAN_CB, key=by_x):
        adv, fl, effx, qs, pedia, quote, strat, icon = TECHS[t]
        base = 'TXT_KEY_' + t
        out += [(base, PLAN_CB[t]['name']), (base + '_PEDIA', pedia), (base + '_QUOTE', quote), (base + '_STRATEGY', strat)]
    for e in SPEC:
        t = 'TXT_KEY_BUILDING_' + e['key']
        out += [(t, e['name']), (t + '_PEDIA', e['pedia']), (t + '_STRATEGY', e['strategy'])]
    return out


def main():
    missing = [t for t in PLAN_CB if t not in TECHS] + [t for t in TECHS if t not in PLAN_CB]
    if missing:
        sys.exit('techs not matching the plan: %s' % missing)
    counts = dict((k, sum(1 for e in SPEC if e['kind'] == k)) for k in ('REG', 'WW', 'NW'))
    xml = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch CB (round 8 "Crescendo", thread "the Brush"): the visual arts - %d ordinary '
           'buildings, %d World Wonders, %d National Wonder (the capstone) -->' % (counts['REG'], counts['WW'], counts['NW']),
           '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">',
           '\t<BuildingInfos>']
    for e in SPEC:
        xml += building_xml(e)
    xml += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    write(os.path.join(CB, 'Modules', 'Horizons', 'Horizons_CB_CIV4BuildingInfos.xml'), '\n'.join(xml))

    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, v in text_entries():
        txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % esc(v), '\t</TEXT>']
    txt += ['</Civ4GameText>', '']
    write(os.path.join(CB, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_CB_CIV4GameText.xml'), '\n'.join(txt))

    rows = ['type\tadvisor\tflavors\teffects\tquote_source']
    for t in sorted(PLAN_CB, key=by_x):
        adv, fl, effx, qs = TECHS[t][:4]
        rows.append('\t'.join((t, adv, fl, effx, qs)))
    write(os.path.join(CB, 'techs_CB.tsv'), '\n'.join(rows) + '\n')

    art = ['id\tkind\tsubject\tbrief']
    for t in sorted(PLAN_CB, key=by_x):
        art.append('\t'.join(('hz_tech_' + t[len('TECH_HZ_'):].lower(), 'icon', PLAN_CB[t]['name'] + ' (technology)',
                              TECHS[t][7] + ' One bold object that reads at 48 pixels; no text.')))
    for e in SPEC:
        i = 'hz_' + e['key'][len('HZ_'):].lower()
        art.append('\t'.join((i, 'icon', e['name'], e['icon'] + ' Button icon: one bold silhouette, readable at 64 px; no text.')))
        if e['kind'] != 'REG':
            label = 'World Wonder' if e['kind'] == 'WW' else 'National Wonder'
            art.append('\t'.join((i, 'splash', e['name'], e['splash'] + ' %s splash; no readable text.' % label)))
    write(os.path.join(CB, 'art_CB.tsv'), '\n'.join(art) + '\n')

    rh = ['type\tkind\told_tech\tnew_tech\twhy'] + ['\t'.join(r) for r in REHOME]
    write(os.path.join(CB, 'rehome_CB.tsv'), '\n'.join(rh) + '\n')
    gp = ['unit\tname\tnote'] + ['\t'.join(r) for r in GP]
    write(os.path.join(CB, 'gp_names_CB.tsv'), '\n'.join(gp) + '\n')
    write(os.path.join(CB, 'hints_CB.json'), json.dumps(HINTS, indent=2) + '\n')

    print('written: %d buildings (%s), %d text entries, %d art rows, %d re-homes, %d great-people names, %d hints'
          % (len(SPEC), ', '.join('%s %d' % kv for kv in sorted(counts.items())), len(text_entries()), len(art) - 1,
             len(REHOME), len(GP), len(HINTS)))
    for e in SPEC:
        print('  %-3s %-34s %-28s %6d  %s' % (e['kind'], e['key'], e['tech'], cost(e['tech'], e['kind']), e['summary']))


if __name__ == '__main__':
    main()
