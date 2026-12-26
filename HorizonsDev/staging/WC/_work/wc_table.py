# -*- coding: utf-8 -*-
"""Batch WC (round 8 "Crescendo"): twenty-four native cultures the mod lacks.

THE table of the batch: every name, number and text. gen_wc.py writes all XML from it; verify_wc.py checks it.
Each culture is built exactly as the live cultures of Modules\\Cultures are (template: BUILDING_CULTURE_MAORI /
BONUS_MAORI / UNITCOMBAT_CULTURE_MAORI / its culture unit): a world-unique culture wonder that needs the region
buildings C_AC_ + C_L_ of its region, a technology and a map resource in the city's radius, gives +1 culture and
one copy of the culture resource; the resource gates one culture unit (a deep copy of a live culture unit of the
same role, see 'clone').

Fields per culture:
  key        Type stem: BUILDING_HZ_CULTURE_<key>, BONUS_HZ_<key>, UNITCOMBAT_HZ_CULTURE_<key>
  people     display name of the people (bonus name; building / unit combat = "Culture (<people>)")
  bonus_name optional: the resource's name where the people's name is taken (city names Tiwanaku, Vijayanagara; civilization
             adjectives Majapahit, Shawnee)
  region     one of the 7 live regions (BUILDING_C_AC_<region> + BUILDING_C_L_<region>)
  model      the live culture of the same region and era whose build this copies (for the notes and the checker)
  tech       PrereqTech of the culture wonder (a live, enabled technology)
  vicinity   RawVicinityBonus (a live MAP resource)
  water      1 = bWater (coastal city), as live coastal cultures
  feat       '' | 'FOREST' | 'JUNGLE' | 'GRASS_PLAINS' ... (PrereqOrFeature / PrereqOrTerrain lists, as live)
  pedia      building pedia (the people)
  unit       dict: type, name, clone (live culture unit copied), art (live art define whose model is reused),
             tech (None = the clone's), pedia, help, art brief
  icon       art brief for the culture wonder icon (also the bonus and unit-combat button)
"""

FEATS = {
    '': [],
    'FOREST': [('F', 'FEATURE_FOREST_YOUNG'), ('F', 'FEATURE_FOREST'), ('F', 'FEATURE_FOREST_ANCIENT'), ('F', 'FEATURE_FOREST_BURNT')],
    'GRASS_PLAINS': [('T', 'TERRAIN_GRASSLAND'), ('T', 'TERRAIN_PLAINS')],
}

CULTURES = [
# ------------------------------------------------------------------------------------------------ Oceanian
dict(key='MAJAPAHIT', people='Majapahit', bonus_name='Majapahit Heritage', region='OCEANIAN', model='SUNDANESE', tech='TECH_VASSALAGE', vicinity='BONUS_RICE',
     water=1, feat='',
     pedia=("Majapahit was a Javanese kingdom founded by Raden Wijaya, who was crowned in 1293, with its royal capital at "
            "Trowulan in East Java. Under King Hayam Wuruk, who reigned from 1350 to 1389, and his chief minister Gajah Mada, "
            "Majapahit claimed overlordship over much of the archipelago through a web of tributary realms. Gajah Mada is "
            "remembered for the Palapa oath, his vow to take no rest until the islands were united under Majapahit. The court "
            "poet Mpu Prapanca described the kingdom, its capital and its royal progresses in the Desawarnana, or "
            "Nagarakretagama, composed in 1365. The kingdom faded in the fifteenth century and ended in 1527, when the "
            "Sultanate of Demak took its place; it is remembered in Indonesia as one of the great states of the archipelago's past."),
     icon=("The red-brick split gateway of Trowulan, two tall stepped halves with a gap between them, against a pale "
           "morning sky with green rice terraces below. Colours: brick red, rice green, soft gold."),
     unit=dict(type='UNIT_HZ_BHAYANGKARA_GUARD', name='Bhayangkara Guard', clone='UNIT_PETRA_GUARD',
               art='ART_DEF_UNIT_TARUMA_WARRIOR', tech=None,
               pedia=("The Bhayangkara was the palace guard of the Majapahit kings. Its most famous officer was the young "
                      "Gajah Mada, who led the guard when he brought King Jayanegara to safety during the Kuti rebellion of "
                      "1319 and helped him return to his throne, the start of a career that made him the kingdom's chief "
                      "minister. Indonesia's national police still use the name Bhayangkara."),
               help=("A city guard of the Medieval era: keeps order in the city and defends it. Trainable only with the "
                     "Majapahit culture resource."),
               brief=("A Javanese palace guard in a batik waist cloth and a fitted jacket, a kris in his sash and a long "
                      "spear upright in his hand, standing before a red-brick gate. Colours: brick red, deep indigo, gold."))),

dict(key='BUGIS', people='Bugis', region='OCEANIAN', model='TAGALOG', tech='TECH_NAVIGATION', vicinity='BONUS_PRIME_TIMBER',
     water=1, feat='',
     pedia=("The Bugis are a people of South Sulawesi in Indonesia, whose homeland lies around the lakes Tempe and "
            "Sidenreng; about six million people count themselves Bugis today. They wrote their language in Lontara, the "
            "script they share with their Makassarese neighbours, and recorded in it the South Sulawesi epic La Galigo. "
            "Bugis traders, sailors and settlers spread from Makassar across the western archipelago in search of wealth, "
            "rank and influence, and Bugis communities live in Malaysia and Singapore as well. The shipwrights of South "
            "Sulawesi built the trading vessels of the islands; by the early 1970s their pinisi-rigged ships formed what "
            "was then the largest commercial sailing fleet in the world."),
     icon=("A wooden South Sulawesi trading ship under tall sails, beached on a shore beside its shipwrights' timber "
           "stacks, a palm-leaf manuscript in Lontara script in the foreground. Colours: ironwood brown, sail cream, sea blue."),
     unit=dict(type='UNIT_HZ_PADEWAKANG', name='Padewakang', clone='UNIT_BILOG', art='ART_DEF_UNIT_BILOG', tech=None,
               pedia=("The padewakang was the long-distance sailing vessel of the Bugis, Makassarese and Mandar peoples of "
                      "South Sulawesi, of some 20 to 50 tons, with one or two tripod masts carrying sails of woven matting "
                      "and two quarter rudders. From the late sixteenth to the early twentieth century padewakang crews sailed "
                      "each season to the north coast of Australia, which they called Marege, to gather and cure sea "
                      "cucumbers for the Chinese market. Its hull form lived on in the palari, the hull of the later pinisi."),
               help=("A Medieval sailing vessel of the islands. Trainable only with the Bugis culture resource."),
               brief=("A broad wooden sailing boat with a high stern, a tripod mast and a large tilted sail of brown woven "
                      "matting, crossing a turquoise sea. Colours: dark wood, matting brown, turquoise."))),

dict(key='LAPITA', people='Lapita', region='OCEANIAN', model='BATEK', tech='TECH_POTTERY', vicinity='BONUS_FISH',
     water=1, feat='',
     pedia=("Lapita is the name archaeologists give to the seafaring people who settled Island Melanesia and the western "
            "Pacific between about 1600 and 500 BCE. They are known above all by their pottery, low-fired earthenware "
            "decorated by pressing toothed (dentate) stamps into the clay in intricate bands and faces. The culture takes its "
            "name from a site on the Fou&#233; peninsula of New Caledonia, excavated in 1952 by Edward Gifford and Richard "
            "Shutler. Lapita settlers reached Fiji, Tonga and Samoa about 1000 to 900 BCE, sailing into ocean no one had "
            "crossed before, and traded obsidian and other goods over long distances. They are the direct ancestors of the "
            "Polynesian peoples."),
     icon=("A round earthenware pot decorated with fine bands of tiny stamped dots forming a stylised face, set on a beach "
           "with an outrigger canoe drawn up behind it. Colours: terracotta, white lime inlay, lagoon blue."),
     unit=dict(type='UNIT_HZ_LAPITA_CANOE', name='Lapita Voyaging Canoe', clone='UNIT_CATAMARAN', art='ART_DEF_UNIT_OUTRIGGER',
               tech=None,
               pedia=("The Lapita colonists carried families, their animals, their crop plants and their pottery across open "
                      "sea to islands they could not see from the shore, reaching Fiji, Tonga and Samoa within a few centuries. "
                      "Their craft were outrigger boats, a technology that came with their ancestors from Island Southeast "
                      "Asia. Their descendants, the Polynesians, went on to settle the most remote islands on Earth."),
               help=("An early ocean-going exploration and transport vessel. Trainable only with the Lapita culture resource."),
               brief=("A double-hulled voyaging canoe under a crab-claw sail on the open Pacific, with people, a pig and "
                      "baskets aboard and a small island on the horizon. Colours: deep ocean blue, pandanus sail tan, wood brown."))),

# ------------------------------------------------------------------------------------------------ North American
dict(key='SHAWNEE', people='Shawnee', bonus_name='Shawnee Heritage', region='NORTH_AMERICAN', model='CHEROKEE', tech='TECH_DIPLOMACY', vicinity='BONUS_DEER',
     water=0, feat='FOREST',
     pedia=("The Shawnee are an Algonquian-speaking people whose homeland before contact was most likely centred in southern "
            "Ohio. In the seventeenth and eighteenth centuries Shawnee towns stood from Pennsylvania to Illinois and south to "
            "Georgia, and their language became a common tongue of trade among many nations. Shawnee leaders such as Blue "
            "Jacket fought to keep the Ohio country in the Northwest Indian War, and in the early nineteenth century "
            "Tecumseh and his brother Tenskwatawa, the Prophet, called the nations west of the Appalachians to unite against "
            "American expansion. Removed westward in the nineteenth century, the Shawnee today form three federally "
            "recognized tribes, all headquartered in Oklahoma: the Absentee-Shawnee Tribe, the Eastern Shawnee Tribe of "
            "Oklahoma and the Shawnee Tribe."),
     icon=("A Shawnee council house of bark and poles in an autumn oak forest, a belt of white and purple shell beads laid "
           "across the foreground. Colours: autumn gold, bark brown, shell purple."),
     unit=dict(type='UNIT_HZ_SHAWNEE_RIFLEMEN', name='Shawnee Riflemen', clone='UNIT_CHEROKEE_RIFLEMAN',
               art='ART_DEF_UNIT_CHEROKEE_RIFLEMAN_OSTENACO', tech=None,
               pedia=("In the wars for the Ohio country the warriors of the Shawnee and their allies fought with trade "
                      "muskets and rifles in the forests they knew. On 4 November 1791, near present-day Fort Recovery, Ohio, "
                      "a confederacy led by Little Turtle of the Miami, Blue Jacket of the Shawnee and Buckongahelas of the "
                      "Lenape routed the army of Arthur St. Clair: the largest victory Native nations ever won over a United "
                      "States army."),
               help=("Gunpowder infantry for forest warfare. Trainable only with the Shawnee culture resource."),
               brief=("A Shawnee warrior in a calico shirt, leggings and a feathered turban, kneeling behind a fallen tree "
                      "with a long rifle, autumn woods behind. Colours: calico red, leather brown, forest gold."))),

dict(key='MUSCOGEE', people='Muscogee', region='NORTH_AMERICAN', model='MISSISSIPPIAN', tech='TECH_CEREMONY', vicinity='BONUS_CORN',
     water=0, feat='',
     pedia=("The Muscogee, also called the Creek, are descendants of the Mississippian mound-building societies of the "
            "American Southeast. Their basic unit was the town, laid out around a plaza, a ball ground and a square "
            "ceremonial dance ground, and the Muscogee-speaking towns joined in a loose "
            "alliance known as the Creek Confederacy. Most Muscogee were forcibly "
            "removed to Indian Territory, now Oklahoma, in the 1830s. The Muscogee (Creek) Nation, headquartered in "
            "Okmulgee, Oklahoma, counted 100,000 citizens in 2023, and three Muscogee tribal towns are federally "
            "recognized tribes in their own right."),
     icon=("A Muscogee square ground at dusk: four open-sided brush arbors around a central fire, a tall ball-game pole "
           "beyond them and green corn in the field. Colours: firelight orange, corn green, dusk blue."),
     unit=dict(type='UNIT_HZ_STICKBALL_PLAYERS', name='Stickball Players', clone='UNIT_TESHUB_PRIEST',
               art='ART_DEF_UNIT_TESHUB_PRIEST', tech='TECH_ATHLETICS',
               pedia=("Stickball is the ball game of the Southeastern nations, among them the Muscogee, Cherokee, "
                      "Chickasaw, Choctaw, Seminole and Yuchi. Players carry one or two hickory sticks with small netted "
                      "pockets and race to strike a goal with a small leather ball. Elders arranged games between towns to "
                      "settle disputes without bloodshed, and a game was framed by ceremony: a ball dance the night before, "
                      "rites for the players, and a feast afterwards. Stickball is still played in tournaments across the "
                      "South."),
               help=("Entertainers: settle them in a city or stage games for culture and happiness. Trainable only with "
                     "the Muscogee culture resource."),
               brief=("Two stickball players in mid-leap, each holding a pair of hickory sticks with small netted pockets, "
                      "reaching for a small leather ball above them, a grass field and spectators behind. Colours: grass "
                      "green, hickory brown, red body paint."))),

dict(key='TLINGIT', people='Tlingit', region='NORTH_AMERICAN', model='HAIDA', tech='TECH_CARPENTRY', vicinity='BONUS_FISH',
     water=1, feat='FOREST',
     pedia=("The Tlingit culture grew up in the temperate rainforest of the coast of Southeast Alaska and its Alexander "
            "Archipelago. Tlingit society is divided into two halves, the Raven and the Eagle, and into clans that built "
            "great plank houses of cedar - clan houses - with carved poles that showed the clan and half of their makers. "
            "Tlingit weavers are among the masters of Chilkat weaving, one of the most complex weaving techniques in the "
            "world, in which a robe of mountain goat wool and yellow cedar bark can take a year to finish. In 1804 the "
            "Kiks.adi clan defended their fort at Sitka against the Russian-American Company. The Central Council of the "
            "Tlingit and Haida Indian Tribes is a federally recognized tribe today."),
     icon=("A Tlingit cedar clan house with a painted Raven crest on its front and a carved pole beside it, at the edge of "
           "a misty rainforest inlet. Colours: cedar red-brown, black and red formline paint, sea grey."),
     unit=dict(type='UNIT_HZ_TLINGIT_ARMORED_WARRIORS', name='Tlingit Armored Warriors', clone='UNIT_NOOTKA_CLUBMAN',
               art='ART_DEF_UNIT_NOOTKA_CLUBMAN', tech=None,
               pedia=("Tlingit and Haida warriors went into battle in armour of their own making: a tunic of wooden slats "
                      "or rods lashed together with sinew over a thick hide shirt, a wooden collar or visor that guarded the "
                      "face, and a heavy helmet carved from a single block of wood in the shape of a crest animal or a "
                      "scowling face. Pieces of this war gear survive in museums from New York to St. Petersburg, and "
                      "Tlingit carvers have made it again in our own time."),
               help=("Early heavy infantry. Trainable only with the Tlingit culture resource."),
               brief=("A Tlingit warrior in armour of lashed wooden slats over a hide tunic, a high wooden collar and a "
                      "carved wooden helmet shaped like a scowling face, holding a club. Colours: weathered wood, black and "
                      "red paint, hide tan."))),

dict(key='MIKMAQ', people="Mi'kmaq", region='NORTH_AMERICAN', model='HAIDA', tech='TECH_BARK_WORKING',
     vicinity='BONUS_SEA_LION_AND_SEAL', water=1, feat='',
     pedia=("The Mi'kmaq are a First Nation of Atlantic Canada. Their homeland, Mi'kma'ki, covers parts of the Maritime "
            "provinces and the Gaspe Peninsula and reaches into northeastern Maine; it was divided into seven districts "
            "under a Grand Council, the Sante' Mawio'mi. Moose was their most important game, and they also hunted seals "
            "and took fish and shellfish along the coast. Grand Chief Membertou was baptized in 1610 and allied his people "
            "with the French. Between 1725 and 1779 the Mi'kmaq and their neighbours signed Peace and Friendship Treaties with "
            "the British Crown; in 1999 the Supreme Court of Canada upheld their treaty right to hunt, fish and gather for a "
            "moderate livelihood."),
     icon=("A birchbark canoe drawn up on a rocky Atlantic shore beside a birchbark wigwam, a moose antler resting on the "
           "stones. Colours: birch white, spruce green, slate grey sea."),
     unit=dict(type='UNIT_HZ_MIKMAQ_MOOSE_HUNTERS', name="Mi'kmaq Moose Hunters", clone='UNIT_SEAL_HUNTER',
               art='ART_DEF_UNIT_SEAL_HUNTER', tech=None,
               pedia=("For the Mi'kmaq the moose was the most important animal of the hunt: it gave meat, hide for "
                      "clothing, cordage and material for tools. Hunters followed moose through the forests of Mi'kma'ki, "
                      "and on the coast the same families hunted seals and other sea mammals. In "
                      "1999 the Supreme Court of Canada confirmed that the treaties signed in the eighteenth century still "
                      "protect the right to hunt and fish."),
               help=("An early hunter: hunts animals for food and escorts explorers. Trainable only with the Mi'kmaq "
                     "culture resource."),
               brief=("A Mi'kmaq hunter on snowshoes in a snowy spruce forest, a bow over his shoulder, following moose "
                      "tracks. Colours: snow white, spruce green, moose-hide brown."))),

# ------------------------------------------------------------------------------------------------ South American
dict(key='TIWANAKU', people='Tiwanaku', bonus_name='Tiwanaku Heritage', region='SOUTH_AMERICAN', model='WARI', tech='TECH_IRRIGATION', vicinity='BONUS_POTATOES',
     water=0, feat='',
     pedia=("Tiwanaku was the capital of an Andean civilization near the southern shore of Lake Titicaca, in today's "
            "Bolivia, high on the Andean altiplano. The city grew from about 375 to 700 CE and was at its height "
            "around 500 to 600, covering some four square kilometres and housing perhaps 10,000 to 20,000 people; it was "
            "abandoned around 1000 to 1050. Its builders raised the terraced Akapana platform and the Kalasasaya courtyard "
            "and carved the Gateway of the Sun. Its farmers worked raised fields bounded by water-filled ditches that "
            "protected crops from frost, and llama caravans carried its goods across the highlands. Tiwanaku became a "
            "UNESCO World Heritage Site in 2000."),
     icon=("The Gateway of the Sun at Tiwanaku: a single carved stone gate with a frieze of small figures around a "
           "central staff-holding god, under a high clear Andean sky. Colours: andesite grey, sky blue, straw yellow."),
     unit=dict(type='UNIT_HZ_RAISED_FIELD_FARMERS', name='Raised-Field Farmers', clone='UNIT_RIVER_WORKER',
               art='ART_DEF_UNIT_RIVER_WORKER', tech='TECH_IRRIGATION',
               pedia=("Around Lake Titicaca the people of Tiwanaku farmed on raised fields: long beds of earth separated by "
                      "canals of water, a technique known as waru waru or suka kollus. The water stored the day's heat and "
                      "protected the potatoes and other crops on the beds from frost on the cold altiplano nights. The "
                      "archaeologists Alan Kolata and Oswaldo Rivera rediscovered the fields from 1978, and local farmers "
                      "have rebuilt and planted some of them since."),
               help=("Workers who build improvements. Trainable only with the Tiwanaku culture resource."),
               brief=("Andean farmers in woollen ponchos and knitted caps working long raised earth beds between "
                      "channels of shining water, potato plants on the beds and a snowy mountain behind. Colours: earth "
                      "brown, water silver, poncho red."))),

dict(key='MARAJOARA', people='Marajoara', region='SOUTH_AMERICAN', model='GUYANESE', tech='TECH_SCULPTURE',
     vicinity='BONUS_FINE_CLAY', water=1, feat='',
     pedia=("The Marajoara culture flourished on Marajo Island at the mouth of the Amazon between about 400 and 1400 CE. "
            "Its people built their villages, cemeteries and defences on mounds raised above the yearly floods; the largest "
            "sites, such as Os Camutins with its forty mounds, may have housed some 10,000 people, and the island as a "
            "whole perhaps up to 100,000. They are best known for their ceramics, among the most complex of pre-colonial "
            "Latin America: vessels and great funerary urns painted in red or black on white and modelled with human "
            "faces. The archaeologists Betty Meggers and Clifford Evans studied the mounds in the 1950s, and Anna Roosevelt "
            "showed in the 1980s that the mound builders had grown up on the island itself."),
     icon=("A large Marajoara funerary urn with a modelled human face and red and black painted spirals on white, standing "
           "on a grassy mound above flooded savanna. Colours: kaolin white, red, black, water green."),
     unit=dict(type='UNIT_HZ_MARAJOARA_POTTERS', name='Marajoara Potters', clone='UNIT_FIGURINE_POTTER',
               art='ART_DEF_UNIT_FIGURINE_POTTER', tech='TECH_POTTERY',
               pedia=("Marajoara potters painted their vessels with pigments from the island and the forest: kaolin white, "
                      "the red of urucum, the black of jenipapo, charcoal and soot. Funerary urns held the remains of "
                      "important people and were closed with a bowl or a platter; at Teso dos Bichos archaeologists found "
                      "thousands of small ceramic and sandstone abraders, grinding tools that are rare or absent at other "
                      "sites."),
               help=("Traders: carry goods for a trade mission or join a city. Trainable only with the Marajoara culture "
                     "resource."),
               brief=("A Marajoara potter painting red and black spirals onto a large white urn with a modelled face, "
                      "finished bowls beside her on a mat. Colours: kaolin white, urucum red, black."))),

dict(key='PARACAS', people='Paracas', region='SOUTH_AMERICAN', model='NAZCA', tech='TECH_TEXTILE_LOOM', vicinity='BONUS_COTTON',
     water=1, feat='',
     pedia=("The Paracas culture flourished on the desert south coast of Peru, in today's Ica Region, from about 800 to 100 "
            "BCE. The Peruvian archaeologist Julio C. Tello studied its sites on the Paracas Peninsula in the 1920s, among "
            "them the necropolis of Wari Kayan on Cerro Colorado, where hundreds of the dead were buried seated, wrapped in "
            "great bundles of cloth. Paracas textiles, woven on backstrap looms and embroidered in brilliant colours, are "
            "counted among the finest made in the ancient Andes, and their dyes came from many parts of the mountains. "
            "Scholars see the later Nazca culture, with its pottery and its lines in the desert, as growing out of Paracas."),
     icon=("A corner of a Paracas embroidered mantle: rows of small flying figures in red, gold and green on a deep blue "
           "ground, laid on pale desert sand. Colours: indigo, cochineal red, gold, green."),
     unit=dict(type='UNIT_HZ_PARACAS_HEALERS', name='Paracas Healers', clone='UNIT_FADY_SHAMAN', art='ART_DEF_UNIT_KALLAWAYA',
               tech=None,
               pedia=("The burials of Paracas give some of the earliest evidence in the Americas of trepanation, the removal "
                      "of a piece of the skull. It was most likely done to treat skull fractures from clubs and sling "
                      "stones, and many patients survived: the bone of their skulls healed around the opening. The skulls "
                      "show both the dangers of the operation and the knowledge of the healers who performed it."),
               help=("Ancient healers: heal units on their plot and fight disease in a city. Trainable only with the Paracas "
                     "culture resource."),
               brief=("An Andean healer in a woven mantle kneeling beside a patient on a reed mat, a bundle of herbs and a "
                      "small obsidian blade laid on a cloth, desert hills behind. Colours: sand, indigo, herb green."))),

# ------------------------------------------------------------------------------------------------ African
dict(key='IGBO', people='Igbo', region='AFRICAN', model='NOK', tech='TECH_METAL_CASTING', vicinity='BONUS_COPPER_ORE',
     water=0, feat='',
     pedia=("The Igbo are one of the largest peoples of Africa, at home in southeastern Nigeria. In 1938 a villager, "
            "Isaiah Anozie, digging beside his house at Igbo-Ukwu, found bronzes that the archaeologist Thurstan Shaw "
            "excavated from 1959 onwards: ritual vessels, ornaments and regalia cast by the lost-wax method in the ninth "
            "century, about 850 CE, the earliest known bronze casting of the region and one of the earliest centres of "
            "lost-wax casting in Africa. Igbo-Ukwu was the capital of the Kingdom of Nri from the eighth or ninth century. "
            "Igbo life was organised in self-governing towns and villages, and the Igbo masquerade, Mmanwu, still speaks for "
            "the ancestors at festivals today."),
     icon=("An Igbo-Ukwu bronze ritual vessel shaped like a gourd, covered in fine raised granulation and coiled patterns, "
           "on a dark wooden stand. Colours: bronze green-gold, dark wood, red earth."),
     unit=dict(type='UNIT_HZ_IGBO_UKWU_BRONZECASTERS', name='Igbo-Ukwu Bronzecasters', clone='UNIT_ZENU_GOLDSMITHS',
               art='ART_DEF_UNIT_NOK_MERCHANTS', tech='TECH_METAL_CASTING',
               pedia=("The smiths of Igbo-Ukwu worked copper, leaded bronze and iron, and their lost-wax castings - a ram's "
                      "head, a crescent-shaped vessel, a staff, a large manilla, a pendant shaped like a chief's head - are "
                      "covered in fine raised patterns. Five pieces of the first find, made in 1938, are now in the British "
                      "Museum."),
               help=("Traders: carry goods for a trade mission or add their craft to a city. Trainable only with the Igbo "
                     "culture resource."),
               brief=("An Igbo bronzecaster lifting a freshly cast bronze vessel from a clay mould beside a small charcoal "
                      "furnace with goatskin bellows. Colours: glowing orange, bronze, red earth."))),

dict(key='KUBA', people='Kuba', region='AFRICAN', model='KONGOLESE', tech='TECH_ORNAMENTATION', vicinity='BONUS_PRIME_TIMBER',
     water=0, feat='',
     pedia=("The Kuba Kingdom lies between the Sankuru, Lulua and Kasai rivers in what is now the Democratic Republic of "
            "the Congo. Around 1625 Shyaam a-Mbul a Ngoong united the chiefdoms of the region under one king, the nyim, "
            "of the Bushoong; the kingdom brought together nineteen peoples and still exists today under its king. Kuba art "
            "is famous: raffia cloth, whose base is woven by men and then embroidered by women into dense, velvety cut-pile "
            "patterns; carved cups and boxes; great helmet masks; and the ndop, wooden figures carved to represent each "
            "king, a custom begun by King Misha mi-Shyaang a-Mbul after 1700."),
     icon=("A square of Kuba raffia cloth with bold interlocking geometric patterns in cut-pile embroidery, a carved "
           "wooden royal figure seated cross-legged beside it. Colours: raffia natural, deep brown, black, rust red."),
     unit=dict(type='UNIT_HZ_KUBA_MASK_DANCERS', name='Kuba Mask Dancers', clone='UNIT_SABAR_DRUMMER',
               art='ART_DEF_UNIT_SABAR_DRUMMER', tech=None,
               pedia=("Three royal masks tell the story of the Kuba kingdom. Mwaash aMbooy stands for Woot, the founding "
                      "ancestor, and the king; Ngady aMwaash for his sister and wife; Bwoom for his rival brother, who is "
                      "said to speak for the common people. Danced at initiations, funerals and royal gatherings, the masks "
                      "are decorated with beads, cowrie shells and painted geometric patterns."),
               help=("Entertainers: settle them in a city or stage dances for culture and happiness. Trainable only with "
                     "the Kuba culture resource."),
               brief=("A Kuba dancer in a royal helmet mask covered with cowrie shells and beads, in a costume of "
                      "patterned raffia cloth, mid-dance before a crowd. Colours: cowrie white, bead blue, raffia brown."))),

dict(key='BUGANDA', people='Baganda', region='AFRICAN', model='KITARAN', tech='TECH_MONARCHY', vicinity='BONUS_BANANA',
     water=1, feat='',
     pedia=("Buganda is the kingdom of the Baganda on the northern shore of Lake Victoria, which they call Nalubaale, in "
            "today's Uganda. Its king is the Kabaka, and bananas - matooke above all - fed a "
            "dense population; barkcloth was its traditional textile. From the 1840s Buganda controlled the lake with fleets "
            "of war canoes, and the reign of Kabaka Mutesa I was the height of its military power. The kingship was abolished "
            "in 1967 and restored as a cultural institution in 1993, when Ronald Muwenda Mutebi II was crowned the 36th "
            "Kabaka."),
     icon=("The thatched dome of a Buganda royal house among banana gardens, with Lake Victoria shining beyond and a long "
           "canoe on the shore. Colours: thatch gold, banana green, lake blue."),
     unit=dict(type='UNIT_HZ_BUGANDA_WAR_CANOE', name='Buganda War Canoe', clone='UNIT_HAIDA_WAR_CANOE',
               art='ART_DEF_UNIT_HAIDA_WAR_CANOE', tech='TECH_BOAT_BUILDING',
               pedia=("The kings of Buganda kept a navy on Lake Victoria: fleets of large war canoes. The Mamba (lungfish) clan ran water transport and its head served as admiral. Under "
                      "Mutesa I, whose reign saw 66 wars in 28 years, the Kabaka is said to have led 230 war canoes against "
                      "the Sesse Islanders."),
               help=("An early war canoe for lakes and coasts. Trainable only with the Baganda culture resource."),
               brief=("A long plank-built war canoe with a tall curved prow decorated with antelope horns, paddled by a "
                      "double row of men across a calm blue lake. Colours: dark wood, lake blue, white foam."))),

dict(key='MOSSI', people='Mossi', region='AFRICAN', model='HAUSA', tech='TECH_HORSE_BREEDING', vicinity='BONUS_HORSE',
     water=0, feat='GRASS_PLAINS',
     pedia=("The Mossi kingdoms grew up on the plateau of the upper Volta, in today's Burkina Faso, from warriors who "
            "settled among the farming peoples there; their oral tradition traces the ruling lines to Ouedraogo, son of the "
            "princess Yennenga, who rode away from her father's court. Ouagadougou was the largest of the kingdoms and its "
            "king, the Mogho Naaba, was honoured as emperor of the Mossi; Yatenga became its rival. Mossi cavalry raided deep "
            "into the lands of Mali, and the Mossi kept their own faith against a holy war of Songhai in 1497. France took "
            "the kingdoms in 1896, but the Mogho Naaba still reigns in Ouagadougou as a traditional ruler."),
     icon=("A Mossi horseman in a flowing robe on a small savanna horse with a decorated bridle, a statue-like silhouette "
           "against red laterite hills. Colours: laterite red, indigo robe, savanna gold."),
     unit=dict(type='UNIT_HZ_MOSSI_CAVALRY', name='Mossi Cavalry', clone='UNIT_SAVANNA_CAVALRY', art='ART_DEF_UNIT_SAVANNA_CAVALRY',
               tech=None,
               pedia=("Horsemen were the strength of the Mossi kingdoms. Their cavalry was known for raiding far into enemy "
                      "territory, including the lands of the Mali Empire; raiders called Mossi sacked Timbuktu in the "
                      "fourteenth century and Walata in 1480, though historians debate who those raiders were. Defeated by "
                      "Songhai in 1497, the Mossi kept both their independence and their own religion."),
               help=("Classical light cavalry. Trainable only with the Mossi culture resource."),
               brief=("Mossi horsemen in indigo robes and turbans galloping across a dry savanna with lances raised, red "
                      "dust behind them. Colours: indigo, laterite red, straw gold."))),

# ------------------------------------------------------------------------------------------------ Middle Eastern
dict(key='ELAMITE', people='Elamite', region='MIDDLE_EASTERN', model='AKKADIAN', tech='TECH_IDEOGRAMS', vicinity='BONUS_BARLEY',
     water=0, feat='',
     pedia=("Elam was a civilization of southwestern Iran, centred on Susa and Anshan, that lasted from about 3200 BCE until "
            "539 BCE. Its scribes wrote the Proto-Elamite script, one of the oldest writing systems "
            "of the world and still undeciphered, and later the brief Linear Elamite script and Elamite in cuneiform. About "
            "1250 BCE King Untash-Napirisha built the great ziggurat of Chogha Zanbil, one of the best preserved anywhere. Elam "
            "was the long rival of the kingdoms of Mesopotamia; after defeating the Elamite king Teumman around 653 BCE, the "
            "Assyrian king Ashurbanipal sacked Susa in 647 BCE."),
     icon=("The stepped brick ziggurat of Chogha Zanbil rising from a dry plain, a clay tablet with Proto-Elamite signs in "
           "the foreground. Colours: mud-brick ochre, clay tan, pale sky."),
     unit=dict(type='UNIT_HZ_ELAMITE_ARCHERS', name='Elamite Archers', clone='UNIT_MATNU', art='ART_DEF_UNIT_MATNU', tech=None,
               pedia=("The armies of Elam were feared for their archers, who fought with the powerful composite bow. On "
                      "the Assyrian palace reliefs of Ashurbanipal at Nineveh, now in the British Museum, that show the "
                      "battle at the river Ulai around 653 BCE, most of the Elamite soldiers are archers."),
               help=("Bronze Age archers. Trainable only with the Elamite culture resource."),
               brief=("An Elamite archer with a headband and a long patterned robe drawing a composite bow, a quiver on "
                      "his back, reed marshes behind. Colours: ochre, deep blue, bronze."))),

dict(key='URARTIAN', people='Urartian', region='MIDDLE_EASTERN', model='HURRIANS', tech='TECH_CANAL_SYSTEMS',
     vicinity='BONUS_COPPER_ORE', water=0, feat='',
     pedia=("Urartu, the Kingdom of Van, ruled the Armenian Highlands from about 860 to 590 BCE. Its capital Tushpa stood "
            "on a great rock beside Lake Van. Urartian kings built large fortresses on the heights and long irrigation "
            "canals, mostly under Menua and Argishti I, some of which still water the fields today; Argishti I founded the "
            "fortress of Erebuni, in what is now Yerevan, in 782 BCE. Urartian smiths cast fine bronze helmets, weapons "
            "and cauldrons by the lost-wax method. The kingdom fell when the Medes took Van in 590 BCE."),
     icon=("The fortress rock of Van above a deep blue lake, with a stone-lined canal running through green fields below "
           "it. Colours: limestone grey, lake blue, field green, bronze."),
     unit=dict(type='UNIT_HZ_URARTIAN_HORSEMEN', name='Urartian Horsemen', clone='UNIT_KUSHAN_RIDER',
               art='ART_DEF_UNIT_KUSHAN_RIDER', tech=None,
               pedia=("Urartu was famous for its horses. When the Assyrian king Tiglath-Pileser III defeated Sarduri II "
                      "in 743 BCE he found horsemen and horses in Urartu that had no equal in the south, and the bronze "
                      "helmets cast by Urartian smiths are among the finds of the kingdom's fortresses."),
               help=("Classical cavalry. Trainable only with the Urartian culture resource."),
               brief=("An Urartian horseman in a crested bronze helmet riding a strong bay horse with bronze harness "
                      "discs, a spear in hand, mountains behind. Colours: bronze, bay brown, mountain blue."))),

dict(key='SOGDIAN', people='Sogdian', region='MIDDLE_EASTERN', model='SASSANIAN', tech='TECH_LINGUISTICS', vicinity='BONUS_SILK',
     water=0, feat='',
     pedia=("Sogdia lay between the Amu Darya and the Syr Darya, in today's Uzbekistan and Tajikistan, around the fertile "
            "Zeravshan valley and its cities Samarkand and Bukhara. For centuries Sogdian merchants were the middlemen of "
            "the Silk Road, with colonies from Central Asia deep into China, and their language was a common tongue of trade "
            "across the continent. A letter written by Sogdian merchants in 313 CE, found in a ruined watchtower in Gansu, "
            "warned partners in Samarkand that business in Luoyang was finished after the city had been sacked. The murals "
            "of Afrasiab at Samarkand, painted around 650, show envoys from many lands before the Sogdian ruler Varkhuman."),
     icon=("A Sogdian merchant in a belted caftan and tall cap leading a two-humped camel laden with silk bales past the "
           "walls of Samarkand. Colours: silk crimson, sand gold, sky turquoise."),
     unit=dict(type='UNIT_HZ_SOGDIAN_CARAVAN', name='Sogdian Caravan', clone='UNIT_MYRH_CARAVAN', art='ART_DEF_UNIT_MYRH_CARAVAN',
               tech=None,
               pedia=("Sogdian caravans carried silk and other precious goods between China, India, Persia and the "
                      "Byzantine lands, and Sogdian traders lived in the oases of Central Asia and in the cities of China. "
                      "Their letters show a trading network run by partners who wrote to each other across thousands of "
                      "kilometres."),
               help=("Traders: carry goods for a trade mission or join a city. Trainable only with the Sogdian culture "
                     "resource."),
               brief=("A Sogdian caravan of Bactrian camels loaded with silk bales crossing desert dunes, led by a merchant "
                      "in a belted caftan. Colours: sand gold, crimson silk, camel brown."))),

# ------------------------------------------------------------------------------------------------ Asian
dict(key='RYUKYUAN', people='Ryukyuan', region='ASIAN', model='JAPANESE', tech='TECH_COMPASS', vicinity='BONUS_FISH',
     water=1, feat='',
     pedia=("The Ryukyu Kingdom was founded in 1429 when Sho Hashi united Okinawa Island and made Shuri Castle his "
            "capital. A tributary of Ming China, it lived by trade: its ships linked China, Japan, Korea, Ayutthaya, Malacca "
            "and other ports, and the court's records list 150 voyages to Southeast Asia between 1424 and the 1630s. In 1609 "
            "the Japanese domain of Satsuma invaded and made the kingdom its vassal, though Ryukyu kept its own kings and "
            "its ties with China. Japan abolished the kingdom in 1879 and made it Okinawa Prefecture; the islands keep "
            "their own languages, music and crafts."),
     icon=("Shuri Castle's red-lacquered main hall with its curved tiled roof and dragon pillars, set above a turquoise "
           "sea with a sailing junk. Colours: lacquer red, roof tile ochre, turquoise."),
     unit=dict(type='UNIT_HZ_RYUKYUAN_TRADE_SHIP', name='Ryukyuan Trade Ship', clone='UNIT_TRADE_JUNK',
               art='ART_DEF_UNIT_TRADE_JUNK', tech=None,
               pedia=("Ryukyu's wealth came from the sea lanes between the great ports of East and Southeast Asia. Its "
                      "ships, many of them supplied by Ming China, carried tribute and trade goods to China and Japan and "
                      "sailed on to Ayutthaya, Malacca and other ports of Southeast Asia, so that goods of China, Japan and "
                      "the tropics changed hands in the harbour of Naha."),
               help=("A sea trader: carries goods for a trade mission to a distant port. Trainable only with the Ryukyuan "
                     "culture resource."),
               brief=("A Chinese-style seagoing junk with red-brown battened sails and a painted eye on the bow, leaving a "
                      "harbour below a red castle. Colours: battened sail rust, hull black and red, turquoise sea."))),

dict(key='TANGUT', people='Tangut', region='ASIAN', model='KHITAN', tech='TECH_CALLIGRAPHY', vicinity='BONUS_HORSE',
     water=0, feat='',
     pedia=("The Tangut founded the Western Xia state on the northwestern frontier of China; Li Yuanhao proclaimed himself "
            "emperor in 1038, with his capital at Xingqing, today's Yinchuan. Two years earlier, in 1036, the Tangut had "
            "introduced a script of their own, attributed to the scholar Yeli Renrong, with thousands of complex "
            "characters. Western Xia was a Buddhist state: its translators completed most of a Tangut Tripitaka, and in "
            "1189 100,000 copies of one sutra were printed in Chinese and Tangut. The Mongols destroyed the dynasty in "
            "1227, and the Tangut script was read again only by modern scholars."),
     icon=("A page of dense Tangut characters printed from a wood block, with the conical royal tombs of Western Xia on a "
           "brown steppe behind. Colours: ink black, paper cream, earth brown."),
     unit=dict(type='UNIT_HZ_TANGUT_IRON_CAVALRY', name='Tangut Iron Cavalry', clone='UNIT_UIGHUR_KNIGHT',
               art='ART_DEF_UNIT_UIGHUR_KNIGHT', tech=None,
               pedia=("The core of the Western Xia army was an elite of 3,000 armoured horsemen, the Iron Cavalry, who rode "
                      "in armour, and the sources also tell of Iron Hawk cavalry in a battle of 1082. Western Xia fought the "
                      "Song dynasty of China for much of its history."),
               help=("Medieval heavy cavalry. Trainable only with the Tangut culture resource."),
               brief=("A Tangut heavy horseman in lamellar armour on an armoured horse, lance lowered, riding across a "
                      "brown steppe below a mountain range. Colours: iron grey, lacquer red, steppe brown."))),

dict(key='VIJAYANAGARA', people='Vijayanagara', bonus_name='Vijayanagara Heritage', region='ASIAN', model='CHOLA', tech='TECH_ARCHITECTURE', vicinity='BONUS_ELEPHANTS',
     water=0, feat='',
     pedia=("The Vijayanagara Empire was founded in 1336 by the brothers Harihara I and Bukka Raya I of the Sangama dynasty "
            "and ruled most of South India for two centuries. Its capital Vijayanagara, near today's Hampi, was by some "
            "estimates the second-largest city in the world around 1500 and amazed visitors such as Domingo Paes and "
            "Fernao Nunes. The empire reached its height under Krishnadevaraya, who reigned from 1509 to 1529. On 23 January "
            "1565 the united Deccan sultanates defeated its army at Talikota and the capital was plundered; the empire "
            "survived in decline until 1646. The ruins of Hampi have been a UNESCO World Heritage Site since 1986."),
     icon=("The domed royal elephant stables of Hampi, a long row of arched chambers among great granite boulders, with a "
           "temple tower behind. Colours: granite pink-grey, sky blue, temple ochre."),
     unit=dict(type='UNIT_HZ_VIJAYANAGARA_WAR_ELEPHANT', name='Vijayanagara War Elephant', clone='UNIT_MAHOUT_LANCER',
               art='ART_DEF_UNIT_MAHOUT_LANCER', tech=None,
               pedia=("Elephants were the heavy arm of the Vijayanagara army and a sign of royal power. In the royal centre "
                      "of the capital stands the elephant stables, a long building of eleven square chambers under domes. "
                      "At Talikota in 1565 the empire's slow-moving war elephants could not save its army from the "
                      "faster forces of the Deccan sultanates."),
               help=("Medieval war elephants. Trainable only with the Vijayanagara culture resource."),
               brief=("A war elephant in a decorated cloth and brass headpiece carrying a mahout and a lancer, advancing "
                      "among granite boulders. Colours: elephant grey, crimson cloth, brass."))),

dict(key='AHOM', people='Ahom', region='ASIAN', model='BURMESE', tech='TECH_CIVIL_SERVICE', vicinity='BONUS_RICE',
     water=1, feat='',
     pedia=("The Ahom kingdom was founded in 1228 when Sukaphaa, a Tai prince, crossed the Patkai hills into the "
            "Brahmaputra valley of Assam; it lasted for six hundred years, until the Treaty of Yandabo of 1826. The Ahom "
            "brought wet-rice farming and built embankments that turned forest and marsh into flooded rice fields. "
            "Sukaphaa ordered the events of his reign to be written down, and his successors kept the Buranjis, chronicles "
            "that made the Ahom state famous as a kingdom of written records. In 1671, at Saraighat on the Brahmaputra, "
            "the Ahom commander Lachit Borphukan defeated a Mughal invasion fleet."),
     icon=("An earthen royal burial mound of Charaideo crowned with a small shrine, set among rice fields with the wide "
           "Brahmaputra and its boats beyond. Colours: rice green, river silver, earth brown."),
     unit=dict(type='UNIT_HZ_AHOM_PAIKS', name='Ahom Paiks', clone='UNIT_TIGERCLAW', art='ART_DEF_UNIT_TIGERCLAW', tech=None,
               pedia=("The Ahom kingdom had no standing army. Under the paik system every adult man owed the state about "
                      "three months of service a year; four paiks formed a group, and while one served the king the others "
                      "worked his fields. Officers were named by how many paiks they led, from the Bora with 20 to the "
                      "Phukan with 6,000, and men could escape the duty only by staying off the census, entering a monastery or paying their "
                      "commander."),
               help=("Medieval infantry raised from the farming population. Trainable only with the Ahom culture "
                     "resource."),
               brief=("Ahom foot soldiers in white cotton with sword and round shield, standing on a river embankment with "
                      "rice fields behind. Colours: cotton white, rice green, river grey."))),

# ------------------------------------------------------------------------------------------------ European
dict(key='NURAGIC', people='Nuragic', region='EUROPEAN', model='SICILIAN', tech='TECH_MEGALITH_CONSTRUCTION', vicinity='BONUS_STONE',
     water=0, feat='',
     pedia=("The Nuragic civilization of Sardinia began in the Middle Bronze Age, around 1800 BCE, and lasted into the Iron "
            "Age. Its people raised the nuraghi, stone tower-fortresses of which more than 7,000 remain; the complex of Su "
            "Nuraxi at Barumini has been a UNESCO World Heritage Site since 1997. Nuragic smiths worked the copper and lead of "
            "the island and traded across the Mediterranean, and cast the bronzetti, small statuettes of warriors, archers, "
            "chieftains, animals and ships. In 1974 farmers near Cabras found fragments of the Giants of Mont'e Prama, stone "
            "statues up to 2.5 metres tall. Carthage took the coasts and Rome the island in 238 BCE, but Nuragic life went on "
            "in the mountains."),
     icon=("A Sardinian nuraghe: a massive cone-shaped tower of rough-cut stone blocks on a hill of maquis scrub, under a "
           "hot blue sky. Colours: grey-gold stone, maquis green, deep blue."),
     unit=dict(type='UNIT_HZ_NURAGIC_ARCHERS', name='Nuragic Archers', clone='UNIT_SOTAROAS', art='ART_DEF_UNIT_SOTAROAS',
               tech=None,
               pedia=("Among the bronzetti of Sardinia, small statuettes cast by the lost-wax method, archers are one of the "
                      "subjects they show, beside warriors, chieftains, animals and ships. Cast up to 39 centimetres tall, "
                      "they show how the island's fighters wished to be remembered."),
               help=("Bronze Age archers. Trainable only with the Nuragic culture resource."),
               brief=("A Nuragic archer modelled on a bronze statuette: a horned helmet, a short tunic, a bow held upright "
                      "before him and a quiver on his back, standing before a stone tower. Colours: bronze green, stone grey."))),

dict(key='MYCENAEAN', people='Mycenaean', region='EUROPEAN', model='MINOAN', tech='TECH_CHARIOTRY', vicinity='BONUS_OLIVES',
     water=0, feat='',
     pedia=("Mycenaean Greece was the last phase of the Bronze Age on the Greek mainland, from about 1750 to 1050 BCE, named "
            "after the citadel of Mycenae with its Lion Gate. Its palaces at Mycenae, Pylos and elsewhere kept accounts on "
            "clay tablets in Linear B, the earliest written Greek, deciphered in 1952; the fire that destroyed the palace of "
            "Pylos around 1180 BCE baked and so preserved its archive. Olive oil was among the chief exports of the "
            "Mycenaean world. After a wave of destructions around 1200 BCE the palaces fell, and Greece passed into the "
            "centuries later called the Dark Ages - but the memory of the Mycenaean kings lived on in the epics of Homer."),
     icon=("The Lion Gate of Mycenae: two carved lions flanking a column above a massive stone doorway in walls of huge "
           "blocks, olive trees on the hillside. Colours: limestone gold, olive green, sky blue."),
     unit=dict(type='UNIT_HZ_MYCENAEAN_CHARIOT', name='Mycenaean Chariot', clone='UNIT_HITTITES_HITTITE_CHARIOT',
               art='ART_DEF_UNIT_HITTITES_HITTITE_CHARIOT', tech=None,
               pedia=("The Linear B tablets from the Room of the Chariot Tablets at Knossos record chariots and their parts "
                      "in palace inventories, and a fresco from Pylos of about 1350 BCE shows chariot warriors. "
                      "Some chariot crews wore heavy armour like the bronze Dendra panoply of about 1400 BCE, found in a tomb "
                      "in the Argolid."),
               help=("Bronze Age chariots. Trainable only with the Mycenaean culture resource."),
               brief=("A two-horse Mycenaean chariot with four-spoked wheels, a driver and a warrior in a boar's-tusk helmet "
                      "and bronze armour, racing over a dry plain. Colours: bronze, chestnut horses, ochre."))),

dict(key='FRISIAN', people='Frisian', region='EUROPEAN', model='BATAVIAN', tech='TECH_CURRENCY', vicinity='BONUS_COW',
     water=1, feat='',
     pedia=("The Frisians live along the southern shores of the North Sea, most of them in the Dutch province of Friesland "
            "and others in East and North Frisia in Germany. Their ancestors lived on terps, artificial dwelling mounds "
            "raised against storm floods from about 500 BCE onward. In the early Middle Ages Frisian merchants were so active "
            "that the North Sea was called the Mare Frisicum and, at the trading town of Dorestad, the word Frisian could "
            "simply mean a merchant. King Radbod resisted the Franks until his death in 719. West Frisian is an official "
            "language in Friesland, spoken natively by about 350,000 people."),
     icon=("A Frisian village on a green terp mound above flat salt marsh, its church and farmhouses clustered on top, a "
           "trading ship on the tidal creek below. Colours: grass green, brick red, North Sea grey."),
     unit=dict(type='UNIT_HZ_TERP_BUILDERS', name='Terp Builders', clone='UNIT_RIVER_WORKER', art='ART_DEF_UNIT_RIVER_WORKER',
               tech=None,
               pedia=("Along the North Sea coast people raised their farms and villages on terps, mounds of clay, turf and "
                      "household refuse built up over generations, some as high as 15 metres, to stay dry when storm tides "
                      "flooded the marsh. Some 1,200 terps are recorded in Groningen and Friesland alone. When dikes came "
                      "around 1200 the mounds were no longer needed, and many were later dug away to spread their fertile "
                      "soil on the fields."),
               help=("Workers who build improvements. Trainable only with the Frisian culture resource."),
               brief=("Frisian farmers carrying sods of turf and baskets of clay up a growing earthen mound, a longhouse on "
                      "top, the flat flooded marsh around. Colours: clay brown, turf green, grey sea."))),
]
