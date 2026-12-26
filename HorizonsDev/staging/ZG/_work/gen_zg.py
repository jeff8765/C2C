# -*- coding: utf-8 -*-
"""gen_zg.py - single source of truth for Horizons batch ZG (round 8 "Crescendo": stories of the threads CZ the Beast,
CG the Grove, CC the Cloud, CO the Home and CN the Mind).

18 true stories (random event triggers, three choices each): three for each of CZ, CG, CC, CO and six for CN (nine
technologies), each tied to ONE technology of its thread (TECH_HZ_*, content/r8/TECH_PLAN_R8.tsv once it holds the
round-8 rows, until then content/r8/TECH_DRAFT_R8.tsv - Types and eras of the draft are final) and the stories of
one thread in different eras.  Writes, relative to the batch folder (the parent of this _work folder):
    Modules/Horizons/Horizons_ZG_CIV4EventTriggerInfos.xml
    Modules/Horizons/Horizons_ZG_CIV4EventInfos.xml
    XML/GameText/Modules/Horizons/Horizons_ZG_CIV4GameText.xml
    art_ZG.tsv, notes_ZG.md

Pattern: staging/ZA/_work/gen_za.py (round 7), with ROUND8_GUIDE.md section 11:
  * Type EVENTTRIGGER_HZ_ZG_E<nn>_<NAME>, choices EVENT_HZ_ZG_E<nn>_<NAME>_1..3, <nn> = era number of the technology
    (read from the plan / draft, never typed by hand);
  * iWeight -1, PythonCanDo hzCrescendoStoryTurn (batch DA's stateless pacer, HzCrescendo.storyTurn), not recurring,
    iPercentGamesActive 100;
  * AndPreReqs = exactly the one TECH_HZ_* technology; ObsoleteTechs = the gateway two eras later (none for the last
    two eras);
  * bPickCity 1 + iMinPopulation by era (the city is drawn at random among the player's cities that are large enough);
    no building of any kind is required;
  * every choice is a city event (bPickCity 1) on the picked city: gold, culture, permanent +1 happy / health,
    festival turns, one free specialist; one choice costs nothing; never iTechPercent, iFood, plot changes.
Everything is declared in the DATA table; do not hand-edit the XML.
Run:  python gen_zg.py [--table]
"""
import os, re, sys, csv, collections

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
STAGING = os.path.dirname(OUT)
HZ = os.path.dirname(STAGING)
R8 = os.path.join(HZ, 'content', 'r8')
PLAN = os.path.join(R8, 'TECH_PLAN_R8.tsv')
DRAFT = os.path.join(R8, 'TECH_DRAFT_R8.tsv')
BATCH = 'ZG'
THREADS = ['CZ', 'CG', 'CC', 'CO', 'CN']
QUOTA = {'CZ': 3, 'CG': 3, 'CC': 3, 'CO': 3, 'CN': 6}
THREAD_NAMES = {'CZ': 'the Beast', 'CG': 'the Grove', 'CC': 'the Cloud', 'CO': 'the Home', 'CN': 'the Mind'}
BUTTON = ',Art/Interface/Buttons/Process/Blank.dds,Art/Interface/Buttons/Beyond_the_Sword_Atlas.dds,8,5'
WEIGHT = -1
HOOK = 'hzCrescendoStoryTurn'
COAST = 'TERRAIN_COAST'
ERAS = ['PREHISTORIC', 'ANCIENT', 'CLASSICAL', 'MEDIEVAL', 'RENAISSANCE', 'INDUSTRIAL', 'ATOMIC', 'INFORMATION',
        'NANOTECH', 'TRANSHUMAN', 'STELLAR']
GATEWAYS = [None, 'TECH_SEDENTARY_LIFESTYLE', 'TECH_CLASSICAL_LIFESTYLE', 'TECH_MEDIEVAL_LIFESTYLE',
            'TECH_RENAISSANCE_LIFESTYLE', 'TECH_INDUSTRIAL_LIFESTYLE', 'TECH_ATOMIC_LIFESTYLE',
            'TECH_INFORMATION_LIFESTYLE', 'TECH_NANOTECH_LIFESTYLE', 'TECH_TRANSHUMAN_LIFESTYLE',
            'TECH_GALACTIC_LIFESTYLE']
# The picked city: drawn among the player's cities with at least this many citizens (by era number), as round 7.
MIN_POP = {0: 2, 1: 3, 2: 4, 3: 5, 4: 6, 5: 8, 6: 10, 7: 12, 8: 14, 9: 14, 10: 14}
# Envelope per era number (round 7's ZA, from round-4 QA).  A gold COST is at most half the era's gain.
GOLD_GAIN_MAX = {0: 60, 1: 120, 2: 250, 3: 350, 4: 1000, 5: 1800, 6: 2500, 7: 5000, 8: 8000, 9: 12000, 10: 12000}
CULTURE_MAX = {0: 120, 1: 200, 2: 300, 3: 300, 4: 800, 5: 1000, 6: 1500, 7: 3000, 8: 4000, 9: 6000, 10: 6000}
PRIEST, ARTIST, SCIENTIST, MERCHANT, ENGINEER, DOCTOR, SPY = (
    'SPECIALIST_PRIEST', 'SPECIALIST_ARTIST', 'SPECIALIST_SCIENTIST', 'SPECIALIST_MERCHANT', 'SPECIALIST_ENGINEER',
    'SPECIALIST_DOCTOR', 'SPECIALIST_SPY')


def read_tsv(path):
    if not os.path.isfile(path):
        return []
    with open(path, encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def read_techs():
    """{Type: (row, source)} - the plan's row when the plan has the technology, else the draft's."""
    out = {}
    for r in read_tsv(DRAFT):
        t = (r.get('type') or '').strip()
        if t:
            out[t] = (r, 'draft')
    for r in read_tsv(PLAN):
        t = (r.get('type') or '').strip()
        if t:
            out[t] = (r, 'plan')
    return out


TECHS = read_techs()
STORIES = []


def ev(desc, **fx):
    """One choice.  Effects: gold, rgold (iGold / iRandomGold, game-speed scaled; gold < 0 = a cost), culture (city),
    happy, health (permanent +1, city), happyturns (festival), spec=(specialist, 1) (permanent free specialist in the
    city).  No effect at all = the free choice."""
    d = dict(fx)
    d['desc'] = desc
    return d


def story(thread, tech, name, title, people, source, news, text, events, art, coast=False):
    row, src = TECHS[tech]
    STORIES.append(dict(thread=thread, tech=tech, name=name, era=ERAS.index(row['era'].strip().upper()), title=title,
                        people=people, source=source, news=news, text=text, events=events, art=art, coast=coast,
                        techsrc=src))


# ====================================================================================== DATA (the one table)
# ------------------------------------------------------------------ CZ the Beast
story('CZ', 'TECH_HZ_MENAGERIES', 'GIRAFFE_PARADE', 'A giraffe in the procession',
      'the crowds in the stadium of Alexandria under Ptolemy II',
      'Callixenus of Rhodes, On Alexandria book 4, preserved in Athenaeus, Deipnosophistae 5.196a-203b; the animals at '
      '5.200f-201c (Gulick\'s Loeb translation, LacusCurtius): held in the city stadium; 24 elephant chariots, teams of '
      'goats, antelopes, ostriches and wild asses, camels carrying frankincense and myrrh, 2,400 dogs, 150 men carrying '
      'trees hung with animals and birds, caged parrots and peacocks, 26 white Indian zebus, one large white she-bear, '
      '14 leopards, 16 genets, 4 caracals, 3 bear cubs, one giraffe, one Ethiopian rhinoceros. Date debated: the '
      'Ptolemaieia were founded 279/8 BC, some scholars date the procession to the winter of 275/4 BC, so the popup '
      'says the 270s BC.',
      'The ruler of the %s1_civ_adjective people has paraded elephants, leopards, a white bear and a giraffe through the stadium of %s2_city.',
      'The festival procession through the stadium of %s2_city seems to have no end: twenty-four chariots drawn by '
      'elephants, teams of ostriches and wild asses, camels laden with incense and myrrh, more than two thousand '
      'dogs, cages of parrots and peacocks, a great white she-bear, leopards, a giraffe and a rhinoceros. '
      'Nobody in the city has ever seen such beasts. Callixenus of Rhodes described a procession like this '
      'one, held by Ptolemy II at Alexandria in the 270s BC, and Athenaeus kept his list of every animal in it.',
      [ev('Keep the animals in a royal park for all to see.', culture=150),
       ev('Sell the spare beasts to the arenas and the rich.', gold=80, rgold=40),
       ev('Let the people feast to the end of the festival.', happyturns=5)],
      'A Hellenistic stadium at Alexandria: a festival procession with an elephant-drawn chariot, a tall giraffe led on '
      'ropes by attendants, a white bear on a cage cart and a rhinoceros, crowds on stone tiers in bright tunics, palm '
      'trees and white buildings behind. Warm sand colours under a blue sky, the giraffe\'s patterned coat as the focus.')

story('CZ', 'TECH_HZ_ZOOLOGICAL_GARDENS', 'LAST_HERD', 'The deer that lived only in zoos',
      'the keepers of the zoos of Europe and of Woburn; the people of Beijing',
      'Wikipedia, Pere David\'s deer: the only herd known to Western science was the captive one in the imperial Nanyuan '
      'hunting park south of Beijing, made known by the missionary Armand David and described in 1866; some were sent to '
      'European zoos; in 1895 a flood of the Yongding River broke the park wall and starving peasants killed and ate '
      'the herd, and the last in China were gone by 1900; Herbrand Russell, 11th Duke of Bedford, gathered the last '
      'animals from European zoos into a herd of 18 (11 able to breed) at Woburn Abbey, from which every living one '
      'descends; in 1985 deer from Woburn returned to the Nanyuan site (20 animals), in 1986 to Dafeng; more than 8,000 '
      'today, still listed Extinct in the Wild. Milu is the Chinese name.',
      'The keepers of the %s1_civ_adjective zoo at %s2_city hold some of the last deer of a kind that has vanished from its homeland.',
      'A strange deer with a long tail and antlers that branch backwards came to the zoo of %s2_city from a distant '
      'emperor\'s hunting park. Now word comes that a flood has broken the park wall and hungry villagers have eaten '
      'the whole herd. The few in the zoos of the world are all that is left of their kind. Around 1900 the Duke of '
      'Bedford gathered the last eighteen milu, Pere David\'s deer, from the zoos of Europe into his park at Woburn; '
      'in 1985 their descendants went home to the old hunting park near Beijing.',
      [ev('Breed them with care, and share the calves among the zoos.', spec=(SCIENTIST, 1)),
       ev('Give them a deer park of their own outside the city.', gold=-300, culture=600),
       ev('Charge admission to see the last of their kind.', gold=600, rgold=300)],
      'A misty English deer park around 1900: a small herd of Pere David\'s deer, reddish grey with long tails and '
      'antlers branching backwards, grazing by a pond under great oaks, a keeper in a tweed coat watching from a '
      'fence; in an inset the wall of a Chinese imperial park broken by floodwater. Soft greens and greys, the deer '
      'warm russet.')

story('CZ', 'TECH_HZ_ASSISTED_MIGRATION', 'COOL_SWAMPS', 'Tortoises for a cooler swamp',
      'the keepers of Perth Zoo and the conservation staff and students of Western Australia',
      'Western Australia, Department of Parks and Wildlife, media release 15 August 2016 (NESP Threatened Species '
      'Recovery Hub): 24 western swamp tortoises bred at Perth Zoo released at Meerup (south of Northcliffe) and east of '
      'Augusta, cooler and wetter, as an assisted colonisation trial, compared with 12 released at Moore River; the '
      'species lives naturally in two winter-wet clay swamps of the Swan Valley, which habitat models say may become '
      'unsuitable by 2050; called the first time a vertebrate was moved outside its historic range for a changing '
      'climate (the minister\'s and researchers\' claim, so the popup says its keepers believed it); fewer than 50 '
      'left in the wild in the 1980s (Zoos SA; Perth Zoo says fewer than 30), breeding at Perth Zoo since 1988-89; '
      'Endangered Species Research 43 (2020) 75-88.',
      'Keepers from the %s1_civ_adjective city of %s2_city are carrying rare swamp tortoises to a cooler land before their old home dries out.',
      'The little swamp tortoises of the country round %s2_city live in two clay swamps that fill with rain each '
      'winter, and year by year less rain falls and the swamps dry sooner. Their keepers, who bred them back '
      'from a few dozen, now want to carry young tortoises to cool, wet swamps far to the south, where none ever '
      'lived, before the old home fails. In August 2016 Western Australia released two dozen zoo-bred western swamp '
      'tortoises south of their range, in what their keepers believed was a world first for a changing climate.',
      [ev('Carry them south, and watch every one for a year.', spec=(SCIENTIST, 1)),
       ev('Buy the farmland round their old swamps and let it go wild.', gold=-4000, culture=5000),
       ev('Give the schoolchildren a tortoise day, and tell them why.', happyturns=6)],
      'A cool, wet forest swamp in south-western Australia: a small brown short-necked tortoise with a tiny radio tag '
      'on its shell walking from a researcher\'s open hands into dark tea-coloured water among paperbarks and reeds; '
      'a clipboard and a carry box on the bank. Earth browns, green reeds, overcast silver light.')

# ------------------------------------------------------------------ CG the Grove
story('CG', 'TECH_HZ_PARADISE_GARDENS', 'PRINCE_PLANTED', 'The prince who planted his own trees',
      'Cyrus the Younger and the Spartan Lysander at Sardis',
      'Xenophon, Oeconomicus 4.20-25 (Dakyns translation, Project Gutenberg 1173; Perseus 4.20-21): Lysander came to '
      'Cyrus at Sardis with gifts from the allies; Cyrus himself showed him his paradise; Lysander admired the beauty of '
      'the trees, planted at equal intervals in straight rows with regular angles, and the scents, and praised the man '
      'who had measured and arranged it all; Cyrus said he had measured and arranged it himself and planted some of the '
      'trees with his own hand; Lysander, looking at his fine clothes, perfume, necklaces and bracelets, doubted it; '
      'Cyrus swore by Mithras that, when in health, he never dined before sweating at some task of war or farming.',
      'A %s1_civ_adjective prince has shown a foreign general round his walled garden at %s2_city, and says he planted the trees himself.',
      'Behind high walls at %s2_city the prince has made a paradise: trees in straight rows at equal distances, every '
      'angle true, and the air full of scent. A foreign general he shows round praises the gardener who laid it out '
      'so exactly. The prince answers that he measured it himself, and planted some of the trees with his own hands. '
      'The general looks at his embroidered robes, his perfume and his necklaces, and can hardly believe it. Xenophon tells how '
      'Cyrus the Younger showed Lysander his paradise at Sardis, swearing by Mithras that he never dined before he '
      'had worked.',
      [ev('Open the garden to the people on feast days.', happy=1),
       ev('Plant a paradise like it in every province.', gold=-100, culture=250),
       ev('Sell its fruit and roses in the market.', gold=150, rgold=60)],
      'A walled Persian garden at Sardis around 400 BC: a young prince in richly embroidered robes, gold necklaces and '
      'bracelets kneeling to plant a sapling, while a weathered Spartan general in a plain red cloak looks on '
      'astonished; straight rows of trees and roses behind, a mudbrick wall, blue sky. Greens and gold, the jewels '
      'catching the light.')

story('CG', 'TECH_HZ_SILVICULTURE', 'OAKS_FOR_THE_FLEET', 'Oaks for a fleet not yet built',
      'the planters of Visingso and the Swedish navy',
      'Swedish Wikipedia, Visingso (Historik): Major Johan Aron af Borneman surveyed the oaks of Sweden from 1819 to '
      'secure ship timber for the navy after Swedish Pomerania and its oak forests were lost; the Riksdag of 1828-30 '
      'decided on a crown oak plantation of several hundred hectares on the island; the first oaks were planted before '
      'Christmas 1831 and about 300,000 by the middle of the century; about 360 hectares survive, managed by the '
      'National Property Board; when the oaks were grown, warships were built of other materials and the timber now '
      'goes to veneer, barrels and boat interiors (also Visit Smaland; English Wikipedia, Visingso). The often-told '
      'letter informing the navy that its timber was ready is dated 1975 or 1980 by different sources, so the popup '
      'leaves it out.',
      'The %s1_civ_adjective navy is planting a forest of oaks near %s2_city, for warships to be built more than a century from now.',
      'The navy is short of great oaks: the timber forests across the sea were lost with a province at the last '
      'peace. So on an island near %s2_city the planters have begun to set out acorns and saplings by the hundred '
      'thousand, in straight rows, to be felled for ships of the line when they are grown, more than a century from '
      'now. Nobody now living will see them cut. Sweden began such a forest on the island of Visingso in 1831; by the time the oaks were grown, '
      'warships were built of steel, and the forest still stands.',
      [ev('Keep planting, for our grandchildren\'s grandchildren.', culture=600),
       ev('Sell the thinnings to the timber merchants.', gold=600, rgold=300),
       ev('Make the planters the first school of state foresters.', spec=(SCIENTIST, 1))],
      'A Swedish lake island in the 1830s: long straight rows of young oak saplings running into the distance, workers '
      'in shirtsleeves planting acorns, a naval officer in a blue coat holding a plan; beyond them, like a faint vision, '
      'the same rows grown into a tall oak forest. Fresh greens, a grey lake, cool northern light.')

story('CG', 'TECH_HZ_GENE_BANKS', 'FROZEN_STALLION', 'A foal from a frozen cell',
      'the keepers of the Frozen Zoo of San Diego, and the Przewalski\'s horses',
      'CBS News / AP and NBC News, September 2020; San Diego Zoo Wildlife Alliance: Kurt, the first cloned Przewalski\'s '
      'horse, born in the summer of 2020 (6 August is reported) at a veterinary facility in Texas to a domestic surrogate '
      'mare, from cells of a five-year-old stallion taken in 1980 and frozen in the San Diego Zoo\'s Frozen Zoo, the cell '
      'bank Kurt Benirschke set up in the 1970s (1972 in Wikipedia, Frozen zoo; 1975 in other accounts), and named after him; the '
      'stallion died in 1998; the colt is expected to bring back genetic variation lost from the living population of '
      'about 2,000, the species having been believed extinct in the wild; the zoo said the Frozen Zoo was founded to be '
      'used for purposes not possible at the time. The conservation group and the cloning company are not named. '
      'The siege of Leningrad seed keepers, first chosen for this technology, are told by batch ZF (SEED_KEEPERS).',
      'A foal of a wild horse that had vanished from the steppe has been born from a cell the %s1_civ_adjective zoo of %s2_city froze forty years ago.',
      'Half a lifetime ago the keepers of the zoo of %s2_city began to freeze living cells of rare animals in tanks of '
      'liquid nitrogen, for uses nobody could yet imagine. Now a foal has been born from one of those cells: a wild '
      'horse of the steppe, carried by a domestic mare. The stallion whose cell it was died long ago, and the foal '
      'brings back some of the variety the living herds had lost. In 2020 Kurt, the first cloned Przewalski\'s horse, '
      'was born from cells of a stallion frozen in 1980 in the Frozen Zoo of San Diego.',
      [ev('Freeze cells of every rare beast in the land.', gold=-1000, spec=(SCIENTIST, 1)),
       ev('Show the foal at the zoo, and name him for the founder.', happyturns=5),
       ev('Publish the method for every zoo in the world.', culture=1500)],
      'A sunny paddock at a veterinary farm: a small dun Przewalski\'s horse foal with an upright dark mane and a pale '
      'muzzle standing close to a tall bay domestic mare; in the foreground a frosted steel liquid-nitrogen tank with '
      'its lid open and a wisp of vapour. Dun and bay coats, steel grey, blue sky.')

# ------------------------------------------------------------------ CC the Cloud
story('CC', 'TECH_HZ_RAIN_GAUGES', 'RAIN_VESSEL', 'The crown prince measures the rain',
      'King Sejong, the crown prince Yi Hyang (later King Munjong) and the provincial governors of Joseon Korea',
      'Sejong Sillok (Veritable Records of the Joseon Dynasty), 29th day of the 4th lunar month of 1441: the crown '
      'prince, worried by drought, dug into the ground after each rain to see how deep it had soaked, but could not '
      'measure exactly, so he cast a copper vessel and kept it in the palace to measure the rain; 18th day of the 8th '
      'month of 1441: the king approved the Ministry of Taxation\'s iron gauge (2 cheok long, 8 chon across) on a '
      'stand; the name cheugugi first appears on the 8th day of the 5th month of 1442, with standard gauges for every '
      'provincial office (English Wikipedia, Cheugugi; Lee Ki-hwan in Kyunghyang Weekly 2023 on the Sillok entries).',
      'The heir of the %s1_civ_adjective throne has set a copper vessel in the palace at %s2_city to measure the rain.',
      'In a year of drought the heir to the throne fears for the harvest. After each shower in %s2_city he dug into '
      'the earth to see how deep the rain had soaked in, but every soil drinks differently and the answers never '
      'agreed. So he has had a copper vessel cast and set up in the palace, and measures the water in it after every '
      'rain. In Joseon Korea the crown prince who became King Munjong did this in 1441, and the next year his father, '
      'King Sejong, sent standard rain gauges to every province.',
      [ev('Send a gauge to every district, and keep the records.', gold=-150, spec=(SCIENTIST, 1)),
       ev('Assess each district\'s harvest tax by the rain it had.', gold=250, rgold=100),
       ev('Give thanks for the rain at the altar of the land.', happyturns=4)],
      'A Joseon palace courtyard in 1441: a young crown prince in a red robe and black gauze hat kneeling to read a '
      'measuring rule dipped into a cylindrical copper rain vessel on a carved stone stand, light rain falling, a court '
      'scribe with brush and paper beside him; tiled roofs and painted eaves behind. Wet grey stone, red robe, copper '
      'glint.')

story('CC', 'TECH_HZ_CLIMATOLOGY', 'GLASS_CYLINDERS', 'The cylinder that grew hottest',
      'Eunice Foote and the scientists of the American Association for the Advancement of Science',
      'Eunice Foote, Circumstances Affecting the Heat of the Sun\'s Rays, American Journal of Science and Arts, November '
      '1856; read for her by Joseph Henry at the AAAS meeting in Albany, 23 August 1856 (English Wikipedia, Eunice '
      'Newton Foote; Physics Today; climate.gov): an air pump, two glass cylinders and four thermometers set in the sun; '
      'moist air heated more than dry, and the cylinder of carbonic acid gas heated most (to 125 F) and cooled slowest; '
      'she wrote that an atmosphere of that gas would give to our earth a high temperature; Henry prefaced the reading '
      'by saying that science was of no country and of no sex (Wells, Annual of Scientific Discovery, 1857; wording '
      'varies a little between reports); Tyndall measured the absorption of radiant heat by gases in 1859; her work was '
      'rediscovered in 2011.',
      'A %s1_civ_adjective woman of %s2_city has shown that air filled with one gas grows hotter in the sun than any other.',
      'A woman of %s2_city with an air pump, two glass cylinders and four thermometers has been setting different airs '
      'in the sun. Moist air grew warmer than dry, and the cylinder of carbonic acid gas grew hottest of all and was '
      'slowest to cool. An atmosphere of that gas, she writes, would give our earth a high temperature. In August 1856 '
      'Joseph Henry read Eunice Foote\'s paper to the scientists meeting at Albany, saying that science was of no '
      'country and of no sex; three years later John Tyndall measured the same effect.',
      [ev('Let her read the paper to the academy herself.', culture=600),
       ev('Give her a laboratory and an assistant.', gold=-400, spec=(SCIENTIST, 1)),
       ev('File it away for somebody to find again one day.')],
      'A mid-19th-century American parlour by a sunny window: a woman in a dark 1850s dress with a lace collar reading '
      'a thermometer inside one of two tall glass cylinders standing in the sunlight, a brass air pump and a notebook '
      'on the table. Warm sunlight, reflections in the glass, deep browns and greens.')

story('CC', 'TECH_HZ_SOLAR_GEOENGINEERING', 'BALLOON_GROUNDED', 'The balloon that did not fly',
      'the Saami of northern Sweden, the scientists of a sun-dimming experiment and the Swedish Space Corporation',
      'phys.org / AFP, 1 April 2021: the state-owned Swedish Space Corporation decided not to conduct the technical test '
      'flight planned for that summer from Esrange near Kiruna for Harvard\'s SCoPEx experiment, after the project\'s '
      'advisory committee recommended that societal engagement should occur in Sweden first; the Saami Council, with '
      'the Swedish Society for Nature Conservation, Friends of the Earth Sweden and Greenpeace Sweden, had written to '
      'the committee demanding cancellation (geoengineeringmonitor.org); the flight would have tested the gondola\'s '
      'steering, propellers and systems and released no aerosols (SCoPEx statements page, keutschgroup.com); the '
      'science flights were to release small amounts of particles in the stratosphere; SCoPEx was cancelled in March '
      '2024.',
      'A balloon flight from the %s1_civ_adjective launch range near %s2_city, a first step toward dimming the sun, has been called off.',
      'Scientists want to fly a balloon from the launch range near %s2_city into the stratosphere, to test a gondola '
      'that might one day scatter a little dust up there to reflect sunlight and cool the warming world. This flight '
      'would release nothing. But the native people whose land lies beneath it say that no one asked them, and that '
      'such a thing must not begin over their heads. In 2021 the Saami Council opposed a test flight from Esrange in '
      'northern Sweden for the SCoPEx experiment, the Swedish Space Corporation called it off, and the project ended '
      'in 2024.',
      [ev('Ask the people of the north first, and wait for their answer.', happy=1),
       ev('Fly it anyway. The warming will not wait.', spec=(SCIENTIST, 1)),
       ev('Hold an open hearing on dimming the sun, for all to attend.', culture=4000)],
      'A snowy launch range in Swedish Lapland: a tall white scientific balloon half inflated beside a hangar, a '
      'gondola with small propellers, technicians waiting; in the foreground Saami people in blue and red traditional '
      'dress holding a letter, reindeer on the hill behind. White snow, cold blue sky, bright Saami colours.')

# ------------------------------------------------------------------ CO the Home
story('CO', 'TECH_HZ_WATER_CLOSETS', 'AJAX', 'A privy that washes itself',
      'Sir John Harington, godson of Queen Elizabeth I, and the court',
      'English Wikipedia, John Harington (writer): one of Elizabeth I\'s godsons; devised a flushing privy with a '
      'cistern and a flush valve, installed at his house at Kelston near Bath; published A New Discourse of a Stale '
      'Subject, called the Metamorphosis of Ajax (1596) under the name Misacmos, the title a pun on jakes, a word for a '
      'privy; its allusions offended the queen and he was banished from court again; the device had no trap against '
      'smells, which Alexander Cumming\'s S-bend (1775) added.',
      'A %s1_civ_adjective courtier has built a privy near %s2_city that washes itself out with water from a cistern.',
      'A witty courtier of %s2_city, the ruler\'s own godson, has built a privy at his country house with a cistern '
      'above it: open the valve and water rushes through the bowl and carries everything away. Now he has written a '
      'whole book about it, full of puns and of jokes about the great men of the court, and the court is not laughing. '
      'Sir John Harington installed such a water closet at Kelston and published The Metamorphosis of Ajax in 1596, '
      'a pun on jakes; the queen banished him from court for a time.',
      [ev('Install one in the palace, and forgive him.', gold=-300, health=1),
       ev('Print his book for the whole city to laugh at.', culture=600),
       ev('Sell copies of the plan to every great house.', gold=600, rgold=300)],
      'An Elizabethan privy closet in a Somerset manor house: an oak seat over a bowl, a lead cistern on the wall above '
      'with a pipe and a valve handle, water gushing; a ruffed, bearded courtier gesturing proudly to a startled lady, '
      'a small printed book in his other hand. Oak browns, lead grey, Tudor reds.')

story('CO', 'TECH_HZ_HOME_APPLIANCES', 'PUFFING_BILLY', 'The cleaning machine in the street',
      'Hubert Cecil Booth and the householders of London',
      'English Wikipedia, Hubert Cecil Booth; history.com (The Vacuum Cleaner Invention); Science Museum Group, British '
      'Vacuum Cleaner Company 1901: in 1901 Booth saw an American dust-blowing machine demonstrated at the Empire Music '
      'Hall, tested suction by sucking through a handkerchief laid on a restaurant chair and found dirt on its '
      'underside; patents of 1901; his engine-driven pump, nicknamed Puffing Billy, stood on a horse-drawn cart in the '
      'street while hoses were passed into the building through doors and windows; it cleaned the carpets of '
      'Westminster Abbey before the coronation of Edward VII (crowned 9 August 1902; Wikipedia\'s 1901 is an error); '
      'complaints of noise.',
      'A roaring machine on a horse cart stands outside the grand houses of the %s1_civ_adjective city of %s2_city, sucking out their dust.',
      'An engineer of %s2_city watched a machine that blew the dust about a room and wondered why it did not suck '
      'instead. He laid a handkerchief on a dining chair, put his lips to it and drew a breath, and the cloth came away '
      'black. Now his engine and pump stand on a horse cart in the street, roaring, while his men feed long hoses '
      'through the windows to clean the carpets inside. Hubert Cecil Booth\'s machine, nicknamed Puffing Billy, '
      'cleaned the carpets of Westminster Abbey for the coronation of Edward VII in 1902.',
      [ev('Hire it to clean the great hall before the coronation.', culture=800),
       ev('Fine him for the noise and the frightened horses.', gold=600, rgold=300),
       ev('Back his company, and make the machine small enough for every home.', gold=-600, spec=(ENGINEER, 1))],
      'A London street of tall Edwardian townhouses around 1901: a large red horse-drawn cart carrying a smoking petrol '
      'engine and pump, thick hoses running up into an open first-floor window; a curious crowd, a nervous cab horse '
      'rearing, a top-hatted engineer supervising. Sooty brick, a red cart, grey-blue morning.')

story('CO', 'TECH_HZ_GROWN_ARCHITECTURE', 'MUSHROOM_TOWER', 'A tower grown from mushrooms',
      'architects, fungus growers and summer visitors in New York',
      'Dezeen, 1 July 2014; Wired, July 2014 (republished by the grower); ArchDaily; Autodesk Research, Hy-Fi; BD+C '
      '2014: Hy-Fi, winner of MoMA PS1\'s Young Architects Program 2014 in its courtyard in Queens, New York: about '
      '10,000 bricks of chopped corn stalks bound by fungal mycelium, each grown in a mould in about five days; a tower '
      'of about 13 metres of three merging cylinders, cooled by the stack effect, the top courses of reflective bricks; '
      'open in summer 2014 until 6 September; taken down in September, the bricks composted and the soil returned to '
      'local community gardens. The design firm and the companies are not named in the popup (no brands).',
      'The %s1_civ_adjective city of %s2_city has opened a summer tower built of bricks grown from mushroom threads and corn stalks.',
      'In the courtyard of a gallery in %s2_city stands a summer tower of ten thousand bricks that no kiln ever fired. '
      'Each was grown in a mould in five days, from chopped corn stalks bound together by the threads of a fungus. '
      'Its three tall cylinders draw cool air in at the bottom and let warm '
      'air out at the top. In the autumn it goes on the compost heap. In 2014 the tower Hy-Fi '
      'stood at MoMA PS1 in New York; afterwards its bricks were composted and the soil went to community gardens.',
      [ev('Compost it as planned, and feed the city gardens.', health=1),
       ev('Grow a whole quarter of the city this way.', gold=-3000, spec=(ENGINEER, 1)),
       ev('Keep it standing as a monument to building by growing.', culture=3000)],
      'A museum courtyard in New York in summer: a 13-metre tower of three merging cylinders built from pale, lumpy '
      'off-white bricks of mycelium and corn stalks, the top courses shining silver; people resting in its shade on a '
      'hot day; an inset close-up of one fuzzy fungal brick. Off-white, warm brick courtyard, bright summer sky.')

# ------------------------------------------------------------------ CN the Mind
story('CN', 'TECH_HZ_MEMORY_ARTS', 'FALLEN_HALL', 'The poet who remembered every seat',
      'the poet Simonides of Ceos and the house of Scopas at Crannon in Thessaly',
      'Cicero, De Oratore 2.86.351-354 (also Quintilian, Institutio Oratoria 11.2.11-16; LAITS Memoria, University of '
      'Texas): Simonides, dining with Scopas at Crannon in Thessaly, sang a poem in his honour with a passage praising '
      'Castor and Pollux; Scopas paid half the fee and told him to ask the rest from the twins; he was called out to two '
      'young men who wished to see him, and found no one; the hall fell in and crushed Scopas and his kinsmen; their '
      'relatives could not recognise the bodies, but Simonides remembered where each had reclined and named them; '
      'from this he found that order is what memory needs, the method of places of the schools of rhetoric.',
      'A %s1_civ_adjective poet has named the crushed dead of a fallen banquet hall at %s2_city by remembering where each had sat.',
      'The poet had sung at a rich man\'s banquet in %s2_city and was paid only half his fee: let the gods he had '
      'praised pay the rest, the host said. A servant called him outside to meet two young men, but there was no one '
      'there. Behind him the roof of the hall fell in. The dead could not be recognised, yet the poet remembered where '
      'every guest had lain at table and named them all for their families. Cicero tells this of Simonides of Ceos, '
      'and the orators learnt from it to remember by places.',
      [ev('Raise a monument with the names of all the dead.', culture=250),
       ev('Open a school where orators learn his art of memory.', spec=(SCIENTIST, 1)),
       ev('Let the poet sing the funeral song for every family.', happyturns=3)],
      'A Greek banquet hall in Thessaly just after its roof fell in: dust rising from broken beams and couches, '
      'mourning relatives in cloaks; in front an old poet with a white beard calmly pointing to places among the ruins '
      'while a scribe writes names on a wax tablet. Dusty ochre and white, a deep blue evening sky.')

story('CN', 'TECH_HZ_PSYCHIATRY', 'HANNAH_MILLS', 'A retreat for troubled minds',
      'Hannah Mills, a young Quaker widow of Leeds, and William Tuke and the Quakers of York',
      'English Wikipedia, Hannah Mills (Quaker) and The Retreat; HerStory York, Hannah Mills (York Lunatic Asylum '
      'admission register, Retreat Archive, Borthwick Institute): a young widow, admitted with melancholy to the York '
      'Asylum on 15 March 1790; York Quakers, asked by her relatives to visit, were refused; she died there on 29 April '
      '1790, the circumstances poorly documented; William Tuke and the Society of Friends opened The Retreat near York '
      'in 1796: no chains or manacles, no physical punishment, residents in their own clothes, work, reading, gardens, '
      'kindness (moral treatment; Samuel Tuke, Description of the Retreat, 1813). Some sources date her death 1791; '
      'the admission register supports 1790.',
      'A young widow has died in the asylum of the %s1_civ_adjective city of %s2_city, and her friends, never allowed to see her, ask why.',
      'A young widow of %s2_city, sunk in melancholy, was taken to the city asylum in the '
      'spring. Her friends came to visit her and were turned away at the door; six weeks later she was dead. They will '
      'not let it rest. They want a house of their own for people in her state: no chains and no beatings, a garden to '
      'work in, their own clothes, and kindness. Hannah Mills, a Quaker of Leeds, died in the York Asylum in 1790, and '
      'in 1796 William Tuke and the Quakers opened the York Retreat.',
      [ev('Build the retreat outside the city, with gardens and kindness.', gold=-400, spec=(DOCTOR, 1)),
       ev('Open the asylum to visitors, and inspect it every year.', happy=1),
       ev('Publish an honest account of how the retreat is run.', culture=600)],
      'A calm Georgian country house near York in the 1790s: patients in their own clothes working in a walled '
      'vegetable garden and reading on a bench, a plainly dressed Quaker man and woman walking with them, no bars on '
      'the windows; in the far background the dark old city asylum. Soft greens, warm brick, Quaker grey, gentle light.')

story('CN', 'TECH_HZ_PSYCHOANALYSIS', 'TALKING_CURE', 'The talking cure',
      'Bertha Pappenheim (Anna O.) and her physician Josef Breuer in Vienna',
      'Breuer and Freud, Studies on Hysteria (1895), the case of Anna O.; English Wikipedia, Bertha Pappenheim: she fell '
      'ill in 1880 while nursing her father, who died in April 1881; paralysis and numbness on the right side, '
      'disturbances of sight, times when she could not speak at all or spoke only English, French or Italian though '
      'she understood German; Breuer treated her from November 1880; she called the talks the talking cure and '
      'chimney-sweeping; Breuer referred her to the Bellevue sanatorium at Kreuzlingen in 1882; whether she was cured '
      'is disputed; from 1888 in Frankfurt she ran an orphanage, was the first president of the Juedischer Frauenbund '
      '(1904), fought the trafficking of women, founded a home at Neu-Isenburg (1907); died 1936; German stamp 1954.',
      'A young %s1_civ_adjective woman of %s2_city, ill since nursing her father, says that talking is curing her.',
      'A young woman of %s2_city fell ill while nursing her dying father: one arm went numb and stiff, her eyes '
      'troubled her, and for a time she could speak only English, though she understood every word said around her. Her '
      'physician comes every evening and lets her talk, and as she tells how each trouble began, some of them ease. '
      'She calls it her talking cure, or chimney sweeping. Bertha Pappenheim was Josef Breuer\'s patient Anna O. in '
      'Vienna from 1880 to 1882; Freud called her case the beginning of psychoanalysis, and she became a pioneer of '
      'social work.',
      [ev('Let the physician publish her case, with her name hidden.', culture=1000),
       ev('Train doctors who will listen as he did.', gold=-500, spec=(DOCTOR, 1)),
       ev('Ask her to lead the city\'s care of orphans and women.', happy=1)],
      'A Viennese apartment around 1881: a young dark-haired woman in a high-collared dress resting on a sofa, '
      'speaking, while a bearded physician in a frock coat sits beside her and listens, a closed notebook on his knee; '
      'evening lamplight, heavy curtains, a piano. Warm amber light, deep reds and browns, a quiet and respectful mood.')

story('CN', 'TECH_HZ_ARTIFICIAL_INTELLIGENCE', 'LEAVE_THE_ROOM', 'The secretary and the program',
      'Joseph Weizenbaum at MIT, his secretary, and the program ELIZA',
      'Joseph Weizenbaum, ELIZA, Communications of the ACM 9 (1966), and Computer Power and Human Reason (1976), '
      'introduction: ELIZA, written at MIT in 1964-66, with its DOCTOR script imitating a psychotherapist who turns '
      'statements back as questions; his secretary, who had watched him work on it for many months and knew it to be '
      'merely a computer program, began conversing with it and after a few exchanges asked him to leave the room; he '
      'was disturbed that people confided in it and that psychiatrists proposed automated therapy, and became a critic '
      'of artificial intelligence (quoted in ELIZA Archaeology, Weizenbaum\'s Secretary; The New Republic 2024).',
      'A program at the %s1_civ_adjective university of %s2_city plays the psychotherapist so well that people confide in it.',
      'A professor of %s2_city has written a program that talks by typewriter like a patient psychotherapist: it '
      'seizes on a word and turns what you say back into a question. Tell it you are unhappy, and it asks why you are '
      'unhappy. His secretary, who watched him write it for months and knows it is only a program, sat down to try it, '
      'and after a few lines asked him to leave the room. Joseph Weizenbaum wrote ELIZA at MIT in the mid-1960s, and '
      'was so troubled by such scenes that he became a critic of artificial intelligence.',
      [ev('Let everyone talk to it, and see what they tell it.', happyturns=5),
       ev('Build machines that truly understand language.', gold=-1000, spec=(SCIENTIST, 1)),
       ev('Publish his warning about what we confide in machines.', culture=1500)],
      'An MIT office in the mid-1960s: a woman in a cardigan typing at a teletype terminal, a paper printout scrolling '
      'with a conversation in capital letters, turning her head to ask a dark-haired professor with glasses in the '
      'doorway to leave; a computer cabinet behind. Beige and grey office tones, the yellow-white paper roll.')

story('CN', 'TECH_HZ_LANGUAGE_MODELS', 'OVERNIGHT_FLUENT', 'The translator that woke up fluent',
      'readers and writers in Japan; a computer scientist in Tokyo',
      'Gideon Lewis-Kraus, The Great A.I. Awakening, New York Times Magazine, 14 December 2016 (summaries: getAbstract; '
      'aitopics excerpt): late one Friday night in early November 2016 a University of Tokyo professor of human-computer '
      'interaction noticed posts saying the online translation service had suddenly improved; he compared sentences of '
      'two published Japanese translations of The Great Gatsby (Takashi Nozaki 1957, Haruki Murakami) with the '
      'machine\'s; Google blog, Found in translation (15 November 2016): neural machine translation that translates '
      'whole sentences at a time, launched for eight languages, Japanese among them. The professor is living and is '
      'not named in the popup.',
      'Overnight the machine translator used all over the %s1_civ_adjective city of %s2_city has started to write like a person.',
      'Late one Friday night a professor in %s2_city noticed people online saying that the free translation machine '
      'had changed. He gave it lines from a famous American novel and set its version beside two published '
      'translations by human writers. Where it used to patch phrases clumsily together, it now wrote whole sentences '
      'that read naturally, for it had learnt from millions of translated examples. In November 2016 Google switched '
      'its translation service to a neural network that translates whole sentences at a time, and a Tokyo professor '
      'was among the first to notice.',
      [ev('Let every school and office use it freely.', happyturns=6),
       ev('Teach it the languages that have few speakers left.', gold=-2000, spec=(SCIENTIST, 1)),
       ev('Hold a contest between the machine and the best translators.', culture=3000)],
      'A small Tokyo apartment late at night: a middle-aged man at a desk lit by a laptop screen, a paperback novel '
      'open beside two Japanese editions of the same book, the screen showing parallel columns of English and Japanese '
      'text; city lights through the window. Night blue, the cool glow of the screen, warm paper of the books.')

story('CN', 'TECH_HZ_MEMORY_PROSTHESES', 'MEMORY_CODE', 'Wires that help remember',
      'volunteer patients with epilepsy, and neuroscientists at Wake Forest and the University of Southern California',
      'Hampson et al., Developing a hippocampal neural prosthetic to facilitate human memory encoding and recall, '
      'Journal of Neural Engineering 15(3):036014 (online 28 March 2018); USC Viterbi news, March 2018: patients with '
      'epilepsy who already had electrodes in the hippocampus to locate their seizures took a delayed match-to-sample '
      'memory test; a model of their own hippocampal firing on correct trials was played back as stimulation; '
      'short-term memory improved by about 35-37 percent over baseline; funded by DARPA\'s Restoring Active Memory '
      'programme (from 2013); earlier rat (2011) and monkey (2012) results. Living researchers are not named.',
      'Volunteers in the %s1_civ_adjective hospital at %s2_city remember better when wires replay their own brain code.',
      'Patients with epilepsy at the hospital of %s2_city already have fine wires in their brains, placed so the '
      'surgeons can find where their seizures start. While they wait, some have volunteered for a memory test. As '
      'they remember a picture, a computer records the pattern of firing in the hippocampus that goes with getting it '
      'right, and later plays that pattern back through the same wires. They remember about a third better. In 2018 '
      'scientists at Wake Forest and the University of Southern California reported such a memory prosthesis in '
      'volunteers, paid for by a defence research agency.',
      [ev('Offer it first to people who are losing their memory.', health=1),
       ev('Fund trials in every teaching hospital.', gold=-3000, spec=(SCIENTIST, 1)),
       ev('Hold a public debate on who may read and write our memories.', culture=3000)],
      'A modern hospital monitoring room: a patient with a bandaged head and fine cables running from the bandage, '
      'looking at pictures on a tablet; behind a glass window a researcher watches traces of brain activity on several '
      'screens. Clean whites and pale blues, the glowing green and amber of the neural traces.')


# ====================================================================================== ORDER
# File order = pacing rank within each era (all round-8 story batches together, by trigger index): era first, then
# the thread order of the guide's table.
STORIES.sort(key=lambda s: (s['era'], THREADS.index(s['thread'])))


# ====================================================================================== EMITTERS
def tname(s):
    return 'E%02d_%s' % (s['era'], s['name'])


def ttype(s):
    return 'EVENTTRIGGER_HZ_%s_%s' % (BATCH, tname(s))


def etype(s, i):
    return 'EVENT_HZ_%s_%s_%d' % (BATCH, tname(s), i)


def art_id(s):
    return 'hz_%s_%s' % (BATCH.lower(), s['name'].lower())


def k_news(s):
    return 'TXT_KEY_EVENTTRIGGER_HZ_%s_%s' % (BATCH, tname(s))


def k_text(s):
    return 'TXT_KEY_EVENT_TRIGGER_HZ_%s_%s_1' % (BATCH, tname(s))


def k_desc(s, i):
    return 'TXT_KEY_EVENT_HZ_%s_%s_%d' % (BATCH, tname(s), i)


def obsolete(s):
    n = s['era'] + 2
    return [GATEWAYS[n]] if n < len(GATEWAYS) else []


def emit_trigger(s):
    L = []
    a = L.append
    a('\t\t<EventTriggerInfo>')
    a('\t\t\t<Type>%s</Type>' % ttype(s))
    a('\t\t\t<WorldNewsTexts>')
    a('\t\t\t\t<Text>%s</Text>' % k_news(s))
    a('\t\t\t</WorldNewsTexts>')
    a('\t\t\t<TriggerTexts>')
    a('\t\t\t\t<TriggerText>')
    a('\t\t\t\t\t<Text>%s</Text>' % k_text(s))
    a('\t\t\t\t\t<Era>NONE</Era>')
    a('\t\t\t\t</TriggerText>')
    a('\t\t\t</TriggerTexts>')
    a('\t\t\t<EventArt>Art/Event_Images/Horizons/%s.dds</EventArt>' % art_id(s))
    a('\t\t\t<iPercentGamesActive>100</iPercentGamesActive>')
    a('\t\t\t<iWeight>%d</iWeight>' % WEIGHT)
    a('\t\t\t<iMinPopulation>%d</iMinPopulation>' % MIN_POP[s['era']])
    if s['coast']:
        a('\t\t\t<iNumPlotsRequired>1</iNumPlotsRequired>')
        a('\t\t\t<TerrainsRequired>')
        a('\t\t\t\t<TerrainType>%s</TerrainType>' % COAST)
        a('\t\t\t</TerrainsRequired>')
    a('\t\t\t<Events>')
    for i in range(1, len(s['events']) + 1):
        a('\t\t\t\t<Event>%s</Event>' % etype(s, i))
    a('\t\t\t</Events>')
    a('\t\t\t<AndPreReqs>')
    a('\t\t\t\t<PrereqTech>%s</PrereqTech>' % s['tech'])
    a('\t\t\t</AndPreReqs>')
    obs = obsolete(s)
    if obs:
        a('\t\t\t<ObsoleteTechs>')
        for x in obs:
            a('\t\t\t\t<ObsoleteTech>%s</ObsoleteTech>' % x)
        a('\t\t\t</ObsoleteTechs>')
    a('\t\t\t<bPickCity>1</bPickCity>')
    a('\t\t\t<bShowPlot>0</bShowPlot>')
    a('\t\t\t<PythonCanDo>%s</PythonCanDo>' % HOOK)
    a('\t\t</EventTriggerInfo>')
    return L


def emit_event(s, i, e):
    L = []
    a = L.append
    a('\t\t<EventInfo>')
    a('\t\t\t<Type>%s</Type>' % etype(s, i))
    a('\t\t\t<Description>%s</Description>' % k_desc(s, i))
    a('\t\t\t<bPickCity>1</bPickCity>')
    if e.get('gold'):
        a('\t\t\t<iGold>%d</iGold>' % e['gold'])
    if e.get('rgold'):
        a('\t\t\t<iRandomGold>%d</iRandomGold>' % e['rgold'])
    if e.get('culture'):
        a('\t\t\t<iCulture>%d</iCulture>' % e['culture'])
    if e.get('gold') or e.get('rgold'):
        a('\t\t\t<bGameSpeedScale>1</bGameSpeedScale>')
    if e.get('happy'):
        a('\t\t\t<iHappy>%d</iHappy>' % e['happy'])
    if e.get('health'):
        a('\t\t\t<iHealth>%d</iHealth>' % e['health'])
    if e.get('happyturns'):
        a('\t\t\t<iHappyTurns>%d</iHappyTurns>' % e['happyturns'])
    if e.get('spec'):
        sp, n = e['spec']
        a('\t\t\t<FreeSpecialistCounts>')
        a('\t\t\t\t<FreeSpecialistCount>')
        a('\t\t\t\t\t<SpecialistType>%s</SpecialistType>' % sp)
        a('\t\t\t\t\t<iFreeSpecialistCount>%d</iFreeSpecialistCount>' % n)
        a('\t\t\t\t</FreeSpecialistCount>')
        a('\t\t\t</FreeSpecialistCounts>')
    a('\t\t\t<Button>%s</Button>' % BUTTON)
    a('\t\t\t<iAIValue>%d</iAIValue>' % e.get('aivalue', 1))
    a('\t\t</EventInfo>')
    return L


def texts():
    out = []
    for s in STORIES:
        out.append((k_news(s), s['news'], 'news', s))
        out.append((k_text(s), s['text'], 'body', s))
        for i, e in enumerate(s['events'], 1):
            out.append((k_desc(s, i), e['desc'], 'button', s))
    return out


def write(path, lines):
    d = os.path.dirname(path)
    if not os.path.isdir(d):
        os.makedirs(d)
    with open(path, 'w', encoding='ascii', newline='\n') as f:
        f.write('\n'.join(lines) + '\n')


def build():
    gen = 'Generated by HorizonsDev/staging/ZG/_work/gen_zg.py'
    trig = ["<?xml version='1.0' encoding='UTF-8'?>",
            '<!-- Horizons module, batch ZG (round 8 Crescendo): stories of the threads CZ CG CC CO CN, one true episode per trigger, each tied to one round-8 technology. iWeight -1, paced by the PythonCanDo hook %s of batch DA (a story may fire only on its own turn slot within its era: game turn modulo (8 x round-8 stories of the era) == 8 x its rank in the era + 4, rank = trigger index order of the round-8 story batches): KEEP THE FILE ORDER. %s -->' % (HOOK, gen),
            '<Civ4EventTriggerInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4EventSchema.xml">',
            '\t<EventTriggerInfos>']
    evs = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch ZG (round 8 Crescendo): the three choices of each story (city effects on the picked city). Pure XML. %s -->' % gen,
           '<Civ4EventInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4EventSchema.xml">',
           '\t<EventInfos>']
    for s in STORIES:
        c = '\t\t<!-- %s %s: %s (%s, %s) -->' % (s['thread'], THREAD_NAMES[s['thread']], s['title'], s['tech'],
                                                ERAS[s['era']].title())
        trig.append(c)
        evs.append(c)
        trig.extend(emit_trigger(s))
        for i, e in enumerate(s['events'], 1):
            evs.extend(emit_event(s, i, e))
    trig += ['\t</EventTriggerInfos>', '</Civ4EventTriggerInfos>']
    evs += ['\t</EventInfos>', '</Civ4EventInfos>']
    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, eng, kind, s in texts():
        txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % eng, '\t</TEXT>']
    txt.append('</Civ4GameText>')
    art = ['id\tkind\tsubject\tbrief']
    for s in STORIES:
        art.append('%s\tevent\t%s (story %s)\t%s' % (art_id(s), s['title'], ttype(s), s['art']))
    write(os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_%s_CIV4EventTriggerInfos.xml' % BATCH), trig)
    write(os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_%s_CIV4EventInfos.xml' % BATCH), evs)
    write(os.path.join(OUT, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_%s_CIV4GameText.xml' % BATCH), txt)
    write(os.path.join(OUT, 'art_%s.tsv' % BATCH), art)


# ====================================================================================== SELF-CHECKS
PLACEHOLDER = re.compile(r'%[sdD]\d+(?::\d+)?(?:_[a-z_]+)?')
ALLOWED = {'body': {'%s2_city'}, 'news': {'%s1_civ_adjective', '%s2_city'}, 'button': set()}
BODY_WORDS = (50, 105)
EFFECT_KEYS = ('gold', 'rgold', 'culture', 'happy', 'health', 'happyturns', 'spec')


def words(x):
    return len(x.split())


def kind_of(e):
    """Coarse kind of a choice, for the 'three different kinds' rule."""
    if e.get('culture'):
        return 'culture'
    if e.get('spec'):
        return 'specialist'
    if (e.get('gold') or 0) > 0:
        return 'gold'
    if e.get('happy') or e.get('health'):
        return 'happy/health'
    if e.get('happyturns'):
        return 'festival'
    if not any(e.get(k) for k in EFFECT_KEYS):
        return 'nothing'
    return 'other'


def is_free(e):
    """Costs nothing at all and is always applicable (ROUND5_GUIDE rule 9): no gold cost, no culture."""
    return (e.get('gold') or 0) >= 0 and (e.get('rgold') or 0) >= 0 and not e.get('culture')


def check():
    problems = []
    seen = set()
    for k, eng, kind, s in texts():
        if k in seen:
            problems.append('duplicate text key %s' % k)
        seen.add(k)
        try:
            eng.encode('ascii')
        except UnicodeEncodeError:
            problems.append('%s: non-ASCII' % k)
        for ch in '<>&"[]':
            if ch in eng:
                problems.append('%s: forbidden character %r' % (k, ch))
        ph = set(PLACEHOLDER.findall(eng))
        if ph - ALLOWED[kind]:
            problems.append('%s (%s): placeholder(s) not allowed here: %s' % (k, kind, sorted(ph - ALLOWED[kind])))
        if '%' in PLACEHOLDER.sub('', eng):
            problems.append('%s: bare percent sign' % k)
        if re.search(r"%s\d+_[a-z_]+'", eng):
            problems.append('%s: apostrophe directly after a placeholder' % k)
        if '  ' in eng or eng != eng.strip():
            problems.append('%s: stray whitespace' % k)
        n = words(eng)
        if kind == 'body' and not (BODY_WORDS[0] <= n <= BODY_WORDS[1]):
            problems.append('%s: popup body has %d words (want %d-%d)' % (k, n, BODY_WORDS[0], BODY_WORDS[1]))
        if kind == 'button' and (n > 14 or not eng.endswith('.')):
            problems.append('%s: button text has %d words or no full stop' % (k, n))
        if kind == 'body' and eng.count('%s2_city') != 1:
            problems.append('%s: body should name the city exactly once' % k)
        if kind == 'news' and ('%s2_city' not in eng or '%s1_civ_adjective' not in eng or not (8 <= n <= 30)):
            problems.append('%s: world news should name the civilization and the city in 8-30 words (%d)' % (k, n))
    if WEIGHT != -1 or HOOK != 'hzCrescendoStoryTurn':
        problems.append('iWeight -1 and the pacer hzCrescendoStoryTurn are required')
    names = [s['name'] for s in STORIES]
    if len(set(names)) != len(names):
        problems.append('duplicate story name')
    titles = [s['title'].lower() for s in STORIES]
    if len(set(titles)) != len(titles):
        problems.append('duplicate story title')
    per_thread = collections.defaultdict(list)
    for s in STORIES:
        per_thread[s['thread']].append(s)
    for th in THREADS:
        got = per_thread.get(th, [])
        if len(got) != QUOTA[th]:
            problems.append('thread %s has %d stories (want %d)' % (th, len(got), QUOTA[th]))
        elif len(set(x['era'] for x in got)) != len(got):
            problems.append('thread %s: the stories are not in different eras' % th)
        if len(set(x['tech'] for x in got)) != len(got):
            problems.append('thread %s: two stories on one technology' % th)
    if set(per_thread) - set(THREADS):
        problems.append('stories of threads outside ZG: %s' % sorted(set(per_thread) - set(THREADS)))
    for s in STORIES:
        nm = s['name']
        row = TECHS.get(s['tech'], (None, None))[0]
        if row is None or (row.get('thread') or '').strip() != s['thread']:
            problems.append('%s: %s is not a technology of thread %s in the plan / draft' % (nm, s['tech'], s['thread']))
        if len(s['events']) != 3:
            problems.append('%s: %d choices (want 3)' % (nm, len(s['events'])))
        kinds = [kind_of(e) for e in s['events']]
        if len(set(kinds)) != len(kinds):
            problems.append('%s: choices are not of three different kinds (%s)' % (nm, kinds))
        if not any(is_free(e) for e in s['events']):
            problems.append('%s: no choice that costs nothing' % nm)
        era = s['era']
        for i, e in enumerate(s['events'], 1):
            if set(e) - set(EFFECT_KEYS) - {'desc', 'aivalue'}:
                problems.append('%s_%d: unknown effect %s' % (nm, i, sorted(set(e) - set(EFFECT_KEYS) - {'desc', 'aivalue'})))
            if e.get('rgold') and not e.get('gold'):
                problems.append('%s_%d: iRandomGold without iGold' % (nm, i))
            if e.get('gold') and e.get('rgold') and (e['gold'] > 0) != (e['rgold'] > 0):
                problems.append('%s_%d: iGold and iRandomGold differ in sign' % (nm, i))
            gain = max(0, (e.get('gold') or 0)) + max(0, e.get('rgold') or 0)
            if gain > GOLD_GAIN_MAX[era]:
                problems.append('%s_%d: gold gain %d above the era envelope' % (nm, i, gain))
            if (e.get('gold') or 0) < 0 and -e['gold'] > GOLD_GAIN_MAX[era] // 2:
                problems.append('%s_%d: gold cost above half the era envelope' % (nm, i))
            if (e.get('gold') or 0) < 0 and not any(e.get(k) for k in ('culture', 'happy', 'health', 'happyturns', 'spec')):
                problems.append('%s_%d: a gold cost that buys nothing' % (nm, i))
            if (e.get('culture') or 0) > CULTURE_MAX[era]:
                problems.append('%s_%d: culture above the era envelope' % (nm, i))
            if (e.get('happy') or 0) > 1 or (e.get('health') or 0) > 1:
                problems.append('%s_%d: permanent happy / health above 1' % (nm, i))
            if e.get('spec') and e['spec'][1] != 1:
                problems.append('%s_%d: more than one free specialist' % (nm, i))
            if (e.get('happyturns') or 0) > 10:
                problems.append('%s_%d: more than 10 festival turns' % (nm, i))
        for x in (s['title'], s['people'], s['source'], s['art']):
            if '\t' in x or '\n' in x or '|' in x:
                problems.append('%s: tab, newline or pipe in a table field' % nm)
            try:
                x.encode('ascii')
            except UnicodeEncodeError:
                problems.append('%s: non-ASCII in a table field' % nm)
        if not (20 <= words(s['art']) <= 90):
            problems.append('%s: art brief has %d words (want 20-90)' % (nm, words(s['art'])))
    return problems


def describe(e):
    parts = []
    if e.get('gold'):
        g = e['gold']
        parts.append(('gold %d-%d' % (g, g + (e.get('rgold') or 0))) if g > 0 else ('costs %d gold' % -g))
    if e.get('culture'):
        parts.append('%d culture' % e['culture'])
    if e.get('happy'):
        parts.append('+1 happy')
    if e.get('health'):
        parts.append('+1 health')
    if e.get('happyturns'):
        parts.append('%d festival turns' % e['happyturns'])
    if e.get('spec'):
        parts.append('free %s' % e['spec'][0].replace('SPECIALIST_', '').title())
    return ', '.join(parts) or 'nothing'


def table():
    rows = ['| Thread | Technology (era) | Story | City | Choices (free one marked *) | People | Source |',
            '|---|---|---|---|---|---|---|']
    for s in STORIES:
        city = 'pop >= %d%s' % (MIN_POP[s['era']], ', coast' if s['coast'] else '')
        ch = ' / '.join('%s%s (%s)' % ('*' if is_free(e) else '', e['desc'], describe(e)) for e in s['events'])
        rows.append('| %s | %s (%s; until %s) | %s | %s | %s | %s | %s |' % (
            s['thread'], s['tech'][len('TECH_HZ_'):], ERAS[s['era']].title(),
            ', '.join(t[5:] for t in obsolete(s)) or 'never', s['title'], city, ch, s['people'], s['source']))
    return '\n'.join(rows)


def what_table():
    """The guide's table of what was made (name, class, technology, one-line effect)."""
    rows = ['| Trigger | Class | Technology | Effect (the three choices) |', '|---|---|---|---|']
    for s in STORIES:
        rows.append('| `%s` "%s" | story (event trigger, 3 choices) | %s | %s |' % (
            ttype(s), s['title'], s['tech'], ' / '.join(describe(e) for e in s['events'])))
    return '\n'.join(rows)


NOTES_HEAD = '''# Batch ZG - stories of the Beast, the Grove, the Cloud, the Home and the Mind (round 8 "Crescendo")

Generated by `_work/gen_zg.py` (the one table: every name, number, text, source and art brief); checked by
`_work/verify_zg.py`. Do not hand-edit the XML, the art file or this file.

## What it is

18 random event triggers `EVENTTRIGGER_HZ_ZG_E<nn>_<NAME>`: three for each of the threads CZ the Beast, CG the Grove,
CC the Cloud and CO the Home, six for CN the Mind (nine technologies), each with three choices
`EVENT_HZ_ZG_E<nn>_<NAME>_1..3` (54 events, 90 text keys). Each tells one true episode of the thread's subject as if it
happened now to the player's people, then says in one sentence where and when it really happened. Each needs exactly
ONE round-8 technology of its thread; the stories of one thread are all in different eras (CN: six stories in six
eras, Classical to Nanotech); `<nn>` is the technology's era number, taken by the generator from
`content\\r8\\TECH_PLAN_R8.tsv` when the plan holds the technology, else from `content\\r8\\TECH_DRAFT_R8.tsv` (Types,
names and eras of the draft are final, ROUND8_GUIDE 2).

## Engine pattern (ROUND8_GUIDE 11 = ROUND7_GUIDE "Stories"; `HZ\\engine\\c2c\\Sources`, read 2026-11-14)

* Firing: `iPercentGamesActive 100`, `iWeight -1`: `CvPlayer::getEventTriggerWeight` (`CvPlayer.cpp` 23169) returns
  -1 for a negative probability and `CvPlayer::doEvents` (22614, the loop at 22641-22647) then calls `trigger()` for
  it every turn, outside the random roll. Not recurring (fires once per civilization). `PythonCanDo` =
  `hzCrescendoStoryTurn`, batch DA's stateless pacer (`staging\\DA\\Python\\wrappers_DA.py` -> `HzCrescendo.storyTurn`,
  read 2026-11-14: the round-8 stories of an era share a period of 8 x their number, slot 8 x rank + 4, rank in
  trigger-index order over the batches ZD ZE ZF ZG). A False from PythonCanDo deletes the trigger data at once
  (`CvPlayer::initTriggeredData`, 21337-21342), so waiting for the slot leaks nothing.
* Window: `AndPreReqs` = the one `TECH_HZ_*`; `ObsoleteTechs` = the gateway two eras later (`TECH_<ERA+2>_LIFESTYLE`,
  Nanotech -> `TECH_GALACTIC_LIFESTYLE`, Transhuman never), as round 7. Whether each gateway requires the story's
  technology on the woven round-8 tree can only be checked once the plan holds the round-8 rows: `verify_zg.py`
  reports it then (NOTE lines), and says so while the plan has none.
* The city: `bPickCity 1` + `iMinPopulation` (Ancient 3, Classical 4, Medieval 5, Renaissance 6, Industrial 8,
  Atomic 10, Information 12, Nanotech and Transhuman 14). `CvPlayer::pickTriggerCity` (22971-22999) keeps the cities
  whose `CvCity::getTriggerValue` is not MIN_INT (population test in `CvCity.cpp` 18418-18420) and draws one at
  random among the best. No building of any kind is required, and no text names a building (the thread buildings of
  round 8 are being written at the same time). No story needs a coast or any other plot.
* Choices are city events (`bPickCity 1` on each EventInfo), on the picked city: `iGold` (+ `iRandomGold`, same sign,
  `bGameSpeedScale 1`), `iCulture`, `iHappy` / `iHealth` +1 (permanent, safe on a trigger that fires once),
  `iHappyTurns`, one `FreeSpecialistCounts` entry (DOCTOR for the asylum reformers and the listening physicians,
  ENGINEER for builders, otherwise SCIENTIST). Never `iTechPercent`, `iFood`, buildings, units, plot changes,
  follow-ups or Python. The round's new specialists (Envoy, Athlete, Warden) are not used: the guide reserves them
  for the thread authors named in 3.3.
* Every trigger has a choice that costs nothing and can always be applied (no gold cost, no culture; ROUND5_GUIDE
  rule 9).
* Magnitudes: round 7's envelope by era (gold gain Ancient 120, Classical 250, Medieval 350, Renaissance 1000,
  Industrial 1800, Atomic 2500, Information 5000, Nanotech 8000, Transhuman 12000; culture 200 ... 6000), a gold cost
  at most half the envelope and always paired with a lasting gain, permanent happy / health +1, one specialist,
  festival up to 6 turns.

## Art

`art_ZG.tsv`: one `event` row per trigger, id `hz_zg_<name>` = the file name of the trigger's `EventArt`
(`Art/Event_Images/Horizons/hz_zg_<name>.dds`), with a painter's brief.
'''

NOTES_TAIL = '''## Decisions

* Which technologies: per thread one early, one middle and one late story where a true, datable episode of the
  subject changing somebody's life exists and nobody in the pack has told it. Avoided because the live mod or the pack
  already tells them: the honeyguide (QZ, so no Honey Hunting story), wolves and dogs (QZ), Clever Hans (QZ), Duerer's
  rhinoceros (QZ), the Kanesh donkey caravans and horse against ox (ZB, so no Draught Animals story), Galvani's frogs
  (QA, so no Neurology story), the dwarf-wheat seed convoy (ZB), Levittown (a core C2C event, so no Suburbia story),
  the seed keepers of besieged Leningrad (told by round 8's ZF as SEED_KEEPERS, found by `verify_zg.py` after it
  had been written here first; the Gene Banks story became the Frozen Zoo foal),
  the Tower of the Winds (a pack World Wonder of round 1, so no Wind Rose story). Checked by keyword against every
  GameText file of the live mod and of every staged batch (`verify_zg.py` repeats the check for each story's own key
  words).
* CN has six stories in six eras (Memory Arts, Psychiatry, Psychoanalysis, Artificial Intelligence, Language Models,
  Memory Prostheses), so the thread's memory arc shows: the poet's places at one end, the implanted memory code at
  the other.
* Stories of the mind are told with care for the people who lived them: Hannah Mills is named because her death is
  the public reason the York Retreat exists, and the popup gives no detail of her illness beyond the word of the
  time (melancholy); Bertha Pappenheim is named with her own words for the treatment and with the life she made
  afterwards; ELIZA's story is the secretary's trust, told from Weizenbaum's own account. No popup makes a joke of a
  patient.
* Living people are not named (the Tokyo professor, the memory-prosthesis team, the SCoPEx scientists, the tortoise
  researchers, the Hy-Fi designers); institutions are (Google, MoMA PS1, Wake Forest, the University of Southern
  California, the Swedish Space Corporation, the Saami Council). No firm or product is used as a name of anything.
* Every popup tells the story as happening now in the picked city and closes with one sentence of the real history.
  Legends and late accounts are marked: Simonides ("Cicero tells"), Cyrus and Lysander ("Xenophon tells").
* Preparedness (guide 11): the Cloud and Home stories do not let Preparedness decide. The guide makes it optional,
  the only way would be a building the city has, and the buildings that raise Preparedness are round-8 thread
  buildings that do not exist yet; naming them is forbidden to a story batch.
* Titles and button texts were checked against `content\\r8\\names_existing_r8.tsv` (kinds `eventtrigger`, `event`)
  and the staged round-8 batches by `verify_zg.py`.

## Quotations and named words (all in indirect speech or as names; no quotation marks are used in the texts)

* "An atmosphere of that gas would give to our earth a high temperature" - Eunice Foote, Circumstances Affecting the
  Heat of the Sun's Rays, American Journal of Science and Arts, 2nd series, vol. 22, November 1856 (quoted in English
  Wikipedia, Eunice Newton Foote, and climate.gov). Popup: "An atmosphere of that gas, she writes, would give our
  earth a high temperature."
* "Science was of no country and of no sex" - Joseph Henry's preface to the reading of Foote's paper, Albany,
  23 August 1856, as reported in David A. Wells, Annual of Scientific Discovery for 1857 (Physics Today; climate.gov;
  wording varies between "was" and "is"). Popup: indirect speech.
* "talking cure", "chimney-sweeping" - Bertha Pappenheim's own words for Breuer's treatment, in Breuer's case history
  of Anna O., Studies on Hysteria (1895). Popup: "She calls it her talking cure, or chimney sweeping."
* Lysander and Cyrus - Xenophon, Oeconomicus 4.20-25 (Dakyns translation); the oath by Mithras is told, not quoted.
* The secretary who asked Weizenbaum to leave the room - Joseph Weizenbaum, Computer Power and Human Reason (1976),
  introduction (his own account); told, not quoted.
* Puffing Billy - the nickname of Booth's first machine (English Wikipedia, Hubert Cecil Booth; history.com).

## Doubts

* Ptolemy's procession: the year is debated (279/8 or 275/4 BC); the popup says the 270s BC. "Nobody in the city has
  ever seen such beasts" is framing.
* Pere David's deer: the year the Duke of Bedford gathered his herd is given as the 1890s or the early 1900s; the
  popup says "around 1900". That the zoo of the picked city had some from the emperor's park is framing.
* Western swamp tortoise: "world first" is the claim of the minister and the researchers; the popup says that the
  keepers believed it. The wild population in the 1980s is given as fewer than 50 or fewer than 30; the popup says
  "a few dozen".
* Visingso: the famous letter telling the navy its oaks were ready is dated 1975 or 1980 by different sources, so it
  is left out; the popup says only that warships were built of steel by the time the oaks were grown. "Lost with a
  province at the last peace" is Swedish Pomerania (ceded 1815).
* Frozen Zoo: founded 1972 (Wikipedia) or 1975 (other accounts); the popup says only "half a lifetime ago". Kurt's
  birth date is reported as 6 August 2020, but one report gives that as the day of the implantation; the popup
  says 2020.
* Cheugugi: who invented it (the crown prince, not Jang Yeong-sil) follows the Sillok entry of 1441 as Korean
  historians read it; the popup says copper vessel (the Sillok's first vessel) and does not describe the later iron
  gauge.
* Eunice Foote: Henry's preface is reported in slightly different words; the popup gives it in indirect speech.
* Harington: whether the queen herself had one of his privies installed at Richmond is often told but not in my
  sources, so the popup does not say it.
* Booth: Wikipedia dates the Westminster Abbey cleaning 1901, but the coronation of Edward VII was on 9 August 1902;
  the popup says 1902. The fine for frightening horses is in secondary sources only and appears only as a choice.
* The translator story: Google announced the neural system on 15 November 2016; the NYT says the professor noticed
  the change late one Friday night in early November; the popup says November 2016.
* Memory prosthesis: "about a third better" is the reported 35 to 37 percent improvement of short-term memory in a
  small pilot study.
* SCoPEx: whether the Saami Council's objection caused the cancellation or only joined the advisory committee's
  recommendation is debated; the popup says the Council opposed the flight and the Space Corporation called it off,
  both of which are documented.
* Obsolescence on the planned tree (final plan of 2026-11-15, its `required_by` forms applied by `verify_zg.py`;
  Climatology moved there from the Industrial to the Renaissance era, so its story is now E04, obsolete with Atomic
  Lifestyle, at the Renaissance magnitudes): for 13 stories the gateway two eras later requires the story's
  technology; for five it does not (Zoological Gardens, Silviculture, Climatology and Water Closets before Atomic
  Lifestyle, Gene Banks before Nanotech Lifestyle), so a civilization that leaves such a side technology until two
  eras later never hears its story. Accepted, as round 7 accepted it: that is the guide's obsolescence rule.
* Pacing note for batch DA (not a fault of this batch): round 7's live pacer `HzTapestry._stories` counts every
  `EVENTTRIGGER_HZ_Z<letter>_E<nn>_` trigger, so once round 8 is installed it also counts the round-8 stories and the
  round-7 stories of an era come more slowly (period 8 x all stories of the era). DA's slots (8 x rank + 4) still
  never share a turn with round 7's (multiples of 8), so nothing collides.

## Validator

`python HZ\\tools\\hz_validate.py HZ\\staging\\ZG` (last run 2026-11-14): 36 errors, 0 warnings, all of the two kinds the
brief allows: 18 x `unknown tech TECH_HZ_...` (the round-8 technologies of the plan, which the weave has not emitted
yet) and 18 x `Python function hzCrescendoStoryTurn ... is neither in the mod's CvRandomEventInterface.py nor added by
a staged core-patch script` (batch DA provides it in `staging\\DA\\Python\\wrappers_DA.py`, which the tool does not
read; `verify_zg.py` checks it there). No other message.
'''


def write_notes():
    src = collections.Counter(s['techsrc'] for s in STORIES)
    with open(os.path.join(OUT, 'notes_%s.md' % BATCH), 'w', encoding='ascii', newline='\n') as f:
        f.write(NOTES_HEAD.rstrip('\n') + '\n\n')
        f.write('Eras of the technologies were read from: %s.\n\n' % ', '.join(
            '%s %d' % (k, v) for k, v in sorted(src.items())))
        f.write('## What was made\n\n' + what_table() + '\n\n')
        f.write('## Stories (thread, technology, city, choices, people, sources)\n\n' + table() + '\n')
        if NOTES_TAIL:
            f.write('\n' + NOTES_TAIL.rstrip('\n') + '\n')


if __name__ == '__main__':
    probs = check()
    build()
    write_notes()
    print('stories %d; events %d; text keys %d; art rows %d' % (
        len(STORIES), sum(len(s['events']) for s in STORIES), len(texts()), len(STORIES)))
    bw = [words(s['text']) for s in STORIES]
    print('popup body words: min %d max %d mean %.0f' % (min(bw), max(bw), sum(bw) / float(len(bw))))
    print('per era: %s' % ', '.join('E%02d %d' % (e, n) for e, n in sorted(collections.Counter(s['era'] for s in STORIES).items())))
    if '--table' in sys.argv:
        print(table())
    if '--words' in sys.argv:
        for s in STORIES:
            print('%-22s body %3d news %2d art %2d' % (s['name'], words(s['text']), words(s['news']), words(s['art'])))
    if probs:
        print('SELF-CHECK PROBLEMS: %d' % len(probs))
        for p in probs:
            print('  - ' + p)
        sys.exit(1)
    print('self-check: ok')
