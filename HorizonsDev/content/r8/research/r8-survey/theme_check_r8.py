# -*- coding: utf-8 -*-
"""Checks candidate round-8 themes against names_existing_r8.tsv.

    python theme_check_r8.py [themes file]     (default: themes_r8.tsv beside this script)

themes file columns: id  theme  era  kinds  keywords (comma separated, matched as whole-word, case-insensitive
substrings of live names)  examples (semicolon separated proposed names)
Output (stdout and theme_check_r8.txt): per theme, the number of LIVE names (not dead / not loaded) of the content kinds
that contain a keyword, up to 8 of them, and every proposed example that is already a name in the game (any kind,
dead or alive, loaded or not: a name collision).
"""
import collections
import io
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
R8 = os.path.dirname(os.path.dirname(HERE))
KINDS = set(['building', 'unit', 'civic', 'project', 'bonus', 'tech', 'improvement', 'promotion', 'specialist',
             'eventtrigger', 'feature', 'corporation', 'heritage', 'route'])


def main(argv):
    path = argv[0] if argv else os.path.join(HERE, 'themes_r8.tsv')
    names = []
    allnames = collections.defaultdict(list)
    with io.open(os.path.join(R8, 'names_existing_r8.tsv'), encoding='utf-8') as f:
        hdr = f.readline().rstrip('\n').split('\t')
        for line in f:
            r = dict(zip(hdr, line.rstrip('\n').split('\t')))
            allnames[r['name'].lower()].append('%s:%s' % (r['kind'], r['type']))
            if r['kind'] in KINDS and not r['dead'] and len(r['name']) <= 50:
                names.append(r)
    out = []
    with io.open(path, encoding='utf-8') as f:
        f.readline()
        for line in f:
            if not line.strip() or line.startswith('#'):
                continue
            p = line.rstrip('\n').split('\t')
            while len(p) < 6:
                p.append('')
            tid, theme, era, kinds, kw, ex = p[:6]
            kws = [k.strip() for k in kw.split(',') if k.strip()]
            hits = []
            for r in names:
                n = r['name']
                for k in kws:
                    if re.search(r'\b' + re.escape(k) + r'\b', n, re.I):
                        hits.append('%s (%s%s)' % (n, r['kind'], ('/' + r['hz_batch']) if r['hz_batch'] else ''))
                        break
            exs = [e.strip() for e in ex.split(';') if e.strip()]
            taken = ['%s = %s' % (e, ','.join(allnames[e.lower()][:2])) for e in exs if e.lower() in allnames]
            uniq = sorted(set(hits))
            out.append('%s\t%s\t[%s | %s]\thits %d: %s%s\n    TAKEN: %s' % (
                tid, theme, era, kinds, len(uniq), '; '.join(uniq[:30]), ' ...' if len(uniq) > 30 else '',
                '; '.join(taken) or '-'))
    text = '\n'.join(out)
    outname = 'theme_check_r8.txt' if not argv else 'check_' + os.path.splitext(os.path.basename(path))[0] + '.txt'
    with io.open(os.path.join(HERE, outname), 'w', encoding='utf-8') as f:
        f.write(text + '\n')
    sys.stdout.buffer.write((text + '\n').encode('utf-8'))


if __name__ == '__main__':
    main(sys.argv[1:])
