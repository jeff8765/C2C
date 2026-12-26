# look up bonus classes / trade techs (read-only helper)
import re, glob, os, sys
A = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\Assets"
want = sys.argv[1:]
files = glob.glob(os.path.join(A, 'XML', '**', '*BonusInfos*.xml'), recursive=True) + \
    glob.glob(os.path.join(A, 'Modules', '**', '*BonusInfos*.xml'), recursive=True)
for f in files:
    s = open(f, encoding='utf-8', errors='replace').read()
    s = re.sub(r'<!--.*?-->', lambda m: ' ' * len(m.group(0)), s, flags=re.S)
    for m in re.finditer(r'<BonusInfo>(.*?)</BonusInfo>', s, re.S):
        u = m.group(1)
        t = re.search(r'<Type>(.*?)</Type>', u).group(1)
        if t in want:
            def g(k):
                r = re.search('<' + k + r'>(.*?)</' + k + '>', u)
                return r.group(1) if r else ''
            print(os.path.basename(f)[:40], t, 'cls', g('BonusClassType'), 'trade', g('TechCityTrade'),
                  'obs', g('TechObsolete'), 'health', g('iHealth'), 'happy', g('iHappiness'))
