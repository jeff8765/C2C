# -*- coding: utf-8 -*-
"""Builds content\\r7\\names_existing_r7.tsv: every Type and display name in the game as it is installed today.

    python tools\\build_names_r7.py                       writes HorizonsDev\\content\\r7\\names_existing_r7.tsv
    python tools\\build_names_r7.py --out FILE            another target
    python tools\\build_names_r7.py --compare OLD.tsv     also prints, per kind, old count / new count / added / gone
                                                          (default OLD: content\\r6\\names_existing_r6.tsv)

Read-only for the game: it parses Assets\\XML (core) and every module folder of the module load file, in load order,
with the merge semantics of the loader (survey\\c2c_model.py), plus the module folders that are switched OFF (source
"NOT LOADED: ...", for collision awareness only).

Columns (same as the round-6 file):  kind  type  name  source  hz_batch  tech_era  state
  kind      what the row is (table KIND_OF below; kinds the round-6 file lacked are marked "new in r7")
  type      the Type (for great-people names: the text key)
  name      the English display name, as the game text has it
  source    core | module:<folder> | NOT LOADED: <folder>, with " (+merge A,B)" when module entries patch it
  hz_batch  the Horizons batch that defines it (from the file name Horizons_<B>_...)
  tech_era  display name of the era of its technology (PrereqTech / TechPrereq; bonuses: TechReveal - new in r7),
            for techs their own era; empty for entries that are not loaded
  state     disabled (tech) | gated:tech-disabled(TECH_X) | gated:TECH_DUMMY
Left out: entries whose name key has no English text, and event choices longer than 70 characters (an "event" row
is a choice text, kept only where it is short enough to be mistaken for a name - the round-6 file's rule).
Event titles (kinds eventtrigger-title, saga-title) are not game texts: they are the titles the Horizons catalogue
gives each trigger (catalog\\data.json), as in the round-6 file.
"""
import collections
import csv
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(HZ, 'survey'))
import c2c_model as M  # noqa: E402

OUT_DEFAULT = os.path.join(HZ, 'content', 'r7', 'names_existing_r7.tsv')
OLD_DEFAULT = os.path.join(HZ, 'content', 'r6', 'names_existing_r6.tsv')
FIELDS = ['kind', 'type', 'name', 'source', 'hz_batch', 'tech_era', 'state']

# element tag -> kind.  The first block are the kinds of the round-6 file (same names); the second block is new.
KIND_OF = collections.OrderedDict([
    ('BonusInfo', 'bonus'), ('BuildInfo', 'build'), ('BuildingInfo', 'building'), ('CivicInfo', 'civic'),
    ('CivilizationInfo', 'civilization'), ('NewConceptInfo', 'concept'), ('CorporationInfo', 'corporation'),
    ('EraInfo', 'era'), ('EventInfo', 'event'), ('FeatureInfo', 'feature'), ('HeritageInfo', 'heritage'),
    ('ImprovementInfo', 'improvement'), ('LeaderHeadInfo', 'leader'), ('ProjectInfo', 'project'),
    ('PromotionInfo', 'promotion'), ('ReligionInfo', 'religion'), ('RouteInfo', 'route'),
    ('SpecialistInfo', 'specialist'), ('TechInfo', 'tech'), ('TerrainInfo', 'terrain'), ('TraitInfo', 'trait'),
    ('UnitInfo', 'unit'), ('VictoryInfo', 'victory'),
    # ---- new in r7 (the round-6 file had no rows of these)
    ('CivicOptionInfo', 'civicoption'), ('ConceptInfo', 'concept-basic'), ('SpecialBuildingInfo', 'specialbuilding'),
    ('UnitCombatInfo', 'unitcombat'), ('PromotionLineInfo', 'promotionline'), ('MissionInfo', 'mission'),
    ('OutcomeInfo', 'outcome'), ('VoteInfo', 'vote'), ('VoteSourceInfo', 'votesource'), ('GoodyInfo', 'goody'),
    ('PropertyInfo', 'property'), ('GameOptionInfo', 'gameoption'), ('HandicapInfo', 'handicap'),
    ('GameSpeedInfo', 'gamespeed'), ('WorldInfo', 'worldsize'), ('CultureLevelInfo', 'culturelevel'),
    ('MapCategoryInfo', 'mapcategory'), ('MapInfo', 'map'), ('ProcessInfo', 'process'),
    ('EspionageMissionInfo', 'espionagemission'), ('SpecialUnitInfo', 'specialunit'), ('HurryInfo', 'hurry'),
    ('UpkeepInfo', 'upkeep'), ('IdeaInfo', 'idea'), ('IdeaClassInfo', 'ideaclass'), ('CategoryInfo', 'category'),
    ('CommandInfo', 'command'), ('ControlInfo', 'control'), ('EmphasizeInfo', 'emphasize'),
    ('InvisibleInfo', 'invisible'), ('ClimateInfo', 'climate'), ('SeaLevelInfo', 'sealevel'),
    ('AdvisorInfo', 'advisor'), ('DomainInfo', 'domain'), ('YieldInfo', 'yield'), ('CommerceInfo', 'commerce'),
    ('CalendarInfo', 'calendar'), ('MonthInfo', 'month'), ('SeasonInfo', 'season'), ('AttitudeInfo', 'attitude'),
    ('MemoryInfo', 'memory'), ('DenialInfo', 'denial'), ('ForceControlInfo', 'forcecontrol'),
    ('TurnTimerInfo', 'turntimer'), ('MPOptionInfo', 'mpoption'), ('PlayerOptionInfo', 'playeroption'),
    ('GraphicOptionInfo', 'graphicoption'), ('InterfaceModeInfo', 'interfacemode'), ('CityTabInfo', 'citytab'),
])
R6_KINDS = ['bonus', 'build', 'building', 'civic', 'civilization', 'civilization-adjective',
            'civilization-shortdescription', 'concept', 'corporation', 'era', 'event', 'eventtrigger-title', 'feature',
            'greatperson-name', 'heritage', 'improvement', 'leader', 'project', 'promotion', 'religion', 'route',
            'saga-title', 'specialist', 'tech', 'terrain', 'trait', 'unit', 'victory']
TECH_TAGS = ('PrereqTech', 'TechPrereq')
EVENT_MAX = 70      # an event's "name" is its choice text; only short ones are kept (the round-6 file's rule)
BATCH_FILE = re.compile(r'^(?:zDepend_)?Horizons_([A-Z]{2})_', re.I)


def core_files():
    out = []
    for base, dirs, files in os.walk(M.XML):
        dirs.sort(key=lambda s: s.upper())
        low = base.lower()
        if os.sep + 'gametext' in low or os.sep + 'schema' in low:
            continue
        for f in sorted(files, key=lambda s: s.upper()):
            if f.lower().endswith('.xml'):
                out.append(os.path.join(base, f))
    return out


def module_files(d):
    out = []
    for base, dirs, files in os.walk(d):
        dirs.sort(key=lambda s: s.upper())
        for f in sorted(files, key=lambda s: s.upper()):
            if f.lower().endswith('.xml') and f != M.MLF_NAME:
                out.append(os.path.join(base, f))
    return out


def top_module(path):
    rel = os.path.relpath(path, M.MODULES).replace('\\', '/')
    return rel.split('/')[0]


def not_loaded_label(path):
    rel = os.path.relpath(os.path.dirname(path), M.MODULES).replace('\\', '/')
    return '/'.join(rel.split('/')[:2])


def hz_batch_of(path):
    m = BATCH_FILE.match(os.path.basename(path))
    return m.group(1).upper() if m else ''


class Rec(object):
    __slots__ = ('kind', 'type', 'tags', 'origin', 'batch', 'merges', 'loaded', 'file')


def scan(files, origin_of, recs, loaded):
    """Adds every <XInfo> with a <Type> of the files (in order) to recs[(kind, type)], merging repeats."""
    for path in files:
        try:
            root = M.parse_xml(path)
        except Exception as e:   # unreadable file: the game would not load it either
            print('PARSE FAIL %s: %s' % (M.rel(path), e))
            continue
        for el in root.iter():
            n = M.ln(el)
            kind = KIND_OF.get(n)
            if kind is None:
                continue
            tags = collections.OrderedDict()
            for c in el:
                cn = M.ln(c)
                if cn is not None and cn not in tags:
                    tags[cn] = c
            t = M.txt(tags.get('Type'))
            if not t:
                continue
            if 'ReplacementID' in tags:
                continue          # conditional replacement entries are not Types of their own
            key = (kind, t)
            if key not in recs:
                r = Rec()
                r.kind, r.type, r.tags, r.origin, r.batch, r.merges, r.loaded, r.file = (
                    kind, t, tags, origin_of(path), hz_batch_of(path), [], loaded, path)
                recs[key] = r
            elif loaded and recs[key].loaded:
                r = recs[key]
                in_modules = os.path.normcase(path).startswith(os.path.normcase(M.MODULES))
                if M.txt(tags.get('bForceOverwrite')) == '1':
                    # the whole entry is replaced: the overwriting file is the definer from here on
                    r.tags, r.origin, r.batch, r.merges, r.file = tags, origin_of(path), hz_batch_of(path), [], path
                    continue
                for k, v in tags.items():
                    if k != 'Type':
                        r.tags[k] = v
                # label of a merge: the Horizons batch, the module folder, or (core on core) the file's folder
                tm = top_module(path) if in_modules else os.path.basename(os.path.dirname(path))
                r.merges.append(hz_batch_of(path) if tm == 'Horizons' and hz_batch_of(path) else tm)
            # an entry of a module that is not loaded never changes a loaded one


def build():
    text, src, conflicts, text_files, n = M.load_gametext()
    leaves, disabled = M.module_leaf_dirs('listed')
    recs = collections.OrderedDict()
    scan(core_files(), lambda p: 'core', recs, True)
    for d in leaves:
        scan(module_files(d), lambda p: 'module:' + top_module(p), recs, True)
    for d in disabled:
        if os.path.isdir(d):
            scan(module_files(d), lambda p: 'NOT LOADED: ' + not_loaded_label(p), recs, False)

    # eras and techs
    era_name = {}
    for (kind, t), r in recs.items():
        if kind == 'era':
            era_name[t] = (text.get(M.txt(r.tags.get('Description'))) or t).strip()
    techs = {}
    for (kind, t), r in recs.items():
        if kind == 'tech':
            techs[t] = {'era': M.txt(r.tags.get('Era')), 'disabled': M.txt(r.tags.get('bDisable')) == '1'}

    def english(key):
        if not key:
            return ''
        v = text.get(key)
        return (M.clean_name(v) or '') if v else ''

    def source_of(r):
        s = r.origin
        if r.merges:
            s += ' (+merge %s)' % ','.join(sorted(set(r.merges)))
        return s

    def tech_cols(r):
        if not r.loaded:
            return '', ''             # not in the game: no era, no state (as the round-6 file)
        if r.kind == 'tech':
            t = techs[r.type]
            return era_name.get(t['era'], ''), ('disabled' if t['disabled'] else '')
        tech = None
        for tg in (('TechReveal', 'TechCityTrade') if r.kind == 'bonus' else TECH_TAGS):
            v = M.txt(r.tags.get(tg))
            if v and v != 'NONE':
                tech = v
                break
        if not tech or tech not in techs:
            return '', ''
        era = era_name.get(techs[tech]['era'], '')
        if tech == 'TECH_DUMMY':
            return era, 'gated:TECH_DUMMY'
        if techs[tech]['disabled']:
            return era, 'gated:tech-disabled(%s)' % tech
        return era, ''

    rows = []
    unnamed = collections.Counter()
    long_events = [0]
    for (kind, t), r in recs.items():
        era, state = tech_cols(r)
        batch = r.batch if r.origin == 'module:Horizons' else ''
        names = [(kind, 'Description')]
        if kind == 'civilization':
            names += [('civilization-shortdescription', 'ShortDescription'), ('civilization-adjective', 'Adjective')]
        for k2, tag in names:
            nm = english(M.txt(r.tags.get(tag)))
            if not nm:
                unnamed[k2] += 1
                continue
            if kind == 'event' and len(nm) > EVENT_MAX:
                long_events[0] += 1
                continue
            rows.append({'kind': k2, 'type': t, 'name': nm, 'source': source_of(r), 'hz_batch': batch,
                         'tech_era': era, 'state': state})
    # great-people names: every <UniqueName> of every loaded unit entry, with the file that carries it
    seen_gp = set()

    def gp_scan(files, origin_of):
        for path in files:
            if 'unitinfos' not in os.path.basename(path).lower():
                continue
            root = M.parse_xml(path)
            for el in root.iter():
                if M.ln(el) != 'UniqueName':
                    continue
                key = M.txt(el)
                if not key or key in seen_gp:
                    continue
                seen_gp.add(key)
                nm = english(key)
                if not nm:
                    unnamed['greatperson-name'] += 1
                    continue
                o = origin_of(path)
                rows.append({'kind': 'greatperson-name', 'type': key, 'name': nm, 'source': o,
                             'hz_batch': hz_batch_of(path) if o == 'module:Horizons' else '', 'tech_era': '', 'state': ''})
    gp_scan(core_files(), lambda p: 'core')
    for d in leaves:
        gp_scan(module_files(d), lambda p: 'module:' + top_module(p))

    # catalogue titles of the Horizons event triggers (not game texts)
    cat = os.path.join(HZ, 'catalog', 'data.json')
    if os.path.exists(cat):
        data = json.load(io.open(cat, encoding='utf-8'))

        def plain(s):
            return re.sub(r'<[^>]+>', '', s or '').strip()
        for e in data.get('events', []):
            rows.append({'kind': 'eventtrigger-title', 'type': e['id'], 'name': plain(e['title']),
                         'source': 'module:Horizons', 'hz_batch': e.get('batch', ''), 'tech_era': '', 'state': ''})
        ep = data.get('epics') or {}
        for r_ in ep.get('races', []):
            rows.append({'kind': 'eventtrigger-title', 'type': r_['id'], 'name': plain(r_['title']),
                         'source': 'module:Horizons', 'hz_batch': r_.get('batch', ''), 'tech_era': '', 'state': ''})
        for s_ in ep.get('sagas', []):
            rows.append({'kind': 'saga-title', 'type': s_['id'], 'name': plain(s_['name']),
                         'source': 'module:Horizons', 'hz_batch': s_.get('batch', ''), 'tech_era': '', 'state': ''})
            for ch in s_.get('chapters', []):
                rows.append({'kind': 'eventtrigger-title', 'type': ch['id'], 'name': plain(ch['title']),
                             'source': 'module:Horizons', 'hz_batch': s_.get('batch', ''), 'tech_era': '', 'state': ''})
    else:
        print('NOTE: catalog\\data.json is missing: no eventtrigger-title / saga-title rows')
    rows.sort(key=lambda r: (r['kind'], r['name'].lower(), r['type']))
    if long_events[0]:
        unnamed['event (choice text longer than %d characters)' % EVENT_MAX] = long_events[0]
    return rows, unnamed


def write(rows, path):
    with io.open(path, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f, delimiter='\t', lineterminator='\n', quoting=csv.QUOTE_NONE, escapechar=None, quotechar=None)
        w.writerow(FIELDS)
        for r in rows:
            w.writerow([r[k].replace('\t', ' ').replace('\n', ' ').replace('\r', ' ') for k in FIELDS])


def read(path):
    with io.open(path, encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


def compare(rows, old_path, verbose):
    old = read(old_path)
    kinds = sorted(set(r['kind'] for r in rows) | set(r['kind'] for r in old))
    o_by = collections.defaultdict(dict)
    n_by = collections.defaultdict(dict)
    for r in old:
        o_by[r['kind']][r['type']] = r
    for r in rows:
        n_by[r['kind']][r['type']] = r
    print('%-30s %7s %7s %7s %7s %8s' % ('kind', 'old', 'new', 'added', 'gone', 'renamed'))
    ok = True
    for k in kinds:
        o, n = o_by[k], n_by[k]
        added = sorted(set(n) - set(o))
        gone = sorted(set(o) - set(n))
        ren = sorted(t for t in set(o) & set(n) if o[t]['name'] != n[t]['name'])
        flag = ''
        if len(n) < len(o):
            flag = '   <-- FEWER than the old file'
            ok = False
        print('%-30s %7d %7d %7d %7d %8d%s' % (k, len(o), len(n), len(added), len(gone), len(ren), flag))
        if verbose:
            for t in gone:
                print('      gone     %s  "%s"  [%s]' % (t, o[t]['name'], o[t]['source']))
            for t in ren:
                print('      renamed  %s  "%s" -> "%s"' % (t, o[t]['name'], n[t]['name']))
            if 0 < len(added) <= verbose:
                for t in added:
                    print('      added    %s  "%s"  [%s %s]' % (t, n[t]['name'], n[t]['source'], n[t]['hz_batch']))
            elif added:
                by = collections.Counter((n[t]['source'], n[t]['hz_batch']) for t in added)
                print('      added by source: %s' % ', '.join('%s%s x%d' % (s, ('/' + b) if b else '', c) for (s, b), c in sorted(by.items())))
    print('old rows %d, new rows %d; every kind at least as large as before: %s' % (len(old), len(rows), 'YES' if ok else 'NO'))
    return ok


def main(argv):
    out = OUT_DEFAULT
    old = None
    verbose = 0
    i = 0
    while i < len(argv):
        a = argv[i]
        if a == '--out':
            out = argv[i + 1]
            i += 1
        elif a == '--compare':
            if i + 1 < len(argv) and not argv[i + 1].startswith('--'):
                old = argv[i + 1]
                i += 1
            else:
                old = OLD_DEFAULT
        elif a == '--list':
            verbose = int(argv[i + 1])
            i += 1
        elif a in ('-h', '--help'):
            print(__doc__)
            return 0
        i += 1
    rows, unnamed = build()
    write(rows, out)
    by = collections.Counter(r['kind'] for r in rows)
    print('wrote %s: %d rows, %d kinds' % (out, len(rows), len(by)))
    if unnamed:
        print('entries without an English name (left out): %s' % ', '.join('%s %d' % kv for kv in sorted(unnamed.items())))
    if old:
        return 0 if compare(rows, old, verbose or 40) else 1
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
