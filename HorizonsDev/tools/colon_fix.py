# -*- coding: ascii -*-
"""Decision 35 (content/r13/DECISIONS_R13.md, 2026-12-05): names of rounds 1-12 that the engine cuts at a colon.

The engine reads every <Description> / <ShortDescription> / <Adjective> through CvInfoBase::getDescription ->
getObjectText (engine/c2c/Sources/CvInfos.cpp 116-125), which splits a text into forms at ':' - event option buttons
(CvDLLButtonPopup.cpp 2361/2366), vote names (CvGame.cpp 9276/9316) and concept titles show only the part before the
first colon. Colons inside markup ([PARAGRAPH:1], [NUM1:a:b]) are left alone (the core's quest events carry them).

    python tools/colon_fix.py plan           the table tools/colon_fix_table.tsv from the game AS INSTALLED (rounds 1-12,
                                             read only): every such name, its staged source, old text, new text
    python tools/colon_fix.py apply          rewrite the staged sources (staged GameText of the batch; for the two
                                             batches the assembly regenerates, OG and KX, also the generator's title
                                             literal in tools/gen_og.py / tools/gen_kx.py); manifest
                                             tools/colon_fix_manifest.json with old and new text per key and the
                                             sha1 of every file before and after
    python tools/colon_fix.py apply --undo   put every old text back (verified against the manifest)
    python tools/colon_fix.py status         per row: old / new in the staged source, in final/ and in the game
    python tools/colon_fix.py scan <root> [<root> ...]
                                             the general check over any staged batch folders, final/ or a game copy
                                             (a root holding Modules/ + XML/GameText, or Assets/ ...): every name text
                                             with a colon outside markup; exit 1 when there is one

Text only: no key, Type or number changes (saves are not affected). ": " becomes " - " outside markup; a row of HAND
is reworded by hand (a plain dash would read badly). Other language rows of the same <TEXT> get the plain rule.
test_stage.py stage code CF (tools/test_stage.py) applies the same table to the GAME's installed text files for a
test (originals kept, put back by "remove").
"""
import glob, hashlib, io, json, os, re, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
S = os.path.dirname(HERE)
MOD = os.environ.get('HZ_MOD_ROOT') or os.path.dirname(S)
TABLE = os.path.join(HERE, 'colon_fix_table.tsv')
MANIFEST = os.path.join(HERE, 'colon_fix_manifest.json')
NAME_TAGS = ('Description', 'ShortDescription', 'Adjective')
R13_CODES = ('DT', 'DM', 'FD', 'YA', 'DX', 'NC')
TEXT_REL = ('XML', 'GameText', 'Modules', 'Horizons')

# by hand: a plain dash would give two dashes in one title
HAND = {
    'TXT_KEY_CONCEPT_HZ_WORLDWRIGHT_WORLDS': 'Worldwright 8 - New worlds (Mars, the Moon, Venus)',
    'TXT_KEY_CONCEPT_HZ_WORLDWRIGHT_SETTINGS': 'Worldwright 10 - Settings, caps and automation',
    'TXT_KEY_CONCEPT_HZ_ORBITAL_DISTRICTS': 'Orbital 3 - Districts (People Are the Resource)',
}
# batches whose text the assembly REGENERATES (tools/assemble.py ASM_WRITERS): the generator's literal changes too,
# else the next assembly writes the colon back. key -> (generator, old literal, new literal)
GEN = {
    'TXT_KEY_CONCEPT_HZ_WORLDWRIGHT_WORLDS': ('tools/gen_kx.py', "'New worlds: Mars, the Moon, Venus'",
                                              "'New worlds (Mars, the Moon, Venus)'"),
    'TXT_KEY_CONCEPT_HZ_WORLDWRIGHT_SETTINGS': ('tools/gen_kx.py', "'Settings: caps and automation'",
                                                "'Settings, caps and automation'"),
    'TXT_KEY_CONCEPT_HZ_ORBITAL_DISTRICTS': ('tools/gen_og.py', "'Orbital 3 - Districts: People Are the Resource'",
                                             "'Orbital 3 - Districts (People Are the Resource)'"),
}
# pages the assembly regenerates that QUOTE the names (not names themselves): they change with them, word for word
# (proof tools/r13proof/colon_diff.py checks each is its old text with every old name -> new). tools/gen_sg.py: the
# races page quotes the SR quest texts (its chapter lines cut "(1 of 6):" or "(1 of 6) -" alike); tools/gen_kx.py: the
# overview lists the page titles. (tools/gen_ag.py's survey line cuts the AY option at ':' or ' - ': unchanged.)
QUOTES = ('TXT_KEY_CONCEPT_HZ_EPICS_RACES_PEDIA', 'TXT_KEY_CONCEPT_HZ_WORLDWRIGHT_OVERVIEW_PEDIA')
COLS = ('key', 'batch', 'file', 'how', 'old', 'new')


def die(msg):
    raise SystemExit('colon_fix: ' + msg)


def sha1b(b):
    return hashlib.sha1(b).hexdigest()


def sha1(p):
    return sha1b(open(p, 'rb').read()) if os.path.isfile(p) else None


def bare(s):
    """the text without its markup tags"""
    return re.sub(r'\[[^\]]*\]', '', s)


def has_colon(s):
    return ':' in bare(s)


def auto(s):
    """': ' -> ' - ' outside markup tags; a colon outside markup without a following space stops the run."""
    out, depth = [], 0
    i = 0
    while i < len(s):
        c = s[i]
        if c == '[':
            depth += 1
        elif c == ']' and depth:
            depth -= 1
        if c == ':' and not depth:
            if s[i + 1:i + 2] != ' ':
                die('a colon without a space after it outside markup - reword it in HAND: %r' % s[max(0, i - 30):i + 30])
            out.append(' -')
            i += 1
            continue
        out.append(c)
        i += 1
    return ''.join(out)


TEXT_RE = re.compile(r'<TEXT>(.*?)</TEXT>', re.S)


def text_blocks(s):
    """{key: (start, end, body)} of the <TEXT> blocks of a GameText file decoded as latin-1"""
    out = {}
    for m in TEXT_RE.finditer(s):
        k = re.search(r'<Tag>\s*(\w+)\s*</Tag>', m.group(1))
        if k:
            out[k.group(1)] = (m.start(1), m.end(1), m.group(1))
    return out


def english(body):
    m = re.search(r'<English>(.*?)</English>', body, re.S)
    return m.group(1) if m else None


def name_keys(modules_dir, skip_r13=True):
    """[(key, kind, Type, module file)] of every name tag of the module files of one folder"""
    import xml.etree.ElementTree as ET
    ln = lambda e: e.tag.split('}')[-1]
    out = []
    for f in sorted(glob.glob(os.path.join(modules_dir, '*.xml'))):
        b = os.path.basename(f)
        if skip_r13 and re.search(r'_(%s)_' % '|'.join(R13_CODES), b):
            continue
        try:
            root = ET.parse(f).getroot()
        except Exception as e:
            die('%s does not parse: %s' % (f, e))
        for lst in root:
            for e in lst:
                kind = ln(e)
                if kind == 'HintInfo':          # hints are read with getText (CvGameTextMgr.cpp 31361): not cut
                    continue
                t = next((c.text for c in e if ln(c) == 'Type'), '?')
                for c in e:
                    if ln(c) in NAME_TAGS:
                        out.append(((c.text or '').strip(), kind, t, b))
    return out


def texts_of(dirs):
    """{key: (file, english)} of every GameText file under dirs (later dirs win)"""
    out = {}
    for d in dirs:
        for f in sorted(glob.glob(os.path.join(d, '**', '*.xml'), recursive=True)):
            if 'gametext' not in os.path.basename(f).lower():
                continue
            s = open(f, 'rb').read().decode('latin-1')
            for k, (a, z, body) in text_blocks(s).items():
                en = english(body)
                if en is not None:
                    out[k] = (f, en)
    return out


# ------------------------------------------------------------------------------------------------ table
def read_table():
    if not os.path.isfile(TABLE):
        die('no table %s - run "plan" first' % TABLE)
    rows = []
    with io.open(TABLE, encoding='ascii', newline='') as f:
        head = f.readline().rstrip('\r\n').split('\t')
        if tuple(head) != COLS:
            die('%s: unexpected header %s' % (TABLE, head))
        for line in f:
            v = line.rstrip('\r\n').split('\t')
            if len(v) == len(COLS):
                rows.append(dict(zip(COLS, v)))
    return rows


def plan():
    if os.path.isfile(MANIFEST) and json.load(open(MANIFEST)).get('state') == 'applied':
        die('the fix is applied (tools/colon_fix_manifest.json) - "apply --undo" first; the table is kept as it is')
    A = os.path.join(MOD, 'Assets')
    keys = name_keys(os.path.join(A, 'Modules', 'Horizons'))
    tx = texts_of([os.path.join(A, *TEXT_REL)])
    rows, seen = [], set()
    for key, kind, t, mf in keys:
        if key in seen or key not in tx or not has_colon(tx[key][1]):
            continue
        seen.add(key)
        live_file = os.path.basename(tx[key][0])
        m = re.match(r'Horizons_([A-Z0-9]+)_', live_file)
        if not m:
            die('%s: text file %s names no batch' % (key, live_file))
        b = m.group(1)
        src = os.path.join(S, 'staging', b, *TEXT_REL + (live_file,))
        if not os.path.isfile(src):
            die('%s: no staged source %s' % (key, src))
        old = tx[key][1]
        new = HAND.get(key) or auto(old)
        if has_colon(new):
            die('%s: the new text still has a colon: %r' % (key, new))
        for ch in ('\t', '\n', '\r'):
            if ch in old:
                die('%s: the text holds a tab or line break - the table cannot carry it' % key)
        rows.append({'key': key, 'batch': b, 'file': '/'.join(('staging', b) + TEXT_REL + (live_file,)),
                     'how': 'hand' if key in HAND else 'auto', 'old': old, 'new': new})
    with io.open(TABLE, 'w', encoding='ascii', newline='') as f:
        f.write('\t'.join(COLS) + '\r\n')
        for r in rows:
            f.write('\t'.join(r[c] for c in COLS) + '\r\n')
    by = {}
    for r in rows:
        by[r['batch']] = by.get(r['batch'], 0) + 1
    print('plan: %d names with a colon in the game as installed (rounds 1-12), %d by hand; batches %s'
          % (len(rows), sum(1 for r in rows if r['how'] == 'hand'),
             ', '.join('%s %d' % kv for kv in sorted(by.items(), key=lambda kv: -kv[1]))))
    print('table: %s' % os.path.relpath(TABLE, S))
    return rows


# ------------------------------------------------------------------------------------------------ rewriting
def rewrite_text(data, rows, direction):
    """bytes of one GameText file with every row's English (and other language rows, plain rule) changed old -> new
    (direction 'new') or new -> old ('old'). -> (bytes, n changed); dies when a row's text is neither."""
    s = data.decode('latin-1')
    blocks = text_blocks(s)
    edits = []
    for r in rows:
        if r['key'] not in blocks:
            die('%s: no <TEXT> block in the file' % r['key'])
        a, z, body = blocks[r['key']]
        want_from, want_to = (r['old'], r['new']) if direction == 'new' else (r['new'], r['old'])
        en = english(body)
        if en == want_to:
            continue
        if en != want_from:
            die('%s: the English text is neither the old nor the new one: %r' % (r['key'], en[:120]))
        nb = body.replace('<English>%s</English>' % want_from, '<English>%s</English>' % want_to, 1)
        for m in list(re.finditer(r'<(\w+)>(.*?)</\1>', nb, re.S)):          # other languages: the plain rule
            lang, val = m.group(1), m.group(2)
            if lang in ('Tag', 'English') or '<' in val:
                continue
            if direction == 'new' and has_colon(val):
                nb = nb.replace('<%s>%s</%s>' % (lang, val, lang), '<%s>%s</%s>' % (lang, auto(val), lang), 1)
        edits.append((a, z, nb))
    for a, z, nb in sorted(edits, reverse=True):
        s = s[:a] + nb + s[z:]
    return s.encode('latin-1'), len(edits)


def rewrite_gen(data, key, direction):
    gen, old, new = GEN[key]
    s = data.decode('latin-1')
    a, b = (old, new) if direction == 'new' else (new, old)
    if s.count(b) == 1 and s.count(a) == 0:
        return data, 0
    if s.count(a) != 1:
        die('%s: %s holds the literal %s %d times (expected once)' % (key, gen, a, s.count(a)))
    return s.replace(a, b).encode('latin-1'), 1


def write_exact(p, data):
    tmp = p + '.cf-tmp'
    with open(tmp, 'wb') as f:
        f.write(data)
    if sha1(tmp) != sha1b(data):
        os.remove(tmp)
        die('write failed: %s' % p)
    os.replace(tmp, p)


def apply(undo=False):
    rows = read_table()
    direction = 'old' if undo else 'new'
    man = json.load(open(MANIFEST)) if os.path.isfile(MANIFEST) else None
    if undo and not man:
        die('no manifest - nothing to undo')
    if not undo and man and man.get('state') == 'applied':
        print('apply: already applied (%s) - checking' % man.get('applied'))
    files = {}
    for r in rows:
        files.setdefault(os.path.join(S, *r['file'].split('/')), []).append(r)
    plan_ = []
    for p, rs in sorted(files.items()):
        data = open(p, 'rb').read()
        nd, n = rewrite_text(data, rs, direction)
        plan_.append((p, data, nd, n))
    for key in sorted(set(r['key'] for r in rows) & set(GEN)):
        p = os.path.join(S, *GEN[key][0].split('/'))
        prev = [x for x in plan_ if x[0] == p]
        data = prev[0][2] if prev else open(p, 'rb').read()
        nd, n = rewrite_gen(data, key, direction)
        if prev:
            i = plan_.index(prev[0])
            plan_[i] = (p, prev[0][1], nd, prev[0][3] + n)
        else:
            plan_.append((p, data, nd, n))
    if undo:
        for p, data, nd, n in plan_:
            want = man['files'].get(os.path.relpath(p, S).replace(os.sep, '/'), {}).get('sha1_before')
            if want and sha1b(nd) != want:
                die('undo of %s would not give the bytes from before the fix (sha1 %s, manifest %s) - the file changed '
                    'otherwise since; nothing was changed' % (p, sha1b(nd)[:12], want[:12]))
    for p, data, nd, n in plan_:          # backups before the first write (tools rule: .bak_r13 before a first edit)
        if n and p.endswith('.py') and not os.path.isfile(p + '.bak_r13'):
            open(p + '.bak_r13', 'wb').write(data)
    changed = 0
    for p, data, nd, n in plan_:
        if nd != data:
            write_exact(p, nd)
            changed += 1
    if undo:
        man['state'] = 'undone'
        man['undone'] = time.strftime('%Y-%m-%d %H:%M:%S')
    else:
        files_ = (man or {}).get('files', {})
        for p, data, nd, n in plan_:
            r_ = os.path.relpath(p, S).replace(os.sep, '/')
            if r_ not in files_:
                files_[r_] = {'sha1_before': sha1b(data)}
            files_[r_]['sha1_after'] = sha1b(nd)
        man = {'state': 'applied', 'applied': time.strftime('%Y-%m-%d %H:%M:%S'), 'table': os.path.relpath(TABLE, S),
               'files': files_, 'rows': [dict((c, r[c]) for c in COLS) for r in rows],
               'generators': dict((k, list(v)) for k, v in GEN.items() if k in set(r['key'] for r in rows))}
    with open(MANIFEST + '.tmp', 'w', encoding='ascii') as f:
        json.dump(man, f, indent=1)
    os.replace(MANIFEST + '.tmp', MANIFEST)
    print('%s: %d rows, %d files written (%s), manifest %s' % ('undo' if undo else 'apply', len(rows), changed,
          ', '.join(os.path.relpath(p, S) for p, d, nd, n in plan_ if nd != d) or 'none', os.path.relpath(MANIFEST, S)))


# ------------------------------------------------------------------------------------------------ the game's own files
def live_rewrite(text_dir, direction='new'):
    """{path: (old bytes, new bytes, n)} for the installed GameText files of text_dir (test_stage.py stage CF). Dies when
    a row's text in the game is neither old nor new."""
    rows = read_table()
    files = {}
    for r in rows:
        files.setdefault(os.path.join(text_dir, r['file'].split('/')[-1]), []).append(r)
    out = {}
    for p, rs in sorted(files.items()):
        if not os.path.isfile(p):
            die('%s is not in the game' % p)
        data = open(p, 'rb').read()
        nd, n = rewrite_text(data, rs, direction)
        out[p] = (data, nd, n)
    return out


def state_in(text_dir, rows):
    tx = texts_of([text_dir])
    n_old = sum(1 for r in rows if tx.get(r['key'], (0, None))[1] == r['old'])
    n_new = sum(1 for r in rows if tx.get(r['key'], (0, None))[1] == r['new'])
    return n_old, n_new


def status():
    rows = read_table()
    man = json.load(open(MANIFEST)) if os.path.isfile(MANIFEST) else {}
    print('table: %d rows (%d by hand); manifest: %s' % (len(rows), sum(1 for r in rows if r['how'] == 'hand'),
                                                       man.get('state', 'none')))
    st = {}
    for r in rows:
        p = os.path.join(S, *r['file'].split('/'))
        st.setdefault(p, []).append(r)
    n_old = n_new = 0
    for p, rs in st.items():
        o, n = state_in(os.path.dirname(p), rs)
        n_old += o
        n_new += n
    print('  staged sources: %d old, %d new' % (n_old, n_new))
    for key, (gen, old, new) in sorted(GEN.items()):
        s = open(os.path.join(S, *gen.split('/')), 'rb').read().decode('latin-1')
        print('  %s: %s' % (gen, 'new' if new in s else ('old' if old in s else 'NEITHER')) + ' (%s)' % key)
    for label, d in (('final/', os.path.join(os.environ.get('HZ_FINAL_ROOT') or os.path.join(S, 'final'), 'Assets', *TEXT_REL)),
                     ('the game', os.path.join(MOD, 'Assets', *TEXT_REL))):
        if os.path.isdir(d):
            o, n = state_in(d, rows)
            print('  %s: %d old, %d new' % (label, o, n))


# ------------------------------------------------------------------------------------------------ the general check
def scan(roots):
    """every name text with a colon outside markup under the given roots (each: a staged batch folder, a final/ or a
    game copy). -> [(root, key, kind, Type, text)]"""
    hits = []
    for root in roots:
        root = os.path.abspath(root)
        base = os.path.join(root, 'Assets') if os.path.isdir(os.path.join(root, 'Assets', 'Modules')) else root
        mods = [d for d in (os.path.join(base, 'Modules', 'Horizons'), os.path.join(base, 'Modules')) if os.path.isdir(d)]
        if not mods:
            continue
        tx = texts_of([os.path.join(base, 'XML', 'GameText')] + [os.path.join(S, 'staging', b, 'XML', 'GameText')
                                                                    for b in os.listdir(os.path.join(S, 'staging'))
                                                                    if os.path.basename(root) == b])
        for key, kind, t, mf in name_keys(mods[0], skip_r13=False):
            en = tx.get(key, (None, key if not key.startswith('TXT_KEY') else ''))[1]
            if has_colon(en):
                hits.append((root, key, kind, t, en))
    return hits


def main(argv):
    if not argv or argv[0] not in ('plan', 'apply', 'status', 'scan'):
        raise SystemExit(__doc__)
    if argv[0] == 'plan':
        plan()
    elif argv[0] == 'apply':
        apply(undo='--undo' in argv)
    elif argv[0] == 'status':
        status()
    else:
        roots = [a for a in argv[1:] if not a.startswith('--')]
        if not roots:
            roots = [os.path.join(S, 'staging', b) for b in sorted(os.listdir(os.path.join(S, 'staging')))]
        hits = scan(roots)
        for root, key, kind, t, en in hits:
            print('COLON %s [%s %s] %s: %s' % (os.path.basename(root), kind, t, key, bare(en)[:100]))
        print('scan: %d roots, %d name texts with a colon outside markup' % (len(roots), len(hits)))
        return 1 if hits else 0
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
