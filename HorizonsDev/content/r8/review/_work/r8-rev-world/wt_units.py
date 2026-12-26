# The three live units WT merges onto: every definition (core + modules), the merge-loss tags they carry, their builds.
import glob
import os
from lxml import etree

MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
UNITS = ('UNIT_MARTIAN_WORKER', 'UNIT_LUNAR_WORKER', 'UNIT_CONSTRUCTION_SHIP')
LOSS = ('FormationType', 'CivilizationNames', 'ExtraHoverText', 'UnitCombatAttackMods', 'UnitCombatDefenseMods',
        'iAttackCombatModifier', 'iDefenseCombatModifier', 'CommandoCombatModifier')


def ln(e):
    return etree.QName(e).localname if isinstance(e.tag, str) else None


files = glob.glob(os.path.join(MOD, 'Assets', 'XML', 'Units', '*UnitInfos.xml')) + \
    glob.glob(os.path.join(MOD, 'Assets', 'Modules', '**', '*UnitInfos.xml'), recursive=True)
for f in files:
    try:
        root = etree.parse(f, etree.XMLParser(remove_comments=True, huge_tree=True)).getroot()
    except Exception:
        continue
    for u in root.iter():
        if ln(u) != 'UnitInfo':
            continue
        t = None
        for c in u:
            if ln(c) == 'Type':
                t = (c.text or '').strip()
        if t not in UNITS:
            continue
        tags = [ln(c) for c in u if ln(c)]
        builds = [(x.text or '').strip() for x in u.iter() if ln(x) == 'BuildType']
        mc = [(x.text or '').strip() for x in u.iter() if ln(x) == 'MapCategoryType']
        form = [(c.text or '').strip() for c in u if ln(c) == 'FormationType']
        print('%s in %s: %d tags, loss-tags %s, FormationType %s, maps %s, %d builds' % (
            t, os.path.relpath(f, MOD), len(tags), [x for x in tags if x in LOSS], form, mc, len(builds)))
        print('    builds:', ', '.join(b.replace('BUILD_', '') for b in builds))
