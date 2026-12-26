# -*- coding: ascii -*-
"""READ-ONLY look at the live game for batch MF (writes nothing).

    python live_mf.py features      every live feature whose TerrainBooleans name Mercury / Asteroid Surface /
                                    Inner Solar System / Sun, with bNoImprovement and iAppearance; natural wonders too
    python live_mf.py units         loss-prone tags (merge-entry losses) of the three live work units, in every file
    python live_mf.py coord         every entry of BUILDING_DYSON_SWARM_COORDINATOR / TECH_KARDASHEV_ASCENSION (all files)
"""
import io, os, sys, glob
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
MOD = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..', '..', '..'))
ASSETS = os.path.join(MOD, 'Assets')


def xml_files(suffix):
    out = []
    for root, _, files in os.walk(ASSETS):
        for fn in files:
            if fn.lower().endswith(suffix.lower()):
                out.append(os.path.join(root, fn))
    return sorted(out)


def entries(suffix, tag):
    parser = etree.XMLParser(remove_comments=True, recover=True)
    for p in xml_files(suffix):
        try:
            root = etree.parse(p, parser).getroot()
        except Exception:
            continue
        for el in root.iter():
            if isinstance(el.tag, str) and el.tag.split('}')[-1] == tag:
                yield p, el


def child(el, name):
    for c in el:
        if isinstance(c.tag, str) and c.tag.split('}')[-1] == name:
            return c
    return None


def text(el, name):
    c = child(el, name)
    return (c.text or '').strip() if c is not None else ''


def features():
    want = ('TERRAIN_MERCURY', 'TERRAIN_ASTEROID_SURFACE', 'TERRAIN_INNER_SOLAR_SYSTEM', 'TERRAIN_SUN')
    for p, el in entries('FeatureInfos.xml', 'FeatureInfo'):
        t = text(el, 'Type')
        tb = child(el, 'TerrainBooleans')
        terr = []
        if tb is not None:
            for b in tb:
                if isinstance(b.tag, str):
                    tt = text(b, 'TerrainType')
                    if tt in want and text(b, 'bTerrain') == '1':
                        terr.append(tt)
        if terr or 'CALORIS' in t:
            print('%-40s noImpr=%s noCity=%s appear=%s %s  %s' % (t, text(el, 'bNoImprovement') or '0', text(el, 'bNoCity') or '0',
                                                              text(el, 'iAppearance') or '-', ','.join(terr),
                                                              os.path.relpath(p, MOD)))


def units():
    lost = ('FormationType', 'CivilizationNames', 'ExtraHoverText', 'iAttackCombatModifier', 'iDefenseCombatModifier')
    for p, el in entries('UnitInfos.xml', 'UnitInfo'):
        t = text(el, 'Type')
        if t in ('UNIT_HZ_SWARM_RIGGER', 'UNIT_HZ_ORBITAL_ASSEMBLY_SWARM', 'UNIT_HZ_BELT_PROSPECTOR'):
            print(t, os.path.relpath(p, MOD), dict((x, text(el, x)) for x in lost if child(el, x) is not None))


def coord():
    lost_b = ('GreatPeopleUnitType', 'PropertySpawnUnit', 'bFreshWater', 'iDCMAirbombMission')
    for p, el in entries('BuildingInfos.xml', 'BuildingInfo'):
        if text(el, 'Type') == 'BUILDING_DYSON_SWARM_COORDINATOR':
            print('BUILDING', os.path.relpath(p, MOD), 'iCost', text(el, 'iCost'), 'lost-prone:',
                  dict((x, text(el, x)) for x in lost_b if child(el, x) is not None),
                  'tags:', [c.tag for c in el if isinstance(c.tag, str)])
    for p, el in entries('TechInfos.xml', 'TechInfo'):
        if text(el, 'Type') == 'TECH_KARDASHEV_ASCENSION':
            print('TECH', os.path.relpath(p, MOD), 'iCost', text(el, 'iCost'),
                  'tags:', [c.tag for c in el if isinstance(c.tag, str)])


if __name__ == '__main__':
    {'features': features, 'units': units, 'coord': coord}[sys.argv[1]]()
