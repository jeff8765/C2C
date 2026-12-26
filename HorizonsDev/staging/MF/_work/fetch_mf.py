# -*- coding: ascii -*-
"""Fetch the source pages of batch MF / DY texts (plain text extracts) into _work/web/. Read-only towards the game.

    python fetch_mf.py            fetch every page below (skips pages already fetched)
"""
import io, json, os, sys, time, urllib.request, urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
WEB = os.path.join(HERE, 'web')
UA = 'Mozilla/5.0 (research script; plain text extracts)'

WIKI = ['Dyson sphere', 'Freeman Dyson', 'Statite', 'IKAROS', 'Solar sail', 'Mass driver', 'Gerard K. O\'Neill',
        'Mercury (planet)', 'Caloris Planitia', 'Kardashev scale', 'Nikolai Kardashev', 'Solar luminosity',
        'Geostationary orbit', 'Robert L. Forward', 'Space Studies Institute', 'Radiation pressure',
        'Thin-film solar cell', 'Self-replicating spacecraft', 'Infrared excess']
CROSSREF = ['10.1126/science.131.3414.1667', '10.1016/j.actaastro.2013.04.002']
PATENT = ['https://patents.google.com/patent/US5183225A/en']


def get(url):
    req = urllib.request.Request(url, headers={'User-Agent': UA})
    return urllib.request.urlopen(req, timeout=60).read()


def main():
    if not os.path.isdir(WEB):
        os.makedirs(WEB)
    for t in WIKI:
        out = os.path.join(WEB, t.replace('/', '_').replace("'", '') + '.txt')
        if os.path.exists(out):
            continue
        url = ('https://en.wikipedia.org/w/api.php?action=query&prop=extracts&explaintext=1&format=json&redirects=1'
               '&titles=' + urllib.parse.quote(t))
        try:
            d = json.loads(get(url).decode('utf-8'))
            page = list(d['query']['pages'].values())[0]
            io.open(out, 'w', encoding='utf-8').write(url + '\n\n' + page.get('extract', ''))
            print('ok', t)
        except Exception as e:
            print('FAIL', t, e)
        time.sleep(4)
    for doi in CROSSREF:
        out = os.path.join(WEB, 'crossref_' + doi.replace('/', '_') + '.json')
        if os.path.exists(out):
            continue
        try:
            d = get('https://api.crossref.org/works/' + doi)
            io.open(out, 'wb').write(d)
            print('ok', doi)
        except Exception as e:
            print('FAIL', doi, e)
    for url in PATENT:
        out = os.path.join(WEB, 'patent_US5183225.html')
        if os.path.exists(out):
            continue
        try:
            io.open(out, 'wb').write(get(url))
            print('ok', url)
        except Exception as e:
            print('FAIL', url, e)


if __name__ == '__main__':
    main()
