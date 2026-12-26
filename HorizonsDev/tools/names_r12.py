# -*- coding: utf-8 -*-
"""Name search for round 12 (r12-tools, 2026-12-01): is a display name or a Type already taken?

    python tools\\names_r12.py "Kiel Canal" [more names or Types ...]
    python tools\\names_r12.py BUILDING_HZ_KIEL_CANAL="Kiel Canal"   (a Type and its name: the same Type is no clash)
    python tools\\names_r12.py --mine KB BUILDING_HZ_X="Water Board"   (ignore what KB itself has staged)
    python tools\\names_r12.py --batch KB        every name and Type staged in HZ\\staging\\KB against everything else
    options: --all    every near match (default: the 8 best per query);   --exact   exact matches only

Round 11's search (tools\\names_r11.py -> round 8's names_r8.py) with round 12's facts (tools\\r12_as_r11.py):
  content\\r11\\names_existing_r11.tsv  every Type and display name of the game AS INSTALLED - rounds 1-11 since the
                   round-11 install (rebuild after any install: python tools\\build_names_r9.py --out
                   content\\r11\\names_existing_r11.tsv)
  HZ\\staging\\<B> for every batch of content\\r12\\BATCHES_R12.tsv that is not "dropped" (display names of the GameText
                   files, Types of the module files)
  planned:         the round-12 technologies of content\\r12\\plan\\techs.tsv
  city names:      every TXT_KEY_CITY_NAME_* text of the installed game
Also checked here (round 12): the no-duplicates list content\\r12\\research\\earthworks_buildings.tsv (146 live canals,
dams, dikes, bridges ...; DECISIONS_R12 6) - a query equal to one of its names is a clash ("ties to the live wonder").
Exit code: 1 on an EXACT display-name clash or a Type that exists already (live or staged by another batch); 2 on bad
usage; else 0.
"""
import io
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import r12_as_r11   # noqa: E402,F401  (hz_r11 now carries round 12's registry, plan and cut-off)
import hz_r11       # noqa: E402
import hz_r12       # noqa: E402
import names_r11    # noqa: E402

NODUP = os.path.join(hz_r12.R12_DIR, 'research', 'earthworks_buildings.tsv')


def norm(s):
    s = re.sub(r'<[^>]*>', '', s or '').strip().lower()
    s = re.sub(r'^the\s+', '', s)
    return re.sub(r'[^a-z0-9]+', '', s)


def nodup_rows():
    """[(normalised name, Type, name)] of the no-duplicates list (any column holding a name / Type)."""
    out = []
    for r in hz_r11.read_tsv(NODUP) or []:
        t = r.get('type') or r.get('Type') or ''
        n = r.get('name') or r.get('english') or r.get('English') or ''
        if n:
            out.append((norm(n), t, n))
    return out


def main(argv):
    rc = names_r11.main(argv)
    qs = [a.split('=', 1)[1].strip('"') if '=' in a else a for a in argv if not a.startswith('--')]
    nd = nodup_rows()
    hit = 0
    for q in qs:
        if q.upper() == q and '_' in q:
            continue                    # a Type: judged above
        for n, t, name in nd:
            if n and n == norm(q):
                print('NO-DUPLICATES: "%s" is %s on the earthworks list (%s) - tie the work to the live wonder instead '
                      '(DECISIONS_R12 6)' % (q, t or 'a live work', os.path.relpath(NODUP, hz_r11.HZ)))
                hit = 1
    if not os.path.isfile(NODUP):
        print('NOTE: %s is missing - the no-duplicates list was not checked' % NODUP)
    print('(round 12: registry %s, %d technologies of the plan, cut-off column %d)' % (
        os.path.relpath(hz_r12.REGISTRY, hz_r11.HZ), len(hz_r11.load_tech_plan()[0]), hz_r11.CUTOFF))
    return 1 if (rc == 1 or hit) else rc


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
