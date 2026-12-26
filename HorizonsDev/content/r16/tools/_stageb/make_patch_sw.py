# -*- coding: utf-8 -*-
"""Writes content/r16/tools/_stageb/new_tools/apply_core_patch_sw.py from the installed tools/apply_core_patch_lv.py
(round 15) - the same rules, fence name "sunward", payload staging/SW/_work/blocks_SW.md, placed after round 15's
"voyages" blocks (r16-census, Stage B preparation 2026-12-07). Reads the live tool, writes only under content/r16.

    python -B make_patch_sw.py

Step 1 renames every round-15 name (LV -> SW, HzVoyages -> HzSunward, the fence name); step 2 fixes the few lines that
must say something else (docstring, STAY_AFTER gains 'voyages', the three wrappers); every count is checked.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..'))
SRC = os.path.join(HZ, 'tools', 'apply_core_patch_lv.py')
DST = os.path.join(HERE, 'new_tools', 'apply_core_patch_sw.py')

WORDS = [(r'blocks_LV', 'blocks_SW'), (r'tools/apply_core_patch_lv\.py (check|apply|revert)', r'tools/apply_core_patch_sw.py \1'),
         (r'\bLV\b', 'SW'), (r'HzVoyages', 'HzSunward'), (r'hzVoyages', 'hzSunward'), (r'horizons-voyages', 'horizons-sunward'),
         (r'"voyages"', '"sunward"'), (r"TAG = 'voyages'", "TAG = 'sunward'")]
EXACT = [
    ('Installer helper for batch SW (round 15 "The Long Voyages", HzSunward.py)',
     'Installer helper for batch SW (round 16 "sunward", HzSunward.py)'),
    ("A tools-side core-patch script (r14-tools, round 15 Stage B, 2026-12-06; tools/hz_r15.TOOL_PATCHES['SW']), made from\n"
     "round 13's tools/apply_core_patch_dt.py by content/r15/tools/_stageb/make_patch_lv.py (same rules, fence name\n"
     "\"sunward\", no History-tab part).",
     "A tools-side core-patch script (r16-census, round 16 Stage B preparation, 2026-12-07; tools/hz_r16.TOOL_PATCHES['SW']),\n"
     "made from round 15's tools/apply_core_patch_lv.py by content/r16/tools/_stageb/make_patch_sw.py (same rules, fence\n"
     "name \"sunward\", placed after round 15's voyages blocks)."),
    ("                        (hzSunwardPulse, hzSunwardStory and their failure helper), appended to",
     "                        (hzSunwardPulse, hzSunwardStory, hzSunwardGiveMass and their failure helper), appended to"),
    ("                        blocks (crescendo, firmament, grandeur, worldwright, deeptime) and before TX's / AY's - the file\n"
     "                        then ends \"... DA, BA, LG, KP, DT, SW, TX, AY\" whichever script ran first; and exactly one",
     "                        blocks and round 15's (crescendo, firmament, grandeur, worldwright, deeptime, voyages) and\n"
     "                        before TX's / AY's - the file then ends \"... DT, LV, SW, TX, AY\"; and exactly one"),
    ("                        there (JK's, KP's, DT's) - i.e. directly after `<!-- horizons-deeptime end -->`.",
     "                        there (JK's, KP's, DT's, LV's) - i.e. directly after the voyages block's end line."),
    ("STAY_AFTER = ('crescendo', 'firmament', 'grandeur', 'worldwright', 'deeptime')",
     "STAY_AFTER = ('crescendo', 'firmament', 'grandeur', 'worldwright', 'deeptime', 'voyages')   # round 16: after LV"),
]


def main():
    s = open(SRC, encoding='utf-8').read()
    for pat, rep in WORDS:
        s = re.sub(pat, rep, s)
    for a, b in EXACT:
        c = s.count(a)
        if c != 1:
            raise SystemExit('make_patch_sw: %r found %d times - the live apply_core_patch_lv.py changed' % (a[:70], c))
        s = s.replace(a, b)
    left = re.findall(r'round 15 "|r14-tools|hz_r15', s)
    if left:
        raise SystemExit('make_patch_sw: names of round 15 left over: %s' % ', '.join(left))
    compile(s, DST, 'exec')
    os.makedirs(os.path.dirname(DST), exist_ok=True)
    open(DST, 'w', encoding='utf-8', newline='\n').write(s)
    print('written %s (%d lines)' % (DST, s.count('\n')))
    return 0


if __name__ == '__main__':
    sys.exit(main())
