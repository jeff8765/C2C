# -*- coding: utf-8 -*-
"""Offline half of the round-7 "Tapestry" bench tests (Python 3; the game is not needed and nothing is changed).

    python tapestry_offline.py snap                         with the test stage INSTALLED: freeze what was installed and
                                                            the weave's plan files into bench\\out\\r7_stage1\\ref
    python tapestry_offline.py t1 <run> [--baseline]        the engine's technologies (tech_dump.tsv of tapestry_check.py)
                                                            against the plan files and against the installed XML;
                                                            --baseline: against the live core file alone (no stage)
    python tapestry_offline.py logs <run> [<baseline run>]  xml.log, Xml_MissingTypes.log, PythonErr.log of a run
    python tapestry_offline.py reach <run>                  reach.tsv against the plan's "required_by" column
    python tapestry_offline.py civics <run>                 civic_dump.tsv / civics_g3.tsv against plan and staged XML
    python tapestry_offline.py savecmp <base run> <run>     state_load.tsv of the baseline and of the staged save run
    python tapestry_offline.py roundtrip <write run> <load run>   state_at_save.tsv against state_at_load.tsv
    python tapestry_offline.py rehome <run>                 rehome_engine.tsv (tapestry_buildings.py, RH2) against the mod's XML
    python tapestry_offline.py g3 <run> [<baseline run>]    copies of the new map resources on a new map (map report in
                                                            PythonDbg.log) against the simulation; live resources against a baseline

Every verdict is one line "R7 OK <test> ..." / "R7 FAIL <test> ..."; details go to <run>\\offline_<command>.txt.
"""
import hashlib, io, json, os, re, shutil, sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
BENCH = os.path.dirname(HERE)
HZ = os.path.dirname(BENCH)
MOD = os.path.dirname(HZ)
OUT = os.path.join(BENCH, 'out')
REF = os.path.join(OUT, 'r7_stage1', 'ref')
CORE = os.path.join(MOD, 'Assets', 'XML', 'Technologies', 'CIV4TechInfos.xml')
MDIR = os.path.join(MOD, 'Assets', 'Modules', 'Horizons')
R7 = os.path.join(HZ, 'content', 'r7')
N = {'ok': 0, 'fail': 0}
DETAIL = []


def ok(test, msg):
    N['ok'] += 1
    print('R7 OK %s %s' % (test, msg))


def bad(test, msg):
    N['fail'] += 1
    print('R7 FAIL %s %s' % (test, msg))


def check(test, cond, msg):
    (ok if cond else bad)(test, msg)
    return cond


def note(test, msg):
    print('R7 %s %s' % (test, msg))


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def tsv(p):
    rows = io.open(p, encoding='utf-8', errors='replace').read().split('\n')
    head = rows[0].rstrip('\r').split('\t')
    return [dict(zip(head, r.rstrip('\r').split('\t'))) for r in rows[1:] if r.strip()]


def ln(el):
    return el.tag.rsplit('}', 1)[-1]


def kids(el, name):
    return [c for c in el if ln(c) == name]


def val(el, name, default=''):
    c = kids(el, name)
    return (c[0].text or '').strip() if c else default


def techs_xml(path):
    """[{type, x, y, era, cost, disable, or, and}] of a tech file in file order (comments are ignored by the parser)"""
    root = ET.parse(path).getroot()
    out = []
    for lst in root:
        if ln(lst) != 'TechInfos':
            continue
        for ti in kids(lst, 'TechInfo'):
            pre = {}
            for nm in ('OrPreReqs', 'AndPreReqs'):
                pre[nm] = [(g.text or '').strip() for c in kids(ti, nm) for g in kids(c, 'PrereqTech')]
            out.append({'type': val(ti, 'Type'), 'x': int(val(ti, 'iGridX', '0') or 0), 'y': int(val(ti, 'iGridY', '0') or 0),
                        'era': val(ti, 'Era'), 'cost': int(val(ti, 'iCost', '0') or 0), 'disable': int(val(ti, 'bDisable', '0') or 0),
                        'or': pre['OrPreReqs'], 'and': pre['AndPreReqs']})
    return out


def civics_xml(path):
    root = ET.parse(path).getroot()
    out = {}
    for lst in root:
        for ci in kids(lst, 'CivicInfo'):
            out[val(ci, 'Type')] = {'option': val(ci, 'CivicOptionType'), 'tech': val(ci, 'TechPrereq', 'NONE') or 'NONE',
                                    'upkeep': val(ci, 'Upkeep', 'NONE') or 'NONE', 'anarchy': int(val(ci, 'iAnarchyLength', '0') or 0)}
    return out


def run_dir(name):
    d = os.path.join(OUT, name)
    if not os.path.isdir(d):
        raise SystemExit('no such run: %s' % d)
    return d


def finish(d, cmd):
    if DETAIL:
        io.open(os.path.join(d, 'offline_%s.txt' % cmd), 'w', encoding='utf-8').write('\n'.join(DETAIL) + '\n')
    print('R7 offline %s: ok=%d fail=%d%s' % (cmd, N['ok'], N['fail'], ('; %d detail lines in %s' % (len(DETAIL), os.path.join(d, 'offline_%s.txt' % cmd))) if DETAIL else ''))


# ---------------------------------------------------------------------------------------------------------- snap
def snap():
    bak = CORE + '.pre-horizons.bak'
    mod = os.path.join(MDIR, 'Horizons_TX_CIV4TechInfos.xml')
    if not (os.path.isfile(bak) and os.path.isfile(mod)):
        raise SystemExit('the tech unit is not installed (no %s or no module tech file): install the test stage first' % os.path.basename(bak))
    if os.path.isdir(REF):
        shutil.rmtree(REF)
    os.makedirs(REF)
    todo = [(bak, 'core_original.xml'), (CORE, 'core_patched.xml'), (mod, 'module_techs.xml'),
            (os.path.join(R7, 'TECH_PLAN_R7.tsv'), None), (os.path.join(R7, 'CIVICS_PLAN_R7.tsv'), None),
            (os.path.join(R7, 'weave', 'grid_after.tsv'), None), (os.path.join(R7, 'weave', 'changes_existing.tsv'), None)]
    kept = os.path.join(HZ, 'tools', 'test_stage_manifest.files', 'weave', 'emit_summary.json')
    todo.append((kept if os.path.isfile(kept) else os.path.join(R7, 'weave', 'out', 'emit_summary.json'), 'emit_summary.json'))
    for f in sorted(os.listdir(MDIR)):
        if re.match(r'Horizons_T[VI]_CIV4Civic(Option)?Infos\.xml$', f):
            todo.append((os.path.join(MDIR, f), None))
    for src, name in todo:
        shutil.copy2(src, os.path.join(REF, name or os.path.basename(src)))
    es = json.load(open(os.path.join(REF, 'emit_summary.json')))
    lines = ['%s  %s  %d bytes' % (sha(os.path.join(REF, f))[:16], f, os.path.getsize(os.path.join(REF, f))) for f in sorted(os.listdir(REF))]
    lines.append('weave emit: generated %s, cost_factor %s, plan sha256 %s' % (es.get('generated'), es.get('cost_factor'), str(es.get('plan_sha256'))[:16]))
    lines.append('module file as the weave emitted it: %s' % ('yes' if es.get('files', {}).get('Horizons_TX_CIV4TechInfos.xml') == sha(os.path.join(REF, 'module_techs.xml')) else 'NO - hash differs from emit_summary.json'))
    lines.append('plan file as the weave read it: %s' % ('yes' if es.get('plan_sha256') == sha(os.path.join(REF, 'TECH_PLAN_R7.tsv')) else 'NO - TECH_PLAN_R7.tsv has changed since the emit'))
    io.open(os.path.join(REF, 'README.txt'), 'w').write('\n'.join(lines) + '\n')
    print('\n'.join(lines))


# ------------------------------------------------------------------------------------------------------------ t1
ERA = {'STELLAR': 'C2C_ERA_GALACTIC'}


def cmp_graph(dump, exp, what, costs_from=None):
    """dump / exp: {type: {x, y, era, cost, disable, or, and}}; returns the number of differing technologies"""
    diffs = 0
    order = 0
    for t in sorted(set(dump) | set(exp)):
        if t not in dump or t not in exp:
            diffs += 1
            DETAIL.append('%s\t%s\t%s' % (what, t, 'not in the engine' if t not in dump else 'not expected'))
            continue
        a, b = dump[t], exp[t]
        d = []
        for k in ('x', 'y', 'era', 'cost', 'disable'):
            if a[k] != b[k]:
                d.append('%s engine %s expected %s' % (k, a[k], b[k]))
        for k in ('or', 'and'):
            if a[k] != b[k]:
                if sorted(a[k]) == sorted(b[k]):
                    order += 1
                    DETAIL.append('%s\t%s\t%s list: same technologies, other order (engine %s)' % (what, t, k, ' '.join(a[k])))
                else:
                    d.append('%s engine [%s] expected [%s]' % (k, ' '.join(a[k]), ' '.join(b[k])))
        if d:
            diffs += 1
            DETAIL.append('%s\t%s\t%s' % (what, t, '; '.join(d)))
    return diffs, order


def t1(name, baseline):
    d = run_dir(name)
    rows = tsv(os.path.join(d, 'tech_dump.tsv'))
    dump = {}
    for r in rows:
        dump[r['type']] = {'x': int(r['x']), 'y': int(r['y']), 'era': r['era'], 'cost': int(r['cost']), 'disable': int(r['disabled']),
                           'or': r['or'].split(), 'and': r['and'].split(), 'index': int(r['index']), 'new': int(r['new'])}
    check('T1', len(dump) == len(rows), 'engine dump: %d technologies, every Type once' % len(rows))
    if baseline:
        core = techs_xml(CORE)
        exp = dict((t['type'], t) for t in core)
        n, order = cmp_graph(dump, exp, 'core')
        idx = [t['type'] for t in core] == [r['type'] for r in sorted(rows, key=lambda r: int(r['index']))]
        check('T1', n == 0 and idx, 'baseline: the engine holds exactly the %d technologies of the live core file, in file order: cell, era, cost, '
              'disabled flag, OR list and AND list of every one (differences: %d; lists in another order: %d)' % (len(core), n, order))
        return finish(d, 't1')
    if not os.path.isdir(REF):
        raise SystemExit('no reference set: run "tapestry_offline.py snap" while the test stage is installed')
    es = json.load(open(os.path.join(REF, 'emit_summary.json')))
    factor = float(es.get('cost_factor', 1.0))
    core = techs_xml(os.path.join(REF, 'core_original.xml'))
    patched = techs_xml(os.path.join(REF, 'core_patched.xml'))
    module = techs_xml(os.path.join(REF, 'module_techs.xml'))
    # (1) engine against the installed files
    inst = dict((t['type'], t) for t in patched + module)
    n1, o1 = cmp_graph(dump, inst, 'installed-xml')
    idx = [t['type'] for t in patched + module] == [r['type'] for r in sorted(rows, key=lambda r: int(r['index']))]
    check('T1', n1 == 0 and idx, 'the engine holds exactly the installed files (patched core file %d + module file %d = %d technologies, in '
          'file order): cell, era, cost, disabled flag, OR list and AND list of every one (differences: %d; lists in another order: %d)' % (
              len(patched), len(module), len(inst), n1, o1))
    # (2) engine against the weave's own plan files
    plan = tsv(os.path.join(REF, 'TECH_PLAN_R7.tsv'))
    grid = dict((r['type'], r) for r in tsv(os.path.join(REF, 'grid_after.tsv')))
    chg = dict((r['type'], r) for r in tsv(os.path.join(REF, 'changes_existing.tsv')))
    exp = {}
    for t in core:
        e = dict(t)
        g = grid.get(t['type'])
        if g is None:
            DETAIL.append('plan\t%s\tnot in grid_after.tsv' % t['type'])
        else:
            e['x'], e['y'] = int(g['x_new']), int(g['y'])
        if t['type'] in chg:
            e['or'], e['and'] = chg[t['type']]['new_or'].split(), chg[t['type']]['new_and'].split()
        exp[t['type']] = e
    rounding = 0
    for r in plan:
        c = int(round(int(r['cost']) * factor))
        have = dump.get(r['type'], {}).get('cost')
        if have is not None and have != c and abs(have - int(r['cost']) * factor) < 1:
            rounding += 1
            c = have
        exp[r['type']] = {'x': int(r['x_new']), 'y': int(r['y']), 'era': ERA.get(r['era'], 'C2C_ERA_' + r['era']), 'cost': c,
                          'disable': 0, 'or': r['or'].split(), 'and': r['and'].split()}
        g = grid.get(r['type'])
        if g is None or (int(g['x_new']), int(g['y'])) != (int(r['x_new']), int(r['y'])):
            DETAIL.append('plan\t%s\tTECH_PLAN_R7.tsv and grid_after.tsv disagree about its cell' % r['type'])
    n2, o2 = cmp_graph(dump, exp, 'plan')
    moved = len([t for t in core if t['type'] in grid and int(grid[t['type']]['x_new']) != t['x']])
    check('T1', n2 == 0, 'the engine holds the weave\'s plan: %d existing technologies (grid_after.tsv: %d moved; changes_existing.tsv: %d '
          'prerequisite lists changed) + %d new ones (TECH_PLAN_R7.tsv, cost x %s%s) - cell, era, cost, OR list and AND list of all %d '
          '(differences: %d; lists in another order: %d)' % (len(core), moved, len(chg), len(plan), factor,
                                                             (', %d costs rounded the other way' % rounding) if rounding else '', len(exp), n2, o2))
    cells = {}
    for t, v in dump.items():
        if not v['disable'] and v['x'] > 0:
            cells.setdefault((v['x'], v['y']), []).append(t)
    dup = [(k, v) for k, v in cells.items() if len(v) > 1]
    check('T1', not dup, 'no two enabled technologies share a cell (%d cells in columns %d..%d) %s' % (len(cells), min(k[0] for k in cells), max(k[0] for k in cells), dup[:3]))
    note('T1', 'reference set: ' + io.open(os.path.join(REF, 'README.txt')).read().strip().split('\n')[-3])
    finish(d, 't1')


# ---------------------------------------------------------------------------------------------------------- logs
def logs(name, base):
    d = run_dir(name)
    L = os.path.join(d, 'logs')
    rd = lambda p: io.open(p, encoding='latin-1').read() if os.path.isfile(p) else None
    x = rd(os.path.join(L, 'xml.log'))
    if x is None:
        bad('LOG', 'no xml.log in %s' % L)
    else:
        xl = x.split('\n')
        want = [('Horizons_TX_CIV4TechInfos.xml', '/Civ4TechInfos/TechInfos/TechInfo'), ('Horizons_TV_CIV4CivicInfos.xml', '/Civ4CivicInfos/CivicInfos/CivicInfo'),
                ('Horizons_TI_CIV4CivicInfos.xml', '/Civ4CivicInfos/CivicInfos/CivicInfo'), ('Horizons_TV_CIV4CivicOptionInfos.xml', 'CivicOptionInfo'),
                ('Horizons_TI_CIV4CivicOptionInfos.xml', 'CivicOptionInfo'), ('Horizons_TX_CIV4EventTriggerInfos.xml', 'EventTriggerInfo'),
                ('Horizons_TX_CIV4EventInfos.xml', 'EventInfo')]
        for f, path in want:
            hit = [i for i, l in enumerate(xl) if 'LoadCivXml: Read' in l and f.lower() in l.lower()]
            if not hit:
                note('LOG', 'xml.log: %s was not read (batch not in this stage?)' % f)
                continue
            nxt = [l for l in xl[hit[0] + 1:hit[0] + 4] if 'SetGlobalClassInfo' in l]
            okf = any('SUCCEEDED' in l for l in xl[hit[0] + 1:hit[0] + 3])
            check('LOG', bool(nxt) and path in nxt[0] and okf, 'xml.log: %s read, load SUCCEEDED, then %s' % (f, nxt[0].strip() if nxt else 'no SetGlobalClassInfo line'))
        failed = [l.strip() for l in xl if 'FAILED' in l.upper() and 'Load XML file' in l]
        check('LOG', not failed, 'xml.log: %d "Load XML file" lines, none FAILED %s' % (len([l for l in xl if 'Load XML file' in l]), failed[:3]))
    for f in ('Xml_MissingTypes.log', 'PythonErr.log'):
        t = rd(os.path.join(L, f))
        if t is None:
            note('LOG', '%s: not in the run\'s logs' % f)
            continue
        lines = [l.strip() for l in t.split('\n') if l.strip()]
        if f == 'PythonErr.log':
            check('LOG', not lines, 'PythonErr.log is empty (%d bytes) %s' % (len(t), lines[:4]))
        else:
            # The game writes this file only when a type is missing (a getInfoTypeForString of an unknown name from
            # Python adds a line too).  bench.py copies the log with its time stamp: a copy older than the run's own
            # start is the left-over of an earlier run and says "nothing was missing this time".
            # The start of this run's load = the time stamp of audio.log / PythonErr.log (both are begun anew when the
            # game starts, before any XML is read).
            import time
            starts = [os.path.getmtime(os.path.join(L, g)) for g in ('audio.log', 'PythonErr.log') if os.path.isfile(os.path.join(L, g))]
            t_init = min(starts) if starts else None
            mt = os.path.getmtime(os.path.join(L, f))
            if t_init is not None and mt < t_init - 5:
                ok('LOG', 'Xml_MissingTypes.log was not written in this run (its copy is from %s, this game started at %s): no type was missing at load' % (
                    time.strftime('%m-%d %H:%M:%S', time.localtime(mt)), time.strftime('%m-%d %H:%M:%S', time.localtime(t_init))))
            else:
                check('LOG', not lines, 'Xml_MissingTypes.log was written in this run: %d lines %s' % (len(lines), [l[:150] for l in lines[:5]]))
    finish(d, 'logs')


# --------------------------------------------------------------------------------------------------------- reach
def reach(name):
    d = run_dir(name)
    rows = tsv(os.path.join(d, 'reach.tsv'))
    rnd = dict((r['type'], int(r['round'])) for r in rows)
    plan = tsv(os.path.join(REF if os.path.isdir(REF) else R7, 'TECH_PLAN_R7.tsv'))
    unreached = [r['type'] for r in plan if rnd.get(r['type'], -1) < 1]
    check('REACH', not unreached, 'all %d new technologies of the plan were reached by the test civilization %s' % (len(plan), unreached[:8]))
    pairs = 0
    viol = []
    start = []
    for r in plan:
        for dep in r.get('required_by', '').split():
            t = dep.split(':')[0]
            pairs += 1
            if rnd.get(t, -1) == 0:
                start.append('%s (a starting technology of the test civilization) needs %s' % (t, r['type']))
            elif not (0 < rnd.get(r['type'], -1) < rnd.get(t, -1)):
                viol.append('%s (round %s) should come before %s (round %s)' % (r['type'], rnd.get(r['type']), t, rnd.get(t)))
    DETAIL.extend(viol + start)
    check('REACH', not viol, 'every one of the plan\'s %d "required by" pairs held in the engine: the new technology was reached in an earlier '
          'round than the technology that requires it %s%s' % (pairs, viol[:4], ('; %d pairs skipped: the dependant was owned from the start' % len(start)) if start else ''))
    finish(d, 'reach')


# -------------------------------------------------------------------------------------------------------- civics
def civics(name):
    d = run_dir(name)
    dump = dict((r['type'], r) for r in tsv(os.path.join(d, 'civic_dump.tsv')))
    plan = tsv(os.path.join(REF if os.path.isdir(REF) else R7, 'CIVICS_PLAN_R7.tsv'))
    missing = [r['type'] for r in plan if r['type'] not in dump]
    wrong = ['%s: engine %s, plan %s' % (r['type'], dump[r['type']]['option'], r['option']) for r in plan if r['type'] in dump and dump[r['type']]['option'] != r['option']]
    tech = ['%s: engine %s, plan %s' % (r['type'], dump[r['type']]['tech'], r['tech']) for r in plan if r['type'] in dump
            and dump[r['type']]['tech'].replace('NONE(-1)', 'NONE') != (r['tech'] or 'NONE')]
    extra = [t for t, r in dump.items() if r['new'] == '1' and t not in set(p['type'] for p in plan)]
    DETAIL.extend(['plan-tech\t' + t for t in tech])
    check('G0', not missing and not wrong and not extra, 'all %d civics of CIVICS_PLAN_R7.tsv are in the engine, each in its planned category; '
          'no new civic outside the plan (missing %s, other category %s, unplanned %s)' % (len(plan), missing[:5], wrong[:5], extra[:5]))
    note('G0', 'civics whose technology differs from the plan (the authors may change it with a reason): %d %s' % (len(tech), tech[:6]))
    staged = {}
    for f in sorted(os.listdir(REF)) if os.path.isdir(REF) else []:
        if re.match(r'Horizons_T[VI]_CIV4CivicInfos\.xml$', f):
            staged.update(civics_xml(os.path.join(REF, f)))
    if staged:
        d2 = []
        for t, s in sorted(staged.items()):
            e = dump.get(t)
            if e is None:
                d2.append('%s: not in the engine' % t)
                continue
            if e['option'] != s['option'] or e['tech'].replace('NONE(-1)', 'NONE') != s['tech'] or e['upkeep_type'] != s['upkeep']:
                d2.append('%s: engine %s / %s / %s, XML %s / %s / %s' % (t, e['option'], e['tech'], e['upkeep_type'], s['option'], s['tech'], s['upkeep']))
        DETAIL.extend(['xml\t' + x for x in d2])
        check('G0', not d2, 'the engine holds the %d installed civics as written: category, technology and upkeep level of each %s' % (len(staged), d2[:4]))
        g3 = os.path.join(d, 'civics_g3.tsv')
        if os.path.isfile(g3):
            d3 = []
            n = 0
            for r in tsv(g3):
                s = staged.get(r['type'])
                if s is None:
                    continue
                n += 1
                if (int(r['anarchy']) == 0) != (s['anarchy'] == 0):
                    d3.append('%s: iAnarchyLength %d, engine %s turns' % (r['type'], s['anarchy'], r['anarchy']))
                if (int(r['upkeep']) == 0) != (s['upkeep'] == 'NONE'):
                    d3.append('%s: Upkeep %s, engine %s gold' % (r['type'], s['upkeep'], r['upkeep']))
            DETAIL.extend(['g3\t' + x for x in d3])
            check('G3', not d3, 'anarchy and upkeep of the %d adopted civics agree with their XML: no anarchy exactly where iAnarchyLength is 0, '
                  'no upkeep exactly where there is no Upkeep tag %s' % (n, d3[:5]))
    finish(d, 'civics')


# ------------------------------------------------------------------------------------------- savecmp / roundtrip
def state(p):
    return [l.rstrip('\r') for l in io.open(p, encoding='latin-1').read().split('\n') if l.strip()]


def savecmp(base, name):
    d = run_dir(name)
    a = state(os.path.join(run_dir(base), 'state_load.tsv'))
    b = state(os.path.join(d, 'state_load.tsv'))
    key = lambda l: not l.startswith('G\t') and '\tCIVICOPTION_HZ_' not in l
    sa, sb = [l for l in a if key(l)], [l for l in b if key(l)]
    only_a = sorted(set(sa) - set(sb))
    only_b = sorted(set(sb) - set(sa))
    DETAIL.extend(['baseline only\t' + l for l in only_a] + ['stage only\t' + l for l in only_b])
    tt = len([l for l in sa if l.startswith('TT')])
    pl = len([l for l in sa if l.startswith('PL')])
    check('T2', not only_a and not only_b and sa == sb, 'the save at load, without and with the stage: identical in every line - %d owned / '
          'started technologies (team x tech), %d player lines (era, current research, queue length, tech score, overflow, gold), %d civic '
          'slots of the 15 old categories, %d queue entries (only in the baseline: %d lines, only with the stage: %d)' % (
              tt, pl, len([l for l in sa if l.startswith('PC')]), len([l for l in sa if l.startswith('PQ')]), len(only_a), len(only_b)))
    g = dict((l.split('\t')[1], l.split('\t')[2]) for l in b if l.startswith('G\t'))
    ga = dict((l.split('\t')[1], l.split('\t')[2]) for l in a if l.startswith('G\t'))
    note('T2', 'baseline %s tech infos / %s civics / %s categories; stage %s / %s / %s' % (ga.get('techInfos'), ga.get('civicInfos'), ga.get('civicOptions'),
                                                                                         g.get('techInfos'), g.get('civicInfos'), g.get('civicOptions')))
    finish(d, 'savecmp')


def roundtrip(w, l):
    d = run_dir(l)
    a = state(os.path.join(run_dir(w), 'state_at_save.tsv'))
    b = state(os.path.join(d, 'state_at_load.tsv'))
    only_a = sorted(set(a) - set(b))
    only_b = sorted(set(b) - set(a))
    DETAIL.extend(['at save only\t' + x for x in only_a] + ['at load only\t' + x for x in only_b])
    new_tt = len([x for x in a if x.startswith('TT') and '\tTECH_HZ_' in x])
    new_pc = len([x for x in a if x.startswith('PC') and '\tCIVIC_HZ_' in x and not x.endswith(('CIVIC_HZ_BLOOD_FEUD', 'CIVIC_HZ_ISOLATION'))])
    new_pq = len([x for x in a if x.startswith('PQ') and '\tTECH_HZ_' in x])
    check('T6', a == b, 'save round trip: the state after loading equals the state at saving in all %d lines (new technologies owned or started: '
          '%d team x tech lines; new civics in use: %d; new technologies queued: %d) - only at save: %d, only at load: %d %s' % (
              len(a), new_tt, new_pc, new_pq, len(only_a), len(only_b), (only_a + only_b)[:4]))
    finish(d, 'roundtrip')


# ------------------------------------------------------------------------------------------------------- rehome
def all_defs(suffix, tag, skip):
    """{Type: [(file, element), ...]} of every entry of that kind under Assets, the core XML first, then the modules in
    path order, files named zDepend_* last; files whose name contains `skip` are left out"""
    files = []
    for base in (os.path.join(MOD, 'Assets', 'XML'), os.path.join(MOD, 'Assets', 'Modules')):
        for root, dirs, fs in os.walk(base):
            for f in fs:
                if f.endswith(suffix) and (not skip or skip not in f):
                    files.append(os.path.join(root, f))
    files.sort(key=lambda f: (os.path.join(MOD, 'Assets', 'Modules') in f, os.path.basename(f).startswith('zDepend_'), f))
    out = {}
    for f in files:
        try:
            root = ET.parse(f).getroot()
        except ET.ParseError:
            continue
        for lst in root:
            for e in kids(lst, tag):
                out.setdefault(val(e, 'Type'), []).append((f, e))
    return out


def _ints(e, name, n):
    c = kids(e, name)
    if not c:
        return None
    v = [int((x.text or '0').strip() or 0) for x in c[0]]
    return ','.join(str(x) for x in (v + [0] * n)[:n])


def _list(e, name, sub):
    c = kids(e, name)
    if not c:
        return None
    return ','.join(sorted((x.text or '').strip() for x in c[0].iter() if ln(x) == sub and (x.text or '').strip()))


def _one(e, name):
    c = kids(e, name)
    if not c:
        return None
    return (c[0].text or '').strip()


B_FIELDS = (('obs', lambda e: _one(e, 'ObsoleteTech'), 'NONE'), ('cost', lambda e: _one(e, 'iCost'), None), ('happy', lambda e: _one(e, 'iHappiness'), '0'),
            ('health', lambda e: _one(e, 'iHealth'), '0'), ('y', lambda e: _ints(e, 'YieldChanges', 3), '0,0,0'),
            ('ym', lambda e: _ints(e, 'YieldModifiers', 3), '0,0,0'), ('c', lambda e: _ints(e, 'CommerceChanges', 4), '0,0,0,0'),
            ('cm', lambda e: _ints(e, 'CommerceModifiers', 4), '0,0,0,0'), ('gp', lambda e: _one(e, 'GreatPeopleUnitType'), 'NONE'),
            ('gprate', lambda e: _one(e, 'iGreatPeopleRateChange'), '0'), ('incity', lambda e: _list(e, 'PrereqInCityBuildings', 'BuildingType'), ''),
            ('orb', lambda e: _list(e, 'PrereqOrBuildings', 'BuildingType'), ''), ('bonus', lambda e: _one(e, 'Bonus'), 'NONE'),
            ('power', lambda e: _one(e, 'bPrereqPower'), '0'), ('maxg', lambda e: _one(e, 'iMaxGlobalInstances'), '-1'),
            ('maxp', lambda e: _one(e, 'iMaxPlayerInstances'), '-1'))
U_FIELDS = (('cost', lambda e: _one(e, 'iCost'), None), ('combat', lambda e: _one(e, 'iCombat'), '0'), ('moves', lambda e: _one(e, 'iMoves'), None),
            ('andb', lambda e: _list(e, 'PrereqAndBuildings', 'BuildingType'), ''))
R_FIELDS = (('obsolete', lambda e: _one(e, 'TechObsolete'), 'NONE'), ('cls', lambda e: _one(e, 'BonusClassType'), None),
            ('art', lambda e: _one(e, 'ArtDefineTag'), None), ('health', lambda e: _one(e, 'iHealth'), '0'), ('happy', lambda e: _one(e, 'iHappiness'), '0'),
            ('y', lambda e: _ints(e, 'YieldChanges', 3), '0,0,0'), ('order', lambda e: _one(e, 'iPlacementOrder'), None))


def rehome(name):
    """rehome_engine.tsv of tapestry_buildings.py (RH2) against the XML of the mod WITHOUT round 7's merge files: besides
    its technology no number of a re-homed Type may differ from what the mod's own definitions give"""
    d = run_dir(name)
    eng = {}
    for line in io.open(os.path.join(d, 'rehome_engine.tsv'), encoding='utf-8', errors='replace').read().split('\n')[1:]:
        parts = line.rstrip('\r').split('\t')
        if len(parts) < 3:
            continue
        f = {}
        for kv in parts[2].split(';'):
            if '=' in kv:
                k, v = kv.split('=', 1)
                f.setdefault(k, v)
        eng[parts[1]] = (parts[0], f)
    table = tsv(os.path.join(R7, 'rehome_accepted.tsv'))
    ledger = dict((r['type'], r) for r in tsv(os.path.join(HZ, 'staging', 'TX', '_work', 'rehome_applied.tsv')))
    new = {}
    for r in table:
        new[(r['type'], r['kind'])] = r['new_tech']
    sets = {'building': (all_defs('BuildingInfos.xml', 'BuildingInfo', 'zDepend_Horizons_TX_'), B_FIELDS),
            'unit': (all_defs('UnitInfos.xml', 'UnitInfo', 'zDepend_Horizons_TX_'), U_FIELDS),
            'bonus': (all_defs('BonusInfos.xml', 'BonusInfo', 'zDepend_Horizons_TX_'), R_FIELDS)}
    merged_n = 0
    for ty in sorted(eng):
        kind, f = eng[ty]
        defs, fields = sets[kind]
        mode = ledger.get(ty, {}).get('mode', '?')
        if mode == 'merge':
            merged_n += 1
        if ty not in defs:
            bad('RH2', '%s (%s): no definition in the mod outside the round-7 merge files' % (ty, kind))
            continue
        wrong = []
        other = []
        for key, get, default in fields:
            vals = [v for v in (get(e) for fl, e in defs[ty]) if v is not None]
            got = f.get(key, '?')
            if key in ('incity', 'orb', 'andb'):
                got = ','.join(sorted(x for x in got.split(',') if x and x != 'NONE'))
            if not vals:
                if default is None or got == default:
                    continue
                wrong.append('%s: engine %s, no definition sets it (default %s)' % (key, got, default))
                continue
            if got == vals[-1]:
                continue
            if key in ('incity', 'orb', 'andb'):
                # the loader joins the lists of several definitions of one Type (a module adding to a core list)
                union = ','.join(sorted(set(x for v in vals for x in v.split(',') if x)))
                if got == union:
                    other.append('%s = the lists of its %d definitions joined' % (key, len(vals)))
                    continue
            if got in vals:
                other.append('%s %s (an earlier definition; the last one says %s)' % (key, got, vals[-1]))
                continue
            wrong.append('%s: engine %s, the mod says %s' % (key, got, ' / '.join(sorted(set(vals)))))
        # the technology itself
        if kind == 'bonus':
            for k2, col in (('reveal', 'bonus-reveal'), ('trade', 'bonus-trade')):
                if (ty, col) in new and f.get(k2) != new[(ty, col)]:
                    wrong.append('%s: engine %s, the table %s' % (k2, f.get(k2), new[(ty, col)]))
        elif (ty, kind) in new and f.get('prereq') != new[(ty, kind)]:
            wrong.append('prereq: engine %s, the table %s' % (f.get('prereq'), new[(ty, kind)]))
        if kind != 'bonus' and not f.get('button'):
            wrong.append('no button path')
        if ty == 'BONUS_BAUXITE_ORE' and (f.get('lunar_highland') != '1' or f.get('lunar_dome') != '1'):
            wrong.append('bauxite on TERRAIN_LUNAR_HIGHLAND %s / TERRAIN_LUNAR_DOME %s (the other module\'s merge entry must survive)' % (
                f.get('lunar_highland'), f.get('lunar_dome')))
        DETAIL.append('%s\t%s\t%s\t%s' % (ty, kind, mode, ';'.join('%s=%s' % kv for kv in sorted(f.items()) if kv[0] != 'name')))
        check('RH2', not wrong, '%s (%s, %s, %d definitions in the mod): every other number as the mod defines it%s %s' % (
            ty, kind, mode, len(defs[ty]), ('; ' + '; '.join(other)) if other else '', wrong))
    # the buildings whose great-person type the merge file restates
    tx = os.path.join(MDIR, 'zDepend_Horizons_TX_CIV4BuildingInfos.xml')
    gp = []
    six = []
    if os.path.exists(tx):
        for lst in ET.parse(tx).getroot():
            for e in kids(lst, 'BuildingInfo'):
                if kids(e, 'GreatPeopleUnitType'):
                    gp.append((val(e, 'Type'), val(e, 'GreatPeopleUnitType')))
                if kids(e, 'iDCMAirbombMission'):
                    six.append(val(e, 'Type'))
    for ty, unit in gp:
        got = eng.get(ty, ('', {}))[1].get('gp')
        check('RH2', got == unit and unit not in ('', 'NONE'), '%s: great-person type in the game %s, restated by the merge entry as %s' % (ty, got, unit))
    note('RH2', '%d re-homed Types compared (%d of them merge entries on Types of the mod); the merge file restates the great-person type of %d '
         'buildings and iDCMAirbombMission of %d (%s) - the latter has no getter in Python' % (len(eng), merged_n, len(gp), len(six), ', '.join(six)))
    finish(d, 'rehome')


# ----------------------------------------------------------------------------------------------------------- g3
RX_SIZE = re.compile(r'\[MGU\]\s+(\d+) Width x (\d+) Height = (\d+) Plots,\s+(\d+) Players')
RX_BONUS = re.compile(r'\[MGU\]\s+Bonus: #\s*(\d+) - (BONUS_\w+) (.*)')
RX_REGION = re.compile(r'\( [A-Za-z ]+ - (\d+) \)')


def mgu_report(run, which='After'):
    """a map report of a run's PythonDbg.log - the last "After adjustment" (the finished map) or the last "Before
    adjustment" (the engine's own placement, before CvMapGeneratorUtil.placeC2CBonuses swaps animals by hemisphere
    with random rolls): (width, height, players, {bonus: copies})"""
    p = os.path.join(run_dir(run), 'logs', 'PythonDbg.log')
    if not os.path.exists(p):
        return None
    txt = io.open(p, encoding='latin-1').read()
    i = txt.rfind('[MGU] %s adjustment' % which)
    if i < 0:
        return None
    j = len(txt)
    if which == 'Before':
        j = txt.find('[MGU] After adjustment', i)
        if j < 0:
            j = len(txt)
    size = None
    bonus = {}
    for line in txt[i:j].split('\n'):
        m = RX_SIZE.search(line)
        if m and size is None:
            size = (int(m.group(1)), int(m.group(2)), int(m.group(4)))
        m = RX_BONUS.search(line)
        if m:
            bonus[m.group(2)] = sum(int(x) for x in RX_REGION.findall(m.group(3)))
    if size is None:
        return None
    return size[0], size[1], size[2], bonus


def sim_ranges(w):
    """{bonus: (min, max, per-seed list)} of the resource author's simulation for this map width"""
    name = {88: 'sim_duel12_TR.tsv', 152: 'sim_std12_TR.tsv'}.get(w)
    out = {}
    if not name:
        return out
    p = os.path.join(HZ, 'staging', 'TR', '_work', 'sim', name)
    if os.path.exists(p):
        for r in tsv(p):
            if r.get('bonus', '').startswith('BONUS_HZ_'):
                out[r['bonus']] = (int(r['min']), int(r['max']), r.get('per_seed', ''))
    return out


def g3(name, base):
    """the copies of the 17 new map resources on a new map against the simulation; with a baseline run of the same
    map (same script, size, players and seed, WITHOUT round 7): no live resource has another count"""
    rep = mgu_report(name)
    if rep is None:
        bad('G3', '%s: no map report in PythonDbg.log' % name)
        return finish(run_dir(name), 'g3')
    w, h, players, bonus = rep
    sim = sim_ranges(w)
    new = sorted(b for b in bonus if b.startswith('BONUS_HZ_') and b in sim)
    seed = ''
    ini = os.path.join(run_dir(name), 'logs', 'init.log')
    if os.path.exists(ini):
        m = re.search(r'MapRandSeed is (\d+)', io.open(ini, encoding='latin-1').read())
        if m:
            seed = m.group(1)
    cells = []
    far_out = []
    near = []
    for b in new:
        lo, hi, per = sim[b]
        n = bonus[b]
        cells.append('%s %d (%d-%d)' % (b[9:].lower(), n, lo, hi))
        if n < lo - 1 or n > hi + 1 or (n == 0 and lo >= 1):
            far_out.append('%s %d, simulated %d-%d' % (b[9:], n, lo, hi))
        elif n < lo or n > hi:
            near.append('%s %d (simulated %d-%d)' % (b[9:], n, lo, hi))
    check('G3', len(new) == 17 and not far_out, '%s: map %dx%d, %d players, map seed %s: copies of the %d new resources, simulated range in brackets: %s; '
          'one outside the range of the 12 simulated seeds: %s; further outside: %s' % (name, w, h, players, seed or '?', len(new), ', '.join(cells), near or 'none', far_out or 'none'))
    DETAIL.append('%s\t%dx%d\t%d players\tseed %s\t%s' % (name, w, h, players, seed, '\t'.join('%s=%d' % (b, bonus[b]) for b in sorted(bonus))))
    if base:
        brep = mgu_report(base)
        if brep is None:
            bad('G3', 'baseline %s: no map report' % base)
        else:
            bw, bh, bp, bb = brep
            same_map = (bw, bh, bp) == (w, h, players)
            diff = []
            for b in sorted(set(bonus) | set(bb)):
                if b.startswith('BONUS_HZ_') and b in sim:
                    continue
                if bonus.get(b, 0) != bb.get(b, 0):
                    diff.append('%s %d -> %d' % (b[6:], bb.get(b, 0), bonus.get(b, 0)))
            # the engine's own placement, before the Python adjustment (which turns northern kangaroos into deer or
            # bison by a map-random roll - the rolls move when anything placed earlier draws from the same stream)
            r1 = mgu_report(name, 'Before')
            r0 = mgu_report(base, 'Before')
            pre = None
            if r1 is not None and r0 is not None:
                pre = []
                for b in sorted(set(r1[3]) | set(r0[3])):
                    if b.startswith('BONUS_HZ_') and b in sim:
                        continue
                    if r1[3].get(b, 0) != r0[3].get(b, 0):
                        pre.append('%s %d -> %d' % (b[6:], r0[3].get(b, 0), r1[3].get(b, 0)))
            nlive = len([b for b in bb if not (b.startswith('BONUS_HZ_') and b in sim)])
            check('G3', same_map and pre == [], '%s against %s (the same map without round 7: %dx%d, %d players, same seed): the ENGINE\'s placement of the %d '
                  'live resources ("Before adjustment") differs in %s cells %s' % (name, base, bw, bh, bp, nlive, 'no report' if pre is None else len(pre), (pre or [])[:12]))
            pair = set(d.split(' ')[0] for d in diff)
            swap = pair == set(['DEER', 'BISON']) and bonus.get('BONUS_DEER', 0) + bonus.get('BONUS_BISON', 0) == bb.get('BONUS_DEER', 0) + bb.get('BONUS_BISON', 0)
            check('G3', same_map and (not diff or swap), '%s against %s, the finished map ("After adjustment"): counts that differ: %d %s%s' % (name, base, len(diff), diff[:12],
                  '; deer + bison together are unchanged - the map script\'s Python step turns each northern kangaroo into a deer or a bison by a map-random '
                  'roll, and the rolls fall differently once the new resources have drawn from the same random stream' if swap else ''))
    finish(run_dir(name), 'g3')


# -------------------------------------------------------------------------------------------------- civicvalues
def _median(v):
    v = sorted(v)
    n = len(v)
    if not n:
        return 0
    return v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2.0


def civicvalues(name):
    """civic_values.tsv of tapestry_civics.py: how the AI values every new civic beside the live civics of its category
    (leader x empire size x era).  A finding = a new civic valued at more than twice the BEST live civic of its
    category, or at less than half the MEDIAN live civic, in most of the empires that could adopt it.
    Writes <run>\\civic_values_summary.tsv (one row per new civic and era)."""
    d = run_dir(name)
    rows = tsv(os.path.join(d, 'civic_values.tsv'))
    cells = {}
    for r in rows:
        cells.setdefault((r['leader'], int(r['cities']), r['era'], r['option']), []).append(r)
    eras = []
    for r in rows:
        if r['era'] not in eras:
            eras.append(r['era'])
    sizes = sorted(set(int(r['cities']) for r in rows))
    leaders = sorted(set(r['leader'] for r in rows))
    per = {}          # (civic, era) -> list of (leader, size, value, bestLive, medianLive, rank, n)
    for key, rs in cells.items():
        live = [int(r['value']) for r in rs if r['new'] == '0']
        allv = sorted([int(r['value']) for r in rs], reverse=True)
        for r in rs:
            if r['new'] != '1':
                continue
            v = int(r['value'])
            per.setdefault((r['civic'], key[2]), []).append((key[0], key[1], v, max(live) if live else None, _median(live) if live else None,
                                                             allv.index(v) + 1, len(allv), r['option'], r['tech_x'], r['held']))
    out = ['civic\toption\ttech_x\tera\tempires\tvalue_min\tvalue_mean\tvalue_max\tbest_live_mean\tmedian_live_mean\trank_mean\tof\t'
           'above_2x_best\tbelow_half_median\tmean_%d_cities\tmean_%d_cities\tmean_%d_cities\tper_leader_mean' % tuple((sizes + [0, 0, 0])[:3])]
    high = {}
    low = {}
    seen = {}
    for (civic, era) in sorted(per, key=lambda k: (per[k][0][7], k[0], eras.index(k[1]))):
        e = per[(civic, era)]
        vals = [x[2] for x in e]
        nh = len([1 for x in e if x[3] is not None and x[3] > 0 and x[2] > 2 * x[3]])
        nl = len([1 for x in e if x[4] is not None and x[4] > 0 and x[2] < 0.5 * x[4]])
        bysize = []
        for sz in (sizes + [0, 0, 0])[:3]:
            vs = [x[2] for x in e if x[1] == sz]
            bysize.append('%.0f' % (sum(vs) / float(len(vs))) if vs else '')
        byl = []
        for l in leaders:
            vs = [x[2] for x in e if x[0] == l]
            byl.append('%s %.0f' % (l.replace('LEADER_', ''), sum(vs) / float(len(vs))) if vs else '')
        bl = [x[3] for x in e if x[3] is not None]
        ml = [x[4] for x in e if x[4] is not None]
        out.append('%s\t%s\t%s\t%s\t%d\t%d\t%.0f\t%d\t%s\t%s\t%.1f\t%.1f\t%d\t%d\t%s\t%s' % (
            civic, e[0][7], e[0][8], era, len(e), min(vals), sum(vals) / float(len(vals)), max(vals),
            '%.0f' % (sum(bl) / float(len(bl))) if bl else '', '%.0f' % (sum(ml) / float(len(ml))) if ml else '',
            sum(x[5] for x in e) / float(len(e)), sum(x[6] for x in e) / float(len(e)), nh, nl, '\t'.join(bysize), '; '.join(byl)))
        seen.setdefault(civic, []).append(era)
        if nh * 2 > len(e):
            high.setdefault(civic, []).append('%s: %d of %d empires, value %.0f against best live %.0f' % (
                era.replace('C2C_ERA_', ''), nh, len(e), sum(vals) / float(len(vals)), sum(bl) / float(len(bl)) if bl else 0))
        if nl * 2 > len(e):
            low.setdefault(civic, []).append('%s: %d of %d empires, value %.0f against median live %.0f' % (
                era.replace('C2C_ERA_', ''), nl, len(e), sum(vals) / float(len(vals)), sum(ml) / float(len(ml)) if ml else 0))
    io.open(os.path.join(d, 'civic_values_summary.tsv'), 'w', encoding='utf-8', newline='\n').write('\n'.join(out) + '\n')
    check('CV', len(per) > 0, '%s: %d values of %d new civics over %d leaders x %s cities x %d eras; table: %s' % (
        name, sum(len(v) for v in per.values()), len(seen), len(leaders), sizes, len(eras), os.path.join(d, 'civic_values_summary.tsv')))
    for civic in sorted(high):
        note('CV', 'FINDING high: %s is valued at more than twice the best live civic of its category - %s' % (civic.replace('CIVIC_HZ_', ''), '; '.join(high[civic])))
    for civic in sorted(low):
        note('CV', 'FINDING low: %s is valued at less than half the median live civic of its category - %s' % (civic.replace('CIVIC_HZ_', ''), '; '.join(low[civic])))
    # who would be chosen: the top civic of every category per empire and era
    top = {}
    ncell = {}
    for key, rs in cells.items():
        best = max(rs, key=lambda r: int(r['value']))
        ncell[(key[3], key[2])] = ncell.get((key[3], key[2]), 0) + 1
        if best['new'] == '1':
            top.setdefault((key[3], key[2]), {}).setdefault(best['civic'].replace('CIVIC_HZ_', ''), 0)
            top[(key[3], key[2])][best['civic'].replace('CIVIC_HZ_', '')] += 1
    lines = []
    for (opt, era) in sorted(top, key=lambda k: (k[0], eras.index(k[1]))):
        lines.append('%s %s: %s of %d' % (opt.replace('CIVICOPTION_', ''), era.replace('C2C_ERA_', ''),
                                         ', '.join('%s %d' % kv for kv in sorted(top[(opt, era)].items(), key=lambda kv: -kv[1])), ncell[(opt, era)]))
    note('CV', 'a new civic has the HIGHEST value of its category in (category era: civic empires): ' + '; '.join(lines))
    note('CV', 'new civics with a high finding: %d, with a low finding: %d, of %d' % (len(high), len(low), len(seen)))
    finish(d, 'civicvalues')


if __name__ == '__main__':
    a = sys.argv[1:]
    if not a:
        raise SystemExit(__doc__)
    if a[0] == 'snap':
        snap()
    elif a[0] == 't1':
        t1(a[1], '--baseline' in a)
    elif a[0] == 'logs':
        logs(a[1], a[2] if len(a) > 2 else None)
    elif a[0] == 'reach':
        reach(a[1])
    elif a[0] == 'civics':
        civics(a[1])
    elif a[0] == 'savecmp':
        savecmp(a[1], a[2])
    elif a[0] == 'roundtrip':
        roundtrip(a[1], a[2])
    elif a[0] == 'rehome':
        rehome(a[1])
    elif a[0] == 'g3':
        g3(a[1], a[2] if len(a) > 2 else None)
    elif a[0] == 'civicvalues':
        civicvalues(a[1])
    else:
        raise SystemExit(__doc__)
