"""Summary of every station / finale / marker / event-only building of the destiny batches (r8-rev-destiny)."""
import glob, os, re, sys
import xml.etree.ElementTree as ET

HZ = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev"
NS = ''

def strip(tag):
    return tag.split('}')[-1]

def kids(el, name):
    return [c for c in el if strip(c.tag) == name]

def val(el, name, default=None):
    for c in el:
        if strip(c.tag) == name:
            return (c.text or '').strip()
    return default

def find_all(el, name):
    return [c for c in el.iter() if strip(c.tag) == name]

batches = sys.argv[1:] or ['DK', 'DC', 'DG', 'DV', 'DS', 'DF', 'DA']
for b in batches:
    for f in glob.glob(os.path.join(HZ, 'staging', b, 'Modules', 'Horizons', '*_CIV4BuildingInfos.xml')):
        root = ET.parse(f).getroot()
        for bi in find_all(root, 'BuildingInfo'):
            t = val(bi, 'Type')
            vt = [(val(v, 'VictoryType'), val(v, 'iThreshold')) for v in find_all(bi, 'VictoryThreshold')]
            vp = val(bi, 'VictoryPrereq')
            cost = val(bi, 'iCost')
            tech = val(bi, 'PrereqTech')
            mg = val(bi, 'iMaxGlobalInstances')
            mp = val(bi, 'iMaxPlayerInstances')
            nc = val(bi, 'bNeverCapture')
            cp = val(bi, 'iConquestProb')
            ni = val(bi, 'bNukeImmune')
            hurry = val(bi, 'iHurryCostModifier')
            pab = [(val(p, 'BuildingType'), val(p, 'iNumBuildingNeeded')) for p in find_all(bi, 'PrereqBuilding')]
            pic = [ (c.text or '').strip() for p in find_all(bi, 'PrereqInCityBuildings') for c in p]
            scal = val(bi, 'bForceNoPrereqScaling')
            obs = val(bi, 'ObsoleteTech')
            dv = val(bi, 'DiploVoteType')
            mc = [(c.text or '').strip().replace('MAPCATEGORY_', '') for c in find_all(bi, 'MapCategoryType')]
            interesting = vt or vp or cost == '-1' or mg == '1' or mp == '1' or dv
            if not interesting:
                continue
            kind = 'WW' if mg == '1' else ('NW' if mp == '1' else ('MARK' if cost == '-1' else 'REG'))
            print('%s %-40s %-4s cost=%-7s tech=%-34s vt=%s vp=%s nc=%s cp=%s ni=%s hurry=%s obs=%s dv=%s' % (
                b, t, kind, cost, tech, vt, vp, nc, cp, ni, hurry, obs, dv))
            if pab:
                print('      PrereqAmount=%s noScale=%s' % (pab, scal))
            if pic:
                print('      InCity=%s' % pic)
            print('      map=%s' % ','.join(mc))
