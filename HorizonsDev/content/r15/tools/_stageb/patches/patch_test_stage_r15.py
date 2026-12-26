"""Round 15's hooks in tools/test_stage.py (r14-tools, Stage B preparation 2026-12-06): a stage of the round-15 unit
(install --r15-unit = LV LO LT LH LW LK LS LP) on top of the installed round 14: mirror current, the archived round-14
unit present, the round-15 tech unit (content/r15/weave/out) SWAPPED in for the installed round-14 one and back on
remove (compared with tools/tech_units/r14); LV's and LO's Python pack files and LV's "voyages" blocks
(tools/apply_core_patch_lv.py through integrate.TOOL_PATCHES) on the watched Python / Config files; the painted
pictures including LO's screen plate (Art/Interface/Screens/Horizons). See patchkit.py."""
import sys
import patchkit

MARK = "_sp15 = _ilu15.spec_from_file_location('hz_r15_tools'"
EDITS = [
    ("    no Python, no core patch, no DLL, no map.\n\nStage CF",
     "    no Python, no core patch, no DLL, no map.\n\n"
     "Round 15 \"The Long Voyages\" (r14-tools) - content/r15/INSTALL_R15.md:\n"
     "    python tools/test_stage.py install --r15-unit          (= install LV LO LT LH LW LK LS LP)\n"
     "  * ONE unit (DECISIONS_R15 9): any round-15 batch needs all eight; refused while the mirror HZ/staging/<B> differs\n"
     "    from content/r15/staging/<B> (content/r15/tools/sync_staging_r15.py), without the WHOLE round 14 installed, or\n"
     "    without the archive tools/tech_units/r14 (tools/archive_r14_unit_r15.py);\n"
     "  * the round-15 tech unit (content/r15/weave/out) is SWAPPED in for the installed round-14 unit; remove puts the\n"
     "    module file and the core file back and compares them with tools/tech_units/r14;\n"
     "  * Python: HzVoyages.py, HzVoyagesData.py (LV), HzVoyagesScreen.py (LO) and LV's \"voyages\" blocks in\n"
     "    CvRandomEventInterface.py and Config/init.xml (tools/apply_core_patch_lv.py) - watched files, put back on remove;\n"
     "  * pictures as the art build packs them, LO's screen plate too (Art/Interface/Screens/Horizons).\n"
     "\nStage CF"),
    ("import hz_r13 as R13        # noqa: E402  (round 13: registry, pack files, DT's core patch, DM's map script)\n",
     "import hz_r13 as R13        # noqa: E402  (round 13: registry, pack files, DT's core patch, DM's map script)\n"
     "import importlib.util as _ilu15     # noqa: E402  (round 15: registry, pack files, LV's core patch, init.xml watched;\n"
     "_sp15 = _ilu15.spec_from_file_location('hz_r15_tools', os.path.join(HERE, 'hz_r15.py'))   # by path: content/r15/tools\n"
     "R15 = _ilu15.module_from_spec(_sp15)                                                     # has an hz_r15 of its own)\n"
     "_sp15.loader.exec_module(R15)\n"),
    ("PIC_DIRS = ('interface/buttons', 'event_images', 'movies', 'leaderheads', 'interface/teamcolor')\n",
     "PIC_DIRS = ('interface/buttons', 'event_images', 'movies', 'leaderheads', 'interface/teamcolor',\n"
     "            'interface/screens')        # round 15: LO's screen plate\n"),
    ("    for rels in list(R12.EXTRA_WATCH.values()) + list(R13.EXTRA_WATCH.values()):\n",
     "    for rels in list(R12.EXTRA_WATCH.values()) + list(R13.EXTRA_WATCH.values()) + list(R15.EXTRA_WATCH.values()):\n"),
    ("        if gen != 'r14':\n            do_tech = True\n",
     "        if gen != 'r14':\n            do_tech = True\n"
     "    # round 15 (r14-tools): the whole unit, round 14 underneath, the mirror current; the round-15 tech unit swapped\n"
     "    # in for the installed round-14 one (archive tools/tech_units/r14)\n"
     "    r15 = [b for b in batches if b in integ.R15_BATCHES]\n"
     "    need_r15 = bool(r15)\n"
     "    if need_r15:\n"
     "        need_r8 = need_r11 = need_r12 = need_r14 = False\n"
     "        lack15 = integ.R15M.lacking(batches)\n"
     "        if lack15:\n"
     "            raise SystemExit('REFUSED: %s (--r15-unit names them all). Nothing was changed.' % '; '.join(lack15))\n"
     "        res15 = [b for b in r15 if b in integ.R15_DROPPED]\n"
     "        if res15:\n"
     "            raise SystemExit('REFUSED: %s pictures only / dropped in content/r15/BATCHES_R15.tsv. Nothing was changed.'\n"
     "                             % ' '.join(res15))\n"
     "        mp15 = integ.R15M.mirror_problems(r15)\n"
     "        if mp15:\n"
     "            raise SystemExit('REFUSED: the round-15 mirror HZ/staging is stale (%s) - python content/r15/tools/'\n"
     "                             'sync_staging_r15.py sync --stage-b. Nothing was changed.' % '; '.join(mp15[:3]))\n"
     "        lack14i = [b for b in integ.R14_UNIT if b not in integ.installed_batches()]\n"
     "        if lack14i:\n"
     "            raise SystemExit('REFUSED: round 15 needs round 14 in the game - not installed: %s. Nothing was changed.'\n"
     "                             % ' '.join(lack14i))\n"
     "        if CU.archive_problems(CU.R14_UNIT):\n"
     "            raise SystemExit('REFUSED: round 15 needs the archived round-14 unit (tools/tech_units/r14: %s) - python '\n"
     "                             'tools/archive_r14_unit_r15.py. Nothing was changed.' % '; '.join(CU.archive_problems(CU.R14_UNIT)))\n"
     "        if gen != 'r15':\n"
     "            do_tech = True\n"),
    ("            (need_r14 and st['kind'] == 'installed' and gen == 'r12')\n",
     "            (need_r14 and st['kind'] == 'installed' and gen == 'r12') or \\\n"
     "            (need_r15 and st['kind'] == 'installed' and gen == 'r14')\n"),
    ("        src = CU.tech_sources(CU.weave_out(weave, 14 if need_r14 else (12 if need_r12 else",
     "        src = CU.tech_sources(CU.weave_out(weave, 15 if need_r15 else 14 if need_r14 else (12 if need_r12 else"),
    ("                                                              % ('12' if need_r14 else '11' if need_r12",
     "                                                              % ('14' if need_r15 else '12' if need_r14 else '11' if need_r12"),
    ("                 b in integ.R12_BATCHES or b in integ.R13_BATCHES or b in integ.R14_BATCHES]  # r9, r11-r14 too\n",
     "                 b in integ.R12_BATCHES or b in integ.R13_BATCHES or b in integ.R14_BATCHES or\n"
     "                 b in integ.R15_BATCHES]  # r9, r11-r15 too\n"),
    ("'r12': bool(need_r12), 'r14': bool(need_r14),\n",
     "'r12': bool(need_r12), 'r14': bool(need_r14),\n         'r15': bool(need_r15),\n"),
    ("                '11' if m.get('r12') else '8' if m.get('r11') else '7',\n",
     "                '14' if m.get('r15') else '12' if m.get('r14') else '11' if m.get('r12') else '8' if m.get('r11') else '7',\n"),
    ("            if m.get('r11') or m.get('r12') or m.get('r14'):\n"
     "                udir_, nm_ = (CU.R12_UNIT, '12') if m.get('r14') else",
     "            # round 15: the round-14 unit that comes back is the ARCHIVED one (tools/tech_units/r14)\n"
     "            if m.get('r11') or m.get('r12') or m.get('r14') or m.get('r15'):\n"
     "                udir_, nm_ = (CU.R14_UNIT, '14') if m.get('r15') else (CU.R12_UNIT, '12') if m.get('r14') else"),
    ("    if '--r14-unit' in flags:           # round 14: the whole unit by one flag\n",
     "    if '--r15-unit' in flags:           # round 15: the whole unit by one flag\n"
     "        args = args + [b for b in integrate_mod().R15_UNIT if b not in [a.upper() for a in args]]\n"
     "    if '--r14-unit' in flags:           # round 14: the whole unit by one flag\n"),
]

if __name__ == '__main__':
    sys.exit(patchkit.run('tools/test_stage.py', MARK, EDITS, sys.argv[1:]))
