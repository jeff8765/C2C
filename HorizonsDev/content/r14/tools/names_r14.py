# -*- coding: utf-8 -*-
"""Name search and name CLAIMS for round 14 (r14-tools, 2026-12-05): is a display name or a Type already taken?

    python names_r14.py "Armillary Workshop" [more names or Types ...]       search only
    python names_r14.py BUILDING_HZ_ARMILLARY_WORKSHOP="Armillary Workshop"  a Type and its name (same Type = no clash)
    python names_r14.py --mine ZI BUILDING_HZ_X="Armillary Workshop" ...     search, ignore ZI's own staged files and
                                     claims, and CLAIM every free query for ZI (claims_r14.tsv)
    python names_r14.py --batch ZI          every name and Type staged in content\\r14\\staging\\ZI against everything else
    python names_r14.py --release ZI "Armillary Workshop" | TYPE ...         drop ZI's claim(s) of these
    python names_r14.py --claims [ZI]       list the claims (of one batch)
    options: --all  every near match (default: the 8 best per query);  --exact  exact matches only

Searched (case- and punctuation-insensitive; a leading "The" and markup ignored) - round 8's search
(content\\r8\\research\\coordinator\\names_r8.py, imported read-only) over:
  live      content\\r14\\tools\\names_existing_r14.tsv: every Type and display name of the game AS INSTALLED (rounds
            1-12, all kinds, dead and not-loaded rows too; python build_names_r14.py rebuilds it) + every core / module
            city name (TXT_KEY_CITY_NAME_*)
  staged    round 13's batches in HZ\\staging (DT DM FD DX YA - installed before round 14) and every round-14 batch in
            content\\r14\\staging\\<B> (display names of the GameText files, Types of the module files)
  claims    content\\r14\\tools\\claims_r14.tsv: names and Types claimed by round-14 authors (--mine), not yet staged
  plan      the round-14 technologies of content\\r14\\plan\\techs_r14.tsv (when it exists)
PLANNED lines (not a clash): the picks of plan\\wonders_r14.tsv / infill_r14.tsv / civics_r14.tsv of ANOTHER batch
(DECISIONS_R14 10: thread wonders win - a thread that takes a Part III row says so in plan\\wonders_taken_by_threads.tsv).
Exit code: 1 on an EXACT clash (display name or Type), 2 on bad usage, else 0. A query that clashes is never claimed.
Claims are written under a lock file (claims_r14.tsv.lock): 15 authors may claim at the same moment.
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
import r14_as_r11   # noqa: E402  (hz_r11 carries round 14's facts)
import hz_r11       # noqa: E402
import hz_r14       # noqa: E402

sys.path.insert(0, os.path.join(hz_r14.HZ, 'content', 'r8', 'research', 'coordinator'))
import names_r8 as N  # noqa: E402   (round 8's search; imports tools\hz_r8.py, which only reads)

NS = types.SimpleNamespace(NAMES=hz_r11.NAMES, STAGING=hz_r14.STAGING14, R8_BATCHES=[])
N.hz_r8 = NS
CLAIM_FIELDS = ['batch', 'type', 'name', 'key', 'when']
NOTES = []


# ---------------------------------------------------------------------------------------------------- claims file
def read_claims():
    rows = hz_r14.read_tsv(hz_r14.CLAIMS) or []
    return [r for r in rows if r.get('batch')]


def with_lock(fn):
    lock = hz_r14.CLAIMS + '.lock'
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
    new = not os.path.isfile(hz_r14.CLAIMS)
    with io.open(hz_r14.CLAIMS, 'a', encoding='utf-8', newline='') as f:
        if new:
            f.write('\t'.join(CLAIM_FIELDS) + '\n')
        for r in rows:
            f.write(_row(r))
        f.flush()
        os.fsync(f.fileno())


def rewrite_claims(rows):
    tmp = hz_r14.CLAIMS + '.%d.tmp' % os.getpid()
    with io.open(tmp, 'w', encoding='utf-8', newline='') as f:
        f.write('\t'.join(CLAIM_FIELDS) + '\n')
        for r in rows:
            f.write(_row(r))
    os.replace(tmp, hz_r14.CLAIMS)


# ---------------------------------------------------------------------------------------------------- the index
def sources(include_probe=False):
    """[(code, staging root)]: round 13 in HZ\\staging, round 14 in content\\r14\\staging (+ the probe)"""
    out = [(c, hz_r14.STAGING13) for c in hz_r14.r13_codes()]
    out += [(c, hz_r14.STAGING14) for c in hz_r14.codes()]
    if include_probe:
        out.append((hz_r14.PROBE_CODE, hz_r14.PROBE_DIR))
    return out


def load_staged(ix, skip=None, include_probe=False):
    batches = {}
    for code, root in sources(include_probe):
        if not os.path.isdir(os.path.join(root, code)):
            continue
        NS.STAGING = root
        entries, texts, unread = N.staged_batch(code)
        ix.unread.extend(unread)
        batches[code] = (entries, texts)
        if code != skip:
            N.add_batch(ix, code, entries, texts)
    NS.STAGING = hz_r14.STAGING14
    return batches


def load_claims(ix, skip=None):
    for r in read_claims():
        if r['batch'] == skip:
            continue
        ix.add(r.get('name') or '', 'claim', r.get('type') or '', 'claim', r['batch'], 'claims_r14.tsv')


def load_plan(ix):
    techs, src = hz_r14.load_tech_plan()
    for t, p in techs.items():
        ix.add(p['name'], 'tech', t, 'plan', 'round-14 tech plan %s' % p['thread'])
    for key, eng, fn in hz_r11.load_city_names():
        ix.add(eng, 'city-name', key[len('TXT_KEY_'):], 'live', 'city %s' % fn, '')


def build_index(skip=None):
    """(Index, staged batches) - also used by validate_r14.py (R11-NAME) in place of names_r11.build_index"""
    ix = N.Index()
    N.load_live(ix)
    load_plan(ix)
    batches = load_staged(ix, skip=skip, include_probe=(skip == hz_r14.PROBE_CODE))
    load_claims(ix, skip=skip)
    return ix, batches


# ---------------------------------------------------------------------------------------------------- codes
def code_state(c):
    """'registered' | 'free' (decision 8: unused two capital letters; BATCHES_R14.tsv lacks it) | reason it is refused"""
    if not re.match(r'^[A-Z]{2}$', c or ''):
        return 'not two capital letters'
    if c in hz_r14.load_registry()[0]:
        return 'registered'
    if c in hz_r11.installed_codes() or c in hz_r14.r13_codes():
        return 'used by an earlier round'
    if os.path.isdir(os.path.join(hz_r14.STAGING13, c)):
        return 'a folder name in HZ\\staging (DECISIONS_R14 8)'
    pb = hz_r14.read_tsv(os.path.join(hz_r14.R14, 'research', 'pack_batches_r14.tsv')) or []
    if any((r.get('batch') or '').upper() == c for r in pb):
        return 'in research\\pack_batches_r14.tsv (DECISIONS_R14 8)'
    if os.path.isfile(hz_r14.REGISTRY):
        return 'not in BATCHES_R14.tsv'
    return 'free'


def parse_arg(a):
    if '=' in a and N.IDENT.match(a.split('=', 1)[0].strip()):
        t, n = [x.strip() for x in a.split('=', 1)]
        return t, n.strip('"')
    if N.IDENT.match(a.strip()):
        return a.strip(), ''
    return '', a.strip()


def planned_lines(name, mine):
    k = N.keyof(name)
    out = []
    for code, kind, typ, nm, tech, slot, fn in hz_r14.plan_rows():
        if k and N.keyof(nm) == k and code != mine:
            out.append('  PLANNED   %-8s "%s" of batch %s (plan\\%s%s, %s) - not a clash; DECISIONS_R14 10 says who keeps it'
                       % (kind, nm, code, fn, (' ' + slot) if slot else '', tech or '-'))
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
        print('%s is missing: run python build_names_r14.py' % hz_r11.NAMES)
        return 2
    for c in (batch, mine):
        if c:
            st = code_state(c)
            if st == 'free':
                NOTES.append('NOTE: %s is not registered yet (content\\r14\\BATCHES_R14.tsv does not exist): accepted as a '
                             'free code (DECISIONS_R14 8)' % c)
            elif st != 'registered':
                print('REFUSED: batch code %s - %s' % (c, st))
                return 2
    ix, batches = build_index(skip=batch or mine)
    clash = 0
    if batch:
        NS.STAGING = hz_r14.PROBE_DIR if batch == hz_r14.PROBE_CODE else hz_r14.STAGING14
        clash += N.batch_mode(ix, batch, batches, limit, exact_only)
    to_claim = []
    for a in args:
        typ, name = parse_arg(a)
        c = N.query(ix, a, limit, exact_only)
        if name:
            for line in planned_lines(name, mine):
                print(line)
        if c:
            clash += 1
        elif mine and (typ or name):
            to_claim.append((typ, name))
    if mine and to_claim:
        clash += claim(mine, to_claim)
    for p in ix.unread:
        print('NOTE: could not read %s just now (being written?) - run again' % p)
    for n in NOTES + r14_as_r11.NOTES:
        print(n)
    print('(round 14: %d live rows, %d claims, %d planned technologies; cut-off: nothing before column %d)' % (
        sum(1 for r in ix.recs if r[4] == 'live'), len(read_claims()), len(hz_r14.load_tech_plan()[0]),
        hz_r14.FIRST_COLUMN))
    return 1 if clash else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
