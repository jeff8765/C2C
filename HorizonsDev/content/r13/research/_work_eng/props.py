import re, os
F = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\Assets\XML\GameInfo\CIV4PropertyInfos.xml"
s = open(F, encoding='utf-8', errors='replace').read()
s = re.sub(r'<!--.*?-->', lambda m: ' ' * len(m.group(0)), s, flags=re.S)
out = []
for m in re.finditer(r'<PropertyInfo>(.*?)</PropertyInfo>', s, re.S):
    b = m.group(1)
    t = re.search(r'<Type>(.*?)</Type>', b).group(1)
    if 'POLLUTION' not in t:
        continue
    out.append(t + "  " + re.sub(r'\s+', ' ', b))
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "props.txt"), "w").write("\n\n".join(out))
