# -*- coding: utf-8 -*-
"""Builds content\\r7\\rehome_accepted.tsv from the re-home tables of the thread batches.

    python tools\\build_rehome_accepted.py            writes the table (only if it would change) and prints the counts
    python tools\\build_rehome_accepted.py --check    writes nothing; exit 1 if the table is missing or no longer what
                                                     the batches' tables say

The coordinator's rule (2026-11-14): every row of every staging\\T?\\rehome_T?.tsv is accepted - the authors took out
what was rejected.  So the accepted table is those rows, thread by thread in the order of hz_r7.THREADS, with one more
column that names the batch a row came from:

    type  kind  old_tech  new_tech  why  batch

kind: building | unit (the row moves PrereqTech) | bonus-reveal (TechReveal) | bonus-trade (TechCityTrade).
Read by tools\\rehome_apply.py (merge entries in staging\\TX, marked lines in the pack's own XML), by the validator
(the TX merge entries must be exactly these rows) and by tools\\gen_ty.py (the guide lists them).

Nothing is written when a row is unusable: a Type listed twice (in one batch or in two; a bonus may have one row per
kind), an unknown kind, an empty Type or technology.  What each row DOES in the game is not judged here - run
python tools\\rehome_apply.py check for the verdicts.
"""
import collections
import io
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hz_r7  # noqa: E402

HZ = os.path.dirname(HERE)
STAGING = os.environ.get('HZ_STAGING') or os.path.join(HZ, 'staging')
FIELDS = ('type', 'kind', 'old_tech', 'new_tech', 'why', 'batch')
KINDS = ('building', 'unit', 'bonus-reveal', 'bonus-trade')


def collect():
    """(rows, problems, tables): rows = [dict] in thread order; tables = [(batch, number of rows)]."""
    rows, problems, tables = [], [], []
    seen = {}
    for b in hz_r7.THREADS:
        p = os.path.join(STAGING, b, 'rehome_%s.tsv' % b)
        if not os.path.isfile(p):
            tables.append((b, None))
            continue
        head, rs = hz_r7.read_tsv(p)
        missing = [c for c in FIELDS[:4] if c not in head]
        if missing:
            problems.append('staging\\%s\\rehome_%s.tsv: column(s) %s missing' % (b, b, ', '.join(missing)))
            continue
        tables.append((b, len(rs)))
        for r in rs:
            t, kind = r.get('type', ''), r.get('kind', '')
            where = 'staging\\%s\\rehome_%s.tsv line %d' % (b, b, r['_n'])
            if not t or not r.get('new_tech'):
                problems.append('%s: empty Type or new_tech' % where)
                continue
            if kind not in KINDS:
                problems.append('%s: %s has kind %r (building, unit, bonus-reveal or bonus-trade)' % (where, t, kind))
                continue
            key = (t, kind if kind.startswith('bonus-') else '')
            if key in seen:
                problems.append('%s: %s%s is also in the table of batch %s' % (where, t, (' ' + kind) if key[1] else '', seen[key]))
                continue
            seen[key] = b
            why = ' '.join((r.get('why') or '').split())            # one line, single blanks
            rows.append(collections.OrderedDict([('type', t), ('kind', kind), ('old_tech', r.get('old_tech', '')),
                                                 ('new_tech', r['new_tech']), ('why', why), ('batch', b)]))
    return rows, problems, tables


def text_of(rows):
    out = ['\t'.join(FIELDS)]
    for r in rows:
        out.append('\t'.join(r[f] for f in FIELDS))
    return '\n'.join(out) + '\n'


def main(argv):
    rows, problems, tables = collect()
    for b, n in tables:
        if n is None:
            print('note: batch %s has no rehome_%s.tsv (it moves nothing)' % (b, b))
    kinds = collections.Counter(r['kind'] for r in rows)
    per_batch = collections.Counter(r['batch'] for r in rows)
    print('%d rows from %d tables: %s' % (len(rows), sum(1 for b, n in tables if n is not None),
                                         ', '.join('%d %s' % (kinds[k], k) for k in KINDS)))
    print('by batch: ' + ', '.join('%s %d' % (b, per_batch[b]) for b in hz_r7.THREADS if per_batch[b]))
    bonuses = sorted(set(r['type'] for r in rows if r['kind'].startswith('bonus-')))
    if bonuses:
        print('bonuses (%d): %s' % (len(bonuses), ', '.join(bonuses)))
    if problems:
        for p in problems:
            print('PROBLEM: ' + p)
        print('%d problem%s: nothing written' % (len(problems), '' if len(problems) == 1 else 's'))
        return 1
    new = text_of(rows)
    try:
        new.encode('ascii')
    except UnicodeEncodeError as e:
        print('PROBLEM: a table holds a non-ASCII character (%s): nothing written' % e)
        return 1
    path = hz_r7.REHOME_ACCEPTED
    old = io.open(path, encoding='utf-8', newline='').read() if os.path.exists(path) else None
    if '--check' in argv:
        if old is None:
            print('%s does not exist' % os.path.relpath(path, HZ))
            return 1
        if old != new:
            print('%s is not what the batches\' tables say any more: run python tools\\build_rehome_accepted.py' % os.path.relpath(path, HZ))
            return 1
        print('%s is up to date' % os.path.relpath(path, HZ))
        return 0
    if old == new:
        print('%s is up to date (not rewritten)' % os.path.relpath(path, HZ))
        return 0
    tmp = path + '.%d.tmp' % os.getpid()
    io.open(tmp, 'w', encoding='ascii', newline='\n').write(new)
    os.replace(tmp, path)
    print('wrote %s' % os.path.relpath(path, HZ))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
