# -*- coding: utf-8 -*-
"""Round 10: the publish plan against the live artifact's listing (publish_plan.py's rules, one call, nothing removed).

    python publish_plan_r10.py [listing] [page variant]
        default: target_VpwSQ_files_v2.txt (https://claude.ai/artifact/VpwSQRfwRrvruXjEsBQML6, listed 2026-11-17) and
                 horizons-catalogue.installed.html

Writes publish\\call_r10.json: {"url", "file_path" (the page), "root" (site\\), "files": {published path: path under root}}
with only the files that are new or changed against the listing (same path and byte count = unchanged; the listing gives no
hash, published.sha256 does: check_r10.py compares the bytes), and publish\\summary_r10.txt."""
import io, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.join(HERE, 'site')
URL = 'https://claude.ai/artifact/VpwSQRfwRrvruXjEsBQML6'
listing = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'target_VpwSQ_files_v2.txt')
page = os.path.join(HERE, sys.argv[2] if len(sys.argv) > 2 else 'horizons-catalogue.installed.html')
pub = {}
for line in io.open(listing, encoding='utf-8'):
    if line.startswith('#') or not line.strip(): continue
    p, n = line.rstrip('\n').split('\t'); pub[p] = int(n)
need = json.load(open(os.path.join(HERE, 'files.json')))
send = {}; rows = []
for f in need:
    p = os.path.join(SITE, *f.split('/'))
    if not os.path.exists(p): raise SystemExit('the page needs %s, which is not under site\\ (run build_images.py)' % f)
    n = os.path.getsize(p)
    if n > 15 * 10 ** 6: raise SystemExit('%s is over 15 MB' % f)
    st = 'new' if f not in pub else ('unchanged' if pub[f] == n else 'changed')
    rows.append((f, n, st))
    if st != 'unchanged': send[f] = f
gone = sorted(p for p in pub if p != 'index.html' and p not in need)
pb = os.path.getsize(page)
if pb > 16 * 10 ** 6: raise SystemExit('the page is over 16 MB')
after = dict(pub); after.update({f: n for f, n, st in rows}); after['index.html'] = pb
os.makedirs(os.path.join(HERE, 'publish'), exist_ok=True)
json.dump({'url': URL, 'file_path': page, 'root': SITE, 'files': send}, io.open(os.path.join(HERE, 'publish', 'call_r10.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
lines = ['listing: %s (%d files, the page included)' % (os.path.basename(listing), len(pub)),
         'page (file_path): %s, %d bytes' % (page, pb),
         'root: %s' % SITE,
         'files the page needs: %d; unchanged %d; changed %d %s; new %d %s' % (len(rows), sum(1 for r in rows if r[2] == 'unchanged'),
             sum(1 for r in rows if r[2] == 'changed'), [r[0] for r in rows if r[2] == 'changed'], sum(1 for r in rows if r[2] == 'new'), [(r[0], r[1]) for r in rows if r[2] == 'new']),
         'published but no longer used: %d %s' % (len(gone), gone),
         'one call: %d entries, %d bytes of supporting files + the page' % (len(send), sum(os.path.getsize(os.path.join(SITE, *f.split('/'))) for f in send)),
         'afterwards: %d files, %d bytes (limits 511 files, 256 MB)' % (len(after), sum(after.values()))]
io.open(os.path.join(HERE, 'publish', 'summary_r10.txt'), 'w', encoding='utf-8', newline='\n').write('\n'.join(lines) + '\n')
print('\n'.join(lines))
