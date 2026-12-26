# -*- coding: utf-8 -*-
"""Name search for round 11: is a display name or a Type already taken?

    python tools\\names_r11.py "Census Office" [more names or Types ...]
    python tools\\names_r11.py BUILDING_HZ_CENSUS_OFFICE
    python tools\\names_r11.py BUILDING_HZ_CENSUS_OFFICE="Census Office"   (a Type and its name: the same Type is no clash)
    python tools\\names_r11.py --mine RW BUILDING_HZ_X="Drill Yard" "Drill Yard"   (ignore what RW itself has staged)
    python tools\\names_r11.py --batch RW        every name and Type staged in HZ\\staging\\RW against everything else
    options: --all    every near match (default: the 8 best per query);   --exact   exact matches only

Searched (case- and punctuation-insensitive; a leading "The" and markup are ignored):
  content\\r11\\names_existing_r11.tsv  every Type and display name of the game AS INSTALLED (Horizons rounds 1-10, XB,
                   XR; all kinds, dead and not-loaded rows too; rebuild: python tools\\build_names_r9.py --out
                   content\\r11\\names_existing_r11.tsv)
  HZ\\staging\\<B> for every batch of content\\r11\\BATCHES_R11.tsv that is not "dropped" (read at run time; a folder that
                   does not exist yet is skipped; a code that an installed batch already uses is skipped with a NOTE):
                   display names of the GameText files and the Types of the module files (zDepend_ merge files are
                   skipped: their Types are live ones)
  planned:         the round-11 technologies of content\\r11\\TECH_PLAN_R11.tsv, else of TECH_DRAFT_R11.tsv, else none;
                   until the marker TECH_PLAN_R11.final exists also every draft row the plan lacks (must and spare)
  city names:      every TXT_KEY_CITY_NAME_* text of the installed game (core + modules; tools-B 2026-11-28: the
                   base validator refuses a core city name - batch PA's "Fasil Ghebbi"); leaders, civilizations and
                   great-person names are rows of names_existing_r11.tsv
Output: EXACT lines (a clash unless it is the same Type) and near lines (similarity, contained words).
Exit code: 1 if any EXACT display-name clash, or a Type that exists already (live or staged by another batch);
           2 on bad usage; else 0.
The search itself is round 8's (content\\r8\\research\\coordinator\\names_r8.py, imported read-only) with round 11's
files and batches put in (as tools\\names_r9.py does for round 9).
"""
import io
import os
import sys
import types

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hz_r11  # noqa: E402

sys.path.insert(0, os.path.join(hz_r11.HZ, 'content', 'r8', 'research', 'coordinator'))
import names_r8 as N  # noqa: E402   (round 8's search; imports tools\hz_r8.py, which only reads)

NOTES = []


def r11_codes():
    inst = set(hz_r11.installed_codes())
    out = []
    for c in hz_r11.r11_batches():
        if c in inst:
            NOTES.append('NOTE: registry code %s is also an INSTALLED batch (integrate.BATCHES): its staging folder is '
                         'not read as round 11 - tell the coordinator' % c)
            continue
        out.append(c)
    return out


# round 8's search reads hz_r8.NAMES / STAGING / R8_BATCHES at call time: give it round 11's
N.hz_r8 = types.SimpleNamespace(NAMES=hz_r11.NAMES, STAGING=hz_r11.STAGING, R8_BATCHES=r11_codes())


def load_plan(ix):
    techs, src = hz_r11.load_tech_plan()
    for t, p in techs.items():
        ix.add(p['name'], 'tech', t, 'plan', 'round-11 tech (%s, %s) %s' % (src, p['state'], p['thread']))
    # tools-B 2026-11-28 (DECISIONS_R11 4: names and Types in the draft are final): until the plan is final
    # (marker TECH_PLAN_R11.final) a SPARE row of the draft keeps its name too - the architect may still place it
    if not hz_r11.plan_is_final():
        for t, p in hz_r11.draft_rows().items():
            if t not in techs:
                ix.add(p['name'], 'tech', t, 'plan', 'round-11 tech (draft %s) %s' % (p['priority'], p['thread']))
    # core city names (the base validator's hz_names.json check refuses them; the registry has none)
    for key, eng, fn in hz_r11.load_city_names():
        ix.add(eng, 'city-name', key[len('TXT_KEY_'):], 'live', 'city %s' % fn, '')


N.load_plan = load_plan


def build_index(skip=None):
    """(Index, staged batches) - for other round-11 tools"""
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
    if not os.path.exists(hz_r11.NAMES):
        print('%s is missing: run python tools\\build_names_r9.py --out %s' % (hz_r11.NAMES, hz_r11.NAMES))
        return 2
    codes = N.hz_r8.R8_BATCHES
    for c in (batch, mine):
        if c and c not in codes:
            print('NOTE: %s is not an active batch of %s' % (c, hz_r11.BATCHES_TSV))
    ix, batches = build_index(skip=batch or mine)
    clash = 0
    if batch:
        clash += N.batch_mode(ix, batch, batches, limit, exact_only)
    for a in args:
        if N.query(ix, a, limit, exact_only):
            clash += 1
    for p in ix.unread:
        print('NOTE: could not read %s just now (being written?) - run again' % p)
    for n in NOTES:
        print(n)
    return 1 if clash else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
