# -*- coding: ascii -*-
"""Generator for Horizons batch JY (round 14 "Cavalcade", Part I thread "the Type": typography and type founding).

    python gen_jy.py

ONE table (the data section below) holds every name, number and text of the batch. It writes:
  Modules\\Horizons\\Horizons_JY_CIV4BuildingInfos.xml       10 ordinary buildings, 2 World Wonders, the capstone
  XML\\GameText\\Modules\\Horizons\\Horizons_JY_CIV4GameText.xml  buildings + the four texts of the 4 technologies
  techs_JY.tsv (batch root, as the model RK), _work\\art_JY.tsv
Prices: content\\r14\\tools\\cost_r14.py (house rule at the plan's cost_col) at every run. Technology rows (Type, cell,
prerequisites, cost) are the plan's (content\\r14\\plan\\techs_r14.tsv) and are not written here. Edit here and re-run;
never hand-edit the generated files. notes_JY.md is by hand. Pattern: HZ\\staging\\RK\\_work\\gen_rk.py.
"""
import io, os, sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
R14 = os.path.dirname(os.path.dirname(ROOT))
sys.path.insert(0, os.path.join(R14, 'tools'))
import cost_r14  # noqa: E402  (read-only: house prices)

BATCH, TITLE, WORD = 'JY', 'the Type', 'TYPE'
PLAN = os.path.join(R14, 'plan', 'techs_r14.tsv')


def read_tsv(path):
    lines = io.open(path, encoding='utf-8').read().splitlines()
    head = lines[0].split('\t')
    return [dict(zip(head, ln.split('\t'))) for ln in lines[1:] if ln.strip()]


PLAN_ROWS = dict((d['type'], d) for d in read_tsv(PLAN))
PLAN_MINE = [d['type'] for d in read_tsv(PLAN) if d['thread'] == BATCH]


def tech_name(t):
    return PLAN_ROWS[t]['name']


def cost(e):
    p = cost_r14.price({'REG': 'REG', 'NW': 'CAPSTONE' if e.get('capstone') else 'NW', 'WW': 'WW'}[e['kind']], e['tech'])
    if not p:
        raise SystemExit('no price for %s at %s' % (e['key'], e['tech']))
    return int(p)


# ------------------------------------------------------------------ XML value helpers (RK pattern)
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


def prodmods(pairs):
    return ('raw', [('BuildingProductionModifier', [('BuildingType', b), ('iProductionModifier', n)]) for b, n in pairs])


def flavors(pairs):
    return ('raw', [('Flavor', [('FlavorType', 'FLAVOR_' + f), ('iFlavor', n)]) for f, n in pairs])


def props(pairs):
    return ('raw', [('PropertySource', [('PropertySourceType', 'PROPERTYSOURCE_CONSTANT'), ('PropertyType', 'PROPERTY_' + p),
                                        ('iAmountPerTurn', a)]) for p, a in pairs])


def culture_doubling():
    return [('CommerceChangeDoubleTimes', commerce(0, 0, 1000))]


PUN, HOT, PHO, DIG = ('TECH_HZ_PUNCHCUTTING', 'TECH_HZ_HOT_METAL_TYPESETTING', 'TECH_HZ_PHOTOTYPESETTING',
                      'TECH_HZ_DIGITAL_TYPOGRAPHY')
ORDER = [PUN, HOT, PHO, DIG]

# ====================================================================================== THE TABLE
# ---------------------------------------------------------------- technologies (texts only; rows are the plan's)
TECHS = {}
TECHS[PUN] = dict(
    adv='ADVISOR_CULTURE', flav='FLAVOR_CULTURE:5;FLAVOR_SCIENCE:3;FLAVOR_GOLD:2', effects='',
    qsrc='Joseph Moxon, Mechanick Exercises on the Whole Art of Printing (London, 1683), section on Letter-Cutting; '
         'wording checked by the reviewer in the De Vinne reprint (New York, 1896), archive.org moxonsmechanicke11896moxo '
         '(long s modernised; replaces a second-hand Fournier line), read 2026-12-05',
    pedia="Every piece of metal type began as a punch: a bar of steel on whose end a letter was cut in relief, backwards "
          "and full size. The punchcutter shaped the inner spaces with a hardened counterpunch, filed the outer form, and "
          "tested his work with a smoke proof, an impression taken from a punch blackened in a candle flame. The finished "
          "punch was struck into a softer copper bar to make the matrix, and the matrix, locked into a hand mould, cast "
          "letters of lead, antimony and tin again and again. An experienced cutter made about one punch a day. Francesco "
          "Griffo of Bologna cut the romans, Greeks and the first italic type for Aldus Manutius in Venice; Claude "
          "Garamond in Paris was one of the first to cut punches as a service to other printers rather than for one "
          "shop, and so helped make type founding a trade of its own. In England William Caslon, once an engraver of "
          "gun locks, issued his foundry's specimen sheet in 1734, and his types became the English national style.",
    quote='"Letter-Cutting is a Handy-Work hitherto kept so conceal\'d among the Artificers of it, that I cannot learn '
          'any one hath taught it any other." - Joseph Moxon, Mechanick Exercises, 1683',
    strategy="Punchcutting brings the punchcutter's bench, the type foundry, the specimen room and the jobbing printer, "
             "and two great wonders of the printed page.",
    icon='A slim steel punch with a tiny raised letter on its tip, beside a small copper matrix bar. Steel grey, copper '
         'and black.')
TECHS[HOT] = dict(
    adv='ADVISOR_ECONOMY', flav='FLAVOR_PRODUCTION:4;FLAVOR_CULTURE:4;FLAVOR_GOLD:2', effects='',
    qsrc='Beatrice Warde, "Printing Should Be Invisible", title of her address to the British Typographers\' Guild, St '
         'Bride Institute, London, 7 October 1930 (later "The Crystal Goblet"); Wikipedia "Beatrice Warde", read '
         '2026-12-05 - the title of the address as given by two pages ("Beatrice Warde", "The Crystal Goblet"), kept by '
         'the reviewer as an honest epigraph',
    pedia="For four centuries type was set by hand, one letter at a time, from a case into a composing stick. In the "
          "1880s two machines ended that. Ottmar Mergenthaler's Linotype, backed by James Ogilvie Clephane, released "
          "brass matrices from a magazine as its operator touched a keyboard of ninety keys, lined them up, and cast the "
          "whole line as one solid slug of molten type metal; the matrices then ran back to the magazine to be used "
          "again. The first Linotype in commercial use was installed in the printing office of the New York Tribune in "
          "July 1886. Tolbert Lanston's Monotype, patented from 1887, split the work in two: a keyboard punched a paper "
          "ribbon, and a separate caster read it and cast single letters, which could be corrected by hand as of old. "
          "Line-casting suited the daily paper, single-type casting fine bookwork, and between them they made printed "
          "matter cheap enough for the mass newspapers, magazines and schoolbooks of the following century.",
    quote='"Printing should be invisible." - Beatrice Warde, address to the British Typographers\' Guild, 1930',
    strategy="Hot Metal Typesetting brings the stereotype foundry, the composing room and the matrix works, and the "
             "National Printing Office, the thread's crowning institution.",
    icon='A shining silver slug of cast type, one whole line of raised letters, lying on a brass matrix. Silver, brass '
         'and molten orange.')
TECHS[PHO] = dict(
    adv='ADVISOR_CULTURE', flav='FLAVOR_CULTURE:5;FLAVOR_GOLD:3', effects='',
    qsrc='United States patent 2,682,814, "Photocomposing apparatus", Rene A. Higonnet and Louis M. Moyroud, filed 12 '
         'January 1949 (French priority 14 January 1948), granted 6 July 1954 - first words of the specification as an honest epigraph '
         'from a primary document, checked by the reviewer at patents.google.com/patent/US2682814A (fetched 2026-12-05; replaces a '
         'McLuhan line that could not be seen in print)',
    pedia="Phototypesetting did away with metal altogether. A phototypesetter flashed light through a film negative of "
          "each character and through a lens that enlarged or reduced it, and exposed the letter onto photographic paper "
          "or film; developed in a bath of chemicals, the strip was cut and pasted up into pages for offset printing. "
          "The French engineers Rene Higonnet and Louis Moyroud built the Lumitype, and in 1949 the Photon Corporation in "
          "Cambridge, Massachusetts, began to develop it; the Lumitype-Photon set a complete book in 1953 and newspaper "
          "work in 1954. The makers of the old casting machines answered with their own filmsetters, and from the 1960s "
          "machines drew letters on cathode-ray tubes at speeds no caster could reach, setting the long indexes of "
          "medical literature among other work. One film font could be set at many sizes, so type designers drew new "
          "faces for the new machines.",
    quote='"The present invention relates to photo-composing apparatus..." - Rene Higonnet and Louis Moyroud, United '
          'States patent 2,682,814, 1954',
    strategy="Phototypesetting brings the filmsetting bureau and the type design studio, which takes over from the "
             "punchcutter's bench.",
    icon='A strip of dark photographic film with clear letter shapes on it, lit from behind by a bright lamp. Black, '
         'white and amber.')
TECHS[DIG] = dict(
    adv='ADVISOR_CULTURE', flav='FLAVOR_CULTURE:5;FLAVOR_SCIENCE:3;FLAVOR_GOLD:2', effects='',
    qsrc='Steve Jobs, commencement address, Stanford University, 12 June 2005; wording checked by the reviewer in the '
         'Stanford Report text (news.stanford.edu/news/2005/june15/jobs-061505.html via web.archive.org), read 2026-12-05',
    pedia="A digital typeface is not a picture of letters but a description of them. The earliest computer fonts were "
          "bitmaps, a grid of dots drawn separately for every size. Outline fonts describe each letter by straight lines "
          "and curves, Bezier curves in most systems, so that one drawing can be scaled to any size and rendered for a "
          "screen of coarse pixels or a fine printing plate alike. Work on font-making software for the TeX typesetting "
          "system began in 1977, and its Metafont language, first released in 1979, defined letters by equations. From 1982 to "
          "1984 a page description language was created in which everything on a page, text included, is "
          "drawn from lines and cubic Bezier curves; laser printers that understood it made desktop publishing possible. "
          "Outline formats later carried thousands of characters for the scripts of the whole world, and typefaces grew "
          "from a few thousand to hundreds of thousands, so that anyone with a computer sets type.",
    quote='"I learned about serif and san serif typefaces, about varying the amount of space between different letter '
          'combinations, about what makes great typography great." - Steve Jobs, 2005',
    strategy="Digital Typography brings the font foundry, which takes over from the filmsetting bureau and raises a "
             "city's culture.",
    icon='A single large letter outline drawn as a smooth curve with small square control points and handles. Blue '
         'lines, white points and dark grey.')

# ---------------------------------------------------------------- buildings
SPEC = []


def B(**k):
    k.setdefault('gp', None)
    k.setdefault('nuke', False)
    k.setdefault('obs', None)
    k.setdefault('gates', [])
    k.setdefault('props', [])
    SPEC.append(k)


BENCH, FOUNDRY, SPECIMEN, JOBBING, STEREO, COMPOSING, MATRIX, FILMSET, DESIGN, FONT = (
    'BUILDING_HZ_PUNCHCUTTERS_BENCH', 'BUILDING_HZ_TYPE_FOUNDRY', 'BUILDING_HZ_SPECIMEN_ROOM',
    'BUILDING_HZ_JOBBING_PRINTER', 'BUILDING_HZ_STEREOTYPE_FOUNDRY', 'BUILDING_HZ_COMPOSING_ROOM',
    'BUILDING_HZ_MATRIX_WORKS', 'BUILDING_HZ_FILMSETTING_BUREAU', 'BUILDING_HZ_TYPE_DESIGN_STUDIO',
    'BUILDING_HZ_FONT_FOUNDRY')

# ------------------------------------------------------------------ Punchcutting (Renaissance)
B(key='HZ_PUNCHCUTTERS_BENCH', kind='REG', name="Punchcutter's Bench", tech=PUN, adv='ADVISOR_CULTURE',
  sizes=(1, 1, 1, 2), obs=(PHO, DESIGN),
  eff=[('CommerceChanges', commerce(0, 2, 2))], props=[('EDUCATION', 5)], flav=[('CULTURE', 4), ('SCIENCE', 3)],
  summary='+2 research, +2 culture, education 5; obsolete with Phototypesetting -> Type Design Studio',
  pedia="On a punchcutter's bench lay the steel bars, the files, the hardened counterpunches that shaped the hollows of "
        "letters such as P and R, and a candle. The cutter softened a bar, drew the letter in reverse on its end, struck "
        "in the counterpunch and filed the outer form; then he blackened the punch in the flame and pressed it on paper "
        "to see a smoke proof, and cut again until the letter was right. Many cutters came to the trade from goldsmiths' "
        "and engravers' work. The craft was sometimes kept as a family secret: William Caslon is said to have taught his "
        "son behind a locked door. In 1818 a London cutter reckoned about twelve weeks for a full set of punches of the "
        "smallest size.",
  strategy="A bench where letters are cut in steel adds research, culture and learning. It gives way to the Type "
           "Design Studio when type goes onto film.",
  icon='A wooden workbench by a window with files, a small steel bar in a vice and a lit candle. Warm wood, steel grey '
       'and candle yellow.',
  splash=None)

B(key='HZ_TYPE_FOUNDRY', kind='REG', name='Type Foundry', tech=PUN, adv='ADVISOR_ECONOMY', sizes=(1, 1, 1, 2),
  obs=(HOT, MATRIX),
  eff=[('YieldChanges', yields(0, 2)), ('CommerceChanges', commerce(2)),
       ('BuildingProductionModifiers', prodmods([('BUILDING_BOOK_PUBLISHER', 25)]))],
  props=[('AIR_POLLUTION', 1)], flav=[('PRODUCTION', 3), ('GOLD', 3), ('CULTURE', 1)],
  summary='+2 production, +2 gold, +25 percent production of a Book Publisher, air pollution 1; obsolete with Hot '
          'Metal Typesetting -> Matrix Works',
  pedia="A type foundry turned punches into the type that printers bought. Each punch was struck into a bar of copper "
        "to make a matrix, and the matrix was locked into a mould. Founders melted type metal, an alloy of lead, "
        "antimony and tin that expands a little as it cools and so keeps the exact shape of the letter, and cast letter "
        "after letter from the same matrix. Large letters were hard to strike evenly, so for them founders cast type or "
        "matrices in sand, plaster or lead instead. As printing grew, the sale of type became a trade of its own, and "
        "foundries sold metal and wood type to printers far and wide; later they also sold matrices for the casting "
        "machines.",
  strategy="A foundry that casts and sells type adds production and gold and helps a city build its book publisher. "
           "It becomes a Matrix Works when hot metal typesetting arrives.",
  icon='A small iron hand mould pouring a bright stream of molten metal, a heap of silver type sorts below. Iron black, '
       'silver and orange.',
  splash=None)

B(key='HZ_SPECIMEN_ROOM', kind='REG', name='Specimen Room', tech=PUN, adv='ADVISOR_ECONOMY', sizes=(1, 1, 1, 1),
  eff=[('CommerceChanges', commerce(1, 0, 2)), ('iTradeRouteModifier', 10)], flav=[('CULTURE', 3), ('GOLD', 3)],
  summary='+1 gold, +2 culture, +10 percent trade route yield; never obsolete (counts for the National Printing Office)',
  pedia="A type foundry showed its wares in a specimen: a broadside or a little book with every typeface and size it "
        "could supply, set in sample lines so that printers could compare and order. The specimen room was where such "
        "sheets were composed, proofed and kept, with the founts they advertised. William Caslon's first roman and "
        "italic were fully seen in his foundry's specimen sheet of 1734, which also showed types for many languages, "
        "and in 1763 the foundry issued a full specimen book of its types. His faces became the first English national "
        "style of type. Old specimens are still the best record of what the foundries made.",
  strategy="A room that shows a foundry's faces to the world adds gold and culture and makes trade routes pay more. "
           "Two of them are needed for the National Printing Office.",
  icon='A large printed sheet pinned to a wall with neat rows of letters in many sizes, a magnifying glass before it. '
       'Cream paper, black and brass.',
  splash=None)

B(key='HZ_JOBBING_PRINTER', kind='REG', name='Jobbing Printer', tech=PUN, adv='ADVISOR_ECONOMY', sizes=(1, 1, 1, 1),
  obs=(HOT, COMPOSING),
  eff=[('YieldChanges', yields(0, 0, 2)), ('CommerceChanges', commerce(2))], flav=[('GOLD', 4), ('CULTURE', 1)],
  summary='+2 commerce, +2 gold; obsolete with Hot Metal Typesetting -> Composing Room',
  pedia="Most printing was never a book. A jobbing printer lived on small orders: handbills and posters, playbills and "
        "tickets, notices, forms, labels, trade cards and invitations, printed in short runs on a small platen press, "
        "where a hinged platen pressed each sheet onto the inked type. The shop kept cases of bold display type for "
        "headings and set each job by hand. Later jobbing presses inked and printed by themselves, so that one person "
        "only fed and took off the sheets. The printed ephemera of such shops, thrown away within days, are now "
        "collected as a record of everyday life.",
  strategy="A small shop printing bills, tickets and forms adds commerce and gold. It grows into a Composing Room with "
           "hot metal typesetting.",
  icon='A small hand press with a freshly printed poster held up beside it, bold black letters on yellow paper. '
       'Yellow, black and dark red.',
  splash=None)

B(key='HZ_IMPRIMERIE_ROYALE', kind='WW', name='Imprimerie Royale', tech=PUN, adv='ADVISOR_CULTURE', sizes=(2, 0, 1, 3),
  gates=[('iPrereqPopulation', 6), ('PrereqOrBuildings', blist([BENCH, DESIGN]))],
  eff=[('CommerceChanges', commerce(0, 4, 6))] + culture_doubling() +
      [('GlobalBuildingExtraCommerces', gbec([(BENCH, (0, 0, 1)), (DESIGN, (0, 0, 1))]))],
  gp=('UNIT_ARTIST', 2), props=[('TOURISM', 2), ('EDUCATION', 6)], flav=[('CULTURE', 6), ('SCIENCE', 3)], nuke=True,
  summary='+4 research, +6 culture (doubles), every Punchcutter\'s Bench and Type Design Studio +1 culture, Great '
          'Artist points, tourism 2, education 6; needs pop 6 and a Punchcutter\'s Bench (or Type Design Studio)',
  pedia="In 1640 Louis XIII, advised by Cardinal Richelieu, founded a royal printing house in the Louvre in Paris. It "
        "followed the King's Printers named by Francis I in the 1530s and 1540s, whose Greek types, the Grecs du roi, "
        "had been cut by Claude Garamond and whose punches the crown kept. From 1692 the Royal Printing Office had a new "
        "roman of its own, the Romain du roi, designed for Louis XIV on a grid before it was cut in steel by Philippe "
        "Grandjean; it was first used for a book of the medals of the king's reign and pointed the way to the "
        "transitional types of Fournier and Baskerville. The press left the Louvre in 1792, became the Imprimerie "
        "nationale, set oriental scripts in its own section from 1813, and still keeps a collection of historic "
        "punches and punchcutters who know how to use them.",
  strategy="The royal press of France brings research, culture and Great Artists, and every Punchcutter's Bench and "
           "Type Design Studio you own adds culture. It needs a Punchcutter's Bench in the city.",
  icon='A stately printing press under a royal blue canopy sewn with golden lilies. Royal blue, gold and dark oak.',
  splash='A long panelled gallery of the Louvre in the 1640s: pressmen in shirtsleeves pull the bar of a great wooden '
         'press while a compositor at a tall type case sets Greek letters, freshly printed sheets hang drying from '
         'lines overhead and a cardinal in scarlet looks on from the doorway. Scarlet, royal blue, gold and warm oak.')

B(key='HZ_SHAKESPEARE_FIRST_FOLIO', kind='WW', name='Shakespeare First Folio', tech=PUN, adv='ADVISOR_CULTURE',
  sizes=(2, 0, 1, 2),
  gates=[('iPrereqPopulation', 6), ('PrereqOrBuildings', blist([JOBBING, COMPOSING]))],
  eff=[('CommerceChanges', commerce(0, 0, 8))] + culture_doubling() + [('iHappiness', 2)],
  gp=('UNIT_ARTIST', 2), props=[('TOURISM', 4)], flav=[('CULTURE', 7)], nuke=True,
  summary='+8 culture (doubles), +2 happiness, Great Artist points, tourism 4; needs pop 6 and a Jobbing Printer (or '
          'Composing Room)',
  pedia="Mr. William Shakespeares Comedies, Histories, and Tragedies, known as the First Folio, was published in London "
        "in 1623, about seven years after the playwright's death. His fellow actors John Heminges and Henry Condell "
        "gathered 36 of his plays, eighteen of which, among them Macbeth, The Tempest, Twelfth Night and Julius Caesar, "
        "are not known to have been printed before; without the book they might have been lost. It was printed in the "
        "shop of William Jaggard, old and blind by then, and his son Isaac, probably between February 1622 and November "
        "1623, and the pages were set by hand by several compositors whose spelling habits scholars can still tell "
        "apart. Of perhaps 750 copies printed, 235 are known to survive; more than a third of them are in one library in "
        "Washington.",
  strategy="The great book of the plays brings much culture, happiness, visitors and Great Artists. It needs a Jobbing "
           "Printer or a Composing Room in the city.",
  icon='A thick open folio volume, a title page of large black capitals on the left and two columns of verse on the '
       'right. Cream paper, black ink and brown calf leather.',   # reviewer: no real face (was the engraved portrait)
  splash='A cramped London printing shop in 1623: by the light of a leaded window several compositors stand at sloping '
         'type cases picking letters into composing sticks, an old blind master sits wrapped in a cloak while his son '
         'checks a freshly pulled folio sheet showing columns of verse, and stacks of printed sheets lie on a long '
         'table. Brown oak, cream paper, black ink and pale daylight.')

# ------------------------------------------------------------------ Hot Metal Typesetting (Industrial)
B(key='HZ_STEREOTYPE_FOUNDRY', kind='REG', name='Stereotype Foundry', tech=HOT, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 2),
  eff=[('YieldChanges', yields(0, 2)), ('CommerceChanges', commerce(0, 3)),
       ('BuildingProductionModifiers', prodmods([('BUILDING_FACTORY_NEWSPAPERS', 25)]))],
  props=[('AIR_POLLUTION', 1), ('EDUCATION', 5)], flav=[('SCIENCE', 3), ('PRODUCTION', 3), ('CULTURE', 1)],
  summary='+2 production, +3 research, +25 percent production of a Newspapers factory, education 5, air pollution 1',
  pedia="A stereotype is a whole page cast as one plate. A mould, called a flong, was taken from the set-up type, first "
        "in plaster, as William Ged did in 1725, and later in papier-mache, which was tough and flexible and could be "
        "bent; type metal poured into it gave a solid plate, flat for a book or curved to fit the cylinder of a rotary "
        "newspaper press. The printer could melt down the expensive type at once and keep the plates for reprints, and a "
        "big daily could cast many plates from one mould and run several presses at the same time. The flexible flong "
        "made stereotyping general for books after 1850.",
  strategy="A foundry that casts whole pages as plates adds production, research and learning and speeds a newspaper "
           "works in the city.",
  icon='A curved half-cylinder plate of silver metal with columns of tiny raised text. Silver, grey and soft blue.',
  splash=None)

B(key='HZ_COMPOSING_ROOM', kind='REG', name='Composing Room', tech=HOT, adv='ADVISOR_CULTURE', sizes=(1, 1, 1, 2),
  eff=[('YieldChanges', yields(0, 2)), ('CommerceChanges', commerce(0, 0, 3))], props=[('AIR_POLLUTION', 1)],
  flav=[('CULTURE', 4), ('PRODUCTION', 2)],
  summary='+2 production, +3 culture, air pollution 1; replaces the Jobbing Printer; never obsolete (counts for the '
          'National Printing Office)',
  pedia="The composing room of a newspaper held line-casting machines in rows, each with its operator at a keyboard of "
        "ninety keys. Each keystroke released a matrix from the magazine above, and a lever put in the spacebands; when "
        "the line was full the operator pressed the casting lever, and the machine filled the line of matrices with "
        "molten type metal and cast a solid slug while the matrices ran back along the distribution bar to be used "
        "again. It was often quicker to cast a bad line afresh than to correct it. Later machines were driven from "
        "punched paper tape, prepared faster by separate operators.",
  strategy="A hall of casting machines that sets the daily paper adds production and culture. Two of them are needed "
           "for the National Printing Office.",
  icon='A tall black line-casting machine with a slanted brass magazine and a keyboard at its foot. Black, brass and '
       'warm lamp light.',
  splash=None)

B(key='HZ_MATRIX_WORKS', kind='REG', name='Matrix Works', tech=HOT, adv='ADVISOR_ECONOMY', sizes=(1, 1, 1, 2),
  eff=[('YieldChanges', yields(0, 3)), ('CommerceChanges', commerce(3))], props=[('AIR_POLLUTION', 2)],
  flav=[('PRODUCTION', 4), ('GOLD', 3)],
  summary='+3 production, +3 gold, air pollution 2; replaces the Type Foundry',
  pedia="Casting machines needed matrices in great numbers, each a small block with the form of one character for one "
        "face and size; it was a mould, never printed from itself. A matrix works made them in quantity. Letters were "
        "no longer cut by hand: in the 1880s the type founder Linn Boyd Benton adapted the pantograph engraving machine, "
        "which followed a large working drawing, to cut very small punches and matrices with great precision, and so "
        "moved the creative work from the engraver's bench to the drawing office. The works sold matrices for every "
        "face and size to the newspapers and printers that ran the machines.",
  strategy="A works making matrices for the casting machines adds production and gold. It takes over from the Type "
           "Foundry.",
  icon='A neat wooden tray of small brass matrix blocks, one held up in tweezers to show its sunken letter. Brass, '
       'dark wood and steel.',
  splash=None)

B(key='HZ_CAPSTONE_TYPE', kind='NW', name='National Printing Office', tech=HOT, adv='ADVISOR_CULTURE', capstone=WORD,
  sizes=(1, 0, 0, 2),
  gates=[('PrereqAmountBuildings', amount([(SPECIMEN, 2), (COMPOSING, 2)])), ('bForceNoPrereqScaling', 1)],
  eff=[('CommerceChanges', commerce(0, 2, 2)),
       ('GlobalBuildingExtraCommerces', gbec([(SPECIMEN, (0, 0, 3)), (COMPOSING, (2, 0, 1)), (MATRIX, (2,)),
                                              (STEREO, (1,))]))],
  props=[], flav=[('CULTURE', 5), ('GOLD', 3)],
  summary='capstone: every Specimen Room +3 culture, every Composing Room +2 gold +1 culture, every Matrix Works +2 '
          'gold, every Stereotype Foundry +1 gold; +2 research, +2 culture; needs 2 Specimen Rooms and 2 Composing Rooms (not scaled by map size)',
  pedia="Most states came to keep a printing office of their own for laws, budgets, forms and the record of their "
        "parliaments. The Imprimerie nationale of France, heir of the royal press of 1640, keeps its own punches, "
        "including Garamond's Greeks, and a section for oriental scripts set up in 1813. The United States Government "
        "Printing Office, established by Congress in June 1860, began work on 4 March 1861 with 350 employees and reached 8,500 in "
        "1972; it prints the publications of Congress, the courts and the executive, and passports for the State "
        "Department. At its entrance "
        "hangs a bronze cast of Beatrice Warde's broadside \"This is a Printing Office\", written to show off a "
        "typeface.",
  strategy="The state press strengthens every specimen room, composing room and matrix works you own. It needs two "
           "Specimen Rooms and two Composing Rooms in your empire.",
  icon='A massive brick printing house with a pediment and a bronze plaque beside its door. Red brick, bronze and '
       'stone white.',
  splash='The pressroom of a great state printing office around 1900: rows of black presses run under skylights, '
         'clerks carry bound volumes of laws past stacks of paper, and a bronze plaque gleams by the tall entrance '
         'door. Black iron, red brick, paper white and bronze.')

# ------------------------------------------------------------------ Phototypesetting (Atomic)
B(key='HZ_FILMSETTING_BUREAU', kind='REG', name='Filmsetting Bureau', tech=PHO, adv='ADVISOR_ECONOMY', sizes=(1, 1, 1, 2),
  obs=('TECH_HZ_HYPERTEXT', FONT),   # Digital Typography has the same cost_col (85): the validator wants a later one; Hypertext requires Digital Typography after the weave
  eff=[('CommerceChanges', commerce(2, 0, 2)), ('CommerceModifiers', commerce(10))], flav=[('GOLD', 4), ('CULTURE', 2)],
  summary='+2 gold, +2 culture, +10 percent gold; obsolete with Hypertext (which requires Digital Typography) -> Font Foundry',
  pedia="A filmsetting bureau set type for others on phototypesetting machines. Customers brought typed copy and "
        "layouts; operators keyed the text, the machine flashed each character from a film negative through a lens onto "
        "photographic paper, and the exposed strip went through two or three chemical baths before it came out as clean "
        "black type, ready to be pasted up into pages for offset printing. A lens could set one film font at many "
        "sizes, so a small bureau with a few machines could serve the "
        "advertisers, magazines and printers of a district without a tonne of type metal.",
  strategy="A bureau that sets type on film for the city's businesses adds gold and culture. It gives way to the "
           "Font Foundry.",
  icon='A desk-sized photo-typesetting machine with a film drum and a long strip of black type emerging. Beige, black '
       'and white.',
  splash=None)

B(key='HZ_TYPE_DESIGN_STUDIO', kind='REG', name='Type Design Studio', tech=PHO, adv='ADVISOR_CULTURE', sizes=(1, 1, 1, 2),
  eff=[('CommerceChanges', commerce(0, 1, 5))], gp=('UNIT_ARTIST', 1), props=[('EDUCATION', 5)],
  flav=[('CULTURE', 5), ('SCIENCE', 1)],
  summary='+1 research, +5 culture, Great Artist points, education 5; replaces the Punchcutter\'s Bench',
  pedia="Once letters no longer had to be cut in steel, the type designer drew them. In a type design studio letters "
        "were drawn large as working drawings, every curve and serif refined by eye, then reduced and tested in words "
        "and lines; for phototypesetting the same drawings became the film negatives from which every size was "
        "projected. Designers drew families of weights and widths and faces for new scripts and new machines. The "
        "decisive work of making a typeface had moved from the engraver's bench to the drawing office, and with each "
        "new machine typefaces multiplied.",
  strategy="A studio where new typefaces are drawn adds culture, learning and Great Artists. It takes over from the "
           "Punchcutter's Bench.",
  icon='A large ink drawing of a single elegant letter on a drafting table, with a pen and a French curve. White '
       'card, black ink and pale wood.',
  splash=None)

# ------------------------------------------------------------------ Digital Typography (Atomic)
B(key='HZ_FONT_FOUNDRY', kind='REG', name='Font Foundry', tech=DIG, adv='ADVISOR_CULTURE', sizes=(1, 1, 1, 2),
  eff=[('CommerceChanges', commerce(4, 0, 2)), ('CommerceModifiers', commerce(0, 0, 10))],
  flav=[('CULTURE', 5), ('GOLD', 3)],
  summary='+4 gold, +2 culture, +10 percent culture; replaces the Filmsetting Bureau',
  pedia="A digital type foundry casts nothing. Its designers draw letters on screen as outlines of curves and control "
        "points, space and kern them, add hinting instructions so that small sizes stay sharp on coarse screens, and "
        "sell the result as font files that anyone may install. Because one outline serves every size and device, a "
        "small studio can offer a family of dozens of styles and extend it to Greek, Cyrillic, Arabic, Devanagari or "
        "Chinese characters for readers across the world. The old name stayed with the trade: such firms still call "
        "themselves type foundries.",
  strategy="A studio that sells typefaces as files adds gold and culture and raises the city's culture further. It "
           "takes over from the Filmsetting Bureau.",
  icon='A bright studio room with two desks and wide monitors, and a wall of pinned proof sheets showing whole '
       'alphabets. Blue glow, white and charcoal.',   # reviewer: the tech icon already shows a letter outline with handles
  splash=None)


def is_space(e):
    return False


# ====================================================================================== WRITE
def main():
    import emit_jy as X
    if sorted(TECHS) != sorted(PLAN_MINE):
        sys.exit('techs not matching the plan: %s / %s' % (sorted(TECHS), sorted(PLAN_MINE)))
    entries, art = X.write_all(sys.modules[__name__])
    print('written: %d buildings, %d text entries, %d art rows' % (len(SPEC), len(entries), len(art) - 1))
    for e in SPEC:
        print('  %-3s %-36s %-32s %6d  %s' % (e['kind'], e['key'], e['tech'], cost(e), e['summary']))


if __name__ == '__main__':
    sys.path.insert(0, HERE)
    sys.modules.setdefault('gen_jy', sys.modules[__name__])
    main()
