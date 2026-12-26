"""Read-only: find each given Type in the live Assets XML (comments blanked) and print file, PrereqTech, Obsolete,
iCost and a few tags.  python findtypes.py TYPE [TYPE ...]"""
import os, re, sys

ROOT = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\Assets"
want = set(sys.argv[1:])
found = {w: [] for w in want}
for dp, dn, fn in os.walk(ROOT):
    for f in fn:
        if not f.lower().endswith('.xml'):
            continue
        p = os.path.join(dp, f)
        try:
            s = open(p, encoding='utf-8', errors='replace').read()
        except Exception:
            continue
        if not any(w in s for w in want):
            continue
        s = re.sub(r'<!--.*?-->', lambda m: ' ' * len(m.group(0)), s, flags=re.S)
        for w in want:
            for m in re.finditer(r'<Type>%s</Type>' % re.escape(w), s):
                i = m.start()
                # enclosing element: nearest preceding '<XxxInfo>' open tag
                j = max(s.rfind('Info>', 0, i), 0)
                k = s.find('Info>', i)
                e = s[j:k]
                info = []
                for t in ('PrereqTech', 'TechPrereq', 'ObsoleteTech', 'iCost', 'PrereqAndTechs', 'iHappiness', 'iHealth'):
                    mm = re.search(r'<%s>(.*?)</%s>' % (t, t), e, flags=re.S)
                    if mm:
                        info.append('%s=%s' % (t, ' '.join(mm.group(1).split())[:60]))
                found[w].append((os.path.relpath(p, ROOT), ' '.join(info)))
for w in sorted(want):
    if not found[w]:
        print('MISSING  ' + w)
    for p, info in found[w]:
        print('%-45s %s | %s' % (w, p, info))
