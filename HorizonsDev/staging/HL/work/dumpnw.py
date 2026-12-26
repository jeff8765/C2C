import re,sys,glob,os
S=sys.argv[1]; MOD=sys.argv[2]; types=sys.argv[3].split(',')
files=[MOD+'/Assets/XML/Buildings/NationalWonders_CIV4BuildingInfos.xml']+[MOD+'/Assets/XML/Buildings/GreatWonders_CIV4BuildingInfos.xml',MOD+'/Assets/Modules/Pepper2000/P2K_CIV4BuildingInfos.xml',MOD+'/Assets/XML/Buildings/zEarthBuildings_CIV4BuildingInfos.xml']
skip=re.compile(r'<(Description|Civilopedia|Strategy|Advisor|ArtDefineTag|MovieDefineTag|iCost\w*Modifier|iHurryCostModifier|fVisibilityPriority|iAsset|ConstructSound|iConquestProb|bNukeImmune|iMaxGlobalInstances|MapCategoryType|/?MapCategoryTypes|/?Flavors|Flavor|FlavorType|iFlavor|/Flavor)\b')
for f in files:
    t=open(f,encoding='utf-8',errors='replace').read()
    t=re.sub(r'<!--.*?-->','',t,flags=re.S)
    for m in re.finditer(r'<BuildingInfo>(.*?)</BuildingInfo>',t,re.S):
        b=m.group(1); ty=re.search(r'<Type>(\w+)</Type>',b).group(1)
        if ty in types:
            print('=====',ty,os.path.basename(f))
            for l in b.split('\n'):
                if l.strip() and not skip.search(l): print(l.strip())
