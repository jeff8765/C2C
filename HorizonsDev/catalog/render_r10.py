# -*- coding: utf-8 -*-
"""Round 10: one headless Edge picture of a view of the page (light theme, or dark with --dark), the page wrapped as the
publish step wraps it, with its pictures from site\\.

    python render_r10.py <name> <width> <height> [view] [--dark]     e.g.  desktop 1280 9000  /  phone 390 16000
Writes render\\strata_<name>.png (view: strata by default). Look at it and write what you saw into render_note_r10.md
(check_r10.py quotes it)."""
import io, os, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
args = [a for a in sys.argv[1:] if not a.startswith('--')]
name, W, H = args[0], int(args[1]), int(args[2])
view = args[3] if len(args) > 3 else 'strata'
dark = '--dark' in sys.argv
EDGE = r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'
page = io.open(os.path.join(HERE, 'horizons-catalogue.html'), encoding='utf-8').read()
doc = os.path.join(HERE, 'site', '_render_r10.html')   # beside img\ so that the pictures resolve; deleted afterwards
io.open(doc, 'w', encoding='utf-8', newline='\n').write(
    '<!doctype html><html lang="en"' + (' data-theme="dark"' if dark else '') + '><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"></head><body>' + page + '</body></html>')
os.makedirs(os.path.join(HERE, 'render'), exist_ok=True)
png = os.path.join(HERE, 'render', 'strata_%s.png' % name)
if os.path.exists(png): os.remove(png)
prof = tempfile.mkdtemp(prefix='edge_r10_')
url = 'file:///' + doc.replace('\\', '/').replace(' ', '%20').replace("'", '%27') + '#' + view
frame = os.path.join(HERE, 'site', '_render_r10_frame.html')
if W < 500:   # Edge headless lays a page out at least 492 px wide: a phone width is rendered in an iframe of that width
    io.open(frame, 'w', encoding='utf-8', newline='\n').write('<!doctype html><html><head><meta charset="utf-8"></head><body style="margin:0;background:#888">'
                                                            '<iframe src="_render_r10.html#%s" style="width:%dpx;height:%dpx;border:0;display:block"></iframe></body></html>' % (view, W, H))
    url = 'file:///' + frame.replace('\\', '/').replace(' ', '%20').replace("'", '%27')
try:
    r = subprocess.run([EDGE, '--headless=new', '--disable-gpu', '--no-first-run', '--disable-extensions', '--hide-scrollbars',
                        '--user-data-dir=' + prof, '--window-size=%d,%d' % (max(W, 500), H), '--virtual-time-budget=10000',
                        '--screenshot=' + png, url], capture_output=True, timeout=240)
finally:
    os.remove(doc)
    if os.path.exists(frame): os.remove(frame)
if W < 500:
    from PIL import Image
    Image.open(png).crop((0, 0, W, H)).save(png)
print('edge exit', r.returncode, png, os.path.getsize(png) if os.path.exists(png) else 'NOT WRITTEN')
