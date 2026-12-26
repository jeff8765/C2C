"""Patch 13.1 prerequisite (r14-tools, 2026-12-06): tools/assemble.py skips round 14's validator when every staged
round-14 file is byte-identical to the installed game's (as_installed - as rounds 9-13 already do). Since round 14's
install (06:06) validate_r14 judges round 14's own civics as LIVE (51 x R14-CIVIC "is a LIVE civic") and every
re-assembly fails there (sandbox dry run 14:49, p131\\sbx_asm.log). The same change is part of patch_assemble_r15.py.
    python -B patch_assemble_p131.py check|apply|revert [--root <HZ>] [--go-p131]   (backup tools/assemble.py.bak_p131)
See patchkit.py."""
import sys
import patchkit

MARK = 'same14 = r14 and as_installed(integrate, r14)'
EDITS = [
    ("    if r14:\n"
     "        if not os.path.exists(VALIDATE_R14):\n",
     "    same14 = r14 and as_installed(integrate, r14)     # patch 13.1 (r14-tools): round 14 is installed\n"
     "    if same14:\n"
     "        print('\\n=== validate round 14: every staged round-14 file (%d) is byte-identical to the installed game\\'s - '\n"
     "              'validated at its own install (not run again)' % same14)\n"
     "    elif r14:\n"
     "        if not os.path.exists(VALIDATE_R14):\n"),
]

if __name__ == '__main__':
    sys.exit(patchkit.run('tools/assemble.py', MARK, EDITS, sys.argv[1:], bak_suffix='.bak_p131', gate='--go-p131'))
