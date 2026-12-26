"""Round 16's hooks in tools/test_stage.py (r16-census, Stage B preparation 2026-12-07): a stage of the round-16 unit
(install --r16-unit = SW SU ST MF DY SF) on top of the WHOLE installed round 15: mirror current; no tech unit (round 16
has no technology - DY's sparse TechInfo file is an ordinary batch file by patch_core_units_r16.py); SW's and SU's
Python pack files and SW's "sunward" blocks (tools/apply_core_patch_sw.py through integrate.TOOL_PATCHES) on the watched
Python / Config files; MF's model files (staging/MF/Assets/art) and the painted pictures. See patchkit.py."""
import sys
import patchkit

MARK = "_sp16 = _ilu16.spec_from_file_location('hz_r16_tools'"
EDITS = [
    ("  * pictures as the art build packs them, LO's screen plate too (Art/Interface/Screens/Horizons).\n",
     "  * pictures as the art build packs them, LO's screen plate too (Art/Interface/Screens/Horizons).\n"
     "\n"
     "Round 16 \"sunward\" (r16-census) - content/r16/INSTALL_R16.md:\n"
     "    python tools/test_stage.py install --r16-unit          (= install SW SU ST MF DY SF)\n"
     "  * ONE unit: any round-16 batch needs all six; refused while the mirror HZ/staging/<B> differs from\n"
     "    content/r16/staging/<B> (content/r16/tools/sync_staging_r16.py) or without the WHOLE round 15 installed;\n"
     "  * no tech unit (round 16 has no technology; DY's zDepend_Horizons_DY_CIV4TechInfos.xml is an ordinary batch file);\n"
     "  * Python: HzSunward.py, HzSunwardData.py (SW), HzSunwardScreen.py (SU) and SW's \"sunward\" blocks in\n"
     "    CvRandomEventInterface.py and Config/init.xml (tools/apply_core_patch_sw.py) - watched files, put back on remove;\n"
     "  * MF's model files (staging/MF/Assets/art) and the pictures as the art build packs them.\n"),
    ("_sp15.loader.exec_module(R15)\n",
     "_sp15.loader.exec_module(R15)\n"
     "import importlib.util as _ilu16     # noqa: E402  (round 16: registry, pack files, SW's core patch, init.xml watched;\n"
     "_sp16 = _ilu16.spec_from_file_location('hz_r16_tools', os.path.join(HERE, 'hz_r16.py'))   # by path: content/r16/tools\n"
     "R16 = _ilu16.module_from_spec(_sp16)                                                     # has an hz_r16 of its own)\n"
     "_sp16.loader.exec_module(R16)\n"),
    ("    for rels in list(R12.EXTRA_WATCH.values()) + list(R13.EXTRA_WATCH.values()) + list(R15.EXTRA_WATCH.values()):\n",
     "    for rels in list(R12.EXTRA_WATCH.values()) + list(R13.EXTRA_WATCH.values()) + list(R15.EXTRA_WATCH.values()) + \\\n"
     "            list(R16.EXTRA_WATCH.values()):\n"),
    ("        if gen != 'r15':\n            do_tech = True\n    if not batches and not do_tech and not cf_plan:\n",
     "        if gen != 'r15':\n            do_tech = True\n"
     "    # round 16 (r16-census): the whole unit, the whole round 15 underneath, the mirror current; no tech unit\n"
     "    r16 = [b for b in batches if b in integ.R16_BATCHES]\n"
     "    if r16:\n"
     "        lack16 = integ.R16M.lacking(batches)\n"
     "        if lack16:\n"
     "            raise SystemExit('REFUSED: %s (--r16-unit names them all). Nothing was changed.' % '; '.join(lack16))\n"
     "        res16 = [b for b in r16 if b in integ.R16_DROPPED]\n"
     "        if res16:\n"
     "            raise SystemExit('REFUSED: %s pictures only / dropped in content/r16/BATCHES_R16.tsv. Nothing was changed.'\n"
     "                             % ' '.join(res16))\n"
     "        mp16 = integ.R16M.mirror_problems(r16)\n"
     "        if mp16:\n"
     "            raise SystemExit('REFUSED: the round-16 mirror HZ/staging is stale (%s) - python content/r16/tools/'\n"
     "                             'sync_staging_r16.py sync --stage-b. Nothing was changed.' % '; '.join(mp16[:3]))\n"
     "        lack15i = [b for b in integ.R15_UNIT if b not in integ.installed_batches()]\n"
     "        if lack15i:\n"
     "            raise SystemExit('REFUSED: round 16 needs round 15 in the game - not installed: %s. Nothing was changed.'\n"
     "                             % ' '.join(lack15i))\n"
     "    if not batches and not do_tech and not cf_plan:\n"),
    ("                 b in integ.R15_BATCHES]  # r9, r11-r15 too\n",
     "                 b in integ.R15_BATCHES or b in integ.R16_BATCHES]  # r9, r11-r16 too\n"),
    ("    if '--r15-unit' in flags:           # round 15: the whole unit by one flag\n",
     "    if '--r16-unit' in flags:           # round 16: the whole unit by one flag\n"
     "        args = args + [b for b in integrate_mod().R16_UNIT if b not in [a.upper() for a in args]]\n"
     "    if '--r15-unit' in flags:           # round 15: the whole unit by one flag\n"),
]

if __name__ == '__main__':
    sys.exit(patchkit.run('tools/test_stage.py', MARK, EDITS, sys.argv[1:]))
