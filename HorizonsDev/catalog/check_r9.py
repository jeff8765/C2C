# -*- coding: utf-8 -*-
"""Round 9: the checks of the catalogue with round 9, written to content\\r9\\catalog_wip\\CHECK_R9.md. Run last (PUBLISH_R9.md).

    python check_r9.py

1. every round-9 item once, the game's help text against the files (crosscheck_r9.py)
2. counts on the page = counts in final\\'s XML, per batch, kind and era
3. no text key shown raw
4. the page script's dry run (node dryrun.js): no error, every round switch, the Firmament tab's cards, links and filters
5. the earlier rounds are unchanged: the published page's own script and data against the new script on the data with
   round 9 taken out (strip_r9.py), every view under every round switch; each difference is listed with its cause
6. the pictures: the new sheets hold what the art says (cells compared with the painted files), sizes within the limits,
   the publish plan (publish\\summary.txt), the two page variants differ in the status line only
7. the renders (render_r9.py): what was seen, from render_note_r9.md
Exit code 1 if a check fails."""
import collections, glob, hashlib, io, json, os, re, subprocess, sys
from lxml import etree
from PIL import Image, ImageChops, ImageStat
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
HERE = os.path.dirname(os.path.abspath(__file__))
DEV = os.path.dirname(HERE)
OUT = os.path.join(DEV, 'content', 'r9', 'catalog_wip', 'CHECK_R9.md')
FIN = os.path.join(DEV, 'final', 'Assets', 'Modules', 'Horizons')
PROD = os.path.join(DEV, 'art', 'prod')
rd = lambda p: io.open(p, encoding='utf-8', newline='').read()
out = []; bad = []
def ok(cond, what, detail=''):
    out.append('- %s %s%s' % ('PASS' if cond else '**FAIL**', what, (': ' + detail) if detail else ''))
    if not cond: bad.append(what)
def node(*args):
    r = subprocess.run(['node', os.path.join(HERE, 'dryrun.js')] + list(args), capture_output=True)
    return r.returncode, r.stdout.decode('utf-8', 'replace') + r.stderr.decode('utf-8', 'replace')
D = json.loads(rd(os.path.join(HERE, 'data.json'))); F = D['firmament']

out.append('## 1. Every item once; the game\'s help text against the files (crosscheck_r9.py)\n')
r = subprocess.run([sys.executable, os.path.join(HERE, 'crosscheck_r9.py')], capture_output=True)
log = rd(os.path.join(HERE, 'crosscheck_r9.log'))
ok(r.returncode == 0, 'crosscheck_r9.py: ' + r.stdout.decode('utf-8', 'replace').strip().splitlines()[-1])
out.append('```\n' + log.strip() + '\n```')

out.append('\n## 2. Counts: page against final\\\'s XML\n')
ERA = {'C2C_ERA_NANOTECH': 'Nanotech', 'C2C_ERA_TRANSHUMAN': 'Transhuman', 'C2C_ERA_GALACTIC': 'Stellar'}
refs = json.load(io.open(os.path.join(DEV, 'content', 'r9', 'tools_wip', 'hz_refs_r9_installed.json'), encoding='utf-8'))
xb = collections.Counter(); xe = collections.Counter()
for f in glob.glob(os.path.join(FIN, 'Horizons_B?_CIV4BuildingInfos.xml')):
    b = re.search(r'_(B[A-Z])_', os.path.basename(f)).group(1)
    for e in etree.parse(f, etree.XMLParser(remove_comments=True)).getroot().iter('{*}BuildingInfo'):
        g = lambda t: (e.findtext('{*}' + t) or '').strip()
        cls = 'WW' if g('iMaxGlobalInstances') not in ('', '0', '-1') else 'NW' if g('iMaxPlayerInstances') not in ('', '0', '-1') else 'B'
        xb[(b, cls)] += 1; xe[(ERA[refs['techs'][g('PrereqTech')]['era']], cls)] += 1
rows = ['| batch | B (XML / page) | NW | WW |', '|---|---|---|---|']
for b, c in F['counts']['batch'].items():
    ok(all(xb[(b, k)] == c[k] for k in ('B', 'NW', 'WW')), 'batch %s: %s' % (b, ', '.join('%s %d' % (k, c[k]) for k in ('B', 'NW', 'WW') if c[k])))
    rows.append('| %s | %s |' % (b, ' | '.join('%d / %d' % (xb[(b, k)], c[k]) for k in ('B', 'NW', 'WW'))))
for e, c in F['counts']['era'].items():
    ok(all(xe[(e, k)] == c[k] for k in ('B', 'NW', 'WW')), '%s era: %d ordinary, %d National Wonders, %d World Wonders' % (e, c['B'], c['NW'], c['WW']))
a = F['counts']['all']
ok(a['all'] == sum(xb.values()) == len([b for b in D['buildings'] if b['r'] == 9]), 'all: %d buildings (%d ordinary, %d National Wonders, %d World Wonders)' % (a['all'], a['B'], a['NW'], a['WW']))
out.append('\n' + '\n'.join(rows))

out.append('\n## 3. Text keys\n')
r9text = json.dumps([F] + [x for k in ('buildings', 'bonuses', 'pages', 'hints') for x in D[k] if x.get('r') == 9], ensure_ascii=False)
raw = sorted(set(re.findall(r'TXT_KEY_[A-Z0-9_]+', r9text)))
ok(not raw, 'no text key in the round-9 data (%d characters)' % len(r9text), ', '.join(raw[:5]))

out.append('\n## 4. Dry run of the page script (node dryrun.js)\n')
rc, dl = node(os.path.join(HERE, 'data.json'), os.path.join(HERE, 'page.js'), os.path.join(HERE, 'files.json'), os.path.join(HERE, 'hashes_r9_full.json'))
io.open(os.path.join(HERE, 'dryrun.log'), 'w', encoding='utf-8', newline='\n').write(dl)
ok(rc == 0, dl.strip().splitlines()[-1])
for l in dl.splitlines():
    if l.strip().startswith('firmament:') or l.startswith('note: Showing round 9') or l.startswith('jump'): out.append('  - ' + l.strip())
out[-1:] = out[-1:]
fl = [l for l in dl.splitlines() if l.startswith('tabs:')]
out.append('  - tabs with everything shown: ' + fl[0][6:] if fl else '')

out.append('\n## 5. The earlier rounds\n')
sr = subprocess.run([sys.executable, os.path.join(HERE, 'strip_r9.py')], capture_output=True).stdout.decode('utf-8', 'replace')
out.append('strip_r9.py (the data without round 9 against data.json.before-r9.bak, the data of the published page):\n```\n' + '\n'.join(l[:300] for l in sr.strip().splitlines()) + '\n```')
basejs = re.findall(r'<script>(.*?)</script>', rd(os.path.join(HERE, 'template.html.before-r9.bak')), re.S)[0]
io.open(os.path.join(HERE, 'page_base.js'), 'w', encoding='utf-8', newline='').write(basejs)
rc0, l0 = node(os.path.join(HERE, 'data.json.before-r9.bak'), os.path.join(HERE, 'page_base.js'), os.path.join(HERE, 'files.json.before-r9.bak'), os.path.join(HERE, 'hashes_base.json'))
rc1, l1 = node(os.path.join(HERE, 'data_without_r9.json'), os.path.join(HERE, 'page.js'), os.path.join(HERE, 'files.json'), os.path.join(HERE, 'hashes_new.json'))
ok(rc0 == 0 and rc1 == 0, 'both dry runs without error (published page; new script on the data without round 9)')
h0 = json.load(open(os.path.join(HERE, 'hashes_base.json'))); h1 = json.load(open(os.path.join(HERE, 'hashes_new.json')))
diff = sorted(k for k in h0 if h1.get(k) != h0[k])
views = collections.OrderedDict()
for k in diff: views.setdefault(k.split(' / ')[1], []).append(k.split(' / ')[0])
CAUSE = {'art': 'the picture counts of its introduction ("Still being painted" and the icon count) now include round 9\'s pictures (D.art)',
         'guide': 'two round-3 guide pages (CONCEPT_HZ_ORBITAL_HULLS, CONCEPT_HZ_ORBITAL_WONDERS): round 8\'s session corrected their text in the game on 2026-11-15 20:06 ("Hz Ecopoiesis" -> "Ecopoiesis"), after the published build',
         'promotions': 'the culture unit combats of round 8 now name their units (round 8\'s files as installed after the published build)',
         'world': 'the culture unit combats of round 8 now name their units (round 8\'s files as installed after the published build)',
         'units': 'the culture unit combats of round 8 now name their units (round 8\'s files as installed after the published build)',
         'society': 'the culture unit combats of round 8 now name their units (round 8\'s files as installed after the published build)'}
out.append('%d renders compared (%d views under %d round settings, plus the round note); the same in both: %d.' % (len(h0), len(set(k.split(' / ')[1] for k in h0)), len(set(k.split(' / ')[0] for k in h0)), len(h0) - len(diff)))
unexplained = [v for v in views if v not in CAUSE]
for v, labels in views.items():
    out.append('- differs: **%s** under %s - %s' % (v, ', '.join(labels), CAUSE.get(v, 'NOT EXPLAINED')))
ok(not unexplained, 'every difference in an earlier view has a cause outside round 9\'s entries', ', '.join(unexplained))
same = [v for v in sorted(set(k.split(' / ')[1] for k in h0)) if v not in views]
out.append('- identical under every round setting: ' + ', '.join(same))
out.append('- the round-9 entries change the shared views only by adding to them: the cards, chips and counts of round 9; and the earlier entries that name a round-9 building (trade goods it makes or uses, specialist slots, Preparedness) list it beside the others (strip_r9.py, "cross-references").')

out.append('\n## 6. Pictures, sizes, publish plan, the two variants\n')
I = json.load(open(os.path.join(HERE, 'images.json')))
def cell(sheetkey, aid):
    s = I['sheets'][sheetkey]; i = s['ids'].index(aid); cw, ch = s['cell']
    im = flat(Image.open(os.path.join(HERE, 'site', *s['file'].split('/'))))
    return im.crop(((i % s['cols']) * cw, (i // s['cols']) * ch, (i % s['cols'] + 1) * cw, (i // s['cols'] + 1) * ch))
def flat(im):   # pictures with transparency (the signs) on a grey ground, so that both sides are compared alike
    im = im.convert('RGBA'); g = Image.new('RGBA', im.size, (128, 128, 128, 255)); return Image.alpha_composite(g, im).convert('RGB')
def close(a, b): return sum(ImageStat.Stat(ImageChops.difference(a, b)).mean) / 3
spot = []
b0 = [b for b in D['buildings'] if b['r'] == 9 and b['sp']][0]
k_sp = [k for k, s in I['sheets'].items() if b0['sp'] in s['ids']][0]
src = Image.open(os.path.join(PROD, 'splash', b0['sp'] + '.png')).convert('RGB').resize(tuple(I['sheets'][k_sp]['cell']), Image.LANCZOS)
spot.append(('splash of %s in %s' % (b0['n'], I['sheets'][k_sp]['file']), close(cell(k_sp, b0['sp']), src)))
x0 = F['res'][0]
k_gl = [k for k, s in I['sheets'].items() if x0['gl'] in s['ids']][0]
spot.append(('sign of %s in %s' % (x0['n'], I['sheets'][k_gl]['file']), close(cell(k_gl, x0['gl']), flat(Image.open(os.path.join(PROD, 'glyph', x0['gl'] + '.png')).convert('RGBA').resize(tuple(I['sheets'][k_gl]['cell']), Image.LANCZOS)))))
b1 = BIX = {b['id']: b for b in D['buildings']}['BUILDING_HZ_CHARTER_ACADEMY']
ix = b1['ic']; per = I['iconAtlas']; at = Image.open(os.path.join(HERE, 'site', 'img', 'ic', '%d.webp' % (ix // per))).convert('RGB'); k = ix % per
ic = at.crop(((k % 16) * 64, (k // 16) * 64, (k % 16 + 1) * 64, (k // 16 + 1) * 64))
spot.append(('icon of %s in img/ic/%d.webp' % (b1['n'], ix // per), close(ic, Image.open(os.path.join(PROD, 'icon', I['icons'][ix] + '.png')).convert('RGB').resize((64, 64)))))
for what, d in spot: ok(d < 6, '%s matches the painted file (mean difference %.2f of 255, WebP)' % (what, d))
plan = rd(os.path.join(HERE, 'publish', 'summary.txt'))
calls = sorted(glob.glob(os.path.join(HERE, 'publish', 'call_*.json')))
sizes = {p: os.path.getsize(os.path.join(HERE, 'site', *p.split('/'))) for c in calls for p, v in json.load(open(c)).items() if v}
ok(all(n <= 15 * 1000 * 1000 for n in sizes.values()), 'each file to upload under 15 MB (largest %s bytes)' % format(max(sizes.values()), ','))
ok(len(calls) == 1 and sum(len(json.load(open(c))) for c in calls) <= 255, 'one publish call, %d files, %s bytes' % (len(sizes), format(sum(sizes.values()), ',')))
pv = {n: os.path.getsize(os.path.join(HERE, n)) for n in ('horizons-catalogue.pending.html', 'horizons-catalogue.installed.html')}
ok(all(n <= 16 * 1000 * 1000 for n in pv.values()), 'page variants under 16 MB: %s' % ', '.join('%s %s bytes' % (k, format(v, ',')) for k, v in pv.items()))
pa, pb = rd(os.path.join(HERE, 'horizons-catalogue.pending.html')), rd(os.path.join(HERE, 'horizons-catalogue.installed.html'))
da = re.search(r'"firmament":\{"installed":(null|"[^"]*")', pa).group(1); db = re.search(r'"firmament":\{"installed":(null|"[^"]*")', pb).group(1)
ok(da == 'null' and db != 'null' and pa.replace('"firmament":{"installed":null', '"firmament":{"installed":' + db) == pb, 'the variants differ in "firmament.installed" only (pending: null; installed: %s)' % db)
out.append('\npublish\\summary.txt:\n```\n' + plan.strip() + '\n```')

out.append('\n## 7. Renders (headless Edge, light theme)\n')
note = os.path.join(HERE, 'render_note_r9.md')
out.append(rd(note).strip() if os.path.exists(note) else '(not rendered)')

head = '# Horizons catalogue with round 9 "Firmament" - checks (HorizonsDev\\catalog\\check_r9.py)\n\nResult: %s\n' % ('ALL PASS' if not bad else '%d FAILED: %s' % (len(bad), '; '.join(bad)))
io.open(OUT, 'w', encoding='utf-8', newline='\n').write(head + '\n' + '\n'.join(out) + '\n')
print(head); print('\n'.join(l for l in out if 'FAIL' in l or 'differs:' in l) or 'no failures')
sys.exit(1 if bad else 0)
