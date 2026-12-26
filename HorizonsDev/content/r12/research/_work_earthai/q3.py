exec(open('census.py').read().split("rows = []")[0])
rem=set()
for b,e in builds.items():
    for f in feature_structs(e):
        if f['remove'] and f['f'] in ('FEATURE_JUNGLE','FEATURE_SWAMP','FEATURE_FOREST'): rem.add(b)
for u in ['UNIT_PARK_RANGER','UNIT_ECOLOGIST','UNIT_SERENGETI_RANGER','UNIT_FOREST_GUARDIANS']:
    bs=[b for b,us in unit_builds.items() if u in us]
    print(u, len(bs), sorted(x for x in bs if x in rem))
