# -*- coding: ascii -*-
"""Decision 35 proof: what the colon fix changes, file by file and text value by text value.

    python colon_diff.py <tree A> <tree B> [--only-text-files]

A and B: two assembled finals (HZ_FINAL_ROOT of assemble.py without and with "colon_fix.py apply"), or a final and a
game copy (the Assets folders are compared). Every file that differs is listed; a GameText file is compared per
<TEXT> block: the keys whose block differs, each checked against tools/colon_fix_table.tsv (old in A, new in B).
--only-text-files: compare only the GameText files the table names (A = the game, B = a final).
Exit 0 when exactly the table's keys changed, old -> new, and nothing else; 1 otherwise.
"""
import hashlib, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import colon_fix as CF


def tree(root):
    base = os.path.join(root, 'Assets') if os.path.isdir(os.path.join(root, 'Assets')) else root
    out = {}
    for d, _, fs in os.walk(base):
        for f in fs:
            p = os.path.join(d, f)
            out[os.path.relpath(p, base).replace('\\', '/').lower()] = p
    return out


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def quoted(text, rows):
    """text with every quoted old name (or its part before / after [PARAGRAPH:1]) and every generator literal replaced
    by the new one"""
    pairs = []
    for r in rows:
        o, n = r['old'].split('[PARAGRAPH:1]'), r['new'].split('[PARAGRAPH:1]')
        pairs += [(x, y) for x, y in zip(o, n) if x != y]
        if r['key'] in CF.GEN:
            g = CF.GEN[r['key']]
            pairs.append((g[1].strip("'"), g[2].strip("'")))
    for x, y in sorted(set(pairs), key=lambda p: -len(p[0])):
        text = text.replace(x, y)
    return text


def main(a, b, only_text):
    rows = dict((r['key'], r) for r in CF.read_table())
    files = set(r['file'].split('/')[-1].lower() for r in rows.values())
    A, B = tree(a), tree(b)
    if only_text:
        A = dict((k, v) for k, v in A.items() if k.split('/')[-1] in files)
        B = dict((k, v) for k, v in B.items() if k.split('/')[-1] in files)
    bad = []
    added = sorted(set(B) - set(A))
    removed = sorted(set(A) - set(B))
    for k in added:
        bad.append('only in B: %s' % k)
    for k in removed:
        bad.append('only in A: %s' % k)
    seen = {}
    quotes = []
    n_files = 0
    for k in sorted(set(A) & set(B)):
        if os.path.getsize(A[k]) == os.path.getsize(B[k]) and sha(A[k]) == sha(B[k]):
            continue
        n_files += 1
        if k.split('/')[-1] not in files and 'gametext' not in k.split('/')[-1]:
            bad.append('changed, not a text file: %s' % k)
            continue
        sa = open(A[k], 'rb').read().decode('latin-1')
        sb = open(B[k], 'rb').read().decode('latin-1')
        ba, bb = CF.text_blocks(sa), CF.text_blocks(sb)
        if set(ba) != set(bb):
            bad.append('%s: other keys (%d / %d)' % (k, len(ba), len(bb)))
        for key in sorted(set(ba) & set(bb)):
            if ba[key][2] == bb[key][2]:
                continue
            r = rows.get(key)
            ea, eb = CF.english(ba[key][2]), CF.english(bb[key][2])
            if not r and key in CF.QUOTES and quoted(ea, list(rows.values())) == eb:
                quotes.append(key)
            elif not r:
                bad.append('%s: %s changed, not in the table' % (k, key))
            elif ea != r['old'] or eb != r['new']:
                bad.append('%s: %s is not old -> new of the table' % (k, key))
            elif ba[key][2].replace('<English>%s</English>' % ea, '') != bb[key][2].replace('<English>%s</English>' % eb, ''):
                bad.append('%s: %s changed outside its English text' % (k, key))
            if r:
                seen[key] = k
        # outside the <TEXT> blocks: byte-equal
        strip = lambda s, bl: ''.join(s[a_:z] for (a_, z) in zip([0] + [x[1] for x in sorted(bl.values())],
                                                                  [x[0] for x in sorted(bl.values())] + [len(s)]))
        if strip(sa, ba) != strip(sb, bb):
            bad.append('%s: changed outside the <TEXT> blocks' % k)
    missing = sorted(set(rows) - set(seen))
    print('files compared: %d in A, %d in B; %d differ' % (len(A), len(B), n_files))
    print('text values changed old -> new (table): %d of %d; files: %d' % (len(seen), len(rows), len(set(seen.values()))))
    for q in quotes:
        print('  quotes the new names (colon_fix.QUOTES, verified: the old text with every old name -> new): %s' % q)
    for m in missing:
        print('  NOT CHANGED: %s' % m)
    for x in bad:
        print('  OTHER: %s' % x)
    ok = not bad and not missing
    print('RESULT: %s' % ('exactly the %d table values changed%s, nothing else' % (
        len(rows), ' + %d page(s) quoting them' % len(quotes) if quotes else '') if ok else 'DIFFERENT'))
    return 0 if ok else 1


if __name__ == '__main__':
    args = [x for x in sys.argv[1:] if not x.startswith('--')]
    sys.exit(main(args[0], args[1], '--only-text-files' in sys.argv))
