# -*- coding: ascii -*-
"""Source helpers for the round-14 thread batches NF NH NK (r14-th8). Pages land in <dir>\\src.
    python src_tools.py epmc <outdir> "<Europe PMC query>" [n]      title, authors, date, abstract of the top n hits
    python src_tools.py wiki <outdir> "Title" ...                    Wikipedia wikitext (action=raw) -> <Title>.wiki
    python src_tools.py url <outdir> <name> <url>                    any page -> <name>.html (text printed, tags stripped)
    python src_tools.py grep <file> "<regex>" [n]                    sentences of a saved file that match"""
import sys, os, re, json, time, urllib.request, urllib.parse
sys.dont_write_bytecode = True
UA = {'User-Agent': 'Mozilla/5.0 (research-script/1.0; generic client)'}


def out(s):
    sys.stdout.write(s.encode('ascii', 'replace').decode('ascii') + '\n')


def get(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read().decode('utf-8', 'replace')


def save(d, name, txt):
    os.makedirs(d, exist_ok=True)
    p = os.path.join(d, re.sub(r'[^A-Za-z0-9]+', '_', name))
    open(p, 'w', encoding='utf-8').write(txt)
    return p


def strip(html):
    html = re.sub(r'(?is)<(script|style).*?</\1>', ' ', html)
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', html))


def main(a):
    cmd = a[0]
    if cmd == 'epmc':
        n = int(a[3]) if len(a) > 3 else 3
        q = urllib.parse.urlencode({'query': a[2], 'resultType': 'core', 'format': 'json', 'pageSize': n})
        d = json.loads(get('https://www.ebi.ac.uk/europepmc/webservices/rest/search?' + q))
        txt = []
        for r in d['resultList']['result'][:n]:
            txt.append('%s | %s | %s | %s %s | doi %s\n%s\n' % (
                r.get('title'), (r.get('authorString') or '')[:160], r.get('journalInfo', {}).get('dateOfPublication'),
                (r.get('journalInfo', {}).get('journal') or {}).get('title'), r.get('pmid'), r.get('doi'),
                r.get('abstractText')))
        save(a[1], 'epmc_' + a[2][:60] + '.txt', '\n'.join(txt))
        out('\n'.join(txt))
    elif cmd == 'wiki':
        for t in a[2:]:
            time.sleep(3)
            try:
                txt = get('https://en.wikipedia.org/w/index.php?' + urllib.parse.urlencode({'title': t, 'action': 'raw'}))
            except Exception as e:
                out('FAIL %s: %s' % (t, e))
                continue
            m = re.match(r'#REDIRECT\s*\[\[([^\]]+)\]\]', txt, re.I)
            if m:
                t = m.group(1)
                txt = get('https://en.wikipedia.org/w/index.php?' + urllib.parse.urlencode({'title': t, 'action': 'raw'}))
            p = save(a[1], t + '.wiki', 'https://en.wikipedia.org/wiki/%s\n%s' % (t.replace(' ', '_'), txt))
            out('== %s %d chars -> %s' % (t, len(txt), os.path.basename(p)))
    elif cmd == 'url':
        h = get(a[3])
        save(a[1], a[2] + '.html', a[3] + '\n' + h)
        out(strip(h)[:int(a[4]) if len(a) > 4 else 3000])
    elif cmd == 'grep':
        t = open(a[1], encoding='utf-8', errors='replace').read()
        if 'html' in a[1]:
            t = strip(t)
        n = int(a[3]) if len(a) > 3 else 8
        hits = [s.strip()[:400] for s in re.split(r'(?<=[.!?])\s+', t) if re.search(a[2], s, re.I)]
        for s in hits[:n]:
            out(' - ' + s)


if __name__ == '__main__':
    main(sys.argv[1:])
