"""Round 16's hooks in art/build_art.py (r16-census, Stage B preparation 2026-12-07): the six batches of the round-16 unit
(tools/hz_r16.UNIT; SP is pictures only and never staged - its painter writes the masters of the other batches into
art/out/r16_<b>/<mode>/<id>.png), their request tables (staging/<B>/art_<B>.tsv or staging/<B>/_work/art_<B>.tsv),
status / render / promote --r16, --no-r16. No new picture kind and no technology. ST's buttons: First Field's id is a
Type (its own art define, round 13's own_building_defines - no second define); the six shared ids are no Type and are
packed as buttons (Art/Interface/Buttons/Horizons/<id>.dds) like round 15's LK ids. MF's models are NOT the art
build's: integrate carries staging/MF/Assets/art (round 6's path). Event pictures of SF are the kind "event"
(256 x 256); promote --r16 checks their size as --r15 does. See patchkit.py."""
import sys
import patchkit

MARK = 'R16_BATCHES = _r16_batches()'
EDITS = [
    # 1. the docstring
    ("packed as opaque DXT1 to Art/Interface/Screens/Horizons/<id>.dds (the batch's own art define names it).\n",
     "packed as opaque DXT1 to Art/Interface/Screens/Horizons/<id>.dds (the batch's own art define names it).\n"
     "Round 16 \"sunward\" (r16-census; content/r16/INSTALL_R16.md): status / render / promote --r16 (masters\n"
     "art/out/r16_<b>/<mode>/), the six codes of tools/hz_r16.UNIT, tables in staging/<B>/ or staging/<B>/_work/art_<B>.tsv;\n"
     "--no-r16 / HZ_NO_R16=1 leaves the round out. No new kind; MF's models are carried by integrate, not packed here.\n"),
    # 2. the registry
    ("def r15_wanted():\n    return r14_wanted() and '--no-r15' not in sys.argv and os.environ.get('HZ_NO_R15') != '1'\n",
     "def r15_wanted():\n    return r14_wanted() and '--no-r15' not in sys.argv and os.environ.get('HZ_NO_R15') != '1'\n\n\n"
     "# round 16 \"sunward\" (r16-census): the six codes of the install unit (tools/hz_r16.UNIT)\n"
     "def _r16_batches():\n"
     "    import importlib.util               # by path: content/r16/tools has an hz_r16 of its own\n"
     "    try:\n"
     "        sp = importlib.util.spec_from_file_location('hz_r16_tools', os.path.join(S, 'tools', 'hz_r16.py'))\n"
     "        hz_r16 = importlib.util.module_from_spec(sp)\n"
     "        sp.loader.exec_module(hz_r16)\n"
     "    except (SystemExit, ImportError, OSError):\n"
     "        return ()\n"
     "    return tuple(hz_r16.UNIT)\n\n\n"
     "R16_BATCHES = _r16_batches()\n\n\n"
     "def r16_wanted():\n"
     "    return r15_wanted() and '--no-r16' not in sys.argv and os.environ.get('HZ_NO_R16') != '1'\n"),
    # 3. the manifest
    ("    if r15_wanted():\n        for batch in R15_BATCHES:\n            items.extend(load_r6_batch(batch, r7=True, r8=True, r9=True))\n",
     "    if r15_wanted():\n        for batch in R15_BATCHES:\n            items.extend(load_r6_batch(batch, r7=True, r8=True, r9=True))\n"
     "    # ---- round 16 \"sunward\" (2026-12-07): the same (unless --no-r16 / HZ_NO_R16=1); tables at the batch root or in _work\n"
     "    if r16_wanted():\n"
     "        for batch in R16_BATCHES:\n"
     "            items.extend(load_r6_batch(batch, r7=True, r8=True, r9=True))\n"),
    ("    if (batch in R14_BATCHES or batch in R15_BATCHES) and not os.path.isfile(p):   # rounds 14, 15: tables in _work\n",
     "    if (batch in R14_BATCHES or batch in R15_BATCHES or batch in R16_BATCHES) and not os.path.isfile(p):   # rounds 14-16: _work\n"),
    # 4. status / render / promote --r16
    ("        return cmd_status_r6(argv, R15_BATCHES, R8_MODES + R15_MODES, 'round 15')\n",
     "        return cmd_status_r6(argv, R15_BATCHES, R8_MODES + R15_MODES, 'round 15')\n"
     "    if '--r16' in argv:             # round 16 (r16-census): the request tables of the round-16 unit\n"
     "        return cmd_status_r6(argv, R16_BATCHES, R8_MODES, 'round 16')\n"),
    ("                                                       (set(R15_BATCHES) if '--r15' in argv else None))))))  # rounds 12-15\n",
     "                                                       (set(R15_BATCHES) if '--r15' in argv else\n"
     "                                                        (set(R16_BATCHES) if '--r16' in argv else None)))))))  # rounds 12-16\n"),
    ("    rnd = 'r15' if '--r15' in argv else ('r14' if '--r14' in argv else",
     "    # round 16 (r16-census): promote --r16 (masters art/out/r16_<b>/<mode>/<id>.png; event pictures 256 x 256 as round 15)\n"
     "    rnd = 'r16' if '--r16' in argv else 'r15' if '--r15' in argv else ('r14' if '--r14' in argv else"),
    ("    items = [it for it in load_manifest() if it.get('batch') in {'r15': R15_BATCHES, 'r14': R14_BATCHES, 'r13': R13_BATCHES,\n",
     "    items = [it for it in load_manifest() if it.get('batch') in {'r16': R16_BATCHES, 'r15': R15_BATCHES, 'r14': R14_BATCHES,\n"
     "                                                                 'r13': R13_BATCHES,\n"),
    ("    if rnd == 'r15':\n        size.update({'event': (256, 256), 'plate': (512, 512)})   # what pack asserts\n",
     "    if rnd == 'r15':\n        size.update({'event': (256, 256), 'plate': (512, 512)})   # what pack asserts\n"
     "    if rnd == 'r16':\n        size.update({'event': (256, 256)})                         # round 16: what pack asserts\n"),
    # 5. stand-ins and the carried-batch filter of pack
    ("STANDIN_BATCHES = R8_BATCHES + R9_BATCHES + R11_BATCHES + R12_BATCHES + R13_BATCHES + R14_BATCHES + R15_BATCHES   # 11-15\n",
     "STANDIN_BATCHES = R8_BATCHES + R9_BATCHES + R11_BATCHES + R12_BATCHES + R13_BATCHES + R14_BATCHES + R15_BATCHES + \\\n"
     "    R16_BATCHES   # rounds 11-16\n"),
    ("    items = [it for it in items if it.get('batch') not in R15_BATCHES or c15.get(it['batch'])]\n",
     "    items = [it for it in items if it.get('batch') not in R15_BATCHES or c15.get(it['batch'])]\n"
     "    # round 16: the same for round 16's batches (each carries a module or text file of its own)\n"
     "    c16 = dict((b, _c14(b)) for b in set(it.get('batch') for it in items) if b in R16_BATCHES)\n"
     "    items = [it for it in items if it.get('batch') not in R16_BATCHES or c16.get(it['batch'])]\n"),
]

if __name__ == '__main__':
    sys.exit(patchkit.run('art/build_art.py', MARK, EDITS, sys.argv[1:]))
