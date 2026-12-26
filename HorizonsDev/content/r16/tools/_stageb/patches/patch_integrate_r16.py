"""Round 16's hooks in tools/integrate.py (r16-census, Stage B preparation 2026-12-07). With them integrate knows the
round name "sunward" (SW's two fenced blocks through tools/apply_core_patch_sw.py, payload staging/SW/_work/blocks_SW.md
-> final/patches/SW), SW's and SU's pack files, round 16 as ONE install unit SW SU ST MF DY SF on top of the WHOLE
installed round 15, and its remove command `python tools/integrate.py remove SW SU ST MF DY SF`. Round 16 has no
technology: the tech unit stays round 15's (no generation, no swap; DY's sparse TechInfo file is an ordinary batch file
by patch_core_units_r16.py). New files copied into tools/ by apply: hz_r16.py, apply_core_patch_sw.py
(content/r16/tools/_stageb/new_tools). See patchkit.py."""
import os
import sys
import patchkit

MARK = "spec_from_file_location('hz_r16_tools'"
NEW_FILES = dict((f, os.path.join(patchkit.NEW_TOOLS, f)) for f in ('hz_r16.py', 'apply_core_patch_sw.py'))
R15_NOTE_END = ("SAVE_NOTE_R15 = ('NOTE: saves made while round 15 was installed hold round-15 technology, building, project "
                "and event '\n                 'Types and CANNOT be loaded after this removal (the voyages record in a save "
                "is left unread). Saves '\n                 'from before the round-15 install and new games are fine.')\n")
EDITS = [
    # 1. the registry, after round 15's
    (R15_NOTE_END, R15_NOTE_END +
     "# Round 16 \"sunward\" (r16-census, Stage B): the codes of content/r16/BATCHES_R16.tsv (tools/hz_r16.py), every row (SP,\n"
     "# pictures only, is registered but never staged), after round 15's. ONE install unit: SW SU ST MF DY SF go in and out\n"
     "# together, on top of the WHOLE installed round 15; remove = python tools/integrate.py remove SW SU ST MF DY SF. NO\n"
     "# technology and no tech unit of its own (round 15's unit stays; DY's zDepend_Horizons_DY_CIV4TechInfos.xml restates a\n"
     "# live technology's cost and is an ordinary batch file: core_units.NOT_UNIT_TECH_FILES). HZ/staging/<B> is a mirror of\n"
     "# content/r16/staging/<B> (content/r16/tools/sync_staging_r16.py). The round name is \"sunward\": SW's fenced blocks in\n"
     "# CvRandomEventInterface.py and init.xml (tools/apply_core_patch_sw.py). --no-r16 / HZ_NO_R16=1 leaves round 16 out.\n"
     "# Loaded BY PATH: content/r16/tools has an hz_r16 of its own (the round's author tools).\n"
     "import importlib.util as _ilu16     # noqa: E402\n"
     "_sp16 = _ilu16.spec_from_file_location('hz_r16_tools', os.path.join(HERE, 'hz_r16.py'))\n"
     "R16M = _ilu16.module_from_spec(_sp16)\n"
     "_sp16.loader.exec_module(R16M)\n"
     "_r16_codes = list(R16M.CODES)\n"
     "_r16_clash = [c for c in _r16_codes if c in BATCHES]\n"
     "if _r16_clash:\n"
     "    raise SystemExit('tools/integrate.py: BATCHES_R16.tsv names codes of earlier rounds (%s) - the registry must use new '\n"
     "                     'codes' % ' '.join(_r16_clash))\n"
     "BATCHES += _r16_codes\n"
     "R16_BATCHES = list(_r16_codes)\n"
     "R16_DROPPED = set(R16M.DROPPED)\n"
     "R16_UNIT = list(R16M.UNIT)\n"
     "SAVE_NOTE_R16 = ('NOTE: saves made while round 16 was installed hold round-16 building, unit, feature and event Types '\n"
     "                 'and CANNOT be loaded after this removal (the sunward record in a save is left unread). Saves from '\n"
     "                 'before the round-16 install and new games are fine.')\n"),
    # 2. pack files, payload, layout, tool patches
    ("NEW_LAYOUT |= set(R15_BATCHES)\n",
     "NEW_LAYOUT |= set(R15_BATCHES)\n"
     "# round 16 (r16-census): SW's and SU's pack files (staging/<B>/Python/Contrib), SW's payload (staging/SW/_work)\n"
     "PACK_FILES.update(R16M.PACK_FILES)\n"
     "PATCH_PAYLOAD.update(R16M.PATCH_PAYLOAD)\n"
     "NEW_LAYOUT |= set(R16_BATCHES)\n"),
    ("    if b in R15_BATCHES:\n        return R15M.pack_source(b, rel)\n",
     "    if b in R15_BATCHES:\n        return R15M.pack_source(b, rel)\n"
     "    if b in R16_BATCHES:\n        return R16M.pack_source(b, rel)\n"),
    ("    if b in R15_BATCHES:\n        return R15M.payload_source(b)   # round 15: LV's blocks_LV.md is staged in staging/LV/_work\n",
     "    if b in R15_BATCHES:\n        return R15M.payload_source(b)   # round 15: LV's blocks_LV.md is staged in staging/LV/_work\n"
     "    if b in R16_BATCHES:\n        return R16M.payload_source(b)   # round 16: SW's blocks_SW.md is staged in staging/SW/_work\n"),
    ("TOOL_PATCHES.update(R15M.TOOL_PATCHES)                  # round 15: LV's \"voyages\" blocks (tools/apply_core_patch_lv.py)\n",
     "TOOL_PATCHES.update(R15M.TOOL_PATCHES)                  # round 15: LV's \"voyages\" blocks (tools/apply_core_patch_lv.py)\n"
     "TOOL_PATCHES.update(R16M.TOOL_PATCHES)                  # round 16: SW's \"sunward\" blocks (tools/apply_core_patch_sw.py)\n"),
    # 3. staged / wanted / installed
    ("        return R15M.staged(b)   # round 15: LI never; the mirror HZ/staging/<B>\n",
     "        return R15M.staged(b)   # round 15: LI never; the mirror HZ/staging/<B>\n"
     "    if b in R16_BATCHES:\n        return R16M.staged(b)   # round 16: SP never; the mirror HZ/staging/<B>\n"),
    ("def r15_installed():\n    return sorted(installed_batches() & set(R15_BATCHES), key=R15_BATCHES.index)\n",
     "def r15_installed():\n    return sorted(installed_batches() & set(R15_BATCHES), key=R15_BATCHES.index)\n\n\n"
     "def no_r16():\n"
     "    \"\"\"Round 16: assemble.py --no-r16 / HZ_NO_R16=1 leaves every round-16 batch out of final/ (the round-15 assembly).\"\"\"\n"
     "    return '--no-r16' in sys.argv or os.environ.get('HZ_NO_R16') == '1'\n\n\n"
     "def r16_wanted(b):\n"
     "    \"\"\"Round 16: True when batch b may be gathered (round 16 and the rounds it is built on are not left out).\"\"\"\n"
     "    return b in R16_BATCHES and not no_r16() and r15_wanted(R15_BATCHES[0] if R15_BATCHES else b)\n\n\n"
     "def r16_installed():\n"
     "    return sorted(installed_batches() & set(R16_BATCHES), key=R16_BATCHES.index)\n"),
    # 4. gather: the whole unit on the whole round 15, the mirror current, DY's override file checked
    ("            and not (b in R14_BATCHES and not r14_wanted(b)) and not (b in R15_BATCHES and not r15_wanted(b))]\n",
     "            and not (b in R14_BATCHES and not r14_wanted(b)) and not (b in R15_BATCHES and not r15_wanted(b))\n"
     "            and not (b in R16_BATCHES and not r16_wanted(b))]\n"),
    ("        print('  round 15: the whole unit gathered (%d batches: %s); mirror current' % (len(r15g), ' '.join(r15g)))\n",
     "        print('  round 15: the whole unit gathered (%d batches: %s); mirror current' % (len(r15g), ' '.join(r15g)))\n"
     "    # round 16 (r16-census): the WHOLE unit or nothing, on top of the whole round 15; the mirror must be current; DY's\n"
     "    # sparse TechInfo file restates live technologies with Type + iCost only (R16_TOOLS.md section C)\n"
     "    r16g = [b for b in R16_BATCHES if b in gathered]\n"
     "    if r16g:\n"
     "        lack16 = R16M.lacking(r16g)\n"
     "        if lack16:\n"
     "            raise SystemExit('gather: %s. Stage the whole round, or leave it out (--no-r16). Nothing was gathered.'\n"
     "                             % '; '.join(lack16))\n"
     "        lack15_ = [b for b in R15_UNIT if not (staged(b) and b in gathered)]\n"
     "        if lack15_:\n"
     "            raise SystemExit('gather: round 16 is built on the whole round-15 game - round-15 batches not gathered: '\n"
     "                             '%s (no --no-r15 with round 16)' % ' '.join(lack15_))\n"
     "        mp16 = R16M.mirror_problems(r16g)\n"
     "        if mp16:\n"
     "            raise SystemExit('gather: the round-16 mirror HZ/staging is stale (%s) - run python content/r16/tools/'\n"
     "                             'sync_staging_r16.py sync --stage-b. Nothing was gathered.' % '; '.join(mp16[:4]))\n"
     "        for b in r16g:\n"
     "            md = os.path.join(S, 'staging', b, 'Modules', MODULE)\n"
     "            for f in sorted(os.listdir(md)) if os.path.isdir(md) else []:\n"
     "                if R16M.is_override_tech_file(f):\n"
     "                    op = R16M.override_problems(os.path.join(md, f))\n"
     "                    if op:\n"
     "                        raise SystemExit('gather: %s. Nothing was gathered.' % '; '.join(op))\n"
     "        print('  round 16: the whole unit gathered (%d batches: %s); mirror current' % (len(r16g), ' '.join(r16g)))\n"),
    # 5. install: refusals (no tech unit: only the whole unit onto the whole installed round 15)
    ("        print('round 15: final/ carries %d batches; installed now: %d; tech unit in the game: %s'\n"
     "              % (len(r15_final), len(r15_here), CU.unit_round(MOD)))\n",
     "        print('round 15: final/ carries %d batches; installed now: %d; tech unit in the game: %s'\n"
     "              % (len(r15_final), len(r15_here), CU.unit_round(MOD)))\n"
     "    # ---- round 16 (r16-census): the whole unit onto the WHOLE installed round 15 (round 15 in final/ counts); an\n"
     "    # installed round-16 batch must be in final/; no tech unit of its own (round 15's stays)\n"
     "    r16_final = [b for b in R16_BATCHES if in_final(b)]\n"
     "    r16_here = r16_installed()\n"
     "    if r16_final or r16_here:\n"
     "        gone16 = [b for b in r16_here if b not in r16_final]\n"
     "        if gone16:\n"
     "            raise SystemExit('install REFUSED: round-16 batches %s are installed but final/ does not carry them - remove '\n"
     "                             'round 16 first (python tools/integrate.py remove %s). Nothing was changed.'\n"
     "                             % (' '.join(gone16), ' '.join(r16_here)))\n"
     "        if r16_final:\n"
     "            lack16 = R16M.lacking(r16_final)\n"
     "            if lack16:\n"
     "                raise SystemExit('install REFUSED: final/ carries part of round 16 - %s. Nothing was changed.'\n"
     "                                 % '; '.join(lack16))\n"
     "            lack15i = [b for b in R15_UNIT if b not in installed_batches() and b not in r15_final]\n"
     "            if lack15i:\n"
     "                raise SystemExit('install REFUSED: round 16 installs onto the round-15 game - round-15 batches neither '\n"
     "                                 'installed nor in final/: %s. Nothing was changed.' % ' '.join(lack15i))\n"
     "        print('round 16: final/ carries %d batches; installed now: %d (no tech unit of its own; in the game: %s)'\n"
     "              % (len(r16_final), len(r16_here), CU.unit_round(MOD)))\n"),
    # 6. remove: refusals (round 16 first and whole; round 16 is later than every older round)
    ("    r15_here = r15_installed()\n    if r15_here and any(b not in R15_BATCHES and b in BATCHES for b in batches):\n",
     "    # round 16 (r16-census): nothing of round 15 or earlier goes while round 16 is installed; round 16 goes as ONE unit\n"
     "    # (no tech unit: nothing is swapped back)\n"
     "    r16_here = r16_installed()\n"
     "    if r16_here and any(b not in R16_BATCHES and b in BATCHES for b in batches):\n"
     "        raise SystemExit('remove REFUSED: round 16 is installed (%d batches) - remove round 16 first:\\n  python '\n"
     "                         'tools/integrate.py remove %s\\nthen the earlier round. Nothing was changed.'\n"
     "                         % (len(r16_here), ' '.join(r16_here)))\n"
     "    if r16_here and [b for b in r16_here if b not in batches] and [b for b in batches if b in R16_BATCHES]:\n"
     "        raise SystemExit('remove REFUSED: round 16 goes as ONE unit - name every installed round-16 batch:\\n  python '\n"
     "                         'tools/integrate.py remove %s\\nNothing was changed.' % ' '.join(r16_here))\n"
     "    r15_here = r15_installed()\n"
     "    if r15_here and any(b not in R15_BATCHES and b not in R16_BATCHES and b in BATCHES for b in batches):\n"),
    ("    if r14_here and any(b not in R14_BATCHES and b not in R15_BATCHES and b in BATCHES for b in batches):\n",
     "    if r14_here and any(b not in R14_BATCHES and b not in R15_BATCHES and b not in R16_BATCHES and b in BATCHES\n"
     "                        for b in batches):\n"),
    ("    if r13_here and any(b not in R13_BATCHES and b not in R14_BATCHES and b not in R15_BATCHES and b in BATCHES\n",
     "    if r13_here and any(b not in R13_BATCHES and b not in R14_BATCHES and b not in R15_BATCHES and b not in R16_BATCHES\n"
     "                        and b in BATCHES\n"),
    ("    if r12_here and any(b not in R12_BATCHES and b not in R13_BATCHES and b not in R14_BATCHES and b not in R15_BATCHES\n"
     "                        and b in BATCHES\n",
     "    if r12_here and any(b not in R12_BATCHES and b not in R13_BATCHES and b not in R14_BATCHES and b not in R15_BATCHES\n"
     "                        and b not in R16_BATCHES and b in BATCHES\n"),
    ("    if any(b in R15_BATCHES for b in batches):\n        print(SAVE_NOTE_R15)\n",
     "    if any(b in R16_BATCHES for b in batches):\n        print(SAVE_NOTE_R16)\n"
     "    if any(b in R15_BATCHES for b in batches):\n        print(SAVE_NOTE_R15)\n"),
]

if __name__ == '__main__':
    sys.exit(patchkit.run('tools/integrate.py', MARK, EDITS, sys.argv[1:], new_files=NEW_FILES))
