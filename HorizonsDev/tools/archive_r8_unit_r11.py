# -*- coding: utf-8 -*-
"""archive_r8_unit_r11.py - round 11: freeze the INSTALLED round-8 tech unit (and the font textures as they are now)
into tools/tech_units/r8, so that a later removal of round 11 can swap round 8's unit back byte for byte.

    python tools/archive_r8_unit_r11.py            make the archive (refuses if tools/tech_units/r8 exists: then it
                                                   compares the archive with the game and reports)
    python tools/archive_r8_unit_r11.py --check    compare an existing archive with the game and its records only

READ-ONLY toward the game: it reads <mod>/Assets and writes only tools/tech_units/r8.  Modelled on
`core_units.py archive-r7` (it uses that module's read-only functions; core_units.py is not changed):
  1. the weave output the round-8 install used (HorizonsDev/final/weave; content/r8/weave/out holds the same bytes)
     has the INSTALLED module tech file Assets/Modules/Horizons/Horizons_TX_CIV4TechInfos.xml, byte for byte;
  2. its patch applied on a scratch copy to the ORIGINAL core file (CIV4TechInfos.xml.pre-horizons.bak) gives the
     INSTALLED Assets/XML/Technologies/CIV4TechInfos.xml byte for byte (core_units.tech_preflight);
  3. both tech files and the backup agree with tools/fingerprint_after_install_r8.json and with the latest install
     fingerprint (fingerprint_after_install_r10.json); the font textures are compared with both and the result is
     recorded (rounds 9 / 10 changed the fonts after round 8, so they are archived AS INSTALLED NOW).
Layout of tools/tech_units/r8 (the top level is a weave-output folder, as tools/tech_units/r7 is, so that
core_units.tech_sources / swap_unit can use it once taught round 8 as an archived generation):
  apply_core_patch_techs.py, core_patch_techs.json, emit_summary.json, Horizons_TX_CIV4TechInfos.xml,
  Horizons_TX_placeholder_CIV4GameText.xml      the weave output (final/weave)
  unit.json                                     round-7-style record (sha256; core_units.unit_meta / archive_problems)
  installed/Assets/XML/Technologies/CIV4TechInfos.xml (+ .pre-horizons.bak), installed/Assets/Modules/Horizons/
  Horizons_TX_CIV4TechInfos.xml                 the installed tech files themselves
  fonts/GameFont.tga, fonts/GameFont_75.tga, fonts/unit.json   the font textures as installed now (r7_fonts' form)
  MANIFEST_SHA1.txt                             sha1, sha256, size and origin of every file above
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
ARCH = os.path.join(HERE, 'tech_units', 'r8')
SRC = os.path.join(S, 'final', 'weave')
R8_OUT = os.path.join(S, 'content', 'r8', 'weave', 'out')
FP_R8 = os.path.join(HERE, 'fingerprint_after_install_r8.json')
FP_LAST = os.path.join(HERE, 'fingerprint_after_install_r10.json')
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


def plan_files(root):
    """[(archive relative path, source path, origin label)] in archive order."""
    out = []
    for f in sorted(os.listdir(SRC)):
        if os.path.isfile(os.path.join(SRC, f)):
            out.append((f, os.path.join(SRC, f), 'final/weave/' + f))
    for rel in (CORE_REL, BAK_REL, MOD_REL):
        out.append(('installed/' + rel, os.path.join(root, *rel.split('/')), rel))
    for rel in FONT_RELS:
        out.append(('fonts/' + rel.split('/')[-1], os.path.join(root, *rel.split('/')), rel))
    return out


def fp_compare(fp_path, root, rels):
    if not os.path.isfile(fp_path):
        return {r: 'no fingerprint' for r in rels}
    fp = json.load(open(fp_path, encoding='utf-8'))
    res = {}
    for r in rels:
        rec = fp.get(r)
        now = h(os.path.join(root, *r.split('/')), 'sha256')
        res[r] = 'missing in fingerprint' if not rec or len(rec) < 3 else ('=' if rec[2] == now else 'DIFFERS (%s)' % rec[2][:12])
    return res


def prove(root, lines):
    """The three proofs. -> (ok, meta parts)."""
    ok = True
    src = cu.tech_sources(SRC)
    if src['problems']:
        lines += ['PROBLEM ' + p for p in src['problems']]
        return False, None
    st = cu.tech_state(root)
    if st['kind'] != 'installed':
        lines.append('PROBLEM the tech unit in the game is not installed (%s)' % st['kind'])
        return False, None
    inst_mod = os.path.join(root, *MOD_REL.split('/'))
    m_ok = h(inst_mod, 'sha256') == h(src['module'], 'sha256')
    lines.append('%s 1. final/weave module file = installed %s (%s)' % ('ok  ' if m_ok else 'FAIL', MOD_REL,
                                                                          (h(inst_mod, 'sha256') or '-')[:12]))
    same_out = all(h(os.path.join(SRC, f), 'sha256') == h(os.path.join(R8_OUT, f), 'sha256') for f in os.listdir(SRC))
    lines.append('%s    final/weave = content/r8/weave/out, file for file' % ('ok  ' if same_out else 'NOTE'))
    pre = cu.tech_preflight(root, src)
    core_now = open(st['core'], 'rb').read()
    p_ok = pre['ok'] and pre['expected'] == core_now
    lines.append('%s 2. its patch on a scratch copy of the pre-horizons backup = installed %s (%s)'
                 % ('ok  ' if p_ok else 'FAIL', CORE_REL, hashlib.sha256(core_now).hexdigest()[:12]))
    if not p_ok:
        lines += ['     ' + l for l in pre['lines']]
    ok = ok and m_ok and p_ok
    for fp in (FP_R8, FP_LAST):
        res = fp_compare(fp, root, [CORE_REL, BAK_REL, MOD_REL] + FONT_RELS)
        tech_ok = all(res[r] == '=' for r in (CORE_REL, BAK_REL, MOD_REL))
        lines.append('%s 3. %s: tech files %s; fonts %s' % ('ok  ' if tech_ok else 'FAIL', os.path.basename(fp),
                     'all =' if tech_ok else res, ', '.join('%s %s' % (r.split('/')[-1], res[r]) for r in FONT_RELS)))
        ok = ok and tech_ok
    meta = {'round': 8, 'made': time.strftime('%Y-%m-%d %H:%M'), 'from': SRC, 'root': root,
            'module': src['name'], 'module_sha': h(src['module'], 'sha256'),
            'n_techs': len(cu.parse_techs(src['module'])[0]),
            'core_sha': hashlib.sha256(core_now).hexdigest(), 'pristine_sha': hashlib.sha256(pre['pristine']).hexdigest(),
            'placeholder_installed': None, 'placeholder_sha': None, 'files': {},
            'fingerprint': os.path.basename(FP_R8), 'by': 'tools/archive_r8_unit_r11.py (round 11)'}
    ph = cu.placeholder_path(root, src)
    if os.path.isfile(ph):
        meta['placeholder_installed'], meta['placeholder_sha'] = os.path.basename(ph), h(ph, 'sha256')
    lines.append('     placeholder text file in the game: %s' % (meta['placeholder_installed'] or 'none (all tech texts are staged in the thread batches)'))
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
        g = os.path.join(root, *origin.split('/')) if not origin.startswith('final/') else os.path.join(S, *origin.split('/'))
        if h(g, 'sha1') != sha1:
            lines.append('DIFF %s: the game / source (%s) now differs from the archive' % (rel, origin))
            bad += 1
    lines.append('%s archive %s vs manifest and game: %d differences' % ('ok  ' if not bad else 'NOTE', ARCH, bad))
    return not bad


def main(argv):
    root = os.environ.get('HZ_MOD_ROOT') or MOD
    lines = ['archive_r8_unit_r11 - game %s' % root]
    if os.path.isdir(ARCH) or '--check' in argv:
        if not os.path.isdir(ARCH):
            lines.append('FAIL no archive in %s' % ARCH)
            ok = False
        else:
            lines.append('%s exists already: comparing, nothing written' % ARCH)
            ok = compare_existing(root, lines)
        print('\n'.join(lines))
        return 0 if ok else 1
    ok, meta = prove(root, lines)
    if not ok:
        lines.append('NOT ARCHIVED: a proof failed (nothing written)')
        print('\n'.join(lines))
        return 1
    files = plan_files(root)
    manifest = ['# sha1\tsha256\tsize\tarchive path\torigin (game-relative, or final/weave/<file>)  - made %s' % meta['made']]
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
    fonts = {'round': 'after round 10 (as installed on %s; round 8 left other textures: fingerprint_after_install_r8.json)'
                      % meta['made'], 'made': meta['made'],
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
