# -*- coding: ascii -*-
"""Generator of batch FM (round 17 "Mosaic", Medieval): buildings, National Wonders and World Wonders for the thin
Medieval technologies of the plan (content\\r17\\research\\thin_techs_r17.tsv, batch FM, live columns 48-62).

    python -B gen_fm.py

ONE table (below) holds every name, number and text. It writes
  Modules\\Horizons\\Horizons_FM_CIV4BuildingInfos.xml, XML\\GameText\\Modules\\Horizons\\Horizons_FM_CIV4GameText.xml,
  _work\\art_FM.tsv
through emit_fm.py (same folder). Prices come from content\\r17\\tools\\cost_r17.py at every run. Edit here and re-run;
never hand-edit the generated files. notes_FM.md is by hand (list, sources, neighbours, doubts).

Kinds: ORD ordinary building, NW National Wonder, WW World Wonder. Effects are (tag, value) pairs in 'eff'.
"""
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from emit_fm import *  # noqa: F401,F403  (helpers only)
import emit_fm as X

BATCH = 'FM'
ROOT = os.path.dirname(HERE)
SPEC = []


def B(**k):
    k.setdefault('sizes', (1, 1, 1, 1))
    k.setdefault('gates', [])
    k.setdefault('props', [])
    SPEC.append(k)


# ====================================================================================== THE TABLE
# ------------------------------------------------------------------ Medieval Lifestyle (column 48)
B(key='HZ_MARKET_CROSS', name='Market Cross', kind='ORD', tech='TECH_MEDIEVAL_LIFESTYLE', adv='ADVISOR_ECONOMY',
  eff=[('CommerceChanges', commerce(2, 0, 1)), ('iHappiness', 1), ('iTradeRouteModifier', 10)],
  flav=[('GOLD', 3), ('GROWTH', 1)],
  summary='+2 gold +1 culture, +1 happiness, +10 percent trade route yield',
  pedia="A market cross marked the square where a town held its market. In medieval Britain the right to hold a "
        "regular market or fair was granted by the monarch, a bishop or a baron, and the cross showed where that "
        "right was exercised; some crosses may first have been religious markers at a crossroads. The tradition grew "
        "out of the free-standing carved stone crosses of early medieval Insular art, which go back to the seventh "
        "century. Market crosses range from carved spires, obelisks and crosses in small market towns such as "
        "Stalbridge in Dorset to large covered structures such as the Chichester Cross and the Malmesbury Market "
        "Cross, and a few were built of wood, as at Wymondham in Norfolk. In Scotland the mercat cross stood with "
        "the tolbooth and the kirk among the three marks of a burgh, and emigrants later raised such crosses in "
        "Canada and Australia.",
  strategy="The town's chartered market square: gold, a little culture, a happier town and richer trade routes.",
  icon='A tall carved stone cross on a stepped octagonal base in a cobbled square, a market stall awning beside it. '
       'Grey stone, cobble brown and awning red.')
B(key='HZ_TRES_RICHES_HEURES', name='Tres Riches Heures', kind='WW', tech='TECH_MEDIEVAL_LIFESTYLE',
  adv='ADVISOR_CULTURE',
  eff=[('YieldChanges', yields(2)), ('CommerceChanges', commerce(2, 0, 6)), ('iHappiness', 3)],
  gp=('UNIT_ARTIST', 3), props=[('TOURISM', 4)], flav=[('CULTURE', 8), ('GROWTH', 2)],
  summary='culture 6 (doubling), gold 2, food 2, +3 happiness, Great Artist 3, tourism 4',
  pedia="The Tres Riches Heures du Duc de Berry is a book of hours, a book of prayers for lay people, painted "
        "between about 1412 and 1416 for John, Duke of Berry, brother of King Charles V of France, by the Limbourg "
        "brothers Paul, Johan and Herman. Its 206 leaves of fine parchment hold 66 large and 65 small miniatures, "
        "painted with rare and costly pigments and gold, and it is counted among the most lavish manuscripts of "
        "the late Middle Ages. Most famous is its calendar, whose pictures show peasants at the farm work of the "
        "season and nobles in formal dress before carefully drawn castles and towns. When the duke and the "
        "painters died in 1416, perhaps of plague, the book was unfinished; Jean Colombe completed it around 1485 "
        "to 1489 for the Duke of Savoy. It is kept today in the Musee Conde at Chantilly.",
  strategy="The calendar of medieval life: culture, happiness, a little food and gold, Great Artist points and "
           "visitors.",
  icon='An open illuminated manuscript with a blue and gold calendar page showing tiny peasants before a white '
       'castle. Lapis blue, gold leaf and parchment cream.',
  splash='A lavish open book of hours on a lectern in a dim library: on the page a painted calendar scene of '
         'peasants harvesting under a blue sky with a gilded zodiac arc above, and a gleaming white French castle '
         'with pointed towers behind them. Lapis blue, gold leaf and parchment cream; precious, serene.')

# ------------------------------------------------------------------ Fire Brigades (column 49)
B(key='HZ_FIRE_LOOKOUT_TOWER', name='Fire Lookout Tower', kind='ORD', tech='TECH_FIRE_BRIGADES',
  adv='ADVISOR_GROWTH',
  obs=('TECH_FIRE_SUPPRESSION', 'BUILDING_FIRE_STATION', ['BUILDING_FIRE_STATION']),
  eff=[('CommerceChanges', commerce(0, 0, 0, 1)), ('iHappiness', 1), ('iDefense', 5)],
  once=[('FLAMMABILITY', -10)], props=[('CRIME', -1)], flav=[('GROWTH', 2), ('MILITARY', 1)],
  summary='+1 happiness, +1 espionage, flammability -10, crime -1, +5 percent defence; gives way to the Fire Station',
  pedia="A town of timber and thatch could burn down in a night, and its best defence was to see a fire early. "
        "Since 1405, without a break, the city of Lausanne has kept a lookout in the bell tower of its cathedral; "
        "the lookout's first duty was to warn of fire, and every night from ten until two the watch still cries the "
        "hour to the four directions. In Japan in the Edo period, fire lookout towers, the hinomi-yagura, stood beside the "
        "fire stations of the towns, each with a ladder, a lookout platform and an alarm bell. From them watchmen "
        "could see the whole town, and when fire broke out they rang the bell to call the firemen and warn the "
        "people. In the early nineteenth century Russian towns, "
        "where wood was the main building material, built fire stations with lookout towers called kalancha.",
  strategy="Watchmen high above the roofs: fires are caught early, the streets are a little safer and the people "
           "sleep easier. Gives way to the Fire Station.",
  icon='A slender wooden lookout tower with a ladder and a small roofed platform holding a hanging alarm bell. '
       'Weathered wood, bronze bell and dusk orange.')

# ------------------------------------------------------------------ Kites (column 49)
B(key='HZ_KITE_FISHERS_HUT', name="Kite Fishers' Hut", kind='ORD', tech='TECH_HZ_KITES', adv='ADVISOR_GROWTH',
  gates=[('bWater', 1), ('iMinAreaSize', 10)],
  eff=[('YieldChanges', yields(2, 1)), ('CommerceChanges', commerce(2)), ('iHealth', 1)],
  flav=[('GROWTH', 3), ('GOLD', 2)],
  summary='+2 food +1 production (kites and lines), +2 gold, +1 health; coastal city',
  pedia="A kite can carry a fishing line where no boat can go. In kite fishing a drop line with a lure or bait "
        "hangs from a kite flown over the water; the bait floats near the surface until a fish takes it, and the "
        "kite then drops at once, telling the fisherman to haul in. Kites let fishermen without boats reach "
        "deeper water, and let others fish over shallows and coral reefs where it is not safe to navigate. The "
        "islanders of Tobi build such kites from a large leaf stiffened with the ribs of coconut palm fronds, with "
        "a line of coconut fibre and a lure made of spider web, and in the pre-modern period Malays in Singapore "
        "also fished with kites. The kite itself is old: Chinese tradition credits the philosophers Mozi and Lu "
        "Ban with the first kites in the fifth century BC, and kites were known throughout Polynesia as far as "
        "New Zealand.",
  strategy="Fishing with kites over the reef brings food, gold and better health to a coastal city, and the hut makes its own kites and lines.",
  icon='A leaf kite flying above turquoise shallows, a thin line dropping from it to a lure on the water, a thatched '
       'hut on the beach. Leaf green, turquoise and sand.')

# ------------------------------------------------------------------ Vassalage (column 49)
B(key='HZ_MUSTER_FIELD', name='Muster Field', kind='ORD', tech='TECH_VASSALAGE', adv='ADVISOR_MILITARY',
  eff=[('YieldChanges', yields(0, 1)), ('CommerceChanges', commerce(0, 0, 1)), ('iExperience', 2),
       ('iMilitaryProductionModifier', 10), ('iWarWearinessModifier', -10)],
  gp=('UNIT_GREAT_GENERAL', 1), flav=[('MILITARY', 4), ('PRODUCTION', 1)],
  summary='+2 experience, +10 percent military production, -10 percent war weariness, +1 production +1 culture, '
          'Great General 1',
  pedia="Every spring the Franks held a great assembly, the Marchfield or Campus Martius, later called the "
        "Mayfield, between the sixth and the eighth centuries, and the Lombards had a similar custom in the eighth. "
        "It was a military and political gathering and the men came armed: in effect it was a muster of the army, "
        "perhaps descended from the Franks' service as allies of the Roman army. The assembly could decide on war, "
        "after which a campaign might begin at once. It was also a place of royal patronage, where the king handed "
        "out rewards and punishments and kept a direct bond with his fighting men; it could sit as a court to try "
        "charges of high treason, and kings issued their laws there. King Childebert II issued edicts at three "
        "assemblies held on the first of March, and every dated law of the Lombard kings Liutprand, Ratchis and "
        "Aistulf bears that date.",
  strategy="The yearly gathering of the armed vassals: seasoned troops, faster military production, steadier "
           "nerves in long wars and Great Generals.",
  icon='A green field with rows of planted lances and banners before a wooden royal dais under a canopy. Grass '
       'green, steel grey and banner red.')

# ------------------------------------------------------------------ Executions (column 50)
B(key='HZ_HANGMANS_HOUSE', name="Hangman's House", kind='ORD', tech='TECH_EXECUTIONS', adv='ADVISOR_MILITARY',
  eff=[('CommerceChanges', commerce(1, 0, 0, 1)), ('iHealth', 1), ('iEspionageDefense', 10)],
  props=[('CRIME', -1)], flav=[('MILITARY', 1), ('GROWTH', 1)],
  summary='crime -1, +1 health (the healer), +1 gold +1 espionage, +10 espionage defence',
  pedia="In the towns of early modern Germany the executioner was a salaried officer of the city, well paid yet "
        "shunned: his work was counted among the dishonourable trades, together with that of slaughterhouse "
        "workers and gravediggers. Franz Schmidt was executioner in Hof from 1573 and from 1578 until 1617 in "
        "Nuremberg, where his salary matched that of the city's wealthiest jurists and paid for a spacious "
        "residence. His journal, which survives in copies, records 361 executions and 345 lesser punishments in a "
        "career of 45 years; in his time Nuremberg regularly commuted drowning, the sentence for infanticide, to "
        "the sword, partly at the urging of Schmidt and some of the clergy. Throughout his career he also worked as a healer, and after he retired he made a new living "
        "as a medical consultant. In the end an imperial privilege from Ferdinand II declared him honourable and "
        "removed the stigma of his office.",
  strategy="The house of the city's executioner, who was often also its healer: less crime, better security and a "
           "little better health.",
  icon='A narrow half-timbered house built on a bridge over a river, a sword and a physician\'s jar on the door '
       'sign. Timber brown, river grey and dull red.')

# ------------------------------------------------------------------ Fundamentalism (column 50)
B(key='HZ_TEMPLAR_PRECEPTORY', name='Templar Preceptory', kind='ORD', tech='TECH_FUNDAMENTALISM',
  adv='ADVISOR_MILITARY',
  eff=[('YieldChanges', yields(2)), ('CommerceChanges', commerce(3)), ('iExperience', 2)],
  flav=[('MILITARY', 2), ('GOLD', 2)],
  summary='+2 food (the barns), +3 gold (the deposits), +2 experience for new units',
  pedia="A preceptory was a local house of the Knights Templar, the military order approved at the Council of "
        "Troyes in 1129; its preceptor, sometimes called the commander, ran its administration and provisions. Cressing in "
        "Essex, granted to the order in 1136, was among the earliest and largest Templar estates in England: some "
        "1,400 acres led by a preceptor with two or three knights or sergeants, a chaplain and a bailiff, about 160 "
        "tenant farmers, a bakehouse, a brewery, a dairy, a smithy, a watermill and a windmill. Its proceeds went to "
        "the Templars in the Crusader states. From 1150 a pilgrim could leave valuables at a preceptory and claim "
        "their worth in the Holy Land, an early form of banking. Cressing passed to the Hospitallers in 1309, and "
        "the order was dissolved in 1312. Its two great timber barns, of about 1220 and 1280, still stand.",
  strategy="The farm estate of a vanished order: a little food, gold and better-trained recruits.",
  icon='Two huge steep-roofed timber barns side by side behind a flint wall with a gate, a white banner with a red '
       'cross over the gate. Oak brown, tile red and white.')
B(key='HZ_MONTSEGUR', name='Montsegur', kind='WW', tech='TECH_FUNDAMENTALISM', adv='ADVISOR_CULTURE',
  eff=[('CommerceChanges', commerce(0, 3, 10)), ('iDefense', 50)],
  gp=('UNIT_PROPHET', 2), props=[('TOURISM', 4)], flav=[('CULTURE', 5), ('RELIGION', 4), ('MILITARY', 2)],
  summary='culture 10 (doubling), research 3, +50 percent city defence, Great Prophet 2, tourism 4',
  pedia="Montsegur, the safe hill, is a limestone peak in the foothills of the Pyrenees, in the Ariege. "
        "Around 1204 Raymond de Pereille rebuilt a fortified village on its summit, and in 1233 it became the seat "
        "and head of the Cathar church, a dualist Christian movement that the Albigensian Crusade and then the "
        "Inquisition set out to destroy. In May 1243 a royal army laid siege to "
        "the peak, held by a small garrison. The castle surrendered on 16 March 1244. Those who renounced the "
        "Cathar faith were allowed to leave; more than two hundred who would not were burned at the foot of the "
        "mountain. The Cathar village was razed, and the ruin on the summit today is a later castle, garrisoned "
        "until the seventeenth century. The village museum shows the known names of the "
        "dead. The last known Cathar perfect of the Languedoc was executed in 1321.",
  strategy="The last stronghold of a vanished church, now a place of memory: culture that doubles with time, a "
           "little learning, stronger walls, Great Prophet points and visitors.",
  icon='A plain ruined stone castle with high blank walls crowning a sheer bare limestone peak, a thin path '
       'winding up to it. Pale limestone, forest green and sky blue.',
  splash='The ruined castle of Montsegur on the summit of a sheer pale limestone peak in the Pyrenean foothills: '
         'plain high walls and a single arched gate, wooded slopes falling to a meadow where a simple stone stele '
         'stands; a winding footpath with a few walkers; snow-capped mountains far behind under a clear morning '
         'sky. Pale limestone, forest green and sky blue; quiet, solemn.')

# ------------------------------------------------------------------ Horse Collar (column 50)
B(key='HZ_HORSE_MILL', name='Horse Mill', kind='ORD', tech='TECH_HZ_HORSE_COLLAR', adv='ADVISOR_GROWTH',
  eff=[('YieldChanges', yields(1, 2)), ('YieldModifiers', yields(0, 5)),
       ('BonusYieldModifiers', bonus_ymod([('BONUS_HORSE', (0, 10))]))],
  flav=[('PRODUCTION', 4), ('GROWTH', 2)],
  summary='+1 food +2 production, +5 percent production (+10 percent more with Horses)',
  pedia="A horse mill, in Britain often called a horse gin, draws its power from an animal walking in a circle. "
        "The donkey- or horse-driven rotary mill was a Carthaginian invention of the fourth century BC: two "
        "animal-powered millstones of Sardinian lava were found in a shipwreck of about 375 to 350 BC near "
        "Mallorca, and the mill reached Italy in the third century BC. Horses, donkeys, oxen and camels turned "
        "such mills, most often to grind grain and to pump water. In one four-horse mill a heavy upright oak axle "
        "carried a great horizontal gear wheel, and a drive shaft took the power through the wall into a barn "
        "to drive the threshing machine and other machines. At the heads of shallow coal pits, horse gins raised "
        "the coal to the surface.",
  strategy="Horses at the capstan grind grain and drive machinery: food and production, better still with Horses.",
  icon='A horse walking a circular track, harnessed to a long beam turning a large wooden gear wheel under a '
       'conical roof. Chestnut brown, oak and straw.')

# ------------------------------------------------------------------ Papacy (column 50)
B(key='HZ_STUDIUM_GENERALE', name='Studium Generale', kind='ORD', tech='TECH_PAPACY', adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 2),
  eff=[('CommerceChanges', commerce(-1, 3, 1)), ('SpecialistCounts', specialists([('SPECIALIST_SCIENTIST', 1)]))],
  gp=('UNIT_SCIENTIST', 1), props=[('EDUCATION', 3)], flav=[('SCIENCE', 4), ('CULTURE', 1)],
  summary='+3 research +1 culture -1 gold, 1 Scientist slot, Great Scientist 1, education 3',
  pedia="Studium generale was the customary medieval name for a university. The term appeared early in the "
        "thirteenth century for a school that welcomed students from everywhere, not only from its own district; "
        "in time it came to mean a school that taught the arts and at least one of the higher faculties of "
        "theology, law or medicine, mostly through masters. Masters of the oldest schools, Salerno, Bologna and "
        "Paris, were welcome to teach anywhere, a privilege called the ius ubique docendi. In 1233 Pope Gregory "
        "IX granted the same right by bull to the masters of Toulouse, which he had founded in 1229, and soon "
        "every ambitious studium applied for such a bull; even Bologna and Paris received theirs in 1292. Papal "
        "bulls also let masters and students keep their church incomes elsewhere and guarded the schools from "
        "the interference of local civil and church authorities.",
  strategy="A university open to students from everywhere: research, education, a Scientist slot and Great "
           "Scientist points, at a small cost in gold.",
  icon='A rolled parchment bull with a hanging lead seal on a cord lying across an open book. Parchment cream, '
       'lead grey and red cord.')
B(key='HZ_PALACE_OF_THE_POPES', name='Palace of the Popes', kind='WW', tech='TECH_PAPACY', adv='ADVISOR_RELIGION',
  eff=[('CommerceChanges', commerce(5, 0, 6)), ('CommerceModifiers', commerce(10)), ('iHappiness', 2),
       ('iTradeRoutes', 1), ('SpecialistCounts', specialists([('SPECIALIST_PRIEST', 1)]))],
  gp=('UNIT_GREAT_STATESMAN', 2), props=[('TOURISM', 3)], flav=[('RELIGION', 5), ('GOLD', 4), ('CULTURE', 3)],
  summary='gold 5 +10 percent, culture 6 (doubling), +2 happiness, +1 trade route, 1 Priest slot, Great Statesman 2, '
          'tourism 3',
  pedia="From 1309 the popes lived not in Rome but in Avignon, where Clement V moved the papal curia to escape the "
        "violent disorder of Rome. Benedict XII had the old bishops' palace on the rock of Doms above the Rhone "
        "pulled down and replaced by a much larger building around a cloister, heavily fortified, the Palais "
        "Vieux; Clement VI, the most extravagant of the Avignon popes, and his successors added the Palais Neuf "
        "until 1364. Together they form the largest Gothic building of the Middle Ages. Six conclaves met in the "
        "palace between 1334 and 1394. Clement VI's court was a centre of music: he used the Mass of Notre Dame "
        "by Guillaume de Machaut, and Philippe de Vitry presented his Ars Nova there at the pope's invitation. "
        "The popes returned to Rome in 1377, but rival popes of the Schism lived here until 1403. The palace has "
        "been a World Heritage Site since 1995.",
  strategy="The fortified seat of a papal court: gold, culture, happiness, a trade route, a Priest slot, Great "
           "Statesman points and visitors.",
  icon='A massive pale Gothic fortress palace with tall square towers on a rock above a river. Pale limestone, '
       'river blue and sky.',
  splash='The colossal pale limestone Palace of the Popes in Avignon on its rock above the Rhone: sheer walls with '
         'tall pointed arches, square crenellated towers, a great gate; the broken arches of the Saint-Benezet '
         'bridge in the river below and red roofs of the town around. Pale limestone, terracotta and blue; '
         'imposing, sunlit.')

# ------------------------------------------------------------------ Rat Catching (column 52)
B(key='HZ_STADDLE_GRANARY', name='Staddle Granary', kind='ORD', tech='TECH_RAT_CATCHING', adv='ADVISOR_GROWTH',
  eff=[('YieldChanges', yields(2)), ('iHealth', 1), ('iFoodKept', 20)],
  props=[('DISEASE', -1)], flav=[('GROWTH', 4)],
  summary='+2 food, +1 health, keeps 20 percent of food on growth, disease -1',
  pedia="Staddle stones lifted a granary off the ground and out of reach of rats and mice. Each support was a "
        "tapering stone with a wider cap set on top, like a mushroom, so that a rodent climbing up met an "
        "overhang it could not pass, and wooden steps up to the door could be taken away and hung up "
        "out of reach. Raised stores also kept the grain clear of water seeping from the ground. The name comes through "
        "Middle English stathel from the Old English stathol, a foundation or support, and the first staddles "
        "were probably of wood. Granaries, hayricks and game larders stood on staddles in Britain, in Norway, "
        "where the raised storehouse is the stabbur, and in Galicia and Asturias in northern Spain. A fine "
        "granary of 1731 on staddle stones stands in the Weald and Downland Open Air Museum in West Sussex.",
  strategy="A granary on stone mushrooms that rats cannot climb: more food kept, more food grown and better health.",
  icon='A small timber granary raised on mushroom-shaped stone pillars, a frustrated rat at the foot of one. '
       'Weathered oak, grey stone and straw.')
B(key='HZ_NIGHT_SOIL_YARD', name='Night Soil Yard', kind='ORD', tech='TECH_RAT_CATCHING', adv='ADVISOR_GROWTH',
  eff=[('YieldChanges', yields(1)), ('iHealth', 1)],
  props=[('DISEASE', -2)], flav=[('GROWTH', 3)],
  summary='+1 health, +1 food (manure for the market gardens), disease -2',
  pedia="Every medieval town had to get rid of its waste. Towns provided public latrines, but never enough: London "
        "at the end of the fourteenth century had sixteen for some thirty thousand people. Private cesspits had "
        "to be dug out by hand, and in Tudor England the men who did it were called gong farmers. Because the "
        "work was thought unclean they were allowed to work only at night, and so were also known as nightmen; "
        "the waste, the night soil, had to be carried beyond the town boundary or to official dumps. In London "
        "much of it went to dumps on the Thames, such as the Dung Wharf, from which barges took it to be spread "
        "as manure on fields and market gardens. The work was well paid, at two shillings a ton in the late "
        "fifteenth century, and dangerous: in 1325 a man named Richard the Raker fell into a cesspit whose "
        "covering had rotted, and drowned.",
  strategy="Carting the town's filth away by night: a healthier city with less disease, and manure for the fields.",
  icon='A night scene of a lantern-lit cart with wooden barrels by a riverside wharf, a barge waiting. Night blue, '
       'lantern yellow and mud brown.')

# ------------------------------------------------------------------ Armor Crafting (column 54)
B(key='HZ_PLATE_ARMOURERS_WORKSHOP', name="Plate Armourers' Workshop", kind='ORD', tech='TECH_ARMOR_CRAFTING',
  adv='ADVISOR_MILITARY',
  eff=[('YieldChanges', yields(0, 3)), ('CommerceChanges', commerce(1)), ('YieldModifiers', yields(0, 5)),
       ('UnitCombatFreeExperiences', ucombat_xp([('UNITCOMBAT_MELEE', 2)])),
       ('UnitCombatProdModifiers', ucombat_prod([('UNITCOMBAT_MELEE', 15), ('UNITCOMBAT_MOUNTED', 15)])),
       ('BonusYieldModifiers', bonus_ymod([('BONUS_IRON_WARES', (0, 10))]))],
  flav=[('MILITARY', 3), ('PRODUCTION', 3)],
  summary='+3 production +5 percent (+10 percent more with Iron Wares), +1 gold, +15 percent melee and mounted '
          'units, +2 experience for melee units',
  pedia="Complete suits of plate armour grew out of the coat of plates, worn over mail in the late thirteenth and "
        "early fourteenth centuries, and by about 1420 a man-at-arms could be encased in steel from head to foot. The leading "
        "armourers were the northern Italians, above all those of Milan, and the southern Germans, each with a "
        "style of their own, though craftsmen moved from court to court and carried their methods with them: "
        "the later royal workshop at Greenwich, near London, brought in Italian, Flemish and mostly German "
        "masters. A full harness was costly and stayed with the upper ranks of society, while plainer munition "
        "armour, a breastplate, a helmet and gauntlets, was ordered for foot soldiers at a fraction of the price. "
        "Famous makers such as Filippo Negroli of Milan, of a leading dynasty of armourers, worked figures in "
        "relief into the steel.",
  strategy="Hammering steel plate for the army: production, better and cheaper melee and mounted units, and "
           "seasoned foot soldiers. Iron Wares make it work faster.",
  icon='A polished steel breastplate and helmet on a wooden stand beside an anvil and planishing hammers. '
       'Bright steel, forge orange and dark wood.')
B(key='HZ_PRIVY_WARDROBE', name='Privy Wardrobe', kind='NW', tech='TECH_ARMOR_CRAFTING', adv='ADVISOR_MILITARY',
  eff=[('YieldChanges', yields(0, 12)), ('CommerceChanges', commerce(8, 0, 1)), ('iHappiness', 1),
       ('iExperience', 3), ('iMilitaryProductionModifier', 25)],
  gp=('UNIT_GREAT_GENERAL', 7), props=[('TOURISM', 2), ('CRIME', -5)], flav=[('MILITARY', 6), ('GOLD', 2)],
  summary='royal arsenal: +12 production, +25 percent military production, +3 experience, gold 8, culture 1, '
          '+1 happiness, crime -5, Great General 7, tourism 2',
  pedia="England's royal arsenal began as a department of the king's household. The King's Privy Wardrobe at "
        "the Tower of London kept the arms and armour of the Crown, and in the middle of the fifteenth century it "
        "grew into the Office of the Armoury, overseen from 1423 by the Master of the King's Armour from the White "
        "Tower. The office made armour and edged weapons for the king and his armies, alongside the Office of "
        "Ordnance, which handled firearms, and it ran storehouses and workshops at Woolwich, at Portsmouth and in "
        "the royal palaces, most famously the Greenwich Armoury with its richly decorated ceremonial armour. Its "
        "master kept a store of armour and weapons ready for war. In 1545 a visiting foreign dignitary paid to "
        "view the collection at the Tower, and the Royal Armouries that grew from it count as the oldest museum "
        "of the United Kingdom and one of the oldest in the world.",
  strategy="The crown's own armoury and its guarded stores: a great workshop that raises seasoned troops quickly, "
           "pays its way and breeds Great Generals.",
  icon='Racks of gleaming armour and halberds inside a stone vaulted room of a white keep. White stone, steel and '
       'royal red.',
  splash='The vaulted interior of a white stone keep filled with racks of polished plate armour, helmets, '
         'halberds and swords, clerks with ledgers counting pieces by lantern light, a royal banner on the wall. '
         'Steel grey, white stone and royal red; orderly, formidable.')

# ------------------------------------------------------------------ Plague Medicine (column 54)
B(key='HZ_MAGISTRACY_OF_HEALTH', name='Magistracy of Health', kind='NW', tech='TECH_PLAGUE_MEDICINE',
  adv='ADVISOR_GROWTH',
  eff=[('CommerceChanges', commerce(0, 2)), ('iHealth', 3), ('iHappiness', 1), ('iGlobalHealth', 1),
       ('SpecialistCounts', specialists([('SPECIALIST_DOCTOR', 2)]))],
  gp=('UNIT_DOCTOR', 6), props=[('DISEASE', -15)], flav=[('GROWTH', 6), ('SCIENCE', 2)],
  summary='health board: +1 health in every city (precedent Hospitals of Jayavarman, NW, Medieval); here +3 health, '
          '+1 happiness, 2 Doctor slots, disease -15, research 2, Great Doctor 6',
  pedia="When the Black Death reached Venice in 1348, the republic appointed three guardians of public health, "
        "and Venice went on to lead the fight against plague. By then only one of its eighteen doctors was "
        "left. Towns everywhere hired plague doctors on public contracts, as Orvieto did in 1348 when it engaged "
        "Matteo Angelo at four times a normal doctor's fee; these municipal physicians treated above all the "
        "poor, who could not pay, and kept the public records of plague deaths. In 1377 the Republic of Ragusa, today Dubrovnik, "
        "made newcomers spend thirty days in a restricted place before entering the city, and in 1448 the "
        "Venetian Senate lengthened the wait to forty days, the quarantena that gave quarantine its name. In the "
        "papal city of Avignon, Pope Clement VI hired extra plague doctors to tend the sick.",
  strategy="A public board of health: every city of the realm is a little healthier, and this city gains health, "
           "doctors and protection from disease.",
  icon='A Venetian magistrate\'s table with a ledger, a seal and a lion banner, a small island hospital seen '
       'through the window. Crimson, gold and lagoon green.',
  splash='A Venetian council chamber: magistrates in crimson robes around a table with ledgers and seals, a '
         'winged lion banner on the wall; through tall windows a walled island hospital on the lagoon with boats '
         'waiting off its quay. Crimson, gold and lagoon green; grave, watchful.')

# ------------------------------------------------------------------ Armored Cavalry (column 55)
B(key='HZ_DESTRIER_STUD', name='Destrier Stud', kind='ORD', tech='TECH_ARMORED_CAVALRY', adv='ADVISOR_MILITARY',
  eff=[('YieldChanges', yields(1, 1)), ('CommerceChanges', commerce(2)),
       ('UnitCombatFreeExperiences', ucombat_xp([('UNITCOMBAT_MOUNTED', 3)])),
       ('UnitCombatProdModifiers', ucombat_prod([('UNITCOMBAT_MOUNTED', 25)])),
       ('BonusYieldModifiers', bonus_ymod([('BONUS_HORSE', (0, 10))]))],
  flav=[('MILITARY', 4), ('PRODUCTION', 1)],
  summary='+3 experience and +25 percent production for mounted units, +1 food +1 production (+10 percent with '
          'Horses), +2 gold',
  pedia="The destrier was the best-known war horse of the Middle Ages, the Great Horse that carried knights in "
        "battle, tournaments and jousts. The word names not a breed but a type: the finest and strongest war "
        "horses, usually stallions, bred and raised from foalhood for the needs of war. Highly prized, they were not "
        "common, and most knights rode coursers and rounceys. Research at the Museum of London suggests that war "
        "horses averaged fourteen to fifteen hands and differed from riding horses in strength, muscle and "
        "training rather than size, and medieval horse armour in the Royal Armouries was made for horses of "
        "fifteen to sixteen hands. In the campaigns of Edward III in the mid-fourteenth century demand drove "
        "prices up: in 1339 William de Bohun, Earl of Northampton, lost a destrier valued at a hundred pounds "
        "while on campaign in Flanders.",
  strategy="Breeding great war horses: knights and other mounted units are raised faster and better trained, "
           "and the stud pays its way. Horses make it work harder.",
  icon='A powerful dark stallion rearing inside a fenced paddock, a groom holding the halter, stable roof behind. '
       'Dark bay, green and timber.')

# ------------------------------------------------------------------ Charters (column 55)
B(key='HZ_PALAZZO_PUBBLICO', name='Palazzo Pubblico', kind='WW', tech='TECH_CHARTERS', adv='ADVISOR_ECONOMY',
  eff=[('CommerceChanges', commerce(4, 0, 6)), ('CommerceModifiers', commerce(15)), ('iHappiness', 3),
       ('iTradeRoutes', 1), ('SpecialistCounts', specialists([('SPECIALIST_LAWYER', 1)]))],
  gp=('UNIT_GREAT_STATESMAN', 2), props=[('CRIME', -2), ('TOURISM', 3)],
  flav=[('GOLD', 5), ('CULTURE', 4)],
  summary='gold 4 +15 percent, culture 6 (doubling), +3 happiness, +1 trade route, 1 Lawyer slot, Great Statesman 2, '
          'crime -2, tourism 3',
  pedia="The Palazzo Pubblico, the town hall of Siena, stands on the Piazza del Campo, its facade curving gently "
        "inward to answer the outward curve of the square. It was begun in 1297 as the seat of the government of "
        "the Republic of Siena, the Podesta and the Council of Nine, elected officials who held executive power "
        "and judged secular cases. Its bell tower, the Torre del Mangia, was built between 1325 and 1344 with a "
        "crown designed by the painter Lippo Memmi; it was meant to rise higher than the tower of rival Florence "
        "and was then the tallest structure in Italy. Inside, in the Hall of the Nine, Ambrogio Lorenzetti "
        "painted the frescoes known as the Allegory of Good and Bad Government, and a Maesta by Simone Martini "
        "is among the palace's other paintings. Its tower later served as the model for campaniles in England.",
  strategy="The palace of a self-governing commune: gold, culture, happiness, a trade route, a Lawyer slot, less "
           "crime, Great Statesman points and visitors.",
  icon='A curved brick Gothic town hall with a very tall slender bell tower crowned in white stone. Brick red, '
       'white stone and Tuscan blue.',
  splash='The shell-shaped Piazza del Campo in Siena seen from its upper rim: the curved red brick facade of the '
         'Palazzo Pubblico with Gothic triple windows and battlements, and the slender Torre del Mangia soaring '
         'above it to a white stone crown; townspeople and a few horsemen on the sloping brick square. Brick red, '
         'travertine white and Tuscan blue; civic, proud.')

# ------------------------------------------------------------------ Chivalry (column 56)
B(key='HZ_SQUIRES_HALL', name="Squires' Hall", kind='ORD', tech='TECH_CHIVALRY', adv='ADVISOR_MILITARY',
  eff=[('YieldChanges', yields(0, 1)), ('CommerceChanges', commerce(0, 0, 2)), ('iHappiness', 1),
       ('UnitCombatFreeExperiences', ucombat_xp([('UNITCOMBAT_MOUNTED', 3), ('UNITCOMBAT_MELEE', 2)]))],
  props=[('EDUCATION', 2)], flav=[('MILITARY', 4), ('CULTURE', 1)],
  summary='+3 experience for mounted and +2 for melee units, +2 culture +1 production, +1 happiness, education 2',
  pedia="A knight was trained from boyhood. A boy might serve in a lord's household as a page from about the age "
        "of seven and become a squire at about fourteen. The squire, from the Anglo-French esquier, shield "
        "bearer, in Latin scutifer or armiger, attended a knight: he saddled and groomed the horses, took care "
        "of the weapons and armour, and in time fought at his lord's side. At first the word could mean any "
        "servant who fought with his lord, or a man-at-arms below knightly rank, and it was used much like "
        "valet; later it came to mean a whole class of men just below the knights, until a lord of the manor "
        "might be known as a country squire. In this hall the pages and squires of a great household are lodged "
        "and taught arms, horsemanship and manners together.",
  strategy="Training pages and squires in arms and courtesy: seasoned knights and men-at-arms, culture and "
           "education.",
  icon='A young squire polishing a knight\'s helmet on a bench, a shield and saddle hanging on the wall behind. '
       'Oak brown, steel and heraldic blue.')
B(key='HZ_WINCHESTER_ROUND_TABLE', name='Winchester Round Table', kind='WW', tech='TECH_CHIVALRY',
  adv='ADVISOR_CULTURE',
  eff=[('CommerceChanges', commerce(0, 0, 8)), ('iHappiness', 4), ('iExperience', 2), ('iWarWearinessModifier', -20),
       ('UnitCombatFreeExperiences', ucombat_xp([('UNITCOMBAT_MOUNTED', 4)]))],
  gp=('UNIT_GREAT_GENERAL', 3), props=[('TOURISM', 4)], flav=[('CULTURE', 5), ('MILITARY', 5)],
  summary='culture 8 (doubling), +4 happiness, +2 experience (+4 more for mounted), -20 percent war weariness, '
          'Great General 3, tourism 4',
  pedia="In Winchester Castle hangs a round tabletop 5.5 metres across and weighing 1.2 tonnes, painted with the "
        "names of knights of King Arthur's court. The Round Table of legend first appears in 1155 in Wace's "
        "Roman de Brut, where Arthur makes it so that none of his quarrelling barons need accept a lower place "
        "than another. The Winchester table is real and medieval: dendrochronology dates its timbers to 1250 to "
        "1280, in the reign of Edward I, an Arthurian enthusiast who attended at least five Round Table "
        "festivals and held one himself in 1299. It was probably made for such a tournament; Martin Biddle, from "
        "the king's accounts, links it with a tournament Edward held near Winchester on 20 April 1290 to mark the "
        "betrothal of one of his daughters. The paintwork seen today was added by order of Henry VIII.",
  strategy="The table of Arthur's knights, where no one sits above another: culture, much happiness, seasoned "
           "knights, patience in long wars, Great General points and visitors.",
  icon='A huge round wooden tabletop painted in green and white segments with a red and white rose at its centre, '
       'hanging on a stone wall. Green, cream and rose red.',
  splash='A great medieval stone hall with tall arched windows and slender marble columns; on the end wall hangs '
         'an enormous painted round table divided into green and white segments like a sunburst, a crowned king '
         'painted at its top and a Tudor rose at its centre; knights in surcoats stand below. Green, cream and '
         'stone gold; legendary, solemn.')

# ------------------------------------------------------------------ Coal Mining (column 56)
B(key='HZ_BELL_PIT_COLLIERY', name='Bell Pit Colliery', kind='ORD', tech='TECH_COAL_MINING', adv='ADVISOR_ECONOMY',
  eff=[('YieldChanges', yields(0, 4)), ('CommerceChanges', commerce(1)), ('YieldModifiers', yields(0, 5)),
       ('iHealth', -1), ('BonusYieldModifiers', bonus_ymod([('BONUS_COAL', (0, 15))]))],
  props=[('AIR_POLLUTION', 1)], flav=[('PRODUCTION', 5)],
  summary='+4 production +5 percent (+15 percent more with Coal), +1 gold, -1 health, air pollution 1',
  pedia="Before deep mines, coal lying near the surface was won from bell pits. Miners sank a shaft to the seam, "
        "dug out the coal around its foot and raised it in buckets with a winch, like water from a well; as they "
        "worked outward the hollow widened into the shape of a bell. No props held the roof, and when the cavity "
        "grew too dangerous or fell in, a new pit was opened close by, so that lines of hollows still mark the "
        "seams they followed. Bell pits flooded easily and left much coal behind, but they needed little more "
        "than a shaft and a winch. They were dug in prehistoric times and through the Middle Ages, in the "
        "coalfields of Yorkshire, the Forest of Dean and Leicestershire, and a few worked until the early "
        "twentieth century around Ford in Northumberland.",
  strategy="Shallow coal pits: much more production, better still with Coal, at the price of some smoke and "
           "health.",
  icon='A wooden windlass over a round pit shaft, a bucket of black coal swinging up, spoil heaps around. Coal '
       'black, timber and grey.')
B(key='HZ_COAL_STAITHE', name='Coal Staithe', kind='ORD', tech='TECH_COAL_MINING', adv='ADVISOR_ECONOMY',
  gates=[('bWater', 1), ('bRiver', 1)],
  eff=[('YieldChanges', yields(0, 1)), ('CommerceChanges', commerce(2)), ('iTradeRoutes', 1),
       ('BonusYieldModifiers', bonus_ymod([('BONUS_COAL', (0, 10))]))],
  flav=[('GOLD', 3), ('PRODUCTION', 2)],
  summary='+1 trade route, +2 gold, +1 production (+10 percent with Coal); coast or river',
  pedia="Shortly after 1215 coal began to be traded from Scotland and north-east England, where the seams lay "
        "exposed on the seashore, so that the fuel became known as sea coal; as early as 1228 it was being taken "
        "from the north-east to London. A staithe, from the Norse word for a landing stage, was a wharf on a "
        "river or the coast, and the coalfields of Northumbria built coal staiths especially for loading coal "
        "onto ships, with chutes and ramps for the bulk cargo. The trade grew until smoke became a grievance: in "
        "1306 a royal proclamation forbade the craftsmen of London to burn sea coal in their furnaces and told "
        "them to go back to wood and charcoal. Edward III was the first king to take an interest in the coal trade "
        "of the north-east, issuing writs to regulate it and allowing coal to be exported to Calais.",
  strategy="Loading coal onto ships and barges: a new trade route, gold and some production. Needs a coast or a "
           "river; Coal makes it better.",
  icon='A timber jetty on tall legs over a river, a chute pouring coal into a moored keel boat. Coal black, timber '
       'and river grey.')

# ------------------------------------------------------------------ Porcelain Making (column 56)
B(key='HZ_POTTERY_STONE_WORKS', name='Pottery Stone Works', kind='ORD', tech='TECH_HZ_PORCELAIN_MAKING',
  adv='ADVISOR_ECONOMY',
  eff=[('YieldChanges', yields(0, 2)), ('CommerceChanges', commerce(2)), ('YieldModifiers', yields(0, 5)),
       ('BonusYieldModifiers', bonus_ymod([('BONUS_FINE_CLAY', (0, 10))]))],
  flav=[('PRODUCTION', 3), ('GOLD', 2)],
  summary='+2 production +5 percent (+10 percent more with Fine Clay), +2 gold',
  pedia="Chinese porcelain was made of two materials, kaolin and petuntse, the pottery stone or porcelain stone: "
        "a rock altered over geological time until, once processed, it becomes a raw material for ceramics. The "
        "name means little white bricks, after the form in which the prepared stone was carried to the potteries. "
        "By one account the finest porcelain used equal parts of petuntse and kaolin, and everyday ware two parts "
        "of stone to one of clay. Jingdezhen in Jiangxi, which became a major kiln site around 1004 in the reign "
        "of Emperor Zhenzong and took its name from his reign period, lay close to the best deposits of pottery "
        "stone and among pine forests that fed its kilns. The Yuan set up a porcelain bureau there, the Ming "
        "built imperial kilns, and by 1402 Jingdezhen had twelve of them.",
  strategy="Preparing porcelain stone for the kilns: production and gold, better still with Fine Clay.",
  icon='Neat stacks of small white bricks drying on wooden racks beside a stone basin, pine hills behind. White, '
       'pine green and grey.')

# ------------------------------------------------------------------ Parliaments (column 56)
B(key='HZ_SHIRE_HALL', name='Shire Hall', kind='ORD', tech='TECH_PARLIAMENTS', adv='ADVISOR_ECONOMY',
  eff=[('CommerceChanges', commerce(2, 0, 1)), ('iHappiness', 1),
       ('SpecialistCounts', specialists([('SPECIALIST_LAWYER', 1)]))],
  props=[('CRIME', -1)], flav=[('GOLD', 2), ('GROWTH', 1)],
  summary='+2 gold +1 culture, +1 happiness, 1 Lawyer slot, crime -1',
  pedia="In Anglo-Saxon England the shire court, or shire moot, kept order in the county and did much of its "
        "business, including the collection of taxes for the crown. Local magnates, lay and clerical, sat in it "
        "with the sheriff, the shire reeve, who after the Norman Conquest became the king's representative. It "
        "met at least twice a year and dealt mainly with civil cases such as disputes over land, hearing cases "
        "that the hundred courts had rejected. The county court also stood behind the election of the county's "
        "members of Parliament: from Simon de Montfort's Parliament of 1265 each shire sent two knights of the "
        "shire, and the historian Charles Seymour suggested that until 1430, when the vote was limited to "
        "freeholders of forty shillings, all free householders voted, as all were bound to attend the county court. The shire courts were "
        "abolished only in 1846.",
  strategy="The meeting place of the county court and its electors: gold, order, a Lawyer slot and a contented "
           "town.",
  icon='A long low stone hall with a row of tall pointed windows and a broad arched doorway, a crowd of townsmen '
       'at the steps. Grey stone, slate and green.')
B(key='HZ_RIDDERZAAL', name='Ridderzaal', kind='WW', tech='TECH_PARLIAMENTS', adv='ADVISOR_ECONOMY',
  eff=[('CommerceChanges', commerce(5, 0, 6)), ('iHappiness', 2), ('iGreatPeopleRateModifier', 25)],
  gp=('UNIT_GREAT_STATESMAN', 3), props=[('TOURISM', 3)], flav=[('GOLD', 4), ('CULTURE', 4)],
  summary='culture 6 (doubling), gold 5, +2 happiness, +25 percent great people here, Great Statesman 3, tourism 3',
  pedia="The Ridderzaal, the Hall of Knights, is the main building of the Binnenhof in The Hague, the thirteenth "
        "century inner court of the castle of the Counts of Holland. Count Floris IV bought a piece of land next "
        "to a small lake to build a house, and his grandson Floris V built the hall there as his manorial hall. "
        "Over the centuries the buildings of government grew up around the lake and took the hall in. From the "
        "early seventeenth century it was a busy market for booksellers, as Westminster Hall was in London, and "
        "later it served in turn as a market hall, a promenade, a drill hall, a public record office, a hospital "
        "ward and an office of the state lottery. Restored between 1898 and 1904, it is used each year on "
        "Prinsjesdag for the state opening of Parliament, when the monarch delivers the speech from the throne.",
  strategy="The great hall of a parliament: culture, gold, happiness, more great people here, Great Statesman "
           "points and visitors.",
  icon='A Gothic brick hall with a steep gable between two slender round towers. Brick red, slate grey and white.',
  splash='The Binnenhof courtyard in The Hague: the Ridderzaal, a tall Gothic hall of red brick with a steep gable, '
         'a great rose window and two slender round corner towers with pointed spires, a golden coach drawn up '
         'before its doors and a crowd watching. Brick red, slate grey and gold; stately, ceremonial.')

# ------------------------------------------------------------------ Warrants and Decrees (column 56)
B(key='HZ_TOLBOOTH', name='Tolbooth', kind='ORD', tech='TECH_WARRANTS_AND_DECREES', adv='ADVISOR_ECONOMY',
  eff=[('CommerceChanges', commerce(2, 0, 0, 1)), ('iTradeRouteModifier', 10), ('iEspionageDefense', 10)],
  props=[('CRIME', -2)], flav=[('GOLD', 3), ('MILITARY', 1)],
  summary='+2 gold +1 espionage, +10 percent trade route yield (tolls), crime -2, +10 espionage defence',
  pedia="The tolbooth was the main municipal building of a Scottish burgh from medieval times until the "
        "nineteenth century, and with the mercat cross and the kirk it was one of the three marks of a burgh. "
        "Burghs, created from the twelfth century, had the right to hold markets and to levy customs and tolls, "
        "and the tolbooth began as the place where these were collected. Royal burghs were governed by an elected "
        "council led by a provost and bailies, who also sat as magistrates over local crime, and the tolbooth "
        "grew to hold their council chamber, their court and their jail, with accused prisoners and debtors in "
        "its cells and a whipping post, stocks or jougs for public punishment. Most had a bell, often in a "
        "steeple, and later a clock. The oldest to survive intact are those of Musselburgh, of 1590, and the "
        "Canongate, of 1591; about ninety still stand.",
  strategy="Toll house, council chamber, court and jail in one: gold from tolls, richer trade routes, less crime "
           "and better security.",
  icon='A tall stone town house with a slim spired steeple and a clock face, barred windows on the ground floor. '
       'Grey stone, slate and gold clock.')

# ------------------------------------------------------------------ Algebra (column 57)
B(key='HZ_INHERITANCE_RECKONERS_OFFICE', name="Inheritance Reckoner's Office", kind='ORD', tech='TECH_ALGEBRA',
  adv='ADVISOR_ECONOMY',
  eff=[('CommerceChanges', commerce(2, 2)), ('CommerceModifiers', commerce(5)),
       ('SpecialistCounts', specialists([('SPECIALIST_LAWYER', 1)]))],
  props=[('EDUCATION', 1)], flav=[('GOLD', 3), ('SCIENCE', 2)],
  summary='+2 gold +5 percent, +2 research, 1 Lawyer slot, education 1',
  pedia="Islamic law fixes the shares of an estate. The science of the ordained quotas, ilm al-faraid, gives set "
        "portions to heirs named in the Quran, among them the mother, the father, the husband or wife and the "
        "daughters, and passes what remains to the residuary heirs; the Quran itself gives the son twice the "
        "share of a daughter. Working out the portions for a real family can be intricate. When the Persian "
        "mathematician al-Khwarizmi wrote his book on calculation by restoration and balancing in Baghdad around "
        "820, about half of it dealt with the rules of inheritance, which call for skill in first-order "
        "equations. The work's title, al-jabr, gave its name to algebra; Robert of Chester translated it into "
        "Latin in 1145, and it remained the principal mathematics textbook of European universities until the "
        "sixteenth century. In this office trained reckoners work out the division of estates for families and "
        "judges.",
  strategy="Reckoners who divide estates by the rules of law: gold, research, a Lawyer slot and fewer quarrels.",
  icon='A low desk with an open ledger of columns and figures, a reed pen and a small balance scale. Ink black, '
       'parchment and brass.')
B(key='HZ_IMPERIAL_SCHOOL_OF_MATHEMATICS', name='Imperial School of Mathematics', kind='NW', tech='TECH_ALGEBRA',
  adv='ADVISOR_SCIENCE',
  eff=[('CommerceChanges', commerce(6, 20, 3)), ('CommerceModifiers', commerce(0, 30)), ('iHappiness', 1),
       ('SpecialistCounts', specialists([('SPECIALIST_SCIENTIST', 2)]))],
  gp=('UNIT_SCIENTIST', 12), props=[('EDUCATION', 8)], flav=[('SCIENCE', 7), ('CULTURE', 1)],
  summary='state school of mathematics: research 20 +30 percent, gold 6, culture 3, +1 happiness, 2 Scientist slots, '
          'Great Scientist 12, education 8',
  pedia="China taught mathematics as a discipline of the state. Under the Sui dynasty a Law School, an Arithmetic "
        "School and a Calligraphy School were placed under the Guozijian, the imperial academy, and at the start "
        "of the Tang dynasty, while hundreds studied the classics, only thirty students were enrolled at the "
        "Calligraphy and Arithmetic Schools. In the 650s the mathematician Li Chunfeng compiled the Ten "
        "Computational Canons as the official texts for the imperial examinations in mathematics: ten works "
        "spanning more than a thousand years from the Zhou dynasty on, among them the Nine Chapters on the "
        "Mathematical Art and the Sea Island Mathematical Classic. Tang law fixed the years of study: one year "
        "for the Sunzi and the Five Administrative Sections together, three for the Nine Chapters with the Sea "
        "Island classic, four for the Method of Interpolation. The Song government actively promoted mathematics "
        "and issued official woodblock editions of the canons in 1084 and 1213.",
  strategy="The state's own school of mathematics: a great deal of research, Scientists, education and Great "
           "Scientists.",
  icon='Counting rods laid out in a grid on a lacquered table beside a stack of string-bound books. Black lacquer, '
       'bamboo yellow and vermilion.',
  splash='A Tang dynasty academy courtyard: young scholars in robes kneel at low tables working with bamboo counting '
         'rods laid in grids, a master reads from a string-bound canon, red-pillared halls with curved tiled roofs '
         'and a ginkgo tree behind. Vermilion, black lacquer and bamboo yellow; studious, orderly.')

# ------------------------------------------------------------------ Clockpunk (column 57)
B(key='HZ_GEAR_CUTTERS_SHOP', name="Gear Cutter's Shop", kind='ORD', tech='TECH_CLOCKPUNK', adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 2),
  eff=[('YieldChanges', yields(0, 3)), ('CommerceChanges', commerce(0, 2)), ('YieldModifiers', yields(0, 5))],
  flav=[('PRODUCTION', 3), ('SCIENCE', 2)],
  summary='+3 production +5 percent, +2 research',
  pedia="Clocks, like mills, run on toothed wheels, and the fourteenth century built wheelwork of a new "
        "complexity. Richard of Wallingford, the son of a blacksmith, studied for six years at Oxford, became a "
        "monk of St Albans and in 1327 its abbot, and there designed an astronomical clock described in his "
        "Tractatus Horologii Astronomici. It showed mean time in equal and unequal hours as well as true solar "
        "time, and was almost certainly the most complex clock mechanism in the British Isles; the only "
        "comparable mechanism documented in that century is the astrarium of Giovanni de Dondi. William of "
        "Walsham completed it about twenty years after Richard died in 1336, and it was apparently destroyed when "
        "St Albans Abbey was dissolved in 1539. Richard also built calculating instruments, among them an "
        "equatorium he called Albion that could predict eclipses without a set of tables.",
  strategy="Cutting the toothed wheels of clocks and machines: production and research.",
  icon='A brass gear wheel clamped in a cutting frame with files and a dividing plate on a workbench. Brass, steel '
       'and dark wood.')
B(key='HZ_PRAGUE_ASTRONOMICAL_CLOCK', name='Prague Astronomical Clock', kind='WW', tech='TECH_CLOCKPUNK',
  adv='ADVISOR_SCIENCE',
  eff=[('YieldChanges', yields(0, 2)), ('CommerceChanges', commerce(2, 5, 6)), ('CommerceModifiers', commerce(0, 10)),
       ('iHappiness', 2)],
  gp=('UNIT_SCIENTIST', 3), props=[('TOURISM', 5), ('EDUCATION', 4)], flav=[('SCIENCE', 6), ('CULTURE', 4)],
  summary='research 5 +10 percent, culture 6 (doubling), gold 2, production 2, +2 happiness, Great Scientist 3, '
          'tourism 5, education 4',
  pedia="On the south wall of the Old Town Hall in Prague hangs the Orloj, the astronomical clock. Its oldest "
        "parts, the clockwork and the astronomical dial, were made in 1410 by the clockmaker Mikulas of Kadan and "
        "Jan Sindel, professor of mathematics and astronomy at Charles University, and the clock is first "
        "recorded on 9 October 1410. The dial shows the places of the Sun and the Moon in the sky. Around 1490 a "
        "calendar dial was added; later repairs brought the hourly Walk of the Apostles, a skeleton representing "
        "Death that strikes the hour, and in 1865 to 1866 a golden rooster and a calendar dial painted by Josef "
        "Manes, whose original is now kept in the Prague City Museum. On 8 May 1945, during the Prague uprising, "
        "German fire set the hall ablaze and burned the wooden apostles, but brickwork shielded the clockwork, and "
        "the repaired clock ran again in 1948.",
  strategy="A clock that shows the heavens: research, culture, Great Scientist points, education and crowds of "
           "visitors.",
  icon='An ornate astronomical clock face of blue and gold rings with sun and moon pointers, a small skeleton '
       'figure beside it. Blue, gold and stone.',
  splash='The Gothic stone tower of the Old Town Hall in Prague: the great astronomical dial of blue, red and gold '
         'rings with sun and moon pointers, the round calendar dial below it, two small windows above where apostle '
         'figures pass, a skeleton ringing a bell at the side; a crowd gazes up from the square. Blue, gold and '
         'weathered stone; marvellous, intricate.')

# ------------------------------------------------------------------ Mineral Acids (column 57)
B(key='HZ_COPPERAS_WORKS', name='Copperas Works', kind='ORD', tech='TECH_HZ_MINERAL_ACIDS', adv='ADVISOR_ECONOMY',
  eff=[('YieldChanges', yields(0, 2)), ('CommerceChanges', commerce(2, 2)), ('YieldModifiers', yields(0, 5))],
  props=[('WATER_POLLUTION', 1)], flav=[('PRODUCTION', 3), ('GOLD', 2)],
  summary='+2 production +5 percent, +2 gold +2 research, water pollution 1',
  pedia="Green vitriol, iron sulphate, was known from ancient times as copperas. Copperas works made it from "
        "copperas stones, lumps of iron sulphide, laid in troughs and left exposed to the weather and to sea "
        "water for several years, until oxidation and bacteria had turned them into a liquor of iron sulphate "
        "and sulphuric acid. The salt was wanted for centuries. Dyers used it to fix their colours and as a "
        "mordant for wool, it blackened leather, and above all it went into iron gall ink, made with oak galls, "
        "the ink of writing from the Middle Ages until the end of the eighteenth century. The name copperas comes "
        "from a time when copper sulphate was called blue copperas and the sulphates of iron and zinc green and "
        "white copperas.",
  strategy="Making green vitriol for dyers, tanners and ink makers: production, gold and a little research, at "
           "some cost to the water.",
  icon='Long wooden troughs of dark stones under drip pipes beside a steaming boiling house. Rust brown, green '
       'liquor and grey.')

# ------------------------------------------------------------------ Tournaments (column 57)
B(key='HZ_TILTYARD', name='Tiltyard', kind='ORD', tech='TECH_TOURNAMENTS', adv='ADVISOR_CULTURE',
  eff=[('iHappiness', 1), ('iMilitaryProductionModifier', 10),
       ('UnitCombatFreeExperiences', ucombat_xp([('UNITCOMBAT_MOUNTED', 3)]))],
  gp=('UNIT_GREAT_GENERAL', 1), props=[('TOURISM', 1)], flav=[('MILITARY', 3), ('CULTURE', 2)],
  summary='+1 happiness, +3 experience for mounted units, +10 percent military production, Great General 1, '
          'tourism 1',
  pedia="A tiltyard was an enclosed courtyard for jousting, and tiltyards were a common feature of the castles and "
        "palaces of Tudor England. Henry VIII built one beside Whitehall Palace in London as a place of "
        "entertainment, the ground that is now Horse Guards Parade, and there the Accession Day tilts were held "
        "in the reigns of Elizabeth I and James I; it was a permanent structure with room, by one estimate, for "
        "ten to twelve thousand spectators. He built another at Hampton Court Palace, where the Tiltyard Tower "
        "served for watching the tournaments below. Ambitious young aristocrats rode in the Accession Day tilts "
        "of 1595 in elaborate costumes made for themselves and their servants. At Kenilworth Castle the tiltyard "
        "ran along the top of one of the dams of the castle's water defences.",
  strategy="A permanent ground for jousting: practised horsemen, faster military production, a happier town, "
           "Great General points and visitors.",
  icon='Two armoured riders charging with lances along a wooden barrier, a stand of spectators behind. Heraldic '
       'red and blue, wood and sand.')

# ------------------------------------------------------------------ Barbering (column 60)
B(key='HZ_BARBER_SURGEONS_HALL', name="Barber-Surgeons' Hall", kind='NW', tech='TECH_HZ_BARBERING',
  adv='ADVISOR_GROWTH',
  eff=[('CommerceChanges', commerce(8, 4)), ('iHealth', 4), ('iHappiness', 1),
       ('SpecialistCounts', specialists([('SPECIALIST_DOCTOR', 2)]))],
  gp=('UNIT_DOCTOR', 9), props=[('DISEASE', -10), ('EDUCATION', 3)], flav=[('GROWTH', 5), ('GOLD', 2)],
  summary='livery company: +4 health, +1 happiness, 2 Doctor slots, gold 8 research 4, disease -10, education 3, '
          'Great Doctor 9',
  pedia="In medieval London barbers did far more than cut hair. The Barbers' Company is first mentioned in 1308, "
        "when Richard le Barbour was elected by the Court of Aldermen to keep order among his fellows, and barber "
        "surgeons first assisted monks, who were forbidden by papal decrees to shed blood. Surgeons with little "
        "skill as barbers joined the company until, in 1368, they were allowed a fellowship of their own; the "
        "barbers became a company by royal charter in 1462, and in 1540 an Act of Parliament united the two as "
        "the Company of Barbers and Surgeons, whose first master was the royal physician Thomas Vicary. Hans "
        "Holbein the Younger painted the granting of its charter. After dissection was licensed in 1540, public "
        "demonstrations were held four times a year in the Great Hall of Barber-Surgeons' Hall in Monkwell "
        "Street. The surgeons left in 1745 to form their own company.",
  strategy="The livery company of barbers and surgeons: fees and dues, health, doctors, anatomy lessons and Great "
           "Doctors.",
  icon='A barber\'s pole of red and white stripes beside a guild coat of arms over a timbered hall door. Red, white '
       'and oak.',
  splash='The great hall of a London livery company: a crowd of barbers and surgeons in gowns around a central '
         'table where a lecturer demonstrates anatomy, a painted royal charter scene on the wall, a striped pole '
         'by the door and tall leaded windows. Oak brown, red and white; learned, earnest.')

# ------------------------------------------------------------------ Diving Bell (column 60)
B(key='HZ_BELL_DIVERS_BARGE', name="Bell Divers' Barge", kind='ORD', tech='TECH_HZ_DIVING_BELL', adv='ADVISOR_ECONOMY',
  gates=[('bWater', 1), ('iMinAreaSize', 10)],
  eff=[('YieldChanges', yields(0, 2)), ('CommerceChanges', commerce(3)), ('iTradeRouteModifier', 15),
       ('DomainProductionModifiers', domain_prod([('DOMAIN_SEA', 10)])),
       ('DomainFreeExperiences', domain_xp([('DOMAIN_SEA', 2)]))],
  flav=[('PRODUCTION', 2), ('GOLD', 2)],
  summary='+2 production +3 gold, +15 percent trade route yield (clear harbour), +10 percent naval production, '
          '+2 experience for ships; coastal city',
  pedia="A diving bell, lowered open end down, traps air in which a worker can breathe at the bottom. In 1535 "
        "Guglielmo de Lorena built and tested one to explore a sunken vessel in a lake near Rome, though it held "
        "air for only a few minutes. In 1642 Edward Bendall built two large barrels weighted with lead and open "
        "at the bottom to raise a ship that had sunk and blocked the harbour of Charlestown at Boston, on terms "
        "that gave him all of the salvage if he cleared it. Between 1663 and 1665 the divers of Albrecht von "
        "Treileben, working from a bell, raised most of the guns of the warship Vasa, which had sunk in Stockholm "
        "harbour in 1628. In 1691 Edmond Halley planned a bell with a window whose air was renewed by weighted "
        "barrels sent down from the surface, and in 1789 John Smeaton fed one with air from a pump.",
  strategy="Divers working from a bell keep the harbour clear and raise what the sea has taken: production, gold, "
           "better trade routes and a stronger fleet. Coastal cities only.",
  icon='A heavy bronze bell hanging from a crane on a flat barge over green water, a diver\'s air hose trailing. '
       'Bronze, sea green and timber.')

# ------------------------------------------------------------------ Pike Squares (column 60)
B(key='HZ_POLEARM_SMITHY', name='Polearm Smithy', kind='ORD', tech='TECH_HZ_PIKE_SQUARES', adv='ADVISOR_MILITARY',
  eff=[('YieldChanges', yields(0, 3)), ('CommerceChanges', commerce(1)), ('YieldModifiers', yields(0, 5)),
       ('UnitCombatProdModifiers', ucombat_prod([('UNITCOMBAT_MELEE', 25)])),
       ('BonusYieldModifiers', bonus_ymod([('BONUS_IRON_WARES', (0, 10))]))],
  flav=[('PRODUCTION', 3), ('MILITARY', 3)],
  summary='+3 production +5 percent (+10 percent more with Iron Wares), +1 gold, +25 percent production of melee '
          'units',
  pedia="The halberd, an axe blade topped with a spike on a long shaft, often with a hook behind the blade, was the "
        "first weapon of the Swiss. The chronicler John of Winterthur described it as a new weapon used by the "
        "Swiss at the Battle of Morgarten in 1315, and it was their primary arm through the fourteenth and early "
        "fifteenth centuries, until they added the pike to repel knights and roll over enemy foot; the halberd "
        "stayed for close combat, and its hook could pull a horseman to the ground. A Swiss peasant killed Charles "
        "the Bold, Duke of Burgundy, with a halberd at the Battle of Nancy. The German landsknechts, who imitated "
        "the Swiss, carried pikes with halberds beside them. As pike units came to guard musketeers, halberdiers "
        "grew fewer, nine in every hundred Dutch infantrymen in 1588, but the weapon was still carried in the "
        "mid-seventeenth century.",
  strategy="Forging pike heads and halberds for the foot: production and much faster melee units, better still "
           "with Iron Wares.",
  icon='A rack of long pikes and a halberd with axe blade, spike and hook leaning by a smith\'s anvil. Steel, ash '
       'wood and forge orange.')

# ------------------------------------------------------------------ Public Post (column 60)
B(key='HZ_IMPERIAL_POST', name='Imperial Post', kind='NW', tech='TECH_HZ_PUBLIC_POST', adv='ADVISOR_ECONOMY',
  eff=[('CommerceChanges', commerce(18, 3, 0, 10)), ('CommerceModifiers', commerce(20)), ('iTradeRoutes', 5),
       ('iTradeRouteModifier', 50), ('iForeignTradeRouteModifier', 50), ('iHappiness', 1), ('iEspionageDefense', 20)],
  gp=('UNIT_MERCHANT', 11), flav=[('GOLD', 6), ('SCIENCE', 1)],
  summary='postal network: +5 trade routes, +50 percent trade route yield (+50 more on foreign routes), gold 18 '
          '+20 percent, research 3, espionage 10, +1 happiness, +20 espionage defence, Great Merchant 11',
  pedia="The posts of Europe were built by one family. Around 1290, after Milan had conquered Bergamo, Omodeo "
        "Tasso organised thirty-two of his relatives into a Company of Couriers that linked Milan with Venice and "
        "Rome. The Tasso, later Taxis, linked Bergamo with Vienna by 1450 and Vienna with Brussels around 1480; "
        "Janetto von Taxis was appointed chief master of postal services at Innsbruck in 1489, and from 1490 a "
        "private postal enterprise grew out of their relays of couriers. Emperor Maximilian I ennobled the family "
        "in 1512, and from Brussels they bound the Habsburg Netherlands to the Spanish court. In 1517 Charles V "
        "named Johann Baptista von Taxis general postmaster of the Imperial Post, and from 1615 the head of the "
        "family held the title of Hereditary Postmaster General of the Holy Roman Empire. The family ran the "
        "Imperial Post until 1806 and its successor until 1867.",
  strategy="The head office of a post for the whole realm: postage fees that grow with the city's wealth, trade "
           "routes and couriers to foreign courts, news, better security and Great Merchants.",
  icon='A post rider blowing a curved horn, a leather mail bag at the saddle, a posthorn emblem behind. Imperial '
       'yellow, black and brown.',
  splash='A post station on an Alpine road at dawn: a rider in yellow and black livery blowing a curved post horn '
         'gallops off with a leather mail bag while a fresh horse is led out for the next relay, a painted '
         'posthorn sign over the inn door and mountains behind. Imperial yellow, black and dawn pink; swift, '
         'purposeful.')

# ------------------------------------------------------------------ Dentistry (column 61)
B(key='HZ_TOOTHBRUSH_MAKER', name='Toothbrush Maker', kind='ORD', tech='TECH_HZ_DENTISTRY', adv='ADVISOR_GROWTH',
  eff=[('YieldChanges', yields(0, 2)), ('CommerceChanges', commerce(2)), ('iHealth', 1)],
  flav=[('GROWTH', 2), ('GOLD', 2)],
  summary='+2 production, +2 gold, +1 health',
  pedia="The first bristle toothbrush resembling the modern one was found in China: it was used under the Tang "
        "dynasty and made of hog bristles, and toothbrush handles carved from bone survive from the Song "
        "dynasty. Before it, and long beside it, people cleaned their teeth with chew sticks, twigs frayed at one "
        "end; the earliest were found in Sumer, from about 3500 BC, and in an Egyptian tomb of about 3000 BC. The "
        "Chinese monk Yijing described the Indian rule that every monk must chew a piece of tooth wood each "
        "morning to brush his teeth and scrape his tongue. In the Islamic world the chewing stick, the miswak, "
        "has been used since the seventh century, and its use before each of the five daily prayers is regarded "
        "as a pious act. In this workshop bristles are set into handles of bone and wood.",
  strategy="A workshop making toothbrushes: production, gold and better health.",
  icon='A bundle of bone-handled toothbrushes with dark bristles tied with string beside a pile of bristles. Bone '
       'white, dark brown and string.')

# ------------------------------------------------------------------ Notarial Registers (column 62)
B(key='HZ_NOTARIAL_ARCHIVE', name='Notarial Archive', kind='NW', tech='TECH_HZ_NOTARIAL_REGISTERS',
  adv='ADVISOR_ECONOMY',
  eff=[('CommerceChanges', commerce(10, 2, 2)), ('CommerceModifiers', commerce(20)), ('iTradeRouteModifier', 15),
       ('iHappiness', 1), ('SpecialistCounts', specialists([('SPECIALIST_LAWYER', 2)]))],
  gp=('UNIT_GREAT_STATESMAN', 9), props=[('CRIME', -10)], flav=[('GOLD', 6), ('CULTURE', 1)],
  summary='record office of the realm: gold 10 +20 percent, research 2, culture 2, +15 percent trade route yield, '
          '+1 happiness, 2 Lawyer slots, crime -10, Great Statesman 9',
  pedia="The civil-law notary drew up deeds that would stand as proof. Charlemagne ordered every bishop, abbot "
        "and count to employ a notary, and in the tenth century Naples kept its notaries in a college under a "
        "chief; apprentices often drew up the documents, though only the notary could complete them. When the towns of "
        "northern Italy freed themselves from imperial and episcopal rule in the late eleventh century, their "
        "consuls relied on lay notaries to draw up, archive and standardise public instruments under the town "
        "seal, and law schools such as the University of Bologna trained notaries in the law; the profession "
        "spread through trade to Languedoc and north to Bruges. A notary noted the particulars of every act, the "
        "parties, witnesses, date and subject, in his register, and kept a minute in his protocol from which an "
        "authentic copy could be issued; such protocols are the archives of the notaries.",
  strategy="The record office of the realm: fees for every sealed copy, richer trade, lawyers, order and Great "
           "Statesmen.",
  icon='Tall shelves of bound registers and rolled deeds with wax seals in a vaulted room. Leather brown, '
       'parchment and red wax.',
  splash='A vaulted archive hall in an Italian commune: tall wooden shelves packed with leather-bound registers '
         'and bundles of sealed deeds, a notary in a dark gown copying an act at a desk under a window while '
         'clients wait, the city\'s seal hanging on a cord. Leather brown, parchment cream and red wax; orderly, '
         'quiet.')


# ====================================================================================== WRITE
def main():
    X.write_all(sys.modules[__name__])
    X.report(sys.modules[__name__])


if __name__ == '__main__':
    sys.modules.setdefault('gen_fm', sys.modules[__name__])
    main()
