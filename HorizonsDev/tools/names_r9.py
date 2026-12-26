# -*- coding: utf-8 -*-
"""Name search for round 9: is a display name or a Type already taken?

    python names_r9.py "Census Office" [more names or Types ...]
    python names_r9.py BUILDING_HZ_CENSUS_OFFICE
    python names_r9.py BUILDING_HZ_CENSUS_OFFICE="Census Office"     (a Type and its name: the same Type is no clash)
    python names_r9.py --batch BS          every name and Type staged in HZ\\staging\\BS against everything else
    options: --mine <B>   ignore what batch <B> itself has staged (use it for your own batch)
             --all        print every near match (default: the 8 best per query)
             --exact      exact matches only

Searched (case- and punctuation-insensitive; a leading "The" is ignored):
  content\\r9\\names_existing_r9.tsv  every Type and display name of the game as installed (rounds 1-8 of the pack
                   included), all kinds, dead and not-loaded rows too (build_names_r9.py)
  HZ\\staging\\<B> for the 13 round-9 batches BS BL BM BI BE BH BC BG BZ BR BX BY BQ (a folder that does not exist yet is
                   skipped): display names of the GameText files and the Types of the module files (zDepend_ merge
                   files are skipped: their Types are live ones)
  planned:         the eight charter Types fixed in ROUND9_GUIDE 6.6 (BUILDING_HZ_CHARTER_ACADEMY ... _FORUM)
Output: EXACT lines (a clash unless it is the same Type) and near lines (similarity, contained words).
Exit code: 1 if any EXACT display-name clash, or a Type that exists already (live or staged by another batch);
           2 on bad usage; else 0.
The search itself is round 8's (content\\r8\\research\\coordinator\\names_r8.py, imported read-only) with round 9's
files and batches put in.
"""
import io
import os
import sys
import types

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hz_r9  # noqa: E402

sys.path.insert(0, os.path.join(hz_r9.HZ, 'content', 'r8', 'research', 'coordinator'))
import names_r8 as N  # noqa: E402   (round 8's search; imports tools\hz_r8.py, which only reads)

# round 8's search reads hz_r8.NAMES / STAGING / R8_BATCHES at call time: give it round 9's
N.hz_r8 = types.SimpleNamespace(NAMES=hz_r9.NAMES, STAGING=hz_r9.STAGING, R8_BATCHES=hz_r9.R9_BATCHES)


def load_plan(ix):
    for t, (kind, name, b) in hz_r9.FIXED.items():
        ix.add(name, kind, t, 'plan', 'fixed (ROUND9_GUIDE 6.6) %s' % b)


N.load_plan = load_plan


def build_index(skip=None):
    """(Index, staged batches) - for other round-9 tools"""
    ix = N.Index()
    N.load_live(ix)
    load_plan(ix)
    batches = N.load_staged(ix, skip=skip)
    return ix, batches


def main(argv):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    args, batch, mine, limit, exact_only = [], None, None, 8, False
    i = 0
    while i < len(argv):
        a = argv[i]
        if a == '--batch' and i + 1 < len(argv):
            batch = argv[i + 1].upper()
            i += 2
            continue
        if a == '--mine' and i + 1 < len(argv):
            mine = argv[i + 1].upper()
            i += 2
            continue
        if a == '--all':
            limit = None
        elif a == '--exact':
            exact_only = True
        elif a in ('-h', '--help'):
            print(__doc__)
            return 0
        else:
            args.append(a)
        i += 1
    if not args and not batch:
        print(__doc__)
        return 2
    if N.etree is None:
        print('lxml is missing: python -m pip install lxml')
        return 2
    if not os.path.exists(hz_r9.NAMES):
        print('%s is missing: run python build_names_r9.py' % hz_r9.NAMES)
        return 2
    ix, batches = build_index(skip=batch or mine)
    clash = 0
    if batch:
        clash += N.batch_mode(ix, batch, batches, limit, exact_only)
    for a in args:
        if N.query(ix, a, limit, exact_only):
            clash += 1
    for p in ix.unread:
        print('NOTE: could not read %s just now (being written?) - run again' % p)
    return 1 if clash else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
