"""Round 17's hooks in art/build_art.py (r17-tools, Stage B 2026-12-19): the twelve batches of the round-17 unit
(tools/hz_r17.UNIT; FG, the guide, asks for no picture), their request tables (staging/<B>/_work/art_<B>.tsv),
status / promote --r17 (masters art/out/r17_<b>/<mode>/<id>.png, written by the painters' own modules
art/icons_r17_<b>.py - render is theirs, not build_art's), --no-r17, stand-ins, the carried-batch filter of pack.
No new picture kind and no technology. Every round-17 building's ART_DEF_<Type> is in its batch's OWN art define file
(round 13's own_building_defines: pack packs the button, writes no second define); every wonder with a splash row -
World AND National (DECISIONS_R17 16) - gets its movie define ART_DEF_MOVIE_HZ_<X> in the shared generated
Horizons_CIV4ArtDefines_Movie.xml as every round's splashes do. See patchkit.py."""
import sys
import patchkit

MARK = 'R17_BATCHES = _r17_batches()'
EDITS = [
    # 1. the docstring
    ("--no-r16 / HZ_NO_R16=1 leaves the round out. No new kind; MF's models are carried by integrate, not packed here.\n",
     "--no-r16 / HZ_NO_R16=1 leaves the round out. No new kind; MF's models are carried by integrate, not packed here.\n"
     "Round 17 \"Mosaic\" (r17-tools; content/r17/INSTALL_R17.md): status / promote --r17 (masters art/out/r17_<b>/<mode>/,\n"
     "the painters' own modules render), the twelve codes of tools/hz_r17.UNIT, tables in staging/<B>/_work/art_<B>.tsv;\n"
     "--no-r17 / HZ_NO_R17=1 leaves the round out. Buttons and splashes only; movie defines for World AND National Wonders.\n"),
    # 2. the registry
    ("def r16_wanted():\n    return r15_wanted() and '--no-r16' not in sys.argv and os.environ.get('HZ_NO_R16') != '1'\n",
     "def r16_wanted():\n    return r15_wanted() and '--no-r16' not in sys.argv and os.environ.get('HZ_NO_R16') != '1'\n\n\n"
     "# round 17 \"Mosaic\" (r17-tools): the twelve codes of the install unit (tools/hz_r17.UNIT)\n"
     "def _r17_batches():\n"
     "    import importlib.util               # by path: content/r17/tools has an hz_r17 of its own\n"
     "    try:\n"
     "        sp = importlib.util.spec_from_file_location('hz_r17_tools', os.path.join(S, 'tools', 'hz_r17.py'))\n"
     "        hz_r17 = importlib.util.module_from_spec(sp)\n"
     "        sp.loader.exec_module(hz_r17)\n"
     "    except (SystemExit, ImportError, OSError):\n"
     "        return ()\n"
     "    return tuple(hz_r17.UNIT)\n\n\n"
     "R17_BATCHES = _r17_batches()\n\n\n"
     "def r17_wanted():\n"
     "    return r16_wanted() and '--no-r17' not in sys.argv and os.environ.get('HZ_NO_R17') != '1'\n"),
    # 3. the manifest
    ("    if r16_wanted():\n        for batch in R16_BATCHES:\n            items.extend(load_r6_batch(batch, r7=True, r8=True, r9=True))\n",
     "    if r16_wanted():\n        for batch in R16_BATCHES:\n            items.extend(load_r6_batch(batch, r7=True, r8=True, r9=True))\n"
     "    # ---- round 17 \"Mosaic\" (2026-12-19): the same (unless --no-r17 / HZ_NO_R17=1); tables in _work\n"
     "    if r17_wanted():\n"
     "        for batch in R17_BATCHES:\n"
     "            items.extend(load_r6_batch(batch, r7=True, r8=True, r9=True))\n"),
    ("    if (batch in R14_BATCHES or batch in R15_BATCHES or batch in R16_BATCHES) and not os.path.isfile(p):   # rounds 14-16: _work\n",
     "    if (batch in R14_BATCHES or batch in R15_BATCHES or batch in R16_BATCHES or batch in R17_BATCHES) and \\\n"
     "            not os.path.isfile(p):   # rounds 14-17: _work\n"),
    # 4. status / promote --r17
    ("        return cmd_status_r6(argv, R16_BATCHES, R8_MODES, 'round 16')\n",
     "        return cmd_status_r6(argv, R16_BATCHES, R8_MODES, 'round 16')\n"
     "    if '--r17' in argv:             # round 17 (r17-tools): the request tables of the round-17 unit\n"
     "        return cmd_status_r6(argv, R17_BATCHES, R8_MODES, 'round 17')\n"),
    ("    rnd = 'r16' if '--r16' in argv else 'r15' if '--r15' in argv else ('r14' if '--r14' in argv else",
     "    # round 17 (r17-tools): promote --r17 (masters art/out/r17_<b>/<mode>/<id>.png: icons and splashes)\n"
     "    rnd = 'r17' if '--r17' in argv else 'r16' if '--r16' in argv else 'r15' if '--r15' in argv else ('r14' if '--r14' in argv else"),
    ("    items = [it for it in load_manifest() if it.get('batch') in {'r16': R16_BATCHES, 'r15': R15_BATCHES, 'r14': R14_BATCHES,\n",
     "    items = [it for it in load_manifest() if it.get('batch') in {'r17': R17_BATCHES, 'r16': R16_BATCHES, 'r15': R15_BATCHES,\n"
     "                                                                 'r14': R14_BATCHES,\n"),
    # 5. stand-ins and the carried-batch filter of pack
    ("STANDIN_BATCHES = R8_BATCHES + R9_BATCHES + R11_BATCHES + R12_BATCHES + R13_BATCHES + R14_BATCHES + R15_BATCHES + \\\n"
     "    R16_BATCHES   # rounds 11-16\n",
     "STANDIN_BATCHES = R8_BATCHES + R9_BATCHES + R11_BATCHES + R12_BATCHES + R13_BATCHES + R14_BATCHES + R15_BATCHES + \\\n"
     "    R16_BATCHES + R17_BATCHES   # rounds 11-17\n"),
    ("    items = [it for it in items if it.get('batch') not in R16_BATCHES or c16.get(it['batch'])]\n",
     "    items = [it for it in items if it.get('batch') not in R16_BATCHES or c16.get(it['batch'])]\n"
     "    # round 17: the same for round 17's batches (each carries a module or text file of its own)\n"
     "    c17 = dict((b, _c14(b)) for b in set(it.get('batch') for it in items) if b in R17_BATCHES)\n"
     "    items = [it for it in items if it.get('batch') not in R17_BATCHES or c17.get(it['batch'])]\n"),
]

if __name__ == '__main__':
    sys.exit(patchkit.run('art/build_art.py', MARK, EDITS, sys.argv[1:], bak_suffix='.bak_r17'))
