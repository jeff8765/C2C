# -*- coding: utf-8 -*-
"""Name search and name CLAIMS for round 16 (copy of round 15's, 2026-12-07): is a display name or a Type already taken?

    python -B names_r16.py "Heliopause Observatory" [more names or Types ...]      search only
    python -B names_r16.py BUILDING_HZ_X="Heliopause Observatory"                  a Type and its name (same Type = no clash)
    python -B names_r16.py --mine MF FEATURE_HZ_SW_X="Some Name" ...             search, ignore MF's own staged files and
                                     claims, and CLAIM every free query for MF (claims_r16.tsv)
    python -B names_r16.py --batch MF       every name and Type staged in content\\r16\\staging\\MF against everything else
    python -B names_r16.py --release MF "Some Name" | TYPE ...                    drop MF's claim(s) of these
    python -B names_r16.py --claims [MF]    list the claims (of one batch)
    options: --all  every near match (default: the 8 best per query);  --exact  exact matches only

Searched (case- and punctuation-insensitive; a leading "The" and markup ignored) - round 8's search
(content\\r8\\research\\coordinator\\names_r8.py, imported read-only) over:
  live      content\\r16\\tools\\names_existing_r16.tsv: every Type and display name of the game AS INSTALLED (rounds
            1-15, all kinds, dead and not-loaded rows too; python -B build_names_r16.py rebuilds it) + every core /
            module city name (TXT_KEY_CITY_NAME_*)
  staged    every round-16 batch in content\\r16\\staging\\<B> (display names of the GameText files, Types of the
            module files)
  claims    content\\r16\\tools\\claims_r16.tsv: names and Types claimed by round-16 authors (--mine), not yet staged
  plan      none: round 16 plans no technology
PLANNED lines (not a clash): the plan's own names and Types (plan\\items_r16.tsv, events_r16.tsv; the live entries DY / MF restate are no names) of ANOTHER batch.
A plan Type staged or claimed by its OWN batch is no clash.
Exit code: 1 on an EXACT clash (display name or Type), 2 on bad usage, else 0. A query that clashes is never claimed.
Claims are written under a lock file (claims_r16.tsv.lock).
"""
import io
import os
import re
import sys
import time
import types

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import r16_as_r11   # noqa: E402  (hz_r11 carries round 16's facts)
import hz_r11       # noqa: E402
import hz_r16       # noqa: E402

sys.path.insert(0, os.path.join(hz_r16.HZ, 'content', 'r8', 'research', 'coordinator'))
import names_r8 as N  # noqa: E402   (round 8's search; imports tools\hz_r8.py, which only reads)

NS = types.SimpleNamespace(NAMES=hz_r11.NAMES, STAGING=hz_r16.STAGING16, R8_BATCHES=[])
N.hz_r8 = NS
CLAIM_FIELDS = ['batch', 'type', 'name', 'key', 'when']
NOTES = []


# ---------------------------------------------------------------------------------------------------- claims file
def read_claims():
    rows = hz_r16.read_tsv(hz_r16.CLAIMS) or []
    return [r for r in rows if r.get('batch')]


def with_lock(fn):
    lock = hz_r16.CLAIMS + '.lock'
    fd = None
    for _i in range(600):
        try:
            fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            break
        except FileExistsError:
            try:
                if time.time() - os.path.getmtime(lock) > 60:      # a crashed run's lock
                    os.remove(lock)
                    continue
            except OSError:
                pass
            time.sleep(0.1)
    if fd is None:
        raise SystemExit('the claims file is locked for 60 s (%s): run again' % lock)
    try:
        return fn()
    finally:
        os.close(fd)
        try:
            os.remove(lock)
        except OSError:
            pass


def _row(r):
    return '\t'.join((r.get(k) or '').replace('\t', ' ').replace('\n', ' ') for k in CLAIM_FIELDS) + '\n'


def append_claims(rows):
    new = not os.path.isfile(hz_r16.CLAIMS)
    with io.open(hz_r16.CLAIMS, 'a', encoding='utf-8', newline='') as f:
        if new:
            f.write('\t'.join(CLAIM_FIELDS) + '\n')
        for r in rows:
            f.write(_row(r))
        f.flush()
        os.fsync(f.fileno())


def rewrite_claims(rows):
    tmp = hz_r16.CLAIMS + '.%d.tmp' % os.getpid()
    with io.open(tmp, 'w', encoding='utf-8', newline='') as f:
        f.write('\t'.join(CLAIM_FIELDS) + '\n')
        for r in rows:
            f.write(_row(r))
    os.replace(tmp, hz_r16.CLAIMS)


# ---------------------------------------------------------------------------------------------------- the index
def sources(include_probe=False):
    """[(code, staging root)]: round 16 in content\\r16\\staging (+ the probe). Rounds 1-15 are live (names_existing)."""
    out = [(c, hz_r16.STAGING16) for c in hz_r16.codes()]
    if include_probe:
        out.append((hz_r16.PROBE_CODE, hz_r16.PROBE_DIR))
    return out


def load_staged(ix, skip=None, include_probe=False):
    batches = {}
    for code, root in sources(include_probe):
        if not os.path.isdir(os.path.join(root, code)):
            continue
        NS.STAGING = root
        entries, texts, unread = N.staged_batch(code)
        # a live entry the plan restates on purpose (DY's two cost entries, MF's unit merge entries) is no new name
        entries = [e for e in entries if not hz_r16.is_override(e[1])]
        ix.unread.extend(unread)
        batches[code] = (entries, texts)
        if code != skip:
            N.add_batch(ix, code, entries, texts)
    NS.STAGING = hz_r16.STAGING16
    return batches


def load_claims(ix, skip=None):
    for r in read_claims():
        if r['batch'] == skip:
            continue
        ix.add(r.get('name') or '', 'claim', r.get('type') or '', 'claim', r['batch'], 'claims_r16.tsv')


def load_plan(ix, skip=None):
    techs, src = hz_r16.load_tech_plan()
    for t, p in techs.items():
        ix.add(p['name'], 'tech', t, 'plan', 'round-16 proof tech plan')
    for key, eng, fn in hz_r11.load_city_names():
        ix.add(eng, 'city-name', key[len('TXT_KEY_'):], 'live', 'city %s' % fn, '')


def build_index(skip=None):
    """(Index, staged batches) - also used by validate_r16.py (R11-NAME) in place of names_r11.build_index"""
    ix = N.Index()
    N.load_live(ix)
    load_plan(ix, skip=skip)
    batches = load_staged(ix, skip=skip, include_probe=(skip == hz_r16.PROBE_CODE))
    load_claims(ix, skip=skip)
    return ix, batches


# ---------------------------------------------------------------------------------------------------- codes
def code_state(c):
    """'registered' | reason it is refused"""
    if not re.match(r'^[A-Z]{2}$', c or ''):
        return 'not two capital letters'
    if c in hz_r16.load_registry()[0]:
        return 'registered'
    return 'not in content\\r16\\BATCHES_R16.tsv'


def parse_arg(a):
    if '=' in a and N.IDENT.match(a.split('=', 1)[0].strip()):
        t, n = [x.strip() for x in a.split('=', 1)]
        return t, n.strip('"')
    if N.IDENT.match(a.strip()):
        return a.strip(), ''
    return '', a.strip()


def planned_lines(name, typ, mine):
    k = N.keyof(name) if name else ''
    out = []
    for code, kind, t, nm, tech in hz_r16.plan_rows():
        if code == mine:
            continue
        if (k and N.keyof(nm) == k) or (typ and typ == t):
            out.append('  PLANNED   %-12s %s "%s" of batch %s (plan, %s) - another batch\'s plan row: do not take it'
                       % (kind, t, nm, code, tech or '-'))
    return out


def claim(mine, args):
    """claim every (Type, name) of args for batch mine; re-checked under the lock against claims made meanwhile"""
    def work():
        rows = read_claims()
        clash, add = 0, []
        for typ, name in args:
            k = N.keyof(name) if name else ''
            other = [r for r in rows if r['batch'] != mine and ((typ and r.get('type') == typ) or
                                                                  (k and r.get('key') == k))]
            if other:
                clash += 1
                print('CLASH (claimed meanwhile) %s "%s": %s' % (typ, name, '; '.join(
                    '%s %s "%s"' % (r['batch'], r.get('type') or '-', r.get('name') or '') for r in other[:3])))
                continue
            same = [r for r in rows if r['batch'] == mine and (r.get('type') or '') == typ and (r.get('key') or '') == k]
            if same:
                print('claimed already by %s: %s "%s"' % (mine, typ or '-', name))
                continue
            add.append({'batch': mine, 'type': typ, 'name': name, 'key': k, 'when': time.strftime('%Y-%m-%d %H:%M')})
        if add:
            append_claims(add)
            for r in add:
                print('CLAIMED for %s: %s "%s"' % (mine, r['type'] or '-', r['name']))
        return clash
    return with_lock(work)


def release(mine, args):
    def work():
        rows = read_claims()
        keep, gone = [], []
        for r in rows:
            hit = r['batch'] == mine and any((typ and r.get('type') == typ) or (name and r.get('key') == N.keyof(name))
                                             for typ, name in args)
            (gone if hit else keep).append(r)
        if gone:
            rewrite_claims(keep)
        for r in gone:
            print('released %s %s "%s"' % (r['batch'], r.get('type') or '-', r.get('name') or ''))
        if not gone:
            print('no claim of %s matched' % mine)
        return 0
    return with_lock(work)


# ---------------------------------------------------------------------------------------------------- main
def main(argv):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    args, batch, mine, rel, limit, exact_only, list_claims = [], None, None, None, 8, False, False
    i = 0
    while i < len(argv):
        a = argv[i]
        if a in ('--batch', '--mine', '--release') and i + 1 < len(argv):
            v = argv[i + 1].upper()
            if a == '--batch':
                batch = v
            elif a == '--mine':
                mine = v
            else:
                rel = v
            i += 2
            continue
        if a == '--all':
            limit = None
        elif a == '--exact':
            exact_only = True
        elif a == '--claims':
            list_claims = True
        elif a in ('-h', '--help'):
            print(__doc__)
            return 0
        else:
            args.append(a)
        i += 1
    if list_claims:
        rows = read_claims()
        sel = [r for r in rows if not args or r['batch'] in [x.upper() for x in args]]
        for r in sel:
            print('%s\t%s\t%s\t%s' % (r['batch'], r.get('type') or '-', r.get('name') or '', r.get('when') or ''))
        print('%d claim(s)%s' % (len(sel), '' if not args else ' of ' + ' '.join(args)))
        return 0
    if rel:
        if not args:
            print(__doc__)
            return 2
        return release(rel, [parse_arg(a) for a in args])
    if not args and not batch:
        print(__doc__)
        return 2
    if N.etree is None:
        print('lxml is missing: python -m pip install lxml')
        return 2
    if not os.path.exists(hz_r11.NAMES):
        print('%s is missing: run python -B build_names_r16.py' % hz_r11.NAMES)
        return 2
    for c in (batch, mine):
        if c:
            st = code_state(c)
            if st != 'registered':
                print('REFUSED: batch code %s - %s' % (c, st))
                return 2
    ix, batches = build_index(skip=batch or mine)
    clash = 0
    if batch:
        NS.STAGING = hz_r16.PROBE_DIR if batch == hz_r16.PROBE_CODE else hz_r16.STAGING16
        clash += N.batch_mode(ix, batch, batches, limit, exact_only)
    to_claim = []
    for a in args:
        typ, name = parse_arg(a)
        c = N.query(ix, a, limit, exact_only)
        pl = planned_lines(name, typ, mine)
        for line in pl:
            print(line)
        if c:
            clash += 1
        elif pl and mine:
            clash += 1
            print('  NOT CLAIMED: the plan gives this name / Type to another batch')
        elif mine and (typ or name):
            to_claim.append((typ, name))
    if mine and to_claim:
        clash += claim(mine, to_claim)
    for p in ix.unread:
        print('NOTE: could not read %s just now (being written?) - run again' % p)
    for n in NOTES + r16_as_r11.NOTES:
        print(n)
    print('(round 16: %d live rows, %d claims, %d planned technologies; cut-off: nothing before live column %d)' % (
        sum(1 for r in ix.recs if r[4] == 'live'), len(read_claims()), len(hz_r16.load_tech_plan()[0]),
        hz_r16.FIRST_COLUMN))
    return 1 if clash else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
