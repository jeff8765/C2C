import os, io, json, re
HERE = os.path.dirname(os.path.abspath(__file__))
t = io.open(os.path.join(HERE, 'template.html'), encoding='utf-8').read()
d = io.open(os.path.join(HERE, 'data.json'), encoding='utf-8').read()
json.loads(d)
d = d.replace('<', '\\u003c')
assert t.count('__DATA__') == 1
out = t.replace('__DATA__', d)
io.open(os.path.join(HERE, 'horizons-catalogue.html'), 'w', encoding='utf-8', newline='\n').write(out)
# script for a syntax check and a dry run of the pure view builders under node
js = re.findall(r'<script>(.*?)</script>', t, re.S)[0]
io.open(os.path.join(HERE, 'page.js'), 'w', encoding='utf-8', newline='\n').write(js)
ids = json.load(open(os.path.join(HERE, 'images.json')))
files = ['img/icons.webp'] + ['img/s/%s.jpg' % a for a in ids['splash']] + ['img/e/%s.jpg' % a for a in ids['event']]
missing = [f for f in files if not os.path.exists(os.path.join(HERE, 'site', f))]
json.dump(files, open(os.path.join(HERE, 'files.json'), 'w'))
print('page bytes', len(out.encode('utf-8')), 'files', len(files), 'missing', missing)
