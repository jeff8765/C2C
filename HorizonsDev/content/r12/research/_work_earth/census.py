# census of map-changing builds / canal improvements in the LIVE XML (read only)
import re, glob, os, sys
MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
A = os.path.join(MOD, 'Assets')

def blank(s):
    return re.sub(r'<!--.*?-->', lambda m: ' ' * len(m.group(0)), s, flags=re.S)

def files(pat):
    out = glob.glob(os.path.join(A, 'XML', '**', pat), recursive=True)
    out += glob.glob(os.path.join(A, 'Modules', '**', pat), recursive=True)
    return out

def entries(pat, tag):
    for f in files(pat):
        s = blank(open(f, encoding='utf-8', errors='replace').read())
        for m in re.finditer(r'<%s>(.*?)</%s>' % (tag, tag), s, re.S):
            b = m.group(1)
            t = re.search(r'<Type>(.*?)</Type>', b)
            yield os.path.relpath(f, A), (t.group(1) if t else '?'), b

def g(b, t):
    m = re.search(r'<%s>(.*?)</%s>' % (t, t), b, re.S)
    return m.group(1).strip() if m else None

out = []
# disabled techs
dis = set()
for f, t, b in entries('*TechInfos*.xml', 'TechInfo'):
    if g(b, 'bDisable') == '1':
        dis.add(t)
out.append('disabled techs: %d' % len(dis))

out.append('\n== builds with TerrainChange / FeatureChange')
for f, t, b in entries('*BuildInfos*.xml', 'BuildInfo'):
    tc, fc = g(b, 'TerrainChange'), g(b, 'FeatureChange')
    if tc or fc:
        tech = g(b, 'PrereqTech')
        imp = g(b, 'ImprovementType')
        mc = re.findall(r'<MapCategoryType>(.*?)</MapCategoryType>', b)
        rm = re.findall(r'<FeatureType>(.*?)</FeatureType>\s*<PrereqTech>[^<]*</PrereqTech>\s*<iTime>[^<]*</iTime>\s*<iProduction>[^<]*</iProduction>\s*<bRemove>1', b)
        out.append('%s | %s | terrain=%s feature=%s imp=%s tech=%s%s time=%s mapcat=%s | %s' % (
            t, f, tc, fc, imp, tech, ' (DISABLED)' if tech in dis else '', g(b, 'iTime'), ','.join(mc), ''))

out.append('\n== improvements with bCanMoveSeaUnits / bActsAsCity / bPlacesTerrain / bPlacesFeature')
for f, t, b in entries('*ImprovementInfos*.xml', 'ImprovementInfo'):
    flags = [k for k in ('bCanMoveSeaUnits', 'bActsAsCity', 'bPlacesTerrain', 'bPlacesFeature', 'bGraphicalOnly', 'bRequiresRiverSide', 'bRiverSideMakesValid', 'bCarriesIrrigation', 'bWater') if g(b, k) == '1']
    if any(k in flags for k in ('bCanMoveSeaUnits', 'bActsAsCity', 'bPlacesTerrain', 'bRequiresRiverSide')):
        out.append('%s | %s | %s | tech=%s' % (t, f, ','.join(flags), g(b, 'PrereqTech')))

out.append('\n== anything named CANAL / POLDER / DAM / RESERVOIR / LEVEE / TERRACE / QANAT / DIKE / DYKE')
pat = re.compile(r'CANAL|POLDER|_DAM\b|_DAM_|RESERVOIR|LEVEE|TERRACE|QANAT|DIKE|DYKE|IRRIGATION_CHANNEL|_DITCH|AQUEDUCT_MAP', re.I)
for p, tag in (('*BuildInfos*.xml', 'BuildInfo'), ('*ImprovementInfos*.xml', 'ImprovementInfo'), ('*RouteInfos*.xml', 'RouteInfo'), ('*FeatureInfos*.xml', 'FeatureInfo'), ('*TerrainInfos*.xml', 'TerrainInfo'), ('*BuildingInfos*.xml', 'BuildingInfo'), ('*ProjectInfo*.xml', 'ProjectInfo')):
    for f, t, b in entries(p, tag):
        if pat.search(t):
            out.append('%s | %s | %s | tech=%s' % (tag, t, f, g(b, 'PrereqTech') or g(b, 'TechPrereq')))

out.append('\n== route infos (types and sea flags)')
for f, t, b in entries('*RouteInfos*.xml', 'RouteInfo'):
    out.append('%s | %s | seaTunnel=%s' % (t, f, g(b, 'bSeaTunnel')))

open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'census.txt'), 'w').write('\n'.join(out))
print(len(out))
