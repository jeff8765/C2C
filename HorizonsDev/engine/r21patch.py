# -*- coding: ascii -*-
"""Shared machinery of the round-16-follow-up engine patch script apply_patches21.py (a copy of r20patch.py, itself a copy of r18patch.py, itself a copy of r17patch.py, itself round 13's content/r13/engine/r16patch.py;
only the marker differs: "Horizons r21 <id>").

An ITEM is (id, title, [edit, ...]); an EDIT is a dict:
    file    source file name (in Sources)
    what    short name for the report
    anchor  list of source lines (compared with all white space collapsed) that must occur exactly once
            (inside the function whose head line starts with `func`, when given)
    mode    'before' (insert above the anchor), 'after' (insert below it) or 'replace' (replace the anchor lines)
    text    the new lines; four leading spaces = one tab (see tabs())
    func    optional: start of the head line of the function to search in (the function ends at the first line
            that starts with '}')
Every inserted block carries the item's marker ("Horizons r15 <item id>"), which is how --check knows an item is
applied.  An item is applied whole or not at all: if any anchor of a selected item is missing or ambiguous, nothing
is written (the source is in a state the script does not know).  Applying twice is refused per item ("applied already").

Common command line:
    --src=<copy>\\Sources     the tree to patch (required)
    --check                   report only
    --only=P1,P3              only these items          --skip=P7    all but these
    --list                    list the items
"""
import io, os, sys


def tabs(text):
    out = []
    for line in text.split('\n'):
        n = 0
        while line.startswith('    ', n * 4):
            n += 1
        out.append('\t' * n + line[n * 4:])
    return out


def norm(line):
    return ' '.join(line.split())


def func_range(lines, head):
    hits = [k for k, l in enumerate(lines) if l.startswith(head)]
    if len(hits) != 1:
        raise ValueError('function head %r found %d times' % (head, len(hits)))
    end = hits[0]
    while end < len(lines) and not lines[end].startswith('}'):
        end += 1
    return hits[0], end


def find_anchor(lines, anchor, start, end):
    want = [norm(a) for a in anchor]
    n = len(want)
    end = min(end, len(lines))
    hits = []
    for k in range(start, end - n + 1):
        if norm(lines[k]) != want[0]:
            continue
        if all(norm(lines[k + j]) == want[j] for j in range(1, n)):
            hits.append(k)
    return hits


def marker(item_id):
    return 'Horizons r21 %s' % item_id


def apply_items(items, argv, script_name, requires=None):
    """requires: optional function(src) -> list of problems (for scripts that build on another script)."""
    check = '--check' in argv
    src = None
    only = skip = None
    for a in argv[1:]:
        if a.startswith('--src='):
            src = a[6:]
        elif a.startswith('--only='):
            only = set(x.strip() for x in a[7:].split(',') if x.strip())
        elif a.startswith('--skip='):
            skip = set(x.strip() for x in a[7:].split(',') if x.strip())
    if '--list' in argv:
        for iid, title, edits in items:
            print('%-4s %s (%d edits)' % (iid, title, len(edits)))
        return 0
    if not src:
        raise SystemExit('usage: python %s --src=<copy>\\Sources [--check] [--only=..|--skip=..] [--list]' % script_name)
    ids = [i[0] for i in items]
    for s in (only or set()) | (skip or set()):
        if s not in ids:
            raise SystemExit('!!! unknown item %s (items: %s)' % (s, ', '.join(ids)))
    selected = [it for it in items if (only is None or it[0] in only) and (skip is None or it[0] not in skip)]
    if requires:
        probs = requires(src)
        if probs:
            for p in probs:
                print('!!! REQUIRES: %s' % p)
            raise SystemExit('!!! NOT APPLICABLE: a required earlier script is missing - nothing written')

    files = {}

    def load(name):
        if name not in files:
            path = os.path.join(src, name)
            raw = io.open(path, encoding='latin-1', newline='').read()
            nl = '\r\n' if '\r\n' in raw else '\n'
            files[name] = [path, nl, raw.split(nl), False]
        return files[name]

    report = []
    bad = []
    for iid, title, edits in selected:
        mk = marker(iid)
        names = sorted(set(e['file'] for e in edits))
        present = [n for n in names if any(mk in l for l in load(n)[2])]
        if present and len(present) == len(names):
            report.append('applied already : %s %s' % (iid, title))
            continue
        if present:
            bad.append('%s: marker found in %s but not in %s (unknown state)' % (iid, ', '.join(present), ', '.join(n for n in names if n not in present)))
            continue
        # apply in memory, per edit; work on a copy of the line lists so that a failing item leaves nothing behind
        backup = dict((n, list(load(n)[2])) for n in names)
        err = None
        for e in edits:
            entry = load(e['file'])
            lines = entry[2]
            try:
                if e.get('func'):
                    s, t = func_range(lines, e['func'])
                else:
                    s, t = 0, len(lines)
                hits = find_anchor(lines, e['anchor'], s, t + 1)
                if len(hits) != 1:
                    raise ValueError('anchor found %d times' % len(hits))
                k = hits[0]
                new = tabs(e['text'])
                if not any(mk in l for l in new):
                    raise ValueError('internal: new text of %s carries no marker' % e['what'])
                if e['mode'] == 'before':
                    lines[k:k] = new
                elif e['mode'] == 'after':
                    k2 = k + len(e['anchor'])
                    lines[k2:k2] = new
                elif e['mode'] == 'replace':
                    lines[k:k + len(e['anchor'])] = new
                else:
                    raise ValueError('bad mode %r' % e['mode'])
            except ValueError as ex:
                err = '%s (%s, %s): %s' % (iid, e['file'], e['what'], ex)
                break
        if err:
            for n in names:
                files[n][2] = backup[n]
            bad.append(err)
            continue
        for n in names:
            files[n][3] = True
        report.append('%s : %s %s (%d edits in %s)' % ('applicable     ' if check else 'applied        ', iid, title, len(edits), ', '.join(names)))
    for line in report:
        print(line)
    if bad:
        for b in bad:
            print('!!! NOT APPLICABLE: %s' % b)
        print('%d item(s) not applicable - nothing written' % len(bad))
        return 1
    if not check:
        for name, (path, nl, lines, dirty) in sorted(files.items()):
            if dirty:
                io.open(path, 'w', encoding='latin-1', newline='').write(nl.join(lines))
    return 0
