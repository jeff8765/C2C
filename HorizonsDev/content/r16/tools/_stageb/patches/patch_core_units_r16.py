"""Round 16's hook in tools/core_units.py (r16-census, Stage B preparation 2026-12-07): DY's sparse cost entry of a
LIVE technology (zDepend_Horizons_DY_CIV4TechInfos.xml, R16_TOOLS.md section C) is NOT a tech-unit file. Without this,
integrate gather refuses it ("a tech file is installed only together with its core patch"), test_stage refuses it, and
- the dangerous part - integrate remove DY would take the core tech patch off before deleting it (tech_going).
is_tech_file() leaves the names of NOT_UNIT_TECH_FILES (= tools/hz_r16.OVERRIDE_TECH_FILES) out; everything else of
the tech unit is unchanged (round 16 has no technology and keeps round 15's unit). See patchkit.py."""
import sys
import patchkit

MARK = 'NOT_UNIT_TECH_FILES = '
EDITS = [
    ("# ====================================================================================== the TECH unit\n"
     "def is_tech_file(name):\n",
     "# ====================================================================================== the TECH unit\n"
     "# round 16 (r16-census, Stage B): module TechInfo files that only restate LIVE technologies by sparse merge entries\n"
     "# (Type + iCost; DY's capstone cost, content/r16/R16_TOOLS.md section C) are no part of a tech unit: gather, install\n"
     "# and remove carry them as ordinary batch files - removing DY must never take the core tech patch off.\n"
     "# Lower case; the same tuple as tools/hz_r16.OVERRIDE_TECH_FILES.\n"
     "NOT_UNIT_TECH_FILES = ('zdepend_horizons_dy_civ4techinfos.xml',)\n\n\n"
     "def is_tech_file(name):\n"),
    ("    low = name.lower()\n    if low == 'civ4techinfos.xml':\n        return True\n    i = low.rfind('_civ4')\n",
     "    low = name.lower()\n    if low == 'civ4techinfos.xml':\n        return True\n"
     "    if low in NOT_UNIT_TECH_FILES:      # round 16: a sparse merge file, not a tech unit (see above)\n"
     "        return False\n"
     "    i = low.rfind('_civ4')\n"),
]

if __name__ == '__main__':
    sys.exit(patchkit.run('tools/core_units.py', MARK, EDITS, sys.argv[1:]))
