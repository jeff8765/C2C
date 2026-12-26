# -*- coding: ascii -*-
"""Fetch article pages as plain text from the ordinary /wiki/ HTML (the API answers 429 under load).
    python -I fetch2.py OUTDIR "Title" "q:Wikiquote title" ...
Each page -> OUTDIR/<slug>.txt (first line: URL and fetch date). Data only; never executed. r14-th3."""
import sys, os, re, time, datetime, urllib.request, urllib.parse
from html.parser import HTMLParser

UA = 'C2C-mod-content-factcheck/1.0 (generic client)'


class P(HTMLParser):
    SKIP = {'script', 'style', 'sup', 'table', 'nav', 'footer', 'head'}

    def __init__(self):
        HTMLParser.__init__(self)
        self.out, self.depth, self.on = [], 0, False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'div' and 'mw-content-text' == a.get('id'):
            self.on = True
        if tag in self.SKIP:
            self.depth += 1
        if tag in ('p', 'li', 'h2', 'h3', 'h4', 'dd', 'blockquote', 'br'):
            self.out.append('\n')

    def handle_endtag(self, tag):
        if tag in self.SKIP and self.depth:
            self.depth -= 1

    def handle_data(self, d):
        if self.on and not self.depth:
            self.out.append(d)


def main():
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    today = datetime.date.today().isoformat()
    for t in sys.argv[2:]:
        site, pre = 'en.wikipedia.org', ''
        if t.startswith('q:'):
            site, pre, t = 'en.wikiquote.org', 'Q_', t[2:]
        url = 'https://%s/wiki/%s' % (site, urllib.parse.quote(t.replace(' ', '_')))
        try:
            req = urllib.request.Request(url, headers={'User-Agent': UA})
            with urllib.request.urlopen(req, timeout=60) as r:
                html = r.read().decode('utf-8', 'replace')
        except Exception as ex:                                     # noqa
            print('FAIL  %s  %s' % (t, ex))
            continue
        p = P()
        p.feed(html)
        text = re.sub(r'\n\s*\n+', '\n\n', ''.join(p.out))
        slug = pre + re.sub(r'[^A-Za-z0-9]+', '_', t).strip('_')[:80]
        with open(os.path.join(out, slug + '.txt'), 'w', encoding='utf-8') as f:
            f.write('%s  fetched %s\n\n%s\n' % (url, today, text))
        print('OK  %-40s -> %s (%d chars)' % (t, slug, len(text)), flush=True)
        time.sleep(0.5)


if __name__ == '__main__':
    main()
