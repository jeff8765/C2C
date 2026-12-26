"""Round 17's hooks in tools/assemble.py (r17-tools, Stage B 2026-12-19): --no-r17; the mirror check; the twelve batches
validated TOGETHER by content/r17/tools/validate_r17.py on the authors' tree; --no-r17 passed to gather and the art pack.
Round 17 has no weave, no Python, no core patch. NEW: round 16, once INSTALLED, is not validated again when every staged
round-16 file is byte-identical to the installed one (round 9's rule, as round 16's patch did for round 15) -
validate_r16's base holds round 16 itself after its install. See patchkit.py."""
import sys
import patchkit

MARK = 'VALIDATE_R17 = '
EDITS = [
    ("                             [--no-r16]                           (round 16: the whole round or nothing)\n",
     "                             [--no-r16]                           (round 16: the whole round or nothing)\n"
     "                             [--no-r17]                           (round 17: the whole round or nothing)\n"),
    ("own (round 16 has no technology). An installed round 15 whose staged files equal the game's is not validated again.\n",
     "own (round 16 has no technology). An installed round 15 whose staged files equal the game's is not validated again.\n"
     "\n"
     "Round 17 \"Mosaic\" (r17-tools, Stage B; content/r17/INSTALL_R17.md): when the round-17 unit is staged (the mirror\n"
     "HZ/staging/<B> of content/r17/staging, tools/hz_r17.py) and not --no-r17: the twelve batches are validated TOGETHER\n"
     "by content/r17/tools/validate_r17.py on the authors' tree, the art pack takes the round-17 pictures and writes the\n"
     "movie defines of its World and National Wonders (--no-r17 otherwise). No weave, Python or core patch. An installed\n"
     "round 16 whose staged files equal the game's is not validated again.\n"),
    ("VALIDATE_R16 = os.path.join(S, 'content', 'r16', 'tools', 'validate_r16.py')   # round 16 (r16-census)\n",
     "VALIDATE_R16 = os.path.join(S, 'content', 'r16', 'tools', 'validate_r16.py')   # round 16 (r16-census)\n"
     "VALIDATE_R17 = os.path.join(S, 'content', 'r17', 'tools', 'validate_r17.py')   # round 17 (r17-tools)\n"),
    ("        print('\\n=== round 16: --no-r16 - the round-16 batches are left out of final/ and of the art pack')\n",
     "        print('\\n=== round 16: --no-r16 - the round-16 batches are left out of final/ and of the art pack')\n"
     "    # round 17 (r17-tools): the whole unit (gather refuses a part) when staged and wanted\n"
     "    r17 = [b for b in integrate.R17_BATCHES if integrate.staged(b) and integrate.r17_wanted(b)]\n"
     "    if r17:\n"
     "        print('\\n=== round 17: the unit is staged and wanted - %d batches' % len(r17))\n"
     "        mp17 = integrate.R17M.mirror_problems(r17)\n"
     "        if mp17:\n"
     "            fail('round 17 mirror', 'HZ/staging is not the mirror of content/r17/staging (%s) - python content/r17/tools/'\n"
     "                                    '_stageb/sync_staging_r17.py sync --stage-b' % '; '.join(mp17[:3]))\n"
     "    elif integrate.no_r17() and [b for b in integrate.R17_BATCHES if integrate.staged(b)]:\n"
     "        print('\\n=== round 17: --no-r17 - the round-17 batches are left out of final/ and of the art pack')\n"),
    ("    # ---- round 16 (r16-census): the six batches together (content/r16/tools/validate_r16.py on the authors' tree)\n"
     "    if r16:\n",
     "    # ---- round 16 (r16-census): the six batches together (content/r16/tools/validate_r16.py on the authors' tree)\n"
     "    # round 17 (r17-tools): not again once round 16 is installed and its staged files equal the game's (round 9's rule)\n"
     "    same16 = r16 and as_installed(integrate, r16)\n"
     "    if same16:\n"
     "        print('\\n=== validate round 16: every staged round-16 file (%d) is byte-identical to the installed game\\'s - '\n"
     "              'validated at its own install (not run again)' % same16)\n"
     "    elif r16:\n"),
    ("                [VALIDATE_R16] + [os.path.join(integrate.R16M.AUTHORS, b) for b in r16v])\n",
     "                [VALIDATE_R16] + [os.path.join(integrate.R16M.AUTHORS, b) for b in r16v])\n"
     "    # ---- round 17 (r17-tools): the twelve batches together (content/r17/tools/validate_r17.py on the authors' tree)\n"
     "    if r17:\n"
     "        if not os.path.exists(VALIDATE_R17):\n"
     "            fail('validate round 17', 'content/r17/tools/validate_r17.py does not exist')\n"
     "        else:\n"
     "            run('validate the round-17 unit (content/r17/tools/validate_r17.py, %d batches)' % len(r17),\n"
     "                [VALIDATE_R17] + [os.path.join(integrate.R17M.AUTHORS, b) for b in r17])\n"),
    ("                 a == '--no-r16']   # (rounds 13-16)\n",
     "                 a == '--no-r16' or a == '--no-r17']   # (rounds 13-17)\n"),
    ("        ([] if r16 else ['--no-r16']) +\n",
     "        ([] if r16 else ['--no-r16']) + ([] if r17 else ['--no-r17']) +\n"),
]

if __name__ == '__main__':
    sys.exit(patchkit.run('tools/assemble.py', MARK, EDITS, sys.argv[1:], bak_suffix='.bak_r17'))
