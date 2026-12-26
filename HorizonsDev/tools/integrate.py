# -*- coding: utf-8 -*-
"""Assemble and install the Horizons module.

    python integrate.py gather            staging/<batch>/... -> final/Assets/...   (module xml + text only)
    python integrate.py retrofit          write final copies of the FutureBuildings files with MovieDefineTag lines added
    python integrate.py fonts             round 7: final/Assets/res/Fonts = the game font textures with the new glyph cells
    python integrate.py check             list what would be installed and any conflict with existing mod files;
                                          exit 1 when the tech unit is in a half state
    python integrate.py install           copy final/Assets into the mod, register the module in the MLF, install the staged
                                          Sol map script (final/PrivateMaps), apply the megastructure scaling fix
                                          (backups *.pre-horizons.bak)
    python integrate.py uninstall         restore every *.pre-horizons.bak and delete the Horizons folders
    python integrate.py remove <batches> [--force]      take single batches out of the installed pack

Nothing outside the scratch folder is touched by gather / retrofit / fonts / check.

Round 6 extension (3D landmark models): gather also copies a batch's finished art from staging/<batch>/Assets/art/...
to final/Assets/art/... (install then copies it like everything else under final/Assets); uninstall also deletes
Assets/art/Terrain/Horizons (the landmark models); artcheck also checks <ModelFile> and <VarietyButton> paths.

Round 6 "Atlas" (tools engineer, 2026-11-13):
  * BATCHES has the round-6 codes (gather skips batches that are not staged).
  * Python payload: staging/<batch>/Python/<path> -> final/Assets/Python/<path>, only for files listed in PACK_FILES
    (pack-owned single files outside the Horizons folders - install copies them without a backup, uninstall deletes them).
  * Core patches at install, after the files are in place: staging/AY/_work/apply_core_patch_ay.py apply (natural-wonder
    quota, volcano guard, event wrappers) and tools/core_patch.py apply (Culturally Linked Starts coordinates and
    female leaders of every batch with a core_patch_<B>.tsv). Both are checked BEFORE anything is copied; both keep the
    original as *.pre-horizons.bak, which uninstall restores.
  * install / uninstall / remove refuse while Civ4BeyondSword.exe is running.
  * remove <batches>: refuses when an installed batch that stays refers to a Type of a removed batch (e.g. AN without
    AB / AV); reverts AY's patches (and deletes HzAtlas.py) when AY goes, takes AP / AQ's core-patch blocks out, and
    deletes the 3D-model files a removed batch ships (staging/<B>/Assets/art) from Assets/art.

Round 7 "Tapestry" (tools engineer, 2026-11-14; details and proofs in tools/R7_TOOLS.md, section "Install"):
  * BATCHES has the round-7 codes. Core-patch scripts are found generically: every staged batch's
    _work/apply_core_patch_*.py that takes --root (AY, TX) is checked before the install and applied after the files.
  * THE TECH UNIT (tools/core_units.py): the module tech file and the patch of the core tech file are one unit.
      gather    takes the module tech file, the weave's placeholder texts (only the keys no gathered batch defines)
                and a copy of the whole weave output (final/weave: the patch script and its data as they were when
                final/ was assembled) from content/r7/weave/out; a tech file in a batch's staging folder is refused;
                every TECH_HZ_* the gathered files name must be defined by the gathered tech file.
      install   plays the unit on a scratch copy first (apply, apply again, revert = original bytes, every prerequisite
                name resolves); takes an old patch off before the module file changes; copies the files (module tech
                file among them); applies the patch last. An interruption can only leave "module file without patch"
                (the game loads); check names it, install repairs it.
      remove    batch TX: the patch comes off first, then the files go. Refused while any batch that stays names a
                TECH_HZ_* (the general Type rule) or carries the texts of technologies that stay.
      uninstall the core tech file is put back from its backup and verified before the module folder is deleted.
  * THE FONT UNIT: `fonts` writes final/Assets/res/Fonts/GameFont.tga and GameFont_75.tga (the ORIGINAL textures plus
    the glyph cells of the gathered resources: painted glyph, else the reduced icon); install replaces the mod's two
    files (backup first), uninstall and `remove TR` put the originals back.
  * remove is now exact: the removed batches' pictures and their entries in the three shared generated art-define
    files go too (only what nothing that stays refers to), so the pack's folders are as they were before those
    batches were installed.
  * RE-HOMES of the pack's own buildings (tools/rehome_apply.py, mode "own") are edits of EARLIER batches' XML: the
    PrereqTech line is changed in place and marked `<!-- hz-rehome r7: was TECH_OLD -->`. When batch TX is removed,
    every such line in the installed files is put back to `<PrereqTech>TECH_OLD</PrereqTech>` (the line as it was),
    and the Type rule does not count those lines against the removal.
  * SAVES: a game saved after any team owned or queued a round-7 technology cannot be loaded once the technologies
    are removed (ENGINE_FACTS_R7_TECH section 5). remove / uninstall say so. A "tombstone" mode (keep the Types as
    disabled technologies) is NOT built; its place is marked in remove_batches().

Round 8 "Crescendo" (integration engineer, 2026-11-15; details and proofs in tools/R8_TOOLS.md):
  * BATCHES has the round-8 codes (R8_BATCHES). New module file kinds need nothing here: gather copies every *.xml of a
    batch's Modules/Horizons and GameText folders; validate_r8.py checks the kinds.
  * THE TECH UNIT has two generations with the same file names (tools/core_units.py): round 7's, ARCHIVED in
    tools/tech_units/r7 (exactly what the round-7 install put in), and round 8's extended weave content/r8/weave/out
    (round 7's 141 technologies unchanged + round 8's). gather takes round 8's as soon as any round-8 batch is gathered,
    else round 7's archive. install swaps the units with the round-7 machinery (old patch off, module file first,
    files, new patch). remove <round-8 batches> that leaves no round-8 batch but keeps TX puts the ARCHIVED round-7
    unit back: patch off, round-8 files out, round-8 re-home marks put back, then the round-7 module tech file and its
    patch (core file verified against the archive) - the round-7 state byte for byte.
  * BATCH DA ships only with DV DG DC DK (install checklist 18): gather refuses DA without all four; gather, check and
    remove refuse / report a VICTORY_HZ_* without a threshold building (no condition = every team wins at turn 11), and
    a second module victory file (Horizons_DA_CIV4VictoryInfo.xml must be the only one).
  * DA's Python: HzCrescendo.py and HzCrescendoData.py are pack files (PACK_FILES); the wrappers and the two screen /
    HzTapestry patches are applied by the tools-side script tools/apply_core_patch_da.py (TOOL_PATCHES), its payload
    gathered into final/patches/DA; final/'s HzTapestry.py is gathered already patched (TX's script rewrites the file at
    every install, DA's script - run after it - patches it again, so the verification holds).
  * RE-HOMES of round 8 (tools/rehome_apply_r8.py): merge entries in batch DA's zDepend files; pack lines marked
    `<!-- hz-rehome r8: was TECH_OLD -->` go back when DA is removed (r7 marks with TX, as before).
  * SAVES: a game saved with round 8 holds round-8 technology, unit and other Types; after `remove <round-8 batches>`
    it cannot be loaded (for units a hard load error). remove / uninstall say so.

Round 9 "Firmament" (integration engineer, 2026-11-16; details and proofs in tools/R9_TOOLS.md):
  * BATCHES has the round-9 codes (R9_BATCHES: BS BL BM BI BE BH BC BG BZ BR BX BY BQ, BA = the round's Python, BK =
    guide pages); R8_BATCHES ends before them. No technologies: the tech unit stays round 8's (unit_round_for).
  * THE ROUND-8 STATE: a round-9 install onto the installed round-8 game first archives every round-8 file it replaces
    (the shared generated art-define files, the two fonts, ...; keyed on the newest round-8 fingerprint) in
    backups/r8_state; `remove` of the last round-9 batch puts them back byte for byte. Round 7's archive is not touched.
  * remove refuses a round-8 (or earlier) batch while a round-9 batch is installed - round 9 goes first.
  * FONTS: BR's resources have glyph cells in font row 13 (FontButtonIndex -100 ... -87; tools/core_units.py accepts
    -100 ... -1 for EMPTY cells of rows 13, 14 and 16, never the extra symbols); `remove BR` alone builds the fonts again
    for what stays.
  * MODELS: gather --standins points an art define of a round-9 batch whose Horizons model is not delivered at a donor
    model of the game (DONOR_MODELS; final/MODEL_STANDINS.txt); artcheck lists round-8 and round-9 donor models.
  * a round-9 delivered art file may not have the path of a file of the round-8 game (gather: BAD).
  * BATCH BA (the Lodes survey): HzFirmament.py is a pack file, wrappers_BA.py / patch_hztapestry_BA.md its payload
    (final/patches/BA); its STAGED script staging/BA/_work/apply_core_patch_ba.py runs after TX's and DA's (BATCHES
    order): wrappers in CvRandomEventInterface.py ("original, DA, BA, TX, AY"), two insertions in HzTapestry.py; gather
    patches final/'s HzTapestry.py the same way. `remove TX` (any round-7 or round-8 batch) is refused while BA or any
    round-9 batch is installed (DECISIONS_R9 24).

Round 10 "Strata" (tools engineer r10-tools, 2026-11-16/17; details and proofs in tools/R10_TOOLS.md):
  * BATCHES has the round-10 codes (R10_BATCHES: GX GW GS GL GO = content, GE = the DLL's texts and the option's, GU =
    texts + its core patch of three core text files, GK = guide pages); R9_BATCHES ends before them. No technologies.
  * ROUND 10 IS ONE UNIT with the engine: install switches the DLL to a rebuilt8 variant FIRST (install --dll <name>,
    or HZ_R10_DLL; default "rebuilt8"), through engine/dllswap.py's own code (tools/strata_unit.py), and writes down
    what was in use before (backups/r10_engine.json); the files and core patches follow. A round-10 DLL with no round-10
    content plays as rebuilt7g (option-off parity, decision 11 Q7), so every stop leaves a game that loads.
  * the core changes: GX's schema script (staged), tools/apply_core_patch_r10.py (TOOL_PATCHES['GX']: the game option
    as the LAST entry, the GENERATED plot-art file from final/strata, the Assets Python lines of strata_py_patch.py),
    GU's text script (staged; a batch without Modules/ - its script is found for round-10 batches).
  * gather: GX ships only with GW (the Sea Mill's upgrade names GW's Offshore Wind Farm) and GE (the option's texts);
    every other round-10 batch only with GX; round 10 only on top of round 9 (all of it in final/). The plot-art file
    is generated against the ORIGINAL live file into final/strata (with its source hash); final/'s HzAtlas.py carries
    strata_py_patch.py's line (as the install leaves it). --no-r10 (or HZ_NO_R10=1) leaves round 10 out.
  * install refuses round 10 unless round 9 is installed; archives the round-9 files it replaces (backups/r9_state,
    keyed on fingerprint_after_install_r9.json); `remove` of round 10 puts them back and the DLL last.
  * remove: no round-9 (or earlier) batch while a round-10 batch is installed; the round-10 content (GX GW GS GL GO GE)
    goes only as a whole (with GU and GK); GU or GK alone may go. `engine [status | use <variant>]` refuses a
    non-rebuilt8 DLL while round 10 is installed.

Round 11 "Grandeur" (tools-B, 2026-11-28; tools/R11_TOOLS.md, tools/INSTALL_PLAN_R11.md):
  * BATCHES += the codes of content/r11/BATCHES_R11.tsv in its order (R11_BATCHES; every row, a "dropped" one is never
    staged() and so never gathered); R10_BATCHES ends before them. The literal list above stays rounds 1-10.
  * THE TECH UNIT, third generation: any round-11 batch -> content/r11/weave/out (round 8's 316 technologies unchanged
    + round 11's), same file names; the installed round-8 unit is archived in tools/tech_units/r8
    (tools/archive_r8_unit_r11.py). gather, install and test_stage REFUSE round 11 while the plan is not final (the
    marker content/r11/TECH_PLAN_R11.final; HZ_R11_PLAN_PROVISIONAL=1 only with HZ_MOD_ROOT); the last round-11 batch
    out swaps the archived round-8 unit back (swap_target 'r8').
  * install onto the WHOLE installed round 10 only; the round-10 files it replaces go to backups/r10_state first, keyed on
    a fresh tools/fingerprint_before_install_r11.json (install refuses without it); the engine stays as recorded.
  * remove: nothing of rounds 7-10 while a round-11 batch is installed; round 11 may go in parts (dependents() and the
    tech texts decide); the last round-11 batch out puts the round-10 files back, then round 8's tech unit. SAVE_NOTE_R11.
  * shared ("fixed") Types (traditions, capstones, CIVICOPTION_HZ_*) must come with their owner batch (gather / check).
  * batch LG: HzGrandeur.py is a PACK_FILE (optional while unwritten), wrappers_LG.py an optional payload, its staged
    _work/apply_core_patch_lg.py runs last (BATCHES order) and may define gather_final(final_assets, payload_dir) for a
    pack file it edits; LG also owns round 11's re-homes (REHOME_OWNERS['r11'], tools/rehome_apply_r11.py).
  * --no-r11 / HZ_NO_R11=1 (assemble, gather): round 11 left out - the round-10 final as before (proof R11_TOOLS.md).

Round 12 "Worldwright" (r12-tools, 2026-12-01; tools/R12_TOOLS.md, tools/INSTALL_PLAN_R12.md):
  * BATCHES += the codes of content/r12/BATCHES_R12.tsv (tools/hz_r12.py; R12_BATCHES, R12_ACT1/2/3); R11_BATCHES ends
    before them. A round-12 batch is staged() with module XML / texts, a model table + art (Act II) or Python (Act III).
  * ACTS install and remove separately: assemble / gather --r12-acts=I,II,III (HZ_R12_ACTS; default all), --no-r12.
    Act I ships with KT (its technologies' texts) and makes the tech unit round 12's (content/r12/weave/out, the FOURTH
    generation; the installed round-11 unit is archived in tools/tech_units/r11 by tools/archive_r11_unit_r12.py) and
    needs a rebuilt15 DLL (install --dll <name>; backups/r12_engine.json keeps the DLL before Act I); Act II = model
    files + the shared building art define written by art/build_art.py pack --skyline=<model batches>; Act III = JK's
    pack files (staged under staging/JK/Assets/...) + tools/apply_core_patch_jk.py (payload final/patches/JK).
  * install: onto the installed round 11 only; the first round-12 install archives the round-11 files it replaces
    (backups/r11_state, keyed on tools/fingerprint_before_install_r12.json), later acts add what they replace; an
    installed round-12 batch that final/ does not carry is refused (remove it first).
  * remove: nothing of round 11 or earlier while round 12 is installed; any act alone; a model batch's art defines go
    back to the empty template BEFORE its models are deleted (tools/skyline_unit.revert_live); the last Act I batch out
    puts the DLL and the round-11 unit back, the last round-12 batch out the round-11 files.
  * uninstall: the round-12 core patches are reverted by their scripts before the *.pre-horizons.bak restore (JK's
    blocks share CvMainInterface.py with the city governor's).
  * re-homes onto round-12 technologies are lines marked "hz-rehome r12" (owner KT, tools/rehome_r12.py); gather takes
    them back in final/ when Act I is not gathered.

Round 17 "Mosaic" (r17-tools; content/r17/INSTALL_R17.md): buildings only - FP FQ FH FL FM FR FI FT FU FO FS and
the generated guide FG are ONE unit on top of the whole round 16 (tools/hz_r17.py; mirror HZ/staging/<B> of
content/r17/staging/<B>). --no-r17 / HZ_NO_R17=1 leaves it out. Remove: remove FP FQ FH FL FM FR FI FT FU FO FS FG.
"""
import os, re, shutil, subprocess, sys, csv, filecmp, json

HERE = os.path.dirname(os.path.abspath(__file__))
S = os.path.dirname(HERE)
MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
# Sandbox tests (round 6): HZ_MOD_ROOT=<a copy of the mod's Assets + PrivateMaps> makes install / uninstall / remove and
# the core-patch scripts work on that copy instead of the game.
REAL_MOD = MOD
MOD = os.environ.get('HZ_MOD_ROOT') or MOD
ASSETS = os.path.join(MOD, 'Assets')
# HZ_FINAL_ROOT=<folder>: install / check another assembled final (e.g. a kept copy: HZ\backups\final_r8_1546 puts the
# game back to that install). Default HZ\final.
FINAL_ROOT = os.environ.get('HZ_FINAL_ROOT') or os.path.join(S, 'final')
FINAL = os.path.join(FINAL_ROOT, 'Assets')
BATCHES = ['HP', 'HA', 'HC', 'HR', 'HI', 'HT', 'HN', 'HL', 'IG', 'RS', 'EV', 'PD', 'UN', 'XX',
           'EE', 'EL', 'LD', 'FW', 'UA', 'PJ', 'XY',     # second row: round 2 (2026-11-11); XY = generated guide pages
           'XB',                                        # 2026-11-17: the great-person-born texts of every round (tools/gen_xb.py)
           'XR',                                        # 2026-11-18: the buffed core replacement buildings our obsolete
                                                        # buildings fold into (tools/replace_apply.py, content/balance/replace)
           'OH', 'OW', 'OP', 'OT', 'OU', 'OE', 'OG',     # round 3 "Orbitals" (2026-11-12): habitats and districts, wonders,
                                                        # power beaming, tile improvements, units, events, guide pages
           'QF', 'QC', 'QP', 'QA', 'QH', 'QZ', 'QG',     # round 4 "Curiosities" (2026-11-12): follies, cabinets of curiosity,
                                                        # travelling players, happy accidents, hoaxes, famous animals, guide
           'SR', 'SA', 'SB', 'SG',                      # round 5 "Epics" (2026-11-12): world races, sagas I and II, guide
           'AN', 'AS', 'AB', 'AV', 'AW', 'AY',          # round 6 "Atlas" (2026-11-13): natural wonders Earth / Sol, landmark
           'AP', 'AQ', 'AA', 'AO', 'AX', 'AG',          # buildings, their stories, the Great Survey; peoples, spirit of the
                                                        # age, outbound (telescopes, probes, worldships), guide
           # round 7 "Tapestry" (2026-11-14). TX = the weave: the module tech file + the patch of the core tech file (one
           # unit, tools/core_units.py), the Tapestry Python and its patches, the re-home merge entries.
           'TX',
           'TL', 'TH', 'TN', 'TC', 'TK', 'TQ', 'TM', 'TS', 'TJ', 'TP',      # the 19 threads: technologies' texts, buildings,
           'TA', 'TF', 'TG', 'TW', 'TU', 'TB', 'TE', 'TO', 'TD',            # wonders, units
           'TV', 'TI',                                  # civics (TV + the Justice category, TI + Foreign Policy)
           'TR',                                        # map resources: bonuses, 3D models, glyph cells in the game fonts
           'ZA', 'ZB', 'ZC',                            # story events
           'TY',                                        # guide pages
           # round 8 "Crescendo" (2026-11-15). The tech unit stays batch TX's files (the extended weave, 316 techs).
           'CA', 'CB', 'CS', 'CT', 'CI', 'CL', 'CF', 'CM', 'CW', 'CV',      # the 20 threads
           'CD', 'CH', 'CR', 'CU', 'CP', 'CZ', 'CG', 'CC', 'CO', 'CN',
           'DS', 'DV', 'DG', 'DC', 'DK', 'DF', 'DA',    # the destinies, the Great Filters, the destiny core (victories,
                                                        # Python, re-home merge entries)
           'VP', 'VA', 'VB',                            # civics (VP: the new category Purpose)
           'ZD', 'ZE', 'ZF', 'ZG',                      # story events
           'MA', 'MB', 'MC', 'MD', 'MS', 'MU',          # units
           'NS', 'NT', 'NV',                            # promotions
           'FA', 'FB', 'FC',                            # religions, corporations
           'YP', 'YS', 'YE',                            # Preparedness, specialists, espionage missions
           'WA', 'WC', 'WI', 'WT',                      # animals, native cultures, improvements, living worlds
           'JA', 'XA',                                  # projects, the Almanac
           'KY',                                        # guide pages
           # round 9 "Firmament" (2026-11-16): buildings for orbital cities. No technologies: the tech unit stays round
           # 8's. BR = map resources of open space (glyph cells in font row 13), BA = the round's Python (the survey),
           # BK = guide pages (tools/gen_bk.py)
           'BS', 'BL', 'BM', 'BI', 'BE', 'BH', 'BC',    # instruments, laboratories, wardens, foundries, harbours,
                                                        # commons, agora
           'BG', 'BZ', 'BR',                            # charters, reaches, lodes
           'BX', 'BY', 'BQ',                            # World Wonders of the three late eras
           'BA', 'BK',                                  # Python (survey), guide pages
           # round 10 "Strata" (2026-11-16): several improvements per tile, DLL rebuilt8. GX first (the schema patch and
           # tools/apply_core_patch_r10.py run in BATCHES order), GW with it (an upgrade edge names its Type)
           'GX', 'GW', 'GS', 'GL', 'GO',                # layer marks + edges, water, solar, land, open space
           'GE', 'GU', 'GK']                            # the DLL's texts, texts + core text patch, guide pages
# Round 11 "Grandeur" (2026-11-28, tools-B): the round's codes come from the coordinator's registry
# content/r11/BATCHES_R11.tsv, in its order, read here at import (EVERY row, "dropped" ones too, so that the list - and a
# removal of an installed batch - never changes when the coordinator drops a code; a dropped code is never staged(),
# so gather skips its folder). The literal list above stays rounds 1-10 (tools/hz_r11.installed_codes() reads it).
# HZ_R11_DIR=<folder> reads another content/r11 (proofs). Without the file: the registry as it was on 2026-11-28.
R11_FALLBACK = ['RW', 'RP', 'RH', 'RC', 'RF', 'RM', 'RG', 'RB', 'RU', 'RJ', 'RK', 'RO', 'RD', 'RA', 'RT', 'RE', 'RL', 'RY',
                'RN', 'RZ', 'RX', 'RR', 'RV', 'RQ', 'LB', 'LF', 'LQ', 'LE', 'LM', 'LA', 'UB', 'UC', 'UD', 'UE', 'UM', 'UR',
                'NA', 'NB', 'PA', 'PB', 'PC', 'PF', 'PG', 'PH', 'IA', 'IB', 'IC', 'ID', 'IE', 'JB', 'JC', 'EA', 'EB', 'EC',
                'WM', 'WN', 'LG', 'KZ']
R11_DIR = os.environ.get('HZ_R11_DIR') or os.path.join(S, 'content', 'r11')
R11_REGISTRY = os.path.join(R11_DIR, 'BATCHES_R11.tsv')
R11_PLAN_FINAL = os.path.join(R11_DIR, 'TECH_PLAN_R11.final')     # DECISIONS_R11 9: the architect's marker


def _r11_registry():
    """([codes in registry order], set of dropped codes) of BATCHES_R11.tsv; the fallback list when it is missing."""
    try:
        rows = list(csv.DictReader(open(R11_REGISTRY, encoding='utf-8-sig', newline=''), delimiter='\t',
                                   quoting=csv.QUOTE_NONE))
    except OSError:
        return list(R11_FALLBACK), set()
    codes, dropped = [], set()
    for r in rows:
        c = (r.get('code') or '').strip().upper()
        if not re.match(r'^[A-Z]{2}$', c) or c in codes:
            continue
        codes.append(c)
        if (r.get('status') or '').strip().lower().startswith('dropped'):     # also a status glued to its note
            dropped.add(c)
    return codes, dropped


_r11_codes, R11_DROPPED = _r11_registry()
_r11_clash = [c for c in _r11_codes if c in BATCHES]
if _r11_clash:
    raise SystemExit('tools/integrate.py: BATCHES_R11.tsv names codes of earlier rounds (%s) - the registry must use new '
                     'codes' % ' '.join(_r11_clash))
BATCHES += _r11_codes
# Round 12 "Worldwright" (r12-tools, 2026-12-01): the codes of content/r12/BATCHES_R12.tsv (tools/hz_r12.py), every row,
# after round 11's; three ACTS that install and remove separately (I = Earthworks: XML, texts, the round-12 tech unit,
# HzWorldwright.py, engine rebuilt15; II = Skylines: wonder models in the shared building art define; III = History:
# HzHistory + its marked blocks). HZ_R12_DIR=<folder> reads another content/r12 (proofs).
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import hz_r12 as R12M       # noqa: E402
_r12_codes = list(R12M.CODES)
_r12_clash = [c for c in _r12_codes if c in BATCHES]
if _r12_clash:
    raise SystemExit('tools/integrate.py: BATCHES_R12.tsv names codes of earlier rounds (%s) - the registry must use new '
                     'codes' % ' '.join(_r12_clash))
BATCHES += _r12_codes
# Round 13 "Deep Time" (tools, 2026-12-05): the codes of content/r13/BATCHES_R13.tsv (tools/hz_r13.py), every row,
# after round 12's; three acts that install and remove separately (I = DT DM FD DX, II = YA, III = NC); DT ships with
# every act and goes last; DM carries the map script mapfix/v4 (install puts it live, remove puts the one before back).
# HZ_R13_DIR=<folder> reads another content/r13 (proofs).
import hz_r13 as R13M       # noqa: E402
_r13_codes = list(R13M.CODES)
_r13_clash = [c for c in _r13_codes if c in BATCHES]
if _r13_clash:
    raise SystemExit('tools/integrate.py: BATCHES_R13.tsv names codes of earlier rounds (%s) - the registry must use new '
                     'codes' % ' '.join(_r13_clash))
BATCHES += _r13_codes
R13_BATCHES = list(_r13_codes)
R13_DROPPED = set(R13M.DROPPED)
R13_ACT = dict(R13M.ACT_OF)
R13_ACT1 = [b for b in R13_BATCHES if R13_ACT[b] == 'I']
R13_ACT2 = [b for b in R13_BATCHES if R13_ACT[b] == 'II']
R13_ACT3 = [b for b in R13_BATCHES if R13_ACT[b] == 'III']
SAVE_NOTE_R13 = ('NOTE: saves made while round 13 was installed hold round-13 Types (the shelf terrain, markers, '
                 'buildings, events) and CANNOT be loaded after this removal. A game started on a glacial map needs '
                 'DT. Saves from before the round-13 install and new games are fine.')
# Round 14 "Cavalcade" (r14-tools, Stage B proper, 2026-12-06): the codes of content/r14/BATCHES_R14.tsv
# (tools/hz_r14.py), every row (reserved codes too: never staged), after round 13's. ONE install unit (DECISIONS_R14
# 15): the 41 content batches + the round-14 tech unit (content/r14/weave/out, the FIFTH generation) go in and out
# together. HZ/staging/<B> is a mirror of content/r14/staging/<B> (content/r14/tools/sync_staging_r14.py).
# --no-r14 / HZ_NO_R14=1 leaves round 14 out (the round-13 assembly). HZ_R14_DIR=<folder> reads another content/r14.
import hz_r14 as R14M       # noqa: E402
_r14_codes = list(R14M.CODES)
_r14_clash = [c for c in _r14_codes if c in BATCHES]
if _r14_clash:
    raise SystemExit('tools/integrate.py: BATCHES_R14.tsv names codes of earlier rounds (%s) - the registry must use new '
                     'codes' % ' '.join(_r14_clash))
BATCHES += _r14_codes
R14_BATCHES = list(_r14_codes)
R14_DROPPED = set(R14M.DROPPED)
R14_UNIT = list(R14M.UNIT)
SAVE_NOTE_R14 = ('NOTE: saves made while round 14 was installed hold round-14 technology, building and civic Types and '
                 'CANNOT be loaded after this removal. Saves from before the round-14 install and new games are fine.')
# Round 15 "The Long Voyages" (r14-tools, Stage B): the codes of content/r15/BATCHES_R15.tsv (tools/hz_r15.py), every
# row (LI, pictures only, is registered but never staged), after round 14's. ONE install unit (DECISIONS_R15 9): LV
# LO LT LH LW LK LS LP + the round-15 tech unit (content/r15/weave/out, the SIXTH generation) go in and out together;
# remove = python tools/integrate.py remove LV LO LT LH LW LK LS LP. HZ/staging/<B> is a mirror of
# content/r15/staging/<B> (content/r15/tools/sync_staging_r15.py). The round name is "voyages": LV's fenced blocks in
# CvRandomEventInterface.py and init.xml (tools/apply_core_patch_lv.py). --no-r15 / HZ_NO_R15=1 leaves round 15 out.
# loaded BY PATH: content/r15/tools has a module of the same name (the round's author tools); a validator run from
# there imports integrate (hz_validate.python_hook_known) with that hz_r15 already in sys.modules (sandbox
# rehearsal 2026-12-06: AttributeError CODES)
import importlib.util as _ilu15     # noqa: E402
_sp15 = _ilu15.spec_from_file_location('hz_r15_tools', os.path.join(HERE, 'hz_r15.py'))
R15M = _ilu15.module_from_spec(_sp15)
_sp15.loader.exec_module(R15M)
_r15_codes = list(R15M.CODES)
_r15_clash = [c for c in _r15_codes if c in BATCHES]
if _r15_clash:
    raise SystemExit('tools/integrate.py: BATCHES_R15.tsv names codes of earlier rounds (%s) - the registry must use new '
                     'codes' % ' '.join(_r15_clash))
BATCHES += _r15_codes
R15_BATCHES = list(_r15_codes)
R15_DROPPED = set(R15M.DROPPED)
R15_UNIT = list(R15M.UNIT)
SAVE_NOTE_R15 = ('NOTE: saves made while round 15 was installed hold round-15 technology, building, project and event '
                 'Types and CANNOT be loaded after this removal (the voyages record in a save is left unread). Saves '
                 'from before the round-15 install and new games are fine.')
# Round 16 "sunward" (r16-census, Stage B): the codes of content/r16/BATCHES_R16.tsv (tools/hz_r16.py), every row (SP,
# pictures only, is registered but never staged), after round 15's. ONE install unit: SW SU ST MF DY SF go in and out
# together, on top of the WHOLE installed round 15; remove = python tools/integrate.py remove SW SU ST MF DY SF. NO
# technology and no tech unit of its own (round 15's unit stays; DY's zDepend_Horizons_DY_CIV4TechInfos.xml restates a
# live technology's cost and is an ordinary batch file: core_units.NOT_UNIT_TECH_FILES). HZ/staging/<B> is a mirror of
# content/r16/staging/<B> (content/r16/tools/sync_staging_r16.py). The round name is "sunward": SW's fenced blocks in
# CvRandomEventInterface.py and init.xml (tools/apply_core_patch_sw.py). --no-r16 / HZ_NO_R16=1 leaves round 16 out.
# Loaded BY PATH: content/r16/tools has an hz_r16 of its own (the round's author tools).
import importlib.util as _ilu16     # noqa: E402
_sp16 = _ilu16.spec_from_file_location('hz_r16_tools', os.path.join(HERE, 'hz_r16.py'))
R16M = _ilu16.module_from_spec(_sp16)
_sp16.loader.exec_module(R16M)
_r16_codes = list(R16M.CODES)
_r16_clash = [c for c in _r16_codes if c in BATCHES]
if _r16_clash:
    raise SystemExit('tools/integrate.py: BATCHES_R16.tsv names codes of earlier rounds (%s) - the registry must use new '
                     'codes' % ' '.join(_r16_clash))
BATCHES += _r16_codes
R16_BATCHES = list(_r16_codes)
R16_DROPPED = set(R16M.DROPPED)
R16_UNIT = list(R16M.UNIT)
SAVE_NOTE_R16 = ('NOTE: saves made while round 16 was installed hold round-16 building, unit, feature and event Types '
                 'and CANNOT be loaded after this removal (the sunward record in a save is left unread). Saves from '
                 'before the round-16 install and new games are fine.')
# patch 16.1 "Sun Room" (r16-census, Stage B 16.1; tools/hz_p161.py, content/r16/grow/INSTALL_161.md): SL + SM, rows
# "patch 16.1" of BATCHES_R16.tsv, are ONE unit on top of the whole round 16 (R16M.P161, outside R16_UNIT). SM is the
# map script alone (mapfix/v5, which round 13's DM then accepts as its map). install keeps the game files 16.1 replaces
# (hz_p161.REPLACES) before the first copy; remove SL SM puts them back. The engine rebuilt19b is a separate step, the
# LAST in and the FIRST out (integrate.py engine use rebuilt19b / rebuilt18): a grow engine + SL's define converts a save.
import hz_p161 as P161M     # noqa: E402
R161 = list(R16M.P161)
SAVE_NOTE_P161 = ('NOTE: a game that was converted while 16.1 was installed (grown to 188 x 164) stays converted: plain '
                  'rebuilt18 loads it, its records keep the new plot indices, nothing paints or remaps it again. Saves '
                  'from before the conversion are unchanged and load as before.')
# Round 17 "Mosaic" (r17-tools, Stage B 2026-12-19): the codes of content/r17/BATCHES_R17.tsv (tools/hz_r17.py),
# after round 16's. ONE install unit: the eleven infill batches and the generated guide FG go in and out together, on
# top of the WHOLE installed round 16; remove = python tools/integrate.py remove FP FQ FH FL FM FR FI FT FU FO FS FG.
# Buildings only (BuildingInfo, each batch's own button art defines, texts; FG's concept pages and hints): no
# technology (round 15's tech unit stays), Python, core patch, map or engine. HZ/staging/<B> is a mirror of
# content/r17/staging/<B> (content/r17/tools/_stageb/sync_staging_r17.py). --no-r17 / HZ_NO_R17=1 leaves it out.
# Loaded BY PATH: content/r17/tools has an hz_r17 of its own (the round's author tools).
import importlib.util as _ilu17     # noqa: E402
_sp17 = _ilu17.spec_from_file_location('hz_r17_tools', os.path.join(HERE, 'hz_r17.py'))
R17M = _ilu17.module_from_spec(_sp17)
_sp17.loader.exec_module(R17M)
_r17_codes = list(R17M.CODES)
_r17_clash = [c for c in _r17_codes if c in BATCHES]
if _r17_clash:
    raise SystemExit('tools/integrate.py: BATCHES_R17.tsv names codes of earlier rounds (%s) - the registry must use new '
                     'codes' % ' '.join(_r17_clash))
BATCHES += _r17_codes
R17_BATCHES = list(_r17_codes)
R17_DROPPED = set(R17M.DROPPED)
R17_UNIT = list(R17M.UNIT)
SAVE_NOTE_R17 = ('NOTE: saves made while round 17 was installed hold round-17 building Types and CANNOT be loaded '
                 'after this removal. Saves from before the round-17 install and new games are fine.')
R7_BATCHES =BATCHES[BATCHES.index('TX'):BATCHES.index('CA')]
R8_BATCHES = BATCHES[BATCHES.index('CA'):BATCHES.index('BS')]
R9_BATCHES = BATCHES[BATCHES.index('BS'):BATCHES.index('GX')]
R10_BATCHES = BATCHES[BATCHES.index('GX'):BATCHES.index(_r11_codes[0])] if _r11_codes else BATCHES[BATCHES.index('GX'):]
R11_BATCHES = BATCHES[BATCHES.index(_r11_codes[0]):(BATCHES.index(_r12_codes[0]) if _r12_codes else
                                                     (BATCHES.index(_r13_codes[0]) if _r13_codes else len(BATCHES)))] \
    if _r11_codes else []
R12_BATCHES = list(_r12_codes)
R12_DROPPED = set(R12M.DROPPED)
R12_ACT = dict(R12M.ACT_OF)                     # code -> 'I' | 'II' | 'III'
R12_ACT1 = [b for b in R12_BATCHES if R12_ACT[b] == 'I']
R12_ACT2 = [b for b in R12_BATCHES if R12_ACT[b] == 'II']
R12_ACT3 = [b for b in R12_BATCHES if R12_ACT[b] == 'III']
SAVE_NOTE_R12 = ('NOTE: saves made while round 12 Act I was installed hold round-12 technology, building, build, '
                 'improvement, feature and unit Types and CANNOT be loaded after this removal. Acts II (models) and III '
                 '(the History screen) leave no Type in a save. Saves from before the round-12 install and new games are '
                 'fine.')
R11_GUIDE = 'KZ'                # the generated guide pages of round 11 (tools/gen_kz.py once it exists)
R11_PYTHON = 'LG'               # the round's Python batch (HzGrandeur.py) - also the owner of round 11's re-homes
SAVE_NOTE_R11 = ('NOTE: saves made while round 11 was installed hold round-11 technology, building, unit, civic and other '
                 'Types and CANNOT be loaded after this removal (for units a hard load error). Saves from before the '
                 'round-11 install and new games are fine.')
# round 10: what must ship together. The content set goes in and out as one (the generated plot-art file names the
# Types of every content batch; the DLL's texts are GE's); GU (texts) and GK (guide) may be removed alone.
R10_CORE = ('GX', 'GW', 'GS', 'GL', 'GO', 'GE')
R10_NEEDS = {'GX': ('GW', 'GE'), 'GW': ('GX',), 'GS': ('GX',), 'GL': ('GX',), 'GO': ('GX',), 'GE': ('GX',),
             'GU': ('GX',), 'GK': ('GX',)}
SAVE_NOTE_R10 = ('NOTE: saves made while round 10 was installed hold round-10 improvement Types and tiles with '
                 'several improvements; treat them as NOT loadable after this removal (not tested in the game). Saves '
                 'from before the round-10 install and new games are fine.')
VICTORY_BATCH = 'DA'                                    # the four victories of round 8 ...
VICTORY_CARRIERS = ('DV', 'DG', 'DC', 'DK')             # ... ship only with the destinies that carry their thresholds
REHOME_OWNERS = {'r7': 'TX', 'r8': 'DA',                # marked re-home lines go back when this batch goes
                 'r12': 'KT',           # round 12 (r12-tools): the Earthworks thread owns the round's re-home marks
                 'r11': R11_PYTHON}     # round 11 (tools-B): ONE round-level owner as in rounds 7 / 8 (TX, DA) - the
                                        # round's support batch LG carries every re-home merge entry
                                        # (zDepend_Horizons_LG_CIV4*Infos.xml, tools/rehome_apply_r11.py) and its marks
                                        # go back when LG goes; see tools/R11_TOOLS.md "re-homes"
MODULE = 'Horizons'
BAK = '.pre-horizons.bak'
# Pack-owned single files outside the Horizons folders (paths below Assets, '/'-separated). gather copies them from
# staging/<batch>/<path below Assets>, install copies them without a backup, uninstall deletes them.
PACK_FILES = {
    'Python/Contrib/HzAtlas.py': 'AY',          # the Great Survey and the natural-wonder helpers (round 6)
    'Python/Contrib/HzTapestry.py': 'TX',       # the Old Books, civic display order, civic columns (round 7)
    'Python/Contrib/HzCrescendo.py': 'DA',      # the destinies' pulse, story pacer, Old Books 2, Great Filters (round 8)
    'Python/Contrib/HzCrescendoData.py': 'DA',  # its tables, generated by staging/DA/_work/gen_da_data.py (round 8)
    'Python/Contrib/HzFirmament.py': 'BA',      # the Lodes survey: BR's resources for a running game (round 9)
    'Python/Contrib/HzGrandeur.py': 'LG',       # round 11: Ages of Glory, the story pacer, prospectors (batch LG; gather
                                                # says so when LG is staged without it)
    'Python/Contrib/HzGrandeurData.py': 'LG',   # its tables, generated by staging/LG/_work/gen_lg.py (round 11, as DA's)
}
# Round 8: files in staging/<batch>/Python that are not installed as files but read by the batch's core-patch script
# (gather copies them to final/patches/<batch>, the payload the install then applies).
# Round 9: BA's (its script is STAGED - staging/BA/_work/apply_core_patch_ba.py, found by patch_scripts(); BA comes
# after TX and DA in BATCHES, so its HzTapestry.py insertions and its wrappers are applied after theirs).
PATCH_PAYLOAD = {'DA': ('wrappers_DA.py', 'patch_victory_screen_DA.md', 'patch_hztapestry_DA.md'),
                 'BA': ('wrappers_BA.py', 'patch_hztapestry_BA.md'),
                 # round 11 (tools-B): batch LG's payload, read by its STAGED script staging/LG/_work/apply_core_patch_lg.py
                 # (found by patch_scripts, run after every earlier round's in BATCHES order). OPTIONAL for LG: gather
                 # copies what exists and names what is missing (a payload that its script needs makes the script's own
                 # check fail - before anything is installed)
                 'LG': ('wrappers_LG.py', 'patch_screens_LG.md')}     # notes_LG.md 7: the two payload files
PATCH_PAYLOAD_OPTIONAL = ('LG',)
# round 12 (r12-tools): the round's pack files (staged as staging/<B>/<path> or staging/<B>/Assets/<path> -
# hz_r12.pack_source) and JK's payload (staged in staging/JK/Python or staging/JK/_work/blocks - payload_source)
PACK_FILES.update(R12M.PACK_FILES)
PATCH_PAYLOAD.update(R12M.PATCH_PAYLOAD)
# round 13 (tools): DT's and DM's pack files, DT's payload (same layouts as round 12)
PACK_FILES.update(R13M.PACK_FILES)
PATCH_PAYLOAD.update(R13M.PATCH_PAYLOAD)
NEW_LAYOUT = set(R12_BATCHES) | set(R13_BATCHES)    # batches with round 12's staging layouts (pack_source, payload)
# round 15 (r14-tools): LV's and LO's pack files (staging/<B>/Python/Contrib), LV's payload (staging/LV/_work)
PACK_FILES.update(R15M.PACK_FILES)
PATCH_PAYLOAD.update(R15M.PATCH_PAYLOAD)
NEW_LAYOUT |= set(R15_BATCHES)
# round 16 (r16-census): SW's and SU's pack files (staging/<B>/Python/Contrib), SW's payload (staging/SW/_work)
PACK_FILES.update(R16M.PACK_FILES)
PATCH_PAYLOAD.update(R16M.PATCH_PAYLOAD)
NEW_LAYOUT |= set(R16_BATCHES)


def pack_source(b, rel):
    """The staged source of pack file rel (below Assets) of batch b: staging/<B>/<rel> (rounds 6-11) or, for round 12,
    also staging/<B>/Assets/<rel>. None when not staged."""
    if b in R12_BATCHES:
        return R12M.pack_source(b, rel)
    if b in R13_BATCHES:
        return R13M.pack_source(b, rel)
    if b in R15_BATCHES:
        return R15M.pack_source(b, rel)
    if b in R16_BATCHES:
        return R16M.pack_source(b, rel)
    p = os.path.join(S, 'staging', b, *rel.split('/'))
    return p if os.path.isfile(p) else None


def payload_source(b):
    """The folder a batch's core-patch payload is gathered from: staging/<B>/Python; round 12 also staging/<B>/_work/blocks."""
    if b in R15_BATCHES:
        return R15M.payload_source(b)   # round 15: LV's blocks_LV.md is staged in staging/LV/_work
    if b in R16_BATCHES:
        return R16M.payload_source(b)   # round 16: SW's blocks_SW.md is staged in staging/SW/_work
    d = os.path.join(S, 'staging', b, 'Python')
    if b in NEW_LAYOUT and not all(os.path.isfile(os.path.join(d, f)) for f in PATCH_PAYLOAD.get(b, ())):
        alt = os.path.join(S, 'staging', b, '_work', 'blocks')
        if os.path.isdir(alt):
            return alt
    return d
# Round 8: core-patch scripts kept in tools/ for batches that deliver their Python changes as descriptions; run exactly
# like a staged _work/apply_core_patch_*.py of that batch (check | apply | revert --root R).
TOOL_PATCHES = {'DA': ('apply_core_patch_da.py',),
                'GX': ('apply_core_patch_r10.py',)}     # round 10: option, plot-art file, Assets Python lines
TOOL_PATCHES.update(R12M.TOOL_PATCHES)                  # round 12: JK's blocks, KA's schema lines (tools/hz_r12.py)
TOOL_PATCHES.update(R13M.TOOL_PATCHES)                  # round 13: DT's blocks (tools/apply_core_patch_dt.py)
TOOL_PATCHES.update(R15M.TOOL_PATCHES)                  # round 15: LV's "voyages" blocks (tools/apply_core_patch_lv.py)
TOOL_PATCHES.update(R16M.TOOL_PATCHES)                  # round 16: SW's "sunward" blocks (tools/apply_core_patch_sw.py)
AY_PATCH = os.path.join(S, 'staging', 'AY', '_work', 'apply_core_patch_ay.py')
CORE_PATCH = os.path.join(HERE, 'core_patch.py')
sys.path.insert(0, HERE)
import core_units as CU     # noqa: E402  (round 7: the tech unit and the font unit)
import strata_unit as SU    # noqa: E402  (round 10: the engine unit, the plot-art file)
STRATA = os.path.join(FINAL_ROOT, 'strata')     # round 10: the generated plot-art file as final/ was assembled with it
os.environ.setdefault('HZ_STRATA_DIR', STRATA)  # (read by tools/apply_core_patch_r10.py, which install runs)
WEAVE_SNAP = os.path.join(FINAL_ROOT, 'weave')      # the weave output as it was when final/ was gathered
FONT_FINAL = os.path.join(FINAL, 'res', 'Fonts')    # the assembled font textures (python integrate.py fonts)
# remove writes down what the removed files referred to before it deletes them (an interrupted removal that is run
# again still knows); deleted when the removal has finished
JOURNAL = os.path.join(MOD if os.environ.get('HZ_MOD_ROOT') else HERE, 'remove_journal.json')
SAVE_NOTE = ('NOTE: a game saved after any team owned or queued a round-7 technology cannot be loaded now that the '
             'technologies are gone ("Unreadable Save Game"). Saves from before round 7 and new games are fine.')
SAVE_NOTE_R8 = ('NOTE: saves made while round 8 was installed hold round-8 technology, unit, building and other Types '
                'and CANNOT be loaded after this removal (for units a hard load error; tombstones are not built). '
                'Saves from before the round-8 install and new games are fine.')
SAVE_NOTE_R9 = ('NOTE: saves made while round 9 was installed hold round-9 building, resource and improvement Types; '
                'treat them as NOT loadable after this removal (not tested in the game). Saves from before the round-9 '
                'install and new games are fine.')
# Round 9: BR's resource models (art_BR.tsv "model" rows) are made after the pictures. Until a model is delivered
# (staging/BR/Assets/art/Terrain/Horizons/hz_bn_<name>/), gather --standins (assemble --standins) points the NIF line of
# its art define in final/'s copy at a live static resource model of the game (no KFM, as the define has none) and
# lists it in final/MODEL_STANDINS.txt; without --standins the missing model is an art check problem (a missing
# model can crash the game). Places get the glowing marker, bodies the Helium-3 rock (both live space resources).
DONOR_PLACE = 'Art/Terrain/Resources/Quantonium_Crystal/MarkerMana.nif'     # ART_DEF_BONUS_QUANTONIUM_CRYSTALS
DONOR_BODY = 'Art/Terrain/Resources/HELIUM3/helium3.nif'                     # ART_DEF_BONUS_HELIUM_3
DONOR_MODELS = {
    'ART_DEF_BONUS_HZ_GEOSTATIONARY_ARC': DONOR_PLACE, 'ART_DEF_BONUS_HZ_LAGRANGE_POINT': DONOR_PLACE,
    'ART_DEF_BONUS_HZ_GRAVEYARD_ORBIT': DONOR_PLACE, 'ART_DEF_BONUS_HZ_LOW_ENERGY_CORRIDOR': DONOR_PLACE,
    'ART_DEF_BONUS_HZ_GRAVITATIONAL_FOCUS': DONOR_PLACE, 'ART_DEF_BONUS_HZ_HELIOPAUSE': DONOR_PLACE,
}


def game_running():
    """True / False, or None if it cannot be determined."""
    try:
        out = subprocess.run(['tasklist', '/FI', 'IMAGENAME eq Civ4BeyondSword.exe', '/NH'],
                             capture_output=True, text=True, timeout=30).stdout
    except Exception:
        return None
    return 'civ4beyondsword.exe' in out.lower()


def refuse_if_running(what):
    if os.environ.get('HZ_MOD_ROOT'):
        return                  # a copy of the mod (sandbox proofs): no game reads it
    run = game_running()
    if run is not False:
        raise SystemExit('%s REFUSED: %s' % (what, 'Civ4BeyondSword.exe is running - close the game first' if run
                                             else 'cannot tell whether Civ4BeyondSword.exe is running'))


def kill_point(name):
    """Proofs only: HZ_TEST_KILL_AT=<name> ends the process on the spot at that point of an install, as if it had been
    killed. Works on a sandbox copy only (HZ_MOD_ROOT), never on the game."""
    if os.environ.get('HZ_MOD_ROOT') and os.environ.get('HZ_TEST_KILL_AT') == name:
        print('  (proof: killed at "%s")' % name)
        sys.stdout.flush()
        os._exit(9)


def ay_active():
    return 'AY' in BATCHES and os.path.exists(AY_PATCH) and os.path.isdir(os.path.join(S, 'staging', 'AY', 'Modules'))


REI_REL = ('Python', 'EntryPoints', 'CvRandomEventInterface.py')
_hook_cache = {}


def _defs(path):
    if not os.path.isfile(path):
        return set()
    return set(re.findall(r'(?m)^def\s+([A-Za-z_][A-Za-z0-9_]*)\s*\(', open(path, encoding='latin-1').read()))


def patch_scripts(b):
    """The core-patch scripts of batch b: its staged _work/apply_core_patch_*.py, then (round 8) the tools-side ones of
    TOOL_PATCHES - those only while the batch is staged."""
    wd = os.path.join(S, 'staging', b, '_work')
    out = sorted(os.path.join(wd, f) for f in os.listdir(wd)
                 if f.lower().startswith('apply_core_patch_') and f.lower().endswith('.py')) if os.path.isdir(wd) else []
    if os.path.isdir(os.path.join(S, 'staging', b, 'Modules')) or ((b in R10_BATCHES or b in NEW_LAYOUT) and staged(b)):
        out += [os.path.join(HERE, f) for f in TOOL_PATCHES.get(b, ()) if os.path.isfile(os.path.join(HERE, f))]
    return out


def no_r10():
    """Round 10: assemble.py --no-r10 / HZ_NO_R10=1 leaves the round-10 batches out of final/ (a round-9 re-assembly)."""
    return '--no-r10' in sys.argv or os.environ.get('HZ_NO_R10') == '1'


def takes_root(script):
    """Only scripts with a --root option can be pointed at a copy (round 2's apply_core_patch_ld.py takes a positional
    root and was applied by hand in its round): the others are never run by the tools."""
    return "'--root'" in open(script, encoding='utf-8', errors='replace').read()


def in_final(b):
    """True when final/ carries batch b: a module or text file of it, or one of its pack-owned files."""
    for d in (os.path.join(FINAL, 'Modules', MODULE), os.path.join(FINAL, 'XML', 'GameText', 'Modules', MODULE)):
        if os.path.isdir(d) and any(_batch_file(f, [b]) for f in os.listdir(d)):
            return True
    if any(v == b and os.path.isfile(os.path.join(FINAL, *rel.split('/'))) for rel, v in PACK_FILES.items()):
        return True
    # round 13 (decision 19): DM is the map script alone - final/ carries it when final's map script is mapfix/v4
    if b == R13M.MAP_BATCH and b in R13_BATCHES:
        # patch 16.1: SM's mapfix/v5 takes v4's place as DM's map script (it needs DM's HzDeepTimeRules.py as v4 does)
        return R13M.map_name(os.path.join(FINAL_ROOT, *R13M.MAP_REL)) in ('mapfix/' + R13M.MAP_VERSION,
                                                                          'mapfix/' + R16M.P161_MAP)
    # patch 16.1: SM is the map script alone - final/ carries it when final's map script is mapfix/v5
    if b == 'SM' and b in R161:
        return R13M.map_name(os.path.join(FINAL_ROOT, *R13M.MAP_REL)) == 'mapfix/' + R16M.P161_MAP
    # round 12: a model batch (Act II: VK, VL, VM) has neither module files nor pack files - its staged models are in
    # final/Assets/art
    if b in NEW_LAYOUT:
        arts = r12_art_rel(b)
        return bool(arts) and all(os.path.isfile(os.path.join(FINAL, 'art', *r.split('/'))) for r in arts)
    return False


def r12_held_dirs(b):
    """Round 12 Act II (r12-tools, 2026-12-02): the model folders of batch b that are HELD BACK - the rows the bench moved
    from staging/<B>/_work/models_<B>.tsv to models_<B>_held.tsv (e.g. VL's Lalibela, 2026-12-02). Their files stay
    staged for later work but are not gathered, installed, expected or removed with the batch. -> set of normcase dirs."""
    t = os.path.join(S, 'staging', b, '_work', 'models_%s_held.tsv' % b)
    out = set()
    if os.path.isfile(t):
        for line in open(t, encoding='ascii', errors='replace').read().splitlines()[1:]:
            cols = line.split('\t')
            nif = [c for c in cols if c.strip().lower().endswith('.nif')]
            if nif:
                out.add(os.path.normcase(os.path.abspath(os.path.dirname(os.path.join(S, 'staging', b, 'Assets', *nif[0].strip().split('/'))))))
    return out


def art_walk(b, root):
    """os.walk(root) over staging/<B>/Assets/art without the held model folders of batch b (r12_held_dirs)."""
    held = r12_held_dirs(b)
    for base, dirs, files in os.walk(root):
        if held and os.path.normcase(os.path.abspath(base)) in held:
            dirs[:] = []
            continue
        yield base, dirs, files


def r12_art_rel(b):
    """Round 12: the paths below Assets/art ('/') of the files batch b stages in staging/<B>/Assets/art."""
    root = os.path.join(S, 'staging', b, 'Assets', 'art')
    out = []
    for base, dirs, files in art_walk(b, root):
        out += [os.path.relpath(os.path.join(base, f), root).replace(os.sep, '/') for f in files]
    return sorted(out)


def core_scripts(batches=None, final_only=False):
    """[(batch, script)]: the core-patch scripts of the staged batches, in BATCHES order (round 6: AY; round 7: TX).
    final_only: only batches that final/ carries - install, check and the preflight patch the game for what is being
    installed, not for a batch that is staged but was not assembled (before round 7 a staged AY was enough)."""
    out = []
    for b in BATCHES:
        if batches is not None and b not in batches:
            continue
        # round 10: GU has a core patch (three core text files) but no Modules folder - for round-10 batches a staged
        # text folder is enough
        if not os.path.isdir(os.path.join(S, 'staging', b, 'Modules')) and \
                not ((b in R10_BATCHES or b in NEW_LAYOUT) and staged(b)):
            continue
        if final_only and not in_final(b):
            continue
        out += [(b, s) for s in patch_scripts(b) if takes_root(s)]
    return out


def table_batches():
    """Batches whose core_patch_<B>.tsv tools/core_patch.py applies at install: staged, and carried by final/."""
    return [b for b in BATCHES if os.path.exists(os.path.join(S, 'staging', b, 'core_patch_%s.tsv' % b)) and in_final(b)]


def _scratch_python():
    """A scratch copy of the mod's own Python as it was before the pack: every file that has a .pre-horizons.bak is
    taken from that original, pack-owned files are left out. -> the scratch mod root (the caller deletes it)."""
    import tempfile
    tmp = tempfile.mkdtemp(prefix='hz_hooks_')
    src_py = os.path.join(ASSETS, 'Python')
    dst_py = os.path.join(tmp, 'Assets', 'Python')
    for base, dirs, files in os.walk(src_py):
        dirs[:] = [d for d in dirs if d != '__pycache__']
        have = set(files)
        for f in files:
            if f.endswith(BAK) or not f.lower().endswith('.py'):
                continue
            p = os.path.join(base, f)
            dst = os.path.join(dst_py, os.path.relpath(p, src_py))
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copy2(p + BAK if f + BAK in have else p, dst)
    for rel in PACK_FILES:                      # pack-owned files are not part of the mod's own Python
        q = os.path.join(tmp, 'Assets', *rel.split('/'))
        if os.path.exists(q):
            os.remove(q)
    # round 12 (r12-tools): KP's script also writes Config/init.xml (all files or none) - the scratch copy carries it
    ini = os.path.join(ASSETS, 'Config', 'init.xml')
    if os.path.isfile(ini):
        os.makedirs(os.path.join(tmp, 'Assets', 'Config'), exist_ok=True)
        shutil.copy2(ini + BAK if os.path.isfile(ini + BAK) else ini, os.path.join(tmp, 'Assets', 'Config', 'init.xml'))
    return tmp


_hooks_by_batch = []


def hooks_by_batch():
    """{batch: the functions its core-patch scripts add to CvRandomEventInterface.py}, for every batch that has such
    a script. ONE scratch copy of the mod's Python serves all of them: the scripts are applied batch after batch, and
    what a batch adds is the difference its scripts make (the blocks are independent insertions)."""
    if _hooks_by_batch:
        return _hooks_by_batch[0]
    out = {}
    todo = [(b, [s for s in patch_scripts(b) if takes_root(s)]) for b in BATCHES]
    todo = [(b, sc) for b, sc in todo if sc]
    if todo:
        tmp = _scratch_python()
        try:
            rei = os.path.join(tmp, 'Assets', *REI_REL)
            prev = _defs(rei)
            for b, sc in todo:
                for s in sc:
                    subprocess.run([sys.executable, s, 'apply', '--root', tmp], capture_output=True, text=True)
                cur = _defs(rei)
                out[b] = cur - prev
                prev = cur
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
    _hooks_by_batch.append(out)
    return out


def legacy_scripts():
    """[(batch, script)]: core-patch scripts WITHOUT a --root option, called "check | apply [<mod root>]" - round 2's
    staging/LD/_work/apply_core_patch_ld.py (Culturally Linked Starts coordinates and female leaders of LD's four
    civilizations). Round 2 applied it by hand and no tool ran it since, so an uninstall followed by a new install
    left LD's civilizations without coordinates. install runs it (idempotent: on a game that has the lines it changes
    nothing), before the other Python patches, as in round 2."""
    out = []
    for b in BATCHES:
        if os.path.isdir(os.path.join(S, 'staging', b, 'Modules')) and in_final(b):
            out += [(b, s) for s in patch_scripts(b) if not takes_root(s)]
    return out


def run_legacy(script, mode):
    r = subprocess.run([sys.executable, script, mode, MOD], capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def patched_hooks(scripts):
    """(functions of the mod's own CvRandomEventInterface.py, functions it has after the given core-patch scripts ran,
    [(script, exit code)]). Asks the patches themselves: the mod's Assets/Python is copied to a scratch folder (every
    file that has a .pre-horizons.bak is taken from that original, so neither the installed pack nor a test install
    counts), each script runs "apply --root <scratch>", and the patched file is read. A function the patch does not
    really insert (only an older version did, or the patch fails) is therefore not counted."""
    key = tuple((s, os.path.getmtime(s)) for s in scripts)
    if key in _hook_cache:
        return _hook_cache[key]
    tmp = _scratch_python()
    try:
        dst_py = os.path.join(tmp, 'Assets', 'Python')
        before = _defs(os.path.join(dst_py, *REI_REL[1:]))
        codes = []
        for s in scripts:
            # only scripts that take --root can be pointed at the scratch copy (round 2's apply_core_patch_ld.py takes
            # a positional root and would misread the flag): the others are never run here
            if not takes_root(s):
                codes.append((s, 'skipped: no --root option'))
                continue
            r = subprocess.run([sys.executable, s, 'apply', '--root', tmp], capture_output=True, text=True)
            codes.append((s, r.returncode))
        after = _defs(os.path.join(dst_py, *REI_REL[1:]))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    _hook_cache[key] = (before, after, codes)
    return before, after, codes


def batch_hooks(b):
    """{function name} that batch b's _work/apply_core_patch_*.py scripts really add to CvRandomEventInterface.py."""
    sc = patch_scripts(b)
    if not sc:
        return set()
    before, after, codes = patched_hooks(sc)
    return after - before


TMP = '.hz-tmp'


def digest(p):
    import hashlib
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return os.path.getsize(p), h.hexdigest()


def safe_copy(src, dst):
    """Copy so that dst is never a partial or damaged file (a truncated .nif crashes the game at start, with no log
    line): copy to dst + '.hz-tmp', compare size + sha256 with the source, then rename over dst in one step. On any
    difference the temporary file is deleted, dst keeps its previous content, and SystemExit is raised."""
    want = digest(src)
    tmp = dst + TMP
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copy2(src, tmp)
    got = digest(tmp)
    if got != want:
        os.remove(tmp)
        raise SystemExit('COPY FAILED (size / hash differ, %s left as it was): %s' % (dst, src))
    os.replace(tmp, dst)
    if digest(dst) != want:
        raise SystemExit('COPY FAILED after rename (size / hash differ): %s' % dst)


def leftover_tmp(roots):
    """Temporary files of an interrupted copy (never loaded by the game: they do not end in .xml / .nif / .dds)."""
    out = []
    for r in roots:
        for base, dirs, files in os.walk(r):
            out += [os.path.join(base, f) for f in files if f.endswith(TMP)]
    return out


def run_patch(script, args, quiet=False):
    """Run a core-patch script; returns (exit code, output)."""
    r = subprocess.run([sys.executable, script] + list(args) + ['--root', MOD], capture_output=True, text=True)
    out = r.stdout + r.stderr
    if not quiet:
        print(out.rstrip())
    return r.returncode, out


# ---------------------------------------------------------------------------------- round 7: the tech unit in final/
def final_tech_files():
    d = os.path.join(FINAL, 'Modules', MODULE)
    return sorted(f for f in os.listdir(d) if CU.is_tech_file(f)) if os.path.isdir(d) else []


def unit_src():
    """The tech unit as final/ carries it: the gathered copy of the weave output (final/weave). None when final/ has no
    module tech file. SystemExit when the two halves in final/ do not belong together."""
    techs = final_tech_files()
    if not techs:
        return None
    src = CU.tech_sources(WEAVE_SNAP)
    if src['problems'] or len(techs) != 1 or techs[0] != src['name'] or \
            CU.sha(os.path.join(FINAL, 'Modules', MODULE, techs[0])) != CU.sha(src['module']):
        raise SystemExit('final/ holds a module tech file (%s) but not the matching weave output in final/weave%s - run '
                         'assemble.py (or integrate.py gather) again. Nothing was changed.'
                         % (', '.join(techs), (': ' + '; '.join(src['problems'])) if src['problems'] else ''))
    return src


def staged(b):
    if b in R11_DROPPED:
        return False            # round 11: a code the coordinator dropped is never gathered, whatever its folder holds
    if b in R12_BATCHES:
        return R12M.staged(b)   # round 12: also a batch of models (Act II) or of Python only (Act III)
    if b in R13_BATCHES:
        return R13M.staged(b)   # round 13: also Python only; DM only with mapfix/v4/C2C_Sol.py
    if b in R14_BATCHES:
        return R14M.staged(b)   # round 14: reserved codes never; the mirror HZ/staging/<B>
    if b in R15_BATCHES:
        return R15M.staged(b)   # round 15: LI never; the mirror HZ/staging/<B>
    if b in R17_BATCHES:
        return R17M.staged(b)   # round 17: the mirror HZ/staging/<B>
    if b in R16_BATCHES:
        return R16M.staged(b)   # round 16: SP never; the mirror HZ/staging/<B>
    return os.path.isdir(os.path.join(S, 'staging', b, 'Modules')) or os.path.isdir(os.path.join(S, 'staging', b, 'XML'))


def no_r12():
    """Round 12: assemble.py --no-r12 / HZ_NO_R12=1 leaves every round-12 batch out of final/ (the round-11 assembly)."""
    return '--no-r12' in sys.argv or os.environ.get('HZ_NO_R12') == '1'


def r12_acts():
    """Round 12: the acts an assembly takes - --r12-acts=I,II,III (or HZ_R12_ACTS); all three by default."""
    arg = [a.split('=', 1)[1] for a in sys.argv if a.startswith('--r12-acts=')]
    val = arg[-1] if arg else os.environ.get('HZ_R12_ACTS', 'I,II,III')
    acts = [a.strip().upper() for a in val.split(',') if a.strip()]
    bad = [a for a in acts if a not in ('I', 'II', 'III')]
    if bad:
        raise SystemExit('--r12-acts: unknown act %s (I, II, III)' % ', '.join(bad))
    return acts


def r12_wanted(b):
    """Round 12: True when batch b may be gathered by this assembly (its act is wanted, round 12 not left out)."""
    return b in R12_BATCHES and not no_r12() and not no_r11() and not no_r10() and R12_ACT[b] in r12_acts()


def r12_installed():
    return sorted(installed_batches() & set(R12_BATCHES), key=R12_BATCHES.index)


def no_r13():
    """Round 13: assemble.py --no-r13 / HZ_NO_R13=1 leaves every round-13 batch out of final/ (the round-12 assembly)."""
    return '--no-r13' in sys.argv or os.environ.get('HZ_NO_R13') == '1'


def r13_acts():
    """Round 13: the acts an assembly takes - --r13-acts=I,II,III (or HZ_R13_ACTS); all three by default. DT goes with
    any of them (hz_r13.CORE_BATCH)."""
    arg = [a.split('=', 1)[1] for a in sys.argv if a.startswith('--r13-acts=')]
    val = arg[-1] if arg else os.environ.get('HZ_R13_ACTS', 'I,II,III')
    acts = [a.strip().upper() for a in val.split(',') if a.strip()]
    bad = [a for a in acts if a not in ('I', 'II', 'III')]
    if bad:
        raise SystemExit('--r13-acts: unknown act %s (I, II, III)' % ', '.join(bad))
    return acts


def r13_wanted(b):
    """Round 13: True when batch b may be gathered by this assembly: its act is wanted (DT: any act is), and neither
    round 13 nor an earlier round is left out."""
    if b not in R13_BATCHES or no_r13() or no_r12() or no_r11() or no_r10():
        return False
    if b == R13M.CORE_BATCH:
        return any(R13_ACT[c] in r13_acts() and R13M.staged(c) for c in R13_BATCHES if c != b) or R13_ACT[b] in r13_acts()
    if b == R13M.GUIDE_BATCH:       # the guide pages (tools/gen_dx.py) describe Acts I and II: they go with either
        return 'I' in r13_acts() or 'II' in r13_acts()
    return R13_ACT[b] in r13_acts()


def r13_installed():
    return sorted(installed_batches() & set(R13_BATCHES), key=R13_BATCHES.index)


def no_r14():
    """Round 14: assemble.py --no-r14 / HZ_NO_R14=1 leaves every round-14 batch out of final/ (the round-13 assembly)."""
    return '--no-r14' in sys.argv or os.environ.get('HZ_NO_R14') == '1'


def r14_wanted(b):
    """Round 14: True when batch b may be gathered (round 14 and the rounds it is built on are not left out)."""
    return b in R14_BATCHES and not no_r14() and not no_r13() and not no_r12() and not no_r11() and not no_r10()


def r14_installed():
    return sorted(installed_batches() & set(R14_BATCHES), key=R14_BATCHES.index)


def no_r15():
    """Round 15: assemble.py --no-r15 / HZ_NO_R15=1 leaves every round-15 batch out of final/ (the round-14 assembly)."""
    return '--no-r15' in sys.argv or os.environ.get('HZ_NO_R15') == '1'


def r15_wanted(b):
    """Round 15: True when batch b may be gathered (round 15 and the rounds it is built on are not left out)."""
    return b in R15_BATCHES and not no_r15() and r14_wanted(R14_BATCHES[0] if R14_BATCHES else b)


def r15_installed():
    return sorted(installed_batches() & set(R15_BATCHES), key=R15_BATCHES.index)


def no_r16():
    """Round 16: assemble.py --no-r16 / HZ_NO_R16=1 leaves every round-16 batch out of final/ (the round-15 assembly)."""
    return '--no-r16' in sys.argv or os.environ.get('HZ_NO_R16') == '1'


def r16_wanted(b):
    """Round 16: True when batch b may be gathered (round 16 and the rounds it is built on are not left out)."""
    return b in R16_BATCHES and not no_r16() and r15_wanted(R15_BATCHES[0] if R15_BATCHES else b)


def r16_installed():
    return sorted(installed_batches() & set(R16_BATCHES), key=R16_BATCHES.index)


def no_r17():
    """Round 17: assemble.py --no-r17 / HZ_NO_R17=1 leaves every round-17 batch out of final/ (the round-16 assembly)."""
    return '--no-r17' in sys.argv or os.environ.get('HZ_NO_R17') == '1'


def r17_wanted(b):
    """Round 17: True when batch b may be gathered (round 17 and the rounds it is built on are not left out)."""
    return b in R17_BATCHES and not no_r17() and r16_wanted(R16_UNIT[0] if R16_UNIT else b)


def r17_installed():
    return sorted(installed_batches() & set(R17_BATCHES), key=R17_BATCHES.index)


def no_r11():
    """Round 11: assemble.py --no-r11 / HZ_NO_R11=1 leaves the round-11 batches out of final/ (a round-10 re-assembly
    while round 11 is staged)."""
    return '--no-r11' in sys.argv or os.environ.get('HZ_NO_R11') == '1'


def r11_plan_problem():
    """Round 11: None when the technology plan is final (DECISIONS_R11 9: the marker content/r11/TECH_PLAN_R11.final),
    else the reason. HZ_R11_PLAN_PROVISIONAL=1 accepts a provisional plan - only for a sandbox (HZ_MOD_ROOT), never for
    the game."""
    if os.path.isfile(R11_PLAN_FINAL):
        return None
    if os.environ.get('HZ_R11_PLAN_PROVISIONAL') == '1' and os.environ.get('HZ_MOD_ROOT'):
        print('  NOTE: round 11 with a PROVISIONAL technology plan (HZ_R11_PLAN_PROVISIONAL=1, sandbox %s)'
              % os.environ['HZ_MOD_ROOT'])
        return None
    return ('the round-11 technology plan is not final (no %s - the architect writes it, DECISIONS_R11 9); a '
            'round-11 tech unit from a partial plan would change under the content' % os.path.relpath(R11_PLAN_FINAL, S))


R11_FIXED_PREFIX = ('PROMOTION_HZ_TRADITION_', 'BUILDING_HZ_CAPSTONE_', 'CIVICOPTION_HZ_')


def r11_fixed_missing(mdir, files=None):
    """Round 11 (DECISIONS_R11 9): [(file, Type)] - a shared ("fixed") Type that a round-11 file names (traditions,
    capstones, the new civic categories) and that no module file of mdir defines (its owner batch not gathered)."""
    if not os.path.isdir(mdir):
        return []
    names = sorted(f for f in os.listdir(mdir) if f.lower().endswith('.xml')) if files is None else files
    defined, named = set(), []
    for f in names:
        text = _strip(open(os.path.join(mdir, f), encoding='latin-1').read())
        defined |= set(re.findall(r'<Type>\s*([A-Z0-9_]+)\s*</Type>', text))
        if _batch_file(f, R11_BATCHES):
            for v in set(re.findall(r'>\s*([A-Z][A-Z0-9_]+)\s*<', text)):
                if v.startswith(R11_FIXED_PREFIX):
                    named.append((f, v))
    return sorted((f, v) for f, v in named if v not in defined)


def verify_delivered(batches=None):
    """[problem] for the art files the batches deliver themselves (staging/<B>/Assets/art): every .nif of every batch with
    art3d/nifkit.py verify (blocks, counts, index ranges, bounds, the textures it names; a re-skin against its donor),
    every .dds of every batch with art3d/texkit.py verify_dds (header, mip chain, every level decodes, agrees with
    art/ddsio.py). Round 10: batches = the batches gather takes (default BATCHES)."""
    nifs, ddss = [], []
    for b in (BATCHES if batches is None else batches):
        art = os.path.join(S, 'staging', b, 'Assets', 'art')
        for base, dirs, files in art_walk(b, art):
            for f in files:
                low = f.lower()
                if low.endswith('.nif'):
                    nifs.append((b, os.path.join(base, f)))
                elif low.endswith('.dds'):
                    ddss.append((b, os.path.join(base, f)))
    if not nifs and not ddss:
        return []
    sys.path.insert(0, os.path.join(S, 'art3d'))
    sys.path.insert(0, os.path.join(S, 'art'))
    out = []
    import logging
    logging.getLogger('pyffi').setLevel(logging.CRITICAL)
    # a RE-SKIN (a copy of a game model with other textures: WA's animals, art/Units/Horizons/Animals/<key>) is checked
    # against its donor by the re-skin kit's own check (art3d/scenes/_r8_gfx_animals_common.check_reskin: the model
    # differs from the donor only in texture names / pixels, nifkit.verify finds exactly what it finds in the donor -
    # skinned unit models have bone shapes without uv sets -, every texture beside it): a plain nifkit.verify would
    # reject the game's own working donors
    reskin = {}
    for b, p in nifs:
        parts = os.path.relpath(p, os.path.join(S, 'staging', b, 'Assets', 'art')).replace(os.sep, '/').lower().split('/')
        if len(parts) == 5 and parts[:3] == ['units', 'horizons', 'animals']:
            man = os.path.join(S, 'art3d', 'out', 'hz_r8_%s_%s' % (b.lower(), parts[3]), 'manifest.json')
            reskin.setdefault(os.path.dirname(p), man)
    done = set()
    if reskin:
        sys.path.insert(0, os.path.join(S, 'art3d', 'scenes'))
        import _r8_gfx_animals_common as RS
        for folder, man in sorted(reskin.items()):
            try:
                if not os.path.isfile(man):
                    raise AssertionError('no re-skin manifest %s' % os.path.relpath(man, S))
                with open(man, encoding='utf-8') as fh:
                    RS.check_reskin(json.load(fh), folder, os.path.dirname(man))
                done.add(folder)
            except BaseException as e:
                out.append('re-skin %s: %s' % (os.path.relpath(folder, S), str(e).replace('\n', ' ')[:200]))
                done.add(folder)
    if nifs:
        import nifkit
        for b, p in nifs:
            if os.path.dirname(p) in done:
                continue
            try:
                nifkit.verify(p)
            except BaseException as e:
                out.append('%s %s: %s' % (b, os.path.relpath(p, S), str(e).replace('\n', ' ')[:200]))
    if ddss:
        import texkit
        for b, p in ddss:
            try:
                texkit.verify_dds(p, master=False)
            except BaseException as e:
                out.append('%s %s: %s' % (b, os.path.relpath(p, S), str(e).replace('\n', ' ')[:200]))
    print('  delivered art verified by the 3D kit: %d models (%d re-skin folders against their donors), %d textures, '
          '%d problems' % (len(nifs), len(reskin), len(ddss), len(out)))
    return out


def r7_art_files():
    """Lower-case 'art/...' paths of the round-7 game: its loose files (tools/fingerprint_after_install_r7.json) and
    everything the archives and the base game hold (tools/art_catalog.json)."""
    out = set()
    fp = os.path.join(HERE, 'fingerprint_after_install_r7.json')
    if os.path.isfile(fp):
        with open(fp, encoding='utf-8') as f:
            out |= set(k[len('Assets/'):].lower() for k in json.load(f) if k.lower().startswith('assets/art/'))
    cat = os.path.join(HERE, 'art_catalog.json')
    if os.path.isfile(cat):
        with open(cat, encoding='utf-8') as f:
            out |= set(k.lower() for k in json.load(f))
    return out


def standins_wanted():
    """Round 9: stand-ins for what is not painted / modelled yet (assemble --standins passes it on)."""
    return '--standins' in sys.argv or os.environ.get('HZ_ART_STANDINS') == '1'


def unit_round_for(batches):
    """Round 8: the tech unit a set of batches needs - 8 if any is a round-8 batch, else 7. Round 9 has no
    technologies of its own and is built on the round-8 game: its batches need the round-8 unit too. Round 10: the
    same."""
    # round 11 (2026-11-28): 11 for any round-11 batch - the round-11 unit holds round 8's 316 technologies unchanged
    # plus round 11's (rounds 9-10 stay on 8 without it)
    # round 12 (r12-tools): 12 for any round-12 ACT I batch (content/r12/weave/out = round 11's technologies + round
    # 12's); Acts II and III name no technology and stay on the round-11 unit
    # round 14 (r14-tools): 14 for any round-14 batch (content/r14/weave/out = round 12's technologies unchanged, only
    # x_new may move, + round 14's 112; the installed round-12 unit is archived in tools/tech_units/r12)
    # round 15 (r14-tools): 15 for any round-15 batch (content/r15/weave/out = round 14's technologies + round 15's 9;
    # the installed round-14 unit is archived in tools/tech_units/r14)
    if any(b in R15_BATCHES for b in batches):
        return 15
    if any(b in R14_BATCHES for b in batches):
        return 14
    if any(b in R12_ACT1 for b in batches):
        return 12
    if any(b in R11_BATCHES or b in R12_BATCHES for b in batches):
        return 11
    return 8 if any(b in R8_BATCHES or b in R9_BATCHES or b in R10_BATCHES for b in batches) else 7


def r9_art_files():
    """Round 10: lower-case 'art/...' paths of the round-9 game (tools/fingerprint_after_install_r9.json: its loose
    files) and of the archives and the base game (tools/art_catalog.json)."""
    out = set()
    fp = os.path.join(HERE, R9_FP_FILE)
    if os.path.isfile(fp):
        with open(fp, encoding='utf-8') as f:
            out |= set(k[len('Assets/'):].lower() for k in json.load(f) if k.lower().startswith('assets/art/'))
    cat = os.path.join(HERE, 'art_catalog.json')
    if os.path.isfile(cat):
        with open(cat, encoding='utf-8') as f:
            out |= set(k.lower() for k in json.load(f))
    return out


def r10_art_files():
    """Round 11: lower-case 'art/...' paths of the round-10 game as it is before the round-11 install
    (tools/fingerprint_before_install_r11.json, else fingerprint_after_install_r10.json) and of the archives and the
    base game (tools/art_catalog.json)."""
    out = set()
    for fn in (R10_FP_FILE, 'fingerprint_after_install_r10.json'):
        fp = os.path.join(HERE, fn)
        if os.path.isfile(fp):
            with open(fp, encoding='utf-8') as f:
                out |= set(k[len('Assets/'):].lower() for k in json.load(f) if k.lower().startswith('assets/art/'))
            break
    cat = os.path.join(HERE, 'art_catalog.json')
    if os.path.isfile(cat):
        with open(cat, encoding='utf-8') as f:
            out |= set(k.lower() for k in json.load(f))
    return out


def r11_art_files():
    """Round 12: lower-case 'art/...' paths of the round-11 game (tools/fingerprint_before_install_r12.json, else
    fingerprint_after_install_r11.json) and of the archives and the base game (tools/art_catalog.json)."""
    out = set()
    for fn in (R11_FP_FILE, 'fingerprint_after_install_r11.json'):
        fp = os.path.join(HERE, fn)
        if os.path.isfile(fp):
            with open(fp, encoding='utf-8') as f:
                out |= set(k[len('Assets/'):].lower() for k in json.load(f) if k.lower().startswith('assets/art/'))
            break
    cat = os.path.join(HERE, 'art_catalog.json')
    if os.path.isfile(cat):
        with open(cat, encoding='utf-8') as f:
            out |= set(k.lower() for k in json.load(f))
    return out


def r8_art_files():
    """Round 9: lower-case 'art/...' paths of the round-8 game (the newest round-8 fingerprint of the real game: its
    loose files) and of the archives and the base game (tools/art_catalog.json). A round-9 delivered file may not
    have one of these paths."""
    out = set()
    for fn in ('fingerprint_after_update2_r8.json', 'fingerprint_after_update_r8.json', 'fingerprint_after_install_r8.json'):
        fp = os.path.join(HERE, fn)
        if os.path.isfile(fp):
            with open(fp, encoding='utf-8') as f:
                out |= set(k[len('Assets/'):].lower() for k in json.load(f) if k.lower().startswith('assets/art/'))
            break
    cat = os.path.join(HERE, 'art_catalog.json')
    if os.path.isfile(cat):
        with open(cat, encoding='utf-8') as f:
            out |= set(k.lower() for k in json.load(f))
    return out


def delivered_art(batches):
    """Lower-case 'art/...' paths the given batches deliver themselves (staging/<B>/Assets/art)."""
    out = set()
    for b in batches:
        art = os.path.join(S, 'staging', b, 'Assets', 'art')
        for base, dirs, files in art_walk(b, art):
            for f in files:
                out.add('art/' + os.path.relpath(os.path.join(base, f), art).replace(os.sep, '/').lower())
    return out


def model_standins(text, delivered):
    """Round 9: (text, [(art define, old NIF, donor)]) - every <NIF> of a round-9 art define that names a Horizons model
    nobody delivers is pointed at its donor (DONOR_MODELS, else DONOR_BODY). Only the NIF line changes; the define
    keeps its empty KFM (both donors are static models without one)."""
    subs = []
    comments = [(c.start(), c.end()) for c in re.finditer(r'<!--.*?-->', text, re.S)]

    def entry(m):
        block = m.group(0)
        if any(a <= m.start() < b for a, b in comments):
            return block                # a commented-out entry is not content (AGENT_RULES 4)
        t = re.search(r'<Type>\s*([A-Z0-9_]+)\s*</Type>', block)

        def nif(n):
            low = n.group(2).strip().replace('\\', '/').lower()
            if '/horizons/' not in low or low in delivered:
                return n.group(0)
            donor = DONOR_MODELS.get(t.group(1) if t else '', DONOR_BODY)
            subs.append((t.group(1) if t else '?', n.group(2).strip(), donor))
            return n.group(1) + donor + n.group(3)
        return re.sub(r'(<NIF>)([^<]+)(</NIF>)', nif, block)
    new = re.sub(r'<(BonusArtInfo|ImprovementArtInfo)>.*?</\1>', entry, text, flags=re.S)
    return new, subs


# ---- round 8: the victories (install checklist 5 and 18)
VICTORY_FILE = 'Horizons_%s_CIV4VictoryInfo.xml' % VICTORY_BATCH


def victory_problems(mdir, files=None, modules_root=None):
    """[problem] for the pack's victories in a module folder (final/'s or the game's): every VICTORY_HZ_* defined there
    needs at least one building of that folder with a VictoryThreshold (iThreshold >= 1) for it - a victory without any
    condition is won by every team at turn 11 (ENGINE_FACTS_R8_ENDGAME 1b) - and Horizons_DA_CIV4VictoryInfo.xml is the
    only module victory file (victories are kept in saves by POSITION: nothing may sort before it; with modules_root,
    every module folder of the game is searched). files: only these file names count (a removal: the files that stay)."""
    out = []
    names = sorted(f for f in (files if files is not None else (os.listdir(mdir) if os.path.isdir(mdir) else []))
                   if f.lower().endswith('.xml'))
    vic, carriers = [], {}
    for f in names:
        low = f.lower()
        if low.endswith('_civ4victoryinfo.xml'):
            if f != VICTORY_FILE:
                out.append('%s: a second module victory file (only %s may exist - victories are saved by position)'
                           % (f, VICTORY_FILE))
            vic += re.findall(r'<Type>\s*(VICTORY_[A-Z0-9_]+)\s*</Type>', _strip(_read(os.path.join(mdir, f))))
        elif low.endswith('_civ4buildinginfos.xml'):
            text = _strip(_read(os.path.join(mdir, f)))
            for bm in re.finditer(r'<BuildingInfo>(.*?)</BuildingInfo>', text, re.S):
                t = re.search(r'<Type>\s*([A-Z0-9_]+)\s*</Type>', bm.group(1))
                for vm in re.finditer(r'<VictoryThreshold>(.*?)</VictoryThreshold>', bm.group(1), re.S):
                    v = re.search(r'<VictoryType>\s*([A-Z0-9_]+)\s*</VictoryType>', vm.group(1))
                    n = re.search(r'<iThreshold>\s*(-?\d+)\s*</iThreshold>', vm.group(1))
                    if v and n and int(n.group(1)) >= 1:
                        carriers.setdefault(v.group(1), []).append(t.group(1) if t else '?')
    for v in vic:
        if v.startswith('VICTORY_HZ_') and not carriers.get(v):
            out.append('%s has no threshold building in the pack - every team would win it at turn 11 (batch %s ships '
                       'only with %s)' % (v, VICTORY_BATCH, ' '.join(VICTORY_CARRIERS)))
    if modules_root and os.path.isdir(modules_root):
        for base, dirs, fs in os.walk(modules_root):
            for f in fs:
                if f.lower().endswith('_civ4victoryinfo.xml') and os.path.normcase(base) != os.path.normcase(mdir):
                    out.append('%s: a module victory file outside the pack (victories are saved by position)'
                               % os.path.relpath(os.path.join(base, f), os.path.dirname(modules_root)))
    return out


def victory_lines(mdir):
    """Report lines: each pack victory and its threshold buildings."""
    lines = []
    if not os.path.isfile(os.path.join(mdir, VICTORY_FILE)):
        return ['no pack victory file (%s)' % VICTORY_FILE]
    vic = re.findall(r'<Type>\s*(VICTORY_[A-Z0-9_]+)\s*</Type>', _strip(_read(os.path.join(mdir, VICTORY_FILE))))
    cnt = dict((v, 0) for v in vic)
    for f in sorted(os.listdir(mdir)):
        if f.lower().endswith('_civ4buildinginfos.xml'):
            for v in re.findall(r'<VictoryType>\s*(VICTORY_HZ_[A-Z0-9_]+)\s*</VictoryType>', _strip(_read(os.path.join(mdir, f)))):
                if v in cnt:
                    cnt[v] += 1
    return ['%s: %d threshold building%s' % (v, cnt[v], '' if cnt[v] == 1 else 's') for v in vic]


def gather():
    mdir = os.path.join(FINAL, 'Modules', MODULE)
    tdir = os.path.join(FINAL, 'XML', 'GameText', 'Modules', MODULE)
    os.makedirs(mdir, exist_ok=True)
    os.makedirs(tdir, exist_ok=True)
    n = 0
    # round 8: the batches that are gathered decide the generation of the tech unit; DA only with its carriers
    # round 10: --no-r10 / HZ_NO_R10=1 leaves the round-10 batches out (take = the batches gather may take)
    # round 11: --no-r11 / HZ_NO_R11=1 leaves the round-11 batches out (and --no-r10, which round 11 needs, too)
    take = [b for b in BATCHES if not (b in R10_BATCHES and no_r10()) and not (b in R11_BATCHES and (no_r11() or no_r10()))
            and not (b in R12_BATCHES and not r12_wanted(b)) and not (b in R13_BATCHES and not r13_wanted(b))
            and not (b in R14_BATCHES and not r14_wanted(b)) and not (b in R15_BATCHES and not r15_wanted(b))
            and not (b in R16_BATCHES and not r16_wanted(b)) and not (b in R17_BATCHES and not r17_wanted(b))]
    gathered = [b for b in take if staged(b)]
    # round 14 (r14-tools): the WHOLE unit or nothing, on top of the whole staged round 13 (and so 12); the mirror must
    # be current (content/r14/tools/sync_staging_r14.py sync)
    r14g = [b for b in R14_BATCHES if b in gathered]
    if r14g:
        lack14 = R14M.lacking(r14g)
        if lack14:
            raise SystemExit('gather: %s. Stage the whole round, or leave it out (--no-r14). Nothing was gathered.'
                             % '; '.join(lack14))
        lack13_ = [b for b in R13_BATCHES if staged(b) and b not in gathered]
        if lack13_:
            raise SystemExit('gather: round 14 is built on the whole round-13 game - staged round-13 batches not gathered: '
                             '%s (no --r13-acts / --no-r13 with round 14)' % ' '.join(lack13_))
        mp = R14M.mirror_problems(r14g)
        if mp:
            raise SystemExit('gather: the round-14 mirror HZ/staging is stale (%s) - run python content/r14/tools/'
                             'sync_staging_r14.py sync. Nothing was gathered.' % '; '.join(mp[:4]))
        print('  round 14: the whole unit gathered (%d batches: %s); mirror current' % (len(r14g), ' '.join(r14g)))
    # round 15 (r14-tools): the WHOLE unit or nothing, on top of the whole round 14; the mirror must be current
    r15g = [b for b in R15_BATCHES if b in gathered]
    if r15g:
        lack15 = R15M.lacking(r15g)
        if lack15:
            raise SystemExit('gather: %s. Stage the whole round, or leave it out (--no-r15). Nothing was gathered.'
                             % '; '.join(lack15))
        lack14_ = [b for b in R14_UNIT if not (staged(b) and b in gathered)]
        if lack14_:
            raise SystemExit('gather: round 15 is built on the whole round-14 game - round-14 batches not gathered: '
                             '%s (no --no-r14 with round 15)' % ' '.join(lack14_))
        mp15 = R15M.mirror_problems(r15g)
        if mp15:
            raise SystemExit('gather: the round-15 mirror HZ/staging is stale (%s) - run python content/r15/tools/'
                             'sync_staging_r15.py sync --stage-b. Nothing was gathered.' % '; '.join(mp15[:4]))
        print('  round 15: the whole unit gathered (%d batches: %s); mirror current' % (len(r15g), ' '.join(r15g)))
    # round 16 (r16-census): the WHOLE unit or nothing, on top of the whole round 15; the mirror must be current; DY's
    # sparse TechInfo file restates live technologies with Type + iCost only (R16_TOOLS.md section C)
    r16g = [b for b in R16_BATCHES if b in gathered]
    if r16g:
        lack16 = R16M.lacking(r16g)
        if lack16:
            raise SystemExit('gather: %s. Stage the whole round, or leave it out (--no-r16). Nothing was gathered.'
                             % '; '.join(lack16))
        lack15_ = [b for b in R15_UNIT if not (staged(b) and b in gathered)]
        if lack15_:
            raise SystemExit('gather: round 16 is built on the whole round-15 game - round-15 batches not gathered: '
                             '%s (no --no-r15 with round 16)' % ' '.join(lack15_))
        mp16 = R16M.mirror_problems(r16g)
        if mp16:
            raise SystemExit('gather: the round-16 mirror HZ/staging is stale (%s) - run python content/r16/tools/'
                             'sync_staging_r16.py sync --stage-b. Nothing was gathered.' % '; '.join(mp16[:4]))
        for b in r16g:
            md = os.path.join(S, 'staging', b, 'Modules', MODULE)
            for f in sorted(os.listdir(md)) if os.path.isdir(md) else []:
                if R16M.is_override_tech_file(f):
                    op = R16M.override_problems(os.path.join(md, f))
                    if op:
                        raise SystemExit('gather: %s. Nothing was gathered.' % '; '.join(op))
        print('  round 16: the whole unit gathered (%d batches: %s); mirror current' % (len(r16g), ' '.join(r16g)))
    # round 17 (r17-tools): the WHOLE unit or nothing, on top of the whole round 16; the mirror must be current
    r17g = [b for b in R17_BATCHES if b in gathered]
    if r17g:
        lack17 = R17M.lacking(r17g)
        if lack17:
            raise SystemExit('gather: %s. Stage the whole round, or leave it out (--no-r17). Nothing was gathered.'
                             % '; '.join(lack17))
        lack16_ = [b for b in R16_UNIT if not (staged(b) and b in gathered)]
        if lack16_:
            raise SystemExit('gather: round 17 is built on the whole round-16 game - round-16 batches not gathered: '
                             '%s (no --no-r16 with round 17)' % ' '.join(lack16_))
        mp17 = R17M.mirror_problems(r17g)
        if mp17:
            raise SystemExit('gather: the round-17 mirror HZ/staging is stale (%s) - run python content/r17/tools/'
                             '_stageb/sync_staging_r17.py sync --stage-b. Nothing was gathered.' % '; '.join(mp17[:4]))
        print('  round 17: the whole unit gathered (%d batches: %s); mirror current' % (len(r17g), ' '.join(r17g)))
    # round 13 (tools): the wanted acts of round 13 on top of the WHOLE staged round 12 (every act); DT with any of
    # them; NEEDS enforced (hz_r13)
    r13g = [b for b in R13_BATCHES if b in gathered]
    if r13g:
        lack12_ = [b for b in R12_BATCHES if staged(b) and b not in gathered]
        if lack12_:
            raise SystemExit('gather: round 13 is built on the whole round-12 game - staged round-12 batches not gathered: '
                             '%s (no --r12-acts / --no-r12 with round 13)' % ' '.join(lack12_))
        lack13 = R13M.lacking(r13g)
        if lack13:
            raise SystemExit('gather: round 13 - %s: stage DT (it ships with every act; tools/hz_r13.NEEDS)' % ', '.join(lack13))
        print('  round 13: acts %s; gathered %s%s' % (','.join(r13_acts()), ' '.join(r13g),
              ('; not wanted (acts): %s' % ' '.join(b for b in R13_BATCHES if staged(b) and b not in r13g))
              if any(staged(b) and b not in r13g for b in R13_BATCHES) else ''))
    # round 12 (r12-tools): the wanted acts of round 12, on top of the whole staged round 11; Act I only with its tech
    # batch KT (the texts of its technologies) - the tech unit is then round 12's (content/r12/weave/out)
    r12g = [b for b in R12_BATCHES if b in gathered]
    if r12g:
        lack11 = [b for b in R11_BATCHES if staged(b) and b not in gathered]
        if lack11:
            raise SystemExit('gather: round 12 is built on the round-11 game - staged round-11 batches not gathered: %s'
                             % ' '.join(lack11))
        a1 = [b for b in r12g if b in R12_ACT1]
        if a1 and R12M.TECH_BATCH not in a1:
            raise SystemExit('gather: round-12 Act I batches (%s) ship only with %s (the Earthworks thread: technologies '
                             'and their texts) - stage it, or leave Act I out (--r12-acts=II,III)' % (' '.join(a1), R12M.TECH_BATCH))
        lack12 = sorted(set('%s (needs %s)' % (b, n) for b in r12g for n in R12M.NEEDS.get(b, ()) if n not in r12g))
        if lack12:
            raise SystemExit('gather: round 12 - %s: they ship together (tools/hz_r12.NEEDS)' % ', '.join(lack12))
        print('  round 12: acts %s; gathered %s%s' % (','.join(r12_acts()), ' '.join(r12g),
              ('; not wanted (acts): %s' % ' '.join(b for b in R12_BATCHES if staged(b) and b not in r12g))
              if any(staged(b) and b not in r12g for b in R12_BATCHES) else ''))
    # round 11: whatever subset of the registry is staged is gathered - on top of the whole of rounds 9 and 10, and
    # only with a FINAL technology plan (the round-11 tech unit replaces round 8's under the same file names)
    r11g = [b for b in R11_BATCHES if b in gathered]
    if r11g:
        why = r11_plan_problem()
        if why:
            raise SystemExit('gather REFUSED: round-11 batches are staged (%s) but %s. Wait for the marker, or leave round '
                             '11 out (assemble.py --no-r11). Nothing was gathered.' % (' '.join(r11g), why))
        lack10 = [b for b in R9_BATCHES + R10_BATCHES if b not in gathered]
        if lack10:
            raise SystemExit('gather: round 11 is built on the round-10 game - round-9 / round-10 batches not staged: %s'
                             % ' '.join(lack10))
        print('  round 11: %d of %d registry batches staged and gathered (%s)%s' % (
            len(r11g), len([b for b in R11_BATCHES if b not in R11_DROPPED]), ' '.join(r11g),
            ('; dropped codes never gathered: %s' % ' '.join(sorted(R11_DROPPED))) if R11_DROPPED else ''))
    rnd = unit_round_for(gathered)
    if VICTORY_BATCH in gathered:
        lack = [b for b in VICTORY_CARRIERS if b not in gathered]
        if lack:
            raise SystemExit('gather: batch %s (the four victories) ships only together with %s (install checklist 18) - '
                             'not staged: %s. Take %s out of BATCHES or stage them.'
                             % (VICTORY_BATCH, ' '.join(VICTORY_CARRIERS), ' '.join(lack), VICTORY_BATCH))
    # round 10: what ships together (R10_NEEDS), and round 10 only on top of round 9
    r10g = [b for b in R10_BATCHES if b in gathered]
    if r10g:
        lack = sorted(set(n for b in r10g for n in R10_NEEDS.get(b, ()) if n not in gathered), key=R10_BATCHES.index)
        if lack:
            raise SystemExit('gather: round 10 - %s ship%s only together with %s (not staged). Stage them, or leave round '
                             '10 out (--no-r10).' % (' '.join(b for b in r10g if set(R10_NEEDS.get(b, ())) & set(lack)),
                                                     '' if len(r10g) == 1 else '', ' '.join(lack)))
        lack9 = [b for b in R9_BATCHES if b not in gathered]
        if lack9:
            raise SystemExit('gather: round 10 is built on round 9 (GX names round-9 improvements) - round-9 batches not '
                             'staged: %s' % ' '.join(lack9))
    elif os.path.isdir(STRATA):
        shutil.rmtree(STRATA)               # no round 10 in this final/: no generated plot-art file either
    weave = CU.tech_sources(CU.weave_out(rnd=rnd)) if CU.TECH_BATCH in BATCHES else None
    if weave:
        print('  tech unit: round %d (%s)' % (rnd, weave['dir']))
    for b in take:
        for sub, dst in ((os.path.join('Modules', MODULE), mdir), (os.path.join('XML', 'GameText', 'Modules', MODULE), tdir)):
            src = os.path.join(S, 'staging', b, sub)
            if not os.path.isdir(src):
                continue
            for f in sorted(os.listdir(src)):
                if f.lower().endswith('.xml'):
                    if CU.is_tech_file(f):
                        # round 7: a tech file is only ever gathered as part of the unit, from the weave output
                        if weave and weave['module'] and CU.sha(os.path.join(src, f)) == CU.sha(weave['module']):
                            print('  %s/%s = the weave\'s module tech file: gathered once, with the unit' % (b, f))
                            continue
                        raise SystemExit('gather: staging/%s holds a tech file (%s) that is not the weave\'s current module '
                                         'tech file. A tech file is installed only together with its core patch, from '
                                         '%s - take it out of the batch.' % (b, f, weave['dir'] if weave else 'the weave'))
                    shutil.copy2(os.path.join(src, f), os.path.join(dst, f))
                    n += 1
                    print('  %s/%s' % (b, f))
    # round 7: the tech unit - the module tech file, a copy of the weave output (the patch script and its data, so that
    # install uses exactly what was assembled), and the placeholder texts nothing else defines
    if weave and (weave['module'] or weave['script']):
        if weave['problems']:
            raise SystemExit('gather: the weave output is incomplete (%s) - run python content/r%d/weave/techweave.py emit'
                             % ('; '.join(weave['problems']), rnd))
        shutil.copy2(weave['module'], os.path.join(mdir, weave['name']))
        n += 1
        print('  %s/%s (the weave\'s module tech file)' % (CU.TECH_BATCH, weave['name']))
        if os.path.isdir(WEAVE_SNAP):
            shutil.rmtree(WEAVE_SNAP)
        os.makedirs(WEAVE_SNAP)
        for f in sorted(os.listdir(weave['dir'])):
            if os.path.isfile(os.path.join(weave['dir'], f)):
                shutil.copy2(os.path.join(weave['dir'], f), os.path.join(WEAVE_SNAP, f))
        print('  the weave output copied to final/weave (%d files: the core patch as it is installed)' % len(os.listdir(WEAVE_SNAP)))
        if weave['placeholder']:
            have = CU.text_keys([os.path.join(tdir, f) for f in sorted(os.listdir(tdir)) if f.lower().endswith('.xml')])
            data, kept, dropped = CU.filter_text_file(weave['placeholder'], have)
            if data:
                with open(os.path.join(tdir, os.path.basename(weave['placeholder'])), 'wb') as f:
                    f.write(data)
                n += 1
                print('  WARN: %d text keys of new technologies come from the weave\'s PLACEHOLDER file (no gathered batch '
                      'defines them; %d others are defined and were left out), e.g. %s'
                      % (len(kept), dropped, ', '.join(kept[:4])))
            else:
                print('  placeholder texts of the weave: not needed (all %d keys are defined by the batches)' % dropped)
    # round 12: re-homes onto round-12 technologies (decision 11: the live Polder build, the Super-Greenhouse Works) are
    # marked lines in EARLIER batches' staged XML ("hz-rehome r12"); an assembly without Act I takes the old line
    if not [b for b in r12g if b in R12_ACT1]:
        nre = 0
        for f in sorted(os.listdir(mdir)):
            p = os.path.join(mdir, f)
            if f.lower().endswith('.xml') and 'hz-rehome r12:' in _read(p):
                new, k = unmark_rehomes(_read(p), ['r12'])
                with open(p, 'w', encoding='latin-1', newline='') as fh:
                    fh.write(new)
                nre += k
        if nre:
            print('  round 12: Act I not gathered - %d re-homed lines (hz-rehome r12) taken back to their old technology '
                  'in final/' % nre)
    # round 12: the build tags of engine rebuilt15 need batch KA's schema lines (tools/apply_core_patch_r12.py)
    tagged = sorted(f for f in os.listdir(mdir) if f.lower().endswith('.xml') and
                    re.search(r'<(PlotTypeChange|iRiverChannel)>', _strip(_read(os.path.join(mdir, f)))))
    if tagged and 'KA' not in r12g:
        raise SystemExit('gather: %s use the build tags PlotTypeChange / iRiverChannel, which need batch KA (the schema '
                         'lines, engine rebuilt15) - stage KA' % ', '.join(tagged[:4]))
    unknown = CU.unknown_techs(mdir)
    if unknown:
        raise SystemExit('gather: %d technologies named by the gathered files are defined by no gathered tech file: %s%s. '
                         'The weave output must be gathered with them (batch TX in BATCHES, techweave.py emit%s).'
                         % (len(unknown), ', '.join('%s (%s)' % (k, unknown[k]) for k in sorted(unknown)[:6]),
                            ' ...' if len(unknown) > 6 else '',
                            ' of content/r8/weave: the round-8 unit must hold every round-8 technology' if rnd == 8 else
                            ' of content/r11/weave: the round-11 unit must hold every round-11 technology' if rnd == 11
                            else ' of content/r12/weave: the round-12 unit must hold every round-12 technology' if rnd == 12
                            else ' of content/r14/weave: the round-14 unit must hold every round-14 technology' if rnd == 14
                            else ' of content/r15/weave: the round-15 unit must hold every round-15 technology' if rnd == 15
                            else ''))
    # round 11 (DECISIONS_R11 9): a fixed Type a gathered round-11 file names must come with its owner batch
    fx = r11_fixed_missing(mdir) if r11g else []
    if fx:
        raise SystemExit('gather: %d shared round-11 Types are named but defined by no gathered batch (stage their owner '
                         'batch - NA for traditions, the thread for its capstone, IA / IB / IC for the civic categories): '
                         '%s' % (len(fx), ', '.join('%s (%s)' % (v, f) for f, v in fx[:8])))
    vp = victory_problems(mdir)
    if vp:
        raise SystemExit('gather: the victories of the gathered files are not safe:\n  ' + '\n  '.join(vp))
    # round 8: a file a round-8 batch delivers (models ...) may never have the path of a file of the round-7 game - it
    # would replace that file, and a removal of round 8 would then delete it (art/build_art.py checks the pictures)
    clash = []
    r7files = None
    nchk = 0
    for b in R8_BATCHES:
        art = os.path.join(S, 'staging', b, 'Assets', 'art')
        for base, dirs, files in art_walk(b, art):
            for f in files:
                if r7files is None:
                    r7files = r7_art_files()
                nchk += 1
                r = 'art/' + os.path.relpath(os.path.join(base, f), art).replace(os.sep, '/').lower()
                if r in r7files:
                    clash.append('%s: %s' % (b, r))
    if clash:
        raise SystemExit('gather: BAD - %d files of round-8 batches have the path of a file of the round-7 game (they would '
                         'replace it): %s. Rename them in their batch.' % (len(clash), ', '.join(clash[:8])))
    print('  round-8 delivered art files: %d checked, none has the path of a file of the round-7 game or its archives%s'
          % (nchk, '' if r7files is None else ' (%d known)' % len(r7files)))
    # round 9: the same rule against the round-8 game (a removal of round 9 would delete the replaced file)
    d9 = delivered_art([b for b in R9_BATCHES if b in gathered])
    if d9:
        r8files = r8_art_files()
        clash9 = sorted(r for r in d9 if r in r8files)
        if clash9:
            raise SystemExit('gather: BAD - %d files of round-9 batches have the path of a file of the round-8 game (they '
                             'would replace it): %s. Rename them in their batch.' % (len(clash9), ', '.join(clash9[:8])))
        print('  round-9 delivered art files: %d checked, none has the path of a file of the round-8 game or its archives '
              '(%d known)' % (len(d9), len(r8files)))
    # round 10: the same rule against the round-9 game
    d10 = delivered_art(r10g)
    if d10:
        r9files = r9_art_files()
        clash10 = sorted(r for r in d10 if r in r9files)
        if clash10:
            raise SystemExit('gather: BAD - %d files of round-10 batches have the path of a file of the round-9 game (they '
                             'would replace it): %s. Rename them in their batch.' % (len(clash10), ', '.join(clash10[:8])))
        print('  round-10 delivered art files: %d checked, none has the path of a file of the round-9 game or its '
              'archives (%d known)' % (len(d10), len(r9files)))
    # round 11: the same rule against the round-10 game (as it is before the round-11 install)
    d11 = delivered_art(r11g)
    if d11:
        r10files = r10_art_files()
        clash11 = sorted(r for r in d11 if r in r10files)
        if clash11:
            raise SystemExit('gather: BAD - %d files of round-11 batches have the path of a file of the round-10 game (they '
                             'would replace it): %s. Rename them in their batch.' % (len(clash11), ', '.join(clash11[:8])))
        print('  round-11 delivered art files: %d checked, none has the path of a file of the round-10 game or its '
              'archives (%d known)' % (len(d11), len(r10files)))
    # round 12: the same rule against the round-11 game (tools/fingerprint_after_install_r11.json + the archives)
    d12 = delivered_art(r12g)
    if d12:
        r11files = r11_art_files()
        clash12 = sorted(r for r in d12 if r in r11files)
        if clash12:
            raise SystemExit('gather: BAD - %d files of round-12 batches have the path of a file of the round-11 game (they '
                             'would replace it): %s. Rename them in their batch.' % (len(clash12), ', '.join(clash12[:8])))
        print('  round-12 delivered art files: %d checked, none has the path of a file of the round-11 game or its '
              'archives (%d known)' % (len(d12), len(r11files)))
    # round 11: batch LG's Python is optional while it is being written - say what final/ gets
    if 'LG' in r11g:
        have_py = os.path.isfile(os.path.join(S, 'staging', 'LG', 'Python', 'Contrib', 'HzGrandeur.py'))
        print('  batch LG: %s' % ('Python/Contrib/HzGrandeur.py is gathered (PACK_FILES)' if have_py else
                                  'staged WITHOUT Python/Contrib/HzGrandeur.py - no round-11 Python file is installed '
                                  '(its XML and re-home merge entries are gathered as usual)'))
    # round 9: BR's resource models - a stand-in donor in final/'s copy of the art define until the model is delivered
    std = os.path.join(FINAL_ROOT, 'MODEL_STANDINS.txt')
    if os.path.isfile(std):
        os.remove(std)
    subs_all = []
    for f in sorted(os.listdir(mdir)):
        low = f.lower()
        if not _batch_file(f, R9_BATCHES) or '_civ4artdefines_' not in low or \
                not (low.endswith('_bonus.xml') or low.endswith('_improvement.xml')):
            continue
        p = os.path.join(mdir, f)
        text = open(p, encoding='latin-1', newline='').read()
        new, subs = model_standins(text, d9)
        if not subs:
            continue
        if not standins_wanted():
            print('  %s: %d models are not delivered yet (%s ...) - gather --standins points them at donor models; '
                  'without it the art check reports them' % (f, len(subs), subs[0][1]))
            continue
        with open(p, 'w', encoding='latin-1', newline='') as fh:
            fh.write(new)
        subs_all += [(f,) + s for s in subs]
        print('  %s: %d models not delivered yet - the NIF lines point at donor models (MODEL_STANDINS.txt)' % (f, len(subs)))
    if subs_all:
        with open(std, 'w', encoding='ascii', newline='\n') as fh:
            fh.write('# round-9 art defines whose model is not delivered yet: final/\'s copy names a donor model of the game '
                     '(tools/integrate.py gather --standins)\n# file\tart define\tmodel requested\tdonor used\n')
            fh.write(''.join('%s\t%s\t%s\t%s\n' % s for s in subs_all))
    # round 8 (2026-11-15): every delivered model (art3d/nifkit.py verify) and every round-8 delivered texture
    # (art3d/texkit.py verify_dds) is checked before anything is copied - a damaged .nif crashes the game at start
    bad = verify_delivered(take)
    if bad:
        raise SystemExit('gather: BAD - %d delivered art files fail the 3D kit\'s check:\n  %s' % (len(bad), '\n  '.join(bad[:12])))
    # round 6 extension: finished art (3D landmark models) shipped in staging/<batch>/Assets/art/...
    na = 0
    for b in take:
        art = os.path.join(S, 'staging', b, 'Assets', 'art')
        for base, dirs, files in art_walk(b, art):
            for f in files:
                src = os.path.join(base, f)
                dst = os.path.join(FINAL, 'art', os.path.relpath(src, art))
                safe_copy(src, dst)         # verified byte for byte against the staged copy pack_models.py checked
                na += 1
    if na:
        print('  %d art files from the batches\' Assets/art folders' % na)
    # round 6: pack-owned Python files (staging/<batch>/Python/...) - only those registered in PACK_FILES
    npy = 0
    pdir = os.path.join(FINAL_ROOT, 'patches')
    if os.path.isdir(pdir):
        shutil.rmtree(pdir)
    for b in take:
        pyd = os.path.join(S, 'staging', b, 'Python')
        pld = payload_source(b)                 # round 12: JK stages its payload in _work/blocks
        # round 8: the payload of a batch's core-patch script (not installed as files): final/patches/<batch>
        for f in PATCH_PAYLOAD.get(b, ()) if staged(b) else ():
            if not os.path.isfile(os.path.join(pld, f)):
                if b in PATCH_PAYLOAD_OPTIONAL:         # round 11: LG's payload is optional (its script checks it)
                    print('  %s/Python/%s: not staged - no payload for %s\'s core-patch script (none needed unless its '
                          'script names it)' % (b, f, b))
                    continue
                raise SystemExit('gather: %s/%s is missing (the payload of %s\'s core-patch script)' % (os.path.relpath(pld, S), f, b))
            os.makedirs(os.path.join(pdir, b), exist_ok=True)
            shutil.copy2(os.path.join(pld, f), os.path.join(pdir, b, f))
            print('  %s/%s -> final/patches/%s (core-patch payload)' % (os.path.relpath(pld, os.path.join(S, 'staging')), f, b))
        # round 13: optional payload files (DT's History-tab patch): copied when staged, the script works without them
        for f in R13M.OPTIONAL_PAYLOAD.get(b, ()) if staged(b) else ():
            if os.path.isfile(os.path.join(pld, f)):
                os.makedirs(os.path.join(pdir, b), exist_ok=True)
                shutil.copy2(os.path.join(pld, f), os.path.join(pdir, b, f))
                print('  %s/%s -> final/patches/%s (optional core-patch payload)' % (os.path.relpath(pld, os.path.join(S, 'staging')), f, b))
        # round 12: pack files staged as staging/<B>/Assets/<path> (JK) - registered ones only (round 13 the same)
        if b in NEW_LAYOUT and staged(b):
            for rel, owner in sorted(PACK_FILES.items()):
                if owner != b:
                    continue
                src_ = pack_source(b, rel)
                if not src_:
                    if rel not in R12M.OPTIONAL_PACK_FILES + R13M.OPTIONAL_PACK_FILES:
                        raise SystemExit('gather: batch %s is staged without its pack file %s' % (b, rel))
                    continue
                if os.path.normcase(src_).startswith(os.path.normcase(pyd) + os.sep):
                    continue                    # staging/<B>/Python/...: the loop below copies it
                dst = os.path.join(FINAL, *rel.split('/'))
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                shutil.copy2(src_, dst)
                npy += 1
                print('  %s/%s (staged under Assets/)' % (b, rel))
            ast = os.path.join(S, 'staging', b, 'Assets', 'Python')
            for base, dirs, files in os.walk(ast):
                dirs[:] = [d for d in dirs if d != '__pycache__']
                for f in files:
                    rel = 'Python/' + os.path.relpath(os.path.join(base, f), ast).replace(os.sep, '/')
                    if f.lower().endswith('.py') and PACK_FILES.get(rel) != b:
                        raise SystemExit('gather: %s/Assets/%s is not registered in PACK_FILES (tools/hz_r12.py / hz_r13.py) - '
                                         'register it or take it out of the batch' % (b, rel))
        for base, dirs, files in os.walk(pyd):
            dirs[:] = [d for d in dirs if d != '__pycache__']
            for f in files:
                if not f.lower().endswith('.py'):
                    continue
                rel = 'Python/' + os.path.relpath(os.path.join(base, f), pyd).replace(os.sep, '/')
                if os.path.normcase(base) == os.path.normcase(pyd) and f in PATCH_PAYLOAD.get(b, ()):
                    continue
                if R13M.SOURCE_OF.get(rel) == b:
                    continue                    # round 13 (decision 19): authored here, gathered with its owner (DT)
                if PACK_FILES.get(rel) != b:
                    raise SystemExit('gather: %s/%s is not registered in PACK_FILES of tools/integrate.py (uninstall could '
                                     'not remove it) - register it or take it out of the batch' % (b, rel))
                dst = os.path.join(FINAL, *rel.split('/'))
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                shutil.copy2(os.path.join(base, f), dst)
                npy += 1
                print('  %s/%s' % (b, rel))
    # round 8: batch DA patches round 7's pack file HzTapestry.py; final/ carries it patched, exactly as DA's script will
    # leave it in the game (TX's script rewrites the staged copy at every install, DA's script patches it again)
    tap = os.path.join(FINAL, 'Python', 'Contrib', 'HzTapestry.py')
    if 'DA' in gathered and os.path.isfile(tap):
        sys.path.insert(0, HERE)
        import apply_core_patch_da as DAP
        try:
            data = DAP.patch_text(DAP.TAPESTRY, open(tap, 'rb').read(), os.path.join(pdir, 'DA'))
        except ValueError as e:
            raise SystemExit('gather: DA\'s patch of HzTapestry.py does not apply to TX\'s copy: %s' % e)
        with open(tap, 'wb') as fh:
            fh.write(data)
        print('  final/Assets/Python/Contrib/HzTapestry.py: DA\'s three insertions applied (as DA\'s script does at install)')
    # round 9: batch BA patches HzTapestry.py too (the first-copy guarantee in round 7's _doProspect), AFTER DA - its
    # staged script runs after DA's at install (BATCHES order), so final/ carries the file with both
    if 'BA' in gathered and os.path.isfile(tap):
        bap_dir = os.path.join(S, 'staging', 'BA', '_work')
        old_dwb = sys.dont_write_bytecode
        sys.dont_write_bytecode = True          # no __pycache__ in the staging folder
        sys.path.insert(0, bap_dir)
        try:
            import apply_core_patch_ba as BAP
            data = BAP.patch_text(BAP.TAPESTRY, open(tap, 'rb').read(), os.path.join(pdir, 'BA'))
        except ValueError as e:
            raise SystemExit('gather: BA\'s patch of HzTapestry.py does not apply to final\'s copy: %s' % e)
        finally:
            sys.path.remove(bap_dir)
            sys.dont_write_bytecode = old_dwb
        with open(tap, 'wb') as fh:
            fh.write(data)
        print('  final/Assets/Python/Contrib/HzTapestry.py: BA\'s insertions applied after DA\'s (as BA\'s script does at install)')
    if r10g:
        gather_r10(r10g)
    # round 11: when LG's staged core-patch script edits a PACK file (HzTapestry.py ...) at install, final/ must carry
    # the file as the install leaves it (BA's rule above). The contract: the script defines
    #   gather_final(final_assets_dir, payload_dir) -> [lines]
    # which edits final/'s copies in place (idempotent). A script without that function patches only core files.
    lgs = os.path.join(S, 'staging', 'LG', '_work', 'apply_core_patch_lg.py')
    if 'LG' in r11g and os.path.isfile(lgs):
        lgd = os.path.dirname(lgs)
        old_dwb = sys.dont_write_bytecode
        sys.dont_write_bytecode = True
        sys.path.insert(0, lgd)
        try:
            import apply_core_patch_lg as LGP
            if hasattr(LGP, 'gather_final'):
                for l in LGP.gather_final(FINAL, os.path.join(pdir, 'LG')) or []:
                    print('  LG: %s' % l)
            else:
                print('  LG: apply_core_patch_lg.py has no gather_final() - it is taken to patch core files only')
        except ValueError as e:
            raise SystemExit('gather: LG\'s pack-file patch does not apply to final\'s copies: %s' % e)
        finally:
            sys.path.remove(lgd)
            sys.dont_write_bytecode = old_dwb
    # round 13 (tools): a round-13 tools-side core-patch script that edits a PACK file (DT: the World tab in JK's
    # HzHistory.py) defines gather_final(final_assets_dir, payload_dir) - LG's contract: final/ then carries the file
    # exactly as the install leaves it (verify_installed compares it byte for byte)
    for b in [x for x in R13_BATCHES if x in r13g]:
        for sc in R13M.tool_patches(b):
            old_dwb = sys.dont_write_bytecode
            sys.dont_write_bytecode = True
            try:
                import importlib.util
                spec = importlib.util.spec_from_file_location('_r13_patch_' + b, sc)
                mod_ = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(mod_)
                if hasattr(mod_, 'gather_final'):
                    for l in mod_.gather_final(FINAL, os.path.join(pdir, b)) or []:
                        print('  %s: %s' % (b, l))
            except ValueError as e:
                raise SystemExit('gather: %s\'s pack-file patch does not apply to final\'s copies: %s' % (b, e))
            finally:
                sys.dont_write_bytecode = old_dwb
    # 2026-11-17 (batch XB): every great person of final/ has its name text and its _PEDIA text (the popup of
    # Python/Sparth/GreatPersonBornDisplay.py shows the raw key otherwise)
    gpn, gpp = gp_problems(FINAL_ROOT)
    if gpp:
        raise SystemExit('gather: %d of the %d great-person names of final/ lack a text:\n  %s\nRun python tools/gen_xb.py '
                         '(batch XB) after the gp_names tables.' % (len(gpp), gpn, '\n  '.join(gpp[:12])))
    print('  great-person names: %d unique names, each with its name text and its _PEDIA text' % gpn)
    print('gathered %d files into %s' % (n + na + npy, FINAL))


def gp_problems(root):
    """(number of unique names, [problem]) for <root>/Assets (the game, or final/): every <UniqueName> of the Horizons
    module has a name text and a _PEDIA text in the pack's text files (tools/gen_xb.py verify)."""
    import gen_xb
    return gen_xb.verify(root)


def gather_r10(r10g):
    """Round 10, end of gather: (1) final/'s HzAtlas.py (AY's pack file) gets strata_py_patch.py's line, as the install
    leaves the game's copy; (2) the plot-art file is GENERATED against the original live file of the game being
    installed into (MOD) and the staged batches = the gathered ones, into final/strata; (3) every model it names must be
    in final/ (a missing model can crash the game)."""
    atlas = os.path.join(FINAL, 'Python', 'Contrib', 'HzAtlas.py')
    if os.path.isfile(atlas):
        k = SU.edit_pack_file(atlas, 'Assets/Python/Contrib/HzAtlas.py')
        print('  final/Assets/Python/Contrib/HzAtlas.py: %s' % ('%d line edited by strata_py_patch.py (as its apply does '
                                                                 'at install)' % k if k else 'strata_py_patch.py\'s line already in'))
    staged_g = sorted(os.path.basename(d) for d in __import__('glob').glob(os.path.join(S, 'staging', 'G*'))
                      if os.path.isdir(d) and staged(os.path.basename(d)))
    if [b for b in staged_g if b not in r10g]:
        raise SystemExit('gather: the plot-art generator reads every staged staging/G* folder, but %s is not gathered - '
                         'register it in R10_BATCHES or take it out of staging' % ' '.join(b for b in staged_g if b not in r10g))
    ok, lines = SU.generate_lsystem(MOD, STRATA)
    for l in lines:
        print('  ' + l)
    if not ok:
        raise SystemExit('gather: the round-10 plot-art file could not be generated (above)')
    data = SU.strata_data(STRATA)
    have = set()
    for base, dirs, files in os.walk(os.path.join(FINAL, 'art')):
        for f in files:
            have.add(os.path.relpath(os.path.join(base, f), FINAL).replace(os.sep, '/').lower())
    pack = [p for p in data['nifs'] if '/horizons/' in p]
    miss = [p for p in pack if p not in have]
    if miss:
        raise SystemExit('gather: the generated plot-art file names %d pack models that final/ does not carry: %s'
                         % (len(miss), ', '.join(miss[:6])))
    print('  final/strata: the plot-art file names %d models, %d of them pack models - all in final/' % (len(data['nifs']), len(pack)))
    # decision 40: the art defines of the live improvements that now draw static models (a module file that REPLACES
    # the core entries, tools/strata_unit.py), then the KFM rule over every ArtRef of the generated file
    ovr, lines = r10_overrides(MOD, have)
    for l in lines:
        print('  ' + l)
    if ovr:
        with open(os.path.join(FINAL, 'Modules', MODULE, SU.OVERRIDE_FILE), 'wb') as fh:
            fh.write(ovr)
    n, probs = SU.kfm_rule(data['file'], override_bytes=ovr)
    if probs:
        raise SystemExit('gather: decision 40, KFM rule - %d of %d ArtRefs of the generated plot-art file do not match '
                         'their art define (the exe crashes on these):\n  %s' % (len(probs), n, '\n  '.join(probs)))
    print('  KFM rule (decision 40): %d ArtRefs of the plot-art file, each with a KFM exactly when its art define has '
          'one (art-define overrides applied)' % n)


def r10_overrides(mod, have_art):
    """Decision 40: (bytes of the module art-define override file or None, report lines). have_art = lower-case
    'art/...' paths that will be in the game (final/'s or the stage's): every override model must be among them.
    SystemExit on a problem."""
    rows, src, fb = SU.read_overrides()
    if not rows:
        return None, ['art-define overrides: no list (%s) - none written' % SU.OVERRIDES_TSV]
    core = SU.override_core_path(mod)
    if not core:
        raise SystemExit('round 10: the core improvement art file (%s) is missing - the overrides cannot be built' % SU.CORE_ARTDEF_REL)
    try:
        data = SU.override_xml(core, rows)
    except ValueError as e:
        raise SystemExit('round 10: art-define override not possible: %s' % e)
    miss = [r['nif'] for r in rows if r['nif'].replace('\\', '/').lower() not in have_art]
    if miss:
        raise SystemExit('round 10: the art-define overrides name %d models that are not delivered: %s' % (len(miss), ', '.join(miss)))
    return data, ['art-define overrides (decision 40): %d live art defines replaced by %s (from %s%s): %s' % (
        len(rows), SU.OVERRIDE_FILE, os.path.relpath(src, S), ' - the HAND-WRITTEN FALLBACK: the generator\'s list does '
        'not exist yet' if fb else '', ', '.join(r['type'][len('ART_DEF_IMPROVEMENT_'):] for r in rows))]


def fonts():
    """Round 7: final/Assets/res/Fonts = the game's two font textures with the glyph cells of the gathered resources
    (run after gather and pack art). Built from the ORIGINAL textures of the mod (the *.pre-horizons.bak once the
    pack is installed), so the result does not depend on what is installed. Returns the number of problems."""
    import tempfile
    mdir = os.path.join(FINAL, 'Modules', MODULE)
    defs = sorted(os.path.join(mdir, f) for f in os.listdir(mdir) if f.lower().endswith('_civ4artdefines_bonus.xml')) \
        if os.path.isdir(mdir) else []
    # round 8: religions, corporations and properties of the pack have cells addressed by character code
    cfiles = sorted(os.path.join(mdir, f) for f in os.listdir(mdir) if any(f.lower().endswith(k[0]) for k in CU.FONT_KINDS)) \
        if os.path.isdir(mdir) else []
    if os.path.isdir(FONT_FINAL):
        shutil.rmtree(FONT_FINAL)
    if not defs and not cfiles:
        print('fonts: no resource art defines and no religion / corporation / property files in final/ - the game fonts '
              'stay as they are')
        return 0
    tmp = tempfile.mkdtemp(prefix='hz_font_')
    try:
        orig = CU.font_originals(MOD, tmp)
        # round 9: --standins also gives a BR glyph without any picture (no painted glyph, no painted icon) a stand-in
        # disc (core_units.standin_glyph); without it that cell is a FONT PROBLEM
        cells, lines, problems = CU.font_plan(defs, orig, standin='--standins' in sys.argv) if defs else ({}, [], [])
        ccells, clines, cprob = CU.font_plan_codes(cfiles, orig, standin='--standins' in sys.argv) if cfiles else ({}, [], [])
        problems += cprob
        for l in lines + clines:
            print(l)
        if cells or ccells:
            for fn, data in CU.font_build_all(orig, cells, ccells).items():
                CU.write_exact(os.path.join(FONT_FINAL, fn), data)
                print('  final/Assets/res/Fonts/%s: %d bytes (original %d)' % (fn, len(data), os.path.getsize(os.path.join(orig, fn))))
            print('fonts: %d resource cells and %d religion / corporation / property cells painted into copies of the '
                  'original textures' % (len(cells), len(ccells)))
        else:
            print('fonts: the resources name no empty glyph cell - the game fonts stay as they are')
        for p in problems:
            print('  FONT PROBLEM: ' + p)
        return len(problems)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def retrofit():
    """Add <MovieDefineTag> to the FutureBuildings wonders that have no splash (edited copies go to final/)."""
    rows = list(csv.DictReader(open(os.path.join(S, 'content', 'fb_wonders_no_splash.tsv'), encoding='utf-8'), delimiter='\t'))
    by_file = {}
    skipped = []
    for r in rows:
        sid = r['type'].lower().replace('building_', '', 1)
        if not os.path.exists(os.path.join(S, 'art', 'prod', 'splash', sid + '.png')):
            skipped.append(r['type'])      # no painted splash yet: leave that wonder untouched
            continue
        by_file.setdefault(r['source_file'], []).append(r['type'])
    if skipped:
        print('  no splash rendered for %d wonders (left without a movie tag): %s' % (len(skipped), ', '.join(skipped)))
    # start from a clean slate so files without any retrofit are not left over from an earlier run
    od = os.path.join(FINAL, 'Modules', 'FutureBuildings')
    if os.path.isdir(od):
        shutil.rmtree(od)
    out_dir = os.path.join(FINAL, 'Modules', 'FutureBuildings')
    os.makedirs(out_dir, exist_ok=True)
    total = 0
    for fn, types in sorted(by_file.items()):
        path = os.path.join(ASSETS, 'Modules', 'FutureBuildings', fn)
        if os.path.exists(path + BAK):
            path = path + BAK      # the pack is already installed: start again from the pristine copy
        raw = open(path, 'rb').read()
        nl = b'\r\n' if b'\r\n' in raw else b'\n'
        text = raw.decode('utf-8')
        for t in types:
            # locate this building's entry (outside comments: these files have none inside entries)
            m = re.search(r'<Type>%s</Type>' % re.escape(t), text)
            assert m, (fn, t)
            end = text.index('</BuildingInfo>', m.end())
            entry = text[m.start():end]
            assert '<MovieDefineTag>' not in entry, (fn, t, 'already has a movie tag')
            am = re.search(r'([ \t]*)<ArtDefineTag>[^<]*</ArtDefineTag>', entry)
            assert am, (fn, t, 'no ArtDefineTag')
            suffix = t[len('BUILDING_'):]
            ins = '%s%s<MovieDefineTag>ART_DEF_MOVIE_HZ_%s</MovieDefineTag>' % (nl.decode(), am.group(1), suffix)
            pos = m.start() + am.end()
            text = text[:pos] + ins + text[pos:]
            total += 1
        open(os.path.join(out_dir, fn), 'wb').write(text.encode('utf-8'))
        print('  %s: %d movie tags added' % (fn, len(types)))
    print('retrofit: %d tags in %d files' % (total, len(by_file)))


def _tree(root):
    """{path below root: (size, time in ns)} of every file below root. One listing per FOLDER: os.scandir hands out
    size and time with the listing, where os.path.exists + filecmp cost three calls per file - on the PC of a round
    in progress (every core busy) that was four minutes for 1,700 files."""
    out = {}
    stack = [root]
    cut = len(root.rstrip('\\/')) + 1
    while stack:
        d = stack.pop()
        try:
            it = os.scandir(d)
        except OSError:
            continue
        with it:
            for e in it:
                if e.is_dir(follow_symlinks=False):
                    stack.append(e.path)
                else:
                    st = e.stat()
                    out[e.path[cut:]] = (st.st_size, st.st_mtime_ns)
    return out


def planned(deep=False):
    """(relative path, source, destination, status 'new' | 'same' | 'CHANGE') for every file under final/Assets.
    deep=False (the plan): a file that has the size and the time stamp of final's copy counts as the same - install
    copies every file with its time stamp - and only the others are read. deep=True (the verification at the end of
    an install, `check --deep`): every file is compared byte for byte."""
    fin = _tree(FINAL)
    live = {}
    for d in sorted(set(os.path.dirname(rel) for rel in fin)):
        try:
            it = os.scandir(os.path.join(ASSETS, d))
        except OSError:
            continue
        with it:
            for e in it:
                if not e.is_dir(follow_symlinks=False):
                    st = e.stat()
                    live[os.path.normcase(os.path.join(d, e.name))] = (st.st_size, st.st_mtime_ns)
    out = []
    for rel, (size, when) in fin.items():
        src = os.path.join(FINAL, rel)
        dst = os.path.join(ASSETS, rel)
        cur = live.get(os.path.normcase(rel))
        if cur is None:
            st = 'new'
        elif cur[0] != size:
            st = 'CHANGE'
        elif not deep and cur[1] == when:
            st = 'same'
        else:
            st = 'same' if filecmp.cmp(src, dst, shallow=False) else 'CHANGE'
        out.append((rel, src, dst, st))
    return sorted(out)


def _state_lines(out):
    """The lines of a core-patch script's check output that say what is applied or pending."""
    keep = []
    for l in out.splitlines():
        if l.startswith('    ') and not l.startswith('    backup') and \
                any(w in l for w in ('applied', 'pending', 'ANCHOR', 'MARKERS', 'NEWLINE', 'FOUND', 'upgrade')):
            keep.append(l.strip())
    return keep


def check():
    """The install plan. Returns 1 when the tech unit is in a half state (or a named technology is undefined)."""
    rc = 0
    deep = '--deep' in sys.argv
    pl = planned(deep)
    cnt = {}
    for rel, src, dst, st in pl:
        cnt[st] = cnt.get(st, 0) + 1
        if st == 'CHANGE':
            print('  will replace%s: %s' % ('' if owned(rel) else ' (backup first)', rel))
    top = {}
    for rel, src, dst, st in pl:
        key = os.sep.join(rel.split(os.sep)[:3])
        top[key] = top.get(key, 0) + 1
    for k in sorted(top):
        print('  %5d  %s' % (top[k], k))
    print('files: %d  %s  (%s)' % (len(pl), cnt, 'every file compared byte for byte' if deep else
                                     'same = size and time stamp of final\'s copy; check --deep compares every byte, as the end of an install does'))
    st_ = stale_files()
    print('stale files install would prune from the pack\'s own folders (not in final): %d' % len(st_))
    for rel in st_:
        print('  will prune: %s' % rel)
    print('map script: %s (live: %s; final/: %s)%s' % (
        map_status(), R13M.map_name(MAP_DST), R13M.map_name(MAP_SRC) if os.path.isfile(MAP_SRC) else 'none',
        ('; kept before round 13: %s' % r13_map_state().get('name')) if r13_map_state() else ''))
    # patch 16.1 (r16-census): final/, the game, the engine, the kept pre-16.1 files
    p161f = [b for b in R161 if in_final(b)]
    p161i = [b for b in R161 if b in installed_batches()]
    if p161f or p161i or P161M.state(MOD):
        cur161 = SU.dll_in_use(MOD)[0]
        st161 = P161M.state(MOD)
        print('patch 16.1: final/ carries %s; installed %s; DLL in use %s; kept pre-16.1 files: %s' % (
            ' '.join(p161f) or '-', ' '.join(p161i) or '-', cur161,
            ('%d (since %s)' % (len(st161.get('files', {})), st161.get('since'))) if st161 else 'none'))
        if p161i and not cur161.startswith(P161M.GROW_PREFIX):
            print('  note: 16.1 is installed but the DLL is %s - no save converts until "integrate.py engine use %s"'
                  % (cur161, P161M.ENGINE))
        if p161f and not p161i:
            print('  install keeps %d game files first (tools/hz_p161.py), then copies; the engine comes after it'
                  % len(P161M.REPLACES))
        for p in P161M.problems(MOD, p161i):
            rc = 1
            print('  !!! patch 16.1: ' + p)
    # round 17 (r17-tools): final/ and the game
    r17f = [b for b in R17_BATCHES if in_final(b)]
    r17i = r17_installed()
    if r17f or r17i:
        print('round 17: final/ carries %d of %d (%s); installed %d' % (len(r17f), len(R17_UNIT), ' '.join(r17f) or '-',
                                                                     len(r17i)))
        for p in R17M.lacking(r17f) + R17M.lacking(r17i):
            rc = 1
            print('  !!! round 17: ' + p)
    r13f = [b for b in R13_BATCHES if in_final(b)]
    r13i = r13_installed()
    if r13f or r13i:
        for act in ('I', 'II', 'III'):
            print('round 13 act %s: final/ %s; installed %s' % (act, ' '.join(b for b in r13f if R13_ACT[b] == act) or '-',
                                                               ' '.join(b for b in r13i if R13_ACT[b] == act) or '-'))
    print('core patches (applied by install after the files):')
    for b, s in legacy_scripts():
        r, out = run_legacy(s, 'check')
        bad = [l for l in out.splitlines() if 'ANCHOR FOUND' in l and ' required ' in l]
        print('  %s (%s check): %s' % (b, os.path.basename(s), 'ok' if r == 0 and not bad else 'PROBLEM'))
        for l in out.splitlines():
            if l.strip():
                print('    ' + ' '.join(l.split()))
    for b, s in core_scripts(final_only=True):
        r, out = run_patch(s, ['check'], quiet=True)
        print('  %s (%s check): %s' % (b, os.path.basename(s), 'ok' if r == 0 else 'PROBLEM (exit %d)' % r))
        for l in _state_lines(out):
            print('    ' + l)
    for b, s in core_scripts():
        if not in_final(b):
            print('  %s (%s): staged, but final/ does not carry batch %s - not applied by install' % (b, os.path.basename(s), b))
    r, out = run_patch(CORE_PATCH, ['check'] + table_batches(), quiet=True) if table_batches() else (0, '')
    print('  core_patch.py check %s: %s' % (' '.join(table_batches()) or '(no batch with a table in final/)', 'ok' if r == 0 else 'PROBLEM (exit %d)' % r))
    for l in out.splitlines():
        if l.startswith('Assets/') or 'in block' in l or 'elsewhere' in l:
            print('    ' + l.strip())
    # ---- round 7: the two core units
    print('tech unit (module tech file + patch of the core tech file):')
    st = CU.tech_state(MOD)
    for l in st['lines']:
        print('  ' + l)
    # round 8: which generation is installed, which one final/ carries, and the archived round-7 unit
    fin_gen = 'r15' if any(in_final(b) for b in R15_BATCHES) else 'r14' if any(in_final(b) for b in R14_BATCHES) else 'r12' if any(in_final(b) for b in R12_ACT1) else 'r11' if any(in_final(b) for b in R11_BATCHES) else \
        'r8' if any(in_final(b) for b in R8_BATCHES + R9_BATCHES) else ('r7' if final_tech_files() else 'none')
    # round 9: which round-9 batches final/ carries and are installed, and the archive of the round-8 files
    r9f = [b for b in R9_BATCHES if in_final(b)]
    r9i = sorted(installed_batches() & set(R9_BATCHES), key=R9_BATCHES.index)
    print('round 9: final/ carries %d batches (%s); installed %d (%s); round-8 state archive: %s' % (
        len(r9f), ' '.join(r9f) or '-', len(r9i), ' '.join(r9i) or '-',
        ('%d files in %s' % (len(r8_state()), R8_STATE)) if r8_state() else 'none'))
    if r9i and not r8_state():
        print('  note: round 9 is installed but no round-8 state is archived - a removal of round 9 then relies on the '
              'entry-exact removal and the font rebuild alone (no byte-for-byte guarantee)')
    # round 10: the batches, the engine unit, the generated plot-art file, the archive of the round-9 files
    r10f = [b for b in R10_BATCHES if in_final(b)]
    r10i = r10_installed()
    if r10f or r10i or SU.engine_state(MOD):
        est = SU.engine_state(MOD)
        cur, h = SU.dll_in_use(MOD)
        print('round 10: final/ carries %d batches (%s); installed %d (%s); round-9 state archive: %s' % (
            len(r10f), ' '.join(r10f) or '-', len(r10i), ' '.join(r10i) or '-',
            ('%d files in %s' % (len(r9_state()), R9_STATE)) if r9_state() else 'none'))
        print('  engine unit: in use %s (sha1 %s); record %s' % (cur, (h or '?')[:12], (
            'before round 10 %s, round 10 uses %s (%s)' % (est.get('before'), est.get('dll'), SU.engine_state_path(MOD)))
            if est else 'none'))
        if r10f and not r10i:
            want = SU.wanted_dll() or est.get('dll') or SU.DEFAULT_DLL
            print('  install would switch the DLL to %s first (variant %s; give another with install --dll <name>)'
                  % (want, SU.variant_state(MOD, want)))
        data = SU.strata_data(STRATA)
        if r10f:
            print('  final/strata: %s' % ('plot-art file %d bytes, %s Types drawn, made from the original %s (%s)' % (
                data['generated_bytes'], data['drawn'], data['source_sha256'][:12], data['source']) if data else
                'MISSING - assemble again'))
            ov = os.path.join(FINAL, 'Modules', MODULE, SU.OVERRIDE_FILE)
            print('  art-define overrides (decision 40): %s' % (
                '%s, %d entries' % (SU.OVERRIDE_FILE, open(ov, 'rb').read().count(b'<ImprovementArtInfo>')) if os.path.isfile(ov)
                else 'none in final/'))
        if r10i and not est:
            print('  note: round-10 files are in the game but no round-10 install of the tools put them there (a test '
                  'copy by hand?): %s' % ' '.join(r10i))
        if est and set(r10i) != set(r10f):
            rc = 1
            print('  !!! round 10 is installed only in part (installed: %s; final/ carries: %s) - an install or a removal '
                  'was interrupted: run "python tools/integrate.py install --dll %s" again to complete it, or "python '
                  'tools/integrate.py remove %s" to take round 10 out (the game loads either way)'
                  % (' '.join(r10i) or 'none', ' '.join(r10f) or 'none', est.get('dll'), ' '.join(R10_BATCHES)))
        for p in r10_problems():
            rc = 1
            print('  !!! round 10: ' + p)
    # round 11 (tools-B): the batches, the plan state, the round-10 archive, the archived round-8 unit. Printed only when
    # round 11 is in final/ or in the game (a round-10 game prints exactly what it printed before)
    r11f = [b for b in R11_BATCHES if in_final(b)]
    r11i = r11_installed()
    if r11f or r11i or r10_state():
        print('round 11: final/ carries %d batches (%s); installed %d (%s); round-10 state archive: %s' % (
            len(r11f), ' '.join(r11f) or '-', len(r11i), ' '.join(r11i) or '-',
            ('%d files in %s' % (len(r10_state()), R10_STATE)) if r10_state() else 'none'))
        why = r11_plan_problem()
        print('  technology plan: %s; archived round-8 unit (tools/tech_units/r8): %s; fingerprint of the round-10 game '
              '(tools/%s): %s' % ('final' if not why else 'NOT final', '; '.join(CU.archive_problems(CU.R8_UNIT)) or 'ok',
                                  R10_FP_FILE, 'present' if r10_game_had() is not None else 'missing'))
        if r11f and why:
            rc = 1
            print('  !!! final/ carries round 11 but %s - install would refuse' % why)
        if r11f and CU.archive_problems(CU.R8_UNIT):
            rc = 1
            print('  !!! without a sound round-8 archive, remove <round-11 batches> could not put round 8 back')
        if r11i and set(r11i) != set(r11f):
            print('  note: installed round-11 batches differ from final/ (installed: %s; final/: %s) - install brings the '
                  'game to final/, or remove takes the installed ones out' % (' '.join(r11i) or 'none', ' '.join(r11f) or 'none'))
        if r11i and CU.unit_round(MOD) != 'r11' and not (CU.unit_round(MOD) == 'r12' and set(r12_installed()) & set(R12_ACT1)) \
                and not (CU.unit_round(MOD) in ('r14', 'r15') and r14_installed()):
            rc = 1
            print('  !!! round-11 files are installed but the tech unit is %s, not round 11\'s - install again or remove %s'
                  % (CU.unit_round(MOD), ' '.join(r11i)))
        fx = r11_fixed_missing(os.path.join(FINAL, 'Modules', MODULE)) if r11f else []
        for f, v in fx[:6]:
            rc = 1
            print('  !!! final/: %s names the shared Type %s, which no file of final/ defines' % (f, v))
    # round 12 (r12-tools): per act, final/ and the game; the archives; the Act I engine. Printed only when round 12 is
    # in final/ or in the game or archived (a round-11 game prints exactly what it printed before)
    r12f = [b for b in R12_BATCHES if in_final(b)]
    r12i = r12_installed()
    if r12f or r12i or r11_state() or r12_engine_state():
        for act, codes in (('I', R12_ACT1), ('II', R12_ACT2), ('III', R12_ACT3)):
            f_ = [b for b in codes if b in r12f]
            i_ = [b for b in codes if b in r12i]
            print('round 12 Act %s: final/ carries %s; installed %s' % (act, ' '.join(f_) or '-', ' '.join(i_) or '-'))
        e12 = r12_engine_state()
        print('  round-11 state archive: %s; archived round-11 unit (tools/tech_units/r11): %s; fingerprint of the round-11 '
              'game (tools/%s): %s; Act I engine record: %s' % (
                  ('%d files in %s' % (len(r11_state()), R11_STATE)) if r11_state() else 'none',
                  '; '.join(CU.archive_problems(CU.R11_UNIT)) or 'ok', R11_FP_FILE,
                  'present' if r11_game_had() is not None else 'missing',
                  ('before %s, Act I uses %s' % (e12.get('before'), e12.get('dll'))) if e12 else 'none'))
        if any(b in R12_ACT1 for b in r12f) and CU.archive_problems(CU.R11_UNIT):
            rc = 1
            print('  !!! without a sound round-11 archive, remove <Act I batches> could not put round 11 back')
        if r12f and not r12i and r11_game_had() is None:
            print('  note: install will refuse until the fingerprint tools/%s is taken' % R11_FP_FILE)
        gone_ = [b for b in r12i if b not in r12f]
        staged_test = os.path.exists(os.path.join(MOD, 'test_stage_manifest.json') if os.environ.get('HZ_MOD_ROOT')
                                     else os.path.join(HERE, 'test_stage_manifest.json'))
        if gone_:
            print('  note: installed round-12 batches that final/ does not carry: %s - %s' % (' '.join(gone_), (
                'a TEST STAGE holds them (python tools/test_stage.py status / remove)' if staged_test else
                'install refuses; remove them first')))
        for p in r12_problems():
            rc = 1
            print('  !!! round 12: ' + p)
    if os.path.isfile(os.path.join(FINAL_ROOT, 'MODEL_STANDINS.txt')):
        nst = sum(1 for l in open(os.path.join(FINAL_ROOT, 'MODEL_STANDINS.txt')) if l.strip() and not l.startswith('#'))
        print('  final/ carries %d STAND-IN models (final/MODEL_STANDINS.txt): a test install, not the finished round' % nst)
    if os.path.isfile(os.path.join(FINAL_ROOT, 'STANDINS.txt')):
        nst = sum(1 for l in open(os.path.join(FINAL_ROOT, 'STANDINS.txt')) if l.strip() and not l.startswith('#'))
        print('  final/ carries %d STAND-IN pictures (final/STANDINS.txt)' % nst)
    print('  generation installed: %s; final/ carries: %s (round-7 archive %s)' % (
        CU.unit_round(MOD), fin_gen, 'ok' if not CU.archive_problems() else '; '.join(CU.archive_problems())))
    if CU.archive_problems() and fin_gen in ('r8', 'r11', 'r12'):
        rc = 1
        print('  !!! without a sound round-7 archive, remove <round-8 batches> could not put round 7 back')
    try:
        src = unit_src()
    except SystemExit as e:
        src = None
        rc = 1
        print('  !!! %s' % e)
    if src:
        pre = CU.tech_preflight(MOD, src)
        for l in pre['lines']:
            print('  ' + l)
        if not pre['ok']:
            rc = 1
            print('  !!! the tech unit in final/ fails its preflight: install would refuse')
        elif st['kind'] == 'installed':
            core_same = open(st['core'], 'rb').read() == pre['expected']
            mod_same = [m for m in st['modules'] if CU.sha(os.path.join(MOD, m)) == CU.sha(src['module'])]
            print('  installed core file %s what final/ gives; installed module tech file %s final\'s%s'
                  % ('=' if core_same else 'DIFFERS from', '=' if mod_same else 'DIFFERS from',
                     '' if core_same and mod_same else ' - install takes the old patch off, copies, patches again'))
        elif st['kind'] == 'absent':
            print('  install will add the module tech file and then patch the core tech file (backup first)')
    elif not final_tech_files() and st['kind'] != 'absent':
        print('  final/ carries no module tech file: install would take the core patch off and remove the module tech file')
    if st['kind'] in ('half', 'CRASH', 'error'):
        rc = 1
        print('  !!! TECH UNIT NOT WHOLE (%s) - %s' % (st['kind'], 'DO NOT START THE GAME; ' if st['kind'] == 'CRASH' else '') +
              'python tools/integrate.py install repairs it')
    unknown = CU.unknown_techs(os.path.join(ASSETS, 'Modules', MODULE))
    if unknown:
        rc = 1
        print('  !!! %d technologies named by installed pack files are defined by no installed tech file: %s%s'
              % (len(unknown), ', '.join('%s (%s)' % (k, unknown[k]) for k in sorted(unknown)[:4]), ' ...' if len(unknown) > 4 else ''))
    # 2026-11-17 (batch XB): the great-person texts in the game
    gpn, gpp = gp_problems(MOD)
    print('great-person names (installed): %d unique names; %s' % (gpn, 'each with its name text and its _PEDIA text'
                                                                 if not gpp else '%d texts MISSING' % len(gpp)))
    for p in gpp[:6]:
        print('  !!! ' + p)
    if gpp:
        rc = 1
    print('game fonts (resource glyph cells):')
    for l in CU.font_state(MOD, FONT_FINAL)['lines']:
        print('  ' + l)
    # round 8: every pack victory has a loaded threshold building; the pack's victory file is the only module one
    gm = os.path.join(ASSETS, 'Modules', MODULE)
    print('victories (installed):')
    for l in victory_lines(gm):
        print('  ' + l)
    vp = victory_problems(gm, modules_root=os.path.join(ASSETS, 'Modules'))
    for p in vp:
        print('  !!! ' + p)
    if vp:
        rc = 1
    fm = os.path.join(FINAL, 'Modules', MODULE)
    for p in victory_problems(fm) if os.path.isdir(fm) else []:
        rc = 1
        print('  !!! final/: ' + p)
    return rc


RESKIN_ROOT = 'art/units/horizons/animals/'


def reskin_check(have):
    """Round 8: WA's re-skins (art/Units/Horizons/Animals/<key>/: copies of the game's own unit models with other
    textures) are checked by the re-skin kit against their donors (art3d/scenes/_r8_gfx_animals_common.check_reskin:
    every gathered file equal to the kit's output, each model differing from its donor only as meant, nifkit.verify
    finding exactly what it finds in the donor, every external texture beside it unless the donor's own folder lacks it
    too, embedded textures allowed) - the landmark rules (every shape with a uv set, every named texture beside the
    model) would reject the game's own working donors. -> number of problems."""
    keys = sorted(set(h[len(RESKIN_ROOT):].split('/')[0] for h in have if h.startswith(RESKIN_ROOT) and h.endswith('.nif')))
    if not keys:
        return 0
    sys.path.insert(0, os.path.join(S, 'art3d', 'scenes'))
    sys.path.insert(0, os.path.join(S, 'art3d'))
    import logging
    logging.getLogger('pyffi').setLevel(logging.CRITICAL)
    import _r8_gfx_animals_common as RS
    bad = 0
    real = dict((h, None) for h in have)
    for k in keys:
        folder = os.path.join(FINAL, 'art', 'units', 'horizons', 'animals', k)
        for cand in ('Units', 'units'):
            for c2 in ('Horizons', 'horizons'):
                for c3 in ('Animals', 'animals'):
                    q = os.path.join(FINAL, 'art', cand, c2, c3, k)
                    if os.path.isdir(q):
                        folder = q
        man = os.path.join(S, 'art3d', 'out', 'hz_r8_wa_' + k, 'manifest.json')
        try:
            if not os.path.isfile(man):
                raise AssertionError('no re-skin manifest %s' % os.path.relpath(man, S))
            with open(man, encoding='utf-8') as fh:
                RS.check_reskin(json.load(fh), folder, os.path.dirname(man))
        except BaseException as e:
            bad += 1
            print('  RE-SKIN %s FAILS its check against the donor: %s' % (k, str(e).replace('\n', ' ')[:300]))
    print('re-skins checked against their donors: %d, failing %d' % (len(keys), bad))
    return bad


def artcheck():
    """After build_art.py pack: every art define referenced exists, and every generated art path has its file."""
    from lxml import etree
    problems = 0
    defs, refs_needed, paths = set(), [], []
    roots = [os.path.join(FINAL, 'Modules', MODULE), os.path.join(FINAL, 'Modules', 'FutureBuildings')]
    for root in roots:
        if not os.path.isdir(root):
            continue
        for f in sorted(os.listdir(root)):
            if not f.lower().endswith('.xml'):
                continue
            doc = etree.parse(os.path.join(root, f), etree.XMLParser(remove_comments=True)).getroot()
            for el in doc.iter():
                if not isinstance(el.tag, str):
                    continue
                tag = el.tag.rsplit('}', 1)[-1]
                v = (el.text or '').strip()
                if not v or len(el):
                    continue
                if tag == 'Type' and v.startswith('ART_DEF_'):
                    defs.add(v)
                elif tag in ('ArtDefineTag', 'MovieDefineTag', 'EarlyArtDefineTag', 'LateArtDefineTag', 'MiddleArtDefineTag') and '_HZ_' in v:
                    refs_needed.append((f, v))
                if tag in ('Button', 'Path', 'EventArt', 'NIF', 'SHADERNIF', 'ModelFile', 'VarietyButton') and '/horizons/' in v.lower().replace('\\', '/'):
                    paths.append((f, v))
    for f, v in refs_needed:
        if v not in defs:
            problems += 1
            print('  MISSING art define %s (referenced in %s)' % (v, f))
    have = set()
    for base, dirs, files in os.walk(os.path.join(FINAL, 'art')):
        for fn in files:
            have.add(os.path.relpath(os.path.join(base, fn), FINAL).replace(os.sep, '/').lower())
    for f, v in paths:
        if v.replace('\\', '/').lower() not in have:
            problems += 1
            print('  MISSING art file %s (referenced in %s)' % (v, f))
    used = set(v.replace('\\', '/').lower() for f, v in paths)
    used |= set(u[:-4] + '_d.dds' for u in list(used) if u.endswith('.dds'))     # round 8: religion buttons' _D twins
    # round 6: the textures a pack model names (NiSourceTexture file names, beside the model) are used, and must exist
    for f, v in paths:
        key = v.replace('\\', '/').lower()
        if key.endswith('.nif') and key in have:
            # a re-skin may name a texture its donor's game folder lacks too (reskin_check below decides)
            reskin = key.startswith(RESKIN_ROOT)
            folder = key.rsplit('/', 1)[0]
            raw = open(os.path.join(FINAL, *v.replace('\\', '/').split('/')), 'rb').read()
            for tex in sorted(set(m.decode('latin-1') for m in re.findall(rb'[\x21-\x7e][\x20-\x7e]{1,200}?\.(?:dds|tga|bmp)', raw, re.I))):
                tk = folder + '/' + tex.replace('\\', '/').split('/')[-1].lower()
                used.add(tk)
                if tk not in have and not reskin:
                    problems += 1
                    print('  MISSING texture %s named in model %s (referenced in %s)' % (tex, v, f))
    extra = sorted(h for h in have if h not in used)
    # round 6: a truncated or corrupt .nif crashes the game at start without any log line - re-read every gathered
    # model with the 3D kit's own verifier (art3d/nifkit.py verify: blocks, counts, index ranges, bounds, textures)
    problems += reskin_check(have)
    nifs = sorted(h for h in have if h.endswith('.nif') and not h.startswith(RESKIN_ROOT))
    if nifs:
        sys.path.insert(0, os.path.join(S, 'art3d'))
        try:
            import logging
            import nifkit
            logging.getLogger('pyffi').setLevel(logging.CRITICAL)     # the reason is printed below, one line per model
        except Exception as e:
            nifkit = None
            problems += 1
            print('  CANNOT VERIFY %d models: art3d/nifkit.py does not import (%s)' % (len(nifs), e))
        bad = 0
        for h in nifs if nifkit else []:
            p = os.path.join(FINAL, *h.split('/'))
            for real in os.listdir(os.path.dirname(p)):         # the catalogue keys are lower case
                if real.lower() == os.path.basename(p):
                    p = os.path.join(os.path.dirname(p), real)
            try:
                nifkit.verify(p)
            except BaseException as e:      # AssertionError with the problems, or any parse error of a damaged file
                bad += 1
                problems += 1
                print('  DAMAGED MODEL %s: %s' % (h, str(e).replace('\n', ' ')[:300]))
        if nifkit:
            print('models verified with nifkit: %d, damaged %d' % (len(nifs), bad))
    problems += model_check(have)
    print('art defines %d, references %d, art paths %d, files %d, unreferenced files %d, problems %d'
          % (len(defs), len(refs_needed), len(paths), len(have), len(extra), problems))
    if extra[:10]:
        print('  unreferenced (first 10): ' + ', '.join(extra[:10]))
    return problems


MODEL_TAGS = ('NIF', 'KFM', 'SHADERNIF', 'ModelFile')


def model_check(have):
    """Round 8: every model path (NIF / KFM / SHADERNIF / ModelFile) a round-8 batch's art define in final/ names must be
    delivered (gathered into final/Assets/art) or exist in the game: the mod's loose art or archives, or the base game's
    (tools/art_catalog.json, built by tools/build_artcat.py). A missing model can crash the game at start. Donor models
    - a define that keeps a model of the game until its own (reskin / model rows of WA, WI, WT ...) is delivered - are
    listed per batch in final/MODEL_SUBSTITUTIONS.txt. -> number of problems."""
    mdir = os.path.join(FINAL, 'Modules', MODULE)
    files = sorted(f for f in os.listdir(mdir) if '_civ4artdefines_' in f.lower() and _batch_file(f, R8_BATCHES + R9_BATCHES)) \
        if os.path.isdir(mdir) else []
    if not files:
        return 0
    cat_p = os.path.join(HERE, 'art_catalog.json')
    cat = json.load(open(cat_p, encoding='utf-8')) if os.path.isfile(cat_p) else {}
    problems, donors, delivered = 0, {}, 0
    for f in files:
        b = re.match(r'(?:zDepend_)?Horizons_([A-Z]{2})_', f).group(1)
        text = _strip(_read(os.path.join(mdir, f)))
        for m in re.finditer(r'<(\w+ArtInfo)>(.*?)</\1>', text, re.S):
            t = re.search(r'<Type>\s*([A-Z0-9_]+)\s*</Type>', m.group(2))
            for tag in MODEL_TAGS:
                for v in re.findall(r'<%s>\s*([^<]+?)\s*</%s>' % (tag, tag), m.group(2)):
                    low = v.replace('\\', '/').lower()
                    if not low.endswith(('.nif', '.kfm', '.kf')):
                        continue
                    if low in have:
                        delivered += 1
                    elif low in cat:
                        if '/horizons/' not in low:
                            donors.setdefault(b, []).append('%s\t%s\t%s\t%s' % (t.group(1) if t else '?', tag, v, cat[low]))
                    else:
                        problems += 1
                        print('  MISSING MODEL %s (<%s> of %s in %s): neither delivered nor in the game\'s files or '
                              'archives - a missing model can crash the game' % (v, tag, t.group(1) if t else '?', f))
    lines = ['# round-8 / round-9 art defines that keep a model of the game (donor) - written by tools/integrate.py artcheck',
             '# batch\ttype\ttag\tpath\twhere the game has it']
    for b in sorted(donors):
        lines += ['%s\t%s' % (b, l) for l in donors[b]]
    with open(os.path.join(FINAL_ROOT, 'MODEL_SUBSTITUTIONS.txt'), 'w', encoding='ascii', errors='replace', newline='\n') as fh:
        fh.write('\n'.join(lines) + '\n')
    print('round-8 / round-9 model paths: %d delivered by the batches, %d donor models of the game (%s; final/MODEL_SUBSTITUTIONS.txt), '
          '%d missing' % (delivered, sum(len(v) for v in donors.values()),
                          ', '.join('%s %d' % (b, len(v)) for b, v in sorted(donors.items())) or 'none', problems))
    return problems


def mlf_text_with_module(text):
    if '<Directory>%s</Directory>' % MODULE in text:
        return text, False
    anchor = re.search(r'([ \t]*)<Module>[^\n]*\n[ \t]*<Directory>FutureBuildings</Directory>\s*<bLoad>1</bLoad>\s*</Module>', text)
    assert anchor, 'FutureBuildings entry not found in MLF'
    ind = anchor.group(1)
    nl = '\r\n' if '\r\n' in text else '\n'
    block = (nl + ind + '<Module> <!-- Horizons: wonders of the ages, ice giants, Sol trade goods, events, units, guide -->' + nl +
             ind + '\t<Directory>%s</Directory>' % MODULE + nl + ind + '\t<bLoad>1</bLoad>' + nl + ind + '</Module>')
    return text[:anchor.end()] + block + text[anchor.end():], True


SCALING_FIXES = [
    # (building, comment) - empire-wide megastructure counts that must not grow with world size
    ('BUILDING_DYSON_SWARM_COORDINATOR', 'horizons: five cylinders at every world size'),
    ('BUILDING_SOLAR_DYSON_SPHERE', 'horizons: three cylinders at every world size'),
]


def coordinator_fix(apply=False):
    """The megastructure ladder's empire-wide requirements must not scale with world size.

    The Dyson Swarm Coordinator asks for 5 McKendree Cylinders and the Solar Dyson Sphere for 3. Neither entry carries
    <bForceNoPrereqScaling>1</bForceNoPrereqScaling> (the Ascension Gate the Coordinator was modelled on does), so on larger
    maps the DLL silently asks for up to 13 and 7 cylinders - one developed deep-space city each.
    """
    path = os.path.join(ASSETS, 'Modules', 'Pepper2000', 'P2K_CIV4BuildingInfos.xml')
    raw = open(path, 'rb').read()
    text = raw.decode('utf-8')
    nl = '\r\n' if '\r\n' in text else '\n'
    new = text
    done = []
    for btype, comment in SCALING_FIXES:
        m = re.search(r'<Type>%s</Type>' % btype, new)
        assert m, btype + ' not found'
        end = new.index('</BuildingInfo>', m.end())
        entry = new[m.start():end]
        if 'bForceNoPrereqScaling' in entry:
            print('%s: already fixed' % btype)
            continue
        pm = re.search(r'([ \t]*)<PrereqAmountBuildings>', entry)
        assert pm, 'no PrereqAmountBuildings in ' + btype
        ins = '%s<bForceNoPrereqScaling>1</bForceNoPrereqScaling><!-- %s -->%s' % (pm.group(1), comment, nl)
        pos = m.start() + pm.start()
        before = new
        new = new[:pos] + ins + new[pos:]
        assert new.count('<bForceNoPrereqScaling>') == before.count('<bForceNoPrereqScaling>') + 1
        assert len(new) == len(before) + len(ins)
        done.append((btype, comment))
    if not done:
        return False
    if apply:
        if not os.path.exists(path + BAK):
            shutil.copy2(path, path + BAK)
        open(path, 'wb').write(new.encode('utf-8'))
        print('prerequisite scaling disabled for %s (backup %s)' % (', '.join(b for b, c in done), os.path.basename(path + BAK)))
    else:
        for btype, comment in done:
            i = new.index(comment)
            print(new[i - 300:i + 260])
            print('-' * 60)
    return True


MAP_SRC = os.path.join(FINAL_ROOT, 'PrivateMaps', 'C2C_Sol.py')
MAP_DST = os.path.join(MOD, 'PrivateMaps', 'C2C_Sol.py')


def map_status():
    if not os.path.exists(MAP_SRC):
        return 'none'
    if not os.path.exists(MAP_DST):
        return 'new'
    return 'same' if filecmp.cmp(MAP_SRC, MAP_DST, shallow=False) else 'CHANGE'


def install_map():
    st = map_status()
    if st == 'none':
        print('map script: nothing staged in final/PrivateMaps (left as it is)')
        return
    if st == 'same':
        print('map script: already installed')
        return
    if st == 'CHANGE' and not os.path.exists(MAP_DST + BAK):
        shutil.copy2(MAP_DST, MAP_DST + BAK)
    shutil.copy2(MAP_SRC, MAP_DST)
    print('map script: C2C_Sol.py installed (%s%s)' % (st, ', backup ' + os.path.basename(MAP_DST + BAK) if st == 'CHANGE' else ''))


# ---- round 13 (tools, 2026-12-05): the map script of batch DM. Install of a final that carries DM puts mapfix/v4 live
# (install_map); the map script that was live before is kept FIRST (R13_MAP: a copy + its sha1, taken once) and
# "remove DM" puts exactly that file back (= mapfix/v3 on today's game), verified byte for byte. uninstall restores the
# pre-pack original from *.pre-horizons.bak as before and drops the record.
R13_MAP = os.path.join(MOD, 'backups_r13_map') if os.environ.get('HZ_MOD_ROOT') else os.path.join(S, 'backups', 'r13_map')


def r13_map_state():
    p = os.path.join(R13_MAP, 'r13_map.json')
    if os.path.isfile(p):
        with open(p, encoding='utf-8') as f:
            return json.load(f)
    return {}


def r13_map_keep():
    """Keep the live map script before DM's replaces it (once; an existing record is never overwritten). -> line"""
    st = r13_map_state()
    if st:
        return 'map script before round 13: kept already (%s, sha1 %s)' % (st.get('name'), st.get('sha1', '')[:12])
    if not os.path.isfile(MAP_DST):
        return 'map script before round 13: none in the game (remove DM will delete C2C_Sol.py)'
    os.makedirs(R13_MAP, exist_ok=True)
    kept = os.path.join(R13_MAP, 'C2C_Sol.py')
    shutil.copy2(MAP_DST, kept)
    h = R13M.sha1(MAP_DST)
    if R13M.sha1(kept) != h:
        raise SystemExit('install STOPPED: the map script could not be kept (%s). Nothing of round 13 was installed.' % kept)
    rec = {'sha1': h, 'size': os.path.getsize(MAP_DST), 'name': R13M.map_name(MAP_DST), 'kept': kept}
    with open(os.path.join(R13_MAP, 'r13_map.json') + TMP, 'w', encoding='utf-8') as f:
        json.dump(rec, f, indent=1)
    os.replace(os.path.join(R13_MAP, 'r13_map.json') + TMP, os.path.join(R13_MAP, 'r13_map.json'))
    return 'map script before round 13 kept: %s (sha1 %s) -> %s' % (rec['name'], h[:12], R13_MAP)


def r13_map_back():
    """remove DM: the map script from before round 13 back, byte for byte. -> (ok, [lines])"""
    st = r13_map_state()
    if not st:
        if R13M.map_name(MAP_DST) == 'mapfix/' + R13M.MAP_VERSION:
            src_ = R13M.map_source(R13M.BASE_MAP)
            shutil.copy2(src_, MAP_DST)
            return R13M.sha1(MAP_DST) == R13M.sha1(src_), ['map script: no record of the map before round 13 - mapfix/%s '
                                                          'put back (%s)' % (R13M.BASE_MAP, R13M.map_name(MAP_DST))]
        return True, ['map script: no record and not mapfix/%s - left as it is (%s)' % (R13M.MAP_VERSION, R13M.map_name(MAP_DST))]
    kept = os.path.join(R13_MAP, 'C2C_Sol.py')
    if R13M.sha1(kept) != st['sha1']:
        return False, ['map script: the kept copy %s is missing or damaged - NOT put back' % kept]
    if R13M.sha1(MAP_DST) != st['sha1']:
        tmp = MAP_DST + TMP
        shutil.copy2(kept, tmp)
        os.replace(tmp, MAP_DST)
    ok = R13M.sha1(MAP_DST) == st['sha1']
    lines = ['map script: %s back (%s, sha1 %s)%s' % (os.path.relpath(MAP_DST, MOD), R13M.map_name(MAP_DST), st['sha1'][:12],
                                                      ' VERIFIED byte-identical to before round 13' if ok else ' - NOT AS BEFORE')]
    if ok:
        shutil.rmtree(R13_MAP, ignore_errors=True)
    return ok, lines


def owned(rel):
    """True for paths inside the folders that belong to the pack alone, and for the pack's own single files."""
    r = rel.replace(os.sep, '/')
    if r in PACK_FILES:
        return True
    parts = r.lower().split('/')
    return MODULE.lower() in parts[:-1]


# The folders that belong to the pack alone (the ones uninstall deletes): install makes each of them hold exactly the
# files of final/Assets - a file that a new assembly no longer carries (e.g. a texture a reworked model dropped, a
# renamed module file the game would still load) is removed. Checked 2026-11-13: the live folders held exactly final's
# files (0 extra), so pruning removes only what an assembly dropped.
PRUNE_DIRS = (('Modules', MODULE), ('XML', 'GameText', 'Modules', MODULE), ('art', 'Interface', 'Buttons', MODULE),
              ('art', 'Movies', MODULE), ('art', 'Event_Images', MODULE), ('art', 'LeaderHeads', MODULE),
              ('art', 'Interface', 'TeamColor', MODULE), ('art', 'Terrain', MODULE),
              ('art', 'Units', MODULE),          # round 8: batch WA's animal re-skins (art/Units/Horizons/Animals/...)
              ('art', 'Interface', 'Screens', MODULE))   # round 15: LO's screen plate (Art/Interface/Screens/Horizons)


def stale_files():
    """Files in the pack's own folders in the game that final/Assets does not have (relative to Assets)."""
    out = []
    fin = set(os.path.normcase(rel) for rel in _tree(FINAL))
    for parts in PRUNE_DIRS:
        for rel in _tree(os.path.join(ASSETS, *parts)):
            rel = os.path.join(*(parts + (rel,)))
            if os.path.normcase(rel) not in fin:
                out.append(rel)
    return sorted(out)


def prune(keep_dir):
    """Delete stale files (a copy of each goes to keep_dir first) and the folders they leave empty."""
    n = 0
    for rel in stale_files():
        p = os.path.join(ASSETS, rel)
        k = os.path.join(keep_dir, rel)
        os.makedirs(os.path.dirname(k), exist_ok=True)
        shutil.copy2(p, k)
        os.remove(p)
        n += 1
        print('  pruned %s (no longer in final; copy kept)' % rel)
        d = os.path.dirname(p)
        while os.path.normcase(d) != os.path.normcase(ASSETS) and os.path.isdir(d) and not os.listdir(d):
            os.rmdir(d)
            d = os.path.dirname(d)
    return n


def preflight_patches():
    """Every core patch must be applicable (or applied) before install touches anything. Returns the tech unit's
    (source, preflight result), or (None, None) when final/ carries no module tech file."""
    for b, s in legacy_scripts():
        rc, out = run_legacy(s, 'check')
        if rc != 0 or [l for l in out.splitlines() if 'ANCHOR FOUND' in l and ' required ' in l]:
            print(out)
            raise SystemExit('install REFUSED: %s check failed (nothing was changed)' % os.path.basename(s))
    for b, s in core_scripts(final_only=True):
        rc, out = run_patch(s, ['check'], quiet=True)
        if rc != 0:
            print(out)
            raise SystemExit('install REFUSED: %s check failed (nothing was changed)' % os.path.basename(s))
    rc, out = run_patch(CORE_PATCH, ['check'] + table_batches(), quiet=True) if table_batches() else (0, '')
    if rc != 0:
        print(out)
        raise SystemExit('install REFUSED: core_patch.py check failed (nothing was changed)')
    # round 7: every new technology the pack names must come with it, and the tech unit must pass on a scratch copy
    unknown = CU.unknown_techs(os.path.join(FINAL, 'Modules', MODULE))
    if unknown:
        raise SystemExit('install REFUSED: %d technologies named in final/ are defined by no tech file of final/ (%s%s) - '
                         'run assemble.py. Nothing was changed.' % (len(unknown), ', '.join(sorted(unknown)[:5]),
                                                                    ' ...' if len(unknown) > 5 else ''))
    # round 8: no victory without its conditions, no second module victory file
    vp = victory_problems(os.path.join(FINAL, 'Modules', MODULE))
    if vp:
        raise SystemExit('install REFUSED: %s. Nothing was changed.' % '; '.join(vp))
    if any(in_final(b) for b in R8_BATCHES) and CU.archive_problems():
        raise SystemExit('install REFUSED: the archived round-7 tech unit (tools/tech_units/r7) is missing or damaged (%s) '
                         '- without it a removal of round 8 could not put round 7 back. Nothing was changed.'
                         % '; '.join(CU.archive_problems()))
    src = unit_src()
    if not src:
        return None, None
    pre = CU.tech_preflight(MOD, src)
    for l in pre['lines']:
        print(l)
    if not pre['ok']:
        raise SystemExit('install REFUSED: the tech unit (module tech file + core patch) failed its preflight on a scratch '
                         'copy. Nothing was changed.')
    return src, pre


# Round 8: files of EARLIER rounds that a round-8 install replaces (the guide pages of rounds 1-7 regenerated with the
# re-homed buildings' new technologies, re-homed lines, the generated art-define files ...) are archived first as they
# were, so that `remove <every round-8 batch>` can put each back byte for byte - also text that no mark can describe.
R7_STATE = os.path.join(MOD, 'backups_r7_state') if os.environ.get('HZ_MOD_ROOT') else os.path.join(S, 'backups', 'r7_state')
R7_STATE_JSON = os.path.join(R7_STATE, 'state.json')


def r7_state():
    if os.path.isfile(R7_STATE_JSON):
        with open(R7_STATE_JSON, encoding='utf-8') as f:
            return json.load(f)
    return {}


def archive_r7_state(pl):
    """Before a round-8 install copies its files: every file it will REPLACE that belongs to the pack but to no round-8
    batch (and was not archived before) is copied, as it is now, to R7_STATE. -> number archived."""
    st = r7_state()
    n = 0
    # 2026-11-15 (second follow-up update): only a file the ROUND-7 game had is archived - a round-8 file without a
    # batch code in its name (a delivered model / texture, art/Units/Horizons/..., art/Terrain/Horizons/hz_impr_...)
    # that an update replaces was archived as "round 7's", and remove then put it back (sandbox proof, 23:18)
    had = None
    fp7 = os.path.join(HERE, 'fingerprint_after_install_r7.json')
    if os.path.isfile(fp7):
        with open(fp7, encoding='utf-8') as f:
            had = set(k.lower() for k in json.load(f))
    r8art = set()
    for b in R8_BATCHES:
        art = os.path.join(S, 'staging', b, 'Assets', 'art')
        for base, dirs, files in art_walk(b, art):
            for f in files:
                r8art.add('art/' + os.path.relpath(os.path.join(base, f), art).replace(os.sep, '/').lower())
    for rel, src, dst, s in pl:
        r = rel.replace(os.sep, '/')
        if s != 'CHANGE' or r in st or not owned(rel) or CU.is_tech_file(os.path.basename(rel)):
            continue
        if r.lower() in r8art or (had is not None and ('assets/' + r.lower()) not in had):
            continue
        if _batch_file(os.path.basename(rel), R8_BATCHES) or PACK_FILES.get(r[len('Python/'):] if r.startswith('Python/') else '') in R8_BATCHES:
            continue
        keep = os.path.join(R7_STATE, *r.split('/'))
        os.makedirs(os.path.dirname(keep), exist_ok=True)
        shutil.copy2(dst, keep)
        if digest(keep) != digest(dst):
            raise SystemExit('install STOPPED: could not archive %s (nothing of round 8 was copied yet)' % rel)
        st[r] = digest(dst)[1]
        n += 1
    if n:
        os.makedirs(R7_STATE, exist_ok=True)
        with open(R7_STATE_JSON + TMP, 'w', encoding='utf-8') as f:
            json.dump(st, f, indent=1)
        os.replace(R7_STATE_JSON + TMP, R7_STATE_JSON)
    return n


def restore_r7_state():
    """`remove` of the last round-8 batch: every archived file of an earlier round back, byte for byte; the archive is
    then deleted. -> lines."""
    st = r7_state()
    lines = []
    for r, h in sorted(st.items()):
        keep = os.path.join(R7_STATE, *r.split('/'))
        dst = os.path.join(ASSETS, *r.split('/'))
        if not os.path.isfile(keep) or digest(keep)[1] != h:
            lines.append('!!! archived %s is missing or damaged - left as it is' % r)
            continue
        if not os.path.isfile(dst) or digest(dst)[1] != h:
            safe_copy(keep, dst)
            lines.append('%s: back as round 7 had it' % r)
    if st and not [l for l in lines if l.startswith('!!!')]:
        shutil.rmtree(R7_STATE, ignore_errors=True)
    return lines


# Round 9: the same for the files of the ROUND-8 game that a round-9 install replaces (the shared generated art-define
# files, the two fonts with BR's glyph cells, a Python file BA patches ...). Keyed on what the round-8 game really had
# (the newest round-8 fingerprint of the real game; lesson of 2026-11-15 23:18): only such a file is archived, never a
# round-9 file. `remove` of the last round-9 batch puts every archived file back byte for byte and deletes the archive.
# Only when round 8 is INSTALLED: a round-9 install onto an earlier state archives nothing here (round 8's own archive
# rules apply then).
R8_STATE = os.path.join(MOD, 'backups_r8_state') if os.environ.get('HZ_MOD_ROOT') else os.path.join(S, 'backups', 'r8_state')
R8_STATE_JSON = os.path.join(R8_STATE, 'state.json')
R8_FP_FILES = ('fingerprint_after_update2_r8.json', 'fingerprint_after_update_r8.json', 'fingerprint_after_install_r8.json')


def r8_state():
    if os.path.isfile(R8_STATE_JSON):
        with open(R8_STATE_JSON, encoding='utf-8') as f:
            return json.load(f)
    return {}


def r8_game_had():
    """Lower-case 'assets/...' paths of the round-8 game (newest round-8 fingerprint), or None."""
    for fn in R8_FP_FILES:
        fp = os.path.join(HERE, fn)
        if os.path.isfile(fp):
            with open(fp, encoding='utf-8') as f:
                return set(k.lower() for k in json.load(f))
    return None


def is_font(rel):
    r = rel.replace(os.sep, '/').lower()
    return r in ('res/fonts/%s' % fn.lower() for fn in CU.FONT_FILES)


def archive_r8_state(pl):
    """Before a round-9 install onto the round-8 game copies its files: every file it will REPLACE that the round-8 game
    had (pack folders, pack files, the fonts) and that is no round-9 file is copied as it is now to R8_STATE. ->
    number archived."""
    st = r8_state()
    had = r8_game_had()
    if had is None:
        raise SystemExit('install STOPPED: no round-8 fingerprint (%s) - the round-8 state cannot be archived. Nothing '
                         'was copied.' % ' / '.join(R8_FP_FILES))
    d9 = delivered_art(R9_BATCHES)
    n = 0
    for rel, src, dst, s in pl:
        r = rel.replace(os.sep, '/')
        if s != 'CHANGE' or r in st or CU.is_tech_file(os.path.basename(rel)) or not (owned(rel) or is_font(rel)):
            continue
        if ('assets/' + r.lower()) not in had or r.lower() in d9:
            continue
        if _batch_file(os.path.basename(rel), R9_BATCHES) or \
                PACK_FILES.get(r[len('Python/'):] if r.startswith('Python/') else '') in R9_BATCHES:
            continue
        keep = os.path.join(R8_STATE, *r.split('/'))
        os.makedirs(os.path.dirname(keep), exist_ok=True)
        shutil.copy2(dst, keep)
        if digest(keep) != digest(dst):
            raise SystemExit('install STOPPED: could not archive %s (nothing of round 9 was copied yet)' % rel)
        st[r] = digest(dst)[1]
        n += 1
    if n:
        os.makedirs(R8_STATE, exist_ok=True)
        with open(R8_STATE_JSON + TMP, 'w', encoding='utf-8') as f:
            json.dump(st, f, indent=1)
        os.replace(R8_STATE_JSON + TMP, R8_STATE_JSON)
    return n


def restore_r8_state():
    """`remove` of the last round-9 batch: every archived round-8 file back, byte for byte; the archive is then
    deleted. -> lines."""
    st = r8_state()
    lines = []
    for r, h in sorted(st.items()):
        keep = os.path.join(R8_STATE, *r.split('/'))
        dst = os.path.join(ASSETS, *r.split('/'))
        if not os.path.isfile(keep) or digest(keep)[1] != h:
            lines.append('!!! archived %s is missing or damaged - left as it is' % r)
            continue
        if not os.path.isfile(dst) or digest(dst)[1] != h:
            safe_copy(keep, dst)
            lines.append('%s: back as round 8 had it' % r)
        else:
            lines.append('%s: already as round 8 had it' % r)
    if st and not [l for l in lines if l.startswith('!!!')]:
        shutil.rmtree(R8_STATE, ignore_errors=True)
    return lines


# Round 10: the same for the files of the ROUND-9 game that a round-10 install replaces (final/'s HzAtlas.py carries
# strata_py_patch.py's line, ...). Keyed on the round-9 fingerprint of the real game (tools/fingerprint_after_install_r9.json).
R9_STATE = os.path.join(MOD, 'backups_r9_state') if os.environ.get('HZ_MOD_ROOT') else os.path.join(S, 'backups', 'r9_state')
R9_STATE_JSON = os.path.join(R9_STATE, 'state.json')
R9_FP_FILE = 'fingerprint_after_install_r9.json'


def r9_state():
    if os.path.isfile(R9_STATE_JSON):
        with open(R9_STATE_JSON, encoding='utf-8') as f:
            return json.load(f)
    return {}


def r9_game_had():
    """Lower-case 'assets/...' paths of the round-9 game, or None."""
    fp = os.path.join(HERE, R9_FP_FILE)
    if os.path.isfile(fp):
        with open(fp, encoding='utf-8') as f:
            return set(k.lower() for k in json.load(f))
    return None


def archive_r9_state(pl):
    """Before a round-10 install onto the round-9 game copies its files: every file it will REPLACE that the round-9
    game had (pack folders, pack files, the fonts) and that is no round-10 file is copied as it is now to R9_STATE. ->
    number archived."""
    st = r9_state()
    had = r9_game_had()
    if had is None:
        raise SystemExit('install STOPPED: no round-9 fingerprint (tools/%s) - the round-9 state cannot be archived. '
                         'Nothing was copied.' % R9_FP_FILE)
    d10 = delivered_art(R10_BATCHES)
    n = 0
    for rel, src, dst, s in pl:
        r = rel.replace(os.sep, '/')
        if s != 'CHANGE' or r in st or CU.is_tech_file(os.path.basename(rel)) or not (owned(rel) or is_font(rel)):
            continue
        if ('assets/' + r.lower()) not in had or r.lower() in d10:
            continue
        if _batch_file(os.path.basename(rel), R10_BATCHES):
            continue
        keep = os.path.join(R9_STATE, *r.split('/'))
        os.makedirs(os.path.dirname(keep), exist_ok=True)
        shutil.copy2(dst, keep)
        if digest(keep) != digest(dst):
            raise SystemExit('install STOPPED: could not archive %s (nothing of round 10 was copied yet)' % rel)
        st[r] = digest(dst)[1]
        n += 1
    if n:
        os.makedirs(R9_STATE, exist_ok=True)
        with open(R9_STATE_JSON + TMP, 'w', encoding='utf-8') as f:
            json.dump(st, f, indent=1)
        os.replace(R9_STATE_JSON + TMP, R9_STATE_JSON)
    return n


def restore_r9_state():
    """`remove` of the last round-10 batch: every archived round-9 file back, byte for byte; the archive is then
    deleted. -> lines."""
    st = r9_state()
    lines = []
    for r, h in sorted(st.items()):
        keep = os.path.join(R9_STATE, *r.split('/'))
        dst = os.path.join(ASSETS, *r.split('/'))
        if not os.path.isfile(keep) or digest(keep)[1] != h:
            lines.append('!!! archived %s is missing or damaged - left as it is' % r)
            continue
        if not os.path.isfile(dst) or digest(dst)[1] != h:
            safe_copy(keep, dst)
            lines.append('%s: back as round 9 had it' % r)
        else:
            shutil.copystat(keep, dst)
            lines.append('%s: already as round 9 had it' % r)
    if st and not [l for l in lines if l.startswith('!!!')]:
        shutil.rmtree(R9_STATE, ignore_errors=True)
    return lines


# Round 11 (tools-B, 2026-11-28): the same for the files of the ROUND-10 game that a round-11 install replaces (the
# language-ladder civics of TI / VB, guide pages of earlier rounds, re-homed lines, the shared generated art-define
# files, the fonts ...). Keyed on a FRESH fingerprint taken right before the install (XR, the wonder rebalance, the
# capstone buff, the governor and the language ladder changed files after round 10's own fingerprint):
#     python tools/fingerprint.py take tools/fingerprint_before_install_r11.json --art
# The tech files are not archived here: the round-8 tech unit is archived in tools/tech_units/r8 (swap_unit).
R10_STATE = os.path.join(MOD, 'backups_r10_state') if os.environ.get('HZ_MOD_ROOT') else os.path.join(S, 'backups', 'r10_state')
R10_STATE_JSON = os.path.join(R10_STATE, 'state.json')
R10_FP_FILE = 'fingerprint_before_install_r11.json'


def r10_state():
    if os.path.isfile(R10_STATE_JSON):
        with open(R10_STATE_JSON, encoding='utf-8') as f:
            return json.load(f)
    return {}


def r10_game_had():
    """Lower-case 'assets/...' paths of the round-10 game right before the round-11 install, or None. HZ_R10_FP=<file>
    names another fingerprint (proofs on a sandbox)."""
    fp = os.environ.get('HZ_R10_FP') or os.path.join(HERE, R10_FP_FILE)
    if os.path.isfile(fp):
        with open(fp, encoding='utf-8') as f:
            return set(k.lower() for k in json.load(f))
    return None


def archive_r10_state(pl):
    """Before a round-11 install onto the round-10 game copies its files: every file it will REPLACE that the round-10
    game had (pack folders, pack files, the fonts) and that is no round-11 file is copied as it is now to R10_STATE.
    -> number archived."""
    st = r10_state()
    had = r10_game_had()
    if had is None:
        raise SystemExit('install STOPPED: no fingerprint of the round-10 game (tools/%s; take it right before the '
                         'install: python tools/fingerprint.py take tools/%s --art) - the round-10 state cannot be '
                         'archived. Nothing was copied.' % (R10_FP_FILE, R10_FP_FILE))
    d11 = delivered_art(R11_BATCHES)
    n = 0
    for rel, src, dst, s in pl:
        r = rel.replace(os.sep, '/')
        if s != 'CHANGE' or r in st or CU.is_tech_file(os.path.basename(rel)) or not (owned(rel) or is_font(rel)):
            continue
        if ('assets/' + r.lower()) not in had or r.lower() in d11:
            continue
        if _batch_file(os.path.basename(rel), R11_BATCHES) or \
                PACK_FILES.get(r[len('Python/'):] if r.startswith('Python/') else '') in R11_BATCHES:
            continue
        keep = os.path.join(R10_STATE, *r.split('/'))
        os.makedirs(os.path.dirname(keep), exist_ok=True)
        shutil.copy2(dst, keep)
        if digest(keep) != digest(dst):
            raise SystemExit('install STOPPED: could not archive %s (nothing of round 11 was copied yet)' % rel)
        st[r] = digest(dst)[1]
        n += 1
    if n:
        os.makedirs(R10_STATE, exist_ok=True)
        with open(R10_STATE_JSON + TMP, 'w', encoding='utf-8') as f:
            json.dump(st, f, indent=1)
        os.replace(R10_STATE_JSON + TMP, R10_STATE_JSON)
    return n


def restore_r10_state():
    """`remove` of the last round-11 batch: every archived round-10 file back, byte for byte; the archive is then
    deleted. -> lines."""
    st = r10_state()
    lines = []
    for r, h in sorted(st.items()):
        keep = os.path.join(R10_STATE, *r.split('/'))
        dst = os.path.join(ASSETS, *r.split('/'))
        if not os.path.isfile(keep) or digest(keep)[1] != h:
            lines.append('!!! archived %s is missing or damaged - left as it is' % r)
            continue
        if not os.path.isfile(dst) or digest(dst)[1] != h:
            safe_copy(keep, dst)
            lines.append('%s: back as round 10 had it' % r)
        else:
            shutil.copystat(keep, dst)
            lines.append('%s: already as round 10 had it' % r)
    if st and not [l for l in lines if l.startswith('!!!')]:
        shutil.rmtree(R10_STATE, ignore_errors=True)
    return lines


def r11_installed():
    return sorted(installed_batches() & set(R11_BATCHES), key=R11_BATCHES.index)


# Round 12 (r12-tools, 2026-12-01): the same for the files of the ROUND-11 game that a round-12 install replaces (the
# shared generated building art define - Act II's models -, re-homed lines of round-11 batches, guide pages ...),
# keyed on a fingerprint taken right before the FIRST round-12 install:
#     python tools/fingerprint.py take tools/fingerprint_before_install_r12.json --art
# The acts install one by one: each install archives the files it replaces that are not archived yet (a file replaced
# by an earlier act is archived as the round-11 game had it); the LAST round-12 batch out puts them all back. The tech
# files are not archived here: the round-11 unit is archived in tools/tech_units/r11 (tools/archive_r11_unit_r12.py).
R11_STATE = os.path.join(MOD, 'backups_r11_state') if os.environ.get('HZ_MOD_ROOT') else os.path.join(S, 'backups', 'r11_state')
R11_STATE_JSON = os.path.join(R11_STATE, 'state.json')
R11_FP_FILE = 'fingerprint_before_install_r12.json'
R12_ENGINE = os.path.join(MOD, 'backups_r12_engine.json') if os.environ.get('HZ_MOD_ROOT') else \
    os.path.join(S, 'backups', 'r12_engine.json')


def r11_state():
    if os.path.isfile(R11_STATE_JSON):
        with open(R11_STATE_JSON, encoding='utf-8') as f:
            return json.load(f)
    return {}


def r11_game_had():
    """Lower-case 'assets/...' paths of the round-11 game right before the first round-12 install, or None. HZ_R11_FP=
    <file> names another fingerprint (proofs on a sandbox)."""
    fp = os.environ.get('HZ_R11_FP') or os.path.join(HERE, R11_FP_FILE)
    if os.path.isfile(fp):
        with open(fp, encoding='utf-8') as f:
            return set(k.lower() for k in json.load(f))
    return None


def archive_r11_state(pl):
    """Before a round-12 install replaces files of the round-11 game: every file it will REPLACE that the round-11 game
    had (pack folders, pack files, the fonts) and that is no round-12 file is copied as it is now to R11_STATE (once).
    -> number archived."""
    st = r11_state()
    had = r11_game_had()
    if had is None:
        raise SystemExit('install STOPPED: no fingerprint of the round-11 game (tools/%s; take it right before the first '
                         'round-12 install: python tools/fingerprint.py take tools/%s --art) - the round-11 state cannot '
                         'be archived. Nothing was copied.' % (R11_FP_FILE, R11_FP_FILE))
    d12 = delivered_art(R12_BATCHES)
    n = 0
    for rel, src, dst, s in pl:
        r = rel.replace(os.sep, '/')
        if s != 'CHANGE' or r in st or CU.is_tech_file(os.path.basename(rel)) or not (owned(rel) or is_font(rel)):
            continue
        if ('assets/' + r.lower()) not in had or r.lower() in d12:
            continue
        if _batch_file(os.path.basename(rel), R12_BATCHES) or \
                PACK_FILES.get(r[len('Python/'):] if r.startswith('Python/') else '') in R12_BATCHES:
            continue
        keep = os.path.join(R11_STATE, *r.split('/'))
        os.makedirs(os.path.dirname(keep), exist_ok=True)
        shutil.copy2(dst, keep)
        if digest(keep) != digest(dst):
            raise SystemExit('install STOPPED: could not archive %s (nothing of round 12 was copied yet)' % rel)
        st[r] = digest(dst)[1]
        n += 1
    if n:
        os.makedirs(R11_STATE, exist_ok=True)
        with open(R11_STATE_JSON + TMP, 'w', encoding='utf-8') as f:
            json.dump(st, f, indent=1)
        os.replace(R11_STATE_JSON + TMP, R11_STATE_JSON)
    return n


def restore_r11_files_of_act1():
    """`remove` of the last Act I batch while Act II or III stays (r12-tools, Stage E dry run 2026-12-02): Act I's install
    replaced files of ROUND-11 batches - the re-homed WN / PH entries (taken back by the re-home unmark as well) and the
    guide page KZ, generated with the round-12 technology's link - and nothing of Acts II / III is in a round-11 batch's
    file (Act II: the shared building art define, its entries handled by remove; Act III: QG, its own files). Every
    archived round-11 batch file whose installed bytes differ from the archive comes back; the archive stays (the last
    round-12 removal still needs it). -> lines."""
    st = r11_state()
    lines = []
    for r, h in sorted(st.items()):
        m = re.match(r'(?:zDepend_)?Horizons_([A-Z]{2})_', os.path.basename(r), re.I)
        if not m or m.group(1).upper() not in R11_BATCHES:
            continue
        keep = os.path.join(R11_STATE, *r.split('/'))
        dst = os.path.join(ASSETS, *r.split('/'))
        if not os.path.isfile(keep) or digest(keep)[1] != h:
            lines.append('!!! archived %s is missing or damaged - left as it is' % r)
        elif not os.path.isfile(dst) or digest(dst)[1] != h:
            safe_copy(keep, dst)
            lines.append('%s: back as round 11 had it' % r)
    return lines


def restore_r11_state():
    """`remove` of the last round-12 batch: every archived round-11 file back, byte for byte; the archive is then
    deleted. -> lines."""
    st = r11_state()
    lines = []
    for r, h in sorted(st.items()):
        keep = os.path.join(R11_STATE, *r.split('/'))
        dst = os.path.join(ASSETS, *r.split('/'))
        if not os.path.isfile(keep) or digest(keep)[1] != h:
            lines.append('!!! archived %s is missing or damaged - left as it is' % r)
            continue
        if not os.path.isfile(dst) or digest(dst)[1] != h:
            safe_copy(keep, dst)
            lines.append('%s: back as round 11 had it' % r)
        else:
            shutil.copystat(keep, dst)
            lines.append('%s: already as round 11 had it' % r)
    if st and not [l for l in lines if l.startswith('!!!')]:
        shutil.rmtree(R11_STATE, ignore_errors=True)
    return lines


# ---- round 12: the engine of Act I (rebuilt15). Round 10's record (backups/r10_engine.json) keeps its 'before' (the
# DLL before round 10); round 12's record keeps the DLL in use before Act I came, which the last Act I batch out puts
# back (and writes back into round 10's record as the DLL round 10 uses).
def r12_engine_state():
    if os.path.isfile(R12_ENGINE):
        with open(R12_ENGINE, encoding='utf-8') as f:
            return json.load(f)
    return {}


def engine_names(prefix):
    """round 13 (r13-tools, 2026-12-05): a DLL prefix for messages - hz_r12.ENGINE_PREFIX is ('rebuilt15', 'rebuilt16')
    since the rivals engine rebuilt16 (rebuilt15b + three AI items, same interface, no save-format change) came."""
    return prefix if isinstance(prefix, str) else ' / '.join(prefix)


def r12_engine_preflight():
    """install with Act I in final/: the rebuilt15 DLL it needs (--dll, else the round-12 record). -> (variant, lines)."""
    want = SU.wanted_dll() or r12_engine_state().get('dll')
    if not want or not want.startswith(R12M.ENGINE_PREFIX):
        raise SystemExit('install REFUSED: round 12 Act I needs a %s DLL (install --dll <name>, e.g. rebuilt15-rc1; '
                         'content/r12/engine/ENGINE_BUILD_R15.md; round 13: a rebuilt16 variant, content/r13/engine/ENGINE_BUILD_R16.md), '
                         'not %s. Nothing was changed.' % (engine_names(R12M.ENGINE_PREFIX), want))
    st = SU.variant_state(MOD, want)
    if st == 'missing':
        raise SystemExit('install REFUSED: the DLL variant %s is neither in %s nor in %s. Nothing was changed.'
                         % (want, os.path.join(SU.variants_home(MOD), 'dll'), ' / '.join(SU.DLL_SOURCES)))
    cur, h = SU.dll_in_use(MOD)
    return want, ['engine unit (round 12 Act I): %s in use now (sha1 %s); Act I will use %s (%s)' % (
        cur, (h or '?')[:12], want, st)]


def r12_engine_on(want):
    """Act I install, before its files: write down the DLL in use (once), then round 10's machinery switches."""
    est = r12_engine_state()
    if not est:
        cur, h = SU.dll_in_use(MOD)
        if cur.startswith(R12M.ENGINE_PREFIX):
            raise SystemExit('install STOPPED: a %s DLL (%s) is in use but no round-12 install recorded it (a test switch?) '
                             '- put the DLL round 11 uses back first (python tools/integrate.py engine use rebuilt14). '
                             'Nothing was changed.' % (engine_names(R12M.ENGINE_PREFIX), cur))
        est = {'before': cur, 'before_sha1': h, 'dll': want, 'since': __import__('time').strftime('%Y-%m-%d %H:%M:%S')}
    est['dll'] = want
    os.makedirs(os.path.dirname(R12_ENGINE), exist_ok=True)
    with open(R12_ENGINE + TMP, 'w', encoding='utf-8') as f:
        json.dump(est, f, indent=1)
    os.replace(R12_ENGINE + TMP, R12_ENGINE)
    r10_engine_on(want)


def r12_engine_off():
    """The last Act I batch is gone: the DLL in use before Act I comes back (round 10's record follows)."""
    est = r12_engine_state()
    if not est:
        return ['engine unit: no round-12 engine record - the DLL is left as it is']
    ok, lines = SU.dll_use(MOD, est['before'])
    lines = ['  ' + l for l in lines]
    if not ok:
        return lines + ['!!! engine unit: %s could not be put back - run "python tools/integrate.py engine use %s"'
                        % (est['before'], est['before'])]
    e10 = SU.engine_state(MOD)
    if e10:
        e10['dll'] = est['before']
        SU.save_engine_state(MOD, e10)
    os.remove(R12_ENGINE)
    cur, h = SU.dll_in_use(MOD)
    return lines + ['engine unit: %s in use again (as before round 12 Act I%s)' % (
        cur, '' if not est.get('before_sha1') or est['before_sha1'] == h else ' - BUT its sha1 differs from the record')]


def r12_problems():
    """[problem] of round 12 in the game (check): Act I installed <-> round-12 tech unit and a rebuilt15 DLL; a model
    batch installed <-> its art defines carry the models; JK / KA scripts applied."""
    out = []
    inst = r12_installed()
    if not inst:
        return out
    a1 = [b for b in inst if b in R12_ACT1]
    gen = CU.unit_round(MOD)
    if a1 and gen not in ('r12', 'r14', 'r15'):     # rounds 14, 15: their units carry round 12's technologies unchanged
        out.append('Act I batches are installed (%s) but the tech unit is %s, not round 12\'s' % (' '.join(a1), gen))
    if not a1 and gen == 'r12':
        out.append('the tech unit is round 12\'s but no Act I batch is installed')
    cur, h = SU.dll_in_use(MOD)
    if a1 and not cur.startswith(R12M.ENGINE_PREFIX):
        out.append('Act I is installed but the DLL in use is %s, not a %s variant' % (cur, engine_names(R12M.ENGINE_PREFIX)))
    for b in [b for b in inst if b in R12_ACT2]:
        import skyline_unit as SKY
        st = SKY.state(MOD, [b])
        if st['missing']:
            out.append('%s: the building art define lacks the model of %s' % (b, ', '.join(st['missing'][:4])))
    for b, s in core_scripts([b for b in inst]):
        rc, txt = run_patch(s, ['check'], quiet=True)
        pend = [l.strip() for l in txt.splitlines() if 'pending' in l or 'PROBLEM' in l or 'NOT FOUND' in l]
        if rc != 0 or pend:
            out.append('%s %s: not (all) applied - %s' % (b, os.path.basename(s), '; '.join(pend[:3]) or 'exit %d' % rc))
    return out


# ---- round 10: the engine unit (tools/strata_unit.py) as install, check, remove and uninstall see it
def r10_installed():
    return sorted(installed_batches() & set(R10_BATCHES), key=R10_BATCHES.index)


def r10_engine_preflight():
    """install: the DLL round 10 needs. -> (variant, lines); SystemExit (nothing changed) when it cannot be had."""
    want = SU.wanted_dll() or SU.engine_state(MOD).get('dll') or SU.DEFAULT_DLL
    if not want.startswith(SU.DLL_PREFIX):
        raise SystemExit('install REFUSED: round 10 needs a %s DLL, not %s (--dll). Nothing was changed.' % (SU.DLL_PREFIX, want))
    st = SU.variant_state(MOD, want)
    if st == 'missing':
        raise SystemExit('install REFUSED: the DLL variant %s is neither in %s nor in %s - build it, or name an existing '
                         'one: install --dll <name> (e.g. rebuilt8-rc2). Nothing was changed.'
                         % (want, os.path.join(SU.variants_home(MOD), 'dll'), SU.R10_DLL_SRC))
    cur, h = SU.dll_in_use(MOD)
    return want, ['engine unit: %s in use now (sha1 %s); round 10 will use %s (%s)' % (cur, (h or '?')[:12], want,
                  'present in engine/dll' if st == 'present' else 'copied into engine/dll from content/r10/engine/dll')]


def r10_engine_on(want):
    """install, first change of a round-10 install: the DLL. What was in use is written down first (once)."""
    est = SU.engine_state(MOD)
    cur, h = SU.dll_in_use(MOD)
    if not est:
        if cur.startswith(SU.DLL_PREFIX):
            raise SystemExit('install STOPPED: a %s DLL (%s) is in use but no round-10 install recorded it (a test '
                             'switch?) - put the pre-round-10 DLL back first (python engine/dllswap.py use rebuilt7g). '
                             'Nothing was changed.' % (SU.DLL_PREFIX, cur))
        if cur == 'unknown':
            raise SystemExit('install STOPPED: the DLL in use is no known variant - it could not be put back after a '
                             'removal. Nothing was changed.')
        est = {'before': cur, 'before_sha1': h, 'dll': want, 'since': __import__('time').strftime('%Y-%m-%d %H:%M:%S')}
        SU.save_engine_state(MOD, est)
    elif est.get('dll') != want:
        est['dll'] = want
        SU.save_engine_state(MOD, est)
    ok, line = SU.ensure_variant(MOD, want)
    print('engine unit: ' + line)
    if not ok:
        raise SystemExit('install STOPPED: %s (nothing else was changed)' % line)
    ok, lines = SU.dll_use(MOD, want)
    for l in lines:
        print('  ' + l)
    if not ok:
        raise SystemExit('install STOPPED: the DLL could not be switched to %s (nothing else was changed)' % want)
    print('engine unit: %s in use (before round 10: %s, written down in %s)' % (want, est['before'], SU.engine_state_path(MOD)))


def r10_engine_off():
    """The last round-10 batch is gone (remove, uninstall): the DLL that was in use before round 10 comes back."""
    est = SU.engine_state(MOD)
    if not est:
        return ['engine unit: no round-10 engine record - the DLL is left as it is']
    ok, lines = SU.dll_use(MOD, est['before'])
    lines = ['  ' + l for l in lines]
    if not ok:
        return lines + ['!!! engine unit: %s could not be put back - run "python tools/integrate.py engine use %s"'
                        % (est['before'], est['before'])]
    cur, h = SU.dll_in_use(MOD)
    SU.drop_engine_state(MOD)
    return lines + ['engine unit: %s in use again (as before round 10%s)' % (
        cur, '' if not est.get('before_sha1') or est['before_sha1'] == h else ' - BUT its sha1 differs from the record')]


def engine_cmd(args):
    """python integrate.py engine [status | use <variant>]: the round-10 engine unit by hand."""
    est = SU.engine_state(MOD)
    cur, h = SU.dll_in_use(MOD)
    inst = r10_installed()
    if not args or args[0] == 'status':
        print('engine unit: in use %s (sha1 %s); round-10 batches installed: %s; record: %s' % (
            cur, (h or '?')[:12], ' '.join(inst) or '-', json.dumps(est) if est else 'none'))
        return 0
    if args[0] == 'use' and len(args) > 1:
        refuse_if_running('engine use')
        v = args[1]
        a1 = [b for b in r12_installed() if b in R12_ACT1]
        if a1 and not v.startswith(R12M.ENGINE_PREFIX):
            raise SystemExit('engine use REFUSED: round 12 Act I is installed (%s) and needs a %s DLL - remove Act I '
                             'first (it puts the DLL before it back). Nothing was changed.' % (' '.join(a1), engine_names(R12M.ENGINE_PREFIX)))
        if inst and not v.startswith(SU.DLL_PREFIX):
            raise SystemExit('engine use REFUSED: round 10 is installed (%s) and needs a %s DLL - remove round 10 first '
                             '(its removal puts %s back). Nothing was changed.' % (' '.join(inst), SU.DLL_PREFIX,
                                                                                  est.get('before', 'the old DLL')))
        if SU.variant_state(MOD, v) == 'copyable':
            ok, line = SU.ensure_variant(MOD, v)
            print('engine unit: ' + line)
            if not ok:
                return 1
        ok, lines = SU.dll_use(MOD, v)
        for l in lines:
            print('  ' + l)
        if ok and inst and est:
            est['dll'] = v
            SU.save_engine_state(MOD, est)
        # round 13 (r13-tools): Act I's record follows too (rebuilt15b <-> rebuilt16), so that a later install without
        # --dll keeps the engine chosen here and check names it; removing Act I still puts the DLL before Act I back
        e12 = r12_engine_state()
        if ok and a1 and e12 and e12.get('dll') != v:
            e12['dll'] = v
            with open(R12_ENGINE + TMP, 'w', encoding='utf-8') as f:
                json.dump(e12, f, indent=1)
            os.replace(R12_ENGINE + TMP, R12_ENGINE)
            print('engine unit: round-12 Act I record now names %s (the DLL before Act I stays %s)' % (v, e12.get('before')))
        return 0 if ok else 1
    raise SystemExit('python integrate.py engine [status | use <variant>]')


R10_NOT_APPLIED = re.compile(r'can apply|apply would change|pending|to apply|PROBLEM|REFUSED|NOT APPLIED')


def r10_problems(final_only=False):
    """[problem] of round 10 in the game: the engine record and the DLL in use agree and it is a rebuilt8 variant; every
    round-10 core patch is applied. final_only (end of an install): for what final/ carries; otherwise (check) for what
    a round-10 install of the tools put in (the engine record exists) - round-10 files without a record are a test
    copy, reported by check() and not counted here."""
    fin = [b for b in R10_BATCHES if in_final(b)]
    inst = r10_installed()
    est = SU.engine_state(MOD)
    which = fin if final_only else (inst if est else [])
    if not which:
        return []
    out = []
    cur, h = SU.dll_in_use(MOD)
    if not est:
        out.append('no round-10 engine record (%s)' % SU.engine_state_path(MOD))
    elif cur != est.get('dll'):
        out.append('the DLL in use is %s, the round-10 record says %s' % (cur, est.get('dll')))
    if not cur.startswith(SU.DLL_PREFIX):
        out.append('the DLL in use (%s) is not a %s variant - round 10 would play as primaries only' % (cur, SU.DLL_PREFIX))
    for b, s in core_scripts(which, final_only=final_only):
        rc, txt = run_patch(s, ['check'], quiet=True)
        # (GU's check also prints each text line "KEY: <English>old -> <English>new": words in a text are no state)
        pend = [l.strip() for l in txt.splitlines() if R10_NOT_APPLIED.search(l) and ' -> ' not in l and
                not l.startswith(('---', '+++', '@@', '+', '-'))]
        if rc != 0 or pend:
            out.append('%s %s: not (all) applied - %s' % (b, os.path.basename(s), '; '.join(pend[:3]) or 'exit %d' % rc))
    return out


def install():
    refuse_if_running('install')
    if os.path.exists(os.path.join(HERE, 'test_stage_manifest.json')) and not os.environ.get('HZ_MOD_ROOT'):
        raise SystemExit('install REFUSED: a test stage is installed (tools/test_stage_manifest.json) - run '
                         '"python tools/test_stage.py remove" first. Nothing was changed.')
    if os.environ.get('HZ_MOD_ROOT') and os.path.exists(os.path.join(MOD, 'test_stage_manifest.json')):
        raise SystemExit('install REFUSED: a test stage is installed in this sandbox - run test_stage.py remove first.')
    if os.path.exists(os.path.join(MOD, 'test_stage_161.json') if os.environ.get('HZ_MOD_ROOT') else
                      os.path.join(HERE, 'test_stage_161.json')):
        raise SystemExit('install REFUSED: a 16.1 test stage is in place - python tools/test_stage_161.py remove first '
                         '(after python engine/dllswap.py use rebuilt18). Nothing was changed.')
    if not os.path.isdir(os.path.join(FINAL, 'Modules', MODULE)):
        raise SystemExit('install REFUSED: final/Assets/Modules/Horizons is missing - run assemble.py first')
    src, pre = preflight_patches()
    # ---- round 10: on top of the installed round 9 only, with its engine; never by an assembly without it
    r10_final = [b for b in R10_BATCHES if in_final(b)]
    r10_here = r10_installed()
    r10_dll = None
    if r10_final:
        lack9 = [b for b in R9_BATCHES if b not in installed_batches()]
        if lack9:
            raise SystemExit('install REFUSED: round 10 installs onto the installed round-9 game - round-9 batches not '
                             'installed: %s (install round 9 first). Nothing was changed.' % ' '.join(lack9))
        lack = [b for b in R10_BATCHES if staged(b) and b not in r10_final]
        if lack:
            raise SystemExit('install REFUSED: final/ carries round 10 without %s (staged) - assemble again. Nothing was '
                             'changed.' % ' '.join(lack))
        r10_dll, lines = r10_engine_preflight()
        for l in lines:
            print(l)
    elif r10_here:
        raise SystemExit('install REFUSED: round 10 is installed (%s) but final/ carries none of it - remove round 10 '
                         'first (python tools/integrate.py remove %s), it puts the round-9 files and the DLL back. '
                         'Nothing was changed.' % (' '.join(r10_here), ' '.join(r10_here)))
    # ---- round 11 (tools-B): on top of the WHOLE installed round 10 only, with a final plan, the archived round-8 unit
    # and a fresh fingerprint of the round-10 game; never by an assembly without it while it is installed
    r11_final = [b for b in R11_BATCHES if in_final(b)]
    r11_here = r11_installed()
    if r11_final:
        lack10 = [b for b in R9_BATCHES + R10_BATCHES if b not in installed_batches()]
        if lack10:
            raise SystemExit('install REFUSED: round 11 installs onto the installed round-10 game - batches not installed: '
                             '%s. Nothing was changed.' % ' '.join(lack10))
        lack = [b for b in R11_BATCHES if staged(b) and b not in r11_final]
        if lack:
            raise SystemExit('install REFUSED: final/ carries round 11 without %s (staged) - assemble again. Nothing was '
                             'changed.' % ' '.join(lack))
        why = r11_plan_problem()
        if why:
            raise SystemExit('install REFUSED: %s. Nothing was changed.' % why)
        if CU.archive_problems(CU.R8_UNIT):
            raise SystemExit('install REFUSED: the archived round-8 tech unit (tools/tech_units/r8) is missing or damaged '
                             '(%s) - without it a removal of round 11 could not put round 8 back (python '
                             'tools/archive_r8_unit_r11.py --check). Nothing was changed.'
                             % '; '.join(CU.archive_problems(CU.R8_UNIT)))
        if not r11_here and r10_game_had() is None:
            raise SystemExit('install REFUSED: take the fingerprint of the round-10 game first: python tools/fingerprint.py '
                             'take tools/%s --art (the round-10 files round 11 replaces are archived against it). '
                             'Nothing was changed.' % R10_FP_FILE)
    elif r11_here:
        raise SystemExit('install REFUSED: round 11 is installed (%s) but final/ carries none of it - remove round 11 '
                         'first (python tools/integrate.py remove %s), it puts the round-10 files and round 8\'s tech '
                         'unit back. Nothing was changed.' % (' '.join(r11_here), ' '.join(r11_here)))
    # ---- round 12 (r12-tools): any act on top of the WHOLE installed round 11; Act I with the archived round-11 unit
    # and a rebuilt15 DLL; a round-12 batch that is installed must be in final/ (remove it first otherwise); the first
    # round-12 install needs the fingerprint of the round-11 game (its replaced files are archived against it)
    r12_final = [b for b in R12_BATCHES if in_final(b)]
    r12_here = r12_installed()
    r12_dll = None
    if r12_final or r12_here:
        gone = [b for b in r12_here if b not in r12_final]
        if gone:
            raise SystemExit('install REFUSED: round-12 batches %s are installed but final/ does not carry them - remove '
                             'them first (python tools/integrate.py remove %s) or assemble with their act. Nothing was '
                             'changed.' % (' '.join(gone), ' '.join(gone)))
        lack11 = [b for b in R11_BATCHES if staged(b) and b not in installed_batches()]
        if lack11:
            raise SystemExit('install REFUSED: round 12 installs onto the installed round-11 game - round-11 batches not '
                             'installed: %s. Nothing was changed.' % ' '.join(lack11))
        if any(b in R12_ACT1 for b in r12_final):
            if CU.archive_problems(CU.R11_UNIT):
                raise SystemExit('install REFUSED: the archived round-11 tech unit (tools/tech_units/r11) is missing or '
                                 'damaged (%s) - python tools/archive_r11_unit_r12.py. Nothing was changed.'
                                 % '; '.join(CU.archive_problems(CU.R11_UNIT)))
            r12_dll, lines = r12_engine_preflight()
            for l in lines:
                print(l)
        if not r12_here and r11_game_had() is None:
            raise SystemExit('install REFUSED: take the fingerprint of the round-11 game first: python tools/fingerprint.py '
                             'take tools/%s --art (the round-11 files round 12 replaces are archived against it). '
                             'Nothing was changed.' % R11_FP_FILE)
        print('round 12: final/ carries %s (acts %s); installed now: %s' % (
            ' '.join(r12_final), ','.join(sorted(set(R12_ACT[b] for b in r12_final))), ' '.join(r12_here) or '-'))
    # ---- round 13 (tools): any act on top of the WHOLE installed round 12, always with DT; an installed round-13 batch
    # must be in final/; DM's map script: final/ carries mapfix/v4 exactly when it carries DM
    r13_final = [b for b in R13_BATCHES if in_final(b)]
    r13_here = r13_installed()
    if r13_final or r13_here:
        gone = [b for b in r13_here if b not in r13_final]
        if gone:
            raise SystemExit('install REFUSED: round-13 batches %s are installed but final/ does not carry them - remove '
                             'them first (python tools/integrate.py remove %s) or assemble with their act. Nothing was '
                             'changed.' % (' '.join(gone), ' '.join(gone)))
        lack12 = [b for b in R12_BATCHES if staged(b) and b not in installed_batches()]
        if lack12:
            raise SystemExit('install REFUSED: round 13 installs onto the installed round-12 game - round-12 batches not '
                             'installed: %s. Nothing was changed.' % ' '.join(lack12))
        lack13 = R13M.lacking(r13_final)
        if lack13:
            raise SystemExit('install REFUSED: final/ carries %s. Nothing was changed.' % ', '.join(lack13))
        fmap = R13M.map_name(MAP_SRC) if os.path.isfile(MAP_SRC) else 'none'
        want = 'mapfix/' + R13M.MAP_VERSION
        if fmap == 'mapfix/' + R16M.P161_MAP and in_final('SM'):      # patch 16.1: SM's v5 is DM's map then
            want = fmap
        if R13M.MAP_BATCH in r13_final and fmap != want:
            raise SystemExit('install REFUSED: final/ carries %s but its map script is %s, not %s - assemble again. Nothing '
                             'was changed.' % (R13M.MAP_BATCH, fmap, want))
        if R13M.MAP_BATCH not in r13_final and fmap == want:
            raise SystemExit('install REFUSED: final/ carries the map script %s without batch %s (its rules module). '
                             'Nothing was changed.' % (want, R13M.MAP_BATCH))
        print('round 13: final/ carries %s (acts %s); installed now: %s; map script in final/: %s' % (
            ' '.join(r13_final), ','.join(sorted(set(R13_ACT[b] for b in r13_final))), ' '.join(r13_here) or '-', fmap))
    # ---- round 14 (r14-tools): the whole unit onto the WHOLE installed round 13 (and so 12); an installed round-14
    # batch must be in final/; the archived round-12 tech unit (tools/tech_units/r12) must be whole - it is what
    # remove puts back
    r14_final = [b for b in R14_BATCHES if in_final(b)]
    r14_here = r14_installed()
    if r14_final or r14_here:
        gone14 = [b for b in r14_here if b not in r14_final]
        if gone14:
            raise SystemExit('install REFUSED: round-14 batches %s are installed but final/ does not carry them - remove '
                             'round 14 first (python tools/integrate.py remove %s). Nothing was changed.'
                             % (' '.join(gone14), ' '.join(r14_here)))
        if r14_final:
            lack14 = R14M.lacking(r14_final)
            if lack14:
                raise SystemExit('install REFUSED: final/ carries part of round 14 - %s. Nothing was changed.'
                                 % '; '.join(lack14))
            lack13i = [b for b in R13_BATCHES if R13M.staged(b) and b not in installed_batches()]
            if lack13i:
                raise SystemExit('install REFUSED: round 14 installs onto the installed round-13 game - round-13 batches '
                                 'not installed: %s. Nothing was changed.' % ' '.join(lack13i))
            if CU.archive_problems(CU.R12_UNIT):
                raise SystemExit('install REFUSED: the archived round-12 tech unit (tools/tech_units/r12) is missing or '
                                 'damaged (%s) - python tools/archive_r12_unit_r14.py. Nothing was changed.'
                                 % '; '.join(CU.archive_problems(CU.R12_UNIT)))
        print('round 14: final/ carries %d batches; installed now: %d; tech unit in the game: %s'
              % (len(r14_final), len(r14_here), CU.unit_round(MOD)))
    # ---- round 15 (r14-tools): the whole unit onto the WHOLE installed round 14; an installed round-15 batch must be in
    # final/; the archived round-14 tech unit (tools/tech_units/r14) must be whole - it is what remove puts back
    r15_final = [b for b in R15_BATCHES if in_final(b)]
    r15_here = r15_installed()
    if r15_final or r15_here:
        gone15 = [b for b in r15_here if b not in r15_final]
        if gone15:
            raise SystemExit('install REFUSED: round-15 batches %s are installed but final/ does not carry them - remove '
                             'round 15 first (python tools/integrate.py remove %s). Nothing was changed.'
                             % (' '.join(gone15), ' '.join(r15_here)))
        if r15_final:
            lack15 = R15M.lacking(r15_final)
            if lack15:
                raise SystemExit('install REFUSED: final/ carries part of round 15 - %s. Nothing was changed.'
                                 % '; '.join(lack15))
            lack14i = [b for b in R14_UNIT if b not in installed_batches() and b not in r14_final]
            if lack14i:
                raise SystemExit('install REFUSED: round 15 installs onto the round-14 game - round-14 batches neither '
                                 'installed nor in final/: %s. Nothing was changed.' % ' '.join(lack14i))
            if CU.archive_problems(CU.R14_UNIT):
                raise SystemExit('install REFUSED: the archived round-14 tech unit (tools/tech_units/r14) is missing or '
                                 'damaged (%s) - python tools/archive_r14_unit_r15.py. Nothing was changed.'
                                 % '; '.join(CU.archive_problems(CU.R14_UNIT)))
        print('round 15: final/ carries %d batches; installed now: %d; tech unit in the game: %s'
              % (len(r15_final), len(r15_here), CU.unit_round(MOD)))
    # ---- round 16 (r16-census): the whole unit onto the WHOLE installed round 15 (round 15 in final/ counts); an
    # installed round-16 batch must be in final/; no tech unit of its own (round 15's stays)
    r16_final = [b for b in R16_BATCHES if in_final(b)]
    r16_here = r16_installed()
    if r16_final or r16_here:
        gone16 = [b for b in r16_here if b not in r16_final]
        if gone16:
            raise SystemExit('install REFUSED: round-16 batches %s are installed but final/ does not carry them - remove '
                             'round 16 first (python tools/integrate.py remove %s). Nothing was changed.'
                             % (' '.join(gone16), ' '.join(r16_here)))
        if r16_final:
            lack16 = R16M.lacking(r16_final)
            if lack16:
                raise SystemExit('install REFUSED: final/ carries part of round 16 - %s. Nothing was changed.'
                                 % '; '.join(lack16))
            lack15i = [b for b in R15_UNIT if b not in installed_batches() and b not in r15_final]
            if lack15i:
                raise SystemExit('install REFUSED: round 16 installs onto the round-15 game - round-15 batches neither '
                                 'installed nor in final/: %s. Nothing was changed.' % ' '.join(lack15i))
        print('round 16: final/ carries %d batches; installed now: %d (no tech unit of its own; in the game: %s)'
              % (len(r16_final), len(r16_here), CU.unit_round(MOD)))
    # ---- patch 16.1 (r16-census, Stage B 16.1): SL + SM together onto the WHOLE round 16 (installed or in final/); an
    # installed 16.1 batch must be in final/; not while a grow engine (rebuilt19*) is in use before 16.1 is in (the engine comes LAST:
    # it + SL's define converts an old save at its next load); the game files 16.1 replaces are KEPT first
    p161_final = [b for b in R161 if in_final(b)]
    p161_here = [b for b in R161 if b in installed_batches()]
    if p161_final or p161_here:
        gone161 = [b for b in p161_here if b not in p161_final]
        if gone161:
            raise SystemExit('install REFUSED: 16.1 (%s) is installed but final/ does not carry it - take it out first '
                             '(python tools/integrate.py engine use rebuilt18, then python tools/integrate.py remove SL '
                             'SM). Nothing was changed.' % ' '.join(gone161))
        if p161_final:
            lack161 = R16M.lacking(p161_final)
            if lack161:
                raise SystemExit('install REFUSED: final/ carries part of 16.1 - %s. Nothing was changed.'
                                 % '; '.join(lack161))
            lack16i = [b for b in R16_UNIT if b not in installed_batches() and b not in r16_final]
            if lack16i:
                raise SystemExit('install REFUSED: 16.1 installs onto the round-16 game - round-16 batches neither '
                                 'installed nor in final/: %s. Nothing was changed.' % ' '.join(lack16i))
            if p161_here and not P161M.state(MOD):
                raise SystemExit('install REFUSED: 16.1 is in the game (%s) but no record of the pre-16.1 files exists '
                                 '(%s) - a hand copy or a test stage? Nothing was changed.'
                                 % (' '.join(p161_here), P161M.keep_dir(MOD)))
            cur161 = SU.dll_in_use(MOD)[0]
            if cur161.startswith(P161M.GROW_PREFIX) and not p161_here:
                raise SystemExit('install REFUSED: the DLL in use is %s but 16.1 is not installed - the engine comes '
                                 'LAST (python tools/integrate.py engine use %s; install; then engine use %s). '
                                 'Nothing was changed.' % (cur161, P161M.ENGINE_BEFORE, P161M.ENGINE))
            for l in P161M.keep(MOD):
                print(l)
        print('patch 16.1: final/ carries %s; installed now: %s; DLL in use: %s' % (
            ' '.join(p161_final) or '-', ' '.join(p161_here) or '-', SU.dll_in_use(MOD)[0]))
    # ---- round 17 (r17-tools): the whole unit onto the WHOLE installed round 16 (round 16 in final/ counts); an
    # installed round-17 batch must be in final/; no tech unit of its own
    r17_final = [b for b in R17_BATCHES if in_final(b)]
    r17_here = r17_installed()
    if r17_final or r17_here:
        gone17 = [b for b in r17_here if b not in r17_final]
        if gone17:
            raise SystemExit('install REFUSED: round-17 batches %s are installed but final/ does not carry them - remove '
                             'round 17 first (python tools/integrate.py remove %s). Nothing was changed.'
                             % (' '.join(gone17), ' '.join(r17_here)))
        if r17_final:
            lack17 = R17M.lacking(r17_final)
            if lack17:
                raise SystemExit('install REFUSED: final/ carries part of round 17 - %s. Nothing was changed.'
                                 % '; '.join(lack17))
            lack16i = [b for b in R16_UNIT if b not in installed_batches() and b not in r16_final]
            if lack16i:
                raise SystemExit('install REFUSED: round 17 installs onto the round-16 game - round-16 batches neither '
                                 'installed nor in final/: %s. Nothing was changed.' % ' '.join(lack16i))
        print('round 17: final/ carries %d batches; installed now: %d (no tech unit of its own; in the game: %s)'
              % (len(r17_final), len(r17_here), CU.unit_round(MOD)))
    # an earlier install that was interrupted can only have left temporary files (safe_copy renames complete files)
    roots = [os.path.join(ASSETS, *os.path.relpath(d, FINAL).split(os.sep)) for d in
             (os.path.join(FINAL, x) for x in os.listdir(FINAL)) if os.path.isdir(d)] if os.path.isdir(FINAL) else []
    for p in leftover_tmp(roots):
        os.remove(p)
        print('  removed %s (left by an interrupted install)' % os.path.relpath(p, MOD))
    coordinator_fix(apply=True)
    # ---- round 7, the tech unit, step 1 of 2: an old patch comes off BEFORE the module tech file changes or goes
    # (patch without its module file = crash at start; module file without patch = the game loads)
    st = CU.tech_state(MOD)
    if st['modified'] or st['foreign']:
        cur = os.path.join(ASSETS, 'Modules', MODULE, src['name']) if src else None
        keep = bool(src) and st['kind'] == 'installed' and open(st['core'], 'rb').read() == pre['expected'] and \
            os.path.isfile(cur) and CU.sha(cur) == CU.sha(src['module'])
        if not keep:
            print('tech unit: the installed core patch %s - taking it off before the files change'
                  % ('is not what final/ gives' if src else 'has no module tech file in final/ any more'))
            good, lines = CU.tech_revert(MOD, src['script'] if src else os.path.join(WEAVE_SNAP, CU.TECH_SCRIPT))
            for l in lines:
                print('  ' + l)
            if not good:
                raise SystemExit('install STOPPED: the old core tech patch could not be taken off (see above). No file was '
                                 'copied. Restore Assets/XML/Technologies/CIV4TechInfos.xml by hand, then install again.')
    kill_point('reverted')
    # the module tech file goes in before every file that may name its technologies: an interruption then leaves
    # "technologies without their patch" (the game loads) and never files that name a technology nobody defines
    pl = sorted(planned(), key=lambda p: (0 if CU.is_tech_file(os.path.basename(p[0])) else 1, p[0]))
    r8_here = bool(installed_batches() & set(R8_BATCHES))
    r9_final = any(in_final(b) for b in R9_BATCHES)
    if r12_final:
        # round 12 onto the installed round-11 game: the round-11 files it replaces go to R11_STATE (the older archives
        # hold what round 11 and earlier replaced); Act I's engine first, else the engine stays as recorded
        na = archive_r11_state(pl)
        if na:
            print('round-11 state: %d files of the round-11 game archived before round 12 replaces them (%s)' % (na, R11_STATE))
        if r12_dll:
            r12_engine_on(r12_dll)
        else:
            r10_engine_on(r10_dll)
        kill_point('engine')
    elif r11_final and r10_here:
        # round 11 onto the installed round-10 game: the round-10 files it replaces go to R10_STATE (round 9's archive
        # R9_STATE holds what round 10 replaced - a round-11 change is not one of them); the engine stays as recorded
        na = archive_r10_state(pl)
        if na:
            print('round-10 state: %d files of the round-10 game archived before round 11 replaces them (%s)' % (na, R10_STATE))
        r10_engine_on(r10_dll)
        kill_point('engine')
    elif r10_final:
        # round 10 onto the installed round-9 game: the round-9 files it replaces go to R9_STATE (the older archives
        # hold what round 9 and round 8 replaced - a round-10 change is not one of them)
        na = archive_r9_state(pl)
        if na:
            print('round-9 state: %d files of the round-9 game archived before round 10 replaces them (%s)' % (na, R9_STATE))
        # the engine before any round-10 file: rebuilt8 without round-10 content plays as rebuilt7g (decision 11 Q7)
        r10_engine_on(r10_dll)
        kill_point('engine')
    elif r9_final and r8_here:
        # round 9 onto the installed round-8 game: the round-8 files it replaces go to R8_STATE; round 7's archive
        # is left alone (it holds the round-7 files round 8 replaced - a round-9 change is not one of them)
        na = archive_r8_state(pl)
        if na:
            print('round-8 state: %d files of the round-8 game archived before round 9 replaces them (%s)' % (na, R8_STATE))
    elif any(in_final(b) for b in R8_BATCHES):
        na = archive_r7_state(pl)
        if na:
            print('round-7 state: %d files of earlier rounds archived before round 8 replaces them (%s)' % (na, R7_STATE))
    done = 0
    for rel, src_f, dst, st_ in pl:
        if st_ == 'same':
            continue
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        if st_ == 'CHANGE' and not owned(rel):
            # a file of the mod itself is being replaced: keep the original (files in the pack's own folders need no backup)
            bak = dst + BAK
            if not os.path.exists(bak):
                shutil.copy2(dst, bak)
        safe_copy(src_f, dst)
        done += 1
        if done == 10:
            kill_point('copy')
    print('installed %d files (%d mod files replaced with backup, %d pack files refreshed)' % (
        sum(1 for p in pl if p[3] != 'same'),
        sum(1 for p in pl if p[3] == 'CHANGE' and not owned(p[0])),
        sum(1 for p in pl if p[3] == 'CHANGE' and owned(p[0]))))
    kill_point('copied')
    import time
    keep = os.path.join(MOD if os.environ.get('HZ_MOD_ROOT') else os.path.join(S, 'backups'),
                        'pruned_' + time.strftime('%Y%m%d_%H%M%S'))
    np_ = prune(keep)
    print('pruned %d stale files from the pack\'s own folders%s' % (np_, (' (copies in %s)' % keep) if np_ else ''))
    mlf = os.path.join(ASSETS, 'Modules', 'MLF_CIV4ModularLoadingControls.xml')
    raw = open(mlf, 'rb').read()
    text = raw.decode('iso-8859-1')
    new, changed = mlf_text_with_module(text)
    if changed:
        if not os.path.exists(mlf + BAK):
            shutil.copy2(mlf, mlf + BAK)
        open(mlf, 'wb').write(new.encode('iso-8859-1'))
        print('MLF: Horizons module registered (backup %s)' % os.path.basename(mlf + BAK))
    else:
        print('MLF: already registered')
    if [b for b in R13_BATCHES if in_final(b)] and R13M.MAP_BATCH in [b for b in R13_BATCHES if in_final(b)] \
            and map_status() in ('CHANGE', 'new'):
        print(r13_map_keep())           # round 13: the map before DM's is kept first (remove DM puts it back)
    install_map()
    # round 2's script first (it was applied by hand then; a no-op on a game that has its lines)
    for b, s in legacy_scripts():
        rc, out = run_legacy(s, 'apply')
        print('core patch %s (%s): %s' % (b, os.path.basename(s), 'patched' if '-> patched' in out else 'already applied'))
        if rc != 0:
            print(out)
            raise SystemExit('install: %s apply FAILED (exit %d) - the files are installed; fix and run install again' % (os.path.basename(s), rc))
    # round 6 / 7: core patches of the mod's own Python (after the files: HzAtlas.py and HzTapestry.py are in place)
    for b, s in core_scripts(final_only=True):
        print('core patch %s (%s):' % (b, os.path.basename(s)))
        rc, out = run_patch(s, ['apply'])
        if rc != 0:
            raise SystemExit('install: %s apply FAILED (exit %d) - the files are installed; fix and run install again '
                             '(it is idempotent)' % (os.path.basename(s), rc))
    print('core patch tables (core_patch.py %s):' % (' '.join(table_batches()) or '- no batch with a table in final/'))
    rc, out = run_patch(CORE_PATCH, ['apply'] + table_batches()) if table_batches() else (0, '')
    if rc != 0:
        raise SystemExit('install: core_patch.py apply FAILED (exit %d) - fix and run install again' % rc)
    kill_point('scripts')
    # ---- round 7, the tech unit, step 2 of 2: the module tech file is in place - now the patch
    if src:
        print('tech unit: core patch (%s apply):' % CU.TECH_SCRIPT)
        good, lines = CU.tech_apply(MOD, src, pre)
        for l in lines:
            print('  ' + l)
        if not good:
            raise SystemExit('install: the core tech patch FAILED - the module tech file is installed without it (the game '
                             'loads, the new technologies are not woven in). Fix and run install again.')
    kill_point('tech')
    # ---- round 7, the fonts: final/ carries the patched textures (copied above, backup first); without them the
    # originals come back
    if not any(os.path.isfile(os.path.join(FONT_FINAL, fn)) for fn in CU.FONT_FILES):
        if any(os.path.isfile(p + BAK) for fn, p in CU.font_paths(MOD)):
            print('game fonts: final/ carries no font textures - putting the originals back')
            good, lines = CU.font_restore(MOD)
            for l in lines:
                print('  ' + l)
    verify_installed(src, pre)


def verify_installed(src=None, pre=None):
    """After install: every file of final/Assets must be in the game byte for byte, and every installed 3D-model file
    must equal the staged copy that art3d/pack_models.py verified. Lists exactly what is incomplete (exit 1)."""
    bad = []
    deep = planned(deep=True)
    for rel, src_f, dst, st in deep:
        if st == 'same':
            continue
        if st == 'CHANGE':
            # the plan saw the size and time stamp of final's copy, the bytes differ: copy it now (mod files with a backup)
            if not owned(rel) and not os.path.exists(dst + BAK):
                shutil.copy2(dst, dst + BAK)
            safe_copy(src_f, dst)
            if filecmp.cmp(src_f, dst, shallow=False):
                print('  repaired %s (it had the size and time of final\'s copy but other bytes)' % rel)
                continue
        bad.append((rel, st))
        print('  INCOMPLETE: %s (%s)' % (rel, 'missing' if st == 'new' else 'differs from final'))
    for rel in stale_files():
        bad.append((rel, 'stale'))
        print('  STALE: %s (in the pack\'s folders but not in final)' % rel)
    stale = []
    kept_final = os.path.normcase(os.path.abspath(FINAL_ROOT)) != os.path.normcase(os.path.abspath(os.path.join(S, 'final')))
    for b in BATCHES:
        if not in_final(b):
            continue            # staged, but not part of what was assembled: its models are not expected in the game
        art = os.path.join(S, 'staging', b, 'Assets', 'art')
        for base, dirs, files in art_walk(b, art):
            for f in files:
                src_f = os.path.join(base, f)
                rel = os.path.relpath(src_f, art)
                dst = os.path.join(ASSETS, 'art', rel)
                if kept_final:
                    # HZ_FINAL_ROOT = a kept earlier final (taking an update back): it is older than staging by
                    # definition - the game must hold exactly ITS files (the INCOMPLETE / STALE checks above), not
                    # staging's newer models
                    continue
                if not os.path.isfile(dst) or digest(dst) != digest(src_f):
                    fin = os.path.join(FINAL, 'art', rel)
                    why = ('the installed copy is damaged or incomplete: run install again' if os.path.isfile(fin) and
                           digest(fin) == digest(src_f) else 'final/ is older than staging: run assemble, then install')
                    stale.append(os.path.relpath(dst, MOD))
                    print('  MODEL FILE DIFFERS FROM ITS STAGED COPY: %s (%s)' % (stale[-1], why))
    # round 7: the tech unit must be whole, and be what final/ gives
    st = CU.tech_state(MOD)
    want = 'installed' if final_tech_files() else 'absent'
    unit_ok = st['kind'] == want
    if unit_ok and src and pre:
        unit_ok = open(st['core'], 'rb').read() == pre['expected']
    if not unit_ok:
        bad.append(('tech unit', st['kind']))
        print('  TECH UNIT: expected "%s", found "%s"' % (want, st['kind']))
        for l in st['lines']:
            print('    ' + l)
    unknown = CU.unknown_techs(os.path.join(ASSETS, 'Modules', MODULE))
    if unknown:
        bad.append(('technologies', 'undefined'))
        print('  UNDEFINED TECHNOLOGIES named by installed files: %s' % ', '.join(sorted(unknown)[:8]))
    for p in victory_problems(os.path.join(ASSETS, 'Modules', MODULE)):        # round 8
        bad.append(('victories', p))
        print('  VICTORIES: %s' % p)
    for p in r10_problems(final_only=True):                                     # round 10
        bad.append(('round 10', p))
        print('  ROUND 10: %s' % p)
    if bad or stale:
        raise SystemExit('install verification FAILED: %d files incomplete, %d model files differ from staging (reasons above)'
                         % (len(bad), len(stale)))
    print('verified: all %d files of final/Assets are installed byte for byte, the pack\'s own folders hold nothing '
          'else; model files equal their staged copies' % len(deep))
    if want == 'installed':
        print('verified: tech unit whole - %s' % st['lines'][0])
    if os.path.isfile(JOURNAL):         # a removal that was interrupted and then repaired by this install
        os.remove(JOURNAL)


def uninstall():
    """Remove the Horizons pack again: restore every *.pre-horizons.bak, delete the module's own folders and files."""
    refuse_if_running('uninstall')
    # round 7: the two core units first, each verified against its backup (the general loop below would restore the
    # same backups; the order matters for the tech unit: the patch comes off before the module folder goes)
    had_techs = bool(CU.module_tech_files(MOD))
    had_r8 = CU.unit_round(MOD) == 'r8' or bool(installed_batches() & set(R8_BATCHES))
    had_r9 = bool(installed_batches() & set(R9_BATCHES))
    had_r10 = bool(installed_batches() & set(R10_CORE))
    had_r11 = bool(installed_batches() & set(R11_BATCHES))
    script = os.path.join(WEAVE_SNAP, CU.TECH_SCRIPT)
    if not os.path.isfile(script):
        script = os.path.join(CU.weave_out(), CU.TECH_SCRIPT)
    good, lines = CU.tech_revert(MOD, script)
    for l in lines:
        print('  ' + l)
    if not good:
        raise SystemExit('uninstall STOPPED: the core tech file could not be put back (see above); nothing else was changed. '
                         'The module tech file must stay until the core file is the original again.')
    good, lines = CU.font_restore(MOD)
    for l in lines:
        if 'no backup' not in l:
            print('  ' + l)
    # round 12 (r12-tools): the round's marked blocks come out by their scripts BEFORE the backups are restored - JK's
    # blocks share CvMainInterface.py with the city governor's (installed outside the pack): a backup taken while the
    # governor was in (or out) would undo the governor's state; the revert takes out exactly JK's text. Each script
    # deletes its backup when it equals the reverted file.
    # round 13 (tools): DT's blocks first (they sit after round 12's in CvRandomEventInterface.py / init.xml and its
    # World tab is inside JK's HzHistory.py)
    for b, s in [(b, s) for b in R13_BATCHES for s in R13M.tool_patches(b)] + \
            [(b, s) for b in R12_BATCHES for s in R12M.tool_patches(b)]:
        rc, out = run_patch(s, ['revert'], quiet=True)
        print('  core patch %s (%s): revert%s' % (b, os.path.basename(s), '' if rc == 0 else ' - PROBLEM (exit %d)' % rc))
    restored = 0
    for root in (ASSETS, os.path.join(MOD, 'PrivateMaps')):
        for base, dirs, files in os.walk(root):
            for f in files:
                if f.endswith(BAK):
                    bak = os.path.join(base, f)
                    orig = bak[:-len(BAK)]
                    shutil.copy2(bak, orig)
                    os.remove(bak)
                    restored += 1
                    print('  restored %s' % os.path.relpath(orig, MOD))
    removed = 0
    for d in (os.path.join(ASSETS, 'Modules', MODULE),
              os.path.join(ASSETS, 'XML', 'GameText', 'Modules', MODULE),
              os.path.join(ASSETS, 'art', 'Interface', 'Buttons', MODULE),
              os.path.join(ASSETS, 'art', 'Movies', MODULE),
              os.path.join(ASSETS, 'art', 'Event_Images', MODULE),
              os.path.join(ASSETS, 'art', 'LeaderHeads', MODULE),
              os.path.join(ASSETS, 'art', 'Interface', 'TeamColor', MODULE),
              os.path.join(ASSETS, 'art', 'Terrain', MODULE),           # round 6: 3D landmark models
              os.path.join(ASSETS, 'art', 'Units', MODULE)):            # round 8: WA's animal re-skins
        if os.path.isdir(d):
            shutil.rmtree(d)
            removed += 1
            print('  removed %s' % os.path.relpath(d, MOD))
    for rel in sorted(PACK_FILES):          # round 6: pack-owned single files (Python/Contrib/HzAtlas.py)
        p = os.path.join(ASSETS, *rel.split('/'))
        for q in (p, p + 'c', p + 'o'):     # with the compiled copies the game may have left beside it
            if os.path.isfile(q):
                os.remove(q)
                removed += 1
                print('  removed %s' % os.path.relpath(q, MOD))
    if os.path.isdir(R7_STATE):             # round 8: the archive of round 7's files has nothing left to restore
        shutil.rmtree(R7_STATE, ignore_errors=True)
    if os.path.isdir(R8_STATE):             # round 9: the same for the archive of round 8's files
        shutil.rmtree(R8_STATE, ignore_errors=True)
    if os.path.isdir(R9_STATE):             # round 10: the same for the archive of round 9's files
        shutil.rmtree(R9_STATE, ignore_errors=True)
    if os.path.isdir(R10_STATE):            # round 11: the same for the archive of round 10's files
        shutil.rmtree(R10_STATE, ignore_errors=True)
    if os.path.isdir(R11_STATE):            # round 12: the same for the archive of round 11's files
        shutil.rmtree(R11_STATE, ignore_errors=True)
    if os.path.isfile(R12_ENGINE):          # round 12: round 10's record decides the DLL that comes back
        os.remove(R12_ENGINE)
    if os.path.isdir(R13_MAP):              # round 13: the original map script came back from its .pre-horizons.bak
        shutil.rmtree(R13_MAP, ignore_errors=True)
    if SU.engine_state(MOD):                # round 10: the DLL that was in use before round 10 comes back
        for l in r10_engine_off():
            print('  ' + l)
    print('uninstall: %d files restored, %d folders / files removed (the HorizonsDev folder is left alone)' % (restored, removed))
    st = CU.tech_state(MOD)
    print('tech unit: %s' % st['lines'][0])
    if had_techs:
        print(SAVE_NOTE)
    if had_r8:
        print(SAVE_NOTE_R8)
    if had_r9:
        print(SAVE_NOTE_R9)
    if had_r10:
        print(SAVE_NOTE_R10)
    if had_r11:
        print(SAVE_NOTE_R11)


# Round 8: module files the loader finds only under one exact name (no Horizons_<B>_ prefix possible) and their batch.
# HeritageInfos.xml: the heritage loader reads exactly that name (ENGINE_FACTS_R8_SOCIETY 1.1; validator rule R8-H1).
SPECIAL_FILES = {'heritageinfos.xml': 'WA'}


def _batch_file(f, batches):
    if SPECIAL_FILES.get(f.lower()) in batches:
        return True
    return any(re.match(r'(zDepend_)?Horizons_%s_.*\.xml$' % re.escape(b), f, re.I) for b in batches)


def _strip(s):
    return re.sub(r'<!--.*?-->', '', s, flags=re.S)


# tools/rehome_apply.py (round 7, mode "own") marks the lines it changes in the pack's own earlier batches:
#     <PrereqTech>TECH_HZ_NEW</PrereqTech><!-- hz-rehome r7: was TECH_OLD -->       (buildings, units)
#     <TechReveal>...</TechReveal><!-- ... -->  /  <TechCityTrade>...</TechCityTrade><!-- ... -->      (the pack's own bonuses)
# Any tag is taken: the mark itself says what the line was.
# Round 8 (tools/rehome_apply_r8.py) marks its lines "hz-rehome r8"; a line round 7 had re-homed already carries both
# marks, the newer first: <PrereqTech>TECH_HZ_R8</PrereqTech><!-- hz-rehome r8: was TECH_HZ_R7 --><!-- hz-rehome r7: was
# TECH_OLD -->, so that putting round 8's mark back gives exactly round 7's line.
REHOME_MARK = re.compile(r'<([A-Za-z][A-Za-z0-9]*)>[A-Z0-9_]+</\1><!-- hz-rehome (r\d+): was ([A-Z0-9_]+) -->')


def rehome_rounds(batches):
    """The re-home rounds whose marks go back with these batches (r7 with TX, r8 with DA)."""
    return [r for r, b in sorted(REHOME_OWNERS.items()) if b in batches]


def unmark_rehomes(text, rounds=('r7',)):
    """The text with every line re-homed by these rounds as it was before; (text, number of lines put back). The
    newest round goes first (its mark stands in front of an older one)."""
    total = 0
    for r in sorted(rounds, key=lambda x: int(x[1:]), reverse=True):
        pat = re.compile(r'<([A-Za-z][A-Za-z0-9]*)>[A-Z0-9_]+</\1><!-- hz-rehome %s: was ([A-Z0-9_]+) -->' % re.escape(r))
        text, k = pat.subn(lambda m: '<%s>%s</%s>' % (m.group(1), m.group(2), m.group(1)), text)
        total += k
    return text, total


def _kind(f):
    """The info class of an XML file by the loader's name rule: the lower-case name from its last 'civ4' on."""
    low = f.lower()
    i = low.rfind('civ4')
    return low[i:] if i >= 0 else low


def defined_elsewhere(kinds, batches):
    """Types that files of these info classes define OUTSIDE the removed batches: the mod's core XML, every module,
    the pack's batches that stay. A removed entry with such a Type was a MERGE entry (TR's entries for the live
    improvements, LD's entries for live civilizations): the Type itself stays in the game."""
    out = set()
    mdir = os.path.normcase(os.path.join(ASSETS, 'Modules', MODULE))
    roots = [ASSETS]
    if os.environ.get('HZ_MOD_ROOT'):
        # a sandbox holds only the pack's part of the XML: what the mod itself defines is read in the mod (the pack's
        # own folder there is skipped - the sandbox has its own)
        roots.append(os.path.join(REAL_MOD, 'Assets'))
    for assets in roots:
        skip = None if assets is ASSETS else os.path.normcase(os.path.join(assets, 'Modules', MODULE))
        for top in ('XML', 'Modules'):
            for base, dirs, files in os.walk(os.path.join(assets, top)):
                if skip and os.path.normcase(base).startswith(skip):
                    continue
                for f in files:
                    if not f.lower().endswith('.xml') or _kind(f) not in kinds:
                        continue
                    if os.path.normcase(base) == mdir and _batch_file(f, batches):
                        continue
                    out.update(re.findall(r'<Type>\s*([A-Z0-9_]+)\s*</Type>',
                                          _strip(open(os.path.join(base, f), encoding='latin-1').read())))
    return out


def installed_batches():
    """Batch codes that have files in the game's pack folders (module XML, texts) or pack-owned files."""
    out = set()
    for d in (os.path.join(ASSETS, 'Modules', MODULE), os.path.join(ASSETS, 'XML', 'GameText', 'Modules', MODULE)):
        for f in os.listdir(d) if os.path.isdir(d) else []:
            m = re.match(r'(?:zDepend_)?Horizons_([A-Z]{2})_.*\.xml$', f, re.I)
            if m:
                out.add(m.group(1).upper())
            elif f.lower() in SPECIAL_FILES:
                out.add(SPECIAL_FILES[f.lower()])
    out |= set(b for rel, b in PACK_FILES.items() if os.path.isfile(os.path.join(ASSETS, *rel.split('/'))))
    # round 13 (decision 19): DM (the map script alone) is installed while the record of the map before it exists or
    # the live map script is mapfix/v4
    if R13M.MAP_BATCH in R13_BATCHES and (r13_map_state() or R13M.map_name(MAP_DST) in (
            'mapfix/' + R13M.MAP_VERSION, 'mapfix/' + R16M.P161_MAP)):      # patch 16.1: v5 is DM's map too
        out.add(R13M.MAP_BATCH)
    # patch 16.1: SM is installed while the live map script is mapfix/v5
    if 'SM' in R161 and R13M.map_name(MAP_DST) == 'mapfix/' + R16M.P161_MAP:
        out.add('SM')
    # round 12: a model batch of Act II (no module file, no pack file) is installed when all its staged models are in
    # the game (a test stage holds the same files - integrate refuses to work while one is in place)
    for b in R12_ACT2:
        arts = r12_art_rel(b)
        if arts and all(os.path.isfile(os.path.join(ASSETS, 'art', *r.split('/'))) for r in arts):
            out.add(b)
    return out


def swap_target(batches):
    """Which archived tech unit this removal must put back: 'r8' (round 11, 2026-11-28: no round-11 batch stays while
    the round-11 unit is installed - tools/tech_units/r8), 'r7' (round 8: no round-8 batch stays, TX does, the round-8
    unit is installed - tools/tech_units/r7) or None."""
    stay = installed_batches() - set(batches)
    if CU.TECH_BATCH in batches or CU.TECH_BATCH not in stay:
        return None
    gen = CU.unit_round(MOD)
    # round 15 (r14-tools): no round-15 batch stays while the round-15 unit is installed -> the archived round-14 unit
    # (tools/tech_units/r14) comes back; 'r14' in a half state: a swap back interrupted after the module file
    if not (stay & set(R15_BATCHES)) and (gen == 'r15' or (gen == 'r14' and any(b in R15_BATCHES for b in batches) and
                                                           CU.tech_state(MOD)['kind'] == 'half')):
        return 'r14'
    if stay & set(R15_BATCHES):
        return None
    # round 14 (r14-tools): no round-14 batch stays while the round-14 unit is installed -> the archived round-12 unit
    # (tools/tech_units/r12) comes back; 'r12' in a half state: a swap back interrupted after the module file
    if not (stay & set(R14_BATCHES)) and (gen == 'r14' or (gen == 'r12' and any(b in R14_BATCHES for b in batches) and
                                                           CU.tech_state(MOD)['kind'] == 'half')):
        return 'r12'
    if stay & set(R14_BATCHES):
        return None
    # round 12 (r12-tools): no round-12 Act I batch stays while the round-12 unit is installed -> the archived round-11
    # unit (tools/tech_units/r11) comes back; 'r11' in a half state: a swap back interrupted after the module file
    if not (stay & set(R12_ACT1)) and (gen == 'r12' or (gen == 'r11' and any(b in R12_ACT1 for b in batches) and
                                                         CU.tech_state(MOD)['kind'] == 'half')):
        return 'r11'
    if stay & set(R12_ACT1):
        return None
    if not (stay & set(R11_BATCHES)):
        # 'r8' in a half state: a swap back that was interrupted after the module file came back
        if gen == 'r11' or (gen == 'r8' and any(b in R11_BATCHES for b in batches) and
                            CU.tech_state(MOD)['kind'] == 'half'):
            return 'r8'
    if stay & set(R8_BATCHES + R9_BATCHES):
        return None
    # 'r7' in a half state: a swap that was interrupted after the module file came back - the patch is still to apply
    return 'r7' if (gen == 'r8' or (gen == 'r7' and CU.tech_state(MOD)['kind'] == 'half')) else None


def unit_dir(target):
    """The archive folder of a swap target ('r7' / 'r8' / round 12: 'r11')."""
    return CU.R14_UNIT if target == 'r14' else CU.R12_UNIT if target == 'r12' else CU.R11_UNIT if target == 'r11' else (CU.R8_UNIT if target == 'r8' else CU.R7_UNIT)


def swap_back_needed(batches):
    """Round 8: True when this removal must put an archived tech unit back (swap_target; round 11 added 'r8')."""
    return swap_target(batches) is not None


def swap_problems(batches):
    """Round 8: [(file, [technologies])] - files that stay after removing these batches (round-8 re-home marks put
    back) and name a TECH_HZ_* the archived round-7 unit does not define. Round 11: the same against the archived
    round-8 unit when that one comes back."""
    udir = unit_dir(swap_target(batches))
    meta = CU.unit_meta(udir)
    if not meta:
        return [('tools/tech_units/%s' % os.path.basename(udir), ['no archived unit'])]
    r7 = set(CU.parse_techs(os.path.join(udir, meta['module']))[0])
    mdir = os.path.join(ASSETS, 'Modules', MODULE)
    out = []
    rr = rehome_rounds(batches)
    for f in sorted(os.listdir(mdir)) if os.path.isdir(mdir) else []:
        if not f.lower().endswith('.xml') or _batch_file(f, batches) or CU.is_tech_file(f):
            continue
        text = _read(os.path.join(mdir, f))
        if rr:
            text = unmark_rehomes(text, rr)[0]
        names = sorted(set(re.findall(r'>\s*(TECH_HZ_[A-Z0-9_]+)\s*<', _strip(text))) - r7)
        if names:
            out.append((f, names))
    return out


def dependents(batches):
    """{remaining installed file: [Types of the removed batches it names]} - an info file that stays and refers to a
    Type that goes would make the game's XML loader meet an unknown Type."""
    mdir = os.path.join(ASSETS, 'Modules', MODULE)
    if not os.path.isdir(mdir):
        return {}
    swap = swap_back_needed(batches)        # round 8: the module tech file stays by name but is replaced by round 7's
    gone = {}           # Type -> the info classes of the removed files that define it
    files = sorted(f for f in os.listdir(mdir) if f.lower().endswith('.xml'))
    for f in files:
        if _batch_file(f, batches) and not f.lower().startswith('zdepend'):
            for t in re.findall(r'<Type>\s*([A-Z0-9_]+)\s*</Type>', _strip(open(os.path.join(mdir, f), encoding='latin-1').read())):
                gone.setdefault(t, set()).add(_kind(f))
    out = {}
    # round 6: Python functions a removed batch's core patch adds (AY's hzAtlas* wrappers) and a staying batch calls
    # (<PythonCanDo>hzAtlasStoryTurn</PythonCanDo> in AV / AW / AO / AX: without the wrapper those triggers never fire)
    hb = hooks_by_batch()
    hooks = set().union(*[hb.get(b, set()) for b in batches]) - set().union(*[v for b, v in hb.items() if b not in batches])
    if not gone and not hooks:
        return out
    rr = rehome_rounds(batches)
    for f in files:
        if _batch_file(f, batches) or (swap and CU.is_tech_file(f)):
            continue
        text = open(os.path.join(mdir, f), encoding='latin-1').read()
        if rr:
            text = unmark_rehomes(text, rr)[0]  # re-home lines go back to their old technology (r7 with TX, r8 with DA)
        text = _strip(text)
        vals = set(re.findall(r'>\s*([A-Z][A-Z0-9_]+)\s*<', text))
        own = set(re.findall(r'<Type>\s*([A-Z0-9_]+)\s*</Type>', text))
        hit = sorted((vals - own) & set(gone))
        hit += sorted(set(m for m in re.findall(r'<Python[A-Za-z]*>\s*([A-Za-z_][A-Za-z0-9_]*)\s*</Python', text)) & hooks)
        if hit:
            out[f] = hit
    # round 7: a Type that the game also defines outside the removed batches stays - the removed entry was a merge
    # entry (looked up only for the Types that are really named, in the files of the same info class)
    named = set(t for ts in out.values() for t in ts if t in gone)
    if named:
        stay = defined_elsewhere(set().union(*[gone[t] for t in named]), batches)
        for f in list(out):
            out[f] = [t for t in out[f] if t not in stay]
            if not out[f]:
                del out[f]
    return out


def tech_text_dependents(batches):
    """Round 7: {removed text file: [TXT_KEY_TECH_HZ_* keys]} - texts of technologies that STAY installed (their Types
    are defined by a tech file that is not removed). Without them the tree shows raw keys."""
    mdir = os.path.join(ASSETS, 'Modules', MODULE)
    tdir = os.path.join(ASSETS, 'XML', 'GameText', 'Modules', MODULE)
    if not os.path.isdir(mdir) or not os.path.isdir(tdir):
        return {}
    staying = set()
    if swap_back_needed(batches):
        # round 8: the round-7 unit comes back - only ITS technologies stay (round 11: the round-8 unit's)
        udir = unit_dir(swap_target(batches))
        meta = CU.unit_meta(udir)
        staying = set(CU.parse_techs(os.path.join(udir, meta['module']))[0]) if meta else set()
    else:
        for f in os.listdir(mdir):
            if CU.is_tech_file(f) and not _batch_file(f, batches):
                try:
                    staying |= set(CU.parse_techs(os.path.join(mdir, f))[0])
                except ValueError:
                    pass
    if not staying:
        return {}
    keep_keys = CU.text_keys([os.path.join(tdir, f) for f in os.listdir(tdir) if f.lower().endswith('.xml') and not _batch_file(f, batches)])
    out = {}
    for f in sorted(os.listdir(tdir)):
        if f.lower().endswith('.xml') and _batch_file(f, batches):
            keys = sorted(k for k in CU.text_keys([os.path.join(tdir, f)])
                          if k.startswith('TXT_KEY_TECH_HZ_') and k not in keep_keys and
                          any(k == 'TXT_KEY_' + t or k.startswith('TXT_KEY_' + t + '_') for t in staying))
            if keys:
                out[f] = keys
    return out


# ---- exact removal of a batch's art (round 7): what only the removed batches use goes with them
GENERATED_ARTDEFS = ('Horizons_CIV4ArtDefines_Building.xml', 'Horizons_CIV4ArtDefines_Movie.xml', 'Horizons_CIV4ArtDefines_Bonus.xml')
ART_ENTRY = re.compile(r'[ \t]*<(BuildingArtInfo|MovieArtInfo|BonusArtInfo)>.*?</\1>[ \t]*\r?\n', re.S)
PACK_ART = tuple('art/' + '/'.join(p[1:]).lower() + '/' for p in PRUNE_DIRS if p[0] == 'art')


def art_refs(text):
    """(art define names, art paths below the pack's folders - lower case, '/') that an XML text refers to."""
    defs, paths = set(), set()
    text = _strip(text)
    for v in re.findall(r'>\s*([^<>]+?)\s*<', text):
        for part in v.split(','):
            part = part.strip()
            low = part.replace('\\', '/').lower()
            if part.startswith('ART_DEF_'):
                defs.add(part)
            elif low.startswith(PACK_ART) and '.' in low.rsplit('/', 1)[-1]:
                paths.add(low)
                if low.endswith('.dds'):
                    paths.add(low[:-4] + '_d.dds')      # round 8: a religion button's disabled twin goes with it
    # a natural wonder's discovery picture is looked up by name (CvWonderMovieScreen), never referenced in XML
    for t in re.findall(r'<Type>\s*(FEATURE_PLATY_HZ_[A-Z0-9_]+)\s*</Type>', text):
        defs.add('ART_DEF_MOVIE_' + t.split('_PLATY_', 1)[1])
    return defs, paths


def _read(p):
    return open(p, encoding='latin-1', newline='').read()


def remove_batches(batches, force=False):
    """Take single batches out of the installed pack again (e.g. the whole of round 3: OH OW OP OT OU OE OG) and leave
    the rest of the pack in place.  Deletes the batches' module XML and text files from the game.  The staging folders
    are not touched: to keep a later "assemble + install" from bringing the batches back, also take their codes out of
    BATCHES above.

    Round 6: refuses when a batch that stays refers to a Type of a removed batch (pass --force to remove anyway); the
    3D-model files a removed batch ships (staging/<B>/Assets/art mirrored under Assets/art) are deleted with it, AY's
    Python patches are reverted and its HzAtlas.py deleted, and a batch's core_patch.py blocks are taken out.

    Round 7: exact - the pictures only the removed batches use and their entries in the shared generated art-define
    files go too; batch TX takes the core tech patch off FIRST and only then loses its module tech file; batch TR puts
    the original game fonts back; a batch that carries the texts of technologies that stay is refused."""
    refuse_if_running('remove')
    for b in batches:
        if b not in BATCHES:
            print('  note: %s is not a batch code of the pack (BATCHES in tools/integrate.py)' % b)
    # round 9: the rounds go back in order - round 9 is built on the round-8 game (its archive holds round-8 files,
    # its batches may name round-8 Types): no round-8 batch goes while a round-9 batch is installed, not even in the
    # same command
    r9_here = installed_batches() & set(R9_BATCHES)
    if r9_here and any(b in R8_BATCHES or b in R7_BATCHES for b in batches):
        raise SystemExit('remove REFUSED: round 9 is installed (%s) - remove round 9 first:\n  python tools/integrate.py '
                         'remove %s\nthen the earlier round. Nothing was changed.'
                         % (' '.join(sorted(r9_here, key=R9_BATCHES.index)),
                            ' '.join(sorted(r9_here, key=R9_BATCHES.index))))
    # round 10: the same order (round 10 is built on the round-9 game, its archive holds round-9 files); and round 10's
    # content goes only as a whole - the generated plot-art file names the Types of every content batch, GE carries the
    # DLL's texts (GU and GK, texts and guide, may go alone)
    # round 11 (tools-B): the same order - round 11 is built on the round-10 game (its archive holds round-10 files, its
    # tech unit replaces round 8's): no round-10 (or earlier) batch goes while a round-11 batch is installed. Round 11
    # itself may go in parts (dependents() refuses a part that a staying batch names; a thread carries the texts of its
    # technologies, so threads go with the tech unit, i.e. when no round-11 batch stays); the last round-11 batch out
    # brings the round-10 files and round 8's tech unit back
    # round 12 (r12-tools): the same order - nothing of round 11 or earlier goes while a round-12 batch is installed.
    # Round 12 goes by acts (any subset; dependents() refuses a part a staying batch names); the last Act I batch out
    # brings round 11's tech unit and the DLL back, the last round-12 batch out the round-11 files
    # round 13 (tools): nothing of round 12 or earlier goes while a round-13 batch is installed; DT goes last (every
    # other round-13 batch needs it - DM excepted, harmless alone)
    # round 14 (r14-tools): nothing of round 13 or earlier goes while round 14 is installed; round 14 goes as ONE unit
    # (DECISIONS_R14 15) and takes its tech unit with it (the archived round-12 unit comes back)
    # round 15 (r14-tools): nothing of round 14 or earlier goes while round 15 is installed; round 15 goes as ONE unit
    # (DECISIONS_R15 9) and takes its tech unit with it (the archived round-14 unit comes back)
    # round 16 (r16-census): nothing of round 15 or earlier goes while round 16 is installed; round 16 goes as ONE unit
    # (no tech unit: nothing is swapped back)
    # patch 16.1 (r16-census): SL + SM go first and together, never while a grow engine (rebuilt19*) is in use (the engine is the FIRST
    # step out); afterwards the game files 16.1 replaced come back (tools/hz_p161.py back)
    # round 17 (r17-tools): nothing of round 16 or earlier (16.1 too) goes while round 17 is installed; round 17 goes
    # as ONE unit (no tech unit: nothing is swapped back)
    r17_here = r17_installed()
    if r17_here and any(b not in R17_BATCHES and b in BATCHES for b in batches):
        raise SystemExit('remove REFUSED: round 17 is installed (%d batches) - remove round 17 first:\n  python '
                         'tools/integrate.py remove %s\nthen the earlier round. Nothing was changed.'
                         % (len(r17_here), ' '.join(r17_here)))
    if r17_here and [b for b in r17_here if b not in batches] and [b for b in batches if b in R17_BATCHES]:
        raise SystemExit('remove REFUSED: round 17 goes as ONE unit - name every installed round-17 batch:\n  python '
                         'tools/integrate.py remove %s\nNothing was changed.' % ' '.join(r17_here))
    p161_here = [b for b in R161 if b in installed_batches()]
    if p161_here and [b for b in batches if b not in R161 and b not in R17_BATCHES and b in BATCHES]:
        raise SystemExit('remove REFUSED: patch 16.1 is installed (%s) - take it out first:\n  python tools/integrate.py '
                         'engine use %s\n  python tools/integrate.py remove SL SM\nthen the rest. Nothing was changed.'
                         % (' '.join(p161_here), P161M.ENGINE_BEFORE))
    if [b for b in batches if b in R161]:
        if [b for b in p161_here if b not in batches] or [b for b in R161 if b not in batches]:
            raise SystemExit('remove REFUSED: patch 16.1 goes as ONE unit - name both:\n  python tools/integrate.py '
                             'remove SL SM\nNothing was changed.')
        cur161 = SU.dll_in_use(MOD)[0]
        if cur161.startswith(P161M.GROW_PREFIX):
            raise SystemExit('remove REFUSED: the DLL in use is %s - put %s back first (python tools/integrate.py engine '
                             'use %s): with a grow engine and the define a save converts at its next load. Nothing was '
                             'changed.' % (cur161, P161M.ENGINE_BEFORE, P161M.ENGINE_BEFORE))
    r16_here = [b for b in r16_installed() if b not in R161]
    if r16_here and any(b not in R16_BATCHES and b not in R17_BATCHES and b in BATCHES for b in batches):
        raise SystemExit('remove REFUSED: round 16 is installed (%d batches) - remove round 16 first:\n  python '
                         'tools/integrate.py remove %s\nthen the earlier round. Nothing was changed.'
                         % (len(r16_here), ' '.join(r16_here)))
    if r16_here and [b for b in r16_here if b not in batches] and [b for b in batches if b in R16_BATCHES and b not in R161]:
        raise SystemExit('remove REFUSED: round 16 goes as ONE unit - name every installed round-16 batch:\n  python '
                         'tools/integrate.py remove %s\nNothing was changed.' % ' '.join(r16_here))
    r15_here = r15_installed()
    if r15_here and any(b not in R15_BATCHES and b not in R16_BATCHES and b not in R17_BATCHES and b in BATCHES
                        for b in batches):
        raise SystemExit('remove REFUSED: round 15 is installed (%d batches) - remove round 15 first:\n  python '
                         'tools/integrate.py remove %s\nthen the earlier round. Nothing was changed.'
                         % (len(r15_here), ' '.join(r15_here)))
    if r15_here and [b for b in r15_here if b not in batches] and [b for b in batches if b in R15_BATCHES]:
        raise SystemExit('remove REFUSED: round 15 goes as ONE unit (DECISIONS_R15 9) - name every installed round-15 '
                         'batch:\n  python tools/integrate.py remove %s\nNothing was changed.' % ' '.join(r15_here))
    r14_here = r14_installed()
    if r14_here and any(b not in R14_BATCHES and b not in R15_BATCHES and b not in R16_BATCHES and b not in R17_BATCHES
                        and b in BATCHES
                        for b in batches):
        raise SystemExit('remove REFUSED: round 14 is installed (%d batches) - remove round 14 first:\n  python '
                         'tools/integrate.py remove %s\nthen the earlier round. Nothing was changed.'
                         % (len(r14_here), ' '.join(r14_here)))
    if r14_here and [b for b in r14_here if b not in batches] and [b for b in batches if b in R14_BATCHES]:
        raise SystemExit('remove REFUSED: round 14 goes as ONE unit (DECISIONS_R14 15) - name every installed round-14 '
                         'batch:\n  python tools/integrate.py remove %s\nNothing was changed.' % ' '.join(r14_here))
    r13_here = r13_installed()
    if r13_here and any(b not in R13_BATCHES and b not in R14_BATCHES and b not in R15_BATCHES and b not in R16_BATCHES
                        and b not in R17_BATCHES and b in BATCHES
                        for b in batches):
        raise SystemExit('remove REFUSED: round 13 is installed (%s) - remove round 13 first:\n  python tools/integrate.py '
                         'remove %s\nthen the earlier round. Nothing was changed.' % (' '.join(r13_here), ' '.join(r13_here)))
    stay13 = [b for b in r13_here if b not in batches]
    need13 = sorted(set('%s (needs %s)' % (b, n) for b in stay13 for n in R13M.NEEDS.get(b, ()) if n in batches))
    if need13:
        raise SystemExit('remove REFUSED: round-13 batches that stay need what would go: %s. Remove them together '
                         '(order %s). Nothing was changed.' % (', '.join(need13), ' '.join(R13M.REMOVE_ORDER)))
    r12_here = r12_installed()
    if r12_here and any(b not in R12_BATCHES and b not in R13_BATCHES and b not in R14_BATCHES and b not in R15_BATCHES
                        and b not in R16_BATCHES and b not in R17_BATCHES and b in BATCHES
                        for b in batches):     # round 14 (r14-tools): its batches are later, not earlier
        raise SystemExit('remove REFUSED: round 12 is installed (%s) - remove round 12 first:\n  python tools/integrate.py '
                         'remove %s\nthen the earlier round. Nothing was changed.' % (' '.join(r12_here), ' '.join(r12_here)))
    r11_here = r11_installed()
    if r11_here and any(b in R10_BATCHES or b in R9_BATCHES or b in R8_BATCHES or b in R7_BATCHES for b in batches):
        raise SystemExit('remove REFUSED: round 11 is installed (%s) - remove round 11 first:\n  python tools/integrate.py '
                         'remove %s\nthen the earlier round. Nothing was changed.' % (' '.join(r11_here), ' '.join(r11_here)))
    r10_here = r10_installed()
    if r10_here and any(b in R9_BATCHES or b in R8_BATCHES or b in R7_BATCHES for b in batches):
        raise SystemExit('remove REFUSED: round 10 is installed (%s) - remove round 10 first:\n  python tools/integrate.py '
                         'remove %s\nthen the earlier round. Nothing was changed.' % (' '.join(r10_here), ' '.join(r10_here)))
    if [b for b in batches if b in R10_CORE]:
        stay10 = [b for b in r10_here if b not in batches]
        if stay10:
            raise SystemExit('remove REFUSED: round 10\'s content (%s) goes only as a whole - %s would stay. Remove '
                             'together:\n  python tools/integrate.py remove %s\n(GU or GK alone may go.) Nothing was '
                             'changed.' % (' '.join(R10_CORE), ' '.join(stay10), ' '.join(r10_here)))
    dep = dependents(batches)
    tdep = tech_text_dependents(batches)
    mdir = os.path.join(ASSETS, 'Modules', MODULE)
    tdir = os.path.join(ASSETS, 'XML', 'GameText', 'Modules', MODULE)
    mfiles = sorted(f for f in os.listdir(mdir) if f.lower().endswith('.xml')) if os.path.isdir(mdir) else []
    # round 8: a victory that stays keeps a threshold building (removing DV alone would let everybody win the Voyage)
    vdep = victory_problems(mdir, [f for f in mfiles if not _batch_file(f, batches)]) if mfiles else []
    # round 8: the archived round-7 unit comes back when no round-8 batch stays - everything that stays must do with it
    swap = swap_back_needed(batches)
    target = swap_target(batches)           # round 11: 'r8' (tools/tech_units/r8) or 'r7'
    sdep = swap_problems(batches) if swap else []
    if swap and CU.archive_problems(unit_dir(target)):
        sdep.append(('tools/tech_units/%s' % target, CU.archive_problems(unit_dir(target))))
    if dep or tdep or vdep or sdep:
        for f, ts in sorted(dep.items()):
            print('  %s refers to %d Types / Python functions of the removed batches: %s' % (f, len(ts), ', '.join(ts[:6]) + (' ...' if len(ts) > 6 else '')))
        for f, ks in sorted(tdep.items()):
            print('  %s carries %d texts of technologies that stay installed: %s' % (f, len(ks), ', '.join(ks[:4]) + (' ...' if len(ks) > 4 else '')))
        for p in vdep:
            print('  victories: %s' % p)
        for f, ts in sdep:
            print('  %s would name %d technologies the round-%s unit lacks: %s' % (f, len(ts), (target or 'r7')[1:],
                                                                                 ', '.join(ts[:6]) + (' ...' if len(ts) > 6 else '')))
        if not force or sdep:
            raise SystemExit('remove REFUSED: remove those batches together%s. Nothing was changed.'
                             % ('' if sdep else ' (or pass --force to accept unknown Types / raw text keys / a victory '
                                                'without conditions in the files above)'))
        print('  --force: removing anyway')
    going = [f for f in mfiles if _batch_file(f, batches)]
    # ---- what the removed batches use, read before anything is deleted
    used_defs, used_paths = set(), set()
    swap_mods = [f for f in mfiles if swap and CU.is_tech_file(f) and not _batch_file(f, batches)]
    for f in going + swap_mods:         # round 8: the round-8 module tech file is replaced - its pictures may go too
        d, p = art_refs(_read(os.path.join(mdir, f)))
        used_defs |= d
        used_paths |= p
    # ... and written down before the first deletion: a removal that is interrupted and run again still knows what
    # the files it had already deleted referred to
    if os.path.isfile(JOURNAL):
        try:
            with open(JOURNAL) as fh:
                j = json.load(fh)
            used_defs |= set(j.get('defs', []))
            used_paths |= set(j.get('paths', []))
            print('  continuing a removal that was interrupted (%s)' % ' '.join(j.get('batches', [])))
        except ValueError:
            pass
    with open(JOURNAL, 'w') as fh:
        json.dump({'batches': list(batches), 'defs': sorted(used_defs), 'paths': sorted(used_paths)}, fh)
    # ---- round 7: batch TX - the core tech patch comes off first; only then may the module tech file go
    # ---- round 8: the same before the round-8 files go when the round-7 unit comes back afterwards (swap)
    tech_going = [f for f in going if CU.is_tech_file(f)]
    if tech_going or swap:
        script = os.path.join(WEAVE_SNAP, CU.TECH_SCRIPT)
        if not os.path.isfile(script):
            script = os.path.join(CU.weave_out(), CU.TECH_SCRIPT)
        print('tech unit: taking the core patch off (before %s)' % (('%s is deleted' % ', '.join(tech_going)) if tech_going
                                                                     else 'the round-15 files go and round 14\'s unit '
                                                                     'comes back' if target == 'r14' else
                                                                     'the round-14 files go and round 12\'s unit '
                                                                     'comes back' if target == 'r12' else
                                                                     'the round-12 Act I files go and round 11\'s unit '
                                                                     'comes back' if target == 'r11' else
                                                                     'the round-11 files go and round 8\'s unit comes back'
                                                                     if target == 'r8' else
                                                                     'the round-8 files go and round 7\'s unit comes back'))
        good, lines = CU.tech_revert(MOD, script)
        for l in lines:
            print('  ' + l)
        if not good:
            raise SystemExit('remove STOPPED: the core tech file could not be put back; nothing was deleted (the module tech '
                             'file must stay while the core file names its technologies).')
        # ------------------------------------------------------------------------------------------------------
        # TOMBSTONE MODE WOULD GO HERE (not built; ENGINE_FACTS_R7_TECH section 5 and decision D2).
        # Deleting the module tech file makes every save in which a team owns or has queued a round-7 technology
        # unreadable. To keep such saves loadable, the file would not be deleted but REPLACED by a tombstone: the
        # same Types with <bDisable>1</bDisable>, <iGridX>0</iGridX>, no prerequisites (keeping Era, iCost, Advisor,
        # texts, button - like TECH_DUMMY). The core patch must still come off, exactly as above. Untested in the
        # game (test T8); ask the coordinator before building it.
        # ------------------------------------------------------------------------------------------------------
    kill_point('reverted')
    # ---- round 12 Act II: the wonders' art defines lose their models BEFORE the models are deleted (an art define
    # naming a missing model can crash the game)
    models_going = [b for b in batches if b in R12_ACT2]
    if models_going:
        import skyline_unit as SKY
        sl, sp = SKY.revert_live(MOD, models_going)
        for l in sl:
            print('  skyline: ' + l)
        if sp:
            raise SystemExit('remove STOPPED: the building art define could not be switched back (%s) - nothing was '
                             'deleted' % '; '.join(sp))
    n = 0
    doomed = [os.path.join(d, f) for d in (mdir, tdir) if os.path.isdir(d) for f in sorted(os.listdir(d)) if _batch_file(f, batches)]
    # the module tech file goes out LAST: while files that name its technologies are still there, so is it
    for p in sorted(doomed, key=lambda p: 1 if CU.is_tech_file(os.path.basename(p)) else 0):
        os.remove(p)
        n += 1
        print('  removed %s' % os.path.relpath(p, MOD))
        if n == 3:
            kill_point('removing')
    # ---- round 7: with batch TX go the re-homes of the pack's own earlier buildings (marked PrereqTech lines)
    # ---- round 8: with batch DA go round 8's (marked "hz-rehome r8")
    rr = rehome_rounds(batches)
    if rr and os.path.isdir(mdir):
        nre = 0
        for f in sorted(os.listdir(mdir)):
            p = os.path.join(mdir, f)
            if not f.lower().endswith('.xml'):
                continue
            text = _read(p)
            new, k = unmark_rehomes(text, rr)
            if k:
                with open(p + TMP, 'w', encoding='latin-1', newline='') as fh:
                    fh.write(new)
                os.replace(p + TMP, p)
                nre += k
                print('  %s: %d re-homed lines put back to their old technology' % (f, k))
        if nre:
            print('  %d re-homes of earlier batches undone' % nre)
    # ---- round 7: the shared generated art-define files lose the entries only the removed batches used, and the
    # pictures only they used are deleted (what anything that stays refers to is kept)
    stay_defs, stay_paths = set(), set()
    others = [os.path.join(mdir, f) for f in mfiles if not _batch_file(f, batches) and f not in GENERATED_ARTDEFS]
    if swap_mods:
        # round 8: what stays of the tech unit is the ARCHIVED round-7 module file, not the installed round-8 one
        # (round 11: the archived round-8 module file)
        meta = CU.unit_meta(unit_dir(target))
        others = [p for p in others if os.path.basename(p) not in swap_mods] + [os.path.join(unit_dir(target), meta['module'])]
    fb = os.path.join(ASSETS, 'Modules', 'FutureBuildings')
    if os.path.isdir(fb):
        others += [os.path.join(fb, f) for f in sorted(os.listdir(fb)) if f.lower().endswith('.xml')]
    for p in others:
        d, pa = art_refs(_read(p))
        stay_defs |= d
        stay_paths |= pa
    # texts and the pack's own Python that stay may name a picture too (any art path, wherever it stands)
    loose = [os.path.join(tdir, f) for f in sorted(os.listdir(tdir)) if f.lower().endswith('.xml')] if os.path.isdir(tdir) else []
    loose += [os.path.join(ASSETS, *rel.split('/')) for rel, b in PACK_FILES.items() if b not in batches]
    for p in loose:
        if os.path.isfile(p):
            for v in re.findall(r'(?i)art[/\\][A-Za-z0-9_/\\ .-]+?\.(?:dds|nif|kfm|tga)', _read(p)):
                stay_paths.add(v.replace('\\', '/').lower())
    ne = 0
    # round 8: a generated entry no file names (an orphan: the batch's XML names another define) still belongs to the
    # batch whose art table requested its picture - it goes with that batch, so that the files are as before it came
    own_pics = set()
    for b in batches:
        for row in open(os.path.join(S, 'staging', b, 'art_%s.tsv' % b), encoding='utf-8-sig').read().splitlines()[1:] \
                if os.path.isfile(os.path.join(S, 'staging', b, 'art_%s.tsv' % b)) else []:
            k = row.split('\t')[0].strip().lower()
            if k:
                own_pics.add(k)
    for g in GENERATED_ARTDEFS:
        p = os.path.join(mdir, g)
        if not os.path.isfile(p):
            continue
        text = _read(p)
        out, pos, dropped = [], 0, 0
        for m in ART_ENTRY.finditer(text):
            t = re.search(r'<Type>\s*([A-Z0-9_]+)\s*</Type>', m.group(0))
            pics = [x.rsplit('/', 1)[-1][:-4] for x in art_refs(m.group(0))[1] if not x.endswith('_d.dds')]
            orphan = t and t.group(1) not in stay_defs and t.group(1) not in used_defs and pics and \
                all(x in own_pics for x in pics)
            if t and ((t.group(1) in used_defs and t.group(1) not in stay_defs) or orphan):
                out.append(text[pos:m.start()])
                pos = m.end()
                dropped += 1
                used_paths |= art_refs(m.group(0))[1]
        out.append(text[pos:])
        new = ''.join(out)
        if dropped:
            with open(p + TMP, 'w', encoding='latin-1', newline='') as f:
                f.write(new)
            os.replace(p + TMP, p)
            ne += dropped
            print('  %s: %d entries of the removed batches taken out' % (g, dropped))
        stay_paths |= art_refs(new)[1]
    npic = 0
    art_root = os.path.normcase(os.path.join(ASSETS, 'art'))
    model_root = 'art/terrain/%s/' % MODULE.lower()
    for low in sorted(used_paths - stay_paths):
        p = os.path.join(ASSETS, *low.split('/'))
        if os.path.isfile(p):
            os.remove(p)
            npic += 1
        d = os.path.dirname(p)
        if low.endswith('.nif') and low.startswith(model_root) and low.count('/') == 4 and os.path.isdir(d) and \
                not any(s.startswith(low.rsplit('/', 1)[0] + '/') for s in stay_paths):
            # a model's own folder: its textures are named inside the .nif, not in any XML - they go with it
            for f in os.listdir(d):
                if os.path.isfile(os.path.join(d, f)):
                    os.remove(os.path.join(d, f))
                    npic += 1
        while os.path.normcase(d).startswith(art_root + os.sep) and os.path.isdir(d) and not os.listdir(d):
            os.rmdir(d)
            d = os.path.dirname(d)
    if npic:
        print('  removed %d pictures and models that only the removed batches used' % npic)
    # round 6: the batches' own art files (3D models, their textures and buttons) and the empty folders they leave
    na = 0
    for b in batches:
        src = os.path.join(S, 'staging', b, 'Assets', 'art')
        for base, dirs, files in art_walk(b, src):
            for f in files:
                p = os.path.join(ASSETS, 'art', os.path.relpath(os.path.join(base, f), src))
                if os.path.isfile(p):
                    os.remove(p)
                    na += 1
                d = os.path.dirname(p)
                while os.path.normcase(d).startswith(art_root + os.sep) and os.path.isdir(d) and not os.listdir(d):
                    os.rmdir(d)
                    d = os.path.dirname(d)
    if na:
        print('  removed %d art files shipped by the batches (Assets/art)' % na)
    # round 6 / 7: Python patches and pack-owned files
    for b, s in core_scripts(batches):
        print('core patch %s (%s): revert' % (b, os.path.basename(s)))
        rc, out = run_patch(s, ['revert'])
        if rc != 0:
            print('  %s revert reported a problem (exit %d) - see above' % (os.path.basename(s), rc))
    for rel, b in sorted(PACK_FILES.items()):
        p = os.path.join(ASSETS, *rel.split('/'))
        for q in (p, p + 'c', p + 'o'):         # with the compiled copies the game may have left beside it
            if b in batches and os.path.isfile(q):
                os.remove(q)
                print('  removed %s' % os.path.relpath(q, MOD))
    cp = [b for b in batches if os.path.exists(os.path.join(S, 'staging', b, 'core_patch_%s.tsv' % b))]
    if cp:
        print('core patch tables: revert %s' % ' '.join(cp))
        run_patch(CORE_PATCH, ['revert'] + cp)
    # round 13: DM's map script goes back to the one before round 13 (kept at install), verified byte for byte
    map13_bad = []
    if R13M.MAP_BATCH in batches:
        ok_, lines_ = r13_map_back()
        for l in lines_:
            print(l)
        if not ok_:
            map13_bad = lines_
    # patch 16.1: the game files it replaced come back byte for byte (the map script v4 among them)
    p161_bad = []
    if [b for b in batches if b in R161]:
        ok_, lines_ = P161M.back(MOD)
        for l in lines_:
            print(l)
        if not ok_:
            p161_bad = lines_
    # round 7: the game fonts go back to the originals with the map resources
    # round 8: when the batches with religion / corporation / property cells go and none stays, the fonts are the
    # ARCHIVED round-7 textures again (or the originals, should TR go too); when some stay, they are built again from
    # the originals with the cells of what stays
    fcode_left = [f for f in (os.listdir(mdir) if os.path.isdir(mdir) else []) if any(f.lower().endswith(k[0]) for k in CU.FONT_KINDS)
                  and CU.code_rows([os.path.join(mdir, f)])]
    fcode_gone = any(any(g.lower().endswith(k[0]) for k in CU.FONT_KINDS) for g in going)
    has_bak = any(os.path.isfile(p + BAK) for fn, p in CU.font_paths(MOD))
    # round 9: a removed batch with its own resource art defines (BR: glyph cells in row 13) - the fonts are built
    # again for what stays; when the last round-9 batch goes and the round-8 fonts are archived, they come back from
    # the archive below instead (byte for byte)
    bonus_gone = any(g.lower().endswith('_civ4artdefines_bonus.xml') and CU.FONT_BATCH not in batches for g in going)
    # (a removal that was interrupted and is run again finds no round-9 file installed: the command decides)
    r9_all_gone = any(b in R9_BATCHES for b in batches) and not (installed_batches() & set(R9_BATCHES))
    r8_fonts_kept = r9_all_gone and any(is_font(r) for r in r8_state())
    if r8_fonts_kept:
        print('game fonts: the round-8 textures come back from the round-8 state archive (below)')
    elif CU.FONT_BATCH in batches and has_bak and not fcode_left:
        print('game fonts: the originals come back with batch %s' % CU.FONT_BATCH)
        good, lines = CU.font_restore(MOD)
        for l in lines:
            print('  ' + l)
    elif (fcode_gone or bonus_gone or CU.FONT_BATCH in batches) and has_bak:
        if not fcode_left and CU.unit_meta(CU.R7_FONTS) and not (bonus_gone and not fcode_gone):
            print('game fonts: the archived round-7 textures come back (no religion / corporation / property cell stays)')
            good, lines = CU.font_put_r7(MOD)
        else:
            import tempfile
            tmpf = tempfile.mkdtemp(prefix='hz_font_')
            try:
                orig = CU.font_originals(MOD, tmpf)
                bdefs = [os.path.join(mdir, f) for f in os.listdir(mdir) if f.lower().endswith('_civ4artdefines_bonus.xml')]
                cells, l1, p1 = CU.font_plan(bdefs, orig) if bdefs else ({}, [], [])
                ccells, l2, p2 = CU.font_plan_codes([os.path.join(mdir, f) for f in fcode_left], orig, standin=True)
                lines = ['game fonts built again for what stays: %d resource cells, %d code cells' % (len(cells), len(ccells))]
                lines += CU.font_install(MOD, CU.font_build_all(orig, cells, ccells))
                good = True
            finally:
                shutil.rmtree(tmpf, ignore_errors=True)
        for l in lines:
            print('  ' + l)
    # ---- round 10: the last round-10 batch is gone (the command decides, also when an interrupted removal is run
    # again) - the round-9 files the round-10 install replaced come back, then the DLL that was in use before round 10
    # ---- round 11: the last round-11 batch is gone - the round-10 files the round-11 install replaced come back
    # ---- round 12: the last Act I batch is gone - the DLL in use before Act I comes back (the tech unit swaps below);
    # the last round-12 batch is gone - the round-11 files the round-12 installs replaced come back
    r12a1_all_gone = any(b in R12_ACT1 for b in batches) and not (installed_batches() & set(R12_ACT1))
    if r12a1_all_gone and r12_engine_state():
        kill_point('engine_off')
        for l in r12_engine_off():
            print('  ' + l if not l.startswith(('engine unit', '!!!')) else l)
    r12_all_gone = any(b in R12_BATCHES for b in batches) and not r12_installed()
    if r12a1_all_gone and not r12_all_gone and r11_state():
        rl = restore_r11_files_of_act1()
        if rl:
            print('round-11 state: round-11 batch files that Act I had replaced put back (%s; Acts II / III stay)' % R11_STATE)
            for l in rl:
                print('  ' + l)
    if r12_all_gone and r11_state():
        print('round-11 state: files of the round-11 game put back (%s)' % R11_STATE)
        for l in restore_r11_state():
            print('  ' + l)
    r11_all_gone = any(b in R11_BATCHES for b in batches) and not r11_installed()
    if r11_all_gone and r10_state():
        print('round-10 state: files of the round-10 game put back (%s)' % R10_STATE)
        for l in restore_r10_state():
            print('  ' + l)
    r10_all_gone = any(b in R10_BATCHES for b in batches) and not r10_installed()
    if r10_all_gone and r9_state():
        print('round-9 state: files of the round-9 game put back (%s)' % R9_STATE)
        for l in restore_r9_state():
            print('  ' + l)
    if r10_all_gone and SU.engine_state(MOD):
        kill_point('engine_off')
        for l in r10_engine_off():
            print('  ' + l if not l.startswith(('engine unit', '!!!')) else l)
    # ---- round 9: the last round-9 batch is gone - the round-8 files the round-9 install replaced come back
    if r9_all_gone and r8_state():
        print('round-8 state: files of the round-8 game put back (%s)' % R8_STATE)
        for l in restore_r8_state():
            print('  ' + l)
    # ---- round 8: the files of earlier rounds that the round-8 install replaced come back as round 7 had them
    if swap and target == 'r7' and r7_state():
        print('round-7 state: files of earlier rounds put back (%s)' % R7_STATE)
        for l in restore_r7_state():
            print('  ' + l)
    elif not (installed_batches() & set(R8_BATCHES)) and CU.TECH_BATCH in batches and os.path.isdir(R7_STATE):
        shutil.rmtree(R7_STATE, ignore_errors=True)         # round 7 went too: the archive has nothing left to restore
    # ---- round 8: no round-8 batch is left, TX stays - the archived round-7 tech unit comes back (module file, then
    # its patch; the core file is compared with the archive). The round-8 files that named round-8 technologies are gone.
    # ---- round 11: no round-11 batch is left - the archived round-8 unit (tools/tech_units/r8) comes back the same way
    if swap:
        udir = unit_dir(target)
        meta = CU.unit_meta(udir)
        print('tech unit: the archived round-%s unit comes back (%s)' % (target[1:], udir))
        good, lines = CU.swap_unit(MOD, CU.tech_sources(udir), meta.get('core_sha'), meta.get('placeholder_installed'))
        for l in lines:
            print('  ' + l)
        if not good:
            gone_r = '15' if target == 'r14' else '14' if target == 'r12' else '12' if target == 'r11' else ('11' if target == 'r8' else '8')
            raise SystemExit('remove STOPPED at the tech unit swap (see above): the round-%s files are gone, the game has the '
                             'round-%s module tech file WITHOUT a patch (half state: the game loads). Fix the cause and run '
                             'the same remove command again - it continues from here.' % (gone_r, gone_r))
    st = CU.tech_state(MOD)
    if st['kind'] not in ('absent', 'installed'):
        print('  !!! tech unit: ' + st['lines'][0])
    unknown = CU.unknown_techs(mdir)
    if unknown:
        print('  !!! %d technologies named by the files that stay are now undefined: %s' % (len(unknown), ', '.join(sorted(unknown)[:6])))
    print('removed %d files of batches %s%s (start a new game afterwards)' % (
        n, ' '.join(batches), (', %d art-define entries, %d pictures' % (ne, npic)) if ne or npic else ''))
    if tech_going:
        print(SAVE_NOTE)
    if (swap and target == 'r7') or any(b in R8_BATCHES for b in batches):
        print(SAVE_NOTE_R8)
    if any(b in R11_BATCHES for b in batches):
        print(SAVE_NOTE_R11)
    if any(b in R12_ACT1 for b in batches):
        print(SAVE_NOTE_R12)
    if any(b in R13_BATCHES and b != R13M.MAP_BATCH for b in batches):
        print(SAVE_NOTE_R13)
    if any(b in R16_BATCHES and b not in R161 for b in batches):
        print(SAVE_NOTE_R16)
    if any(b in R161 for b in batches):
        print(SAVE_NOTE_P161)
    if any(b in R17_BATCHES for b in batches):
        print(SAVE_NOTE_R17)
    if any(b in R15_BATCHES for b in batches):
        print(SAVE_NOTE_R15)
    if any(b in R14_BATCHES for b in batches):
        print(SAVE_NOTE_R14)
    if any(b in R9_BATCHES for b in batches):
        print(SAVE_NOTE_R9)
    if any(b in R10_CORE for b in batches):
        print(SAVE_NOTE_R10)
    if os.path.isfile(JOURNAL):
        os.remove(JOURNAL)
    if map13_bad:
        print('  !!! the map script is not back (see above) - run the same remove command again after fixing it')
        raise SystemExit(1)
    if p161_bad:
        print('  !!! the files patch 16.1 replaced are not all back (see above) - run the same remove command again '
              'after fixing it')
        raise SystemExit(1)
    if r10_all_gone:
        left = [l for l in r10_problems_after_removal()]
        for l in left:
            print('  !!! ' + l)
        if left:
            raise SystemExit(1)
    if r11_all_gone:
        # round 11: the archived round-8 unit must be whole in the game again, and no round-10 file left in the archive
        left = []
        if CU.unit_round(MOD) != 'r8' or CU.tech_state(MOD)['kind'] != 'installed':
            left.append('the tech unit is %s / %s, not the archived round-8 unit, whole' % (CU.unit_round(MOD),
                                                                                         CU.tech_state(MOD)['kind']))
        if r10_state():
            left.append('the round-10 state archive %s still holds files (see the !!! lines above)' % R10_STATE)
        for l in left:
            print('  !!! ' + l)
        if left:
            raise SystemExit(1)
    if any(b in R15_BATCHES for b in batches) and not r15_installed():
        # round 15: the archived round-14 unit whole in the game again
        if CU.unit_round(MOD) != 'r14' or CU.tech_state(MOD)['kind'] != 'installed':
            print('  !!! the tech unit is %s / %s, not the archived round-14 unit, whole' % (CU.unit_round(MOD),
                                                                                         CU.tech_state(MOD)['kind']))
            raise SystemExit(1)
    if any(b in R14_BATCHES for b in batches) and not r14_installed():
        # round 14: the archived round-12 unit whole in the game again
        if CU.unit_round(MOD) != 'r12' or CU.tech_state(MOD)['kind'] != 'installed':
            print('  !!! the tech unit is %s / %s, not the archived round-12 unit, whole' % (CU.unit_round(MOD),
                                                                                         CU.tech_state(MOD)['kind']))
            raise SystemExit(1)
    if r12a1_all_gone or r12_all_gone:
        # round 12: the archived round-11 unit whole again, the Act I engine record gone, no round-11 file left in the
        # archive, no Act II model left in the shared art define
        left = []
        if r12a1_all_gone and (CU.unit_round(MOD) != 'r11' or CU.tech_state(MOD)['kind'] != 'installed'):
            left.append('the tech unit is %s / %s, not the archived round-11 unit, whole' % (CU.unit_round(MOD),
                                                                                          CU.tech_state(MOD)['kind']))
        if r12a1_all_gone and r12_engine_state():
            left.append('the round-12 engine record %s is still there: the DLL was not put back' % R12_ENGINE)
        if r12_all_gone and r11_state():
            left.append('the round-11 state archive %s still holds files (see the !!! lines above)' % R11_STATE)
        for l in left:
            print('  !!! ' + l)
        if left:
            raise SystemExit(1)


def r10_problems_after_removal():
    """After the last round-10 batch went: nothing of round 10 may be left in the core files (each script's check says
    'can apply' again) and the engine record must be gone."""
    out = []
    if SU.engine_state(MOD):
        out.append('the round-10 engine record is still there (%s): the DLL was not put back' % SU.engine_state_path(MOD))
    p = os.path.join(MOD, *SU.LSYS_REL.split('/'))
    if os.path.isfile(p) and SU.LSYS_MARK in open(p, 'rb').read():
        out.append('%s is still the generated round-10 file' % SU.LSYS_REL)
    op = os.path.join(MOD, *SU.OPTION_REL.split('/'))
    if os.path.isfile(op) and b'horizons-strata' in open(op, 'rb').read():
        out.append('%s still holds the round-10 option' % SU.OPTION_REL)
    sp = os.path.join(MOD, *SU.SCHEMA_REL.split('/'))
    if os.path.isfile(sp) and b'horizons-strata' in open(sp, 'rb').read():
        out.append('%s still holds the layer tags' % SU.SCHEMA_REL)
    return out


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else ''
    if cmd == 'remove' and len(sys.argv) > 2:
        remove_batches([a.upper() for a in sys.argv[2:] if not a.startswith('--')], force='--force' in sys.argv)
    elif cmd == 'gather':
        gather()
    elif cmd == 'retrofit':
        retrofit()
    elif cmd == 'fonts':
        sys.exit(1 if fonts() else 0)
    elif cmd == 'check':
        sys.exit(check())
    elif cmd == 'install':
        install()
    elif cmd == 'uninstall':
        uninstall()
    elif cmd == 'artcheck':
        sys.exit(1 if artcheck() else 0)
    elif cmd == 'engine':
        sys.exit(engine_cmd([a for a in sys.argv[2:] if not a.startswith('--')]))
    elif cmd == 'coordtest':
        coordinator_fix(apply=False)
    elif cmd == 'mlftest':
        t = open(os.path.join(ASSETS, 'Modules', 'MLF_CIV4ModularLoadingControls.xml'), 'rb').read().decode('iso-8859-1')
        new, ch = mlf_text_with_module(t)
        print(ch)
        i = new.index('Horizons')
        print(new[i - 400:i + 200])
    else:
        print(__doc__)
