# -*- coding: ascii -*-
"""openalex_ks.py - abstracts from OpenAlex (api.openalex.org) by DOI, rebuilt from the inverted index. Data only.
    python -I openalex_ks.py <doi> [...]   -> prints and appends to src/openalex.txt"""
import json, sys, os, time, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__))
UA = {'User-Agent': 'research-client/1.0 (fact check of a game text)'}
out = open(os.path.join(HERE, 'src', 'openalex.txt'), 'a', encoding='utf-8')
for doi in sys.argv[1:]:
    try:
        d = json.loads(urllib.request.urlopen(urllib.request.Request('https://api.openalex.org/works/doi:' + doi, headers=UA), timeout=60).read().decode('utf-8'))
    except Exception as e:
        print('FAIL', doi, e); continue
    inv = d.get('abstract_inverted_index') or {}
    words = {}
    for w, pos in inv.items():
        for p in pos:
            words[p] = w
    ab = ' '.join(words[k] for k in sorted(words))
    s = '### %s | %s | %s\n%s\n' % (doi, d.get('title'), d.get('publication_year'), ab or '(no abstract)')
    out.write(s)
    print(s.encode('ascii', 'replace').decode('ascii')[:2500])
    time.sleep(1)
