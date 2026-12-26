# -*- coding: utf-8 -*-
"""Render the generated PD GameText as plain text for proof-reading.
   python pd_render.py          -> pages + hints, links shown as {text}
   python pd_render.py links    -> also list every link target per page
"""
import io, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
GT = os.path.join(HERE, '..', 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_PD_CIV4GameText.xml')
s = io.open(GT, encoding='ascii').read()
pairs = re.findall(r'<Tag>([^<]+)</Tag>\s*<English>(.*?)</English>', s, re.S)
show_links = len(sys.argv) > 1 and sys.argv[1] == 'links'
BS = chr(92)
LINK_RE = re.compile(r'\[LINK=([A-Z0-9_]+)\](.*?)\[' + BS + BS + r'LINK\]')


def render(t):
    links = LINK_RE.findall(t)
    t = LINK_RE.sub(lambda m_: '{' + m_.group(2) + '}', t)
    t = t.replace('[PARAGRAPH:2]', '\n\n').replace('[PARAGRAPH:1]', '\n').replace('[NEWLINE]', '\n')
    t = t.replace('[ICON_BULLET]', ' * ')
    t = re.sub(r'\[ICON_([A-Z]+)\]', lambda m_: '<' + m_.group(1).lower() + '>', t)
    t = t.replace('[BOLD]', '**').replace('[' + BS + 'BOLD]', '**')
    t = re.sub(r'\[COLOR_[A-Z_]+\]', '', t)
    return t, links


for tag, eng in pairs:
    if tag.endswith('_PEDIA'):
        t, links = render(eng)
        print('=' * 100)
        print(tag, ' words:', len(re.sub(r'[{}*<>]', ' ', t).split()))
        print(t)
        if show_links:
            for a, b in links:
                print('      ->', a, '|', b)
    elif 'HINT' in tag:
        t, links = render(eng)
        print(tag.replace('TXT_KEY_HZ_', ''), '|', t)
    else:
        print('#' * 100)
        print(tag, '=', eng)
