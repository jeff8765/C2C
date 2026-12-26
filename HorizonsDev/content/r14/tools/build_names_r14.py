# -*- coding: utf-8 -*-
"""Round 14's names registry of the game AS INSTALLED: content\\r14\\tools\\names_existing_r14.tsv.

    python content\\r14\\tools\\build_names_r14.py      (about a minute)

HZ\\tools\\build_names_r9.py imported read-only and run with --out here (columns kind type name source hz_batch
tech_era state tech bclass dead). Rebuild after the round-13 install.
"""
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(HERE))), 'tools')
OUT = os.path.join(HERE, 'names_existing_r14.tsv')
sys.path.insert(0, TOOLS)
import build_names_r9  # noqa: E402

if __name__ == '__main__':
    sys.exit(build_names_r9.main(['--out', OUT]))
