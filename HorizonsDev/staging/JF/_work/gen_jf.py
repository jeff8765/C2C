# -*- coding: ascii -*-
"""Generator for Horizons batch JF (round 14 "Cavalcade", Part I): the thread "the Fleece" - wool and the wool trade.

    python gen_jf.py          writes the XML, GameText, techs_JF.tsv, _work/art_JF.tsv; prints the list and own checks

ONE table (below) holds every name, number and text; emit_r14t.py (same folder, shared with JT / JL) writes it.
Prices come from content/r14/tools/cost_r14.py at every run. Never hand-edit the generated files. Sources: notes_JF.md.
"""
import os, sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import emit_r14t as X  # noqa: E402
from emit_r14t import commerce, yields, blist, bonuses, gbec, amount, specialists, bprod  # noqa: E402,F401

BATCH = 'JF'
TITLE = 'the Fleece'
TRANS, WORST, STAPLE, MERINO, COMB = ('TECH_HZ_TRANSHUMANCE', 'TECH_HZ_WORSTED_WEAVING', 'TECH_HZ_WOOL_STAPLE',
                                      'TECH_HZ_MERINO_BREEDING', 'TECH_HZ_MACHINE_COMBING')
ORDER = [TRANS, WORST, STAPLE, MERINO, COMB]
NAMES = {TRANS: 'Transhumance', WORST: 'Worsted Weaving', STAPLE: 'Wool Staple', MERINO: 'Merino Breeding',
         COMB: 'Machine Combing'}


def tech_name(t):
    return NAMES[t]


# ====================================================================================== THE TABLE
TECHS = {}
TECHS[TRANS] = dict(
    adv='ADVISOR_GROWTH', flav='FLAVOR_GROWTH:4;FLAVOR_GOLD:3;FLAVOR_PRODUCTION:2',
    qsrc='Marcus Terentius Varro, On Agriculture (De Re Rustica) II.1.16, Loeb Classical Library translation (1934), as '
         'reproduced on LacusCurtius, penelope.uchicago.edu (fetched 2026-12-05); the work was written in 37 BC',
    pedia="Transhumance is the seasonal droving of herds between several fixed pastures, in contrast to keeping them "
          "on the same land all year round; the word comes from the Latin trans, across, and humus, ground. It is very "
          "old. The Roman writer Varro, who kept sheep in Apulia, wrote that flocks were driven from Apulia into "
          "Samnium for the summer and had to be reported to the tax-collectors. Wherever it lasted, the movement of "
          "the flocks needed broad public roads of its own. In southern Italy the drovers' roads, the tratturi, were "
          "up to a hundred metres wide and more than a hundred kilometres long, and from the seventeenth century a "
          "mounted police force kept them; in Castile the sheep-walks, the canadas, were protected by law from being "
          "built on, ploughed or blocked. Transhumance is listed by UNESCO as intangible cultural heritage of many "
          "European countries.",
    quote='"Hence, flocks of sheep are driven all the way from Apulia into Samnium for summering, and are reported to '
          'the tax-collectors..." - Marcus Terentius Varro',
    strategy="Transhumance brings the Drove Road Station, the Sheepcote and the Shearing Shed, and leads to Worsted "
             "Weaving and the Wool Staple.",
    icon='A flock of sheep moving along a broad grassy drove road between low stone walls toward distant mountains. '
         'Cream wool, grass green and mountain blue.')
TECHS[WORST] = dict(
    adv='ADVISOR_ECONOMY', flav='FLAVOR_PRODUCTION:4;FLAVOR_GOLD:3;FLAVOR_CULTURE:1',
    qsrc='Geoffrey Chaucer, The Canterbury Tales (written 1387-1400), General Prologue (the Friar), modernised text in '
         'The Canterbury Tales, and Other Poems, ed. D. Laing Purves, Project Gutenberg eBook 2383 (fetched 2026-12-05)',
    pedia="Worsted takes its name from Worstead, a village in Norfolk which, with North Walsham and Aylsham, was a "
          "centre for yarn and cloth by the twelfth century, and weavers from Flanders came to settle in the county. "
          "Worsted is made from the long-staple wool of pasture sheep. Woollen yarn is carded; for worsted the long wool was washed, combed with "
          "heated long-toothed metal combs, oiled and then spun, so that the fibres lay straight and parallel. The "
          "yarn is stronger, finer, smoother and harder than woollen, and the best breeds for it were long-wools such "
          "as the Teeswater and the Romney Marsh. In Chaucer's time a friar who wished "
          "to look like a master wore a short cloak of double worsted.",
    quote='"But he was like a master or a pope. / Of double worsted was his semicope, / That rounded was as a bell out '
          'of press." - Geoffrey Chaucer',
    strategy="Worsted Weaving brings the Combing Shop and the Cloth Hall, and leads on to Merino Breeding.",
    icon='A pair of long-toothed iron wool combs crossed over a hank of smooth, glossy combed wool. Iron grey and '
         'cream.')
TECHS[STAPLE] = dict(
    adv='ADVISOR_ECONOMY', flav='FLAVOR_GOLD:5;FLAVOR_GROWTH:1',
    qsrc='Geoffrey Chaucer, The Canterbury Tales (written 1387-1400), General Prologue (the Merchant), modernised text '
         'in The Canterbury Tales, and Other Poems, ed. D. Laing Purves, Project Gutenberg eBook 2383 (fetched '
         '2026-12-05)',
    pedia="A staple was a town where certain goods had to be brought for sale, so that the government could watch "
          "the trade and tax it; the word may come from the medieval Latin stabile emporium, a fixed market. From 1314 "
          "the English Crown required all wool for export to be sold at the Staple, run by a Mayor of the Staple, and "
          "the Merchants of the Staple, incorporated by royal charter, controlled the export of wool to the continent. "
          "The staple moved between Antwerp, Saint-Omer, Bruges and other towns until it settled at Calais, held by "
          "the English since 1347, in 1363. There the Company of the Staple took a monopoly of the wool exports in "
          "return for its help with the taxes, and helped to defend the town. Wool mattered so much that Edward III "
          "had his Lord Chancellor sit in council on a bale of wool, the Woolsack.",
    quote='"He would the sea were kept for any thing / Betwixte Middleburg and Orewell." - Geoffrey Chaucer, of the '
          'Merchant',
    strategy="The Wool Staple brings the Staple Hall, the Woolmen's Hall and the Honrado Concejo de la Mesta, and the "
             "wool merchants' books lead on to Double-Entry Bookkeeping.",
    icon='A tied wool bale stamped with a merchant mark beside a set of scales on a quayside. Cream, rope brown and '
         'sea grey.')
TECHS[MERINO] = dict(
    adv='ADVISOR_GROWTH', flav='FLAVOR_GROWTH:4;FLAVOR_GOLD:4;FLAVOR_SCIENCE:2',
    qsrc='Virgil, Georgics III (29 BC), trans. James Rhoades (1841-1923), Project Gutenberg eBook 232 (fetched '
         '2026-12-05)',
    pedia="The Merino, a sheep with very fine, soft wool, was bred in Spain and Portugal in the High Middle Ages, and "
          "for centuries Spain kept it as a strict monopoly: export of the breed was forbidden, and those who tried "
          "risked death. In the eighteenth century flocks were sent to the courts of France, Saxony, Prussia, Sweden and others. From 1765 "
          "breeders in Saxony crossed the Spanish Merino with Saxon sheep to make a dense, fine-woolled type, and in "
          "1786 sheep from the province of Segovia came to France, where they became the Rambouillet; the only flock "
          "is still kept at the national sheepfold at Rambouillet. Spanish sheep given to the Dutch thrived in the "
          "Cape Colony, and in 1797 sheep bought at Cape Town were landed at Sydney and sold to John Macarthur, "
          "Samuel Marsden and William Cox. From such beginnings Merino flocks spread to South America, South Africa, "
          "Australia and New Zealand.",
    quote='"If wool delight thee, first, be far removed / All prickly boskage, burrs and caltrops; shun / Luxuriant '
          'pastures; at the outset choose / White flocks with downy fleeces." - Virgil',
    strategy="Merino Breeding brings the Stud Flock Farm, the Wool Warehouse and the Piece Hall of Halifax, and leads "
             "to Ranching, Colour Theory and Machine Combing.",
    icon='The curled horns and deeply wrinkled, thick white fleece of a Merino ram in profile. White, cream and warm '
         'brown.')
TECHS[COMB] = dict(
    adv='ADVISOR_ECONOMY', flav='FLAVOR_PRODUCTION:5;FLAVOR_GOLD:3',
    qsrc='John Ruskin, "Traffic", lecture delivered in the Town Hall, Bradford, in April 1864, printed in The Crown of '
         'Wild Olive (1866), Project Gutenberg eBook 26716 (fetched 2026-12-05)',
    pedia="Combing lays the fibres of wool parallel and separates the short fibres, the noil, from the long ones, "
          "which leave the comb as a straightened, parallel strand called top, ready for spinning into worsted. Done by hand with "
          "heated combs it was a hot, dirty and tiring job, and in the nineteenth century inventors raced to do it by "
          "machine. Josue Heilmann built a comb in 1846. In Bradford Samuel Cunliffe Lister and Isaac "
          "Holden worked together on the square motion comb, which Lister patented in 1848 although Holden had "
          "drafted the patent; the two quarrelled over it for the rest of their lives. Lister's nip comb and the "
          "Noble comb of 1853 were other answers, and Holden perfected his machine in a factory at Saint-Denis near Paris "
          "before opening others at Croix and Reims. Today most wool is combed on the French system, which combs the "
          "whole length of the fibre.",
    quote='"In a word, then, I do not care about this Exchange,--because you don\'t; and because you know perfectly '
          'well I cannot make you." - John Ruskin, at Bradford',
    strategy="Machine Combing brings the Worsted Mill, which replaces the Combing Shop, and the Wool Exchange, the "
             "crowning institution of the Fleece; it leads on to Synthetic Fibers.",
    icon='A rotating circular steel comb with rows of fine pins drawing a white rope of wool top. Steel grey and '
         'white.')

# ---------------------------------------------------------------- buildings
SPEC = []


def B(**k):
    SPEC.append(k)


DROVE, COTE, SHED, STAPLE_HALL, WOOLMEN, COMBING, CLOTH, STUD, WAREHOUSE, MILL = (
    'BUILDING_HZ_DROVE_ROAD_STATION', 'BUILDING_HZ_SHEEPCOTE', 'BUILDING_HZ_SHEARING_SHED', 'BUILDING_HZ_STAPLE_HALL',
    'BUILDING_HZ_WOOLMENS_HALL', 'BUILDING_HZ_COMBING_SHOP', 'BUILDING_HZ_CLOTH_HALL', 'BUILDING_HZ_STUD_FLOCK_FARM',
    'BUILDING_HZ_WOOL_WAREHOUSE', 'BUILDING_HZ_WORSTED_MILL')
MESTA, PIECE = 'BUILDING_HZ_HONRADO_CONCEJO_DE_LA_MESTA', 'BUILDING_HZ_PIECE_HALL_OF_HALIFAX'
SHEEP = ['BONUS_SHEEP', 'BONUS_WOOL']

# ------------------------------------------------------------------ Transhumance (Classical, column 47)
B(key='HZ_DROVE_ROAD_STATION', kind='REG', name='Drove Road Station', tech=TRANS, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 1),
  gates=[('PrereqBonuses', bonuses(SHEEP))],
  eff=[('YieldChanges', yields(1)), ('CommerceChanges', commerce(1))],
  flav=[('GROWTH', 3), ('GOLD', 2)],
  summary='+1 food, +1 gold; needs Sheep or Wool',
  pedia="A drove road is more than a track. The flocks that walked twice a year between summer and winter pastures "
        "had to drink, rest and graze on the way. In Castile itinerant judicial officials, the entregadores, kept the sheep-walks "
        "and their watering and resting stations open, resisted encroachment on the public pastures and protected "
        "the shepherds; at first one patrolled each of the four main systems of sheep-walks. Towns along the routes "
        "levied tolls on the flocks, and disputes over unauthorised tolls and over encroachment were frequent. The "
        "royal sheep-walks of Castile are still protected public land today.",
  strategy="Pens and wells on the sheep-walk add food and gold to a city with sheep or wool. The Honrado Concejo de la "
           "Mesta strengthens every one.",
  icon='A stone water trough and a timber sheep pen beside a broad drove road, a shepherd resting on his crook. '
       'Grey stone, grass green and wool cream.')

B(key='HZ_SHEEPCOTE', kind='REG', name='Sheepcote', tech=TRANS, adv='ADVISOR_GROWTH', sizes=(1, 1, 1, 1),
  eff=[('YieldChanges', yields(1)), ('iHealth', 1)],
  props=[('DISEASE', -2)], flav=[('GROWTH', 4)],
  summary='+1 food, +1 health, disease -2',
  pedia="A sheepcote is a shelter where the flock is folded through the cold months. Virgil's advice to the farmer "
        "was to give the sheep soft cotes to browse in until summer returned, and to litter the hard ground deep with "
        "straw and handfuls of fern, so that the chill of ice should not harm such tender animals with scab and "
        "foot-rot; goats were to be penned facing south, away from the wind, toward the winter sun. Pens and folds of "
        "wood, wattle or stone, built in the materials and customs of each region, kept a flock together, sheltered "
        "and safe at night and through the cold months, and a healthy flock in spring meant wool, milk and lambs.",
  strategy="A winter fold for the flock adds food and health and keeps disease down.",
  icon='A low stone sheepcote with a thatched roof and a straw-littered yard, ewes and lambs inside. Grey stone, '
       'straw gold and cream.')

B(key='HZ_SHEARING_SHED', kind='REG', name='Shearing Shed', tech=TRANS, adv='ADVISOR_ECONOMY', sizes=(1, 1, 1, 1),
  gates=[('PrereqBonuses', bonuses(SHEEP))],
  eff=[('YieldChanges', yields(0, 1)), ('CommerceChanges', commerce(1))],
  flav=[('PRODUCTION', 3), ('GOLD', 2)],
  summary='+1 production, +1 gold; needs Sheep or Wool',
  pedia="Where many sheep are kept for wool, the clip of the year is taken in a shed built for the purpose. The "
        "shearing shed gives the shearers a dry floor and a steady supply of dry sheep, with yards outside for "
        "gathering and counting the flock; inside, the fleeces are classed, pressed into packs and stored until "
        "they go to market. The best site is well drained and close to most of the flock. On the great sheep "
        "stations of Australia and New Zealand a flock may number many thousands, and Tom "
        "Roberts' painting Shearing the Rams of 1890 shows one at work, with the shearers bent over the sheep and "
        "the wool carried away to the tables.",
  strategy="A shed for the yearly clip adds production and gold to a city with sheep or wool. Two of them are needed "
           "for the Wool Exchange.",
  icon='A long timber woolshed interior with shearers bent over sheep and fleeces piled on a slatted table. Warm '
       'wood brown, cream and shadow.')

# ------------------------------------------------------------------ Worsted Weaving (Medieval, column 62)
B(key='HZ_COMBING_SHOP', kind='REG', name='Combing Shop', tech=WORST, adv='ADVISOR_ECONOMY', sizes=(1, 1, 1, 1),
  gates=[('PrereqBonuses', bonuses(SHEEP))],
  eff=[('YieldChanges', yields(0, 2)), ('CommerceChanges', commerce(1))],
  props=[('AIR_POLLUTION', 1)], replaced_by=[MILL], flav=[('PRODUCTION', 4), ('GOLD', 2)],
  summary='+2 production, +1 gold, air pollution 1; needs Sheep or Wool; replaced by the Worsted Mill',
  pedia="Before machines, every pound of worsted yarn passed through the hands of a wool comber. The long wool was "
        "washed, then drawn again and again through combs with long metal teeth that had been heated, and oiled "
        "before spinning. Combing straightened the fibres and laid them "
        "parallel, and it pulled out the short fibres, the noil, which went to the makers of woollen cloth. What "
        "remained was the top, a strand of long, straight wool ready for the spinner. The work was hot, dirty and "
        "tiring, and it was the last great hand craft of the worsted trade to give way to the machine.",
  strategy="A shop where long wool is combed by hand adds production and gold to a city with sheep or wool. The "
           "Worsted Mill later replaces it.",
  icon='A wool comber drawing a hank of wool through a pair of long-toothed combs beside a small glowing stove. '
       'Iron grey, ember orange and cream.')

B(key='HZ_CLOTH_HALL', kind='REG', name='Cloth Hall', tech=WORST, adv='ADVISOR_ECONOMY', sizes=(1, 1, 1, 2),
  eff=[('CommerceChanges', commerce(2, 0, 1))],
  props=[('TOURISM', 1)], flav=[('GOLD', 4), ('CULTURE', 2)],
  summary='+2 gold, +1 culture, tourism 1',
  pedia="A cloth hall, Lakenhal in Dutch, Gewandhaus in German, Sukiennice in Polish and halle aux draps in French, "
        "is a market hall built in the main square of a town for the sale of cloth. Cloth halls were built from the "
        "Middle Ages into the eighteenth century. Their stalls sold cloth, and also leather, wax, salt and imports "
        "such as silks and spices; standing on the great trade routes, many also lodged merchants and served as "
        "customs posts. The Cloth Hall of Ypres, finished in 1304, was one of the largest commercial buildings of "
        "the Middle Ages, 125 metres across with a belfry 70 metres high. It lay in ruins after the First World War "
        "and was rebuilt between 1933 and 1967.",
  strategy="A market hall for cloth adds gold and culture. Two of them are needed for the Wool Exchange, and the "
           "Piece Hall of Halifax needs one in its city.",
  icon='A long Gothic cloth hall with a central belfry and rows of pointed windows above a market square. Pale '
       'stone, slate blue and gold.')

# Reviewer r14-rev-t2, DECISIONS_R14 17: the Bradford Wool Exchange (1864-67) moves from Worsted Weaving (Medieval)
# to the thread's Industrial technology, Machine Combing, and is re-priced there (house rule; effects raised to at
# least the own-cost bar; the inclusive bar of decisions 23 / 25 is the end-of-round capstone pass's).
B(key='HZ_CAPSTONE_FLEECE', kind='NW', name='Wool Exchange', tech=COMB, adv='ADVISOR_ECONOMY', capstone='FLEECE',
  home_note='decision 17: Bradford 1864-67; moved from Worsted Weaving (Medieval) to Machine Combing (Industrial)',
  sizes=(1, 0, 0, 2),
  gates=[('PrereqAmountBuildings', amount([(SHED, 2), (CLOTH, 2)])), ('bForceNoPrereqScaling', 1)],
  eff=[('GlobalBuildingExtraCommerces', gbec([(CLOTH, (2, 0, 1)), (SHED, (1, 0, 1))])), ('CommerceModifiers', commerce(15)),
       ('iTradeRoutes', 1)],
  flav=[('GOLD', 5), ('PRODUCTION', 1)],
  summary='capstone: every Cloth Hall +2 gold +1 culture, every Shearing Shed +1 gold +1 culture; +15 percent gold, +1 trade route; needs 2 '
          'Shearing Sheds and 2 Cloth Halls (not scaled by map size)',
  pedia="When wool was sold by sample rather than by the bale, the trade needed an exchange. Bradford, grown rich on "
        "worsted, built one between 1864 and 1867. The local architects Lockwood and Mawson won the "
        "competition, the Prime Minister, Lord Palmerston, laid the foundation stone, and the building went up in "
        "Venetian Gothic with statues of Edward III and of Saint Blaise. John Ruskin, "
        "invited to advise, told the town that he did not care about its Exchange. Trading was by spoken contract "
        "only, each party noting price, quantity and delivery; only members could use the floor, and wool sold on "
        "it went through the conditioning house, where its staple length and dry weight were checked.",
  strategy="The exchange where a nation's clip is sold by sample brings gold and a trade route and strengthens every "
           "Cloth Hall and Shearing Shed you own. It needs two Shearing Sheds and two Cloth Halls in your empire.",
  icon='A Venetian Gothic exchange building with a pointed corner tower and striped arches. Honey stone, slate grey '
       'and gold.',
  splash='The trading floor of the Bradford Wool Exchange in the 1870s: under a lofty hammer-beam roof and polished '
         'granite columns, merchants in frock coats and top hats compare handfuls of wool from open sample bags and '
         'shake hands on spoken bargains, while clerks note prices in little books. Honey stone, dark wood, black '
         'coats and cream wool.')

# ------------------------------------------------------------------ Wool Staple (Medieval, column 62)
B(key='HZ_STAPLE_HALL', kind='REG', name='Staple Hall', tech=STAPLE, adv='ADVISOR_ECONOMY', sizes=(1, 1, 1, 1),
  eff=[('CommerceModifiers', commerce(10)), ('iTradeRoutes', 1)],
  replaced_by=[WAREHOUSE], flav=[('GOLD', 4)],
  summary='+10 percent gold, +1 trade route; replaced by the Wool Warehouse',
  pedia="A staple town was, in the words of the Tuscan merchant Lodovico Guicciardini, a place to which by the "
        "prince's authority wool, hides, wine, grain and other merchandise had to be carried to be sold. The wool "
        "staple of England moved many times. In 1353 it was fixed at Westminster, which drew so much business that "
        "it was raised to the dignity of a town, and in 1378 it moved to Staple Inn in Holborn; abroad it lay at "
        "Calais from 1363 until the town was lost in 1558. At the staple the Crown could watch the trade and tax "
        "the wool, a leading merchant called the Mayor of the Staple ran the market for the Crown, and no lawful "
        "export could be sold anywhere else.",
  strategy="The one lawful market for wool adds a gold bonus and a trade route. The Wool Warehouse later replaces "
           "it.",
  icon='A timber-framed hall with an open ground-floor arcade where wool sacks are weighed on a great beam. Timber '
       'brown, white plaster and cream.')

B(key='HZ_WOOLMENS_HALL', kind='REG', name="Woolmen's Hall", tech=STAPLE, adv='ADVISOR_CULTURE', sizes=(1, 1, 1, 1),
  eff=[('CommerceChanges', commerce(1, 0, 2))],
  gp=('UNIT_MERCHANT', 2), flav=[('GOLD', 3), ('CULTURE', 3)],
  summary='+1 gold, +2 culture, Great Merchant points',
  pedia="The wool trade made its merchants rich and proud. In Florence the wool guild, the Arte della Lana, was one "
        "of the seven greater guilds of the city; at its height it employed 30,000 workers directly and "
        "a third of the city indirectly, produced 100,000 lengths of cloth a year, and in 1308 completed its own "
        "guildhall with a tower-house attached. Its syndics saw that quality standards were met and contracts kept. In "
        "England the wool men spent their fortunes on their parishes, and the great wool churches, such as Holy "
        "Trinity at Long Melford in Suffolk, were built largely with the gifts of rich merchants and farmers who "
        "hoped for a place in heaven.",
  strategy="A hall of the wool merchants adds culture and gold and brings Great Merchants.",
  icon='A guild coat of arms showing a white lamb with a banner carved above a stone doorway. Stone grey, white '
       'and red.')

B(key='HZ_HONRADO_CONCEJO_DE_LA_MESTA', kind='WW', name='Honrado Concejo de la Mesta', tech=STAPLE,
  adv='ADVISOR_ECONOMY', sizes=(2, 0, 2, 2),
  gates=[('iPrereqPopulation', 6), ('PrereqOrBuildings', blist([DROVE]))],
  eff=[('YieldChanges', yields(2)), ('CommerceChanges', commerce(4)), ('CommerceModifiers', commerce(10)),
       ('iTradeRoutes', 1), ('GlobalBuildingExtraCommerces', gbec([(DROVE, (1,))]))],
  gp=('UNIT_MERCHANT', 2), flav=[('GOLD', 5), ('GROWTH', 4)], nuke=False,
  summary='+2 food, +4 gold, +10 percent gold, +1 trade route, Great Merchant points; every Drove Road Station +1 '
          'gold; needs pop 6 and a Drove Road Station',
  pedia="The Honourable Council of the Mesta was the association of the livestock owners of Castile. Its earliest "
        "surviving charter of royal protection was granted by Alfonso X in 1273, and even that claimed to replace "
        "four older documents. The Mesta's sheep walked each year between their summer pastures in Old Castile and "
        "Leon and their winter pastures in Extremadura and Andalusia, along royal sheep-walks, the canadas, which "
        "were protected for ever from being built on, ploughed or blocked and are still public land today. Between "
        "1436 and 1549 more than two and a half million sheep took part in the migration. The export of fine merino "
        "wool from the late fifteenth century made the Mesta's members rich, and the council kept its privileges "
        "until it was dissolved in 1836.",
  strategy="The council of the sheep owners brings food, gold, a trade route and Great Merchants, and adds gold to "
           "every Drove Road Station you own. It needs a Drove Road Station in the city.",
  icon='A royal seal of Castile above a long column of merino sheep winding across a dry plain. Gold, red and '
       'ochre.',
  splash='A royal sheep-walk on the Castilian meseta in autumn, around 1500: a vast flock of merino sheep pours '
         'along a broad drove road between stone markers, shepherds with crooks and mastiffs walk beside them, and '
         'a mounted official of the Mesta with a staff of office watches from a rise. Ochre plain, cream wool, '
         'dusty blue sky.')

# ------------------------------------------------------------------ Merino Breeding (Renaissance, column 79)
B(key='HZ_STUD_FLOCK_FARM', kind='REG', name='Stud Flock Farm', tech=MERINO, adv='ADVISOR_GROWTH', sizes=(1, 1, 1, 1),
  gates=[('PrereqBonuses', bonuses(SHEEP))],
  eff=[('YieldChanges', yields(2)), ('CommerceChanges', commerce(2))],
  flav=[('GROWTH', 4), ('GOLD', 3)],
  summary='+2 food, +2 gold; needs Sheep or Wool',
  pedia="A stud flock is kept to breed rams. The value of a fleece lies in its fibre: the more fine crimps along "
        "each fibre, the smaller its diameter, the finer the yarn it can be spun into and the higher its price. "
        "Breeders chose their rams for fleece and form, as Virgil had advised when he told the farmer to reject a "
        "ram whose tongue was black, lest he spot the lambs. The Merino flocks taken out of Spain were bred on in "
        "their new homes: in Saxony from 1765 into a dense, very fine type, at Rambouillet from 1786 into a breed of "
        "its own, and later in Australia, where the Australian Merino drew on stocks from the Cape, England, "
        "Saxony and France.",
  strategy="A farm that breeds rams of the fine fleece adds food and gold to a city with sheep or wool.",
  icon='A long low stone breeding barn behind a paddock gate hung with a prize rosette, small white sheep grazing in '
       'front. Grey stone, grass green and ribbon blue.')

B(key='HZ_WOOL_WAREHOUSE', kind='REG', name='Wool Warehouse', tech=MERINO, adv='ADVISOR_ECONOMY', sizes=(1, 1, 1, 2),
  eff=[('CommerceChanges', commerce(2)), ('CommerceModifiers', commerce(15)), ('iTradeRoutes', 1)],
  flav=[('GOLD', 5)],
  summary='+2 gold, +15 percent gold, +1 trade route; replaces the Staple Hall',
  pedia="A wool buyer wants lines of wool that are uniform and predictable. In the woolshed each fleece is thrown on "
        "a table, skirted of its stained and branded parts, and classed by the breed of the sheep, the fineness of "
        "the fibre and its faults; the classed wool is pressed into packs, and the packs go to the warehouse, where they are stored, "
        "sampled and offered for sale. In Bradford wool sold on the exchange floor passed through the conditioning "
        "house on Canal Road, which checked its staple length and its dry weight, since adding water was a "
        "favourite swindle. A warehouse that classed and stored honestly could sell by sample to "
        "buyers who never saw the bales.",
  strategy="A warehouse where bales are classed and stored adds gold, a gold bonus and a trade route. It replaces "
           "the Staple Hall.",
  icon='Tall stacks of stencilled wool bales in a brick warehouse with a hoist door open to the light. Brick red, '
       'cream and shadow.')

B(key='HZ_PIECE_HALL_OF_HALIFAX', kind='WW', name='Piece Hall of Halifax', tech=MERINO, adv='ADVISOR_ECONOMY',
  sizes=(2, 0, 2, 2),
  gates=[('iPrereqPopulation', 8), ('PrereqOrBuildings', blist([CLOTH]))],
  eff=[('CommerceChanges', commerce(5, 0, 2)), ('CommerceModifiers', commerce(10)), ('iHappiness', 1),
       ('iTradeRoutes', 1)],
  gp=('UNIT_MERCHANT', 2), props=[('TOURISM', 3)], flav=[('GOLD', 5), ('CULTURE', 3)], nuke=False,
  summary='+5 gold, +2 culture, +10 percent gold, +1 happiness, +1 trade route, Great Merchant points, tourism 3; '
          'needs pop 8 and a Cloth Hall',
  pedia="The Piece Hall at Halifax was built for the hand-loom weavers of the district to sell the cloth pieces they "
        "had woven, for the purpose, its promoters said, of depositing and exposing to sale the worsted and woollen "
        "goods of the town and neighbourhood. It opened on 1 January 1779, with 315 separate rooms arranged in "
        "colonnaded storeys around a great open courtyard, and goods were shown to the merchants every Saturday "
        "from ten to twelve o'clock. Its architect has never been identified. As the mills came to trade directly "
        "with merchants, the hall declined; the town bought it in 1868 and made it a wholesale market, and after "
        "a long restoration it reopened in 2017. It is listed at Grade I.",
  strategy="The great hall of the cloth pieces brings gold, culture, a trade route and Great Merchants. It needs a "
           "Cloth Hall in the city.",
  icon='A vast stone quadrangle with tiers of colonnaded galleries around an open courtyard. Honey stone and green.',
  splash='The Piece Hall at Halifax on a Saturday morning in the 1780s: hand-loom weavers carry folded cloth pieces '
         'along the colonnaded galleries of the great stone courtyard, and merchants in tricorne hats finger the '
         'cloth at the doors of the small rooms while the hills of the Calder valley rise beyond the roofs. Honey '
         'stone, wool colours and morning light.')

# ------------------------------------------------------------------ Machine Combing (Industrial, column 99)
B(key='HZ_WORSTED_MILL', kind='REG', name='Worsted Mill', tech=COMB, adv='ADVISOR_ECONOMY', sizes=(1, 1, 1, 2),
  gates=[('PrereqBonuses', bonuses(SHEEP))],
  eff=[('YieldChanges', yields(0, 3)), ('YieldModifiers', yields(0, 10)), ('CommerceChanges', commerce(3))],
  props=[('AIR_POLLUTION', 2), ('WATER_POLLUTION', 2)], flav=[('PRODUCTION', 5), ('GOLD', 3)],
  summary='+3 production, +10 percent production, +3 gold, air pollution 2, water pollution 2; needs Sheep or Wool; '
          'replaces the Combing Shop',
  pedia="Once wool could be combed by machine, the whole worsted trade moved under one roof. A worsted mill took in "
        "raw wool and sent out yarn and cloth: the wool was washed, gilled, combed into top, oiled and spun, and "
        "the yarn woven. Bradford grew rich on the trade. Samuel Cunliffe Lister, whose nip comb "
        "transformed the industry, made his Manningham Mills one of the best known in the district, and the "
        "business made him a multi-millionaire and gave work to thousands; his partner Isaac Holden ran combing "
        "works in France at Saint-Denis, Croix and Reims. A mill of this size burned coal for its engines and used "
        "water to wash its wool.",
  strategy="A mill with combs, frames and looms under one roof adds production and gold to a city with sheep or "
           "wool, at the cost of air and water pollution. It replaces the Combing Shop.",
  icon='A many-windowed stone mill with a tall chimney beside a river, smoke drifting over the valley. Stone, soot '
       'grey and river blue.')


def summary_table():
    for e in SPEC:
        print('  %-3s %-38s %-24s %5d  %s' % (e['kind'], e['key'], e['tech'], X.price(e['kind'], e['tech']), e['summary']))


def main():
    X.write_all(sys.modules[__name__])
    print('written: %d buildings, %d techs' % (len(SPEC), len(ORDER)))
    summary_table()
    probs = X.check(sys.modules[__name__])
    for p in probs:
        print('CHECK:', p)
    print('own checks: %d problem(s)' % len(probs))


if __name__ == '__main__':
    sys.modules.setdefault('gen_jf', sys.modules[__name__])
    main()
