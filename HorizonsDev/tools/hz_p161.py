# -*- coding: utf-8 -*-
"""Patch 16.1 "Sun Room" (r16-census, Stage B 16.1, 2026-12-08; DECISIONS_R16 26-34, content/r16/grow/INSTALL_161.md):
its install facts and the KEEP / BACK of the game files it replaces, for tools/integrate.py and tools/test_stage_161.py.

    python tools/hz_p161.py          the facts, the record of kept files, what the game holds now (read only)

16.1 = batches SL ("Sun room pass": HzSolLayout.py, HzGrow.py, HzGrowRemap.py, Horizons_SL_GlobalDefines.xml with the
define HZ_SUNROOM_COLUMNS, the horizons-sunroom fence in init.xml by tools/apply_core_patch_sl.py) and SM ("Sun room
map": PrivateMaps/C2C_Sol.py v5 = HZ/mapfix/v5), registered in content/r16/BATCHES_R16.tsv with status "patch 16.1",
PLUS new versions of nine files that belong to earlier batches (REPLACES), PLUS the engine rebuilt19b (a separate step,
`integrate.py engine use rebuilt19b`, the LAST step in and the FIRST step out: a grow engine + the define is the switch
that converts an old save at its next load). Stage B 16.1b (2026-12-09, DECISIONS_R16 36-38): the engine is rebuilt19b;
every build whose name starts with GROW_PREFIX (rebuilt19, rebuilt19b) grows a save, so the guards use the prefix; and
remove puts back the TIME STAMPS too - of the kept files (copy2), of init.xml (STAMPED: the fence's revert gives the
bytes back but a new time; the bench's fingerprint compares size and time), and of the files the install or the engine
step rewrites with the same bytes (TOUCHED: the DLL, HzAtlas.py, HzTapestry.py).

KEEP: before the first file of an install that brings SL + SM is copied, integrate copies the game's current version of
every REPLACES file into the keep folder (sha1 recorded; never overwritten while the record exists). BACK: `integrate.py
remove SL SM` deletes SL's files, takes the fence out, and then puts every kept file back byte for byte (verified), the
map script included, and deletes the keep folder. The game is then the pre-16.1 game byte for byte (proven on the
sandbox, INSTALL_161.md). final/ still carries 16.1 afterwards: the tools' way back is content/r16/grow/sb161/stage161.py
revert + a fresh assembly + patch_all_161.py revert (INSTALL_161.md section 7).
"""
import hashlib
import json
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
S = os.path.dirname(HERE)
CODES = ('SL', 'SM')
MAP_VERSION = 'v5'                  # SM: HZ/mapfix/v5/C2C_Sol.py
ENGINE = 'rebuilt21'                # Stage B 16.1b: rebuilt19b (DECISIONS_R16 36.1, 37); since 2026-12-13 rebuilt20 = rebuilt19b + the AI  # since 2026-12-14 rebuilt21 = rebuilt20 + the round-21 performance items
                                    # building valuation (engine/NOTES_REBUILT20.md)
GROW_PREFIX = ('rebuilt19', 'rebuilt20', 'rebuilt21')  # any grow engine (rebuilt19, rebuilt19b ...; rebuilt20 = rebuilt19b + the AI building  # + rebuilt21 (2026-12-14, engine/NOTES_REBUILT21.md: rebuilt20 + the round-21 performance items)
                                    # valuation, engine/NOTES_REBUILT20.md): the guards test these prefixes (str.startswith takes a tuple)
ENGINE_BEFORE = 'rebuilt18'
# game files 16.1 changes IN PLACE through a tool patch (the fence): their time stamp is recorded at keep and put back by
# back() when the bytes are the pre-16.1 bytes again
STAMPED = ('Assets/Config/init.xml',)
# game files the 16.1 install or its engine step REWRITES WITH THE SAME BYTES (rehearsal 16.1b, prove_161 R / C / D):
# the DLL (`engine use` / dllswap write the file anew, so its time is the swap's), and the two pack files that every
# `integrate.py install` refreshes (core patches AY and TX reset them to the pack copy, the later scripts patch them
# again: the same bytes, a new time). Their time stamp is recorded at keep and put back when the bytes equal the
# recorded ones; when they do not (another DLL in use, a later round), it is only noted - never a problem.
TOUCHED = ('Assets/CvGameCoreDLL.dll', 'Assets/Python/Contrib/HzAtlas.py', 'Assets/Python/Contrib/HzTapestry.py')
MAP_REL = 'PrivateMaps/C2C_Sol.py'
# game files (below the mod root, '/') that 16.1 REPLACES - owned by earlier batches (or round 13's map); kept at install
REPLACES = (
    'Assets/Python/Contrib/HzDeepTime.py',          # DT (round 13): waits on a grown map until its record is remapped
    'Assets/Python/Contrib/HzDeepTimeRules.py',     # DT (round 13, source DM): plot noise by the pre-growth index
    'Assets/Python/Contrib/HzWorldwright.py',       # KP (round 12): Earthworks waits on a grown map (review W1)
    'Assets/Python/Contrib/HzSunward.py',           # SW: beam by share, rivals per 104 places, veil rim inward, sight
    'Assets/Python/Contrib/HzSunwardData.py',       # SW: its tables
    'Assets/Python/Contrib/HzSunwardScreen.py',     # SU: the share line
    'Assets/XML/GameText/Modules/Horizons/Horizons_SU_CIV4GameText.xml',
    'Assets/XML/GameText/Modules/Horizons/Horizons_MF_CIV4GameText.xml',   # MF: the beam pedia key
    MAP_REL,                                        # SM: v4 -> v5
)
# game files 16.1 ADDS (batch SL; integrate removes them with SL)
ADDS = (
    'Assets/Python/Contrib/HzSolLayout.py',
    'Assets/Python/Contrib/HzGrow.py',
    'Assets/Python/Contrib/HzGrowRemap.py',
    'Assets/Modules/Horizons/Horizons_SL_GlobalDefines.xml',
)
RECORD = 'p161.json'
TMP = '.hz-tmp'


def sha1(p):
    if not os.path.isfile(p):
        return None
    h = hashlib.sha1()
    with open(p, 'rb') as f:
        h.update(f.read())
    return h.hexdigest()


def is_sandbox():
    return bool(os.environ.get('HZ_MOD_ROOT'))


def keep_dir(mod):
    """The keep folder: HZ/backups/p161 for the game, <sandbox>/backups_p161 for a sandbox (HZ_MOD_ROOT)."""
    return os.path.join(mod, 'backups_p161') if is_sandbox() else os.path.join(S, 'backups', 'p161')


def state(mod):
    p = os.path.join(keep_dir(mod), RECORD)
    if os.path.isfile(p):
        with open(p, encoding='utf-8') as f:
            return json.load(f)
    return {}


def stamp_record(mod, rels):
    """{rel: {sha1, atime_ns, mtime_ns}} of the game files rels that exist (16.1b, decision 36.7)."""
    out = {}
    for rel in rels:
        live = os.path.join(mod, *rel.split('/'))
        if os.path.isfile(live):
            s = os.stat(live)
            out[rel] = {'sha1': sha1(live), 'atime_ns': s.st_atime_ns, 'mtime_ns': s.st_mtime_ns}
    return out


def touched_back(mod, rec, what):
    """Put back the time stamps of TOUCHED files whose bytes equal the recorded ones. -> [lines] (notes only)."""
    out = []
    for rel, s in sorted(rec.items()):
        live = os.path.join(mod, *rel.split('/'))
        if not os.path.isfile(live) or os.stat(live).st_mtime_ns == s['mtime_ns']:
            continue
        if sha1(live) == s['sha1']:
            os.utime(live, ns=(s['atime_ns'], s['mtime_ns']))
            out.append('%s: %s rewritten with the same bytes - its time stamp put back' % (what, rel))
        else:
            out.append('%s: %s differs from before (left as it is; not a problem)' % (what, rel))
    return out


def keep(mod):
    """Keep the game's version of every REPLACES file (once; an existing record is never overwritten). -> [lines];
    raises SystemExit when a file is missing or a copy is not byte-identical (nothing of 16.1 installed then)."""
    st = state(mod)
    if st:
        return ['16.1: the pre-16.1 files are kept already (%d, since %s, %s)' % (len(st.get('files', {})), st.get('since'),
                                                                                 keep_dir(mod))]
    kd = keep_dir(mod)
    files = {}
    for rel in REPLACES:
        live = os.path.join(mod, *rel.split('/'))
        if not os.path.isfile(live):
            raise SystemExit('install STOPPED: %s is not in the game - 16.1 replaces it and must keep it first. Nothing of '
                             '16.1 was installed.' % rel)
        dst = os.path.join(kd, 'files', *rel.split('/'))
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy2(live, dst)
        h = sha1(live)
        if sha1(dst) != h:
            raise SystemExit('install STOPPED: the copy of %s in %s is not byte-identical. Nothing of 16.1 was installed.'
                             % (rel, kd))
        files[rel] = h
    stamps, touched = stamp_record(mod, STAMPED), stamp_record(mod, TOUCHED)
    rec = {'v': 2, 'files': files, 'stamps': stamps, 'touched': touched, 'since': __import__('time').strftime('%Y-%m-%d %H:%M:%S'),
           'note': 'patch 16.1: the game files it replaces, as they were before its install (tools/hz_p161.py)'}
    with open(os.path.join(kd, RECORD) + TMP, 'w', encoding='utf-8') as f:
        json.dump(rec, f, indent=1, sort_keys=True)
    os.replace(os.path.join(kd, RECORD) + TMP, os.path.join(kd, RECORD))
    return ['16.1: %d game files kept before 16.1 replaces them (%s)' % (len(files), kd)]


def back(mod):
    """remove SL SM: every kept file back, byte for byte (verified), then the keep folder goes. -> (ok, [lines])."""
    st = state(mod)
    kd = keep_dir(mod)
    if not st:
        return True, ['16.1: no record of kept files (%s) - nothing to put back' % kd]
    bad, n = [], 0
    for rel, h in sorted(st.get('files', {}).items()):
        kept = os.path.join(kd, 'files', *rel.split('/'))
        live = os.path.join(mod, *rel.split('/'))
        if sha1(kept) != h:
            bad.append('the kept copy of %s is missing or damaged - NOT put back' % rel)
            continue
        if sha1(live) != h:
            os.makedirs(os.path.dirname(live), exist_ok=True)
            shutil.copy2(kept, live + TMP)
            os.replace(live + TMP, live)
            n += 1
        else:
            shutil.copystat(kept, live)     # same bytes: the pre-16.1 time stamp all the same (16.1b)
        for q in (live + 'c', live + 'o') if live.endswith('.py') else ():
            if os.path.isfile(q):
                os.remove(q)            # compiled from the 16.1 version
        if sha1(live) != h:
            bad.append('%s is NOT as before 16.1 after the copy' % rel)
        elif int(os.path.getmtime(live)) != int(os.path.getmtime(kept)):
            bad.append('%s has its bytes back but not its time stamp' % rel)
    notes = []
    for rel, s in sorted(st.get('stamps', {}).items()):
        live = os.path.join(mod, *rel.split('/'))
        if sha1(live) == s['sha1']:
            os.utime(live, ns=(s['atime_ns'], s['mtime_ns']))
            notes.append('16.1: %s is byte-identical to before 16.1 - its time stamp put back too' % rel)
        else:
            notes.append('!!! 16.1: %s is NOT byte-identical to before 16.1 (another patch changed it since?) - its time '
                         'stamp is left as it is' % rel)
    notes += touched_back(mod, st.get('touched', {}), '16.1')
    if bad:
        return False, ['!!! 16.1: ' + b for b in bad] + notes + ['!!! 16.1: the keep folder %s is left as it is' % kd]
    shutil.rmtree(kd, ignore_errors=True)
    return True, ['16.1: %d kept files put back (%d of %d differed), every one VERIFIED byte-identical to before 16.1, '
                  'with its time stamp; keep folder removed' % (len(st['files']), n, len(st['files']))] + notes


def problems(mod, installed):
    """[problem] for integrate check: SL / SM installed without the record (remove could not put the files back)."""
    out = []
    if [b for b in CODES if b in installed] and not state(mod):
        out.append('16.1 is installed (%s) but no record of the pre-16.1 files exists in %s - remove SL SM could not put '
                   'them back' % (' '.join(b for b in CODES if b in installed), keep_dir(mod)))
    if state(mod):
        kd = keep_dir(mod)
        for rel, h in sorted(state(mod).get('files', {}).items()):
            if sha1(os.path.join(kd, 'files', *rel.split('/'))) != h:
                out.append('the kept pre-16.1 copy of %s is missing or damaged' % rel)
    return out


if __name__ == '__main__':
    mod = os.environ.get('HZ_MOD_ROOT') or os.path.dirname(S)
    print('patch 16.1: batches %s, map %s, engine %s (before: %s)' % (' '.join(CODES), MAP_VERSION, ENGINE, ENGINE_BEFORE))
    print('replaces %d game files, adds %d (+ the init.xml fence)' % (len(REPLACES), len(ADDS)))
    st = state(mod)
    print('record of kept files: %s' % (('%d files since %s in %s' % (len(st['files']), st.get('since'), keep_dir(mod)))
                                         if st else 'none (%s)' % keep_dir(mod)))
    for rel in REPLACES + ADDS:
        print('  %-70s %s' % (rel, (sha1(os.path.join(mod, *rel.split('/'))) or 'absent')[:12]))
