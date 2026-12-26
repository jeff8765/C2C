# -*- coding: utf-8 -*-
"""Loads the INSTALLED game's buildings, technologies, eras, properties and English texts with the module merge rules
of the C2C loader, as plain Python data (cached in _work\\cache\\game.pickle).

Merge rules (DLL source HorizonsDev\\engine\\c2c\\Sources; memory notes c2c-merge-entry-losses / replacement-chains):
  * files load core Assets\\XML first, then the module leaf folders in MLF order (inventory.py), each folder's files in
    upper-case name order (a folder's zDepend_* files therefore load after its other files);
  * an entry whose Type is new defines it; bForceOverwrite=1 on a later entry WIPES the earlier one (CvXMLLoadUtilitySet
    .cpp 1631-1643 reads a new object; with bForceOverwrite nothing is copied back);
  * any other repeat is a sparse merge: the new object gets copyNonDefaults(old) - a scalar keeps the new value unless
    it is the default (0 / empty / NONE), arrays merge per element (non-zero new wins), keyed lists (IDValueMaps, pairs)
    are united by key, PropertyManipulators are APPENDED, plain lists united;
    GreatPeopleUnitType, PropertySpawnUnit, bFreshWater, iDCMAirbombMission are LOST unless restated (no copy line in
    CvBuildingInfo::copyNonDefaults);
  * entries with <ReplacementID> are conditional replacements and are kept apart (not applied);
  * bForceDelete removes the Type.
"""
import io
import os
import pickle
import re
import sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import inventory as INV  # noqa: E402

CACHE = os.path.join(HERE, 'cache', 'game.pickle')
LOST_ON_MERGE = ('GreatPeopleUnitType', 'PropertySpawnUnit', 'bFreshWater', 'iDCMAirbombMission')
NEG1_DEFAULT = ('iCost', 'iMaxGlobalInstances', 'iMaxTeamInstances', 'iMaxPlayerInstances', 'iExtraPlayerInstances',
                'iObsoleteSafeDistance', 'iCostSizeModifier', 'iCostCountModifier', 'iCostMaterialsModifier',
                'iCostComplexityModifier', 'iAIWeight', 'iGridX', 'iGridY')
WANT = {'BuildingInfo': 'building', 'TechInfo': 'tech', 'EraInfo': 'era', 'PropertyInfo': 'property',
        'SpecialistInfo': 'specialist', 'BonusInfo': 'bonus', 'TerrainInfo': 'terrain', 'UnitInfo': 'unit',
        'MapCategoryInfo': 'mapcategory', 'ProjectInfo': 'project', 'CivicInfo': 'civic'}


def ln(tag):
    return tag.rsplit('}', 1)[-1] if isinstance(tag, str) else None


def plain(el):
    ch = [c for c in el if isinstance(c.tag, str)]
    if not ch:
        return (el.text or '').strip()
    return [(ln(c.tag), plain(c)) for c in ch]


def entry(el):
    d = {}
    for c in el:
        n = ln(c.tag)
        if n is None or n in d:          # first occurrence wins (GetOptionalChildXmlValByName)
            continue
        d[n] = plain(c)
    return d


def is_default(tag, v):
    if isinstance(v, list):
        return len(v) == 0
    if v in ('', 'NONE', '0'):
        return True
    return v == '-1' and tag in NEG1_DEFAULT


def merge_value(tag, old, new):
    if isinstance(new, str) or isinstance(old, str):
        return old if is_default(tag, new) else new
    if tag == 'PropertyManipulators':
        return list(old) + list(new)
    leaf_tags = set(t for t, v in new + old if isinstance(v, str))
    if len(leaf_tags) == 1 and all(isinstance(v, str) for t, v in new + old):
        lt = list(leaf_tags)[0]
        if lt.startswith('i'):                     # numeric array: per element, a non-zero new value wins
            n = max(len(old), len(new))
            out = []
            for i in range(n):
                nv = new[i][1] if i < len(new) else '0'
                ov = old[i][1] if i < len(old) else '0'
                out.append((lt, ov if nv in ('', '0') else nv))
            return out
        seen = [v for t, v in old]                 # list of names: united
        return list(old) + [(t, v) for t, v in new if v not in seen]

    def key(item):
        t, v = item
        if isinstance(v, str):
            return (t, v)
        for t2, v2 in v:
            if isinstance(v2, str):
                return (t, t2, v2)
        return (t, repr(v))
    out = list(old)
    idx = {key(x): i for i, x in enumerate(out)}
    for x in new:
        k = key(x)
        if k in idx:
            out[idx[k]] = x
        else:
            idx[k] = len(out)
            out.append(x)
    return out


def load_kind_files(files, origin_of, recs, log):
    for path in files:
        try:
            root = ET.parse(path).getroot()
        except ET.ParseError as e:
            log.append(('PARSE', path, str(e)))
            continue
        for el in root.iter():
            kind = WANT.get(ln(el.tag))
            if kind is None:
                continue
            d = entry(el)
            t = d.get('Type')
            if not isinstance(t, str) or not t:
                continue
            if 'ReplacementID' in d:
                log.append(('REPLACEMENT', kind, t, path))
                continue
            key = (kind, t)
            src = origin_of(path)
            if d.get('bForceDelete') == '1':
                recs.pop(key, None)
                log.append(('DELETE', kind, t, path))
                continue
            if key not in recs:
                recs[key] = {'tags': d, 'file': path, 'src': src, 'merges': [], 'force': []}
                continue
            r = recs[key]
            if d.get('bForceOverwrite') == '1':
                r['force'].append((src, path, r['file']))
                r['tags'] = d
                r['file'] = path
                continue
            old = r['tags']
            if kind == 'building':
                for lost in LOST_ON_MERGE:
                    if lost in old and lost not in d:
                        old.pop(lost)
                        log.append(('LOST', t, lost, path))
            for k, v in d.items():
                if k == 'Type':
                    continue
                old[k] = merge_value(k, old[k], v) if k in old else v
            r['merges'].append((src, path, sorted(k for k in d if k != 'Type')))


def load_texts(files):
    text = {}
    for path in files:
        b = os.path.basename(path).lower()
        if 'text' not in b and os.sep + 'gametext' not in path.lower():
            continue
        try:
            root = ET.parse(path).getroot()
        except ET.ParseError:
            continue
        for t in root.iter():
            if ln(t.tag) != 'TEXT':
                continue
            tag = en = None
            for c in t:
                n = ln(c.tag)
                if n == 'Tag':
                    tag = (c.text or '').strip()
                elif n == 'English':
                    inner = [x for x in c if ln(x.tag) == 'Text']
                    en = ((inner[0].text if inner else c.text) or '').strip()
            if tag and en:
                text[tag] = en
    return text


BATCH_RE = re.compile(r'^(?:zDepend_)?Horizons_([A-Z0-9]{2})_', re.I)


def build(rescan=False):
    inv = INV.load(rescan)
    recs = {}
    log = []

    def core_src(p):
        return 'core'

    def mod_src(p):
        m = inv['module_of'].get(p, '?')
        if m == 'Horizons':
            b = BATCH_RE.match(os.path.basename(p))
            return 'Horizons:' + (b.group(1).upper() if b else '?')
        return 'module:' + m
    load_kind_files(inv['core'], core_src, recs, log)
    load_kind_files(inv['modules'], mod_src, recs, log)
    text = load_texts(inv['core'] + inv['modules'])
    data = {'recs': recs, 'log': log, 'text': text, 'inv_built': inv['built']}
    os.makedirs(os.path.dirname(CACHE), exist_ok=True)
    with open(CACHE, 'wb') as f:
        pickle.dump(data, f, protocol=pickle.HIGHEST_PROTOCOL)
    return data


def load(rebuild=False, rescan=False):
    if rebuild or rescan or not os.path.isfile(CACHE):
        return build(rescan)
    with open(CACHE, 'rb') as f:
        return pickle.load(f)


if __name__ == '__main__':
    import collections
    d = build('--rescan' in sys.argv)
    c = collections.Counter(k for k, t in d['recs'])
    print(dict(c))
    print('texts', len(d['text']))
    print(collections.Counter(x[0] for x in d['log']))
