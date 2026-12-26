exec(open('census.py').read().split("rows = []")[0])
for b in ['BUILD_TERRAFORM_MARS','BUILD_TERRAFORM_MOON','BUILD_BREAK_ICE','BUILD_TERRAFORM_LUSH']:
    for u in unit_builds.get(b,[]):
        e=units[u]; print(b,u,tech_desc(e.get('PrereqTech')),'cost',e.get('iCost'),'dom',e.get('Domain'),os.path.basename(e.defined_in), 'andB', e.list('PrereqAndBuildings'))
for t in ['TECH_PLANETARY_TERRAFORMING','TECH_LUNAR_TERRAFORMING','TECH_WEATHER_CONTROL','TECH_ECOLOGY']:
    print(t, tech_desc(t))
for u,e in units.items():
    bl=e.el('Builds')
    if bl is None: continue
    bs=[M.txt(x) for x in M.descend(bl,'BuildType')]
    if any(('MARTIAN' in x or 'MARS' in x) for x in bs): print('MARSUNIT',u,tech_desc(e.get('PrereqTech')),e.get('iCost'),os.path.basename(e.defined_in),bs[:12])
