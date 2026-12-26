"""Round 15's hooks in tools/integrate.py (r14-tools, Stage B preparation 2026-12-06). With them integrate knows the
round name "voyages" (LV's two fenced blocks through tools/apply_core_patch_lv.py, payload staging/LV/_work/blocks_LV.md
-> final/patches/LV), LV's and LO's pack files, round 15 as ONE install unit LV LO LT LH LW LK LS LP on top of the
installed round 14, and its remove command `python tools/integrate.py remove LV LO LT LH LW LK LS LP` (the archived
round-14 tech unit tools/tech_units/r14 comes back). New files copied into tools/ by apply: hz_r15.py,
apply_core_patch_lv.py, archive_r14_unit_r15.py (content/r15/tools/_stageb/new_tools). See patchkit.py."""
import os
import sys
import patchkit

MARK = "spec_from_file_location('hz_r15_tools'"
NEW_FILES = dict((f, os.path.join(patchkit.NEW_TOOLS, f)) for f in ('hz_r15.py', 'apply_core_patch_lv.py',
                                                                      'archive_r14_unit_r15.py'))
R14_NOTE_END = ("SAVE_NOTE_R14 = ('NOTE: saves made while round 14 was installed hold round-14 technology, building and civic "
                "Types and '\n                 'CANNOT be loaded after this removal. Saves from before the round-14 "
                "install and new games are fine.')\n")
EDITS = [
    # 1. the registry, after round 14's
    (R14_NOTE_END, R14_NOTE_END +
     "# Round 15 \"The Long Voyages\" (r14-tools, Stage B): the codes of content/r15/BATCHES_R15.tsv (tools/hz_r15.py), every\n"
     "# row (LI, pictures only, is registered but never staged), after round 14's. ONE install unit (DECISIONS_R15 9): LV\n"
     "# LO LT LH LW LK LS LP + the round-15 tech unit (content/r15/weave/out, the SIXTH generation) go in and out together;\n"
     "# remove = python tools/integrate.py remove LV LO LT LH LW LK LS LP. HZ/staging/<B> is a mirror of\n"
     "# content/r15/staging/<B> (content/r15/tools/sync_staging_r15.py). The round name is \"voyages\": LV's fenced blocks in\n"
     "# CvRandomEventInterface.py and init.xml (tools/apply_core_patch_lv.py). --no-r15 / HZ_NO_R15=1 leaves round 15 out.\n"
     "# loaded BY PATH: content/r15/tools has a module of the same name (the round's author tools); a validator run from\n"
     "# there imports integrate (hz_validate.python_hook_known) with that hz_r15 already in sys.modules (sandbox\n"
     "# rehearsal 2026-12-06: AttributeError CODES)\n"
     "import importlib.util as _ilu15     # noqa: E402\n"
     "_sp15 = _ilu15.spec_from_file_location('hz_r15_tools', os.path.join(HERE, 'hz_r15.py'))\n"
     "R15M = _ilu15.module_from_spec(_sp15)\n"
     "_sp15.loader.exec_module(R15M)\n"
     "_r15_codes = list(R15M.CODES)\n"
     "_r15_clash = [c for c in _r15_codes if c in BATCHES]\n"
     "if _r15_clash:\n"
     "    raise SystemExit('tools/integrate.py: BATCHES_R15.tsv names codes of earlier rounds (%s) - the registry must use new '\n"
     "                     'codes' % ' '.join(_r15_clash))\n"
     "BATCHES += _r15_codes\n"
     "R15_BATCHES = list(_r15_codes)\n"
     "R15_DROPPED = set(R15M.DROPPED)\n"
     "R15_UNIT = list(R15M.UNIT)\n"
     "SAVE_NOTE_R15 = ('NOTE: saves made while round 15 was installed hold round-15 technology, building, project and event '\n"
     "                 'Types and CANNOT be loaded after this removal (the voyages record in a save is left unread). Saves '\n"
     "                 'from before the round-15 install and new games are fine.')\n"),
    # 1b. the pack's own art folders: + Art/Interface/Screens/Horizons (LO's screen plate) - so that remove deletes the
    #     plate with LO (art_refs / PACK_ART) and install prunes a stale one (sandbox rehearsal 2026-12-06: the plate
    #     stayed behind after remove)
    ("              ('art', 'Units', MODULE))          # round 8: batch WA's animal re-skins (art/Units/Horizons/Animals/...)\n",
     "              ('art', 'Units', MODULE),          # round 8: batch WA's animal re-skins (art/Units/Horizons/Animals/...)\n"
     "              ('art', 'Interface', 'Screens', MODULE))   # round 15: LO's screen plate (Art/Interface/Screens/Horizons)\n"),
    # 2. pack files, payload, layout
    ("NEW_LAYOUT = set(R12_BATCHES) | set(R13_BATCHES)    # batches with round 12's staging layouts (pack_source, payload)\n",
     "NEW_LAYOUT = set(R12_BATCHES) | set(R13_BATCHES)    # batches with round 12's staging layouts (pack_source, payload)\n"
     "# round 15 (r14-tools): LV's and LO's pack files (staging/<B>/Python/Contrib), LV's payload (staging/LV/_work)\n"
     "PACK_FILES.update(R15M.PACK_FILES)\n"
     "PATCH_PAYLOAD.update(R15M.PATCH_PAYLOAD)\n"
     "NEW_LAYOUT |= set(R15_BATCHES)\n"),
    ("    if b in R13_BATCHES:\n        return R13M.pack_source(b, rel)\n    p = os.path.join(S, 'staging', b, *rel.split('/'))\n",
     "    if b in R13_BATCHES:\n        return R13M.pack_source(b, rel)\n"
     "    if b in R15_BATCHES:\n        return R15M.pack_source(b, rel)\n"
     "    p = os.path.join(S, 'staging', b, *rel.split('/'))\n"),
    ("    d = os.path.join(S, 'staging', b, 'Python')\n    if b in NEW_LAYOUT and not all(",
     "    if b in R15_BATCHES:\n        return R15M.payload_source(b)   # round 15: LV's blocks_LV.md is staged in staging/LV/_work\n"
     "    d = os.path.join(S, 'staging', b, 'Python')\n    if b in NEW_LAYOUT and not all("),
    ("TOOL_PATCHES.update(R13M.TOOL_PATCHES)                  # round 13: DT's blocks (tools/apply_core_patch_dt.py)\n",
     "TOOL_PATCHES.update(R13M.TOOL_PATCHES)                  # round 13: DT's blocks (tools/apply_core_patch_dt.py)\n"
     "TOOL_PATCHES.update(R15M.TOOL_PATCHES)                  # round 15: LV's \"voyages\" blocks (tools/apply_core_patch_lv.py)\n"),
    # 3. staged / wanted / installed
    ("        return R14M.staged(b)   # round 14: reserved codes never; the mirror HZ/staging/<B>\n",
     "        return R14M.staged(b)   # round 14: reserved codes never; the mirror HZ/staging/<B>\n"
     "    if b in R15_BATCHES:\n        return R15M.staged(b)   # round 15: LI never; the mirror HZ/staging/<B>\n"),
    ("def r14_installed():\n    return sorted(installed_batches() & set(R14_BATCHES), key=R14_BATCHES.index)\n",
     "def r14_installed():\n    return sorted(installed_batches() & set(R14_BATCHES), key=R14_BATCHES.index)\n\n\n"
     "def no_r15():\n"
     "    \"\"\"Round 15: assemble.py --no-r15 / HZ_NO_R15=1 leaves every round-15 batch out of final/ (the round-14 assembly).\"\"\"\n"
     "    return '--no-r15' in sys.argv or os.environ.get('HZ_NO_R15') == '1'\n\n\n"
     "def r15_wanted(b):\n"
     "    \"\"\"Round 15: True when batch b may be gathered (round 15 and the rounds it is built on are not left out).\"\"\"\n"
     "    return b in R15_BATCHES and not no_r15() and r14_wanted(R14_BATCHES[0] if R14_BATCHES else b)\n\n\n"
     "def r15_installed():\n"
     "    return sorted(installed_batches() & set(R15_BATCHES), key=R15_BATCHES.index)\n"),
    # 4. the tech unit generation
    ("    if any(b in R14_BATCHES for b in batches):\n        return 14\n",
     "    # round 15 (r14-tools): 15 for any round-15 batch (content/r15/weave/out = round 14's technologies + round 15's 9;\n"
     "    # the installed round-14 unit is archived in tools/tech_units/r14)\n"
     "    if any(b in R15_BATCHES for b in batches):\n        return 15\n"
     "    if any(b in R14_BATCHES for b in batches):\n        return 14\n"),
    # 5. gather: the whole unit on the whole round 14, the mirror current
    ("            and not (b in R14_BATCHES and not r14_wanted(b))]\n",
     "            and not (b in R14_BATCHES and not r14_wanted(b)) and not (b in R15_BATCHES and not r15_wanted(b))]\n"),
    ("        print('  round 14: the whole unit gathered (%d batches: %s); mirror current' % (len(r14g), ' '.join(r14g)))\n",
     "        print('  round 14: the whole unit gathered (%d batches: %s); mirror current' % (len(r14g), ' '.join(r14g)))\n"
     "    # round 15 (r14-tools): the WHOLE unit or nothing, on top of the whole round 14; the mirror must be current\n"
     "    r15g = [b for b in R15_BATCHES if b in gathered]\n"
     "    if r15g:\n"
     "        lack15 = R15M.lacking(r15g)\n"
     "        if lack15:\n"
     "            raise SystemExit('gather: %s. Stage the whole round, or leave it out (--no-r15). Nothing was gathered.'\n"
     "                             % '; '.join(lack15))\n"
     "        lack14_ = [b for b in R14_UNIT if not (staged(b) and b in gathered)]\n"
     "        if lack14_:\n"
     "            raise SystemExit('gather: round 15 is built on the whole round-14 game - round-14 batches not gathered: '\n"
     "                             '%s (no --no-r14 with round 15)' % ' '.join(lack14_))\n"
     "        mp15 = R15M.mirror_problems(r15g)\n"
     "        if mp15:\n"
     "            raise SystemExit('gather: the round-15 mirror HZ/staging is stale (%s) - run python content/r15/tools/'\n"
     "                             'sync_staging_r15.py sync --stage-b. Nothing was gathered.' % '; '.join(mp15[:4]))\n"
     "        print('  round 15: the whole unit gathered (%d batches: %s); mirror current' % (len(r15g), ' '.join(r15g)))\n"),
    ("                            else ' of content/r14/weave: the round-14 unit must hold every round-14 technology' if rnd == 14\n",
     "                            else ' of content/r14/weave: the round-14 unit must hold every round-14 technology' if rnd == 14\n"
     "                            else ' of content/r15/weave: the round-15 unit must hold every round-15 technology' if rnd == 15\n"),
    # 6. check: generations
    ("    fin_gen = 'r14' if any(in_final(b) for b in R14_BATCHES) else",
     "    fin_gen = 'r15' if any(in_final(b) for b in R15_BATCHES) else 'r14' if any(in_final(b) for b in R14_BATCHES) else"),
    ("                and not (CU.unit_round(MOD) == 'r14' and r14_installed()):\n",
     "                and not (CU.unit_round(MOD) in ('r14', 'r15') and r14_installed()):\n"),
    ("    if a1 and gen not in ('r12', 'r14'):     # round 14: its unit carries round 12's technologies unchanged\n",
     "    if a1 and gen not in ('r12', 'r14', 'r15'):     # rounds 14, 15: their units carry round 12's technologies unchanged\n"),
    # 7. install: refusals
    ("        print('round 14: final/ carries %d batches; installed now: %d; tech unit in the game: %s'\n"
     "              % (len(r14_final), len(r14_here), CU.unit_round(MOD)))\n",
     "        print('round 14: final/ carries %d batches; installed now: %d; tech unit in the game: %s'\n"
     "              % (len(r14_final), len(r14_here), CU.unit_round(MOD)))\n"
     "    # ---- round 15 (r14-tools): the whole unit onto the WHOLE installed round 14; an installed round-15 batch must be in\n"
     "    # final/; the archived round-14 tech unit (tools/tech_units/r14) must be whole - it is what remove puts back\n"
     "    r15_final = [b for b in R15_BATCHES if in_final(b)]\n"
     "    r15_here = r15_installed()\n"
     "    if r15_final or r15_here:\n"
     "        gone15 = [b for b in r15_here if b not in r15_final]\n"
     "        if gone15:\n"
     "            raise SystemExit('install REFUSED: round-15 batches %s are installed but final/ does not carry them - remove '\n"
     "                             'round 15 first (python tools/integrate.py remove %s). Nothing was changed.'\n"
     "                             % (' '.join(gone15), ' '.join(r15_here)))\n"
     "        if r15_final:\n"
     "            lack15 = R15M.lacking(r15_final)\n"
     "            if lack15:\n"
     "                raise SystemExit('install REFUSED: final/ carries part of round 15 - %s. Nothing was changed.'\n"
     "                                 % '; '.join(lack15))\n"
     "            lack14i = [b for b in R14_UNIT if b not in installed_batches() and b not in r14_final]\n"
     "            if lack14i:\n"
     "                raise SystemExit('install REFUSED: round 15 installs onto the round-14 game - round-14 batches neither '\n"
     "                                 'installed nor in final/: %s. Nothing was changed.' % ' '.join(lack14i))\n"
     "            if CU.archive_problems(CU.R14_UNIT):\n"
     "                raise SystemExit('install REFUSED: the archived round-14 tech unit (tools/tech_units/r14) is missing or '\n"
     "                                 'damaged (%s) - python tools/archive_r14_unit_r15.py. Nothing was changed.'\n"
     "                                 % '; '.join(CU.archive_problems(CU.R14_UNIT)))\n"
     "        print('round 15: final/ carries %d batches; installed now: %d; tech unit in the game: %s'\n"
     "              % (len(r15_final), len(r15_here), CU.unit_round(MOD)))\n"),
    # 8. remove: the swap target and its archive
    ("    # round 14 (r14-tools): no round-14 batch stays while the round-14 unit is installed -> the archived round-12 unit\n",
     "    # round 15 (r14-tools): no round-15 batch stays while the round-15 unit is installed -> the archived round-14 unit\n"
     "    # (tools/tech_units/r14) comes back; 'r14' in a half state: a swap back interrupted after the module file\n"
     "    if not (stay & set(R15_BATCHES)) and (gen == 'r15' or (gen == 'r14' and any(b in R15_BATCHES for b in batches) and\n"
     "                                                           CU.tech_state(MOD)['kind'] == 'half')):\n"
     "        return 'r14'\n"
     "    if stay & set(R15_BATCHES):\n"
     "        return None\n"
     "    # round 14 (r14-tools): no round-14 batch stays while the round-14 unit is installed -> the archived round-12 unit\n"),
    ("    return CU.R12_UNIT if target == 'r12' else",
     "    return CU.R14_UNIT if target == 'r14' else CU.R12_UNIT if target == 'r12' else"),
    # 9. remove: refusals (round 15 first and whole; round 15 is later than every older round)
    ("    r14_here = r14_installed()\n    if r14_here and any(b not in R14_BATCHES and b in BATCHES for b in batches):\n",
     "    # round 15 (r14-tools): nothing of round 14 or earlier goes while round 15 is installed; round 15 goes as ONE unit\n"
     "    # (DECISIONS_R15 9) and takes its tech unit with it (the archived round-14 unit comes back)\n"
     "    r15_here = r15_installed()\n"
     "    if r15_here and any(b not in R15_BATCHES and b in BATCHES for b in batches):\n"
     "        raise SystemExit('remove REFUSED: round 15 is installed (%d batches) - remove round 15 first:\\n  python '\n"
     "                         'tools/integrate.py remove %s\\nthen the earlier round. Nothing was changed.'\n"
     "                         % (len(r15_here), ' '.join(r15_here)))\n"
     "    if r15_here and [b for b in r15_here if b not in batches] and [b for b in batches if b in R15_BATCHES]:\n"
     "        raise SystemExit('remove REFUSED: round 15 goes as ONE unit (DECISIONS_R15 9) - name every installed round-15 '\n"
     "                         'batch:\\n  python tools/integrate.py remove %s\\nNothing was changed.' % ' '.join(r15_here))\n"
     "    r14_here = r14_installed()\n"
     "    if r14_here and any(b not in R14_BATCHES and b not in R15_BATCHES and b in BATCHES for b in batches):\n"),
    ("    if r13_here and any(b not in R13_BATCHES and b not in R14_BATCHES and b in BATCHES for b in batches):\n",
     "    if r13_here and any(b not in R13_BATCHES and b not in R14_BATCHES and b not in R15_BATCHES and b in BATCHES\n"
     "                        for b in batches):\n"),
    ("    if r12_here and any(b not in R12_BATCHES and b not in R13_BATCHES and b not in R14_BATCHES and b in BATCHES\n",
     "    if r12_here and any(b not in R12_BATCHES and b not in R13_BATCHES and b not in R14_BATCHES and b not in R15_BATCHES\n"
     "                        and b in BATCHES\n"),
    ("                                                                     else 'the round-14 files go and round 12\\'s unit '\n",
     "                                                                     else 'the round-15 files go and round 14\\'s unit '\n"
     "                                                                     'comes back' if target == 'r14' else\n"
     "                                                                     'the round-14 files go and round 12\\'s unit '\n"),
    ("            gone_r = '14' if target == 'r12' else",
     "            gone_r = '15' if target == 'r14' else '14' if target == 'r12' else"),
    ("    if any(b in R14_BATCHES for b in batches):\n        print(SAVE_NOTE_R14)\n",
     "    if any(b in R15_BATCHES for b in batches):\n        print(SAVE_NOTE_R15)\n"
     "    if any(b in R14_BATCHES for b in batches):\n        print(SAVE_NOTE_R14)\n"),
    ("    if any(b in R14_BATCHES for b in batches) and not r14_installed():\n",
     "    if any(b in R15_BATCHES for b in batches) and not r15_installed():\n"
     "        # round 15: the archived round-14 unit whole in the game again\n"
     "        if CU.unit_round(MOD) != 'r14' or CU.tech_state(MOD)['kind'] != 'installed':\n"
     "            print('  !!! the tech unit is %s / %s, not the archived round-14 unit, whole' % (CU.unit_round(MOD),\n"
     "                                                                                         CU.tech_state(MOD)['kind']))\n"
     "            raise SystemExit(1)\n"
     "    if any(b in R14_BATCHES for b in batches) and not r14_installed():\n"),
]

if __name__ == '__main__':
    sys.exit(patchkit.run('tools/integrate.py', MARK, EDITS, sys.argv[1:], new_files=NEW_FILES))
