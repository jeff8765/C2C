"""Round 17's hooks in tools/test_stage.py (r17-tools, Stage B 2026-12-19): a stage of the round-17 unit
(install --r17-unit = FP FQ FH FL FM FR FI FT FU FO FS FG) on top of the WHOLE installed round 16: mirror current; no
tech unit, no Python, no core patch; the module / text files and the pictures as the art build packs them (stand-ins
for unpainted ones with --standins, as for every round). See patchkit.py."""
import sys
import patchkit

MARK = "_sp17 = _ilu17.spec_from_file_location('hz_r17_tools'"
EDITS = [
    ("  * MF's model files (staging/MF/Assets/art) and the pictures as the art build packs them.\n",
     "  * MF's model files (staging/MF/Assets/art) and the pictures as the art build packs them.\n"
     "\n"
     "Round 17 \"Mosaic\" (r17-tools) - content/r17/INSTALL_R17.md:\n"
     "    python tools/test_stage.py install --r17-unit          (= install FP FQ FH FL FM FR FI FT FU FO FS FG)\n"
     "  * ONE unit: any round-17 batch needs all twelve; refused while the mirror HZ/staging/<B> differs from\n"
     "    content/r17/staging/<B> (content/r17/tools/_stageb/sync_staging_r17.py) or without the WHOLE round 16 installed;\n"
     "  * buildings only: module and text files, each batch's own button art defines, FG's guide pages and hints; the\n"
     "    buttons and splashes as the art build packs them (movie defines of World and National Wonders); no tech unit,\n"
     "    no Python, no core patch.\n"),
    ("_sp16.loader.exec_module(R16)\n",
     "_sp16.loader.exec_module(R16)\n"
     "import importlib.util as _ilu17     # noqa: E402  (round 17: registry; by path: content/r17/tools has an hz_r17 of its own)\n"
     "_sp17 = _ilu17.spec_from_file_location('hz_r17_tools', os.path.join(HERE, 'hz_r17.py'))\n"
     "R17 = _ilu17.module_from_spec(_sp17)\n"
     "_sp17.loader.exec_module(R17)\n"),
    ("    if not batches and not do_tech and not cf_plan:\n",
     "    # round 17 (r17-tools): the whole unit, the whole round 16 underneath, the mirror current; no tech unit\n"
     "    r17 = [b for b in batches if b in integ.R17_BATCHES]\n"
     "    if r17:\n"
     "        lack17 = integ.R17M.lacking(batches)\n"
     "        if lack17:\n"
     "            raise SystemExit('REFUSED: %s (--r17-unit names them all). Nothing was changed.' % '; '.join(lack17))\n"
     "        res17 = [b for b in r17 if b in integ.R17_DROPPED]\n"
     "        if res17:\n"
     "            raise SystemExit('REFUSED: %s reserved / dropped in content/r17/BATCHES_R17.tsv. Nothing was changed.'\n"
     "                             % ' '.join(res17))\n"
     "        mp17 = integ.R17M.mirror_problems(r17)\n"
     "        if mp17:\n"
     "            raise SystemExit('REFUSED: the round-17 mirror HZ/staging is stale (%s) - python content/r17/tools/'\n"
     "                             '_stageb/sync_staging_r17.py sync --stage-b. Nothing was changed.' % '; '.join(mp17[:3]))\n"
     "        lack16i = [b for b in integ.R16_UNIT if b not in integ.installed_batches()]\n"
     "        if lack16i:\n"
     "            raise SystemExit('REFUSED: round 17 needs round 16 in the game - not installed: %s. Nothing was changed.'\n"
     "                             % ' '.join(lack16i))\n"
     "    if not batches and not do_tech and not cf_plan:\n"),
    ("                 b in integ.R15_BATCHES or b in integ.R16_BATCHES]  # r9, r11-r16 too\n",
     "                 b in integ.R15_BATCHES or b in integ.R16_BATCHES or b in integ.R17_BATCHES]  # r9, r11-r17 too\n"),
    ("    if '--r16-unit' in flags:           # round 16: the whole unit by one flag\n",
     "    if '--r17-unit' in flags:           # round 17: the whole unit by one flag\n"
     "        args = args + [b for b in integrate_mod().R17_UNIT if b not in [a.upper() for a in args]]\n"
     "    if '--r16-unit' in flags:           # round 16: the whole unit by one flag\n"),
]

if __name__ == '__main__':
    sys.exit(patchkit.run('tools/test_stage.py', MARK, EDITS, sys.argv[1:], bak_suffix='.bak_r17'))
