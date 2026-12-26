"""Round 15's hooks in tools/core_units.py (r14-tools, Stage B preparation 2026-12-06): the SIXTH generation of the
tech unit (content/r15/weave/out), the archived round-14 unit tools/tech_units/r14, unit_round 'r14' / 'r15',
check --r15. See patchkit.py for check / apply / revert."""
import sys
import patchkit

MARK = "R15_WEAVE_OUT = "
EDITS = [
    ("R12_UNIT = os.path.join(UNIT_ARCHIVE, 'r12')\n",
     "R12_UNIT = os.path.join(UNIT_ARCHIVE, 'r12')\n"
     "# ---- round 15 \"The Long Voyages\" (r14-tools, Stage B): the SIXTH generation, same file names again\n"
     "#   round 14: tools/tech_units/r14 = the ARCHIVED round-14 unit as the game holds it (tools/archive_r14_unit_r15.py)\n"
     "#   round 15: content/r15/weave/out = round 14's 652 technologies unchanged (only 5 AND lists gain a round-15 Type)\n"
     "#             + round 15's 9; an install with the round-15 unit swaps the round-14 unit out, remove puts it back\n"
     "R15_WEAVE_OUT = os.path.join(S, 'content', 'r15', 'weave', 'out')\n"
     "R14_UNIT = os.path.join(UNIT_ARCHIVE, 'r14')\n"),
    ("    if rnd == 14:\n        return os.environ.get('HZ_WEAVE_OUT_R14') or R14_WEAVE_OUT\n",
     "    if rnd == 15:\n        return os.environ.get('HZ_WEAVE_OUT_R15') or R15_WEAVE_OUT\n"
     "    if rnd == 14:\n        return os.environ.get('HZ_WEAVE_OUT_R14') or R14_WEAVE_OUT\n"),
    ("    meta12 = unit_meta(R12_UNIT)            # round 14\n",
     "    meta12 = unit_meta(R12_UNIT)            # round 14\n    meta14 = unit_meta(R14_UNIT)            # round 15\n"),
    ("    if len(mods) == 1 and meta12 and sha(mods[0]) == meta12.get('module_sha'):\n        return 'r12'\n",
     "    if len(mods) == 1 and meta12 and sha(mods[0]) == meta12.get('module_sha'):\n        return 'r12'\n"
     "    if len(mods) == 1 and meta14 and sha(mods[0]) == meta14.get('module_sha'):\n        return 'r14'\n"),
    ("    if meta12 and n > meta12.get('n_techs', 0):\n        return 'r14'",
     "    if meta14 and n > meta14.get('n_techs', 0):\n"
     "        return 'r15'                        # round 15: more technologies than the archived round-14 unit\n"
     "    if meta12 and n > meta12.get('n_techs', 0):\n        return 'r14'"),
    ("    rnd = 14 if '--r14' in args else 12 if '--r12' in args",
     "    rnd = 15 if '--r15' in args else 14 if '--r14' in args else 12 if '--r12' in args"),
    ("    for p in archive_problems(R12_UNIT) if os.path.isdir(R12_UNIT) else []:    # round 14\n"
     "        print('  ARCHIVE PROBLEM (round 12): ' + p)\n",
     "    for p in archive_problems(R12_UNIT) if os.path.isdir(R12_UNIT) else []:    # round 14\n"
     "        print('  ARCHIVE PROBLEM (round 12): ' + p)\n"
     "    for p in archive_problems(R14_UNIT) if os.path.isdir(R14_UNIT) else []:    # round 15\n"
     "        print('  ARCHIVE PROBLEM (round 14): ' + p)\n"),
]

if __name__ == '__main__':
    sys.exit(patchkit.run('tools/core_units.py', MARK, EDITS, sys.argv[1:]))
