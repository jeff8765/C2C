"""Round 15's hook in tools/build_refs_r11.py (r14-tools, Stage B preparation 2026-12-06): the cost columns of round
15's 9 technologies from content/r15/TECH_PLAN_R15.tsv once they are live (tools/hz_r15.patch_cost_view; nothing
before the install). Needs tools/hz_r15.py (patch_integrate_r15.py copies it); loaded by path because
content/r15/tools has an hz_r15 of its own. See patchkit.py."""
import sys
import patchkit

MARK = "spec_from_file_location('hz_r15_tools'"
EDITS = [
    ("hz_r14.patch_cost_view(hz_r7)       # r14-tools 2026-12-06: round 14's 112 technologies once live (none before the install)\n",
     "hz_r14.patch_cost_view(hz_r7)       # r14-tools 2026-12-06: round 14's 112 technologies once live (none before the install)\n"
     "import importlib.util as _ilu15  # noqa: E402  (round 15: by path - content/r15/tools has an hz_r15 of its own)\n"
     "_sp15 = _ilu15.spec_from_file_location('hz_r15_tools', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'hz_r15.py'))\n"
     "hz_r15 = _ilu15.module_from_spec(_sp15)\n"
     "_sp15.loader.exec_module(hz_r15)\n"
     "hz_r15.patch_cost_view(hz_r7)       # r14-tools round 15: round 15's 9 technologies once live (none before the install)\n"),
]

if __name__ == '__main__':
    sys.exit(patchkit.run('tools/build_refs_r11.py', MARK, EDITS, sys.argv[1:]))
