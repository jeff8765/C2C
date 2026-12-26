# -*- coding: utf-8 -*-
"""Name search for round 13 (tools, 2026-12-05): is a display name or a Type already taken?

    python tools\\names_r13.py "Mammoth Steppe" [more names or Types ...]
    python tools\\names_r13.py BUILDING_HZ_DOGGER_BANK="Dogger Bank"   (a Type and its name: the same Type is no clash)
    python tools\\names_r13.py --mine FD BUILDING_HZ_X="Ice Road"       (ignore what FD itself has staged)
    python tools\\names_r13.py --batch FD        every name and Type staged in HZ\\staging\\FD against everything else
    options: --all    every near match (default: the 8 best per query);   --exact   exact matches only

Round 11's search (tools\\names_r11.py) with round 13's facts (tools\\r13_as_r11.py):
  content\\r11\\names_existing_r11.tsv  every Type and display name of the game AS INSTALLED (rebuilt 2026-12-02 after the
                   round-12 install - it holds round 12; rebuild after any install: python tools\\build_names_r9.py --out
                   content\\r11\\names_existing_r11.tsv)
  HZ\\staging\\<B> for every batch of content\\r13\\BATCHES_R13.tsv that is not "dropped"
  city names:      every TXT_KEY_CITY_NAME_* text of the installed game
Also (round 13): the census list content\\r13\\research\\candidate_names_r13.tsv (52 candidate names with the live items
and texts that use a near word - CENSUS_R13 B). A query equal to a candidate prints those live items as CENSUS lines:
not a clash by itself, but the author must say why the new item is not a duplicate (e.g. "Beringia" against the
installed Bering Strait Crossing).
Exit code: 1 on an EXACT display-name clash or a Type that exists already (live or staged by another batch); 2 on bad
usage; else 0.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import r13_as_r11   # noqa: E402,F401  (hz_r11 now carries round 13's registry and cut-off)
import hz_r11       # noqa: E402
import hz_r13       # noqa: E402
import names_r11    # noqa: E402

CENSUS = os.path.join(hz_r13.R13_DIR, 'research', 'candidate_names_r13.tsv')


def norm(s):
    s = re.sub(r'<[^>]*>', '', s or '').strip().lower()
    s = re.sub(r'^the\s+', '', s)
    return re.sub(r'[^a-z0-9]+', '', s)


def main(argv):
    rc = names_r11.main(argv)
    qs = [a.split('=', 1)[1].strip('"') if '=' in a else a for a in argv if not a.startswith('--')]
    rows = hz_r11.read_tsv(CENSUS) or []
    for q in qs:
        if q.upper() == q and '_' in q:
            continue                    # a Type: judged above
        for r in rows:
            if norm(r.get('candidate')) == norm(q) and ((r.get('items') or '').strip() or (r.get('text_keys') or '').strip()):
                print('CENSUS: "%s" - near live items: %s; texts using it: %s (%s)' % (
                    q, (r.get('items') or '-').strip()[:300], (r.get('n_text') or '0').strip(), os.path.relpath(CENSUS, hz_r11.HZ)))
    if not os.path.isfile(CENSUS):
        print('NOTE: %s is missing - the census list was not checked' % CENSUS)
    print('(round 13: registry %s, cut-off column %d, no technologies of its own)' % (
        os.path.relpath(hz_r13.REGISTRY, hz_r11.HZ), hz_r11.CUTOFF))
    return rc


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
