# Puts data.json into template.html (-> horizons-catalogue.html), writes the page script on its own (page.js, for
# dryrun.js), lists the picture files the page uses (files.json) and lists which of them have to be uploaded
# (changed_files_r3.txt: new, or bytes different from what was published last, see published.sha256).
#   python assemble_page.py                    the normal run
#   python assemble_page.py --mark-published   afterwards, once the page is online: the next comparison starts from here
import os, io, json, re, sys, hashlib
HERE = os.path.dirname(os.path.abspath(__file__))
t = io.open(os.path.join(HERE, 'template.html'), encoding='utf-8').read()
d = io.open(os.path.join(HERE, 'data.json'), encoding='utf-8').read()
json.loads(d)
d = d.replace('<', '\\u003c')
assert t.count('__DATA__') == 1
out = t.replace('__DATA__', d)
for bad in (r'<!doctype', r'<html[\s>]', r'<head[\s>]', r'<body[\s>]'):
    assert not re.search(bad, out, re.I), 'the page must stay a fragment (%s found)' % bad
io.open(os.path.join(HERE, 'horizons-catalogue.html'), 'w', encoding='utf-8', newline='\n').write(out)
# script for a syntax check and a dry run of the pure view builders under node
js = re.findall(r'<script>(.*?)</script>', t, re.S)[0]
io.open(os.path.join(HERE, 'page.js'), 'w', encoding='utf-8', newline='\n').write(js)
ids = json.load(open(os.path.join(HERE, 'images.json')))
# round 8: the icons are in atlases of ids['iconAtlas'] icons (img/ic/<n>.webp); before, one sheet img/icons.webp
per = ids.get('iconAtlas')
icon_files = ['img/ic/%d.webp' % k for k in range((len(ids['icons']) + per - 1) // per)] if per else ['img/icons.webp']
files = (icon_files + ['img/s/%s.jpg' % a for a in ids['splash']] + ['img/e/%s.jpg' % a for a in ids['event']] +
         ['img/p/%s.jpg' % a for a in ids.get('portrait', [])] + ['img/f/%s.png' % a for a in ids.get('flag', [])] +
         [s['file'] for s in ids.get('sheets', {}).values()])   # round 6: one sheet per kind of picture (img/r6/*.webp)
missing = [f for f in files if not os.path.exists(os.path.join(HERE, 'site', f))]
json.dump(files, open(os.path.join(HERE, 'files.json'), 'w'))
total = sum(os.path.getsize(os.path.join(HERE, 'site', f)) for f in files if f not in missing)
print('page bytes', len(out.encode('utf-8')), 'files', len(files), 'image bytes', total, 'missing', missing)

# ---- which picture files changed since the page was last published
# published.sha256 holds the SHA-256 of every file under site\ as it was last published, written with --mark-published
# right after a version went online (the latest: version 7 of 2026-11-12 13:05, round 4 complete). The round-5 run lists
# against it (the list keeps its old name, changed_files_r3.txt, which the publishing step expects).
# A file is listed when the page uses it and it is new or its bytes differ. Paths are relative to site\, as in files.json.
def sha(f):
    h = hashlib.sha256()
    with open(os.path.join(HERE, 'site', f), 'rb') as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b''): h.update(chunk)
    return h.hexdigest()
BASE = os.path.join(HERE, 'published.sha256')
if '--mark-published' in sys.argv[1:]:
    with io.open(BASE, 'w', encoding='utf-8', newline='\n') as fh:
        for f in sorted(files):
            if f not in missing: fh.write('%s *%s\n' % (sha(f), f))
    print('published.sha256 rewritten: the %d files of this run now count as published' % (len(files) - len(missing)))
elif not os.path.exists(BASE):
    print('no published.sha256: changed_files_r3.txt not written')
else:
    base = {}
    for line in io.open(BASE, encoding='utf-8'):
        h, sep, f = line.strip().partition(' *')
        if sep: base[f] = h
    new = [f for f in files if f not in missing and f not in base]
    diff = [f for f in files if f not in missing and f in base and sha(f) != base[f]]
    gone = sorted(set(base) - set(files))
    changed = [f for f in files if f in set(new) | set(diff)]
    with io.open(os.path.join(HERE, 'changed_files_r3.txt'), 'w', encoding='utf-8', newline='\n') as fh:
        fh.write(''.join(f + '\n' for f in changed))
    print('changed_files_r3.txt: %d files to upload (%d new, %d with different bytes: %s); %d published files unchanged; published before but no longer used: %s'
          % (len(changed), len(new), len(diff), diff, len(files) - len(missing) - len(changed), gone))
    if missing: print('WARNING: the page uses files that are not under site\\ - run build_images.py first')
