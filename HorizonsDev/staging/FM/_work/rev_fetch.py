# -*- coding: ascii -*-
"""Reviewer r17-rev2: fetch plain-text extracts from any Wikipedia language.
    python -I rev_fetch.py OUTDIR LANG "Title" ...   -> OUTDIR/<lang>_<slug>.txt"""
import sys, os, json, re, time, datetime, urllib.request, urllib.parse

UA = 'C2C-mod-content-factcheck/1.0 (generic client)'


def main():
    out, lang = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    for t in sys.argv[3:]:
        q = urllib.parse.urlencode({'action': 'query', 'prop': 'extracts', 'explaintext': 1, 'redirects': 1,
                                    'titles': t, 'format': 'json', 'formatversion': 2})
        url = 'https://%s.wikipedia.org/w/api.php?%s' % (lang, q)
        for wait in (0, 5, 20):
            time.sleep(wait)
            try:
                req = urllib.request.Request(url, headers={'User-Agent': UA})
                with urllib.request.urlopen(req, timeout=40) as r:
                    d = json.loads(r.read().decode('utf-8'))
                break
            except Exception as e:                                       # noqa
                d = None
                err = e
        if d is None:
            print('FAIL', t, err)
            continue
        p = d['query']['pages'][0]
        if p.get('missing'):
            print('MISSING', t)
            continue
        slug = lang + '_' + re.sub(r'[^A-Za-z0-9]+', '_', p['title'])
        with open(os.path.join(out, slug + '.txt'), 'w', encoding='utf-8') as f:
            f.write('https://%s.wikipedia.org/wiki/%s  fetched %s\n' % (lang, urllib.parse.quote(p['title'].replace(' ', '_')),
                                                                     datetime.date.today().isoformat()))
            f.write(p.get('extract', ''))
        print('OK', slug, len(p.get('extract', '')))
        time.sleep(2)


if __name__ == '__main__':
    main()
