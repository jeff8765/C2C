# -*- coding: utf-8 -*-
"""gen_zb.py - single source of truth for Horizons batch ZB (round 7 "Tapestry": stories of the threads TS the Song,
TJ the Scales, TP the Purse, TA the Arch, TF the Furrow, TG the Forge).

Eighteen true episodes (three per thread, early / middle / late), each the moment one new technology of the thread
changed somebody's life, told as happening now to the player's people.  Writes, relative to the batch folder (the
parent of this _work folder):
    Modules/Horizons/Horizons_ZB_CIV4EventTriggerInfos.xml
    Modules/Horizons/Horizons_ZB_CIV4EventInfos.xml
    XML/GameText/Modules/Horizons/Horizons_ZB_CIV4GameText.xml
    art_ZB.tsv
Derived from staging/AV/_work/gen_av.py (round 6).  Trigger shape (ROUND7_GUIDE "Stories"):
EVENTTRIGGER_HZ_ZB_E<nn>_<NAME>, nn = era number of the one required TECH_HZ_* technology; iWeight -1 +
PythonCanDo hzTapestryStoryTurn (batch TX's stateless pacer reads nn from the Type); not recurring;
ObsoleteTechs = the gateway technology two eras later (none for eras 9-10); bPickCity 1 + iMinPopulation (a city of
some size, no building of any round-7 batch).  Every choice is a city event (bPickCity 1 on the EventInfo).
Everything is declared in the DATA table; do not hand-edit the XML.
Run:  python gen_zb.py
"""
import os, re, sys, collections

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
B, b = 'ZB', 'zb'
BUTTON = ',Art/Interface/Buttons/Process/Blank.dds,Art/Interface/Buttons/Beyond_the_Sword_Atlas.dds,8,5'
WEIGHT = -1
HOOK = 'hzTapestryStoryTurn'
ERA_NAMES = ['Prehistoric', 'Ancient', 'Classical', 'Medieval', 'Renaissance', 'Industrial', 'Atomic', 'Information',
             'Nanotech', 'Transhuman', 'Stellar']
# gateway technology of each era (tools/hz_r7.py GATEWAYS); a story of era n is obsolete with GATEWAYS[n + 2]
GATEWAYS = [None, 'TECH_SEDENTARY_LIFESTYLE', 'TECH_CLASSICAL_LIFESTYLE', 'TECH_MEDIEVAL_LIFESTYLE',
            'TECH_RENAISSANCE_LIFESTYLE', 'TECH_INDUSTRIAL_LIFESTYLE', 'TECH_ATOMIC_LIFESTYLE',
            'TECH_INFORMATION_LIFESTYLE', 'TECH_NANOTECH_LIFESTYLE', 'TECH_TRANSHUMAN_LIFESTYLE',
            'TECH_GALACTIC_LIFESTYLE']
# the picked city must have at least this many citizens (CvCity::isEventTriggerPossible 18415-18419)
MIN_POP = {1: 2, 2: 3, 3: 4, 4: 5, 5: 6, 6: 8, 7: 10, 8: 12, 9: 12, 10: 12}
# envelope per era, as rounds 4-6 (gen_qa / gen_av): gold gain; a gold COST is at most half of it; culture
GOLD_GAIN_MAX = {1: 120, 2: 250, 3: 350, 4: 1000, 5: 1800, 6: 2500, 7: 5000}
CULTURE_MAX = {1: 200, 2: 300, 3: 300, 4: 800, 5: 1000, 6: 1500, 7: 3000}
FOOD, PROD = 'YIELD_FOOD', 'YIELD_PRODUCTION'
ARTIST, SCIENTIST, MERCHANT, ENGINEER, LAWYER, CELEBRITY = (
    'SPECIALIST_ARTIST', 'SPECIALIST_SCIENTIST', 'SPECIALIST_MERCHANT', 'SPECIALIST_ENGINEER', 'SPECIALIST_LAWYER',
    'SPECIALIST_CELEBRITY')

STORIES = []


def ev(desc, **fx):
    """One choice.  Effects: gold, rgold (iGold / iRandomGold, game-speed scaled; gold < 0 = a cost), culture (city),
    happy, health (permanent +1, city), happyturns, spec=(specialist, 1) (permanent free specialist in the city),
    plot=(yield, 1) (permanent PlotExtraYields on the trigger plot = the city's own tile: the trigger has no plot
    condition, CvPlayer::initTriggeredData 21118-21121).  No effect at all = the free choice."""
    d = dict(fx)
    d['desc'] = desc
    return d


def story(thread, tech, era, name, title, news, text, events, source, people=''):
    STORIES.append(dict(thread=thread, tech=tech, era=era, name=name, title=title, news=news, text=text,
                        events=events, source=source, people=people))


# ====================================================================================== DATA (the one table)
# ------------------------------------------------------------------ TS the Song
story('TS', 'TECH_HZ_POLYPHONY', 3, 'NEW_ART', 'The New Art and the Old Chant',
      'The %s1_civ_adjective singers of %s2_city are quarrelling with their elders over the new music of many voices.',
      'The choir of %s2_city has learned the new art: two, three and four voices at once, quick short notes, melodies '
      'broken into hiccups and tossed from singer to singer. The young love it. The elders have sent a stern letter: '
      'the old chant is drowned, and the voices rock to and fro, intoxicating the ear instead of soothing it. In the '
      '1320s Pope John XXII sent just such a decree, Docta sanctorum patrum, against the Ars Nova; he still allowed '
      'plain harmonies sung above the chant.',
      [ev('Let the new art ring out at every feast.', culture=250),
       ev('Sing the old chant, with plain harmonies above it.', happy=1),
       ev('Make the best young singer master of the choir.', spec=(ARTIST, 1))],
      'Bull Docta sanctorum patrum of John XXII (Avignon, usually dated 1324-25; copies give other years): condemns '
      'hockets, discant and short note values that obscure the chant, the voices that "intoxicate rather than soothe '
      'the ear"; allows consonances above the chant (translation at toddtarantino.com/hum/johnxxii.html; '
      'public.wsu.edu/~delahoyd/medieval/ars.nova.html; Klaper 2010 on the dating).')

story('TS', 'TECH_HZ_SOUND_RECORDING', 5, 'VOICE_IN_THE_MACHINE', 'The Voice in the Machine',
      'Learned men of %s2_city call the %s1_civ_adjective talking machine a ventriloquist\'s trick.',
      'An inventor has shown the scholars of %s2_city a machine with a mouthpiece, a needle and a cylinder wrapped in '
      'tinfoil. He turned the handle and spoke a nursery rhyme into it; then he turned it again, and the machine said '
      'the rhyme back in his own voice. One learned doctor rose in a fury, declared it a ventriloquist\'s trick and '
      'would not be convinced. Thomas Edison recited Mary had a little lamb to his first phonograph in 1877; in Paris '
      'in 1878 the physician Jean Bouillaud called the machine ventriloquism at the Academy of Sciences.',
      [ev('Show the machine at the fairs, a coin a listen.', gold=900, rgold=600),
       ev('Record the voices of the oldest citizens before they fall silent.', culture=800),
       ev('Let the doubting doctor put his own ear to it.')],
      'Edison tinfoil phonograph, December 1877, "Mary had a little lamb" (Edison\'s own account); Paris Academy of '
      'Sciences 1878: Theodose du Moncel presented the phonograph, Jean Bouillaud accused the demonstrator of '
      'ventriloquism (Louis Figuier, Les Merveilles de la science, Phonographe, fr.wikisource; Nature 1878 reports of '
      'the Academy sittings, phonozoic.net primtexts n0113 / n0114).')

story('TS', 'TECH_HZ_ROCK_AND_ROLL', 6, 'CORONATION_BALL', 'The Ball That Never Finished',
      'Twice as many %s1_civ_adjective fans as the arena could hold have stormed a dance in %s2_city.',
      'A radio disc jockey of %s2_city announced a dance for the new music his listeners cannot get enough of: rhythm '
      'and blues with a heavy beat, played loud. Tickets were printed by the thousand, and forged by the thousand '
      'more. On the night a crowd twice the size of the arena pushed at the doors, and the fire marshals stopped the '
      'show after the first song. On 21 March 1952 the Moondog Coronation Ball of Alan Freed in Cleveland ended this '
      'way. It is remembered as the first rock and roll concert.',
      [ev('Book a bigger hall and sell the tickets again.', gold=1200, rgold=800),
       ev('Let the disc jockey apologise on air and play all night.', happyturns=6),
       ev('Make the disc jockey the star of the city.', spec=(CELEBRITY, 1))],
      'Moondog Coronation Ball, Cleveland Arena, 21 March 1952, organised by disc jockey Alan Freed (died 1965); about '
      '20,000 at an arena of about 10,000 (counterfeits and an overprint), stopped by the fire authorities after the '
      'first song of the opening act Paul Williams (Wikipedia, Moondog Coronation Ball, citing the Plain Dealer of 22 '
      'March 1952; Encyclopedia of Cleveland History; Ohio Magazine).')

# ------------------------------------------------------------------ TJ the Scales
story('TJ', 'TECH_HZ_CITIZENSHIP', 2, 'CITIZENS_ALL', 'Citizens All, Taxpayers All',
      'Every free %s1_civ_adjective inhabitant of %s2_city has been made a citizen by decree.',
      'A decree has been read out in the market of %s2_city: every free man and woman of the realm is now a citizen, '
      'with the rights of the old citizen families. The crowds cheered. The tax collectors smiled too, for only '
      'citizens owe the tax on inheritances and on the freeing of slaves, and now there are a great many more '
      'citizens. In AD 212 the emperor Caracalla made nearly all free inhabitants of the Roman Empire citizens; the '
      'historian Cassius Dio, no friend of his, said the real purpose was more revenue.',
      [ev('Welcome the new citizens into the assemblies.', happy=1),
       ev('Collect the inheritance tax from every new citizen.', gold=150, rgold=100),
       ev('Train advocates to explain the law to the new citizens.', spec=(LAWYER, 1))],
      'Constitutio Antoniniana, AD 212; Cassius Dio, Roman History 78.9 (Caracalla nominally honoured them, really '
      'wanted more revenue, since non-citizens did not pay most of the taxes: the 5 percent vicesima hereditatium and '
      'the manumission tax); Dio is hostile to Caracalla and modern historians add other motives (World History '
      'Encyclopedia, Caracalla; Wikipedia, Constitutio Antoniniana).')

story('TJ', 'TECH_HZ_LAW_OF_NATIONS', 4, 'BOOK_CHEST', 'The Jurist in the Book Chest',
      'A famous jurist who escaped prison in a chest of books has found refuge in the %s1_civ_adjective city of %s2_city.',
      'A famous jurist has arrived at %s2_city, a fugitive. His enemies had locked him in a river fortress for life, '
      'but let him borrow books, and the books came and went in a large chest. His wife noticed that the guards had '
      'stopped looking inside. One morning the chest went out with him in it, his maid walking beside it. Now he asks '
      'for shelter and means to write a book on the laws of war and peace between nations. Hugo Grotius escaped from '
      'Loevestein in 1621 and published De jure belli ac pacis in 1625.',
      [ev('Grant him a pension and a quiet study.', gold=-400, spec=(LAWYER, 1)),
       ev('Ask him to advise our envoys.', culture=600),
       ev('Give him a bed for the night, and no more.')],
      'Escape of Hugo Grotius from Loevestein castle in a book chest, 22 March 1621, planned by his wife Maria van '
      'Reigersberch, with the maid Elselina (Elsje) van Houwening; De jure belli ac pacis, Paris 1625 (Wikipedia, '
      'Maria van Reigersberch and Elselina van Houwening; Canon van Nederland, Hugo de Groot; Leiden University web '
      'presentation "Loevestein castle: the prisoner").')

story('TJ', 'TECH_HZ_SPACE_LAW', 7, 'LITTERING_FINE', 'A Fine for Littering',
      'Pieces of a fallen space station have landed round %s2_city, and the %s1_civ_adjective town council has issued a fine.',
      'A space station has come down from orbit and broken up over the country round %s2_city. Charred tanks and '
      'panels lie scattered across the farms and the scrub; by good fortune nobody is hurt. The council has looked up '
      'its bylaws and sent the space agency a fine for littering. Under the space treaties a launching state is liable '
      'for the damage its spacecraft do on the ground. When Skylab fell on Esperance in Western Australia in July 1979, '
      'the shire fined NASA 400 dollars for littering; American radio listeners paid it in 2009.',
      [ev('Put the pieces on show in the town museum.', culture=2000),
       ev('Send the fine, and frame the receipt.', gold=1500, rgold=1000),
       ev('Waive the fine: the sky belongs to no one.')],
      'Skylab re-entry over Western Australia, 11-12 July 1979; Shire of Esperance littering fine of 400 dollars, paid '
      'in 2009 after a US radio host collected it from listeners; debris shown in the Esperance Museum '
      '(esperance.wa.gov.au; visitwanderland.com.au Esperance Museum; spacedaily.com). Liability: Outer Space Treaty '
      '1967 art. VII and the Liability Convention 1972 (no claim was made for Skylab).')

# ------------------------------------------------------------------ TP the Purse
story('TP', 'TECH_HZ_CARAVAN_TRADE', 1, 'LETTERS_FROM_KANESH', 'Letters from Kanesh',
      'The donkey caravan of the %s1_civ_adjective merchants of %s2_city is home with silver and letters.',
      'The donkey caravan is back in %s2_city from the trading colony far over the mountains, loaded with silver for '
      'the tin and woollen cloth it carried out. With it come letters on clay tablets in clay envelopes. The merchants '
      'write home for more cloth, quickly; the women who weave it write back that they cannot send it all, the '
      'household needs its share, and where is their silver? About 1900 BC the merchants of Assur traded at Kanesh in '
      'Anatolia; the letters of Lamassi to her husband Pushu-ken are among the thousands found there.',
      [ev('Pay the weavers their share of the silver first.', happy=1),
       ev('Load the next caravan with every bale we have.', gold=80, rgold=40),
       ev('Keep the letters safe in an archive.', culture=120)],
      'Old Assyrian trade, about 1950-1750 BC: donkey caravans from Assur to Kanesh (Kultepe) with tin and textiles; '
      'over 20,000 tablets; Lamassi, wife of the merchant Pushu-ken, wrote that she could not send all the textiles '
      'he asked for (Archaeology Magazine, Assyrian Women of Letters, Nov-Dec 2023; K. R. Veenhof, Some social effects '
      'of Old Assyrian trade, Iraq 39, 1977; C. Michel, Women of Assur and Kanesh, 2020).',
      'Old Assyrian merchants and the women of Assur')

story('TP', 'TECH_HZ_CENTRAL_BANKING', 4, 'PAPER_FOR_COPPER', 'Paper for Copper',
      'A bank in the %s1_civ_adjective city of %s2_city is paying out paper notes instead of copper.',
      'The merchants of %s2_city pay their debts in copper plates; the largest coin weighs as much as a small child, '
      'and big payments go through the streets by cart. A banker now offers notes of paper instead, each a promise to '
      'pay the copper on demand. Trade has never been easier. But the bank prints more notes than it holds copper, '
      'and the wise are counting. In 1661 Johan Palmstruch\'s Stockholms Banco issued the first banknotes in Europe; it '
      'failed, and in 1668 the Estates founded their own bank, today the Riksbank.',
      [ev('Trust the notes and let trade run.', gold=500, rgold=300),
       ev('Put the bank under the Estates, with strict limits.', spec=(MERCHANT, 1)),
       ev('Keep paying in copper.')],
      'Swedish copper plate money (the 10-daler plate about 19.7 kg); Stockholms Banco credit notes 1661, the first '
      'banknotes in Europe; overissue, liquidation from 1664, Palmstruch convicted 1668; Riksens Standers Bank founded '
      '1668 by the Estates, now Sveriges Riksbank (riksbank.se historical timeline 1661 and 1668; Hans Hogman, '
      'Monetary system of Sweden; Bank of England Museum blog).')

story('TP', 'TECH_HZ_DISTRIBUTED_LEDGERS', 7, 'TWO_PIZZAS', 'Two Pizzas',
      'A %s1_civ_adjective programmer in %s2_city has paid ten thousand ledger coins for two pizzas.',
      'For days a programmer in %s2_city has been offering ten thousand coins of the new shared ledger, money that '
      'lives in no bank but only in the copies of one record kept by thousands of computers, to anyone who will bring '
      'him two pizzas. At last another user took the deal, had two pizzas delivered to his door, and took the coins. '
      'Everyone agrees the pizzas were good. On 22 May 2010 a programmer in Florida paid 10,000 bitcoins for two '
      'pizzas, the first known purchase of goods with the currency.',
      [ev('Declare the day a feast, with pizza.', happyturns=6),
       ev('Hold on to the coins, whatever happens.', gold=2500, rgold=2500),
       ev('Teach the ledger in the city schools.', culture=1500)],
      'Bitcoin Pizza Day: offer posted on the Bitcointalk forum on 18 May 2010, two pizzas delivered on 22 May 2010 '
      'for 10,000 BTC (about 41 dollars then); first documented purchase of physical goods with bitcoin (Bitcoin Wiki, '
      'Bitcoin pizza day; CoinDesk; Guinness World Records "first commercial Bitcoin transaction"). Both parties are '
      'living: neither is named.')

# ------------------------------------------------------------------ TA the Arch
story('TA', 'TECH_HZ_QANATS', 2, 'FIVE_GENERATIONS', 'Water for Five Generations',
      '%s1_civ_adjective well-diggers offer to bring hidden water under the ground to the plain of %s2_city.',
      'Well-diggers from the hills have come to %s2_city with an offer. They will sink a line of shafts from the foot '
      'of the mountains and join them with a gently sloping tunnel, so that groundwater runs out by itself onto the '
      'dry plain, out of reach of the sun. Their price: the harvest of the new fields for five generations. Polybius '
      'wrote that while the Persians ruled Asia, whoever brought water to land that had none received its yield for '
      'five generations, and so people dug long underground channels: the qanats.',
      [ev('Grant them the harvest for five generations.', plot=(FOOD, 1)),
       ev('Pay them in silver and keep the fields.', gold=-100, health=1),
       ev('Thank them, and drink from the old wells.')],
      'Polybius, Histories 10.28 (the Persian grant of five generations of usufruct to those who brought water to '
      'unirrigated land in the Taurus foothills by underground channels); World History Encyclopedia, Qanat; '
      'K. Farrokh, The aqueducts of Iran.')

story('TA', 'TECH_HZ_ELEVATORS', 5, 'CUT_THE_ROPE', 'Cut the Rope',
      'A %s1_civ_adjective mechanic in %s2_city has had the rope of his own lift cut, with himself on it.',
      'At the great exhibition in %s2_city a mechanic has built an open platform between two tall rails and had '
      'himself hoisted high above the crowd. Then, as everyone watched, his assistant cut the only rope. The platform '
      'dropped a few inches and stopped: a spring had flung iron catches into the teeth along the rails. The mechanic '
      'turned to the crowd and told them that all was safe. Elisha Otis gave this show in New York in 1854; his safety '
      'brake made people willing to ride lifts, and lifts made tall buildings worth building.',
      [ev('Fit safe lifts in the new office blocks.', gold=-600, spec=(ENGINEER, 1)),
       ev('Sell rides to the crowd.', gold=800, rgold=400),
       ev('Take the stairs, thank you.')],
      'Elisha Graves Otis, demonstration of the safety elevator at the Crystal Palace (Exhibition of the Industry of '
      'All Nations), New York, 1854; the wagon-spring safety catch engaging ratchets on the guide rails; "All safe, '
      'gentlemen, all safe" is the traditional wording, not quoted here (Britannica, Elisha Otis; Invention and '
      'Technology, The oldest Otis; Elevator World on the legend).')

story('TA', 'TECH_HZ_EARTHQUAKE_ENGINEERING', 6, 'AFTER_SCHOOL_HOURS', 'After School Hours',
      'An earthquake has struck %s1_civ_adjective %s2_city in the evening, and its schools lie in ruins.',
      'The earthquake struck %s2_city just before six in the evening. Houses cracked, chimneys fell, and people were '
      'killed by falling masonry; but the worst damage was to the schools. Dozens fell or were left unsafe, walls of '
      'unreinforced brick lying across empty classrooms. Had it come a few hours earlier, the children would have been '
      'inside. The council has a law ready: every new school built to resist the shaking, and checked by the state. '
      'The Long Beach earthquake of 10 March 1933 brought California the Field Act a month later.',
      [ev('Pass the law and rebuild every school to it.', gold=-1000, happy=1),
       ev('Pass the law, and train inspectors to enforce it.', spec=(ENGINEER, 1)),
       ev('Rebuild quickly, as before, and save the money.', gold=1000, rgold=500)],
      'Long Beach earthquake, 10 March 1933, 5:54 pm, about 120 dead; some 70 schools destroyed and 120 damaged in '
      'the Long Beach area; Field Act effective 10 April 1933, for new school construction (California Geological '
      'Survey, The 1933 Long Beach Earthquake; Wikipedia, 1933 Long Beach earthquake; Seismic Safety Commission '
      'report 09-02 on the Field Act).')

# ------------------------------------------------------------------ TF the Furrow
story('TF', 'TECH_HZ_HORSE_COLLAR', 3, 'HORSE_OR_OX', 'Horse or Ox',
      'The %s1_civ_adjective farmers of %s2_city are arguing over whether to plough with horses or with oxen.',
      'Since the smiths of %s2_city began making padded collars and iron shoes, a horse can pull the heavy plough as '
      'well as an ox, and faster. The young farmers want horses. The old steward shakes his head: the horse costs '
      'more, for he must have oats every night, and when he is old and worn out there is nothing left but his skin; '
      'but the old ox, with ten pennyworth of grass, is fit for the larder. So wrote Walter of Henley in his book of '
      'husbandry in thirteenth-century England.',
      [ev('Buy horses, collars and oats.', gold=-150, plot=(PROD, 1)),
       ev('Keep the oxen, as the steward says.'),
       ev('Hold a ploughing match to settle it.', happyturns=4)],
      'Walter of Henley, Husbandry (England, mid or late 13th century), Lamond translation 1890: "the horse costs more '
      'than the ox ... when the horse is old and worn out there is nothing but his skin ... when the ox is old with '
      'ten pennyworth of grass he shall be fit for the larder" (quoted in R. E. Prothero / Curtler, A Short History of '
      'English Agriculture, Project Gutenberg 16594; archive.org walterofhenleysh00henluoft).')

story('TF', 'TECH_HZ_MINERAL_FERTILIZERS', 5, 'GUANO_ISLANDS', 'Dung from the Rainless Islands',
      'A %s1_civ_adjective ship has brought a cargo of seabird dung to %s2_city, and the farmers are queueing for it.',
      'A ship has docked at %s2_city with a strange cargo: the dung of seabirds, dug from rainless islands off a far '
      'coast, where it lies many feet deep because no rain ever washes it away. It stinks, and the dockers curse it, '
      'but the farmers who tried a few sacks on their turnips have grown crops such as nobody has seen, and now '
      'everyone wants it. The price is climbing. In the early 1840s the first cargoes of Peruvian guano reached Britain; for '
      'a generation the Chincha Islands of Peru fed the fields of Europe.',
      [ev('Buy guano for every farm, whatever the price.', gold=-600, plot=(FOOD, 1)),
       ev('Sell the cargo on to the neighbours.', gold=900, rgold=500),
       ev('Stick to our own good manure.')],
      'Guano trade from 1840 (first contract with the Liverpool firm of William Myers; first full cargoes left Callao in 1841, the date of the first arrival is not settled), '
      'chiefly from the Chincha Islands; British farmers used it above all on turnips and root crops; Peru\'s guano '
      'age about 1840-1880 (Wikipedia, Guano; Lloyd\'s Register Foundation, Guano: the perilous cargo; Humboldt had '
      'studied it at Callao in 1802).')

story('TF', 'TECH_HZ_GREEN_REVOLUTION', 6, 'SEED_CONVOY', 'The Seed Convoy',
      'A convoy of new %s1_civ_adjective dwarf wheat seed has reached %s2_city at last, after border guards, riots and war.',
      'The farmers of %s2_city have waited all season for the new dwarf wheat: short, stiff stalks that do not fall '
      'over under a heavy ear, bred to resist rust. Thirty-five trucks of seed set out; police held them, border '
      'guards stopped them, a riot closed the road to the port, and when the ship arrived, war had broken out. The '
      'seed went into the ground anyway, sometimes within sight of the guns. In 1965 Norman Borlaug\'s Mexican wheat '
      'reached India and Pakistan this way, and their harvests soon soared.',
      [ev('Plant every field with the new wheat.', plot=(FOOD, 1)),
       ev('Sow test plots first, and train the farmers.', spec=(SCIENTIST, 1)),
       ev('Sell the spare seed to the neighbours.', gold=1500, rgold=800)],
      'Norman Borlaug (1914-2009), 1965 shipment of semi-dwarf wheat seed from CIMMYT, Mexico: a convoy of 35 trucks '
      'held by Mexican police, blocked at the US border, then by the Watts riots in Los Angeles; the India-Pakistan '
      'war of 1965; planting within sight of artillery flashes; Pakistan self-sufficient in wheat by 1968 (American '
      'Phytopathological Society, Norman E. Borlaug award page; The Week, Norman Borlaug; HumanProgress).')

# ------------------------------------------------------------------ TG the Forge
story('TG', 'TECH_HZ_GLAZING', 1, 'SECRET_GLAZE', 'The Secret Glaze',
      'A %s1_civ_adjective potter of %s2_city has written down his glaze recipe in a script no one else can read.',
      'The potters of %s2_city make the finest glaze in the land, and every rival wants the secret. The master potter '
      'has at last agreed to write the recipe down for his apprentices, on a little clay tablet. But he has written it '
      'in a deliberately obscure way, the signs chosen to mislead a stranger, so that only one who already knows the '
      'craft can follow it. A small tablet in the British Museum, from Mesopotamia and more than three thousand years '
      'old, hides a recipe for pottery glaze in just this way: one of the oldest known pieces of secret writing.',
      [ev('Keep the secret in the workshop, and the trade with it.', gold=60, rgold=40),
       ev('Have the scribes copy it out plainly for the archive.', culture=150),
       ev('Teach the glaze to every apprentice in the city.', spec=(ARTIST, 1))],
      'Cuneiform glaze-recipe tablet said to be from Tell Umar (Seleucia on the Tigris), British Museum; dated by '
      'the reign of Gulkishar in Gadd and Campbell Thompson, A Middle-Babylonian chemical text, Iraq 3 (1936), about '
      '1500 BC by G. Strasser: a recipe for a (green copper) pottery glaze, written so as to camouflage the craft '
      'secret - often cited as the oldest known encrypted text (Nextgov, The hidden history of encryption, 2016; '
      'D. Kahn, The Codebreakers, 1967; meshandcloth.substack.com, The oldest recorded glaze recipe).')

story('TG', 'TECH_HZ_VULCANIZATION', 5, 'TRICYCLE_TYRES', 'Air in the Tyres',
      'A %s1_civ_adjective animal doctor of %s2_city has put tubes of air round his son\'s tricycle wheels.',
      'A vet of %s2_city was tired of hearing his small son rattle over the cobbles on solid tyres. In his yard he '
      'made a tube of sheet rubber, pumped it full of air and fitted it round a wooden disc. Rolled across the yard '
      'beside an iron tricycle wheel, the air wheel ran on long after the other had stopped. Within two years a racing '
      'cyclist on air tyres won every race at the college sports. John Boyd Dunlop made his tyre in Belfast in 1887, not '
      'knowing that Robert Thomson had patented the idea decades before.',
      [ev('Patent the tyre and sell it to every cyclist.', gold=900, rgold=500),
       ev('Hold a cycle race on the new tyres.', happyturns=5),
       ev('Set up a tyre works by the railway.', gold=-500, plot=(PROD, 1))],
      'John Boyd Dunlop (1840-1921), veterinary surgeon in Belfast: pneumatic tyre (an inflated tube of sheet rubber) '
      'for his son\'s tricycle, October 1887, tested by rolling it on a wooden disc across the yard against a metal '
      'tricycle wheel; patent 1888; Willie Hume won all four '
      'cycling events at the Queen\'s College Sports, Belfast, 18 May 1889; R. W. Thomson\'s earlier patent (1845-47) '
      'later voided Dunlop\'s (Wikipedia, John Boyd Dunlop; Dictionary of Ulster Biography; onlinebicyclemuseum.co.uk).')

story('TG', 'TECH_HZ_RARE_EARTH_PROCESSING', 7, 'LEAKING_PIPELINE', 'The Leaking Pipeline',
      'The waste pipeline of the %s1_civ_adjective rare earth works near %s2_city has burst again in the desert.',
      'The separation works near %s2_city turn a dull ore into the pure elements that every strong magnet, screen and '
      'catalyst now needs. Its salty waste water runs through a long pipe to evaporation ponds on a dry lake, and the '
      'pipe has burst again; the spill carries traces of thorium and radium from the ore. It is not the first. The '
      'owners say it is harmless and cheap to clean up; the inspectors disagree. At Mountain Pass in California some '
      'sixty such spills between 1984 and 1998 shut down the separation plant.',
      [ev('Close the line and rebuild it properly, whatever it costs.', gold=-2000, health=1),
       ev('Stop separating, and sell the raw concentrate.', gold=1500, rgold=1000),
       ev('Patch the pipe and carry on.')],
      'Mountain Pass rare earth mine, California: a 14-mile wastewater pipeline to evaporation ponds on Ivanpah Dry '
      'Lake; about 60 spills 1984-1998 found by a federal investigation, waste with thorium and radium from the ore; '
      'chemical separation suspended in 1998, concentrate production continued; mine closed 2002 (Wikipedia, Mountain '
      'Pass mine and Ivanpah Lake; Molycorp S-1 filing 2010; Science News on rare earth mining).')


# file order = pacing rank inside each era: by era, then in the table's order (threads interleave in eras 5 to 7)
STORIES.sort(key=lambda s: s['era'])


# ====================================================================================== EMITTERS
def ttype(s):
    return 'EVENTTRIGGER_HZ_%s_E%02d_%s' % (B, s['era'], s['name'])


def etype(s, i):
    return 'EVENT_HZ_%s_E%02d_%s_%d' % (B, s['era'], s['name'], i)


def art_id(s):
    return 'hz_%s_%s' % (b, s['name'].lower())


def k_news(s):
    return 'TXT_KEY_' + ttype(s)


def k_text(s):
    return 'TXT_KEY_EVENT_TRIGGER_HZ_%s_E%02d_%s_1' % (B, s['era'], s['name'])


def k_desc(s, i):
    return 'TXT_KEY_' + etype(s, i)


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
    a('\t\t\t<Events>')
    for i in range(1, len(s['events']) + 1):
        a('\t\t\t\t<Event>%s</Event>' % etype(s, i))
    a('\t\t\t</Events>')
    a('\t\t\t<AndPreReqs>')
    a('\t\t\t\t<PrereqTech>%s</PrereqTech>' % s['tech'])
    a('\t\t\t</AndPreReqs>')
    if obsolete(s):
        a('\t\t\t<ObsoleteTechs>')
        for x in obsolete(s):
            a('\t\t\t\t<ObsoleteTech>%s</ObsoleteTech>' % x)
        a('\t\t\t</ObsoleteTechs>')
    a('\t\t\t<bPickCity>1</bPickCity>')
    a('\t\t\t<bShowPlot>0</bShowPlot>')     # no plot condition: as core city triggers do (validator WARN otherwise)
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
    if e.get('plot'):
        y, n = e['plot']
        a('\t\t\t<PlotExtraYields>')
        a('\t\t\t\t<PlotExtraYield>')
        a('\t\t\t\t\t<YieldType>%s</YieldType>' % y)
        a('\t\t\t\t\t<iExtraYield>%d</iExtraYield>' % n)
        a('\t\t\t\t</PlotExtraYield>')
        a('\t\t\t</PlotExtraYields>')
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


# ------------------------------------------------------------------ art briefs (one event picture per story)
ART = {
    'NEW_ART': ('a medieval choir quarrelling over polyphony',
                'Inside a tall Gothic church, a cluster of young singers in plain robes sings from one huge parchment '
                'choirbook on a lectern, mouths wide; beside them two stern elders hold up a sealed letter. Warm candle '
                'light, stone grey and deep red, the choirbook showing several lines of square notes.'),
    'VOICE_IN_THE_MACHINE': ('the tinfoil phonograph and a furious scholar',
                             'A lecture hall of the 1870s: on a table a brass tinfoil phonograph with a hand crank and a '
                             'small mouthpiece; a calm demonstrator turns the handle while an elderly academician in a '
                             'black coat points at him in outrage. Gaslight, dark wood, gleaming brass and silver foil.'),
    'CORONATION_BALL': ('a 1952 crowd storming an arena dance',
                        'Night outside a big brick arena: a dense crowd of young people in 1950s coats and hats presses '
                        'against the doors under a marquee lit with bulbs, policemen and firemen holding them back, '
                        'tickets fluttering. Through an open door a stage with a saxophone player. Neon red and blue.'),
    'CITIZENS_ALL': ('a Roman decree of citizenship read in a market',
                     'A Roman provincial forum under a hot sun: a herald on the steps reads from a scroll to a cheering '
                     'crowd of many peoples in varied dress; at the side a tax collector at a table with an abacus and '
                     'coin chests smiles. Marble white, ochre and imperial purple.'),
    'BOOK_CHEST': ('Grotius escaping in a book chest',
                   'A wooden landing stage below a brick river fortress: two soldiers carry a large iron-bound oak '
                   'chest of books down to a boat, straining at its weight; a young maid in a white cap walks calmly '
                   'beside it. Grey Dutch sky, red brick, still river water.'),
    'LITTERING_FINE': ('space station debris in the Australian outback',
                       'Red earth and low grey-green scrub at dusk: a large charred cylindrical tank lies half buried; '
                       'a country council clerk in shorts writes out a ticket on a clipboard beside it, a ute parked '
                       'behind. Burnt orange sky, blackened metal, a little humour in his pose.'),
    'LETTERS_FROM_KANESH': ('an Assyrian donkey caravan and clay letters',
                            'A Bronze Age town gate at evening: a line of black donkeys loaded with bales of wool cloth '
                            'and tin ingots arrives; in the foreground a woman at a loom holds a small clay tablet in a '
                            'clay envelope, reading it with a frown. Mud-brick tan, wool cream, dusk blue.'),
    'PAPER_FOR_COPPER': ('Swedish copper plate money and the first banknotes',
                         'A 17th-century counting house: on the floor a handcart stacked with huge square copper plates '
                         'stamped at the corners; on the desk a banker in a black coat and white collar hands a merchant '
                         'a single printed paper note with seals. Copper orange, black, parchment.'),
    'TWO_PIZZAS': ('two pizzas paid for with a digital ledger',
                   'A cluttered home desk at night: two large pizza boxes, one open with a steaming pizza, beside a '
                   'computer screen showing a long chain of linked blocks of numbers. A cup of coffee, warm lamp '
                   'light against the cold blue glow of the screen. No logos on the boxes.'),
    'FIVE_GENERATIONS': ('qanat well-diggers on a dry plain',
                         'A line of round shaft mouths ringed with spoil heaps runs from brown mountains across a dry '
                         'plain toward a green field; a digger with a rope and leather bucket climbs out of one shaft; '
                         'at the end clear water spills from a tunnel into a channel. Dust brown, bright water.'),
    'CUT_THE_ROPE': ('Otis cutting the rope of his own safety elevator',
                     'An iron-and-glass exhibition hall of 1854: an open wooden platform stands high between two tall '
                     'toothed guide rails; on it a bearded man in a frock coat raises his top hat while below an '
                     'assistant swings an axe at the rope; the crowd gasps. Glass light, iron grey.'),
    'AFTER_SCHOOL_HOURS': ('a brick school wrecked by an evening earthquake',
                           'Dusk in a 1930s Californian town: the brick front of a two-storey school has fallen into the '
                           'yard, desks visible in the empty classrooms behind; townspeople and an engineer with a '
                           'notebook look on. Long evening shadows, dust, palm trees, sober colours.'),
    'HORSE_OR_OX': ('medieval horse and ox ploughs side by side',
                    'An open strip field in medieval England: on the left a team of oxen pulling a heavy wheeled plough, '
                    'on the right a horse in a padded collar pulling the same; an old steward with a staff and a young '
                    'farmer argue between them. Brown earth, green hedges, pale sky.'),
    'GUANO_ISLANDS': ('a guano ship unloading at a Victorian dock',
                      'A crowded 1840s dock: dockers with scarves over their noses carry sacks from the hold of a tall '
                      'sailing ship; pale dusty sacks pile up; farmers in smocks wait with carts. Grey sky, white bird '
                      'dung dust, tarred black hull.'),
    'SEED_CONVOY': ('the dwarf wheat seed convoy of 1965',
                    'A line of 1960s trucks loaded with sacks of seed waits on a dusty road; in the foreground farmers '
                    'sow short-stalked wheat in a field, while far off on the horizon faint flashes of distant guns '
                    'light the evening sky. Golden wheat, khaki dust, a calm, determined mood.'),
    'SECRET_GLAZE': ('a Mesopotamian potter writing a secret glaze recipe',
                     'A potter\'s workshop of Bronze Age Mesopotamia: glazed blue-green jars cool beside a kiln; the '
                     'master potter presses wedge-shaped signs into a palm-sized clay tablet with a reed stylus, '
                     'shielding it with his hand. Turquoise glaze, clay brown, fire glow.'),
    'TRICYCLE_TYRES': ('a boy on a tricycle with the first air tyres',
                       'A cobbled Victorian yard in Belfast: a small boy rides a tricycle whose wheels are wrapped in '
                       'fat pale rubber tubes; his father, a bearded vet in a waistcoat, watches with '
                       'a pump in hand. Red brick, grey cobbles, cream rubber.'),
    'LEAKING_PIPELINE': ('a burst waste pipeline on a desert dry lake',
                         'A pale desert dry lake under a hard blue sky: a long pipeline on low supports has split, a '
                         'dark wet stain spreading across the white crust; two inspectors in hard hats and a worker '
                         'with a radiation meter stand by it; a separation plant in the distance.'),
}


def write(path, lines):
    d = os.path.dirname(path)
    if not os.path.isdir(d):
        os.makedirs(d)
    with open(path, 'w', encoding='ascii', newline='\n') as f:
        f.write('\n'.join(lines) + '\n')


def build():
    gen = 'Generated by HorizonsDev/staging/ZB/_work/gen_zb.py'
    trig = ["<?xml version='1.0' encoding='UTF-8'?>",
            '<!-- Horizons module, batch ZB (round 7 Tapestry): stories of the threads the Song, the Scales, the Purse, '
            'the Arch, the Furrow and the Forge - three true episodes per thread, each tied to one new technology. '
            'iWeight -1, paced by the PythonCanDo hook %s of batch TX (the era number in the Type picks the cycle; '
            'the rank is the file order of the era\'s triggers): KEEP THE FILE ORDER. %s -->' % (HOOK, gen),
            '<Civ4EventTriggerInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4EventSchema.xml">',
            '\t<EventTriggerInfos>']
    evs = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch ZB (round 7 Tapestry): the three choices of each story (city effects on the '
           'picked city, plot yields on its own tile). Pure XML. %s -->' % gen,
           '<Civ4EventInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4EventSchema.xml">',
           '\t<EventInfos>']
    for s in STORIES:
        c = '\t\t<!-- %s, %s, era %02d %s: %s -->' % (s['thread'], s['tech'], s['era'], ERA_NAMES[s['era']], s['title'])
        trig.append(c)
        evs.append(c)
        trig.extend(emit_trigger(s))
        for i, e in enumerate(s['events'], 1):
            evs.extend(emit_event(s, i, e))
    trig += ['\t</EventTriggerInfos>', '</Civ4EventTriggerInfos>']
    evs += ['\t</EventInfos>', '</Civ4EventInfos>']
    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, eng, kind, s in texts():
        txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % eng, '\t</TEXT>']
    txt.append('</Civ4GameText>')
    art = ['id\tkind\tsubject\tbrief']
    for s in STORIES:
        subj, brief = ART[s['name']]
        art.append('%s\tevent\t%s\t%s Event popup picture for %s (%s), square, 256x256. File: '
                   'Art/Event_Images/Horizons/%s.dds' % (art_id(s), subj, brief, ttype(s), s['title'], art_id(s)))
    write(os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_%s_CIV4EventTriggerInfos.xml' % B), trig)
    write(os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_%s_CIV4EventInfos.xml' % B), evs)
    write(os.path.join(OUT, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_%s_CIV4GameText.xml' % B), txt)
    write(os.path.join(OUT, 'art_%s.tsv' % B), art)


# ====================================================================================== SELF-CHECKS (table level)
PLACEHOLDER = re.compile(r'%[sdD]\d+(?::\d+)?(?:_[a-z_]+)?')
ALLOWED = {'body': {'%s2_city'}, 'news': {'%s1_civ_adjective', '%s2_city'}, 'button': set()}
BODY_WORDS = (50, 105)
EFFECT_KEYS = ('gold', 'rgold', 'culture', 'happy', 'health', 'happyturns', 'spec', 'plot')


def kind_of(e):
    if e.get('culture'):
        return 'culture'
    if e.get('plot'):
        return 'plot'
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
        n = len(eng.split())
        if kind == 'body' and not (BODY_WORDS[0] <= n <= BODY_WORDS[1]):
            problems.append('%s: popup body has %d words (want %d-%d)' % (k, n, BODY_WORDS[0], BODY_WORDS[1]))
        if kind == 'button' and (n > 14 or not eng.endswith('.')):
            problems.append('%s: button text has %d words or no full stop' % (k, n))
        if kind == 'body' and eng.count('%s2_city') != 1:
            problems.append('%s: body should name the city exactly once' % k)
        if kind == 'news' and ('%s2_city' not in eng or '%s1_civ_adjective' not in eng):
            problems.append('%s: world news should name the civilization and the city' % k)
    per = collections.Counter(s['thread'] for s in STORIES)
    for th in ('TS', 'TJ', 'TP', 'TA', 'TF', 'TG'):
        if per[th] != 3:
            problems.append('thread %s has %d stories' % (th, per[th]))
        eras = sorted(s['era'] for s in STORIES if s['thread'] == th)
        if len(set(eras)) != 3:
            problems.append('thread %s: stories not spread over three eras (%s)' % (th, eras))
    names = [s['name'] for s in STORIES]
    if len(set(names)) != len(names):
        problems.append('duplicate story name')
    for s in STORIES:
        nm = s['name']
        if len(s['events']) != 3:
            problems.append('%s: %d choices' % (nm, len(s['events'])))
        kinds = [kind_of(e) for e in s['events']]
        if len(set(kinds)) != len(kinds):
            problems.append('%s: choices are not of three different kinds (%s)' % (nm, kinds))
        if not any(is_free(e) for e in s['events']):
            problems.append('%s: no choice that costs nothing' % nm)
        if nm not in ART:
            problems.append('%s: no art brief' % nm)
        for i, e in enumerate(s['events'], 1):
            if e.get('rgold') and not e.get('gold'):
                problems.append('%s_%d: iRandomGold without iGold' % (nm, i))
            if e.get('gold') and e.get('rgold') and (e['gold'] > 0) != (e['rgold'] > 0):
                problems.append('%s_%d: iGold and iRandomGold differ in sign' % (nm, i))
            gain = max(0, e.get('gold') or 0) + max(0, e.get('rgold') or 0)
            if gain > GOLD_GAIN_MAX[s['era']]:
                problems.append('%s_%d: gold gain %d above the era envelope' % (nm, i, gain))
            if (e.get('gold') or 0) < 0:
                if -e['gold'] > GOLD_GAIN_MAX[s['era']] // 2:
                    problems.append('%s_%d: gold cost above half the era envelope' % (nm, i))
                if kind_of(e) == 'other':
                    problems.append('%s_%d: a gold cost buys nothing' % (nm, i))
            if (e.get('culture') or 0) > CULTURE_MAX[s['era']]:
                problems.append('%s_%d: culture above the era envelope' % (nm, i))
            if (e.get('happy') or 0) > 1 or (e.get('health') or 0) > 1:
                problems.append('%s_%d: permanent happy / health above 1' % (nm, i))
            if e.get('spec') and e['spec'][1] != 1:
                problems.append('%s_%d: more than one free specialist' % (nm, i))
            if e.get('plot') and e['plot'][1] != 1:
                problems.append('%s_%d: plot yield other than +1' % (nm, i))
            if (e.get('happyturns') or 0) > 8:
                problems.append('%s_%d: more than 8 festival turns' % (nm, i))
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
    if e.get('plot'):
        parts.append('+1 %s on the city tile' % e['plot'][0].replace('YIELD_', '').lower())
    return ', '.join(parts) or 'nothing (free)'


def table():
    rows = ['| Thread | Technology | Era | Story | Choices (effect) |', '|---|---|---|---|---|']
    for s in sorted(STORIES, key=lambda x: (['TS', 'TJ', 'TP', 'TA', 'TF', 'TG'].index(x['thread']), x['era'])):
        rows.append('| %s | %s | %02d %s | %s | %s |' % (
            s['thread'], s['tech'][8:], s['era'], ERA_NAMES[s['era']], s['title'],
            ' / '.join('%s (%s)' % (e['desc'], describe(e)) for e in s['events'])))
    return '\n'.join(rows)


NOTES_HEAD = '''# Batch ZB - stories of the Song, the Scales, the Purse, the Arch, the Furrow and the Forge (round 7 "Tapestry")

Generated by `_work/gen_zb.py` (the one table: every name, number, text, art brief and source); checked by
`_work/verify_zb.py`. Do not hand-edit the XML or this file.

## What it is

18 event triggers `EVENTTRIGGER_HZ_ZB_E<nn>_<NAME>`, three per thread (TS TJ TP TA TF TG), each tied to ONE
technology of the thread (`TECH_HZ_*` of `content/r7/TECH_PLAN_R7.tsv`) and spread over three different eras of the
thread; three choices each (`EVENT_HZ_ZB_E<nn>_<NAME>_1..3`, 54 events, 90 text keys). Each is a true episode of the
moment that technology changed somebody's life, told as happening now to the player's city, with the historical
original named in the last sentence of the popup.

## Engine pattern (line numbers of `HZ\\engine\\c2c\\Sources`, read 2026-11-14)

* Trigger: `iPercentGamesActive 100`, `iWeight -1`, `PythonCanDo hzTapestryStoryTurn` (batch TX's stateless pacer;
  staging/TX/_work/apply_core_patch_tx.py adds the wrapper), not recurring, `AndPreReqs` = the one technology,
  `ObsoleteTechs` = the gateway two eras later (era 1 -> TECH_MEDIEVAL_LIFESTYLE ... era 7 ->
  TECH_TRANSHUMAN_LIFESTYLE; tools/hz_r7.py GATEWAYS), `bPickCity 1`, `iMinPopulation` by era (2, 3, 4, 5, 6, 8, 10
  for eras 1-7), `bShowPlot 0`. No building, unit, plot or religion condition: nothing of another round-7 batch.
* City pick: `CvPlayer::pickTriggerCity` (CvPlayer.cpp 22971-22999) draws at random among the cities whose
  `CvCity::getTriggerValue` is not MIN_INT; `CvCity::isEventTriggerPossible` rejects a city below `iMinPopulation`
  (CvCity.cpp 18415-18419); `iCityFoodWeight` is 0, so all qualifying cities are equally likely.
* Without plot conditions the trigger's plot is the picked city's own tile (CvPlayer.cpp 21118-21121), so a
  `PlotExtraYields` choice (+1 food or production) lands on the city tile, permanently (ENGINE_FACTS_R6 C10).
* `bShowPlot` only drives the camera look-at and the message marker (CvDLLButtonPopup.cpp 2385-2391, CvPlayer.cpp
  20890, 22136); the popup of a city trigger still offers "examine city". Set to 0 as core city triggers do.
* Choices are city events (`bPickCity 1`): culture, permanent +1 happy / health, festival turns (`iHappyTurns`), one
  free ordinary specialist (Artist, Lawyer, Merchant, Engineer, Scientist, Celebrity), +1 tile yield; gold with
  `bGameSpeedScale`. Every trigger has a choice that costs nothing (no gold cost, culture, tech, population,
  building): the -1 leak rule (ROUND5_GUIDE rule 9). No `iTechPercent`, `Tech`, `iFood`, `BuildingExtra*`,
  `Building`, follow-ups, quests or Python on events. A gold cost always buys something lasting.
* Envelope per era as rounds 4-6 (gen_qa / gen_av): gold gain A 120, C 250, M 350, R 1000, I 1800, T 2500, N 5000;
  a gold cost at most half of that; culture A 200, C 300, M 300, R 800, I 1000, T 1500, N 3000.
* File order = era, then table order; the pacer's rank counts the era's triggers of all three batches together.

## Stories

'''

NOTES_TAIL = '''

## Decisions and doubts

* Subjects were checked against every event title of rounds 1-6 (`content/r7/names_existing_r7.tsv`, kind
  `eventtrigger-title`) and the event texts of the live mod; none is retold. Round 4 already has Goodyear's stove
  (QA), so Vulcanization tells Dunlop's tyre instead; Ea-nasir's complaint (QH) is not Kanesh; the Sogdian caravans
  (SB) are a different trade.
* Contested subjects (ROUND7_GUIDE "Who owns what") were avoided as stories: no Kadesh tablets, Red Cross, Peace
  Palace, Bank of England, Rothamsted, Coalbrookdale, Canal du Midi or opera house - the thread batches may build
  wonders of them.
* Polyphony: the bull's date varies between copies (1317/18, 1320/21, 1324/25); the popup says "in the 1320s". Told
  as a decree of the city's elders, with the Pope named only as the historical original.
* Sound Recording: sources differ on the date of Bouillaud's outburst (Figuier's retelling, a May session; Nature
  reports a September sitting); the popup says only "in 1878". The story that he seized the demonstrator by the
  throat is uncorroborated and is not used. "Mary had a little lamb" rests on Edison's own later account.
* Rock and Roll: attendance figures vary (about 20,000 outside and in; a police captain said about 6,000 inside);
  the popup says "twice the size of the arena".
* Citizenship: Cassius Dio is hostile to Caracalla; the popup attributes the motive to him, not as fact.
* Law of Nations: that Grotius received a French royal pension is my memory, UNVERIFIED - the popup does not say
  it; the "pension" choice is the player's offer.
* Space Law: no Liability Convention claim was made for Skylab; the popup only says a launching state is liable.
  The 2009 payer is a living radio host and is not named.
* Caravan Trade: Lamassi's letter is given in paraphrase (she could not send all the textiles he wanted); no
  quotation.
* Central Banking: Stockholms Banco's liquidation is dated 1664 (Riksbank) or 1667 (Wikipedia); the popup says only
  that it failed.
* Distributed Ledgers: both parties to the pizza deal are living; neither is named. "Bitcoin" is named once as the
  historical original, not as an item.
* Elevators: the famous words "All safe, gentlemen, all safe" exist in several wordings; the popup paraphrases.
* Earthquake Engineering: the Field Act covered new school construction only; the choices offer both "rebuild
  every school" and "the law" (which is what happened). Deaths are mentioned once, plainly.
* Horse Collar: Walter of Henley is paraphrased closely from the Lamond translation; the treatise is dated mid to
  late 13th century.
* Mineral Fertilizers: "crops such as nobody has seen" replaces a number I could not source.
* Green Revolution: the details of the 1965 convoy follow the American Phytopathological Society's Borlaug page;
  a claim that Indian customs over-fumigated the seed is uncorroborated and not used.
* Glazing: the tablet is often called the oldest known piece of cryptography; how exactly the scribe hid the
  recipe is not stated in what I could read, so the popup says only "a deliberately obscure way". Its date is given
  as "more than three thousand years old" (Gulkishar's reign or about 1500 BC).
* Rare Earth Processing: a sober, true downside of the technology; the company is not named, the place is.
* Space cities: the triggers pick any city of the population; on the Sol map an Information-era story (Space Law,
  Two Pizzas, the Leaking Pipeline) could in rare cases pick an orbital city. Not guarded (no Earth-only condition
  exists that would not name a building); the stories still read sensibly there except the desert pipeline.
* AI: `AI_eventValue` takes gold at face value, so AI players will usually take the gold choice.
* Fact check: one web search per story (2026-11-14) plus a second look where details mattered (Docta translation,
  Walter of Henley text, Dunlop article); results are in the source column above.
'''


def write_notes():
    srcs = ['| Thread | Story | People | Source |', '|---|---|---|---|']
    for s in sorted(STORIES, key=lambda x: (['TS', 'TJ', 'TP', 'TA', 'TF', 'TG'].index(x['thread']), x['era'])):
        srcs.append('| %s | %s | %s | %s |' % (s['thread'], s['title'], s['people'] or '-', s['source']))
    with open(os.path.join(OUT, 'notes_%s.md' % B), 'w', encoding='ascii', newline='\n') as f:
        f.write(NOTES_HEAD + table() + '\n\n## Sources\n\n' + '\n'.join(srcs) + '\n' + NOTES_TAIL)


if __name__ == '__main__':
    probs = check()
    build()
    write_notes()
    print('stories %d; events %d; text keys %d; art rows %d' % (
        len(STORIES), sum(len(s['events']) for s in STORIES), len(texts()), len(STORIES)))
    bw = [len(s['text'].split()) for s in STORIES]
    print('popup body words: min %d, max %d' % (min(bw), max(bw)))
    if '--table' in sys.argv:
        print(table())
    if probs:
        print('PROBLEMS: %d' % len(probs))
        for p in probs:
            print('  - ' + p)
        sys.exit(1)
    print('gen_zb: table checks passed')
