import json, os, io
S = r"C:\Users\jeffr\AppData\Local\Temp\claude\7acef40f1dccca9d\99ec33f0-f481-442c-8b4b-f065fe5a7d13\scratchpad"
R = json.load(io.open(os.path.join(S, "tools", "hz_refs.json"), encoding='utf-8'))
print(list(R.keys()))
for k, v in R.items():
    if isinstance(v, dict):
        ks = list(v.keys())
        print(k, 'dict', len(ks), ks[:8])
        first = v[ks[0]]
        print('   first:', repr(first)[:400])
    elif isinstance(v, list):
        print(k, 'list', len(v), v[:8])
    else:
        print(k, repr(v)[:300])
print('kinds:', {k: (len(v['paths']), len(v['values'])) for k, v in R['kinds'].items()})
# my techs
for t in ['TECH_ZEPPELINS', 'TECH_NAVAL_FLIGHT', 'TECH_SUBMARINE_WARFARE', 'TECH_SONAR', 'TECH_EARLY_COMPUTING', 'TECH_FLIGHT', 'TECH_COSMOLOGY',
          'TECH_APPLIED_ECONOMICS', 'TECH_AGRICHEMICALS', 'TECH_RADAR', 'TECH_RADIO_ASTRONOMY', 'TECH_LUNAR_EXPLORATION', 'TECH_PERSONAL_COMPUTERS', 'TECH_GASTRONOMY']:
    print(t, R['techs'].get(t))
print('cost_base 70..86:', {k: v for k, v in R['cost_base'].items() if 70 <= int(k) <= 86})
