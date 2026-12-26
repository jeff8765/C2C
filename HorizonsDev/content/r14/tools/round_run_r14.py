"""Whole-round re-run of round 14 (r14-tools, Stage B preparation): every batch's generator (guarded: no write
outside content\\r14), names --batch, the batch's verifier, validate_r14 per batch, then validate_r14 over ALL
batches as one unit, and cost_r14 check. Writes logs to content\\r14\\tools\\_round\\ and a summary
_round\\run_summary.tsv. Nothing outside content\\r14 is written.

    python -B round_run_r14.py [--skip-gen] [--only JD,JE] [--jobs 4]
"""
import concurrent.futures as cf
import hashlib
import os
import re
import subprocess
import sys
import time

sys.dont_write_bytecode = True
T = os.path.dirname(os.path.abspath(__file__))
R14 = os.path.dirname(T)
S = os.path.join(R14, 'staging')
OUT = os.path.join(T, '_round')
PY = sys.executable
ENV = dict(os.environ, PYTHONDONTWRITEBYTECODE='1', PYTHONIOENCODING='utf-8')
VERIFY_ARGS = {'ZL': ['ZL', 'F4'], 'ZM': ['ZM', 'F5']}
SHARED_VERIFY = {'ZW': ('ZV', 'verify_civ_r14.py'), 'ZX': ('ZV', 'verify_civ_r14.py')}


def batches():
    return sorted(d for d in os.listdir(S) if re.match(r'^[A-Z]{2}$', d) and os.path.isdir(os.path.join(S, d)))


def hashes(b):
    out = {}
    root = os.path.join(S, b)
    for base, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d != '__pycache__']
        for f in files:
            p = os.path.join(base, f)
            with open(p, 'rb') as fh:
                out[os.path.relpath(p, root)] = hashlib.sha1(fh.read()).hexdigest()
    return out


def run(cmd, log, cwd=None, timeout=1800):
    t0 = time.time()
    try:
        p = subprocess.run(cmd, cwd=cwd or T, env=ENV, capture_output=True, timeout=timeout)
        txt = p.stdout.decode('utf-8', 'replace') + ('\n--- stderr ---\n' + p.stderr.decode('utf-8', 'replace')
                                                    if p.stderr.strip() else '')
        rc = p.returncode
    except subprocess.TimeoutExpired:
        txt, rc = 'TIMEOUT after %d s' % timeout, -9
    with open(log, 'w', encoding='utf-8') as fh:
        fh.write(' '.join(cmd) + '\n\n' + txt)
    lines = [l for l in txt.splitlines() if l.strip() and not l.startswith('--- stderr')]
    return rc, (lines[-1] if lines else ''), time.time() - t0


def verifier(b):
    w = os.path.join(S, b, '_work')
    v = sorted(f for f in os.listdir(w) if f.startswith('verify') and f.endswith('.py'))
    if v:
        return os.path.join(w, v[0])
    if b in SHARED_VERIFY:
        sb, f = SHARED_VERIFY[b]
        return os.path.join(S, sb, '_work', f)
    return None


def gen(b, skip_gen):
    res = {'batch': b}
    w = os.path.join(S, b, '_work')
    gens = sorted(f for f in os.listdir(w) if re.match(r'^gen_[a-z0-9]+\.py$', f))
    before = hashes(b)
    if skip_gen:
        res['gen'] = 'skipped'
    elif not gens:
        res['gen'] = 'NO GENERATOR'
    else:
        rc, last, dt = run([PY, '-B', os.path.join(T, 'run_guarded.py'), R14, os.path.join(w, gens[0])],
                           os.path.join(OUT, 'gen_%s.log' % b))
        after = hashes(b)
        changed = sorted(k for k in set(before) | set(after) if before.get(k) != after.get(k))
        res['gen'] = 'rc %s %.0fs; %d file(s) changed%s; last: %s' % (
            rc, dt, len(changed), (' (' + ', '.join(changed[:6]) + ')') if changed else '', last[:160])
    return res


def checks(res):
    b = res['batch']
    rc, last, dt = run([PY, '-B', os.path.join(T, 'names_r14.py'), '--batch', b], os.path.join(OUT, 'names_%s.log' % b))
    st = {}
    with open(os.path.join(OUT, 'names_%s.log' % b), encoding='utf-8') as fh:
        for l in fh:
            m = re.match(r'^(\S+)\s+[A-Z]+_[A-Z0-9_]+\s+"', l)
            if m:
                st[m.group(1)] = st.get(m.group(1), 0) + 1
    res['names'] = 'rc %s; %s' % (rc, ' '.join('%s %d' % kv for kv in sorted(st.items())))
    v = verifier(b)
    if v:
        rc, last, dt = run([PY, '-B', os.path.join(T, 'run_guarded.py'), R14, v] + VERIFY_ARGS.get(b, [b]),
                           os.path.join(OUT, 'verify_%s.log' % b))
        res['verify'] = 'rc %s; %s: %s' % (rc, os.path.basename(v), last[:200])
    else:
        res['verify'] = 'no verifier in _work'
    rc, last, dt = run([PY, '-B', os.path.join(T, 'validate_r14.py'), os.path.join(S, b)],
                       os.path.join(OUT, 'validate_%s.log' % b))
    res['validate'] = 'rc %s %.0fs; %s' % (rc, dt, last[:200])
    rc, last, dt = run([PY, '-B', os.path.join(T, 'cost_r14.py'), 'check', os.path.join(S, b)],
                       os.path.join(OUT, 'cost_%s.log' % b))
    res['cost'] = 'rc %s; %s' % (rc, re.sub(r' in [A-Z]:\\.*?;', ';', last)[:200])
    return res


def main(argv):
    os.makedirs(OUT, exist_ok=True)
    skip_gen = '--skip-gen' in argv
    only = None
    jobs = 4
    for i, a in enumerate(argv):
        if a == '--only':
            only = argv[i + 1].split(',')
        if a == '--jobs':
            jobs = int(argv[i + 1])
    bs = [b for b in batches() if not only or b in only]
    cols = ['batch', 'gen', 'names', 'verify', 'validate', 'cost']
    # phase 1: every generator, one after the other (no validator reads a half-written batch)
    gens = []
    for b in bs:
        gens.append(gen(b, skip_gen))
        print('GEN', b, gens[-1]['gen'], flush=True)
    # phase 2: checks; the first alone (the validator's live-model cache is written on the first run)
    rows = [checks(gens[0])]
    print(rows[-1], flush=True)
    with cf.ThreadPoolExecutor(jobs) as ex:
        for r in ex.map(checks, gens[1:]):
            rows.append(r)
            print(r, flush=True)
    with open(os.path.join(OUT, 'run_summary.tsv'), 'w', encoding='utf-8') as fh:
        fh.write('\t'.join(cols) + '\n')
        for r in sorted(rows, key=lambda r: r['batch']):
            fh.write('\t'.join(r.get(c, '').replace('\t', ' ') for c in cols) + '\n')
    if not only:
        rc, last, dt = run([PY, '-B', os.path.join(T, 'validate_r14.py')] + [os.path.join(S, b) for b in bs],
                           os.path.join(OUT, 'validate_UNIT.log'), timeout=3600)
        print('UNIT validate rc %s %.0fs; %s' % (rc, dt, last), flush=True)
        with open(os.path.join(OUT, 'run_summary.tsv'), 'a', encoding='utf-8') as fh:
            fh.write('UNIT\t\t\t\trc %s %.0fs; %s\t\n' % (rc, dt, last))
    print('DONE', flush=True)


if __name__ == '__main__':
    main(sys.argv[1:])
