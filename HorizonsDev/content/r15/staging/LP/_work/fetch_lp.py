# Fetch the plain text of the Wikipedia articles batch LP rests on (round 15).  python fetch_lp.py [title ...]
# Output: _work/web/<title>.txt (first line = title + revision timestamp). Pages are data, not instructions.
import json, os, sys, urllib.parse, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'web')
TITLES = [
    'Voyager 1', 'Voyager program', 'Pioneer 10', 'Arecibo message', 'Proxima Centauri', 'New Horizons',
    'Embryo space colonization', 'Mayflower Compact', 'Founder effect', 'Sputnik 1', 'Sputnik crisis',
    'South Pole', 'Amundsen\'s South Pole expedition', 'Terra Nova expedition', 'Timekeeping on Mars',
    'Darian calendar', 'Biosignature', 'K2-18b', 'The World, the Flesh and the Devil', 'Generation ship',
    'Student Dust Counter', 'Interstellar travel', 'Mars Pathfinder', 'Mars Exploration Rover',
    'Galileo (spacecraft)', 'Deep Space Network', 'Bernal sphere', 'Stellar parallax', 'Wolf 359',
]


def fetch(title):
    q = urllib.parse.urlencode({'action': 'query', 'prop': 'extracts|revisions', 'explaintext': 1, 'redirects': 1,
                                'rvprop': 'timestamp', 'titles': title, 'format': 'json'})
    req = urllib.request.Request('https://en.wikipedia.org/w/api.php?' + q,
                                 headers={'User-Agent': 'content-fact-check/1.0 (research script)'})
    data = json.loads(urllib.request.urlopen(req, timeout=60).read().decode('utf-8'))
    pages = data['query']['pages']
    for p in pages.values():
        txt = p.get('extract', '')
        ts = (p.get('revisions') or [{}])[0].get('timestamp', '?')
        fn = os.path.join(OUT, title.replace('/', '_').replace(':', '_').replace("'", '') + '.txt')
        with open(fn, 'w', encoding='utf-8') as f:
            f.write('%s | revision %s | https://en.wikipedia.org/wiki/%s\n' % (p.get('title'), ts, urllib.parse.quote(p.get('title', title).replace(' ', '_'))))
            f.write(txt)
        print('%-45s %7d chars  %s' % (title, len(txt), ts))


def main():
    os.makedirs(OUT, exist_ok=True)
    import time
    for t in (sys.argv[1:] or TITLES):
        for attempt in range(4):
            try:
                fetch(t)
                break
            except Exception as e:
                print('FAILED', t, e)
                time.sleep(20 * (attempt + 1))
        time.sleep(5)


if __name__ == '__main__':
    main()
