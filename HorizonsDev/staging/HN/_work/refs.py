import json, os, sys
S = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
R = json.load(open(os.path.join(S, 'tools', 'hz_refs.json'), encoding='utf-8'))
print(list(R.keys()))
for k, v in R.items():
    if isinstance(v, dict):
        ks = list(v.keys())
        print(k, 'dict', len(ks), ks[:5])
        k0 = ks[0]
        print('   sample:', k0, str(v[k0])[:300])
    elif isinstance(v, list):
        print(k, 'list', len(v), v[:5])
    else:
        print(k, type(v), str(v)[:200])
print(list(R['kinds'].keys()))
bi = R['kinds']['BuildingInfo']
print(list(bi.keys()))
print(len(bi['paths']), len(bi['values']))
my = ['TECH_STEALTH','TECH_CONTROLLED_PLASMA','TECH_CLONING','TECH_MAGNETIC_LEVITATION','TECH_FIBER_OPTICS','TECH_NEURAL_NETWORKS','TECH_BRAIN_MACHINE_INTERFACE','TECH_SPACE_TOURISM','TECH_3D_PRINTING','TECH_INDUSTRIAL_ECOLOGY','TECH_ASTEROID_MINING','TECH_IMAGINARY_PHYSICS','TECH_GENE_MANIPULATION','TECH_KNOWLEDGE_MANAGEMENT','TECH_COILGUN','TECH_ADVANCED_ENVIRONMENTAL_SYSTEMS']
for t in my:
    print(t, R['techs'].get(t))
print(sorted(R['cost_base'].items(), key=lambda kv:int(kv[0]))[84:102])
