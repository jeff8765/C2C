# -*- coding: utf-8 -*-
"""Round 7 "Tapestry": the two CORE units of the pack. Shared by integrate.py and test_stage.py (tools engineer).

    python tools/core_units.py check [--root <mod root>] [--weave <dir>] [--r8 | --r11 | --r12]   state of both units; exit 1
                                                    on a half state (--r8: preflight of the round-8 unit, content/r8/
                                                    weave/out; --r11: the round-11 unit, content/r11/weave/out)
    python tools/core_units.py archive-r7 [--root <mod root>] [--weave <dir>] [--force]
                                                    round 8: freeze the INSTALLED round-7 unit into tools/tech_units/r7
                                                    (default source final/weave; proved against the game and the
                                                    round-7 fingerprint) - what `remove <round-8 batches>` puts back

1. The TECH unit (batch TX) = two things that only work together (ENGINE_FACTS_R7_TECH (a)):
     * the module tech file  Assets/Modules/Horizons/Horizons_TX_CIV4TechInfos.xml  (all new technologies), and
     * the patch of the CORE file  Assets/XML/Technologies/CIV4TechInfos.xml  (grid shifts and new prerequisites of
       existing technologies), written by the weave's own script  apply_core_patch_techs.py check | apply | revert
       [--root R]  from the backup CIV4TechInfos.xml.pre-horizons.bak.
   Both come from one folder, the weave output (default content/r7/weave/out; --weave <dir> or HZ_WEAVE_OUT=<dir> for
   a probe). The four states:

       core file   module file   game
       patched     present       intended
       original    absent        the game without the technologies
       original    present       loads; the new technologies sit in the tree and nothing requires them  (HALF, benign)
       patched     absent        core technologies name unknown types -> CRASH at start, no message      (never leave)

   Safe order, used by every tool path:  install = module file first, then the patch;  removal = revert the patch
   first, then delete the module file.  An interruption can therefore only leave the benign half state, which
   tech_state() names and the next install repairs.
   Before the game is touched, tech_preflight() plays the whole cycle on a scratch copy of the ORIGINAL core file
   (check, apply, apply again, revert): the script must work, be idempotent, revert byte for byte, and after apply
   every prerequisite name in the core file and in the module file must be a technology one of the two defines.

2. The FONT unit (batch TR) = the two game font textures  Assets/res/Fonts/GameFont.tga  and  GameFont_75.tga  with
   the new resource glyphs painted into empty cells (ENGINE_FACTS_R7_BONUS 3.2: bonus glyph i = character 8900 + i).
   The mod ships these two files only loose - its five FPK archives hold nothing but art/ (checked 2026-11-14 by
   reading every archive index), so the loose files are all there is to patch.  The patched textures are made by
   content/r7/bonus_probe/font_patch.py from the ORIGINAL files (the *.pre-horizons.bak when the pack is installed),
   never from an already patched file, so the result does not depend on what is installed.
   Which glyph goes where comes from the batch's own art defines (*_CIV4ArtDefines_Bonus.xml: <FontButtonIndex>):
   every index that is an EMPTY cell in both original textures gets the glyph of the first resource that names it and
   has a picture: a painted glyph art/prod/glyph/hz_glyph_<name>.png (the `glyph` row of art_TR.tsv: square RGBA,
   transparent background; hz_bonus_<name>.png is taken too) if there is one, else the resource's icon
   art/prod/icon/hz_bonus_<name>.png with the frame cut off, scaled down.  An index that already holds a glyph is
   shared and left alone.

Nothing here decides WHEN to install; integrate.py and test_stage.py call these functions with their own mod root.
Every function takes the mod root as an argument and never guesses it, so the proofs run on copies (HZ_MOD_ROOT).
"""
import hashlib, importlib.util, os, re, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
S = os.path.dirname(HERE)
MOD = os.path.dirname(S)
BAK = '.pre-horizons.bak'
TMP = '.hz-tmp'

TECH_CORE = ('Assets', 'XML', 'Technologies', 'CIV4TechInfos.xml')
TECH_SCRIPT = 'apply_core_patch_techs.py'
TECH_BATCH = 'TX'
MODULE_DIR = ('Assets', 'Modules', 'Horizons')
FONT_DIR = ('Assets', 'res', 'Fonts')
FONT_FILES = ('GameFont.tga', 'GameFont_75.tga')
FONT_BATCH = 'TR'
FONT_PATCH = os.path.join(S, 'content', 'r7', 'bonus_probe', 'font_patch.py')
PROD = os.environ.get('HZ_ART_PROD') or os.path.join(S, 'art', 'prod')


# ---- round 8 "Crescendo" (2026-11-15): two generations of the tech unit, both with the SAME file names
#   round 7: tools/tech_units/r7 = the ARCHIVED unit, exactly what the round-7 install put into the game (made once by
#            `core_units.py archive-r7` from final/weave and checked against the live game and the round-7 fingerprint;
#            content/r7/weave/out until the archive exists)
#   round 8: content/r8/weave/out = the extended weave (round 7's 141 technologies unchanged + round 8's)
# An install with any round-8 batch swaps the round-7 unit for the round-8 one; `integrate.py remove <round-8 batches>`
# puts the archived round-7 unit back (swap_unit below), byte for byte.
R7_WEAVE_OUT = os.path.join(S, 'content', 'r7', 'weave', 'out')
R8_WEAVE_OUT = os.path.join(S, 'content', 'r8', 'weave', 'out')
UNIT_ARCHIVE = os.path.join(HERE, 'tech_units')
R7_UNIT = os.path.join(UNIT_ARCHIVE, 'r7')
# ---- round 11 "Grandeur" (2026-11-28, tools-B): the THIRD generation, same file names again
#   round 8:  tools/tech_units/r8 = the ARCHIVED round-8 unit as the game holds it (tools/archive_r8_unit_r11.py, run
#             2026-11-28 04:22: the weave output + unit.json in round 7's form + the installed tech files + the fonts)
#   round 11: content/r11/weave/out = round 8's 316 technologies unchanged (only x_new may move) + round 11's
# An install with any round-11 batch swaps the round-8 unit for the round-11 one; `integrate.py remove <round-11
# batches>` that leaves no round-11 batch puts the archived round-8 unit back (swap_unit), byte for byte.
R11_WEAVE_OUT = os.path.join(S, 'content', 'r11', 'weave', 'out')
R8_UNIT = os.path.join(UNIT_ARCHIVE, 'r8')
# ---- round 12 "Worldwright" (2026-12-01, r12-tools): the FOURTH generation, same file names again
#   round 11: tools/tech_units/r11 = the ARCHIVED round-11 unit as the game holds it (tools/archive_r11_unit_r12.py)
#   round 12: content/r12/weave/out = round 11's technologies unchanged (only x_new may move) + round 12's (Act I)
# An install with any round-12 Act I batch swaps the round-11 unit for the round-12 one; `integrate.py remove <the
# round-12 Act I batches>` that leaves no Act I batch puts the archived round-11 unit back (swap_unit), byte for byte.
# Acts II and III name no technology: they leave the unit as it is.
R12_WEAVE_OUT = os.path.join(S, 'content', 'r12', 'weave', 'out')
R11_UNIT = os.path.join(UNIT_ARCHIVE, 'r11')
# ---- round 14 "Cavalcade" (2026-12-06, r14-tools): the FIFTH generation, same file names again
#   round 12: tools/tech_units/r12 = the ARCHIVED round-12 unit as the game holds it (content/r14/tools/archive_r12_unit_r14.py)
#   round 14: content/r14/weave/out = round 12's 540 technologies unchanged (only x_new may move; 35 AND lists gain a
#             round-14 Type) + round 14's 112
# An install with any round-14 batch swaps the round-12 unit for the round-14 one; `integrate.py remove` of the round-14
# unit puts the archived round-12 unit back (swap_unit), byte for byte.
R14_WEAVE_OUT = os.path.join(S, 'content', 'r14', 'weave', 'out')
R12_UNIT = os.path.join(UNIT_ARCHIVE, 'r12')
# ---- round 15 "The Long Voyages" (r14-tools, Stage B): the SIXTH generation, same file names again
#   round 14: tools/tech_units/r14 = the ARCHIVED round-14 unit as the game holds it (tools/archive_r14_unit_r15.py)
#   round 15: content/r15/weave/out = round 14's 652 technologies unchanged (only 5 AND lists gain a round-15 Type)
#             + round 15's 9; an install with the round-15 unit swaps the round-14 unit out, remove puts it back
R15_WEAVE_OUT = os.path.join(S, 'content', 'r15', 'weave', 'out')
R14_UNIT = os.path.join(UNIT_ARCHIVE, 'r14')
UNIT_JSON = 'unit.json'
PLACEHOLDER_DIR = ('Assets', 'XML', 'GameText', 'Modules', 'Horizons')


def weave_out(wdir=None, rnd=7):
    """The folder of a round's tech unit (see above). HZ_WEAVE_OUT=<dir> overrides either round (probes),
    HZ_WEAVE_OUT_R8=<dir> only round 8's, HZ_WEAVE_OUT_R11=<dir> only round 11's (rnd 11: content/r11/weave/out)."""
    if wdir:
        return wdir
    if os.environ.get('HZ_WEAVE_OUT'):
        return os.environ['HZ_WEAVE_OUT']
    if rnd == 15:
        return os.environ.get('HZ_WEAVE_OUT_R15') or R15_WEAVE_OUT
    if rnd == 14:
        return os.environ.get('HZ_WEAVE_OUT_R14') or R14_WEAVE_OUT
    if rnd == 12:
        return os.environ.get('HZ_WEAVE_OUT_R12') or R12_WEAVE_OUT
    if rnd == 11:
        return os.environ.get('HZ_WEAVE_OUT_R11') or R11_WEAVE_OUT
    if rnd == 8:
        return os.environ.get('HZ_WEAVE_OUT_R8') or R8_WEAVE_OUT
    return R7_UNIT if os.path.isfile(os.path.join(R7_UNIT, UNIT_JSON)) else R7_WEAVE_OUT


def sha(p):
    if not os.path.isfile(p):
        return None
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def write_exact(path, data):
    """Complete or not at all: write beside the target, re-read, then replace in one step."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + TMP
    with open(tmp, 'wb') as f:
        f.write(data)
    if open(tmp, 'rb').read() != data:
        os.remove(tmp)
        raise IOError('could not write %s completely' % path)
    os.replace(tmp, path)


def copy_exact(src, dst):
    write_exact(dst, open(src, 'rb').read())
    try:
        shutil.copystat(src, dst)
    except OSError:
        pass


# ====================================================================================== the TECH unit
# round 16 (r16-census, Stage B): module TechInfo files that only restate LIVE technologies by sparse merge entries
# (Type + iCost; DY's capstone cost, content/r16/R16_TOOLS.md section C) are no part of a tech unit: gather, install
# and remove carry them as ordinary batch files - removing DY must never take the core tech patch off.
# Lower case; the same tuple as tools/hz_r16.OVERRIDE_TECH_FILES.
NOT_UNIT_TECH_FILES = ('zdepend_horizons_dy_civ4techinfos.xml',)


def is_tech_file(name):
    """The loader's name rule (CvXMLLoadUtilitySetMod.cpp 289-321): the lower-case name, or the part after its last
    '_civ4', equals civ4techinfos.xml."""
    low = name.lower()
    if low == 'civ4techinfos.xml':
        return True
    if low in NOT_UNIT_TECH_FILES:      # round 16: a sparse merge file, not a tech unit (see above)
        return False
    i = low.rfind('_civ4')
    return i >= 0 and low[i + 1:] == 'civ4techinfos.xml'


def parse_techs(source):
    """(types in file order, {type: [prerequisite names]}) of a tech file (path or bytes). The element path is checked
    literally - a wrong root loads nothing in the game, silently. Raises ValueError with the reason."""
    from lxml import etree
    try:
        parser = etree.XMLParser(remove_comments=True)
        root = etree.fromstring(source, parser) if isinstance(source, bytes) else etree.parse(source, parser).getroot()
    except Exception as e:
        raise ValueError('not well-formed XML: %s' % e)
    ln = lambda el: el.tag.rsplit('}', 1)[-1] if isinstance(el.tag, str) else None
    if ln(root) != 'Civ4TechInfos':
        raise ValueError('root element is <%s>, the loader reads /Civ4TechInfos/TechInfos/TechInfo' % ln(root))
    types, pre = [], {}
    for lst in root:
        if ln(lst) != 'TechInfos':
            continue
        for ti in lst:
            if ln(ti) != 'TechInfo':
                continue
            t = None
            names = []
            for c in ti:
                n = ln(c)
                if n == 'Type':
                    t = (c.text or '').strip()
                elif n in ('OrPreReqs', 'AndPreReqs'):
                    names += [(g.text or '').strip() for g in c if ln(g) == 'PrereqTech']
            if not t:
                raise ValueError('a <TechInfo> without <Type> (the game would append a nameless technology)')
            if t in pre:
                raise ValueError('%s is defined twice in one file' % t)
            types.append(t)
            pre[t] = names
    if not types:
        raise ValueError('no /Civ4TechInfos/TechInfos/TechInfo entry')
    return types, pre


def tech_sources(wdir=None):
    """The weave output: {'dir', 'module' (path or None), 'name', 'script' (path or None), 'problems' [..]}."""
    d = weave_out(wdir)
    out = {'dir': d, 'module': None, 'name': None, 'script': None, 'placeholder': None, 'problems': []}
    if not os.path.isdir(d):
        out['problems'].append('the weave output folder %s does not exist (python content\\r%s\\weave\\techweave.py emit)'
                               % (d, '8' if os.path.normcase(d) == os.path.normcase(R8_WEAVE_OUT) else
                                  '11' if os.path.normcase(d) == os.path.normcase(R11_WEAVE_OUT) else '7'))
        return out
    mods = sorted(f for f in os.listdir(d) if is_tech_file(f) and f.lower() != 'civ4techinfos.xml')
    if len(mods) == 1 and re.match(r'^Horizons_[A-Z]{2}_CIV4TechInfos\.xml$', mods[0]):
        out['module'], out['name'] = os.path.join(d, mods[0]), mods[0]
    elif mods:
        out['problems'].append('%s must hold exactly one Horizons_<XX>_CIV4TechInfos.xml (found: %s)' % (d, ', '.join(mods)))
    else:
        out['problems'].append('no Horizons_<XX>_CIV4TechInfos.xml in %s' % d)
    s = os.path.join(d, TECH_SCRIPT)
    if os.path.isfile(s):
        out['script'] = s
    else:
        out['problems'].append('%s is missing in %s' % (TECH_SCRIPT, d))
    ph = sorted(f for f in os.listdir(d) if re.match(r'^Horizons_[A-Z]{2}_placeholder_CIV4GameText\.xml$', f))
    out['placeholder'] = os.path.join(d, ph[0]) if len(ph) == 1 else None
    return out


# ---- the weave's placeholder texts (Horizons_TX_placeholder_CIV4GameText.xml in the weave output): names of the new
#      technologies for the time before the thread batches carry the real texts. Only the keys that nothing else
#      defines may go into the game (a key defined twice is an error of the pack), and once every key is defined
#      elsewhere the file is not installed at all.
_TEXT = re.compile(rb'[ \t]*<TEXT>.*?</TEXT>[ \t]*\r?\n?', re.S)
_TAG = re.compile(rb'<Tag>\s*([^<\s]+)\s*</Tag>')


def text_keys(paths):
    """Every <Tag> of the given GameText files (comments ignored)."""
    keys = set()
    for p in paths:
        raw = re.sub(rb'<!--.*?-->', b'', open(p, 'rb').read(), flags=re.S)
        keys |= set(m.decode('ascii', 'replace') for m in _TAG.findall(raw))
    return keys


def filter_text_file(path, defined):
    """(bytes of the text file without the <TEXT> entries whose Tag is in `defined` - None when no entry is left,
    [keys kept], number of entries left out). Everything else in the file stays byte for byte."""
    raw = open(path, 'rb').read()
    out, pos, kept, dropped = [], 0, [], 0
    for m in _TEXT.finditer(raw):
        t = _TAG.search(m.group(0))
        k = t.group(1).decode('ascii', 'replace') if t else None
        out.append(raw[pos:m.start()])
        pos = m.end()
        if k is not None and k in defined:
            dropped += 1
            continue
        out.append(m.group(0))
        kept.append(k)
    out.append(raw[pos:])
    return (b''.join(out) if kept else None), kept, dropped


def module_tech_files(root):
    """Every module tech file below <root>/Assets/Modules (the Horizons one is the only one that can exist today)."""
    out = []
    base = os.path.join(root, 'Assets', 'Modules')
    for b, dirs, files in os.walk(base):
        out += [os.path.join(b, f) for f in files if is_tech_file(f)]
    return sorted(out)


def unknown_techs(module_dir, defined=None):
    """{TECH_HZ_* name: the first file that names it} for the new technologies that the XML files of a module folder
    name and no tech file of that folder defines (`defined`: more Types that count as known). Such a name is a
    building without a technology, a civic that is free from turn 0, or an "XML Error" box at start."""
    known = set(defined or ())
    files = sorted(f for f in os.listdir(module_dir) if f.lower().endswith('.xml')) if os.path.isdir(module_dir) else []
    for f in files:
        if is_tech_file(f):
            try:
                known |= set(parse_techs(os.path.join(module_dir, f))[0])
            except ValueError:
                pass
    out = {}
    for f in files:
        text = re.sub(r'<!--.*?-->', '', open(os.path.join(module_dir, f), encoding='utf-8', errors='replace').read(), flags=re.S)
        for name in sorted(set(re.findall(r'>\s*(TECH_HZ_[A-Z0-9_]+)\s*<', text)) - known):
            out.setdefault(name, f)
    return out


def unresolved(core_pre, module_pres):
    """[(where, technology, prerequisite name)] for every prerequisite that no technology of the set defines.
    core_pre: {type: [names]}; module_pres: [(label, {type: [names]})]."""
    known = set(core_pre)
    for label, pre in module_pres:
        known |= set(pre)
    bad = []
    for label, pre in [('core file', core_pre)] + list(module_pres):
        for t, names in pre.items():
            for n in names:
                if n not in known:          # also '' and NONE: both resolve to -1 (ENGINE_FACTS_R7_TECH section 1)
                    bad.append((label, t, n or '(empty)'))
    return bad


def tech_state(root):
    """What is in <root> right now. Keys: kind = 'absent' | 'installed' | 'half' | 'CRASH' | 'error'; lines = the
    explanation; core, bak (paths); modified (live differs from its backup); modules (installed module tech files);
    foreign (prerequisite names of the core file that the core file does not define); dangling; strays."""
    core = os.path.join(root, *TECH_CORE)
    st = {'core': core, 'bak': core + BAK, 'kind': 'error', 'lines': [], 'modules': [], 'dangling': [], 'foreign': [],
          'strays': [], 'modified': False}
    if not os.path.isfile(core):
        st['lines'].append('core tech file not found: %s' % core)
        return st
    tdir = os.path.dirname(core)
    st['strays'] = sorted(f for f in os.listdir(tdir) if is_tech_file(f) and f.lower() != 'civ4techinfos.xml')
    try:
        ctypes, cpre = parse_techs(core)
    except ValueError as e:
        st['lines'].append('core tech file cannot be read: %s' % e)
        return st
    mods = []
    for p in module_tech_files(root):
        try:
            mt, mp = parse_techs(p)
        except ValueError as e:
            st['lines'].append('module tech file %s cannot be read: %s' % (os.path.relpath(p, root), e))
            return st
        mods.append((os.path.relpath(p, root), mp))
    st['modules'] = [m[0] for m in mods]
    st['n_core'] = len(ctypes)
    st['n_module'] = sum(len(m[1]) for m in mods)
    dup = sorted(set(cpre) & set().union(*[set(m[1]) for m in mods])) if mods else []
    st['dangling'] = unresolved(cpre, mods)
    st['foreign'] = sorted(set(n for names in cpre.values() for n in names if n not in cpre))
    has_bak = os.path.isfile(st['bak'])
    st['modified'] = has_bak and sha(core) != sha(st['bak'])
    patched = bool(st['foreign']) or st['modified']
    if st['dangling']:
        st['kind'] = 'CRASH'
        ex = ', '.join(sorted(set(d[2] for d in st['dangling']))[:5])
        st['lines'].append('CRASH STATE: %d prerequisite names resolve to no technology (%s%s) - the game crashes at '
                           'start without a message. %s' % (
                               len(st['dangling']), ex, ' ...' if len(set(d[2] for d in st['dangling'])) > 5 else '',
                               'The core tech file is patched but the module tech file is missing: run install, or '
                               'restore the core file from %s.' % os.path.basename(st['bak']) if not mods else
                               'Core patch and module tech file do not belong together: run install again.'))
    elif mods and patched:
        st['kind'] = 'installed'
        st['lines'].append('installed: %d core technologies + %d in %s; every prerequisite resolves; core file patched '
                           '(backup %s)' % (len(ctypes), st['n_module'], ', '.join(os.path.basename(m) for m in st['modules']),
                                            'present' if has_bak else 'MISSING - uninstall could not restore the original'))
    elif mods:
        st['kind'] = 'half'
        st['lines'].append('HALF STATE (the game loads): the module tech file %s is installed but the core tech file is '
                           'not patched - the new technologies sit in the tree on old cells and nothing requires them. '
                           'Run install to complete it, or remove the batch.' % ', '.join(st['modules']))
    elif patched:
        st['kind'] = 'half'
        st['lines'].append('HALF STATE (the game loads): the core tech file differs from its backup %s but no module tech '
                           'file is installed and no unknown name is used (grid changes only). Run install, or restore '
                           'the backup.' % os.path.basename(st['bak']))
    else:
        st['kind'] = 'absent'
        st['lines'].append('not installed: %d core technologies, no module tech file, core file %s' % (
            len(ctypes), 'equals its backup (a leftover backup: harmless)' if has_bak else 'unpatched (no backup)'))
    if dup:
        st['kind'] = 'CRASH' if st['kind'] == 'CRASH' else 'error'
        st['lines'].append('PROBLEM: %d technologies are defined by the core file AND a module file (the module entry '
                           'would be merged into the core one): %s' % (len(dup), ', '.join(dup[:6])))
    if st['strays']:
        st['lines'].append('PROBLEM: %s in XML\\Technologies would be loaded as a second CORE tech file (any name ending '
                           'in _CIV4TechInfos.xml is): move it away' % ', '.join(st['strays']))
        if st['kind'] in ('absent', 'installed'):
            st['kind'] = 'error'
    return st


def run_script(script, mode, root, timeout=900):
    """(exit code, output) of a core-patch script; a script that cannot be started counts as exit 99."""
    try:
        r = subprocess.run([sys.executable, script, mode, '--root', root], capture_output=True, text=True,
                           encoding='utf-8', errors='replace', timeout=timeout)
    except Exception as e:
        return 99, '%s %s could not be run: %s' % (os.path.basename(script), mode, e)
    return r.returncode, (r.stdout or '') + (r.stderr or '')


def tail(out, n=12):
    lines = [l for l in out.rstrip().splitlines() if l.strip()]
    return ['      | ' + l[:200] for l in lines[-n:]]


def tech_preflight(root, src=None):
    """Plays the unit on a scratch copy before anything in <root> is touched.
    -> {'ok', 'lines', 'expected' (bytes of the patched core file), 'pristine' (bytes of the original)}.
    The scratch root holds the ORIGINAL core file (the backup if <root> has one, else the live file) and the module
    tech file, nothing else."""
    src = src or tech_sources()
    res = {'ok': False, 'lines': [], 'expected': None, 'pristine': None}
    if src['problems']:
        res['lines'] += src['problems']
        return res
    core = os.path.join(root, *TECH_CORE)
    orig = core + BAK if os.path.isfile(core + BAK) else core
    if not os.path.isfile(orig):
        res['lines'].append('core tech file not found: %s' % core)
        return res
    pristine = open(orig, 'rb').read()
    res['pristine'] = pristine
    try:
        ptypes, ppre = parse_techs(pristine)
        mtypes, mpre = parse_techs(src['module'])
    except ValueError as e:
        res['lines'].append('tech file cannot be read: %s' % e)
        return res
    if set(n for names in ppre.values() for n in names) - set(ppre):
        res['lines'].append('the ORIGINAL core tech file (%s) already names technologies it does not define - it is not '
                            'the unpatched file; refusing to build on it' % os.path.basename(orig))
        return res
    both = sorted(set(ptypes) & set(mtypes))
    if both:
        res['lines'].append('%d technologies of %s already exist in the core file (a module entry with a live Type is a '
                            'MERGE, not a new technology): %s' % (len(both), src['name'], ', '.join(both[:6])))
        return res
    tmp = tempfile.mkdtemp(prefix='hz_tech_')
    try:
        t_core = os.path.join(tmp, *TECH_CORE)
        t_mod = os.path.join(tmp, *MODULE_DIR, src['name'])
        os.makedirs(os.path.dirname(t_core))
        os.makedirs(os.path.dirname(t_mod))
        shutil.copy2(orig, t_core)
        shutil.copy2(src['module'], t_mod)
        steps = []
        for mode in ('check', 'apply'):
            rc, out = run_script(src['script'], mode, tmp)
            steps.append((mode, rc))
            if rc != 0:
                res['lines'].append('%s %s on a scratch copy of the original core file FAILED (exit %d):' % (TECH_SCRIPT, mode, rc))
                res['lines'] += tail(out)
                return res
        expected = open(t_core, 'rb').read()
        res['expected'] = expected
        if not os.path.isfile(t_core + BAK) or open(t_core + BAK, 'rb').read() != pristine:
            res['lines'].append('%s apply did not keep the original as %s (uninstall could not restore it)'
                                % (TECH_SCRIPT, os.path.basename(t_core + BAK)))
            return res
        try:
            etypes, epre = parse_techs(expected)
        except ValueError as e:
            res['lines'].append('the patched core file cannot be read: %s' % e)
            return res
        if etypes != ptypes:
            res['lines'].append('the patch changes the LIST of core technologies (%d -> %d, or their order): saves key '
                                'technologies by Type and index order must stay' % (len(ptypes), len(etypes)))
            return res
        bad = unresolved(epre, [(src['name'], mpre)])
        if bad:
            res['lines'].append('%d prerequisite names would resolve to no technology (crash at start):' % len(bad))
            res['lines'] += ['      %s: %s needs %s' % b for b in bad[:12]]
            return res
        rc, out = run_script(src['script'], 'apply', tmp)
        if rc != 0 or open(t_core, 'rb').read() != expected:
            res['lines'].append('%s apply is not idempotent (second run: exit %d, file %s)' % (
                TECH_SCRIPT, rc, 'changed' if open(t_core, 'rb').read() != expected else 'same'))
            res['lines'] += tail(out)
            return res
        rc, out = run_script(src['script'], 'revert', tmp)
        back = open(t_core, 'rb').read()
        if rc != 0 or back != pristine:
            res['lines'].append('%s revert does not give the original file back byte for byte (exit %d)' % (TECH_SCRIPT, rc))
            res['lines'] += tail(out)
            return res
        res['ok'] = True
        nref = len(set(n for names in epre.values() for n in names) - set(epre))
        res['lines'].append('tech unit preflight ok (scratch copy): check, apply, apply again, revert; %d new technologies '
                            'in %s; the patch makes core technologies require %d of them; %s; every prerequisite resolves; '
                            'revert = original bytes' % (len(mtypes), src['name'], nref,
                                                         'core file %d -> %d bytes' % (len(pristine), len(expected))))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    return res


def tech_apply(root, src, pre=None):
    """The patch half of the unit. Refuses unless the module tech file is already in <root> and equals the weave's
    (module file first). -> (ok, lines)."""
    lines = []
    dst = os.path.join(root, *MODULE_DIR, src['name'])
    if not os.path.isfile(dst) or sha(dst) != sha(src['module']):
        return False, ['tech patch NOT applied: the module tech file %s is %s - module file first, then the patch'
                       % (os.path.relpath(dst, root), 'missing' if not os.path.isfile(dst) else 'not the weave\'s current file')]
    core = os.path.join(root, *TECH_CORE)
    rc, out = run_script(src['script'], 'apply', root)
    if rc != 0:
        lines.append('%s apply FAILED (exit %d):' % (TECH_SCRIPT, rc))
        lines += tail(out)
        return False, lines
    if pre and pre.get('expected') is not None and open(core, 'rb').read() != pre['expected']:
        lines.append('%s apply ran, but the core tech file is not the file the preflight produced - check it' % TECH_SCRIPT)
        return False, lines
    if not os.path.isfile(core + BAK):
        lines.append('%s apply ran, but there is no backup %s' % (TECH_SCRIPT, os.path.basename(core + BAK)))
        return False, lines
    st = tech_state(root)
    if st['kind'] != 'installed':
        return False, lines + st['lines']
    lines.append('core tech file patched (%d bytes, sha256 %s; backup %s kept)' % (os.path.getsize(core), sha(core)[:12],
                                                                                 os.path.basename(core + BAK)))
    return True, lines


def tech_revert(root, script=None):
    """Patch half off: afterwards the core file is its backup byte for byte and the backup is gone. The weave's own
    revert runs when the script is there, but the ORIGINAL BYTES ARE HELD HERE FIRST: whatever the script does or
    leaves, the result is the backup's content. -> (ok, lines)."""
    core = os.path.join(root, *TECH_CORE)
    bak = core + BAK
    lines = []
    if not os.path.isfile(bak):
        st = tech_state(root)
        if not st['foreign']:
            return True, ['core tech file: no backup and no patch - nothing to revert']
        if script and os.path.isfile(script):
            # no backup: the weave's script undoes its own edits and writes only a result with the original's hash
            rc, out = run_script(script, 'revert', root)
            if rc == 0 and not tech_state(root)['foreign']:
                return True, ['core tech file reverted by %s WITHOUT a backup (the script checks the result against '
                              'the hash of the original it recorded)' % TECH_SCRIPT]
            lines += tail(out, 6)
        return False, lines + ['core tech file names technologies it does not define, and there is no backup to restore '
                               '(%s)' % ', '.join(st['foreign'][:5])]
    original = open(bak, 'rb').read()
    when = os.stat(bak)                 # the backup carries the original's time: the restored file gets it back
    by = 'restored from %s' % os.path.basename(bak)
    if script and os.path.isfile(script):
        rc, out = run_script(script, 'revert', root)
        if rc == 0 and os.path.isfile(core) and open(core, 'rb').read() == original:
            by = 'reverted by %s' % TECH_SCRIPT
        else:
            lines.append('%s revert did not give the original back (exit %d) - writing the backup\'s bytes instead:' % (TECH_SCRIPT, rc))
            lines += tail(out, 6)
    if not os.path.isfile(core) or open(core, 'rb').read() != original:
        write_exact(core, original)
    if open(core, 'rb').read() != original:
        return False, lines + ['core tech file could NOT be restored (the original is still in %s)' % bak]
    try:
        os.utime(core, (when.st_atime, when.st_mtime))
    except OSError:
        pass
    if os.path.isfile(bak):
        os.remove(bak)
    lines.append('core tech file %s: its original, %d bytes, sha256 %s; backup removed' % (by, len(original), sha(core)[:12]))
    return True, lines


# ====================================================================================== round 8: two generations
def unit_meta(wdir):
    """The archive record of an archived unit (unit.json), or {} for a plain weave output."""
    p = os.path.join(wdir, UNIT_JSON)
    if not os.path.isfile(p):
        return {}
    import json
    with open(p, encoding='utf-8') as f:
        return json.load(f)


def placeholder_path(root, src):
    return os.path.join(root, *PLACEHOLDER_DIR, os.path.basename(src['placeholder'])) if src.get('placeholder') else \
        os.path.join(root, *PLACEHOLDER_DIR, 'Horizons_%s_placeholder_CIV4GameText.xml' % TECH_BATCH)


def archive_r7(root, src_dir=None, fingerprint=None, force=False):
    """Freeze the round-7 tech unit as it is INSTALLED in <root>: copy final/weave (the weave output the round-7 install
    used) into tools/tech_units/r7 after proving (1) its module file is the installed one, (2) its patch applied to the
    ORIGINAL core file gives the installed core file byte for byte (tech_preflight on a scratch copy), (3) both agree
    with the round-7 fingerprint when one is given. Writes unit.json. -> (ok, lines)."""
    import json, time
    src_dir = src_dir or os.path.join(S, 'final', 'weave')
    lines = []
    if os.path.isfile(os.path.join(R7_UNIT, UNIT_JSON)) and not force:
        return False, ['%s exists already (--force to make it again)' % R7_UNIT]
    src = tech_sources(src_dir)
    if src['problems']:
        return False, src['problems']
    st = tech_state(root)
    if st['kind'] != 'installed':
        return False, ['the tech unit in %s is not installed (%s) - archive the round-7 unit from a game that has it'
                       % (root, st['kind'])]
    inst_mod = os.path.join(root, *MODULE_DIR, src['name'])
    if sha(inst_mod) != sha(src['module']):
        return False, ['%s is not the installed module tech file (sha %s, installed %s)' % (src['module'],
                       (sha(src['module']) or '-')[:12], (sha(inst_mod) or '-')[:12])]
    pre = tech_preflight(root, src)
    lines += pre['lines']
    core_now = open(st['core'], 'rb').read()
    if not pre['ok'] or pre['expected'] != core_now:
        return False, lines + ['the patch of %s does not give the installed core tech file' % src_dir]
    ph = placeholder_path(root, src)
    meta = {'round': 7, 'made': time.strftime('%Y-%m-%d %H:%M'), 'from': src_dir, 'root': root,
            'module': src['name'], 'module_sha': sha(src['module']), 'n_techs': len(parse_techs(src['module'])[0]),
            'core_sha': hashlib.sha256(core_now).hexdigest(), 'pristine_sha': hashlib.sha256(pre['pristine']).hexdigest(),
            'placeholder_installed': os.path.basename(ph) if os.path.isfile(ph) else None,
            'placeholder_sha': sha(ph) if os.path.isfile(ph) else None, 'files': {}}
    if fingerprint:
        with open(fingerprint, encoding='utf-8') as f:
            fp = json.load(f)
        want = {'/'.join(TECH_CORE): meta['core_sha'], '/'.join(MODULE_DIR + (src['name'],)): meta['module_sha'],
                '/'.join(TECH_CORE) + BAK: meta['pristine_sha']}
        for k, v in want.items():
            rec = fp.get(k)
            if not rec or len(rec) < 3 or rec[2] != v:
                return False, lines + ['fingerprint %s: %s is %s, the unit gives %s' % (os.path.basename(fingerprint), k,
                                       (rec[2][:12] if rec and len(rec) > 2 else 'missing'), v[:12])]
        meta['fingerprint'] = os.path.basename(fingerprint)
    if os.path.isdir(R7_UNIT):
        shutil.rmtree(R7_UNIT)
    os.makedirs(R7_UNIT)
    for f in sorted(os.listdir(src_dir)):
        p = os.path.join(src_dir, f)
        if os.path.isfile(p):
            copy_exact(p, os.path.join(R7_UNIT, f))
            meta['files'][f] = sha(p)
    with open(os.path.join(R7_UNIT, UNIT_JSON), 'w', encoding='utf-8') as f:
        json.dump(meta, f, indent=1)
    lines.append('round-7 tech unit archived in %s: %d technologies, module %s, installed core file %s, placeholder %s'
                 % (R7_UNIT, meta['n_techs'], meta['module_sha'][:12], meta['core_sha'][:12],
                    meta['placeholder_installed'] or 'not installed'))
    return True, lines


def archive_problems(wdir=R7_UNIT):
    """[] when the archived unit's files are still the bytes unit.json records."""
    meta = unit_meta(wdir)
    if not meta:
        return ['no archived unit in %s (python tools/core_units.py archive-r7)' % wdir]
    out = []
    for f, h in sorted(meta.get('files', {}).items()):
        if sha(os.path.join(wdir, f)) != h:
            out.append('%s/%s differs from the archive record' % (os.path.basename(wdir), f))
    return out


def unit_round(root):
    """Which generation of the tech unit <root> holds: 'r7' (the module file is the archived round-7 file), 'r8' (a
    module tech file with more technologies than round 7's), 'none' (no module tech file) or 'other'.
    Round 11 (2026-11-28): 'r8' also for the module file of the archived round-8 unit (tools/tech_units/r8), 'r11' for
    a module tech file with more technologies than that archive's 316."""
    mods = [p for p in module_tech_files(root) if os.path.basename(p).lower() != 'civ4techinfos.xml']
    if not mods:
        return 'none'
    meta = unit_meta(R7_UNIT)
    meta8 = unit_meta(R8_UNIT)
    meta11 = unit_meta(R11_UNIT)            # round 12
    meta12 = unit_meta(R12_UNIT)            # round 14
    meta14 = unit_meta(R14_UNIT)            # round 15
    if len(mods) == 1 and meta and sha(mods[0]) == meta.get('module_sha'):
        return 'r7'
    if len(mods) == 1 and meta8 and sha(mods[0]) == meta8.get('module_sha'):
        return 'r8'
    if len(mods) == 1 and meta11 and sha(mods[0]) == meta11.get('module_sha'):
        return 'r11'
    if len(mods) == 1 and meta12 and sha(mods[0]) == meta12.get('module_sha'):
        return 'r12'
    if len(mods) == 1 and meta14 and sha(mods[0]) == meta14.get('module_sha'):
        return 'r14'
    try:
        n = sum(len(parse_techs(p)[0]) for p in mods)
    except ValueError:
        return 'other'
    if meta14 and n > meta14.get('n_techs', 0):
        return 'r15'                        # round 15: more technologies than the archived round-14 unit
    if meta12 and n > meta12.get('n_techs', 0):
        return 'r14'                        # round 14: more technologies than the archived round-12 unit
    if meta11 and n > meta11.get('n_techs', 0):
        return 'r12'                        # round 12: more technologies than the archived round-11 unit
    if meta8 and n > meta8.get('n_techs', 316):
        return 'r11'
    return 'r8' if meta and n > meta.get('n_techs', 141) else 'other'


def swap_unit(root, src, verify_core_sha=None, placeholder=None):
    """Make <root>'s tech unit the one in `src` (tech_sources of a weave output or an archive) - the round-8 removal's
    way back to round 7. The caller has already deleted every installed file that names a technology `src` lacks.
    Order: preflight on a scratch copy (nothing changed if it fails) -> the old patch off -> the module tech file
    replaced -> the placeholder texts as the unit's install left them (`placeholder`: the archived name, or None = no
    placeholder file) -> the patch on -> the core file compared with `verify_core_sha`. An interruption leaves only
    the half state (module file without patch), which the next run of the same command completes. -> (ok, lines)."""
    lines = []
    if src['problems']:
        return False, src['problems']
    pre = tech_preflight(root, src)
    lines += pre['lines']
    if not pre['ok']:
        return False, lines + ['tech unit swap REFUSED before anything changed']
    if verify_core_sha and hashlib.sha256(pre['expected']).hexdigest() != verify_core_sha:
        return False, lines + ['the unit\'s patch would give a core file other than the archived one (%s, archived %s) - '
                               'swap REFUSED before anything changed' % (hashlib.sha256(pre['expected']).hexdigest()[:12],
                                                                         verify_core_sha[:12])]
    st = tech_state(root)
    if st['modified'] or st['foreign']:
        good, l2 = tech_revert(root, src['script'])
        lines += l2
        if not good:
            return False, lines
    dst = os.path.join(root, *MODULE_DIR, src['name'])
    for p in module_tech_files(root):           # any other module tech file of the pack goes (only one exists today)
        if os.path.normcase(p) != os.path.normcase(dst) and os.path.normcase(os.path.dirname(p)) == \
                os.path.normcase(os.path.dirname(dst)):
            os.remove(p)
            lines.append('removed %s' % os.path.relpath(p, root))
    if sha(dst) != sha(src['module']):
        copy_exact(src['module'], dst)
        lines.append('module tech file %s replaced by the unit\'s (%d technologies)' % (src['name'],
                                                                                   len(parse_techs(dst)[0])))
    if os.environ.get('HZ_MOD_ROOT') and os.environ.get('HZ_TEST_KILL_AT') == 'swap':
        print('\n'.join('  ' + l for l in lines) + '\n  (proof: killed at "swap", after the module file came back)')
        sys.stdout.flush()
        os._exit(9)
    ph = placeholder_path(root, src)
    want = os.path.join(src['dir'], placeholder) if placeholder else None
    if want and os.path.isfile(want):
        if sha(ph) != sha(want):
            copy_exact(want, ph)
            lines.append('placeholder texts %s put back' % os.path.basename(ph))
    elif os.path.isfile(ph):
        os.remove(ph)
        lines.append('placeholder texts %s removed (the unit had none installed)' % os.path.basename(ph))
    good, l2 = tech_apply(root, src, pre)
    lines += l2
    if not good:
        return False, lines
    if verify_core_sha and sha(os.path.join(root, *TECH_CORE)) != verify_core_sha:
        return False, lines + ['core tech file after the swap is not the archived one']
    lines.append('tech unit swapped: %s (%d technologies), core tech file sha %s' % (
        os.path.basename(src['dir']), len(parse_techs(dst)[0]), sha(os.path.join(root, *TECH_CORE))[:12]))
    return True, lines


# ====================================================================================== the FONT unit
_fp = []


def font_patch_module():
    """content/r7/bonus_probe/font_patch.py as a module (its patch() does the work; only its SRC is redirected)."""
    if not _fp:
        if not os.path.isfile(FONT_PATCH):
            raise SystemExit('font unit: %s is missing' % FONT_PATCH)
        spec = importlib.util.spec_from_file_location('hz_font_patch', FONT_PATCH)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        _fp.append(mod)
    return _fp[0]


def font_paths(root):
    return [(fn, os.path.join(root, *FONT_DIR, fn)) for fn in FONT_FILES]


def font_originals(root, into):
    """Copy the ORIGINAL textures (backup if there is one, else the live file) into folder `into`; -> into."""
    os.makedirs(into, exist_ok=True)
    for fn, p in font_paths(root):
        src = p + BAK if os.path.isfile(p + BAK) else p
        if not os.path.isfile(src):
            raise SystemExit('font unit: %s not found' % p)
        shutil.copy2(src, os.path.join(into, fn))
    return into


# Round 9 (2026-11-16, batch BR, DECISIONS_R9 11 Q-A): a bonus may address the free symbol rows ABOVE the bonus block
# with a negative FontButtonIndex - the exe draws bonus i as character base + 125 + i (CvGameTextMgr::assignFontIds,
# BR_STAGE1.md 4), the texture cell of index i is row 17 + i // 25, column i % 25 (Python floor division: -100 -> row
# 13 column 0, -87 -> row 13 column 13). Allowed: -100 ... -1 (rows 13-16), and only a cell that is EMPTY in both
# original textures. Row 15 and row 16 columns 0-7 hold the 33 extra symbols (MAX_NUM_SYMBOLS) and are never written;
# rows 12 and above (-101 and lower) belong to the properties / religions / corporations and are refused. -364 stays
# the mod's own "no icon" value (never painted).
NEG_BONUS_MIN = -100
NO_ICON_INDEX = -364


def neg_cell_forbidden(idx):
    """None if a negative bonus index may be painted (subject to emptiness), else the reason."""
    if idx < NEG_BONUS_MIN or idx >= 0:
        return 'outside -100 ... -1 (rows 13-16)'
    row, col = 17 + idx // 25, idx % 25
    if row == 15 or (row == 16 and col < 8):
        return 'row %d column %d holds one of the 33 extra symbols (MAX_NUM_SYMBOLS) - never written' % (row, col)
    return None


def font_empty_cells(orig_dir):
    """Bonus cells (FontButtonIndex values) that hold no glyph in BOTH original textures, and the highest index.
    Round 9: the negative indices -100 ... -1 (rows 13-16, never the extra symbols) are tested too."""
    from PIL import Image
    fp = font_patch_module()
    empty, top = None, None
    for fn, spec in fp.SPEC.items():
        im = Image.open(os.path.join(orig_dir, fn)).convert('RGBA')
        W, H = im.size
        cells = ((H - spec['y0']) // spec['pitch'] - fp.BONUS_ROW0) * fp.COLS
        a = im.getchannel('A')
        e = set()
        for i in [k for k in range(NEG_BONUS_MIN, 0) if neg_cell_forbidden(k) is None] + list(range(cells)):
            x0, y0, x1, y1 = fp.cell_box(spec, i)
            if a.crop((x0, y0, x1, y1)).getextrema()[1] <= 24:
                e.add(i)
        empty = e if empty is None else (empty & e)
        top = cells - 1 if top is None else min(top, cells - 1)
    return empty, top


def bonus_art_rows(xml_files):
    """[(art define Type, FontButtonIndex, <Button>, file)] of *_CIV4ArtDefines_Bonus.xml files, in file order."""
    from lxml import etree
    rows = []
    ln = lambda el: el.tag.rsplit('}', 1)[-1] if isinstance(el.tag, str) else None
    for p in xml_files:
        root = etree.parse(p, etree.XMLParser(remove_comments=True)).getroot()
        for el in root.iter():
            if ln(el) != 'BonusArtInfo':
                continue
            d = dict((ln(c), (c.text or '').strip()) for c in el if ln(c))
            try:
                idx = int(d.get('FontButtonIndex', ''))
            except ValueError:
                continue
            rows.append((d.get('Type', ''), idx, d.get('Button', ''), p))
    return rows


def glyph_candidates(art_type, button):
    """(ids a painted glyph may be filed under, ids the icon may be filed under) for a resource's art define:
    BONUS_HZ_<NAME> -> glyph hz_glyph_<name> (batch TR's `glyph` rows) or hz_bonus_<name>; icon hz_bonus_<name>, then
    the stem of its <Button>."""
    glyphs, icons = [], []
    m = re.match(r'^ART_DEF_BONUS_HZ_([A-Z0-9_]+)$', art_type or '')
    if m:
        n = m.group(1).lower()
        glyphs += ['hz_glyph_' + n, 'hz_bonus_' + n]
        icons.append('hz_bonus_' + n)
    stem = os.path.splitext((button or '').replace('\\', '/').split('/')[-1])[0].lower()
    if stem and stem not in icons:
        icons.append(stem)
    return glyphs, icons


def painted_glyph(k, prod=None):
    """(20 px image, 16 px image, 'painted glyph') from <prod>/glyph/<k>.png, or None. The master is square RGBA with
    a transparent background, any size from 20 px (80 x 80 reduces cleanly); an optional <k>_16.png is taken as the
    small one."""
    from PIL import Image
    prod = prod or PROD
    g = os.path.join(prod, 'glyph', k + '.png')
    if not os.path.isfile(g):
        return None
    im = Image.open(g).convert('RGBA')
    if im.size[0] != im.size[1] or im.size[0] < 20:
        raise SystemExit('glyph master %s is %dx%d: it must be square, at least 20 px' % (g, im.size[0], im.size[1]))
    g16 = os.path.join(prod, 'glyph', k + '_16.png')
    im16 = Image.open(g16).convert('RGBA') if os.path.isfile(g16) else im
    fit = lambda i, c: i if i.size == (c, c) else i.resize((c, c), Image.LANCZOS)
    return fit(im, 20), fit(im16, 16), 'painted glyph'


def icon_glyph(k, prod=None):
    """(20 px image, 16 px image, 'icon, reduced') from the icon <prod>/icon/<k>.png (64 x 64, opaque, with a 4 px
    metal frame), or None: the frame is cut off and the picture reduced to the cell less a one-pixel margin, corners
    eased."""
    from PIL import Image, ImageDraw
    prod = prod or PROD
    p = os.path.join(prod, 'icon', k + '.png')
    if not os.path.isfile(p):
        return None
    im = Image.open(p).convert('RGBA')
    w = im.size[0]
    f = max(1, round(w * 4 / 64.0))
    inner = im.crop((f, f, w - f, w - f))
    out = []
    for c in (20, 16):
        sz = c - 2
        small = inner.resize((sz, sz), Image.LANCZOS)
        mask = Image.new('L', (sz * 4, sz * 4), 0)
        ImageDraw.Draw(mask).rounded_rectangle((0, 0, sz * 4 - 1, sz * 4 - 1), radius=sz, fill=255)
        small.putalpha(mask.resize((sz, sz), Image.LANCZOS))
        cell = Image.new('RGBA', (c, c), (0, 0, 0, 0))
        cell.paste(small, (1, 1))
        out.append(cell)
    return out[0], out[1], 'icon, reduced'


def standin_glyph(idx):
    """A plain coloured disc with a dark rim (test stage: the cell must show SOMETHING before any art exists)."""
    import colorsys
    from PIL import Image, ImageDraw
    r, g, b = [int(255 * v) for v in colorsys.hsv_to_rgb((idx * 0.61803) % 1.0, 0.75, 0.95)]
    out = []
    for c in (20, 16):
        big = Image.new('RGBA', (c * 4, c * 4), (0, 0, 0, 0))
        d = ImageDraw.Draw(big)
        d.ellipse((6, 6, c * 4 - 7, c * 4 - 7), fill=(30, 24, 20, 255))
        d.ellipse((12, 12, c * 4 - 13, c * 4 - 13), fill=(r, g, b, 255))
        out.append(big.resize((c, c), Image.LANCZOS))
    return out[0], out[1], 'stand-in disc'


def font_plan(xml_files, orig_dir, prod=None, standin=False):
    """Which glyph goes into which cell. -> (cells {index: (im20, im16, source, id)}, report lines, problems).
    Only indices that are empty cells of both original textures are filled; an index that holds a glyph already is
    shared with whatever uses it today."""
    rows = bonus_art_rows(xml_files)
    empty, top = font_empty_cells(orig_dir)
    cells, lines, problems = {}, [], []
    by_idx = {}
    for t, idx, button, f in rows:
        by_idx.setdefault(idx, []).append((t, button))
    for idx in sorted(by_idx):
        users = by_idx[idx]
        names = ', '.join(u[0].replace('ART_DEF_BONUS_', '') for u in users[:4]) + (' ...' if len(users) > 4 else '')
        if idx == NO_ICON_INDEX:            # the mod's own "no icon" value (CIV4ArtDefines_Bonus.xml line 2)
            continue
        if idx < 0:
            # round 9: rows 13-16 by a negative index - only an EMPTY cell, never the extra symbols
            why = neg_cell_forbidden(idx)
            if why:
                problems.append('FontButtonIndex %d (%s): %s' % (idx, names, why))
                continue
            if idx not in empty:
                problems.append('FontButtonIndex %d (%s): row %d column %d is not empty in both original textures - a '
                                'negative index may only take an empty cell' % (idx, names, 17 + idx // 25, idx % 25))
                continue
        elif idx > top:
            problems.append('FontButtonIndex %d (%s) is outside the texture grid -100..%d - unverified in the game, do '
                            'not use' % (idx, names, top))
            continue
        if idx not in empty:
            lines.append('  cell %3d: holds a glyph already - shared by %s' % (idx, names))
            continue
        # a painted glyph of ANY resource of the cell wins; else the first resource that has an icon
        gl, ic = [], []
        for u in users:
            g, i = glyph_candidates(*u)
            gl += g
            ic += i
        got = None
        for k in gl:
            got = painted_glyph(k, prod)
            if got:
                got += (k,)
                break
        for k in ic if got is None else ():
            got = icon_glyph(k, prod)
            if got:
                got += (k,)
                break
        if got is None and standin:
            got = standin_glyph(idx) + (ic[0] if ic else '?',)
        if got is None:
            problems.append('cell %d (%s): no picture yet - neither a painted glyph (art\\prod\\glyph\\%s.png) nor the '
                            'icon (art\\prod\\icon\\%s.png)' % (idx, names, gl[0] if gl else '<id>', ic[0] if ic else '<id>'))
            continue
        cells[idx] = got
        lines.append('  cell %3d: %s of %s%s' % (idx, got[2], got[3],
                                                ('; also used by %d more' % (len(users) - 1)) if len(users) > 1 else ''))
    return cells, lines, problems


def font_build(orig_dir, cells):
    """{file name: bytes} of both textures with the cells painted in (font_patch.patch on the originals; it verifies
    that no pixel outside the patched cells changed and keeps header, extension area and footer)."""
    fp = font_patch_module()
    old = fp.SRC
    fp.SRC = orig_dir
    try:
        out = {}
        for fn, pos in (('GameFont.tga', 0), ('GameFont_75.tga', 1)):
            try:
                out[fn] = fp.patch(fn, dict((i, c[pos]) for i, c in cells.items()))
            except AssertionError as e:
                raise SystemExit('font unit: font_patch.py refused %s: %s' % (fn, e))
        return out
    finally:
        fp.SRC = old


def font_state(root, want_dir=None):
    """{'kind': 'original' | 'patched' | 'error', 'lines'}. want_dir: a folder with the textures an install would put
    there (final/Assets/res/Fonts) - compared when given."""
    lines, kind = [], 'original'
    for fn, p in font_paths(root):
        if not os.path.isfile(p):
            return {'kind': 'error', 'lines': ['font texture not found: %s' % p]}
        has_bak = os.path.isfile(p + BAK)
        mod = has_bak and sha(p) != sha(p + BAK)
        s = 'original (no backup)' if not has_bak else ('patched (original kept as %s)' % os.path.basename(p + BAK) if mod
                                                        else 'equals its backup (a leftover backup: harmless)')
        if mod:
            kind = 'patched'
        if want_dir and os.path.isfile(os.path.join(want_dir, fn)):
            s += '; ' + ('= the assembled texture' if sha(os.path.join(want_dir, fn)) == sha(p) else 'DIFFERS from the assembled texture (install would replace it)')
        lines.append('%s: %s' % (fn, s))
    return {'kind': kind, 'lines': lines}


def font_install(root, built):
    """Put patched textures into <root> (original kept once as *.pre-horizons.bak). -> lines."""
    lines = []
    for fn, p in font_paths(root):
        if fn not in built:
            continue
        if not os.path.isfile(p + BAK):
            shutil.copy2(p, p + BAK)
            if sha(p) != sha(p + BAK):
                raise SystemExit('font unit: backup of %s failed' % p)
        write_exact(p, built[fn])
        lines.append('%s: patched (%d bytes; original kept as %s)' % (fn, len(built[fn]), os.path.basename(p + BAK)))
    return lines


def font_restore(root):
    """Both textures back to their originals byte for byte; backups removed. -> (ok, lines)."""
    ok, lines = True, []
    for fn, p in font_paths(root):
        bak = p + BAK
        if not os.path.isfile(bak):
            lines.append('%s: no backup - left as it is' % fn)
            continue
        if sha(p) != sha(bak):
            copy_exact(bak, p)
        if sha(p) != sha(bak):
            ok = False
            lines.append('%s: could NOT be restored from %s' % (fn, bak))
            continue
        os.remove(bak)
        lines.append('%s: = its original (%d bytes, sha256 %s); backup removed' % (fn, os.path.getsize(p), sha(p)[:12]))
    return ok, lines


# ====================================================================================== round 8: cells by CODE
# Religions, corporations and properties have their glyphs in the upper rows of both textures, addressed by character
# code in the vanilla numbering (ENGINE_FACTS_R8_FAITH 3.1-3.2, ENGINE_FACTS_R8_SOCIETY 2.3): symbol row r holds the
# codes 8475 + 25 r ... 8475 + 25 r + 24 (row r at y0 + r * pitch, column c at c * pitch; bonus i = row 17 = code
# 8900 + i, the round-7 cells). Religion TGA t: 8550 + 2t (plain) and 8551 + 2t (holy city, with a star); corporation
# TGA t: 8650 + 2t and 8651 + 2t (headquarters); property: 8775 + FontButtonIndex. The free cells are the reserved
# opaque white squares (religion TGA 29-49, corporation TGA 23-49) or transparent (row 12 cells 16-24).
CODE_BASE = 8475
FONT_KINDS = (('_civ4religioninfo.xml', 'ReligionInfo', 'religion'), ('_civ4corporationinfo.xml', 'CorporationInfo', 'corporation'),
              ('_civ4propertyinfos.xml', 'PropertyInfo', 'property'))
R7_FONTS = os.path.join(UNIT_ARCHIVE, 'r7_fonts')        # the fonts as the round-7 install left them (archive-r7)


def code_box(spec, code):
    r, c = divmod(code - CODE_BASE, 25)
    x0, y0 = c * spec['pitch'], spec['y0'] + r * spec['pitch']
    return x0, y0, x0 + spec['cell'], y0 + spec['cell']


def code_rows(xml_files):
    """[(code, kind, Type, glyph id, 'plain' | 'star', file)] of the pack's religion / corporation / property files.
    Glyph ids: a religion's or corporation's <Button> stem (hz_rel_<name>, hz_corp_<name> - the ids of the batches'
    `glyph` rows); a property's hz_glyph_<name>."""
    from lxml import etree
    ln = lambda el: el.tag.rsplit('}', 1)[-1] if isinstance(el.tag, str) else None
    out = []
    for p in xml_files:
        low = os.path.basename(p).lower()
        kind = [k for suf, tag, k in FONT_KINDS if low.endswith(suf)]
        if not kind:
            continue
        tag = [t for suf, t, k in FONT_KINDS if low.endswith(suf)][0]
        for el in etree.parse(p, etree.XMLParser(remove_comments=True)).getroot().iter():
            if ln(el) != tag:
                continue
            d = dict((ln(c), (c.text or '').strip()) for c in el if ln(c))
            t = d.get('Type', '')
            if '_HZ_' not in t:
                continue                    # a merge entry of a live Type: its cell is the mod's
            stem = os.path.splitext(d.get('Button', '').replace('\\', '/').split('/')[-1])[0].lower()
            try:
                if kind[0] == 'property':
                    out.append((8775 + int(d['FontButtonIndex']), 'property', t, 'hz_glyph_' + t.split('_HZ_', 1)[1].lower(),
                                'plain', p))
                else:
                    base = 8550 if kind[0] == 'religion' else 8650
                    ti = int(d['iTGAIndex'])
                    out.append((base + 2 * ti, kind[0], t, stem, 'plain', p))
                    out.append((base + 2 * ti + 1, kind[0], t, stem, 'star', p))
            except (KeyError, ValueError):
                out.append((None, kind[0], t, stem, 'plain', p))
    return out


def code_cell_state(im, spec, code):
    """'free-white' (the reserved opaque white square), 'free' (transparent), or 'used'."""
    x0, y0, x1, y1 = code_box(spec, code)
    px = im.crop((x0, y0, x1, y1)).getdata()
    if all(v == (255, 255, 255, 255) for v in px):
        return 'free-white'
    if all(v[3] <= 24 for v in px):
        return 'free'
    return 'used'


def add_star(im):
    """The holy-city / headquarters variant: the glyph with a small gold star in the upper right corner (as the live
    religion and corporation cells)."""
    import math
    from PIL import Image, ImageDraw
    c = im.size[0]
    big = Image.new('RGBA', (c * 4, c * 4), (0, 0, 0, 0))
    d = ImageDraw.Draw(big)
    cx, cy, ro = c * 4 - c * 1.05, c * 1.05, c * 0.95
    pts = []
    for k in range(10):
        r = ro if k % 2 == 0 else ro * 0.45
        a = -math.pi / 2 + k * math.pi / 5
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    d.polygon(pts, fill=(255, 205, 40, 255), outline=(90, 60, 0, 255))
    star = big.resize((c, c), Image.LANCZOS)
    out = im.copy()
    out.alpha_composite(star)
    return out


def placeholder_sign(kind, code):
    """A neutral sign for a cell whose glyph is not painted yet: a disc (religion), a rounded square (corporation),
    a diamond (property), in a muted colour of its own, on a transparent background."""
    import colorsys
    from PIL import Image, ImageDraw
    r, g, b = [int(255 * v) for v in colorsys.hsv_to_rgb((code * 0.61803) % 1.0, 0.45, 0.80)]
    out = []
    for c in (20, 16):
        s = c * 4
        big = Image.new('RGBA', (s, s), (0, 0, 0, 0))
        d = ImageDraw.Draw(big)
        if kind == 'religion':
            d.ellipse((6, 6, s - 7, s - 7), fill=(30, 24, 20, 255))
            d.ellipse((13, 13, s - 14, s - 14), fill=(r, g, b, 255))
        elif kind == 'corporation':
            d.rounded_rectangle((6, 6, s - 7, s - 7), radius=s // 6, fill=(30, 24, 20, 255))
            d.rounded_rectangle((13, 13, s - 14, s - 14), radius=s // 8, fill=(r, g, b, 255))
        else:
            d.polygon([(s // 2, 4), (s - 5, s // 2), (s // 2, s - 5), (4, s // 2)], fill=(30, 24, 20, 255))
            d.polygon([(s // 2, 13), (s - 14, s // 2), (s // 2, s - 14), (13, s // 2)], fill=(r, g, b, 255))
        out.append(big.resize((c, c), Image.LANCZOS))
    return out[0], out[1]


def font_plan_codes(xml_files, orig_dir, prod=None, standin=False):
    """Which glyph goes into which code cell. -> (cells {code: (im20, im16, source, id)}, lines, problems).
    Picture: the painted glyph prod/glyph/<id>.png (+ <id>_16.png) - art/glyphs_r8.py, round 7's interface -; the star
    cell takes prod/glyph/<id>_star.png (+ _star_16) if painted, else the plain glyph with a gold star added. Without
    a painted glyph: a placeholder sign (a note with standin=True, else a problem - the textures are written anyway)."""
    from PIL import Image
    fp = font_patch_module()
    rows = code_rows(xml_files)
    ims = dict((fn, Image.open(os.path.join(orig_dir, fn)).convert('RGBA')) for fn in fp.SPEC)
    cells, lines, problems = {}, [], []
    for code, kind, t, k, var, f in rows:
        if code is None:
            problems.append('%s (%s): no iTGAIndex / FontButtonIndex - no font cell' % (t, os.path.basename(f)))
            continue
        st = [code_cell_state(ims[fn], spec, code) for fn, spec in fp.SPEC.items()]
        if 'used' in st:
            problems.append('%s: code %d is a used cell of the original textures (%s) - not painted' % (t, code, '/'.join(st)))
            continue
        if code in cells:
            problems.append('%s: code %d is also the cell of %s' % (t, code, cells[code][3]))
            continue
        got = None
        if var == 'star':
            got = painted_glyph(k + '_star', prod)
            if got:
                got = (got[0], got[1], 'painted star glyph')
        if got is None:
            got = painted_glyph(k, prod)
            if got and var == 'star':
                got = (add_star(got[0]), add_star(got[1]), 'painted glyph + gold star')
        if got is None:
            p20, p16 = placeholder_sign(kind, code)
            if var == 'star':
                p20, p16 = add_star(p20), add_star(p16)
            got = (p20, p16, 'PLACEHOLDER sign')
            msg = 'code %d (%s %s, %s): no painted glyph art\\prod\\glyph\\%s.png yet - placeholder sign' % (code, kind, t, var, k)
            (lines if standin else problems).append(msg)
        cells[code] = got + (k,)
        r, c = divmod(code - CODE_BASE, 25)
        lines.append('  code %d (row %d, cell %d): %s of %s (%s, %s)' % (code, r, c, got[2], k, t, var))
    return cells, lines, problems


def patch_cells(fn, src_dir, bonus_glyphs, code_glyphs):
    """font_patch.patch extended with code cells: the bytes of texture fn (from src_dir, an ORIGINAL texture) with the
    bonus cells ({index: image}) and the code cells ({code: image}) painted. Bonus cells must be empty, code cells
    free (white square or transparent); header, extension area and footer are kept and no pixel outside the cells
    may change (checked on the written bytes)."""
    import io as _io, struct
    from PIL import Image
    fp = font_patch_module()
    spec = fp.SPEC[fn]
    path = os.path.join(src_dir, fn)
    orig = open(path, 'rb').read()
    head, stream, trailer = fp.split_original(orig)
    im = Image.open(path)
    im.load()
    assert im.mode == 'RGBA', im.mode
    h0, s0 = fp.encode(im)
    assert h0 == head and s0 == stream, 'PIL does not reproduce the original stream of %s' % fn
    W, H = im.size
    new = im.copy()
    px = im.load()
    boxes = []
    for idx, g in sorted(bonus_glyphs.items()):
        if idx < 0 and neg_cell_forbidden(idx):         # round 9: rows 13-16 only, never the extra symbols
            raise SystemExit('%s: bonus cell %d: %s' % (fn, idx, neg_cell_forbidden(idx)))
        box = fp.cell_box(spec, idx)
        if sum(1 for y in range(box[1], box[3]) for x in range(box[0], box[2]) if px[x, y][3] > 24):
            raise SystemExit('%s: bonus cell %d already holds a glyph' % (fn, idx))
        boxes.append((box, g))
    for code, g in sorted(code_glyphs.items()):
        if code_cell_state(im, spec, code) == 'used':
            raise SystemExit('%s: code cell %d is used' % (fn, code))
        boxes.append((code_box(spec, code), g))
    # round 9: a bonus cell by negative index and a code cell (a property at 8775 + 25 ... ) can be the same square
    seen_boxes = {}
    for box, g in boxes:
        if box[:2] in seen_boxes:
            raise SystemExit('%s: two glyphs for the cell at x %d, y %d (a bonus and a property / religion / corporation '
                             'cell overlap)' % (fn, box[0], box[1]))
        seen_boxes[box[:2]] = True
    for box, g in boxes:
        g = g.convert('RGBA')
        if g.size != (spec['cell'], spec['cell']):
            raise SystemExit('%s: a glyph is %s, needs %dx%d' % (fn, g.size, spec['cell'], spec['cell']))
        new.paste(g, (box[0], box[1]))
    h1, s1 = fp.encode(new)
    assert h1 == head
    if trailer and len(trailer) > 26:
        out = head + s1 + trailer[:-26] + struct.pack('<II', 18 + len(s1), 0) + trailer[-18:]
    else:
        out = head + s1 + trailer
    back = Image.open(_io.BytesIO(out))
    back.load()
    assert back.size == im.size and back.mode == 'RGBA'
    bp = back.load()
    for y in range(H):
        for x in range(W):
            if bp[x, y] != px[x, y] and not any(b[0] <= x < b[2] and b[1] <= y < b[3] for b, g in boxes):
                raise SystemExit('%s: a pixel outside the patched cells changed (%d, %d)' % (fn, x, y))
    return out


def font_build_all(orig_dir, cells, code_cells):
    """{file name: bytes}: both textures with the bonus cells (round 7) and the code cells (round 8) painted.
    Round 9: negative bonus indices (rows 13-16) go through patch_cells too - font_patch.patch refuses them."""
    if not code_cells and all(i >= 0 for i in cells):
        return font_build(orig_dir, cells)
    out = {}
    for fn, pos in (('GameFont.tga', 0), ('GameFont_75.tga', 1)):
        out[fn] = patch_cells(fn, orig_dir, dict((i, c[pos]) for i, c in cells.items()),
                              dict((k, c[pos]) for k, c in code_cells.items()))
    return out


def archive_r7_fonts(root, fingerprint=None, force=False):
    """Freeze both font textures as the round-7 install left them (tools/tech_units/r7_fonts + unit.json), checked
    against the round-7 fingerprint: what `remove <round-8 batches>` puts back. -> (ok, lines)."""
    import json, time
    if os.path.isfile(os.path.join(R7_FONTS, UNIT_JSON)) and not force:
        return True, ['%s exists already' % R7_FONTS]
    meta = {'round': 7, 'made': time.strftime('%Y-%m-%d %H:%M'), 'files': {}}
    fp = {}
    if fingerprint:
        with open(fingerprint, encoding='utf-8') as f:
            fp = json.load(f)
    for fn, p in font_paths(root):
        h = sha(p)
        rec = fp.get('/'.join(FONT_DIR + (fn,)))
        if fingerprint and (not rec or len(rec) < 3 or rec[2] != h):
            return False, ['%s is not the texture of the round-7 fingerprint (%s, fingerprint %s)' % (fn, h[:12], (rec or ['', '', '-'])[2][:12])]
        meta['files'][fn] = h
    os.makedirs(R7_FONTS, exist_ok=True)
    for fn, p in font_paths(root):
        copy_exact(p, os.path.join(R7_FONTS, fn))
    with open(os.path.join(R7_FONTS, UNIT_JSON), 'w', encoding='utf-8') as f:
        json.dump(meta, f, indent=1)
    return True, ['round-7 font textures archived in %s (%s)' % (R7_FONTS, ', '.join('%s %s' % (k, v[:12]) for k, v in meta['files'].items()))]


def font_put_r7(root):
    """Both textures = the archived round-7 ones (the backups of the originals stay). -> (ok, lines)."""
    meta = unit_meta(R7_FONTS)
    if not meta:
        return False, ['no archived round-7 fonts (%s)' % R7_FONTS]
    lines = []
    for fn, p in font_paths(root):
        src = os.path.join(R7_FONTS, fn)
        if sha(src) != meta['files'].get(fn):
            return False, ['archived %s differs from its record' % fn]
        if sha(p) != sha(src):
            copy_exact(src, p)
        lines.append('%s: = the round-7 texture (sha256 %s)' % (fn, sha(p)[:12]))
    return True, lines


# ====================================================================================== command line
def main(argv):
    args = list(argv)
    root = os.environ.get('HZ_MOD_ROOT') or MOD
    wdir = None
    for flag in ('--root', '--weave'):
        if flag in args:
            i = args.index(flag)
            if flag == '--root':
                root = args[i + 1]
            else:
                wdir = args[i + 1]
            del args[i:i + 2]
    cmd = args[0] if args else 'check'
    if cmd == 'archive-r7':
        # round 8: freeze the installed round-7 unit (read-only for the game; writes tools/tech_units/r7)
        fpj = os.path.join(HERE, 'fingerprint_after_install_r7.json')
        fpk = fpj if os.path.isfile(fpj) and not os.environ.get('HZ_MOD_ROOT') else None
        ok, lines = (True, ['tech unit: %s exists already' % R7_UNIT]) if os.path.isfile(os.path.join(R7_UNIT, UNIT_JSON)) \
            and '--force' not in args else archive_r7(root, wdir, fpk, force='--force' in args)
        ok2, lines2 = archive_r7_fonts(root, fpk, force='--force' in args)      # round 8 stage B: the fonts too
        for l in lines + lines2:
            print('  ' + l)
        return 0 if ok and ok2 else 1
    if cmd != 'check':
        print(__doc__)
        return 2
    rnd = 15 if '--r15' in args else 14 if '--r14' in args else 12 if '--r12' in args else (11 if '--r11' in args else (8 if '--r8' in args else 7))
    print('mod root: %s' % root)
    st = tech_state(root)
    print('tech unit: %s (generation: %s)' % (st['kind'], unit_round(root)))
    for l in st['lines']:
        print('  ' + l)
    for p in archive_problems() if os.path.isdir(R7_UNIT) else []:
        print('  ARCHIVE PROBLEM: ' + p)
    for p in archive_problems(R8_UNIT) if os.path.isdir(R8_UNIT) else []:      # round 11
        print('  ARCHIVE PROBLEM (round 8): ' + p)
    for p in archive_problems(R11_UNIT) if os.path.isdir(R11_UNIT) else []:    # round 12
        print('  ARCHIVE PROBLEM (round 11): ' + p)
    for p in archive_problems(R12_UNIT) if os.path.isdir(R12_UNIT) else []:    # round 14
        print('  ARCHIVE PROBLEM (round 12): ' + p)
    for p in archive_problems(R14_UNIT) if os.path.isdir(R14_UNIT) else []:    # round 15
        print('  ARCHIVE PROBLEM (round 14): ' + p)
    src = tech_sources(weave_out(wdir, rnd))
    print('weave output: %s' % src['dir'])
    pre_ok = True
    if src['problems']:
        for p in src['problems']:
            print('  ' + p)
    else:
        pre = tech_preflight(root, src)
        pre_ok = pre['ok']
        for l in pre['lines']:
            print('  ' + l)
        if pre['ok'] and st['kind'] == 'installed':
            same = open(st['core'], 'rb').read() == pre['expected']
            mod_same = any(sha(os.path.join(root, m)) == sha(src['module']) for m in st['modules'])
            print('  installed core file %s the weave\'s current patch; installed module file %s the weave\'s current file'
                  % ('=' if same else 'DIFFERS from', '=' if mod_same else 'DIFFERS from'))
    fs = font_state(root)
    print('fonts: %s' % fs['kind'])
    for l in fs['lines']:
        print('  ' + l)
    return 0 if st['kind'] in ('absent', 'installed') and fs['kind'] != 'error' and pre_ok else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
