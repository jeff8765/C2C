# -*- coding: utf-8 -*-
"""srdata.py - reads the live mod (core XML + the modules the MLF chain loads) for batch SR.

Used by gen_sr.py to build the unit lists of the World Races from explicit rules, so that every unit that can
really stand on a goal plot is listed - including later members of each line - and nothing that cannot.
verify_sr.py has its own, independent copy of the same rules (it does not import this file).
"""
import os, re, glob

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
MOD = os.path.dirname(HZ)
A = os.path.join(MOD, 'Assets')

try:
    from lxml import etree
except ImportError:            # pragma: no cover
    etree = None


def ln(el):
    t = el.tag
    return t.rsplit('}', 1)[-1] if isinstance(t, str) else None


def parse(p):
    return etree.parse(p, etree.XMLParser(remove_comments=True, huge_tree=True, recover=True)).getroot()


def val(el, name):
    for c in el:
        if ln(c) == name:
            return (c.text or '').strip()
    return None


def leaves(el, block, leaf):
    for c in el:
        if ln(c) == block:
            return [(x.text or '').strip() for x in c.iter() if ln(x) == leaf]
    return []


def loaded_module_dirs():
    """Leaf module folders in MLF load order (bLoad 1 only)."""
    out = []

    def walk(d):
        mlf = os.path.join(d, 'MLF_CIV4ModularLoadingControls.xml')
        if not os.path.isfile(mlf):
            out.append(d)
            return
        for m in parse(mlf).iter():
            if ln(m) == 'Module':
                dd, ld = val(m, 'Directory'), val(m, 'bLoad')
                if dd and ld == '1':
                    walk(os.path.join(d, dd))
    walk(os.path.join(A, 'Modules'))
    return out


def files_of(suffix, core_dir):
    fs = sorted(glob.glob(os.path.join(A, 'XML', core_dir, '*' + suffix)))
    for d in loaded_module_dirs():
        fs += sorted(glob.glob(os.path.join(d, '**', '*' + suffix), recursive=True))
    return [f for f in fs if not f.lower().endswith('.bak')]


def load_techs():
    out = {}
    for t in parse(os.path.join(A, 'XML', 'Technologies', 'CIV4TechInfos.xml')).iter():
        if ln(t) == 'TechInfo' and val(t, 'Type'):
            out[val(t, 'Type')] = dict(x=int(val(t, 'iGridX') or 0), era=val(t, 'Era') or '',
                                       enabled=val(t, 'bDisable') != '1')
    return out


def load_units():
    """Type -> dict of the fields the race rules need; module entries merge into earlier ones (zDepend style)."""
    units = {}
    for f in files_of('CIV4UnitInfos.xml', 'Units'):
        try:
            root = parse(f)
        except Exception:
            continue
        for u in root.iter():
            if ln(u) != 'UnitInfo' or not val(u, 'Type'):
                continue
            ty = val(u, 'Type')
            d = units.setdefault(ty, dict(type=ty, timp=[], fimp=[], tpass={}, fpass={}, maps=[], file=''))
            if val(u, 'bForceOverwrite') == '1':
                d.clear()
                d.update(dict(type=ty, timp=[], fimp=[], tpass={}, fpass={}, maps=[], file=''))
            d['file'] = os.path.relpath(f, A)
            for k in ('Description', 'Domain', 'Combat', 'PrereqTech', 'bCanMoveImpassable', 'bCanMoveAllTerrain', 'iCost',
                      'DefaultUnitAI'):
                v = val(u, k)
                if v is not None:
                    d[k] = v
            for blk, leaf, key in (('TerrainImpassableTypes', 'TerrainType', 'timp'),
                                   ('FeatureImpassableTypes', 'FeatureType', 'fimp'),
                                   ('MapCategoryTypes', 'MapCategoryType', 'maps')):
                lv = leaves(u, blk, leaf)
                if lv:
                    d[key] = lv
            for c in u:
                if ln(c) == 'TerrainPassableTechs':
                    d['tpass'] = dict((val(p, 'TerrainType'), val(p, 'PassableTech')) for p in c if ln(p) == 'TerrainPassableTech')
                if ln(c) == 'FeaturePassableTechs':
                    d['fpass'] = dict((val(p, 'FeatureType'), val(p, 'PassableTech')) for p in c if ln(p) == 'FeaturePassableTech')
    return units


def load_terrain_cats():
    """Terrain Type -> list of MapCategoryTypes (empty list = every category)."""
    cats = {}
    fs = [os.path.join(A, 'XML', 'Terrain', 'CIV4TerrainInfos.xml')] + \
        [f for d in loaded_module_dirs() for f in glob.glob(os.path.join(d, '**', '*CIV4TerrainInfos.xml'), recursive=True)]
    for f in fs:
        for t in parse(f).iter():
            if ln(t) == 'TerrainInfo' and val(t, 'Type'):
                cats[val(t, 'Type')] = leaves(t, 'MapCategoryTypes', 'MapCategoryType')
    return cats


def load_feature_flags():
    """Feature Type -> True if the feature is globally impassable (bImpassable)."""
    out = {}
    fs = [os.path.join(A, 'XML', 'Terrain', 'CIV4FeatureInfos.xml')] + \
        [f for d in loaded_module_dirs() for f in glob.glob(os.path.join(d, '**', '*CIV4FeatureInfos.xml'), recursive=True)]
    for f in fs:
        for t in parse(f).iter():
            if ln(t) == 'FeatureInfo' and val(t, 'Type'):
                out[val(t, 'Type')] = val(t, 'bImpassable') == '1'
    return out


class Live(object):
    def __init__(self):
        self.techs = load_techs()
        self.units = load_units()
        self.tcats = load_terrain_cats()
        self.fimpassable = load_feature_flags()

    def unit_live(self, u):
        pt = u.get('PrereqTech')
        if pt and (pt not in self.techs or not self.techs[pt]['enabled']):
            return False
        return True

    def tech_ok(self, t):
        return bool(t) and t in self.techs and self.techs[t]['enabled']

    def terrain_open(self, u, terrain):
        """Can unit u ever enter terrain (unit-level impassables, with an enabled pass tech) and its map category?"""
        tc = self.tcats.get(terrain, [])
        if tc and u['maps'] and not (set(tc) & set(u['maps'])):
            return False
        if terrain in u['timp']:
            return self.tech_ok(u['tpass'].get(terrain))
        return True

    def feature_open(self, u, feature):
        if feature in u['fimp'] and not self.tech_ok(u['fpass'].get(feature)):
            return False
        if self.fimpassable.get(feature) and u.get('bCanMoveImpassable') != '1':
            return False
        return True
