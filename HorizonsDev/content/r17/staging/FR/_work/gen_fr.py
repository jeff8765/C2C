# -*- coding: ascii -*-
"""Generator of batch FR (round 17 "Mosaic", Renaissance): buildings and wonders for the thin Renaissance
technologies of R17\\research\\thin_techs_r17.tsv (batch FR: 23 technologies, 27 items).

    python -B gen_fr.py

ONE table (below) holds every name, number and text. It writes
  Modules\\Horizons\\Horizons_FR_CIV4BuildingInfos.xml, Modules\\Horizons\\Horizons_FR_CIV4ArtDefines_Building.xml,
  XML\\GameText\\Modules\\Horizons\\Horizons_FR_CIV4GameText.xml, _work\\art_FR.tsv
Prices come from content\\r17\\tools\\cost_r17.py at every run (emit_r17.py). Edit here and re-run; never hand-edit the
generated files. notes_FR.md is by hand (list, sources, neighbours, doubts).
"""
import os, sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from emit_r17 import *  # noqa: F401,F403  (helpers only)
import emit_r17 as X

BATCH, TITLE, ERA_WORD = 'FR', 'Renaissance', 'Renaissance'
SPEC = []


def B(**k):
    k.setdefault('kind', 'REG')
    k.setdefault('gates', [])
    k.setdefault('eff', [])
    k.setdefault('props', [])
    SPEC.append(k)


# ====================================================================================== THE TABLE
# ------------------------------------------------------------------ Renaissance Lifestyle (63, need 1)
B(key='HZ_BOTTEGA', name='Bottega', tech='TECH_RENAISSANCE_LIFESTYLE', adv='ADVISOR_CULTURE',
  eff=[('YieldChanges', yields(0, 3)), ('CommerceChanges', commerce(2, 0, 4))], gp=('UNIT_ARTIST', 1),
  flav=[('CULTURE', 4), ('PRODUCTION', 2)],
  summary='+3 production, +4 culture, +2 gold, Great Artist 1',
  pedia="In Renaissance Italy paintings, bronzes and goldwork came out of the bottega, the workshop of a master "
        "who trained apprentices and worked with assistants. Andrea del Verrocchio, born in Florence around 1435, "
        "kept one of the most famous. First apprenticed to a goldsmith, he worked as sculptor, painter and "
        "goldsmith alike, and his advancement owed much to the patronage of the Medici. "
        "Leonardo da Vinci, Pietro Perugino and Lorenzo di Credi passed through his workshop, and Leonardo helped "
        "him paint The Baptism of Christ. Few paintings can be given to Verrocchio himself with certainty, a sign "
        "of how much was shared work; his best known sculpture is the equestrian statue of Bartolomeo Colleoni in "
        "Venice. His workshop was in Florence, where he belonged to the Guild of St Luke.",
  strategy="A master's workshop of painters, sculptors and goldsmiths adds production, culture, gold and Great "
           "Artists.",
  icon='A workshop bench with a half-finished bronze horse statuette, brushes and a panel painting on an easel. '
       'Bronze, ochre and Florentine red.')

# ------------------------------------------------------------------ Astronomy (65, need 1)
B(key='HZ_RUNDETAARN', name='Rundetaarn', kind='WW', tech='TECH_ASTRONOMY', adv='ADVISOR_SCIENCE',
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(0, 6, 4)), ('CommerceChangeDoubleTimes', commerce(0, 0, 1000))],
  gp=('UNIT_SCIENTIST', 3), props=[('EDUCATION', 8), ('TOURISM', 4)],
  flav=[('SCIENCE', 7), ('CULTURE', 3)],
  summary='+6 research, culture 4, +1 happiness, Great Scientist 3, education 8, tourism 4',
  place='Copenhagen, Denmark',
  pedia="The Round Tower in Copenhagen was one of the many building projects of King Christian IV of Denmark. "
        "Astronomy mattered more and more in seventeenth-century Europe, as states competing for colonies needed "
        "accurate navigation, and the first national observatory had opened at Leiden in 1632. After Tycho Brahe "
        "left Denmark, the king's astronomer Christian Longomontanus proposed in 1625 a tower to replace Brahe's "
        "demolished Stjerneborg, and the plan grew into the Trinitatis Complex, joining an observatory, a students' "
        "church and the university library. The foundation stone was laid on 7 July 1637 and the tower was "
        "finished in 1642, with Longomontanus as the first director of its observatory. Instead of stairs, a "
        "spiral ramp of seven and a half turns climbs to the platform 34.8 metres above the ground; in 1716 Tsar "
        "Peter the Great rode up it on horseback.",
  strategy="A royal observatory tower over the capital brings research, culture, Great Scientists, education and "
           "visitors.",
  icon='A thick round brick tower with a small observatory dome on its flat top.',
  splash='A massive round tower of red brick rising above the roofs of an old city, a small domed observatory on '
         'its railed platform, a church gable joined to its side; inside, a cutaway shows a broad spiral ramp '
         'with a rider on horseback climbing it.',
  palette='Brick red, copper green and pale northern sky; sturdy, learned.')

# ------------------------------------------------------------------ Leadership (65, need 1)
B(key='HZ_WAR_SCHOOL', name='War School', kind='NW', tech='TECH_LEADERSHIP', adv='ADVISOR_MILITARY',
  eff=[('CommerceChanges', commerce(0, 12, 2)), ('iExperience', 3), ('iGreatGeneralRateModifier', 25)],
  gp=('UNIT_GREAT_GENERAL', 6), props=[('EDUCATION', 12)],
  flav=[('MILITARY', 6), ('SCIENCE', 2)],
  summary='+12 research, +2 culture, +3 experience for units built here, +25 percent Great General rate (empire), GG 6, education 12',
  place='Siegen, Germany',
  pedia="Count John VII of Nassau-Siegen, born in 1561, was one of the most important military theorists of his "
        "day. His notes, gathered into a Kriegsbuch, a book of war, held all the military knowledge of his time "
        "and many new ideas, and they helped his cousin Maurice of Nassau reform the army of the Dutch Republic. "
        "John wanted to give the Protestant cause good leaders, and in 1616 he founded a Kriegsschule, a war "
        "school, in Siegen, probably the world's first military academy. The princes he asked for money gave him "
        "nothing, and his wife wrote to King Christian IV of Denmark asking for an old debt to be paid. The Thirty "
        "Years' War broke out so soon that the school could not take effect and soon closed, but two of John's "
        "descendants carried his idea on: William of Schaumburg-Lippe founded academies of artillery and military "
        "engineering, and Friedrich Wilhelm von Steuben organised the Continental Army.",
  strategy="A school that trains officers instead of leaving them to learn in the field gives units experience, "
           "speeds Great Generals across the realm and adds research, a little culture and education.",
  icon='A castle hall with a long table covered by a fortification plan, a cadet in armour beside a tutor.',
  splash='A great hall in a hilltop castle above a small German town: young noblemen in breastplates gathered '
         'round a long table with plans of bastions and drill diagrams, pikes and muskets racked along the wall, '
         'a drill square visible through tall windows.',
  palette='Oak brown, steel grey and banner orange; disciplined, studious.')

# ------------------------------------------------------------------ Political Philosophy (65, need 1)
B(key='HZ_LEVIATHAN', name='Leviathan', kind='WW', tech='TECH_POLITICAL_PHILOSOPHY', adv='ADVISOR_CULTURE',
  eff=[('iHappiness', 2), ('CommerceChanges', commerce(2, 3, 5)), ('CommerceChangeDoubleTimes', commerce(0, 0, 1000))],
  gp=('UNIT_GREAT_STATESMAN', 3), props=[('CRIME', -3)],
  flav=[('CULTURE', 5), ('SCIENCE', 3)],
  summary='culture 5, research 3, gold 2, +2 happiness, Great Statesman 3, crime -3',
  place='London, England',
  pedia="Leviathan, or The Matter, Forme and Power of a Commonwealth Ecclesiasticall and Civil, is a work of "
        "political theory by the English philosopher Thomas Hobbes, written during the English Civil War and "
        "published in 1651. It argues that without government people would live in a state of nature, a war of "
        "all against all in which life is nasty, brutish and short, and that only a social contract setting up a "
        "strong, undivided sovereign can prevent civil war. It is one of the earliest and most influential works "
        "of social contract theory. Hobbes named it after the sea monster of the Book of Job. Its famous "
        "frontispiece, etched by the Parisian Abraham Bosse after long discussion with Hobbes, shows a crowned "
        "giant rising over a landscape with a sword and a crosier, his torso and arms made of more than three "
        "hundred people, the subjects of the commonwealth.",
  strategy="The great book of the social contract brings culture, research, happiness and Great Statesmen and "
           "cuts crime.",
  icon='A crowned giant holding a sword and a crosier, his body made of tiny people, rising over hills.',
  splash='The famous frontispiece brought to life: a colossal crowned figure rising from behind green hills and a '
         'walled town, holding a sword and a bishop\'s crosier, his torso and arms made of hundreds of tiny '
         'figures, a printed title page in an architectural frame below.',
  palette='Engraving black, parchment cream and royal crimson; grave, monumental.')

# ------------------------------------------------------------------ Colonialism (66, need 1)
B(key='HZ_CABILDO', name='Cabildo', tech='TECH_COLONIALISM', adv='ADVISOR_ECONOMY',
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(3, 0, 2)), ('iMaintenanceModifier', -5)],
  props=[('CRIME', -1)],
  flav=[('GOLD', 3), ('GROWTH', 2)],
  summary='+3 gold, +2 culture, +1 happiness, -5 percent maintenance here, crime -1',
  pedia="A cabildo, also called an ayuntamiento, was the council that governed a municipality in Castile and "
        "later in the Spanish colonies. The word shares its Latin root, capitulum, with the English word chapter. "
        "In theory every municipality in Spanish America and the Spanish Philippines had one, and a municipality "
        "took in not only the town but the countryside around it. The council was made up of regidores, four to "
        "twelve depending on the size of the place and usually 24 in the largest cities, who shared out the "
        "administration among themselves, and one or two alcaldes, chosen by the regidores every first of "
        "January, who judged criminal and civil cases in the first instance. In time many regidores were "
        "appointed by the crown instead of elected by the heads of household, and royal corregidores were sent "
        "to preside over the councils.",
  strategy="A colonial town council cuts the cost of running the city and adds gold, culture and order.",
  icon='A two-storey arcaded white council house with a small bell tower on a town square. White lime, '
       'terracotta roof and colonial blue.')

# ------------------------------------------------------------------ Lead Glass (66, need 1)
B(key='HZ_FLINT_GLASS_WORKS', name='Flint Glass Works', tech='TECH_LEAD_GLASS', adv='ADVISOR_ECONOMY',
  eff=[('YieldChanges', yields(0, 4)), ('CommerceChanges', commerce(3, 0, 2))],
  flav=[('PRODUCTION', 3), ('GOLD', 2)],
  summary='+4 production, +3 gold, +2 culture',
  pedia="Lead glass, called crystal in the trade, replaces the calcium of ordinary potash glass with lead oxide. "
        "The lead raises the refractive index from about 1.5 to between 1.7 and 1.8, so that cut glass sparkles "
        "like a prism, and it lowers the working temperature of the melt. In England it was developed by George "
        "Ravenscroft, a London businessman in the import and export trade and the son of a merchant with close "
        "ties to Venice, who sought an alternative to Venetian cristallo under the auspices of the Worshipful "
        "Company of Glass Sellers. In 1674 he applied to King Charles II for a patent as sole maker of lead "
        "crystal in England, and his workshop at Henley-on-Thames, with two teams of glass blowers, made mainly "
        "drinking glasses. Because he used flint as his source of silica, the new material was called flint "
        "glass.",
  strategy="A glasshouse making brilliant lead crystal adds production, gold and culture.",
  icon='A sparkling cut-glass goblet in front of a glowing glass furnace mouth. Crystal white, furnace orange '
       'and soot black.')

# ------------------------------------------------------------------ Naval Cannon (66, need 1)
B(key='HZ_GUN_WHARF', name='Gun Wharf', tech='TECH_NAVAL_CANNON', adv='ADVISOR_MILITARY', gates=[('bWater', 1)],
  eff=[('YieldChanges', yields(0, 4)), ('CommerceChanges', commerce(2)),
       ('DomainProductionModifiers', domain_prod([('DOMAIN_SEA', 15)])),
       ('DomainFreeExperiences', domain_xp([('DOMAIN_SEA', 3)]))],
  flav=[('MILITARY', 3), ('PRODUCTION', 3)],
  summary='+4 production, +2 gold, +15 percent production of ships, +3 experience for ships; coastal',
  pedia="Warships did not keep their guns when they were laid up: a ship leaving active service had its cannon "
        "taken out and stored until they were needed again. The Ordnance Office, which equipped army and navy "
        "alike with cannon and munitions, therefore needed places near the dockyards to keep, repair and make "
        "ready guns, carriages and ammunition. At Portsmouth it used Portchester Castle, where a large storehouse "
        "was built in 1521, then the Town Quay, and from 1676 a leased wharf on Portsmouth Point. Between 1706 "
        "and 1714 the Board of Ordnance built a Gun Wharf on land reclaimed from the sea, with a Grand Storehouse "
        "150 metres long, completed in 1710, carriage stores and a pair of forges for repairs. Gunpowder was kept "
        "apart, in the Square Tower.",
  strategy="A harbour yard that stores, repairs and readies naval guns speeds shipbuilding and gives ships "
           "experience in a coastal city.",
  icon='A row of black cannon barrels on a stone quay before a long brick storehouse, a warship mast behind. '
       'Iron black, brick red and harbour grey.')

# ------------------------------------------------------------------ Critical Thought (68, need 1)
B(key='HZ_ACADEMY_OF_EXPERIMENT', name='Academy of Experiment', tech='TECH_CRITICAL_THOUGHT', adv='ADVISOR_SCIENCE',
  eff=[('CommerceChanges', commerce(0, 5, 2))], gp=('UNIT_SCIENTIST', 1), props=[('EDUCATION', 5)],
  flav=[('SCIENCE', 5)],
  summary='+5 research, +2 culture, Great Scientist 1, education 5',
  pedia="Critical thought needs evidence as well as argument. In 1657 two students of Galileo, Giovanni Alfonso "
        "Borelli and Vincenzo Viviani, founded in Florence the Accademia del Cimento, the Academy of Experiment, "
        "paid for by Prince Leopoldo de' Medici and Grand Duke Ferdinando II. Its motto, Provando e riprovando, "
        "means proving and proving again: providing proofs of true facts and refuting false ones. The members "
        "worked as a close group under their princely patrons, and their single publication, the Saggi di "
        "naturali esperienze, opened with an account of the highly accurate instruments they used, at a time when "
        "the measurement of physical phenomena was something new. That manual of experiment began the process of "
        "standardising methods, instruments and measurements throughout Europe, although the academy itself "
        "lasted only about a decade.",
  strategy="A society that tests every claim by experiment adds research, culture, Great Scientists and "
           "education.",
  icon='A tall glass thermometer and a barometer tube on a table under a Medici coat of arms. Glass clear, '
       'mercury silver and Medici gold.')

# ------------------------------------------------------------------ Heliocentrism (68, need 1)
B(key='HZ_LENS_GRINDERS_WORKSHOP', name="Lens Grinder's Workshop", tech='TECH_HELIOCENTRISM', adv='ADVISOR_SCIENCE',
  eff=[('YieldChanges', yields(0, 3)), ('CommerceChanges', commerce(1, 4))], props=[('EDUCATION', 2)],
  flav=[('SCIENCE', 4), ('PRODUCTION', 2)],
  summary='+3 production, +4 research, +1 gold, education 2',
  pedia="Spectacles were invented in northern Italy in the second half of the thirteenth century as an "
        "improvement on reading stones, and they started an optical industry of grinding and polishing lenses, "
        "first in Venice and Florence and later in the spectacle-making centres of the Netherlands and Germany. "
        "Spectacle makers worked more from experience than from theory, but their experiments produced the "
        "compound microscope around 1595 and the refracting telescope in 1608, both in the Netherlands. With the "
        "telescope and microscope came a great deal of experiment with lens shapes in the seventeenth and early "
        "eighteenth centuries, as makers tried to correct the faults of simple lenses. Spherical surfaces are not "
        "the ideal shape for a lens, but they are by far the simplest to which glass can be ground and polished, "
        "so the grinder's skill decided how sharp an image could be.",
  strategy="Craftsmen who grind and polish lenses for spectacles and telescopes add production, research and "
           "education.",
  icon='A hand-turned grinding lathe holding a glass lens disc, a brass telescope tube on the bench. Glass blue, '
       'brass and walnut brown.')

# ------------------------------------------------------------------ Glasshouses (68, need 1)
B(key='HZ_PINERY', name='Pinery', tech='TECH_HZ_GLASSHOUSES', adv='ADVISOR_GROWTH',
  eff=[('iHappiness', 1), ('iHealth', 1), ('YieldChanges', yields(2)), ('CommerceChanges', commerce(3))],
  flav=[('GROWTH', 3), ('GOLD', 2)],
  summary='+2 food, +3 gold, +1 happiness, +1 health',
  pedia="Pineapples are tropical, and growing them in a northern European winter took glass, labour and manure. "
        "The first pineapples known to have been grown in Europe were raised in the Netherlands in 1685, and in "
        "England none were grown until about 1715. A pineapple pit, or pinery, consisted of three trenches just "
        "below ground level, covered with glass and joined by two cavity walls. The outer trenches were filled "
        "with about fifteen tonnes of fresh horse manure, and the heat it gave off as it decomposed passed "
        "through small gaps at the foot of the walls and rose into the central trench, where the pineapples grew "
        "at an artificially high temperature. Keeping that heat steady took a huge amount of manure and manual "
        "work. One of the earliest examples in Britain has been found by archaeologists at Heligan in Cornwall.",
  strategy="A glazed pit warmed by rotting manure grows exotic fruit, adding food, gold, happiness and health.",
  icon='A long low glass frame over a sunken pit, a ripe pineapple glowing inside. Glass green, pineapple gold '
       'and dark earth.')

# ------------------------------------------------------------------ Patent Rights (69, need 1)
B(key='HZ_MILLWRIGHTS_WORKSHOP', name="Millwright's Workshop", tech='TECH_PATENT_RIGHTS', adv='ADVISOR_ECONOMY',
  eff=[('YieldChanges', yields(0, 3)), ('YieldModifiers', yields(0, 10)), ('CommerceChanges', commerce(1, 2))],
  gp=('UNIT_GREAT_ENGINEER', 1),
  flav=[('PRODUCTION', 4), ('SCIENCE', 1)],
  summary='+3 production, +10 percent production, +2 research, +1 gold, Great Engineer 1',
  pedia="Millwrights were the engineers of the age of water and wind. Long before engineering became a "
        "profession they were the carpenters who designed and built whole mills: they knew drive shafts, "
        "bearings, gearing and belts, laid out the water wheel, carved the gear mechanisms and erected the "
        "machinery, and their craft is called the forerunner of modern mechanical engineering. Inventions of this "
        "kind were what the first patents protected. Venice granted a patent in 1416 for a device for turning "
        "wool into felt, Florence gave the architect Filippo Brunelleschi a three-year patent in 1421 for a barge "
        "with hoisting gear, and from 1450 Venice protected new and inventive devices that were made known to the "
        "Republic. Its Statute of 1474 is generally taken as the start of patent law.",
  strategy="Builders of mills and machines add production, research and Great Engineers.",
  icon='A large wooden gear wheel being fitted by a carpenter with a mallet, a waterwheel beyond. Oak brown, '
       'iron grey and river blue.')

# ------------------------------------------------------------------ Stock Brokering (69, need 1)
B(key='HZ_BROKERS_OFFICE', name="Brokers' Office", tech='TECH_STOCK_BROKERING', adv='ADVISOR_ECONOMY',
  eff=[('CommerceChanges', commerce(5, 1)), ('CommerceModifiers', commerce(10)), ('iTradeRouteModifier', 10)],
  flav=[('GOLD', 5)],
  summary='+5 gold, +10 percent gold, +1 research, +10 percent trade route yield',
  pedia="In the City of London the trade in stocks grew up in coffee houses. Jonathan's Coffee-House was opened "
        "around 1680 by Jonathan Miles in Change Alley, and by 1694 it was one of a few coffee houses where one "
        "could meet stockbrokers and learn prices. In 1698 the broker John Castaing posted there the prices of "
        "stocks and commodities in a list called The Course of the Exchange and Other Things, and that year "
        "dealers expelled from the Royal Exchange for rowdiness moved to Jonathan's. In 1761 a club of 150 "
        "brokers and jobbers was formed to trade stocks; in 1773 it put up its own building in Sweeting's Alley, "
        "known at first as New Jonathan's and later as the Stock Exchange. Daniel Defoe described the scene in "
        "his pamphlet The Anatomy of Exchange Alley in 1719.",
  strategy="Brokers who match buyers and sellers of shares add gold, a little research and richer trade.",
  icon='A coffee-house table covered with printed price lists, a quill and a tall coffee pot. Paper cream, '
       'coffee brown and ink black.')

# ------------------------------------------------------------------ Calculus (71, need 1)
B(key='HZ_NAVAL_ARCHITECTS_OFFICE', name="Naval Architects' Office", tech='TECH_CALCULUS', adv='ADVISOR_SCIENCE',
  gates=[('bWater', 1)],
  eff=[('YieldChanges', yields(0, 3)), ('CommerceChanges', commerce(0, 3)),
       ('DomainProductionModifiers', domain_prod([('DOMAIN_SEA', 20)]))],
  props=[('EDUCATION', 2)],
  flav=[('PRODUCTION', 3), ('SCIENCE', 2)],
  summary='+3 production, +3 research, +20 percent production of ships, education 2; coastal',
  pedia="Shipwrights long built by eye and rule of thumb. Fredrik Henrik af Chapman, born at the royal dockyard "
        "in Gothenburg in 1721 and trained in shipbuilding, saw that he lacked the higher mathematics needed to "
        "work out a ship's draught and stability while it was still a design. In 1748 he sold his share of a "
        "shipyard to study, and among his teachers was the English mathematician Thomas Simpson, who had worked "
        "out methods of calculating the volume of irregular surfaces and bodies. Chapman went on to apply "
        "mathematical calculation to the relations between rigging, displacement, water resistance and the "
        "centre of gravity of a hull. His Architectura Navalis Mercatoria of 1768 and his Treatise on "
        "Shipbuilding of 1775 are pioneering works, and he has been credited as the first person to apply "
        "scientific methods to shipbuilding.",
  strategy="Designers who calculate a hull before it is built add production and research and speed "
           "shipbuilding in a coastal city.",
  icon='A drafting table with a ship hull plan, curves, dividers and a half-model of a hull. Paper white, ink '
       'blue and pine.')

# ------------------------------------------------------------------ Explosives (71, need 2)
B(key='HZ_POWDER_MILL', name='Powder Mill', tech='TECH_EXPLOSIVES', adv='ADVISOR_MILITARY',
  eff=[('YieldChanges', yields(0, 6)), ('CommerceChanges', commerce(3)),
       ('UnitCombatFreeExperiences', ucombat_xp([('UNITCOMBAT_SIEGE', 2)]))],
  once=[('FLAMMABILITY', 10)],
  flav=[('PRODUCTION', 4), ('MILITARY', 2)],
  summary='+6 production, +3 gold, +2 experience for siege units, flammability 10',
  pedia="A powder mill made gunpowder from sulphur, saltpetre and charcoal. Crude saltpetre was dissolved in "
        "boiling water, skimmed and left to recrystallise in shallow wooden vats; charcoal was burnt from cheap "
        "local wood in retorts kept apart from the other buildings; sulphur and charcoal were ground fine in "
        "separate mills. The three were then mixed with moist saltpetre and compacted beneath heavy rotating "
        "wheels, and the pressed cake went to a corning mill, where toothed wheels of bronze or zinc cut it into "
        "grains of the right size. Static electricity or lightning could set the powder off, and most mills had "
        "occasional explosions that destroyed a whole building and killed those working nearby, so successful "
        "mills were laid out as separate buildings spaced well apart.",
  strategy="A mill that grinds and corns gunpowder adds production and trains gunners, at the price of a real "
           "risk of fire.",
  icon='A low stone mill house with heavy edge-runner wheels inside, set apart behind an earth bank. Stone grey, '
       'charcoal black and sulphur yellow.')

B(key='HZ_ROYAL_GUNPOWDER_MILLS', name='Waltham Abbey Powder Mills', kind='WW', tech='TECH_EXPLOSIVES',
  adv='ADVISOR_MILITARY',
  eff=[('YieldChanges', yields(0, 8)), ('YieldModifiers', yields(0, 10)), ('CommerceChanges', commerce(3, 2, 3)),
       ('CommerceChangeDoubleTimes', commerce(0, 0, 1000)),
       ('UnitCombatFreeExperiences', ucombat_xp([('UNITCOMBAT_SIEGE', 3), ('UNITCOMBAT_GUN', 2)]))],
  gp=('UNIT_GREAT_ENGINEER', 2), once=[('FLAMMABILITY', 10)], props=[('TOURISM', 2)],
  flav=[('PRODUCTION', 6), ('MILITARY', 4)],
  summary='+8 production, +10 percent production, gold 3, research 2, culture 3, Great Engineer 2, experience '
          'for siege and gun units',
  place='Waltham Abbey, England',
  pedia="Gunpowder making is believed to have begun at Waltham Abbey, north of London, in the middle of the "
        "seventeenth century, on the site and water supply of a medieval water-powered fulling mill later used "
        "as an oil mill. The River Lea, led through the works by sluices, locks and channels, some of them dug in "
        "the seventeenth century or earlier, powered mills and carried specialised barges, and the works became "
        "one of the main suppliers of the Ordnance Board. On 18 October 1787, at the urging of Sir William "
        "Congreve, the Crown bought the mills for 10,000 pounds, and only then did they become the Royal "
        "Gunpowder Mills; after eighteen months of rebuilding, powder was "
        "made again from February 1789. The site worked for more than 300 years, later developing smokeless "
        "powders, and it is the only one of Britain's three royal gunpowder mills to survive virtually intact.",
  strategy="A great state powder works by a river adds heavy production, gold, research and Great Engineers and "
           "trains gunners, but its stores are a fire risk.",
  icon='A cluster of low mill buildings beside a canal with a barge, separated by grassy blast banks.',
  splash='Low brick and timber mill houses scattered among willows and grassy blast mounds along branching '
         'canals of a slow river, a covered powder barge being poled along, workers in leather aprons, a '
         'water wheel turning beside a sluice.',
  palette='Willow green, brick red and slate water grey; tense, orderly.')

# ------------------------------------------------------------------ Artificial Cold (72, need 1)
B(key='HZ_YAKHCHAL', name='Yakhchal', tech='TECH_HZ_ARTIFICIAL_COLD', adv='ADVISOR_GROWTH',
  eff=[('iHappiness', 1), ('iHealth', 2), ('iFoodKept', 10), ('CommerceChanges', commerce(2))],
  flav=[('GROWTH', 4)],
  summary='+2 health, +1 happiness, keeps 10 percent food on growth, +2 gold',
  pedia="A yakhchal, Persian for ice pit, is an ancient type of ice house found above all in the Dasht-e Lut and "
        "Dasht-e Kavir deserts of Iran, and records show such structures from as early as 400 BC. A yakhchal "
        "usually had a domed building above ground over a store dug below it, with shade walls and icy pools, "
        "and the ice kept there through the year served to preserve food, chill drinks and make desserts such "
        "as faloodeh and sorbets. The technique travelled. In Mughal India Akbar, who reigned from 1556 to 1605, "
        "had ice carried from Kashmir to Delhi, Agra and Lahore by a relay of fourteen stages, delivering it in "
        "two days with the help of saltpetre, and his ab-dar khana, the water department at Fatehpur Sikri, used "
        "sandstone cisterns and qanats to cool water and make sherbets.",
  strategy="A domed desert ice house keeps food and drink cold, adding health, happiness, stored food and a "
           "little gold.",
  icon='A tall stepped mud-brick cone dome beside a long shade wall in a desert. Mud ochre, shadow blue and '
       'ice white.')

# ------------------------------------------------------------------ Liberalism (72, need 1)
B(key='HZ_DEBATING_SOCIETY', name='Debating Society', tech='TECH_LIBERALISM', adv='ADVISOR_CULTURE',
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(1, 3, 3))], props=[('EDUCATION', 3)],
  flav=[('CULTURE', 3), ('SCIENCE', 2)],
  summary='+3 culture, +3 research, +1 gold, +1 happiness, education 3',
  pedia="Debating societies arose in the Age of Enlightenment. In London the clergyman John Henley opened an "
        "Oratory in 1726 to reform the way public speaking was done, advertised its events in print and fitted "
        "his room with two platforms for debates and entrances for collecting admission fees. The Society of "
        "Cogers was founded in London in 1755 and still meets, and a debating club started by Edmund Burke in "
        "1747 inspired the Hist of Trinity College Dublin. By the middle of the eighteenth century London's "
        "growing middle class had made debating a lively part of city life: in 1780 thirty-five societies "
        "advertised debates for audiences of 650 to 1,200. A president put the question, speakers had fixed "
        "times, slander and insult were forbidden, and a vote closed the debate. People of every rank, men and "
        "women alike, could take part.",
  strategy="A society where citizens argue public questions and vote on them adds culture, research, happiness "
           "and education.",
  icon='A speaker at a lectern on a small platform facing a packed room of men and women in tricorn hats and '
       'bonnets. Candle gold, coat blue and wood brown.')

# ------------------------------------------------------------------ Mine Warfare (72, need 2)
B(key='HZ_SAPPERS_SCHOOL', name="Sappers' School", tech='TECH_MINE_WARFARE', adv='ADVISOR_MILITARY',
  eff=[('YieldChanges', yields(0, 4)), ('CommerceChanges', commerce(1, 1)), ('iDefense', 10),
       ('UnitCombatFreeExperiences', ucombat_xp([('UNITCOMBAT_SIEGE', 3)]))],
  props=[('HZ_PREPAREDNESS', 3)],
  flav=[('MILITARY', 4), ('PRODUCTION', 3)],
  summary='+4 production, +1 gold, +1 research, +10 percent defence, +3 experience for siege units, '
          'preparedness 3',
  pedia="A sapper, in the sense first used by the French army, dug the trenches that let a besieging force come "
        "close to a fortress under musket and artillery fire. The word comes from the French sapeur, from saper, "
        "to undermine or to dig under a wall so that it falls, and the trench itself was called a sappe, from an "
        "old French word for a spade. Using methods perfected by the engineer Vauban, sappers began a trench at "
        "an angle that kept it out of the line of the defenders' fire, then changed its course to zig-zag "
        "towards the wall, each leg bringing the attackers' guns closer until the fortress cannon were silenced "
        "and the walls could be breached. Sappers were thus experts at demolishing or getting round "
        "fortifications, and their duties later grew to include demolitions, bridge building and the laying "
        "and clearing of mines.",
  strategy="A school of siege engineers adds production and defence and gives siege units experience.",
  icon='A zig-zag trench with wicker gabions leading towards a bastion wall, a spade crossed with a pick. Earth '
       'brown, wicker tan and smoke grey.')

B(key='HZ_BOCK_CASEMATES', name='Bock Casemates', kind='WW', tech='TECH_MINE_WARFARE', adv='ADVISOR_MILITARY',
  eff=[('iHappiness', 1), ('iDefense', 50), ('YieldChanges', yields(0, 3)), ('CommerceChanges', commerce(2, 0, 4)),
       ('CommerceChangeDoubleTimes', commerce(0, 0, 1000))],
  gp=('UNIT_GREAT_GENERAL', 3), props=[('TOURISM', 5), ('HZ_PREPAREDNESS', 8)],
  flav=[('MILITARY', 5), ('CULTURE', 3)],
  summary='+50 percent defence, culture 4, production 3, gold 2, +1 happiness, Great General 3, tourism 5, '
          'preparedness 8',
  place='Luxembourg City, Luxembourg',
  pedia="The Bock is a rocky promontory at the eastern corner of the old upper town of Luxembourg, where Count "
        "Siegfried built his castle in 963, the start of the city. Over the centuries the Bock and the defences "
        "around it were strengthened, attacked and rebuilt. In 1684 Vauban took the city for Louis XIV after a "
        "month-long siege that flattened the Bock fortifications, and then greatly enlarged the defences. Beneath "
        "them ran casemates that began as the cellars of the medieval castle; in 1744, in the Austrian period, "
        "General Neipperg enlarged these underground passages, whose main gallery is 110 metres long and up to 7 "
        "metres wide, and in war they could shelter up to 1,200 soldiers. Lazare Carnot called Luxembourg the "
        "best fortress in the world apart from Gibraltar. The fortress was demolished after the Treaty of London "
        "of 1867, but the casemates remain.",
  strategy="Rock-cut galleries under a great fortress give the city a strong defence, preparedness, Great "
           "Generals, culture and visitors.",
  icon='A sheer rock cliff pierced by rows of small gun openings, a stone bridge at its foot.',
  splash='A towering sandstone cliff above a green river valley, its face pierced by tiers of dark gun ports of '
         'underground galleries, ramparts and a castle ruin on top, an arched viaduct crossing the valley and '
         'old town roofs beyond.',
  palette='Sandstone gold, moss green and shadow black; stern, enduring.')

# ------------------------------------------------------------------ Constitution (73, need 1)
B(key='HZ_LAW_LIBRARY', name='Law Library', tech='TECH_CONSTITUTION', adv='ADVISOR_CULTURE',
  eff=[('CommerceChanges', commerce(1, 3, 2))], props=[('CRIME', -1), ('EDUCATION', 3)],
  flav=[('SCIENCE', 3), ('CULTURE', 2)],
  summary='+3 research, +2 culture, +1 gold, crime -1, education 3',
  pedia="A constitution is only as strong as knowledge of the law behind it. Law libraries serve courts, "
        "legislatures, schools of law and lawyers, keeping statutes, the reports of decided cases and "
        "commentaries on them. The earliest common-law libraries were founded in London in the late fifteenth "
        "century, among them those of Gray's Inn and Lincoln's Inn. The tradition went with English law to "
        "Australia, Canada, India and New Zealand, where law libraries are found in law schools, courts, "
        "government offices, law firms and barristers' chambers. Great collections were often built by gift: "
        "at Oxford the personal library of Charles Viner was bequeathed to the Radcliffe Library in 1756. In many "
        "American states public law libraries are kept in the local courthouses.",
  strategy="A library of statutes and decided cases adds research, culture and education and helps keep crime "
           "down.",
  icon='Tall shelves of calf-bound law reports with a reading desk and an open volume under a lamp. Calf brown, '
       'gilt and green baize.')

# ------------------------------------------------------------------ Elixirs and Tonics (73, need 1)
B(key='HZ_PUMP_ROOM', name='Pump Room', tech='TECH_ELIXIRS_AND_TONICS', adv='ADVISOR_GROWTH',
  eff=[('iHappiness', 1), ('iHealth', 1), ('CommerceChanges', commerce(3, 0, 1))],
  flav=[('GROWTH', 3), ('GOLD', 2)],
  summary='+1 health, +1 happiness, +3 gold, +1 culture',
  pedia="In the spa towns of the eighteenth century visitors took the waters by drinking them. At Bath in "
        "Somerset, beside the Roman Baths, the first Pump Room was designed by John Harvey in 1706 at the request "
        "of Beau Nash, the town's master of ceremonies; water was pumped into the room from the hot springs, and "
        "visitors could drink it or take other refreshments. The present Grand Pump Room was begun by Thomas "
        "Baldwin, whose preparatory digging uncovered the foundations of a Roman temple precinct. After Baldwin "
        "was declared bankrupt in 1793, John Palmer continued the work, and the building was opened by the "
        "Duchess of York on 28 December 1795. A music gallery filled one recess, and in another a clock stood "
        "beneath a marble statue of Nash.",
  strategy="A spa hall where visitors drink the healing waters adds health, happiness, gold and a little culture.",
  icon='A tall classical hall with a fountain basin pouring warm spring water into glasses. Bath stone gold, '
       'water green and white.')

# ------------------------------------------------------------------ Rifling (73, need 2)
B(key='HZ_RIFLE_MAKERS_SHOP', name="Rifle Maker's Shop", tech='TECH_RIFLING', adv='ADVISOR_MILITARY',
  eff=[('YieldChanges', yields(0, 5)), ('CommerceChanges', commerce(3)),
       ('UnitCombatFreeExperiences', ucombat_xp([('UNITCOMBAT_GUN', 2)]))],
  flav=[('MILITARY', 3), ('PRODUCTION', 3)],
  summary='+5 production, +3 gold, +2 experience for gun units',
  pedia="Rifling is a set of spiral grooves cut inside a gun barrel to spin the bullet and steady its flight. "
        "Straight grooves, meant to collect powder fouling, were in use by at least 1480, and early attempts at "
        "spiral grooves are recorded by Gaspard Kollner, a gunsmith of Vienna, in 1498 and by Augustus Kotter of "
        "Nuremberg in 1520. Because the grooves had to be cut by hand, rifles were costly to make, and for long "
        "they served wealthy hunters who valued accuracy more than speed of fire. Rifles were long unpopular with "
        "armies, but in 1800 a trial held by the British Board of Ordnance at Woolwich chose the rifle of the "
        "English gunsmith Ezekiel Baker, modelled on the German Jaeger rifle, after eleven of its twelve shots "
        "struck a circle six feet across.",
  strategy="A workshop that cuts rifled barrels adds production and gold and gives riflemen experience.",
  icon='A gun barrel clamped in a long rifling bench with a spiral guide rod, a finished rifle on the wall. Steel '
       'grey, walnut and brass.')

B(key='HZ_PROOF_HOUSE', name='Proof House', kind='NW', tech='TECH_RIFLING', adv='ADVISOR_MILITARY',
  eff=[('YieldChanges', yields(0, 6)), ('YieldModifiers', yields(0, 10)), ('CommerceChanges', commerce(3)),
       ('iMilitaryProductionModifier', 20),
       ('UnitCombatFreeExperiences', ucombat_xp([('UNITCOMBAT_GUN', 3)]))],
  props=[('HZ_PREPAREDNESS', 5), ('CRIME', -6)],
  flav=[('MILITARY', 5), ('PRODUCTION', 4)],
  summary='+6 production, +10 percent production, +20 percent military production, +3 gold, +3 experience for '
          'gun units, preparedness 5, crime -6',
  place='London, England',
  pedia="A gun barrel that bursts can kill the person firing it, so gunmakers came to test their barrels before "
        "sale. The Gunmakers' Company of London received its royal charter of incorporation in 1637, in the reign "
        "of Charles I, with broad powers of search, view, gauge, proof, trial and marking of firearms; its proof "
        "mark, the letters GP under a crown, is still in use. The first proof house was built in 1657 near the "
        "Tower of London, in Aldgate, and since 1675 the company has been at the Proof House on Commercial Road "
        "in Whitechapel, which still proves guns every day. With a police constable, the company may still search "
        "for unproved guns and seize them, a duty it has carried out for nearly 400 years.",
  strategy="The national testing house for gun barrels speeds military production, gives gun units experience "
           "and adds production and safety.",
  icon='A crowned GP proof mark stamped on a steel gun barrel.',
  splash='A walled brick yard in old London with a low proof house: rows of gun barrels clamped in a heavy '
         'timber firing frame behind a blast wall, a smoke cloud from a proving charge, clerks stamping crowned '
         'marks on barrels at a bench.',
  palette='London brick, gunsmoke grey and crown gold; exacting, sober.')

# ------------------------------------------------------------------ Representative Democracy (75, need 2)
B(key='HZ_BURGESSES_HALL', name="Burgesses' Hall", tech='TECH_REPRESENTATIVE_DEMOCRACY', adv='ADVISOR_CULTURE',
  eff=[('iHappiness', 2), ('CommerceChanges', commerce(2, 0, 3))], props=[('CRIME', -1)],
  flav=[('CULTURE', 3), ('GROWTH', 2)],
  summary='+2 happiness, +3 culture, +2 gold, crime -1',
  pedia="In 1619 the governor of the Colony of Virginia, George Yeardley, following instructions from the "
        "Virginia Company, called for the election of twenty-two burgesses by the settlements and Jamestown. With "
        "the governor and his six-member Council of State they formed the first General Assembly, a single "
        "chamber. On 30 July 1619 Yeardley opened it for a six-day meeting in the new timber church on Jamestown "
        "Island, the first representative legislature in the Americas. The House of Burgesses became the lower "
        "house of the Virginia General Assembly, and from 1642 to 1776 it was an important force in Virginian "
        "politics beside the Crown-appointed governor. When Virginia declared its independence in 1776 it became "
        "the House of Delegates. A burgesses' hall stands for the place where a town's elected representatives "
        "meet.",
  strategy="A hall for the town's elected representatives adds happiness, culture and gold and helps keep "
           "crime down.",
  icon='A long low timber meeting house with a steep shingled roof and an open door, a ballot box on a table '
       'before it. Weathered timber, shingle grey and meadow green.')

B(key='HZ_FANEUIL_HALL', name='Faneuil Hall', kind='WW', tech='TECH_REPRESENTATIVE_DEMOCRACY',
  adv='ADVISOR_CULTURE',
  eff=[('iHappiness', 3), ('CommerceChanges', commerce(5, 0, 5)), ('CommerceChangeDoubleTimes', commerce(0, 0, 1000)),
       ('iTradeRouteModifier', 20)],
  gp=('UNIT_GREAT_STATESMAN', 3), props=[('TOURISM', 5)],
  flav=[('CULTURE', 5), ('GOLD', 4)],
  summary='+3 happiness, gold 5, culture 5, +20 percent trade route yield, Great Statesman 3, tourism 5',
  place='Boston, United States',
  pedia="In 1740 the Boston merchant and slave trader Peter Faneuil offered to give the town a market hall, and "
        "Faneuil Hall, designed by the painter John Smibert in the style of an English country market and funded "
        "in part by profits from the slave trade, opened in 1742. Stalls filled the ground floor; the Great Hall "
        "above held town meetings, public celebrations and military drills. The first building burned in 1761 "
        "and was rebuilt, and on 14 March 1763 the lawyer James Otis Jr. rededicated it to the cause of liberty. "
        "Patriots such as Otis and Samuel Adams spoke there so often that it was nicknamed the Cradle of Liberty, "
        "though Loyalists held events there too. Charles Bulfinch enlarged it in 1806, and a grasshopper "
        "weathervane still turns on its cupola.",
  strategy="A market hall that became a forum of liberty brings happiness, gold, culture, trade, Great Statesmen "
           "and visitors.",
  icon='A brick hall with a white cupola topped by a golden grasshopper weathervane.',
  splash='A red brick Georgian market hall with arched windows and a white cupola crowned by a gilded grasshopper '
         'weathervane, a crowd of townspeople in tricorns listening to an orator on its steps, market carts in the '
         'cobbled square.',
  palette='Boston brick red, white trim and gilt; lively, civic.')

# ------------------------------------------------------------------ Political Parties (76, need 1)
B(key='HZ_HUSTINGS', name='Hustings', tech='TECH_HZ_POLITICAL_PARTIES', adv='ADVISOR_CULTURE',
  eff=[('iHappiness', 2), ('CommerceChanges', commerce(2, 1, 3))],
  flav=[('CULTURE', 3), ('GROWTH', 2)],
  summary='+2 happiness, +3 culture, +2 gold, +1 research',
  pedia="A husting was first an assembly. The Old English husting and the Old Norse husthing, literally a house "
        "thing, were meetings of the followers or household retainers of a nobleman such as a king, earl or "
        "chief, and the Germanic thing was a governing assembly of free men. In London the Court of Husting was "
        "held on a platform at the Guildhall, presided over by the lord mayor, the sheriffs and the aldermen, "
        "and by 1719 the word had come to mean a temporary platform for political speeches. At elections the "
        "candidates spoke to the crowd from such platforms, and by the middle of the nineteenth century the "
        "word stood for the whole business of election campaigning. It still means any meeting at which the "
        "candidates of an election appear together before the voters.",
  strategy="A platform where rival candidates face the voters adds happiness, culture, gold and a little "
           "research.",
  icon='A tall open-air timber scaffold with steps, draped in party ribbons and banners, a poll book on a table at '
       'its foot. Timber brown, ribbon blue and orange.')

# ------------------------------------------------------------------ Mutual Aid (78, need 1)
B(key='HZ_BUILDING_SOCIETY', name='Building Society', tech='TECH_HZ_MUTUAL_AID', adv='ADVISOR_GROWTH',
  eff=[('iHappiness', 1), ('iHealth', 1), ('CommerceChanges', commerce(4))], props=[('CRIME', -2)],
  flav=[('GROWTH', 3), ('GOLD', 3)],
  summary='+4 gold, +1 happiness, +1 health, crime -2',
  pedia="Building societies began in Birmingham, a town growing fast in the late eighteenth century on the work "
        "of many small metalworking firms. In 1775 Richard Ketley, landlord of the Golden Cross inn at 60 Snow "
        "Hill, formed the world's first building society; taverns and coffeehouses were the meeting places of "
        "the town's clubs and societies. The members paid a set sum into a shared building fund and drew lots to "
        "decide which of them would next have land bought and a house built, and with that property as security "
        "the society could borrow more at a reasonable cost. Building societies grew into mutual institutions "
        "owned by their members, each with one vote, offering savings and home loans; borrowers and savers alike "
        "are members.",
  strategy="Neighbours who pool their savings to build each other houses add gold, happiness and health and help "
           "keep crime down.",
  icon='A row of new brick terraced houses with a tavern sign of a golden cross at the corner. Brick red, gold '
       'and soot grey.')


# ====================================================================================== WRITE
def main():
    X.write_all(sys.modules[__name__])
    return X.report(sys.modules[__name__])


if __name__ == '__main__':
    sys.modules.setdefault('gen_fr', sys.modules[__name__])
    sys.exit(main())
