# Which prerequisite buildings named by XA are replaced by later live buildings (ReplaceBuildings / Replacements)?
import glob
import os
import re
from lxml import etree

MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
XA = os.path.join(MOD, 'HorizonsDev', 'staging', 'XA', 'Modules', 'Horizons', 'Horizons_XA_CIV4BuildingInfos.xml')


def ln(e):
    return etree.QName(e).localname if isinstance(e.tag, str) else None


def kid(u, tag):
    for c in u:
        if ln(c) == tag:
            return c
    return None


# prerequisites used by XA (AND lists = PrereqInCityBuildings; OR lists = PrereqOrBuildings)
need_and, need_or = {}, {}
for b in etree.parse(XA, etree.XMLParser(remove_comments=True)).getroot().iter():
    if ln(b) != 'BuildingInfo':
        continue
    t = kid(b, 'Type').text.strip()
    for tag, d in (('PrereqInCityBuildings', need_and), ('PrereqOrBuildings', need_or)):
        el = kid(b, tag)
        if el is not None:
            for x in el:
                if ln(x) == 'BuildingType':
                    d.setdefault(x.text.strip(), []).append(t)
targets = set(need_and) | set(need_or)
files = glob.glob(os.path.join(MOD, 'Assets', 'XML', 'Buildings', '*BuildingInfos.xml')) + \
    glob.glob(os.path.join(MOD, 'Assets', 'Modules', '**', '*BuildingInfos.xml'), recursive=True)
replaced_by = {}
own_repl = {}
for f in files:
    try:
        root = etree.parse(f, etree.XMLParser(remove_comments=True, huge_tree=True)).getroot()
    except Exception:
        continue
    for b in root.iter():
        if ln(b) != 'BuildingInfo':
            continue
        t = kid(b, 'Type')
        if t is None:
            continue
        t = t.text.strip()
        if t in targets:
            el = kid(b, 'ReplacementBuildings')
            if el is not None:
                own_repl.setdefault(t, set()).update((x.text or '').strip() for x in el.iter() if ln(x) == 'BuildingType')
        for tag in ('ReplaceBuildings', 'Replacements', 'ReplacementBuildings'):
            el = kid(b, tag)
            if el is None:
                continue
            for x in el.iter():
                if ln(x) == 'BuildingType' and (x.text or '').strip() in targets:
                    replaced_by.setdefault(x.text.strip(), set()).add('%s(%s in %s)' % (t, tag, os.path.basename(f)))
for k in sorted(targets):
    print('%-34s AND-by %-50s OR-by %-60s replaced: %s' % (k, ','.join(x.replace('BUILDING_HZ_', '') for x in need_and.get(k, [])),
                                                          ','.join(x.replace('BUILDING_HZ_', '') for x in need_or.get(k, [])),
                                                          '; '.join(sorted(replaced_by.get(k, []))) or '-'))

print('--- each target OWN ReplacementBuildings (it is replaced by these):')
for k in sorted(targets):
    if own_repl.get(k):
        print('%-34s -> %s' % (k, ', '.join(sorted(own_repl[k]))))
