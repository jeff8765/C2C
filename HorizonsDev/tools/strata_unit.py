# -*- coding: utf-8 -*-
"""Round 10 "Strata" (tools engineer r10-tools, 2026-11-16/17): the parts of round 10 that are not module files,
shared by integrate.py, test_stage.py, apply_core_patch_r10.py and the proofs (tools/proofs_r10). Details in
tools/R10_TOOLS.md.

  THE ENGINE UNIT  the DLL variant (rebuilt8 ...) is switched through engine/dllswap.py - its own code, imported and
                   pointed at the mod root in use (the game, or a sandbox copy: HZ_MOD_ROOT), so a proof on a copy runs
                   exactly the code that switches the game's DLL. The variant comes from engine/dll/<name>/ (dllswap's
                   variants); one that is only in content/r10/engine/dll/<name>/ is copied there first (verified).
                   What was in use before round 10 is written down (backups/r10_engine.json; sandbox:
                   <sandbox>/backups_r10_engine.json) and comes back when the last round-10 batch goes.
  THE PLOT-ART FILE  Assets/XML/Buildings/CIV4PlotLSystem.xml is GENERATED (content/r10/engine/gfx/make_layer_lsystem.py)
                   against the ORIGINAL live file and the batches as they are gathered; gather keeps the result with
                   its source hash in final/strata (strata.json), apply_core_patch_r10.py installs it like a core patch.
  THE CORE FILES   every file round 10 changes in place (CORE_FILES): test_stage watches them, the sandbox maker
                   copies them, check reports them.
"""
import hashlib, importlib.util, io, json, os, re, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
S = os.path.dirname(HERE)
R10 = os.path.join(S, 'content', 'r10')
REAL_MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
GEN_LSYSTEM = os.path.join(R10, 'engine', 'gfx', 'make_layer_lsystem.py')
PY_PATCH = os.path.join(R10, 'engine', 'python', 'strata_py_patch.py')
R10_DLL_SRC = os.path.join(R10, 'engine', 'dll')
# round 12 (r12-tools, 2026-12-01): engine rebuilt15 (content/r12/engine/ENGINE_BUILD_R15.md) - its variants are built
# into content/r12/engine/dll/<name>/ and copied into engine/dll like round 10's (variant_state / ensure_variant)
R12_DLL_SRC = os.path.join(S, 'content', 'r12', 'engine', 'dll')
# round 13 (r13-tools, 2026-12-05): the rivals engine rebuilt16 (rebuilt15b + three AI items, same interface, no save-format
# change; content/r13/engine/ENGINE_BUILD_R16.md) - its release candidates live in content/r13/engine/dll/<name>/
R13_DLL_SRC = os.path.join(S, 'content', 'r13', 'engine', 'dll')
# 2026-12-02 (Stage E): the final names (rebuilt15 = rc2, as rebuilt8 = rc3 in round 10) live only in the real variants
# home engine/dll/<name>; a sandbox's variants home gets them from there
DLL_SOURCES = (R10_DLL_SRC, R12_DLL_SRC, R13_DLL_SRC, os.path.join(S, 'engine', 'dll'))
DEFAULT_DLL = 'rebuilt8'            # the final DLL (decision 22: rebuilt7g + core1 + core2 + ai + gfx, built once)
DLL_PREFIX = ('rebuilt8', 'rebuilt9', 'rebuilt10', 'rebuilt11', 'rebuilt12', 'rebuilt13', 'rebuilt14', 'rebuilt15', 'rebuilt16', 'rebuilt17', 'rebuilt18', 'rebuilt19', 'rebuilt20', 'rebuilt21')   # + rebuilt20 (2026-12-13, engine/NOTES_REBUILT20.md)  # + rebuilt21 (2026-12-14, engine/NOTES_REBUILT21.md: rebuilt20 + the round-21 performance items)
#   # round 14 (decisions 39, 40.3): + rebuilt17, rebuilt18; a round-10 engine is a rebuilt8 variant (rebuilt8, rebuilt8-rc1, -rc2 ...) or a / round 16 (r16 decision 30, ENGINE_R19.md): + rebuilt19 = rebuilt18 + Sun Room grow + fog export
                                        # later engine built on it (rebuilt9 = rebuilt8 + save compaction, 2026-11-19);
                                        # every use is str.startswith or a "%s" in a message, so a tuple works
BAK = '.pre-horizons.bak'
TMP = '.hz-tmp'

LSYS_REL = 'Assets/XML/Buildings/CIV4PlotLSystem.xml'
LSYS_MARK = b'Horizons round 10 "Strata"'
OPTION_REL = 'Assets/XML/GameInfo/CIV4GameOptionInfos.xml'
SCHEMA_REL = 'Assets/XML/Schema/C2C_CIV4TerrainSchema.xml'
# every file of the mod that round 10 changes IN PLACE (not a pack file): who changes it
CORE_FILES = (
    (SCHEMA_REL, 'GX: the three layer tags (staging/GX/_work/apply_core_patch_gx.py)'),
    (OPTION_REL, 'GX: the game option, LAST entry (tools/apply_core_patch_r10.py)'),
    (LSYS_REL, 'GX: the generated plot-art file (tools/apply_core_patch_r10.py)'),
    ('Assets/XML/GameText/Global_CIV4GameText.xml', 'GU: one English line (staging/GU/_work/apply_core_patch_gu.py)'),
    ('Assets/XML/GameText/Improvements_CIV4GameText.xml', 'GU: one English line'),
    ('Assets/XML/GameText/Build_CIV4GameText.xml', 'GU: one English line'),
    ('Assets/Python/CvGameUtils.py', 'GX: doPillageGold (content/r10/engine/python/strata_py_patch.py)'),
    ('Assets/Python/EntryPoints/CvRandomEventInterface.py', 'GX: 9 lines (strata_py_patch.py)'),
    ('Assets/Python/Contrib/HzAtlas.py', 'GX: 1 line (strata_py_patch.py; a pack file of AY - final/ carries it edited)'),
)
ENGINE_FILES = ('Assets/CvGameCoreDLL.dll', 'Assets/CvGameCoreDLL.pdb')


def sha256(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def sha1(p):
    h = hashlib.sha1()
    with open(p, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def is_sandbox(mod):
    sb = os.environ.get('HZ_MOD_ROOT')
    return bool(sb) and os.path.normcase(os.path.abspath(sb)) == os.path.normcase(os.path.abspath(mod))


def is_real(mod):
    return os.path.normcase(os.path.abspath(mod)) == os.path.normcase(os.path.abspath(REAL_MOD))


# ------------------------------------------------------------------------------------------------ the engine unit
def dllswap_script():
    """engine/dllswap.py of this HorizonsDev, or HZ_DLLSWAP (a clone has no engine folder: the proofs point it at the
    real file - it is only imported, never changed)."""
    return os.environ.get('HZ_DLLSWAP') or os.path.join(S, 'engine', 'dllswap.py')


def variants_home(mod):
    """The folder whose dll/<name>/ are the DLL variants: engine/ beside dllswap.py for the game; for a sandbox
    <sandbox>/HorizonsDev/engine (the proofs put copies of rebuilt7g and the round-10 variant there)."""
    if is_sandbox(mod):
        return os.path.join(mod, 'HorizonsDev', 'engine')
    return os.path.dirname(dllswap_script())


_swappers = {}


def swapper(mod):
    """engine/dllswap.py as a module, pointed at <mod>/Assets. For the game nothing is changed but the paths it
    computes itself; for a sandbox also its game check (no game reads a copy) and its variants folder."""
    key = os.path.normcase(os.path.abspath(mod))
    if key in _swappers:
        return _swappers[key]
    script = dllswap_script()
    if not os.path.isfile(script):
        raise SystemExit('engine unit: %s does not exist (HZ_DLLSWAP)' % script)
    old = sys.dont_write_bytecode
    sys.dont_write_bytecode = True
    try:
        spec = importlib.util.spec_from_file_location('hz_dllswap_%d' % len(_swappers), script)
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
    finally:
        sys.dont_write_bytecode = old
    a = os.path.join(mod, 'Assets')
    m.ASSETS = a
    m.DLL = os.path.join(a, 'CvGameCoreDLL.dll')
    m.PDB = os.path.join(a, 'CvGameCoreDLL.pdb')
    m.BAK = m.DLL + '.pre-horizons-perf.bak'
    m.PDB_BAK = m.PDB + '.pre-horizons-perf.bak'
    m.AUTOMATE_FILE = os.path.join(a, 'Modules', 'Horizons', 'Horizons_QP_CIV4AutomateInfos.xml')
    m.HERE = variants_home(mod)
    if is_sandbox(mod):
        m.game_running = lambda: False
    _swappers[key] = m
    return m


def dll_in_use(mod):
    """(variant name or 'unknown', sha1 of the live DLL)."""
    m = swapper(mod)
    if not os.path.isfile(m.DLL):
        return 'missing', None
    return m.identify(), sha1(m.DLL)


def variant_files(mod, name):
    d = os.path.join(variants_home(mod), 'dll', name)
    return os.path.join(d, 'CvGameCoreDLL.dll'), os.path.join(d, 'CvGameCoreDLL.pdb')


def variant_state(mod, name):
    """'present' | 'copyable' (only in content/r10/engine/dll) | 'missing'."""
    dll, pdb = variant_files(mod, name)
    if os.path.isfile(dll):
        return 'present'
    if variant_source(name):
        return 'copyable'
    return 'missing'


def variant_source(name):
    """The folder content/r10/engine/dll/<name> or (round 12) content/r12/engine/dll/<name> holding the variant's DLL,
    or None (the first that has it)."""
    for d in DLL_SOURCES:
        if os.path.isfile(os.path.join(d, name, 'CvGameCoreDLL.dll')):
            return os.path.join(d, name)
    return None


def ensure_variant(mod, name):
    """The variant in dllswap's folder: copied there from content/r10/engine/dll/<name> (round 12: or
    content/r12/engine/dll/<name>) when it is only there (DLL and PDB, each to a temporary name, compared, renamed).
    -> (ok, line)."""
    st = variant_state(mod, name)
    if st == 'present':
        return True, 'variant %s: present in %s' % (name, os.path.join(variants_home(mod), 'dll', name))
    if st == 'missing':
        return False, ('variant %s: not in %s and not in %s - build it first, or name another one (--dll)'
                       % (name, os.path.join(variants_home(mod), 'dll'), ' / '.join(DLL_SOURCES)))
    dst_dll, dst_pdb = variant_files(mod, name)
    os.makedirs(os.path.dirname(dst_dll), exist_ok=True)
    vsrc = variant_source(name)
    for f, dst in (('CvGameCoreDLL.dll', dst_dll), ('CvGameCoreDLL.pdb', dst_pdb)):
        src = os.path.join(vsrc, f)
        if not os.path.isfile(src):
            continue
        shutil.copy2(src, dst + TMP)
        if sha256(dst + TMP) != sha256(src):
            os.remove(dst + TMP)
            return False, 'variant %s: copy of %s failed (hash differs)' % (name, f)
        os.replace(dst + TMP, dst)
    return True, 'variant %s: copied from %s (sha1 %s)' % (name, vsrc, sha1(dst_dll)[:12])


def dll_use(mod, name):
    """dllswap.py use <name> on <mod>. -> (ok, [lines])."""
    m = swapper(mod)
    old_argv, old_out = sys.argv, sys.stdout
    buf = io.StringIO()
    sys.argv, sys.stdout = ['dllswap.py', 'use', name], buf
    ok, why = True, ''
    try:
        m.main()
    except SystemExit as e:
        ok = e.code in (None, 0)
        why = '' if ok else str(e.code)
    finally:
        sys.argv, sys.stdout = old_argv, old_out
    lines = [l for l in buf.getvalue().splitlines() if l.strip()]
    if why:
        lines.append('dllswap REFUSED: ' + why)
    now = m.identify() if os.path.isfile(m.DLL) else 'missing'
    if ok and now != name:
        ok = False
        lines.append('dllswap: %s is in use after the switch, not %s' % (now, name))
    return ok, lines


def engine_state_path(mod):
    if is_sandbox(mod):
        return os.path.join(mod, 'backups_r10_engine.json')
    return os.path.join(S, 'backups', 'r10_engine.json')


def engine_state(mod):
    p = engine_state_path(mod)
    if os.path.isfile(p):
        with open(p, encoding='utf-8') as f:
            return json.load(f)
    return {}


def save_engine_state(mod, st):
    p = engine_state_path(mod)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p + TMP, 'w', encoding='utf-8') as f:
        json.dump(st, f, indent=1)
    os.replace(p + TMP, p)


def drop_engine_state(mod):
    p = engine_state_path(mod)
    if os.path.isfile(p):
        os.remove(p)


def wanted_dll(argv=None):
    """The variant an install / a test stage asks for: --dll <name> (or --dll=<name>), else HZ_R10_DLL, else None."""
    argv = sys.argv if argv is None else argv
    for i, a in enumerate(argv):
        if a == '--dll' and i + 1 < len(argv):
            return argv[i + 1]
        if a.startswith('--dll='):
            return a.split('=', 1)[1]
    return os.environ.get('HZ_R10_DLL') or None


# ------------------------------------------------------------------------------------------------ the plot-art file
def lsystem_source(mod):
    """(path, sha256, problem) of the ORIGINAL plot-art file of <mod>: the live file when it is not a generated one,
    else its .pre-horizons.bak (the copy apply_core_patch_r10.py kept), else a problem."""
    p = os.path.join(mod, *LSYS_REL.split('/'))
    if not os.path.isfile(p):
        return None, None, '%s is missing' % LSYS_REL
    if LSYS_MARK not in open(p, 'rb').read():
        return p, sha256(p), None
    b = p + BAK
    if os.path.isfile(b) and LSYS_MARK not in open(b, 'rb').read():
        return b, sha256(b), None
    return None, None, ('%s is a generated round-10 file and no original is kept beside it (%s) - put the original '
                        'back first' % (LSYS_REL, os.path.basename(b)))


def lsystem_nifs(path):
    """Lower-case 'art/...' NIF / KFM paths the generated round-10 productions of a plot-art file name."""
    raw = open(path, 'rb').read().decode('latin-1')
    i = raw.find('Horizons round 10 "Strata"')
    out = set()
    if i < 0:
        return out
    for m in re.finditer(r'Class="Scalar">(?:NIF|KFM):([^<]+)<', raw[i:]):
        out.add(m.group(1).strip().replace('\\', '/').lower())
    return out


def generate_lsystem(mod, out_root, python=None):
    """Run the generator against the ORIGINAL plot-art file of <mod> into <out_root>/Assets/XML/Buildings/; write
    <out_root>/strata.json (source and result hashes, the generator's and the Python patch's hashes). -> (ok, lines)."""
    src, src_sha, prob = lsystem_source(mod)
    if prob:
        return False, [prob]
    if not os.path.isfile(GEN_LSYSTEM):
        return False, ['the plot-art generator %s does not exist' % GEN_LSYSTEM]
    if os.path.isdir(out_root):
        shutil.rmtree(out_root)
    out = os.path.join(out_root, *LSYS_REL.split('/'))
    r = subprocess.run([python or sys.executable, '-I', GEN_LSYSTEM, '--live=' + src, '--out=' + out],
                       capture_output=True, text=True, encoding='utf-8', errors='replace')
    text = (r.stdout or '') + (r.stderr or '')
    if r.returncode != 0 or not os.path.isfile(out):
        return False, ['make_layer_lsystem.py failed (exit %d): %s' % (r.returncode, text.strip()[-600:])]
    rep = os.path.join(out_root, 'make_layer_lsystem.report.txt')
    skipped = [l for l in text.splitlines() if l.startswith('SKIPPED')]
    drawn = re.search(r'\((\d+) complementary Types drawn, (\d+) skipped\)', open(rep, encoding='ascii', errors='replace').read()) \
        if os.path.isfile(rep) else None
    st = {'source': os.path.relpath(src, mod).replace(os.sep, '/'), 'source_sha256': src_sha,
          'generated_sha256': sha256(out), 'generated_bytes': os.path.getsize(out),
          'generator_sha256': sha256(GEN_LSYSTEM),
          'py_patch_sha256': sha256(PY_PATCH) if os.path.isfile(PY_PATCH) else None,
          'drawn': int(drawn.group(1)) if drawn else None, 'skipped': skipped,
          'nifs': sorted(lsystem_nifs(out))}
    with open(os.path.join(out_root, 'strata.json'), 'w', encoding='utf-8') as f:
        json.dump(st, f, indent=1)
    lines = ['plot-art file generated from %s (sha256 %s): %d bytes, %s complementary Types drawn, %d skipped; %d '
             'models named' % (st['source'], src_sha[:12], st['generated_bytes'], st['drawn'], len(skipped), len(st['nifs']))]
    lines += ['  ' + l for l in skipped]
    return True, lines


def strata_dir(default=None):
    return os.environ.get('HZ_STRATA_DIR') or default or os.path.join(S, 'final', 'strata')


def strata_data(d=None):
    d = d or strata_dir()
    p = os.path.join(d, 'strata.json')
    if not os.path.isfile(p):
        return None
    with open(p, encoding='utf-8') as f:
        st = json.load(f)
    st['dir'] = d
    st['file'] = os.path.join(d, *LSYS_REL.split('/'))
    return st


# ------------------------------------------------------------------------------------------------ the Python patch
def py_patch_module():
    """content/r10/engine/python/strata_py_patch.py as a module (its EDITS table, MARK and split())."""
    old = sys.dont_write_bytecode
    sys.dont_write_bytecode = True
    try:
        spec = importlib.util.spec_from_file_location('hz_strata_py_patch', PY_PATCH)
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
    finally:
        sys.dont_write_bytecode = old
    return m


def edit_pack_file(path, rel):
    """Apply strata_py_patch.py's edits of file <rel> ('Assets/Python/Contrib/HzAtlas.py') to the copy at <path>
    (final/'s copy of a pack file), exactly as its apply does to the game's copy. -> number of lines edited (0 when
    already edited). SystemExit when an original line is not found the expected number of times."""
    m = py_patch_module()
    edits = [e for e in m.EDITS if e[0] == rel]
    if not edits:
        return 0
    lines = io.open(path, encoding='latin-1', newline='').read().splitlines(True)
    n = 0
    for rel_, old, new, count, why in edits:
        marked = m.MARK % old
        n_old = sum(1 for l in lines if m.split(l)[1] == old)
        n_done = sum(1 for l in lines if m.split(l)[1] == new + marked)
        if n_done == count and n_old == 0:
            continue
        if n_old != count or n_done:
            raise SystemExit('strata_py_patch edit of %s: %r found %d times (expected %d), already edited %d'
                             % (rel, old, n_old, count, n_done))
        for i, l in enumerate(lines):
            ind, body, nl = m.split(l)
            if body == old:
                lines[i] = ind + new + marked + nl
                n += 1
    if n:
        io.open(path, 'w', encoding='latin-1', newline='').write(''.join(lines))
    return n


# ------------------------------------------------------------------------------------------------ art-define overrides
# Decision 40 (2026-11-17, the F8 drawing crash): a plot-art ArtRef WITHOUT a KFM on an improvement whose art define HAS
# one kills the exe. Five live improvements draw new static models, so their ART DEFINES change with them (NIF = the
# new model, KFM empty, fScale from the list; Button and the rest as the core file has them). The list is written by the
# plot-art generator's owner: content/r10/engine/gfx/artdefine_overrides.tsv (columns: art define Type, improvement
# Types that use it, NIF, KFM "-", fScale).
# MECHANISM = a Horizons MODULE art-define file with the same Types, written by gather / test_stage from the list and the
# core entries. The loader REPLACES a known Type: CvXMLLoadUtilitySet.cpp 1632-1643 (Type found: copyNonDefaults, then
# the new object takes the old one's place), and for art defines copyNonDefaults is EMPTY ("for Art files we stick to
# FULL XML definitions": CvInfos.cpp 19940-19943 CvArtInfoImprovement, 19441-19444 CvArtInfoAsset), so the module entry
# is the whole definition - an empty <KFM/> stays empty. Module files load after the core file (1802-1817). The core
# art file is not touched; the module file goes with batch GX (its name carries GX's code).
OVERRIDES_TSV = os.path.join(R10, 'engine', 'gfx', 'artdefine_overrides.tsv')
OVERRIDES_FALLBACK = os.path.join(HERE, 'artdefine_overrides_r10.fallback.tsv')
OVERRIDE_FILE = 'Horizons_GX_ArtOverrides_CIV4ArtDefines_Improvement.xml'
CORE_ARTDEF_REL = 'Assets/XML/Art/CIV4ArtDefines_Improvement.xml'
BS = chr(92)


def read_overrides():
    """(rows, path, fallback?) - rows: [{'type', 'users', 'nif', 'kfm', 'fscale'}] from the generator's list, else from
    the hand-written fallback in tools (decision 40's five types) with fallback = True; ([], None, False) if neither."""
    for p, fb in ((OVERRIDES_TSV, False), (OVERRIDES_FALLBACK, True)):
        if not os.path.isfile(p):
            continue
        rows = []
        for line in io.open(p, encoding='latin-1'):
            if line.startswith('#') or not line.strip():
                continue
            c = [x.strip() for x in line.rstrip('\r\n').split('\t')]
            if c[0].lower().startswith('art_define') or c[0].lower() == 'type':
                continue
            c += [''] * (5 - len(c))
            rows.append({'type': c[0], 'users': [u for u in re.split(r'[ ,;]+', c[1]) if u and u != '-'],
                         'nif': c[2], 'kfm': '' if c[3] in ('', '-') else c[3], 'fscale': c[4] or '1.0'})
        return rows, p, fb
    return [], None, False


def _blank_comments(t):
    return re.sub(r'<!--.*?-->', lambda m: ' ' * len(m.group(0)), t, flags=re.S)


def override_xml(core_path, rows):
    """The module file: one full ImprovementArtInfo per row, built from the core entry tag by tag (in its order, which
    is the schema's), with fScale / NIF / KFM replaced. -> bytes. ValueError when a Type is not in the core file exactly
    once or a row asks for a KFM (decision 40: static models only)."""
    raw = io.open(core_path, encoding='utf-8', newline='').read()
    bl = _blank_comments(raw)
    out = []
    for r in rows:
        ms = list(re.finditer(r'<ImprovementArtInfo>\s*<Type>%s</Type>.*?</ImprovementArtInfo>' % re.escape(r['type']), bl, re.S))
        if len(ms) != 1:
            raise ValueError('%s: found %d times in %s, 1 required' % (r['type'], len(ms), core_path))
        if r['kfm']:
            raise ValueError('%s: the override asks for a KFM (%s) - decision 40 overrides with static models only' % (r['type'], r['kfm']))
        block = raw[ms[0].start():ms[0].end()]
        kids = re.findall(r'<([A-Za-z]+)(?:/>|>([^<]*)</\1>)', block[len('<ImprovementArtInfo>'):-len('</ImprovementArtInfo>')])
        if 'KFM' not in [k for k, v in kids]:
            raise ValueError('%s: the core entry has no KFM element' % r['type'])
        lines = ['\t\t<ImprovementArtInfo>']
        for tag, val in kids:
            if tag == 'fScale':
                val = r['fscale']
            elif tag == 'NIF':
                val = r['nif']
            elif tag == 'KFM':
                val = ''
            lines.append('\t\t\t<%s>%s</%s>' % (tag, val, tag) if val else '\t\t\t<%s/>' % tag)
        lines.append('\t\t</ImprovementArtInfo>')
        out += lines
    schema = BS.join(['..', '..', 'Xml', 'Schema', 'Caveman2Cosmos.xsd'])
    head = ('<?xml version="1.0" encoding="iso-8859-1"?>\n'
            '<!-- Horizons round 10 "Strata", batch GX: art-define OVERRIDES of decision 40 (the improvements draw new static\n'
            '     models: NIF = the model, no KFM). GENERATED by HorizonsDev/tools/strata_unit.py from\n'
            '     content/r10/engine/gfx/artdefine_overrides.tsv and the core entries - do not edit. A module entry REPLACES\n'
            '     the core art define of the same Type (CvInfos.cpp CvArtInfoImprovement::copyNonDefaults is empty). -->\n'
            '<Civ4ArtDefines xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:noNamespaceSchemaLocation="%s">\n'
            '\t<ImprovementArtInfos>\n' % schema)
    return (head + '\n'.join(out) + '\n\t</ImprovementArtInfos>\n</Civ4ArtDefines>\n').encode('latin-1')


def override_core_path(mod):
    """The core improvement art file whose entries the overrides restate: the game's, else the one beside HorizonsDev
    (a sandbox does not copy it)."""
    for root in (mod, os.path.dirname(S)):
        p = os.path.join(root, *CORE_ARTDEF_REL.split('/'))
        if os.path.isfile(p):
            return p
    return None


def _parse_entries(paths, entry):
    """{Type: {child: text}} over files in load order (later files win, whole entry)."""
    import xml.etree.ElementTree as ET
    res = {}
    for p in paths:
        try:
            root = ET.parse(p).getroot()
        except Exception:
            continue
        for el in root.iter():
            if not isinstance(el.tag, str) or el.tag.split('}')[-1] != entry:
                continue
            d = dict((c.tag.split('}')[-1], (c.text or '').strip()) for c in el if isinstance(c.tag, str))
            if d.get('Type'):
                if entry == 'ImprovementInfo' and d['Type'] in res and not d.get('ArtDefineTag'):
                    continue            # a merge entry without ArtDefineTag keeps the old one
                res[d['Type']] = d
    return res


def _module_files(root, suffix):
    out = []
    for r, dirs, files in os.walk(root):
        dirs.sort()
        out += [os.path.join(r, f) for f in sorted(files) if f.endswith(suffix)]
    return out


def kfm_rule(lsys_path, assets=None, staging=None, override_bytes=None):
    """Decision 40: for every ArtRef the round-10 productions of a plot-art file write, a KFM line is there exactly
    when the improvement's EFFECTIVE art define (core + modules + staged round-10 files + the overrides) has a KFM.
    -> (number of ArtRefs checked, [problems])."""
    import glob, tempfile
    assets = assets or os.path.join(os.path.dirname(S), 'Assets')
    staging = staging or os.path.join(S, 'staging')
    imp = [os.path.join(assets, 'XML', 'Terrain', 'CIV4ImprovementInfos.xml')] + _module_files(os.path.join(assets, 'Modules'), 'CIV4ImprovementInfos.xml')
    art = [os.path.join(assets, 'XML', 'Art', 'CIV4ArtDefines_Improvement.xml')] + _module_files(os.path.join(assets, 'Modules'), 'CIV4ArtDefines_Improvement.xml')
    # the override file of an INSTALLED round 10 is read last below, from override_bytes; a copy in the game's module
    # folder is skipped here so a stale one cannot hide a mismatch
    art = [p for p in art if os.path.basename(p) != OVERRIDE_FILE]
    for d in sorted(glob.glob(os.path.join(staging, 'G*'))):
        imp += _module_files(os.path.join(d, 'Modules'), 'CIV4ImprovementInfos.xml')
        art += _module_files(os.path.join(d, 'Modules'), 'CIV4ArtDefines_Improvement.xml')
    tmp = None
    if override_bytes:
        tmp = tempfile.mkdtemp(prefix='hz_ovr_')
        art.append(os.path.join(tmp, OVERRIDE_FILE))
        open(art[-1], 'wb').write(override_bytes)
    try:
        imps = _parse_entries(imp, 'ImprovementInfo')
        arts = _parse_entries(art, 'ImprovementArtInfo')
    finally:
        if tmp:
            shutil.rmtree(tmp, ignore_errors=True)
    raw = open(lsys_path, 'rb').read().decode('latin-1')
    i = raw.find('Horizons round 10 "Strata"')
    if i < 0:
        return 0, ['%s holds no round-10 productions' % lsys_path]
    probs, n = [], 0
    for m in re.finditer(r'<ArtRef Name="goal:(IMPROVEMENT_[A-Z0-9_]+)">(.*?)</ArtRef>', raw[i:], re.S):
        t, body = m.group(1), m.group(2)
        it = re.search(r'<Attribute Class="Improvement">([A-Z0-9_]+)</Attribute>', body)
        t = it.group(1) if it else t
        ref_kfm = bool(re.search(r'Class="Scalar">KFM:[^<]+<', body))
        nif = re.search(r'Class="Scalar">NIF:([^<]+)<', body)
        n += 1
        tag = (imps.get(t) or {}).get('ArtDefineTag')
        if not tag or tag not in arts:
            probs.append('%s: no art define found (ArtDefineTag %s)' % (t, tag))
            continue
        def_kfm = bool(arts[tag].get('KFM'))
        if ref_kfm != def_kfm:
            probs.append('%s: its ArtRef (%s) %s, its art define %s %s (decision 40: the exe crashes on an ArtRef '
                         'without KFM when the define has one)' % (t, nif.group(1) if nif else '?',
                                                                    'has a KFM' if ref_kfm else 'has NO KFM',
                                                                    tag, 'has one' if def_kfm else 'has none'))
    return n, probs
