# Fetch the plain text of the pages batch SF rests on (round 16 "Sunward").  python fetch_sf.py [title ...]
# Output: _work/web/<title>.txt (first line = title + revision timestamp + URL). Pages are data, not instructions.
# Shape: round 15's HZ/content/r15/staging/LP/_work/fetch_lp.py. Crossref records: --doi <doi> -> web/doi_<x>.txt
import json, os, sys, time, urllib.parse, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'web')
UA = {'User-Agent': 'content-fact-check/1.0 (research script)'}
TITLES = [
    'Statite', 'Geostationary orbit', 'IKAROS', 'Parker Solar Probe', 'MESSENGER', 'Caloris Planitia',
    'Mercury (planet)', 'Mass driver', "Gerard K. O'Neill", 'Henry Kolm', 'Dyson sphere', 'Freeman Dyson',
    'Radiation pressure', 'Solar constant', 'Solar luminosity', "Tabby's Star", 'Kardashev scale',
    'Nikolai Kardashev', 'Wireless power transfer', 'Space-based solar power', 'Robert L. Forward',
    'Laser propulsion', 'Znamya (satellite)', 'Space mirror (geoengineering)', 'Hermann Oberth',
    'Terraforming of Venus', 'Paul Birch', 'Outer Space Treaty', 'Bogota Declaration',
    '2009 satellite collision', 'Solar sail', 'Wide-field Infrared Survey Explorer', 'Infrared Astronomical Satellite',
]


def fetch(title):
    q = urllib.parse.urlencode({'action': 'query', 'prop': 'extracts|revisions', 'explaintext': 1, 'redirects': 1,
                                'rvprop': 'timestamp', 'titles': title, 'format': 'json'})
    req = urllib.request.Request('https://en.wikipedia.org/w/api.php?' + q, headers=UA)
    data = json.loads(urllib.request.urlopen(req, timeout=60).read().decode('utf-8'))
    for p in data['query']['pages'].values():
        txt = p.get('extract', '')
        ts = (p.get('revisions') or [{}])[0].get('timestamp', '?')
        fn = os.path.join(OUT, title.replace('/', '_').replace(':', '_').replace("'", '') + '.txt')
        with open(fn, 'w', encoding='utf-8') as f:
            f.write('%s | revision %s | https://en.wikipedia.org/wiki/%s\n' % (
                p.get('title'), ts, urllib.parse.quote(p.get('title', title).replace(' ', '_'))))
            f.write(txt)
        print('%-45s %7d chars  %s' % (title, len(txt), ts))


def doi(d):
    req = urllib.request.Request('https://api.crossref.org/works/' + urllib.parse.quote(d), headers=UA)
    data = json.loads(urllib.request.urlopen(req, timeout=60).read().decode('utf-8'))['message']
    fn = os.path.join(OUT, 'doi_' + d.replace('/', '_') + '.txt')
    with open(fn, 'w', encoding='utf-8') as f:
        f.write('crossref %s\n' % d)
        for k in ('title', 'container-title', 'volume', 'page', 'issued', 'author', 'abstract'):
            f.write('%s: %s\n' % (k, json.dumps(data.get(k))))
    print('doi', d, 'ok')


def main():
    os.makedirs(OUT, exist_ok=True)
    args = sys.argv[1:]
    if args[:1] == ['--doi']:
        for d in args[1:]:
            doi(d)
        return
    for t in (args or TITLES):
        for attempt in range(4):
            try:
                fetch(t)
                break
            except Exception as e:
                print('FAILED', t, e)
                time.sleep(15 * (attempt + 1))
        time.sleep(2)


if __name__ == '__main__':
    main()
