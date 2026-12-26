"""Round 17's hooks in tools/integrate.py (r17-tools, Stage B 2026-12-19): the registry of round 17 "Mosaic" (tools/hz_r17.py,
a NEW file, loaded by path as hz_r17_tools), --no-r17 / HZ_NO_R17=1, the whole unit (11 infill batches + the guide FG)
or nothing on top of the whole round 16 at gather and install, the mirror current, remove only as ONE unit and nothing
of round 16 or earlier while round 17 is in (the older rounds' "remove round N first" lines learn that round-17 codes
are later, not earlier, as round 16's patch taught them about round 16), SAVE_NOTE_R17, one status line in check.
Round 17 has no technology, Python, core patch, map or engine: nothing else changes. See patchkit.py."""
import os
import sys
import patchkit

MARK = "_sp17 = _ilu17.spec_from_file_location('hz_r17_tools'"
NEW_FILES = {'hz_r17.py': os.path.join(patchkit.NEW_TOOLS, 'hz_r17.py')}
EDITS = [
    # 1. the docstring
    ("    them back in final/ when Act I is not gathered.\n\"\"\"\n",
     "    them back in final/ when Act I is not gathered.\n\n"
     "Round 17 \"Mosaic\" (r17-tools; content/r17/INSTALL_R17.md): buildings only - FP FQ FH FL FM FR FI FT FU FO FS and\n"
     "the generated guide FG are ONE unit on top of the whole round 16 (tools/hz_r17.py; mirror HZ/staging/<B> of\n"
     "content/r17/staging/<B>). --no-r17 / HZ_NO_R17=1 leaves it out. Remove: remove FP FQ FH FL FM FR FI FT FU FO FS FG.\n"
     "\"\"\"\n"),
    # 2. the registry (after patch 16.1's block)
    ("R7_BATCHES =BATCHES[",
     "# Round 17 \"Mosaic\" (r17-tools, Stage B 2026-12-19): the codes of content/r17/BATCHES_R17.tsv (tools/hz_r17.py),\n"
     "# after round 16's. ONE install unit: the eleven infill batches and the generated guide FG go in and out together, on\n"
     "# top of the WHOLE installed round 16; remove = python tools/integrate.py remove FP FQ FH FL FM FR FI FT FU FO FS FG.\n"
     "# Buildings only (BuildingInfo, each batch's own button art defines, texts; FG's concept pages and hints): no\n"
     "# technology (round 15's tech unit stays), Python, core patch, map or engine. HZ/staging/<B> is a mirror of\n"
     "# content/r17/staging/<B> (content/r17/tools/_stageb/sync_staging_r17.py). --no-r17 / HZ_NO_R17=1 leaves it out.\n"
     "# Loaded BY PATH: content/r17/tools has an hz_r17 of its own (the round's author tools).\n"
     "import importlib.util as _ilu17     # noqa: E402\n"
     "_sp17 = _ilu17.spec_from_file_location('hz_r17_tools', os.path.join(HERE, 'hz_r17.py'))\n"
     "R17M = _ilu17.module_from_spec(_sp17)\n"
     "_sp17.loader.exec_module(R17M)\n"
     "_r17_codes = list(R17M.CODES)\n"
     "_r17_clash = [c for c in _r17_codes if c in BATCHES]\n"
     "if _r17_clash:\n"
     "    raise SystemExit('tools/integrate.py: BATCHES_R17.tsv names codes of earlier rounds (%s) - the registry must use new '\n"
     "                     'codes' % ' '.join(_r17_clash))\n"
     "BATCHES += _r17_codes\n"
     "R17_BATCHES = list(_r17_codes)\n"
     "R17_DROPPED = set(R17M.DROPPED)\n"
     "R17_UNIT = list(R17M.UNIT)\n"
     "SAVE_NOTE_R17 = ('NOTE: saves made while round 17 was installed hold round-17 building Types and CANNOT be loaded '\n"
     "                 'after this removal. Saves from before the round-17 install and new games are fine.')\n"
     "R7_BATCHES =BATCHES["),
    # 3. staged()
    ("    if b in R16_BATCHES:\n        return R16M.staged(b)   # round 16: SP never; the mirror HZ/staging/<B>\n",
     "    if b in R17_BATCHES:\n        return R17M.staged(b)   # round 17: the mirror HZ/staging/<B>\n"
     "    if b in R16_BATCHES:\n        return R16M.staged(b)   # round 16: SP never; the mirror HZ/staging/<B>\n"),
    # 4. no_r17 / r17_wanted / r17_installed
    ("def r16_installed():\n    return sorted(installed_batches() & set(R16_BATCHES), key=R16_BATCHES.index)\n",
     "def r16_installed():\n    return sorted(installed_batches() & set(R16_BATCHES), key=R16_BATCHES.index)\n\n\n"
     "def no_r17():\n"
     "    \"\"\"Round 17: assemble.py --no-r17 / HZ_NO_R17=1 leaves every round-17 batch out of final/ (the round-16 assembly).\"\"\"\n"
     "    return '--no-r17' in sys.argv or os.environ.get('HZ_NO_R17') == '1'\n\n\n"
     "def r17_wanted(b):\n"
     "    \"\"\"Round 17: True when batch b may be gathered (round 17 and the rounds it is built on are not left out).\"\"\"\n"
     "    return b in R17_BATCHES and not no_r17() and r16_wanted(R16_UNIT[0] if R16_UNIT else b)\n\n\n"
     "def r17_installed():\n"
     "    return sorted(installed_batches() & set(R17_BATCHES), key=R17_BATCHES.index)\n"),
    # 5. gather: what may be taken
    ("            and not (b in R16_BATCHES and not r16_wanted(b))]\n",
     "            and not (b in R16_BATCHES and not r16_wanted(b)) and not (b in R17_BATCHES and not r17_wanted(b))]\n"),
    # 6. gather: the whole unit on top of the whole round 16, the mirror current
    ("        print('  round 16: the whole unit gathered (%d batches: %s); mirror current' % (len(r16g), ' '.join(r16g)))\n",
     "        print('  round 16: the whole unit gathered (%d batches: %s); mirror current' % (len(r16g), ' '.join(r16g)))\n"
     "    # round 17 (r17-tools): the WHOLE unit or nothing, on top of the whole round 16; the mirror must be current\n"
     "    r17g = [b for b in R17_BATCHES if b in gathered]\n"
     "    if r17g:\n"
     "        lack17 = R17M.lacking(r17g)\n"
     "        if lack17:\n"
     "            raise SystemExit('gather: %s. Stage the whole round, or leave it out (--no-r17). Nothing was gathered.'\n"
     "                             % '; '.join(lack17))\n"
     "        lack16_ = [b for b in R16_UNIT if not (staged(b) and b in gathered)]\n"
     "        if lack16_:\n"
     "            raise SystemExit('gather: round 17 is built on the whole round-16 game - round-16 batches not gathered: '\n"
     "                             '%s (no --no-r16 with round 17)' % ' '.join(lack16_))\n"
     "        mp17 = R17M.mirror_problems(r17g)\n"
     "        if mp17:\n"
     "            raise SystemExit('gather: the round-17 mirror HZ/staging is stale (%s) - run python content/r17/tools/'\n"
     "                             '_stageb/sync_staging_r17.py sync --stage-b. Nothing was gathered.' % '; '.join(mp17[:4]))\n"
     "        print('  round 17: the whole unit gathered (%d batches: %s); mirror current' % (len(r17g), ' '.join(r17g)))\n"),
    # 7. install: onto the whole round 16
    ("    # an earlier install that was interrupted can only have left temporary files",
     "    # ---- round 17 (r17-tools): the whole unit onto the WHOLE installed round 16 (round 16 in final/ counts); an\n"
     "    # installed round-17 batch must be in final/; no tech unit of its own\n"
     "    r17_final = [b for b in R17_BATCHES if in_final(b)]\n"
     "    r17_here = r17_installed()\n"
     "    if r17_final or r17_here:\n"
     "        gone17 = [b for b in r17_here if b not in r17_final]\n"
     "        if gone17:\n"
     "            raise SystemExit('install REFUSED: round-17 batches %s are installed but final/ does not carry them - remove '\n"
     "                             'round 17 first (python tools/integrate.py remove %s). Nothing was changed.'\n"
     "                             % (' '.join(gone17), ' '.join(r17_here)))\n"
     "        if r17_final:\n"
     "            lack17 = R17M.lacking(r17_final)\n"
     "            if lack17:\n"
     "                raise SystemExit('install REFUSED: final/ carries part of round 17 - %s. Nothing was changed.'\n"
     "                                 % '; '.join(lack17))\n"
     "            lack16i = [b for b in R16_UNIT if b not in installed_batches() and b not in r16_final]\n"
     "            if lack16i:\n"
     "                raise SystemExit('install REFUSED: round 17 installs onto the round-16 game - round-16 batches neither '\n"
     "                                 'installed nor in final/: %s. Nothing was changed.' % ' '.join(lack16i))\n"
     "        print('round 17: final/ carries %d batches; installed now: %d (no tech unit of its own; in the game: %s)'\n"
     "              % (len(r17_final), len(r17_here), CU.unit_round(MOD)))\n"
     "    # an earlier install that was interrupted can only have left temporary files"),
    # 8. check: one status line
    ("    r13f = [b for b in R13_BATCHES if in_final(b)]\n",
     "    # round 17 (r17-tools): final/ and the game\n"
     "    r17f = [b for b in R17_BATCHES if in_final(b)]\n"
     "    r17i = r17_installed()\n"
     "    if r17f or r17i:\n"
     "        print('round 17: final/ carries %d of %d (%s); installed %d' % (len(r17f), len(R17_UNIT), ' '.join(r17f) or '-',\n"
     "                                                                     len(r17i)))\n"
     "        for p in R17M.lacking(r17f) + R17M.lacking(r17i):\n"
     "            rc = 1\n"
     "            print('  !!! round 17: ' + p)\n"
     "    r13f = [b for b in R13_BATCHES if in_final(b)]\n"),
    # 9. remove: round 17 first and whole; the older rounds' lines learn that round-17 codes are later
    ("    p161_here = [b for b in R161 if b in installed_batches()]\n"
     "    if p161_here and [b for b in batches if b not in R161 and b in BATCHES]:\n",
     "    # round 17 (r17-tools): nothing of round 16 or earlier (16.1 too) goes while round 17 is installed; round 17 goes\n"
     "    # as ONE unit (no tech unit: nothing is swapped back)\n"
     "    r17_here = r17_installed()\n"
     "    if r17_here and any(b not in R17_BATCHES and b in BATCHES for b in batches):\n"
     "        raise SystemExit('remove REFUSED: round 17 is installed (%d batches) - remove round 17 first:\\n  python '\n"
     "                         'tools/integrate.py remove %s\\nthen the earlier round. Nothing was changed.'\n"
     "                         % (len(r17_here), ' '.join(r17_here)))\n"
     "    if r17_here and [b for b in r17_here if b not in batches] and [b for b in batches if b in R17_BATCHES]:\n"
     "        raise SystemExit('remove REFUSED: round 17 goes as ONE unit - name every installed round-17 batch:\\n  python '\n"
     "                         'tools/integrate.py remove %s\\nNothing was changed.' % ' '.join(r17_here))\n"
     "    p161_here = [b for b in R161 if b in installed_batches()]\n"
     "    if p161_here and [b for b in batches if b not in R161 and b not in R17_BATCHES and b in BATCHES]:\n"),
    ("    if r16_here and any(b not in R16_BATCHES and b in BATCHES for b in batches):\n",
     "    if r16_here and any(b not in R16_BATCHES and b not in R17_BATCHES and b in BATCHES for b in batches):\n"),
    ("    if r15_here and any(b not in R15_BATCHES and b not in R16_BATCHES and b in BATCHES for b in batches):\n",
     "    if r15_here and any(b not in R15_BATCHES and b not in R16_BATCHES and b not in R17_BATCHES and b in BATCHES\n"
     "                        for b in batches):\n"),
    ("    if r14_here and any(b not in R14_BATCHES and b not in R15_BATCHES and b not in R16_BATCHES and b in BATCHES\n",
     "    if r14_here and any(b not in R14_BATCHES and b not in R15_BATCHES and b not in R16_BATCHES and b not in R17_BATCHES\n"
     "                        and b in BATCHES\n"),
    ("    if r13_here and any(b not in R13_BATCHES and b not in R14_BATCHES and b not in R15_BATCHES and b not in R16_BATCHES\n"
     "                        and b in BATCHES\n",
     "    if r13_here and any(b not in R13_BATCHES and b not in R14_BATCHES and b not in R15_BATCHES and b not in R16_BATCHES\n"
     "                        and b not in R17_BATCHES and b in BATCHES\n"),
    ("                        and b not in R16_BATCHES and b in BATCHES\n                        for b in batches):     # round 14",
     "                        and b not in R16_BATCHES and b not in R17_BATCHES and b in BATCHES\n"
     "                        for b in batches):     # round 14"),
    # 10. the save note
    ("    if any(b in R161 for b in batches):\n        print(SAVE_NOTE_P161)\n",
     "    if any(b in R161 for b in batches):\n        print(SAVE_NOTE_P161)\n"
     "    if any(b in R17_BATCHES for b in batches):\n        print(SAVE_NOTE_R17)\n"),
]

if __name__ == '__main__':
    sys.exit(patchkit.run('tools/integrate.py', MARK, EDITS, sys.argv[1:], new_files=NEW_FILES, bak_suffix='.bak_r17'))
