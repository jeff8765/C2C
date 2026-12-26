# -*- coding: utf-8 -*-
"""Re-home check for round 8: "what happens if this existing building / unit / bonus only arrives at that technology?"

    python rehome_check_r8.py BUILDING_X TECH_HZ_Y [--brief]     one question (as tools\\rehome_check.py)
    python rehome_check_r8.py --all                               every row of every staging\\<B>\\rehome_<B>.tsv of a
                                                                  round-8 batch -> content\\r8\\tools_wip\\rehome_all_r8.tsv
    python rehome_check_r8.py --table staging\\CU\\rehome_CU.tsv    one table (each row, then the rows TOGETHER)

The model and the judge are the round-7 tool's own (tools\\rehome_check.py, tools\\rehome_model.py), imported
read-only and unchanged; the technology table gets the round-8 rows of content\\r8\\TECH_PLAN_R8.tsv (cost column =
the plan's cost_col, position = cost_col + 0.5: an inserted column right after that old column, the convention of
hz_r7.plan_position; after r8-cu's wrapper staging\\CU\\_work\\rehome_r8_cu.py). Verdicts and exit codes as the
round-7 tool: SAFE-EARLIER | SAFE-SAME | SAFE-LATER (nothing stranded) | RISKY | FORBIDDEN | cannot be answered;
0 safe, 1 risky, 2 forbidden, 3 cannot answer (--all: the worst row).
The game model is read from the round-7 tool's cache when it is current, else built in memory and cached in
content\\r8\\tools_wip\\live_model_r8.cache.json - nothing under HZ\\tools is written.
"""
import collections
import contextlib
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hz_r8  # noqa: E402

TOOLS = os.path.join(hz_r8.HZ, 'tools')
sys.path.insert(1, TOOLS)
import hz_r7          # noqa: E402
import rehome_model as RM   # noqa: E402
import rehome_check as RC   # noqa: E402

WIP = os.path.join(hz_r8.R8, 'tools_wip')          # the tables stay in content\r8\tools_wip (read by the install tools)
MYCACHE = os.path.join(WIP, 'live_model_r8.cache.json')
OUT = os.path.join(WIP, 'rehome_all_r8.tsv')
TAG_OF = {'building': ('BuildingInfo', 'PrereqTech'), 'unit': ('UnitInfo', 'PrereqTech'),
          'bonus-reveal': ('BonusInfo', 'TechReveal'), 'bonus-trade': ('BonusInfo', 'TechCityTrade')}


def load_model():
    """rehome_model.load() without writing into HZ\\tools"""
    data, fp = None, None
    for cache in (RM.CACHE, MYCACHE):
        if not os.path.exists(cache):
            continue
        try:
            d = json.load(io.open(cache, encoding='utf-8'))
        except Exception:
            continue
        if fp is None:
            fp = RM._fingerprint(RM._live_files() + RM._staged_files() + RM._python_files())
        if d.get('version') == RM.VERSION and d.get('fingerprint') == fp:
            data = d
            break
    if data is None:
        print('(reading the game\'s XML and Python - a minute; cached in tools_wip afterwards)')
        data = RM.build()
        try:
            tmp = MYCACHE + '.%d.tmp' % os.getpid()
            json.dump(data, io.open(tmp, 'w', encoding='utf-8'))
            os.replace(tmp, MYCACHE)
        except OSError:
            pass
    m = RM.Model()
    m.entries = collections.OrderedDict()
    for k, e in data['entries'].items():
        kind, t = k.split('|', 1)
        m.entries[(kind, t)] = e
    m.patches = dict((tuple(k.split('|', 1)), v) for k, v in data['patches'].items())
    m.python = data['python']
    m.horizons_rank = data.get('horizons_rank')
    m.names = {}
    p = os.path.join(hz_r8.R8, 'names_existing_r8.tsv')
    if os.path.exists(p):
        with io.open(p, encoding='utf-8') as f:
            next(f, None)
            for line in f:
                parts = line.rstrip('\n').split('\t')
                if len(parts) >= 3 and parts[0] in ('building', 'unit', 'tech', 'bonus', 'project', 'civic'):
                    m.names.setdefault(parts[1], parts[2])
    for t, rec in hz_r7.load_plan()[0].items():
        m.names.setdefault(t, rec['name'])
    return m


def techs_with_r8():
    T = RM.Techs()
    plan, src = hz_r8.load_tech_plan()
    for t, d in plan.items():
        if t in T.view or d.get('cost_col') is None:
            continue
        cc = d['cost_col']
        T.plan[t] = {'thread': d.get('thread', '?'), 'type': t, 'name': d['name'], 'era': hz_r7.era_type(d['era']),
                     'state': 'final', 'x_new': d.get('x') or 0, 'y': d.get('y') or 0, 'cost': d.get('cost') or 0,
                     'cost_col': cc, 'ors': [], 'ands': [], 'required_by': [], 'note': 'round 8'}
        T.view[t] = {'cc': cc, 'pos': cc + 0.5}
    return T, src


def checker():
    T, src = techs_with_r8()
    return RC.Check(load_model(), T), src


def present_tech(chk, t, kind):
    k = TAG_OF.get(kind)
    if not k:
        return ''
    e = chk.m.entries.get((k[0], t))
    if e is None:
        return ''
    v = (e.get('vals') or {}).get(k[1]) or []
    return v[0] if v else ''


def tables():
    out = []
    for b in hz_r8.R8_BATCHES:
        p = os.path.join(hz_r8.STAGING, b, 'rehome_%s.tsv' % b)
        if os.path.exists(p):
            out.append((b, p))
    return out


def read_rows(p):
    rows = hz_r8.read_tsv(p) or []
    return [r for r in rows if (r.get('type') or '').strip() and not r.get('type', '').startswith('#')]


def judge(chk, r):
    buf = []
    kind = r.get('kind', '')
    try:
        verdict, detail, rc = chk.run(r['type'], r.get('new_tech', ''), buf, kind if kind in RC.BONUS_KINDS else None,
                                      None)
    except Exception as e:      # a row the model cannot take (unknown kind ...)
        return 'UNKNOWN', 'tool error: %s' % e, 3
    return verdict, detail, rc


VETO = ('BUILDING_GREENHOUSE',)      # DECISIONS_R8 re-home rule 3: its live numbers are far too high for an earlier era


def grid_after_weave():
    """Type -> grid column in the tree AFTER the round-8 weave: the original grid (CIV4TechInfos.xml.pre-horizons.bak),
    moved by the weave's core patch (weave\\out\\core_patch_techs.json), the round-7/8 techs from the plan
    (method of the coordinator's rehome_delta.py)"""
    import re
    x = {}
    bak = os.path.join(hz_r8.MOD, 'Assets', 'XML', 'Technologies', 'CIV4TechInfos.xml.pre-horizons.bak')
    s = io.open(bak, encoding='utf-8', errors='replace').read()
    for m in re.finditer(r'<TechInfo>(.*?)</TechInfo>', s, re.S):
        t = re.search(r'<Type>(\w+)</Type>', m.group(1))
        g = re.search(r'<iGridX>(-?\d+)</iGridX>', m.group(1))
        if t and g:
            x[t.group(1)] = int(g.group(1))
    patch = json.load(io.open(os.path.join(hz_r8.R8, 'weave', 'out', 'core_patch_techs.json'), encoding='utf-8'))
    for t, v in patch['techs'].items():
        if 'x' in v:
            x[t] = v['x'][1]
    for r in hz_r8.read_tsv(hz_r8.PLAN) or []:
        try:
            x[r['type']] = int(r['x_new'])
        except (KeyError, ValueError):
            pass
    return x


def is_world_wonder(chk, t, kind):
    e = chk.m.entries.get(('BuildingInfo', t)) if kind == 'building' else None
    return bool(e) and (e.get('num') or {}).get('iMaxGlobalInstances') == '1'


def accept(verdict, d, ww, t):
    """DECISIONS_R8 "Re-homes: the acceptance rule" (2026-11-15 09:10)"""
    if not verdict.startswith('SAFE'):
        return 'no (verdict)'
    if t in VETO:
        return 'no (veto list)'
    if d is None:
        return 'no (column unknown)'
    if -15 <= d <= 9:
        return 'yes'
    if d >= 10 and ww:
        return 'yes'
    return 'no (d %+d%s)' % (d, '' if ww else ', not a World Wonder')


def run_all():
    chk, src = checker()
    grid = grid_after_weave()
    rows_all = []
    worst = 0
    lines = []
    for b, p in tables():
        rows = read_rows(p)
        for r in rows:
            verdict, detail, rc = judge(chk, r)
            worst = max(worst, rc)
            kind = r.get('kind', '')
            pres = present_tech(chk, r['type'], kind)
            note = detail or ''
            if pres and r.get('old_tech') and pres != r.get('old_tech'):
                note = ('old_tech %s is not the present technology %s; ' % (r.get('old_tech'), pres)) + note
            xo, xn = grid.get(pres or r.get('old_tech', '')), grid.get(r.get('new_tech', ''))
            d = (xn - xo) if xo is not None and xn is not None else None
            ww = is_world_wonder(chk, r['type'], kind)
            acc = accept(verdict, d, ww, r['type'])
            lines.append([b, r['type'], kind, r.get('old_tech', ''), r.get('new_tech', ''), pres,
                          verdict if verdict != 'UNKNOWN' else 'cannot be answered',
                          note.replace('\t', ' ').replace('\n', ' '), (r.get('why') or '').replace('\t', ' '),
                          '' if d is None else str(d), 'yes' if ww else 'no', acc])
            rows_all.append(dict(r, batch=b, verdict=verdict, accepted=acc))
    # rule 1, second half: nothing stranded when all ACCEPTED rows apply together
    acc_rows = [r for r in rows_all if r['accepted'] == 'yes']
    stranded, n_earlier = RC.joint_of(chk, acc_rows)
    real = [s for s in stranded if s[0] >= 1]
    with io.open(OUT, 'w', encoding='utf-8', newline='') as f:
        f.write('batch\ttype\tkind\told_tech\tnew_tech\tpresent_tech\tverdict\tdetail\twhy_given\td_col\tworld_wonder'
                '\taccepted\n')
        for ln_ in lines:
            f.write('\t'.join(ln_) + '\n')
    cnt = collections.Counter(r['verdict'] for r in rows_all)
    print('wrote %s: %d rows from %d tables (technology plan: %s)' % (OUT, len(rows_all), len(tables()), src))
    print('verdicts: ' + ', '.join('%s %d' % kv for kv in sorted(cnt.items())))
    print('accepted: %d yes; refused: %s' % (len(acc_rows), ', '.join('%s %s' % (r['type'], r['accepted'])
                                                                      for r in rows_all if r['accepted'] != 'yes')))
    if real:
        print('WARNING: the accepted rows together strand %d things - see below (rule 1)' % len(real))
    print('accepted rows TOGETHER:')
    RC.print_joint(stranded, n_earlier, len(acc_rows))
    dup = [t for t, n in collections.Counter((r['type'], r.get('kind')) for r in rows_all).items() if n > 1]
    if dup:
        print('proposed by two batches: ' + ', '.join('%s (%s)' % d for d in dup))
    return worst


def main(argv):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    if '--all' in argv:
        return run_all()
    if '--table' in argv:
        p = argv[argv.index('--table') + 1]
        chk, src = checker()
        rows = read_rows(p)
        worst = 0
        for r in rows:
            kind = r.get('kind', '')
            worst = max(worst, RC.check_one(chk, r['type'], r.get('new_tech', ''), brief=True,
                                            kind=kind if kind in RC.BONUS_KINDS else None))
        stranded, n_earlier = RC.joint_of(chk, rows)
        RC.print_joint(stranded, n_earlier, len(rows))
        return worst
    args = [a for a in argv if not a.startswith('--')]
    if len(args) != 2:
        print(__doc__)
        return 3
    chk, src = checker()
    return RC.check_one(chk, args[0], args[1], brief='--brief' in argv)


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
