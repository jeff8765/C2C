import glob, os, re, xml.etree.ElementTree as ET
A = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\Assets"
files = glob.glob(os.path.join(A,'XML','**','*UnitInfos*.xml'),recursive=True)+glob.glob(os.path.join(A,'Modules','**','*UnitInfos*.xml'),recursive=True)
for f in files:
    if 'zWIP' in f or 'Multimaps' in f: continue
    root = ET.fromstring(re.sub(r'\sxmlns(:\w+)?="[^"]*"','',open(f,encoding='utf-8',errors='replace').read(),count=5))
    for u in root.iter('UnitInfo'):
        t = u.findtext('Type')
        ais = [x.text for x in u.findall('UnitAIs/UnitAI/UnitAIType')]
        if 'UNITAI_WORKER' in ais or u.findtext('DefaultUnitAI')=='UNITAI_WORKER':
            builds = len(u.findall('Builds/Build')) + len(u.findall('Builds/BuildType'))
            print(t, os.path.basename(f), 'tech', u.findtext('PrereqTech'), 'obs', u.findtext('ObsoleteTech'), 'cost', u.findtext('iCost'), 'def', u.findtext('DefaultUnitAI'), 'builds', builds, 'upg', [x.text for x in u.findall('UnitUpgrades/UnitType')], 'maxP', u.findtext('iMaxPlayerInstances'), 'bldg', [x.text for x in u.findall('PrereqAndBuildings/BuildingType')]+[x.text for x in u.findall('PrereqOrBuildings/BuildingType')])
