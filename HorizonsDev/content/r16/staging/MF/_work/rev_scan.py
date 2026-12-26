# -*- coding: ascii -*-
"""REVIEW (r16-rev-x), READ-ONLY scan of the live game: what could touch a berth / field / veil / quarry plot.

    python rev_scan.py builds     every live build with FeatureChange / TerrainChange / PlotTypeChange / RiverChannel,
                                  its improvement and that improvement's valid terrains / features
    python rev_scan.py imps       every live improvement valid on the four terrains (TerrainMakesValid), bNoImprovement bypass
    python rev_scan.py events     every live EventInfo with FeatureType / iFeatureChange / TerrainType change
"""
import os, sys
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
MOD = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..', '..', '..'))
ASSETS = os.path.join(MOD, 'Assets')
T4 = ('TERRAIN_INNER_SOLAR_SYSTEM', 'TERRAIN_SUN', 'TERRAIN_MERCURY', 'TERRAIN_ASTEROID_SURFACE')


def files(suffix):
    for root, _, fs in os.walk(ASSETS):
        for fn in fs:
            if fn.lower().endswith(suffix.lower()):
                yield os.path.join(root, fn)


def entries(suffix, tag):
    parser = etree.XMLParser(remove_comments=True, recover=True)
    for p in sorted(files(suffix)):
        try:
            root = etree.parse(p, parser).getroot()
        except Exception:
            continue
        for el in root.iter():
            if isinstance(el.tag, str) and el.tag.split('}')[-1] == tag:
                yield p, el


def ln(el):
    return el.tag.split('}')[-1] if isinstance(el.tag, str) else ''


def child(el, name):
    for c in el:
        if ln(c) == name:
            return c
    return None


def text(el, name):
    c = child(el, name)
    return (c.text or '').strip() if c is not None else ''


def desc(el, name):
    return [(d.text or '').strip() for d in el.iter() if ln(d) == name]


def improvements():
    imps = {}
    for p, el in entries('ImprovementInfos.xml', 'ImprovementInfo'):
        t = text(el, 'Type')
        tv = []
        tmv = child(el, 'TerrainMakesValids')
        if tmv is not None:
            for x in tmv:
                if text(x, 'bMakesValid') == '1':
                    tv.append(text(x, 'TerrainType'))
        fv = []
        fmv = child(el, 'FeatureMakesValids')
        if fmv is not None:
            for x in fmv:
                if text(x, 'bMakesValid') == '1':
                    fv.append(text(x, 'FeatureType'))
        d = imps.setdefault(t, {'tv': set(), 'fv': set(), 'files': [], 'peak': '0', 'water': '0', 'mapcat': set(), 'bonusmv': 0})
        d['tv'].update(tv); d['fv'].update(fv); d['files'].append(os.path.relpath(p, ASSETS))
        if text(el, 'bPeakMakesValid') == '1' or text(el, 'bPeakImprovement') == '1':
            d['peak'] = '1'
        if text(el, 'bWaterImprovement') == '1':
            d['water'] = '1'
        d['mapcat'].update(desc(el, 'MapCategoryType'))
        if child(el, 'BonusTypeStructs') is not None:
            d['bonusmv'] = 1
        for tag in ('bHillsMakesValid', 'bFreshWaterMakesValid', 'bRiverSideMakesValid'):
            if text(el, tag) == '1':
                d.setdefault('other', set()).add(tag)
    return imps


def builds():
    imps = improvements()
    for p, el in entries('BuildInfos.xml', 'BuildInfo'):
        t = text(el, 'Type')
        fc, tc, pc, rc = text(el, 'FeatureChange'), text(el, 'TerrainChange'), text(el, 'PlotTypeChange'), text(el, 'iRiverChannel')
        if not ((fc and fc != 'NONE') or (tc and tc != 'NONE') or (pc and pc not in ('NONE', 'NO_PLOT')) or (rc and rc != '0')):
            continue
        im = text(el, 'ImprovementType')
        info = imps.get(im)
        iv = ''
        if info:
            iv = 'tv=%s fv=%s peak=%s water=%s mapcat=%s other=%s bonus=%s' % (
                sorted(info['tv'] & set(T4)) or len(info['tv']), sorted(info['fv']), info['peak'], info['water'],
                sorted(info['mapcat']), sorted(info.get('other', [])), info['bonusmv'])
        print('%s | tech=%s | impr=%s | FC=%s TC=%s PC=%s RC=%s | %s | %s' % (
            t, text(el, 'PrereqTech'), im or '-', fc or '-', tc or '-', pc or '-', rc or '-', iv, os.path.relpath(p, ASSETS)))


def imps_cmd():
    for t, d in sorted(improvements().items()):
        hit = d['tv'] & set(T4)
        if hit or 'FEATURE_ASTEROIDS' in d['fv']:
            print(t, sorted(hit), 'fv=', sorted(d['fv']), d['files'])


def events():
    for p, el in entries('EventInfos.xml', 'EventInfo'):
        f, fc, tc = text(el, 'FeatureType'), text(el, 'iFeatureChange'), text(el, 'TerrainType')
        if (f and f != 'NONE') or (fc and fc != '0') or (tc and tc != 'NONE' and tc):
            print(text(el, 'Type'), 'Feature=%s change=%s Terrain=%s' % (f, fc, tc), os.path.relpath(p, ASSETS))


if __name__ == "__main__" and sys.argv[1] != "triggers":
    {'builds': builds, 'imps': imps_cmd, 'events': events}[sys.argv[1]]()


def triggers():
    want = set(sys.argv[2].split(','))
    for p, el in entries('EventTriggerInfos.xml', 'EventTriggerInfo'):
        evs = set(desc(el, 'Event'))
        if evs & want:
            print(text(el, 'Type'), sorted(evs & want), 'feat=', desc(el, 'FeatureType'), 'terr=', desc(el, 'TerrainType'),
                  'pick=', text(el, 'bPickPlot'), 'w=', text(el, 'iWeight'), os.path.relpath(p, ASSETS))


if __name__ == '__main__' and sys.argv[1] == 'triggers':
    triggers()
