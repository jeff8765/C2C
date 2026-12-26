"""Round 15's hooks in tools/validate_r11.py (r14-tools, Stage B preparation 2026-12-06): global technologies also
from content/r15/weave/out; the column grid AFTER round 15's weave (content/r15/weave/grid_after.tsv) when it exists
(round 15 inserts no column, so every earlier column check judges the same). See patchkit.py."""
import sys
import patchkit

MARK = "'r15', 'weave', 'grid_after.tsv'"
EDITS = [
    ("        files += glob.glob(os.path.join(os.path.dirname(hz_r11.R11), 'r14', 'weave', 'out', '*TechInfos*.xml'))\n",
     "        files += glob.glob(os.path.join(os.path.dirname(hz_r11.R11), 'r14', 'weave', 'out', '*TechInfos*.xml'))\n"
     "        # round 15 (r14-tools): and of the round-15 weave output (generation r15)\n"
     "        files += glob.glob(os.path.join(os.path.dirname(hz_r11.R11), 'r15', 'weave', 'out', '*TechInfos*.xml'))\n"),
    ("    p14 = os.path.join(os.path.dirname(hz_r11.R11), 'r14', 'weave', 'grid_after.tsv')\n"
     "    p = p14 if os.path.isfile(p14) else os.path.join(hz_r11.R11, 'weave', 'grid_after.tsv')\n",
     "    p14 = os.path.join(os.path.dirname(hz_r11.R11), 'r14', 'weave', 'grid_after.tsv')\n"
     "    # round 15 (r14-tools): AFTER round 15's weave when it exists (no inserted column: the same orders)\n"
     "    p15 = os.path.join(os.path.dirname(hz_r11.R11), 'r15', 'weave', 'grid_after.tsv')\n"
     "    p = p15 if os.path.isfile(p15) else p14 if os.path.isfile(p14) else os.path.join(hz_r11.R11, 'weave', 'grid_after.tsv')\n"),
]

if __name__ == '__main__':
    sys.exit(patchkit.run('tools/validate_r11.py', MARK, EDITS, sys.argv[1:]))
