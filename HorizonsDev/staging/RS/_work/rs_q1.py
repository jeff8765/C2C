import json, csv, re, sys
S = r'C:\Users\jeffr\AppData\Local\Temp\claude\7acef40f1dccca9d\99ec33f0-f481-442c-8b4b-f065fe5a7d13\scratchpad'
R = json.load(open(S + r'\tools\hz_refs.json', encoding='utf-8'))
names = json.load(open(S + r'\tools\hz_names.json', encoding='utf-8'))
def norm(s):
    s = re.sub(r'\[[^\]]*\]', '', s or '').strip().lower()
    s = re.sub(r'^(the|le|la) ', '', s)
    return re.sub(r'[^a-z0-9]+', ' ', s).strip()
cand = """Water Ice|Deuterium|Sintered Regolith|Microgravity Alloys|ZBLAN Optical Fiber|Orbital Biologics|Lightsail Film|Tholin Polymers|Deep-Atmosphere Diamond|Cryogenic Nitrogen|Room-Temperature Superconductors|Cultured Meat|Qubit Arrays|Lifted Solar Plasma|Polar Crater Ice Mine|Icy Moon Ice Quarry|Deuterium Fractionation Aerostat|Sintered Regolith Kilns|Microgravity Alloy Foundry|ZBLAN Fiber Drawing Tower|Microgravity Bioreactor Module|Lightsail Film Works|Tholin Dune Harvester|Titan Nitrogen Condensery|Diamond Rain Dredge|Superconductor Tape Works|Cultured Meat Vats|Qubit Fabrication Plant|Coronal Plasma Siphon|Orbital Alloy Downport|Orbital Fiber Receiving Depot|Biologics Cold-Chain Terminal|Deuterium Tanker Terminal|Diamond Freight Exchange|Plasma Bottle Receiving Station|Venusian Ice Freight Dock|Ice-Fed Hydroponics Reservoir|Regolith Print Yard|Photonic Backbone Exchange|Orbital Biologics Clinic|Tholin Bioplastics Plant|Diamond-Anvil Laboratory|Superconducting Grid|Quantum Data Centre|Quantum Data Center|Stellar Plasma Forge|Plasma Forge|Lightsail Courier Port|Star Lifting Works"""
print('== name collisions')
for c in cand.split('|'):
    n = norm(c)
    hits = names.get(n)
    near = [k for k in names if n in k or k in n and len(k) > 6][:5]
    print('%-36s %s   near: %s' % (c, hits, near))
print('== cost_base')
for x in (87, 89, 94, 100, 101, 102, 104, 105, 106, 107, 108, 109, 111, 112, 113, 115, 116, 117, 118, 119, 126, 128, 130, 132, 133, 134):
    print(x, R['cost_base'].get(str(x)), end='; ')
print()
rows = list(csv.DictReader(open(S + r'\survey\buildings_all.tsv', encoding='utf-8'), delimiter='\t'))
print('== earth REG buildings by gridX')
for x in ('89', '94', '105', '107', '108', '109', '111', '112', '126', '133'):
    l = [r for r in rows if r['EffGridX'] == x and r['Class'] == 'REG' and r['MapCategories'] == 'EARTH' and r['Buildable'] == '1']
    print(x, ' | '.join('%s(%s,%s,obs=%s)' % (r['Type'][9:], r['iCost'], r['PrereqTech'][5:], r['ObsoleteTech'][5:]) for r in l[:14]))
print('== candidate prereqs')
for t in ('BUILDING_FACTORY', 'BUILDING_LABORATORY', 'BUILDING_RESEARCH_LAB', 'BUILDING_COMMERCIAL_SPACEPORT', 'BUILDING_STARPORT', 'BUILDING_BIOLAB', 'BUILDING_NANOFACTORY', 'BUILDING_SUPERCOMPUTER', 'BUILDING_QUANTUM_COMPUTER', 'BUILDING_FB5_AEROSTAT_ANCHORAGE', 'BUILDING_LUNAR_MANUFACTURING_PLANT', 'BUILDING_INDUSTRIAL_PARK', 'BUILDING_FOOD_PROCESSING_PLANT', 'BUILDING_GENETICS_LAB', 'BUILDING_FB4_REGOLITH_SINTER_WORKS'):
    b = R['buildings'].get(t)
    print(t, b)
for r in rows:
    if re.search(r'QUANTUM|SUPERCONDUCT|MEAT|VAT|BIOREACTOR|HYDROPONIC|PLASMA|FIBER|FIBRE|ICE_|DEUTER|THOLIN|DIAMOND|LIGHTSAIL|SOLAR_SAIL', r['Type']) and r['Buildable'] == '1':
        print('  ', r['Type'], r['EnglishName'], r['PrereqTech'], r['EffGridX'], r['MapCategories'], r['iCost'], 'obs=' + r['ObsoleteTech'])
print(list(R['buildings'].items())[0])
print([k for k in R['kinds']])
