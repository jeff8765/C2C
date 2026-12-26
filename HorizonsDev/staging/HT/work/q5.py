import json, os, io
S = r"C:\Users\jeffr\AppData\Local\Temp\claude\7acef40f1dccca9d\99ec33f0-f481-442c-8b4b-f065fe5a7d13\scratchpad"
W = os.path.join(S, "staging", "HT", "work")
U = json.load(io.open(os.path.join(W, "units.json"), encoding='utf-8'))
R = json.load(io.open(os.path.join(S, "tools", "hz_refs.json"), encoding='utf-8'))
T = R['techs']
rows = []
for t, lst in U.items():
    d = lst[-1]
    blob = ' '.join('%s' % v for v in d.values())
    if 'LAUNCH_SITE' in blob or 'SPACEPORT' in blob or 'UNITCOMBAT_EARLY_SPACESHIP' in blob or 'SPACE_WORKER' in blob:
        tech = d.get('PrereqTech')
        ti = T.get(tech or '', {})
        rows.append((ti.get('x', -1), t, tech, ti.get('enabled'), d.get('Combat'), d.get('PrereqAndBuildings'), d.get('PrereqOrBuildings'), d.get('MapCategoryTypes'), d.get('UnitUpgrades'), d.get('_file', '').split('\\')[-1]))
rows.sort()
for r in rows:
    print(' | '.join(str(x) for x in r))
