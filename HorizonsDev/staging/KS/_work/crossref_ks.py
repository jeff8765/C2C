# -*- coding: ascii -*-
"""crossref_ks.py - bibliographic records from the Crossref REST API (api.crossref.org) for KS's fact check.
    python -I crossref_ks.py "<query>" [...]   -> prints top 3 hits; appends them to src/crossref.txt"""
import json, sys, os, time, urllib.parse, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__))
UA = {'User-Agent': 'research-client/1.0 (fact check of a game text)'}
out = open(os.path.join(HERE, 'src', 'crossref.txt'), 'a', encoding='utf-8')
for q in sys.argv[1:]:
    url = 'https://api.crossref.org/works?' + urllib.parse.urlencode({'query.bibliographic': q, 'rows': 3})
    d = json.loads(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read().decode('utf-8'))
    out.write('### QUERY %s\n' % q)
    print('### QUERY', q)
    for it in d['message']['items']:
        au = '; '.join('%s %s' % (a.get('given', ''), a.get('family', '')) for a in it.get('author', []))
        yr = (it.get('issued', {}).get('date-parts') or [[None]])[0][0]
        line = '%s | %s | %s | %s vol %s issue %s pp %s | %s | doi %s' % (au, (it.get('title') or [''])[0], (it.get('container-title') or [''])[0], yr, it.get('volume'), it.get('issue'), it.get('page'), it.get('publisher'), it.get('DOI'))
        print('  ', line.encode('ascii', 'replace').decode('ascii'))
        out.write(line + '\n')
    time.sleep(1)
