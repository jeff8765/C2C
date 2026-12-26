# -*- coding: ascii -*-
"""Fetch Wikipedia plain-text extracts (helper of r14-infill-a; source pages for the notes).
    python -I fetch.py OUTDIR "Title one" "Title two" ...
Each page -> OUTDIR/<slug>.txt (first line: the canonical URL and fetch date). Data only; never executed."""
import sys, os, json, re, time, datetime, urllib.request, urllib.parse

UA = 'C2C-mod-content-factcheck/1.0 (generic client)'


def get_html(title):
    """fallback: the ordinary article page (the API is often rate-limited), tags stripped"""
    import html as H
    url = 'https://en.wikipedia.org/wiki/' + urllib.parse.quote(title.replace(' ', '_'))
    req = urllib.request.Request(url, headers={'User-Agent': UA})
    with urllib.request.urlopen(req, timeout=40) as r:
        page = r.read().decode('utf-8', 'replace')
    m = re.search(r'<title>(.*?) - Wikipedia</title>', page)
    real = H.unescape(m.group(1)) if m else title
    body = page.split('id="mw-content-text"', 1)[-1]
    body = re.sub(r'(?s)<(script|style|table|sup)\b.*?</\1>', ' ', body)
    parts = re.findall(r'(?s)<(p|li|h2|h3)\b[^>]*>(.*?)</\1>', body)
    text = '\n'.join(H.unescape(re.sub(r'<[^>]+>', '', t)).strip() for _, t in parts)
    return real, text


def get(title):
    try:
        return get_html(title)
    except Exception:                                               # noqa
        pass
    q = urllib.parse.urlencode({'action': 'query', 'prop': 'extracts', 'explaintext': 1, 'redirects': 1,
                                'titles': title, 'format': 'json', 'formatversion': 2})
    req = urllib.request.Request('https://en.wikipedia.org/w/api.php?' + q, headers={'User-Agent': UA})
    with urllib.request.urlopen(req, timeout=40) as r:
        d = json.loads(r.read().decode('utf-8'))
    p = d['query']['pages'][0]
    if p.get('missing'):
        return None, None
    return p['title'], p.get('extract', '')


def main():
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    today = datetime.date.today().isoformat()
    for t in sys.argv[2:]:
        real = text = None
        err = None
        for wait in (0, 5, 15, 40):
            time.sleep(wait)
            try:
                real, text = get(t)
                err = None
                break
            except Exception as ex:                                 # noqa
                err = ex
        if err is not None:
            print('FAIL  %s  %s' % (t, err))
            continue
        if real is None:
            print('MISSING  %s' % t)
            continue
        slug = re.sub(r'[^A-Za-z0-9]+', '_', real).strip('_')[:80]
        url = 'https://en.wikipedia.org/wiki/' + urllib.parse.quote(real.replace(' ', '_'))
        with open(os.path.join(out, slug + '.txt'), 'w', encoding='utf-8') as f:
            f.write('%s  fetched %s\n\n%s\n' % (url, today, text))
        print('OK  %-40s -> %s (%d chars)' % (t, slug, len(text)))
        time.sleep(1.5)


if __name__ == '__main__':
    main()
