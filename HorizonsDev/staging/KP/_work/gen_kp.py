# -*- coding: utf-8 -*-
"""Generator of batch KP (round 12 "Worldwright", Act I): the tables of HzWorldwright.py and the batch's texts.

    python staging/KP/_work/gen_kp.py            write HzWorldwrightData.py + the text XML, print the report
    python staging/KP/_work/gen_kp.py --check    write nothing; exit 1 if a written file would change, 2 on a PROBLEM

Sources (a later batch table wins over the plan where it exists; every overlay is reported):
  content/r12/plan/works.tsv        the eight map works          + staging/KA/_work/works_for_KP.tsv   (r12-ka)
  content/r12/plan/markers.tsv      the 17 hidden markers         + staging/KB/_work/markers_for_KP.tsv (r12-kb)
  content/r12/plan/feeds.tsv        the 40 feed lines             + staging/KB/_work/feeds_for_KP.tsv   (r12-kb, optional)
  content/r12/plan/sol.tsv          the Sol stages (transcribed below as SOL_*, prose cannot be parsed)
                                                                  + staging/KS/_work/process_for_KP.tsv (r12-ks)
  staging/KE/stories_KE.tsv         the pacer rows of the 30 stories (trigger era rank thread tech), checked against
                                    staging/KE/Modules/Horizons/Horizons_KE_CIV4EventTriggerInfos.xml
  Assets/Modules/Horizons/Horizons_*_CIV4EventTriggerInfos.xml  (live, read only): the events of round 11's paced stories
                                    (PythonCanDo hzGrandeurStoryTurn) - the pacer of round 12 shares their slots
The expected columns of the batch tables are in notes_KP.md section 6. Nothing under Assets is written.
"""
import io
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
KP = os.path.dirname(HERE)
STAGING = os.path.dirname(KP)
HZ = os.path.dirname(STAGING)
MOD = os.path.dirname(HZ)
ASSETS = os.path.join(MOD, 'Assets')
PLAN = os.path.join(HZ, 'content', 'r12', 'plan')
OUT_DATA = os.path.join(KP, 'Python', 'Contrib', 'HzWorldwrightData.py')
OUT_TEXT = os.path.join(KP, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_KP_CIV4GameText.xml')

PROBLEMS = []
REPORT = []


def say(s):
    REPORT.append(s)


def problem(s):
    PROBLEMS.append(s)
    REPORT.append('PROBLEM: ' + s)


def tsv_rows(path):
    with io.open(path, encoding='utf-8') as f:
        lines = [l.rstrip('\r\n') for l in f if l.strip()]
    if not lines:
        return []
    head = [h.strip().lower() for h in lines[0].split('\t')]
    out = []
    for l in lines[1:]:
        cells = l.split('\t')
        out.append(dict((head[i], cells[i].strip() if i < len(cells) else '') for i in range(len(head))))
    return out


def blank_comments(text):
    return re.sub(r'<!--.*?-->', lambda m: ' ' * len(m.group(0)), text, flags=re.S)


# ---------------------------------------------------------------------------------------------------------- 1. works
# (build Type, counter, method, result terrain, canal improvement, auto-off for human automation) - from works.tsv.
# method: channel (iRiverChannel: the worker's plot gets one river side), flood (PlotTypeChange PLOT_OCEAN: the builder
# is moved off), reclaim (PLOT_LAND from shallow water: the boat is moved off), level (hills -> flat: the unit stays),
# canal (a real improvement: improvementBuilt), terrain (a live TerrainChange: no counter), sol (a Sol hand build).
WORKS_PLAN = (
    ('Dig Channel', 'BUILD_HZ_DIG_CHANNEL', 'CH', 'channel', '', ''),
    ('Flood Reservoir', 'BUILD_HZ_FLOOD_RESERVOIR', 'RS', 'flood', 'TERRAIN_LAKE_SHORE', ''),
    ('Cut Barge Canal', 'BUILD_HZ_BARGE_CANAL', 'CN', 'canal', '', 'IMPROVEMENT_HZ_BARGE_CANAL'),
    ('Cut Ship Canal', 'BUILD_HZ_SHIP_CANAL', 'CN', 'canal', '', 'IMPROVEMENT_HZ_SHIP_CANAL'),
    ('Empolder', 'BUILD_HZ_EMPOLDER', 'RC', 'reclaim', 'TERRAIN_MARSH', ''),
    ('Land Fill', 'BUILD_HZ_LAND_FILL', 'RC', 'reclaim', 'TERRAIN_PLAINS', ''),
    ('Cut and Fill', 'BUILD_HZ_CUT_AND_FILL', 'LV', 'level', '', ''),
    ('Green the Desert', 'BUILD_HZ_GREEN_THE_DESERT', '', 'terrain', 'TERRAIN_SCRUB', ''),
)
# the Sol hand builds (sol.tsv rows H1-H3): no counter, OFF for human automation too (my reading of "the new works")
HAND_PLAN = ('BUILD_HZ_THAW_GROUND', 'BUILD_HZ_SOW_LICHEN', 'BUILD_HZ_ROOF_A_VALE')
METHODS = ('channel', 'flood', 'reclaim', 'level', 'canal', 'terrain', 'sol')
COUNTERS = ('CH', 'CN', 'RC', 'RS', 'LV')


def nil(v):
    v = (v or '').strip()
    if v in ('-', 'NONE', 'none'):
        return ''
    return v


def method_of(r):
    """The method of a row of KA's works_for_KP.tsv (columns carrier_tag, plot_type, changes) or its 'method' column."""
    if r.get('method'):
        return r['method'].lower()
    tag = (r.get('carrier_tag') or '').strip()
    pt = (r.get('plot_type') or '').strip()
    ch = (r.get('changes') or '').lower()
    if tag == 'iRiverChannel':
        return 'channel'
    if tag == 'improvement':
        return 'canal'
    if tag == 'TerrainChange':
        return 'terrain'
    if tag == 'PlotTypeChange':
        if pt == 'PLOT_OCEAN':
            return 'flood'
        if pt == 'PLOT_LAND' and 'hills' in ch:
            return 'level'
        if pt == 'PLOT_LAND' and 'water' in ch:
            return 'reclaim'
    if tag:
        problem('works: %s - carrier %s / %s not understood' % (r.get('build'), tag, pt))
    return ''


def works():
    rows = tsv_rows(os.path.join(PLAN, 'works.tsv'))
    plan = dict((r['work'], r) for r in rows)
    out = []
    for name, build, kind, method, terrain, imp in WORKS_PLAN:
        r = plan.get(name)
        if r is None:
            problem('works: %s is not a row of plan/works.tsv' % name)
            continue
        if build not in r.get('types', ''):
            problem('works: %s - %s not in the types column (%s)' % (name, build, r.get('types', '')[:80]))
        fed = r.get('marker_fed', '')
        if kind and not fed.startswith(kind):
            problem('works: %s - counter %s but marker_fed says %s' % (name, kind, fed[:40]))
        if terrain and method != 'terrain' and terrain not in (r.get('carrier', '') + r.get('types', '')):
            say('works: %s - result terrain %s taken from decision 8 / the engine paper (not in the carrier text)'
                % (name, terrain))
        out.append([build, kind, method, terrain, imp, 1])
    for b in HAND_PLAN:
        out.append([b, '', 'sol', '', '', 1])
    over = os.path.join(STAGING, 'KA', '_work', 'works_for_KP.tsv')
    if os.path.isfile(over):
        n = 0
        for r in tsv_rows(over):
            b = r.get('build') or r.get('build_type') or r.get('type') or ''
            if not b.startswith('BUILD_'):
                continue
            row = None
            for x in out:
                if x[0] == b:
                    row = x
            if row is None:
                row = [b, '', 'terrain', '', '', 1]
                out.append(row)
            k = r.get('marker_counter') or r.get('kind') or r.get('counter')
            if k:
                k = k.upper()
                row[1] = nil(k)
            m = method_of(r)
            if m:
                if m != row[2]:
                    say('works: %s - method %s from the batch table (plan: %s)' % (b, m, row[2]))
                row[2] = m
            t = r.get('terrain') or r.get('result_terrain')
            if t:
                row[3] = nil(t)
            imp = r.get('improvement') or r.get('placeholder_improvement') or ''
            if row[2] == 'canal' and imp and imp not in ('-', 'NONE'):
                row[4] = imp
            if r.get('auto_off') not in (None, ''):
                row[5] = int(r['auto_off'])
            n += 1
        say('works: overlay %s - %d rows' % (os.path.relpath(over, HZ), n))
    else:
        say('works: no staging/KA/_work/works_for_KP.tsv yet - the plan (%d builds)' % len(out))
    for x in out:
        if x[2] not in METHODS:
            problem('works: %s has method %s (one of %s)' % (x[0], x[2], ', '.join(METHODS)))
        if x[1] and x[1] not in COUNTERS:
            problem('works: %s has counter %s' % (x[0], x[1]))
        if x[2] == 'canal' and not x[4]:
            problem('works: %s is a canal without its improvement Type' % x[0])
        if x[2] in ('flood', 'reclaim') and not x[3]:
            problem('works: %s (%s) needs its result terrain (the plot is found by it)' % (x[0], x[2]))
    return out


# ---------------------------------------------------------------------------------------------------------- 2. markers
def markers():
    out = []
    src = os.path.join(PLAN, 'markers.tsv')
    over = os.path.join(STAGING, 'KB', '_work', 'markers_for_KP.tsv')
    rows = tsv_rows(src)
    if os.path.isfile(over):
        rows = tsv_rows(over)
        say('markers: %s overrides the plan' % os.path.relpath(over, HZ))
    else:
        say('markers: no staging/KB/_work/markers_for_KP.tsv yet - plan/markers.tsv')
    for r in rows:
        code = r.get('code', '')
        t = r.get('type') or r.get('marker_type') or ''
        scope = r.get('scope', '').lower()
        try:
            thr = int(r.get('threshold', ''))
        except ValueError:
            problem('markers: %s has no threshold' % code)
            continue
        kind = (r.get('counter_code') or code.replace('EM_', '')[:2]).upper()
        if r.get('counter') and len(r['counter']) == 2:
            kind = r['counter'].upper()
        if kind not in COUNTERS:
            problem('markers: %s - counter %s unknown' % (code, kind))
            continue
        if scope not in ('city', 'empire'):
            problem('markers: %s - scope %s (city or empire)' % (code, scope))
            continue
        if not t.startswith('BUILDING_'):
            problem('markers: %s - type %s' % (code, t))
            continue
        out.append((code, t, scope, kind, thr))
    return out


def feeds_from_kb(path):
    """KB's markers_for_KP.tsv names, per marker, the feeds of its counter ('Type:n ...'). A feed in a city marker's row
    counts for the city and its empire ('ce'); one only in empire rows counts for the empire only ('e')."""
    city = {}
    emp = {}
    for r in tsv_rows(path):
        cell = r.get('feeds (live type:counts_as)') or r.get('feeds') or ''
        kind = (r.get('counter') or '').upper()
        scope = (r.get('scope') or '').lower()
        for tok in cell.split():
            if ':' not in tok:
                continue
            t, n = tok.split(':', 1)
            key = (t, kind)
            if scope == 'city':
                d = city
            else:
                d = emp
            if key in d and d[key] != int(n):
                problem('feeds: %s counts %s for %s in one row and %s in another' % (t, n, kind, d[key]))
            d[key] = int(n)
    out = []
    for (t, kind), n in sorted(city.items()):
        out.append((t, kind, n, 'ce'))
    for (t, kind), n in sorted(emp.items()):
        if (t, kind) not in city:
            out.append((t, kind, n, 'e'))
    return out


def feeds():
    out = []
    src = os.path.join(PLAN, 'feeds.tsv')
    over = os.path.join(STAGING, 'KB', '_work', 'feeds_for_KP.tsv')
    kbm = os.path.join(STAGING, 'KB', '_work', 'markers_for_KP.tsv')
    rows = tsv_rows(src)
    if os.path.isfile(over):
        rows = tsv_rows(over)
        say('feeds: %s overrides the plan' % os.path.relpath(over, HZ))
    elif os.path.isfile(kbm):
        out = feeds_from_kb(kbm)
        plan = []
        for r in rows:
            plan.append((r.get('live_building', ''), r.get('counter', '').upper(), int(r.get('counts_as', '0')),
                         ('empire counter only' in r.get('reason', '').lower() and 'e') or 'ce'))
        if sorted(plan) == sorted(out):
            say('feeds: from KB\'s markers_for_KP.tsv - %d lines, the same as plan/feeds.tsv' % len(out))
        else:
            say('feeds: from KB\'s markers_for_KP.tsv - %d lines; DIFFERENT from plan/feeds.tsv: only KB %s, only plan %s'
                % (len(out), sorted(set(out) - set(plan))[:5], sorted(set(plan) - set(out))[:5]))
        return out
    else:
        say('feeds: no KB table - plan/feeds.tsv')
    for r in rows:
        b = r.get('live_building') or r.get('building') or ''
        kind = r.get('counter', '').upper()
        try:
            n = int(r.get('counts_as', '') or r.get('n', ''))
        except ValueError:
            problem('feeds: %s has no count' % b)
            continue
        if kind not in COUNTERS:
            problem('feeds: %s counter %s' % (b, kind))
            continue
        scope = r.get('scope', '').lower()
        if not scope:
            scope = ('empire counter only' in r.get('reason', '').lower() and 'e') or 'ce'
        out.append((b, kind, n, scope))
    return out


# ---------------------------------------------------------------------------------------------------------- 3. Sol
# Transcribed from plan/sol.tsv (accepted by DECISIONS_R12 11.3); Types read in the live game by r12-ks
# (staging/KS/_work/live_find.txt) and the plan's own new Types. base = plots per turn at Snail in 1/6000 of a plot.
SOL_BODIES = (
    ('MARS', ('TERRAIN_MARTIAN_PERMAFROST', 'TERRAIN_MARTIAN_DESERT', 'TERRAIN_MARTIAN_DUNES',
              'TERRAIN_MARTIAN_BARREN', 'TERRAIN_MARTIAN_PLAINS', 'TERRAIN_MARTIAN_ROCKY'),
     ('TERRAIN_MARTIAN_ICE',), 'TERRAIN_GREEN_MARS', 'Mars'),
    ('MOON', ('TERRAIN_LUNAR_DOME', 'TERRAIN_LUNAR_MARE', 'TERRAIN_LUNAR_HIGHLAND', 'TERRAIN_LUNAR_REGOLITH',
              'TERRAIN_LUNAR_RILLE'), (), 'TERRAIN_GREEN_MOON', 'the Moon'),
    ('VENUS', ('TERRAIN_VENUS', 'TERRAIN_VENUS_LOWLANDS', 'TERRAIN_VENUS_HIGHLANDS'), (), '', 'Venus'),
)
GATE = ('project', 'PROJECT_HZ_LIFE_DETECTION_SURVEY')
SOL_STAGES = (
    dict(id='M1', body='MARS', kind='feature', target='FEATURE_HZ_THAW_FIELDS', source='', base=6000,
         needs=[('project', 'PROJECT_HZ_COMING_MARTIAN_SPRING')],
         bonus=[(50, [('building', 'BUILDING_HZ_MARTIAN_POLAR_MIRROR')]),
                (50, [('building', 'BUILDING_HZ_SUPER_GREENHOUSE_WORKS')]),
                (50, [('tech', 'TECH_HZ_SUPER_GREENHOUSE_GASES')]),
                (25, [('building', 'BUILDING_HZ_MARTIAN_MAGNETIC_SHIELD'), ('project', 'PROJECT_HZ_DG_L1_SHIELD')])],
         seeds=['BUILDING_MARTIAN_ALBEDO_REDUCTION', 'BUILDING_MARTIAN_CFC_GENERATOR',
                'BUILDING_MARTIAN_CO2_SUBLIMATION', 'BUILDING_MARTIAN_ORBITAL_MIRROR_ARRAY',
                'BUILDING_MARTIAN_AMMONIA_BOMBARDMENT'],
         keep=[], text='The thaw has begun on Mars.'),
    dict(id='M2', body='MARS', kind='feature', target='FEATURE_HZ_LICHEN_FIELDS', source='FEATURE_HZ_THAW_FIELDS',
         base=3000, needs=[('stage', 'M1'), ('project', 'PROJECT_HZ_ECOPOIESIS_TRIALS')],
         bonus=[(50, [('project', 'PROJECT_HZ_DG_ICE_CONVOYS'), ('building', 'BUILDING_HZ_SNOW_LINE_AQUEDUCT')]),
                (50, [('building', 'BUILDING_MARTIAN_ECOPOIESIS_REACTOR')]),
                (50, [('building', 'BUILDING_FB4_PERCHLORATE_REMEDIATION_WORKS'),
                      ('building', 'BUILDING_HZ_PERCHLORATE_BIOREMEDIATION_PLANT')])],
         seeds=['BUILDING_MARTIAN_ECOPOIESIS_REACTOR', 'BUILDING_MARTIAN_ALGAE_DESIGNER',
                'BUILDING_FB4_MARTIAN_MICROBIOME_VATS'],
         keep=[], text='Lichen spreads over the thawed ground of Mars.'),
    dict(id='M3', body='MARS', kind='terrain', target='TERRAIN_GREEN_MARS', source='FEATURE_HZ_LICHEN_FIELDS',
         base=2000, needs=[('stage', 'M2'), [('building', 'BUILDING_TERRAFORMED_MARS'),
                                              ('project', 'PROJECT_HZ_DG_FIRST_SOWING')]],
         bonus=[(50, [('building', 'BUILDING_HZ_HELLAS_LAKE_DISTRICT')]),
                (50, [('building', 'BUILDING_MARTIAN_BIOTIC_SEA')]),
                (50, [('building', 'BUILDING_MARTIAN_ECOSYSTEM')])],
         seeds=['BUILDING_MARTIAN_BIOTIC_SEA', 'BUILDING_MARTIAN_ECOSYSTEM'],
         keep=[], text='Mars is turning green.'),
    dict(id='L1', body='MOON', kind='feature', target='FEATURE_HZ_ROOFED_VALES', source='', base=6000,
         needs=[('project', 'PROJECT_HZ_LUNAR_WORLDHOUSE')],
         bonus=[(50, [('building', 'BUILDING_LUNAR_SOIL_GENERATOR')]),
                (50, [('building', 'BUILDING_LUNAR_GREENHOUSE_COMPLEX')]),
                (25, [('building', 'BUILDING_HZ_MINI_MAGNETOSPHERE_CANOPY')])],
         seeds=['BUILDING_LUNAR_SOIL_GENERATOR', 'BUILDING_LUNAR_GREENHOUSE_COMPLEX'],
         keep=[], text='Roofed vales are spreading over the Moon.'),
    dict(id='L2', body='MOON', kind='feature', target='FEATURE_HZ_LUNAR_HEATH', source='FEATURE_HZ_ROOFED_VALES',
         base=3000, needs=[('stage', 'L1'), ('project', 'PROJECT_HZ_SKY_FOR_THE_MOON')],
         bonus=[(50, [('project', 'PROJECT_HZ_DG_ICE_CONVOYS')]),
                (50, [('building', 'BUILDING_LUNAR_COMETARY_BOMBARDMENT')])],
         seeds=['BUILDING_LUNAR_COMETARY_BOMBARDMENT'],
         keep=[], text='Heath grows under the new sky of the Moon.'),
    dict(id='L3', body='MOON', kind='terrain', target='TERRAIN_GREEN_MOON', source='FEATURE_HZ_LUNAR_HEATH',
         base=2000, needs=[('stage', 'L2'), [('building', 'BUILDING_TERRAFORMED_LUNA'),
                                              ('project', 'PROJECT_HZ_DG_FIRST_SOWING')]],
         bonus=[(50, [('building', 'BUILDING_SELENE_TERRAFORMING_DIRECTORATE')])],
         seeds=[],
         keep=['TERRAIN_LUNAR_RILLE', 'TERRAIN_LUNAR_MARE'], text='The Moon is turning green.'),
    dict(id='V1', body='VENUS', kind='feature', target='FEATURE_HZ_COOLING_CRUST', source='', base=6000,
         needs=[('building', 'BUILDING_HZ_VENUS_SUNSHADE')],
         bonus=[(50, [('building', 'BUILDING_HZ_VENUS_SHADE_DIRECTORATE')]),
                (25, [('building', 'BUILDING_VENUS_BIOTIC_ATMOSPHERE')])],
         seeds=['BUILDING_VENUS_BIOTIC_ATMOSPHERE'],
         keep=[], text='The crust of Venus is cooling in the shade.'),
    dict(id='V2', body='VENUS', kind='feature', target='FEATURE_HZ_CARBON_SNOWFIELDS', source='FEATURE_HZ_COOLING_CRUST',
         base=3000, needs=[('stage', 'V1'), ('project', 'PROJECT_HZ_GREAT_FREEZE_OUT')],
         bonus=[(50, [('building', 'BUILDING_VENUS_CO2_REMOVAL')]),
                (50, [('building', 'BUILDING_VENUS_CALCIUM_CARBONATE_STRUCTURES')])],
         seeds=['BUILDING_VENUS_CO2_REMOVAL', 'BUILDING_VENUS_CALCIUM_CARBONATE_STRUCTURES'],
         keep=[], text='Carbon dioxide snow is falling on Venus.'),
    dict(id='V3', body='VENUS', kind='feature', target='FEATURE_HZ_TEMPERATE_BASINS',
         source='FEATURE_HZ_CARBON_SNOWFIELDS', base=2000,
         needs=[('stage', 'V2'), ('building', 'BUILDING_TERRAFORMED_VENUS')],
         bonus=[(50, [('building', 'BUILDING_ARTIFICIAL_VENUS_ROTATION')]),
                (50, [('building', 'BUILDING_VENUS_HYDROGEN_BOMBARDMENT')]),
                (50, [('building', 'BUILDING_VENUS_OXYGEN_GENERATOR')])],
         seeds=['BUILDING_VENUS_HYDROGEN_BOMBARDMENT', 'BUILDING_VENUS_OXYGEN_GENERATOR'],
         keep=[], text='Temperate basins are opening on Venus.'),
)


SOL_TEXT = dict((x['id'], x['text']) for x in SOL_STAGES)
SOL_GLOBAL_PLAN = {'cap': 250, 'features': 50, 'terrains': 20, 'keep': 3000}
BODY_NAMES = {'MARS': 'Mars', 'MOON': 'the Moon', 'VENUS': 'Venus'}


def _plan_sol():
    """The plan's stages in the shape of KS's table (fixed base rates, no TARGET_TURNS)."""
    bodies = []
    for b, st, skip, green, name in SOL_BODIES:
        allT = list(st) + list(skip) + ((green and [green]) or [])
        bodies.append((b, list(st), allT, green, name))
    stages = []
    for x in SOL_STAGES:
        needs = [GATE] + list(x['needs'])
        flags = []
        if x['kind'] == 'terrain':
            flags = ['bonus', 'improvement']
        if x['keep']:
            flags.append('rillemare')
        st = [b for b in SOL_BODIES if b[0] == x['body']][0][1]
        stages.append(dict(id=x['id'], body=x['body'], kind=x['kind'], to=x['target'], from_feature=x['source'],
                           from_terrains=list(st), needs=needs, target_turns=0, min_milli=x['base'] // 6,
                           base_milli=x['base'] // 6, seeds=list(x['seeds']), flags=flags,
                           bonus=[(p_, [(k, t) for k, t in c]) for p_, c in x['bonus']], text=x['text']))
    return bodies, stages, dict(SOL_GLOBAL_PLAN)


ATOM = re.compile(r'^(project|WW|stage|tech)\s+([A-Z0-9_]+)\s+(built|active|known)$')


def _trigger(sid, text):
    """KS TRIGGER cell -> needs: [atom or [atom, atom]] (AND of ORs). Atoms ('project' | 'ww' | 'stage', Type / id)."""
    t = re.sub(r'\([^)]*\)', '', text).strip()
    out = []
    for part in [x.strip() for x in t.split(' AND ')]:
        alts = []
        for a in [y.strip() for y in part.split(' OR ')]:
            m = ATOM.match(a)
            if not m:
                problem('process: %s TRIGGER part "%s" not understood' % (sid, a))
                continue
            k = m.group(1).lower()
            alts.append((k, m.group(2)))
        if len(alts) == 1:
            out.append(alts[0])
        elif alts:
            out.append(alts)
    return out


def _accel(sid, label_and_types):
    """KS accel value 'WW built: X OR Y' / 'any building: X' / 'tech known: X' -> [atoms] (ANY of)."""
    if ':' not in label_and_types:
        problem('process: %s accelerator "%s" has no label' % (sid, label_and_types))
        return []
    label, types = label_and_types.split(':', 1)
    label = label.lower()
    out = []
    for t in [x.strip() for x in types.split(' OR ')]:
        if t.startswith('PROJECT_'):
            out.append(('project', t))
        elif t.startswith('TECH_'):
            out.append(('tech', t))
        elif t.startswith('BUILDING_'):
            if 'any building' in label:
                out.append(('building', t))
            else:
                out.append(('ww', t))
        else:
            problem('process: %s accelerator Type %s' % (sid, t))
    return out


def sol():
    over = os.path.join(STAGING, 'KS', '_work', 'process_for_KP.tsv')
    if not os.path.isfile(over):
        say('process: no staging/KS/_work/process_for_KP.tsv yet - the plan transcribed in gen_kp.py (9 stages)')
        return _plan_sol()
    rows = tsv_rows(over)
    G = dict(SOL_GLOBAL_PLAN)
    bodyRows = {}
    stageRows = {}
    order = []
    accel = {}
    for r in rows:
        kind = r.get('kind', '')
        body = r.get('body', '').upper()
        sid = r.get('stage', '').upper()
        key = r.get('key', '')
        val = r.get('value', '')
        if kind == 'global':
            if key == 'CAP':
                G['cap'] = int(val)
            elif key == 'BUDGET':
                m = re.search(r'at most (\d+) feature changes and (\d+) terrain changes', val)
                if m:
                    G['features'] = int(m.group(1))
                    G['terrains'] = int(m.group(2))
                else:
                    problem('process: BUDGET row not understood: %s' % val[:80])
            elif key == 'ACC_LIMIT':
                m = re.search(r'min\(acc, (\d+) \+ 2 x rate\)', val)
                if m:
                    G['keep'] = int(m.group(1))
                else:
                    problem('process: ACC_LIMIT row not understood: %s' % val[:80])
        elif kind == 'body':
            bodyRows.setdefault(body, {})[key] = val
        elif kind == 'stage':
            if sid not in stageRows:
                stageRows[sid] = {'body': body}
                order.append(sid)
            stageRows[sid][key] = val
        elif kind == 'accel':
            try:
                pct = int(key.replace('+', ''))
            except ValueError:
                problem('process: accelerator %s %s has no percent' % (sid, key))
                continue
            atoms = _accel(sid, val)
            if atoms:
                accel.setdefault(sid, []).append((pct, atoms))
    bodies = []
    for b in ('MARS', 'MOON', 'VENUS'):
        br = bodyRows.get(b)
        if br is None:
            problem('process: no body rows for %s' % b)
            continue
        green = nil(br.get('GREEN_TERRAIN', ''))
        bodies.append((b, br.get('STAGE1_TERRAINS', '').split(), br.get('ALL_TERRAINS', '').split(), green,
                       BODY_NAMES[b]))
    stages = []
    for sid in order:
        r = stageRows[sid]
        to = r.get('TO', '')
        st = dict(id=sid, body=r['body'], to=to, from_feature=nil(r.get('FROM_FEATURE', '')),
                  from_terrains=r.get('FROM_TERRAINS', '').split(), needs=_trigger(sid, r.get('TRIGGER', '')),
                  target_turns=int(r.get('TARGET_TURNS', '0') or 0), min_milli=int(r.get('MIN_MILLI', '0') or 0),
                  base_milli=int(r.get('BASE_MILLI', '0') or 0), seeds=r.get('SEEDS', '').split(),
                  bonus=accel.get(sid, []), text=SOL_TEXT.get(sid, sid))
        st['kind'] = (to.startswith('TERRAIN_') and 'terrain') or 'feature'
        flags = []
        ex = r.get('EXTRA', '')
        for tok, f in (('SKIP_BONUS', 'bonus'), ('SKIP_IMPROVEMENT', 'improvement'), ('SKIP_RILLE_MARE', 'rillemare')):
            if tok in ex:
                flags.append(f)
        st['flags'] = flags
        if not to or not st['from_terrains'] or not st['needs']:
            problem('process: stage %s lacks TO / FROM_TERRAINS / TRIGGER' % sid)
        if st['target_turns'] <= 0 and st['base_milli'] <= 0:
            problem('process: stage %s has neither TARGET_TURNS nor BASE_MILLI' % sid)
        stages.append(st)
    say('process: %s - %d bodies, %d stages, %d accelerators; budget %d features / %d terrains, cap %d, keep %d'
        % (os.path.relpath(over, HZ), len(bodies), len(stages), sum(len(v) for v in accel.values()), G['features'],
           G['terrains'], G['cap'], G['keep']))
    return bodies, stages, G


# ---------------------------------------------------------------------------------------------------------- 4. stories
STORY_HOOK = 'hzWorldwrightStoryTurn'
R11_HOOK = 'hzGrandeurStoryTurn'


def xml_triggers(path):
    """[(trigger Type, PythonCanDo, [event Types])] of an EventTriggerInfos file (comments blanked)."""
    with io.open(path, encoding='utf-8', errors='replace') as f:
        text = blank_comments(f.read())
    out = []
    for m in re.finditer(r'<EventTriggerInfo>(.*?)</EventTriggerInfo>', text, re.S):
        body = m.group(1)
        t = re.search(r'<Type>\s*([A-Z0-9_]+)\s*</Type>', body)
        if not t:
            continue
        cd = re.search(r'<PythonCanDo>\s*([A-Za-z0-9_]*)\s*</PythonCanDo>', body)
        ev = re.findall(r'<Event>\s*([A-Z0-9_]+)\s*</Event>', body)
        out.append((t.group(1), cd and cd.group(1) or '', ev))
    return out


def stories():
    table = []
    p = os.path.join(STAGING, 'KE', 'stories_KE.tsv')
    tf = os.path.join(STAGING, 'KE', 'Modules', 'Horizons', 'Horizons_KE_CIV4EventTriggerInfos.xml')
    hooked = {}
    if os.path.isfile(tf):
        for t, cd, ev in xml_triggers(tf):
            if cd == STORY_HOOK:
                hooked[t] = ev
    else:
        say('stories: KE has no staged trigger file yet - rows not checked against XML')
    if not os.path.isfile(p):
        say('stories: no staging/KE/stories_KE.tsv yet - the pacer table is empty')
        for t in sorted(hooked):
            problem('stories: %s calls %s but KE has no stories_KE.tsv - it would never fire' % (t, STORY_HOOK))
        return table
    listed = set()
    seen = {}
    for r in tsv_rows(p):
        t = r.get('trigger', '')
        if not t:
            continue
        listed.add(t)
        try:
            era = int(re.sub(r'\D', '', r.get('era', '')) or '0')
            rank = int(r.get('rank', ''))
        except ValueError:
            problem('stories: %s has no era / rank' % t)
            continue
        if rank < 0 or rank > 5:
            problem('stories: %s has rank %d (0-5)' % (t, rank))
            continue
        if (era, rank) in seen:
            problem('stories: %s and %s share era %d rank %d' % (seen[(era, rank)], t, era, rank))
            continue
        seen[(era, rank)] = t
        if hooked and t not in hooked:
            problem('stories: %s is in stories_KE.tsv but its staged trigger does not call %s' % (t, STORY_HOOK))
            continue
        table.append((t, era, rank))
    for t in sorted(hooked):
        if t not in listed:
            problem('stories: %s calls %s but has no row in stories_KE.tsv - it would never fire' % (t, STORY_HOOK))
    say('stories: %d KE rows' % len(table))
    return table


def share_events():
    """The events of round 11's paced stories (live XML)."""
    d = os.path.join(ASSETS, 'Modules', 'Horizons')
    out = []
    n = 0
    for fn in sorted(os.listdir(d)):
        if not fn.endswith('_CIV4EventTriggerInfos.xml'):
            continue
        for t, cd, ev in xml_triggers(os.path.join(d, fn)):
            if cd == R11_HOOK:
                n += 1
                for e in ev:
                    if e not in out:
                        out.append(e)
    say('stories: %d live round-11 story triggers with %d events share the pacer\'s slots' % (n, len(out)))
    if n == 0:
        problem('stories: no live trigger calls %s - is round 11 installed?' % R11_HOOK)
    return out


# ---------------------------------------------------------------------------------------------------------- 5. output
def py(v):
    return repr(v)


def canals(W):
    """DECISIONS_R12 21: per canal improvement (base Type, base_NS, base_EW) - the suffix convention; KA's table is
    checked for the six Types when it lists them."""
    out = []
    for x in W:
        if x[2] == 'canal' and x[4] and x[4] not in [c[0] for c in out]:
            out.append((x[4], x[4] + '_NS', x[4] + '_EW'))
    over = os.path.join(STAGING, 'KA', '_work', 'works_for_KP.tsv')
    text = ''
    if os.path.isfile(over):
        with io.open(over, encoding='utf-8') as f:
            text = f.read()
    listed = sorted(set(re.findall(r'IMPROVEMENT_HZ_[A-Z_]*CANAL_(?:NS|EW)\b', text)))
    want = sorted([c[1] for c in out] + [c[2] for c in out])
    if not listed:
        say('canals: KA\'s table lists no variant Type yet - by the convention %s' % ', '.join(want))
    elif listed == want:
        say('canals: KA\'s table lists the %d variant Types of the convention' % len(listed))
    else:
        problem('canals: KA lists %s, the convention gives %s' % (listed, want))
    return out


# The plain look of a stage feature: 12 x 12 plots, side by side over the map, one digit each. An uneven mixture found by look_tile.py (what was asked of
# it stands there); until 2026-12-24 it was the plot index modulo 3, and the lakes of the basins stood in rows like wallpaper.
LOOK_TILE = ('215353243453032124101201545030253543123254342020540101501543132423242312'
             '051515131404130434050352042525342143151014013505202532542143434104105020')


# the covers that carry a road, body by body (the models: art3d/scenes_v2/hz_ft_venus_roads.py, hz_ft_soft_roads.py)
ROAD_COVERS = (('MARS', ('FEATURE_HZ_THAW_FIELDS', 'FEATURE_HZ_LICHEN_FIELDS')),
               ('MOON', ('FEATURE_HZ_ROOFED_VALES', 'FEATURE_HZ_LUNAR_HEATH')),
               ('VENUS', ('FEATURE_HZ_COOLING_CRUST', 'FEATURE_HZ_CARBON_SNOWFIELDS', 'FEATURE_HZ_TEMPERATE_BASINS')))


def cover_roads():
    """(arms by neighbour pattern, {kind: {arms: (first variety, looks)}}, number of varieties with these, {cover: [more plain looks]}) of the
    covers that carry a road"""
    path = os.path.join(STAGING, 'KS', '_work', 'venus_roads.tsv')
    arms, look, n, more = [None] * 256, {'path': {}, 'maglev': {}}, 0, {}
    with io.open(path, encoding='ascii') as f:
        for r in [x.rstrip('\n').split('\t') for x in f if x[0] in 'VPA']:
            if r[0] == 'A':
                arms[int(r[1])] = int(r[2])
                continue
            if r[0] == 'P':
                more.setdefault('FEATURE_HZ_' + r[1][6:].upper(), []).append(int(r[2]))
                continue
            assert int(r[1]) == n
            n += 1
            if r[3] == 'plain':
                continue
            v = look[r[3]].setdefault(int(r[4]), [int(r[1]), 0])
            assert int(r[5]) == v[1] and v[0] + v[1] == int(r[1])
            v[1] += 1
    assert None not in arms and set(arms) == set(look['path']) and set(arms) <= set(look['maglev'])
    for t, v in more.items():
        assert v == list(range(n, n + 3)), (t, v)                  # LOOK_TILE has six digits: three looks more, no other number
        assert t in [c for _, cs in ROAD_COVERS for c in cs], t
    say('roads on the covers of Mars, the Moon and Venus: %d varieties, %d shapes of path, %d of maglev; three more plain looks: %s' %
        (n, len(look['path']), len(look['maglev']), sorted(more)))
    return arms, look, n, more


def write_data(W, M, F, SB, S, SG, ST, SE, CA):
    L = []
    a = L.append
    a('## HzWorldwrightData.py - GENERATED by HorizonsDev/staging/KP/_work/gen_kp.py - do not edit by hand.')
    a('## The tables of HzWorldwright.py (round 12 "Worldwright", Act I, batch KP). Plain Python 2.4.')
    a('')
    a('# (build Type, counter or "", method, result terrain or "", canal improvement or "", OFF for human automation 1/0)')
    a('# methods: channel / flood / reclaim / level / canal / terrain / sol (see HzWorldwright.py "the works")')
    a('WORKS = (')
    for x in W:
        a('\t(%s, %s, %s, %s, %s, %d),' % (py(x[0]), py(x[1]), py(x[2]), py(x[3]), py(x[4]), x[5]))
    a(')')
    a('')
    a('# DECISIONS_R12 21: (base canal improvement = the cross, its north-south variant, its east-west variant)')
    a('CANALS = (')
    for x in CA:
        a('\t(%s, %s, %s),' % (py(x[0]), py(x[1]), py(x[2])))
    a(')')
    a('')
    a('# (code, marker building Type, "city" / "empire", counter, threshold) - granted while counter >= threshold')
    a('MARKERS = (')
    for x in M:
        a('\t(%s, %s, %s, %s, %d),' % (py(x[0]), py(x[1]), py(x[2]), py(x[3]), x[4]))
    a(')')
    a('')
    a('# (live building Type, counter, counts as, "ce" = the city and its owner\'s empire / "e" = the empire only)')
    a('FEEDS = (')
    for x in F:
        a('\t(%s, %s, %d, %s),' % (py(x[0]), py(x[1]), x[2], py(x[3])))
    a(')')
    a('')
    a('# Sol (staging/KS/_work/process_for_KP.tsv, else the plan): (body, stage-1 terrains, all terrains of the body,')
    a('# green terrain or "", name) in the order of work (Mars, the Moon, Venus)')
    a('BODIES = (')
    for x in SB:
        a('\t(%s, %s, %s, %s, %s),' % (py(x[0]), py(tuple(x[1])), py(tuple(x[2])), py(x[3]), py(x[4])))
    a(')')
    a('')
    a('# cap = multiplier cap (percent); features / terrains = changes per game turn over all bodies; keep = the')
    a('# accumulator limit after the conversions is keep + 2 x rate (thousandths of a plot)')
    a('SOL = %s' % py(SG))
    a('')
    a('# stages in table order. needs: ALL of the list; an entry that is a list = ANY of it. Atoms: ("project", T) =')
    a('# CyGame.getProjectCreatedCount > 0; ("ww", T) = CyGame.getBuildingCreatedCount > 0; ("building", T) = some alive')
    a('# team has it (CyTeam.getBuildingCount); ("tech", T) = an alive team knows it; ("stage", id) = started.')
    a('# Rate (thousandths of a plot per turn at Snail) = max(min_milli, 1000 x N // target_turns), N counted once when')
    a('# the stage first acts; target_turns 0 = base_milli fixed. flags: bonus / improvement / rillemare = the skip rules.')
    a('STAGES = (')
    for x in S:
        a('\t{"id": %s, "body": %s, "kind": %s, "to": %s, "from_feature": %s,' % (py(x['id']), py(x['body']),
          py(x['kind']), py(x['to']), py(x['from_feature'])))
        a('\t\t"from_terrains": %s,' % py(tuple(x['from_terrains'])))
        a('\t\t"needs": %s,' % py([(isinstance(n, list) and [tuple(y) for y in n]) or tuple(n) for n in x['needs']]))
        a('\t\t"target_turns": %d, "min_milli": %d, "base_milli": %d, "flags": %s,' % (x['target_turns'],
          x['min_milli'], x['base_milli'], py(tuple(x['flags']))))
        a('\t\t"bonus": %s,' % py([(p_, [tuple(y) for y in c]) for p_, c in x['bonus']]))
        a('\t\t"seeds": %s,' % py(tuple(x['seeds'])))
        a('\t\t"key": %s, "text": %s},' % (py('TXT_KEY_HZ_KP_STAGE_' + x['id']), py(x['text'])))
    a(')')
    a('')
    a('# the round-12 stories (batch KE): trigger Type -> (era, rank 0-5)')
    a('STORIES = {')
    for t, era, rank in ST:
        a('\t%s: (%d, %d),' % (py(t), era, rank))
    a('}')
    a('')
    a('# the events of round 11\'s paced stories (live XML, PythonCanDo hzGrandeurStoryTurn): a round-12 story waits')
    a('# while one of them happened for the player in the last HzWorldwright.SHARE_LOOKBACK turns')
    a('SHARE_EVENTS = (')
    for e in SE:
        a('\t%s,' % py(e))
    a(')')
    a('')
    arms, look, n, more = cover_roads()
    assert len(LOOK_TILE) == 144 and sorted(LOOK_TILE) == sorted('012345' * 24)
    a('# The plain look of a stage feature (HzWorldwright._plainLook): the digit of the plot in LOOK_TILE, 12 x 12 plots laid')
    a('# side by side over the map - an uneven mixture, so that no picture stands in rows (look_tile.py). Features not in')
    a('# PLAIN_LOOKS have the looks 0, 1, 2: digit modulo 3.')
    a('LOOK_TILE = (')
    for i in range(0, 144, 72):
        a('\t%s' % py(LOOK_TILE[i:i + 72]))
    a(')')
    a('PLAIN_LOOKS = {')
    for t in sorted(more):
        v = more[t]
        a('\t%s: %s,' % (py(t), py((0, v[0], 1, v[1], 2, v[2]))))
    a('}')
    a('')
    a('# The ground covers hide the road of their tile (the game draws terrain, roads, then features), so the road is part of the')
    a('# cover: varieties 3 and up of these features (art3d/scenes_v2/hz_ft_venus_roads.py, hz_ft_soft_roads.py) show it.')
    a('# (body, its covers)')
    a('ROAD_COVERS = (')
    for b, cs in ROAD_COVERS:
        a('\t(%s, %s),' % (py(b), py(cs)))
    a(')')
    a('ROAD_COVER_VARIETIES = %d' % n)
    a('ROAD_KINDS = (')
    for t, k in (('ROUTE_LUNAR_PATH', 'path'), ('ROUTE_PLANETARY_MAGLEV', 'maglev'), ('ROUTE_HZ_HOP_NETWORK', 'maglev')):
        a('\t(%s, %s),' % (py(t), py(k)))
    a(')')
    a('# neighbours with a road (bit i = i x 45 degrees clockwise from north) -> arms of the piece of road that the game')
    a('# draws (CIV4RouteModelInfos.xml: one answer for each of the 256 patterns)')
    a('ROAD_ARMS = (')
    for i in range(0, 256, 16):
        a('\t' + ' '.join('%d,' % x for x in arms[i:i + 16]))
    a(')')
    a('# kind -> {arms: (first variety, number of looks)}')
    a('ROAD_LOOKS = {')
    for k in ('path', 'maglev'):
        a('\t%s: {' % py(k))
        e = ['%d: (%d, %d),' % (m, v[0], v[1]) for m, v in sorted(look[k].items())]
        for i in range(0, len(e), 8):
            a('\t\t' + ' '.join(e[i:i + 8]))
        a('\t},')
    a('}')
    a('')
    return '\n'.join(L)


def write_text(S):
    L = ["<?xml version='1.0' encoding='UTF-8'?>",
         '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
         'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for s in S:
        L.append('\t<TEXT>')
        L.append('\t\t<Tag>TXT_KEY_HZ_KP_STAGE_%s</Tag>' % s['id'])
        L.append('\t\t<English>%s</English>' % s['text'])
        L.append('\t</TEXT>')
    L.append('</Civ4GameText>')
    L.append('')
    return '\n'.join(L)


# ---------------------------------------------------------------------------------------------------------- 6. check
def live_types():
    p = os.path.join(HZ, 'content', 'r11', 'names_existing_r11.tsv')
    out = set()
    for r in tsv_rows(p):
        if r.get('type'):
            out.add(r['type'])
    return out


def planned_types():
    out = set()
    for fn in os.listdir(PLAN):
        if fn.endswith('.tsv'):
            with io.open(os.path.join(PLAN, fn), encoding='utf-8') as f:
                out.update(re.findall(r'\b(?:BUILDING|BUILD|TECH|PROJECT|FEATURE|IMPROVEMENT|TERRAIN|UNIT)_[A-Z0-9_]+',
                                      f.read()))
    return out


def staged_types():
    out = set()
    for b in os.listdir(STAGING):
        if not b.startswith('K') or b == 'KP':
            continue
        for root, dirs, files in os.walk(os.path.join(STAGING, b)):
            for fn in files:
                if fn.endswith('.xml') and 'GameText' not in fn:
                    with io.open(os.path.join(root, fn), encoding='utf-8', errors='replace') as f:
                        out.update(re.findall(r'<Type>\s*([A-Z0-9_]+)\s*</Type>', blank_comments(f.read())))
    return out


def live_text_keys(prefix):
    hits = []
    for base in (os.path.join(ASSETS, 'XML', 'GameText'), os.path.join(ASSETS, 'Modules')):
        for root, dirs, files in os.walk(base):
            for fn in files:
                if fn.lower().endswith('.xml') and 'gametext' in fn.lower():
                    with io.open(os.path.join(root, fn), encoding='utf-8', errors='replace') as f:
                        if prefix in f.read():
                            hits.append(os.path.join(root, fn))
    return hits


def check_types(W, M, F, SB, S, ST):
    live = live_types()
    plan = planned_types()
    staged = staged_types()
    names = []
    for x in W:
        names += [x[0], x[3], x[4]]
    for x in M:
        names.append(x[1])
    for x in F:
        names.append(x[0])
    for b in SB:
        names += list(b[1]) + list(b[2]) + [b[3]]
    for s in S:
        names += [s['to'], s['from_feature']] + list(s['seeds']) + list(s['from_terrains'])
        for n in s['needs']:
            for k, t in (isinstance(n, list) and n) or [n]:
                if k != 'stage':
                    names.append(t)
        for p_, c in s['bonus']:
            for k, t in c:
                names.append(t)
    pending = []
    nLive = nPlan = nStaged = 0
    for t in sorted(set(n for n in names if n)):
        if t in live:
            nLive += 1
        elif t in staged:
            nStaged += 1
        elif t in plan:
            nPlan += 1
            pending.append(t)
        else:
            problem('check: %s is neither live, nor in the plan, nor staged by a K batch' % t)
    say('check: %d Types live, %d staged by K batches, %d only in the plan (not staged yet: %s)'
        % (nLive, nStaged, nPlan, ', '.join(pending) or '-'))
    hits = [p for p in live_text_keys('TXT_KEY_HZ_KP_') if os.path.basename(p) != os.path.basename(OUT_TEXT)]     # its own file, installed
    if hits:
        problem('check: text keys TXT_KEY_HZ_KP_ already in the live game: %s' % hits[:3])
    else:
        say('check: no live text key starts with TXT_KEY_HZ_KP_ (the batch\'s %d keys are unique)' % len(S))


def main(argv):
    bCheck = '--check' in argv
    W = works()
    M = markers()
    F = feeds()
    SB, S, SG = sol()
    ST = stories()
    SE = share_events()
    CA = canals(W)
    data = write_data(W, M, F, SB, S, SG, ST, SE, CA)
    text = write_text(S)
    for name, s in (('data', data), ('text', text)):
        try:
            s.encode('ascii')
        except UnicodeEncodeError:
            problem('%s is not ASCII' % name)
    check_types(W, M, F, SB, S, ST)
    say('tables: %d works, %d markers, %d feeds, %d stages, %d stories, %d shared events'
        % (len(W), len(M), len(F), len(S), len(ST), len(SE)))
    rc = 0
    if PROBLEMS:
        rc = 2
        say('REFUSED: %d PROBLEM(S) above - nothing written' % len(PROBLEMS))
    else:
        for path, s in ((OUT_DATA, data), (OUT_TEXT, text)):
            old = None
            if os.path.isfile(path):
                with io.open(path, encoding='ascii', newline='') as f:
                    old = f.read()
            if old == s:
                say('unchanged %s' % os.path.relpath(path, HZ))
                continue
            if bCheck:
                say('WOULD CHANGE %s' % os.path.relpath(path, HZ))
                rc = 1
                continue
            d = os.path.dirname(path)
            if not os.path.isdir(d):
                os.makedirs(d)
            with io.open(path, 'w', encoding='ascii', newline='') as f:
                f.write(s)
            say('wrote %s' % os.path.relpath(path, HZ))
    print('\n'.join(REPORT))
    return rc


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
