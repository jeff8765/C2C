# -*- coding: utf-8 -*-
"""Round 12 proofs (r12-tools, 2026-12-01): a sandbox copy of the ROUND-11 game AS IT IS NOW, for integrate.py /
test_stage.py with round 12 (HZ_MOD_ROOT=<dir>). Read-only for the game.

    python tools/proofs_r12/sbx12.py make <dir>

= tools/proofs_r11/sbx11.py make (the pack's folders, the mod's Python, the MLF, P2K, the Sol map, the core tech folder,
the fonts, round 10's core files, the DLL and its record, the variant in use, the state archives r7 / r8 / r9) + what a
round-12 install touches beyond that: Assets/Config (JK's init.xml line), the core build schema
Assets/XML/Schema/C2C_CIV4UnitSchema.xml (KA's tags), the round-10 state archive the round-11 install made
(backups/r10_state -> <dir>/backups_r10_state) and the city governor's installer (<dir>/HorizonsDev/governor, so that
its MOD is the sandbox).
"""
import os, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.dirname(HERE)
HZ = os.path.dirname(TOOLS)
MOD = os.path.dirname(HZ)
sys.path.insert(0, os.path.join(TOOLS, 'proofs_r11'))
sys.path.insert(0, os.path.join(TOOLS, 'proofs_r7'))
sys.path.insert(0, os.path.join(TOOLS, 'proofs_r10'))
import sbx11    # noqa: E402

EXTRA_DIRS = [('Assets', 'Config')]
EXTRA_FILES = ['Assets/XML/Schema/C2C_CIV4UnitSchema.xml', 'Assets/XML/GlobalDefinesAlt.xml']


def unstage(dst):
    """The game may hold a TEST STAGE of the bench owner (tools/test_stage_manifest.json): the copy is put back to the
    game without it, from the manifest's own records (read only): every file the stage created is deleted from the
    COPY, every watched file and the shared art define get the kept copy from before the stage; each is then compared
    with the hash the manifest wrote down. -> [lines]; SystemExit when the copy cannot be made clean."""
    import json, hashlib
    man = os.path.join(TOOLS, 'test_stage_manifest.json')
    if not os.path.isfile(man):
        return []
    m = json.load(open(man))
    sh = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest() if os.path.isfile(p) else None
    to_copy = lambda p: os.path.join(dst, os.path.relpath(p, MOD))
    lines, n = ['the game holds a test stage (%s): undone in the COPY from its manifest' % ' '.join(m.get('batches', []))], 0
    for p in m.get('created', []) + m.get('tmp', []):
        q = to_copy(p)
        if os.path.isfile(q):
            os.remove(q)
            n += 1
    for p, w in sorted((m.get('watch') or {}).items()):
        q = to_copy(p)
        if sh(w['copy']) != w['sha']:
            raise SystemExit('sbx12: the stage\'s kept copy of %s is damaged - wait until the stage is removed' % p)
        if sh(q) != w['sha']:
            os.makedirs(os.path.dirname(q), exist_ok=True)
            shutil.copy2(w['copy'], q)
    # Stage G1 (test_stage --over-installed): installed files the stage replaced get their kept originals in the COPY
    for p, w in sorted((m.get('over') or {}).items()):
        q = to_copy(p)
        if sh(w['copy']) != w['sha']:
            raise SystemExit('sbx12: the stage\'s kept original of %s is damaged - wait until the stage is removed' % p)
        if sh(q) != w['sha']:
            os.makedirs(os.path.dirname(q), exist_ok=True)
            shutil.copy2(w['copy'], q)
    sk = m.get('skyline')
    if sk:
        q = to_copy(sk['path'])
        if sh(sk['copy']) != sk['sha']:
            raise SystemExit('sbx12: the stage\'s kept art define is damaged - wait until the stage is removed')
        shutil.copy2(sk['copy'], q)
        if sh(q) != sk['sha']:
            raise SystemExit('sbx12: could not put the art define back in the copy')
    mp = m.get('map')       # round 13 (tools, 2026-12-05): batch DM's stage replaced PrivateMaps/C2C_Sol.py
    if mp:
        q = to_copy(mp['path'])
        s1 = lambda x: hashlib.sha1(open(x, 'rb').read()).hexdigest() if os.path.isfile(x) else None
        if mp.get('had'):
            if s1(mp['copy']) != mp['sha1']:
                raise SystemExit('sbx12: the stage\'s kept map script is damaged - wait until the stage is removed')
            shutil.copy2(mp['copy'], q)
            if s1(q) != mp['sha1']:
                raise SystemExit('sbx12: could not put the map script back in the copy')
        elif os.path.isfile(q):
            os.remove(q)
        lines.append('  the map script put back as before the stage (sha1 %s)' % (mp.get('sha1') or 'none: deleted')[:12])
    for p in m.get('created', []):              # empty folders the stage's files leave in the copy
        d = os.path.dirname(to_copy(p))
        while os.path.isdir(d) and not os.listdir(d) and os.path.normcase(d) != os.path.normcase(dst):
            os.rmdir(d)
            d = os.path.dirname(d)
    if m.get('engine'):
        lines.append('NOTE: the stage switched the DLL - the copy has the stage\'s DLL unless the watched copy put it back')
    lines.append('  %d files of the stage deleted from the copy, %d watched files and %s put back' % (
        n, len(m.get('watch') or {}), 'the shared art define' if sk else 'no art define'))
    return lines


def make(dst):
    sbx11.make(dst)
    n = 0
    for parts in EXTRA_DIRS:
        src = os.path.join(MOD, *parts)
        d = os.path.join(dst, *parts)
        if os.path.isdir(src) and not os.path.isdir(d):
            shutil.copytree(src, d)
            n += sum(len(f) for _, _, f in os.walk(d))
    for rel in EXTRA_FILES:
        for q in (os.path.join(MOD, *rel.split('/')), os.path.join(MOD, *rel.split('/')) + '.pre-horizons.bak'):
            d = os.path.join(dst, os.path.relpath(q, MOD))
            if os.path.isfile(q) and not os.path.isfile(d):
                os.makedirs(os.path.dirname(d), exist_ok=True)
                shutil.copy2(q, d)
                n += 1
    s = os.path.join(HZ, 'backups', 'r10_state')
    if os.path.isdir(s) and not os.path.isdir(os.path.join(dst, 'backups_r10_state')):
        shutil.copytree(s, os.path.join(dst, 'backups_r10_state'))
        print('  backups/r10_state -> backups_r10_state')
    # 2026-12-02 (Act III installed in the game): the round-11 state archive the first round-12 install made and the
    # Act I engine record, when present - the sandbox's integrate.py (HZ_MOD_ROOT) reads them from <dst>
    s = os.path.join(HZ, 'backups', 'r11_state')
    if os.path.isdir(s) and not os.path.isdir(os.path.join(dst, 'backups_r11_state')):
        shutil.copytree(s, os.path.join(dst, 'backups_r11_state'))
        print('  backups/r11_state -> backups_r11_state')
    s = os.path.join(HZ, 'backups', 'r12_engine.json')
    if os.path.isfile(s) and not os.path.isfile(os.path.join(dst, 'backups_r12_engine.json')):
        shutil.copy2(s, os.path.join(dst, 'backups_r12_engine.json'))
        print('  backups/r12_engine.json -> backups_r12_engine.json')
    g = os.path.join(dst, 'HorizonsDev', 'governor')
    os.makedirs(g, exist_ok=True)
    for f in ('install_governor.py', 'CityGovernor.py'):
        shutil.copy2(os.path.join(HZ, 'governor', f), os.path.join(g, f))
    print('  + %d round-12 files (Config, the build schema); the governor installer in %s' % (n, g))
    for l in unstage(dst):          # last: the copy is the game WITHOUT a bench test stage
        print('  ' + l)
    return 0


if __name__ == '__main__':
    a = sys.argv[1:]
    if len(a) == 2 and a[0] == 'make':
        sys.exit(make(a[1]))
    raise SystemExit(__doc__)
