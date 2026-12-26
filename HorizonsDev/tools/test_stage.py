# -*- coding: utf-8 -*-
"""Temporary test install of staged batches, BEFORE their artwork exists, for functional runs in the real game.

    python tools/test_stage.py install OH OW OP OT OU OE OG     copy the batches' module XML and text into the game,
                                                                 with stand-in pictures for everything not painted yet
    python tools/test_stage.py remove                            take out exactly what "install" put in
    python tools/test_stage.py status                            what the current test install holds

    round 7:  python tools/test_stage.py install TX TV TI TR TL ... [--weave <dir>] [--tech-unit] [--force]

Stand-ins: one generated art-define file gives every referenced ART_DEF_BUILDING_HZ_* / ART_DEF_BONUS_HZ_* /
ART_DEF_MOVIE_HZ_* that neither the installed pack nor the batches define an existing Horizons picture; every button,
event picture or splash path under the Horizons art folders that does not exist yet is created as a copy of an
existing one (round 7: technology, civic and resource buttons are such paths).
Everything written is listed in tools/test_stage_manifest.json, so "remove" restores the game folder exactly (files
that existed before are never overwritten: the install refuses instead).  The real install (assemble.py +
integrate.py) must only run after "remove".

Round 6 (3D models, natural wonders, Python):
  * a batch's finished art in staging/<batch>/Assets/art/... is copied to the same place under Assets/art; "remove"
    deletes those files and the folders they leave empty;
  * a batch with *_CIV4FeatureInfos.xml but no feature art define staged gets one first from art3d/pack_models.py
    --only <batch>; the discovery pictures ART_DEF_MOVIE_HZ_NW_* get stand-ins;
  * the batches' pack-owned Python files (integrate.PACK_FILES) are copied and their core patches applied: every
    staging/<B>/_work/apply_core_patch_*.py that takes --root (AY, TX), and tools/core_patch.py for batches with a
    core_patch_<B>.tsv.

Round 7 "Tapestry" (tools engineer, 2026-11-14) - details in tools/R7_TOOLS.md, section "Install":
  * THE TECH UNIT (batch TX, or --tech-unit without any batch): the module tech file and the patch of the core tech
    file are taken from ONE folder, the weave output (content/r7/weave/out; --weave <dir> or HZ_WEAVE_OUT for a
    probe), and installed as one unit: first the whole cycle is played on a scratch copy (tools/core_units.py
    tech_preflight: the script must apply, be idempotent, revert byte for byte, and every prerequisite name must
    resolve - an unknown name is a crash at game start); then the module file is copied; then the patch is applied.
    "remove" reverts the patch first, then deletes the module file.  A tech file is never copied outside this unit.
  * a batch that names a TECH_HZ_* which neither the game nor the unit being installed defines is REFUSED (--force
    installs anyway: such a building needs no technology, such a civic is free from turn 0, a tech list raises an
    XML error box).
  * THE FONT UNIT (batch TR, or any batch with a *_CIV4ArtDefines_Bonus.xml that names empty glyph cells): both game
    font textures get the new glyph cells (the resource's painted glyph or reduced icon, a coloured disc while there
    is no picture) - made from the ORIGINAL textures by content/r7/bonus_probe/font_patch.py.
  * every file a patch or a unit may change (all of Assets/Python, Assets/XML/Technologies, Assets/res/Fonts) is
    hashed and copied to tools/test_stage_manifest.files/ BEFORE anything runs.  "remove" runs the reverts, then
    compares every changed file with its hash from before and puts the kept copy back if a single byte differs; the
    core tech file and the two fonts are always compared.  A file somebody else changed during the test is saved to
    tools/test_stage_conflict_<time>/ before it is put back.
  * the manifest is written BEFORE the first file is copied (with every planned file) and again after each step, so
    "remove" also cleans up after an install that was killed half way.
  * HZ_MOD_ROOT=<folder> works on a copy of the mod instead of the game (manifest then in <folder>), for proofs.

Round 10 "Strata" (r10-tools, 2026-11-16/17) - details in tools/R10_TOOLS.md:
    python tools/test_stage.py install GX GW GS GL GO GE GU GK --dll rebuilt8-rc2
  * a stage with any round-10 batch needs --dll <a rebuilt8 variant> (engine/dll/<name>, or content/r10/engine/dll/<name>,
    copied into engine/dll first); the DLL is switched through engine/dllswap.py's code FIRST (after the manifest), and
    "remove" switches back to what was in use and checks the DLL and its .pdb byte for byte against the copies taken at
    install (a different DLL in use before the stage comes back too);
  * the plot-art file is generated for the stage (tools/strata_unit.generate_lsystem, against the ORIGINAL live file)
    into tools/test_stage_manifest.files/strata; tools/apply_core_patch_r10.py installs it with the option entry and the
    Assets Python lines, GX's and GU's staged scripts do the schema and the three core text lines;
  * every core file round 10 changes in place (strata_unit.CORE_FILES), their backups and the DLL / .pdb are watched
    like Assets/Python: copied before, compared and put back by "remove";
  * round 10 needs round 9 installed in the game.

Round 11 "Grandeur" (tools-B, 2026-11-28) - tools/R11_TOOLS.md, tools/INSTALL_PLAN_R11.md:
    python tools/test_stage.py install <any staged round-11 batches>        (no --dll: the engine stays as installed)
  * any round-11 batch (or --r11) takes the round-11 tech unit (content/r11/weave/out) and SWAPS it for the installed
    round-8 unit (the round-8 module file is kept and put back last by "remove", the core file is watched; "remove" also
    compares both with the archived round-8 unit in tools/tech_units/r8);
  * REFUSED without a final technology plan (content/r11/TECH_PLAN_R11.final; HZ_R11_PLAN_PROVISIONAL=1 on a sandbox
    only), without rounds 9 and 10 in the game, for a dropped code, and when a staged round-11 file names a shared Type
    (tradition, capstone, new civic category) that neither the stage nor the game defines (--force: warn only);
  * any subset of the staged round-11 batches may be staged; the painted pictures of the staged round-11 batches are
    packed as the art build packs them (art/build_art.py pack_subset), stand-ins where none is painted.

Round 12 "Worldwright" (r12-tools, 2026-12-01) - tools/R12_TOOLS.md:
    python tools/test_stage.py install VK JK
  * a model batch (staging/<B>/_work/models_<B>.tsv: VK, VL, VM) copies its models and SWAPS the pack's shared
    Horizons_CIV4ArtDefines_Building.xml for the bytes `art/build_art.py pack --skyline=<B>` writes
    (tools/skyline_unit.py); "remove" puts it back first, verified byte for byte, before the models go;
  * batch JK: its pack files (tools/hz_r12.PACK_FILES, staged under staging/JK/Assets/...) and its tools-side core
    patch tools/apply_core_patch_jk.py (CvMainInterface.py blocks, one init.xml line); Assets/Config is watched;
  * a watched file that differs from its kept copy only by the city governor's blocks is left as it is (the governor
    was installed or removed during the stage).

Round 13 "Deep Time" (tools, 2026-12-05) - tools/R13_TOOLS.md:
    python tools/test_stage.py install DT DM          (any round-13 batch: DT is required on the stage - hz_r13.NEEDS)
  * pack files of tools/hz_r13.PACK_FILES (HzDeepTime.py, HzDeepTimeData.py, HzDeepTimeRules.py) and DT's tools-side
    core patch tools/apply_core_patch_dt.py (init.xml events line, CvRandomEventInterface wrappers, the World tab in
    HzHistory.py) - the watched-folder machinery as JK's;
  * batch DM: the map script PrivateMaps/C2C_Sol.py is kept (copy + sha1) and replaced by HZ/mapfix/v4/C2C_Sol.py;
    "remove" puts the kept file back FIRST, verified byte for byte (nothing else is removed while that fails);
  * round 13 needs round 12 in the game.

Round 14 "Cavalcade" (r14-tools, 2026-12-06) - content/r14/INSTALL_R14.md:
    python tools/test_stage.py install <the 41 codes of tools/hz_r14.UNIT>     (or: install --r14-unit)
  * ONE unit (DECISIONS_R14 15): a stage with any round-14 batch must name all 41 (--r14-unit names them); refused while
    the mirror HZ/staging/<B> differs from content/r14/staging/<B> (content/r14/tools/sync_staging_r14.py sync) and
    without the WHOLE round 13 installed;
  * the round-14 tech unit (content/r14/weave/out: round 12's 540 technologies unchanged + round 14's 112) is SWAPPED in
    for the installed round-12 unit as round 12's stage swapped round 11's - "remove" puts the installed module file and
    core file back and compares them with the archive tools/tech_units/r12 (tools/archive_r12_unit_r14.py);
  * the painted pictures of the 41 batches are packed as the art build packs them (art/build_art.py pack_subset);
    no Python, no core patch, no DLL, no map.

Round 15 "The Long Voyages" (r14-tools) - content/r15/INSTALL_R15.md:
    python tools/test_stage.py install --r15-unit          (= install LV LO LT LH LW LK LS LP)
  * ONE unit (DECISIONS_R15 9): any round-15 batch needs all eight; refused while the mirror HZ/staging/<B> differs
    from content/r15/staging/<B> (content/r15/tools/sync_staging_r15.py), without the WHOLE round 14 installed, or
    without the archive tools/tech_units/r14 (tools/archive_r14_unit_r15.py);
  * the round-15 tech unit (content/r15/weave/out) is SWAPPED in for the installed round-14 unit; remove puts the
    module file and the core file back and compares them with tools/tech_units/r14;
  * Python: HzVoyages.py, HzVoyagesData.py (LV), HzVoyagesScreen.py (LO) and LV's "voyages" blocks in
    CvRandomEventInterface.py and Config/init.xml (tools/apply_core_patch_lv.py) - watched files, put back on remove;
  * pictures as the art build packs them, LO's screen plate too (Art/Interface/Screens/Horizons).

Round 16 "sunward" (r16-census) - content/r16/INSTALL_R16.md:
    python tools/test_stage.py install --r16-unit          (= install SW SU ST MF DY SF)
  * ONE unit: any round-16 batch needs all six; refused while the mirror HZ/staging/<B> differs from
    content/r16/staging/<B> (content/r16/tools/sync_staging_r16.py) or without the WHOLE round 15 installed;
  * no tech unit (round 16 has no technology; DY's zDepend_Horizons_DY_CIV4TechInfos.xml is an ordinary batch file);
  * Python: HzSunward.py, HzSunwardData.py (SW), HzSunwardScreen.py (SU) and SW's "sunward" blocks in
    CvRandomEventInterface.py and Config/init.xml (tools/apply_core_patch_sw.py) - watched files, put back on remove;
  * MF's model files (staging/MF/Assets/art) and the pictures as the art build packs them.

Round 17 "Mosaic" (r17-tools) - content/r17/INSTALL_R17.md:
    python tools/test_stage.py install --r17-unit          (= install FP FQ FH FL FM FR FI FT FU FO FS FG)
  * ONE unit: any round-17 batch needs all twelve; refused while the mirror HZ/staging/<B> differs from
    content/r17/staging/<B> (content/r17/tools/_stageb/sync_staging_r17.py) or without the WHOLE round 16 installed;
  * buildings only: module and text files, each batch's own button art defines, FG's guide pages and hints; the
    buttons and splashes as the art build packs them (movie defines of World and National Wonders); no tech unit,
    no Python, no core patch.

Stage CF (round 13 tools, 2026-12-05, decision 35) - tools/R13_TOOLS.md section J:
    python tools/test_stage.py install CF                (alone, or with other codes: install DT DM FD YA DX CF)
  * not a staged batch: the GAME's installed GameText files that hold one of the names of tools/colon_fix_table.tsv
    get those names reworded (colon -> dash, the table's new text; nothing else in the file changes); every original
    is kept and put back FIRST by "remove", verified by sha1 + sha256 - the machinery of Stage G1 below.
    REFUSED when a name in the game is neither its old nor its new text, or when the game already has every new one.

Stage G1 (r12-bench3, 2026-12-02) - tools/R12_TOOLS.md section L:
    python tools/test_stage.py install KS --dll rebuilt15 --over-installed
  * OPT-IN: a stage of a batch that is INSTALLED may replace that batch's OWN installed files with the staged bytes
    (e.g. new models for a test). A file counts as the batch's own only when (a) the batch is named on the command line
    and installed, (b) the install record final/Assets holds the same path, (c) the game's bytes equal final's (it IS
    the installed file), and (d) it is the batch's module / text file (integrate._batch_file) or one of the files the
    batch stages under staging/<B>/Assets/art. Any other existing file still refuses the install, nothing changed;
    without the switch the refusal is exactly as before.
  * every original is kept (bytes, sha1, sha256) in test_stage_manifest.files/over/ and listed in the manifest
    ('over') BEFORE the first file is replaced; "remove" puts each one back FIRST and verifies sha1 + sha256 (nothing
    else is removed while one fails; run "remove" again); "status" lists the swapped files. Files of the batch that are
    not in the game yet are created as always.
"""
import hashlib, io, json, os, re, shutil, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
S = os.path.dirname(HERE)
SANDBOX = os.environ.get('HZ_MOD_ROOT')
MOD = SANDBOX or os.path.dirname(S)
A = os.path.join(MOD, 'Assets')
MDIR = os.path.join(A, 'Modules', 'Horizons')
TDIR = os.path.join(A, 'XML', 'GameText', 'Modules', 'Horizons')
MAN = os.path.join(MOD, 'test_stage_manifest.json') if SANDBOX else os.path.join(HERE, 'test_stage_manifest.json')
KEEP = MAN[:-len('.json')] + '.files'
CORE_PATCH = os.path.join(HERE, 'core_patch.py')
PACK_MODELS = os.path.join(S, 'art3d', 'pack_models.py')
BAK = '.pre-horizons.bak'
TMP = '.hz-tmp'
# every file a core patch or a core unit may change lives below one of these (hashed and copied before anything runs)
WATCH_DIRS = (('Python',), ('XML', 'Technologies'), ('res', 'Fonts'))
PIC_DIRS = ('interface/buttons', 'event_images', 'movies', 'leaderheads', 'interface/teamcolor',
            'interface/screens')        # round 15: LO's screen plate
sys.path.insert(0, HERE)
import core_units as CU     # noqa: E402  (round 7: the tech unit and the font unit)
import strata_unit as SU    # noqa: E402  (round 10: the engine unit, the plot-art file, the core files)
import skyline_unit as SKY  # noqa: E402  (round 12 Act II: wonder models in the shared building art-define file)
import hz_r12 as R12        # noqa: E402  (round 12: registry, pack files, tools-side core patches)
import hz_r13 as R13        # noqa: E402  (round 13: registry, pack files, DT's core patch, DM's map script)
import importlib.util as _ilu15     # noqa: E402  (round 15: registry, pack files, LV's core patch, init.xml watched;
_sp15 = _ilu15.spec_from_file_location('hz_r15_tools', os.path.join(HERE, 'hz_r15.py'))   # by path: content/r15/tools
R15 = _ilu15.module_from_spec(_sp15)                                                     # has an hz_r15 of its own)
_sp15.loader.exec_module(R15)
import importlib.util as _ilu16     # noqa: E402  (round 16: registry, pack files, SW's core patch, init.xml watched;
_sp16 = _ilu16.spec_from_file_location('hz_r16_tools', os.path.join(HERE, 'hz_r16.py'))   # by path: content/r16/tools
R16 = _ilu16.module_from_spec(_sp16)                                                     # has an hz_r16 of its own)
_sp16.loader.exec_module(R16)
import importlib.util as _ilu17     # noqa: E402  (round 17: registry; by path: content/r17/tools has an hz_r17 of its own)
_sp17 = _ilu17.spec_from_file_location('hz_r17_tools', os.path.join(HERE, 'hz_r17.py'))
R17 = _ilu17.module_from_spec(_sp17)
_sp17.loader.exec_module(R17)
MAP = os.path.join(MOD, *R13.MAP_REL)           # round 13: the map script a DM stage replaces
STRATA_KEEP = os.path.join(KEEP, 'strata')      # round 10: the plot-art file generated for this stage
# round 12 (r12-tools): batch JK's core patch also changes Assets/Config/init.xml - Config is watched like Python
WATCH_DIRS = WATCH_DIRS + (('Config',), ('XML', 'Schema'))       # (+ KA's schema lines, tools/apply_core_patch_r12.py)
# the city governor (HorizonsDev/governor/install_governor.py, not a pack tool) puts its own marked blocks into
# CvMainInterface.py / CvEventManager.py; it may be installed or removed while a stage is in place. "remove" then
# compares a watched file WITHOUT those blocks: equal = the stage's changes are out, the governor's state is kept
GOV_BLOCK = re.compile(r'[ \t]*# CITYGOVERNOR-((?:[A-Z]+-)?)BEGIN[^\n]*\n.*?[ \t]*# CITYGOVERNOR-\1END[ \t]*\r?\n', re.S)


def without_governor(p):
    """The bytes of file p with every city-governor block taken out (None if p is missing)."""
    if not os.path.isfile(p):
        return None
    return GOV_BLOCK.sub('', open(p, 'rb').read().decode('latin-1')).encode('latin-1')


def governor_only_diff(p, copy):
    """True when file p and its kept copy differ, and only by the city governor's blocks."""
    a, b = without_governor(p), without_governor(copy)
    return a is not None and a == b and open(p, 'rb').read() != open(copy, 'rb').read()


def r10_watch():
    """Round 10: the core files round 10 changes in place, their backups, the DLL and its symbols (absolute paths of
    those that exist)."""
    out = []
    for rel in [r for r, why in SU.CORE_FILES] + list(SU.ENGINE_FILES):
        p = os.path.join(MOD, *rel.split('/'))
        for q in (p, p + BAK):
            if os.path.isfile(q):
                out.append(q)
    return out


def game_running():
    if SANDBOX:
        return False            # a copy of the mod: no game reads it
    out = subprocess.run(['tasklist', '/NH', '/FI', 'IMAGENAME eq Civ4BeyondSword.exe'], capture_output=True, text=True).stdout
    return 'Civ4BeyondSword.exe' in out


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest() if os.path.isfile(p) else None


def rel(p):
    return os.path.relpath(p, MOD)


def sha1(p):
    return hashlib.sha1(open(p, 'rb').read()).hexdigest() if os.path.isfile(p) else None


def over_owner(dst, batches, integ, installed):
    """Stage G1 (--over-installed): the batch of `batches` whose OWN installed file dst is, else (None, why).
    Own = the batch is installed, the install record final/Assets holds the same path with the game's bytes, and the
    file is the batch's module / text file or one it stages under staging/<B>/Assets/art."""
    r = os.path.relpath(dst, A)
    fin = os.path.join(integ.FINAL, r)
    if not os.path.isfile(fin):
        return None, 'not in the install record (final/Assets/%s)' % r.replace(os.sep, '/')
    if sha(fin) != sha(dst):
        return None, 'the game\'s bytes differ from the install record (final/) - not the installed file'
    d, f = os.path.normcase(os.path.dirname(dst)), os.path.basename(dst)
    art_root = os.path.normcase(os.path.join(A, 'art')) + os.sep
    for b in batches:
        # Stage G3: a model batch of Act II counts as "installed" only while ALL its staged models are in the game
        # (integrate.installed_batches) - a stage that adds a held-back model to it would never pass; for these batches
        # the per-file rule (path in final/, game bytes = final's, a file the batch stages) is the install record
        if b not in installed and b not in getattr(integ, 'R12_ACT2', ()):
            continue
        if d in (os.path.normcase(MDIR), os.path.normcase(TDIR)) and integ._batch_file(f, [b]):
            return b, None
        if os.path.normcase(dst).startswith(art_root):
            ra = os.path.relpath(dst, os.path.join(A, 'art')).replace(os.sep, '/').lower()
            if ra in set(x.lower() for x in integ.r12_art_rel(b)):
                return b, None
    return None, 'not a file of an installed batch named on the command line (%s)' % ' '.join(batches)


def run(script, args, show=30):
    r = subprocess.run([sys.executable, script] + list(args) + ['--root', MOD], capture_output=True, text=True)
    lines = (r.stdout + r.stderr).rstrip().splitlines()
    if len(lines) > show:
        print('    ... (%d lines; the last %d)' % (len(lines), show))
    print('\n'.join('    ' + l for l in lines[-show:]))
    return r.returncode


def integrate_mod():
    import integrate
    return integrate


def save(m):
    """The manifest, complete or not at all (written beside it, then replaced)."""
    tmp = MAN + '.tmp'
    with open(tmp, 'w') as f:
        json.dump(m, f, indent=1)
    os.replace(tmp, MAN)


def strip_comments(s):
    return re.sub(r'<!--.*?-->', '', s, flags=re.S)


def kill_point(name):
    """Proofs only: HZ_TEST_KILL_AT=<name> ends the process on the spot at that point of an install (no clean-up, no
    manifest update - as if the process had been killed). Works on a sandbox copy only (HZ_MOD_ROOT), never on the game."""
    if SANDBOX and os.environ.get('HZ_TEST_KILL_AT') == name:
        print('  (proof: killed at "%s")' % name)
        sys.stdout.flush()
        os._exit(9)


def watch_files(r10=False):
    out = []
    for parts in WATCH_DIRS:
        for base, dirs, files in os.walk(os.path.join(A, *parts)):
            dirs[:] = [d for d in dirs if d != '__pycache__']
            out += [os.path.join(base, f) for f in files if not f.endswith(TMP)]
    if r10:                     # round 10: the core files outside the watched folders, the DLL
        have = set(out)
        out += [p for p in r10_watch() if p not in have]
    # round 12: single core files a round-12 script changes outside the watched folders (GlobalDefinesAlt.xml)
    have = set(out)
    for rels in list(R12.EXTRA_WATCH.values()) + list(R13.EXTRA_WATCH.values()) + list(R15.EXTRA_WATCH.values()) + \
            list(R16.EXTRA_WATCH.values()):
        for rel_ in rels:
            p = os.path.join(A, *rel_.split('/'))
            for q in (p, p + BAK):
                if os.path.isfile(q) and q not in have:
                    out.append(q)
                    have.add(q)
    return sorted(out)


def install(batches, flags=(), weave=None):
    if os.path.exists(MAN):
        raise SystemExit('a test install is already in place: run "remove" first')
    if game_running():
        raise SystemExit('the game is running')
    integ = integrate_mod()
    force = '--force' in flags
    # round 13 (decision 35): stage CF = the colon fix on the game's installed text files (tools/colon_fix.py)
    cf_plan = None
    if 'CF' in batches:
        batches = [b for b in batches if b != 'CF']
        sys.path.insert(0, HERE)
        import colon_fix as CFX
        try:
            cf_plan = dict((p_, v_) for p_, v_ in CFX.live_rewrite(TDIR).items() if v_[2])
        except SystemExit as e:
            raise SystemExit('REFUSED: stage CF - %s. Nothing was changed.' % e)
        if not cf_plan:
            raise SystemExit('REFUSED: stage CF - the game carries every new name already. Nothing was changed.')
    do_tech = CU.TECH_BATCH in batches or '--tech-unit' in flags
    # round 8: round-8 batches need the round-8 unit; on a game with the round-7 unit installed it is SWAPPED in (the
    # round-7 module file and core file kept and put back by "remove")
    # round 9: no technologies of its own - it is built on the round-8 game and needs the round-8 unit too
    need_r8 = any(b in integ.R8_BATCHES or b in integ.R9_BATCHES or b in integ.R10_BATCHES for b in batches) or '--r8' in flags
    # round 11 (tools-B, 2026-11-28): round-11 batches need the round-11 unit (content/r11/weave/out: round 8's 316
    # technologies + round 11's); on the round-10 game (round-8 unit installed) it is SWAPPED in, exactly as round 8's
    # stage swapped round 7's - "remove" puts the installed round-8 module file and core file back from the copies
    need_r11 = any(b in integ.R11_BATCHES for b in batches) or '--r11' in flags
    if need_r11:
        need_r8 = False
    gen = CU.unit_round(MOD)
    if need_r8 and gen != 'r8':
        do_tech = True
    if need_r11 and gen != 'r11':
        do_tech = True
    if need_r11:
        why = integ.r11_plan_problem()
        if why:
            raise SystemExit('REFUSED: round-11 batches (%s): %s. Nothing was changed.'
                             % (' '.join(b for b in batches if b in integ.R11_BATCHES) or '--r11', why))
        lack10 = [b for b in integ.R9_BATCHES + integ.R10_BATCHES if b not in integ.installed_batches()]
        if lack10:
            raise SystemExit('REFUSED: round 11 needs rounds 9 and 10 in the game - not installed: %s. Nothing was changed.'
                             % ' '.join(lack10))
        drop = [b for b in batches if b in integ.R11_DROPPED]
        if drop:
            raise SystemExit('REFUSED: %s dropped in content/r11/BATCHES_R11.tsv. Nothing was changed.' % ' '.join(drop))
    # round 12 (r12-tools): Act I batches need the round-12 unit (content/r12/weave/out: round 11's technologies + round
    # 12's); on the round-11 game it is SWAPPED in as round 11's stage swapped round 8's - "remove" puts the installed
    # round-11 module file and core file back and compares them with the archive tools/tech_units/r11
    r12a1 = [b for b in batches if b in integ.R12_ACT1]
    need_r12 = bool(r12a1) or '--r12' in flags
    if need_r12:
        need_r8 = need_r11 = False
        if gen != 'r12':
            do_tech = True
        if CU.archive_problems(CU.R11_UNIT):
            raise SystemExit('REFUSED: round-12 Act I needs the archived round-11 unit (tools/tech_units/r11: %s) - python '
                             'tools/archive_r11_unit_r12.py. Nothing was changed.' % '; '.join(CU.archive_problems(CU.R11_UNIT)))
        lack11 = [b for b in integ.R11_BATCHES if integ.staged(b) and b not in integ.installed_batches()]
        if lack11:
            raise SystemExit('REFUSED: round 12 needs round 11 in the game - not installed: %s. Nothing was changed.'
                             % ' '.join(lack11))
    lack12 = sorted(set('%s (needs %s)' % (b, n) for b in batches for n in R12.NEEDS.get(b, ()) if n not in batches))
    if lack12:
        raise SystemExit('REFUSED: round 12 - %s: stage them together (tools/hz_r12.NEEDS; KE\'s triggers name KP\'s '
                         'wrapper). Nothing was changed.' % ', '.join(lack12))
    drop12 = [b for b in batches if b in integ.R12_DROPPED]
    if drop12:
        raise SystemExit('REFUSED: %s dropped in content/r12/BATCHES_R12.tsv. Nothing was changed.' % ' '.join(drop12))
    # round 13 (tools): DT on every round-13 stage, round 12 underneath, no dropped code; DM needs its map script
    r13 = [b for b in batches if b in integ.R13_BATCHES]
    if r13:
        lack13 = R13.lacking(batches)
        if lack13:
            raise SystemExit('REFUSED: round 13 - %s: stage DT with them (tools/hz_r13.NEEDS). Nothing was changed.'
                             % ', '.join(lack13))
        drop13 = [b for b in r13 if b in integ.R13_DROPPED]
        if drop13:
            raise SystemExit('REFUSED: %s dropped in content/r13/BATCHES_R13.tsv. Nothing was changed.' % ' '.join(drop13))
        lack12_ = [b for b in integ.R12_BATCHES if integ.staged(b) and b not in integ.installed_batches()]
        if lack12_:
            raise SystemExit('REFUSED: round 13 needs round 12 in the game - not installed: %s. Nothing was changed.'
                             % ' '.join(lack12_))
        if R13.MAP_BATCH in r13 and not os.path.isfile(R13.map_source()):
            raise SystemExit('REFUSED: batch %s without its map script %s. Nothing was changed.'
                             % (R13.MAP_BATCH, R13.map_source()))
    # round 14 (r14-tools): the whole unit, round 13 underneath, the mirror current; the round-14 tech unit swapped
    # in for the installed round-12 one (archive tools/tech_units/r12)
    r14 = [b for b in batches if b in integ.R14_BATCHES]
    need_r14 = bool(r14)
    if need_r14:
        need_r8 = need_r11 = need_r12 = False
        lack14 = integ.R14M.lacking(batches)
        if lack14:
            raise SystemExit('REFUSED: %s (--r14-unit names them all). Nothing was changed.' % '; '.join(lack14))
        res14 = [b for b in r14 if b in integ.R14_DROPPED]
        if res14:
            raise SystemExit('REFUSED: %s reserved / dropped in content/r14/BATCHES_R14.tsv. Nothing was changed.'
                             % ' '.join(res14))
        mp14 = integ.R14M.mirror_problems(r14)
        if mp14:
            raise SystemExit('REFUSED: the round-14 mirror HZ/staging is stale (%s) - python content/r14/tools/'
                             'sync_staging_r14.py sync. Nothing was changed.' % '; '.join(mp14[:3]))
        lack13i = [b for b in integ.R13_BATCHES if R13.staged(b) and b not in integ.installed_batches()]
        if lack13i:
            raise SystemExit('REFUSED: round 14 needs round 13 in the game - not installed: %s. Nothing was changed.'
                             % ' '.join(lack13i))
        if CU.archive_problems(CU.R12_UNIT):
            raise SystemExit('REFUSED: round 14 needs the archived round-12 unit (tools/tech_units/r12: %s) - python '
                             'tools/archive_r12_unit_r14.py. Nothing was changed.' % '; '.join(CU.archive_problems(CU.R12_UNIT)))
        if gen != 'r14':
            do_tech = True
    # round 15 (r14-tools): the whole unit, round 14 underneath, the mirror current; the round-15 tech unit swapped
    # in for the installed round-14 one (archive tools/tech_units/r14)
    r15 = [b for b in batches if b in integ.R15_BATCHES]
    need_r15 = bool(r15)
    if need_r15:
        need_r8 = need_r11 = need_r12 = need_r14 = False
        lack15 = integ.R15M.lacking(batches)
        if lack15:
            raise SystemExit('REFUSED: %s (--r15-unit names them all). Nothing was changed.' % '; '.join(lack15))
        res15 = [b for b in r15 if b in integ.R15_DROPPED]
        if res15:
            raise SystemExit('REFUSED: %s pictures only / dropped in content/r15/BATCHES_R15.tsv. Nothing was changed.'
                             % ' '.join(res15))
        mp15 = integ.R15M.mirror_problems(r15)
        if mp15:
            raise SystemExit('REFUSED: the round-15 mirror HZ/staging is stale (%s) - python content/r15/tools/'
                             'sync_staging_r15.py sync --stage-b. Nothing was changed.' % '; '.join(mp15[:3]))
        lack14i = [b for b in integ.R14_UNIT if b not in integ.installed_batches()]
        if lack14i:
            raise SystemExit('REFUSED: round 15 needs round 14 in the game - not installed: %s. Nothing was changed.'
                             % ' '.join(lack14i))
        if CU.archive_problems(CU.R14_UNIT):
            raise SystemExit('REFUSED: round 15 needs the archived round-14 unit (tools/tech_units/r14: %s) - python '
                             'tools/archive_r14_unit_r15.py. Nothing was changed.' % '; '.join(CU.archive_problems(CU.R14_UNIT)))
        if gen != 'r15':
            do_tech = True
    # round 16 (r16-census): the whole unit, the whole round 15 underneath, the mirror current; no tech unit
    r16 = [b for b in batches if b in integ.R16_BATCHES]
    if r16:
        lack16 = integ.R16M.lacking(batches)
        if lack16:
            raise SystemExit('REFUSED: %s (--r16-unit names them all). Nothing was changed.' % '; '.join(lack16))
        res16 = [b for b in r16 if b in integ.R16_DROPPED]
        if res16:
            raise SystemExit('REFUSED: %s pictures only / dropped in content/r16/BATCHES_R16.tsv. Nothing was changed.'
                             % ' '.join(res16))
        mp16 = integ.R16M.mirror_problems(r16)
        if mp16:
            raise SystemExit('REFUSED: the round-16 mirror HZ/staging is stale (%s) - python content/r16/tools/'
                             'sync_staging_r16.py sync --stage-b. Nothing was changed.' % '; '.join(mp16[:3]))
        lack15i = [b for b in integ.R15_UNIT if b not in integ.installed_batches()]
        if lack15i:
            raise SystemExit('REFUSED: round 16 needs round 15 in the game - not installed: %s. Nothing was changed.'
                             % ' '.join(lack15i))
    # round 17 (r17-tools): the whole unit, the whole round 16 underneath, the mirror current; no tech unit
    r17 = [b for b in batches if b in integ.R17_BATCHES]
    if r17:
        lack17 = integ.R17M.lacking(batches)
        if lack17:
            raise SystemExit('REFUSED: %s (--r17-unit names them all). Nothing was changed.' % '; '.join(lack17))
        res17 = [b for b in r17 if b in integ.R17_DROPPED]
        if res17:
            raise SystemExit('REFUSED: %s reserved / dropped in content/r17/BATCHES_R17.tsv. Nothing was changed.'
                             % ' '.join(res17))
        mp17 = integ.R17M.mirror_problems(r17)
        if mp17:
            raise SystemExit('REFUSED: the round-17 mirror HZ/staging is stale (%s) - python content/r17/tools/'
                             '_stageb/sync_staging_r17.py sync --stage-b. Nothing was changed.' % '; '.join(mp17[:3]))
        lack16i = [b for b in integ.R16_UNIT if b not in integ.installed_batches()]
        if lack16i:
            raise SystemExit('REFUSED: round 17 needs round 16 in the game - not installed: %s. Nothing was changed.'
                             % ' '.join(lack16i))
    if not batches and not do_tech and not cf_plan:
        raise SystemExit(__doc__)
    for b in batches:
        if not os.path.isdir(os.path.join(S, 'staging', b)):
            raise SystemExit('batch %s is not staged (no folder staging/%s)' % (b, b))
    # ---------------------------------------------------------------- round 10: the engine, round 9 underneath
    r10 = [b for b in batches if b in integ.R10_BATCHES]
    engine = None
    if r10:
        dll = SU.wanted_dll(flags)
        if not dll:
            raise SystemExit('REFUSED: round-10 batches (%s) need a round-10 DLL: add --dll <name> (a %s variant, e.g. '
                             'rebuilt8-rc2). Nothing was changed.' % (' '.join(r10), SU.DLL_PREFIX))
        if not dll.startswith(SU.DLL_PREFIX):
            raise SystemExit('REFUSED: --dll %s is not a %s variant. Nothing was changed.' % (dll, SU.DLL_PREFIX))
        if SU.variant_state(MOD, dll) == 'missing':
            raise SystemExit('REFUSED: the DLL variant %s is neither in %s nor in %s. Nothing was changed.'
                             % (dll, os.path.join(SU.variants_home(MOD), 'dll'), SU.R10_DLL_SRC))
        lack9 = [b for b in integ.R9_BATCHES if b not in integ.installed_batches()]
        if lack9:
            raise SystemExit('REFUSED: round 10 needs round 9 in the game - not installed: %s. Nothing was changed.'
                             % ' '.join(lack9))
        lack = sorted(set(n for b in r10 for n in integ.R10_NEEDS.get(b, ()) if n not in batches))
        if lack:
            print('  NOTE: %s ship%s with %s in an install (R10_NEEDS) - this stage leaves them out'
                  % (' '.join(r10), '' if len(r10) == 1 else '', ' '.join(lack)))
        cur, h = SU.dll_in_use(MOD)
        engine = {'variant': dll, 'before': cur, 'before_sha1': h}
        print('  engine unit: %s in use (sha1 %s); the stage uses %s (%s)' % (cur, (h or '?')[:12], dll, SU.variant_state(MOD, dll)))
    # round 12 (r12-tools): Act I needs a rebuilt15 DLL (content/r12/engine/dll/<name> or engine/dll/<name>); any other
    # stage MAY name one (--dll) - e.g. JK with rebuilt15-perf for the History bindings. Same unit as round 10's: the DLL
    # is switched first and "remove" puts the one in use before back, byte for byte
    if not engine and (r12a1 or SU.wanted_dll(flags)):
        dll = SU.wanted_dll(flags)
        if r12a1 and not (dll or '').startswith(R12.ENGINE_PREFIX):
            raise SystemExit('REFUSED: round-12 Act I batches (%s) need a %s DLL: add --dll <name> (e.g. rebuilt15-rc1; '
                             'content/r12/engine/ENGINE_BUILD_R15.md). Nothing was changed.' % (' '.join(r12a1), R12.ENGINE_PREFIX))
        if SU.variant_state(MOD, dll) == 'missing':
            raise SystemExit('REFUSED: the DLL variant %s is neither in %s nor in %s. Nothing was changed.'
                             % (dll, os.path.join(SU.variants_home(MOD), 'dll'), ' / '.join(SU.DLL_SOURCES)))
        cur, h = SU.dll_in_use(MOD)
        engine = {'variant': dll, 'before': cur, 'before_sha1': h}
        print('  engine unit: %s in use (sha1 %s); the stage uses %s (%s)' % (cur, (h or '?')[:12], dll, SU.variant_state(MOD, dll)))

    # ---------------------------------------------------------------- the tech unit: sources and preflight (nothing is changed)
    tech = None
    swap = False
    if do_tech:
        st = CU.tech_state(MOD)
        swap = (need_r8 and st['kind'] == 'installed' and gen == 'r7') or \
            (need_r11 and st['kind'] == 'installed' and gen == 'r8') or \
            (need_r12 and st['kind'] == 'installed' and gen == 'r11') or \
            (need_r14 and st['kind'] == 'installed' and gen == 'r12') or \
            (need_r15 and st['kind'] == 'installed' and gen == 'r14')
        if st['kind'] != 'absent' and not swap:
            for l in st['lines']:
                print('  ' + l)
            raise SystemExit('REFUSED: the tech unit is not in its original state (%s, generation %s) - a test stage '
                             'cannot be put on top of it. Nothing was changed.' % (st['kind'], gen))
        src = CU.tech_sources(CU.weave_out(weave, 15 if need_r15 else 14 if need_r14 else (12 if need_r12 else (11 if need_r11 else
                                                                                         (8 if need_r8 else 7)))))
        print('  tech unit: weave output %s%s' % (src['dir'], (' - SWAPPED for the installed round-%s unit'
                                                              % ('14' if need_r15 else '12' if need_r14 else '11' if need_r12 else '8' if need_r11
                                                                 else '7')) if swap else ''))
        pre = CU.tech_preflight(MOD, src)
        for l in pre['lines']:
            print('  ' + l)
        if not pre['ok']:
            raise SystemExit('REFUSED: the tech unit failed its preflight on a scratch copy. Nothing was changed.')
        tech = {'src': src, 'pre': pre}

    # ---------------------------------------------------------------- round 6: natural-wonder batches need their feature art define
    for b in batches:
        md = os.path.join(S, 'staging', b, 'Modules', 'Horizons')
        fs = [f.lower() for f in os.listdir(md)] if os.path.isdir(md) else []
        if any(f.endswith('_civ4featureinfos.xml') for f in fs) and not any(f.endswith('_civ4artdefines_feature.xml') for f in fs):
            if not os.path.exists(PACK_MODELS):
                raise SystemExit('%s has natural wonders but no feature art define, and art3d/pack_models.py is missing' % b)
            print('  %s: no feature art define staged - running art3d/pack_models.py --only %s' % (b, b))
            r = subprocess.run([sys.executable, PACK_MODELS, '--only', b], cwd=S)
            if r.returncode != 0:
                raise SystemExit('pack_models.py failed for %s' % b)

    # ---------------------------------------------------------------- the plan: every file the install will create
    copies = []         # (source, destination)
    writes = []         # (destination, bytes)
    texts = []          # (batch, file name, text) of every module XML that goes in
    notes = []
    for b in batches:
        for sub, dst in ((os.path.join('Modules', 'Horizons'), MDIR), (os.path.join('XML', 'GameText', 'Modules', 'Horizons'), TDIR)):
            sdir = os.path.join(S, 'staging', b, sub)
            if not os.path.isdir(sdir):
                continue
            for f in sorted(os.listdir(sdir)):
                if not f.lower().endswith('.xml'):
                    continue
                if CU.is_tech_file(f):
                    # a tech file is only ever installed as part of the unit, from the weave output
                    same = tech and CU.sha(os.path.join(sdir, f)) == CU.sha(tech['src']['module'])
                    if not same:
                        raise SystemExit('REFUSED: staging/%s holds a tech file (%s) that is not the weave\'s current '
                                         'module tech file. A tech file is installed only together with its core patch, '
                                         'from the weave output (--weave <dir>). Nothing was changed.' % (b, f))
                    notes.append('staging/%s/%s equals the weave\'s module tech file: installed once, as part of the unit' % (b, f))
                    continue
                copies.append((os.path.join(sdir, f), os.path.join(dst, f)))
                if dst == MDIR:
                    texts.append((b, f, io.open(os.path.join(sdir, f), encoding='utf-8', errors='replace').read()))
    if tech:
        # first of all copies: no file that names a new technology is ever in the game without the tech file
        # (round 8 swap: it replaces the installed round-7 module file, which is kept and put back by "remove")
        copies.insert(0, (tech['src']['module'], os.path.join(MDIR, tech['src']['name'])))
        texts.append((CU.TECH_BATCH, tech['src']['name'], io.open(tech['src']['module'], encoding='utf-8', errors='replace').read()))
    swap_dst = os.path.join(MDIR, tech['src']['name']) if swap else None
    n_art = 0
    for b in batches:
        art = os.path.join(S, 'staging', b, 'Assets', 'art')
        for base, dirs, files in integrate_mod().art_walk(b, art):
            for f in sorted(files):
                p = os.path.join(base, f)
                copies.append((p, os.path.join(A, 'art', os.path.relpath(p, art))))
                n_art += 1
    # (round 12: integrate.pack_source also finds a round-12 pack file staged as staging/<B>/Assets/<path>)
    for relp, b in sorted(integ.PACK_FILES.items()):
        p = integ.pack_source(b, relp) if b in batches else None
        if p:
            copies.append((p, os.path.join(A, *relp.split('/'))))
        elif b in batches and b in integ.NEW_LAYOUT and relp not in R12.OPTIONAL_PACK_FILES + R13.OPTIONAL_PACK_FILES:
            raise SystemExit('REFUSED: batch %s is staged without its pack file %s. Nothing was changed.' % (b, relp))
    # round 9: an art define of a round-9 batch that names a model nobody delivers yet (BR's resource models) is
    # written with a donor model of the game instead (integrate.DONOR_MODELS) - a missing model can crash the game
    d9 = integ.delivered_art([b for b in batches if b in integ.R9_BATCHES])
    for src_, dst_ in list(copies):
        f_ = os.path.basename(dst_).lower()
        if os.path.dirname(dst_) != MDIR or not integ._batch_file(os.path.basename(dst_), integ.R9_BATCHES) or                 '_civ4artdefines_' not in f_ or not (f_.endswith('_bonus.xml') or f_.endswith('_improvement.xml')):
            continue
        raw = io.open(src_, encoding='latin-1', newline='').read()
        new_, subs_ = integ.model_standins(raw, d9)
        if subs_:
            copies.remove((src_, dst_))
            writes.append((dst_, new_.encode('latin-1')))
            notes.append('%s: %d models not delivered yet - written with donor models (%s)' % (
                os.path.basename(dst_), len(subs_), ', '.join(sorted(set(x[2].split('/')[-1] for x in subs_)))))
    allx = '\n'.join(strip_comments(t) for b, f, t in texts)

    # technologies the batches name must exist (in the game, or in the unit that is being installed)
    known = set()
    for p in CU.module_tech_files(MOD):
        if not swap:                    # round 8 swap: the installed round-7 file is being replaced
            known |= set(CU.parse_techs(p)[0])
    if tech:
        known |= set(CU.parse_techs(tech['src']['module'])[0])
    unknown = {}
    for b, f, t in texts:
        for name in set(re.findall(r'>\s*(TECH_HZ_[A-Z0-9_]+)\s*<', strip_comments(t))) - known:
            unknown.setdefault(name, f)
    if unknown:
        ex = ', '.join('%s (%s)' % (k, unknown[k]) for k in sorted(unknown)[:6])
        msg = ('%d technologies named by the batches exist neither in the game nor in the tech unit being installed: %s%s'
               % (len(unknown), ex, ' ...' if len(unknown) > 6 else ''))
        if not force:
            raise SystemExit('REFUSED: %s. Install batch TX with them (and a weave output that holds these technologies), '
                             'or pass --force. Nothing was changed.' % msg)
        print('  WARNING (--force): ' + msg)
    # round 11 (DECISIONS_R11 9): the shared Types (traditions, capstones, the new civic categories) the staged
    # round-11 files name must come with the stage or be in the game
    if need_r11:
        defined = set()
        for b, f, t in texts:
            defined |= set(re.findall(r'<Type>\s*([A-Z0-9_]+)\s*</Type>', strip_comments(t)))
        if os.path.isdir(MDIR):
            for f in os.listdir(MDIR):
                if f.lower().endswith('.xml'):
                    defined |= set(re.findall(r'<Type>\s*([A-Z0-9_]+)\s*</Type>',
                                              strip_comments(io.open(os.path.join(MDIR, f), encoding='utf-8', errors='replace').read())))
        fx = {}
        for b, f, t in texts:
            if b in integ.R11_BATCHES:
                for v in set(re.findall(r'>\s*([A-Z][A-Z0-9_]+)\s*<', strip_comments(t))):
                    if v.startswith(integ.R11_FIXED_PREFIX) and v not in defined:
                        fx.setdefault(v, f)
        if fx:
            msg = ('%d shared round-11 Types are named but neither staged with this stage nor in the game: %s (stage their '
                   'owner: NA for traditions, the thread for its capstone, IA / IB / IC for the civic categories)'
                   % (len(fx), ', '.join('%s (%s)' % (k, fx[k]) for k in sorted(fx)[:6])))
            if not force:
                raise SystemExit('REFUSED: %s. Nothing was changed.' % msg)
            print('  WARNING (--force): ' + msg)

    # round 8 (Stage C): the PAINTED pictures of the staged round-8 batches, packed exactly as the art build packs
    # them (art/build_art.py pack_subset) - they take the place of stand-ins; --standins-only keeps the old way
    art = None
    r8_staged = [b for b in batches if b in integ.R8_BATCHES or b in integ.R9_BATCHES or b in integ.R11_BATCHES or
                 b in integ.R12_BATCHES or b in integ.R13_BATCHES or b in integ.R14_BATCHES or
                 b in integ.R15_BATCHES or b in integ.R16_BATCHES or b in integ.R17_BATCHES]  # r9, r11-r17 too
    # round 12: the build tags of engine rebuilt15 need KA's schema lines on the same stage
    tagged = sorted(set(f for b, f, t in texts if re.search(r'<(%s)>' % '|'.join(R12.BUILD_TAGS), strip_comments(t))))
    if tagged and 'KA' not in batches:
        raise SystemExit('REFUSED: %s use the build tags %s - stage batch KA with them (its schema lines). Nothing was '
                         'changed.' % (', '.join(tagged[:4]), ' / '.join(R12.BUILD_TAGS)))
    if r8_staged and '--standins-only' not in flags:
        import tempfile
        sys.path.insert(0, os.path.join(S, 'art'))
        import build_art as BA
        art_tmp = tempfile.mkdtemp(prefix='hz_ts_art_')
        art = BA.pack_subset(r8_staged, art_tmp, all_techs=bool(tech))     # the unit names every round-8 tech button
        art['dir'] = art_tmp
        art['by_low'] = dict((f.lower(), f) for f in art['files'])
        notes.append('painted pictures of the staged round-8 / round-9 batches: %d packed as the art build packs them '
                     '(stand-ins only where none is painted yet)' % len(art['files']))
    # stand-in art defines for everything the installed pack and the batches do not define
    have = set()
    if os.path.isdir(MDIR):
        for f in os.listdir(MDIR):
            if 'artdefines' in f.lower():
                have |= set(re.findall(r'<Type>(ART_DEF_[A-Z0-9_]+)</Type>', strip_comments(io.open(os.path.join(MDIR, f), encoding='utf-8', errors='replace').read())))
    for b, f, t in texts:
        if 'artdefines' in f.lower():
            have |= set(re.findall(r'<Type>(ART_DEF_[A-Z0-9_]+)</Type>', strip_comments(t)))
    refs = set(re.findall(r'>(ART_DEF_(?:BUILDING|BONUS|MOVIE)_HZ_[A-Z0-9_]+)<', allx)) - have
    # round 6: the discovery picture of every staged natural wonder (CvWonderMovieScreen looks it up by name)
    refs |= set('ART_DEF_MOVIE_' + t.split('_PLATY_', 1)[1] for t in re.findall(r'<Type>(FEATURE_PLATY_HZ_[A-Z0-9_]+)</Type>', allx)) - have
    bld = sorted(r for r in refs if r.startswith('ART_DEF_BUILDING_'))
    bon = sorted(r for r in refs if r.startswith('ART_DEF_BONUS_'))
    mov = sorted(r for r in refs if r.startswith('ART_DEF_MOVIE_'))
    head = ('<?xml version="1.0"?>\n<!-- TEMPORARY stand-in art defines written by HorizonsDev/tools/test_stage.py - remove with "test_stage.py remove" -->\n'
            '<Civ4ArtDefines xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:noNamespaceSchemaLocation="..\\..\\Xml\\Schema\\Caveman2Cosmos.xsd">\n')
    if bld:
        writes.append((os.path.join(MDIR, 'Horizons_ZZTEST_CIV4ArtDefines_Building.xml'), (head + '\t<BuildingArtInfos>\n' + ''.join(
            '\t\t<BuildingArtInfo>\n\t\t\t<Type>%s</Type>\n\t\t\t<LSystem/>\n\t\t\t<bAnimated>0</bAnimated>\n\t\t\t<fScale>0</fScale>\n\t\t\t<fInterfaceScale>0</fInterfaceScale>\n'
            '\t\t\t<NIF/>\n\t\t\t<KFM/>\n\t\t\t<Button>%s</Button>\n\t\t</BuildingArtInfo>\n' % (t, (art['buttons'].get(t) if art else None) or 'Art/Interface/Buttons/Horizons/hz_spaceguard.dds') for t in bld) + '\t</BuildingArtInfos>\n</Civ4ArtDefines>\n').encode('ascii')))
    if bon:
        writes.append((os.path.join(MDIR, 'Horizons_ZZTEST_CIV4ArtDefines_Bonus.xml'), (head + '\t<BonusArtInfos>\n' + ''.join(
            '\t\t<BonusArtInfo>\n\t\t\t<Type>%s</Type>\n\t\t\t<fScale>1.0</fScale>\n\t\t\t<fInterfaceScale>1.0</fInterfaceScale>\n\t\t\t<NIF>Art/Empty.nif</NIF>\n\t\t\t<KFM/>\n'
            '\t\t\t<Button>%s</Button>\n\t\t\t<FontButtonIndex>104</FontButtonIndex>\n\t\t</BonusArtInfo>\n'
            % (t, (art['buttons'].get(t) if art else None) or 'Art/Interface/Buttons/Horizons/hz_spaceguard.dds')    # round 9: BI's painted goods
            for t in bon) + '\t</BonusArtInfos>\n</Civ4ArtDefines>\n').encode('ascii')))
    if mov:
        writes.append((os.path.join(MDIR, 'Horizons_ZZTEST_CIV4ArtDefines_Movie.xml'), (head + '\t<MovieArtInfos>\n' + ''.join(
            '\t\t<MovieArtInfo>\n\t\t\t<Type>%s</Type>\n\t\t\t<Path>%s</Path>\n\t\t</MovieArtInfo>\n' % (t, (art['movies'].get(t) if art else None) or 'Art/Movies/Horizons/hz_spaceguard.dds') for t in mov) + '\t</MovieArtInfos>\n</Civ4ArtDefines>\n').encode('ascii')))

    # stand-in pictures: every picture path under the Horizons art folders that neither the game nor a batch has
    # (buildings, units, events, leaders, flags - and, round 7, technology, civic and resource buttons)
    planned_dst = set(os.path.normcase(d) for s, d in copies)
    donors = {}
    pics, no_donor, n_models_missing = [], [], []
    seen = set()
    for val in re.findall(r'>\s*([^<>]*?[/\\]horizons[/\\][^<>]*?)\s*<', allx, flags=re.I):
        for part in val.split(','):
            p = part.strip().replace('\\', '/')
            low = p.lower()
            if not low.startswith('art/') or low in seen:
                continue
            seen.add(low)
            dst = os.path.join(A, *p.split('/'))
            if os.path.exists(dst) or os.path.normcase(dst) in planned_dst:
                continue
            sub = low[len('art/'):low.index('/horizons/')]
            if low.endswith('.nif') and sub == 'terrain':
                n_models_missing.append(p)
                continue
            if not low.endswith('.dds') or sub not in PIC_DIRS or low.count('/') != low[:low.index('/horizons/')].count('/') + 2:
                continue
            if art and low in art['by_low']:
                pics.append((os.path.join(art['dir'], *art['by_low'][low].split('/')), dst))
                twin = art['by_low'].get(low[:-4] + '_d.dds')
                if twin and not os.path.exists(dst[:-4] + '_D.dds'):
                    pics.append((os.path.join(art['dir'], *twin.split('/')), dst[:-4] + '_D.dds'))
                continue
            folder = os.path.dirname(dst)
            if folder not in donors:
                donors[folder] = [f for f in sorted(os.listdir(folder)) if f.lower().endswith('.dds')] if os.path.isdir(folder) else []
            if not donors[folder]:
                no_donor.append(p)
                continue
            # buttons take turns through the existing pictures so that a screen full of stand-ins can be told apart
            d = donors[folder][len(pics) % len(donors[folder])] if sub == 'interface/buttons' else donors[folder][0]
            pics.append((os.path.join(folder, d), dst))
            # round 8: a religion button has a disabled twin <button>_D.dds (CvReligionInfo::getButtonDisabled)
            if sub == 'interface/buttons' and os.path.basename(low).startswith('hz_rel_'):
                twin = dst[:-4] + '_D.dds'
                if not os.path.exists(twin) and os.path.normcase(twin) not in planned_dst:
                    pics.append((os.path.join(folder, d), twin))
    if art:     # the pictures of the generated building / movie defines above (no XML names their paths)
        planned_now = set(os.path.normcase(d) for s, d in copies + pics)
        for path in [art['buttons'].get(t) for t in bld + bon] + [art['movies'].get(t) for t in mov]:
            if not path:
                continue
            dst = os.path.join(A, *path.split('/'))
            if not os.path.exists(dst) and os.path.normcase(dst) not in planned_now:
                pics.append((os.path.join(art['dir'], *art['by_low'][path.lower()].split('/')), dst))
                planned_now.add(os.path.normcase(dst))
    copies += pics

    # round 7: the weave's placeholder texts - only the keys that would otherwise be undefined after this install
    if tech and tech['src'].get('placeholder'):
        text_files = [s for s, d in copies if os.path.normcase(d).startswith(os.path.normcase(TDIR) + os.sep)]
        if os.path.isdir(TDIR):
            text_files += [os.path.join(TDIR, f) for f in sorted(os.listdir(TDIR)) if f.lower().endswith('.xml')]
        data, kept, dropped = CU.filter_text_file(tech['src']['placeholder'], CU.text_keys(text_files))
        if data:
            writes.append((os.path.join(TDIR, os.path.basename(tech['src']['placeholder'])), data))
        notes.append('placeholder texts of the weave: %d keys installed%s' % (
            len(kept), (' (%d left out: the batches or the game define them)' % dropped) if dropped else ''))

    # ---------------------------------------------------------------- round 12 Act II: wonder models (VK, VL, VM ...)
    # the batch's models are copied with its Assets/art above; the three art-define lines of each wonder live in the
    # pack's SHARED generated file, which is swapped for the bytes `art/build_art.py pack --skyline=<batches>` writes
    # (tools/skyline_unit.py) and put back byte for byte by "remove" (copy kept, compared)
    sky = None
    if SKY.model_batches(batches):
        sky = SKY.plan(MOD, batches, '--over-installed' in flags)     # Stage G3: installed model entries stay
        if sky.get('installed_rows'):
            print('  skyline: --over-installed - %d entries already carry their installed model and stay as they are'
                  % len(sky['installed_rows']))
        planned_ = set(os.path.normcase(d) for s, d in copies)
        for nif in sky['nifs']:
            for q in (nif, nif[:-4] + '.dds'):
                dst_ = os.path.join(A, *q.split('/'))
                if os.path.normcase(dst_) not in planned_ and not os.path.isfile(dst_):
                    sky['problems'].append('%s is named by an art define but neither staged nor in the game' % q)
        for l in sky['lines']:
            print('  skyline: ' + l)
        if sky['problems']:
            raise SystemExit('REFUSED: wonder models (%s):\n  %s\nNothing was changed.' % (
                ' '.join(sky['batches']), '\n  '.join(sky['problems'])))
        print('  skyline: %s swapped for the art build\'s --skyline=%s bytes (sha256 %s -> %s), put back by "remove"'
              % (SKY.ART_FILE, ','.join(sky['batches']), sky['sha_before'][:12], sky['sha_after'][:12]))

    clash = [d for s, d in copies if os.path.exists(d) and d != swap_dst] + [d for d, x in writes if os.path.exists(d)]
    # Stage G1: --over-installed - the named installed batches' OWN files may be replaced (kept, put back by "remove");
    # any other existing file still refuses the whole install
    over = []           # [(destination, batch)]
    if clash and '--over-installed' in flags:
        installed_ = integ.installed_batches()
        gen_dst = set(os.path.normcase(d) for d, x in writes)
        foreign = []
        for d in clash:
            b_, why = (None, 'a file this stage would GENERATE') if os.path.normcase(d) in gen_dst else \
                over_owner(d, batches, integ, installed_)
            if b_:
                over.append((d, b_))
            else:
                foreign.append((d, why))
        if foreign:
            for d, why in foreign[:12]:
                print('  exists already and is NOT the named batches\' own installed file: %s (%s)' % (rel(d), why))
            raise SystemExit('REFUSED (--over-installed): %d files of this test install exist in the game and are not '
                             'the own installed files of %s. Nothing was changed.' % (len(foreign), ' '.join(batches)))
        clash = []
        print('  --over-installed: %d installed files of %s will be replaced by the staged bytes (%d of them differ); '
              'originals kept, put back by "remove"' % (len(over), ' '.join(sorted(set(b for d, b in over))),
                                                       sum(1 for d, b in over if sha(d) != sha(dict((d_, s_) for s_, d_ in copies)[d]))))
    over_set = set(d for d, b in over)
    if clash:
        for d in clash[:12]:
            print('  exists already: %s' % rel(d))
        raise SystemExit('REFUSED: %d files of this test install exist in the game already (a batch that is installed, or '
                         'a test install without its manifest). Nothing was changed.' % len(clash))
    if cf_plan:     # stage CF: the reworded bytes of each installed text file, swapped like Stage G1's (kept, put back)
        dsts_ = set(os.path.normcase(d) for s, d in copies)
        clash_cf = [p_ for p_ in cf_plan if os.path.normcase(p_) in dsts_]
        if clash_cf:
            raise SystemExit('REFUSED: stage CF - %s is also a file of this stage\'s batches. Nothing was changed.'
                             % ', '.join(rel(p_) for p_ in clash_cf))
        os.makedirs(os.path.join(KEEP, 'cf'), exist_ok=True)
        for p_, (old_, new_, n_) in sorted(cf_plan.items()):
            src_ = os.path.join(KEEP, 'cf', os.path.basename(p_))
            with open(src_, 'wb') as f:
                f.write(new_)
            copies.append((src_, p_))
            over.append((p_, 'CF'))
            over_set.add(p_)
        print('  stage CF (decision 35): %d names in %d installed text files reworded (tools/colon_fix_table.tsv); '
              'originals kept, put back by "remove"' % (sum(v_[2] for v_ in cf_plan.values()), len(cf_plan)))

    # ---------------------------------------------------------------- round 10: the plot-art file for this stage
    if r10:
        # the generator reads every staged staging/G* batch: the stage must hold them all (it may only name Types
        # that exist when the game loads it)
        stg = [b for b in integ.R10_BATCHES if integ.staged(b)]
        miss = [b for b in stg if b not in batches]
        if miss:
            raise SystemExit('REFUSED: the plot-art file is generated from every staged round-10 batch - stage %s too. '
                             'Nothing was changed.' % ' '.join(miss))
        os.makedirs(KEEP, exist_ok=True)
        good, lines = SU.generate_lsystem(MOD, STRATA_KEEP)
        for l in lines:
            print('  ' + l)
        if not good:
            raise SystemExit('REFUSED: the round-10 plot-art file could not be generated. Nothing was changed.')
        os.environ['HZ_STRATA_DIR'] = STRATA_KEEP       # read by tools/apply_core_patch_r10.py (check and apply)
        planned_low = set(('art/' + os.path.relpath(d, os.path.join(A, 'art')).replace(os.sep, '/')).lower()
                          for s, d in copies if os.path.normcase(d).startswith(os.path.normcase(os.path.join(A, 'art')) + os.sep))
        miss = [p for p in SU.strata_data(STRATA_KEEP)['nifs'] if '/horizons/' in p and p not in planned_low and
                not os.path.isfile(os.path.join(A, *p.split('/')))]
        if miss:
            raise SystemExit('REFUSED: the generated plot-art file names %d pack models that neither the game nor the '
                             'stage has: %s. Nothing was changed.' % (len(miss), ', '.join(miss[:5])))
        # decision 40: the art-define overrides (a module file of GX's name, written like the stand-in defines) and
        # the KFM rule over every ArtRef of the generated plot-art file
        rows_, src_, fb_ = SU.read_overrides()
        have_ = planned_low | set(r['nif'].replace('\\', '/').lower() for r in rows_
                                  if os.path.isfile(os.path.join(A, *r['nif'].replace('\\', '/').split('/'))))
        try:
            ovr, lines = integ.r10_overrides(MOD, have_)
        except SystemExit as e:
            raise SystemExit('REFUSED: %s. Nothing was changed.' % e)
        for l in lines:
            print('  ' + l)
        if ovr:
            dst_ = os.path.join(MDIR, SU.OVERRIDE_FILE)
            if os.path.exists(dst_):
                raise SystemExit('REFUSED: %s exists in the game already. Nothing was changed.' % rel(dst_))
            writes.append((dst_, ovr))
        n_, probs_ = SU.kfm_rule(SU.strata_data(STRATA_KEEP)['file'], override_bytes=ovr)
        if probs_:
            raise SystemExit('REFUSED: decision 40, KFM rule - %d of %d ArtRefs do not match their art define (the exe '
                             'crashes on these):\n  %s\nNothing was changed.' % (len(probs_), n_, '\n  '.join(probs_)))
        print('  KFM rule (decision 40): %d ArtRefs, each with a KFM exactly when its art define has one' % n_)

    # ---------------------------------------------------------------- patches and units that will run
    scripts = []
    for b in batches:
        # round 12: + the tools-side scripts of round-12 batches (JK: tools/apply_core_patch_jk.py)
        for s in integ.patch_scripts(b) + [x for x in R12.tool_patches(b) + R13.tool_patches(b)
                                           if x not in integ.patch_scripts(b)]:
            if "'--root'" in open(s, encoding='utf-8', errors='replace').read():
                scripts.append(s)       # (round 2's apply_core_patch_ld.py takes a positional root: never run here)
    do_cp = [b for b in batches if os.path.exists(os.path.join(S, 'staging', b, 'core_patch_%s.tsv' % b))]
    bonus_defs = [d for s, d in copies if d.lower().endswith('_civ4artdefines_bonus.xml')] + \
        [d for d, x in writes if d.lower().endswith('_civ4artdefines_bonus.xml') and 'ZZTEST' not in d]    # round 9: BR's, rewritten
    # round 8: religion / corporation / property files of the batches: their glyph cells (by character code)
    code_files = [d for s, d in copies if any(d.lower().endswith(k[0]) for k in CU.FONT_KINDS)]
    bonus_defs = bonus_defs + code_files if code_files else bonus_defs
    for s in scripts:
        rc = subprocess.run([sys.executable, s, 'check', '--root', MOD], capture_output=True, text=True)
        if rc.returncode != 0:
            print('\n'.join('    ' + l for l in (rc.stdout + rc.stderr).rstrip().splitlines()[-25:]))
            raise SystemExit('REFUSED: %s check failed (exit %d). Nothing was changed.' % (os.path.basename(s), rc.returncode))

    # ---------------------------------------------------------------- the manifest first: every planned file, every watched file
    pre_listing = set(watch_files(bool(r10 or engine)))      # round 12: any engine stage watches the DLL too
    m = {'version': 3, 'state': 'installing', 'started': time.strftime('%Y-%m-%d %H:%M:%S'), 'batches': list(batches),
         'r10': bool(r10 or engine), 'engine': engine, 'r11': bool(need_r11), 'r12': bool(need_r12), 'r14': bool(need_r14),
         'r15': bool(need_r15),
         'created': [d for s, d in copies if d != swap_dst and d not in over_set] + [d for d, x in writes],
         'tmp': [d + TMP for s, d in copies],
         'watch': {}, 'watch_full': False, 'scripts': scripts, 'core_patch': do_cp,
         'tech': None, 'fonts': bool(bonus_defs)}
    if cf_plan:
        m['batches'] = m['batches'] + ['CF']
    os.makedirs(KEEP, exist_ok=True)
    if scripts or do_cp or tech or bonus_defs or engine:
        for p in sorted(pre_listing):
            keep = os.path.join(KEEP, 'before', os.path.relpath(p, A))
            os.makedirs(os.path.dirname(keep), exist_ok=True)
            shutil.copy2(p, keep)
            if sha(keep) != sha(p):
                raise SystemExit('could not keep a copy of %s. Nothing was changed.' % p)
            m['watch'][p] = {'copy': keep, 'sha': sha(p)}
        m['watch_full'] = True          # until the install has finished and sorted out what really changed
    if tech:
        kept = os.path.join(KEEP, 'weave')
        os.makedirs(kept, exist_ok=True)
        for f in os.listdir(tech['src']['dir']):        # the script, its data, the module file: "remove" can revert
            q = os.path.join(tech['src']['dir'], f)     # even if the weave output has been rebuilt in the meantime
            if os.path.isfile(q):
                shutil.copy2(q, os.path.join(kept, f))
        m['tech'] = {'weave': tech['src']['dir'], 'script': tech['src']['script'],
                     'script_copy': os.path.join(kept, CU.TECH_SCRIPT), 'module': os.path.join(MDIR, tech['src']['name'])}
        if swap:
            # round 8: the installed round-7 module file is kept here and put back LAST by "remove"
            keep = os.path.join(KEEP, 'swap', tech['src']['name'])
            os.makedirs(os.path.dirname(keep), exist_ok=True)
            shutil.copy2(swap_dst, keep)
            if sha(keep) != sha(swap_dst):
                raise SystemExit('could not keep a copy of %s. Nothing was changed.' % swap_dst)
            m['tech']['swap'] = {'path': swap_dst, 'copy': keep, 'sha': sha(swap_dst)}
    if sky:                             # round 12: the shared building art-define file, kept before it is swapped
        keep = os.path.join(KEEP, 'skyline', SKY.ART_FILE)
        os.makedirs(os.path.dirname(keep), exist_ok=True)
        shutil.copy2(sky['path'], keep)
        if sha(keep) != sky['sha_before'] or sha(sky['path']) != sky['sha_before']:
            raise SystemExit('could not keep a copy of %s (or it changed since the plan). Nothing was changed.' % sky['path'])
        m['skyline'] = {'path': sky['path'], 'copy': keep, 'sha': sky['sha_before'], 'sha_after': sky['sha_after'],
                        'batches': sky['batches'], 'types': sorted(sky['rows'])}
        m['tmp'].append(sky['path'] + TMP)
    if R13.MAP_BATCH in batches:        # round 13: the live map script, kept before DM's replaces it
        keep = os.path.join(KEEP, 'map', 'C2C_Sol.py')
        os.makedirs(os.path.dirname(keep), exist_ok=True)
        had = os.path.isfile(MAP)
        if had:
            shutil.copy2(MAP, keep)
            if sha1(keep) != sha1(MAP):
                raise SystemExit('could not keep a copy of %s. Nothing was changed.' % MAP)
        m['map'] = {'path': MAP, 'had': had, 'copy': keep if had else None, 'sha1': sha1(MAP) if had else None,
                    'name': R13.map_name(MAP), 'src': R13.map_source(), 'sha1_after': sha1(R13.map_source())}
        m['tmp'].append(MAP + TMP)
    if over:                            # Stage G1: every original kept (bytes + sha1 + sha256) before the first copy
        m['over'] = {}
        src_of = dict((d_, s_) for s_, d_ in copies)
        for d, b in over:
            keep = os.path.join(KEEP, 'over', os.path.relpath(d, A))
            os.makedirs(os.path.dirname(keep), exist_ok=True)
            shutil.copy2(d, keep)
            if sha(keep) != sha(d) or sha1(keep) != sha1(d):
                raise SystemExit('could not keep a copy of %s. Nothing was changed.' % d)
            m['over'][d] = {'batch': b, 'copy': keep, 'sha1': sha1(d), 'sha': sha(d),
                            'sha1_staged': sha1(src_of[d]), 'sha_staged': sha(src_of[d])}
    save(m)

    # ---------------------------------------------------------------- copy (module tech file included: module file first)
    ok = True
    try:
        # ------------------------------------------------------------ round 10: the engine first (rebuilt8 without
        # round-10 content plays as rebuilt7g - decision 11 Q7 - so a stop here leaves a game that loads)
        if engine:
            good, line = SU.ensure_variant(MOD, engine['variant'])
            print('  engine unit: ' + line)
            if not good:
                raise SystemExit('the DLL variant could not be had - run "python tools/test_stage.py remove"')
            good, lines = SU.dll_use(MOD, engine['variant'])
            for l in lines:
                print('    ' + l)
            if not good:
                raise SystemExit('the DLL could not be switched to %s - run "python tools/test_stage.py remove"' % engine['variant'])
            kill_point('engine')
        for src, dst in copies:
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            tmp = dst + TMP
            shutil.copy2(src, tmp)      # to a temporary name, compared, then renamed: a damaged model (which crashes
            if os.path.getsize(tmp) != os.path.getsize(src) or sha(tmp) != sha(src):        # the game) is never left
                os.remove(tmp)
                raise SystemExit('COPY FAILED (size / hash differ): %s -> %s' % (src, dst))
            os.replace(tmp, dst)
            if dst == copies[min(9, len(copies) - 1)][1]:
                kill_point('copy')
        for dst, x in writes:
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            with open(dst, 'wb') as f:
                f.write(x)
        kill_point('copied')
        if m.get('map'):                # round 13: DM's map script (the rules module HzDeepTimeRules.py is in place)
            tmp = MAP + TMP
            shutil.copy2(m['map']['src'], tmp)
            if sha1(tmp) != m['map']['sha1_after']:
                os.remove(tmp)
                raise SystemExit('MAP WRITE FAILED: %s - run "python tools/test_stage.py remove"' % tmp)
            os.replace(tmp, MAP)
            print('  map script: %s (%s) replaced by %s (kept copy, put back by "remove")'
                  % (rel(MAP), m['map']['name'], os.path.relpath(m['map']['src'], S)))
            kill_point('map')
        if sky:                         # round 12: after the models are in place (a define never names a missing model)
            tmp = sky['path'] + TMP
            with open(tmp, 'wb') as f:
                f.write(sky['after'])
            if sha(tmp) != sky['sha_after']:
                os.remove(tmp)
                raise SystemExit('SKYLINE WRITE FAILED: %s - run "python tools/test_stage.py remove"' % tmp)
            os.replace(tmp, sky['path'])
            print('  skyline: %s now carries %d wonder models (sha256 %s)' % (SKY.ART_FILE, len(sky['rows']), sky['sha_after'][:12]))
            kill_point('skyline')
        if n_art:
            print('  %d art files copied from the batches\' Assets/art folders' % n_art)
        for n in notes:
            print('  ' + n)
        for relp, b in sorted(integ.PACK_FILES.items()):
            if b in batches and os.path.isfile(os.path.join(A, *relp.split('/'))):
                print('  %s copied' % relp)
        if no_donor:
            print('  no stand-in available for %d pictures (no picture in that folder yet): %s' % (len(no_donor), ', '.join(no_donor[:5])))
        if n_models_missing:
            print('  %d models named by the batches are not staged yet (those resources / features show no model; the '
                  'game names them in resmgr.log): %s%s' % (len(n_models_missing), ', '.join(n_models_missing[:4]),
                                                            ' ...' if len(n_models_missing) > 4 else ''))
        # ------------------------------------------------------------ core patches
        for s in scripts:
            print('  core patch %s: apply' % os.path.relpath(s, S))
            ok = run(s, ['apply']) == 0 and ok
        if do_cp:
            print('  core patch tables: apply %s' % ' '.join(do_cp))
            ok = run(CORE_PATCH, ['apply'] + do_cp) == 0 and ok
        kill_point('scripts')
        # ------------------------------------------------------------ the tech unit: the patch (the module file is in place)
        if tech:
            print('  tech unit: core patch (%s apply)' % CU.TECH_SCRIPT)
            good, lines = CU.tech_apply(MOD, tech['src'], tech['pre'])
            for l in lines:
                print('    ' + l)
            ok = good and ok
        kill_point('tech')
        # ------------------------------------------------------------ the font unit
        if bonus_defs:
            if code_files or CU.font_state(MOD)['kind'] == 'patched':
                # round 8: the base is the textures AS INSTALLED (round 9: also for resource cells alone - BR's row-13
                # glyphs on a game whose fonts the pack has patched; from the originals the installed cells would go) (round 7's resource cells stay painted); only the
                # cells of the staged batches are added - "remove" puts the kept copies back
                base = os.path.join(KEEP, 'font_current')
                os.makedirs(base, exist_ok=True)
                for fn, p in CU.font_paths(MOD):
                    shutil.copy2(p, os.path.join(base, fn))
                orig = base
            else:
                orig = CU.font_originals(MOD, os.path.join(KEEP, 'font_originals'))
            cells, lines, problems = CU.font_plan([d for d in bonus_defs if d not in code_files], orig, standin=True)
            ccells, clines, cprob = CU.font_plan_codes(code_files, orig, standin=True) if code_files else ({}, [], [])
            for l in problems + cprob:
                print('    FONT PROBLEM: ' + l)
            if cells or ccells:
                print('  font unit: %d new resource cells and %d religion / corporation / property cells in GameFont.tga '
                      'and GameFont_75.tga' % (len(cells), len(ccells)))
                for l in lines + clines:
                    print('  ' + l)
                for l in CU.font_install(MOD, CU.font_build_all(orig, cells, ccells)):
                    print('    ' + l)
            else:
                print('  font unit: the batches name no empty glyph cell - fonts left as they are')
                m['fonts'] = False
        kill_point('fonts')
        m['state'] = 'complete' if ok else 'failed'
    finally:
        # what the patches and units really did: a changed file keeps its copy, a new file is ours
        after = dict((p, sha(p)) for p in watch_files(m.get('r10')))
        pinned = set()                  # always compared by "remove", changed or not
        if m.get('engine'):             # round 10: the DLL and its symbols
            for rel_ in SU.ENGINE_FILES:
                q = os.path.join(MOD, *rel_.split('/'))
                pinned |= {q}
        if m['tech']:
            core = os.path.join(MOD, *CU.TECH_CORE)
            pinned |= {core, core + BAK}
        if m['fonts']:
            for fn, p in CU.font_paths(MOD):
                pinned |= {p, p + BAK}
        if m['watch_full']:
            for p in list(m['watch']):
                w = m['watch'][p]
                w['sha_after'] = after.get(p)
                if p in pinned:
                    w['pinned'] = True
                elif w['sha_after'] == w['sha']:
                    if os.path.isfile(w['copy']):
                        os.remove(w['copy'])
                    del m['watch'][p]
            m['watch_full'] = False
        m['created'] += [p for p in sorted(after) if p not in pre_listing and p not in m['created']]
        m['tmp'] = [t for t in m['tmp'] if os.path.exists(t)]
        if m['state'] == 'installing':
            m['state'] = 'failed'
        save(m)
        if art:                         # round 8: the packed pictures are in the game now (or the install failed)
            shutil.rmtree(art['dir'], ignore_errors=True)
    n_changed = sum(1 for w in m['watch'].values() if w.get('sha_after') != w['sha'])
    n_real = sum(1 for s_, d_ in pics if art and os.path.normcase(s_).startswith(os.path.normcase(art['dir'])))
    print('test install: %d files (%d pictures: %d painted, %d stand-ins copied from existing pictures; generated art '
          'defines: %d buildings, %d resources, %d splashes - %d of them with their painted picture); %d mod files changed '
          '(copies kept)' % (len(m['created']), len(pics), n_real, len(pics) - n_real, len(bld), len(bon), len(mov),
                             sum(1 for t in bld if art and t in art['buttons']) + sum(1 for t in mov if art and t in art['movies']),
                             n_changed))
    if tech:
        for l in CU.tech_state(MOD)['lines']:
            print('  tech unit: ' + l)
    if m.get('over'):
        print('  --over-installed: %d installed files replaced by the staged bytes (%d of them differ; originals kept in '
              '%s)' % (len(m['over']), sum(1 for w in m['over'].values() if w['sha1'] != w['sha1_staged']),
                       os.path.join(KEEP, 'over')))
    if not ok:
        print('  A CORE PATCH OR UNIT FAILED - run "python tools/test_stage.py remove" to take everything out again')
        raise SystemExit(1)


def load_manifest():
    m = json.load(open(MAN))
    if isinstance(m, list):           # before round 6: a plain list of created files
        m = {'created': m, 'patched': {}, 'batches': [], 'ay': False, 'core_patch': []}
    return m


def leftovers(m):
    """Files below the watched folders that the test install left and the manifest does not list: temporary files of
    an interrupted write and - after an install that was killed before it could record them - the backups its
    patches made (every *.pre-horizons.bak that was not there when the install began)."""
    out = []
    listed = set(m.get('created', []))
    known = set(m.get('watch') or {})
    for parts in WATCH_DIRS:
        for base, dirs, files in os.walk(os.path.join(A, *parts)):
            for f in files:
                p = os.path.join(base, f)
                if p in listed:
                    continue
                if f.endswith(TMP) or (m.get('watch_full') and f.endswith(BAK) and p not in known):
                    out.append(p)
    if m.get('r10'):            # round 10: backups beside the core files outside the watched folders
        for p in r10_watch():
            if p.endswith(BAK) and p not in listed and m.get('watch_full') and p not in known and p not in out:
                out.append(p)
        for rel_ in [r for r, why in SU.CORE_FILES] + list(SU.ENGINE_FILES):
            q = os.path.join(MOD, *rel_.split('/')) + TMP
            if os.path.isfile(q) and q not in out:
                out.append(q)
    return out


def remove():
    if not os.path.exists(MAN):
        print('no test install in place')
        return
    if game_running():
        raise SystemExit('the game is running')
    m = load_manifest()
    files = m['created']
    problems = 0
    if m.get('state') in ('installing', 'failed'):
        print('  the test install did not finish (state: %s) - taking out whatever it left' % m['state'])
    # round 12 Act II: the shared building art-define file goes back FIRST and is verified - only then may the models it
    # names be deleted (an art define naming a missing model can crash the game); nothing else is done if it fails
    sk = m.get('skyline')
    if sk:
        cur = sha(sk['path'])
        if cur != sk['sha']:
            if cur is not None and cur != sk['sha_after']:
                conflict_ = MAN[:-len('_manifest.json')] + '_conflict_' + time.strftime('%Y%m%d_%H%M%S')
                os.makedirs(conflict_, exist_ok=True)
                shutil.copy2(sk['path'], os.path.join(conflict_, SKY.ART_FILE))
                print('  NOTE: %s was changed by something else during the test install - that version is kept in %s'
                      % (rel(sk['path']), conflict_))
            if os.path.isfile(sk['copy']) and sha(sk['copy']) == sk['sha']:
                CU.copy_exact(sk['copy'], sk['path'])
        if sha(sk['path']) != sk['sha']:
            raise SystemExit('  skyline: %s could NOT be put back (kept copy %s missing or damaged) - nothing else was '
                             'removed; fix it and run "remove" again' % (rel(sk['path']), sk['copy']))
        print('  skyline: %s VERIFIED byte-identical to before the test install (sha256 %s)' % (rel(sk['path']), sk['sha'][:12]))
    # round 13: DM's map script - the map from before the stage back FIRST, verified byte for byte
    mp = m.get('map')
    if mp:
        if mp['had']:
            cur = sha1(mp['path'])
            if cur != mp['sha1']:
                if cur is not None and cur != mp['sha1_after']:
                    conflict_ = MAN[:-len('_manifest.json')] + '_conflict_' + time.strftime('%Y%m%d_%H%M%S')
                    os.makedirs(conflict_, exist_ok=True)
                    shutil.copy2(mp['path'], os.path.join(conflict_, 'C2C_Sol.py'))
                    print('  NOTE: %s was changed by something else during the test install - that version is kept in %s'
                          % (rel(mp['path']), conflict_))
                if os.path.isfile(mp['copy']) and sha1(mp['copy']) == mp['sha1']:
                    CU.copy_exact(mp['copy'], mp['path'])
            if sha1(mp['path']) != mp['sha1']:
                raise SystemExit('  map script: %s could NOT be put back (kept copy %s missing or damaged) - nothing else '
                                 'was removed; fix it and run "remove" again' % (rel(mp['path']), mp['copy']))
            print('  map script: %s VERIFIED byte-identical to before the test install (%s, sha1 %s)'
                  % (rel(mp['path']), R13.map_name(mp['path']), mp['sha1'][:12]))
        elif os.path.isfile(mp['path']):
            os.remove(mp['path'])
            print('  map script: %s removed (there was none before the stage)' % rel(mp['path']))
    # Stage G1 (--over-installed): the installed files the stage replaced go back FIRST, each verified by sha1 + sha256;
    # nothing else is done while one fails (run "remove" again after fixing it); a re-run skips those already back
    ov = m.get('over') or {}
    if ov:
        bad, back, kept_same = [], 0, 0
        for p, w in sorted(ov.items()):
            if sha1(p) == w['sha1'] and sha(p) == w['sha']:
                kept_same += 1
                # same bytes (staged = installed, or put back already): the time stamp of the original comes back
                # too (G1 real use: a re-staged texture of the same bytes left the installed one "touched")
                if os.path.isfile(w['copy']) and sha1(w['copy']) == w['sha1']:
                    try:
                        shutil.copystat(w['copy'], p)
                    except OSError:
                        pass
            else:
                cur = sha(p)
                if cur is not None and cur != w['sha_staged']:
                    conflict_ = MAN[:-len('_manifest.json')] + '_conflict_' + time.strftime('%Y%m%d_%H%M%S')
                    q = os.path.join(conflict_, os.path.relpath(p, A))
                    os.makedirs(os.path.dirname(q), exist_ok=True)
                    shutil.copy2(p, q)
                    print('  NOTE: %s was changed by something else during the test install - that version is kept as %s'
                          % (rel(p), q))
                if os.path.isfile(w['copy']) and sha1(w['copy']) == w['sha1'] and sha(w['copy']) == w['sha']:
                    CU.copy_exact(w['copy'], p)
                    back += 1
                kill_point('over_restore')
            if sha1(p) != w['sha1'] or sha(p) != w['sha']:
                bad.append(p)
        if bad:
            for p in bad:
                print('  over-installed: %s could NOT be put back (kept copy %s missing or damaged)' % (rel(p), ov[p]['copy']))
            raise SystemExit('  %d replaced installed files are not back - nothing else was removed; fix it and run '
                             '"remove" again' % len(bad))
        print('  over-installed: %d replaced installed files VERIFIED byte-identical to before the test install (sha1 + '
              'sha256; %d put back now, %d needed nothing: same bytes as staged, or back already)' % (len(ov), back, kept_same))
    # watched files: round 7 manifests carry 'watch'; round 6 ones 'patched' {path: {copy, sha_before, sha_after}}
    watch = dict(m.get('watch') or {})
    for p, info in (m.get('patched') or {}).items():
        watch[p] = {'copy': info['copy'], 'sha': info['sha_before'], 'sha_after': info.get('sha_after')}
    # a file somebody else changed while the test was installed: keep that version aside before anything is put back
    conflict = MAN[:-len('_manifest.json')] + '_conflict_' + time.strftime('%Y%m%d_%H%M%S')
    for p, w in sorted(watch.items()):
        cur = sha(p)
        if cur is not None and cur != w['sha'] and w.get('sha_after') is not None and cur != w['sha_after']:
            dst = os.path.join(conflict, os.path.relpath(p, A))
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copy2(p, dst)
            gov = GOV_BLOCK.search(open(p, 'rb').read().decode('latin-1')) is not None
            gov_was = os.path.isfile(w['copy']) and GOV_BLOCK.search(open(w['copy'], 'rb').read().decode('latin-1')) is not None
            print('  NOTE: %s was changed by something else during the test install%s - that version is kept as %s' % (
                rel(p), (' (the city governor was %s)' % ('installed' if gov else 'removed')) if gov != gov_was else '', dst))
    # 0. round 10: the DLL that was in use before the stage (the watched copies below then check it byte for byte)
    eng = m.get('engine')
    if eng:
        before = eng.get('before')
        if before and before not in ('unknown', 'missing'):
            good, lines = SU.dll_use(MOD, before)
            print('  engine unit: back to %s%s' % (before, '' if good else ' - FAILED (the kept copy is put back below)'))
            for l in lines:
                print('    ' + l)
        else:
            print('  engine unit: the DLL in use before the stage was no known variant - the kept copy is put back below')
    # 1. reverts: the tech patch first (the patch comes off before the module file goes), then the Python patches
    tech = m.get('tech')
    if tech:
        script = tech['script'] if os.path.isfile(tech['script']) and sha(tech['script']) == sha(tech['script_copy']) else tech['script_copy']
        print('  tech unit: revert the core patch (%s)' % ('the weave\'s script' if script == tech['script'] else
                                                         'the copy of the weave output kept at install: the output has changed since'))
        good, lines = CU.tech_revert(MOD, script)
        for l in lines:
            print('    ' + l)
        problems += 0 if good else 1
    if m.get('fonts'):
        for fn, p in CU.font_paths(MOD):
            w = watch.get(p)
            if w and sha(p) != w['sha'] and os.path.isfile(w['copy']) and sha(w['copy']) == w['sha']:
                CU.copy_exact(w['copy'], p)
                print('  font unit: %s put back from the copy taken at install' % fn)
    if m.get('core_patch'):
        print('  core patch tables: revert %s' % ' '.join(m['core_patch']))
        run(CORE_PATCH, ['revert'] + m['core_patch'])
    scripts = list(m.get('scripts') or [])
    if m.get('ay') and not scripts:         # a round 6 manifest
        scripts = [os.path.join(S, 'staging', 'AY', '_work', 'apply_core_patch_ay.py')]
    for s in reversed(scripts):
        if os.path.exists(s):
            print('  core patch %s: revert' % os.path.relpath(s, S))
            run(s, ['revert'])
        else:
            print('  core patch %s is no longer there - the kept copies decide' % s)
    # 2. every file the install changed must be exactly as before; the kept copy is put back otherwise
    same = 0
    for p, w in sorted(watch.items()):
        cur = sha(p)
        if cur == w['sha']:
            same += 1
            if os.path.isfile(w['copy']) and cur is not None:
                try:
                    shutil.copystat(w['copy'], p)       # a file a patch wrote back gets its old time back too
                except OSError:
                    pass
            if not m.get('watch_full'):
                print('  %s: byte-identical to before the test install' % rel(p))
            continue
        if not os.path.isfile(w['copy']) or sha(w['copy']) != w['sha']:
            problems += 1
            print('  %s: DIFFERS from before the test install and its kept copy is missing or damaged - NOT restored' % rel(p))
            continue
        # round 12: the city governor was installed or removed during the stage - the file is the copy from before
        # the stage apart from the governor's blocks: the stage's own changes are out, the governor's state stays
        if cur is not None and governor_only_diff(p, w['copy']):
            same += 1
            print('  %s: identical to before the test install apart from the city governor\'s blocks (installed / removed '
                  'during the stage - kept as they are now)' % rel(p))
            continue
        CU.copy_exact(w['copy'], p)
        if sha(p) == w['sha']:
            print('  %s: the revert left differences - RESTORED from the copy taken at install (now byte-identical)' % rel(p))
        else:
            problems += 1
            print('  %s: could NOT be restored' % rel(p))
    if m.get('watch_full'):
        print('  %d of %d watched mod files are byte-identical to before the test install' % (same, len(watch)))
    # 3. the files the install created. The module tech file goes last, and only if the core tech file no longer
    #    names its technologies (patched core file without the module file = crash at game start)
    n = 0
    module = tech['module'] if tech else None
    swapped = (tech or {}).get('swap')
    if swapped:
        module = None                   # round 8: not created by the test - the round-7 file comes back after the files go
    if module and os.path.isfile(module) and CU.tech_state(MOD)['foreign']:
        problems += 1
        print('  %s is KEPT: the core tech file still names its technologies (see above)' % rel(module))
        files = [p for p in files if p != module]
    elif module:
        files = [p for p in files if p != module] + [module]
    for p in files + m.get('tmp', []):
        for q in ((p, p + 'c', p + 'o') if p.lower().endswith('.py') else (p,)):
            if os.path.isfile(q):
                os.remove(q)
                n += 1
    for p in leftovers(m):
        os.remove(p)
        n += 1
        print('  removed %s (left by the test install)' % rel(p))
    # round 6 extension: folders under Assets/art that the removed files leave empty (never Assets/art itself)
    art_root = os.path.normcase(os.path.join(A, 'art'))
    gone = 0
    for p in sorted(files, key=len, reverse=True):
        d = os.path.dirname(p)
        while os.path.normcase(d).startswith(art_root + os.sep) and os.path.isdir(d) and not os.listdir(d):
            os.rmdir(d)
            gone += 1
            d = os.path.dirname(d)
    # round 8: the round-7 module tech file comes back last (the core file is the round-7 one again since step 2)
    if swapped:
        if os.path.isfile(swapped['copy']) and sha(swapped['copy']) == swapped['sha']:
            if sha(swapped['path']) != swapped['sha']:
                CU.copy_exact(swapped['copy'], swapped['path'])
            print('  tech unit: the round-%s module tech file is back (%s)' % (
                '14' if m.get('r15') else '12' if m.get('r14') else '11' if m.get('r12') else '8' if m.get('r11') else '7',
                'VERIFIED byte-identical' if sha(swapped['path']) == swapped['sha'] else 'NOT AS BEFORE'))
            problems += 0 if sha(swapped['path']) == swapped['sha'] else 1
            # round 11: the round-8 unit that comes back is also the ARCHIVED one (tools/tech_units/r8)
            # round 12: the round-11 unit that comes back is the ARCHIVED one (tools/tech_units/r11)
            # round 14: the round-12 unit that comes back is the ARCHIVED one (tools/tech_units/r12)
            # round 15: the round-14 unit that comes back is the ARCHIVED one (tools/tech_units/r14)
            if m.get('r11') or m.get('r12') or m.get('r14') or m.get('r15'):
                udir_, nm_ = (CU.R14_UNIT, '14') if m.get('r15') else (CU.R12_UNIT, '12') if m.get('r14') else ((CU.R11_UNIT, '11') if m.get('r12') else
                                                                       (CU.R8_UNIT, '8'))
                meta8 = CU.unit_meta(udir_)
                core_ = os.path.join(MOD, *CU.TECH_CORE)
                ok8 = bool(meta8) and sha(swapped['path']) == meta8.get('module_sha') and sha(core_) == meta8.get('core_sha')
                print('  tech unit: = the archived round-%s unit in tools/tech_units/r%s (module and core file): %s'
                      % (nm_, nm_, 'VERIFIED' if ok8 else 'NO - compare by hand (the kept copies above are what was in the game)'))
        else:
            problems += 1
            print('  tech unit: the kept round-7 module tech file is missing or damaged - NOT restored (%s)' % swapped['copy'])
    # 4. the units must be back where they were: compared with the hashes taken before the install
    if tech:
        st = CU.tech_state(MOD)
        core = os.path.join(MOD, *CU.TECH_CORE)
        okc = st['kind'] == ('installed' if swapped else 'absent') and sha(core) == watch.get(core, {}).get('sha') and \
            os.path.exists(core + BAK) == (core + BAK in watch)
        problems += 0 if okc else 1
        print('  core tech file: %s (%d bytes, sha256 %s)' % (
            'VERIFIED byte-identical to before the test install' if okc else 'NOT AS BEFORE - ' + '; '.join(st['lines']),
            os.path.getsize(core), sha(core)[:16]))
    if m.get('fonts'):
        for fn, p in CU.font_paths(MOD):
            okf = sha(p) == watch.get(p, {}).get('sha') and os.path.exists(p + BAK) == (p + BAK in watch)
            problems += 0 if okf else 1
            print('  %s: %s (%d bytes, sha256 %s)' % (fn, 'VERIFIED byte-identical to before the test install' if okf
                                                    else 'NOT AS BEFORE', os.path.getsize(p), sha(p)[:16]))
    if problems:
        print('test install NOT fully removed: %d problems above. The manifest and the kept copies stay in place (%s); '
              'fix the cause and run "remove" again.' % (problems, KEEP))
        raise SystemExit(1)
    if os.path.isdir(KEEP):
        shutil.rmtree(KEEP)
    os.remove(MAN)
    print('test install removed: %d files, %d empty art folders, %d changed mod files checked' % (n, gone, len(watch)))


def status():
    if not os.path.exists(MAN):
        print('no test install in place')
        return
    m = load_manifest()
    print('batches: %s' % (' '.join(m['batches']) or '(older manifest: not recorded)'))
    if m.get('state'):
        print('state: %s%s' % (m['state'], '' if m['state'] == 'complete' else '  <- the install did not finish: run "remove"'))
    print('files created: %d (still present: %d)' % (len(m['created']), sum(1 for p in m['created'] if os.path.isfile(p))))
    for p, w in sorted((m.get('over') or {}).items()):       # Stage G1: installed files the stage replaced
        cur = sha1(p)
        print('swapped (%s): %s  installed sha1 %s -> staged %s  (%s)' % (
            w['batch'], rel(p), w['sha1'][:12], w['sha1_staged'][:12],
            'staged bytes in place' if cur == w['sha1_staged'] else
            ('as before the test install' if cur == w['sha1'] else 'CHANGED since')))
    for p, info in sorted((m.get('patched') or {}).items()):
        print('patched: %s (%s)' % (rel(p), 'as patched' if sha(p) == info['sha_after'] else 'CHANGED since'))
    for p, w in sorted((m.get('watch') or {}).items()):
        cur = sha(p)
        print('changed: %s (%s)' % (rel(p), 'as installed' if cur == w.get('sha_after') else
                                    ('as before the test install' if cur == w['sha'] else 'CHANGED since')))
    if m.get('tech'):
        print('tech unit (weave output %s):' % m['tech']['weave'])
        for l in CU.tech_state(MOD)['lines']:
            print('  ' + l)
    if m.get('fonts'):
        for l in CU.font_state(MOD)['lines']:
            print('  font ' + l)
    if m.get('skyline'):
        sk, cur = m['skyline'], sha(m['skyline']['path'])
        print('skyline (%s): %s %s, %d wonder models (%s)' % (' '.join(sk['batches']), rel(sk['path']),
              'as installed' if cur == sk['sha_after'] else ('as before the test install' if cur == sk['sha'] else 'CHANGED since'),
              len(sk['types']), ', '.join(sk['types'])))
    if m.get('map'):
        print('map script: %s now %s; before the stage %s' % (rel(m['map']['path']), R13.map_name(m['map']['path']),
                                                               m['map']['name']))
    if m.get('engine'):
        cur, h = SU.dll_in_use(MOD)
        print('engine unit: %s in use (sha1 %s); the stage asked for %s; before the stage: %s' % (
            cur, (h or '?')[:12], m['engine']['variant'], m['engine']['before']))


if __name__ == '__main__':
    argv = sys.argv[1:]
    weave = None
    if '--weave' in argv:
        i = argv.index('--weave')
        weave = argv[i + 1]
        del argv[i:i + 2]
    if '--dll' in argv:                 # round 10: --dll <variant> -> the flag --dll=<variant>
        i = argv.index('--dll')
        argv[i:i + 2] = ['--dll=' + argv[i + 1]]
    flags = [a for a in argv if a.startswith('--')]
    args = [a for a in argv if not a.startswith('--')]
    if '--r17-unit' in flags:           # round 17: the whole unit by one flag
        args = args + [b for b in integrate_mod().R17_UNIT if b not in [a.upper() for a in args]]
    if '--r16-unit' in flags:           # round 16: the whole unit by one flag
        args = args + [b for b in integrate_mod().R16_UNIT if b not in [a.upper() for a in args]]
    if '--r15-unit' in flags:           # round 15: the whole unit by one flag
        args = args + [b for b in integrate_mod().R15_UNIT if b not in [a.upper() for a in args]]
    if '--r14-unit' in flags:           # round 14: the whole unit by one flag
        args = args + [b for b in integrate_mod().R14_UNIT if b not in [a.upper() for a in args]]
    if args and args[0] == 'install' and (len(args) > 1 or '--tech-unit' in flags):
        install([b.upper() for b in args[1:]], flags, weave)
    elif args == ['remove']:
        remove()
    elif args == ['status']:
        status()
    else:
        raise SystemExit(__doc__)
