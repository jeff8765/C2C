# -*- coding: utf-8 -*-
"""Static validator for new Caveman2Cosmos module content (the "Horizons" pack).

    python hz_validate.py <staging dir> [<staging dir> ...]

Every *.xml below the given directories is checked according to its file-name suffix:

  *_CIV4BuildingInfos.xml, *_CIV4BonusInfos.xml, *_CIV4EventInfos.xml, *_CIV4EventTriggerInfos.xml,
  *_CIV4UnitInfos.xml, *_CIV4PromotionInfos.xml, *_CIV4OutcomeInfos.xml, *_CIV4MissionInfos.xml,
  *_CIV4BuildInfos.xml, *_CIV4ImprovementInfos.xml, *_CIV4NewConceptInfos.xml, *_CIV4Hints.xml
        - every tag PATH used must already be used by live content of the same kind (>= 2 uses)
        - every identifier-like value must be a known Type / enum value; techs must be ENABLED
        - TXT_KEY_ references must resolve (staged text or existing text)
        - no duplicate tags inside one entry, no Type collisions (files named zDepend_* are patches)
        - kind-specific rules (building cost table, wonder conventions, event trigger gotchas ...)
  *_CIV4ArtDefines_*.xml, *_CIV4NewConceptInfos.xml   - validated against Caveman2Cosmos.xsd (the game does this too)
  *_CIV4GameText*.xml                                 - validated against Civ4GameText.xsd, ASCII only, no key collisions
  *_CIV4LeaderHeadInfos.xml, *_CIV4CivilizationInfos.xml (added for batch LD)
        - a CivilizationInfo whose Type is a live core civilization is a MERGE entry (adds leaders): it may hold only
          Type, InitialCivics (the core list, verbatim) and Leaders - see check_civ_merge for the DLL reasons
        - every new leader is listed by a civilization, has its art define, two positive + one negative trait each
          with its developing-leaders twin, favourite civic, flavours and the four diplomacy music blocks
        - every new civilization has a leader, 30+ city names, colour, art define, palace and the usual civics,
          and is known to the Culturally Linked Starts table (Python) or the installer patch is flagged

ERROR lines must all be fixed. WARN lines must each be either fixed or consciously accepted.
Exit code 1 if there is any ERROR.
"""
import json, os, re, sys, collections
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
ASSETS = os.path.join(MOD, 'Assets')
SCHEMA_DIR = os.path.join(ASSETS, 'XML', 'Schema')
IDENT = re.compile(r'^[A-Z][A-Z0-9]*(_[A-Z0-9]+)+$')
MINCOUNT = 2

KIND_BY_SUFFIX = collections.OrderedDict([
    ('civ4buildinginfos.xml', 'BuildingInfo'),
    ('civ4bonusinfos.xml', 'BonusInfo'),
    ('civ4eventtriggerinfos.xml', 'EventTriggerInfo'),
    ('civ4eventinfos.xml', 'EventInfo'),
    ('civ4unitinfos.xml', 'UnitInfo'),
    ('civ4promotioninfos.xml', 'PromotionInfo'),
    ('civ4outcomeinfos.xml', 'OutcomeInfo'),
    ('civ4missioninfos.xml', 'MissionInfo'),
    ('civ4buildinfos.xml', 'BuildInfo'),
    ('civ4improvementinfos.xml', 'ImprovementInfo'),
    ('civ4newconceptinfos.xml', 'NewConceptInfo'),
    ('civ4hints.xml', 'HintInfo'),
    ('civ4artdefines_building.xml', 'BuildingArtInfo'),
    ('civ4artdefines_bonus.xml', 'BonusArtInfo'),
    ('civ4artdefines_movie.xml', 'MovieArtInfo'),
    ('civ4artdefines_unit.xml', 'UnitArtInfo'),
    ('civ4artdefines_improvement.xml', 'ImprovementArtInfo'),
    # second round
    ('civ4leaderheadinfos.xml', 'LeaderHeadInfo'),
    ('civ4civilizationinfos.xml', 'CivilizationInfo'),
    ('civ4traitinfos.xml', 'TraitInfo'),
    ('civ4projectinfo.xml', 'ProjectInfo'),
    ('civ4voteinfo.xml', 'VoteInfo'),
    ('civ4goodyinfo.xml', 'GoodyInfo'),
    ('civ4playercolorinfos.xml', 'PlayerColorInfo'),
    ('civ4colorvals.xml', 'ColorVal'),
    ('civ4unitartstyletypeinfos.xml', 'UnitArtStyleTypeInfo'),
    ('civ4artdefines_leaderhead.xml', 'LeaderheadArtInfo'),
    ('civ4artdefines_civilization.xml', 'CivilizationArtInfo'),
    ('civ4artdefines_interface.xml', 'InterfaceArtInfo'),
])
XSD_KINDS = ('BuildingArtInfo', 'BonusArtInfo', 'MovieArtInfo', 'UnitArtInfo', 'ImprovementArtInfo', 'NewConceptInfo',
             'LeaderheadArtInfo', 'CivilizationArtInfo', 'InterfaceArtInfo')
TYPE_PREFIX = {
    'BuildingInfo': 'BUILDING_HZ_', 'BonusInfo': 'BONUS_HZ_', 'EventInfo': 'EVENT_HZ_', 'EventTriggerInfo': 'EVENTTRIGGER_HZ_',
    'UnitInfo': 'UNIT_HZ_', 'PromotionInfo': 'PROMOTION_HZ_', 'OutcomeInfo': 'OUTCOME_HZ_', 'MissionInfo': 'MISSION_HZ_',
    'BuildInfo': 'BUILD_HZ_', 'ImprovementInfo': 'IMPROVEMENT_HZ_', 'NewConceptInfo': 'CONCEPT_HZ_',
    'BuildingArtInfo': 'ART_DEF_BUILDING_HZ_', 'BonusArtInfo': 'ART_DEF_BONUS_HZ_', 'MovieArtInfo': 'ART_DEF_MOVIE_HZ_',
    'UnitArtInfo': 'ART_DEF_UNIT_HZ_', 'ImprovementArtInfo': 'ART_DEF_IMPROVEMENT_HZ_',
    'LeaderHeadInfo': 'LEADER_HZ_', 'CivilizationInfo': 'CIVILIZATION_HZ_', 'TraitInfo': 'TRAIT_HZ_', 'ProjectInfo': 'PROJECT_HZ_',
    'VoteInfo': 'VOTE_HZ_', 'GoodyInfo': 'GOODY_HZ_', 'PlayerColorInfo': 'PLAYERCOLOR_HZ_', 'ColorVal': 'COLOR_HZ_',
    'UnitArtStyleTypeInfo': 'UNIT_ARTSTYLE_HZ_', 'LeaderheadArtInfo': 'ART_DEF_LEADER_HZ_',
    'CivilizationArtInfo': 'ART_DEF_CIVILIZATION_HZ_', 'InterfaceArtInfo': 'INTERFACE_HZ_',
}
# art defines that the build step generates from the icon / splash manifests; referencing them is always fine
GENERATED_PREFIXES = ('ART_DEF_BUILDING_HZ_', 'ART_DEF_MOVIE_HZ_', 'ART_DEF_BONUS_HZ_', 'ART_DEF_LEADER_HZ_', 'ART_DEF_CIVILIZATION_HZ_')
TEXT_MARKUP = re.compile(r'\[(ICON_[A-Z_0-9]+|COLOR_[A-Z_0-9]+|NEWLINE|PARAGRAPH:\d+|BOLD|\\BOLD|H1|\\H1|H2|\\H2|TAB|SPACE|LINK=[A-Za-z0-9_]+|\\LINK|NUM\d+:[^\]]*|ITALIC|\\ITALIC)\]')


def ln(el):
    t = el.tag
    if not isinstance(t, str):
        return None
    return t.rsplit('}', 1)[-1]


def kids(el):
    return [c for c in el if ln(c) is not None]


def txt(el):
    return (el.text or '').strip() if el is not None else None


class Report(object):
    def __init__(self):
        self.items = []          # (level, file, entry, message)

    def err(self, f, entry, msg):
        self.items.append(('ERROR', f, entry or '', msg))

    def warn(self, f, entry, msg):
        self.items.append(('WARN', f, entry or '', msg))

    def count(self, level):
        return sum(1 for i in self.items if i[0] == level)


ART_TAGS = ('NIF', 'KFM', 'SHADERNIF', 'Button', 'Path', 'EventArt')
# art that the build step paints and writes itself (icons, splashes, event pictures)
GENERATED_ART_DIRS = ('art/interface/buttons/horizons/', 'art/movies/horizons/', 'art/event_images/horizons/',
                      'art/leaderheads/horizons/', 'art/interface/teamcolor/horizons/')


def art_exists(R, value):
    """True if an art path (possibly in ',fallback,atlas,col,row' form) resolves to a known file."""
    v = value.strip()
    if not v:
        return True
    parts = [v]
    if v.startswith(','):
        # atlas syntax: only the atlas file has to exist
        bits = v.split(',')
        parts = [bits[2]] if len(bits) >= 3 else []
    for p in parts:
        key = p.replace('\\', '/').lower()
        if key.startswith(GENERATED_ART_DIRS):
            continue
        if key not in R['art']:
            return False
    return True


def load_refs():
    p = os.path.join(HERE, 'hz_refs.json')
    R = json.load(open(p, encoding='utf-8'))
    ap = os.path.join(HERE, 'art_catalog.json')
    R['art'] = set(json.load(open(ap, encoding='utf-8')).keys()) if os.path.exists(ap) else set()
    R['types'] = set(R['types'])
    R['text_keys'] = set(R['text_keys'])
    R['names'] = set(R['names'])
    R['cost_base'] = dict((int(k), v) for k, v in R['cost_base'].items())
    for k in R['kinds']:
        R['kinds'][k]['values'] = set(R['kinds'][k]['values'])
    return R


def parse_strict(path, rep, relname):
    raw = open(path, 'rb').read()
    try:
        raw.decode('ascii')
    except UnicodeDecodeError as e:
        pos = e.start
        line = raw.count(b'\n', 0, pos) + 1
        rep.err(relname, '', 'non-ASCII byte at line %d (ASCII only: transliterate names, no accented letters, no curly quotes or long dashes)' % line)
    try:
        return etree.parse(path, etree.XMLParser(remove_comments=True, resolve_entities=False, huge_tree=True)).getroot()
    except etree.XMLSyntaxError as e:
        rep.err(relname, '', 'XML is not well-formed: %s' % e)
        return None


def paths_of(entry):
    """Yield (path, element) for every descendant of an info entry."""
    stack = [(entry, '')]
    while stack:
        cur, pth = stack.pop()
        for c in cur:
            n = ln(c)
            if n is None:
                continue
            p2 = pth + '/' + n if pth else n
            yield p2, c
            if len(c):
                stack.append((c, p2))


def collect_staged(roots):
    files = []
    for r in roots:
        for base, dirs, fs in os.walk(r):
            for f in fs:
                if f.lower().endswith('.xml'):
                    files.append(os.path.join(base, f))
    files.sort(key=lambda s: s.lower())
    return files


def kind_of(path):
    fl = os.path.basename(path).lower()
    if 'civ4gametext' in fl:
        return 'TEXT'
    for suf, k in KIND_BY_SUFFIX.items():
        if fl.endswith(suf):
            return k
    return None


_xsd_cache = {}


def xsd(name):
    if name not in _xsd_cache:
        _xsd_cache[name] = etree.XMLSchema(etree.parse(os.path.join(SCHEMA_DIR, name)))
    return _xsd_cache[name]


def xsd_validate(path, schema_name, rep, relname):
    try:
        doc = etree.parse(path)
    except etree.XMLSyntaxError:
        return
    sch = xsd(schema_name)
    if not sch.validate(doc):
        for e in list(sch.error_log)[:25]:
            rep.err(relname, 'line %d' % e.line, 'schema (%s): %s' % (schema_name, e.message))


def main(argv):
    roots = [a for a in argv if not a.startswith('--')]
    if not roots:
        print(__doc__)
        return 2
    R = load_refs()
    rep = Report()
    files = collect_staged(roots)
    common = os.path.commonpath(roots) if len(roots) > 1 else roots[0]

    def relname(p):
        return os.path.relpath(p, common)

    # ---------------- pass 1: parse everything, gather staged text keys and new Types
    parsed = []
    staged_text = {}            # key -> (english, file)
    staged_types = {}           # type -> (kind, file)
    for p in files:
        k = kind_of(p)
        rn = relname(p)
        if k is None:
            rep.warn(rn, '', 'file name does not match any known kind; the game will not load it')
            continue
        root = parse_strict(p, rep, rn)
        if root is None:
            continue
        parsed.append((p, rn, k, root))
        if k == 'TEXT':
            for t in root.iter():
                if ln(t) != 'TEXT':
                    continue
                tag = eng = None
                for c in kids(t):
                    if ln(c) == 'Tag':
                        tag = txt(c)
                    elif ln(c) == 'English':
                        eng = txt(c)
                if not tag:
                    rep.err(rn, '', 'TEXT entry without <Tag>')
                    continue
                if tag in staged_text:
                    rep.err(rn, tag, 'text key defined twice in staging (also in %s)' % staged_text[tag][1])
                if tag in R['text_keys']:
                    rep.err(rn, tag, 'text key already exists in the mod: choose another key')
                if not eng:
                    rep.err(rn, tag, 'missing or empty <English>')
                staged_text[tag] = (eng or '', rn)
        else:
            patch = os.path.basename(p).lower().startswith('zdepend')
            for el in root.iter():
                if ln(el) != k:
                    continue
                tnode = [c for c in kids(el) if ln(c) == 'Type']
                if k == 'HintInfo':
                    continue
                if not tnode or not txt(tnode[0]):
                    rep.err(rn, '', '<%s> without <Type>' % k)
                    continue
                t = txt(tnode[0])
                if k == 'CivilizationInfo' and not patch and t in core_civs():
                    continue            # merge entry adding leaders to a live civilization (check_civ_merge)
                if patch:
                    if t not in R['types']:
                        rep.err(rn, t, 'zDepend patch targets a Type that does not exist')
                    continue
                if t in staged_types:
                    rep.err(rn, t, 'Type defined twice in staging (also in %s)' % staged_types[t][1])
                if t in R['types']:
                    rep.err(rn, t, 'Type already exists in the mod (a same-named entry would silently patch it)')
                pref = TYPE_PREFIX.get(k)
                if pref and not t.startswith(pref):
                    rep.err(rn, t, 'Type must start with %s' % pref)
                staged_types[t] = (k, rn)

    all_types = R['types'] | set(staged_types)
    text_used = collections.Counter()
    staged_buildings = {}       # type -> dict (for cross checks and the summary)
    staged_events = {}
    staged_triggers = {}
    staged_leaders = {}
    staged_civs = {}            # new civilizations
    staged_merges = {}          # merge entries for live civilizations
    staged_misc = {}            # kind -> {type: info} for art defines and colours

    # ---------------- pass 2: per-kind checks
    for p, rn, k, root in parsed:
        if k == 'TEXT':
            xsd_validate(p, 'Civ4GameText.xsd', rep, rn)
            for tag, (eng, f) in staged_text.items():
                if f != rn:
                    continue
                bad = re.sub(r'%%|%[sdD]\d+(:\d+)?(_[a-z_]+)?', '', eng)
                if '%' in bad:
                    rep.warn(rn, tag, "contains a bare '%' (write 'percent', or %% in pedia text)")
                for m in re.finditer(r'\[[^\]]*\]', eng):
                    if not TEXT_MARKUP.match(m.group(0)):
                        rep.warn(rn, tag, 'unrecognised markup %s' % m.group(0))
                    elif m.group(0).startswith('[LINK='):
                        target = m.group(0)[6:-1]
                        if target not in all_types:
                            rep.err(rn, tag, 'link target %s does not exist' % target)
                if eng.count('[LINK=') != eng.count('[\\LINK]'):
                    rep.err(rn, tag, 'unbalanced [LINK=...] / [\\LINK]')
                for a, b in (('[BOLD]', '[\\BOLD]'), ('[H1]', '[\\H1]'), ('[H2]', '[\\H2]')):
                    if eng.count(a) != eng.count(b):
                        rep.err(rn, tag, 'unbalanced %s / %s' % (a, b))
                if eng.count('[COLOR_REVERT]') != len(re.findall(r'\[COLOR_(?!REVERT)[A-Z_0-9]+\]', eng)):
                    rep.warn(rn, tag, 'colour openers and [COLOR_REVERT] do not pair up')
                if '<' in eng or '>' in eng or '&' in eng:
                    rep.warn(rn, tag, 'contains <, > or & in text')
            continue
        if k in XSD_KINDS:
            xsd_validate(p, 'Caveman2Cosmos.xsd', rep, rn)
        corpus = R['kinds'].get(k)
        patch = os.path.basename(p).lower().startswith('zdepend')
        for el in root.iter():
            if ln(el) != k:
                continue
            ch = kids(el)
            tnode = [c for c in ch if ln(c) == 'Type']
            t = txt(tnode[0]) if tnode else '(hint)'
            seen = collections.Counter(ln(c) for c in ch)
            for name, n in seen.items():
                if n > 1:
                    rep.err(rn, t, 'tag <%s> appears %d times in one entry' % (name, n))
            info = {'type': t, 'file': rn, 'tags': dict((ln(c), c) for c in reversed(ch)), 'el': el}
            for pth, c in paths_of(el):
                if corpus is not None:
                    cnt = corpus['paths'].get(pth, 0)
                    if cnt < MINCOUNT:
                        rep.err(rn, t, 'tag path <%s> is not used by any live %s (uses: %d) - misspelt, misplaced or unsupported' % (pth, k, cnt))
                v = txt(c)
                if not v or len(c):
                    continue
                if ln(c) in ART_TAGS and R['art'] and not art_exists(R, v):
                    rep.err(rn, t, 'art file not found for <%s>: %s' % (pth, v))
                    continue
                if v.startswith('TXT_KEY_'):
                    text_used[v] += 1
                    if v not in staged_text and v not in R['text_keys']:
                        rep.err(rn, t, 'text key %s (in <%s>) is not defined' % (v, pth))
                    continue
                if not IDENT.match(v):
                    continue
                if v.startswith(GENERATED_PREFIXES):
                    continue
                if v.startswith('TECH_'):
                    tk = R['techs'].get(v)
                    if tk is None:
                        rep.err(rn, t, 'unknown tech %s in <%s>' % (v, pth))
                    elif not tk['enabled']:
                        rep.err(rn, t, 'tech %s in <%s> is DISABLED (dead content)' % (v, pth))
                    continue
                if v.startswith('BUILDING_') and v != t:
                    b = R['buildings'].get(v)
                    if b is None and v not in staged_types:
                        rep.err(rn, t, 'unknown building %s in <%s>' % (v, pth))
                    elif b is not None and not b['live']:
                        rep.warn(rn, t, 'building %s in <%s> is dead content (its tech is disabled)' % (v, pth))
                    continue
                if v not in all_types and (corpus is None or v not in corpus['values']):
                    rep.err(rn, t, 'unknown identifier %s in <%s>' % (v, pth))
            if k == 'BuildingInfo' and not patch:
                staged_buildings[t] = info
            elif k == 'EventInfo':
                staged_events[t] = info
            elif k == 'EventTriggerInfo':
                staged_triggers[t] = info
            elif k == 'BonusInfo' and not patch:
                check_bonus(info, R, rep)
            elif k in ('NewConceptInfo',):
                for need in ('Description', 'Civilopedia'):
                    if need not in info['tags']:
                        rep.err(rn, t, 'missing <%s>' % need)
            elif k == 'CivilizationInfo':
                if not patch and t in core_civs():
                    staged_merges[t] = info
                else:
                    staged_civs[t] = info
            elif k == 'LeaderHeadInfo':
                staged_leaders[t] = info
            elif k in ('LeaderheadArtInfo', 'CivilizationArtInfo', 'ColorVal', 'PlayerColorInfo'):
                staged_misc.setdefault(k, {})[t] = info

    for t, info in staged_buildings.items():
        check_building(info, R, rep, staged_buildings, staged_text)
    check_events(staged_triggers, staged_events, R, rep)
    check_leaders_civs(staged_leaders, staged_civs, staged_merges, staged_misc, R, rep)

    # names must be unique
    names = collections.defaultdict(list)
    for t, info in staged_buildings.items():
        d = txt(info['tags'].get('Description'))
        if d and d in staged_text:
            names[staged_text[d][0].strip().lower()].append(t)
    for nm, ts in names.items():
        if len(ts) > 1:
            rep.err(staged_buildings[ts[0]]['file'], ts[0], 'English name "%s" used by several new buildings: %s' % (nm, ', '.join(ts)))
        if nm in R['names']:
            rep.err(staged_buildings[ts[0]]['file'], ts[0], 'English name "%s" is already used by an existing building' % nm)
    for tag, (eng, f) in staged_text.items():
        if text_used[tag] == 0:
            rep.warn(f, tag, 'text key is not referenced by any staged info file')
    # display names must not repeat ANY existing name in the mod (projects, units, techs, resources ...)
    np_ = os.path.join(HERE, 'hz_names.json')
    if os.path.exists(np_):
        allnames = json.load(open(np_, encoding='utf-8'))

        def _norm(s):
            s = re.sub(r'\[[^\]]*\]', '', s or '').strip().lower()
            s = re.sub(r'^(the|le|la) ', '', s)
            return re.sub(r'[^a-z0-9]+', ' ', s).strip()
        seen_names = {}
        for p, rn, k, root in parsed:
            if k in ('TEXT', 'HintInfo', 'EventInfo', 'EventTriggerInfo', 'NewConceptInfo') or k.endswith('ArtInfo'):
                continue
            if os.path.basename(p).lower().startswith('zdepend'):
                continue
            for el in root.iter():
                if ln(el) != k:
                    continue
                tn = [c for c in kids(el) if ln(c) == 'Type']
                dn = [c for c in kids(el) if ln(c) == 'Description']
                if not tn or not dn or txt(dn[0]) not in staged_text:
                    continue
                nm = _norm(staged_text[txt(dn[0])][0])
                if not nm:
                    continue
                others = [x for x in allnames.get(nm, []) if x not in staged_text]
                if others and k == 'LeaderHeadInfo' and all(x.startswith(('TXT_KEY_GREAT_PERSON_', 'TXT_KEY_UNIT_')) for x in others):
                    # the same historical person as a great person / hero unit: 32 live leaders share names that way
                    rep.warn(rn, txt(tn[0]), 'leader name "%s" is also a great person / hero unit (%s) - same person, live precedent'
                             % (staged_text[txt(dn[0])][0], ', '.join(others[:4])))
                elif others:
                    rep.err(rn, txt(tn[0]), 'English name "%s" is already used in the mod by %s' % (staged_text[txt(dn[0])][0], ', '.join(others[:4])))
                if nm in seen_names and seen_names[nm] != txt(tn[0]):
                    rep.err(rn, txt(tn[0]), 'English name "%s" is also used by %s in staging' % (staged_text[txt(dn[0])][0], seen_names[nm]))
                seen_names[nm] = txt(tn[0])

    # ---------------- output
    by_file = collections.defaultdict(list)
    for lvl, f, entry, msg in rep.items:
        by_file[f].append((lvl, entry, msg))
    for f in sorted(by_file):
        print('\n== %s' % f)
        for lvl, entry, msg in by_file[f]:
            print('  %-5s %s%s' % (lvl, ('[%s] ' % entry) if entry else '', msg))
    kinds_n = collections.Counter(k for (_, _, k, _) in parsed)
    ww = sum(1 for i in staged_buildings.values() if txt(i['tags'].get('iMaxGlobalInstances')) == '1')
    nw = sum(1 for i in staged_buildings.values() if txt(i['tags'].get('iMaxPlayerInstances')) == '1')
    print('\n---- summary ----')
    print('files: %d  (%s)' % (len(parsed), ', '.join('%s x%d' % kv for kv in sorted(kinds_n.items()))))
    print('new buildings: %d (WW %d, NW %d, regular %d); events: %d; triggers: %d; text keys: %d'
          % (len(staged_buildings), ww, nw, len(staged_buildings) - ww - nw, len(staged_events), len(staged_triggers), len(staged_text)))
    if staged_leaders or staged_civs or staged_merges:
        print('new leaders: %d; new civilizations: %d; live civilizations given leaders (merge entries): %d'
              % (len(staged_leaders), len(staged_civs), len(staged_merges)))
    print('ERRORS: %d   WARNINGS: %d' % (rep.count('ERROR'), rep.count('WARN')))
    return 1 if rep.count('ERROR') else 0


# ---------------------------------------------------------------------------------- buildings
EARTH = 'MAPCATEGORY_EARTH'


def check_building(info, R, rep, staged, staged_text):
    t, rn, tags = info['type'], info['file'], info['tags']
    for need in ('Description', 'Civilopedia', 'ArtDefineTag'):
        if need not in tags:
            rep.err(rn, t, 'missing <%s>' % need)
    for key, suffix in (('Description', ''), ('Civilopedia', '_PEDIA'), ('Strategy', '_STRATEGY')):
        v = txt(tags.get(key))
        if v and v != 'TXT_KEY_' + t + suffix:
            rep.warn(rn, t, '<%s> is %s; house convention is TXT_KEY_%s%s' % (key, v, t, suffix))
    art = txt(tags.get('ArtDefineTag'))
    if art and art != 'ART_DEF_' + t and art.startswith('ART_DEF_BUILDING_HZ_'):
        rep.err(rn, t, 'ArtDefineTag must be ART_DEF_%s (the art build step derives it from the Type)' % t)
    mv = txt(tags.get('MovieDefineTag'))
    if mv and mv.startswith('ART_DEF_MOVIE_HZ_') and mv != 'ART_DEF_MOVIE_' + t[len('BUILDING_'):]:
        rep.err(rn, t, 'MovieDefineTag must be ART_DEF_MOVIE_%s' % t[len('BUILDING_'):])
    ww = txt(tags.get('iMaxGlobalInstances')) == '1'
    nw = txt(tags.get('iMaxPlayerInstances')) == '1'
    if ww and nw:
        rep.err(rn, t, 'both iMaxGlobalInstances and iMaxPlayerInstances are 1')
    cats = [txt(c) for c in kids(tags['MapCategoryTypes'])] if 'MapCategoryTypes' in tags else []
    if not cats:
        rep.warn(rn, t, 'no <MapCategoryTypes>: buildable on every map category incl. space (intended?)')
    pt = txt(tags.get('PrereqTech'))
    cost = txt(tags.get('iCost'))
    autobuild = txt(tags.get('bAutoBuild')) == '1'
    if pt is None and not autobuild:
        rep.warn(rn, t, 'no <PrereqTech>')
    if cost is None and not autobuild:
        rep.err(rn, t, 'no <iCost> (the building could never be constructed)')
    xs = []
    for tech in [pt] + ([txt(c) for c in kids(tags['TechTypes'])] if 'TechTypes' in tags else []):
        if tech and tech in R['techs']:
            xs.append(R['techs'][tech]['x'])
    if cost is not None and xs and cats == [EARTH]:
        x = max(xs)
        base = R['cost_base'].get(x)
        if base:
            mult = 6 if ww else (2 if nw else 1)
            exp = base * mult
            if int(cost) != exp:
                rep.err(rn, t, 'iCost %s breaks the mod cost table: tech gridX %d -> base %d x%d = %d' % (cost, x, base, mult, exp))
    if ww:
        if txt(tags.get('iConquestProb')) != '100':
            rep.warn(rn, t, 'World Wonder without <iConquestProb>100 (all core wonders have it)')
        if (mv is None) and cats == [EARTH]:
            rep.warn(rn, t, 'World Wonder without <MovieDefineTag> (no splash screen)')
    if nw and txt(tags.get('bNeverCapture')) != '1':
        rep.warn(rn, t, 'National Wonder without <bNeverCapture>1')
    ot = txt(tags.get('ObsoleteTech'))
    if ot and pt and ot in R['techs'] and pt in R['techs'] and R['techs'][ot]['x'] <= R['techs'][pt]['x']:
        rep.err(rn, t, 'ObsoleteTech %s (x%d) is not later than PrereqTech %s (x%d)' % (ot, R['techs'][ot]['x'], pt, R['techs'][pt]['x']))
    # building prerequisites should not be unlocked later than the building itself
    if pt and pt in R['techs']:
        myx = R['techs'][pt]['x']
        for blk in ('PrereqInCityBuildings', 'PrereqAmountBuildings'):
            if blk not in tags:
                continue
            for c in tags[blk].iter():
                if ln(c) == 'BuildingType':
                    b = txt(c)
                    bt = None
                    if b in R['buildings']:
                        bt = R['buildings'][b]['tech']
                    elif b in staged:
                        bt = txt(staged[b]['tags'].get('PrereqTech'))
                    if bt and bt in R['techs'] and R['techs'][bt]['x'] > myx + 3:
                        rep.warn(rn, t, 'requires %s, unlocked at %s (x%d), well after this building (x%d)' % (b, bt, R['techs'][bt]['x'], myx))


def check_bonus(info, R, rep):
    t, rn, tags = info['type'], info['file'], info['tags']
    for need in ('Description', 'Civilopedia', 'BonusClassType', 'ArtDefineTag', 'TechReveal', 'TechCityTrade'):
        if need not in tags:
            rep.err(rn, t, 'missing <%s>' % need)
    if txt(tags.get('TechReveal')) != txt(tags.get('TechCityTrade')):
        rep.warn(rn, t, 'TechReveal and TechCityTrade differ (every manufactured bonus keeps them equal)')
    for bad in ('iConstAppearance', 'Rands', 'iPlacementOrder', 'TerrainBooleans', 'FeatureBooleans', 'FeatureTerrainBooleans', 'iTilesPer', 'bArea'):
        if bad in tags:
            rep.err(rn, t, '<%s> is a map-placement tag; manufactured bonuses must not have any' % bad)


# ---------------------------------------------------------------------------------- events
CITY_EFFECTS = ('iHappy', 'iHealth', 'iHurryAnger', 'iHappyTurns', 'iRevoltTurns', 'iFood', 'iFoodPercent', 'iPopulationChange',
                'Building', 'iBuildingChange', 'FreeSpecialistCounts', 'iCulture', 'iMinPillage', 'iMaxPillage')


def _nonzero(el):
    v = txt(el)
    if v is None:
        return False
    if len(el):
        return True
    return v not in ('', '0', 'NONE')


def check_events(triggers, events, R, rep):
    used = set()
    for t, info in triggers.items():
        rn, tags = info['file'], info['tags']
        if txt(tags.get('iPercentGamesActive')) in (None, '', '0'):
            rep.err(rn, t, 'iPercentGamesActive missing or 0: the trigger would never be active (use 100)')
        w = txt(tags.get('iWeight'))
        if w in (None, '', '0'):
            rep.err(rn, t, 'iWeight missing or 0: the trigger would never fire')
        elif int(w) < 0 and int(w) != -1:
            rep.err(rn, t, 'negative iWeight must be exactly -1 (fires as soon as its conditions hold)')
        elif int(w) == -1 and txt(tags.get('bRecurring')) == '1':
            rep.err(rn, t, 'iWeight -1 together with bRecurring 1 would fire every turn')
        evs = [txt(c) for c in kids(tags['Events'])] if 'Events' in tags else []
        if not evs:
            rep.err(rn, t, 'no <Events>: nothing to choose')
        if 'BuildingsRequired' in tags and txt(tags.get('iNumBuildings')) in (None, '', '0') and txt(tags.get('iNumBuildingsGlobal')) in (None, '', '0'):
            rep.err(rn, t, 'BuildingsRequired is ignored unless iNumBuildings >= 1')
        if 'UnitsRequired' in tags and txt(tags.get('iNumUnits')) in (None, '', '0'):
            rep.err(rn, t, 'UnitsRequired is ignored unless iNumUnits >= 1')
        plotty = any(k in tags for k in ('iNumPlotsRequired', 'FeaturesRequired', 'TerrainsRequired', 'ImprovementsRequired', 'BonusesRequired', 'RoutesRequired'))
        if not plotty and txt(tags.get('bShowPlot')) != '0':
            rep.warn(rn, t, 'no plot requirement but bShowPlot is not 0 (core sets <bShowPlot>0 on such triggers)')
        if 'TriggerTexts' not in tags:
            rep.err(rn, t, 'no <TriggerTexts>: the popup would have no body text')
        pick = txt(tags.get('bPickCity')) == '1'
        always = False
        for e in evs:
            used.add(e)
            ei = events.get(e)
            if ei is None:
                if e not in R['types']:
                    rep.err(rn, t, 'event %s is not defined' % e)
                continue
            et = ei['tags']
            if txt(et.get('bPickCity')) == '1' and not pick:
                rep.err(rn, t, 'choice %s has bPickCity 1 but the trigger does not pick a city' % e)
            gold = int(txt(et.get('iGold')) or 0) + min(0, int(txt(et.get('iRandomGold')) or 0))
            if gold >= 0 and 'PrereqTech' not in et and 'iTechPercent' not in et and 'iSpaceProductionMod' not in et:
                always = True
        if evs and not always:
            rep.err(rn, t, 'no always-available choice (every choice costs gold or has a prerequisite): the popup may never appear')
    for e, info in events.items():
        rn, tags = info['file'], info['tags']
        for need in ('Description', 'Button', 'iAIValue'):
            if need not in tags:
                rep.err(rn, e, 'missing <%s>' % need)
        if txt(tags.get('bPickCity')) != '1':
            for ce in CITY_EFFECTS:
                if ce in tags and _nonzero(tags[ce]):
                    rep.err(rn, e, 'city effect <%s> needs <bPickCity>1 on the event (and on its trigger)' % ce)
        g = int(txt(tags.get('iGold')) or 0)
        rg = int(txt(tags.get('iRandomGold')) or 0)
        if (g != 0 or rg != 0) and txt(tags.get('bGameSpeedScale')) != '1':
            rep.warn(rn, e, 'gold amount without <bGameSpeedScale>1')
        for blk in ('AdditionalEvents', 'ClearEvents'):
            if blk in tags:
                for c in tags[blk].iter():
                    if ln(c) == 'Event':
                        used.add(txt(c))
                        if txt(c) not in events and txt(c) not in R['types']:
                            rep.err(rn, e, '%s refers to undefined event %s' % (blk, txt(c)))
    for e, info in events.items():
        if e not in used:
            rep.warn(info['file'], e, 'event is not offered by any trigger nor reached through AdditionalEvents')
    for t, info in triggers.items():
        if 'PrereqEvents' in info['tags']:
            for c in info['tags']['PrereqEvents'].iter():
                if ln(c) == 'Event' and txt(c) not in events and txt(c) not in R['types']:
                    rep.err(info['file'], t, 'PrereqEvents refers to undefined event %s' % txt(c))


# ---------------------------------------------------------------------------------- leaders and civilizations
_core_cache = {}


def _core_infos(fname, tag):
    """Live core entries of one Civilizations file (parsed once; comments dropped)."""
    if fname not in _core_cache:
        path = os.path.join(ASSETS, 'XML', 'Civilizations', fname)
        root = etree.parse(path, etree.XMLParser(remove_comments=True, huge_tree=True)).getroot()
        d = {}
        for e in root.iter():
            if ln(e) == tag:
                tn = [c for c in kids(e) if ln(c) == 'Type']
                if tn:
                    d[txt(tn[0])] = e
        _core_cache[fname] = d
    return _core_cache[fname]


def core_civs():
    """Type -> {'civics': [...], 'leaders': [...]} for every civilization of the core CIV4CivilizationInfos.xml."""
    if 'civs' not in _core_cache:
        out = {}
        for t, e in _core_infos('CIV4CivilizationInfos.xml', 'CivilizationInfo').items():
            civics, leaders = [], []
            for c in kids(e):
                if ln(c) == 'InitialCivics':
                    civics = [txt(x) for x in kids(c)]
                elif ln(c) == 'Leaders':
                    leaders = [txt(y) for x in kids(c) for y in kids(x) if ln(y) == 'LeaderName']
            out[t] = {'civics': civics, 'leaders': leaders}
        _core_cache['civs'] = out
    return _core_cache['civs']


def core_negative_traits():
    if 'neg' not in _core_cache:
        neg = set()
        for t, e in _core_infos('CIV4TraitInfos.xml', 'TraitInfo').items():
            b = [c for c in kids(e) if ln(c) == 'bNegativeTrait']
            if b and txt(b[0]) == '1':
                neg.add(t)
        _core_cache['neg'] = neg
    return _core_cache['neg']


MUSIC_BLOCKS = ('DiplomacyIntroMusicPeace', 'DiplomacyMusicPeace', 'DiplomacyIntroMusicWar', 'DiplomacyMusicWar')
CULTURE_LINK_PY = os.path.join(ASSETS, 'Python', 'EntryPoints', 'CvCultureLinkInterface.py')


def _leader_names(info):
    out = []
    if 'Leaders' in info['tags']:
        for x in kids(info['tags']['Leaders']):
            for y in kids(x):
                if ln(y) == 'LeaderName':
                    out.append(txt(y))
    return out


def check_civ_merge(t, info, rep):
    """A same-Type CivilizationInfo in a module is merged into the live entry by CvCivilizationInfo::copyNonDefaults
    (CvXMLLoadUtilitySet.cpp SetGlobalClassInfo, case 5-2): absent fields are copied from the core entry and the Leaders
    flags are OR-ed, so the entry only needs the added Leaders. Two DLL facts make InitialCivics mandatory:
    an entry without it leaves m_piCivilizationInitialCivics NULL, and the copy loop (CvInfos.cpp ~10991) tests
    m_pbCivilizationDisableTechs instead of that array, re-allocating it on every civic option - only the last option
    would survive. Restating the full core list makes every option non-default so the loop never runs."""
    rn, tags = info['file'], info['tags']
    core = core_civs()[t]
    for name in tags:
        if name not in ('Type', 'InitialCivics', 'Leaders'):
            rep.err(rn, t, 'merge entry for a live civilization may only hold Type, InitialCivics and Leaders (found <%s>)' % name)
    if 'InitialCivics' not in tags:
        rep.err(rn, t, 'merge entry without <InitialCivics>: copyNonDefaults would keep only the last civic option (DLL bug) - restate the core list')
    else:
        mine = [txt(x) for x in kids(tags['InitialCivics'])]
        if sorted(mine) != sorted(core['civics']):
            rep.err(rn, t, 'merge entry <InitialCivics> differs from the core list %s (it would replace it)' % ', '.join(core['civics']))
    names = _leader_names(info)
    if not names:
        rep.err(rn, t, 'merge entry adds no <Leaders>')
    for n in names:
        if n in core['leaders']:
            rep.warn(rn, t, '%s is already a leader of this civilization in the core file' % n)


def check_leaders_civs(leaders, civs, merges, misc, R, rep):
    if not (leaders or civs or merges):
        return
    leader_art = misc.get('LeaderheadArtInfo', {})
    civ_art = misc.get('CivilizationArtInfo', {})
    listed = collections.defaultdict(list)
    for t, info in list(civs.items()) + list(merges.items()):
        for n in _leader_names(info):
            listed[n].append(t)
    for t, info in merges.items():
        check_civ_merge(t, info, rep)
    neg = core_negative_traits()
    used_leader_art, used_civ_art = set(), set()
    for t, info in leaders.items():
        rn, tags = info['file'], info['tags']
        for need in ('Description', 'Civilopedia', 'ArtDefineTag', 'Traits', 'Flavors', 'FavoriteCivic', 'FavoriteReligion') + MUSIC_BLOCKS:
            if need not in tags:
                rep.err(rn, t, 'missing <%s> (every live leader has it)' % need)
        if not listed.get(t):
            rep.err(rn, t, 'leader is not listed in the <Leaders> of any staged civilization: nobody could ever play it')
        art = txt(tags.get('ArtDefineTag'))
        if art:
            used_leader_art.add(art)
            if art not in leader_art and art not in R['types']:
                rep.err(rn, t, 'ArtDefineTag %s is not defined by any staged *_CIV4ArtDefines_Leaderhead.xml' % art)
        fc = txt(tags.get('FavoriteCivic'))
        if fc and fc != 'NONE' and not fc.startswith('CIVIC_'):
            rep.err(rn, t, '<FavoriteCivic> %s is not a civic' % fc)
        fr = txt(tags.get('FavoriteReligion'))
        if fr and fr != 'NONE' and not fr.startswith('RELIGION_'):
            rep.err(rn, t, '<FavoriteReligion> %s is not a religion' % fr)
        if 'Traits' in tags:
            tl = []
            for x in kids(tags['Traits']):
                tt = [txt(y) for y in kids(x) if ln(y) == 'TraitType']
                bt = [txt(y) for y in kids(x) if ln(y) == 'bTrait']
                if tt and (not bt or bt[0] == '1'):
                    tl.append(tt[0])
            base = [x for x in tl if not (x.endswith('1') and x[:-1] in tl)]
            twins = [x for x in tl if x.endswith('1') and x[:-1] in tl]
            for b in base:
                if b + '1' in R['types'] and b + '1' not in tl:
                    rep.err(rn, t, 'trait %s without its twin %s1: the leader would lose it under Developing Leaders (iLinePriority)' % (b, b))
            if len(base) != 3 or len(twins) != 3:
                rep.warn(rn, t, 'live leaders carry 3 traits plus their 3 developing-leaders twins (found %d + %d)' % (len(base), len(twins)))
            nneg = sum(1 for b in base if b in neg)
            if nneg != 1:
                rep.warn(rn, t, 'live leaders have two positive traits and exactly one negative one (found %d negative)' % nneg)
        for blk in MUSIC_BLOCKS:
            if blk in tags and len(kids(tags[blk])) == 0:
                rep.err(rn, t, '<%s> is empty' % blk)
    common = collections.Counter(tuple(sorted(v['civics'])) for v in core_civs().values() if v['civics']).most_common(1)
    common = list(common[0][0]) if common else []
    try:
        culture_link = open(CULTURE_LINK_PY, encoding='latin-1').read()
    except IOError:
        culture_link = None
    for t, info in civs.items():
        rn, tags = info['file'], info['tags']
        for need in ('Description', 'ShortDescription', 'Adjective', 'Civilopedia', 'DefaultPlayerColor', 'ArtDefineTag',
                     'ArtStyleType', 'UnitArtStyleType', 'bPlayable', 'bAIPlayable', 'Cities', 'FreeBuildings', 'InitialCivics', 'Leaders'):
            if need not in tags:
                rep.err(rn, t, 'missing <%s>' % need)
        if not _leader_names(info):
            rep.err(rn, t, 'civilization without a leader')
        for n in _leader_names(info):
            if n not in leaders and n not in R['types']:
                rep.err(rn, t, 'leader %s does not exist' % n)
        cities = [txt(x) for x in kids(tags['Cities'])] if 'Cities' in tags else []
        if len(cities) < 30:
            rep.warn(rn, t, 'only %d city names (live civilizations have 37 to 93)' % len(cities))
        dup = [c for c, n in collections.Counter(cities).items() if n > 1]
        if dup:
            rep.err(rn, t, 'city name key used twice: %s' % ', '.join(dup))
        fb = [txt(x) for x in kids(tags['FreeBuildings'])] if 'FreeBuildings' in tags else []
        if 'BUILDING_PALACE' not in fb:
            rep.warn(rn, t, 'no BUILDING_PALACE in <FreeBuildings> (every playable live civilization has it)')
        if not any(b.startswith('BUILDING_C_N_') for b in fb):
            rep.warn(rn, t, 'no regional culture building BUILDING_C_N_* / C_AC_* in <FreeBuildings>')
        ic = [txt(x) for x in kids(tags['InitialCivics'])] if 'InitialCivics' in tags else []
        if common and sorted(ic) != common:
            rep.warn(rn, t, '<InitialCivics> differs from the list every live civilization uses')
        art = txt(tags.get('ArtDefineTag'))
        if art:
            used_civ_art.add(art)
            if art not in civ_art and art not in R['types']:
                rep.err(rn, t, 'ArtDefineTag %s is not defined by any staged *_CIV4ArtDefines_Civilization.xml' % art)
        pc = txt(tags.get('DefaultPlayerColor'))
        if pc and pc not in misc.get('PlayerColorInfo', {}) and pc not in R['types']:
            rep.err(rn, t, 'DefaultPlayerColor %s is not defined' % pc)
        if culture_link is not None and ('"%s"' % t) not in culture_link:
            rep.warn(rn, t, 'not in CvCultureLinkInterface.InitCoordinatesDictionary: with Culturally Linked Starts the '
                            'lookup raises KeyError - the installer must add the coordinate line (core_patch_LD.md)')
    for t, info in leader_art.items():
        if t not in used_leader_art:
            rep.warn(info['file'], t, 'leader art define not used by any staged leader')
    for t, info in civ_art.items():
        if t not in used_civ_art:
            rep.warn(info['file'], t, 'civilization art define not used by any staged civilization')
    for t, info in misc.get('ColorVal', {}).items():
        for ch_ in ('fRed', 'fGreen', 'fBlue', 'fAlpha'):
            v = txt(info['tags'].get(ch_))
            try:
                ok = v is not None and 0.0 <= float(v) <= 1.0
            except ValueError:
                ok = False
            if not ok:
                rep.err(info['file'], t, '<%s> must be a number from 0 to 1 (found %s)' % (ch_, v))


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
