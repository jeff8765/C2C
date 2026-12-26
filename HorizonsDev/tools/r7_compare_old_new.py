# -*- coding: utf-8 -*-
"""The validator as it was before round 7 against the validator of round 7, on every installed batch and on final\\.

    python tools\\r7_compare_old_new.py [work folder] [--only B1,B2] [--out DIR] [--jobs N]

OLD = tools\\hz_validate.py.bak_r7t with the reference files it had (hz_refs.json.bak_r7t, hz_names.json.bak_r7t).
      It is run from a scratch mirror folder: <work>\\tools holds the old files, <work>\\staging and <work>\\final are
      directory junctions to the real folders, so the old validator reads exactly today's batches.
NEW = tools\\hz_validate.py with today's hz_refs.json, hz_names.json, content\\r7\\cost_columns.tsv and the plan.

Targets: every batch of integrate.BATCHES that is not a round-7 batch (the batches of rounds 1-6, all installed) and
the assembled pack (final\\Assets\\Modules\\Horizons with final\\Assets\\XML) - as long as final\\ holds the pack of
rounds 1-6; once round 7 is assembled into it the old validator cannot read it and that target says nothing.
For every target the report lines (file, level, entry,
message) are compared as multisets.  The summary lines are compared too, except "other staged batches read ..." (the
new validator also reads the civics and technologies of the staged round-7 batches, so it counts more Types) and the
"round 7" lines, which the old validator does not have.

Nothing is written outside the work folder (default %TEMP%\\hz_r7_compare; it is deleted at the end unless --out
points into it).  A run that dies of MemoryError is repeated (the machine, not the batch).
Exit code 1 if the new validator reports a line the old one does not, if a summary differs, or if a run crashed.
"""
import collections
import os
import shutil
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.dirname(HERE)
sys.path.insert(0, HERE)

SHIM = '''# -*- coding: utf-8 -*-
"""Scratch shim: the old validator imports `integrate` from its own folder; hand it the real one."""
import importlib.util
_spec = importlib.util.spec_from_file_location('integrate_real', r"%s")
_m = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_m)
globals().update(dict((k, v) for k, v in _m.__dict__.items() if not k.startswith('__')))
''' % os.path.join(HERE, 'integrate.py')
LINKS = ('staging', 'final')


def remove_mirror(mirror):
    """Takes the mirror away.  The junctions go first, with os.rmdir: that removes a junction and never its target
    (on a real folder with content it fails), so the real staging and final folders cannot be touched."""
    if not os.path.isdir(mirror):
        return
    for link in LINKS:
        p = os.path.join(mirror, link)
        if os.path.lexists(p):
            os.rmdir(p)
        if os.path.lexists(p):
            raise SystemExit('could not remove the junction %s - nothing else was deleted' % p)
    shutil.rmtree(mirror)


def setup(mirror):
    remove_mirror(mirror)
    t = os.path.join(mirror, 'tools')
    os.makedirs(t)
    for src, dst in (('hz_validate.py.bak_r7t', 'hz_validate.py'), ('hz_refs.json.bak_r7t', 'hz_refs.json'),
                     ('hz_names.json.bak_r7t', 'hz_names.json'), ('art_catalog.json', 'art_catalog.json')):
        shutil.copy(os.path.join(HERE, src), os.path.join(t, dst))
    open(os.path.join(t, 'integrate.py'), 'w', encoding='utf-8').write(SHIM)
    for link in LINKS:
        r = subprocess.run(['cmd', '/c', 'mklink', '/J', os.path.join(mirror, link), os.path.join(HZ, link)],
                           capture_output=True, text=True)
        if r.returncode != 0:
            raise SystemExit('mklink failed: ' + r.stdout + r.stderr)


def run(tool, roots, cwd):
    for attempt in range(6):
        p = subprocess.run([sys.executable, tool] + roots, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                           text=True, encoding='utf-8', errors='replace')
        if 'MemoryError' not in p.stdout and 'ERRORS:' in p.stdout:
            break
        time.sleep(20)
    return p.returncode, p.stdout


def parse(out):
    items = collections.Counter()
    cur = None
    summary = []
    in_sum = False
    for l in out.splitlines():
        if l.startswith('---- summary'):
            in_sum = True
            continue
        if in_sum:
            if not l.startswith('other staged batches read') and not l.startswith('round 7'):
                summary.append(l)
            continue
        if l.startswith('== '):
            cur = l[3:]
        elif l.startswith('  ERROR') or l.startswith('  WARN'):
            items[(cur, l.strip())] += 1
    return items, summary


def main(argv):
    import integrate
    opt = {}
    args = []
    i = 0
    while i < len(argv):
        if argv[i] in ('--only', '--out', '--jobs'):
            opt[argv[i]] = argv[i + 1]
            i += 2
        else:
            args.append(argv[i])
            i += 1
    work = os.path.abspath(args[0]) if args else os.path.join(tempfile.gettempdir(), 'hz_r7_compare')
    outdir = os.path.abspath(opt['--out']) if '--out' in opt else None
    mirror = os.path.join(work, 'mirror')
    os.makedirs(work, exist_ok=True)
    setup(mirror)
    # the installed batches: integrate.BATCHES without the round-7 batches (the old validator does not know round 7,
    # so a comparison on those says nothing; --only names any batch all the same)
    import hz_r7
    targets = [(b, [os.path.join('staging', b)]) for b in integrate.BATCHES if b not in hz_r7.BATCHES or '--only' in opt]
    targets.append(('final', [os.path.join('final', 'Assets', 'Modules', 'Horizons'), os.path.join('final', 'Assets', 'XML')]))
    if '--only' in opt:
        targets = [t for t in targets if t[0] in opt['--only'].split(',')]

    def both(t):
        name, roots = t
        return (run(os.path.join(mirror, 'tools', 'hz_validate.py'), roots, mirror),
                run(os.path.join(HERE, 'hz_validate.py'), roots, HZ))

    pool = ThreadPoolExecutor(max_workers=max(1, int(opt.get('--jobs', 1))))
    futures = [pool.submit(both, t) for t in targets]
    tot_new = tot_gone = sum_diff = crashed = 0
    for (name, roots), fut in zip(targets, futures):
        (rc0, o0), (rc1, o1) = fut.result()
        if outdir:
            os.makedirs(outdir, exist_ok=True)
            open(os.path.join(outdir, name + '.old.txt'), 'w', encoding='utf-8').write(o0)
            open(os.path.join(outdir, name + '.new.txt'), 'w', encoding='utf-8').write(o1)
        i0, s0 = parse(o0)
        i1, s1 = parse(o1)
        new, gone = i1 - i0, i0 - i1
        e0 = sum(n for (f, l), n in i0.items() if l.startswith('ERROR'))
        e1 = sum(n for (f, l), n in i1.items() if l.startswith('ERROR'))
        w0 = sum(n for (f, l), n in i0.items() if l.startswith('WARN'))
        w1 = sum(n for (f, l), n in i1.items() if l.startswith('WARN'))
        same_sum = s0 == s1
        bad = 'Traceback' in o0 or 'Traceback' in o1 or 'ERRORS:' not in o0 or 'ERRORS:' not in o1
        tot_new += sum(new.values())
        tot_gone += sum(gone.values())
        sum_diff += 0 if same_sum else 1
        crashed += 1 if bad else 0
        print('%-6s old: exit %d, %3d errors %3d warnings | new: exit %d, %3d errors %3d warnings | only new %d, only old %d | summary %s%s'
              % (name, rc0, e0, w0, rc1, e1, w1, sum(new.values()), sum(gone.values()), 'same' if same_sum else 'DIFFERS',
                 '  CRASH' if bad else ''))
        for (f, l), n in sorted(new.items()):
            print('   + [%s] %s%s' % (f, l[:300], (' x%d' % n) if n > 1 else ''))
        for (f, l), n in sorted(gone.items()):
            print('   - [%s] %s%s' % (f, l[:300], (' x%d' % n) if n > 1 else ''))
        if not same_sum:
            for a, b in zip(s0, s1):
                if a != b:
                    print('   summary old: %s\n   summary new: %s' % (a, b))
            if len(s0) != len(s1):
                print('   summary: %d lines old, %d lines new' % (len(s0), len(s1)))
        sys.stdout.flush()
    pool.shutdown()
    print('TOTAL: %d targets; report lines only in the new validator: %d; only in the old: %d; summaries that differ: %d; runs that crashed: %d'
          % (len(targets), tot_new, tot_gone, sum_diff, crashed))
    remove_mirror(mirror)
    if not os.listdir(work):
        os.rmdir(work)
    return 1 if (tot_new or sum_diff or crashed) else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
