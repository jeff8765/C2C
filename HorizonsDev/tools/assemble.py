# -*- coding: utf-8 -*-
"""One-shot final assembly of the Horizons pack (everything except the install itself).

    python tools/assemble.py [map] [--keep-going] [--no-pack-models] [--no-weave] [--no-rehome] [--standins] [--no-r10] [--dll <name>]
                             [--no-r12 | --r12-acts=I,II,III]     (round 12: which acts of round 12 final/ carries)
                             [--no-r13 | --r13-acts=I,II,III]     (round 13: which acts; DT goes with any of them;
                                                                   with DM the map is v4 and must not be named otherwise)
                             [--no-r14]                           (round 14: the whole round or nothing)
                             [--no-r15]                           (round 15: the whole round or nothing)
                             [--no-r16]                           (round 16: the whole round or nothing)
                             [--no-r17]                           (round 17: the whole round or nothing)

Round 15 "The Long Voyages" (r14-tools, Stage B; content/r15/INSTALL_R15.md): when the round-15 unit is staged (the
mirror HZ/staging/<B> of content/r15/staging, tools/hz_r15.py) and not --no-r15: the weave is round 15's
(content/r15/weave/techweave.py emit + verify; the SIXTH generation, round 14's emit is not run), the eight batches are
validated TOGETHER by content/r15/tools/validate_r15.py on the authors' tree, LV's core patch is checked against the
game (tools/apply_core_patch_lv.py check), the art pack takes the round-15 pictures (--no-r15 otherwise).

Round 16 "sunward" (r16-census, Stage B; content/r16/INSTALL_R16.md): when the round-16 unit is staged (the mirror
HZ/staging/<B> of content/r16/staging, tools/hz_r16.py) and not --no-r16: the six batches are validated TOGETHER by
content/r16/tools/validate_r16.py on the authors' tree, SW's core patch is checked against the game
(tools/apply_core_patch_sw.py check), the art pack takes the round-16 pictures (--no-r16 otherwise). No weave of its
own (round 16 has no technology). An installed round 15 whose staged files equal the game's is not validated again.

Round 17 "Mosaic" (r17-tools, Stage B; content/r17/INSTALL_R17.md): when the round-17 unit is staged (the mirror
HZ/staging/<B> of content/r17/staging, tools/hz_r17.py) and not --no-r17: the twelve batches are validated TOGETHER
by content/r17/tools/validate_r17.py on the authors' tree, the art pack takes the round-17 pictures and writes the
movie defines of its World and National Wonders (--no-r17 otherwise). No weave, Python or core patch. An installed
round 16 whose staged files equal the game's is not validated again.

Round 14 "Cavalcade" (r14-tools, Stage B proper, 2026-12-06; content/r14/INSTALL_R14.md): when the round-14 unit is
staged (the mirror HZ/staging/<B> of content/r14/staging, tools/hz_r14.py) and not --no-r14: the weave is round 14's
(content/r14/weave/techweave.py emit + verify; the FIFTH generation of the tech unit, round 12's emit is not run), the
41 batches are validated TOGETHER by content/r14/tools/validate_r14.py on the authors' tree (the mirror is byte-checked
by gather), the art pack takes the round-14 pictures (art/build_art.py, --no-r14 otherwise).

    map = v3 (default since round 6) | v2 | fallback | none      which Sol map script to stage into final/PrivateMaps
          (v3 = revision 3: the Horizons Earth natural wonders are placed after fixEarthClimate through HzAtlas; without
          HzAtlas it is revision 2 exactly - mapfix/v3/proofs/compare_v2_v3.txt)
    --keep-going                              dry runs: run every step even after a failure and list all failures at
                                              the end (exit code 1 if any); the default stops at the first failure
    --no-pack-models                          use the 3D models and feature art defines exactly as staged (do not run
                                              art3d/pack_models.py - e.g. while models are being reworked in art3d/out)
    --no-weave                                round 7: use content/r7/weave/out exactly as it is (do not run
                                              techweave.py emit; verify still runs)
    --no-rehome                               round 7: use the staged re-home merge entries as they are (do not run
                                              tools/rehome_apply.py)

Steps: idempotent coordinator fixes -> catalogue pages -> guide pages of rounds 2-6 (round 7: tools/gen_ty.py, if it
exists) -> round-6 3D models (art3d/pack_models.py: feature art defines + model files into staging/AN, staging/AS) ->
round 7, the weave: content/r7/weave/techweave.py emit (the module tech file, the patch of the core tech file and the
placeholder texts into content/r7/weave/out) and verify; tools/rehome_apply.py apply (the accepted re-homes of
content/r7/rehome_accepted.tsv: merge entries into staging/TX, marked PrereqTech lines in the pack's own earlier
batches) -> validation of every staged round-6 and round-7 batch on its own (the batch that fails is named) ->
gather (round 7: with the tech unit from the weave output) -> pack art -> retrofit splashes -> fonts (round 7: the
game font textures with the resource glyph cells) -> art check -> validate final -> stage map -> install plan (incl.
the core-patch checks and the tech unit's preflight on a scratch copy).
Stops at the first failing step and says which step (and, where it can tell, which batch) failed.
Afterwards: python tools/integrate.py install

Round 8 "Crescendo" (2026-11-15), when any round-8 batch (integrate.R8_BATCHES) is staged:
  * batch DA's tables: staging/DA/_work/gen_da_data.py (HzCrescendoData.py from the staged batches); the round-8 guide
    pages tools/gen_ky.py once it exists;
  * the weave is round 8's: content/r8/weave/techweave.py emit + verify (--no-weave: use content/r8/weave/out as it is)
    INSTEAD of round 7's - round 7's unit then comes from nowhere: gather takes the round-8 unit, which holds round 7's
    141 technologies unchanged;
  * re-homes: round 7's rehome_apply.py apply as before, then tools/rehome_apply_r8.py apply (content/r8/
    rehome_accepted_r8.tsv; skipped with a note while the table does not exist; --no-rehome skips both);
  * the round-8 batches are validated together by the round-8 validator (tools/validate_r8.py, while it is not moved
    there content/r8/tools_wip/validate_r8.py), and final/ too;
  * --standins: pack art fills every round-8 picture that is not painted yet with a neutral stand-in (art/build_art.py
    pack --standins; listed in final/STANDINS.txt) - for test stages and a first install before the painters finish.

Round 9 "Firmament" (2026-11-16), when any round-9 batch (integrate.R9_BATCHES) is staged:
  * no technologies: the tech unit stays round 8's (round 8's weave runs or is reused as before - --no-weave);
  * the round-9 guide pages tools/gen_bk.py (batch BK) are generated after the re-homes, like gen_ky.py;
  * every round-9 batch is validated TOGETHER by tools/validate_r9.py (one process); the support batches BA (the
    round's Python) and BK (the guide) by its rule R9-F6 and the base checks; gather writes final/'s HzTapestry.py
    patched by DA and then by BA (staging/BA/_work/apply_core_patch_ba.py patch_text), as the install leaves it;
  * --standins also reaches gather: BR's resource models that are not delivered get donor models in final/'s copy of
    the art define (integrate.DONOR_MODELS; final/MODEL_STANDINS.txt), and the fonts take a stand-in disc for a BR
    glyph that is neither painted nor has a painted icon to reduce.

Round 10 "Strata" (2026-11-16/17, r10-tools; tools/R10_TOOLS.md), when any round-10 batch (integrate.R10_BATCHES) is
staged:
  * every round-10 batch is validated TOGETHER by tools/validate_r10.py (the round-9 validator taught the layer tags,
    plus the layer checks C1-C4 of content/r10 - one process);
  * gather generates the plot-art file into final/strata (against the original live file of the game it is assembled
    for: HZ_MOD_ROOT or the game) and edits final/'s HzAtlas.py; the batches' generators are NOT run here (the writers
    run them; batch GK's guide reads the other batches when gen_gk.py runs);
  * --no-r10 (or HZ_NO_R10=1) leaves round 10 out of final/ (a round-9 re-assembly while round 10 is staged).

Round 11 "Grandeur" (2026-11-28, tools-B; tools/R11_TOOLS.md, tools/INSTALL_PLAN_R11.md), when any round-11 batch
(integrate.R11_BATCHES = content/r11/BATCHES_R11.tsv) is staged and neither --no-r11 nor --no-r10 is given:
  * the technology plan must be FINAL (content/r11/TECH_PLAN_R11.final) - else the step "round 11 technology plan"
    fails (assemble with --no-r11 meanwhile);
  * the weave is round 11's: content/r11/weave/techweave.py emit + verify (profile r11; --no-weave: content/r11/weave/out
    as it is) INSTEAD of round 8's - gather takes the round-11 unit, which holds round 8's 316 technologies unchanged;
  * re-homes: rounds 7 and 8 as before, then tools/rehome_apply_r11.py accept + apply (content/r11/rehome_accepted_r11.tsv
    from rehome_check_r11.py --all; merge entries into staging/LG, marked lines "hz-rehome r11");
  * the guide pages of batch KZ: tools/gen_kz.py once it exists;
  * every staged round-11 batch is validated TOGETHER by tools/validate_r11.py; round 10 (like round 9 since round 10) is
    not validated again when every staged round-10 file is byte-identical to the installed game's;
  * --no-r11 (or HZ_NO_R11=1) leaves round 11 out of final/ AND out of the art pack: the assembly is then the round-10
    one it was before round 11 (proof in tools/R11_TOOLS.md).
"""
import os, re, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
S = os.path.dirname(HERE)
PY = sys.executable
FINAL = os.environ.get('HZ_FINAL_ROOT') or os.path.join(S, 'final')     # r12-tools: HZ_FINAL_ROOT = assemble into another folder (as integrate.py)
KEEP_GOING = '--keep-going' in sys.argv
FAILED = []
R6 = ('AN', 'AS', 'AB', 'AV', 'AW', 'AY', 'AP', 'AQ', 'AA', 'AO', 'AX', 'AG')
WEAVE = os.path.join(S, 'content', 'r7', 'weave')
WEAVE_R8 = os.path.join(S, 'content', 'r8', 'weave')
WEAVE_R11 = os.path.join(S, 'content', 'r11', 'weave')         # round 11 (2026-11-28): the third generation
WEAVE_R12 = os.path.join(S, 'content', 'r12', 'weave')         # round 12 (2026-12-01, r12-tools): the fourth (Act I)
WEAVE_R14 = os.path.join(S, 'content', 'r14', 'weave')         # round 14 (2026-12-06, r14-tools): the fifth
VALIDATE_R14 = os.path.join(S, 'content', 'r14', 'tools', 'validate_r14.py')
WEAVE_R15 = os.path.join(S, 'content', 'r15', 'weave')         # round 15 (r14-tools): the sixth generation
VALIDATE_R15 = os.path.join(S, 'content', 'r15', 'tools', 'validate_r15.py')
VALIDATE_R16 = os.path.join(S, 'content', 'r16', 'tools', 'validate_r16.py')   # round 16 (r16-census)
VALIDATE_R17 = os.path.join(S, 'content', 'r17', 'tools', 'validate_r17.py')   # round 17 (r17-tools)


def rehomes_r12(r12a1):
    """Round 12 (r12-tools): the decided re-homes onto round-12 technologies (content/r12/rehome_r12.tsv, marked lines
    "hz-rehome r12" in earlier batches' staged XML; tools/rehome_r12.py) - only with Act I in the assembly (gather takes
    the marks back in final/ otherwise)."""
    if not r12a1:
        return
    if '--no-rehome' in sys.argv:
        print('\n=== round 12 re-homes: --no-rehome - the staged lines are used as they are')
    elif not os.path.exists(os.path.join(S, 'content', 'r12', 'rehome_r12.tsv')):
        print('\n=== round 12 re-homes: content\\r12\\rehome_r12.tsv does not exist - NO re-home in this assembly')
    else:
        run('round 12 re-homes (tools/rehome_r12.py apply)', [os.path.join('tools', 'rehome_r12.py'), 'apply'], batch='KT')


SNAP = os.path.join(S, 'backups', 'assemble_staging_snapshot')


def _pid_alive(pid):
    """True while process pid runs (Windows: OpenProcess + GetExitCodeProcess; never os.kill, which terminates there)."""
    try:
        import ctypes
        k = ctypes.windll.kernel32
        h = k.OpenProcess(0x1000, False, int(pid))          # PROCESS_QUERY_LIMITED_INFORMATION
        if not h:
            return False
        code = ctypes.c_ulong()
        ok = k.GetExitCodeProcess(h, ctypes.byref(code))
        k.CloseHandle(h)
        return bool(ok) and code.value == 259                # STILL_ACTIVE
    except Exception:
        return False


def _tree(root):
    out = {}
    for d, _, fs in os.walk(root):
        for f in fs:
            p = os.path.join(d, f)
            out[os.path.relpath(p, root)] = p
    return out


# 2026-12-02 (r12-tools, after the Stage E dry run): the staged batches the assembly's OWN steps write - the guide-page
# generators (gen_xx XX, gen_xb XB, gen_xy XY, gen_og OG, gen_qg QG, gen_sg SG, gen_ag AG, gen_ty TY, gen_ky KY, gen_bk BK,
# gen_kz KZ, gen_kx KX, DA's tables), the re-home merge files (TX, DA, LG), the legacy anchors (HP, HI), the Sol 12 page
# (PD) and round 6's model pack (AN, AS). Any other staged file that changed during the assembly was changed by SOMEONE
# ELSE (an author or a painter working at the same time - 08:2x KS's stage-feature models were reverted this way): it
# is left as it is and listed, never put back. Exception: a file whose only differing lines carry a re-home mark
# ("hz-rehome") is the re-home step's own work in an earlier batch's file and is put back.
ASM_WRITERS = ('XX', 'XB', 'XY', 'OG', 'QG', 'SG', 'AG', 'TY', 'KY', 'BK', 'KZ', 'KX', 'DA', 'TX', 'LG', 'HP', 'HI', 'PD',
               'AN', 'AS', 'DX')      # round 13: DX = tools/gen_dx.py, run by the assembly (step 'round 13 guide pages')


def _assembly_wrote(rel, old, new):
    if rel.split(os.sep)[0] in ASM_WRITERS:
        return True
    if old is None or new is None:
        return False
    a, b = old.split(b'\n'), new.split(b'\n')
    return len(a) == len(b) and all(x == y or b'hz-rehome' in x or b'hz-rehome' in y for x, y in zip(a, b))


def staging_restore(label):
    """Put staging/ back to the snapshot taken at the start of the assembly: files the assembly's own steps changed get
    their bytes (and time) back, files they created are deleted (and the folders, when empty); the bytes replaced are
    kept in backups/assemble_staging_undone/<time>/. Changes by anyone else are left (ASM_WRITERS). -> number put back."""
    import time
    snap = os.path.join(SNAP, 'staging')
    stg = os.path.join(S, 'staging')
    if not os.path.isdir(snap):
        return 0
    before, now = _tree(snap), _tree(stg)
    fixed, foreign = [], []
    undone = os.path.join(S, 'backups', 'assemble_staging_undone', time.strftime('%Y%m%d_%H%M%S'))

    def keep(rel):
        dst = os.path.join(undone, rel)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy2(now[rel], dst)
    for rel, sp in before.items():
        cp = os.path.join(stg, rel)
        old = open(sp, 'rb').read()
        new = open(cp, 'rb').read() if rel in now else None
        if new == old:
            continue
        if not _assembly_wrote(rel, old, new):
            foreign.append(('changed ' if rel in now else 'deleted ') + rel)
            continue
        if rel in now:
            keep(rel)
        os.makedirs(os.path.dirname(cp), exist_ok=True)
        shutil.copy2(sp, cp)
        fixed.append(('restored' if rel in now else 're-created') + ' ' + rel)
    for rel in sorted(set(now) - set(before)):
        if not _assembly_wrote(rel, None, None):
            foreign.append('new ' + rel)
            continue
        keep(rel)
        os.remove(now[rel])
        fixed.append('deleted ' + rel)
    if foreign:
        print('\n=== staging: %d paths changed DURING the assembly outside its own steps - left as they are (someone '
              'else\'s work; final/ may hold either version): %s%s' % (len(foreign), ', '.join(foreign[:6]),
                                                                       ' ...' if len(foreign) > 6 else ''))
        fixed_note = ['', 'LEFT AS THEY ARE (changed by someone else during the assembly):'] + foreign
    else:
        fixed_note = []
    for d, ds, fs in sorted(os.walk(stg), key=lambda t: -len(t[0])):
        rel = os.path.relpath(d, stg)
        if rel != '.' and not os.listdir(d) and not os.path.isdir(os.path.join(snap, rel)):
            os.rmdir(d)
    with open(os.path.join(S, 'backups', 'assemble_staging_restore.log'), 'w', encoding='utf-8') as f:
        f.write('%s\n%d paths put back (replaced bytes kept in %s)\n%s\n' % (label, len(fixed), undone, '\n'.join(fixed + fixed_note)))
    print('\n=== staging put back to the state before the assembly (%s): %d paths (%s)%s'
          % (label, len(fixed), ', '.join(fixed[:6]) or 'none', ' ...' if len(fixed) > 6 else ''))
    print('    list: backups\\assemble_staging_restore.log - the assembly\'s generated and re-homed files live only in final/')
    return len(fixed)


def staging_guard_begin():
    """Round 12 (r12-tools, 2026-12-01, coordinator's blocker "Act III assembly ships an Act I re-home in a guide page"):
    an assembly never leaves its changes in the real staging. Every step that writes staging (the re-homes of rounds
    7 / 8 / 11 / 12, the guide-page generators, the round-6 model pack, gen_kx ...) works as before, so final/ is
    gathered from - and every guide page generated from - one state; at the end (also after a failure or a
    SystemExit) staging/ is put back byte for byte to what it was at the start. One assembly at a time: a snapshot
    whose process still runs refuses the start; a snapshot of a cut-off assembly is restored first. Round 12's re-home
    marks left in staging by an older assembly are taken out before the snapshot (rehome_r12.py revert, persistent)."""
    import atexit, json, time
    st = os.path.join(SNAP, 'state.json')
    if os.path.isfile(st):
        try:
            old = json.load(open(st))
        except Exception:
            old = {}
        if old.get('pid') and _pid_alive(old['pid']) and old['pid'] != os.getpid():
            raise SystemExit('REFUSED: another assembly is running (pid %s, started %s; %s). Nothing was changed.'
                             % (old.get('pid'), old.get('started'), st))
        staging_restore('an earlier assembly (pid %s, %s) was cut off' % (old.get('pid'), old.get('started')))
        shutil.rmtree(SNAP)
    if os.path.isdir(SNAP):
        shutil.rmtree(SNAP)
    if os.path.exists(os.path.join(HERE, 'rehome_r12.py')):
        r = subprocess.run([PY, os.path.join(HERE, 'rehome_r12.py'), 'revert'], cwd=S, capture_output=True, text=True)
        if r.returncode != 0:
            raise SystemExit('rehome_r12.py revert failed:\n' + r.stdout + r.stderr)
        if 'revert: 0 lines' not in r.stdout:
            print('\n=== round 12 re-home marks left in staging by an older assembly taken out:\n' + r.stdout.rstrip())
    os.makedirs(SNAP)
    shutil.copytree(os.path.join(S, 'staging'), os.path.join(SNAP, 'staging'))
    with open(st, 'w') as f:
        json.dump({'pid': os.getpid(), 'started': time.strftime('%Y-%m-%d %H:%M:%S'), 'argv': sys.argv[1:]}, f)
    print('\n=== staging snapshot taken (%s): staging/ is put back to it when the assembly ends' % SNAP)

    def end():
        staging_restore('end of the assembly')
        shutil.rmtree(SNAP, ignore_errors=True)
    atexit.register(end)


def has_r8_marks(b):
    """True when a staged XML file of batch b carries a round-8 re-home mark (tools/rehome_apply_r8.py, own mode)."""
    d = os.path.join(S, 'staging', b, 'Modules', 'Horizons')
    for f in os.listdir(d) if os.path.isdir(d) else []:
        if f.lower().endswith('.xml') and 'hz-rehome r8:' in open(os.path.join(d, f), encoding='latin-1').read():
            return True
    return False


def validator_r8():
    """The round-8 validator: tools/validate_r8.py once r8-tools-val has moved it there, else its working copy."""
    for p in (os.path.join(HERE, 'validate_r8.py'), os.path.join(S, 'content', 'r8', 'tools_wip', 'validate_r8.py')):
        if os.path.exists(p):
            return p
    return None


def batches_in(text):
    """Batch codes named by failing lines of a step's output (validator sections, file names, staging paths)."""
    found = []
    cur = None
    for l in text.splitlines():
        if l.startswith('== '):
            cur = l
            continue
        if 'ERROR' in l or 'FAIL' in l or 'MISSING' in l or 'Traceback' in l or 'REFUSED' in l:
            for s in (cur or '', l):
                for m in re.finditer(r'(?:Horizons_|staging[\\/]|batch )([A-Z]{2})\b', s):
                    if m.group(1) not in found and m.group(1) != 'ZZ':
                        found.append(m.group(1))
    return found


def run(label, args, env=None, batch=None, cwd=None):
    print('\n=== %s' % label)
    sys.stdout.flush()
    p = subprocess.Popen([PY] + args, cwd=cwd or S, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                         encoding='utf-8', errors='replace')
    out = []
    for line in p.stdout:
        sys.stdout.write(line)
        out.append(line)
    rc = p.wait()
    if rc != 0:
        who = [batch] if batch else batches_in(''.join(out))
        msg = 'FAILED: %s (exit %d)%s' % (label, rc, (' - batch%s %s' % ('es' if len(who) > 1 else '', ', '.join(who))) if who else '')
        if not KEEP_GOING:
            raise SystemExit(msg)
        print(msg)
        FAILED.append(msg)
    return rc


def fail(label, text):
    """A step that cannot even start."""
    return run(label, ['-c', 'raise SystemExit(%r)' % text])


def staged(b):
    return os.path.isdir(os.path.join(S, 'staging', b, 'Modules')) or os.path.isdir(os.path.join(S, 'staging', b, 'XML'))


def rehomes_r11(r11):
    """Round 11 (tools-B): the accepted re-homes onto round-11 technologies, after rounds 7 and 8's (merge entries into
    staging/LG, marked lines "hz-rehome r11"; tools/rehome_apply_r11.py)."""
    if not r11:
        return
    ra = os.path.join(HERE, 'rehome_apply_r11.py')
    if '--no-rehome' in sys.argv:
        print('\n=== round 11 re-homes: --no-rehome - staging\\LG\'s merge entries are used as they are')
    elif not os.path.exists(ra):
        print('\n=== round 11 re-homes: tools/rehome_apply_r11.py does not exist - skipped')
    elif not os.path.exists(os.path.join(S, 'content', 'r11', 'tools_wip', 'rehome_all_r11.tsv')) and \
            not os.path.exists(os.path.join(S, 'content', 'r11', 'rehome_accepted_r11.tsv')):
        print('\n=== round 11 re-homes: neither content\\r11\\tools_wip\\rehome_all_r11.tsv (python tools\\rehome_check_r11.py '
              '--all) nor content\\r11\\rehome_accepted_r11.tsv exists - NO building moves in this assembly')
    else:
        run('round 11 accepted re-homes (tools/rehome_apply_r11.py accept: the rows accepted = yes)',
            [os.path.join('tools', 'rehome_apply_r11.py'), 'accept'], batch='LG')
        run('round 11 re-homes (tools/rehome_apply_r11.py apply)', [os.path.join('tools', 'rehome_apply_r11.py'), 'apply'],
            batch='LG')


def as_installed(integrate, batches):
    """Round 11: r9_as_installed for any list of batches (the round-10 ones)."""
    return r9_as_installed(integrate, batches)


def rehomes(r7, r8):
    """Round 7 and round 8: the accepted re-homes, BEFORE the guide generators (2026-11-15: a page that lists a re-homed
    building must show its new technology on the first assembly already; hz_r7_techs knows every technology of the
    round-8 plan, so the older generators can read the marked lines)."""
    if r7:
        # round 7: the re-home merge entries (existing buildings and units moved onto the new technologies) -> staging/TX
        ra = os.path.join(HERE, 'rehome_apply.py')
        if '--no-rehome' in sys.argv:
            print('\n=== round 7 re-homes: --no-rehome - the merge entries staged in staging\\TX are used as they are')
        elif os.path.exists(ra) and not os.path.exists(os.path.join(S, 'content', 'r7', 'rehome_accepted.tsv')):
            # rehome_apply.py exits 1 without its table; that is a decision still open, not a failure of the assembly
            print('\n=== round 7 re-homes: content\\r7\\rehome_accepted.tsv does not exist (the coordinator writes it) - NO '
                  'existing building or unit is moved onto a new technology by this assembly; what staging\\TX holds '
                  'stays as it is')
        elif os.path.exists(ra):
            run('round 7 re-homes (tools/rehome_apply.py apply)', [os.path.join('tools', 'rehome_apply.py'), 'apply'], batch='TX')
        else:
            print('\n=== round 7 re-homes: tools/rehome_apply.py does not exist yet - skipped (no existing building moves)')
    if r8:
        ra8 = os.path.join(HERE, 'rehome_apply_r8.py')
        if '--no-rehome' in sys.argv:
            print('\n=== round 8 re-homes: --no-rehome - staging\\DA\'s merge entries are used as they are')
        elif not os.path.exists(ra8):
            print('\n=== round 8 re-homes: tools/rehome_apply_r8.py does not exist yet - skipped')
        elif not os.path.exists(os.path.join(S, 'content', 'r8', 'rehome_accepted_r8.tsv')):
            print('\n=== round 8 re-homes: content\\r8\\rehome_accepted_r8.tsv does not exist (python tools\\rehome_apply_r8.py '
                  'accept writes it from the round-8 re-home check) - NO building moves in this assembly')
        else:
            run('round 8 accepted re-homes (tools/rehome_apply_r8.py accept: the rows accepted = yes)',
                [os.path.join('tools', 'rehome_apply_r8.py'), 'accept'], batch='DA')
            run('round 8 re-homes (tools/rehome_apply_r8.py apply)', [os.path.join('tools', 'rehome_apply_r8.py'), 'apply'],
                batch='DA')


def r9_as_installed(integrate, r9):
    """Round 10: the number of staged round-9 module / text files when EVERY one is byte-identical to the installed
    game's (integrate.ASSETS: HZ_MOD_ROOT or the game), else 0."""
    import filecmp
    n = 0
    for b in r9:
        for sub in (os.path.join('Modules', 'Horizons'), os.path.join('XML', 'GameText', 'Modules', 'Horizons')):
            d = os.path.join(S, 'staging', b, sub)
            for f in sorted(os.listdir(d)) if os.path.isdir(d) else []:
                if not f.lower().endswith('.xml'):
                    continue
                live = os.path.join(integrate.ASSETS, sub, f)
                if not os.path.isfile(live):
                    return 0
                if not filecmp.cmp(os.path.join(d, f), live, shallow=False) and \
                        unmark_r11(open(os.path.join(d, f), 'rb').read()) != open(live, 'rb').read() and \
                        unmark_r12(open(os.path.join(d, f), 'rb').read()) != open(live, 'rb').read() and \
                        not same_text_keys(os.path.join(d, f), live):
                    return 0
                n += 1
    return n


def same_text_keys(staged_p, live_p):
    """Round 11 (tools-B, sandbox proof 2026-11-29): a guide page file of an earlier round that its generator wrote
    again (gen_bk.py names the round-11 technology of a re-homed building) - a GameText file with exactly the installed
    file's text keys, ASCII only. Its keys were validated at their round's install; the new words are the
    generator's, which checks them itself. Printed, so the assembly log shows every such file."""
    if 'gametext' not in os.path.basename(staged_p).lower():
        return False
    a, b = open(staged_p, 'rb').read(), open(live_p, 'rb').read()
    try:
        a.decode('ascii')
    except UnicodeDecodeError:
        return False
    keys = lambda raw: sorted(re.findall(rb'<Tag>\s*([A-Za-z0-9_]+)\s*</Tag>', raw))
    if keys(a) != keys(b) or not keys(a):
        return False
    print('  %s: guide texts rewritten (the same %d text keys as installed, ASCII) - counted as validated'
          % (os.path.basename(staged_p), len(keys(a))))
    return True


R11_MARK = re.compile(rb'<PrereqTech>\w+</PrereqTech><!-- hz-rehome r11: was (\w+) -->')
R12_MARK = re.compile(rb'<PrereqTech>\w+</PrereqTech><!-- hz-rehome r12: was (\w+) -->')


def unmark_r11(raw):
    """Round 11 (tools-B, sandbox proof 2026-11-29): the staged bytes with every round-11 re-home mark of
    tools/rehome_apply_r11.py undone (`<PrereqTech>NEW</PrereqTech><!-- hz-rehome r11: was OLD -->` -> OLD). An
    earlier round's file that differs from the installed one ONLY by these marks was validated at its own install;
    the marks themselves are judged by rehome_apply_r11.py check and validate_r8.py (cost at OLD)."""
    return R11_MARK.sub(lambda m: b'<PrereqTech>' + m.group(1) + b'</PrereqTech>', raw)


def unmark_r12(raw):
    """Round 12 (r12-tools): the same for round 12's marks (tools/rehome_r12.py: Polder, the Super-Greenhouse Works) -
    a round-11 file that differs from the installed one only by them was validated at its own install."""
    return R12_MARK.sub(lambda m: b'<PrereqTech>' + m.group(1) + b'</PrereqTech>', raw)


def main():
    if '--dll' in sys.argv:             # round 10: --dll <name> -> --dll=<name> (the name is no map)
        i = sys.argv.index('--dll')
        sys.argv[i:i + 2] = ['--dll=' + sys.argv[i + 1]]
    named = [a for a in sys.argv[1:] if not a.startswith('--')]
    which = (named or ['v3'])[0]
    sys.path.insert(0, HERE)
    import integrate
    # round 13 (tools, 2026-12-05): the staged round-13 batches of the wanted acts (DT with any act); DM's map script is
    # mapfix/v4 - the default map then; naming another map with DM, or v4 without DM, is refused
    r13 = [b for b in integrate.R13_BATCHES if integrate.staged(b) and integrate.r13_wanted(b)]
    r13dm = integrate.R13M.MAP_BATCH in r13
    if r13dm:
        if named and named[0] != integrate.R13M.MAP_VERSION:
            raise SystemExit('assemble: batch %s is assembled - its map script is %s, not %s (leave the map argument out, or '
                             'leave Act I out: --r13-acts=II,III)' % (integrate.R13M.MAP_BATCH, integrate.R13M.MAP_VERSION, named[0]))
        which = integrate.R13M.MAP_VERSION
        # patch 16.1 (r16-census): SM staged and wanted - its map script mapfix/v5 (v4 + the option "Sun room") is DM's
        # map then; it must be byte-identical to the staged HZ/staging/SM/PrivateMaps/C2C_Sol.py
        if 'SM' in integrate.R161 and integrate.staged('SM') and integrate.r16_wanted('SM'):
            v5 = os.path.join(S, 'mapfix', integrate.R16M.P161_MAP, 'C2C_Sol.py')
            sm = os.path.join(S, 'staging', 'SM', 'PrivateMaps', 'C2C_Sol.py')
            if not os.path.isfile(v5) or open(v5, 'rb').read() != open(sm, 'rb').read():
                raise SystemExit('assemble: batch SM is staged but mapfix/%s/C2C_Sol.py is missing or not byte-identical '
                                 'to staging/SM/PrivateMaps/C2C_Sol.py' % integrate.R16M.P161_MAP)
            which = integrate.R16M.P161_MAP
    elif 'SM' in integrate.R161 and integrate.staged('SM') and integrate.r16_wanted('SM'):
        raise SystemExit('assemble: batch SM (map %s) needs batch %s (the rules module HzDeepTimeRules.py) - assemble '
                         'with round 13 Act I' % (integrate.R16M.P161_MAP, integrate.R13M.MAP_BATCH))
    elif which == integrate.R13M.MAP_VERSION:
        raise SystemExit('assemble: map %s ships only with batch %s (its rules module HzDeepTimeRules.py) - stage %s or '
                         'name another map' % (which, integrate.R13M.MAP_BATCH, integrate.R13M.MAP_BATCH))
    if r13:
        print('\n=== round 13: acts %s - staged and wanted: %s (map %s)' % (','.join(integrate.r13_acts()), ' '.join(r13), which))
    r6 = [b for b in R6 if b in integrate.BATCHES and staged(b)]
    r7 = [b for b in integrate.R7_BATCHES if staged(b)]
    r8 = [b for b in integrate.R8_BATCHES if staged(b)]
    r9 = [b for b in integrate.R9_BATCHES if staged(b)]
    r10 = [] if integrate.no_r10() else [b for b in integrate.R10_BATCHES if staged(b)]
    # round 11 (2026-11-28): integrate.staged() leaves out codes the coordinator dropped
    r11 = [] if (integrate.no_r11() or integrate.no_r10()) else [b for b in integrate.R11_BATCHES if integrate.staged(b)]
    if r11:
        why = integrate.r11_plan_problem()
        if why:
            fail('round 11 technology plan', 'round-11 batches are staged (%s) but %s - assemble with --no-r11 until the '
                                             'architect writes the marker' % (' '.join(r11), why))
    # round 12 (r12-tools): the staged round-12 batches of the wanted acts (--r12-acts=I,II,III, default all; --no-r12)
    r12 = [b for b in integrate.R12_BATCHES if integrate.staged(b) and integrate.r12_wanted(b)]
    r12a1 = [b for b in r12 if b in integrate.R12_ACT1]
    r12models = [b for b in r12 if b in integrate.R12_ACT2]
    if r12:
        print('\n=== round 12: acts %s - staged and wanted: %s' % (','.join(integrate.r12_acts()), ' '.join(r12)))
    # round 14 (r14-tools): the whole unit (gather refuses a part) when staged and wanted
    r14 = [b for b in integrate.R14_BATCHES if integrate.staged(b) and integrate.r14_wanted(b)]
    if r14:
        print('\n=== round 14: the unit is staged and wanted - %d batches' % len(r14))
        mp = integrate.R14M.mirror_problems(r14)
        if mp:
            fail('round 14 mirror', 'HZ/staging is not the mirror of content/r14/staging (%s) - python content/r14/tools/'
                                    'sync_staging_r14.py sync' % '; '.join(mp[:3]))
    elif integrate.no_r14() and [b for b in integrate.R14_BATCHES if integrate.staged(b)]:
        print('\n=== round 14: --no-r14 - the round-14 batches are left out of final/ and of the art pack')
    # round 15 (r14-tools): the whole unit (gather refuses a part) when staged and wanted
    r15 = [b for b in integrate.R15_BATCHES if integrate.staged(b) and integrate.r15_wanted(b)]
    if r15:
        print('\n=== round 15: the unit is staged and wanted - %d batches' % len(r15))
        mp15 = integrate.R15M.mirror_problems(r15)
        if mp15:
            fail('round 15 mirror', 'HZ/staging is not the mirror of content/r15/staging (%s) - python content/r15/tools/'
                                    'sync_staging_r15.py sync --stage-b' % '; '.join(mp15[:3]))
        if 'LV' in r15:
            run('round 15: LV\'s core patch against the game (tools/apply_core_patch_lv.py check, read only)',
                [os.path.join(HERE, 'apply_core_patch_lv.py'), 'check', '--root', integrate.MOD])
    elif integrate.no_r15() and [b for b in integrate.R15_BATCHES if integrate.staged(b)]:
        print('\n=== round 15: --no-r15 - the round-15 batches are left out of final/ and of the art pack')
    # round 16 (r16-census): the whole unit (gather refuses a part) when staged and wanted
    r16 = [b for b in integrate.R16_BATCHES if integrate.staged(b) and integrate.r16_wanted(b)]
    if r16:
        print('\n=== round 16: the unit is staged and wanted - %d batches' % len(r16))
        mp16 = integrate.R16M.mirror_problems(r16)
        if mp16:
            fail('round 16 mirror', 'HZ/staging is not the mirror of content/r16/staging (%s) - python content/r16/tools/'
                                    'sync_staging_r16.py sync --stage-b' % '; '.join(mp16[:3]))
        if 'SW' in r16:
            run('round 16: SW\'s core patch against the game (tools/apply_core_patch_sw.py check, read only)',
                [os.path.join(HERE, 'apply_core_patch_sw.py'), 'check', '--root', integrate.MOD])
        if 'SL' in r16:     # patch 16.1: the horizons-sunroom fence before the WoodlandCycle line of init.xml
            run('patch 16.1: SL\'s core patch against the game (tools/apply_core_patch_sl.py check, read only)',
                [os.path.join(HERE, 'apply_core_patch_sl.py'), 'check', '--root', integrate.MOD, '--payload',
                 os.path.join(S, 'staging', 'SL', '_work')])
    elif integrate.no_r16() and [b for b in integrate.R16_BATCHES if integrate.staged(b)]:
        print('\n=== round 16: --no-r16 - the round-16 batches are left out of final/ and of the art pack')
    # round 17 (r17-tools): the whole unit (gather refuses a part) when staged and wanted
    r17 = [b for b in integrate.R17_BATCHES if integrate.staged(b) and integrate.r17_wanted(b)]
    if r17:
        print('\n=== round 17: the unit is staged and wanted - %d batches' % len(r17))
        mp17 = integrate.R17M.mirror_problems(r17)
        if mp17:
            fail('round 17 mirror', 'HZ/staging is not the mirror of content/r17/staging (%s) - python content/r17/tools/'
                                    '_stageb/sync_staging_r17.py sync --stage-b' % '; '.join(mp17[:3]))
    elif integrate.no_r17() and [b for b in integrate.R17_BATCHES if integrate.staged(b)]:
        print('\n=== round 17: --no-r17 - the round-17 batches are left out of final/ and of the art pack')
    # a staged batch folder nobody registered would silently not be installed
    stray = sorted(b for b in os.listdir(os.path.join(S, 'staging'))
                   if re.match(r'^[A-Z]{2}$', b) and staged(b) and b not in integrate.BATCHES)
    if stray:
        print('\n=== WARNING: staged batch folders that are not in BATCHES of tools/integrate.py (they are NOT gathered): %s'
              % ' '.join(stray))
    staging_guard_begin()        # round 12: staging/ is put back to this state when the assembly ends
    run('legacy anchors', [os.path.join('tools', 'fix_legacy_anchors.py')])
    run('Sol 12 page', [os.path.join('tools', 'apply_sol12.py'), '--if-stale'])
    rehomes(r7, r8)
    rehomes_r11(r11)
    rehomes_r12(r12a1)
    run('catalogue pages', [os.path.join('tools', 'gen_xx.py')])
    # 2026-11-17 (batch XB): the great-person-born texts of every round, from the gp_names tables
    if os.path.exists(os.path.join(HERE, 'gen_xb.py')):
        run('great-person texts (tools/gen_xb.py)', [os.path.join('tools', 'gen_xb.py')], batch='XB')
    run('round 2 guide pages', [os.path.join('tools', 'gen_xy.py')])
    run('round 3 guide pages', [os.path.join('tools', 'gen_og.py')])
    run('round 4 guide pages', [os.path.join('tools', 'gen_qg.py')])
    run('round 5 guide pages', [os.path.join('tools', 'gen_sg.py')])
    # ---- round 6 "Atlas"
    if os.path.exists(os.path.join(HERE, 'gen_ag.py')):
        run('round 6 guide pages', [os.path.join('tools', 'gen_ag.py')], batch='AG')
    else:
        print('\n=== round 6 guide pages: tools/gen_ag.py does not exist yet - skipped')
    if '--no-pack-models' in sys.argv:
        print('\n=== round 6 3D models: --no-pack-models - the models and art defines staged in staging\\AN and '
              'staging\\AS are used as they are (art3d\\out is not read)')
    elif any(b in r6 for b in ('AN', 'AS')):
        pm = os.path.join(S, 'art3d', 'pack_models.py')
        if not os.path.exists(pm):
            fail('round 6 3D models', 'art3d/pack_models.py is missing: natural wonders have no art defines')
        else:
            run('round 6 3D models (art3d/pack_models.py)', [os.path.join('art3d', 'pack_models.py')])
    # ---- round 7 "Tapestry"
    if r7:
        if os.path.exists(os.path.join(HERE, 'gen_ty.py')):
            run('round 7 guide pages', [os.path.join('tools', 'gen_ty.py')], batch='TY')
        else:
            print('\n=== round 7 guide pages: tools/gen_ty.py does not exist yet - skipped')
        # the weave: the module tech file + the patch of the core tech file + the placeholder texts (one unit)
        tw = os.path.join(WEAVE, 'techweave.py')
        if r8:
            print('\n=== round 7 weave: not run - round-8 batches are staged, the tech unit is round 8\'s (it holds '
                  'round 7\'s 141 technologies unchanged)')
        elif not os.path.exists(tw) or not os.path.exists(os.path.join(WEAVE, 'weave_emit.py')):
            fail('round 7 weave', 'content/r7/weave/techweave.py has no emit step (weave_emit.py is missing): the new '
                                  'technologies cannot be assembled')
        else:
            if '--no-weave' in sys.argv:
                print('\n=== round 7 weave: --no-weave - content\\r7\\weave\\out is used as it is (emit not run)')
            else:
                run('round 7 weave: techweave.py emit', [tw, 'emit'], batch='TX', cwd=WEAVE)
            run('round 7 weave: techweave.py verify', [tw, 'verify'], batch='TX', cwd=WEAVE)
    # ---- round 8 "Crescendo"
    if r8:
        gda = os.path.join(S, 'staging', 'DA', '_work', 'gen_da_data.py')
        if 'DA' in r8 and os.path.exists(gda):
            # the generated table carries its time of generation in line 2: when nothing else changed, the earlier
            # bytes are kept, so an assembly does not hand the installed game a "changed" Python file that is not
            # (2026-11-15: a follow-up update otherwise replaced HzCrescendoData.py for its time stamp alone)
            hcd = os.path.join(S, 'staging', 'DA', 'Python', 'Contrib', 'HzCrescendoData.py')
            before = open(hcd, 'rb').read() if os.path.isfile(hcd) else None
            run('round 8 destiny tables (staging/DA/_work/gen_da_data.py)', [gda], batch='DA')
            if before is not None and os.path.isfile(hcd):
                after = open(hcd, 'rb').read()
                unstamp = lambda raw: re.sub(rb'(?m)^(# GENERATED by [^\r\n]*? on )[0-9: -]+( - never edit by hand\.)', rb'\1\2', raw)
                if after != before and unstamp(after) == unstamp(before):
                    with open(hcd, 'wb') as fh:
                        fh.write(before)
                    print('  HzCrescendoData.py: only its time stamp changed - the earlier file is kept')
        if os.path.exists(os.path.join(HERE, 'gen_ky.py')):
            run('round 8 guide pages', [os.path.join('tools', 'gen_ky.py')], batch='KY')
        else:
            print('\n=== round 8 guide pages: tools/gen_ky.py does not exist yet - skipped')
        tw8 = os.path.join(WEAVE_R8, 'techweave.py')
        tw11 = os.path.join(WEAVE_R11, 'techweave.py')
        tw12 = os.path.join(WEAVE_R12, 'techweave.py')
        tw14 = os.path.join(WEAVE_R14, 'techweave.py')
        tw15 = os.path.join(WEAVE_R15, 'techweave.py')
        if r15:
            # round 15 (r14-tools): the tech unit is round 15's (round 14's technologies + round 15's 9), emitted by
            # content/r15/weave (generation r15; its own constants - no HZ_WEAVE_PROFILE passed on)
            print('\n=== round 8 / 11 / 12 / 14 weave: not run - round 15 is staged, the tech unit is round 15\'s')
            env15 = dict(os.environ)
            env15.pop('HZ_WEAVE_PROFILE', None)
            if not os.path.exists(tw15):
                fail('round 15 weave', 'content/r15/weave/techweave.py is missing: the round-15 technologies cannot be assembled')
            else:
                if '--no-weave' in sys.argv:
                    print('\n=== round 15 weave: --no-weave - content\\r15\\weave\\out is used as it is (emit not run)')
                else:
                    run('round 15 weave: techweave.py emit', [tw15, 'emit'], env=env15, batch='TX', cwd=WEAVE_R15)
                run('round 15 weave: techweave.py verify', [tw15, 'verify'], env=env15, batch='TX', cwd=WEAVE_R15)
        elif r14:
            # round 14 (r14-tools): the tech unit is round 14's (round 12's technologies unchanged + round 14's 112),
            # emitted by content/r14/weave (generation r14; its own constants - no HZ_WEAVE_PROFILE passed on)
            print('\n=== round 8 / 11 / 12 weave: not run - round 14 is staged, the tech unit is round 14\'s')
            env14 = dict(os.environ)
            env14.pop('HZ_WEAVE_PROFILE', None)
            if not os.path.exists(tw14):
                fail('round 14 weave', 'content/r14/weave/techweave.py is missing: the round-14 technologies cannot be assembled')
            else:
                if '--no-weave' in sys.argv:
                    print('\n=== round 14 weave: --no-weave - content\\r14\\weave\\out is used as it is (emit not run)')
                else:
                    run('round 14 weave: techweave.py emit', [tw14, 'emit'], env=env14, batch='TX', cwd=WEAVE_R14)
                run('round 14 weave: techweave.py verify', [tw14, 'verify'], env=env14, batch='TX', cwd=WEAVE_R14)
        elif r12a1:
            # round 12 (r12-tools): with Act I the tech unit is round 12's (round 11's technologies unchanged + round
            # 12's), emitted by content/r12/weave (r12-kt's weave; its own profile - no HZ_WEAVE_PROFILE passed on)
            print('\n=== round 8 / round 11 weave: not run - round-12 Act I is staged, the tech unit is round 12\'s')
            env12 = dict(os.environ)
            env12.pop('HZ_WEAVE_PROFILE', None)
            if not os.path.exists(tw12):
                fail('round 12 weave', 'content/r12/weave/techweave.py is missing: the round-12 technologies cannot be assembled')
            else:
                if '--no-weave' in sys.argv:
                    print('\n=== round 12 weave: --no-weave - content\\r12\\weave\\out is used as it is (emit not run)')
                else:
                    run('round 12 weave: techweave.py emit', [tw12, 'emit'], env=env12, batch='KT', cwd=WEAVE_R12)
                run('round 12 weave: techweave.py verify', [tw12, 'verify'], env=env12, batch='KT', cwd=WEAVE_R12)
        elif r11:
            # round 11: the tech unit is round 11's (round 8's 316 technologies unchanged + round 11's), emitted by the
            # round-11 weave (profile r11 - the only one of content/r11/weave)
            print('\n=== round 8 weave: not run - round-11 batches are staged, the tech unit is round 11\'s')
            env11 = dict(os.environ)
            env11.pop('HZ_WEAVE_PROFILE', None)
            if not os.path.exists(tw11):
                fail('round 11 weave', 'content/r11/weave/techweave.py is missing: the round-11 technologies cannot be assembled')
            else:
                if '--no-weave' in sys.argv:
                    print('\n=== round 11 weave: --no-weave - content\\r11\\weave\\out is used as it is (emit not run)')
                else:
                    run('round 11 weave: techweave.py emit', [tw11, 'emit'], env=env11, batch='TX', cwd=WEAVE_R11)
                run('round 11 weave: techweave.py verify', [tw11, 'verify'], env=env11, batch='TX', cwd=WEAVE_R11)
        elif not os.path.exists(tw8):
            fail('round 8 weave', 'content/r8/weave/techweave.py is missing: the round-8 technologies cannot be assembled')
        else:
            if '--no-weave' in sys.argv:
                print('\n=== round 8 weave: --no-weave - content\\r8\\weave\\out is used as it is (emit not run)')
            else:
                run('round 8 weave: techweave.py emit', [tw8, 'emit'], batch='TX', cwd=WEAVE_R8)
            run('round 8 weave: techweave.py verify', [tw8, 'verify'], batch='TX', cwd=WEAVE_R8)
    # ---- round 9 "Firmament": the guide pages (after the re-homes, as gen_ky.py)
    if r9:
        if os.path.exists(os.path.join(HERE, 'gen_bk.py')):
            run('round 9 guide pages', [os.path.join('tools', 'gen_bk.py')], batch='BK')
            if 'BK' not in r9 and staged('BK'):
                r9.append('BK')
        else:
            print('\n=== round 9 guide pages: tools/gen_bk.py does not exist yet - skipped')
    v8 = validator_r8()
    for b in r6 + r7:
        # round 8: an earlier batch whose lines rehome_apply_r8.py marked names round-8 technologies - only the round-8
        # validator (the live one + the round-8 plan) knows them
        # (2026-11-15 Stage C: with round 8 staged, EVERY earlier batch - guide pages of rounds 1-7 name round-8
        # technologies of re-homed buildings, round 7's re-home tables meet round 8's replacing rows)
        tool = v8 if r8 and v8 else os.path.join('tools', 'hz_validate.py')
        run('validate staged batch %s%s' % (b, ' (%s)' % os.path.basename(tool) if tool == v8 else ''),
            [tool, os.path.join('staging', b)], batch=b)
    if r8 and v8:
        run('validate the staged round-8 batches (%s)' % os.path.relpath(v8, S),
            [v8] + [os.path.join('staging', b) for b in r8])
    elif r8:
        fail('validate round 8', 'the round-8 validator (tools/validate_r8.py) does not exist')
    # ---- round 9: every batch of the round together (validate_r9.py knows the round's rules and batch registry; the
    #      support batches BA - the round's Python - and BK - the guide - are judged by its rule R9-F6 and the base
    #      checks; Stage 2, 2026-11-16)
    # round 10 (r10-tools): once round 9 is INSTALLED, the validator's base (hz_refs_r9_installed.json, rebuilt after the
    # install) holds round 9 itself, so validate_r9.py finds every round-9 Type "already in the mod" (2,096 errors on the
    # proven round 9). When every staged round-9 file is byte-identical to the installed one, round 9 was validated at
    # its own install: not again (a changed round-9 file is validated as before)
    same9 = (r10 or r11) and r9_as_installed(integrate, r9)
    if same9:
        print('\n=== validate round 9: every staged round-9 file (%d) is byte-identical to the installed game\'s - validated at '
              'its own install; validate_r9.py\'s base now holds round 9 itself (not run again)' % same9)
    elif r9:
        v9 = os.path.join(HERE, 'validate_r9.py')
        if not os.path.exists(v9):
            fail('validate round 9', 'the round-9 validator (tools/validate_r9.py) does not exist')
        else:
            run('validate the staged round-9 batches (tools/validate_r9.py)', [v9] + [os.path.join('staging', b) for b in r9])
    # ---- round 10: every batch of the round together (validate_r10.py: the round-9 validator taught the layer tags,
    #      then the layer checks of content/r10)
    # round 11 (tools-B): once round 10 is installed, validate_r10.py's base holds round 10 itself (the round-9 lesson
    # above): with round 11 staged and every staged round-10 file byte-identical to the installed one, round 10 was
    # validated at its own install and is not validated again
    same10 = r11 and as_installed(integrate, r10)
    if same10:
        print('\n=== validate round 10: every staged round-10 file (%d) is byte-identical to the installed game\'s - '
              'validated at its own install (not run again)' % same10)
    elif r10:
        v10 = os.path.join(HERE, 'validate_r10.py')
        if not os.path.exists(v10):
            fail('validate round 10', 'the round-10 validator (tools/validate_r10.py) does not exist')
        else:
            run('validate the staged round-10 batches (tools/validate_r10.py)', [v10] + [os.path.join('staging', b) for b in r10])
    elif integrate.no_r10():
        print('\n=== round 10: --no-r10 - the round-10 batches are left out of final/')
    # ---- round 11: the guide pages (batch KZ), then every staged round-11 batch together (tools/validate_r11.py)
    if r11:
        if os.path.exists(os.path.join(HERE, 'gen_kz.py')):
            run('round 11 guide pages', [os.path.join('tools', 'gen_kz.py')], batch='KZ')
            if 'KZ' not in r11 and integrate.staged('KZ'):
                r11.append('KZ')
        else:
            print('\n=== round 11 guide pages: tools/gen_kz.py does not exist yet - skipped')
        v11 = os.path.join(HERE, 'validate_r11.py')
        # tools-B Part 3: once round 11 is INSTALLED, validate_r11.py's base (build_refs_r11.py after the install) holds
        # round 11 itself - every Type "already exists". When every staged round-11 module / text file is
        # byte-identical to the installed one, round 11 was validated at its own install: not again (round 9's rule
        # since round 10). A changed or new round-11 file is validated as before - then judge the "already exists"
        # lines of unchanged batches by hand, or validate only the changed batches (python tools\validate_r11.py ...)
        same11 = as_installed(integrate, r11)
        if same11:
            print('\n=== validate round 11: every staged round-11 file (%d) is byte-identical to the installed game\'s - '
                  'validated at its own install (not run again)' % same11)
        elif not os.path.exists(v11):
            fail('validate round 11', 'the round-11 validator (tools/validate_r11.py) does not exist')
        else:
            run('validate the staged round-11 batches (tools/validate_r11.py)', [v11] + [os.path.join('staging', b) for b in r11])
    elif integrate.no_r11() and [b for b in integrate.R11_BATCHES if integrate.staged(b)]:
        print('\n=== round 11: --no-r11 - the round-11 batches are left out of final/ and of the art pack')
    # ---- round 12 (r12-tools): the guide pages (batch KX, tools/gen_kx.py once it exists), then every staged and
    #      wanted round-12 batch together (tools/validate_r12.py: round 11's rules with round 12's facts + R12-*)
    if r12:
        if r12a1 and os.path.exists(os.path.join(HERE, 'gen_kx.py')):
            run('round 12 guide pages', [os.path.join('tools', 'gen_kx.py')], batch='KX')
            if 'KX' not in r12 and integrate.staged('KX'):
                r12.append('KX')
        elif r12a1:
            print('\n=== round 12 guide pages: tools/gen_kx.py does not exist yet - skipped')
        same12 = as_installed(integrate, r12)
        if same12:
            print('\n=== validate round 12: every staged round-12 file (%d) is byte-identical to the installed game\'s - '
                  'validated at its own install (not run again)' % same12)
        else:
            run('validate the staged round-12 batches (tools/validate_r12.py)',
                [os.path.join(HERE, 'validate_r12.py')] + [os.path.join('staging', b) for b in r12])
    elif integrate.no_r12() and [b for b in integrate.R12_BATCHES if integrate.staged(b)]:
        print('\n=== round 12: --no-r12 - the round-12 batches are left out of final/ and of the art pack')
    # ---- round 13 (tools): the guide pages (batch DX, tools/gen_dx.py) when Act I or II is assembled, then every
    #      staged and wanted round-13 batch together (tools/validate_r13.py)
    if r13 and integrate.r13_wanted(integrate.R13M.GUIDE_BATCH) and os.path.exists(os.path.join(HERE, 'gen_dx.py')):
        run('round 13 guide pages', [os.path.join('tools', 'gen_dx.py')], batch=integrate.R13M.GUIDE_BATCH)
        if integrate.R13M.GUIDE_BATCH not in r13 and integrate.staged(integrate.R13M.GUIDE_BATCH):
            r13.append(integrate.R13M.GUIDE_BATCH)
    if r13:
        same13 = as_installed(integrate, r13)
        v13 = os.path.join(HERE, 'validate_r13.py')
        if same13:
            print('\n=== validate round 13: every staged round-13 file (%d) is byte-identical to the installed game\'s - '
                  'validated at its own install (not run again)' % same13)
        elif not os.path.exists(v13):
            fail('validate round 13', 'the round-13 validator (tools/validate_r13.py) does not exist')
        else:
            run('validate the staged round-13 batches (tools/validate_r13.py)', [v13] + [os.path.join('staging', b) for b in r13])
    elif integrate.no_r13() and [b for b in integrate.R13_BATCHES if integrate.staged(b)]:
        print('\n=== round 13: --no-r13 - the round-13 batches are left out of final/')
    # ---- round 14 (r14-tools): every batch of the unit together (content/r14/tools/validate_r14.py on the authors'
    #      tree content/r14/staging - the mirror is byte-identical, gather checks it)
    same14 = r14 and as_installed(integrate, r14)     # patch 13.1 (r14-tools): round 14 is installed
    if same14:
        print('\n=== validate round 14: every staged round-14 file (%d) is byte-identical to the installed game\'s - '
              'validated at its own install (not run again)' % same14)
    elif r14:
        if not os.path.exists(VALIDATE_R14):
            fail('validate round 14', 'content/r14/tools/validate_r14.py does not exist')
        else:
            run('validate the round-14 unit (content/r14/tools/validate_r14.py, %d batches)' % len(r14),
                [VALIDATE_R14] + [os.path.join(integrate.R14M.AUTHORS, b) for b in r14])
    # ---- round 15 (r14-tools): the eight batches together (content/r15/tools/validate_r15.py on the authors' tree)
    # round 16 (r16-census): not again once round 15 is installed and its staged files equal the game's (round 9's rule)
    same15 = r15 and as_installed(integrate, r15)
    if same15:
        print('\n=== validate round 15: every staged round-15 file (%d) is byte-identical to the installed game\'s - '
              'validated at its own install (not run again)' % same15)
    elif r15:
        if not os.path.exists(VALIDATE_R15):
            fail('validate round 15', 'content/r15/tools/validate_r15.py does not exist')
        else:
            run('validate the round-15 unit (content/r15/tools/validate_r15.py, %d batches)' % len(r15),
                [VALIDATE_R15] + [os.path.join(integrate.R15M.AUTHORS, b) for b in r15])
    # ---- round 16 (r16-census): the six batches together (content/r16/tools/validate_r16.py on the authors' tree)
    # round 17 (r17-tools): not again once round 16 is installed and its staged files equal the game's (round 9's rule)
    same16 = r16 and as_installed(integrate, r16)
    if same16:
        print('\n=== validate round 16: every staged round-16 file (%d) is byte-identical to the installed game\'s - '
              'validated at its own install (not run again)' % same16)
    elif r16:
        if not os.path.exists(VALIDATE_R16):
            fail('validate round 16', 'content/r16/tools/validate_r16.py does not exist')
        else:
            r16v = [b for b in r16 if b != 'SM']     # patch 16.1: SM is a map script - no XML to validate
            run('validate the round-16 unit (content/r16/tools/validate_r16.py, %d batches)' % len(r16v),
                [VALIDATE_R16] + [os.path.join(integrate.R16M.AUTHORS, b) for b in r16v])
    # ---- round 17 (r17-tools): the twelve batches together (content/r17/tools/validate_r17.py on the authors' tree)
    if r17:
        if not os.path.exists(VALIDATE_R17):
            fail('validate round 17', 'content/r17/tools/validate_r17.py does not exist')
        else:
            run('validate the round-17 unit (content/r17/tools/validate_r17.py, %d batches)' % len(r17),
                [VALIDATE_R17] + [os.path.join(integrate.R17M.AUTHORS, b) for b in r17])
    # ---- decision 35 (round 13 tools): no colon in a name (the engine shows only the part before it) - EVERY staged
    #      batch, after the generators above ran: the guard against an old batch's generator writing one back
    if os.path.exists(os.path.join(HERE, 'validate_r13.py')):
        run('no colon in a name, every staged batch (tools/validate_r13.py --colon-all)',
            [os.path.join(HERE, 'validate_r13.py'), '--colon-all'])
    # ---- gather and pack
    if os.path.isdir(FINAL):
        shutil.rmtree(FINAL)
    # round 12 (r12-tools): gather takes the wanted acts (--r12-acts / --no-r12 passed on); the art pack writes the Act II
    # models into the shared building art define (--skyline=<the model batches gathered>) and leaves round 12 out with
    # --no-r12 when no round-12 batch is assembled
    r12_flags = [a for a in sys.argv if a.startswith('--r12-acts=') or a == '--no-r12' or
                 a.startswith('--r13-acts=') or a == '--no-r13' or a == '--no-r14' or a == '--no-r15' or
                 a == '--no-r16' or a == '--no-r17']   # (rounds 13-17)
    run('gather', [os.path.join('tools', 'integrate.py'), 'gather'] + (['--standins'] if '--standins' in sys.argv else []) +
        (['--no-r10'] if '--no-r10' in sys.argv else []) + (['--no-r11'] if '--no-r11' in sys.argv else []) + r12_flags)
    run('pack art', [os.path.join('art', 'build_art.py'), 'pack', os.path.join(FINAL, 'Assets')] +
        (['--standins'] if '--standins' in sys.argv else []) + ([] if r11 else ['--no-r11']) +
        ([] if r12 else ['--no-r12']) + ([] if r14 else ['--no-r14']) + ([] if r15 else ['--no-r15']) +
        ([] if r16 else ['--no-r16']) + ([] if r17 else ['--no-r17']) +
        (['--skyline=' + ','.join(r12models)] if r12models else []))
    run('retrofit splashes', [os.path.join('tools', 'integrate.py'), 'retrofit'])
    # tools-B, round-11 sandbox proof 2026-11-29: retrofit writes final's FutureBuildings files from their PRE-PACK
    # backups, so the balance plans of 2026-11-18 (wonder rebalance, capstone buff, replacement chains - INSTALLED by
    # writing the game's files) were missing there: the assembly carried FutureBuildings10 with the old values of a
    # rebalanced wonder and the install would have put them back. The three plans are applied to final/ here
    # (idempotent; 0 values written when final/ already holds them)
    fin_mod = os.path.join(FINAL, 'Assets', 'Modules')
    # building_raise.py (2026-12-13) last: it was planned against the state the three earlier plans leave, and
    # wonder_rebalance.py accepts the values it overwrites (superseded())
    for tool in ('wonder_rebalance.py', 'capstone_plan.py', 'replace_apply.py', 'building_raise.py', 'fb_icons.py'):
        if os.path.exists(os.path.join(HERE, tool)):
            run('balance plan on final/ (tools/%s apply final/Assets/Modules)' % tool,
                [os.path.join('tools', tool), 'apply', fin_mod])
    run('fonts (resource, religion, corporation, property glyph cells)', [os.path.join('tools', 'integrate.py'), 'fonts'] +
        (['--standins'] if '--standins' in sys.argv else []), batch='TR')
    run('art check', [os.path.join('tools', 'integrate.py'), 'artcheck'])
    if r8:
        # round 8 (2026-11-15 15:05): validate_r8.py is not calibrated for an ASSEMBLED final/ - 527 false errors on the
        # proven assembly (the round-8 tech file "not in the round-7 plan", final's files "also defined by staged batch",
        # merge entries of live Types ...). Every batch - rounds 6, 7 and 8 - was validated on its own above; that is the
        # gate. Run it by hand to look: python tools/validate_r8.py final/Assets/Modules/Horizons final/Assets/XML
        print('\n=== validate final/: skipped for round 8 - the round-8 validator is not calibrated for an assembled final/ '
              '(527 false errors on the proven assembly); every batch was validated on its own above')
    else:
        run('validate', [os.path.join('tools', 'hz_validate.py'),
                         os.path.join(FINAL, 'Assets', 'Modules', 'Horizons'), os.path.join(FINAL, 'Assets', 'XML')])
    if which != 'none':
        src = os.path.join(S, 'mapfix', which, 'C2C_Sol.py')
        if not os.path.exists(src):
            raise SystemExit('map script not found: ' + src)
        os.makedirs(os.path.join(FINAL, 'PrivateMaps'), exist_ok=True)
        shutil.copy2(src, os.path.join(FINAL, 'PrivateMaps', 'C2C_Sol.py'))
        print('\n=== map script staged: mapfix/%s/C2C_Sol.py (%d bytes)' % (which, os.path.getsize(src)))
    run('install plan', [os.path.join('tools', 'integrate.py'), 'check'] + (['--dll=' + d for d in [integrate.SU.wanted_dll()] if d]))
    if FAILED:
        print('\nassembly finished WITH FAILURES (--keep-going):')
        for f in FAILED:
            print('  ' + f)
        raise SystemExit(1)
    print('\nassembly complete - next: python tools/integrate.py install')


if __name__ == '__main__':
    main()
