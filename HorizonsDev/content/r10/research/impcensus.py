"""Quick census of tile improvements: python impcensus.py <mod root> [name filter regex]"""
import sys, os, re, glob
import xml.etree.ElementTree as ET

root = sys.argv[1]
flt = re.compile(sys.argv[2], re.I) if len(sys.argv) > 2 else None
files = [os.path.join(root, 'Assets/XML/Terrain/CIV4ImprovementInfos.xml')] + \
    sorted(glob.glob(os.path.join(root, 'Assets/Modules/**/*CIV4ImprovementInfos.xml'), recursive=True))


def strip(tag):
    return tag.split('}')[-1]


def kids(e, name):
    return [c for c in e if strip(c.tag) == name]


def text(e, name, d=''):
    for c in e:
        if strip(c.tag) == name:
            return (c.text or '').strip()
    return d


def ylist(e, name):
    for c in e:
        if strip(c.tag) == name:
            return [(x.text or '0').strip() for x in c]
    return []


builds = {}
bfiles = [os.path.join(root, 'Assets/XML/Units/CIV4BuildInfos.xml')] + \
    sorted(glob.glob(os.path.join(root, 'Assets/Modules/**/*CIV4BuildInfos.xml'), recursive=True))
for bf in bfiles:
    if not os.path.isfile(bf):
        continue
    try:
        t = ET.parse(bf)
    except Exception as ex:
        print('PARSE FAIL', bf, ex)
        continue
    for b in t.iter():
        if strip(b.tag) == 'BuildInfo':
            imp = text(b, 'ImprovementType')
            if imp and imp != 'NONE':
                builds.setdefault(imp, []).append((text(b, 'Type'), text(b, 'PrereqTech'), text(b, 'ObsoleteTech'), text(b, 'iTime'), text(b, 'iCost')))

n = 0
for f in files:
    if '/zWIP/' in f.replace('\\', '/'):
        continue
    try:
        t = ET.parse(f)
    except Exception as ex:
        print('PARSE FAIL', f, ex)
        continue
    short = os.path.basename(f)
    for imp in t.iter():
        if strip(imp.tag) != 'ImprovementInfo':
            continue
        typ = text(imp, 'Type')
        n += 1
        if flt and not flt.search(typ):
            continue
        print('==', typ, '[%s]' % short)
        print('   yields F/P/C', ylist(imp, 'YieldChanges'), 'river', ylist(imp, 'RiverSideYieldChange'), 'irrig', ylist(imp, 'IrrigatedYieldChange'))
        for ty in imp.iter():
            if strip(ty.tag) == 'TechYieldChange':
                print('   tech', text(ty, 'PrereqTech'), ylist(ty, 'TechYields'))
        flags = [strip(c.tag) for c in imp if strip(c.tag).startswith('b') and (c.text or '').strip() == '1']
        print('   flags', ' '.join(flags))
        print('   upgrade', text(imp, 'ImprovementUpgrade'), 'time', text(imp, 'iUpgradeTime'), 'pillage', text(imp, 'ImprovementPillage'),
              'alt', [(x.text or '').strip() for a in kids(imp, 'AlternativeImprovementUpgradeTypes') for x in a])
        tm = [(text(x, 'TerrainType')) for a in kids(imp, 'TerrainMakesValids') for x in a]
        fm = [(text(x, 'FeatureType')) for a in kids(imp, 'FeatureMakesValids') for x in a]
        print('   terrains', ' '.join(x.replace('TERRAIN_', '') for x in tm))
        if fm:
            print('   features', ' '.join(x.replace('FEATURE_', '') for x in fm))
        mc = [(x.text or '').strip() for a in kids(imp, 'MapCategoryTypes') for x in a]
        print('   mapcat', mc, 'prereqtech', text(imp, 'PrereqTech'), 'culture', text(imp, 'iCulture'), 'health', text(imp, 'iHealthPercent'))
        for b in builds.get(typ, []):
            print('   build', b)
print('total improvements', n)
