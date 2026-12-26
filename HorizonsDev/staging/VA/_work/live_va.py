# -*- coding: ascii -*-
"""Read-only index of the LIVE game XML, for batch VA of round 8 (verify_va.py and explore_va.py use it).
Copied from round 7's staging\\TV\\_work\\live_tv.py; only the paths and plan_techs() differ.

"Live" = what the game loads: every xml under Assets\\XML (no GameText, no Schema, no .bak) plus every module leaf
that the MLF chain switches on (rounds 1-7 of Horizons included). Comments are dropped by the parser, so
commented-out entries never count. Nothing is written anywhere.
"""
import os, re
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
VA = os.path.dirname(HERE)
TV = VA                      # name kept for code copied from round 7
HZ = os.path.dirname(os.path.dirname(VA))
MOD = os.path.dirname(HZ)
ASSETS = os.path.join(MOD, 'Assets')
XML = os.path.join(ASSETS, 'XML')
MODULES = os.path.join(ASSETS, 'Modules')
MLF = 'MLF_CIV4ModularLoadingControls.xml'

# kind -> (regex on the lower-case file name, info element)
KINDS = {
    'building': (r'(^|_)civ4buildinginfos\.xml$', 'BuildingInfo'),
    'unit': (r'(^|_)civ4unitinfos\.xml$', 'UnitInfo'),
    'unitcombat': (r'(^|_)civ4unitcombatinfos\.xml$', 'UnitCombatInfo'),
    'specialist': (r'(^|_)civ4specialistinfos\.xml$', 'SpecialistInfo'),
    'improvement': (r'(^|_)civ4improvementinfos\.xml$', 'ImprovementInfo'),
    'hurry': (r'(^|_)civ4hurryinfo\.xml$', 'HurryInfo'),
    'upkeep': (r'(^|_)civ4upkeepinfo\.xml$', 'UpkeepInfo'),
    'property': (r'(^|_)civ4propertyinfos\.xml$', 'PropertyInfo'),
    'civic': (r'(^|_)civ4civicinfos\.xml$', 'CivicInfo'),
    'civicoption': (r'(^|_)civ4civicoptioninfos\.xml$', 'CivicOptionInfo'),
    'tech': (r'(^|_)civ4techinfos\.xml$', 'TechInfo'),
    'specialbuilding': (r'(^|_)civ4specialbuildinginfos\.xml$', 'SpecialBuildingInfo'),
    'feature': (r'(^|_)civ4featureinfos\.xml$', 'FeatureInfo'),
}


def ln(el):
    t = el.tag
    if not isinstance(t, str):
        return None
    return t.rsplit('}', 1)[-1]


def parse(path):
    p = etree.XMLParser(remove_comments=True, resolve_entities=False, huge_tree=True)
    try:
        return etree.parse(path, p).getroot()
    except etree.XMLSyntaxError:
        p = etree.XMLParser(remove_comments=True, recover=True, resolve_entities=False, huge_tree=True)
        return etree.parse(path, p).getroot()


def kid(el, name):
    for c in el:
        if ln(c) == name:
            return c
    return None


def kidtxt(el, name, default=None):
    c = kid(el, name)
    if c is None or c.text is None:
        return default
    return c.text.strip()


def _mlf(d):
    p = os.path.join(d, MLF)
    if not os.path.isfile(p):
        return None
    root = parse(p)
    default = None
    for e in root.iter():
        if ln(e) == 'DefaultConfiguration':
            default = (e.text or '').strip()
            break
    out = []
    for ci in root.iter():
        if ln(ci) != 'ConfigurationInfo':
            continue
        if default is not None and kidtxt(ci, 'Type') != default:
            continue
        for m in ci.iter():
            if ln(m) == 'Module':
                out.append((kidtxt(m, 'Directory'), kidtxt(m, 'bLoad', '0') == '1'))
    return out


def module_leaves():
    leaves = []

    def walk(d):
        m = _mlf(d)
        if m is None:
            leaves.append(d)
            return
        for sub, on in m:
            p = os.path.join(d, sub)
            if on and os.path.isdir(p):
                walk(p)
    walk(MODULES)
    return leaves


def live_files():
    out = []
    for base, dirs, files in os.walk(XML):
        low = base.lower()
        if os.sep + 'gametext' in low or os.sep + 'schema' in low:
            continue
        for f in files:
            if f.lower().endswith('.xml'):
                out.append(os.path.join(base, f))
    for d in module_leaves():
        for base, dirs, files in os.walk(d):
            for f in files:
                if f.lower().endswith('.xml') and f != MLF:
                    out.append(os.path.join(base, f))
    return out


class Live(object):
    def __init__(self):
        self.files = live_files()
        self._cache = {}

    def infos(self, kind):
        """Type -> (element of the FIRST definition, file). Later entries of the same Type are module merges."""
        if kind in self._cache:
            return self._cache[kind]
        rx, elem = KINDS[kind]
        rx = re.compile(rx)
        out = {}
        files = [f for f in self.files if rx.search(os.path.basename(f).lower())]
        # core first, then modules (the engine's order); inside each group by path
        files.sort(key=lambda f: (0 if f.startswith(XML) else 1, f.upper()))
        for f in files:
            root = parse(f)
            for e in root.iter():
                if ln(e) != elem:
                    continue
                t = kidtxt(e, 'Type')
                if t and t not in out:
                    out[t] = (e, f)
        self._cache[kind] = out
        return out

    def types(self, kind):
        return set(self.infos(kind))

    def flavors(self):
        root = parse(os.path.join(XML, 'GlobalTypes.xml'))
        return set((e.text or '').strip() for e in root.iter() if ln(e) == 'FlavorType')

    def techs(self):
        """tech -> dict(era, x, y, disabled)"""
        if 'techd' in self._cache:
            return self._cache['techd']
        out = {}
        for t, (e, f) in self.infos('tech').items():
            out[t] = dict(era=kidtxt(e, 'Era', ''), x=int(kidtxt(e, 'iGridX', '-1') or -1), y=int(kidtxt(e, 'iGridY', '-1') or -1),
                          disabled=kidtxt(e, 'bDisable', '0') == '1')
        self._cache['techd'] = out
        return out

    def texts(self):
        """Every live text key -> English text (core GameText folder and module GameText folders)."""
        if 'texts' in self._cache:
            return self._cache['texts']
        out = {}
        for base, dirs, files in os.walk(os.path.join(XML, 'GameText')):
            for f in files:
                if not f.lower().endswith('.xml'):
                    continue
                try:
                    root = parse(os.path.join(base, f))
                except Exception:
                    continue
                for te in root.iter():
                    if ln(te) != 'TEXT':
                        continue
                    k = kidtxt(te, 'Tag')
                    en = kid(te, 'English')
                    if k is None or en is None:
                        continue
                    v = en.text
                    if v is None or not v.strip():
                        tx = kid(en, 'Text')
                        v = tx.text if tx is not None else ''
                    out.setdefault(k, (v or '').strip())
        self._cache['texts'] = out
        return out


def read_rows(p):
    rows = []
    with open(p, encoding='utf-8') as f:
        head = f.readline().rstrip('\r\n').split('\t')
        for line in f:
            if line.strip():
                rows.append(dict(zip(head, line.rstrip('\r\n').split('\t'))))
    return rows


def plan_techs():
    """TECH_HZ_* of round 8: (draft, final) dicts type -> era. draft = content\\r8\\TECH_DRAFT_R8.tsv (names and Types
    final, cells not), final = the round-8 rows of content\\r8\\TECH_PLAN_R8.tsv once the architect has delivered them."""
    r8 = os.path.join(HZ, 'content', 'r8')
    out, final = {}, {}
    p = os.path.join(r8, 'TECH_DRAFT_R8.tsv')
    if os.path.isfile(p):
        for r in read_rows(p):
            if r.get('type', '').startswith('TECH_HZ_'):
                out[r['type']] = r.get('era', '').upper()
    p = os.path.join(r8, 'TECH_PLAN_R8.tsv')
    if os.path.isfile(p):
        for r in read_rows(p):
            if r.get('round') == '8':
                final[r['type']] = r['era'].upper()
    return out, final


def tree_r8():
    """content\\r8\\tech_tree_r8.tsv: the live tree after round 7's weave -> type -> dict(name, era, x)"""
    out = {}
    for r in read_rows(os.path.join(HZ, 'content', 'r8', 'tech_tree_r8.tsv')):
        try:
            x = int(r.get('iGridX', '-1'))
        except ValueError:
            x = -1
        out[r['type']] = dict(name=r.get('name', ''), era=r.get('era', '').upper(), x=x, enabled=r.get('enabled') == 'yes')
    return out
