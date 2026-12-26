# Round 8 bench owner: offline checks of a bench run against the installed files and the weave (no game started).
#   python r8_offline.py t1 <run>      the engine's tree (bench\out\<run>\tech_dump.tsv, crescendo_p1.py) against
#                                      (1) the installed tech files (patched core + module file, in file order) and
#                                      (2) the weave: the original core file + content\r8\weave\out\core_patch_techs.json
#                                      for the 944 core technologies, content\r8\TECH_PLAN_R8.tsv for the 316 of the pack
#   python r8_offline.py logs <run>    the run's copied game logs: xml.log, Xml_MissingTypes.log (fresh or a left-over),
#                                      PythonErr.log, resmgr.log
# Prints "R8 OK ..." / "R8 FAIL ..." lines; details into bench\out\<run>\offline_<cmd>.txt.
import hashlib, io, json, os, re, sys, time
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
BENCH = os.path.dirname(HERE)
HZ = os.path.dirname(BENCH)
MOD = os.path.dirname(HZ)
OUT = os.path.join(BENCH, 'out')
R8 = os.path.join(HZ, 'content', 'r8')
WEAVE = os.path.join(R8, 'weave', 'out')
CORE = os.path.join(MOD, 'Assets', 'XML', 'Technologies', 'CIV4TechInfos.xml')
MODFILE = os.path.join(MOD, 'Assets', 'Modules', 'Horizons', 'Horizons_TX_CIV4TechInfos.xml')
N = {'ok': 0, 'fail': 0}
DETAIL = []


def ok(t, m):
    N['ok'] += 1
    print('R8 OK %s %s' % (t, m))


def bad(t, m):
    N['fail'] += 1
    print('R8 FAIL %s %s' % (t, m))


def check(t, c, m):
    (ok if c else bad)(t, m)
    return c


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


def cmp_graph(dump, exp, what):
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


def era_type(s):
    s = (s or '').strip().upper()
    if s.startswith('C2C_ERA_'):
        return s
    return {'STELLAR': 'C2C_ERA_GALACTIC'}.get(s, 'C2C_ERA_' + s)


def split(s):
    return [x for x in re.split(r'[\s,;]+', s or '') if x]


def t1(run):
    d = os.path.join(OUT, run)
    rows = tsv(os.path.join(d, 'tech_dump.tsv'))
    dump = {}
    for r in rows:
        dump[r['type']] = {'x': int(r['x']), 'y': int(r['y']), 'era': r['era'], 'cost': int(r['cost']), 'disable': int(r['disabled']),
                           'or': r['or'].split(), 'and': r['and'].split(), 'index': int(r['index'])}
    check('T1', len(dump) == len(rows) == 1260, 'engine dump: %d technologies, every Type once (944 core + 316 of the pack expected)' % len(rows))
    es = json.load(open(os.path.join(WEAVE, 'emit_summary.json')))
    factor = float(es.get('cost_factor', 1.0))
    check('T1', sha(MODFILE) == sha(os.path.join(WEAVE, 'Horizons_TX_CIV4TechInfos.xml')), 'the installed module tech file is byte for byte the '
          "weave's emitted file (%s, emit %s, plan sha256 %s)" % (sha(MODFILE)[:12], es.get('generated'), str(es.get('plan_sha256'))[:12]))
    check('T1', es.get('plan_sha256') == sha(os.path.join(R8, 'TECH_PLAN_R8.tsv')), 'TECH_PLAN_R8.tsv is the plan the weave read (sha256 %s)' % (
        sha(os.path.join(R8, 'TECH_PLAN_R8.tsv'))[:12]))
    # (1) the engine against the installed files, in file order
    patched = techs_xml(CORE)
    module = techs_xml(MODFILE)
    inst = dict((t['type'], t) for t in patched + module)
    n1, o1 = cmp_graph(dump, inst, 'installed-xml')
    idx = [t['type'] for t in patched + module] == [r['type'] for r in sorted(rows, key=lambda r: int(r['index']))]
    check('T1', n1 == 0 and idx, 'the engine holds exactly the installed files (patched core file %d + module file %d = %d technologies, '
          'indices in file order: %s): cell, era, cost, disabled flag, OR and AND list of every one (differences: %d; lists in another order: %d)' % (
              len(patched), len(module), len(inst), idx, n1, o1))
    # (2) the engine against the weave's own data
    core = techs_xml(CORE + '.pre-horizons.bak')
    patch = json.load(open(os.path.join(WEAVE, 'core_patch_techs.json')))
    check('T1', patch.get('source_sha256') == sha(CORE + '.pre-horizons.bak'), "the core patch was made from the core file's backup (sha256 %s)" % (
        sha(CORE + '.pre-horizons.bak')[:12]))
    exp = {}
    for t in core:
        e = dict(t)
        p = patch['techs'].get(t['type'])
        if p:
            if 'x' in p:
                e['x'] = int(p['x'][1])
            if 'or' in p:
                e['or'] = list(p['or'][1])
            if 'and' in p:
                e['and'] = list(p['and'][1])
        exp[t['type']] = e
    plan = tsv(os.path.join(R8, 'TECH_PLAN_R8.tsv'))
    for r in plan:
        exp[r['type']] = {'x': int(r['x_new']), 'y': int(r['y']), 'era': era_type(r['era']), 'cost': int(round(int(r['cost']) * factor)),
                          'disable': 0, 'or': split(r['or']), 'and': split(r['and'])}
    n2, o2 = cmp_graph(dump, exp, 'weave')
    nr8 = len([r for r in plan if r.get('round', '').strip() == '8'])
    check('T1', n2 == 0, "the engine holds the weave: %d core technologies (core_patch_techs.json: %d moved, %d lists changed) + %d of the plan "
          "(%d of round 8; TECH_PLAN_R8.tsv, cost x %s) - cell, era, cost, OR and AND list of all %d (differences: %d; lists in another order: %d)" % (
              len(core), patch.get('n_moved'), patch.get('n_lists'), len(plan), nr8, factor, len(exp), n2, o2))
    cells = {}
    for t, v in dump.items():
        if not v['disable'] and v['x'] > 0:
            cells.setdefault((v['x'], v['y']), []).append(t)
    dup = [(k, v) for k, v in cells.items() if len(v) > 1]
    check('T1', not dup, 'no two enabled technologies share a cell (%d cells in columns %d..%d) %s' % (len(cells), min(k[0] for k in cells),
                                                                                                   max(k[0] for k in cells), dup[:3]))
    finish(d, 't1')


def logs(run):
    d = os.path.join(OUT, run)
    L = os.path.join(d, 'logs')
    rd = lambda p: io.open(p, encoding='latin-1').read() if os.path.isfile(p) else None
    x = rd(os.path.join(L, 'xml.log'))
    if x is None:
        bad('LOG', 'no xml.log in %s' % L)
    else:
        xl = x.split('\n')
        failed = [l.strip() for l in xl if 'FAILED' in l.upper()]
        reads = [l for l in xl if 'LoadCivXml: Read' in l or 'Load XML file' in l]
        hz8 = [l for l in xl if re.search(r'Horizons_(C[A-Z]|D[SVGCKFA]|V[PAB]|Z[DEFG]|M[ABCDSU]|N[STV]|F[ABC]|Y[PSE]|W[ACIT]|JA|XA|KY)_', l)]
        check('LOG', not failed, 'xml.log: %d read / load lines (%d of them name a round-8 file), none FAILED %s' % (len(reads), len(hz8), failed[:3]))
    t = rd(os.path.join(L, 'PythonErr.log'))
    if t is None:
        bad('LOG', 'no PythonErr.log in the run\'s logs')
    else:
        lines = [l.strip() for l in t.split('\n') if l.strip()]
        check('LOG', not lines, 'PythonErr.log is empty (%d bytes) %s' % (len(t), lines[:4]))
    f = os.path.join(L, 'Xml_MissingTypes.log')
    if not os.path.isfile(f):
        ok('LOG', 'Xml_MissingTypes.log: not written')
    else:
        starts = [os.path.getmtime(os.path.join(L, g)) for g in ('audio.log', 'PythonErr.log') if os.path.isfile(os.path.join(L, g))]
        t_init = min(starts) if starts else None
        mt = os.path.getmtime(f)
        lines = [l.strip() for l in rd(f).split('\n') if l.strip()]
        if t_init is not None and mt < t_init - 5:
            ok('LOG', 'Xml_MissingTypes.log was not written in this run (its copy is from %s, the game started %s): no type was missing' % (
                time.strftime('%m-%d %H:%M:%S', time.localtime(mt)), time.strftime('%m-%d %H:%M:%S', time.localtime(t_init))))
        else:
            check('LOG', not lines, 'Xml_MissingTypes.log was written in this run: %d lines %s' % (len(lines), [l[:150] for l in lines[:5]]))
    r = rd(os.path.join(L, 'resmgr.log'))
    if r is None:
        ok('LOG', 'resmgr.log: not written (no resource failed to load)')
    else:
        lines = [l.strip() for l in r.split('\n') if l.strip()]
        # the game WITHOUT round 8 writes some of these too: every line of the Stage 0 runs (r8s0_*, r8b_*, r8t_*,
        # 2026-11-15 before 15:46) is the baseline; only a line none of them had counts
        base = set()
        for dn in os.listdir(OUT):
            if re.match(r'r8(s0|b|t)_', dn):
                p = os.path.join(OUT, dn, 'logs', 'resmgr.log')
                if os.path.isfile(p) and os.path.getmtime(p) < time.mktime((2026, 11, 15, 15, 46, 0, 0, 0, -1)):
                    base.update(l.strip() for l in io.open(p, encoding='latin-1').read().split('\n') if l.strip())
        rest = sorted(set(l for l in lines if l not in base))
        check('LOG', not rest, 'resmgr.log: %d lines (%d different); lines the game without round 8 never wrote (Stage 0 runs: %d known '
              'lines): %s' % (len(lines), len(set(lines)), len(base), rest[:6]))
    finish(d, 'logs')


def finish(d, cmd):
    if DETAIL:
        io.open(os.path.join(d, 'offline_%s.txt' % cmd), 'w', encoding='utf-8').write('\n'.join(DETAIL) + '\n')
    print('R8 offline %s: ok=%d fail=%d%s' % (cmd, N['ok'], N['fail'], ('; %d detail lines in %s' % (len(DETAIL), os.path.join(d, 'offline_%s.txt' % cmd))) if DETAIL else ''))


if __name__ == '__main__':
    cmd, run = sys.argv[1], sys.argv[2]
    {'t1': t1, 'logs': logs}[cmd](run)
