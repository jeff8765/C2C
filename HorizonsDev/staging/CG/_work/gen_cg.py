# -*- coding: ascii -*-
"""Generator for Horizons batch CG (round 8 "Crescendo"): the thread "the Grove" - horticulture and designed landscapes.

    python gen_cg.py

ONE table (the data section below) holds every name, number and text of the batch. It writes:
  Modules\\Horizons\\Horizons_CG_CIV4BuildingInfos.xml     9 ordinary buildings, 4 World Wonders, 2 National Wonders
  XML\\GameText\\Modules\\Horizons\\Horizons_CG_CIV4GameText.xml   buildings + the four texts of the 7 technologies
  techs_CG.tsv, art_CG.tsv, rehome_CG.tsv, gp_names_CG.tsv, hints_CG.json
Edit here and re-run; never hand-edit the generated files. notes_CG.md is written by hand.
Pattern: round 7 batch TK (gen_tk.py) and round 8 batch CZ (gen_cz.py); round-8 changes: plan TECH_PLAN_R8.tsv,
space buildings, the capstone's tradition promotion (guide 4.3).
"""
import io, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
CG = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(CG))
PLAN = os.path.join(HZ, 'content', 'r8', 'TECH_PLAN_R8.tsv')
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
COST_BASE = dict((int(k), v) for k, v in R['cost_base'].items())
MULT = {'REG': 1, 'NW': 2, 'WW': 6}

# switches (guide 4.3 / 3 item 2; DECISIONS_R8 7): the capstone carries the tradition promotion of batch NT
USE_TRADITION = True
TRADITION = 'PROMOTION_HZ_TRADITION_GROVE'
CAPSTONE = 'HZ_CAPSTONE_GROVE'

EARTH = ['MAPCATEGORY_EARTH']
MARS = ['MAPCATEGORY_MARTIAN']
SOL = ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_LUNAR', 'MAPCATEGORY_MARTIAN', 'MAPCATEGORY_VENUSIAN',
       'MAPCATEGORY_JOVIAN', 'MAPCATEGORY_TITANIC', 'MAPCATEGORY_SOLAR_SYSTEM']


def plan_rows():
    rows = {}
    lines = io.open(PLAN, encoding='utf-8').read().splitlines()
    head = lines[0].split('\t')
    for ln in lines[1:]:
        if not ln.strip():
            continue
        d = dict(zip(head, ln.split('\t')))
        if d.get('thread') == 'CG':
            rows[d['type']] = d
    return rows


PLAN_CG = plan_rows()


def cost(tech, kind):
    """The mod's cost table at the technology's cost_col (TECH_PLAN_R8.tsv), x1 / x2 / x6."""
    return COST_BASE[int(PLAN_CG[tech]['cost_col'])] * MULT[kind]


# ------------------------------------------------------------------ XML value helpers (TK / CZ pattern)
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


def features(items):
    return ('raw', [('PrereqFeature', [('FeatureType', f), ('bPrereqFeature', 1)]) for f in items])


def bonus_health(pairs):
    return ('raw', [('BonusHealthChange', [('BonusType', b), ('iHealthChange', n)]) for b, n in pairs])


def bonus_happy(pairs):
    return ('raw', [('BonusHappinessChange', [('BonusType', b), ('iHappinessChange', n)]) for b, n in pairs])


def bonus_yield(pairs):
    return ('raw', [('BonusYieldChange', [('BonusType', b), ('YieldChanges', yields(*y))]) for b, y in pairs])


def flavors(pairs):
    return ('raw', [('Flavor', [('FlavorType', 'FLAVOR_' + f), ('iFlavor', n)]) for f, n in pairs])


def props(pairs):
    return ('raw', [('PropertySource', [('PropertySourceType', 'PROPERTYSOURCE_CONSTANT'), ('PropertyType', 'PROPERTY_' + p),
                                        ('iAmountPerTurn', a)]) for p, a in pairs])


def culture_doubling(n):
    return [('CommerceChangeDoubleTimes', commerce(0, 0, 1000))] if n else []


PG, GH, LG, SV, PP, GB, EC = ('TECH_HZ_PARADISE_GARDENS', 'TECH_HZ_GLASSHOUSES', 'TECH_HZ_LANDSCAPE_GARDENS',
                              'TECH_HZ_SILVICULTURE', 'TECH_HZ_PUBLIC_PARKS', 'TECH_HZ_GENE_BANKS',
                              'TECH_HZ_ECOPOIESIS')
WOODS = ['FEATURE_FOREST', 'FEATURE_FOREST_ANCIENT', 'FEATURE_FOREST_YOUNG']

# ====================================================================================== THE TABLE
# ---------------------------------------------------------------- technologies
# type: (advisor, flavors, effect, quote_source, pedia, quote, strategy, icon brief)
TECHS = {}
TECHS[PG] = (
    'ADVISOR_CULTURE', 'FLAVOR_CULTURE:5;FLAVOR_GROWTH:3;FLAVOR_GOLD:1', 'bGoodyTech:1',
    'Francis Bacon, Essays (1625), "Of Gardens", first sentences (Project Gutenberg ebook 575)',
    "A paradise was first a Persian garden. The Old Persian word for a walled enclosure passed into Greek as "
    "paradeisos and into Latin as paradisus, and in the end gave the languages of Europe their name for the garden of "
    "Eden. The oldest such garden whose plan survives lay at Pasargadae, the capital of Cyrus the Great in the sixth "
    "century BC: a geometric layout among palaces and pavilions, its main and side axes marked by stone watercourses, "
    "the first known form of the fourfold garden, the chahar bagh. In a dry land a garden like this lived on water "
    "brought from far away, and underground channels, the qanats, carried it beneath the hills to the rows of trees. "
    "The form outlived the Persian kings. By the thirteenth century gardens of four quarters and running water had "
    "spread with Islam across North Africa into Spain, and in the sixteenth century Babur, the first Mughal emperor, "
    "brought them to India, where the garden of the Taj Mahal follows the same plan. The roses and other flowers grown "
    "in such gardens were the stock of Floristry.",
    '"God Almighty first planted a garden. And indeed it is the purest of human pleasures." - Francis Bacon',
    "Paradise Gardens brings the Chahar Bagh, a walled garden that cheers and refreshes towns on fresh water, and the "
    "Gardens of Pasargadae; it leads on to Floristry.",
    'A square walled garden seen from above, cut into four green quarters by two crossing channels of blue water with a '
    'small fountain where they meet. Green, turquoise and sand.')
TECHS[GH] = (
    'ADVISOR_GROWTH', 'FLAVOR_GROWTH:5;FLAVOR_SCIENCE:3;FLAVOR_CULTURE:2', '',
    'Pliny the Elder, Natural History XIX.23, on the cucumbers of the emperor Tiberius, trans. John Bostock and H. T. '
    'Riley (1855), Perseus Digital Library text 1999.02.0137, book 19, chapter 23',
    "Gardeners have long tried to cheat the winter. In Rome the emperor Tiberius had his cucumbers wheeled into the sun "
    "by day and sheltered under glazed frames in the cold. The first house heated for plants that is known in detail "
    "is Korean: the Sanga Yorok, a household manual written about 1459 by the royal physician Jeon Sun-ui, describes a "
    "greenhouse with walls of cob, windows of oiled paper and an ondol flue under the floor, with a steaming cauldron "
    "to keep the air moist. In Europe the fashion for oranges and lemons made the orangery a fixture of princely "
    "gardens, and the physic and botanical gardens needed warmth for the plants that arrived from the tropics. In the "
    "four hothouses of the Dutch banker George Clifford at Hartekamp near Haarlem a banana was grown indoors in 1736, and Carl "
    "Linnaeus stayed there until 1738 to catalogue the collection. Cheaper glass and cast iron then made the glasshouse "
    "enormous: Joseph Paxton's Great Conservatory at Chatsworth (1836-1841) was for a time the largest glass building "
    "in the world. Growing plants under cover led at last to Hydroponics.",
    '"...in winter, they were withdrawn, and placed under the protection of frames glazed with mirror-stone." - Pliny '
    'the Elder',
    "Glasshouses brings the Orangery, which makes a city happier and earns a little gold wherever glassware is at hand; "
    "it leads on to Hydroponics.",
    'A small glasshouse with a curved glass roof and white iron ribs, a green palm leaf pressing against the panes. '
    'Glass blue, white and leaf green.')
TECHS[LG] = (
    'ADVISOR_CULTURE', 'FLAVOR_CULTURE:6;FLAVOR_GOLD:2;FLAVOR_GROWTH:2', '',
    'Alexander Pope, An Epistle to the Right Honourable Richard, Earl of Burlington (first edition, December 1731), '
    'lines 57-58; checked by the reviewer 2026-11-15 in the Wikisource transcription of the first edition (later '
    'editions, Moral Essays IV, punctuate with semicolons)',
    "A landscape garden is composed like a painting and walked through like a poem. In China officials and poets had "
    "long built gardens as retreats: in Suzhou the retired official Wang Xianchen laid out the Humble Administrator's "
    "Garden around a lotus pond in the 1510s, and in 1631 the designer Ji Cheng wrote the Yuanye, The Craft of Gardens, "
    "the first book devoted to the art, which made borrowed scenery, a distant pagoda or hill drawn into the view, its "
    "first rule. In England Whig lords of the early eighteenth century, back from the Grand Tour with a taste for the "
    "paintings of Claude, turned against the symmetry of the French formal garden. Charles Bridgeman, William Kent and "
    "Lancelot Brown, called Capability, made gardens of lawns that ran to the horizon, serpentine lakes, clumps of "
    "trees and temples placed as in a picture, while a sunken fence, the ha-ha, kept cattle out without breaking the "
    "view. The style spread across Europe as the English garden. The taste for wild scenery it taught fed "
    "Romanticism, and the wish to keep such scenery fed Wildlife Conservation.",
    '"Consult the Genius of the Place in all, That tells the Waters or to rise, or fall..." - Alexander Pope',
    "Landscape Gardens brings the Scholar's Garden, a place of study and culture, and Stowe Gardens, a wonder for "
    "statesmen and visitors; it leads on to Wildlife Conservation.",
    'A small round classical temple on a green hill above a curving lake, a dark clump of trees beside it. Green, stone '
    'white and lake blue.')
TECHS[SV] = (
    'ADVISOR_ECONOMY', 'FLAVOR_PRODUCTION:5;FLAVOR_GROWTH:3;FLAVOR_GOLD:2', '',
    'John Evelyn, Sylva, or A Discourse of Forest-Trees (1664; text of the 4th edition, 1706, reprinted 1908, Project '
    'Gutenberg ebook 20778), on planting betimes; capitals and italics of the original modernised',
    "Silviculture is the growing of forests as a crop that never runs out. By the seventeenth century the furnaces, "
    "mines and shipyards of Europe were eating their woods faster than they grew. In England John Evelyn's Sylva, read "
    "to the Royal Society in 1662 and printed in 1664, urged landowners to raise timber trees; in France Jean-Baptiste "
    "Colbert, minister of finance and of the navy, prepared the Forest Ordinance of 1669, which put the royal woods "
    "under one code of management. In Saxony a shortage of timber for the silver mines led the mining administrator "
    "Hans Carl von Carlowitz to publish Sylvicultura oeconomica in 1713, the first full treatise on forestry, which "
    "asked that wood be cut no faster than it grows and gave the world the word for sustainability. Schools turned the "
    "idea into a profession: Heinrich Cotta's at Tharandt from 1811, the French school at Nancy. Dietrich Brandis, "
    "Inspector General of Forests in India from 1864, and Gifford Pinchot, first chief of the United States Forest "
    "Service in 1905, carried it across continents, and their care for whole landscapes led into Wildlife "
    "Conservation.",
    '"Men seldom plant trees till they begin to be wise, that is, till they grow old, and find by experience the '
    'prudence and necessity of it." - John Evelyn',
    "Silviculture brings the Forester's Lodge, which turns nearby woods into steady timber and cleaner air, and the "
    "Tharandt Forest Academy; it leads on to Wildlife Conservation.",
    'A young fir seedling growing beside a cut stump with its rings showing, a forester\'s marking hammer resting on '
    'the stump. Forest green, timber brown and steel grey.')
TECHS[PP] = (
    'ADVISOR_GROWTH', 'FLAVOR_GROWTH:5;FLAVOR_CULTURE:4;FLAVOR_GOLD:1', 'iHealth:1',
    'Frederick Law Olmsted, Walks and Talks of an American Farmer in England (New York: Putnam, 1852), chapter on '
    'Birkenhead Park, "The People\'s Garden", p. 81 (Internet Archive walkstalksofamer00olmsuoft)',
    "A public park is a landscape garden that belongs to everyone. Royal parks had sometimes been opened to the public, "
    "but the crowded industrial city needed open ground of its own. In Munich the Englischer Garten, begun in 1789 "
    "under Benjamin Thompson, later Count Rumford, became one of the largest city parks in the world. In 1843 the town "
    "commissioners of Birkenhead, across the Mersey from Liverpool, obtained an act of Parliament to buy marshy land "
    "with public money; Joseph Paxton laid out the park, building plots sold round its edge paid for it, and it opened "
    "in 1847. A young American farmer, Frederick Law Olmsted, walked through it in 1850, and in 1858 he and Calvert "
    "Vaux won the competition for New York's Central Park with their Greensward Plan. In Paris Adolphe Alphand's parks "
    "service turned a worked-out quarry into the Buttes-Chaumont (1867). Parks drained marshes, brought fresh air into "
    "crowded districts and made room for games and sport, and the standards of open space they set became part of "
    "the planning of New Urbanism.",
    '"And all this magnificent pleasure-ground is entirely, unreservedly, and for ever the people\'s own. The poorest '
    'British peasant is as free to enjoy it in all its parts as the British queen." - Frederick Law Olmsted',
    "Public Parks makes every city a little healthier and brings Allotment Gardens, the Parks Department, Central Park "
    "and the Royal Horticultural Society, the crown of the Grove; it leads on to New Urbanism.",
    'A green park bench under a broad shady tree beside a curving gravel path, a black iron lamp post behind. Green, '
    'gravel beige and black.')
TECHS[GB] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:6;FLAVOR_GROWTH:4', '',
    'Thomas Jefferson, summary of his public services (c. 1800), in Memoir, Correspondence, and Miscellanies from the '
    'Papers of Thomas Jefferson (1829), vol. 1, p. 144, as given by Wikiquote, "Thomas Jefferson"',
    "A gene bank keeps living variety in store. The idea goes back to the Russian botanist Nikolai Vavilov, who saw "
    "that the old local varieties of a crop and its wild relatives carry the resistance to disease and drought that "
    "breeders need, and that they are richest where the crop was first grown. The value of a stored sample can appear "
    "decades later: a wheat collected in eastern Turkey in 1948 and kept in an American seed collection proved in the "
    "early 1960s to resist stripe rust and several other diseases. As the new high-yielding varieties spread through "
    "the fields of Asia and Latin America, the old ones vanished, and the international research centres united in "
    "1971 as the CGIAR built gene banks for rice, wheat, maize, potatoes and other crops. Dry seeds are kept cold for "
    "decades; crops that cannot be stored as seed live on in field collections or as tissue in test tubes; sperm, eggs "
    "and cells of animals are frozen in liquid nitrogen, as the Frozen Zoo of San Diego has done since the 1970s. The "
    "hope of bringing lost species back from stored cells led to Novo Paleontology.",
    '"The greatest service which can be rendered any country is to add an useful plant to its culture; especially, a '
    'bread grain; next in value to bread is oil." - Thomas Jefferson',
    "Gene Banks brings the Field Genebank, which adds research and food and shields cities that grow potatoes and "
    "bananas, and the Vavilov Institute; it leads on to Novo Paleontology.",
    'A glass test tube full of seeds standing in a frost-covered metal rack, wisps of cold vapour rising round it. Ice '
    'blue, seed brown and white.')
TECHS[EC] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:6;FLAVOR_GROWTH:5', '',
    'C. P. McKay, O. B. Toon and J. F. Kasting, "Making Mars habitable", Nature 352 (8 August 1991), 489-496, first '
    'sentence of the abstract (PubMed 11538095)',
    "Ecopoiesis means the making of a home: the founding of a self-sustaining ecosystem on a world that has none. The "
    "word was coined in 1990 by the Canadian geneticist Robert Haynes for the first, biological step of terraforming, "
    "and in 1991 Christopher McKay, Owen Toon and James Kasting asked in the journal Nature how Mars could be warmed "
    "and given a thicker atmosphere until plants could grow there. As on bare rock on Earth, pioneers would come "
    "first: cyanobacteria, algae, lichens and mosses that bear cold, drought and ultraviolet light, which build soil "
    "and release oxygen, and only after them grasses, shrubs and trees. Experiments in Mars simulation chambers have "
    "shown how hardy some of them are, and a sealed field test on Mars itself was studied for NASA from 2014. On a "
    "dead world the process would take centuries and could not be undone, and the Outer Space Treaty of 1967 already "
    "asks that other worlds be explored so as to avoid their harmful contamination: a world is seeded only once it is "
    "sure that it holds no life of its own. Ecopoiesis grows out of the closed ecosystems of habitats and leads to "
    "Astroecology.",
    '"Mars is believed to be lifeless, but it may be possible to transform it into a planet suitable for habitation by '
    'plants, and conceivably humans." - McKay, Toon and Kasting, 1991',
    "Ecopoiesis brings the Ecopoiesis Test Beds to Martian cities and the Pioneer Strain Library to every space city, "
    "and it is the technology of the Garden's Institute of Planetary Ecology; it leads on to Astroecology.",
    'A clear sealed dome standing on rust-red ground with a small patch of green lichen and moss growing inside it. '
    'Mars red, glass and green.')

# ---------------------------------------------------------------- buildings
# key = Type without BUILDING_; kind REG / NW / WW; sizes = iCost Size/Count/Materials/Complexity; cats = map categories
SPEC = []


def B(**k):
    k.setdefault('cats', EARTH)
    SPEC.append(k)


# ------------------------------------------------------------------ Paradise Gardens (Classical)
B(key='HZ_CHAHAR_BAGH', kind='REG', name='Chahar Bagh', tech=PG, adv='ADVISOR_CULTURE',
  sizes=(1, 1, 1, 1), gates=[('bFreshWater', 1)],
  eff=[('iHappiness', 1), ('iHealth', 1), ('CommerceChanges', commerce(0, 0, 2))],
  props=[], flav=[('CULTURE', 3), ('GROWTH', 3)],
  summary='+1 happy, +1 health, +2 culture; needs fresh water; never obsolete (capstone anchor)',
  pedia="The chahar bagh, Persian for four gardens, is the garden of the Persian world: a rectangle walled against the "
        "desert and cut into four quarters by channels of running water that meet at a pool or a pavilion in the "
        "centre. Its oldest known plan is the royal garden of Pasargadae. Under Islam the form travelled from Spain to "
        "India, and the garden of the Taj Mahal at Agra still follows it. Mughal gardens were held to need four "
        "things: shade, fruit, fragrance and running water. Trees were planted in sunken ditches that held the water "
        "and slowed its evaporation, and the water itself, drawn from a qanat, a well or a river, ran from channel to "
        "channel and pool to pool through the whole garden. In 2011 nine historic Persian gardens in Iran were "
        "inscribed together on the World Heritage List.",
  strategy="A walled garden of water and shade makes this city happier, healthier and more cultured. It needs fresh "
           "water, and the Royal Horticultural Society asks for several.",
  icon='A small walled garden seen from a low angle: four square green beds around a turquoise pool, narrow water '
       'channels between them and two dark cypresses at the far wall. Green, turquoise and warm sand.',
  splash=None)

B(key='HZ_GARDENS_OF_PASARGADAE', kind='WW', name='Gardens of Pasargadae', tech=PG, adv='ADVISOR_CULTURE',
  sizes=(2, 0, 1, 2), gates=[('iPrereqPopulation', 4), ('PrereqInCityBuildings', blist(['BUILDING_HZ_CHAHAR_BAGH']))],
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(0, 0, 3))] + culture_doubling(1) +
      [('BuildingHappinessChanges', bhappy([('BUILDING_HZ_CHAHAR_BAGH', 1)]))],
  gp=('UNIT_ARTIST', 2), props=[('TOURISM', 4)], flav=[('CULTURE', 5), ('GROWTH', 2)], nuke=True,
  summary='+1 happy, +3 culture (doubles), +1 happy in every city with a Chahar Bagh, Great Artist points, tourism 4; '
          'needs pop 4 and a Chahar Bagh',
  pedia="Pasargadae, in the uplands of Fars about ninety kilometres north-east of Shiraz, was the first capital of the "
        "Persian Empire, the city of Cyrus the Great, who ruled from 559 to 530 BC. Its palaces did not stand inside a "
        "walled town but among gardens that stretched for some three kilometres, from the tomb of Cyrus to the fortress "
        "hill of Tall-i Takht. Excavations by an Iranian team under Ali Sami (1949-1955) and a British team under "
        "David Stronach (1961-1963) uncovered palaces, pavilions and the royal garden beside them: a geometric plan "
        "whose main and secondary axes were marked by stone watercourses, probably shaded by cypress, pomegranate and "
        "cherry. It is the earliest known chahar bagh, the fourfold garden, and so the ancestor of the gardens of "
        "Granada and Agra. Pasargadae became a World Heritage Site in 2004.",
  strategy="The first paradise makes this city a centre of culture and Great Artists, and every Chahar Bagh you own "
           "makes its city happier. It needs a Chahar Bagh.",
  icon='A low stone pavilion with slender columns among rows of cypress trees, a straight stone water channel running '
       'toward the viewer. Sand gold, dark green and blue.',
  splash='The royal garden of Pasargadae in the sixth century BC at evening: a broad green garden inside low mudbrick '
         'walls, cut by straight stone-lined water channels with small square basins at intervals, rows of cypress '
         'and pomegranate trees, a columned pavilion of pale and dark stone at the end of the main axis. Courtiers in '
         'long Persian robes walk the paths; the dry tawny hills of Fars rise beyond. Warm gold light, sand, green and '
         'turquoise.')

# ------------------------------------------------------------------ Glasshouses (Renaissance)
B(key='HZ_ORANGERY', kind='REG', name='Orangery', tech=GH, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 1), gates=[('Bonus', 'BONUS_GLASSWARE')],
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(1, 0, 1)),
       ('BonusHealthChanges', bonus_health([('BONUS_LEMONS', 1)])),
       ('BonusHappinessChanges', bonus_happy([('BONUS_BANANA', 1)]))],
  props=[], flav=[('GROWTH', 3), ('CULTURE', 2), ('GOLD', 2)],
  summary='+1 happy, +1 gold, +1 culture, +1 health with Lemons, +1 happy with Bananas; needs Glassware; never obsolete',
  pedia="An orangery is a garden building in which orange and lemon trees, kept in tubs, spend the winter. Citrus "
        "came north from the gardens of the Italian Renaissance, and the Dutch, French and Germans built ever larger "
        "houses for it, with tall south-facing windows, solid north walls and stoves or underfloor flues for the "
        "coldest weeks; in May the trees were carried out onto the terrace and in autumn back in again. Because glass "
        "and fuel were dear, an orangery was a sign of wealth, and owners showed their guests round it as they would "
        "a temple or a grotto, and sometimes dined there in bad weather. The orangery of Versailles, built by Jules "
        "Hardouin-Mansart in the 1680s, still shelters more than a thousand trees in boxes every winter. The "
        "conservatory, glazed overhead as well, grew out of it.",
  strategy="A winter house for citrus trees makes this city happier and adds a little gold and culture, more with "
           "lemons or bananas at hand. It needs glassware, and the Royal Horticultural Society asks for several.",
  icon='A long classical garden building with tall arched windows, small orange trees in square white tubs standing on '
       'the terrace in front. Cream stone, orange and green.',
  splash=None)

# ------------------------------------------------------------------ Landscape Gardens (Renaissance)
B(key='HZ_SCHOLARS_GARDEN', kind='REG', name="Scholar's Garden", tech=LG, adv='ADVISOR_CULTURE',
  sizes=(1, 1, 1, 1), gates=[('PrereqInCityBuildings', blist(['BUILDING_LIBRARY']))],
  eff=[('CommerceChanges', commerce(0, 1, 2))],
  props=[('EDUCATION', 3)], flav=[('CULTURE', 3), ('SCIENCE', 2)],
  summary='+1 research, +2 culture, +3 education; needs a Library',
  pedia="For more than a thousand years the officials, poets and painters of China made gardens in which to withdraw "
        "from public life. Behind a white wall a study or a library stood at the heart of the garden, joined by "
        "covered galleries to pavilions round a pond, and strangely shaped rocks dredged from Lake Tai stood for "
        "mountains. Such a garden was not meant to be seen all at once but walked as a sequence of framed views: a "
        "pond, a rock, a grove of bamboo, a tree in blossom. The designer Ji Cheng, in his Yuanye of 1631, the first "
        "book devoted to the craft, taught that a garden should borrow scenery from beyond its walls: a distant "
        "pagoda or hill, a stream, the morning mist, or the chanting heard from a nearby temple. Eight classical "
        "gardens of Suzhou and one in nearby Tongli are now a World Heritage Site.",
  strategy="A scholar's retreat beside the library adds culture, a little research and education to the city. It "
           "needs a Library.",
  icon='A round moon gate in a white garden wall, through it a pond, a twisted grey rock and a small pavilion with '
       'upturned eaves. White, grey and jade green.',
  splash=None)

B(key='HZ_STOWE_GARDENS', kind='WW', name='Stowe Gardens', tech=LG, adv='ADVISOR_CULTURE',
  sizes=(2, 0, 1, 2), gates=[('iPrereqPopulation', 6),
                             ('PrereqOrBuildings', blist(['BUILDING_HZ_SCHOLARS_GARDEN', 'BUILDING_CASTLE_GARDEN',
                                                          'BUILDING_CITY_PARK']))],
  eff=[('iHappiness', 2), ('CommerceChanges', commerce(0, 0, 5))] + culture_doubling(1),
  gp=('UNIT_GREAT_STATESMAN', 2), props=[('TOURISM', 10)], flav=[('CULTURE', 5), ('GOLD', 2)], nuke=True,
  summary="+2 happy, +5 culture (doubles), Great Statesman points, tourism 10; needs pop 6 and a Scholar's Garden, "
          "Castle Garden or City Park",
  pedia="Stowe in Buckinghamshire is the place where the English landscape garden can be seen growing up. For Richard "
        "Temple, Viscount Cobham, Charles Bridgeman laid out a formal park from 1711, with buildings by John Vanbrugh "
        "and James Gibbs; from 1731 William Kent softened it, and his Elysian Fields followed the natural lines of a "
        "valley; in 1741 the young Lancelot Brown became head gardener and stayed ten years before setting up on his "
        "own. Cobham's circle opposed the government of Robert Walpole, and the temples made the garden a sermon in "
        "stone: a Temple of British Worthies, a Temple of Ancient Virtue and beside it a deliberately ruined Temple of "
        "Modern Virtue. Kent's Chinese House was perhaps the first chinoiserie building in England. Visitors came from "
        "the start: an inn was built for them in 1717, and Thomas Jefferson bought the guidebooks.",
  strategy="A garden that preached politics in stone trains Great Statesmen, draws visitors and adds lasting culture. "
           "It needs a Scholar's Garden, a Castle Garden or a City Park.",
  icon='A Palladian bridge with a white colonnaded roof crossing a still lake, a classical temple on the slope behind '
       'among trees. White stone, green and pale blue.',
  splash='Stowe in the 1740s on a summer afternoon: a long winding lake crossed by a Palladian bridge, classical '
         'temples set among clumps of beech and oak on rolling lawns, and across the water the curved Temple of British '
         'Worthies with its row of busts in niches. Visitors in tricorne hats and wide skirts walk with a guidebook in '
         'hand while gardeners scythe the grass. Soft English light, green, white stone and blue.')

# ------------------------------------------------------------------ Silviculture (Renaissance)
B(key='HZ_FORESTERS_LODGE', kind='REG', name="Forester's Lodge", tech=SV, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1), gates=[('PrereqOrFeature', features(WOODS))],
  eff=[('iHealth', 1), ('YieldChanges', yields(0, 2)),
       ('BonusYieldChanges', bonus_yield([('BONUS_PRIME_TIMBER', (0, 1))]))],
  props=[('AIR_POLLUTION', -5)], flav=[('PRODUCTION', 4), ('GROWTH', 2)],
  summary='+2 production, +1 health, +1 production with Prime Timber, -5 air pollution; needs forest in reach',
  pedia="Once forests were managed for a steady yield, every district needed someone on the spot to manage them. In "
        "the German lands this was the forester, who lived in a lodge in the woods in his care and answered to the "
        "forest office of the district. He marked the trees to be felled and measured the timber, raised seedlings in "
        "a nursery and replanted the clearings, kept the books of what had been cut and what was still growing, and "
        "watched for fire, poachers and thieves of wood. The plan of each forest divided it into compartments and "
        "fixed the yearly cut so that the stock of timber would never shrink, the principle Carlowitz had called "
        "sustainability. With German-trained foresters such as Dietrich Brandis and William Schlich the same methods "
        "spread to India and the British Empire, and through their pupils to North America.",
  strategy="A forester who cuts no more than the woods regrow turns nearby forest into steady production and cleaner "
           "air, more with prime timber at hand. It needs forest within the city's reach.",
  icon='A small half-timbered lodge at the edge of a dark spruce forest, a stack of cut logs beside the door and a pair '
       'of antlers over it. Timber brown, dark green and white.',
  splash=None)

B(key='HZ_THARANDT_FOREST_ACADEMY', kind='NW', name='Tharandt Forest Academy', tech=SV, adv='ADVISOR_SCIENCE',
  sizes=(1, 0, 0, 1), gates=[('iPrereqPopulation', 5), ('PrereqInCityBuildings', blist(['BUILDING_HZ_FORESTERS_LODGE']))],
  eff=[('CommerceChanges', commerce(0, 3)), ('SpecialistCounts', specialists([('SPECIALIST_SCIENTIST', 1)])),
       ('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_FORESTERS_LODGE', (0, 1))]))],
  gp=('UNIT_SCIENTIST', 1), props=[('EDUCATION', 10)], flav=[('SCIENCE', 4), ('PRODUCTION', 3)], nuke=False,
  summary="+3 research, 1 Scientist slot, every Forester's Lodge +1 research, +10 education, Great Scientist points; "
          "needs pop 5 and a Forester's Lodge",
  pedia="In 1810 the forester Heinrich Cotta entered the forest service of Saxony, and in 1811 he opened a school of "
        "forestry at Tharandt, a small town in a wooded valley near Dresden, together with an arboretum, the "
        "Forstbotanischer Garten, that is among the oldest in the world. At first the school was his own, run on a "
        "private basis; in 1816, after the Napoleonic Wars, it gained the support of the Saxon state and became the "
        "Royal Saxon Academy of Forestry. It drew students from all over Europe, and Goethe visited in 1813, as did "
        "Alexander von Humboldt. Cotta, a pioneer of scientific forestry, called himself a child of the forest, born "
        "where no roof covered him and old oaks and beeches shaded the spot. The academy lives on as the forestry "
        "department of the Technical University of Dresden, and its arboretum still grows in the valley.",
  strategy="Saxony's school of foresters trains Great Scientists, educates the city and adds research to every "
           "Forester's Lodge you own. It needs a Forester's Lodge. A National Wonder.",
  icon='An open forestry textbook with a drawing of a conifer, lying on a tree stump in front of a stately academy '
       'building among tall trees. Green, parchment and brown.',
  splash='The forest academy at Tharandt in the 1820s: a plain stately building at the foot of a steep wooded valley, '
         'students in frock coats with notebooks and measuring tapes gathered round a professor beside a young '
         'arboretum of labelled trees, a stream and the roofs of a small Saxon town below, beech and spruce forest '
         'climbing the slopes. Morning light, deep greens and stone grey.')

# ------------------------------------------------------------------ Public Parks (Industrial)
B(key='HZ_ALLOTMENT_GARDENS', kind='REG', name='Allotment Gardens', tech=PP, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 1), gates=[('PrereqInCityBuildings', blist(['BUILDING_COMMUNITY_GARDEN']))],
  eff=[('iHappiness', 1), ('iHealth', 1), ('YieldChanges', yields(2))],
  props=[], flav=[('GROWTH', 5), ('PRODUCTION', 1)],
  summary='+2 food, +1 health, +1 happy; needs a Community Garden; never obsolete',
  pedia="An allotment is a small plot of land that a town or parish lets at a low rent to someone without a garden of "
        "their own, to grow vegetables, fruit and flowers. In Britain the enclosure of common land had taken from the "
        "poor much of the ground they once cultivated, and allotments were the answer of reformers and, in the end, of "
        "the law. In 1873 there were about 244,000 plots and by 1918 about one and a half million, and the Small "
        "Holdings and Allotments Act of 1908 brought the law on them together. In Leipzig a movement named after the "
        "physician Moritz Schreber leased land from 1864 so that the children of the city could play and garden in the "
        "open air, and its Schrebergarten colonies spread across Germany. In both world wars the plots helped to feed "
        "cities cut off from the countryside.",
  strategy="Rented garden plots let the townspeople grow their own vegetables: more food, health and contentment. It "
           "needs a Community Garden, and the Royal Horticultural Society asks for several.",
  icon='A row of small vegetable plots with bean poles, cabbages and a little wooden shed, a watering can in the '
       'foreground. Green, earth brown and tin grey.',
  splash=None)

B(key='HZ_PARKS_DEPARTMENT', kind='REG', name='Parks Department', tech=PP, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 1), gates=[('PrereqInCityBuildings', blist(['BUILDING_CITY_PARK']))],
  eff=[('iHealth', 2), ('iHappiness', 1), ('CommerceChanges', commerce(-1, 0, 1))],
  props=[('AIR_POLLUTION', -10)], flav=[('GROWTH', 3), ('CULTURE', 2)],
  summary='+2 health, +1 happy, +1 culture, -1 gold, -10 air pollution; needs a City Park',
  pedia="A park needs keepers as much as it needs trees. When Baron Haussmann rebuilt Paris for Napoleon III, he made "
        "the engineer Adolphe Alphand chief engineer of the Bois de Boulogne in 1854 and, in 1855, director of a new "
        "municipal service of promenades and plantations. Under Alphand it remodelled the Bois de Boulogne and the "
        "Bois de Vincennes, made the park of the Buttes-Chaumont out of a worked-out quarry and laid out walks, squares "
        "and gardens to embellish and cleanse the city; from 1871 he directed all the public works of Paris. New "
        "York's Central Park was run by its own board of commissioners, and city after city followed with a parks "
        "department: gardeners and nurseries, keepers and rules, and later playgrounds and sports fields. Its "
        "everyday work of planting, mowing, sweeping and repair is what keeps a city green.",
  strategy="The service that plants and keeps the city's parks makes it healthier, cleaner and a little happier, at a "
           "small cost in gold. It needs a City Park.",
  icon='A park keeper\'s green peaked cap and a pair of pruning shears crossed in front of a young street tree in an iron '
       'tree guard. Green, black iron and brass.',
  splash=None)

B(key='HZ_CENTRAL_PARK', kind='WW', name='Central Park', tech=PP, adv='ADVISOR_GROWTH',
  sizes=(2, 0, 1, 2), gates=[('ConstructCondition', [('Greater', [('AttributeType', 'ATTRIBUTE_POPULATION'), ('Constant', 11)])]),
                             ('PrereqInCityBuildings', blist(['BUILDING_CITY_PARK']))],
  eff=[('iHappiness', 3), ('iHealth', 3), ('CommerceChanges', commerce(0, 0, 6))] + culture_doubling(1) +
      [('BuildingHappinessChanges', bhappy([('BUILDING_CITY_PARK', 1)]))],
  gp=('UNIT_GREAT_ENGINEER', 2), props=[('TOURISM', 10), ('AIR_POLLUTION', -10)], flav=[('CULTURE', 5), ('GROWTH', 4)],
  nuke=True,
  summary='+3 happy, +3 health, +6 culture (doubles), +1 happy in every city with a City Park, Great Engineer points, '
          'tourism 10, -10 air pollution; needs pop 12 and a City Park',
  pedia="By the 1840s New Yorkers were calling for a great park; Manhattan's seventeen squares together held only about "
        "165 acres. In 1853 the city approved a park of 778 acres in the middle of the island, work on the ground "
        "began in 1857, and in April 1858 the park commissioners chose the Greensward Plan of Frederick Law Olmsted "
        "and Calvert Vaux in a design competition. The builders reshaped almost the whole site to make what looks like "
        "untouched country: meadows, woods and rocky outcrops, and eight lakes and ponds made by damming streams. "
        "Enlarged to 843 acres, it is called the first landscaped park in the United States, and it is the most "
        "visited city park in the country. Olmsted, remembered as the father of American landscape architecture, went "
        "on to design parks and park systems from Brooklyn to Boston.",
  strategy="New York's great park makes this city happier, healthier and a centre of culture, and every City Park you "
           "own makes its city happier too. It needs a City Park.",
  icon='A wide green meadow with a curving path and an arched stone bridge in the foreground, a line of tall city '
       'towers rising behind the trees. Green, grey stone and sky blue.',
  splash='Central Park in the 1870s on a bright Sunday: a terrace with a fountain above a curving lake with rowing '
         'boats, the wooded hills of the Ramble beyond, crowds of New Yorkers of every class strolling in their best '
         'clothes, carriages on the drive, the first tall buildings of Manhattan faint on the horizon. Fresh greens, '
         'warm stone and blue water.')

B(key=CAPSTONE, kind='NW', name='Royal Horticultural Society', tech=PP, adv='ADVISOR_CULTURE',
  sizes=(1, 0, 0, 1),
  gates=[('PrereqAmountBuildings', amount([('BUILDING_HZ_ORANGERY', 3), ('BUILDING_HZ_CHAHAR_BAGH', 2),
                                           ('BUILDING_HZ_ALLOTMENT_GARDENS', 2)]))],
  eff=[('CommerceChanges', commerce(0, 0, 3)),
       ('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_ORANGERY', (0, 0, 1)), ('BUILDING_HZ_CHAHAR_BAGH', (0, 0, 1)),
                                               ('BUILDING_HZ_ALLOTMENT_GARDENS', (1,))]))],
  gp=('UNIT_ARTIST', 1), props=[('EDUCATION', 10)], flav=[('CULTURE', 4), ('GROWTH', 3)], nuke=False,
  summary='capstone: every Orangery +1 culture, every Chahar Bagh +1 culture, every Allotment Gardens +1 '
          'gold; +3 culture, +10 education, Great Artist points, Tradition of the Grove for units trained here; needs 3 '
          'Orangeries, 2 Chahar Baghs and 2 Allotment Gardens in the empire',
  pedia="On 7 March 1804 seven men met at Hatchard's bookshop in Piccadilly to found the Horticultural Society of "
        "London. John Wedgwood, a son of the potter Josiah Wedgwood, had proposed it; Sir Joseph Banks, president of "
        "the Royal Society, and William Townsend Aiton, the superintendent of Kew, were among them. The society met, "
        "published its Transactions and gave prizes; under Thomas Andrew Knight it bred fruit, and from 1821 it kept "
        "an experimental garden at Chiswick, where in 1823 it took on a young gardener named Joseph Paxton. It sent "
        "plant hunters abroad, among them David Douglas, whose seed brought the Douglas fir to Britain. From 1833 it "
        "held flower shows, and in 1861, with Prince Albert as its president, it became the Royal Horticultural "
        "Society. Its spring show at Chelsea and its garden at Wisley are still the meeting places of British "
        "gardening.",
  strategy="The society that crowns the Grove makes every Orangery, Chahar Bagh and Allotment Gardens in your realm "
           "more rewarding, and units trained in its city learn the woodcraft of foresters. It needs several of each, "
           "and with the crown of the Cloud it opens the Garden's Institute of Planetary Ecology. A National Wonder.",
  icon='A heraldic shield bearing a flowering plant in gold and green under a royal crown, framed by laurel. Green, '
       'gold and crimson.',
  splash='A great flower show in a white marquee in London in the early twentieth century: banks of orchids, roses and '
         'lilies, judges in frock coats with notebooks, ladies in wide hats, a proud gardener beside a prize-winning '
         'display, and through the open tent flap the lawns and old trees of a garden. Soft white light, green, pink '
         'and gold.')

# ------------------------------------------------------------------ Gene Banks (Atomic)
B(key='HZ_FIELD_GENEBANK', kind='REG', name='Field Genebank', tech=GB, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 2), gates=[('PrereqOrBuildings', blist(['BUILDING_UNIVERSITY', 'BUILDING_LABORATORY']))],
  eff=[('CommerceChanges', commerce(-2, 3)), ('YieldChanges', yields(1)),
       ('SpecialistCounts', specialists([('SPECIALIST_SCIENTIST', 1)])),
       ('BonusHealthChanges', bonus_health([('BONUS_POTATOES', 1), ('BONUS_BANANA', 1)]))],
  props=[], flav=[('SCIENCE', 4), ('GROWTH', 3)],
  summary='-2 gold, +3 research, +1 food, 1 Scientist slot, +1 health each with Potatoes and Bananas; needs a '
          'University or Laboratory',
  pedia="Not every crop can be saved as seed. Potatoes, cassava and bananas are grown from tubers, cuttings or suckers, "
        "and the seeds of many tropical trees die when they are dried for storage. Such crops are kept in field gene "
        "banks: collections of living plants, row after row of named varieties, each grown on, checked for disease and "
        "renewed season after season, often with a copy kept as tiny plantlets in test tubes. The international "
        "research centres keep such collections, from the rice of the International Rice Research Institute in the "
        "Philippines to the potatoes of the International Potato Center, founded at Lima in 1971. A field gene bank is "
        "costly and exposed to drought, pests and disease, but for these crops there is no other way to keep the old "
        "varieties alive, and with them the traits that breeders will one day need.",
  strategy="Living collections of crops that cannot be kept as seed add research and food, and protect the health of "
           "cities that grow potatoes or bananas, at a cost in gold. It needs a University or a Laboratory.",
  icon='Rows of young potato plants in a field, each row marked by a small white numbered label stake, a clipboard in '
       'the foreground. Leaf green, earth brown and white.',
  splash=None)

B(key='HZ_VAVILOV_INSTITUTE', kind='WW', name='Vavilov Institute', tech=GB, adv='ADVISOR_SCIENCE',
  sizes=(2, 0, 1, 3), gates=[('ConstructCondition', [('Greater', [('AttributeType', 'ATTRIBUTE_POPULATION'), ('Constant', 9)])]),
                             ('PrereqInCityBuildings', blist(['BUILDING_HZ_FIELD_GENEBANK']))],
  eff=[('CommerceChanges', commerce(0, 8)), ('SpecialistCounts', specialists([('SPECIALIST_SCIENTIST', 2)])),
       ('iGlobalHealth', 1), ('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_FIELD_GENEBANK', (0, 2))]))],
  gp=('UNIT_SCIENTIST', 2), props=[('EDUCATION', 10), ('TOURISM', 2)], flav=[('SCIENCE', 6), ('GROWTH', 3)], nuke=True,
  summary='+8 research, 2 Scientist slots, +1 health in every city, every Field Genebank +2 research, Great Scientist '
          'points, education 10; needs pop 10 and a Field Genebank',
  pedia="In 1916 the young Russian botanist Nikolai Vavilov travelled to Iran and brought back legumes new to Russia, the "
        "first of the expeditions that took him and his colleagues across five continents in search of crops and their "
        "wild relatives. From 1921 he built up in Petrograd, soon renamed Leningrad, the institute that became the "
        "All-Union Institute of Plant Industry, and filled it with seeds: by 1933 it held more than 148,000 samples, "
        "the largest collection of crop plants in the world. From them he worked out his centres of origin, the "
        "regions where each crop was first domesticated and where its variety is still richest. His defence of "
        "genetics against Trofim Lysenko cost him his life: arrested in 1940, he died in prison at Saratov in 1943. "
        "The institute in St Petersburg now bears his name and remains one of the great gene banks of the world.",
  strategy="Vavilov's great collection makes this city a centre of research, trains Great Scientists, adds research to "
           "every Field Genebank and keeps every city of your realm a little healthier. It needs a Field Genebank.",
  icon='A long wooden laboratory table covered with rows of small paper seed packets and glass jars of grain, a pair of '
       'round spectacles on top. Wood brown, wheat gold and paper white.',
  splash='The seed rooms of the Institute of Plant Industry in Leningrad around 1930: a long high-ceilinged hall in a '
         'grand old building, shelves to the ceiling of labelled tins and jars of seed, botanists in white coats sorting '
         'ears of wheat at long tables, a large map of the world with expedition routes pinned on the wall, and through '
         'tall windows the gilded dome of St Isaac\'s Cathedral. Wood, gold grain, white and grey.')

# ------------------------------------------------------------------ Ecopoiesis (Transhuman; space cities)
B(key='HZ_ECOPOIESIS_TEST_BEDS', kind='REG', name='Ecopoiesis Test Beds', tech=EC, adv='ADVISOR_SCIENCE', cats=MARS,
  sizes=(1, 1, 1, 1), gates=[('PrereqInCityBuildings', blist(['BUILDING_SPACE_COLONY_MARTIAN']))],
  eff=[('iHealth', 2), ('CommerceChanges', commerce(0, 10)), ('YieldModifiers', yields(5))],
  props=[], flav=[('SCIENCE', 4), ('GROWTH', 3)],
  summary='+10 research, +2 health, +5 percent food; Mars only, needs the Martian colony',
  pedia="Before a world can be planted, its first colonists have to be tried in its soil. In 2014 NASA's programme for "
        "advanced concepts funded a study by the company Techshot of a Mars ecopoiesis test bed: a canister about seven "
        "centimetres long, screwed into the ground by a rover where ice might melt, that would seal a little Martian "
        "soil together with cyanobacteria and algae and measure the oxygen they made. A field of such sealed chambers, "
        "set out over different soils and slopes and read by instruments for years, shows which pioneers survive the "
        "cold, the dryness and the radiation, and what they do to the soil. It is a laboratory without walls, and its "
        "records decide which organisms may be released and where.",
  strategy="Fields of sealed test chambers find out which pioneers can live in Martian soil: research, health and a "
           "little more food for this Martian city.",
  icon='A small metal canister screwed into rust-red Martian ground, its clear top showing a green film of microbes '
       'inside. Rust red, steel and green.',
  splash=None)

B(key='HZ_PIONEER_STRAIN_LIBRARY', kind='REG', name='Pioneer Strain Library', tech=EC, adv='ADVISOR_SCIENCE', cats=SOL,
  sizes=(1, 1, 1, 1), gates=[],
  eff=[('iHealth', 1), ('CommerceChanges', commerce(0, 12)), ('SpecialistCounts', specialists([('SPECIALIST_SCIENTIST', 1)]))],
  props=[('EDUCATION', 3)], flav=[('SCIENCE', 5), ('GROWTH', 2)],
  summary='+12 research, +1 health, 1 Scientist slot, +3 education; any space city',
  pedia="A pioneer strain library is a culture collection for other worlds: freezers, growth chambers and sealed "
        "cabinets that keep the hardiest organisms of the Earth alive, catalogued and ready to be grown in quantity. "
        "Its strains are the ones that have already proved themselves. Dried films of the cyanobacterium "
        "Chroococcidiopsis recovered after years under ultraviolet light like that of Mars, and samples were flown "
        "outside the International Space Station from 2014. Lichens kept photosynthesizing for 34 days in the Mars "
        "simulation laboratory of the German Aerospace Center in 2012, and two lichen species survived exposure to "
        "open space in 2005. Every strain is kept in more than one city, as seed banks keep their duplicates, and none "
        "leaves the library without a record of where it was released.",
  strategy="A library of the hardiest life on Earth, kept ready for other worlds, adds research, a scientist and a "
           "little health to any space city.",
  icon='A rack of small glass culture tubes with green, orange and grey growths inside, frost on the metal rack and a '
       'label on each tube. Green, orange and steel.',
  splash=None)

# ---------------------------------------------------------------- re-home proposals
# rehome_check.py does not know round-8 technologies ("not a technology of the game or of the round-7 plan"); each
# row was run against a live PROXY technology of the same frozen cost column (DECISIONS_R8 1; notes_CG.md)
REHOME = [
    ('BUILDING_GREENHOUSE', 'building', 'TECH_AGRICULTURAL_ENGINEERING', GH,
     'The Greenhouse is a glass house heated by the sun for growing plants out of season, the subject of the '
     'technology. rehome_check.py cannot judge round-8 technologies; proxy run against TECH_MERCANTILISM (cost column '
     '54 = Glasshouses): VERDICT: SAFE-EARLIER (column 66 -> 54; nothing stranded; its Flowers still count from '
     'Floristry, column 39). Its live numbers are high for column 54 (+16 happy, +22 gold, needs Glassware and Iron or '
     'Steel Wares): the coordinator may prefer to leave it where it is'),
    ('BUILDING_CITY_PARK', 'building', 'TECH_CIVIL_ENGINEERING', PP,
     'A municipal park is exactly the subject of Public Parks. rehome_check.py cannot judge round-8 technologies; proxy '
     'run against TECH_ANIMATION (cost column 70 = Public Parks): VERDICT: SAFE-LATER (nothing stranded) (column 68 -> '
     '70; a merge entry must restate its GreatPeopleUnitType). Castle Garden, Rock Garden and Fountain still turn into '
     'it when they obsolete; Parks Department and Central Park need it and sit on the same technology'),
    ('BUILDING_SVALBARD_GLOBAL_SEED_VAULT', 'building', 'TECH_HZ_CONSERVATION_BIOLOGY', GB,
     'A seed vault is a gene bank, the subject of Gene Banks; round 7 moved it from Genetics to Conservation Biology '
     'because no such technology existed. Judged by hand and by proxy: from Conservation Biology (cost column 87) to '
     'Gene Banks (85) it comes EARLIER by two columns, nothing stranded; proxy run from its original technology '
     'against TECH_ASTROBIOLOGY (column 85): VERDICT: SAFE-LATER (nothing stranded) (84 -> 85). World Conservation '
     'Trust, which needs it, stays on Conservation Biology and is helped, not stranded'),
    ('BUILDING_HZ_ECOPOIESIS_CORE', 'building', 'TECH_ECOSYNTHESIS', EC,
     'Round 3\'s orbital habitat ecosystem core is named for the subject of the technology. rehome_check.py cannot '
     'judge round-8 technologies; proxy run against TECH_NANOMORPHICS (cost column 118 = Ecopoiesis): VERDICT: '
     'SAFE-EARLIER (column 132 -> 118; nothing stranded; it still waits for its Wilderness Cylinder, column 124). '
     'Pack building of round 3: re-home only, no other change (DECISIONS_R8 1)'),
    ('BUILDING_FB6_MARTIAN_ECOPOIESIS_BUREAU', 'building', 'TECH_PLANETARY_TERRAFORMING', EC,
     'A Martian bureau of ecopoiesis is the subject of the technology. rehome_check.py cannot judge round-8 '
     'technologies; proxy run against TECH_NANOMORPHICS (cost column 118): VERDICT: SAFE-EARLIER (column 125 -> 118; '
     'nothing stranded)'),
    ('BUILDING_MARTIAN_ECOPOIESIS_REACTOR', 'building', 'TECH_PARATERRAFORMING', EC,
     'A Martian ecopoiesis reactor is the subject of the technology. rehome_check.py cannot judge round-8 '
     'technologies; proxy run against TECH_NANOMORPHICS (cost column 118): VERDICT: SAFE-EARLIER (column 124 -> 118; '
     'nothing stranded)'),
]

# ---------------------------------------------------------------- great people names
GP = [
    ('UNIT_ARTIST', 'Ji Cheng', 'Ming garden designer, 1582-c.1642; wrote the Yuanye, The Craft of Gardens (1631)'),
    ('UNIT_ARTIST', 'William Kent', 'English architect and garden designer, c.1685-1748; Chiswick House, the Elysian '
                                    'Fields at Stowe'),
    ('UNIT_ARTIST', 'Capability Brown', 'Lancelot Brown, English landscape gardener, 1716-1783; head gardener at Stowe '
                                        '1741-1751, more than 170 parks'),
    ('UNIT_GREAT_ENGINEER', 'Joseph Paxton', 'English gardener and architect, 1803-1865; the Great Conservatory at '
                                             'Chatsworth, Birkenhead Park, the Crystal Palace'),
    ('UNIT_ARTIST', 'Frederick Law Olmsted', 'American landscape architect, 1822-1903; Central Park with Calvert Vaux '
                                             '(1858)'),
    ('UNIT_GREAT_ENGINEER', 'Adolphe Alphand', 'French engineer, 1817-1891; head of the parks service of Paris from '
                                               '1855, the Buttes-Chaumont'),
    ('UNIT_SCIENTIST', 'Hans Carl von Carlowitz', 'Saxon mining administrator, 1645-1714; Sylvicultura oeconomica '
                                                  '(1713), sustained-yield forestry'),
    ('UNIT_SCIENTIST', 'Heinrich Cotta', 'German forester, 1763-1844; founded the forestry school of Tharandt (1811)'),
    ('UNIT_SCIENTIST', 'Dietrich Brandis', 'German-British forester, 1824-1907; Inspector General of Forests in India '
                                           'from 1864'),
    ('UNIT_GREAT_STATESMAN', 'Gifford Pinchot', 'American forester and politician, 1865-1946; first chief of the US '
                                                'Forest Service (1905), governor of Pennsylvania'),
    ('UNIT_SCIENTIST', 'David Douglas', 'Scottish botanist, 1799-1834; plant hunter of the Horticultural Society of '
                                        'London, the Douglas fir'),
    ('UNIT_SCIENTIST', 'Jack Harlan', 'American botanist, 1917-1998; plant collector and campaigner for crop genetic '
                                      'diversity'),
]

HINTS = [
    "The Royal Horticultural Society, the crown of the Grove, needs Orangeries, Chahar Baghs and Allotment Gardens in "
    "your empire, and Chahar Baghs need fresh water: plant them early in your river and lakeside towns.",
    "Together with the crown of the Cloud, the Royal Horticultural Society opens the Institute of Planetary Ecology, the "
    "first station of the Garden, once you know Ecopoiesis.",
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


def is_space(e):
    return e['cats'] != EARTH


def building_xml(e):
    t = 'BUILDING_' + e['key']
    L = [('Type', t)]
    if e['kind'] == 'WW':
        L.append(('iMaxGlobalInstances', 1))
    elif e['kind'] == 'NW':
        L.append(('iMaxPlayerInstances', 1))
    if e['key'] == CAPSTONE and USE_TRADITION:
        # guide 4.3: exactly this block, immediately before <MapCategoryTypes> (schema line 1024)
        L.append(('FreePromoTypes', [('FreePromoType', [('PromotionType', TRADITION)])]))
    L.append(('MapCategoryTypes', [('MapCategoryType', c) for c in e['cats']]))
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
          ('iHurryCostModifier', 10000 if is_space(e) else 100)]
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
        L.append(('iConquestProb', 66 if is_space(e) else 75))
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
    return sorted(PLAN_CG, key=lambda x: float(PLAN_CG[x]['x_new']))


def text_entries():
    out = []
    for t in tech_order():
        adv, fl, effx, qs, pedia, quote, strat, icon = TECHS[t]
        base = 'TXT_KEY_' + t
        out += [(base, PLAN_CG[t]['name']), (base + '_PEDIA', pedia), (base + '_QUOTE', quote), (base + '_STRATEGY', strat)]
    for e in SPEC:
        t = 'TXT_KEY_BUILDING_' + e['key']
        out += [(t, e['name']), (t + '_PEDIA', e['pedia']), (t + '_STRATEGY', e['strategy'])]
    return out


def main():
    missing = [t for t in PLAN_CG if t not in TECHS] + [t for t in TECHS if t not in PLAN_CG]
    if missing:
        sys.exit('techs not matching the plan: %s' % missing)
    xml = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch CG (round 8 "Crescendo", thread "the Grove"): horticulture and designed '
           'landscapes - %d ordinary buildings, %d World Wonders, %d National Wonders -->' % (
               sum(1 for e in SPEC if e['kind'] == 'REG'), sum(1 for e in SPEC if e['kind'] == 'WW'),
               sum(1 for e in SPEC if e['kind'] == 'NW')),
           '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">',
           '\t<BuildingInfos>']
    for e in SPEC:
        xml += building_xml(e)
    xml += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    write(os.path.join(CG, 'Modules', 'Horizons', 'Horizons_CG_CIV4BuildingInfos.xml'), '\n'.join(xml))

    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, v in text_entries():
        txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % esc(v), '\t</TEXT>']
    txt += ['</Civ4GameText>', '']
    write(os.path.join(CG, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_CG_CIV4GameText.xml'), '\n'.join(txt))

    rows = ['type\tadvisor\tflavors\teffects\tquote_source']
    for t in tech_order():
        adv, fl, effx, qs = TECHS[t][:4]
        rows.append('\t'.join((t, adv, fl, effx, qs)))
    write(os.path.join(CG, 'techs_CG.tsv'), '\n'.join(rows) + '\n')

    art = ['id\tkind\tsubject\tbrief']
    for t in tech_order():
        art.append('\t'.join(('hz_tech_' + t[len('TECH_HZ_'):].lower(), 'icon', PLAN_CG[t]['name'] + ' (technology)',
                              TECHS[t][7] + ' One bold object that reads at 48 pixels; no text.')))
    for e in SPEC:
        i = 'hz_' + e['key'][len('HZ_'):].lower()
        art.append('\t'.join((i, 'icon', e['name'], e['icon'] + ' Button icon: one bold silhouette, readable at 64 px; no text.')))
        if e['kind'] != 'REG':
            label = 'World Wonder' if e['kind'] == 'WW' else 'National Wonder'
            art.append('\t'.join((i, 'splash', e['name'], e['splash'] + ' %s splash; no readable text.' % label)))
    write(os.path.join(CG, 'art_CG.tsv'), '\n'.join(art) + '\n')

    rh = ['type\tkind\told_tech\tnew_tech\twhy'] + ['\t'.join(r) for r in REHOME]
    write(os.path.join(CG, 'rehome_CG.tsv'), '\n'.join(rh) + '\n')
    gp = ['unit\tname\tnote'] + ['\t'.join(r) for r in GP]
    write(os.path.join(CG, 'gp_names_CG.tsv'), '\n'.join(gp) + '\n')
    write(os.path.join(CG, 'hints_CG.json'), json.dumps(HINTS, indent=2) + '\n')

    print('written: %d buildings, %d text entries, %d art rows, %d re-homes, %d great-people names, %d hints'
          % (len(SPEC), len(text_entries()), len(art) - 1, len(REHOME), len(GP), len(HINTS)))
    for e in SPEC:
        print('  %-3s %-34s %-27s %6d  %s' % (e['kind'], e['key'], e['tech'], cost(e['tech'], e['kind']), e['summary']))
    if '--words' in sys.argv:
        for k, v in text_entries():
            if k.endswith('_PEDIA') or k.endswith('_QUOTE'):
                print('  %-50s %4d words %4d chars' % (k, len(v.split()), len(v)))


if __name__ == '__main__':
    main()
