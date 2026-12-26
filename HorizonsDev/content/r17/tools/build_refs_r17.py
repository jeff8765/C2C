# -*- coding: utf-8 -*-
"""Round 17's reference cache of the game AS INSTALLED (rounds 1-16 + the raise): content\\r17\\tools\\hz_refs_r17.json.

    python -B content\\r17\\tools\\build_refs_r17.py      (1-2 min, one core; reads the live game only)

HZ\\tools\\build_refs.py's main() imported read-only and run with HZ_EXCLUDE cleared, HZ_REFS_OUT pointing here and the
cost view completed with the technologies of rounds 8, 11, 12, 14 and 15 (HZ\\tools\\hz_r14.patch_cost_view adds round
14's once the installed tech module names them). Never writes HZ\\tools\\hz_refs*.json.
"""
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(HERE))), 'tools')
OUT = os.path.join(HERE, 'hz_refs_r17.json')
os.environ['HZ_EXCLUDE'] = ''
os.environ['HZ_REFS_OUT'] = OUT
sys.path.insert(0, TOOLS)
import hz_r9  # noqa: E402
import hz_r7  # noqa: E402
hz_r9.patch_cost_view(hz_r7)
import hz_r11  # noqa: E402
hz_r11.patch_cost_view(hz_r7)
import hz_r12  # noqa: E402
hz_r12.patch_cost_view(hz_r7)
import hz_r14  # noqa: E402   (HZ\tools\hz_r14.py)
hz_r14.patch_cost_view(hz_r7)
import hz_r15  # noqa: E402   (HZ/tools/hz_r15.py: round 15's technologies, live)
hz_r15.patch_cost_view(hz_r7)
import build_refs  # noqa: E402

if __name__ == '__main__':
    build_refs.main()
    print('wrote %s' % OUT)
