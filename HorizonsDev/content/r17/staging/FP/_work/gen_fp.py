# -*- coding: ascii -*-
"""Generator of batch FP (round 17 "Mosaic", Prehistoric): buildings, National Wonders and World Wonders on the
thin Prehistoric technologies of R17\\research\\thin_techs_r17.tsv (rows batch = FP).

    python -B gen_fp.py

ONE table (below) holds every name, number and text. It writes
  Modules\\Horizons\\Horizons_FP_CIV4BuildingInfos.xml, XML\\GameText\\Modules\\Horizons\\Horizons_FP_CIV4GameText.xml,
  _work\\art_FP.tsv
Prices: content\\r17\\tools\\cost_r17.py price(kind, tech) at every run (house rule at the technology's cost_col).
Writer: emit_fp.py (same folder). Edit here and re-run; never hand-edit the generated files. notes_FP.md is by hand
(list, neighbours, sources, doubts).
"""
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from emit_fp import *  # noqa: F401,F403  (helpers only)
import emit_fp as X

BATCH = 'FP'
TITLE = 'Prehistoric'
ROOT = os.path.dirname(HERE)
SPEC = []

# Prehistoric ordinary buildings retire as their live neighbours do (Stoneworker, Flint Knapper, Hide Scraping Rack,
# Awl Maker's Hearth, Stick Combat ...): at City Planning (column 38) into Ancient Customs.
CUSTOMS = ('TECH_CITY_PLANNING', 'BUILDING_ANCIENT_CUSTOMS', ['BUILDING_ANCIENT_CUSTOMS'])
# From column 12 on, Ancient Customs itself arrives fewer than 12 columns later (decision 4.7), so those buildings
# keep the obsolete step at City Planning but are not listed as replaced by it.
CUSTOMS_LATE = ('TECH_CITY_PLANNING', 'BUILDING_ANCIENT_CUSTOMS', [])


def B(**k):
    k.setdefault('kind', 'REG')
    k.setdefault('gates', [])
    k.setdefault('eff', [])
    k.setdefault('props', [])
    k.setdefault('once', [])
    k.setdefault('sizes', None)
    k.setdefault('splash', '')
    if k['kind'] == 'REG':
        k.setdefault('obs', CUSTOMS if X.C.tech_info(k['tech'])[0] < 12 else CUSTOMS_LATE)
    SPEC.append(k)


# ====================================================================================== THE TABLE
# ------------------------------------------------------------------ Language (column 1, need 2)
B(key='HZ_GOSSIP_CIRCLE', name='Gossip Circle', tech='TECH_LANGUAGE', adv='ADVISOR_CULTURE',
  eff=[('CommerceChanges', commerce(0, 0, 1))],
  props=[('EDUCATION', 1)], flav=[('CULTURE', 3), ('GROWTH', 1)],
  summary='+1 culture, education 1',
  pedia="Why did people begin to talk? One answer was given by the anthropologist Robin Dunbar in his book "
        "Grooming, Gossip and the Evolution of Language of 1996. Other primates keep their friendships and "
        "alliances by grooming one another, but grooming by hand takes time and serves one partner at a time. As "
        "human groups grew larger, Dunbar argues, there were too many allies to groom, and people found a cheap "
        "and efficient substitute: grooming with the voice, which can please several listeners at once and leaves "
        "the hands free for work. In time this vocal grooming grew into language, first used for gossip, and "
        "Dunbar points out how well language is made for telling stories. Critics answer that words are cheap and "
        "prove little, and that the idea does not explain how pleasing sounds became grammar.",
  strategy="A circle where the band trades its news adds a little culture and education.",
  icon='Two heads close together in profile, one whispering behind a cupped hand into the other\'s ear, firelight '
       'on their faces. Earth brown, skin ochre and evening blue.')

B(key='HZ_KEBARA_CAVE', name='Kebara Cave', kind='WW', tech='TECH_LANGUAGE', adv='ADVISOR_SCIENCE',
  eff=[('CommerceChanges', commerce(0, 1, 2))],
  props=[('EDUCATION', 3)], flav=[('SCIENCE', 4), ('CULTURE', 4)],
  summary='+1 research, +2 culture, education 3',
  pedia="Kebara Cave is a limestone cave in Wadi Kebara on the western escarpment of the Carmel Range in Israel, "
        "some sixty metres above sea level. Neanderthals lived in it between about 60,000 and 48,000 years ago, "
        "and Dorothy Garrod and Francis Turville-Petre first excavated it in the early 1930s. Its most famous find "
        "came in 1982: Kebara 2, nicknamed Moshe, about 60,000 years old and the most complete Neanderthal trunk "
        "yet found, with the spine, the ribs and the pelvis. With them lay the hyoid, a small bone of the throat "
        "that had never before been found for a Neanderthal. It proved to be very like the hyoid of a modern "
        "human, and it has led to speculation over whether Neanderthals could speak as we do. The cave also gave "
        "its name to the Kebaran culture of the hunter-gatherers who came much later.",
  strategy="The cave of the Neanderthal whose throat bone asks whether he could speak: research, culture "
           "and education.",
  icon='A dark limestone cave mouth on a green hillside with a small curved bone shown large in front of it.',
  splash='A wide limestone cave mouth high on a scrubby Mediterranean escarpment above a coastal plain; inside, '
         'firelight on a group of stocky Neanderthal figures in hides around a hearth, one speaking with raised '
         'hands while the others listen; the sea a pale band in the distance.')

# ------------------------------------------------------------------ Deception (column 3)
B(key='HZ_HUNTING_BLIND', name='Hunting Blind', tech='TECH_DECEPTION', adv='ADVISOR_GROWTH',
  eff=[('YieldChanges', yields(1)), ('CommerceChanges', commerce(0, 0, 0, 1))],
  flav=[('GROWTH', 3), ('ESPIONAGE', 1)],
  summary='+1 food, +1 espionage',
  pedia="A hunter who cannot outrun an animal must get close to it unseen. A blind, or hide, is a shelter or "
        "screen that hides the hunter from the game. Some are very simple: on open ground a duck hunter can push "
        "away the earth with his feet to make a shallow hollow in two or three minutes, rim it with cut stubble "
        "and lie in it until the birds come within range. Others are raised stands or small cabins that also "
        "keep out rain and cold. A hunter may also bring the game to the hide with a decoy. In 1924 "
        "archaeologists digging in Lovelock Cave in Nevada found a cache of eleven duck decoys, eight finished "
        "and three unfinished, made of bundled tule reeds, painted and covered with feathers; two of them have "
        "been radiocarbon-dated to about 300 and 130 BC.",
  strategy="A hide and a few decoys bring game within reach: a little food and espionage.",
  icon='A painted duck decoy of bundled reeds with real feathers floating on still water, close up.')

# ------------------------------------------------------------------ Herbalism (column 3)
B(key='HZ_HERB_LORE_HUT', name='Herb Lore Hut', tech='TECH_HERBALISM', adv='ADVISOR_GROWTH',
  eff=[('iHealth', 1)],
  props=[('EDUCATION', 1)], flav=[('GROWTH', 3), ('SCIENCE', 1)],
  summary='+1 health, education 1',
  pedia="Knowledge of which plants heal, which numb pain and which kill was the first medicine, kept in memory "
        "and handed down. Archaeologists believe that people have used healing plants since the Palaeolithic, "
        "some 60,000 years ago. The traces are faint and hard to read. At El Sidron cave in northern Spain, "
        "where Neanderthals lived some 49,000 years ago, there are signs that they ate yarrow and camomile, "
        "plants that may have flavoured their food or may have been taken as remedies. In Shanidar Cave in "
        "Iraq a Neanderthal grave held the pollen of yarrow and other healing flowers, though a burrowing rodent "
        "may have carried it there. Written herbals came much later: the Sumerians listed plants more than 5,000 "
        "years ago, and the Egyptian Ebers Papyrus of about 1550 BC names more than 700 remedies.",
  strategy="A hut where the healers dry and keep their plants adds health and teaches a little.",
  icon='Bunches of drying herbs hanging from the rafters of a small thatched hut, a stone bowl and pestle below.')

# ------------------------------------------------------------------ Trails (column 3)
B(key='HZ_SWEET_TRACK', name='Sweet Track', kind='WW', tech='TECH_TRAILS', adv='ADVISOR_ECONOMY',
  gates=[('PrereqOrTerrain', terrains(['TERRAIN_MARSH']))],
  eff=[('iTradeRoutes', 1), ('YieldChanges', yields(1, 1)), ('CommerceChanges', commerce(2, 0, 1))],
  flav=[('GOLD', 4), ('GROWTH', 2)],
  summary='+1 trade route, +1 food, +1 production, +2 gold, +1 culture; needs marsh near the city',
  pedia="The Sweet Track is a timber walkway built across the marshes of the Somerset Levels in England. Tree "
        "rings date its timbers exactly: it was built in 3807 or 3806 BC, by Neolithic farmers who had settled "
        "the area about a century before. It ran for about 1,800 metres between an island at Westhay and a ridge "
        "of higher ground at Shapwick. Crossed pegs of ash, oak and lime were driven into the peat to hold long "
        "rails, and on them lay oak planks up to three metres long, split from trees up to 400 years old with "
        "stone axes, wooden wedges and mallets. Some 200 tonnes of timber went into it, yet once the parts were "
        "on site ten men might have put it together in a day. Rising water ended its use after about ten years. "
        "Found during peat digging in 1970, it is named after its finder, Ray Sweet.",
  strategy="A plank walk across the marsh joins the settlements: a trade route, food, production, gold and "
           "culture. Needs marshland near the city.",
  icon='A narrow walkway of oak planks on crossed pegs running straight across a reedy marsh.',
  splash='A misty reed marsh at dawn crossed by a long, straight walkway of split oak planks resting on X-shaped '
         'crossed pegs; Neolithic people in wool and hide carrying baskets and a bow along it; a wooded ridge '
         'ahead and an island of trees behind; still dark water among the reeds.')

# ------------------------------------------------------------------ Cooperation (column 4)
B(key='HZ_COMMUNAL_HEARTH', obs=('TECH_METAL_CASTING', None, []), name='Communal Hearth', tech='TECH_COOPERATION', adv='ADVISOR_GROWTH',
  eff=[('YieldChanges', yields(1)), ('CommerceChanges', commerce(0, 0, 1))],
  flav=[('GROWTH', 4), ('CULTURE', 1)],
  summary='+1 food, +1 culture',
  pedia="For most of human history the hearth was the heart of the home, so much so that the word still means "
        "the household itself. Archaeologists find hearths at prehistoric campsites of every age, some lined with "
        "stones, some simply dug into the ground, and they recognise them by fire-cracked rock, charcoal and ash, "
        "and the broken bones of fish and animals and burnt shells left from the meals cooked there; the charcoal "
        "can be radiocarbon-dated to tell when the fire was last lit. Around such fires food was shared, and why "
        "people share it has been much studied. Some explain it by kinship, some by give and take, some by the "
        "good name a generous hunter earns, and some by tolerated theft: when a hunter brings home more than he "
        "can eat, letting others take a share costs him little, and the meat would otherwise spoil.",
  strategy="A shared fire where the catch of the day is divided adds food and a little culture.",
  icon='A wide stone-ringed fire with meat roasting on sticks and many hands reaching toward it.')

# ------------------------------------------------------------------ Hard-Hammer Percussion (column 4)
B(key='HZ_HAMMERSTONE_QUARRY', name='Hammerstone Quarry', tech='TECH_HARD_HAMMER_PERCUSSION',
  adv='ADVISOR_ECONOMY',
  eff=[('YieldChanges', yields(0, 1)), ('BonusYieldModifiers', bonus_ymod([('BONUS_STONE', (0, 10))]))],
  props=[('EDUCATION', 1)], flav=[('PRODUCTION', 4)],
  summary='+1 production, +10 percent production with Stone, education 1',
  pedia="Before anyone could knap a blade, they needed a hammer. A hammerstone is a hard cobble used to strike "
        "flakes from a lump of tool stone, and it is one of the most universal of all tools, appearing early in "
        "most regions of the world. A good one is of sandstone, limestone or quartzite, often egg-shaped to fit "
        "the hand, and it can be recognised by the battering marks worn into one or both ends. Struck against the "
        "edge of a core, it breaks off flakes by brittle fracture; flakes, hand axes and more special tools of "
        "flint and chert were all made this way, and hammerstones also roughed out hard stones such as the "
        "hornstone of the Langdale axe industry in the English Lake District, later ground and polished into "
        "axes. Archaeologists often find them lying among the flakes and waste they produced.",
  strategy="A gravel bank where the knappers choose their hammer cobbles adds production, more with Stone.",
  icon='A pile of rounded river cobbles beside a hand striking a flake from a stone core.')

# ------------------------------------------------------------------ Persistence Hunting (column 4)
B(key='HZ_RUNNERS_CAMP', obs=('TECH_SEMI_AUTOMATIC_WEAPONS', None, []), name="Runners' Camp", tech='TECH_PERSISTENCE_HUNTING', adv='ADVISOR_GROWTH',
  eff=[('YieldChanges', yields(1)),
       ('UnitCombatFreeExperiences', ucombat_xp([('UNITCOMBAT_HUNTER', 2), ('UNITCOMBAT_RECON', 1)]))],
  props=[('EDUCATION', 1)], flav=[('GROWTH', 3), ('MILITARY', 1)],
  summary='+1 food, +2 experience for hunters, +1 for recon units, education 1',
  pedia="Humans are neither the fastest nor the strongest of animals, but they are among the best long-distance "
        "runners in the animal kingdom, with long legs and a body that sheds heat by sweating. Persistence "
        "hunting uses that gift: the hunters keep after an animal through the heat of the day, tracking it when it "
        "runs out of sight, until it collapses from exhaustion or heat. Walking it down also works, but takes "
        "twice as long and succeeds less often. Some scientists think Homo erectus may have lost its body hair to "
        "shed heat on such long hunts, which would explain one of the marks of our genus. The practice had been "
        "given up in most places before the late twentieth century, yet San hunters of the Kalahari and others "
        "still used it in the twenty-first, and a study of 2024 found hundreds of recorded cases from every "
        "inhabited continent.",
  strategy="A camp where hunters learn to run game down adds food and trains hunters and scouts.",
  icon='A lean runner in mid-stride on a sunlit savanna, a kudu tiring far ahead. Ochre and dry yellow.')

# ------------------------------------------------------------------ Shelter Building (column 4)
B(key='HZ_WINDBREAK', name='Windbreak', tech='TECH_SHELTER_BUILDING', adv='ADVISOR_GROWTH',
  eff=[('iHealth', 1), ('iFoodKept', 10), ('iDefense', 5)],
  flav=[('GROWTH', 3)],
  summary='+1 health, keeps 10 percent of food on growth, +5 percent defence',
  pedia="The first shelter against the weather may have been a mere screen. In 1966, when a terrace was being "
        "built near the port of Nice, the archaeologist Henry de Lumley excavated Terra Amata, an ancient beach "
        "on the slopes of Mount Boron. He described the remains of huts "
        "about 380,000 years old, each with a hearth in the middle, and beside the hearths low walls of stones "
        "and beach pebbles set on the north-west side, where they would have sheltered the fire from the strong "
        "mistral wind. He believed the huts were made of skins on poles, with a hole for the smoke. The "
        "archaeologist Paola Villa later argued that streams or creeping soil could have arranged the stones, and "
        "that the site is younger, perhaps about 230,000 years old. Simpler shelters are well recorded: the "
        "humpy or wurley of Aboriginal Australia was a small, temporary lean-to of branches, bark and grass.",
  strategy="A screen of branches and stones against the wind keeps the camp healthier and its stores safer.",
  icon='A low curved wall of stacked beach pebbles around a small fire, flames and smoke bent hard sideways by '
       'the wind.')

# ------------------------------------------------------------------ Cultural Identity (column 6)
B(key='HZ_GROTTE_DES_PIGEONS', name='Grotte des Pigeons', kind='WW', tech='TECH_CULTURAL_IDENTITY',
  adv='ADVISOR_CULTURE',
  gates=[('PrereqOrTerrain', terrains(['TERRAIN_HILL', 'TERRAIN_PEAK']))],
  eff=[('iHappiness', 2), ('CommerceChanges', commerce(1, 0, 5))],
  gp=('UNIT_ARTIST', 2), props=[('TOURISM', 2)], flav=[('CULTURE', 6), ('GROWTH', 1)],
  summary='+5 culture, +1 gold, +2 happiness, Great Artist 2, tourism 2; needs hills near the city',
  pedia="The Grotte des Pigeons is a large cave near the village of Taforalt in the hills of north-eastern "
        "Morocco, some forty kilometres from the Mediterranean. People used it on and off for about 75,000 years "
        "and left ten metres of layers. In the oldest, 85,000 to 82,000 years old, lie perforated sea shells, "
        "collected dead on the Mediterranean shore and carried inland. Whatever they meant, they were "
        "worked as ornaments and passed along a network of exchange, and they are among the earliest signs of "
        "people marking who they were. Much later, between about 15,100 and 14,000 years ago, Iberomaurusian "
        "hunter-gatherers buried dozens of their dead together in the cave, some coloured with ochre and laid "
        "with horns and plants. Most of those people had had their upper front teeth taken out, probably on "
        "coming of age. It is one of the oldest cemeteries known in North Africa.",
  strategy="A cave of shell beads and a people who marked themselves: culture, a little gold, happiness, Great "
           "Artists and visitors. Needs hills near the city.",
  icon='A string of small pierced shell beads stained red, before a dark cave mouth in a hillside.',
  splash='A huge cave mouth opening north-east in a steep hillside of pines and juniper above a dry valley; '
         'inside, hunter-gatherers by a hearth threading small pierced sea shells stained with red ochre into '
         'necklaces; baskets of acorns and pine nuts; the distant sea a thin line on the horizon.')

# ------------------------------------------------------------------ Piercing (column 6)
B(key='HZ_BONE_POINT_CARVER', name='Bone Point Carver', tech='TECH_PIERCING', adv='ADVISOR_MILITARY',
  eff=[('YieldChanges', yields(0, 1)), ('CommerceChanges', commerce(0, 0, 1)),
       ('UnitCombatFreeExperiences', ucombat_xp([('UNITCOMBAT_HUNTER', 2)]))],
  flav=[('PRODUCTION', 3), ('MILITARY', 2)],
  summary='+1 production, +1 culture, +2 experience for hunters',
  pedia="Bone has been made into tools by almost every hunting and gathering people, even where other materials "
        "were easy to find. Antler and the long bones of the limbs give the best material: a splinter of long "
        "bone, scraped against an abrasive stone, becomes an arrow or spear point, a needle, an awl or a fish "
        "hook. The oldest bone tools yet excavated come from Africa and are about 1.5 million years old. At "
        "Blombos Cave in South Africa twenty-eight bone tools were found in Middle Stone Age layers some 70,000 "
        "years old, and careful study shows that their awls and projectile points were made by set methods. "
        "Neanderthals worked bone too: polishing tools of bone about 51,000 years old from two sites in "
        "south-western France are older than the known arrival of modern humans in Europe. Because bone often "
        "decays, what survives is only a small part of what was made.",
  strategy="A workplace for points of bone and antler adds production and trains hunters.",
  icon='A hand rubbing a long bone splinter to a point on a grooved sandstone block, antlers heaped beside it.')

# ------------------------------------------------------------------ Scraping (column 6)
B(key='HZ_SHAFT_SCRAPERS_BENCH', name="Shaft Scraper's Bench", tech='TECH_SCRAPING', adv='ADVISOR_ECONOMY',
  eff=[('YieldChanges', yields(0, 1)), ('CommerceChanges', commerce(1)),
       ('UnitCombatProdModifiers', ucombat_prod([('UNITCOMBAT_THROWING', 10), ('UNITCOMBAT_ARCHER', 10)]))],
  flav=[('PRODUCTION', 3), ('MILITARY', 1)],
  summary='+1 production, +1 gold, +10 percent production of throwing and archery units',
  pedia="Scrapers are among the commonest and most varied stone tools that archaeologists find. Made by chipping "
        "the end or side of a flake to a steep working edge while the rest is left blunt to hold, they were used "
        "to clean and soften hides, to skin animals and to work wood. End scrapers have their edge at the end of "
        "a blade, side scrapers along one long side, and the thumbnail scraper, shaped as its name says, is common "
        "at Paleo-Indian sites in North America. The hollow scraper has a notch worked into its side or end, a "
        "shape that fits round a stick. A scraper was resharpened again and again as it wore and so grew smaller, "
        "and most of those found were thrown away only when they had become too small to use. Many were probably "
        "set in short handles, though such hafted scrapers are rarely found.",
  strategy="A bench where shafts are scraped smooth and straight adds production and speeds throwing and archery "
           "units.",
  icon='A notched stone scraper drawn along a straight wooden shaft held on a log bench, curls of shavings.')

# ------------------------------------------------------------------ Bark Working (column 7)
B(key='HZ_BARKCLOTH_BEATER', obs=('TECH_ENVIRONMENTAL_ECONOMICS', None, []), name='Barkcloth Beater', tech='TECH_BARK_WORKING', adv='ADVISOR_CULTURE',
  eff=[('iHappiness', 1), ('YieldChanges', yields(0, 1)), ('CommerceChanges', commerce(0, 0, 1))],
  flav=[('CULTURE', 3), ('PRODUCTION', 1)],
  summary='+1 happiness, +1 production, +1 culture',
  pedia="Before woven textiles there was barkcloth. It is made by soaking strips of the fibrous inner bark of "
        "trees of the mulberry family, such as the paper mulberry, the breadfruit and some figs, and beating them "
        "into sheets, which are then made into clothes, wraps and covers. Stone barkcloth beaters are counted as "
        "part of the toolkit of the early Austronesian peoples, and they have been found in abundance in the Pearl "
        "River basin of southern China, among the homelands of those peoples before they set out across the "
        "islands; the craft may have begun in south-eastern China near Vietnam. In Sulawesi barkcloth, called "
        "fuya, has served for the rites of puberty, marriage and death for at least 4,000 years, and in Polynesia "
        "and island Melanesia it was made until about the nineteenth century. Many old texts that speak of paper "
        "clothing in fact describe barkcloth.",
  strategy="Beating inner bark into cloth adds happiness, a little production and culture.",
  icon='A grooved stone beater striking a strip of pale inner bark on a log anvil.')

# ------------------------------------------------------------------ Poison Crafting (column 7)
B(key='HZ_BORDER_CAVE', name='Border Cave', kind='WW', tech='TECH_POISON_CRAFTING', adv='ADVISOR_GROWTH',
  eff=[('iHealth', 2), ('YieldChanges', yields(2)), ('CommerceChanges', commerce(0, 2, 3)),
       ('UnitCombatFreeExperiences', ucombat_xp([('UNITCOMBAT_HUNTER', 2), ('UNITCOMBAT_ARCHER', 2),
                                                 ('UNITCOMBAT_THROWING', 2)]))],
  gp=('UNIT_GREAT_HUNTER', 2), flav=[('GROWTH', 4), ('SCIENCE', 3), ('MILITARY', 2)],
  summary='+2 food, +2 health, +2 research, +3 culture, +2 experience for hunters, archers and throwers, '
          'Great Hunter 2',
  pedia="Border Cave is a rock shelter in the western Lebombo Mountains of KwaZulu-Natal, "
        "South Africa, close to the border with Eswatini. Its layers reach back about 250,000 years, one of the "
        "longest records of human life in southern Africa. People slept there on beds of grass between about "
        "227,000 and 179,000 years ago, and an infant was buried there with perforated sea shells from the coast, "
        "one of which has been radiocarbon-dated to about 33,500 years ago. From layers of about 44,000 to 42,000 years ago come digging sticks, pointed bones, beads of "
        "ostrich eggshell and a notched stick with a residue of ricinoleic acid, which Francesco d'Errico and "
        "his colleagues take to be an applicator of poison for hunting weapons. They argue that the toolkit of "
        "the San hunters of recent times was already in use; others answer that such tools belong to many "
        "hunting peoples, not to one.",
  strategy="The cave of the oldest known poison applicator: food, health, research, culture, Great Hunters and "
           "seasoned hunters, archers and throwers.",
  icon='A notched wooden stick with a dark tip beside bone points, before a rock shelter in green hills.',
  splash='A west-facing rock shelter under a cliff high on a green mountain range above a hazy lowveld plain; '
         'hunter-gatherers by a fire, one smearing dark paste from a bowl on to a notched stick, bone points and '
         'a bow beside him; grass bedding at the back of the shelter; ostrich eggshell beads drying on a hide.')

# ------------------------------------------------------------------ Flint Knapping (column 8)
B(key='HZ_SPIENNES_FLINT_MINES', name='Flint Mines of Spiennes', kind='WW', tech='TECH_FLINT_KNAPPING',
  adv='ADVISOR_ECONOMY',
  eff=[('YieldChanges', yields(0, 6)), ('CommerceChanges', commerce(3)),
       ('BonusYieldModifiers', bonus_ymod([('BONUS_FLINT', (0, 25))]))],
  gp=('UNIT_GREAT_ENGINEER', 2), flav=[('PRODUCTION', 6), ('GOLD', 2)],
  summary='+6 production, +3 gold, +25 percent production with Flint, Great Engineer 2',
  pedia="Near the village of Spiennes, south-east of Mons in Belgium, Neolithic people mined flint for some two "
        "thousand years, from about 4300 to 2200 BC. What began as open pits became shafts more than ten metres "
        "deep, opening into networks of galleries, where the miners freed nodules and slabs weighing up to "
        "hundreds of kilos with picks of flint. On the surface the stone was knapped into the rough shapes of "
        "axes, which were traded up to about 150 kilometres away and often polished where they arrived; polishing "
        "made the blade last longer and cut more easily. These axes cleared the forest for the first fields and "
        "shaped timber for huts and canoes. The mining field covers about 100 hectares strewn with millions of "
        "flint chips. Found in 1843 and excavated from 1867, it became a World Heritage Site in 2000.",
  strategy="Shafts and galleries for the best flint: production and gold, much more production with Flint, and "
           "Great Engineers.",
  icon='A vertical mine shaft in green downland with a pile of grey flint nodules and an axe rough-out beside it.',
  splash='Rolling green downland pitted with hundreds of hollows and spoil heaps of white chalk and flint chips; '
         'Neolithic miners climbing out of a deep shaft on a notched log, hauling baskets of dark flint nodules; '
         'knappers on the surface shaping axe blades; a forest edge in the distance.')

# ------------------------------------------------------------------ Conduct (column 9)
B(key='HZ_PEACEMAKING_CIRCLE', name='Peacemaking Circle', tech='TECH_CONDUCT', adv='ADVISOR_CULTURE',
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(0, 0, 1))],
  props=[('CRIME', -5)], flav=[('CULTURE', 2), ('GROWTH', 2)],
  summary='+1 happiness, +1 culture, crime -5',
  pedia="A gathering that is to settle anything needs a rule for who may speak. Among the "
        "Indigenous nations of the Pacific Northwest of North America, the talking stick, or speaker's staff, "
        "keeps such gatherings in order: it may be passed around the group so that each person speaks while "
        "holding it, or held only by a leader as the sign of the right to speak in public. The sticks of the "
        "Northwest Coast are carved wooden staffs, sometimes inlaid with shell and bearing the crests of the "
        "chief's clan, like small totem poles; at potlatches the chief or a chosen speaker holds the stick and "
        "thumps it on the ground for emphasis, and sometimes a feather is used in its place. The Akan chiefs of "
        "West Africa have speakers' staffs of their own, capped with gold leaf.",
  strategy="A circle where quarrels are talked out adds happiness and a little culture and cuts crime.",
  icon='A tall carved wooden staff with shell inlay held upright in one hand, its base thumping the ground.')

# ------------------------------------------------------------------ Microlith (column 9, need 2)
B(key='HZ_SLOTTED_POINT_MAKER', obs=('TECH_IRON_WORKING', 'BUILDING_ANCIENT_CUSTOMS', ['BUILDING_ANCIENT_CUSTOMS']), name='Slotted Point Maker', tech='TECH_MICROLITH', adv='ADVISOR_MILITARY',
  eff=[('YieldChanges', yields(1, 1)), ('CommerceChanges', commerce(1)),
       ('UnitCombatProdModifiers', ucombat_prod([('UNITCOMBAT_HUNTER', 10), ('UNITCOMBAT_ARCHER', 10)]))],
  flav=[('PRODUCTION', 3), ('GROWTH', 2)],
  summary='+1 food, +1 production, +1 gold, +10 percent production of hunters and archery units',
  pedia="A microlith is a small stone tool, usually of flint or chert, a few centimetres long and about half a "
        "centimetre wide. People across Africa, Europe, Asia and Australia made them from at least the Upper "
        "Palaeolithic onwards, and in the Mesolithic they took neat geometric shapes: triangles, trapezes and "
        "crescents. A microlith was seldom used alone. Set with resin and fibre into wood or bone, rows of them "
        "made the points and barbs of composite weapons, between six and eighteen in a spear or harpoon, one or "
        "two in an arrow, and traces of the wood that held them have been found in Sweden, Denmark and England. "
        "The design had a great advantage: the haft was the hard part to make, and a broken or blunted microlith "
        "could be swapped for a fresh one from the hunter's pouch.",
  strategy="Setting rows of tiny flints into grooved points adds food, production and a little gold and speeds "
           "hunters and archers.",
  icon='A long bone point with a groove along each side set with a row of tiny sharp flint blades.')

B(key='HZ_HOWIESONS_POORT', name='Howiesons Poort Shelter', kind='WW', tech='TECH_MICROLITH',
  adv='ADVISOR_SCIENCE',
  eff=[('iHappiness', 1), ('YieldChanges', yields(0, 3)), ('CommerceChanges', commerce(0, 4, 2)),
       ('UnitCombatProdModifiers', ucombat_prod([('UNITCOMBAT_ARCHER', 15), ('UNITCOMBAT_THROWING', 15)]))],
  gp=('UNIT_GREAT_HUNTER', 2), flav=[('SCIENCE', 5), ('PRODUCTION', 3)],
  summary='+3 production, +4 research, +2 culture, +1 happiness, +15 percent production of archery and throwing '
          'units, Great Hunter 2',
  pedia="In 1927 the Reverend P. Stapleton, a Jesuit schoolteacher, and the zoologist John Hewitt, director of "
        "the Albany Museum, dug a rock shelter near Grahamstown in South Africa and found "
        "burins, pointed blades and large crescent-shaped segments of stone. They meant to name the poort, or "
        "pass, after a "
        "Mr Howison but misspelled it, and Howiesons Poort became the name of a whole way of making tools, found "
        "from Namibia and Lesotho to the Cape. Dated at other sites to about 65,000 to 60,000 years ago, it is "
        "known for small blades blunted along one edge, segments and trapezes, made of fine stone often carried "
        "from far away and set in hafts with an adhesive that held ochre. Many of these tools look ahead to styles "
        "that do not appear again until much later, and some think they were also exchanged between groups.",
  strategy="The shelter that named an early industry of small hafted blades: production, research, culture, "
           "Great Hunters and faster archers and throwers.",
  icon='A crescent-shaped stone segment and a small trapeze blade set in a wooden haft with red adhesive.',
  splash='A sandstone rock shelter in a narrow mountain pass of the eastern Cape, aloes and fynbos on the slopes; '
         'inside, a hunter-gatherer fixes a small crescent of stone into a wooden shaft with red ochre glue while '
         'another strikes slender blades from a quartz core; finished arrows lean against the rock.')

# ------------------------------------------------------------------ Theft (column 9)
B(key='HZ_HIDDEN_CACHE', obs=('TECH_RIFLING', None, []), name='Hidden Cache', tech='TECH_THEFT', adv='ADVISOR_ECONOMY',
  eff=[('CommerceChanges', commerce(3)), ('iEspionageDefense', 10)],
  props=[('CRIME', -3)], flav=[('GOLD', 3), ('ESPIONAGE', 1)],
  summary='+3 gold, +10 percent espionage defence, crime -3',
  pedia="Archaeologists call a collection of valuables put away together a hoard, and when it was buried in the "
        "ground on purpose, a cache. Most were hidden to be recovered later, and the ones found today are those "
        "whose owners died, forgot the place or could not come back. A merchant on the road might bury his goods "
        "for safety, and families buried their own possessions in times of unrest, so that a crop of hoards from "
        "one period is itself a sign of troubled times. Hoards may hold coins, precious metal, tools or, more "
        "rarely, pottery and glass; votive hoards, given up for good to the gods, are another matter. Because the "
        "objects in a hoard were gathered at about the same time, they help to date one another. A hoard sold "
        "through dealers, however, may have gained stray pieces on the way and must be read with care.",
  strategy="Stores hidden where no thief will look add gold and make the city harder to rob or spy on.",
  icon='A flat stone lifted from a pit in the ground, a bundle of tools and dried meat wrapped in hide inside.')

# ------------------------------------------------------------------ Axe Making (column 10)
B(key='HZ_AXE_MAKERS_BENCH', name="Axe Maker's Bench", tech='TECH_AXE_MAKING', adv='ADVISOR_ECONOMY',
  eff=[('YieldChanges', yields(0, 2)), ('CommerceChanges', commerce(1)),
       ('UnitCombatProdModifiers', ucombat_prod([('UNITCOMBAT_MELEE', 10)]))],
  flav=[('PRODUCTION', 4), ('MILITARY', 1)],
  summary='+2 production, +1 gold, +10 percent production of melee units',
  pedia="The hand axe is the longest-used tool in human history. Almond-shaped, pointed at one end and worked on "
        "both faces, it was knapped from flint, chert or other stone by striking flakes off a larger piece with a "
        "hammer of stone. Homo erectus and other early humans made hand axes from about 1.6 million years ago "
        "until about 100,000 years ago, across Africa, Europe and Asia. Their uses are still argued over: most "
        "researchers think they were chiefly for cutting, and wear on the hand axes of Boxgrove in England, "
        "480,000 years old, shows butchery of animals, but others have called them the Swiss Army knife of the "
        "Stone Age, and some think a fine, symmetrical axe also showed off the skill of its maker. When John "
        "Frere published a drawing of one in 1800 they had long been taken for thunderstones fallen from the "
        "sky.",
  strategy="A bench where axes are knapped from good stone adds production and a little gold and speeds melee units.",
  icon='An almond-shaped flint hand axe on a log bench beside a hammer stone and a scatter of flakes.')

# ------------------------------------------------------------------ Portable Shelters (column 10)
B(key='HZ_TENT_MAKER', name='Tent Maker', tech='TECH_PORTABLE_SHELTERS', adv='ADVISOR_GROWTH',
  eff=[('iHealth', 1), ('iHappiness', 1), ('YieldChanges', yields(0, 1))],
  flav=[('GROWTH', 3), ('PRODUCTION', 1)],
  summary='+1 health, +1 happiness, +1 production',
  pedia="A people who follow the herds need a house they can carry. The tipi of the North American Plains, a word "
        "taken into English from the Dakota and Lakota languages, is a cone of twelve to fifteen or more long "
        "poles tied at the top and spread at the base in a circle, covered with buffalo hides sewn together and "
        "pegged to the ground. Two smoke flaps at the top, set against the wind, draw the smoke of the fire "
        "inside, and a lining hung on the poles keeps out the winter cold; the tent is warm in winter, cool in "
        "summer and dry in heavy rain. It was made to go up and come down quickly, so that camps could move with "
        "the bison, and when it was struck its poles became a travois, pulled first by dogs and later by horses, "
        "with the cover loaded on top.",
  strategy="A workshop for tents of sewn hides that can be packed and carried keeps people healthy and content and adds a little production.",
  icon='A cone tent of sewn hides on long poles, smoke flaps open at the top, on a grassy plain.')

# ------------------------------------------------------------------ Spear Making (column 10, need 2)
B(key='HZ_SPEAR_MAKER', name='Spear Maker', tech='TECH_SPEAR_MAKING', adv='ADVISOR_MILITARY',
  eff=[('YieldChanges', yields(1, 2)),
       ('UnitCombatProdModifiers', ucombat_prod([('UNITCOMBAT_MELEE', 10), ('UNITCOMBAT_HUNTER', 10)]))],
  flav=[('PRODUCTION', 3), ('MILITARY', 3)],
  summary='+1 food, +2 production, +10 percent production of melee units and hunters',
  pedia="The spear is among the oldest and most widespread of all tools: a shaft, usually of wood, with a point "
        "that may be no more than the sharpened and fire-hardened end of the shaft, or a head of bone, flint or "
        "obsidian fastened to it. Wooden spears from Clacton in England and Schoningen in Germany show that "
        "people hunted with them at least 400,000 years ago, at Schoningen probably for horses, and a spear made "
        "by Neanderthals some 120,000 years ago was found at Lehringen in Germany with the butchered skeleton of a "
        "straight-tusked elephant. From about 200,000 BC people made carefully flaked stone heads and fixed them "
        "to the shaft with gum or resin, or with bindings of sinew, leather or plant fibre, and they made "
        "different spears for throwing and for thrusting. Even western chimpanzees in Senegal have been seen "
        "sharpening sticks with their teeth to hunt small animals.",
  strategy="A spear maker's yard adds food and production and speeds spearmen and hunters.",
  icon='A long sharpened wooden shaft held over glowing embers to harden its point, a bundle of shafts beside it.')

B(key='HZ_KATHU_PAN', name='Kathu Pan', kind='WW', tech='TECH_SPEAR_MAKING', adv='ADVISOR_MILITARY',
  eff=[('iHappiness', 2), ('YieldChanges', yields(3, 3)), ('CommerceChanges', commerce(0, 1, 2)),
       ('UnitCombatFreeExperiences', ucombat_xp([('UNITCOMBAT_MELEE', 2), ('UNITCOMBAT_HUNTER', 2)]))],
  gp=('UNIT_GREAT_HUNTER', 2), flav=[('MILITARY', 4), ('PRODUCTION', 3), ('GROWTH', 2)],
  summary='+3 food, +3 production, +1 research, +2 culture, +2 happiness, +2 experience for melee units and '
          'hunters, Great Hunter 2',
  pedia="Kathu Pan lies outside the mining town of Kathu in the Northern Cape of South Africa, where sinkholes in "
        "a dry pan have kept deep layers of Stone Age tools. At the place called Kathu Pan 1, a layer dated by "
        "several methods to about 500,000 years ago holds blades and points struck from prepared cores, made "
        "long before our own species existed; below it lie older layers with well-made handaxes. Peter Beaumont "
        "excavated them between 1979 and 1982. In 2012 Jayne Wilkins and her colleagues published in Science "
        "their study of the wear on these points, compared with copies used in experiments, and argued that they "
        "had been hafted on wooden shafts as spear tips, 200,000 years earlier than such weapons were thought to "
        "have appeared. If they are right, the first stone-tipped spears were made by Homo heidelbergensis, who "
        "may have used them in planned, shared hunts of large game, as modern foragers do.",
  strategy="The oldest known stone spear points: food, production, culture, happiness, Great Hunters and "
           "experienced spearmen and hunters.",
  icon='A broad leaf-shaped stone point bound to the end of a wooden shaft, on red Kalahari sand.',
  splash='A dry pan in the red Kalahari scrub under a huge sky, a sinkhole opening in the pale crust; early '
         'humans of heavy build, Homo heidelbergensis, binding stone points to long wooden shafts and setting out '
         'together towards a distant herd of large antelope; handaxes lying on the ground.')

# ------------------------------------------------------------------ Tattoos (column 10)
B(key='HZ_INITIATION_LODGE', obs=('TECH_TRANSHUMANISM', None, []), name='Initiation Lodge', tech='TECH_TATTOOS', adv='ADVISOR_CULTURE',
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(0, 0, 2)), ('iExperience', 1)],
  props=[('EDUCATION', 1)], flav=[('CULTURE', 4), ('MILITARY', 1)],
  summary='+1 happiness, +2 culture, +1 experience for new units, education 1',
  pedia="A rite of passage is the ceremony that marks a person's move from one group of society into another, as "
        "from child to adult. The French ethnographer Arnold van Gennep, who coined the term in 1909, likened a "
        "society to a house divided into rooms and corridors, and found three phases in its rites: separation, "
        "when the person is cut away from the old place, often with a symbolic act such as the cutting of the "
        "hair; a time on the threshold between the two, neither one thing nor the other; and incorporation, when "
        "the person is received into the new group. Many peoples mark the passage on the body itself, so that it "
        "can be seen for life. The hunter-gatherers buried at the Grotte des Pigeons in Morocco some 15,000 years "
        "ago had mostly lost their upper front teeth, probably removed on coming of age.",
  strategy="A lodge where the young are taught and marked as adults adds culture, happiness, a little education "
           "and a little experience for new units.",
  icon='A young face marked with fresh lines of dark dots, a bone needle and a shell of soot beside it.')

# ------------------------------------------------------------------ Heat Treatment (column 11, need 2)
B(key='HZ_STONE_ROASTING_PIT', name='Stone Roasting Pit', tech='TECH_HEAT_TREATMENT', adv='ADVISOR_ECONOMY',
  eff=[('YieldChanges', yields(0, 2)), ('CommerceChanges', commerce(0, 1))],
  once=[('FLAMMABILITY', 2)], flav=[('PRODUCTION', 4), ('SCIENCE', 1)],
  summary='+2 production, +1 research, flammability 2 (once)',
  pedia="Some good tool stones are hard to knap as they come from the ground. Silcrete, a rock formed where sand "
        "and gravel are cemented by silica and common in the dry lands of Africa and Australia, is one of them: "
        "unheated, it flakes badly. Buried under a fire and slowly baked, it changes its structure and flakes "
        "much more easily, and this may have been the first time people used fire to change a material. At "
        "Pinnacle Point in South Africa researchers found two kinds of silcrete tools made with this heat "
        "treatment between 60,000 and 80,000 years ago, and there are signs that the method may have been known "
        "as early as 164,000 years ago. In Europe it was in use about 25,000 years ago. In Australia Aboriginal "
        "people made tools of silcrete and traded it far from where it is found, as flint was traded in Europe.",
  strategy="A pit where tool stone is slowly baked under a fire adds production and a little research.",
  icon='Grey stone blocks half buried in glowing sand beneath a low fire, one block split to show a glossy face.')

B(key='HZ_PINNACLE_POINT', name='Pinnacle Point', kind='WW', tech='TECH_HEAT_TREATMENT', adv='ADVISOR_SCIENCE',
  gates=[('bWater', 1), ('iMinAreaSize', 10)],
  eff=[('iHealth', 2), ('iHappiness', 2), ('YieldChanges', yields(4, 2)), ('CommerceChanges', commerce(0, 2, 2))],
  gp=('UNIT_SCIENTIST', 1), props=[('EDUCATION', 3)], flav=[('GROWTH', 4), ('SCIENCE', 4)],
  summary='+4 food, +2 production, +2 research, +2 culture, +2 health, +2 happiness, Great Scientist 1, '
          'education 3; coastal',
  pedia="Pinnacle Point is a small headland just south of Mossel Bay on the southern coast of South Africa, cut "
        "with sea caves. First recorded by Jonathan Kaplan and Peter Nilssen in 1997 and excavated since 2000 by "
        "an international team led by Curtis Marean, the caves were lived in by people of the Middle Stone Age "
        "between about 170,000 and 40,000 years ago. Marean chose the coast on purpose: in the ice age, when "
        "Africa was cold and dry, the shore with its shellfish could have been a refuge. In the cave called 13B "
        "the team found the earliest known evidence of people living regularly on shellfish, with scraped and "
        "ground ochre; in the cave called 5-6 they found the oldest known evidence of stone heated in a fire to "
        "make it better for knapping. In 2024 the caves became part of a World Heritage Site.",
  strategy="Sea caves where people ate shellfish, used ochre and first baked their tool stone: food, production, "
           "research, culture, health, happiness and Great Scientists. Coastal cities only.",
  icon='A rocky headland with sea caves above breaking surf, a mussel shell and a glossy reddish blade in front.',
  splash='A rugged quartzite headland on a wild southern coast, sea caves high in the cliff above crashing surf; '
         'Middle Stone Age people on the rocks below gathering mussels and limpets in skin bags; in a cave mouth a '
         'small fire with blocks of stone buried in the hot sand beneath it, and a woman grinding red ochre.')

# ------------------------------------------------------------------ Signaling (column 11)
B(key='HZ_HILLTOP_BEACON', obs=('TECH_PLASTIC_ELECTRONICS', None, []), name='Hilltop Beacon', tech='TECH_HZ_SIGNALING', adv='ADVISOR_MILITARY',
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(0, 0, 0, 1)), ('iDefense', 15), ('iEspionageDefense', 20),
       ('iWarWearinessModifier', -10),
       ('UnitCombatFreeExperiences', ucombat_xp([('UNITCOMBAT_RECON', 2)]))],
  flav=[('MILITARY', 3), ('ESPIONAGE', 1)],
  summary='+1 happiness, +1 espionage, +15 percent defence, +20 percent espionage defence, -10 percent war weariness, +2 '
          'experience for recon units',
  pedia="For most of history a beacon was simply a fire laid ready on a hill or other high place and lit to warn "
        "that enemies were coming, so that the defenders could gather. Set in chains within sight of one another, "
        "beacons formed one of the oldest kinds of telegraph, passing the warning on from hill to hill. The "
        "ancient Greeks called them phryctoriae, and beacons appear more than once on the "
        "column of Trajan in Rome. Along the Great Wall of China sentinels sent signals down long chains of "
        "towers with smoke by day and flame by night. The Brecon Beacons of Wales are named after fires that "
        "warned of English raiders, Elizabethan England lit its beacons against the Spanish Armada, and many an "
        "English hill is still called Beacon Hill after the fire that once stood on it.",
  strategy="A watch fire ready on the hill warns of raiders: defence, safety from spies, calmer people in war "
           "and better scouts.",
  icon='A tall stack of dry wood on a bare hilltop, a watcher beside it with a burning torch, valley below.')

# ------------------------------------------------------------------ Spearfishing (column 11)
B(key='HZ_LEPENSKI_VIR', name='Lepenski Vir', kind='WW', tech='TECH_SPEARFISHING', adv='ADVISOR_CULTURE',
  gates=[('bRiver', 1)],
  eff=[('iHappiness', 2), ('iHealth', 1), ('YieldChanges', yields(4)), ('CommerceChanges', commerce(1, 0, 6)),
       ('CommerceChangeDoubleTimes', commerce(0, 0, 1000))],
  gp=('UNIT_ARTIST', 3), props=[('TOURISM', 3)], flav=[('CULTURE', 6), ('GROWTH', 3)],
  summary='+4 food, +6 culture, +1 gold, +2 happiness, +1 health, Great Artist 3, tourism 3; river city',
  pedia="Lepenski Vir lies on the right bank of the Danube in the Iron Gates gorge of eastern Serbia, where a "
        "rocky cape makes whirlpools rich in fish. Fishing hunter-gatherers first settled the low terrace between "
        "about 9500 and 7200 BC. Between about 6300 and 6000 BC they built a village of unique trapezoidal "
        "houses, all laid out to one geometric pattern around their hearths, and carved stone sculptures of "
        "heads with human faces and fish-like features, among the earliest monumental sacred art in Europe. In "
        "the same centuries the hunter-gatherers of the gorge mixed with the first farmers coming from Anatolia, "
        "as a study of ancient DNA published in 2018 has shown. Dragoslav Srejovic began to excavate in 1965; "
        "when the Iron Gate dam was built, the whole site was moved 29.7 metres higher before the river rose, "
        "and the excavations ended in 1971.",
  strategy="A village of fishers and sculptors on the great river: food, much culture, happiness, health, Great "
           "Artists and visitors. River cities only.",
  icon='A round stone head with bulging fish-like eyes and a down-turned mouth, on a river bank.',
  splash='A broad river rushing through a steep forested gorge, whirlpools around a rocky cape; on a low terrace '
         'a village of trapezoid huts with plastered floors and stone-lined hearths; a large egg-shaped stone '
         'sculpture with a fish-like human face beside a hearth; fishers in dugouts spearing fish in the eddies.')

# ------------------------------------------------------------------ Stone Building (column 11)
B(key='HZ_DRYSTONE_BUILDER', name='Drystone Builder', tech='TECH_STONE_BUILDING', adv='ADVISOR_ECONOMY',
  eff=[('YieldChanges', yields(0, 2)), ('CommerceChanges', commerce(0, 0, 1)), ('iDefense', 10)],
  flav=[('PRODUCTION', 4), ('MILITARY', 1)],
  summary='+2 production, +1 culture, +10 percent defence',
  pedia="Dry stone building raises walls and houses from stones alone, with no mortar: the builder chooses each "
        "stone so that it locks with its neighbours, and that interlocking binds the wall. Some of the "
        "oldest dry stone work in north-western Europe is Neolithic. In County Mayo in Ireland a whole system of "
        "fields walled in dry stone and later buried under the peat has been carbon-dated to about 3800 BC, close "
        "in age to the dry stone village of Skara Brae and the chambered cairns of Scotland. Much later Great "
        "Zimbabwe was built the same way. The craft lives on wherever stones are plentiful or hedges will not "
        "grow, in many thousands of kilometres of field walls in the uplands of Britain and Ireland and in the "
        "terraces of the Mediterranean, and in 2018 dry stone walling was inscribed by UNESCO as part of the "
        "intangible cultural heritage of humanity.",
  strategy="Builders who fit stones without mortar add production, a little culture and stronger walls.",
  icon='Hands setting a flat stone on a curving dry stone wall, no mortar, a pile of field stones below.')

# ------------------------------------------------------------------ Atlatl Making (column 12)
B(key='HZ_DART_RANGE', name='Dart Range', tech='TECH_ATLATL_MAKING', adv='ADVISOR_MILITARY',
  eff=[('iHappiness', 1), ('YieldChanges', yields(1, 1)),
       ('UnitCombatFreeExperiences', ucombat_xp([('UNITCOMBAT_THROWING', 3), ('UNITCOMBAT_HUNTER', 1)]))],
  flav=[('MILITARY', 3), ('GROWTH', 1)],
  summary='+1 food, +1 production, +1 happiness, +3 experience for throwing units, +1 for hunters',
  pedia="A spear-thrower is a lever, usually about as long as the user's forearm or arm, with a cup or a spur at "
        "the end that holds the butt of a long dart. It lengthens the throwing arm and can "
        "send a dart off at more than 150 kilometres an hour. It is believed to have been used since the Upper "
        "Palaeolithic, around 30,000 years ago, and most of the dated European finds come from the Magdalenian at "
        "the end of that age. Records of hunting peoples give a range of about 27 to 46 metres, but it is most "
        "accurate at twenty metres or less, and its long darts had to suit the thrower: a "
        "weapon that rewards long practice. Aboriginal hunters in Australia still use the woomera, Yup'ik hunters "
        "near the mouth of the Yukon still take seals with it, and since 1987 a World Atlatl Association has held "
        "contests in distance and accuracy.",
  strategy="A range where darts are thrown at marks adds food, production and happiness and trains throwers.",
  icon='A hunter hurling a long dart with a hooked spear-thrower at a bundle of grass set on a pole.')

# ------------------------------------------------------------------ Slash-and-Burn (column 12)
B(key='HZ_SWIDDEN_FIELD', name='Swidden Field', tech='TECH_SLASH_AND_BURN', adv='ADVISOR_GROWTH',
  gates=[('PrereqOrFeature', features(['FEATURE_FOREST', 'FEATURE_JUNGLE']))],
  eff=[('YieldChanges', yields(3, 1))],
  once=[('FLAMMABILITY', 3)], flav=[('GROWTH', 5)],
  summary='+3 food, +1 production, flammability 3 (once); needs forest or jungle near the city',
  pedia="A swidden is a field cleared by cutting and burning a patch of forest. The trees and bushes are cut "
        "months ahead and left to dry, then burned in the dry season, and the ash makes a layer rich in nutrients "
        "that feeds the soil and for a while keeps weeds and pests away; the crop goes in with the next rains. "
        "After three to five years the soil tires and weeds return, so the family moves on and clears another "
        "plot, leaving the old one to grow back for five to more than twenty years. Hunter-gatherers had already "
        "burned clearings to draw game and favour useful plants, and since Neolithic times farmers whose land was "
        "covered by forest have cleared it this way. Some 200 to 300 million people still farm by slash and burn, "
        "which is sustainable where people are few but strips the forests where they are many.",
  strategy="Fields burned out of the forest add food and a little production; needs forest or jungle near the "
           "city.",
  icon='A clearing of black ash and charred stumps in a green forest, young crops sprouting, smoke rising.')

# ------------------------------------------------------------------ Obsidian Weapons (column 13)
B(key='HZ_OBSIDIAN_WORKSHOP', name='Obsidian Workshop', tech='TECH_OBSIDIAN_WEAPONS', adv='ADVISOR_MILITARY',
  gates=[('PrereqBonuses', bonuses(['BONUS_OBSIDIAN']))],
  eff=[('YieldChanges', yields(0, 2)), ('CommerceChanges', commerce(2)),
       ('UnitCombatProdModifiers', ucombat_prod([('UNITCOMBAT_MELEE', 15)]))],
  flav=[('PRODUCTION', 3), ('MILITARY', 3)],
  summary='+2 production, +2 gold, +15 percent production of melee units; needs Obsidian',
  pedia="Obsidian is volcanic glass. Hard, brittle and without grain, it breaks with very sharp edges; a "
        "well-made obsidian blade can be many times sharper than a steel surgical scalpel, and some surgeons use "
        "them. People worked it from very early times: the first known use is at Kariandusi in Kenya and other "
        "sites of the Acheulean, dated to about 700,000 BC. It became common in Europe by the Upper "
        "Palaeolithic and was carried far in the Neolithic, when the volcanoes of central Anatolia were among the "
        "chief sources of the Near East, and blades from Lipari reached Sicily, the Po valley and Croatia. Every "
        "volcano gives an obsidian of its own chemistry, so archaeologists can trace a blade to its source. In "
        "Mesoamerica obsidian edged the macuahuitl, a wooden sword lined with blades.",
  strategy="A workshop for blades of volcanic glass adds production and gold and speeds melee units; needs "
           "Obsidian.",
  icon='A black glassy obsidian core and long razor-thin blades fanned out on a mat.')

# ------------------------------------------------------------------ Chiefdom (column 14, need 2)
B(key='HZ_CHIEFS_STOREHOUSE', name="Chief's Storehouse", tech='TECH_CHIEFDOM', adv='ADVISOR_GROWTH',
  eff=[('YieldChanges', yields(2)), ('CommerceChanges', commerce(2, 0, 1)), ('iFoodKept', 15)],
  flav=[('GROWTH', 4), ('GOLD', 2)],
  summary='+2 food, +2 gold, +1 culture, keeps 15 percent of food on growth',
  pedia="In the scheme of the anthropologist Elman Service, band, tribe, chiefdom and state, the chiefdom stands "
        "between tribe and state, and Service defined it as a redistribution society with a permanent central "
        "agency of coordination. The chief, he argued, rose to manage the farming surplus: communities that "
        "specialised in different produce sent it to the centre, and the chief handed it out again where it was "
        "needed. Timothy Earle, re-studying the Hawaiian chiefdoms that Service had used as his example, found the "
        "communities largely self-sufficient: what the chiefs handed out were prestige goods that kept their "
        "followers loyal. In the larger chiefdoms most of the tribute passed up the line was used by the nobles "
        "themselves, who gave back only token gifts of food and goods. Whether it fed the people or the chief's "
        "household, the store at the centre was where a chiefdom's wealth came together.",
  strategy="A store where the chief gathers tribute and gives it out again adds food, gold and culture and keeps "
           "food when the city grows.",
  icon='A raised storehouse on posts heaped with baskets of yams and grain, a carved staff at the door.')

B(key='HZ_ASSEMBLY_OF_CHIEFS', name='Assembly of Chiefs', kind='NW', tech='TECH_CHIEFDOM',
  adv='ADVISOR_CULTURE',
  eff=[('iHappiness', 2), ('YieldChanges', yields(0, 2)), ('CommerceChanges', commerce(2, 0, 4)),
       ('iMaintenanceModifier', -10), ('iWarWearinessModifier', -15)],
  props=[('CRIME', -10)], flav=[('CULTURE', 4), ('GOLD', 2), ('MILITARY', 1)],
  summary='+2 production, +2 gold, +4 culture, +2 happiness, -10 percent maintenance, -15 percent war weariness, '
          'crime -10 in this city',
  pedia="The anthropologist Robert Carneiro gave the shortest definition of a chiefdom: an autonomous political "
        "unit made up of a number of villages or communities under the permanent control of a paramount chief. "
        "In the larger chiefdoms power ran in two or three tiers. Under the paramount stood lesser chiefs, each "
        "over his own territory or people, who collected tribute from the communities near them and passed it up "
        "the line; the paramount's hold on the whole rested on keeping that flow of tribute large enough. In "
        "return the nobles performed the rituals that only they could perform and made gifts of food and goods. "
        "Rank in a chiefdom was inherited, not won as a Big Man's standing was won among tribes, and inequality ran "
        "through it: the ancient Hawaiian chiefdoms had as many as four inherited classes, and a single lineage "
        "ruled over all.",
  strategy="Once in a nation, the gathering of the lesser chiefs under the paramount one: culture, gold, "
           "production, happiness, order and lower upkeep in its city.",
  icon='A carved wooden stool on a woven mat, a red and yellow feathered cloak draped over it.',
  splash='A great open meeting ground under old shade trees, chiefs of many villages seated in a wide circle on carved '
         'stools and mats, feathered cloaks and staffs of office, a speaker standing in the middle, smoke from cooking fires beyond.')

# ------------------------------------------------------------------ Outrigger Canoes (column 14)
B(key='HZ_SENNIT_BRAIDER', name='Sennit Braider', tech='TECH_HZ_OUTRIGGER_CANOES', adv='ADVISOR_ECONOMY',
  gates=[('bWater', 1)],
  eff=[('YieldChanges', yields(0, 2, 1)), ('CommerceChanges', commerce(2)),
       ('DomainProductionModifiers', domain_prod([('DOMAIN_SEA', 10)]))],
  flav=[('PRODUCTION', 3), ('GOLD', 2)],
  summary='+2 production, +1 commerce, +2 gold, +10 percent naval unit production; coastal',
  pedia="Sennit is cord made by plaiting fibres, and across Oceania it was one of the most needed of all "
        "materials. In Hawaii and throughout Polynesia it was braided from the fibres of coconut husks, and it "
        "bound together almost everything: the spars that join an outrigger float to the hull of a canoe, the "
        "stones of war clubs to their handles, and the frames of houses. In Samoa, where it is called afa, the "
        "writer and artist Robert Gibbings watched it being made in 1946 and found its braiding a constant "
        "occupation of the villages, so much of it was needed. A chief told him that in his country only a few men "
        "could make nails, but in Samoa everyone could. Fishermen showed him a sennit noose for catching sharks "
        "that was five years old and as good as new. Tonga calls it kafa and Fiji magimagi.",
  strategy="Braiding coconut fibre into cord for lashing canoes adds production and trade and speeds ships; "
           "coastal cities only.",
  icon='Hands braiding brown coconut fibre into a long cord, coils of it beside an outrigger boom.')

# ------------------------------------------------------------------ Slavery (column 15, need 2)
B(key='HZ_RANSOM_HUT', name='Ransom Hut', tech='TECH_SLAVERY', adv='ADVISOR_ECONOMY',
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(3, 0, 0, 2)), ('iWarWearinessModifier', -10)],
  flav=[('GOLD', 3), ('ESPIONAGE', 1)],
  summary='+3 gold, +2 espionage, +1 happiness, -10 percent war weariness',
  pedia="The word ransom comes through Old French from the Latin redemptio, buying back: the price paid to free "
        "a captive, and the custom of holding one until it is paid. Where captives are taken in raids, a living "
        "prisoner whose kin will pay for him is worth more than a dead one, and that simple sum could spare a "
        "life. How far back the custom goes cannot be known, since it leaves nothing for the archaeologist to "
        "find; the written record begins with cases such as that of Julius Caesar, held by pirates "
        "until fifty talents were paid. In the Middle Ages ransom became a rule of war among knights, and it may "
        "even have helped heraldry to grow, since a coat of arms told the enemy who was worth sparing. At its "
        "worst the custom was plain extortion, as when Pizarro took a room full of gold for the Inca Atahualpa "
        "and had him killed all the same.",
  strategy="Where captives are bought back by their own people: gold, espionage, kin brought home and less "
           "weariness in war.",
  icon='A hut doorway where a bundle of goods is exchanged for a bound captive.')

B(key='HZ_HOSTAGE_EXCHANGE', name='Hostage Exchange', kind='NW', tech='TECH_SLAVERY', adv='ADVISOR_ECONOMY',
  eff=[('iHappiness', 2), ('iTradeRoutes', 1), ('CommerceChanges', commerce(3, 0, 2, 3)),
       ('iEspionageDefense', 25), ('iWarWearinessModifier', -20)],
  flav=[('GOLD', 3), ('ESPIONAGE', 3)],
  summary='+1 trade route, +3 gold, +2 culture, +3 espionage, +2 happiness, +25 percent espionage defence, '
          '-20 percent war weariness',
  pedia="The giving of hostages is an old custom wherever two sides had to trust each other, though, like ransom, it "
        "leaves nothing in the ground and its beginnings are unknown. A "
        "promise between enemies could be secured with people: one side handed over members of its own leading "
        "families to the other, or both sides exchanged them, as a pledge of good faith. If the promise was broken, the hostage could be punished or even killed. The Romans took the "
        "sons of tributary princes and educated them at Rome, holding them as security for their peoples' "
        "loyalty, and the Irish High King Niall was called Niall of "
        "the Nine Hostages because he held nine petty kings in this way. The last hostages given between European "
        "states were two British lords sent to France after the Treaty of Aix-la-Chapelle in 1748, and in 1979 "
        "the United Nations adopted a convention against the taking of hostages.",
  strategy="Once in a nation, children of leading families sent to live among a neighbour as pledges of peace: "
           "trade, gold, culture, espionage, happiness and calmer wars.",
  icon='Two groups facing each other across a stream, each leading a child forward by the hand.',
  splash='Two bands of people meeting at a shallow river ford under a grey sky, elders on each bank, a few young people '
         'crossing the water between them as pledges, gifts of hides and shell strings laid on the stones.')

# ------------------------------------------------------------------ Warfare (column 15)
B(key='HZ_WEAPON_STORE', name='Weapon Store', tech='TECH_WARFARE', adv='ADVISOR_MILITARY',
  eff=[('YieldChanges', yields(0, 3)), ('iDefense', 15), ('iMilitaryProductionModifier', 10),
       ('UnitCombatFreeExperiences', ucombat_xp([('UNITCOMBAT_MELEE', 2)])),
       ('UnitCombatProdModifiers', ucombat_prod([('UNITCOMBAT_MELEE', 15), ('UNITCOMBAT_SIEGE', 15)]))],
  flav=[('MILITARY', 4), ('PRODUCTION', 2)],
  summary='+3 production, +15 percent defence, +10 percent military production, +2 experience and +15 percent '
          'production for melee units, +15 percent production of siege units',
  pedia="How old war is remains argued over. The anthropologist Raymond Kelly thought the earliest hunters lived "
        "too thinly spread to fight, and that violence between parties armed with throwing spears was too "
        "costly to risk. The bones tell of a later change. In the cemetery of Jebel Sahaba in far northern Sudan, "
        "some 13,000 to 14,000 years old, 24 of 59 skeletons have stone projectile points lodged in them, at a "
        "time when a changing Nile was destroying the people's food supply. At Nataruk in Kenya, about 10,000 "
        "years ago, people died with obsidian bladelets embedded in their bones. Mesolithic cave art in eastern "
        "Spain shows groups of archers fighting one another, and the bow, which let an attacker strike from a "
        "distance, seems to have been the chief weapon of early war, with the mace and the sling. In Neolithic "
        "Europe some farming villages built palisades and other defences.",
  strategy="A guarded store of clubs, spears and shields adds production and defence and readies the city's "
           "warriors, above all melee and siege units.",
  icon='A rack of clubs, spears and a hide shield inside a palisaded hut.')

# ------------------------------------------------------------------ Feline Domestication (column 16)
B(key='HZ_SHILLOUROKAMBOS', name='Shillourokambos', kind='WW', tech='TECH_FELINE_DOMESTICATION',
  adv='ADVISOR_GROWTH',
  gates=[('PrereqOrBuildings', blist(STORE_LINE))],
  eff=[('iHealth', 3), ('iHappiness', 3), ('YieldChanges', yields(4, 2)), ('CommerceChanges', commerce(3, 3, 4)),
       ('iFoodKept', 25)],
  props=[('DISEASE', -5)], flav=[('GROWTH', 6), ('CULTURE', 2)],
  summary='+4 food, +2 production, +3 gold, +3 research, +4 culture, +3 health, +3 happiness, keeps 25 percent of '
          'food on growth, disease -5; needs a Storage Pit (or Granary)',
  pedia="Shillourokambos is an early Neolithic site on a low plateau near Parekklisia, east of Limassol in "
        "southern Cyprus, lived in from the end of the ninth millennium BC into the second half of the eighth. Its "
        "first settlers built round huts of wattle and daub, dug wells, penned cattle and brought blades of "
        "obsidian over the sea from Anatolia. French archaeologists led by Jean-Denis Vigne found a "
        "grave there, about 9,500 years old, in which a person had been laid close beside a cat about eight months "
        "old. The cat was large and much like an African wildcat rather than a modern house cat, but the burial "
        "showed a bond between people and cats thousands of years older than the house cats painted in Egypt, "
        "which had been taken for the first.",
  strategy="The grave of the oldest known companion cat: food, production, gold, research, culture, health, "
           "happiness and well-guarded stores. Needs a Storage Pit or Granary.",
  icon='A sleek tabby wildcat sitting on a round stone hut wall beside a clay grain bin.',
  splash='An early Neolithic village of round wattle-and-daub huts on a low plateau above the blue sea of Cyprus; '
         'baskets of grain and a stone-lined pit store; a large striped wildcat stalking a mouse among the grain '
         'bins while villagers work; cattle in a fenced pen and a well in the foreground.')

# ------------------------------------------------------------------ Mysticism (column 17)
B(key='HZ_TRANCE_DANCE_CIRCLE', name='Trance Dance Circle', tech='TECH_MYSTICISM', adv='ADVISOR_RELIGION',
  eff=[('iHappiness', 2), ('CommerceChanges', commerce(0, 0, 4))],
  gp=('UNIT_PROPHET', 1), flav=[('RELIGION', 4), ('CULTURE', 3)],
  summary='+4 culture, +2 happiness, Great Prophet 1',
  pedia="One of the most important rituals of the San peoples of southern Africa is the great dance, or trance "
        "dance. It is danced in a circle: the women clap and sing while the men dance in rhythm, and in the dance "
        "the shamans enter trance to reach the spirit world. The eland is often their power animal, and its fat "
        "is used in initiations and other rites. Researchers who study altered states of mind have argued that "
        "rhythmic dancing and music can bring on visions of zigzags, dots and grids, then familiar shapes, and at "
        "last the feeling of changing into an animal, and they read some of the region's rock art, with its "
        "figures part human and part animal, in this light. Paintings in the Drakensberg thought to be some "
        "3,000 years old may be religious. San beliefs are poorly recorded, much having changed through contact "
        "with Christianity.",
  strategy="A dance ground where shamans enter trance adds culture, happiness and Great "
           "Prophets.",
  icon='Dancers with bent bodies and raised arms circling a fire at night, clapping women seated around it.')

# ------------------------------------------------------------------ Megafauna Domestication (column 18, need 2)
B(key='HZ_FODDER_STORE', name='Fodder Store', tech='TECH_MEGAFAUNA_DOMESTICATION', adv='ADVISOR_GROWTH',
  eff=[('iHealth', 1), ('YieldChanges', yields(2, 2)),
       ('UnitCombatProdModifiers', ucombat_prod([('UNITCOMBAT_MOUNTED', 10)]))],
  flav=[('GROWTH', 3), ('MILITARY', 2)],
  summary='+2 food, +2 production, +1 health, +10 percent production of mounted units',
  pedia="Fodder is food that is brought to domestic animals, as opposed to forage, which they find for "
        "themselves. Its oldest forms are the simplest: freshly cut grass and other plants, leaves of certain "
        "trees, and tree-hay, the young shoots of pollarded trees cut and stacked to dry; then hay and straw, "
        "and grain, which can also feed people, so that every sheaf given to the beasts is a choice. A herd that "
        "is fed through the winter or kept near the settlement needs a great store of it, and the larger the "
        "animal, the larger the store. The war elephants of later history weighed three to five tonnes each, "
        "and feeding such beasts is the first task of anyone who would master them.",
  strategy="Stacks of cut branches, hay and grain to feed the great riding beasts add food, production and health "
           "and speed mounted units.",
  icon='A tall conical stack of hay and cut leafy branches on a pole frame, bundles of tree-hay drying on a rack.')

B(key='HZ_BEAST_MASTERS_LODGE', name="Beast Masters' Lodge", kind='NW', tech='TECH_MEGAFAUNA_DOMESTICATION',
  adv='ADVISOR_MILITARY',
  eff=[('iHappiness', 2), ('YieldChanges', yields(1, 4)), ('CommerceChanges', commerce(0, 0, 3)),
       ('UnitCombatFreeExperiences', ucombat_xp([('UNITCOMBAT_MOUNTED', 3)])),
       ('UnitCombatProdModifiers', ucombat_prod([('UNITCOMBAT_MOUNTED', 25)]))],
  gp=('UNIT_GREAT_HUNTER', 2), flav=[('MILITARY', 4), ('PRODUCTION', 2)],
  summary='+1 food, +4 production, +3 culture, +2 happiness, +3 experience and +25 percent production for mounted '
          'units, Great Hunter 2 (this city)',
  pedia="The naturalist Alfred Russel Wallace wrote in 1876 of the great beasts of the past as the hugest, "
        "fiercest and strangest forms. In the late Pleistocene, mostly from about 50,000 years ago, most of them "
        "died out, among them four in five of all mammals heavier than a tonne; people and a changing climate are "
        "both blamed, in proportions still argued over. No evidence is known that anyone ever tamed or rode a mammoth. "
        "Two great animals were mastered in later times. The reindeer, the only deer herded on a large scale, has "
        "given food, clothing and shelter to the peoples of the Arctic since prehistory. The elephant was trained "
        "and guided by its handler, the mahout; India used it in war by the sixth century BC, and Alexander met "
        "it at Gaugamela and on the Hydaspes. This lodge imagines such masters at work on the beasts of an "
        "earlier age.",
  strategy="Once in a nation, the lodge of those who tame and ride the great beasts: production, culture, "
           "happiness, Great Hunters and seasoned, quickly raised mounted units in its city.",
  icon='A rider with a goad sitting on the neck of a great tusked beast before a long timber lodge.',
  splash='A long timber lodge at the edge of a cold steppe, great tusked beasts and their keepers in a fenced yard '
         'before it, a herder with a goad leading one to water, snowy mountains far off.')


# ====================================================================================== WRITE
def main():
    X.write_all(sys.modules[__name__])
    X.report(sys.modules[__name__])


if __name__ == '__main__':
    sys.modules.setdefault('gen_fp', sys.modules[__name__])
    main()
