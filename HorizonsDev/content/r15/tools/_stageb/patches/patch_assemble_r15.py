"""Round 15's hooks in tools/assemble.py (r14-tools, Stage B preparation 2026-12-06): --no-r15; the mirror check; round
15's weave (content/r15/weave emit + verify, the SIXTH generation) instead of round 14's; the eight batches validated
TOGETHER by content/r15/tools/validate_r15.py on the authors' tree; LV's core patch checked against the game
(apply_core_patch_lv.py check, read only); --no-r15 passed to gather and the art pack. See patchkit.py."""
import os
import sys
import patchkit

MARK = 'WEAVE_R15 = '
SAME14 = ("    if r14:\n        if not os.path.exists(VALIDATE_R14):\n",
          "    same14 = r14 and as_installed(integrate, r14)     # round 15 (r14-tools)\n"
          "    if same14:\n"
          "        print('\\n=== validate round 14: every staged round-14 file (%d) is byte-identical to the installed game\\'s - '\n"
          "              'validated at its own install (not run again)' % same14)\n"
          "    elif r14:\n        if not os.path.exists(VALIDATE_R14):\n")
P131_MARK = 'same14 = r14 and as_installed(integrate, r14)'
EDITS = [
    ("                             [--no-r14]                           (round 14: the whole round or nothing)\n",
     "                             [--no-r14]                           (round 14: the whole round or nothing)\n"
     "                             [--no-r15]                           (round 15: the whole round or nothing)\n"
     "\n"
     "Round 15 \"The Long Voyages\" (r14-tools, Stage B; content/r15/INSTALL_R15.md): when the round-15 unit is staged (the\n"
     "mirror HZ/staging/<B> of content/r15/staging, tools/hz_r15.py) and not --no-r15: the weave is round 15's\n"
     "(content/r15/weave/techweave.py emit + verify; the SIXTH generation, round 14's emit is not run), the eight batches are\n"
     "validated TOGETHER by content/r15/tools/validate_r15.py on the authors' tree, LV's core patch is checked against the\n"
     "game (tools/apply_core_patch_lv.py check), the art pack takes the round-15 pictures (--no-r15 otherwise).\n"),
    ("VALIDATE_R14 = os.path.join(S, 'content', 'r14', 'tools', 'validate_r14.py')\n",
     "VALIDATE_R14 = os.path.join(S, 'content', 'r14', 'tools', 'validate_r14.py')\n"
     "WEAVE_R15 = os.path.join(S, 'content', 'r15', 'weave')         # round 15 (r14-tools): the sixth generation\n"
     "VALIDATE_R15 = os.path.join(S, 'content', 'r15', 'tools', 'validate_r15.py')\n"),
    ("        print('\\n=== round 14: --no-r14 - the round-14 batches are left out of final/ and of the art pack')\n",
     "        print('\\n=== round 14: --no-r14 - the round-14 batches are left out of final/ and of the art pack')\n"
     "    # round 15 (r14-tools): the whole unit (gather refuses a part) when staged and wanted\n"
     "    r15 = [b for b in integrate.R15_BATCHES if integrate.staged(b) and integrate.r15_wanted(b)]\n"
     "    if r15:\n"
     "        print('\\n=== round 15: the unit is staged and wanted - %d batches' % len(r15))\n"
     "        mp15 = integrate.R15M.mirror_problems(r15)\n"
     "        if mp15:\n"
     "            fail('round 15 mirror', 'HZ/staging is not the mirror of content/r15/staging (%s) - python content/r15/tools/'\n"
     "                                    'sync_staging_r15.py sync --stage-b' % '; '.join(mp15[:3]))\n"
     "        if 'LV' in r15:\n"
     "            run('round 15: LV\\'s core patch against the game (tools/apply_core_patch_lv.py check, read only)',\n"
     "                [os.path.join(HERE, 'apply_core_patch_lv.py'), 'check', '--root', integrate.MOD])\n"
     "    elif integrate.no_r15() and [b for b in integrate.R15_BATCHES if integrate.staged(b)]:\n"
     "        print('\\n=== round 15: --no-r15 - the round-15 batches are left out of final/ and of the art pack')\n"),
    ("        tw14 = os.path.join(WEAVE_R14, 'techweave.py')\n        if r14:\n",
     "        tw14 = os.path.join(WEAVE_R14, 'techweave.py')\n"
     "        tw15 = os.path.join(WEAVE_R15, 'techweave.py')\n"
     "        if r15:\n"
     "            # round 15 (r14-tools): the tech unit is round 15's (round 14's technologies + round 15's 9), emitted by\n"
     "            # content/r15/weave (generation r15; its own constants - no HZ_WEAVE_PROFILE passed on)\n"
     "            print('\\n=== round 8 / 11 / 12 / 14 weave: not run - round 15 is staged, the tech unit is round 15\\'s')\n"
     "            env15 = dict(os.environ)\n"
     "            env15.pop('HZ_WEAVE_PROFILE', None)\n"
     "            if not os.path.exists(tw15):\n"
     "                fail('round 15 weave', 'content/r15/weave/techweave.py is missing: the round-15 technologies cannot be assembled')\n"
     "            else:\n"
     "                if '--no-weave' in sys.argv:\n"
     "                    print('\\n=== round 15 weave: --no-weave - content\\\\r15\\\\weave\\\\out is used as it is (emit not run)')\n"
     "                else:\n"
     "                    run('round 15 weave: techweave.py emit', [tw15, 'emit'], env=env15, batch='TX', cwd=WEAVE_R15)\n"
     "                run('round 15 weave: techweave.py verify', [tw15, 'verify'], env=env15, batch='TX', cwd=WEAVE_R15)\n"
     "        elif r14:\n"),
    # round 14 once INSTALLED: validate_r14's base (the installed refs + the live civics) holds round 14 itself - every
    # round-14 civic is "a LIVE civic" (sandbox rehearsal 2026-12-06: 20+ R14-CIVIC errors). Round 9's rule since round
    # 10: every staged round-14 file byte-identical to the installed one = validated at its own install, not again
    # (2026-12-06, patch 13.1: patch_assemble_p131.py makes this same edit first - then it is left out, see main)
    SAME14,
    ("                [VALIDATE_R14] + [os.path.join(integrate.R14M.AUTHORS, b) for b in r14])\n",
     "                [VALIDATE_R14] + [os.path.join(integrate.R14M.AUTHORS, b) for b in r14])\n"
     "    # ---- round 15 (r14-tools): the eight batches together (content/r15/tools/validate_r15.py on the authors' tree)\n"
     "    if r15:\n"
     "        if not os.path.exists(VALIDATE_R15):\n"
     "            fail('validate round 15', 'content/r15/tools/validate_r15.py does not exist')\n"
     "        else:\n"
     "            run('validate the round-15 unit (content/r15/tools/validate_r15.py, %d batches)' % len(r15),\n"
     "                [VALIDATE_R15] + [os.path.join(integrate.R15M.AUTHORS, b) for b in r15])\n"),
    ("                 a.startswith('--r13-acts=') or a == '--no-r13' or a == '--no-r14']   # (rounds 13 / 14 the same way)\n",
     "                 a.startswith('--r13-acts=') or a == '--no-r13' or a == '--no-r14' or a == '--no-r15']   # (rounds 13-15)\n"),
    ("        ([] if r12 else ['--no-r12']) + ([] if r14 else ['--no-r14']) +\n",
     "        ([] if r12 else ['--no-r12']) + ([] if r14 else ['--no-r14']) + ([] if r15 else ['--no-r15']) +\n"),
]

if __name__ == '__main__':
    _a = sys.argv[1:]
    _root = os.path.abspath(_a[_a.index('--root') + 1]) if '--root' in _a else patchkit.LIVE_HZ
    _t = open(os.path.join(_root, 'tools', 'assemble.py'), encoding='utf-8').read()
    if P131_MARK in _t and MARK not in _t:
        print('tools/assemble.py carries patch 13.1 (the same14 skip): that edit is left out')
        EDITS = [e for e in EDITS if e is not SAME14]
    sys.exit(patchkit.run('tools/assemble.py', MARK, EDITS, sys.argv[1:]))
