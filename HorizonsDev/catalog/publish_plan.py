# Plans the upload of the catalogue to the published artifact, which holds an OLDER state of it (round 8: the round-7 page,
# listed in target_ARRh9_files_r8.txt: index.html and its 454 single pictures and sheets). Run after assemble_page.py.
#   python publish_plan.py [listing file]
# The Artifact's limits: a publish call sends at most 255 files and 64 MB; a version holds at most 511 files and 256 MB; a
# binary file at most 15 MB, the page at most 16 MB. A file the page no longer uses is removed with a null entry, which
# counts as one of the call's 255 entries.
# Writes into publish\ :
#   manifest.tsv      every file the page needs: path, bytes, sha256, new / changed / unchanged against the listing
#   call_<n>.json     the `files` map of publish call n: {"published path": "path relative to root" | null}; every call
#                     also passes the page itself as file_path (horizons-catalogue.html) and root = catalog\site
#   summary.txt       the counts, the order of the calls and the file count of the artifact after each call
# Call 1 carries the page and every new or changed picture (so the new page never names a file that is not there yet) and
# as many removals as still fit; the next calls remove the rest. A published file with the same path and byte count
# counts as unchanged (the listing gives no hash).
import os, io, sys, json, hashlib
HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.join(HERE, 'site')
PAGE = os.path.join(HERE, 'horizons-catalogue.html')
MAX_ENTRIES, MAX_CALL_BYTES, MAX_FILES, MAX_VERSION_BYTES = 255, 64 * 1000 * 1000, 511, 256 * 1000 * 1000
MAX_BINARY, MAX_PAGE = 15 * 1000 * 1000, 16 * 1000 * 1000
listing = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'target_ARRh9_files_r8.txt')
pub = {}
for line in io.open(listing, encoding='utf-8'):
    if line.startswith('#') or not line.strip(): continue
    p, n = line.rstrip('\n').split('\t'); pub[p] = int(n)
need = json.load(open(os.path.join(HERE, 'files.json')))
def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for c in iter(lambda: f.read(1 << 20), b''): h.update(c)
    return h.hexdigest()
out = os.path.join(HERE, 'publish'); os.makedirs(out, exist_ok=True)
rows = []; send = []
for f in need:
    p = os.path.join(SITE, *f.split('/'))
    if not os.path.exists(p): raise SystemExit('the page needs %s, which is not under site\\ (run build_images.py)' % f)
    n = os.path.getsize(p)
    if n > MAX_BINARY: raise SystemExit('%s is %d bytes, more than a published file may have' % (f, n))
    st = 'new' if f not in pub else ('unchanged' if pub[f] == n else 'changed')
    rows.append((f, n, sha(p), st))
    if st != 'unchanged': send.append((f, n))
page_bytes = os.path.getsize(PAGE)
if page_bytes > MAX_PAGE: raise SystemExit('the page is %d bytes, more than 16 MB' % page_bytes)
remove = sorted(p for p in pub if p != 'index.html' and p not in set(need))
with io.open(os.path.join(out, 'manifest.tsv'), 'w', encoding='utf-8', newline='\n') as fh:
    fh.write('path\tbytes\tsha256\tagainst the listing\n')
    for r in rows: fh.write('%s\t%d\t%s\t%s\n' % r)
for old in [x for x in os.listdir(out) if x.startswith(('batch_', 'call_')) or x == 'remove.json']: os.remove(os.path.join(out, old))
# the calls: every upload first (the page needs them), then the removals
calls = []; cur = {}; size = page_bytes
for f, n in send:
    if cur and (len(cur) >= MAX_ENTRIES or size + n > MAX_CALL_BYTES): calls.append(cur); cur = {}; size = page_bytes
    cur[f] = f; size += n
for p in remove:
    if len(cur) >= MAX_ENTRIES: calls.append(cur); cur = {}
    cur[p] = None
if cur: calls.append(cur)
# the artifact's file count and size after each call (the page counts as index.html)
files_now = dict(pub); log = []
for i, c in enumerate(calls, 1):
    for p, v in c.items():
        if v is None: files_now.pop(p, None)
        else: files_now[p] = os.path.getsize(os.path.join(SITE, *p.split('/')))
    files_now['index.html'] = page_bytes
    nb = sum(files_now.values())
    if len(files_now) > MAX_FILES or nb > MAX_VERSION_BYTES: raise SystemExit('after call %d the artifact would hold %d files, %d bytes' % (i, len(files_now), nb))
    json.dump(c, io.open(os.path.join(out, 'call_%d.json' % i), 'w', encoding='utf-8'), indent=0)
    log.append('  call_%d.json: %d entries (%d uploads, %d bytes; %d removals); afterwards %d files, %d bytes'
               % (i, len(c), sum(1 for v in c.values() if v), sum(os.path.getsize(os.path.join(SITE, *p.split('/'))) for p, v in c.items() if v),
                  sum(1 for v in c.values() if v is None), len(files_now), nb))
final = set(files_now)
if final != set(need) | {'index.html'}: raise SystemExit('after the calls the artifact would not hold exactly the page and its files: %s' % sorted(final ^ (set(need) | {'index.html'}))[:10])
lines = [
    'listing: %s (%d published files)' % (os.path.basename(listing), len(pub)),
    'page: %s, %d bytes, sha256 %s (published as index.html via file_path in every call)' % (PAGE, page_bytes, sha(PAGE)),
    'root for every call: %s' % SITE,
    'pictures the page needs: %d files, %d bytes' % (len(rows), sum(r[1] for r in rows)),
    '  unchanged (same path and bytes): %d' % sum(1 for r in rows if r[3] == 'unchanged'),
    '  changed (same path, other bytes): %d %s' % (sum(1 for r in rows if r[3] == 'changed'), [r[0] for r in rows if r[3] == 'changed']),
    '  new: %d' % sum(1 for r in rows if r[3] == 'new'),
    'published but no longer used (null entries): %d' % len(remove),
    'calls, in this order: %d' % len(calls),
] + log + [
    'files after the update, the page included: %d (limit %d); bytes %d (limit %d)' % (len(files_now), MAX_FILES, sum(files_now.values()), MAX_VERSION_BYTES),
]
io.open(os.path.join(out, 'summary.txt'), 'w', encoding='utf-8', newline='\n').write('\n'.join(lines) + '\n')
print('\n'.join(lines))
