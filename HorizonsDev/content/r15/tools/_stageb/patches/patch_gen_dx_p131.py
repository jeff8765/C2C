"""Patch 13.1 prerequisite (r14-tools, 2026-12-06): tools/gen_dx.py (round 13's guide pages, batch DX) learns the
overlay colour COLOR_MAGENTA. Patch 13.1's HzDeepTimeData.py paints 'freeze' and 'seaice+' COLOR_MAGENTA (was
COLOR_WHITE); without a word the assembly stops at "round 13 guide pages": "overlay colour COLOR_MAGENTA has no word"
(sandbox dry run 14:03, p131\\sbx_asm.log of that run). The word and its place in the key (after white) are r14-tools'
proposal - round 13 owns the guide text. Consequence: DX's GameText changes too (a sixth file).
    python -B patch_gen_dx_p131.py check|apply|revert [--root <HZ>] [--go-p131]   (backup tools/gen_dx.py.bak_p131)
See patchkit.py."""
import sys
import patchkit

MARK = "'COLOR_MAGENTA': 'magenta'"
EDITS = [
    ("'COLOR_YELLOW': 'yellow', 'COLOR_CYAN': 'cyan'}\n",
     "'COLOR_YELLOW': 'yellow', 'COLOR_CYAN': 'cyan',\n"
     "              'COLOR_MAGENTA': 'magenta'}     # patch 13.1: freeze / sea ice forming (HzDeepTimeData OVERLAY_COLORS)\n"),
    ("    order = [c for c in ('COLOR_BLUE', 'COLOR_WHITE', 'COLOR_GREEN', 'COLOR_YELLOW', 'COLOR_CYAN') if c in by]\n",
     "    order = [c for c in ('COLOR_BLUE', 'COLOR_WHITE', 'COLOR_MAGENTA', 'COLOR_GREEN', 'COLOR_YELLOW', 'COLOR_CYAN') if c in by]\n"),
]

if __name__ == '__main__':
    sys.exit(patchkit.run('tools/gen_dx.py', MARK, EDITS, sys.argv[1:], bak_suffix='.bak_p131', gate='--go-p131'))
