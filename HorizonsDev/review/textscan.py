import os, re, glob, sys
from lxml import etree
S = r"C:\Users\jeffr\AppData\Local\Temp\claude\7acef40f1dccca9d\99ec33f0-f481-442c-8b4b-f065fe5a7d13\scratchpad"
sys.path.insert(0, os.path.join(S, 'tools'))
TEXT_MARKUP = re.compile(r'\[(ICON_[A-Z_0-9]+|COLOR_[A-Z_0-9]+|NEWLINE|PARAGRAPH:\d+|BOLD|\\BOLD|H1|\\H1|H2|\\H2|TAB|SPACE|LINK=[A-Za-z0-9_]+|\\LINK|NUM\d+:[^\]]*|ITALIC|\\ITALIC)\]')
EARTH = {'HP', 'HA', 'HC', 'HR', 'HI', 'HT', 'HN'}
LATE = re.compile(r'faster[- ]than[- ]light|\bFTL\b|\bwarp|hyperspace|interstellar|\bother stars?\b|\bstar systems?\b|alpha centauri|proxima|tau ceti|exoplanet|\baliens?\b|extraterrestrial|\bgalax|\bgalactic', re.I)
dump = []
for f in sorted(glob.glob(os.path.join(S, 'staging', '*', 'XML', 'GameText', 'Modules', 'Horizons', '*.xml'))):
    b = f.split(os.sep)[-6]
    raw = open(f, 'rb').read()
    for i, ch in enumerate(raw):
        if ch > 127:
            print('NONASCII', b, raw[max(0, i-30):i+10])
            break
    r = etree.parse(f).getroot()
    for t in r.iter():
        if not isinstance(t.tag, str) or not t.tag.endswith('TEXT'):
            continue
        key = en = None
        for c in t:
            if not isinstance(c.tag, str):
                continue
            n = c.tag.rsplit('}', 1)[-1]
            if n == 'Tag': key = (c.text or '').strip()
            if n == 'English': en = c.text or ''
        if en is None or not en.strip():
            print('EMPTY', b, key); continue
        dump.append((b, key, en))
        s = TEXT_MARKUP.sub('', en)
        if '%' in s and not re.search(r'%[ds]\d|%\d', s):
            print('PERCENT', b, key)
        for m in re.finditer(r'%(?![ds]?\d)', en):
            print('PERCENT2', b, key, en[max(0, m.start()-20):m.start()+10])
        if re.search(r'\[[^\]]*\]', s):
            print('MARKUP', b, key, re.findall(r'\[[^\]]*\]', s))
        if '  ' in en.strip('\n\t '):
            print('DBLSPACE', b, key)
        m = re.search(r'\b(\w+) \1\b', en, re.I)
        if m and m.group(1).lower() not in ('that', 'had'):
            print('DBLWORD', b, key, m.group(0))
        lm = LATE.search(en)
        if lm:
            print('LATE', b, key, '...' + en[max(0, lm.start()-50):lm.end()+40].replace('\n', ' ') + '...')
        if b in EARTH and key.endswith('_PEDIA'):
            w = len(en.split())
            if w < 90 or w > 160:
                print('WORDS', b, key, w)
        if b in EARTH and key.endswith('_STRATEGY'):
            if re.search(r'\d', en):
                print('STRATDIGIT', b, key, en)
            if len(re.findall(r'[.!?](\s|$)', en.strip())) > 2:
                print('STRAT3', b, key, en)
with open(os.path.join(S, 'review', 'earth_pedia_dump.txt'), 'w') as fh:
    for b, k, e in dump:
        if b in EARTH and k.endswith('_PEDIA'):
            fh.write('### %s %s\n%s\n\n' % (b, k, e.strip()))
print('total strings', len(dump))
