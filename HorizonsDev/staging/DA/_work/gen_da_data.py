# -*- coding: utf-8 -*-
"""gen_da_data.py - writes HZ\\staging\\DA\\Python\\Contrib\\HzCrescendoData.py (batch DA, round 8 "Crescendo").

Every table of HzCrescendo.py is generated here from the round's source files; the data module is never edited by
hand.  Read-only towards everything except the one output file (and _work\\gen_da_data.log).

Sources (each table says where it comes from in the generated file, too):
  STATIONS / MARKERS      ROUND8_GUIDE.md section 5.2 (Types fixed there); marker rules = PYTHON_SPEC_R8.md 2.1
  CAPSTONES_R8            ROUND8_GUIDE.md 1.3 (BUILDING_HZ_CAPSTONE_<THREAD>, twenty THREAD names)
  CAPSTONES_R7            live Assets\\Modules\\Horizons\\Horizons_<T?>_CIV4BuildingInfos.xml of the 19 round-7 thread
                          batches: the one National Wonder of each batch with PrereqAmountBuildings on the batch's own
                          buildings (ROUND7_GUIDE rule 7); OVERRIDE_R7 settles a batch with more than one candidate
  DEPARTURE_HALLS         live Horizons_AX buildings BUILDING_HZ_DEPARTURE_* + staged DV buildings of the same prefix
  TERRAFORMED_WONDERS     live BUILDING_TERRAFORMED_* World Wonders (iMaxGlobalInstances set) of every building file
  MARS_TERRAINS           every live TerrainInfo with MAPCATEGORY_MARTIAN (core + modules)
  CULTURE_LEVEL           CityCulture of the live VICTORY_CULTURAL (spec 1: "the level the live Cultural victory uses")
  SECRETARY_VOTE / CHARTER_VOTES   staged DC VoteInfos of DIPLOVOTE_HZ_SOL_ASSEMBLY (stub until DC is staged)
  FILTERS                 HZ\\staging\\DF\\filters_DF.tsv (stub until DF is staged; format in notes_DA.md)
  R8_TECHS                content\\r8\\TECH_PLAN_R8.tsv rows of round 8 (until the plan has them: TECH_DRAFT_R8.tsv)
"""
import os, re, sys, glob, csv, datetime
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
DA = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(DA))
MOD = os.path.dirname(HZ)
ASSETS = os.path.join(MOD, 'Assets')
LIVE_HZ = os.path.join(ASSETS, 'Modules', 'Horizons')
STAGING = os.path.join(HZ, 'staging')
GUIDE = os.path.join(HZ, 'content', 'ROUND8_GUIDE.md')
PLAN = os.path.join(HZ, 'content', 'r8', 'TECH_PLAN_R8.tsv')
DRAFT = os.path.join(HZ, 'content', 'r8', 'TECH_DRAFT_R8.tsv')
NAMES = os.path.join(HZ, 'content', 'r8', 'names_existing_r8.tsv')
OUT = os.path.join(DA, 'Python', 'Contrib', 'HzCrescendoData.py')
LOG = os.path.join(HERE, 'gen_da_data.log')

LINES = []
PROBLEMS = []


def say(s):
    LINES.append(s)


def problem(s):
    PROBLEMS.append(s)
    LINES.append('PROBLEM ' + s)


# ------------------------------------------------------------------------------------------------ XML helpers
def strip_ns(tag):
    if '}' in tag:
        return tag.split('}', 1)[1]
    return tag


def parse(path):
    """ElementTree of an XML file (comments are dropped by the parser), namespaces stripped from every tag."""
    tree = ET.parse(path)
    root = tree.getroot()
    for el in root.iter():
        el.tag = strip_ns(el.tag)
    return root


def child_text(el, name, default=None):
    c = el.find(name)
    if c is None or c.text is None:
        return default
    return c.text.strip()


def entries(root, entry_tag):
    return [e for e in root.iter(entry_tag)]


# ------------------------------------------------------------------------------------------- 1. the guide 5.2
MARKER_RULES = {
    # Type: (rule code in HzCrescendo, gate station Type or None, how often)
    'BUILDING_HZ_VOYAGE_FLEET_AWAY': ('fleet', 'BUILDING_HZ_VOYAGE_PRECURSORS', 'turn'),
    'BUILDING_HZ_VOYAGE_LANDFALL': ('landfall', 'BUILDING_HZ_VOYAGE_FLEET_AWAY', 'turn'),
    'BUILDING_HZ_GARDEN_GREEN_MARS': ('green', 'BUILDING_HZ_GARDEN_INSTITUTE', 'scan'),
    'BUILDING_HZ_GARDEN_LIVING_WORLDS': ('living', 'BUILDING_HZ_GARDEN_INSTITUTE', 'fifth'),
    'BUILDING_HZ_CONCORD_SPEAKER': ('speaker', None, 'turn'),
    'BUILDING_HZ_CONCORD_CHARTER': ('charter', None, 'turn'),
    'BUILDING_HZ_CONCORD_OPEN_SKIES': ('skies', 'BUILDING_HZ_CONCORD_ENVOYS', 'fifth'),
    'BUILDING_HZ_CHRONICLE_CRAFTS': ('crafts', 'BUILDING_HZ_CHRONICLE_HALL', 'fifth'),
    'BUILDING_HZ_CHRONICLE_WONDERS': ('wonders', 'BUILDING_HZ_CHRONICLE_HALL', 'fifth'),
}
DESTINY_VICTORY = (('Voyage', 'VOYAGE'), ('Garden', 'GARDEN'), ('Concord', 'CONCORD'), ('Chronicle', 'CHRONICLE'))


def read_guide():
    text = open(GUIDE, encoding='utf-8').read()
    m = re.search(r'### 5\.2 Stations.*?\n(\|.*?)\n\n', text, re.S)
    if not m:
        problem('guide: section 5.2 table not found')
        return [], []
    stations = []
    cur = None
    for line in m.group(1).splitlines():
        cells = [c.strip() for c in line.strip().strip('|').split('|')]
        if len(cells) < 5 or cells[1] in ('#', '---') or cells[0].startswith('---'):
            continue
        if cells[0]:
            cur = cells[0]
        num = cells[1]
        typ = cells[2].strip('`')
        name = cells[3]
        kind = cells[4]
        if not num.isdigit() or not typ.startswith('BUILDING_HZ_'):
            continue
        if kind.startswith('built'):
            k = 'built'
        elif kind.startswith('marker'):
            k = 'marker'
        elif kind.startswith('finale'):
            k = 'finale'
        else:
            problem('guide: unknown station kind %r of %s' % (kind, typ))
            k = kind
        stations.append((cur, int(num), typ, name, k))
    m2 = re.search(r'THREAD = ([A-Z,\s]+?)\s*\(display name', text)
    threads = []
    if m2:
        threads = [t.strip() for t in re.split(r'[,\s]+', m2.group(1)) if t.strip()]
    else:
        problem('guide: capstone THREAD list (1.3) not found')
    return stations, threads


# ------------------------------------------------------------------------------------------- 2. live XML
R7_THREADS = ('TL', 'TH', 'TN', 'TC', 'TK', 'TQ', 'TM', 'TS', 'TJ', 'TP', 'TA', 'TF', 'TG', 'TW', 'TU', 'TB', 'TE',
              'TO', 'TD')
OVERRIDE_R7 = {}        # batch -> capstone Type, only where the rule below finds more than one candidate


def r7_capstones():
    out = []
    for b in R7_THREADS:
        path = os.path.join(LIVE_HZ, 'Horizons_%s_CIV4BuildingInfos.xml' % b)
        if not os.path.exists(path):
            problem('round-7 capstone: %s missing' % path)
            continue
        root = parse(path)
        own = set()
        nws = []
        for e in entries(root, 'BuildingInfo'):
            t = child_text(e, 'Type')
            own.add(t)
        for e in entries(root, 'BuildingInfo'):
            t = child_text(e, 'Type')
            if child_text(e, 'iMaxPlayerInstances', '-1') in ('-1', None):
                continue
            pab = e.find('PrereqAmountBuildings')
            if pab is None:
                continue
            names = [child_text(p, 'BuildingType') for p in pab.iter('PrereqBuilding')]
            if names and all(n in own for n in names):
                nws.append(t)
        if b in OVERRIDE_R7:
            pick = OVERRIDE_R7[b]
            say('round-7 capstone %s: %s (override; candidates %s)' % (b, pick, ', '.join(nws)))
            out.append((b, pick))
        elif len(nws) == 1:
            say('round-7 capstone %s: %s' % (b, nws[0]))
            out.append((b, nws[0]))
        else:
            problem('round-7 capstone %s: %d candidates %s - add OVERRIDE_R7' % (b, len(nws), nws))
    return out


def all_building_files():
    files = glob.glob(os.path.join(ASSETS, 'XML', 'Buildings', '*CIV4BuildingInfos.xml'))
    files += glob.glob(os.path.join(ASSETS, 'Modules', '**', '*CIV4BuildingInfos.xml'), recursive=True)
    return files


def terraformed_wonders():
    found = {}
    for path in all_building_files():
        if 'BUILDING_TERRAFORMED_' not in open(path, encoding='utf-8', errors='replace').read():
            continue
        root = parse(path)
        for e in entries(root, 'BuildingInfo'):
            t = child_text(e, 'Type')
            if t and t.startswith('BUILDING_TERRAFORMED_'):
                g = child_text(e, 'iMaxGlobalInstances')
                if g is not None and g != '-1':
                    found[t] = os.path.relpath(path, MOD)
    out = sorted(found)
    say('terraformed World Wonders: %d (%s)' % (len(out), ', '.join(x.replace('BUILDING_TERRAFORMED_', '') for x in out)))
    return out


def departure_halls():
    out = []
    path = os.path.join(LIVE_HZ, 'Horizons_AX_CIV4BuildingInfos.xml')
    for e in entries(parse(path), 'BuildingInfo'):
        t = child_text(e, 'Type')
        if t and t.startswith('BUILDING_HZ_DEPARTURE_'):
            out.append(t)
    say('departure halls, round 6 (live AX): %d' % len(out))
    dv = glob.glob(os.path.join(STAGING, 'DV', 'Modules', 'Horizons', '*CIV4BuildingInfos.xml'))
    n = 0
    for path in dv:
        for e in entries(parse(path), 'BuildingInfo'):
            t = child_text(e, 'Type')
            if t and t.startswith('BUILDING_HZ_DEPARTURE_') and t not in out:
                out.append(t)
                n += 1
    if not dv:
        say('departure halls, batch DV: not staged yet (stub: none)')
    else:
        say('departure halls, batch DV: %d' % n)
        if n != 6:
            problem('batch DV should bring six departure halls BUILDING_HZ_DEPARTURE_*, found %d' % n)
    return out


def mars_terrains():
    files = glob.glob(os.path.join(ASSETS, 'XML', 'Terrain', '*CIV4TerrainInfos.xml'))
    files += glob.glob(os.path.join(ASSETS, 'Modules', '**', '*CIV4TerrainInfos.xml'), recursive=True)
    out = []
    for path in files:
        for e in entries(parse(path), 'TerrainInfo'):
            t = child_text(e, 'Type')
            cats = [c.text.strip() for c in e.iter('MapCategoryType') if c.text]
            if 'MAPCATEGORY_MARTIAN' in cats and t not in out:
                out.append(t)
    say('Martian terrains: %s' % ', '.join(out))
    if 'TERRAIN_GREEN_MARS' not in out:
        problem('TERRAIN_GREEN_MARS is not a Martian terrain in the live XML')
    return out


def culture_level():
    root = parse(os.path.join(ASSETS, 'XML', 'GameInfo', 'CIV4VictoryInfo.xml'))
    for e in entries(root, 'VictoryInfo'):
        if child_text(e, 'Type') == 'VICTORY_CULTURAL':
            lvl = child_text(e, 'CityCulture')
            say('culture level of the live Cultural victory: %s' % lvl)
            return lvl
    problem('VICTORY_CULTURAL not found')
    return None


# ------------------------------------------------------------------------------------------- 3. other batches
ASSEMBLY_SOURCE = 'DIPLOVOTE_HZ_SOL_ASSEMBLY'


def assembly_votes():
    files = glob.glob(os.path.join(STAGING, 'DC', 'Modules', 'Horizons', '*CIV4VoteInfo.xml'))
    if not files:
        say('Sol Assembly votes: batch DC not staged yet (stub: no secretary vote, no Charter)')
        return None, []
    sec = []
    charter = []
    for path in files:
        for e in entries(parse(path), 'VoteInfo'):
            t = child_text(e, 'Type')
            srcs = [child_text(d, 'DiploVoteType') for d in e.iter('DiploVote') if child_text(d, 'bValid', '0') == '1']
            if ASSEMBLY_SOURCE not in srcs:
                continue
            if child_text(e, 'bSecretaryGeneral', '0') == '1':
                sec.append(t)
            elif child_text(e, 'bVictory', '0') == '1':
                problem('Sol Assembly vote %s is a victory vote (forbidden, guide 5.3)' % t)
            else:
                charter.append(t)
    if len(sec) != 1:
        problem('Sol Assembly: %d secretary votes (%s), expected exactly one' % (len(sec), sec))
    say('Sol Assembly: secretary vote %s, Charter resolutions %d' % (sec, len(charter)))
    if charter and len(charter) != 6:
        problem('Sol Assembly: %d Charter resolutions, the guide says six' % len(charter))
    return (sec and sec[0] or None), charter


def filters():
    path = os.path.join(STAGING, 'DF', 'filters_DF.tsv')
    if not os.path.exists(path):
        say('Great Filters: batch DF not staged yet (stub: no filter)')
        return []
    rows = []
    with open(path, encoding='utf-8') as f:
        for r in csv.DictReader(f, delimiter='\t'):
            alts = []
            for a in (r.get('prepared') or '').split(';'):
                a = a.strip()
                if not a:
                    continue
                if a.startswith('tech:'):
                    alts.append(('tech', a[5:].strip()))
                elif a.startswith('capstone:'):
                    alts.append(('building', 'BUILDING_HZ_CAPSTONE_' + a[9:].strip(), 1))
                elif a.startswith('building:'):
                    t, n = a[9:].split('>=')
                    alts.append(('building', t.strip(), int(n)))
                elif a.startswith('prep>='):
                    alts.append(('prep', int(a[6:])))
                else:
                    problem('filters_DF.tsv: unknown alternative %r' % a)
            rows.append((int(r['k']), r['era'].strip(), r['warn_trigger'].strip(), r['trial_trigger'].strip(),
                         tuple(x.strip() for x in r['warn_events'].split(',') if x.strip()),
                         r['ready_event'].strip(), r['price_event'].strip(), r['endure_event'].strip(), tuple(alts)))
    rows.sort()
    say('Great Filters: %d rows' % len(rows))
    return rows


def prepared_level():
    """The Preparedness a city needs to count as "prepared" for the prepared-city story choices: the lower bound of
    batch YP's first good level, "Watchful", in the level table of HZ\\staging\\YP\\preparedness_block.md
    ("| Watchful | 100 .. 299 |"; YP section 4: "'>= 100' = any good level"). Agreed with batch ZF on 2026-11-14:
    two of its three stories are Medieval / Atomic, when cities carry only small sources. None until YP fixes it."""
    path = os.path.join(STAGING, 'YP', 'preparedness_block.md')
    if not os.path.exists(path):
        say('Preparedness: batch YP not staged yet (stub: PREPARED_LEVEL None - prepared-city choices never offered)')
        return None
    m = re.search(r'^\|\s*Watchful\s*\|\s*(-?\d+)\s*\.\.', open(path, encoding='utf-8').read(), re.M)
    if not m:
        problem('Preparedness: no "| Watchful | <n> .." row in the level table of %s' % os.path.relpath(path, HZ))
        return None
    say('Preparedness: PREPARED_LEVEL %s (lower bound of the first good level, Watchful, batch YP)' % m.group(1))
    return int(m.group(1))


# Stage B 16.1 (r16-census, 2026-12-08): round 16's own buildings (the Keystone in DY's file) are NOT round 8's
# stations - HzSunward rebinds the table at run time and only while it is round 8's one-station tuple
R16_BUILDING_FILE = re.compile(r'^(zDepend_)?Horizons_(SW|SU|ST|MF|DY|SF|SP|SL|SM)_', re.I)


def dyson_carriers():
    """The live buildings carrying a threshold for VICTORY_DYSON_SWARM (the fifth destiny of destinyReport)."""
    out = []
    for path in all_building_files():
        if R16_BUILDING_FILE.match(os.path.basename(path)):
            continue
        raw = open(path, encoding='utf-8', errors='replace').read()
        if 'VICTORY_DYSON_SWARM' not in raw:
            continue
        for e in entries(parse(path), 'BuildingInfo'):
            for th in e.iter('VictoryThreshold'):
                if child_text(th, 'VictoryType') == 'VICTORY_DYSON_SWARM' and child_text(e, 'Type') not in out:
                    out.append(child_text(e, 'Type'))
    say('Dyson Swarm carriers (live): %s' % ', '.join(out))
    if not out:
        problem('no live building carries a threshold for VICTORY_DYSON_SWARM')
    return out


DESTINY_BATCHES = ('DS', 'DV', 'DG', 'DC', 'DK', 'DF')


def tracked():
    """Every granted (iCost -1) building of the destiny batches except the Departure Halls: the markers, the
    Filters' two answers, the twelve lessons and the Epilogues' rewards. What a player owns of these is recorded,
    and a copy lost with a captured capital is granted again to the current capital (PYTHON_SPEC stage 2, rule a)."""
    out = []
    for b in DESTINY_BATCHES:
        for path in glob.glob(os.path.join(STAGING, b, 'Modules', 'Horizons', '*CIV4BuildingInfos.xml')):
            for e in entries(parse(path), 'BuildingInfo'):
                t = child_text(e, 'Type')
                if child_text(e, 'iCost') == '-1' and not t.startswith('BUILDING_HZ_DEPARTURE_') and t not in out:
                    out.append(t)
    say('tracked granted buildings: %d (%s)' % (len(out), ', '.join(x.replace('BUILDING_HZ_', '') for x in out)))
    return out


def epilogue_trigger():
    """DS's Epilogue trigger (fired by hzSwarmEpilogue 5 turns x speed after the Coordinator is first seen)."""
    path = os.path.join(STAGING, 'DS', 'Modules', 'Horizons', 'Horizons_DS_CIV4EventTriggerInfos.xml')
    if not os.path.exists(path):
        problem('batch DS not staged: no Epilogue trigger')
        return None
    for e in entries(parse(path), 'EventTriggerInfo'):
        t = child_text(e, 'Type')
        if t == 'EVENTTRIGGER_HZ_DS_EPILOGUE':
            py = child_text(e, 'PythonCanDo')
            if py != 'hzSwarmEpilogue':
                say('NOTE: EVENTTRIGGER_HZ_DS_EPILOGUE has PythonCanDo %r - gen_ds.py still needs '
                    '<PythonCanDo>hzSwarmEpilogue</PythonCanDo> (DA_STAGE2_NOTES 6)' % py)
            return t
    problem('EVENTTRIGGER_HZ_DS_EPILOGUE not found in batch DS')
    return None


def r7_techs():
    """The technology Types of round 7 (plan rows of round 7 = the 141 woven by batch TX): with the patch
    patch_hztapestry_DA.md, round 7's Old Books offers only these - positively listed, so that round 8 and any later
    round sharing the prefix TECH_HZ_ stay out."""
    with open(PLAN, encoding='utf-8') as f:
        rows = [r['type'].strip() for r in csv.DictReader(f, delimiter='\t') if (r.get('round') or '').strip() == '7']
    say('R7_TECHS: %d round-7 technologies (plan)' % len(rows))
    if len(rows) != 141:
        problem('R7_TECHS: %d rows of round 7 in the plan, expected 141' % len(rows))
    return rows


def r8_techs():
    src = None
    rows = []
    if os.path.exists(PLAN):
        with open(PLAN, encoding='utf-8') as f:
            rows = [r for r in csv.DictReader(f, delimiter='\t') if (r.get('round') or '').strip() == '8']
        src = PLAN
    if not rows:
        with open(DRAFT, encoding='utf-8') as f:
            rows = list(csv.DictReader(f, delimiter='\t'))
        src = DRAFT
        say('R8_TECHS: the plan has no round-8 rows yet - provisional table from TECH_DRAFT_R8.tsv')
    out = []
    for r in rows:
        th = r['thread'].strip()
        if th in ('FA', 'FB'):
            continue            # founding technologies of religions: never granted (spec 5)
        era = r['era'].strip().upper()
        stellar = th in ('DS', 'DV', 'DG', 'DC', 'DK', 'DF') and era in ('STELLAR', 'GALACTIC', 'C2C_ERA_GALACTIC')
        out.append((r['type'].strip(), th, era, stellar))
    say('R8_TECHS: %d rows from %s (%d destiny Stellar)' % (len(out), os.path.relpath(src, HZ),
                                                             len([x for x in out if x[3]])))
    return out


# ------------------------------------------------------------------------------------------- 4. checks + write
ERA_GATEWAYS = (
    # era Type -> its gateway technology (ENGINE_FACTS_R6 C14: every playable era from Ancient on opens with one)
    ('C2C_ERA_ANCIENT', 'TECH_SEDENTARY_LIFESTYLE'), ('C2C_ERA_CLASSICAL', 'TECH_CLASSICAL_LIFESTYLE'),
    ('C2C_ERA_MEDIEVAL', 'TECH_MEDIEVAL_LIFESTYLE'), ('C2C_ERA_RENAISSANCE', 'TECH_RENAISSANCE_LIFESTYLE'),
    ('C2C_ERA_INDUSTRIAL', 'TECH_INDUSTRIAL_LIFESTYLE'), ('C2C_ERA_ATOMIC', 'TECH_ATOMIC_LIFESTYLE'),
    ('C2C_ERA_INFORMATION', 'TECH_INFORMATION_LIFESTYLE'), ('C2C_ERA_NANOTECH', 'TECH_NANOTECH_LIFESTYLE'),
    ('C2C_ERA_TRANSHUMAN', 'TECH_TRANSHUMAN_LIFESTYLE'), ('C2C_ERA_GALACTIC', 'TECH_GALACTIC_LIFESTYLE'),
)


def load_names():
    names = set()
    with open(NAMES, encoding='utf-8') as f:
        for r in csv.DictReader(f, delimiter='\t'):
            names.add(r['type'])
    return names


def lit(v, indent='\t'):
    """A Python-2.4 literal (tuples / strings / ints / None / bools) on one line."""
    if isinstance(v, bool):
        return v and 'True' or 'False'
    if v is None:
        return 'None'
    if isinstance(v, int):
        return str(v)
    if isinstance(v, str):
        assert all(ord(c) < 128 for c in v), v
        return '"%s"' % v.replace('\\', '\\\\').replace('"', '\\"')
    if isinstance(v, (tuple, list)):
        inner = ', '.join(lit(x) for x in v)
        if len(v) == 1:
            inner += ','
        return '(' + inner + ')'
    raise TypeError(repr(v))


def block(name, rows, comment):
    out = ['', '# ' + comment.replace('\n', '\n# '), '%s = (' % name]
    for r in rows:
        out.append('\t%s,' % lit(r))
    out.append(')')
    return out


def main():
    stations, threads = read_guide()
    say('guide 5.2: %d stations; 1.3: %d capstone threads' % (len(stations), len(threads)))
    if len(stations) != 19:
        problem('guide 5.2: expected 19 stations (5 + 5 + 5 + 4), found %d' % len(stations))
    if len(threads) != 20:
        problem('guide 1.3: expected 20 THREAD names, found %d' % len(threads))
    markers = []
    for dest, num, typ, name, kind in stations:
        if kind == 'marker':
            if typ not in MARKER_RULES:
                problem('marker %s has no rule in PYTHON_SPEC 2.1' % typ)
                continue
            rule, gate, often = MARKER_RULES[typ]
            markers.append((typ, rule, gate, often))
    for t in MARKER_RULES:
        if t not in [m[0] for m in markers]:
            problem('rule for %s, but the guide does not list it as a marker' % t)
    gates = set(m[2] for m in markers if m[2])
    for g in gates:
        if g not in [s[2] for s in stations]:
            problem('gate %s is not a station of the guide' % g)

    destinies = []
    for dname, key in DESTINY_VICTORY:
        rows = tuple((num, typ, kind) for dest, num, typ, name, kind in stations if dest == dname)
        destinies.append((key, 'VICTORY_HZ_' + key, rows))

    cap_r8 = tuple('BUILDING_HZ_CAPSTONE_' + t for t in threads)
    cap_r7 = r7_capstones()
    if len(cap_r7) != 19:
        problem('round-7 capstones: %d of 19' % len(cap_r7))
    halls = departure_halls()
    terra = terraformed_wonders()
    if len(terra) not in (16, 17):
        problem('terraformed World Wonders: %d (spec says 16)' % len(terra))
    mars = mars_terrains()
    lvl = culture_level()
    sec, charter = assembly_votes()
    flt = filters()
    techs = r8_techs()
    prep = prepared_level()
    dyson = dyson_carriers()
    r7 = r7_techs()
    track = tracked()
    for m in markers:
        if m[0] not in track:
            problem('marker %s is not a granted (iCost -1) building of a staged destiny batch' % m[0])
    epi = epilogue_trigger()

    names = load_names()
    live_needed = list(cap for b, cap in cap_r7) + halls[:6] + terra + mars + ['BUILD_TERRAFORM_MARS'] + \
        [g for e, g in ERA_GATEWAYS] + [e for e, g in ERA_GATEWAYS]
    for t in live_needed:
        if t not in names:
            problem('live Type %s not in names_existing_r8.tsv' % t)

    out = ['# HzCrescendoData.py - Horizons pack, round 8 "Crescendo", batch DA: the tables of HzCrescendo.py.',
           '# GENERATED by HorizonsDev\\staging\\DA\\_work\\gen_da_data.py on %s - never edit by hand.'
           % datetime.datetime.now().strftime('%Y-%m-%d %H:%M'),
           '# Plain literals only (Python 2.4). Types are names; HzCrescendo resolves them at run time and skips any',
           '# that the running game does not have.']
    out += block('VICTORIES', [('VICTORY_HZ_' + k) for d, k in DESTINY_VICTORY],
                 'The four victories, in the fixed order of Horizons_DA_CIV4VictoryInfo.xml.')
    out += block('DESTINIES', destinies,
                 '(key, victory, ((number, station Type, kind), ...)) - ROUND8_GUIDE.md 5.2; kind built / marker / finale')
    out += block('EXTRA_DESTINIES', [('SWARM', 'VICTORY_DYSON_SWARM', tuple((1, t, 'finale') for t in dyson))],
                 'destinies reported but not run by this module: the live Dyson Swarm (its carriers from the live XML)')
    out += block('MARKERS', markers,
                 '(marker Type, rule, gate station Type or None, how often) - PYTHON_SPEC_R8.md 2.1;\n'
                 'how often: turn = every turn, fifth = every fifth turn staggered by player, scan = the map scan')
    out += block('CAPSTONES_R7', cap_r7, '(round-7 thread batch, capstone National Wonder) - live Horizons_T?_ XML')
    out += block('CAPSTONES_R8', cap_r8, 'BUILDING_HZ_CAPSTONE_<THREAD> - ROUND8_GUIDE.md 1.3 (order of the guide)')
    out += block('DEPARTURE_HALLS', halls, 'Departure Halls: round 6 (live AX) + batch DV (staged)')
    out += block('TERRAFORMED_WONDERS', terra, 'the live "Terraformed <body>" World Wonders')
    out += block('MARS_TERRAINS', mars, 'every terrain of map category MARTIAN (Green Mars included)')
    out += ['', 'GREEN_MARS = "TERRAIN_GREEN_MARS"', 'TERRAFORM_MARS_BUILD = "BUILD_TERRAFORM_MARS"',
            'CULTURE_LEVEL = %s' % lit(lvl),
            'ASSEMBLY_SOURCE = "%s"' % ASSEMBLY_SOURCE, 'ASSEMBLY_BUILDING = "BUILDING_HZ_SOL_ASSEMBLY"',
            '# the Assembly\'s secretary vote ("First Speaker of Sol"), batch DC; None until DC is staged',
            'SECRETARY_VOTE = %s' % lit(sec)]
    out += block('CHARTER_VOTES', charter, 'the Charter resolutions of the Sol Assembly, batch DC (stub: none)')
    out += block('ERA_GATEWAYS', ERA_GATEWAYS, '(era Type, its gateway technology) in era order')
    out += ['', 'STELLAR_ERA = "C2C_ERA_GALACTIC"',
            '# the Great Filters (batch DF): offer trigger, its markers, the gateway the offer needs',
            'FILTER_OFFER_TRIGGER = "EVENTTRIGGER_HZ_DF_OFFER"',
            'FILTER_ACCEPTED = "BUILDING_HZ_FILTERS_ACCEPTED"',
            'FILTER_DECLINED = "BUILDING_HZ_FILTERS_DECLINED"',
            'FILTER_OFFER_ERA = "C2C_ERA_ATOMIC"']
    out += block('FILTERS', flt,
                 '(k, era Type, warning trigger, trial trigger, (warning events), ready event, price event, endure\n'
                 'event, (alternatives)) - HZ\\staging\\DF\\filters_DF.tsv; an alternative is ("tech", Type),\n'
                 '("building", Type, n) or ("prep", n)')
    out += block('R8_TECHS', techs, '(Type, thread, era, is a destiny Stellar technology) - the technologies Old Books 2\n'
                 'may enter; FA / FB (religion founders) are left out')
    out += block('TRACKED', track, 'granted buildings a player keeps: recorded, and given again to the current capital '
                 'when lost\n(markers, the Filters\' answers, the lessons, the Epilogues\' rewards; not the Departure Halls)')
    out += ['', '# the Swarm\'s Epilogue (batch DS): hzSwarmEpilogue lets it fire SWARM_EPILOGUE_TURNS x speed percent / 100',
            '# turns after the pulse first sees the player own the Coordinator',
            'SWARM_COORDINATOR = %s' % lit(dyson and dyson[0] or None),
            'SWARM_EPILOGUE_TRIGGER = %s' % lit(epi),
            'SWARM_EPILOGUE_TURNS = 5']
    out += block('R7_TECHS', r7, 'the technologies of round 7 (plan rows of round 7): read by the patched HzTapestry.py '
                 '(patch_hztapestry_DA.md)')
    out += ['', '# Preparedness (batch YP): the city property, and the value a city needs to count as prepared',
            'PREPAREDNESS_PROPERTY = "PROPERTY_HZ_PREPAREDNESS"',
            'PREPARED_LEVEL = %s' % lit(prep)]
    out += ['', '# the round-8 story batches paced by hzCrescendoStoryTurn (EVENTTRIGGER_HZ_<B>_E<nn>_<NAME>)',
            'STORY_BATCHES = ("ZD", "ZE", "ZF", "ZG")',
            'PULSE_TRIGGER = "EVENTTRIGGER_HZ_DA_PULSE"',
            'BOOKS_TRIGGER = "EVENTTRIGGER_HZ_DA_OLD_BOOKS_2"',
            'BOOKS_EVENTS = ("EVENT_HZ_DA_OLD_BOOKS_2_1", "EVENT_HZ_DA_OLD_BOOKS_2_2")',
            '']
    text = '\n'.join(out)
    with open(OUT, 'w', encoding='ascii', newline='\n') as f:
        f.write(text)
    say('wrote %s (%d lines)' % (os.path.relpath(OUT, HZ), text.count('\n') + 1))
    say('problems: %d' % len(PROBLEMS))
    with open(LOG, 'w', encoding='utf-8') as f:
        f.write('\n'.join(LINES) + '\n')
    sys.stdout.write('\n'.join(LINES) + '\n')
    return len(PROBLEMS)


if __name__ == '__main__':
    sys.exit(main() and 1 or 0)
