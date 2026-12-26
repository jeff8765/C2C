# -*- coding: utf-8 -*-
"""Round 14's reference cache of the game AS INSTALLED (rounds 1-12): content\\r14\\tools\\hz_refs_r14.json.

    python content\\r14\\tools\\build_refs_r14.py      (1-2 min, one core)

A copy of HZ\\tools\\build_refs_r11.py with another output file (never HZ\\tools\\hz_refs*.json): build_refs.main() is
imported read-only and run with HZ_EXCLUDE cleared, HZ_REFS_OUT pointing here and the frozen cost view completed with
the technologies of rounds 8, 11 and 12. Round 13 adds no technologies; its staged Types are read at validation time
from HZ\\staging. Run it again after the round-13 install (validate_r14.py says when the Horizons module is newer).
"""
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(HERE))), 'tools')
OUT = os.path.join(HERE, 'hz_refs_r14.json')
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
import build_refs  # noqa: E402

if __name__ == '__main__':
    build_refs.main()
    print('wrote %s' % OUT)
