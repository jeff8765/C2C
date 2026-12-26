# units.py <techregex> : units whose PrereqTech (or TechTypes) matches, with combat classes
import sys, os, re, glob
from lxml import etree
MOD = "C:/Program Files (x86)/Steam/steamapps/common/Sid Meier's Civilization IV Beyond the Sword/Beyond the Sword/Mods/Caveman2Cosmos"
rx = re.compile(sys.argv[1])
def ln(e):
    return e.tag.rsplit('}', 1)[-1] if isinstance(e.tag, str) else None
for f in sorted(glob.glob(MOD + '/Assets/XML/Units/*CIV4UnitInfos.xml')):
    root = etree.parse(f, etree.XMLParser(remove_comments=True, huge_tree=True)).getroot()
    for u in root.iter():
        if ln(u) != 'UnitInfo':
            continue
        d = {}
        for c in u:
            n = ln(c)
            if n in ('Type', 'PrereqTech', 'Combat', 'Domain', 'iCost', 'Description', 'ObsoleteTech'):
                d[n] = (c.text or '').strip()
            elif n in ('TechTypes', 'SubCombatTypes'):
                d[n] = ','.join((x.text or '').strip() for x in c if ln(x))
        if rx.search(d.get('PrereqTech', '')) or rx.search(d.get('TechTypes', '')):
            print(os.path.basename(f), '|', d.get('Type'), '|', d.get('PrereqTech'), '+', d.get('TechTypes', ''), '|', d.get('Domain'), '|', d.get('Combat'), '|', d.get('SubCombatTypes', ''), '| cost', d.get('iCost'))
