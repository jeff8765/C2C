# -*- coding: utf-8 -*-
"""Round 9: one headless Edge picture of the Firmament tab (light theme), the page wrapped as the publish step wraps it,
with its pictures from site\\.

    python render_r9.py <name> <width> <height>     e.g.  desktop 1280 3600  /  phone 390 3000
Writes render\\firmament_<name>.png. Look at it and write what you saw into render_note_r9.md (check_r9.py quotes it)."""
import io, os, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
name, W, H = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
EDGE = r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'
page = io.open(os.path.join(HERE, 'horizons-catalogue.html'), encoding='utf-8').read()
doc = os.path.join(HERE, 'site', '_render_r9.html')   # beside img\ so that the pictures resolve; deleted afterwards
io.open(doc, 'w', encoding='utf-8', newline='\n').write(
    '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"></head><body>' + page + '</body></html>')
os.makedirs(os.path.join(HERE, 'render'), exist_ok=True)
png = os.path.join(HERE, 'render', 'firmament_%s.png' % name)
if os.path.exists(png): os.remove(png)
prof = tempfile.mkdtemp(prefix='edge_r9_')   # a throw-away profile
url = 'file:///' + doc.replace('\\', '/').replace(' ', '%20').replace("'", '%27') + '#firmament'
# Edge headless lays a page out at least 492 px wide and only crops the picture: a narrower (phone) width is rendered in an
# iframe of exactly that width inside a 500 px window
frame = os.path.join(HERE, 'site', '_render_r9_frame.html')
if W < 500:
    io.open(frame, 'w', encoding='utf-8', newline='\n').write('<!doctype html><html><head><meta charset="utf-8"></head><body style="margin:0;background:#888">'
                                                            '<iframe src="_render_r9.html#firmament" style="width:%dpx;height:%dpx;border:0;display:block"></iframe></body></html>' % (W, H))
    url = 'file:///' + frame.replace('\\', '/').replace(' ', '%20').replace("'", '%27')
try:
    r = subprocess.run([EDGE, '--headless=new', '--disable-gpu', '--no-first-run', '--disable-extensions', '--hide-scrollbars',
                        '--user-data-dir=' + prof, '--window-size=%d,%d' % (max(W, 500), H), '--virtual-time-budget=10000',
                        '--screenshot=' + png, url], capture_output=True, timeout=180)
finally:
    os.remove(doc)
    if os.path.exists(frame): os.remove(frame)
if W < 500:
    from PIL import Image
    Image.open(png).crop((0, 0, W, H)).save(png)
print('edge exit', r.returncode, png, os.path.getsize(png) if os.path.exists(png) else 'NOT WRITTEN')
