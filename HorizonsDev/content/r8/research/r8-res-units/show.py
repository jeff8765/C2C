# READ-ONLY: print one info entry (comments stripped, SubCombatTypes collapsed).  python show.py <file under Assets> <Type> [Info tag]
import re, sys, os
A = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\Assets"
f, t = sys.argv[1], sys.argv[2]
tag = sys.argv[3] if len(sys.argv) > 3 else 'UnitInfo'
s = open(os.path.join(A, f), encoding='utf-8', errors='replace').read()
i = s.find('<Type>%s</Type>' % t)
a = s.rfind('<%s>' % tag, 0, i)
b = s.find('</%s>' % tag, i)
blk = re.sub(r'<!--.*?-->', '', s[a:b + len(tag) + 3], flags=re.S)
blk = re.sub(r'<SubCombatTypes>.*?</SubCombatTypes>', lambda m: '<SubCombatTypes>[%d entries]</SubCombatTypes>' % m.group(0).count('<SubCombatType>'), blk, flags=re.S)
blk = re.sub(r'\n\s*\n', '\n', blk)
print(blk)
