import re,glob,os
A=r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\Assets"
fs=[f for f in glob.glob(A+r"\**\*BuildInfos.xml",recursive=True)]+[f for f in glob.glob(A+r"\**\*ImprovementInfos.xml",recursive=True)]
for f in fs:
    s=open(f,encoding='utf-8',errors='replace').read()
    for m in re.finditer(r'<!--(.*?)-->',s,re.S):
        c=m.group(1)
        if re.search('TerrainChange|FeatureChange|<Type>BUILD_TERRAFORM|<Type>IMPROVEMENT_TERRAFORM',c):
            ty=re.findall(r'<Type>(\w+)</Type>',c)
            print(os.path.relpath(f,A), s[:m.start()].count('\n')+1, ty[:8], len(c))
