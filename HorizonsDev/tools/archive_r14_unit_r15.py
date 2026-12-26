# -*- coding: utf-8 -*-
"""archive_r14_unit_r15.py - round 15: freeze the INSTALLED round-14 tech unit (and the font textures as they are now)
into tools/tech_units/r14, so that a later removal of round 15 can swap round 14's unit back byte for byte.
(r14-tools, 2026-12-06; made by content/r15/tools/_stageb/make_archiver_r15.py from tools/archive_r12_unit_r14.py
with the round-14 sources. The fingerprint of record is tools/fingerprint_before_install_r15.json, taken by Stage B
step B0 with tools/fingerprint.py; round 14's own install fingerprint has size + time only.)

    python tools/archive_r14_unit_r15.py            make the archive (refuses if tools/tech_units/r14 exists: then it
                                                    compares the archive with the game and reports)
    python tools/archive_r14_unit_r15.py --check    compare an existing archive with the game and its records only

READ-ONLY toward the game: it reads <mod>/Assets (HZ_MOD_ROOT: a sandbox) and writes only tools/tech_units/r14.
Proofs before anything is written:
  1. the weave output the round-11 install used (the first of HorizonsDev/final/weave, content/r11/weave/out whose
     module file is the installed one) has the INSTALLED module tech file Assets/Modules/Horizons/
     Horizons_TX_CIV4TechInfos.xml, byte for byte;
  2. its patch applied on a scratch copy to the ORIGINAL core file (CIV4TechInfos.xml.pre-horizons.bak) gives the
     INSTALLED Assets/XML/Technologies/CIV4TechInfos.xml byte for byte (core_units.tech_preflight);
  3. both tech files and the backup agree with tools/fingerprint_after_install_r11.json (the round-11 install); the
     fonts are compared and the result is recorded.
Layout of tools/tech_units/r11 = that of tools/tech_units/r8 (a weave-output folder + unit.json + installed/ + fonts/ +
MANIFEST_SHA1.txt), so core_units.tech_sources / swap_unit / unit_meta / archive_problems use it unchanged.
"""
from __future__ import print_function
import hashlib
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import core_units as cu         # noqa: E402  (read-only use)

S = os.path.dirname(HERE)                                       # HorizonsDev
MOD = os.path.dirname(S)
ARCH = os.environ.get('HZ_R14_UNIT_ARCHIVE') or cu.R14_UNIT     # (proofs may write a scratch archive)
CANDIDATES = [os.path.join(S, 'content', 'r14', 'weave', 'out'), os.path.join(S, 'final', 'weave')]
FP_R11 = os.environ.get('HZ_R14_UNIT_FP') or os.path.join(HERE, 'fingerprint_before_install_r15.json')
CORE_REL = '/'.join(cu.TECH_CORE)
MOD_REL = '/'.join(cu.MODULE_DIR + ('Horizons_TX_CIV4TechInfos.xml',))
BAK_REL = CORE_REL + cu.BAK
FONT_RELS = ['/'.join(cu.FONT_DIR + (f,)) for f in cu.FONT_FILES]


def h(path, algo):
    if not os.path.isfile(path):
        return None
    d = hashlib.new(algo)
    with open(path, 'rb') as f:
        d.update(f.read())
    return d.hexdigest()


def source(root):
    """The first candidate weave output whose module file is the installed one (or the first, to report)."""
    inst = h(os.path.join(root, *MOD_REL.split('/')), 'sha256')
    for c in CANDIDATES:
        src = cu.tech_sources(c)
        if not src['problems'] and h(src['module'], 'sha256') == inst:
            return c
    return CANDIDATES[0]


def plan_files(root, src_dir):
    out = []
    for f in sorted(os.listdir(src_dir)):
        if os.path.isfile(os.path.join(src_dir, f)):
            out.append((f, os.path.join(src_dir, f), os.path.relpath(os.path.join(src_dir, f), S).replace(os.sep, '/')))
    for rel in (CORE_REL, BAK_REL, MOD_REL):
        out.append(('installed/' + rel, os.path.join(root, *rel.split('/')), rel))
    for rel in FONT_RELS:
        out.append(('fonts/' + rel.split('/')[-1], os.path.join(root, *rel.split('/')), rel))
    return out


def fp_compare(fp_path, root, rels):
    if not os.path.isfile(fp_path):
        return dict((r, 'no fingerprint') for r in rels)
    fp = json.load(open(fp_path, encoding='utf-8'))
    res = {}
    for r in rels:
        rec = fp.get(r)
        now = h(os.path.join(root, *r.split('/')), 'sha256')
        res[r] = 'missing in fingerprint' if not rec or len(rec) < 3 else ('=' if rec[2] == now else 'DIFFERS (%s)' % rec[2][:12])
    return res


def prove(root, src_dir, lines):
    src = cu.tech_sources(src_dir)
    if src['problems']:
        lines += ['PROBLEM ' + p for p in src['problems']]
        return False, None
    st = cu.tech_state(root)
    if st['kind'] != 'installed':
        lines.append('PROBLEM the tech unit in the game is not installed (%s)' % st['kind'])
        return False, None
    gen = cu.unit_round(root)
    if gen not in ('r14',):
        lines.append('PROBLEM the installed tech unit is generation %s, not round 14\'s' % gen)
        return False, None
    inst_mod = os.path.join(root, *MOD_REL.split('/'))
    m_ok = h(inst_mod, 'sha256') == h(src['module'], 'sha256')
    lines.append('%s 1. %s module file = installed %s (%s)' % ('ok  ' if m_ok else 'FAIL', os.path.relpath(src_dir, S),
                                                            MOD_REL, (h(inst_mod, 'sha256') or '-')[:12]))
    pre = cu.tech_preflight(root, src)
    core_now = open(st['core'], 'rb').read()
    p_ok = pre['ok'] and pre['expected'] == core_now
    lines.append('%s 2. its patch on a scratch copy of the pre-horizons backup = installed %s (%s)'
                 % ('ok  ' if p_ok else 'FAIL', CORE_REL, hashlib.sha256(core_now).hexdigest()[:12]))
    if not p_ok:
        lines += ['     ' + l for l in pre['lines']]
    res = fp_compare(FP_R11, root, [CORE_REL, BAK_REL, MOD_REL] + FONT_RELS)
    tech_ok = all(res[r] == '=' for r in (CORE_REL, BAK_REL, MOD_REL))
    sandbox = bool(os.environ.get('HZ_MOD_ROOT'))
    lines.append('%s 3. %s: tech files %s; fonts %s' % ('ok  ' if tech_ok else ('NOTE' if sandbox else 'FAIL'),
                 os.path.basename(FP_R11), 'all =' if tech_ok else res,
                 ', '.join('%s %s' % (r.split('/')[-1], res[r]) for r in FONT_RELS)))
    ok = m_ok and p_ok and (tech_ok or sandbox)
    meta = {'round': 14, 'made': time.strftime('%Y-%m-%d %H:%M'), 'from': src_dir, 'root': root,
            'module': src['name'], 'module_sha': h(src['module'], 'sha256'),
            'n_techs': len(cu.parse_techs(src['module'])[0]),
            'core_sha': hashlib.sha256(core_now).hexdigest(), 'pristine_sha': hashlib.sha256(pre['pristine']).hexdigest(),
            'placeholder_installed': None, 'placeholder_sha': None, 'files': {},
            'fingerprint': os.path.basename(FP_R11), 'by': 'tools/archive_r14_unit_r15.py (round 15)'}
    ph = cu.placeholder_path(root, src)
    if os.path.isfile(ph):
        meta['placeholder_installed'], meta['placeholder_sha'] = os.path.basename(ph), h(ph, 'sha256')
    lines.append('     placeholder text file in the game: %s' % (meta['placeholder_installed'] or 'none'))
    return ok, meta


def compare_existing(root, lines):
    bad = 0
    man = os.path.join(ARCH, 'MANIFEST_SHA1.txt')
    if not os.path.isfile(man):
        lines.append('FAIL %s exists but has no MANIFEST_SHA1.txt' % ARCH)
        return False
    for ln in open(man, encoding='utf-8').read().splitlines():
        if not ln or ln.startswith('#'):
            continue
        sha1, sha256, size, rel, origin = ln.split('\t')
        a = os.path.join(ARCH, *rel.split('/'))
        if h(a, 'sha1') != sha1:
            lines.append('FAIL archive file %s differs from the manifest' % rel)
            bad += 1
        if rel.startswith(('installed/', 'fonts/')):
            g = os.path.join(root, *origin.split('/'))
            if h(g, 'sha1') != sha1:
                lines.append('DIFF %s: the game now differs from the archive (%s)' % (rel, origin))
                bad += 1
    lines.append('%s archive %s vs manifest and game: %d differences' % ('ok  ' if not bad else 'NOTE', ARCH, bad))
    return not bad


def main(argv):
    root = os.environ.get('HZ_MOD_ROOT') or MOD
    lines = ['archive_r14_unit_r15 - game %s' % root]
    if os.path.isdir(ARCH) or '--check' in argv:
        if not os.path.isdir(ARCH):
            lines.append('FAIL no archive in %s' % ARCH)
            ok = False
        else:
            lines.append('%s exists already: comparing, nothing written' % ARCH)
            ok = compare_existing(root, lines)
        print('\n'.join(lines))
        return 0 if ok else 1
    src_dir = source(root)
    ok, meta = prove(root, src_dir, lines)
    if not ok:
        lines.append('NOT ARCHIVED: a proof failed (nothing written)')
        print('\n'.join(lines))
        return 1
    files = plan_files(root, src_dir)
    manifest = ['# sha1\tsha256\tsize\tarchive path\torigin (game-relative, or a HorizonsDev path)  - made %s' % meta['made']]
    os.makedirs(ARCH)
    for rel, src, origin in files:
        dst = os.path.join(ARCH, *rel.split('/'))
        if not os.path.isdir(os.path.dirname(dst)):
            os.makedirs(os.path.dirname(dst))
        cu.copy_exact(src, dst)
        if h(dst, 'sha256') != h(src, 'sha256'):
            lines.append('FAIL copy of %s differs from its source' % rel)
            ok = False
        if '/' not in rel:
            meta['files'][rel] = h(dst, 'sha256')
        manifest.append('%s\t%s\t%d\t%s\t%s' % (h(dst, 'sha1'), h(dst, 'sha256'), os.path.getsize(dst), rel, origin))
    with open(os.path.join(ARCH, 'unit.json'), 'w', encoding='utf-8') as f:
        json.dump(meta, f, indent=1)
    fonts = {'round': 'after round 14 (the round-14 unit; as installed on %s)' % meta['made'], 'made': meta['made'],
             'files': dict((rel.split('/')[-1], h(os.path.join(ARCH, *rel.split('/')), 'sha256'))
                           for rel, s_, o_ in files if rel.startswith('fonts/'))}
    with open(os.path.join(ARCH, 'fonts', 'unit.json'), 'w', encoding='utf-8') as f:
        json.dump(fonts, f, indent=1)
    with open(os.path.join(ARCH, 'MANIFEST_SHA1.txt'), 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(manifest) + '\n')
    lines.append('%s archived %d files into %s: %d technologies, module %s, installed core %s'
                 % ('ok  ' if ok else 'FAIL', len(files), ARCH, meta['n_techs'], meta['module_sha'][:12], meta['core_sha'][:12]))
    print('\n'.join(lines))
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
