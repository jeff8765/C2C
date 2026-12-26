"""Reviewer: presence check of key facts in the saved source extracts (file: [regex, ...])."""
import os, re
S = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'src')
CHECK = {
    'Kebara_Cave.txt': [r'60 m', r'Carmel', r'48,000', r'Garrod', r'Turville', r'1982', r'hyoid', r'Moshe', r'Kebaran'],
    'Lovelock_Cave.txt': [r'1924', r'eleven|11 ', r'tule', r'decoy', r'(300|130)'],
    'Hunting_blind.txt': [r'stubble', r'two (to|or) three minutes'],
    'Herbal_medicine.txt': [r'60,000', r'5,000', r'Ebers', r'1550', r'700'],
    'El_Sidron.txt': [r'49,000', r'yarrow|camomile|chamomile'],
    'Neanderthal.txt': [r'yarrow', r'Shanidar', r'rodent'],
    'Hammerstone.txt': [r'Langdale', r'hornstone', r'sandstone', r'quartzite', r'egg'],
    'Persistence_hunting.txt': [r'2024', r'hundreds|400', r'San', r'hair', r'twice'],
    'Terra_Amata_(archaeological_site).txt': [r'1966', r'380,000', r'mistral', r'Villa', r'230,000', r'day and night', r'north-?west'],
    'Taforalt.txt': [r'40 km|forty', r'75,000', r'10 m', r'85,000', r'82,000', r'15,100', r'14,000', r'Nassarius', r'incisor|teeth|avulsion'],
    'Bone_tool.txt': [r'1\.5 million', r'Blombos', r'28|twenty-eight', r'70,000', r'51,000'],
    'Barkcloth.txt': [r'fuya', r'4,000', r'Pearl River', r'Vietnam', r'paper'],
    'Neolithic_flint_mines_of_Spiennes.txt': [r'4300', r'2200', r'10 m', r'150 km', r'100 ha', r'1843', r'1867', r'2000'],
    'Howiesons_Poort.txt': [r'1927', r'Stapleton', r'Hewitt', r'Howison', r'65,000', r'60,000', r'Jesuit', r'Albany', r'Grahamstown', r'Lesotho|Namibia'],
    'Kathu_Pan.txt': [r'500,000', r'Beaumont', r'1979', r'1982', r'Wilkins', r'2012', r'Science', r'200,000', r'heidelbergensis'],
    'Pinnacle_Point.txt': [r'Kaplan', r'Nilssen', r'1997', r'Marean', r'2000', r'170,000', r'40,000', r'13B', r'5-6', r'2024', r'World Heritage'],
    'Lepenski_Vir.txt': [r'9500', r'7200', r'6300', r'6000', r'trapez', r'Iron Gate'],
    'Shillourokambos.txt': [r'Parekklisia', r'Limassol', r'2004', r'Vigne', r'eight months|8 months|8-month', r'9,500', r'obsidian', r'well'],
    'Dry_stone.txt': [r'Mayo', r'3800', r'Skara Brae', r'Zimbabwe', r'2018', r'UNESCO'],
    'Spear-thrower.txt': [r'150 km', r'30,000', r'Magdalenian', r'27', r'46', r'20 m', r'Yup', r'1987', r'woomera'],
    'Slash-and-burn.txt': [r'200', r'300 million', r'three to five|3 to 5|3-5', r'20 years'],
    'Obsidian.txt': [r'Kariandusi', r'700,000', r'Lipari', r'scalpel', r'macuahuitl', r'Anatolia'],
    'Chiefdom.txt': [r'Service', r'Earle', r'Carneiro', r'four', r'redistribution', r'prestige'],
    'Sennit.txt': [r'Gibbings', r'1946', r'afa', r'kafa', r'magimagi', r'nails', r'shark', r'five years'],
    'Prehistoric_warfare.txt': [r'Kelly', r'Jebel Sahaba', r'24', r'59', r'13,000', r'14,000', r'Nataruk', r'10,000', r'obsidian', r'palisade'],
    'San_religion.txt': [r'eland', r'Drakensberg', r'3,000', r'Christian', r'zigzag'],
    'War_elephant.txt': [r'3 to 5|three to five|3-5|5 tonnes', r'mahout', r'Gaugamela', r'Hydaspes', r'6th century|sixth century'],
    'Reindeer.txt': [r'only', r'herd'],
    'Tipi.txt': [r'Lakota', r'Dakota', r'12|twelve', r'15', r'travois', r'smoke flap'],
    'Spear.txt': [r'Clacton', r'Sch', r'400,000', r'Lehringen', r'120,000', r'200,000', r'Senegal', r'elephant'],
    'Hand_axe.txt': [r'1\.6 million', r'100,000', r'Boxgrove', r'480,000', r'Frere', r'1800', r'thunderstone', r'Swiss'],
    'Silcrete.txt': [r'Pinnacle Point', r'60,000', r'80,000', r'164,000', r'25,000', r'Aborig'],
    'Microlith.txt': [r'six|6', r'eighteen|18', r'Sweden', r'Denmark', r'England', r'trapez'],
    'Talking_stick.txt': [r'Northwest', r'potlatch', r'feather', r'Akan', r'gold'],
    'Rite_of_passage.txt': [r'van Gennep', r'1909', r'house', r'separation'],
    'Fodder.txt': [r'tree-hay|tree hay', r'pollard', r'forage'],
    'Scraper_(archaeology).txt': [r'thumbnail', r'Paleo', r'hollow', r'haft'],
    'Hearth.txt': [r'fire-cracked', r'radiocarbon'],
    'Grooming,_Gossip,_and_the_Evolution_of_Language.txt': [r'1996', r'Dunbar'],
}
for f, pats in CHECK.items():
    p = os.path.join(S, f)
    if not os.path.isfile(p):
        print('MISSING FILE', f); continue
    t = open(p, encoding='utf-8', errors='replace').read()
    miss = [x for x in pats if not re.search(x, t)]
    print('%-45s %s' % (f[:45], 'ok' if not miss else 'NOT FOUND: ' + ' | '.join(miss)))
