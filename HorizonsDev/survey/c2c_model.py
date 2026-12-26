# -*- coding: utf-8 -*-
"""
READ-ONLY model builder for the Caveman2Cosmos survey.
Builds a merged in-memory model of every LOADED building and every tech.
Nothing under the mod directory is written to.
"""
import os
import re
import sys
from collections import OrderedDict, defaultdict
from lxml import etree

MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
ASSETS = os.path.join(MOD, "Assets")
XML = os.path.join(ASSETS, "XML")
MODULES = os.path.join(ASSETS, "Modules")
OUT = os.path.dirname(os.path.abspath(__file__))

MLF_NAME = "MLF_CIV4ModularLoadingControls.xml"

parse_notes = []      # (path, error) for files that needed recover=True
notes = []            # free-form diagnostics


def rel(path):
    """Path relative to the mod root (for display)."""
    try:
        return os.path.relpath(path, MOD)
    except ValueError:
        return path


def parse_xml(path):
    parser = etree.XMLParser(remove_comments=True, resolve_entities=False, huge_tree=True)
    try:
        return etree.parse(path, parser).getroot()
    except etree.XMLSyntaxError as e:
        parse_notes.append((rel(path), str(e)))
        parser = etree.XMLParser(remove_comments=True, recover=True, resolve_entities=False, huge_tree=True)
        return etree.parse(path, parser).getroot()


def ln(el):
    """local (namespace-free) tag name; None for comments / PIs."""
    t = el.tag
    if not isinstance(t, str):
        return None
    return t.rsplit('}', 1)[-1]


def kids(el, name=None):
    for c in el:
        n = ln(c)
        if n is None:
            continue
        if name is None or n == name:
            yield c


def kid(el, name):
    for c in kids(el, name):
        return c
    return None


def txt(el):
    if el is None:
        return None
    return (el.text or '').strip()


def kidtxt(el, name, default=None):
    c = kid(el, name)
    if c is None:
        return default
    return txt(c)


def descend(root, name):
    """All descendants with a given local name."""
    for e in root.iter():
        if ln(e) == name:
            yield e


# ----------------------------------------------------------------------------
# Modular loading (MLF)
# ----------------------------------------------------------------------------
def read_mlf(dirpath):
    """Returns list of (Directory, bLoad) for the default configuration, or None if no MLF."""
    p = os.path.join(dirpath, MLF_NAME)
    if not os.path.isfile(p):
        return None
    root = parse_xml(p)
    default = None
    for e in descend(root, 'DefaultConfiguration'):
        default = txt(e)
        break
    out = []
    for ci in descend(root, 'ConfigurationInfo'):
        if default is not None and kidtxt(ci, 'Type') != default:
            continue
        for m in descend(ci, 'Module'):
            d = kidtxt(m, 'Directory')
            b = kidtxt(m, 'bLoad', '0')
            out.append((d, b == '1'))
    return out


def _excluded(path):
    """True for paths inside a module named in the HZ_EXCLUDE environment variable (comma separated folder names).
    Used to rebuild the validator references as if the Horizons pack were not installed."""
    names = [n.strip().lower() for n in os.environ.get('HZ_EXCLUDE', '').split(',') if n.strip()]
    parts = [x.lower() for x in os.path.normpath(path).split(os.sep)]
    return any(n in parts for n in names)


def module_leaf_dirs(order='listed'):
    """
    Enabled module leaf directories.
    order='listed' : depth-first, in listed order (as described in the task brief)
    order='bfs'    : breadth-first by MLF depth (how the WoC MLF loader is believed to iterate)
    Returns (leaves, disabled) where leaves = [abs dir], disabled = [abs dir that is bLoad=0]
    """
    disabled = []
    if order == 'listed':
        leaves = []

        def walk(d):
            mlf = read_mlf(d)
            if mlf is None:
                if not _excluded(d):
                    leaves.append(d)
                return
            for sub, on in mlf:
                p = os.path.join(d, sub)
                if not on:
                    disabled.append(p)
                    continue
                if not os.path.isdir(p):
                    notes.append("MLF lists missing directory: %s" % rel(p))
                    continue
                walk(p)
        walk(MODULES)
        return leaves, disabled
    else:
        leaves = []
        level = [MODULES]
        while level:
            nxt = []
            for d in level:
                mlf = read_mlf(d)
                for sub, on in mlf:
                    p = os.path.join(d, sub)
                    if not on:
                        disabled.append(p)
                        continue
                    if not os.path.isdir(p):
                        continue
                    if os.path.isfile(os.path.join(p, MLF_NAME)):
                        nxt.append(p)
                    else:
                        leaves.append(p)
            level = nxt
        return leaves, disabled


def files_matching(dirpath, suffix, recursive=True):
    """Files named *<suffix> (case-insensitive, exact end => .bak excluded), sorted like NTFS (upper-case)."""
    out = []
    suf = suffix.lower()
    if recursive:
        for base, dirs, files in os.walk(dirpath):
            dirs.sort(key=lambda s: s.upper())
            for f in files:
                if f.lower().endswith(suf):
                    out.append(os.path.join(base, f))
    else:
        for f in os.listdir(dirpath):
            p = os.path.join(dirpath, f)
            if os.path.isfile(p) and f.lower().endswith(suf):
                out.append(p)
    out.sort(key=lambda s: s.upper())
    return out


def files_in_mlf_dirs_directly():
    """Info files sitting directly inside a directory that has an MLF (those are not in any leaf)."""
    out = []
    for base, dirs, files in os.walk(MODULES):
        if MLF_NAME in files:
            for f in files:
                if f != MLF_NAME and f.lower().endswith('.xml'):
                    out.append(os.path.join(base, f))
    return out


# ----------------------------------------------------------------------------
# Generic info loading with WoC-style merge semantics
# ----------------------------------------------------------------------------
class Entry(object):
    __slots__ = ('type', 'tags', 'defined_in', 'patched_by', 'force_overwritten_by', 'dup_tags', 'history')

    def __init__(self, type_):
        self.type = type_
        self.tags = OrderedDict()     # local tag name -> lxml element (first occurrence within its defining entry)
        self.defined_in = None        # file that supplies the surviving base definition
        self.patched_by = []          # files that sparsely patched it afterwards
        self.force_overwritten_by = []
        self.dup_tags = []            # tags that occurred twice inside one entry
        self.history = []             # [(file, 'define'|'patch'|'force')]

    def get(self, name, default=None):
        e = self.tags.get(name)
        if e is None:
            return default
        return txt(e)

    def el(self, name):
        return self.tags.get(name)

    def list(self, name, child=None):
        e = self.tags.get(name)
        if e is None:
            return []
        return [txt(c) for c in kids(e, child)]


def entry_tags(info_el):
    tags = OrderedDict()
    dups = []
    for c in kids(info_el):
        n = ln(c)
        if n in tags:
            dups.append(n)
            continue  # first occurrence wins (GetOptionalChildXmlValByName finds the first)
        tags[n] = c
    return tags, dups


def load_infos(file_list, info_tag, merged=None, log=None):
    """
    file_list: [abs path] in load order.
    Merge: same Type again => sparse patch (tags present override), unless bForceOverwrite=1 => wipe.
    Entries carrying <ReplacementID> are conditional replacements and are kept apart.
    """
    if merged is None:
        merged = OrderedDict()
    if log is None:
        log = defaultdict(list)
    for path in file_list:
        root = parse_xml(path)
        n_here = 0
        for info in descend(root, info_tag):
            tags, dups = entry_tags(info)
            t = txt(tags.get('Type'))
            if not t:
                log['no_type'].append(rel(path))
                continue
            n_here += 1
            if 'ReplacementID' in tags:
                log['replacement'].append((t, txt(tags['ReplacementID']), rel(path)))
                continue
            if txt(tags.get('bForceDelete')) == '1':
                log['force_delete'].append((t, rel(path)))
                merged.pop(t, None)
                continue
            if 'AndDependencyTypes' in tags or 'OrDependencyTypes' in tags:
                log['dependency'].append((t, rel(path)))
            force = txt(tags.get('bForceOverwrite')) == '1'
            if t not in merged:
                e = Entry(t)
                e.tags = tags
                e.defined_in = path
                e.dup_tags = dups
                e.history.append((path, 'define'))
                merged[t] = e
                if force:
                    log['force_on_new'].append((t, rel(path)))
            else:
                e = merged[t]
                if force:
                    log['force_overwrite'].append((t, rel(e.defined_in), rel(path)))
                    e.tags = tags
                    e.force_overwritten_by.append(path)
                    e.defined_in = path
                    e.patched_by = []
                    e.dup_tags = dups
                    e.history.append((path, 'force'))
                else:
                    log['patch'].append((t, rel(e.defined_in), rel(path), [k for k in tags if k != 'Type']))
                    for k, v in tags.items():
                        if k == 'Type':
                            continue
                        e.tags[k] = v
                    e.patched_by.append(path)
                    e.dup_tags.extend(dups)
                    e.history.append((path, 'patch'))
        log['file_counts'].append((rel(path), n_here))
    return merged, log


# ----------------------------------------------------------------------------
# Game text
# ----------------------------------------------------------------------------
def load_gametext():
    """Tag -> English. Later files override earlier ones; conflicts recorded."""
    gt_dir = os.path.join(XML, "GameText")
    files = files_matching(gt_dir, ".xml", recursive=True)
    # root-level files first (alphabetical), then sub-directories -- only matters for conflicting duplicates
    files.sort(key=lambda p: (0 if os.path.dirname(p).lower() == gt_dir.lower() else 1, p.upper()))
    files = [f for f in files if not _excluded(f)]
    text = {}
    src = {}
    conflicts = defaultdict(list)   # tag -> [(file, english)] when values differ
    n_text = 0
    for path in files:
        root = parse_xml(path)
        for t in descend(root, 'TEXT'):
            tag = kidtxt(t, 'Tag')
            if not tag:
                continue
            n_text += 1
            en = kid(t, 'English')
            if en is None:
                val = None
            else:
                inner = kid(en, 'Text')
                val = txt(inner) if inner is not None else txt(en)
            if tag in text:
                if text[tag] != val:
                    if not conflicts[tag]:
                        conflicts[tag].append((rel(src[tag]), text[tag]))
                    conflicts[tag].append((rel(path), val))
                if val is None:
                    continue  # keep the earlier English if the later one has none
            text[tag] = val
            src[tag] = path
    return text, src, conflicts, files, n_text


# ----------------------------------------------------------------------------
# The model
# ----------------------------------------------------------------------------
class Model(object):
    pass


def clean_name(s):
    """Strip Civ4 markup from an English string; first gender/plural form if colon-separated forms."""
    if s is None:
        return None
    s = re.sub(r'\[[A-Z_0-9]+\]', '', s)
    s = re.sub(r'\s+', ' ', s).strip()
    return s


def build(order='listed'):
    m = Model()

    # ---- eras
    era_root = parse_xml(os.path.join(XML, "GameInfo", "CIV4EraInfos.xml"))
    m.eras = []
    m.era_desc_key = {}
    for e in descend(era_root, 'EraInfo'):
        t = kidtxt(e, 'Type')
        m.eras.append(t)
        m.era_desc_key[t] = kidtxt(e, 'Description')
    m.era_index = dict((t, i) for i, t in enumerate(m.eras))

    # ---- module directories
    m.leaves, m.disabled_dirs = module_leaf_dirs(order)
    m.order = order

    # ---- techs
    tech_files = [os.path.join(XML, "Technologies", "CIV4TechInfos.xml")]
    tech_files += files_matching(os.path.join(XML, "Technologies"), "_CIV4TechInfos.xml", recursive=False)
    mod_tech_files = []
    for d in m.leaves:
        mod_tech_files += files_matching(d, "_CIV4TechInfos.xml")
    m.tech_files = tech_files + mod_tech_files
    m.techs, m.tech_log = load_infos(m.tech_files, 'TechInfo')

    # ---- special buildings / religions (extra gates)
    sb_files = [os.path.join(XML, "Buildings", "CIV4SpecialBuildingInfos.xml")]
    for d in m.leaves:
        sb_files += files_matching(d, "_CIV4SpecialBuildingInfos.xml")
    m.special, m.special_log = load_infos(sb_files, 'SpecialBuildingInfo')
    rel_files = [os.path.join(XML, "GameInfo", "CIV4ReligionInfo.xml")]
    for d in m.leaves:
        rel_files += files_matching(d, "_CIV4ReligionInfo.xml")
        rel_files += files_matching(d, "_CIV4ReligionInfos.xml")
    m.religions, m.religion_log = load_infos(rel_files, 'ReligionInfo')

    # ---- buildings
    m.core_building_files = files_matching(os.path.join(XML, "Buildings"), "_CIV4BuildingInfos.xml", recursive=False)
    m.module_building_files = []
    for d in m.leaves:
        m.module_building_files += files_matching(d, "_CIV4BuildingInfos.xml")
    m.building_files = m.core_building_files + m.module_building_files
    m.buildings, m.building_log = load_infos(m.building_files, 'BuildingInfo')

    # ---- unloaded module building files (disabled modules), for collision awareness only
    m.unloaded_building_files = []
    for d in m.disabled_dirs:
        if os.path.isdir(d):
            m.unloaded_building_files += files_matching(d, "_CIV4BuildingInfos.xml")

    # ---- text
    m.text, m.text_src, m.text_conflicts, m.text_files, m.n_text = load_gametext()

    m.parse_notes = parse_notes
    m.notes = notes
    return m


def english(m, key):
    if key is None:
        return None
    v = m.text.get(key)
    if v is None:
        return None
    return clean_name(v)


if __name__ == '__main__':
    m = build()
    print("eras:", len(m.eras))
    print("leaves:", [rel(d) for d in m.leaves])
    print("disabled:", [rel(d) for d in m.disabled_dirs])
    print("techs:", len(m.techs))
    print("special:", len(m.special), "religions:", len(m.religions))
    print("buildings:", len(m.buildings))
    print("text tags:", len(m.text), "TEXT nodes:", m.n_text, "files:", len(m.text_files))
    print("parse notes:", m.parse_notes)
    print("notes:", m.notes)
