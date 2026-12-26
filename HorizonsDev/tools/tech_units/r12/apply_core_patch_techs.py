# -*- coding: utf-8 -*-
"""Round 7 "Tapestry", batch TX: the tech weave's changes to the EXISTING technologies of the core file.

    python apply_core_patch_techs.py check  [--root <mod root>] [-v]   one line of state; exit 0 only when clean
    python apply_core_patch_techs.py apply  [--root <mod root>]        patch (backup first; always built from the backup)
    python apply_core_patch_techs.py revert [--root <mod root>]        put the original bytes back

This patch and the module tech file Horizons_TX_CIV4TechInfos.xml (the new technologies) are ONE unit: the patch makes
existing technologies require the new ones, and a core file patched WITHOUT the module file crashes the game at
start, without a message (every unknown prerequisite name resolves to -1).  Order: install = module file into
<root>\\Assets\\Modules\\Horizons first, then `apply`; removal = `revert` first, then delete the module file.
`apply` therefore REFUSES while a technology the patch names is defined neither by the core file nor by a module tech
file below <root>\\Assets\\Modules (`--no-module-check` applies all the same: only for a copy no game will load), and
`check` says so (exit 4) when it finds a patched core file without them.

Target:  <root>\\Assets\\XML\\Technologies\\CIV4TechInfos.xml
Backup:  the same name + ".pre-horizons.bak", made ONCE from the live file by the first `apply` and never
         overwritten.  (The game loads every file of that folder whose name is, or ends in "_", CIV4TechInfos.xml;
         the backup's name and the temporary name used while writing do not, and this script never creates another.)
Data:    core_patch_techs.json beside this script (written by `techweave.py emit`); the folder can be copied as it is.

What `apply` changes, and nothing else:
  * inside ENABLED <TechInfo> entries only (an entry with <bDisable>1</bDisable> is never touched):
      - the number in the <iGridX> line                          (the inserted grid columns)
      - a type name inside an existing <PrereqTech> line         (an arrow / an icon replaced by a new tech)
      - new <PrereqTech> lines before </AndPreReqs>              (an icon added)
      - a new <AndPreReqs> block after </OrPreReqs>              (first icon of a tech that had none)
  * every other byte, every comment and all disabled entries stay as they are.
The patched file is always generated from the BACKUP, so `apply` is idempotent and replaces an older version of
the patch in place.  `revert` writes the backup's bytes back and then deletes the backup (the file is then the
original again); without a backup it undoes the edits one by one and writes the result only if its SHA-256 is the
one of the original recorded in the data.

States of `check` (one line; exit code):
  unpatched             0   the file holds the original values (no backup, or a backup identical to the file)
  patched and current   0   the file is exactly what this script and its data make of the backup
  patched but stale     1   backup present and the file differs from it only in lines this script may change, but
                            not in the way the current data says (an older patch): run apply
  damaged               3   anything else (edited by hand, backup missing or not the original, a stray core file ...)
  (patched ..., "BUT ... NO module tech file")   4   the crash state described above; the line names it
apply / revert return 0 on success, 1 when they cannot do it, 2 when refused (game running) or called wrongly.

apply / revert refuse to run while Civ4BeyondSword.exe is running when <root> is a real mod folder (this script's own
mod, or any folder whose parent is called "Mods"): the game must never see a half-written core file, and the new
techs of the module file and this patch belong together.  A scratch copy elsewhere (the tests) is not checked.
"""
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, 'core_patch_techs.json')
if not os.path.isfile(DATA) and os.path.isfile(os.path.join(HERE, 'out', 'core_patch_techs.json')):
    DATA = os.path.join(HERE, 'out', 'core_patch_techs.json')       # the source copy in weave\ uses the emitted data
REL = os.path.join('Assets', 'XML', 'Technologies', 'CIV4TechInfos.xml')
BAK = '.pre-horizons.bak'
TMP = '.hz-tmp'


# ------------------------------------------------------------------------------------------------ helpers
def find_mod(start):
    """The nearest folder at or above `start` that holds the core tech file, or None."""
    d = os.path.abspath(start)
    while True:
        if os.path.isfile(os.path.join(d, REL)):
            return d
        up = os.path.dirname(d)
        if up == d:
            return None
        d = up


def game_running():
    """True / False, or None if it cannot be determined."""
    try:
        out = subprocess.run(['tasklist', '/FI', 'IMAGENAME eq Civ4BeyondSword.exe', '/NH'],
                             capture_output=True, text=True, timeout=30).stdout
    except Exception:
        return None
    return 'civ4beyondsword.exe' in out.lower()


def is_live(root):
    """True if `root` is a mod folder the game can load: this script's own mod, or any folder under a "Mods" folder."""
    r = os.path.normcase(os.path.abspath(root))
    own = find_mod(HERE)
    if own and os.path.normcase(os.path.abspath(own)) == r:
        return True
    return os.path.basename(os.path.dirname(r)).lower() == 'mods'


def refuse_if_running(root):
    if not is_live(root):
        return False
    run = game_running()
    if run is not False:
        print('REFUSED: Civ4BeyondSword.exe is running' if run else 'REFUSED: cannot tell whether the game is running')
        return True
    return False


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def decode(raw):
    text = raw.decode('latin-1')
    crlf = '\r\n' in text
    return text.replace('\r\n', '\n'), crlf


def encode(text, crlf):
    if crlf:
        text = text.replace('\n', '\r\n')
    return text.encode('latin-1')


def shadow(text):
    """The text with every comment blanked (same length, line breaks kept): tags inside comments are not seen."""
    return re.sub(r'<!--.*?-->', lambda m: re.sub(r'[^\n]', ' ', m.group(0)), text, flags=re.S)


class Entry(object):
    """One <TechInfo> of the file: where its editable parts are."""

    def __init__(self, sh, a, b):
        self.a, self.b = a, b
        e = sh[a:b]
        m = re.search(r'<Type>\s*(\w+)\s*</Type>', e)
        self.type = m.group(1) if m else None
        self.disabled = re.search(r'<bDisable>\s*1\s*</bDisable>', e) is not None
        m = re.search(r'<iGridX>\s*(-?\d+)\s*</iGridX>', e)
        self.x = int(m.group(1)) if m else None
        self.x_span = (a + m.start(1), a + m.end(1)) if m else None
        self.blocks = {}
        for tag in ('OrPreReqs', 'AndPreReqs'):
            found = list(re.finditer(r'^([ \t]*)<%s>[ \t]*\n(.*?)^([ \t]*)</%s>[ \t]*(?:\n|$)' % (tag, tag), e, flags=re.S | re.M))
            if not found:
                # no block at all is fine; a block in any other shape (one line, self-closing) is not ours to edit
                self.blocks[tag] = 'IRREGULAR' if re.search(r'<%s[\s>/]' % tag, e) else None
                continue
            if len(found) > 1 or len(re.findall(r'<%s[\s>/]' % tag, e)) != 1:
                self.blocks[tag] = 'IRREGULAR'
                continue
            m = found[0]
            kids = []
            for k in re.finditer(r'^([ \t]*)<PrereqTech>\s*(\w+)\s*</PrereqTech>', m.group(2), flags=re.M):
                kids.append({'name': k.group(2), 'span': (a + m.start(2) + k.start(2), a + m.start(2) + k.end(2)),
                             'line': (a + m.start(2) + k.start(), None), 'indent': k.group(1)})
            # every non-blank line of the body must be a PrereqTech line
            body_lines = [l for l in m.group(2).split('\n') if l.strip()]
            if len(body_lines) != len(kids):
                self.blocks[tag] = 'IRREGULAR'
                continue
            self.blocks[tag] = {
                'indent': m.group(1), 'kids': kids,
                'start': a + m.start(),                 # first char of the opening line
                'close': a + m.start(3),                # first char of the closing line
                'end': a + m.end(),                     # just behind the closing line (its line break included)
            }

    def names(self, tag):
        b = self.blocks.get(tag)
        if b is None:
            return []
        if b == 'IRREGULAR':
            return None
        return [k['name'] for k in b['kids']]


_PARSED = {}


def entries(text):
    """(comment-blanked text, [Entry]) of a file's text; the last few results are kept (state() asks several times)."""
    hit = _PARSED.get(text)
    if hit is None:
        sh = shadow(text)
        hit = (sh, [Entry(sh, m.start(), m.end()) for m in re.finditer(r'<TechInfo>.*?</TechInfo>', sh, flags=re.S)])
        if len(_PARSED) >= 4:
            _PARSED.clear()
        _PARSED[text] = hit
    return hit


def splice(text, edits):
    """Applies (start, end, replacement) edits in one pass.  Returns (new text, None) or (text, 'overlap ...')."""
    out, pos = [], 0
    for a, b, repl in sorted(edits):
        if a < pos or b < a:
            return text, 'two edits overlap at offset %d' % a
        out.append(text[pos:a])
        out.append(repl)
        pos = b
    out.append(text[pos:])
    return ''.join(out), None


def values(text):
    """type -> (x, or list, and list, disabled) as the file holds them."""
    sh, ents = entries(text)
    return dict((e.type, (e.x, e.names('OrPreReqs'), e.names('AndPreReqs'), e.disabled)) for e in ents)


def matches(text, data, which):
    """List of differences between the file and the old (which=0) or new (which=1) values of the data."""
    vals = values(text)
    out = []
    for t, d in data['techs'].items():
        if t not in vals:
            out.append('%s: not in the file' % t)
            continue
        x, ors, ands, dis = vals[t]
        if dis:
            out.append('%s: is DISABLED in the file' % t)
        if 'x' in d and x != d['x'][which]:
            out.append('%s: iGridX %s, expected %s' % (t, x, d['x'][which]))
        if 'or' in d and ors != d['or'][which]:
            out.append('%s: OrPreReqs %s, expected %s' % (t, ors, d['or'][which]))
        if 'and' in d and ands != d['and'][which]:
            out.append('%s: AndPreReqs %s, expected %s' % (t, ands, d['and'][which]))
    return out


def transform(text, data, src, dst):
    """Rewrites the values `src` (0 old / 1 new) of the data to `dst`.  Returns (new text, problems)."""
    sh, ents = entries(text)
    by_type = {}
    problems = []
    for e in ents:
        if e.type in by_type:
            problems.append('%s occurs twice in the file' % e.type)
        by_type[e.type] = e
    edits = []          # (start, end, replacement)
    for t, d in data['techs'].items():
        e = by_type.get(t)
        if e is None:
            problems.append('%s: not in the file' % t)
            continue
        if e.disabled:
            problems.append('%s: is DISABLED in the file - never touched' % t)
            continue
        if 'x' in d:
            if e.x != d['x'][src]:
                problems.append('%s: iGridX is %s, expected %s' % (t, e.x, d['x'][src]))
            else:
                edits.append((e.x_span[0], e.x_span[1], str(d['x'][dst])))
        for key, tag in (('or', 'OrPreReqs'), ('and', 'AndPreReqs')):
            if key not in d:
                continue
            have = e.names(tag)
            cur, new = d[key][src], d[key][dst]
            if have is None:
                problems.append('%s: its <%s> block has an unexpected shape' % (t, tag))
                continue
            if have != cur:
                problems.append('%s: %s is %s, expected %s' % (t, tag, have, cur))
                continue
            blk = e.blocks[tag]
            n = min(len(cur), len(new))
            for i in range(n):
                if cur[i] != new[i]:
                    a, b = blk['kids'][i]['span']
                    edits.append((a, b, new[i]))
            if len(new) > len(cur):
                extra = new[len(cur):]
                if blk is None:
                    if tag != 'AndPreReqs':
                        problems.append('%s: no <%s> block to add to' % (t, tag))
                        continue
                    orb = e.blocks.get('OrPreReqs')
                    if not isinstance(orb, dict):
                        problems.append('%s: no regular <OrPreReqs> block to put the new <AndPreReqs> behind' % t)
                        continue
                    ind = orb['indent']
                    kid = orb['kids'][0]['indent'] if orb['kids'] else ind + '\t'
                    block = ind + '<AndPreReqs>\n' + ''.join('%s<PrereqTech>%s</PrereqTech>\n' % (kid, x) for x in extra) \
                        + ind + '</AndPreReqs>\n'
                    edits.append((orb['end'], orb['end'], block))
                else:
                    kid = blk['kids'][0]['indent'] if blk['kids'] else blk['indent'] + '\t'
                    edits.append((blk['close'], blk['close'], ''.join('%s<PrereqTech>%s</PrereqTech>\n' % (kid, x) for x in extra)))
            elif len(new) < len(cur):
                # the way back: take out the lines that apply added (always the last ones), or the whole block
                if not new:
                    edits.append((blk['start'], blk['end'], ''))
                else:
                    first = blk['kids'][len(new)]['line'][0]
                    edits.append((first, blk['close'], ''))
    if problems:
        return text, problems
    out, err = splice(text, edits)
    if err:
        return text, [err]
    return out, []


def skeleton(text):
    """The file without what this script may change (grid numbers, prerequisite blocks of enabled entries)."""
    sh, ents = entries(text)
    cuts = []
    for e in ents:
        if e.disabled:
            continue
        if e.x_span:
            cuts.append(e.x_span)
        for tag in ('OrPreReqs', 'AndPreReqs'):
            b = e.blocks.get(tag)
            if isinstance(b, dict):
                cuts.append((b['start'], b['end']))
    out, err = splice(text, [(a, b, '') for a, b in cuts])
    return out if err is None else None


def stray_core_files(folder, own):
    out = []
    for n in sorted(os.listdir(folder)):
        low = n.lower()
        if n != own and (low == 'civ4techinfos.xml' or low.endswith('_civ4techinfos.xml')):
            out.append(n)
    return out


def is_tech_file(name):
    """The loader's name rule: the lower-case name, or the part after its last "_civ4", is civ4techinfos.xml."""
    low = name.lower()
    if low == 'civ4techinfos.xml':
        return True
    i = low.rfind('_civ4')
    return i >= 0 and low[i + 1:] == 'civ4techinfos.xml'


def module_types(root):
    """(set of the tech Types that the module tech files below <root>\\Assets\\Modules define, [those files])."""
    found, files = set(), []
    for base, dirs, names in os.walk(os.path.join(root, 'Assets', 'Modules')):
        for n in sorted(names):
            if not is_tech_file(n):
                continue
            path = os.path.join(base, n)
            files.append(path)
            try:
                sh = shadow(open(path, 'rb').read().decode('latin-1'))
            except OSError:
                continue
            for e in re.findall(r'<TechInfo>.*?</TechInfo>', sh, flags=re.S):
                m = re.search(r'<Type>\s*(\w+)\s*</Type>', e)
                if m:
                    found.add(m.group(1))
    return found, files


def missing_module_techs(root, data):
    """The technologies that the PATCHED core file requires and that neither the core file nor a module tech file
    below <root>\\Assets\\Modules defines.  A core file patched without them is the crash state: every such name
    resolves to -1 and the game dies at start without a message."""
    path = os.path.join(root, REL)
    try:
        core = set(values(decode(open(path, 'rb').read())[0]))
    except OSError:
        core = set()
    wanted = []
    for t, d in data['techs'].items():
        for key in ('or', 'and'):
            for name in d.get(key, [[], []])[1]:
                if name not in core and name not in wanted:
                    wanted.append(name)
    if not wanted:
        return []
    have = module_types(root)[0]
    return [n for n in wanted if n not in have]


def load_data():
    with open(DATA, encoding='utf-8') as f:
        return json.load(f)


# ------------------------------------------------------------------------------------------------ state
def state(root, data):
    """(state word, detail, list of problem lines)."""
    path = os.path.join(root, REL)
    if not os.path.isfile(path):
        return 'damaged', 'the core tech file is missing: %s' % path, []
    stray = stray_core_files(os.path.dirname(path), os.path.basename(path))
    raw = open(path, 'rb').read()
    text, crlf = decode(raw)
    bak = path + BAK
    old_diff = matches(text, data, 0)
    counts = '%d techs move, %d prerequisite lists change' % (
        sum(1 for d in data['techs'].values() if 'x' in d), sum(1 for d in data['techs'].values() for k in ('or', 'and') if k in d))
    if stray:
        return 'damaged', 'stray core file(s) in the folder, the game would load them too: %s' % ', '.join(stray), []
    if not os.path.exists(bak):
        if not old_diff:
            note = '' if sha(raw) == data.get('source_sha256') else '; note: not byte-identical to the file the data was made from'
            return 'unpatched', 'no backup; apply would make it (%s)%s' % (counts, note), []
        if not matches(text, data, 1):
            return 'damaged', 'the file holds the PATCHED values but its backup %s is missing (revert can still try to ' \
                              'undo the edits)' % os.path.basename(bak), []
        return 'damaged', 'no backup, and the file holds neither the original nor the patched values (%d differences)' \
            % len(old_diff), old_diff
    braw = open(bak, 'rb').read()
    btext, bcrlf = decode(braw)
    bdiff = matches(btext, data, 0)
    if bdiff:
        if raw == braw:
            return 'damaged', 'file and backup are identical but do not hold the original values the data expects ' \
                              '(%d differences): the data is stale, run techweave.py emit' % len(bdiff), bdiff
        return 'damaged', 'the backup does not hold the original values the data expects (%d differences)' % len(bdiff), bdiff
    patched, problems = transform(btext, data, 0, 1)
    if problems:
        return 'damaged', 'the backup cannot be patched (%d problems)' % len(problems), problems
    if raw == encode(patched, bcrlf):
        return 'patched and current', '%s; backup present' % counts, []
    if raw == braw:
        return 'unpatched', 'a backup identical to the file exists; apply would patch (%s)' % counts, []
    sk = skeleton(text)
    if sk is not None and sk == skeleton(btext):
        return 'patched but stale', 'the file is a patched form of the backup, but not the current one: run apply', []
    return 'damaged', 'the file differs from its backup in more than grid columns and prerequisite lists (edited by ' \
                      'hand, or replaced by another version of the mod)', []


CODE = {'unpatched': 0, 'patched and current': 0, 'patched but stale': 1, 'damaged': 3}
NO_MODULE = 4       # exit code of check: the core file is patched and the module tech file is not there


def no_module_text(miss):
    return ('%d of the technologies the patched core file requires are defined by NO module tech file below '
            'Assets\\Modules (%s%s): the game would CRASH at start, without a message'
            % (len(miss), ', '.join(miss[:3]), ' ...' if len(miss) > 3 else ''))


def cmd_check(root, data, verbose):
    st, detail, problems = state(root, data)
    miss = missing_module_techs(root, data) if st in ('patched and current', 'patched but stale') else []
    if st == 'patched but stale' and miss:
        # r12-tools 2026-12-01 (review_KT N5): "stale" = the file is ANOTHER patched form of the same original (e.g. the
        # installed round-11 unit). THIS unit's patch is not applied, so its new technologies cannot be missing from
        # anything the game loads now - no alarm; the exit code stays what it was (tools read it)
        print('CIV4TechInfos.xml: %s - %s; this unit\'s patch is NOT applied (the file is another unit\'s patched form, '
              'e.g. the installed one), so the %d new technologies of this unit (%s%s) are not needed by the game now - '
              'IF this patch were applied without its module tech file, the game would crash at start'
              % (st, detail, len(miss), ', '.join(miss[:3]), ' ...' if len(miss) > 3 else ''))
    else:
        print('CIV4TechInfos.xml: %s - %s%s' % (st, detail, ('; BUT %s - install the module tech file or run revert'
                                                             % no_module_text(miss)) if miss else ''))
    if verbose:
        for p in problems[:40]:
            print('    ' + p)
        run = game_running()
        print('    mod root: %s%s' % (root, ' (a real mod folder)' if is_live(root) else ' (a copy: the game is not checked)'))
        print('    Civ4BeyondSword.exe running: %s' % {True: 'YES (apply / revert on a real mod folder would refuse)',
                                                      False: 'no', None: 'unknown'}[run])
        types, files = module_types(root)
        print('    module tech files below Assets\\Modules: %s' % (', '.join(os.path.relpath(f, root) for f in files) or 'none'))
    return max(CODE[st], NO_MODULE if miss else 0)


def write_atomic(path, raw):
    tmp = path + TMP
    with open(tmp, 'wb') as f:
        f.write(raw)
    os.replace(tmp, path)


def cmd_apply(root, data, module_check=True):
    if refuse_if_running(root):
        return 2
    st, detail, problems = state(root, data)
    path = os.path.join(root, REL)
    bak = path + BAK
    if st == 'damaged':
        print('NOT APPLIED: %s' % detail)
        for p in problems[:20]:
            print('    ' + p)
        return 1
    # the module tech file first, then the patch: a patched core file without the new techs is the crash state
    miss = missing_module_techs(root, data) if module_check else []
    if st == 'patched and current':
        print('CIV4TechInfos.xml: already applied (%s)' % detail)
        if miss:
            print('BUT %s' % no_module_text(miss))
            print('    install the module tech file (Horizons_TX_CIV4TechInfos.xml in Assets\\Modules\\Horizons), or run revert')
            return 1
        return 0
    if miss:
        print('NOT APPLIED: %s' % no_module_text(miss))
        print('    install the module tech file first (Horizons_TX_CIV4TechInfos.xml in Assets\\Modules\\Horizons), then apply;')
        print('    --no-module-check applies all the same (only for a copy that no game will load)')
        return 1
    if not os.path.exists(bak):
        shutil.copy2(path, bak)
        note = 'backup %s created' % os.path.basename(bak)
    else:
        note = 'existing backup kept'
    braw = open(bak, 'rb').read()
    btext, bcrlf = decode(braw)
    patched, problems = transform(btext, data, 0, 1)
    if problems:
        print('NOT APPLIED: the backup cannot be patched')
        for p in problems[:20]:
            print('    ' + p)
        return 1
    out = encode(patched, bcrlf)
    write_atomic(path, out)
    if open(path, 'rb').read() != out or matches(decode(out)[0], data, 1):
        print('NOT APPLIED CLEANLY: the written file does not hold the patched values - run check')
        return 1
    print('CIV4TechInfos.xml: patched (%s; %s%s)' % (
        '%d techs moved, %d prerequisite lists changed' % (sum(1 for d in data['techs'].values() if 'x' in d),
                                                           sum(1 for d in data['techs'].values() for k in ('or', 'and') if k in d)),
        note, '; older patch replaced' if st == 'patched but stale' else ''))
    return 0


def cmd_revert(root, data):
    if refuse_if_running(root):
        return 2
    rc = revert(root, data)
    if rc == 0:
        new = set(n for d in data['techs'].values() for key in ('or', 'and') for n in d.get(key, [[], []])[1])
        types, files = module_types(root)
        left = [f for f in files if new & types]
        if left:
            print('    note: a module tech file with the new technologies is still installed (%s): the game loads, the new '
                  'techs sit in the tree and nothing requires them - remove it too' % ', '.join(os.path.relpath(f, root) for f in left))
    return rc


def revert(root, data):
    path = os.path.join(root, REL)
    bak = path + BAK
    if not os.path.isfile(path):
        print('NOT REVERTED: the core tech file is missing: %s' % path)
        return 1
    raw = open(path, 'rb').read()
    if os.path.exists(bak):
        braw = open(bak, 'rb').read()
        if raw == braw:
            print('CIV4TechInfos.xml: nothing to revert (identical to its backup)')
        else:
            st, detail, problems = state(root, data)
            if st == 'damaged':
                print('WARNING: %s' % detail)
                print('         the backup is put back all the same; the damaged file is kept as CIV4TechInfos.xml.hz-damaged')
                shutil.copy2(path, path + '.hz-damaged')
            write_atomic(path, braw)
            print('CIV4TechInfos.xml: the backup is back in place (%d bytes, sha256 %s)' % (len(braw), sha(braw)[:16]))
        if open(path, 'rb').read() == braw:
            os.remove(bak)
            print('    backup identical to the reverted file: removed')
        return 0
    text, crlf = decode(raw)
    if not matches(text, data, 0):
        print('CIV4TechInfos.xml: nothing to revert (unpatched, no backup)')
        return 0
    if matches(text, data, 1):
        print('NOT REVERTED: no backup, and the file does not hold the patched values of this data')
        return 1
    back, problems = transform(text, data, 1, 0)
    out = encode(back, crlf)
    if problems or sha(out) != data.get('source_sha256'):
        print('NOT REVERTED: no backup, and undoing the edits does not give the original the data was made from '
              '(sha256 %s, expected %s)' % (sha(out)[:16], str(data.get('source_sha256'))[:16]))
        for p in problems[:20]:
            print('    ' + p)
        return 1
    write_atomic(path, out)
    print('CIV4TechInfos.xml: edits undone without a backup; the file is the original again (sha256 %s)' % sha(out)[:16])
    return 0


def main(argv):
    args = list(argv)
    root = None
    if '--root' in args:
        i = args.index('--root')
        if i + 1 >= len(args):
            print(__doc__)
            return 2
        root = args[i + 1]
        del args[i:i + 2]
    verbose = '-v' in args
    module_check = '--no-module-check' not in args
    args = [a for a in args if a not in ('-v', '--no-module-check')]
    mode = args[0] if args else 'check'
    if mode not in ('check', 'apply', 'revert') or len(args) > 1:
        print(__doc__)
        return 2
    if root is None:
        root = find_mod(HERE)
        if root is None:
            print('damaged - no mod root found above %s: give it with --root' % HERE if mode == 'check'
                  else 'REFUSED: no mod root found above %s: give it with --root' % HERE)
            return 3 if mode == 'check' else 2
    try:
        data = load_data()
    except Exception as e:
        print('CIV4TechInfos.xml: damaged - the data file %s cannot be read (%s)' % (DATA, e))
        return 3 if mode == 'check' else 1
    if mode == 'check':
        return cmd_check(root, data, verbose)
    if mode == 'apply':
        return cmd_apply(root, data, module_check)
    return cmd_revert(root, data)


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
