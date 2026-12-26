# Live units with a hurry-production caravan action: ratio of the action's amount to iCost; and tech columns
# of the WC units (wonder tech, unit tech, obsolete tech, upgrade targets' techs).
import csv
import glob
import os
import sys
from lxml import etree

MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
HZ = os.path.join(MOD, 'HorizonsDev')


def ln(e):
    return etree.QName(e).localname if isinstance(e.tag, str) else None


def units_in(path):
    try:
        root = etree.parse(path, etree.XMLParser(remove_comments=True, huge_tree=True)).getroot()
    except Exception:
        return
    for u in root.iter():
        if ln(u) == 'UnitInfo':
            yield u


def kid(u, tag):
    for c in u:
        if ln(c) == tag:
            return (c.text or '').strip()
    return None


files = glob.glob(os.path.join(MOD, 'Assets', 'XML', 'Units', '*UnitInfos.xml')) + \
    glob.glob(os.path.join(MOD, 'Assets', 'Modules', '**', '*UnitInfos.xml'), recursive=True)
LIVE = {}
rows = []
for f in files:
    for u in units_in(f):
        t = kid(u, 'Type')
        if not t:
            continue
        LIVE.setdefault(t, u)
        for a in u.iter():
            if ln(a) == 'Action':
                txt = etree.tostring(a, encoding='unicode')
                if 'MISSION_HURRY_PRODUCTION_CARAVAN' in txt:
                    amt = None
                    for x in a.iter():
                        if ln(x) == 'Constant':
                            amt = (x.text or '').strip()
                    rows.append((t, kid(u, 'PrereqTech'), kid(u, 'iCost'), amt, os.path.basename(f), txt[:0]))
print('live caravan-hurry units:', len(rows))
rat = []
for r in rows:
    try:
        rat.append((float(r[3]) / float(r[2]), r))
    except Exception:
        pass
rat.sort()
for x, r in rat[:5] + rat[len(rat) // 2 - 3:len(rat) // 2 + 3] + rat[-6:]:
    print('  %.2f %s' % (x, r[:5]))
# one sample action text
for f in files:
    for u in units_in(f):
        if kid(u, 'Type') == 'UNIT_ZENU_GOLDSMITHS':
            for a in u.iter():
                if ln(a) == 'Actions':
                    print(etree.tostring(a, encoding='unicode')[:1500])
