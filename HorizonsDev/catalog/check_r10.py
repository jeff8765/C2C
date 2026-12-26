# -*- coding: utf-8 -*-
"""Round 10: the checks of the catalogue with round 10, written to HorizonsDev\\catalog\\CHECK_R10.md. Run last (PUBLISH_R10.md).

    python check_r10.py [--source staged|final]     (the module files to count from; default: final if it holds round 10)

1. counts: the page against the game's own log line and an independent count of the XML (lxml, not build_r10.py's reader)
2. every number of the table against CONTENT_R10.tsv and LAYERS_R10.tsv (yields built and with every technology,
   technology, home, marks carried and refused, upgrade and pillage edges)
3. the solar section and the measured results against the guide and the bench's papers
4. no text key, no personal data on the page
5. the page script's dry run (node dryrun.js) with every round switch, the Strata tab's rows, links and filters
6. rounds 1-9 unchanged: the published page's own script and data against the new script on the data with round 10 taken
   out (strip_r10.py), every view under every round switch
7. pictures (the published files byte for byte, the new sheets' cells against their sources), sizes, the publish plan, the
   two page variants
8. what the page words from the files (r10_findings.txt), the help-text dump, the renders (render_note_r10.md)
Exit code 1 if a check fails."""
import collections, glob, hashlib, io, json, os, re, subprocess, sys
from lxml import etree
from PIL import Image, ImageChops, ImageStat
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
HERE = os.path.dirname(os.path.abspath(__file__))
DEV = os.path.dirname(HERE)
R10 = os.path.join(DEV, 'content', 'r10')
OUT = os.path.join(HERE, 'CHECK_R10.md')
rd = lambda p: io.open(p, encoding='utf-8', newline='').read()
out = []; bad = []
def ok(cond, what, detail=''):
    out.append('- %s %s%s' % ('PASS' if cond else '**FAIL**', what, (': ' + detail) if detail else ''))
    if not cond: bad.append(what)
def node(*args):
    r = subprocess.run(['node', os.path.join(HERE, 'dryrun.js')] + list(args), capture_output=True)
    return r.returncode, r.stdout.decode('utf-8', 'replace') + r.stderr.decode('utf-8', 'replace')
D = json.loads(rd(os.path.join(HERE, 'data.json'))); S = D['strata']; RX = {r['id']: r for r in S['rows']}
FIN = os.path.join(DEV, 'final', 'Assets', 'Modules', 'Horizons')
src = next((a.split('=', 1)[1] for a in sys.argv[1:] if a.startswith('--source=')), None) or ('final' if glob.glob(os.path.join(FIN, '*_GX_*')) else 'staged')
dirs = [FIN] if src == 'final' else [os.path.join(DEV, 'staging', b, 'Modules', 'Horizons') for b in ('GX', 'GW', 'GS', 'GL', 'GO', 'GK')]

out.append('## 1. Counts (module files read from: %s)\n' % src)
sec = set(); marks = set()
for d in dirs:
    for f in glob.glob(os.path.join(d, '*Horizons_G?_*ImprovementInfos.xml')):
        for e in etree.parse(f, etree.XMLParser(remove_comments=True)).getroot().iter('{*}ImprovementInfo'):
            t = e.findtext('{*}Type').strip()
            if (e.findtext('{*}bSecondaryLayer') or '').strip() == '1': sec.add(t)
            marks.update(m.text.strip() for m in e.iter('{*}LandUseMark'))
E = S['papers']['engine']; C = S['counts']
ok(len(sec) == C['comp'] == E['compl'], 'complementary types: XML %d, page %d, the game\'s log %d' % (len(sec), C['comp'], E['compl']))
ok(set(sec) == set(RX), 'the page lists exactly the XML\'s complementary types', ', '.join(sorted(set(sec) ^ set(RX))))
ok(C['families'] == E['families'], 'families: page %d, the game\'s log %d' % (C['families'], E['families']))
ok(C['marks'] == E['marks'] == len(S['marks']), 'land-use marks: page %d, the game\'s log %d (%d of them used in the XML)' % (C['marks'], E['marks'], len(marks)))
ok(C['own'] + C['live'] == C['comp'], '%d new + %d existing re-tagged = %d' % (C['own'], C['live'], C['comp']))
gk = [p for p in D['pages'] if p['r'] == 10]
ok(len(gk) == 7 and sum(1 for h in D['hints'] if h['r'] == 10) == 7, 'guide pages of GK: %d, hints %d (notes_GK.md: 7 and 7)' % (len(gk), sum(1 for h in D['hints'] if h['r'] == 10)))

out.append('\n## 2. The table against CONTENT_R10.tsv and LAYERS_R10.tsv\n')
def tsv(p):
    rows = []; head = None
    for line in io.open(p, encoding='utf-8'):
        line = line.rstrip('\n')
        if not line or line.startswith('#'): continue
        c = line.split('\t')
        if head is None: head = c; continue
        rows.append(dict(zip(head, c + [''] * (len(head) - len(c)))))
    return rows
yx = lambda s: [int(v) for v in s.split('/')]
mk = lambda s: sorted(x for x in s.split() if x not in ('-', ''))
n = 0; diffs = []
for c in tsv(os.path.join(R10, 'CONTENT_R10.tsv')):
    T = c['type']
    if c['layer'] != 'C': continue
    r = RX.get(T)
    if not r: diffs.append('%s: no row on the page' % T); continue
    n += 1
    for k, page in (('yields_built', r['y']), ('yields_all_tech', r['full'])):
        if c[k] not in ('', '-') and yx(c[k]) != page: diffs.append('%s %s: tsv %s, page %s' % (T, k, c[k], page))
    if c['tech'] not in ('', '-') and (not r['tech'] or r['tech']['id'] != 'TECH_' + c['tech']): diffs.append('%s tech: tsv %s, page %s' % (T, c['tech'], r['tech'] and r['tech']['id']))
    if c['tech_col'] not in ('', '-') and r['tech'] and int(c['tech_col']) != r['tech']['col']: diffs.append('%s column: tsv %s, page %s' % (T, c['tech_col'], r['tech']['col']))
    if c['home'] not in ('', '-') and c['home'] != r['home']: diffs.append('%s home: tsv %s, page %s' % (T, c['home'], r['home']))
    if c['carries'] not in ('',) and mk(c['carries']) != sorted(r['carries']): diffs.append('%s carries: tsv %s, page %s' % (T, c['carries'], r['carries']))
    if c['refuses'] not in ('',) and mk(c['refuses']) != sorted(r['refuses']): diffs.append('%s refuses: tsv %s, page %s' % (T, c['refuses'], r['refuses']))
    if c['upgrade_to'] not in ('', '-') and (not r['up'] or r['up']['id'] != c['upgrade_to'] or r['up']['turns'] != int(c['upgrade_time'])): diffs.append('%s upgrade: tsv %s %s, page %s' % (T, c['upgrade_to'], c['upgrade_time'], r['up']))
    if c['pillage_to'] not in ('', '-') and r['down'] != c['pillage_to']: diffs.append('%s pillage: tsv %s, page %s' % (T, c['pillage_to'], r['down']))
ok(not diffs, '%d rows of CONTENT_R10.tsv (layer C): yields built and with every technology, technology and its column, home, marks, edges' % n, '; '.join(diffs[:12]))
d2 = []; n2 = 0
for c in tsv(os.path.join(R10, 'LAYERS_R10.tsv')):
    if c['layer'] != 'C': continue
    T = 'IMPROVEMENT_' + c['type']; r = RX.get(T); n2 += 1
    if not r: d2.append('%s: no row' % T); continue
    if c['home'] != r['home']: d2.append('%s home %s / %s' % (T, c['home'], r['home']))
    if mk(c['carries']) != sorted(r['carries']): d2.append('%s carries %s / %s' % (T, c['carries'], r['carries']))
    if mk(c['refuses']) != sorted(r['refuses']): d2.append('%s refuses %s / %s' % (T, c['refuses'], r['refuses']))
ok(not d2, '%d live complementary rows of LAYERS_R10.tsv: home and marks' % n2, '; '.join(d2[:12]))
# the yields of the round's own improvements straight from the XML (lxml), independent of the builder's reader
d3 = []
for d in dirs:
    for f in glob.glob(os.path.join(d, 'Horizons_G?_CIV4ImprovementInfos.xml')):
        for e in etree.parse(f, etree.XMLParser(remove_comments=True)).getroot().iter('{*}ImprovementInfo'):
            T = e.findtext('{*}Type').strip()
            y = ([int(x.text) for x in e.find('{*}YieldChanges')] + [0, 0, 0])[:3] if e.find('{*}YieldChanges') is not None else [0, 0, 0]
            full = list(y)
            for tc in e.iter('{*}TechYieldChange'):
                ty = ([int(x.text) for x in tc.find('{*}TechYields')] + [0, 0, 0])[:3]
                full = [a + b for a, b in zip(full, ty)]
            if T in RX and (RX[T]['y'] != y or RX[T]['full'] != full): d3.append('%s %s/%s vs page %s/%s' % (T, y, full, RX[T]['y'], RX[T]['full']))
ok(not d3, 'yields of the round\'s own improvements read again from the XML with lxml', '; '.join(d3))
fam = collections.Counter(r['fam'] for r in S['rows'])
out.append('  - families with more than one member: ' + '; '.join(' → '.join(RX[t]['n'] for t in f['m']) for f in S['fams'] if len(f['m']) > 1))

out.append('\n## 3. Solar, the example tile and the measured results against the papers\n')
guide = re.sub(r'\s+', ' ', rd(os.path.join(DEV, 'content', 'ROUND10_GUIDE.md')))
L = {x['id']: x for x in S['solar']['ladder']}; T = S['solar']['turbine']
for t, rung in (('IMPROVEMENT_SOLAR_PANELS', 1), ('IMPROVEMENT_HZ_PHOTOVOLTAIC_PARK', 2), ('IMPROVEMENT_HZ_TANDEM_SOLAR_PARK', 3)):
    m = re.search(r'\| %d \| [^|]+\| [^|]+\((\d+), \w+\) \| (\d+) / (\d+) / (\d+) \| (\d+) / (\d+) / (\d+) \|' % rung, guide)
    ok(m and int(m.group(1)) == L[t]['col'] and [int(m.group(i)) for i in (2, 3, 4)] == L[t]['y'] and [int(m.group(i)) for i in (5, 6, 7)] == L[t]['full'],
       'rung %d (%s): column %d, %s built, %s with every technology = the guide\'s ladder table' % (rung, RX[t]['n'], L[t]['col'], L[t]['y'], L[t]['full']))
top = L['IMPROVEMENT_HZ_TANDEM_SOLAR_PARK']; one = L['IMPROVEMENT_SOLAR_PANELS']
e_top = top['y'][1] + top['y'][2]; e_tw = top['turbAt'][1] + top['turbAt'][2]; e_full = top['full'][1] + top['full'][2]; e_twf = T['full'][1] + T['full'][2]
ok('(column 127: %d against %d energy)' % (e_top, e_tw) in guide and '(%d against %d)' % (e_full, e_twf) in guide, 'top rung %d against %d energy when it arrives, %d against %d at the end (guide section 3)' % (e_top, e_tw, e_full, e_twf))
ok(round(one['ratioAt'], 1) == 2.0 and round(top['ratioAt'], 1) == 3.5 and round(top['ratioAll'], 1) == 3.1, 'ratios on the page 2.0 / 3.5 / 3.1 (guide: "rung 1 is 2.0 turbines", "3.5 when it arrives", "3.1 with every technology")')
EX = S['solar']['example']
ok('0 / %d / %d tile' % (EX['tile'][1], EX['tile'][2]) in guide and EX['mineY'] == [0, 15, 2], 'example: %s %s + turbine + top rung = %s (guide: "a 0 / 54 / 37 tile")' % (EX['mine'], EX['mineY'], EX['tile']))
run = re.sub(r'\s+', ' ', rd(os.path.join(R10, 'ENGINE_RC3_RUN.md')))
M = S['papers']['m1']
ok('546 / **%s**' % format(M['prod'][0], ',') in run and '1,766 / **%s**' % format(M['prod'][1], ',') in run and '**%s**' % format(M['comm'][0], ',') in run and '**%s**' % format(M['comm'][1], ',') in run,
   'measure M1 figures (%s -> %s production, %s -> %s commerce) = the bench\'s table in ENGINE_RC3_RUN.md' % (M['prod'][0], M['prod'][1], M['comm'][0], M['comm'][1]))
pct = round((M['prod'][1] - M['prod'][0]) / M['prod'][0] * 100, 1)
ok(str(pct) == M['prodPct'], 'production gain computed on the page %.1f %% = decision 38\'s %s %%' % (pct, M['prodPct']))
K = S['papers']['soak']
ok('Complementaries on AI land, every 50 turns: ' + ' / '.join(str(x) for x in K['curve']) in run, 'soak: %d stacked improvements after %d turns, curve %s (ENGINE_RC3_RUN.md F9b-2)' % (K['impr'], K['turns'], K['curve']))
ok('| mean turn T 890-939 | %s s | %s s |' % (S['papers']['turn']['on'], S['papers']['turn']['off']) in run, 'turn time %s s against %s s, +%d %% (decisions 44-45)' % (S['papers']['turn']['on'], S['papers']['turn']['off'], S['papers']['turn']['pct']))

out.append('\n## 4. Text keys and personal data\n')
page = rd(os.path.join(HERE, 'horizons-catalogue.html'))
r10text = json.dumps([S] + [x for k in ('pages', 'hints') for x in D[k] if x.get('r') == 10], ensure_ascii=False)
raw = sorted(set(re.findall(r'TXT_KEY_[A-Z0-9_]+', r10text)))
ok(not raw, 'no text key in the round-10 data (%d characters)' % len(r10text), ', '.join(raw[:5]))
priv = [w for w in ('jeffr', 'London', 'AD-0895', '@gmail', '@outlook', 'Users\\\\', 'C:\\\\Users') if w in r10text]
ok(not priv, 'no user name, save name, city of the player\'s game, mail address or user path in the round-10 data', ', '.join(priv))
ok('London' not in page.split('id="hz-data"')[0] and 'jeffr' not in page, 'neither "jeffr" anywhere in the page nor "London" in its static text')

out.append('\n## 5. Dry run of the page script (node dryrun.js)\n')
rc, dl = node(os.path.join(HERE, 'data.json'), os.path.join(HERE, 'page.js'), os.path.join(HERE, 'files.json'), os.path.join(HERE, 'hashes_r10_full.json'))
io.open(os.path.join(HERE, 'dryrun.log'), 'w', encoding='utf-8', newline='\n').write(dl)
ok(rc == 0, dl.strip().splitlines()[-1])
for l in dl.splitlines():
    if l.strip().startswith(('strata:', 'tiles: all 23')) or l.startswith('note: Showing round 10'): out.append('  - ' + l.strip())
fl = [l for l in dl.splitlines() if l.startswith('tabs:')]
if fl: out.append('  - tabs with everything shown: ' + fl[0][6:])

out.append('\n## 6. Rounds 1-9\n')
sr = subprocess.run([sys.executable, os.path.join(HERE, 'strip_r10.py')], capture_output=True).stdout.decode('utf-8', 'replace')
out.append('strip_r10.py (the data without round 10 against the data inside the published page, version 1 of the live artifact):\n```\n' + sr.strip() + '\n```')
ok('equals the published data in every key' in sr, 'the data without round 10 equals the published data')
basejs = re.findall(r'<script>(.*?)</script>', rd(os.path.join(HERE, 'template.html.before-r10.bak')), re.S)[0]
io.open(os.path.join(HERE, 'page_base_r10.js'), 'w', encoding='utf-8', newline='').write(basejs)
rc0, l0 = node(os.path.join(HERE, 'data_published_r9.json'), os.path.join(HERE, 'page_base_r10.js'), os.path.join(HERE, 'files.json.before-r10.bak'), os.path.join(HERE, 'hashes_base_r10.json'))
rc1, l1 = node(os.path.join(HERE, 'data_without_r10.json'), os.path.join(HERE, 'page.js'), os.path.join(HERE, 'files.json'), os.path.join(HERE, 'hashes_new_r10.json'))
ok(rc0 == 0 and rc1 == 0, 'both dry runs without error (the published page; the new script on the data without round 10)')
h0 = json.load(open(os.path.join(HERE, 'hashes_base_r10.json'))); h1 = json.load(open(os.path.join(HERE, 'hashes_new_r10.json')))
diff = sorted(k for k in h0 if h1.get(k) != h0[k])
views = sorted(set(k.split(' / ')[1] for k in h0))
ok(not diff and set(h0) == set(h1), '%d renders compared (%d views under %d round settings, plus the round note): all identical' % (len(h0), len(views), len(set(k.split(' / ')[0] for k in h0))), ', '.join(diff[:8]))

out.append('\n## 7. Pictures, sizes, publish plan, the two variants\n')
pub = {}
for line in io.open(os.path.join(HERE, 'published.sha256'), encoding='utf-8'):
    h, sep, f = line.strip().partition(' *')
    if sep: pub[f] = h
def sha(p):
    x = hashlib.sha256()
    with open(p, 'rb') as fh:
        for c in iter(lambda: fh.read(1 << 20), b''): x.update(c)
    return x.hexdigest()
files = json.load(open(os.path.join(HERE, 'files.json')))
same = [f for f in files if f in pub and sha(os.path.join(HERE, 'site', *f.split('/'))) == pub[f]]
new = [f for f in files if f not in pub]
ok(len(same) == len(pub) and set(new) <= {'img/bt/0.webp', 'img/ig/3.webp'}, 'the %d published picture files are byte for byte as published (sha256 of published.sha256, marked after the last publish); new: %s' % (len(same), ', '.join(new) or 'none'))
I = json.load(open(os.path.join(HERE, 'images.json')))
def flat(im):
    im = im.convert('RGBA'); g = Image.new('RGBA', im.size, (128, 128, 128, 255)); return Image.alpha_composite(g, im).convert('RGB')
def cell(key, aid):
    s = I['sheets'][key]; i = s['ids'].index(aid); cw, ch = s['cell']
    return flat(Image.open(os.path.join(HERE, 'site', *s['file'].split('/')))).crop(((i % s['cols']) * cw, (i // s['cols']) * ch, (i % s['cols'] + 1) * cw, (i // s['cols'] + 1) * ch))
def close(a, b): return sum(ImageStat.Stat(ImageChops.difference(a, b)).mean) / 3
for key in ('ig3', 'bt0'):
    s = I['sheets'][key]; worst = 0
    for aid in s['ids']:
        im = Image.open(s['src'][aid])
        if key == 'ig3': im = im.convert('RGB').crop(tuple(s['crop'])).resize(tuple(s['cell']), Image.LANCZOS)
        else: im = flat(im.resize(tuple(s['cell'])))
        worst = max(worst, close(cell(key, aid), im))
    ok(worst < 6, '%s: all %d cells match their sources (largest mean difference %.2f of 255)' % (s['file'], len(s['ids']), worst))
b0 = S['rows'][0]
ok(all(r['bt'] for r in S['rows']), 'every complementary improvement has its button in img/bt/0.webp (%d distinct buttons, from the game\'s own art: FPK archives or loose files)' % len(I['sheets']['bt0']['ids']))
calls = os.path.join(HERE, 'publish', 'call_r10.json')
if os.path.exists(calls):
    cj = json.load(open(calls))
    ok(sorted(cj['files']) == sorted(new) and all(os.path.getsize(os.path.join(HERE, 'site', *p.split('/'))) <= 15 * 10 ** 6 for p in cj['files']), 'publish\\call_r10.json uploads exactly the new files (%s bytes)' % format(sum(os.path.getsize(os.path.join(HERE, 'site', *p.split('/'))) for p in cj['files']), ','))
pv = {n: os.path.join(HERE, n) for n in ('horizons-catalogue.pending.html', 'horizons-catalogue.installed.html')}
if all(os.path.exists(p) for p in pv.values()):
    sz = {k: os.path.getsize(p) for k, p in pv.items()}
    ok(all(v <= 16 * 10 ** 6 for v in sz.values()), 'page variants under 16 MB: %s' % ', '.join('%s %s bytes' % (k, format(v, ',')) for k, v in sz.items()))
    pa, pb = rd(pv['horizons-catalogue.pending.html']), rd(pv['horizons-catalogue.installed.html'])
    da = re.search(r'"strata":\{"installed":(null|"[^"]*")', pa).group(1); db = re.search(r'"strata":\{"installed":(null|"[^"]*")', pb).group(1)
    ok(da == 'null' and db != 'null' and pa.replace('"strata":{"installed":null', '"strata":{"installed":' + db) == pb, 'the variants differ in "strata.installed" only (pending: null; installed: %s)' % db)
    ok('"firmament":{"installed":"16 November 2026"' in pa, 'round 9 keeps its published status ("16 November 2026")')

out.append('\n## 8. The game\'s own help text against the files; what the page does not word; renders\n')
ml = rd(os.path.join(HERE, 'help_dump_r10_merge.log')).strip()
out.append('merge_dump_r10.py (help_dump_r10.tsv from bench\\out\\r10_dump\\help_dump_more_r10.tsv, the INSTALLED game):\n```\n' + ml + '\n```')
withg = [r for r in S['rows'] if r.get('game')]
ok(len(withg) == len(S['rows']) and not S['pending'], 'every one of the %d complementary improvements shows the game\'s own help text (%d with a non-empty build help)' % (len(S['rows']), sum(1 for r in S['rows'] if r.get('gameBuild'))))
dmp = {}
for line in io.open(os.path.join(HERE, 'help_dump_r10.tsv'), encoding='utf-8'):
    f = line.rstrip('\n').split('\t')
    if len(f) >= 3: dmp[f[1]] = f
ok(S['option'].get('game') and S['option']['n'] == dmp['GAMEOPTION_MAP_MULTIPLE_IMPROVEMENTS'][2], 'the game option\'s box uses the option row: "%s"' % S['option']['n'])
gv = rd(os.path.join(HERE, 'r10_game_vs_files.txt')).strip()
out.append('**Where the game\'s help text and the files disagree** (build_r10.py compares pillage gold, upgrade target and time, '
           'distance to the next of its kind, tile defence, vision range and height, culture and its range, health, land use carried '
           'and refused, the complementary line, pollution per turn, river / flatland / peak / fresh-water / irrigation / bombard rules; '
           'r10_game_vs_files.txt):\n```\n' + gv + '\n```')
# the upgrade times: is the game's figure the files' iUpgradeTime x 1.05, rounded down, for every row that has one?
ups = []
for r in S['rows']:
    m = re.search(r'Upgrade time: (\d+) Turns', dmp.get(r['id'], ['', '', '', ''])[3] if len(dmp.get(r['id'], [])) > 3 else '')
    if m and r['up']: ups.append((r['n'], r['up']['turns'], int(m.group(1))))
fit = all(g == t * 105 // 100 for n, t, g in ups)
out.append('- upgrade times, files -> game: ' + '; '.join('%s %d -> %d' % u for u in ups))
out.append('- %s: every upgrade time the game prints is the files\' iUpgradeTime x 1.05, rounded down (%d improvements, %d of them visibly different). '
           'The game ran at GAMESPEED_NORMAL (bench\\out\\r10_dump\\bench.log), so the factor is not the game speed of the page\'s "(at Normal speed)" '
           'wording; the page now shows the game\'s figure and leaves the files\' out.' % ('FITS' if fit else 'DOES NOT FIT', len(ups), sum(1 for n, t, g in ups if g != t)))
fd = rd(os.path.join(HERE, 'r10_findings.txt')).strip() if os.path.exists(os.path.join(HERE, 'r10_findings.txt')) else '(not written: run build_data.py)'
out.append('r10_findings.txt (names and tags):\n```\n' + fd + '\n```')
out.append('- Not in the game\'s text and so still worded from the files on the page: the yields (built and with every technology), terrains '
           'and features, route yields, the odds of finding resources, connected resources, builders and build work, the pillage target, '
           'the home on the tile, the model. No plot hover text was dumped (the DLL gives Python no call for it).')
note = os.path.join(HERE, 'render_note_r10.md')
out.append(rd(note).strip() if os.path.exists(note) else '(not rendered)')

head = '# Horizons catalogue with round 10 "Strata" - checks (HorizonsDev\\catalog\\check_r10.py)\n\nResult: %s\n' % ('ALL PASS' if not bad else '%d FAILED: %s' % (len(bad), '; '.join(bad)))
io.open(OUT, 'w', encoding='utf-8', newline='\n').write(head + '\n' + '\n'.join(out) + '\n')
print(head); print('\n'.join(l for l in out if 'FAIL' in l) or 'no failures')
sys.exit(1 if bad else 0)
