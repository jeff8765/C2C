# -*- coding: ascii -*-
"""Fetch plain-text extracts from a Wikimedia wiki through curl (r14-th6; source pages for the notes).
    python -I fetch2.py OUTDIR [--site en.wikiquote.org] "Title one" "Title two" ...
Each page -> OUTDIR/<slug>.txt (first line: URL and fetch date). Data only; never executed."""
import sys, os, json, re, subprocess, datetime, urllib.parse

UA = 'C2C-mod-content-factcheck/1.0 (generic client)'


def get(site, title):
    import time
    q = urllib.parse.urlencode({'action': 'query', 'prop': 'extracts', 'explaintext': 1, 'redirects': 1,
                                'titles': title, 'format': 'json', 'formatversion': 2})
    for attempt in range(8):
        r = subprocess.run(['curl.exe', '-s', '--max-time', '25', '-A', UA, '-w', '\n%{http_code}',
                            'https://%s/w/api.php?%s' % (site, q)], capture_output=True, timeout=40)
        body, _, code = r.stdout.decode('utf-8').rpartition('\n')
        if code == '200':
            break
        time.sleep(15 + 10 * attempt)
    else:
        raise RuntimeError('http %s' % code)
    time.sleep(4)
    d = json.loads(body)
    p = d['query']['pages'][0]
    if p.get('missing'):
        return None, None
    return p['title'], p.get('extract', '')


def main():
    out = sys.argv[1]
    args = sys.argv[2:]
    site = 'en.wikipedia.org'
    if args and args[0] == '--site':
        site, args = args[1], args[2:]
    os.makedirs(out, exist_ok=True)
    today = datetime.date.today().isoformat()
    for t in args:
        try:
            real, text = get(site, t)
        except Exception as ex:                                     # noqa
            print('FAIL  %s  %s' % (t, ex), flush=True)
            continue
        if real is None:
            print('MISSING  %s' % t, flush=True)
            continue
        slug = re.sub(r'[^A-Za-z0-9]+', '_', real).strip('_')[:80]
        if site != 'en.wikipedia.org':
            slug = site.split('.')[1] + '_' + slug
        url = 'https://%s/wiki/%s' % (site, urllib.parse.quote(real.replace(' ', '_')))
        with open(os.path.join(out, slug + '.txt'), 'w', encoding='utf-8') as f:
            f.write('%s  fetched %s\n\n%s\n' % (url, today, text))
        print('OK  %-40s -> %s (%d chars)' % (t, slug, len(text)), flush=True)


if __name__ == '__main__':
    main()
