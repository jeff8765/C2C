"""Round 16's hooks in tools/assemble.py (r16-census, Stage B preparation 2026-12-07): --no-r16; the mirror check; the six
batches validated TOGETHER by content/r16/tools/validate_r16.py on the authors' tree; SW's core patch checked against the
game (apply_core_patch_sw.py check, read only); --no-r16 passed to gather and the art pack. Round 16 has no weave (no
technology): round 15's weave runs as today. NEW: round 15, once INSTALLED, is not validated again when every staged
round-15 file is byte-identical to the installed one (round 9's rule, as patch 13.1 did for round 14) - validate_r15's
base holds round 15 itself after its install. See patchkit.py."""
import sys
import patchkit

MARK = 'VALIDATE_R16 = '
EDITS = [
    ("                             [--no-r15]                           (round 15: the whole round or nothing)\n",
     "                             [--no-r15]                           (round 15: the whole round or nothing)\n"
     "                             [--no-r16]                           (round 16: the whole round or nothing)\n"),
    ("game (tools/apply_core_patch_lv.py check), the art pack takes the round-15 pictures (--no-r15 otherwise).\n",
     "game (tools/apply_core_patch_lv.py check), the art pack takes the round-15 pictures (--no-r15 otherwise).\n"
     "\n"
     "Round 16 \"sunward\" (r16-census, Stage B; content/r16/INSTALL_R16.md): when the round-16 unit is staged (the mirror\n"
     "HZ/staging/<B> of content/r16/staging, tools/hz_r16.py) and not --no-r16: the six batches are validated TOGETHER by\n"
     "content/r16/tools/validate_r16.py on the authors' tree, SW's core patch is checked against the game\n"
     "(tools/apply_core_patch_sw.py check), the art pack takes the round-16 pictures (--no-r16 otherwise). No weave of its\n"
     "own (round 16 has no technology). An installed round 15 whose staged files equal the game's is not validated again.\n"),
    ("VALIDATE_R15 = os.path.join(S, 'content', 'r15', 'tools', 'validate_r15.py')\n",
     "VALIDATE_R15 = os.path.join(S, 'content', 'r15', 'tools', 'validate_r15.py')\n"
     "VALIDATE_R16 = os.path.join(S, 'content', 'r16', 'tools', 'validate_r16.py')   # round 16 (r16-census)\n"),
    ("        print('\\n=== round 15: --no-r15 - the round-15 batches are left out of final/ and of the art pack')\n",
     "        print('\\n=== round 15: --no-r15 - the round-15 batches are left out of final/ and of the art pack')\n"
     "    # round 16 (r16-census): the whole unit (gather refuses a part) when staged and wanted\n"
     "    r16 = [b for b in integrate.R16_BATCHES if integrate.staged(b) and integrate.r16_wanted(b)]\n"
     "    if r16:\n"
     "        print('\\n=== round 16: the unit is staged and wanted - %d batches' % len(r16))\n"
     "        mp16 = integrate.R16M.mirror_problems(r16)\n"
     "        if mp16:\n"
     "            fail('round 16 mirror', 'HZ/staging is not the mirror of content/r16/staging (%s) - python content/r16/tools/'\n"
     "                                    'sync_staging_r16.py sync --stage-b' % '; '.join(mp16[:3]))\n"
     "        if 'SW' in r16:\n"
     "            run('round 16: SW\\'s core patch against the game (tools/apply_core_patch_sw.py check, read only)',\n"
     "                [os.path.join(HERE, 'apply_core_patch_sw.py'), 'check', '--root', integrate.MOD])\n"
     "    elif integrate.no_r16() and [b for b in integrate.R16_BATCHES if integrate.staged(b)]:\n"
     "        print('\\n=== round 16: --no-r16 - the round-16 batches are left out of final/ and of the art pack')\n"),
    ("    # ---- round 15 (r14-tools): the eight batches together (content/r15/tools/validate_r15.py on the authors' tree)\n"
     "    if r15:\n",
     "    # ---- round 15 (r14-tools): the eight batches together (content/r15/tools/validate_r15.py on the authors' tree)\n"
     "    # round 16 (r16-census): not again once round 15 is installed and its staged files equal the game's (round 9's rule)\n"
     "    same15 = r15 and as_installed(integrate, r15)\n"
     "    if same15:\n"
     "        print('\\n=== validate round 15: every staged round-15 file (%d) is byte-identical to the installed game\\'s - '\n"
     "              'validated at its own install (not run again)' % same15)\n"
     "    elif r15:\n"),
    ("                [VALIDATE_R15] + [os.path.join(integrate.R15M.AUTHORS, b) for b in r15])\n",
     "                [VALIDATE_R15] + [os.path.join(integrate.R15M.AUTHORS, b) for b in r15])\n"
     "    # ---- round 16 (r16-census): the six batches together (content/r16/tools/validate_r16.py on the authors' tree)\n"
     "    if r16:\n"
     "        if not os.path.exists(VALIDATE_R16):\n"
     "            fail('validate round 16', 'content/r16/tools/validate_r16.py does not exist')\n"
     "        else:\n"
     "            run('validate the round-16 unit (content/r16/tools/validate_r16.py, %d batches)' % len(r16),\n"
     "                [VALIDATE_R16] + [os.path.join(integrate.R16M.AUTHORS, b) for b in r16])\n"),
    ("                 a.startswith('--r13-acts=') or a == '--no-r13' or a == '--no-r14' or a == '--no-r15']   # (rounds 13-15)\n",
     "                 a.startswith('--r13-acts=') or a == '--no-r13' or a == '--no-r14' or a == '--no-r15' or\n"
     "                 a == '--no-r16']   # (rounds 13-16)\n"),
    ("        ([] if r12 else ['--no-r12']) + ([] if r14 else ['--no-r14']) + ([] if r15 else ['--no-r15']) +\n",
     "        ([] if r12 else ['--no-r12']) + ([] if r14 else ['--no-r14']) + ([] if r15 else ['--no-r15']) +\n"
     "        ([] if r16 else ['--no-r16']) +\n"),
]

if __name__ == '__main__':
    sys.exit(patchkit.run('tools/assemble.py', MARK, EDITS, sys.argv[1:]))
