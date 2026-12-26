# -*- coding: ascii -*-
"""Literature lookups for fact checks (saved under src/lit_*.txt).
    python lit.py arxiv "query words"         arXiv API, top 4: id, date, title, abstract
    python lit.py cr "bibliographic query"    Crossref, top 4: doi, date, container, title
    python lit.py url <name> <url>            raw page -> src/<name>.html, prints a text digest"""
import sys, os, re, json, time, html, urllib.request, urllib.parse
sys.dont_write_bytecode = True
UA = {'User-Agent': 'research-script/1.0 (generic client)'}
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'src')
os.makedirs(SRC, exist_ok=True)


def get(url):
    for w in (0, 5, 20):
        time.sleep(w)
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read().decode('utf-8', 'replace')
        except Exception as e:
            err = e
    raise err


def save(name, text):
    open(os.path.join(SRC, name), 'w', encoding='utf-8').write(text)


def main():
    kind, rest = sys.argv[1], sys.argv[2:]
    out = []
    if kind == 'arxiv':
        q = rest[0]
        url = 'http://export.arxiv.org/api/query?' + urllib.parse.urlencode(
            {'search_query': 'all:' + ' AND all:'.join(q.split()), 'max_results': 4})
        t = get(url)
        for e in re.findall(r'<entry>(.*?)</entry>', t, re.S):
            g = lambda tag: ' '.join(html.unescape((re.search(r'<%s[^>]*>(.*?)</%s>' % (tag, tag), e, re.S) or [None, ''])[1]).split())
            out.append('%s | %s | %s\n   %s' % (g('id'), g('published')[:10], g('title'), g('summary')[:900]))
        save('lit_arxiv_%s.txt' % re.sub(r'\W+', '_', q)[:60], url + '\n' + '\n'.join(out))
    elif kind == 'cr':
        q = rest[0]
        url = 'https://api.crossref.org/works?' + urllib.parse.urlencode({'query.bibliographic': q, 'rows': 4})
        d = json.loads(get(url))
        for it in d['message']['items']:
            dp = it.get('issued', {}).get('date-parts', [[None]])[0]
            au = ', '.join(a.get('family', '') for a in it.get('author', [])[:6])
            out.append('%s | %s | %s | %s | %s' % (it.get('DOI'), dp, (it.get('container-title') or [''])[0],
                                                    (it.get('title') or [''])[0], au))
        save('lit_cr_%s.txt' % re.sub(r'\W+', '_', q)[:60], url + '\n' + '\n'.join(out))
    elif kind == 'url':
        name, url = rest
        t = get(url)
        save(name + '.html', url + '\n' + t)
        txt = re.sub(r'<script.*?</script>|<style.*?</style>', ' ', t, flags=re.S)
        txt = html.unescape(re.sub(r'<[^>]+>', ' ', txt))
        txt = ' '.join(txt.split())
        save(name + '.txt', url + '\n' + txt)
        out.append('%d chars of text' % len(txt))
    print('\n'.join(out))


if __name__ == '__main__':
    main()
