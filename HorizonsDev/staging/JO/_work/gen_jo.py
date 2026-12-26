# -*- coding: ascii -*-
"""Generator for Horizons batch JO (round 14 "Cavalcade", Part I thread "the Palette": pigments and colour science).

    python gen_jo.py

ONE table (the data section below) holds every name, number and text of the batch. It writes:
  Modules\\Horizons\\Horizons_JO_CIV4BuildingInfos.xml       10 ordinary buildings, 2 World Wonders, the capstone
  XML\\GameText\\Modules\\Horizons\\Horizons_JO_CIV4GameText.xml  buildings + the four texts of the 4 technologies
  techs_JO.tsv (batch root, as the model RK), _work\\art_JO.tsv
Prices: content\\r14\\tools\\cost_r14.py (house rule at the plan's cost_col) at every run. Technology rows (Type, cell,
prerequisites, cost) are the plan's (content\\r14\\plan\\techs_r14.tsv) and are not written here. Edit here and re-run;
never hand-edit the generated files. notes_JO.md is by hand. Pattern: HZ\\staging\\RK\\_work\\gen_rk.py.
"""
import io, os, sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
R14 = os.path.dirname(os.path.dirname(ROOT))
sys.path.insert(0, os.path.join(R14, 'tools'))
import cost_r14  # noqa: E402  (read-only: house prices)

BATCH, TITLE, WORD = 'JO', 'the Palette', 'PALETTE'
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


THE, SYN, CLM, MGT, STR = ('TECH_HZ_COLOUR_THEORY', 'TECH_HZ_SYNTHETIC_PIGMENTS', 'TECH_HZ_COLORIMETRY',
                           'TECH_HZ_COLOUR_MANAGEMENT', 'TECH_HZ_STRUCTURAL_COLOUR')
ORDER = [THE, SYN, CLM, MGT, STR]
ART = 'UNIT_ARTIST'
SCI = 'UNIT_SCIENTIST'

# ====================================================================================== THE TABLE
# ---------------------------------------------------------------- technologies (texts only; rows are the plan's)
TECHS = {}
TECHS[THE] = dict(
    adv='ADVISOR_CULTURE', flav='FLAVOR_CULTURE:5;FLAVOR_SCIENCE:3', effects='',
    qsrc='Johann Wolfgang von Goethe, Zur Farbenlehre (1810), preface; English by Charles Lock Eastlake, Goethe\'s '
         'Theory of Colours (London, 1840), checked by the reviewer in Project Gutenberg 50572 (replaces a line from '
         'the historical part, which Eastlake did not translate, given in English with no named translator), 2026-12-05',
    pedia="In his Opticks of 1704 Isaac Newton showed with prisms that white light is not pure but composed of "
          "different spectral hues, of which he described seven, from red to violet, and that all colours, white "
          "included, are mixtures of them. Painters and printers needed a different rule, for paints mix differently "
          "from light. The engraver Jacob Christoph Le Blon, from Frankfurt, printed pictures in colour from three or "
          "four copper plates, one for each of red, yellow and blue, and described the method in his Coloritto of "
          "1725; it is the forerunner of the four-colour printing used today. In 1810 Goethe published his own Theory "
          "of Colours against Newton, a book that painters read more than physicists. At the Gobelins tapestry works "
          "in Paris the chemist Michel Eugene Chevreul found in the 1820s that a colour seems to shift towards the "
          "complement of its neighbour, and his law of simultaneous contrast of 1839 gave painters a science of "
          "harmony.",
    quote='"The colours are acts of light; its active and passive modifications." - Johann Wolfgang von Goethe, '
          'Theory of Colours, 1810, translated by Charles Eastlake',
    strategy="Colour Theory brings the colourman's shop, the dyers' colour academy, the prism cabinet and Goethe's "
             "Theory of Colours.",
    icon='A glass prism splitting a white beam into a fan of rainbow colours on a dark ground. Black, white and the '
         'full spectrum.')
TECHS[SYN] = dict(
    adv='ADVISOR_GROWTH', flav='FLAVOR_PRODUCTION:4;FLAVOR_CULTURE:3;FLAVOR_GOLD:2', effects='',
    qsrc='George Field, Chromatography; or, A Treatise on Colours and Pigments (London, 1835), p. 112, Prussian blue; '
         'checked by the reviewer in archive.org chromatographyor00fieluoft (replaces a Renoir line with no primary '
         'source), 2026-12-05',
    pedia="For most of history the painter's palette was dug from the ground or taken from plants and insects, and "
          "the finest blue, ultramarine from lapis lazuli, was at times valued as highly as gold. The first modern synthetic pigment was "
          "made by accident in Berlin around 1706, when the paint maker Johann Jacob Diesbach, trying to make a red "
          "from cochineal, used potash tainted with blood and obtained a deep blue; it was sold from 1709 as "
          "Prussian blue. Chemistry then added colour after colour. Carl Wilhelm Scheele made a bright arsenic green "
          "in 1775, Louis Jacques Thenard an alumina-based cobalt blue in 1802, and Louis Nicolas Vauquelin found "
          "chromium in the mineral crocoite, the source of chrome yellow; viridian followed in Paris in 1838 and zinc "
          "white was in use in oil painting by 1834. In 1841 the portrait painter John Goffe Rand invented the "
          "collapsible paint tube, and ready-made colours left the studio for the open air.",
    quote='"It is of a deep and powerful blue colour, of vast body and considerable transparency..." - George Field, '
          'Chromatography, 1835, of Prussian blue',
    strategy="Synthetic Pigments bring the Prussian blue works, the artists' colour works and the pigment works.",
    icon='Three small paint tubes squeezing out ribbons of deep blue, bright green and chrome yellow. Blue, green and '
         'yellow on white.')
TECHS[CLM] = dict(
    adv='ADVISOR_SCIENCE', flav='FLAVOR_SCIENCE:5;FLAVOR_CULTURE:2;FLAVOR_GOLD:2', effects='',
    qsrc='James Clerk Maxwell, "On the Theory of Colours in relation to Colour-Blindness", a letter to Dr G. Wilson '
         'dated Edinburgh 4 January 1855, Transactions of the Royal Scottish Society of Arts vol. IV; checked by the '
         'reviewer in The Scientific Papers of James Clerk Maxwell vol. 1 (Cambridge, 1890), archive.org '
         'scientificpapers01maxwuoft (replaces a garbled wikiquote line from a 1990 edition not seen), 2026-12-05',
    pedia="Colorimetry is the science of measuring colour as people see it. In his paper Experiments on Colour, read to "
          "the Royal Society of Edinburgh in 1855, James Clerk Maxwell laid out the principles of colour combination "
          "and showed that any colour can be produced by mixing three primaries, red, green and blue; in 1861 he "
          "presented the first durable colour photograph. The American physicist Ogden Rood, in his Modern "
          "Chromatics of 1879, divided colour into purity, luminosity and hue and influenced the Neo-Impressionist "
          "Georges Seurat. Jules Duboscq built a colorimeter in 1870, and in 1905 the painter Albert Munsell published "
          "A Color Notation. In the 1920s William David Wright and John Guild had observers match pure colours with "
          "three adjustable lamps, and from their results the International Commission on Illumination published in "
          "1931 the colour spaces still used to turn a spectrum into three numbers: the basis of colour television, "
          "photography and printing.",
    quote='"We have, therefore, three elements in our sensation of colour, each of which may vary independently." - '
          'James Clerk Maxwell, On the Theory of Colours, 1855',
    strategy="Colorimetry brings the colour standards office, the colorimetry laboratory, Munsell's Atlas of Color and "
             "the National Colour Laboratory, the thread's crowning institution.",
    icon='A horseshoe-shaped colour chart glowing with a smooth gradient of hues, a small triangle drawn inside it. '
         'Full spectrum on black.')
TECHS[MGT] = dict(
    adv='ADVISOR_ECONOMY', flav='FLAVOR_GOLD:4;FLAVOR_CULTURE:3', effects='',
    qsrc='International Color Consortium, Specification ICC.1:2022 (profile version 4.4.0.0), Introduction; an honest '
         'epigraph from a primary document, checked by the reviewer in color.org/specification/ICC.1-2022-05.pdf '
         '(replaces an Albers line known only second-hand), 2026-12-05',
    pedia="Every screen, camera and printer reproduces colour in its own way: a monitor shows colours a printing press "
          "cannot reach, and the same numbers give different colours on different machines. Colour management is "
          "the practice of making colour consistent across devices. Each device is measured and described by a "
          "profile, which records its gamut, the range of colours it can show or print, and how its own colour "
          "values relate to a common, device-independent colour space derived from the measurements of colorimetry. "
          "Software then translates an image from one profile to another, so that a photograph looks the same on "
          "the designer's screen, on the client's and on the printed page. In 1993 eight companies formed the "
          "International Color Consortium to create an open, vendor-neutral system that would work across all "
          "operating systems and programs, and its profile format became the common language of colour in "
          "publishing, photography, film and the manufacture of displays.",
    quote='"The intent of this format is to provide a cross-platform profile format for the creation and '
          'interpretation of colour data." - International Color Consortium, profile specification, 2022',
    strategy="Colour Management brings the colour proofing house, where the proof on the desk matches the sheet from "
             "the press.",
    icon='A computer screen and a printed sheet side by side showing the same colour swatches, linked by a curved '
         'arrow. Grey, cyan, magenta and yellow.')
TECHS[STR] = dict(
    adv='ADVISOR_GROWTH', flav='FLAVOR_PRODUCTION:4;FLAVOR_SCIENCE:3', effects='',
    qsrc='Robert Hooke, Micrographia (1665), observation on peacock feathers; wording checked by the reviewer in '
         'Project Gutenberg 15491 (cut at both "..."), 2026-12-05',
    pedia="Some of the most brilliant colours in nature contain no pigment at all. In his Micrographia of 1665 Robert "
          "Hooke looked at peacock feathers through a microscope and found them made of thin plates that reflect "
          "now one colour and then another; Newton described the same feathers in his Opticks of 1704, and a century "
          "later Thomas Young explained such colours as the interference of light reflected from very thin layers. "
          "Peacock tail feathers are pigmented brown, yet their microscopic structure reflects blue, turquoise and "
          "green; the scales of butterflies and the opal hold periodic structures that act as photonic crystals, a "
          "name given to such materials after research of 1987. Structural colour as a technology means making colour "
          "from structure rather than dye: surfaces whose colour comes from layers and lattices a few hundred "
          "billionths of a metre across, which promise brilliant colours, adaptive camouflage and optical switches. "
          "As an industry it remains an extrapolation from laboratory work.",
    quote='"...these colours are onely fantastical ones, that is, such as arise immediately from the refractions of '
          'the light..." - Robert Hooke, Micrographia, 1665',
    strategy="Structural Colour brings the photonic pigment plant, which takes over from the pigment works.",
    icon='A shimmering blue butterfly wing scale in close-up, its ridged structure glowing iridescent. Iridescent blue, '
         'violet and black.')

# ---------------------------------------------------------------- buildings
SPEC = []


def B(**k):
    k.setdefault('gp', None)
    k.setdefault('nuke', False)
    k.setdefault('obs', None)
    k.setdefault('gates', [])
    k.setdefault('props', [])
    SPEC.append(k)


SHOP, DYERS, PRISM, PRUSSIAN, ARTISTS, PIGMENT, STANDARDS, CLAB, PROOF, PHOTONIC = (
    'BUILDING_HZ_COLOURMANS_SHOP', 'BUILDING_HZ_DYERS_COLOUR_ACADEMY', 'BUILDING_HZ_PRISM_CABINET',
    'BUILDING_HZ_PRUSSIAN_BLUE_WORKS', 'BUILDING_HZ_ARTISTS_COLOUR_WORKS', 'BUILDING_HZ_PIGMENT_WORKS',
    'BUILDING_HZ_COLOUR_STANDARDS_OFFICE', 'BUILDING_HZ_COLORIMETRY_LABORATORY', 'BUILDING_HZ_COLOUR_PROOFING_HOUSE',
    'BUILDING_HZ_PHOTONIC_PIGMENT_PLANT')

# ------------------------------------------------------------------ Colour Theory (Renaissance)
B(key='HZ_COLOURMANS_SHOP', kind='REG', name="Colourman's Shop", tech=THE, adv='ADVISOR_CULTURE', sizes=(1, 1, 1, 1),
  obs=(CLM, ARTISTS),
  eff=[('CommerceChanges', commerce(2, 0, 2))], flav=[('CULTURE', 3), ('GOLD', 3)],
  summary='+2 gold, +2 culture; obsolete with Colorimetry -> Artists\' Colour Works',
  pedia="Before colours were sold ready to use, artists or their assistants ground each pigment by hand. The pigment "
        "was mixed with linseed oil into a crumbly mass on a slab of glass or marble and then ground a little at a "
        "time under a glass muller until the paint was smooth, and it was kept in pig bladders or glass syringes. "
        "The colourman sold the raw pigments, oils and varnishes, and in time the ground colours too, and in London "
        "the makers of artists' materials gathered in the streets where the painters lived, such as Rathbone Place, "
        "close to artists like John Constable. A good colourman knew which pigments were permanent and which faded "
        "or darkened.",
  strategy="The dealer in pigments and oils adds gold and culture. It gives way to the Artists' Colour Works when "
           "Colorimetry is known.",
  icon='A shop counter with jars of coloured powder, a glass slab and a stone muller with a smear of blue paint. '
       'Wood brown, ultramarine and ochre.',
  splash=None)

B(key='HZ_DYERS_COLOUR_ACADEMY', kind='REG', name="Dyers' Colour Academy", tech=THE, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 2),
  eff=[('CommerceChanges', commerce(2, 1, 2))], props=[('EDUCATION', 3)], flav=[('GOLD', 3), ('CULTURE', 3)],
  summary='+2 gold, +1 research, +2 culture, education 3; never obsolete (counts for the National Colour Laboratory)',
  pedia="The Gobelins were a family of dyers who settled in the fifteenth century on the banks of the Bievre in "
        "Paris, and in 1662 Colbert bought their works for Louis XIV and made them a royal factory of tapestry and "
        "furniture. In 1824 the chemist Michel Eugene Chevreul was named director of its dye works after complaints "
        "about its colours. He found that the much-criticised black was not at fault: it looked weak and reddish "
        "only when woven beside deep blues and purples. He called the effect simultaneous contrast, published his "
        "law in 1839, and taught it to the weavers; his work became a scientific basis for Impressionist and "
        "Neo-Impressionist painting.",
  strategy="A school of colour for dyers and weavers adds gold, culture and some research. Two of them are needed "
           "for the National Colour Laboratory.",
  icon='Hanks of dyed wool in graded blues and reds hanging above a vat, a tapestry loom behind. Indigo, madder red '
       'and cream.',
  splash=None)

B(key='HZ_PRISM_CABINET', kind='REG', name='Prism Cabinet', tech=THE, adv='ADVISOR_SCIENCE', sizes=(1, 1, 1, 1),
  eff=[('CommerceChanges', commerce(0, 3))], props=[('EDUCATION', 5)], flav=[('SCIENCE', 4)],
  summary='+3 research, education 5; never obsolete (needed for Theory of Colours)',
  pedia="Newton's Opticks, published in English in 1704 and in Latin two years later, is built on experiments with "
        "prisms and lenses. Against the old view that colours arise from the darkening of light by matter, Newton "
        "showed that light itself is composed of different spectral hues, red, orange, yellow, green, blue, indigo "
        "and violet, and that all colours, white included, are mixtures of them; in his critical experiment, the "
        "experimentum crucis, he showed that the colour of light matches its degree of refrangibility. A prism "
        "cabinet is a room where such experiments are set up for students and visitors, with the darkened window, "
        "the prisms on their stands, the lenses and the screens, so that anyone can see for themselves that colour "
        "lies in the light and not in the glass.",
  strategy="A darkened room of prisms and lenses adds research and learning. Theory of Colours needs one in the city.",
  icon='A wooden cabinet with brass-mounted glass prisms throwing a small rainbow onto a white card. Mahogany, brass '
       'and spectrum colours.',
  splash=None)

B(key='HZ_THEORY_OF_COLOURS', kind='WW', name='Theory of Colours', tech=THE, adv='ADVISOR_CULTURE', sizes=(2, 0, 1, 3),
  gates=[('iPrereqPopulation', 6), ('PrereqInCityBuildings', blist([PRISM]))],
  eff=[('CommerceChanges', commerce(0, 2, 5))] + culture_doubling() +   # reviewer: was (0, 3, 6), 1.53 x -> about 1.4 x
      [('GlobalBuildingExtraCommerces', gbec([(DYERS, (0, 0, 1)), (PRISM, (0, 1))]))],
  gp=(ART, 2), props=[('TOURISM', 2), ('EDUCATION', 4)], flav=[('CULTURE', 6), ('SCIENCE', 3)], nuke=True,
  summary='+2 research, +5 culture (doubling), every Dyers\' Colour Academy +1 culture and Prism Cabinet +1 research, '
          'Great Artist points, tourism 2, education 4; needs pop 6 and a Prism Cabinet',
  pedia="Goethe's Zur Farbenlehre, Theory of Colours, was printed by Cotta and published on 16 May 1810, in 250 "
        "copies on grey paper and 500 on white. It has three parts: a didactic section with Goethe's own "
        "observations of coloured shadows, refraction and the coloured fringes seen at the edge of light and dark; "
        "a polemic section against Newton; and a history of the study of colour. For Goethe colour arose where light "
        "and darkness meet: yellow is light dampened by darkness, blue is darkness weakened by light. Some "
        "physicists rejected it, but the book grew out of Goethe's interest in painting and had its influence chiefly "
        "in the arts, on Philipp Otto Runge, J. M. W. Turner, the Pre-Raphaelites and Wassily Kandinsky. Charles "
        "Eastlake's English translation appeared in 1840.",
  strategy="Goethe's book on colour brings culture, research, Great Artists and visitors, and strengthens every "
           "dyers' academy and prism cabinet you own. It needs a Prism Cabinet in the city.",
  icon='A thick old book lying open on a colour wheel painted in watercolour, a small prism beside it. Cream, yellow, '
       'blue and red.',
  splash='Goethe\'s study in Weimar about 1810: a tall man in a dark coat holds a glass prism to his eye before a '
         'window, a white wall behind him fringed with yellow and blue at the edge of the frame, while on the table '
         'lie a hand-painted colour wheel, watercolour boxes and a printed proof of a book. Warm wood, cream, yellow, '
         'blue and grey daylight.')

# ------------------------------------------------------------------ Synthetic Pigments (Renaissance)
B(key='HZ_PRUSSIAN_BLUE_WORKS', kind='REG', name='Prussian Blue Works', tech=SYN, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 1), obs=(CLM, PIGMENT),
  eff=[('YieldChanges', yields(0, 2)), ('CommerceChanges', commerce(2))], props=[('AIR_POLLUTION', 1)],
  flav=[('PRODUCTION', 3), ('GOLD', 3)],
  summary='+2 production, +2 gold, air pollution 1; obsolete with Colorimetry -> Pigment Works',
  pedia="Prussian blue was probably first made by the paint maker Johann Jacob Diesbach in Berlin around 1706. He "
        "was trying to make a red from cochineal, but the potash he used was tainted with blood, and the mixture "
        "turned a deep blue. Johann Leonhard Frisch, for whom Diesbach worked, sold it across Europe, called it "
        "Prussian blue by 1709 and wrote about it to Leibniz, president of the Prussian Academy of Sciences. It was "
        "the first modern synthetic pigment, and it soon replaced expensive ultramarine made from lapis lazuli; in "
        "Japan Hokusai used it widely in his Thirty-six Views of Mount Fuji, among them The Great Wave off Kanagawa.",
  strategy="The first works of a made blue adds production and gold, at the cost of some smoke. It gives way to the "
           "Pigment Works when Colorimetry is known.",
  icon='A stone vat of deep blue liquid with a wooden paddle, blue-stained cakes drying on a rack. Prussian blue, '
       'grey stone and wood.',
  splash=None)

B(key='HZ_ARTISTS_COLOUR_WORKS', kind='REG', name="Artists' Colour Works", tech=SYN, adv='ADVISOR_CULTURE',
  sizes=(1, 1, 1, 1),
  eff=[('CommerceChanges', commerce(1, 0, 2)), ('CommerceModifiers', commerce(0, 0, 10))], gp=(ART, 1),
  flav=[('CULTURE', 5), ('GOLD', 1)],
  summary='+1 gold, +2 culture, +10 percent culture, Great Artist points; replaces the Colourman\'s Shop',
  pedia="In 1841 the American portrait painter John Goffe Rand, who worked in Boston, London and New York, invented "
        "and patented a collapsible metal tube for artists' paint, which replaced pig bladders and glass syringes. "
        "Colour works now ground pigment and oil by machine and sold the paint in tubes that kept it fresh and could "
        "be carried anywhere. For the Impressionists tubed paints offered an easily accessible range of colours for "
        "painting out of doors and encouraged quick, spontaneous choices of colour. The new pigments of the chemists reached the "
        "painters through such works.",
  strategy="A works of tube colours for painters adds culture, a culture bonus and Great Artists. It takes over from "
           "the Colourman's Shop.",
  icon='A paint mill with three granite rollers turning a thick mass of red colour, a crate of filled tubes below. '
       'Granite grey, red and cream.',   # reviewer: the tech icon already shows squeezed tubes
  splash=None)

B(key='HZ_PIGMENT_WORKS', kind='REG', name='Pigment Works', tech=SYN, adv='ADVISOR_GROWTH', sizes=(1, 1, 1, 2),
  obs=(STR, PHOTONIC),
  eff=[('YieldChanges', yields(0, 3)), ('CommerceChanges', commerce(3))], props=[('AIR_POLLUTION', 2)],
  flav=[('PRODUCTION', 4), ('GOLD', 3)],
  summary='+3 production, +3 gold, air pollution 2; replaces the Prussian Blue Works; obsolete with Structural Colour '
          '-> Photonic Pigment Plant',
  pedia="After Prussian blue the chemists made pigment after pigment. Carl Wilhelm Scheele invented a copper arsenite "
        "green in 1775 that coloured wallpapers, textiles and even toys, until its poison was recognised; the last "
        "wallpaper made with it went out of production in the 1890s. Louis Jacques Thenard made an alumina-based "
        "cobalt blue in 1802, and commercial production began in France in 1807. Chrome yellow came from chromium, "
        "found by Louis Nicolas Vauquelin, and viridian was first prepared in Paris in 1838 by a secret and costly "
        "process until C. E. Guignet patented a cheaper one in 1859. Pigment works made such colours by the tonne "
        "for paint, print, cloth and ceramics.",
  strategy="A chemical works for pigments adds production and gold, with smoke. It takes over from the Prussian Blue "
           "Works and gives way to the Photonic Pigment Plant.",
  icon='A brick works with tall chimneys and barrels of bright yellow, green and blue powder in the yard. Brick red, '
       'chrome yellow, green and blue.',
  splash=None)

# ------------------------------------------------------------------ Colorimetry (Industrial)
B(key='HZ_COLOUR_STANDARDS_OFFICE', kind='REG', name='Colour Standards Office', tech=CLM, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1),
  eff=[('CommerceChanges', commerce(2)), ('CommerceModifiers', commerce(10)), ('iTradeRouteModifier', 10)],
  flav=[('GOLD', 5)],
  summary="+2 gold, +10 percent gold, +10 percent trade route yield; needed for Munsell's Atlas of Color",
  pedia="A colour standards office keeps the charts, atlases and matched samples by which a colour can be named "
        "with numbers and sent from one place to another. Ogden Rood divided colour into three constants, purity, "
        "luminosity and hue, and Albert Munsell built a notation on hue, value and chroma, published as A Color "
        "Notation in 1905 and as an atlas of colour charts in 1915. In the 1930s the United States Department of Agriculture adopted "
        "the Munsell system as the official colour system for soil research, and a buyer, a dyer and a printer "
        "could agree on a colour by its code instead of by a scrap of cloth.",
  strategy="An office of colour charts and matched samples adds gold and improves trade. Munsell's Atlas of Color "
           "needs one in the city.",
  icon='A fan of numbered colour sample cards spread on a desk beside a magnifier. Graded hues on white, brass.',
  splash=None)

B(key='HZ_COLORIMETRY_LABORATORY', kind='REG', name='Colorimetry Laboratory', tech=CLM, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 2),
  eff=[('CommerceChanges', commerce(0, 3, 1))], props=[('EDUCATION', 5)], flav=[('SCIENCE', 5), ('CULTURE', 1)],
  summary='+3 research, +1 culture, education 5; never obsolete (counts for the National Colour Laboratory)',
  pedia="A colorimetry laboratory measures colour. The French instrument maker Jules Duboscq built a colorimeter in "
        "1870; a tristimulus colorimeter measures the three values that describe a colour as the eye sees it, and a "
        "spectrophotometer measures how much light a sample reflects or transmits at each wavelength. Behind the "
        "instruments stand experiments with people: in the 1920s William David Wright, with ten observers, and John "
        "Guild, with seven, had subjects adjust red, green and blue lights until they matched a pure colour, and "
        "their combined results became the basis of the standard observer used ever since.",
  strategy="A laboratory of colour measurement adds research, some culture and learning. Two of them are needed for "
           "the National Colour Laboratory.",
  icon='A brass and black laboratory instrument with an eyepiece and two small coloured lamps. Black, brass, red, '
       'green and blue.',
  splash=None)

B(key='HZ_MUNSELL_COLOR_SYSTEM', kind='WW', name="Munsell's Atlas of Color", tech=CLM, adv='ADVISOR_ECONOMY',
  sizes=(2, 0, 1, 3),
  gates=[('iPrereqPopulation', 8), ('PrereqInCityBuildings', blist([STANDARDS]))],
  eff=[('CommerceChanges', commerce(6, 4, 4)), ('CommerceModifiers', commerce(15)), ('iTradeRouteModifier', 25),
       ('GlobalBuildingExtraCommerces', gbec([(STANDARDS, (1,)), (CLAB, (0, 1))]))],
  gp=(ART, 2), props=[('EDUCATION', 6)], flav=[('GOLD', 6), ('CULTURE', 3), ('SCIENCE', 2)], nuke=True,
  summary='+6 gold, +4 research, +4 culture, +15 percent gold, +25 percent trade route yield, every Colour Standards '
          'Office +1 gold and Colorimetry Laboratory +1 research, Great Artist points, education 6; needs pop 8 and a '
          'Colour Standards Office',
  pedia="Albert Henry Munsell, born in Boston in 1858, was a painter who studied and then taught at the Massachusetts "
        "Normal Art School. Earlier colour solids had placed colours in regular shapes, but Munsell was the first to "
        "separate hue, value and chroma into perceptually uniform and independent dimensions, spacing the steps by "
        "measuring how people see them, and the first to show colours systematically in three-dimensional space. "
        "Because surface colours could not be forced into a regular geometric shape, his colour solid is "
        "irregular. He set out his notation in A Color Notation in 1905, and in 1915 the Boston printers Wadsworth, "
        "Howland and Company published his atlas, whose charts cut the colour tree vertically and horizontally into "
        "measured scales of hue, value and chroma. Munsell died in 1918. His scales were revised in the renotations "
        "of 1943 and served as a foundation for later colour spaces, among them CIELAB.",
  strategy="The first measured atlas of colour brings gold, trade, research, culture and Great Artists, and strengthens "
           "every standards office and colorimetry laboratory you own. It needs a Colour Standards Office in the city.",
  icon='An irregular three-dimensional tree of colour chips branching from a grey trunk. Graded hues on a grey '
       'stem.',
  splash='A studio in Boston about 1905: a bearded painter in a grey suit stands beside a wooden stand holding a '
         'large irregular tree of painted colour chips, graded from dark to light up a grey central trunk, while '
         'students at easels copy samples onto numbered cards. Warm wood, grey and a full range of soft hues.')

B(key='HZ_CAPSTONE_PALETTE', kind='NW', name='National Colour Laboratory', tech=CLM, adv='ADVISOR_SCIENCE',
  capstone=WORD, sizes=(1, 0, 0, 2),
  gates=[('PrereqAmountBuildings', amount([(DYERS, 2), (CLAB, 2)])), ('bForceNoPrereqScaling', 1)],
  eff=[('GlobalBuildingExtraCommerces', gbec([(PRISM, (0, 2)), (CLAB, (0, 2)), (DYERS, (0, 0, 2)),
                                              (STANDARDS, (1,)), (ARTISTS, (1,))]))],
  props=[], flav=[('SCIENCE', 5), ('CULTURE', 3)],
  summary='capstone: every Prism Cabinet and Colorimetry Laboratory +2 research, every Dyers\' Colour Academy +2 '
          'culture, every Colour Standards Office and Artists\' Colour Works +1 gold; needs 2 Dyers\' Colour Academies and 2 Colorimetry Laboratories (not scaled by map size)',
  pedia="A national colour laboratory is where colour is defined and kept. Its international partner is the "
        "International Commission on Illumination, the authority on light, illumination, colour and colour spaces, "
        "founded in 1913 as the successor of a commission on photometry of 1900 and based today in Vienna. In 1931 "
        "the commission published colour spaces that define the relationship between the visible spectrum and human "
        "colour vision. They rest on a standard observer, an idealisation of the colour vision of a normal person "
        "built from matching experiments with real observers, and they let any colour be written as three numbers. "
        "Laboratories that keep such standards calibrate the instruments of industry, so that paint, cloth, print "
        "and screens can be checked against the same definitions.",
  strategy="A national laboratory that keeps the standards of colour strengthens every prism cabinet, colorimetry "
           "laboratory and dyers' academy you own. It needs two Dyers' Colour Academies and two Colorimetry "
           "Laboratories in your empire.",
  icon='A glass case holding a row of numbered ceramic calibration tiles in graded colours under a lamp. White, '
       'steel grey and spectrum colours.',   # reviewer: the Colorimetry tech icon is the horseshoe chart
  splash='A quiet laboratory in the 1930s: scientists in white coats sit at instruments with eyepieces, a large '
         'printed horseshoe-shaped chart of colours on the wall, a tray of numbered ceramic tiles under a lamp and '
         'ledgers of figures on the bench. White, steel grey, brass and soft spectrum colours.')

# ------------------------------------------------------------------ Colour Management (Information)
B(key='HZ_COLOUR_PROOFING_HOUSE', kind='REG', name='Colour Proofing House', tech=MGT, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 2),
  eff=[('CommerceChanges', commerce(5, 0, 4)), ('CommerceModifiers', commerce(0, 0, 10))], flav=[('GOLD', 4),
                                                                                                ('CULTURE', 4)],
  summary='+5 gold, +4 culture, +10 percent culture',
  pedia="A colour proofing house makes the proof, a print that shows before the run how the colours will come off "
        "the press. Since Le Blon printed pictures from separate plates for each colour in the 1720s, colour printing "
        "has been made from a few inks laid over one another, and the same picture looks different on paper and on "
        "a screen. With colour management each monitor, camera and press is measured and described by a profile, "
        "and the image is translated from one to another so that the colour on the designer's screen, on the proof "
        "and on the printed sheet agree as closely as their gamuts allow. Publishers, advertisers and makers of "
        "packaging pay for that agreement.",
  strategy="A house of matched proofs adds gold, culture and a culture bonus.",
  icon='A grey viewing booth under daylight lamps with a large proof sheet clipped up for inspection. Grey, cyan, '
       'magenta, yellow and black.',   # reviewer: the tech icon already pairs a screen and a printed sheet
  splash=None)

# ------------------------------------------------------------------ Structural Colour (Nanotech)
B(key='HZ_PHOTONIC_PIGMENT_PLANT', kind='REG', name='Photonic Pigment Plant', tech=STR, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 2),
  eff=[('YieldChanges', yields(0, 6)), ('CommerceChanges', commerce(6, 0, 3)), ('iHealth', 2)],
  props=[('AIR_POLLUTION', -2)], flav=[('PRODUCTION', 5), ('GOLD', 3)],
  summary='+6 production, +6 gold, +3 culture, +2 health, air pollution -2; replaces the Pigment Works',
  pedia="A photonic pigment plant would make colour from structure instead of dye: films, flakes and fibres whose "
        "layers and lattices, far finer than a hair, reflect chosen wavelengths of light by interference, as the "
        "scales of a Morpho butterfly or the barbs of a peacock feather do. A first step was taken in the textile "
        "trade, where in 2010 a dress was made from an undyed fabric woven from structurally coloured fibres, built "
        "of tens of layers of polyester and nylon in imitation of the butterfly's wing scales. A plant of this kind "
        "is an extrapolation from such work: colour made without the toxic metals of the old pigment works.",
  strategy="A plant that makes colour from structure adds production, gold, culture and health while cleaning the "
           "air. It takes over from the Pigment Works.",
  icon='Iridescent flakes pouring from a steel hopper into a clear drum, shimmering blue and green. Steel grey, '
       'iridescent blue and green.',
  splash=None)



def is_space(e):
    return False


# ====================================================================================== WRITE
def main():
    import emit_jo as X
    if sorted(TECHS) != sorted(PLAN_MINE):
        sys.exit('techs not matching the plan: %s / %s' % (sorted(TECHS), sorted(PLAN_MINE)))
    entries, art = X.write_all(sys.modules[__name__])
    print('written: %d buildings, %d text entries, %d art rows' % (len(SPEC), len(entries), len(art) - 1))
    for e in SPEC:
        print('  %-3s %-36s %-32s %6d  %s' % (e['kind'], e['key'], e['tech'], cost(e), e['summary']))


if __name__ == '__main__':
    sys.path.insert(0, HERE)
    sys.modules.setdefault('gen_jo', sys.modules[__name__])
    main()
